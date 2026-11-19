"""Question 2: did the Gold players train more giants against v22 because their giants died sooner (a giant trained when
the last one is gone), or for another reason (who they were, their gold)?

Usage (from the worktree's root): python -B -I docs/data/study-2026-11-19-after-v22/agents/archers/retrain.py OUT.txt

Sets: the play's games with an enemy giant training (v21's and the unchanged v20 games of docs/data/exp-2026-11-18-
archers/arena.py, "the play, a giant barracks") and v22's. Units from the recorded viewer states (tracks.py). For the
opponent's k-th giant training (k >= 2) at turn s (the probe's wave row):
- alive: its giants on the board on frame s (the state it read before the TRAIN);
- after death: s less the turn the last of its earlier giants was gone (only when none is alive);
- after idle: s less the turn its giant barracks was idle again (the previous training's turn + 10; one giant barracks);
- after gold: s less the first frame from the barracks' idle turn on with its gold at 140 or more (it could train).
A giant's life: frames from its first to its last sighting (alive at the game's end: to the end).
"""
import importlib.util
import math
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("archers_tracks", os.path.join(HERE, "tracks.py"))
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)

USERS = ("Nagatsuka_Akiya", "ChuOkupai", "yoyo_305", "YALOKGAR", "PACO_SponQy", "Temba", "IFleeXyZz")


