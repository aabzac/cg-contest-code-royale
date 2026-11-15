"""The same per-game features for the local probe games of v17 (against rival1, v16, rival, field). Writes local-<opp>.pkl."""
import os, pickle, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import side, MAIN
HERE = os.path.dirname(os.path.abspath(__file__))
for opp in ("rival1", "v16", "rival", "field"):
    d = MAIN + "/replays/study/gold-v17-2026-11-14/local-v17-vs-" + opp
    turns = pd.read_csv(d + "/turns.csv"); ev = pd.read_csv(d + "/events.csv"); wv = pd.read_csv(d + "/waves.csv"); games = pd.read_csv(d + "/games.csv")
    tg = {k: g.sort_values("t") for k, g in turns.groupby(["gid", "us"])}
    eg = {k: g for k, g in ev.groupby(["gid", "us"])}
    wg = {k: g for k, g in wv.groupby(["gid", "us"])}
    ee, ew = ev.iloc[0:0], wv.iloc[0:0]
    out = []
    for r in games.itertuples(index=False):
        gid, seat = r.gid, r.seat
        o = side(tg[(gid, 1)], eg.get((gid, 1), ee), wg.get((gid, 1), ew), wg.get((gid, 0), ew), eg.get((gid, 0), ee), seat)
        th = side(tg[(gid, 0)], eg.get((gid, 0), ee), wg.get((gid, 0), ew), wg.get((gid, 1), ew), eg.get((gid, 1), ee), 1 - seat)
        g = dict(gid=gid, seat=seat, won=int(r.won), draw=int(r.draw), seed=int(r.seed), removed=0, rating=0.0, ver="local-" + opp)
        g.update(o); g["them"] = th
        out.append(g)
    pickle.dump(out, open(os.path.join(HERE, "local-%s.pkl" % opp), "wb"))
    print(opp, len(out))
