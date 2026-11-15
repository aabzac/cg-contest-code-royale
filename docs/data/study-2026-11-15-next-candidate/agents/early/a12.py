"""Room for a back site for tower 2 by class (v17 and pooled): rank from the front x the second tower's lead. Usage: python -B -I a12.py"""
import os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import load, mean, se, boot
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOM = pickle.load(open(os.path.join(HERE, "room.pkl"), "rb"))
GEO = pickle.load(open(os.path.join(HERE, "geo.pkl"), "rb"))
for vers in (("v17",), ("v15", "v16", "v17")):
    G = [g for v in vers for g in load(v) if not g["removed"] and g["gid"] in ROOM]
    N = len(G)
    print("== %s: %d games ==" % ("+".join(vers), N))
    for g in G:
        g.update(ROOM[g["gid"]]); g["geo"] = GEO[g["gid"]]
        g["has"] = g["c1"] is not None and g["c1"] < 50
        g["lead2"] = (g["c1"] - g["tw2"]) if g["has"] else 99
    for lab, f in (("all", lambda g: True), ("rank 0 (front)", lambda g: g["tw2_rank_from_front"] == 0), ("rank 0-1", lambda g: g["tw2_rank_from_front"] is not None and g["tw2_rank_from_front"] <= 1),
                   ("rank 0-1, lead < 0 (built under contact)", lambda g: g["tw2_rank_from_front"] is not None and g["tw2_rank_from_front"] <= 1 and g["lead2"] < 0),
                   ("rank 0-1, lead >= 0", lambda g: g["tw2_rank_from_front"] is not None and g["tw2_rank_from_front"] <= 1 and 0 <= g["lead2"] < 99),
                   ("rank 2+", lambda g: g["tw2_rank_from_front"] is not None and g["tw2_rank_from_front"] >= 2)):
        S = [g for g in G if f(g)]
        print("  %-42s %3d games (%2.0f%%): kd0_49 %5.1f | a free site behind tower 1 within 450 exists: %3.0f%% | room for tower 2 (units nearer... farther from the enemy barracks): no extra walk %5.1f, <=+1 turn %5.1f (>=100 in %2.0f%%), <=+2 turns %5.1f (>=100 in %2.0f%%) | knights within 800 at the tower-2 decision %2.0f%%, barracks known %3.0f%%" % (
            lab, len(S), 100.0 * len(S) / N, mean([g["kd0_49"] for g in S]), 100 * mean([g["behind_exists"] for g in S]), mean([g["room2_eB_0"] for g in S]), mean([g["room2_eB_1"] for g in S]), 100 * mean([g["room2_eB_1"] >= 100 for g in S]),
            mean([g["room2_eB_2"] for g in S]), 100 * mean([g["room2_eB_2"] >= 100 for g in S]), 100 * mean([g["geo"]["t2d_k800"] > 0 for g in S]), 100 * mean([g["geo"]["eB_known_t2d"] for g in S])))
    # the gain at the pooled slope (2.5 HP per 100 units of tower 2's distance), over all games
    for k, lab in (("room2_eB_0", "no extra walk"), ("room2_eB_1", "<= +1 turn"), ("room2_eB_2", "<= +2 turns")):
        xs = [g[k] for g in G]
        lo, hi = boot(xs)
        print("  tower 2 %-14s: mean room %.1f units (%.1f..%.1f) -> %.2f HP a game at 2.5 HP/100 (%.2f..%.2f), before the walk's cost (1.2 HP a turn of delay)" % (lab, mean(xs), lo, hi, 2.5 * mean(xs) / 100, 2.5 * lo / 100, 2.5 * hi / 100))
