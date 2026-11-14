"""Designer spot check (read-only): our first knight barracks' distance to the enemy corner vs results, v15+v16 Gold
placement games. Independent of the readers' scripts except the manifest/placement file list."""
import json
import os

import numpy as np
import pandas as pd

WT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/.claude/worktrees/bot-strategy-next-step-043939"
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
PROBE = {"v16": MAIN + "/replays/study/gold-v16-2026-11-14/probe", "v15": MAIN + "/replays/study/gold-v16-2026-11-14/probe-v15"}
AG = {"v15": ["6871160", "6871202", "6873629"], "v16": ["6881398", "6881967", "6882053"]}
DATE = {"v15": "2026-11-11", "v16": "2026-11-14"}


def meta(ver):
    rows = []
    for a in AG[ver]:
        p = json.load(open(f"{WT}/docs/data/arena-{a}-placement-{DATE[ver]}.json", encoding="utf-8"))
        keep = {g["gameId"] for g in p["battles"]["games"] if g["done"]}
        m = json.load(open(f"{WT}/docs/data/arena-{a}-games-{DATE[ver]}.json", encoding="utf-8"))
        for g in m["games"]:
            if g["gameId"] not in keep:
                continue
            s = g["seat"]
            rows.append(dict(gid=g["gameId"], ver=ver, rating=g["opponent"]["ratingAtFetch"], seat=s,
                             won=int(g["ranks"][s] < g["ranks"][1 - s]), removed=int(min(g["scores"]) < 0)))
    return pd.DataFrame(rows)


def logit(X, y):
    X = np.column_stack([np.ones(len(y)), X])
    b = np.zeros(X.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-X @ b))
        H = X.T @ (X * (p * (1 - p))[:, None])
        st = np.linalg.solve(H, X.T @ (y - p))
        b += st
        if abs(st).max() < 1e-10:
            break
    return b, np.sqrt(np.diag(np.linalg.inv(H)))


frames = []
for ver in ("v15", "v16"):
    m = meta(ver)
    ids = set(m.gid)
    e = pd.read_csv(PROBE[ver] + "/events.csv")
    e = e[e.gid.isin(ids)]
    w = pd.read_csv(PROBE[ver] + "/waves.csv")
    w = w[w.gid.isin(ids)]
    t = pd.read_csv(PROBE[ver] + "/turns.csv", usecols=["gid", "us", "t", "hp", "hpAfter", "kd", "T"])
    t = t[t.gid.isin(ids)]
    m = m.set_index("gid")
    bk = e[(e.event == "built") & (e.kind == "BARRACKS-K")].sort_values("t").groupby(["gid", "us"]).head(1)
    for us, nm in ((1, "b"), (0, "ob")):
        f = bk[bk.us == us].set_index("gid")
        ex = np.where(f.seat == 0, 1920, 0)
        ey = np.where(f.seat == 0, 1000, 0)
        m[nm + "edist"] = pd.Series(np.hypot(f.x - ex, f.y - ey), index=f.index)
        m[nm + "fwd"] = f.fwd
        m[nm + "t"] = f.t
        m[nm + "home"] = f.homeDist
    k = w[w.type == "K"].sort_values("t")
    f1 = k.groupby(["gid", "us"]).head(1)
    for us, nm in ((1, "r"), (0, "or")):
        f = f1[f1.us == us].set_index("gid")
        m[nm + "t"] = f.t
        m[nm + "dist"] = f.dist
        m[nm + "dmg"] = f.damage
    # knight damage taken by each queen before t50 / after
    for us, nm in ((1, "taken"), (0, "dealt")):
        tt = t[t.us == us]
        m[nm + "50"] = tt[tt.t < 50].groupby("gid").kd.sum()
        m[nm + "L"] = tt[tt.t >= 50].groupby("gid").kd.sum()
    # turn our 2nd tower stands
    tu = t[(t.us == 1) & (t["T"] >= 2)].groupby("gid").t.min()
    m["t2tower"] = tu
    # barracks lost
    lost = e[(e.us == 1) & (e.kind == "BARRACKS-K") & (e.event != "built")]
    m["bkLost"] = lost.groupby("gid").size()
    m["bkLost"] = m["bkLost"].fillna(0)
    frames.append(m.reset_index())
