"""The kill races among v17's deaths (the enemy queen low when ours died), and the Gold boss game 921624976, from the probe."""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, fm, se  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 200)

for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    wx = pd.read_pickle(os.path.join(HERE, "waves-%s.pkl" % ver))
    GT = pd.read_pickle(os.path.join(HERE, "gt-%s.pkl" % ver))
    gset = set(wx[(wx.us == 0) & (wx.type == "G")].gid)
    d = m[(m.res == "lost death")]
    rows = []
    for r in d.itertuples():
        G = GT[r.gid]
        T = G["T"]
        u = t[(t.gid == r.gid) & (t.us == 1)]
        o = t[(t.gid == r.gid) & (t.us == 0)]
        k = wx[(wx.gid == r.gid) & (wx.us == 1) & (wx.type == "K")]
        kl = k[k.t >= 50]
        bk = e[(e.gid == r.gid) & (e.us == 1) & (e.kind == "BARRACKS-K") & (e.event == "built")]
        ohp = o.hp.values
        # first turn her HP was within 10 of its final value
        fin = r.oppHpEnd
        tlow = int(np.argmax(ohp <= fin + 5)) if (ohp <= fin + 5).any() else T
        held = 0
        last = -100
        rel = sorted(x[0] for x in G["rel"])
        ri = 0
        for tt_ in range(50, T + 1):
            while ri < len(rel) and rel[ri] < tt_:
                last = rel[ri]
                ri += 1
            nb = len([b for b in G["bars"] if b["from"] <= tt_ < b["to"]])
            if nb >= 2 and tt_ - last >= 5 and 80 <= G["gold"][tt_] < 160:
                held += 1
        rows.append({"gid": r.gid, "rating": round(r.rating, 1), "T": T, "oppHpEnd": fin, "giants": int(r.gid in gset), "barracks": len(bk), "t2nd": int(bk.t.iloc[1]) if len(bk) > 1 else -1,
                     "rel50": len(kl), "dmg50": int(o[o.t >= 50].kd.sum()), "dmgLast60": int(o[o.t >= T - 60].kd.sum()), "relLast60": len(k[k.t >= T - 60]),
                     "goldEnd": int(u.gold.iloc[-1]), "incLast60": round(u[u.t >= T - 60].income.mean(), 2), "oincLast60": round(o[o.t >= T - 60].income.mean(), 2),
                     "towersEnd": int(u["T"].iloc[-1]), "heldTurns": held, "herLowSince": tlow, "hpStart": r.hpStart,
                     "ourKdLast60": int(u[u.t >= T - 60].kd.sum())})
    R = pd.DataFrame(rows).sort_values("oppHpEnd")
    print("=" * 20, ver, "deaths %d: with enemy giants %d; her HP at our death <=5: %d, <=10: %d, <=20: %d, <=30: %d" % (
        len(R), R.giants.sum(), (R.oppHpEnd <= 5).sum(), (R.oppHpEnd <= 10).sum(), (R.oppHpEnd <= 20).sum(), (R.oppHpEnd <= 30).sum()))
    x = R[R.oppHpEnd <= 20]
    print("  the %d deaths with her at <=20: giants in %d; our death turn median %.0f; second barracks stood in %d; our releases in the last 60 turns %.2f (damage %.2f), income then %.2f vs %.2f; gold at death %.0f (>=80 in %d); held turns %.1f; her HP was within 5 of its final value since turn (median) %.0f, i.e. %.0f turns before our death" % (
        len(x), x.giants.sum(), x["T"].median(), (x.barracks >= 2).sum(), x.relLast60.mean(), x.dmgLast60.mean(), x.incLast60.mean(), x.oincLast60.mean(), x.goldEnd.mean(), (x.goldEnd >= 80).sum(),
        x.heldTurns.mean(), x.herLowSince.median(), (x["T"] - x.herLowSince).median()))
    y = R[R.oppHpEnd > 20]
    print("  the %d other deaths: giants in %d; death turn median %.0f; second barracks in %d; releases in the last 60 turns %.2f (damage %.2f), income %.2f vs %.2f" % (
        len(y), y.giants.sum(), y["T"].median(), (y.barracks >= 2).sum(), y.relLast60.mean(), y.dmgLast60.mean(), y.incLast60.mean(), y.oincLast60.mean()))
    if ver == "v17":
        print(R[R.oppHpEnd <= 20].to_string(index=False))
    print()

