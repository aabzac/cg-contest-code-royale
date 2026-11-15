"""Follow-up to timeline.py: HP on turns 0-49 by how late the second tower is (t2 - c), by the first-tower HP she left with,
results by class (manifests), and the same split on v16; conversions under an exact trigger with a floor on the first tower's HP.

Usage: python -B -I timeline2.py probe-v17 | probe-v16
"""
import csv
import glob
import json
import math
import os
import random
import sys
from collections import defaultdict

ROOT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/gold-v17-2026-11-14/"
WT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/.claude/worktrees/next-bot-strategy-candidate-f6620f/docs/data/"
probe = sys.argv[1] if len(sys.argv) > 1 else "probe-v17"
AG = {"probe-v17": ("6882833", "6882862", "6882887"), "probe-v16": ("6881398", "6881967", "6882053")}[probe]


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def se(xs):
    n = len(xs)
    if n < 2:
        return float("nan")
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n)


def results():
    res = {}
    for a in AG:
        for p in glob.glob(WT + "arena-%s-games-*.json" % a):
            d = json.load(open(p, encoding="utf-8"))
            for g in d["games"]:
                seat = g["seat"]
                ranks = g.get("ranks")
                win = None
                if ranks:
                    win = 1 if ranks[seat] == 0 else 0
                res[str(g["gameId"])] = (win, g["opponent"].get("ratingAtFetch"))
    return res


def main():
    res = results()
    turns = defaultdict(list)
    with open(os.path.join(ROOT, probe, "turns.csv"), newline="") as f:
        for r in csv.DictReader(f):
            if r["us"] == "1":
                turns[r["gid"]].append(r)
    ev = defaultdict(list)
    with open(os.path.join(ROOT, probe, "events.csv"), newline="") as f:
        for r in csv.DictReader(f):
            ev[r["gid"]].append(r)
    games = []
    for g, rows in turns.items():
        rows.sort(key=lambda r: int(r["t"]))
        tb = sorted((e for e in ev[g] if e["us"] == "1" and e["event"] == "built" and e["kind"] == "TOWER" and e["cause"] == "free"), key=lambda e: int(e["t"]))
        if not tb:
            continue
        t1, s1 = int(tb[0]["t"]), tb[0]["site"]
        t2 = int(tb[1]["t"]) if len(tb) > 1 else 999
        c = next((int(r["t"]) for r in rows if int(r["k250"]) > 0), 999)
        kboard = next((int(r["t"]) for r in rows if int(r["eKnights"]) > 0), 999)
        leave = None
        npre = 0
        for r in rows:
            t = int(r["t"])
            if t <= t1:
                continue
            if r["cmd"] == "B" and r["site"] == s1 and r["what"] == "TOWER":
                npre += 1
            else:
                leave = t
                break
        kd49 = sum(int(r["kd"]) for r in rows if int(r["t"]) < 50)
        kd99 = sum(int(r["kd"]) for r in rows if int(r["t"]) < 100)
        # what she commands on the leave turn: walk to a free site as a tower, mine, move
        lr = next((r for r in rows if int(r["t"]) == (leave or -1)), None)
        lwhat = (lr["cmd"] + ":" + lr["what"] + ":" + lr["targetKind"]) if lr else "-"
        inc_leave = int(lr["income"]) if lr else -1
        win, rating = res.get(g, (None, None))
        games.append(dict(g=g, t1=t1, t2=t2, c=c, kboard=kboard, npre=npre, leave=leave or 999, kd49=kd49, kd99=kd99, win=win, rating=rating,
                          lwhat=lwhat, inc=inc_leave))
    con = [x for x in games if x["c"] < 50]
    print(probe, "games", len(games), "with a contact before 50:", len(con))
    print("\n== kd0-49 and share won by t2 - c (second tower's build turn less first contact turn)")
    for lo, hi, name in ((-99, -5, "5+ before"), (-4, -3, "3-4 before"), (-2, -1, "1-2 before"), (0, 0, "on the contact turn"), (1, 1, "1 after"), (2, 2, "2 after"),
                         (3, 4, "3-4 after"), (5, 99, "5+ after")):
        v = [x for x in con if lo <= x["t2"] - x["c"] <= hi]
        if not v:
            continue
        w = [x["win"] for x in v if x["win"] is not None]
        rt = [x["rating"] for x in v if x["rating"] is not None]
        print("  %-20s n %3d  kd0-49 %5.2f +- %.2f  kd0-99 %5.2f  won %.0f %% (n %d)  opp rating %.2f  top-ups before leaving %.2f  t1 %.1f  leave %.1f  contact %.1f  knights on board %.1f"
              % (name, len(v), mean([x["kd49"] for x in v]), se([x["kd49"] for x in v]), mean([x["kd99"] for x in v]), 100 * mean(w), len(w), mean(rt),
                 mean([x["npre"] for x in v]), mean([x["t1"] for x in v]), mean([x["leave"] for x in v]), mean([x["c"] for x in v]), mean([x["kboard"] for x in v])))
    print("\n== the command on the leave turn (cmd:what:targetKind), all games")
    d = defaultdict(int)
    for x in games:
        d[x["lwhat"]] += 1
    print("  ", dict(sorted(d.items(), key=lambda kv: -kv[1])))
    d = defaultdict(int)
    for x in games:
        d[x["inc"]] += 1
    print("   income on the leave turn:", dict(sorted(d.items())))
    # exact trigger: leave a turns earlier so that the second tower stands LEAD turns before the contact, keeping the first tower at FLOOR or more
    print("\n== an exact trigger: the second tower LEAD turn(s) before the contact, first tower left with >= KEEP top-ups (200 + 100 per top-up less the melt)")
    late = [x for x in con if x["t2"] - x["c"] >= 0]
    for LEAD in (1, 2):
        for KEEP in (1, 2, 3):
            conv = [x for x in late if x["npre"] - (LEAD + x["t2"] - x["c"]) >= KEEP]
            vis = [x for x in conv if x["kboard"] <= x["leave"] - (LEAD + x["t2"] - x["c"])]
            vis5 = [x for x in conv if x["kboard"] - 5 <= x["leave"] - (LEAD + x["t2"] - x["c"])]
            skipped = mean([LEAD + x["t2"] - x["c"] for x in conv]) if conv else 0
            print("  lead %d, keep >= %d top-ups: %3d of %d late games convertible (%.1f %% of all %d games); knights on the board by then %3d; on the board or within 5 turns of it (barracks training) %3d; top-ups skipped %.2f in them"
                  % (LEAD, KEEP, len(conv), len(late), 100.0 * len(conv) / len(games), len(games), len(vis), len(vis5), skipped))
    # how many games a static cap of 2 top-ups fewer changes without need
    ok = [x for x in con if x["t2"] - x["c"] < 0]
    print("\n   games where the second tower already stands before the contact:", len(ok), "+ no contact before 50:", len(games) - len(con),
          "= %.0f %% of games where a static cap pays for nothing" % (100.0 * (len(ok) + len(games) - len(con)) / len(games)))


main()
