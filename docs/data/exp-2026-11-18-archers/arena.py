"""What v22's rule did on the arena: v22's Gold games beside the play it was added to (v21's games and v20's), from the
study probe's files, the games manifests and v21's answers on v22's positions.

Usage (from the repository root of the worktree, after arena.sh):
  python -B -I docs/data/exp-2026-11-18-archers/arena.py OUT.txt

Games: v22's three Gold uploads (agents 6906593, 6906628, 6908887; three whole placements of 90), v21's five (371 games,
the probe of 2026-11-18; "v21" in a table is its four whole placements, 360 games) and v20's three (295 games, the probe
of 2026-11-17). The loaders and the definitions are the earlier experiments' (docs/data/exp-2026-11-17-press-towers/
arena.py: won, death, lost race, kill, HP to knights, T, releases, a booming opponent; docs/data/exp-2026-11-18-
rush-towers/arena.py: the opponent's first knight barracks, the first contact, the bootstrap table; docs/data/
study-2026-11-18-after-v21/losses.py: a race, a standoff). And here:
- the play: v21 is v20 with the rule of the early barracks, which acted in 8 of v21's games and would have changed 29 of
  v20's; the play's games are v21's 371 and the 266 of v20 that rule would not change (637 games, the study's set).
  v22 commands as that play wherever its own rule does not act.
- the rule's games of v22: the games where v21 would print another line on some turn (cgAttribute -Pbot=v21 says DIFF).
  v22 is v21 with the rule, so every difference starts where the rule acted.
- a giant barracks: the opponent's "built BARRACKS-G" event; a giant: one giant training of the opponent (a wave row of
  type G, weighted by the barracks that trained together; the row's turn is the training's start, the giant is out 10
  turns later); a giant game: a game with a giant; giant-turns: the enemy giants on the board summed over our turns.
- our archers: our "built BARRACKS-A" event and our wave rows of type A (a training's start; the archers are out 8
  turns later).
- a tower lost to a giant: our "lost TOWER" event with the cause "giant".
- ratings: tools/arena_compare.py's logistic model with Gold's fitted scale; a class's rating is fitted on the class's
  games alone (an equal rank counts a half).
Differences between two sets of games (different opponents): a bootstrap over games within each set, 2000 resamples,
random.Random(1), the 2.5 and 97.5 percentiles.
"""
import csv
import importlib.util
import math
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
# The study's losses.py by its path (it loads the earlier experiments' arena.py files the same way: tools/arena.py carries
# the same module name).
_spec = importlib.util.spec_from_file_location("after_v21_losses", os.path.join(HERE, "..", "study-2026-11-18-after-v21", "losses.py"))
Lz = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(Lz)
R, A = Lz.R, Lz.A
C = R.C

OUT = "replays/study/gold-v22-2026-11-19"
A.VERSIONS["v22"] = {"agents": [6906593, 6906628, 6908887], "date": "2026-11-19", "probe": OUT + "/probe-v22"}
USERS = ("Nagatsuka_Akiya", "ChuOkupai", "yoyo_305", "YALOKGAR", "PACO_SponQy", "Temba", "IFleeXyZz")


def m(xs):
    return A.mean(list(xs))


def quart(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return "- / - / -"
    return "%.0f / %.0f / %.0f" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])


