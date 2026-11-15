"""Breakdown of chosen proxy arms: by era of scripts, by the control's first-wave state, on undiverged scripts.

python -B -I breakdown.py CSV CONTROL ARM [ARM ...]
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


def mci(xs):
    n = len(xs)
    if n == 0:
        return float("nan"), float("nan")
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    return m, 1.96 * sd / math.sqrt(n)


def kd49(r):
    return num(r, "kd0") + num(r, "kd25")


def kd99(r):
    return kd49(r) + num(r, "kd50") + num(r, "kd75")


def main():
    path, control = sys.argv[1], sys.argv[2]
    arms = sys.argv[3:]
    rows = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[r["bot"]][r["gid"]] = r
    ctrl = rows[control]
    for arm in arms:
        a = rows[arm]
        gids = [g for g in ctrl if g in a]
        d = {g: kd49(a[g]) - kd49(ctrl[g]) for g in gids}
        d99 = {g: kd99(a[g]) - kd99(ctrl[g]) for g in gids}
        print("=== %s less %s: %d scripts" % (arm, control, len(gids)))
        m, ci = mci(list(d.values()))
        m2, ci2 = mci(list(d99.values()))
        print("  all: kd 0-49 %+.2f +- %.2f ; kd 0-99 %+.2f +- %.2f" % (m, ci, m2, ci2))
        neg = sum(v < 0 for v in d.values())
        pos = sum(v > 0 for v in d.values())
        print("  scripts where the arm loses less on 0-49: %d (%.0f %%), more: %d (%.0f %%), the same: %d" % (
            neg, 100.0 * neg / len(gids), pos, 100.0 * pos / len(gids), len(gids) - neg - pos))
        print("  mean saving where less: %.2f ; mean cost where more: %.2f" % (
            sum(v for v in d.values() if v < 0) / max(1, neg), sum(v for v in d.values() if v > 0) / max(1, pos)))
        # undiverged
        und = [g for g in gids if not (0 <= int(num(a[g], "diverge")) < 50) and not (0 <= int(num(ctrl[g], "diverge")) < 50)]
        m, ci = mci([d[g] for g in und])
        print("  undiverged before t50 in both (%d): kd 0-49 %+.2f +- %.2f" % (len(und), m, ci))
        # by era
        for ver in sorted({ctrl[g]["version"] for g in gids}):
            sub = [g for g in gids if ctrl[g]["version"] == ver]
            m, ci = mci([d[g] for g in sub])
            m2, ci2 = mci([d99[g] for g in sub])
            print("  scripts of %s (%3d): kd 0-49 %+.2f +- %.2f ; 0-99 %+.2f +- %.2f" % (ver, len(sub), m, ci, m2, ci2))
        # by the control's towers at first contact and its loss
        for name, f in (("control met the wave with <=1 tower", lambda r: num(r, "towersAtContact") <= 1),
                        ("control met the wave with >=2 towers", lambda r: num(r, "towersAtContact") >= 2),
                        ("control lost >=10 HP on 0-49", lambda r: kd49(r) >= 10),
                        ("control lost <=2 HP on 0-49", lambda r: kd49(r) <= 2),
                        ("first contact before turn 22", lambda r: 0 <= num(r, "firstContact") < 22),
                        ("first contact turns 22-27", lambda r: 22 <= num(r, "firstContact") <= 27),
                        ("first contact after turn 27", lambda r: num(r, "firstContact") > 27)):
            sub = [g for g in gids if f(ctrl[g])]
            m, ci = mci([d[g] for g in sub])
            print("  %-38s (%4d, control %.2f): %+.2f +- %.2f" % (name, len(sub), sum(kd49(ctrl[g]) for g in sub) / max(1, len(sub)), m, ci))
        # towers at contact and contact turn under the arm
        print("  towers at first contact: control %.2f, arm %.2f ; first contact turn: control %.1f, arm %.1f ; HP at turn 50: control %.2f, arm %.2f ; dealt 0-49: control %.2f, arm %.2f" % (
            sum(num(ctrl[g], "towersAtContact") for g in gids) / len(gids), sum(num(a[g], "towersAtContact") for g in gids) / len(gids),
            sum(num(ctrl[g], "firstContact") for g in gids) / len(gids), sum(num(a[g], "firstContact") for g in gids) / len(gids),
            sum(num(ctrl[g], "hp50") for g in gids) / len(gids), sum(num(a[g], "hp50") for g in gids) / len(gids),
            sum(num(ctrl[g], "dealt0") + num(ctrl[g], "dealt25") for g in gids) / len(gids),
            sum(num(a[g], "dealt0") + num(a[g], "dealt25") for g in gids) / len(gids)))


if __name__ == "__main__":
    main()
