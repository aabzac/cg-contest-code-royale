"""A synthetic reading of an exact first-wave trigger from the orchestrator's static-cap arms on the replay proxy (v16 base):
per script, the highest static cap (600, 500, 400, 300) that converts it (one own tower at the first contact -> two) stands
for 'leave at the last turn that still makes it'; a one-tower script that no cap >= FLOOR converts takes the cap = FLOOR arm
(LATE=1: leave at the floor) or the control (LATE=0); scripts where the control already has two towers take the control.
Selection is on the towers at the first contact, not on the HP. Paired by script, +- 1.96 SE.

Usage: python -B -I synth.py <proxy-dev-v16.csv>
"""
import csv
import math
import random
import sys
from collections import defaultdict

CAPS = (600, 500, 400, 300)


def num(r, k):
    try:
        return float(r[k])
    except (ValueError, KeyError):
        return 0.0


def ms(xs):
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return m, 1.96 * sd / math.sqrt(n)


def main():
    path = sys.argv[1]
    rows = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[r["gid"]][r["bot"]] = r
    kd49 = lambda r: num(r, "kd0") + num(r, "kd25")
    kd99 = lambda r: num(r, "kd0") + num(r, "kd25") + num(r, "kd50") + num(r, "kd75")
    gids = sorted(g for g in rows if "v16" in rows[g])
    print("scripts", len(gids))
    for floor in (300, 400, 500):
        for late in (1, 0):
            d49, d99, used = [], [], defaultdict(int)
            div = 0
            for g in gids:
                c = rows[g]["v16"]
                tc, fc = int(num(c, "towersAtContact")), num(c, "firstContact")
                pick = None
                if 0 < fc < 50 and tc <= 1:
                    for cap in CAPS:
                        if cap < floor:
                            break
                        a = rows[g].get("v16?WAVE_TOWER_HP=%d" % cap)
                        if a is not None and int(num(a, "towersAtContact")) >= 2:
                            pick = a
                            used["converted at cap %d" % cap] += 1
                            break
                    if pick is None:
                        if late:
                            pick = rows[g].get("v16?WAVE_TOWER_HP=%d" % floor)
                            used["not converted: leaves at the floor"] += 1
                        else:
                            used["not converted: as the control"] += 1
                else:
                    used["two towers or no contact: as the control"] += 1
                if pick is None:
                    pick = c
                d49.append(kd49(pick) - kd49(c))
                d99.append(kd99(pick) - kd99(c))
                dv = num(pick, "diverge")
                if 0 < dv < 50:
                    div += 1
            m49, c49 = ms(d49)
            m99, c99 = ms(d99)
            print("floor %d late=%d: kd 0-49 %+.2f +- %.2f   kd 0-99 %+.2f +- %.2f   diverged<50 %.1f %%   %s"
                  % (floor, late, m49, c49, m99, c99, 100.0 * div / len(gids), dict(used)))
    # the static arms for comparison
    for cap in CAPS:
        d = [kd49(rows[g]["v16?WAVE_TOWER_HP=%d" % cap]) - kd49(rows[g]["v16"]) for g in gids]
        d2 = [kd99(rows[g]["v16?WAVE_TOWER_HP=%d" % cap]) - kd99(rows[g]["v16"]) for g in gids]
        print("static cap %d: kd 0-49 %+.2f +- %.2f   kd 0-99 %+.2f +- %.2f" % ((cap,) + ms(d) + ms(d2)))
    # only the v16 scripts (the newest era)
    v16 = [g for g in gids if rows[g]["v16"]["version"] == "v16"]
    for floor in (300, 400):
        d49 = []
        for g in v16:
            c = rows[g]["v16"]
            tc, fc = int(num(c, "towersAtContact")), num(c, "firstContact")
            pick = c
            if 0 < fc < 50 and tc <= 1:
                pick = None
                for cap in CAPS:
                    if cap < floor:
                        break
                    a = rows[g].get("v16?WAVE_TOWER_HP=%d" % cap)
                    if int(num(a, "towersAtContact")) >= 2:
                        pick = a
                        break
                if pick is None:
                    pick = rows[g]["v16?WAVE_TOWER_HP=%d" % floor]
            d49.append(kd49(pick) - kd49(c))
        print("v16's own 266 scripts, floor %d late=1: kd 0-49 %+.2f +- %.2f" % ((floor,) + ms(d49)))


main()
