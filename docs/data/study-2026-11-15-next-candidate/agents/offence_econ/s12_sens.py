"""Sensitivity of the forward-alone window: the 'pre' damage of our doubles when the window ends 1, 2 or 3 turns before lagmin(back);
where the second barracks stands; the previous release's age at a double (contamination check); bootstrap of the low-model gain by game."""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, fm, se  # noqa: E402
import s8_fwd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    GT = pd.read_pickle(os.path.join(HERE, "gt-%s.pkl" % ver))
    res = dict(zip(m.gid, m.res))
    for gid, G in GT.items():
        T = G["T"]
        rel = sorted(G["rel"])
        for i, (tt, nb, d) in enumerate(rel):
            if tt < 50 or nb < 2:
                continue
            bs = sorted(s8_fwd.bars_at(G, tt), key=lambda b: s8_fwd.bdist(G, b, tt))
            if len(bs) < 2:
                continue
            nxt = rel[i + 1][0] if i + 1 < len(rel) else 10 ** 9
            prev = rel[i - 1][0] if i > 0 else -100
            end = int(min(tt + 35, T, nxt + 5))
            df, db = s8_fwd.bdist(G, bs[0], tt), s8_fwd.bdist(G, bs[1], tt)
            lb = s8_fwd.lagmin(db)
            okd = G["okd"]
            tot = float(okd[tt + 1:end + 1].sum())
            pres = [float(okd[tt + 1:min(end, tt + lb - k) + 1].sum()) for k in (1, 2, 3)]
            early = float(okd[tt + 1:min(end, tt + s8_fwd.lagmin(df) - 2) + 1].sum())   # before the forward group can hit: older knights
            rows.append({"ver": ver, "gid": gid, "t": tt, "res": res[gid], "df": df, "db": db, "tot": tot, "pre1": pres[0], "pre2": pres[1], "pre3": pres[2], "early": early, "age": tt - prev})
D = pd.DataFrame(rows)
for ver in ("v17", "v16"):
    x = D[D.ver == ver]
    print("%s doubles n=%d: total %.2f; forward-alone window ending 1/2/3 turns before lagmin(back): %.2f / %.2f / %.2f; damage before the forward group can hit (older knights) %.2f; previous release median %.0f turns before (under 30: %.0f%%)" % (
        ver, len(x), x.tot.mean(), x.pre1.mean(), x.pre2.mean(), x.pre3.mean(), x.early.mean(), x.age.median(), 100 * (x.age < 30).mean()))
    for lab, y in (("lost races", x[x.res.isin(["lost race", "tie-lost"])]), ("won races", x[x.res == "won race"])):
        print("   %-10s n=%3d total %.2f pre1 %.2f pre2 %.2f pre3 %.2f early %.2f" % (lab, len(y), y.tot.mean(), y.pre1.mean(), y.pre2.mean(), y.pre3.mean(), y.early.mean()))
    # low-model gain per double with the strictest window, bootstrap over games
    g = x.groupby("gid").agg(n=("tot", "size"), gain=("pre3", "sum"), post=("tot", "sum"))
    # gain per double = pre - (tot - pre) = 2 pre - tot
    x = x.assign(g3=2 * x.pre3 - x.tot, g1=2 * x.pre1 - x.tot)
    per_game = x.groupby("gid")[["g3", "g1"]].sum()
    n_games = 270
    v3 = np.concatenate([per_game.g3.values, np.zeros(n_games - len(per_game))])
    v1 = np.concatenate([per_game.g1.values, np.zeros(n_games - len(per_game))])
    print("   low-model gain per game (2*pre - total, summed over a game's doubles; all 270 games): window -1: %s; window -3: %s" % (fm(v1), fm(v3)))
    eb = None
# where the second barracks stands (v17)
m, t, e, w = load("v17")
bk = e[(e.us == 1) & (e.event == "built") & (e.kind == "BARRACKS-K")].sort_values(["gid", "t"])
sec = bk.groupby("gid").nth(1)
fir = bk.groupby("gid").nth(0)
print("v17 second knight barracks: n=%d of %d games; built at turn median %.0f; fwd mean %.3f, below 0.30 in %.0f%%, 0.30-0.45 %.0f%%, 0.45+ %.0f%%; first barracks fwd %.3f; enemy queen dist at build: second %.0f, first %.0f" % (
    len(sec), len(m), sec.t.median(), sec.fwd.mean(), 100 * (sec.fwd < 0.30).mean(), 100 * ((sec.fwd >= 0.30) & (sec.fwd < 0.45)).mean(), 100 * (sec.fwd >= 0.45).mean(), fir.fwd.mean(),
    sec.enemyQueenDist.mean(), fir.enemyQueenDist.mean()))
lostb = e[(e.us == 1) & (e.event == "lost") & (e.kind == "BARRACKS-K")]
print("   our knight barracks lost: %d (%.2f/game), causes %s" % (len(lostb), len(lostb) / len(m), lostb.cause.value_counts().to_dict()))
res = dict(zip(m.gid, m.res))
sec = sec.assign(res=sec.gid.map(res))
print("   games with a second barracks by result: %s (of %s)" % (sec.res.value_counts().to_dict(), m.res.value_counts().to_dict()))
