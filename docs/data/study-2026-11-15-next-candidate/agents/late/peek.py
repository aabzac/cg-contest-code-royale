import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
G = load("v17")
gid = int(sys.argv[1]); a = int(sys.argv[2]); b = int(sys.argv[3])
g = G[gid]
print(g["m"])
cols = ["t","hp","kd","gold","income","qx","qy","cmd","site","what","touch","touchKind","touchHp","targetKind","targetCov","targetDist","T","M","B","k250","k500","eKnights","eGiants","towersLow","thpSum","towersCov","covFreeGold","minTHp"]
print(" ".join(cols))
for r in g["us"][a:b]:
    print(" ".join(str(r[c]) for c in cols))
print("events us")
for e in g["ev"]:
    if a <= e["t"] <= b: print(e["us"], e["t"], e["event"], e["kind"], e["cause"], e["site"], e["covered"], e["k500"], e["rate"], e["maxMine"], e["gold"])
print("waves")
for w in g["wv"]:
    if a <= w["t"] <= b: print(w["us"], w["t"], w["type"], w["barracks"], w["dist"], w["damage"])
