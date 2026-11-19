"""The close races of the play's Gold games: where the races without enemy giants or a boom turn, whether the result is
set before the end, and what the bot does in the last 50 turns when behind.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/close-races/timeline.py OUT.txt

The games and the definitions are play.py's (v22's 270 games, v21's 243 and v20's 183 without an enemy giant barracks).
Here:
- the class "neither": no enemy giant barracks and no boom (four enemy mines before turn 120); a race reaches turn 250.
- the margin m(t): our queen's HP less theirs after turn t (both start equal, m(-1) = 0); the score at the limit.
- the deficit d(t): the HP we would need to win if the game ended after turn t: max(0, -m) as player 0, max(0, 1 - m) as
  player 1 (CG ranks an equal score for player 0; docs/rules/inferred.md).
- a lost race's last winning turn: the last turn t with d(t) = 0 (-1: never ahead or level-and-winning).
- the queen's command on a turn (the probe's turn rows): top-up (BUILD TOWER on an own tower), new tower (BUILD TOWER on a
  free site), mine (BUILD MINE: a new one or an upgrade), barracks (BUILD BARRACKS-*), move (MOVE), wait (WAIT).
Intervals: mean +- 1.96 SD / sqrt(n) over games, unless a bootstrap is named.
"""
import importlib.util
import math
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("v22_play", os.path.join(HERE, "..", "..", "play.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
A = P.A
f = A.fnum
CHK = (24, 49, 74, 99, 124, 149, 174, 199, 224, 249)
PH = ((0, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 250))


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def ci(xs):
    xs = [x for x in xs if x is not None]
    n = len(xs)
    if n < 2:
        return float("nan"), float("nan")
    mu = sum(xs) / n
    sd = math.sqrt(sum((x - mu) ** 2 for x in xs) / (n - 1))
    return mu, 1.96 * sd / math.sqrt(n)


def neither(g):
    return not g["hasgb"] and not g["boom"]


def margins(g):
    return [f(a["hpAfter"]) - f(b["hpAfter"]) for a, b in zip(g["ts"], g["op"])]


def deficit(g, m):
    return max(0.0, -m) if g["seat"] == 0 else max(0.0, 1.0 - m)


def cmd_kind(r):
    c = r["cmd"]
    if c == "M":
        return "move"
    if c == "W":
        return "wait"
    w = r["what"]
    if w == "TOWER":
        return "top-up" if r["targetKind"] == "T" else "new tower" if r["targetKind"] == "F" else "tower-other"
    if w == "MINE":
        return "mine"
    if w.startswith("BARRACKS"):
        return "barracks"
    return "other"


def enrich(g):
    g["m"] = margins(g)
    g["d"] = [deficit(g, x) for x in g["m"]]
    last = -1
    for t, x in enumerate(g["d"]):
        if x == 0:
            last = t
    g["lastwin"] = last
    # the margin's change by phase: their HP lost less ours
    g["dm"] = [sum(f(b["hp"]) - f(b["hpAfter"]) - (f(a["hp"]) - f(a["hpAfter"])) for a, b in zip(g["ts"][x:y], g["op"][x:y])) for x, y in PH]
    g["loss"] = [sum(f(a["hp"]) - f(a["hpAfter"]) for a in g["ts"][x:y]) for x, y in PH]
    g["oloss"] = [sum(f(b["hp"]) - f(b["hpAfter"]) for b in g["op"][x:y]) for x, y in PH]
    return g


def grp_line(name, gs):
    if not gs:
        return "  %-38s no games" % name
    cells = []
    for t in CHK:
        mu, h = ci([g["m"][t] for g in gs if t < len(g["m"])])
        cells.append("%+6.2f" % mu)
    return "  %-38s %3d: %s" % (name, len(gs), " ".join(cells))


def main():
    out = sys.argv[1]
    p = P.play()
    nei = [enrich(g) for g in p if neither(g)]
    races = [g for g in nei if g["race"]]
    lost = [g for g in races if not g["won"]]
    won = [g for g in races if g["won"]]
    close_l = [g for g in lost if -g["margin"] <= 5]
    far_l = [g for g in lost if -g["margin"] > 5]
    close_w = [g for g in won if g["margin"] <= 5]
    far_w = [g for g in won if g["margin"] > 5]
    L = ["The close races of the play's Gold games (docs/data/study-2026-11-19-after-v22/agents/close-races/timeline.py).",
         "class neither: %d games (%s), races %d: won %d, lost %d (within 5 HP %d, within 2 %d, equal as player 1 %d; standoffs %d); deaths %d" % (
             len(nei), ", ".join("%s %d" % kv for kv in sorted(Counter(g["ver"] for g in nei).items())), len(races), len(won), len(lost), len(close_l),
             sum(1 for g in lost if -g["margin"] <= 2), sum(g["tie1"] for g in lost), sum(g["standoff"] for g in lost), sum(g["death"] for g in nei))]

    L += ["", "== 1. the margin (our HP less theirs) after turns %s, mean by group" % ", ".join(str(t) for t in CHK)]
    for name, gs in (("lost races", lost), ("  lost within 5 HP (equal as P1 too)", close_l), ("  lost by more than 5", far_l),
                     ("won races", won), ("  won within 5 HP (equal as P0 too)", close_w), ("  won by more than 5", far_w),
                     ("lost standoffs", [g for g in lost if g["standoff"]]), ("won standoffs", [g for g in won if g["standoff"]])):
        L.append(grp_line(name, gs))
    L.append("  the same with +- (1.96 SD / sqrt n) for the lost races within 5 HP: " + ", ".join(
        "%d: %+.2f +- %.2f" % ((t,) + ci([g["m"][t] for g in close_l])) for t in CHK))

    L += ["", "== 2. the margin's change by phase (their HP lost less ours; turns 0-24, 25-49, 50-99, 100-149, 150-199, 200-249), mean +- 1.96 SE"]
    for name, gs in (("lost races", lost), ("lost within 5 HP", close_l), ("lost by more than 5", far_l), ("won races", won), ("won within 5 HP", close_w)):
        L.append("  %-22s %3d: %s; final %+.2f" % (name, len(gs), " | ".join("%+.2f +- %.2f" % ci([g["dm"][i] for g in gs]) for i in range(len(PH))), mean(g["margin"] for g in gs)))
        L.append("  %-22s      ours lost %s; theirs %s" % ("", " ".join("%5.2f" % mean(g["loss"][i] for g in gs) for i in range(len(PH))),
                                                         " ".join("%5.2f" % mean(g["oloss"][i] for g in gs) for i in range(len(PH)))))
    # the phase that turns the lost close races: the first phase after which the deficit is positive and never 0 again
    L += ["", "== 3. the turn after which a lost race was never winning again (the last turn with deficit 0, plus one)"]
    for name, gs in (("lost races", lost), ("lost within 5 HP", close_l), ("lost by more than 5", far_l), ("lost standoffs", [g for g in lost if g["standoff"]])):
        xs = sorted(g["lastwin"] + 1 for g in gs)
        bins = Counter()
        for x in xs:
            bins[next(("%d-%d" % (a, b - 1) for a, b in ((0, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 250)) if a <= x < b), "250")] += 1
        L.append("  %-22s %3d: quartiles %d / %d / %d; by phase %s" % (name, len(gs), xs[len(xs) // 4], xs[len(xs) // 2], xs[3 * len(xs) // 4],
                                                                     ", ".join("%s %d" % (k, bins[k]) for k in ("0-24", "25-49", "50-99", "100-149", "150-199", "200-249"))))
    # the margin at the first contact phase
    L.append("  lost within 5 HP: behind after turn 49 in %d, after 99 in %d, after 199 in %d of %d; won within 5 HP: behind after 49 in %d, after 99 in %d, after 199 in %d of %d" % (
        sum(1 for g in close_l if g["d"][49] > 0), sum(1 for g in close_l if g["d"][99] > 0), sum(1 for g in close_l if g["d"][199] > 0), len(close_l),
        sum(1 for g in close_w if g["d"][49] > 0), sum(1 for g in close_w if g["d"][99] > 0), sum(1 for g in close_w if g["d"][199] > 0), len(close_w)))

    L += ["", "== 4. is the result set? The races (class neither) by the deficit after turn t: races, won (the result at 250)"]
    for t in (49, 99, 149, 174, 199, 224, 239):
        cells = []
        for lo, hi in ((0, 0), (1, 2), (3, 5), (6, 10), (11, 999)):
            sub = [g for g in races if lo <= g["d"][t] <= hi]
            ahead = [g for g in sub]
            cells.append("%s: %3d, won %3d (%5.1f %%)" % ("%d" % lo if lo == hi else "%d-%d" % (lo, hi) if hi < 999 else "%d+" % lo, len(sub), sum(g["won"] for g in sub),
                                                        100.0 * mean(g["won"] for g in sub) if sub else float("nan")))
        L.append("  after turn %3d, deficit %s" % (t, "; ".join(cells)))
    # the margin's moves after turn 200
    mv = [g["m"][249] - g["m"][199] for g in races]
    L.append("  the margin's change over turns 200-249: mean %+.2f; zero in %d of %d races, +1..+2 %d, +3 or more %d, -1..-2 %d, -3 or less %d" % (
        mean(mv), sum(1 for x in mv if x == 0), len(mv), sum(1 for x in mv if 1 <= x <= 2), sum(1 for x in mv if x >= 3), sum(1 for x in mv if -2 <= x <= -1),
        sum(1 for x in mv if x <= -3)))
    for name, gs in (("lost races", lost), ("won races", won)):
        flips = [g for g in gs if (g["d"][199] == 0) != (g["d"][249] == 0)]
        L.append("  %s: the leader after turn 199 is not the winner in %d of %d (%s)" % (
            name, len(flips), len(gs), ", ".join("%d %s seat %d m199 %+d m249 %+d" % (g["gid"], g["opp"] or "(boss)", g["seat"], g["m"][199], g["m"][249]) for g in flips[:12])))
    for t0 in (149, 174, 199):
        L.append("  lost races behind after turn %d: %d; their deficit then: %s" % (
            t0, sum(1 for g in lost if g["d"][t0] > 0), ", ".join("%s %d" % kv for kv in sorted(Counter(
                "0" if g["d"][t0] == 0 else "1-2" if g["d"][t0] <= 2 else "3-5" if g["d"][t0] <= 5 else "6-10" if g["d"][t0] <= 10 else "11+" for g in lost).items()))))

    L += ["", "== 5. turns 200-249: what our queen does, by her state on the turn (all neither races), share of turns"]
    rows = defaultdict(Counter)
    for g in races:
        for t in range(200, 250):
            r = g["ts"][t]
            st = "behind" if g["d"][t - 1] > 0 else "ahead"
            rows[st][cmd_kind(r)] += 1
            rows[st]["_n"] += 1
            if g["d"][t - 1] > 0 and g in lost:
                rows["behind, lost races"][cmd_kind(r)] += 1
                rows["behind, lost races"]["_n"] += 1
    for st in ("ahead", "behind", "behind, lost races"):
        n = rows[st]["_n"]
        L.append("  %-20s %5d turns: %s" % (st, n, ", ".join("%s %.1f %%" % (k, 100.0 * v / n) for k, v in rows[st].most_common() if k != "_n")))
    # LATE_HOLD's state: hold = turn >= 200 and our HP > theirs (strictly)
    L.append("  turns 200-249 with LATE_HOLD's hold (our HP above theirs): %d of %d race turns" % (
        sum(1 for g in races for t in range(200, 250) if f(g["ts"][t]["hp"]) > f(g["op"][t]["hp"])), 50 * len(races)))

    L += ["", "== 6. the last 50 turns of the lost races (by the deficit after turn 199): gold, releases, damage, towers"]
    for name, sel in (("lost, deficit 1-2 at 199", lambda g: 1 <= g["d"][199] <= 2), ("lost, deficit 3-5 at 199", lambda g: 3 <= g["d"][199] <= 5),
                      ("lost, deficit 6-10 at 199", lambda g: 6 <= g["d"][199] <= 10), ("lost, deficit 11+ at 199", lambda g: g["d"][199] >= 11),
                      ("lost, level or ahead at 199", lambda g: g["d"][199] == 0), ("won races", None)):
        gs = [g for g in lost if sel(g)] if sel else won
        if not gs:
            continue
        L.append("  %-28s %3d games: our gold before turn 200 %.0f (max over 200-249 %.0f), income at 200 %.1f, releases 200-249 %.2f (theirs %.2f); "
                 "HP dealt 200-249 %.2f (to towers %.2f), taken %.2f; our towers at 200 %.2f, theirs %.2f; our knight barracks %.2f; "
                 "own knights on the board %.1f (turn mean); the enemy queen's own towers covering her: n/a" % (
                     name, len(gs), mean(f(g["ts"][200]["gold"]) for g in gs), mean(max(f(r["gold"]) for r in g["ts"][200:]) for g in gs),
                     mean(f(g["ts"][200]["income"]) for g in gs), mean(g["rel200_250"] for g in gs), mean(g["orel200_250"] for g in gs),
                     mean(g["oloss"][5] for g in gs), mean(sum(f(b["td"]) for b in g["op"][200:]) for g in gs), mean(g["loss"][5] for g in gs),
                     mean(f(g["ts"][200]["T"]) for g in gs), mean(f(g["op"][200]["T"]) for g in gs),
                     mean(sum(1 for e in g["ev"] if e["event"] == "built" and e["kind"] == "BARRACKS-K" and int(e["t"]) < 200)
                          - sum(1 for e in g["ev"] if e["event"] == "lost" and e["kind"] == "BARRACKS-K" and int(e["t"]) < 200) for g in gs),
                     mean(mean(f(r["oKnights"]) for r in g["ts"][200:]) for g in gs)))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