def load(name):
    """R.load's games with the study's fields and the giants' and the archers' rows."""
    gs = Lz.enrich(R.load(name))
    probe = A.VERSIONS[name]["probe"]
    owaves, oevents = defaultdict(list), defaultdict(list)
    for fname, store in (("waves", owaves), ("events", oevents)):
        with open(os.path.join(probe, fname + ".csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["us"] == "0":
                    store[r["gid"]].append(r)
    for g in gs:
        g["ver"] = name
        ow = sorted(owaves.get(str(g["gid"]), []), key=lambda r: int(r["t"]))
        oe = sorted(oevents.get(str(g["gid"]), []), key=lambda r: int(r["t"]))
        g["grel"] = [int(w["t"]) for w in ow if w["type"] == "G" for _ in range(int(w["barracks"]))]
        g["ngi"] = float(len(g["grel"]))
        gb = [int(e["t"]) for e in oe if e["event"] == "built" and e["kind"] == "BARRACKS-G"]
        g["gbar"] = gb[0] if gb else None
        g["hasgb"] = 1.0 if gb else 0.0
        g["tlost"] = sorted(int(e["t"]) for e in g["ev"] if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant")
        g["ntl"] = float(len(g["tlost"]))
        ab = [int(e["t"]) for e in g["ev"] if e["event"] == "built" and e["kind"] == "BARRACKS-A"]
        g["abar"] = ab[0] if ab else None
        g["arel"] = [int(w["t"]) for w in g["wv"] if w["type"] == "A"]
        g["nar"] = float(len(g["arel"]))
        g["gturns"] = sum(A.fnum(r["eGiants"]) for r in g["ts"])
        g["gold_at_giant"] = A.fnum(g["ts"][min(g["grel"][0], len(g["ts"]) - 1)]["gold"]) if g["grel"] else None
        g["kd100"] = g["kd100_250"]
        g["okd100"] = g["okd100_250"]
        g["tbuilt"] = float(sum(1 for e in g["ev"] if e["event"] == "built" and e["kind"] == "TOWER"))
    return gs


def answers():
    """gid -> (number of differing turns, the first one's turn, its kind, v22's line, v21's line) from cgAttribute -Pbot=v21."""
    out, same, other = {}, 0, 0
    for u in (1, 2, 3):
        for line in open("%s/as-v21-upload-0%d.txt" % (OUT, u), encoding="utf-8", errors="replace"):
            if line.startswith("SAME "):
                same += 1
            elif line.startswith("DIFF "):
                k = re.search(r"^DIFF (\d+) .*diffs (\d+), first at turn (\d+): recorded \[(.*?) \| (.*?)\] bot \[(.*?) \| (.*?)\]", line)
                rq, rt, bq, bt = k.group(4), k.group(5), k.group(6), k.group(7)
                if rq == bq:
                    kind = "the TRAIN line alone"
                elif rq.startswith("BUILD") and bq.startswith("BUILD"):
                    kind = "a BUILD of another site" if rq.split()[1] != bq.split()[1] else "another building on the site"
                elif rq.startswith("BUILD") or bq.startswith("BUILD"):
                    kind = "a BUILD against a MOVE"
                else:
                    kind = "another MOVE"
                out[int(k.group(1))] = (int(k.group(2)), int(k.group(3)), kind, rq + " | " + rt, bq + " | " + bt)
            elif line.startswith(("PARTIAL ", "ERROR ")):
                other += 1
    return out, same, other


def rating(gs, scale):
    rows = [(g["won"] if g["ranks"][0] != g["ranks"][1] else 0.5, g["rating"]) for g in gs if g["rating"] is not None]
    r, se, _ = C.fit_rating(rows, scale)
    return r, se


def t_two_sided(t, df):
    """The two-sided p of Student's t by Simpson's rule on the density (math only)."""
    c = math.gamma((df + 1) / 2.0) / (math.sqrt(df * math.pi) * math.gamma(df / 2.0))

    def pdf(x):
        return c * (1 + x * x / df) ** (-(df + 1) / 2.0)
    a, b, n = abs(t), 80.0, 20000
    h = (b - a) / n
    s = pdf(a) + pdf(b) + sum((4 if i % 2 else 2) * pdf(a + i * h) for i in range(1, n))
    return 2 * s * h / 3


def giant_line(name, gs):
    """The giants' and the archers' measures of a set of games (the games with a giant in them)."""
    gg = [g for g in gs if g["grel"]]
    if not gg:
        return "  %-50s no giant games" % name
    gi = sum(len(g["grel"]) for g in gg)
    lost = sum(g["ntl"] for g in gg)
    first = [g["tlost"][0] - g["grel"][0] for g in gg if g["tlost"]]
    ar = [g for g in gg if g["arel"]]
    s = ("  %-50s %3d giant games of %3d (%4.1f %%), won %3d (%5.1f %%), deaths %2d (%4.1f %%), kills %2d (%4.1f %%), lost races %2d; giants %.2f a game; a giant on "
         "the board %.1f turns; own towers lost to giants %.2f a giant game, %.2f a giant; no tower lost in %d games; the first own tower lost %s turns after "
         "the first giant's training (%d games); our gold at that training %.0f (100 or more in %d games); our knight releases %.1f, theirs %.1f; "
         "their income at turn 100 %.1f, 150 %.1f; HP to knights from turn 100 %.1f, dealt from turn 100 %.1f; own towers built %.1f; rating %.2f" % (
             name, len(gg), len(gs), 100.0 * len(gg) / len(gs), sum(g["won"] for g in gg), 100 * m(g["won"] for g in gg), sum(g["death"] for g in gg),
             100 * m(g["death"] for g in gg), sum(g["kill"] for g in gg), 100 * m(g["kill"] for g in gg), sum(g["race_lost"] for g in gg), gi / float(len(gg)),
             sum(g["gturns"] for g in gg) / gi, lost / len(gg), lost / gi, sum(1 for g in gg if not g["tlost"]), quart(first), len(first),
             m(g["gold_at_giant"] for g in gg), sum(1 for g in gg if g["gold_at_giant"] >= 100), m(g["rel"] for g in gg), m(g["orel"] for g in gg),
             m(g["oinc100"] for g in gg), m(g["oinc150"] for g in gg), m(g["kd100"] for g in gg), m(g["okd100"] for g in gg), m(g["tbuilt"] for g in gg),
             m(g["rating"] for g in gg)))
    if ar:
        s += ("\n  %-50s our archers: a barracks in %d of the giant games (built %s turns after the giant barracks; at turn %s), trained in %d (%.2f releases a game "
              "with one); the first archers' training %s turns after the first giant's" % (
                  "", sum(1 for g in gg if g["abar"] is not None), quart(g["abar"] - g["gbar"] for g in gg if g["abar"] is not None and g["gbar"] is not None),
                  quart(g["abar"] for g in gg), len(ar), m(g["nar"] for g in ar), quart(g["arel"][0] - g["grel"][0] for g in ar)))
    return s


def by_lost(name, gs):
    gg = [g for g in gs if g["grel"]]
    parts = []
    for lo, hi in ((0, 0), (1, 2), (3, 4), (5, 6), (7, 99)):
        sub = [g for g in gg if lo <= g["ntl"] <= hi]
        parts.append("%s: %d games, won %.0f %%, deaths %d" % ("%d" % lo if lo == hi else "%d-%d" % (lo, hi) if hi < 99 else "%d+" % lo, len(sub),
                                                             100 * m(g["won"] for g in sub) if sub else float("nan"), sum(g["death"] for g in sub)))
    return "  %-50s by the own towers lost to giants: %s" % (name, "; ".join(parts))


def main():
    out = sys.argv[1]
    v20, v21, v22 = load("v20"), load("v21"), load("v22")
    changed, _ = R.changed_for_v20()
    play = v21 + [g for g in v20 if g["gid"] not in changed]
    whole21 = [g for g in v21 if g["upload"] > 1]
    report = C.compare(C.load("docs/data/arena-uploads.json"), "v22", "v21")["leagues"]["gold"]
    scale = report["scale"]
    lab = report["labels"]
    L = ["v22's Gold games beside the play's (docs/data/exp-2026-11-18-archers/arena.py)."]
    for name, gs in (("v21", v21), ("v22", v22)):
        per = defaultdict(list)
        for g in gs:
            per[g["upload"]].append(g)
        L.append("%s: %d games; by upload: %s; removed players %d, equal scores %d" % (
            name, len(gs), ", ".join("%d: %d games, %d won, %d kills, %d deaths, %d lost races" % (
                u, len(x), sum(g["won"] for g in x), sum(g["kill"] for g in x), sum(g["death"] for g in x), sum(g["race_lost"] for g in x))
                for u, x in sorted(per.items())), sum(g["removed"] for g in gs), sum(g["tie"] for g in gs)))
    L.append("the play: %d games (v21's %d and the %d of v20 the rule of the early barracks would not change); v21 in the tables: its four whole placements (%d games)" % (
        len(play), len(v21), len(play) - len(v21), len(whole21)))

    L += ["", "== 1. the ratings (tools/arena_compare.py's model, Gold's scale %.3f)" % scale]
    for name in ("v19", "v20", "v21", "v22"):
        L.append("  %s: placements %s, mean %.3f, SD %.2f; performance %.2f +- %.2f on %d games" % (
            name, " ".join("%.2f" % x for x in lab[name]["placementScores"]), lab[name]["mean"], lab[name]["sd"], lab[name]["performance"],
            lab[name]["performanceSe"], lab[name]["games"]))
    v = report["verdict"]
    L.append("  P1: %s (%s); the difference of the performances %.2f +- %.2f (%.1f SE)" % (
        v["decision"], v["why"], v["perfDiff"], v["perfDiffSe"], v["perfDiff"] / v["perfDiffSe"]))
    n = report["noise"]
    L.append("  Gold's own noise: pooled SD %.3f on %d df, M %.2f; the verdicts use M %.2f" % (n["pooledSd"], n["df"], n["M"], n["usedM"]))
    d = lab["v22"]["mean"] - lab["v21"]["mean"]
    se = n["pooledSd"] * math.sqrt(1.0 / len(lab["v22"]["placementScores"]) + 1.0 / len(lab["v21"]["placementScores"]))
    L.append("  the placement means by Gold's own pooled SD: v22 less v21 %.2f +- %.2f (SE), t %.2f on %d df, two-sided p %.3f" % (
        d, se, d / se, n["df"], t_two_sided(d / se, n["df"])))
    p7 = lab["v20"]["placementScores"] + lab["v21"]["placementScores"]
    mu7 = sum(p7) / len(p7)
    sd7 = math.sqrt(sum((x - mu7) ** 2 for x in p7) / (len(p7) - 1))
    L.append("  the play's seven placements (v20's and v21's): mean %.2f, SD %.2f; v22's three: mean %.2f, SD %.2f; v22 less the play %.2f +- %.2f (SE by the pooled SD), t %.2f, p %.3f" % (
        mu7, sd7, lab["v22"]["mean"], lab["v22"]["sd"], lab["v22"]["mean"] - mu7, n["pooledSd"] * math.sqrt(1 / 3.0 + 1 / 7.0),
        (lab["v22"]["mean"] - mu7) / (n["pooledSd"] * math.sqrt(1 / 3.0 + 1 / 7.0)), t_two_sided((lab["v22"]["mean"] - mu7) / (n["pooledSd"] * math.sqrt(1 / 3.0 + 1 / 7.0)), n["df"])))
    rp, sep = rating(play, scale)
    r22, se22 = rating(v22, scale)
    L.append("  the play's 637 games as one rating: %.2f +- %.2f; v22's 270: %.2f +- %.2f; v22 less the play %.2f +- %.2f (%.1f SE)" % (
        rp, sep, r22, se22, r22 - rp, math.sqrt(sep ** 2 + se22 ** 2), (r22 - rp) / math.sqrt(sep ** 2 + se22 ** 2)))
    L.append("  the early rollback line for the next candidate if v22 is the selected version (its mean less 2 M): %.2f; if v21 stays: %.2f" % (
        lab["v22"]["mean"] - 2 * n["usedM"], lab["v21"]["mean"] - 2 * n["usedM"]))

    L += ["", "== 2. all games: v21 %d games (the four whole placements), v22 %d games" % (len(whole21), len(v22))]
    extra = [("an enemy giant barracks in the game, share", lambda g: g["hasgb"]), ("enemy giants trained, a game", lambda g: g["ngi"]),
             ("own towers lost to giants, a game", lambda g: g["ntl"]), ("our knight releases, the game", lambda g: g["rel"]),
             ("their knight releases, the game", lambda g: g["orel"]), ("their income at turn 100", lambda g: g["oinc100"]),
             ("own towers built, a game", lambda g: g["tbuilt"])]
    R.table(L, whole21, v22, "v21", "v22", R.MEASURES + extra)
    L.append("  the same against the play's 637 games:")
    R.table(L, play, v22, "play", "v22", [x for x in R.MEASURES + extra if x[0] in (
        "won, share of games", "kills of the enemy queen, share", "lost races, share", "our queen's deaths, share", "opponent's rating",
        "enemy giants in the game, share", "an enemy giant barracks in the game, share", "a booming opponent (four mines before turn 120), share",
        "HP to knights, the game", "the same, the game", "the final margin, our HP less theirs", "own towers lost to giants, a game",
        "our knight releases, the game", "own towers at turn 100", "own towers at turn 150")])

    L += ["", "== 3. the rule's games"]
    ans, same, other = answers()
    L.append("  v21's answers on v22's recorded positions: %d games the same, %d differ, %d not compared" % (same, len(ans), other))
    firsts = sorted(x[1] for x in ans.values())
    L.append("  the first difference's turn: median %d, quartiles %d / %d, from %d to %d; before turn 50 in %d games; its kind: %s" % (
        firsts[len(firsts) // 2], firsts[len(firsts) // 4], firsts[3 * len(firsts) // 4], firsts[0], firsts[-1], sum(1 for x in firsts if x < 50),
        ", ".join("%s %d" % kv for kv in Counter(x[2] for x in ans.values()).most_common())))
    L.append("  the first differing commands (v22's | v21's): %s" % "; ".join("%s  <>  %s: %d" % (k[0], k[1], c) for k, c in Counter(
        (re.sub(r"\d+", "N", x[3]), re.sub(r"\d+", "N", x[4])) for x in ans.values()).most_common(6)))
    acted = [g for g in v22 if g["gid"] in ans]
    quiet = [g for g in v22 if g["gid"] not in ans]
    L.append("  an enemy giant barracks in v22's games: %d; of them the rule acted in %d; the rule acted without one in %d; a giant barracks and no giant trained: %d games (the rule acted in %d)" % (
        sum(1 for g in v22 if g["hasgb"]), sum(1 for g in acted if g["hasgb"]), sum(1 for g in acted if not g["hasgb"]),
        sum(1 for g in v22 if g["hasgb"] and not g["grel"]), sum(1 for g in acted if g["hasgb"] and not g["grel"])))
    pgb = [g for g in play if g["hasgb"]]
    pno = [g for g in play if not g["hasgb"]]
    wgb = [g for g in whole21 if g["hasgb"]]
    wno = [g for g in whole21 if not g["hasgb"]]
    for name, gs in (("v22, the rule acted", acted), ("v22, the rule did not act", quiet), ("the play, a giant barracks in the game", pgb),
                     ("the play, no giant barracks", pno), ("v21 (whole placements), a giant barracks", wgb), ("v21 (whole placements), none", wno)):
        L.append(Lz.summary(name, gs))
    L.append("  the ratings by class (fitted on the class's games): ")
    rows = {}
    for name, gs in (("v22, the rule acted", acted), ("v22, the rule did not act", quiet), ("the play, a giant barracks", pgb), ("the play, no giant barracks", pno),
                     ("v21, a giant barracks", wgb), ("v21, no giant barracks", wno)):
        rows[name] = rating(gs, scale)
        L.append("    %-34s %6.2f +- %.2f on %d games (the opponents' mean rating %.2f)" % (name, rows[name][0], rows[name][1], len(gs), m(g["rating"] for g in gs)))
    for a, b in (("v22, the rule acted", "the play, a giant barracks"), ("v22, the rule did not act", "the play, no giant barracks"),
                 ("v22, the rule acted", "v21, a giant barracks"), ("v22, the rule did not act", "v21, no giant barracks")):
        dd, ss = rows[a][0] - rows[b][0], math.sqrt(rows[a][1] ** 2 + rows[b][1] ** 2)
        L.append("    %s less %s: %+.2f +- %.2f (%.1f SE)" % (a, b, dd, ss, dd / ss))
    da = rows["v22, the rule acted"][0] - rows["the play, a giant barracks"][0]
    dq = rows["v22, the rule did not act"][0] - rows["the play, no giant barracks"][0]
    sda = math.sqrt(rows["v22, the rule acted"][1] ** 2 + rows["the play, a giant barracks"][1] ** 2)
    sdq = math.sqrt(rows["v22, the rule did not act"][1] ** 2 + rows["the play, no giant barracks"][1] ** 2)
    L.append("    the rule's games less the other games (the day taken out, if it is the same in both classes): %+.2f +- %.2f rating points in the rule's games, "
             "%+.2f +- %.2f over all games at their share (%.1f %%)" % (da - dq, math.sqrt(sda ** 2 + sdq ** 2), (da - dq) * len(acted) / len(v22),
                                                                    math.sqrt(sda ** 2 + sdq ** 2) * len(acted) / len(v22), 100.0 * len(acted) / len(v22)))
    L.append("  expected wins at the play's class ratings: the rule's games %d won, expected %.1f; the other games %d won, expected %.1f" % (
        sum(g["won"] for g in acted), sum(1 / (1 + math.exp(-(rows["the play, a giant barracks"][0] - g["rating"]) / scale)) for g in acted),
        sum(g["won"] for g in quiet), sum(1 / (1 + math.exp(-(rows["the play, no giant barracks"][0] - g["rating"]) / scale)) for g in quiet)))
    L.append("  the rule's games, v22 less the play's games with a giant barracks:")
    sel = ("won, share of games", "kills of the enemy queen, share", "won races, share", "lost races, share", "our queen's deaths, share", "game length, turns",
           "opponent's rating", "enemy giants trained, a game", "own towers lost to giants, a game", "own towers built, a game", "own towers at turn 100",
           "own towers at turn 150", "HP to knights, turns 50-99", "HP to knights, turns 100-149", "HP to knights, turns 150-199", "HP to knights, turns 200-249",
           "HP to knights, the game", "HP to enemy towers, the game", "the same, turns 50-99", "the same, turns 100-249", "the same, the game",
           "the final margin, our HP less theirs", "our knight releases, turns 50-99", "our knight releases, turns 100-249", "our knight releases, the game",
           "their knight releases, turns 100-249", "their income at turn 100", "gold mined in the game, ours", "gold mined in the game, theirs")
    R.table(L, pgb, acted, "play", "v22", [x for x in R.MEASURES + extra if x[0] in sel])
    L.append("  the other games, v22 less the play's games without a giant barracks (the same commands: the day's field and chance):")
    R.table(L, pno, quiet, "play", "v22", [x for x in R.MEASURES + extra if x[0] in (
        "won, share of games", "kills of the enemy queen, share", "lost races, share", "our queen's deaths, share", "game length, turns", "opponent's rating",
        "a booming opponent (four mines before turn 120), share", "HP to knights, turns 0-24", "HP to knights, turns 25-49", "HP to knights, the game",
        "the same, the game", "the final margin, our HP less theirs", "our knight releases, the game", "their knight releases, the game")])

    L += ["", "== 4. the giants and the archers"]
    L.append(giant_line("the play (637 games)", play))
    L.append(by_lost("the play", play))
    L.append(giant_line("v21, the four whole placements", whole21))
    L.append(giant_line("v22", v22))
    L.append(by_lost("v22", v22))
    gg = [g for g in v22 if g["grel"]]
    noar = [g for g in gg if not g["arel"]]
    L.append("  v22's giant games without an archer training: %d (no archer barracks in %d); with one: %d" % (
        len(noar), sum(1 for g in noar if g["abar"] is None), len(gg) - len(noar)))
    for label, sub in (("the archers trained within 5 turns of the first giant's training", [g for g in gg if g["arel"] and g["arel"][0] - g["grel"][0] <= 5]),
                       ("6 to 15 turns after", [g for g in gg if g["arel"] and 5 < g["arel"][0] - g["grel"][0] <= 15]),
                       ("later than 15 turns", [g for g in gg if g["arel"] and g["arel"][0] - g["grel"][0] > 15]), ("never", noar)):
        if sub:
            L.append("    %-66s %3d games, won %5.1f %%, deaths %2d, kills %2d; towers lost to giants %.2f a game; giants %.2f" % (
                label, len(sub), 100 * m(g["won"] for g in sub), sum(g["death"] for g in sub), sum(g["kill"] for g in sub), m(g["ntl"] for g in sub), m(g["ngi"] for g in sub)))
    for label, f in (("one giant", lambda g: g["ngi"] == 1), ("two giants", lambda g: g["ngi"] == 2), ("three or more", lambda g: g["ngi"] >= 3)):
        for name, gs in (("the play", play), ("v22", v22)):
            sub = [g for g in gs if g["grel"] and f(g)]
            if sub:
                L.append("    %-12s %-9s %3d games, won %5.1f %%, deaths %2d (%4.1f %%), kills %2d (%4.1f %%); towers lost to giants %.2f a game; our knight releases %.1f; our archer releases %.2f" % (
                    label + ",", name + ":", len(sub), 100 * m(g["won"] for g in sub), sum(g["death"] for g in sub), 100 * m(g["death"] for g in sub),
                    sum(g["kill"] for g in sub), 100 * m(g["kill"] for g in sub), m(g["ntl"] for g in sub), m(g["rel"] for g in sub), m(g["nar"] for g in sub)))
    for name, gs in (("the play", play), ("v22", v22)):
        x = [g for g in gs if g["grel"]]
        second = [g["grel"][1] - g["grel"][0] for g in x if len(g["grel"]) > 1]
        L.append("  %s, giants a giant game: one %d (%.0f %%), two %d (%.0f %%), three or more %d (%.0f %%); the giant barracks at turn %s, the first giant's training at %s, "
                 "the second %s turns after the first (%d games); games that reach turn 250: %.0f %%" % (
                     name, sum(1 for g in x if g["ngi"] == 1), 100.0 * sum(1 for g in x if g["ngi"] == 1) / len(x), sum(1 for g in x if g["ngi"] == 2),
                     100.0 * sum(1 for g in x if g["ngi"] == 2) / len(x), sum(1 for g in x if g["ngi"] >= 3), 100.0 * sum(1 for g in x if g["ngi"] >= 3) / len(x),
                     quart(g["gbar"] for g in x), quart(g["grel"][0] for g in x), quart(second), len(second), 100.0 * m(1.0 if g["race"] else 0.0 for g in x)))
    L.append("  the giant users, games with a giant barracks (the play | v22): won/games, deaths, kills, towers lost to giants a game, giants a game")
    for o in USERS + ("(the others)",):
        def pick(gs):
            return [g for g in gs if g["hasgb"] and ((g["opp"] in USERS) is False if o == "(the others)" else g["opp"] == o)]
        a, b = pick(play), pick(v22)
        if a or b:
            def cell(x):
                return "%2d/%2d, %2d, %2d, %.2f, %.2f" % (sum(g["won"] for g in x), len(x), sum(g["death"] for g in x), sum(g["kill"] for g in x),
                                                        m(g["ntl"] for g in x), m(g["ngi"] for g in x)) if x else "-"
            L.append("    %-18s %-32s | %s" % (o, cell(a), cell(b)))
    L.append("  the giant users' games with a giant barracks at the play's rates and v22's mix: won %.1f expected of %d, v22 won %d" % (
        sum(len([g for g in v22 if g["hasgb"] and g["opp"] == o]) * m(g["won"] for g in play if g["hasgb"] and g["opp"] == o)
            for o in USERS if [g for g in play if g["hasgb"] and g["opp"] == o] and [g for g in v22 if g["hasgb"] and g["opp"] == o]),
        sum(len([g for g in v22 if g["hasgb"] and g["opp"] == o]) for o in USERS if [g for g in play if g["hasgb"] and g["opp"] == o]),
        sum(sum(g["won"] for g in v22 if g["hasgb"] and g["opp"] == o) for o in USERS if [g for g in play if g["hasgb"] and g["opp"] == o])))

    L += ["", "== 5. per upload: games; won, kills, deaths, lost races (shares); at turn 250; lost races within 10 HP; HP to knights; giant barracks games (won); the opponent's rating (mean, median, players)"]
    for name, gs in (("v21", v21), ("v22", v22)):
        per = defaultdict(list)
        for g in gs:
            per[g["upload"]].append(g)
        for u, x in sorted(per.items()):
            rs = sorted(g["rating"] for g in x if g["rating"] is not None)
            lost = [g for g in x if g["race_lost"]]
            L.append("  %s upload %d: %3d games; %5.1f %%, %4.1f %%, %4.1f %%, %4.1f %%; %d at turn 250, %d before it; %d of %d lost races within 10 HP; %5.2f; %d (%d); %.2f, %.2f, %d" % (
                name, u, len(x), 100.0 * m(g["won"] for g in x), 100.0 * m(g["kill"] for g in x), 100.0 * m(g["death"] for g in x),
                100.0 * m(g["race_lost"] for g in x), sum(1 for g in x if g["turns"] >= 250), sum(1 for g in x if g["turns"] < 250),
                sum(1 for g in lost if -g["margin"] <= 10), len(lost), m(g["kd0_250"] for g in x), sum(g["hasgb"] for g in x), sum(g["won"] for g in x if g["hasgb"]),
                m(rs), rs[len(rs) // 2] if len(rs) % 2 else (rs[len(rs) // 2 - 1] + rs[len(rs) // 2]) / 2.0, len(set(g["opp"] for g in x))))
            L.append("     seat 0: %d of %d, seat 1: %d of %d; rated 22 or more: %d games (%d won), 24 or more: %d (%d), below 20: %d (%d); equal scores %d (as player 1 %d); removed players %d" % (
                sum(g["won"] for g in x if g["seat"] == 0), sum(1 for g in x if g["seat"] == 0), sum(g["won"] for g in x if g["seat"] == 1),
                sum(1 for g in x if g["seat"] == 1), sum(1 for g in x if g["rating"] >= 22), sum(g["won"] for g in x if g["rating"] >= 22),
                sum(1 for g in x if g["rating"] >= 24), sum(g["won"] for g in x if g["rating"] >= 24), sum(1 for g in x if g["rating"] < 20),
                sum(g["won"] for g in x if g["rating"] < 20), sum(g["tie"] for g in x), sum(g["tie"] for g in x if g["seat"] == 1), sum(g["removed"] for g in x)))
            if name == "v22":
                ra, sa = rating([g for g in x if g["gid"] in ans], scale)
                rq, sq = rating([g for g in x if g["gid"] not in ans], scale)
                L.append("     the rule acted in %d games (%d won, rating %.2f +- %.2f); the others %d (%d won, rating %.2f +- %.2f)" % (
                    sum(1 for g in x if g["gid"] in ans), sum(g["won"] for g in x if g["gid"] in ans), ra, sa,
                    sum(1 for g in x if g["gid"] not in ans), sum(g["won"] for g in x if g["gid"] not in ans), rq, sq))

    L += ["", "== 6. the races (games that reach turn 250) and their margins"]
    for name, gs in (("the play", play), ("v21", whole21), ("v22", v22), ("v22, the rule acted", acted), ("v22, the rule did not act", quiet)):
        r = [g for g in gs if g["race"]]
        close = [g for g in r if abs(g["margin"]) <= 5]
        lost = [g for g in r if not g["won"]]
        L.append("  %s: %d races, %d won (%.1f %%); close (within 5 HP) %d: %d won, %d lost; lost within 2 HP %d; equal scores %d (as player 1 %d, all ranked losses; as player 0 %d); "
                 "standoffs %d (won %d); HP lost to knights %.2f and to towers %.2f, theirs %.2f and %.2f" % (
                     name, len(r), sum(g["won"] for g in r), 100.0 * m(g["won"] for g in r), len(close), sum(g["won"] for g in close), sum(1 - g["won"] for g in close),
                     sum(1 for g in lost if -g["margin"] <= 2), sum(g["tie"] for g in r), sum(g["tie"] for g in r if g["seat"] == 1), sum(g["tie"] for g in r if g["seat"] == 0),
                     sum(g["standoff"] for g in r), sum(g["won"] for g in r if g["standoff"]), m(g["kd0_250"] for g in r), m(g["td"] for g in r),
                     m(g["okd0_250"] for g in r), m(g["otd"] for g in r)))
    for name, gs in (("v21", whole21), ("v22", v22)):
        tw = [g for g in gs if g["td"] > 0]
        L.append("  %s, HP to enemy towers: %d games, %.0f HP in all; lost races among them %d, of them lost by less than the towers took %d" % (
            name, len(tw), sum(g["td"] for g in tw), sum(g["race_lost"] for g in tw), sum(1 for g in tw if g["race_lost"] and -g["margin"] < g["td"])))

    L += ["", "== 7. our queen's deaths"]
    for name, gs in (("the play", play), ("v21", whole21), ("v22", v22)):
        dd = [g for g in gs if g["death"]]
        L.append("  %s: %d deaths of %d games (%.1f %%): with enemy giants %d (of %d such games), without %d (of %d); a booming opponent %d (of %d); "
                 "before turn 100 %d, on turns 100-149 %d, 150-199 %d, 200-249 %d; with two own towers or fewer standing at the end %d; the opponent's rating %.2f" % (
                     name, len(dd), len(gs), 100.0 * len(dd) / len(gs), sum(1 for g in dd if g["giants"]), sum(1 for g in gs if g["giants"]),
                     sum(1 for g in dd if not g["giants"]), sum(1 for g in gs if not g["giants"]), sum(1 for g in dd if g["boom"]), sum(1 for g in gs if g["boom"]),
                     sum(1 for g in dd if g["turns"] < 100), sum(1 for g in dd if 100 <= g["turns"] < 150), sum(1 for g in dd if 150 <= g["turns"] < 200),
                     sum(1 for g in dd if g["turns"] >= 200), sum(1 for g in dd if A.fnum(g["ts"][-1]["T"]) <= 2), m(g["rating"] for g in dd)))
    dd = [g for g in v22 if g["death"]]
    L.append("  v22's deaths by opponent: %s" % ", ".join("%s %d" % kv for kv in Counter(g["opp"] or "(boss)" for g in dd).most_common()))
    L.append("  v22's deaths: the rule acted in %d of %d; a giant in %d; an archer training in %d" % (
        sum(1 for g in dd if g["gid"] in ans), len(dd), sum(1 for g in dd if g["grel"]), sum(1 for g in dd if g["arel"])))

    per = {nm: defaultdict(list) for nm in ("play", "v22")}
    for name, gs in (("play", play), ("v22", v22)):
        for g in gs:
            per[name][g["opp"] or "(boss)"].append(g)
    L += ["", "== 8. opponents met 5 times or more by the play and by v22: games, won, lost races, deaths, giant barracks games; the opponent's rating (the play | v22)"]
    keys = ("won", "race_lost", "death")
    tot = {"play": [0, 0, 0, 0], "v22": [0, 0, 0, 0]}
    common = []
    for opp in sorted(set(per["play"]) & set(per["v22"]), key=lambda o: -len(per["v22"][o])):
        a, b = per["play"][opp], per["v22"][opp]
        if len(a) >= 5 and len(b) >= 5:
            common.append(opp)
            L.append("    %-18s %2d games, %2d won, %2d lost races, %2d deaths, giant barracks %2d, rated %.2f | %2d games, %2d won, %2d lost races, %2d deaths, giant barracks %2d, rated %.2f" % (
                opp, len(a), sum(g["won"] for g in a), sum(g["race_lost"] for g in a), sum(g["death"] for g in a), sum(g["hasgb"] for g in a), m(g["rating"] for g in a),
                len(b), sum(g["won"] for g in b), sum(g["race_lost"] for g in b), sum(g["death"] for g in b), sum(g["hasgb"] for g in b), m(g["rating"] for g in b)))
            for k, x in (("play", a), ("v22", b)):
                tot[k][0] += len(x)
                for i, key in enumerate(keys):
                    tot[k][i + 1] += sum(g[key] for g in x)
    L.append("    together: the play %d games, %.1f %% won, %.1f %% lost races, %.1f %% deaths | v22 %d games, %.1f %% won, %.1f %% lost races, %.1f %% deaths" % (
        tot["play"][0], 100.0 * tot["play"][1] / tot["play"][0], 100.0 * tot["play"][2] / tot["play"][0], 100.0 * tot["play"][3] / tot["play"][0],
        tot["v22"][0], 100.0 * tot["v22"][1] / tot["v22"][0], 100.0 * tot["v22"][2] / tot["v22"][0], 100.0 * tot["v22"][3] / tot["v22"][0]))
    w = {k: 0.0 for k in keys}
    n22 = 0
    for opp in common:
        a, b = per["play"][opp], per["v22"][opp]
        n22 += len(b)
        for k in keys:
            w[k] += len(b) * sum(g[k] for g in a) / float(len(a))
    L.append("    the play's rates against these opponents weighted by v22's games with each: %.1f %% won, %.1f %% lost races, %.1f %% deaths (v22's own above)" % (
        100.0 * w["won"] / n22, 100.0 * w["race_lost"] / n22, 100.0 * w["death"] / n22))
    # the same split by the rule: giant-barracks games and the others, at v22's mix
    for label, f in (("games with a giant barracks", lambda g: g["hasgb"]), ("games without one", lambda g: not g["hasgb"])):
        exp, won, cnt = 0.0, 0.0, 0
        for opp in common:
            a, b = [g for g in per["play"][opp] if f(g)], [g for g in per["v22"][opp] if f(g)]
            if a and b:
                exp += len(b) * m(g["won"] for g in a)
                won += sum(g["won"] for g in b)
                cnt += len(b)
        L.append("    %s against these opponents (both sets have such games): v22 won %d of %d, the play's rates at v22's mix expect %.1f" % (label, won, cnt, exp))
    for name, gs in (("the play", play), ("v22", v22)):
        x = [g for g in gs if (g["opp"] or "(boss)") not in common]
        L.append("    the other opponents, %s: %d games against %d players, %.1f %% won (%d), %d lost races, %d deaths; rated %.2f" % (
            name, len(x), len(set(g["opp"] for g in x)), 100.0 * m(g["won"] for g in x), sum(g["won"] for g in x), sum(g["race_lost"] for g in x),
            sum(g["death"] for g in x), m(g["rating"] for g in x)))

    L += ["", "== 9. v22: opponents met 6 times or more, and the Gold boss (no pseudo)"]
    for opp, sub in sorted(per["v22"].items(), key=lambda kv: -len(kv[1])):
        if len(sub) >= 6 or opp == "(boss)":
            L.append("  %-18s %2d games, won %2d, lost races %2d, deaths %2d, rating %.2f; dealt %.1f, taken %.1f; a giant barracks in %d (won %d), giants %.2f a game, towers lost to them %.2f; our archer releases %.2f" % (
                opp, len(sub), sum(g["won"] for g in sub), sum(g["race_lost"] for g in sub), sum(g["death"] for g in sub), m(g["rating"] for g in sub),
                m(g["okd0_250"] for g in sub), m(g["kd0_250"] for g in sub), sum(g["hasgb"] for g in sub), sum(g["won"] for g in sub if g["hasgb"]),
                m(g["ngi"] for g in sub), m(g["ntl"] for g in sub), m(g["nar"] for g in sub)))
    b = per["v22"].get("(boss)", [])
    if b:
        L.append("  the boss: %d games, %d won (as player 0 %d of %d, as player 1 %d of %d); %d at turn 250; our HP lost to knights %.1f and to towers %.1f, its %.1f and %.1f; rated %.2f-%.2f" % (
            len(b), sum(g["won"] for g in b), sum(g["won"] for g in b if g["seat"] == 0), sum(1 for g in b if g["seat"] == 0),
            sum(g["won"] for g in b if g["seat"] == 1), sum(1 for g in b if g["seat"] == 1), sum(1 for g in b if g["turns"] >= 250),
            m(g["kd0_250"] for g in b), m(g["td"] for g in b), m(g["okd0_250"] for g in b), m(g["otd"] for g in b),
            min(g["rating"] for g in b), max(g["rating"] for g in b)))
        for g in b:
            L.append("    boss game %d upload %d seat %d: scores %s, %s, %d turns, rating %.2f" % (
                g["gid"], g["upload"], g["seat"], g["scores"], "won" if g["won"] else "lost", g["turns"], g["rating"]))

    L += ["", "== 10. v22's games with equal scores (CG's ranks; docs/rules/inferred.md) and with a removed player"]
    for g in v22:
        if g["tie"] or g["removed"]:
            L.append("  v22 %d upload %d seat %d vs %s: scores %s, ranks %s, %s, %d turns" % (
                g["gid"], g["upload"], g["seat"], g["opp"], g["scores"], g["ranks"], "won" if g["won"] else "lost", g["turns"]))

    L += ["", "== 11. by the opponent's rating (the rating at the fetch): games, won (v21's four whole placements | v22)"]
    for lo, hi in A.BANDS:
        cells = []
        for gs in (whole21, v22):
            sub = [g for g in gs if g["rating"] is not None and lo <= g["rating"] < hi]
            cells.append("%3d games, %5.1f %% won (%3d), deaths %2d, lost races %2d" % (
                len(sub), 100.0 * m(g["won"] for g in sub) if sub else float("nan"), sum(g["won"] for g in sub), sum(g["death"] for g in sub), sum(g["race_lost"] for g in sub)))
        L.append("  %-10s %s | %s" % ("below %d:" % hi if lo < 0 else "%d and up:" % lo if hi > 90 else "%d-%d:" % (lo, hi), cells[0], cells[1]))
    for name, gs in (("v21", whole21), ("v22", v22)):
        L.append("  %s: %d games, %d won (%.1f %%), %d deaths, %d lost races, %d kills; the opponents' mean rating %.2f; at 22 or more %.0f %% of the games, at 24 or more %.0f %%" % (
            name, len(gs), sum(g["won"] for g in gs), 100.0 * m(g["won"] for g in gs), sum(g["death"] for g in gs), sum(g["race_lost"] for g in gs), sum(g["kill"] for g in gs),
            m(g["rating"] for g in gs), 100.0 * m(1.0 if g["rating"] >= 22 else 0.0 for g in gs), 100.0 * m(1.0 if g["rating"] >= 24 else 0.0 for g in gs)))
    rated = [g for g in v22 if g["rating"] is not None]
    L.append("  expected wins from v22's field (%d games, %d won): at v21's performance %.2f: %.1f; at the play's rating %.2f: %.1f; at v22's %.2f: %.1f" % (
        len(rated), sum(g["won"] for g in rated), lab["v21"]["performance"], sum(1 / (1 + math.exp(-(lab["v21"]["performance"] - g["rating"]) / scale)) for g in rated),
        rp, sum(1 / (1 + math.exp(-(rp - g["rating"]) / scale)) for g in rated),
        lab["v22"]["performance"], sum(1 / (1 + math.exp(-(lab["v22"]["performance"] - g["rating"]) / scale)) for g in rated)))

    L += ["", "== 12. v22's opponents: games with each (the first fourteen), distinct players by upload"]
    cnt = Counter(g["opp"] or "(boss)" for g in v22)
    L.append("  %s; together %d of %d games; distinct players %d" % (", ".join("%s %d" % kv for kv in cnt.most_common(14)), sum(c for _, c in cnt.most_common(14)), len(v22), len(cnt)))
    for name, gs in (("v21", whole21), ("v22", v22)):
        per = defaultdict(set)
        for g in gs:
            per[g["upload"]].add(g["opp"])
        L.append("  %s, distinct players by upload: %s" % (name, ", ".join("%d: %d" % (u, len(x)) for u, x in sorted(per.items()))))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
