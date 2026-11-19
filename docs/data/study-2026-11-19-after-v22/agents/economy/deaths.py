"""Does a poor economy come before our queen's deaths? The play's games against booming opponents and giant users: the
games we died in against the others, by our economy at turns 50-125 (before the deaths: median turn 186) and theirs.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/economy/deaths.py OUT.txt

Definitions as in anatomy.py (econ_state.py rebuilds the sites); a death: lost with our final HP 0. Differences are
deaths less the other games of the class, mean +- 1.96 SE (Welch). The last section splits the class by our income at
turn 100 (games that reach it) and gives the deaths and the wins in each part, with the opponent's income beside it.
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("econ_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
mean, ci, quart = C.mean, C.ci, C.quart


def welch(a, b):
    a = [x for x in a if x is not None]
    b = [x for x in b if x is not None]
    if len(a) < 2 or len(b) < 2:
        return float("nan"), float("nan")
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va = sum((x - ma) ** 2 for x in a) / (len(a) - 1)
    vb = sum((x - mb) ** 2 for x in b) / (len(b) - 1)
    return ma - mb, 1.96 * math.sqrt(va / len(a) + vb / len(b))


def at(g, side, key, t):
    xs = g["econ"][g[side]][key]
    return xs[t] if t < len(xs) else None


def creep_before(g, side, t):
    return float(sum(1 for r in g["econ"][g[side]]["mines"] if r["cause"] in ("creep", "queen", "at once") and r["end"] < t))


MEASURES = [
    ("our income at turn 50", lambda g: at(g, "us", "inc", 50)),
    ("our income at turn 75", lambda g: at(g, "us", "inc", 75)),
    ("our income at turn 100", lambda g: at(g, "us", "inc", 100)),
    ("our income at turn 125", lambda g: at(g, "us", "inc", 125)),
    ("our mines at turn 100", lambda g: at(g, "us", "nM", 100)),
    ("our gold mined by turn 100", lambda g: float(sum(g["econ"][g["us"]]["mined"][:100])) if len(g["econ"][g["us"]]["mined"]) >= 100 else None),
    ("our mines torn down before turn 100", lambda g: creep_before(g, "us", 100) if len(g["ts"]) >= 100 else None),
    ("our mines torn down before turn 150", lambda g: creep_before(g, "us", 150) if len(g["ts"]) >= 150 else None),
    ("our opening's maximum rate", lambda g: float(sum(r["maxm"] for r in sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])[:2]))),
    ("our knight releases before turn 100", lambda g: g["rel0_50"] + g["rel50_100"]),
    ("their income at turn 100", lambda g: at(g, "them", "inc", 100)),
    ("their mines at turn 100", lambda g: at(g, "them", "nM", 100)),
    ("their gold mined by turn 100", lambda g: float(sum(g["econ"][g["them"]]["mined"][:100])) if len(g["econ"][g["them"]]["mined"]) >= 100 else None),
    ("their knight releases before turn 100", lambda g: g["orel0_50"] + g["orel50_100"]),
    ("their mines torn down before turn 100", lambda g: creep_before(g, "them", 100) if len(g["op"]) >= 100 else None),
    ("own towers at turn 100", lambda g: g["T100"]),
    ("HP to knights before turn 100", lambda g: g["kd0_50"] + g["kd50_100"]),
    ("the opponent's rating", lambda g: g["rating"]),
]


def main():
    out = sys.argv[1]
    gs = C.games()
    L = ["Our economy before our queen's deaths (docs/data/study-2026-11-19-after-v22/agents/economy/deaths.py): the play's %d games." % len(gs)]
    for c in ("booming", "giant barracks", "neither"):
        sub = [g for g in gs if g["cls"] == c]
        dd = [g for g in sub if g["death"]]
        rest = [g for g in sub if not g["death"]]
        L += ["", "== %s: %d games, %d deaths (on turn %s), %d others (%d won)" % (c, len(sub), len(dd), quart(g["turns"] for g in dd), len(rest), sum(g["won"] for g in rest))]
        L.append("  %-42s %9s %9s %18s" % ("measure", "deaths", "others", "difference"))
        for name, f in MEASURES:
            a = [f(g) for g in dd]
            b = [f(g) for g in rest]
            d, h = welch(a, b)
            L.append("  %-42s %9.2f %9.2f %+9.2f +- %.2f" % (name, mean(a), mean(b), d, h))
        reach = [g for g in sub if at(g, "us", "inc", 100) is not None]
        L.append("  by our income at turn 100 (%d games reach it):" % len(reach))
        for lo, hi, name in ((0, 2, "below 3"), (3, 3, "3"), (4, 4, "4"), (5, 99, "5 or more")):
            part = [g for g in reach if lo <= at(g, "us", "inc", 100) <= hi]
            if part:
                L.append("    %-10s %3d games: deaths %2d (%4.1f %%), won %5.1f %%; their income at turn 100 %.2f, their releases before 100 %.1f; own towers at 100 %.2f; rating %.2f" % (
                    name, len(part), sum(g["death"] for g in part), 100.0 * mean(g["death"] for g in part), 100.0 * mean(g["won"] for g in part),
                    mean(at(g, "them", "inc", 100) for g in part), mean(g["orel0_50"] + g["orel50_100"] for g in part), mean(g["T100"] for g in part),
                    mean(g["rating"] for g in part)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
