"""What v18's rule did on the arena: v18's Gold games beside v17's, from the study probe's files and the games manifests.

Usage (from the repository root of the worktree):
  python -B -I docs/data/exp-2026-11-15-wave-lead/arena.py OUT.txt [--main <main checkout>]

Games: v18's three Gold uploads (agents 6885898, 6885932, 6886131; the probe of arena.sh, replays/study/gold-v18-2026-11-16/
probe-v18 here) and v17's three (6882833, 6882862, 6882887; the v17 study's probe, replays/study/gold-v17-2026-11-14/probe-v17
in the main checkout, its 270 placement games). v18's upload 2 stayed the arena entry for 52 minutes after its placement
and has 106 games; "all" takes every game P1 counted (286), "first 90" the first 90 of each upload by game id (270).

A game is one recorded game of ours (the probe's rows us=1; the opponent's are us=0). Definitions as mech.py's:
- first contact: the first turn with an enemy knight within 250 of our queen; its towers: own towers standing then;
- second tower: the turn of our second "built TOWER" event; its lead: the first contact's turn less that turn;
- top-ups of the first tower: our BUILD TOWER commands on the touched first tower before the second tower is built;
- third mine first: our third "built MINE" event comes before our first tower;
- HP to knights: kd summed over the phase; tower HP: thpSum on the turn (0 when the game is over);
- gold mined by turn N: the income summed over the turns below N; trainings: our knight releases (waves.csv) below N;
- won: CG's rank 0 for our seat; death: lost with our final HP 0 or less; lost race: lost otherwise; a removed player
  (a score of -1) counts as CG counts it.
Differences are v18 less v17 between two sets of games (different opponents): a bootstrap over games within each version,
2000 resamples, random.Random(1), the 2.5 and 97.5 percentiles.
"""
import csv
import json
import math
import os
import random
import sys
from collections import defaultdict

VERSIONS = {
    "v17": {"agents": [6882833, 6882862, 6882887], "date": "2026-11-14", "probe": "{main}/replays/study/gold-v17-2026-11-14/probe-v17"},
    "v18": {"agents": [6885898, 6885932, 6886131], "date": "2026-11-16", "probe": "replays/study/gold-v18-2026-11-16/probe-v18"},
}
PHASES = [(0, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 250)]


