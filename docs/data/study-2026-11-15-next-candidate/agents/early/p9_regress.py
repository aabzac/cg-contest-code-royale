"""(4) Cheap (<=2 HP) vs costly (>=10 HP) first 50 turns: what separates them; how much of kd0-49 is tied to features the
BOT controls vs the map/opponent (hierarchical R2, cross-validated), v17 alone and v16+v17 pooled."""
import os
import pickle
import sys
from collections import Counter

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, boot_ci, boot_diff, logit_fit, ols, se_mean, show, ms  # noqa: E402

f17 = pickle.load(open(os.path.join(HERE, "feat2-v17.pkl"), "rb"))
f16 = pickle.load(open(os.path.join(HERE, "feat2-v16.pkl"), "rb"))
gap17 = pickle.load(open(os.path.join(HERE, "gap-v17.pkl"), "rb")).set_index("gid")


def prep(f):
    us = f[f.us == 1].copy().set_index("gid")
    us["gap12"] = (us.eRel2 - us.eRel1).clip(upper=30).fillna(30)
    us["after"] = ((us.tower2.fillna(99) - us.c1) >= 0).astype(float)
    us["d"] = (us.tower2.fillna(99) - us.c1).clip(-12, 8)
    us["tower3c"] = us.tower3.fillna(75).clip(upper=75)
    us["c1NearTc"] = us.c1NearT.where(us.c1NearT >= 0, 400).clip(upper=400)
    us["far"] = (us.c1NearTc > 150).astype(float)
    us["t2minusT1"] = (us.tower2 - us.tower1).clip(upper=20)
    us["stack2"] = (us.gap12 <= 5).astype(float)
    return us


u17 = prep(f17)
u16 = prep(f16)
u17["v17"] = 1.0
u16["v17"] = 0.0
pool = pd.concat([u17, u16])

# ---- cheap vs costly
for label, us in (("v17", u17), ("v16+v17", pool)):
    wc = us[us.c1 < 50]
    cheap = wc[wc.kd0_50 <= 2]
    costly = wc[wc.kd0_50 >= 10]
    mid = wc[(wc.kd0_50 > 2) & (wc.kd0_50 < 10)]
    print("== %s: games with a contact before t50: %d; cheap (<=2 HP) %d (%.0f %%), middle %d, costly (>=10 HP) %d (%.0f %%); costly games hold %.0f %% of all HP lost on turns 0-49" % (
        label, len(wc), len(cheap), 100 * len(cheap) / len(wc), len(mid), len(costly), 100 * len(costly) / len(wc), 100 * costly.kd0_50.sum() / us.kd0_50.sum()))
    print("| feature | who decides | cheap | costly | difference (95 % bootstrap) |")
    feats = [("eRel1", "opp", "their 1st release turn"), ("eRel1Dist", "opp/map", "its distance to our queen"), ("gap12", "opp", "turns between their 1st and 2nd release (cap 30)"),
             ("stack2", "opp", "2nd release within 5 turns of the 1st (share)"), ("eKn35", "opp", "knights released before t35"), ("eKn50", "opp", "knights released before t50"),
             ("rating", "opp", "opponent rating"), ("startHp", "map", "starting HP"), ("seat", "map", "our seat"), ("eBarrLat", "opp/map", "their barracks' lateral offset from the diagonal"),
             ("eBarr1Fwd", "opp/map", "their barracks forward share"), ("c1", "opp (mostly)", "first contact turn"), ("c1K500", "opp", "knights within 500 at c1"),
             ("tower1", "BOT", "turn of our 1st tower"), ("tower2", "BOT", "turn of our 2nd tower"), ("t2minusT1", "BOT", "turns from tower1 to tower2"),
             ("t1t2Dist", "BOT/map", "distance between tower1's and tower2's sites"), ("after", "BOT x opp", "2nd tower built on/after the contact (share)"),
             ("c1T", "BOT x opp", "own towers at c1"), ("tw1HpAtC1", "BOT", "tower1 HP at c1"), ("tw2HpAtC1", "BOT x opp", "tower2 HP at c1"), ("c1ThpSum", "BOT x opp", "tower HP sum at c1"),
             ("c1NearTc", "BOT", "queen to nearest own tower at c1"), ("far", "BOT", "queen > 150 from her nearest tower at c1 (share)"), ("tower3c", "BOT x opp", "turn of the 3rd tower (cap 75)"),
             ("tower1Home", "BOT/map", "tower1's distance from our corner"), ("tower2Home", "BOT/map", "tower2's distance from our corner"), ("rel1", "BOT", "our first release turn"),
             ("M25", "BOT", "our mines at t25"), ("inc25", "BOT", "our income at t25")]
    for col, who, desc in feats:
        a = cheap[col].dropna().values.astype(float)
        b = costly[col].dropna().values.astype(float)
        lo, hi = boot_diff(a, b)
        star = "*" if lo > 0 or hi < 0 else ""
        print("| %s (%s) | %s | %.2f | %.2f | %+.2f (%+.2f..%+.2f)%s |" % (desc, col, who, a.mean(), b.mean(), b.mean() - a.mean(), lo, hi, star))
    print()

