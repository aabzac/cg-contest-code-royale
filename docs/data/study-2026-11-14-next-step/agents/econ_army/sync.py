"""TRAIN_SYNC with a back and a forward barracks: time-matched comparison of our 1-barracks and 2-barracks releases;
and the creep-lost mines (where/when built)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load_all  # noqa: E402

m, t, e, w = load_all()
wk = w[(w.type == "K")]
print("Our K releases by phase and barracks count (damage per release; per 4 knights; dist; contact turns)")
for lo, hi in ((50, 100), (100, 150), (150, 200), (200, 250)):
    for nb in (1, 2):
        x = wk[(wk.us == 1) & (wk.t >= lo) & (wk.t < hi) & (wk.barracks == nb)]
        print("  t%d-%d %d barracks: n=%4d dmg %.2f per-barracks %.2f dist %.0f eTow %.2f contact %.1f" % (lo, hi - 1, nb, len(x), x.damage.mean(), x.damage.mean() / nb, x.dist.mean(), x.enemyTowers.mean(), x.contactTurns.mean()))
    x = wk[(wk.us == 0) & (wk.t >= lo) & (wk.t < hi)]
    print("  t%d-%d theirs   : n=%4d dmg %.2f per-barracks %.2f dist %.0f eTow %.2f contact %.1f" % (lo, hi - 1, len(x), x.damage.mean(), x.damage.mean() / x.barracks.mean(), x.dist.mean(), x.enemyTowers.mean(), x.contactTurns.mean()))

# games with a second barracks: compare release cadence before/after
bk = e[(e.event == "built") & (e.kind == "BARRACKS-K") & (e.us == 1)].sort_values("t")
sec = bk.groupby("gid").nth(1).set_index("gid").t
print("\nGames with our second barracks: %d; built at turn median %.0f" % (len(sec), sec.median()))
rows = []
for gid, ts in sec.items():
    g = wk[(wk.gid == gid) & (wk.us == 1)]
    before = g[(g.t >= ts - 60) & (g.t < ts)]
    after = g[(g.t >= ts) & (g.t < ts + 60)]
    rows.append((len(before), 4 * before.barracks.sum(), before.damage.sum(), len(after), 4 * after.barracks.sum(), after.damage.sum()))
r = np.array(rows, dtype=float)
print("  60 turns before vs after the second barracks: releases %.2f -> %.2f, knights %.1f -> %.1f, damage (sum of 35-turn windows) %.1f -> %.1f" % tuple(r.mean(0)[[0, 3, 1, 4, 2, 5]]))
# bank while waiting (sync) after second barracks
tt = t[(t.us == 1)].merge(sec.rename("sec").reset_index(), on="gid", how="left")
a = tt[tt.sec.notna() & (tt.t >= tt.sec)]
b = tt[tt.sec.notna() & (tt.t < tt.sec) & (tt.t >= 50)]
print("  bank with two barracks (sync waits for 160): mean %.0f, >=80 on %.0f%% of turns; before (one barracks, t>=50): mean %.0f, >=80 %.0f%%" % (
    a.gold.mean(), 100 * (a.gold >= 80).mean(), b.gold.mean(), 100 * (b.gold >= 80).mean()))

print("\nOur mines lost to creeps: when built, where")
mb = e[(e.event == "built") & (e.kind == "MINE")]
ml = e[(e.event == "lost") & (e.kind == "MINE") & (e.cause == "creep")]
for us in (1, 0):
    lost = ml[ml.us == us]
    # match to the last build on that site before loss
    rr = []
    for _, x in lost.iterrows():
        bb = mb[(mb.gid == x.gid) & (mb.us == us) & (mb.site == x.site) & (mb.t <= x.t)]
        if len(bb):
            y = bb.iloc[-1]
            rr.append((y.t, x.t, y.fwd, y.homeDist, y.covered, x.covered, x.rate, x.gold))
    rr = pd.DataFrame(rr, columns=["tb", "tl", "fwd", "home", "covB", "covL", "rate", "gold"])
    print("  %s: %d lost (%.2f/game); built at t median %.0f (share t<50 %.0f%%), lost at t median %.0f; fwd %.3f homeDist %.0f; covered at build %.0f%%, at loss %.0f%%; rate %.2f, gold left %.0f" % (
        "us  " if us else "them", len(rr), len(rr) / len(m), rr.tb.median(), 100 * (rr.tb < 50).mean(), rr.tl.median(), rr.fwd.mean(), rr.home.median(), 100 * rr.covB.mean(), 100 * rr.covL.mean(), rr.rate.mean(), rr.gold.mean()))

print("\nIncome decay: our income falls from 4.28 (t50) to 3.05 (t100). Mines exhausted by phase, both sides (per game)")
mx = e[(e.event == "lost") & (e.kind == "MINE")]
for us in (1, 0):
    s = []
    for lo in (0, 50, 100, 150, 200):
        x = mx[(mx.us == us) & (mx.t >= lo) & (mx.t < lo + 50)]
        s.append("%d: exh %.2f creep %.2f built %.2f" % (lo, (x.cause == "exhausted").sum() / len(m), (x.cause == "creep").sum() / len(m),
                                                       len(mb[(mb.us == us) & (mb.t >= lo) & (mb.t < lo + 50)]) / len(m)))
    print("  %s: %s" % ("us  " if us else "them", "; ".join(s)))
