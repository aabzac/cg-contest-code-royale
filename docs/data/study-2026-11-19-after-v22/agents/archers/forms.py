"""Question 3: the forms of the archer rule on v22's own Gold games, train() replayed along the recorded positions.

Usage (from the worktree's root): python -B -I docs/data/study-2026-11-19-after-v22/agents/archers/forms.py OUT.txt

What it does:
1. v22's MainBot.train() (src/main/java/cr/bot/current/MainBot.java, ARCHERS=40, TRAIN_NEAR=1, TRAIN_SYNC=1) rewritten in
   Python over the recorded state of every turn of v22's games with an enemy giant barracks: our barracks and whether
   they train (from our recorded TRAIN lines and the build times), our creeps, our archers, the enemy giants on the board,
   the enemy giant barracks and whether it trains (from the opponent's recorded TRAIN lines), our gold. The replica's
   TRAIN set is checked against the recorded TRAIN line on every turn (section 1).
2. A ledger replay of a form: the same states (the opponent's play, our queen's builds and the units on the board as
   recorded), with the form's own trainings and gold: gold(t + 1) = gold(t) + income(t) - the form's spending(t), the
   income being the recorded gold of t + 1 less that of t plus the recorded spending of t; the form's barracks are busy for
   the build time after its own trainings. It counts the form's knight and archer releases. It holds everything but the
   TRAIN line fixed, so it reads the price in knights of each form, first order, not what the archers would have done.
The forms (v22's rule with one change each):
  v21: no archers (ARCHERS=0);      v22: as recorded;      cap1: one archer release a game;      cap2: two;
  nohold: no gold kept before the first archers (the pilot's arm A);  hold20: the hold ends 20 turns after the sighting
  while no giant has been trained (ARCHERS=20);  noblock: while archers are wanted and their gold is short the knights
  still train (no "return new int[0]");  towers4: the archers (and the hold) only while 4 or more own towers stand;
  outnear: archers only for a giant that is out within 600 of an own tower (no hold; the pilot's ARCHER_OUT with a
  distance);  ontimeK (K = 2, 5): archers only while an enemy giant's training started K turns ago or less (the archers
  wanted: two a giant for the giants out and those in that window; nothing waits for them once the window is past), and
  the hold only until the first enemy giant is out;  firstK: ontimeK with one release a game.
The ledger holds the giants and the archers on the board as recorded (v22's), so a form's later releases are read
against the giants v22's archers shaped; the price in knights is what it reads, not the giants a form would face.
"""
import importlib.util
import math
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("archers_tracks", os.path.join(HERE, "tracks.py"))
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
RP = T.RP

CREEP_LIMIT = 30
PHASES = ((0, 50), (50, 100), (100, 150), (150, 200), (200, 250))


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / float(len(xs)) if xs else float("nan")


def q(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return "-"
    return "%g / %g / %g" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])


def ci(xs):
    xs = [x for x in xs if x is not None]
    m = mean(xs)
    if len(xs) < 2:
        return m, float("nan")
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    return m, 1.96 * sd / math.sqrt(len(xs))


class Mem(object):
    def __init__(self):
        self.releases = 0
        self.since = -1
        self.trained = False
        self.out_seen = False


ONTIME = {"ontime2": 2, "ontime5": 5, "first2": 2, "first5": 5}


def frame_state(tr, t, our_busy, op_busy):
    """The inputs of train() on frame t: our knight barracks [(site, busy, dist2 to the enemy queen)], our archer barracks
    [(site, busy)], units, our archers alive, enemy giants on the board, enemy giant barracks [(site, busy, turns since its
    training started or None)], own towers. op_busy(site) gives (busy, start)."""
    fr = tr["r"]["frames"][t]
    me, op = tr["me"], tr["op"]
    sites = tr["r"]["sites"]
    eq = fr["queens"][op]
    kb, ab, gb = [], [], []
    for s in sorted(fr["structures"]):
        kind, owner, p1, p2 = fr["structures"][s]
        if kind != "B":
            continue
        if owner == me and p2 == "K":
            kb.append((s, our_busy(s, "K"), T.d2(sites[s][0], sites[s][1], eq[0], eq[1])))
        elif owner == me and p2 == "A":
            ab.append((s, our_busy(s, "A")))
        elif owner == op and p2 == "G":
            busy, start = op_busy(s)
            gb.append((s, busy, (t - start) if busy and start is not None else None))
    units = sum(1 for c in fr["creeps"] if c[1] == me)
    archers = sum(1 for c in fr["creeps"] if c[1] == me and c[2] == "A")
    giants_out = [(c[3], c[4]) for c in fr["creeps"] if c[1] == op and c[2] == "G"]
    towers = [(sites[s][0], sites[s][1]) for s, v in fr["structures"].items() if v[0] == "T" and v[1] == me]
    return {"kb": kb, "ab": ab, "gb": gb, "units": units, "archers": archers, "giants_out": giants_out, "towers": towers, "turn": t}


