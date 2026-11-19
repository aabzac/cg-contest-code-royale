"""The pilot sweep's table: one row an arm from the lines sweep.sh writes (tools/bench_pair.py's direct and common).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/tables.py OUT.txt LABEL=SWEEP.txt [LABEL=SWEEP.txt ...]

Each SWEEP.txt is a development set's sweep.txt (or a log holding the same lines). Columns: S against v22 with its 95 %
interval and the maps changed against v22's mirror; the difference from v22's score against each opponent in pp, paired
by map, with its interval. A pilot: 500 maps an arm and set, no fresh block; the slow turns are not judged. The arms run
on several sets are pooled at the end (the mean of the sets' differences, its interval from the sets' SDs).
"""
import math
import re
import sys

MAPS = 500
OPPS = ("gboomR", "gboomI", "gboomRI", "gboom", "gboom4", "gboomN", "rival1", "flood", "field", "rush6", "boss")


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
        m = re.match(r"direct: S = ([0-9.]+) \(95 % CI [0-9.]+\.\.[0-9.]+, SD ([0-9.]+)\)", line)
        if m:
            rows[arm]["v22#"] = (float(m.group(1)) - 0.5, float(m.group(2)))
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
    L = ["The pilot sweep (docs/data/study-2026-11-19-after-v22/tables.py): arms of current on v22's base, 500 development maps a set, both seats."]
    sets = []
    for arg in sys.argv[2:]:
        label, path = arg.split("=", 1)
        rows, order = parse(path)
        sets.append((rows, order))
        opps = [o for o in OPPS if any(o in rows[a] for a in order)]
        L += ["", "== %s" % label, "%-44s %-23s %-7s " % ("arm", "S against v22", "changed") + " ".join("%-22s" % (o + ", pp") for o in opps)]
        for a in order:
            r = rows[a]
            L.append("%-44s %-23s %-7s " % (a, r.get("mirror", "-"), r.get("changed", "-")) + " ".join("%-22s" % r.get(o, "-") for o in opps))
    arms = []
    for _, order in sets:
        for a in order:
            if a not in arms and sum(1 for rows, _ in sets if a in rows) > 1:
                arms.append(a)
    if arms:
        L += ["", "== the arms run on several sets, pooled: the mean of the sets' differences in pp (direct: S - 0.5), its 95 %% interval from the sets' SDs (%d maps a set), and each set's difference" % MAPS]
        for a in arms:
            cells = []
            for o in ("v22",) + OPPS:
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
