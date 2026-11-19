"""The critic's re-computation of the economy report's key numbers from the study probe's rows (not the analyst's
Python rebuild of the sites): mines and income at turn 100 by class; the booming class's deaths against its other
games (our gold and theirs by turn 100, releases, towers); the exhausted mines and their replacements.

Usage (from the worktree's root): python -B -I docs/data/study-2026-11-19-after-v22/agents/critic/check_econ.py OUT.txt

Classes as inventory.py: a giant barracks; no giant barracks and a booming opponent; neither. Gold by turn 100: the
probe's income summed over rows 0-99 (gold mined). Intervals: Welch's 1.96 x SE of the difference.
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("critic_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
mean, mci, f, quart = C.mean, C.mci, C.f, C.quart


def welch(a, b):
    a = [x for x in a if x is not None]
    b = [x for x in b if x is not None]
    ma, mb = mean(a), mean(b)
    va = sum((x - ma) ** 2 for x in a) / (len(a) - 1)
    vb = sum((x - mb) ** 2 for x in b) / (len(b) - 1)
    return ma, mb, ma - mb, 1.96 * math.sqrt(va / len(a) + vb / len(b))


def at(rows, t, key):
    return f(rows[t][key]) if t < len(rows) else None


def main():
    out = sys.argv[1]
    S = C.sets()
    play = S["play"]
    cls = {"giant barracks": [g for g in play if g["hasgb"]], "booming": [g for g in play if not g["hasgb"] and g["boom"]],
           "neither": [g for g in play if not g["hasgb"] and not g["boom"]]}
    L = ["The critic's check of the economy report (check_econ.py)", ""]
    L.append("== E1. mines / income at turn 100 (the state before the turn), ours against theirs, by class (games reaching turn 100)")
    for k, gs in cls.items():
        r = [g for g in gs if len(g["ts"]) > 100 and len(g["op"]) > 100]
        L.append("  %-15s %3d games: ours %.2f / %.2f, theirs %.2f / %.2f" % (
            k, len(r), mean(at(g["ts"], 100, "M") for g in r), mean(at(g["ts"], 100, "income") for g in r),
            mean(at(g["op"], 100, "M") for g in r), mean(at(g["op"], 100, "income") for g in r)))
    L.append("  gold mined a game: ours %.0f, theirs %.0f" % (mean(g["gold"] for g in play), mean(g["ogold"] for g in play)))
    L.append("")
    L.append("== E2. deaths against the other games of the class: our gold by turn 100, theirs, releases before 100, own towers at 100 (Welch)")
    for k in ("booming", "giant barracks"):
        gs = cls[k]
        d = [g for g in gs if g["death"]]
        o = [g for g in gs if not g["death"]]
        L.append("  %s: %d deaths of %d" % (k, len(d), len(gs)))
        for name, fn in (("our gold by 100", lambda g: sum(f(r["income"]) for r in g["ts"][:100])),
                         ("their gold by 100", lambda g: sum(f(r["income"]) for r in g["op"][:100])),
                         ("our releases before 100", lambda g: g["rel0_50"] + g["rel50_100"]),
                         ("their releases before 100", lambda g: g["orel0_50"] + g["orel50_100"]),
                         ("own towers at 100", lambda g: g["T100"]), ("our income at 50", lambda g: g["inc50"])):
            ma, mb, df, h = welch([fn(g) for g in d], [fn(g) for g in o])
            L.append("    %-26s deaths %.2f, others %.2f, difference %+.2f +- %.2f" % (name, ma, mb, df, h))
    L.append("")
    L.append("== E3. our mines that ran dry (the probe's 'lost MINE exhausted') and the next own mine built after it")
    n = rep = 0
    delays, never_late = [], 0
    for g in play:
        built = sorted(int(e["t"]) for e in g["ev"] if e["event"] == "built" and e["kind"] == "MINE")
        for e in g["ev"]:
            if e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "exhausted":
                n += 1
                t = int(e["t"])
                nxt = next((b for b in built if b > t), None)
                if nxt is not None:
                    rep += 1
                    delays.append(nxt - t)
                elif g["turns"] - t < 30:
                    never_late += 1
    L.append("  %d ran dry; followed by a later own mine %d (%.0f %%) after %s turns; none after %d (%.0f %%), of them %d within 30 turns of the game's end" % (
        n, rep, 100.0 * rep / n, quart(delays), n - rep, 100.0 * (n - rep) / n, never_late))
    both, d1, d2 = 0, [], []
    for g in play:
        ex = sorted(int(e["t"]) for e in g["ev"] if e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "exhausted")
        first2 = sorted(int(e["site"]) for e in g["ev"] if e["event"] == "built" and e["kind"] == "MINE")[:0]
        if len(ex) >= 2:
            both += 1
            d1.append(ex[0])
            d2.append(ex[1])
    L.append("  games with two or more exhaustions: %d; the first on %s, the second on %s" % (both, quart(d1), quart(d2)))
    L.append("  our income at 125 %.2f, at 100 %.2f, at 150 %.2f (games reaching the turn)" % (
        mean(at(g["ts"], 125, "income") for g in play), mean(at(g["ts"], 100, "income") for g in play), mean(at(g["ts"], 150, "income") for g in play)))
    C.write(out, L)


if __name__ == "__main__":
    main()