# ---- hierarchical R2
GIVEN = ["c1", "eRel1", "eRel1Dist", "gap12", "eKn35", "eKn50", "rating", "startHp", "seat", "eBarrLat", "eBarr1Fwd", "c1K500"]
GIVEN_NOC1 = [c for c in GIVEN if c not in ("c1", "c1K500")]
CTRL = ["tower1", "t2minusT1", "after", "tw1HpAtC1", "tw2HpAtC1", "c1NearTc", "tower3c", "t1t2Dist"]
CTRL_MIN = ["after"]


def r2cv(X, y, k=10, seed=1):
    rnd = np.random.default_rng(seed)
    idx = rnd.permutation(len(y))
    folds = np.array_split(idx, k)
    pred = np.zeros(len(y))
    for fo in folds:
        tr = np.setdiff1d(idx, fo)
        A = np.hstack([np.ones((len(tr), 1)), X[tr]])
        b = np.linalg.lstsq(A, y[tr], rcond=None)[0]
        pred[fo] = np.hstack([np.ones((len(fo), 1)), X[fo]]) @ b
    return 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()


def r2(X, y):
    A = np.hstack([np.ones((len(y), 1)), X])
    b = np.linalg.lstsq(A, y, rcond=None)[0]
    res = y - A @ b
    return 1 - (res @ res) / ((y - y.mean()) ** 2).sum()


