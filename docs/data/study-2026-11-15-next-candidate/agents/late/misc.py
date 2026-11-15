"""(a) lost-race margins and what a swing of d HP in the last 50 turns would flip; (b) the turns a giant busts a tower:
where the queen is and whether she was free; (c) the 50 turns after the first giant; (d) the loss ledger; (e) local
counterparts of the late-game classes."""
import math
import os
import sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L
from deaths import cmd_kind, feat
import races as R

m = L.mean


def ledger(name, gs, arena=True):
    P = print
    for v in gs:
        R.enrich(v)
    lost = [v for v in gs if not v["won"] and not (v.get("draw"))]
    deaths = [v for v in gs if v["cls"] == "lost death"]
    fs = {f["v"]["gid"]: f["cls"] for f in (feat(v) for v in deaths)}
    lr = [v for v in gs if v["cls"] == "lost race"]
    early = [v for v in lr if v["tOpen"] is not None and v["tOpen"] < 50]
    late = [v for v in lr if v not in early]
    n = float(len(gs))
    c = Counter(fs.values())
    P("%s: %d games, %d losses: deaths %d (G %d, N %d, B %d, O %d), lost races %d (early %d, late %d) | per 270: deaths %.1f (G %.1f), late races %.1f, early races %.1f" % (
        name, len(gs), len(deaths) + len(lr), len(deaths), c["G"], c["N"], c["B"], c["O"], len(lr), len(early), len(late), 270 * len(deaths) / n, 270 * c["G"] / n, 270 * len(late) / n, 270 * len(early) / n))
    P("    giants seen in: deaths %d, early lost races %d, late lost races %d, wins %d of %d" % (sum(v["giants"] for v in deaths), sum(v["giants"] for v in early), sum(v["giants"] for v in late), sum(v["giants"] for v in gs if v["won"]), sum(v["won"] for v in gs)))
    al = [v for v in gs if 199 in v["gap"]]
    tr = [v for v in al if v["gap200"] < 0]
    ld = [v for v in al if v["gap200"] > 0]
    P("    alive at 200: %d (%.0f%%); trail %d (won %d), lead %d (lost %d: deaths %d, races %d; giants in %d)" % (
        len(al), 100 * len(al) / n, len(tr), sum(v["won"] for v in tr), len(ld), sum(not v["won"] for v in ld), sum(v["cls"] == "lost death" for v in ld), sum(v["cls"] == "lost race" for v in ld),
        sum(v["giants"] for v in ld if not v["won"])))
    P("    late lost races: margin <=5 in %d of %d; HP to knights by phase 50-99/100-149/150-199/200-249: %s" % (sum(1 for v in late if v["margin"] >= -5), len(late), " / ".join("%.1f" % m([v["okd"][i] for v in late]) for i in range(1, 5))))
    return lost, early, late, deaths


