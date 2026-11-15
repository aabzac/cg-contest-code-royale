"""Skeptic late_big: independent replay of the TRAIN_WAIT rule on the recorded gold of v17's / v16's Gold games.
Reads the ArenaProbe csv directly (no shared loader). Rule exactly as proposed:
  all own barracks idle, B >= 2, 80 <= gold < 80*B: need = 80*B - gold, inc = recorded 'income' column (sum of mine rates);
  single when inc*N < need  OR  t + ceil(need / max(inc,1)) > 236.
"""
import csv, json, math, random, sys, pickle, os

MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
WT = MAIN + "/.claude/worktrees/next-bot-strategy-candidate-f6620f"
STUDY = MAIN + "/replays/study/gold-v17-2026-11-14"
AGENTS = {"v16": (6881398, 6881967, 6882053), "v17": (6882833, 6882862, 6882887)}
HERE = os.path.dirname(os.path.abspath(__file__))
LAST = 236


def load(ver):
    cache = os.path.join(HERE, ver + ".pkl")
    if os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    meta = {}
    for up, a in enumerate(AGENTS[ver], 1):
        m = json.load(open("%s/docs/data/arena-%d-games-2026-11-14.json" % (WT, a), encoding="utf-8"))
        for g in m["games"]:
            s = g["seat"]
            meta[g["gameId"]] = dict(seat=s, won=g["ranks"][s] == 0, rank=g["ranks"], scores=g["scores"], rating=g["opponent"]["ratingAtFetch"], up=up)
    G = {}
    with open(STUDY + "/probe-" + ver + "/turns.csv", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        for r in rd:
            gid = int(r["gid"])
            g = G.setdefault(gid, {"us": [], "op": [], "wv": []})
            row = dict(t=int(r["t"]), hp=int(r["hp"]), hpAfter=int(r["hpAfter"]), gold=int(r["gold"]), income=int(r["income"]), B=int(r["B"]), T=int(r["T"]), M=int(r["M"]), kd=int(r["kd"]), eTow=int(r["eTow"]), eGiants=int(r["eGiants"]))
            (g["us"] if r["us"] == "1" else g["op"]).append(row)
    with open(STUDY + "/probe-" + ver + "/waves.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            G[int(r["gid"])]["wv"].append(dict(us=int(r["us"]), t=int(r["t"]), type=r["type"], barracks=int(r["barracks"]), dist=int(r["dist"]), eT=int(r["enemyTowers"]), damage=int(r["damage"]), goldLeft=int(r["goldLeft"])))
    for gid, g in G.items():
        g["us"].sort(key=lambda r: r["t"]); g["op"].sort(key=lambda r: r["t"])
        m = dict(meta.get(gid, {}))
        m["n"] = len(g["us"])
        m["dead"] = g["us"][-1]["hpAfter"] <= 0
        m["kill"] = g["op"][-1]["hpAfter"] <= 0
        m["race"] = (not m["dead"]) and (not m["kill"]) and m["n"] == 250
        m["hpEnd"] = g["us"][-1]["hpAfter"]; m["oppHpEnd"] = g["op"][-1]["hpAfter"]
        g["m"] = m
    pickle.dump(G, open(cache, "wb"), protocol=4)
    return G


def replay(g, N):
    """N None: v17's sync rule. Returns list of (turn, batches), gold at the end."""
    us = g["us"]; n = len(us)
    spent = {}
    for w in g["wv"]:
        if w["us"] == 1 and w["type"] == "K":
            spent[w["t"]] = spent.get(w["t"], 0) + 80 * w["barracks"]
    inc = [us[t + 1]["gold"] - us[t]["gold"] + spent.get(t, 0) for t in range(n - 1)] + [0]
    gold = us[0]["gold"]
    busy = []
    orders = []
    for t in range(n):
        B = us[t]["B"]
        busy = [b for b in busy if b > t]
        k = 0
        if B >= 1 and not busy:
            if gold >= 80 * B:
                k = B
            elif N is not None and B >= 2 and gold >= 80:
                need = 80 * B - gold
                i = us[t]["income"]
                if i * N < need or t + math.ceil(need / max(i, 1)) > LAST:
                    k = 1
        if k:
            gold -= 80 * k
            busy += [t + 5] * k
            orders.append((t, k))
        gold += inc[t]
    return orders, gold


def mean(x):
    x = list(x); return sum(x) / len(x) if x else float("nan")


def se(x):
    x = list(x); n = len(x)
    if n < 2: return float("nan")
    m = sum(x) / n
    return math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1) / n)


