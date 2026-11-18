"""The pilot's two tables: the arms in local games (sweep.sh's raw sweep.txt of each development set) and on the replay
proxy (proxy.sh's csv files), one line an arm.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-17-after-v20/tables.py SWEEP_OUT.txt PROXY_OUT.txt --sweep RAW_SWEEP.txt [...] --proxy PROXY.csv [...]

Local: S against v20 with its 95 % interval by maps and the maps whose pair of games differs from the mirror's; against
each named opponent the arm's score less v20's on the same maps, percentage points, with the 95 % interval.
Proxy: the scripts changed (the arm's row differs from v20's); on them, the arm less v20, paired, +- 1.96 SE: the HP to
knights on turns 0-49, the turn of our first knight release, the HP dealt on turns 0-49 (biased: the recorded enemy
queen does not dodge other waves), the queen's HP at the script's end; the scripts whose first contact comes with one
own tower or none (v20 -> the arm); the deaths; and the HP to knights on turns 0-49 over all scripts.
"""
import csv
import math
import re
import sys
from collections import defaultdict

OPPS = ("rush6", "rush", "rival1", "flood", "field")
CMP = ["kd0", "kd25", "kd50", "kd75", "kd100", "kd150", "kd200", "td0", "td25", "td50", "td75", "td100", "td150", "td200", "hp25", "hp50", "hp75", "hp100", "hp150", "hp200",
       "hpEnd", "oppHpEnd", "firstContact", "towersAtContact", "firstRelease", "turns", "dealt0", "dealt25", "dealt50", "dealt75", "dealt100", "dealt150", "dealt200"]


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def ci(d):
    d = [x for x in d if x == x]
    n = len(d)
    mu = sum(d) / n
    sd = math.sqrt(sum((x - mu) ** 2 for x in d) / (n - 1))
    return mu, 1.96 * sd / math.sqrt(n)


def sweep(paths):
    L = ["The pilot arms in local games (docs/data/study-2026-11-17-after-v20/sweep.sh, tables.py): `current` with the pilot patch against v20 and the named",
         "opponents, 500 development maps a set, both seats, 8 threads, 50 ms; rush6 = field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6,",
         "rush = field?MINES_FIRST=0,KITE=1,TOWER_HP=700, flood = rival1?GIANTS=0,TOWERS=2,INCOME=15. \"-\": not run. A pilot: slow turns are not judged.", ""]
    L.append("%-34s %-5s %-26s %7s  %s" % ("arm", "set", "S against v20 (95 % CI)", "changed", "  ".join("%-22s" % (o + ", pp") for o in OPPS)))
    for path in paths:
        for block in open(path, encoding="utf-8").read().split("### ")[1:]:
            head = block.split("\n")[0]
            arm = head.split(" (control")[0].replace("current?", "")
            base = re.search(r"seeds (\d+) \+ 397 k", head).group(1)
            s = re.search(r"direct: S = ([0-9.]+) \(95 % CI ([0-9.]+)\.\.([0-9.]+)", block)
            ch = re.search(r"changed maps (\d+) of (\d+)", block)
            cells = []
            for o in OPPS:
                d = re.search(r"vs %s: delta\s+(-?[0-9.]+) \(95 %% CI (-?[0-9.]+)\.\.(-?[0-9.]+)" % o, block)
                cells.append("%-22s" % ("%+5.2f (%+.2f..%+.2f)" % tuple(100 * float(x) for x in d.groups()) if d else "-"))
            L.append("%-34s %-5s %s (%s..%s)   %7s  %s" % (arm, base, s.group(1), s.group(2), s.group(3), ch.group(1) if ch else "?", "  ".join(cells)))
    return L


def proxy(paths):
    L = ["The pilot arms on the replay proxy (docs/data/study-2026-11-17-after-v20/proxy.sh, tables.py): the Gold scripts of v11-v19, paired with v20 by script.", ""]
    L.append("%-28s %8s  %-18s %-16s %-16s %-16s %-14s %-9s %s" % (
        "arm", "changed", "HP 0-49, changed", "first release", "dealt 0-49 (b.)", "hpEnd, changed", "<=1 tower", "deaths", "HP 0-49, all scripts"))
    seen = set()
    for path in paths:
        rows = defaultdict(dict)
        with open(path, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                rows[(r["gid"], r["seat"])][r["bot"]] = r
        arms = sorted({b for d in rows.values() for b in d if b != "v20"})
        for arm in arms:
            if arm in seen:
                continue
            seen.add(arm)
            pairs = [(d["v20"], d[arm]) for d in rows.values() if "v20" in d and arm in d]
            ch = [(x, y) for x, y in pairs if any(x[k] != y[k] for k in CMP)]
            kd = lambda r: f(r["kd0"]) + f(r["kd25"])
            a = ci([kd(y) - kd(x) for x, y in ch])
            rel = ci([f(y["firstRelease"]) - f(x["firstRelease"]) for x, y in ch if f(x["firstRelease"]) >= 0 and f(y["firstRelease"]) >= 0])
            dealt = ci([f(y["dealt0"]) + f(y["dealt25"]) - f(x["dealt0"]) - f(x["dealt25"]) for x, y in ch])
            end = ci([f(y["hpEnd"]) - f(x["hpEnd"]) for x, y in ch])
            allk = ci([kd(y) - kd(x) for x, y in pairs])
            one = lambda r: f(r["firstContact"]) >= 0 and f(r["towersAtContact"]) <= 1
            L.append("%-28s %4d/%-4d %+5.2f +- %-8.2f %+6.2f +- %-5.2f %+5.2f +- %-6.2f %+5.2f +- %-6.2f %3d -> %-6d %2d -> %-3d %+5.2f +- %.2f" % (
                arm.replace("current?", "").replace(";", ","), len(ch), len(pairs), a[0], a[1], rel[0], rel[1], dealt[0], dealt[1], end[0], end[1],
                sum(1 for x, _ in pairs if one(x)), sum(1 for _, y in pairs if one(y)), sum(1 for x, _ in ch if f(x["hpEnd"]) <= 0), sum(1 for _, y in ch if f(y["hpEnd"]) <= 0),
                allk[0], allk[1]))
    return L


def main():
    a = sys.argv[1:]
    si, pi = a.index("--sweep"), a.index("--proxy")
    for path, lines in ((a[0], sweep(a[si + 1:pi])), (a[1], proxy(a[pi + 1:]))):
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
        print("\n".join(lines))


if __name__ == "__main__":
    main()
