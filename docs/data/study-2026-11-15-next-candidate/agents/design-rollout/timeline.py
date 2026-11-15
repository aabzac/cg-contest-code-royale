"""First-wave timeline of v17's (or v16's) Gold games from the ArenaProbe csv: how many turns earlier the second tower
would have to stand to precede the first contact, and how many first-tower top-ups the queen had spent that could pay for it.

Usage: python -B -I timeline.py probe-v17
"""
import csv
import math
import os
import random
import sys
from collections import defaultdict

ROOT = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/gold-v17-2026-11-14/"
probe = sys.argv[1] if len(sys.argv) > 1 else "probe-v17"


def load():
    turns = defaultdict(list)
    with open(os.path.join(ROOT, probe, "turns.csv"), newline="") as f:
        for r in csv.DictReader(f):
            if r["us"] != "1":
                continue
            turns[r["gid"]].append(r)
    for g in turns:
        turns[g].sort(key=lambda r: int(r["t"]))
    ev = defaultdict(list)
    with open(os.path.join(ROOT, probe, "events.csv"), newline="") as f:
        for r in csv.DictReader(f):
            ev[r["gid"]].append(r)
    wv = defaultdict(list)
    with open(os.path.join(ROOT, probe, "waves.csv"), newline="") as f:
        for r in csv.DictReader(f):
            wv[r["gid"]].append(r)
    return turns, ev, wv


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def se(xs):
    n = len(xs)
    if n < 2:
        return float("nan")
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n)


def boot(xs, f=mean, n=2000, seed=1):
    rnd = random.Random(seed)
    vals = []
    for _ in range(n):
        s = [xs[rnd.randrange(len(xs))] for _ in xs]
        vals.append(f(s))
    vals.sort()
    return vals[int(0.025 * n)], vals[int(0.975 * n)]


