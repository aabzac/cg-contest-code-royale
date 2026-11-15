"""Kill shots and the enemy queen off her towers (v17; v16 beside it).
K1: lost games (lost races and deaths) by the enemy queen's HP at the end; turns on which the enemy queen had <= 20 / <= 10 HP while we
    held 80..159 gold with every barracks idle (TRAIN_SYNC's hold); the greedy replay's extra trainings before the game's end.
K2: the enemy queen's cover over the game and at our releases; damage by cover within a game (game fixed effects)."""
import os
import sys
import math

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean  # noqa: E402
from close import prep, game_tables, simulate  # noqa: E402

for ver in ("v17", "v16"):
    m, t, e, w = prep(ver)
    U, O, WK, WO, BK = game_tables(t, e, w)
    print("=" * 100)
    print(ver)
    rows = []
    for r in m.itertuples():
        u, o = U[r.gid], O[r.gid]
        wk = WK.get(r.gid)
        busy = set()
        if wk is not None:
            for tt in wk.t:
                for k in range(1, 5):
                    busy.add(tt + k)
        both = u[(u.B >= 2)]
        held = both[(both.gold >= 80) & (both.gold < 160) & (~both.index.isin(busy))]
        ohp = o.hp.reindex(held.index)
        T = int(u.index.max())
        d = {"gid": r.gid, "res": r.res, "ohpEnd": r.oppHpEnd, "hpEnd": r.hpEnd, "minOhp": o.hpAfter.min(), "held": len(held), "held20": int((ohp <= 20).sum()), "held10": int((ohp <= 10).sum()),
             "len": T + 1, "t20": int(o[o.hp <= 20].index.min()) if (o.hp <= 20).any() else -1}
        rows.append(d)
    K = pd.DataFrame(rows)
    for res in ("lostrace", "death", "wonrace", "kill"):
        x = K[K.res == res]
        print("  %-8s n=%3d | enemy queen's HP at the end: <=5: %d, <=10: %d, <=20: %d, mean %.1f | games with sync-held turns while she had <=20 HP: %d (mean held turns there %.1f); <=10 HP: %d" % (
            res, len(x), (x.ohpEnd <= 5).sum(), (x.ohpEnd <= 10).sum(), (x.ohpEnd <= 20).sum(), x.ohpEnd.mean(), (x.held20 > 0).sum(),
            x[x.held20 > 0].held20.mean() if (x.held20 > 0).any() else 0, (x.held10 > 0).sum()))
    lost = K[K.res.isin(["lostrace", "death"])]
    print("  lost games with the enemy queen at <= 10 HP at the end: %d of %d; the list (res, our HP, her HP, sync-held turns while she had <= 20):" % ((lost.ohpEnd <= 10).sum(), len(lost)))
    for r in lost[lost.ohpEnd <= 10].sort_values("ohpEnd").itertuples():
        print("     %d %-8s %3d:%-3d held20 %d, turn she first had <=20: %d, length %d" % (r.gid, r.res, r.hpEnd, r.ohpEnd, r.held20, r.t20, r.len))
    # K2
    o = t[(t.us == 0) & (t.t >= 30)]
    print("  K2. the enemy queen's cover on all turns from 30: 0 towers %.1f%%, 1 tower %.1f%%, 2 %.1f%%, 3 %.1f%%, 4+ %.1f%%" % tuple(
        100 * x for x in ((o.towersCov == 0).mean(), (o.towersCov == 1).mean(), (o.towersCov == 2).mean(), (o.towersCov == 3).mean(), (o.towersCov >= 4).mean())))
    # persistence: P(cover <= 1 ten turns later | cover <= 1 now)
    oo = o.sort_values(["gid", "t"]).copy()
    oo["cov10"] = oo.groupby("gid").towersCov.shift(-10)
    oo["cov15"] = oo.groupby("gid").towersCov.shift(-15)
    lo = oo[oo.towersCov <= 1]
    print("      she stands under <= 1 tower now -> under <= 1 ten turns later %.0f%%, fifteen turns later %.0f%% (unconditional %.0f%%)" % (
        100 * (lo.cov10 <= 1).mean(), 100 * (lo.cov15 <= 1).mean(), 100 * (oo.towersCov <= 1).mean()))
    wk = pd.read_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wk-%s.pkl" % ver)) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wk-%s.pkl" % ver)) else None
    if wk is not None:
        b = wk[(wk.us == 1) & (wk.t >= 50) & wk.tcov0.notna()].copy()
        # game fixed effects: demean damage and cover within the game
        b["dm"] = b.damage - b.groupby("gid").damage.transform("mean")
        b["cm"] = b.tcov0 - b.groupby("gid").tcov0.transform("mean")
        b["dd"] = b.dist / 100 - (b.dist / 100).groupby(b.gid).transform("mean")
        X = np.column_stack([b.cm, b.dd])
        coef, *_ = np.linalg.lstsq(X, b.dm.values, rcond=None)
        res = b.dm.values - X @ coef
        dof = len(b) - b.gid.nunique() - 2
        sd = np.sqrt(np.diag(res @ res / dof * np.linalg.inv(X.T @ X)))
        print("      our releases from t50, game fixed effects: damage per tower of her cover at release %+.2f (se %.2f); per 100 of distance %+.2f (se %.2f); n=%d in %d games" % (
            coef[0], sd[0], coef[1], sd[1], len(b), b.gid.nunique()))
        print("      her cover at our releases from t50: <=1 tower in %.0f%% of them (damage %.2f), 2+ in %.0f%% (damage %.2f)" % (
            100 * (b.tcov0 <= 1).mean(), b[b.tcov0 <= 1].damage.mean(), 100 * (b.tcov0 >= 2).mean(), b[b.tcov0 >= 2].damage.mean()))
