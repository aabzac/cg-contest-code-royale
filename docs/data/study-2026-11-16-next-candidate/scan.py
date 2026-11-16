"""Arms of v18's parameters on the arena replay proxy (cgCounter), read by phase on the scripts still on the record.

Usage: python -B -I scan.py PROXY.csv OUT.txt [--control v18] [--versions v11,v12,...]

Each arm (a bot spec in the csv) is paired with the control by script (gid). Definitions follow tools/proxy_pair.py:
the HP lost to knights on turns 0-49 = kd0 + kd25, on 50-99 = kd50 + kd75, then kd100 (100-149), kd150 (150-199) and
kd200 (200-249); the divergence = the first turn the opponent's gold, structures or warnings leave the record.
- "all": every script (the opponent's recorded commands go on after a divergence; context from turn 50 on).
- "on the record": a phase is read only on the scripts whose opponent has not diverged before the phase's end, for the
  arm and for the control alike (the control is the recorded version on other versions' games, so it diverges too).
  The share kept is printed; the kept scripts are a selected set (those the arm changes least), so the reading is a
  check of direction, not a size.
Means over scripts, +- 1.96 SD / sqrt(n). dealt = the HP our knights take off the enemy queen on turns 0-99 (biased:
her recorded moves do not dodge new waves).
"""
import csv
import math
import sys

PHASES = [("0-49", ("kd0", "kd25"), 50), ("50-99", ("kd50", "kd75"), 100), ("100-149", ("kd100",), 150), ("150-199", ("kd150",), 200)]


def num(r, k):
    try:
        return float(r.get(k, ""))
    except ValueError:
        return 0.0


def mean_ci(xs):
    n = len(xs)
    if n == 0:
        return float("nan"), float("nan")
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    return m, 1.96 * sd / math.sqrt(n)


def on_record(r, end):
    d = num(r, "diverge")
    return r.get("diverge", "") in ("", "-1") or d < 0 or d >= end


def main():
    path, out = sys.argv[1], sys.argv[2]
    control, versions = "v18", None
    a = sys.argv[3:]
    for i, x in enumerate(a):
        if x == "--control":
            control = a[i + 1]
        if x == "--versions":
            versions = set(a[i + 1].split(","))
    rows, bots = {}, []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if versions and r["version"] not in versions:
                continue
            rows[(r["gid"], r["bot"])] = r
            if r["bot"] not in bots:
                bots.append(r["bot"])
    gids = sorted({g for g, b in rows if b == control})
    L = ["Arms of v18's parameters on the replay proxy: each arm less the control %s, paired by script (docs/data/study-2026-11-16-next-candidate/scan.py)." % control,
         "Scripts: %d (%s). kd = HP our queen loses to knights; negative = the arm loses less. Each phase: all scripts | on the record (share kept)." % (
             len(gids), ",".join(sorted({rows[(g, control)]["version"] for g in gids}))), ""]
    head = "%-36s %5s  %-16s %6s  " % ("arm", "n", "kd 0-49 all", "div50")
    for name, _, _ in PHASES[1:]:
        head += "%-44s " % ("kd %s: all | on the record (kept)" % name)
    head += "%-16s %-16s" % ("dealt 0-99", "kd 200-249 all")
    L.append(head)
    table = []
    for b in bots:
        if b == control:
            continue
        pairs = [(rows[(g, b)], rows[(g, control)]) for g in gids if (g, b) in rows]
        if not pairs:
            continue
        cells = []
        m0, c0 = mean_ci([sum(num(x, k) for k in PHASES[0][1]) - sum(num(y, k) for k in PHASES[0][1]) for x, y in pairs])
        div50 = sum(1 for x, _ in pairs if not on_record(x, 50)) / float(len(pairs))
        line = "%-36s %5d  %+6.2f +- %-6.2f %5.1f%%  " % (b, len(pairs), m0, c0, 100 * div50)
        for name, keys, end in PHASES[1:]:
            ma, ca = mean_ci([sum(num(x, k) for k in keys) - sum(num(y, k) for k in keys) for x, y in pairs])
            kept = [(x, y) for x, y in pairs if on_record(x, end) and on_record(y, end)]
            mk, ck = mean_ci([sum(num(x, k) for k in keys) - sum(num(y, k) for k in keys) for x, y in kept])
            line += "%+6.2f +- %-5.2f | %+6.2f +- %-5.2f (%4.1f%%)     " % (ma, ca, mk, ck, 100.0 * len(kept) / len(pairs))
        md, cd = mean_ci([sum(num(x, k) for k in ("dealt0", "dealt25", "dealt50", "dealt75")) - sum(num(y, k) for k in ("dealt0", "dealt25", "dealt50", "dealt75")) for x, y in pairs])
        m2, c2 = mean_ci([num(x, "kd200") - num(y, "kd200") for x, y in pairs])
        line += "%+6.2f +- %-6.2f %+6.2f +- %-6.2f" % (md, cd, m2, c2)
        table.append((m0, line))
    for _, line in table:
        L.append(line)
    ctrl = [rows[(g, control)] for g in gids]
    L.append("")
    L.append("control %s on these scripts: kd 0-49 %.2f, 50-99 %.2f, 100-149 %.2f, 150-199 %.2f, 200-249 %.2f; its opponent diverged before turn 50 / 100 / 150 / 200 in %.1f / %.1f / %.1f / %.1f %%" % (
        control, sum(num(r, "kd0") + num(r, "kd25") for r in ctrl) / len(ctrl), sum(num(r, "kd50") + num(r, "kd75") for r in ctrl) / len(ctrl),
        sum(num(r, "kd100") for r in ctrl) / len(ctrl), sum(num(r, "kd150") for r in ctrl) / len(ctrl), sum(num(r, "kd200") for r in ctrl) / len(ctrl),
        100.0 * sum(1 for r in ctrl if not on_record(r, 50)) / len(ctrl), 100.0 * sum(1 for r in ctrl if not on_record(r, 100)) / len(ctrl),
        100.0 * sum(1 for r in ctrl if not on_record(r, 150)) / len(ctrl), 100.0 * sum(1 for r in ctrl if not on_record(r, 200)) / len(ctrl)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
