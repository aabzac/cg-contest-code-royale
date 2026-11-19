"""The worst turns of legscan.sh's runs: per label, the longest play() after turn 0 of each game (LegScan's games.csv,
maxPlayMs), as the maximum over the games, the 99th and 95th percentiles and the median; the share of games whose worst
turn passes 20 and 30 ms.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v23/legscan_table.py DIR OUT.txt
DIR holds one folder a label (legscan.sh's OUT), each with one *-games.csv.
"""
import csv
import glob
import os
import sys


def main():
    d, out = sys.argv[1], sys.argv[2]
    L = ["The worst turn of the kiting arms (docs/data/study-2026-11-19-after-v23/legscan_table.py): LegScan's longest play()"
         " after turn 0 a game, against the flood opponent, 2 threads; ms."]
    L.append("%-10s %6s %8s %8s %8s %8s %9s %9s  %s" % ("label", "games", "max", "p99", "p95", "median", "> 20 ms", "> 30 ms", "spec"))
    for label in sorted(os.listdir(d)):
        files = glob.glob(os.path.join(d, label, "*-games.csv"))
        if not files:
            continue
        xs = sorted(float(r["maxPlayMs"]) for r in csv.DictReader(open(files[0], encoding="utf-8")))
        n = len(xs)
        spec = os.path.basename(files[0])[:-len("-games.csv")]
        L.append("%-10s %6d %8.1f %8.1f %8.1f %8.1f %8.1f%% %8.1f%%  %s" % (
            label, n, xs[-1], xs[min(n - 1, int(0.99 * n))], xs[min(n - 1, int(0.95 * n))], xs[n // 2],
            100.0 * sum(1 for x in xs if x > 20) / n, 100.0 * sum(1 for x in xs if x > 30) / n, spec))
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
