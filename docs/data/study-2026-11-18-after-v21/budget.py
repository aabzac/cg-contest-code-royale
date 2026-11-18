"""The queen's turns and the economy: the top of Legend (the corpus of 2026-10-28, both seats) beside v21 in Gold and
v21's opponents there, from the study probe's turns.csv.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-18-after-v21/budget.py LEGEND_PROBE V21_PROBE OUT.txt

A side is one game and seat. The turns of a phase by what the queen's command does: "do X/K" a BUILD of X on the site
she touches (K: F a free site, T an own tower, M an own mine: a top-up or an upgrade), "walk X/K" a BUILD of a site she
does not touch yet, MOVE, WAIT; means over the sides that reach the phase's end. The state at a turn: own towers, mines,
knight barracks (the probe's B counts every barracks), income, gold, the towers' summed HP and the queen's HP; means
over the sides that reach the turn. The mines and the towers in the order a side builds them: the turn of the BUILD
(quartiles over the sides that build that many) and, for a mine, where it stands (the probe's "built" event).
"""
import csv
import sys
from collections import Counter, defaultdict


def fnum(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0.0


def load(probe, us=None):
    turns = defaultdict(list)
    with open(probe + "/turns.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if us is None or r["us"] == us:
                turns[(r["gid"], r["seat"])].append(r)
    return {k: sorted(v, key=lambda r: int(r["t"])) for k, v in turns.items()}


def cat(r):
    if r["cmd"] == "B":
        return ("do " if r["touch"] == r["site"] else "walk ") + r["what"][:4] + "/" + r["targetKind"]
    return {"M": "MOVE", "W": "WAIT"}.get(r["cmd"], r["cmd"])


def table(name, sides, a, b):
    c, n = Counter(), 0
    for ts in sides.values():
        if len(ts) < b:
            continue
        n += 1
        for r in ts[a:b]:
            c[cat(r)] += 1
    return "  %-16s %3d sides: " % (name, n) + "; ".join("%s %.1f" % (k, v / n) for k, v in c.most_common(10))


def state(name, sides, t):
    xs = [ts[t] for ts in sides.values() if len(ts) > t]

    def m(k):
        return sum(fnum(r[k]) for r in xs) / len(xs)
    return "  %-16s %3d sides: towers %.2f, mines %.2f, barracks %.2f, income %.2f, gold %.0f, the towers' HP %.0f (%.0f a tower), the queen's HP %.1f" % (
        name, len(xs), m("T"), m("M"), m("B"), m("income"), m("gold"), m("thpSum"), m("thpSum") / max(0.01, m("T")), m("hp"))


def quart(xs):
    xs = sorted(xs)
    return "%.0f / %.0f / %.0f" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4]) if xs else "-"


def built(probe, us=None):
    """side -> its events in turn order (every side of turns.csv, also one with no event)."""
    sides, ev = set(), defaultdict(list)
    with open(probe + "/turns.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if (us is None or r["us"] == us) and r["t"] == "0":
                sides.add((r["gid"], r["seat"]))
    with open(probe + "/events.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if us is None or r["us"] == us:
                ev[(r["gid"], r["seat"])].append(r)
    return {k: sorted(ev.get(k, []), key=lambda r: int(r["t"])) for k in sides}


def order(name, sides):
    L = ["  %s, %d sides" % (name, len(sides))]
    for kind, count in (("MINE", 5), ("TOWER", 4)):
        per = {k: [e for e in v if e["event"] == "built" and e["kind"] == kind] for k, v in sides.items()}
        for i in range(count):
            xs = [b[i] for b in per.values() if len(b) > i]
            extra = ""
            if kind == "MINE":
                extra = "; %.0f from home, under an own tower's cover %.0f %%, an enemy knight within 500 of the queen %.0f %%" % (
                    sum(fnum(e["homeDist"]) for e in xs) / len(xs), 100.0 * sum(fnum(e["covered"]) for e in xs) / len(xs),
                    100.0 * sum(1 for e in xs if fnum(e["k500"]) > 0) / len(xs))
            L.append("    %s %d: built by %3d sides on turn %s%s" % (kind.lower(), i + 1, len(xs), quart([int(e["t"]) for e in xs]), extra))
    lost = Counter(e["cause"] for v in sides.values() for e in v if e["event"] == "lost" and e["kind"] == "MINE")
    L.append("    mines built a side %.2f; lost a side: %s" % (
        sum(sum(1 for e in v if e["event"] == "built" and e["kind"] == "MINE") for v in sides.values()) / len(sides),
        ", ".join("%s %.2f" % (k, v / len(sides)) for k, v in lost.most_common())))
    return L


def main():
    leg = load(sys.argv[1])
    our = load(sys.argv[2], "1")
    opp = load(sys.argv[2], "0")
    L = ["The queen's turns and the economy (docs/data/study-2026-11-18-after-v21/budget.py): the top of Legend, v21 in Gold, v21's opponents."]
    for a, b in ((0, 25), (25, 50), (50, 100), (100, 150)):
        L += ["", "== the queen's turns %d-%d" % (a, b - 1), table("Legend top", leg, a, b), table("v21 in Gold", our, a, b), table("v21's opponents", opp, a, b)]
    for t in (25, 50, 75, 100, 150):
        L += ["", "== the state at turn %d" % t, state("Legend top", leg, t), state("v21 in Gold", our, t), state("v21's opponents", opp, t)]
    L += ["", "== the mines and the towers in the order they are built (the turn of the BUILD as quartiles)"]
    L += order("Legend top", built(sys.argv[1])) + order("v21 in Gold", built(sys.argv[2], "1")) + order("v21's opponents", built(sys.argv[2], "0"))
    open(sys.argv[3], "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("wrote", sys.argv[3])


if __name__ == "__main__":
    main()
