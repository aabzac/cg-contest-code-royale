"""The replay proxy on a version's own scripts: the recorded version beside another version played by the proxy, by
phase and at the script's end. The check of the "home-script" bias of the study of 2026-11-17: each version looks worse
than the other one on its own recorded games, so a death count on own scripts says nothing of the other version.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-17-next-candidate/home.py OUT.txt

Inputs: replays/study/gold-v19-2026-11-16/forward.csv (cgCounter with v18 and v19 on v19's own Gold games, the forward
check of the train-near experiment; the bot v19 there repeats the record) and
replays/study/next-candidate-2026-11-17/proxy-all.csv (the bots v19 and v18 on v18's own Gold games; the bot v18 there
repeats the record). hpEnd: our queen's HP when the script ends; a death: hpEnd <= 0; on the record: the opponent's
gold, structures and warnings have not left the record before the script's end.
"""
import csv
import math
import sys


def num(r, k):
    try:
        return float(r[k])
    except (ValueError, KeyError):
        return 0.0


def ci(xs):
    m = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    return m, 1.96 * sd / math.sqrt(len(xs))


def to_end(r):
    return r["diverge"] in ("", "-1") or num(r, "diverge") < 0 or num(r, "diverge") >= num(r, "turns")


def side(path, version, home, other, L):
    rows = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["version"] == version and r["bot"] in (home, other):
                rows[(r["gid"], r["bot"])] = r
    pairs = [(rows[(g, home)], rows[(g, other)]) for g in sorted({g for g, _ in rows}) if (g, home) in rows and (g, other) in rows]
    L.append("%s's own %d scripts: the recorded %s beside the proxy's %s" % (version, len(pairs), home, other))
    for name, keys in (("turns 0-49", ("kd0", "kd25")), ("50-99", ("kd50", "kd75")), ("100-149", ("kd100",)), ("150-199", ("kd150",)), ("200-249", ("kd200",))):
        m, c = ci([sum(num(a, k) for k in keys) - sum(num(b, k) for k in keys) for a, b in pairs])
        L.append("  HP to knights, %-10s recorded %5.2f, the proxy's %s %5.2f, recorded less proxy %+.2f +- %.2f"
                 % (name + ":", sum(sum(num(a, k) for k in keys) for a, _ in pairs) / len(pairs), other, sum(sum(num(b, k) for k in keys) for _, b in pairs) / len(pairs), m, c))
    m, c = ci([num(a, "hpEnd") - num(b, "hpEnd") for a, b in pairs])
    L.append("  hpEnd: recorded %.2f, the proxy's %s %.2f, recorded less proxy %+.2f +- %.2f"
             % (sum(num(a, "hpEnd") for a, _ in pairs) / len(pairs), other, sum(num(b, "hpEnd") for _, b in pairs) / len(pairs), m, c))
    da, db = sum(num(a, "hpEnd") <= 0 for a, _ in pairs), sum(num(b, "hpEnd") <= 0 for _, b in pairs)
    both = sum(num(a, "hpEnd") <= 0 and num(b, "hpEnd") <= 0 for a, b in pairs)
    rec = [(a, b) for a, b in pairs if to_end(b)]
    L.append("  deaths: recorded %d, the proxy's %s %d (both %d); on the scripts the proxy's %s leaves on the record to the end (%d): %d and %d"
             % (da, other, db, both, other, len(rec), sum(num(a, "hpEnd") <= 0 for a, _ in rec), sum(num(b, "hpEnd") <= 0 for _, b in rec)))
    L.append("")


def main():
    out = sys.argv[1]
    L = ["The replay proxy on a version's own scripts (docs/data/study-2026-11-17-next-candidate/home.py).", ""]
    side("replays/study/gold-v19-2026-11-16/forward.csv", "v19", "v19", "v18", L)
    side("replays/study/next-candidate-2026-11-17/proxy-all.csv", "v18", "v18", "v19", L)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
