"""The income collapse: what our queen does on the turns from 50 on when our income is <= 2 (v17's 269 games), by the knights near
her, and how long the mines we do build live."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from close import prep  # noqa: E402

m, t, e, w = prep("v17")
n = len(m)
u = t[(t.us == 1) & (t.t >= 50)].copy()
u["state"] = np.where(u.k250 > 0, "threat(<250)", np.where(u.k500 > 0, "gate(<500)", np.where(u.k800 > 0, "near(<800)", "clear")))
u["act"] = np.where((u.cmd == "B") & (u.targetKind == "T") & (u.touch == u.site) & (u.touchHp >= 700), "pump tower >=700",
            np.where((u.cmd == "B") & (u.targetKind == "T") & (u.touch == u.site), "pump tower <700",
            np.where((u.cmd == "B") & (u.targetKind == "T"), "walk to own tower",
            np.where((u.cmd == "B") & (u.targetKind == "M"), "mine (build/upgrade/walk)",
            np.where((u.cmd == "B") & (u.targetKind == "F") & (u.what == "MINE"), "new mine (walk/build)",
            np.where((u.cmd == "B") & (u.targetKind == "F") & (u.what == "TOWER"), "new tower (walk/build)",
            np.where((u.cmd == "B") & (u.targetKind == "F"), "new barracks (walk/build)",
            np.where(u.cmd == "M", "MOVE", "other"))))))))
print("C1. Our queen's turns from 50 on (per game, %d games): by the knights near her" % n)
print((u.groupby("state").size() / n).round(1).to_dict(), "| all", round(len(u) / n, 1))
print("    her action by state (share of the state's turns):")
print((pd.crosstab(u.state, u.act, normalize="index") * 100).round(0).to_string())
for thr in (1, 2):
    c = u[u.income <= thr]
    print("\nC2. Turns from 50 with our income <= %d: %.1f a game (%.0f%% of the turns from 50); games with any %.0f%%" % (thr, len(c) / n, 100 * len(c) / len(u), 100 * c.gid.nunique() / n))
    print("    by state (turns a game):", (c.groupby("state").size() / n).round(1).to_dict())
    print("    with a free gold site under our cover: %.1f a game; of those with no knight within 500: %.1f a game; no knight within 800: %.1f" % (
        (c.covFreeGold > 0).sum() / n, ((c.covFreeGold > 0) & (c.k500 == 0)).sum() / n, ((c.covFreeGold > 0) & (c.k800 == 0)).sum() / n))
    f = c[(c.covFreeGold > 0) & (c.k500 == 0)]
    print("    what she does on those (income <= %d, covered free gold site, no knight within 500): turns a game by action:" % thr)
    print("     ", (f.groupby("act").size() / n).round(2).sort_values(ascending=False).to_dict())
    print("      nearest covered free site at %.0f on average; own towers %.2f, towers below 700 HP %.2f; her HP lead over the enemy unknown here" % (f.nearCovFree.mean(), f["T"].mean(), f.towersLow.mean()))
# mines' lives
mm = e[(e.us == 1) & (e.kind == "MINE")].sort_values(["gid", "site", "t"])
lives = []
for (g, s), x in mm.groupby(["gid", "site"]):
    b = None
    for r in x.itertuples():
        if r.event == "built":
            b = r
        elif b is not None:
            lives.append({"gid": g, "built": b.t, "lost": r.t, "life": r.t - b.t, "cause": r.cause, "goldAtBuild": b.gold, "goldLeft": r.gold, "homeDist": b.homeDist, "fwd": b.fwd, "covered": b.covered, "maxMine": b.maxMine})
            b = None
    if b is not None:
        lives.append({"gid": g, "built": b.t, "lost": 250, "life": 250 - b.t, "cause": "alive", "goldAtBuild": b.gold, "goldLeft": np.nan, "homeDist": b.homeDist, "fwd": b.fwd, "covered": b.covered, "maxMine": b.maxMine})
L = pd.DataFrame(lives)
print("\nC3. Our mines by when they were built: how they ended (share), turns lived, gold at the build and left at the loss")
for lo, hi in ((0, 50), (50, 100), (100, 150), (150, 250)):
    x = L[(L.built >= lo) & (L.built < hi)]
    print("  built t%d-%d: %.2f a game | exhausted %.0f%% creep %.0f%% alive at the end %.0f%% | life: exhausted %.0f turns, creep %.0f | gold at build %.0f; left when a creep took it %.0f | fwd %.3f homeDist %.0f covered at build %.0f%% maxMine %.2f" % (
        lo, hi, len(x) / n, 100 * (x.cause == "exhausted").mean(), 100 * (x.cause == "creep").mean(), 100 * (x.cause == "alive").mean(),
        x[x.cause == "exhausted"].life.mean(), x[x.cause == "creep"].life.mean(), x.goldAtBuild.mean(), x[x.cause == "creep"].goldLeft.mean(),
        x.fwd.mean(), x.homeDist.mean(), 100 * x.covered.mean(), x.maxMine.mean()))
x = L[(L.built >= 50)]
cr = x[x.cause == "creep"]
print("  mines built from turn 50: %.2f a game; taken by creeps %.0f%% after %.0f turns on average (median %.0f), leaving %.0f gold of %.0f; by distance from home: " % (
    len(x) / n, 100 * len(cr) / len(x), cr.life.mean(), cr.life.median(), cr.goldLeft.mean(), cr.goldAtBuild.mean()))
for lo, hi in ((0, 600), (600, 800), (800, 1000), (1000, 3000)):
    y = x[(x.homeDist >= lo) & (x.homeDist < hi)]
    print("     homeDist %d-%d: n=%d, taken by creeps %.0f%%, fwd %.3f" % (lo, hi, len(y), 100 * (y.cause == "creep").mean() if len(y) else 0, y.fwd.mean() if len(y) else 0))
# opponents' same
mo = e[(e.us == 0) & (e.kind == "MINE")].sort_values(["gid", "site", "t"])
tot_b = (mo.event == "built").sum()
print("  opponents: mines built %.2f a game; lost to our creeps %.2f a game (%.0f%% of built)" % (tot_b / n, ((mo.event == "lost") & (mo.cause == "creep")).sum() / n, 100 * ((mo.event == "lost") & (mo.cause == "creep")).sum() / tot_b))
