"""(2) Offence in v17's Gold games, both sides: releases, damage per release and its determinants, knights that never reach the queen."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, se  # noqa: E402

VER = sys.argv[1] if len(sys.argv) > 1 else "v17"
m, t, e, w = load(VER)
m = m[m.removed == 0].copy()
ids = set(m.gid)
t = t[t.gid.isin(ids)]
w = w[w.gid.isin(ids)]
m["res"] = np.where(m.died == 1, "lost death", np.where(m.killed == 1, "won kill", np.where(m.won == 1, "won race", "lost race")))
ng = len(m)
w = w.merge(m[["gid", "res", "rating", "won", "race"]], on="gid")
print(VER, "games", ng)

print("2a. Releases per game by type and side (a release = the barracks of one type that start training on one turn)")
for us in (1, 0):
    b = w[w.us == us]
    c = b.groupby("type").size() / ng
    bk = b[b.type == "K"]
    print("  %s: K %.2f (barracks-trainings %.2f = %.1f knights), A %.2f, G %.2f; K by phase 0-49 %.2f, 50-99 %.2f, 100-149 %.2f, 150-199 %.2f, 200-249 %.2f; dist median %.0f mean %.0f, fwd %.3f" % (
        "us  " if us else "them", c.get("K", 0), bk.barracks.sum() / ng, 4 * bk.barracks.sum() / ng, c.get("A", 0), c.get("G", 0),
        (bk.t < 50).sum() / ng, ((bk.t >= 50) & (bk.t < 100)).sum() / ng, ((bk.t >= 100) & (bk.t < 150)).sum() / ng, ((bk.t >= 150) & (bk.t < 200)).sum() / ng, (bk.t >= 200).sum() / ng,
        bk.dist.median(), bk.dist.mean(), bk.fwd.mean()))
    print("        games with giants %d, archers %d" % (b[b.type == "G"].gid.nunique(), b[b.type == "A"].gid.nunique()))

print("\n2b. Per result: knight releases/game, knights/game, damage per K release (35-turn window), share of releases with zero damage / zero contact")
for res in ("won race", "won kill", "lost race", "lost death"):
    gi = set(m[m.res == res].gid)
    n = len(gi)
    for us in (1, 0):
        b = w[(w.us == us) & (w.type == "K") & (w.gid.isin(gi))]
        print("  %-10s n=%3d %s: rel %.1f kn %.1f dmg/rel %.2f dmg/kn %.2f zero-dmg %.0f%% zero-contact %.0f%% eTow %.2f hp/tow %.0f dist %.0f goldLeft %.0f" % (
            res, n, "us  " if us else "them", len(b) / n, 4 * b.barracks.sum() / n, b.damage.mean(), b.damage.sum() / max(1, 4 * b.barracks.sum()),
            100 * (b.damage == 0).mean(), 100 * (b.contactTurns == 0).mean(), b.enemyTowers.mean(),
            (b.enemyTowerHp / b.enemyTowers.replace(0, np.nan)).mean(), b.dist.mean(), b.goldLeft.mean()))

grp = {k: g.sort_values("t").set_index("t") for k, g in t.groupby(["gid", "us"])}


def target_info(row):
    g = grp.get((row.gid, 1 - row.us))
    if g is None or row.t not in g.index:
        return pd.Series({"tcov0": np.nan, "tcovC": np.nan, "tcovMin": np.nan, "tT": np.nan, "tHp": np.nan})
    a = g.loc[row.t]
    win = g[(g.index > row.t) & (g.index <= row.t + 35)]
    con = win[win.k250 > 0]
    return pd.Series({"tcov0": a.towersCov, "tcovC": con.towersCov.mean() if len(con) else np.nan, "tcovMin": con.towersCov.min() if len(con) else np.nan,
                      "tT": a["T"], "tHp": a.hp})


wk = w[(w.type == "K")].copy()
wk = pd.concat([wk, wk.apply(target_info, axis=1)], axis=1)
wk["hpTow"] = wk.enemyTowerHp / wk.enemyTowers.replace(0, np.nan)
wk.to_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wk-%s.pkl" % VER))


def row(b, label):
    if len(b) == 0:
        return "%s: n=0" % label
    mu, lo, hi = boot_mean(b.damage.values)
    return "%s: n=%d dmg %.2f (%.2f..%.2f) zero-dmg %.0f%% no-contact %.0f%%" % (label, len(b), mu, lo, hi, 100 * (b.damage == 0).mean(), 100 * (b.contactTurns == 0).mean())


print("\n2c. Damage per K release by phase and barracks released together (us; then them)")
for us in (1, 0):
    for lo in (0, 30, 50, 100, 150, 200):
        hi = {0: 30, 30: 50, 50: 100, 100: 150, 150: 200, 200: 250}[lo]
        b = wk[(wk.us == us) & (wk.t >= lo) & (wk.t < hi)]
        s = "  %s t%d-%d: " % ("us  " if us else "them", lo, hi - 1)
        s += row(b[b.barracks == 1], "1 barracks") + " | " + row(b[b.barracks >= 2], "2+ barracks")
        s += " | dist %.0f eTow %.2f hp/tow %.0f tcov0 %.2f contact %.1f" % (b.dist.mean(), b.enemyTowers.mean(), b.hpTow.mean(), b.tcov0.mean(), b.contactTurns.mean())
        print(s)

print("\n2d. Damage per K release (from turn 30) by the target queen's cover at release (own towers covering her)")
for us in (1, 0):
    b = wk[(wk.us == us) & (wk.t >= 30)]
    print("  %s:" % ("our releases" if us else "their releases"))
    for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 99)):
        x = b[(b.tcov0 >= lo) & (b.tcov0 < hi)]
        print("     cover %d%s (%.0f%%) %s" % (lo, "+" if hi == 99 else "", 100 * len(x) / len(b), row(x, "")))
print("\n2e. ... by the enemy's towers standing at release; by tower HP per tower; by distance barracks -> target queen")
for us in (1, 0):
    b = wk[(wk.us == us) & (wk.t >= 30)]
    print("  %s:" % ("our releases" if us else "their releases"))
    for lo, hi in ((0, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 99)):
        x = b[(b.enemyTowers >= lo) & (b.enemyTowers < hi)]
        print("     towers %d-%s (%.0f%%) %s" % (lo, "+" if hi == 99 else hi - 1, 100 * len(x) / len(b), row(x, "")))
    for lo, hi in ((0, 300), (300, 450), (450, 600), (600, 801)):
        x = b[(b.hpTow >= lo) & (b.hpTow < hi)]
        print("     hp/tower %d-%d (%.0f%%) %s" % (lo, hi - 1, 100 * len(x) / len(b), row(x, "")))
    for lo, hi in ((0, 500), (500, 700), (700, 900), (900, 1100), (1100, 1300), (1300, 9999)):
        x = b[(b.dist >= lo) & (b.dist < hi)]
        print("     dist %d-%s (%.0f%%) %s" % (lo, hi if hi < 9999 else "", 100 * len(x) / len(b), row(x, "")))

print("\n2f. OLS of damage per K release (from turn 30): damage ~ target cover at release + enemy towers + hp/tower/100 + dist/100 + barracks + targetHp/10")
for us in (1, 0):
    b = wk[(wk.us == us) & (wk.t >= 30) & wk.tcov0.notna() & wk.hpTow.notna()]
    X = np.column_stack([np.ones(len(b)), b.tcov0, b.enemyTowers, b.hpTow / 100, b.dist / 100, b.barracks, b.tHp / 10])
    y = b.damage.values
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ coef
    s2 = r @ r / (len(y) - X.shape[1])
    sd = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    print("  %s n=%d R2 %.3f: %s" % ("our" if us else "their", len(b), 1 - (r @ r) / ((y - y.mean()) @ (y - y.mean())),
                                       ", ".join("%s %.2f (se %.2f)" % (nm, c, s) for nm, c, s in zip(["const", "tcov0", "eTowers", "hp/tow/100", "dist/100", "barracks", "tHp/10"], coef, sd))))

print("\n2g. Our releases: when they do damage and when none (from turn 30)")
b = wk[(wk.us == 1) & (wk.t >= 30)]
z = b[b.damage == 0]
p = b[b.damage > 0]
print("  zero damage: n=%d (%.0f%%): dist %.0f eTow %.2f hp/tow %.0f tcov0 %.2f contact turns %.1f (no contact at all %.0f%%), 2-barracks %.0f%%" % (
    len(z), 100 * len(z) / len(b), z.dist.mean(), z.enemyTowers.mean(), z.hpTow.mean(), z.tcov0.mean(), z.contactTurns.mean(), 100 * (z.contactTurns == 0).mean(), 100 * (z.barracks >= 2).mean()))
print("  some damage: n=%d (%.0f%%): dist %.0f eTow %.2f hp/tow %.0f tcov0 %.2f contact turns %.1f, 2-barracks %.0f%%; damage mean %.2f median %.0f" % (
    len(p), 100 * len(p) / len(b), p.dist.mean(), p.enemyTowers.mean(), p.hpTow.mean(), p.tcov0.mean(), p.contactTurns.mean(), 100 * (p.barracks >= 2).mean(), p.damage.mean(), p.damage.median()))
big = b[b.damage >= 10]
print("  damage >= 10: n=%d (%.0f%%), their share of all damage %.0f%%: dist %.0f eTow %.2f hp/tow %.0f tcov0 %.2f tcovMin(contact) %.2f" % (
    len(big), 100 * len(big) / len(b), 100 * big.damage.sum() / b.damage.sum(), big.dist.mean(), big.enemyTowers.mean(), big.hpTow.mean(), big.tcov0.mean(), big.tcovMin.mean()))
bo = wk[(wk.us == 0) & (wk.t >= 30)]
print("  their releases: zero damage %.0f%%, no contact %.0f%%, damage >= 10 %.0f%% (carrying %.0f%% of their damage)" % (
    100 * (bo.damage == 0).mean(), 100 * (bo.contactTurns == 0).mean(), 100 * (bo.damage >= 10).mean(), 100 * bo[bo.damage >= 10].damage.sum() / bo.damage.sum()))
# by the minimum cover on contact turns
print("  our releases by the target's MIN cover on the window's contact turns:")
for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 99)):
    x = b[(b.tcovMin >= lo) & (b.tcovMin < hi)]
    print("     min cover %d%s (%.0f%%) %s" % (lo, "+" if hi == 99 else "", 100 * len(x) / len(b), row(x, "")))
print("  their releases by OUR queen's MIN cover on contact turns:")
for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 99)):
    x = bo[(bo.tcovMin >= lo) & (bo.tcovMin < hi)]
    print("     min cover %d%s (%.0f%%) %s" % (lo, "+" if hi == 99 else "", 100 * len(x) / len(bo), row(x, "")))

print("\n2h. Knights' lives: knight-turns alive per knight released (a knight lives 25 turns if no tower hits it), both sides")
# our knights alive per turn: oKnights on our rows; the enemy's knights alive: eKnights on our rows
u = t[t.us == 1]
for label, col, us in (("us", "oKnights", 1), ("them", "eKnights", 0)):
    kn = 4 * w[(w.us == us) & (w.type == "K")].barracks.sum()
    alive = u[col].sum()
    print("  %s: knights released %d (%.1f/game), knight-turns alive %d -> %.1f turns per knight; mean knights alive per turn %.2f" % (label, kn, kn / ng, alive, alive / kn, alive / len(u)))
for lo in (0, 50, 100, 150, 200):
    x = u[(u.t >= lo) & (u.t < lo + 50)]
    k1 = 4 * w[(w.us == 1) & (w.type == "K") & (w.t >= lo - 5) & (w.t < lo + 45)].barracks.sum()
    k0 = 4 * w[(w.us == 0) & (w.type == "K") & (w.t >= lo - 5) & (w.t < lo + 45)].barracks.sum()
    print("    t%d-%d: our knight-turns per knight %.1f, theirs %.1f; their towers %.2f (thp/tower -), our towers %.2f" % (
        lo, lo + 49, x.oKnights.sum() / max(1, k1), x.eKnights.sum() / max(1, k0), x.eTow.mean(), x["T"].mean()))

print("\n2i. Contact with each queen (enemy knights within 250), from turn 50: turns per game, HP per contact turn by her cover")
c = t[(t.t >= 50) & (t.k250 > 0)]
for us in (1, 0):
    b2 = c[c.us == us]
    s = []
    for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 99)):
        x = b2[(b2.towersCov >= lo) & (b2.towersCov < hi)]
        s.append("%d%s: %.1f turns/game (%.0f%%) %.2f HP/turn" % (lo, "+" if hi == 99 else "", len(x) / ng, 100 * len(x) / max(1, len(b2)), x.kd.mean()))
    print("  %s queen: contact turns %.1f/game, kd %.1f/game | %s" % ("our" if us else "their", len(b2) / ng, b2.kd.sum() / ng, "; ".join(s)))

print("\n2j. Knight damage taken per game by phase and result (kd = HP lost to knights; td = to towers)")
t2 = t.merge(m[["gid", "res"]], on="gid")
for res in ("won race", "lost race", "won kill", "lost death"):
    b2 = t2[t2.res == res]
    n = b2.gid.nunique()
    s = []
    for us in (1, 0):
        x = b2[b2.us == us]
        ph = [x[(x.t >= lo) & (x.t < lo + 50)].kd.sum() / n for lo in (0, 50, 100, 150, 200)]
        s.append("%s kd %s = %.1f, td %.1f" % ("us  " if us else "them", "/".join("%.1f" % q for q in ph), x.kd.sum() / n, x.td.sum() / n))
    print("  %-10s n=%3d: %s | %s" % (res, n, s[0], s[1]))
allu = t[t.us == 1]
allo = t[t.us == 0]
print("  all games: our queen loses to knights %.1f/game (0-49: %.1f), to towers %.2f; theirs loses to our knights %.1f/game (0-49: %.1f), to our towers %.2f" % (
    allu.kd.sum() / ng, allu[allu.t < 50].kd.sum() / ng, allu.td.sum() / ng, allo.kd.sum() / ng, allo[allo.t < 50].kd.sum() / ng, allo.td.sum() / ng))

print("\n2k. Spend accounting")
gl = t.sort_values("t").groupby(["gid", "us"]).tail(1)
for us in (1, 0):
    earned = t[t.us == us].groupby("gid").income.sum()
    bank = gl[gl.us == us].set_index("gid").gold
    ww = w[w.us == us]
    cost = (ww.type.map({"K": 80, "A": 100, "G": 140}) * ww.barracks).groupby(ww.gid).sum().reindex(earned.index).fillna(0)
    kcost = (80 * ww[ww.type == "K"].barracks).groupby(ww[ww.type == "K"].gid).sum().reindex(earned.index).fillna(0)
    print("  %s: earned %.0f + 100 start; spent on creeps %.0f (knights %.0f); bank end %.0f; unexplained %.0f" % (
        "us  " if us else "them", earned.mean(), cost.mean(), kcost.mean(), bank.mean(), (earned + 100 - cost - bank).mean()))

print("\n2l. Giants (opponents)")
g = w[(w.us == 0) & (w.type == "G")]
gg = set(g.gid)
m["og"] = m.gid.isin(gg).astype(int)
for v in (1, 0):
    x = m[m.og == v]
    print("  oppGiants=%d: n=%d win %.1f%% rating %.2f died %.1f%% lost race %.1f%%" % (v, len(x), 100 * x.won.mean(), x.rating.mean(), 100 * x.died.mean(), 100 * (x.res == "lost race").mean()))
print("  first giant release turn median %.0f; giants per game with giants %.2f" % (g.groupby("gid").t.min().median(), g.barracks.sum() / max(1, len(gg))))
