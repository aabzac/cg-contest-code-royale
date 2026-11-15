"""(3) Where our queen's knight damage falls in v17's 270 Gold games (v16's 270 beside): by phase, by own towers standing (T),
by cover (towersCov = own towers whose range holds the queen; qCov is its 0/1), by the command on the contact turn, and by what
the queen was doing when each contact episode began.

Definitions:
  contact turn   k250 > 0 on the state before the turn (the probe); all HP to knights falls on contact turns (cover.txt).
  episode        a run of consecutive contact turns; t0 its first turn.
  activity       read on the row of turn t0 - 1 (the last turn without contact, i.e. the command she gave before the knights came
                 within 250), from cmd / site / touch / what / targetKind / touchHp / k500 / T / M / income:
                   B on the touched site: F -> building (what); T -> pumping (touchHp < 700: low tower; else full tower: with a knight
                     within 500 'hold', else 'idle'); M -> upgrading a mine
                   B on a site she does not touch (a walk): F -> walk to a free site (what: MINE / TOWER / BARRACKS); T -> walk to an own
                     tower ('hold' with a knight within 500, else 'idle/return'); M -> walk to an own mine (errand)
                   M with no knight within 250: ROUTE's waypoint of a walk (target taken from the last walking BUILD of the same
                     unbroken MOVE run, else unknown) or, with a knight within 500 and T >= 2, the hold's move to the overlap spot
  reaction       the command on t0 itself (kite MOVE; BUILD TOWER on a free site she does not touch = the defence rule's walk; BUILD on
                 the touched free site = a build under threat; BUILD on the touched own tower = a pump under threat; a walk to an own
                 tower = the flight).
Usage: python -B -I a3_damage.py
"""
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
data = {n: C.load(n) for n in ("v17", "v16")}
P = print
NG = {n: len(data[n]) for n in data}


def per_game(games, f):
    """Per-game value of f(row) summed over our rows."""
    return [sum(f(r) for r in v["rs"]) for v in games]


def line(label, fa, fb=None, digits=2):
    xa = per_game(data["v16"], fa)
    xb = per_game(data["v17"], fa)
    lo, hi = C.boot_diff(xa, xb)
    fmt = "%%.%df" % digits
    P("   %-58s v16 %s  v17 %s  | %+.2f (%+.2f..%+.2f)" % (label, fmt % C.mean(xa), fmt % C.mean(xb), C.mean(xb) - C.mean(xa), lo, hi))


def ratio_line(label, cond):
    """HP per contact turn under cond, and the contact turns a game."""
    out = []
    for n in ("v16", "v17"):
        kd = sum(r["kd"] for v in data[n] for r in v["rs"] if r["k250"] > 0 and cond(r))
        ct = sum(1 for v in data[n] for r in v["rs"] if r["k250"] > 0 and cond(r))
        out.append((kd / NG[n], ct / NG[n], kd / ct if ct else float("nan")))
    xa = per_game(data["v16"], lambda r: r["kd"] if r["k250"] > 0 and cond(r) else 0)
    xb = per_game(data["v17"], lambda r: r["kd"] if r["k250"] > 0 and cond(r) else 0)
    lo, hi = C.boot_diff(xa, xb)
    P("   %-44s v16: %5.2f HP/game, %5.2f turns, %.3f HP/turn | v17: %5.2f HP/game (%4.1f %%), %5.2f turns, %.3f HP/turn | HP/game %+.2f (%+.2f..%+.2f)" % (
        label, out[0][0], out[0][1], out[0][2], out[1][0], 100 * out[1][0] / TOT17, out[1][1], out[1][2], out[1][0] - out[0][0], lo, hi))


TOT17 = C.mean([sum(v["okd"]) for v in data["v17"]])
P("HP to knights a game: v16 %.2f, v17 %.2f" % (C.mean([sum(v["okd"]) for v in data["v16"]]), TOT17))
P("\n## A. By phase (HP to knights a game; v17 less v16 with a 95 % bootstrap interval)")
for i, (a, b) in enumerate(C.PHASES):
    line("turns %d-%d" % (a, b - 1), lambda r, a=a, b=b: r["kd"] if a <= r["t"] < b else 0)
