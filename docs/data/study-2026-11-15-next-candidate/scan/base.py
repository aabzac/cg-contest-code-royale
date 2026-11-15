"""The orchestrator's own baseline of v17's (and v16's) Gold placement games, to check the agents' headline numbers.

python -B -I base.py  (prints; paths are absolute)
"""
import csv
import json
import math
import os
import random
from collections import defaultdict

MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
WT = MAIN + "/.claude/worktrees/next-bot-strategy-candidate-f6620f"
AGENTS = {"v17": [6882833, 6882862, 6882887], "v16": [6881398, 6881967, 6882053]}
PH = [(0, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 250)]


def manifests(ver):
    games = {}
    for i, a in enumerate(AGENTS[ver]):
        m = json.load(open("%s/docs/data/arena-%d-games-2026-11-14.json" % (WT, a), encoding="utf-8"))
        for g in m["games"]:
            g = dict(g)
            g["upload"] = i + 1
            games[str(g["gameId"])] = g
    return games


def load(ver):
    """{gid: {'us': [rows by t], 'opp': [rows by t]}} with numeric fields."""
    path = "%s/replays/study/gold-v17-2026-11-14/probe-%s/turns.csv" % (MAIN, ver)
    out = defaultdict(lambda: {"us": [], "opp": []})
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[r["gid"]]["us" if r["us"] == "1" else "opp"].append(r)
    for g in out.values():
        for k in ("us", "opp"):
            g[k].sort(key=lambda r: int(r["t"]))
    return out


def fi(r, k):
    try:
        return float(r[k])
    except (ValueError, KeyError):
        return 0.0


def summarize(ver):
    man = manifests(ver)
    turns = load(ver)
    games = []
    for gid, m in man.items():
        if gid not in turns:
            continue
        us, opp = turns[gid]["us"], turns[gid]["opp"]
        seat = m["seat"]
        removed = min(m["scores"]) < 0
        won = m["ranks"][seat] == 0
        last = us[-1]
        t_end = int(last["t"])
        our_hp = fi(last, "hpAfter")
        opp_hp = fi(opp[-1], "hpAfter")
        death = (not won) and our_hp <= 0
        kill = won and opp_hp <= 0
        g = dict(gid=gid, upload=m["upload"], seat=seat, rating=m["opponent"].get("ratingAtFetch") or 0.0, won=won,
                 removed=removed, death=death, kill=kill, t_end=t_end, our_hp=our_hp, opp_hp=opp_hp,
                 score_us=m["scores"][seat], score_opp=m["scores"][1 - seat])
        for a, b in PH:
            g["kd%d" % a] = sum(fi(r, "kd") for r in us if a <= int(r["t"]) < b)
            g["td%d" % a] = sum(fi(r, "td") for r in us if a <= int(r["t"]) < b)
            g["okd%d" % a] = sum(fi(r, "kd") for r in opp if a <= int(r["t"]) < b)
        g["giants"] = any(fi(r, "eGiants") > 0 for r in us)
        g["inc100"] = fi(us[min(100, len(us) - 1)], "income")
        g["oinc100"] = fi(opp[min(100, len(opp) - 1)], "income")
        games.append(g)
    return games


def boot(xs, f=lambda v: sum(v) / len(v), n=2000, seed=1):
    rnd = random.Random(seed)
    vals = sorted(f([xs[rnd.randrange(len(xs))] for _ in xs]) for _ in range(n))
    return vals[int(0.025 * n)], vals[int(0.975 * n)]


