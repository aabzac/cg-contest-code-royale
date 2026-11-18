"""Where v20 loses in Gold: its 295 games of 2026-11-17 beside v19's 304, from the study probe's files and the games
manifests (the loader of docs/data/exp-2026-11-17-press-towers/arena.py and the probes of its arena.sh).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-17-after-v20/losses.py OUT.txt

Definitions (arena.py's, and):
- a race: a game that reaches turn 250; its margin: our final HP less theirs; close: within 5.
- the opponent's opening: the kinds of its first three buildings (K a knight barracks, M a mine, T a tower, G a giant
  barracks) and the turn of its first knight barracks (the probe's "built" events, the turn of the BUILD).
- first contact: the first turn with an enemy knight within 250 of our queen; its towers: own towers standing then.
- HP to towers: the probe's td column.
"""
import csv
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exp-2026-11-17-press-towers"))
import arena as A  # noqa: E402

PROBE = {"v19": "replays/study/gold-v20-2026-11-17/probe-v19", "v20": "replays/study/gold-v20-2026-11-17/probe-v20"}
PH = [(0, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 250)]
CLASSES = ((0, 2), (2, 6), (6, 12), (12, 25), (25, 999))


def load(name):
    gs = A.load(name)
    oev = defaultdict(list)
    with open(PROBE[name] + "/events.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["event"] == "built":
                oev[(r["gid"], r["us"])].append(r)
    for g in gs:
        theirs = sorted(oev[(str(g["gid"]), "0")], key=lambda e: int(e["t"]))
        ours = sorted(oev[(str(g["gid"]), "1")], key=lambda e: int(e["t"]))
        kb = [int(e["t"]) for e in theirs if e["kind"] == "BARRACKS-K"]
        g["obar"] = kb[0] if kb else None
        g["oopen"] = "/".join("K" if e["kind"] == "BARRACKS-K" else e["kind"][0] for e in theirs[:3])
        g["ours7"] = " ".join("%s%s" % ("K" if e["kind"] == "BARRACKS-K" else e["kind"][0], e["t"]) for e in ours[:6])
        g["theirs7"] = " ".join("%s%s" % ("K" if e["kind"] == "BARRACKS-K" else e["kind"][0], e["t"]) for e in theirs[:6])
        fc = next((r for r in g["ts"] if A.fnum(r["k250"]) > 0), None)
        g["fc"] = int(fc["t"]) if fc else None
        g["fcT"] = int(A.fnum(fc["T"])) if fc else None
        g["kdp"] = [sum(A.fnum(r["kd"]) for r in g["ts"][a:b]) for a, b in PH]
        g["okdp"] = [sum(A.fnum(r["kd"]) for r in g["op"][a:b]) for a, b in PH]
        g["td"] = sum(A.fnum(r["td"]) for r in g["ts"])
        g["otd"] = sum(A.fnum(r["td"]) for r in g["op"])
        g["t1"] = next((int(r["t"]) for r in g["ts"] if A.fnum(r["T"]) >= 1), None)
        g["t2"] = next((int(r["t"]) for r in g["ts"] if A.fnum(r["T"]) >= 2), None)
        g["race"] = g["turns"] >= 250
    return gs


def m(xs):
    return A.mean(list(xs))


def fmt(xs):
    return " ".join("%5.2f" % x for x in xs)


def avgp(gs, key):
    return [sum(g[key][i] for g in gs) / len(gs) for i in range(len(PH))]


def cls(g):
    return next(((lo, hi) for lo, hi in CLASSES if g["obar"] is not None and lo <= g["obar"] < hi), None)


def main():
    out = sys.argv[1]
    data = {n: load(n) for n in ("v19", "v20")}
    L = ["Where v20 loses in Gold: %d games of v20 beside %d of v19 (docs/data/study-2026-11-17-after-v20/losses.py)." % (len(data["v20"]), len(data["v19"]))]

    L += ["", "== 1. the results"]
    for n, gs in data.items():
        races = [g for g in gs if g["race"]]
        L.append("  %s: %d games, won %d (%.1f %%): kills %d, won races %d; lost %d: deaths %d, lost races %d (within 5 HP %d, within 2 %d, equal scores as player 1 %d); "
                 "%d races, %d won; won within 5 HP %d" % (
                     n, len(gs), sum(g["won"] for g in gs), 100 * m(g["won"] for g in gs), sum(g["kill"] for g in gs), sum(g["race_won"] for g in gs),
                     sum(1 - g["won"] for g in gs), sum(g["death"] for g in gs), sum(g["race_lost"] for g in gs),
                     sum(1 for g in gs if g["race_lost"] and -g["margin"] <= 5), sum(1 for g in gs if g["race_lost"] and -g["margin"] <= 2),
                     sum(1 for g in gs if g["race_lost"] and g["margin"] == 0), len(races), sum(g["won"] for g in races),
                     sum(1 for g in races if g["won"] and g["margin"] <= 5)))
        lost = Counter(min(int(-g["margin"]), 16) for g in races if not g["won"])
        won = Counter(min(int(g["margin"]), 16) for g in races if g["won"])
        L.append("     lost races by margin (16: 16 or more): %s" % ", ".join("%d: %d" % (k, lost[k]) for k in sorted(lost)))
        L.append("     won races by margin:                   %s" % ", ".join("%d: %d" % (k, won[k]) for k in sorted(won)))

    L += ["", "== 2. HP to knights by phase (turns 0-24, 25-49, 50-99, 100-149, 150-199, 200-249), ours and theirs, and to towers"]
    for n, gs in data.items():
        races = [g for g in gs if g["race"]]
        groups = [("all games", gs), ("races won by more than 5", [g for g in races if g["margin"] > 5]), ("races won within 5", [g for g in races if g["won"] and g["margin"] <= 5]),
                  ("races lost within 5", [g for g in races if not g["won"] and -g["margin"] <= 5]), ("races lost by 6-15", [g for g in races if not g["won"] and 5 < -g["margin"] <= 15]),
                  ("races lost by more than 15", [g for g in races if not g["won"] and -g["margin"] > 15]), ("deaths", [g for g in gs if g["death"]]),
                  ("kills", [g for g in gs if g["kill"]])]
        for label, sub in groups:
            if sub:
                L.append("  %s %-26s %3d games | ours %s (sum %5.2f), towers %4.2f | theirs %s (sum %5.2f), towers %4.2f | the opponent's rating %.2f" % (
                    n, label, len(sub), fmt(avgp(sub, "kdp")), sum(avgp(sub, "kdp")), m(g["td"] for g in sub), fmt(avgp(sub, "okdp")), sum(avgp(sub, "okdp")),
                    m(g["otd"] for g in sub), m(g["rating"] for g in sub)))

    L += ["", "== 3. the opponent's first knight barracks (the turn of its BUILD) and the result"]
    for n, gs in data.items():
        for lo, hi in CLASSES:
            sub = [g for g in gs if cls(g) == (lo, hi)]
            if not sub:
                continue
            per = defaultdict(list)
            for g in sub:
                per[g["opp"] or "(boss)"].append(g)
            op = Counter(g["oopen"] for g in sub)
            L.append("  %s turns %2d-%-3s %3d games, won %3d (%4.1f %%), deaths %2d, lost races %2d (within 5 HP %2d); rating %.2f; our HP to knights on turns 0-24 %.2f, 25-49 %.2f; "
                     "dealt on turns 0-49 %.2f; first contact at turn %.1f with %.2f own towers; our first tower at turn %.1f, the second at %.1f" % (
                         n, lo, "on" if hi > 100 else str(hi - 1), len(sub), sum(g["won"] for g in sub), 100 * m(g["won"] for g in sub), sum(g["death"] for g in sub),
                         sum(g["race_lost"] for g in sub), sum(1 for g in sub if g["race_lost"] and -g["margin"] <= 5), m(g["rating"] for g in sub),
                         m(g["kdp"][0] for g in sub), m(g["kdp"][1] for g in sub), m(g["okd0_50"] for g in sub), m(g["fc"] for g in sub if g["fc"] is not None),
                         m(g["fcT"] for g in sub if g["fcT"] is not None), m(g["t1"] for g in sub if g["t1"] is not None), m(g["t2"] for g in sub if g["t2"] is not None)))
            L.append("       its openings: %s; the opponents (won/games): %s" % (
                ", ".join("%s %d" % kv for kv in op.most_common(5)),
                ", ".join("%s %d/%d" % (o, sum(g["won"] for g in x), len(x)) for o, x in sorted(per.items(), key=lambda kv: -len(kv[1]))[:10])))
        nob = [g for g in gs if g["obar"] is None]
        L.append("  %s no knight barracks: %d games, won %d" % (n, len(nob), sum(g["won"] for g in nob)))

    L += ["", "== 4. the own towers standing at the first contact"]
    for n, gs in data.items():
        for T in (0, 1, 2, 3):
            sub = [g for g in gs if g["fcT"] is not None and min(3, g["fcT"]) == T]
            if sub:
                L.append("  %s %d tower(s): %3d games, the contact at turn %.1f, HP to knights on turns 0-49 %.2f, won %.1f %%" % (
                    n, T, len(sub), m(g["fc"] for g in sub), m(g["kd0_50"] for g in sub), 100 * m(g["won"] for g in sub)))
        for lo, hi in CLASSES[:2]:
            for T in (1, 2):
                sub = [g for g in gs if cls(g) == (lo, hi) and g["fcT"] == T]
                if sub:
                    L.append("     %s the opponent's barracks on turns %d-%d, %d tower(s) at the contact: %2d games, HP to knights on turns 0-49 %.2f, won %d" % (
                        n, lo, hi - 1, T, len(sub), m(g["kd0_50"] for g in sub), sum(g["won"] for g in sub)))

    L += ["", "== 5. v20's games against a knight barracks built on turn 0 or 1 (ours and theirs: the first six buildings with their turns)"]
    for g in sorted([g for g in data["v20"] if cls(g) == (0, 2)], key=lambda g: g["gid"]):
        L.append("  %d u%d seat %d %-12s %-4s %3d:%-3d | contact t%s with %s tower(s) | our HP to knights %2d + %2d + %2d (turns 0-24, 25-49, 50 on), dealt %2d + %2d | ours %s | theirs %s" % (
            g["gid"], g["upload"], g["seat"], (g["opp"] or "boss")[:12], "won" if g["won"] else "lost", g["scores"][g["seat"]], g["scores"][1 - g["seat"]], g["fc"], g["fcT"],
            g["kdp"][0], g["kdp"][1], sum(g["kdp"][2:]), g["okd0_50"], g["okd50_250"], g["ours7"], g["theirs7"]))

    L += ["", "== 6. where the HP goes: v20's HP to knights a game by the queen's command that turn (the phases of 2)"]
    def what(r):
        if r["cmd"] == "M":
            return "MOVE"
        if r["cmd"] == "B":
            tk = r["targetKind"]
            if tk == "F":
                return "BUILD on the free site she touches" if r["touch"] == r["site"] else "a walk to a free site"
            if tk == "T":
                return "BUILD on the own tower she touches" if r["touch"] == r["site"] else "a walk to an own tower"
            return "BUILD on an own mine" if tk == "M" else "BUILD other"
        return r["cmd"]
    gs = data["v20"]
    for label, sub in (("all 295 games", gs), ("the close races", [g for g in gs if g["race"] and abs(g["margin"]) <= 5])):
        L.append("  %s (%d):" % (label, len(sub)))
        for a, b in PH:
            tot, cov = Counter(), Counter()
            for g in sub:
                for r in g["ts"][a:b]:
                    kd = A.fnum(r["kd"])
                    if kd > 0:
                        tot[what(r)] += kd
                        cov[min(4, int(A.fnum(r["towersCov"])))] += kd
            n = float(len(sub))
            L.append("     turns %3d-%3d: %5.2f HP: %s | by the own towers covering her: %s" % (
                a, b - 1, sum(tot.values()) / n, "; ".join("%s %.2f" % (k, v / n) for k, v in tot.most_common(4)),
                "; ".join("%d: %.2f" % (k, cov[k] / n) for k in sorted(cov))))

    L += ["", "== 7. HP to enemy towers"]
    for n, gs in data.items():
        hit = sorted([g for g in gs if g["td"] > 0], key=lambda g: -g["td"])
        races = [g for g in hit if g["race"]]
        L.append("  %s: %d games, %.0f HP; in races %d games, %.0f HP, %d of them lost, %d lost by no more than the towers took" % (
            n, len(hit), sum(g["td"] for g in hit), len(races), sum(g["td"] for g in races), sum(1 for g in races if not g["won"]),
            sum(1 for g in races if not g["won"] and -g["margin"] <= g["td"])))
        for g in hit[:6]:
            tds = [int(r["t"]) for r in g["ts"] if A.fnum(r["td"]) > 0]
            L.append("     %d u%d against %-16s %3.0f HP on %2d turns (turns %d-%d), %s %d:%d" % (
                g["gid"], g["upload"], g["opp"], g["td"], len(tds), tds[0], tds[-1], "won" if g["won"] else "lost", g["scores"][g["seat"]], g["scores"][1 - g["seat"]]))

    L += ["", "== 8. the races by seat (CG ranks an equal score for player 0)"]
    for n, gs in data.items():
        for seat in (0, 1):
            s = [g for g in gs if g["race"] and g["seat"] == seat]
            L.append("  %s as player %d: %d races, %d won (%.1f %%); equal scores %d; lost by 1 or 2 HP %d; won by 1 or 2 HP %d" % (
                n, seat, len(s), sum(g["won"] for g in s), 100 * m(g["won"] for g in s), sum(1 for g in s if g["margin"] == 0),
                sum(1 for g in s if not g["won"] and 1 <= -g["margin"] <= 2), sum(1 for g in s if g["won"] and 1 <= g["margin"] <= 2)))

    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
