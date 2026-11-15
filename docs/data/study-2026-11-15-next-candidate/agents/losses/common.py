"""Shared loader for the v17 loss anatomy (label: losses). Read-only on the repository and the main checkout.

Inputs:
  <MAIN>/replays/study/gold-v17-2026-11-14/probe-v17/, probe-v16/  ArenaProbe turns.csv / events.csv / waves.csv
  <WT>/docs/data/arena-<agent>-games-2026-11-14.json and arena-<agent>-placement-2026-11-14.json
  <MAIN>/replays/arena/v17/gold/upload-03/checks/arena-compare.json (the Gold scale and the versions' ratings)
"""
import csv
import json
import math
import os
import pickle
import random

MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
WT = MAIN + "/.claude/worktrees/next-bot-strategy-candidate-f6620f"
HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = {"v17": MAIN + "/replays/study/gold-v17-2026-11-14/probe-v17", "v16": MAIN + "/replays/study/gold-v17-2026-11-14/probe-v16"}
AGENTS = {"v16": (6881398, 6881967, 6882053), "v17": (6882833, 6882862, 6882887)}
BANDS = (("<17", -99, 17), ("17-20", 17, 20), ("20-22", 20, 22), ("22+", 22, 99))
PHASES = ((0, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 250))
PH_NAMES = ["%d-%d" % (a, b - 1) for a, b in PHASES]
INT = {"gid", "seat", "us", "t", "hp", "hpAfter", "kd", "td", "gold", "income", "site", "touch", "touchHp", "targetCov", "T", "M", "B", "nearTHp", "k250",
       "k500", "k800", "eKnights", "oKnights", "eGiants", "covFree", "covFreeGold", "minesCov", "towersLow", "thpSum", "qCov", "eTow", "kHpMax500", "kHpSum500",
       "kHpSum250", "towersCov", "minTHp", "towersIn510", "towersIn400", "bestCov180", "bestCov300", "bestCovFull300", "barracks", "dist", "enemyTowers",
       "enemyTowerHp", "goldLeft", "damage", "contactTurns", "maxMine", "rate", "covered"}
FLOAT = {"qx", "qy", "targetDist", "nearT", "nearK", "nearCovFree", "nearFree", "fwd", "x", "y", "homeDist", "ownQueenDist", "enemyQueenDist", "minTDist",
         "lowTDist", "lowTCovDist"}


