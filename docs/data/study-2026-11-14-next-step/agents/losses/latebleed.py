"""Where the knight damage of turns 50-249 goes by the queen's command kind (the turn she takes it and the turn before),
by class, v16 against v15. Usage (from the worktree root): python -B -I <this>/latebleed.py"""
import os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import losses as L
import econ as E

def main():
    for name in ("v16", "v15"):
        gs = L.load(name)[0]
        print("==", name)
        for k in ("won race", "lost race", "lost death", "won kill"):
            g = [v for v in gs if v["cls"] == k]
            hp, prevhp, turns = Counter(), Counter(), Counter()
            for v in g:
                prev = None
                for r in v["rs"]:
                    if r["t"] < 50:
                        prev = r; continue
                    kk = E.kind_of(r)
                    turns[kk] += 1
                    hp[kk] += r["kd"]
                    if prev is not None:
                        prevhp[E.kind_of(prev)] += r["kd"]
                    prev = r
            tot = sum(hp.values())
            print("  %-10s n=%3d kd t50+ %.1f/game; by the turn's command: %s" % (k, len(g), tot / len(g), ", ".join("%s %.1f (%.2f/turn)" % (a, b / len(g), b / max(1, turns[a])) for a, b in hp.most_common(7))))
            print("  %-10s        by the previous turn's command: %s" % ("", ", ".join("%s %.1f" % (a, b / len(g)) for a, b in prevhp.most_common(6))))
main()
