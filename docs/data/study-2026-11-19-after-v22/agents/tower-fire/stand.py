"""The rule "safe stand" (SAFE_STAND) under its parameter values: the margin a safe point keeps from the enemy towers' ranges
(0, 30, 60, or the range the tower would have at 800 HP) and the reach (the most steps to the safe point), on the play's stands
in range with no enemy knight within 250 (fire.py's definitions and counterfactual); and the stands' towers: at 700 HP or
more (the top-up is worth nothing there) or below.

Usage (from the repository root of the worktree; reads the raw replays from the main checkout):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/tower-fire/stand.py OUT.txt
Only the games where the probe has a turn of ours in an enemy tower's range (eTow > 0) are scanned (the others have no stand
in range).
"""
import math
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import board as B  # noqa: E402
import fire as F  # noqa: E402

A = F.A


def max_range(v, j):
    return math.sqrt((800 * 1000 + math.pi * v.sr[j] ** 2) / math.pi)


def safe_points(v, site, margin):
    out = []
    for (x, y) in B.ring_points(v, site):
        bad = False
        for j in range(v.n):
            if not B.enemy_tower(v, j):
                continue
            r = max_range(v, j) if margin == "max" else v.trange[j] + margin
            if B.d2(v.sx[j], v.sy[j], x, y) < r * r:
                bad = True
                break
        if not bad:
            out.append((x, y))
    return out


def nearest(v, site, margin):
    best = None
    for (x, y) in safe_points(v, site, margin):
        dd = math.sqrt(B.d2(x, y, v.qx, v.qy))
        if best is None or dd < best:
            best = dd
    return None if best is None else int(math.ceil(best / 60.0))


def fire_at(etowers, x, y):
    s = 0
    for (ex, ey, rng, mx) in etowers:
        dd = math.sqrt((ex - x) ** 2 + (ey - y) ** 2)
        if dd < rng:
            s += 1 + int((rng - dd) / 200)
    return s


def simulate(rows, margin, reach):
    """The stand replayed with the rule (inferred): each turn, while her position lies in a range of that turn, she walks
    (60 a turn, straight) to the nearest ring point of the tower outside every range plus the margin (the turn's ranges)
    within reach; the turn's fire is the recorded one where she would still be in range, else none (a turn the enemy tower
    shot a creep stays without fire). Returns (HP taken, turns she moved)."""
    x, y = rows[0]["q"]
    taken, moved = 0.0, 0
    for r in rows:
        et = r["etowers"]
        if fire_at(et, x, y) > 0:
            best = None
            for (px, py) in r["ring"]:
                bad = False
                for (ex, ey, rng, mx) in et:
                    lim = mx if margin == "max" else rng + margin
                    if (ex - px) ** 2 + (ey - py) ** 2 < lim * lim:
                        bad = True
                        break
                if bad:
                    continue
                dd = math.sqrt((px - x) ** 2 + (py - y) ** 2)
                if dd <= reach * 60 and (best is None or dd < best[0]):
                    best = (dd, px, py)
            if best is not None:
                dd, px, py = best
                if dd <= 60:
                    x, y = px, py
                else:
                    x, y = x + (px - x) * 60 / dd, y + (py - y) * 60 / dd
                moved += 1
        if r["td"] > 0 and fire_at(et, x, y) > 0:
            taken += min(r["td"], fire_at(et, x, y))
    return taken, moved