for label, us, extra in (("v17", u17, []), ("v16+v17", pool, ["v17"])):
    wc = us[us.c1 < 50].dropna(subset=GIVEN + CTRL)
    y = wc.kd0_50.values.astype(float)
    print("== %s: kd0-49 on %d games with a contact before t50 (mean %.2f, SD %.2f)" % (label, len(wc), y.mean(), y.std()))
    sets = {"given (opponent/map, incl. the contact turn)": GIVEN + extra, "given without the contact turn": GIVEN_NOC1 + extra, "controllable": CTRL + extra,
            "given + 'second tower on/after the contact'": GIVEN + CTRL_MIN + extra, "given + controllable": GIVEN + CTRL + extra, "'second tower on/after the contact' alone": CTRL_MIN + extra}
    res = {}
    for k, cols in sets.items():
        X = wc[cols].values.astype(float)
        res[k] = (r2(X, y), np.mean([r2cv(X, y, seed=s) for s in range(1, 6)]))
        print("  R2 %-55s in-sample %.3f, 10-fold CV %.3f (%d features)" % (k, res[k][0], res[k][1], len(cols)))
    g, c, gc = res["given (opponent/map, incl. the contact turn)"], res["controllable"], res["given + controllable"]
    print("  share tied to controllable features: unique (added over the given) %.3f in-sample / %.3f CV; alone %.3f / %.3f; Shapley midpoint %.3f / %.3f of the variance;"
          " as a share of the explained variance %.0f %% (CV)" % (gc[0] - g[0], gc[1] - g[1], c[0], c[1], 0.5 * ((gc[0] - g[0]) + c[0]), 0.5 * ((gc[1] - g[1]) + c[1]),
                                                             100 * 0.5 * ((gc[1] - g[1]) + c[1]) / gc[1]))
    # bootstrap the unique share
    rnd = np.random.default_rng(1)
    Xg = wc[GIVEN + extra].values.astype(float)
    Xgc = wc[GIVEN + CTRL + extra].values.astype(float)
    Xc = wc[CTRL + extra].values.astype(float)
    bs = []
    for _ in range(500):
        i = rnd.integers(0, len(y), len(y))
        bs.append((r2(Xgc[i], y[i]) - r2(Xg[i], y[i]), r2(Xc[i], y[i])))
    bs = np.array(bs)
    print("  bootstrap 95 %%: unique %.3f..%.3f; alone %.3f..%.3f" % (np.percentile(bs[:, 0], 2.5), np.percentile(bs[:, 0], 97.5), np.percentile(bs[:, 1], 2.5), np.percentile(bs[:, 1], 97.5)))
    # the full model's coefficients
    cols = GIVEN + CTRL + extra
    b, se, names, rr = ols(wc[cols].values, y, cols)
    print("  full model (HC1 SE), R2 %.3f:" % rr)
    for nm, cc, s in zip(names, b, se):
        sd = wc[nm].std() if nm in wc else float("nan")
        print("    %-12s %+8.3f +- %.3f  (z %+.1f; per SD %+.2f HP)" % (nm, cc, s, cc / s if s > 0 else 0, cc * sd if sd == sd else float("nan")))
    # HP "associated" with each controllable decision: coefficient x (mean - best plausible level) with the share of games
    print("  HP associated with controllable states (full-model coefficient x prevalence):")
    b_ = dict(zip(names, b))
    s_ = dict(zip(names, se))
    print("    second tower on/after the contact: %+.2f +- %.2f HP a game where it happens x %.0f %% of the games with a contact = %.2f HP a game over all %d games" % (
        b_["after"], s_["after"], 100 * wc.after.mean(), b_["after"] * wc.after.mean() * len(wc) / len(us), len(us)))
    print("    queen's distance to her nearest tower at the contact: %+.3f +- %.3f per unit; mean %.0f vs touching (95): %.2f HP a game" % (b_["c1NearTc"], s_["c1NearTc"], wc.c1NearTc.mean(),
                                                                                                                             b_["c1NearTc"] * (wc.c1NearTc.mean() - 95)))
    print("    tower2 HP at the contact: %+.4f +- %.4f per HP; mean %.0f" % (b_["tw2HpAtC1"], s_["tw2HpAtC1"], wc.tw2HpAtC1.mean()))
    print("    tower1 HP at the contact: %+.4f +- %.4f per HP; mean %.0f" % (b_["tw1HpAtC1"], s_["tw1HpAtC1"], wc.tw1HpAtC1.mean()))
    print("    third tower's turn: %+.3f +- %.3f per turn; mean %.1f" % (b_["tower3c"], s_["tower3c"], wc.tower3c.mean()))
    print("    tower1's turn: %+.3f +- %.3f per turn; mean %.1f" % (b_["tower1"], s_["tower1"], wc.tower1.mean()))
    print("    turns tower1 -> tower2: %+.3f +- %.3f per turn; mean %.1f" % (b_["t2minusT1"], s_["t2minusT1"], wc.t2minusT1.mean()))
    print()

# ---- confound checks for 'after': geometry and rating strata
print("== confound checks for 'second tower on/after the contact' (v16+v17 pooled, games with a contact before t50)")
wc = pool[pool.c1 < 50].dropna(subset=["tower2", "eBarrLat", "eRel1Dist"])
for label, col, cuts in (("their barracks' lateral offset", "eBarrLat", (0, 150, 300, 9999)), ("opponent rating", "rating", (-99, 20, 22, 99)), ("their release distance", "eRel1Dist", (0, 900, 1100, 9999)),
                         ("first contact turn", "c1", (0, 23, 26, 29, 99)), ("their knights before t35", "eKn35", (0, 5, 9, 99)), ("start HP", "startHp", (0, 50, 70, 999))):
    out = []
    for lo, hi in zip(cuts[:-1], cuts[1:]):
        g = wc[(wc[col] >= lo) & (wc[col] < hi)]
        a = g[g.after == 0].kd0_50
        b = g[g.after == 1].kd0_50
        if len(a) > 5 and len(b) > 5:
            out.append("[%g,%g): before %.1f (n %d), on/after %.1f (n %d), diff %+.1f +- %.1f" % (lo, hi, a.mean(), len(a), b.mean(), len(b), b.mean() - a.mean(), np.hypot(se_mean(a), se_mean(b))))
    print("  by %s: %s" % (label, "; ".join(out)))
