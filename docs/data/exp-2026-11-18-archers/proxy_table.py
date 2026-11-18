"""The experiment's arms on the replay proxy, as the bar reads them: each arm paired with the control by script.

Usage (from the repository root of the worktree):
  python -B -I docs/data/exp-2026-11-18-archers/proxy_table.py PROXY.csv OUT.txt [--control v21] [--only VERSION[,VERSION...]]
                                                               [--versus ARM:ARM ...]

PROXY.csv is cgCounter's (proxy.sh, screen.sh). A script is one recorded game and seat. --only keeps the scripts of the
named versions (the csv's version column). An arm's changed scripts are those where its row differs from the control's
in any measured column (for the archers: the scripts where the opponent builds a giant barracks). The differences are
the arm less the control with a 95 % interval over scripts (1.96 SD / sqrt n):
- the HP to knights on turns 0-49 over all scripts (G6's first measure) and the share of the contact turns of turns 0-99
  spent inside an own tower's range, pooled over the scripts (G6's second);
- on the changed scripts: the HP to knights on turns 50-99 and from turn 100 on, the queen's HP at the script's end, the
  damage dealt from turn 50 on (biased: the recorded enemy queen does not dodge new waves);
- the deaths (the queen's HP at the end 0 or less), with those only one of the two has;
- the scripts where the opponent's recorded commands leave the record before turn 50 with the arm.
The giant users are the opponents who trained giants against the play in Gold (the study of 2026-11-18, giants.txt).
--versus A:B pairs arm A with arm B the same way (the scripts where the two differ).
"""
import csv
import math
import sys
from collections import defaultdict

CMP = ["kd0", "kd25", "kd50", "kd75", "kd100", "kd150", "kd200", "td0", "td25", "td50", "td75", "td100", "td150", "td200", "hp25", "hp50", "hp75", "hp100", "hp150",
       "hp200", "hpEnd", "oppHpEnd", "firstContact", "towersAtContact", "firstRelease", "turns"]
MID = ("kd50", "kd75")
LATE = ("kd100", "kd150", "kd200")
DEALT = ("dealt50", "dealt75", "dealt100", "dealt150", "dealt200")
USERS = {"Nagatsuka_Akiya", "ChuOkupai", "yoyo_305", "YALOKGAR", "PACO_SponQy", "Temba", "IFleeXyZz"}


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def ci(d):
    n = len(d)
    if n == 0:
        return float("nan"), float("nan")
    mu = sum(d) / n
    sd = math.sqrt(sum((x - mu) ** 2 for x in d) / (n - 1)) if n > 1 else 0.0
    return mu, 1.96 * sd / math.sqrt(n)


def pm(v):
    return "%+.2f +- %.2f" % v


def cover(rows):
    c = sum(f(r[k]) for r in rows for k in ("c0", "c25", "c50", "c75"))
    cc = sum(f(r[k]) for r in rows for k in ("cc0", "cc25", "cc50", "cc75"))
    return 100.0 * cc / c if c else float("nan")


def block(title, pairs, base="control"):
    ch = [(x, y) for x, y in pairs if any(x[k] != y[k] for k in CMP)]
    L = ["== %s: %d scripts, %d changed (%.1f %%)" % (title, len(pairs), len(ch), 100.0 * len(ch) / max(1, len(pairs)))]
    L.append("  all scripts: HP to knights on turns 0-49 %s; contact turns of turns 0-99 under an own tower: %s %.2f %%, arm %.2f %%; deaths: %s %d, arm %d; "
             "the opponent's script off the record before turn 50 with the arm: %d (%.1f %%)" % (
                 pm(ci([f(y["kd0"]) + f(y["kd25"]) - f(x["kd0"]) - f(x["kd25"]) for x, y in pairs])), base, cover([x for x, _ in pairs]), cover([y for _, y in pairs]),
                 base, sum(1 for x, _ in pairs if f(x["hpEnd"]) <= 0), sum(1 for _, y in pairs if f(y["hpEnd"]) <= 0),
                 sum(1 for _, y in pairs if 0 <= f(y["diverge"]) < 50), 100.0 * sum(1 for _, y in pairs if 0 <= f(y["diverge"]) < 50) / max(1, len(pairs))))
    for name, sub in (("the changed scripts", ch), ("  of them against the giant users", [(x, y) for x, y in ch if x["opp"] in USERS])):
        if len(sub) < 2:
            continue
        L.append("  %s (%d): the queen's HP at the script's end %s; HP to knights on turns 50-99 %s, from turn 100 %s; dealt from turn 50 (biased) %s; "
                 "deaths: %s %d, arm %d (only the %s %d, only the arm %d)" % (
                     name, len(sub), pm(ci([f(y["hpEnd"]) - f(x["hpEnd"]) for x, y in sub])), pm(ci([sum(f(y[k]) - f(x[k]) for k in MID) for x, y in sub])),
                     pm(ci([sum(f(y[k]) - f(x[k]) for k in LATE) for x, y in sub])), pm(ci([sum(f(y[k]) - f(x[k]) for k in DEALT) for x, y in sub])),
                     base, sum(1 for x, _ in sub if f(x["hpEnd"]) <= 0), sum(1 for _, y in sub if f(y["hpEnd"]) <= 0), base,
                     sum(1 for x, y in sub if f(x["hpEnd"]) <= 0 < f(y["hpEnd"])), sum(1 for x, y in sub if f(y["hpEnd"]) <= 0 < f(x["hpEnd"]))))
    return L


def main():
    path, out = sys.argv[1], sys.argv[2]
    control = sys.argv[sys.argv.index("--control") + 1] if "--control" in sys.argv else "v21"
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    versus = [a for a in sys.argv[sys.argv.index("--versus") + 1:] if not a.startswith("--")] if "--versus" in sys.argv else []
    rows = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if only is None or r["version"] in only:
                rows[(r["gid"], r["seat"])][r["bot"]] = r
    arms = sorted({b for d in rows.values() for b in d} - {control})
    L = ["The experiment's arms on the replay proxy (docs/data/exp-2026-11-18-archers/proxy_table.py): %d scripts%s, control %s." % (
        len(rows), " of " + ", ".join(sorted(only)) if only else "", control), ""]
    for arm in arms:
        L += block("%s less %s" % (arm, control), [(d[control], d[arm]) for d in rows.values() if control in d and arm in d]) + [""]
    for v in versus:
        a, b = v.split(":")
        a, b = "current?" + a.replace(",", ";"), "current?" + b.replace(",", ";")
        L += block("%s less %s" % (a, b), [(d[b], d[a]) for d in rows.values() if a in d and b in d], base="second arm") + [""]
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
