"""Designer late_big: replay of our gold under TRAIN rules on v17's (v16's) Gold games.
From turn T0 the recorded gold income of each turn is kept (gold[t+1] - gold[t] + what was spent), the barracks count is the
recorded one, a barracks is busy for 5 turns after an order. Rules: SYNC (v17: all idle and gold covers all), WAIT=N (two idle
barracks and 80 <= gold < 160: one barracks trains alone when the 160 is more than N turns away at the income of the last 10
turns, or cannot be ordered by turn LAST), N=0: never wait. Counts orders by turn LAST (orders that can still arrive)."""
import sys
import math
import random

sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/late")
import load as L  # noqa: E402

LAST = 236  # an order at 236 spawns at 241 and has 8 turns to walk about 650 and hit


def replay(g, t0, rule, wait_n):
    us = g["us"]
    n = len(us)
    spent = {}
    for w in g["wv"]:
        if w["us"] == 1 and w["type"] == "K":
            spent[w["t"]] = spent.get(w["t"], 0) + 80 * w["barracks"]
    # recorded income of turn t: gold[t+1] - gold[t] + spent[t]
    inc = [0] * n
    for t in range(n - 1):
        inc[t] = us[t + 1]["gold"] - us[t]["gold"] + spent.get(t, 0)
    gold = us[t0]["gold"]
    busy = []  # turns at which a training barracks becomes idle
    # barracks training at t0 from recorded orders
    for w in g["wv"]:
        if w["us"] == 1 and w["type"] == "K" and t0 - 5 < w["t"] < t0:
            busy += [w["t"] + 5] * w["barracks"]
    orders = []  # (turn, batches)
    for t in range(t0, n):
        B = us[t]["B"]
        busy = [b for b in busy if b > t]
        idle = max(0, B - len(busy))
        k = 0
        if idle > 0:
            if rule == "sync":
                if len(busy) == 0 and gold >= 80 * idle:
                    k = idle
            else:
                k = min(idle, gold // 80)
                if k < idle and len(busy) == 0 and k >= 1 and wait_n > 0:
                    # keep waiting for the double if it comes within wait_n turns and can still be ordered in time
                    rate = sum(inc[max(0, t - 10):t]) / max(1, min(10, t)) if t > 0 else 0
                    need = 80 * idle - gold
                    eta = need / rate if rate > 0 else 1e9
                    if eta <= wait_n and t + eta <= LAST:
                        k = 0
        if k > 0:
            gold -= 80 * k
            busy += [t + 5] * k
            orders.append((t, k))
        gold += inc[t] if t < n - 1 else 0
    return orders, gold


def main(ver):
    G = L.load(ver)
    t0 = 100
    print("=====", ver, "replay from turn", t0)
    classes = {"lost races": lambda m: m["race"] and not m["won"], "won races": lambda m: m["race"] and m["won"], "deaths": lambda m: m["dead"], "kills": lambda m: m["kill"] and not m["dead"]}
    # sanity: the sync rule against the record
    same = tot = 0
    for g in G.values():
        if len(g["us"]) <= t0:
            continue
        rec = sum(w["barracks"] for w in g["wv"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= t0)
        o, _ = replay(g, t0, "sync", 0)
        tot += 1
        if sum(k for _, k in o) == rec:
            same += 1
    print(" the sync rule reproduces the recorded number of trainings from turn %d in %d of %d games" % (t0, same, tot))
    for name, pred in classes.items():
        sel = [g for g in G.values() if pred(g["m"]) and len(g["us"]) > t0]
        if not sel:
            continue
        line = " %-10s n %3d:" % (name, len(sel))
        base_in = None
        for rule, wn in (("sync", 0), ("wait", 15), ("wait", 8), ("wait", 0)):
            in_time, end_gold, more, first_shift = [], [], 0, []
            for g in sel:
                o, gold = replay(g, t0, rule, wn)
                last = min(LAST, len(g["us"]) - 8) if g["m"]["dead"] else LAST
                it = sum(k for t, k in o if t <= last)
                in_time.append(it)
                end_gold.append(gold)
            if rule == "sync":
                base_in = in_time
            else:
                more = sum(1 for a, b in zip(in_time, base_in) if a > b)
            line += "  %s%s: in-time trainings %.2f%s, gold left %.0f" % (rule, "" if rule == "sync" else "=%d" % wn, L.mean(in_time), "" if rule == "sync" else " (+%.2f; games with more %d)" % (L.mean(in_time) - L.mean(base_in), more), L.mean(end_gold))
        print(line)
    # lost races: margin against the games that gain a training under wait=0
    rows = []
    for g in G.values():
        m = g["m"]
        if not (m["race"] and not m["won"]) or len(g["us"]) <= t0:
            continue
        a, _ = replay(g, t0, "sync", 0)
        b, _ = replay(g, t0, "wait", 0)
        ia = sum(k for t, k in a if t <= LAST)
        ib = sum(k for t, k in b if t <= LAST)
        rows.append((m["oppHpEnd"] - m["hpEnd"], ib - ia, m["seat"]))
    for lo, hi in ((0, 1), (2, 3), (4, 5), (6, 10), (11, 99)):
        sel = [r for r in rows if lo <= r[0] <= hi]
        print("  lost by %d-%d HP: %d races, gaining a training under no wait: %d (trainings gained %.2f a race)" % (lo, hi, len(sel), sum(1 for r in sel if r[1] > 0), L.mean(r[1] for r in sel) if sel else 0))
    # doubles and singles from turn 100 with their recorded damage
    d2 = [w for g in G.values() for w in g["wv"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= 100 and w["barracks"] == 2 and w["t"] <= 230]
    d1 = [w for g in G.values() for w in g["wv"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= 100 and w["barracks"] == 1 and w["t"] <= 230]
    print(" releases on turns 100-230: doubles %.2f a game, %.2f HP each (SE %.2f), zero in %.0f %%; singles %.2f a game, %.2f HP each (SE %.2f), zero in %.0f %%, release distance singles %.0f doubles %.0f" % (
        len(d2) / len(G), L.mean(w["damage"] for w in d2), L.se([w["damage"] for w in d2]), 100 * L.mean(1 if w["damage"] == 0 else 0 for w in d2),
        len(d1) / len(G), L.mean(w["damage"] for w in d1), L.se([w["damage"] for w in d1]), 100 * L.mean(1 if w["damage"] == 0 else 0 for w in d1),
        L.mean(w["dist"] for w in d1), L.mean(w["dist"] for w in d2)))


if __name__ == "__main__":
    for v in ("v17", "v16"):
        main(v)