def train(st, gold, mem, form):
    """The TRAIN set of v22's train() under a form; updates mem. Returns (sites, kinds)."""
    out, kinds = [], []
    units = st["units"]
    own = len(st["kb"])
    idle, cost, nearest, near = 0, 0, None, None
    for (s, busy, dd) in st["kb"]:
        if near is None or dd < near:
            near, nearest = dd, s
        if busy:
            idle = -10 ** 9
        else:
            idle += 1
            cost += 80
    archer = None
    if form != "v21":
        giants = len(st["giants_out"]) + sum(1 for x in st["gb"] if x[1])
        gbarr = len(st["gb"]) > 0
        archers = st["archers"] + 2 * sum(1 for (s, busy) in st["ab"] if busy)
        idle_ab = next((s for (s, busy) in st["ab"] if not busy), None)
        if (gbarr or giants > 0) and mem.since < 0:
            mem.since = st["turn"]
        if giants > 0:
            mem.trained = True
        if st["giants_out"]:
            mem.out_seen = True
        limit = 20 if form == "hold20" else 40
        gate = True
        if form == "towers4":
            gate = len(st["towers"]) >= 4
        if form == "cap1" and mem.releases >= 1 or form == "cap2" and mem.releases >= 2 or form in ("first2", "first5") and mem.releases >= 1:
            gate = False
        want_giants = giants
        hold_ok = True
        if form == "outnear":
            # archers only for giants that are out within 600 of an own tower
            want_giants = sum(1 for (x, y) in st["giants_out"] if any(T.d2(x, y, tx, ty) < 600 * 600 for (tx, ty) in st["towers"]))
        if form in ONTIME:
            # archers only for a giant whose training started K turns ago or less; the hold only until the first giant is out
            k = ONTIME[form]
            window = sum(1 for x in st["gb"] if x[1] and x[2] is not None and x[2] <= k)
            want_giants = len(st["giants_out"]) + window if window else 0
            hold_ok = not mem.out_seen
        if gate and idle_ab is not None and want_giants > 0 and archers < 2 * want_giants and units + 2 <= CREEP_LIMIT:
            if gold < 100:
                if form != "noblock":
                    return [], []
            else:
                archer = idle_ab
                gold -= 100
                units += 2
                mem.releases += 1
        elif gate and hold_ok and form not in ("nohold", "outnear") and (gbarr or giants > 0) and mem.releases == 0 and (mem.trained or st["turn"] - mem.since < limit):
            gold -= 100
    if own >= 2:
        busy_near = next(b for (s, b, dd) in st["kb"] if s == nearest)
        knights = not busy_near and gold >= 80 and units + 4 <= CREEP_LIMIT
        if knights:
            out = ([archer] if archer is not None else []) + [nearest]
            kinds = (["A"] if archer is not None else []) + ["K"]
        elif archer is not None:
            out, kinds = [archer], ["A"]
        return out, kinds
    if archer is not None:
        out.append(archer)
        kinds.append("A")
    if idle <= 0 or gold < cost:
        return out, kinds
    for (s, busy, dd) in st["kb"]:
        if busy:
            continue
        if gold < 80 or units + 4 > CREEP_LIMIT:
            continue
        gold -= 80
        units += 4
        out.append(s)
        kinds.append("K")
    return out, kinds


def recorded_busy(tr):
    """Our barracks' recorded training (T.barracks_state) and the opponent's, as functions of (frame, site)."""
    ours = T.barracks_state(tr, tr["me"])
    theirs = T.barracks_state(tr, tr["op"])
    return ours, theirs


