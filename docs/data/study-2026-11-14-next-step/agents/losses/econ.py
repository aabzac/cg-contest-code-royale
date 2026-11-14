"""The economic collapse and the turtles: what our queen does once the income drops, what is free to mine, and games against
opponents who take no damage. v16 and v15 Gold placements (pooled and separate).
Usage (from the worktree root): python -B -I <this>/econ.py
"""
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import losses as L  # noqa: E402
import deep as D  # noqa: E402


def m(xs):
    return L.mean(xs)


def kind_of(r):
    if r["cmd"] == "W":
        return "wait"
    if r["cmd"] == "M":
        return "kite/move" if r["k250"] > 0 else "move"
    if r["touch"] == r["site"]:
        if r["what"] == "TOWER":
            return "tower top-up" if r["touchKind"] == "T" else "tower new"
        if r["what"] == "MINE":
            return "mine upgrade" if r["touchKind"] == "M" else "mine new"
        return "barracks"
    return "walk to " + r["what"].lower()


def main():
    data = {n: L.load(n) for n in ("v16", "v15")}
    for n in data:
        for v in data[n][0]:
            D.enrich(v)
    pooled = data["v16"][0] + data["v15"][0]
    sets = (("v16", data["v16"][0]), ("v15", data["v15"][0]), ("pooled", pooled))
    P = print
    P("A. The first turn >= 50 with our income <= 1 (the collapse): when, what is free to mine, threats, and the next 30 turns' commands")
    for name, gs in sets:
        for k in ("won race", "lost race", "lost death"):
            g = [v for v in gs if v["cls"] == k]
            hit = []
            for v in g:
                t0 = next((r["t"] for r in v["rs"] if r["t"] >= 50 and r["income"] <= 1), None)
                if t0 is not None:
                    hit.append((v, t0))
            if not hit:
                continue
            rows0 = [v["at"][t0] for v, t0 in hit]
            cmds = Counter()
            n = 0
            k500 = []
            inc_after = []
            for v, t0 in hit:
                for t in range(t0, t0 + 30):
                    r = v["at"].get(t)
                    if r is None:
                        continue
                    cmds[kind_of(r)] += 1
                    n += 1
                    k500.append(r["k500"])
                r30 = v["at"].get(t0 + 30)
                if r30:
                    inc_after.append(r30["income"])
            P("  %-6s %-10s %3d of %3d games collapse; turn median %d; at it: T %.1f M %.2f covFree %.2f covFreeGold %.2f nearFree %.0f k500 %.2f; enemy income %.1f; income 30 turns later %.2f (n %d)" % (
                name, k, len(hit), len(g), sorted(t for _, t in hit)[len(hit) // 2], m([r["T"] for r in rows0]), m([r["M"] for r in rows0]), m([r["covFree"] for r in rows0]),
                m([r["covFreeGold"] for r in rows0]), m([r["nearFree"] for r in rows0 if r["nearFree"] >= 0]), m([r["k500"] for r in rows0]),
                m([v["th"][t0]["income"] for v, t0 in hit if t0 in v["th"]]), m(inc_after), len(inc_after)))
            P("         next 30 turns: k500 mean %.2f; commands %s" % (m(k500), ", ".join("%s %.0f%%" % (a, 100.0 * b / n) for a, b in cmds.most_common(8))))
    P("B. Queen command mix from turn 50 to the end (share of turns) by class, pooled; and with no enemy knight within 500")
    for name, gs in (("pooled", pooled),):
        for k in ("won race", "won kill", "lost race", "lost death"):
            g = [v for v in gs if v["cls"] == k]
            c, cc = Counter(), Counter()
            for v in g:
                for r in v["rs"]:
                    if r["t"] < 50:
                        continue
                    c[kind_of(r)] += 1
                    if r["k500"] == 0:
                        cc[kind_of(r)] += 1
            n, nn = sum(c.values()), sum(cc.values())
            P("  %-10s all: %s" % (k, ", ".join("%s %.0f%%" % (a, 100.0 * b / n) for a, b in c.most_common(7))))
            P("  %-10s free (k500=0, %.0f%% of turns): %s" % ("", 100.0 * nn / n, ", ".join("%s %.0f%%" % (a, 100.0 * b / nn) for a, b in cc.most_common(7))))
    P("C. Turtles: opponents whose queen loses <= 5 HP in the whole game; and opponents with >= 6 towers at t100")
    for name, gs in sets:
        t5 = [v for v in gs if sum(v["elost"]) <= 5]
        P("  %-6s enemy loses <=5 HP: %d games, won %d (exp %.1f), lost races %d deaths %d; enemy T at t100 %.1f, enemy income t100 %.1f, our HP lost %.1f" % (
            name, len(t5), sum(v["won"] for v in t5), sum(v["p"] for v in t5), sum(1 for v in t5 if v["cls"] == "lost race"), sum(1 for v in t5 if v["cls"] == "lost death"),
            m([v["th"][100]["T"] for v in t5 if 100 in v["th"]]), m([v["th"][100]["income"] for v in t5 if 100 in v["th"]]), m([sum(v["olost"]) for v in t5])))
        t6 = [v for v in gs if 100 in v["th"] and v["th"][100]["T"] >= 6]
        P("  %-6s enemy T>=6 at t100: %d games, won %d (exp %.1f), lost races %d deaths %d; enemy HP lost %.1f, ours %.1f" % (
            name, len(t6), sum(v["won"] for v in t6), sum(v["p"] for v in t6), sum(1 for v in t6 if v["cls"] == "lost race"), sum(1 for v in t6 if v["cls"] == "lost death"),
            m([sum(v["elost"]) for v in t6]), m([sum(v["olost"]) for v in t6])))
    P("D. Economic blowout (enemy income - ours >= 5 at t100, or enemy gold earned >= 2x ours): share, result, by band; first turn the gap reaches 3")
    for name, gs in sets:
        bl = [v for v in gs if (v["incGap100"] is not None and v["incGap100"] >= 5) or v["goldE"] >= 2 * max(1, v["goldO"])]
        P("  %-6s %d games (%.0f%%): won %d (exp %.1f, %+.1f), deaths %d, lost races %d; elsewhere won %d of %d (exp %.1f, %+.1f)" % (
            name, len(bl), 100.0 * len(bl) / len(gs), sum(v["won"] for v in bl), sum(v["p"] for v in bl), sum(v["won"] for v in bl) - sum(v["p"] for v in bl),
            sum(1 for v in bl if v["cls"] == "lost death"), sum(1 for v in bl if v["cls"] == "lost race"),
            sum(v["won"] for v in gs if v not in bl), len(gs) - len(bl), sum(v["p"] for v in gs if v not in bl), sum(v["won"] for v in gs if v not in bl) - sum(v["p"] for v in gs if v not in bl)))
        for b, _, _ in L.BANDS:
            gb = [v for v in bl if L.band(v["rating"]) == b]
            P("         %-6s %3d games, won %d (exp %.1f)" % (b, len(gb), sum(v["won"] for v in gb), sum(v["p"] for v in gb)))
        t3 = []
        for v in bl:
            t = next((r["t"] for r in v["rs"] if r["t"] in v["th"] and v["th"][r["t"]]["income"] - r["income"] >= 3), None)
            t3.append(t)
        t3 = sorted(x for x in t3 if x is not None)
        P("         first turn the income gap reaches 3: median %s, quartiles %s / %s" % (t3[len(t3) // 2], t3[len(t3) // 4], t3[3 * len(t3) // 4]))
        # what the gap is made of at t100: our mines and theirs, mine rates
        at = [v for v in bl if 100 in v["at"] and 100 in v["th"]]
        P("         at t100: our M %.2f income %.2f (rate/mine %.2f); their M %.2f income %.2f (rate/mine %.2f); our mines built by t100 %.2f theirs %.2f; our mines exhausted by t100 %.2f theirs %.2f; mines lost to enemy creeps by t100 ours %.2f theirs %.2f" % (
            m([v["at"][100]["M"] for v in at]), m([v["at"][100]["income"] for v in at]),
            sum(v["at"][100]["income"] for v in at) / max(1, sum(v["at"][100]["M"] for v in at)),
            m([v["th"][100]["M"] for v in at]), m([v["th"][100]["income"] for v in at]),
            sum(v["th"][100]["income"] for v in at) / max(1, sum(v["th"][100]["M"] for v in at)),
            m([sum(1 for e in v["events"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "MINE" and e["t"] < 100) for v in at]),
            m([sum(1 for e in v["events"] if e["us"] == 0 and e["event"] == "built" and e["kind"] == "MINE" and e["t"] < 100) for v in at]),
            m([sum(1 for e in v["events"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "exhausted" and e["t"] < 100) for v in at]),
            m([sum(1 for e in v["events"] if e["us"] == 0 and e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "exhausted" and e["t"] < 100) for v in at]),
            m([sum(1 for e in v["events"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "creep" and e["t"] < 100) for v in at]),
            m([sum(1 for e in v["events"] if e["us"] == 0 and e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "creep" and e["t"] < 100) for v in at])))
        ot = [v for v in gs if v not in bl and 100 in v["at"] and 100 in v["th"]]
        P("         others at t100: our M %.2f income %.2f; their M %.2f income %.2f; our mines built by t100 %.2f theirs %.2f" % (
            m([v["at"][100]["M"] for v in ot]), m([v["at"][100]["income"] for v in ot]), m([v["th"][100]["M"] for v in ot]), m([v["th"][100]["income"] for v in ot]),
            m([sum(1 for e in v["events"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "MINE" and e["t"] < 100) for v in ot]),
            m([sum(1 for e in v["events"] if e["us"] == 0 and e["event"] == "built" and e["kind"] == "MINE" and e["t"] < 100) for v in ot])))
    P("E. Built mines: the gold in the site at build (events 'gold'), maxMine, distance from home, ours vs theirs (pooled; all games)")
    ob = [e for v in pooled for e in v["events"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "MINE"]
    eb = [e for v in pooled for e in v["events"] if e["us"] == 0 and e["event"] == "built" and e["kind"] == "MINE"]
    for lab, xs in (("ours", ob), ("theirs", eb)):
        P("  %-6s %d mines (%.1f/game): site gold at build %.0f, maxMine %.2f, homeDist %.0f, fwd %.2f, covered %.0f%%, built before t50 %.0f%%" % (
            lab, len(xs), len(xs) / len(pooled), m([e["gold"] for e in xs]), m([e["maxMine"] for e in xs]), m([e["homeDist"] for e in xs]), m([e["fwd"] for e in xs]),
            100 * m([e["covered"] for e in xs]), 100 * m([1 if e["t"] < 50 else 0 for e in xs])))
    P("F. The death class decomposed: economic blowout deaths vs other deaths (pooled)")
    for name, gs in sets:
        d = [v for v in gs if v["cls"] == "lost death"]
        bl = [v for v in d if (v["incGap100"] is not None and v["incGap100"] >= 5) or v["goldE"] >= 2 * max(1, v["goldO"])]
        early = [v for v in d if v["len"] <= 100]
        rest = [v for v in d if v not in bl and v not in early]
        P("  %-6s deaths %d: economic blowout %d (giants in %d), early (by t100) %d, other %d (giants in %d; inc gap t100 %+.1f; their K rel %.1f ours %.1f; death turn median %s)" % (
            name, len(d), len(bl), sum(v["eGiantsAny"] for v in bl), len(early), len(rest), sum(v["eGiantsAny"] for v in rest), m([v["incGap100"] for v in rest]),
            m([len(v["theirKwaves"]) for v in rest]), m([len(v["ourKwaves"]) for v in rest]), sorted(v["len"] for v in rest)[len(rest) // 2] if rest else "-"))


if __name__ == "__main__":
    main()
