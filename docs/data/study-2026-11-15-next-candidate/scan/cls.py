"""The first-contact class in v17's (and v16's) Gold games, from the probe and the manifests (own check)."""
import math
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base

for ver in ("v17", "v16"):
    man = base.manifests(ver)
    turns = base.load(ver)
    cls = {1: [], 2: []}
    lead = {}
    for gid, m in man.items():
        us = turns[gid]["us"]
        fc = next((r for r in us if base.fi(r, "k250") > 0), None)
        if fc is None:
            continue
        t = 1 if base.fi(fc, "T") <= 1 else 2
        kd = sum(base.fi(r, "kd") for r in us if int(r["t"]) < 50)
        won = m["ranks"][m["seat"]] == 0
        cls[t].append((kd, won, int(fc["t"])))
    for t in (1, 2):
        x = [k for k, w, c in cls[t]]
        n = len(x)
        mu = sum(x) / n
        se = math.sqrt(sum((v - mu) ** 2 for v in x) / (n - 1) / n)
        print("%s first contact with %s own tower(s): %d games, HP to knights on turns 0-49 %.2f +- %.2f (SE), won %.1f %%, contact turn %.1f" % (
            ver, "<=1" if t == 1 else ">=2", n, mu, se, 100.0 * sum(w for k, w, c in cls[t]) / n, sum(c for k, w, c in cls[t]) / n))
