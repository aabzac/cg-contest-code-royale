"""(a) Forward-first in the kill races: lost deaths with doubles, Monte Carlo as in s8 (the change in HP dealt against her HP at our death).
(b) The distance gradient of our releases on the arena and against each local opponent (the same OLS), to say which local opponent
    represents the offence lever: doubles: total ~ fwd dist + gap + her cover; singles from t50: total ~ dist + her cover."""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, fm, se, MAIN  # noqa: E402
import s8_fwd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(1)


def ols(y, cols, names):
    X = np.column_stack([np.ones(len(y))] + cols)
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    sd = np.sqrt(np.diag(np.linalg.inv(X.T @ X) * r.var(ddof=X.shape[1])))
    return ", ".join("%s %+.3f (se %.3f)" % (nm, v, s) for nm, v, s in zip(["const"] + names, b, sd))


frames = {}
for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    GT = pd.read_pickle(os.path.join(HERE, "gt-%s.pkl" % ver))
    D = s8_fwd.doubles(GT, dict(zip(m.gid, m.res)))
    D["ver"] = ver
    frames[ver] = (m, D)
pool_all = pd.concat([frames[v][1] for v in frames])
pool = pool_all[(pool_all.nb >= 2) & (pool_all.res == "lost death")]
print("(a) doubles in lost deaths, v17+v16: n=%d total %s pre %s post %s" % (len(pool), fm(pool.tot), fm(pool.pre), fm(pool.post)))
for ver in ("v17", "v16"):
    m, D = frames[ver]
    deaths = m[m.res == "lost death"]
    dd = D[D.nb >= 2]
    N = 4000
    for model, rho in (("low", 0.0), ("mid", 0.5), ("high", 1.0)):
        Fpool = (pool.pre + rho * pool.post).values
        flips = 0.0
        ng = 0
        det = []
        for r in deaths.itertuples():
            mine = dd[dd.gid == r.gid]
            if not len(mine):
                continue
            ng += 1
            delta = np.zeros(N)
            for x in mine.itertuples():
                delta += rng.choice(Fpool, size=N) - (1 - rho) * x.post
            p = (delta >= r.oppHpEnd).mean()
            flips += p
            det.append((r.oppHpEnd, len(mine), round(p, 2)))
        print("  %s model %-4s: deaths %d, with doubles %d; expected deaths turned into kills %.1f; (her HP at our death, doubles, P): %s" % (
            ver, model, len(deaths), ng, flips, sorted(det)[:12] if model == "mid" else ""))

print("\n(b) the distance gradient, arena and local")
dd = pool_all[pool_all.nb >= 2]
print("  arena v17+v16 doubles n=%d: total ~ %s" % (len(dd), ols(dd.tot.values, [dd["df"].values / 100, (dd.db - dd["df"]).values / 100, dd["cov"].values], ["fwd/100", "gap/100", "cover"])))
ss = pool_all[(pool_all.nb == 1)]
print("  arena v17+v16 singles from t50 n=%d: total ~ %s; mean %.2f at dist %.0f" % (len(ss), ols(ss.tot.values, [ss["df"].values / 100, ss["cov"].values], ["dist/100", "cover"]), ss.tot.mean(), ss["df"].mean()))
for opp in ("rival1", "rival", "field", "v16"):
    GT = pd.read_pickle(os.path.join(HERE, "gt-local-%s.pkl" % opp))
    g = pd.read_csv(MAIN + "/replays/study/gold-v17-2026-11-14/local-v17-vs-%s/games.csv" % opp)
    res = {r.gid: (("won race" if r.won else "lost race") if r.turns >= 250 else ("won kill" if r.won else "lost death")) for r in g.itertuples()}
    D = s8_fwd.doubles(GT, res)
    dd = D[D.nb >= 2]
    ss = D[D.nb == 1]
    print("  local vs %-6s doubles n=%d: total ~ %s" % (opp, len(dd), ols(dd.tot.values, [dd["df"].values / 100, (dd.db - dd["df"]).values / 100, dd["cov"].values], ["fwd/100", "gap/100", "cover"])))
    print("        singles from t50 n=%d: total ~ %s; mean %.2f at dist %.0f" % (len(ss), ols(ss.tot.values, [ss["df"].values / 100, ss["cov"].values], ["dist/100", "cover"]), ss.tot.mean(), ss["df"].mean()))
    # the same Monte Carlo sizing as the arena: the per-double gain under the three models
    for model, rho in (("low", 0.0), ("mid", 0.5), ("high", 1.0)):
        F = dd.pre + rho * dd.post
        gain = F.mean() - (1 - rho) * dd.post.mean()
        print("        model %-4s: forward release %.2f; per double %+.2f (%+.0f%%); per game %+.2f HP" % (model, F.mean(), gain, 100 * gain / dd.tot.mean(), gain * len(dd) / len(g)))
    races = g[g.turns >= 250]
    lost = races[races.won == 0]
    mar = (lost.oppScore - lost.score)
    print("        local lost races %d of %d games: margin <=3: %d, <=5: %d, <=10: %d; draws %d" % (len(lost), len(g), (mar <= 3).sum(), (mar <= 5).sum(), (mar <= 10).sum(), g.draw.sum()))
