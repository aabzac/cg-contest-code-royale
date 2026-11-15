"""Sanity: results by class for v17 and v16, and a first raw table of every v17 death."""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L


def main():
    for n in ("v17", "v16"):
        gs = L.load(n)
        c = Counter(v["cls"] for v in gs)
        print(n, len(gs), "won", sum(v["won"] for v in gs), dict(c))
        r, info = L.fit_rating([(1 if v["won"] else 0, v["rating"]) for v in gs])
        print("  perf rating %.2f, fisher %.1f -> one flip = %.3f points" % (r, info, L.SCALE / info))
        print("  lost races: %d, margins <=10: %d" % (sum(1 for v in gs if v["cls"] == "lost race"), sum(1 for v in gs if v["cls"] == "lost race" and v["final"] >= -10)))
        print("  enemy giants in any turn: %d games" % sum(1 for v in gs if any(r["eGiants"] > 0 for r in v["rs"])))
        print("  enemy BARRACKS-G built: %d games" % sum(1 for v in gs if any(e["us"] == 0 and e["event"] == "built" and e["kind"] == "BARRACKS-G" for e in v["events"])))


if __name__ == "__main__":
    main()