# the boss game
m, t, e, w = load("v17")
wx = pd.read_pickle(os.path.join(HERE, "waves-v17.pkl"))
gid = 921624976
g = m[m.gid == gid].iloc[0]
print("Boss game %d: opponent %s rated %.2f, our seat %d, result %s, our HP %d theirs %d, start HP %d, length %d" % (gid, g.opp, g.rating, g.oseat, g.res, g.hpEnd, g.oppHpEnd, g.hpStart, g.length))
u = t[(t.gid == gid) & (t.us == 1)].set_index("t")
o = t[(t.gid == gid) & (t.us == 0)].set_index("t")
print("  T: hp us/them | income | mines | towers (HP sum) | barracks | bank | contact turns so far us/them | cover us/them")
for T in (0, 25, 50, 75, 100, 125, 150, 175, 200, 225, 249):
    print("  %3d: %3d/%3d | %d/%d | %d/%d | %d (%d) / %d (%d) | %d/%d | %3d/%3d | %d/%d | %d/%d" % (T, u.hp[T], o.hp[T], u.income[T], o.income[T], u.M[T], o.M[T], u["T"][T], u.thpSum[T], o["T"][T], o.thpSum[T], u.B[T], o.B[T],
          u.gold[T], o.gold[T], (u.k250[:T] > 0).sum(), (o.k250[:T] > 0).sum(), u.towersCov[T], o.towersCov[T]))
print("  HP lost to knights by 50-turn phase: us %s | them %s; to towers us %d them %d" % (
    [int(u.kd[lo:lo + 49].sum()) for lo in (0, 50, 100, 150, 200)], [int(o.kd[lo:lo + 49].sum()) for lo in (0, 50, 100, 150, 200)], u.td.sum(), o.td.sum()))
print("  gold earned: us %d them %d; mines built us %d them %d; upgrades us %d them %d; top-ups of a tower >=700: us %d them %d; MOVE turns us %d them %d" % (
    u.income.sum(), o.income.sum(), len(e[(e.gid == gid) & (e.us == 1) & (e.event == "built") & (e.kind == "MINE")]), len(e[(e.gid == gid) & (e.us == 0) & (e.event == "built") & (e.kind == "MINE")]),
    ((u.cmd == "B") & (u.what == "MINE") & (u.touchKind == "M")).sum(), ((o.cmd == "B") & (o.what == "MINE") & (o.touchKind == "M")).sum(),
    ((u.cmd == "B") & (u.what == "TOWER") & (u.touchKind == "T") & (u.touchHp >= 700)).sum(), ((o.cmd == "B") & (o.what == "TOWER") & (o.touchKind == "T") & (o.touchHp >= 700)).sum(),
    (u.cmd == "M").sum(), (o.cmd == "M").sum()))
print("  structures built/lost:")
ev = e[e.gid == gid].sort_values("t")
for us in (1, 0):
    x = ev[ev.us == us]
    print("   %s: %s" % ("us  " if us else "boss", "; ".join("%d %s %s%s fwd %.2f%s" % (r.t, "+" if r.event == "built" else "-", r.kind, "" if r.event == "built" else "(" + r.cause + ")", r.fwd, (" gold %d" % r.gold) if r.kind == "MINE" else "") for r in x.itertuples())))
print("  releases (t type barracks dist eTowers eTowerHp goldLeft | excl dmg, max within 250, her cover at release/arrival):")
for us in (1, 0):
    x = wx[(wx.gid == gid) & (wx.us == us)].sort_values("t")
    print("   %s: %s" % ("us  " if us else "boss", "; ".join("%d %s%d d%d tow%d/%d g%d | %d, %d, %s/%s" % (r.t, r.type, r.barracks, r.dist, r.enemyTowers, r.enemyTowerHp, r.goldLeft, r.xdmg, r.max250,
          "%.0f" % r.cov0, "%.0f" % r.covArr) for r in x.itertuples())))
    print("        total K releases %d (%d knights), giants %d; damage sum (exclusive) %d" % (len(x[x.type == "K"]), 4 * x[x.type == "K"].barracks.sum(), len(x[x.type == "G"]), x.xdmg.sum()))
