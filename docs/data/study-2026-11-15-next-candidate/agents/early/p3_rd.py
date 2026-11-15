"""The second tower against the first contact: HP by d = tower2 build turn - first contact turn (a discontinuity at d = 0?),
v17 alone and v16+v17 pooled; what the time between tower1 and tower2 is spent on; a time-budget counterfactual."""
import os
import pickle
import sys
from collections import Counter

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, boot_ci, boot_diff, logit_fit, ols, se_mean, show, ms  # noqa: E402

f17 = pickle.load(open(os.path.join(HERE, "feat2-v17.pkl"), "rb"))
f16 = pickle.load(open(os.path.join(HERE, "feat2-v16.pkl"), "rb"))
u17 = f17[f17.us == 1].copy()
u16 = f16[f16.us == 1].copy()
pool = pd.concat([u17, u16])

for label, us in (("v17", u17), ("v16", u16), ("v16+v17", pool)):
    wc = us[(us.c1 < 50) & us.tower2.notna()].copy()
    wc["d"] = wc.tower2 - wc.c1
    print("== %s: %d games with a contact before t50 and a second tower" % (label, len(wc)))
    print("| d = tower2 - c1 | games | kd 0-49 | ep1 HP | ep1 len | won | c1 | tower2 turn | eRel1 | eRel1Dist | eKn35 | rating | kd0-24 |")
    for d in range(-9, 8):
        g = wc[wc.d == d] if -9 < d < 7 else (wc[wc.d <= d] if d == -9 else wc[wc.d >= d])
        if len(g) >= 3:
            print("| %s | %d | %s | %s | %.1f | %.0f %% | %.1f | %.1f | %.1f | %.0f | %.1f | %.2f | %.2f |" % (
                ("<=%d" % d if d == -9 else ">=%d" % d if d == 7 else str(d)), len(g), ms(g.kd0_50), ms(g.ep1Hp), g.ep1Len.mean(), 100 * g.won.mean(), g.c1.mean(), g.tower2.mean(),
                g.eRel1.mean(), g.eRel1Dist.mean(), g.eKn35.mean(), g.rating.mean(), g.kd0_25.mean()))
    # local comparison at the cut: d in {-2,-1} vs {0,1}; {-3..-1} vs {0..2}
    for lo, hi in (((-2, -1), (0, 1)), ((-3, -1), (0, 2)), ((-1, -1), (0, 0))):
        a = wc[(wc.d >= lo[0]) & (wc.d <= lo[1])]
        b = wc[(wc.d >= hi[0]) & (wc.d <= hi[1])]
        ci = boot_diff(a.kd0_50.values, b.kd0_50.values)
        print("  cut: d in %s (n %d): %.2f HP; d in %s (n %d): %.2f HP; difference %+.2f (%.2f..%.2f); c1 %.1f vs %.1f; eRel1Dist %.0f vs %.0f; eKn35 %.1f vs %.1f; rating %.2f vs %.2f; won %.0f vs %.0f %%" % (
            lo, len(a), a.kd0_50.mean(), hi, len(b), b.kd0_50.mean(), b.kd0_50.mean() - a.kd0_50.mean(), ci[0], ci[1], a.c1.mean(), b.c1.mean(),
            a.eRel1Dist.mean(), b.eRel1Dist.mean(), a.eKn35.mean(), b.eKn35.mean(), a.rating.mean(), b.rating.mean(), 100 * a.won.mean(), 100 * b.won.mean()))
    # regression: kd0_50 ~ after(d>=0) + d (linear each side) + c1 + eRel1Dist + eKn35 + eKn50 + rating + startHp
    w2 = wc[(wc.d >= -8) & (wc.d <= 6)].copy()
    w2["after"] = (w2.d >= 0).astype(float)
    w2["dneg"] = np.where(w2.d < 0, w2.d, 0)
    w2["dpos"] = np.where(w2.d >= 0, w2.d, 0)
    for cols in (["after"], ["after", "dneg", "dpos"], ["after", "dneg", "dpos", "c1", "eRel1Dist", "eKn35", "eKn50", "rating", "startHp"],
                 ["after", "c1", "eRel1", "eRel1Dist", "eKn35", "eKn50", "rating", "startHp", "tower2"]):
        x = w2.dropna(subset=cols)
        b, se, names, r2 = ols(x[cols].values, x.kd0_50.values, cols)
        print("  OLS kd0-49 ~ %s (n %d, R2 %.3f): after = %+.2f +- %.2f" % (" + ".join(cols), len(x), r2, b[1], se[1]))
    # the same for winning (logit) at equal rating
    for cols in (["rating", "after"], ["rating", "after", "c1", "eRel1Dist", "eKn35", "eKn50", "startHp"]):
        x = w2.dropna(subset=cols)
        b, se, names, ll = logit_fit(x[cols].values, x.won.values, cols)
        print("  logit won ~ %s (n %d): after = %+.3f +- %.3f (z %+.2f)" % (" + ".join(cols), len(x), b[2], se[2], b[2] / se[2]))
    print()

