"""Per-game feature table of the first 50-75 turns from ArenaProbe files (v17 and v16 Gold placements).
Writes games-<ver>.pkl beside this file. Read-only on the repository and the main checkout.
Usage: python -B -I build.py
"""
import json
import math
import os
import pickle
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
WT = MAIN + "/.claude/worktrees/next-bot-strategy-candidate-f6620f"
PROBE = {"v17": MAIN + "/replays/study/gold-v17-2026-11-14/probe-v17", "v16": MAIN + "/replays/study/gold-v17-2026-11-14/probe-v16", "v15": MAIN + "/replays/study/gold-v16-2026-11-14/probe-v15"}
MAN = {"v17": ["6882833", "6882862", "6882887"], "v16": ["6881398", "6881967", "6882053"], "v15": ["6871160", "6871202", "6873629"]}
DATE = {"v17": "2026-11-14", "v16": "2026-11-14", "v15": "2026-11-11"}
W, H = 1920.0, 1000.0
DIAG = math.hypot(W, H)


def meta(ver):
    out = {}
    for up, a in enumerate(MAN[ver], 1):
        m = json.load(open("%s/docs/data/arena-%s-games-%s.json" % (WT, a, DATE[ver]), encoding="utf-8"))
        pl = json.load(open("%s/docs/data/arena-%s-placement-%s.json" % (WT, a, DATE[ver]), encoding="utf-8"))
        keep = {g["gameId"] for g in pl["battles"]["games"] if g["done"]}
        for g in m["games"]:
            if g["gameId"] not in keep:
                continue
            s = g["seat"]
            out[g["gameId"]] = dict(gid=g["gameId"], upload=up, seat=s, rating=g["opponent"]["ratingAtFetch"], opp=g["opponent"]["pseudo"],
                                    won=int(g["ranks"][s] < g["ranks"][1 - s]), tie=int(g["ranks"][0] == g["ranks"][1]),
                                    removed=int(min(g["scores"]) < 0), seed=int(g["seed"]), frames=g["frames"])
    return out


def lateral(owner, x, y):
    """Signed perpendicular distance of a point from the home-enemy diagonal (units), and fwd along it (0..1)."""
    hx, hy = (0.0, 0.0) if owner == 0 else (W, H)
    ex, ey = W - hx, H - hy
    dx, dy = ex - hx, ey - hy
    f = ((x - hx) * dx + (y - hy) * dy) / (dx * dx + dy * dy)
    lat = ((x - hx) * dy - (y - hy) * dx) / DIAG
    return f, lat


def cls(r):
    if r.cmd == "B" and r.touch == r.site:
        return "stand-topup" if r.touchKind == "T" else "stand-build"
    if r.cmd == "M" and r.k250 > 0:
        return "kite"
    if r.cmd == "B":
        return "walk-" + ("tower" if r.what == "TOWER" else "mine" if r.what == "MINE" else "barracks")
    return "move"


