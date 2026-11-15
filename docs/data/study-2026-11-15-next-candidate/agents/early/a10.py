"""Checks: (a) the R2 ladder on v17 alone with choice-free map/opponent features; (b) tower 2's rank among the opening sites
at equal rating (logit); (c) the geometry slopes against lateral offsets and the tower sites' own position; (d) the second
tower's lead at equal wave on the pooled games; (e) what the classes are worth in games and rating points.
Usage: python -B -I a10.py"""
import math
import os
import pickle
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SCALE, boot, load, logit, mean, med, ols, q, se, show

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
GEO = pickle.load(open(os.path.join(HERE, "geo.pkl"), "rb"))
ROOM = pickle.load(open(os.path.join(HERE, "room.pkl"), "rb"))
ALL = []
for ver in ("v15", "v16", "v17"):
    for g in load(ver):
        if g["removed"] or g["gid"] not in GEO or g["gid"] not in ROOM:
            continue
        g.update(GEO[g["gid"]])
        g["rank2"] = ROOM[g["gid"]]["tw2_rank_from_front"]
        g["rank1"] = ROOM[g["gid"]]["tw1_rank_from_front"]
        g["has"] = g["c1"] is not None and g["c1"] < 50
        g["arr"] = g["c1"] if g["has"] else 50
        g["lead2"] = g["arr"] - g["tw2"]
        g["gap12"] = g["tw2"] - g["tw1"]
        g["eLat"] = abs(g["eBk1_latUs"]) if g["eBk1_latUs"] is not None else None
        ALL.append(g)
R = [g for g in ALL if g["has"] and g["eRel1"] is not None and g["eBk1"] is not None and g["eRel2"] is not None and g["back2"] is not None]


def reg(rows, cols, yk="kd0_49", name="", quiet=False):
    y = np.array([g[yk] for g in rows], float)
    X = np.column_stack([np.ones(len(rows))] + [np.array([f(g) for g in rows], float) for _, f in cols])
    b, s, r2 = ols(X, y)
    if not quiet:
        print("   %s: R2 %.3f, n %d" % (name, r2, len(rows)))
        show(["const"] + [n for n, _ in cols], b, s)
    return b, s, r2


V = [("isV16", lambda g: 1.0 if g["ver"] == "v16" else 0.0), ("isV17", lambda g: 1.0 if g["ver"] == "v17" else 0.0)]
U = [("oppRating", lambda g: g["rating"]), ("startHp/10", lambda g: g["startHp"] / 10), ("seat", lambda g: g["seat"]), ("eRel1 (turn)", lambda g: g["eRel1"]), ("d(home,eB)/100", lambda g: g["d_home_eB"] / 100),
     ("eLat/100", lambda g: g["eLat"] / 100), ("eRel2-eRel1 (cap 20)", lambda g: min(g["eRel2"] - g["eRel1"], 20)), ("eKn35/4", lambda g: g["eKn35"] / 4), ("eKn50-35 /4", lambda g: (g["eKn50"] - g["eKn35"]) / 4)]
T = [("tw1 (turn)", lambda g: g["tw1"]), ("gap tw1->tw2", lambda g: g["gap12"])]
GEOM = [("adv1 /100", lambda g: (g["d_home_eB"] - g["s1_eB"]) / 100), ("back2 /100", lambda g: g["back2"] / 100)]

print("== (a) R2 ladder, kd0_49, by version (choice-free map/opponent features U; then the towers' timing; then the tower sites against the enemy barracks) ==")
for ver in ("v15", "v16", "v17", "all"):
    rows = R if ver == "all" else [g for g in R if g["ver"] == ver]
    vv = V if ver == "all" else []
    _, _, a = reg(rows, vv + U, quiet=True)
    _, _, b = reg(rows, vv + U + T, quiet=True)
    _, _, c = reg(rows, vv + U + T + GEOM, quiet=True)
    _, _, d = reg(rows, vv + T + GEOM, quiet=True)
    _, _, e = reg(rows, vv + U + GEOM, quiet=True)
    print("   %-4s n %3d: U %.3f | U+timing %.3f | U+timing+sites %.3f | timing+sites alone %.3f | U+sites %.3f  -> unexplained %.0f%%; map/opponent alone %.0f%%; added by timing %.0f pts; added by sites %.0f pts" % (ver, len(rows), a, b, c, d, e, 100 * (1 - c), 100 * a, 100 * (b - a), 100 * (c - b)))