line("turns 0-49", lambda r: r["kd"] if r["t"] < 50 else 0)
line("turns 50-249", lambda r: r["kd"] if r["t"] >= 50 else 0)
line("turns 100-249", lambda r: r["kd"] if r["t"] >= 100 else 0)
P("   share of v17's HP to knights by phase: " + ", ".join("%s %.1f %%" % (C.PH_NAMES[i], 100 * C.mean([v["okd"][i] for v in data["v17"]]) / TOT17) for i in range(6)))
P("   the same by result class, v17 (HP a game of the class; share of all HP to knights lost by the class's games):")
for k in ("won race", "won kill", "lost race", "lost death"):
    gs = [v for v in data["v17"] if v["cls"] == k]
    P("      %-10s n %3d: %s | total %.1f a game; the class holds %.1f %% of all HP to knights" % (
        k, len(gs), " ".join("%s %.1f" % (C.PH_NAMES[i], C.mean([v["okd"][i] for v in gs])) for i in range(6)), C.mean([sum(v["okd"]) for v in gs]),
        100.0 * sum(sum(v["okd"]) for v in gs) / sum(sum(v["okd"]) for v in data["v17"])))

P("\n## B. By own towers standing (T) on the contact turn")
for lab, cond in (("T = 0", lambda r: r["T"] == 0), ("T = 1", lambda r: r["T"] == 1), ("T = 2", lambda r: r["T"] == 2), ("T = 3", lambda r: r["T"] == 3),
                  ("T = 4", lambda r: r["T"] == 4), ("T = 5", lambda r: r["T"] == 5), ("T >= 6", lambda r: r["T"] >= 6), ("T <= 2", lambda r: r["T"] <= 2)):
    ratio_line(lab, cond)
P("   by phase and T (v17): HP a game")
for a, b in ((0, 50), (50, 100), (100, 250)):
    P("      turns %3d-%3d: %s" % (a, b - 1, ", ".join("T%s %.2f" % (lab, sum(r["kd"] for v in data["v17"] for r in v["rs"] if a <= r["t"] < b and c(r["T"])) / NG["v17"])
                                                   for lab, c in (("=0", lambda x: x == 0), ("=1", lambda x: x == 1), ("=2", lambda x: x == 2), ("=3", lambda x: x == 3),
                                                                  ("=4", lambda x: x == 4), (">=5", lambda x: x >= 5)))))

P("\n## C. By cover (towersCov: own towers whose range holds the queen)")
for lab, cond in (("towersCov = 0 (qCov 0)", lambda r: r["towersCov"] == 0), ("towersCov = 1", lambda r: r["towersCov"] == 1), ("towersCov = 2", lambda r: r["towersCov"] == 2),
                  ("towersCov = 3", lambda r: r["towersCov"] == 3), ("towersCov >= 4", lambda r: r["towersCov"] >= 4)):
    ratio_line(lab, cond)
P("   v17 by phase x cover: HP a game (contact turns a game, HP a contact turn)")
for a, b in ((0, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 250)):
    cells = []
    for lab, c in (("0", lambda x: x == 0), ("1", lambda x: x == 1), ("2", lambda x: x == 2), ("3+", lambda x: x >= 3)):
        kd = sum(r["kd"] for v in data["v17"] for r in v["rs"] if a <= r["t"] < b and r["k250"] > 0 and c(r["towersCov"]))
        ct = sum(1 for v in data["v17"] for r in v["rs"] if a <= r["t"] < b and r["k250"] > 0 and c(r["towersCov"]))
        cells.append("cov%s %.2f (%.2f, %.2f)" % (lab, kd / NG["v17"], ct / NG["v17"], kd / ct if ct else float("nan")))
    P("      turns %3d-%3d: %s" % (a, b - 1, "; ".join(cells)))
P("   v17: knights within 250 on the contact turn (k250) and HP a contact turn:")
for lab, c in (("1", lambda x: x == 1), ("2", lambda x: x == 2), ("3-4", lambda x: 3 <= x <= 4), ("5-8", lambda x: 5 <= x <= 8), ("9+", lambda x: x >= 9)):
    kd = sum(r["kd"] for v in data["v17"] for r in v["rs"] if c(r["k250"]))
    ct = sum(1 for v in data["v17"] for r in v["rs"] if c(r["k250"]))
    P("      k250 %-4s %5.2f HP/game (%4.1f %%), %5.2f turns/game, %.3f HP/turn" % (lab, kd / NG["v17"], 100 * kd / NG["v17"] / TOT17, ct / NG["v17"], kd / ct if ct else 0))


