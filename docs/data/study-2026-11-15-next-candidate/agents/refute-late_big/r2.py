"""Skeptic late_big: (1) when would the extra end-of-game single go; (2) what do recorded late releases do, by batch count,
release distance and turn; is the designer's pool (singles of one-barracks states) like the release the rule would make."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1 import load, replay, mean, se, LAST

GG = {v: load(v) for v in ("v17", "v16")}


def cls(m):
    if m["dead"]: return "death"
    if m["kill"]: return "kill"
    if m["race"]: return "won race" if m["won"] else "lost race"
    return "other"


def tab(ws, label):
    if not ws:
        print("    %-46s n 0" % label); return
    d = [w["damage"] for w in ws]
    print("    %-46s n %3d mean %.2f (SE %.2f) zero %.0f %%  P>=1 %.2f P>=2 %.2f P>=3 %.2f P>=4 %.2f P>=6 %.2f | dist %.0f eTowers %.1f" % (
        label, len(d), mean(d), se(d), 100 * mean(x == 0 for x in d), mean(x >= 1 for x in d), mean(x >= 2 for x in d), mean(x >= 3 for x in d), mean(x >= 4 for x in d), mean(x >= 6 for x in d), mean(w["dist"] for w in ws), mean(w["eT"] for w in ws)))


# 1. the turn of the extra single under the end-only arm, lost races of v17
for ver in ("v17", "v16"):
    G = GG[ver]
    Ts, incs, golds = [], [], []
    rows = []
    for gid, g in G.items():
        m = g["m"]
        if cls(m) != "lost race": continue
        a, _ = replay(g, None); b, _ = replay(g, 999)
        ia = sum(x for t, x in a if t <= LAST); ib = sum(x for t, x in b if t <= LAST)
        if ib > ia:
            extra = [t for t, x in b if (t, x) not in a and t <= LAST]
            T = extra[-1]
            # distance of the nearer barracks at the last recorded double
            dd = [w for w in g["wv"] if w["us"] == 1 and w["type"] == "K" and w["barracks"] >= 2]
            rows.append((m["oppHpEnd"] - m["hpEnd"], T, g["us"][T]["income"], g["us"][T]["gold"], g["op"][T]["T"] if "T" in g["op"][T] else -1, dd[-1]["dist"] if dd else -1, dd[-1]["damage"] if dd else -1, dd[-1]["t"] if dd else -1, m["seat"], len([1 for t, x in b if (t, x) not in a]), len([1 for t, x in a if (t, x) not in b and t <= LAST])))
    rows.sort()
    print("=====", ver, "lost races gaining an in-time batch under the end-only arm:", len(rows))
    print("   margin, T of the extra single, income, gold, enemy towers, last recorded double: dist, damage, turn; seat; new orders; removed in-time orders")
    for r in rows:
        print("   ", r)
    Ts = sorted(r[1] for r in rows)
    print("   T quartiles:", Ts[len(Ts) // 4], Ts[len(Ts) // 2], Ts[3 * len(Ts) // 4], " share with T>=225: %.2f, T>=230: %.2f" % (mean(t >= 225 for t in Ts), mean(t >= 230 for t in Ts)))

# 2. recorded late releases, ours, v16+v17
W = []
for ver, G in GG.items():
    for gid, g in G.items():
        c = cls(g["m"])
        maxB = max(r["B"] for r in g["us"])
        for w in g["wv"]:
            if w["us"] == 1 and w["type"] == "K":
                W.append(dict(w, cls=c, ver=ver, gid=gid, maxB=maxB, Bnow=g["us"][w["t"]]["B"]))
print("===== our knight releases, v16+v17")
for lo, hi in ((100, 149), (150, 189), (190, 209), (210, 224), (225, 236), (237, 249)):
    print("  turns %d-%d" % (lo, hi))
    for k in (1, 2):
        tab([w for w in W if lo <= w["t"] <= hi and w["barracks"] == k], "all games, batches=%d" % k)
        tab([w for w in W if lo <= w["t"] <= hi and w["barracks"] == k and w["cls"] in ("lost race", "won race")], "races, batches=%d" % k)
        tab([w for w in W if lo <= w["t"] <= hi and w["barracks"] == k and w["cls"] == "lost race"], "lost races, batches=%d" % k)
print("  singles on turns 190-236 in races by release distance")
for lo, hi in ((0, 699), (700, 899), (900, 1099), (1100, 1299), (1300, 3000)):
    tab([w for w in W if 190 <= w["t"] <= 236 and w["barracks"] == 1 and w["cls"] in ("lost race", "won race") and lo <= w["dist"] <= hi], "dist %d-%d" % (lo, hi))
print("  doubles on turns 190-236 in races by release distance (dist = the nearer barracks)")
for lo, hi in ((0, 499), (500, 699), (700, 899), (900, 3000)):
    tab([w for w in W if 190 <= w["t"] <= 236 and w["barracks"] == 2 and w["cls"] in ("lost race", "won race") and lo <= w["dist"] <= hi], "dist %d-%d" % (lo, hi))
print("  singles on turns 150-236 in races by enemy towers")
for lo, hi in ((0, 2), (3, 4), (5, 6), (7, 20)):
    tab([w for w in W if 150 <= w["t"] <= 236 and w["barracks"] == 1 and w["cls"] in ("lost race", "won race") and lo <= w["eT"] <= hi], "enemy towers %d-%d" % (lo, hi))
print("  doubles on turns 150-236 in races by enemy towers")
for lo, hi in ((0, 2), (3, 4), (5, 6), (7, 20)):
    tab([w for w in W if 150 <= w["t"] <= 236 and w["barracks"] == 2 and w["cls"] in ("lost race", "won race") and lo <= w["eT"] <= hi], "enemy towers %d-%d" % (lo, hi))
# the designer's pool: singles from turn 150 in races. Where do they come from?
pool = [w for w in W if w["t"] >= 150 and w["barracks"] == 1 and w["cls"] in ("lost race", "won race")]
print("  designer's pool (singles from 150 in races): n %d; from games that never have 2 barracks %d; from 2-barracks games before the second barracks %d; with 2 barracks standing at the release %d" % (
    len(pool), sum(1 for w in pool if w["maxB"] < 2), sum(1 for w in pool if w["maxB"] >= 2 and w["Bnow"] < 2), sum(1 for w in pool if w["Bnow"] >= 2)))
tab(pool, "pool")
tab([w for w in pool if w["cls"] == "lost race"], "pool, lost races")
# target games: enemy towers and distance at the last double of lost races with 2 barracks
tg = [w for w in W if w["t"] >= 150 and w["barracks"] == 2 and w["cls"] == "lost race"]
tab(tg, "doubles from 150 in lost races (target games)")
tg2 = [w for w in W if w["t"] >= 150 and w["barracks"] == 2 and w["cls"] == "won race"]
tab(tg2, "doubles from 150 in won races")
