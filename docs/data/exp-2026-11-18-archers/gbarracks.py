"""The enemy giant barracks in the play's Gold games: how often it trains no giant, and how long the first giant takes.

The play's games are v21's 371 and the 266 of v20 the rule of the early barracks would not change (the study of
2026-11-18, docs/data/study-2026-11-18-after-v21/losses.py, whose loader this script uses). An opponent's "built
BARRACKS-G" event is its giant barracks; a wave row of type G is the start of a giant's training.

Usage (from the repository root of the worktree, with the probes of the study in place):
  python -B -I docs/data/exp-2026-11-18-archers/gbarracks.py OUT.txt
"""
import csv
import importlib.util
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
_spec = importlib.util.spec_from_file_location("after_v21_losses", os.path.join(ROOT, "docs", "data", "study-2026-11-18-after-v21", "losses.py"))
Lz = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(Lz)
R, A = Lz.R, Lz.A


def opp_rows(ver):
    probe = A.VERSIONS[ver]["probe"]
    waves, events = defaultdict(list), defaultdict(list)
    for name, store in (("waves", waves), ("events", events)):
        with open(os.path.join(probe, name + ".csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["us"] == "0":
                    store[r["gid"]].append(r)
    return waves, events


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def main():
    out = sys.argv[1]
    v20 = Lz.enrich(R.load("v20"))
    v21 = Lz.enrich(R.load("v21"))
    changed, _ = R.changed_for_v20()
    n, bars, idle, delays, rebuilt = 0, [], [], [], 0
    for ver, gs in (("v21", v21), ("v20", [g for g in v20 if g["gid"] not in changed])):
        waves, events = opp_rows(ver)
        for g in gs:
            n += 1
            b = sorted(int(e["t"]) for e in events.get(str(g["gid"]), []) if e["event"] == "built" and e["kind"] == "BARRACKS-G")
            gi = sorted(int(w["t"]) for w in waves.get(str(g["gid"]), []) if w["type"] == "G")
            if not b:
                continue
            bars.append(b[0])
            rebuilt += len(b) > 1
            if gi:
                delays.append(gi[0] - b[0])
            else:
                idle.append((ver, g["gid"], g.get("opp"), b[0], int(g.get("turns") or 0), g.get("won")))
    L = ["The enemy giant barracks in the play's Gold games (docs/data/exp-2026-11-18-archers/gbarracks.py): %d games, a giant barracks built in %d (more than once in %d)." % (
        n, len(bars), rebuilt), ""]
    L.append("== 1. a giant barracks that trains no giant: %d of the %d games with one (%.1f %%; %.1f %% of all games); won %d" % (
        len(idle), len(bars), 100.0 * len(idle) / len(bars), 100.0 * len(idle) / n, sum(1 for x in idle if x[5] == 1.0)))
    L.append("  by opponent: " + ", ".join("%s %d" % kv for kv in Counter(x[2] for x in idle).most_common()))
    L.append("  the barracks stands to the game's end for: " + ", ".join("%d" % (x[4] - x[3]) for x in sorted(idle, key=lambda x: x[3] - x[4])) + " turns")
    L.append("  150 turns or more: %d games; under 30 turns: %d" % (sum(1 for x in idle if x[4] - x[3] >= 150), sum(1 for x in idle if x[4] - x[3] < 30)))
    L += ["", "== 2. from the giant barracks to the start of the first giant's training (%d games)" % len(delays)]
    L.append("  min %d, 10 %% %d, quartiles %d / %d / %d, 90 %% %d, 95 %% %d, max %d" % (
        min(delays), q(delays, .1), q(delays, .25), q(delays, .5), q(delays, .75), q(delays, .9), q(delays, .95), max(delays)))
    for lim in (20, 30, 40, 50, 60):
        late = sorted(x for x in delays if x > lim)
        L.append("  later than %d turns: %d (%.1f %%)%s" % (lim, len(late), 100.0 * len(late) / len(delays), ": " + ", ".join(map(str, late)) if len(late) <= 14 else ""))
    L += ["", "== 3. the turn the giant barracks is built"]
    L.append("  min %d, 5 %% %d, 10 %% %d, quartiles %d / %d / %d; before turn 50 in %d games, before 40 in %d" % (
        min(bars), q(bars, .05), q(bars, .1), q(bars, .25), q(bars, .5), q(bars, .75), sum(1 for x in bars if x < 50), sum(1 for x in bars if x < 40)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