def validate(g, tr):
    """Turns where the replica (recorded gold, recorded barracks) gives the recorded TRAIN set, and those where it does not."""
    ours, theirs = recorded_busy(tr)
    F = tr["r"]["frames"]
    mem = Mem()
    same = diff = 0
    first = None
    for t in range(1, tr["n"] - 1):
        st = frame_state(tr, t, lambda s, k, t=t: ours[t].get(s, (k, False, None))[1], lambda s, t=t: theirs[t].get(s, ("G", False, None))[1:])
        gold = F[t]["gold"][tr["me"]]
        pred, _ = train(st, gold, mem, "v22")
        q_, line = RP.lines(F[t + 1]["cmds"][tr["me"]])
        rec = T.train_sites(line)
        if sorted(pred) == sorted(rec):
            same += 1
        else:
            diff += 1
            if first is None:
                first = (t, pred, rec, gold)
    return same, diff, first


def ledger(g, tr, form):
    """The form's releases along the recorded positions: {"K": [turns...], "A": [turns...], "gold": [...]}."""
    ours, theirs = recorded_busy(tr)
    F = tr["r"]["frames"]
    me = tr["me"]
    n = tr["n"]
    # the recorded spending per turn and the income
    spent = [0] * n
    for t in range(1, n - 1):
        q_, line = RP.lines(F[t + 1]["cmds"][me])
        ss = T.train_sites(line)
        if not ss:
            continue
        # accepted only if every site trains from the next frame on (the recorded timeline)
        cost = 0
        ok = True
        for s in ss:
            k = ours[t].get(s)
            if k is None or k[1]:
                ok = False
                break
            cost += T.COST[k[0]]
        if ok and cost <= (F[t]["gold"][me] or 0):
            spent[t] = cost
    income = [0] * n
    for t in range(0, n - 1):
        a, b = F[t]["gold"][me], F[t + 1]["gold"][me]
        if a is None or b is None:
            continue
        income[t] = b - a + spent[t]
    mem = Mem()
    started = {}
    gold = F[1]["gold"][me]
    rel = {"K": [], "A": []}
    golds = []
    for t in range(1, n - 1):
        def busy(s, k, t=t):
            x = started.get(s)
            return x is not None and x[1] == k and x[0] < t < x[0] + T.BUILD[k]
        st = frame_state(tr, t, busy, lambda s, t=t: theirs[t].get(s, ("G", False, None))[1:])
        # a barracks that the recorded game lost and rebuilt: the form's training on it is forgotten
        for s in list(started):
            if not any(s == x[0] for x in st["kb"] + st["ab"]):
                del started[s]
        sites, kinds = train(st, gold, mem, form)
        c = sum(T.COST[k] for k in kinds)
        for s, k in zip(sites, kinds):
            started[s] = (t, k)
            rel[k].append(t)
        golds.append(gold)
        gold = gold - c + income[t]
    rel["gold"] = golds
    return rel


FORMS = ("v21", "v22", "cap1", "cap2", "nohold", "hold20", "noblock", "towers4", "outnear", "ontime2", "ontime5", "first2", "first5")


