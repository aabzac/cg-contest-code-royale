"""Towers lost to giants: where the queen was in the 5 turns before the tower fell, and whether knights were on her."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean
for v in ("v17", "v16", "local-v17-vs-rival1"):
    G = load(v)
    tot = touch = pump = contact = far = 0
    dist = []
    first = {"touch": 0, "n": 0, "contact": 0, "pump700": 0}
    for g in G.values():
        us = g["us"]
        lost = sorted([e for e in g["ev"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant"], key=lambda e: e["t"])
        for i, e in enumerate(lost):
            w = [r for r in us if e["t"] - 5 <= r["t"] < e["t"]]
            if not w:
                continue
            tot += 1
            t_ = any(r["touch"] == e["site"] for r in w)
            p_ = sum(1 for r in w if r["touch"] == e["site"] and r["cmd"] == "B" and r["site"] == e["site"])
            c_ = sum(1 for r in w if r["k250"] > 0)
            touch += t_
            pump += 1 if p_ >= 2 else 0
            contact += 1 if c_ >= 3 else 0
            dist.append(e["ownQueenDist"])
            if i == 0:
                first["n"] += 1
                first["touch"] += t_
                first["contact"] += 1 if c_ >= 3 else 0
                first["pump700"] += 1 if sum(1 for r in w if r["cmd"] == "B" and r["targetKind"] == "T" and r["touchKind"] == "T" and r["touchHp"] >= 700 and r["site"] == r["touch"] and r["touch"] != e["site"]) >= 3 else 0
    print("%s: towers lost to giants %d; the queen touched the tower in the 5 turns before in %.0f %%, pumped it on 2+ of them in %.0f %%; knights within 250 of her on 3+ of the 5 turns in %.0f %%; her distance to the tower when it fell: mean %.0f, beyond 300 in %.0f %%" % (
        v, tot, 100.0 * touch / tot, 100.0 * pump / tot, 100.0 * contact / tot, mean(dist), 100.0 * mean(1 if d > 300 else 0 for d in dist)))
    print("   the first tower lost to a giant in a game (n %d): she touched it in the 5 turns before in %.0f %%; knights on her in %.0f %%; she pumped another tower at 700+ on 3+ of the 5 turns in %.0f %%" % (
        first["n"], 100.0 * first["touch"] / first["n"], 100.0 * first["contact"] / first["n"], 100.0 * first["pump700"] / first["n"]))
