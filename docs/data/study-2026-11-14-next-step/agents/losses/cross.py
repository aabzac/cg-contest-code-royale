"""Cross of the two loss mechanisms (economic blowout; zero offence) with class, band and seat; damage per release by the
defender's towers and the release distance. v16 and v15 Gold placements.
Usage (from the worktree root): python -B -I <this>/cross.py
"""
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import losses as L  # noqa: E402
import deep as D  # noqa: E402


def m(xs):
    return L.mean(xs)


def blowout(v):
    return (v["incGap100"] is not None and v["incGap100"] >= 5) or v["goldE"] >= 2 * max(1, v["goldO"])


def zero_off(v):
    return sum(v["elost"]) <= 5


def line(gs):
    w = sum(v["won"] for v in gs)
    e = sum(v["p"] for v in gs)
    sd = math.sqrt(sum(v["p"] * (1 - v["p"]) for v in gs)) or 1
    return "n=%3d won %3d exp %5.1f (%+5.1f, %+.1f SD) deaths %2d races %2d" % (len(gs), w, e, w - e, (w - e) / sd, sum(1 for v in gs if v["cls"] == "lost death"),
                                                                             sum(1 for v in gs if v["cls"] == "lost race"))


def main():
    data = {n: L.load(n) for n in ("v16", "v15")}
    for n in data:
        for v in data[n][0]:
            D.enrich(v)
    pooled = data["v16"][0] + data["v15"][0]
    sets = (("v16", data["v16"][0]), ("v15", data["v15"][0]), ("pooled", pooled))
    P = print
    P("A. Mechanism cross: blowout (enemy income - ours >= 5 at t100, or enemy gold >= 2x ours) x zero offence (enemy queen loses <= 5 HP)")
    for name, gs in sets:
        P("  " + name)
        for lab, f in (("blowout & zero-off", lambda v: blowout(v) and zero_off(v)), ("blowout only", lambda v: blowout(v) and not zero_off(v)),
                       ("zero-off only", lambda v: zero_off(v) and not blowout(v)), ("neither", lambda v: not blowout(v) and not zero_off(v))):
            P("    %-20s %s" % (lab, line([v for v in gs if f(v)])))
    P("B. The same by band (pooled)")
    for b, _, _ in L.BANDS:
        gb = [v for v in pooled if L.band(v["rating"]) == b]
        P("  %-6s all %s" % (b, line(gb)))
        for lab, f in (("blowout", blowout), ("zero-off & !blowout", lambda v: zero_off(v) and not blowout(v)), ("neither", lambda v: not blowout(v) and not zero_off(v))):
            P("         %-20s %s" % (lab, line([v for v in gb if f(v)])))
    P("C. Seat (with expectation)")
    for name, gs in sets:
        P("  %-6s seat0 %s | seat1 %s" % (name, line([v for v in gs if v["seat"] == 0]), line([v for v in gs if v["seat"] == 1])))
    P("D. Zero-offence games: what our offence was and what the enemy had (pooled; won vs lost)")
    for lab, gs in (("zero-off lost", [v for v in pooled if zero_off(v) and not v["won"]]), ("zero-off won", [v for v in pooled if zero_off(v) and v["won"]]),
                    ("other lost races", [v for v in pooled if not zero_off(v) and v["cls"] == "lost race"]), ("other won races", [v for v in pooled if not zero_off(v) and v["cls"] == "won race"])):
        ow = [w for v in gs for w in v["ourKwaves"]]
        P("  %-17s n=%3d our K releases %.1f (dmg/rel %.2f, dist %.0f, contact turns/rel %.2f, enemy towers at release %.2f, enemy tower HP sum %.0f, barracks/rel %.2f); their releases %.1f dmg/rel %.2f; HP lost ours %.1f theirs %.1f; enemy T t50/100/150 %.1f/%.1f/%.1f; our T %.1f/%.1f/%.1f; opp rating %.2f" % (
            lab, len(gs), len(ow) / len(gs), m([w["damage"] for w in ow]), m([w["dist"] for w in ow]), m([w["contactTurns"] for w in ow]), m([w["enemyTowers"] for w in ow]),
            m([w["enemyTowerHp"] for w in ow]), m([w["barracks"] for w in ow]), m([len(v["theirKwaves"]) for v in gs]), m([w["damage"] for v in gs for w in v["theirKwaves"]]),
            m([sum(v["olost"]) for v in gs]), m([sum(v["elost"]) for v in gs]),
            m([v["th"][50]["T"] for v in gs if 50 in v["th"]]), m([v["th"][100]["T"] for v in gs if 100 in v["th"]]), m([v["th"][150]["T"] for v in gs if 150 in v["th"]]),
            m([v["at"][50]["T"] for v in gs if 50 in v["at"]]), m([v["at"][100]["T"] for v in gs if 100 in v["at"]]), m([v["at"][150]["T"] for v in gs if 150 in v["at"]]),
            m([v["rating"] for v in gs])))
    P("E. Damage per knight release (all turns, pooled) by the defender's towers at release and by release distance: ours | theirs")
    ow = [w for v in pooled for w in v["ourKwaves"]]
    ew = [w for v in pooled for w in v["theirKwaves"]]
    for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 99)):
        o = [w for w in ow if lo <= w["enemyTowers"] < hi]
        e = [w for w in ew if lo <= w["enemyTowers"] < hi]
        P("  towers %d: ours %4d rel dmg %.2f | theirs %4d rel dmg %.2f" % (lo, len(o), m([w["damage"] for w in o]), len(e), m([w["damage"] for w in e])))
    for lo, hi in ((0, 700), (700, 900), (900, 1100), (1100, 1300), (1300, 9999)):
        o = [w for w in ow if lo <= w["dist"] < hi and w["t"] >= 50]
        e = [w for w in ew if lo <= w["dist"] < hi and w["t"] >= 50]
        P("  from t50, dist %4d-%4d: ours %4d rel (%.0f%%) dmg %.2f | theirs %4d (%.0f%%) dmg %.2f" % (lo, hi, len(o), 100.0 * len(o) / len([w for w in ow if w["t"] >= 50]), m([w["damage"] for w in o]),
                                                                                         len(e), 100.0 * len(e) / len([w for w in ew if w["t"] >= 50]), m([w["damage"] for w in e])))
    P("F. Lost races decided in the first 50 turns (tOpen < 50) vs later; and how many are within reach")
    for name, gs in sets:
        lr = [v for v in gs if v["cls"] == "lost race"]
        e = [v for v in lr if v["tOpen"] is not None and v["tOpen"] < 50]
        late = [v for v in lr if v not in e]
        P("  %-6s lost races %d: gap opens <50 in %d (final margin median %d; deficit 0-50 %.1f, 50-250 %.1f; zero-off %d), later in %d (margin median %d; deficit 0-50 %.1f, 50-250 %.1f; zero-off %d)" % (
            name, len(lr), len(e), sorted(v["final"] for v in e)[len(e) // 2], m([v["deficit"][0] for v in e]), m([sum(v["deficit"][1:]) for v in e]), sum(zero_off(v) for v in e),
            len(late), sorted(v["final"] for v in late)[len(late) // 2] if late else 0, m([v["deficit"][0] for v in late]), m([sum(v["deficit"][1:]) for v in late]), sum(zero_off(v) for v in late)))
    P("G. 22+ losses (pooled) by mechanism")
    g = [v for v in pooled if v["rating"] >= 22 and not v["won"]]
    P("  %d losses: blowout %d (deaths %d, giants in %d), zero-off & not blowout %d, neither %d (races %d, deaths %d); first-50 decided races %d" % (
        len(g), sum(blowout(v) for v in g), sum(1 for v in g if blowout(v) and v["cls"] == "lost death"), sum(1 for v in g if blowout(v) and v["eGiantsAny"]),
        sum(1 for v in g if zero_off(v) and not blowout(v)), sum(1 for v in g if not zero_off(v) and not blowout(v)),
        sum(1 for v in g if not zero_off(v) and not blowout(v) and v["cls"] == "lost race"), sum(1 for v in g if not zero_off(v) and not blowout(v) and v["cls"] == "lost death"),
        sum(1 for v in g if v["cls"] == "lost race" and v["tOpen"] is not None and v["tOpen"] < 50)))
    g = [v for v in pooled if v["rating"] < 17 and not v["won"]]
    P("  <17: %d losses: blowout %d (deaths %d), zero-off & not blowout %d, neither %d; income 0 before t150 in %d" % (
        len(g), sum(blowout(v) for v in g), sum(1 for v in g if blowout(v) and v["cls"] == "lost death"), sum(1 for v in g if zero_off(v) and not blowout(v)),
        sum(1 for v in g if not zero_off(v) and not blowout(v)), sum(1 for v in g if v["inc0"] is not None and v["inc0"] <= 150)))
    P("H. Rating value of buckets (flips x scale / sum p(1-p) of the version's 270 games)")
    for name in ("v16", "v15"):
        gs, r, info = data[name]
        k = L.SCALE / info
        b = [v for v in gs if not v["won"]]
        for lab, f in (("all losses", lambda v: True), ("deaths", lambda v: v["cls"] == "lost death"), ("lost races", lambda v: v["cls"] == "lost race"),
                       ("races lost by <=10", lambda v: v["cls"] == "lost race" and v["final"] >= -10), ("races lost by <=5", lambda v: v["cls"] == "lost race" and v["final"] >= -5),
                       ("blowout losses", blowout), ("blowout deaths", lambda v: blowout(v) and v["cls"] == "lost death"), ("zero-offence losses", zero_off),
                       ("zero-off races <=10", lambda v: zero_off(v) and v["cls"] == "lost race" and v["final"] >= -10),
                       ("losses to <17", lambda v: v["rating"] < 17), ("losses to 22+", lambda v: v["rating"] >= 22),
                       ("giant-game losses", lambda v: v["eGiantsAny"])):
            n = sum(1 for v in b if f(v))
            P("  %-6s %-22s %3d losses -> %.2f rating points if all flipped" % (name, lab, n, n * k))


if __name__ == "__main__":
    main()
