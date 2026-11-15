"""Does the mass of a wave matter? Our two-barracks releases (TRAIN_SYNC) leave from two barracks at different distances, so
the two groups of four arrive apart. For each of our K releases (v16+v17): the distances of each releasing barracks to the
enemy queen at release, the gap between them, the knight-contact-turns in the 35-turn window (sum of our knights within 250 of
the enemy queen), the peak of knights within 250 at once, and the damage."""
import os
import sys
import math

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean  # noqa: E402

rows = []
for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    ok = set(m[m.removed == 0].gid)
    t = t[t.gid.isin(ok)]
    e = e[e.gid.isin(ok)]
    w = w[w.gid.isin(ok) & (w.us == 1) & (w.type == "K")]
    O = {g: x.set_index("t") for g, x in t[t.us == 0].groupby("gid")}
    BK = {}
    for g, x in e[(e.us == 1) & (e.kind == "BARRACKS-K")].sort_values("t").groupby("gid"):
        lst = []
        for r in x.itertuples():
            if r.event == "built":
                lst.append({"site": r.site, "x": r.x, "y": r.y, "from": r.t + 1, "to": 999})
            else:
                for b in lst:
                    if b["site"] == r.site and b["to"] == 999:
                        b["to"] = r.t
        BK[g] = lst
    for r in w.itertuples():
        o = O[r.gid]
        if r.t not in o.index:
            continue
        ex, ey = o.qx[r.t], o.qy[r.t]
        live = [b for b in BK.get(r.gid, []) if b["from"] <= r.t <= b["to"]]
        ds = sorted(math.hypot(b["x"] - ex, b["y"] - ey) for b in live)
        win = o[(o.index > r.t) & (o.index <= r.t + 35)]
        con = win[win.k250 > 0]
        rows.append({"ver": ver, "gid": r.gid, "t": r.t, "nb": r.barracks, "dist": r.dist, "dNear": ds[0] if ds else np.nan, "dFar": ds[-1] if ds else np.nan,
                     "nLive": len(live), "damage": r.damage, "contact": r.contactTurns, "kct": win.k250.sum(), "peak": win.k250.max() if len(win) else 0,
                     "eTow": r.enemyTowers, "hpTow": r.enemyTowerHp / r.enemyTowers if r.enemyTowers else np.nan, "tcov": o.towersCov[r.t],
                     "cut": o.index.max() < r.t + 35, "covC": con.towersCov.mean() if len(con) else np.nan})
D = pd.DataFrame(rows)
D["gap"] = D.dFar - D.dNear
D.to_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mass.pkl"))
U = D[(~D.cut) & (D.t >= 50)]
print("our K releases from turn 50 with a full 35-turn window:", len(U), "| one barracks", (U.nb == 1).sum(), "| two", (U.nb == 2).sum())
print("check: recorded dist equals the nearest live barracks' distance within 2: %.1f%%" % (100 * ((U.dist - U.dNear).abs() <= 2).mean()))
print("\nM1. Per knight released: knight-contact-turns (knights within 250 of the enemy queen, summed over the window), damage; by barracks released")
for nb in (1, 2):
    x = U[U.nb == nb]
    k = 4 * nb
    print("  %d barracks n=%4d: dist near %.0f far %.0f | knight-contact-turns per knight %.2f | damage per knight %.3f | peak knights within 250: mean %.2f, P(peak>=5) %.2f | eTow %.2f hp/tow %.0f cover %.2f" % (
        nb, len(x), x.dNear.mean(), x.dFar.mean(), x.kct.mean() / k, x.damage.mean() / k, x.peak.mean(), (x.peak >= 5).mean(), x.eTow.mean(), x.hpTow.mean(), x.tcov.mean()))
print("\nM2. Two-barracks releases by the gap between the two barracks' distances to the enemy queen (the groups arrive gap/100 turns apart)")
two = U[U.nb == 2]
for lo, hi in ((0, 200), (200, 400), (400, 600), (600, 800), (800, 2000)):
    x = two[(two.gap >= lo) & (two.gap < hi)]
    if len(x) == 0:
        continue
    mu, a, b = boot_mean(x.damage.values)
    print("  gap %4d-%4d n=%3d: damage %.2f (%.2f..%.2f) zero %.0f%% | kct %.1f peak %.2f P(peak>=5) %.2f | dNear %.0f dFar %.0f eTow %.2f hp/tow %.0f cover %.2f" % (
        lo, hi, len(x), mu, a, b, 100 * (x.damage == 0).mean(), x.kct.mean(), x.peak.mean(), (x.peak >= 5).mean(), x.dNear.mean(), x.dFar.mean(), x.eTow.mean(), x.hpTow.mean(), x.tcov.mean()))
x = two.dropna(subset=["hpTow"])
X = np.column_stack([np.ones(len(x)), x.gap / 100, (x.dNear + x.dFar) / 200, x.eTow, x.hpTow / 100, x.tcov])
for ycol in ("damage", "kct", "peak"):
    y = x[ycol].values.astype(float)
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ coef
    s2 = res @ res / (len(y) - X.shape[1])
    sd = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    print("  OLS %s ~ gap/100 + meanDist/100 + eTowers + hpTow/100 + cover (n=%d): %s" % (
        ycol, len(x), "; ".join("%s %+.3f (se %.3f)" % (c, b, s) for c, b, s in zip(["const", "gap/100", "meanDist/100", "eTow", "hpTow/100", "cover"], coef, sd))))
print("\nM3. Damage by the peak of our knights within 250 of the enemy queen at once (all our releases from turn 50), at the enemy's tower count")
for lo, hi, lab in ((0, 3, "0-2 towers"), (3, 5, "3-4 towers"), (5, 99, "5+ towers")):
    s = "  %-10s" % lab
    for p0, p1 in ((0, 1), (1, 3), (3, 5), (5, 9)):
        x = U[(U.eTow >= lo) & (U.eTow < hi) & (U.peak >= p0) & (U.peak < p1)]
        s += " peak %d-%d: n=%3d dmg %.2f kct %.1f |" % (p0, p1 - 1, len(x), x.damage.mean() if len(x) else float("nan"), x.kct.mean() if len(x) else float("nan"))
    print(s)
print("\nM4. HP the enemy queen loses per contact turn by the number of our knights within 250 and her cover (all turns from 50, v16+v17)")
allo = []
for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    ok = set(m[m.removed == 0].gid)
    allo.append(t[t.gid.isin(ok) & (t.us == 0) & (t.t >= 50) & (t.k250 > 0)])
allo = pd.concat(allo)
for lo, hi, lab in ((0, 2, "cover 0-1"), (2, 3, "cover 2"), (3, 4, "cover 3"), (4, 99, "cover 4+")):
    s = "  %-9s" % lab
    for k0, k1 in ((1, 2), (2, 3), (3, 5), (5, 99)):
        x = allo[(allo.towersCov >= lo) & (allo.towersCov < hi) & (allo.k250 >= k0) & (allo.k250 < k1)]
        s += " k=%d%s: n=%5d %.2f HP/turn (%.3f per knight) |" % (k0, "" if k1 - k0 == 1 else "+", len(x), x.kd.mean(), (x.kd / x.k250).mean())
    print(s)
