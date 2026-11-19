"""The HP our knights deal in Gold: what decides a release's damage, where our knights' HP goes and where they end, and
what a release of two barracks together does, from every knight of both sides traced through the recorded viewer frames
(extract.py) in the play's games (play.py: v22's 270, v21's 243 and v20's 183), beside the top of Legend (88 games, both
sides) and the opponents who beat us in races.

Usage (from the repository root of the worktree; CACHE is extract.py's OUTDIR):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/offense/offense.py CACHE OUT.txt [ARENA_ROOT]

Definitions (extract.py's, and):
- a release: the knights of one side spawned on one view from one barracks (4); a group: all knights of one side spawned
  on one view; a pair: a group of two barracks (8 knights) whose distances to the enemy queen differ by less than 200 (they
  arrive together); a single: a group of one barracks (4 knights).
- damage: the contacts of the knights (each a HP of the enemy queen, KNIGHT_DAMAGE 1); exact by knight, unlike the
  probe's 35-turn window (whose windows overlap).
- cover: the enemy towers whose range covers the enemy queen (at the spawn, or at a knight's arrival within 250).
- pack: own knights alive within 300 of the enemy queen when a knight first stands within 250 of her (itself included).
- intervals: mean +- 1.96 SD / sqrt(n) over releases or knights (they are not independent within a game: a lower bound
  of the uncertainty); the pair multipliers by a bootstrap over players (2000 resamples, random.Random(1)).
"""
import csv
import importlib.util
import json
import math
import os
import random
import sys
from collections import Counter, defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("v22_play", os.path.join(HERE, "..", "..", "play.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
A = P.A
RIVALS = ("40R15T3", None, "NitMpez", "TetraktysPhi")


def num(r):
    for k in list(r):
        if k not in ("set", "cause"):
            r[k] = float(r[k])
    return r


def ci(xs):
    n = len(xs)
    if n == 0:
        return float("nan"), float("nan")
    m = sum(xs) / n
    if n < 2:
        return m, float("nan")
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return m, 1.96 * sd / math.sqrt(n)


def mci(xs):
    m, h = ci(xs)
    return "%5.2f +- %.2f (n %d)" % (m, h, len(xs))


def budget(name, ks):
    n = len(ks)
    if not n:
        return "  %-30s none" % name
    m = lambda f: sum(f(k) for k in ks) / n
    arr = [k for k in ks if k["hparr"] >= 0]
    ended = [k for k in ks if k["cause"] != "end"]
    return ("  %-30s %6d knights: walk %4.1f turns + fire %4.1f | arrive %3.0f %% with %4.1f HP | near %3.1f, contact %4.2f, away %3.1f, fire %4.1f | "
            "died: fire %2.0f %%, aged %2.0f %%, within 250 of her %2.0f %% | contact turns with her covered %2.0f %% | from %4.0f" % (
                name, n, m(lambda k: k["walk"]), m(lambda k: k["firew"]), 100.0 * len(arr) / n, sum(k["hparr"] for k in arr) / max(1, len(arr)),
                m(lambda k: k["near"]), m(lambda k: k["contact"]), m(lambda k: k["away"]), m(lambda k: k["firen"]),
                100 * m(lambda k: k["cause"] == "fire"), 100 * m(lambda k: k["cause"] == "aged"),
                100.0 * sum(1 for k in ended if 0 <= k["ddist"] < 250) / max(1, len(ended)),
                100.0 * sum(k["qcovc"] for k in ks) / max(1, sum(k["contact"] for k in ks)), m(lambda k: k["d0"])))


def groups(ks):
    g = defaultdict(list)
    for k in ks:
        g[k["spawn"]].append(k)
    out = []
    for s, x in g.items():
        sites = defaultdict(list)
        for k in x:
            sites[k["site"]].append(k)
        ds = [sum(k["d0"] for k in v) / len(v) for v in sites.values()]
        out.append({"spawn": s, "n": len(x), "nb": len(sites), "dspread": max(ds) - min(ds), "d0": sum(k["d0"] for k in x) / len(x),
                    "dmg": sum(k["contact"] for k in x), "qcov0": x[0]["qcov0"], "etw0": x[0]["etw0"],
                    "firew": sum(k["firew"] for k in x) / len(x), "arr": sum(1 for k in x if k["arrv"] >= 0) / len(x),
                    "hparr": [k["hparr"] for k in x if k["hparr"] >= 0]})
    return out


def kind(gr):
    if gr["n"] == 4 and gr["nb"] == 1:
        return "single"
    if gr["n"] == 8 and gr["nb"] == 2:
        return "pair" if gr["dspread"] < 200 else "apart"
    return "other"


COV = ((0, 2, "0-1"), (2, 3, "2"), (3, 99, "3+"))


def within(players, rnd=None):
    """Per-knight damage of pairs and singles, within player and cover stratum (from turn 30), weighted by pairs."""
    cells = []
    for o in players:
        d = players[o]
        for a, b, _ in COV:
            pp = [x for x in d if x["spawn"] >= 30 and kind(x) == "pair" and a <= x["qcov0"] < b]
            ss = [x for x in d if x["spawn"] >= 30 and kind(x) == "single" and a <= x["qcov0"] < b]
            if pp and len(ss) >= 3:
                cells.append((len(pp), sum(x["dmg"] for x in pp) / (8.0 * len(pp)), sum(x["dmg"] for x in ss) / (4.0 * len(ss))))
    w = sum(c[0] for c in cells)
    if not w:
        return None
    return w, len(cells), sum(c[0] * c[1] for c in cells) / w, sum(c[0] * c[2] for c in cells) / w


def boot_within(players, n=2000):
    rnd = random.Random(1)
    keys = list(players)
    rat, dif = [], []
    for _ in range(n):
        smp = {}
        for i in range(len(keys)):
            k = keys[rnd.randrange(len(keys))]
            smp[(k, i)] = players[k]
        r = within(smp)
        if r and r[3] > 0:
            rat.append(r[2] / r[3])
            dif.append(r[2] - r[3])
    rat.sort()
    dif.sort()
    return (rat[int(0.025 * len(rat))], rat[int(0.975 * len(rat))]), (dif[int(0.025 * len(dif))], dif[int(0.975 * len(dif))])


def ols(y, X, cl):
    """OLS with standard errors clustered by game."""
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    XtX = np.linalg.inv(X.T @ X)
    S = np.zeros((X.shape[1], X.shape[1]))
    for c in set(cl):
        idx = [i for i, x in enumerate(cl) if x == c]
        u = X[idx].T @ e[idx]
        S += np.outer(u, u)
    G = len(set(cl))
    V = XtX @ S @ XtX * G / (G - 1)
    return b, np.sqrt(np.diag(V))


def main():
    cache, out = sys.argv[1], sys.argv[2]
    root = sys.argv[3] if len(sys.argv) > 3 else "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays"
    games = P.play()
    kn = defaultdict(list)
    rel = defaultdict(list)
    with open(os.path.join(cache, "knights.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            kn[(int(r["gid"]), int(r["side"]), r["set"])].append(num(r))
    with open(os.path.join(cache, "releases.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rel[(int(r["gid"]), int(r["side"]), r["set"])].append(num(r))
    have = [g for g in games if (g["gid"], g["seat"], g["ver"]) in kn]
    ours = lambda gs: [k for g in gs for k in kn[(g["gid"], g["seat"], g["ver"])]]
    theirs = lambda gs: [k for g in gs for k in kn[(g["gid"], 1 - g["seat"], g["ver"])]]
    orel = lambda gs: [r for g in gs for r in rel[(g["gid"], g["seat"], g["ver"])]]
    trel = lambda gs: [r for g in gs for r in rel[(g["gid"], 1 - g["seat"], g["ver"])]]
    legk = [k for key, ks in kn.items() if key[2] == "legend" for k in ks]
    legr = [r for key, rs in rel.items() if key[2] == "legend" for r in rs]
    L = ["The HP our knights deal (docs/data/study-2026-11-19-after-v22/agents/offense/offense.py): every knight of both sides in the play's "
         "Gold games and the top of Legend, traced through the recorded viewer frames (extract.py)."]

    # == 0. the check
    tc = sum(sum(k["contact"] for k in kn[(g["gid"], g["seat"], g["ver"])]) for g in have)
    tp = sum(g["okd0_250"] for g in have)
    off = sum(1 for g in have if abs(sum(k["contact"] for k in kn[(g["gid"], g["seat"], g["ver"])]) - g["okd0_250"]) > 2)
    L += ["", "== 0. the data and the check"]
    L.append("  the play: %d games, %d with a knight of ours (the other %d: the opponent removed on turn 0); our knights %d, theirs %d; Legend %d knights (88 games, both sides)" % (
        len(games), len(have), len(games) - len(have), len(ours(have)), len(theirs(have)), len(legk)))
    L.append("  our knights' contacts %d against the probe's HP to knights dealt %.0f (%.1f %%); games off by more than 2 HP: %d; our releases %d against the probe's %d knight trainings (a training whose knights never spawned is not a release here)" % (
        tc, tp, 100.0 * (tc - tp) / tp, off, len(orel(have)), int(sum(g["rel"] for g in have))))

    # == 1. where the HP goes
    L += ["", "== 1. where a knight's 25 HP goes (a knight's means): turns walking before it first stands within 250 of the enemy queen and the fire it takes then; "
               "the share that arrives and its HP; turns near her (within 250, not touching), in contact (= HP dealt), away again; the fire after the arrival; "
               "how it ended; the contact turns with her inside her towers' range; the distance it spawned from her"]
    L.append(budget("ours, the play", ours(have)))
    L.append(budget("theirs (against us)", theirs(have)))
    L.append(budget("the top of Legend", legk))
    for lab, sel in (("won races", lambda g: g["race_won"]), ("lost races", lambda g: g["race_lost"]), ("our deaths", lambda g: g["death"]), ("our kills", lambda g: g["kill"])):
        sub = [g for g in have if sel(g)]
        L.append(budget("ours, %s (%d)" % (lab, len(sub)), ours(sub)))
        L.append(budget("theirs, %s" % lab, theirs(sub)))
    for o in RIVALS:
        sub = [g for g in have if g["opp"] == o]
        L.append(budget("ours vs %s (%d)" % (o or "the boss", len(sub)), ours(sub)))
        L.append(budget("theirs: %s" % (o or "the boss"), theirs(sub)))
    ks = ours(have)
    L.append("  ours: of the 25 HP, %.1f age on the walk, %.1f burn on the walk, %.1f age near her, %.2f go into her, %.1f burn near her, %.1f left at the end of the game" % (
        sum(k["walk"] for k in ks) / len(ks), sum(k["firew"] for k in ks) / len(ks), sum(k["near"] + k["away"] for k in ks) / len(ks),
        sum(k["contact"] for k in ks) / len(ks), sum(k["firen"] for k in ks) / len(ks),
        25 - sum(k["walk"] + k["firew"] + k["near"] + k["away"] + k["contact"] + k["firen"] for k in ks) / len(ks)))

    # == 2. what decides a release's damage
    L += ["", "== 2. a release's damage (4 knights), exact"]
    sets = (("ours", orel(have)), ("theirs", trel(have)), ("Legend", legr))
    for title, key, bins in (
            ("by the enemy queen's cover at the spawn", lambda r: r["qcov0"], ((0, 1, "0"), (1, 2, "1"), (2, 3, "2"), (3, 99, "3+"))),
            ("by the enemy towers standing at the spawn", lambda r: r["etw0"], ((0, 1, "0"), (1, 2, "1"), (2, 3, "2"), (3, 4, "3"), (4, 5, "4"), (5, 7, "5-6"), (7, 99, "7+"))),
            ("by the spawn's turn", lambda r: r["spawn"], ((0, 30, "0-29"), (30, 50, "30-49"), (50, 100, "50-99"), (100, 150, "100-149"), (150, 200, "150-199"), (200, 260, "200-249"))),
            ("by the distance to the enemy queen at the spawn", lambda r: r["d0"], ((0, 500, "<500"), (500, 700, "500-699"), (700, 900, "700-899"), (900, 1100, "900-1099"), (1100, 1300, "1100-1299"), (1300, 9999, "1300+")))):
        L.append("  %s:" % title)
        for name, rs in sets:
            L.append("    %-7s %s" % (name, " | ".join("%s: %s" % (lab, mci([r["dmg"] for r in rs if a <= key(r) < b])) for a, b, lab in bins)))
    # the regression
    rs = [r for r in orel(have)]
    gid = [r["gid"] for r in rs]
    X = np.column_stack([np.ones(len(rs)), [r["d0"] / 100.0 for r in rs], [1.0 if r["qcov0"] == 1 else 0.0 for r in rs], [1.0 if r["qcov0"] == 2 else 0.0 for r in rs],
                         [1.0 if r["qcov0"] >= 3 else 0.0 for r in rs], [r["etw0"] for r in rs], [1.0 if 30 <= r["spawn"] < 100 else 0.0 for r in rs],
                         [1.0 if r["spawn"] >= 100 else 0.0 for r in rs], [r["mates0"] for r in rs]])
    b, se = ols(np.array([r["dmg"] for r in rs]), X, gid)
    names = ["intercept", "per 100 of distance", "cover 1 (vs 0)", "cover 2", "cover 3+", "per enemy tower", "spawn 30-99 (vs 0-29)", "spawn 100+", "per own knight alive"]
    L.append("  OLS, our %d releases, SE clustered by game: %s" % (len(rs), "; ".join("%s %+.2f (%.2f)" % (n, b[i], se[i]) for i, n in enumerate(names))))
    # the first release
    L.append("  our first release of the game (n %d): by its distance %s" % (len(have), " | ".join(
        "%s: %s" % (lab, mci([min(rel[(g["gid"], g["seat"], g["ver"])], key=lambda r: r["spawn"])["dmg"] for g in have if rel[(g["gid"], g["seat"], g["ver"])]
                             and a <= min(rel[(g["gid"], g["seat"], g["ver"])], key=lambda r: r["spawn"])["d0"] < b]))
        for a, b, lab in ((0, 900, "<900"), (900, 1050, "900-1049"), (1050, 1200, "1050-1199"), (1200, 9999, "1200+")))))
    # the first release: our barracks' place against hers
    fr_rows = []
    for g in have:
        kk = kn[(g["gid"], g["seat"], g["ver"])]
        s0 = int(min(k["spawn"] for k in kk))
        first = [k for k in kk if k["spawn"] == s0]
        if s0 + 1 >= len(g["op"]):
            continue
        ex, ey = (1920, 1000) if g["seat"] == 0 else (0, 0)
        x0, y0 = sum(k["x0"] for k in first) / len(first), sum(k["y0"] for k in first) / len(first)
        qx, qy = A.fnum(g["op"][s0 + 1]["qx"]), A.fnum(g["op"][s0 + 1]["qy"])
        fr_rows.append((sum(k["contact"] for k in first), math.hypot(x0 - ex, y0 - ey), math.hypot(qx - ex, qy - ey), first[0]["etw0"], g["gid"]))
    Xf = np.column_stack([np.ones(len(fr_rows)), [r[1] / 100.0 for r in fr_rows], [r[2] / 100.0 for r in fr_rows], [r[3] for r in fr_rows]])
    bf, sf = ols(np.array([r[0] for r in fr_rows]), Xf, [r[4] for r in fr_rows])
    L.append("  the first release (n %d): damage %+.2f (%.2f) per 100 of our barracks' distance to the enemy corner, %+.2f (%.2f) per 100 of her distance from her corner, "
             "%+.2f (%.2f) per enemy tower at the spawn; our barracks %.0f-%.0f from her corner (10th-90th), she %.0f-%.0f from it" % (
                 len(fr_rows), bf[1], sf[1], bf[2], sf[2], bf[3], sf[3], np.percentile([r[1] for r in fr_rows], 10), np.percentile([r[1] for r in fr_rows], 90),
                 np.percentile([r[2] for r in fr_rows], 10), np.percentile([r[2] for r in fr_rows], 90)))
    for lab, sel in (("won races", lambda g: g["race_won"]), ("lost races", lambda g: g["race_lost"])):
        sub = [g for g in have if sel(g) and rel[(g["gid"], g["seat"], g["ver"])]]
        firsts = [min(rel[(g["gid"], g["seat"], g["ver"])], key=lambda r: r["spawn"]) for g in sub]
        L.append("    %s: the first release %s from %.0f; the later ones %s" % (lab, mci([r["dmg"] for r in firsts]), sum(r["d0"] for r in firsts) / len(firsts),
                                                                            mci([r["dmg"] for g in sub for r in rel[(g["gid"], g["seat"], g["ver"])] if r["spawn"] >= 30])))

    # == 3. the pack and the pairs
    L += ["", "== 3. saturating her towers: a knight's contact by the own knights around her at its arrival, and pairs against singles"]
    for name, kk in (("ours", ours(have)), ("theirs", theirs(have)), ("Legend", legk)):
        arr = [k for k in kk if k["arrv"] >= 0 and k["spawn"] >= 30]
        L.append("  %s, knights arrived from turn 30 (%d), contact by her cover at the arrival (rows) and the pack (1 | 2-4 | 5-8 | 9+):" % (name, len(arr)))
        for a, b, lab in ((0, 1, "0"), (1, 2, "1"), (2, 3, "2"), (3, 99, "3+")):
            L.append("    cover %-2s %s" % (lab, " | ".join(mci([k["contact"] for k in arr if a <= k["qcova"] < b and pa <= k["packa"] < pb])
                                                     for pa, pb in ((1, 2), (2, 5), (5, 9), (9, 99)))))
    pl_their = defaultdict(list)
    for g in have:
        pl_their[g["opp"] or "(boss)"].extend(groups(kn[(g["gid"], 1 - g["seat"], g["ver"])]))
    leg_pseudo = {}
    legdir = os.path.join(root, "cg", "legend-top")
    pl_leg = defaultdict(list)
    for key, kk in kn.items():
        if key[2] != "legend":
            continue
        if key[0] not in leg_pseudo:
            try:
                d = json.load(open(os.path.join(legdir, "%d.json" % key[0]), encoding="utf-8"))
                leg_pseudo[key[0]] = {a["index"]: (a.get("codingamer") or {}).get("pseudo") or str(a.get("agentId")) for a in d["agents"]}
            except (OSError, ValueError, KeyError):
                leg_pseudo[key[0]] = {}
        pl_leg[leg_pseudo[key[0]].get(key[1], "?")].extend(groups(kk))
    pl_ours = defaultdict(list)
    for g in have:
        pl_ours["us"].extend(groups(kn[(g["gid"], g["seat"], g["ver"])]))
    for name, pl in (("theirs (against us)", pl_their), ("Legend", pl_leg), ("ours", pl_ours)):
        allg = [x for v in pl.values() for x in v if x["spawn"] >= 30]
        cnt = Counter(kind(x) for x in allg)
        L.append("  %s, groups from turn 30: %s" % (name, ", ".join("%s %d" % kv for kv in cnt.most_common())))
        for a, b, lab in COV:
            cells = []
            for kd in ("single", "pair", "apart"):
                xs = [x for x in allg if kind(x) == kd and a <= x["qcov0"] < b]
                if xs:
                    m, h = ci([x["dmg"] / x["n"] for x in xs])
                    cells.append("%s %.2f +- %.2f a knight (n %d, from %.0f, walk fire %.1f, arrive %.0f %%)" % (
                        kd, m, h, len(xs), sum(x["d0"] for x in xs) / len(xs), sum(x["firew"] for x in xs) / len(xs), 100 * sum(x["arr"] for x in xs) / len(xs)))
            L.append("    cover at the spawn %-3s %s" % (lab, "; ".join(cells)))
        w = within(pl)
        if w:
            (r0, r1), (d0, d1) = boot_within(pl)
            npl = sum(1 for v in pl.values() if any(x["spawn"] >= 30 and kind(x) == "pair" for x in v))
            L.append("    within player and cover (pairs weighted): %d pairs in %d cells, %d players with pairs; a knight of a pair %.3f against %.3f in a single: "
                     "x%.2f (%.2f..%.2f), %+.3f (%+.3f..%+.3f; bootstrap over players)" % (w[0], w[1], npl, w[2], w[3], w[2] / w[3], r0, r1, w[2] - w[3], d0, d1))
            for dlo, dhi in ((0, 750), (750, 99999)):
                band = {o: [x for x in v if dlo <= x["d0"] < dhi] for o, v in pl.items()}
                wb = within(band)
                if wb:
                    pp = [x for v in band.values() for x in v if x["spawn"] >= 30 and kind(x) == "pair"]
                    ss = [x for v in band.values() for x in v if x["spawn"] >= 30 and kind(x) == "single"]
                    L.append("      the same with both from %s: %d pairs in %d cells; %.3f against %.3f: x%.2f (pairs from %.0f, singles from %.0f)" % (
                        "below 750" if dlo == 0 else "750 or more", wb[0], wb[1], wb[2], wb[3], wb[2] / wb[3],
                        sum(x["d0"] for x in pp) / max(1, len(pp)), sum(x["d0"] for x in ss) / max(1, len(ss))))
                    for a, b, lab in COV:
                        sb = {o: [x for x in v if a <= x["qcov0"] < b] for o, v in band.items()}
                        wc = within(sb)
                        if wc:
                            npc = sum(1 for v in sb.values() if any(x["spawn"] >= 30 and kind(x) == "pair" for x in v))
                            L.append("        cover %-3s %3d pairs, %d players: %.3f against %.3f a knight (x%.2f)" % (lab, wc[0], npc, wc[2], wc[3], wc[2] / wc[3] if wc[3] else float("nan")))
    tp_ = [(o, len([x for x in v if x["spawn"] >= 30 and kind(x) == "pair"])) for o, v in pl_their.items()]
    L.append("  the opponents' pairs against us by player (from turn 30): %s" % ", ".join("%s %d" % kv for kv in sorted(tp_, key=lambda kv: -kv[1]) if kv[1] >= 3))

    # == 4. our forward barracks and the size of a pair rule
    L += ["", "== 4. our releases from the forward barracks (fwd 0.35 or more) and from home, from turn 50"]
    fr = [r for r in orel(have) if r["spawn"] >= 50]
    for lab, sel in (("home", lambda r: r["fwd"] < 0.35), ("forward", lambda r: r["fwd"] >= 0.35)):
        sub = [r for r in fr if sel(r)]
        L.append("  %-7s %s a release, %.2f a knight; from %.0f; cover %.2f; towers %.2f; by cover: %s" % (
            lab, mci([r["dmg"] for r in sub]), sum(r["dmg"] for r in sub) / (4.0 * len(sub)), sum(r["d0"] for r in sub) / len(sub),
            sum(r["qcov0"] for r in sub) / len(sub), sum(r["etw0"] for r in sub) / len(sub),
            " | ".join("%s %s" % (cl, mci([r["dmg"] for r in sub if a <= r["qcov0"] < b])) for a, b, cl in COV)))
    gf = [g for g in have if any(r["fwd"] >= 0.35 and r["spawn"] >= 50 for r in rel[(g["gid"], g["seat"], g["ver"])])]
    nf = sum(1 for g in gf for r in rel[(g["gid"], g["seat"], g["ver"])] if r["fwd"] >= 0.35 and r["spawn"] >= 50)
    df = sum(r["dmg"] for g in gf for r in rel[(g["gid"], g["seat"], g["ver"])] if r["fwd"] >= 0.35 and r["spawn"] >= 50)
    L.append("  games with forward releases from turn 50: %d of %d (%.0f %%); %.2f forward releases a game there, %.2f HP a game from them" % (
        len(gf), len(have), 100.0 * len(gf) / len(have), nf / len(gf), df / len(gf)))
    for mult in (1.5, 2.0, 2.25):
        L.append("    the same knights as pairs at x%.2f a knight (inferred): %.2f HP a game there (%+.2f), %+.2f over all games" % (
            mult, mult * df / len(gf), (mult - 1) * df / len(gf), (mult - 1) * df / len(have)))

    L.append("  by class (from turn 50): the forward barracks' share of the games, its turn (median), our releases a game, the forward share of them, a forward and a home release's damage")
    for lab, sel in (("all", lambda g: True), ("won races", lambda g: g["race_won"]), ("lost races", lambda g: g["race_lost"]), ("our deaths", lambda g: g["death"]),
                     ("vs 40R15T3", lambda g: g["opp"] == "40R15T3"), ("vs the boss", lambda g: g["opp"] is None), ("vs NitMpez", lambda g: g["opp"] == "NitMpez"),
                     ("vs TetraktysPhi", lambda g: g["opp"] == "TetraktysPhi")):
        sub = [g for g in have if sel(g)]
        rs = [r for g in sub for r in rel[(g["gid"], g["seat"], g["ver"])] if r["spawn"] >= 50]
        fw = [r for r in rs if r["fwd"] >= 0.35]
        hm = [r for r in rs if r["fwd"] < 0.35]
        b2 = sorted(g["b2turn"] for g in sub if g["b2turn"] is not None)
        L.append("    %-16s %3d games: forward barracks in %3.0f %% (turn %s); %.2f releases a game, %2.0f %% forward; forward %s, home %s" % (
            lab, len(sub), 100.0 * len(b2) / len(sub), "%d" % b2[len(b2) // 2] if b2 else "-", len(rs) / len(sub), 100.0 * len(fw) / max(1, len(rs)),
            mci([r["dmg"] for r in fw]), mci([r["dmg"] for r in hm])))
    L.append("  the futility persists: a release from turn 50 by what the two releases before it took (ours)")
    trip = []
    for g in have:
        rs = sorted([r for r in rel[(g["gid"], g["seat"], g["ver"])] if r["spawn"] >= 50], key=lambda r: r["spawn"])
        for a, b, c in zip(rs, rs[1:], rs[2:]):
            trip.append((a["dmg"] + b["dmg"], c, g))
    for lo, hi, lab in ((0, 0.5, "0"), (0.5, 2.5, "1-2"), (2.5, 6.5, "3-6"), (6.5, 999, "7+")):
        sub = [x for x in trip if lo <= x[0] < hi]
        L.append("    the two before took %-4s %s a release; of those, in lost races %2.0f %%, in won races %2.0f %%; from the forward barracks %2.0f %%" % (
            lab, mci([x[1]["dmg"] for x in sub]), 100.0 * sum(x[2]["race_lost"] for x in sub) / len(sub), 100.0 * sum(x[2]["race_won"] for x in sub) / len(sub),
            100.0 * sum(1 for x in sub if x[1]["fwd"] >= 0.35) / len(sub)))
    fut = [x for x in trip if x[0] < 0.5]
    futf = [x for x in fut if x[1]["fwd"] >= 0.35]
    L.append("    releases after two that took nothing: %.2f a game over all games; from the forward barracks %.2f a game, %s a release" % (
        len(fut) / float(len(have)), len(futf) / float(len(have)), mci([x[1]["dmg"] for x in futf])))

    # == 5. the race-beaters
    L += ["", "== 5. the opponents who beat us in races: our releases against them and theirs against us (from turn 30)"]
    for o in RIVALS:
        sub = [g for g in have if g["opp"] == o]
        a = [r for r in orel(sub) if r["spawn"] >= 30]
        t = [r for r in trel(sub) if r["spawn"] >= 30]
        L.append("  %-12s %2d games, lost races %d: ours %s a release from %.0f, cover %.2f, towers %.2f | theirs %s from %.0f, cover %.2f, towers %.2f; their groups: %s" % (
            o or "the boss", len(sub), sum(g["race_lost"] for g in sub), mci([r["dmg"] for r in a]), sum(r["d0"] for r in a) / max(1, len(a)),
            sum(r["qcov0"] for r in a) / max(1, len(a)), sum(r["etw0"] for r in a) / max(1, len(a)), mci([r["dmg"] for r in t]), sum(r["d0"] for r in t) / max(1, len(t)),
            sum(r["qcov0"] for r in t) / max(1, len(t)), sum(r["etw0"] for r in t) / max(1, len(t)),
            ", ".join("%s %d" % kv for kv in Counter(kind(x) for g in sub for x in groups(kn[(g["gid"], 1 - g["seat"], g["ver"])]) if x["spawn"] >= 30).most_common())))
    # == 6. the other levers' facts
    L += ["", "== 6. the other levers (the probe's rows of the play's games)"]
    f = A.fnum
    parts = []
    for a, b in ((0, 30), (30, 50), (50, 100), (100, 150), (150, 200), (200, 250)):
        rows_ = [r for g in have for r in g["op"][a:b]]
        parts.append("%d-%d %.0f %%" % (a, b - 1, 100.0 * sum(1 for r in rows_ if f(r["towersCov"]) == 0) / max(1, len(rows_))))
    L.append("  the enemy queen outside all her towers' ranges, share of turns: %s" % ", ".join(parts))
    for o in RIVALS:
        rows_ = [r for g in have if g["opp"] == o for r in g["op"][30:]]
        L.append("    vs %-12s from turn 30: %.1f %%" % (o or "the boss", 100.0 * sum(1 for r in rows_ if f(r["towersCov"]) == 0) / max(1, len(rows_))))
    tot = sum(1 for g in have for r in g["ts"][30:])
    L.append("  our gold from turn 30: 80 or more on %.1f %% of the turns, 160 or more on %.1f %% (a barracks more adds no release)" % (
        100.0 * sum(1 for g in have for r in g["ts"][30:] if f(r["gold"]) >= 80) / tot, 100.0 * sum(1 for g in have for r in g["ts"][30:] if f(r["gold"]) >= 160) / tot))
    L.append("  enemy mines our creeps tore down: %.2f a game (%.3f a release); in won races %.2f, lost races %.2f" % (
        sum(g["omines_creep"] for g in have) / len(have), sum(g["omines_creep"] for g in have) / max(1, sum(g["rel"] for g in have)),
        sum(g["omines_creep"] for g in have if g["race_won"]) / max(1, sum(1 for g in have if g["race_won"])),
        sum(g["omines_creep"] for g in have if g["race_lost"]) / max(1, sum(1 for g in have if g["race_lost"]))))
    lb = Counter((e["kind"], e["cause"]) for g in have for e in g["ev"] if e["event"] == "lost" and e["kind"].startswith("BARRACKS"))
    L.append("  our barracks lost: %s in %d games" % (", ".join("%s by %s %d" % (k[0], k[1], v) for k, v in lb.most_common()), len(have)))
    L.append("  a release from turn 30 by the enemy towers and their mean HP at the spawn (ours):")
    late = [r for r in orel(have) if r["spawn"] >= 30 and r["etw0"] >= 2]
    for t0, t1, lab in ((2, 3, "2"), (3, 4, "3"), (4, 5, "4"), (5, 7, "5-6")):
        L.append("    %-3s towers: %s" % (lab, " | ".join("HP %d-%d %s" % (lo, hi, mci([r["dmg"] for r in late if t0 <= r["etw0"] < t1 and lo <= r["ethp0"] / r["etw0"] < hi]))
                                                      for lo, hi in ((0, 450), (450, 600), (600, 700), (700, 900)))))
    # == 7. the local opponents' late defence beside Gold's (the probe's 35-turn window, as the local probes have only it)
    L += ["", "== 7. our releases from turn 100, the probe's damage (35-turn window), by the enemy towers: Gold (the play) and v21's local probes of the study after v21"]

    def late_line(name, ws, ngames):
        late = [w for w in ws if int(w["t"]) >= 100 and w["type"] == "K"]
        by = defaultdict(list)
        for w in late:
            by[min(int(w["enemyTowers"]), 6)].append(float(w["damage"]))
        return "  %-12s %4d games: %.2f releases a game, %.2f a release; by towers %s" % (
            name, ngames, len(late) / float(ngames), sum(float(w["damage"]) for w in late) / max(1, len(late)),
            ", ".join("%d: %.2f (n %d)" % (k, sum(v) / len(v), len(v)) for k, v in sorted(by.items()) if len(v) >= 5))
    L.append(late_line("Gold", [w for g in have for w in g["wv"]], len(have)))
    pdir = "replays/bench/study-2026-11-18-after-v21/probe"
    for lab, spec in (("v21-rival1", "rival1"), ("v21-turtle", "field?MINES_FIRST=1,KITE=1,TOWER_HP=700,MINES=2,TOWERS=6"),
                      ("v21-rush6", "rush6"), ("v21-flood", "flood"), ("v21-g1", "gboom")):
        p_ = os.path.join(pdir, lab, "waves.csv")
        if os.path.exists(p_):
            with open(p_, newline="", encoding="utf-8") as fh:
                ws = list(csv.DictReader(fh))
            L.append(late_line(lab, [w for w in ws if w["us"] == "1"], len(set(w["gid"] for w in ws))) + " [%s]" % spec)
    with open(out, "w", encoding="utf-8", newline="\n") as f_:
        f_.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
