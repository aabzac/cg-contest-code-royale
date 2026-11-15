"""Parts 2, 3, 5, 6 of the late-game reading: late-bleed races, turns with two towers or fewer, tower upkeep and errands,
the last 50 turns. Works on an arena probe ('v17', 'v16') or a local probe folder.
Usage: python -B -I late.py [name ...]"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean, se, boot_ci, boot_diff, prop_se

PH = ((0, 50), (50, 100), (100, 150), (150, 200), (200, 250))


def t_open(us, op):
    """The last turn after which our HP stays below theirs to the end (None if not behind at the end)."""
    n = min(len(us), len(op))
    if us[n - 1]["hpAfter"] >= op[n - 1]["hpAfter"]:
        return None
    t = n - 1
    while t >= 0 and us[t]["hpAfter"] < op[t]["hpAfter"]:
        t -= 1
    return t + 1


def is_topup(r):
    return r["cmd"] == "B" and r["what"] == "TOWER" and r["touchKind"] == "T" and r["site"] == r["touch"]


def episodes(us, lo=0, gap=1):
    """Contact episodes: maximal runs of turns with k250 > 0 (runs separated by fewer than `gap` clear turns are merged)."""
    eps, cur, clear = [], None, 0
    for r in us:
        if r["k250"] > 0:
            if cur is None:
                cur = [r["t"], r["t"]]
            cur[1] = r["t"]
            clear = 0
        elif cur is not None:
            clear += 1
            if clear >= gap:
                eps.append(tuple(cur))
                cur = None
    if cur is not None:
        eps.append(tuple(cur))
    return [e for e in eps if e[0] >= lo]


def mine_errand_turns(us):
    """Turns of walks to a mine after turn 50: from leaving an own tower's touch to the next touch of an own tower, around
    every turn with a BUILD ... MINE command (t >= 50)."""
    n = len(us)
    out = set()
    for r in us:
        if r["t"] < 50 or not (r["cmd"] == "B" and r["what"] == "MINE"):
            continue
        a = r["t"]
        while a > 0 and us[a]["touchKind"] != "T":
            a -= 1
        b = r["t"]
        while b < n - 1 and us[b]["touchKind"] != "T":
            b += 1
        for t in range(a + 1, b):
            out.add(t)
        out.add(r["t"])
    return out


def cause_low(us, ev):
    """For each turn t >= 50 with T <= 2: why (never: the towers never exceeded 2 up to t; giant / melt: the line was above 2
    and the losses since it last was include a giant's / only melts)."""
    lost = sorted((e["t"], e["cause"]) for e in ev if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] != "rebuilt")
    out = {}
    peak, last_ok = 0, -1
    for r in us:
        peak = max(peak, r["T"])
        if r["T"] >= 3:
            last_ok = r["t"]
        if r["t"] < 50 or r["T"] > 2:
            continue
        if peak <= 2:
            out[r["t"]] = "never"
        else:
            cs = [c for (t, c) in lost if t >= last_ok and t <= r["t"]]
            # giants if a giant's bust is among the losses that took the line under 3 or kept it there
            out[r["t"]] = "giant" if "giant" in cs else ("melt" if cs else "other")
    return out


def cf_flips(G, saved):
    """Counterfactual: game -> HP saved. A lost race flips if hpEnd + saved > oppHpEnd; a death is 'survived' if saved >= 1
    - hpAfter at the death (the HP below zero) and 'ahead' if also HP then exceeds the opponent's."""
    races = deaths = ahead = 0
    for gid, g in G.items():
        m = g["m"]
        s = saved.get(gid, 0)
        if m["race"] and not m["won"]:
            if m["hpEnd"] + s > m["oppHpEnd"]:
                races += 1
        elif m["dead"]:
            over = 1 - g["us"][-1]["hpAfter"]
            if s >= over:
                deaths += 1
                if s - over + 1 > g["op"][-1]["hpAfter"]:
                    ahead += 1
    return races, deaths, ahead


