"""v17 base on the development scripts: what a (global) TOWER_HP cap does by the control's towers at the first contact,
and v17 against v16 on the same scripts by v16's class (how much of the one-tower class v17's kiting already took).
Usage: python -B -I v3.py <proxy-dev.csv> <proxy-dev-v16.csv>
"""
import csv, math, sys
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


kd49 = lambda r: num(r, "kd0") + num(r, "kd25")
kd5099 = lambda r: num(r, "kd50") + num(r, "kd75")
want = {"v17", "current?TOWER_HP=500", "current?TOWER_HP=600", "current?INCOME_TARGET=2"}
rows = defaultdict(dict)
with open(sys.argv[1], newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["bot"] in want:
            rows[r["gid"]][r["bot"]] = r
with open(sys.argv[2], newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["bot"] in ("v16", "v16?WAVE_TOWER_HP=500", "v16?WAVE_TOWER_HP=400"):
            rows[r["gid"]][r["bot"]] = r
gids = sorted(g for g in rows if "v17" in rows[g] and "v16" in rows[g])
print("scripts", len(gids))


def cls(r):
    fc = num(r, "firstContact")
    if not 0 < fc < 50:
        return "none"
    return "one" if int(num(r, "towersAtContact")) <= 1 else "two"


for c in ("v17", "v16"):
    n = defaultdict(list)
    for g in gids:
        n[cls(rows[g][c])].append(kd49(rows[g][c]))
    print("control %s: " % c + " ; ".join("%s n %d (%.1f %%) kd0-49 %.2f +- %.2f" % ((k, len(v), 100.0 * len(v) / len(gids)) + ms(v)) for k, v in sorted(n.items())))
print("v17 less v16 by v16's class:")
for k in ("one", "two", "none"):
    v = [kd49(rows[g]["v17"]) - kd49(rows[g]["v16"]) for g in gids if cls(rows[g]["v16"]) == k]
    print("   v16 %s: n %d  kd0-49 %+.2f +- %.2f" % ((k, len(v)) + ms(v)))
print("class agreement v16/v17:", dict((k, sum(1 for g in gids if (cls(rows[g]["v16"]), cls(rows[g]["v17"])) == k)) for k in (("one", "one"), ("one", "two"), ("two", "one"), ("two", "two"))))
for arm in ("current?TOWER_HP=600", "current?TOWER_HP=500", "current?INCOME_TARGET=2"):
    print("\n%s less v17:" % arm)
    out = defaultdict(list)
    for g in gids:
        c, a = rows[g]["v17"], rows[g][arm]
        k = cls(c)
        if k == "one":
            k = "converted" if int(num(a, "towersAtContact")) >= 2 else "not converted"
        out[k].append((kd49(a) - kd49(c), kd5099(a) - kd5099(c)))
    for k in ("converted", "not converted", "two", "none"):
        v = out.get(k, [])
        if v:
            print("   %-14s n %4d (%4.1f %%)  kd0-49 %+.2f +- %.2f   kd50-99 %+.2f +- %.2f" % ((k, len(v), 100.0 * len(v) / len(gids)) + ms([x[0] for x in v]) + ms([x[1] for x in v])))
    g1 = [(kd49(rows[g][arm]) - kd49(rows[g]["v17"])) if cls(rows[g]["v17"]) == "one" else 0.0 for g in gids]
    print("   gated by v17's one-tower state: kd0-49 %+.2f +- %.2f" % ms(g1))
# the v16-base wave cap on the scripts split by whether v17 (not v16) meets the wave with one tower: the part of the cap's saving left after the kiting step
for arm in ("v16?WAVE_TOWER_HP=500", "v16?WAVE_TOWER_HP=400"):
    for k in ("one", "two"):
        v = [kd49(rows[g][arm]) - kd49(rows[g]["v16"]) for g in gids if cls(rows[g]["v16"]) == k]
        v17left = [kd49(rows[g]["v17"]) - kd49(rows[g][arm]) for g in gids if cls(rows[g]["v16"]) == k]
        print("%s on v16's %s-tower scripts: n %d, arm less v16 %+.2f +- %.2f ; v17 less the arm %+.2f +- %.2f" % ((arm, k, len(v)) + ms(v) + ms(v17left)))
