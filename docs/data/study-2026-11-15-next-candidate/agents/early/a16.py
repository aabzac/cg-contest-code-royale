"""What the queen's turns before the first tower and between the towers go to (v17's Gold games). Usage: python -B -I a16.py"""
import os, sys
from collections import Counter
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import PROBE
from lib import load, mean
sys.stdout.reconfigure(encoding="utf-8")
G = {g["gid"]: g for g in load("v17") if not g["removed"] and g["tw1"] is not None and g["tw2"] is not None}
t = pd.read_csv(PROBE["v17"] + "/turns.csv", usecols=["gid", "us", "t", "cmd", "site", "what", "touch", "touchKind", "k250", "k500", "k800", "income", "gold", "M"])
t = t[(t.us == 1) & (t.t < 60) & (t.gid.isin(G))]
def kind(r):
    if r.cmd == "B" and r.touch == r.site:
        if r.touchKind == "F":
            return "build new " + r.what
        if r.touchKind == "M":
            return "upgrade a mine"
        if r.touchKind == "T":
            return "top up a tower"
        return "build over own " + r.what
    if r.cmd == "B":
        return "walk to a site for " + r.what
    if r.cmd == "M":
        return "kite (knight within 250)" if r.k250 > 0 else "move"
    return "wait"
segs = {"turns before the first tower is built (0 .. tw1-1)": Counter(), "from the first tower to the second (tw1 .. tw2-1)": Counter(), "from the second tower to turn 49": Counter()}
n = len(G)
for r in t.itertuples(index=False):
    g = G[r.gid]
    k = kind(r)
    if r.t < g["tw1"]:
        segs["turns before the first tower is built (0 .. tw1-1)"][k] += 1
    elif r.t < g["tw2"]:
        segs["from the first tower to the second (tw1 .. tw2-1)"][k] += 1
    elif r.t < 50:
        segs["from the second tower to turn 49"][k] += 1
for name, c in segs.items():
    tot = sum(c.values())
    print("%s: %.1f turns a game" % (name, tot / n))
    for k, v in c.most_common(9):
        print("   %-36s %.2f turns a game (%.0f%%)" % (k, v / n, 100.0 * v / tot))
print("income at turn 10: %.2f, 15: %.2f, 25: %.2f; mines at 15: %.2f; gold at turn 15: %.0f, at 25: %.0f" % (mean([g["inc@10"] for g in G.values()]), mean([g["inc@15"] for g in G.values()]), mean([g["inc@25"] for g in G.values()]), mean([g["M@15"] for g in G.values()]),
      mean([g["gold@15"] for g in G.values()]), mean([g["gold@25"] for g in G.values()])))