def margins(name, gs):
    P = print
    lr = [v for v in gs if v["cls"] == "lost race"]
    h = Counter(-v["margin"] for v in lr)
    P("%s lost races by final margin: " % name + ", ".join("%d: %d" % (k, h[k]) for k in sorted(h) if k <= 12) + ", >12: %d" % sum(x for k, x in h.items() if k > 12))
    for d in (1, 2, 3, 4, 5, 6, 8, 10):
        fl = sum(1 for v in lr if -v["margin"] < d or (-v["margin"] == d and v["seat"] == 0))
        P("    a swing of %2d HP (dealt + saved) flips %2d lost races (%.2f points at 0.059 a flip)" % (d, fl, fl * 0.059))
    # how much of the margin was lost in the last 50 turns
    cl = [v for v in lr if v["margin"] >= -5]
    P("    lost by <=5 (n=%d): our HP lost on 200-249 %.1f, dealt %.1f; on 150-199 lost %.1f, dealt %.1f; gold left at the end %.0f; gold >= 80 at the end in %d; knight batches on 200-249 %.2f; barracks %.2f; idle dead top-ups on 200-249 %.1f turns" % (
        len(cl), m([v["okd"][4] + v["otd"][4] for v in cl]), m([v["ekd"][4] + v["etd"][4] for v in cl]), m([v["okd"][3] + v["otd"][3] for v in cl]), m([v["ekd"][3] + v["etd"][3] for v in cl]),
        m([v["rs"][-1]["gold"] for v in cl]), sum(1 for v in cl if v["rs"][-1]["gold"] >= 80),
        sum(w["barracks"] for v in cl for w in v["waves"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= 200) / float(len(cl)), m([v["at"][200]["B"] for v in cl if 200 in v["at"]]),
        sum(1 for v in cl for r in v["rs"] if r["t"] >= 200 and cmd_kind(r) == "deadTop") / float(len(cl))))
    # last release turn and damage per release late
    ow = [w for v in gs for w in v["waves"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= 190]
    for a, b in ((190, 205), (205, 220), (220, 230), (230, 240), (240, 250)):
        x = [w for w in ow if a <= w["t"] < b]
        if x:
            P("    our knight releases on t%d-%d: %d, HP dealt per release (35-turn window, truncated by the end) %.2f, release distance %.0f" % (a, b - 1, len(x), m([w["damage"] for w in x]), m([w["dist"] for w in x])))
    # gold never spent
    P("    all games reaching 249: gold at the end %.0f (>=80 in %.0f%%, >=160 in %.0f%%); with 2 barracks: gold in [80,160) on %.1f turns of 200-249" % (
        m([v["rs"][-1]["gold"] for v in gs if v["last"] == 249]), 100 * m([1 if v["rs"][-1]["gold"] >= 80 else 0 for v in gs if v["last"] == 249]), 100 * m([1 if v["rs"][-1]["gold"] >= 160 else 0 for v in gs if v["last"] == 249]),
        m([sum(1 for r in v["rs"] if r["t"] >= 200 and r["B"] >= 2 and 80 <= r["gold"] < 160) for v in gs if v["last"] == 249])))


def busting(name, gs):
    P = print
    n_b = 0
    dist, k500s, k250s = [], [], []
    cmds = Counter()
    free = guard = 0
    for v in gs:
        prev = None
        for r in v["rs"]:
            if prev is not None and r["eGiants"] > 0 and prev["T"] == r["T"] and prev["thpSum"] - r["thpSum"] >= 60 and cmd_kind(prev) not in ("topup", "deadTop", "newT"):
                # the towers lost >= 60 HP in one turn with none lost: a giant is busting one
                n_b += 1
                dist.append(r["minTDist"])
                k500s.append(r["k500"])
                k250s.append(r["k250"])
                cmds[cmd_kind(r)] += 1
                if r["k500"] == 0:
                    free += 1
            prev = r
    if not n_b:
        P("%s: no busting turns" % name)
        return
    P("%s: turns on which a giant busts a tower (towers' HP sum down >= 60 in a turn, none lost, no top-up the turn before): %d (%.1f a game); the queen's distance to her lowest tower median %d; a knight within 250 of her on %.0f%%, within 500 on %.0f%%, none within 500 on %.0f%%; her command: %s" % (
        name, n_b, n_b / float(len(gs)), sorted(dist)[len(dist) // 2], 100 * m([1 if k > 0 else 0 for k in k250s]), 100 * m([1 if k > 0 else 0 for k in k500s]), 100.0 * free / n_b,
        ", ".join("%s %.0f%%" % (k, 100.0 * x / n_b) for k, x in cmds.most_common(8))))


def after_g1(name, gs):
    P = print
    gg = []
    for v in gs:
        g = [r["t"] for r in v["rs"] if r["eGiants"] > 0]
        if g:
            v["g1"] = g[0]
            gg.append(v)
    if not gg:
        return
    rows = [r for v in gg for r in v["rs"] if v["g1"] <= r["t"] < v["g1"] + 50]
    c = Counter(cmd_kind(r) for r in rows)
    n = float(len(gg))
    P("%s: the 50 turns after the first giant (%d giant games): a game: " % (name, len(gg)) + ", ".join("%s %.1f" % (k, x / n) for k, x in c.most_common(9)) +
      " | contact turns %.1f, HP to knights %.2f, towers' HP sum change %+.0f, towers %+.2f, knight within 500 on %.0f%% of turns" % (
          sum(1 for r in rows if r["k250"] > 0) / n, sum(r["kd"] for r in rows) / n,
          m([v["at"][min(v["g1"] + 50, v["last"])]["thpSum"] - v["at"][v["g1"]]["thpSum"] for v in gg]), m([v["at"][min(v["g1"] + 50, v["last"])]["T"] - v["at"][v["g1"]]["T"] for v in gg]),
          100 * m([1 if r["k500"] > 0 else 0 for r in rows])))
    # the giant's lifetime: runs of eGiants > 0
    runs = []
    for v in gg:
        cur = 0
        for r in v["rs"]:
            if r["eGiants"] > 0:
                cur += 1
            elif cur:
                runs.append(cur)
                cur = 0
        if cur:
            runs.append(cur)
    P("    runs of turns with a giant on the board: %d (%.1f a giant game), median %d turns, quartiles %d..%d" % (len(runs), len(runs) / n, sorted(runs)[len(runs) // 2], sorted(runs)[len(runs) // 4], sorted(runs)[3 * len(runs) // 4]))


def main():
    P = print
    data = {}
    for nme in ("v17", "v16"):
        gs = L.load(nme)
        data[nme] = gs
        P("=" * 110)
        ledger(nme, gs)
        margins(nme, gs)
        busting(nme, gs)
        after_g1(nme, gs)
    P("=" * 110)
    P("local counterparts (v17 as 'us')")
    for f in ("local-v17-vs-rival1", "local-v17-vs-rival", "local-v17-vs-v16", "local-v17-vs-field"):
        gs = L.load_local(f)
        for v in gs:
            v["cls"] = ("won " if v["won"] else "lost ") + v["how"] if not v["draw"] else "draw " + v["how"]
        ledger(f, gs, arena=False)
        busting(f, gs)
        after_g1(f, gs)


if __name__ == "__main__":
    main()
