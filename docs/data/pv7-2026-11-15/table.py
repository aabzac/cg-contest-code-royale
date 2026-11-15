"""PV7's retro table: G6 and the forward check on the Gold steps v12-v17 beside the arena's steps.

From the repository root:  python -B -I docs/data/pv7-2026-11-15/table.py > docs/data/pv7-2026-11-15/table.txt
Reads the g6-*.json and forward-*.json that retro.sh wrote beside this file. The arena's steps are the performance
ratings' differences on all Gold placements (docs/arena-uploads.md; the list of docs/data/study-2026-11-14-replay-proxy/).
"""
import json
import math
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = [("v12", "v11", 3.48), ("v13", "v12", 1.48), ("v14", "v13", 0.50), ("v15", "v14", -0.26), ("v16", "v15", -0.06),
         ("v17", "v16", 1.00)]


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def iv(d):
    return "%+.2f (%+.2f..%+.2f)" % (d["mean"], d["lower"], d["upper"])


def pearson(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sxy / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))


print("| step | G6 on the control's games: scripts, HP to knights 0-49 | 0-99 | expected points | G6 | forward on the "
      "candidate's games: scripts, 0-49 | forward | arena |")
print("| --- | --- | --- | --- | --- | --- | --- | --- |")
d49, pts, arena = [], [], []
for cand, ctrl, step in STEPS:
    g, f = load("g6-%s.json" % cand), load("forward-%s.json" % cand)
    assert (g["candidate"], g["control"], g["measure"]["version"]) == (cand, ctrl, ctrl)
    assert (f["candidate"], f["control"], f["measure"]["version"]) == (cand, ctrl, cand)
    print("| %s − %s | %d, %s | %+.2f | %+.2f | %s | %d, %s | %s | %+.2f |"
          % (cand, ctrl, g["measure"]["scripts"], iv(g["delta049"]), g["delta099"]["mean"], g["expectedPoints"], g["verdict"],
             f["measure"]["scripts"], iv(f["delta049"]), f["verdict"], step))
    d49.append(g["delta049"]["mean"])
    pts.append(g["expectedPoints"])
    arena.append(step)
print()
print("Pearson, G6's HP step on turns 0-49 against the arena's step: %.2f" % pearson(d49, arena))
print("Pearson, G6's expected points against the arena's step: %.2f" % pearson(pts, arena))
print("expected less arena, points: %s; RMS %.2f"
      % (", ".join("%+.2f" % (p - a) for p, a in zip(pts, arena)), math.sqrt(sum((p - a) ** 2 for p, a in zip(pts, arena)) / len(pts))))
