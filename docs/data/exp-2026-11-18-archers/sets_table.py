"""The development sweep by set: one line an arm and set from sweep.sh's sweep.txt files.

Usage: python -B -I docs/data/exp-2026-11-18-archers/sets_table.py OUT.txt [DIR]
DIR holds dev-1, dev-5 .. dev-8 (default replays/bench/exp-2026-11-18-archers).
"""
import os
import re
import sys

OPPS = ("gboom", "rival1", "flood")


def delta(block, opp):
    d = re.search(r"vs %s: delta\s+(-?[0-9.]+) \(95 %% CI (-?[0-9.]+)\.\.(-?[0-9.]+)" % opp, block)
    return "%+6.2f (%+.2f..%+.2f)" % tuple(100 * float(x) for x in d.groups()) if d else "-"


def main():
    out = sys.argv[1]
    d = sys.argv[2] if len(sys.argv) > 2 else "replays/bench/exp-2026-11-18-archers"
    L = ["The development sweep by set (docs/data/exp-2026-11-18-archers/sweep.sh): each arm of `current` against v21 (direct, with v21's mirror),",
         "gboom (rival1?TOWERS=2,INCOME=15,GIANT_TURN=50), rival1 and flood (rival1?GIANTS=0,TOWERS=2,INCOME=15) beside v21's own series; seeds",
         "BASE + 397 k, k < 500, both seats, 8 threads, 50 ms. Set 1 is the study's pilot set (the identity run: no direct match); sets 5-8 are",
         "fresh. S with its 95 % interval by maps; changed: maps whose pair of games differs from the mirror's; the opponents' columns: the arm's",
         "score less v21's on the same maps, percentage points; slow: the candidate's slow turns in the series (not judged here: the runs are at",
         "8 threads).", "",
         "%-48s %3s  %-26s %7s  %-24s %-24s %-24s %s" % ("arm", "set", "S against v21 (95 % CI)", "changed", "gboom, pp (95 % CI)", "rival1, pp (95 % CI)",
                                                    "flood, pp (95 % CI)", "slow")]
    for b in (1, 2, 3, 4, 5, 6, 7, 8):
        p = os.path.join(d, "dev-%d" % b, "sweep.txt")
        if not os.path.exists(p):
            continue
        seen = set()
        for block in open(p, encoding="utf-8").read().split("### ")[1:]:
            arm = block.split(" (set")[0].replace("current?", "")
            s = re.search(r"direct vs v21: S = ([0-9.]+) \(95 % CI ([0-9.]+)\.\.([0-9.]+)", block)
            ch = re.search(r"changed maps (\d+) of (\d+)", block)
            if arm in seen:
                continue
            seen.add(arm)
            slow = sum(int(x) for x in re.findall(r"'slow': (\d+)", block))
            direct = "%s (%s..%s)" % (s.group(1), s.group(2), s.group(3)) if s else "-"
            L.append("%-48s %3d  %-26s %7s  %-24s %-24s %-24s %d" % (arm, b, direct, ch.group(1) if ch else "-", delta(block, "gboom"), delta(block, "rival1"),
                                                                 delta(block, "flood"), slow))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
