"""The fingerprint of a local opponent in the study probe's local games, beside the Gold players it should stand for.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-18-after-v21/oppprofile.py OUT.txt LABEL=DIR [LABEL=DIR ...]

Each DIR holds games.csv, turns.csv, events.csv and waves.csv of `ArenaProbe local BOT OPP MAPS BASE STRIDE DIR`; our
bot's rows are us=1, the opponent's us=0. One line a DIR: our result (won counts a draw as a half; death: our final
score 0 or less; kill: the opponent's), the opponent's giants (games with a giant release, giants a giant game, the
turn of the giant barracks and of the first giant as quartiles), our towers lost to giants a giant game and the result
by them, the opponent's economy (mines and income at turn 100, income at 150), towers at 50 and 100, knight releases
(barracks trainings), our towers at 100 and 150, our HP to knights by phase (turns 0-49, 50-99, 100-149, 150-199,
200-249) and the HP dealt; with own archers, their barracks and the start of their first training against the start of
the opponent's first giant training (a wave row is a training's start: a giant is out 10 turns later, archers 8). The
Gold rows to set beside it are giants.txt's and losses.txt's.
"""
import csv
import os
import sys
from collections import defaultdict

PH = [(0, 50), (50, 100), (100, 150), (150, 200), (200, 250)]


