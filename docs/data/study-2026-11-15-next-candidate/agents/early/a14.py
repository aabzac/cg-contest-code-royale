"""At the same contact timing (turns 22-27): one own tower against two at the first contact; HP and the win at equal rating,
with the wave's features held (v15-v17 pooled and v17). What sets one against two there: our second tower's turn.
Usage: python -B -I a14.py"""
import os, sys, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SCALE, load, logit, ols, mean, se, show
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
GEO = pickle.load(open(os.path.join(HERE, "geo.pkl"), "rb"))
for vers in (("v17",), ("v15", "v16", "v17")):
    G = [g for v in vers for g in load(v) if not g["removed"] and g["gid"] in GEO and g["c1"] is not None and 22 <= g["c1"] <= 27 and g["eRel1"] is not None and g["eBk1"] is not None]
    for g in G:
        g.update(GEO[g["gid"]])
    print("== %s: %d games with the first contact on turns 22-27 ==" % ("+".join(vers), len(G)))
    one = [g for g in G if g["c1_T"] <= 1]; two = [g for g in G if g["c1_T"] >= 2]
    for lab, S in (("one tower or none", one), ("two or more", two)):
        print("  %-18s %3d games: kd0_49 %5.1f (SE %.1f); won %3.0f%%; rating %.2f; contact t %.1f; enemy release t %.1f, d(home,eB) %.0f, knights before 35 %.1f; our tower 1 t %.1f, tower 2 t %.1f, d12 %.0f, gap %.1f; startHp %.0f" % (lab, len(S), mean([g["kd0_49"] for g in S]), se([g["kd0_49"] for g in S]),
              100 * mean([g["won"] for g in S]), mean([g["rating"] for g in S]), mean([g["c1"] for g in S]), mean([g["eRel1"] for g in S]), mean([g["d_home_eB"] for g in S]), mean([g["eKn35"] for g in S]), mean([g["tw1"] for g in S]), mean([g["tw2"] for g in S]),
              mean([g["d12"] for g in S]), mean([g["tw2"] - g["tw1"] for g in S]), mean([g["startHp"] for g in S])))
    rm = mean([g["rating"] for g in G])
    cols = [("const", lambda g: 1.0), ("oppRating", lambda g: g["rating"] - rm), ("contact turn", lambda g: g["c1"] - 24), ("enemy release turn", lambda g: g["eRel1"] - 12), ("d(home,eB)/100", lambda g: g["d_home_eB"] / 100 - 14),
            ("knights before 35 /4", lambda g: g["eKn35"] / 4 - 2), ("startHp/10", lambda g: g["startHp"] / 10 - 6), ("one tower or none at contact", lambda g: 1.0 if g["c1_T"] <= 1 else 0.0)]
    if len(vers) > 1:
        cols += [("isV16", lambda g: 1.0 if g["ver"] == "v16" else 0.0), ("isV17", lambda g: 1.0 if g["ver"] == "v17" else 0.0)]
    X = np.column_stack([np.array([f(g) for g in G], float) for _, f in cols])
    b, s, ll = logit(X, np.array([g["won"] for g in G], float))
    print("  logit(win):"); show([n for n, _ in cols], b, s)
    i = [n for n, _ in cols].index("one tower or none at contact")
    print("   -> one tower against two at the same contact turn and wave: %+.2f logit (SE %.2f) = %+.2f rating points in those games" % (b[i], s[i], b[i] * SCALE))
    b, s, r2 = ols(X, np.array([g["kd0_49"] for g in G], float))
    print("  kd0_49 (R2 %.3f): one tower %+.2f HP (SE %.2f)" % (r2, b[i], s[i]))
    # the natural experiment: our tower-2 turn as the regressor instead of the tower count
    cols2 = cols[:7] + [("our tower 2 (turn)", lambda g: g["tw2"] - 24)] + cols[8:]
    X2 = np.column_stack([np.array([f(g) for g in G], float) for _, f in cols2])
    b, s, ll = logit(X2, np.array([g["won"] for g in G], float))
    j = 7
    print("  with our tower-2 turn instead: logit(win) %+.3f per turn later (SE %.3f, z %+.1f) = %+.2f rating points a turn in those games" % (b[j], s[j], b[j] / s[j], b[j] * SCALE))
    b, s, r2 = ols(X2, np.array([g["kd0_49"] for g in G], float))
    print("                                 kd0_49 %+.2f HP per turn later (SE %.2f)" % (b[j], s[j]))
    cols3 = cols[:7] + [("our tower 1 (turn)", lambda g: g["tw1"] - 13)] + cols[8:]
    X3 = np.column_stack([np.array([f(g) for g in G], float) for _, f in cols3])
    b, s, ll = logit(X3, np.array([g["won"] for g in G], float))
    print("  with our tower-1 turn instead: logit(win) %+.3f per turn later (SE %.3f, z %+.1f)" % (b[j], s[j], b[j] / s[j]))
    b, s, r2 = ols(X3, np.array([g["kd0_49"] for g in G], float))
    print("                                 kd0_49 %+.2f HP per turn later (SE %.2f)" % (b[j], s[j]))
