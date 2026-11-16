"""What v19's rule did on the arena: v19's Gold games beside v18's, from the study probe's files and the games manifests.

Usage (from the repository root of the worktree):
  python -B -I docs/data/exp-2026-11-16-train-near/arena.py OUT.txt

Games: v19's three Gold uploads (agents 6888458, 6888575, 6888767) and v18's three (6885898, 6885932, 6886131), every
game P1 counts (v19 270, v18 288); the probes of arena.sh (replays/study/gold-v19-2026-11-16/probe-v19 and probe-v18).

A game is one recorded game of ours (the probe's rows us=1; the opponent's are us=0). Definitions:
- won: CG's rank 0 for our seat; death: lost with our final HP 0 or less; lost race: lost otherwise; kill: won with the
  enemy queen's final HP 0 or less; a removed player (a score of -1) counts as CG counts it.
- HP to knights: kd summed over the phase (ours: our rows; dealt: the opponent's rows).
- releases: our knight wave rows, each weighted by the barracks that released together; a release's damage and
  distance are the probe's (the HP its knights take off the enemy queen; the distance to her at the release).
- the second barracks: our second "built BARRACKS-K" event; barracks lost to the enemy queen: "lost BARRACKS-K" with
  the cause "queen".
- first contact: the first turn with an enemy knight within 250 of our queen; its towers: own towers standing then.
- expected wins: the sum over a version's games of 1 / (1 + exp(-(R - r) / S)) with r the opponent's rating at the
  fetch, S Gold's fitted scale (3.22) and R a version's pooled performance (tools/arena_compare.py).
Differences are v19 less v18 between two sets of games (different opponents): a bootstrap over games within each version,
2000 resamples, random.Random(1), the 2.5 and 97.5 percentiles.
"""
import csv
import json
import math
import os
import random
import sys
from collections import Counter, defaultdict

VERSIONS = {
    "v18": {"agents": [6885898, 6885932, 6886131], "date": "2026-11-16", "probe": "replays/study/gold-v19-2026-11-16/probe-v18"},
    "v19": {"agents": [6888458, 6888575, 6888767], "date": "2026-11-16", "probe": "replays/study/gold-v19-2026-11-16/probe-v19"},
}
PHASES = [(0, 50), (50, 100), (100, 150), (150, 200), (200, 250)]
SCALE = 3.22
PERF = {"v18": 23.72, "v19": 25.12}


