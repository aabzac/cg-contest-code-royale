"""Wave 2 at equal arrival time (v15-v17 pooled): towers and tower HP at its arrival, merged or not. Also what the queen does on turns 26-40.
Usage: python -B -I a11.py"""
import os, sys
from collections import Counter, defaultdict
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import PROBE
from lib import load, mean, se, ols, show, boot
sys.stdout.reconfigure(encoding="utf-8")
rowsall = []
cmdc = Counter(); cmdn = 0
for ver in ("v15", "v16", "v17"):
    G = {g["gid"]: g for g in load(ver) if not g["removed"]}
    turns = pd.read_csv(PROBE[ver] + "/turns.csv", usecols=["gid", "us", "t", "kd", "T", "towersCov", "k250", "k500", "k800", "thpSum", "cmd", "site", "touch", "touchKind", "what", "minTHp"])
    turns = turns[(turns.us == 1) & (turns.t < 75) & (turns.gid.isin(G))]
    wv = pd.read_csv(PROBE[ver] + "/waves.csv")
    wv = wv[(wv.us == 0) & (wv.type == "K") & (wv.gid.isin(G))].sort_values(["gid", "t"])
    rel = defaultdict(list)
    for r in wv.itertuples(index=False):
        rel[r.gid].append((r.t, r.t + 5 + max(0.0, (r.dist - 250) / 100.0), r.dist))
    tg = {k: g.set_index("t") for k, g in turns.groupby("gid")}
    for gid, g in G.items():
        R = rel.get(gid, [])
        if len(R) < 2 or gid not in tg:
            continue
        rows = tg[gid]
        a1, a2 = int(round(R[0][1])), int(round(R[1][1]))
        a3 = int(round(R[2][1])) if len(R) > 2 else 999
        if a2 >= 50 or a2 not in rows.index:
            continue
        r = rows.loc[a2]
        hp2 = float(rows[(rows.index >= a2) & (rows.index < min(a3, 50))].kd.sum())
        merged = bool(a2 - 1 in rows.index and rows.loc[a2 - 1].k250 > 0)
        rowsall.append(dict(ver=ver, gid=gid, a1=a1, a2=a2, T=int(r["T"]), thp=int(r.thpSum), minthp=int(r.minTHp), merged=merged, hp2=hp2, rating=g["rating"], kd=g["kd0_49"], won=g["won"], tw3=g["tw3"], eDist2=R[1][2]))
        if ver == "v17":
            seg = rows[(rows.index >= 26) & (rows.index <= 40)]
            for t, q in seg.iterrows():
                if q.cmd == "B" and q.touch == q.site:
                    c = "top-up of a tower at %s" % ("<700" if q.touchKind == "T" and q.minTHp < 700 else ">=700") if q.touchKind == "T" else "build on the touched site (%s)" % q.what
                elif q.cmd == "B":
                    c = "walk to build " + str(q.what)
                elif q.k250 > 0:
                    c = "kite (knight within 250)"
                else:
                    c = "move, no knight within 250 (k500 %s)" % ("yes" if q.k500 > 0 else "no")
                cmdc[c] += 1; cmdn += 1
N = len(rowsall)
print("wave 2 arriving before turn 50: %d games (v15-v17 pooled)" % N)
for lo, hi in ((28, 32), (32, 35), (35, 38), (38, 44), (44, 50)):
    S = [r for r in rowsall if lo <= r["a2"] < hi]
    def cell(f):
        s = [r for r in S if f(r)]
        return "%3d g %4.1f (%.1f)" % (len(s), mean([r["hp2"] for r in s]) if s else float("nan"), se([r["hp2"] for r in s]) if len(s) > 1 else float("nan"))
    print("  arrival %2d-%2d: n %3d | T<=2: %s | T>=3: %s | T=2 thp<1100: %s | T=2 thp>=1100: %s | merged: %s | not merged: %s" % (lo, hi - 1, len(S), cell(lambda r: r["T"] <= 2), cell(lambda r: r["T"] >= 3),
          cell(lambda r: r["T"] == 2 and r["thp"] < 1100), cell(lambda r: r["T"] == 2 and r["thp"] >= 1100), cell(lambda r: r["merged"]), cell(lambda r: not r["merged"])))
y = np.array([r["hp2"] for r in rowsall])
X = np.column_stack([np.ones(N), [r["a2"] for r in rowsall], [r["a2"] - r["a1"] for r in rowsall], [r["eDist2"] / 100 for r in rowsall], [r["rating"] for r in rowsall], [1.0 if r["T"] >= 3 else 0.0 for r in rowsall], [r["thp"] / 100 for r in rowsall], [1.0 if r["merged"] else 0.0 for r in rowsall],
                     [1.0 if r["ver"] == "v17" else 0.0 for r in rowsall]])
b, s, r2 = ols(X, y)
print(" wave-2 HP ~ ... (R2 %.3f)" % r2)
show(["const", "arrival turn", "arrival gap to wave 1", "release distance /100", "oppRating", "3+ towers at arrival", "tower HP sum /100", "merged (wave 1 still on her)", "isV17"], b, s)
print(" v17: third tower built before wave 2 arrives: %d of %d; merged %d (%.0f%%)" % (sum(1 for r in rowsall if r["ver"] == "v17" and r["tw3"] is not None and r["tw3"] < r["a2"]), sum(1 for r in rowsall if r["ver"] == "v17"),
      sum(1 for r in rowsall if r["ver"] == "v17" and r["merged"]), 100 * mean([r["merged"] for r in rowsall if r["ver"] == "v17"])))
print("\n v17, the queen's commands on turns 26-40 (%d queen-turns, %.1f a game):" % (cmdn, cmdn / 269.0))
for k, v in cmdc.most_common(12):
    print("   %-52s %5.1f%%  (%.2f turns a game)" % (k, 100.0 * v / cmdn, v / 269.0))
