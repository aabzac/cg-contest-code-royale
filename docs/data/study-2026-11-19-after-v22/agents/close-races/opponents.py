"""NitMpez, the Gold boss and 40R15T3 in the play's Gold games (class neither): what they build and when, where their queen
stands, when their knights come, and how the margin moves in the games we lose and win against them.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/close-races/opponents.py OUT.txt

Definitions: timeline.py's and late.py's. And:
- the opponent's buildings: its "built" events (TOWER, MINE, BARRACKS-K), the turn of the first, second, third; its
  towers standing (T) and their HP summed (thpSum) on a turn, from its turn rows.
- its queen's commands: the probe's classes (top-up, new tower, mine, barracks, move, wait) by phase.
- its releases: its knight wave rows weighted by the barracks that released together; their damage is the probe's.
- the first contact: the first turn with an enemy knight within 250 of our queen; our towers then.
"""
import csv
import importlib.util
import math
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("close_races_late", os.path.join(HERE, "late.py"))
LT = importlib.util.module_from_spec(_s)
_s.loader.exec_module(LT)
T, P, A = LT.T, LT.P, LT.A
f = A.fnum
mean, ci = T.mean, T.ci
OPPS = ("NitMpez", "(boss)", "40R15T3")
PHT = ((0, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 250))


def quart(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return "-"
    return "%.0f / %.0f / %.0f" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])


