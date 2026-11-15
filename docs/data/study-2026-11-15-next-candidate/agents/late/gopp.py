"""Enemy giants by opponent: who trains them, how often, and our results against them (v17 and v16 pooled per opponent)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean
rows = {}
for v in ("v17", "v16"):
    for g in load(v).values():
        m = g["m"]
        gi = any(r["eGiants"] > 0 for r in g["us"])
        a = rows.setdefault(m["opp"], {"v17": [0, 0, 0, 0, 0], "v16": [0, 0, 0, 0, 0], "rating": []})
        x = a[v]
        x[0] += 1; x[1] += gi; x[2] += (1 if (gi and m["won"]) else 0); x[3] += (1 if (gi and m["dead"]) else 0); x[4] += (1 if m["won"] else 0)
        a["rating"].append(m["rating"])
tot17 = sum(a["v17"][1] for a in rows.values())
reg = [(o, a) for o, a in rows.items() if (a["v17"][1] + a["v16"][1]) >= 2 and (a["v17"][1] + a["v16"][1]) >= 0.5 * (a["v17"][0] + a["v16"][0])]
reg.sort(key=lambda oa: -(oa[1]["v17"][1] + oa[1]["v16"][1]))
print("opponents with giants in half or more of their games against us and 2+ such games (v16+v17): %d" % len(reg))
print("opponent | rating | v17: games, with giants, won with giants, our deaths with giants | v16: the same")
s17 = [0, 0, 0, 0]; s16 = [0, 0, 0, 0]
for o, a in reg:
    print("  %-22s %.1f | %d, %d, %d, %d | %d, %d, %d, %d" % (o[:22], mean(a["rating"]), a["v17"][0], a["v17"][1], a["v17"][2], a["v17"][3], a["v16"][0], a["v16"][1], a["v16"][2], a["v16"][3]))
    for i in range(4):
        s17[i] += a["v17"][i]; s16[i] += a["v16"][i]
print("these opponents: v17 %d games, %d with giants (of all %d giant games), won %d of the giant games, deaths %d; v16 %d games, %d with giants, won %d, deaths %d" % (s17[0], s17[1], tot17, s17[2], s17[3], s16[0], s16[1], s16[2], s16[3]))
R, S = 22.89, 3.136
exp = 0.0; won = 0; n = 0
names = {o for o, a in reg}
for g in load("v17").values():
    if g["m"]["opp"] in names:
        n += 1; won += g["m"]["won"]; exp += 1 / (1 + math.exp(-(R - g["m"]["rating"]) / S))
print("v17 against these opponents (all games): %d games, won %d, expected at v17's rating %.1f" % (n, won, exp))
for v, R in (("v17", 22.89), ("v16", 21.89)):
    exp = 0.0; won = 0; n = 0; var = 0.0; dead = 0
    exp2 = 0.0; won2 = 0; n2 = 0; var2 = 0.0
    for g in load(v).values():
        p = 1 / (1 + math.exp(-(R - g["m"]["rating"]) / S))
        if g["m"]["opp"] in names:
            n += 1; won += g["m"]["won"]; exp += p; var += p * (1 - p); dead += g["m"]["dead"]
        elif any(r["eGiants"] > 0 for r in g["us"]):
            n2 += 1; won2 += g["m"]["won"]; exp2 += p; var2 += p * (1 - p)
    print("%s against the %d regular giant players (all their games): %d games, won %d, expected %.1f (%+.1f SD), our deaths %d; giant games against other opponents: %d, won %d, expected %.1f (%+.1f SD)" % (
        v, len(names), n, won, exp, (won - exp) / math.sqrt(var), dead, n2, won2, exp2, (won2 - exp2) / math.sqrt(max(var2, 1e-9))))
