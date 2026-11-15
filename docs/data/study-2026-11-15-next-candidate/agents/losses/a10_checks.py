"""Checks behind the headline numbers: giants x economy gap at turn 100; the deaths with and without giants, v16 -> v17, with
Fisher p; the HP to knights with T <= 2 and T >= 3 on the contact turn, v17 less v16 with a bootstrap interval; the losses
partitioned into exclusive buckets.
Usage: python -B -I a10_checks.py
"""
import math
import os
import sys
from collections import Counter
from math import comb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
data = {n: C.load(n) for n in ("v17", "v16")}
P = print
SCALE, RATING = C.scale_and_ratings()


def fisher(a, b, c, d):
    n = a + b + c + d
    r1, c1 = a + b, a + c
    p0 = comb(r1, a) * comb(n - r1, c1 - a) / comb(n, c1)
    return sum(px for px in (comb(r1, x) * comb(n - r1, c1 - x) / comb(n, c1) for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1)) if px <= p0 + 1e-12)


for n in ("v17", "v16"):
    games = data[n]
    r_fit, info = C.fit_rating(games, SCALE)
    for v in games:
        v["p"] = 1 / (1 + math.exp(-(r_fit - v["rating"]) / SCALE))
        v["giant"] = max(r["eGiants"] for r in v["rs"]) > 0
        v["T1"] = next((r["T"] for r in v["rs"] if r["k250"] > 0), 9) <= 1
        v["gap100"] = (v["th"][100]["income"] - v["at"][100]["income"]) if 100 in v["at"] and 100 in v["th"] else None
    P("=" * 100)
    P("%s: giants x their income lead at turn 100 (games running at turn 100)" % n)
    for g in (True, False):
        for lab, c in ((">= 4", lambda x: x >= 4), ("< 4", lambda x: x < 4)):
            gs = [v for v in games if v["gap100"] is not None and v["giant"] == g and c(v["gap100"])]
            if not gs:
                continue
            w, ew = sum(v["won"] for v in gs), sum(v["p"] for v in gs)
            sdv = math.sqrt(sum(v["p"] * (1 - v["p"]) for v in gs))
            P("   giants %-5s income lead %-4s n %3d: died %2d (%4.1f %%), lost races %2d, won %3d expected %5.1f (%+.2f SD)" % (
                g, lab, len(gs), sum(v["died"] for v in gs), 100.0 * C.mean([v["died"] for v in gs]), sum(v["cls"] == "lost race" for v in gs), w, ew, (w - ew) / sdv))

P("=" * 100)
a, b = data["v16"], data["v17"]
for lab, cond in (("games with enemy giants", lambda v: v["giant"]), ("games without", lambda v: not v["giant"])):
    xa, xb = [v for v in a if cond(v)], [v for v in b if cond(v)]
    da, db = sum(v["died"] for v in xa), sum(v["died"] for v in xb)
    P("%s: deaths v16 %d of %d (%.1f %%) -> v17 %d of %d (%.1f %%); Fisher two-sided p %.3f; won %.1f %% -> %.1f %%" % (
        lab, da, len(xa), 100.0 * da / len(xa), db, len(xb), 100.0 * db / len(xb), fisher(da, len(xa) - da, db, len(xb) - db),
        100 * C.mean([v["won"] for v in xa]), 100 * C.mean([v["won"] for v in xb])))
for lab, cond in (("T <= 2 on the contact turn", lambda r: r["T"] <= 2), ("T >= 3", lambda r: r["T"] >= 3),
                  ("cover <= 1", lambda r: r["towersCov"] <= 1), ("cover >= 2", lambda r: r["towersCov"] >= 2)):
    xa = [sum(r["kd"] for r in v["rs"] if r["k250"] > 0 and cond(r)) for v in a]
    xb = [sum(r["kd"] for r in v["rs"] if r["k250"] > 0 and cond(r)) for v in b]
    lo, hi = C.boot_diff(xa, xb)
    P("HP to knights a game, %s: v16 %.2f -> v17 %.2f, %+.2f (%+.2f..%+.2f)" % (lab, C.mean(xa), C.mean(xb), C.mean(xb) - C.mean(xa), lo, hi))

P("=" * 100)
P("v17's 92 losses in exclusive buckets (first match wins), v16's 109 beside:")
ORDER = (
    ("death, enemy giants in the game", lambda v: v["cls"] == "lost death" and v["giant"]),
    ("death, no giants", lambda v: v["cls"] == "lost death"),
    ("lost race, gap opens before turn 50, first contact with T <= 1", lambda v: v["cls"] == "lost race" and v["tOpen"] is not None and v["tOpen"] < 50 and v["T1"]),
    ("lost race, gap opens before turn 50, first contact with T >= 2", lambda v: v["cls"] == "lost race" and v["tOpen"] is not None and v["tOpen"] < 50),
    ("lost race, gap opens on turns 50-249, enemy giants in the game", lambda v: v["cls"] == "lost race" and v["giant"]),
    ("lost race, gap opens on turns 50-249 (or equal score), no giants", lambda v: v["cls"] == "lost race"),
)
for n in ("v17", "v16"):
    games = data[n]
    r_fit, info = C.fit_rating(games, SCALE)
    pt = SCALE / info
    left = [v for v in games if not v["won"]]
    P("  %s (%d losses; one flip %.4f points):" % (n, len(left), pt))
    for lab, cond in ORDER:
        gs = [v for v in left if cond(v)]
        left = [v for v in left if not cond(v)]
        lo, hi = C.boot_mean([1.0 if (not v["won"] and cond(v) and all(not c2(v) for l2, c2 in ORDER[:[x[0] for x in ORDER].index(lab)])) else 0.0 for v in games], n=2000)
        margins = sorted(-v["final"] for v in gs if v["cls"] == "lost race")
        P("     %-66s %2d (%.1f %% of games, 95 %% %.1f..%.1f) = %.2f points if all flipped (%.2f at 0.05)%s; bands %s" % (
            lab, len(gs), 100.0 * len(gs) / len(games), 100 * lo, 100 * hi, len(gs) * pt, len(gs) * 0.05,
            ("; margins <=3: %d, <=5: %d, <=10: %d" % (sum(m <= 3 for m in margins), sum(m <= 5 for m in margins), sum(m <= 10 for m in margins))) if margins else "",
            dict(sorted(Counter(C.band(v["rating"]) for v in gs).items()))))
    P("     left over: %d" % len(left))
