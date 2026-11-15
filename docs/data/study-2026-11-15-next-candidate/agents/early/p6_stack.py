"""The second lever: the knights that stack (8+ alive at once) against two towers on turns 25-49.
HP per contact turn by knights near x cover; games by the peak number of enemy knights within 500/800 before turn 50;
what stands when the peak comes; top-ups of the second tower vs a third tower."""
import os
import pickle
import sys
from collections import Counter

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, boot_ci, boot_diff, logit_fit, ols, se_mean, show, ms  # noqa: E402
from features2 import act  # noqa: E402

name = sys.argv[1] if len(sys.argv) > 1 else "v17"
f = pickle.load(open(os.path.join(HERE, "feat2-%s.pkl" % name), "rb"))
t, e, w = pickle.load(open(os.path.join(HERE, "raw-%s.pkl" % name), "rb"))
us = f[f.us == 1].set_index("gid")
n = len(us)
tu = t[(t.us == 1) & (t.t < 75)].copy()

print("== %s: HP per contact turn, turns 20-49, by enemy knights within 500 x own towers covering the queen (turns a game; HP a turn)" % name)
x = tu[(tu.t >= 20) & (tu.t < 50) & (tu.k250 > 0)]
kb = pd.cut(x.k500, [0, 2, 4, 6, 99], labels=["1-2", "3-4", "5-6", "7+"])
cb = np.minimum(x.towersCov, 3)
tab = x.groupby([kb, cb], observed=True).kd.agg(["count", "mean", "sum"])
for (k, c), r in tab.iterrows():
    print("  knights<=500 %s, cover %d: %.2f turns a game, %.2f HP a turn, %.2f HP a game" % (k, c, r["count"] / n, r["mean"], r["sum"] / n))
print("  by knights within 500 alone: %s" % ", ".join("%s: %.2f turns, %.2f HP/turn, %.2f HP/game" % (k, len(g) / n, g.kd.mean(), g.kd.sum() / n) for k, g in x.groupby(kb, observed=True)))
print("  by knights within 250 alone: %s" % ", ".join("%d: %.2f turns, %.2f HP/turn, %.2f HP/game" % (k, len(g) / n, g.kd.mean(), g.kd.sum() / n) for k, g in x.groupby(np.minimum(x.k250, 6))))
print("  by enemy knights alive on the board: %s" % ", ".join("%s: %.2f turns, %.2f HP/turn, %.2f HP/game" % (k, len(g) / n, g.kd.mean(), g.kd.sum() / n)
                                                        for k, g in x.groupby(pd.cut(x.eKnights, [0, 4, 8, 12, 99], labels=["1-4", "5-8", "9-12", "13+"]), observed=True)))

# ---- per game: the peak of enemy knights alive / within 500 before turn 50
g50 = tu[tu.t < 50].groupby("gid")
peak = pd.DataFrame({"peakAlive": g50.eKnights.max(), "peak500": g50.k500.max(), "peak800": g50.k800.max(), "peak250": g50.k250.max()})
us = us.join(peak)
print("\n== games by the peak number of enemy knights alive at once before turn 50")
print("| peak alive | games | kd 0-49 | kd 25-49 | won | less rating-expected | rating | c1 | T at c1 | eRel1 | eRel1Dist | releases<50 | kd 50-74 |")
b, se, _, _ = logit_fit(us[["rating"]].values, us.won.values)
us["pexp"] = 1 / (1 + np.exp(-(b[0] + b[1] * us.rating)))
for lo, hi, lab in ((0, 1, "0"), (1, 5, "1-4"), (5, 7, "5-6"), (7, 9, "7-8"), (9, 13, "9-12"), (13, 99, "13+")):
    g = us[(us.peakAlive >= lo) & (us.peakAlive < hi)]
    if len(g):
        print("| %s | %d (%.0f %%) | %s | %s | %.0f %% | %+.1f | %.2f | %.1f | %.2f | %.1f | %.0f | %.2f | %s |" % (
            lab, len(g), 100 * len(g) / n, ms(g.kd0_50), ms(g.kd25_50), 100 * g.won.mean(), 100 * (g.won - g.pexp).mean(), g.rating.mean(), g.c1.mean(), g.c1T.mean(), g.eRel1.mean(), g.eRel1Dist.mean(),
            g.eKn50.mean() / 4, ms(g.kd50_75)))
print("| peak within 500 | games | kd 0-49 | won | less expected | T at c1 |")
for lo, hi, lab in ((0, 1, "0"), (1, 3, "1-2"), (3, 5, "3-4"), (5, 7, "5-6"), (7, 99, "7+")):
    g = us[(us.peak500 >= lo) & (us.peak500 < hi)]
    if len(g):
        print("| %s | %d (%.0f %%) | %s | %.0f %% | %+.1f | %.2f |" % (lab, len(g), 100 * len(g) / n, ms(g.kd0_50), 100 * g.won.mean(), 100 * (g.won - g.pexp).mean(), g.c1T.mean()))
# 2x2: towers at c1 (1 vs 2) x peak alive (<=4 vs >=5)
print("\n== 2x2: towers at the first contact x knights stacking (peak alive before t50)")
for T in (1, 2):
    for lo, hi, lab in ((1, 5, "<=4"), (5, 9, "5-8"), (9, 99, "9+")):
        g = us[(us.c1 < 50) & (us.c1T == T) & (us.peakAlive >= lo) & (us.peakAlive < hi)]
        if len(g):
            print("  %d tower(s), peak %s: n %d (%.0f %%), kd0-49 %s, won %.0f %% (%+.1f), c1 %.1f, eRel1 %.1f dist %.0f, sum HP share %.0f %%" % (
                T, lab, len(g), 100 * len(g) / n, ms(g.kd0_50), 100 * g.won.mean(), 100 * (g.won - g.pexp).mean(), g.c1.mean(), g.eRel1.mean(), g.eRel1Dist.mean(),
                100 * g.kd0_50.sum() / us.kd0_50.sum()))

