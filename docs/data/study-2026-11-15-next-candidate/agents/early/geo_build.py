"""Geometry of the tower-site choices with the full site maps (v15-v17 Gold games): for towers 1 and 2 the decision turn, the
queen there, the free alternatives and how far each lies from the enemy's first knight barracks. Writes geo.pkl.
Usage: python -B -I geo_build.py"""
import math
import os
import pickle
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import PROBE

HERE = os.path.dirname(os.path.abspath(__file__))
SITES = pickle.load(open(os.path.join(HERE, "sites.pkl"), "rb"))
W, H = 1920.0, 1000.0


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def walk(q, s):
    """Turns to touch site s = (x, y, r) from point q (queen radius 30, speed 60)."""
    return max(0, math.ceil((dist(q, s) - s[2] - 30 - 5) / 60.0))


out = {}
for ver in ("v15", "v16", "v17"):
    G = pickle.load(open(os.path.join(HERE, "games-%s.pkl" % ver), "rb"))
    turns = pd.read_csv(PROBE[ver] + "/turns.csv", usecols=["gid", "us", "t", "qx", "qy", "cmd", "site", "what", "touch", "k800", "k500", "k250", "T"])
    ev = pd.read_csv(PROBE[ver] + "/events.csv")
    tg = {k: g.sort_values("t") for k, g in turns.groupby(["gid", "us"])}
    eg = {k: g for k, g in ev[ev.event == "built"].groupby("gid")}
    for g in G:
        gid = g["gid"]
        if gid not in SITES or g["tw1"] is None or g["tw2"] is None:
            continue
        sites = SITES[gid]
        rows = tg[(gid, 1)]
        erows = tg[(gid, 0)]
        seat = g["seat"]
        home = (0.0, 0.0) if seat == 0 else (W, H)
        ehome = (W, H) if seat == 0 else (0.0, 0.0)
        built = eg.get(gid)
        s1 = (g["tw1_x"], g["tw1_y"])
        s2 = (g["tw2_x"], g["tw2_y"])
        def site_of(p):
            return min(sites, key=lambda s: dist(s, p))
        S1, S2 = site_of(s1), site_of(s2)
        eB = (g["eBk1_x"], g["eBk1_y"]) if g["eBk1"] is not None else None
        r = dict(gid=gid, ver=ver)
        # decision turn for tower 1: the first turn her command targets the tower-1 site; for tower 2: the first turn after tw1 her BUILD targets another site
        d1 = rows[(rows.cmd == "B") & (rows.site == g["tw1_site"])]
        t1d = int(d1.t.iloc[0]) if len(d1) else g["tw1"]
        d2 = rows[(rows.t > g["tw1"]) & (rows.cmd == "B") & (rows.site != g["tw1_site"])]
        t2d = int(d2.t.iloc[0]) if len(d2) else g["tw2"]
        r["t1d"], r["t2d"] = t1d, t2d
        r["t2d_site_is_tw2"] = int(len(d2) and int(d2.site.iloc[0]) == g["tw2_site"])
        r["t2d_what"] = d2.what.iloc[0] if len(d2) else None
        q1 = rows[rows.t == t1d].iloc[0]
        q2 = rows[rows.t == t2d].iloc[0]
        r["t2d_k800"], r["t2d_k500"], r["t2d_k250"] = int(q2.k800), int(q2.k500), int(q2.k250)
        Q1, Q2 = (float(q1.qx), float(q1.qy)), (float(q2.qx), float(q2.qy))
        r["eB_known_t1d"] = int(g["eBk1"] is not None and g["eBk1"] < t1d)
        r["eB_known_t2d"] = int(g["eBk1"] is not None and g["eBk1"] < t2d)
        eq1 = erows[erows.t == t1d]
        EQ1 = (float(eq1.qx.iloc[0]), float(eq1.qy.iloc[0])) if len(eq1) else ehome
        r["eq_t1d_dist_home"] = dist(EQ1, home)
        def free_at(t):
            taken = set()
            if built is not None:
                for e in built[built.t < t].itertuples(index=False):
                    taken.add(site_of((e.x, e.y)))
            return [s for s in sites if s not in taken]
        r["d_home_eB"] = dist(home, eB) if eB else None
        r["s1_eB"] = dist(S1, eB) if eB else None
        r["s2_eB"] = dist(S2, eB) if eB else None
        r["back2"] = (r["s2_eB"] - r["s1_eB"]) if eB else None
        r["xback2"] = abs(S1[0] - home[0]) - abs(S2[0] - home[0])        # > 0: tower 2 nearer the back (short) edge than tower 1
        r["yback2"] = abs(S1[1] - home[1]) - abs(S2[1] - home[1])
        r["d12"] = dist(S1, S2)
        r["s1_home"], r["s2_home"] = dist(S1, home), dist(S2, home)
        r["w1"] = walk(Q1, S1)
        r["w2"] = walk(Q2, S2)
        # alternatives for tower 1 at t1d: free sites within one more walking turn
        f1 = free_at(t1d)
        alt1 = [s for s in f1 if walk(Q1, s) <= r["w1"] + 1]
        r["n_alt1"] = len(alt1)
        if eB:
            r["best1_eB"] = max(dist(s, eB) for s in alt1) if alt1 else r["s1_eB"]
            r["room1"] = r["best1_eB"] - r["s1_eB"]
            alt1s = [s for s in f1 if walk(Q1, s) <= r["w1"]]
            r["room1_same"] = (max(dist(s, eB) for s in alt1s) - r["s1_eB"]) if alt1s else 0.0
        else:
            r["best1_eB"] = r["room1"] = r["room1_same"] = None
        # alternatives for tower 2 at t2d: free sites within tower 1's reach (450) and within one more walking turn
        f2 = [s for s in free_at(t2d) if s != S1]
        alt2 = [s for s in f2 if walk(Q2, s) <= r["w2"] + 1 and dist(s, S1) <= 450]
        alt2s = [s for s in f2 if walk(Q2, s) <= r["w2"] and dist(s, S1) <= 450]
        r["n_alt2"] = len(alt2)
        if eB:
            b = [dist(s, eB) - r["s1_eB"] for s in alt2] or [r["back2"]]
            bs = [dist(s, eB) - r["s1_eB"] for s in alt2s] or [r["back2"]]
            r["best_back2"], r["best_back2_same"] = max(b), max(bs)
            r["room2"], r["room2_same"] = max(b) - r["back2"], max(bs) - r["back2"]
            r["worst_back2"] = min(b)
        else:
            r["best_back2"] = r["best_back2_same"] = r["room2"] = r["room2_same"] = r["worst_back2"] = None
        # free sites near home at the tower-1 decision (the map's pocket): count within 450 of tower 1
        r["free450_s1"] = sum(1 for s in f2 if dist(s, S1) <= 450)
        out[gid] = r
pickle.dump(out, open(os.path.join(HERE, "geo.pkl"), "wb"))
print(len(out), "games")
