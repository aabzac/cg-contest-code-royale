"""The opponents that lose the least to our first wave: timeline and behaviour (us=0 rows), any rating; and the M-B-T-T style."""
import os
import pickle
import sys
from collections import Counter

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, logit_fit, ms, se_mean  # noqa: E402
from features2 import act  # noqa: E402

f = pd.concat([pickle.load(open(os.path.join(HERE, "feat2-%s.pkl" % v), "rb")) for v in ("v17", "v16")])
us = f[f.us == 1].set_index("gid")
th = f[f.us == 0].set_index("gid")


def med(x):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    return np.median(x) if len(x) else float("nan")


print("== opponents with >= 5 games in v16+v17 (540 games), sorted by their HP lost to our knights on turns 0-49")
rows = []
for p, y in th.groupby("opp"):
    if len(y) < 5:
        continue
    x = us.loc[y.index]
    ct = y.contactTurns50.sum()
    rows.append((y.kd0_50.mean(), p, len(y), y.rating.mean(), 100 * x.won.mean(), x.kd0_50.mean(), y.c1T[y.c1 < 50].mean(), med(y.mine2), med(y.barr1), med(y.tower1), med(y.tower2), med(y.tower3), med(y.rel1), y.rel1Dist.mean(),
                 y.kd0_50.sum() / max(1, ct), ct / len(y), 100 * y.con_kite.sum() / max(1, ct), Counter(y.open).most_common(1)[0][0], y.thp25.mean(), y.M25.mean(), y.kd50_100.mean()))
rows.sort()
print("| opponent | games | rating | we won | their kd0-49 | our kd0-49 | their towers at c1 | mine2 | barracks | tower1 | tower2 | tower3 | release turn | release dist | their HP/contact turn | contact turns | kiting share | usual opening | tower HP t25 | mines t25 | their kd50-99 |")
for r in rows:
    print("| %s | %d | %.1f | %.0f %% | %.1f | %.1f | %.2f | %.0f | %.0f | %.0f | %.0f | %.0f | %.0f | %.0f | %.2f | %.1f | %.0f %% | %s | %.0f | %.2f | %.1f |" % (
        r[1], r[2], r[3], r[4], r[0], r[5], r[6], r[7], r[8], r[9], r[10], r[11], r[12], r[13], r[14], r[15], r[16], r[17], r[18], r[19], r[20]))

# all games: opponents' kd0-49 by their second tower's turn and opening
print("\n== THEM (540 games): their kd0-49 to our first wave by the turn their second tower is built")
for lo, hi in ((0, 18), (18, 21), (21, 24), (24, 27), (27, 31), (31, 999)):
    g = th[(th.tower2.fillna(998) >= lo) & (th.tower2.fillna(998) < hi)]
    if len(g):
        x = us.loc[g.index]
        b = "%.0f %%" % (100 * x.won.mean())
        print("  tower2 at t%d-%d: n %d, their kd0-49 %s, their c1 %.1f, towers at c1 %.2f, rating %.2f, we won %s, our kd0-49 %.1f, their release %.0f, their mines t25 %.2f income t50 %.2f" % (
            lo, hi - 1, len(g), ms(g.kd0_50), g.c1.mean(), g.c1T[g.c1 < 50].mean(), g.rating.mean(), b, x.kd0_50.mean(), med(g.rel1), g.M25.mean(), g.inc50.mean()))
print("\n== THEM by opening (first 4 builds), 540 games")
for op, cnt in Counter(th.open).most_common(8):
    g = th[th.open == op]
    x = us.loc[g.index]
    print("  %s: n %d, rating %.2f, their kd0-49 %s, towers at c1 %.2f, tower1 %.0f tower2 %.0f, release %.0f from %.0f; we won %.0f %%, our kd0-49 %.1f; their income t50 %.2f, t100 %.2f" % (
        op, cnt, g.rating.mean(), ms(g.kd0_50), g.c1T[g.c1 < 50].mean(), med(g.tower1), med(g.tower2), med(g.rel1), g.rel1Dist.mean(), 100 * x.won.mean(), x.kd0_50.mean(), g.inc50.mean(), g.inc100.mean()))
# logit: do we lose more often to opponents whose second tower is early (their defence), at equal rating?
d = th.copy()
d["weWon"] = us.loc[d.index].won.values
d["t2early"] = (d.tower2.fillna(99) <= 20).astype(float)
d["twoAtC1"] = (d.c1T.fillna(0) >= 2).astype(float)
for cols in (["rating", "t2early"], ["rating", "twoAtC1"], ["rating", "kd0_50"]):
    b, se, names, ll = logit_fit(d[cols].values, d.weWon.values, cols)
    print("  logit(we won) ~ %s: %s" % (" + ".join(cols), ", ".join("%s %+.3f +- %.3f" % (n, c, s) for n, c, s in zip(names[1:], b[1:], se[1:]))))
