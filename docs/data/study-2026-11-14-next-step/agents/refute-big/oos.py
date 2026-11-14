"""Skeptic check (read-only): our first knight barracks' distance to the enemy corner vs the result, on EVERY Gold upload
v11-v16 (all share the first-barracks rule: MINES_FIRST=2, the free site nearest the queen-home midpoint).
The barracks site is read from our own stdout in the raw replay (the last BUILD .. BARRACKS-KNIGHT before the first
non-barracks BUILD that follows it), the coordinates from the MapGen port (econ_army/sites.py, verified exact).
v15/v16 are validated against the probe's built events. Out-of-sample: v11-v14 (810 games) were not used by the
designer."""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/9a709b8efab3955c/bc353a4f-2e34-46cf-b5b6-ea474edede66/scratchpad/wf/econ_army")
from sites import mapgen, W, H  # noqa: E402

WT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/.claude/worktrees/bot-strategy-next-step-043939"
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
HERE = os.path.dirname(os.path.abspath(__file__))

reg = json.load(open(WT + "/docs/data/arena-uploads.json", encoding="utf-8"))
rows = []
for u in reg["uploads"]:
    if u.get("league") != "gold" or u["label"] not in ("v11", "v12", "v13", "v14", "v15", "v16"):
        continue
    man = json.load(open(WT + "/" + u["games"], encoding="utf-8"))
    snap = json.load(open(WT + "/" + u["snapshots"], encoding="utf-8"))
    keep = {g["gameId"] for g in snap["battles"]["games"] if g["done"]}
    raw = MAIN + "/" + man["rawDirectory"]
    for g in man["games"]:
        if g["gameId"] not in keep:
            continue
        s = g["seat"]
        f = os.path.join(raw, "%d.json" % g["gameId"])
        if not os.path.exists(f):
            continue
        d = json.load(open(f, encoding="utf-8"))
        assert d["agents"][s]["codingamer"]["pseudo"] == "aabzac"
        ours = [fr["stdout"] for fr in d["frames"] if fr.get("agentId") == s and "stdout" in fr]
        site = None
        bturn = None
        first = None
        for t, out in enumerate(ours):
            q = out.split("\n")[0].split()
            if len(q) >= 3 and q[0] == "BUILD":
                if q[2] == "BARRACKS-KNIGHT":
                    if first is None:
                        first = t
                    site, bturn = int(q[1]), t
                elif first is not None:
                    break
        seed = int(d["refereeInput"].split("seed=")[1].split()[0])
        rec = dict(gid=g["gameId"], ver=u["label"], upload=u["upload"], seat=s, rating=g["opponent"]["ratingAtFetch"],
                   won=int(g["ranks"][s] < g["ranks"][1 - s]), tie=int(g["ranks"][s] == g["ranks"][1 - s]),
                   removed=int(min(g["scores"]) < 0), site=site, bturn=bturn, seed=seed, length=len(ours))
        if site is not None:
            sx, sy, sr, sg, smax = mapgen(seed)
            x, y = sx[site], sy[site]
            if s == 1:
                x, y = W - x, H - y
            rec.update(bx=x, by=y, edist=float(np.hypot(W - x, H - y)), home=float(np.hypot(x, y)),
                       fwd=float((x * W + y * H) / (W * W + H * H)))
            # lateral offset from the home-enemy diagonal
            rec["lat"] = float(abs(x * H - y * W) / np.hypot(W, H))
        rows.append(rec)
m = pd.DataFrame(rows)
m.to_pickle(os.path.join(HERE, "oos.pkl"))
print("games read", len(m), "by version", m.groupby("ver").size().to_dict(), "no barracks found", int(m.site.isna().sum()))

