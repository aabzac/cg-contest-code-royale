"""Calibration: turns from a knight release to the first contact (a knight within 250 of the target queen) and to the first
damage, as a function of the barracks' distance to the target queen at release. v16+v17, both sides, single-barracks releases."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load  # noqa: E402

rows = []
for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    ok = set(m[m.removed == 0].gid)
    t = t[t.gid.isin(ok)]
    w = w[w.gid.isin(ok) & (w.type == "K") & (w.barracks == 1)]
    grp = {k: g.set_index("t") for k, g in t.groupby(["gid", "us"])}
    for r in w.itertuples():
        g = grp[(r.gid, 1 - r.us)]
        win = g[(g.index > r.t) & (g.index <= r.t + 35)]
        # a release whose window is cut by the game's end is censored
        cut = g.index.max() < r.t + 35
        con = win[win.k250 > 0]
        dm = win[win.kd > 0]
        rows.append({"ver": ver, "us": r.us, "t": r.t, "dist": r.dist, "cut": cut, "contact": con.index.min() - r.t if len(con) else np.nan,
                     "dmg": dm.index.min() - r.t if len(dm) else np.nan, "damage": r.damage})
d = pd.DataFrame(rows)
d.to_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "delay.pkl"))
print("single-barracks K releases:", len(d), "uncensored", (~d.cut).sum())
u = d[~d.cut]
for us in (1, 0):
    x = u[u.us == us]
    print("side us=%d: n=%d; contact reached %.0f%%; damage reached %.0f%%" % (us, len(x), 100 * x.contact.notna().mean(), 100 * x.dmg.notna().mean()))
    for lo, hi in ((0, 500), (500, 700), (700, 900), (900, 1100), (1100, 1300), (1300, 1500), (1500, 9999)):
        y = x[(x.dist >= lo) & (x.dist < hi)]
        if len(y) < 5:
            continue
        c = y.contact.dropna()
        dd = y.dmg.dropna()
        print("   dist %4d-%4d n=%4d | first contact: median %.0f q25 %.0f q75 %.0f min %.0f | first damage: median %.0f q25 %.0f q75 %.0f min %.0f (n=%d)" % (
            lo, hi, len(y), c.median(), c.quantile(.25), c.quantile(.75), c.min(), dd.median() if len(dd) else np.nan,
            dd.quantile(.25) if len(dd) else np.nan, dd.quantile(.75) if len(dd) else np.nan, dd.min() if len(dd) else np.nan, len(dd)))
    c = x.dropna(subset=["contact"])
    A = np.column_stack([np.ones(len(c)), c.dist / 100])
    coef, *_ = np.linalg.lstsq(A, c.contact.values, rcond=None)
    print("   OLS first contact = %.2f + %.2f * dist/100 (resid sd %.1f)" % (coef[0], coef[1], (c.contact.values - A @ coef).std()))
    c = x.dropna(subset=["dmg"])
    A = np.column_stack([np.ones(len(c)), c.dist / 100])
    coef, *_ = np.linalg.lstsq(A, c.dmg.values, rcond=None)
    print("   OLS first damage  = %.2f + %.2f * dist/100 (resid sd %.1f)" % (coef[0], coef[1], (c.dmg.values - A @ coef).std()))
# damage by the turns left after the release (our releases), all barracks counts
print("\nOur K releases by the turns left in the game after the release (v16+v17, races only would be the same rows): damage and zero share")
