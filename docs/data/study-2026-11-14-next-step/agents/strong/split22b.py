"""Games against 22+: HP to their first wave and HP by phase, by our loss type; final margins of lost races."""
import os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import mean, med
HERE = os.path.dirname(os.path.abspath(__file__))
arena, legend = pickle.load(open(os.path.join(HERE, "recs.pkl"), "rb"))
opp = {r["gid"]: r for r in arena if r["side"] == "opp"}
us = {r["gid"]: r for r in arena if r["side"] == "us"}
for lab, sel in (("won", lambda g: not opp[g]["won_side"]), ("died", lambda g: us[g]["f"]["died"]), ("lost race", lambda g: opp[g]["won_side"] and not us[g]["f"]["died"])):
    gs = [g for g in opp if opp[g]["rating"] >= 22 and sel(g)]
    print("%-10s %3d: HP to their 1st wave %.1f (median %.0f), ours on them %.1f; our HP to knights by phase %s | theirs %s; margin final %+.1f; within 10 HP %d" % (
        lab, len(gs), mean([us[g]["f"]["fwDmg"] for g in gs]), med([us[g]["f"]["fwDmg"] for g in gs]), mean([opp[g]["f"]["fwDmg"] for g in gs]),
        " ".join("%.1f" % mean([us[g]["f"]["kdPhase"][i] for g in gs]) for i in range(5)), " ".join("%.1f" % mean([opp[g]["f"]["kdPhase"][i] for g in gs]) for i in range(5)),
        mean([us[g]["f"]["finalHp"] - opp[g]["f"]["finalHp"] for g in gs]), sum(1 for g in gs if abs(us[g]["f"]["finalHp"] - opp[g]["f"]["finalHp"]) <= 10)))
# Same for all ratings
for lab, sel in (("won", lambda g: not opp[g]["won_side"]), ("died", lambda g: us[g]["f"]["died"]), ("lost race", lambda g: opp[g]["won_side"] and not us[g]["f"]["died"])):
    gs = [g for g in opp if sel(g)]
    print("ALL %-10s %3d: HP to their 1st wave %.1f; our HP to knights by phase %s | theirs %s; giants %.0f%%; opp income t100 %.1f" % (
        lab, len(gs), mean([us[g]["f"].get("fwDmg") for g in gs]),
        " ".join("%.1f" % mean([us[g]["f"]["kdPhase"][i] for g in gs]) for i in range(5)), " ".join("%.1f" % mean([opp[g]["f"]["kdPhase"][i] for g in gs]) for i in range(5)),
        100.0 * sum(1 for g in gs if opp[g]["f"]["gRel"] > 0) / len(gs), mean([opp[g]["f"]["inc100"] for g in gs])))
