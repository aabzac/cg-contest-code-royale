"""The defence rule after turn 50: BUILD ... TOWER on a free site with an enemy knight within 250 (the walk to it and the
build), priced against the kiting MOVE on turns of the same cover and knight count; the fate of the towers built; the
rebuild loop under giants.
Usage: python -B -I defence.py [name ...]"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean, se, boot_ci, boot_diff
from late import cf_flips

T0 = 50


def is_def(r):
    return r["cmd"] == "B" and r["what"] == "TOWER" and r["targetKind"] == "F" and r["k250"] > 0


def stratum(r):
    c = min(r["towersCov"], 2)
    k = 0 if r["k250"] <= 2 else (1 if r["k250"] <= 5 else 2)
    return (c, k)


def run(name):
    G = load(name)
    n = len(G)
    print("\n" + "=" * 100)
    print(name, n, "games")
    # the MOVE baseline by stratum (contact turns from T0), kd on the turn and over the turn and the next two
    def kd3(us, t):
        return sum(r["kd"] for r in us[t:t + 3])
    base, dfn = {}, {}
    per_game = {}
    for gid, g in G.items():
        us = g["us"]
        for r in us:
            if r["t"] < T0 or r["k250"] == 0:
                continue
            s = stratum(r)
            if r["cmd"] == "M":
                b = base.setdefault(s, [0, 0, 0])
                b[0] += 1
                b[1] += r["kd"]
                b[2] += kd3(us, r["t"])
            elif is_def(r):
                d = dfn.setdefault(s, [0, 0, 0])
                d[0] += 1
                d[1] += r["kd"]
                d[2] += kd3(us, r["t"])
    print("contact turns from t%d by stratum (own towers covering her 0 / 1 / 2+; knights within 250: 1-2 / 3-5 / 6+): defence BUILD on a free site vs the kiting MOVE; kd on the turn (and over 3 turns)" % T0)
    tot_d = sum(d[0] for d in dfn.values())
    excess1 = excess3 = 0.0
    for s in sorted(set(base) | set(dfn)):
        b = base.get(s, [0, 0, 0])
        d = dfn.get(s, [0, 0, 0])
        if d[0] and b[0]:
            excess1 += d[1] - d[0] * b[1] / b[0]
            excess3 += d[2] - d[0] * b[2] / b[0]
        print("  cover %s, knights %s: defence n %5d, kd %.2f (3 turns %.2f) | MOVE n %5d, kd %.2f (3 turns %.2f)" % (
            ("0", "1", "2+")[s[0]], ("1-2", "3-5", "6+")[s[1]], d[0], d[1] / max(1, d[0]), d[2] / max(1, d[0]), b[0], b[1] / max(1, b[0]), b[2] / max(1, b[0])))
    print("  defence turns in contact from t%d: %.2f a game; kd on them %.2f a game; excess over MOVE in the same stratum: %.2f HP a game on the turn (%.2f a defence turn), %.2f a game over 3 turns (overlapping windows)" % (
        T0, tot_d / n, sum(d[1] for d in dfn.values()) / n, excess1 / n, excess1 / max(1, tot_d), excess3 / n))
    # per game: defence turns, kd, by giants out or not; the per-game excess for the counterfactual
    rows = []
    saved = {}
    for gid, g in G.items():
        us = g["us"]
        d = [r for r in us if r["t"] >= T0 and is_def(r)]
        e = 0.0
        for r in d:
            b = base.get(stratum(r))
            if b and b[0]:
                e += r["kd"] - b[1] / b[0]
        saved[gid] = max(0.0, e)
        rows.append((len(d), sum(r["kd"] for r in d), sum(1 for r in d if r["eGiants"] > 0), sum(r["kd"] for r in d if r["eGiants"] > 0), g["m"]))
    print("  with an enemy giant out: %.2f defence turns a game, kd %.2f a game; without: %.2f turns, kd %.2f" % (sum(x[2] for x in rows) / n, sum(x[3] for x in rows) / n,
          sum(x[0] - x[2] for x in rows) / n, sum(x[1] - x[3] for x in rows) / n))
    for label, f in (("deaths", lambda m: m["dead"]), ("lost races", lambda m: m["race"] and not m["won"]), ("won", lambda m: m["won"])):
        xs = [x for x in rows if f(x[4])]
        if xs:
            print("    %-10s n %3d: defence turns %.1f a game, kd on them %.2f (with a giant out %.2f)" % (label, len(xs), mean(x[0] for x in xs), mean(x[1] for x in xs), mean(x[3] for x in xs)))
    r_, d_, a_ = cf_flips(G, saved)
    print("  counterfactual, the stratum excess saved in each game: lost races flipped %d, deaths survived %d (ahead then %d)" % (r_, d_, a_))
    allsaved = {gid: float(sum(r["kd"] for r in g["us"] if r["t"] >= T0 and is_def(r))) for gid, g in G.items()}
    r_, d_, a_ = cf_flips(G, allsaved)
    print("  counterfactual, all the kd of the defence turns saved (upper bound): lost races flipped %d, deaths survived %d (ahead then %d)" % (r_, d_, a_))
    # towers built on a free site from T0 with a knight within 250 on the build turn: how long they live
    lives, lives_g = [], []
    loop_builds = loop_games = 0
    loop_kd = 0
    for gid, g in G.items():
        us, ev = g["us"], g["ev"]
        lost = [e for e in ev if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] != "rebuilt"]
        built = [e for e in ev if e["us"] == 1 and e["event"] == "built" and e["kind"] == "TOWER" and e["cause"] == "free" and e["t"] >= T0]
        lg = 0
        for b in built:
            if b["t"] >= len(us):
                continue
            r = us[b["t"]]
            end = [(e["t"], e["cause"]) for e in lost if e["site"] == b["site"] and e["t"] > b["t"]]
            life = (min(end)[0] - b["t"]) if end else None
            cause = min(end)[1] if end else "stands"
            if r["k250"] > 0:
                (lives_g if r["eGiants"] > 0 else lives).append((life, cause))
            # the rebuild loop: an own tower on this site fell to a giant within the 10 turns before
            if any(e["site"] == b["site"] and e["cause"] == "giant" and b["t"] - 10 <= e["t"] <= b["t"] for e in lost):
                loop_builds += 1
                lg += 1
                loop_kd += sum(x["kd"] for x in us[b["t"]:b["t"] + 3])
        if lg:
            loop_games += 1
    for label, L in (("no giant out", lives), ("a giant out", lives_g)):
        dead = [l for (l, c) in L if l is not None]
        print("  towers built under a knight within 250 from t%d, %s: %d (%.2f a game); fell later %d (%.0f %%): to a giant %d, melt %d; of the fallen, within 5 turns %d, within 10 %d; median life %s" % (
            T0, label, len(L), len(L) / n, len(dead), 100.0 * len(dead) / max(1, len(L)), sum(1 for (l, c) in L if c == "giant"), sum(1 for (l, c) in L if c == "melt"),
            sum(1 for l in dead if l <= 5), sum(1 for l in dead if l <= 10), sorted(dead)[len(dead) // 2] if dead else "-"))
    print("  rebuild loop (a tower built on a site where an own tower fell to a giant within the 10 turns before): %d builds in %d games (%.2f a game over all games); kd on the build turn and the next two %.2f a build" % (
        loop_builds, loop_games, loop_builds / n, loop_kd / max(1, loop_builds)))
    # games by rebuild loops
    lg = {}
    for gid, g in G.items():
        us, ev = g["us"], g["ev"]
        lost = [e for e in ev if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant"]
        built = [e for e in ev if e["us"] == 1 and e["event"] == "built" and e["kind"] == "TOWER" and e["cause"] == "free"]
        c = sum(1 for b in built if any(e["site"] == b["site"] and b["t"] - 10 <= e["t"] <= b["t"] for e in lost))
        lg[gid] = c
    for lo, hi in ((1, 2), (3, 99)):
        gs = [G[gid] for gid, c in lg.items() if lo <= c <= hi]
        if gs:
            print("    games with %d-%d loop rebuilds: %d, won %d, deaths %d, lost races %d" % (lo, hi, len(gs), sum(1 for g in gs if g["m"]["won"]), sum(1 for g in gs if g["m"]["dead"]), sum(1 for g in gs if g["m"]["race"] and not g["m"]["won"])))


if __name__ == "__main__":
    for name in (sys.argv[1:] or ["v17", "v16"]):
        run(name)
