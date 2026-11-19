"""The critic's check of the archers report's re-train claim from the analyst's per-game unit summaries (tracks.py's
pickles, CR_ARCHERS_CACHE): the giants' life (died before the end), a giant of theirs alive at a later training, and the
turns from the last giant's death to the next training; the earlier play's giant games against v22's.

Usage (from the worktree's root):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/critic/check_archers_life.py CACHE_DIR OUT.txt
"""
import importlib.util
import os
import pickle
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("critic_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
mean, mci, boot, quart = C.mean, C.mci, C.boot, C.quart


def load(cache, gs):
    out = []
    for g in gs:
        if not g["grel"]:
            continue
        pk = os.path.join(cache, "%d.pkl" % g["gid"])
        if os.path.exists(pk):
            with open(pk, "rb") as h:
                out.append((g, pickle.load(h)))
    return out


def per_game(g, sm):
    gi = [x for x in sm["giants"] if "born" in x]
    lives = [x["life"] for x in gi if x.get("died") is not None]
    alive, gaps = [], []
    for k, s in enumerate(g["grel"][1:], start=1):
        prev = [x for x in gi if x["train"] < s]
        al = any(x["born"] <= s and (x.get("died") is None or x["died"] > s) for x in prev)
        alive.append(1.0 if al else 0.0)
        if not al:
            deaths = [x["died"] for x in prev if x.get("died") is not None and x["died"] <= s]
            if deaths:
                gaps.append(s - max(deaths))
    return lives, alive, gaps


def main():
    cache, out = sys.argv[1], sys.argv[2]
    S = C.sets()
    L = ["The archers report's re-train claim from the unit summaries (check_archers_life.py)", ""]
    res = {}
    for name, gs in (("play", S["playgb"]), ("v22", S["v22gb"])):
        rows = load(cache, gs)
        lives = [l for g, sm in rows for l in per_game(g, sm)[0]]
        alive = [a for g, sm in rows for a in per_game(g, sm)[1]]
        gaps = [x for g, sm in rows for x in per_game(g, sm)[2]]
        res[name] = rows
        L.append("  %-5s %3d giant games: giant life (died before the end) %s; a giant alive at a later training %.2f (%d trainings); death to the next training %s" % (
            name, len(rows), mci([float(x) for x in lives]), mean(alive), len(alive), quart(gaps)))
    fn = lambda rows: mean(l for g, sm in rows for l in per_game(g, sm)[0])
    d = boot(res["play"], res["v22"], fn)
    L.append("  life v22 less play (bootstrap over games): %+.1f (%+.1f..%+.1f)" % d)
    C.write(out, L)


if __name__ == "__main__":
    main()