# ---- what the turns between tower1 and tower2 go to (v17)
us = u17
ok = us[us.tower1.notna() & us.tower2.notna()].copy()
ok["gap12"] = ok.tower2 - ok.tower1
print("== v17: from the first tower to the second")
print("  tower1 turn %s; tower2 turn %s; gap %s" % (ms(ok.tower1), ms(ok.tower2), ms(ok.gap12)))
print("  gap distribution:", sorted(Counter(ok.gap12.astype(int)).items()))
print("  distance between tower1 and tower2 sites: mean %.0f, q10/50/90 %s" % (ok.t1t2Dist.mean(), np.percentile(ok.t1t2Dist.dropna(), [10, 50, 90]).round(0)))
print("  tower1 first at >=700: %s ; tower2 turn - tw1_700: %s" % (ms(ok.tw1_700), ms(ok.tower2 - ok.tw1_700)))
# raw turns: what she does on each turn between tower1 and tower2
import pickle as pk
t, e, w = pk.load(open(os.path.join(HERE, "raw-v17.pkl"), "rb"))
t = t[(t.us == 1) & (t.t < 60)]
tg = {k: v.sort_values("t") for k, v in t.groupby("gid")}
acts = Counter()
tops_before_leave = []
walk_turns = []
tw1hp_at_leave = []
leave_turn = {}
for r in ok.itertuples():
    q = tg[r.gid]
    seg = q[(q.t > r.tower1) & (q.t < r.tower2)]
    n_top = 0
    n_walk = 0
    lt = None
    for z in seg.itertuples():
        if z.cmd == "B" and z.what == "TOWER" and z.touch == z.site and z.targetKind == "T":
            a = "topup"; n_top += 1
        elif z.cmd == "B" and z.what == "TOWER" and z.touch != z.site:
            a = "walk>tower(new)" if z.targetKind == "F" else "walk>tower(own)"; n_walk += 1
            if lt is None:
                lt = z.t
        elif z.cmd == "M":
            a = "kite" if z.k250 > 0 else "move"
            n_walk += 1
            if lt is None:
                lt = z.t
        elif z.cmd == "B" and z.what == "MINE":
            a = "mine(touch)" if z.touch == z.site else "walk>mine"
        else:
            a = "other:" + str(z.what)
        acts[a] += 1
    tops_before_leave.append(n_top)
    walk_turns.append(n_walk)
    leave_turn[r.gid] = lt if lt is not None else r.tower2
n = len(ok)
print("  turns between tower1 and tower2 by activity (a game):", ", ".join("%s %.2f" % (k, v / n) for k, v in acts.most_common()))
print("  top-ups of tower1 before tower2: mean %.2f, dist %s" % (np.mean(tops_before_leave), sorted(Counter(tops_before_leave).items())))
print("  walking/moving turns before tower2: mean %.2f, dist %s" % (np.mean(walk_turns), sorted(Counter(walk_turns).items())))
ok["tops"] = tops_before_leave
ok["walk"] = walk_turns
ok["leave"] = ok.gid.map(leave_turn)
ok["d"] = ok.tower2 - ok.c1
wc = ok[ok.c1 < 50].copy()

# ---- the time-budget counterfactual: if she left tower1 k turns earlier (k fewer top-ups), tower2 would stand k turns earlier.
print("\n== v17: the time budget. If tower2 stood k turns earlier (k fewer top-ups of tower1 before the walk):")
print("  now: tower2 before the contact (d <= -1) in %d of %d games with a contact (%.0f %%), on/after in %d (%.0f %%)" % (
    (wc.d <= -1).sum(), len(wc), 100 * (wc.d <= -1).mean(), (wc.d >= 0).sum(), 100 * (wc.d >= 0).mean()))
for k in (1, 2, 3, 4):
    can = wc[(wc.d >= 0) & (wc.tops >= k)]
    conv = can[can.d - k <= -1]
    print("  k=%d: of the %d games with d >= 0, %d have >= %d top-ups to skip, %d would move to d <= -1 (%.1f %% of all 270 games); their kd0-49 now %.2f" % (
        k, (wc.d >= 0).sum(), len(can), k, len(conv), 100 * len(conv) / 270.0, conv.kd0_50.mean() if len(conv) else float("nan")))
print("  top-ups by d group: d<=-1: %.2f, d>=0: %.2f; walk turns: %.2f vs %.2f; tower1 turn: %.1f vs %.1f; leave turn %.1f vs %.1f" % (
    wc[wc.d <= -1].tops.mean(), wc[wc.d >= 0].tops.mean(), wc[wc.d <= -1].walk.mean(), wc[wc.d >= 0].walk.mean(), wc[wc.d <= -1].tower1.mean(), wc[wc.d >= 0].tower1.mean(),
    wc[wc.d <= -1].leave.mean(), wc[wc.d >= 0].leave.mean()))
# When does the information arrive? The enemy's knights are on the board (k800 within reach / eKnights>0) vs the leave turn
t_all = pk.load(open(os.path.join(HERE, "raw-v17.pkl"), "rb"))[0]
t_all = t_all[(t_all.us == 1) & (t_all.t < 60)]
firstKn = t_all[t_all.eKnights > 0].groupby("gid").t.min()
wc["firstKn"] = wc.gid.map(firstKn)
print("  first turn enemy knights on the board: %s; leave turn %s; c1 %s; knights visible before she leaves tower1 in %.0f %% of games; warning (c1 - firstKn) %s" % (
    ms(wc.firstKn), ms(wc.leave), ms(wc.c1), 100 * (wc.firstKn < wc.leave).mean(), ms(wc.c1 - wc.firstKn)))
g = wc[wc.d >= 0]
print("  in the %d games with d >= 0: knights on board at %s, she leaves tower1 at %s, c1 %s, tower2 %s; knights were visible >= 3 turns before she left in %.0f %%, eRel1 before tower1 built in %.0f %%" % (
    len(g), ms(g.firstKn), ms(g.leave), ms(g.c1), ms(g.tower2), 100 * (g.firstKn <= g.leave - 3).mean(), 100 * (g.eRel1 < g.tower1).mean()))
print("  d >= 0 games: tower1 HP at the moment she leaves is >= 700 in ?: top-ups dist", sorted(Counter(g.tops).items()))
pickle.dump(ok[["gid", "tops", "walk", "leave", "d"]], open(os.path.join(HERE, "gap-v17.pkl"), "wb"))
