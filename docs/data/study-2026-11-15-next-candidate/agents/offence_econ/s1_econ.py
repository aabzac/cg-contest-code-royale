"""(1) Economy timelines, both sides, v17 (and v16 for reference): mines, income, bank, earned at t25..249; mines built/lost and causes;
gold unspent at the end; gold held by TRAIN_SYNC."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, fm, se  # noqa: E402

for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    n = len(m)
    print("=" * 20, ver, "games", n, "results", m.res.value_counts().to_dict())
    print("  wins %d, deaths %d, kills %d, races %d (won %d lost %d ties %d)" % (m.won.sum(), m.died.sum(), m.killed.sum(), m.race.sum(),
          ((m.res == "won race")).sum(), (m.res == "lost race").sum(), m.res.str.startswith("tie").sum()))
    t = t.sort_values(["gid", "us", "t"])
    t["earned"] = t.groupby(["gid", "us"]).income.cumsum() - t.income  # earned before this turn
    print("\n1a. Timeline at turn T (games with both rows at T). us / them, mean (SE of paired difference us-them)")
    print("    T  games | income us/them (d SE) | mines us/them | towers us/them | barracks us/them | bank us/them | earned us/them")
    for T in (25, 50, 75, 100, 150, 200, 249):
        x = t[t.t == T]
        a = x[x.us == 1].set_index("gid")
        b = x[x.us == 0].set_index("gid")
        ids = a.index.intersection(b.index)
        a, b = a.loc[ids], b.loc[ids]
        d = a.income - b.income
        print("  %3d  %4d  | %.2f / %.2f (%+.2f SE %.2f) | %.2f / %.2f | %.2f / %.2f | %.2f / %.2f | %5.1f / %5.1f | %4.0f / %4.0f" % (
            T, len(ids), a.income.mean(), b.income.mean(), d.mean(), se(d), a.M.mean(), b.M.mean(), a["T"].mean(), b["T"].mean(), a.B.mean(), b.B.mean(),
            a.gold.mean(), b.gold.mean(), a.earned.mean(), b.earned.mean()))
    print("\n1b. At T=100 and T=150 by result (alive at T)")
    for T in (100, 150):
        x = t[t.t == T].merge(m[["gid", "res"]], on="gid")
        for r in ("won race", "won kill", "lost race", "lost death"):
            a = x[(x.us == 1) & (x.res == r)]
            b = x[(x.us == 0) & (x.res == r)]
            print("  T=%d %-10s n=%3d income %.2f / %.2f  mines %.2f / %.2f  towers %.2f / %.2f  earned %4.0f / %4.0f  bank %3.0f / %3.0f" % (
                T, r, len(a), a.income.mean(), b.income.mean(), a.M.mean(), b.M.mean(), a["T"].mean(), b["T"].mean(), a.earned.mean(), b.earned.mean(), a.gold.mean(), b.gold.mean()))
    # mines built/lost per game by phase
    mb = e[(e.event == "built") & (e.kind == "MINE")]
    ml = e[(e.event == "lost") & (e.kind == "MINE")]
    print("\n1c. Mines built per game by 50-turn phase; where")
    for us in (1, 0):
        x = mb[mb.us == us]
        ph = [len(x[(x.t >= lo) & (x.t < lo + 50)]) / n for lo in (0, 50, 100, 150, 200)]
        y = x[x.t >= 50]
        print("  %s: %.2f/game (phases %s); from t50 %.2f/game homeDist median %.0f fwd %.3f covered %.0f%% maxMine %.2f" % (
            "us  " if us else "them", len(x) / n, " ".join("%.2f" % v for v in ph), len(y) / n, y.homeDist.median(), y.fwd.mean(), 100 * y.covered.mean(), y.maxMine.mean()))
    print("\n1d. Mines lost per game by cause; gold left on the site; by phase")
    for us in (1, 0):
        x = ml[ml.us == us]
        s = []
        for c in ("exhausted", "creep", "queen", "rebuilt"):
            y = x[x.cause == c]
            s.append("%s %.2f (gold left %.0f, sum/game %.0f, rate at loss %.2f)" % (c, len(y) / n, y.gold.mean() if len(y) else 0, y.gold.sum() / n, y.rate.mean() if len(y) else 0))
        print("  %s: %s" % ("us  " if us else "them", "; ".join(s)))
        for c in ("exhausted", "creep"):
            y = x[x.cause == c]
            print("     %s by phase: %s" % (c, " ".join("%.2f" % (len(y[(y.t >= lo) & (y.t < lo + 50)]) / n) for lo in (0, 50, 100, 150, 200))))
    # mines killed by creeps -- covered at loss, when built
    for us in (1, 0):
        lost = ml[(ml.us == us) & (ml.cause == "creep")]
        rr = []
        for _, x in lost.iterrows():
            bb = mb[(mb.gid == x.gid) & (mb.us == us) & (mb.site == x.site) & (mb.t <= x.t)]
            if len(bb):
                y = bb.iloc[-1]
                rr.append((y.t, x.t, y.fwd, y.homeDist, y.covered, x.covered, x.rate, x.gold))
        rr = pd.DataFrame(rr, columns=["tb", "tl", "fwd", "home", "covB", "covL", "rate", "gold"])
        print("  %s creep-killed mines: %d (%.2f/game); built at t median %.0f (t<50 %.0f%%), lost median %.0f, lifetime median %.0f; fwd %.3f; covered at build %.0f%%, at loss %.0f%%; rate %.2f gold left %.0f" % (
            "us  " if us else "them", len(rr), len(rr) / n, rr.tb.median(), 100 * (rr.tb < 50).mean(), rr.tl.median(), (rr.tl - rr.tb).median(), rr.fwd.mean(),
            100 * rr.covB.mean(), 100 * rr.covL.mean(), rr.rate.mean(), rr.gold.mean()))
    # income floor: games where our income <=1 at some turn >=50
    a = t[(t.us == 1) & (t.t >= 50)]
    lowg = a[a.income <= 1].gid.nunique()
    alive50 = a.gid.nunique()
    zt = a[a.income <= 1].groupby("gid").size()
    print("\n1e. Our income <=1 at some turn from 50: %d of %d games (%.0f%%), mean %.0f such turns in them; covFreeGold on those turns mean %.2f" % (
        lowg, alive50, 100 * lowg / alive50, zt.mean(), a[a.income <= 1].covFreeGold.mean()))
    b = t[(t.us == 0) & (t.t >= 50)]
    print("     opponents: %d of %d (%.0f%%)" % (b[b.income <= 1].gid.nunique(), b.gid.nunique(), 100 * b[b.income <= 1].gid.nunique() / b.gid.nunique()))
    # commands
    print("\n1f. Commands per game: mine upgrades (BUILD MINE on touched own mine), mine on free, tower top-ups (full: touched tower >= 700)")
    for us in (1, 0):
        x = t[t.us == us]
        up = x[(x.cmd == "B") & (x.what == "MINE") & (x.touchKind == "M") & (x.site == x.touch)]
        fr = x[(x.cmd == "B") & (x.what == "MINE") & (x.touchKind == "F") & (x.site == x.touch)]
        tu = x[(x.cmd == "B") & (x.what == "TOWER") & (x.touchKind == "T") & (x.site == x.touch)]
        tf = tu[tu.touchHp >= 700]
        print("  %s: upgrades %.2f/game (by phase %s), mine-on-free %.2f, top-ups %.1f (>=700: %.1f; by phase %s), MOVE %.1f, WAIT %.1f" % (
            "us  " if us else "them", len(up) / n, " ".join("%.2f" % (len(up[(up.t >= lo) & (up.t < lo + 50)]) / n) for lo in (0, 50, 100, 150, 200)),
            len(fr) / n, len(tu) / n, len(tf) / n, " ".join("%.1f" % (len(tf[(tf.t >= lo) & (tf.t < lo + 50)]) / n) for lo in (0, 50, 100, 150, 200)),
            (x.cmd == "M").sum() / n, (x.cmd == "W").sum() / n))
    # gold totals
    print("\n1g. Gold: earned over the game, bank at the last turn, by result")
    lastt = t.groupby(["gid", "us"]).tail(1)
    tot = t.groupby(["gid", "us"]).income.sum().rename("earnedAll").reset_index()
    lastt = lastt.merge(tot, on=["gid", "us"]).merge(m[["gid", "res", "length"]], on="gid")
    for r in ("won race", "won kill", "lost race", "lost death"):
        a = lastt[(lastt.us == 1) & (lastt.res == r)]
        b = lastt[(lastt.us == 0) & (lastt.res == r)]
        print("  %-10s n=%3d earned %4.0f / %4.0f ; per turn %.2f / %.2f ; bank at last turn start %3.0f / %3.0f ; length %.0f" % (
            r, len(a), a.earnedAll.mean(), b.earnedAll.mean(), (a.earnedAll / a.length).mean(), (b.earnedAll / b.length).mean(), a.gold.mean(), b.gold.mean(), a.length.mean()))
    a = lastt[lastt.us == 1]
    b = lastt[lastt.us == 0]
    print("  all: earned %s / %s ; bank last %s / %s" % (fm(a.earnedAll, f="%.0f"), fm(b.earnedAll, f="%.0f"), fm(a.gold, f="%.0f"), fm(b.gold, f="%.0f")))
    # bank by phase, share >=80
    print("\n1h. Bank (gold at turn start) by 50-turn phase, both sides; share of turns >=80, >=160")
    for us in (1, 0):
        x = t[t.us == us]
        s = []
        for lo in (0, 50, 100, 150, 200):
            y = x[(x.t >= lo) & (x.t < lo + 50)]
            s.append("%d: %.0f (>=80 %.0f%%, >=160 %.1f%%)" % (lo, y.gold.mean(), 100 * (y.gold >= 80).mean(), 100 * (y.gold >= 160).mean()))
        print("  %s: %s" % ("us  " if us else "them", "; ".join(s)))
    # TRAIN_SYNC: our turns with B(knight barracks)>=2: bank
    # count own knight barracks from events
    bk = e[(e.event == "built") & (e.kind == "BARRACKS-K") & (e.us == 1)].sort_values(["gid", "t"])
    sec = bk.groupby("gid").nth(1).set_index("gid").t if len(bk) else pd.Series(dtype=float)
    tt = t[t.us == 1].merge(sec.rename("sec").reset_index(), on="gid", how="left")
    two = tt[tt.sec.notna() & (tt.t > tt.sec) & (tt.B >= 2)]
    one = tt[(tt.B == 1) & (tt.t >= 50)]
    print("\n1i. TRAIN_SYNC. games with a second knight barracks: %d (%.0f%%), built at turn median %.0f (q25 %.0f q75 %.0f)" % (len(sec), 100 * len(sec) / n, sec.median(), sec.quantile(.25), sec.quantile(.75)))
    print("  two-barracks turns: %d (%.1f/game over all); bank mean %.0f; share in [80,160): %.0f%%; >=160: %.1f%%; with one barracks (t>=50): mean %.0f, >=80 %.0f%%" % (
        len(two), len(two) / n, two.gold.mean(), 100 * ((two.gold >= 80) & (two.gold < 160)).mean(), 100 * (two.gold >= 160).mean(), one.gold.mean(), 100 * (one.gold >= 80).mean()))
    held = two[(two.gold >= 80) & (two.gold < 160)]
    print("  held turns (two barracks, bank 80..159) per game with a second barracks: %.1f; mean gold held on them %.0f; mean income on those turns %.2f" % (
        len(held) / max(1, len(sec)), held.gold.mean(), held.income.mean()))
    # held turns late
    for lo, hi in ((150, 200), (200, 230), (230, 250)):
        y = held[(held.t >= lo) & (held.t < hi)]
        z = two[(two.t >= lo) & (two.t < hi)]
        print("    t%d-%d: two-barracks turns %d, held %d (%.0f%%)" % (lo, hi - 1, len(z), len(y), 100 * len(y) / max(1, len(z))))
    print()
