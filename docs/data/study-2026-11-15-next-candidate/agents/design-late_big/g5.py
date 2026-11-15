"""Designer late_big: (1) v17 giant games by own towers at the first giant order; (2) the second barracks' excursion;
(3) giant barracks without giants; (4) spot-checks of the unspent-gold numbers (TRAIN_SYNC)."""
import sys
import math
import random

sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/late")
import load as L  # noqa: E402


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, max(0, int(round(p * (len(xs) - 1)))))] if xs else float("nan")


def main(ver):
    G = L.load(ver)
    print("=====", ver)
    # 1. by towers at the first giant order
    tab = {}
    gb_no_giant = 0
    for gid, g in G.items():
        rel = sorted(w["t"] for w in g["wv"] if w["us"] == 0 and w["type"] == "G")
        gb = [e["t"] for e in g["ev"] if e["us"] == 0 and e["event"] == "built" and e["kind"] == "BARRACKS-G"]
        if gb and not rel:
            gb_no_giant += 1
        if not rel:
            continue
        us = g["us"]
        T1 = us[min(rel[0], len(us) - 1)]["T"]
        key = "T<=3" if T1 <= 3 else ("T=4" if T1 == 4 else "T>=5")
        a = tab.setdefault(key, [0, 0, 0, 0, []])
        a[0] += 1
        a[1] += 1 if g["m"]["won"] else 0
        a[2] += 1 if g["m"]["dead"] else 0
        a[3] += sum(1 for e in g["ev"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant")
        a[4].append(rel[0])
    for key in ("T<=3", "T=4", "T>=5"):
        if key in tab:
            a = tab[key]
            print(" own towers at the first giant order %s: n %d, won %d (%.0f %%), deaths %d (%.0f %%), towers lost to giants %.1f a game, order turn median %d" % (
                key, a[0], a[1], 100 * a[1] / a[0], a[2], 100 * a[2] / a[0], a[3] / a[0], q(a[4], .5)))
    print(" games with an enemy giant barracks and no giant ordered:", gb_no_giant)
    # 2. the second barracks' excursion (all games): turns away from the towers around its build
    away, hp_lost, t_b2, dist_t, n = [], [], [], [], 0
    away_giant, away_other = [], []
    for gid, g in G.items():
        us = g["us"]
        b = sorted(e["t"] for e in g["ev"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "BARRACKS-K")
        if len(b) < 2:
            continue
        tb = b[1]
        if tb >= len(us):
            continue
        # last turn before tb and first turn after tb with the queen within 200 of an own tower (nearT = distance to the nearest own tower)
        a = tb
        while a > 0 and not (0 <= us[a]["nearT"] <= 200):
            a -= 1
        z = tb
        while z < len(us) - 1 and not (0 <= us[z]["nearT"] <= 200):
            z += 1
        n += 1
        away.append(z - a)
        hp_lost.append(sum(us[i]["kd"] for i in range(a, z + 1)))
        t_b2.append(tb)
        dist_t.append(us[tb]["nearT"])
        hasg = any(w["us"] == 0 and w["type"] == "G" for w in g["wv"])
        (away_giant if hasg else away_other).append(z - a)
    print(" second knight barracks built in %d of %d games: build turn quartiles %d / %d / %d; her distance to the nearest own tower at the build: median %d (q25 %d, q75 %d)" % (
        n, len(G), q(t_b2, .25), q(t_b2, .5), q(t_b2, .75), q(dist_t, .5), q(dist_t, .25), q(dist_t, .75)))
    print("   turns between leaving the towers (last turn within 200 of an own tower) and being back within 200: mean %.1f, median %d, q75 %d; HP lost to knights on them %.2f a game with the barracks; giant games %.1f turns (n %d), others %.1f (n %d)" % (
        L.mean(away), q(away, .5), q(away, .75), L.mean(hp_lost), L.mean(away_giant), len(away_giant), L.mean(away_other), len(away_other)))
    # 3. unspent gold: lost races with 80+ at the last turn and a barracks; two-barracks turns with 80-159 banked
    lost_r = [g for g in G.values() if g["m"]["race"] and not g["m"]["won"]]
    n80 = sum(1 for g in lost_r if g["us"][-1]["gold"] >= 80 and g["us"][-1]["B"] >= 1)
    two, idle = 0, 0
    for g in G.values():
        for r in g["us"]:
            if r["B"] >= 2:
                two += 1
                if 80 <= r["gold"] < 160:
                    idle += 1
    print(" lost races %d; ending with 80+ gold and a barracks %d; turns with two barracks %.1f a game, with 80-159 gold in hand on %.1f of them" % (len(lost_r), n80, two / len(G), idle / len(G)))
    # deaths: gold at death and the enemy's HP
    d = [g for g in G.values() if g["m"]["dead"]]
    print(" deaths %d: enemy HP at our death <=10 in %d, <=20 in %d; our gold at death 80+ in %d" % (
        len(d), sum(1 for g in d if g["m"]["oppHpEnd"] <= 10), sum(1 for g in d if g["m"]["oppHpEnd"] <= 20), sum(1 for g in d if g["us"][-1]["gold"] >= 80)))


if __name__ == "__main__":
    for v in ("v17", "v16"):
        main(v)
