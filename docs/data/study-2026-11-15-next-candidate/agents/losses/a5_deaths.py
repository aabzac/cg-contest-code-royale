"""The 36 deaths of v17 (v16's 52 beside): what stands and what comes at turns 50/100/150 and in the 40 turns before the death,
towers lost and why, enemy giants, the economy; the death hazard by the opponent's state at turn 100 over all games.
Usage: python -B -I a5_deaths.py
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


def st(v, t, who="at"):
    return v[who].get(t)


for n in ("v17", "v16"):
    games = data[n]
    r_fit, info = C.fit_rating(games, SCALE)
    for v in games:
        v["p"] = 1 / (1 + math.exp(-(r_fit - v["rating"]) / SCALE))
        v["eGiantsEver"] = max(r["eGiants"] for r in v["rs"]) > 0
        v["firstGiant"] = next((r["t"] for r in v["rs"] if r["eGiants"] > 0), None)
        v["oGiantWaves"] = sum(1 for w in v["waves"] if w["us"] == 0 and w["type"] == "G")
    ld = [v for v in games if v["cls"] == "lost death"]
    P("=" * 110)
    P("%s: %d deaths" % (n, len(ld)))
    P("A. State at turns 50 / 100 / 150 by class: ours | theirs: towers T, income, mines M, barracks B, knights alive, HP gap")
    for k in ("won race", "won kill", "lost race", "lost death"):
        gs = [v for v in games if v["cls"] == k]
        for t in (50, 100, 150, 200):
            o = [v["at"][t] for v in gs if t in v["at"]]
            e = [v["th"][t] for v in gs if t in v["th"]]
            if not o:
                continue
            P("   %-10s t%3d n %3d: T %.2f|%.2f thpSum %4.0f|%4.0f income %.2f|%.2f M %.2f|%.2f B %.2f|%.2f knights %.2f|%.2f giants(enemy's on field) %.2f|%.2f gold %3.0f|%3.0f gap %+.1f" % (
                k, t, len(o), C.mean([r["T"] for r in o]), C.mean([r["T"] for r in e]), C.mean([r["thpSum"] for r in o]), C.mean([r["thpSum"] for r in e]),
                C.mean([r["income"] for r in o]), C.mean([r["income"] for r in e]),
                C.mean([r["M"] for r in o]), C.mean([r["M"] for r in e]), C.mean([r["B"] for r in o]), C.mean([r["B"] for r in e]),
                C.mean([r["oKnights"] for r in o]), C.mean([r["oKnights"] for r in e]), C.mean([r["eGiants"] for r in o]), C.mean([r["eGiants"] for r in e]),
                C.mean([r["gold"] for r in o]), C.mean([r["gold"] for r in e]),
                C.mean([v["at"][t]["hpAfter"] - v["th"][t]["hpAfter"] for v in gs if t in v["at"] and t in v["th"]])))
    P("B. Deaths: death turn quartiles %s; ahead on HP at turn 99: %d of %d alive then; ahead at death-40: %d of %d" % (
        [sorted(v["len"] - 1 for v in ld)[int(q * len(ld))] for q in (0.25, 0.5, 0.75)],
        sum(1 for v in ld if 99 in v["at"] and v["at"][99]["hpAfter"] > v["th"][99]["hpAfter"]), sum(1 for v in ld if 99 in v["at"]),
        sum(1 for v in ld if v["at"][max(0, v["len"] - 41)]["hpAfter"] > v["th"][max(0, v["len"] - 41)]["hpAfter"]), len(ld)))
    P("   enemy giants on the field at some turn: deaths %d of %d (%.0f %%); lost races %d of %d; won races %d of %d; won kills %d of %d" % (
        sum(v["eGiantsEver"] for v in ld), len(ld), 100.0 * C.mean([v["eGiantsEver"] for v in ld]),
        sum(v["eGiantsEver"] for v in games if v["cls"] == "lost race"), sum(1 for v in games if v["cls"] == "lost race"),
        sum(v["eGiantsEver"] for v in games if v["cls"] == "won race"), sum(1 for v in games if v["cls"] == "won race"),
        sum(v["eGiantsEver"] for v in games if v["cls"] == "won kill"), sum(1 for v in games if v["cls"] == "won kill")))
    gi = [v for v in games if v["eGiantsEver"]]
    ng = [v for v in games if not v["eGiantsEver"]]
    P("   games with enemy giants %d: won %d (%.1f %%), expected %.1f (%+.1f SD); died %d (%.1f %%) | without %d: won %.1f %%, expected %.1f (%+.1f SD), died %d (%.1f %%)" % (
        len(gi), sum(v["won"] for v in gi), 100.0 * C.mean([v["won"] for v in gi]), sum(v["p"] for v in gi),
        (sum(v["won"] for v in gi) - sum(v["p"] for v in gi)) / math.sqrt(sum(v["p"] * (1 - v["p"]) for v in gi)),
        sum(v["died"] for v in gi), 100.0 * C.mean([v["died"] for v in gi]),
        len(ng), 100.0 * C.mean([v["won"] for v in ng]), sum(v["p"] for v in ng),
        (sum(v["won"] for v in ng) - sum(v["p"] for v in ng)) / math.sqrt(sum(v["p"] * (1 - v["p"]) for v in ng)),
        sum(v["died"] for v in ng), 100.0 * C.mean([v["died"] for v in ng])))
    P("   first enemy giant turn (games with giants): median %s" % (sorted(v["firstGiant"] for v in gi)[len(gi) // 2] if gi else "-"))
    P("C. The 40 turns before the death (means over the deaths): by 10-turn slices counted back from the death turn")
    for a, b in ((40, 31), (30, 21), (20, 11), (10, 1)):
        vals = defaultdict(list)
        for v in ld:
            D = v["len"] - 1
            for t in range(D - a + 1, D - b + 2):
                r = v["at"].get(t)
                e = v["th"].get(t)
                if r is None:
                    continue
                for c in ("T", "towersCov", "k250", "k500", "eKnights", "eGiants", "kd", "thpSum", "oKnights", "income", "towersLow"):
                    vals[c].append(r[c])
                vals["move"].append(1 if r["cmd"] == "M" else 0)
                vals["eIncome"].append(e["income"])
                vals["eT"].append(e["T"])
                vals["eB"].append(e["B"])
        P("   D-%2d..D-%2d: T %.2f (sum HP %4.0f, below 700: %.2f) cover %.2f | k250 %.2f k500 %.2f enemy knights alive %.2f giants %.2f | kd/turn %.2f | MOVE %.0f %% | our knights %.2f income %.2f | their income %.2f T %.2f B %.2f" % (
            a, b - 1, C.mean(vals["T"]), C.mean(vals["thpSum"]), C.mean(vals["towersLow"]), C.mean(vals["towersCov"]), C.mean(vals["k250"]), C.mean(vals["k500"]),
            C.mean(vals["eKnights"]), C.mean(vals["eGiants"]), C.mean(vals["kd"]), 100 * C.mean(vals["move"]), C.mean(vals["oKnights"]), C.mean(vals["income"]),
            C.mean(vals["eIncome"]), C.mean(vals["eT"]), C.mean(vals["eB"])))
    P("D. Own towers lost (events) per game by cause, turns 100+: " + "; ".join(
        "%s %s" % (k, {c: round(x / len([v for v in games if v["cls"] == k]), 2) for c, x in Counter(
            e["cause"] for v in games if v["cls"] == k for e in v["events"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["t"] >= 100).items()})
        for k in ("won race", "lost race", "lost death")))
    P("   own towers standing: max over the game and at the death turn (deaths): max %.2f, at death %.2f; T at death distribution %s" % (
        C.mean([max(r["T"] for r in v["rs"]) for v in ld]), C.mean([v["rs"][-1]["T"] for v in ld]), dict(sorted(Counter(v["rs"][-1]["T"] for v in ld).items()))))
    P("   deaths: cover on the death turn %s; k250 on the death turn: mean %.1f, distribution %s" % (
        dict(sorted(Counter(v["rs"][-1]["towersCov"] for v in ld).items())), C.mean([v["rs"][-1]["k250"] for v in ld]),
        dict(sorted(Counter(min(12, v["rs"][-1]["k250"]) for v in ld).items()))))
    P("   deaths: HP to knights in the last 40 turns by cover: " + ", ".join("cov%s %.1f" % (lab, C.mean([sum(r["kd"] for r in v["rs"][-40:] if c(r["towersCov"])) for v in ld]))
                                                                             for lab, c in (("0", lambda x: x == 0), ("1", lambda x: x == 1), ("2", lambda x: x == 2), ("3+", lambda x: x >= 3))))
    P("   deaths: HP to knights in the last 40 turns by command: " + ", ".join("%s %.1f" % (lab, C.mean([sum(r["kd"] for r in v["rs"][-40:] if c(r)) for v in ld])) for lab, c in (
        ("MOVE", lambda r: r["cmd"] == "M"), ("walk to a free site (defence walk)", lambda r: r["cmd"] == "B" and r["site"] != r["touch"] and r["targetKind"] == "F"),
        ("build on the touched free site", lambda r: r["cmd"] == "B" and r["site"] == r["touch"] and r["targetKind"] == "F"),
        ("pump", lambda r: r["cmd"] == "B" and r["site"] == r["touch"] and r["targetKind"] == "T"),
        ("walk to an own tower", lambda r: r["cmd"] == "B" and r["site"] != r["touch"] and r["targetKind"] == "T"))))
    P("E. The death hazard by the opponent's state at turn 100 (games running at turn 100): n, died %, won %, expected won")
    alive = [v for v in games if 100 in v["at"] and 100 in v["th"]]
    for lab, cond in (("their income >= 8", lambda v: v["th"][100]["income"] >= 8), ("their income 5-7", lambda v: 5 <= v["th"][100]["income"] <= 7),
                      ("their income <= 4", lambda v: v["th"][100]["income"] <= 4),
                      ("their barracks >= 2", lambda v: v["th"][100]["B"] >= 2), ("their barracks <= 1", lambda v: v["th"][100]["B"] <= 1),
                      ("their income - ours >= 4", lambda v: v["th"][100]["income"] - v["at"][100]["income"] >= 4),
                      ("their income - ours 1..3", lambda v: 1 <= v["th"][100]["income"] - v["at"][100]["income"] <= 3),
                      ("their income - ours <= 0", lambda v: v["th"][100]["income"] - v["at"][100]["income"] <= 0),
                      ("our T at 100 <= 2", lambda v: v["at"][100]["T"] <= 2), ("our T at 100 == 3", lambda v: v["at"][100]["T"] == 3),
                      ("our T at 100 == 4", lambda v: v["at"][100]["T"] == 4), ("our T at 100 >= 5", lambda v: v["at"][100]["T"] >= 5),
                      ("enemy giants ever", lambda v: v["eGiantsEver"]), ("no enemy giants", lambda v: not v["eGiantsEver"]),
                      ("our income at 100 <= 1", lambda v: v["at"][100]["income"] <= 1), ("our income at 100 2-4", lambda v: 2 <= v["at"][100]["income"] <= 4),
                      ("our income at 100 >= 5", lambda v: v["at"][100]["income"] >= 5)):
        gs = [v for v in alive if cond(v)]
        if not gs:
            continue
        w, ew = sum(v["won"] for v in gs), sum(v["p"] for v in gs)
        sdv = math.sqrt(sum(v["p"] * (1 - v["p"]) for v in gs))
        P("   %-28s n %3d: died %2d (%4.1f %%), lost races %2d, won %3d (%4.1f %%), expected %5.1f (%+.1f SD); opp rating mean %.2f" % (
            lab, len(gs), sum(v["died"] for v in gs), 100.0 * C.mean([v["died"] for v in gs]), sum(v["cls"] == "lost race" for v in gs), w, 100.0 * w / len(gs), ew,
            (w - ew) / sdv if sdv else 0, C.mean([v["rating"] for v in gs])))
    P("F. Every death: gid, opponent (rating), seat, start HP, death turn, gap at t99, T at t100 / D-40 / D, cover at D, giants ever (first turn), incomes at t100 ours|theirs, kd by phase")
    for v in sorted(ld, key=lambda v: -v["rating"]):
        D = v["len"] - 1
        a100, e100 = v["at"].get(100), v["th"].get(100)
        P("   %d %-16s %5.2f s%d hp%3d D%3d gap99 %s T %s/%s/%d cov %d k250 %2d giants %s inc %s|%s kd %s | their kd %s" % (
            v["gid"], v["opp"][:16], v["rating"], v["seat"], v["start"], D, ("%+d" % (v["at"][99]["hpAfter"] - v["th"][99]["hpAfter"])) if 99 in v["at"] else "-",
            a100["T"] if a100 else "-", v["at"][max(0, D - 40)]["T"], v["rs"][-1]["T"], v["rs"][-1]["towersCov"], v["rs"][-1]["k250"],
            ("y(%d)" % v["firstGiant"]) if v["eGiantsEver"] else "n", a100["income"] if a100 else "-", e100["income"] if e100 else "-",
            " ".join("%d" % x for x in v["okd"]), " ".join("%d" % x for x in v["ekd"])))
