"""(4) What the opponents rated 22+ and the Gold boss do with their economy and waves that we do not (v17's 269 games)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, se  # noqa: E402

m, t, e, w = load("v17")
m = m[m.removed == 0].copy()
ids = set(m.gid)
t = t[t.gid.isin(ids)]
e = e[e.gid.isin(ids)]
w = w[w.gid.isin(ids)]
m["grp"] = np.where(m.rating >= 22, "22+", np.where(m.rating >= 20, "20-22", "<20"))
m["res"] = np.where(m.died == 1, "death", np.where(m.killed == 1, "kill", np.where(m.won == 1, "wonrace", "lostrace")))
BOSS = 921624976
print("opponent groups:", m.grp.value_counts().to_dict())
for g in ("<20", "20-22", "22+"):
    x = m[m.grp == g]
    print("  %-5s n=%3d: wins %.1f%% (%d), deaths %d, kills %d, lost races %d, won races %d; rating mean %.2f; distinct opponents %d" % (
        g, len(x), 100 * x.won.mean(), x.won.sum(), x.died.sum(), x.killed.sum(), (x.res == "lostrace").sum(), (x.res == "wonrace").sum(), x.rating.mean(), x.opp.nunique()))

t = t.merge(m[["gid", "grp"]], on="gid")
e = e.merge(m[["gid", "grp"]], on="gid")
w = w.merge(m[["gid", "grp"]], on="gid")


def side(tt, ee, ww, us, n, label):
    a = tt[tt.us == us]
    s = "  %-18s" % label
    for T in (25, 50, 75, 100, 150, 200):
        x = a[a.t == T]
        s += " t%d: M %.2f inc %.2f gold %3.0f T %.2f B %.2f |" % (T, x.M.mean(), x.income.mean(), x.gold.mean(), x["T"].mean(), x.B.mean())
    print(s)
    k = ww[(ww.us == us) & (ww.type == "K")]
    g = ww[(ww.us == us) & (ww.type == "G")]
    mines = ee[(ee.us == us) & (ee.kind == "MINE") & (ee.event == "built")]
    lost = ee[(ee.us == us) & (ee.kind == "MINE") & (ee.event == "lost")]
    bk = ee[(ee.us == us) & (ee.kind.str.startswith("BARRACKS")) & (ee.event == "built")]
    first = bk.sort_values("t").groupby("gid").head(1)
    second = bk[bk.kind == "BARRACKS-K"].sort_values("t").groupby("gid").nth(1)
    tw = ee[(ee.us == us) & (ee.kind == "TOWER") & (ee.event == "built")]
    print("  %-18s   mined/game %.0f; K barracks-trainings/game %.2f (knights %.1f): by phase %s; giants/game %.2f (games %d); K release dist %.0f, fwd %.3f; dmg/K release from t30 %.2f, from t100 %.2f"
          % ("", a.income.sum() / n, k.barracks.sum() / n, 4 * k.barracks.sum() / n,
             "/".join("%.2f" % (k[(k.t >= lo) & (k.t < lo + 50)].barracks.sum() / n) for lo in (0, 50, 100, 150, 200)), g.barracks.sum() / n, g.gid.nunique(),
             k.dist.mean(), k.fwd.mean(), k[k.t >= 30].damage.mean(), k[k.t >= 100].damage.mean()))
    print("  %-18s   mines built/game %.2f (from t50 %.2f; from t100 %.2f); mines lost: exhausted %.2f creep %.2f; new-mine homeDist from t50 %.0f fwd %.3f covered %.0f%%; first barracks t %.0f fwd %.3f; second K barracks in %.0f%% of games at t %.0f fwd %.3f; towers built/game %.2f"
          % ("", len(mines) / n, (mines.t >= 50).sum() / n, (mines.t >= 100).sum() / n, (lost.cause == "exhausted").sum() / n, (lost.cause == "creep").sum() / n,
             mines[mines.t >= 50].homeDist.mean(), mines[mines.t >= 50].fwd.mean(), 100 * mines[mines.t >= 50].covered.mean(),
             first.t.median(), first.fwd.mean(), 100 * len(second) / n, second.t.median() if len(second) else np.nan, second.fwd.mean() if len(second) else np.nan, len(tw) / n))
    # queen activity: share of turns by command target
    b = a[a.t >= 50]
    print("  %-18s   from t50: BUILD on own tower %.0f%% of turns, BUILD on own mine %.0f%%, BUILD on free site %.0f%%, MOVE %.0f%%, WAIT %.0f%%; HP lost to knights/game %.1f (0-49 %.1f, 50-99 %.1f, 100-199 %.1f, 200+ %.1f)"
          % ("", 100 * ((b.cmd == "B") & (b.targetKind == "T")).mean(), 100 * ((b.cmd == "B") & (b.targetKind == "M")).mean(), 100 * ((b.cmd == "B") & (b.targetKind == "F")).mean(),
             100 * (b.cmd == "M").mean(), 100 * (b.cmd == "W").mean(), a.kd.sum() / n, a[a.t < 50].kd.sum() / n, a[(a.t >= 50) & (a.t < 100)].kd.sum() / n,
             a[(a.t >= 100) & (a.t < 200)].kd.sum() / n, a[a.t >= 200].kd.sum() / n))


print("\n4a. Economy and waves by the opponent's rating: the opponents' side, then ours in the same games")
for g in ("<20", "20-22", "22+"):
    n = (m.grp == g).sum()
    side(t[t.grp == g], e[e.grp == g], w[w.grp == g], 0, n, "opp %s (n=%d)" % (g, n))
for g in ("<20", "20-22", "22+"):
    n = (m.grp == g).sum()
    side(t[t.grp == g], e[e.grp == g], w[w.grp == g], 1, n, "us vs %s (n=%d)" % (g, n))

print("\n4b. Against 22+: by result")
x = m[m.grp == "22+"]
for res in ("wonrace", "lostrace", "kill", "death"):
    gi = set(x[x.res == res].gid)
    n = len(gi)
    if n == 0:
        continue
    a = t[t.gid.isin(gi)]
    ww = w[w.gid.isin(gi) & (w.type == "K")]
    print("  %-8s n=%2d | income t100 us %.2f them %.2f; t150 us %.2f them %.2f | K trainings us %.1f them %.1f | dmg/release from t50 us %.2f them %.2f | our kd 0-49 %.1f 50+ %.1f; theirs 0-49 %.1f 50+ %.1f | their giants in %d games" % (
        res, n, a[(a.us == 1) & (a.t == 100)].income.mean(), a[(a.us == 0) & (a.t == 100)].income.mean(), a[(a.us == 1) & (a.t == 150)].income.mean(), a[(a.us == 0) & (a.t == 150)].income.mean(),
        ww[ww.us == 1].barracks.sum() / n, ww[ww.us == 0].barracks.sum() / n, ww[(ww.us == 1) & (ww.t >= 50)].damage.mean(), ww[(ww.us == 0) & (ww.t >= 50)].damage.mean(),
        a[(a.us == 1) & (a.t < 50)].kd.sum() / n, a[(a.us == 1) & (a.t >= 50)].kd.sum() / n, a[(a.us == 0) & (a.t < 50)].kd.sum() / n, a[(a.us == 0) & (a.t >= 50)].kd.sum() / n,
        w[w.gid.isin(gi) & (w.us == 0) & (w.type == "G")].gid.nunique()))

print("\n4c. The 22+ opponents one by one (games, our wins, their income t100, K trainings, giants, release dist)")
for opp, x in m[m.grp == "22+"].groupby("opp", dropna=False):
    gi = set(x.gid)
    n = len(gi)
    a = t[t.gid.isin(gi) & (t.us == 0)]
    ww = w[w.gid.isin(gi) & (w.us == 0)]
    k = ww[ww.type == "K"]
    print("  %-18s n=%2d wins %d rating %.2f | income t50 %.2f t100 %.2f t150 %.2f | mines from t50 %.2f | K trainings %.1f (t100+ %.1f) dist %.0f | giants %.2f/game | towers t100 %.2f | our kd %.1f, theirs %.1f" % (
        str(opp)[:18], n, x.won.sum(), x.rating.mean(), a[a.t == 50].income.mean(), a[a.t == 100].income.mean(), a[a.t == 150].income.mean(),
        ((e.gid.isin(gi)) & (e.us == 0) & (e.kind == "MINE") & (e.event == "built") & (e.t >= 50)).sum() / n,
        k.barracks.sum() / n, k[k.t >= 100].barracks.sum() / n, k.dist.mean(), ww[ww.type == "G"].barracks.sum() / n, a[a.t == 100]["T"].mean(),
        t[t.gid.isin(gi) & (t.us == 1)].kd.sum() / n, a.kd.sum() / n))

print("\n4d. The Gold boss game %d (we are seat %d; result %s:%s)" % (BOSS, int(m[m.gid == BOSS].oseat.iloc[0]), m[m.gid == BOSS].hpEnd.iloc[0], m[m.gid == BOSS].oppHpEnd.iloc[0]))
a = t[t.gid == BOSS]
for T in (0, 25, 50, 75, 100, 125, 150, 175, 200, 225, 249):
    u = a[(a.us == 1) & (a.t == T)].iloc[0]
    o = a[(a.us == 0) & (a.t == T)].iloc[0]
    print("  t%3d | us: hp %3d gold %3d inc %d M %d T %d B %d thp %4d | boss: hp %3d gold %3d inc %2d M %d T %d B %d thp %4d" % (
        T, u.hp, u.gold, u.income, u.M, u["T"], u.B, u.thpSum, o.hp, o.gold, o.income, o.M, o["T"], o.B, o.thpSum))
for us in (1, 0):
    x = w[(w.gid == BOSS) & (w.us == us)]
    print("  %s releases: %s" % ("our " if us else "boss", "; ".join("%d:%s x%d @%d (tow %d/%dhp) dmg %d c%d" % (r.t, r.type, r.barracks, r.dist, r.enemyTowers, r.enemyTowerHp, r.damage, r.contactTurns) for r in x.itertuples())))
    y = e[(e.gid == BOSS) & (e.us == us)]
    print("  %s structures: %s" % ("our " if us else "boss", "; ".join("%d:%s %s%s fwd %.2f" % (r.t, "+" if r.event == "built" else "-", r.kind, "" if r.event == "built" else "(" + r.cause + ")", r.fwd) for r in y.itertuples())))
    z = a[a.us == us]
    print("  %s: mined %d; HP lost to knights by phase %s; to towers %d; contact turns %d; BUILD-on-tower turns from t50 %d, on mines %d, MOVE %d" % (
        "our " if us else "boss", z.income.sum(), "/".join(str(int(z[(z.t >= lo) & (z.t < lo + 50)].kd.sum())) for lo in (0, 50, 100, 150, 200)), z.td.sum(), (z.k250 > 0).sum(),
        ((z.t >= 50) & (z.cmd == "B") & (z.targetKind == "T")).sum(), ((z.t >= 50) & (z.cmd == "B") & (z.targetKind == "M")).sum(), ((z.t >= 50) & (z.cmd == "M")).sum()))
