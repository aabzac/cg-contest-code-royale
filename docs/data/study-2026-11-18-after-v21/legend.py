"""What the top of Legend trains: the 88 games of the Legend corpus of 2026-10-28 (replays/cg/legend-top, manifest
docs/data/replays-legend-top-2026-10-28.json) through the study probe, both seats of every game.

Usage (from the repository root of the worktree; the probe's files under PROBE as probe-legend.sh leaves them):
  python -B -I docs/data/study-2026-11-18-after-v21/legend.py PROBE OUT.txt

A side is one game and seat (176 sides). For each side: its barracks by kind and the turn each was built, its releases
by kind (a wave row: K knights, A archers, G giants; one row a barracks training), its towers, mines and income at
turns 50, 100 and 150, and beside it the other side's giants. Definitions:
- the archers' answer: the side's first archer barracks and first archer release against the other side's first giant
  barracks and first giant release (turns; negative: before);
- archers a giant: the side's archer releases over the other side's giant releases, in games where the other side
  trained giants.
"""
import csv
import os
import sys
from collections import Counter, defaultdict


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
        return "-"
    return "%.0f / %.0f / %.0f (n %d)" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4], len(xs))


def main():
    probe, out = sys.argv[1], sys.argv[2]
    turns, events, waves = defaultdict(list), defaultdict(list), defaultdict(list)
    for name, store in (("turns", turns), ("events", events), ("waves", waves)):
        with open(os.path.join(probe, name + ".csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                store[(r["gid"], r["seat"])].append(r)
    gids = sorted({g for g, _ in turns})
    sides = []
    for g in gids:
        for seat in ("0", "1"):
            ts = sorted(turns[(g, seat)], key=lambda r: int(r["t"]))
            ev = sorted(events[(g, seat)], key=lambda r: int(r["t"]))
            wv = sorted(waves[(g, seat)], key=lambda r: int(r["t"]))
            s = {"gid": g, "seat": seat, "ts": ts, "turns": len(ts)}
            for kind, key in (("BARRACKS-K", "kbar"), ("BARRACKS-A", "abar"), ("BARRACKS-G", "gbar"), ("TOWER", "tow"), ("MINE", "mine")):
                s[key] = [int(e["t"]) for e in ev if e["event"] == "built" and e["kind"] == kind]
            for typ, key in (("K", "krel"), ("A", "arel"), ("G", "grel")):
                s[key] = [int(w["t"]) for w in wv if w["type"] == typ for _ in range(int(w["barracks"]))]
            s["tlost_g"] = sum(1 for e in ev if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant")
            for t in (50, 100, 150):
                s["T%d" % t] = fnum(ts[t]["T"]) if t < len(ts) else None
                s["M%d" % t] = fnum(ts[t]["M"]) if t < len(ts) else None
                s["inc%d" % t] = fnum(ts[t]["income"]) if t < len(ts) else None
            s["hpEnd"] = fnum(ts[-1]["hpAfter"])
            s["kd"] = sum(fnum(r["kd"]) for r in ts)
            sides.append(s)
    by = {(s["gid"], s["seat"]): s for s in sides}
    for s in sides:
        s["o"] = by[(s["gid"], "1" if s["seat"] == "0" else "0")]
    n = len(sides)
    L = ["What the top of Legend trains (docs/data/study-2026-11-18-after-v21/legend.py): %d games, %d sides; game length %s turns." % (
        len(gids), n, quart(s["turns"] for s in sides if s["seat"] == "0"))]

    L += ["", "== 1. the barracks and the releases of a side"]
    for key, name in (("kbar", "a knight barracks"), ("abar", "an archer barracks"), ("gbar", "a giant barracks")):
        have = [s for s in sides if s[key]]
        L.append("  %-18s in %3d of %d sides (%.0f %%); the first built on turn %s; %.2f of them a side that builds one" % (
            name, len(have), n, 100.0 * len(have) / n, quart(s[key][0] for s in have), mean(len(s[key]) for s in have)))
    for key, name in (("krel", "knight releases"), ("arel", "archer releases"), ("grel", "giant releases")):
        have = [s for s in sides if s[key]]
        L.append("  %-18s %.2f a side (%.2f a side that has any, %d sides); the first on turn %s; the last on turn %s" % (
            name, mean(len(s[key]) for s in sides), mean(len(s[key]) for s in have), len(have), quart(s[key][0] for s in have), quart(s[key][-1] for s in have)))
    L.append("  gold spent on creeps a side: knights %.0f, archers %.0f, giants %.0f" % (
        mean(80 * len(s["krel"]) for s in sides), mean(100 * len(s["arel"]) for s in sides), mean(140 * len(s["grel"]) for s in sides)))
    L.append("  towers at turn 50 %.2f, 100 %.2f, 150 %.2f; mines %.2f, %.2f, %.2f; income %.1f, %.1f, %.1f; towers built a side %.1f; lost to giants %.2f" % (
        mean(s["T50"] for s in sides), mean(s["T100"] for s in sides), mean(s["T150"] for s in sides), mean(s["M50"] for s in sides), mean(s["M100"] for s in sides),
        mean(s["M150"] for s in sides), mean(s["inc50"] for s in sides), mean(s["inc100"] for s in sides), mean(s["inc150"] for s in sides), mean(len(s["tow"]) for s in sides),
        mean(s["tlost_g"] for s in sides)))
    L.append("  the first three buildings: " + ", ".join("%s %d" % kv for kv in Counter(
        "/".join(k for _, k in sorted([(t, "K") for t in s["kbar"]] + [(t, "A") for t in s["abar"]] + [(t, "G") for t in s["gbar"]] + [(t, "T") for t in s["tow"]] + [(t, "M") for t in s["mine"]])[:3])
        for s in sides).most_common(8)))

    L += ["", "== 2. the archers' answer to the other side's giants"]
    vs = [s for s in sides if s["o"]["gbar"]]
    L.append("  the other side builds a giant barracks in %d of %d sides; the side builds an archer barracks in %d of them (%.0f %%), trains archers in %d" % (
        len(vs), n, sum(1 for s in vs if s["abar"]), 100.0 * sum(1 for s in vs if s["abar"]) / max(1, len(vs)), sum(1 for s in vs if s["arel"])))
    no = [s for s in sides if not s["o"]["gbar"]]
    L.append("  without an enemy giant barracks (%d sides): an archer barracks in %d, archers trained in %d" % (len(no), sum(1 for s in no if s["abar"]), sum(1 for s in no if s["arel"])))
    both = [s for s in vs if s["abar"]]
    L.append("  the archer barracks less the enemy's giant barracks, turns: %s; built before it in %d of %d" % (
        quart(s["abar"][0] - s["o"]["gbar"][0] for s in both), sum(1 for s in both if s["abar"][0] < s["o"]["gbar"][0]), len(both)))
    rel = [s for s in vs if s["arel"] and s["o"]["grel"]]
    L.append("  the first archer release less the enemy's first giant release (training starts), turns: %s; before it in %d of %d" % (
        quart(s["arel"][0] - s["o"]["grel"][0] for s in rel), sum(1 for s in rel if s["arel"][0] < s["o"]["grel"][0]), len(rel)))
    L.append("  archer releases a giant release of the other side: %.2f (%d archer releases against %d giants in %d sides); by the enemy's giants: %s" % (
        sum(len(s["arel"]) for s in vs) / max(1, sum(len(s["o"]["grel"]) for s in vs)), sum(len(s["arel"]) for s in vs), sum(len(s["o"]["grel"]) for s in vs), len(vs),
        "; ".join("%s giants: %.2f archer releases (%d sides)" % (k, mean(len(s["arel"]) for s in vs if (len(s["o"]["grel"]) if len(s["o"]["grel"]) < 6 else 6) == k),
                                                               sum(1 for s in vs if (len(s["o"]["grel"]) if len(s["o"]["grel"]) < 6 else 6) == k)) for k in range(0, 7))))
    # each archer release: how long since the enemy's latest giant release started
    lags = []
    for s in vs:
        for a in s["arel"]:
            prev = [g for g in s["o"]["grel"] if g <= a + 10]
            lags.append(a - prev[-1] if prev else None)
    L.append("  an archer release comes %s turns after the start of the enemy's latest giant training (of those within 10 turns ahead of it); with no giant before it: %d of %d" % (
        quart(lags), sum(1 for x in lags if x is None), len(lags)))
    L.append("  towers lost to giants a side facing giants: %.2f; per enemy giant %.2f" % (
        mean(s["tlost_g"] for s in vs), sum(s["tlost_g"] for s in vs) / max(1, sum(len(s["o"]["grel"]) for s in vs))))
    for lo, hi in ((0, 0), (1, 2), (3, 99)):
        xs = [s for s in vs if s["o"]["grel"] and lo <= len(s["arel"]) <= hi]
        if xs:
            L.append("    archer releases %s: %3d sides; enemy giants %.2f; towers lost to giants %.2f a side, %.2f a giant; won %.0f %%" % (
                "%d" % lo if lo == hi else "%d-%d" % (lo, hi) if hi < 99 else "%d or more" % lo, len(xs), mean(len(s["o"]["grel"]) for s in xs), mean(s["tlost_g"] for s in xs),
                sum(s["tlost_g"] for s in xs) / max(1, sum(len(s["o"]["grel"]) for s in xs)), 100 * mean(1.0 if s["hpEnd"] > s["o"]["hpEnd"] else 0.5 if s["hpEnd"] == s["o"]["hpEnd"] else 0.0 for s in xs)))

    L += ["", "== 3. the giants of a side"]
    gs = [s for s in sides if s["grel"]]
    L.append("  %d sides train giants: %.2f a side; the giant barracks on turn %s; the enemy's towers when it is built %.2f; at the first release %.2f" % (
        len(gs), mean(len(s["grel"]) for s in gs), quart(s["gbar"][0] for s in gs if s["gbar"]),
        mean(fnum(s["o"]["ts"][min(s["gbar"][0], len(s["o"]["ts"]) - 1)]["T"]) for s in gs if s["gbar"]), mean(fnum(s["o"]["ts"][min(s["grel"][0], len(s["o"]["ts"]) - 1)]["T"]) for s in gs)))
    L.append("  towers the other side loses to them: %.2f a side, %.2f a giant" % (mean(s["o"]["tlost_g"] for s in gs), sum(s["o"]["tlost_g"] for s in gs) / max(1, sum(len(s["grel"]) for s in gs))))

    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
