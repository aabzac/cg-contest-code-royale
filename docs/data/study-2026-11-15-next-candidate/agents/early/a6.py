"""(6) The opponents' side: how opponents (by rating band) meet OUR first wave, beside us in the same games; their build
orders; the tower-site geometry replicated on their queens. v17's games, and v15-v17 pooled for the geometry.
Usage: python -B -I a6.py"""
import math
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SCALE, boot, load, logit, mean, med, ols, q, se, show

sys.stdout.reconfigure(encoding="utf-8")
W, H = 1920.0, 1000.0


def d(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


def prep(G):
    for g in G:
        t = g["them"]
        t["has"] = t["c1"] is not None and t["c1"] < 50
        t["arr"] = t["c1"] if t["has"] else 50
        t["lead2"] = (t["arr"] - t["tw2"]) if t["tw2"] is not None else None
        t["gap12"] = (t["tw2"] - t["tw1"]) if t["tw2"] is not None and t["tw1"] is not None else None
        g["has"] = g["c1"] is not None and g["c1"] < 50
        g["arr"] = g["c1"] if g["has"] else 50
        g["lead2"] = (g["arr"] - g["tw2"]) if g["tw2"] is not None else None
        # their towers against OUR first knight barracks
        seat_t = 1 - g["seat"]
        thome = (0.0, 0.0) if seat_t == 0 else (W, H)
        if g["bk1"] is not None:
            bx, by = g["bk1_x"], g["bk1_y"]
            t["D"] = d(thome[0], thome[1], bx, by)
            t["d1"] = d(t["tw1_x"], t["tw1_y"], bx, by) if t["tw1"] is not None else None
            t["d2"] = d(t["tw2_x"], t["tw2_y"], bx, by) if t["tw2"] is not None else None
        else:
            t["D"] = t["d1"] = t["d2"] = None
    return G


G17 = prep([g for g in load("v17") if not g["removed"]])
N = len(G17)
print("== (6) the opponents' queens against OUR first wave, v17's %d games ==" % N)


def row(label, S):
    us = S
    th = [g["them"] for g in S]
    def f(xs):
        xs = [x for x in xs if x is not None]
        return mean(xs)
    print("  %-14s n %3d | THEM: kd0_49 %5.1f (SE %.1f) kd0_24 %4.1f kd25_49 %5.1f | no contact %2.0f%% | contact turn %4.1f | towers at contact %.2f | 1st tower t %4.1f, 2nd %4.1f, 3rd %4.1f | barracks t %4.1f | release t %4.1f | mines@25 %.2f inc@25 %.2f T@25 %.2f T@40 %.2f | lead2 %+.1f | topups before contact %.1f || US: kd0_49 %4.1f | contact %4.1f | towers at contact %.2f | tw1 %4.1f tw2 %4.1f | mines@25 %.2f inc@25 %.2f | won %2.0f%%" % (
        label, len(S), f([t["kd0_49"] for t in th]), se([t["kd0_49"] for t in th]), f([t["kd0"] for t in th]), f([t["kd25"] for t in th]), 100 * mean([0 if t["has"] else 1 for t in th]),
        f([t["c1"] for t in th if t["has"]]), f([t["c1_T"] for t in th if t["has"]]), f([t["tw1"] for t in th]), f([t["tw2"] for t in th]), f([t["tw3"] for t in th]), f([t["bk1"] for t in th]), f([t["rel1"] for t in th]),
        f([t["M@25"] for t in th]), f([t["inc@25"] for t in th]), f([t["T@25"] for t in th]), f([t["T@40"] for t in th]), f([t["lead2"] for t in th if t["has"]]), f([t["topups_c1"] for t in th if t["has"]]),
        f([g["kd0_49"] for g in us]), f([g["c1"] for g in us if g["has"]]), f([g["c1_T"] for g in us if g["has"]]), f([g["tw1"] for g in us]), f([g["tw2"] for g in us]), f([g["M@25"] for g in us]), f([g["inc@25"] for g in us]), 100 * mean([g["won"] for g in us])))


row("all", G17)
for lab, lo, hi in (("below 18", -99, 18), ("18-20", 18, 20), ("20-22", 20, 22), ("22 and up", 22, 99)):
    row(lab, [g for g in G17 if lo <= g["rating"] < hi])
print("\n  the opponents' class on their first contact turn, by band:")
for lab, lo, hi in (("below 20", -99, 20), ("20-22", 20, 22), ("22 and up", 22, 99)):
    S = [g["them"] for g in G17 if lo <= g["rating"] < hi and g["them"]["has"]]
    c = Counter(t["c1_cls"] for t in S)
    print("    %-10s n %3d: %s" % (lab, len(S), "; ".join("%s %d (kd0_49 %.1f)" % (k, v, mean([t["kd0_49"] for t in S if t["c1_cls"] == k])) for k, v in c.most_common())))
print("\n  the opponents' HP by their towers at their first contact (all bands; and 22+):")
for T in (0, 1, 2, 3):
    S = [g["them"] for g in G17 if g["them"]["has"] and (g["them"]["c1_T"] == T if T < 3 else g["them"]["c1_T"] >= 3)]
    S2 = [g["them"] for g in G17 if g["rating"] >= 22 and g["them"]["has"] and (g["them"]["c1_T"] == T if T < 3 else g["them"]["c1_T"] >= 3)]
    print("    %s towers: %3d games, their kd0_49 %.1f (SE %.1f), tower HP sum at contact %.0f ; rated 22+: %3d games, %.1f" % ("3+" if T == 3 else T, len(S), mean([t["kd0_49"] for t in S]) if S else float("nan"), se([t["kd0_49"] for t in S]) if len(S) > 1 else float("nan"),
          mean([t["c1_thpSum"] for t in S]) if S else float("nan"), len(S2), mean([t["kd0_49"] for t in S2]) if S2 else float("nan")))
print("\n  where the opponents' HP goes on turns 0-49 (per game) against ours:")
for lab, sel in (("them, all", lambda g: g["them"]), ("them, 22+", lambda g: g["them"] if g["rating"] >= 22 else None), ("us", lambda g: g)):
    hp, tr = Counter(), Counter()
    n = 0
    for g in G17:
        t = sel(g)
        if t is None:
            continue
        n += 1
        hp.update(t["hpByCls_a"]); tr.update(t["turnsByCls_a"])
    print("    %-10s " % lab + "; ".join("%s %.2f HP on %.2f turns (%.2f/turn)" % (k, hp[k] / n, tr[k] / n, hp[k] / max(1, tr[k])) for k, _ in tr.most_common(6)))

print("\n  by the opponent's opening (first three builds), v17's games: their HP to our wave, our HP to theirs, our win rate")
rm = mean([g["rating"] for g in G17])
ops = Counter(g["them"]["open3"] for g in G17)
for op, n in ops.most_common(7):
    S = [g for g in G17 if g["them"]["open3"] == op]
    print("    %-4s n %3d rating %.2f | their 1st tower t %4.1f, barracks t %4.1f, release t %4.1f, their 2nd tower %4.1f | THEIR kd0_49 %5.1f (SE %.1f) | OUR kd0_49 %5.1f (SE %.1f) | their towers at their contact %.2f | we won %2.0f%%" % (
        op, n, mean([g["rating"] for g in S]), mean([g["them"]["tw1"] for g in S]), mean([g["them"]["bk1"] for g in S]), mean([g["them"]["rel1"] for g in S]), mean([g["them"]["tw2"] for g in S]),
        mean([g["them"]["kd0_49"] for g in S]), se([g["them"]["kd0_49"] for g in S]), mean([g["kd0_49"] for g in S]), se([g["kd0_49"] for g in S]), mean([g["them"]["c1_T"] for g in S if g["them"]["has"]]), 100 * mean([g["won"] for g in S])))
# tower before barracks among the opponents
def tb(g):
    t = g["them"]
    return t["tw1"] is not None and (t["bk1"] is None or t["tw1"] < t["bk1"])
for lab, f in (("their tower before their knight barracks", tb), ("their barracks before their tower", lambda g: not tb(g) and g["them"]["bk1"] is not None)):
    S = [g for g in G17 if f(g)]
    print("    %-42s n %3d rating %.2f | their tw1 %4.1f bk %4.1f rel %4.1f | THEIR kd0_49 %5.1f (SE %.1f) | OUR kd0_49 %5.1f (SE %.1f) | we won %2.0f%%" % (lab, len(S), mean([g["rating"] for g in S]), mean([g["them"]["tw1"] for g in S]), mean([g["them"]["bk1"] for g in S]), mean([g["them"]["rel1"] for g in S]),
          mean([g["them"]["kd0_49"] for g in S]), se([g["them"]["kd0_49"] for g in S]), mean([g["kd0_49"] for g in S]), se([g["kd0_49"] for g in S]), 100 * mean([g["won"] for g in S])))

# pooled v15-v17: the same geometry on the opponents' queens
P = prep([g for ver in ("v15", "v16", "v17") for g in load(ver) if not g["removed"]])
R = [g for g in P if g["them"]["has"] and g["them"]["tw1"] is not None and g["them"]["tw2"] is not None and g["them"]["d1"] is not None and g["rel1"] is not None]
print("\n== the opponents' queens against our first wave, v15-v17 pooled: %d games with their contact before 50 and two towers ==" % len(R))
y = np.array([g["them"]["kd0_49"] for g in R], float)
cols = [("const", lambda g: 1.0), ("oppRating", lambda g: g["rating"]), ("their startHp/10", lambda g: g["them"]["startHp"] / 10), ("our release (turn)", lambda g: g["rel1"]), ("D = d(their home, our barracks)/100", lambda g: g["them"]["D"] / 100),
        ("our knights released before 35 /4", lambda g: g["them"]["eKn35"] / 4), ("their tw1 (turn)", lambda g: g["them"]["tw1"]), ("their gap tw1->tw2", lambda g: min(g["them"]["gap12"], 30)),
        ("their adv1 = D - d(tw1, our barracks) /100", lambda g: (g["them"]["D"] - g["them"]["d1"]) / 100), ("their back2 = d(tw2)-d(tw1) /100", lambda g: (g["them"]["d2"] - g["them"]["d1"]) / 100)]
X = np.column_stack([np.array([f(g) for g in R], float) for _, f in cols])
b, s, r2 = ols(X, y)
print("   their kd0_49 ~ ...: R2 %.3f" % r2)
show([n for n, _ in cols], b, s)
cols2 = cols[:6]
X2 = np.column_stack([np.array([f(g) for g in R], float) for _, f in cols2])
b_, s_, r2_ = ols(X2, y)
print("   without their timing and geometry: R2 %.3f" % r2_)
# our offence against our own release turn: what a later barracks would cost in HP dealt
R2 = [g for g in P if g["rel1"] is not None and g["bk1"] is not None]
y = np.array([g["them"]["kd0_49"] for g in R2], float)
cols = [("const", lambda g: 1.0), ("oppRating", lambda g: g["rating"]), ("isV16", lambda g: 1.0 if g["ver"] == "v16" else 0.0), ("isV17", lambda g: 1.0 if g["ver"] == "v17" else 0.0), ("our release (turn)", lambda g: g["rel1"]),
        ("our release distance /100", lambda g: g["rel1dist"] / 100), ("their tw1 (turn)", lambda g: g["them"]["tw1"] if g["them"]["tw1"] is not None else 60)]
X = np.column_stack([np.array([f(g) for g in R2], float) for _, f in cols])
b, s, r2 = ols(X, y)
print("\n   the HP our knights take off their queen on turns 0-49 ~ our first release's turn and distance (n %d, R2 %.3f; our release turn mean %.1f sd %.1f)" % (len(R2), r2, mean([g["rel1"] for g in R2]), float(np.std([g["rel1"] for g in R2]))))
show([n for n, _ in cols], b, s)
y2 = np.array([g["them"]["kd0_49"] + g["them"]["kd50"] + g["them"]["kd75"] for g in R2], float)
b, s, r2 = ols(X, y2)
print("   the same for turns 0-99 (R2 %.3f)" % r2)
show([n for n, _ in cols], b, s)
