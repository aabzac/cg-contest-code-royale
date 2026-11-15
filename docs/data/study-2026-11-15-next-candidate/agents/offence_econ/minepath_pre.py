"""Are our late mines taken by creeps because they lie on the knights' way to our queen? For each own mine built from turn 50
(v16+v17): the distance from its site to the straight segment from each enemy knight barracks standing then to where our queen
stands afterwards (her mean position over turns +5..+40), the smallest over the barracks; whether a creep took it within 40 turns."""
import os
import sys
import math

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import boot_mean, logit_fit  # noqa: E402
from close import prep  # noqa: E402


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 == 0:
        return math.hypot(px - ax, py - ay), 0.0
    k = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return math.hypot(px - (ax + k * dx), py - (ay + k * dy)), k


rows = []
for ver in ("v17", "v16"):
    m, t, e, w = prep(ver)
    U = {g: x.set_index("t") for g, x in t[t.us == 1].groupby("gid")}
    EB = {}
    for g, x in e[(e.us == 0) & (e.kind == "BARRACKS-K")].sort_values("t").groupby("gid"):
        lst = []
        for r in x.itertuples():
            if r.event == "built":
                lst.append({"site": r.site, "x": r.x, "y": r.y, "from": r.t, "to": 999})
            else:
                for b in lst:
                    if b["site"] == r.site and b["to"] == 999:
                        b["to"] = r.t
        EB[g] = lst
    mm = e[(e.us == 1) & (e.kind == "MINE")].sort_values(["gid", "site", "t"])
    for (g, s), x in mm.groupby(["gid", "site"]):
        b = None
        ev = list(x.itertuples())
        for i, r in enumerate(ev):
            if r.event != "built" or r.t < 50:
                continue
            nxt = ev[i + 1] if i + 1 < len(ev) else None
            u = U[g]
            T = int(u.index.max())
            if T < r.t + 20:
                continue
            after = u[(u.index >= r.t - 30) & (u.index <= r.t - 8)]
            qx, qy = after.qx.mean(), after.qy.mean()
            live = [bb for bb in EB.get(g, []) if bb["from"] <= r.t + 20 and bb["to"] >= r.t]
            if not live:
                continue
            best = min(seg_dist(r.x, r.y, bb["x"], bb["y"], qx, qy) for bb in live)
            taken = nxt is not None and nxt.event == "lost" and nxt.cause == "creep" and nxt.t <= r.t + 40
            rows.append({"ver": ver, "gid": g, "t": r.t, "dLine": best[0], "along": best[1], "qDist": math.hypot(r.x - qx, r.y - qy), "taken": int(taken), "covered": r.covered,
                         "homeDist": r.homeDist, "fwd": r.fwd, "eKn": 4 * len(w[(w.gid == g) & (w.us == 0) & (w.type == "K") & (w.t >= r.t - 5) & (w.t <= r.t + 35)])})
D = pd.DataFrame(rows)
D.to_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "minepath-pre.pkl"))
print("own mines built from turn 50 with 20+ turns left and an enemy knight barracks standing (v16+v17):", len(D), "| taken by a creep within 40 turns: %.1f%%" % (100 * D.taken.mean()))
print("by the distance of the site to the line enemy barracks -> where our queen then stands:")
for lo, hi in ((0, 60), (60, 120), (120, 200), (200, 300), (300, 2000)):
    x = D[(D.dLine >= lo) & (D.dLine < hi)]
    mu, a, b = boot_mean(x.taken.values)
    print("  %4d-%4d: n=%3d (%.0f%%) taken %.0f%% (%.0f..%.0f) | mean distance to the queen's later spot %.0f, fwd %.3f" % (lo, hi, len(x), 100 * len(x) / len(D), 100 * mu, 100 * a, 100 * b, x.qDist.mean(), x.fwd.mean()))
print("by the distance to where the queen then stands:")
for lo, hi in ((0, 150), (150, 250), (250, 350), (350, 500), (500, 3000)):
    x = D[(D.qDist >= lo) & (D.qDist < hi)]
    if len(x):
        mu, a, b = boot_mean(x.taken.values)
        print("  %4d-%4d: n=%3d taken %.0f%% (%.0f..%.0f) dLine %.0f" % (lo, hi, len(x), 100 * mu, 100 * a, 100 * b, x.dLine.mean()))
print("by where along the line the site projects (0 = at the enemy barracks, 1 = at/behind our queen):")
for lo, hi in ((0, 0.5), (0.5, 0.8), (0.8, 0.999), (0.999, 1.01)):
    x = D[(D.along >= lo) & (D.along < hi)]
    if len(x):
        mu, a, b = boot_mean(x.taken.values)
        print("  %.2f-%.2f: n=%3d taken %.0f%% (%.0f..%.0f) dLine %.0f qDist %.0f" % (lo, hi, len(x), 100 * mu, 100 * a, 100 * b, x.dLine.mean(), x.qDist.mean()))
X = np.column_stack([D.dLine / 100, D.qDist / 100, D.eKn / 4, (D.along >= 0.999).astype(float)])
r = logit_fit(X, D.taken.values.astype(float), ["dLine/100", "qDist/100", "enemy releases in the window", "behind the queen"], l2=1e-6)
print("logit taken ~", "; ".join("%s %+.3f (se %.3f)" % (k, v[0], v[1]) for k, v in r.items()))
beh = D[D.along >= 0.999]
front = D[D.along < 0.999]
print("sites at or behind the queen's spot (projection past her): n=%d taken %.0f%%; in front: n=%d taken %.0f%%; in front and within 120 of the line: n=%d taken %.0f%%; in front and 200+ off the line: n=%d taken %.0f%%" % (
    len(beh), 100 * beh.taken.mean(), len(front), 100 * front.taken.mean(), (front.dLine < 120).sum(), 100 * front[front.dLine < 120].taken.mean(),
    (front.dLine >= 200).sum(), 100 * front[front.dLine >= 200].taken.mean()))