# ---- the state when the stack arrives: first turn with >= 5 knights within 800 (before t50)
print("\n== the state on the first turn with 5+ enemy knights within 800 of the queen (before t50)")
rows = []
for gid, q in tu[tu.t < 50].groupby("gid"):
    q = q.sort_values("t")
    z = q[q.k800 >= 5]
    if len(z):
        r = z.iloc[0]
        after = q[q.t >= r.t]
        rows.append({"gid": gid, "t": int(r.t), "T": int(r["T"]), "cov": int(r.towersCov), "thp": int(r.thpSum), "minTHp": int(r.minTHp), "act": act(r), "hpAfter": int(after.kd.sum()),
                     "nearCovFree": float(r.nearCovFree), "covFree": int(r.covFree), "k250": int(r.k250), "k500": int(r.k500)})
st = pd.DataFrame(rows).set_index("gid")
st = st.join(us[["tower3", "tw2Hp30", "tw2Hp40", "won", "pexp", "rating", "c1", "tower2"]])
print("  games %d (%.0f %%); turn %s; towers %s; tower HP sum %s; weakest tower %s; HP lost from then to t49 %s" % (len(st), 100 * len(st) / n, ms(st.t), ms(st["T"]), ms(st.thp), ms(st.minTHp), ms(st.hpAfter)))
print("  activity then:", Counter(st.act).most_common())
print("  a free site under own cover: %.0f %%, nearest %.0f away" % (100 * (st.covFree > 0).mean(), st[st.nearCovFree >= 0].nearCovFree.mean()))
print("  | towers when the stack arrives | games | HP from then to t49 | won | less expected | weakest tower HP | tower3 turn |")
for T in (1, 2, 3):
    g = st[(st["T"] == T) if T < 3 else (st["T"] >= 3)]
    if len(g):
        print("  | %s | %d | %s | %.0f %% | %+.1f | %.0f | %.1f |" % ("3+" if T == 3 else T, len(g), ms(g.hpAfter), 100 * g.won.mean(), 100 * (g.won - g.pexp).mean(), g.minTHp.mean(), g.tower3.mean()))
two = st[st["T"] == 2]
print("  two towers when the stack arrives, by the weakest tower's HP:")
for lo, hi in ((0, 300), (300, 500), (500, 700), (700, 801)):
    g = two[(two.minTHp >= lo) & (two.minTHp < hi)]
    if len(g):
        print("    weakest %d-%d: n %d, HP after %s, won %.0f %% (%+.1f), turn %.1f" % (lo, hi - 1, len(g), ms(g.hpAfter), 100 * g.won.mean(), 100 * (g.won - g.pexp).mean(), g.t.mean()))
print("  two towers when the stack arrives, by when the third tower is built relative to the arrival:")
d3 = two.tower3 - two.t
for lo, hi in ((-99, 3), (3, 7), (7, 12), (12, 20), (20, 999)):
    g = two[(d3 >= lo) & (d3 < hi)]
    if len(g):
        print("    tower3 %d..%d turns after: n %d, HP after %s, won %.0f %% (%+.1f)" % (lo, hi - 1, len(g), ms(g.hpAfter), 100 * g.won.mean(), 100 * (g.won - g.pexp).mean()))

# ---- the turns from the second tower to the third: top-ups of tower2 and their HP
print("\n== from the second tower to the third (us): what the turns go to")
tu["act"] = [act(r) for r in tu.itertuples()]
acts = Counter()
tops2 = []
m = 0
for gid, q in tu.groupby("gid"):
    r = us.loc[gid]
    if r.tower2 != r.tower2:
        continue
    t3 = r.tower3 if r.tower3 == r.tower3 else 75
    seg = q[(q.t > r.tower2) & (q.t < min(t3, 75))]
    acts.update(seg.act)
    tops2.append((seg.act == "topup").sum())
    m += 1
tot = sum(acts.values())
print("  turns from tower2 to tower3 (cut at 75): %.1f a game: %s" % (tot / m, ", ".join("%s %.1f" % (k, v / m) for k, v in acts.most_common(8))))
print("  top-ups between tower2 and tower3: mean %.1f, median %.0f" % (np.mean(tops2), np.median(tops2)))
x = tu[(tu.t >= 25) & (tu.t < 50) & (tu.act == "topup")]
print("  top-ups on t25-49 by the touched tower's HP: %s" % ", ".join("%s: %.2f a game" % (k, len(g) / n) for k, g in x.groupby(pd.cut(x.touchHp, [0, 300, 500, 600, 700, 801], right=False), observed=True)))
print("  top-ups on t25-49 by knights: threat(<=250) %.2f, 250-500 %.2f, 500-800 %.2f, none within 800 %.2f a game" % (
    (x.k250 > 0).sum() / n, ((x.k250 == 0) & (x.k500 > 0)).sum() / n, ((x.k500 == 0) & (x.k800 > 0)).sum() / n, (x.k800 == 0).sum() / n))
x = tu[(tu.t >= 25) & (tu.t < 50)]
print("  T on turns 25-49: %s" % ", ".join("T=%d: %.1f turns" % (k, len(g) / n) for k, g in x.groupby(np.minimum(x["T"], 4))))
