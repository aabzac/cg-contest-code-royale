"""The pilot arms on the replay proxy, read at the script's end and split by whose games the scripts are.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-18-after-v21/proxy_split.py PROXY.csv OUT.txt [--control v21] [--home v20]

PROXY.csv is cgCounter's (proxy.sh). A script is one recorded game and seat; an arm is paired with the control by script.
The changed scripts are those where the arm's row differs from the control's in any measured column (for the archers:
the scripts where the opponent builds a giant barracks). On them, the arm less the control, with a 95 % interval
(1.96 SD / sqrt n): the queen's HP at the script's end, the HP to knights from turn 100 on, the damage dealt from turn
50 on (biased: the recorded enemy queen does not dodge new waves), and the deaths (HP 0 or less at the end), with those
only one of the two has.

The split: the scripts of the home version are the control's own play (v21 commands as v20 in the games the rule of
the early barracks does not change), so the control stays on the record and dies where the recorded queen died, while
an arm that leaves the record meets commands recorded against another play; every other version looks better there
(docs/data/study-2026-11-17-next-candidate, proxy-home.txt). The third-party scripts (the other versions' games) carry
no such difference between the control and the arm. The giant users: the opponents who trained giants against v21.
"""
import csv
import math
import sys
from collections import defaultdict

CMP = ["kd0", "kd25", "kd50", "kd75", "kd100", "kd150", "kd200", "td0", "td25", "td50", "td75", "td100", "td150", "td200", "hp25", "hp50", "hp75", "hp100", "hp150",
       "hp200", "hpEnd", "oppHpEnd", "firstContact", "towersAtContact", "firstRelease", "turns"]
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
    mu = sum(d) / n
    sd = math.sqrt(sum((x - mu) ** 2 for x in d) / (n - 1)) if n > 1 else 0.0
    return mu, 1.96 * sd / math.sqrt(n)


def row(label, pairs, ch):
    he = ci([f(y["hpEnd"]) - f(x["hpEnd"]) for x, y in ch])
    late = ci([sum(f(y[k]) for k in LATE) - sum(f(x[k]) for k in LATE) for x, y in ch])
    early = ci([f(y["kd0"]) + f(y["kd25"]) - f(x["kd0"]) - f(x["kd25"]) for x, y in pairs])
    dealt = ci([sum(f(y[k]) for k in DEALT) - sum(f(x[k]) for k in DEALT) for x, y in ch])
    da = sum(1 for x, _ in ch if f(x["hpEnd"]) <= 0)
    db = sum(1 for _, y in ch if f(y["hpEnd"]) <= 0)
    oc = sum(1 for x, y in ch if f(x["hpEnd"]) <= 0 < f(y["hpEnd"]))
    oa = sum(1 for x, y in ch if f(y["hpEnd"]) <= 0 < f(x["hpEnd"]))
    return ("  %-44s %4d scripts, %3d changed; HP to knights on turns 0-49, all scripts %+.2f +- %.2f; on the changed: the queen's HP at the end %+.2f +- %.2f, HP to knights from turn 100 "
            "%+.2f +- %.2f, dealt from turn 50 (biased) %+.2f +- %.2f; deaths control %d, arm %d (only the control %d, only the arm %d)" % (
                label, len(pairs), len(ch), early[0], early[1], he[0], he[1], late[0], late[1], dealt[0], dealt[1], da, db, oc, oa))


def main():
    path, out = sys.argv[1], sys.argv[2]
    control = sys.argv[sys.argv.index("--control") + 1] if "--control" in sys.argv else "v21"
    home = sys.argv[sys.argv.index("--home") + 1] if "--home" in sys.argv else "v20"
    rows = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows[(r["gid"], r["seat"])][r["bot"]] = r
    arms = sorted({b for d in rows.values() for b in d} - {control})
    L = ["The pilot arms on the replay proxy by whose games the scripts are (docs/data/study-2026-11-18-after-v21/proxy_split.py): %d scripts, control %s, home version %s." % (
        len(rows), control, home)]
    for arm in arms:
        L += ["", "== %s" % arm]
        for name, ok in (("the third-party scripts (not %s's)" % home, lambda v: v != home), ("%s's scripts (the control's own play)" % home, lambda v: v == home), ("all scripts", lambda v: True)):
            pairs = [(d[control], d[arm]) for d in rows.values() if control in d and arm in d and ok(d[control]["version"])]
            ch = [(x, y) for x, y in pairs if any(x[k] != y[k] for k in CMP)]
            if len(ch) < 2:
                continue
            L.append(row(name, pairs, ch))
            users = [(x, y) for x, y in ch if x["opp"] in USERS]
            if len(users) >= 2:
                L.append(row("  of them against the giant users", users, users))
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
