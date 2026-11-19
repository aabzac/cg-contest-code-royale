"""Where our queen loses the HP that decides the close races (class neither): her HP to knights by what she is doing on
the turn, by phase, in the close lost races and the close won races; the walk to a defence tower under threat; and the
seat-aware score at the end (level as player 0 wins, as player 1 loses).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/close-races/contact.py OUT.txt

Definitions: timeline.py's. A turn's state is the probe's (before the turn). Her activity on a turn:
- "walk to a free site" (BUILD on a free site she does not touch), "build on a free site" (she touches it),
- "top-up" (BUILD TOWER on an own tower she touches), "walk to an own tower" (BUILD TOWER on an own tower she does not touch),
- "move" (MOVE: the kiting, the flight's and the hold's spots, the planned walks), "mine" (BUILD MINE on an own mine or a
  free site she touches), "other".
Under threat: an enemy knight within 250 of her (k250 > 0). Towers covering her: towersCov.
"""
import importlib.util
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("close_races_timeline", os.path.join(HERE, "timeline.py"))
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
P, A = T.P, T.A
f = A.fnum
mean, ci = T.mean, T.ci
PHT = ((0, 25), (25, 50), (50, 100), (100, 250))


def activity(r):
    c = r["cmd"]
    if c == "M":
        return "move"
    if c == "W":
        return "wait"
    touch = r["site"] == r["touch"]
    if r["what"] == "TOWER":
        if r["targetKind"] == "F":
            return "build on a free site" if touch else "walk to a free site"
        if r["targetKind"] == "T":
            return "top-up" if touch else "walk to an own tower"
        return "other"
    if r["what"] == "MINE":
        return "mine" if touch else "walk to a mine site"
    return "barracks" if touch else "walk to a barracks site"


