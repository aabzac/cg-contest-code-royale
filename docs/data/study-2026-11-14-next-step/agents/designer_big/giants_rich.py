"""Rating-controlled: enemy giants vs enemy richness (max income >= 8) as predictors of our win (v15+v16 Gold placement)."""
import os
import numpy as np
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
PROBE = {"v16": MAIN + "/replays/study/gold-v16-2026-11-14/probe", "v15": MAIN + "/replays/study/gold-v16-2026-11-14/probe-v15"}
m = pd.read_pickle(os.path.join(HERE, "m.pkl")).set_index("gid")
for ver, d in PROBE.items():
    t = pd.read_csv(d + "/turns.csv", usecols=["gid", "us", "t", "income", "eGiants", "T"])
    t = t[t.gid.isin(set(m[m.ver == ver].index))]
    us = t[t.us == 1]
    op = t[t.us == 0]
    g = us.groupby("gid").eGiants.max()
    r = op.groupby("gid").income.max()
    m.loc[g.index, "giants"] = (g > 0).astype(float)
    m.loc[r.index, "rich"] = (r >= 8).astype(float)
    ft = us[us.eGiants > 0].groupby("gid").t.min()
    m.loc[ft.index, "giantT"] = ft
def logit(X, y):
    X = np.column_stack([np.ones(len(y)), X]); b = np.zeros(X.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-X @ b)); H = X.T @ (X * (p * (1 - p))[:, None]); st = np.linalg.solve(H, X.T @ (y - p)); b += st
        if abs(st).max() < 1e-10: break
    return b, np.sqrt(np.diag(np.linalg.inv(H)))
d = m.dropna(subset=["giants", "rich", "rating"])
print("n", len(d), "giants share %.3f rich share %.3f both %.3f; first giant on board median t %.0f" % (d.giants.mean(), d.rich.mean(), (d.giants * d.rich).mean(), d.giantT.median()))
print(d.groupby(["rich", "giants"]).agg(n=("won", "size"), rating=("rating", "mean"), won=("won", "mean")).round(3).to_string())
b, se = logit(np.column_stack([d.rating, d.giants, d.rich]), d.won.values.astype(float))
print("logit won ~ rating + giants + rich: giants %+.2f (%.2f) rich %+.2f (%.2f)" % (b[2], se[2], b[3], se[3]))
b, se = logit(np.column_stack([d.rating, d.giants, d.rich, d.giants * d.rich]), d.won.values.astype(float))
print("  + interaction: giants %+.2f (%.2f) rich %+.2f (%.2f) gxr %+.2f (%.2f)" % (b[2], se[2], b[3], se[3], b[4], se[4]))