def their_events():
    out = defaultdict(list)
    for ver, path in LT.PROBES.items():
        with open(os.path.join(path, "events.csv"), newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["us"] == "0":
                    out[int(r["gid"])].append(r)
    return out


def profile(name, gs, oev, ow):
    if not gs:
        return ["  %s: no games" % name]
    L = []
    n = len(gs)
    L.append("  %s: %d games (seat 0 %d, won %d; seat 1 %d, won %d); won %d (%.0f %%), lost races %d (within 5 HP %d, equal as player 1 %d), standoffs %d (lost %d), deaths %d, kills %d; rating %.2f" % (
        name, n, sum(1 for g in gs if g["seat"] == 0), sum(g["won"] for g in gs if g["seat"] == 0), sum(1 for g in gs if g["seat"] == 1), sum(g["won"] for g in gs if g["seat"] == 1),
        sum(g["won"] for g in gs), 100 * mean(g["won"] for g in gs), sum(g["race_lost"] for g in gs), sum(1 for g in gs if g["race_lost"] and -g["margin"] <= 5),
        sum(g["tie1"] for g in gs), sum(g["standoff"] for g in gs), sum(1 for g in gs if g["standoff"] and not g["won"]), sum(g["death"] for g in gs), sum(g["kill"] for g in gs),
        mean(g["rating"] for g in gs)))
    def first(g, kind, k):
        xs = sorted(int(e["t"]) for e in oev.get(g["gid"], []) if e["event"] == "built" and e["kind"] == kind)
        return xs[k] if len(xs) > k else None
    L.append("    its buildings (quartiles of the turn): towers 1st %s, 2nd %s, 3rd %s, 4th %s; mines 1st %s, 2nd %s, 3rd %s; knight barracks 1st %s, 2nd %s (in %d games)" % (
        quart(first(g, "TOWER", 0) for g in gs), quart(first(g, "TOWER", 1) for g in gs), quart(first(g, "TOWER", 2) for g in gs), quart(first(g, "TOWER", 3) for g in gs),
        quart(first(g, "MINE", 0) for g in gs), quart(first(g, "MINE", 1) for g in gs), quart(first(g, "MINE", 2) for g in gs),
        quart(first(g, "BARRACKS-K", 0) for g in gs), quart(first(g, "BARRACKS-K", 1) for g in gs), sum(1 for g in gs if first(g, "BARRACKS-K", 1) is not None)))
    L.append("    towers standing (theirs | ours) at turns 25/50/100/150/200: %s | %s; their towers' HP summed %s | ours %s; their mines %s; income theirs %s | ours %s" % (
        " ".join("%.2f" % mean(f(g["op"][t]["T"]) for g in gs if t < len(g["op"])) for t in (25, 50, 100, 150, 200)),
        " ".join("%.2f" % mean(f(g["ts"][t]["T"]) for g in gs if t < len(g["ts"])) for t in (25, 50, 100, 150, 200)),
        " ".join("%.0f" % mean(f(g["op"][t]["thpSum"]) for g in gs if t < len(g["op"])) for t in (50, 100, 200)),
        " ".join("%.0f" % mean(f(g["ts"][t]["thpSum"]) for g in gs if t < len(g["ts"])) for t in (50, 100, 200)),
        " ".join("%.2f" % mean(f(g["op"][t]["M"]) for g in gs if t < len(g["op"])) for t in (25, 50, 100, 150, 200)),
        " ".join("%.1f" % mean(f(g["op"][t]["income"]) for g in gs if t < len(g["op"])) for t in (25, 50, 100, 150, 200)),
        " ".join("%.1f" % mean(f(g["ts"][t]["income"]) for g in gs if t < len(g["ts"])) for t in (25, 50, 100, 150, 200))))
    rel = defaultdict(list)
    for g in gs:
        ws = [w for w in ow.get(g["gid"], []) if w["type"] == "K"]
        for a, b in PHT:
            rel[(a, b)].append(sum(int(w["barracks"]) for w in ws if a <= int(w["t"]) < b))
    firstrel = [min((int(w["t"]) for w in ow.get(g["gid"], []) if w["type"] == "K"), default=None) for g in gs]
    L.append("    its knight releases by phase (0-24, 25-49, 50-99, 100-149, 150-199, 200-249): %s (ours %s); its first release at %s; its double releases a game %.2f" % (
        " ".join("%.2f" % mean(rel[ph]) for ph in PHT), " ".join("%.2f" % mean(sum(int(w["barracks"]) for w in g["wv"] if w["type"] == "K" and a <= int(w["t"]) < b) for g in gs) for a, b in PHT),
        quart(firstrel), mean(sum(1 for w in ow.get(g["gid"], []) if w["type"] == "K" and int(w["barracks"]) >= 2) for g in gs)))
    L.append("    HP to knights by phase, ours %s | theirs %s; to towers ours %.2f, theirs %.2f; the first contact at %s with our towers %s" % (
        " ".join("%.2f" % mean(sum(f(r["kd"]) for r in g["ts"][a:b]) for g in gs) for a, b in PHT),
        " ".join("%.2f" % mean(sum(f(r["kd"]) for r in g["op"][a:b]) for g in gs) for a, b in PHT),
        mean(g["td"] for g in gs), mean(g["otd"] for g in gs), quart(g["fc"] for g in gs), dict(Counter(g["fcT"] for g in gs).most_common(4))))
    cm = defaultdict(Counter)
    for g in gs:
        for a, b in ((0, 50), (50, 150), (150, 250)):
            for q in g["op"][a:b]:
                cm[(a, b)][T.cmd_kind(q)] += 1
    L.append("    its queen's commands: %s" % "; ".join("turns %d-%d: %s" % (a, b - 1, ", ".join("%s %.0f %%" % (k, 100.0 * v / sum(cm[(a, b)].values())) for k, v in cm[(a, b)].most_common(5)))
                                                       for a, b in ((0, 50), (50, 150), (150, 250))))
    L.append("    its queen: distance from home at turns 50/100/150/200/249 %s; her own towers covering her (mean) %s; within 250 of our knights on turns 100-249 %.1f turns a game" % (
        " ".join("%.0f" % mean(LT.home_dist(g["op"][t]) for g in gs if t < len(g["op"])) for t in (50, 100, 150, 200, 249)),
        " ".join("%.2f" % mean(f(g["op"][t]["towersCov"]) for g in gs if t < len(g["op"])) for t in (50, 100, 150, 200, 249)),
        mean(sum(1 for q in g["op"][100:250] if f(q["k250"]) > 0) for g in gs)))
    return L


def main():
    out = sys.argv[1]
    p = P.play()
    nei = [T.enrich(g) for g in p if T.neither(g)]
    oev = their_events()
    ow = LT.their_waves()
    L = ["NitMpez, the Gold boss and 40R15T3 in the play's Gold games, class neither (docs/data/study-2026-11-19-after-v22/agents/close-races/opponents.py)."]
    per = defaultdict(list)
    for g in nei:
        per[g["opp"] or "(boss)"].append(g)
    others = [g for g in nei if (g["opp"] or "(boss)") not in OPPS]
    for o in OPPS:
        gs = per[o]
        L += ["", "== %s" % o]
        L += profile("all games", gs, oev, ow)
        L += profile("lost races", [g for g in gs if g["race_lost"]], oev, ow)
        L += profile("won races", [g for g in gs if g["race"] and g["won"]], oev, ow)
        races = [g for g in gs if g["race"]]
        for name, sub in (("lost races", [g for g in races if not g["won"]]), ("won races", [g for g in races if g["won"]])):
            if sub:
                L.append("    the margin after turns 24/49/99/149/199/249 in the %s: %s; its change by phase: %s" % (
                    name, " ".join("%+.2f" % mean(g["m"][t] for g in sub) for t in (24, 49, 99, 149, 199, 249)),
                    " ".join("%+.2f" % mean(g["dm"][i] for g in sub) for i in range(6))))
        L.append("    the deficit after turn 199 in the lost races: %s; the final margins of the lost races: %s" % (
            ", ".join("%s %d" % kv for kv in sorted(Counter(int(g["d"][199]) for g in races if not g["won"]).items())),
            ", ".join("%+d: %d" % kv for kv in sorted(Counter(int(g["margin"]) for g in races if not g["won"]).items()))))
    L += ["", "== the other opponents (class neither)"]
    L += profile("all games", others, oev, ow)
    L += profile("lost races", [g for g in others if g["race_lost"]], oev, ow)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
