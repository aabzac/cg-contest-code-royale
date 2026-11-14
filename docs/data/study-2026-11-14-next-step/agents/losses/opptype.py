"""Opponent types read before the economic gap opens (by turn 50-60), against the rating model's expectation: where the
shortfall sits when the split is not defined by the outcome. v16 and v15 Gold placements.
Usage (from the worktree root): python -B -I <this>/opptype.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import losses as L  # noqa: E402
import deep as D  # noqa: E402
import cross as C  # noqa: E402


def main():
    data = {n: L.load(n) for n in ("v16", "v15")}
    for n in data:
        for v in data[n][0]:
            D.enrich(v)
            v["eMines60"] = sum(1 for e in v["events"] if e["us"] == 0 and e["event"] == "built" and e["kind"] == "MINE" and e["t"] < 60)
            v["oMines60"] = sum(1 for e in v["events"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "MINE" and e["t"] < 60)
            v["eInc50"] = v["th"][50]["income"] if 50 in v["th"] else None
            v["eInc75"] = v["th"][75]["income"] if 75 in v["th"] else None
            v["eT50"] = v["th"][50]["T"] if 50 in v["th"] else None
    pooled = data["v16"][0] + data["v15"][0]
    sets = (("v16", data["v16"][0]), ("v15", data["v15"][0]), ("pooled", pooled))
    P = print
    splits = (
        ("enemy income at t50", lambda v: v["eInc50"], ((None, None, "ended"), (0, 3, "<=3"), (4, 4, "4"), (5, 5, "5"), (6, 7, "6-7"), (8, 99, "8+"))),
        ("enemy income at t75", lambda v: v["eInc75"], ((None, None, "ended"), (0, 3, "<=3"), (4, 5, "4-5"), (6, 7, "6-7"), (8, 99, "8+"))),
        ("enemy mines built before t60", lambda v: v["eMines60"], ((0, 2, "<=2"), (3, 3, "3"), (4, 4, "4"), (5, 99, "5+"))),
        ("enemy first knight release turn", lambda v: v["firstTheirRelease"], ((None, None, "none"), (0, 11, "<=11"), (12, 15, "12-15"), (16, 20, "16-20"), (21, 999, "21+"))),
        ("enemy first release distance", lambda v: v["theirFirstDist"], ((None, None, "none"), (0, 899, "<900"), (900, 1099, "900-1099"), (1100, 1299, "1100-1299"), (1300, 9999, "1300+"))),
        ("enemy towers at t50", lambda v: v["eT50"], ((None, None, "ended"), (0, 1, "0-1"), (2, 2, "2"), (3, 3, "3"), (4, 99, "4+"))),
        ("enemy releases giants (any turn)", lambda v: 1 if v["eGiantsAny"] else 0, ((0, 0, "no"), (1, 1, "yes"))),
    )
    for title, key, bins in splits:
        P("%s:" % title)
        for name, gs in sets:
            parts = []
            for lo, hi, lab in bins:
                if lo is None:
                    g = [v for v in gs if key(v) is None]
                else:
                    g = [v for v in gs if key(v) is not None and lo <= key(v) <= hi]
                if not g:
                    continue
                w = sum(v["won"] for v in g)
                e = sum(v["p"] for v in g)
                sd = math.sqrt(sum(v["p"] * (1 - v["p"]) for v in g)) or 1
                parts.append("%s n%d %d/%.1f (%+.1f, %+.1fSD; D%d R%d)" % (lab, len(g), w, e, w - e, (w - e) / sd, sum(1 for v in g if v["cls"] == "lost death"),
                                                                         sum(1 for v in g if v["cls"] == "lost race")))
            P("   %-6s %s" % (name, " | ".join(parts)))
    P("Our own mines built before t60 vs the enemy's, pooled: ours %.2f, theirs %.2f" % (L.mean([v["oMines60"] for v in pooled]), L.mean([v["eMines60"] for v in pooled])))
    P("Greedy-eco opponent (enemy income at t50 >= 6 or enemy mines before t60 >= 5), by band, pooled:")
    for name, gs in sets:
        g = [v for v in gs if (v["eInc50"] or 0) >= 6 or v["eMines60"] >= 5]
        rest = [v for v in gs if v not in g]
        for lab, gg in (("eco", g), ("rest", rest)):
            w = sum(v["won"] for v in gg)
            e = sum(v["p"] for v in gg)
            P("   %-6s %-4s n=%3d won %3d exp %.1f (%+.1f); deaths %d races %d; blowout at t100 %d; HP 0-50 ours %.1f theirs %.1f; enemy income t100 %.1f ours %.1f" % (
                name, lab, len(gg), w, e, w - e, sum(1 for v in gg if v["cls"] == "lost death"), sum(1 for v in gg if v["cls"] == "lost race"),
                sum(1 for v in gg if C.blowout(v)), L.mean([v["olost"][0] for v in gg]), L.mean([v["elost"][0] for v in gg]),
                L.mean([v["th"][100]["income"] for v in gg if 100 in v["th"]]), L.mean([v["at"][100]["income"] for v in gg if 100 in v["at"]])))
        for b, _, _ in L.BANDS:
            gb = [v for v in g if L.band(v["rating"]) == b]
            P("          %-6s eco n=%3d won %d exp %.1f" % (b, len(gb), sum(v["won"] for v in gb), sum(v["p"] for v in gb)))


if __name__ == "__main__":
    main()
