"""Strong players against us: v15/v16 Gold placement games (540) and the Legend top corpus (88 games).
Usage: python -B -I compare.py   (writes compare.txt beside it via stdout redirect)"""
import os
import pickle
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import BOSS_GAME, CLASSES, TS, load_arena, load_legend, mean, med  # noqa: E402

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "recs.pkl")


def load():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, "rb"))
    a, l = load_arena(), load_legend()
    pickle.dump((a, l), open(CACHE, "wb"))
    return a, l


def main():
    arena, legend = load()
    us = [r for r in arena if r["side"] == "us"]
    opp = [r for r in arena if r["side"] == "opp"]
    G = {
        "us all": us,
        "us vs 22+": [r for r in us if r["rating"] >= 22],
        "us vs <20": [r for r in us if r["rating"] < 20],
        "opp 22+": [r for r in opp if r["rating"] >= 22],
        "opp 22+ won": [r for r in opp if r["rating"] >= 22 and r["won_side"]],
        "opp 20-22": [r for r in opp if 20 <= r["rating"] < 22],
        "opp <20": [r for r in opp if r["rating"] < 20],
        "legend": legend,
        "legend won": [r for r in legend if r["won_side"]],
        "boss": [r for r in opp if r["gid"] == BOSS_GAME],
        "us vs boss": [r for r in us if r["gid"] == BOSS_GAME],
    }
    names = list(G)
    print("Groups (player-games):", ", ".join("%s %d" % (k, len(v)) for k, v in G.items()))
    s22 = G["opp 22+"]
    print("opp 22+: %d games, %d distinct opponents, our wins %d; by version %s; ratings %.2f-%.2f (median %.2f)" % (
        len(s22), len({r["oppAgent"] for r in s22}), sum(1 for r in s22 if not r["won_side"]), Counter(r["version"] for r in s22),
        min(r["rating"] for r in s22), max(r["rating"] for r in s22), med([r["rating"] for r in s22])))
    print("opp 22+ by opponent (games, our wins):", ", ".join("%s %d/%d" % (k, sum(1 for r in s22 if r["opp"] == k and not r["won_side"]), n)
                                                      for k, n in Counter(r["opp"] for r in s22).most_common()))

    def row(label, fn, agg=mean, fmt="%.1f"):
        vals = []
        for k in names:
            xs = [fn(r["f"]) for r in G[k]]
            xs = [x for x in xs if x is not None]
            a = agg(xs) if xs else None
            vals.append(fmt % a if a is not None and a == a else "-")
        print("%-34s " % label + " ".join("%11s" % v for v in vals))

    def frac(label, pred):
        vals = []
        for k in names:
            xs = [pred(r["f"]) for r in G[k]]
            vals.append("%.0f%%" % (100.0 * sum(1 for x in xs if x) / len(xs)) if xs else "-")
        print("%-34s " % label + " ".join("%11s" % v for v in vals))

    hdr = "%-34s " % "" + " ".join("%11s" % k[:11] for k in names)
    print("\n" + hdr)
    print("--- results")
    vals = []
    for k in names:
        xs = G[k]
        vals.append("%.0f%%" % (100.0 * sum(1 for r in xs if r["won_side"]) / len(xs)) if xs else "-")
    print("%-34s " % "won (this side)" + " ".join("%11s" % v for v in vals))
    frac("died", lambda f: f["died"])
    frac("killed the other queen", lambda f: f["killed"])
    row("game length (mean)", lambda f: f["turns"])
    frac("reached turn 250", lambda f: f["turns"] >= 250)
    print("--- opening")
    row("first mine turn (median)", lambda f: f["firstM"], med, "%.0f")
    row("first knight barracks (median)", lambda f: f["firstBK"], med, "%.0f")
    row("first tower turn (median)", lambda f: f["firstT"], med, "%.0f")
    row("second tower turn (median)", lambda f: f["tower2"], med, "%.0f")
    row("third tower turn (median)", lambda f: f["tower3"], med, "%.0f")
    row("second mine turn (median)", lambda f: f["mine2"], med, "%.0f")
    row("third mine turn (median)", lambda f: f["mine3"], med, "%.0f")
    frac("no tower by turn 50", lambda f: f["firstT"] is None or f["firstT"] >= 50)
    frac("barracks first", lambda f: f["opening"].startswith("BK"))
    frac("mine first", lambda f: f["opening"].startswith("M"))
    frac("tower first", lambda f: f["opening"].startswith("T"))
    for k in names:
        if k in ("us vs <20", "opp 22+ won", "legend won", "us vs boss"):
            continue
        print("   openings %-12s %s" % (k, ", ".join("%s %d" % x for x in Counter(r["f"]["opening"] for r in G[k]).most_common(5))))
    print("--- towers (count, mean HP per tower)")
    for t in TS:
        row("towers at t%d (mean)" % t, lambda f, t=t: f["T%d" % t])
    for t in TS:
        row("HP per tower t%d (mean)" % t, lambda f, t=t: f["thp%d" % t] if f["T%d" % t] else None, mean, "%.0f")
    for t in (50, 100, 150, 200):
        row("tower HP sum t%d (mean)" % t, lambda f, t=t: f["thpSum%d" % t], mean, "%.0f")
    row("towers built", lambda f: f["towersBuilt"])
    row("towers lost", lambda f: f["towersLost"])
    row("tower homeDist (mean)", lambda f: mean(f["towerHomeDist"]) if f["towerHomeDist"] else None, mean, "%.0f")
    print("--- mines and economy")
    for t in (25, 50, 75, 100, 150, 200):
        row("income at t%d (mean)" % t, lambda f, t=t: f["inc%d" % t])
    for t in (50, 100, 150, 200):
        row("mines at t%d (mean)" % t, lambda f, t=t: f["M%d" % t])
    row("max income (mean)", lambda f: f["maxIncome"])
    for t in (50, 100, 150, 200):
        row("gold earned by t%d (mean)" % t, lambda f, t=t: f["earned%d" % t], mean, "%.0f")
    row("gold earned per 100 turns", lambda f: f["earnedPer100"], mean, "%.0f")
    row("gold banked per turn (mean)", lambda f: f["bank"], mean, "%.0f")
    row("mines built", lambda f: f["minesBuilt"])
    row("mine upgrades (BUILD on own mine)", lambda f: f["upgrades"])
    row("mines lost (not rebuilt)", lambda f: f["minesLost"])
    row("mine homeDist (mean of mines)", lambda f: mean(f["mineHomeDist"]) if f["mineHomeDist"] else None, mean, "%.0f")
    row("mine fwd (mean of mines)", lambda f: mean(f["mineFwd"]) if f["mineFwd"] else None, mean, "%.3f")
    row("share of mines within 500 of home", lambda f: mean([1.0 if d < 500 else 0.0 for d in f["mineHomeDist"]]) if f["mineHomeDist"] else None, mean, "%.2f")
    row("mine maxMine (mean of mines)", lambda f: mean(f["mineMax"]) if f["mineMax"] else None, mean, "%.2f")
    row("mines built under own tower", lambda f: mean(f["mineCovered"]) if f["mineCovered"] else None, mean, "%.2f")
    row("last new structure turn (median)", lambda f: f["lastNewBuild"], med, "%.0f")
    print("--- barracks and army")
    row("knight barracks built", lambda f: f["bkBuilt"])
    row("first BK homeDist (median)", lambda f: f["bkFirstHome"], med, "%.0f")
    row("first BK fwd (median)", lambda f: f["bkFirstFwd"], med, "%.3f")
    for t in (50, 100, 150):
        row("barracks standing t%d" % t, lambda f, t=t: f["B%d" % t])
    row("first knight release (median)", lambda f: f["firstRel"], med, "%.0f")
    row("second knight release (median)", lambda f: f["rel2"], med, "%.0f")
    row("first release dist to queen (med)", lambda f: f["firstRelDist"], med, "%.0f")
    row("release dist to queen (mean)", lambda f: mean(f["relDist"]) if f["relDist"] else None, mean, "%.0f")
    row("knight releases", lambda f: f["kRel"])
    row("knight releases per 100 turns", lambda f: f["kRelPer100"])
    row("knight batches per 100 turns", lambda f: f["kBatchesPer100"])
    row("releases before t50", lambda f: f["kRel50"])
    row("releases before t100", lambda f: f["kRel100"])
    row("double releases (2 barracks at once)", lambda f: f["doubleRel"])
    row("gold left after release (mean)", lambda f: mean(f["relGoldLeft"]) if f["relGoldLeft"] else None, mean, "%.0f")
    row("own knights alive t100 (mean)", lambda f: f["oK100"])
    frac("trains giants", lambda f: f["gRel"] > 0)
    frac("trains archers", lambda f: f["aRel"] > 0)
    row("giant releases", lambda f: f["gRel"])
    print("--- their release's effect: HP the OTHER queen loses in 35 turns after the release (contact turns)")
    row("first release: damage to other queen", lambda f: f["firstRelDmg"])
    row("first release: contact turns", lambda f: f["firstRelCon"])
    row("all releases: damage per release", lambda f: mean(f["relDmg"]) if f["relDmg"] else None)
    row("first release: other side towers", lambda f: f["firstRelFoeTowers"])
    print("--- the queen's HP")
    row("HP lost to knights / game", lambda f: f["kd"])
    for i, a in enumerate((0, 50, 100, 150, 200)):
        row("  to knights t%d-%d" % (a, a + 49), lambda f, i=i: f["kdPhase"][i])
    row("HP lost to towers / game", lambda f: f["td"])
    row("contact turns / game (k250>0)", lambda f: f["contact"])
    row("contact share of turns", lambda f: f["contactShare"], mean, "%.3f")
    vals = []
    for k in names:
        c = sum(r["f"]["contact"] for r in G[k])
        d = sum(r["f"]["kdCon"] for r in G[k])
        vals.append("%.2f" % (d / float(c)) if c else "-")
    print("%-34s " % "HP per contact turn (pooled)" + " ".join("%11s" % v for v in vals))
    for i, a in enumerate((0, 50, 100, 150, 200)):
        row("  contact turns t%d-%d" % (a, a + 49), lambda f, i=i: f["conPhase"][i])
    for c in range(4):
        vals = []
        for k in names:
            tot = sum(r["f"]["contact"] for r in G[k])
            n = sum(r["f"]["conCov"].get(c, 0) for r in G[k])
            hp = sum(r["f"]["conCovHp"].get(c, 0) for r in G[k])
            vals.append("%.0f%%/%.2f" % (100.0 * n / tot, hp / float(n) if n else 0) if tot else "-")
        print("%-34s " % ("  contact under %d%s towers: share/HP" % (c, "+" if c == 3 else "")) + " ".join("%11s" % v for v in vals))
    print("--- where the queen stands (turns 50+)")
    row("queen fwd share (0 home, 1 enemy)", lambda f: f["qFwd"], mean, "%.3f")
    row("turns uncovered by own tower", lambda f: f["uncov50"], mean, "%.2f")
    row("turns under 2+ own towers", lambda f: f["cov2_50"], mean, "%.2f")
    row("MOVE away from towers (share)", lambda f: f["movesAway"], mean, "%.3f")
    print("--- the queen's turns (share of all turns)")
    for c in CLASSES:
        row("  " + c, lambda f, c=c: f["cls"][c], mean, "%.3f")
    print("--- the queen's turns, turns 0-49")
    for c in CLASSES:
        row("  " + c, lambda f, c=c: f["cls0"][c] if f["cls0"] else None, mean, "%.3f")
    print("--- the queen's turns, turns 50+")
    for c in CLASSES:
        row("  " + c, lambda f, c=c: f["cls50"][c] if f["cls50"] else None, mean, "%.3f")
    row("tower top-ups / game", lambda f: f["topups"])
    print("--- meeting the OTHER side's first knight release (35 turns after it)")
    row("other side's first release (median)", lambda f: f["fwT0"], med, "%.0f")
    row("own towers when it is released", lambda f: f["fwTowersAtRel"] if f["fwT0"] is not None else None)
    row("own towers at first contact", lambda f: f["fwTowersAtCon"] if f["fwT0"] is not None else None)
    row("own tower HP sum at first contact", lambda f: f["fwTowerHpAtCon"] if f["fwT0"] is not None else None, mean, "%.0f")
    row("first contact turn (median)", lambda f: f["fwConT"] if f["fwT0"] is not None else None, med, "%.0f")
    row("HP lost to it (contact turns)", lambda f: f["fwDmg"] if f["fwT0"] is not None else None)
    row("contact turns in window", lambda f: f["fwCon"] if f["fwT0"] is not None else None)
    row("towers covering her on contact", lambda f: f["fwCovAtCon"] if f["fwT0"] is not None else None, mean, "%.2f")
    row("own releases before it", lambda f: f["fwOwnRelBefore"] if f["fwT0"] is not None else None)
    for c in CLASSES:
        row("  window: " + c, lambda f, c=c: f["fwCls"][c] / float(f["fwWinLen"]) if f["fwT0"] is not None and f["fwWinLen"] else None, mean, "%.3f")


if __name__ == "__main__":
    main()
