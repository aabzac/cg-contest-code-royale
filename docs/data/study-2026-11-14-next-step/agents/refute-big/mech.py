"""v15+v16 (probe data, designer's m.pkl) joined with the lateral offset (oos.pkl): does the knights' walk (release
distance, forwardness) carry the win association, or the lateral offset? And the predicted gain of F30/F35 under the
lateral model, with the alternative sites of econ_army/sites.pkl (their home and enemy-corner distances give the
lateral offset)."""
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
WF = os.path.dirname(HERE)
m = pd.read_pickle(os.path.join(WF, "designer_big", "m.pkl"))
o = pd.read_pickle(os.path.join(HERE, "oos.pkl"))[["gid", "lat", "fwd", "home", "edist", "bx", "by"]]
m = m.merge(o, on="gid", how="left")
m = m[(m.removed == 0) & m.lat.notna() & m.rdist.notna()].copy()
W, H = 1920, 1000
D = np.hypot(W, H)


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
    return b, np.sqrt(np.diag(np.linalg.inv(Hm)))


def ols(d, yname, xs):
    X = np.column_stack([np.ones(len(d))] + [d[x].values for x in xs])
    yy = d[yname].values.astype(float)
    c, *_ = np.linalg.lstsq(X, yy, rcond=None)
    r = yy - X @ c
    s2 = r @ r / (len(yy) - X.shape[1])
    return c, np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))


m["l100"] = m.lat / 100
m["f10"] = m.fwd * 10
m["r100"] = m.rdist / 100
m["e100"] = m.edist / 100
m["side"] = np.sign(m.bx * H - m.by * W)  # +1: toward the long (top/bottom) edge, -1: toward the short (left/right) edge
y = m.won.values.astype(float)
print("n", len(m))
for xs in (["rating", "r100"], ["rating", "r100", "l100"], ["rating", "f10", "l100"], ["rating", "rdmg"], ["rating", "rdmg", "l100"],
           ["rating", "dealt50"], ["rating", "dealt50", "l100"]):
    b, s = logit(m[xs].values.astype(float), y)
    print("logit won ~ " + " + ".join(xs) + ": " + ", ".join("%s %+.3f (%.3f)" % (x, b[i + 1], s[i + 1]) for i, x in enumerate(xs)))
print()
for yn in ("rdist", "rdmg", "dealt50", "dealtL", "taken50", "takenL", "t2tower"):
    c, s = ols(m.dropna(subset=[yn]), yn, ["f10", "l100", "rating"])
    print("OLS %-8s per 0.1 fwd %+.2f (%.2f) | per 100 lateral %+.2f (%.2f)" % (yn, c[1], s[1], c[2], s[2]))
print("\nlateral side: share toward the short edge %.2f" % (m.side < 0).mean())
m["latbin"] = pd.cut(m.lat, [-1, 100, 200, 300, 2000])
print(m.groupby(["latbin"], observed=True).agg(n=("won", "size"), won=("won", "mean"), rating=("rating", "mean"), fwd=("fwd", "mean"),
                                                rdist=("rdist", "mean"), rdmg=("rdmg", "mean"), dealt50=("dealt50", "mean"),
                                                taken50=("taken50", "mean"), takenL=("takenL", "mean"), short=("side", lambda s: (s < 0).mean())).round(2).to_string())

# F30/F35 alternatives: lateral offset from home and enemy-corner distances
a = pd.read_pickle(os.path.join(WF, "econ_army", "sites.pkl"))


def lat_of(hd, ed):
    proj = (hd ** 2 - ed ** 2 + D ** 2) / (2 * D)
    return np.sqrt(np.maximum(hd ** 2 - proj ** 2, 0)), proj / D


a["lat_act"], a["fwd_act"] = lat_of(a.hd_act, a.ed_act)
for k in ("F30", "F35", "X120"):
    a["lat_" + k], a["fwd_" + k] = lat_of(a["hd_" + k], a["ed_" + k])
mm = m.merge(a, on="gid", how="inner")
print("\ncheck lat from sites.pkl vs oos: mean abs diff %.1f" % (mm.lat_act - mm.lat).abs().mean())
print("lateral offset mean: actual %.0f, F30 %.0f, F35 %.0f; share with lat > 250: actual %.2f, F30 %.2f, F35 %.2f" % (
    mm.lat_act.mean(), mm.lat_F30.mean(), mm.lat_F35.mean(), (mm.lat_act > 250).mean(), (mm.lat_F30 > 250).mean(), (mm.lat_F35 > 250).mean()))

# Predicted gains under (a) the designer's linear edist model and (b) the lateral model, both fitted on ALL six versions
o2 = pd.read_pickle(os.path.join(HERE, "oos.pkl"))
o2 = o2[(o2.removed == 0) & o2.lat.notna()].copy()
yy = o2.won.values.astype(float)
bl, sl = logit(np.column_stack([o2.rating, o2.lat / 100]), yy)
be, se_ = logit(np.column_stack([o2.rating, o2.edist / 100]), yy)
bf, sf = logit(np.column_stack([o2.rating, o2.fwd * 10, o2.lat / 100]), yy)
# lateral model with bins (nonlinear): lat > 250 step only
o2["latfar"] = (o2.lat > 250).astype(float)
bb, sb = logit(np.column_stack([o2.rating, o2.latfar]), yy)
print("\nall six versions: lat100 %+.3f (%.3f); edist100 %+.3f (%.3f); fwd10 %+.3f (%.3f) with lat100 %+.3f; step lat>250 %+.3f (%.3f), share %.2f" % (
    bl[2], sl[2], be[2], se_[2], bf[2], sf[2], bf[3], bb[2], sb[2], o2.latfar.mean()))


def gain(b, cols0, cols1):
    X0 = np.column_stack([np.ones(len(mm))] + cols0)
    X1 = np.column_stack([np.ones(len(mm))] + cols1)
    p0 = 1 / (1 + np.exp(-X0 @ b))
    p1 = 1 / (1 + np.exp(-X1 @ b))
    g = (p1.sum() - p0.sum()) / len(mm) * 270
    return g, g * 0.049


for k in ("F30", "F35", "X120"):
    ge = gain(be, [mm.rating, mm.ed_act / 100], [mm.rating, mm["ed_" + k] / 100])
    gl = gain(bl, [mm.rating, mm.lat_act / 100], [mm.rating, mm["lat_" + k] / 100])
    gf = gain(bf, [mm.rating, mm.fwd_act * 10, mm.lat_act / 100], [mm.rating, mm["fwd_" + k] * 10, mm["lat_" + k] / 100])
    gb = gain(bb, [mm.rating, (mm.lat_act > 250).astype(float)], [mm.rating, (mm["lat_" + k] > 250).astype(float)])
    print("%s: edist-linear +%.1f wins/270 (+%.2f pts) | lateral-linear +%.1f (+%.2f) | fwd+lat +%.1f (+%.2f) | lat>250 step +%.1f (+%.2f)" % (
        k, ge[0], ge[1], gl[0], gl[1], gf[0], gf[1], gb[0], gb[1]))
