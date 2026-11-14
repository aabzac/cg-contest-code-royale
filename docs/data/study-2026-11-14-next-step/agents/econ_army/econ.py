"""Section 1: the economy timeline both sides, mines placement, mines lost. v15+v16 Gold placement games."""
import sys

import numpy as np
import pandas as pd

import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load_all  # noqa: E402

m, t, e, w = load_all()
print("games", len(m), "by ver", m.groupby("ver").size().to_dict(), "won", m.won.sum(), "races", m.race.sum(), "died", m.died.sum(), "killed", m.killed.sum())
print("results: won race %d, won kill %d, lost race %d, lost death %d, ties %d" % (
    ((m.won == 1) & (m.race == 1)).sum(), ((m.won == 1) & (m.killed == 1)).sum(), ((m.won == 0) & (m.race == 1)).sum(), ((m.won == 0) & (m.died == 1)).sum(), m.tie.sum()))

t = t.merge(m[["gid", "won", "race", "rating", "died", "killed"]], on="gid")
t["upg"] = ((t.cmd == "B") & (t.what == "MINE") & (t.touch == t.site) & (t.touchKind == "M")).astype(int)
t["minecmd_free"] = ((t.cmd == "B") & (t.what == "MINE") & (t.touch == t.site) & (t.touchKind == "F")).astype(int)
t["topup"] = ((t.cmd == "B") & (t.what == "TOWER") & (t.touch == t.site) & (t.touchKind == "T")).astype(int)
t["fulltop"] = (t.topup == 1) & (t.touchHp >= 700)
# cumulative gold earned (income paid each turn)
t = t.sort_values(["gid", "us", "t"])
t["earned"] = t.groupby(["gid", "us"]).income.cumsum() - t.income

print("\n1a. Timeline, games alive at turn T (both seats' rows exist). us = our bot, them = opponent. Means.")
print("    T  games | income us/them | mines us/them | avg rate/mine us/them | towers us/them | barracks us/them | bank gold us/them | earned us/them")
for T in (25, 50, 75, 100, 150, 200, 249):
    a = t[t.t == T]
    u, o = a[a.us == 1].set_index("gid"), a[a.us == 0].set_index("gid")
    g = u.index.intersection(o.index)
    u, o = u.loc[g], o.loc[g]
    ru = (u.income / u.M.replace(0, np.nan)).mean()
    ro = (o.income / o.M.replace(0, np.nan)).mean()
    print("  %3d  %4d  | %4.2f / %4.2f   | %4.2f / %4.2f  | %4.2f / %4.2f          | %4.2f / %4.2f   | %4.2f / %4.2f     | %5.1f / %5.1f     | %5.0f / %5.0f" % (
        T, len(g), u.income.mean(), o.income.mean(), u.M.mean(), o.M.mean(), ru, ro, u["T"].mean(), o["T"].mean(), u.B.mean(), o.B.mean(),
        u.gold.mean(), o.gold.mean(), u.earned.mean(), o.earned.mean()))

print("\n1b. Same at T=100 by result (games alive at 100)")
a = t[t.t == 100]
for lab, cond in (("won race", (a.won == 1) & (a.race == 1)), ("won kill", (a.won == 1) & (a.killed == 1)), ("lost race", (a.won == 0) & (a.race == 1)),
                  ("lost death", (a.won == 0) & (a.died == 1))):
    b = a[cond]
    u, o = b[b.us == 1], b[b.us == 0]
    print("  %-10s n=%3d income %4.2f / %4.2f  mines %4.2f / %4.2f  towers %4.2f / %4.2f  earned %4.0f / %4.0f  bank %4.0f / %4.0f" % (
        lab, len(u), u.income.mean(), o.income.mean(), u.M.mean(), o.M.mean(), u["T"].mean(), o["T"].mean(), u.earned.mean(), o.earned.mean(), u.gold.mean(), o.gold.mean()))

print("\n1c. Per game commands: mine upgrades (BUILD MINE on touched own mine), mine on free site, tower top-ups (full = touched tower >=700 HP), both sides; per game and per 100 turns")
for us in (1, 0):
    b = t[t.us == us]
    n = b.gid.nunique()
    turns = len(b)
    ph = [b[(b.t >= lo) & (b.t < lo + 50)].upg.sum() / n for lo in (0, 50, 100, 150, 200)]
    print("  %s: upgrades %.2f/game (%.2f per 100 turns; by 50-turn phase %s), mine-on-free cmds %.2f, top-ups %.1f (full %.1f), WAIT %.1f, MOVE %.1f" % (
        "us  " if us else "them", b.upg.sum() / n, 100 * b.upg.sum() / turns, " ".join("%.2f" % x for x in ph), b.minecmd_free.sum() / n, b.topup.sum() / n,
        b.fulltop.sum() / n, (b.cmd == "W").sum() / n, (b.cmd == "M").sum() / n))

