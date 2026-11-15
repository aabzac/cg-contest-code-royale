"""Is the tower-timing slope the map's compactness? The same regression with our second mine's and barracks' turns and the
opponent's second-mine turn (the symmetric map's walking distances) as controls. v15-v17 pooled. Usage: python -B -I a15.py"""
import os, sys, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SCALE, load, logit, ols, mean, se, show
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
GEO = pickle.load(open(os.path.join(HERE, "geo.pkl"), "rb"))
R = []
for v in ("v15", "v16", "v17"):
    for g in load(v):
        if g["removed"] or g["gid"] not in GEO or g["c1"] is None or g["c1"] >= 50 or g["eRel1"] is None or g["eBk1"] is None or g["eRel2"] is None or g["mine2"] is None or g["bk1"] is None:
            continue
        g.update(GEO[g["gid"]])
        if g["back2"] is None:
            continue
        g["eLat"] = abs(g["eBk1_latUs"])
        R.append(g)
print("games", len(R))
cols = [("const", lambda g: 1.0), ("isV16", lambda g: 1.0 if g["ver"] == "v16" else 0.0), ("isV17", lambda g: 1.0 if g["ver"] == "v17" else 0.0), ("oppRating", lambda g: g["rating"]), ("startHp/10", lambda g: g["startHp"] / 10), ("seat", lambda g: g["seat"]),
        ("eRel1 (turn)", lambda g: g["eRel1"]), ("d(home,eB)/100", lambda g: g["d_home_eB"] / 100), ("eLat/100", lambda g: g["eLat"] / 100), ("eRel2-eRel1 (cap 20)", lambda g: min(g["eRel2"] - g["eRel1"], 20)), ("eKn35/4", lambda g: g["eKn35"] / 4),
        ("eKn50-35 /4", lambda g: (g["eKn50"] - g["eKn35"]) / 4), ("adv1 /100", lambda g: (g["d_home_eB"] - g["s1_eB"]) / 100), ("back2 /100", lambda g: g["back2"] / 100)]
def fit(extra, name):
    cc = cols + extra
    X = np.column_stack([np.array([f(g) for g in R], float) for _, f in cc])
    b, s, r2 = ols(X, np.array([g["kd0_49"] for g in R], float))
    print("  %s (R2 %.3f): " % (name, r2) + "; ".join("%s %+.2f (z %+.1f)" % (n, b[len(cols) + i], b[len(cols) + i] / s[len(cols) + i]) for i, (n, _) in enumerate(extra)))
    bl, sl, ll = logit(X, np.array([g["won"] for g in R], float))
    print("     logit(win): " + "; ".join("%s %+.3f (SE %.3f, z %+.1f)" % (n, bl[len(cols) + i], sl[len(cols) + i], bl[len(cols) + i] / sl[len(cols) + i]) for i, (n, _) in enumerate(extra)))
fit([("tw1", lambda g: g["tw1"]), ("gap12", lambda g: g["tw2"] - g["tw1"])], "tower 1's turn and the gap")
fit([("mine2", lambda g: g["mine2"]), ("bk1 - mine2", lambda g: g["bk1"] - g["mine2"]), ("tw1 - bk1", lambda g: g["tw1"] - g["bk1"]), ("gap12", lambda g: g["tw2"] - g["tw1"])], "the opening's legs")
fit([("tw1", lambda g: g["tw1"]), ("gap12", lambda g: g["tw2"] - g["tw1"]), ("their mine2 (turn; the map's walk)", lambda g: min(g["them"]["mine2"], 15) if g["them"]["mine2"] is not None else 15)], "with the opponent's second-mine turn")
fit([("tw1", lambda g: g["tw1"]), ("gap12", lambda g: g["tw2"] - g["tw1"]), ("walk to tower 2 (turns)", lambda g: g["w2"]), ("walk to tower 1 (turns)", lambda g: g["w1"])], "with the walks")
print("  means: mine2 %.1f (sd %.1f), bk1-mine2 %.1f (sd %.1f), tw1-bk1 %.1f (sd %.1f), gap12 %.1f (sd %.1f)" % (mean([g["mine2"] for g in R]), np.std([g["mine2"] for g in R]), mean([g["bk1"] - g["mine2"] for g in R]), np.std([g["bk1"] - g["mine2"] for g in R]),
      mean([g["tw1"] - g["bk1"] for g in R]), np.std([g["tw1"] - g["bk1"] for g in R]), mean([g["tw2"] - g["tw1"] for g in R]), np.std([g["tw2"] - g["tw1"] for g in R])))
