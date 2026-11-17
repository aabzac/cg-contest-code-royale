"""Where a version loses in Gold: its games from the study probe's files and the games manifests (the study of
2026-11-16's losses.py with the version, its agents and its probe as arguments; the measures are unchanged).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-17-next-candidate/losses.py OUT.txt [--label v19 --agents 6888458,6888575,6888767 --probe DIR]

Inputs: docs/data/arena-<agent>-games-2026-11-16.json of the agents and the probe of
docs/data/exp-2026-11-16-train-near/arena.sh (replays/study/gold-v19-2026-11-16/probe-v19 or probe-v18: turns.csv, events.csv, waves.csv;
rows us=1 are ours, us=0 the opponent's).

Definitions:
- won: CG's rank 0 for our seat; death: lost with our final HP 0 or less; lost race: lost otherwise; kill: won with the
  enemy queen's final HP 0 or less; won race: won otherwise. A removed player and an equal score count as CG ranks them.
- HP to knights: kd summed over the phase (ours: the us=1 rows; dealt: the opponent's rows); HP to towers: td.
- lead at turn t: our hpAfter less the opponent's on turn t (the last turn of a shorter game).
- trainings: a wave row is one release; its barracks column is the number of barracks that released together.
- gold mined: the income summed over the turns.
"""
import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict

AGENTS = [6888458, 6888575, 6888767]
LABEL = "v19"
PHASES = [(0, 50), (50, 100), (100, 150), (150, 200), (200, 250)]
MARKS = [25, 50, 75, 100, 150, 200, 249]


