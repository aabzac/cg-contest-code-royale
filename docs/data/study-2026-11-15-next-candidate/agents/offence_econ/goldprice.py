"""The price of 80 gold delivered in time, mechanistically (v17's 92 lost games): if every lost game had one more knight release
that arrives, how many flip? Lost races: P(damage >= the HP needed; CG ranks player 0 first on equal scores). Deaths: P(damage >= her
HP when our queen died). Damage drawn from our recorded releases of the same kind of game. Bootstrap over the damage pool."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from close import prep  # noqa: E402

here = os.path.dirname(os.path.abspath(__file__))
for ver in ("v17", "v16"):
    m, t, e, w = prep(ver)
    k = w[(w.us == 1) & (w.type == "K")].merge(m[["gid", "res"]], on="gid")
    lost = m[m.res == "lostrace"].copy()
    lost["margin"] = lost.oppHpEnd - lost.hpEnd
    lost["need"] = np.where(lost.oseat == 0, lost.margin, lost.margin + 1).clip(min=1)
    dead = m[m.res == "death"]
    rng = np.random.default_rng(1)
    print("=" * 90)
    print(ver, "lost races", len(lost), "deaths", len(dead))
    print("  HP needed to flip a lost race: 1: %d, 2: %d, 3: %d, 4: %d, 5: %d, 6-10: %d, 11+: %d" % tuple(
        [(lost.need == i).sum() for i in (1, 2, 3, 4, 5)] + [((lost.need >= 6) & (lost.need <= 10)).sum(), (lost.need >= 11).sum()]))
    for lab, lo in (("from turn 50", 50), ("from turn 100", 100), ("from turn 150", 150)):
        pr = k[(k.res == "lostrace") & (k.t >= lo) & (k.t <= 235)].damage.values
        pd_ = k[(k.res == "death") & (k.t >= lo)].damage.values
        fr = sum((pr >= n).mean() for n in lost.need)
        fd = sum((pd_ >= h).mean() for h in dead.oppHpEnd)
        bs = []
        for _ in range(2000):
            a = pr[rng.integers(0, len(pr), len(pr))]
            b = pd_[rng.integers(0, len(pd_), len(pd_))]
            bs.append((sum((a >= n).mean() for n in lost.need), sum((b >= h).mean() for h in dead.oppHpEnd)))
        bs = np.array(bs)
        tot = bs.sum(axis=1)
        print("  one more release in every lost game, damage as our releases %s (lost races n=%d mean %.2f; deaths n=%d mean %.2f): lost races %.1f (%.1f..%.1f) + deaths %.1f (%.1f..%.1f) = %.1f (%.1f..%.1f) flips" % (
            lab, len(pr), pr.mean(), len(pd_), pd_.mean(), fr, np.percentile(bs[:, 0], 2.5), np.percentile(bs[:, 0], 97.5), fd, np.percentile(bs[:, 1], 2.5), np.percentile(bs[:, 1], 97.5),
            fr + fd, np.percentile(tot, 2.5), np.percentile(tot, 97.5)))
    # per release in single-barracks terms: halve the pool's two-barracks damage (rounded down) as a lower variant
    kk = k[(k.t >= 100) & (k.t <= 235)].copy()
    kk["per"] = np.floor(kk.damage / kk.barracks)
    pr = kk[kk.res == "lostrace"].per.values
    pd_ = kk[kk.res == "death"].per.values
    print("  lower variant (a two-barracks release counted as half its damage, from turn 100): lost races %.1f + deaths %.1f = %.1f flips" % (
        sum((pr >= n).mean() for n in lost.need), sum((pd_ >= h).mean() for h in dead.oppHpEnd), sum((pr >= n).mean() for n in lost.need) + sum((pd_ >= h).mean() for h in dead.oppHpEnd)))
