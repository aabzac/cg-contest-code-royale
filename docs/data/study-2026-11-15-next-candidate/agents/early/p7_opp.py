"""(6) The opponents' side: how opponents (by rating band) meet OUR first wave, beside how we meet theirs in the same games."""
import os
import pickle
import sys
from collections import Counter

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, boot_ci, boot_diff, logit_fit, ols, se_mean, show, ms  # noqa: E402

name = sys.argv[1] if len(sys.argv) > 1 else "v17"
f = pickle.load(open(os.path.join(HERE, "feat2-%s.pkl" % name), "rb"))
us = f[f.us == 1].set_index("gid")
th = f[f.us == 0].set_index("gid")
BANDS = (("below 17", -99, 17), ("17-20", 17, 20), ("20-22", 20, 22), ("22-24", 22, 24), ("24 and up", 24, 99), ("22 and up", 22, 99), ("all", -99, 99))


def med(x):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    return np.median(x) if len(x) else float("nan")


print("== %s: by the opponent's rating: THEM (meeting our first wave) | US (meeting theirs), same games" % name)
print("| band | games | we won | kd0-49 them / us | kd25-49 them / us | kd50-99 them / us | c1 them / us | towers at c1 them / us | 1 tower or none at c1 % them / us | tower1 turn them / us | tower2 turn them / us | tower3 them / us | barracks them / us | release1 turn them / us | release dist (to the other queen) theirs / ours | releases<50 theirs / ours | mines t50 them / us | income t50 them / us | tower HP t50 them / us |")
for lab, lo, hi in BANDS:
    g = us[(us.rating >= lo) & (us.rating < hi)]
    o = th.loc[g.index]
    if not len(g):
        continue
    print("| %s | %d | %.0f %% | %.1f / %.1f | %.1f / %.1f | %.1f / %.1f | %.0f / %.0f | %.2f / %.2f | %.0f / %.0f | %.0f / %.0f | %.0f / %.0f | %.0f / %.0f | %.0f / %.0f | %.0f / %.0f | %.0f / %.0f | %.2f / %.2f | %.2f / %.2f | %.2f / %.2f | %.0f / %.0f |" % (
        lab, len(g), 100 * g.won.mean(), o.kd0_50.mean(), g.kd0_50.mean(), o.kd25_50.mean(), g.kd25_50.mean(), o.kd50_100.mean(), g.kd50_100.mean(), med(o.c1), med(g.c1),
        o.c1T[o.c1 < 50].mean(), g.c1T[g.c1 < 50].mean(), 100 * (o.c1T[o.c1 < 50] <= 1).mean(), 100 * (g.c1T[g.c1 < 50] <= 1).mean(), med(o.tower1), med(g.tower1), med(o.tower2), med(g.tower2),
        med(o.tower3), med(g.tower3), med(o.barr1), med(g.barr1), med(o.rel1), med(g.rel1), o.rel1Dist.mean(), g.rel1Dist.mean(), o.relBefore50.mean(), g.relBefore50.mean(),
        o.M50.mean(), g.M50.mean(), o.inc50.mean(), g.inc50.mean(), o.thp50.mean(), g.thp50.mean()))

print("\n== THEM by rating band: the state at their first contact with our wave and what the contact turns cost")
print("| band | games with c1<50 | class at c1: standing/walking/kiting % | activity the turn before: topup / walk>newTower / buildTower / mine-related / move % | HP per contact turn <t50: topup / walk / kite | contact turns <t50 | share of contact turns kiting | cover on contact turns 0/1/2/3+ % |")
for lab, lo, hi in BANDS:
    g = us[(us.rating >= lo) & (us.rating < hi)]
    o = th.loc[g.index]
    oc = o[o.c1 < 50]
    if not len(oc):
        continue
    cc = Counter(oc.c1Class)
    pa = Counter(oc.c1ActPrev)
    mine = sum(v for k, v in pa.items() if k and ("ine" in k or k == "upgrade"))
    tt = o.con_topup.sum(); tw = o.con_walk.sum(); tk = o.con_kite.sum(); tb = o.con_buildTower.sum(); to = o.con_other.sum()
    tot = tt + tw + tk + tb + to
    cov = [o["tCov%d" % c].sum() for c in range(4)]
    print("| %s | %d | %.0f/%.0f/%.0f | %.0f / %.0f / %.0f / %.0f / %.0f | %.2f / %.2f / %.2f | %.1f | %.0f %% | %s |" % (
        lab, len(oc), 100 * cc["standing"] / len(oc), 100 * cc["walking"] / len(oc), 100 * cc["kiting"] / len(oc),
        100 * pa["topup"] / len(oc), 100 * pa["walk>newTower"] / len(oc), 100 * pa["buildTower"] / len(oc), 100 * mine / len(oc), 100 * pa["move"] / len(oc),
        o.con_topupHp.sum() / max(1, tt), o.con_walkHp.sum() / max(1, tw), o.con_kiteHp.sum() / max(1, tk), tot / len(o), 100 * tk / max(1, tot),
        "/".join("%.0f" % (100 * c / max(1, sum(cov))) for c in cov)))
