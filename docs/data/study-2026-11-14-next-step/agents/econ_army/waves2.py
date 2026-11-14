"""Section 2 continued: first release per side, releases by barracks count / forwardness, our release distance gap."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load_all  # noqa: E402

m, t, e, w = load_all()
m["res"] = np.where(m.won == 1, np.where(m.race == 1, "won race", np.where(m.killed == 1, "won kill", "won other")),
                    np.where(m.race == 1, "lost race", np.where(m.died == 1, "lost death", "lost other")))
wk = w[w.type == "K"].merge(m[["gid", "res", "rating", "won", "race"]], on="gid")
ng = len(m)

print("3a. First knight release per side (all 540 games)")
f = wk.sort_values("t").groupby(["gid", "us"]).head(1)
for us in (1, 0):
    b = f[f.us == us]
    print("  %s: n=%d turn median %.0f (q25 %.0f q75 %.0f), dist median %.0f mean %.0f, fwd %.3f, enemy towers at release %.2f, damage %.2f (median %.0f), contact turns %.1f" % (
        "us  " if us else "them", len(b), b.t.median(), b.t.quantile(.25), b.t.quantile(.75), b.dist.median(), b.dist.mean(), b.fwd.mean(), b.enemyTowers.mean(), b.damage.mean(), b.damage.median(), b.contactTurns.mean()))
print("  by result: first-release damage ours / theirs; dist ours / theirs; enemy towers at release ours / theirs; turn ours/theirs")
for res in ("won race", "won kill", "lost race", "lost death"):
    a = f[(f.us == 1) & (f.res == res)]
    o = f[(f.us == 0) & (f.res == res)]
    print("   %-10s %5.2f / %5.2f   %4.0f / %4.0f   %.2f / %.2f   %.1f / %.1f" % (res, a.damage.mean(), o.damage.mean(), a.dist.mean(), o.dist.mean(), a.enemyTowers.mean(), o.enemyTowers.mean(), a.t.mean(), o.t.mean()))
print("  our first-release damage by its distance: ", end="")
a = f[f.us == 1]
for lo, hi in ((0, 1000), (1000, 1150), (1150, 1300), (1300, 9999)):
    x = a[(a.dist >= lo) & (a.dist < hi)]
    print("%d-%s n=%d dmg %.2f (towers %.2f); " % (lo, hi if hi < 9999 else "", len(x), x.damage.mean(), x.enemyTowers.mean()), end="")
print()
print("  their first-release damage by its distance: ", end="")
a = f[f.us == 0]
for lo, hi in ((0, 800), (800, 1000), (1000, 1150), (1150, 1300), (1300, 9999)):
    x = a[(a.dist >= lo) & (a.dist < hi)]
    print("%d-%s n=%d dmg %.2f (towers %.2f); " % (lo, hi if hi < 9999 else "", len(x), x.damage.mean(), x.enemyTowers.mean()), end="")
print()

print("\n3b. Our K releases split by the barracks site's forwardness (fwd), from t30")
a = wk[(wk.us == 1) & (wk.t >= 30)]
for lo, hi in ((0, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 0.55), (0.55, 1)):
    x = a[(a.fwd >= lo) & (a.fwd < hi)]
    print("  us fwd %.2f-%.2f: n=%d (%.0f%%) dist %.0f dmg %.2f, barracks/rel %.2f, t median %.0f" % (lo, hi, len(x), 100 * len(x) / len(a), x.dist.mean(), x.damage.mean(), x.barracks.mean(), x.t.median()))
a = wk[(wk.us == 0) & (wk.t >= 30)]
for lo, hi in ((0, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 0.55), (0.55, 1)):
    x = a[(a.fwd >= lo) & (a.fwd < hi)]
    print("  them fwd %.2f-%.2f: n=%d (%.0f%%) dist %.0f dmg %.2f, barracks/rel %.2f" % (lo, hi, len(x), 100 * len(x) / len(a), x.dist.mean(), x.damage.mean(), x.barracks.mean()))

print("\n3c. Our releases by count of barracks released together (from t30)")
a = wk[(wk.us == 1) & (wk.t >= 30)]
for nb in (1, 2, 3):
    x = a[a.barracks == nb]
    print("  %d barracks: n=%d (%.0f%%) dmg %.2f (per barracks %.2f) dist %.0f fwd %.3f t median %.0f" % (nb, len(x), 100 * len(x) / len(a), x.damage.mean(), x.damage.mean() / nb, x.dist.mean(), x.fwd.mean(), x.t.median()))
a = wk[(wk.us == 0) & (wk.t >= 30)]
for nb in (1, 2, 3):
    x = a[a.barracks == nb]
    print("  them %d barracks: n=%d (%.0f%%) dmg %.2f (per barracks %.2f) dist %.0f" % (nb, len(x), 100 * len(x) / len(a), x.damage.mean(), x.damage.mean() / nb, x.dist.mean()))

print("\n3d. When does our second barracks appear (built events of BARRACKS-K, second per game)?")
bk = e[(e.event == "built") & (e.kind == "BARRACKS-K")].sort_values("t")
for us in (1, 0):
    b = bk[bk.us == us]
    cnt = b.groupby("gid").size()
    first = b.groupby("gid").head(1)
    second = b.groupby("gid").nth(1)
    print("  %s: barracks-K built/game %.2f; games with >=2: %.0f%%; first at t median %.0f fwd %.3f homeDist %.0f; second at t median %.0f fwd %.3f homeDist %.0f" % (
        "us  " if us else "them", len(b) / ng, 100 * (cnt >= 2).sum() / ng, first.t.median(), first.fwd.mean(), first.homeDist.median(), second.t.median(), second.fwd.mean(), second.homeDist.median()))
bl = e[(e.event == "lost") & (e.kind.str.startswith("BARRACKS"))]
print("  barracks lost/game: us %.2f (cause %s), them %.2f" % (len(bl[bl.us == 1]) / ng, bl[bl.us == 1].cause.value_counts().to_dict(), len(bl[bl.us == 0]) / ng))
bg = e[(e.event == "built") & (e.kind == "BARRACKS-G")]
print("  their giant barracks: %.2f/game, fwd %.3f" % (len(bg[bg.us == 0]) / ng, bg[bg.us == 0].fwd.mean()))

print("\n3e. Gold path: our releases per 100 gold earned vs theirs; knights trained per game by phase")
for us in (1, 0):
    b = wk[wk.us == us]
    ph = [4 * b[(b.t >= lo) & (b.t < lo + 50)].barracks.sum() / ng for lo in (0, 50, 100, 150, 200)]
    print("  %s knights by phase %s" % ("us  " if us else "them", " ".join("%.1f" % x for x in ph)))

print("\n3f. Damage per knight trained, by phase, both sides (sum of foe kd in phase / knights released in phase)")
for us in (1, 0):
    b = wk[wk.us == us]
    foe = t[t.us == 1 - us]
    s = []
    for lo in (0, 50, 100, 150, 200):
        kn = 4 * b[(b.t >= lo) & (b.t < lo + 50)].barracks.sum()
        kd = foe[(foe.t >= lo) & (foe.t < lo + 50)].kd.sum()
        s.append("%d: %.2f" % (lo, kd / max(1, kn)))
    print("  %s knights -> HP/knight %s" % ("our" if us else "their", "; ".join(s)))
