"""Section 2: the offense, both sides. Releases, damage per release and its determinants, unspent gold, giants."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load_all  # noqa: E402

m, t, e, w = load_all()
m["res"] = np.where(m.won == 1, np.where(m.race == 1, "won race", np.where(m.killed == 1, "won kill", "won other")),
                    np.where(m.race == 1, "lost race", np.where(m.died == 1, "lost death", "lost other")))
ng = len(m)
w = w.merge(m[["gid", "res", "rating", "won", "race"]], on="gid")

print("2a. Releases per game by type and side (a release = barracks of one type starting training on one turn)")
for us in (1, 0):
    b = w[w.us == us]
    c = b.groupby("type").size() / ng
    bk = b[b.type == "K"]
    print("  %s: K %.2f (barracks-trainings %.2f = %.1f knights), A %.2f, G %.2f; K from t50 %.2f; K release dist median %.0f mean %.0f, fwd %.3f" % (
        "us  " if us else "them", c.get("K", 0), bk.barracks.sum() / ng, 4 * bk.barracks.sum() / ng, c.get("A", 0), c.get("G", 0), (bk.t >= 50).sum() / ng,
        bk.dist.median(), bk.dist.mean(), bk.fwd.mean()))

print("\n2b. Per result: knight releases/game, knights/game, damage per K release (35-turn window), enemy towers at release, enemy tower HP per tower, dist")
for res in ("won race", "won kill", "lost race", "lost death"):
    ids = set(m[m.res == res].gid)
    n = len(ids)
    parts = []
    for us in (1, 0):
        b = w[(w.us == us) & (w.type == "K") & (w.gid.isin(ids))]
        parts.append("rel %.1f kn %.1f dmg/rel %.2f dmg/kn %.2f eTow %.2f hp/tow %.0f dist %.0f goldLeft %.0f" % (
            len(b) / n, 4 * b.barracks.sum() / n, b.damage.mean(), b.damage.sum() / max(1, 4 * b.barracks.sum()), b.enemyTowers.mean(),
            (b.enemyTowerHp / b.enemyTowers.replace(0, np.nan)).mean(), b.dist.mean(), b.goldLeft.mean()))
    print("  %-10s n=%3d | us: %s\n  %-10s       | them: %s" % (res, n, parts[0], "", parts[1]))

# Target queen cover at the release turn and over the window's contact turns.
tt = t.set_index(["gid", "us", "t"])
# For speed build arrays per (gid,us)
grp = {k: g.sort_values("t") for k, g in t.groupby(["gid", "us"])}


def target_info(row):
    foe_us = 1 - row.us  # target queen's "us" flag
    g = grp.get((row.gid, foe_us))
    if g is None:
        return pd.Series({"tcov0": np.nan, "tcovC": np.nan, "tcovW": np.nan, "tT": np.nan})
    a = g[g.t == row.t]
    win = g[(g.t > row.t) & (g.t <= row.t + 35)]
    con = win[win.k250 > 0]
    return pd.Series({"tcov0": a.towersCov.iloc[0] if len(a) else np.nan, "tcovC": con.towersCov.mean() if len(con) else np.nan,
                      "tcovW": win.towersCov.mean() if len(win) else np.nan, "tT": a["T"].iloc[0] if len(a) else np.nan})


wk = w[(w.type == "K") & (w.t >= 30)].copy()
wk = pd.concat([wk, wk.apply(target_info, axis=1)], axis=1)
wk.to_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wk.pkl"))

print("\n2c. Damage per K release (from turn 30) by the TARGET queen's own towers covering her at the release turn (towersCov)")
for us in (1, 0):
    b = wk[wk.us == us]
    s = []
    for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 99)):
        x = b[(b.tcov0 >= lo) & (b.tcov0 < hi)]
        s.append("%d%s: n=%d (%.0f%%) dmg %.2f" % (lo, "+" if hi == 99 else "", len(x), 100 * len(x) / len(b), x.damage.mean()))
    print("  %s releases (target %s): %s" % ("our" if us else "their", "enemy queen" if us else "our queen", "; ".join(s)))

print("\n2d. Damage per K release by mean cover of the target on the window's contact turns (towersCov averaged over contact turns)")
for us in (1, 0):
    b = wk[(wk.us == us) & wk.tcovC.notna()]
    s = []
    for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 99)):
        x = b[(b.tcovC >= lo) & (b.tcovC < hi)]
        s.append("[%d,%s): n=%d dmg %.2f" % (lo, "inf" if hi == 99 else hi, len(x), x.damage.mean()))
    nocon = wk[(wk.us == us) & wk.tcovC.isna()]
    print("  %s: %s; no contact n=%d (%.0f%%)" % ("our" if us else "their", "; ".join(s), len(nocon), 100 * len(nocon) / len(wk[wk.us == us])))

print("\n2e. Damage per K release by enemy towers standing at release and by distance barracks->target queen")
for us in (1, 0):
    b = wk[wk.us == us]
    s = []
    for lo, hi in ((0, 2), (2, 4), (4, 6), (6, 99)):
        x = b[(b.enemyTowers >= lo) & (b.enemyTowers < hi)]
        s.append("tow %d-%s: n=%d dmg %.2f" % (lo, "+" if hi == 99 else hi - 1, len(x), x.damage.mean()))
    print("  %s: %s" % ("our" if us else "their", "; ".join(s)))
    s = []
    for lo, hi in ((0, 600), (600, 800), (800, 1000), (1000, 1200), (1200, 9999)):
        x = b[(b.dist >= lo) & (b.dist < hi)]
        s.append("%d-%s: n=%d (%.0f%%) dmg %.2f" % (lo, hi if hi < 9999 else "", len(x), 100 * len(x) / len(b), x.damage.mean()))
    print("  %s: %s" % ("our" if us else "their", "; ".join(s)))

print("\n2f. Linear model of damage per K release (from turn 30): damage ~ target cover at release + enemy towers + dist/100 + barracks; OLS, both sides")
for us in (1, 0):
    b = wk[(wk.us == us) & wk.tcov0.notna()]
    X = np.column_stack([np.ones(len(b)), b.tcov0, b.enemyTowers, b.dist / 100, b.barracks])
    y = b.damage.values
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ coef
    s2 = res @ res / (len(y) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    print("  %s n=%d: %s" % ("our" if us else "their", len(b), ", ".join("%s %.2f (se %.2f)" % (nm, c, s) for nm, c, s in zip(["const", "tcov0", "eTowers", "dist/100", "barracks"], coef, se))))

print("\n2g. Cover of each queen on the turns enemy knights are within 250 (contact turns, from t50), and HP lost per contact turn by cover")
c = t[(t.t >= 50) & (t.k250 > 0)]
for us in (1, 0):
    b = c[c.us == us]
    n = ng
    s = []
    for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 99)):
        x = b[(b.towersCov >= lo) & (b.towersCov < hi)]
        s.append("%d%s: %.1f turns/game (%.0f%%) %.2f HP/turn" % (lo, "+" if hi == 99 else "", len(x) / n, 100 * len(x) / max(1, len(b)), x.kd.mean()))
    print("  %s queen: contact turns %.1f/game, kd %.1f/game | %s" % ("our" if us else "their", len(b) / n, b.kd.sum() / n, "; ".join(s)))

print("\n2h. Knight damage taken per game by phase and result (kd = HP lost to knights; td = HP lost to towers)")
t2 = t.merge(m[["gid", "res"]], on="gid")
for res in ("won race", "lost race", "won kill", "lost death"):
    b = t2[t2.res == res]
    n = b.gid.nunique()
    s = []
    for us in (1, 0):
        x = b[b.us == us]
        ph = [x[(x.t >= lo) & (x.t < lo + 50)].kd.sum() / n for lo in (0, 50, 100, 150, 200)]
        s.append("%s kd %s = %.1f, td %.1f" % ("us  " if us else "them", "/".join("%.1f" % p for p in ph), x.kd.sum() / n, x.td.sum() / n))
    print("  %-10s n=%3d: %s | %s" % (res, n, s[0], s[1]))

print("\n2i. Unspent gold (bank at turn start), both sides, mean by phase; share of turns with bank >= 80 / >= 160")
for us in (1, 0):
    b = t[t.us == us]
    s = []
    for lo in (0, 50, 100, 150, 200):
        x = b[(b.t >= lo) & (b.t < lo + 50)]
        s.append("%d-%d: %.0f (>=80 %.0f%%, >=160 %.0f%%)" % (lo, lo + 49, x.gold.mean(), 100 * (x.gold >= 80).mean(), 100 * (x.gold >= 160).mean()))
    print("  %s: %s" % ("us  " if us else "them", "; ".join(s)))
gl = t.sort_values("t").groupby(["gid", "us"]).tail(1)
print("  bank at game end: us %.0f, them %.0f; in lost races us %.0f them %.0f; in lost deaths us %.0f them %.0f" % (
    gl[gl.us == 1].gold.mean(), gl[gl.us == 0].gold.mean(),
    gl[(gl.us == 1) & gl.gid.isin(m[m.res == "lost race"].gid)].gold.mean(), gl[(gl.us == 0) & gl.gid.isin(m[m.res == "lost race"].gid)].gold.mean(),
    gl[(gl.us == 1) & gl.gid.isin(m[m.res == "lost death"].gid)].gold.mean(), gl[(gl.us == 0) & gl.gid.isin(m[m.res == "lost death"].gid)].gold.mean()))
# spend accounting: earned + 100 start - bank end = spent; knights spent = 80*barracks-trainings, giants 140, archers 100
for us in (1, 0):
    earned = t[t.us == us].groupby("gid").income.sum()
    bank = gl[gl.us == us].set_index("gid").gold
    ww = w[w.us == us]
    cost = (ww.type.map({"K": 80, "A": 100, "G": 140}) * ww.barracks).groupby(ww.gid).sum().reindex(earned.index).fillna(0)
    kcost = (80 * ww[ww.type == "K"].barracks).groupby(ww[ww.type == "K"].gid).sum().reindex(earned.index).fillna(0)
    print("  %s: earned %.0f + 100 start; spent on creeps %.0f (knights %.0f); bank end %.0f; unexplained %.0f" % (
        "us  " if us else "them", earned.mean(), cost.mean(), kcost.mean(), bank.mean(), (earned + 100 - cost - bank).mean()))

print("\n2j. Giants (opponents): games with >=1 giant release, outcomes, our towers lost to giants")
gg = w[(w.type == "G")]
gid_their_g = set(gg[gg.us == 0].gid)
gid_our_g = set(gg[gg.us == 1].gid)
tl = e[(e.event == "lost") & (e.kind == "TOWER")]
m["oppG"] = m.gid.isin(gid_their_g).astype(int)
m["ourTowersGiant"] = m.gid.map(tl[(tl.us == 1) & (tl.cause == "giant")].groupby("gid").size()).fillna(0)
m["ourTowersMelt"] = m.gid.map(tl[(tl.us == 1) & (tl.cause == "melt")].groupby("gid").size()).fillna(0)
m["oppGiants"] = m.gid.map(gg[gg.us == 0].groupby("gid").barracks.sum()).fillna(0)
print("  our giant releases: %d games; opponents': %d games (%.1f%%), %.2f giants/game in those" % (len(gid_our_g), len(gid_their_g), 100 * len(gid_their_g) / ng, m[m.oppG == 1].oppGiants.mean()))
for g in (1, 0):
    b = m[m.oppG == g]
    print("  oppGiants=%d: n=%d win %.1f%% (rating mean %.2f), died %.1f%%, lost race %.1f%%, our towers lost to giants %.2f/game, melted %.2f/game" % (
        g, len(b), 100 * b.won.mean(), b.rating.mean(), 100 * b.died.mean(), 100 * ((b.won == 0) & (b.race == 1)).mean(), b.ourTowersGiant.mean(), b.ourTowersMelt.mean()))
first_g = gg[gg.us == 0].groupby("gid").t.min()
print("  first opponent giant release turn: median %.0f, q25 %.0f, q75 %.0f" % (first_g.median(), first_g.quantile(.25), first_g.quantile(.75)))
m.to_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "games2.pkl"))
