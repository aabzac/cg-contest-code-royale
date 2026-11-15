import os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L
import races as R
from deaths import cmd_kind
m = L.mean
gs = L.load("v17")
for v in gs:
    R.enrich(v)
lr = [v for v in gs if v["cls"] == "lost race"]
early = [v for v in lr if v["tOpen"] is not None and v["tOpen"] < 50]
late = [v for v in lr if v not in early]
for lab, g in (("late, giants", [v for v in late if v["giants"]]), ("late, no giants", [v for v in late if not v["giants"]])):
    print(lab, len(g), "margins", sorted(-v["margin"] for v in g), "opp rating %.1f" % m([v["rating"] for v in g]))
    print("   our kd by phase", ["%.1f" % m([v["okd"][i] for v in g]) for i in range(5)], "their", ["%.1f" % m([v["ekd"][i] + v["etd"][i] for v in g]) for i in range(5)])
    rows = [r for v in g for r in v["rs"] if r["t"] >= 150]
    con = [r for r in rows if r["k250"] > 0]
    print("   t150+: T %.2f thp %.0f low %.2f; contact turns %.1f a game, HP/turn %.2f, cover 1: %.0f%%, cover>=3: %.0f%%; income %.2f vs %.2f; their batches %.1f; our batches %.1f" % (
        m([r["T"] for r in rows]), m([r["thpSum"] for r in rows]), m([r["towersLow"] for r in rows]), len(con) / float(len(g)), sum(r["kd"] for r in con) / float(len(con)),
        100 * m([1 if r["towersCov"] == 1 else 0 for r in con]), 100 * m([1 if r["towersCov"] >= 3 else 0 for r in con]), m([r["income"] for r in rows]), m([r["income"] for v in g for r in v["ts"] if r["t"] >= 150]),
        sum(w["barracks"] for v in g for w in v["waves"] if w["us"] == 0 and w["type"] == "K" and w["t"] >= 150) / float(len(g)), sum(w["barracks"] for v in g for w in v["waves"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= 150) / float(len(g))))
    c = Counter(cmd_kind(r) for r in con)
    kd = Counter()
    for r in con:
        kd[cmd_kind(r)] += r["kd"]
    print("   contact turns t150+ by command a game (HP a game):", ", ".join("%s %.1f (%.1f)" % (k, x / float(len(g)), kd[k] / float(len(g))) for k, x in c.most_common(7)))
    for v in g:
        print("     %d margin %d opp %s r=%.1f tOpen %s start %d gap50 %+d gap150 %+d gap200 %+d | kd by phase %s | T150 %s T200 %s | endgold %d" % (v["gid"], -v["margin"], v["opp"][:12], v["rating"], v["tOpen"], v["start"], v["gap50"], v["gap"].get(149, 0), v["gap200"], v["okd"],
              v["at"][150]["T"], v["at"][200]["T"], v["rs"][-1]["gold"]))
# early lost races: what happens late (do they claw back?)
print("early lost races n=%d: gap at 50 %.1f -> final %.1f; within 5 at the end: %d; our dealt from 50: %.1f, lost from 50 %.1f; end gold >=80: %d" % (len(early), m([v["gap50"] for v in early]), m([v["margin"] for v in early]),
      sum(1 for v in early if v["margin"] >= -5), m([sum(v["ekd"][1:]) + sum(v["etd"][1:]) for v in early]), m([sum(v["okd"][1:]) for v in early]), sum(1 for v in early if v["rs"][-1]["gold"] >= 80)))
