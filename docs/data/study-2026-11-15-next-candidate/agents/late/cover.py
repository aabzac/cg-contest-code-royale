"""Why the cover is thin on contact turns from t50: few towers standing, the queen away from them, or towers too weak to
reach her (range shrinks with HP). And what full tower HP would be worth (an upper bound for the upkeep).
Usage: python -B -I cover.py [name ...]"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean, se, boot_ci, boot_diff
from late import cf_flips

T0 = 50


def kstr(r):
    return 0 if r["k250"] <= 2 else (1 if r["k250"] <= 5 else 2)


def run(name):
    G = load(name)
    n = len(G)
    print("\n" + "=" * 100)
    print(name, n, "games")
    rows = [(gid, r) for gid, g in G.items() for r in g["us"] if r["t"] >= T0 and r["k250"] > 0]
    tot_kd = sum(r["kd"] for _, r in rows)
    print("contact turns from t%d: %.1f a game, kd %.2f a game" % (T0, len(rows) / n, tot_kd / n))
    # kd rate by cover and knights
    rate = {}
    for _, r in rows:
        k = (min(r["towersCov"], 4), kstr(r))
        a = rate.setdefault(k, [0, 0])
        a[0] += 1
        a[1] += r["kd"]
    print("kd a contact turn by own towers covering her (rows) and knights within 250 (1-2 / 3-5 / 6+):")
    for c in range(5):
        print("  cover %s: %s" % (c if c < 4 else "4+", " | ".join("%.2f (n %d)" % (rate.get((c, k), [1, 0])[1] / max(1, rate.get((c, k), [1, 0])[0]), rate.get((c, k), [0, 0])[0]) for k in range(3))))
    # decomposition of the thin-cover turns
    cat = {}
    for gid, r in rows:
        if r["towersCov"] >= 2:
            c = "cover 3+" if r["towersCov"] >= 3 else "cover 2"
        elif r["T"] <= 2:
            c = "cover <=1: two towers or fewer stand"
        elif r["towersIn510"] <= 1:
            c = "cover <=1: 3+ towers stand, she is beyond the full range of all but one"
        else:
            c = "cover <=1: 3+ stand, 2+ within 510 of her, too weak to reach her"
        a = cat.setdefault(c, [0, 0, set()])
        a[0] += 1
        a[1] += r["kd"]
        a[2].add(gid)
    for c, a in sorted(cat.items()):
        print("  %-72s %5.1f turns a game (%4.1f %%), kd %.2f a game (%4.1f %%), %.2f a turn, games %d" % (c, a[0] / n, 100.0 * a[0] / len(rows), a[1] / n, 100.0 * a[1] / max(1, tot_kd), a[1] / a[0], len(a[2])))
    # cover lost to tower HP: towersIn510 - towersCov on contact turns; the kd if she had towersIn510 covering her (same knights stratum)
    saved = {}
    lost_cov = 0
    s_tot = 0.0
    for gid, r in rows:
        full = min(r["towersIn510"], 4)
        now = min(r["towersCov"], 4)
        if full > now:
            lost_cov += 1
            k = kstr(r)
            a, b = rate.get((now, k)), rate.get((full, k))
            if a and b and a[0] >= 20 and b[0] >= 20:
                s = max(0.0, a[1] / a[0] - b[1] / b[0])
                saved[gid] = saved.get(gid, 0.0) + s
                s_tot += s
    xs = [saved.get(gid, 0.0) for gid in G]
    lo, hi = boot_ci(xs)
    print("contact turns where an own tower within 510 of her does not reach her (its HP too low): %.1f a game (%.0f %% of the contact turns); own towers within 510 mean %.2f, covering her %.2f" % (
        lost_cov / n, 100.0 * lost_cov / len(rows), mean(r["towersIn510"] for _, r in rows), mean(r["towersCov"] for _, r in rows)))
    print("  if every own tower had its full range on those turns (the kd rate of the fuller cover, same knights): %.2f HP a game saved (95 %% %.2f..%.2f; rates held fixed) of %.2f from t%d" % (mean(xs), lo, hi, tot_kd / n, T0))
    r_, d_, a_ = cf_flips(G, saved)
    print("  counterfactual, that saved: lost races flipped %d, deaths survived %d (ahead then %d)" % (r_, d_, a_))
    half = {k: v / 2 for k, v in saved.items()}
    r_, d_, a_ = cf_flips(G, half)
    print("  counterfactual, half of it saved: lost races flipped %d, deaths survived %d (ahead then %d)" % (r_, d_, a_))
    # the same excluding turns with a giant out (towers there are low because giants bust them)
    saved2 = {}
    for gid, r in rows:
        if r["eGiants"] > 0:
            continue
        full = min(r["towersIn510"], 4)
        now = min(r["towersCov"], 4)
        if full > now:
            k = kstr(r)
            a, b = rate.get((now, k)), rate.get((full, k))
            if a and b and a[0] >= 20 and b[0] >= 20:
                saved2[gid] = saved2.get(gid, 0.0) + max(0.0, a[1] / a[0] - b[1] / b[0])
    r_, d_, a_ = cf_flips(G, saved2)
    print("  with no giant out only: %.2f HP a game; saved: lost races flipped %d, deaths survived %d (ahead then %d)" % (sum(saved2.values()) / n, r_, d_, a_))
    # the HP of the towers near her on contact turns
    print("  on contact turns from t%d: the nearest own tower's HP %.0f; towers under 700 HP %.2f of %.2f; the weakest %.0f" % (T0, mean(r["nearTHp"] for _, r in rows if r["nearTHp"] >= 0), mean(r["towersLow"] for _, r in rows), mean(r["T"] for _, r in rows),
          mean(r["minTHp"] for _, r in rows if r["minTHp"] >= 0)))


if __name__ == "__main__":
    for name in (sys.argv[1:] or ["v17", "v16"]):
        run(name)
