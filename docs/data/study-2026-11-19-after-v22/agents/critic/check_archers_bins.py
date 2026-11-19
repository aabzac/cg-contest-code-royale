"""The critic's look at the archers report's first-giant bins game by game: the towers lost to giants by the probe's
events in the window [s, second training + 10) against the analyst's position-based credit of the first giant
(tracks.py's summaries, read from the pickles its CR_ARCHERS_CACHE left; path as the first argument), for v22's giant
games, by our first archers' start relative to s.

Usage (from the worktree's root):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/critic/check_archers_bins.py CACHE_DIR OUT.txt
"""
import importlib.util
import os
import pickle
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("critic_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
mean, mci = C.mean, C.mci


def window(g):
    s = g["grel"][0]
    end = g["grel"][1] + 10 if len(g["grel"]) > 1 else 10 ** 6
    return sum(1 for e in g["ev"] if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant" and s <= int(e["t"]) < end)


def main():
    cache, out = sys.argv[1], sys.argv[2]
    S = C.sets()
    L = ["The archers report's first-giant bins game by game (check_archers_bins.py)", ""]
    rows = []
    for g in S["v22gb"]:
        if not g["grel"]:
            continue
        pk = os.path.join(cache, "%d.pkl" % g["gid"])
        if not os.path.exists(pk):
            continue
        with open(pk, "rb") as h:
            sm = pickle.load(h)
        gi = sm["giants"][0] if sm["giants"] else {}
        s = g["grel"][0]
        nxt = g["grel"][1] if len(g["grel"]) > 1 else None
        # the analyst's serving release: the first of ours from 2 turns before its training to the next giant's training
        serve = next((a for a in g["arel"] if s - 2 <= a and (nxt is None or a < nxt)), None)
        rows.append((g, s, serve, window(g), len(gi.get("taken", [])), gi.get("life"), nxt))
    for lo, hi, lab in ((0, 2, "0-2"), (3, 5, "3-5"), (6, 10, "6-10"), (11, 15, "11-15"), (16, 999, "16+")):
        sub = [r for r in rows if r[2] is not None and lo <= r[2] - r[1] <= hi]
        L.append("  serving start %-5s %2d first giants: window towers %s, position credit %s" % (
            lab, len(sub), mci([float(r[3]) for r in sub]), mci([float(r[4]) for r in sub])))
        if lab == "6-10":
            for g, s, serve, w, tk, life, nxt in sub:
                L.append("     %d %-16s s %3d serve +%2d next %s life %s: window %d, credit %d, result %s" % (
                    g["gid"], (g["opp"] or "(boss)")[:16], s, serve - s, nxt, life, w, tk, "won" if g["won"] else "death" if g["death"] else "race"))
    sub = [r for r in rows if r[2] is None]
    L.append("  serving none %2d first giants: window towers %s, position credit %s" % (len(sub), mci([float(r[3]) for r in sub]), mci([float(r[4]) for r in sub])))
    L.append("  all v22 first giants: window %s, credit %s" % (mci([float(r[3]) for r in rows]), mci([float(r[4]) for r in rows])))
    pr = []
    for g in S["playgb"]:
        if not g["grel"]:
            continue
        pk = os.path.join(cache, "%d.pkl" % g["gid"])
        if not os.path.exists(pk):
            continue
        with open(pk, "rb") as h:
            sm = pickle.load(h)
        gi = sm["giants"][0] if sm["giants"] else {}
        pr.append((window(g), len(gi.get("taken", []))))
    L.append("  the play's first giants: window %s, credit %s" % (mci([float(a) for a, b in pr]), mci([float(b) for a, b in pr])))
    C.write(out, L)


if __name__ == "__main__":
    main()
