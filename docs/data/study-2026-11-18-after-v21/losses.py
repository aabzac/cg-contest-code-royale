"""Where v21 loses in Gold: its 371 games of 2026-11-18 and v20's 295 of 2026-11-17, from the study probe's files and
the games manifests (the loader of docs/data/exp-2026-11-18-rush-towers/arena.py and the probes of its arena.sh).

Usage (from the repository root of the worktree, the probes under replays/study as arena.sh leaves them):
  python -B -I docs/data/study-2026-11-18-after-v21/losses.py OUT.txt

The play: v21 is v20 with the rule of the early barracks, which acted in 8 of v21's 371 games and would have changed
29 of v20's 295 (the experiment's arena.txt, section 4). "The play's games" are v21's 371 and the 266 of v20 the rule
would not change: 637 games of one play against the Gold field of two days.

Definitions (arena.py's and the earlier studies', and):
- a race: a game that reaches turn 250; its margin: our final HP less theirs; an equal score: margin 0.
- a standoff: a race where each queen lost 5 HP or less to knights in the whole game.
- a booming opponent: four mines or more at some turn before turn 120; enemy giants: a giant wave of the opponent.
- the opponent's style, a game: its knight releases (barracks trainings), its towers and mines at turn 100, its
  income at turn 100, the turn of its first knight barracks and of its first giants.
- our towers lost: the probe's "lost TOWER" events by cause (giant, melt).
"""
import importlib.util
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("rush_towers_arena", os.path.join(HERE, "..", "exp-2026-11-18-rush-towers", "arena.py"))
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
A = R.A

PH = [(0, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 250)]


def m(xs):
    return A.mean(list(xs))


def fmt(xs):
    return " ".join("%5.2f" % x for x in xs)


def avgp(gs, key):
    return [sum(g[key][i] for g in gs) / len(gs) for i in range(len(PH))] if gs else [float("nan")] * len(PH)


def enrich(gs):
    for g in gs:
        ts, op = g["ts"], g["op"]
        g["race"] = g["turns"] >= 250
        g["kd"] = sum(g["kdp"])
        g["okd"] = sum(g["okdp"])
        g["standoff"] = 1.0 if g["race"] and g["kd"] <= 5 and g["okd"] <= 5 else 0.0
        g["oT100"] = A.fnum(op[100]["T"]) if len(op) > 100 else None
        g["oT50"] = A.fnum(op[50]["T"]) if len(op) > 50 else None
        g["oM100"] = A.fnum(op[100]["M"]) if len(op) > 100 else None
        g["oB100"] = A.fnum(op[100]["B"]) if len(op) > 100 else None
        g["orel"] = g["orel0_250"]
        g["rel"] = g["rel0_250"]
        g["tie1"] = 1.0 if g["tie"] and g["seat"] == 1 and not g["removed"] else 0.0
        g["tie0"] = 1.0 if g["tie"] and g["seat"] == 0 and not g["removed"] else 0.0
        g["death_turn"] = g["turns"] if g["death"] else None
        g["maxT"] = max(A.fnum(r["T"]) for r in ts)
    return gs


def summary(name, gs):
    if not gs:
        return "  %-34s no games" % name
    n = len(gs)
    return ("  %-34s %3d games, won %3d (%5.1f %%); deaths %2d (%4.1f %%), lost races %2d (%4.1f %%; within 5 HP %2d, within 2 %2d, equal as player 1 %2d); "
            "kills %2d; rating %.2f" % (
                name, n, sum(g["won"] for g in gs), 100 * m(g["won"] for g in gs), sum(g["death"] for g in gs), 100 * m(g["death"] for g in gs),
                sum(g["race_lost"] for g in gs), 100 * m(g["race_lost"] for g in gs),
                sum(1 for g in gs if g["race_lost"] and -g["margin"] <= 5), sum(1 for g in gs if g["race_lost"] and -g["margin"] <= 2),
                sum(g["tie1"] for g in gs), sum(g["kill"] for g in gs), m(g["rating"] for g in gs)))


