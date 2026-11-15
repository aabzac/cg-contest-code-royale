"""Tasks 2 and 6: lost races decided after turn 50 (late bleed), and the last 50 turns (races trailed / led at turn 200)."""
import math
import os
import sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L
from deaths import cmd_kind

m = L.mean
PH = ((0, 50), (50, 100), (100, 150), (150, 200), (200, 250))


def enrich(v):
    at, th = v["at"], v["th"]
    gap = [(r["t"], r["hpAfter"] - th[r["t"]]["hpAfter"]) for r in v["rs"] if r["t"] in th]
    v["gap"] = dict(gap)
    t_open = None
    for t, g in reversed(gap):
        if g >= 0:
            break
        t_open = t
    v["tOpen"] = t_open
    v["okd"] = [sum(r["kd"] for r in v["rs"] if a <= r["t"] < b) for a, b in PH]
    v["otd"] = [sum(r["td"] for r in v["rs"] if a <= r["t"] < b) for a, b in PH]
    v["ekd"] = [sum(r["kd"] for r in v["ts"] if a <= r["t"] < b) for a, b in PH]
    v["etd"] = [sum(r["td"] for r in v["ts"] if a <= r["t"] < b) for a, b in PH]
    v["giants"] = any(r["eGiants"] > 0 for r in v["rs"])
    v["gap50"] = v["gap"].get(49)
    v["gap100"] = v["gap"].get(99)
    v["gap200"] = v["gap"].get(199)
    v["margin"] = v["final"]


