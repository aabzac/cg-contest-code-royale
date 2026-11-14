"""The replay proxy's validation (README bar V1-V4) from cgCounter's matrix.

Run from the repository root of a checkout whose ../../../replays (a worktree) or replays/ holds the data:
    python -B -I docs/data/study-2026-11-14-replay-proxy/analyze.py [<matrix.csv>] > docs/data/study-2026-11-14-replay-proxy/analyze.txt
Paired differences are by script (one recorded game, our seat); the 95 % interval is normal over scripts.
"""
import csv, math, os, sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
DATA = next(p for p in ("../../../replays", "replays") if os.path.isdir(os.path.join(p, "study", "replay-proxy-2026-11-14")))
MATRIX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DATA, "study", "replay-proxy-2026-11-14", "matrix.csv")
BOTS = ["v11", "v12", "v13", "v14", "v15", "v16"]
PH = [0, 25, 50, 75, 100, 150, 200]
ARENA_STEPS = {"v12-v11": 3.48, "v13-v12": 1.48, "v14-v13": 0.50, "v15-v14": -0.26, "v16-v15": -0.06}

rows = list(csv.DictReader(open(MATRIX, encoding="utf-8")))
by = defaultdict(dict)  # gid -> bot -> row
for r in rows:
    by[r["gid"]][r["bot"]] = r
games = {g: d for g, d in by.items() if all(b in d for b in BOTS)}
version = {g: next(iter(d.values()))["version"] for g, d in games.items()}


def kd(r, a, b):
    """HP lost to knights on turns a..b-1 (phase bounds)."""
    return sum(int(r["kd" + str(p)]) for p in PH if a <= p < b)


def contact(r, a, b):
    return sum(int(r["c" + str(p)]) for p in PH if a <= p < b)


def stats(xs):
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    h = 1.96 * sd / math.sqrt(n) if n > 1 else 0.0
    return n, m, m - h, m + h


def fmt(xs):
    n, m, lo, hi = stats(xs)
    return f"{m:+.2f} ({lo:+.2f}..{hi:+.2f}), n={n}"


def scripts(vs):
    return [g for g in games if version[g] in vs]


print(f"matrix: {MATRIX}\nrows {len(rows)}, scripts with all six bots {len(games)}")
print("scripts by version:", {v: sum(1 for g in games if version[g] == v) for v in BOTS})
short = sum(1 for g in games if int(next(iter(games[g].values()))["validated"]) < 50)
print(f"scripts shorter than 50 validated turns (a game over before turn 50): {short}")
print("scripts validated short of the record:", sum(1 for g in games if games[g]["v16"]["validated"] != games[g]["v16"]["recordTurns"]))

print("\n## V1 identity: each version on its own scripts")
ok = True
for v in BOTS:
    own = [games[g][v] for g in scripts([v])]
    diffs = sum(1 for r in own if int(r["lineDiffs"]) > 0)
    div = sum(1 for r in own if int(r["diverge"]) >= 0)
    moved = sum(1 for r in own if int(r["oppQueenMoved"]) >= 0)
    ok &= diffs == 0 and div == 0
    print(f"{v}: {len(own)} scripts, line differences in {diffs}, divergences {div}, opponent queen moved {moved}; "
          f"mean HP to knights on turns 0-49 {sum(kd(r, 0, 50) for r in own) / len(own):.2f}")
# Game for game against the study probe (v15's and v16's own scripts).
for v, sub in (("v16", "probe"), ("v15", "probe-v15")):
    path = os.path.join(DATA, "study", "gold-v16-2026-11-14", sub, "turns.csv")
    probe = defaultdict(int)
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r["us"] == "1" and int(r["t"]) < 50:
            probe[r["gid"]] += int(r["kd"])
    own = [games[g][v] for g in scripts([v]) if g in probe]
    mism = [r["gid"] for r in own if kd(r, 0, 50) != probe[r["gid"]]]
    ok &= not mism
    print(f"{v}: HP by turn 50 equal to the probe's in {len(own) - len(mism)} of {len(own)} scripts{'; differ: ' + str(mism[:10]) if mism else ''}")
