"""(4, room) How much choice the map leaves for the sites of towers 1 and 2 (v15-v17 Gold games, full site maps), measured by
the distance from the enemy's first knight barracks (hindsight) and from the enemy's home corner (known at the decision).
Usage: python -B -I a5room.py"""
import math
import os
import pickle
import sys
from collections import Counter

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import PROBE
from lib import boot, load, mean, med, ols, q, se, show

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SITES = pickle.load(open(os.path.join(HERE, "sites.pkl"), "rb"))
GEO = pickle.load(open(os.path.join(HERE, "geo.pkl"), "rb"))
W, H = 1920.0, 1000.0


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def walk(qp, s):
    return max(0, math.ceil((dist(qp, s) - s[2] - 30 - 5) / 60.0))


rows_out = []
for ver in ("v15", "v16", "v17"):
    G = [g for g in load(ver) if not g["removed"] and g["gid"] in GEO and g["eBk1"] is not None]
    turns = pd.read_csv(PROBE[ver] + "/turns.csv", usecols=["gid", "us", "t", "qx", "qy"])
    turns = turns[turns.us == 1]
    tq = {(r.gid, r.t): (r.qx, r.qy) for r in turns.itertuples(index=False)}
    ev = pd.read_csv(PROBE[ver] + "/events.csv")
    eg = {k: g for k, g in ev[ev.event == "built"].groupby("gid")}
    for g in G:
        gid = g["gid"]
        geo = GEO[gid]
        sites = SITES[gid]
        seat = g["seat"]
        home = (0.0, 0.0) if seat == 0 else (W, H)
        ehome = (W, H) if seat == 0 else (0.0, 0.0)
        eB = (g["eBk1_x"], g["eBk1_y"])
        site_of = lambda p: min(sites, key=lambda s: dist(s, p))
        S1, S2 = site_of((g["tw1_x"], g["tw1_y"])), site_of((g["tw2_x"], g["tw2_y"]))
        built = eg.get(gid)
        def free_at(t):
            taken = set(site_of((e.x, e.y)) for e in built[built.t < t].itertuples(index=False))
            return [s for s in sites if s not in taken]
        t1d, t2d = geo["t1d"], geo["t2d"]
        Q1, Q2 = tq[(gid, t1d)], tq[(gid, t2d)]
        w1, w2 = walk(Q1, S1), walk(Q2, S2)
        r = dict(gid=gid, ver=ver, kd=g["kd0_49"], won=g["won"])
        f1 = free_at(t1d)
        for extra in (0, 1, 2):
            alt = [s for s in f1 if walk(Q1, s) <= w1 + extra] + [S1]
            r["room1_eB_%d" % extra] = max(dist(s, eB) for s in alt) - dist(S1, eB)
            best_h = max(alt, key=lambda s: dist(s, ehome))
            r["room1_eH_%d" % extra] = dist(best_h, ehome) - dist(S1, ehome)
            r["room1_eH_eB_%d" % extra] = dist(best_h, eB) - dist(S1, eB)       # what choosing by the enemy corner gives in barracks distance
            r["room1_eH_w_%d" % extra] = walk(Q1, best_h) - w1
        f2 = [s for s in free_at(t2d) if s != S1]
        for extra in (0, 1, 2):
            alt = [s for s in f2 if walk(Q2, s) <= w2 + extra and dist(s, S1) <= 450] + [S2]
            r["room2_eB_%d" % extra] = max(dist(s, eB) for s in alt) - dist(S2, eB)
            best_h = max(alt, key=lambda s: dist(s, ehome))
            r["room2_eH_eB_%d" % extra] = dist(best_h, eB) - dist(S2, eB)
            r["room2_eH_w_%d" % extra] = walk(Q2, best_h) - w2
            r["n2_%d" % extra] = len(alt)
        # is there any free site behind tower 1 (farther from the barracks) within 450 of it at the tower-2 decision
        r["behind_exists"] = int(any(dist(s, eB) > dist(S1, eB) + 50 and dist(s, S1) <= 450 for s in f2))
        r["back2"] = dist(S2, eB) - dist(S1, eB)
        r["eB_known_t1d"], r["eB_known_t2d"] = geo["eB_known_t1d"], geo["eB_known_t2d"]
        # the ladder's five opening sites: where the towers sit among them by distance to the enemy barracks
        mine = built[(built.us == 1) & (built.t <= g["tw2"])].sort_values("t")
        op = [(site_of((e.x, e.y)), e.kind) for e in mine.itertuples(index=False)]
        ds = sorted(dist(s, eB) for s, _ in op)
        r["n_open"] = len(op)
        r["tw2_rank_from_front"] = ds.index(dist(S2, eB)) if dist(S2, eB) in ds else None   # 0 = the opening site nearest the enemy barracks
        r["tw1_rank_from_front"] = ds.index(dist(S1, eB)) if dist(S1, eB) in ds else None
        r["span_open"] = ds[-1] - ds[0] if ds else None
        r["tw2_minus_backmost"] = dist(S2, eB) - ds[-1] if ds else None
        bk = [s for s, k in op if k.startswith("BARR")]
        r["bk_minus_tw2"] = (dist(bk[0], eB) - dist(S2, eB)) if bk else None      # > 0: our barracks sits farther from the enemy barracks than tower 2 does
        r["bk_minus_tw1"] = (dist(bk[0], eB) - dist(S1, eB)) if bk else None
        rows_out.append(r)

