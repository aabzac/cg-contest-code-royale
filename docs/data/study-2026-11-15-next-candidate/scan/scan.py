"""One-at-a-time sensitivity of v17's parameters on the arena replay proxy (cgCounter).

Usage: python -B -I scan.py PROXY.csv OUT.txt [--control v17] [--versions v11,v12,...]

Each arm (a bot spec in the csv) is paired with the control by script (gid). Definitions follow tools/proxy_pair.py:
HP lost to knights on turns 0-49 = kd0 + kd25, on 0-99 = kd0 + kd25 + kd50 + kd75; the cover = cc / c pooled over the
scripts on turns 0-99 (contact turns with the queen inside an own tower's range); the divergence = the opponent's
script left the record before turn 50. Means over scripts, +- 1.96 SD / sqrt(n).
"""
import csv
import math
import os
import sys

PH = (0, 25, 50, 75, 100, 150, 200)


def num(r, k):
    v = r.get(k, "")
    try:
        return float(v)
    except ValueError:
        return 0.0


def mean_ci(xs):
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    return m, 1.96 * sd / math.sqrt(n)


def main():
    path, out = sys.argv[1], sys.argv[2]
    control = "v17"
    versions = None
    a = sys.argv[3:]
    for i, x in enumerate(a):
        if x == "--control":
            control = a[i + 1]
        if x == "--versions":
            versions = set(a[i + 1].split(","))
    rows = {}
    bots = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if versions and r["version"] not in versions:
                continue
            rows[(r["gid"], r["bot"])] = r
            if r["bot"] not in bots:
                bots.append(r["bot"])
    gids = sorted({g for g, b in rows if b == control})
    lines = []
    lines.append("Sensitivity of v17's parameters on the replay proxy: each arm less the control %s, paired by script." % control)
    lines.append("Scripts: %d (%s). kd = HP our queen loses to knights; negative = the arm loses less." % (
        len(gids), ",".join(sorted({rows[(g, control)]["version"] for g in gids}))))
    lines.append("cover = share of contact turns (turns 0-99) inside an own tower's range, points; div50 = share of the arm's")
    lines.append("scripts where the opponent left its record before turn 50 (G6 is not read at 20 % or more); changed = share of")
    lines.append("scripts where any phase's kd, contact turns or the HP at turn 50/100 differ from the control's;")
    lines.append("dealt = HP our knights take off the enemy queen on turns 0-99 (biased: her recorded moves do not dodge new waves).")
    lines.append("")
    hdr = "%-28s %5s %16s %16s %16s %8s %7s %8s %14s %16s" % (
        "arm", "n", "kd 0-49", "kd 0-99", "kd 50-99", "cover", "div50", "changed", "dealt 0-99", "kd 100-249 (ctx)")
    lines.append(hdr)
    res = []
    c_c = sum(num(rows[(g, control)], "c%d" % p) for g in gids for p in (0, 25, 50, 75))
    c_cc = sum(num(rows[(g, control)], "cc%d" % p) for g in gids for p in (0, 25, 50, 75))
    base49 = mean_ci([num(rows[(g, control)], "kd0") + num(rows[(g, control)], "kd25") for g in gids])
    base99 = mean_ci([sum(num(rows[(g, control)], "kd%d" % p) for p in (0, 25, 50, 75)) for g in gids])
    for b in bots:
        if b == control:
            continue
        d49, d99, d5099, dd, dlate = [], [], [], [], []
        ac = acc = 0.0
        div = changed = 0
        n = 0
        for g in gids:
            r = rows.get((g, b))
            if r is None:
                continue
            c = rows[(g, control)]
            n += 1
            e49 = (num(r, "kd0") + num(r, "kd25")) - (num(c, "kd0") + num(c, "kd25"))
            e5099 = (num(r, "kd50") + num(r, "kd75")) - (num(c, "kd50") + num(c, "kd75"))
            d49.append(e49)
            d5099.append(e5099)
            d99.append(e49 + e5099)
            dlate.append(sum(num(r, "kd%d" % p) - num(c, "kd%d" % p) for p in (100, 150, 200)))
            dd.append(sum(num(r, "dealt%d" % p) - num(c, "dealt%d" % p) for p in (0, 25, 50, 75)))
            ac += sum(num(r, "c%d" % p) for p in (0, 25, 50, 75))
            acc += sum(num(r, "cc%d" % p) for p in (0, 25, 50, 75))
            dv = int(num(r, "diverge"))
            if 0 <= dv < 50:
                div += 1
            if any(r.get(k) != c.get(k) for k in ["kd%d" % p for p in PH] + ["c%d" % p for p in PH] + ["hp50", "hp100"]):
                changed += 1
        if n < 2:
            continue
        cover = 100.0 * (acc / ac - c_cc / c_c) if ac > 0 and c_c > 0 else float("nan")
        res.append((mean_ci(d49), b, n, mean_ci(d99), mean_ci(d5099), cover, 100.0 * div / n, 100.0 * changed / n,
                    mean_ci(dd), mean_ci(dlate)))
    res.sort()
    for (m49, b, n, m99, m5099, cover, div, changed, mdd, mlate) in res:
        lines.append("%-28s %5d %+7.2f +- %4.2f %+7.2f +- %4.2f %+7.2f +- %4.2f %+8.2f %6.1f%% %7.1f%% %+6.2f +- %4.2f %+7.2f +- %4.2f" % (
            b.replace("current?", ""), n, m49[0], m49[1], m99[0], m99[1], m5099[0], m5099[1], cover, div, changed,
            mdd[0], mdd[1], mlate[0], mlate[1]))
    lines.append("")
    lines.append("control %s: kd 0-49 %.2f +- %.2f, kd 0-99 %.2f +- %.2f, cover %.1f %%" % (
        control, base49[0], base49[1], base99[0], base99[1], 100.0 * c_cc / c_c if c_c else float("nan")))
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(tmp, out)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