def q(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return "-"
    return "%g / %g / %g" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / float(len(xs)) if xs else float("nan")


def ci(xs):
    xs = [x for x in xs if x is not None]
    if len(xs) < 2:
        return float("nan"), float("nan")
    m = mean(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    return m, 1.96 * sd / math.sqrt(len(xs))


def boot(a, b, f, n=2000, seed=1):
    """b less a, bootstrap over games within each set: (difference, low, high)."""
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        ra = [a[rnd.randrange(len(a))] for _ in a]
        rb = [b[rnd.randrange(len(b))] for _ in b]
        out.append(f(rb) - f(ra))
    out.sort()
    return f(b) - f(a), out[int(0.025 * n)], out[int(0.975 * n)]


def game_rows(g):
    tr = T.tracks(g)
    m, left = T.match_giants(g, tr)
    cnt = tr["counts"]
    n = tr["n"]
    gb_sites = set()
    for fr in tr["r"]["frames"]:
        for s, v in fr["structures"].items():
            if v[0] == "B" and v[1] == tr["op"] and v[3] == "G":
                gb_sites.add(s)
    rows = []
    for k, (s, u) in enumerate(m):
        row = {"k": k + 1, "s": s, "life": u["life"] if u else None, "died": u["died"] if u else None, "born": u["born"] if u else None,
               "taken": len(u["taken"]) if u else None, "arch_share": (u["dmg_archer"] / float(max(1, u["hp_born"]))) if u else None,
               "end": (u["died"] is None) if u else None, "gold_s": cnt[s]["ogold"] if s < n else None}
        if k >= 1:
            alive = cnt[s]["op_G"] if s < n else None
            row["alive"] = alive
            prev = [x for (_, x) in m[:k] if x is not None]
            if alive == 0 and prev and all(x["died"] is not None and x["died"] <= s for x in prev):
                row["after_death"] = s - max(x["died"] for x in prev)
            else:
                row["after_death"] = None
            idle = m[k - 1][0] + 10
            row["after_idle"] = s - idle if s >= idle else None
            first = next((t for t in range(idle, min(s, n - 1) + 1) if cnt[t]["ogold"] is not None and cnt[t]["ogold"] >= 140), None)
            row["after_gold"] = s - first if first is not None else None
            row["gold_idle"] = cnt[idle]["ogold"] if idle < n else None
            row["interval"] = s - m[k - 1][0]
        rows.append(row)
    # deaths that were followed by no training before the game's end, and the turns left
    tail = []
    for k, (s, u) in enumerate(m):
        if u is None or u["died"] is None:
            continue
        nxt = m[k + 1][0] if k + 1 < len(m) else None
        if nxt is None or nxt < u["died"]:
            if nxt is None:
                tail.append(n - u["died"])
    return {"g": g, "rows": rows, "gb_sites": len(gb_sites), "tail": tail, "n": n,
            "first": g["grel"][0] if g["grel"] else None}


def describe(name, gs):
    L = []
    rows = [r for x in gs for r in x["rows"]]
    re = [r for r in rows if r["k"] >= 2]
    lives = [r["life"] for r in rows if r["life"] is not None and not r["end"]]
    lives_all = [r["life"] for r in rows if r["life"] is not None]
    ng = [len(x["rows"]) for x in gs]
    span = [x["n"] - x["first"] for x in gs if x["first"] is not None]
    per100 = [100.0 * (len(x["rows"]) - 1) / max(1, x["n"] - x["first"]) for x in gs if x["first"] is not None]
    L.append("  %s: %d games with a giant trained, %d giants (%.2f a game; one %d, two %d, three or more %d); the first training at %s; "
             "the game's turns from the first training on %s (mean %.1f); later trainings per 100 such turns %.2f" % (
                 name, len(gs), len(rows), mean(ng), sum(1 for v in ng if v == 1), sum(1 for v in ng if v == 2), sum(1 for v in ng if v >= 3),
                 q(x["first"] for x in gs), q(span), mean(span), mean(per100)))
    L.append("    a giant's life (died before the end; %d giants): %s, mean %.1f; with those alive at the end (%d): mean %.1f; towers it took %.2f a giant (mean); "
             "archers' share of its HP %.2f" % (len(lives), q(lives), mean(lives), len(lives_all), mean(lives_all), mean(r["taken"] for r in rows),
                                                 mean(r["arch_share"] for r in rows)))
    L.append("    later trainings (k >= 2): %d; the interval from the previous training %s (mean %.1f); with a giant of theirs alive on the board %d (%.0f %%); "
             "with none: %d, of them %s turns after the last one was gone (quartiles; within 3 turns %d, within 10 %d)" % (
                 len(re), q(r["interval"] for r in re), mean(r["interval"] for r in re), sum(1 for r in re if r["alive"]),
                 100.0 * sum(1 for r in re if r["alive"]) / max(1, len(re)), sum(1 for r in re if r["alive"] == 0),
                 q(r["after_death"] for r in re), sum(1 for r in re if r["after_death"] is not None and r["after_death"] <= 3),
                 sum(1 for r in re if r["after_death"] is not None and r["after_death"] <= 10)))
    L.append("    the barracks idle (the previous training + 10) to the training %s; its gold on the idle turn %s, at the training %s; "
             "the training %s turns after its gold first reached 140 from the idle turn (%d trainings; 0: at once)" % (
                 q(r["after_idle"] for r in re), q(r["gold_idle"] for r in re), q(r["gold_s"] for r in re),
                 q(r["after_gold"] for r in re), sum(1 for r in re if r["after_gold"] is not None)))
    tails = [t for x in gs for t in x["tail"]]
    L.append("    the last giant's death with no training after it: %d games, with %s turns left (quartiles)" % (len(tails), q(tails)))
    return L


def main():
    out = sys.argv[1]
    v20, v21, v22, v22gb, playgb, play = T.sets()
    sets = {}
    for name, gs in (("the play", playgb), ("v22", v22gb)):
        sets[name] = [game_rows(g) for g in gs if g["grel"]]
    L = ["Question 2: the Gold players' giant trainings against the play (no archers) and against v22 (docs/data/study-2026-11-19-after-v22/agents/archers/retrain.py).",
         "Games with an enemy giant barracks: the play %d, v22 %d; with a giant trained: %d and %d." % (
             len(playgb), len(v22gb), len(sets["the play"]), len(sets["v22"])), ""]
    L.append("== 1. all the giant games")
    for name in ("the play", "v22"):
        L += describe(name, sets[name])
    a, b = sets["the play"], sets["v22"]

    def f_life(gs):
        return mean(r["life"] for x in gs for r in x["rows"] if r["life"] is not None and not r["end"])

    def f_int(gs):
        return mean(r["interval"] for x in gs for r in x["rows"] if r["k"] >= 2)

    def f_ng(gs):
        return mean(len(x["rows"]) for x in gs)

    def f_rate(gs):
        return mean(100.0 * (len(x["rows"]) - 1) / max(1, x["n"] - x["first"]) for x in gs)

    def f_alive(gs):
        re = [r for x in gs for r in x["rows"] if r["k"] >= 2]
        return mean(1.0 if r["alive"] else 0.0 for r in re)

    def f_gap(gs):
        return mean(r["after_death"] for x in gs for r in x["rows"] if r["k"] >= 2 and r["after_death"] is not None)
    L.append("  v22 less the play (bootstrap over games, 2000 resamples, the 2.5 and 97.5 percentiles):")
    for label, f in (("giants a giant game", f_ng), ("later trainings per 100 turns from the first", f_rate), ("a giant's life (died before the end)", f_life),
                     ("the interval between trainings", f_int), ("share of later trainings with a giant alive", f_alive),
                     ("turns from the last giant gone to the next training (none alive)", f_gap)):
        d, lo, hi = boot(a, b, f)
        L.append("    %-66s play %7.2f, v22 %7.2f, difference %+7.2f (%+.2f..%+.2f)" % (label, f(a), f(b), d, lo, hi))

    L += ["", "== 2. the giant users met in both sets (the same players): the play | v22"]
    hdr = "games, giants a game, later trainings per 100 turns, a giant's life, the interval, share with a giant alive, turns from the last gone to the next, rating at the fetch, first giant barracks (median), the opponent's opening"
    L.append("  " + hdr)
    for o in USERS:
        cells = []
        for name in ("the play", "v22"):
            gs = [x for x in sets[name] if x["g"]["opp"] == o]
            if not gs:
                cells.append("-")
                continue
            re = [r for x in gs for r in x["rows"] if r["k"] >= 2]
            gb = sorted(x["g"]["gbar"] for x in gs if x["g"]["gbar"] is not None)
            op = defaultdict(int)
            for x in gs:
                op[x["g"].get("oopen")] += 1
            cells.append("%2d g, %.2f, %.2f, life %5.1f, int %5.1f, alive %3.0f %%, gap %s, rated %.2f, gbar %s, open %s" % (
                len(gs), mean(len(x["rows"]) for x in gs), f_rate(gs), f_life(gs), f_int(gs) if re else float("nan"),
                100 * f_alive(gs) if re else float("nan"), q(r["after_death"] for r in re), mean(x["g"]["rating"] for x in gs),
                gb[len(gb) // 2] if gb else "-", max(op.items(), key=lambda kv: kv[1])[0]))
        L.append("  %-16s %s\n  %-16s %s" % (o, cells[0], "", cells[1]))
    # pooled over the same players, the play's rates at v22's mix
    L.append("")
    L.append("  the same players pooled (each player's games in v22 weighted equally with its games in the play by v22's count):")
    for label, f in (("giants a giant game", f_ng), ("later trainings per 100 turns", f_rate), ("a giant's life", f_life), ("the interval", f_int),
                     ("share of later trainings with a giant alive", f_alive), ("turns from the last gone to the next", f_gap)):
        num_p = num_v = den = 0.0
        for o in USERS:
            pa = [x for x in sets["the play"] if x["g"]["opp"] == o]
            pb = [x for x in sets["v22"] if x["g"]["opp"] == o]
            if not pa or not pb:
                continue
            fa, fb = f(pa), f(pb)
            if math.isnan(fa) or math.isnan(fb):
                continue
            num_p += len(pb) * fa
            num_v += len(pb) * fb
            den += len(pb)
        L.append("    %-50s the play at v22's mix %7.2f, v22 %7.2f, difference %+.2f" % (label, num_p / den, num_v / den, (num_v - num_p) / den))

    L += ["", "== 3. what predicts the next training: the interval against the previous giant's life (later trainings with the previous giant matched)"]
    for name in ("the play", "v22"):
        pts = []
        for x in sets[name]:
            rows = x["rows"]
            for i in range(1, len(rows)):
                p = rows[i - 1]
                if p["life"] is None or p["end"]:
                    continue
                pts.append((p["life"], rows[i]["interval"], rows[i]["alive"]))
        if len(pts) > 2:
            mx, my = mean(p[0] for p in pts), mean(p[1] for p in pts)
            sxx = sum((p[0] - mx) ** 2 for p in pts)
            sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
            syy = sum((p[1] - my) ** 2 for p in pts)
            slope = sxy / sxx if sxx else float("nan")
            r = sxy / math.sqrt(sxx * syy) if sxx and syy else float("nan")
            L.append("  %s: %d pairs; the interval = %.1f + %.2f x the previous giant's life (r %.2f); the previous giant's life %s; the interval %s" % (
                name, len(pts), my - slope * mx, slope, r, q(p[0] for p in pts), q(p[1] for p in pts)))
            for lo, hi in ((0, 20), (20, 30), (30, 45), (45, 300)):
                sub = [p for p in pts if lo <= p[0] < hi]
                if sub:
                    L.append("    previous life %3d-%-3d %3d pairs: the interval %s, a giant alive at the training %d" % (
                        lo, hi - 1, len(sub), q(p[1] for p in sub), sum(1 for p in sub if p[2])))
    # the interval less the previous giant's life: the time with no giant (when the previous was gone before the next training)
    L += ["", "== 4. the giant-free gap: the next training less the previous giant's death (trainings after the death), by set and player"]
    for name in ("the play", "v22"):
        rows = [r for x in sets[name] for r in x["rows"] if r["k"] >= 2 and r["after_death"] is not None]
        L.append("  %s: %d trainings; %s; mean %.1f; trained on the turn the last giant was gone or the next (0-1) %d" % (
            name, len(rows), q(r["after_death"] for r in rows), mean(r["after_death"] for r in rows), sum(1 for r in rows if r["after_death"] <= 1)))
    L += ["", "== 5. their gold when the giant barracks is idle again and at the next training (later trainings)"]
    for name in ("the play", "v22"):
        re = [r for x in sets[name] for r in x["rows"] if r["k"] >= 2]
        rich = [r for r in re if r["gold_idle"] is not None and r["gold_idle"] >= 140]
        L.append("  %s: %d later trainings; at the idle turn its gold was 140 or more in %d (%.0f %%): those trained %s turns after the idle turn, "
                 "with a giant alive in %d; the others (%d) %s turns after" % (
                     name, len(re), len(rich), 100.0 * len(rich) / max(1, len(re)), q(r["after_idle"] for r in rich), sum(1 for r in rich if r["alive"]),
                     len(re) - len(rich), q(r["after_idle"] for r in re if r not in rich)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
