"""The enemy-giant bucket in v17's 270 Gold games (v16 beside): the games with enemy giants, their results against the rating
model, the towers our side loses to giants and where our queen is and what she does while a giant is out.
Usage: python -B -I a6_giants.py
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


def what_free(r):
    """The queen's command on a turn without a knight within 250."""
    if r["cmd"] == "M":
        return "MOVE (hold spot / waypoint)"
    if r["cmd"] == "W":
        return "WAIT"
    touching = r["site"] == r["touch"]
    tk = r["targetKind"]
    if touching:
        if tk == "T":
            return "pump the touched tower (<700)" if r["touchHp"] < 700 else "pump the touched tower (>=700)"
        if tk == "F":
            return "build %s on the touched free site" % ("BARRACKS" if r["what"].startswith("BARR") else r["what"])
        if tk == "M":
            return "upgrade the touched mine"
        return "build on touched " + tk
    if tk == "F":
        return "walk to a free site: %s" % ("BARRACKS" if r["what"].startswith("BARR") else r["what"])
    if tk == "T":
        return "walk to an own tower"
    if tk == "M":
        return "walk to an own mine"
    return "walk to " + tk


for n in ("v17", "v16"):
    games = data[n]
    r_fit, info = C.fit_rating(games, SCALE)
    pt = SCALE / info
    for v in games:
        v["p"] = 1 / (1 + math.exp(-(r_fit - v["rating"]) / SCALE))
        v["firstGiant"] = next((r["t"] for r in v["rs"] if r["eGiants"] > 0), None)
        v["gWaves"] = [w for w in v["waves"] if w["us"] == 0 and w["type"] == "G"]
        v["lostToGiant"] = [e for e in v["events"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant"]
        v["lostMelt"] = [e for e in v["events"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "melt"]
    gi = [v for v in games if v["firstGiant"] is not None]
    ng = [v for v in games if v["firstGiant"] is None]
    P("=" * 110)
    P("%s: games with an enemy giant on the field %d of %d (%.1f %%); one flip = %.4f points" % (n, len(gi), len(games), 100.0 * len(gi) / len(games), pt))
    for lab, gs in (("with giants", gi), ("without", ng)):
        w, ew = sum(v["won"] for v in gs), sum(v["p"] for v in gs)
        sdv = math.sqrt(sum(v["p"] * (1 - v["p"]) for v in gs))
        P("   %-12s n %3d: won %3d (%.1f %%), expected %.1f (%+.1f, %+.2f SD); classes %s; opponents' rating mean %.2f" % (
            lab, len(gs), w, 100.0 * w / len(gs), ew, w - ew, (w - ew) / sdv, dict(Counter(v["cls"] for v in gs).most_common()), C.mean([v["rating"] for v in gs])))
    # logit effect of giants at equal rating: one-parameter fit of an offset for giant games
    # P(win) = logistic((R - s)/scale + b * giants); R refit jointly by Newton.
    R, b = r_fit, 0.0
    for _ in range(100):
        g0 = g1 = h00 = h01 = h11 = 0.0
        for v in games:
            x = 1.0 if v["firstGiant"] is not None else 0.0
            p = 1 / (1 + math.exp(-((R - v["rating"]) / SCALE + b * x)))
            y = 1.0 if v["won"] else 0.0
            g0 += (y - p) / SCALE
            g1 += (y - p) * x
            w_ = p * (1 - p)
            h00 += w_ / SCALE ** 2
            h01 += w_ * x / SCALE
            h11 += w_ * x * x
        det = h00 * h11 - h01 * h01
        R += (h11 * g0 - h01 * g1) / det
        b += (-h01 * g0 + h00 * g1) / det
    se_b = math.sqrt(h00 / det)
    P("   logit offset of a game with enemy giants at equal opponent rating: %+.2f +- %.2f (SE); rating without giants %.2f" % (b, se_b, R))
    # if giant games were won at the model's rate without the offset:
    exp_no = sum(1 / (1 + math.exp(-((R - v["rating"]) / SCALE))) for v in gi)
    P("   giant games won %d; at the no-giant rating they would expect %.1f wins: %+.1f flips = %+.2f points" % (
        sum(v["won"] for v in gi), exp_no, exp_no - sum(v["won"] for v in gi), (exp_no - sum(v["won"] for v in gi)) * pt))
    P("   first enemy giant on the field: quartiles %s; enemy giant releases a giant game: mean %.2f (median %s); before turn 100: %.0f %% of giant games" % (
        [sorted(v["firstGiant"] for v in gi)[int(q * len(gi))] for q in (0.25, 0.5, 0.75)], C.mean([len(v["gWaves"]) for v in gi]),
        sorted(len(v["gWaves"]) for v in gi)[len(gi) // 2], 100.0 * C.mean([v["firstGiant"] < 100 for v in gi])))
    P("   own towers lost to giants a giant game: %.2f (deaths %.2f, lost races %.2f, wins %.2f); to melt %.2f" % (
        C.mean([len(v["lostToGiant"]) for v in gi]), C.mean([len(v["lostToGiant"]) for v in gi if v["cls"] == "lost death"]),
        C.mean([len(v["lostToGiant"]) for v in gi if v["cls"] == "lost race"] or [0]), C.mean([len(v["lostToGiant"]) for v in gi if v["won"]]),
        C.mean([len(v["lostMelt"]) for v in gi])))
    P("   by towers lost to giants: " + "; ".join("%s: n %d, died %d, won %d" % (lab, len(gs), sum(v["died"] for v in gs), sum(v["won"] for v in gs)) for lab, gs in (
        ("0", [v for v in gi if len(v["lostToGiant"]) == 0]), ("1-2", [v for v in gi if 1 <= len(v["lostToGiant"]) <= 2]),
        ("3+", [v for v in gi if len(v["lostToGiant"]) >= 3]))))
    P("   HP gap at turn 99 in the giant games that end in our death: %s" % sorted(v["at"][99]["hpAfter"] - v["th"][99]["hpAfter"] for v in gi if v["died"] and 99 in v["at"]))
    dg = [v for v in gi if v["died"]]
    ahead = [v for v in dg if v["at"][min(v["len"] - 1, v["firstGiant"])]["hp"] > v["th"][min(v["len"] - 1, v["firstGiant"])]["hp"]]
    P("   giant deaths %d: ahead on HP when the first giant appears %d; HP gap then mean %+.1f; turns from the first giant to the death: quartiles %s; "
      "to the first tower lost to a giant: %s" % (
          len(dg), len(ahead), C.mean([v["at"][v["firstGiant"]]["hp"] - v["th"][v["firstGiant"]]["hp"] for v in dg]),
          [sorted(v["len"] - 1 - v["firstGiant"] for v in dg)[int(q * len(dg))] for q in (0.25, 0.5, 0.75)],
          [sorted(min(e["t"] for e in v["lostToGiant"]) - v["firstGiant"] for v in dg if v["lostToGiant"])[int(q * len([v for v in dg if v["lostToGiant"]]))] for q in (0.25, 0.5, 0.75)]))
    # the towers lost to giants: where was the queen, was she under threat
    ev = [(v, e) for v in gi for e in v["lostToGiant"]]
    if ev:
        P("   %d own towers lost to giants: our queen's distance to the tower when it falls: <=150 (touching): %.0f %%, 150-500: %.0f %%, >500: %.0f %%; a knight within 500 of her then: %.0f %%" % (
            len(ev), 100 * C.mean([e["ownQueenDist"] <= 150 for _, e in ev]), 100 * C.mean([150 < e["ownQueenDist"] <= 500 for _, e in ev]),
            100 * C.mean([e["ownQueenDist"] > 500 for _, e in ev]), 100 * C.mean([e["k500"] > 0 for _, e in ev])))
        # the 10 turns before each such loss: contact turns, what she did on the free turns
        acts = Counter()
        contact = free = 0
        for v, e in ev:
            for t in range(e["t"] - 10, e["t"]):
                r = v["at"].get(t)
                if r is None:
                    continue
                if r["k250"] > 0:
                    contact += 1
                else:
                    free += 1
                    acts[what_free(r)] += 1
        P("   the 10 turns before each such loss: contact turns (knight within 250) %.0f %%; on the free turns she: %s" % (
            100.0 * contact / (contact + free), ", ".join("%s %.0f %%" % (k, 100.0 * c / free) for k, c in acts.most_common(8))))
    # what she does while a giant is out and no knight is within 250
    acts = Counter()
    tot = con = 0
    for v in gi:
        for r in v["rs"]:
            if r["eGiants"] > 0:
                tot += 1
                if r["k250"] > 0:
                    con += 1
                else:
                    acts[what_free(r)] += 1
    free = tot - con
    P("   turns with an enemy giant out: %.1f a giant game, contact turns %.0f %%; on the free turns: %s" % (
        tot / len(gi), 100.0 * con / tot, ", ".join("%s %.0f %%" % (k, 100.0 * c / free) for k, c in acts.most_common(9))))
    # tower HP: our thpSum and T at the first giant and 20 / 40 turns later, giant deaths vs giant survivors
    for lab, gs in (("giant games, we die", [v for v in gi if v["died"]]), ("giant games, we survive", [v for v in gi if not v["died"]])):
        cells = []
        for dt in (0, 20, 40, 60):
            rows = [v["at"][v["firstGiant"] + dt] for v in gs if (v["firstGiant"] + dt) in v["at"]]
            erows = [v["th"][v["firstGiant"] + dt] for v in gs if (v["firstGiant"] + dt) in v["th"]]
            if rows:
                cells.append("+%d (n %d): T %.2f HP %4.0f cover %.2f knights e %.1f o %.1f giants %.2f, their income %.1f ours %.1f" % (
                    dt, len(rows), C.mean([r["T"] for r in rows]), C.mean([r["thpSum"] for r in rows]), C.mean([r["towersCov"] for r in rows]),
                    C.mean([r["eKnights"] for r in rows]), C.mean([r["oKnights"] for r in rows]), C.mean([r["eGiants"] for r in rows]),
                    C.mean([r["income"] for r in erows]), C.mean([r["income"] for r in rows])))
        P("   %-24s n %2d, first giant median t%s: %s" % (lab, len(gs), sorted(v["firstGiant"] for v in gs)[len(gs) // 2] if gs else "-", " | ".join(cells)))
    P("   by opponent (giant games): " + ", ".join("%s %d games/%d deaths/%d wins" % (k, c, sum(1 for v in gi if v["opp"] == k and v["died"]), sum(1 for v in gi if v["opp"] == k and v["won"]))
                                                   for k, c in Counter(v["opp"] for v in gi).most_common(14)))
    P("   by band (giant games): " + ", ".join("%s n %d died %d won %d" % (b, len([v for v in gi if C.band(v["rating"]) == b]), sum(v["died"] for v in gi if C.band(v["rating"]) == b),
                                                                            sum(v["won"] for v in gi if C.band(v["rating"]) == b)) for b, _, _ in C.BANDS))
    P("   the non-giant deaths %d: start HP %s; death turns %s; HP gap at turn 49: %s" % (
        len([v for v in ng if v["died"]]), sorted(v["start"] for v in ng if v["died"]), sorted(v["len"] - 1 for v in ng if v["died"]),
        sorted(v["at"][49]["hpAfter"] - v["th"][49]["hpAfter"] for v in ng if v["died"] and 49 in v["at"])))
