"""The mechanism of an arm in local games: the study probe's files of the control and of each arm against one opponent.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-17-next-candidate/local.py OUT.txt LABEL=DIR [LABEL=DIR ...]

Each DIR holds games.csv, turns.csv, events.csv and waves.csv of `ArenaProbe local BOT OPP MAPS BASE STRIDE DIR`
(docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java); our bot's rows are us=1, the opponent's us=0. The first
DIR is the control; the other columns give the arm's mean and its difference from the control paired by game (the same
map and seat), +- 1.96 SE.

Definitions (a game is one map and seat): won counts a draw as a half; death: our final score is 0 or less; kill: the
opponent's is; HP to knights: kd over the phase (ours: us=1; dealt: the opponent's rows); towers at a turn: T (0 when
the game is over); releases: knight wave rows weighted by their barracks; the second barracks: our second "built
BARRACKS-K" event; gold mined: the income summed over the game's turns.
"""
import csv
import math
import os
import sys
from collections import defaultdict

PH = [(0, 50), (50, 100), (100, 150), (150, 200), (200, 250)]


def fnum(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0.0


def load(d):
    games = {}
    with open(os.path.join(d, "games.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            games[r["gid"]] = r
    st = {}
    for name in ("turns", "events", "waves"):
        st[name] = defaultdict(list)
        with open(os.path.join(d, name + ".csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                st[name][(r["gid"], r["us"])].append(r)
    out = {}
    for gid, g in games.items():
        ts = sorted(st["turns"][(gid, "1")], key=lambda r: int(r["t"]))
        os_ = sorted(st["turns"][(gid, "0")], key=lambda r: int(r["t"]))
        ev = st["events"][(gid, "1")]
        m = {"won": fnum(g["won"]) + 0.5 * fnum(g["draw"]), "death": 1.0 if fnum(g["score"]) <= 0 else 0.0, "kill": 1.0 if fnum(g["oppScore"]) <= 0 else 0.0,
             "turns": fnum(g["turns"])}
        for a, b in PH:
            m["kd%d" % a] = sum(fnum(r["kd"]) for r in ts[a:b])
            m["dealt%d" % a] = sum(fnum(r["kd"]) for r in os_[a:b])
            m["rel%d" % a] = float(sum(int(w["barracks"]) for w in st["waves"][(gid, "1")] if w["type"] == "K" and a <= int(w["t"]) < b))
        m["kd"] = sum(fnum(r["kd"]) for r in ts)
        m["dealt"] = sum(fnum(r["kd"]) for r in os_)
        for t in (75, 100, 125, 150, 200):
            m["T%d" % t] = fnum(ts[t]["T"]) if t < len(ts) else 0.0
            m["cov%d" % t] = fnum(ts[t]["towersCov"]) if t < len(ts) else 0.0
        b = sorted(int(e["t"]) for e in ev if e["event"] == "built" and e["kind"] == "BARRACKS-K")
        m["b2"] = 1.0 if len(b) >= 2 else 0.0
        m["b2turn"] = float(b[1]) if len(b) >= 2 else None
        tb = sorted(int(e["t"]) for e in ev if e["event"] == "built" and e["kind"] == "TOWER")
        for k in (5, 6):
            m["t%dturn" % k] = float(tb[k - 1]) if len(tb) >= k else None
        m["gold"] = sum(fnum(r["income"]) for r in ts)
        m["mines"] = float(sum(1 for e in ev if e["event"] == "built" and e["kind"] == "MINE"))
        m["rel"] = float(sum(int(w["barracks"]) for w in st["waves"][(gid, "1")] if w["type"] == "K"))
        m["arch"] = float(sum(1 for w in st["waves"][(gid, "1")] if w["type"] == "A"))
        m["giants"] = float(sum(1 for w in st["waves"][(gid, "0")] if w["type"] == "G"))
        m["giantTurns"] = sum(fnum(r["eGiants"]) for r in ts)
        m["lostGiant"] = float(sum(1 for e in ev if e["event"] == "lost" and e["kind"].startswith("TOWER") and e["cause"] == "giant"))
        m["lostOther"] = float(sum(1 for e in ev if e["event"] == "lost" and e["kind"].startswith("TOWER") and e["cause"] != "giant"))
        m["towersBuilt"] = float(len(tb))
        out[(g["seed"], g["seat"])] = m
    return out


ROWS = [("won", "won (a draw a half)"), ("death", "our queen's deaths, share"), ("kill", "kills of the enemy queen, share"), ("turns", "game length, turns"),
        ("kd0", "HP to knights, turns 0-49"), ("kd50", "HP to knights, turns 50-99"), ("kd100", "HP to knights, turns 100-149"), ("kd150", "HP to knights, turns 150-199"),
        ("kd200", "HP to knights, turns 200-249"), ("kd", "HP to knights, the game"),
        ("dealt0", "the enemy queen's HP to our knights, 0-49"), ("dealt50", "the same, 50-99"), ("dealt100", "the same, 100-149"), ("dealt150", "the same, 150-199"),
        ("dealt200", "the same, 200-249"), ("dealt", "the same, the game"),
        ("rel0", "our knight releases, turns 0-49"), ("rel50", "the same, 50-99"), ("rel100", "the same, 100-149"), ("rel150", "the same, 150-199"), ("rel200", "the same, 200-249"),
        ("T75", "own towers at turn 75"), ("T100", "own towers at turn 100"), ("T125", "own towers at turn 125"), ("T150", "own towers at turn 150"), ("T200", "own towers at turn 200"),
        ("cov100", "towers covering her at turn 100"), ("cov150", "towers covering her at turn 150"),
        ("b2", "the second barracks built, share"), ("b2turn", "its turn (games that built it)"), ("t5turn", "the fifth tower's turn"), ("t6turn", "the sixth tower's turn"),
        ("gold", "gold mined in the game"), ("mines", "mines built in the game"),
        ("rel", "our knight releases, the game"), ("arch", "our archer releases, the game"), ("giants", "the enemy's giants released"),
        ("giantTurns", "enemy giant-turns on the board"), ("lostGiant", "own towers lost to giants"), ("lostOther", "own towers lost otherwise"),
        ("towersBuilt", "own towers built in the game")]


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def main():
    out = sys.argv[1]
    specs = [a.split("=", 1) for a in sys.argv[2:]]
    data = [(lab, load(d)) for lab, d in specs]
    ctrl_lab, ctrl = data[0]
    L = ["Local probe games: control %s (%d games) and arms, paired by map and seat (docs/data/study-2026-11-17-next-candidate/local.py)." % (ctrl_lab, len(ctrl)), ""]
    head = "%-44s %10s" % ("measure", ctrl_lab[:10])
    for lab, _ in data[1:]:
        head += "  %-34s" % lab[:34]
    L.append(head)
    for key, name in ROWS:
        line = "%-44s %10.3f" % (name, mean([m[key] for m in ctrl.values() if m[key] is not None]))
        for lab, arm in data[1:]:
            keys = [k for k in arm if k in ctrl]
            vals = [arm[k][key] for k in keys if arm[k][key] is not None]
            d = [arm[k][key] - ctrl[k][key] for k in keys if arm[k][key] is not None and ctrl[k][key] is not None]
            if len(d) > 1:
                md = mean(d)
                se = math.sqrt(sum((x - md) ** 2 for x in d) / (len(d) - 1) / len(d))
                line += "  %9.3f (%+7.3f +- %-6.3f)      " % (mean(vals), md, 1.96 * se)
            else:
                line += "  %9s %24s" % ("-", "")
        L.append(line)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
