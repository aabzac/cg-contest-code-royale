"""Is the 'walk from home' cost of the first barracks the walk, or a sparse home area? Map-density controls from the
MapGen port; then the predicted effect of the alternative barracks rules under each model."""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import logit_fit  # noqa: E402
from sites import mapgen, seeds, W, H  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
m = pd.read_pickle(os.path.join(HERE, "features3.pkl"))
alt = pd.read_pickle(os.path.join(HERE, "sites.pkl"))
sd = seeds()
dens = []
for _, g in m.iterrows():
    sx, sy, sr, sgold, smax = mapgen(sd[g.gid])
    if g.oseat == 1:
        sx, sy = W - sx, H - sy
    hd = np.hypot(sx, sy)
    ed = np.hypot(W - sx, H - sy)
    fwd = (sx * W + sy * H) / (W * W + H * H)
    dens.append({"gid": g.gid, "n500": int((hd < 500).sum()), "n700": int((hd < 700).sum()), "n900": int((hd < 900).sum()),
                 "nearest3": float(np.sort(hd)[2]), "diagSites": int(((fwd > 0.25) & (fwd < 0.40)).sum())})
dens = pd.DataFrame(dens)
m = m.merge(dens, on="gid").merge(alt[["gid", "q_home", "wk_act"]], on="gid", how="left")
m["b1e100"] = m.b1edist / 100
m["ob1e100"] = m.ob1edist / 100
m["b1h100"] = m.b1home / 100
m["qh100"] = m.q_home / 100
m["wk100"] = m.wk_act / 100
print("map density: sites within 500 of home %.2f, 700 %.2f, 900 %.2f; 3rd-nearest site %.0f" % (m.n500.mean(), m.n700.mean(), m.n900.mean(), m.nearest3.mean()))
print("corr(b1home, n700) %.2f, corr(b1home, nearest3) %.2f, corr(b1home, q_home) %.2f, corr(b1edist, n700) %.2f" % (
    m.b1home.corr(m.n700), m.b1home.corr(m.nearest3), m.b1home.corr(m.q_home), m.b1edist.corr(m.n700)))


def ols(d, y, xs):
    X = np.column_stack([np.ones(len(d))] + [d[x].values for x in xs])
    yy = d[y].values
    c, *_ = np.linalg.lstsq(X, yy, rcond=None)
    r = yy - X @ c
    s2 = r @ r / (len(yy) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return c, se


specs = {
    "A: b1edist": ["rating", "b1e100", "ob1e100"],
    "B: + b1home, hpStart": ["rating", "b1e100", "b1h100", "ob1e100", "hpStart"],
    "C: + density (n700, nearest3)": ["rating", "b1e100", "b1h100", "ob1e100", "hpStart", "n700", "nearest3"],
    "D: b1edist + queen walk to barracks + q_home + density": ["rating", "b1e100", "wk100", "qh100", "ob1e100", "hpStart", "n700", "nearest3"],
}
coefs = {}
for name, xs in specs.items():
    d = m[["won"] + xs].dropna()
    res = logit_fit(d[xs].values.astype(float), d.won.values.astype(float), xs)
    coefs[name] = res
    print("\n%s (n=%d)\n  logit won: %s" % (name, len(d), ", ".join("%s %+.3f (%.3f)" % (k, b, s) for k, (b, s) in res.items() if k != "const")))
    for y in ("kdDealt50", "kdDealtL", "kdTaken50", "kdTakenL", "tow2t"):
        dd = m[[y] + xs].dropna()
        xx = [x for x in xs if x != "rating"] + ["rating"]
        c, se = ols(dd, y, xx)
        print("   %-9s %s" % (y, ", ".join("%s %+.2f (%.2f)" % (k, c[i + 1], se[i + 1]) for i, k in enumerate(xx) if k in ("b1e100", "b1h100", "wk100", "qh100"))))

print("\nPredicted log-odds change of the alternative first-barracks rules (means of the per-game site changes):")
for k in ("F30", "F35", "X0", "X60", "X120", "X180"):
    dE = (alt["ed_" + k] - alt.ed_act).mean() / 100
    dH = (alt["hd_" + k] - alt.hd_act).mean() / 100
    dWk = (alt["wk_" + k] - alt.wk_act).mean() / 100
    a = -0.332 * dE  # spec A coefficient printed above (kept literal for the record)
    bA = coefs["A: b1edist"]["b1e100"][0] * dE
    bB = coefs["B: + b1home, hpStart"]["b1e100"][0] * dE + coefs["B: + b1home, hpStart"]["b1h100"][0] * dH
    bC = coefs["C: + density (n700, nearest3)"]["b1e100"][0] * dE + coefs["C: + density (n700, nearest3)"]["b1h100"][0] * dH
    bD = coefs["D: b1edist + queen walk to barracks + q_home + density"]["b1e100"][0] * dE + coefs["D: b1edist + queen walk to barracks + q_home + density"]["wk100"][0] * dWk
    print("  %-5s dEdist %+.0f dHome %+.0f dWalk %+.0f | A %+.2f  B %+.2f  C %+.2f  D %+.2f  (rating points at scale 2.89: A %+.1f B %+.1f C %+.1f D %+.1f)" % (
        k, 100 * dE, 100 * dH, 100 * dWk, bA, bB, bC, bD, 2.89 * bA, 2.89 * bB, 2.89 * bC, 2.89 * bD))
