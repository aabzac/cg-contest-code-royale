"""Sizes of the openings in flips of 270 (v17's Gold games), by simple counterfactuals on the recorded games:
  a lost race flips when the HP saved (or dealt) exceeds the margin (equal score: seat 0 wins);
  a death flips when the HP saved, at the death window's loss rate (the last 15 turns), carries her past turn 249 with
  more HP than the enemy queen has at our death (crude: the enemy's later losses ignored, so a lower bound on that side).
Also the price of a late HP (logit, pooled v16+v17)."""
import math
import os
import sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L
from deaths import cmd_kind
import races as R
import upkeep as U

m = L.mean
FLIP = 0.059


def saved_defence(v, f=0.53):
    """HP saved if the defence-walk turns under contact from turn 50 cost what kiting costs at the same cover (0.87 / 1.85)."""
    return f * sum(r["kd"] for r in v["rs"] if r["t"] >= 50 and r["k250"] > 0 and cmd_kind(r) in ("walkNewT", "newT"))


def saved_defence_g(v, f=0.53):
    return f * sum(r["kd"] for r in v["rs"] if r["t"] >= 50 and r["k250"] > 0 and r["eGiants"] > 0 and cmd_kind(r) in ("walkNewT", "newT"))


def saved_errand(v):
    """Excess HP of contact episodes from turn 50 that start on a mine errand or a ladder walk over the mean episode at the towers
    in the same state (T>=3 no giant 0.58, T<=2 no giant 2.32, giant 6.62; never negative)."""
    s = 0.0
    for ep in U.episodes(v):
        t0 = ep["t0"]
        before = [v["at"][t] for t in range(t0 - 3, t0 + 1) if t in v["at"]]
        errand = any(cmd_kind(r) in ("walkMine", "mine") for r in before)
        ladder = any(cmd_kind(r) in ("walkNewT", "newT") and r["k250"] == 0 for r in before)
        if not (errand or ladder):
            continue
        r0 = v["at"][t0]
        base = 6.62 if r0["eGiants"] > 0 else 2.32 if r0["T"] <= 2 else 0.58
        s += max(0.0, ep["kd"] - base)
    return s


def flips(gs, saved, label):
    lr = [v for v in gs if v["cls"] == "lost race"]
    de = [v for v in gs if v["cls"] == "lost death"]
    fr = 0
    for v in lr:
        s = saved(v)
        d = -v["margin"]
        if s > d or (s >= d and v["seat"] == 0 and s > 0):
            fr += 1
    fd = 0
    for v in de:
        s = saved(v)
        if s <= 0:
            continue
        D = v["last"]
        rate = max(0.2, sum(r["kd"] for r in v["rs"] if r["t"] > D - 15) / 15.0)
        extra = s / rate
        ehp = v["th"][D]["hpAfter"] if D in v["th"] else 0
        if D + extra >= 249 and (s - (249 - D) * rate) > ehp:
            fd += 1
    tot = m([saved(v) for v in gs])
    lo, hi = L.boot_ci([saved(v) for v in gs])
    print("  %-58s HP saved a game %.2f (95%% %.2f..%.2f); in lost races %.2f, in deaths %.2f; flips: lost races %d of %d, deaths %d of %d (crude) -> %d flips = %.2f points" % (
        label, tot, lo, hi, m([saved(v) for v in lr]), m([saved(v) for v in de]), fr, len(lr), fd, len(de), fr + fd, (fr + fd) * FLIP))


