"""The pilot sweep's table from dev-sweep.sh's sweep.txt: one line an arm, in the order run.

Usage: python -B -I docs/data/study-2026-11-16-next-candidate/sweep_table.py RAW_SWEEP.txt OUT.txt
"""
import re
import sys


def main():
    raw, out = sys.argv[1], sys.argv[2]
    txt = open(raw, encoding="utf-8").read()
    L = ["The pilot sweep on v18's base (docs/data/study-2026-11-16-next-candidate/dev-sweep.sh): each arm of `current` against v18 (direct, with",
         "v18's mirror) and against rival1 beside v18's own series, 500 development maps 1 + 397 k, both seats, 8 threads, 50 ms.",
         "S: the arm's score against v18 with its 95 % interval by maps; changed: maps whose pair of games differs from the mirror's;",
         "rival1: the arm's score less v18's on the same maps, percentage points. A pilot: the slow turns of runs beside other work are not judged.",
         "", "%-58s %-26s %7s  %s" % ("arm", "S against v18 (95 % CI)", "changed", "rival1, pp (95 % CI)")]
    seen = set()
    for block in txt.split("### ")[1:]:
        arm = block.split(" (control")[0]
        if arm in seen:
            continue
        seen.add(arm)
        s = re.search(r"direct: S = ([0-9.]+) \(95 % CI ([0-9.]+)\.\.([0-9.]+)", block)
        ch = re.search(r"changed maps (\d+) of (\d+)", block)
        d = re.search(r"vs rival1: delta\s+(-?[0-9.]+) \(95 % CI (-?[0-9.]+)\.\.(-?[0-9.]+)", block)
        if not (s and d):
            L.append("%-58s (incomplete)" % arm)
            continue
        L.append("%-58s %s (%s..%s)   %7s  %+6.2f (%+.2f..%+.2f)" % (arm, s.group(1), s.group(2), s.group(3), ch.group(1) if ch else "?",
                                                                     100 * float(d.group(1)), 100 * float(d.group(2)), 100 * float(d.group(3))))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
