"""Rating-model deficits by opponent style (v15+v16 Gold placement games, 540). P(win) = 1/(1+exp(-(r-s)/scale)), the model
of tools/arena_compare.py, scale 2.894 (Gold, the fallback recorded in docs/data/study-2026-11-14-v16-mines/measure.py).
r is fitted per version on its 270 games. A subset's deficit D = sum(o - p); the rating points it holds = scale * |D| / sum_all p(1-p)
(one Newton step: the rating gain if those games had scored as the model expects)."""
import math, os, pickle, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import mean, med
HERE = os.path.dirname(os.path.abspath(__file__))
arena, legend = pickle.load(open(os.path.join(HERE, "recs.pkl"), "rb"))
SCALE = 2.894
opp = {r["gid"]: r for r in arena if r["side"] == "opp"}
us = {r["gid"]: r for r in arena if r["side"] == "us"}

def fit(games):
    r = 20.0
    for _ in range(100):
        p = [1 / (1 + math.exp(-(r - s) / SCALE)) for _, s in games]
        g = sum(y - q for (y, _), q in zip(games, p)) / SCALE
        c = sum(q * (1 - q) for q in p) / SCALE ** 2
        r += g / c
    return r

rows = []
for v in ("v15", "v16"):
    gs = [(1.0 if not o["won_side"] else 0.0, o["rating"], gid) for gid, o in opp.items() if o["version"] == v]
    r = fit([(y, s) for y, s, _ in gs])
    print("%s fitted rating %.2f on %d games" % (v, r, len(gs)))
    for y, s, gid in gs:
        p = 1 / (1 + math.exp(-(r - s) / SCALE))
        rows.append((gid, y, p))
info = sum(p * (1 - p) for _, _, p in rows)
print("sum p(1-p) over 540 games: %.1f" % info)

def report(label, pred):
    sub = [(g, y, p) for g, y, p in rows if pred(opp[g]["f"], opp[g], us[g]["f"])]
    if not sub:
        return
    d = sum(y - p for _, y, p in sub)
    print("  %-46s games %3d  won %3d  expected %5.1f  deficit %+6.1f  = %+.2f rating points" % (label, len(sub), sum(y for _, y, _ in sub), sum(p for _, _, p in sub), d, SCALE * d / info))

print("\nDeficits by subset (negative = we score below the model; points = what removing the deficit is worth):")
report("all", lambda f, o, u: True)
for lo, hi in ((0, 17), (17, 20), (20, 22), (22, 99)):
    report("rating %d-%d" % (lo, hi), lambda f, o, u, lo=lo, hi=hi: lo <= o["rating"] < hi)
report("opp trains giants", lambda f, o, u: f["gRel"] > 0)
report("opp no giants", lambda f, o, u: f["gRel"] == 0)
report("opp income>=5 at t100", lambda f, o, u: f["inc100"] is not None and f["inc100"] >= 5)
report("opp income<5 at t100", lambda f, o, u: f["inc100"] is not None and f["inc100"] < 5)
report("opp max income>=8", lambda f, o, u: f["maxIncome"] >= 8)
report("opp max income<8", lambda f, o, u: f["maxIncome"] < 8)
report("opp 6+ mines built", lambda f, o, u: f["minesBuilt"] >= 6)
report("opp first BK fwd>=0.30", lambda f, o, u: f["bkFirstFwd"] is not None and f["bkFirstFwd"] >= 0.30)
report("opp first BK fwd<0.30", lambda f, o, u: f["bkFirstFwd"] is not None and f["bkFirstFwd"] < 0.30)
report("opp K releases>=5/100t", lambda f, o, u: f["kRelPer100"] >= 5)
report("opp K releases<5/100t", lambda f, o, u: f["kRelPer100"] < 5)
report("opp first release dist<1000", lambda f, o, u: f["firstRelDist"] is not None and f["firstRelDist"] < 1000)
report("opp first release dist>=1000", lambda f, o, u: f["firstRelDist"] is not None and f["firstRelDist"] >= 1000)
report("their first wave cost us >=10 HP", lambda f, o, u: u.get("fwT0") is not None and u["fwDmg"] >= 10)
report("their first wave cost us <10 HP", lambda f, o, u: u.get("fwT0") is not None and u["fwDmg"] < 10)
report("we died", lambda f, o, u: u["died"])
report("we lost a race (t250)", lambda f, o, u: not u["died"] and u["turns"] >= 250 and u["finalHp"] < f["finalHp"])

print("\nOur outcomes against giant users (all ratings):")
gu = [g for g in opp if opp[g]["f"]["gRel"] > 0]
print("  games %d, distinct opponents %d; our towers lost %.2f/game (others %.2f); our deaths %d (%.0f%%; others %.0f%%); our HP to knights %.1f (others %.1f)" % (
    len(gu), len({opp[g]["oppAgent"] for g in gu}), mean([us[g]["f"]["towersLost"] for g in gu]), mean([us[g]["f"]["towersLost"] for g in opp if g not in gu]),
    sum(1 for g in gu if us[g]["f"]["died"]), 100.0 * sum(1 for g in gu if us[g]["f"]["died"]) / len(gu),
    100.0 * sum(1 for g in opp if g not in gu and us[g]["f"]["died"]) / (len(opp) - len(gu)),
    mean([us[g]["f"]["kd"] for g in gu]), mean([us[g]["f"]["kd"] for g in opp if g not in gu])))
print("  their first giant release (median) t%.0f; giant batches/game %.2f; their income t100 %.1f (non-giant opps %.1f)" % (
    med([min([None] if False else [x for x in [opp[g]["f"]["firstBG"]] if x is not None] or [999]) for g in gu]),
    mean([opp[g]["f"]["gRel"] for g in gu]), mean([opp[g]["f"]["inc100"] for g in gu]), mean([opp[g]["f"]["inc100"] for g in opp if g not in gu])))
print("  HP diff (us-them) at t100/t150/t200 vs giant users: %s ; vs others: %s" % (
    " ".join("%+.1f" % mean([us[g]["f"]["hp%d" % t] - opp[g]["f"]["hp%d" % t] for g in gu if us[g]["f"]["hp%d" % t] is not None]) for t in (100, 150, 200)),
    " ".join("%+.1f" % mean([us[g]["f"]["hp%d" % t] - opp[g]["f"]["hp%d" % t] for g in opp if g not in gu and us[g]["f"]["hp%d" % t] is not None]) for t in (100, 150, 200))))
print("  our tower HP sum at t150/t200 vs giant users: %.0f / %.0f; vs others %.0f / %.0f" % (
    mean([us[g]["f"]["thpSum150"] for g in gu]), mean([us[g]["f"]["thpSum200"] for g in gu]),
    mean([us[g]["f"]["thpSum150"] for g in opp if g not in gu]), mean([us[g]["f"]["thpSum200"] for g in opp if g not in gu])))
