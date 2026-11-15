"""Skeptic's recomputation 2: the proxy scan csvs (v16 base and v17 base), divergence splits, overlap with v17's own step, retro G6 level."""
import csv, math, random
from collections import defaultdict
import numpy as np

SCAN = "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/scan"
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"


def load(path, keep=None):
    by = defaultdict(dict)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if keep and r["bot"] not in keep:
                continue
            by[r["bot"]][(r["gid"], r["seat"])] = r
    return by


def f(r, k):
    return float(r[k])


def kd049(r):
    return f(r, "kd0") + f(r, "kd25")


def kd5099(r):
    return f(r, "kd50") + f(r, "kd75")


def kd100(r):
    return f(r, "kd100") + f(r, "kd150") + f(r, "kd200")


def div50(r):
    d = int(r["diverge"])
    return 0 <= d < 50


def ms(v):
    v = np.array(v, float)
    return "%+.2f +- %.2f" % (v.mean(), v.std(ddof=1) / math.sqrt(len(v)))


def boot(v, n=4000, seed=5):
    rng = np.random.default_rng(seed)
    v = np.array(v, float)
    m = rng.choice(v, size=(n, len(v)), replace=True).mean(axis=1)
    return np.percentile(m, [2.5, 97.5])


A = load(SCAN + "/proxy-dev-v16.csv")
B = load(SCAN + "/proxy-dev.csv", keep={"v17", "current?INCOME_TARGET=2", "current?TOWER_HP=500", "current?TOWER_HP=600"})
ctrl = A["v16"]
keys = sorted(ctrl)
print("scripts", len(keys), "; v17 rows on the same scripts:", sum(1 for k in keys if k in B["v17"]))
print("control v16: kd0-49 %.2f ; div50 %.1f%% ; v17: kd0-49 %.2f ; div50 %.1f%%" % (
    np.mean([kd049(ctrl[k]) for k in keys]), 100 * np.mean([div50(ctrl[k]) for k in keys]),
    np.mean([kd049(B["v17"][k]) for k in keys]), 100 * np.mean([div50(B["v17"][k]) for k in keys])))
print()
print("--- arms on the v16 base, less v16, paired by script ---")
for arm in ("v16?WAVE_TOWER_HP=600", "v16?WAVE_TOWER_HP=500", "v16?WAVE_TOWER_HP=400", "v16?WAVE_TOWER_HP=300", "v16?INCOME_TARGET=2",
            "v16?INCOME_TARGET=2;WAVE_TOWER_HP=500", "v16?WAVE_TOWERS=2", "v16?TOWER_HP=500", "v16?TOWER_HP=600"):
    a = A[arm]
    d49 = [kd049(a[k]) - kd049(ctrl[k]) for k in keys]
    d99 = [kd049(a[k]) + kd5099(a[k]) - kd049(ctrl[k]) - kd5099(ctrl[k]) for k in keys]
    d59 = [kd5099(a[k]) - kd5099(ctrl[k]) for k in keys]
    dv = [div50(a[k]) for k in keys]
    lo, hi = boot(d49)
    # split by the arm's divergence before 50
    nd = [x for x, v in zip(d49, dv) if not v]
    dd = [x for x, v in zip(d49, dv) if v]
    # by games undiverged before 100 in both
    und100 = [kd049(a[k]) + kd5099(a[k]) - kd049(ctrl[k]) - kd5099(ctrl[k]) for k in keys
              if not (0 <= int(a[k]["diverge"]) < 100) and not (0 <= int(ctrl[k]["diverge"]) < 100)]
    tw = np.mean([f(a[k], "towersAtContact") for k in keys if f(a[k], "towersAtContact") >= 0])
    twc = np.mean([f(ctrl[k], "towersAtContact") for k in keys if f(ctrl[k], "towersAtContact") >= 0])
    hpend = [f(a[k], "hpEnd") - f(ctrl[k], "hpEnd") for k in keys]
    dealt = [sum(f(a[k], "dealt%d" % t) for t in (0, 25, 50, 75)) - sum(f(ctrl[k], "dealt%d" % t) for t in (0, 25, 50, 75)) for k in keys]
    print("%-40s kd0-49 %s (boot %.2f..%.2f) | 0-99 %s | 50-99 %s | div50 %.1f%% | undiverged<50 (n %d) %s ; diverged (n %d) %s | undiverged<100 both (n %d) 0-99 %s | towers at contact %.2f -> %.2f" % (
        arm, ms(d49), lo, hi, ms(d99), ms(d59), 100 * np.mean(dv), len(nd), ms(nd), len(dd), ms(dd) if len(dd) > 1 else "-", len(und100), ms(und100), twc, tw))
