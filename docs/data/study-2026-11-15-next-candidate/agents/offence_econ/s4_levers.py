"""(3) continued: the end-game levers on v17's games (v16 beside), game by game.
  held turn     our turn with >= 2 knight barracks, none training (no release in the last 5 turns), gold in [80,160): TRAIN_SYNC waits
  lagmin(d)     5 + ceil((d-60)/100): the earliest turn offset at which a knight released from distance d can hit (spawn at the end of
                t+4, first move on t+5, 100 a turn; contact at about 50-60); the queen's flight only lengthens it
  in time       t + lagmin(d) <= 249
  greedy CF     from turn X on our TRAIN is replaced by: every turn, while gold >= 80 and a barracks is idle, train the idle barracks
                nearest the enemy queen (gold path: the recorded gold, the recorded spending added back; income unchanged)
"""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, fm, se  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def lagmin(d):
    return 5 + max(0, math.ceil((d - 60) / 100.0))


def game_tables(t, e, w):
    """Per game: arrays over turns (our gold, income, enemy queen pos, hp both), our barracks with build/lost turns, our releases."""
    out = {}
    eb = e[(e.us == 1) & (e.kind == "BARRACKS-K")]
    wk = w[(w.us == 1) & (w.type == "K")]
    for gid, g in t.groupby("gid"):
        a = g[g.us == 1].sort_values("t")
        b = g[g.us == 0].sort_values("t")
        T = int(a.t.max())
        gold = a.gold.values
        bars = []
        ev = eb[eb.gid == gid].sort_values("t")
        for r in ev[ev.event == "built"].itertuples():
            lost = ev[(ev.event == "lost") & (ev.site == r.site) & (ev.t >= r.t)]
            bars.append({"site": r.site, "x": r.x, "y": r.y, "from": r.t + 1, "to": int(lost.t.min()) if len(lost) else 10 ** 6})
        rel = [(int(r.t), int(r.barracks), int(r.dist)) for r in wk[wk.gid == gid].itertuples()]
        out[gid] = {"T": T, "gold": gold, "income": a.income.values, "hp": a.hp.values, "ohp": b.hp.values, "oqx": b.qx.values, "oqy": b.qy.values,
                    "ocov": b.towersCov.values, "bars": bars, "rel": rel, "B": a.B.values, "kd": a.kd.values, "okd": b.kd.values}
    return out


def bars_at(G, t):
    return [b for b in G["bars"] if b["from"] <= t < b["to"]]


def bdist(G, b, t):
    t = min(t, len(G["oqx"]) - 1)
    return math.hypot(b["x"] - G["oqx"][t], b["y"] - G["oqy"][t])


def actual_intime(G, X):
    """Barracks-trainings from turn X that can hit before the end: by barracks distance at the release."""
    n = 0
    tot = 0
    for (t, nb, d) in G["rel"]:
        if t < X:
            continue
        bs = sorted(bars_at(G, t), key=lambda b: bdist(G, b, t))[:nb]
        for b in bs:
            tot += 1
            if t + lagmin(bdist(G, b, t)) <= G["T"]:
                n += 1
        if not bs:  # barracks table missed it: fall back on the row
            tot += nb
            n += nb if t + lagmin(d) <= G["T"] else 0
    return n, tot


def greedy(G, X, fwd_only_below=None):
    """Greedy no-sync schedule from turn X. Returns (in-time trainings, all trainings, list of (t, dist))."""
    T = G["T"]
    gold = G["gold"]
    spent = np.zeros(T + 1)
    for (t, nb, d) in G["rel"]:
        spent[t] += 80 * nb
    # income actually received on turn t: gold[t+1] - gold[t] + spent[t]
    g = float(gold[X])
    busy = {}
    for (t, nb, d) in G["rel"]:
        if t < X and t + 5 > X:
            for b in sorted(bars_at(G, t), key=lambda b: bdist(G, b, t))[:nb]:
                busy[b["site"]] = t + 5
    rels = []
    for t in range(X, T + 1):
        ready = [b for b in bars_at(G, t) if busy.get(b["site"], 0) <= t]
        ready.sort(key=lambda b: bdist(G, b, t))
        for b in ready:
            if g < 80:
                break
            g -= 80
            busy[b["site"]] = t + 5
            rels.append((t, bdist(G, b, t)))
        if t < T:
            g += gold[t + 1] - gold[t] + spent[t]
    n = sum(1 for (t, d) in rels if t + lagmin(d) <= T)
    return n, len(rels), rels


