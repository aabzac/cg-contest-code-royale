"""The seat and the equal scores in v22's play: the ties, the close races by seat, the last 50 turns.

Usage (from the repository root of the worktree, the probes under replays/study as the rounds' arena.sh left them):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/seat-ties/ties.py OUT.txt

The play and the game fields: docs/data/study-2026-11-19-after-v22/play.py (696 games). Definitions here:
- margin(t): our queen's HP less theirs on the state before turn t (the probe's hp columns); the final margin is the
  game's (hpAfter of the last turn).
- need: the smallest final margin that wins at the limit, from CG's ranks of equal scores (player 0 first in every known
  game, docs/rules/inferred.md): 0 as player 0, 1 as player 1. lead(t) = margin(t) - need: lead >= 0 wins if nothing
  changes; lead 0 is the thinnest win (one HP lost loses: tied as player 0, one ahead as player 1); lead -1 is one HP
  short (tied as player 1, one behind as player 0).
- a race: the game reaches turn 250 (the probe's 250 rows); a tie: equal scores, no removed player.
- state of a turn (our row): threat, an enemy knight within 250 of our queen; hold, LATE_HOLD's condition (turn >= 200
  and our HP above theirs); her command: B-F a BUILD on a free site (a walk out to build or the build), B-T a BUILD on an
  own tower (top-up or the idle tower), B-M on an own mine, M a MOVE (ROUTE's walk, the kiting, the flight).
- a release: our knight wave row (a training's start; the probe's waves.csv, damage = the enemy queen's HP to knights in
  the next 35 turns on turns with our knights within 250 of her). A release can still hurt before the limit when its
  training (5 turns) and the straight walk from the barracks to the enemy queen (dist / 100) end before turn 250.
- our knights' approach: the opponent's rows (us = 0): nearK, the distance from their queen to our nearest knight
  (-1: none out); k250, our knights within 250 of her. Contact needs about 55 (radii 20 + 30, touching 5).
Intervals: a bootstrap over games, 2000 resamples, random.Random(1), the 2.5 and 97.5 percentiles; small n is said so.
"""
import importlib.util
import os
import random
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.join(HERE, "..", "..")
_s = importlib.util.spec_from_file_location("v22_play", os.path.join(STUDY, "play.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
A, AR, C = P.A, P.AR, P.C
f = A.fnum

ROWS_PER_POINT = 0.062  # the task's reading: near 65 % wins one Gold rating point is about 6.2 % of games


def m(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def boot(gs, fn, n=2000, seed=1):
    rnd = random.Random(seed)
    vals = []
    for _ in range(n):
        s = [gs[rnd.randrange(len(gs))] for _ in gs]
        vals.append(fn(s))
    vals.sort()
    return vals[int(0.025 * n)], vals[int(0.975 * n)]


def margin_at(g, t):
    if t >= len(g["ts"]) or t >= len(g["op"]):
        return g["margin"]
    return f(g["ts"][t]["hp"]) - f(g["op"][t]["hp"])


def need(g):
    return 0 if g["seat"] == 0 else 1


def lead_at(g, t):
    return margin_at(g, t) - need(g)


def bucket(x):
    return "<=-3" if x <= -3 else (">=+3" if x >= 3 else "%+d" % x)


ORDER = ["<=-3", "-2", "-1", "+0", "+1", "+2", ">=+3"]


def cmd_kind(r):
    if r["cmd"] == "B":
        return "B-" + (r["targetKind"] or "?")
    return r["cmd"]


def last_change(g):
    """The last turn on which either queen lost HP (-1: none in the game)."""
    t = -1
    for r, q in zip(g["ts"], g["op"]):
        if f(r["hp"]) != f(r["hpAfter"]) or f(q["hp"]) != f(q["hpAfter"]):
            t = int(r["t"])
    return t


def useful_release(w):
    """A knight release whose training and straight walk end before the limit."""
    return int(w["t"]) + 5 + f(w["dist"]) / 100.0 < 250


def main():
    out = sys.argv[1]
    p = P.play()
    L = ["The seat and the equal scores in v22's play (docs/data/study-2026-11-19-after-v22/agents/seat-ties/ties.py): %d games (%s)." % (
        len(p), ", ".join("%s %d" % kv for kv in sorted(Counter(g["ver"] for g in p).items())))]

    # == 1. the seat in the input
    L += ["", "== 1. the seat as the bot sees it: our queen's x on turn 0 by our seat (the probe's state before turn 0, as cgValidate matches it)"]
    c = Counter((g["seat"], f(g["ts"][0]["qx"]) < 960) for g in p)
    L.append("  seat 0: x < 960 in %d, x > 960 in %d; seat 1: x < 960 in %d, x > 960 in %d (MainBot.homeLeft reads exactly this on its first turn)" % (
        c[(0, True)], c[(0, False)], c[(1, True)], c[(1, False)]))
    L.append("  the scan of every recorded replay (seat.py, seat.txt): player 0's queen starts top-left and player 1's bottom-right in all of them")

    # == 2. results by seat
    scale = C.compare(C.load("docs/data/arena-uploads.json"), "v22", "v21")["leagues"]["gold"]["scale"]
    L += ["", "== 2. the results by seat (performance: tools/arena_compare.py's model, Gold's scale %.3f; an equal score counts as CG ranks it)" % scale]
    for seat in (0, 1):
        gs = [g for g in p if g["seat"] == seat]
        races = [g for g in gs if g["race"] and not g["removed"]]
        close = [g for g in races if abs(g["margin"]) <= 2]
        r, se = AR.rating(gs, scale)
        L.append("  as player %d: %3d games, won %3d (%.1f %%), deaths %2d, kills %2d; races %3d won %3d; races within 2 HP %2d won %2d; equal scores %2d (%s); "
                 "the opponents' rating %.2f; performance %.2f +- %.2f" % (
                     seat, len(gs), sum(g["won"] for g in gs), 100 * m(g["won"] for g in gs), sum(g["death"] for g in gs), sum(g["kill"] for g in gs),
                     len(races), sum(g["won"] for g in races), len(close), sum(g["won"] for g in close), sum(g["tie"] for g in races),
                     "all won" if seat == 0 and all(g["won"] for g in races if g["tie"]) else "all lost" if seat == 1 and not any(g["won"] for g in races if g["tie"]) else "mixed",
                     m(g["rating"] for g in gs), r, se))
        L.append("    final margins of the races within 3 HP: " + ", ".join("%+d: %d" % kv for kv in sorted(Counter(int(g["margin"]) for g in races if abs(g["margin"]) <= 3).items())))
    a = [g for g in p if g["seat"] == 0]
    b = [g for g in p if g["seat"] == 1]
    d = m(g["won"] for g in a) - m(g["won"] for g in b)
    rnd = random.Random(1)
    ds = []
    for _ in range(2000):
        ra = [a[rnd.randrange(len(a))] for _ in a]
        rb = [b[rnd.randrange(len(b))] for _ in b]
        ds.append(m(g["won"] for g in ra) - m(g["won"] for g in rb))
    ds.sort()
    a2 = [g for g in a if not g["tie"]]
    b2 = [g for g in b if not g["tie"]]
    ds2 = []
    for _ in range(2000):
        ra = [a2[rnd.randrange(len(a2))] for _ in a2]
        rb = [b2[rnd.randrange(len(b2))] for _ in b2]
        ds2.append(m(g["won"] for g in ra) - m(g["won"] for g in rb))
    ds2.sort()
    L.append("  won as player 0 less as player 1: %+.1f pp (%+.1f..%+.1f); without the equal scores (%d and %d games): %+.1f pp (%+.1f..%+.1f)" % (
        100 * d, 100 * ds[50], 100 * ds[1949], len(a2), len(b2),
        100 * (m(g["won"] for g in a2) - m(g["won"] for g in b2)), 100 * ds2[50], 100 * ds2[1949]))
    for seat in (0, 1):
        cl = [g for g in p if g["seat"] == seat and g["race"] and not g["removed"] and abs(g["margin"]) <= 2 and not g["tie"]]
        L.append("  as player %d, races within 2 HP without the equal scores: %d, won %d (%.1f %%)" % (seat, len(cl), sum(g["won"] for g in cl), 100 * m(g["won"] for g in cl)))

    # == 3. the ties one by one
    ties = [g for g in p if g["tie"] and not g["removed"]]
    L += ["", "== 3. the %d equal scores: %d as player 0 (CG ranks us first), %d as player 1 (CG ranks the opponent first)" % (
        len(ties), sum(1 for g in ties if g["seat"] == 0), sum(1 for g in ties if g["seat"] == 1))]
    L.append("  pure standoffs (neither queen lost an HP all game): as player 0 %d, as player 1 %d; by opponent: %s" % (
        sum(1 for g in ties if g["seat"] == 0 and g["kd"] + g["td"] == 0 and g["okd"] + g["otd"] == 0),
        sum(1 for g in ties if g["seat"] == 1 and g["kd"] + g["td"] == 0 and g["okd"] + g["otd"] == 0),
        ", ".join("%s %d" % kv for kv in Counter(g["opp"] or "(boss)" for g in ties).most_common())))
    for g in sorted(ties, key=lambda g: (g["seat"], g["opp"] or "", g["gid"])):
        lc = last_change(g)
        near = [f(q["nearK"]) for q in g["op"] if f(q["nearK"]) >= 0]
        L.append("  %d %s seat %d %-14s %s; HP lost ours %2.0f (towers %.0f), theirs %2.0f (towers %.0f); margin at 150/200/225/240: %s; last HP change on turn %s; "
                 "our releases %d, after 200 %d (useful %d, damage %s); our knights within 250 of her on %d turns, the closest %s; her towers at 200 %.0f; "
                 "our income at 200/249 %.0f/%.0f; our gold at 249: %.0f" % (
                     g["gid"], g["ver"], g["seat"], g["opp"] or "(boss)", "%.0f:%.0f" % tuple(g["scores"]), g["kd"] + g["td"], g["td"], g["okd"] + g["otd"], g["otd"],
                     "/".join("%+d" % margin_at(g, t) for t in (150, 200, 225, 240)), lc if lc >= 0 else "none",
                     sum(1 for w in g["wv"] if w["type"] == "K"), sum(1 for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 200),
                     sum(1 for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 200 and useful_release(w)),
                     ",".join(w["damage"] for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 200) or "-",
                     sum(1 for q in g["op"] if f(q["k250"]) > 0), "%.0f" % min(near) if near else "none out", f(g["op"][200]["T"]),
                     f(g["ts"][200]["income"]), f(g["ts"][-1]["income"]), f(g["ts"][-1]["gold"])))

    # == 4. the lead against the seat's need at turns 150 .. 240 and the end
    races = [g for g in p if g["race"] and not g["removed"]]
    L += ["", "== 4. the races (%d): lead = margin - need (need 0 as player 0, 1 as player 1) at a turn, and how they end" % len(races)]
    for T in (150, 200, 225, 240):
        L.append("  at turn %d:" % T)
        for seat in (0, 1):
            gs = [g for g in races if g["seat"] == seat]
            parts = []
            for bk in ORDER:
                sub = [g for g in gs if bucket(lead_at(g, T)) == bk]
                if sub:
                    parts.append("%s: %d (won %d)" % (bk, len(sub), sum(g["won"] for g in sub)))
            L.append("    player %d: %s" % (seat, "; ".join(parts)))
        for lv in (-1, 0):
            sub = [g for g in races if lead_at(g, T) == lv]
            L.append("    lead %+d at turn %d: %d games (player 0 %d, player 1 %d); won %d; the final lead: %s" % (
                lv, T, len(sub), sum(1 for g in sub if g["seat"] == 0), sum(1 for g in sub if g["seat"] == 1), sum(g["won"] for g in sub),
                ", ".join("%s %d" % (k, v) for k, v in sorted(Counter(bucket(g["margin"] - need(g)) for g in sub).items(), key=lambda kv: ORDER.index(kv[0])))))

    # == 5. HP changes on turns 200-249 of the close races
    L += ["", "== 5. the HP the queens lose on turns 200-249 and 225-249, by the lead at turn 200 (races)"]
    for lv_name, sel in (("lead -1 at 200 (one HP short)", lambda g: lead_at(g, 200) == -1), ("lead 0 at 200 (the thinnest win)", lambda g: lead_at(g, 200) == 0),
                         ("lead -2 or +1 at 200", lambda g: lead_at(g, 200) in (-2, 1)), ("lead within 2 at 200", lambda g: abs(lead_at(g, 200)) <= 2),
                         ("all races", lambda g: True)):
        for seat in (0, 1, None):
            gs = [g for g in races if sel(g) and (seat is None or g["seat"] == seat)]
            if not gs:
                continue
            ours = [sum(f(r["kd"]) + f(r["td"]) for r in g["ts"][200:250]) for g in gs]
            ourt = [sum(f(r["td"]) for r in g["ts"][200:250]) for g in gs]
            theirs = [sum(f(q["kd"]) + f(q["td"]) for q in g["op"][200:250]) for g in gs]
            theirt = [sum(f(q["td"]) for q in g["op"][200:250]) for g in gs]
            ours25 = [sum(f(r["kd"]) + f(r["td"]) for r in g["ts"][225:250]) for g in gs]
            theirs25 = [sum(f(q["kd"]) + f(q["td"]) for q in g["op"][225:250]) for g in gs]
            L.append("  %-34s %-9s %3d games: ours lost HP in %2d (%.2f a game, towers %.2f; 225-249: in %2d, %.2f), theirs in %2d (%.2f, towers %.2f; 225-249: in %2d, %.2f); won %d" % (
                lv_name, "player %d" % seat if seat is not None else "both", len(gs), sum(1 for x in ours if x > 0), m(ours), m(ourt), sum(1 for x in ours25 if x > 0), m(ours25),
                sum(1 for x in theirs if x > 0), m(theirs), m(theirt), sum(1 for x in theirs25 if x > 0), m(theirs25), sum(g["won"] for g in gs)))

    # == 6. LATE_HOLD by the state of the turn, turns 200-249 of every race
    L += ["", "== 6. turns 200-249 of the races by the HP state of the turn (LATE_HOLD holds when ours is above theirs): our HP lost per 100 turns, her commands"]
    agg = defaultdict(lambda: Counter())
    for g in races:
        for r, q in zip(g["ts"][200:250], g["op"][200:250]):
            mg = f(r["hp"]) - f(q["hp"])
            st = "ahead" if mg > 0 else "tied" if mg == 0 else "behind"
            key = (g["seat"], st)
            c = agg[key]
            c["turns"] += 1
            c["lost"] += f(r["kd"]) + f(r["td"])
            c["lostT"] += f(r["td"])
            c["threat"] += 1 if f(r["k250"]) > 0 else 0
            c[cmd_kind(r)] += 1
            if f(r["kd"]) + f(r["td"]) > 0:
                c["hit"] += 1
                c["hit_" + cmd_kind(r)] += 1
            c["dealt"] += f(q["kd"]) + f(q["td"])
    for seat in (0, 1):
        for st in ("ahead", "tied", "behind"):
            c = agg[(seat, st)]
            if not c["turns"]:
                continue
            n = float(c["turns"])
            L.append("  player %d %-6s %5d turns: our HP lost %.2f per 100 turns (towers %.2f), dealt %.2f; a knight within 250 on %.0f %%; commands %s; the turns she lost HP: %s" % (
                seat, st, c["turns"], 100 * c["lost"] / n, 100 * c["lostT"] / n, 100 * c["dealt"] / n, 100 * c["threat"] / n,
                ", ".join("%s %.0f %%" % (k, 100 * c[k] / n) for k in ("B-F", "B-T", "B-M", "B-B", "M") if c[k]),
                ", ".join("%s %d" % (k[4:], c[k]) for k in sorted(c) if k.startswith("hit_")) or "none"))

    # == 6b. the tied episodes as player 0 after turn 200: what the hold would have changed
    L += ["", "== 6b. player 0 tied on a turn from 200 (today no hold; '>=' would hold): the games, and every HP she lost on such a turn or after it"]
    p0t = [g for g in races if g["seat"] == 0 and any(f(r["hp"]) == f(q["hp"]) for r, q in zip(g["ts"][200:250], g["op"][200:250]))]
    L.append("  %d games of player 0 tied on some turn 200-249; won %d; the tied turns %d: commands %s; a knight within 250 on %d" % (
        len(p0t), sum(g["won"] for g in p0t),
        sum(1 for g in p0t for r, q in zip(g["ts"][200:250], g["op"][200:250]) if f(r["hp"]) == f(q["hp"])),
        ", ".join("%s %d" % kv for kv in Counter(cmd_kind(r) for g in p0t for r, q in zip(g["ts"][200:250], g["op"][200:250]) if f(r["hp"]) == f(q["hp"])).most_common()),
        sum(1 for g in p0t for r, q in zip(g["ts"][200:250], g["op"][200:250]) if f(r["hp"]) == f(q["hp"]) and f(r["k250"]) > 0)))
    for g in p0t:
        hits = [(int(r["t"]), f(r["kd"]), f(r["td"]), cmd_kind(r), f(r["k250"]), f(r["hp"]) - f(q["hp"])) for r, q in zip(g["ts"][200:250], g["op"][200:250])
                if f(r["kd"]) + f(r["td"]) > 0]
        if hits or not g["won"]:
            L.append("    %d %s %-14s %s, final margin %+d; our HP losses from 200 (turn, knights, towers, command, knights within 250, margin before): %s" % (
                g["gid"], g["ver"], g["opp"] or "(boss)", "won " if g["won"] else "LOST", g["margin"], hits or "none"))
    # walks out while tied as player 0, and the same while ahead (the hold) for comparison
    walk = Counter()
    for g in races:
        if g["seat"] != 0:
            continue
        for r, q in zip(g["ts"][200:250], g["op"][200:250]):
            mg = f(r["hp"]) - f(q["hp"])
            if mg < 0:
                continue
            st = "tied" if mg == 0 else "ahead"
            walk[st] += 1
            if r["cmd"] == "B" and r["targetKind"] == "F" and f(r["k250"]) == 0:
                walk[st + "_walkF"] += 1
    L.append("  player 0, turns 200-249: tied %d turns, BUILD on a free site with no knight within 250 on %d (%.0f %%); ahead (in the hold) %d turns, %d (%.1f %%)" % (
        walk["tied"], walk["tied_walkF"], 100.0 * walk["tied_walkF"] / max(1, walk["tied"]), walk["ahead"], walk["ahead_walkF"],
        100.0 * walk["ahead_walkF"] / max(1, walk["ahead"])))
    # the delayed price of a walk out: HP lost on the turn and the next five after a tied turn, by her command on it
    after = defaultdict(lambda: [0, 0.0, 0])
    for g in races:
        ts, op = g["ts"], g["op"]
        for i in range(200, min(250, len(ts))):
            r, q = ts[i], op[i]
            if f(r["hp"]) != f(q["hp"]) or f(r["k250"]) > 0:
                continue
            k = (g["seat"], cmd_kind(r))
            lost = sum(f(x["kd"]) + f(x["td"]) for x in ts[i:i + 6])
            after[k][0] += 1
            after[k][1] += lost
            after[k][2] += 1 if lost > 0 else 0
    L.append("  tied turns from 200 with no knight within 250, by her command: HP lost on that turn and the next five (turns; HP a turn; share with a loss): " + "; ".join(
        "player %d %s %d, %.3f, %.1f %%" % (k[0], k[1], v[0], v[1] / v[0], 100.0 * v[2] / v[0]) for k, v in sorted(after.items()) if v[0] >= 10))
    lost0 = [g for g in races if g["seat"] == 0 and lead_at(g, 200) == 0 and not g["won"]]
    for g in lost0:
        hits = [(int(r["t"]), f(r["kd"]), f(r["td"]), cmd_kind(r), r["touchKind"], f(r["k250"]), f(r["hp"]) - f(q["hp"]))
                for r, q in zip(g["ts"][200:250], g["op"][200:250]) if f(r["kd"]) + f(r["td"]) > 0]
        L.append("  player 0 tied at 200 and lost: %d %s %-14s final %+d; our HP losses (turn, knights, towers, command, touching, knights within 250, margin before): %s" % (
            g["gid"], g["ver"], g["opp"] or "(boss)", g["margin"], hits))

    # == 7. one HP short late: what our knights did
    L += ["", "== 7. one HP short (lead -1) at turn 200, 225 or 240: our knights in the last turns"]
    for T in (200, 225, 240):
        sub = [g for g in races if lead_at(g, T) == -1]
        won = [g for g in sub if g["won"]]
        stay = [g for g in sub if not g["won"]]
        L.append("  lead -1 at turn %d: %d games (player 0 %d, player 1 %d), won %d" % (T, len(sub), sum(1 for g in sub if g["seat"] == 0), sum(1 for g in sub if g["seat"] == 1), len(won)))
        for name, gs in (("won", won), ("not won", stay)):
            if not gs:
                continue
            rel = [[w for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= T] for g in gs]
            usef = [[w for w in ws if useful_release(w)] for ws in rel]
            near = [min([f(q["nearK"]) for q in g["op"][T:250] if f(q["nearK"]) >= 0] or [9999]) for g in gs]
            k250 = [sum(1 for q in g["op"][T:250] if f(q["k250"]) > 0) for g in gs]
            dealt = [sum(f(q["kd"]) for q in g["op"][T:250]) for g in gs]
            taken = [sum(f(r["kd"]) + f(r["td"]) for r in g["ts"][T:250]) for g in gs]
            gold = [f(g["ts"][-1]["gold"]) for g in gs]
            otow = [f(g["op"][T]["T"]) for g in gs]
            L.append("    %-8s %2d: our releases from %d %.2f a game (useful %.2f; their 35-turn damage %.2f a release); our knights within 250 of her on %.1f turns, "
                     "the closest %s (median; 9999 none out); HP dealt %.2f, taken %.2f; our gold at 249 %.0f (80 or more in %d); her towers %.1f" % (
                         name, len(gs), T, m(len(x) for x in rel), m(len(x) for x in usef), m(f(w["damage"]) for x in rel for w in x),
                         m(k250), sorted(near)[len(near) // 2], m(dealt), m(taken), m(gold), sum(1 for x in gold if x >= 80), m(otow)))
    # the last useful release
    sub = [g for g in races if lead_at(g, 200) == -1 and not g["won"]]
    L.append("  the %d not won from lead -1 at 200, one by one (gid, seat, opponent, final margin; our releases from 200: turn/dist/damage/useful; gold at 230, 240, 249; "
             "the closest our knights came to her from 200; her towers at 200):" % len(sub))
    for g in sorted(sub, key=lambda g: (g["seat"], g["opp"] or "")):
        rel = [w for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 200]
        near = [f(q["nearK"]) for q in g["op"][200:250] if f(q["nearK"]) >= 0]
        L.append("    %d %s seat %d %-14s %+d; %s; gold %s; closest %s; towers %d" % (
            g["gid"], g["ver"], g["seat"], g["opp"] or "(boss)", g["margin"],
            " ".join("%s/%s/%s/%s" % (w["t"], w["dist"], w["damage"], "u" if useful_release(w) else "late") for w in rel) or "no release",
            "/".join("%.0f" % f(g["ts"][t]["gold"]) for t in (230, 240, 249)), "%.0f" % min(near) if near else "none out", f(g["op"][200]["T"])))

    # == 8. the releases late in the game: when the gold arrives, what a release takes
    L += ["", "== 8. our knight releases on turns 180-249 of the races, by the turn: damage in 35 turns, and the share that cannot arrive before the limit"]
    for a0, b0 in ((180, 200), (200, 215), (215, 230), (230, 240), (240, 250)):
        ws = [w for g in races for w in g["wv"] if w["type"] == "K" and a0 <= int(w["t"]) < b0]
        if ws:
            L.append("  turns %d-%d: %4d releases, damage %.2f a release, any damage in %.0f %%, from %.0f away; cannot arrive in time %d" % (
                a0, b0 - 1, len(ws), m(f(w["damage"]) for w in ws), 100 * m(1.0 if f(w["damage"]) > 0 else 0.0 for w in ws), m(f(w["dist"]) for w in ws),
                sum(1 for w in ws if not useful_release(w))))
    tied_end = [g for g in races if g["tie"]]
    L.append("  in the %d equal-score races: releases after turn 200 %d, damage %.2f a release; useless (too late) %d" % (
        len(tied_end), sum(1 for g in tied_end for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 200),
        m(f(w["damage"]) for g in tied_end for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 200),
        sum(1 for g in tied_end for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 200 and not useful_release(w))))

    # == 8b. one more release: what a late release takes by the enemy towers standing (turns 150-237, the releases that can arrive)
    L += ["", "== 8b. a release on turns 150-237 by the enemy towers at its start: HP it takes in 35 turns, the share that takes any (the chance one more release would gain the one HP)"]
    for lo, hi in ((0, 3), (4, 5), (6, 7), (8, 99)):
        for name, sel in (("all races", lambda g: True), ("one HP short at 200", lambda g: lead_at(g, 200) == -1), ("equal scores", lambda g: g["tie"])):
            ws = [w for g in races if sel(g) for w in g["wv"] if w["type"] == "K" and 150 <= int(w["t"]) <= 237 and lo <= int(w["enemyTowers"]) <= hi]
            if len(ws) >= 5:
                k = sum(1 for w in ws if f(w["damage"]) > 0)
                pp = k / float(len(ws))
                se = (pp * (1 - pp) / len(ws)) ** 0.5
                L.append("  enemy towers %-5s %-20s %4d releases: %.2f HP a release; any HP in %4.1f %% (+- %.1f)" % (
                    "%d-%d" % (lo, hi) if hi < 99 else "%d+" % lo, name, len(ws), m(f(w["damage"]) for w in ws), 100 * pp, 196 * se))
    # the pure standoffs and NitMpez: the turn of our damage to her
    for name, sel in (("NitMpez", lambda g: g["opp"] == "NitMpez"), ("the equal scores", lambda g: g["tie"] and not g["removed"])):
        gs = [g for g in p if sel(g)]
        ph = [(0, 50), (50, 100), (100, 150), (150, 200), (200, 250)]
        L.append("  %s (%d games): HP dealt by our knights by phase %s; games with any HP dealt after turn 150: %d" % (
            name, len(gs), " ".join("%d-%d %.2f" % (a0, b0 - 1, m(sum(f(q["kd"]) for q in g["op"][a0:b0]) for g in gs)) for a0, b0 in ph),
            sum(1 for g in gs if sum(f(q["kd"]) for q in g["op"][150:250]) > 0)))

    # == 8c. starved ends: no income and too little gold for a release
    L += ["", "== 8c. turns 150-249 with our income 0 and under 80 gold (no release can start for want of gold); a free gold site under our towers' cover on them (covFreeGold)"]
    for name, sel in (("equal scores as player 1", lambda g: g["tie"] and g["seat"] == 1), ("equal scores as player 0", lambda g: g["tie"] and g["seat"] == 0),
                      ("one HP short at 200, not won", lambda g: lead_at(g, 200) == -1 and not g["won"]), ("lost races", lambda g: g["race_lost"]),
                      ("all races", lambda g: True)):
        gs = [g for g in races if sel(g)]
        st = [[r for r in g["ts"][150:250] if f(r["income"]) == 0 and f(r["gold"]) < 80] for g in gs]
        L.append("  %-30s %3d games: starved in %3d (%.0f %%), %.1f turns a game (%.1f in those games); a covered free gold site on %.0f %% of those turns; "
                 "income at 200 %.2f, at 249 %.2f (0 in %d)" % (
                     name, len(gs), sum(1 for x in st if x), 100.0 * sum(1 for x in st if x) / len(gs), m(len(x) for x in st), m(len(x) for x in st if x),
                     100.0 * sum(1 for x in st for r in x if f(r["covFreeGold"]) > 0) / max(1, sum(len(x) for x in st)),
                     m(f(g["ts"][200]["income"]) for g in gs), m(f(g["ts"][-1]["income"]) for g in gs), sum(1 for g in gs if f(g["ts"][-1]["income"]) == 0)))

    # == 9. NitMpez by seat
    L += ["", "== 9. the opponents of the ties by seat (games, won, equal scores, HP dealt and taken a game)"]
    for opp in ("NitMpez", "40R15T3", None):
        for seat in (0, 1):
            gs = [g for g in p if (g["opp"] or None) == opp and g["seat"] == seat]
            if gs:
                L.append("  %-10s as player %d: %2d games, won %2d, equal scores %d, pure standoffs %d; HP dealt %.1f, taken %.1f; races %d" % (
                    opp or "(boss)", seat, len(gs), sum(g["won"] for g in gs), sum(g["tie"] for g in gs),
                    sum(1 for g in gs if g["race"] and g["kd"] + g["td"] == 0 and g["okd"] + g["otd"] == 0),
                    m(g["okd"] + g["otd"] for g in gs), m(g["kd"] + g["td"] for g in gs), sum(1 for g in gs if g["race"])))

    # == 10. size
    L += ["", "== 10. size: the games where a seat rule could act, and the upper bounds"]
    n = float(len(p))
    t1 = [g for g in races if g["tie"] and g["seat"] == 1]
    sh = {T: [g for g in races if lead_at(g, T) == -1] for T in (200, 225, 240)}
    th = {T: [g for g in races if lead_at(g, T) == 0] for T in (200, 225, 240)}
    L.append("  equal scores lost as player 1: %d (%.2f %% of the games); every one turned into a win: +%.2f rating points (at %.1f %% a point); "
             "+%.2f if CG's rating counts an equal score as the draw its battle list shows (docs/rules/inferred.md: which one the rating uses is not known)" % (
                 len(t1), 100 * len(t1) / n, len(t1) / n / ROWS_PER_POINT, 100 * ROWS_PER_POINT, 0.5 * len(t1) / n / ROWS_PER_POINT))
    L.append("  of them pure standoffs (no HP lost by either queen): %d; with HP dealt by our knights after turn 200: %d" % (
        sum(1 for g in t1 if g["kd"] + g["td"] == 0 and g["okd"] + g["otd"] == 0), sum(1 for g in t1 if sum(f(q["kd"]) for q in g["op"][200:250]) > 0)))
    for T in (200, 225, 240):
        L.append("  lead -1 at %d: %d games (%.2f %%), %d not won; lead 0 at %d: %d games, %d lost" % (
            T, len(sh[T]), 100 * len(sh[T]) / n, sum(1 for g in sh[T] if not g["won"]), T, len(th[T]), sum(1 for g in th[T] if not g["won"])))
    p0lost = [g for g in races if g["seat"] == 0 and lead_at(g, 200) >= 0 and lead_at(g, 200) <= 0 and not g["won"]]
    L.append("  player 0 tied at 200 and lost: %d (%.2f %%): the most a '>=' hold could save is +%.2f rating points" % (
        len(p0lost), 100 * len(p0lost) / n, len(p0lost) / n / ROWS_PER_POINT))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
