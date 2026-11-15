"""(5) Episode-based buckets of v17's HP lost to knights, the flips of 270 and the rating points at stake if a bucket's HP were
halved; the price of an HP before turn 50 refit on v17's and on v16+v17's games; the first wave met with one tower; the late
defence walk; the seat split.

Estimators:
  E1 (margin flips)  lost races whose margin is covered by half of the bucket's HP in that game (an equal score goes to player 0);
                     deaths are not counted (a death is not flipped by a few HP: a4_races.txt 5a, the conservative column).
  E2 (price)         HP saved a game on turns 0-49 x the logit price of an HP lost to knights before turn 50 at equal opponent
                     rating (refit here) x the Gold scale; correlational.
Usage: python -B -I a8_buckets.py
"""
import math
import os
import random
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
data = {n: C.load(n) for n in ("v17", "v16")}
P = print
SCALE, RATING = C.scale_and_ratings()


def logit_fit(games, cols):
    """P(win) = logistic((R - s)/scale + sum b_k x_k): Newton on (R, b); returns R, b, SEs."""
    k = len(cols) + 1
    beta = [22.0 / SCALE] + [0.0] * len(cols)   # beta0 = R/scale
    for _ in range(60):
        g = [0.0] * k
        H = [[0.0] * k for _ in range(k)]
        for v in games:
            x = [1.0] + [c(v) for c in cols]
            z = sum(b * xi for b, xi in zip(beta, x)) - v["rating"] / SCALE
            p = 1 / (1 + math.exp(-z))
            y = 1.0 if v["won"] else 0.0
            w = p * (1 - p)
            for i in range(k):
                g[i] += (y - p) * x[i]
                for j in range(k):
                    H[i][j] += w * x[i] * x[j]
        # solve H d = g (Gauss)
        A = [row[:] + [gi] for row, gi in zip(H, g)]
        for i in range(k):
            piv = max(range(i, k), key=lambda r: abs(A[r][i]))
            A[i], A[piv] = A[piv], A[i]
            for r in range(k):
                if r != i:
                    f = A[r][i] / A[i][i]
                    for c in range(i, k + 1):
                        A[r][c] -= f * A[i][c]
        d = [A[i][k] / A[i][i] for i in range(k)]
        beta = [b + di for b, di in zip(beta, d)]
    # covariance = H^-1
    inv = []
    for col in range(k):
        A = [row[:] + [1.0 if i == col else 0.0] for i, row in enumerate(H)]
        for i in range(k):
            piv = max(range(i, k), key=lambda r: abs(A[r][i]))
            A[i], A[piv] = A[piv], A[i]
            for r in range(k):
                if r != i:
                    f = A[r][i] / A[i][i]
                    for c in range(i, k + 1):
                        A[r][c] -= f * A[i][c]
        inv.append([A[i][k] / A[i][i] for i in range(k)])
    ses = [math.sqrt(inv[i][i]) for i in range(k)]
    return beta, ses


kd50 = lambda v: v["okd"][0] + v["okd"][1]
ekd50 = lambda v: v["ekd"][0] + v["ekd"][1]
P("## The price of an HP before turn 50 (logit at equal opponent rating; rating points = logit x scale %.3f)" % SCALE)
for lab, gs in (("v17 (270)", data["v17"]), ("v16 (270)", data["v16"]), ("v16+v17 (540)", data["v16"] + data["v17"])):
    b, s = logit_fit(gs, [kd50])
    P("   %-14s ours lost to knights <50: %+.4f +- %.4f logit/HP = %+.3f +- %.3f rating points per HP" % (lab, b[1], s[1], b[1] * SCALE, s[1] * SCALE))
    b, s = logit_fit(gs, [kd50, ekd50])
    P("   %-14s jointly: ours %+.4f +- %.4f (%+.3f points/HP), theirs %+.4f +- %.4f (%+.3f points/HP)" % (lab, b[1], s[1], b[1] * SCALE, b[2], s[2], b[2] * SCALE))
    b, s = logit_fit(gs, [kd50, ekd50, lambda v: sum(v["okd"][2:]), lambda v: sum(v["ekd"][2:])])
    P("   %-14s with the later HP too: ours<50 %+.4f +- %.4f, theirs<50 %+.4f +- %.4f, ours 50+ %+.4f +- %.4f, theirs 50+ %+.4f +- %.4f" % (
        lab, b[1], s[1], b[2], s[2], b[3], s[3], b[4], s[4]))
