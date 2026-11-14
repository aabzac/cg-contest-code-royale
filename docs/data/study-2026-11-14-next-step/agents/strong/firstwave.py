"""How opponents meet OUR first knight release (35 turns after it), split by the HP it took off them; and the same for us
meeting theirs. From the features of compare.py (fw* fields of the side meeting the wave)."""
import os, pickle, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import CLASSES, mean, med
HERE = os.path.dirname(os.path.abspath(__file__))
arena, legend = pickle.load(open(os.path.join(HERE, "recs.pkl"), "rb"))
opp = {r["gid"]: r for r in arena if r["side"] == "opp"}
us = {r["gid"]: r for r in arena if r["side"] == "us"}

def show(label, recs, other):
    recs = [r for r in recs if r["f"].get("fwT0") is not None]
    if not recs:
        return
    f = [r["f"] for r in recs]
    cl = Counter()
    n = 0
    for x in f:
        cl.update(x["fwCls"]); n += x["fwWinLen"]
    won = sum(1 for r in recs if r["won_side"])
    o = [other[r["gid"]]["f"] for r in recs]
    print("%-32s n %3d won %3.0f%% | HP lost %.1f, contact turns %.1f, first contact t%.0f (wave released t%.0f, dist %.0f), towers at release %.1f, at contact %.1f (HP sum %.0f), cover on contact %.2f, own releases before %.1f; other side's 1st BK fwd %.3f" % (
        label, len(recs), 100.0 * won / len(recs), mean([x["fwDmg"] for x in f]), mean([x["fwCon"] for x in f]), med([x["fwConT"] for x in f]),
        med([x["fwT0"] for x in f]), med([x["fwFoeDist"] for x in f]), mean([x["fwTowersAtRel"] for x in f]), mean([x["fwTowersAtCon"] for x in f]),
        mean([x["fwTowerHpAtCon"] for x in f]), mean([x["fwCovAtCon"] for x in f]), mean([x["fwOwnRelBefore"] for x in f]), mean([y["bkFirstFwd"] for y in o])))
    print("%-32s   window: %s" % ("", ", ".join("%s %.0f%%" % (c, 100.0 * cl[c] / n) for c in CLASSES if cl[c])))

print("## Opponents meeting our first wave")
O = list(opp.values())
show("opp all", O, us)
show("opp, our wave took <=5 HP", [r for r in O if r["f"].get("fwDmg") is not None and r["f"]["fwDmg"] <= 5], us)
show("opp, our wave took 6-14", [r for r in O if r["f"].get("fwDmg") is not None and 6 <= r["f"]["fwDmg"] <= 14], us)
show("opp, our wave took >=15", [r for r in O if r["f"].get("fwDmg") is not None and r["f"]["fwDmg"] >= 15], us)
S = [r for r in O if r["rating"] >= 22]
show("opp 22+", S, us)
show("opp 22+, <=5 HP", [r for r in S if r["f"].get("fwDmg") is not None and r["f"]["fwDmg"] <= 5], us)
show("opp 22+, >=15 HP", [r for r in S if r["f"].get("fwDmg") is not None and r["f"]["fwDmg"] >= 15], us)
print("\n## Us meeting their first wave")
U = list(us.values())
show("us all", U, opp)
show("us, their wave took <=5", [r for r in U if r["f"].get("fwDmg") is not None and r["f"]["fwDmg"] <= 5], opp)
show("us, their wave took 6-14", [r for r in U if r["f"].get("fwDmg") is not None and 6 <= r["f"]["fwDmg"] <= 14], opp)
show("us, their wave took >=15", [r for r in U if r["f"].get("fwDmg") is not None and r["f"]["fwDmg"] >= 15], opp)
print("\n## Legend meeting the other's first wave")
show("legend all", legend, {r["gid"]: r for r in legend})
