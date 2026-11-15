"""Task 5: tower upkeep (top-ups, dead top-ups, towers that melt while she pumps another), errands (mines after turn 50)
and contact episodes that start during an errand; stranded gold / income 0. Arena v17, v16 and local folders."""
import math
import os
import sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L
from deaths import cmd_kind

m = L.mean
PH = ((50, 100), (100, 150), (150, 200), (200, 250))


def episodes(v):
    """Contact episodes from turn 50: maximal runs of turns with k250 > 0 (gaps of 1 turn joined)."""
    out = []
    cur = None
    gap = 0
    for r in v["rs"]:
        if r["t"] < 50:
            continue
        if r["k250"] > 0:
            if cur is None:
                cur = {"t0": r["t"], "kd": 0, "n": 0}
            cur["kd"] += r["kd"]
            cur["n"] += 1
            cur["t1"] = r["t"]
            gap = 0
        elif cur is not None:
            gap += 1
            if gap > 1:
                out.append(cur)
                cur = None
    if cur is not None:
        out.append(cur)
    return out


def run(name, gs, arena=True):
    P = print
    n = float(len(gs))
    P("=" * 110)
    P("%s: %d games" % (name, len(gs)))
    # (a) top-ups
    for a, b in ((0, 50),) + PH:
        rows = [r for v in gs for r in v["rs"] if a <= r["t"] < b]
        c = Counter(cmd_kind(r) for r in rows)
        dead_cov = sum(1 for r in rows if cmd_kind(r) == "deadTop" and r["covFreeGold"] > 0 and r["income"] < 3)
        dead_k = sum(1 for r in rows if cmd_kind(r) == "deadTop" and r["k500"] > 0)
        dead_low = sum(1 for r in rows if cmd_kind(r) == "deadTop" and r["towersLow"] > 0)
        P("  t%3d-%3d a game: top-ups <700: %.1f, top-ups >=700 (dead): %.1f [with another own tower <700: %.1f; with income <3 and a free gold site under cover: %.1f; with a knight within 500: %.1f], walk to tower %.1f, mine errand walk %.1f, mine builds %.1f, new tower walk+build %.1f, moves %.1f | towers %.2f, HP sum %.0f, towers <700: %.2f" % (
            a, b - 1, c["topup"] / n, c["deadTop"] / n, dead_low / n, dead_cov / n, dead_k / n, c["walkT"] / n, c["walkMine"] / n, c["mine"] / n, (c["walkNewT"] + c["newT"]) / n, c["move"] / n,
            m([r["T"] for r in rows]), m([r["thpSum"] for r in rows]), m([r["towersLow"] for r in rows])))
    tot_dead = sum(1 for v in gs for r in v["rs"] if cmd_kind(r) == "deadTop")
    tot_top = sum(1 for v in gs for r in v["rs"] if cmd_kind(r) == "topup")
    P("  whole game: top-ups <700 %.1f, dead top-ups %.1f a game (%.0f%% of all top-up turns; %.0f%% of all turns)" % (tot_top / n, tot_dead / n, 100.0 * tot_dead / (tot_dead + tot_top), 100.0 * tot_dead / sum(v["len"] for v in gs)))
    # (b) melts
    melts = [(v, e) for v in gs for e in v["events"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "melt"]
    pump_other = dead_other = moving = 0
    for v, e in melts:
        rows = [v["at"][t] for t in range(e["t"] - 10, e["t"]) if t in v["at"]]
        if any(r["cmd"] == "B" and r["what"] == "TOWER" and r["touch"] == r["site"] and r["targetKind"] == "T" and r["site"] != e["site"] for r in rows):
            pump_other += 1
        if any(cmd_kind(r) == "deadTop" and r["site"] != e["site"] for r in rows):
            dead_other += 1
        if sum(1 for r in rows if r["k250"] > 0) >= 5:
            moving += 1
    P("  towers melted: %.2f a game (%d events in %d games); in the 10 turns before the melt she topped up ANOTHER tower in %d (%.0f%%), a dead top-up (>=700) of another in %d (%.0f%%); in contact for >=5 of those 10 turns in %d; her distance at the melt median %d; melted tower under another's cover %.0f%%" % (
        len(melts) / n, len(melts), len(set(v["gid"] for v, e in melts)), pump_other, 100.0 * pump_other / max(1, len(melts)), dead_other, 100.0 * dead_other / max(1, len(melts)), moving,
        sorted(e["ownQueenDist"] for v, e in melts)[len(melts) // 2] if melts else -1, 100.0 * m([e["covered"] for v, e in melts]) if melts else 0))
    P("    melts by phase: " + ", ".join("%d-%d: %d" % (a, b - 1, sum(1 for v, e in melts if a <= e["t"] < b)) for a, b in ((0, 50),) + PH))
    # (d) errands
    mb = [e for v in gs for e in v["events"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "MINE" and e["t"] >= 50]
    P("  mines built from turn 50: %.2f a game (free site %.2f, upgrade/over-own %.2f); covered by an own tower %.0f%%; enemy knights within 500 of her at the build %.2f" % (
        len(mb) / n, sum(1 for e in mb if e["cause"] == "free") / n, sum(1 for e in mb if e["cause"] != "free") / n, 100.0 * m([e["covered"] for e in mb]), m([e["k500"] for e in mb])))
    ep_err, ep_other = [], []
    ep_by = defaultdict(list)
    for v in gs:
        for ep in episodes(v):
            t0 = ep["t0"]
            before = [v["at"][t] for t in range(t0 - 3, t0 + 1) if t in v["at"]]
            errand = any(cmd_kind(r) in ("walkMine", "mine") for r in before)
            ladder = any(cmd_kind(r) in ("walkNewT", "newT") and r["k250"] == 0 for r in before)
            T = v["at"][t0]["T"]
            cov = v["at"][t0]["towersCov"]
            key = "errand (mine)" if errand else "ladder walk (new tower)" if ladder else "at the towers / other"
            ep_by[key].append((ep["kd"], ep["n"], T, cov, v["at"][t0]["eGiants"] > 0))
    P("  contact episodes from turn 50 (runs of turns with a knight within 250) by what she was doing in the 3 turns before the start:")
    for k in ("errand (mine)", "ladder walk (new tower)", "at the towers / other"):
        x = ep_by[k]
        if not x:
            continue
        lo, hi = L.boot_ci([e[0] for e in x])
        P("    %-26s %.2f a game; HP an episode %.2f (95%% %.2f..%.2f), turns %.1f, own towers %.2f, covering her at the start %.2f; HP a game %.2f" % (
            k, len(x) / n, m([e[0] for e in x]), lo, hi, m([e[1] for e in x]), m([e[2] for e in x]), m([e[3] for e in x]), sum(e[0] for e in x) / n))
        for lab, f in (("T>=3, no giant", lambda e: e[2] >= 3 and not e[4]), ("T<=2, no giant", lambda e: e[2] <= 2 and not e[4]), ("giant on board", lambda e: e[4])):
            y = [e for e in x if f(e)]
            if y:
                P("        %-16s n=%4d HP an episode %.2f (SE %.2f), cover at start %.2f" % (lab, len(y), m([e[0] for e in y]), L.se([e[0] for e in y]), m([e[3] for e in y])))
    # (f) income 0 and stranded gold
    z_turns = Counter()
    strand = Counter()
    long0 = []
    for v in gs:
        run0 = best = 0
        zt = st = 0
        for r in v["rs"]:
            if r["t"] < 50:
                continue
            if r["income"] == 0:
                run0 += 1
                zt += 1
                best = max(best, run0)
            else:
                run0 = 0
            need = 80 * max(1, r["B"])
            if r["B"] >= 1 and r["gold"] < need and r["income"] <= 1:
                st += 1
        v["zero"] = zt
        v["long0"] = best
        v["strand"] = st
    P("  income 0 from turn 50: %.1f turns a game; longest run of income 0 >= 40 turns in %d games (%.0f%%), >= 80 in %d; gold below a release (80 x barracks) with income <= 1: %.1f turns a game" % (
        m([v["zero"] for v in gs]), sum(1 for v in gs if v["long0"] >= 40), 100.0 * sum(1 for v in gs if v["long0"] >= 40) / n, sum(1 for v in gs if v["long0"] >= 80), m([v["strand"] for v in gs])))
    for lab, g in (("income-0 run >= 40", [v for v in gs if v["long0"] >= 40]), ("shorter", [v for v in gs if v["long0"] < 40])):
        c = Counter(v["cls"] for v in g)
        P("    %-20s n=%3d wins %.0f%%, deaths %d, lost races %d" % (lab, len(g), 100.0 * m([1 if v["won"] else 0 for v in g]), c["lost death"], c["lost race"]) + (" | opp rating %.2f" % m([v["rating"] for v in g]) if arena else ""))
    if arena:
        X = [[1.0, v["rating"] - 21.0, 1.0 if v["long0"] >= 40 else 0.0] for v in gs]
        y = [1 if v["won"] else 0 for v in gs]
        b, se = L.logit_fit(X, y)
        P("    logit win ~ rating + (income-0 run >= 40): %+.2f (SE %.2f)" % (b[2], se[2]))
        X = [[1.0, v["rating"] - 21.0, 1.0 if v["long0"] >= 40 else 0.0, 1.0 if any(r["eGiants"] > 0 for r in v["rs"]) else 0.0] for v in gs]
        b, se = L.logit_fit(X, y)
        P("    ... + giants: income-0 %+.2f (SE %.2f), giants %+.2f (SE %.2f)" % (b[2], se[2], b[3], se[3]))
        # enemy income at t100 as the economy control
        gg = [v for v in gs if 100 in v["th"] and 100 in v["at"]]
        X = [[1.0, v["rating"] - 21.0, 1.0 if any(r["eGiants"] > 0 for r in v["rs"]) else 0.0, v["th"][100]["income"] / 5.0, v["at"][100]["income"] / 5.0] for v in gg]
        y = [1 if v["won"] else 0 for v in gg]
        b, se = L.logit_fit(X, y)
        P("    games alive at t100 (n=%d): logit win ~ rating + giants %+.2f (SE %.2f) + enemy income@100/5 %+.2f (SE %.2f) + our income@100/5 %+.2f (SE %.2f)" % (len(gg), b[2], se[2], b[3], se[3], b[4], se[4]))
        yd = [1 if v["cls"] == "lost death" else 0 for v in gg]
        b, se = L.logit_fit(X, yd)
        P("    ... death ~ rating + giants %+.2f (SE %.2f) + enemy income@100/5 %+.2f (SE %.2f) + our income@100/5 %+.2f (SE %.2f)" % (b[2], se[2], b[3], se[3], b[4], se[4]))


def main():
    for nme in ("v17", "v16"):
        run(nme, L.load(nme))
    for f in ("local-v17-vs-rival1", "local-v17-vs-v16", "local-v17-vs-field"):
        run(f, L.load_local(f), arena=False)


if __name__ == "__main__":
    main()