# bootstrap of the R2 increments on v17
rows = [g for g in R if g["ver"] == "v17"]
import random
rnd = random.Random(1)
inc = []
for _ in range(300):
    s = [rnd.choice(rows) for _ in rows]
    try:
        _, _, a = reg(s, U, quiet=True); _, _, c = reg(s, U + T + GEOM, quiet=True)
        inc.append((a, c - a))
    except Exception:
        pass
inc.sort(key=lambda x: x[1])
print("   v17 bootstrap (300): R2 of U %.3f..%.3f; increment of timing+sites %.3f..%.3f" % (sorted(x[0] for x in inc)[7], sorted(x[0] for x in inc)[-8], inc[7][1], inc[-8][1]))

print("\n== (b) tower 2's rank from the front among our opening sites (0 = the site nearest the enemy barracks), v17 and pooled ==")
for ver in ("v17", "all"):
    rows = [g for g in ALL if (ver == "all" or g["ver"] == ver) and g["rank2"] is not None]
    y = np.array([g["won"] for g in rows], float)
    rm = mean([g["rating"] for g in rows])
    cols = [np.ones(len(rows)), np.array([g["rating"] - rm for g in rows]), np.array([1.0 if g["rank2"] == 0 else 0.0 for g in rows]), np.array([1.0 if g["rank2"] == 1 else 0.0 for g in rows])]
    names = ["const (rank 2+)", "oppRating", "rank 0", "rank 1"]
    if ver == "all":
        cols += [np.array([1.0 if g["ver"] == "v16" else 0.0 for g in rows]), np.array([1.0 if g["ver"] == "v17" else 0.0 for g in rows])]
        names += ["isV16", "isV17"]
    b, s, ll = logit(np.column_stack(cols), y)
    print("  %s, %d games:" % (ver, len(rows)))
    for k, lab in ((0, "rank 0 (front)"), (1, "rank 1"), (2, "rank 2+")):
        S = [g for g in rows if (g["rank2"] == k if k < 2 else g["rank2"] >= 2)]
        lo, hi = boot([g["kd0_49"] for g in S])
        print("    %-15s %3d games (%2.0f%%): kd0_49 %5.1f (%.1f..%.1f); won %3.0f%%; deaths %d; lost races %d; rating %.2f; contact t %.1f; lead2 %+.1f; towers at contact %.2f; enemy release t %.1f, d(home,eB) %.0f" % (lab, len(S), 100.0 * len(S) / len(rows), mean([g["kd0_49"] for g in S]), lo, hi,
              100 * mean([g["won"] for g in S]), sum(g["died"] for g in S), sum(1 for g in S if not g["won"] and not g["died"]), mean([g["rating"] for g in S]), mean([g["arr"] for g in S]), mean([g["lead2"] for g in S]), mean([g["c1_T"] for g in S if g["c1_T"] is not None]),
              mean([g["eRel1"] for g in S if g["eRel1"] is not None]), mean([g["d_home_eB"] for g in S if g["d_home_eB"] is not None])))
    show(names, b, s)
    print("    -> rank 0 against rank 2+ at equal rating: %+.2f logit = %+.2f rating points in those games; rank 1: %+.2f = %+.2f" % (b[2], b[2] * SCALE, b[3], b[3] * SCALE))

print("\n== (c) the geometry slopes with lateral offsets and the sites' own position as controls (pooled) ==")
extra = [("tw1 signed lateral /100", lambda g: g["tw1_lat"] / 100), ("tw1 home dist /100", lambda g: g["tw1_home"] / 100), ("our barracks lateral /100 (abs)", lambda g: abs(g["bk1_lat"]) / 100 if g["bk1_lat"] is not None else 0.0),
         ("enemy barracks signed lateral (our frame) /100", lambda g: g["eBk1_latUs"] / 100), ("tw2 signed lateral /100", lambda g: g["tw2_lat"] / 100)]
