"""Does the local panel hold the arena's first-50-turn structure? The same measures on v17's local probe games (rival1, the
v16 mirror, rival, field; 200 maps, both seats) beside v17's 270 Gold games. Usage: python -B -I a9local.py"""
import os
import pickle
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import boot, load, mean, med, q, se

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sets = [("Gold arena (v17)", load("v17"))] + [("local vs " + o, pickle.load(open(os.path.join(HERE, "local-%s.pkl" % o), "rb"))) for o in ("rival1", "v16", "rival", "field")]
for name, G in sets:
    N = len(G)
    for g in G:
        g["has"] = g["c1"] is not None and g["c1"] < 50
        g["lead2"] = (g["c1"] - g["tw2"]) if g["has"] and g["tw2"] is not None else None
    C = [g for g in G if g["has"] and g["lead2"] is not None]
    print("\n== %s: %d games ==" % (name, N))
    print("  kd0_49 %.2f (SE %.2f); kd0_24 %.2f; kd25_49 %.2f; kd50_74 %.2f; games with 0: %.0f%%, >=10: %.0f%%, >=20: %.0f%%; won %.0f%%" % (mean([g["kd0_49"] for g in G]), se([g["kd0_49"] for g in G]), mean([g["kd0"] for g in G]), mean([g["kd25"] for g in G]), mean([g["kd50"] for g in G]),
          100 * mean([g["kd0_49"] == 0 for g in G]), 100 * mean([g["kd0_49"] >= 10 for g in G]), 100 * mean([g["kd0_49"] >= 20 for g in G]), 100 * mean([g["won"] for g in G])))
    print("  enemy's first release t %.1f (median %.0f), dist %.0f; second release t median %.0f; gap median %.0f; knights before 35: %.1f, before 50: %.1f; first contact median %.0f; towers at contact %.2f" % (
        mean([g["eRel1"] for g in G if g["eRel1"] is not None]), med([g["eRel1"] for g in G]), mean([g["eRel1Dist"] for g in G if g["eRel1Dist"] is not None]), med([g["eRel2"] for g in G]),
        med([g["eRel2"] - g["eRel1"] for g in G if g["eRel2"] is not None]), mean([g["eKn35"] for g in G]), mean([g["eKn50"] for g in G]), med([g["c1"] for g in C]), mean([g["c1_T"] for g in C])))
    for lab, f in (("lead2 >= 3", lambda g: g["lead2"] >= 3), ("lead2 0..2", lambda g: 0 <= g["lead2"] <= 2), ("lead2 < 0", lambda g: g["lead2"] < 0)):
        S = [g for g in C if f(g)]
        if S:
            print("    %-11s %3d games (%2.0f%%): kd0_49 %5.1f (SE %.1f); won %3.0f%%; contact t %.1f" % (lab, len(S), 100.0 * len(S) / N, mean([g["kd0_49"] for g in S]), se([g["kd0_49"] for g in S]), 100 * mean([g["won"] for g in S]), mean([g["c1"] for g in S])))
    print("    class at the first contact: %s" % ", ".join("%s %d (%.1f HP)" % (k, v, mean([g["kd0_49"] for g in C if g["c1_cls"] == k])) for k, v in Counter(g["c1_cls"] for g in C).most_common(4)))
    print("    our towers: first t %.1f, second t %.1f, third t (median) %.0f; T@25 %.2f, T@30 %.2f, T@40 %.2f" % (mean([g["tw1"] for g in G if g["tw1"] is not None]), mean([g["tw2"] for g in G if g["tw2"] is not None]), med([g["tw3"] for g in G]), mean([g["T@25"] for g in G]), mean([g["T@30"] for g in G]), mean([g["T@40"] for g in G])))
    # the episode-1 length and HP
    E = [g["eps"][0] for g in G if g["eps"] and g["eps"][0]["start"] < 50]
    print("    first contact episode: %.1f contact turns, %.2f HP; knights within 500 (max) %.1f" % (mean([e["turns"] for e in E]), mean([e["hp"] for e in E]), mean([e["maxk"] for e in E])))