def main():
    for ver in ("v17", "v16"):
        m, t, e, w = load(ver)
        wx = pd.read_pickle(os.path.join(HERE, "waves-%s.pkl" % ver))
        cache = os.path.join(HERE, "gt-%s.pkl" % ver)
        if os.path.exists(cache):
            GT = pd.read_pickle(cache)
        else:
            GT = game_tables(t, e, w)
            pd.to_pickle(GT, cache)
        races = m[(m.race == 1) & (m.removed == 0)].copy()
        races["needed"] = np.where(races.oseat == 1, -races.margin + 1, -races.margin)
        lost = races[races.won == 0]
        won = races[races.won == 1]
        print("=" * 20, ver)

        # (a) one barracks vs two within distance bins (nearest barracks), from turn 100
        k = wx[(wx.type == "K") & (wx.us == 1) & (wx.t >= 100) & (wx.t <= 230)]
        print("a. Our releases t100-230: one barracks vs two, by the nearest releasing barracks' distance to the enemy queen (exclusive damage)")
        for lo, hi in ((0, 500), (500, 700), (700, 900), (900, 1100), (1100, 1300), (1300, 3000)):
            s = []
            for nb in (1, 2):
                x = k[(k.barracks == nb) & (k.dist >= lo) & (k.dist < hi)]
                s.append("%d barracks n=%3d dmg %s zero %.0f%% covArr %.2f" % (nb, len(x), fm(x.xdmg) if len(x) > 4 else "-", 100 * (x.xdmg == 0).mean() if len(x) else 0, x.covArr.mean() if len(x) else 0))
            print("   dist %4d-%4d: %s" % (lo, hi, " | ".join(s)))
        th = wx[(wx.type == "K") & (wx.us == 0) & (wx.t >= 100) & (wx.t <= 230)]
        print("   their releases t100-230 by distance, one barracks: " + "; ".join("%d-%d n=%d dmg %.2f" % (lo, hi, len(x), x.xdmg.mean()) for lo, hi in ((0, 500), (500, 700), (700, 900), (900, 1100), (1100, 1300), (1300, 3000))
              for x in [th[(th.barracks == 1) & (th.dist >= lo) & (th.dist < hi)]]))

        # (b) end-of-game stranding and timing, per lost race
        print("\nb. End-game per lost race (v needed HP to flip): gold at 249, since when >= 80, the last releases, greedy counterfactual from turn 190 / 215")
        rows = []
        for r in pd.concat([lost.assign(grp="lost"), won.assign(grp="won")]).itertuples():
            G = GT[r.gid]
            T = G["T"]
            gold = G["gold"]
            rel = G["rel"]
            lastrel = max([x[0] for x in rel], default=-1)
            bs = bars_at(G, T)
            nb = len(bs)
            dmin = min([bdist(G, b, T) for b in bs], default=np.nan)
            # since when gold >= 80 after the last release
            since = None
            for tt_ in range(max(lastrel + 1, 0), T + 1):
                if gold[tt_] >= 80:
                    since = tt_
                    break
            g249 = gold[T]
            # the latest turn a release from the nearest barracks would still hit
            lastok = None
            for tt_ in range(T, 150, -1):
                bb = bars_at(G, tt_)
                if bb and tt_ + lagmin(min(bdist(G, b, tt_) for b in bb)) <= T:
                    lastok = tt_
                    break
            stranded = int(g249 >= 80 and since is not None and lastok is not None and since <= lastok and nb >= 1)
            slack = (lastok - since) if stranded else np.nan
            late = [(x[0], x[1]) for x in rel if x[0] >= 190 and x[0] + lagmin(x[2]) > T]
            late_gold = 80 * sum(x[1] for x in late)
            # was 80 gold there in time before a late release? (gold >= 80 at a turn <= lastok within the 30 turns before the late release)
            late_avail = 0
            for (lt, lnb) in late:
                for tt_ in range(lt - 1, max(lt - 40, 150), -1):
                    if gold[tt_] < 80:
                        break
                    bb = bars_at(G, tt_)
                    if bb and tt_ + lagmin(min(bdist(G, b, tt_) for b in bb)) <= T:
                        late_avail = 1
                        break
            a190 = actual_intime(G, 190)
            c190 = greedy(G, 190)
            a215 = actual_intime(G, 215)
            c215 = greedy(G, 215)
            a150 = actual_intime(G, 150)
            c150 = greedy(G, 150)
            rows.append({"gid": r.gid, "grp": r.grp, "needed": r.needed if r.grp == "lost" else np.nan, "margin": r.margin, "seat": r.oseat, "rating": r.rating, "nb": nb, "dmin": dmin,
                         "g249": g249, "since": since, "lastok": lastok, "stranded": stranded, "slack": slack, "late": len(late), "late_gold": late_gold, "late_avail": late_avail,
                         "act190": a190[0], "cf190": c190[0], "act215": a215[0], "cf215": c215[0], "act150": a150[0], "cf150": c150[0],
                         "okd190": G["okd"][190:].sum(), "kd190": G["kd"][190:].sum(), "ohpEnd": r.oppHpEnd, "hpEnd": r.hpEnd})
        R = pd.DataFrame(rows)
        R["x190"] = R.cf190 - R.act190
        R["x215"] = R.cf215 - R.act215
        R["x150"] = R.cf150 - R.act150
        R.to_pickle(os.path.join(HERE, "endgame-%s.pkl" % ver))
        L = R[R.grp == "lost"]
        W = R[R.grp == "won"]
        for lab, x in (("lost needed<=3", L[L.needed <= 3]), ("lost needed<=5", L[L.needed <= 5]), ("lost needed<=10", L[L.needed <= 10]), ("lost all", L),
                       ("won |m|<=5", W[W.margin <= 5]), ("won all", W)):
            print("  %-16s n=%3d | 2 barracks at the end %d | gold249>=80: %d; stranded (80+ held since a turn from which the nearest barracks still hits): %d, median slack %.0f turns"
                  " | games with a too-late release t190+: %d (gold %0.f/game), of them 80 gold was there in time: %d" % (
                      lab, len(x), (x.nb >= 2).sum(), (x.g249 >= 80).sum(), x.stranded.sum(), x[x.stranded == 1].slack.median(), (x.late > 0).sum(), x.late_gold.mean(), x.late_avail.sum()))
            print("  %-16s       in-time barracks-trainings actual -> greedy: from t150 %.2f -> %.2f (games with +1 or more: %d, +2 or more: %d); from t190 %.2f -> %.2f (+1: %d, +2: %d); from t215 %.2f -> %.2f (+1: %d)" % (
                "", x.act150.mean(), x.cf150.mean(), (x.x150 >= 1).sum(), (x.x150 >= 2).sum(), x.act190.mean(), x.cf190.mean(), (x.x190 >= 1).sum(), (x.x190 >= 2).sum(),
                x.act215.mean(), x.cf215.mean(), (x.x215 >= 1).sum()))
        print("  lost races, needed vs extra in-time trainings under greedy from t190 (rows needed, columns extra 0/1/2+):")
        for lo, hi in ((0, 1), (2, 2), (3, 3), (4, 5), (6, 10), (11, 99)):
            x = L[(L.needed >= lo) & (L.needed <= hi)]
            print("     needed %2d-%2d n=%2d: extra0 %d, extra1 %d, extra2+ %d | stranded %d" % (lo, hi, len(x), (x.x190 <= 0).sum(), (x.x190 == 1).sum(), (x.x190 >= 2).sum(), x.stranded.sum()))

        # (c) damage distribution of an in-time late release, for the flip arithmetic
        kk = wx[(wx.type == "K") & (wx.us == 1) & (wx.t >= 170)].merge(m[["gid", "res"]], on="gid")
        kk["intime"] = [int(tt_ + lagmin(d) <= GT[g]["T"]) for g, tt_, d in zip(kk.gid, kk.t, kk.dist)]
        kk = kk[kk.intime == 1]
        print("\nc. Exclusive damage of our in-time releases from turn 170 (the flip arithmetic's draw), by result and barracks")
        for lab, x in (("all races", kk[kk.res.isin(["won race", "lost race", "tie-lost", "tie-won"])]), ("lost races", kk[kk.res.isin(["lost race", "tie-lost"])]),
                       ("lost races, 2 barracks", kk[kk.res.isin(["lost race", "tie-lost"]) & (kk.barracks == 2)]),
                       ("lost races, 1 barracks", kk[kk.res.isin(["lost race", "tie-lost"]) & (kk.barracks == 1)]),
                       ("won races, 2 barracks", kk[(kk.res == "won race") & (kk.barracks == 2)]), ("won races, 1 barracks", kk[(kk.res == "won race") & (kk.barracks == 1)])):
            if len(x):
                print("   %-24s n=%3d mean %s | P(>=1) %.2f P(>=2) %.2f P(>=3) %.2f P(>=4) %.2f P(>=5) %.2f P(>=8) %.2f P(>=10) %.2f | dist %.0f covArr %.2f" % (
                    lab, len(x), fm(x.xdmg), (x.xdmg >= 1).mean(), (x.xdmg >= 2).mean(), (x.xdmg >= 3).mean(), (x.xdmg >= 4).mean(), (x.xdmg >= 5).mean(), (x.xdmg >= 8).mean(), (x.xdmg >= 10).mean(),
                    x.dist.mean(), x.covArr.mean()))
        # flips: for each lost race with extra >= 1 under greedy(190): P(dmg >= needed) with the draw = lost races' in-time releases (2 barracks = upper bound;
        # half of it, rounded down = lower bound for 4 knights)
        draw = kk[kk.res.isin(["lost race", "tie-lost"])].xdmg.values
        draw_all = kk[kk.res.isin(["won race", "lost race", "tie-lost", "tie-won"])].xdmg.values
        for X in ("x215", "x190", "x150"):
            fl_hi = fl_lo = fl_all = 0.0
            ng = 0
            for r in L.itertuples():
                ex = getattr(r, X)
                if ex >= 1:
                    ng += 1
                    fl_hi += (draw >= r.needed).mean()
                    fl_lo += ((draw // 2) >= r.needed).mean()
                    fl_all += (draw_all >= r.needed).mean()
            print("   expected flips, greedy from %s: lost races with an extra in-time training %d; sum P(damage >= needed): %.2f (draw: a late release in lost races), %.2f (half of it: 4 knights), %.2f (draw: all races)" % (
                X[1:], ng, fl_hi, fl_lo, fl_all))
        # the risk side: won races are untouched by extra releases (more damage dealt cannot lose a race); the earlier releases under greedy from t150 change wave sizes
        print()


main()
