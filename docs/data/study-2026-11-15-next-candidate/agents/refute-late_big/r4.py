"""Skeptic late_big: (1) margin density on both sides of zero (is v17's count of close lost races a draw of luck);
(2) flips of a pure addition = sum over races gaining an in-time single of E[D] x density; (3) the kill-shot class;
(4) the same replay on the local probe games (mirror v17 vs v16, v17 vs rival1): what the panel could see."""
import sys, os, csv, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r1
from r1 import load, replay, mean, se, LAST

GG = {v: load(v) for v in ("v17", "v16")}


def cls(m):
    if m["dead"]: return "death"
    if m["kill"]: return "kill"
    if m["race"]: return "won" if m["won"] else "lost"
    return "other"


print("== 1. race margins (ours minus hers) near zero")
for ver, G in GG.items():
    mg = [g["m"]["hpEnd"] - g["m"]["oppHpEnd"] for g in G.values() if g["m"]["race"]]
    print(" %s races %d: lost by 1-3 %d, won by 1-3 %d, ties %d; lost by 1-5 %d, won by 1-5 %d; lost by 6-10 %d, won by 6-10 %d" % (
        ver, len(mg), sum(1 for x in mg if -3 <= x <= -1), sum(1 for x in mg if 1 <= x <= 3), sum(1 for x in mg if x == 0),
        sum(1 for x in mg if -5 <= x <= -1), sum(1 for x in mg if 1 <= x <= 5), sum(1 for x in mg if -10 <= x <= -6), sum(1 for x in mg if 6 <= x <= 10)))
allm = [g["m"]["hpEnd"] - g["m"]["oppHpEnd"] for G in GG.values() for g in G.values() if g["m"]["race"]]
for w in (3, 5, 8):
    n = sum(1 for x in allm if -w <= x <= w)
    print(" v16+v17: races %d, |margin| <= %d: %d -> density %.4f of the races per HP of margin (SE %.4f)" % (len(allm), w, n, n / len(allm) / (2 * w + 1), math.sqrt(n) / len(allm) / (2 * w + 1)))

print("== 2. pure addition: races gaining an in-time single under the end-only arm x E[damage] x density")
for ver, G in GG.items():
    n_r = sum(1 for g in G.values() if g["m"]["race"])
    gain = 0
    for g in G.values():
        if not g["m"]["race"]: continue
        a, _ = replay(g, None); b, _ = replay(g, 999)
        if sum(x for t, x in b if t <= LAST) > sum(x for t, x in a if t <= LAST): gain += 1
    for w in (5,):
        dens = sum(1 for x in allm if -w <= x <= w) / len(allm) / (2 * w + 1)
        for ed, name in ((0.7, "half a lost-race double"), (1.32, "designer's lost-race singles"), (1.99, "designer's all-race singles"), (1.75, "half an all-race double 190-236")):
            print(" %s: races %d, gaining %d; E[D] %.2f (%s): expected flips %.2f of 270 games = %+.3f rating points at 0.059" % (ver, n_r, gain, ed, name, gain * ed * dens, gain * ed * dens * 0.059))

print("== 3. the kill-shot class")
for ver, G in GG.items():
    d = [g for g in G.values() if g["m"]["dead"]]
    print(" %s deaths %d: her HP at our death <=10: %d, <=20: %d" % (ver, len(d), sum(1 for g in d if g["m"]["oppHpEnd"] <= 10), sum(1 for g in d if g["m"]["oppHpEnd"] <= 20)))
    # deaths that gain an in-time batch under N=27 and her HP then
    rows = []
    for g in d:
        last = min(LAST, g["m"]["n"] - 8)
        a, _ = replay(g, None); b, _ = replay(g, 27)
        ia = sum(x for t, x in a if t <= last); ib = sum(x for t, x in b if t <= last)
        if ib > ia:
            ex = [t for t, x in b if (t, x) not in set(a) and t <= last]
            rows.append((g["m"]["oppHpEnd"], g["m"]["n"], ex))
    print("   deaths gaining an in-time batch under N=27: %d; (her HP at the end, our death turn, turns of the new orders): %s" % (len(rows), sorted(rows)))

print("== 4. local probe games")
STUDY = r1.STUDY


