"""What v20's rules did on the arena: v20's Gold games beside v19's, from the study probe's files and the games manifests.

Usage (from the repository root of the worktree):
  python -B -I docs/data/exp-2026-11-17-press-towers/arena.py OUT.txt

Games: v20's three Gold uploads (agents 6891034, 6891820, 6894506) and v19's three (6888458, 6888575, 6888767), every
game P1 counts (v20 295, v19 304); the probes of arena.sh (replays/study/gold-v20-2026-11-17/probe-v20 and probe-v19).

A game is one recorded game of ours (the probe's rows us=1; the opponent's are us=0). Definitions:
- won: CG's rank 0 for our seat; death: lost with our final HP 0 or less; lost race: lost otherwise; kill: won with the
  enemy queen's final HP 0 or less; a removed player (a score of -1) counts as CG counts it.
- HP to knights: kd summed over the phase (ours: our rows; dealt: the opponent's rows).
- T: own towers standing on the state before the turn; a game that ends before the turn asked for is left out of that row.
- a tower built: our "built TOWER" event (every one is on a free site); its state is the state before its turn: threat
  (an enemy knight within 250 of our queen), hold (one within 500, none within 250) or clear; covered: the site's centre
  inside an own tower's range.
- a booming opponent: the opponent holds four mines or more at some turn before turn 120 (its M column), the study's
  marker (docs/data/study-2026-11-17-next-candidate/stall.py, section 9); the gate is open on a turn while it holds four.
- releases: knight wave rows, each weighted by the barracks that released together.
- the second barracks: our second "built BARRACKS-K" event.
- expected wins: the sum over a version's games of 1 / (1 + exp(-(R - r) / S)) with r the opponent's rating at the
  fetch, S Gold's fitted scale (3.59) and R a version's pooled performance (tools/arena_compare.py).
Differences are v20 less v19 between two sets of games (different opponents): a bootstrap over games within each version,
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
    "v19": {"agents": [6888458, 6888575, 6888767], "date": "2026-11-16", "probe": "replays/study/gold-v20-2026-11-17/probe-v19"},
    "v20": {"agents": [6891034, 6891820, 6894506], "date": "2026-11-17", "probe": "replays/study/gold-v20-2026-11-17/probe-v20"},
}
PHASES = [(0, 50), (50, 100), (100, 150), (150, 200), (200, 250)]
SCALE = 3.59
PERF = {"v19": 25.59, "v20": 24.57}
BANDS = ((-99, 17), (17, 20), (20, 22), (22, 24), (24, 99))  # a player the referee removes on turn 0 is rated below 0


def fnum(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0.0


def state(r):
    return "threat" if fnum(r["k250"]) > 0 else "hold" if fnum(r["k500"]) > 0 else "clear"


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
             "wv": wv, "ts": ts, "op": opp, "ev": ev}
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
        for t in (50, 75, 100, 150, 200):
            g["T%d" % t] = fnum(ts[t]["T"]) if t < len(ts) else None
            g["oinc%d" % t] = fnum(opp[t]["income"]) if t < len(opp) else None
            g["inc%d" % t] = fnum(ts[t]["income"]) if t < len(ts) else None
            g["oM%d" % t] = fnum(opp[t]["M"]) if t < len(opp) else None
            g["thp%d" % t] = fnum(ts[t]["thpSum"]) if t < len(ts) else None
        g["low3"] = (1.0 if g["T100"] <= 3 else 0.0) if g["T100"] is not None else None
        g["gold"] = sum(fnum(r["income"]) for r in ts)
        g["ogold"] = sum(fnum(r["income"]) for r in opp)
        g["omines_creep"] = float(sum(1 for e in oev if e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "creep"))
        g["mines_creep"] = float(sum(1 for e in ev if e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "creep"))
        g["giants"] = 1.0 if any(w["type"] == "G" for w in owv) else 0.0
        g["towers_giant"] = float(sum(1 for e in ev if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant"))
        g["towers_melt"] = float(sum(1 for e in ev if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "melt"))
        first4 = next((int(r["t"]) for r in opp if fnum(r["M"]) >= 4), None)
        g["boom"] = 1.0 if first4 is not None and first4 < 120 else 0.0
        g["first4"] = first4
        # the towers we built, by the state before the turn and by the gate
        tb = [e for e in ev if e["event"] == "built" and e["kind"] == "TOWER"]
        g["tb"] = float(len(tb))
        g["tb100"] = float(sum(1 for e in tb if int(e["t"]) < 100))
        for st in ("threat", "hold", "clear"):
            g["tb_" + st] = 0.0
            g["tbg_" + st] = 0.0
        g["tbg"] = 0.0
        g["tbg_hold_cov"] = 0.0
        g["tb_hold_cov"] = 0.0
        for e in tb:
            t = int(e["t"])
            st = state(ts[t]) if t < len(ts) else "clear"
            g["tb_" + st] += 1
            if st == "hold" and e["covered"] == "1":
                g["tb_hold_cov"] += 1
            if t >= 30 and t < len(opp) and fnum(opp[t]["M"]) >= 4:
                g["tbg"] += 1
                g["tbg_" + st] += 1
                if st == "hold" and e["covered"] == "1":
                    g["tbg_hold_cov"] += 1
        # the turns with the gate open (from turn 30, the opponent at four mines or more, fewer than six own towers)
        gt = Counter()
        for r, q in zip(ts, opp):
            if int(r["t"]) < 30 or fnum(q["M"]) < 4 or int(fnum(r["T"])) >= 6:
                continue
            st = state(r)
            gt[st] += 1
            if st != "threat" and fnum(r["covFree"]) > 0 and 0 <= fnum(r["nearCovFree"]) < 220:
                gt[st + "_site"] += 1
                if r["cmd"] == "B" and r["what"] == "TOWER" and r["targetKind"] == "F":
                    gt[st + "_site_tower"] += 1
                elif r["cmd"] == "B" and r["what"] == "TOWER" and r["targetKind"] == "T":
                    gt[st + "_site_topup"] += 1
        g["gate"] = gt
        g["gate_open"] = 1.0 if sum(gt[k] for k in ("threat", "hold", "clear")) > 0 else 0.0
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
    ("a booming opponent (four mines before turn 120), share", lambda g: g["boom"]),
    ("own towers at turn 50", lambda g: g["T50"]),
    ("own towers at turn 75", lambda g: g["T75"]),
    ("own towers at turn 100", lambda g: g["T100"]),
    ("own towers at turn 150", lambda g: g["T150"]),
    ("own towers at turn 200", lambda g: g["T200"]),
    ("three own towers or fewer at turn 100, share", lambda g: g["low3"]),
    ("the towers' HP at turn 100, summed", lambda g: g["thp100"]),
    ("towers built, a game", lambda g: g["tb"]),
    ("towers built before turn 100", lambda g: g["tb100"]),
    ("towers built in the hold (a knight within 500)", lambda g: g["tb_hold"]),
    ("the same on a covered site", lambda g: g["tb_hold_cov"]),
    ("towers built under threat (a knight within 250)", lambda g: g["tb_threat"]),
    ("towers built with no knight within 500", lambda g: g["tb_clear"]),
    ("towers built with the gate open", lambda g: g["tbg"]),
    ("the same in the hold on a covered site", lambda g: g["tbg_hold_cov"]),
    ("own towers lost to giants, a game", lambda g: g["towers_giant"]),
    ("own towers melted, a game", lambda g: g["towers_melt"]),
    ("HP to knights, turns 0-49", lambda g: g["kd0_50"]),
    ("HP to knights, turns 50-99", lambda g: g["kd50_100"]),
    ("HP to knights, turns 100-149", lambda g: g["kd100_150"]),
    ("HP to knights, turns 150-199", lambda g: g["kd150_200"]),
    ("HP to knights, turns 200-249", lambda g: g["kd200_250"]),
    ("HP to knights, the game", lambda g: g["kd0_250"]),
    ("the enemy queen's HP to our knights, turns 0-99", lambda g: g["okd0_50"] + g["okd50_100"]),
    ("the same, turns 100-249", lambda g: g["okd100_250"]),
    ("the same, the game", lambda g: g["okd0_250"]),
    ("the final margin, our HP less theirs", lambda g: g["margin"]),
    ("our knight releases, turns 0-99", lambda g: g["rel0_50"] + g["rel50_100"]),
    ("our knight releases, turns 100-249", lambda g: g["rel100_250"]),
    ("their knight releases, turns 0-99", lambda g: g["orel0_50"] + g["orel50_100"]),
    ("their knight releases, turns 100-249", lambda g: g["orel100_250"]),
    ("the second barracks built, share", lambda g: g["b2"]),
    ("its turn (games that built it)", lambda g: g["b2turn"]),
    ("their mines lost to our knights, a game", lambda g: g["omines_creep"]),
    ("our mines lost to their knights, a game", lambda g: g["mines_creep"]),
    ("gold mined, ours", lambda g: g["gold"]),
    ("gold mined, theirs", lambda g: g["ogold"]),
    ("our income at turn 100", lambda g: g["inc100"]),
    ("the opponent's income at turn 100", lambda g: g["oinc100"]),
    ("the opponent's income at turn 150", lambda g: g["oinc150"]),
    ("the opponent's mines at turn 100", lambda g: g["oM100"]),
    ("first contact with one own tower or none, share", lambda g: g["fc1"]),
]


def cls_line(name, gs):
    if not gs:
        return "  %-52s no games" % name
    return ("  %-52s %3d games, won %5.1f %% (%3d), kills %2d, deaths %2d (%4.1f %%), lost races %2d (%4.1f %%); the opponent's rating %.2f; "
            "own towers at turn 100 %.2f, at 150 %.2f; HP to knights %.1f (from turn 100 %.1f)" % (
                name, len(gs), 100.0 * mean([g["won"] for g in gs]), sum(g["won"] for g in gs), sum(g["kill"] for g in gs), sum(g["death"] for g in gs),
                100.0 * mean([g["death"] for g in gs]), sum(g["race_lost"] for g in gs), 100.0 * mean([g["race_lost"] for g in gs]),
                mean([g["rating"] for g in gs]), mean([g["T100"] for g in gs]), mean([g["T150"] for g in gs]),
                mean([g["kd0_250"] for g in gs]), mean([g["kd100_250"] for g in gs])))


def main():
    out = sys.argv[1]
    v19, v20 = load("v19"), load("v20")
    both = (("v19", v19), ("v20", v20))
    L = ["v20's Gold games beside v19's (docs/data/exp-2026-11-17-press-towers/arena.py)."]
    for name, gs in both:
        per = defaultdict(list)
        for g in gs:
            per[g["upload"]].append(g)
        L.append("%s: %d games; by upload: %s; removed players %d, equal scores %d" % (
            name, len(gs), ", ".join("%d: %d games, %d won, %d kills, %d deaths, %d lost races" % (
                u, len(x), sum(g["won"] for g in x), sum(g["kill"] for g in x), sum(g["death"] for g in x), sum(g["race_lost"] for g in x))
                for u, x in sorted(per.items())), sum(g["removed"] for g in gs), sum(g["tie"] for g in gs)))

    L.append("")
    L.append("== all games: v19 %d games, v20 %d games" % (len(v19), len(v20)))
    L.append("%-56s %10s %10s %10s   %s" % ("measure", "v19", "v20", "v20-v19", "95 % (bootstrap)"))
    for name, f in MEASURES:
        s = stat(f)
        va, vb = s(v19), s(v20)
        lo, hi = boot_diff(v19, v20, s)
        L.append("%-56s %10.3f %10.3f %+10.3f   %+.3f..%+.3f" % (name, va, vb, vb - va, lo, hi))

    L.append("")
    L.append("== the candidate's marker: the opponent holds four mines or more before turn 120 (booming), and the other games")
    for name, gs in both:
        L.append(cls_line(name + ", booming opponent", [g for g in gs if g["boom"]]))
        L.append(cls_line(name + ", the other games", [g for g in gs if not g["boom"]]))
    for name, gs in both:
        d = [g for g in gs if g["death"]]
        L.append("  %s: %d of its %d deaths are in the booming games; %d of its %d lost races" % (
            name, sum(g["boom"] for g in d), len(d), sum(g["boom"] for g in gs if g["race_lost"]), sum(g["race_lost"] for g in gs)))
    for label, sel in (("booming", lambda g: g["boom"]), ("the other games", lambda g: not g["boom"])):
        a, b = [g for g in v19 if sel(g)], [g for g in v20 if sel(g)]
        for mname, f in (("our queen's deaths, share", lambda g: g["death"]), ("won, share", lambda g: g["won"]), ("own towers at turn 100", lambda g: g["T100"]),
                         ("own towers at turn 150", lambda g: g["T150"]), ("HP to knights from turn 100 on", lambda g: g["kd100_250"]),
                         ("towers built, a game", lambda g: g["tb"]), ("the opponent's rating", lambda g: g["rating"])):
            s = stat(f)
            lo, hi = boot_diff(a, b, s)
            L.append("  %-18s %-34s v19 %7.3f, v20 %7.3f, %+7.3f (%+.3f..%+.3f)" % (label, mname, s(a), s(b), s(b) - s(a), lo, hi))

    L.append("")
    L.append("== the result by the own towers standing at turn 100 (games that reach it)")
    for name, gs in both:
        reach = [g for g in gs if g["T100"] is not None]
        L.append(cls_line(name + ", three towers or fewer", [g for g in reach if g["T100"] <= 3]))
        L.append(cls_line(name + ", four or more", [g for g in reach if g["T100"] >= 4]))
        early = [g for g in gs if g["T100"] is None]
        L.append("  %-52s %3d games (%d kills, %d deaths, %d others)" % (name + ", over before turn 100", len(early), sum(g["kill"] for g in early),
                                                                    sum(g["death"] for g in early), sum(1 for g in early if not g["kill"] and not g["death"])))
        c = Counter(min(6, int(g["T100"])) for g in reach)
        L.append("  %-52s %s" % (name + ", games by the towers at turn 100", ", ".join("%d: %d" % (k, c[k]) for k in sorted(c))))

    L.append("")
    L.append("== the turns with the gate open (from turn 30, the opponent at four mines or more, fewer than six own towers)")
    for name, gs in both:
        op = [g for g in gs if g["gate_open"]]
        tot = Counter()
        for g in op:
            tot.update(g["gate"])
        n = float(len(op))
        L.append("  %s: in %d games (%.0f %%), %.1f turns a game there: threat %.1f, hold %.1f, clear %.1f; with a covered free site within 220: hold %.1f "
                 "(BUILD TOWER at a free site on %.2f of them a game, a top-up on %.2f), clear %.1f (a free site %.2f, a top-up %.2f)" % (
                     name, len(op), 100.0 * len(op) / len(gs), sum(tot[k] for k in ("threat", "hold", "clear")) / n, tot["threat"] / n, tot["hold"] / n, tot["clear"] / n,
                     tot["hold_site"] / n, tot["hold_site_tower"] / n, tot["hold_site_topup"] / n, tot["clear_site"] / n, tot["clear_site_tower"] / n,
                     tot["clear_site_topup"] / n))
        L.append("     towers built with the gate open in those games: %.2f a game (hold %.2f, of them on a covered site %.2f; threat %.2f; clear %.2f)" % (
            mean([g["tbg"] for g in op]), mean([g["tbg_hold"] for g in op]), mean([g["tbg_hold_cov"] for g in op]), mean([g["tbg_threat"] for g in op]),
            mean([g["tbg_clear"] for g in op])))

    for name, gs in both:
        L.append("")
        L.append("== %s by the opponent's rating" % name)
        for lo, hi in BANDS:
            sub = [g for g in gs if g["rating"] is not None and lo <= g["rating"] < hi]
            if sub:
                L.append("  %-9s %3d games, won %5.1f %% (%d), kills %2d, deaths %2d, lost races %2d; dealt %.1f, taken %.1f (from turn 100 %.1f); towers at turn 100 %.2f" % (
                    "below %d:" % hi if lo < 0 else "%d and up:" % lo if hi > 90 else "%d-%d:" % (lo, hi), len(sub), 100.0 * mean([g["won"] for g in sub]), sum(g["won"] for g in sub), sum(g["kill"] for g in sub), sum(g["death"] for g in sub),
                    sum(g["race_lost"] for g in sub), mean([g["okd0_250"] for g in sub]), mean([g["kd0_250"] for g in sub]), mean([g["kd100_250"] for g in sub]),
                    mean([g["T100"] for g in sub])))
        for lo in (22, 24):
            sub = [g for g in gs if g["rating"] is not None and g["rating"] >= lo]
            L.append("  rated %d or more: %d games (%.0f %%), %d won" % (lo, len(sub), 100.0 * len(sub) / len(gs), sum(g["won"] for g in sub)))

    L.append("")
    L.append("== expected wins by the opponents' ratings (Gold's scale %.2f)" % SCALE)
    for name, gs in both:
        rated = [g for g in gs if g["rating"] is not None]
        L.append("  %s: %d games, %d won; at v19's performance %.2f expected %.1f, at v20's %.2f expected %.1f" % (
            name, len(rated), sum(g["won"] for g in rated), PERF["v19"], sum(1 / (1 + math.exp(-(PERF["v19"] - g["rating"]) / SCALE)) for g in rated),
            PERF["v20"], sum(1 / (1 + math.exp(-(PERF["v20"] - g["rating"]) / SCALE)) for g in rated)))

    L.append("")
    L.append("== per upload: games; won, kills, deaths, lost races (shares); at turn 250; lost races within 10 HP; HP to knights; towers at 100; the opponent's rating (mean, median, players)")
    for name, gs in both:
        per = defaultdict(list)
        for g in gs:
            per[g["upload"]].append(g)
        for u, x in sorted(per.items()):
            rs = sorted(g["rating"] for g in x if g["rating"] is not None)
            lost = [g for g in x if g["race_lost"]]
            L.append("  %s upload %d: %3d games; %5.1f %%, %4.1f %%, %4.1f %%, %4.1f %%; %d at turn 250, %d before it; %d of %d lost races within 10 HP; %5.2f; %.2f; %.2f, %.2f, %d" % (
                name, u, len(x), 100.0 * mean([g["won"] for g in x]), 100.0 * mean([g["kill"] for g in x]), 100.0 * mean([g["death"] for g in x]),
                100.0 * mean([g["race_lost"] for g in x]), sum(1 for g in x if g["turns"] >= 250), sum(1 for g in x if g["turns"] < 250),
                sum(1 for g in lost if -g["margin"] <= 10), len(lost), mean([g["kd0_250"] for g in x]), mean([g["T100"] for g in x]),
                mean(rs), rs[len(rs) // 2] if len(rs) % 2 else (rs[len(rs) // 2 - 1] + rs[len(rs) // 2]) / 2.0, len(set(g["opp"] for g in x))))
            L.append("     seat 0: %d of %d, seat 1: %d of %d; rated 22 or more: %d games (%d won), 24 or more: %d (%d), below 20: %d (%d)" % (
                sum(g["won"] for g in x if g["seat"] == 0), sum(1 for g in x if g["seat"] == 0), sum(g["won"] for g in x if g["seat"] == 1),
                sum(1 for g in x if g["seat"] == 1), sum(1 for g in x if g["rating"] >= 22), sum(g["won"] for g in x if g["rating"] >= 22),
                sum(1 for g in x if g["rating"] >= 24), sum(g["won"] for g in x if g["rating"] >= 24), sum(1 for g in x if g["rating"] < 20),
                sum(g["won"] for g in x if g["rating"] < 20)))

    for name, gs in both:
        L.append("")
        L.append("== %s: races, the margin (our final HP less theirs)" % name)
        wonr = [g for g in gs if g["race_won"]]
        lost = [g for g in gs if g["race_lost"]]
        L.append("  won races %d: margin mean %.1f, within 3 HP %d, within 5 %d; lost races %d: margin mean %.1f, within 3 HP %d, within 5 %d, within 10 %d" % (
            len(wonr), mean([g["margin"] for g in wonr]), sum(1 for g in wonr if g["margin"] <= 3), sum(1 for g in wonr if g["margin"] <= 5),
            len(lost), mean([-g["margin"] for g in lost]), sum(1 for g in lost if -g["margin"] <= 3), sum(1 for g in lost if -g["margin"] <= 5),
            sum(1 for g in lost if -g["margin"] <= 10)))

    for name, gs in both:
        L.append("")
        L.append("== %s: opponents met 6 times or more, and the Gold boss (no pseudo)" % name)
        per = defaultdict(list)
        for g in gs:
            per[g["opp"] or "(boss)"].append(g)
        for opp, sub in sorted(per.items(), key=lambda kv: -len(kv[1])):
            if len(sub) >= 6 or opp == "(boss)":
                L.append("  %-18s %2d games, won %2d, lost races %2d, deaths %2d, rating %.2f; dealt %.1f, taken %.1f; booming in %d; towers at 100 %.2f" % (
                    opp, len(sub), sum(g["won"] for g in sub), sum(g["race_lost"] for g in sub), sum(g["death"] for g in sub),
                    mean([g["rating"] for g in sub]), mean([g["okd0_250"] for g in sub]), mean([g["kd0_250"] for g in sub]), sum(g["boom"] for g in sub),
                    mean([g["T100"] for g in sub])))
        for g in gs:
            if g["opp"] is None:
                L.append("    boss game %d upload %d seat %d: scores %s, %s, %d turns, rating %.2f" % (
                    g["gid"], g["upload"], g["seat"], g["scores"], "won" if g["won"] else "lost", g["turns"], g["rating"]))

    L.append("")
    L.append("== games with equal scores (CG's ranks; docs/rules/inferred.md) and with a removed player: v20's, and v19's upload 3 after its placement")
    for name, gs in both:
        for g in gs:
            if (g["tie"] or g["removed"]) and (name == "v20" or g["gid"] > 922740000):
                L.append("  %s %d upload %d seat %d vs %s: scores %s, ranks %s, %s, %d turns" % (
                    name, g["gid"], g["upload"], g["seat"], g["opp"], g["scores"], g["ranks"], "won" if g["won"] else "lost", g["turns"]))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
