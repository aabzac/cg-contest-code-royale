"""The critic's re-computation of the archers report's key numbers, from the study probe's rows alone (not the analyst's
viewer-frame tracks): giants a giant game and the interval between trainings; the first giant's towers by the start of
our first archers; the on-time and late classes against the same opponents' earlier games; our knight releases and
the opponent's income in the 30 turns from the first giant's training.

Usage (from the worktree's root): python -B -I docs/data/study-2026-11-19-after-v22/agents/critic/check_archers.py OUT.txt

Definitions (independent of the analyst's tracks.py):
- a giant: one row of the opponent's giant waves (g["grel"], weighted by barracks); a giant game: a game with one.
- the first giant's towers: our "lost TOWER" events with cause "giant" from its training s to the second training + 10
  (the second giant's emergence), or to the end; an approximation of the analyst's position-based credit.
- the first archers: our first archer wave row (g["arel"][0]); its start relative to s: arel[0] - s.
- on time: arel[0] - s <= 5; late: later or never (the analyst's split).
- reference: the earlier play's giant-barracks games (v21's and v20's) against the same opponent, each opponent weighted
  by its v22 games; opponents with no such game left out of both sides (the analyst's rule).
"""
import importlib.util
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("critic_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
mean, mci, boot, quart, f = C.mean, C.mci, C.boot, C.quart, C.f


def towers_lost_giant(g, a, b):
    return sum(1 for e in g["ev"] if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant" and a <= int(e["t"]) < b)


def first_giant_towers(g):
    if not g["grel"]:
        return None
    s = g["grel"][0]
    end = g["grel"][1] + 10 if len(g["grel"]) > 1 else 10 ** 6
    return towers_lost_giant(g, s, end)


def later_towers(g):
    if not g["grel"]:
        return None
    if len(g["grel"]) < 2:
        return 0
    return towers_lost_giant(g, g["grel"][1] + 10, 10 ** 6)


def ref_diff(sub, by_opp, fn, rnd, n=2000):
    """v22 less the reference (each opponent's earlier mean, weighted by v22's games), bootstrap over v22's games and each opponent's games."""
    def d(vs, refs):
        pr = []
        for g in vs:
            if not refs.get(g["opp"]):
                continue
            a, b = fn(g), mean(fn(x) for x in refs[g["opp"]])
            if a is not None and b == b:
                pr.append((a, b))
        a, b = mean(x for x, y in pr), mean(y for x, y in pr)
        return a - b, a, b, len(pr)
    d0 = d(sub, by_opp)
    ds = []
    for _ in range(n):
        vs = [sub[rnd.randrange(len(sub))] for _ in sub]
        refs = {o: [p[rnd.randrange(len(p))] for _ in p] for o, p in by_opp.items()}
        ds.append(d(vs, refs)[0])
    ds.sort()
    return d0, ds[int(0.025 * n)], ds[int(0.975 * n) - 1]


def main():
    out = sys.argv[1]
    S = C.sets()
    v22gb, playgb = S["v22gb"], S["playgb"]
    L = ["The critic's check of the archers report (docs/data/study-2026-11-19-after-v22/agents/critic/check_archers.py)", ""]
    pg = [g for g in playgb if g["grel"]]
    vg = [g for g in v22gb if g["grel"]]
    L.append("== A1. giant games: the earlier play %d of %d giant-barracks games, v22 %d of %d" % (len(pg), len(playgb), len(vg), len(v22gb)))
    fn = lambda gs: mean(len(g["grel"]) for g in gs)
    d = boot(pg, vg, fn)
    L.append("  giants a giant game: play %.2f, v22 %.2f, difference %+.2f (%+.2f..%+.2f)" % (fn(pg), fn(vg), d[0], d[1], d[2]))
    L.append("  game length (turns) of giant games: play %.1f, v22 %.1f; the first giant's training turn: play %s, v22 %s" % (
        mean(g["turns"] for g in pg), mean(g["turns"] for g in vg), quart(g["grel"][0] for g in pg), quart(g["grel"][0] for g in vg)))
    # later trainings per 100 turns from the first training (exposure-adjusted)
    def rate(gs):
        n = sum(len(g["grel"]) - 1 for g in gs)
        t = sum(max(1.0, g["turns"] - g["grel"][0]) for g in gs)
        return 100.0 * n / t
    d = boot(pg, vg, rate)
    L.append("  later trainings per 100 turns after the first: play %.2f, v22 %.2f, difference %+.2f (%+.2f..%+.2f)" % (rate(pg), rate(vg), d[0], d[1], d[2]))
    iv = lambda gs: [b - a for g in gs for a, b in zip(g["grel"], g["grel"][1:])]
    ivm = lambda gs: mean(iv(gs))
    d = boot(pg, vg, ivm)
    L.append("  interval between trainings: play %.1f (%d pairs), v22 %.1f (%d pairs), difference %+.1f (%+.1f..%+.1f)" % (
        ivm(pg), len(iv(pg)), ivm(vg), len(iv(vg)), d[0], d[1], d[2]))
    L.append("")
    L.append("== A2. the first giant's towers by our first archers' start (arel[0] - s); towers by the probe's 'lost TOWER giant' events up to the second giant's emergence")
    bins = [(None, None, "none"), (0, 2, "0-2"), (3, 5, "3-5"), (6, 10, "6-10"), (11, 15, "11-15"), (16, 999, "16+")]
    for lo, hi, lab in bins:
        if lo is None:
            sub = [g for g in vg if not g["arel"]]
        else:
            sub = [g for g in vg if g["arel"] and lo <= g["arel"][0] - g["grel"][0] <= hi]
        if sub:
            L.append("  %-5s %3d first giants: towers %s; won %.2f" % (lab, len(sub), mci([float(first_giant_towers(g)) for g in sub]), mean(g["won"] for g in sub)))
    L.append("  the play's first giants: %3d, towers %s" % (len(pg), mci([float(first_giant_towers(g)) for g in pg])))
    neg = [g for g in vg if g["arel"] and g["arel"][0] < g["grel"][0]]
    L.append("  v22 games whose first archers came before the first giant's training: %d" % len(neg))
    L.append("")
    # classes
    by_opp = defaultdict(list)
    for g in playgb:
        by_opp[g["opp"]].append(g)
    ontime = [g for g in vg if g["arel"] and g["arel"][0] - g["grel"][0] <= 5]
    late = [g for g in vg if not (g["arel"] and g["arel"][0] - g["grel"][0] <= 5)]
    rnd = random.Random(7)
    L.append("== A3. on time (first archers within 5 turns of s) %d games, late %d; v22 less the same opponents' earlier giant-barracks games" % (len(ontime), len(late)))
    for lab, sub in (("on time", ontime), ("late", late)):
        for name, fn1 in (("won", lambda g: g["won"]), ("deaths", lambda g: g["death"]), ("first giant's towers", first_giant_towers),
                          ("later giants' towers", later_towers), ("giants", lambda g: g["ngi"]),
                          ("our knight releases", lambda g: g["rel"])):
            d0, lo, hi = ref_diff(sub, by_opp, fn1, rnd)
            L.append("  %-8s %-22s v22 %.2f, reference %.2f, difference %+.2f (%+.2f..%+.2f) on %d games" % (lab, name, d0[1], d0[2], d0[0], lo, hi, d0[3]))
        no_ref = [g for g in sub if not by_opp.get(g["opp"])]
        L.append("  %-8s games with no reference (left out): %d; opponents: %s" % (lab, len(no_ref), sorted(set(g["opp"] or "(boss)" for g in no_ref))))
    # the two classes against each other, each less its reference
    def dd(a_, b_):
        def fnd(vs):
            x = [g["won"] - mean(y["won"] for y in by_opp[g["opp"]]) for g in vs if by_opp.get(g["opp"])]
            return mean(x)
        return boot(a_, b_, fnd)
    d = dd(ontime, late)
    L.append("  late less on time, each game less its opponent's earlier rate: %+.2f (%+.2f..%+.2f) (bootstrap over v22's games only)" % d)
    L.append("  raw won: on time %.2f (%d), late %.2f (%d); by opponent on time %s; late %s" % (
        mean(g["won"] for g in ontime), len(ontime), mean(g["won"] for g in late), len(late),
        dict(sorted(((o, sum(1 for g in ontime if g["opp"] == o)) for o in set(g["opp"] for g in ontime)), key=lambda kv: -kv[1])),
        dict(sorted(((o, sum(1 for g in late if g["opp"] == o)) for o in set(g["opp"] for g in late)), key=lambda kv: -kv[1]))))
    L.append("  reference games per opponent (earlier giant-barracks games): %s" % dict(sorted(((o or "(boss)", len(v)) for o, v in by_opp.items()), key=lambda kv: -kv[1])[:14]))
    L.append("")
    L.append("== A4. the 30 turns from the first giant's training s: our knight releases in s..s+29, the opponent's income at s and s+30")
    for lab, gs in (("play", pg), ("v22", vg)):
        rel = [float(sum(int(w["barracks"]) for w in g["wv"] if w["type"] == "K" and g["grel"][0] <= int(w["t"]) < g["grel"][0] + 30)) for g in gs]
        inc = [(f(g["op"][g["grel"][0]]["income"]), f(g["op"][g["grel"][0] + 30]["income"])) for g in gs if g["grel"][0] + 30 < len(g["op"])]
        L.append("  %-5s %3d games: releases %s; their income %.2f -> %.2f (%+.2f; %d games), change %s" % (
            lab, len(gs), mci(rel), mean(a for a, b in inc), mean(b for a, b in inc), mean(b - a for a, b in inc), len(inc), mci([b - a for a, b in inc])))
    fn2 = lambda gs: mean(f(g["op"][g["grel"][0] + 30]["income"]) - f(g["op"][g["grel"][0]]["income"]) for g in gs if g["grel"][0] + 30 < len(g["op"]))
    d = boot(pg, vg, fn2)
    L.append("  income change v22 less play: %+.2f (%+.2f..%+.2f)" % d)
    C.write(out, L)


if __name__ == "__main__":
    main()
