"""(1) Opponents' first knight barracks position against the HP their first wave takes off us (v15/v16 Gold, 540 games).
(2) Mines built from turn 50: where (home distance, own-tower cover, maxMine), and how they end, ours against 22+ and Legend."""
import os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import PROBES, LEGEND_PROBE, arena_meta, read, mean, med
HERE = os.path.dirname(os.path.abspath(__file__))
arena, legend = pickle.load(open(os.path.join(HERE, "recs.pkl"), "rb"))
opp = {r["gid"]: r for r in arena if r["side"] == "opp"}
us = {r["gid"]: r for r in arena if r["side"] == "us"}
print("(1) opponent's first BK fwd bin: games, our win %, their first release turn (median) and dist (median), HP their first wave took off us (mean), share >=15 HP")
for lo, hi in ((0, 0.25), (0.25, 0.30), (0.30, 0.35), (0.35, 0.40), (0.40, 1.0)):
    gs = [g for g in opp if opp[g]["f"]["bkFirstFwd"] is not None and lo <= opp[g]["f"]["bkFirstFwd"] < hi and us[g]["f"].get("fwT0") is not None]
    if not gs:
        continue
    print("  fwd %.2f-%.2f: %3d games, we win %3.0f%%, release t%.0f at %.0f, HP on us %.1f, >=15 HP in %.0f%%; opp rating mean %.1f" % (
        lo, hi, len(gs), 100.0 * sum(1 for g in gs if not opp[g]["won_side"]) / len(gs), med([opp[g]["f"]["firstRel"] for g in gs]),
        med([opp[g]["f"]["firstRelDist"] for g in gs]), mean([us[g]["f"]["fwDmg"] for g in gs]),
        100.0 * sum(1 for g in gs if us[g]["f"]["fwDmg"] >= 15) / len(gs), mean([opp[g]["rating"] for g in gs])))
print("\n(2) mines built from turn 50")
def mines(src_events, sel, n):
    ms = [e for e in src_events if sel(e) and e["event"] == "built" and e["kind"] == "MINE" and e["t"] >= 50]
    print("    built %.2f/game, homeDist %.0f, covered %.2f, maxMine %.2f, k500 at build %.2f" % (len(ms) / float(n), mean([e["homeDist"] for e in ms]),
          mean([e["covered"] for e in ms]), mean([e["maxMine"] for e in ms]), mean([e["k500"] for e in ms])))
ev = []
for name in ("v15", "v16"):
    m = arena_meta(name)
    ev += [e for e in read(os.path.join(PROBES[name], "events.csv")) if e["gid"] in m]
print("  ours (540):"); mines(ev, lambda e: e["us"] == 1, 540)
s22 = {g for g in opp if opp[g]["rating"] >= 22}
print("  opp 22+ (125):"); mines(ev, lambda e: e["us"] == 0 and e["gid"] in s22, 125)
lev = read(os.path.join(LEGEND_PROBE, "events.csv"))
print("  legend (176 player-games, games shorter):"); mines(lev, lambda e: True, 176)
