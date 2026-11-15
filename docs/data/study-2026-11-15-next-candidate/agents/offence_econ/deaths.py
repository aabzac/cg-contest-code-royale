"""The deaths as races to the kill: her HP when our queen dies, what our releases did in those games, the gold we held, and the
greedy replay (any idle barracks as soon as 80 gold, nearest first) counted up to the death turn. v17, v16 beside it."""
import os
import sys
import math

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean  # noqa: E402
import close  # noqa: E402
from close import prep, game_tables  # noqa: E402

BUILD = 5


def sim(u, o, wk, bk, L, policy, T):
    gold = u.gold.to_dict()
    rel = {int(r.t): int(r.barracks) for r in wk.itertuples()} if wk is not None else {}
    earned = {tt: gold[tt + 1] - gold[tt] + 80 * rel.get(tt, 0) for tt in range(L, T)}
    busy = {b["site"]: -1 for b in bk}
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
        idle = sorted([b for b in live if busy[b["site"]] < tt], key=lambda b: math.hypot(b["x"] - ex, b["y"] - ey))
        n = 0
        if policy == "actual":
            if live and len(idle) == len(live) and g >= 80 * len(live):
                n = len(idle)
        else:
            n = min(len(idle), int(g // 80))
        for b in idle[:n]:
            d = math.hypot(b["x"] - ex, b["y"] - ey)
            out.append((tt, d, tt + BUILD + max(0, d - 50) / 100 <= T - 2))
            busy[b["site"]] = tt + BUILD - 1
            g -= 80
        if tt < T:
            g += earned[tt]
    return out


for ver in ("v17", "v16"):
    m, t, e, w = prep(ver)
    U, O, WK, WO, BK = game_tables(t, e, w)
    d = m[m.res == "death"]
    rows = []
    rel = []
    for r in d.itertuples():
        u, o = U[r.gid], O[r.gid]
        T = int(u.index.max())
        wk = WK.get(r.gid)
        L = 50
        if T <= L:
            continue
        a = sim(u, o, wk, BK.get(r.gid, []), L, "actual", T)
        g_ = sim(u, o, wk, BK.get(r.gid, []), L, "greedy", T)
        late = wk[wk.t >= 100] if wk is not None else None
        if late is not None:
            rel.extend(late.damage.tolist())
        # the last 40 turns before the death
        rows.append({"gid": r.gid, "T": T + 1, "ohp": r.oppHpEnd, "gold": u.gold[T], "B": u.B[T], "inc": u.income[T], "oinc": o.income[T], "oT": o["T"][T],
                     "actual": sum(1 for x in a if x[2]), "greedy": sum(1 for x in g_ if x[2]), "recorded": int(wk[wk.t >= L].barracks.sum()) if wk is not None else 0,
                     "simAll": len(a), "ogiants": int((WO[r.gid].type == "G").sum()) if r.gid in WO else 0,
                     "dealtLast40": o[o.index > T - 40].kd.sum(), "kdLast40": u[u.index > T - 40].kd.sum(),
                     "relLast40": int(wk[wk.t > T - 40].barracks.sum()) if wk is not None else 0})
    K = pd.DataFrame(rows)
    rel = np.array(rel)
    print("=" * 100)
    print("%s deaths: %d; her HP when our queen dies: <=5 %d, <=10 %d, <=15 %d, <=20 %d, <=30 %d; mean %.1f, median %.0f" % (
        ver, len(K), (K.ohp <= 5).sum(), (K.ohp <= 10).sum(), (K.ohp <= 15).sum(), (K.ohp <= 20).sum(), (K.ohp <= 30).sum(), K.ohp.mean(), K.ohp.median()))
    print("  check: the replay's 'actual' policy gives the recorded trainings from turn 50 in %.0f%% of the deaths" % (100 * (K.simAll == K.recorded).mean()))
    print("  at the death: our gold %.0f (>=80 in %d), barracks %.2f, income %.2f; hers %.2f, her towers %.2f; her giants in %d games" % (
        K.gold.mean(), (K.gold >= 80).sum(), K.B.mean(), K.inc.mean(), K.oinc.mean(), K.oT.mean(), (K.ogiants > 0).sum()))
    print("  the last 40 turns: we lose %.1f HP to knights, deal %.1f; our barracks-trainings then %.2f" % (K.kdLast40.mean(), K.dealtLast40.mean(), K.relLast40.mean()))
    print("  our releases from turn 100 in the death games: n=%d, damage mean %.2f; P(>=3) %.2f P(>=5) %.2f P(>=10) %.2f P(>=15) %.2f P(>=20) %.2f" % (
        len(rel), rel.mean(), (rel >= 3).mean(), (rel >= 5).mean(), (rel >= 10).mean(), (rel >= 15).mean(), (rel >= 20).mean()))
    K["extra"] = K.greedy - K.actual
    print("  greedy replay from turn 50: trainings arriving 2+ turns before the death: actual %.2f, greedy %.2f; deaths with +1 or more: %d; of them her HP <=10: %d, <=20: %d" % (
        K.actual.mean(), K.greedy.mean(), (K.extra >= 1).sum(), ((K.extra >= 1) & (K.ohp <= 10)).sum(), ((K.extra >= 1) & (K.ohp <= 20)).sum()))
    exp = sum((rel >= h).mean() for h, ex in zip(K.ohp, K.extra) if ex >= 1)
    print("  expected kills-before-death from one extra release (damage drawn from these games' releases from turn 100): %.2f of %d deaths" % (exp, len(K)))
    exp1 = sum((rel >= h).mean() for h in K.ohp)
    print("  the same if EVERY death game had one more release (+80 gold in time): %.2f of %d deaths" % (exp1, len(K)))
    print("  list (her HP <= 20): " + "; ".join("%d T%d her %d gold %d B %d act %d greedy %d" % (r.gid, r.T, r.ohp, r.gold, r.B, r.actual, r.greedy) for r in K[K.ohp <= 20].sort_values("ohp").itertuples()))
