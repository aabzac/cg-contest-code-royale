"""The enemy towers' fire on our queen in the local probe games already traced (the study probe in local mode, 200 maps, both
seats), classed from the probe's columns alone (no board): which local opponents reproduce the arena's stands in range.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/tower-fire/local.py OUT.txt

Classes of a fire turn (td > 0), from turns.csv: standing (BUILD TOWER on the own tower she touches) with no knight within 250
and none within 500 (the idle tower's stand), with one within 500 (LADDER_CLEAR's hold), with one within 250 (the flight or the
touch rule under threat); the tower's HP 700 or more (a top-up worth nothing) or below; not standing (a walk or a build).
games.csv gives the results (won, the final scores): a lost game whose margin is below the towers' HP is counted as in fire.py.
"""
import csv
import os
import sys
from collections import Counter, defaultdict

RUNS = [
    ("replays/bench/study-2026-11-18-after-v21/probe/v21-g1", "v21 vs gboom (rival1?TOWERS=2,INCOME=15,GIANT_TURN=50)"),
    ("replays/bench/study-2026-11-18-after-v21/probe/v21-g2", "v21 vs rival1?TOWERS=3,INCOME=15,GIANT_TURN=50"),
    ("replays/bench/study-2026-11-18-after-v21/probe/v21-g3", "v21 vs rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=3"),
    ("replays/bench/study-2026-11-18-after-v21/probe/v21-g4", "v21 vs rival1?TOWERS=2,INCOME=10,GIANT_TURN=50"),
    ("replays/bench/study-2026-11-18-after-v21/probe/v21-g5", "v21 vs rival1?TOWERS=3,INCOME=15,GIANT_TURN=50,GIANTS_MAX=3,MINES=4"),
    ("replays/bench/study-2026-11-18-after-v21/probe/v21-flood", "v21 vs flood (rival1?GIANTS=0,TOWERS=2,INCOME=15)"),
    ("replays/bench/study-2026-11-18-after-v21/probe/v21-rival1", "v21 vs rival1"),
    ("replays/bench/study-2026-11-18-after-v21/probe/v21-turtle", "v21 vs turtle (field?MINES_FIRST=1,KITE=1,TOWER_HP=700,MINES=2,TOWERS=6)"),
    ("replays/bench/study-2026-11-18-after-v21/probe/v21-rush6", "v21 vs rush6"),
    ("replays/bench/exp-2026-11-18-archers/probe/v21-vs-gboom-5", "v21 vs gboom (seeds 5 + 397 k)"),
    ("replays/bench/exp-2026-11-18-archers/probe/v21-vs-gboom4-5", "v21 vs gboom4 (seeds 5 + 397 k)"),
    ("replays/bench/exp-2026-11-18-archers/probe/ARCHERS-1_ARCHER_HOLD-1_ARCHER_HOLD_TURNS-40-vs-gboom-5", "v22's rule (ARCHERS=40) vs gboom (seeds 5 + 397 k)"),
    ("replays/bench/exp-2026-11-18-archers/probe/ARCHERS-1_ARCHER_HOLD-1_ARCHER_HOLD_TURNS-40-vs-gboom4-5", "v22's rule vs gboom4 (seeds 5 + 397 k)"),
]


def cls(r):
    stand = r["cmd"] == "B" and r["what"] == "TOWER" and r["touchKind"] == "T" and r["site"] == r["touch"]
    if stand:
        k250, k500 = int(r["k250"]), int(r["k500"])
        full = int(r["touchHp"]) >= 700
        who = "a knight within 250" if k250 > 0 else ("a knight within 500" if k500 > 0 else "no knight within 500")
        what = ("a dead top-up (the idle tower or the hold)" if k250 == 0 else "a dead top-up (the flight)") if full else "the touch rule's top-up"
        return "standing, %s, tower %s: %s" % (who, "at 700+" if full else "below 700", what)
    return "not standing: %s%s" % (r["cmd"], ("-" + r["what"] if r["cmd"] == "B" else ""))


def main():
    out = sys.argv[1]
    L = ["The enemy towers' fire in the local probe games (docs/data/study-2026-11-19-after-v22/agents/tower-fire/local.py); our rows (us=1)."]
    for path, name in RUNS:
        if not os.path.isfile(os.path.join(path, "turns.csv")):
            L.append("  %s: no probe" % name)
            continue
        res = {}
        with open(os.path.join(path, "games.csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                res[r["gid"]] = r
        td = defaultdict(float)
        by, byt, byg = Counter(), Counter(), defaultdict(set)
        inr = Counter()
        with open(os.path.join(path, "turns.csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["us"] != "1":
                    continue
                x = float(r["td"])
                if int(r["eTow"]) > 0:
                    inr[r["gid"]] += 1
                if x <= 0:
                    continue
                td[r["gid"]] += x
                k = cls(r)
                by[k] += x
                byt[k] += 1
                byg[k].add(r["gid"])
        n = len(res)
        lost_less = 0
        lost_fire = 0
        for gid, x in td.items():
            g = res[gid]
            if g["won"] == "1" or g["draw"] == "1":
                continue
            lost_fire += 1
            margin = int(g["score"]) - int(g["oppScore"])
            if int(g["turns"]) >= 250 and int(g["score"]) > 0 and -margin < x:
                lost_less += 1
        won = sum(1 for g in res.values() if g["won"] == "1")
        L.append("  %-75s %3d games (won %.1f %%): fire in %2d games (%.1f %%), %3.0f HP (%.2f a game); turns in range %d; lost fire games %d, races lost by less than the towers took %d" % (
            name, n, 100.0 * won / n, len(td), 100.0 * len(td) / n, sum(td.values()), sum(td.values()) / n, sum(inr.values()), lost_fire, lost_less))
        for k, x in by.most_common():
            L.append("      %-70s %4.0f HP on %3d turns in %2d games" % (k, x, byt[k], len(byg[k])))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
