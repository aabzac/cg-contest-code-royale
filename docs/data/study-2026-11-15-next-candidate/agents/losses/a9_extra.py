"""Supplement: the towers standing at turn 100 and what the queen spent turns 50-99 on; the seat split's test; the below-17 and
17-20 bands pooled with v16; the low-damage races (both queens lose 10 HP or less to knights over the game).
Usage: python -B -I a9_extra.py
"""
import math
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
data = {n: C.load(n) for n in ("v17", "v16")}
P = print
SCALE, RATING = C.scale_and_ratings()


def use(r):
    if r["k250"] > 0:
        return "contact (knight within 250)"
    touching = r["site"] == r["touch"]
    tk = r["targetKind"]
    if r["cmd"] == "M":
        return "hold move (knight within 500)" if r["k500"] > 0 else "walk (waypoint)"
    if r["cmd"] == "W":
        return "wait"
    if touching:
        if tk == "T":
            if r["touchHp"] < 700:
                return "pump a low tower (<700)"
            return "hold pump (>=700, knight within 500)" if r["k500"] > 0 else "idle pump (>=700)"
        if tk == "F":
            return "build " + ("BARRACKS" if r["what"].startswith("BARR") else r["what"])
        if tk == "M":
            return "upgrade a mine"
        return "other"
    if tk == "F":
        return "walk to a " + ("BARRACKS" if r["what"].startswith("BARR") else r["what"]) + " site"
    if tk == "T":
        return "hold walk to a tower (knight within 500)" if r["k500"] > 0 else "walk to a tower"
    if tk == "M":
        return "walk to an own mine"
    return "other"


def fisher_two_sided(a, b, c, d):
    """Two-sided Fisher exact p for the table [[a, b], [c, d]]."""
    from math import comb
    n = a + b + c + d
    r1, c1 = a + b, a + c
    p0 = comb(r1, a) * comb(n - r1, c1 - a) / comb(n, c1)
    p = 0.0
    for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1):
        px = comb(r1, x) * comb(n - r1, c1 - x) / comb(n, c1)
        if px <= p0 + 1e-12:
            p += px
    return p