def reaction(r):
    """The command on a contact turn."""
    if r["cmd"] == "M":
        return "MOVE (kiting step / overlap move)"
    if r["cmd"] == "W":
        return "WAIT"
    touching = r["site"] == r["touch"]
    tk = r["targetKind"]
    if touching:
        if tk == "F":
            return "BUILD %s on the touched free site" % ("TOWER" if r["what"] == "TOWER" else "BARRACKS" if r["what"].startswith("BARR") else r["what"])
        if tk == "T":
            return "BUILD on the touched own tower (pump, HP<700)" if r["touchHp"] < 700 else "BUILD on the touched own tower (pump, HP>=700)"
        return "BUILD on the touched %s" % tk
    if tk == "F":
        return "walk to a free site: %s" % ("TOWER (defence rule or ladder)" if r["what"] == "TOWER" else r["what"])
    if tk == "T":
        return "walk to an own tower (flight)"
    return "walk to %s" % tk


P("\n## D. By the command on the contact turn")
for n in ("v16", "v17"):
    agg = defaultdict(lambda: [0, 0])
    for v in data[n]:
        for r in v["rs"]:
            if r["k250"] > 0:
                a = agg[reaction(r)]
                a[0] += r["kd"]
                a[1] += 1
    tot = sum(a[0] for a in agg.values())
    P("   %s (HP to knights a game %.2f):" % (n, tot / NG[n]))
    for k, a in sorted(agg.items(), key=lambda kv: -kv[1][0]):
        P("      %-52s %5.2f HP/game (%4.1f %%), %5.2f turns/game, %.3f HP/turn" % (k, a[0] / NG[n], 100.0 * a[0] / tot, a[1] / NG[n], a[0] / a[1]))
P("   v17, the same by phase (HP a game / contact turns a game / HP a turn):")
for a_, b_ in ((0, 50), (50, 100), (100, 250)):
    agg = defaultdict(lambda: [0, 0])
    for v in data["v17"]:
        for r in v["rs"]:
            if r["k250"] > 0 and a_ <= r["t"] < b_:
                a = agg[reaction(r)]
                a[0] += r["kd"]
                a[1] += 1
    P("      turns %d-%d:" % (a_, b_ - 1))
    for k, a in sorted(agg.items(), key=lambda kv: -kv[1][0])[:7]:
        P("         %-52s %5.2f / %5.2f / %.3f" % (k, a[0] / NG["v17"], a[1] / NG["v17"], a[0] / a[1]))


def activity(v, t0):
    """What she was doing on the turn before the episode's first turn."""
    if t0 == 0 or (t0 - 1) not in v["at"]:
        return "game start"
    r = v["at"][t0 - 1]
    near = r["k500"] > 0
    if r["cmd"] == "W":
        return "wait"
    if r["cmd"] == "M":
        # the hold's overlap move, or ROUTE's waypoint
        t = t0 - 1
        target = None
        while t >= 0 and t in v["at"] and v["at"][t]["cmd"] == "M":
            t -= 1
        if t >= 0 and t in v["at"]:
            q = v["at"][t]
            if q["cmd"] == "B" and q["site"] != q["touch"]:
                target = q
        if near and r["T"] >= 2 and (target is None or target["targetKind"] == "T"):
            return "hold: move to the overlap spot (knight within 500)"
        if target is not None:
            return walk_name(target, near) + " [waypoint]"
        if r["T"] == 0:
            return "walk: ROUTE waypoint, target unknown (T = 0)"
        return "walk: ROUTE waypoint, target unknown"
    touching = r["site"] == r["touch"]
    tk = r["targetKind"]
    if touching:
        if tk == "F":
            return "build on the touched free site: %s" % ("BARRACKS" if r["what"].startswith("BARR") else r["what"])
        if tk == "T":
            if r["touchHp"] < 700:
                return "pump the touched low tower (<700)"
            return "hold: pump the touched full tower (knight within 500)" if near else "idle: pump the touched full tower"
        if tk == "M":
            return "upgrade the touched mine"
        return "build on touched %s" % tk
    return walk_name(r, near)


def walk_name(r, near):
    tk = r["targetKind"]
    if tk == "F":
        w = "BARRACKS" if r["what"].startswith("BARR") else r["what"]
        if w == "MINE":
            return "walk to a free site: MINE (%s)" % ("ladder: M<2 or income<3" if r["M"] < 2 or r["income"] < 3 else "errand / late")
        return "walk to a free site: %s" % w
    if tk == "T":
        return "hold: walk to an own tower (knight within 500)" if near else "idle: walk to an own tower"
    if tk == "M":
        return "errand: walk to an own mine"
    return "walk to %s" % tk


