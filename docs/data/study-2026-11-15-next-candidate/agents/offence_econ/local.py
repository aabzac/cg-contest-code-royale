"""The local counterpart: the same offence / economy / end-game measures on the local games of v17 against v16, rival1 (R1),
rival (R0) and field (200 maps 1 + 397 k, both seats; the probe files of the v17 study), beside the arena's (v17's 269 games)."""
import os
import sys
import math

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, MAIN  # noqa: E402
from close import game_tables, simulate, arrive, SLACK  # noqa: E402

BASE = MAIN + "/replays/study/gold-v17-2026-11-14"


def local(opp):
    d = BASE + "/local-v17-vs-" + opp
    g = pd.read_csv(d + "/games.csv")
    t = pd.read_csv(d + "/turns.csv")
    e = pd.read_csv(d + "/events.csv")
    w = pd.read_csv(d + "/waves.csv")
    m = pd.DataFrame({"gid": g.gid, "oseat": g.seat, "won": g.won, "tie": g.draw, "length": g.turns, "hpEnd": g.score, "oppHpEnd": g.oppScore})
    return m, t, e, w


def arena():
    m, t, e, w = load("v17")
    m = m[m.removed == 0].copy()
    ids = set(m.gid)
    return m, t[t.gid.isin(ids)], e[e.gid.isin(ids)], w[w.gid.isin(ids)]


