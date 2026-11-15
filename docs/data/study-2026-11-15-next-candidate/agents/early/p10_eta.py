"""The reach of an ETA-triggered early leave for the second tower on v17's Gold games (a paper counterfactual on the record).
Predicted contact from the opponent's release: c1_hat = eRel1 + TRAIN + (eRel1Dist - 250) / 100 (knights 100 a turn).
Rule E(minTops, margin): she leaves tower1 for the second site at
   L' = min(L, max(tower1 + 1 + minTops, eRel1 + 1, ceil(c1_hat - margin - travel)))
where L is the recorded leave turn and travel = tower2 - L the recorded walk (build turn included); tower2' = L' + travel.
Whole-window cap C(k): L' = L - k when the wave is known before then (eRel1 < L - k) and at least 6 - k top-ups remain.
Counts the games whose second tower would stand before the recorded first contact (d' <= -1), and the top-ups given up."""
import os
import pickle
import sys
from collections import Counter

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, ms, se_mean  # noqa: E402

f = pickle.load(open(os.path.join(HERE, "feat2-v17.pkl"), "rb"))
gap = pickle.load(open(os.path.join(HERE, "gap-v17.pkl"), "rb")).set_index("gid")
us = f[f.us == 1].set_index("gid").join(gap[["tops", "walk", "leave"]])
N = len(us)
wc = us[(us.c1 < 50) & us.tower2.notna() & us.tower1.notna() & us.eRel1.notna()].copy()
wc["d"] = wc.tower2 - wc.c1
wc["travel"] = wc.tower2 - wc.leave

# how good is the ETA?
for TRAIN in (4, 5, 6):
    hat = wc.eRel1 + TRAIN + (wc.eRel1Dist - 250) / 100.0
    err = wc.c1 - hat
    print("TRAIN=%d: c1 - c1_hat: mean %+.2f, SD %.2f, q10 %.1f, q50 %.1f, q90 %.1f; |err|<=1 in %.0f %%, <=2 in %.0f %%" % (
        TRAIN, err.mean(), err.std(), err.quantile(0.1), err.median(), err.quantile(0.9), 100 * (err.abs() <= 1).mean(), 100 * (err.abs() <= 2).mean()))
TRAIN = 5
wc["hat"] = wc.eRel1 + TRAIN + (wc.eRel1Dist - 250) / 100.0
print("games: %d with a contact before t50, both towers and an enemy release; d >= 0 now in %d (%.1f %% of all %d games); travel (leave -> tower2 built) %s; recorded top-ups %s" % (
    len(wc), (wc.d >= 0).sum(), 100 * (wc.d >= 0).sum() / N, N, ms(wc.travel), ms(wc.tops)))
PER = 5.7  # HP per converted game: the within-script estimate 5.68 +- 1.43 (p4_retro.py) and the cut 5.96 (3.67..8.25) (p3_rd.py)

print("\n== the ETA rule E(minTops, margin)")
print("| minTops | margin | games that leave earlier | of them d>=0 now | converted to d<=-1 | converted, %% of all games | HP a game at %.1f a conversion | top-ups given up a game (all games) | in games not converted | tower1 HP on leaving in the games that leave earlier | still d>=0 |" % PER)
for minTops in (2, 3, 4):
    for margin in (1, 2, 3):
        Lp = np.minimum(wc.leave, np.maximum.reduce([wc.tower1 + 1 + minTops, wc.eRel1 + 1, np.ceil(wc.hat - margin - wc.travel)]))
        early = Lp < wc.leave
        t2p = Lp + wc.travel
        dp = t2p - wc.c1
        conv = (wc.d >= 0) & (dp <= -1)
        lost = (wc.leave - Lp)
        topsLeft = wc.tops - lost
        hpLeave = 196 + 96 * topsLeft
        print("| %d | %d | %d (%.0f %%) | %d | %d | %.1f %% | %.2f | %.2f | %.2f | %.0f | %d |" % (
            minTops, margin, early.sum(), 100 * early.sum() / N, (early & (wc.d >= 0)).sum(), conv.sum(), 100 * conv.sum() / N, PER * conv.sum() / N, lost.sum() / N, lost[~conv].sum() / N,
            hpLeave[early].mean(), ((wc.d >= 0) & (dp >= 0)).sum()))

