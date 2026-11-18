"""Does a bot repeat another bot's proxy games? Compares cgCounter's rows of two bots script by script.

Usage (from the repository root of the worktree):
  python -B -I docs/data/exp-2026-11-18-archers/proxy_same.py CSV_A BOT_A CSV_B BOT_B

A script is one recorded game and seat (gid, seat). For the scripts both csvs hold, every column but the bot's name must
be equal. Prints the scripts compared, those that differ and the first columns that differ. Used for the reduced flag
(`current?ARCHERS=40` in the screen's proxy.csv) against arm V in proxy-dev.csv.
"""
import csv
import sys


def rows(path, bot):
    out = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["bot"] == bot:
                out[(r["gid"], r["seat"])] = r
    return out


def main():
    pa, ba, pb, bb = sys.argv[1:5]
    a, b = rows(pa, ba), rows(pb, bb)
    common = sorted(set(a) & set(b))
    diff = []
    for k in common:
        cols = [c for c in a[k] if c != "bot" and a[k][c] != b[k].get(c)]
        if cols:
            diff.append((k, cols[:5]))
    print("%s in %s against %s in %s: %d scripts in both (%d and %d), %d differ %s" % (ba, pa, bb, pb, len(common), len(a), len(b), len(diff), diff[:5]))


if __name__ == "__main__":
    main()
