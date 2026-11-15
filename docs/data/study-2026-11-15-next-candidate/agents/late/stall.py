import os, sys, math
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L
from deaths import cmd_kind
m = L.mean
for n in ("v17", "v16"):
    gs = L.load(n)
    print(n)
    for T in (75, 100, 125):
        g = [v for v in gs if T in v["at"] and max(r["T"] for r in v["rs"] if r["t"] <= T) <= 2]
        c = Counter(v["cls"] for v in g)
        allg = [v for v in gs if T in v["at"]]
        print("   never more than 2 towers through turn %d: %d of %d games alive; wins %d (%.0f%%; all alive %.0f%%), deaths %d, lost races %d; opp rating %.1f; HP to knights 50..%d: %.1f (others %.1f)" % (
            T, len(g), len(allg), sum(v["won"] for v in g), 100.0 * sum(v["won"] for v in g) / max(1, len(g)), 100.0 * sum(v["won"] for v in allg) / len(allg), c["lost death"], c["lost race"], m([v["rating"] for v in g]),
            T, m([sum(r["kd"] for r in v["rs"] if 50 <= r["t"] <= T) for v in g]), m([sum(r["kd"] for r in v["rs"] if 50 <= r["t"] <= T) for v in allg if v not in g])))
        if g:
            rows = [r for v in g for r in v["rs"] if 50 <= r["t"] <= T]
            cc = Counter(cmd_kind(r) for r in rows)
            print("        their turns 50..%d a game: %s; knight within 500 on %.0f%% of turns, within 250 on %.0f%%; income %.2f, mines %.2f, barracks %.2f, gold %.0f" % (
                T, ", ".join("%s %.1f" % (k, x / float(len(g))) for k, x in cc.most_common(8)), 100 * m([1 if r["k500"] > 0 else 0 for r in rows]), 100 * m([1 if r["k250"] > 0 else 0 for r in rows]),
                m([r["income"] for r in rows]), m([r["M"] for r in rows]), m([r["B"] for r in rows]), m([r["gold"] for r in rows])))
    # tower count at fixed turns
    for T in (50, 75, 100, 150, 200):
        al = [v for v in gs if T in v["at"]]
        print("   turn %3d: towers %.2f (<=2 in %.0f%%), HP sum %.0f, below 700: %.2f; enemy towers %.2f" % (T, m([v["at"][T]["T"] for v in al]), 100 * m([1 if v["at"][T]["T"] <= 2 else 0 for v in al]), m([v["at"][T]["thpSum"] for v in al]),
              m([v["at"][T]["towersLow"] for v in al]), m([v["th"][T]["T"] for v in al])))