def group(a):
    if a.startswith("walk to a free site: TOWER") or a.startswith("walk to a free site: BARRACKS") or a.startswith("walk to a free site: MINE (ladder") \
            or a.startswith("walk: ROUTE"):
        return "1 ladder walk (to a free site)"
    if a.startswith("build on the touched free site") or a.startswith("pump the touched low tower"):
        return "2 build / pump (<700) on the touched site"
    if a.startswith("walk to a free site: MINE (errand") or a.startswith("errand") or a.startswith("upgrade the touched mine"):
        return "3 mine upgrade or errand"
    if a.startswith("hold"):
        return "4 hold (knight within 500; at / to an own tower)"
    if a.startswith("idle"):
        return "5 idle (full tower pump / walk to it, no knight within 500)"
    return "6 other (%s)" % a


P("\n## E. Contact episodes by what the queen was doing on the turn before the first contact turn")
EP = {}
for n in ("v16", "v17"):
    eps = []
    for v in data[n]:
        for e in C.episodes(v["rs"]):
            t0 = e[0]["t"]
            a = activity(v, t0)
            eps.append({"gid": v["gid"], "t0": t0, "len": len(e), "kd": sum(r["kd"] for r in e), "act": a, "grp": group(a), "T": e[0]["T"], "cov": e[0]["towersCov"],
                        "react": reaction(e[0]), "cls": v["cls"], "k250max": max(r["k250"] for r in e), "rows": e,
                        "hpTurns": sum(1 for r in e if r["kd"] > 0)})
    EP[n] = eps
    tot = sum(e["kd"] for e in eps)
    P("   %s: %d episodes (%.2f a game), %.2f HP an episode, %.2f turns an episode; HP in episodes a game %.2f; episodes with any HP lost %.1f %%" % (
        n, len(eps), len(eps) / NG[n], tot / len(eps), C.mean([e["len"] for e in eps]), tot / NG[n], 100 * C.mean([e["kd"] > 0 for e in eps])))
for n in ("v17", "v16"):
    eps = EP[n]
    tot = sum(e["kd"] for e in eps)
    P("   --- %s, grouped: episodes a game | HP an episode | turns an episode | HP a game (share) | share of episodes with HP lost" % n)
    by = defaultdict(list)
    for e in eps:
        by[e["grp"]].append(e)
    for k in sorted(by):
        x = by[k]
        # per-game HP of this group for a bootstrap interval
        pg = defaultdict(int)
        for e in x:
            pg[e["gid"]] += e["kd"]
        vals = [pg.get(v["gid"], 0) for v in data[n]]
        lo, hi = C.boot_mean(vals)
        P("      %-62s %5.2f | %5.2f | %5.2f | %5.2f HP/game (%.2f..%.2f; %4.1f %%) | %4.1f %%" % (
            k, len(x) / NG[n], C.mean([e["kd"] for e in x]), C.mean([e["len"] for e in x]), sum(e["kd"] for e in x) / NG[n], lo, hi,
            100.0 * sum(e["kd"] for e in x) / tot, 100 * C.mean([e["kd"] > 0 for e in x])))
    P("   --- %s, detailed activities (>= 0.05 episodes a game):" % n)
    by = defaultdict(list)
    for e in eps:
        by[e["act"]].append(e)
    for k, x in sorted(by.items(), key=lambda kv: -sum(e["kd"] for e in kv[1])):
        if len(x) / NG[n] < 0.05:
            continue
        P("      %-62s %5.2f | %5.2f | %5.2f | %5.2f HP/game (%4.1f %%)" % (k, len(x) / NG[n], C.mean([e["kd"] for e in x]), C.mean([e["len"] for e in x]),
                                                                           sum(e["kd"] for e in x) / NG[n], 100.0 * sum(e["kd"] for e in x) / tot))

P("\n## F. v17: the groups by phase of the episode's first turn (episodes a game | HP an episode | HP a game)")
for a_, b_ in ((0, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 250)):
    eps = [e for e in EP["v17"] if a_ <= e["t0"] < b_]
    by = defaultdict(list)
    for e in eps:
        by[e["grp"]].append(e)
    P("   turns %d-%d: %d episodes, %.2f HP a game" % (a_, b_ - 1, len(eps), sum(e["kd"] for e in eps) / NG["v17"]))
    for k in sorted(by):
        x = by[k]
        P("      %-62s %5.2f | %5.2f | %5.2f" % (k, len(x) / NG["v17"], C.mean([e["kd"] for e in x]), sum(e["kd"] for e in x) / NG["v17"]))

