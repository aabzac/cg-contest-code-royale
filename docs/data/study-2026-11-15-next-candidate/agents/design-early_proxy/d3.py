"""The orchestrator's proxy scan csv (v16 base, retired first-wave flags; v17 base, v17's parameters), re-read by the control's
first contact: where a static cap of the first tower's pump gains and where it costs, on turns 0-49, 50-99 and 0-99; and a
'cap only where the wave is early' policy built from the arms (the control's first-contact turn stands in for the trigger)."""
import csv, math, sys
from collections import defaultdict

SCAN = "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/scan/"


def num(r, k):
    try:
        return float(r.get(k, ""))
    except ValueError:
        return 0.0


def ci(xs):
    n = len(xs)
    if n < 2:
        return (float("nan"), float("nan"))
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return m, 1.96 * sd / math.sqrt(n)


def load(path):
    rows = {}
    bots = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[(r["gid"], r["bot"])] = r
            if r["bot"] not in bots:
                bots.append(r["bot"])
    return rows, bots


def kd(r, a, b):
    ph = {0: (0, 25), 1: (0, 25, 50, 75), 2: (50, 75)}
    return sum(num(r, "kd%d" % p) for p in range(0, 250, 25) if a <= p < b and ("kd%d" % p) in r)


def k049(r): return num(r, "kd0") + num(r, "kd25")
def k5099(r): return num(r, "kd50") + num(r, "kd75")
def k099(r): return k049(r) + k5099(r)
def hp100(r): return num(r, "hp100")


def band(c):
    fc = num(c, "firstContact")
    if fc <= 0: return "none"
    if fc < 22: return "<22"
    if fc <= 24: return "22-24"
    if fc <= 27: return "25-27"
    if fc <= 31: return "28-31"
    return "32+"


BANDS = ["<22", "22-24", "25-27", "28-31", "32+", "none"]


def report(path, control, arms):
    rows, bots = load(path)
    gids = sorted({g for g, b in rows if b == control})
    print("=== %s: control %s, %d scripts ===" % (path.split("/")[-1], control, len(gids)))
    cb = defaultdict(list)
    for g in gids:
        cb[band(rows[(g, control)])].append(g)
    print(" control by its first-contact turn: " + " | ".join("%s n %d kd0-49 %.2f towers %.2f" % (
        b, len(cb[b]), sum(k049(rows[(g, control)]) for g in cb[b]) / max(1, len(cb[b])),
        sum(num(rows[(g, control)], "towersAtContact") for g in cb[b]) / max(1, len(cb[b]))) for b in BANDS))
    for arm in arms:
        if (gids[0], arm) not in rows:
            print(" arm %s missing" % arm)
            continue
        print(" arm %s" % arm)
        for b in BANDS:
            G = [g for g in cb[b] if (g, arm) in rows]
            if len(G) < 5:
                continue
            d49 = ci([k049(rows[(g, arm)]) - k049(rows[(g, control)]) for g in G])
            d59 = ci([k5099(rows[(g, arm)]) - k5099(rows[(g, control)]) for g in G])
            d99 = ci([k099(rows[(g, arm)]) - k099(rows[(g, control)]) for g in G])
            tw = sum(num(rows[(g, arm)], "towersAtContact") for g in G) / len(G)
            div = sum(1 for g in G if 0 <= num(rows[(g, arm)], "diverge") < 50 and rows[(g, arm)]["diverge"] not in ("", "-1")) / len(G)
            print("   contact %-6s n %4d: kd0-49 %+.2f +- %.2f | kd50-99 %+.2f +- %.2f | kd0-99 %+.2f +- %.2f | towers at contact %.2f | div<50 %.0f%%" % (
                b, len(G), d49[0], d49[1], d59[0], d59[1], d99[0], d99[1], tw, 100 * div))
    return rows, gids, cb


rows, gids, cb = report(SCAN + "proxy-dev-v16.csv", "v16",
                        ["v16?WAVE_TOWER_HP=600", "v16?WAVE_TOWER_HP=500", "v16?WAVE_TOWER_HP=400", "v16?WAVE_TOWER_HP=300",
                         "v16?INCOME_TARGET=2", "v16?INCOME_TARGET=2;WAVE_TOWER_HP=500", "v16?WAVE_TOWERS=2"])

# policy: the cap only in scripts whose control contact is early (<= limit), the control's play elsewhere
print()
print("policy 'cap H where the control's first contact is at turn <= L, else as the control' (paired, all %d scripts):" % len(gids))
for arm in ("v16?WAVE_TOWER_HP=500", "v16?WAVE_TOWER_HP=400", "v16?INCOME_TARGET=2;WAVE_TOWER_HP=500"):
    for L in (24, 27, 31, 999):
        d49, d99, n = [], [], 0
        for g in gids:
            c = rows[(g, "v16")]
            a = rows[(g, arm)]
            fc = num(c, "firstContact")
            use = 0 < fc <= L
            if use: n += 1
            d49.append((k049(a) - k049(c)) if use else 0.0)
            d99.append((k099(a) - k099(c)) if use else 0.0)
        a49, a99 = ci(d49), ci(d99)
        print("  %-40s L %3d: capped in %4d scripts (%.0f%%): kd0-49 %+.2f +- %.2f, kd0-99 %+.2f +- %.2f" % (arm, L, n, 100.0 * n / len(gids), a49[0], a49[1], a99[0], a99[1]))
# mixed policy: cap 400 where contact < 22... 500 where 22-27
d49, d99 = [], []
for g in gids:
    c = rows[(g, "v16")]
    fc = num(c, "firstContact")
    arm = "v16?WAVE_TOWER_HP=400" if 0 < fc <= 24 else ("v16?WAVE_TOWER_HP=500" if fc <= 27 else ("v16?WAVE_TOWER_HP=600" if fc <= 31 else None))
    if fc <= 0: arm = None
    a = rows[(g, arm)] if arm else c
    d49.append(k049(a) - k049(c)); d99.append(k099(a) - k099(c))
print("  graded policy (400 to turn 24, 500 to 27, 600 to 31, none later): kd0-49 %+.2f +- %.2f, kd0-99 %+.2f +- %.2f" % (ci(d49) + ci(d99)))

print()
report(SCAN + "proxy-dev.csv", "v17", ["current?INCOME_TARGET=2", "current?TOWER_HP=600", "current?TOWER_HP=500", "current?KITE_SIM_TOP=16", "current?KITE_SIM_TOP=24"])
