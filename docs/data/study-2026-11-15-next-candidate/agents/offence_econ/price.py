"""The price of the economy and of a knight training, rating-controlled (v17, and v16+v17 pooled).
Logit of the win on the opponent's rating plus one economy/offence measure at a time; OLS of the HP we deal on trainings."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, logit_fit, se  # noqa: E402

frames = []
for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    m = m[m.removed == 0].copy()
    ids = set(m.gid)
    t = t[t.gid.isin(ids)]
    w = w[w.gid.isin(ids)]
    e = e[e.gid.isin(ids)]
    u = t[t.us == 1]
    o = t[t.us == 0]
    m = m.set_index("gid")
    for T in (50, 75, 100, 150):
        m["inc%d" % T] = u[u.t == T].set_index("gid").income
        m["oinc%d" % T] = o[o.t == T].set_index("gid").income
    for lo, hi, nm in ((0, 100, "100"), (0, 150, "150"), (50, 150, "50_150"), (0, 250, "all")):
        m["mined" + nm] = u[(u.t >= lo) & (u.t < hi)].groupby("gid").income.sum()
        m["omined" + nm] = o[(o.t >= lo) & (o.t < hi)].groupby("gid").income.sum()
    m["kd50"] = u[u.t < 50].groupby("gid").kd.sum()
    m["dealt50"] = o[o.t < 50].groupby("gid").kd.sum()
    m["kdLate"] = u[u.t >= 50].groupby("gid").kd.sum()
    m["dealtLate"] = o[o.t >= 50].groupby("gid").kd.sum()
    k = w[(w.us == 1) & (w.type == "K")]
    m["trainLate"] = k[k.t >= 50].groupby("gid").barracks.sum()
    m["trainAll"] = k.groupby("gid").barracks.sum()
    ko = w[(w.us == 0) & (w.type == "K")]
    m["otrainLate"] = ko[ko.t >= 50].groupby("gid").barracks.sum()
    m["ogiants"] = w[(w.us == 0) & (w.type == "G")].groupby("gid").barracks.sum()
    m["oT100"] = o[o.t == 100].set_index("gid")["T"]
    m["othp100"] = o[o.t == 100].set_index("gid").thpSum
    cl = e[(e.us == 1) & (e.kind == "MINE") & (e.event == "lost") & (e.cause == "creep")]
    m["creepMines"] = cl.groupby("gid").size()
    m["creepGold"] = cl.groupby("gid").gold.sum()
    m = m.fillna({"trainLate": 0, "otrainLate": 0, "ogiants": 0, "creepMines": 0, "creepGold": 0, "trainAll": 0})
    m["ver"] = ver
    frames.append(m.reset_index())
A = pd.concat(frames, ignore_index=True)
A.to_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "games.pkl"))


def fit(d, cols, label):
    d = d.dropna(subset=cols + ["rating", "won"])
    X = np.column_stack([d.rating.values] + [d[c].values for c in cols])
    r = logit_fit(X, d.won.values.astype(float), ["rating"] + cols, l2=1e-6)
    print("  %-34s n=%3d: %s" % (label, len(d), "; ".join("%s %+.4f (se %.4f, z %+.1f)" % (k, v[0], v[1], v[0] / v[1]) for k, v in r.items() if k != "const")))


for label, d in (("v17", A[A.ver == "v17"]), ("v16+v17", A)):
    print("=" * 100)
    print(label, "games", len(d), "wins", d.won.sum())
    print("P1. Logit of the win on the opponent's rating + one measure")
    fit(d, [], "rating only")
    fit(d, ["inc100"], "our income t100")
    fit(d, ["oinc100"], "their income t100")
    fit(d, ["inc100", "oinc100"], "both incomes t100")
    fit(d, ["mined150"], "our gold mined to t150 (per gold)")
    fit(d, ["mined150", "omined150"], "both mined to t150")
    fit(d, ["kd50", "dealt50"], "HP to knights before t50, both")
    fit(d, ["kd50", "dealt50", "mined150", "omined150"], "early HP + mined")
    fit(d, ["trainLate", "otrainLate"], "barracks-trainings from t50, both")
    fit(d, ["creepGold"], "gold left in our mines lost to creeps")
    r = d[(d.race == 1) & (d.died == 0) & (d.killed == 0)]
    print("  races only (n=%d):" % len(r))
    fit(r, ["inc100", "oinc100"], "  both incomes t100")
    fit(r, ["mined150", "omined150"], "  both mined to t150")
    fit(r, ["trainLate", "otrainLate"], "  trainings from t50, both")
    fit(r, ["kd50", "dealt50"], "  early HP both")
    fit(r, ["kd50", "dealt50", "trainLate", "otrainLate"], "  early HP + trainings")
    print("P2. OLS: HP we deal from turn 50 on ~ our barracks-trainings from t50 (+ their towers and tower HP at t100), races only and all games")
    for nm, x in (("races", r), ("all", d)):
        x = x.dropna(subset=["oT100", "othp100"])
        for cols in (["trainLate"], ["trainLate", "oT100", "othp100"], ["trainLate", "oT100", "othp100", "rating"]):
            X = np.column_stack([np.ones(len(x))] + [x[c].values / (100.0 if c == "othp100" else 1.0) for c in cols])
            y = x.dealtLate.values
            coef, *_ = np.linalg.lstsq(X, y, rcond=None)
            res = y - X @ coef
            s2 = res @ res / (len(y) - X.shape[1])
            sd = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
            print("  %-6s n=%3d: %s" % (nm, len(x), "; ".join("%s %+.3f (se %.3f)" % (c, b, s) for c, b, s in zip(["const"] + cols, coef, sd))))
    print("P3. OLS in races: final margin (our HP - theirs) ~ lead at t50 + our trainings from t50 + their trainings from t50 (+ rating)")
    x = r.copy()
    x["margin"] = x.hpEnd - x.oppHpEnd
    x["lead50"] = (x.hpStart - x.kd50) - (x.hpStart - x.dealt50)
    for cols in (["lead50"], ["lead50", "trainLate", "otrainLate"], ["lead50", "trainLate", "otrainLate", "rating"], ["lead50", "minedall", "ominedall", "rating"]):
        X = np.column_stack([np.ones(len(x))] + [x[c].values for c in cols])
        y = x.margin.values
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        res = y - X @ coef
        s2 = res @ res / (len(y) - X.shape[1])
        sd = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
        print("  n=%3d R2 %.2f: %s" % (len(x), 1 - res @ res / ((y - y.mean()) @ (y - y.mean())), "; ".join("%s %+.4f (se %.4f)" % (c, b, s) for c, b, s in zip(["const"] + cols, coef, sd))))
    print("P4. Our mines lost to creeps: %.2f a game, gold left in them %.0f a game (= %.2f knight trainings); games with at least one: %.0f%%" % (
        d.creepMines.mean(), d.creepGold.mean(), d.creepGold.mean() / 80, 100 * (d.creepMines > 0).mean()))