def main():
    P = print
    data = {n: L.load(n) for n in ("v17", "v16")}
    for n in data:
        for v in data[n]:
            R.enrich(v)
    for n in ("v17", "v16"):
        gs = data[n]
        P("=" * 110)
        P(n)
        flips(gs, saved_defence, "defence walk under contact from 50 -> kiting cost (x0.53)")
        flips(gs, saved_defence_g, "  ... only with a giant on the board")
        flips(gs, lambda v: saved_defence(v, 1.0), "defence walk under contact from 50 -> free (upper bound)")
        flips(gs, saved_errand, "errand / ladder-walk episodes -> the towers' episode cost")
        flips(gs, lambda v: sum(r["kd"] for r in v["rs"] if r["t"] >= 50 and r["T"] <= 2) * 0.5, "half of the HP on <=2-tower turns from 50")
        flips(gs, lambda v: sum(r["kd"] for r in v["rs"] if r["t"] >= 50 and r["eGiants"] > 0) * 0.5, "half of the HP lost with a giant on the board")
        flips(gs, lambda v: sum(r["kd"] for r in v["rs"] if r["t"] >= 150) * 0.25, "a quarter of the HP lost from turn 150")
        flips(gs, lambda v: sum(r["kd"] for r in v["rs"] if 50 <= r["t"] < 150) * 0.25, "a quarter of the HP lost on turns 50-149")
        flips(gs, lambda v: sum(r["kd"] for r in v["rs"] if r["t"] < 50) * 0.25, "a quarter of the HP lost before turn 50 (reference)")
        # the end-game release: lost races with >= 80 gold left at the end
        lr = [v for v in gs if v["cls"] == "lost race"]
        g80 = [v for v in lr if v["rs"][-1]["gold"] >= 80]
        P("  lost races with >= 80 gold at the end: %d of %d; their margins: %s" % (len(g80), len(lr), dict(sorted(Counter(-v["margin"] for v in g80).items()))))
        # a batch released by turn ~225 dealt (35-turn window): distribution over our releases on t200-229 in races
        ow = [w["damage"] for v in gs for w in v["waves"] if w["us"] == 1 and w["type"] == "K" and 200 <= w["t"] < 228]
        h = Counter(min(8, d) for d in ow)
        P("  our knight releases on t200-227 (n=%d): HP dealt mean %.2f; distribution (8 = 8+): %s" % (len(ow), m(ow), dict(sorted(h.items()))))
        exp = 0.0
        for v in g80:
            d = -v["margin"]
            need = d if v["seat"] == 0 and d > 0 else d + 1
            exp += sum(1 for x in ow if x >= need) / float(len(ow))
        P("  expected flips if each got one more release with that distribution: %.1f of %d (%.2f points)" % (exp, len(g80), exp * FLIP))
        # which of them could have released earlier: gold >= 80 with an idle barracks at turn 225?
        ok = [v for v in g80 if 225 in v["at"] and v["at"][225]["gold"] >= 80]
        P("    of them, gold >= 80 already at turn 225: %d; at turn 215: %d" % (len(ok), sum(1 for v in g80 if 215 in v["at"] and v["at"][215]["gold"] >= 80)))
        # won races / all: no loss side
    # price of a late HP
    P("=" * 110)
    pooled = data["v17"] + data["v16"]
    X, y = [], []
    for v in pooled:
        if v.get("removed"):
            continue
        X.append([1.0, v["rating"] - 21.0, v["okd"][0] / 10.0, sum(v["okd"][1:3]) / 10.0, sum(v["okd"][3:]) / 10.0, 1.0 if v["giants"] else 0.0])
        y.append(1 if v["won"] else 0)
    b, se = L.logit_fit(X, y)
    P("pooled v16+v17 (n=%d): logit win ~ rating %+.3f (%.3f) + our HP to knights /10 on 0-49 %+.2f (%.2f), 50-149 %+.2f (%.2f), 150-249 %+.2f (%.2f), giants %+.2f (%.2f)" % (
        len(y), b[1], se[1], b[2], se[2], b[3], se[3], b[4], se[4], b[5], se[5]))
    P("  (the late HP is partly the outcome itself: a death is all the HP; races only below)")
    Xr, yr = [], []
    for v in pooled:
        if v["how"] != "race":
            continue
        Xr.append([1.0, v["rating"] - 21.0, v["okd"][0] / 10.0, sum(v["okd"][1:3]) / 10.0, sum(v["okd"][3:]) / 10.0])
        yr.append(1 if v["won"] else 0)
    b, se = L.logit_fit(Xr, yr)
    P("races only (n=%d): rating %+.3f (%.3f), 0-49 %+.2f (%.2f), 50-149 %+.2f (%.2f), 150-249 %+.2f (%.2f) per 10 HP" % (len(yr), b[1], se[1], b[2], se[2], b[3], se[3], b[4], se[4]))


if __name__ == "__main__":
    main()
