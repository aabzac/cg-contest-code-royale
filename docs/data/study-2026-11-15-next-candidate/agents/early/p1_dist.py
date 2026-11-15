"""(1) The distribution of the HP our queen loses to knights on turns 0-24 and 25-49 in v17's Gold games and its price
at equal opponent rating (logit), rechecked on v17 alone, on v16 alone and pooled."""
import os
import pickle
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, boot_ci, logit_fit, se_mean, show  # noqa: E402

f17 = pickle.load(open(os.path.join(HERE, "feat-v17.pkl"), "rb"))
f16 = pickle.load(open(os.path.join(HERE, "feat-v16.pkl"), "rb"))
SCALE = 3.14  # Gold scale named in the task (points per logit unit of rating)


def dist(df, col):
    x = df[col].values
    lo, hi = boot_ci(x)
    q = np.percentile(x, [25, 50, 75, 90])
    return "mean %.2f (%.2f..%.2f), q25/50/75/90 %d/%d/%d/%d, zero %.0f %%, >=5 %.0f %%, >=10 %.0f %%, >=20 %.0f %%, max %d" % (
        x.mean(), lo, hi, q[0], q[1], q[2], q[3], 100 * (x == 0).mean(), 100 * (x >= 5).mean(), 100 * (x >= 10).mean(), 100 * (x >= 20).mean(), x.max())


for name, f in (("v17", f17), ("v16", f16)):
    us = f[f.us == 1]
    them = f[f.us == 0]
    print("== %s: %d games, won %d, died %d" % (name, len(us), us.won.sum(), us.died.sum()))
    for col in ("kd0_25", "kd25_50", "kd0_50", "kd50_75", "kd75_100", "kd50_100", "kd0_100", "kd100_250"):
        print("  us   %-10s %s" % (col, dist(us, col)))
    for col in ("kd0_25", "kd25_50", "kd0_50", "kd50_100"):
        print("  them %-10s %s" % (col, dist(them, col)))
    print("  share of the game's knight HP: 0-49 %.1f of %.1f; start HP %.1f; hp50 %.1f" % (us.kd0_50.mean(), (us.kd0_100 + us.kd100_250).mean(), us.startHp.mean(), us.hp50.mean()))
    # result by band of kd0_50
    for lo, hi in ((0, 1), (1, 5), (5, 10), (10, 15), (15, 20), (20, 30), (30, 999)):
        g = us[(us.kd0_50 >= lo) & (us.kd0_50 < hi)]
        if len(g):
            print("    kd0-49 in [%d,%d): %3d games (%.0f %%), won %.0f %%, died %.0f %%, lost race %.0f %%, opp rating %.2f, their kd0-49 %.1f" % (
                lo, hi, len(g), 100 * len(g) / len(us), 100 * g.won.mean(), 100 * g.died.mean(), 100 * ((g.won == 0) & (g.died == 0)).mean(), g.rating.mean(),
                them.set_index("gid").loc[g.gid].kd0_50.mean()))

print()
print("== logit(win) at equal opponent rating; coefficient per HP; rating points per HP = coef * %.2f" % SCALE)


def fit(df, cols, label):
    X = df[cols].values.astype(float)
    b, se, names, ll = logit_fit(X, df.won.values, cols)
    print("-- %s (n=%d, ll %.1f)" % (label, len(df), ll))
    show(b, se, names)
    return b, se


def merged(f):
    us = f[f.us == 1].set_index("gid")
    th = f[f.us == 0].set_index("gid")
    d = us.copy()
    d["dealt0_50"] = th.kd0_50
    d["dealt0_25"] = th.kd0_25
    d["dealt25_50"] = th.kd25_50
    d["dealt50_100"] = th.kd50_100
    return d.reset_index()


m17, m16 = merged(f17), merged(f16)
pool = pd.concat([m17, m16])
for label, d in (("v17", m17), ("v16", m16), ("v16+v17", pool)):
    fit(d, ["rating", "kd0_50"], label + ": rating + kd0-49")
    fit(d, ["rating", "kd0_50", "dealt0_50"], label + ": rating + kd0-49 + dealt0-49")
    fit(d, ["rating", "kd0_25", "kd25_50", "dealt0_50"], label + ": rating + kd0-24 + kd25-49 + dealt")
    fit(d, ["rating", "kd0_50", "dealt0_50", "startHp"], label + ": + startHp")
    fit(d, ["rating", "kd0_50", "kd50_100", "dealt0_50", "dealt50_100"], label + ": + 50-99")
b, se = fit(m17, ["rating", "kd0_50", "dealt0_50"], "v17 again for the price")
print("v17 price: %.3f logit per HP (se %.3f) = %.3f rating points per HP (se %.3f)" % (b[2], se[2], b[2] * SCALE, se[2] * SCALE))
b, se = fit(pool, ["rating", "kd0_50", "dealt0_50"], "pool again for the price")
print("pool price: %.3f logit per HP (se %.3f) = %.3f rating points per HP (se %.3f)" % (b[2], se[2], b[2] * SCALE, se[2] * SCALE))

# bootstrap the v17 price
rnd = np.random.default_rng(1)
bs = []
X = m17[["rating", "kd0_50", "dealt0_50"]].values.astype(float)
y = m17.won.values
for _ in range(1000):
    i = rnd.integers(0, len(y), len(y))
    try:
        bb, _, _, _ = logit_fit(X[i], y[i])
        bs.append(bb[2])
    except Exception:
        pass
bs = np.sort(bs)
print("v17 price bootstrap 95 %%: %.3f..%.3f logit per HP" % (bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs))]))

# races only / non-death
for label, d in (("v17 games that reach turn 250 (races)", m17[m17.turns >= 250]), ("v17 not died", m17[m17.died == 0])):
    fit(d, ["rating", "kd0_50", "dealt0_50"], label)

# What would saving X HP be worth: marginal effect, mean p(1-p)
X = m17[["rating", "kd0_50", "dealt0_50"]].values.astype(float)
b, se, _, _ = logit_fit(X, m17.won.values)
p = 1 / (1 + np.exp(-(b[0] + X @ b[1:])))
print("v17: mean p(1-p) %.3f -> one HP saved on turns 0-49 in every game = %+.2f wins of 270 (inferred from the fitted logit)" % ((p * (1 - p)).mean(), -b[2] * (p * (1 - p)).sum()))
# cap experiment: if games with kd0_50 >= 10 were capped at 10 / at the median
for cap in (15, 10, 5):
    X2 = X.copy()
    X2[:, 1] = np.minimum(X2[:, 1], cap)
    p2 = 1 / (1 + np.exp(-(b[0] + X2 @ b[1:])))
    print("   capping kd0-49 at %d: saved %.2f HP/game, predicted wins %+.1f of 270 (%.2f rating points at 0.05/flip) [model-implied, correlational]" % (
        cap, (X[:, 1] - X2[:, 1]).mean(), (p2 - p).sum(), (p2 - p).sum() * 0.05))
