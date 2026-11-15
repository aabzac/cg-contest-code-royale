"""(4, geometry) Where towers 1 and 2 stand relative to the enemy's first knight barracks: association with the HP lost
to knights on turns 0-49 at equal wave, the room the map leaves, checks against confounds. v15-v17 pooled and apart.
Usage: python -B -I a5geo.py"""
import math
import os
import pickle
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SCALE, boot, load, logit, mean, med, ols, q, se, show

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
GEO = pickle.load(open(os.path.join(HERE, "geo.pkl"), "rb"))
ALL = []
for ver in ("v15", "v16", "v17"):
    for g in load(ver):
        if g["removed"] or g["gid"] not in GEO:
            continue
        g.update(GEO[g["gid"]])
        g["has"] = g["c1"] is not None and g["c1"] < 50
        g["arr"] = g["c1"] if g["has"] else 50
        g["lead2"] = g["arr"] - g["tw2"]
        g["gap12"] = g["tw2"] - g["tw1"]
        g["eLat"] = abs(g["eBk1_latUs"]) if g["eBk1_latUs"] is not None else None
        ALL.append(g)
print("games with geometry: %d (%s)" % (len(ALL), Counter(g["ver"] for g in ALL)))
R = [g for g in ALL if g["has"] and g["eRel1"] is not None and g["eBk1"] is not None and g["eRel2"] is not None and g["back2"] is not None]
print("regressed (contact before 50, enemy barracks, two enemy releases): %d" % len(R))


def reg(rows, cols, yk="kd0_49", name="", quiet=False):
    y = np.array([g[yk] for g in rows], float)
    X = np.column_stack([np.ones(len(rows))] + [np.array([f(g) for g in rows], float) for _, f in cols])
    b, s, r2 = ols(X, y)
    if not quiet:
        print("   %s: R2 %.3f, n %d" % (name, r2, len(rows)))
        show(["const"] + [n for n, _ in cols], b, s)
    return b, s, r2


V = [("isV16", lambda g: 1.0 if g["ver"] == "v16" else 0.0), ("isV17", lambda g: 1.0 if g["ver"] == "v17" else 0.0)]
U = [("oppRating", lambda g: g["rating"]), ("startHp/10", lambda g: g["startHp"] / 10), ("seat", lambda g: g["seat"]), ("eRel1 (turn)", lambda g: g["eRel1"]), ("d(home,eB)/100", lambda g: g["d_home_eB"] / 100),
     ("eLat/100", lambda g: g["eLat"] / 100), ("eRel2-eRel1 (cap 20)", lambda g: min(g["eRel2"] - g["eRel1"], 20)), ("eKn35/4", lambda g: g["eKn35"] / 4), ("eKn50-35 /4", lambda g: (g["eKn50"] - g["eKn35"]) / 4)]
T = [("tw1 (turn)", lambda g: g["tw1"]), ("gap tw1->tw2", lambda g: g["gap12"])]
GEOM = [("adv1 = d(home,eB)-d(tw1,eB) /100", lambda g: (g["d_home_eB"] - g["s1_eB"]) / 100), ("back2 = d(tw2,eB)-d(tw1,eB) /100", lambda g: g["back2"] / 100), ("d12/100", lambda g: g["d12"] / 100)]

print("\n== descriptive (pooled) ==")
for k, lab in (("back2", "back2: tower 2 farther from the enemy barracks than tower 1 by"), ("xback2", "xback2: tower 2 nearer our back (short) edge than tower 1 by"), ("d12", "distance tower 1 - tower 2"), ("room2", "room2: best free alternative's back less the chosen (walk <= +1 turn, within 450 of tower 1)"),
               ("room2_same", "room2 at no extra walk"), ("room1", "room1: farthest-from-barracks alternative for tower 1 less the chosen (walk <= +1 turn)"), ("room1_same", "room1 at no extra walk"), ("n_alt2", "alternatives for tower 2"), ("n_alt1", "alternatives for tower 1"),
               ("t1d", "tower-1 decision turn"), ("t2d", "tower-2 decision turn"), ("w1", "walk to tower 1 (turns)"), ("w2", "walk to tower 2 (turns)")):
    xs = [g[k] for g in R if g[k] is not None]
    print("  %-88s mean %7.1f sd %6.1f q10 %6.0f q25 %6.0f median %6.0f q75 %6.0f q90 %6.0f" % (lab, mean(xs), float(np.std(xs)), q(xs, 10), q(xs, 25), med(xs), q(xs, 75), q(xs, 90)))