def fnum(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0.0


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def med(xs):
    xs = sorted(x for x in xs if x is not None)
    return xs[len(xs) // 2] if xs else float("nan")


def load(probe):
    man = {}
    for i, a in enumerate(AGENTS):
        m = json.load(open("docs/data/arena-%d-games-2026-11-16.json" % a, encoding="utf-8"))
        for g in m["games"]:
            g = dict(g)
            g["upload"] = i + 1
            man[str(g["gameId"])] = g
    turns, events, waves = defaultdict(list), defaultdict(list), defaultdict(list)
    for name, store in (("turns", turns), ("events", events), ("waves", waves)):
        with open(os.path.join(probe, name + ".csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                store[(r["gid"], r["us"])].append(r)
    games = []
    for gid, m in man.items():
        ts = sorted(turns.get((gid, "1"), []), key=lambda r: int(r["t"]))
        os_ = sorted(turns.get((gid, "0"), []), key=lambda r: int(r["t"]))
        if not ts:
            continue
        seat = m["seat"]
        won = m["ranks"][seat] == 0
        hp_end, ohp_end = fnum(ts[-1]["hpAfter"]), fnum(os_[-1]["hpAfter"])
        cls = ("kill" if ohp_end <= 0 else "won race") if won else ("death" if hp_end <= 0 else "lost race")
        g = {"gid": gid, "upload": m["upload"], "seat": seat, "won": won, "cls": cls, "hp_end": hp_end, "ohp_end": ohp_end,
             "rating": (m.get("opponent") or {}).get("ratingAtFetch") or 0.0, "opp": (m.get("opponent") or {}).get("pseudo") or "(boss)",
             "len": int(ts[-1]["t"]) + 1, "hp0": fnum(ts[0]["hp"]), "ts": ts, "os": os_,
             "ev": sorted(events.get((gid, "1"), []), key=lambda r: int(r["t"])),
             "oev": sorted(events.get((gid, "0"), []), key=lambda r: int(r["t"])),
             "wv": sorted(waves.get((gid, "1"), []), key=lambda r: int(r["t"])),
             "owv": sorted(waves.get((gid, "0"), []), key=lambda r: int(r["t"]))}
        g["giants"] = any(w["type"] == "G" for w in g["owv"])
        games.append(g)
    games.sort(key=lambda x: int(x["gid"]))
    return games


def at(rows, t, key):
    """The value on turn t, or on the last turn of a shorter game."""
    if not rows:
        return None
    r = rows[t] if t < len(rows) else rows[-1]
    return fnum(r[key])


def phase_sum(rows, a, b, key):
    return sum(fnum(r[key]) for r in rows[a:b])


def section(lines, title):
    lines.append("")
    lines.append("== " + title)


def main():
    out = sys.argv[1]
    global AGENTS, LABEL
    if "--label" in sys.argv:
        LABEL = sys.argv[sys.argv.index("--label") + 1]
    if "--agents" in sys.argv:
        AGENTS = [int(a) for a in sys.argv[sys.argv.index("--agents") + 1].split(",")]
    probe = "replays/study/gold-v19-2026-11-16/probe-" + LABEL
    if "--probe" in sys.argv:
        probe = sys.argv[sys.argv.index("--probe") + 1]
    games = load(probe)
    L = ["Where %s loses in Gold: %d games (docs/data/study-2026-11-17-next-candidate/losses.py)." % (LABEL, len(games))]
    CLS = ["kill", "won race", "lost race", "death"]
    by = {c: [g for g in games if g["cls"] == c] for c in CLS}

    section(L, "1. outcomes")
    L.append("  " + ", ".join("%s %d (%.1f %%)" % (c, len(by[c]), 100.0 * len(by[c]) / len(games)) for c in CLS))
    for lo, hi in ((0, 20), (20, 22), (22, 24), (24, 99)):
        sub = [g for g in games if lo <= g["rating"] < hi]
        if sub:
            cc = Counter(g["cls"] for g in sub)
            L.append("  rating %2d-%2d: %3d games, won %5.1f %%: %s; giants in %4.1f %%, length %5.1f" % (
                lo, hi, len(sub), 100.0 * mean([1.0 if g["won"] else 0.0 for g in sub]), ", ".join("%s %d" % (c, cc[c]) for c in CLS),
                100.0 * mean([1.0 if g["giants"] else 0.0 for g in sub]), mean([g["len"] for g in sub])))
    L.append("  games that reach turn 250: %d; ended before: %d (kills %d, deaths %d, median death turn %s, median kill turn %s)" % (
        sum(1 for g in games if g["len"] >= 250), sum(1 for g in games if g["len"] < 250), len(by["kill"]), len(by["death"]),
        med([g["len"] for g in by["death"]]), med([g["len"] for g in by["kill"]])))

    section(L, "2. HP by phase and outcome: ours lost to knights / the enemy queen's lost to our knights (means per game)")
    L.append("  %-10s %5s  %s  %14s %14s" % ("class", "games", "  ".join("%7d-%-7d" % ph for ph in PHASES), "game ours", "game theirs"))
    for c in CLS + ["all"]:
        sub = games if c == "all" else by[c]
        cells = []
        for a, b in PHASES:
            cells.append("%6.2f /%6.2f " % (mean([phase_sum(g["ts"], a, b, "kd") for g in sub]), mean([phase_sum(g["os"], a, b, "kd") for g in sub])))
        L.append("  %-10s %5d  %s  %14.2f %14.2f" % (c, len(sub), "  ".join(cells), mean([phase_sum(g["ts"], 0, 250, "kd") for g in sub]),
                                               mean([phase_sum(g["os"], 0, 250, "kd") for g in sub])))
    L.append("  HP to enemy towers (ours / theirs), the game: " + ", ".join("%s %.2f / %.2f" % (
        c, mean([phase_sum(g["ts"], 0, 250, "td") for g in by[c]]), mean([phase_sum(g["os"], 0, 250, "td") for g in by[c]])) for c in CLS))

    section(L, "3. races (both queens alive at the end): the margin, our final HP less theirs")
    races = by["won race"] + by["lost race"]
    for name, sub in (("won race", by["won race"]), ("lost race", by["lost race"])):
        d = [abs(g["hp_end"] - g["ohp_end"]) for g in sub]
        L.append("  %-9s %3d: margin median %.0f, mean %.1f; within 3 HP %d, within 5 %d, within 10 %d, within 20 %d" % (
            name, len(sub), med(d), mean(d), sum(1 for x in d if x <= 3), sum(1 for x in d if x <= 5), sum(1 for x in d if x <= 10),
            sum(1 for x in d if x <= 20)))
    L.append("  races: our HP lost %.1f (won) and %.1f (lost); theirs %.1f (won) and %.1f (lost); start HP %.1f / %.1f" % (
        mean([g["hp0"] - g["hp_end"] for g in by["won race"]]), mean([g["hp0"] - g["hp_end"] for g in by["lost race"]]),
        mean([g["hp0"] - g["ohp_end"] for g in by["won race"]]), mean([g["hp0"] - g["ohp_end"] for g in by["lost race"]]),
        mean([g["hp0"] for g in by["won race"]]), mean([g["hp0"] for g in by["lost race"]])))
    L.append("  one HP either way: a lost race turns with our loss cut by (margin + 1) or their loss raised by it. Lost races by the cut needed:")
    for k in (1, 2, 3, 5, 8, 10, 15, 20):
        L.append("    <= %2d HP: %2d of %d" % (k, sum(1 for g in by["lost race"] if g["ohp_end"] - g["hp_end"] + 1 <= k), len(by["lost race"])))

    section(L, "4. the lead (our HP less theirs) at a turn and the result, all games")
    for t in (25, 50, 75, 100, 150, 200):
        ahead = [g for g in games if g["len"] > t and at(g["ts"], t, "hpAfter") > at(g["os"], t, "hpAfter")]
        level = [g for g in games if g["len"] > t and at(g["ts"], t, "hpAfter") == at(g["os"], t, "hpAfter")]
        behind = [g for g in games if g["len"] > t and at(g["ts"], t, "hpAfter") < at(g["os"], t, "hpAfter")]
        L.append("  turn %3d: ahead %3d (won %5.1f %%), level %3d (won %5.1f %%), behind %3d (won %5.1f %%); mean lead %+.2f; lost races behind already: %d of %d" % (
            t, len(ahead), 100.0 * mean([1.0 if g["won"] else 0.0 for g in ahead]), len(level), 100.0 * mean([1.0 if g["won"] else 0.0 for g in level]),
            len(behind), 100.0 * mean([1.0 if g["won"] else 0.0 for g in behind]),
            mean([at(g["ts"], t, "hpAfter") - at(g["os"], t, "hpAfter") for g in games if g["len"] > t]),
            sum(1 for g in by["lost race"] if at(g["ts"], t, "hpAfter") < at(g["os"], t, "hpAfter")), len(by["lost race"])))
    L.append("  lost races: the turn the lead was last ours or level (0: never behind before the end), median %s; quartiles %s" % (
        med([last_not_behind(g) for g in by["lost race"]]), quart([last_not_behind(g) for g in by["lost race"]])))
    L.append("  lost races by the phase where the final margin was made (our kd less theirs by phase, mean): " + ", ".join(
        "%d-%d %+.2f" % (a, b, mean([phase_sum(g["ts"], a, b, "kd") - phase_sum(g["os"], a, b, "kd") for g in by["lost race"]])) for a, b in PHASES))
    L.append("  won races, the same: " + ", ".join(
        "%d-%d %+.2f" % (a, b, mean([phase_sum(g["ts"], a, b, "kd") - phase_sum(g["os"], a, b, "kd") for g in by["won race"]])) for a, b in PHASES))

    section(L, "5. economy: income at a turn, ours / theirs; mines standing; gold mined by the turn")
    L.append("  %-10s %s" % ("class", "  ".join("t%-3d inc   mines    gold " % t for t in MARKS[:-1])))
    for c in CLS + ["all"]:
        sub = games if c == "all" else by[c]
        cells = []
        for t in MARKS[:-1]:
            cells.append("%3.1f/%3.1f %3.1f/%3.1f %3.0f/%3.0f" % (
                mean([at(g["ts"], t, "income") for g in sub if g["len"] > t]), mean([at(g["os"], t, "income") for g in sub if g["len"] > t]),
                mean([at(g["ts"], t, "M") for g in sub if g["len"] > t]), mean([at(g["os"], t, "M") for g in sub if g["len"] > t]),
                mean([phase_sum(g["ts"], 0, t, "income") for g in sub if g["len"] > t]), mean([phase_sum(g["os"], 0, t, "income") for g in sub if g["len"] > t])))
        L.append("  %-10s %s" % (c, "  ".join(cells)))
    L.append("  gold mined in the game, ours / theirs: " + ", ".join("%s %.0f / %.0f" % (
        c, mean([phase_sum(g["ts"], 0, 250, "income") for g in by[c]]), mean([phase_sum(g["os"], 0, 250, "income") for g in by[c]])) for c in CLS)
        + "; all %.0f / %.0f" % (mean([phase_sum(g["ts"], 0, 250, "income") for g in games]), mean([phase_sum(g["os"], 0, 250, "income") for g in games])))
    L.append("  turns with income 0 / <= 1 / >= 5 a game: ours %.1f / %.1f / %.1f, theirs %.1f / %.1f / %.1f" % (
        mean([sum(1 for r in g["ts"] if fnum(r["income"]) == 0) for g in games]), mean([sum(1 for r in g["ts"] if fnum(r["income"]) <= 1) for g in games]),
        mean([sum(1 for r in g["ts"] if fnum(r["income"]) >= 5) for g in games]),
        mean([sum(1 for r in g["os"] if fnum(r["income"]) == 0) for g in games]), mean([sum(1 for r in g["os"] if fnum(r["income"]) <= 1) for g in games]),
        mean([sum(1 for r in g["os"] if fnum(r["income"]) >= 5) for g in games])))
    L.append("  gold unspent at the end (the last turn's gold), ours / theirs: %.0f / %.0f; at turn 100: %.0f / %.0f" % (
        mean([fnum(g["ts"][-1]["gold"]) for g in games]), mean([fnum(g["os"][-1]["gold"]) for g in games]),
        mean([at(g["ts"], 100, "gold") for g in games if g["len"] > 100]), mean([at(g["os"], 100, "gold") for g in games if g["len"] > 100])))

    section(L, "6. mines: built and lost a game, ours / theirs")
    for who, key in (("ours", "ev"), ("theirs", "oev")):
        built = [sum(1 for e in g[key] if e["event"] == "built" and e["kind"] == "MINE") for g in games]
        lost = {c: [sum(1 for e in g[key] if e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == c) for g in games] for c in ("creep", "exhausted", "queen", "rebuilt")}
        L.append("  %-6s built %.2f; lost to creeps %.2f, exhausted %.2f, to the queen %.2f, rebuilt over %.2f" % (
            who, mean(built), mean(lost["creep"]), mean(lost["exhausted"]), mean(lost["queen"]), mean(lost["rebuilt"])))
        for a, b in PHASES:
            L.append("    turns %3d-%3d: built %.2f, to creeps %.2f, exhausted %.2f" % (a, b,
                mean([sum(1 for e in g[key] if e["event"] == "built" and e["kind"] == "MINE" and a <= int(e["t"]) < b) for g in games]),
                mean([sum(1 for e in g[key] if e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "creep" and a <= int(e["t"]) < b) for g in games]),
                mean([sum(1 for e in g[key] if e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "exhausted" and a <= int(e["t"]) < b) for g in games])))
    ours_built = [e for g in games for e in g["ev"] if e["event"] == "built" and e["kind"] == "MINE"]
    theirs_built = [e for g in games for e in g["oev"] if e["event"] == "built" and e["kind"] == "MINE"]
    L.append("  our mines at the build: maxMine mean %.2f, site gold %.0f, home distance %.0f, covered by an own tower %.1f %%; theirs: %.2f, %.0f, %.0f, %.1f %%" % (
        mean([fnum(e["maxMine"]) for e in ours_built]), mean([fnum(e["gold"]) for e in ours_built]), mean([fnum(e["homeDist"]) for e in ours_built]),
        100.0 * mean([1.0 if fnum(e["covered"]) > 0 else 0.0 for e in ours_built]),
        mean([fnum(e["maxMine"]) for e in theirs_built]), mean([fnum(e["gold"]) for e in theirs_built]), mean([fnum(e["homeDist"]) for e in theirs_built]),
        100.0 * mean([1.0 if fnum(e["covered"]) > 0 else 0.0 for e in theirs_built])))

    section(L, "7. production: knight releases a game by phase (a release of two barracks counts 2), ours / theirs; giants")
    def rel(g, key, a, b, typ="K"):
        return sum(int(w["barracks"]) for w in g[key] if w["type"] == typ and a <= int(w["t"]) < b)
    for c in CLS + ["all"]:
        sub = games if c == "all" else by[c]
        L.append("  %-10s %s; game %.1f / %.1f; giant releases theirs %.2f" % (c, "  ".join("%d-%d %.2f/%.2f" % (
            a, b, mean([rel(g, "wv", a, b) for g in sub]), mean([rel(g, "owv", a, b) for g in sub])) for a, b in PHASES),
            mean([rel(g, "wv", 0, 250) for g in sub]), mean([rel(g, "owv", 0, 250) for g in sub]), mean([rel(g, "owv", 0, 250, "G") for g in sub])))
    L.append("  barracks standing at turn 100 / 150 (B), ours / theirs: %.2f / %.2f, %.2f / %.2f" % (
        mean([at(g["ts"], 100, "B") for g in games if g["len"] > 100]), mean([at(g["os"], 100, "B") for g in games if g["len"] > 100]),
        mean([at(g["ts"], 150, "B") for g in games if g["len"] > 150]), mean([at(g["os"], 150, "B") for g in games if g["len"] > 150])))
    first2 = [next((int(e["t"]) for e in [x for x in g["ev"] if x["event"] == "built" and x["kind"] == "BARRACKS-K"][1:2]), None) for g in games]
    L.append("  our second barracks: built in %d of %d games, median turn %s; our barracks lost to the enemy queen: %d" % (
        sum(1 for x in first2 if x is not None), len(games), med(first2),
        sum(1 for g in games for e in g["ev"] if e["event"] == "lost" and e["kind"] == "BARRACKS-K" and e["cause"] == "queen")))

    section(L, "8. a knight release's damage to the enemy queen and its contact turns, by the enemy's towers at the release")
    for who, key in (("ours", "wv"), ("theirs", "owv")):
        rows = [w for g in games for w in g[key] if w["type"] == "K"]
        L.append("  %s: %d releases, damage a release %.2f, per barracks %.2f, contact turns %.1f, the distance at the release %.0f" % (
            who, len(rows), mean([fnum(w["damage"]) for w in rows]), sum(fnum(w["damage"]) for w in rows) / max(1, sum(int(w["barracks"]) for w in rows)),
            mean([fnum(w["contactTurns"]) for w in rows]), mean([fnum(w["dist"]) for w in rows])))
        for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 6), (6, 99)):
            sub = [w for w in rows if lo <= int(w["enemyTowers"]) < hi]
            if sub:
                L.append("    enemy towers %d-%d: %4d releases, damage %.2f, contact turns %.1f" % (lo, hi - 1, len(sub), mean([fnum(w["damage"]) for w in sub]),
                                                                                              mean([fnum(w["contactTurns"]) for w in sub])))
        for a, b in PHASES:
            sub = [w for w in rows if a <= int(w["t"]) < b]
            if sub:
                L.append("    turns %3d-%3d: %4d releases, damage %.2f (two-barracks releases %.2f, single %.2f), enemy towers %.1f, distance %.0f" % (
                    a, b, len(sub), mean([fnum(w["damage"]) for w in sub]), mean([fnum(w["damage"]) for w in sub if w["barracks"] != "1"]),
                    mean([fnum(w["damage"]) for w in sub if w["barracks"] == "1"]), mean([fnum(w["enemyTowers"]) for w in sub]), mean([fnum(w["dist"]) for w in sub])))

    section(L, "9. towers standing and their summed HP at a turn, ours / theirs; ours lost a game by cause")
    L.append("  " + "  ".join("t%d %.1f/%.1f %.0f/%.0f" % (t, mean([at(g["ts"], t, "T") for g in games if g["len"] > t]), mean([at(g["os"], t, "T") for g in games if g["len"] > t]),
                                                         mean([at(g["ts"], t, "thpSum") for g in games if g["len"] > t]), mean([at(g["os"], t, "thpSum") for g in games if g["len"] > t]))
                              for t in MARKS[:-1]))
    L.append("  our towers lost a game: to giants %.2f (in the %d games with enemy giants %.2f), melted %.2f; theirs melted %.2f" % (
        mean([sum(1 for e in g["ev"] if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant") for g in games]),
        sum(1 for g in games if g["giants"]),
        mean([sum(1 for e in g["ev"] if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant") for g in games if g["giants"]]),
        mean([sum(1 for e in g["ev"] if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "melt") for g in games]),
        mean([sum(1 for e in g["oev"] if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "melt") for g in games])))

    section(L, "10. enemy giants")
    for name, sub in (("giants", [g for g in games if g["giants"]]), ("no giants", [g for g in games if not g["giants"]])):
        cc = Counter(g["cls"] for g in sub)
        L.append("  %-9s %3d games: won %5.1f %% (%s), opponent's rating %.2f, our HP to knights %.1f, theirs %.1f, our income at 100 %.1f, theirs %.1f, first giant release median turn %s" % (
            name, len(sub), 100.0 * mean([1.0 if g["won"] else 0.0 for g in sub]), ", ".join("%s %d" % (c, cc[c]) for c in CLS), mean([g["rating"] for g in sub]),
            mean([phase_sum(g["ts"], 0, 250, "kd") for g in sub]), mean([phase_sum(g["os"], 0, 250, "kd") for g in sub]),
            mean([at(g["ts"], 100, "income") for g in sub if g["len"] > 100]), mean([at(g["os"], 100, "income") for g in sub if g["len"] > 100]),
            med([next((int(w["t"]) for w in g["owv"] if w["type"] == "G"), None) for g in sub])))

    section(L, "11. what our queen does: the share of her turns by command and state, by phase")
    for a, b in PHASES:
        rows = [r for g in games for r in g["ts"][a:b]]
        if not rows:
            continue
        n = float(len(rows))
        topup = sum(1 for r in rows if r["cmd"] == "B" and r["what"] == "TOWER" and r["touchKind"] == "T" and r["site"] == r["touch"])
        full = sum(1 for r in rows if r["cmd"] == "B" and r["what"] == "TOWER" and r["touchKind"] == "T" and r["site"] == r["touch"] and fnum(r["touchHp"]) >= 700)
        L.append("  turns %3d-%3d: MOVE %4.1f %%, WAIT %4.1f %%, BUILD %4.1f %% (a top-up of the touched own tower %4.1f %%, of one at 700+ HP %4.1f %%; MINE %4.1f %%); a knight within 250 %4.1f %%, within 500 %4.1f %%; own knights out %4.1f, enemy's %4.1f" % (
            a, b, 100 * sum(1 for r in rows if r["cmd"] == "M") / n, 100 * sum(1 for r in rows if r["cmd"] == "W") / n, 100 * sum(1 for r in rows if r["cmd"] == "B") / n,
            100 * topup / n, 100 * full / n, 100 * sum(1 for r in rows if r["cmd"] == "B" and r["what"] == "MINE") / n,
            100 * sum(1 for r in rows if fnum(r["k250"]) > 0) / n, 100 * sum(1 for r in rows if fnum(r["k500"]) > 0) / n,
            mean([fnum(r["oKnights"]) for r in rows]), mean([fnum(r["eKnights"]) for r in rows])))

    section(L, "12. opponents met 4 times or more: games, won, races lost, deaths, their rating, giants")
    per = defaultdict(list)
    for g in games:
        per[g["opp"]].append(g)
    for opp, sub in sorted(per.items(), key=lambda kv: -len(kv[1])):
        if len(sub) < 4:
            continue
        L.append("  %-18s %2d games, won %2d, lost races %2d, deaths %2d, rating %.2f, giants in %d, their releases %.1f (ours %.1f), their income at 100 %.1f (ours %.1f)" % (
            opp, len(sub), sum(1 for g in sub if g["won"]), sum(1 for g in sub if g["cls"] == "lost race"), sum(1 for g in sub if g["cls"] == "death"),
            mean([g["rating"] for g in sub]), sum(1 for g in sub if g["giants"]),
            mean([sum(int(w["barracks"]) for w in g["owv"] if w["type"] == "K") for g in sub]), mean([sum(int(w["barracks"]) for w in g["wv"] if w["type"] == "K") for g in sub]),
            mean([at(g["os"], 100, "income") for g in sub if g["len"] > 100]), mean([at(g["ts"], 100, "income") for g in sub if g["len"] > 100])))

    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


def last_not_behind(g):
    last = 0
    for i in range(min(len(g["ts"]), len(g["os"]))):
        if fnum(g["ts"][i]["hpAfter"]) >= fnum(g["os"][i]["hpAfter"]):
            last = i
    return last


def quart(xs):
    xs = sorted(xs)
    if not xs:
        return "-"
    return "%s / %s / %s" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])


if __name__ == "__main__":
    main()
