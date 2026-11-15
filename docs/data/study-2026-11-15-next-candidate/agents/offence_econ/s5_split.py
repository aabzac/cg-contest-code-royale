"""How the damage of our double (sync) releases splits between the forward and the back barracks' knights, v17 + v16 Gold games.
For each of our 2-barracks releases from turn 100: the two barracks' distances to the enemy queen at the release (events' sites, the
enemy queen's recorded position), lagmin of each; the enemy queen's HP lost to knights by turn offset; the damage before the back
group can arrive (offset < lagmin(back)) is the forward group's alone.
Also: the enemy queen's cover at the release vs at the forward group's arrival (persistence), and the same for held turns."""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, fm, se  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def lagmin(d):
    return 5 + max(0, math.ceil((d - 60) / 100.0))


def bars_at(G, t):
    return [b for b in G["bars"] if b["from"] <= t < b["to"]]


def bdist(G, b, t):
    t = min(t, len(G["oqx"]) - 1)
    return math.hypot(b["x"] - G["oqx"][t], b["y"] - G["oqy"][t])


rows = []
off = {1: np.zeros(40), 2: np.zeros(40)}
cnt = {1: 0, 2: 0}
for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    GT = pd.read_pickle(os.path.join(HERE, "gt-%s.pkl" % ver))
    wx = pd.read_pickle(os.path.join(HERE, "waves-%s.pkl" % ver))
    res = dict(zip(m.gid, m.res))
    k = wx[(wx.type == "K") & (wx.us == 1) & (wx.t >= 100)]
    for r in k.itertuples():
        G = GT[r.gid]
        T = G["T"]
        if r.t + 30 > T:
            continue
        nxt = r.next if not np.isnan(r.next) else 10 ** 9
        end = int(min(r.t + 35, T, nxt + 5))
        okd = G["okd"]
        d = np.zeros(40)
        for kk in range(1, 36):
            if r.t + kk <= end:
                d[kk] = okd[r.t + kk]
        off[int(min(r.barracks, 2))] += d
        cnt[int(min(r.barracks, 2))] += 1
        bs = sorted(bars_at(G, r.t), key=lambda b: bdist(G, b, r.t))
        if r.barracks == 2 and len(bs) >= 2:
            df, db = bdist(G, bs[0], r.t), bdist(G, bs[1], r.t)
            lf, lb = lagmin(df), lagmin(db)
            pre = d[1:lb].sum()      # before the back group can hit
            post = d[lb:].sum()
            rows.append({"ver": ver, "gid": r.gid, "t": r.t, "df": df, "db": db, "lf": lf, "lb": lb, "pre": pre, "post": post, "tot": d.sum(), "res": res[r.gid],
                         "cov0": r.cov0, "covArr": r.covArr})
D = pd.DataFrame(rows)
print("Our 2-barracks releases from turn 100 with 30+ turns left (v17+v16): n=%d; forward dist mean %.0f (lagmin %.1f), back dist mean %.0f (lagmin %.1f)" % (len(D), D.df.mean(), D.lf.mean(), D.db.mean(), D.lb.mean()))
print("  damage: total %s; before the back group can arrive (the forward group alone) %s; from then on (both groups alive) %s" % (fm(D.tot), fm(D.pre), fm(D.post)))
print("  share of the damage dealt before the back group can arrive: %.0f%%" % (100 * D.pre.sum() / D.tot.sum()))
print("  window lengths: forward-alone window %.1f turns (offsets lf..lb-1), then %.1f turns" % ((D.lb - D.lf).mean(), (36 - D.lb).mean()))
# rate per turn in the two windows
print("  HP per turn: forward-alone window %.3f; first 5 turns from the back group's arrival %.3f" % (
    D.pre.sum() / (D.lb - D.lf).sum(), 0))
for lab, x in (("back within 300 of the forward", D[D.db - D.df < 300]), ("back 300-600 farther", D[(D.db - D.df >= 300) & (D.db - D.df < 600)]), ("back 600+ farther", D[D.db - D.df >= 600])):
    if len(x):
        print("  %-32s n=%3d: fwd %.0f back %.0f | total %.2f, forward-alone window %.2f (%.0f%%), after %.2f" % (lab, len(x), x.df.mean(), x.db.mean(), x.tot.mean(), x.pre.mean(), 100 * x.pre.sum() / max(1, x.tot.sum()), x.post.mean()))
print("\nDamage by turn offset after the release (mean HP the enemy queen loses to knights on that turn, exclusive window)")
for nb in (1, 2):
    print("  %d barracks n=%d: %s" % (nb, cnt[nb], " ".join("%d:%.2f" % (kk, off[nb][kk] / cnt[nb]) for kk in range(5, 31))))
    print("     cumulative: by offset 10 %.2f, 13 %.2f, 16 %.2f, 20 %.2f, 25 %.2f, 35 %.2f" % tuple(off[nb][1:x + 1].sum() / cnt[nb] for x in (10, 13, 16, 20, 25, 35)))
