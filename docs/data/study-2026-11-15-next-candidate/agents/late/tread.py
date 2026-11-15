import os, sys, math
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L
m = L.mean

def med(x):
    x = sorted(x)
    return x[len(x) // 2] if x else None

def run(name, gs, arena=True):
    gg = []
    for v in gs:
        g = [r["t"] for r in v["rs"] if r["eGiants"] > 0]
        if g:
            v["g1"] = g[0]
            gg.append(v)
    if not gg:
        return
    n = float(len(gg))
    # first giant's lifetime: the first run of eGiants>0
    first_run = []
    for v in gg:
        k = 0
        for r in v["rs"]:
            if r["t"] < v["g1"]:
                continue
            if r["eGiants"] > 0:
                k += 1
            else:
                break
        first_run.append(k)
    early = [v for v in gg if v["g1"] < 100]
    print("%s: giant games %d (first giant before turn 100: %d). The first run of turns with a giant on the board: median %d (quartiles %d..%d); early-giant games: median %s" % (
        name, len(gg), len(early), med(first_run), sorted(first_run)[len(first_run) // 4], sorted(first_run)[3 * len(first_run) // 4], med([k for v, k in zip(gg, first_run) if v["g1"] < 100])))
    # the treadmill: a tower built on a site where one fell to a giant in the previous 10 turns
    reb = same_lost = 0
    reb_d = []
    per_game = []
    for v in gg:
        ev = sorted([e for e in v["events"] if e["us"] == 1 and e["kind"] == "TOWER"], key=lambda e: e["t"])
        lost = [e for e in ev if e["event"] == "lost" and e["cause"] == "giant"]
        built = [e for e in ev if e["event"] == "built"]
        k = 0
        for b in built:
            if any(l["site"] == b["site"] and 0 <= b["t"] - l["t"] <= 10 for l in lost):
                reb += 1
                k += 1
                nxt = [l["t"] - b["t"] for l in lost if l["site"] == b["site"] and l["t"] > b["t"]]
                if nxt and min(nxt) <= 6:
                    same_lost += 1
                if nxt:
                    reb_d.append(min(nxt))
        per_game.append(k)
    cls = lambda v: v.get("cls", "")
    de = [k for v, k in zip(gg, per_game) if (cls(v) == "lost death" if arena else v.get("died"))]
    print("   towers rebuilt on the site where a giant busted one within the previous 10 turns: %.2f a giant game (in our deaths %.2f; max %d); %d of %d (%.0f%%) busted again within 6 turns; median life %s turns" % (
        reb / n, m(de) if de else float('nan'), max(per_game), same_lost, reb, 100.0 * same_lost / max(1, reb), med(reb_d)))
    # gold after the first giant
    g100 = sum(1 for v in gg if any(v["at"][t]["gold"] >= 100 for t in range(v["g1"], v["g1"] + 16) if t in v["at"]))
    g100b = sum(1 for v in gg if any(v["at"][t]["gold"] >= 100 for t in range(v["g1"], v["g1"] + 31) if t in v["at"]))
    spent = m([80 * sum(w["barracks"] for w in v["waves"] if w["us"] == 1 and w["type"] == "K" and v["g1"] <= w["t"] < v["g1"] + 30) for v in gg])
    have = m([v["at"][v["g1"]]["gold"] + sum(v["at"][t]["income"] for t in range(v["g1"], v["g1"] + 30) if t in v["at"]) for v in gg])
    print("   gold: >=100 at some turn within 15 turns of the first giant in %d of %d games, within 30 turns in %d; gold on hand + income of the 30 turns after the first giant %.0f (>=100 in %.0f%% of games), spent on knights then %.0f" % (
        g100, len(gg), g100b, have, 100 * m([1 if (v["at"][v["g1"]]["gold"] + sum(v["at"][t]["income"] for t in range(v["g1"], v["g1"] + 30) if t in v["at"])) >= 100 else 0 for v in gg]), spent))
    if arena:
        e = early
        print("   early-giant games: gold on hand + income of the next 30 turns %.0f (>=100 in %d of %d); free sites under our cover at the first giant %.1f; our towers %.2f; our HP lead %+.1f; knights within 500 of her on %.0f%% of the next 30 turns" % (
            m([v["at"][v["g1"]]["gold"] + sum(v["at"][t]["income"] for t in range(v["g1"], v["g1"] + 30) if t in v["at"]) for v in e]),
            sum(1 for v in e if (v["at"][v["g1"]]["gold"] + sum(v["at"][t]["income"] for t in range(v["g1"], v["g1"] + 30) if t in v["at"])) >= 100), len(e),
            m([v["at"][v["g1"]]["covFree"] for v in e]), m([v["at"][v["g1"]]["T"] for v in e]), m([v["at"][v["g1"]]["hp"] - v["th"][v["g1"]]["hp"] for v in e]),
            100 * m([1 if v["at"][t]["k500"] > 0 else 0 for v in e for t in range(v["g1"], v["g1"] + 30) if t in v["at"]])))

for nme in ("v17", "v16"):
    run(nme, L.load(nme))
for f in ("local-v17-vs-rival1", "local-v17-vs-rival"):
    run(f, L.load_local(f), arena=False)
