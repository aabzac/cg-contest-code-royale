"""The pilot sweep's table: one line an arm, in the order first run, from dev-sweep.sh's sweep.txt (the direct match with
v19 and the series against rival1 and, where run, R0) and flood-sweep.sh's flood.txt (the flood opponent).

Usage: python -B -I docs/data/study-2026-11-17-next-candidate/sweep_table.py RAW_SWEEP.txt OUT.txt [RAW_FLOOD.txt]
"""
import re
import sys


def blocks(path):
    out = {}
    for block in open(path, encoding="utf-8").read().split("### ")[1:]:
        arm = block.split(" (control")[0]
        out.setdefault(arm, "")
        out[arm] += block
    return out


def delta(block, opp):
    d = re.search(r"vs %s: delta\s+(-?[0-9.]+) \(95 %% CI (-?[0-9.]+)\.\.(-?[0-9.]+)" % opp, block)
    return "%+6.2f (%+.2f..%+.2f)" % tuple(100 * float(x) for x in d.groups()) if d else "-"


def main():
    raw, out = sys.argv[1], sys.argv[2]
    flood = blocks(sys.argv[3]) if len(sys.argv) > 3 else {}
    L = ["The pilot sweep on v19's base (docs/data/study-2026-11-17-next-candidate/dev-sweep.sh, flood-sweep.sh): each arm of `current` against v19 (direct,",
         "with v19's mirror) and against rival1, the rival R0 and the flood opponent (`rival1?GIANTS=0,TOWERS=2,INCOME=15`) beside v19's own series; 500",
         "development maps 1 + 397 k, both seats, 8 threads, 50 ms. S: the arm's score against v19 with its 95 % interval by maps; changed: maps whose",
         "pair of games differs from the mirror's; the other columns: the arm's score less v19's on the same maps, percentage points, with the 95 %",
         "interval; \"-\": not run. v19 scores 0.777 against rival1, 0.965 against R0 and 0.745 against the flood opponent on these maps. A pilot: the slow",
         "turns of runs beside other work are not judged.",
         "", "%-62s %-26s %7s  %-24s %-24s %s" % ("arm", "S against v19 (95 % CI)", "changed", "rival1, pp", "flood, pp", "R0, pp")]
    for arm, block in blocks(raw).items():
        s = re.search(r"direct: S = ([0-9.]+) \(95 % CI ([0-9.]+)\.\.([0-9.]+)", block)
        ch = re.search(r"changed maps (\d+) of (\d+)", block)
        if not s:
            L.append("%-62s (incomplete)" % arm)
            continue
        L.append("%-62s %s (%s..%s)   %7s  %-24s %-24s %s" % (arm, s.group(1), s.group(2), s.group(3), ch.group(1) if ch else "?", delta(block, "rival1"),
                                                             delta(flood.get(arm, ""), "flood"), delta(block, "rival")))
    for arm, block in flood.items():
        if arm not in blocks(raw):
            L.append("%-62s %-26s %7s  %-24s %-24s %s" % (arm, "-", "-", "-", delta(block, "flood"), "-"))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