print("  back2 < 0 (tower 2 nearer the enemy barracks): %.0f%%; < -100: %.0f%%; > +100: %.0f%%" % (100 * mean([g["back2"] < 0 for g in R]), 100 * mean([g["back2"] < -100 for g in R]), 100 * mean([g["back2"] > 100 for g in R])))
print("  room2 >= 100: %.0f%%; >= 200: %.0f%%; room2_same >= 100: %.0f%%; room1 >= 100: %.0f%%; room1_same >= 100: %.0f%%" % (100 * mean([g["room2"] >= 100 for g in R]), 100 * mean([g["room2"] >= 200 for g in R]), 100 * mean([g["room2_same"] >= 100 for g in R]),
      100 * mean([g["room1"] >= 100 for g in R]), 100 * mean([g["room1_same"] >= 100 for g in R])))
print("  enemy barracks already built at the tower-1 decision: %.0f%%; at the tower-2 decision: %.0f%%" % (100 * mean([g["eB_known_t1d"] for g in R]), 100 * mean([g["eB_known_t2d"] for g in R])))
print("  tower-2 decision: the first other-site BUILD after tower 1 targets the tower-2 site in %.0f%%; what: %s; knights within 800 at the decision: %.0f%%, within 500: %.0f%%, within 250: %.0f%%" % (
    100 * mean([g["t2d_site_is_tw2"] for g in R]), Counter(g["t2d_what"] for g in R).most_common(3), 100 * mean([g["t2d_k800"] > 0 for g in R]), 100 * mean([g["t2d_k500"] > 0 for g in R]), 100 * mean([g["t2d_k250"] > 0 for g in R])))
x = np.array([g["back2"] for g in R]); y = np.array([g["xback2"] for g in R]); z = np.array([g["yback2"] for g in R])
print("  corr(back2, xback2) %.2f; corr(back2, yback2) %.2f; corr(back2, lead2) %.2f; corr(back2, eLat) %.2f; corr(back2, d(home,eB)) %.2f; corr(back2, rating) %.2f; corr(back2, eRel1) %.2f" % (
    np.corrcoef(x, y)[0, 1], np.corrcoef(x, z)[0, 1], np.corrcoef(x, [g["lead2"] for g in R])[0, 1], np.corrcoef(x, [g["eLat"] for g in R])[0, 1], np.corrcoef(x, [g["d_home_eB"] for g in R])[0, 1],
    np.corrcoef(x, [g["rating"] for g in R])[0, 1], np.corrcoef(x, [g["eRel1"] for g in R])[0, 1]))

print("\n== kd0_49 by back2 band (pooled; games, HP, SE, won, contact turn, lead2, release dist) ==")
for lo, hi in ((-999, -150), (-150, -50), (-50, 50), (50, 150), (150, 999)):
    s_ = [g for g in R if lo <= g["back2"] < hi]
    print("  back2 %5d..%4d: %3d games  kd0_49 %5.1f (SE %.1f)  kd25 %4.1f  won %3.0f%%  contact %.1f  lead2 %+.1f  eRel1Dist %.0f  d(home,eB) %.0f  rating %.2f  knights' HP at contact %.0f  T at contact %.2f" % (
        lo, hi, len(s_), mean([g["kd0_49"] for g in s_]), se([g["kd0_49"] for g in s_]), mean([g["kd25"] for g in s_]), 100 * mean([g["won"] for g in s_]), mean([g["arr"] for g in s_]), mean([g["lead2"] for g in s_]),
        mean([g["eRel1Dist"] for g in s_]), mean([g["d_home_eB"] for g in s_]), mean([g["rating"] for g in s_]), mean([g["c1_kHpSum500"] for g in s_]), mean([g["c1_T"] for g in s_])))

print("\n== regressions, pooled v15-v17 ==")
b0, s0, r2u = reg(R, V + U, name="U: map/opponent (independent of our choices)")
b1, s1, r2t = reg(R, V + U + T, name="U + timing of towers")
b2, s2, r2g = reg(R, V + U + T + GEOM, name="U + timing + geometry of the tower sites")
print("   -> R2: U %.3f; + timing %.3f; + geometry %.3f" % (r2u, r2t, r2g))
reg(R, V + U + T + GEOM + [("contact turn", lambda g: g["arr"])], name="the same + contact turn")
reg(R, V + U + T + GEOM + [("best available back2 /100 (map)", lambda g: g["best_back2"] / 100), ("worst available back2 /100", lambda g: g["worst_back2"] / 100)], name="the same + what the map offered for tower 2")
reg(R, V + U + T + [("adv1 /100", GEOM[0][1]), ("regret2 = best available - chosen back2 /100", lambda g: g["room2"] / 100), ("best available back2 /100", lambda g: g["best_back2"] / 100)], name="chosen against the best available")
reg(R, V + U + T + GEOM + [("xback2/100 (v12's anchor direction)", lambda g: g["xback2"] / 100)], name="+ xback2")
for ver in ("v15", "v16", "v17"):
    b, s, r2 = reg([g for g in R if g["ver"] == ver], U + T + GEOM, name=ver, quiet=True)
    names = ["const"] + [n for n, _ in U + T + GEOM]
    print("   %s (n %d, R2 %.3f): %s" % (ver, sum(1 for g in R if g["ver"] == ver), r2, "; ".join("%s %+.2f (z %+.1f)" % (names[i].split(" ")[0], b[i], b[i] / s[i]) for i in range(len(names) - 5, len(names)))))