print()

# overlap with v17's own step: the cap's per-script saving against v17's per-script saving (both less v16)
cap = A["v16?WAVE_TOWER_HP=500"]
both = A["v16?INCOME_TARGET=2;WAVE_TOWER_HP=500"]
v17 = B["v17"]
dc = np.array([kd049(cap[k]) - kd049(ctrl[k]) for k in keys])
db = np.array([kd049(both[k]) - kd049(ctrl[k]) for k in keys])
d7 = np.array([kd049(v17[k]) - kd049(ctrl[k]) for k in keys])
k16 = np.array([kd049(ctrl[k]) for k in keys])
k17 = np.array([kd049(v17[k]) for k in keys])
kc = np.array([kd049(cap[k]) for k in keys])
kb = np.array([kd049(both[k]) for k in keys])
print("--- overlap with v17's rollout (same 1368 scripts) ---")
print("v17 - v16 kd0-49: %s ; cap500 - v16: %s ; corr of the two per-script savings %.3f" % (ms(d7), ms(dc), np.corrcoef(dc, d7)[0, 1]))
# where does each act: by v16's kd level
for lo_, hi_ in ((0, 0.5), (0.5, 5), (5, 10), (10, 20), (20, 200)):
    m = (k16 >= lo_) & (k16 < hi_)
    print("  v16 kd0-49 in [%g,%g): n %4d  v16 %.2f  v17 %.2f  cap %.2f  bundle %.2f | cap saving %.2f, v17 saving %.2f" % (
        lo_, hi_, m.sum(), k16[m].mean(), k17[m].mean(), kc[m].mean(), kb[m].mean(), -dc[m].mean(), -d7[m].mean()))
# three composition rules for the cap on the v17 base
add = k17 + dc                      # additive: may go below zero
add_floor = np.maximum(0, k17 + dc)  # additive, floored at zero per script
prop = np.where(k16 > 0, k17 * kc / np.maximum(k16, 1e-9), k17)  # proportional per script
mn = np.minimum(k17, kc)            # the better of the two per script (full overlap)
print("cap on the v17 base, kd0-49 less v17, by composition rule: additive %.2f ; additive floored at 0 %.2f ; proportional %.2f ; best-of-two (full overlap) %.2f" % (
    (add - k17).mean(), (add_floor - k17).mean(), (prop - k17).mean(), (mn - k17).mean()))
propb = np.where(k16 > 0, k17 * kb / np.maximum(k16, 1e-9), k17)
mnb = np.minimum(k17, kb)
print("bundle on the v17 base: additive floored %.2f ; proportional %.2f ; best-of-two %.2f" % (
    (np.maximum(0, k17 + db) - k17).mean(), (propb - k17).mean(), (mnb - k17).mean()))
# the measured base ratios of the arms present on both bases
for a16, a17 in (("v16?INCOME_TARGET=2", "current?INCOME_TARGET=2"), ("v16?TOWER_HP=500", "current?TOWER_HP=500"), ("v16?TOWER_HP=600", "current?TOWER_HP=600")):
    x16 = np.array([kd049(A[a16][k]) - kd049(ctrl[k]) for k in keys])
    x17 = np.array([kd049(B[a17][k]) - kd049(v17[k]) for k in keys])
    y16 = np.array([kd5099(A[a16][k]) - kd5099(ctrl[k]) for k in keys])
    y17 = np.array([kd5099(B[a17][k]) - kd5099(v17[k]) for k in keys])
    print("  %-22s kd0-49 on v16 %s, on v17 %s (ratio %.2f) ; kd50-99 on v16 %s, on v17 %s" % (a16[4:], ms(x16), ms(x17), x17.mean() / x16.mean(), ms(y16), ms(y17)))
