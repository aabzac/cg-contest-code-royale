"""What our gold buys: the enemy queen's HP lost to knights per knight release of ours, by phase and class, without the
overlap of waves.csv's 35-turn windows (the phase's HP over the phase's releases, the releases counted from 10 turns
before the phase so that their knights are on the board in it); and the races' margins against the HP that a few more
knight releases could move.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/economy/value.py OUT.txt

The play's 696 games (play.py's fields: okdp, the enemy queen's HP to knights by the phases 0-24, 25-49, 50-99,
100-149, 150-199, 200-249; wv, our wave rows). The ratio is a mean over the play, not a marginal effect: the knights of
a further release meet the same towers and are an inference.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.dirname(os.path.dirname(HERE))
_s = importlib.util.spec_from_file_location("v22_play", os.path.join(STUDY, "play.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)

PH = [(0, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 250)]


def cls(g):
    return "giant barracks" if g["hasgb"] else "booming" if g["boom"] else "neither"


def main():
    out = sys.argv[1]
    gs = P.play()
    L = ["What our gold buys (docs/data/study-2026-11-19-after-v22/agents/economy/value.py): the play's %d games." % len(gs)]
    L += ["", "== 1. the enemy queen's HP to knights per release of ours (releases from 10 turns before the phase to 10 before its end), by phase"]
    for c in ("all", "booming", "giant barracks", "neither"):
        parts = []
        for k, (a, b) in enumerate(PH):
            hp, rel = 0.0, 0.0
            for g in gs:
                if c != "all" and cls(g) != c:
                    continue
                if len(g["ts"]) <= a:
                    continue
                hp += g["okdp"][k]
                rel += sum(int(w["barracks"]) for w in g["wv"] if w["type"] == "K" and a - 10 <= int(w["t"]) < b - 10)
            parts.append("%d-%d %.2f (%d releases)" % (a, b - 1, hp / rel if rel else float("nan"), rel))
        L.append("  %-15s %s" % (c, "; ".join(parts)))
    L += ["", "== 2. the races: margins (our final HP less theirs) of the lost ones, and the won ones within a few HP"]
    races = [g for g in gs if g["race"]]
    lost = [g for g in races if not g["won"]]
    won = [g for g in races if g["won"]]
    for h in (1, 2, 3, 5):
        L.append("  lost races by %d HP or less (an equal score as player 1 counts as 0): %d of %d races (%.1f %% of the games); won by %d or less: %d" % (
            h, sum(1 for g in lost if -g["margin"] <= h), len(races), 100.0 * sum(1 for g in lost if -g["margin"] <= h) / len(gs), h,
            sum(1 for g in won if g["margin"] <= h)))
    for c in ("booming", "giant barracks", "neither"):
        sub = [g for g in lost if cls(g) == c]
        L.append("    %-15s lost races %3d: within 2 HP %d, within 5 HP %d" % (c, len(sub), sum(1 for g in sub if -g["margin"] <= 2), sum(1 for g in sub if -g["margin"] <= 5)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
