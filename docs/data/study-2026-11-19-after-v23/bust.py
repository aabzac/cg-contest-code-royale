"""The own towers that enemy giants break in the play's Gold games, and what the queen did in the turns before each fell.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v23/bust.py OUT.txt

Games: the study probe's files (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java) of v20's, v21's and v23's
Gold uploads (replays/study/gold-v20-2026-11-17/probe-v20, gold-v21-2026-11-18/probe-v21, gold-v23-2026-11-19/probe-v23);
the three print v20's or v21's commands in every game with a giant (v22, with its archers, is left out). A tower lost to a
giant is the probe's "lost TOWER" event of ours with the cause "giant" (an own tower gone, not rebuilt, with more than the
melt's 4 HP before the turn). For each, the W = 12 turns before the fall (our turns.csv rows): her distance to the tower,
whether she touched it, whether she topped it up (BUILD on it while touching it), and the enemy knights within 250 of her
(k250). The classes, in this order:
  pumped   she topped it up on 3 or more of the 12 turns;
  free     on 4 or more of the 12 turns she stood within 300 of it with no enemy knight within 250 of her;
  threat   an enemy knight within 250 of her on 8 or more of the 12 turns;
  far      never within 600 of it;
  other    the rest.
The enemy giants on the board at the fall come from the turn before (eGiants). Per game: the towers lost to giants in the
free class, against the result (won, death).
"""
import csv
import importlib.util
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
# v23's round's arena.py by its path (tools/arena.py carries the module name "arena"); its loaders give won and death.
_spec = importlib.util.spec_from_file_location("v23_arena", os.path.join(HERE, "..", "exp-2026-11-19-retire-archers", "arena.py"))
V23 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V23)

PROBES = (("v20", "replays/study/gold-v20-2026-11-17/probe-v20"), ("v21", "replays/study/gold-v21-2026-11-18/probe-v21"),
          ("v23", "replays/study/gold-v23-2026-11-19/probe-v23"))
W = 12
CLASSES = ("pumped", "free", "threat", "far", "other")


def classify(rows, dist, site):
    pumped = sum(1 for a in rows if a["cmd"] == "B" and a["site"] == site and a["what"] == "TOWER" and a["touch"] == site)
    free = sum(1 for d, a in zip(dist, rows) if d < 300 and int(a["k250"]) == 0)
    threat = sum(1 for a in rows if int(a["k250"]) > 0)
    if pumped >= 3:
        return "pumped"
    if free >= 4:
        return "free"
    if threat >= 8:
        return "threat"
    if dist and min(dist) > 600:
        return "far"
    return "other"


def main():
    out = sys.argv[1]
    L = ["Own towers lost to enemy giants in the play's Gold games (docs/data/study-2026-11-19-after-v23/bust.py), the %d turns before each fall." % W]
    total = Counter()
    by_ver = defaultdict(Counter)
    giants_at = defaultdict(Counter)
    did = Counter()
    per_game = defaultdict(lambda: Counter())
    results = {}
    hp_free = []
    for ver, d in PROBES:
        turns = defaultdict(dict)
        with open(os.path.join(d, "turns.csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["us"] == "1":
                    turns[r["gid"]][int(r["t"])] = r
        for g in V23.X.load(ver):
            results[(ver, str(g["gid"]))] = g
        with open(os.path.join(d, "events.csv"), newline="", encoding="utf-8") as f:
            events = list(csv.DictReader(f))
        gb = {r["gid"] for r in events if r["us"] == "0" and r["event"] == "built" and r["kind"] == "BARRACKS-G"}
        for g in gb:
            per_game[(ver, g)]["giant barracks"] = 1
        for r in events:
            if not (r["us"] == "1" and r["event"] == "lost" and r["kind"] == "TOWER" and r["cause"] == "giant"):
                continue
            g, t, site = r["gid"], int(r["t"]), r["site"]
            x, y = float(r["x"]), float(r["y"])
            rows = [turns[g][k] for k in range(t - W, t) if k in turns[g]]
            dist = [((float(a["qx"]) - x) ** 2 + (float(a["qy"]) - y) ** 2) ** 0.5 for a in rows]
            c = classify(rows, dist, site)
            total[c] += 1
            by_ver[ver][c] += 1
            eg = int(float(turns[g][t - 1]["eGiants"])) if (t - 1) in turns[g] else -1
            giants_at[c]["1" if eg == 1 else "2+" if eg >= 2 else "0"] += 1
            per_game[(ver, g)]["lost"] += 1
            per_game[(ver, g)][c] += 1
            if c == "free":
                for dd, a in zip(dist, rows):
                    if dd < 300 and int(a["k250"]) == 0:
                        kind = a["cmd"] + ("-" + a["what"] if a["cmd"] == "B" else "")
                        where = "on it" if a["site"] == site else "touching another site" if a["touch"] not in ("-1", site) and a["site"] == a["touch"] else "walking"
                        did[(kind, where)] += 1
                        if a["cmd"] == "B" and a["what"] == "TOWER" and a["site"] == a["touch"] and a["site"] != site:
                            hp_free.append(int(a["touchHp"]))
    n = sum(total.values())
    L.append("")
    L.append("== 1. the classes (%d towers; v20, v21 and v23)" % n)
    for c in CLASSES:
        L.append("  %-7s %4d (%4.1f %%); by version %s; enemy giants on the board at the fall: %s" % (
            c, total[c], 100.0 * total[c] / n, ", ".join("%s %d" % (v, by_ver[v][c]) for v, _ in PROBES),
            ", ".join("%s %d" % (k, giants_at[c][k]) for k in ("1", "2+", "0") if giants_at[c][k])))
    L.append("")
    L.append("== 2. the free class: her commands on its near, unthreatened turns")
    s = sum(did.values())
    for (kind, where), k in did.most_common(10):
        L.append("  %-22s %-22s %5d (%4.1f %%)" % (kind, where, k, 100.0 * k / s))
    if hp_free:
        hp_free.sort()
        L.append("  the HP of the other own tower she topped up then (quartiles): %d / %d / %d; at 700 or more %.0f %%" % (
            hp_free[len(hp_free) // 4], hp_free[len(hp_free) // 2], hp_free[3 * len(hp_free) // 4], 100.0 * sum(1 for h in hp_free if h >= 700) / len(hp_free)))
    L.append("")
    L.append("== 3. the games with an enemy giant barracks, by the towers lost to giants in the free class")
    games = [(k, v) for k, v in per_game.items() if v["giant barracks"] and k in results]
    for lo, hi in ((0, 0), (1, 1), (2, 2), (3, 99)):
        xs = [(k, v) for k, v in games if lo <= v["free"] <= hi]
        if not xs:
            continue
        won = sum(results[k]["won"] for k, _ in xs)
        death = sum(results[k]["death"] for k, _ in xs)
        lost = sum(v["lost"] for _, v in xs)
        L.append("  free %s: %3d games, won %5.1f %%, deaths %5.1f %%, towers lost to giants %.2f a game" % (
            "%d" % lo if lo == hi else "%d+" % lo, len(xs), 100.0 * won / len(xs), 100.0 * death / len(xs), lost / len(xs)))
    ng = len(games)
    L.append("  %d games with a giant barracks; towers lost to giants %.2f a game, of them free %.2f, pumped %.2f, threat %.2f" % (
        ng, sum(v["lost"] for _, v in games) / ng, sum(v["free"] for _, v in games) / ng, sum(v["pumped"] for _, v in games) / ng,
        sum(v["threat"] for _, v in games) / ng))
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
