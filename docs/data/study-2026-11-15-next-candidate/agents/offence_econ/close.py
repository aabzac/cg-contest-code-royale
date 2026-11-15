"""(3) The close races: the last 60 turns on both sides, by margin, and the end-game levers (v17; v16 as a replication).

Counterfactual release policies are replayed on the recorded gold flow (earned per turn = gold[t+1] - gold[t] + 80 per barracks
released), the recorded barracks (events.csv) and the recorded enemy queen positions; nothing about the opponent changes.
A release from a barracks at distance d from the enemy queen at turn t is "in time" when t + 5 + (d - 50) / 100 <= 249 - SLACK
(5 turns of training, 100 a turn; SLACK = 2 leaves three turns of contact)."""
import os
import sys
import math

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, se  # noqa: E402

SLACK = 2
BUILD = 5


def arrive(t, d):
    return t + BUILD + max(0.0, (d - 50.0)) / 100.0


def prep(ver):
    m, t, e, w = load(ver)
    m = m[m.removed == 0].copy()
    ids = set(m.gid)
    t = t[t.gid.isin(ids)]
    e = e[e.gid.isin(ids)]
    w = w[w.gid.isin(ids)]
    m["res"] = np.where(m.died == 1, "death", np.where(m.killed == 1, "kill", np.where(m.won == 1, "wonrace", "lostrace")))
    return m, t, e, w


def game_tables(t, e, w):
    U = {g: x.set_index("t") for g, x in t[t.us == 1].groupby("gid")}
    O = {g: x.set_index("t") for g, x in t[t.us == 0].groupby("gid")}
    WK = {g: x for g, x in w[(w.us == 1) & (w.type == "K")].groupby("gid")}
    WO = {g: x for g, x in w[(w.us == 0)].groupby("gid")}
    BK = {}
    for g, x in e[(e.us == 1) & (e.kind == "BARRACKS-K")].sort_values("t").groupby("gid"):
        lst = []
        for r in x.itertuples():
            if r.event == "built":
                lst.append({"site": r.site, "x": r.x, "y": r.y, "from": r.t + 1, "to": 999})
            else:
                for b in lst:
                    if b["site"] == r.site and b["to"] == 999:
                        b["to"] = r.t
        BK[g] = lst
    return U, O, WK, WO, BK