print("V1:", "pass" if ok else "FAIL")

print("\n## V2 decay: the opponent diverges before turn H (share of scripts)")
for bots, vs in ((("v11", "v12"), ("v15", "v16")), (("v15", "v16"), ("v11", "v12")), (BOTS, BOTS)):
    for b in bots:
        rs = [games[g][b] for g in scripts(vs) if version[g] != b]
        line = ", ".join(f"t{h} {100 * sum(1 for r in rs if 0 <= int(r['diverge']) < h) / len(rs):.1f} %" for h in (30, 50, 75, 100, 150))
        qm = ", ".join(f"t{h} {100 * sum(1 for r in rs if 0 <= int(r['oppQueenMoved']) < h) / len(rs):.1f} %" for h in (50, 100))
        print(f"{b} on {'+'.join(vs) if len(vs) < 6 else 'the other versions'} scripts ({len(rs)}): {line}; opponent queen moved {qm}")
    print()
rs = [games[g][b] for g in scripts(("v15", "v16")) for b in ("v11", "v12")]
H = 0
for h in (50, 75, 100):
    share = max(sum(1 for g in scripts(("v15", "v16")) if 0 <= int(games[g][b]["diverge"]) < h) / len(scripts(("v15", "v16"))) for b in ("v11", "v12"))
    if share < 0.20:
        H = h
print(f"H = {H if H else 'below 50'} (the largest of 50/75/100 with both v11 and v12 under 20 % on v15+v16 scripts)")
if H:
    gs = scripts(("v15", "v16"))
    clean = [g for g in gs if all(not (0 <= int(games[g][b]["diverge"]) < H) for b in ("v11", "v12"))]
    d_all = [kd(games[g]["v12"], 0, 50) - kd(games[g]["v11"], 0, 50) for g in gs]
    d_clean = [kd(games[g]["v12"], 0, 50) - kd(games[g]["v11"], 0, 50) for g in clean]
    print(f"v12 - v11 on turns 0-49, v15+v16 scripts: all {fmt(d_all)}; undiverged by H {fmt(d_clean)}; "
          f"gap {stats(d_clean)[1] - stats(d_all)[1]:+.2f} (bar: within 1.0)")

print("\n## V3 discrimination: v12 - v11, HP to knights on turns 0-49 (bar: <= -2.5, interval below 0)")
for vs in (("v11", "v12"), ("v15", "v16"), tuple(BOTS)):
    d = [kd(games[g]["v12"], 0, 50) - kd(games[g]["v11"], 0, 50) for g in scripts(vs)]
    print(f"{'+'.join(vs)} scripts: {fmt(d)}")

print("\n## V4 nulls: HP to knights on turns 0-49 (bar: within +-1.0)")
for a, b in (("v15", "v14"), ("v16", "v15")):
    d = [kd(games[g][a], 0, 50) - kd(games[g][b], 0, 50) for g in games]
    print(f"{a} - {b}, all scripts: {fmt(d)}")

print("\n## The steps on every measure (all scripts; bot means and paired differences)")
cols = [("kd 0-24", lambda r: kd(r, 0, 25)), ("kd 25-49", lambda r: kd(r, 25, 50)), ("kd 0-49", lambda r: kd(r, 0, 50)),
        ("kd 50-99", lambda r: kd(r, 50, 100)), ("kd 0-99", lambda r: kd(r, 0, 100)), ("contact 0-49", lambda r: contact(r, 0, 50)),
        ("contact 50-99", lambda r: contact(r, 50, 100)), ("towers at 1st contact", lambda r: int(r["towersAtContact"])),
        ("1st contact turn", lambda r: int(r["firstContact"])), ("HP after t50", lambda r: int(r["hp50"])),
        ("dealt 0-49 (biased)", lambda r: int(r["dealt0"]) + int(r["dealt25"]))]
