"""Sizes: the end-game batch (expected flips from the empirical damage of late single-barracks releases), the giants'
counterfactuals, low-HP walk-outs."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean, se, boot_ci
from late import cf_flips, cause_low, episodes, t_open
from walkouts import purpose

for v in ("v17", "v16"):
    G = load(v)
    n = len(G)
    print("\n=====", v)
    # damage of our single-barracks releases on turns 200-229, both versions pooled for the distribution
    dmg = []
    for vv in ("v17", "v16"):
        for g in load(vv).values():
            for x in g["wv"]:
                if x["us"] == 1 and x["type"] == "K" and 200 <= x["t"] <= 229:
                    if x["barracks"] == 1:
                        dmg.append(x["damage"])
    dmg2 = [x["damage"] / x["barracks"] for vv in ("v17", "v16") for g in load(vv).values() for x in g["wv"] if x["us"] == 1 and x["type"] == "K" and 200 <= x["t"] <= 229]
    print("single-barracks releases on turns 200-229 (v16+v17): n %d, damage mean %.2f; P(>=1) %.2f, P(>=2) %.2f, P(>=3) %.2f, P(>=4) %.2f, P(>=6) %.2f; all releases per barracks: mean %.2f (n %d)" % (
        len(dmg), mean(dmg), mean(1 if d >= 1 else 0 for d in dmg), mean(1 if d >= 2 else 0 for d in dmg), mean(1 if d >= 3 else 0 for d in dmg), mean(1 if d >= 4 else 0 for d in dmg), mean(1 if d >= 6 else 0 for d in dmg), mean(dmg2), len(dmg2)))
    exp = 0.0
    cnt = 0
    rows = []
    for gid, g in G.items():
        m = g["m"]
        if not (m["race"] and not m["won"]):
            continue
        us = g["us"]
        rel = [x["t"] for x in g["wv"] if x["us"] == 1 and x["type"] == "K"]
        last = max(rel) if rel else -1
        t80 = next((r["t"] for r in us if r["t"] > last and r["gold"] >= 80 and r["B"] >= 1), None)
        if us[-1]["gold"] >= 80 and us[-1]["B"] >= 1 and t80 is not None and t80 <= 229:
            margin = m["oppHpEnd"] - m["hpEnd"]
            need = margin + 1 if margin > 0 else 1   # an equal score lost by rank needs 1
            # an equal score after the extra damage is decided by the rank (seat): count half
            p_win = mean(1 if d >= need else 0 for d in dmg)
            p_tie = mean(1 if d == margin and margin > 0 else 0 for d in dmg)
            p = p_win + 0.5 * p_tie
            exp += p
            cnt += 1
            rows.append((margin, t80, p))
    print("lost races with 80+ gold unspent at the end, in hand by turn 229, a barracks standing: %d of %d; expected flips from one more batch at that turn: %.1f" % (cnt, sum(1 for g in G.values() if g["m"]["race"] and not g["m"]["won"]), exp))
    print("   (margin, turn the 80 gold was in hand, P): " + " ".join("(%d,%d,%.2f)" % r for r in sorted(rows)))
    # the same for the won races lost... none; and races where the sync released at 230+ (the last release too late)
    late_rel = sum(1 for g in G.values() if g["m"]["race"] and not g["m"]["won"] and any(x["us"] == 1 and x["type"] == "K" and x["t"] >= 230 for x in g["wv"]))
    print("lost races whose last release came at turn 230 or later (0.5 HP a batch there): %d" % late_rel)
    # giants: the kd on giant-caused T<=2 turns
    for frac in (0.5, 1.0):
        saved = {}
        for gid, g in G.items():
            cz = cause_low(g["us"], g["ev"])
            saved[gid] = frac * sum(g["us"][t]["kd"] for t, c in cz.items() if c == "giant")
        r_, d_, a_ = cf_flips(G, saved)
        print("giant-caused turns with two towers or fewer from t50, %.0f %% of the kd saved: lost races flipped %d, deaths survived %d (ahead then %d)" % (100 * frac, r_, d_, a_))
    # all kd lost while a giant is out, halved
    saved = {gid: 0.5 * sum(r["kd"] for r in g["us"] if r["eGiants"] > 0) for gid, g in G.items()}
    r_, d_, a_ = cf_flips(G, saved)
    print("half the kd on turns with a giant out saved: lost races flipped %d, deaths survived %d (ahead then %d)" % (r_, d_, a_))
    # deaths: the HP the opponent had when we died, and turns left
    dd = [g for g in G.values() if g["m"]["dead"]]
    print("deaths %d: turns left to 250 at the death: median %d; the opponent's HP then: <=5 %d, <=10 %d, <=20 %d; in giant games: %d deaths, opp HP <=10 in %d" % (
        len(dd), sorted(250 - g["m"]["n"] for g in dd)[len(dd) // 2], sum(1 for g in dd if g["m"]["oppHpEnd"] <= 5), sum(1 for g in dd if g["m"]["oppHpEnd"] <= 10), sum(1 for g in dd if g["m"]["oppHpEnd"] <= 20),
        sum(1 for g in dd if any(r["eGiants"] > 0 for r in g["us"])), sum(1 for g in dd if any(r["eGiants"] > 0 for r in g["us"]) and g["m"]["oppHpEnd"] <= 10)))
    # low HP walk-outs
    lowoff = lowhome = fo = fh = 0
    for gid, g in G.items():
        us = g["us"]
        for (a, b) in episodes(us, 50, gap=2):
            ta = a - 1
            while ta > max(0, a - 25) and us[ta]["k800"] > 0:
                ta -= 1
            if us[ta]["hp"] > 15:
                continue
            fatal = g["m"]["dead"] and b >= len(us) - 1
            if purpose(us, ta) == "home":
                lowhome += 1; fh += fatal
            else:
                lowoff += 1; fo += fatal
    print("episodes from t50 that start with our HP at 15 or less: off home %d (fatal %d), at home %d (fatal %d)" % (lowoff, fo, lowhome, fh))
    # lost races: margins
    lr = [g["m"]["oppHpEnd"] - g["m"]["hpEnd"] for g in G.values() if g["m"]["race"] and not g["m"]["won"]]
    print("lost races by margin: 0: %d, 1: %d, 2: %d, 3: %d, 4-5: %d, 6-10: %d, 11+: %d" % (sum(1 for x in lr if x == 0), sum(1 for x in lr if x == 1), sum(1 for x in lr if x == 2), sum(1 for x in lr if x == 3), sum(1 for x in lr if 4 <= x <= 5), sum(1 for x in lr if 6 <= x <= 10), sum(1 for x in lr if x > 10)))
    # a uniform saving of s HP from t50 in every game: flips
    for s in (1, 2, 3, 5):
        saved = {gid: float(s) for gid in G}
        r_, d_, a_ = cf_flips(G, saved)
        print("   %d HP saved in every game: lost races flipped %d, deaths survived %d (ahead then %d)" % (s, r_, d_, a_))
