"""A release gate on the enemy queen's cover, replayed on the recorded positions: what our releases from turn 50 would
deal if each training waited (at most W turns) until few of her towers cover her and the straight line from the barracks
to her crosses no other tower of hers.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/offense/gate.py OUT.txt [ARENA_ROOT]

- A release (extract.trace): the knights of one barracks spawned on view s; its training started on turn s - 4, decided on
  the state of view s - 5 (the bot reads the state before its turn).
- cover(k): her towers whose range covers her on view k; path(b, k): her other towers whose range the straight line from
  barracks b to her crosses (paths.py).
- The table: our releases from turn 50, mean damage by cover at the spawn (0, 1, 2, 3+) and path (0, 1, 2+).
- The gate GATE(C, W, clear): the training waits while cover > C (and, with clear, while path > 0) on the decision's view,
  at most W turns. The replayed release spawns 4 turns after the first turn that passes (or after W); its damage is the
  table's value at its spawn view. The real release is priced by the same table at its spawn, so the gain is the table's
  difference (the positions are the recorded ones: she does not react to the changed timing, and a delay does not delay
  the next release, whose gold comes on its own; inferred).
"""
import importlib.util
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract  # noqa: E402
import paths  # noqa: E402
import views  # noqa: E402

_s = importlib.util.spec_from_file_location("v22_play", os.path.join(HERE, "..", "..", "play.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
GATES = [(2, 5, False), (2, 10, False), (1, 10, False), (2, 5, True), (2, 10, True), (3, 10, True), (9, 10, True)]


def cell(cov, pt):
    return (min(cov, 3), min(pt, 2))


def main():
    out = sys.argv[1]
    root = sys.argv[2] if len(sys.argv) > 2 else "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays"
    games = P.play()
    fs = {v: extract.files(root, v) for v in ("v20", "v21", "v22")}
    recs = []   # (game, release, {view: (cover, path)} for its barracks)
    for g in games:
        path = fs[g["ver"]].get(g["gid"])
        if path is None:
            continue
        v = views.load(path)
        p, e = g["seat"], 1 - g["seat"]
        _, rels, _ = extract.trace(v, p)
        turns = v["turns"]
        sites = v["sites"]
        cache = {}

        def state(site, k):
            key = (site, k)
            if key not in cache:
                t = turns[k]
                q = t["q"][e]
                cache[key] = (extract.cover(t["tw"], e, q[0], q[1]),
                              paths.path_towers(sites[site][0], sites[site][1], q[0], q[1], t["tw"], e))
            return cache[key]
        for r in rels:
            s = int(r["spawn"])
            if s < 50:
                continue
            st = {k: state(r["site"], k) for k in range(max(0, s - 5), min(len(turns), s + 16))}
            recs.append((g, r, st, len(turns)))
    # the table
    tab = defaultdict(list)
    for g, r, st, n in recs:
        tab[cell(*st[int(r["spawn"])])].append(r["dmg"])
    mean = {k: sum(v) / len(v) for k, v in tab.items()}
    L = ["A release gate on her cover, replayed on the recorded positions (docs/data/study-2026-11-19-after-v22/agents/offense/gate.py): "
         "%d releases of ours from turn 50 in the play's games." % len(recs)]
    L.append("the table (damage a release by cover at the spawn x path towers): " + "; ".join(
        "cover %d%s path %d%s: %.2f (n %d)" % (k[0], "+" if k[0] == 3 else "", k[1], "+" if k[1] == 2 else "", mean[k], len(tab[k])) for k in sorted(mean)))
    base = sum(mean[cell(*st[int(r["spawn"])])] for g, r, st, n in recs) / len(recs)
    L.append("the releases as they were, priced by the table: %.3f a release (their own damage %.3f)" % (base, sum(r["dmg"] for g, r, st, n in recs) / len(recs)))
    for C, Wt, clear in GATES:
        gain, delayed, maxed, delay = [], 0, 0, []
        for g, r, st, n in recs:
            s = int(r["spawn"])
            t = s - 4
            d = 0
            while d < Wt:
                k = t + d - 1
                if k not in st:
                    break
                cov, pt = st[k]
                if cov <= C and (not clear or pt == 0):
                    break
                d += 1
            s2 = s + d
            if s2 >= n or s2 not in st:
                s2 = s
                d = 0
            if d > 0:
                delayed += 1
                delay.append(d)
                if d == Wt:
                    maxed += 1
            gain.append(mean[cell(*st[s2])] - mean[cell(*st[s])])
        m = sum(gain) / len(gain)
        sd = math.sqrt(sum((x - m) ** 2 for x in gain) / (len(gain) - 1))
        L.append("GATE(cover <= %d, wait <= %d%s): delayed %d of %d releases (%.0f %%; to the limit %d), mean delay of those %.1f turns; "
                 "the table's damage a release %+.3f +- %.3f (%.3f -> %.3f); a game (%.2f such releases a game) %+.2f" % (
                     C, Wt, ", path clear" if clear else "", delayed, len(recs), 100.0 * delayed / len(recs), maxed, sum(delay) / max(1, len(delay)),
                     m, 1.96 * sd / math.sqrt(len(gain)), base, base + m, len(recs) / float(len(games)), m * len(recs) / float(len(games))))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
