"""HP a side's knights take off the other queen per knight batch it releases, by phase (games alive at the phase start;
kd of the other queen in the phase / batches released in the phase), v15/v16 Gold placement games and Legend."""
import os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import PROBES, LEGEND_PROBE, arena_meta, read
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
def calc(label, pairs):
    """pairs: (attacker record, defender record, waves of attacker)"""
    out = []
    for i in range(5):
        b = kd = n = 0
        for a, d, wv in pairs:
            if a["f"]["turns"] <= 50 * i:
                continue
            n += 1
            b += sum(w["barracks"] for w in wv if w["type"] == "K" and 50 * i <= w["t"] < 50 * i + 50)
            kd += d["f"]["kdPhase"][i]
        out.append("%.2f HP/batch (%.2f batches, %.1f HP per game alive)" % (kd / b if b else 0, b / float(n), kd / float(n)))
    print("%-18s %s" % (label, " | ".join(out)))
s22 = [g for g in opp if opp[g]["rating"] >= 22]
calc("ours vs 22+", [(us[g], opp[g], waves.get((g, us[g]["seat"]), [])) for g in s22])
calc("22+ on us", [(opp[g], us[g], waves.get((g, opp[g]["seat"]), [])) for g in s22])
calc("ours (all)", [(us[g], opp[g], waves.get((g, us[g]["seat"]), [])) for g in opp])
calc("opp on us (all)", [(opp[g], us[g], waves.get((g, opp[g]["seat"]), [])) for g in opp])
lw = {}
for w in read(os.path.join(LEGEND_PROBE, "waves.csv")):
    lw.setdefault((w["gid"], w["seat"]), []).append(w)
lg = {(r["gid"], r["seat"]): r for r in legend}
calc("legend", [(r, lg[(r["gid"], 1 - r["seat"])], lw.get((r["gid"], r["seat"]), [])) for r in legend])
