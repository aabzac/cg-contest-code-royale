"""(5) The second and third waves before turn 50-75: the HP by turn, by contact episode, by the state when the episode
begins; what the queen's turns go to on turns 13-49; the third tower."""
import os
import pickle
import sys
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, boot_ci, boot_diff, logit_fit, ols, se_mean, show, ms  # noqa: E402
from features2 import act  # noqa: E402

name = sys.argv[1] if len(sys.argv) > 1 else "v17"
f = pickle.load(open(os.path.join(HERE, "feat2-%s.pkl" % name), "rb"))
t, e, w = pickle.load(open(os.path.join(HERE, "raw-%s.pkl" % name), "rb"))
us = f[f.us == 1].set_index("gid")
th = f[f.us == 0].set_index("gid")
n = len(us)
tu = t[(t.us == 1) & (t.t < 100)]
tt_ = t[(t.us == 0) & (t.t < 100)]

print("== %s: HP lost to knights by 5-turn window (mean a game), us | them" % name)
for lo in range(15, 100, 5):
    a = tu[(tu.t >= lo) & (tu.t < lo + 5)]
    b = tt_[(tt_.t >= lo) & (tt_.t < lo + 5)]
    print("  t%2d-%2d: us %.2f HP, contact turns %.2f, HP/contact turn %.2f, T %.2f, cov on contact turns %.2f | them %.2f HP, contact %.2f, T %.2f" % (
        lo, lo + 4, a.kd.sum() / n, (a.k250 > 0).sum() / n, a.kd.sum() / max(1, (a.k250 > 0).sum()), a["T"].mean(), a[a.k250 > 0].towersCov.mean() if (a.k250 > 0).any() else float("nan"),
        b.kd.sum() / n, (b.k250 > 0).sum() / n, b["T"].mean()))

# ---- the releases against us before turn 75 and what each does (waves.csv damage: knight HP to the queen on contact turns within 35 turns)
wv = w[(w.us == 0) & (w.type == "K")].sort_values(["gid", "t"])
wv["idx"] = wv.groupby("gid").cumcount() + 1
print("\n== the opponents' knight releases against us, by index (waves.csv; damage = our queen's HP lost on contact turns within 35 turns of the release, windows overlap)")
print("| release # | games with it <t75 | turn (median) | barracks | distance | our towers then | our tower HP then | damage within 35 turns | contact turns |")
for i in range(1, 7):
    x = wv[(wv.idx == i) & (wv.t < 75)]
    print("| %d | %d | %.0f | %.2f | %.0f | %.2f | %.0f | %.2f +- %.2f | %.1f |" % (i, len(x), x.t.median(), x.barracks.mean(), x.dist.mean(), x.enemyTowers.mean(), x.enemyTowerHp.mean(), x.damage.mean(), se_mean(x.damage), x.contactTurns.mean()))
print("  knights per release (4 x barracks): %s" % Counter(wv[wv.t < 50].barracks).most_common())
print("  gap between releases 1->2: %s ; 2->3: %s" % (ms((us.eRel2 - us.eRel1).dropna()), ms((us.eRel3 - us.eRel2).dropna())))

# ---- contact episodes by index
print("\n== our contact episodes by index (start < t75): start turn, length, HP, towers at the start, cover, the activity the turn before")
tg = {k: v.sort_values("t").reset_index(drop=True) for k, v in t[t.us == 1].groupby("gid")}
rows = []
for gid, q in tg.items():
    k = q.k250.values
    i = 0
    idx = 0
    m = len(q)
    while i < m:
        if k[i] > 0:
            j = i
            while j < m and k[j] > 0:
                j += 1
            idx += 1
            r = q.iloc[i]
            prev = q.iloc[i - 1] if i > 0 else r
            # merge gaps: also compute 'wave episode' later
            rows.append({"gid": gid, "idx": idx, "start": int(r.t), "len": j - i, "hp": int(q.kd.values[i:j].sum()), "T": int(r["T"]), "cov": int(r.towersCov), "k250": int(r.k250), "k500": int(r.k500),
                         "kHp500": int(r.kHpSum500), "prevAct": act(prev), "act": act(r), "nearT": float(r.nearT), "thp": int(r.thpSum), "minTHp": int(r.minTHp),
                         "maxK": int(q.k250.values[i:j].max()), "covMean": float(q.towersCov.values[i:j].mean())})
            i = j
        else:
            i += 1
