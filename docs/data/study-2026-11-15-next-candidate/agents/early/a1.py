"""(1) The HP our queen loses to knights on turns 0-24 and 25-49 in v17's Gold games: distribution, and the result at equal
opponent rating (logit). Usage: python -B -I a1.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SCALE, boot, load, logit, mean, med, q, se, show

sys.stdout.reconfigure(encoding="utf-8")


def dist(label, xs):
    n = len(xs)
    lo, hi = boot(xs)
    print("  %-22s n %d mean %.2f (95%% %.2f..%.2f) SE %.2f | q25 %.0f median %.0f q75 %.0f q90 %.0f max %.0f | 0: %.1f%%  >=5: %.1f%%  >=10: %.1f%%  >=20: %.1f%%" % (
        label, n, mean(xs), lo, hi, se(xs), q(xs, 25), med(xs), q(xs, 75), q(xs, 90), max(xs),
        100.0 * sum(1 for x in xs if x == 0) / n, 100.0 * sum(1 for x in xs if x >= 5) / n, 100.0 * sum(1 for x in xs if x >= 10) / n, 100.0 * sum(1 for x in xs if x >= 20) / n))


for ver in ("v17", "v16"):
    G = load(ver)
    print("\n== %s: %d games (removed by referee %d)" % (ver, len(G), sum(g["removed"] for g in G)))
    for k, lab in (("kd0", "turns 0-24"), ("kd25", "turns 25-49"), ("kd0_49", "turns 0-49"), ("kd50", "turns 50-74"), ("kd75", "turns 75-99"), ("kd0_99", "turns 0-99")):
        dist(lab, [g[k] for g in G])
    print("  share of the 0-49 HP: turns 0-24 %.1f%%, 25-49 %.1f%%" % (100 * sum(g["kd0"] for g in G) / sum(g["kd0_49"] for g in G), 100 * sum(g["kd25"] for g in G) / sum(g["kd0_49"] for g in G)))
    dist("their queen 0-49", [g["them"]["kd0_49"] for g in G])
    dist("tower dmg to us 0-49", [g["td0_49"] for g in G])
    # as a share of starting HP
    print("  start HP mean %.1f; kd0_49 / startHp mean %.3f" % (mean([g["startHp"] for g in G]), mean([g["kd0_49"] / g["startHp"] for g in G])))
    # result by bucket
    print("  result by HP lost on turns 0-49:")
    for lo, hi in ((0, 1), (1, 5), (5, 10), (10, 15), (15, 20), (20, 30), (30, 999)):
        s = [g for g in G if lo <= g["kd0_49"] < hi]
        if s:
            w = mean([g["won"] for g in s])
            print("    %3d-%-3s  %3d games (%.0f%%)  won %.0f%%  deaths %d  lost races %d  opp rating %.2f  startHp %.0f" % (lo, hi - 1 if hi < 999 else "+", len(s), 100.0 * len(s) / len(G), 100 * w,
                  sum(g["died"] for g in s), sum(1 for g in s if not g["won"] and not g["died"]), mean([g["rating"] for g in s]), mean([g["startHp"] for g in s])))

    # logit at equal opponent rating
    H = [g for g in G if not g["removed"]]
    y = np.array([g["won"] for g in H], float)
    r = np.array([g["rating"] for g in H])
    rc = r - r.mean()
    one = np.ones(len(H))
    def col(k, them=False):
        return np.array([(g["them"][k] if them else g[k]) for g in H], float)
    print("  logit(win) on %d games (referee removals dropped); rating centred at %.2f" % (len(H), r.mean()))
    specs = [
        ("A: rating + kd0_49", ["const", "oppRating", "ourKd0_49"], [one, rc, col("kd0_49")]),
        ("B: + their kd0_49", ["const", "oppRating", "ourKd0_49", "theirKd0_49"], [one, rc, col("kd0_49"), col("kd0_49", True)]),
        ("C: phases", ["const", "oppRating", "ourKd0_24", "ourKd25_49", "theirKd0_49"], [one, rc, col("kd0"), col("kd25"), col("kd0_49", True)]),
        ("D: + startHp, seat", ["const", "oppRating", "ourKd0_49", "theirKd0_49", "startHp/10", "seat"], [one, rc, col("kd0_49"), col("kd0_49", True), col("startHp") / 10, np.array([g["seat"] for g in H], float)]),
        ("E: 0-49 and 50-99", ["const", "oppRating", "ourKd0_49", "ourKd50_99", "theirKd0_49", "theirKd50_99"], [one, rc, col("kd0_49"), col("kd50") + col("kd75"), col("kd0_49", True), col("kd50", True) + col("kd75", True)]),
        ("F: kd share of startHp", ["const", "oppRating", "ourKd0_49/startHp*10", "theirKd0_49/startHp*10"], [one, rc, 10 * col("kd0_49") / col("startHp"), 10 * col("kd0_49", True) / col("startHp")]),
    ]
    for name, names, cols in specs:
        X = np.column_stack(cols)
        b, s, ll = logit(X, y)
        print("   %s  (loglik %.1f)" % (name, ll))
        show(names, b, s)
        if "ourKd0_49" in names:
            i = names.index("ourKd0_49")
            # rating slope's implied scale
            sc = -1.0 / b[1]
            print("    -> price %.3f logit/HP = %+.3f rating points/HP at scale %.2f (SE %.3f); with this fit's own scale %.2f: %+.3f" % (b[i], b[i] * SCALE, SCALE, s[i] * SCALE, sc, b[i] * sc))
    # offset model (fixed scale, as the previous study): win ~ (self - r)/SCALE + c1*kd + c2*theirKd, self fitted as the constant
    X = np.column_stack([one, col("kd0_49"), col("kd0_49", True)])
    off = -rc / SCALE
    # Newton with offset
    b = np.zeros(3)
    for _ in range(60):
        p = 1 / (1 + np.exp(-(off + X @ b)))
        Hm = (X * (p * (1 - p))[:, None]).T @ X
        b = b + np.linalg.solve(Hm, X.T @ (y - p))
    p = 1 / (1 + np.exp(-(off + X @ b)))
    s = np.sqrt(np.diag(np.linalg.inv((X * (p * (1 - p))[:, None]).T @ X)))
    print("   G: offset -(r - mean)/%.2f fixed" % SCALE)
    show(["const", "ourKd0_49", "theirKd0_49"], b, s)
    print("    -> price %+.3f rating points/HP (SE %.3f); offence %+.3f (SE %.3f); ratio %.1f" % (b[1] * SCALE, s[1] * SCALE, b[2] * SCALE, s[2] * SCALE, -b[1] / b[2] if b[2] else float("nan")))
    # bootstrap SE of the price (games)
    import random
    rnd = random.Random(1)
    vals = []
    idx = list(range(len(H)))
    for _ in range(500):
        ii = [rnd.choice(idx) for _ in idx]
        Xb, yb, ob = X[ii], y[ii], off[ii]
        bb = np.zeros(3)
        try:
            for _ in range(40):
                pb = 1 / (1 + np.exp(-(ob + Xb @ bb)))
                bb = bb + np.linalg.solve((Xb * (pb * (1 - pb))[:, None]).T @ Xb, Xb.T @ (yb - pb))
            vals.append(bb[1] * SCALE)
        except Exception:
            pass
    vals.sort()
    print("    bootstrap (500, games): price 95%% %.3f..%.3f" % (vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]))

# pooled v16+v17
G = [g for g in load("v17") + load("v16") if not g["removed"]]
y = np.array([g["won"] for g in G], float)
r = np.array([g["rating"] for g in G])
rc = r - r.mean()
one = np.ones(len(G))
v = np.array([1.0 if g["ver"] == "v17" else 0.0 for g in G])
kd = np.array([g["kd0_49"] for g in G], float)
tk = np.array([g["them"]["kd0_49"] for g in G], float)
X = np.column_stack([one, rc, v, kd, tk])
b, s, ll = logit(X, y)
print("\n== pooled v16+v17 (%d games)" % len(G))
show(["const", "oppRating", "isV17", "ourKd0_49", "theirKd0_49"], b, s)
print("    -> price %+.3f rating points/HP (SE %.3f) at scale %.2f" % (b[3] * SCALE, s[3] * SCALE, SCALE))
X = np.column_stack([one, rc, v, kd, tk, kd * v])
b, s, ll = logit(X, y)
show(["const", "oppRating", "isV17", "ourKd0_49", "theirKd0_49", "ourKd0_49 x isV17"], b, s)
