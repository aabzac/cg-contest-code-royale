"""Our performance rating (logistic, scale 2.894, as tools/arena_compare.py) against opponent styles, v15+v16 Gold
placement games pooled; SE from the Fisher information. Also our deaths and the opponents' economy inside the subsets."""
import math, os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import mean
HERE = os.path.dirname(os.path.abspath(__file__))
arena, legend = pickle.load(open(os.path.join(HERE, "recs.pkl"), "rb"))
SCALE = 2.894
opp = {r["gid"]: r for r in arena if r["side"] == "opp"}
us = {r["gid"]: r for r in arena if r["side"] == "us"}

def fit(games):
    r = 20.0
    for _ in range(200):
        p = [1 / (1 + math.exp(-(r - s) / SCALE)) for _, s in games]
        g = sum(y - q for (y, _), q in zip(games, p)) / SCALE
        c = sum(q * (1 - q) for q in p) / SCALE ** 2
        r += max(-3, min(3, g / c))
    p = [1 / (1 + math.exp(-(r - s) / SCALE)) for _, s in games]
    info = sum(q * (1 - q) for q in p) / SCALE ** 2
    return r, 1 / math.sqrt(info)

def rep(label, pred):
    gs = [g for g in opp if pred(opp[g]["f"], opp[g], us[g]["f"])]
    if len(gs) < 5:
        return
    r, se = fit([(0.0 if opp[g]["won_side"] else 1.0, opp[g]["rating"]) for g in gs])
    print("  %-44s games %3d (opp rating mean %.1f) won %3d%%  performance %.2f +- %.2f  our deaths %2.0f%%  opp income t100 %.1f" % (
        label, len(gs), mean([opp[g]["rating"] for g in gs]), 100.0 * sum(1 for g in gs if not opp[g]["won_side"]) / len(gs), r, se,
        100.0 * sum(1 for g in gs if us[g]["f"]["died"]) / len(gs), mean([opp[g]["f"]["inc100"] for g in gs])))

rep("all", lambda f, o, u: True)
rep("opp trains giants", lambda f, o, u: f["gRel"] > 0)
rep("opp no giants", lambda f, o, u: f["gRel"] == 0)
rep("opp giants before t100", lambda f, o, u: f["firstBG"] is not None and f["firstBG"] < 100)
rep("opp max income>=8", lambda f, o, u: f["maxIncome"] >= 8)
rep("opp max income<8", lambda f, o, u: f["maxIncome"] < 8)
rep("opp max income>=8, no giants", lambda f, o, u: f["maxIncome"] >= 8 and f["gRel"] == 0)
rep("opp max income>=8, giants", lambda f, o, u: f["maxIncome"] >= 8 and f["gRel"] > 0)
rep("opp max income<8, no giants", lambda f, o, u: f["maxIncome"] < 8 and f["gRel"] == 0)
rep("opp max income<8, giants", lambda f, o, u: f["maxIncome"] < 8 and f["gRel"] > 0)
rep("opp income t50>=5", lambda f, o, u: f["inc50"] is not None and f["inc50"] >= 5)
rep("opp income t50<5", lambda f, o, u: f["inc50"] is not None and f["inc50"] < 5)
rep("opp 3rd mine before t60", lambda f, o, u: f["mine3"] is not None and f["mine3"] < 60)
rep("opp 3rd mine t60+ or none", lambda f, o, u: f["mine3"] is None or f["mine3"] >= 60)
rep("opp first BK fwd>=0.30", lambda f, o, u: f["bkFirstFwd"] is not None and f["bkFirstFwd"] >= 0.30)
rep("opp first BK fwd<0.30", lambda f, o, u: f["bkFirstFwd"] is not None and f["bkFirstFwd"] < 0.30)
rep("opp opening M M BK", lambda f, o, u: f["opening"] == "M M BK")
rep("opp opening M M M", lambda f, o, u: f["opening"] == "M M M")
rep("opp opening M M T / M BK T", lambda f, o, u: f["opening"] in ("M M T", "M BK T"))
rep("opp first release <=t10", lambda f, o, u: f["firstRel"] is not None and f["firstRel"] <= 10)
rep("opp first release t11-15", lambda f, o, u: f["firstRel"] is not None and 11 <= f["firstRel"] <= 15)
rep("opp first release >t15", lambda f, o, u: f["firstRel"] is not None and f["firstRel"] > 15)
rep("opp kite share <=12%", lambda f, o, u: f["cls"]["kite"] <= 0.12)
rep("opp top-ups <=25% of turns", lambda f, o, u: f["topups"] <= 0.25 * f["turns"])
