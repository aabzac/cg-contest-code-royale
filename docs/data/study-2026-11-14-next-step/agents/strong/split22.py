"""Games against 22+ (125): our wins against our losses, phase by phase: their and our knight batches, giants, towers lost,
income; and the share of our deaths with giants. Also v15 against v16 on the queen's pump share (the dead-turn rule)."""
import os, pickle, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import PROBES, arena_meta, read, mean, med
HERE = os.path.dirname(os.path.abspath(__file__))
arena, legend = pickle.load(open(os.path.join(HERE, "recs.pkl"), "rb"))
opp = {r["gid"]: r for r in arena if r["side"] == "opp"}
us = {r["gid"]: r for r in arena if r["side"] == "us"}
waves = {}
for name in ("v15", "v16"):
    m = arena_meta(name)
    for w in read(os.path.join(PROBES[name], "waves.csv")):
        if w["gid"] in m:
            waves.setdefault((w["gid"], w["seat"]), []).append(w)

def batches(gid, seat, typ):
    out = [0] * 5
    for w in waves.get((gid, seat), []):
        if w["type"] == typ:
            out[min(w["t"] // 50, 4)] += w["barracks"]
    return out

for lab, sel in (("vs 22+, we won", lambda g: opp[g]["rating"] >= 22 and not opp[g]["won_side"]),
                 ("vs 22+, we lost", lambda g: opp[g]["rating"] >= 22 and opp[g]["won_side"]),
                 ("vs 22+, we died", lambda g: opp[g]["rating"] >= 22 and us[g]["f"]["died"]),
                 ("vs 22+, lost race", lambda g: opp[g]["rating"] >= 22 and opp[g]["won_side"] and not us[g]["f"]["died"]),
                 ("vs <20, we won", lambda g: opp[g]["rating"] < 20 and not opp[g]["won_side"])):
    gs = [g for g in opp if sel(g)]
    def per_phase(fn):
        tot = [0.0] * 5; alive = [0] * 5
        for g in gs:
            v = fn(g)
            for i in range(5):
                if us[g]["f"]["turns"] > 50 * i:
                    tot[i] += v[i]; alive[i] += 1
        return " ".join("%.2f" % (tot[i] / max(1, alive[i])) for i in range(5))
    print("%-20s %3d games; their K batches/phase %s | ours %s | their G batches %s" % (lab, len(gs),
          per_phase(lambda g: batches(g, opp[g]["seat"], "K")), per_phase(lambda g: batches(g, us[g]["seat"], "K")), per_phase(lambda g: batches(g, opp[g]["seat"], "G"))))
    print("%-20s     giants in %d%%; our towers lost %.2f; our income t50/100/150 %.1f/%.1f/%.1f, theirs %.1f/%.1f/%.1f; our death turn median %s" % ("", 100.0 * sum(1 for g in gs if opp[g]["f"]["gRel"] > 0) / len(gs),
          mean([us[g]["f"]["towersLost"] for g in gs]), mean([us[g]["f"]["inc50"] for g in gs]), mean([us[g]["f"]["inc100"] for g in gs]), mean([us[g]["f"]["inc150"] for g in gs]),
          mean([opp[g]["f"]["inc50"] for g in gs]), mean([opp[g]["f"]["inc100"] for g in gs]), mean([opp[g]["f"]["inc150"] for g in gs]),
          med([us[g]["f"]["turns"] for g in gs if us[g]["f"]["died"]]) if any(us[g]["f"]["died"] for g in gs) else "-"))
deaths = [g for g in opp if us[g]["f"]["died"]]
print("\nour deaths %d; with a giant-training opponent %d (%.0f%%); giant users are %d of 540 games" % (len(deaths), sum(1 for g in deaths if opp[g]["f"]["gRel"] > 0),
      100.0 * sum(1 for g in deaths if opp[g]["f"]["gRel"] > 0) / len(deaths), sum(1 for g in opp if opp[g]["f"]["gRel"] > 0)))
for v in ("v15", "v16"):
    rs = [us[g]["f"] for g in us if us[g]["version"] == v]
    print("%s: pump>=700 share %.3f, top-up<700 %.3f, upgrade %.3f, build-on-touch %.3f, walk %.3f, move %.3f; income t100 %.2f, t150 %.2f; mines built %.2f; gold/100t %.0f" % (
        v, mean([f["cls"]["pump>=700"] for f in rs]), mean([f["cls"]["topup<700"] for f in rs]), mean([f["cls"]["upgrade"] for f in rs]), mean([f["cls"]["build-on-touch"] for f in rs]),
        mean([f["cls"]["walk-to-build"] for f in rs]), mean([f["cls"]["move"] for f in rs]), mean([f["inc100"] for f in rs]), mean([f["inc150"] for f in rs]),
        mean([f["minesBuilt"] for f in rs]), mean([f["earnedPer100"] for f in rs])))
# Our mines: exhaustion turns of the opening mines; income trajectory.
ev = {}
for name in ("v15", "v16"):
    m = arena_meta(name)
    for e in read(os.path.join(PROBES[name], "events.csv")):
        if e["gid"] in m and e["us"] == 1:
            ev.setdefault(e["gid"], []).append(e)
ex = [e["t"] for es in ev.values() for e in es if e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "exhausted"]
first_ex = [min([e["t"] for e in es if e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "exhausted"] or [None]) for es in ev.values()]
first_ex = [x for x in first_ex if x is not None]
print("\nour mines exhausted: %d events in 540 games (%.2f/game), turn median %.0f; first exhaustion per game median t%.0f (in %d games)" % (len(ex), len(ex) / 540.0, med(ex), med(first_ex), len(first_ex)))
open_max = [e["maxMine"] for es in ev.values() for e in sorted(es, key=lambda e: e["t"]) if e["event"] == "built" and e["kind"] == "MINE" and e["t"] < 10]
open_dist = [e["homeDist"] for es in ev.values() for e in es if e["event"] == "built" and e["kind"] == "MINE" and e["t"] < 10]
print("our opening mines (t<10): %d, maxMine mean %.2f, homeDist mean %.0f" % (len(open_max), mean(open_max), mean(open_dist)))
late = [e for es in ev.values() for e in es if e["event"] == "built" and e["kind"] == "MINE" and e["t"] >= 50]
print("our mines built from t50: %.2f/game, homeDist %.0f, covered %.2f" % (len(late) / 540.0, mean([e["homeDist"] for e in late]), mean([e["covered"] for e in late])))
# The strong's mines built by phase
oev = {}
for name in ("v15", "v16"):
    m = arena_meta(name)
    for e in read(os.path.join(PROBES[name], "events.csv")):
        if e["gid"] in m and e["us"] == 0 and opp[e["gid"]]["rating"] >= 22:
            oev.setdefault(e["gid"], []).append(e)
for lab, src, n in (("ours (all 540)", ev, 540), ("opp 22+ (125)", oev, 125)):
    by = [0] * 5
    for es in src.values():
        for e in es:
            if e["event"] == "built" and e["kind"] == "MINE":
                by[min(e["t"] // 50, 4)] += 1
    print("mines built per game by phase, %s: %s" % (lab, " ".join("%.2f" % (x / float(n)) for x in by)))
