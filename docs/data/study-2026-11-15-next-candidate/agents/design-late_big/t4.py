"""Designer late_big: expected flips of the extra in-time training that TRAIN_WAIT=27 gives the lost races (v17, v16).
The damage of the extra release is drawn from the recorded single releases of races ordered on turns [T-25, T+8] around its turn T
(v16+v17): (a) lost races only, (b) all races. A flip: damage above the margin, or equal to it when we are player 0 (CG ranks
player 0 first on equal scores)."""
import sys, random
sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/late")
sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/design-late_big")
import load as L
import t1
GG = {v: L.load(v) for v in ("v17", "v16")}
pool_lost, pool_all = [], []
for v, G in GG.items():
    for g in G.values():
        m = g["m"]
        if not m["race"]:
            continue
        for w in g["wv"]:
            if w["us"] == 1 and w["type"] == "K" and w["barracks"] == 1 and w["t"] >= 150:
                pool_all.append((w["t"], w["damage"]))
                if not m["won"]:
                    pool_lost.append((w["t"], w["damage"]))
print("recorded single releases from turn 150 in races: all %d (mean %.2f HP, zero %.0f %%), in lost races %d (mean %.2f, zero %.0f %%)" % (
    len(pool_all), L.mean(d for t, d in pool_all), 100 * L.mean(1 if d == 0 else 0 for t, d in pool_all),
    len(pool_lost), L.mean(d for t, d in pool_lost), 100 * L.mean(1 if d == 0 else 0 for t, d in pool_lost)))
for v, G in GG.items():
    cases = []
    for g in G.values():
        m = g["m"]
        if not (m["race"] and not m["won"]):
            continue
        a, _ = t1.replay(g, 100, "sync", 0)
        b, _ = t1.replay(g, 100, "wait", 27)
        ia = sum(k for t, k in a if t <= t1.LAST)
        ib = sum(k for t, k in b if t <= t1.LAST)
        if ib > ia:
            extra = [t for t, k in b if t <= t1.LAST and (t, k) not in a]
            T = extra[-1] if extra else 220
            cases.append((m["oppHpEnd"] - m["hpEnd"], T, m["seat"]))
    for name, pool in (("lost races' singles", pool_lost), ("all races' singles", pool_all)):
        exp = 0.0
        for margin, T, seat in cases:
            near = [d for t, d in pool if T - 25 <= t <= T + 8]
            if len(near) < 8:
                near = [d for t, d in pool]
            need = margin if seat == 0 else margin + 1
            need = max(need, 1)
            exp += sum(1 for d in near if d >= need) / len(near)
        # bootstrap over the cases and the pool
        rnd = random.Random(7)
        vals = []
        for _ in range(2000):
            tot = 0
            for _c in cases:
                margin, T, seat = cases[rnd.randrange(len(cases))]
                near = [d for t, d in pool if T - 25 <= t <= T + 8]
                if len(near) < 8:
                    near = [d for t, d in pool]
                need = max(margin if seat == 0 else margin + 1, 1)
                if near[rnd.randrange(len(near))] >= need:
                    tot += 1
            vals.append(tot)
        vals.sort()
        print("%s: lost races gaining an in-time training %d; expected flips with %s: %.2f (95 %% %d..%d)" % (v, len(cases), name, exp, vals[50], vals[1949]))
