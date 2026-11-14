"""What a rating of 27.4 (the Gold boss) or 26.5 (top player) would mean against v15/v16's actual 540 opponents, in the
logistic model of tools/arena_compare.py (scale 2.894)."""
import math, os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
arena, legend = pickle.load(open(os.path.join(HERE, "recs.pkl"), "rb"))
opp = [r for r in arena if r["side"] == "opp"]
for R in (21.9, 23.0, 24.5, 26.5, 27.4):
    p = lambda s: 1 / (1 + math.exp(-(R - s) / 2.894))
    allp = sum(p(r["rating"]) for r in opp) / len(opp)
    s22 = [r for r in opp if r["rating"] >= 22]
    lo = [r for r in opp if r["rating"] < 20]
    print("rating %.1f: expected win share all %.0f%%, vs 22+ %.0f%% (%d games), vs <20 %.0f%%" % (R, 100 * allp, 100 * sum(p(r["rating"]) for r in s22) / len(s22), len(s22), 100 * sum(p(r["rating"]) for r in lo) / len(lo)))
print("actual: all %.0f%%, vs 22+ %.0f%%, vs <20 %.0f%%" % (100.0 * sum(1 for r in opp if not r["won_side"]) / len(opp),
      100.0 * sum(1 for r in opp if r["rating"] >= 22 and not r["won_side"]) / sum(1 for r in opp if r["rating"] >= 22),
      100.0 * sum(1 for r in opp if r["rating"] < 20 and not r["won_side"]) / sum(1 for r in opp if r["rating"] < 20)))