def read(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            for k, v in r.items():
                if k in INT:
                    r[k] = int(v)
                elif k in FLOAT:
                    r[k] = float(v)
            rows.append(r)
    return rows


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / float(len(xs)) if xs else float("nan")


def sd(xs):
    n = len(xs)
    if n < 2:
        return float("nan")
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def se(xs):
    return sd(xs) / math.sqrt(len(xs)) if len(xs) > 1 else float("nan")


def band(r):
    for name, lo, hi in BANDS:
        if lo <= r < hi:
            return name


def phase_of(t):
    for i, (a, b) in enumerate(PHASES):
        if a <= t < b:
            return i
    return len(PHASES) - 1


def boot_mean(xs, n=2000, seed=1):
    """95 % bootstrap interval of the mean of xs (games resampled)."""
    rnd = random.Random(seed)
    k = len(xs)
    if k == 0:
        return float("nan"), float("nan")
    ms = []
    for _ in range(n):
        ms.append(sum(xs[rnd.randrange(k)] for _ in range(k)) / k)
    ms.sort()
    return ms[int(0.025 * n)], ms[int(0.975 * n) - 1]


def boot_diff(a, b, n=2000, seed=1):
    """95 % bootstrap interval of mean(b) - mean(a), each resampled within itself."""
    rnd = random.Random(seed)
    ka, kb = len(a), len(b)
    if ka == 0 or kb == 0:
        return float("nan"), float("nan")
    ds = []
    for _ in range(n):
        ma = sum(a[rnd.randrange(ka)] for _ in range(ka)) / ka
        mb = sum(b[rnd.randrange(kb)] for _ in range(kb)) / kb
        ds.append(mb - ma)
    ds.sort()
    return ds[int(0.025 * n)], ds[int(0.975 * n) - 1]


def boot_stat(items, stat, n=2000, seed=1):
    """95 % bootstrap interval of stat(list of items), items resampled."""
    rnd = random.Random(seed)
    k = len(items)
    vals = []
    for _ in range(n):
        vals.append(stat([items[rnd.randrange(k)] for _ in range(k)]))
    vals.sort()
    return vals[int(0.025 * n)], vals[int(0.975 * n) - 1]


def meta(name):
    out = {}
    for upload, agent in enumerate(AGENTS[name], 1):
        p = json.load(open(os.path.join(WT, "docs", "data", "arena-%d-placement-2026-11-14.json" % agent), encoding="utf-8"))
        keep = {g["gameId"] for g in p["battles"]["games"] if g["done"]}
        assert len(keep) == 90, (name, agent, len(keep))
        m = json.load(open(os.path.join(WT, "docs", "data", "arena-%d-games-2026-11-14.json" % agent), encoding="utf-8"))
        n = 0
        for g in m["games"]:
            if g["gameId"] not in keep:
                continue
            n += 1
            seat = g["seat"]
            out[g["gameId"]] = {"gid": g["gameId"], "rating": g["opponent"]["ratingAtFetch"], "opp": g["opponent"]["pseudo"], "oppAgent": g["opponent"]["agentId"],
                                "seat": seat, "upload": upload, "won": g["ranks"][seat] < g["ranks"][1 - seat], "scores": g["scores"],
                                "ourScore": g["scores"][seat], "theirScore": g["scores"][1 - seat], "removed": min(g["scores"]) < 0, "seed": g["seed"]}
        assert n == 90, (name, agent, n)
    return out


def scale_and_ratings():
    gold = json.load(open(MAIN + "/replays/arena/v17/gold/upload-03/checks/arena-compare.json", encoding="utf-8"))["leagues"]["gold"]
    return gold["scale"], {k: gold["labels"][k]["performance"] for k in ("v16", "v17")}


def episodes(rs):
    """Runs of consecutive contact turns (k250 > 0) of one seat's rows (sorted by t): list of lists of rows."""
    eps, cur = [], None
    for r in rs:
        if r["k250"] > 0:
            if cur is None:
                cur = []
                eps.append(cur)
            cur.append(r)
        else:
            cur = None
    return eps


def build_game(rs, ts, info):
    v = dict(info)
    v["len"] = len(rs)
    v["start"] = rs[0]["hp"]
    v["died"] = rs[-1]["hpAfter"] <= 0
    v["killed"] = ts[-1]["hpAfter"] <= 0
    v["final"] = rs[-1]["hpAfter"] - ts[-1]["hpAfter"]   # our HP less theirs at the end
    if v["removed"]:
        c = "removed"
    elif v["died"] and v["killed"]:
        c = "double death"
    elif v["died"]:
        c = "death"
    elif v["killed"]:
        c = "kill"
    else:
        c = "race"
    v["how"] = c
    v["cls"] = ("won " if v["won"] else "lost ") + c
    n = len(PHASES)
    for who, rows in (("o", rs), ("e", ts)):
        v[who + "kd"] = [0] * n
        v[who + "td"] = [0] * n
        v[who + "lost"] = [0] * n
        for r in rows:
            p = phase_of(r["t"])
            v[who + "kd"][p] += r["kd"]
            v[who + "td"][p] += r["td"]
            v[who + "lost"][p] += r["hp"] - r["hpAfter"]
    v["deficit"] = [v["olost"][p] - v["elost"][p] for p in range(n)]
    th = {r["t"]: r for r in ts}
    at = {r["t"]: r for r in rs}
    gap = []
    for r in rs:
        e = th.get(r["t"])
        if e is None:
            break
        gap.append((r["t"], r["hpAfter"] - e["hpAfter"]))
    v["gap"] = gap
    # The turn the final deficit opens: the first turn of the last unbroken stretch with our HP below theirs.
    t_open = None
    for t, g in reversed(gap):
        if g >= 0:
            break
        t_open = t
    v["tOpen"] = t_open
    # The same for a lead (won games).
    t_lead = None
    for t, g in reversed(gap):
        if g <= 0:
            break
        t_lead = t
    v["tLead"] = t_lead
    v["rs"], v["ts"], v["at"], v["th"] = rs, ts, at, th
    return v


def fit_rating(games, scale):
    r = 20.0
    for _ in range(200):
        p = [1 / (1 + math.exp(-(r - v["rating"]) / scale)) for v in games]
        grad = sum((1 if v["won"] else 0) - q for v, q in zip(games, p)) / scale
        curv = sum(q * (1 - q) for q in p) / scale ** 2
        r += grad / curv
    p = [1 / (1 + math.exp(-(r - v["rating"]) / scale)) for v in games]
    return r, sum(q * (1 - q) for q in p)


def load(name):
    cache = os.path.join(HERE, "cache-%s.pkl" % name)
    if os.path.exists(cache):
        with open(cache, "rb") as f:
            return pickle.load(f)
    m = meta(name)
    g = {}
    for r in read(os.path.join(PROBE[name], "turns.csv")):
        if r["gid"] in m:
            g.setdefault((r["gid"], r["us"]), []).append(r)
    games = []
    for gid, info in m.items():
        rs = sorted(g[(gid, 1)], key=lambda r: r["t"])
        ts = sorted(g[(gid, 0)], key=lambda r: r["t"])
        assert rs and ts, (name, gid)
        games.append(build_game(rs, ts, info))
    waves, events = {}, {}
    for w in read(os.path.join(PROBE[name], "waves.csv")):
        if w["gid"] in m:
            waves.setdefault(w["gid"], []).append(w)
    for e in read(os.path.join(PROBE[name], "events.csv")):
        if e["gid"] in m:
            events.setdefault(e["gid"], []).append(e)
    for v in games:
        v["waves"] = waves.get(v["gid"], [])
        v["events"] = events.get(v["gid"], [])
    with open(cache, "wb") as f:
        pickle.dump(games, f, protocol=pickle.HIGHEST_PROTOCOL)
    return games
