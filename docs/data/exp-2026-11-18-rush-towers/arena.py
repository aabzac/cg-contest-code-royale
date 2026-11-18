"""What v21's rule did on the arena: v21's Gold games beside v20's, from the study probe's files, the games manifests,
v20's answers on v21's positions and the proxy's rows of the screen.

Usage (from the repository root of the worktree, after arena.sh):
  python -B -I docs/data/exp-2026-11-18-rush-towers/arena.py OUT.txt

Games: v21's five Gold uploads (agents 6895675, 6895677, 6900444, 6903075, 6903833; the first was cut short by the
second paste after 82 s and has 11 games, the other four are whole placements of 90) and v20's three (6891034, 6891820,
6894506; 295 games, the probe of 2026-11-17). The loader and the definitions are the press-towers experiment's arena.py
(won, death, lost race, kill, HP to knights, T, releases, the second barracks, a booming opponent) and the study's
losses.py (a race, the opponent's opening, the first contact). And here:
- the opponent's first knight barracks: the turn of its BUILD (the probe's "built" event), in the study's classes 0-1,
  2-5, 6-11, 12-24 and later; early: on turns 0-5.
- the rule's games of v21: the games where v20 would print another line on some turn (cgAttribute -Pbot=v20 says DIFF).
  v21 is v20 with the rule, so every difference starts where the rule acted.
- the games the rule would have changed for v20: v20's own scripts where the proxy's row of the screened arm differs
  from v20's (replays/bench/exp-2026-11-18-rush-towers/screen-14/proxy-v20.csv, the 29 scripts of G6's detail).
- the second mine: our second "built MINE" event; the first release: our first knight wave row.
- ratings: tools/arena_compare.py's logistic model with Gold's fitted scale; "placement games" are the four whole
  uploads' games (v21's manifests hold nothing played after a placement).
Differences are v21 less v20 between two sets of games (different opponents): a bootstrap over games within each version,
2000 resamples, random.Random(1), the 2.5 and 97.5 percentiles.
"""
import csv
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict

import importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
# The press-towers experiment's arena.py by its path: this file and tools/arena.py carry the same module name.
_spec = importlib.util.spec_from_file_location("press_towers_arena", os.path.join(HERE, "..", "exp-2026-11-17-press-towers", "arena.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import arena_compare as C  # noqa: E402

OUT = "replays/study/gold-v21-2026-11-18"
A.VERSIONS["v21"] = {"agents": [6895675, 6895677, 6900444, 6903075, 6903833], "date": "2026-11-18", "probe": OUT + "/probe-v21"}
SCREEN_PROXY = "replays/bench/exp-2026-11-18-rush-towers/screen-14/proxy-v20.csv"
PH = [(0, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 250)]
CLASSES = ((0, 2), (2, 6), (6, 12), (12, 25), (25, 999))
CMP = ["kd0", "kd25", "kd50", "kd75", "kd100", "kd150", "kd200", "td0", "td25", "td50", "td75", "td100", "td150", "td200", "dealt0", "dealt25", "dealt50",
       "dealt75", "dealt100", "dealt150", "dealt200", "hp25", "hp50", "hp75", "hp100", "hp150", "hp200", "hpEnd", "oppHpEnd", "firstContact",
       "towersAtContact", "firstRelease", "turns"]


def m(xs):
    return A.mean(list(xs))


def load(name):
    gs = A.load(name)
    built = defaultdict(list)
    with open(A.VERSIONS[name]["probe"] + "/events.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["event"] == "built":
                built[(r["gid"], r["us"])].append(r)
    for g in gs:
        theirs = sorted(built[(str(g["gid"]), "0")], key=lambda e: int(e["t"]))
        ours = sorted(built[(str(g["gid"]), "1")], key=lambda e: int(e["t"]))
        kb = [int(e["t"]) for e in theirs if e["kind"] == "BARRACKS-K"]
        g["obar"] = kb[0] if kb else None
        g["early"] = 1.0 if kb and kb[0] < 6 else 0.0
        g["oopen"] = "/".join("K" if e["kind"] == "BARRACKS-K" else e["kind"][0] for e in theirs[:3])
        g["open"] = "".join("K" if e["kind"] == "BARRACKS-K" else e["kind"][0] for e in ours[:5])
        mines = [int(e["t"]) for e in ours if e["kind"] == "MINE"]
        g["mine2"] = float(mines[1]) if len(mines) > 1 else None
        fc = next((r for r in g["ts"] if A.fnum(r["k250"]) > 0), None)
        g["fc"] = float(fc["t"]) if fc else None
        g["fcT"] = int(A.fnum(fc["T"])) if fc else None
        g["kdp"] = [sum(A.fnum(r["kd"]) for r in g["ts"][a:b]) for a, b in PH]
        g["okdp"] = [sum(A.fnum(r["kd"]) for r in g["op"][a:b]) for a, b in PH]
        g["td"] = sum(A.fnum(r["td"]) for r in g["ts"])
        g["otd"] = sum(A.fnum(r["td"]) for r in g["op"])
        g["t1"] = next((float(r["t"]) for r in g["ts"] if A.fnum(r["T"]) >= 1), None)
        g["t2"] = next((float(r["t"]) for r in g["ts"] if A.fnum(r["T"]) >= 2), None)
        rel = [int(w["t"]) for w in g["wv"] if w["type"] == "K"]
        g["rel1"] = float(rel[0]) if rel else None
        g["gold50"] = sum(A.fnum(r["income"]) for r in g["ts"][:50])
        g["gold100"] = sum(A.fnum(r["income"]) for r in g["ts"][:100])
        g["race"] = g["turns"] >= 250
    return gs


def cls(g):
    return next(((lo, hi) for lo, hi in CLASSES if g["obar"] is not None and lo <= g["obar"] < hi), None)


def answers():
    """gid -> (number of differing turns, the first one's turn, its kind) from cgAttribute -Pbot=v20; and the counts."""
    out, same, other = {}, 0, 0
    for u in (1, 2, 3, 4, 5):
        for line in open("%s/as-v20-upload-0%d.txt" % (OUT, u), encoding="utf-8", errors="replace"):
            if line.startswith("SAME "):
                same += 1
            elif line.startswith("DIFF "):
                k = re.search(r"^DIFF (\d+) .*diffs (\d+), first at turn (\d+): recorded \[(.*?) \| (.*?)\] bot \[(.*?) \| (.*?)\]", line)
                rq, bq = k.group(4), k.group(6)
                if rq == bq:
                    kind = "the TRAIN line alone"
                elif rq.startswith("BUILD") and bq.startswith("BUILD"):
                    kind = "a BUILD of another site" if rq.split()[1] != bq.split()[1] else "another building on the site"
                elif rq.startswith("BUILD") or bq.startswith("BUILD"):
                    kind = "a BUILD against a MOVE"
                else:
                    kind = "another MOVE"
                out[int(k.group(1))] = (int(k.group(2)), int(k.group(3)), kind, rq, bq)
            elif line.startswith(("PARTIAL ", "ERROR ")):
                other += 1
    return out, same, other


def changed_for_v20():
    """The gids of v20's own scripts the screened arm changes on the proxy."""
    rows = defaultdict(dict)
    with open(SCREEN_PROXY, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[r["gid"]][r["bot"]] = r
    out = set()
    for gid, d in rows.items():
        a, b = d.get("v20"), d.get("current?RUSH_TOWERS=2")
        if a and b and any(a[k] != b[k] for k in CMP):
            out.add(int(gid))
    return out, len(rows)


def line(name, gs):
    if not gs:
        return "  %-46s no games" % name
    fcs = [g for g in gs if g["fcT"] is not None]
    return ("  %-46s %3d games, won %3d (%5.1f %%), kills %2d, deaths %2d, lost races %2d (within 5 HP %2d); rating %.2f; our HP to knights on turns "
            "0-24 %.2f, 25-49 %.2f, the game %.2f; dealt on turns 0-49 %.2f; first contact at turn %.1f with %.2f own towers (one or none in %d of %d); "
            "towers at turns %.1f and %.1f; the second mine at %.1f; the first release at %.1f; gold by turn 100 %.0f" % (
                name, len(gs), sum(g["won"] for g in gs), 100 * m(g["won"] for g in gs), sum(g["kill"] for g in gs), sum(g["death"] for g in gs),
                sum(g["race_lost"] for g in gs), sum(1 for g in gs if g["race_lost"] and -g["margin"] <= 5), m(g["rating"] for g in gs),
                m(g["kdp"][0] for g in gs), m(g["kdp"][1] for g in gs), m(g["kd0_250"] for g in gs), m(g["okd0_50"] for g in gs),
                m(g["fc"] for g in gs), m(g["fcT"] for g in fcs), sum(1 for g in fcs if g["fcT"] <= 1), len(fcs),
                m(g["t1"] for g in gs), m(g["t2"] for g in gs), m(g["mine2"] for g in gs), m(g["rel1"] for g in gs), m(g["gold100"] for g in gs)))


MEASURES = [
    ("won, share of games", lambda g: g["won"]),
    ("kills of the enemy queen, share", lambda g: g["kill"]),
    ("won races, share", lambda g: g["race_won"]),
    ("lost races, share", lambda g: g["race_lost"]),
    ("our queen's deaths, share", lambda g: g["death"]),
    ("game length, turns", lambda g: g["turns"]),
    ("opponent's rating", lambda g: g["rating"]),
    ("the opponent's first knight barracks on turns 0-5, share", lambda g: g["early"]),
    ("enemy giants in the game, share", lambda g: g["giants"]),
    ("a booming opponent (four mines before turn 120), share", lambda g: g["boom"]),
    ("first contact with one own tower or none, share", lambda g: g["fc1"]),
    ("the first contact's turn", lambda g: g["fc"]),
    ("our first tower's turn", lambda g: g["t1"]),
    ("our second tower's turn", lambda g: g["t2"]),
    ("our second mine's turn", lambda g: g["mine2"]),
    ("our first release's turn", lambda g: g["rel1"]),
    ("HP to knights, turns 0-24", lambda g: g["kdp"][0]),
    ("HP to knights, turns 25-49", lambda g: g["kdp"][1]),
    ("HP to knights, turns 50-99", lambda g: g["kdp"][2]),
    ("HP to knights, turns 100-149", lambda g: g["kdp"][3]),
    ("HP to knights, turns 150-199", lambda g: g["kdp"][4]),
    ("HP to knights, turns 200-249", lambda g: g["kdp"][5]),
    ("HP to knights, the game", lambda g: g["kd0_250"]),
    ("HP to enemy towers, the game", lambda g: g["td"]),
    ("the enemy queen's HP to our knights, turns 0-49", lambda g: g["okd0_50"]),
    ("the same, turns 50-99", lambda g: g["okd50_100"]),
    ("the same, turns 100-249", lambda g: g["okd100_250"]),
    ("the same, the game", lambda g: g["okd0_250"]),
    ("the final margin, our HP less theirs", lambda g: g["margin"]),
    ("our knight releases, turns 0-49", lambda g: g["rel0_50"]),
    ("our knight releases, turns 50-99", lambda g: g["rel50_100"]),
    ("our knight releases, turns 100-249", lambda g: g["rel100_250"]),
    ("their knight releases, turns 0-99", lambda g: g["orel0_50"] + g["orel50_100"]),
    ("their knight releases, turns 100-249", lambda g: g["orel100_250"]),
    ("gold mined by turn 50, ours", lambda g: g["gold50"]),
    ("gold mined by turn 100, ours", lambda g: g["gold100"]),
    ("gold mined in the game, ours", lambda g: g["gold"]),
    ("gold mined in the game, theirs", lambda g: g["ogold"]),
    ("own towers at turn 50", lambda g: g["T50"]),
    ("own towers at turn 100", lambda g: g["T100"]),
    ("own towers at turn 150", lambda g: g["T150"]),
    ("the second barracks built, share", lambda g: g["b2"]),
    ("its turn (games that built it)", lambda g: g["b2turn"]),
]


def table(L, a, b, an, bn, measures, n=2000):
    """The measures of two sets of games with a bootstrap interval of b less a; the resamples are shared by the measures."""
    rnd = random.Random(1)
    ia = [[rnd.randrange(len(a)) for _ in a] for _ in range(n)]
    ib = [[rnd.randrange(len(b)) for _ in b] for _ in range(n)]
    L.append("%-58s %10s %10s %10s   %s" % ("measure", an, bn, bn + "-" + an, "95 % (bootstrap)"))
    for name, f in measures:
        va, vb = [f(g) for g in a], [f(g) for g in b]

        def mu(vals, idx):
            xs = [vals[i] for i in idx if vals[i] is not None]
            return sum(xs) / len(xs) if xs else float("nan")
        d = sorted(mu(vb, ib[k]) - mu(va, ia[k]) for k in range(n))
        d = [x for x in d if x == x]
        L.append("%-58s %10.3f %10.3f %+10.3f   %+.3f..%+.3f" % (name, m(va), m(vb), m(vb) - m(va), d[int(0.025 * len(d))], d[int(0.975 * len(d)) - 1]))


def main():
    out = sys.argv[1]
    v20, v21 = load("v20"), load("v21")
    whole = [g for g in v21 if g["upload"] > 1]
    both = (("v20", v20), ("v21", v21))
    report = C.compare(C.load("docs/data/arena-uploads.json"), "v21", "v20")["leagues"]["gold"]
    scale = report["scale"]
    L = ["v21's Gold games beside v20's (docs/data/exp-2026-11-18-rush-towers/arena.py)."]
    for name, gs in both:
        per = defaultdict(list)
        for g in gs:
            per[g["upload"]].append(g)
        L.append("%s: %d games; by upload: %s; removed players %d, equal scores %d" % (
            name, len(gs), ", ".join("%d: %d games, %d won, %d kills, %d deaths, %d lost races" % (
                u, len(x), sum(g["won"] for g in x), sum(g["kill"] for g in x), sum(g["death"] for g in x), sum(g["race_lost"] for g in x))
                for u, x in sorted(per.items())), sum(g["removed"] for g in gs), sum(g["tie"] for g in gs)))
    L.append("v21's upload 1 was cut short by the second paste (11 games, all won, the placement's first opponents); the tables below take "
             "v21's four whole placements (%d games) unless they say otherwise." % len(whole))

    L += ["", "== 1. the ratings (tools/arena_compare.py's model, Gold's scale %.3f)" % scale]
    lab = report["labels"]
    for name in ("v19", "v20", "v21"):
        L.append("  %s: placements %s, mean %.3f, SD %.2f; performance %.2f +- %.2f on %d games" % (
            name, " ".join("%.2f" % x for x in lab[name]["placementScores"]), lab[name]["mean"], lab[name]["sd"], lab[name]["performance"],
            lab[name]["performanceSe"], lab[name]["games"]))
    man = {u["upload"]: C.load(u["games"]) for u in C.load("docs/data/arena-uploads.json")["uploads"] if u["label"] == "v21"}
    r4, se4, _ = C.fit_rating([x for u in (2, 3, 4, 5) for x in C.results(man[u])], scale)
    L.append("  v21 on the four whole placements alone (360 games): %.2f +- %.2f; with the 11 games of the upload cut short: %.2f +- %.2f" % (
        r4, se4, lab["v21"]["performance"], lab["v21"]["performanceSe"]))
    v = report["verdict"]
    L.append("  P1: %s (%s); the difference of the performances %.2f +- %.2f; on the whole placements alone %.2f +- %.2f" % (
        v["decision"], v["why"], v["perfDiff"], v["perfDiffSe"], r4 - lab["v20"]["performance"], math.sqrt(se4 ** 2 + lab["v20"]["performanceSe"] ** 2)))
    n = report["noise"]
    L.append("  Gold's own noise: pooled SD %.3f on %d df, M %.2f; the verdicts use M %.2f" % (n["pooledSd"], n["df"], n["M"], n["usedM"]))
    L.append("  the early rollback line for the next candidate (v21's mean less 2 M): %.2f" % (lab["v21"]["mean"] - 2 * n["usedM"]))

    L += ["", "== 2. all games: v20 %d games, v21 %d games (the four whole placements)" % (len(v20), len(whole))]
    table(L, v20, whole, "v20", "v21", MEASURES)

    L += ["", "== 3. the opponent's first knight barracks (the turn of its BUILD) and the result"]
    for name, gs in (("v20", v20), ("v21", whole)):
        for lo, hi in CLASSES:
            sub = [g for g in gs if cls(g) == (lo, hi)]
            L.append(line("%s, turns %d-%s" % (name, lo, "on" if hi > 100 else str(hi - 1)), sub))
            if sub and hi <= 6:
                per = defaultdict(list)
                for g in sub:
                    per[g["opp"] or "(boss)"].append(g)
                L.append("       our first five buildings: %s; the opponents (won/games): %s" % (
                    ", ".join("%s %d" % kv for kv in Counter(g["open"] for g in sub).most_common(4)),
                    ", ".join("%s %d/%d" % (o, sum(g["won"] for g in x), len(x)) for o, x in sorted(per.items(), key=lambda kv: -len(kv[1]))[:12])))
        L.append(line("%s, no knight barracks" % name, [g for g in gs if g["obar"] is None]))
    L.append("  the early ones (turns 0-5) together, and the others:")
    for name, gs in (("v20", v20), ("v21", whole)):
        L.append(line("%s, an early knight barracks" % name, [g for g in gs if g["early"]]))
        L.append(line("%s, the other games" % name, [g for g in gs if not g["early"]]))
    a, b = [g for g in v20 if g["early"]], [g for g in whole if g["early"]]
    L.append("  the early ones, v21 less v20:")
    table(L, a, b, "v20", "v21", [x for x in MEASURES if x[0] in (
        "won, share of games", "lost races, share", "our queen's deaths, share", "opponent's rating", "first contact with one own tower or none, share",
        "our second tower's turn", "our second mine's turn", "our first release's turn", "HP to knights, turns 0-24", "HP to knights, turns 25-49",
        "HP to knights, the game", "the enemy queen's HP to our knights, turns 0-49", "the same, the game", "the final margin, our HP less theirs",
        "gold mined by turn 50, ours", "gold mined by turn 100, ours", "our knight releases, turns 0-49")])
    a, b = [g for g in v20 if not g["early"]], [g for g in whole if not g["early"]]
    L.append("  the other games, v21 less v20:")
    table(L, a, b, "v20", "v21", [x for x in MEASURES if x[0] in (
        "won, share of games", "lost races, share", "our queen's deaths, share", "opponent's rating", "HP to knights, turns 0-24", "HP to knights, the game",
        "the final margin, our HP less theirs")])

    L += ["", "== 4. the rule's games"]
    ans, same, other = answers()
    L.append("  v20's answers on v21's recorded positions (all five uploads): %d games the same, %d differ, %d not compared" % (same, len(ans), other))
    firsts = sorted(x[1] for x in ans.values())
    L.append("  the first difference's turn: median %d, quartiles %d / %d, from %d to %d; its kind: %s" % (
        firsts[len(firsts) // 2], firsts[len(firsts) // 4], firsts[3 * len(firsts) // 4], firsts[0], firsts[-1],
        ", ".join("%s %d" % kv for kv in Counter(x[2] for x in ans.values()).most_common())))
    L.append("  the first differing commands (v21's | v20's): %s" % ", ".join("%s %d" % kv for kv in Counter(
        "%s | %s" % (re.sub(r"\d+", "N", x[3]), re.sub(r"\d+", "N", x[4])) for x in ans.values()).most_common(6)))
    acted = [g for g in v21 if g["gid"] in ans]
    L.append(line("v21, the rule acted (all five uploads)", acted))
    acted4 = [g for g in whole if g["gid"] in ans]
    L.append(line("v21, the rule acted (the whole placements)", acted4))
    L.append(line("v21, the rule did not act", [g for g in whole if g["gid"] not in ans]))
    ch, scripts = changed_for_v20()
    would = [g for g in v20 if g["gid"] in ch]
    L.append(line("v20, the %d scripts of %d the rule changes" % (len(ch), scripts), would))
    L.append(line("v20, its other games", [g for g in v20 if g["gid"] not in ch]))
    L.append("  by the opponent's first knight barracks: v21's rule games %s; v20's games the rule would change %s" % (
        ", ".join("%s %d" % kv for kv in sorted(Counter("none" if g["obar"] is None else "%d-%s" % (cls(g)[0], "on" if cls(g)[1] > 100 else cls(g)[1] - 1) for g in acted4).items())),
        ", ".join("%s %d" % kv for kv in sorted(Counter("none" if g["obar"] is None else "%d-%s" % (cls(g)[0], "on" if cls(g)[1] > 100 else cls(g)[1] - 1) for g in would).items()))))
    L.append("  our first five buildings in v21's rule games: %s" % ", ".join("%s %d" % kv for kv in Counter(g["open"] for g in acted4).most_common(6)))
    L.append("  the rule's games, v21 (the whole placements) less v20 (the scripts the rule changes):")
    table(L, would, acted4, "v20", "v21", [x for x in MEASURES if x[0] in (
        "won, share of games", "lost races, share", "our queen's deaths, share", "kills of the enemy queen, share", "opponent's rating",
        "first contact with one own tower or none, share", "the first contact's turn", "our second tower's turn", "our second mine's turn",
        "our first release's turn", "HP to knights, turns 0-24", "HP to knights, turns 25-49", "HP to knights, turns 50-99", "HP to knights, the game",
        "the enemy queen's HP to our knights, turns 0-49", "the same, the game", "the final margin, our HP less theirs", "gold mined by turn 50, ours",
        "gold mined by turn 100, ours", "gold mined in the game, ours", "our knight releases, turns 0-49", "own towers at turn 100")])
    for name, gs in (("v20, the rule would change", would), ("v21, the rule acted", acted4)):
        per = defaultdict(list)
        for g in gs:
            per[g["opp"] or "(boss)"].append(g)
        L.append("  %s, by opponent (won/games): %s" % (name, ", ".join("%s %d/%d" % (o, sum(g["won"] for g in x), len(x)) for o, x in sorted(per.items(), key=lambda kv: -len(kv[1])))))
    for name, gs in (("v20, the rule would change", would), ("v21, the rule acted", acted4)):
        races = [g for g in gs if g["race"]]
        L.append("  %s: %d races, %d won; lost by 1-2 HP %d, 3-5 %d, 6-10 %d, more %d; equal scores %d (as player 1 %d); deaths %d, kills %d" % (
            name, len(races), sum(g["won"] for g in races), sum(1 for g in races if not g["won"] and 0 < -g["margin"] <= 2),
            sum(1 for g in races if not g["won"] and 2 < -g["margin"] <= 5), sum(1 for g in races if not g["won"] and 5 < -g["margin"] <= 10),
            sum(1 for g in races if not g["won"] and -g["margin"] > 10), sum(g["tie"] for g in races), sum(g["tie"] for g in races if g["seat"] == 1),
            sum(g["death"] for g in gs), sum(g["kill"] for g in gs)))

    L += ["", "== 5. the own towers standing at the first contact"]
    for name, gs in (("v20", v20), ("v21", whole)):
        for T in (0, 1, 2, 3):
            sub = [g for g in gs if g["fcT"] is not None and min(3, g["fcT"]) == T]
            if sub:
                L.append("  %s %d tower(s)%s: %3d games, the contact at turn %.1f, HP to knights on turns 0-49 %.2f, won %.1f %%" % (
                    name, T, " or more" if T == 3 else "", len(sub), m(g["fc"] for g in sub), m(g["kd0_50"] for g in sub), 100 * m(g["won"] for g in sub)))

    for name, gs in (("v20", v20), ("v21", whole)):
        L += ["", "== 6. %s by the opponent's rating" % name]
        for lo, hi in A.BANDS:
            sub = [g for g in gs if g["rating"] is not None and lo <= g["rating"] < hi]
            if sub:
                L.append("  %-9s %3d games, won %5.1f %% (%d), kills %2d, deaths %2d, lost races %2d; dealt %.1f, taken %.1f; an early barracks in %d (won %d)" % (
                    "below %d:" % hi if lo < 0 else "%d and up:" % lo if hi > 90 else "%d-%d:" % (lo, hi), len(sub), 100.0 * m(g["won"] for g in sub),
                    sum(g["won"] for g in sub), sum(g["kill"] for g in sub), sum(g["death"] for g in sub), sum(g["race_lost"] for g in sub),
                    m(g["okd0_250"] for g in sub), m(g["kd0_250"] for g in sub), sum(g["early"] for g in sub), sum(g["won"] for g in sub if g["early"])))

    L += ["", "== 7. expected wins by the opponents' ratings (Gold's scale %.3f)" % scale]
    perf = {k: lab[k]["performance"] for k in ("v19", "v20", "v21")}
    for name, gs in (("v20", v20), ("v21", whole), ("v21 with the upload cut short", v21)):
        rated = [g for g in gs if g["rating"] is not None]
        L.append("  %s: %d games, %d won; expected at v19's performance %.2f: %.1f, at v20's %.2f: %.1f, at v21's %.2f: %.1f" % (
            name, len(rated), sum(g["won"] for g in rated), perf["v19"], sum(1 / (1 + math.exp(-(perf["v19"] - g["rating"]) / scale)) for g in rated),
            perf["v20"], sum(1 / (1 + math.exp(-(perf["v20"] - g["rating"]) / scale)) for g in rated),
            perf["v21"], sum(1 / (1 + math.exp(-(perf["v21"] - g["rating"]) / scale)) for g in rated)))
    for name, gs in (("v20", v20), ("v21", whole)):
        e = [g for g in gs if g["early"] and g["rating"] is not None]
        o = [g for g in gs if not g["early"] and g["rating"] is not None]
        for label, sub in (("an early barracks", e), ("the other games", o)):
            L.append("  %s, %s: %d games, %d won; expected at v20's performance %.1f, at v21's %.1f" % (
                name, label, len(sub), sum(g["won"] for g in sub), sum(1 / (1 + math.exp(-(perf["v20"] - g["rating"]) / scale)) for g in sub),
                sum(1 / (1 + math.exp(-(perf["v21"] - g["rating"]) / scale)) for g in sub)))
    for label, sel in (("without the games against an early barracks", lambda g: not g["early"]), ("the games against an early barracks alone", lambda g: g["early"])):
        for name, gs in (("v20", v20), ("v21", whole)):
            r, se, _ = C.fit_rating([(g["won"] if g["ranks"][0] != g["ranks"][1] else 0.5, g["rating"]) for g in gs if sel(g) and g["rating"] is not None], scale)
            L.append("  the rating %s, %s: %.2f +- %.2f" % (label, name, r, se))

    L += ["", "== 8. per upload: games; won, kills, deaths, lost races (shares); at turn 250; lost races within 10 HP; HP to knights; an early barracks (won); the opponent's rating (mean, median, players)"]
    for name, gs in both:
        per = defaultdict(list)
        for g in gs:
            per[g["upload"]].append(g)
        for u, x in sorted(per.items()):
            rs = sorted(g["rating"] for g in x if g["rating"] is not None)
            lost = [g for g in x if g["race_lost"]]
            L.append("  %s upload %d: %3d games; %5.1f %%, %4.1f %%, %4.1f %%, %4.1f %%; %d at turn 250, %d before it; %d of %d lost races within 10 HP; %5.2f; %d (%d); %.2f, %.2f, %d" % (
                name, u, len(x), 100.0 * m(g["won"] for g in x), 100.0 * m(g["kill"] for g in x), 100.0 * m(g["death"] for g in x),
                100.0 * m(g["race_lost"] for g in x), sum(1 for g in x if g["turns"] >= 250), sum(1 for g in x if g["turns"] < 250),
                sum(1 for g in lost if -g["margin"] <= 10), len(lost), m(g["kd0_250"] for g in x), sum(g["early"] for g in x), sum(g["won"] for g in x if g["early"]),
                m(rs), rs[len(rs) // 2] if len(rs) % 2 else (rs[len(rs) // 2 - 1] + rs[len(rs) // 2]) / 2.0, len(set(g["opp"] for g in x))))
            L.append("     seat 0: %d of %d, seat 1: %d of %d; rated 22 or more: %d games (%d won), 24 or more: %d (%d), below 20: %d (%d)" % (
                sum(g["won"] for g in x if g["seat"] == 0), sum(1 for g in x if g["seat"] == 0), sum(g["won"] for g in x if g["seat"] == 1),
                sum(1 for g in x if g["seat"] == 1), sum(1 for g in x if g["rating"] >= 22), sum(g["won"] for g in x if g["rating"] >= 22),
                sum(1 for g in x if g["rating"] >= 24), sum(g["won"] for g in x if g["rating"] >= 24), sum(1 for g in x if g["rating"] < 20),
                sum(g["won"] for g in x if g["rating"] < 20)))

    L += ["", "== 9. the races (games that reach turn 250) and their margins"]
    for name, gs in (("v20", v20), ("v21", whole)):
        r = [g for g in gs if g["race"]]
        close = [g for g in r if abs(g["margin"]) <= 5]
        lost = [g for g in r if not g["won"]]
        L.append("  %s: %d races, %d won (%.1f %%); close (within 5 HP) %d: %d won, %d lost; lost within 2 HP %d; equal scores %d (as player 1 %d, all ranked losses; as player 0 %d); "
                 "HP lost to knights %.2f and to towers %.2f, theirs %.2f and %.2f" % (
                     name, len(r), sum(g["won"] for g in r), 100.0 * m(g["won"] for g in r), len(close), sum(g["won"] for g in close), sum(1 - g["won"] for g in close),
                     sum(1 for g in lost if -g["margin"] <= 2), sum(g["tie"] for g in r), sum(g["tie"] for g in r if g["seat"] == 1), sum(g["tie"] for g in r if g["seat"] == 0),
                     m(g["kd0_250"] for g in r), m(g["td"] for g in r), m(g["okd0_250"] for g in r), m(g["otd"] for g in r)))
        L.append("     the close races by seat: as player 0 %d won of %d, as player 1 %d won of %d" % (
            sum(g["won"] for g in close if g["seat"] == 0), sum(1 for g in close if g["seat"] == 0), sum(g["won"] for g in close if g["seat"] == 1),
            sum(1 for g in close if g["seat"] == 1)))
        tw = [g for g in gs if g["td"] > 0]
        L.append("     HP to enemy towers: %d games, %.0f HP in all; lost races among them %d, of them lost by less than the towers took %d" % (
            len(tw), sum(g["td"] for g in tw), sum(g["race_lost"] for g in tw), sum(1 for g in tw if g["race_lost"] and -g["margin"] < g["td"])))

    L += ["", "== 10. our queen's deaths"]
    for name, gs in (("v20", v20), ("v21", whole)):
        d = [g for g in gs if g["death"]]
        L.append("  %s: %d deaths of %d games (%.1f %%): with enemy giants %d (of %d such games), without %d (of %d); a booming opponent %d (of %d); an early barracks %d; "
                 "before turn 50 %d, on turns 50-99 %d, later %d; the opponent's rating %.2f" % (
                     name, len(d), len(gs), 100.0 * len(d) / len(gs), sum(1 for g in d if g["giants"]), sum(1 for g in gs if g["giants"]),
                     sum(1 for g in d if not g["giants"]), sum(1 for g in gs if not g["giants"]), sum(1 for g in d if g["boom"]), sum(1 for g in gs if g["boom"]),
                     sum(1 for g in d if g["early"]), sum(1 for g in d if g["turns"] < 50), sum(1 for g in d if 50 <= g["turns"] < 100),
                     sum(1 for g in d if g["turns"] >= 100), m(g["rating"] for g in d)))

    per = {nm: defaultdict(list) for nm in ("v20", "v21")}
    for name, gs in (("v20", v20), ("v21", whole)):
        for g in gs:
            per[name][g["opp"] or "(boss)"].append(g)
    L += ["", "== 11. opponents met 5 times or more by both versions: games, won, lost races, deaths, an early barracks; the opponent's rating (v20 | v21)"]
    keys = ("won", "race_lost", "death")
    tot = {"v20": [0, 0, 0, 0], "v21": [0, 0, 0, 0]}
    common = []
    for opp in sorted(set(per["v20"]) & set(per["v21"]), key=lambda o: -len(per["v21"][o])):
        a, b = per["v20"][opp], per["v21"][opp]
        if len(a) >= 5 and len(b) >= 5:
            common.append(opp)
            L.append("    %-18s %2d games, %2d won, %2d lost races, %2d deaths, early %2d, rated %.2f | %2d games, %2d won, %2d lost races, %2d deaths, early %2d, rated %.2f" % (
                opp, len(a), sum(g["won"] for g in a), sum(g["race_lost"] for g in a), sum(g["death"] for g in a), sum(g["early"] for g in a), m(g["rating"] for g in a),
                len(b), sum(g["won"] for g in b), sum(g["race_lost"] for g in b), sum(g["death"] for g in b), sum(g["early"] for g in b), m(g["rating"] for g in b)))
            for k, x in (("v20", a), ("v21", b)):
                tot[k][0] += len(x)
                for i, key in enumerate(keys):
                    tot[k][i + 1] += sum(g[key] for g in x)
    L.append("    together: v20 %d games, %.1f %% won, %.1f %% lost races, %.1f %% deaths | v21 %d games, %.1f %% won, %.1f %% lost races, %.1f %% deaths" % (
        tot["v20"][0], 100.0 * tot["v20"][1] / tot["v20"][0], 100.0 * tot["v20"][2] / tot["v20"][0], 100.0 * tot["v20"][3] / tot["v20"][0],
        tot["v21"][0], 100.0 * tot["v21"][1] / tot["v21"][0], 100.0 * tot["v21"][2] / tot["v21"][0], 100.0 * tot["v21"][3] / tot["v21"][0]))
    w = {k: 0.0 for k in keys}
    n21 = 0
    for opp in common:
        a, b = per["v20"][opp], per["v21"][opp]
        n21 += len(b)
        for k in keys:
            w[k] += len(b) * sum(g[k] for g in a) / float(len(a))
    L.append("    v20's rates against these opponents weighted by v21's games with each: %.1f %% won, %.1f %% lost races, %.1f %% deaths (v21's own above)" % (
        100.0 * w["won"] / n21, 100.0 * w["race_lost"] / n21, 100.0 * w["death"] / n21))
    for name, gs in (("v20", v20), ("v21", whole)):
        x = [g for g in gs if (g["opp"] or "(boss)") not in common]
        L.append("    the other opponents, %s: %d games against %d players, %.1f %% won (%d), %d lost races, %d deaths; rated %.2f" % (
            name, len(x), len(set(g["opp"] for g in x)), 100.0 * m(g["won"] for g in x), sum(g["won"] for g in x), sum(g["race_lost"] for g in x),
            sum(g["death"] for g in x), m(g["rating"] for g in x)))

    for name, gs in (("v20", v20), ("v21", whole)):
        L += ["", "== 12. %s: opponents met 6 times or more, and the Gold boss (no pseudo)" % name]
        for opp, sub in sorted(per[name].items(), key=lambda kv: -len(kv[1])):
            if len(sub) >= 6 or opp == "(boss)":
                L.append("  %-18s %2d games, won %2d, lost races %2d, deaths %2d, rating %.2f; dealt %.1f, taken %.1f; an early barracks in %d (won %d); its first knight barracks at turn %.1f" % (
                    opp, len(sub), sum(g["won"] for g in sub), sum(g["race_lost"] for g in sub), sum(g["death"] for g in sub), m(g["rating"] for g in sub),
                    m(g["okd0_250"] for g in sub), m(g["kd0_250"] for g in sub), sum(g["early"] for g in sub), sum(g["won"] for g in sub if g["early"]),
                    m(g["obar"] for g in sub)))
        b = per[name].get("(boss)", [])
        if b:
            L.append("  the boss: %d games, %d won (as player 0 %d of %d, as player 1 %d of %d); %d at turn 250; our HP lost to knights %.1f and to towers %.1f, its %.1f and %.1f; rated %.2f-%.2f" % (
                len(b), sum(g["won"] for g in b), sum(g["won"] for g in b if g["seat"] == 0), sum(1 for g in b if g["seat"] == 0),
                sum(g["won"] for g in b if g["seat"] == 1), sum(1 for g in b if g["seat"] == 1), sum(1 for g in b if g["turns"] >= 250),
                m(g["kd0_250"] for g in b), m(g["td"] for g in b), m(g["okd0_250"] for g in b), m(g["otd"] for g in b),
                min(g["rating"] for g in b), max(g["rating"] for g in b)))
            for g in b:
                L.append("    boss game %d upload %d seat %d: scores %s, %s, %d turns, rating %.2f" % (
                    g["gid"], g["upload"], g["seat"], g["scores"], "won" if g["won"] else "lost", g["turns"], g["rating"]))

    L += ["", "== 13. v21's games with equal scores (CG's ranks; docs/rules/inferred.md) and with a removed player, all five uploads"]
    for g in v21:
        if g["tie"] or g["removed"]:
            L.append("  v21 %d upload %d seat %d vs %s: scores %s, ranks %s, %s, %d turns" % (
                g["gid"], g["upload"], g["seat"], g["opp"], g["scores"], g["ranks"], "won" if g["won"] else "lost", g["turns"]))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