ep = pd.DataFrame(rows)
print("| episode # | games with it <t50 | <t75 | start (median) | length | HP | HP/turn | towers at start | cover at start | knights within 500 | their HP sum | prev act: topup/walk/kite-or-move/build |")
for i in range(1, 7):
    x = ep[(ep.idx == i) & (ep.start < 75)]
    pa = Counter(x.prevAct)
    walk = sum(v for k, v in pa.items() if k.startswith("walk"))
    print("| %d | %d | %d | %.0f | %.1f | %.2f +- %.2f | %.2f | %.2f | %.2f | %.2f | %.0f | %d/%d/%d/%d |" % (
        i, (x.start < 50).sum(), len(x), x.start.median(), x.len.mean(), x.hp.mean(), se_mean(x.hp), x.hp.sum() / x.len.sum(), x["T"].mean(), x["cov"].mean(), x.k500.mean(), x.kHp500.mean(),
        pa["topup"], walk, pa["kite"] + pa["move"], sum(v for k, v in pa.items() if k.startswith("build") or k == "upgrade")))
# Episodes fragment under kiting; group by wave window instead: HP by window relative to the first contact
print("\n== HP by turns since the first contact (games with c1 < 50): mean HP a game in each window, by towers at c1")
c1 = us.c1
for label, mask in (("all", us.c1 < 50), ("1 tower at c1", (us.c1 < 50) & (us.c1T == 1)), ("2 towers at c1", (us.c1 < 50) & (us.c1T == 2))):
    gids = set(us.index[mask])
    sub = tu[tu.gid.isin(gids)].copy()
    sub["rel"] = sub.t - sub.gid.map(c1)
    out = []
    for lo, hi in ((0, 5), (5, 10), (10, 15), (15, 20), (20, 30), (30, 50)):
        x = sub[(sub.rel >= lo) & (sub.rel < hi)]
        out.append("%d-%d: %.2f HP (%.1f contact turns, T %.2f)" % (lo, hi - 1, x.kd.sum() / len(gids), (x.k250 > 0).sum() / len(gids), x["T"].mean()))
    print("  %s (n %d): %s" % (label, len(gids), "; ".join(out)))

# ---- split the HP on turns 0-49 into the first wave (before the 2nd release's knights can arrive) and after
print("\n== kd 0-49 split by the turn the second release's knights arrive (eRel2 + c1 - eRel1 as the travel time)")
arr2 = us.eRel2 + (us.c1 - us.eRel1)
parts = defaultdict(list)
for gid in us.index:
    q = tu[tu.gid == gid]
    a2 = arr2.get(gid)
    if a2 != a2:
        a2 = 999
    parts["before2"].append(q[(q.t < 50) & (q.t < a2)].kd.sum())
    parts["after2"].append(q[(q.t < 50) & (q.t >= a2)].kd.sum())
    parts["after2_75"].append(q[(q.t < 75) & (q.t >= a2)].kd.sum())
print("  second wave's arrival turn (estimate): %s" % ms(arr2.dropna()))
print("  HP before the second wave arrives: %s ; from its arrival to t49: %s ; from its arrival to t74: %s" % (ms(parts["before2"]), ms(parts["after2"]), ms(parts["after2_75"])))
us2 = us.copy()
us2["before2"] = parts["before2"]
us2["after2"] = parts["after2"]
for label, m in (("1 tower at c1", us2.c1T == 1), ("2 towers at c1", us2.c1T == 2)):
    g = us2[m & (us2.c1 < 50)]
    print("  %s (n %d): before the 2nd wave %.2f, after %.2f" % (label, len(g), g.before2.mean(), g.after2.mean()))
# by gap between release 1 and 2
print("  by the gap between their 1st and 2nd release:")
gap = us2.eRel2 - us2.eRel1
for lo, hi in ((0, 6), (6, 9), (9, 12), (12, 16), (16, 99)):
    g = us2[(gap >= lo) & (gap < hi)]
    if len(g):
        print("    gap %d-%d: n %d, kd0-49 %s, before2 %.2f, after2 %.2f, kd50-74 %.2f, won %.0f %%, rating %.2f, T at c1 %.2f" % (lo, hi - 1, len(g), ms(g.kd0_50), g.before2.mean(), g.after2.mean(), g.kd50_75.mean(), 100 * g.won.mean(), g.rating.mean(), g.c1T.mean()))

