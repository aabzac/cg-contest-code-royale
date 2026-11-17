"""Arms on the arena replay proxy (cgCounter), read by phase and at the script's end, on all scripts and on those still
on the record (the scan of the study of 2026-11-16 with the end of the script added).

Usage: python -B -I scan.py PROXY.csv OUT.txt [--control v19] [--versions v11,v12,...] [--opps name,name,...]
                                              [--bots spec,spec,...] [--title TEXT] [--gids FILE | --not-gids FILE]

--gids FILE keeps the scripts whose game id is a line of FILE (--not-gids: the others); giant-gids.txt lists the games
where a player built a giant barracks (grep -l BARRACKS-GIANT over the replay files).

Each arm (a bot spec in the csv) is paired with the control by script (gid). Definitions follow tools/proxy_pair.py:
the HP lost to knights on turns 0-49 = kd0 + kd25, on 50-99 = kd50 + kd75, then kd100 (100-149), kd150 (150-199) and
kd200 (200-249); the divergence = the first turn the opponent's gold, structures or warnings leave the record.
- "all": every script (the opponent's recorded commands go on after a divergence; context from turn 50 on).
- "on the record": a phase is read only on the scripts whose opponent has not diverged before the phase's end, for the
  arm and for the control alike. The share kept is printed; the kept scripts are a selected set (those the arm changes
  least), so the reading is a check of direction, not a size.
- the end: hpEnd is our queen's HP when the script ends (the recorded game's last turn, or her death before it); a
  death is hpEnd <= 0. A script ends where the recorded game ended, so a queen who outlives a recorded death is alive
  at that turn only. "rec": the scripts on the record to the end for the arm and the control.
Means over scripts, +- 1.96 SD / sqrt(n). A proxy of the defence: the HP our knights deal is biased (the recorded queen
does not dodge), and the recorded opponent does not answer what the arm changes.
"""
import csv
import math
import sys

PHASES = [("0-49", ("kd0", "kd25"), 50), ("50-99", ("kd50", "kd75"), 100), ("100-149", ("kd100",), 150), ("150-199", ("kd150",), 200), ("200-249", ("kd200",), 250)]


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


def to_end(r):
    return on_record(r, num(r, "turns"))


def opt(a, name, default=None):
    return a[a.index(name) + 1] if name in a else default


