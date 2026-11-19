"""The late arms against v22's mirror, game by game: which games changed, how the outcome moved, and where the changed
games stood at turn 249 (the final HP of both queens) in the mirror. The reports keep only each game's outcome and final
HP, so "behind" means behind at the end of the mirror's game.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/late.py OUT.txt DIR ARM [ARM ...]
DIR holds ctrl-v22-<set>.json and <ARM>-v22-<set>.json (sweep.sh's names: ',' -> '_', '=' -> '-'); the set is read from
the control's file name.
"""
import glob
import json
import os
import sys


def outcome(g, seat, cg=False):
    """1 win, 0.5 draw, 0 loss for the player on seat `seat` (0 or 1); with cg, an equal score ranks player 0 first, as
    CG does (docs/rules/inferred.md), so a draw is a win on seat 0 and a loss on seat 1."""
    if g["winner"] < 0:
        return (1.0 if seat == 0 else 0.0) if cg else 0.5
    return 1.0 if g["winner"] == seat else 0.0


def by_game(path):
    d = json.load(open(path, encoding="utf-8"))
    return {(g["seed"], g["aSeat"]): g for g in d["games"]}, d


def main():
    out, d, arms = sys.argv[1], sys.argv[2], sys.argv[3:]
    ctrl_path = glob.glob(os.path.join(d, "ctrl-v22-*.json"))[0]
    tag = ctrl_path.rsplit("-", 1)[1]
    mirror, _ = by_game(ctrl_path)
    L = ["The late arms against v22's mirror, game by game (docs/data/study-2026-11-19-after-v22/late.py), %s." % os.path.basename(ctrl_path)]
    for arm in arms:
        p = os.path.join(d, "%s-v22-%s" % (arm.replace(",", "_").replace("=", "-"), tag))
        if not os.path.exists(p):
            L.append("%s: no report %s" % (arm, p))
            continue
        games, rep = by_game(p)
        changed, moves = 0, {}
        s_cg = sum(outcome(g, g["aSeat"], True) for g in games.values()) / len(games)
        m_cg = sum(outcome(mirror[k], k[1], True) for k in games) / len(games)
        lost_close, won_close = 0, 0
        for k, g in games.items():
            m = mirror[k]
            seat = g["aSeat"]
            if g["score"] == m["score"] and g["winner"] == m["winner"] and g["turns"] == m["turns"]:
                continue
            changed += 1
            before, after = outcome(m, seat), outcome(g, seat)
            margin = m["score"][seat] - m["score"][1 - seat]
            key = "%s -> %s" % (before, after)
            moves[key] = moves.get(key, 0) + 1
            if after < before and abs(margin) <= 5:
                lost_close += 1
            if after > before and abs(margin) <= 5:
                won_close += 1
        gain = sum((float(k.split(" -> ")[1]) - float(k.split(" -> ")[0])) * n for k, n in moves.items())
        L.append("%-40s S %.4f; ranked as CG ranks an equal score %.4f against the mirror's %.4f (%+.2f pp); games changed %d of %d; "
                 "outcome moves (mirror -> arm, the arm's seat): %s; net %+.1f games; "
                 "of the changed games with the mirror's final margin within 5 HP: better %d, worse %d" % (
                     arm, rep["score"], s_cg, m_cg, 100 * (s_cg - m_cg), changed, len(games),
                     ", ".join("%s: %d" % kv for kv in sorted(moves.items())), gain, won_close, lost_close))
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
