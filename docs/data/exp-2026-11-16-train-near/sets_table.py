"""The development sweep by set: one line an arm and set from sweep.sh's sweep.txt files.

Usage: python -B -I docs/data/exp-2026-11-16-train-near/sets_table.py OUT.txt [DIR]
DIR holds dev-1 .. dev-4 (default replays/bench/exp-2026-11-16-train-near).
"""
import os
import re
import sys


def main():
    out = sys.argv[1]
    d = sys.argv[2] if len(sys.argv) > 2 else "replays/bench/exp-2026-11-16-train-near"
    L = ["The development sweep by set (docs/data/exp-2026-11-16-train-near/sweep.sh): each arm of `current` against v18 (direct, with v18's",
         "mirror) and against rival1 beside v18's own series; seeds BASE + 397 k, k < 500, both seats, 8 threads, 50 ms. Set 1 is the",
         "pilot's set; sets 2-4 are fresh. S with its 95 % interval by maps; changed: maps whose pair of games differs from the",
         "mirror's; rival1: the arm's score less v18's on the same maps, percentage points; slow: the candidate's slow turns in the",
         "two series (not judged here: the runs are at 8 threads).", "",
         "%-40s %3s  %-26s %7s  %-24s %s" % ("arm", "set", "S against v18 (95 % CI)", "changed", "rival1, pp (95 % CI)", "slow")]
    for b in (1, 2, 3, 4):
        p = os.path.join(d, "dev-%d" % b, "sweep.txt")
        if not os.path.exists(p):
            continue
        seen = set()
        for block in open(p, encoding="utf-8").read().split("### ")[1:]:
            arm = block.split(" (set")[0]
            s = re.search(r"direct vs v18: S = ([0-9.]+) \(95 % CI ([0-9.]+)\.\.([0-9.]+)", block)
            ch = re.search(r"changed maps (\d+) of (\d+)", block)
            dl = re.search(r"vs rival1: delta\s+(-?[0-9.]+) \(95 % CI (-?[0-9.]+)\.\.(-?[0-9.]+)", block)
            if arm in seen or not (s and dl):
                continue
            seen.add(arm)
            slow = sum(int(x) for x in re.findall(r"'slow': (\d+)", block))
            L.append("%-40s %3d  %s (%s..%s)   %7s  %+6.2f (%+.2f..%+.2f)   %d" % (
                arm, b, s.group(1), s.group(2), s.group(3), ch.group(1) if ch else "?", 100 * float(dl.group(1)), 100 * float(dl.group(2)),
                100 * float(dl.group(3)), slow))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
