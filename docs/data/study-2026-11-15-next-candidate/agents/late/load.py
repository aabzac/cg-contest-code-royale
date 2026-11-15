"""Loader for the late-game reader: ArenaProbe csv of v17/v16 Gold games and the local probe folders, plus manifests.
Read-only on the repository; caches pickles next to this file."""
import csv
import json
import math
import os
import pickle
import random

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
WT = MAIN + "/.claude/worktrees/next-bot-strategy-candidate-f6620f"
STUDY = MAIN + "/replays/study/gold-v17-2026-11-14"
AGENTS = {"v16": (6881398, 6881967, 6882053), "v17": (6882833, 6882862, 6882887)}

INT_COLS = None
STR_COLS = {"cmd", "what", "touchKind", "targetKind"}


def _num(x):
    try:
        return int(x)
    except ValueError:
        try:
            return float(x)
        except ValueError:
            return x


def read_turns(path):
    games = {}
    with open(path, encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split(",")
        for line in f:
            p = line.rstrip("\n").split(",")
            r = {}
            for h, v in zip(header, p):
                r[h] = v if h in STR_COLS else _num(v)
            g = games.setdefault(r["gid"], {1: [], 0: []})
            g[r["us"]].append(r)
    for g in games.values():
        for k in (0, 1):
            g[k].sort(key=lambda r: r["t"])
    return games


def read_csv(path):
    out = []
    with open(path, encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split(",")
        for line in f:
            p = line.rstrip("\n").split(",")
            out.append({h: _num(v) for h, v in zip(header, p)})
    return out


def manifests(version):
    meta = {}
    for up, a in enumerate(AGENTS[version], 1):
        m = json.load(open("%s/docs/data/arena-%d-games-2026-11-14.json" % (WT, a), encoding="utf-8"))
        for g in m["games"]:
            seat = g["seat"]
            meta[g["gameId"]] = {
                "upload": up, "seat": seat, "opp": g["opponent"]["pseudo"], "oppAgent": g["opponent"]["agentId"],
                "rating": g["opponent"]["ratingAtFetch"], "rank": g["ranks"][seat], "score": g["scores"][seat],
                "oppScore": g["scores"][1 - seat], "won": g["ranks"][seat] == 0, "seed": g["seed"],
            }
    return meta


def load(name):
    """name: 'v17', 'v16' (arena) or a local folder name like 'local-v17-vs-rival1'."""
    cache = os.path.join(HERE, name + ".pkl")
    if os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    d = STUDY + ("/probe-" + name if name in AGENTS else "/" + name)
    turns = read_turns(d + "/turns.csv")
    events = read_csv(d + "/events.csv")
    waves = read_csv(d + "/waves.csv")
    ev, wv = {}, {}
    for e in events:
        ev.setdefault(e["gid"], []).append(e)
    for w in waves:
        wv.setdefault(w["gid"], []).append(w)
    games = {}
    if name in AGENTS:
        meta = manifests(name)
    else:
        meta = {}
        for g in read_csv(d + "/games.csv"):
            meta[g["gid"]] = {"upload": 0, "seat": g["seat"], "opp": name.split("-vs-")[1], "rating": float("nan"),
                              "score": g["score"], "oppScore": g["oppScore"], "won": g["won"] == 1, "draw": g["draw"] == 1,
                              "seed": g["seed"], "turnsPlayed": g["turns"]}
    for gid, t in turns.items():
        us, op = t[1], t[0]
        m = dict(meta.get(gid, {}))
        last_us, last_op = us[-1], op[-1]
        m["n"] = len(us)
        m["dead"] = last_us["hpAfter"] <= 0
        m["kill"] = last_op["hpAfter"] <= 0
        m["race"] = (not m["dead"]) and (not m["kill"]) and len(us) == 250
        m["hpEnd"] = last_us["hpAfter"]
        m["oppHpEnd"] = last_op["hpAfter"]
        m["startHp"] = us[0]["hp"]
        games[gid] = {"us": us, "op": op, "ev": ev.get(gid, []), "wv": wv.get(gid, []), "m": m}
    pickle.dump(games, open(cache, "wb"), protocol=4)
    return games


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def se(xs):
    xs = list(xs)
    n = len(xs)
    if n < 2:
        return float("nan")
    m = sum(xs) / n
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n)


def boot_ci(xs, stat=mean, n=2000, seed=1):
    xs = list(xs)
    if not xs:
        return (float("nan"), float("nan"))
    rnd = random.Random(seed)
    vals = []
    for _ in range(n):
        s = [xs[rnd.randrange(len(xs))] for _ in xs]
        vals.append(stat(s))
    vals.sort()
    return vals[int(0.025 * n)], vals[int(0.975 * n) - 1]


def boot_diff(a, b, stat=mean, n=2000, seed=1):
    """95 % interval of stat(b) - stat(a), games resampled within each group."""
    a, b = list(a), list(b)
    rnd = random.Random(seed)
    vals = []
    for _ in range(n):
        sa = [a[rnd.randrange(len(a))] for _ in a]
        sb = [b[rnd.randrange(len(b))] for _ in b]
        vals.append(stat(sb) - stat(sa))
    vals.sort()
    return vals[int(0.025 * n)], vals[int(0.975 * n) - 1]


def prop_se(k, n):
    p = k / n if n else float("nan")
    return math.sqrt(p * (1 - p) / n) if n else float("nan")


def logit_fit(X, y, iters=50, ridge=0.0):
    """Plain Newton logistic regression. X: list of rows (with the intercept included by the caller). Returns beta, se."""
    k = len(X[0])
    b = [0.0] * k
    for _ in range(iters):
        g = [0.0] * k
        H = [[0.0] * k for _ in range(k)]
        for xi, yi in zip(X, y):
            z = sum(bj * xj for bj, xj in zip(b, xi))
            p = 1 / (1 + math.exp(-max(-30, min(30, z))))
            w = p * (1 - p)
            for i in range(k):
                g[i] += (yi - p) * xi[i]
                for j in range(k):
                    H[i][j] += w * xi[i] * xi[j]
        for i in range(k):
            H[i][i] += ridge
            g[i] -= ridge * b[i]
        inv = invert(H)
        step = [sum(inv[i][j] * g[j] for j in range(k)) for i in range(k)]
        b = [bi + si for bi, si in zip(b, step)]
        if max(abs(s) for s in step) < 1e-9:
            break
    inv = invert(H)
    return b, [math.sqrt(max(inv[i][i], 0)) for i in range(k)]


def invert(M):
    n = len(M)
    A = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(M)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[piv] = A[piv], A[c]
        d = A[c][c]
        if abs(d) < 1e-12:
            d = 1e-12
        A[c] = [v / d for v in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [vr - f * vc for vr, vc in zip(A[r], A[c])]
    return [row[n:] for row in A]


if __name__ == "__main__":
    for v in ("v17", "v16"):
        g = load(v)
        dead = sum(1 for x in g.values() if x["m"]["dead"])
        won = sum(1 for x in g.values() if x["m"]["won"])
        races = sum(1 for x in g.values() if x["m"]["race"])
        lostr = sum(1 for x in g.values() if x["m"]["race"] and not x["m"]["won"])
        print(v, len(g), "won", won, "dead", dead, "races", races, "lost races", lostr)