print("\n1d. Mines built (events) per game, by phase, both sides; where they stand")
mb = e[(e.event == "built") & (e.kind == "MINE")]
ng = m.gid.nunique()
for us in (1, 0):
    b = mb[mb.us == us]
    ph = [len(b[(b.t >= lo) & (b.t < lo + 50)]) / ng for lo in (0, 50, 100, 150, 200)]
    print("  %s: %.2f mines/game (phases %s); homeDist median %.0f (q25 %.0f q75 %.0f), fwd mean %.3f, fwd>0.40 share %.1f%%, covered at build %.1f%%, maxMine mean %.2f, site gold %.0f" % (
        "us  " if us else "them", len(b) / ng, " ".join("%.2f" % x for x in ph), b.homeDist.median(), b.homeDist.quantile(.25), b.homeDist.quantile(.75), b.fwd.mean(),
        100 * (b.fwd > 0.40).mean(), 100 * b.covered.mean(), b.maxMine.mean(), b.gold.mean()))
print("  maxMine distribution of built mines (share): us %s | them %s" % (
    (mb[mb.us == 1].maxMine.value_counts(normalize=True).sort_index().round(3).to_dict()), (mb[mb.us == 0].maxMine.value_counts(normalize=True).sort_index().round(3).to_dict())))
for us in (1, 0):
    b = mb[(mb.us == us) & (mb.t >= 50)]
    print("  %s from turn 50: %.2f/game homeDist median %.0f fwd mean %.3f covered %.1f%% maxMine %.2f" % ("us  " if us else "them", len(b) / ng, b.homeDist.median(), b.fwd.mean(), 100 * b.covered.mean(), b.maxMine.mean()))

print("\n1e. Mines lost per game by cause (exhausted / creep = enemy creep touched / queen = enemy queen / rebuilt = own replacement), gold left on site at loss")
ml = e[(e.event == "lost") & (e.kind == "MINE")]
for us in (1, 0):
    b = ml[ml.us == us]
    s = []
    for c in ("exhausted", "creep", "queen", "rebuilt"):
        bc = b[b.cause == c]
        s.append("%s %.2f (gold left mean %.0f, sum/game %.0f)" % (c, len(bc) / ng, bc.gold.mean() if len(bc) else 0, bc.gold.sum() / ng))
    print("  %s: %s" % ("us  " if us else "them", "; ".join(s)))
# mine lifetimes: pair built->lost per (gid, us, site)
life = []
for (gid, us, site), g in pd.concat([mb, ml]).sort_values("t").groupby(["gid", "us", "site"]):
    start = None
    for _, r in g.iterrows():
        if r.event == "built":
            start = r.t
        elif start is not None:
            life.append((us, r.cause, r.t - start, r.rate))
            start = None
life = pd.DataFrame(life, columns=["us", "cause", "life", "rate"])
for us in (1, 0):
    b = life[life.us == us]
    print("  %s lifetimes (built->lost): exhausted median %.0f turns, rate at loss %.2f; creep median %.0f turns, rate at loss %.2f" % (
        "us  " if us else "them", b[b.cause == "exhausted"].life.median(), b[b.cause == "exhausted"].rate.mean(), b[b.cause == "creep"].life.median(), b[b.cause == "creep"].rate.mean()))

print("\n1f. Gold earned in the game (sum of income over turns), by result and opponent band")
ge = t.groupby(["gid", "us"]).income.sum().unstack()
m2 = m.set_index("gid").join(ge.rename(columns={1: "goldUs", 0: "goldThem"}))
m2["band"] = pd.cut(m2.rating, [-99, 17, 20, 22, 99], labels=["<17", "17-20", "20-22", "22+"])
print(m2.groupby("band", observed=True).agg(n=("won", "size"), win=("won", "mean"), goldUs=("goldUs", "mean"), goldThem=("goldThem", "mean"), length=("length", "mean")).round(2).to_string())
m2["res"] = np.where(m2.won == 1, np.where(m2.race == 1, "won race", np.where(m2.killed == 1, "won kill", "won other")), np.where(m2.race == 1, "lost race", np.where(m2.died == 1, "lost death", "lost other")))
print(m2.groupby("res").agg(n=("won", "size"), goldUs=("goldUs", "mean"), goldThem=("goldThem", "mean"), length=("length", "mean"), rating=("rating", "mean")).round(1).to_string())

print("\n1g. Gold rate per turn alive (earned/length) by result")
m2["rateUs"] = m2.goldUs / m2.length
m2["rateThem"] = m2.goldThem / m2.length
print(m2.groupby("res")[["rateUs", "rateThem"]].mean().round(2).to_string())
m2.to_pickle(os.path.dirname(os.path.abspath(__file__)) + "/games.pkl")