def load_local(name):
    d = STUDY + "/" + name
    G = {}
    with open(d + "/turns.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            gid = int(r["gid"])
            g = G.setdefault(gid, {"us": [], "op": [], "wv": []})
            row = dict(t=int(r["t"]), hp=int(r["hp"]), hpAfter=int(r["hpAfter"]), gold=int(r["gold"]), income=int(r["income"]), B=int(r["B"]), kd=int(r["kd"]))
            (g["us"] if r["us"] == "1" else g["op"]).append(row)
    with open(d + "/waves.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            G[int(r["gid"])]["wv"].append(dict(us=int(r["us"]), t=int(r["t"]), type=r["type"], barracks=int(r["barracks"]), dist=int(r["dist"]), damage=int(r["damage"])))
    meta = {}
    with open(d + "/games.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            meta[int(r["gid"])] = r
    for gid, g in G.items():
        g["us"].sort(key=lambda r: r["t"]); g["op"].sort(key=lambda r: r["t"])
        mm = meta[gid]
        m = dict(seat=int(mm["seat"]), won=mm["won"] == "1", draw=mm["draw"] == "1", n=len(g["us"]))
        m["dead"] = g["us"][-1]["hpAfter"] <= 0; m["kill"] = g["op"][-1]["hpAfter"] <= 0
        m["race"] = (not m["dead"]) and (not m["kill"]) and m["n"] == 250
        m["hpEnd"] = g["us"][-1]["hpAfter"]; m["oppHpEnd"] = g["op"][-1]["hpAfter"]
        g["m"] = m
    return G


for name in ("local-v17-vs-v16", "local-v17-vs-rival1", "local-v17-vs-field"):
    G = load_local(name)
    races = [g for g in G.values() if g["m"]["race"]]
    same = sum(1 for g in G.values() if sorted(replay(g, None)[0]) == sorted((w["t"], w["barracks"]) for w in g["wv"] if w["us"] == 1 and w["type"] == "K"))
    mg = [g["m"]["hpEnd"] - g["m"]["oppHpEnd"] for g in races]
    gain_l = gain_all = 0
    need_hist = []
    for g in races:
        a, _ = replay(g, None); b, _ = replay(g, 999)
        if sum(x for t, x in b if t <= LAST) > sum(x for t, x in a if t <= LAST):
            gain_all += 1
            mgn = g["m"]["hpEnd"] - g["m"]["oppHpEnd"]
            if mgn < 0 or (mgn == 0 and not g["m"]["won"]):
                gain_l += 1
                need_hist.append(-mgn + (0 if g["m"]["seat"] == 0 else 1))
    late = [w["damage"] for g in races for w in g["wv"] if w["us"] == 1 and w["type"] == "K" and 190 <= w["t"] <= LAST]
    late1 = [w["damage"] for g in races for w in g["wv"] if w["us"] == 1 and w["type"] == "K" and 190 <= w["t"] <= LAST and w["barracks"] == 1]
    late2 = [w["damage"] for g in races for w in g["wv"] if w["us"] == 1 and w["type"] == "K" and 190 <= w["t"] <= LAST and w["barracks"] >= 2]
    # flips with the local doubles halved (binomial) as the single's damage
    rnd = random.Random(3)
    fl = 0.0
    reps = 400
    for _ in range(reps):
        for nd in need_hist:
            d = rnd.choice(late2) if late2 else 0
            d = sum(1 for _ in range(d) if rnd.random() < 0.5)
            if d >= max(nd, 1): fl += 1
    fl /= reps
    fl_full = sum(mean(1 if d >= max(nd, 1) else 0 for d in late2) for nd in need_hist) if late2 else 0
    print(" %s: games %d (sync replay exact in %d), races %d, lost races %d (lost by <=3: %d, <=5: %d); races gaining an in-time single %d, lost ones %d; our releases 190-236 in races: singles n %d mean %.2f, doubles n %d mean %.2f (zero %.0f %%); expected flips: single = half a local double %.2f, = a full local double %.2f -> S %+.4f .. %+.4f" % (
        name, len(G), same, len(races), sum(1 for x in mg if x < 0), sum(1 for x in mg if -3 <= x < 0), sum(1 for x in mg if -5 <= x < 0), gain_all, gain_l,
        len(late1), mean(late1), len(late2), mean(late2), 100 * mean(d == 0 for d in late2) if late2 else 0, fl, fl_full, fl / len(G), fl_full / len(G)))
