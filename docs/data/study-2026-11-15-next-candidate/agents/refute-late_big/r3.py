"""Skeptic late_big: expected flips of TRAIN_WAIT in both directions on v17's and v16's races.
For each race: recorded orders a, rule orders b. Orders in both keep their recorded damage; removed orders lose their recorded
damage (waves.csv 'damage'); new orders draw a damage from a pool by batch count and turn window. A lost race flips when the
new margin is < 0 (or 0 with us on seat 0); a won race flips when it turns > 0 against us (or 0 with us on seat 1).
Pools for a new single:
  des-all   designer's: recorded singles of races (one-barracks states), turn window
  des-lost  designer's: recorded singles of lost races
  own-cls   singles of races of the same outcome class as the game (lost for lost, won for won)
  half-dbl  recorded doubles of two-barracks races of the same outcome class, each HP kept with probability 1/2 (4 of the 8 knights)
  dbl-cls   recorded doubles of the same class in full (upper bound: a single cannot beat the double of the same game state)
New doubles draw from recorded doubles of races of the same class.
"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1 import load, replay, mean, se, LAST

GG = {v: load(v) for v in ("v17", "v16")}


def cls(m):
    if m["dead"]: return "death"
    if m["kill"]: return "kill"
    if m["race"]: return "won" if m["won"] else "lost"
    return "other"


W = []
for ver, G in GG.items():
    for gid, g in G.items():
        c = cls(g["m"])
        for w in g["wv"]:
            if w["us"] == 1 and w["type"] == "K":
                W.append((w["t"], w["barracks"], w["damage"], c))


_WC = {}


def window(pool, t):
    key = (id(pool), t)
    if key not in _WC:
        _WC[key] = _window(pool, t)
    return _WC[key]


def _window(pool, t):
    if t > LAST:
        near = [d for tt, d in pool if tt > LAST]
        return near if len(near) >= 5 else [0]
    for half in (12, 20, 35, 60):
        near = [d for tt, d in pool if t - half <= tt <= min(LAST, t + half)]
        if len(near) >= 12:
            return near
    return [d for tt, d in pool]


POOLS = {}
for c in ("lost", "won", "race"):
    ok = (lambda x: x in ("lost", "won")) if c == "race" else (lambda x, c=c: x == c)
    POOLS[("s", c)] = [(t, d) for t, k, d, cc in W if k == 1 and ok(cc)]
    POOLS[("d", c)] = [(t, d) for t, k, d, cc in W if k >= 2 and ok(cc)]


def draw_single(rnd, model, c, t):
    if model == "des-all":
        return rnd.choice(window(POOLS[("s", "race")], t))
    if model == "des-lost":
        return rnd.choice(window(POOLS[("s", "lost")], t))
    if model == "own-cls":
        return rnd.choice(window(POOLS[("s", c)], t))
    d = rnd.choice(window(POOLS[("d", c)], t))
    if model == "dbl-cls":
        return d
    return sum(1 for _ in range(d) if rnd.random() < 0.5)


def cases(ver, N):
    out = []
    for gid, g in GG[ver].items():
        c = cls(g["m"])
        if c not in ("lost", "won"):
            continue
        a, _ = replay(g, None); b, _ = replay(g, N)
        sa, sb = set(a), set(b)
        rem = [(t, k) for t, k in a if (t, k) not in sb]
        new = [(t, k) for t, k in b if (t, k) not in sa]
        if not rem and not new:
            continue
        dmg = {}
        for w in g["wv"]:
            if w["us"] == 1 and w["type"] == "K":
                dmg[w["t"]] = w["damage"]
        removed = sum(dmg.get(t, 0) for t, k in rem)
        # cap: the knights' damage to her from the first removed order on
        if rem:
            t0 = min(t for t, k in rem)
            removed = min(removed, sum(r["kd"] for r in g["op"] if r["t"] >= t0))
        m = g["m"]
        margin = m["hpEnd"] - m["oppHpEnd"]  # ours minus hers
        out.append(dict(c=c, margin=margin, seat=m["seat"], removed=removed, new=new, nrem=len(rem)))
    return out


def flips(cs, model, rnd, reps):
    lw = wl = 0.0
    for _ in range(reps):
        for x in cs:
            add = 0
            for t, k in x["new"]:
                add += draw_single(rnd, model, x["c"], t) if k == 1 else rnd.choice(window(POOLS[("d", x["c"])], t))
            m2 = x["margin"] - x["removed"] + add  # her HP falls by add, rises by removed
            # margin is ours minus hers: her HP lower by 'add' => margin + add; removed damage => margin - removed
            won2 = m2 > 0 or (m2 == 0 and x["seat"] == 0)
            if x["c"] == "lost" and won2: lw += 1
            if x["c"] == "won" and not won2: wl += 1
    return lw / reps, wl / reps


if __name__ == "__main__":
    for ver in ("v17", "v16"):
        for N in (999, 27):
            cs = cases(ver, N)
            nl = sum(1 for x in cs if x["c"] == "lost"); nw = len(cs) - nl
            remw = [x for x in cs if x["c"] == "won" and x["removed"] > 0]
            print("===== %s N=%d: races whose order list changes: lost %d, won %d; won races losing recorded damage: %d (damage removed %.1f in all; of them with removed >= margin: %d)" % (
                ver, N, nl, nw, len(remw), sum(x["removed"] for x in remw), sum(1 for x in remw if x["removed"] >= x["margin"])))
            for model in ("des-all", "des-lost", "own-cls", "half-dbl", "dbl-cls"):
                rnd = random.Random(11)
                lw, wl = flips(cs, model, rnd, 600)
                # bootstrap over cases
                vals = []
                rb = random.Random(5)
                for _ in range(400):
                    bs = [cs[rb.randrange(len(cs))] for _ in cs]
                    a, b = flips(bs, model, rb, 1)
                    vals.append(a - b)
                vals.sort()
                print("   %-8s lost->won %.2f, won->lost %.2f, net %+.2f (95 %% of one realisation %d..%d)" % (model, lw, wl, lw - wl, vals[10], vals[389]))
