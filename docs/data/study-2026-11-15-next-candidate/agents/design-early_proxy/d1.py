"""Spot checks: first wave by towers at contact, second tower's lead, opening order, on arena v17 / v16 and the local sets."""
import sys
sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/design-early_proxy")
from lib import *

SETS = [
    ("arena v17", STUDY + "/probe-v17"),
    ("arena v16", STUDY + "/probe-v16"),
    ("local v17 vs v16", STUDY + "/local-v17-vs-v16"),
    ("local v17 vs rival1", STUDY + "/local-v17-vs-rival1"),
    ("local v17 vs field", STUDY + "/local-v17-vs-field"),
    ("local v17 vs rival", STUDY + "/local-v17-vs-rival"),
]


def lead_class(g):
    if g["contact"] is None or g["contact"] >= 50:
        return "no contact<50"
    if g["t2"] is None:
        return "after"
    d = g["contact"] - g["t2"]  # turns the second tower's build precedes the contact
    if d >= 3:
        return "3+ before"
    if d >= 0:
        return "0-2 before"
    return "after"


for name, d in SETS:
    G, _ = game_table(d)
    print("=== %s: %d games ===" % (name, len(G)))
    print(" kd 0-49: %s ; 25-49 %s ; 50-99 %s" % (ms([g["kd049"] for g in G]), ms([g["kd2549"] for g in G]), ms([g["kd5099"] for g in G])))
    lo, hi = boot([g["kd049"] for g in G])
    print("   bootstrap 95%% of kd 0-49: %.2f..%.2f" % (lo, hi))
    # by towers at first contact (contact before 50)
    for lab, f in (("T<=1", lambda g: g["Tc"] is not None and g["contact"] < 50 and g["Tc"] <= 1),
                   ("T>=2", lambda g: g["Tc"] is not None and g["contact"] < 50 and g["Tc"] >= 2),
                   ("no contact<50", lambda g: g["contact"] is None or g["contact"] >= 50)):
        S = [g for g in G if f(g)]
        print(" first contact %-14s n %3d (%.1f%%)  kd0-49 %s  contact turn %.1f" % (
            lab, len(S), 100.0 * len(S) / len(G), ms([g["kd049"] for g in S]), mean([g["contact"] for g in S if g["contact"] is not None])))
    for lab in ("3+ before", "0-2 before", "after", "no contact<50"):
        S = [g for g in G if lead_class(g) == lab]
        print(" second tower %-13s n %3d (%.1f%%)  kd0-49 %s" % (lab, len(S), 100.0 * len(S) / len(G), ms([g["kd049"] for g in S])))
    # opening order
    from collections import Counter
    c = Counter(g["order"][:5] for g in G)
    print(" orders:", c.most_common(6))
    for lab, f in (("MMBT..", lambda g: g["order"].startswith("MMBT")), ("MMBM..", lambda g: g["order"].startswith("MMBM"))):
        S = [g for g in G if f(g)]
        if S:
            print(" order %-7s n %3d  kd0-49 %s  t1 %.1f  t2 %.1f  contact %.1f  T<=1 at contact %.0f%%" % (
                lab, len(S), ms([g["kd049"] for g in S]), mean([g["t1"] for g in S if g["t1"] is not None]),
                mean([g["t2"] for g in S if g["t2"] is not None]), mean([g["contact"] for g in S if g["contact"] is not None]),
                100.0 * mean([1.0 if (g["Tc"] is not None and g["Tc"] <= 1) else 0.0 for g in S if g["contact"] is not None and g["contact"] < 50])))
    print(" t1 %s ; t2 %s ; pumps of tower 1 before leaving %s ; leave turn %s" % (
        ms([g["t1"] for g in G if g["t1"] is not None], 1), ms([g["t2"] for g in G if g["t2"] is not None], 1),
        ms([g["pumps"] for g in G if g["pumps"] is not None], 2), ms([g["leave"] for g in G if g["leave"] is not None], 1)))
    print(" turns: knights seen %.1f ; within 1000 %.1f ; 800 %.1f ; 500 %.1f ; contact %.1f (means over games having each)" % (
        mean([g["seen"] for g in G if g["seen"] is not None]), mean([g["k1000"] for g in G if g["k1000"] is not None]),
        mean([g["k800"] for g in G if g["k800"] is not None]), mean([g["k500"] for g in G if g["k500"] is not None]),
        mean([g["contact"] for g in G if g["contact"] is not None])))
    print()
