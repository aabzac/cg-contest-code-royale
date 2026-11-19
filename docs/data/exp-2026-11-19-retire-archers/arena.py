"""What v23's rules did on the arena: v23's Gold games beside v22's of the same day and the play v23 returns to (v21's
games and v20's), from the study probe's files, the games manifests and v21's and v22's answers on v23's positions.

Usage (from the repository root of the worktree, after arena.sh):
  python -B -I docs/data/exp-2026-11-19-retire-archers/arena.py OUT.txt

Games: v23's three Gold uploads (agents 6911039, 6911088, 6911179; three whole placements of 90), v22's three (270
games, the probe of 2026-11-19), v21's five (371 games, the probe of 2026-11-18; "v21" in a table is its four whole
placements, 360 games) and v20's three (295 games, the probe of 2026-11-17). The loaders and the definitions are the
earlier rounds' (docs/data/exp-2026-11-18-archers/arena.py and the ones it loads: won, death, lost race, kill, HP to
knights, a giant barracks, a giant, giant-turns, our archers, a tower lost to a giant, a race, a standoff, the ratings).
And here:
- the play: v21's 371 games and the 266 of v20 the rule of the early barracks would not change (637 games, as in
  v22's round). v23 is v22 with the archers off and the safe stand on, so it is the play with the safe stand.
- the stand's games: the v23 games where v21 would print another line on some turn (cgAttribute -Pbot=v21 says
  DIFF); every other v23 game is the play's commands.
- the archers' games: the v23 games where v22 would print another line (cgAttribute -Pbot=v22 says DIFF) that are not
  the stand's: where v22's archer rule would have acted.
- v22's rule games: v22's games where v21 would print another line (v22's round, replays/study/gold-v22-2026-11-19).
- the classes: a game with an enemy giant barracks (the opponent's "built BARRACKS-G" event) and a game without one.
  A class's rating is fitted on its games alone (tools/arena_compare.py's model at Gold's fitted scale).
- the archers' part, the same day: v23 less v22 in the games with a giant barracks, less v23 less v22 in the games
  without one (the same commands there but for the stand: the hours' field and chance).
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
# v22's round's arena.py by its path (tools/arena.py carries the module name "arena").
_spec = importlib.util.spec_from_file_location("archers_arena", os.path.join(HERE, "..", "exp-2026-11-18-archers", "arena.py"))
X = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(X)
Lz, R, A, C = X.Lz, X.R, X.A, X.C

OUT = "replays/study/gold-v23-2026-11-19"
A.VERSIONS["v23"] = {"agents": [6911039, 6911088, 6911179], "date": "2026-11-19", "probe": OUT + "/probe-v23"}
m, quart, rating, t_two_sided = X.m, X.quart, X.rating, X.t_two_sided
USERS = X.USERS


def answers(bot):
    """gid -> (number of differing turns, the first one's turn, its kind, v23's line, the bot's line) from cgAttribute
    -Pbot=<bot> on v23's games; and the counts of SAME and of the other verdicts."""
    out, same, other = {}, 0, 0
    for u in (1, 2, 3):
        for line in open("%s/as-%s-upload-0%d.txt" % (OUT, bot, u), encoding="utf-8", errors="replace"):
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


def proxy_rows():
    """{(gid, bot): row} of the forward csv (cgCounter with v21, v22 and v23 on v23's games)."""
    rows = {}
    with open(OUT + "/forward.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[(int(r["gid"]), r["bot"])] = r
    return rows


def cell(gs):
    return "%3d games, won %3d (%5.1f %%), deaths %2d (%4.1f %%), lost races %2d, kills %2d; rated %.2f" % (
        len(gs), sum(g["won"] for g in gs), 100 * m(g["won"] for g in gs), sum(g["death"] for g in gs), 100 * m(g["death"] for g in gs),
        sum(g["race_lost"] for g in gs), sum(g["kill"] for g in gs), m(g["rating"] for g in gs)) if gs else "no games"


def diff(rows, a, b):
    dd, ss = rows[a][0] - rows[b][0], math.sqrt(rows[a][1] ** 2 + rows[b][1] ** 2)
    return dd, ss


def main():
    out = sys.argv[1]
    v20, v21, v22, v23 = X.load("v20"), X.load("v21"), X.load("v22"), X.load("v23")
    changed, _ = R.changed_for_v20()
    play = v21 + [g for g in v20 if g["gid"] not in changed]
    whole21 = [g for g in v21 if g["upload"] > 1]
    a22, _, _ = X.answers()
    v22r = [g for g in v22 if g["gid"] in a22]
    s21, same21, oth21 = answers("v21")
    s22, same22, oth22 = answers("v22")
    stand = [g for g in v23 if g["gid"] in s21]
    v23q = [g for g in v23 if g["gid"] not in s21]
    arch = [g for g in v23 if g["gid"] in s22 and g["gid"] not in s21]
    report = C.compare(C.load("docs/data/arena-uploads.json"), "v23", "v22")["leagues"]["gold"]
    scale = report["scale"]
    lab = report["labels"]
    L = ["v23's Gold games beside v22's and the play's (docs/data/exp-2026-11-19-retire-archers/arena.py)."]
    for name, gs in (("v21", v21), ("v22", v22), ("v23", v23)):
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
    for name in ("v19", "v20", "v21", "v22", "v23"):
        L.append("  %s: placements %s, mean %.3f, SD %.2f; performance %.2f +- %.2f on %d games" % (
            name, " ".join("%.2f" % x for x in lab[name]["placementScores"]), lab[name]["mean"], lab[name]["sd"], lab[name]["performance"],
            lab[name]["performanceSe"], lab[name]["games"]))
    v = report["verdict"]
    L.append("  P1: %s (%s); the difference of the performances %.2f +- %.2f (%.1f SE)" % (
        v["decision"], v["why"], v["perfDiff"], v["perfDiffSe"], v["perfDiff"] / v["perfDiffSe"]))
    n = report["noise"]
    L.append("  Gold's own noise: pooled SD %.3f on %d df, M %.2f; the verdicts use M %.2f" % (n["pooledSd"], n["df"], n["M"], n["usedM"]))
    for other in ("v22", "v21"):
        d = lab["v23"]["mean"] - lab[other]["mean"]
        se = n["pooledSd"] * math.sqrt(1.0 / len(lab["v23"]["placementScores"]) + 1.0 / len(lab[other]["placementScores"]))
        L.append("  the placement means by Gold's own pooled SD: v23 less %s %+.2f +- %.2f (SE), t %.2f on %d df, two-sided p %.3f" % (
            other, d, se, d / se, n["df"], t_two_sided(d / se, n["df"])))
    p10 = lab["v20"]["placementScores"] + lab["v21"]["placementScores"] + lab["v23"]["placementScores"]
    mu10 = sum(p10) / len(p10)
    sd10 = math.sqrt(sum((x - mu10) ** 2 for x in p10) / (len(p10) - 1))
    p7 = lab["v20"]["placementScores"] + lab["v21"]["placementScores"]
    mu7 = sum(p7) / len(p7)
    L.append("  the play's placements: v20's and v21's seven, mean %.2f; with v23's three, ten placements of the play, mean %.2f, SD %.2f, from %.2f to %.2f" % (
        mu7, mu10, sd10, min(p10), max(p10)))
    for name in ("v22", "v23"):
        d = lab[name]["mean"] - mu7
        se = n["pooledSd"] * math.sqrt(1 / 3.0 + 1 / 7.0)
        L.append("  %s less the play's seven placements %+.2f +- %.2f (SE by the pooled SD), t %.2f, p %.3f" % (name, d, se, d / se, t_two_sided(d / se, n["df"])))
    rp, sep = rating(play, scale)
    for name, gs in (("v22", v22), ("v23", v23), ("v23, the play's commands (not the stand's games)", v23q)):
        r, se = rating(gs, scale)
        L.append("  the play's 637 games as one rating %.2f +- %.2f; %s's %d: %.2f +- %.2f; less the play %+.2f +- %.2f (%.1f SE)" % (
            rp, sep, name, len(gs), r, se, r - rp, math.sqrt(sep ** 2 + se ** 2), (r - rp) / math.sqrt(sep ** 2 + se ** 2)))
    r22, se22 = rating(v22, scale)
    r23, se23 = rating(v23, scale)
    L.append("  v23 less v22, one rating each: %+.2f +- %.2f" % (r23 - r22, math.sqrt(se22 ** 2 + se23 ** 2)))
    L.append("  the early rollback line for the next candidate if v23 is the selected version (its mean less 2 M): %.2f" % (lab["v23"]["mean"] - 2 * n["usedM"]))

    L += ["", "== 2. the answers on v23's positions"]
    L.append("  v21's (the stand's games): %d games the same, %d differ, %d not compared" % (same21, len(s21), oth21))
    for gid, x in sorted(s21.items()):
        g = next(g for g in v23 if g["gid"] == gid)
        L.append("    %d upload %d seat %d vs %s: %d differing turns, the first at turn %d (%s): v23 [%s], v21 [%s]; %s, %d turns, scores %s; HP to enemy towers %.0f, HP to knights %.0f; a giant barracks %s" % (
            gid, g["upload"], g["seat"], g["opp"], x[0], x[1], x[2], x[3], x[4], "won" if g["won"] else "lost", g["turns"], g["scores"], g["td"], g["kd0_250"],
            "yes" if g["hasgb"] else "no"))
    L.append("  v22's: %d games the same, %d differ (the stand's %d among them), %d not compared" % (same22, len(s22), sum(1 for gid in s22 if gid in s21), oth22))
    firsts = sorted(x[1] for gid, x in s22.items() if gid not in s21)
    L.append("  the archers' games (v22 differs, not the stand's): %d; the first difference's turn: median %d, quartiles %d / %d, from %d to %d; before turn 50 in %d games; its kind: %s" % (
        len(firsts), firsts[len(firsts) // 2], firsts[len(firsts) // 4], firsts[3 * len(firsts) // 4], firsts[0], firsts[-1], sum(1 for x in firsts if x < 50),
        ", ".join("%s %d" % kv for kv in Counter(x[2] for gid, x in s22.items() if gid not in s21).most_common())))
    L.append("  the first differing commands (v23's | v22's): %s" % "; ".join("%s  <>  %s: %d" % (k[0], k[1], c) for k, c in Counter(
        (re.sub(r"\d+", "N", x[3]), re.sub(r"\d+", "N", x[4])) for gid, x in s22.items() if gid not in s21).most_common(6)))
    L.append("  an enemy giant barracks in v23's games: %d; v22's archers would have acted in %d of them; without one in %d; a giant barracks and no giant trained: %d games" % (
        sum(1 for g in v23 if g["hasgb"]), sum(1 for g in arch if g["hasgb"]), sum(1 for g in arch if not g["hasgb"]), sum(1 for g in v23 if g["hasgb"] and not g["grel"])))
    L.append("  v22's games: an enemy giant barracks in %d; v22's rule acted in %d (%d of them with a giant barracks)" % (
        sum(1 for g in v22 if g["hasgb"]), len(v22r), sum(1 for g in v22r if g["hasgb"])))

    L += ["", "== 3. the classes: games with an enemy giant barracks and without"]
    sets = (("the play", play), ("v21 (whole placements)", whole21), ("v22", v22), ("v23", v23))
    rows = {}
    for name, gs in sets:
        gb = [g for g in gs if g["hasgb"]]
        no = [g for g in gs if not g["hasgb"]]
        rows[(name, "gb")] = rating(gb, scale)
        rows[(name, "no")] = rating(no, scale)
        L.append("  %-24s giant barracks: %s, rating %.2f +- %.2f" % (name, cell(gb), rows[(name, "gb")][0], rows[(name, "gb")][1]))
        L.append("  %-24s none:           %s, rating %.2f +- %.2f" % ("", cell(no), rows[(name, "no")][0], rows[(name, "no")][1]))
    L.append("  differences of the class ratings (a less b, then the giant class's gap less the other class's):")
    for a, b in (("v23", "v22"), ("v23", "the play"), ("v23", "v21 (whole placements)"), ("v22", "the play")):
        dg, sg = diff(rows, (a, "gb"), (b, "gb"))
        dn, sn = diff(rows, (a, "no"), (b, "no"))
        share = m(1.0 if g["hasgb"] else 0.0 for g in dict(sets)[a])
        L.append("    %s less %s: giant barracks %+.2f +- %.2f, none %+.2f +- %.2f; the giant class's own part %+.2f +- %.2f rating points in its games, %+.2f +- %.2f over all games at their share (%.1f %%)" % (
            a, b, dg, sg, dn, sn, dg - dn, math.sqrt(sg ** 2 + sn ** 2), (dg - dn) * share, math.sqrt(sg ** 2 + sn ** 2) * share, 100 * share))
    gb22, gb23 = [g for g in v22 if g["hasgb"]], [g for g in v23 if g["hasgb"]]
    no22, no23 = [g for g in v22 if not g["hasgb"]], [g for g in v23 if not g["hasgb"]]
    L.append("  expected wins at v22's class ratings: v23's giant games %d won, expected %.1f; the other games %d won, expected %.1f" % (
        sum(g["won"] for g in gb23), sum(1 / (1 + math.exp(-(rows[("v22", "gb")][0] - g["rating"]) / scale)) for g in gb23),
        sum(g["won"] for g in no23), sum(1 / (1 + math.exp(-(rows[("v22", "no")][0] - g["rating"]) / scale)) for g in no23)))
    L.append("  expected wins at the play's class ratings: v23's giant games %d won, expected %.1f; the other games %d won, expected %.1f" % (
        sum(g["won"] for g in gb23), sum(1 / (1 + math.exp(-(rows[("the play", "gb")][0] - g["rating"]) / scale)) for g in gb23),
        sum(g["won"] for g in no23), sum(1 / (1 + math.exp(-(rows[("the play", "no")][0] - g["rating"]) / scale)) for g in no23)))
    extra = [("an enemy giant barracks in the game, share", lambda g: g["hasgb"]), ("enemy giants trained, a game", lambda g: g["ngi"]),
             ("own towers lost to giants, a game", lambda g: g["ntl"]), ("our knight releases, the game", lambda g: g["rel"]),
             ("their knight releases, the game", lambda g: g["orel"]), ("their income at turn 100", lambda g: g["oinc100"]),
             ("own towers built, a game", lambda g: g["tbuilt"]), ("our archer releases, a game", lambda g: g["nar"])]
    sel = ("won, share of games", "kills of the enemy queen, share", "won races, share", "lost races, share", "our queen's deaths, share", "game length, turns",
           "opponent's rating", "enemy giants trained, a game", "own towers lost to giants, a game", "own towers built, a game", "own towers at turn 100",
           "own towers at turn 150", "HP to knights, turns 50-99", "HP to knights, turns 100-149", "HP to knights, turns 150-199", "HP to knights, turns 200-249",
           "HP to knights, the game", "HP to enemy towers, the game", "the same, turns 50-99", "the same, turns 100-249", "the same, the game",
           "the final margin, our HP less theirs", "our knight releases, turns 50-99", "our knight releases, turns 100-249", "our knight releases, the game",
           "their knight releases, turns 100-249", "their income at turn 100", "gold mined in the game, ours", "gold mined in the game, theirs",
           "our archer releases, a game")
    meas = [x for x in R.MEASURES + extra if x[0] in sel]
    L.append("  the games with a giant barracks, v23 less v22 (the archers retired, the same day):")
    R.table(L, gb22, gb23, "v22", "v23", meas)
    L.append("  the games with a giant barracks, v23 less the play's (the same commands, another day):")
    R.table(L, [g for g in play if g["hasgb"]], gb23, "play", "v23", meas)
    L.append("  the games without a giant barracks, v23 less v22 (the same commands but for the stand: the hours' field and chance):")
    R.table(L, no22, no23, "v22", "v23", [x for x in R.MEASURES + extra if x[0] in (
        "won, share of games", "kills of the enemy queen, share", "lost races, share", "our queen's deaths, share", "game length, turns", "opponent's rating",
        "a booming opponent (four mines before turn 120), share", "HP to knights, turns 0-24", "HP to knights, turns 25-49", "HP to knights, the game",
        "HP to enemy towers, the game", "the same, the game", "the final margin, our HP less theirs", "our knight releases, the game", "their knight releases, the game")])

    L += ["", "== 4. all games: v22 %d, v23 %d; then v21's four whole placements (%d) against v23" % (len(v22), len(v23), len(whole21))]
    R.table(L, v22, v23, "v22", "v23", R.MEASURES + extra)
    L.append("  against v21's four whole placements:")
    R.table(L, whole21, v23, "v21", "v23", [x for x in R.MEASURES + extra if x[0] in (
        "won, share of games", "kills of the enemy queen, share", "won races, share", "lost races, share", "our queen's deaths, share", "game length, turns",
        "opponent's rating", "enemy giants in the game, share", "an enemy giant barracks in the game, share", "a booming opponent (four mines before turn 120), share",
        "HP to knights, turns 0-24", "HP to knights, turns 25-49", "HP to knights, the game", "HP to enemy towers, the game", "the same, the game",
        "the final margin, our HP less theirs", "own towers lost to giants, a game", "our knight releases, the game", "their knight releases, the game",
        "their income at turn 100", "own towers at turn 100", "own towers at turn 150")])

    L += ["", "== 5. the giants"]
    L.append(X.giant_line("the play (637 games)", play))
    L.append(X.by_lost("the play", play))
    L.append(X.giant_line("v21, the four whole placements", whole21))
    L.append(X.giant_line("v22", v22))
    L.append(X.by_lost("v22", v22))
    L.append(X.giant_line("v23", v23))
    L.append(X.by_lost("v23", v23))
    for label, f in (("one giant", lambda g: g["ngi"] == 1), ("two giants", lambda g: g["ngi"] == 2), ("three or more", lambda g: g["ngi"] >= 3)):
        for name, gs in (("the play", play), ("v22", v22), ("v23", v23)):
            sub = [g for g in gs if g["grel"] and f(g)]
            if sub:
                L.append("    %-12s %-9s %3d games, won %5.1f %%, deaths %2d (%4.1f %%), kills %2d (%4.1f %%); towers lost to giants %.2f a game; our knight releases %.1f; our archer releases %.2f" % (
                    label + ",", name + ":", len(sub), 100 * m(g["won"] for g in sub), sum(g["death"] for g in sub), 100 * m(g["death"] for g in sub),
                    sum(g["kill"] for g in sub), 100 * m(g["kill"] for g in sub), m(g["ntl"] for g in sub), m(g["rel"] for g in sub), m(g["nar"] for g in sub)))
    for name, gs in (("the play", play), ("v22", v22), ("v23", v23)):
        x = [g for g in gs if g["grel"]]
        second = [g["grel"][1] - g["grel"][0] for g in x if len(g["grel"]) > 1]
        L.append("  %s, giants a giant game: one %d (%.0f %%), two %d (%.0f %%), three or more %d (%.0f %%); the giant barracks at turn %s, the first giant's training at %s, "
                 "the second %s turns after the first (%d games); games that reach turn 250: %.0f %%" % (
                     name, sum(1 for g in x if g["ngi"] == 1), 100.0 * sum(1 for g in x if g["ngi"] == 1) / len(x), sum(1 for g in x if g["ngi"] == 2),
                     100.0 * sum(1 for g in x if g["ngi"] == 2) / len(x), sum(1 for g in x if g["ngi"] >= 3), 100.0 * sum(1 for g in x if g["ngi"] >= 3) / len(x),
                     quart(g["gbar"] for g in x), quart(g["grel"][0] for g in x), quart(second), len(second), 100.0 * m(1.0 if g["race"] else 0.0 for g in x)))
    L.append("  the giant users, games with a giant barracks (the play | v22 | v23): won/games, deaths, kills, towers lost to giants a game, giants a game")
    for o in USERS + ("(the others)",):
        def pick(gs):
            return [g for g in gs if g["hasgb"] and ((g["opp"] in USERS) is False if o == "(the others)" else g["opp"] == o)]
        cells = []
        for gs in (play, v22, v23):
            x = pick(gs)
            cells.append("%2d/%2d, %2d, %2d, %.2f, %.2f" % (sum(g["won"] for g in x), len(x), sum(g["death"] for g in x), sum(g["kill"] for g in x),
                                                           m(g["ntl"] for g in x), m(g["ngi"] for g in x)) if x else "-")
        L.append("    %-18s %-30s | %-30s | %s" % (o, cells[0], cells[1], cells[2]))
    others = sorted({g["opp"] for g in v23 if g["hasgb"] and g["opp"] not in USERS}, key=str)
    L.append("  v23's other opponents with a giant barracks: %s" % ", ".join("%s %d" % (o, sum(1 for g in v23 if g["hasgb"] and g["opp"] == o)) for o in others))

    L += ["", "== 6. the enemy towers and the stand"]
    rows_p = proxy_rows()
    for name, gs in (("the play", play), ("v21", whole21), ("v22", v22), ("v23", v23)):
        tw = [g for g in gs if g["td"] > 0]
        L.append("  %s: HP to enemy towers in %d of %d games (%.1f %%), %.0f HP in all (%.2f a game); lost races among them %d, of them lost by less than the towers took %d" % (
            name, len(tw), len(gs), 100.0 * len(tw) / len(gs), sum(g["td"] for g in tw), sum(g["td"] for g in gs) / len(gs), sum(g["race_lost"] for g in tw),
            sum(1 for g in tw if g["race_lost"] and -g["margin"] < g["td"])))
    tds = ["td0", "td25", "td50", "td75", "td100", "td150", "td200"]
    kds = ["kd0", "kd25", "kd50", "kd75", "kd100", "kd150", "kd200"]
    for gid in sorted(s21):
        p23, p21 = rows_p.get((gid, "v23")), rows_p.get((gid, "v21"))
        if p23 and p21:
            L.append("    the proxy on %d: v23 (its record) HP to enemy towers %d, to knights %d, its HP at the end %s; v21 there %d, %d, %s; v21's lines differ on %s turns, the opponent's script off the record from turn %s" % (
                gid, sum(int(p23[k]) for k in tds), sum(int(p23[k]) for k in kds), p23["hpEnd"], sum(int(p21[k]) for k in tds), sum(int(p21[k]) for k in kds),
                p21["hpEnd"], p21["lineDiffs"], p21["diverge"]))
        else:
            L.append("    the proxy has no script of %d (the referee removed a player, or it was not validated)" % gid)
    all23 = [r for (gid, bot), r in rows_p.items() if bot == "v23"]
    all21 = {gid: r for (gid, bot), r in rows_p.items() if bot == "v21"}
    tot23 = sum(sum(int(r[k]) for k in tds) for r in all23)
    tot21 = sum(sum(int(all21[int(r["gid"])][k]) for k in tds) for r in all23 if int(r["gid"]) in all21)
    L.append("  the proxy on v23's %d scripts: HP to enemy towers %d (v23's record) against %d (v21 in its seat); scripts where v21's lines differ from the record: %d" % (
        len(all23), tot23, tot21, sum(1 for r in all21.values() if int(r["lineDiffs"]) > 0)))

    L += ["", "== 7. per upload: games; won, kills, deaths, lost races (shares); at turn 250; lost races within 10 HP; HP to knights; giant barracks games (won); the opponent's rating (mean, median, players)"]
    for name, gs in (("v22", v22), ("v23", v23)):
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
            L.append("     seat 0: %d of %d, seat 1: %d of %d; rated 22 or more: %d games (%d won), 24 or more: %d (%d), below 20: %d (%d); equal scores %d (as player 1 %d); removed players %d; kills %d, deaths %d" % (
                sum(g["won"] for g in x if g["seat"] == 0), sum(1 for g in x if g["seat"] == 0), sum(g["won"] for g in x if g["seat"] == 1),
                sum(1 for g in x if g["seat"] == 1), sum(1 for g in x if g["rating"] >= 22), sum(g["won"] for g in x if g["rating"] >= 22),
                sum(1 for g in x if g["rating"] >= 24), sum(g["won"] for g in x if g["rating"] >= 24), sum(1 for g in x if g["rating"] < 20),
                sum(g["won"] for g in x if g["rating"] < 20), sum(g["tie"] for g in x), sum(g["tie"] for g in x if g["seat"] == 1), sum(g["removed"] for g in x),
                sum(g["kill"] for g in x), sum(g["death"] for g in x)))
            if name == "v23":
                ga = [g for g in x if g["gid"] in s22 and g["gid"] not in s21]
                L.append("     the archers' games %d (%d won), the stand's %d (%d won); with a giant barracks %d (%d won), rating %.2f +- %.2f; without %d (%d won), rating %.2f +- %.2f" % (
                    len(ga), sum(g["won"] for g in ga), sum(1 for g in x if g["gid"] in s21), sum(g["won"] for g in x if g["gid"] in s21),
                    sum(1 for g in x if g["hasgb"]), sum(g["won"] for g in x if g["hasgb"]), *rating([g for g in x if g["hasgb"]], scale),
                    sum(1 for g in x if not g["hasgb"]), sum(g["won"] for g in x if not g["hasgb"]), *rating([g for g in x if not g["hasgb"]], scale)))

    L += ["", "== 8. the races (games that reach turn 250) and their margins"]
    for name, gs in (("the play", play), ("v21", whole21), ("v22", v22), ("v23", v23)):
        r = [g for g in gs if g["race"]]
        close = [g for g in r if abs(g["margin"]) <= 5]
        lost = [g for g in r if not g["won"]]
        L.append("  %s: %d races, %d won (%.1f %%); close (within 5 HP) %d: %d won, %d lost; lost within 2 HP %d; equal scores %d (as player 1 %d, all ranked losses; as player 0 %d); "
                 "standoffs %d (won %d); HP lost to knights %.2f and to towers %.2f, theirs %.2f and %.2f" % (
                     name, len(r), sum(g["won"] for g in r), 100.0 * m(g["won"] for g in r), len(close), sum(g["won"] for g in close), sum(1 - g["won"] for g in close),
                     sum(1 for g in lost if -g["margin"] <= 2), sum(g["tie"] for g in r), sum(g["tie"] for g in r if g["seat"] == 1), sum(g["tie"] for g in r if g["seat"] == 0),
                     sum(g["standoff"] for g in r), sum(g["won"] for g in r if g["standoff"]), m(g["kd0_250"] for g in r), m(g["td"] for g in r),
                     m(g["okd0_250"] for g in r), m(g["otd"] for g in r)))

    L += ["", "== 9. our queen's deaths"]
    for name, gs in (("the play", play), ("v21", whole21), ("v22", v22), ("v23", v23)):
        dd = [g for g in gs if g["death"]]
        L.append("  %s: %d deaths of %d games (%.1f %%): with enemy giants %d (of %d such games), without %d (of %d); a booming opponent %d (of %d); "
                 "before turn 100 %d, on turns 100-149 %d, 150-199 %d, 200-249 %d; with two own towers or fewer standing at the end %d; the opponent's rating %.2f" % (
                     name, len(dd), len(gs), 100.0 * len(dd) / len(gs), sum(1 for g in dd if g["giants"]), sum(1 for g in gs if g["giants"]),
                     sum(1 for g in dd if not g["giants"]), sum(1 for g in gs if not g["giants"]), sum(1 for g in dd if g["boom"]), sum(1 for g in gs if g["boom"]),
                     sum(1 for g in dd if g["turns"] < 100), sum(1 for g in dd if 100 <= g["turns"] < 150), sum(1 for g in dd if 150 <= g["turns"] < 200),
                     sum(1 for g in dd if g["turns"] >= 200), sum(1 for g in dd if A.fnum(g["ts"][-1]["T"]) <= 2), m(g["rating"] for g in dd)))
    dd = [g for g in v23 if g["death"]]
    L.append("  v23's deaths by opponent: %s" % ", ".join("%s %d" % kv for kv in Counter(g["opp"] or "(boss)" for g in dd).most_common()))
    L.append("  v23's deaths: a giant barracks in %d of %d; a giant in %d; the stand's games %d" % (
        sum(1 for g in dd if g["hasgb"]), len(dd), sum(1 for g in dd if g["grel"]), sum(1 for g in dd if g["gid"] in s21)))

    per = {nm: defaultdict(list) for nm in ("v22", "v23")}
    for name, gs in (("v22", v22), ("v23", v23)):
        for g in gs:
            per[name][g["opp"] or "(boss)"].append(g)
    L += ["", "== 10. opponents met 5 times or more by v22 and by v23 (the same day): games, won, lost races, deaths, giant barracks games; the opponent's rating (v22 | v23)"]
    keys = ("won", "race_lost", "death")
    tot = {"v22": [0, 0, 0, 0], "v23": [0, 0, 0, 0]}
    common = []
    for opp in sorted(set(per["v22"]) & set(per["v23"]), key=lambda o: -len(per["v23"][o])):
        a, b = per["v22"][opp], per["v23"][opp]
        if len(a) >= 5 and len(b) >= 5:
            common.append(opp)
            L.append("    %-18s %2d games, %2d won, %2d lost races, %2d deaths, giant barracks %2d, rated %.2f | %2d games, %2d won, %2d lost races, %2d deaths, giant barracks %2d, rated %.2f" % (
                opp, len(a), sum(g["won"] for g in a), sum(g["race_lost"] for g in a), sum(g["death"] for g in a), sum(g["hasgb"] for g in a), m(g["rating"] for g in a),
                len(b), sum(g["won"] for g in b), sum(g["race_lost"] for g in b), sum(g["death"] for g in b), sum(g["hasgb"] for g in b), m(g["rating"] for g in b)))
            for k, x in (("v22", a), ("v23", b)):
                tot[k][0] += len(x)
                for i, key in enumerate(keys):
                    tot[k][i + 1] += sum(g[key] for g in x)
    if common:
        L.append("    together: v22 %d games, %.1f %% won, %.1f %% lost races, %.1f %% deaths | v23 %d games, %.1f %% won, %.1f %% lost races, %.1f %% deaths" % (
            tot["v22"][0], 100.0 * tot["v22"][1] / tot["v22"][0], 100.0 * tot["v22"][2] / tot["v22"][0], 100.0 * tot["v22"][3] / tot["v22"][0],
            tot["v23"][0], 100.0 * tot["v23"][1] / tot["v23"][0], 100.0 * tot["v23"][2] / tot["v23"][0], 100.0 * tot["v23"][3] / tot["v23"][0]))
        for label, f in (("games with a giant barracks", lambda g: g["hasgb"]), ("games without one", lambda g: not g["hasgb"])):
            exp, won, cnt = 0.0, 0.0, 0
            for opp in common:
                a, b = [g for g in per["v22"][opp] if f(g)], [g for g in per["v23"][opp] if f(g)]
                if a and b:
                    exp += len(b) * m(g["won"] for g in a)
                    won += sum(g["won"] for g in b)
                    cnt += len(b)
            L.append("    %s against these opponents (both sets have such games): v23 won %d of %d, v22's rates at v23's mix expect %.1f" % (label, won, cnt, exp))

    L += ["", "== 11. v23: opponents met 6 times or more, and the Gold boss (no pseudo)"]
    for opp, sub in sorted(per["v23"].items(), key=lambda kv: -len(kv[1])):
        if len(sub) >= 6 or opp == "(boss)":
            L.append("  %-18s %2d games, won %2d, lost races %2d, deaths %2d, rating %.2f; dealt %.1f, taken %.1f; a giant barracks in %d (won %d), giants %.2f a game, towers lost to them %.2f" % (
                opp, len(sub), sum(g["won"] for g in sub), sum(g["race_lost"] for g in sub), sum(g["death"] for g in sub), m(g["rating"] for g in sub),
                m(g["okd0_250"] for g in sub), m(g["kd0_250"] for g in sub), sum(g["hasgb"] for g in sub), sum(g["won"] for g in sub if g["hasgb"]),
                m(g["ngi"] for g in sub), m(g["ntl"] for g in sub)))
    b = per["v23"].get("(boss)", [])
    if b:
        L.append("  the boss: %d games, %d won (as player 0 %d of %d, as player 1 %d of %d); %d at turn 250; our HP lost to knights %.1f and to towers %.1f, its %.1f and %.1f; rated %.2f-%.2f" % (
            len(b), sum(g["won"] for g in b), sum(g["won"] for g in b if g["seat"] == 0), sum(1 for g in b if g["seat"] == 0),
            sum(g["won"] for g in b if g["seat"] == 1), sum(1 for g in b if g["seat"] == 1), sum(1 for g in b if g["turns"] >= 250),
            m(g["kd0_250"] for g in b), m(g["td"] for g in b), m(g["okd0_250"] for g in b), m(g["otd"] for g in b),
            min(g["rating"] for g in b), max(g["rating"] for g in b)))
        for g in b:
            L.append("    boss game %d upload %d seat %d: scores %s, %s, %d turns, rating %.2f%s" % (
                g["gid"], g["upload"], g["seat"], g["scores"], "won" if g["won"] else "lost", g["turns"], g["rating"], ", our queen died" if g["death"] else ""))

    L += ["", "== 12. v23's games with equal scores (CG's ranks; docs/rules/inferred.md) and with a removed player"]
    for g in v23:
        if g["tie"] or g["removed"]:
            L.append("  v23 %d upload %d seat %d vs %s: scores %s, ranks %s, %s, %d turns" % (
                g["gid"], g["upload"], g["seat"], g["opp"], g["scores"], g["ranks"], "won" if g["won"] else "lost", g["turns"]))

    L += ["", "== 13. by the opponent's rating (the rating at the fetch): games, won (v21's four whole placements | v22 | v23)"]
    for lo, hi in A.BANDS:
        cells = []
        for gs in (whole21, v22, v23):
            sub = [g for g in gs if g["rating"] is not None and lo <= g["rating"] < hi]
            cells.append("%3d games, %5.1f %% won (%3d), deaths %2d, lost races %2d" % (
                len(sub), 100.0 * m(g["won"] for g in sub) if sub else float("nan"), sum(g["won"] for g in sub), sum(g["death"] for g in sub), sum(g["race_lost"] for g in sub)))
        L.append("  %-10s %s | %s | %s" % ("below %d:" % hi if lo < 0 else "%d and up:" % lo if hi > 90 else "%d-%d:" % (lo, hi), cells[0], cells[1], cells[2]))
    for name, gs in (("v21", whole21), ("v22", v22), ("v23", v23)):
        L.append("  %s: %d games, %d won (%.1f %%), %d deaths, %d lost races, %d kills; the opponents' mean rating %.2f; at 22 or more %.0f %% of the games, at 24 or more %.0f %%" % (
            name, len(gs), sum(g["won"] for g in gs), 100.0 * m(g["won"] for g in gs), sum(g["death"] for g in gs), sum(g["race_lost"] for g in gs), sum(g["kill"] for g in gs),
            m(g["rating"] for g in gs), 100.0 * m(1.0 if g["rating"] >= 22 else 0.0 for g in gs), 100.0 * m(1.0 if g["rating"] >= 24 else 0.0 for g in gs)))
    rated = [g for g in v23 if g["rating"] is not None]
    L.append("  expected wins from v23's field (%d games, %d won): at v21's performance %.2f: %.1f; at the play's rating %.2f: %.1f; at v22's %.2f: %.1f; at v23's %.2f: %.1f" % (
        len(rated), sum(g["won"] for g in rated), lab["v21"]["performance"], sum(1 / (1 + math.exp(-(lab["v21"]["performance"] - g["rating"]) / scale)) for g in rated),
        rp, sum(1 / (1 + math.exp(-(rp - g["rating"]) / scale)) for g in rated),
        lab["v22"]["performance"], sum(1 / (1 + math.exp(-(lab["v22"]["performance"] - g["rating"]) / scale)) for g in rated),
        lab["v23"]["performance"], sum(1 / (1 + math.exp(-(lab["v23"]["performance"] - g["rating"]) / scale)) for g in rated)))

    L += ["", "== 14. v23's opponents: games with each (the first fourteen), distinct players by upload"]
    cnt = Counter(g["opp"] or "(boss)" for g in v23)
    L.append("  %s; together %d of %d games; distinct players %d" % (", ".join("%s %d" % kv for kv in cnt.most_common(14)), sum(c for _, c in cnt.most_common(14)), len(v23), len(cnt)))
    for name, gs in (("v22", v22), ("v23", v23)):
        pu = defaultdict(set)
        for g in gs:
            pu[g["upload"]].add(g["opp"])
        L.append("  %s, distinct players by upload: %s; in all %d" % (name, ", ".join("%d: %d" % (u, len(x)) for u, x in sorted(pu.items())), len(set(g["opp"] for g in gs))))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
