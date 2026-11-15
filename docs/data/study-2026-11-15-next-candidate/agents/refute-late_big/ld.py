"""Skeptic late_big: own loader of the ArenaProbe csv (v17, v16 Gold) and manifests. Read-only on the repository."""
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
KEEP = ("t", "hp", "hpAfter", "kd", "td", "gold", "income", "qx", "qy", "T", "M", "B", "k250", "k500", "eKnights", "oKnights", "eGiants", "eTow", "qCov")


def load(ver):
    cache = os.path.join(HERE, "c-" + ver + ".pkl")
    if os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    d = STUDY + "/probe-" + ver
    G = {}
    with open(d + "/turns.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            g = G.setdefault(int(r["gid"]), {"us": [], "op": [], "wv": [], "ev": [], "seat": None})
            row = {k: int(float(r[k])) for k in KEEP}
            if r["us"] == "1":
                g["us"].append(row)
                g["seat"] = int(r["seat"])
            else:
                g["op"].append(row)
    with open(d + "/waves.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            w = {"us": int(r["us"]), "t": int(r["t"]), "type": r["type"], "barracks": int(r["barracks"]), "dist": int(r["dist"]),
                 "eT": int(r["enemyTowers"]), "eTHp": int(r["enemyTowerHp"]), "goldLeft": int(r["goldLeft"]), "damage": int(r["damage"]), "contact": int(r["contactTurns"])}
            G[int(r["gid"])]["wv"].append(w)
    with open(d + "/events.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            G[int(r["gid"])]["ev"].append({"us": int(r["us"]), "t": int(r["t"]), "event": r["event"], "kind": r["kind"], "site": int(r["site"]), "x": int(float(r["x"])), "y": int(float(r["y"]))})
    meta = {}
    for up, a in enumerate(AGENTS[ver], 1):
        m = json.load(open("%s/docs/data/arena-%d-games-2026-11-14.json" % (WT, a), encoding="utf-8"))
        for x in m["games"]:
            s = x["seat"]
            meta[x["gameId"]] = {"upload": up, "seat": s, "won": x["ranks"][s] == 0, "rating": x["opponent"]["ratingAtFetch"], "opp": x["opponent"]["pseudo"], "ranks": x["ranks"], "scores": x["scores"]}
    for gid, g in G.items():
        g["us"].sort(key=lambda r: r["t"])
        g["op"].sort(key=lambda r: r["t"])
        m = dict(meta.get(gid, {}))
        m["n"] = len(g["us"])
        m["dead"] = g["us"][-1]["hpAfter"] <= 0
        m["kill"] = g["op"][-1]["hpAfter"] <= 0
        m["race"] = (not m["dead"]) and (not m["kill"]) and len(g["us"]) == 250
        m["hpEnd"] = g["us"][-1]["hpAfter"]
        m["oppHpEnd"] = g["op"][-1]["hpAfter"]
        g["m"] = m
    pickle.dump(G, open(cache, "wb"), protocol=4)
    return G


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


def boot(xs, stat=mean, n=2000, seed=11):
    xs = list(xs)
    rnd = random.Random(seed)
    v = sorted(stat([xs[rnd.randrange(len(xs))] for _ in xs]) for _ in range(n))
    return v[int(0.025 * n)], v[int(0.975 * n) - 1]


def barracks_at(g, t):
    """Own knight barracks (site -> (x, y)) standing at the start of turn t, from the events."""
    b = {}
    for e in sorted(g["ev"], key=lambda e: e["t"]):
        if e["us"] != 1 or e["t"] >= t:
            continue
        if e["kind"] == "BARRACKS-K":
            if e["event"] == "built":
                b[e["site"]] = (e["x"], e["y"])
            elif e["event"] == "lost":
                b.pop(e["site"], None)
    return b


if __name__ == "__main__":
    for v in ("v17", "v16"):
        G = load(v)
        ms = [g["m"] for g in G.values()]
        print(v, len(G), "meta missing", sum(1 for m in ms if "won" not in m), "won", sum(1 for m in ms if m.get("won")), "dead", sum(m["dead"] for m in ms), "kill", sum(m["kill"] for m in ms),
              "races", sum(m["race"] for m in ms), "lost races", sum(1 for m in ms if m["race"] and not m["won"]), "won races", sum(1 for m in ms if m["race"] and m["won"]))
        odd = [(gid, g["m"]["n"], g["m"]["dead"], g["m"]["kill"], g["m"].get("won")) for gid, g in G.items() if not (g["m"]["dead"] or g["m"]["kill"] or g["m"]["race"])]
        print(" neither dead, kill nor race:", odd[:10])
        bad = [(gid, g["m"]) for gid, g in G.items() if (g["m"]["dead"] and g["m"].get("won")) or (g["m"]["kill"] and not g["m"]["dead"] and not g["m"].get("won"))]
        print(" inconsistent result:", len(bad))
        twob = sum(1 for g in G.values() if max(r["B"] for r in g["us"]) >= 2)
        print(" games with two barracks at some turn:", twob)
