"""Deeper loss anatomy: economy trajectories, giants, first-wave asymmetry, below-17 and 22+ losses. v16 and v15 Gold placements.
Usage (from the worktree root): python -B -I <this>/deep.py
"""
import math
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import losses as L  # noqa: E402


def m(xs):
    return L.mean(xs)


def first(rows, pred):
    for r in rows:
        if pred(r):
            return r["t"]
    return None


def enrich(v):
    rs, ts = v["rs"], v["ts"]
    v["goldO"] = sum(r["income"] for r in rs)
    v["goldE"] = sum(r["income"] for r in ts)
    v["goldO100"] = sum(r["income"] for r in rs if r["t"] < 100)
    v["goldE100"] = sum(r["income"] for r in ts if r["t"] < 100)
    a = v["at"].get(100)
    e = v["th"].get(100)
    v["incGap100"] = (e["income"] - a["income"]) if a and e else None
    a75, e75 = v["at"].get(75), v["th"].get(75)
    v["incGap75"] = (e75["income"] - a75["income"]) if a75 and e75 else None
    v["incGap50"] = (v["th"][50]["income"] - v["at"][50]["income"]) if 50 in v["at"] and 50 in v["th"] else None
    v["eGiantsAny"] = any(w["us"] == 0 and w["type"] == "G" for w in v["waves"])
    v["firstEGiant"] = min([w["t"] for w in v["waves"] if w["us"] == 0 and w["type"] == "G"] or [None])
    v["ourKwaves"] = [w for w in v["waves"] if w["us"] == 1 and w["type"] == "K"]
    v["theirKwaves"] = [w for w in v["waves"] if w["us"] == 0 and w["type"] == "K"]
    v["inc0"] = first(rs, lambda r: r["t"] >= 30 and r["income"] == 0)
    v["towersLostGiant"] = sum(1 for e in v["events"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant")
    v["firstOurRelease"] = min([w["t"] for w in v["ourKwaves"]] or [None])
    v["firstTheirRelease"] = min([w["t"] for w in v["theirKwaves"]] or [None])
    v["theirFirstDist"] = next((w["dist"] for w in sorted(v["theirKwaves"], key=lambda w: w["t"])), None)
    v["ourFirstDist"] = next((w["dist"] for w in sorted(v["ourKwaves"], key=lambda w: w["t"])), None)
    # enemy queen min HP and at t100
    v["eHp100"] = v["th"][100]["hpAfter"] if 100 in v["th"] else None
    v["oHp100"] = v["at"][100]["hpAfter"] if 100 in v["at"] else None
    v["eMinHp"] = min(r["hpAfter"] for r in ts)
    # max enemy income
    v["eIncMax"] = max(r["income"] for r in ts)
    v["oIncMax"] = max(r["income"] for r in rs)
    # our mines built and enemy mines built
    v["oMinesBuilt"] = sum(1 for e in v["events"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "MINE")
    v["eMinesBuilt"] = sum(1 for e in v["events"] if e["us"] == 0 and e["event"] == "built" and e["kind"] == "MINE")
    v["oMinesExh"] = sum(1 for e in v["events"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "exhausted")
    # enemy towers at our first wave contact: the first turn our knight is within 250 of their queen
    tc = first(ts, lambda r: r["k250"] > 0)
    v["eContact"] = tc
    v["eTatContact"] = v["th"][tc]["T"] if tc is not None else None
    v["eCovAtContact"] = v["th"][tc]["towersCov"] if tc is not None else None
    oc = first(rs, lambda r: r["k250"] > 0)
    v["oContact"] = oc
    v["oTatContact"] = v["at"][oc]["T"] if oc is not None else None
    v["oCovAtContact"] = v["at"][oc]["towersCov"] if oc is not None else None
    # gold banked (unspent) mean from t50 for both
    v["oBank"] = m([r["gold"] for r in rs if r["t"] >= 50])
    v["eBank"] = m([r["gold"] for r in ts if r["t"] >= 50])


def main():
    data = {n: L.load(n) for n in ("v16", "v15")}
    for n in data:
        for v in data[n][0]:
            enrich(v)
    pooled = data["v16"][0] + data["v15"][0]
    P = print
    sets = (("v16", data["v16"][0]), ("v15", data["v15"][0]), ("pooled", pooled))

    P("A. Win rate and loss type by the income gap at turn 100 (theirs - ours; games alive at 100)")
    for name, gs in sets:
        P("  " + name)
        for lab, lo, hi in (("<=0", -99, 0), ("1-2", 1, 2), ("3-4", 3, 4), ("5-7", 5, 7), ("8+", 8, 99)):
            g = [v for v in gs if v["incGap100"] is not None and lo <= v["incGap100"] <= hi]
            if not g:
                continue
            P("    gap %-4s n=%3d won %5.1f%%  exp %5.1f%%  lost deaths %3d  lost races %3d   mean opp rating %.2f; our income %.1f their %.1f" % (
                lab, len(g), 100 * m([v["won"] for v in g]), 100 * m([v["p"] for v in g]), sum(1 for v in g if v["cls"] == "lost death"),
                sum(1 for v in g if v["cls"] == "lost race"), m([v["rating"] for v in g]), m([v["at"][100]["income"] for v in g]), m([v["th"][100]["income"] for v in g])))
        g = [v for v in gs if v["incGap100"] is None]
        P("    ended before t100: n=%d won %d, deaths %d" % (len(g), sum(v["won"] for v in g), sum(1 for v in g if v["cls"] == "lost death")))

    P("B. Income trajectory by class (mean income at turn; share of games alive with our income 0)")
    for name, gs in sets:
        P("  " + name)
        for k in ("won race", "won kill", "lost race", "lost death"):
            g = [v for v in gs if v["cls"] == k]
            parts = []
            for t in (25, 50, 75, 100, 125, 150, 175, 200):
                o = [v["at"][t]["income"] for v in g if t in v["at"]]
                e = [v["th"][t]["income"] for v in g if t in v["th"]]
                z = sum(1 for x in o if x == 0)
                parts.append("%d:%.1f|%.1f(%d%%0)" % (t, m(o), m(e), round(100 * z / len(o)) if o else 0))
            P("    %-10s %3d %s ; gold earned %.0f|%.0f (by t100 %.0f|%.0f); mines built %.1f|%.1f, ours exhausted %.1f; bank from t50 %.0f|%.0f" % (
                k, len(g), " ".join(parts), m([v["goldO"] for v in g]), m([v["goldE"] for v in g]), m([v["goldO100"] for v in g]), m([v["goldE100"] for v in g]),
                m([v["oMinesBuilt"] for v in g]), m([v["eMinesBuilt"] for v in g]), m([v["oMinesExh"] for v in g]), m([v["oBank"] for v in g]), m([v["eBank"] for v in g])))

    P("C. Deaths split: enemy giants released or not; our towers lost to giants; death turn; HP gap at t100; enemy HP at t100")
    for name, gs in sets:
        d = [v for v in gs if v["cls"] == "lost death"]
        allg = len(gs)
        for lab, g in (("with enemy giants", [v for v in d if v["eGiantsAny"]]), ("no enemy giants", [v for v in d if not v["eGiantsAny"]])):
            if not g:
                continue
            P("  %-6s %-18s n=%3d (%.1f%% of games) death turn median %d; first enemy giant median %s; our towers lost to giants %.1f; HP at t100 ours %.1f theirs %.1f; enemy min HP %.1f; inc gap t100 %+.1f; their K releases %.1f ours %.1f" % (
                name, lab, len(g), 100.0 * len(g) / allg, sorted(v["len"] - 1 for v in g)[len(g) // 2],
                sorted(v["firstEGiant"] for v in g if v["firstEGiant"] is not None)[len([v for v in g if v["firstEGiant"] is not None]) // 2] if any(v["firstEGiant"] for v in g) else "-",
                m([v["towersLostGiant"] for v in g]), m([v["oHp100"] for v in g]), m([v["eHp100"] for v in g]), m([v["eMinHp"] for v in g]), m([v["incGap100"] for v in g]),
                m([len(v["theirKwaves"]) for v in g]), m([len(v["ourKwaves"]) for v in g])))
        # giants overall: win rate when the enemy releases giants
        gg = [v for v in gs if v["eGiantsAny"]]
        P("  %-6s games with enemy giants %d (%.0f%%): won %.0f%% (exp %.0f%%), deaths %d, races lost %d; without: %d won %.0f%% (exp %.0f%%)" % (
            name, len(gg), 100.0 * len(gg) / allg, 100 * m([v["won"] for v in gg]), 100 * m([v["p"] for v in gg]), sum(1 for v in gg if v["cls"] == "lost death"),
            sum(1 for v in gg if v["cls"] == "lost race"), allg - len(gg), 100 * m([v["won"] for v in gs if not v["eGiantsAny"]]), 100 * m([v["p"] for v in gs if not v["eGiantsAny"]])))

    P("D. Deaths: were we ahead in HP before the death? (our HP - theirs at t100 and at death-25), and what the final push is")
    for name, gs in sets:
        d = [v for v in gs if v["cls"] == "lost death"]
        ahead100 = [v for v in d if v["oHp100"] is not None and v["oHp100"] > v["eHp100"]]
        ahead25 = [v for v in d if v["len"] > 26 and v["at"][v["len"] - 26]["hpAfter"] > v["th"][v["len"] - 26]["hpAfter"]]
        P("  %-6s deaths %d: ahead at t100 %d, ahead 25 turns before death %d; enemy HP at death median %d; deaths after t150 with income gap>=5 at t100: %d" % (
            name, len(d), len(ahead100), len(ahead25), sorted(v["ts"][-1]["hpAfter"] for v in d)[len(d) // 2],
            sum(1 for v in d if v["len"] > 150 and (v["incGap100"] or 0) >= 5)))
        # final 50 turns: knights near, giants near, our towers count and our income
        fin = defaultdict(list)
        for v in d:
            for r in v["rs"][-50:]:
                for c in ("T", "towersCov", "k250", "k500", "eKnights", "oKnights", "eGiants", "income", "gold", "M"):
                    fin[c].append(r[c])
                fin["walk"].append(1 if L.walking(r) else 0)
                fin["W"].append(1 if r["cmd"] == "W" else 0)
            for r in v["ts"][-50:]:
                fin["eT"].append(r["T"])
                fin["eInc"].append(r["income"])
                fin["eGold"].append(r["gold"])
        P("         last 50 turns, ours: T %.2f cover %.2f k250 %.2f k500 %.2f enemy knights alive %.2f giants %.2f our knights %.2f income %.2f gold %.0f mines %.2f walk %.0f%% | theirs T %.2f income %.2f gold %.0f" % (
            m(fin["T"]), m(fin["towersCov"]), m(fin["k250"]), m(fin["k500"]), m(fin["eKnights"]), m(fin["eGiants"]), m(fin["oKnights"]), m(fin["income"]), m(fin["gold"]),
            m(fin["M"]), 100 * m(fin["walk"]), m(fin["eT"]), m(fin["eInc"]), m(fin["eGold"])))

    P("E. Lost races vs won races: the first wave both ways (first releases, distance, contact, towers at contact, HP 0-50)")
    for name, gs in sets:
        for k in ("won race", "won kill", "lost race", "lost death"):
            g = [v for v in gs if v["cls"] == k]
            P("  %-6s %-10s n=%3d our first release t%.1f from %.0f; theirs t%.1f from %.0f | contact on us t%.1f (our T %.2f cover %.2f) on them t%.1f (their T %.2f cover %.2f) | HP 0-50 ours %.1f theirs %.1f" % (
                name, k, len(g), m([v["firstOurRelease"] for v in g]), m([v["ourFirstDist"] for v in g]), m([v["firstTheirRelease"] for v in g]), m([v["theirFirstDist"] for v in g]),
                m([v["oContact"] for v in g]), m([v["oTatContact"] for v in g]), m([v["oCovAtContact"] for v in g]), m([v["eContact"] for v in g]), m([v["eTatContact"] for v in g]),
                m([v["eCovAtContact"] for v in g]), m([v["olost"][0] for v in g]), m([v["elost"][0] for v in g])))

    P("F. Lost races: where the final margin comes from (sum of deficits by phase over all lost races, share of total)")
    for name, gs in sets:
        g = [v for v in gs if v["cls"] == "lost race"]
        tot = [sum(v["deficit"][p] for v in g) for p in range(5)]
        s = sum(tot)
        P("  %-6s n=%d total deficit %d HP: %s; final margin sum %d" % (name, len(g), s, " ".join("%d-%d %+d (%.0f%%)" % (L.PHASES[p], L.PHASES[p] + 50, tot[p], 100.0 * tot[p] / s) for p in range(5)),
                                                                       sum(v["final"] for v in g)))
        # races lost by <= 10 vs > 10
        for lab, gg in (("lost by <=10", [v for v in g if v["final"] >= -10]), ("lost by >10", [v for v in g if v["final"] < -10])):
            P("         %-12s n=%2d deficit/phase %s; ours kd %s; theirs kd %s; inc gap t100 %+.1f; their K releases %.1f ours %.1f dmg/rel ours %.2f theirs %.2f; opp rating %.2f" % (
                lab, len(gg), " ".join("%+.1f" % m([v["deficit"][p] for v in gg]) for p in range(5)),
                " ".join("%.1f" % m([v["okd"][p] for v in gg]) for p in range(5)), " ".join("%.1f" % m([v["ekd"][p] for v in gg]) for p in range(5)),
                m([v["incGap100"] for v in gg]), m([len(v["theirKwaves"]) for v in gg]), m([len(v["ourKwaves"]) for v in gg]),
                m([w["damage"] for v in gg for w in v["ourKwaves"]]), m([w["damage"] for v in gg for w in v["theirKwaves"]]), m([v["rating"] for v in gg])))

    P("G. Knight damage dealt per release from turn 50 (ours on them | theirs on us) by class; release distance; enemy towers at release")
    for name, gs in sets:
        for k in ("won race", "lost race", "lost death"):
            g = [v for v in gs if v["cls"] == k]
            ow = [w for v in g for w in v["ourKwaves"] if w["t"] >= 50]
            ew = [w for v in g for w in v["theirKwaves"] if w["t"] >= 50]
            P("  %-6s %-10s releases/game %.1f|%.1f dmg/rel %.2f|%.2f dist %.0f|%.0f towers at release (defender's) %.2f|%.2f contact turns/rel %.2f|%.2f barracks/rel %.2f|%.2f" % (
                name, k, len(ow) / len(g), len(ew) / len(g), m([w["damage"] for w in ow]), m([w["damage"] for w in ew]), m([w["dist"] for w in ow]), m([w["dist"] for w in ew]),
                m([w["enemyTowers"] for w in ow]), m([w["enemyTowers"] for w in ew]), m([w["contactTurns"] for w in ow]), m([w["contactTurns"] for w in ew]),
                m([w["barracks"] for w in ow]), m([w["barracks"] for w in ew])))

    P("H. By band (pooled v15+v16): losses, class, and the mechanism markers")
    for b, _, _ in L.BANDS:
        g = [v for v in pooled if L.band(v["rating"]) == b]
        lo = [v for v in g if not v["won"]]
        d = [v for v in lo if v["cls"] == "lost death"]
        r = [v for v in lo if v["cls"] == "lost race"]
        w = [v for v in g if v["won"]]
        P("  %-6s n=%3d won %3d exp %.1f (%+.1f); deaths %d races %d" % (b, len(g), len(w), sum(v["p"] for v in g), len(w) - sum(v["p"] for v in g), len(d), len(r)))
        for lab, gg in (("wins", w), ("deaths", d), ("lost races", r)):
            if not gg:
                continue
            P("         %-10s inc t100 %.1f|%.1f gold %.0f|%.0f; HP 0-50 ours %.1f theirs %.1f; HP 50-250 ours %.1f theirs %.1f; enemy giants %.0f%%; their first release dist %.0f; their K rel %.1f ours %.1f; our income 0 by t150 %.0f%%" % (
                lab, m([v["at"][100]["income"] for v in gg if 100 in v["at"]]), m([v["th"][100]["income"] for v in gg if 100 in v["th"]]),
                m([v["goldO"] for v in gg]), m([v["goldE"] for v in gg]), m([v["olost"][0] for v in gg]), m([v["elost"][0] for v in gg]),
                m([sum(v["olost"][1:]) for v in gg]), m([sum(v["elost"][1:]) for v in gg]), 100 * m([v["eGiantsAny"] for v in gg]), m([v["theirFirstDist"] for v in gg]),
                m([len(v["theirKwaves"]) for v in gg]), m([len(v["ourKwaves"]) for v in gg]), 100 * m([1 if (v["inc0"] is not None and v["inc0"] <= 150) else 0 for v in gg])))

    P("I. Our income reaching 0 (from turn 30): share of games, win rate, by band (pooled)")
    for name, gs in sets:
        z = [v for v in gs if v["inc0"] is not None and v["inc0"] <= 150]
        P("  %-6s income 0 by t150 in %d games (%.0f%%): won %.0f%% exp %.0f%%, deaths %d, lost races %d; first-zero turn median %s; otherwise won %.0f%% exp %.0f%%" % (
            name, len(z), 100.0 * len(z) / len(gs), 100 * m([v["won"] for v in z]), 100 * m([v["p"] for v in z]), sum(1 for v in z if v["cls"] == "lost death"),
            sum(1 for v in z if v["cls"] == "lost race"), sorted(v["inc0"] for v in z)[len(z) // 2] if z else "-",
            100 * m([v["won"] for v in gs if v not in z]), 100 * m([v["p"] for v in gs if v not in z])))
        for b, _, _ in L.BANDS:
            gb = [v for v in gs if L.band(v["rating"]) == b]
            zb = [v for v in gb if v in z]
            P("       %-6s %3d of %3d games (%.0f%%), won %d of them" % (b, len(zb), len(gb), 100.0 * len(zb) / max(1, len(gb)), sum(v["won"] for v in zb)))

    P("J. Every loss to <17 in v15 (v16 listed in losses.py section 11)")
    for v in sorted([v for v in data["v15"][0] if not v["won"] and v["rating"] < 17], key=lambda v: v["rating"]):
        a100, e100 = v["at"].get(100), v["th"].get(100)
        P("   %d %-14s %5.2f seat%d %-10s len %3d final %+4d tOpen %s | deficit/phase %s | ours kd %d td %d | theirs kd %d | t100 T %s|%s inc %s|%s M %s|%s gold %d|%d; giants %s; inc0 %s; our mines built %d exhausted %d" % (
            v["gid"], v["opp"][:14], v["rating"], v["seat"], v["cls"], v["len"], v["final"], v["tOpen"], " ".join("%+d" % x for x in v["deficit"]),
            sum(v["okd"]), sum(v["otd"]), sum(v["ekd"]), a100["T"] if a100 else "-", e100["T"] if e100 else "-", a100["income"] if a100 else "-",
            e100["income"] if e100 else "-", a100["M"] if a100 else "-", e100["M"] if e100 else "-", v["goldO"], v["goldE"], v["eGiantsAny"], v["inc0"], v["oMinesBuilt"], v["oMinesExh"]))
    P("   (v16 <17 losses: our mines built / exhausted / inc0)")
    for v in sorted([v for v in data["v16"][0] if not v["won"] and v["rating"] < 17], key=lambda v: v["rating"]):
        P("   %d %-14s %s inc0 %s mines built %d exhausted %d giants %s eIncMax %d oIncMax %d" % (v["gid"], v["opp"][:14], v["cls"], v["inc0"], v["oMinesBuilt"], v["oMinesExh"], v["eGiantsAny"], v["eIncMax"], v["oIncMax"]))

    P("K. 22+ opponents (pooled): wins vs losses")
    g = [v for v in pooled if v["rating"] >= 22]
    for lab, gg in (("won", [v for v in g if v["won"]]), ("lost race", [v for v in g if v["cls"] == "lost race"]), ("lost death", [v for v in g if v["cls"] == "lost death"])):
        P("  %-10s n=%3d inc t50 %.1f|%.1f t100 %.1f|%.1f t150 %.1f|%.1f gold %.0f|%.0f; HP by phase ours %s theirs %s; their first release t%.1f from %.0f (ours t%.1f from %.0f); enemy giants %.0f%%; their T at our contact %.2f; our T at their contact %.2f" % (
            lab, len(gg), m([v["at"][50]["income"] for v in gg if 50 in v["at"]]), m([v["th"][50]["income"] for v in gg if 50 in v["th"]]),
            m([v["at"][100]["income"] for v in gg if 100 in v["at"]]), m([v["th"][100]["income"] for v in gg if 100 in v["th"]]),
            m([v["at"][150]["income"] for v in gg if 150 in v["at"]]), m([v["th"][150]["income"] for v in gg if 150 in v["th"]]),
            m([v["goldO"] for v in gg]), m([v["goldE"] for v in gg]), " ".join("%.1f" % m([v["olost"][p] for v in gg]) for p in range(5)),
            " ".join("%.1f" % m([v["elost"][p] for v in gg]) for p in range(5)), m([v["firstTheirRelease"] for v in gg]), m([v["theirFirstDist"] for v in gg]),
            m([v["firstOurRelease"] for v in gg]), m([v["ourFirstDist"] for v in gg]), 100 * m([v["eGiantsAny"] for v in gg]), m([v["eTatContact"] for v in gg]), m([v["oTatContact"] for v in gg])))
    opp = Counter(v["opp"] for v in g if not v["won"])
    P("  22+ losses by opponent (pooled): %d distinct; top %s" % (len(opp), opp.most_common(8)))

    P("L. Rating at stake: flips needed. One flipped game over 270 = scale / sum p(1-p): v16 %.3f, v15 %.3f rating points; M 2.46 needs %.0f / %.0f flips of 270 (%.1f%% / %.1f%% of games)" % (
        L.SCALE / data["v16"][2], L.SCALE / data["v15"][2], 2.46 * data["v16"][2] / L.SCALE, 2.46 * data["v15"][2] / L.SCALE,
        100 * 2.46 * data["v16"][2] / L.SCALE / 270, 100 * 2.46 * data["v15"][2] / L.SCALE / 270))


if __name__ == "__main__":
    main()
