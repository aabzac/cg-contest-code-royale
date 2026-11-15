"""(a) Concentration: do our doubles hit harder when the two groups arrive closer together? OLS on v17+v16 doubles from turn 50.
(b) Our mines from turn 50 by where they stand: killed by creeps, lifetime, gold taken; the same for the opponents'.
(c) The opponents rated 22+ against the rest, v17's games: economy and waves in numbers. (d) v17's results by rating band and by the opponents' giants."""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, fm, se, logit_fit  # noqa: E402
import s8_fwd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# (a)
frames = []
for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    GT = pd.read_pickle(os.path.join(HERE, "gt-%s.pkl" % ver))
    D = s8_fwd.doubles(GT, dict(zip(m.gid, m.res)))
    D["ver"] = ver
    frames.append(D)
D = pd.concat(frames)
dd = D[(D.nb >= 2)].copy()
dd["gap"] = dd.db - dd["df"]
X = np.column_stack([np.ones(len(dd)), dd["df"] / 100, dd.gap / 100, dd["cov"]])
y = dd.tot.values
b, *_ = np.linalg.lstsq(X, y, rcond=None)
r = y - X @ b
sd = np.sqrt(np.diag(np.linalg.inv(X.T @ X) * r.var(ddof=4)))
print("(a) doubles from t50, v17+v16, n=%d: total damage ~ %s" % (len(dd), ", ".join("%s %+.3f (se %.3f)" % (nm, v, s) for nm, v, s in zip(["const", "fwd dist/100", "gap/100", "her cover at release"], b, sd))))
for lo, hi in ((0, 200), (200, 400), (400, 600), (600, 2000)):
    x = dd[(dd.gap >= lo) & (dd.gap < hi)]
    print("    gap %4d-%4d n=%3d: fwd dist %.0f total %s pre %.2f post %.2f" % (lo, hi, len(x), x["df"].mean(), fm(x.tot), x.pre.mean(), x.post.mean()))

# (b), (c), (d) on v17
m, t, e, w = load("v17")
wx = pd.read_pickle(os.path.join(HERE, "waves-v17.pkl"))
n = len(m)
mb = e[(e.event == "built") & (e.kind == "MINE")]
ml = e[(e.event == "lost") & (e.kind == "MINE")]
length = dict(zip(m.gid, m.length))
print("\n(b) Mines built from turn 50 (v17's games): by forwardness; fate within the game")
for us in (1, 0):
    rows = []
    lg = dict(list(ml[ml.us == us].groupby(["gid", "site"])))
    for x in mb[(mb.us == us) & (mb.t >= 50)].itertuples():
        l = lg.get((x.gid, x.site))
        cause, tl, left = "alive", length[x.gid], np.nan
        if l is not None:
            l = l[l.t >= x.t].sort_values("t")
            if len(l):
                cause, tl, left = l.iloc[0].cause, l.iloc[0].t, l.iloc[0].gold
        rows.append((x.gid, x.t, x.fwd, x.homeDist, x.covered, x.gold, x.maxMine, cause, tl - x.t, left, x.k500, x.ownQueenDist))
    R = pd.DataFrame(rows, columns=["gid", "t", "fwd", "home", "cov", "gold0", "maxMine", "cause", "life", "left", "k500", "qd"])
    R["taken"] = np.where(R.cause == "creep", R.gold0 - R.left, np.nan)
    print("  %s: n=%d (%.2f/game); killed by creeps %.0f%% (median life %.0f turns, gold left %.0f of %.0f), exhausted %.0f%%, alive at the end %.0f%%" % (
        "us  " if us else "them", len(R), len(R) / n, 100 * (R.cause == "creep").mean(), R[R.cause == "creep"].life.median(), R[R.cause == "creep"].left.mean(), R[R.cause == "creep"].gold0.mean(),
        100 * (R.cause == "exhausted").mean(), 100 * (R.cause == "alive").mean()))
    for lo, hi in ((0, 0.25), (0.25, 0.35), (0.35, 0.45), (0.45, 1.0)):
        x = R[(R.fwd >= lo) & (R.fwd < hi)]
        if len(x):
            print("      fwd %.2f-%.2f n=%4d (%.0f%%): killed by creeps %.0f%%, within 15 turns %.0f%%; covered at build %.0f%%; site gold %.0f, maxMine %.2f" % (
                lo, hi, len(x), 100 * len(x) / len(R), 100 * (x.cause == "creep").mean(), 100 * ((x.cause == "creep") & (x.life <= 15)).mean(), 100 * x["cov"].mean(), x.gold0.mean(), x.maxMine.mean()))
    for lab, x in (("covered at build", R[R["cov"] == 1]), ("not covered", R[R["cov"] == 0]), ("enemy knight within 500 of our queen at build", R[R.k500 > 0]), ("none within 500", R[R.k500 == 0])):
        print("      %-45s n=%4d: killed by creeps %.0f%%, within 15 turns %.0f%%" % (lab, len(x), 100 * (x.cause == "creep").mean(), 100 * ((x.cause == "creep") & (x.life <= 15)).mean()))
    if us == 1:
        tot_gold = R.gold0.sum() / n
        lost_gold = R[R.cause == "creep"].left.sum() / n
        print("      gold on the sites we mined from t50: %.0f/game; left under mines the creeps killed: %.0f/game (%.0f%%); queen turns spent on them (build + upgrades ~ maxMine): %.1f/game" % (
            tot_gold, lost_gold, 100 * lost_gold / tot_gold, R[R.cause == "creep"].maxMine.sum() / n))

