"""Levers on the release moment, v17's Gold games (v16 beside):
  B. the enemy queen off her towers: her cover (own towers covering her, towersCov on her rows) over time, its persistence over a
     knight's walk, the damage of our releases by her cover within a game (game fixed effects), the held turns (TRAIN_SYNC waiting with
     80-159 gold and both barracks idle) on which she was exposed;
  C. the kill shot: held turns with the enemy queen low; lost games in which she ended low;
  D. the release when the enemy has no knights out / when our release would meet theirs (not judged)."""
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


def bars_at(G, t):
    return [b for b in G["bars"] if b["from"] <= t < b["to"]]


def bdist(G, b, t):
    t = min(t, len(G["oqx"]) - 1)
    return math.hypot(b["x"] - G["oqx"][t], b["y"] - G["oqy"][t])


for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    GT = pd.read_pickle(os.path.join(HERE, "gt-%s.pkl" % ver))
    wx = pd.read_pickle(os.path.join(HERE, "waves-%s.pkl" % ver)).merge(m[["gid", "res", "rating"]], on="gid")
    n = len(m)
    print("=" * 20, ver)
    o = t[t.us == 0].merge(m[["gid", "res", "rating"]], on="gid")
    print("B1. The enemy queen's cover (her own towers covering her) by phase: share of turns at 0 / 1 / 2 / 3 / 4+")
    for lo, hi in ((50, 100), (100, 150), (150, 200), (200, 250)):
        x = o[(o.t >= lo) & (o.t < hi)]
        print("   t%3d-%3d: %s | mean %.2f | her towers %.2f" % (lo, hi - 1, " ".join("%.0f%%" % (100 * v) for v in [(x.towersCov == 0).mean(), (x.towersCov == 1).mean(), (x.towersCov == 2).mean(), (x.towersCov == 3).mean(), (x.towersCov >= 4).mean()]), x.towersCov.mean(), x["T"].mean()))
    for lab, x in (("lost races", o[o.res.isin(["lost race", "tie-lost"])]), ("won races", o[o.res == "won race"]), ("lost deaths", o[o.res == "lost death"]), ("rated 22+", o[o.rating >= 22]), ("rated <20", o[o.rating < 20])):
        y = x[(x.t >= 50)]
        print("   from t50, %-12s: cover<=1 on %.1f%% of turns, 0 on %.1f%%; mean %.2f" % (lab, 100 * (y.towersCov <= 1).mean(), 100 * (y.towersCov == 0).mean(), y.towersCov.mean()))
    # persistence: cover at t vs at t+11 (a forward release's walk) and t+16
    oo = o[["gid", "t", "towersCov", "hp"]].copy()
    for L in (11, 16):
        s = oo.copy()
        s["t"] = s.t - L
        j = oo.merge(s, on=["gid", "t"], suffixes=("", "_arr"))
        j = j[j.t >= 50]
        a = j[j.towersCov <= 1]
        b = j[j.towersCov >= 3]
        print("B2. persistence over %d turns (from t50): P(cover<=1 at t+%d | <=1 at t) = %.2f (n=%d); P(<=1 at t+%d | >=3 at t) = %.2f; P(<=2 | <=1) = %.2f; base rate <=1: %.2f" % (
            L, L, (a.towersCov_arr <= 1).mean(), len(a), L, (b.towersCov_arr <= 1).mean(), (a.towersCov_arr <= 2).mean(), (j.towersCov <= 1).mean()))
    # damage by cover at release within a game (game fixed effects)
    k = wx[(wx.type == "K") & (wx.us == 1) & (wx.t >= 50)].copy()
    k["low0"] = (k.cov0 <= 1).astype(int)
    k["lowA"] = (k.covArr <= 1).astype(int)
    print("B3. our releases from t50: damage by her cover at the release: <=1: n=%d dmg %s; >=2: n=%d dmg %s" % (k.low0.sum(), fm(k[k.low0 == 1].xdmg), (1 - k.low0).sum(), fm(k[k.low0 == 0].xdmg)))
    print("    of the releases at cover<=1, she is at <=1 at the arrival in %.0f%%; damage then %.2f, else %.2f" % (
        100 * k[k.low0 == 1].lowA.mean(), k[(k.low0 == 1) & (k.lowA == 1)].xdmg.mean(), k[(k.low0 == 1) & (k.lowA == 0)].xdmg.mean()))
    # within-game: games with both kinds of release
    d = []
    for gid, g in k.groupby("gid"):
        if g.low0.nunique() == 2:
            d.append(g[g.low0 == 1].xdmg.mean() - g[g.low0 == 0].xdmg.mean())
    print("    within a game (games with both kinds, n=%d): damage at cover<=1 less at cover>=2: %s" % (len(d), fm(d)))
    for lab, x in (("lost races", k[k.res.isin(["lost race", "tie-lost"])]), ("won races", k[k.res == "won race"])):
        print("    %-10s: at cover<=1 n=%d (%.0f%%) dmg %.2f; at >=2 n=%d dmg %.2f; by dist<800: low %.2f (n=%d) high %.2f (n=%d)" % (
            lab, x.low0.sum(), 100 * x.low0.mean(), x[x.low0 == 1].xdmg.mean(), (1 - x.low0).sum(), x[x.low0 == 0].xdmg.mean(),
            x[(x.low0 == 1) & (x.dist < 800)].xdmg.mean(), ((x.low0 == 1) & (x.dist < 800)).sum(), x[(x.low0 == 0) & (x.dist < 800)].xdmg.mean(), ((x.low0 == 0) & (x.dist < 800)).sum()))
    # held turns: two barracks standing, none training (last release >= 5 turns ago), gold 80..159
    rows = []
    for g in m.itertuples():
        G = GT[g.gid]
        T = G["T"]
        rel = sorted(x[0] for x in G["rel"])
        ri = 0
        last = -100
        for tt_ in range(50, T + 1):
            while ri < len(rel) and rel[ri] < tt_:
                last = rel[ri]
                ri += 1
            bb = bars_at(G, tt_)
            if len(bb) >= 2 and tt_ - last >= 5 and 80 <= G["gold"][tt_] < 160:
                dmin = min(bdist(G, b, tt_) for b in bb)
                arr = min(T, tt_ + lagmin(dmin))
                rows.append((g.gid, tt_, G["ocov"][tt_], G["ocov"][arr], G["ohp"][tt_], G["hp"][tt_], dmin, g.res, tt_ + lagmin(dmin) <= T))
    H = pd.DataFrame(rows, columns=["gid", "t", "cov", "covArr", "ohp", "hp", "dmin", "res", "intime"])
    print("B4. held turns (two barracks idle, gold 80-159) from t50: %d (%.1f/game); the enemy queen at cover<=1 on %.1f%% of them (0: %.1f%%); nearest barracks %.0f away (median)" % (
        len(H), len(H) / n, 100 * (H["cov"] <= 1).mean(), 100 * (H["cov"] == 0).mean(), H.dmin.median()))
    hg = H.groupby("gid").agg(held=("t", "size"), low=("cov", lambda s: (s <= 1).sum()), near=("dmin", lambda s: (s < 500).sum()))
    print("    games with held turns: %d; with a held turn at cover<=1: %d (%.0f%% of all games), mean %.1f such turns in them; with a held turn and her within 500 of a barracks: %d" % (
        len(hg), (hg.low > 0).sum(), 100 * (hg.low > 0).sum() / n, hg[hg.low > 0].low.mean(), (hg.near > 0).sum()))
    # episodes: first held turn at cover<=1 in each held stretch (a stretch = consecutive held turns)
    H = H.sort_values(["gid", "t"])
    H["stretch"] = ((H.t - H.groupby("gid").t.shift(1)) != 1).cumsum()
    st = H.groupby("stretch").agg(gid=("gid", "first"), n=("t", "size"), t0=("t", "min"), anylow=("cov", lambda s: int((s <= 1).any())), res=("res", "first"),
                                  minohp=("ohp", "min"))
    print("    held stretches: %d (%.2f/game), mean length %.1f turns; with a turn at cover<=1: %.0f%%" % (len(st), len(st) / n, st.n.mean(), 100 * st.anylow.mean()))
    for lab, x in (("lost races", st[st.res.isin(["lost race", "tie-lost"])]), ("won races", st[st.res == "won race"]), ("lost deaths", st[st.res == "lost death"])):
        ng = m[m.res.isin(["lost race", "tie-lost"])].shape[0] if lab == "lost races" else (m.res == ("won race" if lab == "won races" else "lost death")).sum()
        print("      %-11s: %.2f stretches/game, %.0f%% with an exposed turn -> %.2f exposure openings a game" % (lab, len(x) / ng, 100 * x.anylow.mean(), x.anylow.sum() / ng))
    # C. kill shot
    print("C. The kill shot: held turns with the enemy queen at <=10 / <=20 HP: %d / %d turns in %d / %d games; results of those games: %s" % (
        (H.ohp <= 10).sum(), (H.ohp <= 20).sum(), H[H.ohp <= 10].gid.nunique(), H[H.ohp <= 20].gid.nunique(),
        m[m.gid.isin(H[H.ohp <= 20].gid.unique())].res.value_counts().to_dict()))
    lostg = m[(m.won == 0) & (m.removed == 0)]
    print("   lost games (n=%d) by the enemy queen's HP at the end: <=5: %d, <=10: %d, <=20: %d (deaths among them: %d, %d, %d)" % (
        len(lostg), (lostg.oppHpEnd <= 5).sum(), (lostg.oppHpEnd <= 10).sum(), (lostg.oppHpEnd <= 20).sum(),
        ((lostg.oppHpEnd <= 5) & (lostg.died == 1)).sum(), ((lostg.oppHpEnd <= 10) & (lostg.died == 1)).sum(), ((lostg.oppHpEnd <= 20) & (lostg.died == 1)).sum()))
    x = lostg[lostg.oppHpEnd <= 20]
    hh = H[H.gid.isin(x.gid) & (H.ohp <= 20) & H.intime]
    print("   of the %d lost games with her at <=20 at the end: %d had held turns (in time) with her at <=20: mean %.1f such turns; her HP at the end in them: %s" % (
        len(x), hh.gid.nunique(), hh.groupby("gid").size().mean() if len(hh) else 0, sorted(x[x.gid.isin(hh.gid)].oppHpEnd.tolist())))
    print()