print("\n== US by the same bands")
for lab, lo, hi in BANDS:
    g = us[(us.rating >= lo) & (us.rating < hi)]
    oc = g[g.c1 < 50]
    if not len(oc):
        continue
    cc = Counter(oc.c1Class)
    pa = Counter(oc.c1ActPrev)
    tt = g.con_topup.sum(); tw = g.con_walk.sum(); tk = g.con_kite.sum(); tb = g.con_buildTower.sum(); to = g.con_other.sum()
    tot = tt + tw + tk + tb + to
    cov = [g["tCov%d" % c].sum() for c in range(4)]
    print("| %s | %d | %.0f/%.0f/%.0f | %.0f / %.0f / %.0f / - / %.0f | %.2f / %.2f / %.2f | %.1f | %.0f %% | %s |" % (
        lab, len(oc), 100 * cc["standing"] / len(oc), 100 * cc["walking"] / len(oc), 100 * cc["kiting"] / len(oc),
        100 * pa["topup"] / len(oc), 100 * pa["walk>newTower"] / len(oc), 100 * pa["buildTower"] / len(oc), 100 * pa["move"] / len(oc),
        g.con_topupHp.sum() / max(1, tt), g.con_walkHp.sum() / max(1, tw), g.con_kiteHp.sum() / max(1, tk), tot / len(g), 100 * tk / max(1, tot),
        "/".join("%.0f" % (100 * c / max(1, sum(cov))) for c in cov)))

# ---- the opponents who lose the least to our first wave: who are they and what do they do
print("\n== opponents rated 22+: openings and what our first wave does to each")
g = us[us.rating >= 22]
o = th.loc[g.index]
print("  openings (first 4 builds):", Counter(o.open).most_common(8))
for op, cnt in Counter(o.open).most_common(5):
    x = o[o.open == op]
    print("    %s: n %d, their kd0-49 %.1f, our kd0-49 %.1f, we won %.0f %%, their tower1 %.0f, tower2 %.0f, towers at c1 %.2f, their release %.0f from %.0f" % (
        op, cnt, x.kd0_50.mean(), g.loc[x.index].kd0_50.mean(), 100 * g.loc[x.index].won.mean(), med(x.tower1), med(x.tower2), x.c1T[x.c1 < 50].mean(), med(x.rel1), x.rel1Dist.mean()))
print("  by opponent (22+, >= 3 games): pseudo, games, rating, we won, their kd0-49, our kd0-49, their towers at c1, their tower2 turn, their release turn/dist, knights<50, their kd per contact turn")
for p, x in sorted(g.groupby("opp"), key=lambda kv: -len(kv[1])):
    if len(x) < 3:
        continue
    y = th.loc[x.index]
    ct = y.contactTurns50.sum()
    print("    %-18s n %d  r %.1f  won %3.0f %%  them %.1f  us %.1f  T@c1 %.2f  t2 %.0f  rel %.0f/%.0f  kn<50 %.1f  HP/contact turn them %.2f us %.2f  their kiting share %.0f %%" % (
        p, len(x), x.rating.mean(), 100 * x.won.mean(), y.kd0_50.mean(), x.kd0_50.mean(), y.c1T[y.c1 < 50].mean(), med(y.tower2), med(y.rel1), y.rel1Dist.mean(), x.eKn50.mean(),
        y.kd0_50.sum() / max(1, ct), x.kd0_50.sum() / max(1, x.contactTurns50.sum()), 100 * y.con_kite.sum() / max(1, ct)))

# ---- the difference our kd - their kd by band and its relation to the result
print("\n== the early exchange: (their kd0-49) - (our kd0-49) by band, and the HP lead at t50")
for lab, lo, hi in BANDS:
    g = us[(us.rating >= lo) & (us.rating < hi)]
    o = th.loc[g.index]
    d = o.kd0_50.values - g.kd0_50.values
    print("  %s: n %d, exchange %+.1f +- %.1f HP in our favour; we lose more in %.0f %% of games; HP lead at t50 (ours - theirs) %+.1f; start HP %.1f" % (
        lab, len(g), d.mean(), se_mean(d), 100 * (d < 0).mean(), (g.hp50 - o.hp50).mean(), g.startHp.mean()))

# ---- opponents' towers at their first contact vs their HP (does the same 1-vs-2 split hold for them?)
print("\n== THEM: towers at their first contact with our wave")
oc = th[th.c1 < 50]
for T in (0, 1, 2, 3):
    g = oc[(oc.c1T == T) if T < 3 else (oc.c1T >= 3)]
    print("  %s towers: n %d (%.0f %%), their kd0-49 %s, they won %.0f %%, rating %.2f, c1 %.1f" % ("3+" if T == 3 else T, len(g), 100 * len(g) / len(oc), ms(g.kd0_50), 100 * g.won.mean(), g.rating.mean(), g.c1.mean()))
d = oc.tower2 - oc.c1
for lab, m in (("their t2 3+ before c1", d <= -3), ("1-2 before", (d >= -2) & (d <= -1)), ("0-2 after", (d >= 0) & (d <= 2)), ("3+ after or never", (d >= 3) | d.isna())):
    g = oc[m]
    print("  %s: n %d, their kd0-49 %s, they won %.0f %%, rating %.2f" % (lab, len(g), ms(g.kd0_50), 100 * g.won.mean(), g.rating.mean()))