def main():
    out = sys.argv[1]
    v20, v21, v22, v22gb, playgb, play = T.sets()
    games = [g for g in v22gb]
    L = ["Question 3: the forms of the archer rule replayed along v22's recorded Gold games (docs/data/study-2026-11-19-after-v22/agents/archers/forms.py).",
         "v22's games with an enemy giant barracks: %d." % len(games), ""]
    tot_same = tot_diff = 0
    firsts = []
    res = {f: [] for f in FORMS}
    for g in games:
        tr = T.tracks(g)
        s, d, first = validate(g, tr)
        tot_same += s
        tot_diff += d
        if first:
            firsts.append((g["gid"], first))
        for f in FORMS:
            r = ledger(g, tr, f)
            r["g"] = g
            res[f].append(r)
    L.append("== 1. the replica of v22's train() against the recorded TRAIN lines (recorded gold and barracks): %d turns the same, %d differ (%.2f %%) in %d games" % (
        tot_same, tot_diff, 100.0 * tot_diff / max(1, tot_same + tot_diff), len(firsts)))
    for gid, (t, pred, rec, gold) in firsts[:8]:
        L.append("    game %d turn %d: replica %s, recorded %s, gold %s" % (gid, t, pred, rec, gold))
    # the ledger of v22 itself against the recorded releases
    rec_k = [sum(1 for w in g["wv"] if w["type"] == "K" for _ in range(int(w["barracks"]))) for g in games]
    rec_a = [len(g["arel"]) for g in games]
    L.append("  the ledger replay of v22's own form: knight releases %.2f a game (recorded %.2f), archer releases %.2f (recorded %.2f); games where the counts match: %d of %d" % (
        mean(len(r["K"]) for r in res["v22"]), mean(rec_k), mean(len(r["A"]) for r in res["v22"]), mean(rec_a),
        sum(1 for r, k, a in zip(res["v22"], rec_k, rec_a) if len(r["K"]) == k and len(r["A"]) == a), len(games)))
    L.append("")
    L.append("== 2. each form's releases along the recorded positions (the opponent's play fixed): a game's knight releases by phase "
             "(0-49, 50-99, 100-149, 150-199, 200-249), all, archer releases; the form less v22 (mean +- 1.96 SD / sqrt n, paired by game)")
    base = res["v22"]
    for f in FORMS:
        rr = res[f]
        ph = []
        for a, b in PHASES:
            ph.append(mean(sum(1 for t in r["K"] if a <= t < b) for r in rr))
        dk = [len(r["K"]) - len(b0["K"]) for r, b0 in zip(rr, base)]
        da = [len(r["A"]) - len(b0["A"]) for r, b0 in zip(rr, base)]
        d50 = [sum(1 for t in r["K"] if 50 <= t < 100) - sum(1 for t in b0["K"] if 50 <= t < 100) for r, b0 in zip(rr, base)]
        mk, sk = ci(dk)
        ma, sa = ci(da)
        m50, s50 = ci(d50)
        L.append("  %-8s knights %s, all %.2f; archers %.2f | less v22: knights %+.2f +- %.2f (turns 50-99 %+.2f +- %.2f), archers %+.2f +- %.2f; games changed %d" % (
            f, " ".join("%.2f" % x for x in ph), mean(len(r["K"]) for r in rr), mean(len(r["A"]) for r in rr), mk, sk, m50, s50, ma, sa,
            sum(1 for r, b0 in zip(rr, base) if r["K"] != b0["K"] or r["A"] != b0["A"])))
    L.append("")
    L.append("== 3. the first archer release under each form, after the first giant's training (games with a giant trained and a release)")
    for f in FORMS:
        rr = res[f]
        xs = [r["A"][0] - r["g"]["grel"][0] for r in rr if r["A"] and r["g"]["grel"]]
        L.append("  %-8s %2d games: %s turns after (quartiles); within 5 turns %d" % (f, len(xs), q(xs), sum(1 for x in xs if x <= 5)))
    L.append("")
    L.append("== 4. the gold kept: v22's mean gold over the turns from the sighting of the giant barracks to its first archers, against v21's form on the same turns")
    for f in ("v21", "v22", "nohold"):
        xs = []
        for r, b0 in zip(res[f], base):
            g = r["g"]
            if g["gbar"] is None or not b0["A"]:
                continue
            a, b = g["gbar"] + 1, b0["A"][0]
            xs.append(mean(r["gold"][t - 1] for t in range(a, b + 1) if 0 <= t - 1 < len(r["gold"])))
        L.append("  %-8s %2d games: gold %s (mean %.1f)" % (f, len(xs), q(xs), mean(xs)))
    L.append("")
    L.append("== 5. the knight releases in the 30 turns from the first giant's training s (s .. s+29) and from the giant barracks to s, by v22's class of game "
             "(on time: v22's first archers within 5 turns of s; late: later or never); each form, mean a game")
    cls = {}
    for r in base:
        g = r["g"]
        if not g["grel"]:
            continue
        s0 = g["grel"][0]
        cls[g["gid"]] = "on time" if g["arel"] and g["arel"][0] - s0 <= 5 else "late"
    for c in ("on time", "late"):
        parts = []
        for f in FORMS:
            rr = [r for r in res[f] if cls.get(r["g"]["gid"]) == c]
            w = mean(sum(1 for t in r["K"] if r["g"]["grel"][0] <= t < r["g"]["grel"][0] + 30) for r in rr)
            pre = mean(sum(1 for t in r["K"] if (r["g"]["gbar"] or 0) <= t < r["g"]["grel"][0]) for r in rr)
            arch = mean(len(r["A"]) for r in rr)
            parts.append("%s %.2f/%.2f/%.2f" % (f, pre, w, arch))
        L.append("  %-8s %2d games (before s / s..s+29 / archer releases): %s" % (c, sum(1 for v in cls.values() if v == c), "; ".join(parts)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
