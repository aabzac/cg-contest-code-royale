"""Designer late_big: the orchestrator's proxy scan (arms of v17's parameters on the v11-v16 scripts) split by the class of
the script: enemy giant barracks built before turn 70, later, or never (from the ArenaProbe events of v12-v16's games).
Context only beyond turn ~75: the opponent's queen plays her record. Each arm less the control v17, paired by script."""
import csv
import math
import sys

STUDY = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study"
PROBES = ["gold-v13-2026-11-09/probe-v12", "gold-v14-2026-11-10/probe-v13", "gold-v15-2026-11-11/probe-v14", "gold-v16-2026-11-14/probe-v15", "gold-v17-2026-11-14/probe-v16"]
SCAN = "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/scan/proxy-dev.csv"
ARMS = ["current?BARRACKS=1", "current?BARRACKS_AFTER_TOWERS=5", "current?BARRACKS_AFTER_TOWERS=3", "current?MAX_TOWERS=8", "current?MAX_TOWERS=5",
        "current?TOWER_HP=800", "current?DEAD_MINE=0", "current?TRAIN_SYNC=0", "current?INCOME_TARGET=2", "current?INCOME_TARGET=4", "current?LADDER_CLEAR=800",
        "current?THREAT_TOWERS_NEAR=1", "current?SITE_NEAR=100"]


def mean_ci(xs):
    n = len(xs)
    if n == 0:
        return float("nan"), float("nan")
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    return m, 1.96 * sd / math.sqrt(n)


def f(r, k):
    try:
        return float(r[k])
    except (ValueError, KeyError):
        return 0.0


def main():
    gb = {}
    seen = set()
    for p in PROBES:
        with open(STUDY + "/" + p + "/events.csv", newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                seen.add(r["gid"])
                if r["us"] == "0" and r["event"] == "built" and r["kind"] == "BARRACKS-G":
                    t = int(r["t"])
                    if r["gid"] not in gb or t < gb[r["gid"]]:
                        gb[r["gid"]] = t
    rows = {}
    with open(SCAN, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["bot"] == "v17" or r["bot"] in ARMS:
                rows[(r["gid"], r["bot"])] = r
    gids = sorted(g for (g, b) in rows if b == "v17" and g in seen)
    cls = {"early": [g for g in gids if g in gb and gb[g] < 70], "late": [g for g in gids if g in gb and gb[g] >= 70], "none": [g for g in gids if g not in gb]}
    print("scripts with probe events: %d of %d in the scan; enemy giant barracks before turn 70: %d, later: %d, never: %d" % (
        len(gids), len({g for (g, b) in rows if b == "v17"}), len(cls["early"]), len(cls["late"]), len(cls["none"])))
    for name in ("early", "late", "none"):
        gs = cls[name]
        c = [rows[(g, "v17")] for g in gs]
        dv = sorted(int(f(r, "diverge")) if r["diverge"] not in ("", "-1") else 999 for r in c)
        print("  control v17 on %-5s (n %3d): kd 0-49 %.2f, 50-99 %.2f, 100-149 %.2f, 150-199 %.2f, 200-249 %.2f; hp100 %.1f hp150 %.1f hp200 %.1f; ends at 0 HP in %d (%.0f %%); script diverged before turn 100 in %.0f %%, before 150 in %.0f %%" % (
            name, len(gs), sum(f(r, "kd0") + f(r, "kd25") for r in c) / len(c), sum(f(r, "kd50") + f(r, "kd75") for r in c) / len(c),
            sum(f(r, "kd100") for r in c) / len(c), sum(f(r, "kd150") for r in c) / len(c), sum(f(r, "kd200") for r in c) / len(c),
            sum(f(r, "hp100") for r in c) / len(c), sum(f(r, "hp150") for r in c) / len(c), sum(f(r, "hp200") for r in c) / len(c),
            sum(1 for r in c if f(r, "hpEnd") <= 0), 100.0 * sum(1 for r in c if f(r, "hpEnd") <= 0) / len(c),
            100.0 * sum(1 for d in dv if d < 100) / len(dv), 100.0 * sum(1 for d in dv if d < 150) / len(dv)))
    for arm in ARMS:
        print(arm)
        for name in ("early", "late", "none"):
            gs = [g for g in cls[name] if (g, arm) in rows]
            if not gs:
                continue
            d = lambda keys: mean_ci([sum(f(rows[(g, arm)], k) for k in keys) - sum(f(rows[(g, "v17")], k) for k in keys) for g in gs])  # noqa: E731
            a, b, c2, e, h = d(["kd0", "kd25"]), d(["kd50", "kd75"]), d(["kd100", "kd150"]), d(["kd200"]), d(["hpEnd"])
            dl = d(["dealt100", "dealt150", "dealt200"])
            deaths_arm = sum(1 for g in gs if f(rows[(g, arm)], "hpEnd") <= 0)
            deaths_ctl = sum(1 for g in gs if f(rows[(g, "v17")], "hpEnd") <= 0)
            print("   %-5s n %3d: kd 0-49 %+.2f +- %.2f | 50-99 %+.2f +- %.2f | 100-199 %+.2f +- %.2f | 200-249 %+.2f +- %.2f | hp at the end %+.2f +- %.2f | ends at 0 HP %d vs %d | dealt 100-249 %+.2f +- %.2f" % (
                name, len(gs), a[0], a[1], b[0], b[1], c2[0], c2[1], e[0], e[1], h[0], h[1], deaths_arm, deaths_ctl, dl[0], dl[1]))


if __name__ == "__main__":
    main()
