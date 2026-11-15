"""Skeptic's recomputation from the ArenaProbe csvs: the second-tower cliff, its confounds, the convertible class.
Usage: python -B -I v1.py <probe dir> [manifest ids...]
"""
import csv, glob, json, math, os, random, sys
from collections import defaultdict

random.seed(7)
ROOT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/gold-v17-2026-11-14/"
WT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/.claude/worktrees/next-bot-strategy-candidate-f6620f/docs/data/"
probe = sys.argv[1]
AG = sys.argv[2:]


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def se(xs):
    n = len(xs)
    if n < 2:
        return float("nan")
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n)


def boot_diff(a, b, n=4000):
    ds = []
    for _ in range(n):
        ds.append(mean([random.choice(a) for _ in a]) - mean([random.choice(b) for _ in b]))
    ds.sort()
    return mean(a) - mean(b), ds[int(0.025 * n)], ds[int(0.975 * n)]


res = {}
for a in AG:
    for p in glob.glob(WT + "arena-%s-games-*.json" % a):
        d = json.load(open(p, encoding="utf-8"))
        for g in d["games"]:
            seat = g["seat"]
            ranks = g.get("ranks")
            win = None
            if ranks:
                win = 1.0 if ranks[seat] < ranks[1 - seat] else (0.5 if ranks[seat] == ranks[1 - seat] else 0.0)
            res[str(g["gameId"])] = (win, g["opponent"].get("ratingAtFetch"))

turns = defaultdict(list)
oturns = defaultdict(list)
with open(os.path.join(ROOT, probe, "turns.csv"), newline="") as f:
    for r in csv.DictReader(f):
        key = (r["gid"], r["seat"]) if not AG else r["gid"]
        if r["us"] == "1":
            turns[key].append(r)
ev = defaultdict(list)
with open(os.path.join(ROOT, probe, "events.csv"), newline="") as f:
    for r in csv.DictReader(f):
        key = (r["gid"], r["seat"]) if not AG else r["gid"]
        if r["us"] == "1":
            ev[key].append(r)
wv = defaultdict(list)
with open(os.path.join(ROOT, probe, "waves.csv"), newline="") as f:
    for r in csv.DictReader(f):
        # enemy waves against us: us == 0 rows of the same game
        key = r["gid"] if AG else None
        if AG and r["us"] == "0":
            wv[key].append(r)

games = []
for g, rows in turns.items():
    rows.sort(key=lambda r: int(r["t"]))
    tb = sorted((e for e in ev[g] if e["event"] == "built" and e["kind"] == "TOWER" and e["cause"] == "free"), key=lambda e: int(e["t"]))
    tb_any = sorted((e for e in ev[g] if e["event"] == "built" and e["kind"] == "TOWER"), key=lambda e: int(e["t"]))
    if not tb:
        continue
    t1, s1 = int(tb[0]["t"]), tb[0]["site"]
    t2 = int(tb[1]["t"]) if len(tb) > 1 else 999
    c = next((int(r["t"]) for r in rows if int(r["k250"]) > 0), 999)
    cdmg = next((int(r["t"]) for r in rows if int(r["kd"]) > 0), 999)
    kboard = next((int(r["t"]) for r in rows if int(r["eKnights"]) > 0), 999)
    npre, leave, hp_leave = 0, None, None
    for r in rows:
        t = int(r["t"])
        if t <= t1:
            continue
        if r["cmd"] == "B" and r["site"] == s1 and r["what"] == "TOWER":
            npre += 1
        else:
            leave = t
            hp_leave = int(r["nearTHp"]) if r["nearTHp"] not in ("", "-1") else None
            break
    T_at_c = next((int(r["T"]) for r in rows if int(r["t"]) == c), None)
    kn_at_c = next((int(r["eKnights"]) for r in rows if int(r["t"]) == c), None)
    kd49 = sum(int(r["kd"]) for r in rows if int(r["t"]) < 50)
    kd99 = sum(int(r["kd"]) for r in rows if int(r["t"]) < 100)
    # distance between second tower site and first: where she walks
    win, rating = res.get(g, (None, None)) if AG else (None, None)
    w = sorted(wv.get(g, []), key=lambda r: int(r["t"])) if AG else []
    rel1 = int(w[0]["t"]) if w else 999
    reld = float(w[0]["dist"]) if w else float("nan")
    games.append(dict(g=g, t1=t1, t2=t2, c=c, cdmg=cdmg, kboard=kboard, npre=npre, leave=leave or 999, hp_leave=hp_leave, kd49=kd49, kd99=kd99,
                      win=win, rating=rating, T=T_at_c, kn=kn_at_c, rel1=rel1, reld=reld))

