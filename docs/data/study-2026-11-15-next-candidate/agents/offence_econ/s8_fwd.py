"""The forward-first training lever, sized on v17's Gold games (v16 beside).
Each recorded double release (both barracks on one turn, 160 gold) is split by time: 'pre' = the HP the enemy queen loses before the
back barracks' knights can arrive (the forward four alone), 'post' = the rest of the exclusive window. The counterfactual spends the
same 160 gold on two forward releases. Models of a forward release's damage F:
  low   F = pre                     (the forward four do nothing after the back four arrive)
  mid   F = pre + 0.5 post
  high  F = pre + post              (the back four add nothing: the OLS reading)
New damage of a double = F_i + F_j, j drawn from the doubles of games with the same result class (lost race / won race); old = pre_i + post_i.
Flips: Monte Carlo over the draws, lost races flip when the sum of the changes >= needed; won races are lost when margin + change < 1 (seat 1)
or < 0 (seat 0).
Also: the same split on the local games (v17 against rival1, rival, field, v16)."""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, fm, se, MAIN  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def lagmin(d):
    return 5 + max(0, math.ceil((d - 60) / 100.0))


def bars_at(G, t):
    return [b for b in G["bars"] if b["from"] <= t < b["to"]]


def bdist(G, b, t):
    t = min(t, len(G["oqx"]) - 1)
    return math.hypot(b["x"] - G["oqx"][t], b["y"] - G["oqy"][t])


def game_tables(t, e, w):
    out = {}
    eb = e[(e.us == 1) & (e.kind == "BARRACKS-K")]
    wk = w[(w.us == 1) & (w.type == "K")]
    ebg = dict(list(eb.groupby("gid")))
    wkg = dict(list(wk.groupby("gid")))
    for gid, g in t.groupby("gid"):
        a = g[g.us == 1].sort_values("t")
        b = g[g.us == 0].sort_values("t")
        bars = []
        ev = ebg.get(gid)
        if ev is not None:
            ev = ev.sort_values("t")
            for r in ev[ev.event == "built"].itertuples():
                lost = ev[(ev.event == "lost") & (ev.site == r.site) & (ev.t >= r.t)]
                bars.append({"site": r.site, "x": r.x, "y": r.y, "from": r.t + 1, "to": int(lost.t.min()) if len(lost) else 10 ** 6})
        wg = wkg.get(gid)
        rel = [(int(r.t), int(r.barracks), int(r.dist)) for r in wg.itertuples()] if wg is not None else []
        out[gid] = {"T": int(a.t.max()), "gold": a.gold.values, "oqx": b.qx.values, "oqy": b.qy.values, "ocov": b.towersCov.values, "bars": bars, "rel": rel,
                    "okd": b.kd.values, "kd": a.kd.values, "ohp": b.hp.values, "hp": a.hp.values}
    return out


def doubles(GT, res, tmin=50):
    rows = []
    for gid, G in GT.items():
        T = G["T"]
        rel = sorted(G["rel"])
        for i, (t, nb, d) in enumerate(rel):
            if t < tmin:
                continue
            nxt = rel[i + 1][0] if i + 1 < len(rel) else 10 ** 9
            end = int(min(t + 35, T, nxt + 5))
            bs = sorted(bars_at(G, t), key=lambda b: bdist(G, b, t))
            if nb >= 2 and len(bs) >= 2:
                df, db = bdist(G, bs[0], t), bdist(G, bs[1], t)
                lb = lagmin(db)
                okd = G["okd"]
                pre = float(okd[t + 1:min(end, t + lb - 1) + 1].sum())
                tot = float(okd[t + 1:end + 1].sum())
                rows.append({"gid": gid, "t": t, "nb": nb, "df": df, "db": db, "pre": pre, "post": tot - pre, "tot": tot, "res": res.get(gid), "intime": int(t + lagmin(df) <= T),
                             "cov": G["ocov"][t]})
            else:
                okd = G["okd"]
                tot = float(okd[t + 1:end + 1].sum())
                rows.append({"gid": gid, "t": t, "nb": 1, "df": float(d), "db": np.nan, "pre": np.nan, "post": np.nan, "tot": tot, "res": res.get(gid), "intime": int(t + lagmin(d) <= T),
                             "cov": G["ocov"][t]})
    return pd.DataFrame(rows)


