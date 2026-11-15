import os, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import load, mean, se
sys.stdout.reconfigure(encoding="utf-8")
P = [g for ver in ("v15", "v16", "v17") for g in load(ver) if not g["removed"]]
by = defaultdict(list)
for g in P:
    by[g["opp"]].append(g)
print("opponents with the lowest HP lost to our first wave (>= 5 games, v15-v17 pooled):")
rows = []
for o, S in by.items():
    if len(S) >= 5:
        rows.append((mean([g["them"]["kd0_49"] for g in S]), o, len(S), mean([g["rating"] for g in S]), Counter(g["them"]["open3"] for g in S).most_common(2), mean([g["them"]["tw1"] for g in S if g["them"]["tw1"] is not None]),
                     mean([g["them"]["tw2"] for g in S if g["them"]["tw2"] is not None]), mean([g["them"]["bk1"] for g in S if g["them"]["bk1"] is not None]), mean([g["them"]["c1_T"] for g in S if g["them"]["c1_T"] is not None]),
                     mean([g["kd0_49"] for g in S]), mean([g["won"] for g in S]), mean([g["them"]["topups_c1"] for g in S]), mean([g["them"]["T@40"] for g in S if g["them"]["T@40"] is not None]),
                     mean([g["them"]["c1"] for g in S if g["them"]["c1"] is not None])))
rows.sort()
for r in rows[:14] + rows[-5:]:
    print("  %-22s n %2d rating %.2f their kd0_49 %5.1f open %s tw1 %.1f tw2 %.1f bk %.1f T@contact %.2f topups %.1f T@40 %.2f contact %.1f | our kd0_49 %.1f we won %.0f%%" % (r[1], r[2], r[3], r[0], r[4], r[5], r[6], r[7], r[8], r[11], r[12], r[13], r[9], 100 * r[10]))
print()
S = [g for g in P if g["them"]["open3"] == "MBT"]
print("MBT games pooled: %d; opponents: %s" % (len(S), Counter(g["opp"] for g in S).most_common(8)))
S22 = [g for g in P if g["rating"] >= 22]
print("22+ pooled: %d games, their kd0_49 %.1f (SE %.1f); without MBT openers %.1f (n %d)" % (len(S22), mean([g["them"]["kd0_49"] for g in S22]), se([g["them"]["kd0_49"] for g in S22]), mean([g["them"]["kd0_49"] for g in S22 if g["them"]["open3"] != "MBT"]), sum(1 for g in S22 if g["them"]["open3"] != "MBT")))