def style(name, gs):
    if not gs:
        return "  %-34s no games" % name
    return ("  %-34s %3d games: giants in %4.1f %%, booming %4.1f %%; their knight releases %.1f (ours %.1f); their towers at turn 50 %.2f, 100 %.2f; mines at 100 %.2f; "
            "income at 100 %.1f (ours %.1f); their first knight barracks at turn %.1f; our towers at 100 %.2f, 150 %.2f; lost to giants %.2f, melted %.2f; "
            "HP to knights ours %s | theirs %s; to towers ours %.2f theirs %.2f" % (
                name, len(gs), 100 * m(g["giants"] for g in gs), 100 * m(g["boom"] for g in gs), m(g["orel"] for g in gs), m(g["rel"] for g in gs),
                m(g["oT50"] for g in gs), m(g["oT100"] for g in gs), m(g["oM100"] for g in gs), m(g["oinc100"] for g in gs), m(g["inc100"] for g in gs),
                m(g["obar"] for g in gs), m(g["T100"] for g in gs), m(g["T150"] for g in gs), m(g["towers_giant"] for g in gs), m(g["towers_melt"] for g in gs),
                fmt(avgp(gs, "kdp")), fmt(avgp(gs, "okdp")), m(g["td"] for g in gs), m(g["otd"] for g in gs)))


