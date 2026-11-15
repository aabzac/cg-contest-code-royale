"""Skeptic's recomputation of the first-wave timeline claims from the ArenaProbe csv (own reader, not the designer's).

Usage: python -B -I probe_check.py <probe dir> [manifest agent ids ...]
"""
import csv
import glob
import json
import math
import os
import random
import sys
from collections import defaultdict

WT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/.claude/worktrees/next-bot-strategy-candidate-f6620f/docs/data/"
probe = sys.argv[1]
agents = sys.argv[2:]


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def se(xs):
    n = len(xs)
    if n < 2:
        return float("nan")
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n)


def boot_diff(a, b, n=4000, seed=7):
    rnd = random.Random(seed)
    v = []
    for _ in range(n):
        sa = [a[rnd.randrange(len(a))] for _ in a]
        sb = [b[rnd.randrange(len(b))] for _ in b]
        v.append(mean(sa) - mean(sb))
    v.sort()
    return v[int(0.025 * n)], v[int(0.975 * n)]


def ols(y, X):
    """OLS with intercept; returns coefs and SEs (classical). X: list of rows."""
    n = len(y)
    k = len(X[0]) + 1
    A = [[1.0] + list(r) for r in X]
    # normal equations
    XtX = [[sum(A[i][a] * A[i][b] for i in range(n)) for b in range(k)] for a in range(k)]
    Xty = [sum(A[i][a] * y[i] for i in range(n)) for a in range(k)]
    # invert XtX (Gauss-Jordan)
    M = [row[:] + [1.0 if i == j else 0.0 for j in range(k)] for i, row in enumerate(XtX)]
    for c in range(k):
        piv = max(range(c, k), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        d = M[c][c]
        M[c] = [v / d for v in M[c]]
        for r in range(k):
            if r != c:
                f = M[r][c]
                M[r] = [vr - f * vc for vr, vc in zip(M[r], M[c])]
    inv = [row[k:] for row in M]
    beta = [sum(inv[a][b] * Xty[b] for b in range(k)) for a in range(k)]
    res = [y[i] - sum(A[i][a] * beta[a] for a in range(k)) for i in range(n)]
    s2 = sum(r * r for r in res) / (n - k)
    ses = [math.sqrt(s2 * inv[a][a]) for a in range(k)]
    return beta, ses


def results():
    res = {}
    for a in agents:
        for p in glob.glob(WT + "arena-%s-games-*.json" % a):
            d = json.load(open(p, encoding="utf-8"))
            for g in d["games"]:
                seat = g["seat"]
                ranks = g.get("ranks")
                win = None
                if ranks:
                    win = 1 if ranks[seat] == 0 else 0
                res[str(g["gameId"])] = (win, g["opponent"].get("ratingAtFetch"))
    return res


def main():
    res = results()
    gp = os.path.join(probe, "games.csv")
    if os.path.exists(gp):
        with open(gp, newline="") as f:
            for r in csv.DictReader(f):
                res[r["gid"]] = (1.0 if r["won"] == "1" else 0.5 if r["draw"] == "1" else 0.0, 0.0)
    ours = defaultdict(list)
    with open(os.path.join(probe, "turns.csv"), newline="") as f:
        for r in csv.DictReader(f):
            if r["us"] == "1":
                ours[r["gid"]].append(r)
    ev = defaultdict(list)
    with open(os.path.join(probe, "events.csv"), newline="") as f:
        for r in csv.DictReader(f):
            ev[r["gid"]].append(r)
    wv = defaultdict(list)
    with open(os.path.join(probe, "waves.csv"), newline="") as f:
        for r in csv.DictReader(f):
            wv[r["gid"]].append(r)
    G = []
    for g, rows in ours.items():
        rows.sort(key=lambda r: int(r["t"]))
        byt = {int(r["t"]): r for r in rows}
        tb = sorted((e for e in ev[g] if e["us"] == "1" and e["event"] == "built" and e["kind"] == "TOWER"), key=lambda e: int(e["t"]))
        if not tb:
            continue
        t1, s1 = int(tb[0]["t"]), tb[0]["site"]
        t2 = int(tb[1]["t"]) if len(tb) > 1 else 999
        c = next((int(r["t"]) for r in rows if int(r["k250"]) > 0), 999)
        Tc = int(byt[c]["T"]) if c < 999 else None
        kd49 = sum(int(r["kd"]) for r in rows if int(r["t"]) < 50)
        kd99 = sum(int(r["kd"]) for r in rows if int(r["t"]) < 100)
        # HP lost before the second tower stands, and after (turns < 50)
        kd_pre = sum(int(r["kd"]) for r in rows if int(r["t"]) < min(50, t2 + 1))
        # top-ups of tower 1 before she first does anything else
        npre = 0
        leave = 999
        for r in rows:
            t = int(r["t"])
            if t <= t1:
                continue
            if r["cmd"] == "B" and r["site"] == s1 and r["what"] == "TOWER" and r["touch"] == s1:
                npre += 1
            else:
                leave = t
                break
        rel = sorted((int(w["t"]), int(w["dist"])) for w in wv[g] if w["us"] == "0" and w["type"] == "K")
        rel1, dist1 = rel[0] if rel else (999, 0)
        kb = next((int(r["t"]) for r in rows if int(r["eKnights"]) > 0), 999)
        ek_c = int(byt[c]["eKnights"]) if c < 999 else 0
        khp_c = int(byt[c]["kHpSum500"]) if c < 999 else 0
        cmd_c = (byt[c]["cmd"], byt[c]["what"], byt[c]["targetKind"], byt[c]["touch"] == byt[c]["site"]) if c < 999 else None
        win, rating = res.get(g, (None, None))
        G.append(dict(g=g, t1=t1, t2=t2, c=c, Tc=Tc, kd49=kd49, kd99=kd99, kd_pre=kd_pre, npre=npre, leave=leave, rel1=rel1, dist1=dist1, kb=kb,
                      ek=ek_c, khp=khp_c, cmd_c=cmd_c, win=win, rating=rating))
    print("probe", probe, "games with an own tower", len(G), "of", len(ours))
    con = [x for x in G if x["c"] < 50]
    one = [x for x in con if x["Tc"] <= 1]
    two = [x for x in con if x["Tc"] >= 2]
    print("contact before 50:", len(con), " one tower or none at the contact:", len(one), " two+:", len(two))
    for nm, v in (("one", one), ("two", two)):
        print("  %s: kd0-49 %.2f +- %.2f  kd0-99 %.2f +- %.2f  kd up to t2 %.2f  c %.1f rel1 %.1f dist1 %.0f t1 %.1f knights on board at c %.2f knightHP within 500 at c %.1f rating %.2f won %.3f (n %d)"
              % (nm, mean([x["kd49"] for x in v]), se([x["kd49"] for x in v]), mean([x["kd99"] for x in v]), se([x["kd99"] for x in v]),
                 mean([x["kd_pre"] for x in v]), mean([x["c"] for x in v]), mean([x["rel1"] for x in v if x["rel1"] < 900]),
                 mean([x["dist1"] for x in v if x["rel1"] < 900]), mean([x["t1"] for x in v]), mean([x["ek"] for x in v]), mean([x["khp"] for x in v]),
                 mean([x["rating"] for x in v if x["rating"] is not None]), mean([x["win"] for x in v if x["win"] is not None]),
                 len([x for x in v if x["win"] is not None])))
    lo, hi = boot_diff([x["kd49"] for x in one], [x["kd49"] for x in two])
    print("  gap one - two kd0-49: %.2f (boot 95%% %.2f..%.2f)" % (mean([x["kd49"] for x in one]) - mean([x["kd49"] for x in two]), lo, hi))
    # the cliff
    print("\ncliff by t2 - c:")
    for lo_, hi_, nm in ((-99, -5, "5+ before"), (-4, -3, "3-4 before"), (-2, -2, "2 before"), (-1, -1, "1 before"), (0, 0, "same turn"), (1, 1, "1 after"),
                         (2, 2, "2 after"), (3, 4, "3-4 after"), (5, 99, "5+ after")):
        v = [x for x in con if lo_ <= x["t2"] - x["c"] <= hi_]
        if v:
            print("  %-10s n %3d kd0-49 %5.2f +- %.2f  Tc mean %.2f  c %.1f  rel1 %.1f  knights at c %.2f  kHP500 at c %.0f  won %.2f"
                  % (nm, len(v), mean([x["kd49"] for x in v]), se([x["kd49"] for x in v]), mean([x["Tc"] for x in v]), mean([x["c"] for x in v]),
                     mean([x["rel1"] for x in v if x["rel1"] < 900]), mean([x["ek"] for x in v]), mean([x["khp"] for x in v]),
                     mean([x["win"] for x in v if x["win"] is not None])))
    # the confound: contact turn and release turn
    print("\nkd0-49 by contact turn and class:")
    for lo_, hi_ in ((0, 19), (20, 21), (22, 23), (24, 25), (26, 27), (28, 30), (31, 49)):
        a = [x["kd49"] for x in one if lo_ <= x["c"] <= hi_]
        b = [x["kd49"] for x in two if lo_ <= x["c"] <= hi_]
        print("  c %2d-%2d: one n %3d %5.2f +- %.2f | two n %3d %5.2f +- %.2f" % (lo_, hi_, len(a), mean(a), se(a), len(b), mean(b), se(b)))
    # OLS: kd49 ~ late + c + knights at c + rel dist + rating
    rows = [x for x in con if x["rel1"] < 900 and x["rating"] is not None]
    y = [float(x["kd49"]) for x in rows]
    for nm, cols in (("late only", lambda x: [1.0 if x["Tc"] <= 1 else 0.0]),
                     ("late + c", lambda x: [1.0 if x["Tc"] <= 1 else 0.0, x["c"]]),
                     ("late + c + knights + kHP + dist + rating + rel1", lambda x: [1.0 if x["Tc"] <= 1 else 0.0, x["c"], x["ek"], x["khp"], x["dist1"], x["rating"], x["rel1"]])):
        b, s = ols(y, [cols(x) for x in rows])
        print("  OLS %-50s late coef %+.2f +- %.2f (SE)  n %d   others %s" % (nm, b[1], s[1], len(rows), " ".join("%+.3f(%.3f)" % (bb, ss) for bb, ss in zip(b[2:], s[2:]))))
    # win ~ late (linear probability) with controls
    rw = [x for x in rows if x["win"] is not None]
    yw = [float(x["win"]) for x in rw]
    for nm, cols in (("late only", lambda x: [1.0 if x["Tc"] <= 1 else 0.0]),
                     ("late + c + knights + dist + rating + rel1", lambda x: [1.0 if x["Tc"] <= 1 else 0.0, x["c"], x["ek"], x["dist1"], x["rating"], x["rel1"]]),
                     ("late + kd49 + rating", lambda x: [1.0 if x["Tc"] <= 1 else 0.0, x["kd49"], x["rating"]])):
        b, s = ols(yw, [cols(x) for x in rw])
        print("  LPM win %-45s late coef %+.3f +- %.3f (SE) n %d  others %s" % (nm, b[1], s[1], len(rw), " ".join("%+.4f(%.4f)" % (bb, ss) for bb, ss in zip(b[2:], s[2:]))))
    # the command at the contact turn in the late class
    d = defaultdict(lambda: [0, 0.0])
    for x in one:
        cm = x["cmd_c"]
        key = "MOVE" if cm[0] == "M" else ("%s %s target %s touching=%s" % (cm[0], cm[1], cm[2], cm[3]))
        d[key][0] += 1
        d[key][1] += x["kd49"]
    print("\none-tower class, command on the contact turn:")
    for k, (n, h) in sorted(d.items(), key=lambda kv: -kv[1][0]):
        print("   %-40s n %3d  kd0-49 %.2f" % (k, n, h / n))
    # conversions arithmetic with the floor counted as the code would (she sees 196, 292, 388, 484, 580, 676 before the top-ups)
    late = [x for x in con if x["t2"] - x["c"] >= 0]
    print("\nlate games (t2 >= c):", len(late), " top-ups before leaving:", dict(sorted(defaultdict(int, {k: sum(1 for x in late if x["npre"] == k) for k in range(8)}).items())))
    for LEAD in (1, 2):
        for KEEP, nm in ((2, "leave at ~388-392 (WAVE_SIM_MIN <= 388, arm 300)"), (3, "leave at ~484-488 (WAVE_SIM_MIN=400 as specified)"), (4, "leave at ~580-584 (WAVE_SIM_MIN=500)")):
            conv = [x for x in late if x["npre"] - (LEAD + x["t2"] - x["c"]) >= KEEP]
            print("  lead %d, keep >= %d top-ups [%s]: %3d of %d late = %.1f %% of %d games; top-ups skipped %.2f"
                  % (LEAD, KEEP, nm, len(conv), len(late), 100.0 * len(conv) / len(G), len(G), mean([LEAD + x["t2"] - x["c"] for x in conv]) if conv else 0))
    # turns from the first tower's build to the first contact, late class
    dd = defaultdict(int)
    for x in late:
        dd[x["c"] - x["t1"]] += 1
    print("  c - t1 in late games:", dict(sorted(dd.items())))
    dd = defaultdict(int)
    for x in late:
        dd[x["t2"] - x["leave"]] += 1
    print("  t2 - leave (walk turns) in late games:", dict(sorted(dd.items())))
    dd = defaultdict(int)
    for x in two:
        dd[x["t2"] - x["leave"]] += 1
    print("  t2 - leave (walk turns) in two-tower games:", dict(sorted(dd.items())))


main()
