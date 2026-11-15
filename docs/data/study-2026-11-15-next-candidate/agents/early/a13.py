"""Win at equal opponent rating by the class at the first contact (v17; and v15-v17 pooled). Usage: python -B -I a13.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SCALE, load, logit, mean, se, boot
sys.stdout.reconfigure(encoding="utf-8")
def run(G, label, pooled):
    H = [g for g in G if not g["removed"]]
    for g in H:
        g["has"] = g["c1"] is not None and g["c1"] < 50
        g["lead2"] = (g["c1"] - g["tw2"]) if g["has"] and g["tw2"] is not None else None
    rm = mean([g["rating"] for g in H])
    print("== %s: %d games ==" % (label, len(H)))
    def table(title, groups):
        used = [g for g in H if any(f(g) for _, f in groups)]
        y = np.array([g["won"] for g in used], float)
        cols = [np.ones(len(used)), np.array([g["rating"] - rm for g in used])]
        for n, f in groups[1:]:
            cols.append(np.array([1.0 if f(g) else 0.0 for g in used]))
        if pooled:
            cols += [np.array([1.0 if g["ver"] == "v16" else 0.0 for g in used]), np.array([1.0 if g["ver"] == "v17" else 0.0 for g in used])]
        b, s, ll = logit(np.column_stack(cols), y)
        print("  -- %s --" % title)
        for i, (n, f) in enumerate(groups):
            S = [g for g in used if f(g)]
            lo, hi = boot([g["kd0_49"] for g in S])
            ex = "(reference)" if i == 0 else "at equal rating %+.2f logit (SE %.2f, z %+.1f) = %+.2f rating points in those games" % (b[1 + i], s[1 + i], b[1 + i] / s[1 + i], b[1 + i] * SCALE)
            print("    %-46s %3d (%2.0f%%) kd0_49 %5.1f (%4.1f..%4.1f) | won %3.0f%% | deaths %2d, lost races %2d | rating %.2f | %s" % (n, len(S), 100.0 * len(S) / len(H), mean([g["kd0_49"] for g in S]), lo, hi, 100 * mean([g["won"] for g in S]),
                  sum(g["died"] for g in S), sum(1 for g in S if not g["won"] and not g["died"]), mean([g["rating"] for g in S]), ex))
    table("own towers standing at the first contact", [("two or more", lambda g: g["has"] and g["c1_T"] >= 2), ("one or none", lambda g: g["has"] and g["c1_T"] <= 1), ("no contact before turn 50", lambda g: not g["has"])])
    table("the second tower against the first contact", [("built 3+ turns before", lambda g: g["has"] and g["lead2"] is not None and g["lead2"] >= 3), ("0-2 turns before", lambda g: g["has"] and g["lead2"] is not None and 0 <= g["lead2"] <= 2),
                                                         ("after the contact", lambda g: g["has"] and g["lead2"] is not None and g["lead2"] < 0)])
    table("what she does on the first contact turn", [("kiting or topping up at her towers", lambda g: g["has"] and g["c1_cls"] in ("kite", "stand-topup")), ("walking to the second tower's site", lambda g: g["has"] and g["c1_cls"] == "walk-tower"),
                                                      ("building on the site she touches", lambda g: g["has"] and g["c1_cls"] == "stand-build")])
    table("the first contact's turn", [("turn 27 or later", lambda g: g["has"] and g["c1"] >= 27), ("turns 24-26", lambda g: g["has"] and 24 <= g["c1"] <= 26), ("before turn 24", lambda g: g["has"] and g["c1"] < 24)])
    # one vs two at the same contact timing
    for lo, hi in ((22, 24), (24, 26), (26, 28)):
        a = [g for g in H if g["has"] and lo <= g["c1"] < hi and g["c1_T"] <= 1]
        b = [g for g in H if g["has"] and lo <= g["c1"] < hi and g["c1_T"] >= 2]
        if a and b:
            print("    contact turns %d-%d: one tower %3d games %.1f HP (SE %.1f) won %.0f%% | two %3d games %.1f HP (SE %.1f) won %.0f%%" % (lo, hi - 1, len(a), mean([g["kd0_49"] for g in a]), se([g["kd0_49"] for g in a]) if len(a) > 1 else 0, 100 * mean([g["won"] for g in a]),
                  len(b), mean([g["kd0_49"] for g in b]), se([g["kd0_49"] for g in b]) if len(b) > 1 else 0, 100 * mean([g["won"] for g in b])))
run(load("v17"), "v17", False)
run(load("v15") + load("v16") + load("v17"), "v15-v17 pooled", True)
