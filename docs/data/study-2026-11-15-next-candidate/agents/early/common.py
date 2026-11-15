"""Common loader for the 'early' reader: v17 (and v16) Gold probe files + manifests -> per-game feature rows (pandas).
Read-only on the repository and the main checkout; caches a pickle in this scratch directory."""
import json
import math
import os
import pickle
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
WT = MAIN + "/.claude/worktrees/next-bot-strategy-candidate-f6620f"
STUDY = MAIN + "/replays/study/gold-v17-2026-11-14"
MANIFESTS = {"v17": ["arena-6882833-games-2026-11-14.json", "arena-6882862-games-2026-11-14.json", "arena-6882887-games-2026-11-14.json"],
             "v16": ["arena-6881398-games-2026-11-14.json", "arena-6881967-games-2026-11-14.json", "arena-6882053-games-2026-11-14.json"]}
PROBE = {"v17": STUDY + "/probe-v17", "v16": STUDY + "/probe-v16"}
W, H = 1920, 1000


def meta(name):
    out = {}
    for up, mf in enumerate(MANIFESTS[name], 1):
        m = json.load(open(os.path.join(WT, "docs", "data", mf), encoding="utf-8"))
        for g in m["games"]:
            seat = g["seat"]
            out[g["gameId"]] = {"rating": g["opponent"]["ratingAtFetch"], "opp": g["opponent"]["pseudo"], "seat": seat,
                                "won": int(g["ranks"][seat] < g["ranks"][1 - seat]), "tie": int(g["ranks"][0] == g["ranks"][1]),
                                "score": g["scores"][seat], "oppScore": g["scores"][1 - seat], "seed": int(g["seed"]), "upload": up, "version": name}
    return out


def raw(name):
    p = os.path.join(HERE, "raw-%s.pkl" % name)
    if os.path.exists(p):
        return pickle.load(open(p, "rb"))
    d = PROBE[name]
    t = pd.read_csv(d + "/turns.csv")
    e = pd.read_csv(d + "/events.csv")
    w = pd.read_csv(d + "/waves.csv")
    pickle.dump((t, e, w), open(p, "wb"))
    return t, e, w


def logit_fit(X, y, names=None, ridge=0.0):
    """IRLS logistic regression; X without intercept (added). Returns coef, se, names."""
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    n = len(y)
    A = np.hstack([np.ones((n, 1)), X])
    b = np.zeros(A.shape[1])
    for _ in range(100):
        eta = A @ b
        p = 1 / (1 + np.exp(-eta))
        Wt = p * (1 - p)
        Hm = A.T @ (A * Wt[:, None]) + ridge * np.eye(A.shape[1])
        g = A.T @ (y - p) - ridge * b
        step = np.linalg.solve(Hm, g)
        b = b + step
        if np.max(np.abs(step)) < 1e-10:
            break
    eta = A @ b
    p = 1 / (1 + np.exp(-eta))
    Wt = p * (1 - p)
    cov = np.linalg.inv(A.T @ (A * Wt[:, None]))
    se = np.sqrt(np.diag(cov))
    ll = float(np.sum(y * np.log(np.clip(p, 1e-12, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-12, 1))))
    return b, se, (["const"] + list(names or range(X.shape[1]))), ll


def ols(X, y, names=None):
    """OLS with intercept, HC1 robust SE. Returns coef, se, names, R2."""
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    n = len(y)
    A = np.hstack([np.ones((n, 1)), X])
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = y - A @ b
    XtXi = np.linalg.pinv(A.T @ A)
    meat = A.T @ (A * (res ** 2)[:, None])
    cov = XtXi @ meat @ XtXi * n / max(1, n - A.shape[1])
    se = np.sqrt(np.diag(cov))
    r2 = 1 - float(res @ res) / float(((y - y.mean()) ** 2).sum())
    return b, se, (["const"] + list(names or range(X.shape[1]))), r2


def show(b, se, names, digits=3):
    for nm, c, s in zip(names, b, se):
        print("  %-28s %+.*f  se %.*f  z %+.2f" % (nm, digits, c, digits, s, c / s if s > 0 else float("nan")))


def boot_ci(vals, stat=np.mean, n=2000, seed=1):
    rnd = np.random.default_rng(seed)
    vals = np.asarray(vals, float)
    xs = np.sort([stat(vals[rnd.integers(0, len(vals), len(vals))]) for _ in range(n)])
    return xs[int(0.025 * n)], xs[int(0.975 * n)]


def boot_diff(a, b, stat=np.mean, n=2000, seed=1):
    rnd = np.random.default_rng(seed)
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    xs = np.sort([stat(b[rnd.integers(0, len(b), len(b))]) - stat(a[rnd.integers(0, len(a), len(a))]) for _ in range(n)])
    return xs[int(0.025 * n)], xs[int(0.975 * n)]


def se_mean(x):
    x = np.asarray(x, float)
    return x.std(ddof=1) / math.sqrt(len(x)) if len(x) > 1 else float("nan")


def ms(x):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return "-"
    return "%.2f +- %.2f" % (x.mean(), se_mean(x) if len(x) > 1 else float("nan"))
