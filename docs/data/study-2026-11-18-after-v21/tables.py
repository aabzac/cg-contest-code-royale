"""The pilot sweep's table: one row an arm from the lines sweep.sh writes (tools/bench_pair.py's direct and common).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-18-after-v21/tables.py OUT.txt LABEL=SWEEP.txt [LABEL=SWEEP.txt ...]

Each SWEEP.txt is a development set's sweep.txt (or a log holding the same lines). Columns: S against v21 with its 95 %
interval and the maps changed against v21's mirror; the difference from v21's score against each opponent in pp, paired
by map, with its interval. A pilot: 500 maps an arm and set, no fresh block; the slow turns are not judged.
"""
import math
import re
import sys

MAPS = 500


def parse(path):
    arm, rows, order = None, {}, []
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"### current\?(\S+) \(control", line)
        if m:
            arm = m.group(1)
            if arm not in rows:
                rows[arm] = {}
                order.append(arm)
            continue
        if arm is None:
            continue
        m = re.match(r"direct: S = ([0-9.]+) \(95 % CI ([0-9.]+)\.\.([0-9.]+)", line)
        if m:
            rows[arm]["mirror"] = "%.4f (%.3f..%.3f)" % tuple(float(x) for x in m.groups())
        m = re.match(r"direct: changed maps (\d+) of", line)
        if m:
            rows[arm]["changed"] = m.group(1)
        m = re.match(r"vs (\w+): delta\s+(-?[0-9.]+) \(95 % CI (-?[0-9.]+)\.\.(-?[0-9.]+), SD ([0-9.]+)\)", line)
        if m:
            rows[arm][m.group(1)] = "%+.2f (%+.2f..%+.2f)" % tuple(100 * float(x) for x in m.groups()[1:4])
            rows[arm][m.group(1) + "#"] = (float(m.group(2)), float(m.group(5)))
    return rows, order


def main():
    out = sys.argv[1]
    L = ["The pilot sweep (docs/data/study-2026-11-18-after-v21/tables.py): arms of current on v21's base, 500 development maps a set, both seats."]
    for arg in sys.argv[2:]:
        label, path = arg.split("=", 1)
        rows, order = parse(path)
        opps = [o for o in ("gboom", "rival1", "flood", "rush6", "turtle", "field") if any(o in rows[a] for a in order)]
        L += ["", "== %s" % label, "%-46s %-24s %-8s " % ("arm", "S against v21", "changed") + " ".join("%-24s" % (o + ", pp") for o in opps)]
        for a in order:
            r = rows[a]
            L.append("%-46s %-24s %-8s " % (a, r.get("mirror", "-"), r.get("changed", "-")) + " ".join("%-24s" % r.get(o, "-") for o in opps))
    # the arms run on several sets: the mean of the sets' differences and its interval from the sets' SDs
    sets = [parse(arg.split("=", 1)[1]) for arg in sys.argv[2:]]
    arms = [a for a in sets[0][1] if sum(1 for rows, _ in sets if a in rows) > 1]
    if arms:
        L += ["", "== the arms run on several sets, pooled: the mean of the sets' differences in pp, its 95 %% interval from the sets' SDs (%d maps a set), and each set's difference" % MAPS]
        for a in arms:
            cells = []
            for o in ("gboom", "rival1", "flood"):
                xs = [rows[a][o + "#"] for rows, _ in sets if a in rows and o + "#" in rows[a]]
                if len(xs) > 1:
                    mu = sum(d for d, _ in xs) / len(xs)
                    se = math.sqrt(sum(sd * sd / MAPS for _, sd in xs)) / len(xs)
                    cells.append("%s %+.2f (%+.2f..%+.2f) on %d sets [%s]" % (o, 100 * mu, 100 * (mu - 1.96 * se), 100 * (mu + 1.96 * se), len(xs), ", ".join("%+.2f" % (100 * d) for d, _ in xs)))
            L.append("%-26s %s" % (a, "; ".join(cells)))
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
