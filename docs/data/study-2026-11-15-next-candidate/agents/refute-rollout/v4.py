"""Where does the static cap's local score come from? The orchestrator's pilot reports (v16?WAVE_TOWER_HP=H against v16 and
rival1, seeds 1 + 397 k) split by the class of the control's game on the same map and seat (local ArenaProbe of v16: second
tower before the first contact or not). 200 maps of the probe, both seats.
Usage: python -B -I v4.py
"""
import csv, json, math, os
from collections import defaultdict

ROOT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/gold-v17-2026-11-14/"
PILOT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/.claude/worktrees/next-bot-strategy-candidate-f6620f/build/pilot/dev-v16/"


def ms(xs):
    n = len(xs)
    if n == 0:
        return float("nan"), float("nan")
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    return m, 1.96 * sd / math.sqrt(n)


def classes(probe):
    turns = defaultdict(list)
    with open(os.path.join(ROOT, probe, "turns.csv"), newline="") as f:
        for r in csv.DictReader(f):
            if r["us"] == "1":
                turns[r["gid"]].append(r)
    ev = defaultdict(list)
    with open(os.path.join(ROOT, probe, "events.csv"), newline="") as f:
        for r in csv.DictReader(f):
            if r["us"] == "1":
                ev[r["gid"]].append(r)
    seeds = {}
    with open(os.path.join(ROOT, probe, "games.csv"), newline="") as f:
        for r in csv.DictReader(f):
            seeds[r["gid"]] = (int(r["seed"]), int(r["seat"]))
    out = {}
    for g, rows in turns.items():
        rows.sort(key=lambda r: int(r["t"]))
        tb = sorted((e for e in ev[g] if e["event"] == "built" and e["kind"] == "TOWER" and e["cause"] == "free"), key=lambda e: int(e["t"]))
        if not tb:
            continue
        t2 = int(tb[1]["t"]) if len(tb) > 1 else 999
        c = next((int(r["t"]) for r in rows if int(r["k250"]) > 0), 999)
        kd49 = sum(int(r["kd"]) for r in rows if int(r["t"]) < 50)
        out[seeds[g]] = ("late" if (c < 50 and t2 >= c) else "early", t2 - c if c < 50 else None, kd49)
    return out


def games(path):
    d = json.load(open(path))
    out = {}
    for g in d["games"]:
        w = g["winner"]
        out[(g["seed"], g["aSeat"])] = 0.5 if w < 0 else (1.0 if w == g["aSeat"] else 0.0)
    return out


for opp, probe in (("v16", "local-v16-vs-v16"), ("rival1", "local-v16-vs-rival1")):
    cl = classes(probe)
    ctrl = games(PILOT + "ctrl-%s.json" % opp)
    print("\n=== against %s: control's class on %d (map, seat) games of the probe; late share %.1f %%" % (opp, len(cl), 100.0 * sum(1 for v in cl.values() if v[0] == "late") / len(cl)))
    for arm in ("WAVE_TOWER_HP-500", "WAVE_TOWER_HP-400", "INCOME_TARGET-2_WAVE_TOWER_HP-500"):
        a = games(PILOT + "%s-%s.json" % (arm, opp))
        print("  arm %s" % arm)
        for k in ("late", "early"):
            keys = [key for key, v in cl.items() if v[0] == k and key in a and key in ctrl]
            d = [a[key] - ctrl[key] for key in keys]
            print("    control %-5s: n %3d  arm score %.3f  control score %.3f  delta %+.3f +- %.3f" % (k, len(keys), ms([a[key] for key in keys])[0], ms([ctrl[key] for key in keys])[0], ms(d)[0], ms(d)[1]))
        for lo, hi, name in ((-99, -3, "3+ before"), (-2, -1, "1-2 before"), (0, 1, "0-1 after"), (2, 99, "2+ after")):
            keys = [key for key, v in cl.items() if v[1] is not None and lo <= v[1] <= hi and key in a and key in ctrl]
            d = [a[key] - ctrl[key] for key in keys]
            print("      second tower %-10s n %3d  delta %+.3f +- %.3f" % (name, len(keys), ms(d)[0], ms(d)[1]))
        allk = [key for key in cl if key in a and key in ctrl]
        print("    all probe maps: n %d delta %+.3f +- %.3f (per game, not map-paired)" % ((len(allk),) + ms([a[key] - ctrl[key] for key in allk])))