def main():
    out = sys.argv[1]
    v20 = enrich(R.load("v20"))
    v21 = enrich(R.load("v21"))
    changed, _ = R.changed_for_v20()
    play = v21 + [g for g in v20 if g["gid"] not in changed]
    L = ["Where v21 loses in Gold (docs/data/study-2026-11-18-after-v21/losses.py): v21 %d games, v20 %d, the play's games %d "
         "(v21's and the %d of v20 the rule of the early barracks would not change)." % (len(v21), len(v20), len(play), len(play) - len(v21))]

    L += ["", "== 1. the results"]
    L.append(summary("v21, all five uploads", v21))
    L.append(summary("v21, the four whole placements", [g for g in v21 if g["upload"] > 1]))
    L.append(summary("v20", v20))
    L.append(summary("the play's games", play))
    for name, gs in (("v21", v21), ("the play", play)):
        races = [g for g in gs if g["race"]]
        lost = [g for g in gs if not g["won"]]
        L.append("  %s: %d losses = %d deaths + %d lost races; races %d, won %d (%.1f %%); the lost races' margins: 0 (equal, player 1) %d, 1-2 HP %d, 3-5 %d, 6-10 %d, 11-20 %d, more %d; "
                 "the won races' margins: 0 (equal, player 0) %d, 1-2 %d, 3-5 %d, 6-10 %d, more %d" % (
                     name, len(lost), sum(g["death"] for g in gs), sum(g["race_lost"] for g in gs), len(races), sum(g["won"] for g in races), 100 * m(g["won"] for g in races),
                     sum(1 for g in gs if g["race_lost"] and g["margin"] == 0), sum(1 for g in gs if g["race_lost"] and 1 <= -g["margin"] <= 2),
                     sum(1 for g in gs if g["race_lost"] and 3 <= -g["margin"] <= 5), sum(1 for g in gs if g["race_lost"] and 6 <= -g["margin"] <= 10),
                     sum(1 for g in gs if g["race_lost"] and 11 <= -g["margin"] <= 20), sum(1 for g in gs if g["race_lost"] and -g["margin"] > 20),
                     sum(1 for g in races if g["won"] and g["margin"] == 0), sum(1 for g in races if g["won"] and 1 <= g["margin"] <= 2),
                     sum(1 for g in races if g["won"] and 3 <= g["margin"] <= 5), sum(1 for g in races if g["won"] and 6 <= g["margin"] <= 10),
                     sum(1 for g in races if g["won"] and g["margin"] > 10)))

    L += ["", "== 2. the play's games by class (classes overlap)"]
    classes = [
        ("enemy giants in the game", lambda g: g["giants"]),
        ("no enemy giants", lambda g: not g["giants"]),
        ("a booming opponent", lambda g: g["boom"]),
        ("not booming", lambda g: not g["boom"]),
        ("giants and booming", lambda g: g["giants"] and g["boom"]),
        ("booming, no giants", lambda g: g["boom"] and not g["giants"]),
        ("giants, not booming", lambda g: g["giants"] and not g["boom"]),
        ("neither", lambda g: not g["giants"] and not g["boom"]),
        ("a standoff (5 HP or less each)", lambda g: g["standoff"]),
        ("their first knight barracks 0-5", lambda g: g["early"]),
        ("three own towers or fewer at 100", lambda g: g["T100"] is not None and g["T100"] <= 3),
        ("four own towers or more at 100", lambda g: g["T100"] is not None and g["T100"] >= 4),
        ("towers lost to giants: 3 or more", lambda g: g["towers_giant"] >= 3),
        ("towers lost to giants: 1-2", lambda g: 1 <= g["towers_giant"] <= 2),
        ("their releases 16 or more", lambda g: g["orel"] >= 16),
        ("their releases 10-15", lambda g: 10 <= g["orel"] < 16),
        ("their releases below 10", lambda g: g["orel"] < 10),
        ("as player 0", lambda g: g["seat"] == 0),
        ("as player 1", lambda g: g["seat"] == 1),
    ]
    for name, f in classes:
        L.append(summary(name, [g for g in play if f(g)]))
    L += ["", "   the same classes, the style and the HP by phase (turns 0-24, 25-49, 50-99, 100-149, 150-199, 200-249)"]
    for name, f in classes[:10]:
        L.append(style(name, [g for g in play if f(g)]))

    L += ["", "== 3. the play's games by opponent (met 8 times or more over the two days; the boss has no pseudo)"]
    by = defaultdict(list)
    for g in play:
        by[g["opp"] or "(boss)"].append(g)
    big = sorted((k for k in by if len(by[k]) >= 8), key=lambda k: -len(by[k]))
    for k in big:
        L.append(summary(k, by[k]))
    L.append(summary("the other opponents", [g for g in play if len(by[g["opp"] or "(boss)"]) < 8]))
    L.append("")
    for k in big:
        L.append(style(k, by[k]))
    L.append(style("the other opponents", [g for g in play if len(by[g["opp"] or "(boss)"]) < 8]))
    L += ["", "   the same by version (won/games): " + "; ".join(
        "%s v20 %d/%d v21 %d/%d" % (k, sum(g["won"] for g in v20 if (g["opp"] or "(boss)") == k), sum(1 for g in v20 if (g["opp"] or "(boss)") == k),
                                    sum(g["won"] for g in v21 if (g["opp"] or "(boss)") == k), sum(1 for g in v21 if (g["opp"] or "(boss)") == k)) for k in big)]
    L += ["", "   the share of the play's losses: " + "; ".join("%s %d of %d" % (k, sum(1 for g in by[k] if not g["won"]), sum(1 for g in play if not g["won"])) for k in big)]

    L += ["", "== 4. our queen's deaths in the play's games"]
    dead = [g for g in play if g["death"]]
    L.append("  %d deaths of %d games (%.1f %%); by opponent: %s" % (len(dead), len(play), 100.0 * len(dead) / len(play),
                                                                   ", ".join("%s %d" % kv for kv in Counter(g["opp"] or "(boss)" for g in dead).most_common())))
    L.append("  the turn of the death: before 100 %d, 100-149 %d, 150-199 %d, 200-249 %d; median %.0f" % (
        sum(1 for g in dead if g["turns"] < 100), sum(1 for g in dead if 100 <= g["turns"] < 150), sum(1 for g in dead if 150 <= g["turns"] < 200),
        sum(1 for g in dead if g["turns"] >= 200), sorted(g["turns"] for g in dead)[len(dead) // 2]))
    for name, f in (("deaths with enemy giants", lambda g: g["giants"]), ("deaths without", lambda g: not g["giants"])):
        gs = [g for g in dead if f(g)]
        L.append(style(name, gs))
    alive = [g for g in play if not g["death"]]
    L.append(style("the games she lives", alive))
    L.append("  our towers standing at the death (the last state): " + ", ".join("%d: %d" % kv for kv in sorted(Counter(int(A.fnum(g["ts"][-1]["T"])) for g in dead).items())))
    L.append("  the most own towers that ever stood in those games: " + ", ".join("%d: %d" % kv for kv in sorted(Counter(int(g["maxT"]) for g in dead).items())))
    L.append("  towers lost to giants in the games of the deaths: " + ", ".join("%d: %d" % kv for kv in sorted(Counter(int(g["towers_giant"]) for g in dead).items())))
    L.append("  the last 30 turns before the death: HP lost to knights %.1f, to towers %.1f; her commands: %s; own towers covering her (mean) %.2f; enemy knights within 500 %.1f" % (
        m(sum(A.fnum(r["kd"]) for r in g["ts"][-30:]) for g in dead), m(sum(A.fnum(r["td"]) for r in g["ts"][-30:]) for g in dead),
        ", ".join("%s %.0f %%" % (k, 100.0 * v / sum(len(g["ts"][-30:]) for g in dead)) for k, v in Counter(r["cmd"] + ("-" + r["what"] if r["cmd"] == "B" else "") for g in dead for r in g["ts"][-30:]).most_common(6)),
        m(A.fnum(r["towersCov"]) for g in dead for r in g["ts"][-30:]), m(A.fnum(r["k500"]) for g in dead for r in g["ts"][-30:])))
    L.append("  one line a death (gid, opponent, upload, turn; own towers at 100 / 150 / the end; lost to giants / melted; their releases; giants; HP to knights by phase):")
    for g in sorted(dead, key=lambda g: (g["opp"] or "", g["gid"])):
        L.append("    %d %-16s v%s turn %3d; T %s / %s / %d; giant %d melt %d; releases %2d; giants %d; %s" % (
            g["gid"], g["opp"] or "(boss)", "21" if g in v21 else "20", g["turns"], g["T100"] if g["T100"] is not None else "-", g["T150"] if g["T150"] is not None else "-",
            int(A.fnum(g["ts"][-1]["T"])), g["towers_giant"], g["towers_melt"], g["orel"], g["giants"], fmt(g["kdp"])))

    L += ["", "== 5. the standoffs and the equal scores in the play's games"]
    st = [g for g in play if g["standoff"]]
    L.append(summary("standoffs", st))
    L.append("  by seat: as player 0 %d won of %d, as player 1 %d won of %d; equal scores %d (player 0 %d, player 1 %d); by opponent: %s" % (
        sum(g["won"] for g in st if g["seat"] == 0), sum(1 for g in st if g["seat"] == 0), sum(g["won"] for g in st if g["seat"] == 1), sum(1 for g in st if g["seat"] == 1),
        sum(g["tie"] for g in st), sum(g["tie0"] for g in st), sum(g["tie1"] for g in st), ", ".join("%s %d" % kv for kv in Counter(g["opp"] or "(boss)" for g in st).most_common(8))))
    L.append("  the standoffs' margins (ours less theirs): " + ", ".join("%+d: %d" % kv for kv in sorted(Counter(int(g["margin"]) for g in st).items())))
    L.append(style("standoffs", st))
    ties = [g for g in play if g["tie"] and not g["removed"]]
    L.append("  all equal scores: %d (player 0 %d, player 1 %d); standoffs among them %d; by opponent: %s" % (
        len(ties), sum(g["tie0"] for g in ties), sum(g["tie1"] for g in ties), sum(g["standoff"] for g in ties), ", ".join("%s %d" % kv for kv in Counter(g["opp"] or "(boss)" for g in ties).most_common())))
    for g in sorted(st, key=lambda g: (g["opp"] or "", g["gid"]))[:80]:
        L.append("    %d %-14s seat %d %s scores %s; HP to knights ours %.0f theirs %.0f, to towers %.0f / %.0f; our releases %d, theirs %d; their towers at 100 %s; ours %s" % (
            g["gid"], g["opp"] or "(boss)", g["seat"], "won " if g["won"] else "lost", g["scores"], g["kd"], g["okd"], g["td"], g["otd"], g["rel"], g["orel"], g["oT100"], g["T100"]))

    L += ["", "== 6. the lost races of the play: where the margin goes (HP to knights by phase, ours | theirs)"]
    for name, f in (("lost by 1-5 HP (and the equal scores)", lambda g: -g["margin"] <= 5), ("lost by 6-15", lambda g: 6 <= -g["margin"] <= 15), ("lost by more", lambda g: -g["margin"] > 15)):
        gs = [g for g in play if g["race_lost"] and f(g)]
        L.append("  %-38s %3d games: ours %s (sum %.2f, towers %.2f) | theirs %s (sum %.2f, towers %.2f); their releases %.1f, ours %.1f; giants in %.0f %%; standoffs %d" % (
            name, len(gs), fmt(avgp(gs, "kdp")), m(g["kd"] for g in gs), m(g["td"] for g in gs), fmt(avgp(gs, "okdp")), m(g["okd"] for g in gs), m(g["otd"] for g in gs),
            m(g["orel"] for g in gs), m(g["rel"] for g in gs), 100 * m(g["giants"] for g in gs), sum(g["standoff"] for g in gs)))
    wonr = [g for g in play if g["race_won"]]
    L.append("  %-38s %3d games: ours %s (sum %.2f) | theirs %s (sum %.2f)" % ("the won races", len(wonr), fmt(avgp(wonr, "kdp")), m(g["kd"] for g in wonr), fmt(avgp(wonr, "okdp")), m(g["okd"] for g in wonr)))
    L.append("  the lost races by opponent: " + ", ".join("%s %d" % kv for kv in Counter(g["opp"] or "(boss)" for g in play if g["race_lost"]).most_common(12)))

    L += ["", "== 7. HP to enemy towers in the play's games"]
    tw = [g for g in play if g["td"] > 0]
    L.append("  %d games, %.0f HP in all; results: won %d, deaths %d, lost races %d (lost by less than the towers took %d)" % (
        len(tw), sum(g["td"] for g in tw), sum(g["won"] for g in tw), sum(g["death"] for g in tw), sum(g["race_lost"] for g in tw),
        sum(1 for g in tw if g["race_lost"] and -g["margin"] <= g["td"])))
    for g in sorted(tw, key=lambda g: -g["td"]):
        hit = [r for r in g["ts"] if A.fnum(r["td"]) > 0]
        L.append("    %d %-14s %s margin %+d; towers took %2.0f HP on %2d turns (%d-%d); her commands then: %s; touching: %s" % (
            g["gid"], g["opp"] or "(boss)", "won " if g["won"] else ("died" if g["death"] else "lost"), g["margin"], g["td"], len(hit), int(hit[0]["t"]), int(hit[-1]["t"]),
            ", ".join("%s %d" % kv for kv in Counter(r["cmd"] + ("-" + r["what"] if r["cmd"] == "B" else "") for r in hit).most_common(3)),
            ", ".join("%s %d" % kv for kv in Counter(r["touchKind"] for r in hit).most_common(3))))

    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("wrote", out, len(L), "lines")


if __name__ == "__main__":
    main()
