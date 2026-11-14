"""Shared loader: v15 and v16 Gold placement games (270 each) from ArenaProbe csv files + manifests.
Read-only on the repository. Run from anywhere; paths are absolute."""
import json
import os

import numpy as np
import pandas as pd

WT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/.claude/worktrees/bot-strategy-next-step-043939"
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
PROBE = {"v16": MAIN + "/replays/study/gold-v16-2026-11-14/probe", "v15": MAIN + "/replays/study/gold-v16-2026-11-14/probe-v15"}
AGENTS = {"v15": [("arena-6871160-games-2026-11-11.json", "arena-6871160-placement-2026-11-11.json"),
                  ("arena-6871202-games-2026-11-11.json", "arena-6871202-placement-2026-11-11.json"),
                  ("arena-6873629-games-2026-11-11.json", "arena-6873629-placement-2026-11-11.json")],
          "v16": [("arena-6881398-games-2026-11-14.json", "arena-6881398-placement-2026-11-14.json"),
                  ("arena-6881967-games-2026-11-14.json", "arena-6881967-placement-2026-11-14.json"),
                  ("arena-6882053-games-2026-11-14.json", "arena-6882053-placement-2026-11-14.json")]}


def meta(ver):
    rows = []
    for up, (man, snap) in enumerate(AGENTS[ver], 1):
        p = json.load(open(os.path.join(WT, "docs", "data", snap), encoding="utf-8"))
        keep = {g["gameId"] for g in p["battles"]["games"] if g["done"]}
        m = json.load(open(os.path.join(WT, "docs", "data", man), encoding="utf-8"))
        for g in m["games"]:
            if g["gameId"] not in keep:
                continue
            s = g["seat"]
            rows.append({"gid": g["gameId"], "ver": ver, "upload": up, "rating": g["opponent"]["ratingAtFetch"], "opp": g["opponent"]["pseudo"],
                         "oseat": s, "won": int(g["ranks"][s] < g["ranks"][1 - s]), "tie": int(g["ranks"][s] == g["ranks"][1 - s]),
                         "removed": int(min(g["scores"]) < 0)})
    return pd.DataFrame(rows)


def load(ver):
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
    # per-game outcomes from the trace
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
    return m.reset_index(), t, e, w


def load_all():
    out = [load(v) for v in ("v15", "v16")]
    m = pd.concat([o[0] for o in out], ignore_index=True)
    t = pd.concat([o[1] for o in out], ignore_index=True)
    e = pd.concat([o[2] for o in out], ignore_index=True)
    w = pd.concat([o[3] for o in out], ignore_index=True)
    return m, t, e, w


def logit_fit(X, y, names, l2=0.0):
    """Plain Newton logistic regression; returns coef, se."""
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
    se = np.sqrt(np.diag(cov))
    return dict(zip(["const"] + names, zip(b, se)))
