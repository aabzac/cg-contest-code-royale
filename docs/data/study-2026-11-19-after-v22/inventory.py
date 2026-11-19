"""Where v22's play loses in Gold: the losses of the play's 696 games by class, by opponent, by phase and by margin.

Usage (from the repository root of the worktree, the probes under replays/study as the rounds' arena.sh left them):
  python -B -I docs/data/study-2026-11-19-after-v22/inventory.py OUT.txt

The play and the definitions: play.py. Classes (exclusive, in this order): a giant barracks of the opponent (v22's games
alone); no giant barracks and a booming opponent (four mines before turn 120); neither. A race reaches turn 250; a lost
race is lost with our queen alive; a standoff is a race where each queen loses 5 HP or less to knights; a tie as player 1
is an equal score CG ranks for player 0 (a loss of ours).
"""
import importlib.util
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("v22_play", os.path.join(HERE, "play.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
Lz, A, C, AR = P.Lz, P.A, P.C, P.AR
m = P.m

PH = ["0-24", "25-49", "50-99", "100-149", "150-199", "200-249"]


def cls(g):
    if g["hasgb"]:
        return "a giant barracks (v22's games)"
    if g["boom"]:
        return "no giant barracks, a booming opponent"
    return "neither"


def fmt(xs):
    return " ".join("%5.2f" % x for x in xs)


def avgp(gs, key):
    return [sum(g[key][i] for g in gs) / len(gs) for i in range(len(PH))] if gs else [float("nan")] * len(PH)


def main():
    out = sys.argv[1]
    p = P.play()
    report = C.compare(C.load("docs/data/arena-uploads.json"), "v22", "v21")["leagues"]["gold"]
    scale = report["scale"]
    L = ["Where v22's play loses in Gold (docs/data/study-2026-11-19-after-v22/inventory.py): %d games (%s)." % (
        len(p), ", ".join("%s %d" % kv for kv in sorted(Counter(g["ver"] for g in p).items())))]
    L += ["", "== 1. the results"]
    L.append(Lz.summary("the play", p))
    for v in ("v22", "v21", "v20"):
        L.append(Lz.summary("  of them %s's" % v, [g for g in p if g["ver"] == v]))
    lost = [g for g in p if not g["won"]]
    races = [g for g in p if g["race"]]
    L.append("  %d losses = %d deaths + %d lost races; races %d, won %d (%.1f %%); lost races' margins: 0 as player 1 %d, 1-2 HP %d, 3-5 %d, 6-10 %d, "
             "11-20 %d, more %d" % (len(lost), sum(g["death"] for g in p), sum(g["race_lost"] for g in p), len(races), sum(g["won"] for g in races),
                                    100 * m(g["won"] for g in races), sum(1 for g in p if g["race_lost"] and g["margin"] == 0),
                                    sum(1 for g in p if g["race_lost"] and 1 <= -g["margin"] <= 2), sum(1 for g in p if g["race_lost"] and 3 <= -g["margin"] <= 5),
                                    sum(1 for g in p if g["race_lost"] and 6 <= -g["margin"] <= 10), sum(1 for g in p if g["race_lost"] and 11 <= -g["margin"] <= 20),
                                    sum(1 for g in p if g["race_lost"] and -g["margin"] > 20)))
    L.append("  lost games that ended before turn 250 with our queen alive (the opponent's queen dead is a win; this is a removal or a timeout): %d" % (
        sum(1 for g in p if not g["won"] and not g["race"] and not g["death"])))

    L += ["", "== 2. by class (exclusive)"]
    for c in ("a giant barracks (v22's games)", "no giant barracks, a booming opponent", "neither"):
        gs = [g for g in p if cls(g) == c]
        r, se = AR.rating(gs, scale)
        L.append(Lz.summary(c, gs) + "; class rating %.2f +- %.2f" % (r, se))
        L.append("    HP to knights by phase (%s): ours %s | theirs %s; to towers ours %.2f, theirs %.2f; releases ours %.1f, theirs %.1f; income at 100 ours %.1f, theirs %.1f" % (
            " ".join(PH), fmt(avgp(gs, "kdp")), fmt(avgp(gs, "okdp")), m(g["td"] for g in gs), m(g["otd"] for g in gs), m(g["rel"] for g in gs),
            m(g["orel"] for g in gs), m(g["inc100"] for g in gs), m(g["oinc100"] for g in gs)))
    L.append("  losses by class: %s" % ", ".join("%s %d (deaths %d, lost races %d)" % (
        c, sum(1 for g in p if cls(g) == c and not g["won"]), sum(g["death"] for g in p if cls(g) == c), sum(g["race_lost"] for g in p if cls(g) == c))
        for c in ("a giant barracks (v22's games)", "no giant barracks, a booming opponent", "neither")))

    L += ["", "== 3. the lost races and the won races: HP by phase (ours | theirs) and the final margin"]
    for name, gs in (("lost races", [g for g in p if g["race_lost"]]), ("won races", [g for g in p if g["race"] and g["won"]]),
                     ("lost races within 5 HP", [g for g in p if g["race_lost"] and -g["margin"] <= 5]),
                     ("lost races by more than 5 HP", [g for g in p if g["race_lost"] and -g["margin"] > 5]),
                     ("standoffs lost", [g for g in p if g["race_lost"] and g["standoff"]]),
                     ("standoffs won", [g for g in p if g["race"] and g["won"] and g["standoff"]])):
        if gs:
            L.append("  %-30s %3d games: ours %s (sum %.1f) | theirs %s (sum %.1f); towers ours %.2f theirs %.2f; our releases %.1f, theirs %.1f; rating %.2f" % (
                name, len(gs), fmt(avgp(gs, "kdp")), m(sum(g["kdp"]) for g in gs), fmt(avgp(gs, "okdp")), m(sum(g["okdp"]) for g in gs),
                m(g["td"] for g in gs), m(g["otd"] for g in gs), m(g["rel"] for g in gs), m(g["orel"] for g in gs), m(g["rating"] for g in gs)))

    L += ["", "== 4. deaths by turn and class"]
    d = [g for g in p if g["death"]]
    L.append("  %d deaths: before turn 100 %d, 100-149 %d, 150-199 %d, 200-249 %d; with a giant barracks %d, booming %d, neither %d; with two own towers or fewer at the end %d" % (
        len(d), sum(1 for g in d if g["turns"] < 100), sum(1 for g in d if 100 <= g["turns"] < 150), sum(1 for g in d if 150 <= g["turns"] < 200),
        sum(1 for g in d if g["turns"] >= 200), sum(1 for g in d if g["hasgb"]), sum(1 for g in d if not g["hasgb"] and g["boom"]),
        sum(1 for g in d if not g["hasgb"] and not g["boom"]), sum(1 for g in d if A.fnum(g["ts"][-1]["T"]) <= 2)))

    L += ["", "== 5. by opponent (met 8 times or more): games, won, deaths, lost races (within 5 HP), ties as player 1, a giant barracks; rating"]
    per = defaultdict(list)
    for g in p:
        per[g["opp"] or "(boss)"].append(g)
    rows = sorted(per.items(), key=lambda kv: -sum(1 - g["won"] for g in kv[1]))
    for o, gs in rows:
        if len(gs) >= 8:
            L.append("  %-20s %3d games, won %3d (%5.1f %%), deaths %2d, lost races %2d (%2d), ties as P1 %d, giant barracks %2d; rated %.2f; by version %s" % (
                o, len(gs), sum(g["won"] for g in gs), 100 * m(g["won"] for g in gs), sum(g["death"] for g in gs), sum(g["race_lost"] for g in gs),
                sum(1 for g in gs if g["race_lost"] and -g["margin"] <= 5), sum(g["tie1"] for g in gs), sum(g["hasgb"] for g in gs), m(g["rating"] for g in gs),
                dict(Counter(g["ver"] for g in gs))))
    rest = [g for o, gs in per.items() if len(gs) < 8 for g in gs]
    L.append("  %-20s %3d games against %d players, won %3d (%5.1f %%), deaths %2d, lost races %2d; rated %.2f" % (
        "(met fewer than 8)", len(rest), len(set(g["opp"] for g in rest)), sum(g["won"] for g in rest), 100 * m(g["won"] for g in rest),
        sum(g["death"] for g in rest), sum(g["race_lost"] for g in rest), m(g["rating"] for g in rest)))

    L += ["", "== 6. by the opponent's rating"]
    for lo, hi in A.BANDS:
        gs = [g for g in p if g["rating"] is not None and lo <= g["rating"] < hi]
        if gs:
            L.append(Lz.summary("rated %s" % ("below %d" % hi if lo < 0 else "%d and up" % lo if hi > 90 else "%d-%d" % (lo, hi)), gs))

    L += ["", "== 7. the opponents' style in the losses (the study's style line)"]
    for name, f in (("lost races", lambda g: g["race_lost"]), ("deaths", lambda g: g["death"]), ("wins", lambda g: g["won"])):
        L.append(Lz.style(name, [g for g in p if f(g)]))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