def fnum(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0.0


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def quart(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return "-/-/-"
    return "%.0f/%.0f/%.0f" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])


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
    out = []
    for gid, g in games.items():
        ts = sorted(st["turns"][(gid, "1")], key=lambda r: int(r["t"]))
        op = sorted(st["turns"][(gid, "0")], key=lambda r: int(r["t"]))
        ev, oev = st["events"][(gid, "1")], st["events"][(gid, "0")]
        wv, owv = st["waves"][(gid, "1")], st["waves"][(gid, "0")]
        m = {"gid": gid, "won": fnum(g["won"]) + 0.5 * fnum(g["draw"]), "death": 1.0 if fnum(g["score"]) <= 0 else 0.0, "kill": 1.0 if fnum(g["oppScore"]) <= 0 else 0.0,
             "turns": fnum(g["turns"]), "ts": ts, "op": op}
        m["grel"] = sorted(int(w["t"]) for w in owv if w["type"] == "G" for _ in range(int(w["barracks"])))
        m["gbar"] = min((int(e["t"]) for e in oev if e["event"] == "built" and e["kind"] == "BARRACKS-G"), default=None)
        m["tlost"] = sum(1 for e in ev if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant")
        m["orel"] = sum(int(w["barracks"]) for w in owv if w["type"] == "K")
        m["rel"] = sum(int(w["barracks"]) for w in wv if w["type"] == "K")
        m["arel"] = sum(1 for w in wv if w["type"] == "A")
        m["abar"] = min((int(e["t"]) for e in ev if e["event"] == "built" and e["kind"] == "BARRACKS-A"), default=None)
        m["arel1"] = min((int(w["t"]) for w in wv if w["type"] == "A"), default=None)
        m["tlost1"] = min((int(e["t"]) for e in ev if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant"), default=None)
        for t in (50, 100, 150):
            m["oT%d" % t] = fnum(op[t]["T"]) if t < len(op) else None
            m["oM%d" % t] = fnum(op[t]["M"]) if t < len(op) else None
            m["oinc%d" % t] = fnum(op[t]["income"]) if t < len(op) else None
            m["T%d" % t] = fnum(ts[t]["T"]) if t < len(ts) else None
            m["inc%d" % t] = fnum(ts[t]["income"]) if t < len(ts) else None
        m["kd"] = [sum(fnum(r["kd"]) for r in ts[a:b]) for a, b in PH]
        m["okd"] = [sum(fnum(r["kd"]) for r in op[a:b]) for a, b in PH]
        m["gturns"] = sum(fnum(r["eGiants"]) for r in ts)
        first4 = next((int(r["t"]) for r in op if fnum(r["M"]) >= 4), None)
        m["boom"] = 1.0 if first4 is not None and first4 < 120 else 0.0
        out.append(m)
    return out


def main():
    out = sys.argv[1]
    L = ["Local opponents' fingerprints (docs/data/study-2026-11-18-after-v21/oppprofile.py); our bot is the first of each pair."]
    for arg in sys.argv[2:]:
        label, d = arg.rsplit("=", 1)   # the label may hold a spec with "=", the directory does not
        gs = load(d)
        gg = [g for g in gs if g["grel"]]
        n = len(gs)
        L.append("")
        L.append("%s: %d games; won %.3f, deaths %.1f %%, kills %.1f %%, at turn 250 %.0f %%; booming %.0f %%" % (
            label, n, mean(g["won"] for g in gs), 100 * mean(g["death"] for g in gs), 100 * mean(g["kill"] for g in gs), 100 * mean(1.0 if g["turns"] >= 250 else 0.0 for g in gs),
            100 * mean(g["boom"] for g in gs)))
        if gg:
            ng = sum(len(g["grel"]) for g in gg)
            L.append("  giants in %.0f %% of the games, %.2f a giant game; the barracks at %s, the first giant at %s, the second at %s; a giant on the board %.1f turns; our towers lost to giants %.2f a giant game, %.2f a giant" % (
                100.0 * len(gg) / n, ng / len(gg), quart(g["gbar"] for g in gg), quart(g["grel"][0] for g in gg), quart(g["grel"][1] for g in gg if len(g["grel"]) > 1),
                sum(g["gturns"] for g in gg) / ng, mean(g["tlost"] for g in gg), sum(g["tlost"] for g in gg) / ng))
            L.append("  by our towers lost to giants: " + "; ".join("%s: %d games, won %.0f %%, deaths %d" % (
                "%d" % lo if lo == hi else "%d-%d" % (lo, hi) if hi < 99 else "%d+" % lo, len(x), 100 * mean(g["won"] for g in x), sum(g["death"] for g in x))
                for lo, hi in ((0, 0), (1, 2), (3, 4), (5, 6), (7, 99)) for x in [[g for g in gg if lo <= g["tlost"] <= hi]] if x))
            L.append("  giant games: won %.3f, deaths %.1f %%; the others: won %.3f, deaths %.1f %% (%d games)" % (
                mean(g["won"] for g in gg), 100 * mean(g["death"] for g in gg), mean(g["won"] for g in gs if not g["grel"]), 100 * mean(g["death"] for g in gs if not g["grel"]), n - len(gg)))
        L.append("  the opponent: mines at 100 %.2f, income at 50 %.1f, 100 %.1f, 150 %.1f; towers at 50 %.2f, 100 %.2f, 150 %.2f; knight releases %.1f | ours: income at 100 %.1f, 150 %.1f; towers at 100 %.2f, 150 %.2f; releases %.1f" % (
            mean(g["oM100"] for g in gs), mean(g["oinc50"] for g in gs), mean(g["oinc100"] for g in gs), mean(g["oinc150"] for g in gs), mean(g["oT50"] for g in gs), mean(g["oT100"] for g in gs),
            mean(g["oT150"] for g in gs), mean(g["orel"] for g in gs), mean(g["inc100"] for g in gs), mean(g["inc150"] for g in gs), mean(g["T100"] for g in gs), mean(g["T150"] for g in gs), mean(g["rel"] for g in gs)))
        L.append("  HP to knights by 50 turns, ours %s (sum %.1f) | dealt %s (sum %.1f)" % (
            " ".join("%.1f" % mean(g["kd"][i] for g in gs) for i in range(5)), mean(sum(g["kd"]) for g in gs),
            " ".join("%.1f" % mean(g["okd"][i] for g in gs) for i in range(5)), mean(sum(g["okd"]) for g in gs)))
        if any(g["arel"] for g in gs):
            ga = [g for g in gs if g["abar"] is not None]
            L.append("  our archers: a barracks in %d games (at turn %s; %s turns after the giant barracks), %.2f releases a game with one; the first archer training starts %s turns after the first giant's" % (
                len(ga), quart(g["abar"] for g in ga), quart(g["abar"] - g["gbar"] for g in ga if g["gbar"] is not None), mean(g["arel"] for g in ga),
                quart(g["arel1"] - g["grel"][0] for g in ga if g["arel1"] is not None and g["grel"])))
        if gg:
            L.append("  the first own tower lost to a giant %s turns after the first giant's training starts (%d games)" % (
                quart(g["tlost1"] - g["grel"][0] for g in gg if g["tlost1"] is not None), sum(1 for g in gg if g["tlost1"] is not None)))
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
