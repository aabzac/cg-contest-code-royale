"""Robustness of the first-barracks geometry effect: extra controls, version and seat splits, the queen-time cost proxies."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load_all, logit_fit  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
m = pd.read_pickle(os.path.join(HERE, "features2.pkl"))
_, t, e, w = load_all()
# first own tower turn, towers at turn 25, our HP lost by 50
tw = e[(e.event == "built") & (e.kind == "TOWER") & (e.us == 1)].sort_values("t")
m["tow1t"] = m.gid.map(tw.groupby("gid").t.min())
m["tow2t"] = m.gid.map(tw.groupby("gid").t.nth(1).groupby(tw.groupby("gid").head(2).groupby("gid").t.max().index).first() if False else tw.groupby("gid").apply(lambda g: g.t.iloc[1] if len(g) > 1 else np.nan))
t25 = t[(t.t == 25) & (t.us == 1)].set_index("gid")
m["tow25"] = m.gid.map(t25["T"])
m["qhome25"] = m.gid.map(np.hypot(t25.qx - np.where(t25.seat == 0, 0, 1920), t25.qy - np.where(t25.seat == 0, 0, 1000)))


def ols(d, y, xs):
    X = np.column_stack([np.ones(len(d))] + [d[x].values for x in xs])
    yy = d[y].values
    c, *_ = np.linalg.lstsq(X, yy, rcond=None)
    r = yy - X @ c
    s2 = r @ r / (len(yy) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return c, se


m["b1e100"] = m.b1edist / 100
m["ob1e100"] = m.ob1edist / 100
m["b1h100"] = m.b1home / 100
print("correlation b1edist vs b1home: %.2f; b1home mean %.0f sd %.0f; b1t by b1home quartile:" % (m.b1edist.corr(m.b1home), m.b1home.mean(), m.b1home.std()))
print(m.groupby(pd.qcut(m.b1home, 4), observed=True).agg(b1t=("b1t", "mean"), rel1t=("rel1t", "mean"), tow1t=("tow1t", "mean"), tow2t=("tow2t", "mean"), tow25=("tow25", "mean"),
                                                          taken50=("kdTaken50", "mean"), dealt50=("kdDealt50", "mean"), won=("won", "mean")).round(2).to_string())
d = m[["won", "rating", "b1e100", "ob1e100", "hpStart", "b1h100", "kdTaken50", "kdDealt50", "kdDealtL", "kdTakenL", "tow2t", "tow25", "ver", "oseat", "b1t"]].dropna()
print("\nOLS with hpStart and b1home (walk from home) as extra controls, n=%d:" % len(d))
for y in ("kdDealt50", "kdDealtL", "kdTaken50", "kdTakenL", "tow2t", "tow25", "b1t"):
    c, se = ols(d, y, ["b1e100", "b1h100", "ob1e100", "rating", "hpStart"])
    print("  %-9s b1edist/100 %+.2f (%.2f) | b1home/100 %+.2f (%.2f) | ob1edist/100 %+.2f (%.2f) | hpStart %+.3f" % (y, c[1], se[1], c[2], se[2], c[3], se[3], c[5]))
res = logit_fit(d[["rating", "b1e100", "b1h100", "ob1e100", "hpStart"]].values.astype(float), d.won.values.astype(float), ["rating", "b1e100", "b1h100", "ob1e100", "hpStart"])
print("  logit won: " + ", ".join("%s %+.3f (%.3f)" % (k, b, s) for k, (b, s) in res.items()))
for lab, cond in (("v15", d.ver == "v15"), ("v16", d.ver == "v16"), ("seat0", d.oseat == 0), ("seat1", d.oseat == 1)):
    dd = d[cond]
    res = logit_fit(dd[["rating", "b1e100", "ob1e100"]].values.astype(float), dd.won.values.astype(float), ["rating", "b1e100", "ob1e100"])
    c, se = ols(dd, "kdDealt50", ["b1e100", "ob1e100", "rating"])
    c2, se2 = ols(dd, "kdDealtL", ["b1e100", "ob1e100", "rating"])
    print("  %-5s n=%d: logit b1edist/100 %+.3f (%.3f); dealt<50 %+.2f (%.2f); dealt>=50 %+.2f (%.2f)" % (lab, len(dd), res["b1e100"][0], res["b1e100"][1], c[1], se[1], c2[1], se2[1]))

print("\nThe opponents' side: their first barracks distance to our corner (per 100 units farther), controls rating, our b1edist:")
for y in ("kdTaken50", "kdTakenL", "kdDealt50", "kdDealtL"):
    c, se = ols(d, y, ["ob1e100", "b1e100", "rating"])
    print("  %-9s ob1edist/100 %+.2f (%.2f)" % (y, c[1], se[1]))

print("\nRaces only: margin (our HP - theirs at 250) per 100 units of b1edist (controls rating, ob1edist, hpStart)")
r = m[(m.race == 1)].copy()
r["margin"] = r.hpEnd - r.oppHpEnd
dd = r[["margin", "b1e100", "ob1e100", "rating", "hpStart"]].dropna()
c, se = ols(dd, "margin", ["b1e100", "ob1e100", "rating", "hpStart"])
print("  margin: b1edist/100 %+.2f (%.2f), ob1edist/100 %+.2f (%.2f), n=%d" % (c[1], se[1], c[2], se[2], len(dd)))
m.to_pickle(os.path.join(HERE, "features3.pkl"))