print("bot means: " + "; ".join(name for name, _ in cols))
for b in BOTS:
    print(f"  {b}: " + "; ".join(f"{sum(f(games[g][b]) for g in games) / len(games):.2f}" for _, f in cols))
steps = list(zip(BOTS[1:], BOTS[:-1]))
proxy = {}
for a, b in steps:
    parts = []
    for name, f in cols:
        d = [f(games[g][a]) - f(games[g][b]) for g in games]
        parts.append(f"{name} {fmt(d).split(', n=')[0]}")
        if name == "kd 0-49":
            proxy[f"{a}-{b}"] = stats(d)[1]
    print(f"{a} - {b}: " + "; ".join(parts))

print("\n## The steps by script era (kd 0-49)")
for a, b in steps:
    print(f"{a} - {b}: " + "; ".join(f"{v} scripts {fmt([kd(games[g][a], 0, 50) - kd(games[g][b], 0, 50) for g in scripts([v])])}" for v in BOTS))

print("\n## Information: the proxy's steps against the arena performance steps")
xs = [proxy[k] for k in ARENA_STEPS]
ys = [ARENA_STEPS[k] for k in ARENA_STEPS]
mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
r = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
for k in ARENA_STEPS:
    print(f"{k}: proxy kd 0-49 {proxy[k]:+.2f} HP (x -0.267 = {-0.267 * proxy[k]:+.2f} points), arena performance {ARENA_STEPS[k]:+.2f}")
print(f"Pearson (proxy HP step, arena step): {r:+.2f} on 5 steps (a negative value means saved HP goes with a rating gain)")

print("\n## Addendum: the V2 robustness check at each horizon (v12 - v11, kd 0-49, v15+v16 scripts) and the pre-divergence sums")
gs = scripts(("v15", "v16"))
d_all = [kd(games[g]["v12"], 0, 50) - kd(games[g]["v11"], 0, 50) for g in gs]
for h in (30, 50, 75):
    clean = [g for g in gs if all(not (0 <= int(games[g][b]["diverge"]) < h) for b in ("v11", "v12"))]
    d_clean = [kd(games[g]["v12"], 0, 50) - kd(games[g]["v11"], 0, 50) for g in clean]
    print(f"undiverged by t{h}: {fmt(d_clean)}; gap to all {stats(d_clean)[1] - stats(d_all)[1]:+.2f}")
kc = lambda r: int(r["kdClean0"]) + int(r["kdClean25"])
print(f"v12 - v11 on the turns before each run's divergence (kdClean 0-49), v15+v16 scripts: {fmt([kc(games[g]['v12']) - kc(games[g]['v11']) for g in gs])}")
# The scripts where v11 diverges before t75: how far v11's own loss differs from the rest.
div = [g for g in gs if 0 <= int(games[g]["v11"]["diverge"]) < 75]
rest = [g for g in gs if g not in set(div)]
print(f"v11's HP to knights on turns 0-49 where v11 diverges before t75: {sum(kd(games[g]['v11'], 0, 50) for g in div) / len(div):.2f} (n={len(div)}), elsewhere {sum(kd(games[g]['v11'], 0, 50) for g in rest) / len(rest):.2f}")
print(f"... v16's own (the record) on the same scripts: {sum(kd(games[g]['v16'], 0, 50) for g in div) / len(div):.2f} and {sum(kd(games[g]['v16'], 0, 50) for g in rest) / len(rest):.2f}")
print("\n## Information: kd 0-99 steps against the arena steps (75-99 lies past H = 75)")
xs = [stats([kd(games[g][a], 0, 100) - kd(games[g][b], 0, 100) for g in games])[1] for a, b in steps]
mx = sum(xs) / len(xs)
r2 = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
print(", ".join(f"{a}-{b} {x:+.2f}" for (a, b), x in zip(steps, xs)) + f"; Pearson {r2:+.2f}")