con = [x for x in games if x["c"] < 50]
late = [x for x in con if x["t2"] - x["c"] >= 0]
early = [x for x in con if x["t2"] - x["c"] < 0]
print(probe, "games", len(games), "contact<50", len(con), "late (t2>=c)", len(late), "= %.1f %%" % (100.0 * len(late) / len(games)), "early", len(early))
print("  T at contact <=1:", sum(1 for x in con if x["T"] is not None and x["T"] <= 1), " T>=2:", sum(1 for x in con if x["T"] is not None and x["T"] >= 2))
d, lo, hi = boot_diff([x["kd49"] for x in late], [x["kd49"] for x in early])
print("  kd0-49 late %.2f +- %.2f  early %.2f +- %.2f  diff %.2f (boot 95%% %.2f..%.2f)" % (mean([x["kd49"] for x in late]), se([x["kd49"] for x in late]),
      mean([x["kd49"] for x in early]), se([x["kd49"] for x in early]), d, lo, hi))
for lo_, hi_, name in ((-99, -5, "5+ before"), (-4, -3, "3-4 before"), (-2, -1, "1-2 before"), (0, 0, "on contact"), (1, 1, "1 after"), (2, 2, "2 after"), (3, 4, "3-4 after"), (5, 99, "5+ after")):
    v = [x for x in con if lo_ <= x["t2"] - x["c"] <= hi_]
    if v:
        w = [x["win"] for x in v if x["win"] is not None]
        print("  %-12s n %3d kd49 %5.2f +- %.2f  c %.1f  rel1 %.1f  reld %.0f  knights@c %.1f  won %s" % (name, len(v), mean([x["kd49"] for x in v]), se([x["kd49"] for x in v]),
              mean([x["c"] for x in v]), mean([x["rel1"] for x in v if x["rel1"] < 999]), mean([x["reld"] for x in v if x["reld"] == x["reld"]]),
              mean([x["kn"] for x in v]), ("%.0f%%" % (100 * mean(w))) if w else "-"))

print("\n== confound: the same split inside strata of the first contact turn")
for lo_, hi_ in ((0, 20), (21, 22), (23, 24), (25, 26), (27, 29), (30, 49)):
    a = [x["kd49"] for x in late if lo_ <= x["c"] <= hi_]
    b = [x["kd49"] for x in early if lo_ <= x["c"] <= hi_]
    print("  contact %2d-%2d: late n %3d kd49 %5.2f +- %.2f | early n %3d kd49 %5.2f +- %.2f" % (lo_, hi_, len(a), mean(a), se(a) if len(a) > 1 else 0, len(b), mean(b), se(b) if len(b) > 1 else 0))
print("== confound: inside strata of the enemy knights on the board at the contact")
for lo_, hi_ in ((0, 4), (5, 8), (9, 99)):
    a = [x["kd49"] for x in late if lo_ <= x["kn"] <= hi_]
    b = [x["kd49"] for x in early if lo_ <= x["kn"] <= hi_]
    print("  knights %d-%d: late n %3d kd49 %5.2f +- %.2f | early n %3d kd49 %5.2f +- %.2f" % (lo_, hi_, len(a), mean(a), se(a) if len(a) > 1 else 0, len(b), mean(b), se(b) if len(b) > 1 else 0))
if AG:
    print("== confound: by the enemy's first release distance")
    for lo_, hi_ in ((0, 899), (900, 1099), (1100, 1299), (1300, 9999)):
        a = [x["kd49"] for x in late if lo_ <= x["reld"] <= hi_]
        b = [x["kd49"] for x in early if lo_ <= x["reld"] <= hi_]
        print("  release dist %4d-%4d: late n %3d kd49 %5.2f +- %.2f | early n %3d kd49 %5.2f +- %.2f" % (lo_, hi_, len(a), mean(a), se(a) if len(a) > 1 else 0, len(b), mean(b), se(b) if len(b) > 1 else 0))

