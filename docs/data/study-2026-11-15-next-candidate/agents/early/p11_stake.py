"""What lever 1 is worth in games and rating points, three ways:
 (a) logit(won ~ rating + after [+ controls]) on v17's games with a contact: set after=0 in the converted games, sum the change in P(win);
 (b) HP saved x the v17 price per HP (logit, p1_dist.py);
 (c) HP saved x 0.67 rating points per HP (the proxy's fitted scale on turns 0-99, docs/data/pv7-2026-11-15/README.md).
One flipped game in 270 = 0.05 rating points (the task's figure, Gold scale 3.14)."""
import os
import pickle
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, logit_fit  # noqa: E402

f = pickle.load(open(os.path.join(HERE, "feat2-v17.pkl"), "rb"))
gap = pickle.load(open(os.path.join(HERE, "gap-v17.pkl"), "rb")).set_index("gid")
us = f[f.us == 1].set_index("gid").join(gap[["tops", "walk", "leave"]])
th = f[f.us == 0].set_index("gid")
us["dealt"] = th.kd0_50
N = len(us)
wc = us[(us.c1 < 50) & us.tower2.notna() & us.tower1.notna() & us.eRel1.notna()].copy()
wc["d"] = wc.tower2 - wc.c1
wc["after"] = (wc.d >= 0).astype(float)
wc["travel"] = wc.tower2 - wc.leave
wc["hat"] = wc.eRel1 + 5 + (wc.eRel1Dist - 250) / 100.0
PER, PER_SE = 5.68, 1.43


def sets():
    out = {}
    out["all d>=0 games (upper bound)"] = wc.d >= 0
    for k in (1, 2, 3):
        can = (wc.eRel1 < wc.leave - k) & (wc.tops >= k)
        out["whole-window cap, %d fewer top-ups" % k] = (wc.d >= 0) & can & (wc.d - k <= -1)
    for minTops, margin in ((2, 2), (2, 3), (3, 2), (3, 3)):
        Lp = np.minimum(wc.leave, np.maximum.reduce([wc.tower1 + 1 + minTops, wc.eRel1 + 1, np.ceil(wc.hat - margin - wc.travel)]))
        out["ETA rule, min %d top-ups, margin %d" % (minTops, margin)] = (wc.d >= 0) & ((Lp + wc.travel - wc.c1) <= -1)
    return out


S = sets()
for ctrl_label, cols in (("rating + after", ["rating", "after"]), ("rating + after + c1 + eRel1Dist + eKn35 + eKn50 + startHp", ["rating", "after", "c1", "eRel1Dist", "eKn35", "eKn50", "startHp"])):
    X = wc[cols].values.astype(float)
    y = wc.won.values
    b, se, names, ll = logit_fit(X, y, cols)
    ia = cols.index("after") + 1
    print("== logit(won ~ %s) on %d games: after = %+.3f +- %.3f" % (ctrl_label, len(wc), b[ia], se[ia]))
    rnd = np.random.default_rng(1)
    boots = []
    for _ in range(1000):
        i = rnd.integers(0, len(y), len(y))
        try:
            bb = logit_fit(X[i], y[i])[0]
            boots.append(bb)
        except Exception:
            pass
    for label, m in S.items():
        def dw(bv):
            eta = bv[0] + X @ bv[1:]
            p0 = 1 / (1 + np.exp(-eta))
            X2 = X.copy()
            X2[m.values, ia - 1] = 0
            p1 = 1 / (1 + np.exp(-(bv[0] + X2 @ bv[1:])))
            return (p1 - p0).sum()
        v = dw(b)
        bs = np.sort([dw(bb) for bb in boots])
        print("  %-42s %3d games (%.1f %% of 270): %+.1f wins (95 %% %+.1f..%+.1f) = %+.2f rating points (%+.2f..%+.2f)" % (
            label, m.sum(), 100 * m.sum() / N, v, bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs))], 0.05 * v, 0.05 * bs[int(0.025 * len(bs))], 0.05 * bs[int(0.975 * len(bs))]))

print("\n== by HP: conversions x %.2f +- %.2f HP (within-script estimate), priced at the v17 logit price and at the proxy's 0.67 points an HP" % (PER, PER_SE))
Xp = us[["rating", "kd0_50", "dealt"]].values.astype(float)
bp, sep, _, _ = logit_fit(Xp, us.won.values)
p = 1 / (1 + np.exp(-(bp[0] + Xp @ bp[1:])))
print("  v17 price: %.3f +- %.3f logit an HP" % (bp[2], sep[2]))
for label, m in S.items():
    gids = wc.index[m.values]
    hp = PER * len(gids) / N
    # change P(win) in the converted games by removing PER HP there
    X2 = us[["rating", "kd0_50", "dealt"]].astype(float).copy()
    X2.loc[gids, "kd0_50"] = np.maximum(0, X2.loc[gids, "kd0_50"] - PER)
    p2 = 1 / (1 + np.exp(-(bp[0] + X2.values.astype(float) @ bp[1:])))
    dwins = (p2 - p).sum()
    print("  %-42s %.2f HP a game (+- %.2f): %+.1f wins = %+.2f points by the logit price; %+.2f points at 0.67 an HP" % (label, hp, PER_SE * len(gids) / N, dwins, 0.05 * dwins, 0.67 * hp))

# what the d>=0 games look like by result
g = wc[wc.d >= 0]
h = wc[wc.d <= -1]
print("\n== results: d>=0 games (%d): won %.1f %%, died %.1f %%, lost race %.1f %%; d<=-1 games (%d): won %.1f %%, died %.1f %%, lost race %.1f %%" % (
    len(g), 100 * g.won.mean(), 100 * g.died.mean(), 100 * ((g.won == 0) & (g.died == 0)).mean(), len(h), 100 * h.won.mean(), 100 * h.died.mean(), 100 * ((h.won == 0) & (h.died == 0)).mean()))
lost = us[us.won == 0]
lr = lost[lost.died == 0]
print("   of v17's %d losses, %d are d>=0 games (%.0f %%); of its %d lost races, %d (%.0f %%); of its %d deaths, %d" % (
    len(lost), lost.index.isin(g.index).sum(), 100 * lost.index.isin(g.index).mean(), len(lr), lr.index.isin(g.index).sum(), 100 * lr.index.isin(g.index).mean(),
    (us.died == 1).sum(), us[us.died == 1].index.isin(g.index).sum()))
# lost races within 10 HP that are d>=0 and lost >= 5 HP more than the d<=-1 mean
close = lr[(lr.endHp - th.loc[lr.index].endHp) >= -10]
print("   lost races within 10 HP: %d; of them d>=0: %d; with kd0-49 >= 6: %d" % (len(close), close.index.isin(g.index).sum(), (close.kd0_50 >= 6).sum()))
print("   lost races within 6 HP: %d; of them d>=0: %d" % (((lr.endHp - th.loc[lr.index].endHp) >= -6).sum(), lr[(lr.endHp - th.loc[lr.index].endHp) >= -6].index.isin(g.index).sum()))