# validation against the probe for v15/v16
PROBE = {"v16": MAIN + "/replays/study/gold-v16-2026-11-14/probe", "v15": MAIN + "/replays/study/gold-v16-2026-11-14/probe-v15"}
ok = n = 0
for ver, pdir in PROBE.items():
    e = pd.read_csv(pdir + "/events.csv", usecols=["gid", "us", "t", "event", "kind", "site"])
    bk = e[(e.us == 1) & (e.event == "built") & (e.kind == "BARRACKS-K")].sort_values("t").groupby("gid").head(1).set_index("gid")
    mm = m[m.ver == ver].set_index("gid")
    j = mm.join(bk[["site"]].rename(columns={"site": "psite"}), how="inner")
    n += len(j)
    ok += int((j.site == j.psite).sum())
print("validation vs probe first built BARRACKS-K site: %d / %d match" % (ok, n))


def logit(X, y):
    X = np.column_stack([np.ones(len(y)), X])
    b = np.zeros(X.shape[1])
    for _ in range(80):
        p = 1 / (1 + np.exp(-X @ b))
        Hm = X.T @ (X * (p * (1 - p))[:, None])
        st = np.linalg.solve(Hm, X.T @ (y - p))
        b += st
        if abs(st).max() < 1e-10:
            break
    return b, np.sqrt(np.diag(np.linalg.inv(Hm)))


d = m[(m.removed == 0) & m.edist.notna()].copy()
d["e100"] = d.edist / 100
print("\nfirst-barracks edist by version (mean, sd):")
print(d.groupby("ver").agg(n=("won", "size"), won=("won", "mean"), rating=("rating", "mean"), edist=("edist", "mean"), sd=("edist", "std"),
                           home=("home", "mean"), lat=("lat", "mean"), bturn=("bturn", "median")).round(3).to_string())
print("\nlogit won ~ rating + edist/100 (per 100 farther):")
for nm, dd in [("v11", d[d.ver == "v11"]), ("v12", d[d.ver == "v12"]), ("v13", d[d.ver == "v13"]), ("v14", d[d.ver == "v14"]),
               ("v15", d[d.ver == "v15"]), ("v16", d[d.ver == "v16"]),
               ("v11-v14 (out of sample)", d[d.ver.isin(["v11", "v12", "v13", "v14"])]),
               ("v12-v14 (out of sample)", d[d.ver.isin(["v12", "v13", "v14"])]),
               ("v15+v16 (designer's sample)", d[d.ver.isin(["v15", "v16"])]),
               ("v11-v16 all", d)]:
    b, se = logit(np.column_stack([dd.rating, dd.e100]), dd.won.values.astype(float))
    print("  %-28s n=%4d  e100 %+.3f (se %.3f, z %+.2f)" % (nm, len(dd), b[2], se[2], b[2] / se[2]))

# version fixed effects in the pooled fit
vers = sorted(d.ver.unique())
X = np.column_stack([d.rating, d.e100] + [(d.ver == v).astype(float) for v in vers[1:]])
b, se = logit(X, d.won.values.astype(float))
print("  v11-v16 with version dummies: e100 %+.3f (se %.3f)" % (b[2], se[2]))

# quartiles in the out-of-sample set
oos = d[d.ver.isin(["v11", "v12", "v13", "v14"])].copy()
oos["q"] = pd.qcut(oos.edist, 4)
print("\nout-of-sample quartiles:")
print(oos.groupby("q", observed=True).agg(n=("won", "size"), rating=("rating", "mean"), won=("won", "mean")).round(3).to_string())
# same cut points as the designer's v15+v16 quartiles
cuts = [0, 1627.067, 1676.057, 1740.227, 9999]
for nm, dd in (("v11-v14", oos), ("v15+v16", d[d.ver.isin(["v15", "v16"])])):
    dd = dd.copy()
    dd["qq"] = pd.cut(dd.edist, cuts)
    print(nm, "by the designer's cut points:")
    print(dd.groupby("qq", observed=True).agg(n=("won", "size"), rating=("rating", "mean"), won=("won", "mean")).round(3).to_string())