P("\n## G. v17: episodes by the towers standing and the cover at the first contact turn (episodes a game | HP an episode | HP a game)")
for lab, c in (("T=0", lambda e: e["T"] == 0), ("T=1", lambda e: e["T"] == 1), ("T=2", lambda e: e["T"] == 2), ("T=3", lambda e: e["T"] == 3), ("T>=4", lambda e: e["T"] >= 4)):
    x = [e for e in EP["v17"] if c(e)]
    P("      %-8s %5.2f | %5.2f | %5.2f" % (lab, len(x) / NG["v17"], C.mean([e["kd"] for e in x]), sum(e["kd"] for e in x) / NG["v17"]))
for lab, c in (("cov=0", lambda e: e["cov"] == 0), ("cov=1", lambda e: e["cov"] == 1), ("cov=2", lambda e: e["cov"] == 2), ("cov>=3", lambda e: e["cov"] >= 3)):
    x = [e for e in EP["v17"] if c(e)]
    P("      %-8s %5.2f | %5.2f | %5.2f" % (lab, len(x) / NG["v17"], C.mean([e["kd"] for e in x]), sum(e["kd"] for e in x) / NG["v17"]))
P("   first episode of the game (the first wave's contact): by T and cover at t0")
first = {}
for e in EP["v17"]:
    if e["gid"] not in first or e["t0"] < first[e["gid"]]["t0"]:
        first[e["gid"]] = e
fe = list(first.values())
P("      games with a contact %d; first contact turn median %s; HP in the first episode mean %.2f; T at first contact: %s; cover: %s" % (
    len(fe), sorted(e["t0"] for e in fe)[len(fe) // 2], C.mean([e["kd"] for e in fe]), dict(sorted(Counter(e["T"] for e in fe).items())),
    dict(sorted(Counter(e["cov"] for e in fe).items()))))
for lab, c in (("T=0", lambda e: e["T"] == 0), ("T=1", lambda e: e["T"] == 1), ("T=2", lambda e: e["T"] == 2), ("T>=3", lambda e: e["T"] >= 3)):
    x = [e for e in fe if c(e)]
    if x:
        P("      first episode with %-5s n %3d: HP %.2f +- %.2f, turns %.1f; activity: %s" % (lab, len(x), C.mean([e["kd"] for e in x]), 1.96 * C.se([e["kd"] for e in x]),
                                                                                        C.mean([e["len"] for e in x]), dict(Counter(e["grp"][:14] for e in x).most_common(4))))

P("\n## H. v17: the costly episodes (HP >= 10): how many, share of all HP, what they are")
big = [e for e in EP["v17"] if e["kd"] >= 10]
tot = sum(e["kd"] for e in EP["v17"])
P("   %d episodes (%.2f a game, in %d games) hold %.1f %% of all HP to knights; mean %.1f HP, %.1f turns" % (
    len(big), len(big) / NG["v17"], len({e["gid"] for e in big}), 100.0 * sum(e["kd"] for e in big) / tot, C.mean([e["kd"] for e in big]), C.mean([e["len"] for e in big])))
P("   by phase of t0: %s" % dict(sorted(Counter(C.PH_NAMES[C.phase_of(e["t0"])] for e in big).items())))
P("   by group: %s" % dict(Counter(e["grp"][:40] for e in big).most_common()))
P("   by class: %s" % dict(Counter(e["cls"] for e in big).most_common()))
P("   by T at t0: %s ; by cover at t0: %s" % (dict(sorted(Counter(e["T"] for e in big).items())), dict(sorted(Counter(e["cov"] for e in big).items()))))
for thr in (5, 10, 20):
    x = [e for e in EP["v17"] if e["kd"] >= thr]
    y = [e for e in EP["v16"] if e["kd"] >= thr]
    P("   episodes with HP >= %2d: v17 %.2f a game, %.1f %% of the HP; v16 %.2f a game, %.1f %%" % (
        thr, len(x) / NG["v17"], 100.0 * sum(e["kd"] for e in x) / tot, len(y) / NG["v16"], 100.0 * sum(e["kd"] for e in y) / sum(e["kd"] for e in EP["v16"])))

import pickle  # noqa: E402
with open(os.path.join(C.HERE, "episodes.pkl"), "wb") as f:
    pickle.dump({n: [{k: v for k, v in e.items() if k != "rows"} for e in EP[n]] for n in EP}, f)
