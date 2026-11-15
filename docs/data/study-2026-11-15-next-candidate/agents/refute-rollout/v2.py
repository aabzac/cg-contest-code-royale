"""Skeptic's recomputation on the orchestrator's proxy scan (v16 base, static WAVE_TOWER_HP arms): totals, classes, the
synthetic oracle, a gated-but-not-oracle rule, later phases by class, undiverged scripts only, script-era split.
Usage: python -B -I v2.py <proxy-dev-v16.csv>
"""
import csv, math, random, sys
from collections import defaultdict

random.seed(11)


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


def boot(xs, n=3000):
    ds = sorted(sum(random.choice(xs) for _ in xs) / len(xs) for _ in range(n))
    return ds[int(0.025 * n)], ds[int(0.975 * n)]


rows = defaultdict(dict)
with open(sys.argv[1], newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows[r["gid"]][r["bot"]] = r
C = "v16"
gids = sorted(g for g in rows if C in rows[g])
kd49 = lambda r: num(r, "kd0") + num(r, "kd25")
kd5099 = lambda r: num(r, "kd50") + num(r, "kd75")
kdlate = lambda r: num(r, "kd100") + num(r, "kd150") + num(r, "kd200")
print("scripts", len(gids), "arms", sorted(set(b for g in gids for b in rows[g])))
ctl = [rows[g][C] for g in gids]
one = [g for g in gids if 0 < num(rows[g][C], "firstContact") < 50 and int(num(rows[g][C], "towersAtContact")) <= 1]
two = [g for g in gids if 0 < num(rows[g][C], "firstContact") < 50 and int(num(rows[g][C], "towersAtContact")) >= 2]
print("control v16: kd0-49 %.2f +- %.2f ; one tower at the first contact %d (%.1f %%) kd %.2f ; two+ %d (%.1f %%) kd %.2f ; no contact<50 %d"
      % (ms([kd49(r) for r in ctl]) + (len(one), 100.0 * len(one) / len(gids), ms([kd49(rows[g][C]) for g in one])[0], len(two), 100.0 * len(two) / len(gids),
                                         ms([kd49(rows[g][C]) for g in two])[0], len(gids) - len(one) - len(two))))
for cap in (600, 500, 400, 300):
    arm = "v16?WAVE_TOWER_HP=%d" % cap
    d = [kd49(rows[g][arm]) - kd49(rows[g][C]) for g in gids]
    m, ci = ms(d)
    lo, hi = boot(d)
    und = [kd49(rows[g][arm]) - kd49(rows[g][C]) for g in gids if not (0 < num(rows[g][arm], "diverge") < 50) and not (0 < num(rows[g][C], "diverge") < 50)]
    div = sum(1 for g in gids if 0 < num(rows[g][arm], "diverge") < 50)
    print("\nstatic cap %d: kd0-49 %+.2f +- %.2f (boot %.2f..%.2f) ; kd50-99 %+.2f +- %.2f ; undiverged<50 in both (%d): %+.2f +- %.2f ; div50 %.1f %%"
          % ((cap, m, ci, lo, hi) + ms([kd5099(rows[g][arm]) - kd5099(rows[g][C]) for g in gids]) + (len(und),) + ms(und) + (100.0 * div / len(gids),)))
    cls = defaultdict(list)
    for g in gids:
        c, a = rows[g][C], rows[g][arm]
        if g in one:
            key = "converted" if int(num(a, "towersAtContact")) >= 2 else "not converted"
        elif g in two:
            key = "two+ kept" if int(num(a, "towersAtContact")) >= 2 else "two+ -> one (lost)"
        else:
            key = "no contact<50"
        cls[key].append((kd49(a) - kd49(c), kd5099(a) - kd5099(c), kdlate(a) - kdlate(c), num(a, "hp100") - num(c, "hp100"), num(a, "firstContact") - num(c, "firstContact")))
    for key in ("converted", "not converted", "two+ kept", "two+ -> one (lost)", "no contact<50"):
        v = cls.get(key, [])
        if v:
            print("   %-20s n %4d (%4.1f %%) kd0-49 %+.2f +- %.2f | kd50-99 %+.2f +- %.2f | kd100-249 %+.2f +- %.2f | hp100 %+.2f +- %.2f | first contact turn %+.2f"
                  % ((key, len(v), 100.0 * len(v) / len(gids)) + ms([x[0] for x in v]) + ms([x[1] for x in v]) + ms([x[2] for x in v]) + ms([x[3] for x in v]) + (ms([x[4] for x in v])[0],)))
    # gated, not oracle: the cap only in scripts where the control meets the wave with one tower (a perfect forecast of the control), the control elsewhere
    gated = [(kd49(rows[g][arm]) - kd49(rows[g][C])) if g in one else 0.0 for g in gids]
    print("   gated by the control's one-tower state (cap %d there, control elsewhere): kd0-49 %+.2f +- %.2f" % ((cap,) + ms(gated)))
    two_all = [kd49(rows[g][arm]) - kd49(rows[g][C]) for g in two]
    print("   all two+ scripts (what the gate spares): kd0-49 %+.2f +- %.2f ; kd0-99 %+.2f +- %.2f ; hp100 %+.2f +- %.2f"
          % (ms(two_all) + ms([kd49(rows[g][arm]) + kd5099(rows[g][arm]) - kd49(rows[g][C]) - kd5099(rows[g][C]) for g in two])
             + ms([num(rows[g][arm], "hp100") - num(rows[g][C], "hp100") for g in two])))

print("\n== the oracle (highest cap >= floor that converts; floor's arm when none), my recomputation")
CAPS = (600, 500, 400, 300)
for floor in (300, 400, 500):
    for late in (1, 0):
        d, used = [], defaultdict(int)
        for g in gids:
            pick = rows[g][C]
            if g in one:
                got = None
                for cap in CAPS:
                    if cap < floor:
                        break
                    a = rows[g]["v16?WAVE_TOWER_HP=%d" % cap]
                    if int(num(a, "towersAtContact")) >= 2:
                        got = a
                        used[cap] += 1
                        break
                if got is None and late:
                    got = rows[g]["v16?WAVE_TOWER_HP=%d" % floor]
                    used["floor"] += 1
                if got is not None:
                    pick = got
            d.append(kd49(pick) - kd49(rows[g][C]))
        m, ci = ms(d)
        print("  floor %d late %d: %+.2f +- %.2f  converted %d of %d one-tower scripts (%.1f %% of all)  %s" % (floor, late, m, ci, sum(v for k, v in used.items() if k != "floor"),
              len(one), 100.0 * sum(v for k, v in used.items() if k != "floor") / len(gids), dict(used)))

print("\n== by the era of the script (static cap 400 and 500, kd0-49)")
for ver in ("v11", "v12", "v13", "v14", "v15", "v16"):
    gs = [g for g in gids if rows[g][C]["version"] == ver]
    print("  %s n %3d: cap 400 %+.2f +- %.2f ; cap 500 %+.2f +- %.2f ; one-tower share %.0f %%" % ((ver, len(gs)) + ms([kd49(rows[g]["v16?WAVE_TOWER_HP=400"]) - kd49(rows[g][C]) for g in gs])
          + ms([kd49(rows[g]["v16?WAVE_TOWER_HP=500"]) - kd49(rows[g][C]) for g in gs]) + (100.0 * sum(1 for g in gs if g in one) / len(gs),)))

print("\n== monotonicity inside a script: does a lower cap ever do worse than a higher one? share of one-tower scripts converted by cap")
for cap in CAPS:
    arm = "v16?WAVE_TOWER_HP=%d" % cap
    print("  cap %d converts %d of %d (%.1f %%)" % (cap, sum(1 for g in one if int(num(rows[g][arm], "towersAtContact")) >= 2), len(one),
          100.0 * sum(1 for g in one if int(num(rows[g][arm], "towersAtContact")) >= 2) / len(one)))
nonmono = sum(1 for g in one if int(num(rows[g]["v16?WAVE_TOWER_HP=500"], "towersAtContact")) >= 2 and int(num(rows[g]["v16?WAVE_TOWER_HP=400"], "towersAtContact")) <= 1)
print("  converted at 500 but not at 400:", nonmono)
