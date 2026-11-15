"""Shared loader: v17 and v16 Gold placement games (270 each) from ArenaProbe csv files + manifests. Read-only."""
import json
import os
import pickle

import numpy as np
import pandas as pd

WT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/.claude/worktrees/next-bot-strategy-candidate-f6620f"
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = {"v17": MAIN + "/replays/study/gold-v17-2026-11-14/probe-v17", "v16": MAIN + "/replays/study/gold-v17-2026-11-14/probe-v16"}
AGENTS = {"v17": ["6882833", "6882862", "6882887"], "v16": ["6881398", "6881967", "6882053"]}


def meta(ver):
    rows = []
    for up, a in enumerate(AGENTS[ver], 1):
        m = json.load(open(os.path.join(WT, "docs", "data", "arena-%s-games-2026-11-14.json" % a), encoding="utf-8"))
        for g in m["games"]:
            s = g["seat"]
            rows.append({"gid": g["gameId"], "ver": ver, "upload": up, "rating": g["opponent"]["ratingAtFetch"], "opp": g["opponent"]["pseudo"],
                         "oseat": s, "won": int(g["ranks"][s] < g["ranks"][1 - s]), "tie": int(g["ranks"][s] == g["ranks"][1 - s]),
                         "removed": int(min(g["scores"]) < 0), "score": g["scores"][s], "oscore": g["scores"][1 - s], "seed": g["seed"]})
    return pd.DataFrame(rows)


def load(ver):
    cache = os.path.join(HERE, "cache-%s.pkl" % ver)
    if os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    d = PROBE[ver]
    m = meta(ver)
    ids = set(m.gid)
    t = pd.read_csv(d + "/turns.csv")
    t = t[t.gid.isin(ids)].copy()
    e = pd.read_csv(d + "/events.csv")
    e = e[e.gid.isin(ids)].copy()
    w = pd.read_csv(d + "/waves.csv")
    w = w[w.gid.isin(ids)].copy()
    for df in (t, e, w):
        df["ver"] = ver
    last = t.sort_values("t").groupby(["gid", "us"]).tail(1).set_index(["gid", "us"])
    length = t[t.us == 1].groupby("gid").t.max() + 1
    m = m.set_index("gid")
    m["length"] = length
    m["race"] = (m.length >= 250).astype(int)
    m["died"] = (last.xs(1, level="us").hpAfter <= 0).astype(int)
    m["killed"] = (last.xs(0, level="us").hpAfter <= 0).astype(int)
    m["hpEnd"] = last.xs(1, level="us").hpAfter
    m["oppHpEnd"] = last.xs(0, level="us").hpAfter
    first = t[t.t == 0].set_index(["gid", "us"])
    m["hpStart"] = first.xs(1, level="us").hp
    out = (m.reset_index(), t, e, w)
    pickle.dump(out, open(cache, "wb"))
    return out


def boot_mean(x, n=2000, seed=1):
    x = np.asarray(x, dtype=float)
    if len(x) == 0:
        return (float("nan"),) * 3
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n, len(x)))
    ms = x[idx].mean(axis=1)
    return x.mean(), np.percentile(ms, 2.5), np.percentile(ms, 97.5)


def se(x):
    x = np.asarray(x, dtype=float)
    return x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")


def logit_fit(X, y, names, l2=0.0):
    X = np.column_stack([np.ones(len(y)), X])
    b = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ b))
        W = p * (1 - p)
        H = X.T @ (X * W[:, None]) + l2 * np.eye(X.shape[1])
        g = X.T @ (y - p) - l2 * b
        step = np.linalg.solve(H, g)
        b += step
        if np.abs(step).max() < 1e-9:
            break
    cov = np.linalg.inv(H)
    s = np.sqrt(np.diag(cov))
    return dict(zip(["const"] + names, zip(b, s)))
