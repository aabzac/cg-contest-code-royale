"""Natural experiment: our first knight barracks' site distance to the enemy corner is set by the map (our rule picks the
free site nearest the midpoint of the queen and home after two mines). Does it move release distance, damage, wins?"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load_all, logit_fit  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
m = pd.read_pickle(os.path.join(HERE, "features.pkl"))
_, t, e, w = load_all()
bk = e[(e.event == "built") & (e.kind == "BARRACKS-K")].sort_values("t")
first = bk.groupby(["gid", "us"]).head(1)
for us, nm in ((1, "b1"), (0, "ob1")):
    f = first[first.us == us].set_index("gid")
    # enemy corner: owner seat 0 -> home (0,0), enemy (1920,1000)
    ex = np.where(f.seat == 0, 1920, 0)
    ey = np.where(f.seat == 0, 1000, 0)
    f = f.assign(edist=np.hypot(f.x - ex, f.y - ey))
    m[nm + "edist"] = m.gid.map(f.edist)
    m[nm + "fwd"] = m.gid.map(f.fwd)
    m[nm + "t"] = m.gid.map(f.t)
    m[nm + "home"] = m.gid.map(f.homeDist)
wk = w[w.type == "K"]
for us, nm in ((1, "kn"), (0, "okn")):
    b = wk[wk.us == us]
    m[nm] = m.gid.map(4 * b.groupby("gid").barracks.sum()).fillna(0)
    m[nm + "L"] = m.gid.map(4 * b[b.t >= 50].groupby("gid").barracks.sum()).fillna(0)
    single = b[(b.barracks == 1) & (b.t >= 30) & (b.t < 120)]
    m[nm + "sdist"] = m.gid.map(single.groupby("gid").dist.mean())
    m[nm + "sdmg"] = m.gid.map(single.groupby("gid").damage.mean())
print("our first barracks: site distance to the enemy corner: mean %.0f sd %.0f, q10 %.0f q90 %.0f; turn median %.0f; fwd %.3f" % (
    m.b1edist.mean(), m.b1edist.std(), m.b1edist.quantile(.1), m.b1edist.quantile(.9), m.b1t.median(), m.b1fwd.mean()))
print("their first barracks: site distance to our corner: mean %.0f sd %.0f; turn median %.0f; fwd %.3f" % (m.ob1edist.mean(), m.ob1edist.std(), m.ob1t.median(), m.ob1fwd.mean()))
m["band"] = pd.qcut(m.b1edist, 4)
print("\nBy quartile of our first barracks' distance to the enemy corner (map geometry):")
g = m.groupby("band", observed=True)
print(g.agg(n=("won", "size"), rating=("rating", "mean"), won=("won", "mean"), rel1dist=("rel1dist", "mean"), rel1dmg=("rel1dmg", "mean"),
            sdist=("knsdist", "mean"), sdmg=("knsdmg", "mean"), dealt50=("kdDealt50", "mean"), dealtL=("kdDealtL", "mean"), taken50=("kdTaken50", "mean"),
            takenL=("kdTakenL", "mean"), kn=("kn", "mean"), killed=("killed", "mean"), died=("died", "mean"), inc100=("inc100", "mean")).round(2).to_string())

print("\nOLS per 100 units of our first barracks' distance to the enemy corner (controls: rating, opponent first barracks distance to our corner):")
d = m[["b1edist", "ob1edist", "rating", "rel1dmg", "kdDealt50", "kdDealtL", "kdTaken50", "kdTakenL", "won", "knsdist", "knsdmg"]].dropna()
for y in ("knsdist", "rel1dmg", "knsdmg", "kdDealt50", "kdDealtL", "kdTaken50", "kdTakenL"):
    X = np.column_stack([np.ones(len(d)), d.b1edist / 100, d.ob1edist / 100, d.rating])
    yy = d[y].values
    c, *_ = np.linalg.lstsq(X, yy, rcond=None)
    r = yy - X @ c
    s2 = r @ r / (len(yy) - 4)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    print("  %-10s b1edist/100 %+.2f (se %.2f) | ob1edist/100 %+.2f (se %.2f) | rating %+.2f  n=%d" % (y, c[1], se[1], c[2], se[2], c[3], len(d)))
res = logit_fit(np.column_stack([d.rating, d.b1edist / 100, d.ob1edist / 100]), d.won.values.astype(float), ["rating", "b1edist100", "ob1edist100"])
print("  logit won: " + ", ".join("%s %+.3f (se %.3f)" % (k, b, s) for k, (b, s) in res.items()))
print("\nTheir first barracks distance to our corner, by quartile:")
m["oband"] = pd.qcut(m.ob1edist, 4)
print(m.groupby("oband", observed=True).agg(n=("won", "size"), rating=("rating", "mean"), won=("won", "mean"), orel1dmg=("orel1dmg", "mean"), taken50=("kdTaken50", "mean"),
                                             takenL=("kdTakenL", "mean"), okn=("okn", "mean"), died=("died", "mean")).round(2).to_string())
m.to_pickle(os.path.join(HERE, "features2.pkl"))
