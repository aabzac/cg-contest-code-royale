"""(1) retro.csv: v17's own level on v17's Gold games (G6's control). (2) Result value of the first-wave classes on the arena:
logit at equal rating of 'second tower after the contact' and the flips a class shift would be worth. (3) The third mine
before the first tower (order MMBM): share, HP, results at equal rating."""
import sys, csv, json, math, glob
from collections import defaultdict
sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/design-early_proxy")
from lib import *

WT = MAIN + "/.claude/worktrees/next-bot-strategy-candidate-f6620f"

# (1)
rows = []
with open(MAIN + "/replays/study/pv7-2026-11-15/retro.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["version"] == "v17" and r["league"].lower() == "gold":
            rows.append(r)
by = defaultdict(list)
for r in rows:
    by[r["bot"]].append(r)
def fl(r, k):
    try: return float(r[k])
    except ValueError: return 0.0
for b in sorted(by):
    R = by[b]
    k49 = [fl(r, "kd0") + fl(r, "kd25") for r in R]
    k99 = [fl(r, "kd0") + fl(r, "kd25") + fl(r, "kd50") + fl(r, "kd75") for r in R]
    div = sum(1 for r in R if r["diverge"] not in ("", "-1") and 0 <= fl(r, "diverge") < 50)
    print("retro: bot %-4s on v17's Gold games n %d: kd0-49 %s ; kd0-99 %s ; diverged<50 %d (%.1f%%) ; towers at contact %.2f" % (
        b, len(R), ms(k49), ms(k99), div, 100.0 * div / len(R), mean([fl(r, "towersAtContact") for r in R if fl(r, "firstContact") > 0])))

# (2) results
res = {}
for agent in ("6882833", "6882862", "6882887"):
    with open(WT + "/docs/data/arena-%s-games-2026-11-14.json" % agent, encoding="utf-8") as f:
        d = json.load(f)
    for g in d["games"]:
        seat = g["seat"]
        ranks = g.get("ranks")
        won = None
        if ranks:
            won = 1 if ranks[seat] == 0 else 0
        res[str(g["gameId"])] = (won, g["opponent"].get("ratingAtFetch"), g["opponent"].get("pseudo"))
G, turns = game_table(STUDY + "/probe-v17")
for g in G:
    w = res.get(g["gid"])
    g["won"], g["opp"] = (w[0], w[1]) if w else (None, None)
ok = [g for g in G if g["won"] is not None and g["opp"] is not None]
print("games with result and rating: %d ; won %d" % (len(ok), sum(g["won"] for g in ok)))


def logit_fit(X, y, iters=50):
    """Plain Newton logistic regression; returns coefficients and SEs."""
    n, k = len(X), len(X[0])
    b = [0.0] * k
    for _ in range(iters):
        g = [0.0] * k
        H = [[0.0] * k for _ in range(k)]
        for xi, yi in zip(X, y):
            z = sum(bj * xj for bj, xj in zip(b, xi))
            p = 1 / (1 + math.exp(-z))
            for a in range(k):
                g[a] += (yi - p) * xi[a]
                for c in range(k):
                    H[a][c] += p * (1 - p) * xi[a] * xi[c]
        # solve H d = g
        M = [row[:] + [gv] for row, gv in zip(H, g)]
        for i in range(k):
            piv = max(range(i, k), key=lambda r: abs(M[r][i]))
            M[i], M[piv] = M[piv], M[i]
            for r in range(k):
                if r != i:
                    f = M[r][i] / M[i][i]
                    for c in range(i, k + 1):
                        M[r][c] -= f * M[i][c]
        d = [M[i][k] / M[i][i] for i in range(k)]
        b = [bj + dj for bj, dj in zip(b, d)]
        if max(abs(x) for x in d) < 1e-9:
            break
    # covariance = inverse H
    inv = [[0.0] * k for _ in range(k)]
    for col in range(k):
        M = [row[:] + [1.0 if i == col else 0.0] for i, row in enumerate(H)]
        for i in range(k):
            piv = max(range(i, k), key=lambda r: abs(M[r][i]))
            M[i], M[piv] = M[piv], M[i]
            for r in range(k):
                if r != i:
                    f = M[r][i] / M[i][i]
                    for c in range(i, k + 1):
                        M[r][c] -= f * M[i][c]
        for i in range(k):
            inv[i][col] = M[i][k] / M[i][i]
    return b, [math.sqrt(inv[i][i]) for i in range(k)]


def cls(g):
    if g["contact"] is None or g["contact"] >= 50: return "none"
    if g["t2"] is None: return "after"
    d = g["contact"] - g["t2"]
    return "3+" if d >= 3 else ("0-2" if d >= 0 else "after")

for lab in ("3+", "0-2", "after", "none"):
    S = [g for g in ok if cls(g) == lab]
    print(" second tower %-5s n %3d won %.1f%% kd0-49 %.2f opp rating %.2f" % (lab, len(S), 100 * mean([g["won"] for g in S]), mean([g["kd049"] for g in S]), mean([g["opp"] for g in S])))
X = [[1.0, g["opp"] - 21.0, 1.0 if cls(g) == "after" else 0.0, 1.0 if cls(g) == "0-2" else 0.0] for g in ok]
y = [g["won"] for g in ok]
b, s = logit_fit(X, y)
print(" logit(win) ~ 1 + (rating-21) + after + 0-2 : after %.3f +- %.3f ; 0-2 %.3f +- %.3f ; rating %.3f +- %.3f" % (b[2], s[2], b[3], s[3], b[1], s[1]))
# flips if the 'after' games were '0-2' and '0-2' were '3+' (model, at each game's own rating)
def p(g, a, z):
    return 1 / (1 + math.exp(-(b[0] + b[1] * (g["opp"] - 21.0) + b[2] * a + b[3] * z)))
gain_all = sum(p(g, 0, 0) - p(g, 1, 0) for g in ok if cls(g) == "after") + sum(p(g, 0, 0) - p(g, 0, 1) for g in ok if cls(g) == "0-2")
gain_one = sum(p(g, 0, 1) - p(g, 1, 0) for g in ok if cls(g) == "after") + sum(p(g, 0, 0) - p(g, 0, 1) for g in ok if cls(g) == "0-2")
print(" expected wins gained (model, correlational): every late game to '3+': %.1f ; each class one step up: %.1f (of %d games)" % (gain_all, gain_one, len(ok)))
X = [[1.0, g["opp"] - 21.0, g["kd049"]] for g in ok]
b2, s2 = logit_fit(X, y)
print(" logit(win) ~ rating + kd0-49: %.4f +- %.4f per HP ; mean p(1-p) %.3f" % (b2[2], s2[2], mean([(lambda q: q * (1 - q))(1 / (1 + math.exp(-(b2[0] + b2[1] * (g['opp'] - 21.0) + b2[2] * g['kd049'])))) for g in ok])))

# (3) third mine before the first tower
for lab, f in (("MMBT", lambda g: g["order"].startswith("MMBT")), ("MMBM", lambda g: g["order"].startswith("MMBM"))):
    S = [g for g in ok if f(g)]
    print(" order %s n %3d won %.1f%% kd0-49 %s opp %.2f ; t1 %.1f ; enemy barracks stood when ours was built: %.0f%% ; when the third mine was built: %s" % (
        lab, len(S), 100 * mean([g["won"] for g in S]), ms([g["kd049"] for g in S]), mean([g["opp"] for g in S]), mean([g["t1"] for g in S if g["t1"] is not None]),
        100 * mean([1.0 if (g["ebar"] is not None and g["tb"] is not None and g["ebar"] <= g["tb"]) else 0.0 for g in S]),
        ("%.0f%%" % (100 * mean([1.0 if (g["ebar"] is not None and g["m3"] is not None and g["ebar"] <= g["m3"]) else 0.0 for g in S]))) if lab == "MMBM" else "-"))
X = [[1.0, g["opp"] - 21.0, 1.0 if g["order"].startswith("MMBM") else 0.0] for g in ok]
b3, s3 = logit_fit(X, y)
print(" logit(win) ~ rating + MMBM: %.3f +- %.3f" % (b3[2], s3[2]))
# v16 too