def main():
    for ver in ("v17", "v16"):
        gs = summarize(ver)
        n = len(gs)
        wins = sum(g["won"] for g in gs)
        deaths = [g for g in gs if g["death"]]
        races_lost = [g for g in gs if not g["won"] and not g["death"]]
        races_won = [g for g in gs if g["won"] and not g["kill"]]
        kills = [g for g in gs if g["kill"]]
        print("== %s: %d games, %d wins (%.1f %%), deaths %d, lost races %d, won races %d, kills %d, removed %d" % (
            ver, n, wins, 100.0 * wins / n, len(deaths), len(races_lost), len(races_won), len(kills),
            sum(g["removed"] for g in gs)))
        for name, sub in (("all", gs), ("won races", races_won), ("lost races", races_lost), ("deaths", deaths), ("kills", kills)):
            if not sub:
                continue
            print("  %-10s n=%3d  kd by phase (us): %s | (opp): %s" % (
                name, len(sub),
                " ".join("%5.2f" % (sum(g["kd%d" % a] for g in sub) / len(sub)) for a, b in PH),
                " ".join("%5.2f" % (sum(g["okd%d" % a] for g in sub) / len(sub)) for a, b in PH)))
        tot = sum(sum(g["kd%d" % a] for a, b in PH) for g in gs) / n
        td = sum(sum(g["td%d" % a] for a, b in PH) for g in gs) / n
        print("  HP to knights a game %.2f (turns 0-49 %.2f, 50-99 %.2f, 100+ %.2f); to towers %.2f" % (
            tot, sum(g["kd0"] + g["kd25"] for g in gs) / n, sum(g["kd50"] for g in gs) / n,
            sum(g["kd100"] + g["kd150"] + g["kd200"] for g in gs) / n, td))
        marg = sorted(g["score_opp"] - g["score_us"] for g in races_lost)
        print("  lost-race margins: <=3: %d, <=5: %d, <=10: %d, <=15: %d of %d; median %.0f" % (
            sum(m <= 3 for m in marg), sum(m <= 5 for m in marg), sum(m <= 10 for m in marg), sum(m <= 15 for m in marg),
            len(marg), marg[len(marg) // 2] if marg else -1))
        margw = sorted(g["score_us"] - g["score_opp"] for g in races_won)
        print("  won-race margins:  <=3: %d, <=5: %d, <=10: %d, <=15: %d of %d; median %.0f" % (
            sum(m <= 3 for m in margw), sum(m <= 5 for m in margw), sum(m <= 10 for m in margw), sum(m <= 15 for m in margw),
            len(margw), margw[len(margw) // 2] if margw else -1))
        for lo, hi in ((0, 17), (17, 20), (20, 22), (22, 99)):
            sub = [g for g in gs if lo <= g["rating"] < hi]
            if sub:
                print("  rating %2d-%2d: n=%3d wins %5.1f %%  deaths %2d  lost races %2d  kd0-49 %.2f" % (
                    lo, hi, len(sub), 100.0 * sum(g["won"] for g in sub) / len(sub), sum(g["death"] for g in sub),
                    sum((not g["won"]) and (not g["death"]) for g in sub),
                    sum(g["kd0"] + g["kd25"] for g in sub) / len(sub)))
        gi = [g for g in gs if g["giants"]]
        print("  enemy giants in %d games (%.0f %%): wins %.1f %% against %.1f %% without; deaths with giants %d of %d" % (
            len(gi), 100.0 * len(gi) / n, 100.0 * sum(g["won"] for g in gi) / max(1, len(gi)),
            100.0 * sum(g["won"] for g in gs if not g["giants"]) / max(1, n - len(gi)),
            sum(g["giants"] for g in deaths), len(deaths)))
        print("  income at t100: ours %.2f, theirs %.2f; in deaths ours %.2f theirs %.2f" % (
            sum(g["inc100"] for g in gs) / n, sum(g["oinc100"] for g in gs) / n,
            sum(g["inc100"] for g in deaths) / max(1, len(deaths)), sum(g["oinc100"] for g in deaths) / max(1, len(deaths))))
        dt = sorted(g["t_end"] for g in deaths)
        print("  death turns: <50: %d, 50-99: %d, 100-149: %d, 150-199: %d, 200+: %d" % (
            sum(t < 50 for t in dt), sum(50 <= t < 100 for t in dt), sum(100 <= t < 150 for t in dt),
            sum(150 <= t < 200 for t in dt), sum(t >= 200 for t in dt)))


if __name__ == "__main__":
    main()