PRICE = {}
b, s = logit_fit(data["v17"], [kd50])
PRICE["v17"] = (b[1] * SCALE, s[1] * SCALE)
b, s = logit_fit(data["v16"] + data["v17"], [kd50])
PRICE["pooled"] = (b[1] * SCALE, s[1] * SCALE)

for n in ("v17", "v16"):
    games = data[n]
    r_fit, info = C.fit_rating(games, SCALE)
    pt = SCALE / info
    for v in games:
        v["p"] = 1 / (1 + math.exp(-(r_fit - v["rating"]) / SCALE))
        v["firstGiant"] = next((r["t"] for r in v["rs"] if r["eGiants"] > 0), None)
        eps = []
        for e in C.episodes(v["rs"]):
            t0 = e[0]["t"]
            pre = v["at"].get(t0 - 1)
            walking = pre is not None and ((pre["cmd"] == "B" and pre["site"] != pre["touch"] and pre["targetKind"] == "F") or
                                           (pre["cmd"] == "M" and pre["k500"] == 0))
            eps.append({"t0": t0, "T": e[0]["T"], "cov": e[0]["towersCov"], "kd": sum(r["kd"] for r in e), "kd50": sum(r["kd"] for r in e if r["t"] < 50), "len": len(e),
                        "giant": v["firstGiant"] is not None and v["firstGiant"] <= e[-1]["t"], "walking": walking, "rows": e, "k250max": max(r["k250"] for r in e)})
        v["eps"] = eps
    lr = [v for v in games if v["cls"] == "lost race"]
    P("=" * 110)
    P("%s: buckets by the episode's first turn (HP a game | share | episodes a game | HP an episode) and E1 flips if halved (95 %% bootstrap over games) | E2 for the pre-50 buckets" % n)
    BUCKETS = (
        ("first contact before t50 with T <= 1", lambda e: e["t0"] < 50 and e["T"] <= 1),
        ("  ... of them, met on a walk to a free site", lambda e: e["t0"] < 50 and e["T"] <= 1 and e["walking"]),
        ("before t50 with T == 2", lambda e: e["t0"] < 50 and e["T"] == 2),
        ("before t50 with T >= 3", lambda e: e["t0"] < 50 and e["T"] >= 3),
        ("all episodes begun before t50", lambda e: e["t0"] < 50),
        ("turns 50-99", lambda e: 50 <= e["t0"] < 100),
        ("turns 100-249, no enemy giant yet", lambda e: e["t0"] >= 100 and not e["giant"]),
        ("turns 100-249, after an enemy giant came", lambda e: e["t0"] >= 100 and e["giant"]),
        ("turns 50-249 with T <= 2 at the first turn", lambda e: e["t0"] >= 50 and e["T"] <= 2),
        ("turns 50-249 with cover <= 1 at the first turn", lambda e: e["t0"] >= 50 and e["cov"] <= 1),
        ("episodes that cost 10 HP or more", lambda e: e["kd"] >= 10),
        ("episodes with 5+ knights within 250 at some turn", lambda e: e["k250max"] >= 5),
    )
    tot = C.mean([sum(v["okd"]) for v in games])
    for lab, cond in BUCKETS:
        hp = lambda v: sum(e["kd"] for e in v["eps"] if cond(e))
        hp50 = lambda v: sum(e["kd50"] for e in v["eps"] if cond(e))
        from a4_helpers import race_flip  # noqa: E402
        f = sum(1 for v in lr if race_flip(v, hp(v) / 2.0))
        lo, hi = C.boot_stat(games, lambda gs: sum(1 for v in gs if v["cls"] == "lost race" and race_flip(v, hp(v) / 2.0)), n=1000)
        nep = sum(1 for v in games for e in v["eps"] if cond(e))
        m = C.mean([hp(v) for v in games])
        lo_m, hi_m = C.boot_mean([hp(v) for v in games], n=1000)
        saved50 = C.mean([hp50(v) / 2.0 for v in games])
        e2 = ""
        if saved50 > 0.05:
            e2 = " | E2: %.2f HP<50 saved a game -> %+.2f points (v17's price %.3f) / %+.2f (pooled %.3f)" % (
                saved50, -saved50 * PRICE["v17"][0], PRICE["v17"][0], -saved50 * PRICE["pooled"][0], PRICE["pooled"][0])
        P("   %-48s %5.2f HP/game (%.2f..%.2f; %4.1f %%), %5.2f ep/game, %5.2f HP/ep | E1: %2d races flip (%d..%d) = %.2f points (%.2f at 0.05)%s" % (
            lab, m, lo_m, hi_m, 100 * m / tot, nep / len(games), (m * len(games) / nep) if nep else 0, f, lo, hi, f * pt, f * 0.05, e2))
        if lab.startswith("first contact before t50 with T <= 1") or lab.startswith("turns 100-249, after"):
            gsb = [v for v in games if any(cond(e) for e in v["eps"])]
            w, ew = sum(v["won"] for v in gsb), sum(v["p"] for v in gsb)
            sdv = math.sqrt(sum(v["p"] * (1 - v["p"]) for v in gsb))
            P("        games with such an episode %d: won %d (%.1f %%), expected %.1f (%+.1f, %+.2f SD); deaths %d, lost races %d" % (
                len(gsb), w, 100.0 * w / len(gsb), ew, w - ew, (w - ew) / sdv, sum(v["cls"] == "lost death" for v in gsb), sum(v["cls"] == "lost race" for v in gsb)))

    # the first wave met with one tower: what it looks like
    P("%s: the first contact with T <= 1 (the first episode of the game)" % n)
    fe = [(v, v["eps"][0]) for v in games if v["eps"] and v["eps"][0]["T"] <= 1 and v["eps"][0]["t0"] < 50]
    P("   games %d (%.1f %%); first contact turn mean %.1f; episode HP %.2f +- %.2f, turns %.1f; walking to a free site on the turn before: %d" % (
        len(fe), 100.0 * len(fe) / len(games), C.mean([e["t0"] for _, e in fe]), C.mean([e["kd"] for _, e in fe]), 1.96 * C.se([e["kd"] for _, e in fe]),
        C.mean([e["len"] for _, e in fe]), sum(e["walking"] for _, e in fe)))
    # inside the episode: turns until the second tower stands, HP before and after it, tower HP of the first tower at t0, distance to it
    t2, hp_before, hp_after, thp0, dist0, cov0, kmax, walk_turns, built2 = [], [], [], [], [], [], [], [], 0
    for v, e in fe:
        rows = e["rows"]
        k = next((i for i, r in enumerate(rows) if r["T"] >= 2), None)
        if k is not None:
            built2 += 1
            t2.append(k)
            hp_before.append(sum(r["kd"] for r in rows[:k]))
            hp_after.append(sum(r["kd"] for r in rows[k:]))
        else:
            hp_before.append(sum(r["kd"] for r in rows))
            hp_after.append(0)
        thp0.append(rows[0]["nearTHp"])
        dist0.append(rows[0]["nearT"])
        cov0.append(rows[0]["towersCov"])
        kmax.append(e["k250max"])
        # walking turns before t0
        t = e["t0"] - 1
        w = 0
        while t in v["at"] and ((v["at"][t]["cmd"] == "B" and v["at"][t]["site"] != v["at"][t]["touch"]) or v["at"][t]["cmd"] == "M"):
            w += 1
            t -= 1
        walk_turns.append(w)
    P("   at the first contact turn: the own tower's HP %.0f (T = 1 games), her distance to it %.0f, inside its range %.0f %%; knights within 250 at most %.1f; turns already walking %.1f" % (
        C.mean([x for x in thp0 if x >= 0]), C.mean([x for x in dist0 if x >= 0]), 100 * C.mean([c >= 1 for c in cov0]), C.mean(kmax), C.mean(walk_turns)))
    P("   the second tower stands within the episode in %d of %d, after %.1f contact turns; HP lost before it stands %.2f, after %.2f" % (
        built2, len(fe), C.mean(t2), C.mean(hp_before), C.mean(hp_after)))
    cmds = Counter()
    kdc = Counter()
    for v, e in fe:
        for r in e["rows"]:
            key = ("MOVE" if r["cmd"] == "M" else "walk to a free site" if r["site"] != r["touch"] and r["targetKind"] == "F" else
                   "build on the touched free site" if r["targetKind"] == "F" else "pump the touched tower" if r["site"] == r["touch"] and r["targetKind"] == "T" else "walk to an own tower")
            cmds[key] += 1
            kdc[key] += r["kd"]
    P("   commands inside these episodes (turns a game with one / HP a game with one / HP a turn): " + "; ".join(
        "%s %.1f / %.2f / %.2f" % (k, c / len(fe), kdc[k] / len(fe), kdc[k] / c) for k, c in cmds.most_common()))
    # by the opponent's first release timing
    P("   results: won %d of %d (%.0f %%), expected %.1f; lost races %d, deaths %d" % (
        sum(v["won"] for v, _ in fe), len(fe), 100 * C.mean([v["won"] for v, _ in fe]), sum(v["p"] for v, _ in fe),
        sum(v["cls"] == "lost race" for v, _ in fe), sum(v["cls"] == "lost death" for v, _ in fe)))

    # the late defence walk
    P("%s: contact turns from turn 100 on a walk to a free TOWER site (the defence rule's walk)" % n)
    rows = [(v, r) for v in games for r in v["rs"] if r["t"] >= 100 and r["k250"] > 0 and r["cmd"] == "B" and r["site"] != r["touch"] and r["targetKind"] == "F" and r["what"] == "TOWER"]
    gs_with = {v["gid"] for v, _ in rows}
    P("   %d turns in %d games (%.2f a game): %.2f HP a turn, %.2f HP a game over all games; T on those turns %.2f, cover %.2f, k250 %.1f, target distance %.0f; "
      "after an enemy giant came %.0f %%; by class of the game: %s" % (
          len(rows), len(gs_with), len(rows) / len(games), C.mean([r["kd"] for _, r in rows]), sum(r["kd"] for _, r in rows) / len(games), C.mean([r["T"] for _, r in rows]),
          C.mean([r["towersCov"] for _, r in rows]), C.mean([r["k250"] for _, r in rows]), C.mean([r["targetDist"] for _, r in rows]),
          100 * C.mean([v["firstGiant"] is not None and v["firstGiant"] <= r["t"] for v, r in rows]),
          {k: "%d turns, %.1f HP/game of the class" % (sum(1 for v, _ in rows if v["cls"] == k), sum(r["kd"] for v, r in rows if v["cls"] == k) / max(1, sum(1 for v in games if v["cls"] == k)))
           for k in ("lost death", "lost race", "won race", "won kill")}))
    rows2 = [(v, r) for v in games for r in v["rs"] if r["t"] >= 100 and r["k250"] > 0 and r["cmd"] == "M" and r["towersCov"] <= 1]
    P("   for scale, MOVE contact turns from turn 100 with cover <= 1: %d turns, %.2f HP a turn, k250 %.1f" % (len(rows2), C.mean([r["kd"] for _, r in rows2]), C.mean([r["k250"] for _, r in rows2])))
    for lo_k, hi_k in ((1, 2), (3, 4), (5, 99)):
        a = [r["kd"] for _, r in rows if lo_k <= r["k250"] <= hi_k]
        m_ = [r["kd"] for _, r in rows2 if lo_k <= r["k250"] <= hi_k]
        P("      k250 %d-%d: defence walk %.2f HP/turn (n %d); MOVE with cover <= 1 %.2f HP/turn (n %d)" % (lo_k, hi_k, C.mean(a) if a else 0, len(a), C.mean(m_) if m_ else 0, len(m_)))

    # seat
    P("%s: seat" % n)
    for b_, _, _ in C.BANDS + (("all", 0, 0),):
        cells = []
        for s_ in (0, 1):
            gs = [v for v in games if v["seat"] == s_ and (b_ == "all" or C.band(v["rating"]) == b_)]
            w, ew = sum(v["won"] for v in gs), sum(v["p"] for v in gs)
            sdv = math.sqrt(sum(v["p"] * (1 - v["p"]) for v in gs))
            cells.append("seat %d: n %3d won %3d expected %5.1f (%+.2f SD), deaths %2d, lost races %2d" % (
                s_, len(gs), w, ew, (w - ew) / sdv if sdv else 0, sum(v["cls"] == "lost death" for v in gs), sum(v["cls"] == "lost race" for v in gs)))
        P("   %-6s %s" % (b_, " | ".join(cells)))
