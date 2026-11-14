"""What the queens do in the 25-turn window where the losing gap opens, by class and band; the gap-opening turn by band;
deaths under all phases' deficits halved. v16 and v15 Gold placements.
Usage (from the worktree root): python -B -I <this>/window.py
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import losses as L  # noqa: E402
import deep as D  # noqa: E402
import econ as E  # noqa: E402


def main():
    data = {n: L.load(n) for n in ("v16", "v15")}
    for n in data:
        for v in data[n][0]:
            D.enrich(v)
    P = print
    for name in ("v16", "v15"):
        gs = data[name][0]
        P("== %s" % name)
        P("A. Command mix in the worst-drop window (ours | the enemy queen's)")
        for k in ("lost race", "lost death", "won race"):
            g = [v for v in gs if v["cls"] == k and v["worstAt"] is not None]
            co, ce = Counter(), Counter()
            for v in g:
                for t in range(v["worstAt"], v["worstAt"] + 25):
                    if t in v["at"]:
                        co[E.kind_of(v["at"][t])] += 1
                    if t in v["th"]:
                        ce[E.kind_of(v["th"][t])] += 1
            no, ne = sum(co.values()), sum(ce.values())
            P("  %-10s ours: %s" % (k, ", ".join("%s %.0f%%" % (a, 100.0 * b / no) for a, b in co.most_common(6))))
            P("  %-10s them: %s" % ("", ", ".join("%s %.0f%%" % (a, 100.0 * b / ne) for a, b in ce.most_common(6))))
        P("B. Gap-opening turn (last turn after which our HP stays below theirs) by band: median and share before t50")
        for k in ("lost race", "lost death"):
            for b, _, _ in L.BANDS:
                g = [v for v in gs if v["cls"] == k and L.band(v["rating"]) == b and v["tOpen"] is not None]
                if not g:
                    continue
                ts = sorted(v["tOpen"] for v in g)
                P("  %-10s %-6s n=%2d median %3d, before t50 %d, 50-149 %d, 150+ %d" % (k, b, len(g), ts[len(ts) // 2], sum(1 for t in ts if t < 50),
                                                                                      sum(1 for t in ts if 50 <= t < 150), sum(1 for t in ts if t >= 150)))
        P("C. Deaths with every phase's positive deficit halved: survive / survive and ahead at the death turn")
        d = [v for v in gs if v["cls"] == "lost death"]
        sv = ah = 0
        for v in d:
            red = sum(max(0, x) for x in v["deficit"]) / 2.0
            hp = v["rs"][-1]["hpAfter"] + red
            if hp > 0:
                sv += 1
                if hp > v["ts"][-1]["hpAfter"]:
                    ah += 1
        P("  deaths %d: survive %d, ahead %d" % (len(d), sv, ah))
        P("D. State at the gap-opening turn itself (ours | theirs) for lost races and deaths")
        for k in ("lost race", "lost death"):
            g = [v for v in gs if v["cls"] == k and v["tOpen"] is not None and v["tOpen"] in v["at"] and v["tOpen"] in v["th"]]
            a = [v["at"][v["tOpen"]] for v in g]
            e = [v["th"][v["tOpen"]] for v in g]
            P("  %-10s n=%d: T %.2f|%.2f towersCov %.2f|%.2f qCov %.2f|%.2f k250 %.2f|%.2f k500 %.2f|%.2f enemy giants on board %.2f; income %.2f|%.2f; HP %.1f|%.1f; walking %.0f%%" % (
                k, len(g), L.mean([r["T"] for r in a]), L.mean([r["T"] for r in e]), L.mean([r["towersCov"] for r in a]), L.mean([r["towersCov"] for r in e]),
                L.mean([r["qCov"] for r in a]), L.mean([r["qCov"] for r in e]), L.mean([r["k250"] for r in a]), L.mean([r["k250"] for r in e]),
                L.mean([r["k500"] for r in a]), L.mean([r["k500"] for r in e]), L.mean([r["eGiants"] for r in a]), L.mean([r["income"] for r in a]),
                L.mean([r["income"] for r in e]), L.mean([r["hp"] for r in a]), L.mean([r["hp"] for r in e]), 100 * L.mean([1 if L.walking(r) else 0 for r in a])))


if __name__ == "__main__":
    main()
