"""Intervals for the numbers quoted: v17's Gold games (bootstrap over games, 2000 resamples, seed 1)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, fm, se  # noqa: E402
import s8_fwd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
m, t, e, w = load("v17")
GT = pd.read_pickle(os.path.join(HERE, "gt-v17.pkl"))
n = len(m)
u = t[t.us == 1]
o = t[t.us == 0]
for T in (100, 150, 200):
    a = u[u.t == T].set_index("gid").income
    b = o[o.t == T].set_index("gid").income
    d = (a - b).dropna()
    print("income at t%d: us %.2f them %.2f, difference %s (n=%d)" % (T, a.mean(), b.mean(), fm(d), len(d)))
ea = u.groupby("gid").income.sum()
eb = o.groupby("gid").income.sum()
print("gold earned a game: us %s them %s; from t100 (games reaching it): us %s them %s" % (fm(ea, f="%.0f"), fm(eb, f="%.0f"), fm(u[u.t >= 100].groupby("gid").income.sum(), f="%.0f"), fm(o[o.t >= 100].groupby("gid").income.sum(), f="%.0f")))
races = m[(m.race == 1) & (m.removed == 0)].copy()
races["needed"] = np.where(races.oseat == 1, -races.margin + 1, -races.margin)
lc = races[(races.won == 0) & (races.needed <= 10)]
wc = races[(races.won == 1) & (races.margin <= 10)]
g249 = u[u.t == 249].set_index("gid").gold
print("gold at turn 249: lost close races %s (>=80: %d of %d), won close races %s (>=80: %d of %d); all lost races >=80: %d of %d; all won races %d of %d" % (
    fm(g249.loc[lc.gid], f="%.0f"), (g249.loc[lc.gid] >= 80).sum(), len(lc), fm(g249.loc[wc.gid], f="%.0f"), (g249.loc[wc.gid] >= 80).sum(), len(wc),
    (g249.loc[races[races.won == 0].gid] >= 80).sum(), (races.won == 0).sum(), (g249.loc[races[races.won == 1].gid] >= 80).sum(), (races.won == 1).sum()))
for lab, x in (("lost close", lc), ("won close", wc)):
    for lo, hi in ((150, 175), (175, 200), (200, 250), (100, 250)):
        a = u[u.gid.isin(x.gid) & (u.t >= lo) & (u.t < hi)].groupby("gid").kd.sum().reindex(x.gid).fillna(0)
        b = o[o.gid.isin(x.gid) & (o.t >= lo) & (o.t < hi)].groupby("gid").kd.sum().reindex(x.gid).fillna(0)
        print("  %s t%d-%d: we lose %s, they lose %s; games where we lose 5+: %d" % (lab, lo, hi - 1, fm(a), fm(b), (a >= 5).sum()))
# income in close races at t150 and t200
for T in (150, 200):
    a = u[u.t == T].set_index("gid").income
    b = o[o.t == T].set_index("gid").income
    print("income at t%d: lost close us %s them %s | won close us %s them %s" % (T, fm(a.loc[lc.gid]), fm(b.loc[lc.gid]), fm(a.loc[wc.gid]), fm(b.loc[wc.gid])))
# forward releases: distribution of pre in lost races
D = s8_fwd.doubles(GT, dict(zip(m.gid, m.res)))
dd = D[D.nb >= 2]
x = dd[dd.res.isin(["lost race", "tie-lost"])]
print("doubles in lost races n=%d: P(pre>=1) %.2f, >=2 %.2f, >=3 %.2f, >=5 %.2f; P(total>=1) %.2f, >=3 %.2f, >=5 %.2f" % (len(x), (x.pre >= 1).mean(), (x.pre >= 2).mean(), (x.pre >= 3).mean(), (x.pre >= 5).mean(),
      (x.tot >= 1).mean(), (x.tot >= 3).mean(), (x.tot >= 5).mean()))
ss = D[(D.nb == 1) & (D.t >= 100)]
for lab, y in (("lost races", ss[ss.res.isin(["lost race", "tie-lost"])]), ("won races", ss[ss.res == "won race"])):
    print("singles from t100 in %s: n=%d total %s dist %.0f" % (lab, len(y), fm(y.tot), y["df"].mean()))
# 22+ games: doubles split
r22 = set(m[m.rating >= 22].gid)
x = dd[dd.gid.isin(r22)]
print("doubles against 22+: n=%d (%.2f/game) total %s pre %s post %s" % (len(x), len(x) / len(r22), fm(x.tot), fm(x.pre), fm(x.post)))
# our knights per game and HP per knight
wk = w[(w.type == "K")]
for us in (1, 0):
    kn = 4 * wk[wk.us == us].groupby("gid").barracks.sum().reindex(m.gid).fillna(0)
    dealt = (o if us else u).groupby("gid").kd.sum().reindex(m.gid).fillna(0)
    print("%s: knights a game %s; HP they take off the other queen a game %s; HP a knight %.3f; from t50: %.3f" % ("us  " if us else "them", fm(kn, f="%.1f"), fm(dealt), dealt.sum() / kn.sum(),
          (o if us else u)[(o if us else u).t >= 50].kd.sum() / (4 * wk[(wk.us == us) & (wk.t >= 50)].barracks.sum())))
# mines lost to creeps: CI
ml = e[(e.event == "lost") & (e.kind == "MINE") & (e.cause == "creep")]
for us in (1, 0):
    c = ml[ml.us == us].groupby("gid").size().reindex(m.gid).fillna(0)
    gl = ml[ml.us == us].groupby("gid").gold.sum().reindex(m.gid).fillna(0)
    print("%s mines killed by creeps a game %s; gold left under them a game %s" % ("our  " if us else "their", fm(c), fm(gl, f="%.0f")))
