"""Close races of v17 (v16 beside): the lead by time, the exchange by 25-turn bin on both sides, and what goes with the late swing
(HP they lose less HP we lose, from turn 100) in races: income, releases, rating (OLS with SE)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, fm, se, logit_fit  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    wx = pd.read_pickle(os.path.join(HERE, "waves-%s.pkl" % ver))
    races = m[(m.race == 1) & (m.removed == 0)].copy()
    races["needed"] = np.where(races.oseat == 1, -races.margin + 1, -races.margin)
    a = t[t.us == 1].set_index(["gid", "t"])
    b = t[t.us == 0].set_index(["gid", "t"])
    print("=" * 20, ver)
    groups = (("lost close (needed<=10)", races[(races.won == 0) & (races.needed <= 10)]), ("lost far", races[(races.won == 0) & (races.needed > 10)]),
              ("won close (margin<=10)", races[(races.won == 1) & (races.margin <= 10)]), ("won far", races[(races.won == 1) & (races.margin > 10)]))
    print("A. the lead (our HP - theirs) at turn T, mean")
    for lab, x in groups:
        ids = list(x.gid)
        s = []
        for T in (0, 25, 50, 75, 100, 125, 150, 175, 200, 225, 249):
            d = a.loc[[(g, T) for g in ids]].hp.values - b.loc[[(g, T) for g in ids]].hp.values
            s.append("%d:%+.1f" % (T, d.mean()))
        print("   %-24s n=%3d %s final %+.1f" % (lab, len(ids), " ".join(s), x.margin.mean()))
    print("B. HP lost to knights per game by 25-turn bin: us / them; our contact turns (k250>0); our MOVE turns; our towers; income us/them; releases us/them")
    tt = t.merge(races[["gid"]], on="gid")
    for lab, x in groups:
        ids = set(x.gid)
        ng = len(ids)
        g = tt[tt.gid.isin(ids)]
        k = wx[wx.gid.isin(ids) & (wx.type == "K")]
        print("   %s n=%d" % (lab, ng))
        for lo in range(0, 250, 25):
            u = g[(g.us == 1) & (g.t >= lo) & (g.t < lo + 25)]
            o = g[(g.us == 0) & (g.t >= lo) & (g.t < lo + 25)]
            print("      t%3d-%3d: kd %.2f / %.2f | our contact turns %.1f (cover on them %.2f), theirs %.1f (cover %.2f) | our MOVE %.1f theirs %.1f | towers %.2f / %.2f | income %.2f / %.2f | mines %.2f / %.2f | releases %.2f (%.1f kn) / %.2f (%.1f kn)" % (
                lo, lo + 24, u.kd.sum() / ng, o.kd.sum() / ng, (u.k250 > 0).sum() / ng, u[u.k250 > 0].towersCov.mean(), (o.k250 > 0).sum() / ng, o[o.k250 > 0].towersCov.mean(),
                (u.cmd == "M").sum() / ng, (o.cmd == "M").sum() / ng, u["T"].mean(), o["T"].mean(), u.income.mean(), o.income.mean(), u.M.mean(), o.M.mean(),
                len(k[(k.us == 1) & (k.t >= lo) & (k.t < lo + 25)]) / ng, 4 * k[(k.us == 1) & (k.t >= lo) & (k.t < lo + 25)].barracks.sum() / ng,
                len(k[(k.us == 0) & (k.t >= lo) & (k.t < lo + 25)]) / ng, 4 * k[(k.us == 0) & (k.t >= lo) & (k.t < lo + 25)].barracks.sum() / ng))
    # C. what goes with the late swing in races
    rows = []
    for r in races.itertuples():
        u = t[(t.gid == r.gid) & (t.us == 1)]
        o = t[(t.gid == r.gid) & (t.us == 0)]
        k = wx[(wx.gid == r.gid) & (wx.type == "K")]
        lead100 = u[u.t == 100].hp.iloc[0] - o[o.t == 100].hp.iloc[0]
        lead50 = u[u.t == 50].hp.iloc[0] - o[o.t == 50].hp.iloc[0]
        rows.append({"gid": r.gid, "won": r.won, "margin": r.margin, "rating": r.rating, "lead50": lead50, "lead100": lead100,
                     "dealt100": o[o.t >= 100].kd.sum(), "taken100": u[u.t >= 100].kd.sum(),
                     "inc100": u[u.t == 100].income.iloc[0], "oinc100": o[o.t == 100].income.iloc[0], "inc150": u[u.t == 150].income.iloc[0], "oinc150": o[o.t == 150].income.iloc[0],
                     "earn": u[u.t >= 100].income.sum(), "oearn": o[o.t >= 100].income.sum(),
                     "kn": 4 * k[(k.us == 1) & (k.t >= 100) & (k.t <= 235)].barracks.sum(), "okn": 4 * k[(k.us == 0) & (k.t >= 100) & (k.t <= 235)].barracks.sum(),
                     "otow150": o[o.t == 150]["T"].iloc[0], "tow150": u[u.t == 150]["T"].iloc[0],
                     "og": int(((wx.gid == r.gid) & (wx.us == 0) & (wx.type == "G")).any())})
    R = pd.DataFrame(rows)
    R["swing"] = R.dealt100 - R.taken100
    print("C. races n=%d: lead at t50 %+.2f, at t100 %+.2f; from t100 we deal %.2f, take %.2f; swing %+.2f; corr(lead100, margin) %.2f; corr(lead50, margin) %.2f" % (
        len(R), R.lead50.mean(), R.lead100.mean(), R.dealt100.mean(), R.taken100.mean(), R.swing.mean(), np.corrcoef(R.lead100, R.margin)[0, 1], np.corrcoef(R.lead50, R.margin)[0, 1]))
    print("   the sign of the lead at t100 is the result in %.0f%% of the races; at t50 in %.0f%%; at t150 n/a" % (100 * ((R.lead100 > 0) == (R.won == 1)).mean(), 100 * ((R.lead50 > 0) == (R.won == 1)).mean()))

    def ols(y, cols):
        X = np.column_stack([np.ones(len(R))] + [R[c].values.astype(float) for c in cols])
        bb, *_ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ bb
        cov = np.linalg.inv(X.T @ X) * resid.var(ddof=X.shape[1])
        return ", ".join("%s %+.4f (se %.4f)" % (nm, v, s) for nm, v, s in zip(["const"] + cols, bb, np.sqrt(np.diag(cov))))
    print("   OLS HP we deal from t100 ~ " + ols(R.dealt100.values.astype(float), ["rating", "kn", "otow150", "earn"]))
    print("   OLS HP we deal from t100 ~ " + ols(R.dealt100.values.astype(float), ["rating", "earn"]))
    print("   OLS HP we take from t100 ~ " + ols(R.taken100.values.astype(float), ["rating", "okn", "tow150", "oearn", "og"]))
    print("   OLS swing from t100      ~ " + ols(R.swing.values.astype(float), ["rating", "earn", "oearn", "lead100"]))
    print("   per 80 gold we earn from t100: %.2f knights trained per 80 gold earned (mean earn %.0f, knights %.1f)" % (80 * R.kn.sum() / R.earn.sum(), R.earn.mean(), R.kn.mean()))
    f = logit_fit(np.column_stack([R.rating, R.lead100, R.inc100, R.oinc100]), R.won.values.astype(float), ["rating", "lead100", "inc100", "oinc100"])
    print("   logit won ~ " + ", ".join("%s %+.3f (se %.3f)" % (k_, v[0], v[1]) for k_, v in f.items()))
    f = logit_fit(np.column_stack([R.rating, R.lead100, R.earn / 100, R.oearn / 100]), R.won.values.astype(float), ["rating", "lead100", "earn/100", "oearn/100"])
    print("   logit won ~ " + ", ".join("%s %+.3f (se %.3f)" % (k_, v[0], v[1]) for k_, v in f.items()))
    c = R[R.lead100.abs() <= 10]
    f = logit_fit(np.column_stack([c.rating, c.lead100, c.earn / 100, c.oearn / 100]), c.won.values.astype(float), ["rating", "lead100", "earn/100", "oearn/100"])
    print("   races with |lead at t100| <= 10 (n=%d, won %.0f%%): logit won ~ " % (len(c), 100 * c.won.mean()) + ", ".join("%s %+.3f (se %.3f)" % (k_, v[0], v[1]) for k_, v in f.items()))
    print("      in them: we deal from t100 %.2f, take %.2f; earn %.0f vs %.0f; knights %.1f vs %.1f; winners: deal %.2f take %.2f earn %.0f vs %.0f; losers: deal %.2f take %.2f earn %.0f vs %.0f" % (
        c.dealt100.mean(), c.taken100.mean(), c.earn.mean(), c.oearn.mean(), c.kn.mean(), c.okn.mean(),
        c[c.won == 1].dealt100.mean(), c[c.won == 1].taken100.mean(), c[c.won == 1].earn.mean(), c[c.won == 1].oearn.mean(),
        c[c.won == 0].dealt100.mean(), c[c.won == 0].taken100.mean(), c[c.won == 0].earn.mean(), c[c.won == 0].oearn.mean()))
    R.to_pickle(os.path.join(HERE, "raceswing-%s.pkl" % ver))
    print()