reg(R, V + U + T + GEOM + extra, name="U + timing + sites + laterals")
reg(R, V + U + T + [("d1 = d(tw1,eB)/100", lambda g: g["s1_eB"] / 100), ("d2 = d(tw2,eB)/100", lambda g: g["s2_eB"] / 100)], name="in absolute distances")
reg(R, V + U + T + [("mean(d1,d2)/100", lambda g: (g["s1_eB"] + g["s2_eB"]) / 200), ("d2 - d1 /100 (the order of the two sites)", lambda g: g["back2"] / 100)], name="the pair's mean distance and its order")
print("  same-side check: games where the enemy barracks lies on the side of our towers (same sign of lateral as tower 1) against the other side")
for lab, f in (("same side", lambda g: g["eBk1_latUs"] * g["tw1_lat"] > 0), ("other side", lambda g: g["eBk1_latUs"] * g["tw1_lat"] <= 0)):
    rows = [g for g in R if f(g)]
    b, s, r2 = reg(rows, V + U + T + GEOM, quiet=True)
    print("    %-10s n %3d: kd0_49 %.1f; adv1 %+.2f (z %+.1f); back2 %+.2f (z %+.1f)" % (lab, len(rows), mean([g["kd0_49"] for g in rows]), b[-2], b[-2] / s[-2], b[-1], b[-1] / s[-1]))

print("\n== (d) the second tower's lead at equal wave, pooled v15-v17 ==")
W = [("contact turn", lambda g: g["arr"])]
L2 = [("lead2 >= 3", lambda g: 1.0 if g["lead2"] >= 3 else 0.0), ("lead2 < 0", lambda g: 1.0 if g["lead2"] < 0 else 0.0)]
b, s, r2 = reg(R, V + U + W + L2, name="U + contact turn + lead classes (ref 0..2)")
b, s, r2 = reg(R, V + U + W + L2 + GEOM, name="the same + sites")
b, s, r2 = reg(R, V + U + W + [("lead2 clipped -5..8", lambda g: max(-5, min(8, g["lead2"])))] + GEOM, name="lead linear + sites")

print("\n== (e) what the classes are worth (v17's 269 games) ==")
rows = [g for g in ALL if g["ver"] == "v17"]
N = len(rows)
tot = sum(g["kd0_49"] for g in rows)
for lab, f in (("tower 2 at the front of the opening sites (rank 0)", lambda g: g["rank2"] == 0), ("rank 0 or 1", lambda g: g["rank2"] is not None and g["rank2"] <= 1), ("second tower not 3+ turns before the contact (lead < 3)", lambda g: g["has"] and g["lead2"] < 3),
               ("second tower built at or after the contact (lead <= 0)", lambda g: g["has"] and g["lead2"] <= 0), ("one tower or none at the contact", lambda g: g["has"] and g["c1_T"] <= 1),
               ("rank 0 AND lead < 3", lambda g: g["rank2"] == 0 and g["has"] and g["lead2"] < 3), ("rank 2+ AND lead >= 3", lambda g: g["rank2"] is not None and g["rank2"] >= 2 and g["has"] and g["lead2"] >= 3),
               ("neither (rank 2+ and lead >= 3) nor no-contact", lambda g: g["has"] and not (g["rank2"] is not None and g["rank2"] >= 2 and g["lead2"] >= 3))):
    S = [g for g in rows if f(g)]
    print("   %-58s %3d games (%2.0f%%): kd0_49 %5.1f; %4.1f%% of all HP on turns 0-49; won %3.0f%%; losses %d of %d" % (lab, len(S), 100.0 * len(S) / N, mean([g["kd0_49"] for g in S]), 100.0 * sum(g["kd0_49"] for g in S) / tot, 100 * mean([g["won"] for g in S]),
          sum(1 for g in S if not g["won"]), sum(1 for g in rows if not g["won"])))
# cross table rank x lead
print("   cross table (games, kd0_49, won):")
for rk, rl in ((0, "rank 0"), (1, "rank 1"), (2, "rank 2+")):
    cells = []
    for ll, lf in (("lead>=3", lambda g: g["lead2"] >= 3), ("0..2", lambda g: 0 <= g["lead2"] <= 2), ("<0", lambda g: g["lead2"] < 0)):
        S = [g for g in rows if g["has"] and g["rank2"] is not None and (g["rank2"] == rk if rk < 2 else g["rank2"] >= 2) and lf(g)]
        cells.append("%s: %3d g %5.1f HP %3.0f%%" % (ll, len(S), mean([g["kd0_49"] for g in S]) if S else float("nan"), 100 * mean([g["won"] for g in S]) if S else float("nan")))
    print("     %-8s | %s" % (rl, " | ".join(cells)))