print("\n== the whole-window cap C(k) (WAVE_TOWER_HP's shape: k fewer top-ups whenever a wave is known to be coming)")
print("| k (top-ups skipped) | ~cap | games that leave earlier | converted to d<=-1 | %% of all games | HP a game at %.1f | top-ups given up a game | in games not converted |" % PER)
for k, cap in ((1, 600), (2, 500), (3, 400)):
    can = (wc.eRel1 < wc.leave - k) & (wc.tops >= k)
    Lp = np.where(can, wc.leave - k, wc.leave)
    dp = Lp + wc.travel - wc.c1
    conv = (wc.d >= 0) & (dp <= -1)
    lost = wc.leave - Lp
    print("| %d | %d | %d (%.0f %%) | %d | %.1f %% | %.2f | %.2f | %.2f |" % (k, cap, can.sum(), 100 * can.sum() / N, conv.sum(), 100 * conv.sum() / N, PER * conv.sum() / N, lost.sum() / N, lost[~conv].sum() / N))

# who cannot be converted at all: the contact comes before tower1 + 1 + 2 top-ups + travel
imp = wc[(wc.d >= 0) & (wc.tower1 + 1 + 2 + wc.travel >= wc.c1)]
print("\n  d>=0 games that even 2 top-ups cannot convert: %d (%.1f %% of all); their eRel1 %s, eRel1Dist %s, c1 %s, tower1 %s, kd0-49 %s, opening of the opponent: %s" % (
    len(imp), 100 * len(imp) / N, ms(imp.eRel1), ms(imp.eRel1Dist), ms(imp.c1), ms(imp.tower1), ms(imp.kd0_50), ""))
# a nearer site: the target's distance at the leave turn against the nearest free site
t, e, w = pickle.load(open(os.path.join(HERE, "raw-v17.pkl"), "rb"))
t = t[(t.us == 1) & (t.t < 40)]
rows = []
for gid, r in wc.iterrows():
    q = t[(t.gid == gid) & (t.t == r.leave)]
    if len(q):
        z = q.iloc[0]
        rows.append((gid, z.targetDist, z.nearFree, z.nearCovFree, z.cmd, z.what))
lv = pd.DataFrame(rows, columns=["gid", "targetDist", "nearFree", "nearCovFree", "cmd", "what"]).set_index("gid")
lv = lv[(lv.cmd == "B") & (lv.what == "TOWER")]
print("  at the leave turn (BUILD TOWER on a far site, n %d): the target is %.0f away (median %.0f), the nearest free site %.0f (median %.0f); the target is the nearest free site in %.0f %%; more than 60 farther (a turn) in %.0f %%, more than 120 in %.0f %%" % (
    len(lv), lv.targetDist.mean(), lv.targetDist.median(), lv.nearFree.mean(), lv.nearFree.median(), 100 * (lv.targetDist - lv.nearFree < 1).mean(),
    100 * (lv.targetDist - lv.nearFree > 60).mean(), 100 * (lv.targetDist - lv.nearFree > 120).mean()))
x = wc.join(lv, how="inner")
x["extra"] = x.targetDist - x.nearFree
for lab, m in (("d<=-1", x.d <= -1), ("d>=0", x.d >= 0)):
    g = x[m]
    print("    %s: n %d, target %.0f away, nearest free %.0f, extra %.0f; extra > 60 in %.0f %%" % (lab, len(g), g.targetDist.mean(), g.nearFree.mean(), g.extra.mean(), 100 * (g.extra > 60).mean()))
g = x[(x.d >= 0) & (x.d <= 1) & (x.extra > 60)]
print("    d in {0,1} with a free site more than a turn nearer: %d games (%.1f %% of all)" % (len(g), 100 * len(g) / N))
g = x[(x.d >= 0) & (x.d <= 2) & (x.extra > 120)]
print("    d in {0,1,2} with a free site more than two turns nearer: %d games (%.1f %% of all)" % (len(g), 100 * len(g) / N))
