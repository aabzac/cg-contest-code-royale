"""Contact turns of v17's Gold games (probe-v17): how many enemy knights stand within 500 of the queen on them (the units a
kiting plan plays out), by phase, and what a work budget TOP = clamp(WORK / units, 8, 24) would give. Also a spot check of
the readers' command split on contact turns.

Usage: python -B -I contact.py
"""
import csv
import math
from collections import defaultdict

ROOT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/gold-v17-2026-11-14/probe-v17/turns.csv"


def main():
    games = set()
    by = defaultdict(lambda: defaultdict(int))
    hp = defaultdict(lambda: defaultdict(float))
    cmd = defaultdict(lambda: [0, 0.0])
    total_kd = 0
    with open(ROOT, newline="") as f:
        for r in csv.DictReader(f):
            if r["us"] != "1":
                continue
            games.add(r["gid"])
            kd = int(r["kd"])
            total_kd += kd
            if int(r["k250"]) == 0:
                continue
            t = int(r["t"])
            ph = "0-49" if t < 50 else "50-99" if t < 100 else "100-249"
            k = int(r["k500"])
            by[ph][k] += 1
            hp[ph][k] += kd
            if r["cmd"] == "M":
                c = "MOVE"
            elif r["cmd"] == "B" and r["what"] == "TOWER":
                tk = r["targetKind"]
                touching = r["touch"] == r["site"]
                c = ("build tower on touched free site" if touching else "walk to free site for a tower") if tk == "F" else \
                    ("top-up of touched own tower" if touching else "walk to own tower")
            else:
                c = "other " + r["cmd"] + ":" + r["what"]
            cmd[c][0] += 1
            cmd[c][1] += kd
    n = len(games)
    print("games", n, "HP to knights a game %.2f" % (total_kd / n))
    for ph in ("0-49", "50-99", "100-249"):
        tot = sum(by[ph].values())
        print("\nphase %s: contact turns a game %.2f, HP a game %.2f" % (ph, tot / n, sum(hp[ph].values()) / n))
        cum = 0
        for k in sorted(by[ph]):
            cum += by[ph][k]
            if k in (2, 4, 6, 8, 12, 16, 24) or k == max(by[ph]):
                print("   enemy knights within 500 <= %2d: %5.1f %% of contact turns" % (k, 100.0 * cum / tot))
        for work in (96, 144, 192):
            tops = 0.0
            full = 0
            for k, c in by[ph].items():
                top = max(8, min(24, work // max(1, k)))
                tops += top * c
                if top == 24:
                    full += c
            print("   WORK=%d: mean headings allowed %.1f, all 24 on %.0f %% of contact turns; worst-case plan-units %d (v17's worst: 8 x max knights %d)"
                  % (work, tops / tot, 100.0 * full / tot, max(max(8, min(24, work // max(1, k))) * k for k in by[ph]), max(by[ph])))
    print("\ncommands on contact turns (turns a game, HP a game, HP a turn):")
    for c, (cnt, h) in sorted(cmd.items(), key=lambda kv: -kv[1][1]):
        print("   %-36s %6.2f %6.2f %5.2f" % (c, cnt / n, h / n, h / cnt if cnt else 0))


main()
