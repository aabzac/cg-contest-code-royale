"""Where Legend top players put their first knight barracks: the site of each player's first BUILD ... BARRACKS-KNIGHT
command (stdout in the replay frames), positions from the MapGen port (seed in refereeInput)."""
import glob
import json
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sites import mapgen, W, H  # noqa: E402

rows = []
for path in sorted(glob.glob("C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/cg/legend-top/*.json")):
    d = json.load(open(path, encoding="utf-8"))
    seed = int(d["refereeInput"].split("seed=")[1].split()[0])
    sx, sy, sr, sg, smax = mapgen(seed)
    first = {}
    turn = {0: -1, 1: -1}
    for f in d["frames"]:
        a = f.get("agentId")
        if a not in (0, 1, "0", "1"):
            continue
        a = int(a)
        turn[a] += 1
        out = f.get("stdout", "")
        if a in first or not out:
            continue
        line = out.split("\n")[0].split()
        if len(line) >= 3 and line[0] == "BUILD" and line[2] == "BARRACKS-KNIGHT":
            first[a] = (int(line[1]), turn[a])
    for a, (site, t) in first.items():
        x, y = (sx[site], sy[site]) if a == 0 else (W - sx[site], H - sy[site])
        rows.append({"game": d["gameId"], "seat": a, "site": site, "turn": t, "edist": math.hypot(W - x, H - y), "home": math.hypot(x, y),
                     "fwd": (x * W + y * H) / (W * W + H * H), "win": int(d["ranks"][a] < d["ranks"][1 - a])})
r = pd.DataFrame(rows)
print("Legend top, player-games with a knight barracks command: %d of %d" % (len(r), 2 * len(glob.glob("C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/cg/legend-top/*.json"))))
print("first knight barracks: distance to the enemy corner mean %.0f (median %.0f, q25 %.0f, q75 %.0f), from home %.0f, fwd %.3f, first command turn median %.0f" % (
    r.edist.mean(), r.edist.median(), r.edist.quantile(.25), r.edist.quantile(.75), r.home.mean(), r.fwd.mean(), r.turn.median()))
print("winners: edist %.0f, fwd %.3f; losers: edist %.0f, fwd %.3f" % (r[r.win == 1].edist.mean(), r[r.win == 1].fwd.mean(), r[r.win == 0].edist.mean(), r[r.win == 0].fwd.mean()))
print("share with edist < 1600: %.0f%%; < 1500: %.0f%%" % (100 * (r.edist < 1600).mean(), 100 * (r.edist < 1500).mean()))
