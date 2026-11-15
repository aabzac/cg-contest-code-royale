"""Walk-outs after turn 50: what the queen was doing when the wave that then reached her was still far (the 'alarm'
turn: the last turn before a contact episode with no enemy knight within 800 of her), and what the episode cost.
Usage: python -B -I walkouts.py [name ...]"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean, se, boot_ci, boot_diff
from late import cf_flips, episodes

T0 = 50


def label(r):
    if r["touchKind"] == "T":
        return "home"
    if r["cmd"] == "B":
        if r["what"] == "MINE":
            return "mine"
        if r["targetKind"] == "F" and r["what"] == "TOWER":
            return "tower site"
        if r["targetKind"] == "F":
            return "barracks"
        if r["targetKind"] == "T":
            return "to tower"
    return "move"


def purpose(us, t):
    """Her activity at turn t; a MOVE or a walk to a tower takes the last other label within 8 turns back."""
    l = label(us[t])
    if l in ("move", "to tower"):
        for k in range(t - 1, max(-1, t - 9), -1):
            l2 = label(us[k])
            if l2 not in ("move", "to tower"):
                return l2 if l2 != "home" else ("home" if l == "to tower" or k >= t - 2 else "off, from home")
        return "off, unknown"
    return l


def run(name):
    G = load(name)
    n = len(G)
    print("\n" + "=" * 100)
    print(name, n, "games")
    eps = []
    for gid, g in G.items():
        us = g["us"]
        for (a, b) in episodes(us, T0, gap=2):
            ta = a - 1
            while ta > max(0, a - 25) and us[ta]["k800"] > 0:
                ta -= 1
            p = purpose(us, ta)
            if p == "mine":
                p = "mine, income under 3 (the ladder's mine phase)" if us[ta]["income"] < 3 else "mine, income 3+ (DEAD_MINE errand or upgrade)"
            kd = sum(r["kd"] for r in us[a:b + 1])
            eps.append({"gid": gid, "a": a, "b": b, "ta": ta, "p": p, "kd": kd, "cov": us[a]["towersCov"], "hp": us[ta]["hp"], "ohp": g["op"][ta]["hp"],
                        "k": max(r["k250"] for r in us[a:b + 1]), "len": b - a + 1, "nearT": us[ta]["nearT"], "covTa": us[ta]["towersCov"], "fatal": g["m"]["dead"] and b >= len(us) - 1,
                        "lead": a - ta})
    base = [e["kd"] for e in eps if e["p"] == "home"]
    print("contact episodes from t%d (runs of k250 > 0, merged over single clear turns): %d (%.2f a game), kd %.2f an episode" % (T0, len(eps), len(eps) / n, mean(e["kd"] for e in eps)))
    print("by her activity on the alarm turn (the last turn before the episode with no enemy knight within 800, at most 25 turns back):")
    ps = sorted(set(e["p"] for e in eps), key=lambda p: -sum(1 for e in eps if e["p"] == p))
    saved = {}
    for p in ps:
        v = [e for e in eps if e["p"] == p]
        lo, hi = boot_ci([e["kd"] for e in v])
        ex = (mean(e["kd"] for e in v) - mean(base)) * len(v) / n if base else float("nan")
        d = boot_diff(base, [e["kd"] for e in v]) if p != "home" and base else (0, 0)
        print("  %-48s n %4d (%.2f a game) kd %.2f (95 %% %.2f..%.2f); less 'home' %+.2f (%+.2f..%+.2f), excess %.2f HP a game; cover at first contact %.2f (<=1: %.0f %%); nearest own tower at the alarm %.0f away; max knights %.1f; alarm to contact %.1f turns; fatal %d" % (
            p, len(v), len(v) / n, mean(e["kd"] for e in v), lo, hi, mean(e["kd"] for e in v) - mean(base), d[0], d[1], ex, mean(e["cov"] for e in v), 100.0 * mean(1 if e["cov"] <= 1 else 0 for e in v),
            mean(e["nearT"] for e in v), mean(e["k"] for e in v), mean(e["lead"] for e in v), sum(1 for e in v if e["fatal"])))
    out = [e for e in eps if e["p"] != "home"]
    for e in out:
        saved[e["gid"]] = saved.get(e["gid"], 0.0) + max(0.0, e["kd"] - mean(base))
    xs = [saved.get(gid, 0.0) for gid in G]
    lo, hi = boot_ci(xs)
    print("  all off-home starts: %d episodes (%.2f a game), kd %.2f a game; excess over a home start (floored at 0 an episode) %.2f HP a game (95 %% %.2f..%.2f)" % (len(out), len(out) / n, sum(e["kd"] for e in out) / n, mean(xs), lo, hi))
    r_, d_, a_ = cf_flips(G, saved)
    print("  counterfactual, that excess saved: lost races flipped %d, deaths survived %d (ahead then %d)" % (r_, d_, a_))
    half = {k: v / 2 for k, v in saved.items()}
    r_, d_, a_ = cf_flips(G, half)
    print("  counterfactual, half of it saved: lost races flipped %d, deaths survived %d (ahead then %d)" % (r_, d_, a_))
    # only mine walks of the ladder and tower-site/barracks walks (the ladder's walk-outs)
    lad = {}
    for e in out:
        if e["p"].startswith("mine, income under") or e["p"] in ("tower site", "barracks"):
            lad[e["gid"]] = lad.get(e["gid"], 0.0) + max(0.0, e["kd"] - mean(base))
    r_, d_, a_ = cf_flips(G, lad)
    print("  the ladder's walk-outs only (mine phase, tower site, barracks): excess %.2f HP a game; saved: lost races flipped %d, deaths survived %d (ahead then %d)" % (sum(lad.values()) / n, r_, d_, a_))
    # by our HP at the alarm
    print("  off-home starts by our HP at the alarm: ", end="")
    for lo_, hi_ in ((1, 15), (16, 30), (31, 200)):
        v = [e for e in out if lo_ <= e["hp"] <= hi_]
        h = [e for e in eps if e["p"] == "home" and lo_ <= e["hp"] <= hi_]
        print("HP %d-%d: n %d kd %.2f (home: n %d kd %.2f), fatal %d; " % (lo_, hi_, len(v), mean(e["kd"] for e in v) if v else 0, len(h), mean(e["kd"] for e in h) if h else 0, sum(1 for e in v if e["fatal"])), end="")
    print()
    # by lead/trail at the alarm
    for nm, f in (("leading", lambda e: e["hp"] > e["ohp"]), ("trailing or level", lambda e: e["hp"] <= e["ohp"])):
        v = [e for e in out if f(e)]
        h = [e for e in eps if e["p"] == "home" and f(e)]
        print("  %s at the alarm: off-home n %d (%.2f a game) kd %.2f; home n %d kd %.2f" % (nm, len(v), len(v) / n, mean(e["kd"] for e in v), len(h), mean(e["kd"] for e in h)))
    # the fatal episode of each death
    fat = {}
    for e in eps:
        if e["fatal"]:
            fat[e["gid"]] = e
    c = {}
    for e in fat.values():
        c[e["p"]] = c.get(e["p"], 0) + 1
    print("  the fatal episode's start by activity (deaths %d, with an episode from t%d: %d): %s" % (sum(1 for g in G.values() if g["m"]["dead"]), T0, len(fat), "; ".join("%s %d" % kv for kv in sorted(c.items(), key=lambda kv: -kv[1]))))
    # turns off home per game from t50 by label (exposure)
    tot = {}
    cnt = 0
    for g in G.values():
        us = g["us"]
        for r in us[T0:]:
            cnt += 1
            l = label(r)
            if l == "mine":
                l = "mine, income <3" if r["income"] < 3 else "mine, income 3+"
            tot[l] = tot.get(l, 0) + 1
    print("  her turns from t%d by label (a game): %s" % (T0, "; ".join("%s %.1f" % (k, v / n) for k, v in sorted(tot.items(), key=lambda kv: -kv[1]))))
    # mines built from t50: covered or not, how far
    mb = [e for g in G.values() for e in g["ev"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "MINE" and e["t"] >= T0 and e["cause"] == "free"]
    print("  mines built on a free site from t%d: %.2f a game; under an own tower's cover %.0f %%; fwd (0 home .. 1 enemy corner) mean %.2f, beyond 0.4: %.0f %%" % (
        T0, len(mb) / n, 100.0 * mean(e["covered"] for e in mb), mean(e["fwd"] for e in mb), 100.0 * mean(1 if e["fwd"] > 0.4 else 0 for e in mb)))
    tb = [e for g in G.values() for e in g["ev"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "TOWER" and e["t"] >= T0 and e["cause"] == "free"]
    bb = [e for g in G.values() for e in g["ev"] if e["us"] == 1 and e["event"] == "built" and e["kind"].startswith("BARR") and e["t"] >= T0]
    print("  towers built on a free site from t%d: %.2f a game (covered %.0f %%); barracks from t%d: %.2f a game (covered %.0f %%, fwd %.2f, turn median %d)" % (
        T0, len(tb) / n, 100.0 * mean(e["covered"] for e in tb), T0, len(bb) / n, 100.0 * mean(e["covered"] for e in bb) if bb else 0, mean(e["fwd"] for e in bb) if bb else 0, sorted(e["t"] for e in bb)[len(bb) // 2] if bb else -1))


if __name__ == "__main__":
    for name in (sys.argv[1:] or ["v17", "v16"]):
        run(name)