def main():
    out = sys.argv[1]
    p = P.play()
    nei = [T.enrich(g) for g in p if T.neither(g)]
    races = [g for g in nei if g["race"]]
    cl = [g for g in races if not g["won"] and -g["margin"] <= 5]
    cw = [g for g in races if g["won"] and g["margin"] <= 5]
    far = [g for g in races if not g["won"] and -g["margin"] > 5]
    wonf = [g for g in races if g["won"] and g["margin"] > 5]
    L = ["Where our queen loses the HP of the close races (docs/data/study-2026-11-19-after-v22/agents/close-races/contact.py): class neither, %d races." % len(races)]
    L += ["", "== 1. our HP to knights by her activity on the turn, turns 0-99 (HP a game | turns under threat a game)"]
    acts = ("walk to a free site", "build on a free site", "walk to an own tower", "top-up", "move", "mine", "walk to a mine site", "barracks", "walk to a barracks site", "wait", "other")
    for name, gs in (("lost within 5 HP", cl), ("won within 5 HP", cw), ("lost by more than 5", far), ("won by more than 5", wonf)):
        hp, thr = defaultdict(float), defaultdict(float)
        for g in gs:
            for r in g["ts"][:100]:
                a = activity(r)
                hp[a] += f(r["kd"])
                if f(r["k250"]) > 0:
                    thr[a] += 1
        n = len(gs)
        L.append("  %-20s %3d games, HP to knights on turns 0-99 %.2f: %s" % (name, n, sum(hp.values()) / n, "; ".join(
            "%s %.2f | %.1f" % (a, hp[a] / n, thr[a] / n) for a in acts if hp[a] > 0 or thr[a] > 0)))
    L += ["", "== 2. the turns under threat (an enemy knight within 250) on turns 0-99: HP lost a turn by the own towers covering her and by her activity (all races of the class)"]
    tab = defaultdict(lambda: [0, 0.0])
    for g in races:
        for r in g["ts"][:100]:
            if f(r["k250"]) <= 0:
                continue
            c = min(3, int(f(r["towersCov"])))
            a = activity(r)
            a = a if a in ("walk to a free site", "build on a free site", "move", "top-up", "walk to an own tower") else "other"
            tab[(c, a)][0] += 1
            tab[(c, a)][1] += f(r["kd"])
    for c in (0, 1, 2, 3):
        L.append("  covered by %s: %s" % ("%d own towers" % c if c < 3 else "3 or more", "; ".join(
            "%s %d turns, %.2f HP a turn" % (a, tab[(c, a)][0], tab[(c, a)][1] / tab[(c, a)][0]) for a in ("walk to a free site", "build on a free site", "move", "top-up", "walk to an own tower", "other")
            if tab[(c, a)][0] >= 10)))
    L += ["", "== 3. the first contact (the first turn with an enemy knight within 250): our towers then and the HP to knights in the 15 turns from it"]
    for name, gs in (("lost within 5 HP", cl), ("won within 5 HP", cw), ("lost by more than 5", far), ("won by more than 5", wonf)):
        rows = []
        for g in gs:
            fc = next((int(r["t"]) for r in g["ts"] if f(r["k250"]) > 0), None)
            if fc is None:
                continue
            thr = [r for r in g["ts"][fc:fc + 15] if f(r["k250"]) > 0]
            rows.append((g, fc, int(f(g["ts"][fc]["T"])), sum(f(r["kd"]) for r in g["ts"][fc:fc + 15]), sum(f(r["kd"]) for r in g["op"][fc:fc + 15]),
                         sum(1 for r in g["ts"][fc:fc + 15] if activity(r) == "walk to a free site" and f(r["k250"]) > 0),
                         len(thr), mean(f(r["k250"]) for r in thr), mean(f(r["towersCov"]) for r in thr), f(g["ts"][fc]["thpSum"]), g["opp"] or "(boss)"))
        L.append("  %-20s %3d: the contact at turn %.1f; one own tower or none then in %d (%.0f %%); HP lost in its 15 turns %.2f +- %.2f (with one tower or none %.2f, with two or more %.2f); "
                 "theirs in the same turns %.2f; turns of a walk to a free site under threat in them %.2f; threat turns %.1f, enemy knights within 250 on them %.2f, own towers covering her %.2f; "
                 "our towers' HP summed at the contact %.0f; opponents %s" % (
                     name, len(rows), mean(r[1] for r in rows), sum(1 for r in rows if r[2] <= 1), 100.0 * sum(1 for r in rows if r[2] <= 1) / len(rows), ci([r[3] for r in rows])[0],
                     ci([r[3] for r in rows])[1], mean(r[3] for r in rows if r[2] <= 1), mean(r[3] for r in rows if r[2] >= 2), mean(r[4] for r in rows), mean(r[5] for r in rows),
                     mean(r[6] for r in rows), mean(r[7] for r in rows), mean(r[8] for r in rows), mean(r[9] for r in rows),
                     ", ".join("%s %d" % kv for kv in Counter(r[10] for r in rows).most_common(4))))
    L += ["", "== 4. the seat and the equal score: races level after turn 199 and later, by seat"]
    for seat in (0, 1):
        gs = [g for g in races if g["seat"] == seat]
        lev = [g for g in gs if any(g["m"][t] == 0 for t in range(199, 249))]
        L.append("  as player %d: %d races; level after some turn 199-248 in %d (won %d); level at the end %d (won %d); "
                 "of the races level after some turn 199-248 and lost, HP lost by us after the last level turn: %s" % (
                     seat, len(gs), len(lev), sum(g["won"] for g in lev), sum(1 for g in gs if g["margin"] == 0), sum(g["won"] for g in gs if g["margin"] == 0),
                     ", ".join("%d %s %+d" % (g["gid"], g["opp"] or "(boss)", g["margin"]) for g in lev if not g["won"])))
    # LATE_HOLD's state as player 0 when level: the turns 200-249 level as player 0 and what she did then
    cnt = Counter()
    lost_hp = 0.0
    for g in races:
        if g["seat"] != 0:
            continue
        for t in range(200, 250):
            r, q = g["ts"][t], g["op"][t]
            if f(r["hp"]) == f(q["hp"]):
                cnt[T.cmd_kind(r)] += 1
                lost_hp += f(r["hp"]) - f(r["hpAfter"])
    L.append("  as player 0, turns 200-249 with the score level (LATE_HOLD off): %d turns: %s; HP we lost on them %.0f" % (
        sum(cnt.values()), ", ".join("%s %d" % kv for kv in cnt.most_common()), lost_hp))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
