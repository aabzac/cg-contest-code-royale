"""The KITE_SIM arms on the arena replay proxy (bar 4 and the cover tripwire of bar 5), paired with v16 by script.

Run from the repository root of a worktree (the data in ../../../replays) or of the main checkout:
    python -B -I docs/data/exp-2026-11-14-kite-sim/proxy.py [<proxy.csv>] > docs/data/exp-2026-11-14-kite-sim/proxy.txt
The csv is cgCounter's with the bots v16 and the arms (current?...) on the Gold scripts of v11-v16.
"""
import csv, math, os, sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
DATA = next(p for p in ("../../../replays", "replays") if os.path.isdir(os.path.join(p, "study")))
CSV = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DATA, "study", "replay-proxy-2026-11-14", "kite-sim.csv")
PH = [0, 25, 50, 75, 100, 150, 200]

rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
by = defaultdict(dict)
for r in rows:
    by[r["gid"]][r["bot"]] = r
bots = sorted({r["bot"] for r in rows} - {"v16"})
games = {g: d for g, d in by.items() if "v16" in d and all(b in d for b in bots)}


def s(r, key, a, b):
    return sum(int(r[key + str(p)]) for p in PH if a <= p < b)


def stats(xs):
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    h = 1.96 * sd / math.sqrt(n)
    return m, m - h, m + h


def fmt(xs):
    m, lo, hi = stats(xs)
    return f"{m:+.3f} ({lo:+.3f}..{hi:+.3f})"


def share(rs, a, b):
    c = sum(s(r, "c", a, b) for r in rs)
    return 100.0 * sum(s(r, "cc", a, b) for r in rs) / c if c else float("nan")


print(f"csv {CSV}: scripts {len(games)}, arms {bots}")
v = [games[g]["v16"] for g in games]
print(f"v16: kd 0-49 {sum(s(r, 'kd', 0, 50) for r in v) / len(v):.3f}, kd 0-99 {sum(s(r, 'kd', 0, 100) for r in v) / len(v):.3f}, "
      f"contact 0-99 {sum(s(r, 'c', 0, 100) for r in v) / len(v):.2f}, covered share of contact turns 0-99 {share(v, 0, 100):.1f} %")
for b in bots:
    a = [games[g][b] for g in games]
    d49 = [s(games[g][b], "kd", 0, 50) - s(games[g]["v16"], "kd", 0, 50) for g in games]
    d99 = [s(games[g][b], "kd", 0, 100) - s(games[g]["v16"], "kd", 0, 100) for g in games]
    d5099 = [s(games[g][b], "kd", 50, 100) - s(games[g]["v16"], "kd", 50, 100) for g in games]
    dc = [s(games[g][b], "c", 0, 100) - s(games[g]["v16"], "c", 0, 100) for g in games]
    div50 = 100.0 * sum(1 for r in a if 0 <= int(r["diverge"]) < 50) / len(a)
    div75 = 100.0 * sum(1 for r in a if 0 <= int(r["diverge"]) < 75) / len(a)
    changed = sum(1 for g in games if int(games[g][b]["lineDiffs"]) > 0 and games[g][b]["version"] == "v16")
    own = sum(1 for g in games if games[g][b]["version"] == "v16")
    print(f"\n{b}")
    print(f"  kd 0-49 {fmt(d49)} (bar: <= -0.5, interval below 0); kd 0-99 {fmt(d99)} (bar: <= 0); kd 50-99 {fmt(d5099)}")
    print(f"  contact turns 0-99 {fmt(dc)}; covered share 0-99 {share(a, 0, 100):.1f} % against v16's {share(v, 0, 100):.1f} % "
          f"(tripwire: not more than 2 points lower)")
    print(f"  opponent diverges by t50 {div50:.1f} %, by t75 {div75:.1f} %; lines differ on {changed} of v16's {own} own scripts")
    for vers in ("v11", "v12", "v13", "v14", "v15", "v16"):
        gs = [g for g in games if games[g]["v16"]["version"] == vers]
        print(f"  {vers} scripts ({len(gs)}): kd 0-49 {fmt([s(games[g][b], 'kd', 0, 50) - s(games[g]['v16'], 'kd', 0, 50) for g in gs])}")
