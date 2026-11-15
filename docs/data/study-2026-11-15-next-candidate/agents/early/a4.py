"""(4) Cheap (<= 2 HP) against costly (>= 10 HP) first 50 turns: bot-controlled features against map/opponent features.
OLS with HC1 SE on kd0_49; the nested R2; a logit of costly against cheap. Usage: python -B -I a4.py [v17|v16|both]"""
import math
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SCALE, boot, load, logit, mean, med, ols, q, se, show

sys.stdout.reconfigure(encoding="utf-8")
which = sys.argv[1] if len(sys.argv) > 1 else "v17"
G = load("v17") if which == "v17" else load("v16") if which == "v16" else load("v17") + load("v16")
G = [g for g in G if not g["removed"]]
N = len(G)
print("== %s: %d games (referee removals dropped) ==" % (which, N))


def d(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


def chord(bx, by, qx, qy, tx, ty, R):
    """Length of the segment B->Q inside the circle (T, R)."""
    dx, dy = qx - bx, qy - by
    L = math.hypot(dx, dy)
    if L < 1e-9:
        return 0.0
    ux, uy = dx / L, dy / L
    fx, fy = bx - tx, by - ty
    b = fx * ux + fy * uy
    c = fx * fx + fy * fy - R * R
    disc = b * b - c
    if disc <= 0:
        return 0.0
    s = math.sqrt(disc)
    t0, t1 = max(0.0, -b - s), min(L, -b + s)
    return max(0.0, t1 - t0)


def trange(hp, r=75.0):
    return math.sqrt((hp * 1000.0 + math.pi * r * r) / math.pi)


# derived features
for g in G:
    g["has"] = g["c1"] is not None and g["c1"] < 50
    g["arr"] = g["c1"] if g["has"] else 50          # the wave's arrival (censored at 50)
    g["lead1"] = g["arr"] - g["tw1"] if g["tw1"] is not None else None
    g["lead2"] = g["arr"] - g["tw2"] if g["tw2"] is not None else None
    g["gap12"] = g["tw2"] - g["tw1"] if g["tw2"] is not None and g["tw1"] is not None else None
    g["d12"] = d(g["tw1_x"], g["tw1_y"], g["tw2_x"], g["tw2_y"]) if g["tw2"] is not None and g["tw1"] is not None else None
    if g["eBk1"] is not None and g["tw1"] is not None:
        g["tw1_eb"] = d(g["tw1_x"], g["tw1_y"], g["eBk1_x"], g["eBk1_y"])
        g["tw2_eb"] = d(g["tw2_x"], g["tw2_y"], g["eBk1_x"], g["eBk1_y"]) if g["tw2"] is not None else None
        g["tw2back"] = (g["tw2_eb"] - g["tw1_eb"]) if g["tw2"] is not None else None     # > 0: the second tower lies farther from the enemy barracks than the first
        if g["has"]:
            qx, qy = g["c1_qx"], g["c1_qy"]
            g["q_eb"] = d(qx, qy, g["eBk1_x"], g["eBk1_y"])
            g["behind1"] = g["q_eb"] - g["tw1_eb"]                                      # > 0: the queen is farther from the enemy barracks than her first tower
            R = trange(g["c1_thpSum"] / max(1.0, g["c1_T"])) if g["c1_T"] >= 1 else 0
            g["chord1"] = chord(g["eBk1_x"], g["eBk1_y"], qx, qy, g["tw1_x"], g["tw1_y"], R) if g["c1_T"] >= 1 else 0.0
        else:
            g["q_eb"] = g["behind1"] = g["chord1"] = None
    else:
        g["tw1_eb"] = g["tw2_eb"] = g["tw2back"] = g["q_eb"] = g["behind1"] = g["chord1"] = None
    g["eLat"] = abs(g["eBk1_latUs"]) if g["eBk1_latUs"] is not None else None
    g["ep1hp"] = g["eps"][0]["hp"] if g["eps"] and g["eps"][0]["start"] < 50 else 0


def table(title, feats, a, b, la, lb):
    print("\n  %s: %s (n %d) against %s (n %d)" % (title, la, len(a), lb, len(b)))
    for k, lab in feats:
        xa = [g[k] for g in a if g.get(k) is not None]
        xb = [g[k] for g in b if g.get(k) is not None]
        if not xa or not xb:
            continue
        diff = mean(xb) - mean(xa)
        sd = math.sqrt(se(xa) ** 2 + se(xb) ** 2)
        print("    %-52s %8.2f  %8.2f   diff %+8.2f  (z %+5.1f)" % (lab, mean(xa), mean(xb), diff, diff / sd if sd > 0 else float("nan")))


cheap = [g for g in G if g["kd0_49"] <= 2]
costly = [g for g in G if g["kd0_49"] >= 10]
mid = [g for g in G if 2 < g["kd0_49"] < 10]
print("  cheap (<=2 HP) %d (%.0f%%), middle %d (%.0f%%), costly (>=10) %d (%.0f%%); HP in costly games = %.0f%% of all HP on 0-49" % (len(cheap), 100.0 * len(cheap) / N, len(mid), 100.0 * len(mid) / N, len(costly), 100.0 * len(costly) / N,
      100.0 * sum(g["kd0_49"] for g in costly) / sum(g["kd0_49"] for g in G)))
print("  won: cheap %.0f%%, middle %.0f%%, costly %.0f%%" % (100 * mean([g["won"] for g in cheap]), 100 * mean([g["won"] for g in mid]), 100 * mean([g["won"] for g in costly])))
UNC = [("rating", "opponent's rating"), ("startHp", "starting HP"), ("seat", "our seat"), ("eBk1", "enemy knight barracks built (turn)"), ("eRel1", "enemy's first knight release (turn)"), ("eRel1Dist", "its distance to our queen"),
       ("eRel1Fwd", "enemy barracks' fwd (its own frame)"), ("eLat", "enemy barracks' lateral offset from our diagonal"), ("eRel2", "enemy's second release (turn)"), ("eKn35", "enemy knights released before turn 35"), ("eKn50", "enemy knights released before turn 50"),
       ("arr", "first contact turn (50 if none)"), ("c1_k500", "knights within 500 at contact"), ("c1_kHpSum500", "knights' HP sum within 500 at contact")]
CON = [("mine2", "second mine (turn)"), ("bk1", "our barracks (turn)"), ("tw1", "first tower built (turn)"), ("tw1_700", "first tower at 700 (turn)"), ("tw2", "second tower built (turn)"), ("gap12", "turns from tower 1 to tower 2"),
       ("tw3", "third tower built (turn)"), ("tw1_home", "first tower's distance from home corner"), ("tw1_fwd", "first tower's fwd"), ("tw1_lat", "first tower's lateral offset (signed)"), ("d12", "distance between towers 1 and 2"),
       ("tw2back", "tower 2 farther from enemy barracks than tower 1 by"), ("tw1_eb", "tower 1's distance to the enemy barracks"), ("lead1", "contact turn - tower 1 turn"), ("lead2", "contact turn - tower 2 turn"),
       ("c1_T", "towers standing at contact"), ("c1_thpSum", "tower HP sum at contact"), ("c1_nearT", "queen's distance to nearest tower at contact"), ("c1_nearTHp", "nearest tower's HP at contact"), ("behind1", "queen farther from enemy barracks than tower 1 by"),
       ("chord1", "knights' straight path inside tower 1's range"), ("topups_c1", "top-ups before contact"), ("T@25", "towers at turn 25"), ("thp@25", "tower HP sum at turn 25"), ("T@30", "towers at turn 30"), ("T@40", "towers at turn 40"), ("M@25", "mines at 25"), ("inc@25", "income at 25")]
table("map/opponent features", UNC, cheap, costly, "cheap", "costly")
table("bot-timed features", CON, cheap, costly, "cheap", "costly")
print("  class at contact: cheap %s ; costly %s" % (Counter(g["c1_cls"] for g in cheap if g["has"]).most_common(), Counter(g["c1_cls"] for g in costly if g["has"]).most_common()))

# ---------- regressions on kd0_49 ----------
R = [g for g in G if g["has"] and g["eRel1"] is not None and g["tw2"] is not None and g["eBk1"] is not None and g["eRel2"] is not None]
print("\n  regressions on %d games with a contact before 50, an enemy barracks and two enemy releases" % len(R))
y = np.array([g["kd0_49"] for g in R], float)


def col(k, f=None):
    return np.array([(f(g) if f else g[k]) for g in R], float)


def z(x):
    return (x - x.mean()) / x.std()


U = [("oppRating", col("rating")), ("startHp/10", col("startHp") / 10), ("seat", col("seat")), ("eRel1 (turn)", col("eRel1")), ("eRel1Dist/100", col("eRel1Dist") / 100), ("eRel2-eRel1 (cap 20)", np.minimum(col("eRel2") - col("eRel1"), 20)),
     ("eKn35/4", col("eKn35") / 4), ("eKn50-35 /4", (col("eKn50") - col("eKn35")) / 4), ("eLat/100", col("eLat") / 100)]
one = ("const", np.ones(len(R)))


def run(name, cols, quiet=False):
    X = np.column_stack([c for _, c in cols])
    b, s, r2 = ols(X, y)
    n, k = X.shape
    adj = 1 - (1 - r2) * (n - 1) / (n - k)
    if not quiet:
        print("   %s: R2 %.3f (adj %.3f), n %d" % (name, r2, adj, n))
        show([nm for nm, _ in cols], b, s)
    return b, s, r2, adj


b, s, r2u, adju = run("U: map/opponent only", [one] + U)
Cset = [("tw1 (turn)", col("tw1")), ("gap tw1->tw2 (turns)", col("gap12")), ("tw1 home dist/100", col("tw1_home") / 100), ("d(tw1,tw2)/100", col("d12") / 100), ("tw2 back of tw1 /100", col("tw2back") / 100), ("tw1 to enemy barracks /100", col("tw1_eb") / 100)]
b, s, r2c, adjc = run("U + bot-timed (pre-contact, not using the contact turn)", [one] + U + Cset)
print("   -> share of the variance of kd0_49: map/opponent %.1f%% (adj %.1f%%); bot-timed features add %.1f points (adj %.1f)" % (100 * r2u, 100 * adju, 100 * (r2c - r2u), 100 * (adjc - adju)))
b, s, r2o, adjo = run("bot-timed only", [one] + Cset)
# with the arrival turn as a control: lead of tower 2
W = [("contact turn", col("arr")), ("knights within 500 at contact", col("c1_k500"))]
b, s, r2a, adja = run("U + contact turn", [one] + U + W)
L2 = [("lead2 >= 3 (ref: tw2 within 2 of contact)", np.array([1.0 if g["lead2"] >= 3 else 0.0 for g in R])), ("lead2 <= -3", np.array([1.0 if g["lead2"] <= -3 else 0.0 for g in R]))]
b, s, r2l, adjl = run("U + contact turn + the second tower's lead (classes)", [one] + U + W + L2)
i = 1 + len(U) + len(W)
n3 = sum(1 for g in R if g["lead2"] >= 3)
nm = sum(1 for g in R if -3 < g["lead2"] < 3)
nl = sum(1 for g in R if g["lead2"] <= -3)
print("   -> at equal wave (release turn, distance, count, contact turn): second tower 3+ turns before contact %+.2f HP (SE %.2f) against within 2 turns; 3+ turns after %+.2f (SE %.2f)" % (b[i], s[i], b[i + 1], s[i + 1]))
print("      games: lead>=3 %d, within 2 %d, <=-3 %d; if every game had lead>=3: %.2f HP a game over all %d games (%.2f over the %d regressed)" % (n3, nm, nl, (nm * b[i] + nl * (b[i] - b[i + 1])) / N, N, (nm * b[i] + nl * (b[i] - b[i + 1])) / len(R), len(R)))
b, s, r2l2, _ = run("U + contact turn + lead2 linear (clipped -5..8)", [one] + U + W + [("lead2 clipped", np.clip(col("lead2"), -5, 8))])
b, s, r2t, _ = run("U + contact turn + towers standing at contact", [one] + U + W + [("two+ towers at contact", np.array([1.0 if g["c1_T"] >= 2 else 0.0 for g in R]))])
b, s, r2n, _ = run("U + contact turn + two towers + queen away from tower (>130)", [one] + U + W + [("two+ towers at contact", np.array([1.0 if g["c1_T"] >= 2 else 0.0 for g in R])), ("nearT > 130 at contact", np.array([1.0 if g["c1_nearT"] > 130 else 0.0 for g in R])),
                                                                                              ("behind tower 1 by /100", col("behind1") / 100), ("chord in tower-1 range /100", col("chord1") / 100)])
b, s, r2f, adjf = run("everything (U + contact + bot-timed + state)", [one] + U + W + Cset + [("lead2 clipped", np.clip(col("lead2"), -5, 8)), ("nearT > 130 at contact", np.array([1.0 if g["c1_nearT"] > 130 else 0.0 for g in R])), ("chord in tower-1 range /100", col("chord1") / 100)])
print("   -> R2 ladder: U %.3f; U+bot-timed %.3f; U+contact turn %.3f; +lead2 classes %.3f; +two towers %.3f; +state %.3f; everything %.3f (adj %.3f)" % (r2u, r2c, r2a, r2l, r2t, r2n, r2f, adjf))

# the same with tw1 as the only bot-timed variable (set before any wave is near)
b, s, r2x, _ = run("U + tw1 only", [one] + U + [("tw1 (turn)", col("tw1"))])
b, s, r2x, _ = run("U + tw2 only", [one] + U + [("tw2 (turn)", col("tw2"))])

# logit costly vs cheap
S = [g for g in R if g["kd0_49"] <= 2 or g["kd0_49"] >= 10]
yy = np.array([1.0 if g["kd0_49"] >= 10 else 0.0 for g in S])
def colS(f):
    return np.array([f(g) for g in S], float)
names = ["const", "oppRating", "eRel1", "eRel1Dist/100", "eKn35/4", "eLat/100", "startHp/10"]
Xs = [np.ones(len(S)), colS(lambda g: g["rating"] - 20.3), colS(lambda g: g["eRel1"] - 13), colS(lambda g: g["eRel1Dist"] / 100 - 10), colS(lambda g: g["eKn35"] / 4), colS(lambda g: g["eLat"] / 100), colS(lambda g: g["startHp"] / 10)]
b, s, ll0 = logit(np.column_stack(Xs), yy)
print("\n  logit costly (>=10) against cheap (<=2), %d games: map/opponent only, loglik %.1f" % (len(S), ll0))
show(names, b, s)
Xs2 = Xs + [colS(lambda g: g["tw1"] - 13), colS(lambda g: g["gap12"] - 10)]
b, s, ll1 = logit(np.column_stack(Xs2), yy)
print("  + tw1, gap tw1->tw2: loglik %.1f (LR %.1f on 2 df)" % (ll1, 2 * (ll1 - ll0)))
show(names + ["tw1", "gap12"], b, s)
Xs3 = Xs + [colS(lambda g: g["arr"] - 26), colS(lambda g: 1.0 if g["lead2"] >= 3 else 0.0), colS(lambda g: 1.0 if g["lead2"] <= -3 else 0.0)]
b, s, ll2 = logit(np.column_stack(Xs3), yy)
print("  + contact turn, lead2 classes: loglik %.1f (LR %.1f on 3 df)" % (ll2, 2 * (ll2 - ll0)))
show(names + ["contact turn", "lead2>=3", "lead2<=-3"], b, s)

# the natural experiment: at the same contact turn, tw2 early or late
print("\n  by the contact turn and the second tower's lead (games, kd0_49 mean, SE, won %):")
for lo, hi in ((18, 22), (22, 24), (24, 26), (26, 28), (28, 31), (31, 50)):
    row = []
    for la, f in (("lead>=3", lambda g: g["lead2"] >= 3), ("0..2", lambda g: 0 <= g["lead2"] <= 2), ("-1..-2", lambda g: -2 <= g["lead2"] <= -1), ("<=-3", lambda g: g["lead2"] <= -3)):
        s_ = [g for g in R if lo <= g["arr"] < hi and f(g)]
        row.append("%s: %3d g %5.1f (%.1f) %3.0f%%" % (la, len(s_), mean([g["kd0_49"] for g in s_]) if s_ else float("nan"), se([g["kd0_49"] for g in s_]) if len(s_) > 1 else float("nan"), 100 * mean([g["won"] for g in s_]) if s_ else float("nan")))
    print("    contact %2d-%2d | %s" % (lo, hi - 1, " | ".join(row)))
print("\n  lead2 distribution:", sorted(Counter(int(max(-6, min(10, g["lead2"]))) for g in R).items()))
print("  kd0_49 by lead2:", ", ".join("%d: %.1f (n %d)" % (k, mean([g["kd0_49"] for g in R if int(max(-6, min(10, g["lead2"]))) == k]), sum(1 for g in R if int(max(-6, min(10, g["lead2"]))) == k)) for k in range(-6, 11)))
# what drives tw2 and the gap: geometry
b_, s_, r2g = ols(np.column_stack([np.ones(len(R)), col("tw1"), col("d12") / 100, col("arr")]), col("tw2"))
print("\n  tw2 ~ const + tw1 + d(tw1,tw2)/100 + contact turn: R2 %.3f" % r2g)
show(["const", "tw1", "d12/100", "contact turn"], b_, s_)
print("  gap tw1->tw2: mean %.1f, sd %.1f; q10 %.0f q50 %.0f q90 %.0f; d12 mean %.0f sd %.0f; tw1 sd %.1f" % (mean([g["gap12"] for g in R]), np.std([g["gap12"] for g in R]), q([g["gap12"] for g in R], 10), med([g["gap12"] for g in R]), q([g["gap12"] for g in R], 90),
      mean([g["d12"] for g in R]), np.std([g["d12"] for g in R]), np.std([g["tw1"] for g in R])))
