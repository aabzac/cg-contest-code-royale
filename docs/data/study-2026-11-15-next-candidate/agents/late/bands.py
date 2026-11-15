import os, sys, math
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L
m = L.mean
for n in ("v17", "v16"):
    gs = [v for v in L.load(n)]
    for v in gs:
        g = [r["t"] for r in v["rs"] if r["eGiants"] > 0]
        v["g1"] = g[0] if g else None
    print(n)
    for lab, lo, hi in (("<17", -9, 17), ("17-20", 17, 20), ("20-22", 20, 22), ("22+", 22, 99)):
        for gl, f in (("giants", lambda v: v["g1"] is not None), ("early giants (<100)", lambda v: v["g1"] is not None and v["g1"] < 100), ("no giants", lambda v: v["g1"] is None)):
            g = [v for v in gs if lo <= v["rating"] < hi and f(v)]
            if g:
                c = Counter(v["cls"] for v in g)
                print("   %-6s %-20s n=%3d wins %3d (%.0f%%) deaths %2d lost races %2d" % (lab, gl, len(g), sum(v["won"] for v in g), 100.0 * sum(v["won"] for v in g) / len(g), c["lost death"], c["lost race"]))
    # early giants logit
    X = [[1.0, v["rating"] - 21.0, 1.0 if (v["g1"] is not None and v["g1"] < 100) else 0.0, 1.0 if (v["g1"] is not None and v["g1"] >= 100) else 0.0] for v in gs]
    y = [1 if v["won"] else 0 for v in gs]
    b, se = L.logit_fit(X, y)
    print("   logit win ~ rating + early giants (<100) %+.2f (SE %.2f) + late giants %+.2f (SE %.2f)" % (b[2], se[2], b[3], se[3]))
    R, info = L.fit_rating([(1 if v["won"] else 0, v["rating"]) for v in gs if not (v["g1"] is not None and v["g1"] < 100)])
    eg = [v for v in gs if v["g1"] is not None and v["g1"] < 100]
    pe = sum(1 / (1 + math.exp(-(R - v["rating"]) / L.SCALE)) for v in eg)
    print("   performance without the early-giant games %.2f; early-giant games n=%d: expected wins at that rating %.1f, got %d -> %.1f short (%.2f points at 0.059)" % (R, len(eg), pe, sum(v["won"] for v in eg), pe - sum(v["won"] for v in eg), (pe - sum(v["won"] for v in eg)) * 0.059))
    Rall, _ = L.fit_rating([(1 if v["won"] else 0, v["rating"]) for v in gs])
    print("   performance all %.2f -> without early-giant games %.2f (their weight: %d of %d games)" % (Rall, R, len(eg), len(gs)))
