"""Our 204 losses in v15/v16's 540 Gold placement games by rating band and type (death / race), with the opponent's giants,
income at t100 and the HP their first wave took off us."""
import os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import mean
HERE = os.path.dirname(os.path.abspath(__file__))
arena, legend = pickle.load(open(os.path.join(HERE, "recs.pkl"), "rb"))
opp = {r["gid"]: r for r in arena if r["side"] == "opp"}
us = {r["gid"]: r for r in arena if r["side"] == "us"}
for lo, hi in ((0, 20), (20, 22), (22, 99), (0, 99)):
    gs = [g for g in opp if lo <= opp[g]["rating"] < hi]
    lost = [g for g in gs if opp[g]["won_side"]]
    d = [g for g in lost if us[g]["f"]["died"]]
    rc = [g for g in lost if not us[g]["f"]["died"]]
    def desc(xs):
        if not xs:
            return "0"
        return "%d (opp giants %d%%, opp income t100 %.1f, 1st wave on us %.1f HP, ours on them %.1f, HP to knights t0-49 %.1f / t100+ %.1f)" % (
            len(xs), 100.0 * sum(1 for g in xs if opp[g]["f"]["gRel"] > 0) / len(xs), mean([opp[g]["f"]["inc100"] for g in xs]),
            mean([us[g]["f"].get("fwDmg") for g in xs]), mean([opp[g]["f"].get("fwDmg") for g in xs]),
            mean([us[g]["f"]["kdPhase"][0] for g in xs]), mean([sum(us[g]["f"]["kdPhase"][2:]) for g in xs]))
    print("rating %2d-%2d: %3d games, lost %3d; deaths %s; races %s" % (lo, hi, len(gs), len(lost), desc(d), desc(rc)))
