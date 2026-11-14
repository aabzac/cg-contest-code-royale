"""Independent check of the arena price of HP before turn 50 and of the loss classes (v15+v16 Gold placements).

Run from the worktree root: python -B -I <this file>
win ~ (rating_self - rating_opp)/scale + c1*ourTaken50 + c2*theirTaken50 (+ seat), Newton logistic fit, SE from Fisher info.
"""
import csv, json, math, os, sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/gold-v16-2026-11-14"
AG = {"v15": {6871160: ("arena-6871160-games-2026-11-11.json", "arena-6871160-placement-2026-11-11.json"),
              6871202: ("arena-6871202-games-2026-11-11.json", "arena-6871202-placement-2026-11-11.json"),
              6873629: ("arena-6873629-games-2026-11-11.json", "arena-6873629-placement-2026-11-11.json")},
      "v16": {6881398: ("arena-6881398-games-2026-11-14.json", "arena-6881398-placement-2026-11-14.json"),
              6881967: ("arena-6881967-games-2026-11-14.json", "arena-6881967-placement-2026-11-14.json"),
              6882053: ("arena-6882053-games-2026-11-14.json", "arena-6882053-placement-2026-11-14.json")}}
SELF = {"v15": 21.88, "v16": 21.82}
SCALE = 2.89


def meta(name):
    out = {}
    for agent, (man, snap) in AG[name].items():
        p = json.load(open(os.path.join("docs/data", snap), encoding="utf-8"))
        keep = {g["gameId"] for g in p["battles"]["games"] if g["done"]}
        m = json.load(open(os.path.join("docs/data", man), encoding="utf-8"))
        for g in m["games"]:
            if g["gameId"] in keep and min(g["scores"]) >= 0:
                s = g["seat"]
                out[str(g["gameId"])] = dict(r=g["opponent"]["ratingAtFetch"], seat=s, won=g["ranks"][s] < g["ranks"][1 - s])
    return out


def taken(path, ids):
    t = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, -1])  # our kd<50, their kd<50, our kd>=50, their kd>=50, last turn
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            gid = row["gid"]
            if gid not in ids:
                continue
            us, tt, kd = int(row["us"]), int(row["t"]), float(row["kd"])
            v = t[gid]
            if us == 1:
                v[0 if tt < 50 else 2] += kd
                v[4] = max(v[4], tt)
            else:
                v[1 if tt < 50 else 3] += kd
    return t


def fit(X, y, off):
    k = len(X[0]); b = [0.0] * k
    for _ in range(50):
        g = [0.0] * k; H = [[0.0] * k for _ in range(k)]
        for xi, yi, oi in zip(X, y, off):
            z = oi + sum(bj * xj for bj, xj in zip(b, xi)); p = 1 / (1 + math.exp(-z))
            for a in range(k):
                g[a] += (yi - p) * xi[a]
                for c in range(k):
                    H[a][c] += p * (1 - p) * xi[a] * xi[c]
        # solve H d = g
        n = k; A = [H[i][:] + [g[i]] for i in range(n)]
        for i in range(n):
            piv = max(range(i, n), key=lambda r: abs(A[r][i])); A[i], A[piv] = A[piv], A[i]
            for r in range(n):
                if r != i:
                    f = A[r][i] / A[i][i]
                    A[r] = [x - f * yv for x, yv in zip(A[r], A[i])]
        d = [A[i][n] / A[i][i] for i in range(n)]
        b = [bj + dj for bj, dj in zip(b, d)]
        if max(abs(x) for x in d) < 1e-9:
            break
    # covariance = inv(H)
    n = k; A = [H[i][:] + [1.0 if j == i else 0.0 for j in range(n)] for i in range(n)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(A[r][i])); A[i], A[piv] = A[piv], A[i]
        for r in range(n):
            if r != i:
                f = A[r][i] / A[i][i]
                A[r] = [x - f * yv for x, yv in zip(A[r], A[i])]
    se = [math.sqrt(A[i][n + i] / A[i][i]) for i in range(n)]
    return b, se


rows = []
for name, sub in (("v15", "probe-v15"), ("v16", "probe")):
    m = meta(name)
    t = taken(os.path.join(MAIN, sub, "turns.csv"), set(m))
    for gid, info in m.items():
        if gid in t:
            v = t[gid]
            rows.append(dict(name=name, **info, our50=v[0], their50=v[1], our_late=v[2], their_late=v[3]))
print("games", len(rows), {n: sum(1 for r in rows if r["name"] == n) for n in ("v15", "v16")})
off = [(SELF[r["name"]] - r["r"]) / SCALE for r in rows]
y = [1 if r["won"] else 0 for r in rows]
for label, cols in (("our50 only", ["our50"]), ("our50 + their50", ["our50", "their50"]),
                    ("our50 + their50 + late both", ["our50", "their50", "our_late", "their_late"])):
    X = [[1.0] + [r[c] for c in cols] for r in rows]
    b, se = fit(X, y, off)
    print(label)
    for c, bj, sj in zip(["const"] + cols, b, se):
        print(f"  {c:12s} {bj:+.4f} logit/HP (SE {sj:.4f})  -> {bj * SCALE:+.3f} rating points per HP")
mean50 = sum(r["our50"] for r in rows) / len(rows)
print(f"our HP to knights before t50, mean {mean50:.2f}; theirs {sum(r['their50'] for r in rows) / len(rows):.2f}")
