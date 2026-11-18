"""The standoffs of the play's Gold games (races where each queen loses 5 HP or less to knights), and what a knight
release takes by the enemy towers that stand.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-18-after-v21/standoff.py OUT.txt

The games and definitions are losses.py's (v21's 371 games and the 266 of v20 the rule of the early barracks would not
change). A release's damage is the probe's: the HP the enemy queen loses to knights in the 35 turns after the training
starts, on turns with our knights within 250 of her (windows of releases that follow each other overlap).
"""
import importlib.util
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("after_v21_losses", os.path.join(HERE, "losses.py"))
Lz = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(Lz)
R, A = Lz.R, Lz.A


def ph(gs, key):
    return " ".join("%.2f" % (sum(g[key][i] for g in gs) / len(gs)) for i in range(6))


def main():
    out = sys.argv[1]
    v20 = Lz.enrich(R.load("v20"))
    v21 = Lz.enrich(R.load("v21"))
    changed, _ = R.changed_for_v20()
    play = v21 + [g for g in v20 if g["gid"] not in changed]
    st = [g for g in play if g["standoff"]]
    L = ["The standoffs of the play's Gold games (docs/data/study-2026-11-18-after-v21/standoff.py): %d of %d games." % (len(st), len(play))]
    L += ["", "== 1. HP to knights by phase (turns 0-24, 25-49, 50-99, 100-149, 150-199, 200-249), ours | theirs"]
    for name, gs in (("the lost standoffs", [g for g in st if not g["won"]]), ("the won standoffs", [g for g in st if g["won"]])):
        L.append("  %-20s %2d games: ours %s | theirs %s; HP to towers ours %.2f (%d games), theirs %.2f; our releases %.1f, theirs %.1f; their towers at turn 100 %.2f" % (
            name, len(gs), ph(gs, "kdp"), ph(gs, "okdp"), A.mean([g["td"] for g in gs]), sum(1 for g in gs if g["td"] > 0), A.mean([g["otd"] for g in gs]),
            A.mean([g["rel"] for g in gs]), A.mean([g["orel"] for g in gs]), A.mean([g["oT100"] for g in gs])))
    close = [g for g in st if not g["won"] and -g["margin"] <= 2]
    L.append("  lost by 0-2 HP: %d; of them with HP lost to knights on turns 0-49 %d, with one own tower or none at the first contact %d, with HP lost to enemy towers %d" % (
        len(close), sum(1 for g in close if g["kdp"][0] + g["kdp"][1] > 0), sum(1 for g in close if g["fcT"] is not None and g["fcT"] <= 1), sum(1 for g in close if g["td"] > 0)))
    L.append("  the standoffs' first contact: turn %s (median); own towers standing then: %s; HP to knights on turns 0-49 by them: %s" % (
        sorted(g["fc"] for g in st if g["fc"] is not None)[len([g for g in st if g["fc"] is not None]) // 2],
        ", ".join("%d: %d games" % kv for kv in sorted(Counter(g["fcT"] for g in st if g["fcT"] is not None).items())),
        ", ".join("%d: %.2f" % (k, A.mean([g["kdp"][0] + g["kdp"][1] for g in st if g["fcT"] == k])) for k in sorted({g["fcT"] for g in st if g["fcT"] is not None}))))
    L.append("  by the opponent's first knight barracks (the turn of its BUILD): " + ", ".join(
        "%s: %d" % kv for kv in sorted(Counter("turns %d-%d" % (min(g["obar"] // 3 * 3, 15), min(g["obar"] // 3 * 3, 15) + 2) if g["obar"] is not None else "none" for g in st).items())))

    L += ["", "== 2. what a knight release takes by the enemy towers standing when its training starts"]
    for name, gs in (("the standoffs", st), ("all the play's games", play)):
        rows = [w for g in gs for w in g["wv"] if w["type"] == "K"]
        L.append("  %s: %d releases, %.2f HP a release" % (name, len(rows), A.mean([A.fnum(w["damage"]) for w in rows])))
        for lo, hi in ((0, 1), (2, 2), (3, 3), (4, 4), (5, 6), (7, 99)):
            xs = [w for w in rows if lo <= A.fnum(w["enemyTowers"]) <= hi]
            if len(xs) >= 20:
                L.append("    enemy towers %-9s %4d releases, %5.2f HP a release, from %4.0f away" % (
                    "%d-%d:" % (lo, hi) if hi < 99 else "%d or more:" % lo, len(xs), A.mean([A.fnum(w["damage"]) for w in xs]), A.mean([A.fnum(w["dist"]) for w in xs])))
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
