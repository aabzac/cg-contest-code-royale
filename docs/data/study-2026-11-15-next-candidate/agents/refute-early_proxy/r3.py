import sys
sys.argv=['x']
exec(open('r1.py').read().split("ALL = {}")[0])
G = table("v17")
one = lambda g: g["contact"] is not None and g["contact"] < 50 and g["Tc"] <= 1
lost = [g for g in G if g["win"] == 0.0]
dead = [g for g in lost if g["hpEnd"] <= 0]
race = [g for g in lost if g["hpEnd"] > 0]
print("v17: lost", len(lost), "deaths", len(dead), "lost races", len(race))
print(" one-tower class: lost races", sum(1 for g in race if one(g)), "deaths", sum(1 for g in dead if one(g)), "of class", sum(1 for g in G if one(g)))
# within the one-tower class: how many have contact - t2 in {-1,-2} (a 2-turn earlier tower would stand at the contact)
S = [g for g in G if one(g) and g["t2"] is not None]
import collections
c = collections.Counter(g["contact"] - g["t2"] for g in S)
print(" one-tower class lead distribution:", sorted(c.items()))
print(" within 2 turns (lead -1,-2):", sum(v for k, v in c.items() if k in (-1, -2)), "; lead <= -3:", sum(v for k, v in c.items() if k <= -3), "; lead >=0 (tower built at/before contact turn but T<=1 recorded):", sum(v for k, v in c.items() if k >= 0))
# win rate and kd by lead groups at equal rating
for lab, f in (("lead<=-3", lambda l: l <= -3), ("lead -2..-1", lambda l: -2 <= l <= -1), ("lead 0..1", lambda l: 0 <= l <= 1), ("lead 2..3", lambda l: 2 <= l <= 3), ("lead>=4", lambda l: l >= 4)):
    S2 = [g for g in G if g["contact"] is not None and g["contact"] < 50 and g["t2"] is not None and f(g["contact"] - g["t2"])]
    print("  %-12s n %3d won %.1f%% kd0-49 %s opp %.2f contact %.1f" % (lab, len(S2), 100 * np.mean([g["win"] for g in S2]), mse(g["kd049"] for g in S2), np.mean([g["opp"] for g in S2]), np.mean([g["contact"] for g in S2])))
# the pumps: how many top-ups of the first tower happen with a knight wave already coming (enemy knights on board) -- the turns the cap can free
