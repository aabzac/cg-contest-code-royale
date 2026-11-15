"""The orchestrator's proxy scan, per script: what a static pump cap does to the scripts it converts (one own tower at the
first contact -> two) and to the ones it does not. Paired with the control by script.

Usage: python -B -I convert.py <proxy csv> <control> <arm> [<arm> ...]
"""
import csv
import math
import sys
from collections import defaultdict


def num(r, k):
    try:
        return float(r[k])
    except (ValueError, KeyError):
        return 0.0


def ms(xs):
    n = len(xs)
    if n == 0:
        return float("nan"), float("nan")
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    return m, 1.96 * sd / math.sqrt(n)


def main():
    path, control, arms = sys.argv[1], sys.argv[2], sys.argv[3:]
    rows = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["bot"] == control or r["bot"] in arms:
                rows[(r["gid"], r["bot"])] = r
    gids = sorted(g for g, b in rows if b == control)
    kd49 = lambda r: num(r, "kd0") + num(r, "kd25")
    kd5099 = lambda r: num(r, "kd50") + num(r, "kd75")
    late = lambda r: num(r, "kd100") + num(r, "kd150") + num(r, "kd200")
    for arm in arms:
        print("=== %s less %s (%d scripts)" % (arm, control, len(gids)))
        cls = defaultdict(list)
        for g in gids:
            c, a = rows[(g, control)], rows.get((g, arm))
            if a is None:
                continue
            tc, ta = int(num(c, "towersAtContact")), int(num(a, "towersAtContact"))
            fc, fa = num(c, "firstContact"), num(a, "firstContact")
            if fc <= 0 or fc >= 50:
                key = "control: no contact before 50"
            elif tc <= 1 and ta >= 2:
                key = "converted: 1 tower -> 2+ at the first contact"
            elif tc <= 1:
                key = "not converted: 1 tower in both"
            elif ta <= 1:
                key = "lost: 2+ towers -> 1"
            else:
                key = "2+ towers in both"
            cls[key].append((kd49(a) - kd49(c), kd5099(a) - kd5099(c), kd49(c), num(a, "hp50") - num(c, "hp50"), late(a) - late(c),
                             1 if (num(a, "diverge") > 0 and num(a, "diverge") < 50) else 0))
        tot = sum(len(v) for v in cls.values())
        for key in ("converted: 1 tower -> 2+ at the first contact", "not converted: 1 tower in both", "2+ towers in both", "lost: 2+ towers -> 1",
                    "control: no contact before 50"):
            v = cls.get(key, [])
            if not v:
                continue
            d, ci = ms([x[0] for x in v])
            d2, ci2 = ms([x[1] for x in v])
            base, _ = ms([x[2] for x in v])
            l, lci = ms([x[4] for x in v])
            print("  %-46s n %4d (%4.1f %%)  control kd0-49 %5.2f  arm less control: 0-49 %+.2f +- %.2f   50-99 %+.2f +- %.2f   100-249 (ctx) %+.2f +- %.2f   contribution to the mean %+.2f  diverged<50 %.0f %%"
                  % (key, len(v), 100.0 * len(v) / tot, base, d, ci, d2, ci2, l, lci, sum(x[0] for x in v) / tot, 100.0 * sum(x[5] for x in v) / len(v)))
        allv = [x for v in cls.values() for x in v]
        d, ci = ms([x[0] for x in allv])
        print("  all: %+.2f +- %.2f" % (d, ci))


main()