def simulate(u, o, wk, bk, L, policy):
    """Replays our releases from turn L. policy: 'actual' (sync as coded), 'greedy' (any idle barracks as soon as 80 gold,
    nearest to the enemy queen first), 'deadline' (sync, but when the gold cannot reach the full cost before the last turn from
    which the far barracks' knights arrive in time, release what the gold covers, nearest first).
    Returns the list of (turn, dist, inTime) barracks-trainings from L on, and the gold left."""
    T = int(u.index.max())
    gold = u.gold.to_dict()
    rel = {int(r.t): int(r.barracks) for r in wk.itertuples()} if wk is not None else {}
    earned = {tt: gold[tt + 1] - gold[tt] + 80 * rel.get(tt, 0) for tt in range(L, T)}
    busy = {}
    for b in bk:
        busy[b["site"]] = -1
    for tt, nb in rel.items():
        if tt < L:
            for b in bk:
                if b["from"] <= tt <= b["to"]:
                    busy[b["site"]] = max(busy[b["site"]], tt + BUILD - 1)
    g = gold[L]
    out = []
    for tt in range(L, T + 1):
        ex, ey = o.qx.get(tt, np.nan), o.qy.get(tt, np.nan)
        live = [b for b in bk if b["from"] <= tt <= b["to"]]
        idle = [b for b in live if busy[b["site"]] < tt]
        idle.sort(key=lambda b: math.hypot(b["x"] - ex, b["y"] - ey))
        n = 0
        if policy == "actual":
            if live and len(idle) == len(live) and g >= 80 * len(live):
                n = len(idle)
        elif policy == "greedy":
            n = min(len(idle), int(g // 80))
        elif policy == "deadline":
            if live and len(idle) == len(live) and g >= 80 * len(live):
                n = len(idle)
            elif live and len(idle) == len(live) and g >= 80:
                # the turn the gold would cover every barracks, at the present earning rate (the last 10 turns' mean)
                rate = np.mean([earned.get(k, 0) for k in range(max(L, tt - 10), tt)]) if tt > L else u.income.get(tt, 0)
                need = 80 * len(live) - g
                wait = math.ceil(need / rate) if rate > 0 else 999
                far = max(math.hypot(b["x"] - ex, b["y"] - ey) for b in live)
                near = min(math.hypot(b["x"] - ex, b["y"] - ey) for b in live)
                if arrive(tt + wait, far) > 249 - SLACK and arrive(tt, near) <= 249 - SLACK:
                    n = min(len(idle), int(g // 80))
        for b in idle[:n]:
            d = math.hypot(b["x"] - ex, b["y"] - ey)
            out.append((tt, d, arrive(tt, d) <= 249 - SLACK))
            busy[b["site"]] = tt + BUILD - 1
            g -= 80
        if tt < T:
            g += earned[tt]
    return out, g


def run(ver):
    m, t, e, w = prep(ver)
    U, O, WK, WO, BK = game_tables(t, e, w)
    rows = []
    for r in m.itertuples():
        if r.race != 1 or r.res not in ("wonrace", "lostrace"):
            continue
        u, o = U[r.gid], O[r.gid]
        wk = WK.get(r.gid)
        wo = WO.get(r.gid)
        bk = BK.get(r.gid, [])
        d = {"gid": r.gid, "ver": ver, "opp": r.opp, "rating": r.rating, "oseat": r.oseat, "res": r.res, "hp": r.hpEnd, "ohp": r.oppHpEnd,
             "margin": abs(r.hpEnd - r.oppHpEnd)}
        for X in (190, 200, 220):
            d["kd%d" % X] = u[u.index >= X].kd.sum()
            d["td%d" % X] = u[u.index >= X].td.sum()
            d["dealt%d" % X] = o[o.index >= X].kd.sum()
            d["dealtT%d" % X] = o[o.index >= X].td.sum()
        d["hp190"] = u.hp.get(190)
        d["ohp190"] = o.hp.get(190)
        d["lead190"] = d["hp190"] - d["ohp190"]
        d["lead200"] = u.hp.get(200) - o.hp.get(200)
        d["gold249"] = u.gold.get(249)
        d["ogold249"] = o.gold.get(249)
        d["B249"] = u.B.get(249)
        d["inc200"] = u.income.get(200)
        d["oinc200"] = o.income.get(200)
        d["T249"] = u["T"].get(249)
        d["oT249"] = o["T"].get(249)
        d["earned190"] = u[u.index >= 190].income.sum()
        d["oearned190"] = o[o.index >= 190].income.sum()
        late = wk[wk.t >= 190] if wk is not None else pd.DataFrame(columns=["t", "barracks", "dist", "damage", "contactTurns"])
        d["rel190"] = int(late.barracks.sum()) if len(late) else 0
        d["relIn190"] = int(late[[arrive(a, b) <= 249 - SLACK for a, b in zip(late.t, late.dist)]].barracks.sum()) if len(late) else 0
        d["relLate190"] = d["rel190"] - d["relIn190"]
        d["lastRel"] = int(wk.t.max()) if wk is not None and len(wk) else -1
        olate = wo[(wo.t >= 190) & (wo.type == "K")] if wo is not None else pd.DataFrame(columns=["t", "barracks", "dist"])
        d["orel190"] = int(olate.barracks.sum()) if len(olate) else 0
        d["orelIn190"] = int(olate[[arrive(a, b) <= 249 - SLACK for a, b in zip(olate.t, olate.dist)]].barracks.sum()) if len(olate) else 0
        d["ogiants"] = int((wo.type == "G").sum()) if wo is not None else 0
        # counterfactuals
        for L in (190, 200, 150, 100):
            a, ga = simulate(u, o, wk, bk, L, "actual")
            g_, gg = simulate(u, o, wk, bk, L, "greedy")
            dl, gd = simulate(u, o, wk, bk, L, "deadline")
            d["simA%d" % L] = sum(1 for x in a if x[2])
            d["simAall%d" % L] = len(a)
            d["simG%d" % L] = sum(1 for x in g_ if x[2])
            d["simD%d" % L] = sum(1 for x in dl if x[2])
            if L == 190:
                d["simGdist"] = np.mean([x[1] for x in g_ if x[2]]) if any(x[2] for x in g_) else np.nan
                ex = [x for x in dl if x[2]]
                d["simDlist"] = ";".join("%d@%d" % (x[0], x[1]) for x in ex)
                d["simAlist"] = ";".join("%d@%d%s" % (x[0], x[1], "" if x[2] else "!") for x in a)
                d["simGlist"] = ";".join("%d@%d%s" % (x[0], x[1], "" if x[2] else "!") for x in g_)
        # check: the simulated actual policy reproduces the recorded releases from 190 on
        d["recAll190"] = d["rel190"]
        # the enemy queen's cover and HP late
        d["ocov220"] = o[o.index >= 220].towersCov.mean()
        d["cov220"] = u[u.index >= 220].towersCov.mean()
        d["contact200"] = int((u[u.index >= 200].k250 > 0).sum())
        d["ocontact200"] = int((o[o.index >= 200].k250 > 0).sum())
        rows.append(d)
    return pd.DataFrame(rows), (m, t, e, w)


def band(mg):
    return "<=3" if mg <= 3 else "4-5" if mg <= 5 else "6-10" if mg <= 10 else ">10"


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    for ver in ("v17", "v16"):
        G, _ = run(ver)
        G["band"] = G.margin.map(band)
        G.to_pickle(os.path.join(here, "close-%s.pkl" % ver))
        print("=" * 120)
        print(ver, "races", len(G), "lost", (G.res == "lostrace").sum(), "won", (G.res == "wonrace").sum())
        chk = (G.simAall190 == G.recAll190).mean()
        print("check: the replayed 'actual' policy gives the recorded number of barracks-trainings from turn 190 in %.1f%% of the races (mean sim %.2f, recorded %.2f)"
              % (100 * chk, G.simAall190.mean(), G.recAll190.mean()))
        print("\n3a. The last 60 turns by result and margin (means; HP to knights; rel = our barracks-trainings from turn 190, 'in' = arriving by turn 247)")
        hdr = "  %-9s %-5s %3s | lead190 %6s | we lose kd190 kd200 kd220 | we deal 190 200 220 | our rel/in/late | their rel/in | gold249 us/them | >=80 us | inc200 us/them | mined190+ us/them | T us/them"
        print(hdr % ("result", "band", "n", ""))
        for res in ("lostrace", "wonrace"):
            for b in ("<=3", "4-5", "6-10", ">10", "all"):
                x = G[(G.res == res)] if b == "all" else G[(G.res == res) & (G.band == b)]
                if len(x) == 0:
                    continue
                print("  %-9s %-5s %3d | %+6.1f        | %5.2f %5.2f %5.2f        | %5.2f %5.2f %5.2f    | %.2f/%.2f/%.2f  | %.2f/%.2f    | %5.1f/%5.1f     | %3.0f%%    | %.2f/%.2f      | %5.1f/%5.1f      | %.2f/%.2f" % (
                    res, b, len(x), x.lead190.mean(), x.kd190.mean(), x.kd200.mean(), x.kd220.mean(), x.dealt190.mean(), x.dealt200.mean(), x.dealt220.mean(),
                    x.rel190.mean(), x.relIn190.mean(), x.relLate190.mean(), x.orel190.mean(), x.orelIn190.mean(), x.gold249.mean(), x.ogold249.mean(),
                    100 * (x.gold249 >= 80).mean(), x.inc200.mean(), x.oinc200.mean(), x.earned190.mean(), x.oearned190.mean(), x.T249.mean(), x.oT249.mean()))
        print("\n3b. Who led at turn 190 / 200 (our HP less theirs) and what the last 60 turns changed")
        for res in ("lostrace", "wonrace"):
            x = G[G.res == res]
            print("  %s n=%d: we led at 190 in %d, level %d, behind %d; led at 200 in %d; net swing of turns 190-249 (their HP lost - ours) mean %+.2f; games where the last 60 turns changed the leader: %d" % (
                res, len(x), (x.lead190 > 0).sum(), (x.lead190 == 0).sum(), (x.lead190 < 0).sum(), (x.lead200 > 0).sum(),
                ((x.dealt190 + x.dealtT190) - (x.kd190 + x.td190)).mean(),
                ((x.lead190 > 0) & (res == "lostrace")).sum() + ((x.lead190 < 0) & (res == "wonrace")).sum()))
        print("\n3c. Counterfactual release policies on the recorded gold flow: barracks-trainings arriving by turn 247, from turn L on")
        for res in ("lostrace", "wonrace"):
            for b in ("<=3", "4-5", "6-10", ">10", "all"):
                x = G[(G.res == res)] if b == "all" else G[(G.res == res) & (G.band == b)]
                if len(x) == 0:
                    continue
                s = "  %-9s %-5s n=%3d |" % (res, b, len(x))
                for L in (190, 200, 150, 100):
                    a, g_, dl = x["simA%d" % L], x["simG%d" % L], x["simD%d" % L]
                    s += " L=%d: actual %.2f greedy %.2f (+%.2f; games with +1 or more: %d) deadline %.2f (+%.2f; games %d) |" % (
                        L, a.mean(), g_.mean(), (g_ - a).mean(), ((g_ - a) >= 1).sum(), dl.mean(), (dl - a).mean(), ((dl - a) >= 1).sum())
                print(s)
        if ver == "v17":
            print("\n3d. v17's lost races within 10 HP, one line each (L=190 replay: actual | greedy | deadline-extra; t@dist, ! = arrives too late)")
            x = G[(G.res == "lostrace") & (G.margin <= 10)].sort_values(["margin", "gid"])
            for r in x.itertuples():
                print("  %d seat %d vs %-16s %5.2f | %3d:%-3d margin %2d | lead190 %+3d | kd190 %2d dealt190 %2d | gold249 %3d B %d inc200 %d | actual %-26s | greedy %-40s | deadline+ %s" % (
                    r.gid, r.oseat, str(r.opp)[:16], r.rating, r.hp, r.ohp, r.margin, r.lead190, r.kd190, r.dealt190, r.gold249, r.B249, r.inc200, r.simAlist, r.simGlist, r.simDlist))
