"""Side claims: lateral bins on all six versions; v16 release shares (first barracks vs later), second-barracks turn,
release distances from t50; correlation of the first barracks' lateral offset with the first two towers' offset."""
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
W, H = 1920, 1000
o = pd.read_pickle(os.path.join(HERE, "oos.pkl"))
d = o[(o.removed == 0) & o.lat.notna()].copy()
d["latbin"] = pd.cut(d.lat, [-1, 100, 200, 300, 2000])
d["grp"] = np.where(d.ver.isin(["v15", "v16"]), "v15-16", "v11-14")
print(d.pivot_table(index="latbin", columns="grp", values="won", aggfunc=["mean", "size"], observed=True).round(3).to_string())
print(d.groupby("latbin", observed=True).agg(n=("won", "size"), won=("won", "mean"), rating=("rating", "mean"), fwd=("fwd", "mean"),
                                              edist=("edist", "mean")).round(3).to_string())

for ver, pdir in (("v16", MAIN + "/replays/study/gold-v16-2026-11-14/probe"), ("v15", MAIN + "/replays/study/gold-v16-2026-11-14/probe-v15")):
    ids = set(d[d.ver == ver].gid)
    e = pd.read_csv(pdir + "/events.csv")
    e = e[e.gid.isin(ids) & (e.us == 1)]
    w = pd.read_csv(pdir + "/waves.csv")
    w = w[w.gid.isin(ids) & (w.us == 1) & (w.type == "K")]
    bk = e[(e.event == "built") & (e.kind == "BARRACKS-K")].sort_values("t")
    first = bk.groupby("gid").head(1).set_index("gid")
    second = bk.groupby("gid").nth(1)
    second = second.set_index("gid") if "gid" in second.columns else second
    t2 = second.t
    # releases before the second barracks stands = from the first barracks only
    w = w.join(t2.rename("t2b"), on="gid")
    from_first = (w.t2b.isna()) | (w.t < w.t2b)
    print("\n%s: games %d, with a 2nd knight barracks %d, its turn median %.0f; releases %d, before the 2nd barracks %.2f; "
          "releases with 2 barracks %.2f" % (ver, len(ids), t2.notna().sum(), t2.median(), len(w), from_first.mean(), (w.barracks >= 2).mean()))
    w50 = w[w.t >= 50]
    print("   releases from t50: %d, dist mean %.0f, share > 1100 %.2f; from the first barracks only %.2f" % (
        len(w50), w50.dist.mean(), (w50.dist > 1100).mean(), from_first[w.t >= 50].mean()))
    # first two towers' lateral offset vs the barracks'
    tw = e[(e.event == "built") & (e.kind == "TOWER")].sort_values("t").groupby("gid").head(2)
    seat = e.groupby("gid").seat.first()
    tw = tw.join(seat.rename("st"), on="gid", rsuffix="_")
    x = np.where(tw.seat == 1, W - tw.x, tw.x)
    y = np.where(tw.seat == 1, H - tw.y, tw.y)
    tw["tlat"] = np.abs(x * H - y * W) / np.hypot(W, H)
    tl = tw.groupby("gid").tlat.mean()
    dd = d[d.ver == ver].set_index("gid").join(tl.rename("tlat"))
    print("   corr(first barracks lateral, first two towers' lateral) %.2f; towers' lateral by barracks lat bin:" % dd.lat.corr(dd.tlat),
          dd.groupby("latbin", observed=True).tlat.mean().round(0).to_dict())