try:
    import numpy as np
    X = np.array([[1.0, 1.0 if x["t2"] - x["c"] >= 0 else 0.0, x["c"], x["kn"], x["t1"]] + ([x["rating"] or 20.0, min(x["reld"], 1600) if x["reld"] == x["reld"] else 1100.0] if AG else []) for x in con])
    y = np.array([x["kd49"] for x in con], dtype=float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, k = X.shape
    # HC1 robust SE
    XtXi = np.linalg.inv(X.T @ X)
    meat = (X * resid[:, None]).T @ (X * resid[:, None])
    V = XtXi @ meat @ XtXi * n / (n - k)
    names = ["const", "late", "contact turn", "knights@c", "t1"] + (["opp rating", "release dist"] if AG else [])
    print("\n== OLS kd0-49 ~ late + covariates (HC1 SE), n", n)
    for nm, b_, s_ in zip(names, beta, np.sqrt(np.diag(V))):
        print("  %-14s %+8.3f +- %.3f" % (nm, b_, s_))
    if AG:
        # logit win ~ late + rating
        gg = [x for x in con if x["win"] is not None and x["rating"] is not None]
        Xl = np.array([[1.0, 1.0 if x["t2"] - x["c"] >= 0 else 0.0, x["rating"], x["c"], x["kn"]] for x in gg])
        yl = np.array([x["win"] for x in gg])
        b = np.zeros(Xl.shape[1])
        mu = Xl.mean(0); sd = Xl.std(0); sd[0] = 1; mu[0] = 0
        Z = (Xl - mu) / sd
        for _ in range(100):
            p = 1 / (1 + np.exp(-Z @ b))
            W = p * (1 - p)
            H = Z.T @ (Z * W[:, None])
            b = b + np.linalg.solve(H, Z.T @ (yl - p))
        cov = np.linalg.inv(H)
        print("== logit win ~ late + opp rating + contact turn + knights@c, n", len(gg))
        for nm, b_, s_, sdv in zip(["const", "late", "opp rating", "contact turn", "knights@c"], b, np.sqrt(np.diag(cov)), sd):
            print("  %-14s %+8.3f +- %.3f (per unit)" % (nm, b_ / sdv, s_ / sdv))
        print("  wins late %d of %d (%.1f %%), early %d of %d (%.1f %%)" % (sum(x["win"] for x in gg if x["t2"] - x["c"] >= 0), sum(1 for x in gg if x["t2"] - x["c"] >= 0),
              100 * mean([x["win"] for x in gg if x["t2"] - x["c"] >= 0]), sum(x["win"] for x in gg if x["t2"] - x["c"] < 0), sum(1 for x in gg if x["t2"] - x["c"] < 0),
              100 * mean([x["win"] for x in gg if x["t2"] - x["c"] < 0])))
except ImportError:
    print("no numpy")

print("\n== the first tower when she leaves (late games): top-ups", dict(sorted(defaultdict(int, {k: sum(1 for x in late if x['npre'] == k) for k in range(0, 8)}).items())))
print("   hp at leave (nearTHp on the leave turn), by top-ups:", {k: round(mean([x["hp_leave"] for x in late if x["npre"] == k and x["hp_leave"]]), 0) for k in range(1, 7) if any(x["npre"] == k and x["hp_leave"] for x in late)})
print("   contact turn less leave turn:", dict(sorted(defaultdict(int, {k: sum(1 for x in late if x['c'] - x['leave'] == k) for k in range(-5, 15)}).items())))
print("== convertible late games by arithmetic: skip k = t2 - c + LEAD top-ups, KEEP top-ups left (HP after KEEP top-ups ~ 200 + 96 KEEP: 2 -> 388, 3 -> 484, 4 -> 580)")
for LEAD in (1, 2):
    for KEEP in (2, 3, 4):
        conv = [x for x in late if x["npre"] - (LEAD + x["t2"] - x["c"]) >= KEEP]
        vis = [x for x in conv if x["kboard"] <= x["leave"] - (LEAD + x["t2"] - x["c"])]
        print("  lead %d keep %d (floor %d: she tops up while below it): %3d convertible = %.1f %% of %d games; knights on the board by the earlier leave turn %d"
              % (LEAD, KEEP, {2: 300, 3: 400, 4: 500}[KEEP], len(conv), 100.0 * len(conv) / len(games), len(games), len(vis)))