def late_stats(lab, g):
    P = print
    if not g:
        P("  %-28s n=0" % lab)
        return
    P("  %-28s n=%2d | margin mean %+.1f (median %+d) | opp rating %.2f | start HP %.1f | giants in %d | gap at t50 %+.1f, t100 %+.1f, t200 %+.1f" % (
        lab, len(g), m([v["margin"] for v in g]), sorted(v["margin"] for v in g)[len(g) // 2], m([v["rating"] for v in g]), m([v["start"] for v in g]), sum(v["giants"] for v in g),
        m([v["gap50"] for v in g]), m([v["gap100"] for v in g]), m([v["gap200"] for v in g])))
    P("      our HP to knights by phase 0-49/50-99/100-149/150-199/200-249: " + " / ".join("%.1f" % m([v["okd"][i] for v in g]) for i in range(5)) + "  (towers: " + " / ".join("%.1f" % m([v["otd"][i] for v in g]) for i in range(5)) + ")")
    P("      their HP to our knights:                                        " + " / ".join("%.1f" % m([v["ekd"][i] for v in g]) for i in range(5)) + "  (towers: " + " / ".join("%.1f" % m([v["etd"][i] for v in g]) for i in range(5)) + ")")
    for a, b in PH[1:]:
        rows = [r for v in g for r in v["rs"] if a <= r["t"] < b]
        con = [r for r in rows if r["k250"] > 0]
        if not con:
            continue
        ng = float(len(g))
        cov = Counter(min(3, r["towersCov"]) for r in con)
        kdc = defaultdict(int)
        for r in con:
            kdc[min(3, r["towersCov"])] += r["kd"]
        kdcmd = defaultdict(int)
        ncmd = Counter()
        for r in con:
            kdcmd[cmd_kind(r)] += r["kd"]
            ncmd[cmd_kind(r)] += 1
        P("      t%3d-%3d: contact turns %.1f a game, HP/contact turn %.3f; own towers %.2f (HP sum %.0f, below 700: %.2f, min tower HP %.0f); cover on contact 0/1/2/3+: %s; HP by cover: %s" % (
            a, b - 1, len(con) / ng, sum(r["kd"] for r in con) / float(len(con)), m([r["T"] for r in con]), m([r["thpSum"] for r in con]), m([r["towersLow"] for r in con]), m([r["minTHp"] for r in con if r["minTHp"] >= 0]),
            "/".join("%.0f%%" % (100.0 * cov[k] / len(con)) for k in range(4)), "/".join("%.1f" % (kdc[k] / ng) for k in range(4))))
        P("                contact turns by command (HP/turn): " + ", ".join("%s %.1f (%.2f)" % (k, x / ng, kdcmd[k] / float(x)) for k, x in ncmd.most_common(7)))
        allc = Counter(cmd_kind(r) for r in rows)
        P("                all turns a game: " + ", ".join("%s %.1f" % (k, x / ng) for k, x in allc.most_common(9)) + " | enemy knights alive %.1f, k250 on contact %.1f, their knight batches %.1f, ours %.1f, income %.2f vs %.2f" % (
            m([r["eKnights"] for r in rows]), m([r["k250"] for r in con]),
            sum(w["barracks"] for v in g for w in v["waves"] if w["us"] == 0 and w["type"] == "K" and a <= w["t"] < b) / ng,
            sum(w["barracks"] for v in g for w in v["waves"] if w["us"] == 1 and w["type"] == "K" and a <= w["t"] < b) / ng,
            m([r["income"] for r in rows]), m([r["income"] for v in g for r in v["ts"] if a <= r["t"] < b])))


def main():
    P = print
    for n in ("v17", "v16"):
        gs = L.load(n)
        for v in gs:
            enrich(v)
        P("=" * 110)
        lr = [v for v in gs if v["cls"] == "lost race"]
        wr = [v for v in gs if v["cls"] == "won race"]
        early = [v for v in lr if v["tOpen"] is not None and v["tOpen"] < 50]
        late = [v for v in lr if v not in early]
        P("%s: lost races %d: the losing gap opens before turn 50 (and never closes) in %d, at turn 50 or later in %d; won races %d" % (n, len(lr), len(early), len(late), len(wr)))
        P("  late ones by the turn the gap opens: " + ", ".join("%s %d" % (lab, sum(1 for v in late if v["tOpen"] is not None and a <= v["tOpen"] < b)) for lab, a, b in (("50-99", 50, 100), ("100-149", 100, 150), ("150-199", 150, 200), ("200-249", 200, 250))) +
          "; equal score (margin 0) %d" % sum(1 for v in late if v["tOpen"] is None))
        P("  margins of late lost races: <=5: %d, <=10: %d, <=20: %d, >20: %d | of early: <=5: %d, <=10: %d, >10: %d" % (
            sum(1 for v in late if v["margin"] >= -5), sum(1 for v in late if v["margin"] >= -10), sum(1 for v in late if v["margin"] >= -20), sum(1 for v in late if v["margin"] < -20),
            sum(1 for v in early if v["margin"] >= -5), sum(1 for v in early if v["margin"] >= -10), sum(1 for v in early if v["margin"] < -10)))
        late_stats("lost races, late bleed", late)
        late_stats("lost races, early", early)
        late_stats("won races (control)", wr)
        # the late bleed: our deficit from turn 50 on: own loss vs their loss
        for lab, g in (("late", late), ("early", early), ("won", wr)):
            if g:
                P("  %-6s from turn 50: we lose %.1f (95%% %.1f..%.1f), they lose %.1f; before 50: we %.1f, they %.1f" % (
                    lab, m([sum(v["okd"][1:]) + sum(v["otd"][1:]) for v in g]), *L.boot_ci([sum(v["okd"][1:]) + sum(v["otd"][1:]) for v in g]),
                    m([sum(v["ekd"][1:]) + sum(v["etd"][1:]) for v in g]), m([v["okd"][0] + v["otd"][0] for v in g]), m([v["ekd"][0] + v["etd"][0] for v in g])))
        # top-ups in late bleed
        # ---- last 50 turns
        P("-" * 110)
        P("%s, last 50 turns: games alive at turn 200 (both queens)" % n)
        al = [v for v in gs if 199 in v["gap"] and not v.get("removed")]
        tr = [v for v in al if v["gap200"] < 0]
        ld = [v for v in al if v["gap200"] > 0]
        eq = [v for v in al if v["gap200"] == 0]
        P("  alive at 200: %d; we trail %d, lead %d, level %d" % (len(al), len(tr), len(ld), len(eq)))
        for lab, g in (("trail at 200", tr), ("lead at 200", ld), ("level at 200", eq)):
            if not g:
                continue
            c = Counter(v["cls"] for v in g)
            P("  %-13s n=%3d: won %d (%.0f%%) | %s | gap at 200 mean %+.1f (median %+d) | final margin mean %+.1f" % (
                lab, len(g), sum(v["won"] for v in g), 100.0 * sum(v["won"] for v in g) / len(g), dict(c), m([v["gap200"] for v in g]), sorted(v["gap200"] for v in g)[len(g) // 2], m([v["margin"] for v in g])))
            rows = [r for v in g for r in v["rs"] if r["t"] >= 200]
            ng = float(len(g))
            allc = Counter(cmd_kind(r) for r in rows)
            P("      our turns 200-249 a game: " + ", ".join("%s %.1f" % (k, x / ng) for k, x in allc.most_common(9)))
            P("      we lose %.1f HP (knights %.1f, towers %.1f), they lose %.1f (our knights %.1f, our towers %.1f); our knight batches %.2f, theirs %.2f; our gold at 200 %.0f, at the end %.0f; income at 200 %.2f vs %.2f; our barracks at 200 %.2f, towers %.2f" % (
                m([v["okd"][4] + v["otd"][4] for v in g]), m([v["okd"][4] for v in g]), m([v["otd"][4] for v in g]), m([v["ekd"][4] + v["etd"][4] for v in g]), m([v["ekd"][4] for v in g]), m([v["etd"][4] for v in g]),
                sum(w["barracks"] for v in g for w in v["waves"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= 200) / ng, sum(w["barracks"] for v in g for w in v["waves"] if w["us"] == 0 and w["type"] == "K" and w["t"] >= 200) / ng,
                m([v["at"][200]["gold"] for v in g if 200 in v["at"]]), m([v["rs"][-1]["gold"] for v in g]), m([v["at"][200]["income"] for v in g if 200 in v["at"]]), m([v["th"][200]["income"] for v in g if 200 in v["th"]]),
                m([v["at"][200]["B"] for v in g if 200 in v["at"]]), m([v["at"][200]["T"] for v in g if 200 in v["at"]])))
        # trailing by small margins
        P("  trail at 200 by 1-5: %d (won %d), 6-10: %d (won %d), 11-20: %d (won %d), >20: %d (won %d)" % tuple(
            x for lo, hi in ((1, 5), (6, 10), (11, 20), (21, 999)) for x in (sum(1 for v in tr if lo <= -v["gap200"] <= hi), sum(1 for v in tr if lo <= -v["gap200"] <= hi and v["won"]))))
        P("  lead at 200 by 1-5: %d (lost %d), 6-10: %d (lost %d), 11-20: %d (lost %d), >20: %d (lost %d)" % tuple(
            x for lo, hi in ((1, 5), (6, 10), (11, 20), (21, 999)) for x in (sum(1 for v in ld if lo <= v["gap200"] <= hi), sum(1 for v in ld if lo <= v["gap200"] <= hi and not v["won"]))))
        lost_lead = [v for v in ld if not v["won"]]
        P("  led at 200 and lost: %d (deaths %d, races %d); giants in %d; in them we lose %.1f HP on 200-249 (knights %.1f), they lose %.1f; gap at 200 %+.1f; our T at 200 %.2f, cover>=1 on contact turns %.0f%%" % (
            len(lost_lead), sum(v["cls"] == "lost death" for v in lost_lead), sum(v["cls"] == "lost race" for v in lost_lead), sum(v["giants"] for v in lost_lead),
            m([v["okd"][4] + v["otd"][4] for v in lost_lead]), m([v["okd"][4] for v in lost_lead]), m([v["ekd"][4] + v["etd"][4] for v in lost_lead]), m([v["gap200"] for v in lost_lead]),
            m([v["at"][200]["T"] for v in lost_lead]), 100.0 * m([1 if r["towersCov"] >= 1 else 0 for v in lost_lead for r in v["rs"] if r["t"] >= 200 and r["k250"] > 0])))
        for v in lost_lead:
            P("      %d %s gap200 %+d final %+d giants %d opp %s r=%.1f T200 %d lost200+ %d dealt200+ %d" % (v["gid"], v["cls"], v["gap200"], v["margin"], v["giants"], v["opp"][:14], v["rating"], v["at"][200]["T"], v["okd"][4] + v["otd"][4], v["ekd"][4] + v["etd"][4]))
        won_trail = [v for v in tr if v["won"]]
        P("  trailed at 200 and won: %d (kills %d, races %d)" % (len(won_trail), sum(v["cls"] == "won kill" for v in won_trail), sum(v["cls"] == "won race" for v in won_trail)))
        # what would offence buy: in trailed races lost by <=10: unspent gold at 200 and after
        cl = [v for v in tr if not v["won"] and v["cls"] == "lost race" and v["margin"] >= -10]
        P("  trailed at 200, lost the race by <=10: %d; our gold at 200 %.0f, max gold on 200-249 %.0f, knight batches on 200-249 ours %.2f; barracks %.2f; HP dealt on 200-249 %.1f; turns of our knights within 250 of their queen: n/a" % (
            len(cl), m([v["at"][200]["gold"] for v in cl]), m([max(r["gold"] for r in v["rs"] if r["t"] >= 200) for v in cl]),
            sum(w["barracks"] for v in cl for w in v["waves"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= 200) / max(1.0, float(len(cl))), m([v["at"][200]["B"] for v in cl]), m([v["ekd"][4] + v["etd"][4] for v in cl])))


if __name__ == "__main__":
    main()