def main():
    path, out = sys.argv[1], sys.argv[2]
    a = sys.argv[3:]
    control = opt(a, "--control", "v19")
    versions = set(opt(a, "--versions", "").split(",")) - {""}
    opps = set(opt(a, "--opps", "").split(",")) - {""}
    only = [b for b in opt(a, "--bots", "").split(",") if b]
    title = opt(a, "--title", "Arms on the replay proxy")
    keep = set(open(opt(a, "--gids"), encoding="utf-8").read().split()) if "--gids" in a else None
    drop = set(open(opt(a, "--not-gids"), encoding="utf-8").read().split()) if "--not-gids" in a else None
    rows, bots = {}, []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if versions and r["version"] not in versions:
                continue
            if opps and (r["opp"] or "(boss)") not in opps:
                continue
            if (keep is not None and r["gid"] not in keep) or (drop is not None and r["gid"] in drop):
                continue
            rows[(r["gid"], r["bot"])] = r
            if r["bot"] not in bots:
                bots.append(r["bot"])
    gids = sorted({g for g, b in rows if b == control})
    L = ["%s: each arm less the control %s, paired by script (docs/data/study-2026-11-17-next-candidate/scan.py)." % (title, control),
         "Scripts: %d (%s%s). kd = HP our queen loses to knights; negative = the arm loses less. Each phase: all scripts | on the record (share kept)."
         % (len(gids), ",".join(sorted({rows[(g, control)]["version"] for g in gids})), "; opponents " + ",".join(sorted(opps)) if opps else ""), ""]
    head = "%-46s %5s  %-15s %6s  " % ("arm", "n", "kd 0-49 all", "div50")
    for name, _, _ in PHASES[1:]:
        head += "%-37s " % ("kd %s: all | rec (kept)" % name)
    head += "%-15s %-28s %-30s" % ("hpEnd all", "deaths arm/ctrl (only arm, only ctrl)", "rec to the end: n, hpEnd, deaths arm/ctrl")
    L.append(head)
    for b in bots:
        if b == control or (only and b not in only):
            continue
        pairs = [(rows[(g, b)], rows[(g, control)]) for g in gids if (g, b) in rows]
        if not pairs:
            continue
        m0, c0 = mean_ci([sum(num(x, k) for k in PHASES[0][1]) - sum(num(y, k) for k in PHASES[0][1]) for x, y in pairs])
        div50 = sum(1 for x, _ in pairs if not on_record(x, 50)) / float(len(pairs))
        line = "%-46s %5d  %+6.2f +- %-5.2f %5.1f%%  " % (b, len(pairs), m0, c0, 100 * div50)
        for name, keys, end in PHASES[1:]:
            ma, ca = mean_ci([sum(num(x, k) for k in keys) - sum(num(y, k) for k in keys) for x, y in pairs])
            kept = [(x, y) for x, y in pairs if on_record(x, end) and on_record(y, end)]
            mk, ck = mean_ci([sum(num(x, k) for k in keys) - sum(num(y, k) for k in keys) for x, y in kept])
            line += "%+5.2f +- %-4.2f | %+5.2f +- %-4.2f (%2.0f%%)   " % (ma, ca, mk, ck, 100.0 * len(kept) / len(pairs))
        mh, ch = mean_ci([num(x, "hpEnd") - num(y, "hpEnd") for x, y in pairs])
        da, dc = sum(num(x, "hpEnd") <= 0 for x, _ in pairs), sum(num(y, "hpEnd") <= 0 for _, y in pairs)
        oa = sum(num(x, "hpEnd") <= 0 < num(y, "hpEnd") for x, y in pairs)
        oc = sum(num(y, "hpEnd") <= 0 < num(x, "hpEnd") for x, y in pairs)
        rec = [(x, y) for x, y in pairs if to_end(x) and to_end(y)]
        mr, cr = mean_ci([num(x, "hpEnd") - num(y, "hpEnd") for x, y in rec])
        line += "%+5.2f +- %-5.2f %4d / %-4d (%3d, %3d)              %4d, %+5.2f +- %-4.2f, %3d / %-3d" % (
            mh, ch, da, dc, oa, oc, len(rec), mr, cr, sum(num(x, "hpEnd") <= 0 for x, _ in rec), sum(num(y, "hpEnd") <= 0 for _, y in rec))
        L.append(line)
    ctrl = [rows[(g, control)] for g in gids]
    L.append("")
    L.append("control %s on these scripts: kd 0-49 %.2f, 50-99 %.2f, 100-149 %.2f, 150-199 %.2f, 200-249 %.2f; hpEnd %.2f, deaths %d; its opponent diverged before turn 50 / 100 / 150 / 200 / the end in %.1f / %.1f / %.1f / %.1f / %.1f %%"
             % (control, sum(num(r, "kd0") + num(r, "kd25") for r in ctrl) / len(ctrl), sum(num(r, "kd50") + num(r, "kd75") for r in ctrl) / len(ctrl),
                sum(num(r, "kd100") for r in ctrl) / len(ctrl), sum(num(r, "kd150") for r in ctrl) / len(ctrl), sum(num(r, "kd200") for r in ctrl) / len(ctrl),
                sum(num(r, "hpEnd") for r in ctrl) / len(ctrl), sum(num(r, "hpEnd") <= 0 for r in ctrl),
                100.0 * sum(1 for r in ctrl if not on_record(r, 50)) / len(ctrl), 100.0 * sum(1 for r in ctrl if not on_record(r, 100)) / len(ctrl),
                100.0 * sum(1 for r in ctrl if not on_record(r, 150)) / len(ctrl), 100.0 * sum(1 for r in ctrl if not on_record(r, 200)) / len(ctrl),
                100.0 * sum(1 for r in ctrl if not to_end(r)) / len(ctrl)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