R = rows_out
print("games: %d" % len(R))
for k, lab in (("room1_eB_0", "tower 1, farthest from the enemy barracks, no extra walk"), ("room1_eB_1", "tower 1, <= +1 turn"), ("room1_eB_2", "tower 1, <= +2 turns"),
               ("room1_eH_eB_0", "tower 1 chosen by the enemy CORNER, no extra walk: gain in barracks distance"), ("room1_eH_eB_1", "the same, <= +1 turn"),
               ("room2_eB_0", "tower 2, farthest from the enemy barracks, no extra walk (within 450 of tower 1)"), ("room2_eB_1", "tower 2, <= +1 turn"), ("room2_eB_2", "tower 2, <= +2 turns"),
               ("room2_eH_eB_0", "tower 2 chosen by the enemy CORNER, no extra walk: gain in barracks distance"), ("room2_eH_eB_1", "the same, <= +1 turn")):
    xs = [r[k] for r in R]
    xs17 = [r[k] for r in R if r["ver"] == "v17"]
    lo, hi = boot(xs)
    print("  %-88s mean %6.1f (%.1f..%.1f; v17 %.1f)  share >= 50: %4.1f%%  >= 100: %4.1f%%  >= 200: %4.1f%%  <= -50: %4.1f%%" % (lab, mean(xs), lo, hi, mean(xs17), 100 * mean([x >= 50 for x in xs]), 100 * mean([x >= 100 for x in xs]), 100 * mean([x >= 200 for x in xs]), 100 * mean([x <= -50 for x in xs])))
print("  extra walk when choosing tower 1 by the enemy corner (<= +1): mean %.2f turns; tower 2: %.2f" % (mean([r["room1_eH_w_1"] for r in R]), mean([r["room2_eH_w_1"] for r in R])))
print("  a free site behind tower 1 (>= 50 farther from the enemy barracks, within 450 of tower 1) exists at the tower-2 decision: %.0f%% of games; among games with back2 < -50: %.0f%%" % (
    100 * mean([r["behind_exists"] for r in R]), 100 * mean([r["behind_exists"] for r in R if r["back2"] < -50])))
print("  tower 2's rank among our opening sites by distance to the enemy barracks (0 = nearest the barracks):", sorted(Counter(r["tw2_rank_from_front"] for r in R).items(), key=lambda kv: (kv[0] is None, kv[0])))
print("  tower 1's rank:", sorted(Counter(r["tw1_rank_from_front"] for r in R).items(), key=lambda kv: (kv[0] is None, kv[0])))
print("  HP on turns 0-49 by tower 2's rank from the front: " + "; ".join("%s: %.1f (n %d, won %.0f%%)" % (k, mean([r["kd"] for r in R if r["tw2_rank_from_front"] == k]), sum(1 for r in R if r["tw2_rank_from_front"] == k), 100 * mean([r["won"] for r in R if r["tw2_rank_from_front"] == k])) for k in range(5)))
print("  tower 2 against the backmost opening site: mean %.0f units nearer the enemy barracks; span of the opening sites %.0f" % (-mean([r["tw2_minus_backmost"] for r in R]), mean([r["span_open"] for r in R])))
print("  our barracks sits farther from the enemy barracks than tower 2 in %.0f%% of games (mean %.0f units); farther than tower 1 in %.0f%% (mean %.0f)" % (
    100 * mean([r["bk_minus_tw2"] > 0 for r in R if r["bk_minus_tw2"] is not None]), mean([r["bk_minus_tw2"] for r in R if r["bk_minus_tw2"] is not None]),
    100 * mean([r["bk_minus_tw1"] > 0 for r in R if r["bk_minus_tw1"] is not None]), mean([r["bk_minus_tw1"] for r in R if r["bk_minus_tw1"] is not None])))
pickle.dump({r["gid"]: r for r in R}, open(os.path.join(HERE, "room.pkl"), "wb"))