print("\n== the back2 slope by the second tower's lead (pooled; U + timing + geometry) ==")
for lab, f in (("lead2 >= 3 (tower 2 stood before the contact)", lambda g: g["lead2"] >= 3), ("lead2 0..2", lambda g: 0 <= g["lead2"] <= 2), ("lead2 < 0 (built under the contact)", lambda g: g["lead2"] < 0)):
    rows = [g for g in R if f(g)]
    b, s, r2 = reg(rows, V + U + T + GEOM, quiet=True)
    names = ["const"] + [n for n, _ in V + U + T + GEOM]
    i = names.index("back2 = d(tw2,eB)-d(tw1,eB) /100"); j = names.index("adv1 = d(home,eB)-d(tw1,eB) /100")
    print("  %-46s n %3d: back2/100 %+.2f (SE %.2f, z %+.1f); adv1/100 %+.2f (SE %.2f, z %+.1f); mean kd0_49 %.1f, mean back2 %.0f" % (lab, len(rows), b[i], s[i], b[i] / s[i], b[j], s[j], b[j] / s[j], mean([g["kd0_49"] for g in rows]), mean([g["back2"] for g in rows])))
print("\n== by the enemy barracks' distance from our home (pooled) ==")
for lab, f in (("d(home,eB) < 1100", lambda g: g["d_home_eB"] < 1100), ("1100-1400", lambda g: 1100 <= g["d_home_eB"] < 1400), (">= 1400", lambda g: g["d_home_eB"] >= 1400)):
    rows = [g for g in R if f(g)]
    b, s, r2 = reg(rows, V + U + T + GEOM, quiet=True)
    names = ["const"] + [n for n, _ in V + U + T + GEOM]
    i = names.index("back2 = d(tw2,eB)-d(tw1,eB) /100"); j = names.index("adv1 = d(home,eB)-d(tw1,eB) /100")
    print("  %-22s n %3d: back2/100 %+.2f (SE %.2f, z %+.1f); adv1/100 %+.2f (SE %.2f, z %+.1f); mean kd0_49 %.1f" % (lab, len(rows), b[i], s[i], b[i] / s[i], b[j], s[j], b[j] / s[j], mean([g["kd0_49"] for g in rows])))

# the win at equal rating
y = np.array([g["won"] for g in R], float)
cols = V + [("oppRating", lambda g: g["rating"] - 20.4), ("eRel1", lambda g: g["eRel1"] - 13), ("d(home,eB)/100", lambda g: g["d_home_eB"] / 100 - 12), ("eLat/100", lambda g: g["eLat"] / 100), ("eKn35/4", lambda g: g["eKn35"] / 4)] + T + GEOM
X = np.column_stack([np.ones(len(R))] + [np.array([f(g) for g in R], float) for _, f in cols])
b, s, ll = logit(X, y)
print("\n== logit(win) pooled, n %d ==" % len(R))
show(["const"] + [n for n, _ in cols], b, s)

# the size of the lever: what a threat-aware choice of the tower-2 site could move
i = ["const"] + [n for n, _ in V + U + T + GEOM]
slope = b2[i.index("back2 = d(tw2,eB)-d(tw1,eB) /100")]
sl_se = s2[i.index("back2 = d(tw2,eB)-d(tw1,eB) /100")]
for lab, key in (("walk <= +1 turn", "room2"), ("no extra walk", "room2_same")):
    for only_known in (False, True):
        rooms = [(g[key] if (g["eB_known_t2d"] or not only_known) else 0.0) for g in R]
        rooms17 = [(g[key] if (g["eB_known_t2d"] or not only_known) else 0.0) for g in R if g["ver"] == "v17"]
        print("  room for tower 2 (%s%s): mean %.0f units (v17 %.0f); games with >= 50: %.0f%%, >= 100: %.0f%%; at the pooled slope %.2f HP/100 (SE %.2f): %.2f HP a game over the regressed games (v17 %.2f)" % (
            lab, ", barracks known at the decision" if only_known else "", mean(rooms), mean(rooms17), 100 * mean([x >= 50 for x in rooms]), 100 * mean([x >= 100 for x in rooms]), slope, sl_se, slope * mean(rooms) / 100, slope * mean(rooms17) / 100))