def run(name):
    G = load(name)
    n = len(G)
    print("\n" + "=" * 110)
    print("%s: %d games; won %d, deaths %d, lost races %d, won races %d" % (name, n, sum(1 for g in G.values() if g["m"]["won"]), sum(1 for g in G.values() if g["m"]["dead"]),
          sum(1 for g in G.values() if g["m"]["race"] and not g["m"]["won"]), sum(1 for g in G.values() if g["m"]["race"] and g["m"]["won"])))
    cls = {}
    for gid, g in G.items():
        m = g["m"]
        if m["race"] and not m["won"]:
            to = t_open(g["us"], g["op"])
            m["tOpen"] = to
            cls[gid] = "lost race, gap opens before t50" if (to is not None and to < 50) else "lost race, gap opens from t50 (late bleed)"
        elif m["race"]:
            cls[gid] = "won race"
        elif m["dead"]:
            cls[gid] = "death"
        else:
            cls[gid] = "kill/other"
    order = ["won race", "lost race, gap opens before t50", "lost race, gap opens from t50 (late bleed)", "death", "kill/other"]

    # ---------- Part 2 ----------
    print("\n## 2. Lost races: where the HP goes")
    lr = [g for gid, g in G.items() if cls[gid].startswith("lost race")]
    tos = [g["m"]["tOpen"] for g in lr]
    print("tOpen (last turn after which our HP stays below theirs) by phase 0-49/50-99/100-149/150-199/200-249: %s; equal at the end (lost by rank): %d" % (
        [sum(1 for t in tos if t is not None and a <= t < b) for a, b in PH], sum(1 for t in tos if t is None)))
    print("class | n | margin (their HP less ours) | per phase: our kd / their kd (deficit) for turns 0-49, 50-99, 100-149, 150-199, 200-249 | from t50: ours, theirs")
    for c in order[:4]:
        gs = [g for gid, g in G.items() if cls[gid] == c]
        if not gs:
            continue
        cells = []
        for a, b in PH:
            o = mean(sum(r["kd"] for r in g["us"] if a <= r["t"] < b) for g in gs)
            t = mean(sum(r["kd"] for r in g["op"] if a <= r["t"] < b) for g in gs)
            cells.append("%.1f/%.1f (%+.1f)" % (o, t, o - t))
        o50 = [sum(r["kd"] for r in g["us"] if r["t"] >= 50) for g in gs]
        t50 = [sum(r["kd"] for r in g["op"] if r["t"] >= 50) for g in gs]
        print("%-44s | %3d | %+.1f | %s | %.1f +- %.1f, %.1f +- %.1f" % (c, len(gs), mean(g["m"]["oppHpEnd"] - g["m"]["hpEnd"] for g in gs), " | ".join(cells), mean(o50), se(o50), mean(t50), se(t50)))
    print("\nContact turns from t50 (k250 > 0), by class: turns a game, kd a game; cover (own towers covering her) share of contact turns 0/1/2/3+ and kd per contact turn at each; own towers T, thpSum, towers under 700 HP (towersLow); the enemy knights within 250")
    for c in order[:4]:
        gs = [g for gid, g in G.items() if cls[gid] == c]
        if not gs:
            continue
        rows = [r for g in gs for r in g["us"] if r["t"] >= 50 and r["k250"] > 0]
        nr = max(1, len(rows))
        bycov = []
        for lo, hi in ((0, 0), (1, 1), (2, 2), (3, 9)):
            x = [r for r in rows if lo <= r["towersCov"] <= hi]
            bycov.append("%.0f %% @ %.2f" % (100.0 * len(x) / nr, mean(r["kd"] for r in x) if x else 0))
        print("%-44s | %.1f turns, %.1f kd | cover 0: %s; 1: %s; 2: %s; 3+: %s | T %.2f thpSum %.0f low %.2f | k250 %.2f, knights' HP within 250 %.0f" % (
            c, len(rows) / len(gs), sum(r["kd"] for r in rows) / len(gs), bycov[0], bycov[1], bycov[2], bycov[3],
            mean(r["T"] for r in rows), mean(r["thpSum"] for r in rows), mean(r["towersLow"] for r in rows), mean(r["k250"] for r in rows), mean(r["kHpSum250"] for r in rows)))
    print("\nkd from t50 by the queen's command on the turn (a game): top-up of the touched tower (under 700 / 700+), BUILD walk to an own tower, BUILD on/to a free site (TOWER / MINE / BARRACKS), MINE upgrade on an own mine, MOVE, WAIT")
    def cmdcat(r):
        if r["cmd"] == "M":
            return "MOVE"
        if r["cmd"] == "W":
            return "WAIT"
        if is_topup(r):
            return "topup<700" if r["touchHp"] < 700 else "topup700+"
        if r["targetKind"] == "T":
            return "walk to tower"
        if r["targetKind"] == "F":
            return "free:" + r["what"][:5]
        if r["targetKind"] == "M":
            return "own mine"
        return "other"
    cats = ["topup<700", "topup700+", "walk to tower", "free:TOWER", "free:MINE", "free:BARRA", "own mine", "MOVE", "WAIT", "other"]
    for c in order[:4]:
        gs = [g for gid, g in G.items() if cls[gid] == c]
        if not gs:
            continue
        tot = {k: [0, 0, 0] for k in cats}
        for g in gs:
            for r in g["us"]:
                if r["t"] < 50:
                    continue
                k = cmdcat(r)
                tot[k][0] += 1
                tot[k][1] += r["kd"]
                tot[k][2] += 1 if r["k250"] > 0 else 0
        print("%-44s | %s" % (c, "; ".join("%s %.1f turns (%.1f contact) %.2f kd" % (k, tot[k][0] / len(gs), tot[k][2] / len(gs), tot[k][1] / len(gs)) for k in cats if tot[k][0])))

    # ---------- Part 3 ----------
    print("\n## 3. Turns from t50 with two own towers or fewer")
    agg = {}
    per_game_low_kd, per_game_all_kd = {}, {}
    tot_turns = 0
    for gid, g in G.items():
        cz = cause_low(g["us"], g["ev"])
        lowkd = 0
        for r in g["us"]:
            if r["t"] < 50:
                continue
            tot_turns += 1
            c = cz.get(r["t"])
            if c is None:
                continue
            a = agg.setdefault(c, {"turns": 0, "kd": 0, "games": set(), "contact": 0})
            a["turns"] += 1
            a["kd"] += r["kd"]
            a["contact"] += 1 if r["k250"] > 0 else 0
            a["games"].add(gid)
            lowkd += r["kd"]
        per_game_low_kd[gid] = lowkd
        per_game_all_kd[gid] = sum(r["kd"] for r in g["us"] if r["t"] >= 50)
    games_low = sum(1 for gid in G if any(r["t"] >= 50 and r["T"] <= 2 for r in G[gid]["us"]))
    games_low10 = sum(1 for gid in G if sum(1 for r in G[gid]["us"] if r["t"] >= 50 and r["T"] <= 2) >= 10)
    xs = list(per_game_low_kd.values())
    lo, hi = boot_ci(xs)
    print("games with such a turn: %d of %d (10+ such turns: %d); turns: %.1f a game (%.1f %% of the turns from t50); HP lost to knights on them %.2f a game (95 %% %.2f..%.2f) of %.2f from t50 (%.0f %%); all kd of the game %.2f" % (
        games_low, n, games_low10, sum(a["turns"] for a in agg.values()) / n, 100.0 * sum(a["turns"] for a in agg.values()) / tot_turns, mean(xs), lo, hi,
        mean(per_game_all_kd.values()), 100.0 * sum(xs) / max(1, sum(per_game_all_kd.values())), mean(sum(r["kd"] for r in g["us"]) for g in G.values())))
    for c in ("never", "giant", "melt", "other"):
        if c in agg:
            a = agg[c]
            print("  %-6s games %3d, turns %.1f a game (contact %.1f), kd %.2f a game, %.3f a turn, %.3f a contact turn" % (c, len(a["games"]), a["turns"] / n, a["contact"] / n, a["kd"] / n, a["kd"] / a["turns"], a["kd"] / max(1, a["contact"])))
    # the 'never' group: what the queen did while under 3 towers after t50
    print("  why 'never' (the line never passed 2 up to the turn): the queen's state on those turns")
    st = {}
    cnt = 0
    for gid, g in G.items():
        cz = cause_low(g["us"], g["ev"])
        for r in g["us"]:
            if cz.get(r["t"]) != "never":
                continue
            cnt += 1
            if r["k250"] > 0:
                k = "knight within 250 (defence/kiting)"
            elif r["k500"] > 0:
                k = "knight within 500 (the hold, LADDER_CLEAR)"
            elif is_topup(r):
                k = "top-up, no knight within 500 (%s)" % ("700+" if r["touchHp"] >= 700 else "<700")
            elif r["cmd"] == "B" and r["what"] == "MINE" or r["targetKind"] == "M":
                k = "mine (income phase or errand), no knight within 500"
            elif r["cmd"] == "B" and r["what"] == "TOWER" and r["targetKind"] == "F":
                k = "walking to a new tower site"
            elif r["cmd"] == "B" and r["what"].startswith("BARR"):
                k = "barracks"
            else:
                k = "MOVE/other, no knight within 500"
            st[k] = st.get(k, 0) + 1
    for k, v in sorted(st.items(), key=lambda kv: -kv[1]):
        print("    %-55s %5.1f %%" % (k, 100.0 * v / max(1, cnt)))
    # results by time under 3 towers
    print("  result by the turns from t50 with T <= 2: none / 1-29 / 30+")
    for lo_, hi_ in ((0, 0), (1, 29), (30, 999)):
        gs = [g for g in G.values() if lo_ <= sum(1 for r in g["us"] if r["t"] >= 50 and r["T"] <= 2) <= hi_ and g["m"]["n"] > 50]
        if gs:
            print("    %3d-%3d: n %3d, won %3d (%.0f %%), deaths %d, lost races %d, enemy giants in %d, rating %.2f, kd from t50 %.1f" % (lo_, hi_, len(gs), sum(1 for g in gs if g["m"]["won"]), 100.0 * sum(1 for g in gs if g["m"]["won"]) / len(gs),
                  sum(1 for g in gs if g["m"]["dead"]), sum(1 for g in gs if g["m"]["race"] and not g["m"]["won"]), sum(1 for g in gs if any(r["eGiants"] > 0 for r in g["us"])),
                  mean(g["m"]["rating"] for g in gs), mean(sum(r["kd"] for r in g["us"] if r["t"] >= 50) for g in gs)))
    # counterfactual: halve the kd on those turns
    saved = {gid: per_game_low_kd[gid] / 2.0 for gid in G}
    print("  counterfactual, half the kd on those turns saved: lost races flipped %d, deaths survived %d (ahead of the opponent then: %d)" % cf_flips(G, saved))
    saved = {gid: float(per_game_low_kd[gid]) for gid in G}
    print("  counterfactual, all of it saved: lost races flipped %d, deaths survived %d (ahead: %d)" % cf_flips(G, saved))
    # towers by turn
    print("  own towers standing at t50/75/100/150/200 (games alive): " + "; ".join("t%d %.2f (T<=2 in %.0f %%, n %d)" % (t, mean(g["us"][t]["T"] for g in G.values() if len(g["us"]) > t),
          100.0 * mean(1 if g["us"][t]["T"] <= 2 else 0 for g in G.values() if len(g["us"]) > t), sum(1 for g in G.values() if len(g["us"]) > t)) for t in (50, 75, 100, 150, 200)))

    # ---------- Part 5 ----------
    print("\n## 5. Tower upkeep and errands (from t50)")
    tu, tu700, tu790, tulow_other = [], [], [], []
    melt, giant, melt_pump, melt_pump700, melt_any = [], [], 0, 0, 0
    built50, mines50 = [], []
    for gid, g in G.items():
        us, ev = g["us"], g["ev"]
        a = [r for r in us if r["t"] >= 50 and is_topup(r)]
        tu.append(len(a))
        tu700.append(sum(1 for r in a if r["touchHp"] >= 700))
        tu790.append(sum(1 for r in a if r["touchHp"] >= 790))
        tulow_other.append(sum(1 for r in a if r["touchHp"] >= 700 and r["minTHp"] < 400 and r["T"] >= 2))
        lost = [e for e in ev if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] != "rebuilt" and e["t"] >= 50]
        melt.append(sum(1 for e in lost if e["cause"] == "melt"))
        giant.append(sum(1 for e in lost if e["cause"] == "giant"))
        for e in lost:
            if e["cause"] != "melt":
                continue
            melt_any += 1
            w = [r for r in us if e["t"] - 20 <= r["t"] < e["t"]]
            p = [r for r in w if is_topup(r) and r["site"] != e["site"]]
            if len(p) >= 5:
                melt_pump += 1
            if sum(1 for r in p if r["touchHp"] >= 700) >= 5:
                melt_pump700 += 1
        built50.append(sum(1 for e in ev if e["us"] == 1 and e["event"] == "built" and e["kind"] == "TOWER" and e["t"] >= 50 and e["cause"] == "free"))
        mines50.append(sum(1 for e in ev if e["us"] == 1 and e["event"] == "built" and e["kind"] == "MINE" and e["t"] >= 50))
    print("top-ups of the touched tower from t50: %.1f a game (+- %.1f); at 700+ HP: %.1f (+- %.1f); at 790+: %.1f; at 700+ while another own tower is under 400 HP: %.1f" % (mean(tu), se(tu), mean(tu700), se(tu700), mean(tu790), mean(tulow_other)))
    print("towers lost from t50: melt %.2f a game (games with one %d), giants %.2f a game; melted towers: %d, of them %d melted while she topped up another tower on 5+ of the 20 turns before (%d with 5+ of those top-ups at 700+)" % (
        mean(melt), sum(1 for x in melt if x > 0), mean(giant), melt_any, melt_pump, melt_pump700))
    print("towers built on a free site from t50: %.2f a game; mines built from t50: %.2f a game" % (mean(built50), mean(mines50)))
    # the weakest tower's HP at t100/150/200 and the line's HP
    for t in (100, 150, 200, 240):
        gs = [g for g in G.values() if len(g["us"]) > t and g["us"][t]["T"] > 0]
        if gs:
            print("  t%d (n %d): towers %.2f, thpSum %.0f (%.0f a tower), under 700 HP %.2f, weakest %.0f; turns of range left before the weakest melts %.0f" % (t, len(gs), mean(g["us"][t]["T"] for g in gs), mean(g["us"][t]["thpSum"] for g in gs),
                  mean(g["us"][t]["thpSum"] / g["us"][t]["T"] for g in gs), mean(g["us"][t]["towersLow"] for g in gs), mean(g["us"][t]["minTHp"] for g in gs), mean(g["us"][t]["minTHp"] / 4.0 for g in gs)))
    # contact episodes from t50 by the queen's state at the start
    print("contact episodes that start from t50 (k250 > 0 after a clear turn), by her state on the turn before the first contact turn:")
    ep = {}
    for gid, g in G.items():
        us = g["us"]
        er = mine_errand_turns(us)
        for (a, b) in episodes(us, 50):
            if a == 0:
                continue
            p = us[a - 1]
            if (a - 1) in er or a in er:
                k = "mine walk (errand or income phase)"
            elif p["touchKind"] == "T":
                k = "touching an own tower"
            elif p["cmd"] == "B" and p["targetKind"] == "F":
                k = "walking to a free site (tower/barracks)"
            elif p["cmd"] == "B" and p["targetKind"] == "T":
                k = "walking to an own tower"
            else:
                k = "MOVE/other off the towers"
            kd = sum(r["kd"] for r in us[a:b + 1])
            ep.setdefault(k, []).append((kd, b - a + 1, us[a]["towersCov"], us[a]["k250"], us[a]["kHpSum250"], gid))
    allk = [x for v in ep.values() for x in v]
    print("  all: %d episodes (%.1f a game), kd %.2f an episode, %.1f turns" % (len(allk), len(allk) / n, mean(x[0] for x in allk), mean(x[1] for x in allk)))
    for k, v in sorted(ep.items(), key=lambda kv: -len(kv[1])):
        lo, hi = boot_ci([x[0] for x in v])
        print("  %-42s n %4d (%.2f a game), kd %.2f an episode (95 %% %.2f..%.2f), %.1f turns, cover at the start %.2f (uncovered %.0f %%), knights within 250 at the start %.2f (HP %.0f); kd a game %.2f" % (
            k, len(v), len(v) / n, mean(x[0] for x in v), lo, hi, mean(x[1] for x in v), mean(x[2] for x in v), 100.0 * mean(1 if x[2] == 0 else 0 for x in v), mean(x[3] for x in v), mean(x[4] for x in v), sum(x[0] for x in v) / n))
    base = [x[0] for x in ep.get("touching an own tower", [])]
    for k in ("mine walk (errand or income phase)", "walking to a free site (tower/barracks)", "MOVE/other off the towers"):
        if k in ep and base:
            v = [x[0] for x in ep[k]]
            lo, hi = boot_diff(base, v)
            print("  %s less 'touching an own tower': %+.2f HP an episode (95 %% %+.2f..%+.2f); excess a game %.2f" % (k, mean(v) - mean(base), lo, hi, (mean(v) - mean(base)) * len(v) / n))

    # ---------- Part 6 ----------
    print("\n## 6. The last 50 turns")
    alive = [g for g in G.values() if len(g["us"]) > 200]
    print("games with both queens alive at t200: %d" % len(alive))
    def status(g):
        d = g["us"][200]["hp"] - g["op"][200]["hp"]
        return "trail" if d < 0 else ("level" if d == 0 else "lead")
    for s in ("lead", "level", "trail"):
        gs = [g for g in alive if status(g) == s]
        if not gs:
            continue
        won = sum(1 for g in gs if g["m"]["won"])
        print("  %s at t200: n %d, won %d (%.0f %%), deaths %d, lost races %d, kills %d; gap at t200 %+.1f (median %+.0f); HP lost t200-249 ours %.2f theirs %.2f" % (s, len(gs), won, 100.0 * won / len(gs), sum(1 for g in gs if g["m"]["dead"]),
              sum(1 for g in gs if g["m"]["race"] and not g["m"]["won"]), sum(1 for g in gs if g["m"]["kill"]), mean(g["us"][200]["hp"] - g["op"][200]["hp"] for g in gs),
              sorted(g["us"][200]["hp"] - g["op"][200]["hp"] for g in gs)[len(gs) // 2],
              mean(g["us"][200]["hp"] - g["us"][-1]["hpAfter"] for g in gs), mean(g["op"][200]["hp"] - g["op"][-1]["hpAfter"] for g in gs)))
    tr = [g for g in alive if status(g) == "trail"]
    if tr:
        gaps = [g["op"][200]["hp"] - g["us"][200]["hp"] for g in tr]
        print("  trailing at t200 by: 1-5 HP %d, 6-10 %d, 11-20 %d, 21+ %d; of those within 5: won %d of %d; within 10: won %d of %d" % (
            sum(1 for x in gaps if x <= 5), sum(1 for x in gaps if 5 < x <= 10), sum(1 for x in gaps if 10 < x <= 20), sum(1 for x in gaps if x > 20),
            sum(1 for g in tr if g["op"][200]["hp"] - g["us"][200]["hp"] <= 5 and g["m"]["won"]), sum(1 for x in gaps if x <= 5),
            sum(1 for g in tr if g["op"][200]["hp"] - g["us"][200]["hp"] <= 10 and g["m"]["won"]), sum(1 for x in gaps if x <= 10)))
    for s, gs in (("trail", tr), ("lead", [g for g in alive if status(g) == "lead"])):
        if not gs:
            continue
        tot = {}
        cnt = 0
        for g in gs:
            for r in g["us"][200:]:
                cnt += 1
                if r["cmd"] == "M":
                    k = "MOVE"
                elif is_topup(r):
                    k = "top-up <700" if r["touchHp"] < 700 else "top-up 700+"
                elif r["cmd"] == "B" and r["targetKind"] == "T":
                    k = "walk to own tower"
                elif r["cmd"] == "B" and r["targetKind"] == "F":
                    k = "free site: " + r["what"]
                elif r["cmd"] == "B":
                    k = "other build (" + r["what"] + ")"
                else:
                    k = "WAIT"
                tot[k] = tot.get(k, 0) + 1
        ourK = [sum(4 * w["barracks"] for w in g["wv"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= 200) for g in gs]
        theirK = [sum(4 * w["barracks"] for w in g["wv"] if w["us"] == 0 and w["type"] == "K" and w["t"] >= 200) for g in gs]
        lastrel = [max([w["t"] for w in g["wv"] if w["us"] == 1 and w["type"] == "K"] or [-1]) for g in gs]
        print("  %s (n %d): the queen's turns 200-249: %s" % (s, len(gs), "; ".join("%s %.0f %%" % (k, 100.0 * v / cnt) for k, v in sorted(tot.items(), key=lambda kv: -kv[1]))))
        print("    at t200: our income %.2f theirs %.2f; gold ours %.0f theirs %.0f; our barracks %.2f, towers %.2f theirs %.2f; our knights alive %.1f theirs %.1f" % (
            mean(g["us"][200]["income"] for g in gs), mean(g["op"][200]["income"] for g in gs), mean(g["us"][200]["gold"] for g in gs), mean(g["op"][200]["gold"] for g in gs),
            mean(g["us"][200]["B"] for g in gs), mean(g["us"][200]["T"] for g in gs), mean(g["op"][200]["T"] for g in gs), mean(g["us"][200]["oKnights"] for g in gs), mean(g["us"][200]["eKnights"] for g in gs)))
        end = [g for g in gs if len(g["us"]) == 250]
        print("    knights released from t200: ours %.1f theirs %.1f; our gold unspent at the end (games to t249, n %d): %.0f (80+ in %d games, 160+ in %d); our last release at turn %.0f (median)" % (
            mean(ourK), mean(theirK), len(end), mean(g["us"][-1]["gold"] for g in end) if end else float("nan"), sum(1 for g in end if g["us"][-1]["gold"] >= 80), sum(1 for g in end if g["us"][-1]["gold"] >= 160),
            sorted(lastrel)[len(lastrel) // 2]))
        con = [r for g in gs for r in g["us"][200:] if r["k250"] > 0]
        print("    contact turns 200-249: %.1f a game, kd %.2f a game, cover %.2f, uncovered %.1f %%; enemy giants out in %d games" % (len(con) / len(gs), sum(r["kd"] for r in con) / len(gs), mean(r["towersCov"] for r in con) if con else 0,
              100.0 * mean(1 if r["towersCov"] == 0 else 0 for r in con) if con else 0, sum(1 for g in gs if any(r["eGiants"] > 0 for r in g["us"][200:]))))
    # lead at 200 and lose
    ll = [g for g in alive if status(g) == "lead" and not g["m"]["won"]]
    if ll:
        print("  lead at t200 and lost: %d (deaths %d, lost races %d); lead at t200 %.1f; HP lost 200-249 ours %.1f theirs %.1f; enemy giants in %d; own towers at t200 %.2f; the opp's income at t200 %.1f ours %.1f" % (
            len(ll), sum(1 for g in ll if g["m"]["dead"]), sum(1 for g in ll if g["m"]["race"]), mean(g["us"][200]["hp"] - g["op"][200]["hp"] for g in ll),
            mean(g["us"][200]["hp"] - g["us"][-1]["hpAfter"] for g in ll), mean(g["op"][200]["hp"] - g["op"][-1]["hpAfter"] for g in ll),
            sum(1 for g in ll if any(r["eGiants"] > 0 for r in g["us"])), mean(g["us"][200]["T"] for g in ll), mean(g["op"][200]["income"] for g in ll), mean(g["us"][200]["income"] for g in ll)))
        for g in ll:
            us = g["us"]
            con = [r for r in us[200:] if r["k250"] > 0]
            print("    lead %+d at t200 -> end %d:%d (%s), turns %d; towers at t200 %d -> end %d; kd 200+ %d (cover0 %d, on BUILD turns %d, on MOVE %d); giants %s; rating %.1f" % (
                us[200]["hp"] - g["op"][200]["hp"], g["m"]["hpEnd"], g["m"]["oppHpEnd"], "death" if g["m"]["dead"] else "race", len(us), us[200]["T"], us[-1]["T"],
                sum(r["kd"] for r in us[200:]), sum(r["kd"] for r in us[200:] if r["towersCov"] == 0), sum(r["kd"] for r in us[200:] if r["cmd"] == "B"), sum(r["kd"] for r in us[200:] if r["cmd"] == "M"),
                "yes" if any(r["eGiants"] > 0 for r in us) else "no", g["m"]["rating"]))
    wl = [g for g in alive if status(g) == "trail" and g["m"]["won"]]
    print("  trail at t200 and won: %d" % len(wl))


if __name__ == "__main__":
    for name in (sys.argv[1:] or ["v17", "v16"]):
        run(name)
