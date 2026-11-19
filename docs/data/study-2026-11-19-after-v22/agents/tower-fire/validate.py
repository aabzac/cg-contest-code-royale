"""A check of the port the attribution rests on (board.py, attrib.py): on every turn of ours with no enemy knight within 250 where
the ported touch rule gives a command, does the recorded command agree? Games: the play's 29 with fire and 30 others drawn with
random.Random(1).

Usage (from the repository root of the worktree; reads the raw replays from the main checkout):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/tower-fire/validate.py OUT.txt
A disagreement on "TOWER? T" is WAVE_TOWER_HP's early end with fewer than two own towers (the port leaves it undecided; there
the bot walks to the second tower's site); the others are listed.
"""
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import attrib as AT  # noqa: E402
import board as B  # noqa: E402
import cgframes as CF  # noqa: E402
import fire as F  # noqa: E402


def main():
    out = sys.argv[1]
    games = F.P.play()
    pick = [g for g in games if g["td"] > 0]
    others = [g for g in games if g["td"] == 0]
    pick += random.Random(1).sample(others, 30)
    agree, dis, ex = Counter(), Counter(), []
    for g in pick:
        d = CF.decode(F.raw_path(F.main_checkout(), g))
        for v in B.views(d, g["seat"], g["ver"]):
            q0, _ = CF.lines(d["frames"][v.t + 1]["cmds"][g["seat"]])
            c = AT.parse(q0)
            th = B.threat(v)
            if th > 0 or v.touched < 0:
                continue
            mines, barracks, towers, income, wa, rush = B.ladder_state(v)
            tr = AT.touch_rule(v, th, mines, barracks, towers, income, wa)
            if tr is None:
                continue
            ok = c is not None and c[0] == "BUILD" and c[1] == tr[1] and (c[2] == tr[2] or tr[2] == "TOWER?" and c[2] == "TOWER")
            key = "%s on %s" % (tr[2], {0: "own mine", 1: "own tower", -1: "free site", 2: "barracks"}[v.typ[v.touched]])
            if ok:
                agree[key] += 1
            else:
                dis[key] += 1
                if "?" not in tr[2]:
                    ex.append("%d %s t%d: the port says %s, recorded [%s]" % (g["gid"], g["ver"], v.t, key, q0))
    L = ["The ported touch rule against the recorded commands (docs/data/study-2026-11-19-after-v22/agents/tower-fire/validate.py): %d games, turns of ours with no knight within 250" % len(pick)]
    L.append("  agree %d, disagree %d (%.1f %% agree)" % (sum(agree.values()), sum(dis.values()), 100.0 * sum(agree.values()) / (sum(agree.values()) + sum(dis.values()))))
    for k in sorted(set(agree) | set(dis)):
        L.append("    %-34s agree %5d, disagree %3d" % (k, agree[k], dis[k]))
    L.append("  the disagreements other than WAVE_TOWER_HP's:")
    L += ["    " + e for e in ex]
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