# ---- what the queen's turns go to, turns 13-49, by 5-turn window
print("\n== what our queen's turns go to (share of turns in the window)")
tu2 = tu.copy()
tu2["act"] = [act(r) for r in tu2.itertuples()]
cats = ["topup", "kite", "walk>newTower", "buildTower", "walk>ownTower", "upgrade", "buildMine", "walk>newMine", "walk>ownMine", "move", "buildBarracks", "walk>barracks", "wait", "other"]
for lo in range(10, 75, 5):
    x = tu2[(tu2.t >= lo) & (tu2.t < lo + 5)]
    c = Counter(x.act)
    print("  t%2d-%2d: %s" % (lo, lo + 4, ", ".join("%s %.0f %%" % (k, 100 * c[k] / len(x)) for k in cats if c[k] / len(x) >= 0.01)))
# top-ups at 700+ (dead) vs below on turns 25-49
x = tu2[(tu2.t >= 25) & (tu2.t < 50) & (tu2.act == "topup")]
print("  top-ups on turns 25-49: %.2f a game; of a tower at >=700: %.2f; with a knight within 250: %.2f; within 500: %.2f; none within 800: %.2f" % (
    len(x) / n, (x.touchHp >= 700).sum() / n, (x.k250 > 0).sum() / n, (x.k500 > 0).sum() / n, (x.k800 == 0).sum() / n))
x = tu2[(tu2.t >= 13) & (tu2.t < 25) & (tu2.act == "topup")]
print("  top-ups on turns 13-24: %.2f a game; of a tower at >=700: %.2f; at >=600: %.2f; with enemy knights on the board: %.2f" % (len(x) / n, (x.touchHp >= 700).sum() / n, (x.touchHp >= 600).sum() / n, (x.eKnights > 0).sum() / n))

# ---- the third tower
print("\n== the third tower (us): built at %s (them %s)" % (ms(us.tower3.dropna()), ms(th.tower3.dropna())))
for lo, hi in ((0, 33), (33, 38), (38, 45), (45, 55), (55, 999)):
    g = us[(us.tower3.fillna(998) >= lo) & (us.tower3.fillna(998) < hi)]
    print("  tower3 at t%d-%d: n %d, kd0-49 %s, kd25-34 n/a, kd50-74 %s, won %.0f %%, rating %.2f, c1 %.1f, eKn50 %.1f, T at c1 %.2f" % (
        lo, hi - 1, len(g), ms(g.kd0_50), ms(g.kd50_75), 100 * g.won.mean(), g.rating.mean(), g.c1.mean(), g.eKn50.mean(), g.c1T.mean()))
# HP on contact turns t30-49 by towers standing
x = tu[(tu.t >= 30) & (tu.t < 50) & (tu.k250 > 0)]
print("  contact turns t30-49 by towers standing: %s" % ", ".join("T=%d: %.2f turns a game, %.2f HP a turn" % (k, len(g) / n, g.kd.mean()) for k, g in x.groupby(np.minimum(x["T"], 4))))
print("  contact turns t30-49 by cover: %s" % ", ".join("cov=%d: %.2f turns a game, %.2f HP a turn" % (k, len(g) / n, g.kd.mean()) for k, g in x.groupby(np.minimum(x.towersCov, 4))))
x = tu[(tu.t >= 50) & (tu.t < 75) & (tu.k250 > 0)]
print("  contact turns t50-74 by cover: %s" % ", ".join("cov=%d: %.2f turns a game, %.2f HP a turn" % (k, len(g) / n, g.kd.mean()) for k, g in x.groupby(np.minimum(x.towersCov, 4))))
x = tu[(tu.t >= 20) & (tu.t < 30) & (tu.k250 > 0)]
print("  contact turns t20-29 by cover: %s" % ", ".join("cov=%d: %.2f turns a game, %.2f HP a turn" % (k, len(g) / n, g.kd.mean()) for k, g in x.groupby(np.minimum(x.towersCov, 4))))
# the free covered site within reach on contact turns with cover <= 2 (bestCov300 > towersCov)
x = tu[(tu.t >= 25) & (tu.t < 50) & (tu.k250 > 0)]
print("  contact turns t25-49: %.2f a game; with a better-covered point within 180: %.0f %%, within 300: %.0f %%; a free covered site standing (covFree>0): %.0f %%, nearest %.0f away" % (
    len(x) / n, 100 * (x.bestCov180 > x.towersCov).mean(), 100 * (x.bestCov300 > x.towersCov).mean(), 100 * (x.covFree > 0).mean(), x[x.nearCovFree >= 0].nearCovFree.mean()))