def fnum(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0.0


def load(ver):
    spec = VERSIONS[ver]
    man = {}
    for i, a in enumerate(spec["agents"]):
        m = json.load(open("docs/data/arena-%d-games-%s.json" % (a, spec["date"]), encoding="utf-8"))
        for g in m["games"]:
            g = dict(g)
            g["upload"] = i + 1
            man[str(g["gameId"])] = g
    turns, events, waves = defaultdict(list), defaultdict(list), defaultdict(list)
    for name, store in (("turns", turns), ("events", events), ("waves", waves)):
        with open(os.path.join(spec["probe"], name + ".csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                store[(r["gid"], r["us"])].append(r)
    games = []
    for gid, m in man.items():
        ts = sorted(turns.get((gid, "1"), []), key=lambda r: int(r["t"]))
        if not ts:
            continue
        opp = sorted(turns.get((gid, "0"), []), key=lambda r: int(r["t"]))
        ev = sorted(events.get((gid, "1"), []), key=lambda r: int(r["t"]))
        oev = events.get((gid, "0"), [])
        wv = sorted(waves.get((gid, "1"), []), key=lambda r: int(r["t"]))
        owv = waves.get((gid, "0"), [])
        seat = m["seat"]
        won = m["ranks"][seat] == 0
        hp_end, ohp_end = fnum(ts[-1]["hpAfter"]), fnum(opp[-1]["hpAfter"]) if opp else 0.0
        g = {"gid": int(gid), "upload": m["upload"], "seat": seat, "rating": (m.get("opponent") or {}).get("ratingAtFetch"),
             "opp": (m.get("opponent") or {}).get("pseudo"), "won": 1.0 if won else 0.0,
             "death": 1.0 if (not won and hp_end <= 0) else 0.0, "race_lost": 1.0 if (not won and hp_end > 0) else 0.0,
             "kill": 1.0 if (won and ohp_end <= 0) else 0.0, "race_won": 1.0 if (won and ohp_end > 0) else 0.0,
             "tie": 1.0 if m["scores"][0] == m["scores"][1] else 0.0, "scores": m["scores"], "ranks": m["ranks"],
             "removed": 1.0 if min(m["scores"]) < 0 else 0.0, "turns": float(int(ts[-1]["t"]) + 1), "margin": hp_end - ohp_end,
             "wv": wv}
        for a, b in PHASES + [(100, 250), (0, 250), (50, 250)]:
            g["kd%d_%d" % (a, b)] = sum(fnum(r["kd"]) for r in ts[a:b])
            g["okd%d_%d" % (a, b)] = sum(fnum(r["kd"]) for r in opp[a:b])
            g["rel%d_%d" % (a, b)] = float(sum(int(w["barracks"]) for w in wv if w["type"] == "K" and a <= int(w["t"]) < b))
            g["orel%d_%d" % (a, b)] = float(sum(int(w["barracks"]) for w in owv if w["type"] == "K" and a <= int(w["t"]) < b))
        fc = next((r for r in ts if fnum(r["k250"]) > 0), None)
        g["fc1"] = 1.0 if fc is not None and fnum(fc["T"]) <= 1 else 0.0
        b = sorted(int(e["t"]) for e in ev if e["event"] == "built" and e["kind"] == "BARRACKS-K")
        g["b2"] = 1.0 if len(b) >= 2 else 0.0
        g["b2turn"] = float(b[1]) if len(b) >= 2 else None
        g["blost"] = float(sum(1 for e in ev if e["event"] == "lost" and e["kind"] == "BARRACKS-K" and e["cause"] == "queen"))
        for t in (100, 150, 200):
            g["T%d" % t] = fnum(ts[t]["T"]) if t < len(ts) else None
            g["oinc%d" % t] = fnum(opp[t]["income"]) if t < len(opp) else None
            g["inc%d" % t] = fnum(ts[t]["income"]) if t < len(ts) else None
        g["thp100"] = fnum(ts[100]["thpSum"]) if 100 < len(ts) else None
        g["gold"] = sum(fnum(r["income"]) for r in ts)
        g["ogold"] = sum(fnum(r["income"]) for r in opp)
        g["omines_creep"] = float(sum(1 for e in oev if e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "creep"))
        g["mines_creep"] = float(sum(1 for e in ev if e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "creep"))
        g["giants"] = 1.0 if any(w["type"] == "G" for w in owv) else 0.0
        g["towers_giant"] = float(sum(1 for e in ev if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant"))
        games.append(g)
    games.sort(key=lambda x: x["gid"])
    return games


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def boot_diff(a, b, f, n=2000, seed=1):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        ra = [a[rnd.randrange(len(a))] for _ in a]
        rb = [b[rnd.randrange(len(b))] for _ in b]
        out.append(f(rb) - f(ra))
    out.sort()
    return out[int(0.025 * n)], out[int(0.975 * n)]


def stat(f):
    def s(games):
        return mean([f(g) for g in games])
    return s


MEASURES = [
    ("won, share of games", lambda g: g["won"]),
    ("kills of the enemy queen, share", lambda g: g["kill"]),
    ("won races, share", lambda g: g["race_won"]),
    ("lost races, share", lambda g: g["race_lost"]),
    ("our queen's deaths, share", lambda g: g["death"]),
    ("game length, turns", lambda g: g["turns"]),
    ("opponent's rating", lambda g: g["rating"]),
    ("enemy giants in the game, share", lambda g: g["giants"]),
    ("the enemy queen's HP to our knights, turns 0-49", lambda g: g["okd0_50"]),
    ("the same, turns 50-99", lambda g: g["okd50_100"]),
    ("the same, turns 100-149", lambda g: g["okd100_150"]),
    ("the same, turns 150-199", lambda g: g["okd150_200"]),
    ("the same, turns 200-249", lambda g: g["okd200_250"]),
    ("the same, turns 100-249", lambda g: g["okd100_250"]),
    ("the same, the game", lambda g: g["okd0_250"]),
    ("HP to knights, turns 0-49", lambda g: g["kd0_50"]),
    ("HP to knights, turns 50-99", lambda g: g["kd50_100"]),
    ("HP to knights, turns 100-249", lambda g: g["kd100_250"]),
    ("HP to knights, the game", lambda g: g["kd0_250"]),
    ("the final margin, our HP less theirs", lambda g: g["margin"]),
    ("our knight releases, turns 0-99", lambda g: g["rel0_50"] + g["rel50_100"]),
    ("our knight releases, turns 100-249", lambda g: g["rel100_250"]),
    ("their knight releases, turns 100-249", lambda g: g["orel100_250"]),
    ("the second barracks built, share", lambda g: g["b2"]),
    ("its turn (games that built it)", lambda g: g["b2turn"]),
    ("our barracks lost to the enemy queen, a game", lambda g: g["blost"]),
    ("their mines lost to our knights, a game", lambda g: g["omines_creep"]),
    ("our mines lost to their knights, a game", lambda g: g["mines_creep"]),
    ("gold mined, ours", lambda g: g["gold"]),
    ("gold mined, theirs", lambda g: g["ogold"]),
    ("the opponent's income at turn 150", lambda g: g["oinc150"]),
    ("own towers at turn 100", lambda g: g["T100"]),
    ("own towers at turn 150", lambda g: g["T150"]),
    ("own towers lost to giants, a game", lambda g: g["towers_giant"]),
    ("first contact with one own tower or none, share", lambda g: g["fc1"]),
]


def main():
    out = sys.argv[1]
    v18, v19 = load("v18"), load("v19")
    L = ["v19's Gold games beside v18's (docs/data/exp-2026-11-16-train-near/arena.py)."]
    for name, gs in (("v18", v18), ("v19", v19)):
        per = defaultdict(list)
        for g in gs:
            per[g["upload"]].append(g)
        L.append("%s: %d games; by upload: %s; removed players %d, equal scores %d" % (
            name, len(gs), ", ".join("%d: %d games, %d won, %d kills, %d deaths, %d lost races" % (
                u, len(x), sum(g["won"] for g in x), sum(g["kill"] for g in x), sum(g["death"] for g in x), sum(g["race_lost"] for g in x))
                for u, x in sorted(per.items())), sum(g["removed"] for g in gs), sum(g["tie"] for g in gs)))

    L.append("")
    L.append("== all games: v18 %d games, v19 %d games" % (len(v18), len(v19)))
    L.append("%-52s %10s %10s %10s   %s" % ("measure", "v18", "v19", "v19-v18", "95 % (bootstrap)"))
    for name, f in MEASURES:
        s = stat(f)
        va, vb = s(v18), s(v19)
        lo, hi = boot_diff(v18, v19, s)
        L.append("%-52s %10.3f %10.3f %+10.3f   %+.3f..%+.3f" % (name, va, vb, vb - va, lo, hi))

    L.append("")
    L.append("== our releases from turn 100 on, pooled over the releases (damage: the HP a release takes off the enemy queen)")
    for name, gs in (("v18", v18), ("v19", v19)):
        rows = [w for g in gs for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 100]
        one = [w for w in rows if w["barracks"] == "1"]
        two = [w for w in rows if w["barracks"] != "1"]
        trainings = sum(int(w["barracks"]) for w in rows)
        L.append("  %s: %.2f releases a game (%.2f barracks-trainings); damage a release %.2f, a barracks-training %.2f; distance %.0f; enemy towers %.2f; "
                 "one barracks %d releases at %.2f from %.0f, two %d at %.2f from %.0f" % (
                     name, len(rows) / float(len(gs)), trainings / float(len(gs)), mean([fnum(w["damage"]) for w in rows]),
                     sum(fnum(w["damage"]) for w in rows) / max(1, trainings), mean([fnum(w["dist"]) for w in rows]), mean([fnum(w["enemyTowers"]) for w in rows]),
                     len(one), mean([fnum(w["damage"]) for w in one]), mean([fnum(w["dist"]) for w in one]),
                     len(two), mean([fnum(w["damage"]) for w in two]) if two else float("nan"), mean([fnum(w["dist"]) for w in two]) if two else float("nan")))
        for lo, hi in ((0, 700), (700, 900), (900, 1100), (1100, 9999)):
            sub = [w for w in rows if lo <= fnum(w["dist"]) < hi]
            if sub:
                L.append("     distance %4d-%4d: %4d releases (%.0f %%), damage %.2f, against 3 towers or more %.2f" % (
                    lo, hi, len(sub), 100.0 * len(sub) / len(rows), mean([fnum(w["damage"]) for w in sub]),
                    mean([fnum(w["damage"]) for w in sub if int(w["enemyTowers"]) >= 3])))

    for name, gs in (("v18", v18), ("v19", v19)):
        L.append("")
        L.append("== %s by the opponent's rating" % name)
        for lo, hi in ((0, 20), (20, 22), (22, 24), (24, 26), (26, 99)):
            sub = [g for g in gs if g["rating"] is not None and lo <= g["rating"] < hi]
            if sub:
                L.append("  %2d-%2d: %3d games, won %5.1f %%, kills %2d, deaths %2d, lost races %2d; dealt %.1f (from turn 100 %.1f), taken %.1f (from turn 100 %.1f)" % (
                    lo, hi, len(sub), 100.0 * mean([g["won"] for g in sub]), sum(g["kill"] for g in sub), sum(g["death"] for g in sub), sum(g["race_lost"] for g in sub),
                    mean([g["okd0_250"] for g in sub]), mean([g["okd100_250"] for g in sub]), mean([g["kd0_250"] for g in sub]), mean([g["kd100_250"] for g in sub])))

    L.append("")
    L.append("== expected wins by the opponents' ratings (Gold's scale %.2f)" % SCALE)
    for name, gs in (("v18", v18), ("v19", v19)):
        rated = [g for g in gs if g["rating"] is not None]
        L.append("  %s: %d games, %d won; at v18's performance %.2f expected %.1f, at v19's %.2f expected %.1f" % (
            name, len(rated), sum(g["won"] for g in rated), PERF["v18"], sum(1 / (1 + math.exp(-(PERF["v18"] - g["rating"]) / SCALE)) for g in rated),
            PERF["v19"], sum(1 / (1 + math.exp(-(PERF["v19"] - g["rating"]) / SCALE)) for g in rated)))

    L.append("")
    L.append("== per upload: won, kills, deaths, lost races (shares); dealt and taken from turn 100 on; the opponent's rating")
    for name, gs in (("v18", v18), ("v19", v19)):
        per = defaultdict(list)
        for g in gs:
            per[g["upload"]].append(g)
        for u, x in sorted(per.items()):
            L.append("  %s upload %d: %5.1f %%, %4.1f %%, %4.1f %%, %4.1f %%; %5.2f and %5.2f; %.2f" % (
                name, u, 100.0 * mean([g["won"] for g in x]), 100.0 * mean([g["kill"] for g in x]), 100.0 * mean([g["death"] for g in x]),
                100.0 * mean([g["race_lost"] for g in x]), mean([g["okd100_250"] for g in x]), mean([g["kd100_250"] for g in x]), mean([g["rating"] for g in x])))

    for name, gs in (("v18", v18), ("v19", v19)):
        L.append("")
        L.append("== %s: races, the margin (our final HP less theirs)" % name)
        wonr = [g for g in gs if g["race_won"]]
        lost = [g for g in gs if g["race_lost"]]
        L.append("  won races %d: margin mean %.1f, within 3 HP %d, within 5 %d; lost races %d: margin mean %.1f, within 3 HP %d, within 5 %d, within 10 %d" % (
            len(wonr), mean([g["margin"] for g in wonr]), sum(1 for g in wonr if g["margin"] <= 3), sum(1 for g in wonr if g["margin"] <= 5),
            len(lost), mean([-g["margin"] for g in lost]), sum(1 for g in lost if -g["margin"] <= 3), sum(1 for g in lost if -g["margin"] <= 5),
            sum(1 for g in lost if -g["margin"] <= 10)))

    for name, gs in (("v18", v18), ("v19", v19)):
        L.append("")
        L.append("== %s: opponents met 6 times or more, and the Gold boss (no pseudo)" % name)
        per = defaultdict(list)
        for g in gs:
            per[g["opp"] or "(boss)"].append(g)
        for opp, sub in sorted(per.items(), key=lambda kv: -len(kv[1])):
            if len(sub) >= 6 or opp == "(boss)":
                L.append("  %-18s %2d games, won %2d, lost races %2d, deaths %2d, rating %.2f; dealt %.1f, taken %.1f" % (
                    opp, len(sub), sum(g["won"] for g in sub), sum(g["race_lost"] for g in sub), sum(g["death"] for g in sub),
                    mean([g["rating"] for g in sub]), mean([g["okd0_250"] for g in sub]), mean([g["kd0_250"] for g in sub])))
        for g in gs:
            if g["opp"] is None:
                L.append("    boss game %d upload %d seat %d: scores %s, %s, %d turns" % (g["gid"], g["upload"], g["seat"], g["scores"], "won" if g["won"] else "lost", g["turns"]))

    L.append("")
    L.append("== v19's games with equal scores (CG's ranks; docs/rules/inferred.md) and with a removed player")
    for g in v19:
        if g["tie"] or g["removed"]:
            L.append("  %d upload %d seat %d vs %s: scores %s, ranks %s, %s, %d turns" % (
                g["gid"], g["upload"], g["seat"], g["opp"], g["scores"], g["ranks"], "won" if g["won"] else "lost", g["turns"]))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
