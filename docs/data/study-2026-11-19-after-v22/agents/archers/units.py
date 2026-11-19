"""The giants one by one and the archer releases one by one: where the archers' value lies in the Gold games.

Usage (from the worktree's root): python -B -I docs/data/study-2026-11-19-after-v22/agents/archers/units.py OUT.txt

Sets as in retrain.py: the play's games with an enemy giant barracks (211) and v22's (91). The units, the damage split
and the towers a giant took: tracks.py. A release of our archers: our wave row of type A (g["arel"]); its archers are
the two of ours first seen 8 turns later (+-1). Bootstrap intervals: over games within each set, 2000 resamples.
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


def q(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return "-"
    return "%g / %g / %g" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / float(len(xs)) if xs else float("nan")


def boot(a, b, f, n=2000, seed=1):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        ra = [a[rnd.randrange(len(a))] for _ in a]
        rb = [b[rnd.randrange(len(b))] for _ in b]
        out.append(f(rb) - f(ra))
    out.sort()
    return f(b) - f(a), out[int(0.025 * n)], out[int(0.975 * n)]


def releases(g, s):
    """Our archer releases with their two archers: [(release turn, [archer dicts])]."""
    left = list(s["archers"])
    out = []
    for t in g["arel"]:
        pair = [a for a in left if abs(a["born"] - (t + 8)) <= 1][:2]
        for a in pair:
            left.remove(a)
        out.append((t, pair))
    return out


def main():
    out = sys.argv[1]
    v20, v21, v22, v22gb, playgb, play = T.sets()
    S = T.summaries(v22gb + playgb)
    sets = {"the play": [g for g in playgb if g["grel"]], "v22": [g for g in v22gb if g["grel"]]}
    L = ["The giants and the archer releases one by one (docs/data/study-2026-11-19-after-v22/agents/archers/units.py).",
         "Giant games (a giant trained): the play %d, v22 %d." % (len(sets["the play"]), len(sets["v22"])), ""]

    L.append("== 1. by the giant's place in the game (1st, 2nd, 3rd, 4th or later): giants; life (died before the end); towers it took; "
             "busted none; the archers' share of its HP; the first bust after its training; our archers alive at its birth; own towers at its birth")
    for idx in (1, 2, 3, 4):
        for name in ("the play", "v22"):
            gi = []
            for g in sets[name]:
                for k, x in enumerate(S[g["gid"]]["giants"]):
                    if (k + 1 == idx or (idx == 4 and k + 1 >= 4)) and "born" in x:
                        gi.append(x)
            if not gi:
                continue
            L.append("  %s%s %-8s %3d giants; life %s (mean %.1f); took %.2f towers (none in %d, 3 or more in %d); archers' share %.2f; "
                     "first bust %s turns after its training; our archers at birth %.2f; own towers at birth %.2f" % (
                         idx, "+" if idx == 4 else " ", name, len(gi), q(x["life"] for x in gi if x["died"] is not None),
                         mean(x["life"] for x in gi if x["died"] is not None), mean(len(x["taken"]) for x in gi), sum(1 for x in gi if not x["taken"]),
                         sum(1 for x in gi if len(x["taken"]) >= 3), mean(x["dmg_archer"] / 200.0 for x in gi),
                         q((x["first_bust"] - x["train"]) if x["first_bust"] is not None else None for x in gi), mean(x["archers_born"] for x in gi),
                         mean(x["towers_born"] for x in gi)))
    L.append("")
    L.append("== 2. the towers lost to giants a giant game: by the first giant and by the later ones; per 100 turns from the first training")

    def first(gs):
        return mean(len(S[g["gid"]]["giants"][0].get("taken", [])) for g in gs)

    def later(gs):
        return mean(sum(len(x.get("taken", [])) for x in S[g["gid"]]["giants"][1:]) for g in gs)

    def allg(gs):
        return mean(sum(len(x.get("taken", [])) for x in S[g["gid"]]["giants"]) for g in gs)

    def nlater(gs):
        return mean(len(S[g["gid"]]["giants"]) - 1 for g in gs)

    def per100(gs):
        return mean(100.0 * sum(len(x.get("taken", [])) for x in S[g["gid"]]["giants"]) / max(1, S[g["gid"]]["n"] - g["grel"][0]) for g in gs)

    def later_per100(gs):
        return mean(100.0 * sum(len(x.get("taken", [])) for x in S[g["gid"]]["giants"][1:]) / max(1, S[g["gid"]]["n"] - g["grel"][0]) for g in gs)

    def first_taken_any(gs):
        return mean(1.0 if S[g["gid"]]["giants"][0].get("taken") else 0.0 for g in gs)
    a, b = sets["the play"], sets["v22"]
    for label, f in (("by the first giant", first), ("the first giant took one or more, share", first_taken_any), ("later giants, a game", nlater),
                     ("by the later giants", later), ("by all the giants", allg), ("all, per 100 turns from the first training", per100),
                     ("later giants', per 100 turns from the first training", later_per100)):
        d, lo, hi = boot(a, b, f)
        L.append("  %-58s play %6.2f, v22 %6.2f, v22 less the play %+6.2f (%+.2f..%+.2f)" % (label, f(a), f(b), d, lo, hi))

    L.append("")
    L.append("== 3. v22's archer releases one by one (by their place in the game): releases; the release after the first giant's training; "
             "the archers' turns hitting a giant / a knight / nothing in reach (a pair's mean); the turns from birth to the first giant hit; "
             "releases whose archers never hit a giant; HP dealt to giants (a pair)")
    rel_rows = defaultdict(list)
    for g in sets["v22"]:
        s = S[g["gid"]]
        gtrain = g["grel"]
        for k, (t, pair) in enumerate(releases(g, s)):
            idx = min(k + 1, 3)
            # the giant trained last before the release (or the first after it)
            prior = [x for x in gtrain if x <= t]
            rel_rows[idx].append({"t": t, "after_giant": t - prior[-1] if prior else None, "pair": pair, "g": g,
                                  "eng_G": sum(a["eng_G"] for a in pair), "eng_K": sum(a["eng_K"] for a in pair), "none": sum(a["eng_none"] for a in pair),
                                  "first_G": min((a["first_G"] for a in pair if a["first_G"] is not None), default=None),
                                  "hit": any(a["first_G"] is not None for a in pair), "dmg": 10 * sum(a["eng_G"] for a in pair)})
    for idx in (1, 2, 3):
        rr = rel_rows[idx]
        if not rr:
            continue
        L.append("  release %d%s %3d releases; %s turns after the giant trained last before it; a pair's turns: giant %.1f, knight %.1f, nothing %.1f; "
                 "the first giant hit %s turns after birth; never a giant %d (%.0f %%); HP dealt to giants %.0f" % (
                     idx, "+" if idx == 3 else " ", len(rr), q(r["after_giant"] for r in rr), mean(r["eng_G"] for r in rr), mean(r["eng_K"] for r in rr),
                     mean(r["none"] for r in rr), q(r["first_G"] for r in rr), sum(1 for r in rr if not r["hit"]), 100.0 * sum(1 for r in rr if not r["hit"]) / len(rr),
                     mean(r["dmg"] for r in rr)))
    L.append("  (an archer lives 45 turns at most; it walks to the enemy creep nearest it, whatever its kind, and hits the nearest within 200)")
    # what the pairs that never hit a giant were doing
    nohit = [r for idx in rel_rows for r in rel_rows[idx] if not r["hit"]]
    L.append("  the %d releases whose archers never hit a giant: their turns hitting knights %.1f a pair, nothing %.1f; with an enemy giant on the board at their birth in %d" % (
        len(nohit), mean(r["eng_K"] for r in nohit), mean(r["none"] for r in nohit),
        sum(1 for r in nohit if r["pair"] and S[r["g"]["gid"]]["counts"][min(r["pair"][0]["born"], S[r["g"]["gid"]]["n"] - 1)]["op_G"] > 0)))

    L.append("")
    L.append("== 4. the first giant in v22's games by what the archers did to it")
    rows = []
    for g in sets["v22"]:
        s = S[g["gid"]]
        x = s["giants"][0]
        if "born" not in x:
            continue
        rows.append((g, x))
    groups = (("the archers dealt half its HP or more", lambda g, x: x["dmg_archer"] >= 100),
              ("some (1-99)", lambda g, x: 0 < x["dmg_archer"] < 100),
              ("none", lambda g, x: x["dmg_archer"] == 0))
    for label, f in groups:
        sub = [(g, x) for (g, x) in rows if f(g, x)]
        if not sub:
            continue
        L.append("  %-40s %2d games: its life %s, towers it took %.2f (none in %d); won %d (%.0f %%), deaths %d; giants a game %.2f; our first archers %s turns after its training" % (
            label, len(sub), q(x["life"] for g, x in sub), mean(len(x["taken"]) for g, x in sub), sum(1 for g, x in sub if not x["taken"]),
            sum(g["won"] for g, x in sub), 100 * mean(g["won"] for g, x in sub), sum(g["death"] for g, x in sub), mean(g["ngi"] for g, x in sub),
            q((g["arel"][0] - g["grel"][0]) if g["arel"] else None for g, x in sub)))
    pl = []
    for g in sets["the play"]:
        x = S[g["gid"]]["giants"][0]
        if "born" in x:
            pl.append((g, x))
    L.append("  %-40s %2d games: its life %s, towers it took %.2f (none in %d); won %d (%.0f %%), deaths %d; giants a game %.2f" % (
        "the play's first giants (no archers)", len(pl), q(x["life"] for g, x in pl), mean(len(x["taken"]) for g, x in pl), sum(1 for g, x in pl if not x["taken"]),
        sum(g["won"] for g, x in pl), 100 * mean(g["won"] for g, x in pl), sum(g["death"] for g, x in pl), mean(g["ngi"] for g, x in pl)))

    L.append("")
    L.append("== 5. the archers against the enemy knights: v22's archer releases by the enemy knights on the board at the archers' birth")
    allr = [r for idx in rel_rows for r in rel_rows[idx] if r["pair"]]
    for lo, hi in ((0, 1), (1, 4), (4, 8), (8, 99)):
        sub = [r for r in allr if lo <= S[r["g"]["gid"]]["counts"][min(r["pair"][0]["born"], S[r["g"]["gid"]]["n"] - 1)]["op_K"] < hi]
        if sub:
            L.append("  enemy knights %2d-%-2d %3d releases: a pair's turns hitting a giant %.1f, a knight %.1f, nothing %.1f; never a giant %d" % (
                lo, hi - 1, len(sub), mean(r["eng_G"] for r in sub), mean(r["eng_K"] for r in sub), mean(r["none"] for r in sub), sum(1 for r in sub if not r["hit"])))

    L.append("")
    L.append("== 6. each v22 giant by the start of the archer release that served it (the first of ours from 2 turns before its training to the next "
             "giant's training), in turns after its training: giants; towers it took (none); life (died before the end); the archers' share of its HP; "
             "our archers alive at its birth; its first bust after its training")
    rows = []
    for g in sets["v22"]:
        s = S[g["gid"]]
        gi = s["giants"]
        for k, x in enumerate(gi):
            if "born" not in x:
                continue
            sk = x["train"]
            nxt = gi[k + 1]["train"] if k + 1 < len(gi) else 10 ** 9
            rel = [a for a in g["arel"] if sk - 2 <= a < nxt]
            rows.append({"k": k + 1, "d": rel[0] - sk if rel else None, "x": x})
    for label, f in (("0-2", lambda d: d is not None and d <= 2), ("3-5", lambda d: d is not None and 3 <= d <= 5), ("6-10", lambda d: d is not None and 6 <= d <= 10),
                     ("11-15", lambda d: d is not None and 11 <= d <= 15), ("16+", lambda d: d is not None and d >= 16), ("none", lambda d: d is None)):
        for kk, kf in (("the first", lambda k: k == 1), ("a later", lambda k: k > 1)):
            sub = [r["x"] for r in rows if f(r["d"]) and kf(r["k"])]
            if sub:
                L.append("  %-6s %-9s %3d giants: took %.2f (none in %d), life %s, archers' share %.2f, our archers at its birth %.2f, first bust %s" % (
                    label, kk, len(sub), mean(len(x["taken"]) for x in sub), sum(1 for x in sub if not x["taken"]),
                    q(x["life"] for x in sub if x["died"] is not None), mean(x["dmg_archer"] / 200.0 for x in sub), mean(x["archers_born"] for x in sub),
                    q((x["first_bust"] - x["train"]) if x["first_bust"] is not None else None for x in sub)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