def side(rows, ev, wv, ewv, eev, seat):
    """rows: this side's turns (DataFrame sorted by t); ev: its events; wv: its releases; ewv/eev: the other side's."""
    v = {}
    t = rows.t.values
    kd = rows.kd.values
    td = rows.td.values
    v["startHp"] = int(rows.hp.values[0])
    v["len"] = int(len(rows))
    v["died"] = int(rows.hpAfter.values[-1] <= 0)
    for name, lo, hi in (("kd0", 0, 25), ("kd25", 25, 50), ("kd50", 50, 75), ("kd75", 75, 100), ("kd100", 100, 150), ("kd150", 150, 250)):
        m = (t >= lo) & (t < hi)
        v[name] = int(kd[m].sum())
        v["t" + name[1:]] = int(td[m].sum())
        v["c" + name[2:]] = int((rows.k250.values[m] > 0).sum())
    v["kd0_49"] = v["kd0"] + v["kd25"]
    v["kd0_99"] = v["kd0_49"] + v["kd50"] + v["kd75"]
    v["td0_49"] = int(td[t < 50].sum())
    for tt in (10, 15, 20, 25, 30, 35, 40, 50, 60, 75):
        r = rows[rows.t == tt]
        if len(r):
            r = r.iloc[0]
            v["T@%d" % tt], v["M@%d" % tt], v["thp@%d" % tt], v["inc@%d" % tt], v["hp@%d" % tt], v["gold@%d" % tt], v["B@%d" % tt] = int(r["T"]), int(r["M"]), int(r.thpSum), int(r.income), int(r.hp), int(r.gold), int(r["B"])
        else:
            for k in ("T", "M", "thp", "inc", "hp", "gold", "B"):
                v["%s@%d" % (k, tt)] = None
    # builds
    b = ev[ev.event == "built"]
    def firsts(kind, n):
        x = b[b.kind.str.startswith(kind) & (b.cause != "over-own")].sort_values("t")
        return [x.iloc[i] if i < len(x) else None for i in range(n)]
    for kind, key, n in (("MINE", "mine", 4), ("BARRACKS-K", "bk", 2), ("TOWER", "tw", 4)):
        for i, e in enumerate(firsts(kind, n), 1):
            v["%s%d" % (key, i)] = None if e is None else int(e.t)
            if key in ("tw", "bk") and i <= 3:
                if e is None:
                    for k in ("x", "y", "home", "fwd", "lat", "site"):
                        v["%s%d_%s" % (key, i, k)] = None
                else:
                    f, lat = lateral(seat, float(e.x), float(e.y))
                    v["%s%d_x" % (key, i)], v["%s%d_y" % (key, i)] = float(e.x), float(e.y)
                    v["%s%d_home" % (key, i)], v["%s%d_fwd" % (key, i)], v["%s%d_lat" % (key, i)], v["%s%d_site" % (key, i)] = float(e.homeDist), f, lat, int(e.site)
    bg = b[b.kind.isin(["BARRACKS-G", "BARRACKS-A"])]
    v["otherBarr"] = None if not len(bg) else int(bg.t.min())
    seq = b[b.cause != "over-own"].sort_values("t")
    v["open5"] = "".join(k[0] if not k.startswith("BARR") else "B" for k in seq.kind.values[:5])
    v["open3"] = v["open5"][:3]
    lost = ev[(ev.event == "lost") & (ev.kind == "TOWER") & (ev.cause != "rebuilt")]
    v["towerLost1"] = None if not len(lost) else int(lost.t.min())
    lostm = ev[(ev.event == "lost") & (ev.kind == "MINE") & (ev.cause.isin(["creep", "queen"]))]
    v["minesLost50"] = int((lostm.t < 50).sum())
    # tower 1 at 700 HP: the first turn the first tower's HP is known to be >= 700
    v["tw1_700"] = None
    if v["tw1"] is not None:
        s1 = v["tw1_site"]
        m = ((rows["T"] == 1) & (rows.thpSum >= 700)) | ((rows.touch == s1) & (rows.touchHp >= 700)) | ((rows["T"] >= 1) & (rows.minTHp >= 700))
        x = rows[m & (rows.t > v["tw1"])]
        if len(x):
            v["tw1_700"] = int(x.t.min())
    # releases
    k = wv[wv.type == "K"].sort_values("t")
    v["rel1"] = int(k.t.iloc[0]) if len(k) else None
    v["rel1dist"] = int(k.dist.iloc[0]) if len(k) else None
    v["relN50"] = int((k.t < 50).sum())
    ek = ewv[ewv.type == "K"].sort_values("t")
    for i in range(4):
        v["eRel%d" % (i + 1)] = int(ek.t.iloc[i]) if len(ek) > i else None
        v["eRel%dDist" % (i + 1)] = int(ek.dist.iloc[i]) if len(ek) > i else None
        v["eRel%dBarr" % (i + 1)] = int(ek.barracks.iloc[i]) if len(ek) > i else None
        v["eRel%dDmg" % (i + 1)] = int(ek.damage.iloc[i]) if len(ek) > i else None
        v["eRel%dOurT" % (i + 1)] = int(ek.enemyTowers.iloc[i]) if len(ek) > i else None
        v["eRel%dOurTHp" % (i + 1)] = int(ek.enemyTowerHp.iloc[i]) if len(ek) > i else None
    v["eRel1Fwd"] = float(ek.fwd.iloc[0]) if len(ek) else None
    for lim in (35, 50, 75):
        m = ek.t < lim
        v["eRelN%d" % lim] = int(m.sum())
        v["eKn%d" % lim] = int(4 * ek.barracks[m].sum())
    eg = ewv[ewv.type == "G"]
    v["eGiant1"] = int(eg.t.min()) if len(eg) else None
    # the enemy's first knight barracks: where it lies relative to OUR home diagonal
    eb = eev[(eev.event == "built") & (eev.kind == "BARRACKS-K")].sort_values("t")
    if len(eb):
        e = eb.iloc[0]
        f, lat = lateral(seat, float(e.x), float(e.y))   # in our frame: fwd from our home, lateral offset
        v["eBk1"], v["eBk1_x"], v["eBk1_y"], v["eBk1_fwdUs"], v["eBk1_latUs"] = int(e.t), float(e.x), float(e.y), f, lat
    else:
        v["eBk1"] = v["eBk1_x"] = v["eBk1_y"] = v["eBk1_fwdUs"] = v["eBk1_latUs"] = None
    # anchors: first turn an enemy knight is within 800 / 500 / 250
    for name, col in (("v800", "k800"), ("v500", "k500"), ("c1", "k250")):
        x = rows[rows[col] > 0]
        v[name] = int(x.t.iloc[0]) if len(x) else None
    def state(prefix, tt):
        r = rows[rows.t == tt]
        keys = ("T", "M", "B", "thpSum", "towersCov", "nearT", "nearTHp", "gold", "income", "k250", "k500", "k800", "kHpSum500", "eKnights", "oKnights", "hp", "qx", "qy", "minTHp", "towersIn510", "covFree", "nearCovFree", "nearFree", "targetDist", "bestCov300", "bestCovFull300")
        if tt is None or not len(r):
            for k in keys:
                v[prefix + "_" + k] = None
            v[prefix + "_cls"] = v[prefix + "_touchKind"] = v[prefix + "_targetKind"] = v[prefix + "_what"] = None
            return
        r = r.iloc[0]
        for k in keys:
            v[prefix + "_" + k] = float(r[k])
        v[prefix + "_cls"], v[prefix + "_touchKind"], v[prefix + "_targetKind"], v[prefix + "_what"] = cls(r), r.touchKind, r.targetKind, (r.what if r.cmd == "B" else "MOVE")
    state("c1", v["c1"])
    state("v500", v["v500"])
    state("v800", v["v800"])
    state("er", v["eRel1"])
    # episodes of contact (k250 > 0), merged when the gap is <= 2 turns
    eps = []
    cur = None
    for r in rows.itertuples(index=False):
        if r.k250 > 0:
            if cur is None or r.t - cur["end"] > 3:
                cur = dict(start=r.t, end=r.t, hp=0, turns=0, T0=r.T, cov0=r.towersCov, thp0=r.thpSum, kn0=r.k500, cls0=cls(r), maxk=r.k500)
                eps.append(cur)
            cur["end"] = r.t
            cur["hp"] += r.kd
            cur["turns"] += 1
            cur["maxk"] = max(cur["maxk"], r.k500)
    v["eps"] = eps
    # HP by the turn's class and by cover on the turns 0-49 and 50-74
    for lo, hi, tag in ((0, 50, "a"), (50, 75, "b")):
        byc, byt, bycov, tc, tcov = {}, {}, {}, {}, {}
        for r in rows[(rows.t >= lo) & (rows.t < hi) & ((rows.k250 > 0) | (rows.kd > 0))].itertuples(index=False):
            c = cls(r)
            byc[c] = byc.get(c, 0) + r.kd
            tc[c] = tc.get(c, 0) + 1
            T = min(int(r.T), 3)
            byt[T] = byt.get(T, 0) + r.kd
            cv = min(int(r.towersCov), 3)
            bycov[cv] = bycov.get(cv, 0) + r.kd
            tcov[cv] = tcov.get(cv, 0) + 1
        v["hpByCls_" + tag], v["turnsByCls_" + tag], v["hpByT_" + tag], v["hpByCov_" + tag], v["turnsByCov_" + tag] = byc, tc, byt, bycov, tcov
    # what the turns from the first tower to the first contact go to
    if v["tw1"] is not None:
        end = v["c1"] if v["c1"] is not None else 50
        seg = rows[(rows.t > v["tw1"]) & (rows.t < end)]
        cnt = {}
        for r in seg.itertuples(index=False):
            c = cls(r) if r.cmd != "W" else "wait"
            if c == "move":
                c = "move"
            cnt[c] = cnt.get(c, 0) + 1
        v["pre"] = cnt
        v["preTurns"] = int(len(seg))
    else:
        v["pre"], v["preTurns"] = {}, None
    # top-ups of an own tower before the first contact / before turn 50
    tu = rows[(rows.cmd == "B") & (rows.what == "TOWER") & (rows.touch == rows.site) & (rows.touchKind == "T")]
    v["topups_c1"] = int((tu.t < (v["c1"] if v["c1"] is not None else 50)).sum())
    v["topups50"] = int((tu.t < 50).sum())
    return v