def main():
    rng = np.random.default_rng(1)
    for ver in ("v17", "v16"):
        m, t, e, w = load(ver)
        GT = pd.read_pickle(os.path.join(HERE, "gt-%s.pkl" % ver))
        res = dict(zip(m.gid, m.res))
        D = doubles(GT, res)
        n = len(m)
        dd = D[D.nb >= 2]
        print("=" * 20, ver)
        print("Our releases from t50: doubles %d (%.2f/game; in %d games), singles %d (%.2f/game)" % (len(dd), len(dd) / n, dd.gid.nunique(), (D.nb == 1).sum(), (D.nb == 1).sum() / n))
        for lab, x in (("all", dd), ("won race", dd[dd.res == "won race"]), ("lost race", dd[dd.res.isin(["lost race", "tie-lost"])]), ("won kill", dd[dd.res == "won kill"]), ("lost death", dd[dd.res == "lost death"])):
            if len(x):
                print("  doubles %-10s n=%3d (%.2f/game of that result): total %s, forward alone (pre) %s, post %s; forward dist %.0f back %.0f; zero total %.0f%%, zero pre %.0f%%" % (
                    lab, len(x), len(x) / max(1, sum(1 for g in m.itertuples() if (g.res == lab or (lab == "lost race" and g.res == "tie-lost") or lab == "all"))),
                    fm(x.tot), fm(x.pre), fm(x.post), x.df.mean(), x.db.mean(), 100 * (x.tot == 0).mean(), 100 * (x.pre == 0).mean()))
        ss = D[(D.nb == 1) & (D.t >= 100)]
        print("  singles from t100 (the back barracks alone, before the second stands): n=%d total %s dist %.0f" % (len(ss), fm(ss.tot), ss.df.mean()))
        # the lever in HP a game
        for model, rho in (("low", 0.0), ("mid", 0.5), ("high", 1.0)):
            F = dd.pre + rho * dd.post
            gain = F.mean() - (1 - rho) * dd.post.mean()
            print("  model %-4s: a forward release %.2f HP; per double %+.2f HP (%+.0f%%); per game over all games %+.2f HP" % (model, F.mean(), gain, 100 * gain / dd.tot.mean(), gain * len(dd) / n))
        # flips
        races = m[(m.race == 1) & (m.removed == 0)].copy()
        races["needed"] = np.where(races.oseat == 1, -races.margin + 1, -races.margin)
        pools = {"lost": dd[dd.res.isin(["lost race", "tie-lost"])], "won": dd[dd.res == "won race"]}
        N = 4000
        for model, rho in (("low", 0.0), ("mid", 0.5), ("high", 1.0)):
            flips = 0.0
            risk = 0.0
            dl = []
            dw = []
            for r in races.itertuples():
                cls = "won" if r.won else "lost"
                pool = pools[cls]
                Fpool = (pool.pre + rho * pool.post).values
                mine = dd[(dd.gid == r.gid) & (dd.intime == 1)]
                if not len(mine):
                    if cls == "lost":
                        dl.append(0.0)
                    else:
                        dw.append(0.0)
                    continue
                delta = np.zeros(N)
                for x in mine.itertuples():
                    delta += rng.choice(Fpool, size=N) - (1 - rho) * x.post
                if cls == "lost":
                    flips += (delta >= r.needed).mean()
                    dl.append(delta.mean())
                else:
                    need_keep = (1 if r.oseat == 1 else 0)
                    risk += ((r.margin + delta) < need_keep).mean()
                    dw.append(delta.mean())
            print("  flips, model %-4s: lost races flipped %.1f of %d (mean change %+.2f HP a lost race); won races lost %.1f of %d (mean change %+.2f); net %+.1f games = %+.2f rating points at 0.05 a game" % (
                model, flips, (races.won == 0).sum(), np.mean(dl), risk, (races.won == 1).sum(), np.mean(dw), flips - risk, 0.05 * (flips - risk)))
        # uniform-shift reference
        lost = races[races.won == 0]
        print("  reference, a uniform +k HP dealt in every lost race: " + ", ".join("+%d: %d flips" % (k_, (lost.needed <= k_).sum()) for k_ in (1, 2, 3, 4, 5, 6, 8, 10)))
        print()

    # local games
    print("Local games (v17 against each local opponent, 200 maps x 2 seats): the same split")
    for opp in ("rival1", "rival", "field", "v16"):
        d = MAIN + "/replays/study/gold-v17-2026-11-14/local-v17-vs-%s" % opp
        cache = os.path.join(HERE, "gt-local-%s.pkl" % opp)
        g = pd.read_csv(d + "/games.csv")
        if os.path.exists(cache):
            GT = pd.read_pickle(cache)
        else:
            t = pd.read_csv(d + "/turns.csv")
            e = pd.read_csv(d + "/events.csv")
            w = pd.read_csv(d + "/waves.csv")
            GT = game_tables(t, e, w)
            pd.to_pickle(GT, cache)
        res = {}
        for r in g.itertuples():
            res[r.gid] = ("won race" if r.won else "lost race") if r.turns >= 250 else ("won kill" if r.won else "lost death")
        D = doubles(GT, res)
        dd = D[D.nb >= 2]
        ng = len(g)
        ocov = np.concatenate([G["ocov"][50:] for G in GT.values()])
        print("  vs %-6s games %d won %.0f%% races %.0f%%: doubles %.2f/game total %s pre %s post %s (pre share %.0f%%); fwd dist %.0f back %.0f; singles from t100 n=%d total %.2f; her cover from t50: <=1 on %.1f%% of turns, mean %.2f" % (
            opp, ng, 100 * g.won.mean(), 100 * (g.turns >= 250).mean(), len(dd) / ng, fm(dd.tot), fm(dd.pre), fm(dd.post), 100 * dd.pre.sum() / max(1, dd.tot.sum()), dd.df.mean(), dd.db.mean(),
            ((D.nb == 1) & (D.t >= 100)).sum(), D[(D.nb == 1) & (D.t >= 100)].tot.mean(), 100 * (ocov <= 1).mean(), ocov.mean()))
        for lab in ("won race", "lost race"):
            x = dd[dd.res == lab]
            print("        %-9s doubles n=%d total %.2f pre %.2f post %.2f" % (lab, len(x), x.tot.mean(), x.pre.mean(), x.post.mean()))


if __name__ == "__main__":
    main()
