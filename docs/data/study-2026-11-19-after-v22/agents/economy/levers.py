"""The levers of our economy measured on the play's 696 Gold games: the opening's mines, the mines that run dry and their
replacement, the mines the enemy's knights tear down, the late dead top-ups beyond DEAD_MINE's reach, and what a knight
release buys.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/economy/levers.py OUT.txt

Definitions as in anatomy.py and safe.py (the sites rebuilt by econ_state.py; the state before a turn), and:
- the opening's maximum: the summed maximum rate of our first two mines;
- a mine's run-out turn at K: the first turn its gold is below K times its rate (it runs dry within K turns);
- the replacement: the first own mine built after a mine's run-out turn at K (any site);
- a release's damage: the probe's waves.csv "damage" (the HP the enemy queen loses to knights in the 35 turns after the
  training starts, on turns with our knights within 250 of her; overlapping windows count twice);
- the potential gold of a mine site at turn t: min(its gold, its maximum rate x (the game's last turn - t - the walk
  there at 60 a turn - the upgrades)), the gold a mine built then would pay by the game's end if it stood to the end;
- intervals: mean +- 1.96 SD / sqrt(n); ratios of counts with a binomial SD.
"""
import importlib.util
import math
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("econ_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
E = C.E
mean, ci, quart = C.mean, C.ci, C.quart
_s = importlib.util.spec_from_file_location("econ_safe", os.path.join(HERE, "safe.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)


def extra(t, st, g):
    x = S.extra(t, st, g)
    if x is None:
        return None
    us = g["us"]
    mine_t = E.towers_of(st, us)
    x["mine_cover"] = {i: E.cover_count(st["x"][i], st["y"][i], mine_t) for i in range(24) if st["typ"][i] == "M" and st["own"][i] == us}
    x["mine_gold"] = {i: (st["gold"][i], st["rate"][i]) for i in range(24) if st["typ"][i] == "M" and st["own"][i] == us}
    x["towers"] = len(mine_t)
    return x


def pct(k, n):
    if n == 0:
        return "-"
    p = k / float(n)
    return "%.1f %% (+- %.1f)" % (100 * p, 196 * math.sqrt(p * (1 - p) / n))


def line(name, gs):
    if not gs:
        return "    %-34s no games" % name
    return "    %-34s %3d games: won %s, deaths %s, lost races %d; booming %d, a giant barracks %d; rating %.2f; income at turn 100 ours %.2f, theirs %.2f; gold mined ours %.0f, theirs %.0f" % (
        name, len(gs), pct(sum(g["won"] for g in gs), len(gs)), pct(sum(g["death"] for g in gs), len(gs)), sum(g["race_lost"] for g in gs),
        sum(1 for g in gs if g["cls"] == "booming"), sum(1 for g in gs if g["cls"] == "giant barracks"), mean(g["rating"] for g in gs),
        mean(g["econ"][g["us"]]["inc"][100] if len(g["econ"][g["us"]]["inc"]) > 100 else None for g in gs),
        mean(g["econ"][g["them"]]["inc"][100] if len(g["econ"][g["them"]]["inc"]) > 100 else None for g in gs),
        mean(sum(g["econ"][g["us"]]["mined"]) for g in gs), mean(sum(g["econ"][g["them"]]["mined"]) for g in gs))


def main():
    out = sys.argv[1]
    gs = C.games(extra)
    L = ["The levers of our economy (docs/data/study-2026-11-19-after-v22/agents/economy/levers.py): the play's %d games." % len(gs)]

    # == 1. the opening's mines
    L += ["", "== 1. the opening: our first two mines' summed maximum rate (the map is mirrored: the opponent's home sites are the same)"]
    for lo, hi, name in ((0, 3, "3 or less"), (4, 4, "4"), (5, 5, "5"), (6, 99, "6 or more")):
        sub = []
        for g in gs:
            ms = sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])[:2]
            if len(ms) < 2:
                continue
            cap = ms[0]["maxm"] + ms[1]["maxm"]
            if lo <= cap <= hi:
                sub.append(g)
        L.append(line("opening maximum " + name, sub))
    # the second mine's site against the best site at the same walk
    better, n2, gain = 0, 0, []
    for g in gs:
        ms = sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])
        if len(ms) < 2 or ms[1]["t"] > 10:
            continue
        sx, sy, sr, g0, maxm = E.mapgen(g["seed"])
        t0 = ms[0]["t"] + 1
        r0 = g["ts"][t0]
        qx, qy = float(r0["qx"]), float(r0["qy"])
        d_act = math.hypot(sx[ms[1]["site"]] - qx, sy[ms[1]["site"]] - qy)
        cands = [i for i in range(24) if i not in (ms[0]["site"],) and C.on_half(g["us"], sx[i], sy[i]) and math.hypot(sx[i] - qx, sy[i] - qy) <= d_act + 120]
        best = max(maxm[i] for i in cands) if cands else maxm[ms[1]["site"]]
        n2 += 1
        if best > ms[1]["maxm"]:
            better += 1
            gain.append(best - ms[1]["maxm"])
    L.append("  the second mine: %d games; a site with a higher maximum within 120 more walk on the own half in %d (%.0f %%), by %.2f rate on average there" % (
        n2, better, 100.0 * better / max(1, n2), mean(gain)))

    # == 2. the opening's two mines run dry together
    L += ["", "== 2. the opening's two mines: the turns they end, the gap between them, the income after"]
    e1, e2, dd, inc_after = [], [], [], []
    for g in gs:
        ms = sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])[:2]
        if len(ms) < 2 or ms[0]["cause"] != "exhausted" or ms[1]["cause"] != "exhausted":
            continue
        e1.append(min(ms[0]["end"], ms[1]["end"]))
        e2.append(max(ms[0]["end"], ms[1]["end"]))
        dd.append(abs(ms[0]["end"] - ms[1]["end"]))
        t = max(ms[0]["end"], ms[1]["end"]) + 1
        inc = g["econ"][g["us"]]["inc"]
        if t + 20 < len(inc):
            inc_after.append((inc[min(ms[0]["end"], ms[1]["end"])], inc[t], inc[t + 20]))
    L.append("  both ran dry in %d games: the first on turn %s, the second on %s, %s turns apart; the income before the first %.2f, after the second %.2f, 20 turns later %.2f" % (
        len(dd), quart(e1), quart(e2), quart(dd), mean(x[0] for x in inc_after), mean(x[1] for x in inc_after), mean(x[2] for x in inc_after)))

    # == 3. the run-out and the replacement
    L += ["", "== 3. the mines that ran dry: the replacement after the run-out turn at K (calm turns with a mine site within 400 between the run-out turn and the exhaustion; the replacement's turn after the exhaustion)"]
    for K in (10, 20, 30):
        rows = []
        for g in gs:
            ms = sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])
            for m in ms:
                if m["cause"] != "exhausted":
                    continue
                te = m["end"]
                tk = None
                for t in range(m["t"], te + 1):
                    x = g["extra"][t] if t < len(g["extra"]) else None
                    if x and m["site"] in x["mine_gold"]:
                        gl, rt = x["mine_gold"][m["site"]]
                        if rt > 0 and gl < K * rt:
                            tk = t
                            break
                if tk is None:
                    continue
                calm = sum(1 for t in range(tk, te) if int(g["ts"][t]["k500"]) == 0 and g["extra"][t] and g["extra"][t]["sites"] and g["extra"][t]["sites"][0][0] < 400)
                later = [r["t"] for r in ms if r["t"] >= tk and r is not m]
                rep = min(later) - te if later else None
                inc = g["econ"][g["us"]]["inc"]
                rows.append((te, tk, calm, rep, inc[tk] if tk < len(inc) else None, len(inc) - te))
        fin = [r[3] for r in rows if r[3] is not None]
        L.append("  K %2d: %d mines; the run-out turn %s; calm turns with a site within 400 between it and the exhaustion %.1f (none in %d); the replacement %s turns "
                 "after the exhaustion (before it in %d, none in %d); our income at the run-out turn %.2f (below 3 in %d)" % (
                     K, len(rows), quart(r[1] for r in rows), mean(r[2] for r in rows), sum(1 for r in rows if r[2] == 0), quart(fin),
                     sum(1 for v in fin if v < 0), len(rows) - len(fin), mean(r[4] for r in rows), sum(1 for r in rows if r[4] is not None and r[4] < 3)))
    # The valleys a replacement at the exhaustion would close: each replacement built earlier by its delay shifts the chain
    # of mines after it, so the game's gold rises by the delays' rate-turns, as far as the mines standing at the end have
    # gold left to give (the chain's last mine pays the shift).
    gain_g, delays = [], []
    for g in gs:
        ms = sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])
        a = 0.0
        for m in ms:
            if m["cause"] != "exhausted":
                continue
            te = m["end"]
            later = [r for r in ms if r["t"] > te]
            if not later:
                continue
            r = min(later, key=lambda x: x["t"])
            delays.append(r["t"] - te)
            a += r["maxm"] * (r["t"] - te)
        b = sum(r["left"] for r in ms if r["cause"] == "end")
        gain_g.append(min(a, b))
    mu, h = ci(gain_g)
    L.append("  an exhaustion followed by a later mine: %d, the delay %s turns; the gold the replacements at the exhaustion would add by the game's end "
             "(min of the delays' rate-turns and the gold left in the mines standing at the end): %.1f +- %.1f a game" % (len(delays), quart(delays), mu, h))

    # == 4. the mines torn down by the enemy's knights
    L += ["", "== 4. our mines from the third on: torn down (creep or queen) or not, by the own towers covering the site at its build and how far forward it lies (the probe's fwd)"]
    rows = []
    for g in gs:
        ms = sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])
        evb = {(int(e["t"]), int(e["site"])): e for e in g["ev"] if e["event"] == "built" and e["kind"] == "MINE"}
        for m in ms[2:]:
            x = g["extra"][m["t"] + 1] if m["t"] + 1 < len(g["extra"]) else None
            cov = x["mine_cover"].get(m["site"]) if x else None
            e = evb.get((m["t"], m["site"]))
            if cov is None or e is None:
                continue
            rows.append((cov, float(e["fwd"]), m["cause"] in ("creep", "queen", "at once"), m, g))
    for name, f in (("covered by no own tower", lambda r: r[0] == 0), ("by one", lambda r: r[0] == 1), ("by two", lambda r: r[0] == 2), ("by three or more", lambda r: r[0] >= 3)):
        sub = [r for r in rows if f(r)]
        if sub:
            L.append("    %-24s %4d mines: torn down %s; paid %.0f, lived %.0f turns; fwd %.2f" % (
                name, len(sub), pct(sum(1 for r in sub if r[2]), len(sub)), mean(r[3]["paid"] for r in sub), mean(r[3]["end"] - r[3]["t"] for r in sub), mean(r[1] for r in sub)))
    for name, f in (("fwd below 0.25", lambda r: r[1] < 0.25), ("0.25-0.35", lambda r: 0.25 <= r[1] < 0.35), ("0.35-0.45", lambda r: 0.35 <= r[1] < 0.45), ("0.45 and up", lambda r: r[1] >= 0.45)):
        sub = [r for r in rows if f(r)]
        if sub:
            L.append("    %-24s %4d mines: torn down %s; paid %.0f; covered by %.2f own towers" % (
                name, len(sub), pct(sum(1 for r in sub if r[2]), len(sub)), mean(r[3]["paid"] for r in sub), mean(r[0] for r in sub)))
    for c in ("giant barracks", "booming", "neither"):
        sub = [r for r in rows if r[4]["cls"] == c]
        L.append("    %-24s %4d mines: torn down %s" % (c, len(sub), pct(sum(1 for r in sub if r[2]), len(sub))))

    # == 5. what a knight release buys
    L += ["", "== 5. our knight releases: the damage in the 35 turns after (waves.csv), by phase and class; the knights' price is 80 gold"]
    for a, b in ((0, 50), (50, 100), (100, 150), (150, 200), (200, 250)):
        for c in ("all", "booming", "neither", "giant barracks"):
            ds = []
            for g in gs:
                if c != "all" and g["cls"] != c:
                    continue
                for w in g["wv"]:
                    if w["type"] == "K" and a <= int(w["t"]) < b:
                        ds.append(float(w["damage"]) / max(1, int(w["barracks"])))
            mu, h = ci(ds)
            L.append("  turns %3d-%3d, %-15s %4d releases: %.2f +- %.2f HP a release" % (a, b - 1, c, len(ds), mu, h))

    # == 6. the late dead top-ups beyond DEAD_MINE's reach
    L += ["", "== 6. the calm top-ups of a tower at 700 HP or more from turn 100 whose nearest mine site lies 400-700 away: when, the site, the gold a mine there could still pay, the knights' return"]
    rows = []
    for g in gs:
        nT = len(g["ts"])
        back = S.knights_back(g["ts"])
        seen = set()
        for t in range(100, nT):
            r = g["ts"][t]
            k = S.kind(r)
            x = g["extra"][t]
            if int(r["k500"]) > 0 or k not in ("top-up 700-789", "top-up 790+") or not (x and x["sites"]):
                continue
            d, mm, gold, site, cov = x["sites"][0]
            if not (400 <= d < 700):
                continue
            walk = int(math.ceil((d - 100) / 60.0))
            pot = max(0, min(gold, mm * (nT - t - walk - (mm - 1))))
            errand = 2 * walk + mm
            rows.append((g, t, d, mm, gold, pot, errand, back[t], site not in seen, cov))
            seen.add(site)
    ng = len(gs)
    first = [r for r in rows if r[8]]
    L.append("  %d such turns (%.1f a game) in %d games; on turn %s; the site %s away, its maximum rate %.2f, gold %.0f, covered by %.2f own towers" % (
        len(rows), len(rows) / float(ng), len(set(r[0]["gid"] for r in rows)), quart(r[1] for r in rows), quart(r[2] for r in rows),
        mean(r[3] for r in rows), mean(r[4] for r in rows), mean(r[9] for r in rows)))
    L.append("  the first such turn for each site (%d): the potential gold %.0f (quartiles %s); the errand (there, the upgrades, back) %s turns; a knight within 500 again "
             "before the errand ends in %s" % (
                 len(first), mean(r[5] for r in first), quart(r[5] for r in first), quart(r[6] for r in first),
                 pct(sum(1 for r in first if r[7] is not None and r[7] < r[6]), len(first))))
    per = defaultdict(float)
    for r in first:
        per[r[0]["gid"]] += r[5]
    best = defaultdict(float)
    for r in first:
        best[r[0]["gid"]] = max(best[r[0]["gid"]], r[5])
    L.append("  the best such site's potential gold a game: %.1f over all %d games (%.0f in the %d games that have one)" % (
        sum(best.values()) / ng, ng, mean(list(best.values())), len(best)))
    for c in ("giant barracks", "booming", "neither"):
        sub = [g for g in gs if g["cls"] == c]
        L.append("    %-15s %.1f turns a game; the best site's potential gold %.1f a game" % (
            c, sum(1 for r in rows if r[0]["cls"] == c) / float(len(sub)), sum(v for gid, v in best.items() if any(g["gid"] == gid for g in sub)) / float(len(sub))))
    for res, f in (("won", lambda g: g["won"]), ("lost races", lambda g: g["race_lost"]), ("deaths", lambda g: g["death"])):
        sub = [g for g in gs if f(g)]
        ids = set(g["gid"] for g in sub)
        L.append("    %-15s %3d games: %.1f turns a game; the best site's potential gold %.1f a game" % (
            res, len(sub), sum(1 for r in rows if r[0]["gid"] in ids) / float(len(sub)), sum(v for gid, v in best.items() if gid in ids) / float(len(sub))))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