def build(ver):
    d = PROBE[ver]
    turns = pd.read_csv(d + "/turns.csv")
    ev = pd.read_csv(d + "/events.csv")
    wv = pd.read_csv(d + "/waves.csv")
    m = meta(ver)
    tg = {k: g.sort_values("t") for k, g in turns.groupby(["gid", "us"])}
    eg = {k: g for k, g in ev.groupby(["gid", "us"])}
    wg = {k: g for k, g in wv.groupby(["gid", "us"])}
    empty_e, empty_w = ev.iloc[0:0], wv.iloc[0:0]
    out = []
    for gid, info in m.items():
        if (gid, 1) not in tg:
            print("missing", gid)
            continue
        seat = info["seat"]
        o = side(tg[(gid, 1)], eg.get((gid, 1), empty_e), wg.get((gid, 1), empty_w), wg.get((gid, 0), empty_w), eg.get((gid, 0), empty_e), seat)
        th = side(tg[(gid, 0)], eg.get((gid, 0), empty_e), wg.get((gid, 0), empty_w), wg.get((gid, 1), empty_w), eg.get((gid, 1), empty_e), 1 - seat)
        g = dict(info)
        g["ver"] = ver
        g["race"] = int(o["len"] >= 250 or (not o["died"] and not th["died"]))
        g.update(o)
        g["them"] = th
        out.append(g)
    pickle.dump(out, open(os.path.join(HERE, "games-%s.pkl" % ver), "wb"))
    print(ver, len(out), "games")


if __name__ == "__main__":
    for ver in (sys.argv[1:] or ["v17", "v16"]):
        build(ver)