print()

# what the proxy says about the family it cannot price: the same reading for levers that lost locally
print("--- proxy reading of levers with a local verdict ---")
for arm, verdict in (("v16?WAVE_TOWERS=2", "lost locally twice (2026-11-05, 11-07)"), ("v16?TOWER_HP=500", "v17 base: S 0.4525, rival1 -9.6 pp (pilot)"),
                     ("v16?TOWER_HP=600", "v17 base: S 0.5230, rival1 -2.3 pp (pilot)"), ("v16?WAVE_TOWER_HP=500", "v16 base: S 0.5665, rival1 +1.6 pp (pilot); v12 base: 0.5025, -1.3, -1.8")):
    a = A[arm]
    d99 = [kd049(a[k]) + kd5099(a[k]) - kd049(ctrl[k]) - kd5099(ctrl[k]) for k in keys]
    print(" %-28s kd0-99 %s -> proxy route %+.2f points at 0.67/HP | %s" % (arm, ms(d99), -0.67 * np.mean(d99), verdict))
print()

# retro: v17 on its own 269 Gold games
R = defaultdict(list)
with open(MAIN + "/replays/study/pv7-2026-11-15/retro.csv", newline="") as fh:
    for r in csv.DictReader(fh):
        if r["version"] == "v17" and r["league"] == "gold":
            R[r["bot"]].append(r)
for b in ("v16", "v17"):
    v = R[b]
    print("retro: %s on v17's Gold games n %d kd0-49 %.2f +- %.2f ; kd0-99 %.2f ; div50 %.1f%% ; first contact turn mean %.1f" % (
        b, len(v), np.mean([kd049(r) for r in v]), np.std([kd049(r) for r in v], ddof=1) / math.sqrt(len(v)),
        np.mean([kd049(r) + kd5099(r) for r in v]), 100 * np.mean([div50(r) for r in v]),
        np.mean([f(r, "firstContact") for r in v if f(r, "firstContact") >= 0])))
# contact-turn bands of v17's own games (control v17) against the dev scripts' bands
v = R["v17"]
fc = np.array([f(r, "firstContact") for r in v])
print("v17's own games by first-contact turn: <22 %d, 22-24 %d, 25-27 %d, 28-31 %d, 32+ %d, none %d" % (
    ((fc >= 0) & (fc < 22)).sum(), ((fc >= 22) & (fc <= 24)).sum(), ((fc >= 25) & (fc <= 27)).sum(), ((fc >= 28) & (fc <= 31)).sum(), (fc >= 32).sum(), (fc < 0).sum()))
fc16 = np.array([f(ctrl[k], "firstContact") for k in keys])
print("dev scripts (control v16) by first-contact turn: <22 %d, 22-24 %d, 25-27 %d, 28-31 %d, 32+ %d, none %d" % (
    ((fc16 >= 0) & (fc16 < 22)).sum(), ((fc16 >= 22) & (fc16 <= 24)).sum(), ((fc16 >= 25) & (fc16 <= 27)).sum(), ((fc16 >= 28) & (fc16 <= 31)).sum(), (fc16 >= 32).sum(), (fc16 < 0).sum()))
# band-reweighted estimate of the cap on v17's own games (band effects from the dev scripts, v16 base)
bands = [(0, 21), (22, 24), (25, 27), (28, 31), (32, 999)]
est = 0.0
estb = 0.0
for lo_, hi_ in bands:
    m = (fc16 >= lo_) & (fc16 <= hi_)
    w = ((fc >= lo_) & (fc <= hi_)).sum() / len(fc)
    est += w * dc[m].mean()
    estb += w * db[m].mean()
print("cap500's dev-script effect reweighted to v17's own games' contact bands: %.2f (bundle %.2f), before any overlap discount" % (est, estb))
