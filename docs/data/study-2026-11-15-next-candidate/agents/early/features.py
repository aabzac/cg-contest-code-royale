"""Per-game early features for both sides (us=1 our bot, us=0 the opponent) of v17's and v16's Gold games.
Writes feat-<version>.pkl (a DataFrame, one row per game and side) in this scratch dir.
Definitions (as docs/data/study-2026-11-14-first-wave/wave.py):
  release       the first turn a side's knight barracks starts training (waves.csv type K), dist = barracks -> enemy queen then
  contact       an enemy knight within 250 of the queen (k250 > 0); c1 = the first such turn (any turn; c1<50 for 'by turn 50')
  class of turn standing: BUILD of the site she touches; kiting: MOVE with a knight within 250; walking: otherwise
  tower k       the k-th 'built TOWER' event of the side (free or over-own), turn = the BUILD's turn
"""
import math
import os
import pickle
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, W, H, meta, raw  # noqa: E402


def cls(r):
    if r.cmd == "B" and r.touch == r.site:
        return "standing"
    if r.cmd == "M" and r.k250 > 0:
        return "kiting"
    return "walking"


def build(name):
    t, e, w = raw(name)
    m = meta(name)
    rows = []
    tg = {k: v.sort_values("t") for k, v in t.groupby(["gid", "us"])}
    eg = {k: v.sort_values("t") for k, v in e.groupby(["gid", "us"])}
    wg = {k: v.sort_values("t") for k, v in w.groupby(["gid", "us"])}
    empty_e = e.iloc[0:0]
    empty_w = w.iloc[0:0]
    for gid, info in m.items():
        for us in (1, 0):
            if (gid, us) not in tg:
                continue
            q = tg[(gid, us)]
            ev = eg.get((gid, us), empty_e)
            wv = wg.get((gid, us), empty_w)
            ow = wg.get((gid, 1 - us), empty_w)  # the other side's releases (they hit this queen)
            v = {"gid": gid, "us": us, "version": name, "upload": info["upload"], "rating": info["rating"], "opp": info["opp"], "seed": info["seed"],
                 "won": info["won"] if us == 1 else 1 - info["won"], "tie": info["tie"]}
            seat = int(q.seat.iloc[0])
            v["seat"] = seat
            n = len(q)
            v["turns"] = n
            v["died"] = int(q.hpAfter.iloc[-1] <= 0)
            v["startHp"] = int(q.hp.iloc[0])
            v["endHp"] = int(q.hpAfter.iloc[-1])
            kd = q.kd.values
            tt = q.t.values
            for lo, hi in ((0, 25), (25, 50), (0, 50), (50, 75), (75, 100), (50, 100), (0, 100), (100, 250)):
                v["kd%d_%d" % (lo, hi)] = int(kd[(tt >= lo) & (tt < hi)].sum())
                v["td%d_%d" % (lo, hi)] = int(q.td.values[(tt >= lo) & (tt < hi)].sum())
            for T in (25, 50, 75, 100):
                r = q[q.t == T]
                if len(r):
                    r = r.iloc[0]
                    v["hp%d" % T] = int(r.hp); v["T%d" % T] = int(r["T"]); v["M%d" % T] = int(r["M"]); v["B%d" % T] = int(r["B"])
                    v["inc%d" % T] = int(r.income); v["gold%d" % T] = int(r.gold); v["thp%d" % T] = int(r.thpSum)
                else:
                    for k in ("hp", "T", "M", "B", "inc", "gold", "thp"):
                        v["%s%d" % (k, T)] = np.nan
            # ---- builds
            b = ev[ev.event == "built"]
            mines = b[b.kind == "MINE"]
            towers = b[b.kind == "TOWER"]
            barr = b[b.kind == "BARRACKS-K"]
            barrAny = b[b.kind.str.startswith("BARRACKS")]
            for k in range(3):
                v["mine%d" % (k + 1)] = int(mines.t.iloc[k]) if len(mines) > k else np.nan
            for k in range(4):
                if len(towers) > k:
                    r = towers.iloc[k]
                    v["tower%d" % (k + 1)] = int(r.t)
                    v["tower%dSite" % (k + 1)] = int(r.site)
                    v["tower%dHome" % (k + 1)] = float(r.homeDist)
                    v["tower%dFwd" % (k + 1)] = float(r.fwd)
                    v["tower%dX" % (k + 1)] = float(r.x); v["tower%dY" % (k + 1)] = float(r.y)
                    v["tower%dCovered" % (k + 1)] = int(r.covered)
                    v["tower%dK500" % (k + 1)] = int(r.k500)
                    v["tower%dQDist" % (k + 1)] = float(r.ownQueenDist)
                    v["tower%dEQ" % (k + 1)] = float(r.enemyQueenDist)
                else:
                    for s in ("", "Site", "Home", "Fwd", "X", "Y", "Covered", "K500", "QDist", "EQ"):
                        v["tower%d%s" % (k + 1, s)] = np.nan
            if len(barr):
                r = barr.iloc[0]
                v["barr1"] = int(r.t); v["barr1Fwd"] = float(r.fwd); v["barr1Home"] = float(r.homeDist); v["barr1X"] = float(r.x); v["barr1Y"] = float(r.y)
            else:
                v["barr1"] = v["barr1Fwd"] = v["barr1Home"] = v["barr1X"] = v["barr1Y"] = np.nan
            v["barrAny1"] = int(barrAny.t.iloc[0]) if len(barrAny) else np.nan
            # first three builds (opening)
            first3 = b.sort_values("t").head(4)
            v["open"] = "-".join(k[0] if not k.startswith("BARR") else "B" for k in first3.kind)
            # order index of the first tower among builds
            bs = b.sort_values("t").reset_index(drop=True)
            idx = bs.index[bs.kind == "TOWER"]
            v["tower1Order"] = int(idx[0]) + 1 if len(idx) else np.nan
            v["minesBeforeTower1"] = int(((bs.kind == "MINE") & (bs.t < (v["tower1"] if v["tower1"] == v["tower1"] else 999))).sum())
            v["buildsBy25"] = int((b.t < 25).sum())
            # ---- own releases
            kw = wv[wv.type == "K"]
            v["rel1"] = int(kw.t.iloc[0]) if len(kw) else np.nan
            v["rel1Dist"] = float(kw.dist.iloc[0]) if len(kw) else np.nan
            v["relBefore50"] = int((kw.t < 50).sum())
            v["relBarrBefore50"] = int(kw[kw.t < 50].barracks.sum())
            # ---- the other side's releases (incoming)
            ok = ow[ow.type == "K"]
            v["eRel1"] = int(ok.t.iloc[0]) if len(ok) else np.nan
            v["eRel1Dist"] = float(ok.dist.iloc[0]) if len(ok) else np.nan
            v["eRel1Fwd"] = float(ok.fwd.iloc[0]) if len(ok) else np.nan
            v["eRel1Towers"] = int(ok.enemyTowers.iloc[0]) if len(ok) else np.nan   # the receiver's towers at their release
            v["eRel1TowerHp"] = int(ok.enemyTowerHp.iloc[0]) if len(ok) else np.nan
            v["eRel2"] = int(ok.t.iloc[1]) if len(ok) > 1 else np.nan
            v["eRel2Dist"] = float(ok.dist.iloc[1]) if len(ok) > 1 else np.nan
            v["eRel3"] = int(ok.t.iloc[2]) if len(ok) > 2 else np.nan
            for hi in (25, 30, 35, 40, 50, 75):
                x = ok[ok.t < hi]
                v["eRelN%d" % hi] = int(len(x))
                v["eKn%d" % hi] = int(4 * x.barracks.sum())
            v["eRelMinDist50"] = float(ok[ok.t < 50].dist.min()) if (ok.t < 50).any() else np.nan
            v["eGiantRel75"] = int(((ow.type == "G") & (ow.t < 75)).sum())
            # the enemy barracks position: the first enemy BARRACKS-K event
            oe = eg.get((gid, 1 - us), empty_e)
            ob = oe[(oe.event == "built") & (oe.kind == "BARRACKS-K")]
            if len(ob):
                r = ob.iloc[0]
                v["eBarr1"] = int(r.t); v["eBarr1Fwd"] = float(r.fwd); v["eBarr1X"] = float(r.x); v["eBarr1Y"] = float(r.y)
            else:
                v["eBarr1"] = v["eBarr1Fwd"] = v["eBarr1X"] = v["eBarr1Y"] = np.nan
            # ---- contacts
            k250 = q.k250.values
            con = np.nonzero(k250 > 0)[0]
            v["c1"] = int(tt[con[0]]) if len(con) else np.nan
            # episodes
            eps = []
            i = 0
            while i < n:
                if k250[i] > 0:
                    j = i
                    while j < n and k250[j] > 0:
                        j += 1
                    eps.append((int(tt[i]), int(tt[j - 1]), int(kd[i:j].sum()), j - i))
                    i = j
                else:
                    i += 1
            v["eps"] = eps
            v["nEps50"] = sum(1 for x in eps if x[0] < 50)
            if len(con):
                r = q.iloc[con[0]]
                v["c1T"] = int(r["T"]); v["c1Cov"] = int(r.towersCov); v["c1Class"] = cls(r); v["c1K250"] = int(r.k250); v["c1K500"] = int(r.k500); v["c1K800"] = int(r.k800)
                v["c1NearT"] = float(r.nearT); v["c1NearTHp"] = int(r.nearTHp); v["c1ThpSum"] = int(r.thpSum); v["c1MinTHp"] = int(r.minTHp)
                v["c1M"] = int(r["M"]); v["c1B"] = int(r["B"]); v["c1Hp"] = int(r.hp); v["c1Gold"] = int(r.gold); v["c1Income"] = int(r.income)
                v["c1Cmd"] = r.cmd; v["c1What"] = r.what if r.cmd == "B" else "MOVE"; v["c1TouchKind"] = r.touchKind; v["c1TargetKind"] = r.targetKind
                v["c1TargetDist"] = float(r.targetDist); v["c1TargetCov"] = int(r.targetCov)
                v["c1Qx"] = float(r.qx); v["c1Qy"] = float(r.qy)
                v["c1BestCov180"] = int(r.bestCov180); v["c1BestCov300"] = int(r.bestCov300); v["c1BestCovFull300"] = int(r.bestCovFull300)
                v["c1TowersIn510"] = int(r.towersIn510); v["c1TowersIn400"] = int(r.towersIn400)
                v["c1KHp250"] = int(r.kHpSum250); v["c1KHp500"] = int(r.kHpSum500)
                v["ep1Len"] = eps[0][3]; v["ep1Hp"] = eps[0][2]; v["ep1End"] = eps[0][1]
            # ---- class sums on contact turns < 50
            sub = q[(q.t < 50) & (q.k250 > 0)]
            hpC = {"standing": 0, "walking": 0, "kiting": 0}
            tC = {"standing": 0, "walking": 0, "kiting": 0}
            hpCov = {0: 0, 1: 0, 2: 0, 3: 0}
            tCov = {0: 0, 1: 0, 2: 0, 3: 0}
            hpT = {0: 0, 1: 0, 2: 0, 3: 0}
            tT = {0: 0, 1: 0, 2: 0, 3: 0}
            for r in sub.itertuples():
                c = cls(r)
                hpC[c] += r.kd; tC[c] += 1
                cc = min(r.towersCov, 3)
                hpCov[cc] += r.kd; tCov[cc] += 1
                ct = min(r.T, 3)
                hpT[ct] += r.kd; tT[ct] += 1
            for c in hpC:
                v["hp_%s" % c] = hpC[c]; v["t_%s" % c] = tC[c]
            for c in hpCov:
                v["hpCov%d" % c] = hpCov[c]; v["tCov%d" % c] = tCov[c]
                v["hpT%d" % c] = hpT[c]; v["tT%d" % c] = tT[c]
            v["contactTurns50"] = len(sub)
            # queen distance to her corner at turns
            hx, hy = (0, 0) if seat == 0 else (W, H)
            for T in (10, 15, 20, 25):
                r = q[q.t == T]
                v["qHome%d" % T] = float(math.hypot(r.qx.iloc[0] - hx, r.qy.iloc[0] - hy)) if len(r) else np.nan
            # top-up turns on the first tower before the first contact; walking turns between tower1 and c1
            rows.append(v)
    df = pd.DataFrame(rows)
    pickle.dump(df, open(os.path.join(HERE, "feat-%s.pkl" % name), "wb"))
    return df


if __name__ == "__main__":
    for name in ("v17", "v16"):
        df = build(name)
        print(name, df.shape, df[df.us == 1].won.sum(), df[df.us == 1].died.sum())
