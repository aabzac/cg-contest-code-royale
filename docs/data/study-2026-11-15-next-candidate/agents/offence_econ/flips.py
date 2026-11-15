"""(3) continued: what a late in-time release does, and how many lost races the leftover-gold release could flip.

Damage of a release = waves.csv's measure (HP the enemy queen loses to knights on contact turns in the 35 turns after it).
Late in-time = released on turns 180..240 with t + 5 + (dist - 50) / 100 <= 247. Pooled v16 + v17, races only."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean  # noqa: E402
from close import prep, arrive, SLACK  # noqa: E402

here = os.path.dirname(os.path.abspath(__file__))
G = pd.concat([pd.read_pickle(os.path.join(here, "close-%s.pkl" % v)) for v in ("v17", "v16")], ignore_index=True)
rel = []
for ver in ("v17", "v16"):
    m, t, e, w = prep(ver)
    w = w[(w.type == "K")].merge(G[["gid", "res", "margin", "band"]], on="gid")
    w["ver"] = ver
    O = {g: x.set_index("t") for g, x in t[t.us == 0].groupby("gid")}
    U = {g: x.set_index("t") for g, x in t[t.us == 1].groupby("gid")}
    w["tcov"] = [(O if us == 1 else U)[g].towersCov.get(tt, np.nan) for g, tt, us in zip(w.gid, w.t, w.us)]
    w["tT"] = [(O if us == 1 else U)[g]["T"].get(tt, np.nan) for g, tt, us in zip(w.gid, w.t, w.us)]
    rel.append(w)
W = pd.concat(rel, ignore_index=True)
W["intime"] = [arrive(a, b) <= 249 - SLACK for a, b in zip(W.t, W.dist)]
W["slack"] = [249 - arrive(a, b) for a, b in zip(W.t, W.dist)]
W.to_pickle(os.path.join(here, "late-waves.pkl"))


def dist_line(x, label):
    d = x.damage.values
    if len(d) == 0:
        return "  %-52s n=0" % label
    mu, lo, hi = boot_mean(d)
    return "  %-52s n=%3d mean %.2f (%.2f..%.2f) | P(>=1) %.2f P(>=2) %.2f P(>=3) %.2f P(>=4) %.2f P(>=6) %.2f | dist %.0f tcov %.2f" % (
        label, len(d), mu, lo, hi, (d >= 1).mean(), (d >= 2).mean(), (d >= 3).mean(), (d >= 4).mean(), (d >= 6).mean(), x.dist.mean(), x.tcov.mean())


L = W[(W.us == 1) & (W.t >= 180) & (W.t <= 240) & W.intime]
print("4a. Our late in-time knight releases (turns 180-240, arriving by 247), v16+v17 races: damage distribution")
for res in ("lostrace", "wonrace"):
    for nb in (1, 2):
        print(dist_line(L[(L.res == res) & (L.barracks == nb)], "%s, %d barracks" % (res, nb)))
    print(dist_line(L[(L.res == res)], "%s, any" % res))
for b in ("<=3", "4-5", "6-10", ">10"):
    print(dist_line(L[(L.res == "lostrace") & (L.band == b)], "lostrace band %s, any" % b))
    print(dist_line(L[(L.res == "wonrace") & (L.band == b)], "wonrace band %s, any" % b))
close = L[(L.margin <= 10)]
print(dist_line(close[close.barracks == 1], "all races within 10, 1 barracks"))
print(dist_line(close[close.barracks == 2], "all races within 10, 2 barracks"))
print(dist_line(close, "all races within 10, any"))
print(dist_line(close[close.dist < 800], "all races within 10, any, dist < 800"))
print(dist_line(close[close.dist >= 800], "all races within 10, any, dist >= 800"))
print("\n4b. The same by the slack (turns between the estimated arrival and turn 249), our releases from turn 180, races")
A = W[(W.us == 1) & (W.t >= 180)]
for lo, hi in ((-99, 0), (0, 3), (3, 6), (6, 10), (10, 20), (20, 99)):
    x = A[(A.slack >= lo) & (A.slack < hi)]
    print(dist_line(x, "slack %d..%d" % (lo, hi)))
print("\n4c. Their late in-time releases against us, for comparison (K only)")
Lo = W[(W.us == 0) & (W.t >= 180) & (W.t <= 240) & W.intime]
for res in ("lostrace", "wonrace"):
    print(dist_line(Lo[Lo.res == res], "%s, their releases" % res))

# Flip estimate: lost races where the greedy / deadline replay has one more in-time barracks-training than the record.
print("\n4d. Flip estimate for the leftover release (one more in-time single release in a lost race)")
for ver in ("v17", "v16"):
    g = G[(G.ver == ver) & (G.res == "lostrace")].copy()
    g["extra"] = (g.simG190 - g.simA190).clip(lower=0)
    # CG ranks player 0 first on equal scores: seat 0 needs margin, seat 1 needs margin + 1
    g["need"] = np.where(g.oseat == 0, g.margin, g.margin + 1)
    g.loc[g.need < 1, "need"] = 1
    for label, pool in (("lost races' late singles", L[(L.res == "lostrace") & (L.barracks == 1)]), ("lost races' late releases, any size", L[L.res == "lostrace"]),
                        ("close races' (<=10) late singles, won+lost", close[close.barracks == 1]), ("close races' late releases, any size, won+lost", close)):
        d = pool.damage.values
        p = lambda k: (d >= k).mean()
        exp = sum(p(n) for n, ex in zip(g.need, g.extra) if ex >= 1)
        # bootstrap over the pool
        rng = np.random.default_rng(1)
        bs = []
        for _ in range(2000):
            dd = d[rng.integers(0, len(d), len(d))]
            bs.append(sum((dd >= n).mean() for n, ex in zip(g.need, g.extra) if ex >= 1))
        print("  %s: lost races %d, with an extra in-time release %d (need<=1: %d, <=2: %d, <=3: %d, <=5: %d); expected flips with the damage of %s (n=%d): %.2f (%.2f..%.2f)" % (
            ver, len(g), (g.extra >= 1).sum(), ((g.extra >= 1) & (g.need <= 1)).sum(), ((g.extra >= 1) & (g.need <= 2)).sum(), ((g.extra >= 1) & (g.need <= 3)).sum(),
            ((g.extra >= 1) & (g.need <= 5)).sum(), label, len(d), exp, np.percentile(bs, 2.5), np.percentile(bs, 97.5)))
    # frozen games: nothing dealt and nothing taken from 190
    fz = g[(g.dealt190 == 0)]
    print("     %s: lost races where we dealt 0 HP from turn 190: %d of %d (with in-time releases recorded: %d of them; mean in-time trainings %.2f)" % (
        ver, len(fz), len(g), (fz.relIn190 > 0).sum(), fz.relIn190.mean()))
    cl = g[g.margin <= 10]
    fz = cl[cl.dealt190 == 0]
    print("     %s: lost races within 10: %d; dealt 0 from 190: %d; of those with >=1 in-time training recorded: %d (those trainings: %d barracks-trainings, all 0 damage)" % (
        ver, len(cl), len(fz), (fz.relIn190 > 0).sum(), fz.relIn190.sum()))