m = pd.concat(frames, ignore_index=True)
m = m[m.removed == 0]
print("games", len(m), "won", m.won.mean().round(3))
print("events kinds of our barracks non-built:")
print("our first BK: edist mean %.0f sd %.0f q10 %.0f q90 %.0f fwd %.3f home %.0f turn med %.0f" % (
    m.bedist.mean(), m.bedist.std(), m.bedist.quantile(.1), m.bedist.quantile(.9), m.bfwd.mean(), m.bhome.mean(), m.bt.median()))
print("opp first BK: edist mean %.0f sd %.0f fwd %.3f (median %.3f) home %.0f turn med %.0f; fwd>=0.30 share %.2f" % (
    m.obedist.mean(), m.obedist.std(), m.obfwd.mean(), m.obfwd.median(), m.obhome.mean(), m.obt.median(), (m.obfwd >= 0.30).mean()))
print("our fwd>=0.30 share %.3f, max fwd %.3f" % ((m.bfwd >= 0.30).mean(), m.bfwd.max()))
print("first release: ours t %.1f dist %.0f dmg %.1f | theirs t %.1f dist %.0f dmg %.1f" % (
    m.rt.mean(), m.rdist.mean(), m.rdmg.mean(), m.ort.mean(), m.ordist.mean(), m.ordmg.mean()))
m["band"] = pd.qcut(m.bedist, 4)
print(m.groupby("band", observed=True).agg(n=("won", "size"), rating=("rating", "mean"), won=("won", "mean"), rdist=("rdist", "mean"),
                                           rdmg=("rdmg", "mean"), dealt50=("dealt50", "mean"), dealtL=("dealtL", "mean"),
                                           taken50=("taken50", "mean"), takenL=("takenL", "mean"), t2=("t2tower", "mean"),
                                           bkLost=("bkLost", "mean")).round(2).to_string())
d = m.dropna(subset=["bedist", "obedist", "rating"])
b, se = logit(np.column_stack([d.rating, d.bedist / 100]), d.won.values.astype(float))
print("logit won ~ rating + bedist/100: rating %+.3f (%.3f), bedist100 %+.3f (%.3f), n=%d" % (b[1], se[1], b[2], se[2], len(d)))
b, se = logit(np.column_stack([d.rating, d.bedist / 100, d.obedist / 100]), d.won.values.astype(float))
print("  + obedist/100: bedist100 %+.3f (%.3f), obedist100 %+.3f (%.3f)" % (b[2], se[2], b[3], se[3]))
for ver in ("v15", "v16"):
    dd = d[d.ver == ver]
    b, se = logit(np.column_stack([dd.rating, dd.bedist / 100]), dd.won.values.astype(float))
    print("  %s: bedist100 %+.3f (%.3f) n=%d" % (ver, b[2], se[2], len(dd)))
# OLS of mechanisms
for y in ("rdist", "rdmg", "dealt50", "dealtL", "taken50", "takenL", "t2tower"):
    dd = d.dropna(subset=[y])
    X = np.column_stack([np.ones(len(dd)), dd.bedist / 100, dd.rating])
    c, *_ = np.linalg.lstsq(X, dd[y].values, rcond=None)
    r = dd[y].values - X @ c
    s2 = r @ r / (len(dd) - 3)
    sv = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    print("OLS %-8s per 100 farther %+.2f (se %.2f)" % (y, c[1], sv[1]))
# opp first BK fwd vs our first-wave cost
m["oband"] = pd.cut(m.obfwd, [0, .25, .30, .35, .40, 1])
print(m.groupby("oband", observed=True).agg(n=("won", "size"), rating=("rating", "mean"), won=("won", "mean"), ordist=("ordist", "mean"),
                                            ordmg=("ordmg", "mean"), taken50=("taken50", "mean"), oedist=("obedist", "mean")).round(2).to_string())
m.to_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m.pkl"))
