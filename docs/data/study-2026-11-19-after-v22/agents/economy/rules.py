"""The candidate economy rules counted on the play's recorded positions: the turns each would act on, what the queen did
then, the walk it asks for, the knights' return, and the gold it would add (an estimate: the opponents and the rest of
our play kept as recorded).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/economy/rules.py OUT.txt

The rules (MainBot's terms; the ladder's income target is INCOME_TARGET = 3, MINE_WAIT = 30):
- DRY=K: a mine with less gold than K times its rate counts as gone for the ladder's income (its mine phase and the touch
  rule's mine), so the replacement is sought K turns before the mine runs dry. Acts on a turn (from turn 30, two own
  towers or more: MINE_WAIT) where the income without those mines is below 3 and the income with them is not.
- BOOM=I: while the opponent holds four mines or more (PRESS_MINES' marker) and four own towers stand, the ladder's
  income target is I instead of 3. Acts on a turn with the income below I and not below 3.
- LATE=N: the ladder's income target is 4 once N own towers stand. Acts on a turn with the income 3 (not below: the
  ladder's own mine phase) and N towers; an episode starts on the first calm turn of a run of such turns.
- BACK: the mine phase's site is the free gold site with the smallest fwd (the probe's measure: 0 at the own corner, 1 at
  the enemy's) within 150 more walk than the ladder's choice (the free gold site nearest the midpoint of the queen and
  home, outside the enemy towers' ranges). Counted on our mines from the third on.
The ladder's target is computed here with the true gold (the bot assumes 225 for a site it has not seen; it sees within
300 of the queen and its own mines), without SAFE_LADDER's walk test.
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
W, H = 1920, 1000


def fwd(p, x, y):
    hx, hy = (0, 0) if p == 0 else (W, H)
    ex, ey = W - hx, H - hy
    dx, dy = ex - hx, ey - hy
    return ((x - hx) * dx + (y - hy) * dy) / float(dx * dx + dy * dy)


def extra(t, st, g):
    us = g["us"]
    if t >= len(g["ts"]):
        return None
    r = g["ts"][t]
    qx, qy = float(r["qx"]), float(r["qy"])
    hx, hy = (0, 0) if us == 0 else (W, H)
    foe_t = E.towers_of(st, 1 - us)
    mine_t = E.towers_of(st, us)
    mines = [(st["gold"][i], st["rate"][i], st["maxm"][i], i) for i in range(24) if st["typ"][i] == "M" and st["own"][i] == us]
    emines = sum(1 for i in range(24) if st["typ"][i] == "M" and st["own"][i] == 1 - us)
    # the ladder's mine target: the free gold site nearest the midpoint of the queen and home, outside the enemy towers
    cx, cy = (qx + hx) / 2.0, (qy + hy) / 2.0
    cands = [i for i in range(24) if st["typ"][i] == "F" and st["gold"][i] > 0 and not E.covered(st["x"][i], st["y"][i], foe_t)]
    tgt = min(cands, key=lambda i: (st["x"][i] - cx) ** 2 + (st["y"][i] - cy) ** 2) if cands else None
    info = None
    if tgt is not None:
        d = math.hypot(st["x"][tgt] - qx, st["y"][tgt] - qy)
        back = [i for i in cands if math.hypot(st["x"][i] - qx, st["y"][i] - qy) <= d + 150]
        bk = min(back, key=lambda i: fwd(us, st["x"][i], st["y"][i]))
        info = {"site": tgt, "d": d, "maxm": st["maxm"][tgt], "gold": st["gold"][tgt], "fwd": fwd(us, st["x"][tgt], st["y"][tgt]),
                "cov": E.cover_count(st["x"][tgt], st["y"][tgt], mine_t), "back": bk, "back_fwd": fwd(us, st["x"][bk], st["y"][bk]),
                "back_d": math.hypot(st["x"][bk] - qx, st["y"][bk] - qy), "back_cov": E.cover_count(st["x"][bk], st["y"][bk], mine_t)}
    return {"mines": mines, "emines": emines, "towers": len(mine_t), "tgt": info}


def main():
    out = sys.argv[1]
    gs = C.games(extra)
    ng = float(len(gs))
    L = ["The candidate economy rules on the play's recorded positions (docs/data/study-2026-11-19-after-v22/agents/economy/rules.py): %d games." % len(gs)]

    # == DRY=K
    L += ["", "== 1. DRY=K: the replacement sought K turns before a mine runs dry"]
    for K in (10, 15, 20, 25, 30):
        cnt = Counter()
        events = []  # per game: first act turn of each episode
        gain = []
        for g in gs:
            back = S.knights_back(g["ts"])
            nT = len(g["ts"])
            ms = sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])
            builds = [r["t"] for r in ms]
            ep_start = None
            game_gain = 0.0
            left_end = sum(r["left"] for r in ms if r["cause"] == "end")
            for t in range(30, nT):
                x = g["extra"][t]
                r = g["ts"][t]
                if x is None or x["towers"] < 2:
                    ep_start = None
                    continue
                inc = sum(m[1] for m in x["mines"])
                eff = sum(m[1] for m in x["mines"] if m[0] >= K * m[1])
                act = eff < 3 <= inc
                if not act:
                    ep_start = None
                    continue
                cnt["turns"] += 1
                calm = int(r["k500"]) == 0
                cnt["calm"] += int(calm)
                cnt[S.kind(r)] += 1
                if ep_start is None:
                    ep_start = t
                    # the episode: the first calm turn from here while the rule acts; the walk to the ladder's target
                    tc = next((k for k in range(t, min(nT, t + K)) if int(g["ts"][k]["k500"]) == 0 and g["extra"][k] and g["extra"][k]["tgt"]), None)
                    nxt = next((b for b in builds if b >= t), None)
                    if tc is not None:
                        tg = g["extra"][tc]["tgt"]
                        walk = int(math.ceil(max(0.0, tg["d"] - 100) / 60.0))
                        pred = tc + walk
                        met = back[tc] is not None and back[tc] < walk + tg["maxm"]
                        events.append((t, tc, walk, nxt, pred, met, tg["cov"], tg["fwd"], x["towers"]))
                        if nxt is not None and nxt > pred:
                            game_gain += tg["maxm"] * (nxt - pred)
                    else:
                        events.append((t, None, None, nxt, None, None, None, None, x["towers"]))
            gain.append(min(game_gain, left_end))
        ok = [e for e in events if e[1] is not None]
        mu, h = ci(gain)
        L.append("  K %2d: acts on %.1f turns a game (calm %.1f): %s" % (K, cnt["turns"] / ng, cnt["calm"] / ng, "; ".join("%s %.1f" % (k, cnt[k] / ng) for k in S.KINDS if cnt[k])))
        L.append("        %d episodes (%.2f a game); a calm turn with a target within the K turns in %d; the walk %s turns; the target covered by %.2f own towers, fwd %.2f; "
                 "a knight within 500 again before the walk and the upgrades end in %d (%.0f %%); the recorded next mine %s turns after the episode's start, "
                 "the predicted %s; the gold by the game's end %.1f +- %.1f a game" % (
                     len(events), len(events) / ng, len(ok), quart(e[2] for e in ok), mean(e[6] for e in ok), mean(e[7] for e in ok),
                     sum(1 for e in ok if e[5]), 100.0 * sum(1 for e in ok if e[5]) / max(1, len(ok)),
                     quart(e[3] - e[0] for e in events if e[3] is not None), quart(e[4] - e[0] for e in ok), mu, h))
        L.append("        the episodes start on turn %s with %s own towers (two %d, three %d, four or more %d)" % (
            quart(e[0] for e in events), quart(e[8] for e in events), sum(1 for e in events if e[8] == 2), sum(1 for e in events if e[8] == 3),
            sum(1 for e in events if e[8] >= 4)))

    # == BOOM=I
    L += ["", "== 2. BOOM=I: the income target I while the opponent holds four mines or more and four own towers stand"]
    for I in (4, 5, 6):
        cnt = Counter()
        games_act = set()
        per_cls = Counter()
        for g in gs:
            back = S.knights_back(g["ts"])
            for t in range(30, len(g["ts"])):
                x = g["extra"][t]
                r = g["ts"][t]
                if x is None or x["emines"] < 4 or x["towers"] < 4:
                    continue
                inc = sum(m[1] for m in x["mines"])
                if not (3 <= inc < I):
                    continue
                cnt["turns"] += 1
                games_act.add(g["gid"])
                per_cls[g["cls"]] += 1
                calm = int(r["k500"]) == 0
                cnt["calm"] += int(calm)
                if calm and x["tgt"] is not None:
                    cnt["calm, a target"] += 1
                    cnt[S.kind(r)] += 1
                    walk = int(math.ceil(max(0.0, x["tgt"]["d"] - 100) / 60.0))
                    cnt["walk"] += walk
                    if back[t] is not None and back[t] < walk + x["tgt"]["maxm"]:
                        cnt["met"] += 1
                    cnt["cov"] += x["tgt"]["cov"]
        sub = [g for g in gs if g["gid"] in games_act]
        L.append("  I %d: acts on %.1f turns a game in %d games (%s); calm %.1f, calm with a target %.1f (walk %.1f turns; covered by %.2f own towers; a knight within 500 again "
                 "before the walk and the upgrades end on %.0f %% of them): %s" % (
                     I, cnt["turns"] / ng, len(games_act), ", ".join("%s %d" % (c, sum(1 for g in sub if g["cls"] == c)) for c in ("giant barracks", "booming", "neither")),
                     cnt["calm"] / ng, cnt["calm, a target"] / ng, cnt["walk"] / max(1, cnt["calm, a target"]), cnt["cov"] / max(1, cnt["calm, a target"]),
                     100.0 * cnt["met"] / max(1, cnt["calm, a target"]), "; ".join("%s %.1f" % (k, cnt[k] / ng) for k in S.KINDS if cnt[k])))
        L.append("        the games it acts in: %s" % C.P.Lz.summary("", sub).strip())

    # == LATE=N,I
    L += ["", "== 2b. LATE=N: the income target 4 once N own towers stand (the ladder's mine phase back after the opening's mines run dry)"]
    for N in (4, 5, 6):
        cnt = Counter()
        games_act = set()
        eps = []
        for g in gs:
            back = S.knights_back(g["ts"])
            on = False
            for t in range(30, len(g["ts"])):
                x = g["extra"][t]
                r = g["ts"][t]
                act = x is not None and x["towers"] >= N and 3 <= sum(m[1] for m in x["mines"]) < 4
                if not act:
                    on = False
                    continue
                cnt["turns"] += 1
                games_act.add(g["gid"])
                calm = int(r["k500"]) == 0
                cnt["calm"] += int(calm)
                if calm and x["tgt"] is not None:
                    cnt["calm, a target"] += 1
                    cnt[S.kind(r)] += 1
                    if not on:
                        walk = int(math.ceil(max(0.0, x["tgt"]["d"] - 100) / 60.0))
                        nT = len(g["ts"])
                        pot = max(0, min(x["tgt"]["gold"], x["tgt"]["maxm"] * (nT - t - walk - x["tgt"]["maxm"])))
                        eps.append((t, walk, back[t] is not None and back[t] < walk + x["tgt"]["maxm"], x["tgt"]["maxm"], x["tgt"]["cov"], g["cls"], pot, g["gid"]))
                        on = True
        sub = [g for g in gs if g["gid"] in games_act]
        L.append("  N %d: acts on %.1f turns a game in %d games; calm %.1f, calm with a target %.1f: %s" % (
            N, cnt["turns"] / ng, len(games_act), cnt["calm"] / ng, cnt["calm, a target"] / ng, "; ".join("%s %.1f" % (k, cnt[k] / ng) for k in S.KINDS if cnt[k])))
        firstpot = {}
        for e in eps:
            firstpot.setdefault(e[7], e[6])
        L.append("        %d calm episodes (%.2f a game) from turn %s; the walk %s turns, the site's maximum %.2f, covered by %.2f own towers; a knight within 500 again before the "
                 "walk and the upgrades end in %.0f %%; by class %s; the first episode's mine could pay %.0f by the game's end (%.1f a game over all games; an upper bound: "
                 "the later replacements of the recorded play take the same sites)" % (
                     len(eps), len(eps) / ng, quart(e[0] for e in eps), quart(e[1] for e in eps), mean(e[3] for e in eps), mean(e[4] for e in eps),
                     100.0 * sum(1 for e in eps if e[2]) / max(1, len(eps)), ", ".join("%s %d" % (c, sum(1 for e in eps if e[5] == c)) for c in ("giant barracks", "booming", "neither")),
                     mean(list(firstpot.values())), sum(firstpot.values()) / ng))
        L.append("        the games it acts in: %s" % C.P.Lz.summary("", sub).strip())

    # == BACK
    L += ["", "== 3. BACK: our mines from the third on, the ladder's site against the farthest-back free gold site within 150 more walk (the state of the build turn's walk start: the turn the queen first ordered BUILD there)"]
    rows = []
    for g in gs:
        ms = sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])
        for m in ms[2:]:
            # the walk's start: the first turn of the run of BUILD <site> MINE commands that ends at the build
            t0 = m["t"]
            while t0 > 0 and g["ts"][t0 - 1]["cmd"] == "B" and g["ts"][t0 - 1]["site"] == str(m["site"]) and g["ts"][t0 - 1]["what"] == "MINE":
                t0 -= 1
            x = g["extra"][t0]
            if x is None or x["tgt"] is None:
                continue
            tg = x["tgt"]
            rows.append((g, m, tg, tg["site"] == m["site"], m["cause"] in ("creep", "queen", "at once")))
    same = [r for r in rows if r[3]]
    L.append("  %d mines; the ladder's computed target is the site built in %d (%.0f %%; the others: DEAD_MINE's errands, PRESS_TOWER, the touch rule, the bot's gold estimates)" % (
        len(rows), len(same), 100.0 * len(same) / max(1, len(rows))))
    # The recorded walks to these mines, for comparison with the rules' walks: a knight within 500 of her before the walk and
    # the upgrades end (from the walk's start, if it started calm).
    for label, with_moves in (("BUILD <site> MINE turns only", False), ("with the route's MOVE waypoints before them (MOVE with no knight within 250)", True)):
        met = n_calm = 0
        walks = []
        for g, m, tg, _, _ in rows:
            back = S.knights_back(g["ts"])
            t0 = m["t"]
            while t0 > 0:
                q = g["ts"][t0 - 1]
                if q["cmd"] == "B" and q["site"] == str(m["site"]) and q["what"] == "MINE":
                    t0 -= 1
                elif with_moves and q["cmd"] == "M" and int(q["k250"]) == 0:
                    t0 -= 1
                else:
                    break
            if int(g["ts"][t0]["k500"]) > 0:
                continue
            n_calm += 1
            walks.append(m["t"] - t0)
            if back[t0] is not None and back[t0] < (m["t"] - t0) + m["maxm"]:
                met += 1
        L.append("  the recorded walks to them that started calm (%s): %d, %s turns long; a knight within 500 again before the walk and the upgrades end in %d (%.0f %%)" % (
            label, n_calm, quart(walks), met, 100.0 * met / max(1, n_calm)))
    moved = [r for r in same if r[2]["back"] != r[2]["site"]]
    L.append("  of those, a farther-back site within 150 more walk in %d: fwd %.2f -> %.2f, walk %.0f -> %.0f, own towers covering %.2f -> %.2f; the built ones were torn down in %d of %d (%.0f %%), "
             "the ones with no such site in %d of %d (%.0f %%)" % (
                 len(moved), mean(r[2]["fwd"] for r in moved), mean(r[2]["back_fwd"] for r in moved), mean(r[2]["d"] for r in moved), mean(r[2]["back_d"] for r in moved),
                 mean(r[2]["cov"] for r in moved), mean(r[2]["back_cov"] for r in moved), sum(1 for r in moved if r[4]), len(moved),
                 100.0 * sum(1 for r in moved if r[4]) / max(1, len(moved)), sum(1 for r in same if r not in moved and r[4]), len(same) - len(moved),
                 100.0 * sum(1 for r in same if r not in moved and r[4]) / max(1, len(same) - len(moved))))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
