"""Second pass: tower-HP timeline and pre-contact activity features, merged into feat2-<version>.pkl."""
import math
import os
import pickle
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, W, H, raw  # noqa: E402


def act(r):
    """What the command is (the queen's activity on the turn)."""
    if r.cmd == "M":
        return "kite" if r.k250 > 0 else "move"
    if r.cmd == "W":
        return "wait"
    here = r.touch == r.site
    if r.what == "TOWER":
        if r.targetKind == "T":
            return "topup" if here else "walk>ownTower"
        return "buildTower" if here else "walk>newTower"
    if r.what == "MINE":
        if r.targetKind == "M":
            return "upgrade" if here else "walk>ownMine"
        return "buildMine" if here else "walk>newMine"
    if str(r.what).startswith("BARRACKS"):
        return "buildBarracks" if here else "walk>barracks"
    return "other"


def build(name):
    f = pickle.load(open(os.path.join(HERE, "feat-%s.pkl" % name), "rb"))
    tw = pickle.load(open(os.path.join(HERE, "tw-%s.pkl" % name), "rb"))
    t, e, w = raw(name)
    tg = {k: v.sort_values("t") for k, v in t[t.t < 100].groupby(["gid", "us"])}
    add = []
    for r0 in f.itertuples():
        gid, us = r0.gid, r0.us
        q = tg[(gid, us)]
        x = tw[(gid, us)]
        v = {"gid": gid, "us": us}
        order = sorted(x["built"].items(), key=lambda kv: kv[1])  # (site, turn) by build turn (first build of the site)
        for k in range(3):
            if len(order) > k:
                s, bt = order[k]
                h = x["hp"].get(s, {})
                t700 = next((tt for tt in sorted(h) if h[tt] >= 700), np.nan)
                t500 = next((tt for tt in sorted(h) if h[tt] >= 500), np.nan)
                v["tw%d_700" % (k + 1)] = t700
                v["tw%d_500" % (k + 1)] = t500
                v["tw%dSite" % (k + 1)] = s
                c1 = r0.c1
                if c1 == c1:
                    v["tw%dHpAtC1" % (k + 1)] = h.get(int(c1), 0 if bt >= c1 else np.nan)
                for T in (20, 25, 30, 40, 50):
                    v["tw%dHp%d" % (k + 1, T)] = h.get(T, 0)
            else:
                v["tw%d_700" % (k + 1)] = v["tw%d_500" % (k + 1)] = np.nan
                v["tw%dSite" % (k + 1)] = -1
                v["tw%dHpAtC1" % (k + 1)] = 0 if r0.c1 == r0.c1 else np.nan
                for T in (20, 25, 30, 40, 50):
                    v["tw%dHp%d" % (k + 1, T)] = 0
        # activity counts
        c1 = r0.c1 if r0.c1 == r0.c1 else 999
        t1 = r0.tower1 if r0.tower1 == r0.tower1 else 999
        acts = {r.t: act(r) for r in q.itertuples()}
        pre = [a for tt, a in acts.items() if t1 < tt < c1]
        v["gapT1C1"] = (c1 - t1) if c1 < 999 and t1 < 999 else np.nan
        for a in ("topup", "walk>newTower", "walk>ownTower", "buildTower", "buildMine", "walk>newMine", "upgrade", "walk>ownMine", "move", "buildBarracks", "walk>barracks", "wait"):
            v["pre_" + a.replace(">", "_")] = sum(1 for z in pre if z == a)
        v["c1Act"] = acts.get(int(c1)) if c1 < 999 else None
        v["c1ActPrev"] = acts.get(int(c1) - 1) if c1 < 999 else None
        # the activity when the knights are first within 800 / 500
        k8 = q[q.k800 > 0]
        k5 = q[q.k500 > 0]
        if len(k8):
            r = k8.iloc[0]
            v["k800T"] = int(r.t); v["k800Act"] = acts[int(r.t)]; v["k800Towers"] = int(r["T"]); v["k800NearT"] = float(r.nearT); v["k800Thp"] = int(r.thpSum); v["k800Cov"] = int(r.towersCov)
        if len(k5):
            r = k5.iloc[0]
            v["k500T"] = int(r.t); v["k500Act"] = acts[int(r.t)]; v["k500Towers"] = int(r["T"]); v["k500NearT"] = float(r.nearT); v["k500Thp"] = int(r.thpSum); v["k500Cov"] = int(r.towersCov)
            v["k500NearK"] = float(r.nearK)
        # pre-contact turn counts by activity from turn 0 to c1-1 (the whole opening)
        allpre = [a for tt, a in acts.items() if tt < min(c1, 50)]
        v["open_walk"] = sum(1 for z in allpre if z.startswith("walk") or z == "move")
        v["open_topup"] = sum(1 for z in allpre if z == "topup")
        v["open_upgrade"] = sum(1 for z in allpre if z == "upgrade")
        v["open_build"] = sum(1 for z in allpre if z.startswith("build"))
        # the HP in the first episode by class & the queen's activity through the episode (first 50 turns): turns of topup while in contact
        con = q[(q.k250 > 0) & (q.t < 50)]
        v["con_topup"] = sum(1 for r in con.itertuples() if acts[r.t] == "topup")
        v["con_topupHp"] = sum(r.kd for r in con.itertuples() if acts[r.t] == "topup")
        v["con_buildTower"] = sum(1 for r in con.itertuples() if acts[r.t] == "buildTower")
        v["con_buildTowerHp"] = sum(r.kd for r in con.itertuples() if acts[r.t] == "buildTower")
        v["con_walk"] = sum(1 for r in con.itertuples() if acts[r.t].startswith("walk"))
        v["con_walkHp"] = sum(r.kd for r in con.itertuples() if acts[r.t].startswith("walk"))
        v["con_kite"] = sum(1 for r in con.itertuples() if acts[r.t] == "kite")
        v["con_kiteHp"] = sum(r.kd for r in con.itertuples() if acts[r.t] == "kite")
        v["con_other"] = len(con) - v["con_topup"] - v["con_buildTower"] - v["con_walk"] - v["con_kite"]
        v["con_otherHp"] = int(con.kd.sum()) - v["con_topupHp"] - v["con_buildTowerHp"] - v["con_walkHp"] - v["con_kiteHp"]
        # the knights' HP sum when first within 500 and the towers' work: knights alive at c1
        # distance between tower1 and tower2 sites, and tower1 -> home corner
        seat = r0.seat
        hx, hy = (0, 0) if seat == 0 else (W, H)
        if r0.tower1X == r0.tower1X and r0.tower2X == r0.tower2X:
            v["t1t2Dist"] = math.hypot(r0.tower1X - r0.tower2X, r0.tower1Y - r0.tower2Y)
        else:
            v["t1t2Dist"] = np.nan
        # lateral offset of the enemy's first knight barracks from the diagonal between corners, and of our tower1
        def lateral(px, py):
            # signed distance from the line (0,0)-(W,H)
            return abs(px * H - py * W) / math.hypot(W, H)
        v["eBarrLat"] = lateral(r0.eBarr1X, r0.eBarr1Y) if r0.eBarr1X == r0.eBarr1X else np.nan
        v["tower1Lat"] = lateral(r0.tower1X, r0.tower1Y) if r0.tower1X == r0.tower1X else np.nan
        v["barr1Lat"] = lateral(r0.barr1X, r0.barr1Y) if r0.barr1X == r0.barr1X else np.nan
        # the enemy barracks' distance to our tower1 and to our home corner
        if r0.eBarr1X == r0.eBarr1X:
            v["eBarrHome"] = math.hypot(r0.eBarr1X - hx, r0.eBarr1Y - hy)
            if r0.tower1X == r0.tower1X:
                v["eBarrToTower1"] = math.hypot(r0.eBarr1X - r0.tower1X, r0.eBarr1Y - r0.tower1Y)
        add.append(v)
    a = pd.DataFrame(add)
    out = f.merge(a, on=["gid", "us"])
    pickle.dump(out, open(os.path.join(HERE, "feat2-%s.pkl" % name), "wb"))
    return out


if __name__ == "__main__":
    for name in ("v17", "v16"):
        d = build(name)
        print(name, d.shape)