if __name__ == "__main__":
    for ver in ("v17", "v16"):
        G = load(ver)
        print("=====", ver, "games", len(G))
        cls = {"lost race": lambda m: m["race"] and not m["won"], "won race": lambda m: m["race"] and m["won"], "death": lambda m: m["dead"], "kill": lambda m: m["kill"] and not m["dead"]}
        for k, f in cls.items():
            print("  %-10s %d" % (k, sum(1 for g in G.values() if f(g["m"]))))
        # result against the manifest for races: do ranks agree with HP?
        bad = 0
        for g in G.values():
            m = g["m"]
            if m["race"]:
                if (m["hpEnd"] > m["oppHpEnd"]) != m["won"] and m["hpEnd"] != m["oppHpEnd"]:
                    bad += 1
        print("  races where HP order disagrees with the manifest result:", bad)
        ties = [(g["m"]["seat"], g["m"]["won"]) for g in G.values() if g["m"]["race"] and g["m"]["hpEnd"] == g["m"]["oppHpEnd"]]
        print("  tied races (seat, won):", ties)
        # sanity of sync
        same = tot = 0
        for g in G.values():
            rec = sorted((w["t"], w["barracks"]) for w in g["wv"] if w["us"] == 1 and w["type"] == "K")
            o, _ = replay(g, None)
            tot += 1
            same += (sorted(o) == rec)
        print("  sync replay reproduces the recorded order list (turn, batches) exactly in %d of %d games" % (same, tot))
        twoB = sum(1 for g in G.values() if max(r["B"] for r in g["us"]) >= 2)
        print("  games with 2+ barracks at some turn:", twoB)
        lost = [g for g in G.values() if cls["lost race"](g["m"])]
        mar = sorted(g["m"]["oppHpEnd"] - g["m"]["hpEnd"] for g in lost)
        print("  lost-race margins:", mar)
        print("  lost by <=3: %d, <=5: %d, <=10: %d" % (sum(1 for x in mar if x <= 3), sum(1 for x in mar if x <= 5), sum(1 for x in mar if x <= 10)))
        e80 = sum(1 for g in lost if g["us"][-1]["gold"] >= 80 and g["us"][-1]["B"] >= 1)
        print("  lost races ending with 80+ gold and a barracks: %d of %d; won races: %d of %d" % (e80, len(lost), sum(1 for g in G.values() if cls["won race"](g["m"]) and g["us"][-1]["gold"] >= 80 and g["us"][-1]["B"] >= 1), sum(1 for g in G.values() if cls["won race"](g["m"]))))
        for N in (999, 40, 27, 15, 0):
            line = "  N=%-3d" % N
            for k, f in cls.items():
                sel = [g for g in G.values() if f(g["m"])]
                d_in, more, sing, dbl, dbl0 = [], 0, [], [], []
                for g in sel:
                    last = min(LAST, g["m"]["n"] - 8) if g["m"]["dead"] else LAST
                    a, _ = replay(g, None); b, _ = replay(g, N)
                    ia = sum(x for t, x in a if t <= last); ib = sum(x for t, x in b if t <= last)
                    d_in.append(ib - ia); more += ib > ia
                    sing.append(sum(1 for t, x in b if x == 1 and g["us"][t]["B"] >= 2 and t <= last))
                    dbl.append(sum(1 for t, x in b if x >= 2 and t <= last)); dbl0.append(sum(1 for t, x in a if x >= 2 and t <= last))
                line += " | %s: +%.2f in-time batches (SE %.2f; %d of %d games), singles %.2f, doubles %.2f -> %.2f" % (k, mean(d_in), se(d_in), more, len(sel), mean(sing), mean(dbl0), mean(dbl))
            print(line)
