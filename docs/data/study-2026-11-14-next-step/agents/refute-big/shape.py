"""Shape of the first-barracks association on all six Gold versions (oos.pkl from oos.py): threshold vs slope, the
geometry behind 'far' (near home or off the diagonal), and the gain a relocation could buy if the far-quartile
penalty were fully causal."""
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
m = pd.read_pickle(os.path.join(HERE, "oos.pkl"))
d = m[(m.removed == 0) & m.edist.notna()].copy()
d["e100"] = d.edist / 100
d["h100"] = d.home / 100
d["l100"] = d.lat / 100
d["far"] = (d.edist > 1740).astype(float)


def logit(X, y):
    X = np.column_stack([np.ones(len(y)), X])
    b = np.zeros(X.shape[1])
    for _ in range(80):
        p = 1 / (1 + np.exp(-X @ b))
        Hm = X.T @ (X * (p * (1 - p))[:, None])
        st = np.linalg.solve(Hm, X.T @ (y - p))
        b += st
        if abs(st).max() < 1e-10:
            break
    ll = float((d_y := y) @ np.log(p) + (1 - d_y) @ np.log(1 - p))
    return b, np.sqrt(np.diag(np.linalg.inv(Hm))), ll


y = d.won.values.astype(float)
print("n", len(d), "won", round(y.mean(), 3), "far share %.3f" % d.far.mean())
for nm, dd in (("all v11-v16", d), ("v11-v14", d[d.ver.isin(["v11", "v12", "v13", "v14"])]), ("v15+v16", d[d.ver.isin(["v15", "v16"])])):
    yy = dd.won.values.astype(float)
    b0, s0, l0 = logit(np.column_stack([dd.rating, dd.e100]), yy)
    b1, s1, l1 = logit(np.column_stack([dd.rating, dd.far]), yy)
    near = (dd.edist <= 1740).astype(float)
    # piecewise: slope below 1740, a step at 1740, slope above
    e = dd.edist.values
    below = np.minimum(e, 1740) / 100
    above = np.maximum(e - 1740, 0) / 100
    b2, s2, l2 = logit(np.column_stack([dd.rating, below, dd.far, above]), yy)
    print("\n%s (n=%d)" % (nm, len(dd)))
    print("  linear  : e100 %+.3f (%.3f)  logLik %.2f" % (b0[2], s0[2], l0))
    print("  step    : far %+.3f (%.3f)  logLik %.2f" % (b1[2], s1[2], l1))
    print("  piecewise: slope<=1740 %+.3f (%.3f), step %+.3f (%.3f), slope>1740 %+.3f (%.3f)  logLik %.2f" % (
        b2[2], s2[2], b2[3], s2[3], b2[4], s2[4], l2))

# deciles, all versions, rating-adjusted residual win
b, s, _ = logit(np.column_stack([d.rating]), y)
p = 1 / (1 + np.exp(-(b[0] + b[1] * d.rating)))
d["resid"] = y - p
d["dec"] = pd.qcut(d.edist, 10)
print("\nby decile of edist (all versions): won, rating-expected, residual")
print(d.groupby("dec", observed=True).agg(n=("won", "size"), won=("won", "mean"), exp=("resid", lambda r: 0), resid=("resid", "mean"),
                                         home=("home", "mean"), lat=("lat", "mean")).drop(columns="exp").round(3).to_string())

# geometry: home distance vs lateral offset
print("\ncorr edist~home %.2f, edist~lat %.2f, home~lat %.2f" % (d.edist.corr(d.home), d.edist.corr(d.lat), d.home.corr(d.lat)))
print("far vs not far: home %.0f vs %.0f, lat %.0f vs %.0f, fwd %.3f vs %.3f" % (
    d[d.far == 1].home.mean(), d[d.far == 0].home.mean(), d[d.far == 1].lat.mean(), d[d.far == 0].lat.mean(),
    d[d.far == 1].fwd.mean(), d[d.far == 0].fwd.mean()))
b, s, _ = logit(np.column_stack([d.rating, d.h100, d.l100]), y)
print("logit won ~ rating + home/100 + lat/100: home %+.3f (%.3f), lat %+.3f (%.3f)" % (b[2], s[2], b[3], s[3]))
b, s, _ = logit(np.column_stack([d.rating, d.fwd * 10, d.l100]), y)
print("logit won ~ rating + fwd*10 + lat/100: fwd(per 0.1) %+.3f (%.3f), lat %+.3f (%.3f)" % (b[2], s[2], b[3], s[3]))
d["latq"] = pd.qcut(d.lat, 4)
d["fwdq"] = pd.qcut(d.fwd, 4)
print("\nwin rate by fwd quartile (rows) x lateral half (cols):")
d["lathalf"] = np.where(d.lat > d.lat.median(), "lat_hi", "lat_lo")
print(d.pivot_table(index="fwdq", columns="lathalf", values="won", aggfunc=["mean", "size"], observed=True).round(3).to_string())

# Upper bound of any relocation: the far step fully causal, every far game moved below 1740, no cost elsewhere.
b, s, _ = logit(np.column_stack([d.rating, d.far]), y)
X = np.column_stack([np.ones(len(d)), d.rating, d.far])
p0 = 1 / (1 + np.exp(-X @ b))
X1 = X.copy()
X1[:, 2] = 0
p1 = 1 / (1 + np.exp(-X1 @ b))
gain = p1.sum() - p0.sum()
print("\nupper bound, far step removed in every game: +%.1f wins of %d (%.2f%%), per 270 +%.1f, x0.049 = +%.2f points; "
      "95%% upper (step +1.96 se): " % (gain, len(d), 100 * gain / len(d), 270 * gain / len(d), 0.049 * 270 * gain / len(d)), end="")
bb = b.copy()
bb[2] = b[2] - 1.96 * s[2]
p0b = 1 / (1 + np.exp(-X @ bb))
g2 = (1 / (1 + np.exp(-X1 @ bb))).sum() - p0b.sum()
print("+%.2f points" % (0.049 * 270 * g2 / len(d)))
