"""(1) Economy timelines of both sides in v17's (and v16's) Gold games; mines lost and to what; gold unspent; TRAIN_SYNC hold."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
from load import load, boot_mean, se

TS = [25, 50, 75, 100, 150, 200, 249]


def fmt(x, lo, hi):
    return "%.2f (%.2f..%.2f)" % (x, lo, hi)


for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    m = m[m.removed == 0]
    ids = set(m.gid)
    t = t[t.gid.isin(ids)]
    e = e[e.gid.isin(ids)]
    w = w[w.gid.isin(ids)]
    n = len(m)
    print("=" * 110)
    print(ver, "games (referee removals dropped):", n)
    # cumulative income earned
    t = t.sort_values(["gid", "us", "t"])
    t["earned"] = t.groupby(["gid", "us"]).income.cumsum()
    print("1a. Timelines at the start of turn t (games still running): mines M, income, gold banked, towers T, barracks B, cumulative gold mined")
    for T in TS:
        a = t[t.t == T]
        u = a[a.us == 1].set_index("gid")
        o = a[a.us == 0].set_index("gid")
        d = (u.income - o.income)
        print("  t%3d n=%3d | us: M %.2f inc %.2f gold %5.1f T %.2f B %.2f mined %6.1f | them: M %.2f inc %.2f gold %5.1f T %.2f B %.2f mined %6.1f | income us-them %+.2f +-%.2f, mined us-them %+.0f"
              % (T, len(u), u.M.mean(), u.income.mean(), u.gold.mean(), u["T"].mean(), u.B.mean(), u.earned.mean(),
                 o.M.mean(), o.income.mean(), o.gold.mean(), o["T"].mean(), o.B.mean(), o.earned.mean(), d.mean(), 1.96 * se(d), (u.earned - o.earned).mean()))
    # by result
    m["res"] = np.where(m.died == 1, "death", np.where(m.killed == 1, "kill", np.where(m.won == 1, "wonrace", "lostrace")))
    print("1b. Income at t50/t100/t150/t200 by result (us | them)")
    for r in ("wonrace", "lostrace", "kill", "death"):
        g = set(m[m.res == r].gid)
        s = "  %-8s n=%3d |" % (r, len(g))
        for T in (50, 100, 150, 200):
            a = t[(t.t == T) & t.gid.isin(g)]
            s += " t%d: %.2f | %.2f (n=%d);" % (T, a[a.us == 1].income.mean(), a[a.us == 0].income.mean(), len(a) // 2)
        print(s)
    # total gold mined per game, spent
    tot = t.groupby(["gid", "us"]).income.sum().unstack()
    endgold = t.groupby(["gid", "us"]).tail(1).set_index(["gid", "us"]).gold.unstack()
    print("1c. Gold mined per game: us %.0f, them %.0f (diff %+.0f +- %.0f); bank at the last turn's start: us %.1f, them %.1f"
          % (tot[1].mean(), tot[0].mean(), (tot[1] - tot[0]).mean(), 1.96 * se(tot[1] - tot[0]), endgold[1].mean(), endgold[0].mean()))
    # mines built / lost
    mm = e[e.kind == "MINE"]
    print("1d. Mines built and lost per game by phase and cause")
    for us in (1, 0):
        b = mm[(mm.us == us)]
        s = "  %s:" % ("us  " if us else "them")
        for lo, hi in ((0, 50), (50, 100), (100, 150), (150, 200), (200, 250)):
            x = b[(b.t >= lo) & (b.t < hi)]
            built = (x.event == "built").sum() / n
            newb = ((x.event == "built") & (x.cause != "over-own")).sum() / n
            lost = x[x.event == "lost"]
            s += " t%d-%d: built %.2f (new sites %.2f), exhausted %.2f, creep %.2f, queen %.2f, rebuilt %.2f;" % (
                lo, hi, built, newb, (lost.cause == "exhausted").sum() / n, (lost.cause == "creep").sum() / n, (lost.cause == "queen").sum() / n, (lost.cause == "rebuilt").sum() / n)
        print(s)
        lost = b[b.event == "lost"]
        print("     total lost/game: exhausted %.2f creep %.2f queen %.2f rebuilt %.2f; creep-lost mines: covered at loss %.0f%%, rate %.2f, gold left %.0f, homeDist %.0f, fwd %.3f"
              % ((lost.cause == "exhausted").sum() / n, (lost.cause == "creep").sum() / n, (lost.cause == "queen").sum() / n, (lost.cause == "rebuilt").sum() / n,
                 100 * lost[lost.cause == "creep"].covered.mean(), lost[lost.cause == "creep"].rate.mean(), lost[lost.cause == "creep"].gold.mean(),
                 lost[lost.cause == "creep"].homeDist.mean(), lost[lost.cause == "creep"].fwd.mean()))
    # the note: 'built' events for MINE include upgrades? check: built with cause over-own
    print("     (built events by cause, us):", mm[(mm.us == 1) & (mm.event == "built")].cause.value_counts().to_dict())
    # income collapse
    u = t[t.us == 1]
    low = u[(u.t >= 50) & (u.income <= 1)].groupby("gid").size()
    print("1e. Our income <= 1 at some turn from 50 on: %.0f%% of games; mean turns at <=1 from t50: %.1f; free gold sites under our cover then (covFreeGold) mean %.2f"
          % (100 * len(low) / n, low.sum() / n, u[(u.t >= 50) & (u.income <= 1)].covFreeGold.mean()))
    o = t[t.us == 0]
    lowo = o[(o.t >= 50) & (o.income <= 1)].groupby("gid").size()
    print("     opponents: %.0f%% of games; mean turns %.1f" % (100 * len(lowo) / n, lowo.sum() / n))
    # gold unspent and TRAIN_SYNC hold
    kw = w[(w.us == 1) & (w.type == "K")]
    # training windows: release at t -> barracks busy on turns t+1..t+5 (build time 5)
    busy = set()
    for g, tt in zip(kw.gid, kw.t):
        for k in range(1, 6):
            busy.add((g, tt + k))
    u = u.copy()
    u["busy"] = [(g, tt) in busy for g, tt in zip(u.gid, u.t)]
    two = u[u.B >= 2]
    hold = two[(two.gold >= 80) & (two.gold < 160) & (~two.busy)]
    print("1f. TRAIN_SYNC: games with two barracks %d (%.0f%%); second barracks first seen at turn median %.0f"
          % (two.gid.nunique(), 100 * two.gid.nunique() / n, two.groupby("gid").t.min().median()))
    print("     turns with two barracks: %.1f/game; of them bank 80-159 and no training (held by sync): %.1f/game (%.0f%%); bank mean on two-barracks turns %.0f; on one-barracks turns from t50 %.0f"
          % (len(two) / n, len(hold) / n, 100 * len(hold) / max(1, len(two)), two.gold.mean(), u[(u.B == 1) & (u.t >= 50)].gold.mean()))
    endrow = u.groupby("gid").tail(1).set_index("gid")
    mi = m.set_index("gid")
    endrow = endrow.join(mi[["res", "length", "hpEnd", "oppHpEnd"]])
    print("     bank at the last turn by result:", {r: round(endrow[endrow.res == r].gold.mean(), 1) for r in ("wonrace", "lostrace", "kill", "death")})
    for r in ("wonrace", "lostrace"):
        x = endrow[endrow.res == r]
        print("     %s n=%d: bank at t249 >=80: %d (%.0f%%); with B>=2 and 80<=bank<160: %d; with B==1 and bank>=80: %d; bank>=160: %d"
              % (r, len(x), (x.gold >= 80).sum(), 100 * (x.gold >= 80).mean(), ((x.B >= 2) & (x.gold >= 80) & (x.gold < 160)).sum(), ((x.B == 1) & (x.gold >= 80)).sum(), (x.gold >= 160).sum()))
    # opponents end bank
    oend = o.groupby("gid").tail(1).set_index("gid").join(mi[["res"]])
    print("     opponents' bank at the last turn by result:", {r: round(oend[oend.res == r].gold.mean(), 1) for r in ("wonrace", "lostrace", "kill", "death")})