def fnum(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0.0


def load(ver, main):
    spec = VERSIONS[ver]
    man = {}
    for i, a in enumerate(spec["agents"]):
        m = json.load(open("docs/data/arena-%d-games-%s.json" % (a, spec["date"]), encoding="utf-8"))
        for g in m["games"]:
            g = dict(g)
            g["upload"] = i + 1
            man[str(g["gameId"])] = g
    probe = spec["probe"].format(main=main)
    turns, events, waves = defaultdict(list), defaultdict(list), defaultdict(list)
    for name, store in (("turns", turns), ("events", events), ("waves", waves)):
        with open(os.path.join(probe, name + ".csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                store[(r["gid"], r["us"])].append(r)
    games = []
    for gid, m in man.items():
        ts = sorted(turns.get((gid, "1"), []), key=lambda r: int(r["t"]))
        if not ts:
            continue
        opp = sorted(turns.get((gid, "0"), []), key=lambda r: int(r["t"]))
        ev = sorted(events.get((gid, "1"), []), key=lambda r: int(r["t"]))
        seat = m["seat"]
        won = m["ranks"][seat] == 0
        hp_end = fnum(ts[-1]["hpAfter"])
        g = {"gid": int(gid), "upload": m["upload"], "seat": seat, "rating": (m.get("opponent") or {}).get("ratingAtFetch") or 0.0,
             "opp": (m.get("opponent") or {}).get("pseudo"), "won": 1.0 if won else 0.0,
             "death": 1.0 if (not won and hp_end <= 0) else 0.0, "race_lost": 1.0 if (not won and hp_end > 0) else 0.0,
             "kill": 1.0 if (won and opp and fnum(opp[-1]["hpAfter"]) <= 0) else 0.0,
             "tie": 1.0 if m["scores"][0] == m["scores"][1] else 0.0, "scores": m["scores"], "ranks": m["ranks"],
             "removed": 1.0 if min(m["scores"]) < 0 else 0.0, "turns": float(int(ts[-1]["t"]) + 1)}
        fc = next((r for r in ts if fnum(r["k250"]) > 0), None)
        g["fc"] = int(fc["t"]) if fc else None
        g["fcT"] = fnum(fc["T"]) if fc else None
        built = [e for e in ev if e["event"] == "built" and e["kind"] == "TOWER"]
        mines = [e for e in ev if e["event"] == "built" and e["kind"] == "MINE"]
        g["t1"] = int(built[0]["t"]) if built else None
        g["t2"] = int(built[1]["t"]) if len(built) > 1 else None
        g["mine3_first"] = None if not built else (1.0 if len(mines) >= 3 and int(mines[2]["t"]) < int(built[0]["t"]) else 0.0)
        first = built[0]["site"] if built else None
        end2 = g["t2"] if g["t2"] is not None else 10 ** 9
        g["topups"] = float(sum(1 for r in ts if first is not None and int(r["t"]) < end2 and r["cmd"] == "B" and r["what"] == "TOWER"
                                and r["site"] == first and r["touch"] == first and r["touchKind"] == "T"))
        for a, b in PHASES + [(0, 50), (50, 250), (0, 250)]:
            g["kd%d_%d" % (a, b)] = sum(fnum(r["kd"]) for r in ts if a <= int(r["t"]) < b)
            g["okd%d_%d" % (a, b)] = sum(fnum(r["kd"]) for r in opp if a <= int(r["t"]) < b)
        g["td"] = sum(fnum(r["td"]) for r in ts)
        for t in (50, 100):
            row = next((r for r in ts if int(r["t"]) == t), None)
            g["thp%d" % t] = fnum(row["thpSum"]) if row else None
            g["T%d" % t] = fnum(row["T"]) if row else None
            g["inc%d" % t] = fnum(row["income"]) if row else None
            orow = next((r for r in opp if int(r["t"]) == t), None)
            g["oinc%d" % t] = fnum(orow["income"]) if orow else None
        g["lost1_100"] = 1.0 if first is not None and any(e["event"] == "lost" and e["kind"] == "TOWER" and e["site"] == first and int(e["t"]) < 100
                                                          for e in ev) else 0.0
        for n in (100, 150):
            g["gold%d" % n] = sum(fnum(r["income"]) for r in ts if int(r["t"]) < n)
            g["train%d" % n] = float(sum(1 for w in waves.get((gid, "1"), []) if w["type"] == "K" and int(w["t"]) < n))
        g["giants"] = 1.0 if any(fnum(r["eGiants"]) > 0 for r in ts) else 0.0
        games.append(g)
    games.sort(key=lambda x: x["gid"])
    return games


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def se(xs):
    n = len(xs)
    if n < 2:
        return float("nan")
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n)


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
    """A statistic over a list of games from a per-game value (None left out)."""
    def s(games):
        v = [f(g) for g in games]
        v = [x for x in v if x is not None]
        return mean(v)
    return s


MEASURES = [
    ("won, share of games", lambda g: g["won"]),
    ("our queen's deaths, share", lambda g: g["death"]),
    ("lost races, share", lambda g: g["race_lost"]),
    ("kills of the enemy queen, share", lambda g: g["kill"]),
    ("game length, turns", lambda g: g["turns"]),
    ("opponent's rating", lambda g: g["rating"]),
    ("enemy giants in the game, share", lambda g: g["giants"]),
    ("first contact with one own tower or none, share", lambda g: 1.0 if g["fc"] is not None and g["fcT"] <= 1 else 0.0),
    ("first contact, turn", lambda g: g["fc"]),
    ("towers at the first contact", lambda g: g["fcT"]),
    ("first tower, turn", lambda g: g["t1"]),
    ("second tower, turn", lambda g: g["t2"]),
    ("second tower's lead over the contact, turns", lambda g: None if g["fc"] is None or g["t2"] is None else g["fc"] - g["t2"]),
    ("second tower before the contact (lead >= 1), share", lambda g: None if g["fc"] is None or g["t2"] is None else float(g["fc"] - g["t2"] >= 1)),
    ("second tower 3+ turns late, share", lambda g: None if g["fc"] is None or g["t2"] is None else float(g["fc"] - g["t2"] <= -3)),
    ("top-ups of the first tower before the second", lambda g: g["topups"]),
    ("games with fewer than 6 such top-ups, share", lambda g: float(g["topups"] < 6)),
    ("third mine before the first tower, share", lambda g: g["mine3_first"]),
    ("HP to knights, turns 0-24", lambda g: g["kd0_25"]),
    ("HP to knights, turns 25-49", lambda g: g["kd25_50"]),
    ("HP to knights, turns 0-49", lambda g: g["kd0_50"]),
    ("HP to knights, turns 50-99", lambda g: g["kd50_100"]),
    ("HP to knights, turns 100-149", lambda g: g["kd100_150"]),
    ("HP to knights, turns 150-199", lambda g: g["kd150_200"]),
    ("HP to knights, turns 200-249", lambda g: g["kd200_250"]),
    ("HP to knights, turns 50-249", lambda g: g["kd50_250"]),
    ("HP to knights, the game", lambda g: g["kd0_250"]),
    ("HP to enemy towers, the game", lambda g: g["td"]),
    ("the enemy queen's HP to our knights, turns 0-49", lambda g: g["okd0_50"]),
    ("the enemy queen's HP to our knights, the game", lambda g: g["okd0_250"]),
    ("summed own tower HP at turn 50", lambda g: g["thp50"]),
    ("summed own tower HP at turn 100", lambda g: g["thp100"]),
    ("own towers at turn 50", lambda g: g["T50"]),
    ("own towers at turn 100", lambda g: g["T100"]),
    ("first tower lost before turn 100, share", lambda g: g["lost1_100"]),
    ("income at turn 50", lambda g: g["inc50"]),
    ("income at turn 100", lambda g: g["inc100"]),
    ("the opponent's income at turn 100", lambda g: g["oinc100"]),
    ("gold mined by turn 100", lambda g: g["gold100"]),
    ("gold mined by turn 150", lambda g: g["gold150"]),
    ("knight trainings by turn 100", lambda g: g["train100"]),
    ("knight trainings by turn 150", lambda g: g["train150"]),
]


def table(lines, title, a, b):
    lines.append("")
    lines.append("== %s: v17 %d games, v18 %d games" % (title, len(a), len(b)))
    lines.append("%-52s %10s %10s %10s   %s" % ("measure", "v17", "v18", "v18-v17", "95 % (bootstrap)"))
    for name, f in MEASURES:
        s = stat(f)
        va, vb = s(a), s(b)
        lo, hi = boot_diff(a, b, s)
        lines.append("%-52s %10.3f %10.3f %+10.3f   %+.3f..%+.3f" % (name, va, vb, vb - va, lo, hi))


def classes(lines, name, games):
    lines.append("")
    lines.append("== %s by the first contact's class" % name)
    for cname, test in (("one own tower or none", lambda g: g["fc"] is not None and g["fcT"] <= 1),
                        ("two own towers or more", lambda g: g["fc"] is not None and g["fcT"] >= 2),
                        ("no contact", lambda g: g["fc"] is None)):
        sub = [g for g in games if test(g)]
        if not sub:
            continue
        kd = [g["kd0_50"] for g in sub]
        lines.append("  %-24s %3d games (%4.1f %%): HP to knights by turn 50 %5.2f +- %.2f (SE), won %5.1f %%, deaths %4.1f %%, contact turn %s, opponent's rating %.2f" % (
            cname, len(sub), 100.0 * len(sub) / len(games), mean(kd), se(kd), 100.0 * mean([g["won"] for g in sub]),
            100.0 * mean([g["death"] for g in sub]), ("%.1f" % mean([g["fc"] for g in sub])) if sub[0]["fc"] is not None else "-",
            mean([g["rating"] for g in sub])))


def bands(lines, name, games):
    lines.append("")
    lines.append("== %s by the opponent's rating" % name)
    for lo, hi in ((0, 17), (17, 20), (20, 22), (22, 99)):
        sub = [g for g in games if lo <= g["rating"] < hi]
        if sub:
            lines.append("  %2d-%2d: %3d games, won %5.1f %%, deaths %2d, lost races %2d, HP to knights by turn 50 %.2f, one-tower first contacts %4.1f %%" % (
                lo, hi, len(sub), 100.0 * mean([g["won"] for g in sub]), sum(g["death"] for g in sub), sum(g["race_lost"] for g in sub),
                mean([g["kd0_50"] for g in sub]), 100.0 * mean([1.0 if g["fc"] is not None and g["fcT"] <= 1 else 0.0 for g in sub])))


def main():
    out = sys.argv[1]
    main_dir = "../../.."
    if "--main" in sys.argv:
        main_dir = sys.argv[sys.argv.index("--main") + 1]
    v17, v18 = load("v17", main_dir), load("v18", main_dir)
    lines = ["v18's Gold games beside v17's (docs/data/exp-2026-11-15-wave-lead/arena.py)."]
    for name, gs in (("v17", v17), ("v18", v18)):
        per = defaultdict(list)
        for g in gs:
            per[g["upload"]].append(g)
        lines.append("%s: %d games; by upload: %s; removed players %d, equal scores %d" % (
            name, len(gs), ", ".join("%d: %d games, %d won, %d deaths, %d lost races" % (
                u, len(x), sum(g["won"] for g in x), sum(g["death"] for g in x), sum(g["race_lost"] for g in x)) for u, x in sorted(per.items())),
            sum(g["removed"] for g in gs), sum(g["tie"] for g in gs)))
    table(lines, "all games", v17, v18)
    first90 = []
    per = defaultdict(list)
    for g in v18:
        per[g["upload"]].append(g)
    for u in sorted(per):
        first90 += sorted(per[u], key=lambda g: g["gid"])[:90]
    table(lines, "v18's first 90 games of each upload", v17, first90)
    for name, gs in (("v17", v17), ("v18", v18)):
        classes(lines, name, gs)
        bands(lines, name, gs)
    lines.append("")
    lines.append("== per upload: one-tower first contacts, HP to knights on turns 0-49 and 50-249, deaths, won")
    for name, gs in (("v17", v17), ("v18", v18)):
        per = defaultdict(list)
        for g in gs:
            per[g["upload"]].append(g)
        for u, x in sorted(per.items()):
            lines.append("  %s upload %d: %5.1f %%, %5.2f, %5.2f, %4.1f %%, %4.1f %%" % (
                name, u, 100.0 * mean([1.0 if g["fc"] is not None and g["fcT"] <= 1 else 0.0 for g in x]), mean([g["kd0_50"] for g in x]),
                mean([g["kd50_250"] for g in x]), 100.0 * mean([g["death"] for g in x]), 100.0 * mean([g["won"] for g in x])))
    lines.append("")
    lines.append("== v18's games with equal scores (CG's ranks; docs/rules/inferred.md)")
    for g in v18:
        if g["tie"]:
            lines.append("  %d upload %d seat %d vs %s: scores %s, ranks %s, %s, %d turns" % (
                g["gid"], g["upload"], g["seat"], g["opp"], g["scores"], g["ranks"], "won" if g["won"] else "lost", g["turns"]))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