print("\n(c) v17's opponents by rating band: results, economy and waves (means; SE over games)")
o = t[t.us == 0]
u = t[t.us == 1]
m["band"] = pd.cut(m.rating, [-99, 17, 20, 22, 99], labels=["<17", "17-20", "20-22", "22+"])
wk = wx[wx.type == "K"]
for band, g in m.groupby("band", observed=True):
    ids = set(g.gid)
    ng = len(g)

    def at(df, T, col):
        x = df[(df.t == T) & df.gid.isin(ids)]
        return x[col].mean()
    ow = wk[(wk.us == 0) & wk.gid.isin(ids)]
    uw = wk[(wk.us == 1) & wk.gid.isin(ids)]
    og = wx[(wx.us == 0) & (wx.type == "G") & wx.gid.isin(ids)]
    omb = mb[(mb.us == 0) & mb.gid.isin(ids)]
    first = ow.sort_values("t").groupby("gid").head(1)
    eb = e[(e.us == 0) & (e.event == "built") & (e.kind == "BARRACKS-K") & e.gid.isin(ids)].sort_values("t").groupby("gid").head(1)
    oo = o[o.gid.isin(ids)]
    uu = u[u.gid.isin(ids)]
    print("  %-5s n=%3d won %.0f%% (deaths %d, lost races %d, kills %d) | their income t50 %.2f t100 %.2f t150 %.2f t200 %.2f (ours %.2f %.2f %.2f %.2f) | their mines built %.2f (from t50 %.2f), upgrades %.2f | towers t100 %.2f t200 %.2f, tower HP/tower t100 %.0f (ours %.0f)" % (
        band, ng, 100 * g.won.mean(), g.died.sum(), g.res.isin(["lost race", "tie-lost"]).sum(), g.killed.sum(),
        at(o, 50, "income"), at(o, 100, "income"), at(o, 150, "income"), at(o, 200, "income"), at(u, 50, "income"), at(u, 100, "income"), at(u, 150, "income"), at(u, 200, "income"),
        len(omb) / ng, len(omb[omb.t >= 50]) / ng,
        len(oo[(oo.cmd == "B") & (oo.what == "MINE") & (oo.touchKind == "M") & (oo.site == oo.touch)]) / ng,
        at(o, 100, "T"), at(o, 200, "T"), (o[(o.t == 100) & o.gid.isin(ids)].thpSum / o[(o.t == 100) & o.gid.isin(ids)]["T"].clip(lower=1)).mean(),
        (u[(u.t == 100) & u.gid.isin(ids)].thpSum / u[(u.t == 100) & u.gid.isin(ids)]["T"].clip(lower=1)).mean()))
    print("          their K releases %.2f/game (per 100 turns %.2f; knights %.1f), from t50 %.2f; release dist median %.0f; first release t %.1f from %.0f, first barracks fwd %.3f; giants in %.0f%% of games (first at t %.0f); dmg per release from t50 %.2f (ours on them %.2f); our HP lost to knights t0-49 %.2f, t50+ %.2f; theirs %.2f, %.2f" % (
        len(ow) / ng, 100 * len(ow) / g.length.sum(), 4 * ow.barracks.sum() / ng, len(ow[ow.t >= 50]) / ng, ow.dist.median(), first.t.mean(), first.dist.mean(), eb.fwd.mean(),
        100 * og.gid.nunique() / ng, og.groupby("gid").t.min().median() if len(og) else float("nan"),
        ow[ow.t >= 50].xdmg.mean(), uw[uw.t >= 50].xdmg.mean(),
        uu[uu.t < 50].kd.sum() / ng, uu[uu.t >= 50].kd.sum() / ng, oo[oo.t < 50].kd.sum() / ng, oo[oo.t >= 50].kd.sum() / ng))
    print("          their queen: MOVE turns %.0f%%, top-ups of a tower >=700 %.1f/game (ours %.1f), cover from t50 <=1 on %.0f%% of turns; contact turns from t50 %.1f/game (ours %.1f); their mines lost to our knights %.2f/game, ours to theirs %.2f; their bank mean %.0f (ours %.0f); their second K barracks in %.0f%% of games" % (
        100 * (oo.cmd == "M").mean(), len(oo[(oo.cmd == "B") & (oo.what == "TOWER") & (oo.touchKind == "T") & (oo.site == oo.touch) & (oo.touchHp >= 700)]) / ng,
        len(uu[(uu.cmd == "B") & (uu.what == "TOWER") & (uu.touchKind == "T") & (uu.site == uu.touch) & (uu.touchHp >= 700)]) / ng,
        100 * (oo[oo.t >= 50].towersCov <= 1).mean(), (oo[oo.t >= 50].k250 > 0).sum() / ng, (uu[uu.t >= 50].k250 > 0).sum() / ng,
        len(ml[(ml.us == 0) & (ml.cause == "creep") & ml.gid.isin(ids)]) / ng, len(ml[(ml.us == 1) & (ml.cause == "creep") & ml.gid.isin(ids)]) / ng,
        oo.gold.mean(), uu.gold.mean(),
        100 * (e[(e.us == 0) & (e.event == "built") & (e.kind == "BARRACKS-K") & e.gid.isin(ids)].groupby("gid").size() >= 2).sum() / ng))

print("\n(d) v17 by the opponents' giants")
gg = set(wx[(wx.us == 0) & (wx.type == "G")].gid)
m["og"] = m.gid.isin(gg).astype(int)
for v, g in m.groupby("og"):
    print("  giants=%d n=%3d won %.0f%% rating %.2f deaths %d lost races %d" % (v, len(g), 100 * g.won.mean(), g.rating.mean(), g.died.sum(), g.res.isin(["lost race", "tie-lost"]).sum()))
f = logit_fit(np.column_stack([m.rating, m.og]), m.won.values.astype(float), ["rating", "oppGiants"])
print("  logit won ~ " + ", ".join("%s %+.3f (se %.3f)" % (k_, v[0], v[1]) for k_, v in f.items()))