def measures(label, m, t, e, w):
    n = len(m)
    last = t.sort_values("t").groupby(["gid", "us"]).tail(1).set_index(["gid", "us"])
    m = m.set_index("gid")
    m["hpE"] = last.xs(1, level="us").hpAfter
    m["ohpE"] = last.xs(0, level="us").hpAfter
    m["len"] = t[t.us == 1].groupby("gid").t.max() + 1
    m["died"] = (m.hpE <= 0).astype(int)
    m["killed"] = (m.ohpE <= 0).astype(int)
    m["race"] = ((m.len >= 250) & (m.died == 0) & (m.killed == 0)).astype(int)
    m["margin"] = (m.hpE - m.ohpE)
    r = m[m.race == 1]
    lost = r[(r.margin < 0) | ((r.margin == 0) & (r.won == 0))]
    wonr = r[(r.margin > 0) | ((r.margin == 0) & (r.won == 1))]
    u = t[t.us == 1]
    o = t[t.us == 0]
    k = w[(w.us == 1) & (w.type == "K")]
    ko = w[(w.us == 0) & (w.type == "K")]
    print("-" * 110)
    print("%s: games %d | wins %.1f%% | deaths %.1f%% kills %.1f%% | races %.1f%% (lost %d: within 3 HP %d, within 10 %d; won %d: within 3 %d, within 10 %d)" % (
        label, n, 100 * m.won.mean(), 100 * m.died.mean(), 100 * m.killed.mean(), 100 * m.race.mean(), len(lost), (lost.margin >= -3).sum(), (lost.margin >= -10).sum(),
        len(wonr), (wonr.margin <= 3).sum(), (wonr.margin <= 10).sum()))
    print("   lost races within 3 HP per 100 games: %.1f; within 10: %.1f" % (100 * (lost.margin >= -3).sum() / n, 100 * (lost.margin >= -10).sum() / n))
    print("   income t100 us %.2f them %.2f | t150 us %.2f them %.2f | mined/game us %.0f them %.0f | mines built from t50 us %.2f them %.2f | our mines lost to creeps %.2f/game" % (
        u[u.t == 100].income.mean(), o[o.t == 100].income.mean(), u[u.t == 150].income.mean(), o[o.t == 150].income.mean(), u.income.sum() / n, o.income.sum() / n,
        ((e.us == 1) & (e.kind == "MINE") & (e.event == "built") & (e.t >= 50)).sum() / n, ((e.us == 0) & (e.kind == "MINE") & (e.event == "built") & (e.t >= 50)).sum() / n,
        ((e.us == 1) & (e.kind == "MINE") & (e.event == "lost") & (e.cause == "creep")).sum() / n))
    print("   K barracks-trainings/game us %.2f them %.2f (their giants %.2f/game) | our K releases from t50: dmg %.2f, zero %.0f%%, dist %.0f, enemy towers %.2f at %.0f HP | theirs from t50: dmg %.2f, dist %.0f, our towers %.2f at %.0f HP" % (
        k.barracks.sum() / n, ko.barracks.sum() / n, w[(w.us == 0) & (w.type == "G")].barracks.sum() / n,
        k[k.t >= 50].damage.mean(), 100 * (k[k.t >= 50].damage == 0).mean(), k[k.t >= 50].dist.mean(), k[k.t >= 50].enemyTowers.mean(),
        (k[k.t >= 50].enemyTowerHp / k[k.t >= 50].enemyTowers.replace(0, np.nan)).mean(),
        ko[ko.t >= 50].damage.mean(), ko[ko.t >= 50].dist.mean(), ko[ko.t >= 50].enemyTowers.mean(), (ko[ko.t >= 50].enemyTowerHp / ko[ko.t >= 50].enemyTowers.replace(0, np.nan)).mean()))
    print("   HP to knights per game: we lose %.1f (0-49 %.1f, 50-199 %.1f, 200+ %.1f); we deal %.1f (0-49 %.1f, 50-199 %.1f, 200+ %.1f)" % (
        u.kd.sum() / n, u[u.t < 50].kd.sum() / n, u[(u.t >= 50) & (u.t < 200)].kd.sum() / n, u[u.t >= 200].kd.sum() / n,
        o.kd.sum() / n, o[o.t < 50].kd.sum() / n, o[(o.t >= 50) & (o.t < 200)].kd.sum() / n, o[o.t >= 200].kd.sum() / n))
    # end game
    U, O, WK, WO, BK = game_tables(t, e, w)
    ex = []
    for gid in lost.index:
        uu, oo = U[gid], O[gid]
        a, _ = simulate(uu, oo, WK.get(gid), BK.get(gid, []), 190, "actual")
        g_, _ = simulate(uu, oo, WK.get(gid), BK.get(gid, []), 190, "greedy")
        seat = m.oseat[gid]
        mg = -m.margin[gid]
        need = max(1, mg if seat == 0 else mg + 1)
        ex.append({"gid": gid, "extra": sum(1 for x in g_ if x[2]) - sum(1 for x in a if x[2]), "need": need, "gold249": uu.gold.get(249), "dealt190": oo[oo.index >= 190].kd.sum(),
                   "kd190": uu[uu.index >= 190].kd.sum()})
    ex = pd.DataFrame(ex)
    if len(ex):
        print("   lost races: gold at 249 >= 80 in %.0f%%; an extra in-time release under the greedy replay in %d (%.0f%%); of them need <= 3 HP: %d (%.1f per 100 games; the arena's v17: 11 = 4.1); we dealt 0 HP from turn 190 in %.0f%%; our kd from 190 %.2f, dealt %.2f" % (
            100 * (ex.gold249 >= 80).mean(), (ex.extra >= 1).sum(), 100 * (ex.extra >= 1).mean(), ((ex.extra >= 1) & (ex.need <= 3)).sum(), 100 * ((ex.extra >= 1) & (ex.need <= 3)).sum() / n,
            100 * (ex.dealt190 == 0).mean(), ex.kd190.mean(), ex.dealt190.mean()))
    # the mass of the two-barracks releases
    rows = []
    for r_ in k[(k.t >= 50)].itertuples():
        oo = O[r_.gid]
        if r_.t not in oo.index or oo.index.max() < r_.t + 35:
            continue
        ex_, ey_ = oo.qx[r_.t], oo.qy[r_.t]
        live = [b for b in BK.get(r_.gid, []) if b["from"] <= r_.t <= b["to"]]
        ds = sorted(math.hypot(b["x"] - ex_, b["y"] - ey_) for b in live)
        win = oo[(oo.index > r_.t) & (oo.index <= r_.t + 35)]
        rows.append({"nb": r_.barracks, "gap": ds[-1] - ds[0] if ds else np.nan, "damage": r_.damage, "peak": win.k250.max(), "kct": win.k250.sum()})
    D = pd.DataFrame(rows)
    two = D[D.nb == 2]
    one = D[D.nb == 1]
    if len(two):
        print("   our releases from t50 (full window): one barracks n=%d dmg %.2f peak>=5 %.0f%%; two barracks n=%d dmg %.2f (per barracks %.2f) peak>=5 %.0f%%, gap %.0f; two-barracks by gap <300: n=%d dmg %.2f peak>=5 %.0f%% | >=300: n=%d dmg %.2f peak>=5 %.0f%%" % (
            len(one), one.damage.mean(), 100 * (one.peak >= 5).mean(), len(two), two.damage.mean(), two.damage.mean() / 2, 100 * (two.peak >= 5).mean(), two.gap.mean(),
            (two.gap < 300).sum(), two[two.gap < 300].damage.mean(), 100 * (two[two.gap < 300].peak >= 5).mean(),
            (two.gap >= 300).sum(), two[two.gap >= 300].damage.mean(), 100 * (two[two.gap >= 300].peak >= 5).mean()))


if __name__ == "__main__":
    measures("ARENA v17 (Gold placements)", *arena())
    for opp in ("v16", "rival1", "rival", "field"):
        measures("LOCAL v17 vs " + opp, *local(opp))
