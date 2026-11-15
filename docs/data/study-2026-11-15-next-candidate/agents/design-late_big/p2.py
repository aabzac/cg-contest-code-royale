"""Designer late_big: the proxy scan by script class, the end state: margin (our HP less hers at the end of the replay),
the replay's result, HP at turns 100/150/200, dealt by phase. Arms less the control v17, paired by script. Context only."""
import csv, math, sys
sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/design-late_big")
import p1

def f(r, k):
    try:
        return float(r[k])
    except (ValueError, KeyError):
        return 0.0

gb, seen = {}, set()
for p in p1.PROBES:
    with open(p1.STUDY + "/" + p + "/events.csv", newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            seen.add(r["gid"])
            if r["us"] == "0" and r["event"] == "built" and r["kind"] == "BARRACKS-G":
                t = int(r["t"])
                if r["gid"] not in gb or t < gb[r["gid"]]:
                    gb[r["gid"]] = t
ARMS = ["current?BARRACKS=1", "current?BARRACKS_AFTER_TOWERS=5", "current?BARRACKS_AFTER_TOWERS=3", "current?DEAD_MINE=0", "current?INCOME_TARGET=4", "current?INCOME_TARGET=2", "current?TRAIN_SYNC=0", "current?MAX_TOWERS=8"]
rows = {}
ends = {}
with open(p1.SCAN, newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        if r["bot"] == "v17" or r["bot"] in ARMS:
            rows[(r["gid"], r["bot"])] = r
            ends[r["end"]] = ends.get(r["end"], 0) + 1
print("end values:", ends)
gids = sorted(g for (g, b) in rows if b == "v17" and g in seen)
cls = {"early": [g for g in gids if g in gb and gb[g] < 70], "late": [g for g in gids if g in gb and gb[g] >= 70], "none": [g for g in gids if g not in gb]}

def res(r):
    h, o = f(r, "hpEnd"), f(r, "oppHpEnd")
    if h <= 0 and o > 0:
        return 0.0
    if o <= 0 and h > 0:
        return 1.0
    return 1.0 if h > o else (0.5 if h == o else 0.0)

def ci(xs):
    n = len(xs); m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0
    return m, 1.96 * sd / math.sqrt(n)

for name in ("early", "late", "none"):
    c = [rows[(g, "v17")] for g in cls[name]]
    print("control v17 on %-5s n %3d: replay result %.3f; margin at the end %.1f; our HP at the end %.1f, hers %.1f; dealt 0-99 %.1f, 100-249 %.1f; kills %d, our deaths %d" % (
        name, len(c), sum(res(r) for r in c) / len(c), sum(f(r, "hpEnd") - f(r, "oppHpEnd") for r in c) / len(c), sum(f(r, "hpEnd") for r in c) / len(c), sum(f(r, "oppHpEnd") for r in c) / len(c),
        sum(f(r, "dealt0") + f(r, "dealt25") + f(r, "dealt50") + f(r, "dealt75") for r in c) / len(c), sum(f(r, "dealt100") + f(r, "dealt150") + f(r, "dealt200") for r in c) / len(c),
        sum(1 for r in c if f(r, "oppHpEnd") <= 0), sum(1 for r in c if f(r, "hpEnd") <= 0)))
for arm in ARMS:
    print(arm)
    for name in ("early", "late", "none", "all"):
        gs = [g for g in (gids if name == "all" else cls[name]) if (g, arm) in rows]
        a = [rows[(g, arm)] for g in gs]; c = [rows[(g, "v17")] for g in gs]
        dm = ci([(f(x, "hpEnd") - f(x, "oppHpEnd")) - (f(y, "hpEnd") - f(y, "oppHpEnd")) for x, y in zip(a, c)])
        dr = ci([res(x) - res(y) for x, y in zip(a, c)])
        dh = ci([f(x, "hp150") - f(y, "hp150") for x, y in zip(a, c)])
        do = ci([f(x, "oppHpEnd") - f(y, "oppHpEnd") for x, y in zip(a, c)])
        print("   %-5s n %4d: replay result %+.3f +- %.3f | margin at the end %+.2f +- %.2f | our HP at turn 150 %+.2f +- %.2f | her HP at the end %+.2f +- %.2f | kills %d vs %d, our deaths %d vs %d" % (
            name, len(gs), dr[0], dr[1], dm[0], dm[1], dh[0], dh[1], do[0], do[1],
            sum(1 for r in a if f(r, "oppHpEnd") <= 0), sum(1 for r in c if f(r, "oppHpEnd") <= 0), sum(1 for r in a if f(r, "hpEnd") <= 0), sum(1 for r in c if f(r, "hpEnd") <= 0)))
