"""Robustness of the first-barracks natural experiment (reads m.pkl from check_bk.py plus final HP from turns.csv)."""
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
PROBE = {"v16": MAIN + "/replays/study/gold-v16-2026-11-14/probe", "v15": MAIN + "/replays/study/gold-v16-2026-11-14/probe-v15"}
m = pd.read_pickle(os.path.join(HERE, "m.pkl"))
fin = []
for ver, d in PROBE.items():
    t = pd.read_csv(d + "/turns.csv", usecols=["gid", "us", "t", "hp", "hpAfter"])
    t = t[t.gid.isin(set(m[m.ver == ver].gid))]
    last = t.sort_values("t").groupby(["gid", "us"]).tail(1)
    p = last.pivot(index="gid", columns="us", values="hpAfter")
    st = t[t.t == 0].groupby("gid").hp.first()
    fin.append(pd.DataFrame({"gid": p.index, "hp1": p[1].values, "hp0": p[0].values, "hpStart": st.reindex(p.index).values,
                             "len": t[t.us == 1].groupby("gid").t.max().reindex(p.index).values + 1}))
fin = pd.concat(fin)
m = m.merge(fin, on="gid", how="left")
m["margin"] = m.hp1 - m.hp0
m["died"] = (m.hp1 <= 0).astype(int)
m["killed"] = (m.hp0 <= 0).astype(int)


def logit(X, y):
    X = np.column_stack([np.ones(len(y)), X])
    b = np.zeros(X.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-X @ b))
        H = X.T @ (X * (p * (1 - p))[:, None])
        st = np.linalg.solve(H, X.T @ (y - p))
        b += st
        if abs(st).max() < 1e-10:
            break
    return b, np.sqrt(np.diag(np.linalg.inv(H)))


d = m.dropna(subset=["bedist", "rating", "hpStart"]).copy()
q = pd.qcut(d.bedist, 4, labels=False)
X = np.column_stack([d.rating] + [(q == k).astype(float) for k in (0, 1, 2)])
b, se = logit(X, d.won.values.astype(float))
print("quartile dummies vs farthest quartile (rating-controlled logit): Q1 %+.2f (%.2f) Q2 %+.2f (%.2f) Q3 %+.2f (%.2f)" % (b[2], se[2], b[3], se[3], b[4], se[4]))
X = np.column_stack([d.rating, d.bedist / 100, d.hpStart / 10, d.seat])
b, se = logit(X, d.won.values.astype(float))
print("with start HP and seat: bedist100 %+.3f (%.3f)" % (b[2], se[2]))
for lo, hi, nm in ((0, 20, "<20"), (20, 22, "20-22"), (22, 99, "22+")):
    dd = d[(d.rating >= lo) & (d.rating < hi)]
    b, se = logit(np.column_stack([dd.rating, dd.bedist / 100]), dd.won.values.astype(float))
    print("  rating %-6s n=%3d won %.2f bedist100 %+.3f (%.3f)" % (nm, len(dd), dd.won.mean(), b[2], se[2]))
for y in ("margin", "died", "killed"):
    X = np.column_stack([np.ones(len(d)), d.bedist / 100, d.rating])
    c, *_ = np.linalg.lstsq(X, d[y].values.astype(float), rcond=None)
    r = d[y].values - X @ c
    sv = np.sqrt(np.diag(r @ r / (len(d) - 3) * np.linalg.inv(X.T @ X)))
    print("OLS %-7s per 100 farther %+.3f (se %.3f)" % (y, c[1], sv[1]))
races = d[d.len >= 250]
X = np.column_stack([np.ones(len(races)), races.bedist / 100, races.rating])
c, *_ = np.linalg.lstsq(X, races.margin.values.astype(float), rcond=None)
r = races.margin.values - X @ c
sv = np.sqrt(np.diag(r @ r / (len(races) - 3) * np.linalg.inv(X.T @ X)))
print("races only (n=%d): margin per 100 farther %+.2f (se %.2f)" % (len(races), c[1], sv[1]))
# Expected-score view: flips at the fitted slope for a shift of -193 (F30) and -281 (F35)
b, se = logit(np.column_stack([d.rating, d.bedist / 100]), d.won.values.astype(float))
X = np.column_stack([np.ones(len(d)), d.rating, d.bedist / 100])
p0 = 1 / (1 + np.exp(-X @ b))
for sh, nm in ((-193, "F30"), (-281, "F35"), (-128, "X120")):
    X1 = X.copy()
    X1[:, 2] = (d.bedist + sh) / 100
    p1 = 1 / (1 + np.exp(-X1 @ b))
    print("%s shift %d: expected wins %.1f -> %.1f of %d (+%.1f, %.1f%% of games; per 270 +%.1f); dlogit %.2f" % (
        nm, sh, p0.sum(), p1.sum(), len(d), p1.sum() - p0.sum(), 100 * (p1.sum() - p0.sum()) / len(d), 270 * (p1.sum() - p0.sum()) / len(d), -b[2] * sh / 100))
