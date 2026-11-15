"""A release aimed when the enemy queen stands off her towers: is the gradient about her position (not her tower count or the
phase), how often the chance is there while TRAIN_SYNC holds 80..159 gold, and what such releases did in lost races. v16+v17."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean  # noqa: E402
from close import prep, game_tables  # noqa: E402

here = os.path.dirname(os.path.abspath(__file__))
W = pd.concat([pd.read_pickle(os.path.join(here, "wk-%s.pkl" % v)).assign(ver=v) for v in ("v17", "v16")], ignore_index=True)
b = W[(W.us == 1) & (W.t >= 50) & W.tcov0.notna() & W.hpTow.notna()].copy()
b["off"] = b.enemyTowers - b.tcov0   # her towers that do not cover her at the release
print("our K releases from turn 50, v16+v17:", len(b))
print("A1. Damage by her cover at the release, among releases against 3+ / 4+ enemy towers (so a low cover means she stands off them)")
for mt in (3, 4):
    x = b[b.enemyTowers >= mt]
    s = "  enemy towers >= %d (n=%d):" % (mt, len(x))
    for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 99)):
        y = x[(x.tcov0 >= lo) & (x.tcov0 < hi)]
        if len(y):
            mu, a, c = boot_mean(y.damage.values)
            s += " cover %d%s: n=%d (%.0f%%) dmg %.2f (%.2f..%.2f) |" % (lo, "+" if hi == 99 else "", len(y), 100 * len(y) / len(x), mu, a, c)
    print(s)


def fe(d, cols, label):
    d = d.copy()
    y = d.damage - d.groupby("gid").damage.transform("mean")
    X = np.column_stack([d[c] - d.groupby("gid")[c].transform("mean") for c in cols])
    coef, *_ = np.linalg.lstsq(X, y.values, rcond=None)
    res = y.values - X @ coef
    dof = len(d) - d.gid.nunique() - len(cols)
    sd = np.sqrt(np.diag(res @ res / dof * np.linalg.inv(X.T @ X)))
    print("  %-46s n=%d games %d: %s" % (label, len(d), d.gid.nunique(), "; ".join("%s %+.3f (se %.3f)" % (c, k, s) for c, k, s in zip(cols, coef, sd))))


b["d100"] = b.dist / 100
b["t50"] = b.t / 50
b["hp100"] = b.hpTow / 100
print("A2. Game fixed effects (within a game): damage per release on ...")
fe(b, ["tcov0", "d100"], "cover, distance")
fe(b, ["tcov0", "d100", "enemyTowers", "hp100", "t50"], "cover, distance, her towers, HP/tower, turn/50")
fe(b, ["tcov0", "d100", "enemyTowers", "hp100", "t50", "barracks"], "... + barracks released")
fe(b[b.t >= 100], ["tcov0", "d100", "enemyTowers", "hp100", "t50"], "the same from turn 100")
# opportunities while sync holds
print("A3. While TRAIN_SYNC holds 80..159 gold with every barracks idle (two barracks): how often she stands under <= 1 tower")
for ver in ("v17", "v16"):
    m, t, e, w = prep(ver)
    U, O, WK, WO, BK = game_tables(t, e, w)
    rows = []
    for r in m.itertuples():
        u, o = U[r.gid], O[r.gid]
        wk = WK.get(r.gid)
        busy = set()
        if wk is not None:
            for tt in wk.t:
                for k in range(1, 5):
                    busy.add(tt + k)
        held = u[(u.B >= 2) & (u.gold >= 80) & (u.gold < 160) & (~u.index.isin(busy)) & (u.index <= 235)]
        oc = o.towersCov.reindex(held.index)
        oT = o["T"].reindex(held.index)
        # spells: consecutive held turns = one pending release; count spells with at least one exposed turn
        spells, exposed, first_wait = 0, 0, []
        prev = -10
        cur_exp = False
        start = None
        for tt in held.index:
            if tt != prev + 1:
                if start is not None:
                    spells += 1
                    exposed += int(cur_exp)
                start, cur_exp = tt, False
            if oc[tt] <= 1 and oT[tt] >= 2 and not cur_exp:
                cur_exp = True
                first_wait.append(tt - start)
            prev = tt
        if start is not None:
            spells += 1
            exposed += int(cur_exp)
        rows.append({"gid": r.gid, "res": r.res, "held": len(held), "low": int(((oc <= 1) & (oT >= 2)).sum()), "spells": spells, "exposed": exposed,
                     "wait": np.mean(first_wait) if first_wait else np.nan})
    K = pd.DataFrame(rows)
    for res in ("lostrace", "wonrace", "death", "kill", "all"):
        x = K if res == "all" else K[K.res == res]
        print("  %s %-8s n=%3d: held turns/game %.1f, of them she is under <=1 of her 2+ towers %.1f (%.0f%%); pending-release spells/game %.2f, with an exposed turn %.2f (%.0f%%; first one after %.1f turns); games with >=1 exposed spell %.0f%%" % (
            ver, res, len(x), x.held.mean(), x.low.mean(), 100 * x.low.sum() / max(1, x.held.sum()), x.spells.mean(), x.exposed.mean(), 100 * x.exposed.sum() / max(1, x.spells.sum()),
            x.wait.mean(), 100 * (x.exposed > 0).mean()))
print("A4. Our releases from turn 50 in lost races by her cover at the release (v16+v17)")
G = pd.concat([pd.read_pickle(os.path.join(here, "close-%s.pkl" % v)) for v in ("v17", "v16")], ignore_index=True)
x = b.drop(columns=["res"]).merge(G[["gid", "res", "margin"]], on="gid")
for res in ("lostrace", "wonrace"):
    for lab, y in (("cover <= 1", x[(x.res == res) & (x.tcov0 <= 1)]), ("cover 2+", x[(x.res == res) & (x.tcov0 >= 2)])):
        d = y.damage.values
        mu, a, c = boot_mean(d)
        print("  %-8s %-10s n=%3d: dmg %.2f (%.2f..%.2f); P(>=1) %.2f P(>=3) %.2f P(>=5) %.2f; her towers %.2f; dist %.0f" % (res, lab, len(d), mu, a, c, (d >= 1).mean(), (d >= 3).mean(), (d >= 5).mean(), y.enemyTowers.mean(), y.dist.mean()))