def main():
    turns, ev, wv = load()
    games = []
    for g, rows in turns.items():
        tb = [e for e in ev[g] if e["us"] == "1" and e["event"] == "built" and e["kind"] == "TOWER" and e["cause"] == "free"]
        tb.sort(key=lambda e: int(e["t"]))
        if len(tb) < 1:
            continue
        t1, s1 = int(tb[0]["t"]), tb[0]["site"]
        t2 = int(tb[1]["t"]) if len(tb) > 1 else 999
        s2 = tb[1]["site"] if len(tb) > 1 else None
        c = next((int(r["t"]) for r in rows if int(r["k250"]) > 0), 999)
        k800 = next((int(r["t"]) for r in rows if int(r["k800"]) > 0), 999)
        kboard = next((int(r["t"]) for r in rows if int(r["eKnights"]) > 0), 999)
        rel = sorted(int(w["t"]) for w in wv[g] if w["us"] == "0" and w["type"] == "K")
        rel1 = rel[0] if rel else 999
        # top-ups of tower 1 between its build and the second tower's build
        pumps = [r for r in rows if t1 < int(r["t"]) < t2 and r["cmd"] == "B" and r["site"] == s1 and r["what"] == "TOWER" and r["touch"] == s1]
        npump = len(pumps)
        # pumps before she first leaves it
        leave = None
        for r in rows:
            t = int(r["t"])
            if t <= t1:
                continue
            if not (r["cmd"] == "B" and r["site"] == s1 and r["what"] == "TOWER"):
                leave = t
                break
        pre = [r for r in pumps if leave is None or int(r["t"]) < leave]
        hp_leave = int(pre[-1]["touchHp"]) + 100 if pre else 200
        Tc = next((int(r["T"]) for r in rows if int(r["t"]) == c), None)
        kd49 = sum(int(r["kd"]) for r in rows if int(r["t"]) < 50)
        kd99 = sum(int(r["kd"]) for r in rows if int(r["t"]) < 100)
        # what she does between leave and t2
        games.append(dict(g=g, t1=t1, t2=t2, c=c, k800=k800, kboard=kboard, rel1=rel1, npre=len(pre), npump=npump, leave=leave if leave else 999,
                          hp_leave=hp_leave, Tc=Tc, kd49=kd49, kd99=kd99, n=len(rows)))
    print("probe", probe, "games with an own tower:", len(games))
    con = [x for x in games if x["c"] < 50]
    print("first contact before turn 50:", len(con))
    for name, sel in (("T<=1 at first contact", [x for x in con if x["Tc"] is not None and x["Tc"] <= 1]),
                      ("T>=2 at first contact", [x for x in con if x["Tc"] is not None and x["Tc"] >= 2])):
        print("\n==", name, "n", len(sel), "kd0-49 %.2f +- %.2f" % (mean([x["kd49"] for x in sel]), se([x["kd49"] for x in sel])))
        for k in ("t1", "npre", "hp_leave", "leave", "t2", "c", "rel1", "kboard", "k800"):
            v = [x[k] for x in sel if x[k] < 900]
            print("   %-9s mean %.2f  (n %d)" % (k, mean(v), len(v)))
    # lead of the second tower over the contact: t2 - c (negative = stands before)
    print("\n== second tower's build turn less first contact turn (lead = c - t2), all games with a contact before 50")
    buckets = defaultdict(list)
    for x in con:
        lead = x["c"] - x["t2"]
        b = "after contact (lead<=0)" if lead <= 0 else "1-2 before" if lead <= 2 else "3-4 before" if lead <= 4 else "5+ before"
        buckets[b].append(x)
    for b in ("after contact (lead<=0)", "1-2 before", "3-4 before", "5+ before"):
        v = buckets[b]
        if v:
            print("  %-24s n %3d  kd0-49 %.2f +- %.2f   pumps before leaving %.2f  hp at leave %.0f  leave turn %.1f  release %.1f"
                  % (b, len(v), mean([x["kd49"] for x in v]), se([x["kd49"] for x in v]), mean([x["npre"] for x in v]),
                     mean([x["hp_leave"] for x in v]), mean([x["leave"] for x in v]), mean([x["rel1"] for x in v if x["rel1"] < 900])))
    # the advance needed for a lead of L turns and whether the spent top-ups pay for it
    target = {"5+ before": None}
    cls_mean = {b: mean([x["kd49"] for x in buckets[b]]) for b in buckets}
    print("\nclass means:", {k: round(v, 2) for k, v in cls_mean.items()})
    for L in (1, 3, 5):
        for keep in (0, 1, 2, 3):
            conv = 0
            vis = 0
            saved = 0.0
            for x in con:
                lead = x["c"] - x["t2"]
                if lead >= L:
                    continue
                a = L - lead  # turns the second tower must come sooner
                if x["npre"] - a >= keep:
                    conv += 1
                    # were the knights on the board when she would have had to leave?
                    if x["kboard"] <= x["leave"] - a:
                        vis += 1
            print("  lead>=%d wanted, keeping >=%d top-ups: convertible games %3d of %d (%.0f %% of all %d); knights on the board at the earlier leave turn in %3d"
                  % (L, keep, conv, len(con), 100.0 * conv / len(games), len(games), vis))
    # expected HP by moving games between classes (class means, correlational)
    def cls(lead):
        return "after contact (lead<=0)" if lead <= 0 else "1-2 before" if lead <= 2 else "3-4 before" if lead <= 4 else "5+ before"
    print("\n== expected kd0-49 per game if every convertible game got a lead of L (class means, correlational; all games as the base)")
    for L in (3, 5):
        for keep in (1, 2, 3):
            for need_vis in (False, True):
                d = []
                for x in games:
                    if x["c"] >= 50:
                        d.append(0.0)
                        continue
                    lead = x["c"] - x["t2"]
                    if lead >= L:
                        d.append(0.0)
                        continue
                    a = L - lead
                    ok = x["npre"] - a >= keep and (not need_vis or x["kboard"] <= x["leave"] - a)
                    d.append(cls_mean[cls(L)] - cls_mean[cls(lead)] if ok else 0.0)
                lo, hi = boot(d)
                print("  L=%d keep>=%d visible=%s: %.2f HP a game (%.2f..%.2f), games changed %d"
                      % (L, keep, need_vis, mean(d), lo, hi, sum(1 for v in d if v != 0)))
    # distribution of the advance needed among after-contact games
    print("\n== after-contact games: turns the second tower stands after the first contact, top-ups before leaving")
    v = buckets["after contact (lead<=0)"]
    dist = defaultdict(int)
    for x in v:
        dist[min(8, x["t2"] - x["c"])] += 1
    print("  t2 - c:", dict(sorted(dist.items())))
    dist = defaultdict(int)
    for x in v:
        dist[x["npre"]] += 1
    print("  top-ups before leaving:", dict(sorted(dist.items())))
    dist = defaultdict(int)
    for x in v:
        dist[min(12, max(-3, x["leave"] - x["kboard"]))] += 1
    print("  leave turn less first turn with enemy knights on the board:", dict(sorted(dist.items())))
    dist = defaultdict(int)
    for x in v:
        dist[min(12, max(-3, x["c"] - x["leave"]))] += 1
    print("  contact turn less leave turn:", dict(sorted(dist.items())))


main()