def main():
    out = sys.argv[1]
    main_dir = F.main_checkout()
    games = F.P.play()
    pick = [g for g in games if any(int(r["eTow"]) > 0 for r in g["ts"])]
    margins = (0, 30, 60, "max")
    reaches = (1, 2, 3, 5)
    runs = []   # (g, [rows with the steps per margin])
    import cgframes as CF
    import attrib as AT
    for g in pick:
        d = CF.decode(F.raw_path(main_dir, g))
        seat = g["seat"]
        tdr = {int(r["t"]): A.fnum(r["td"]) for r in g["ts"]}
        dead = -1
        cur = None
        for v in B.views(d, seat, g["ver"]):
            q0, _ = CF.lines(d["frames"][v.t + 1]["cmds"][seat])
            c = AT.parse(q0)
            lab, det = AT.attribute(v, c, dead)
            if lab.startswith("DEAD_MINE start"):
                dead = AT.dead_mine_site(v)
            elif lab.startswith("DEAD_MINE"):
                if c and c[0] == "BUILD" and c[1] == v.touched:
                    dead = -1
            else:
                dead = -1
            stand = c is not None and c[0] == "BUILD" and v.touched >= 0 and c[1] == v.touched and B.own_tower(v, v.touched)
            ok = stand and B.enemy_towers_at(v, v.qx, v.qy) and det["threat"] == 0
            if ok:
                r = {"t": v.t, "td": tdr.get(v.t, 0.0), "tower": v.touched, "thp": v.thp[v.touched], "label": lab,
                     "steps": {m: nearest(v, v.touched, m) for m in margins}, "q": (v.qx, v.qy),
                     "etowers": [(v.sx[j], v.sy[j], v.trange[j], max_range(v, j)) for j in range(v.n) if B.enemy_tower(v, j)],
                     "ring": B.ring_points(v, v.touched)}
                if cur is not None and cur[1] == v.touched and cur[2][-1]["t"] == v.t - 1:
                    cur[2].append(r)
                else:
                    cur = (g, v.touched, [r])
                    runs.append(cur)
            else:
                cur = None
    L = ["The rule SAFE_STAND by its parameters (docs/data/study-2026-11-19-after-v22/agents/tower-fire/stand.py): %d games scanned (an own turn in range in the probe)." % len(pick)]
    allr = [r for run in runs for r in run[2]]
    L.append("stands in range with no knight within 250: %d in %d games, %d turns, %.0f HP; the tower at 700 HP or more on %d turns (%.0f HP), below on %d (%.0f HP)" % (
        len(runs), len(set(run[0]["gid"] for run in runs)), len(allr), sum(r["td"] for r in allr), sum(1 for r in allr if r["thp"] >= 700),
        sum(r["td"] for r in allr if r["thp"] >= 700), sum(1 for r in allr if r["thp"] < 700), sum(r["td"] for r in allr if r["thp"] < 700)))
    L.append("by the rule that chose the stand: %s" % ", ".join("%s %d turns (%.0f HP)" % (k, n, sum(r["td"] for r in allr if F.group(r["label"]) == k))
                                                          for k, n in Counter(F.group(r["label"]) for r in allr).most_common()))
    need = {g["gid"]: (-g["margin"] + (0 if g["seat"] == 0 else 1)) for g in games if g["race_lost"]}
    L.append("")
    L.append("margin, reach: stands acted on (of %d), their turns, HP saved (the fire from the arrival on), games with HP saved, lost races turned" % len(runs))
    for m in margins:
        for k in reaches:
            acted, turns, saved = 0, 0, Counter()
            for g, tw, rows in runs:
                st = rows[0]["steps"][m]
                if st is None or st > k:
                    continue
                acted += 1
                turns += len(rows)
                saved[g["gid"]] += sum(r["td"] for r in rows[st - 1:])
            turned = sorted(gid for gid, x in saved.items() if gid in need and x >= need[gid] and x > 0)
            L.append("  margin %-4s reach %d: %2d stands, %3d turns, %3.0f HP saved in %2d games; races turned %d %s" % (
                m, k, acted, turns, sum(saved.values()), sum(1 for x in saved.values() if x > 0), len(turned), turned))
    L.append("")
    L.append("replayed turn by turn with the recorded ranges (simulate(): she moves again whenever the range grows over her): HP taken on the stands (of %.0f), turns moved, HP saved by game, lost races turned" % sum(r["td"] for r in allr))
    for m in margins:
        for k in (2, 3):
            taken, moved, saved = 0.0, 0, Counter()
            for g, tw, rows in runs:
                t_, mv = simulate(rows, m, k)
                taken += t_
                moved += mv
                saved[g["gid"]] += sum(r["td"] for r in rows) - t_
            turned = sorted(gid for gid, x in saved.items() if gid in need and x >= need[gid] and x > 0)
            L.append("  margin %-4s reach %d: HP taken %3.0f (saved %3.0f in %2d games), turns moved %3d; races turned %d %s" % (
                m, k, taken, sum(saved.values()), sum(1 for x in saved.values() if x > 0), moved, len(turned), turned))
    L.append("")
    L.append("the steps to the nearest safe point of the stand's tower at the stand's first turn, by margin: %s" % "; ".join(
        "%s: %s" % (m, dict(sorted(Counter(run[2][0]["steps"][m] if run[2][0]["steps"][m] is not None else -1 for run in runs).items()))) for m in margins))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