for n in ("v17", "v16"):
    games = data[n]
    r_fit, info = C.fit_rating(games, SCALE)
    for v in games:
        v["p"] = 1 / (1 + math.exp(-(r_fit - v["rating"]) / SCALE))
    P("=" * 110)
    P("%s: the towers standing at turn 100 (games running then) and turns 50-99" % n)
    alive = [v for v in games if 100 in v["at"]]
    for lab, cond in (("T <= 2", lambda v: v["at"][100]["T"] <= 2), ("T == 3", lambda v: v["at"][100]["T"] == 3), ("T == 4", lambda v: v["at"][100]["T"] == 4),
                      ("T >= 5", lambda v: v["at"][100]["T"] >= 5)):
        gs = [v for v in alive if cond(v)]
        if not gs:
            continue
        uses = Counter()
        for v in gs:
            for t in range(50, 100):
                uses[use(v["at"][t])] += 1
        w, ew = sum(v["won"] for v in gs), sum(v["p"] for v in gs)
        sdv = math.sqrt(sum(v["p"] * (1 - v["p"]) for v in gs))
        built = C.mean([sum(1 for e in v["events"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "TOWER" and e["cause"] == "free" and 50 <= e["t"] < 100) for v in gs])
        lost = C.mean([sum(1 for e in v["events"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and 50 <= e["t"] < 100) for v in gs])
        P("   %-7s n %3d: won %3d expected %5.1f (%+.2f SD), died %2d (%4.1f %%); T at t50 %.2f; towers built 50-99 %.2f, lost %.2f; their income at t100 %.1f, their knight releases 50-99 %.2f; "
          "ours kd 50-99 %.1f; mines at t100 %.2f, income %.2f, barracks %.2f" % (
              lab, len(gs), w, ew, (w - ew) / sdv, sum(v["died"] for v in gs), 100.0 * C.mean([v["died"] for v in gs]), C.mean([v["at"][50]["T"] for v in gs]), built, lost,
              C.mean([v["th"][100]["income"] for v in gs]), C.mean([sum(1 for w_ in v["waves"] if w_["us"] == 0 and w_["type"] == "K" and 50 <= w_["t"] < 100) for v in gs]),
              C.mean([v["okd"][2] for v in gs]), C.mean([v["at"][100]["M"] for v in gs]), C.mean([v["at"][100]["income"] for v in gs]), C.mean([v["at"][100]["B"] for v in gs])))
        tot = sum(uses.values())
        P("           turns 50-99 (of 50): " + ", ".join("%s %.1f" % (k, 50.0 * c / tot) for k, c in uses.most_common(12)))

    P("%s: seat" % n)
    s0 = [v for v in games if v["seat"] == 0]
    s1 = [v for v in games if v["seat"] == 1]
    P("   won: seat 0 %d of %d, seat 1 %d of %d; Fisher two-sided p %.3f | deaths: %d of %d, %d of %d, p %.3f | against 22+: deaths seat 0 %d of %d, seat 1 %d of %d, p %.3f" % (
        sum(v["won"] for v in s0), len(s0), sum(v["won"] for v in s1), len(s1),
        fisher_two_sided(sum(v["won"] for v in s0), len(s0) - sum(v["won"] for v in s0), sum(v["won"] for v in s1), len(s1) - sum(v["won"] for v in s1)),
        sum(v["died"] for v in s0), len(s0), sum(v["died"] for v in s1), len(s1),
        fisher_two_sided(sum(v["died"] for v in s0), len(s0) - sum(v["died"] for v in s0), sum(v["died"] for v in s1), len(s1) - sum(v["died"] for v in s1)),
        sum(v["died"] for v in s0 if v["rating"] >= 22), sum(1 for v in s0 if v["rating"] >= 22), sum(v["died"] for v in s1 if v["rating"] >= 22),
        sum(1 for v in s1 if v["rating"] >= 22),
        fisher_two_sided(sum(v["died"] for v in s0 if v["rating"] >= 22), sum(not v["died"] for v in s0 if v["rating"] >= 22),
                         sum(v["died"] for v in s1 if v["rating"] >= 22), sum(not v["died"] for v in s1 if v["rating"] >= 22))))
    P("   giant games by seat: seat 0 %d (deaths %d), seat 1 %d (deaths %d)" % (
        sum(1 for v in s0 if max(r["eGiants"] for r in v["rs"]) > 0), sum(1 for v in s0 if max(r["eGiants"] for r in v["rs"]) > 0 and v["died"]),
        sum(1 for v in s1 if max(r["eGiants"] for r in v["rs"]) > 0), sum(1 for v in s1 if max(r["eGiants"] for r in v["rs"]) > 0 and v["died"])))

    P("%s: low-damage races (both queens lose <= 10 HP to knights over the game, 250 turns)" % n)
    low = [v for v in games if v["how"] == "race" and sum(v["okd"]) <= 10 and sum(v["ekd"]) <= 10]
    w, ew = sum(v["won"] for v in low), sum(v["p"] for v in low)
    P("   %d games: won %d, expected %.1f; lost %d with margins %s; won margins %s; opponents of the losses: %s" % (
        len(low), w, ew, len(low) - w, sorted(-v["final"] for v in low if not v["won"]), sorted(v["final"] for v in low if v["won"]),
        dict(Counter((v["opp"] or "?") for v in low if not v["won"]).most_common(8))))
    P("   in them: ours kd<50 %.2f (lost %.2f, won %.2f), theirs kd<50 %.2f (lost %.2f, won %.2f); our first contact with T<=1: lost %.0f %%, won %.0f %%" % (
        C.mean([v["okd"][0] + v["okd"][1] for v in low]), C.mean([v["okd"][0] + v["okd"][1] for v in low if not v["won"]]), C.mean([v["okd"][0] + v["okd"][1] for v in low if v["won"]]),
        C.mean([v["ekd"][0] + v["ekd"][1] for v in low]), C.mean([v["ekd"][0] + v["ekd"][1] for v in low if not v["won"]]), C.mean([v["ekd"][0] + v["ekd"][1] for v in low if v["won"]]),
        100 * C.mean([next((r["T"] for r in v["rs"] if r["k250"] > 0), 9) <= 1 for v in low if not v["won"]] or [0]),
        100 * C.mean([next((r["T"] for r in v["rs"] if r["k250"] > 0), 9) <= 1 for v in low if v["won"]] or [0])))

P("=" * 110)
P("Pooled v16 + v17 by band: games, won, expected (each at its own fitted rating)")
for b, _, _ in C.BANDS:
    gs = [v for n in ("v16", "v17") for v in data[n] if C.band(v["rating"]) == b]
    w, ew = sum(v["won"] for v in gs), sum(v["p"] for v in gs)
    sdv = math.sqrt(sum(v["p"] * (1 - v["p"]) for v in gs))
    P("   %-6s n %3d won %3d expected %5.1f (%+.1f, %+.2f SD)" % (b, len(gs), w, ew, w - ew, (w - ew) / sdv))
P("v17 band 17-20: lost races by the towers at our first contact: %s; all 60 games: first contact with T <= 1 in %d, won %d of them (expected %.1f)" % (
    dict(Counter(next((r["T"] for r in v["rs"] if r["k250"] > 0), None) for v in data["v17"] if C.band(v["rating"]) == "17-20" and v["cls"] == "lost race")),
    sum(1 for v in data["v17"] if C.band(v["rating"]) == "17-20" and (next((r["T"] for r in v["rs"] if r["k250"] > 0), 9) <= 1)),
    sum(v["won"] for v in data["v17"] if C.band(v["rating"]) == "17-20" and (next((r["T"] for r in v["rs"] if r["k250"] > 0), 9) <= 1)),
    sum(v["p"] for v in data["v17"] if C.band(v["rating"]) == "17-20" and (next((r["T"] for r in v["rs"] if r["k250"] > 0), 9) <= 1))))
for b, _, _ in C.BANDS:
    gs = [v for v in data["v17"] if C.band(v["rating"]) == b]
    t1 = [v for v in gs if next((r["T"] for r in v["rs"] if r["k250"] > 0), 9) <= 1]
    t2 = [v for v in gs if next((r["T"] for r in v["rs"] if r["k250"] > 0), 9) >= 2]
    P("   v17 %-6s first contact with T<=1: n %2d, won %2d (expected %4.1f), lost races %2d, deaths %2d | T>=2 or none: n %2d, won %2d (expected %4.1f), lost races %2d, deaths %2d" % (
        b, len(t1), sum(v["won"] for v in t1), sum(v["p"] for v in t1), sum(v["cls"] == "lost race" for v in t1), sum(v["cls"] == "lost death" for v in t1),
        len(t2), sum(v["won"] for v in t2), sum(v["p"] for v in t2), sum(v["cls"] == "lost race" for v in t2), sum(v["cls"] == "lost death" for v in t2)))
