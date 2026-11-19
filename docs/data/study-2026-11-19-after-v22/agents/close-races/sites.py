"""Where a late forward knight barracks could stand in the play's Gold races (class neither): the free sites outside the
enemy towers' ranges and their distance to the enemy queen, against the distance of our nearest knight barracks; and how
close the enemy queen comes to our barracks in the last 50 turns.

Usage (from the repository root of the worktree; the raw replays are read from the main checkout):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/close-races/sites.py OUT.txt

- The sites: the first frame of the recorded replay (CG's entity module): the obstacle sprites (image LC_*) are created
  in site order, entity id = site id + the first sprite's id; x, y as drawn, the radius as the sprite's scale times 110
  (checked against the probe's event coordinates for every game: the count of mismatches is printed).
- A site is free on a turn when no structure of either player stands on it (the probe's built / lost events of both
  sides before the turn).
- An enemy tower's HP: 200 on the turn it is built, +100 (at most 800) on each turn the enemy queen's BUILD TOWER names
  the tower she touches, -4 a turn after each turn (TOWER_MELT_RATE; no giants in this class); its range
  sqrt((HP * 1000 + pi r^2) / pi) (Rules.actStructure). Our knights do not damage towers.
- The late forward site on turn t: the free site nearest the enemy queen whose centre lies outside every enemy tower's
  range; its distance to her against our nearest standing knight barracks' (late.py's barracks_at).
"""
import importlib.util
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("close_races_opp", os.path.join(HERE, "opponents.py"))
OP = importlib.util.module_from_spec(_s)
_s.loader.exec_module(OP)
LT, T, P, A = OP.LT, OP.T, OP.P, OP.A
f = A.fnum
mean, ci = T.mean, T.ci
RAW = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/arena/%s/gold/upload-%02d/games/%d.json"
SPRITE = re.compile(r"U (\d+) 1 [^\"]*?i LC_\d+[^\"]*")


def sites_of(g):
    path = RAW % (g["ver"], g["upload"], g["gid"])
    d = json.load(open(path, encoding="utf-8"))
    view = d["frames"][0]["view"]
    found = {}
    for m in SPRITE.finditer(view):
        s = m.group(0)
        eid = int(m.group(1))
        x = re.search(r" x (-?\d+)", s)
        y = re.search(r" y (-?\d+)", s)
        sx = re.search(r" sx ([\d.]+)", s)
        if x and y and sx:
            found[eid] = (float(x.group(1)), float(y.group(1)), round(float(sx.group(1)) * 110))
    if not found:
        return None
    base = min(found)
    return {eid - base: v for eid, v in found.items()}


def check(g, sites, oev):
    bad = 0
    for e in list(g["ev"]) + oev.get(g["gid"], []):
        s = sites.get(int(e["site"]))
        if s is None or abs(s[0] - f(e["x"])) > 1 or abs(s[1] - f(e["y"])) > 1:
            bad += 1
    return bad


def occupancy(g, oev, n):
    """turn -> set of occupied site ids (before the turn); and turn -> {site: hp} of the enemy towers (before the turn)."""
    evs = sorted(list(g["ev"]) + oev.get(g["gid"], []), key=lambda e: (int(e["t"]), 0 if e["event"] == "lost" else 1))
    occ = {}
    etow = {}
    out_occ, out_tow = [], []
    k = 0
    for t in range(n):
        while k < len(evs) and int(evs[k]["t"]) < t:
            e = evs[k]
            site = int(e["site"])
            if e["event"] == "lost":
                occ.pop(site, None)
                etow.pop(site, None)
            else:
                occ[site] = (e["us"], e["kind"])
                etow.pop(site, None)
                if e["us"] == "0" and e["kind"] == "TOWER":
                    etow[site] = 200 - 4
            k += 1
        out_occ.append(set(occ))
        out_tow.append(dict(etow))
        # the enemy queen's top-up on turn t, then the melt of every enemy tower after the turn
        q = g["op"][t]
        if q["cmd"] == "B" and q["what"] == "TOWER" and q["site"] == q["touch"] and int(q["site"]) in etow:
            etow[int(q["site"])] = min(800, etow[int(q["site"])] + 100)
        for s in list(etow):
            etow[s] -= 4
    return out_occ, out_tow


def rng(hp, r):
    return math.sqrt(max(0.0, hp * 1000 + math.pi * r * r) / math.pi)


def forward_site(g, sites, occ, tow, t):
    q = g["op"][t]
    ex, ey = f(q["qx"]), f(q["qy"])
    best, bd = None, None
    for i, (x, y, r) in sites.items():
        if i in occ[t]:
            continue
        if any(math.hypot(x - sites[j][0], y - sites[j][1]) < rng(hp, sites[j][2]) for j, hp in tow[t].items() if j in sites):
            continue
        d = math.hypot(x - ex, y - ey)
        if bd is None or d < bd:
            best, bd = i, d
    return best, bd


def main():
    out = sys.argv[1]
    p = P.play()
    nei = [T.enrich(g) for g in p if T.neither(g)]
    races = [g for g in nei if g["race"]]
    oev = OP.their_events()
    L = ["Where a late forward knight barracks could stand (docs/data/study-2026-11-19-after-v22/agents/close-races/sites.py): the races of class neither, %d." % len(races)]
    rows = []
    mism, nos, hp_ok, hp_n = 0, 0, 0, 0
    for g in races:
        sites = sites_of(g)
        if not sites:
            nos += 1
            continue
        mism += check(g, sites, oev)
        g["bars"] = LT.barracks_at(g)
        occ, tow = occupancy(g, oev, len(g["ts"]))
        for t in range(1, len(g["ts"])):
            hp_n += 1
            hp_ok += 1 if sum(tow[t].values()) == f(g["op"][t]["thpSum"]) and len(tow[t]) == f(g["op"][t]["T"]) else 0
        for t in (150, 175, 200, 225):
            s, d = forward_site(g, sites, occ, tow, t)
            bd = LT.bar_dist(g, g["bars"], t)
            q = g["ts"][t]
            walk = math.hypot(sites[s][0] - f(q["qx"]), sites[s][1] - f(q["qy"])) if s is not None else None
            rows.append((g, t, d, bd, walk, len(tow[t]), mean(rng(hp, sites[j][2]) for j, hp in tow[t].items() if j in sites) if tow[t] else None))
    L.append("  replays without sites %d; event coordinates off the parsed sites: %d; the enemy towers' reconstructed HP (count and sum) equal to the probe's T and thpSum on %d of %d turns" % (
        nos, mism, hp_ok, hp_n))
    L += ["", "== 1. on turns 150, 175, 200 and 225: the nearest free site outside the enemy towers' ranges, its distance to the enemy queen, against our nearest knight barracks'"]
    for name, sel in (("lost, behind 1-2 after 199", lambda g: not g["won"] and 1 <= g["d"][199] <= 2), ("lost, behind 3-5 after 199", lambda g: not g["won"] and 3 <= g["d"][199] <= 5),
                      ("lost, behind 6+ after 199", lambda g: not g["won"] and g["d"][199] >= 6), ("won races", lambda g: g["won"])):
        for t in (150, 175, 200, 225):
            sub = [r for r in rows if r[1] == t and sel(r[0])]
            if not sub:
                continue
            ds = [r[2] for r in sub if r[2] is not None]
            bds = [r[3] for r in sub if r[3] is not None]
            gain = [r[3] - r[2] for r in sub if r[2] is not None and r[3] is not None]
            L.append("  %-28s turn %d: %3d games; the forward site from her: median %.0f, below 700 in %d, below 600 in %d; our nearest barracks from her: median %.0f; "
                     "the site nearer than our barracks by 200 or more in %d (by %s); no site in %d; our queen's walk to it %.0f; enemy towers %.2f, their mean range %.0f" % (
                         name, t, len(sub), sorted(ds)[len(ds) // 2] if ds else float("nan"), sum(1 for x in ds if x < 700), sum(1 for x in ds if x < 600),
                         sorted(bds)[len(bds) // 2] if bds else float("nan"), sum(1 for x in gain if x >= 200), OP.quart(x for x in gain if x >= 200),
                         sum(1 for r in sub if r[2] is None), mean(r[4] for r in sub), mean(r[5] for r in sub), mean(r[6] for r in sub)))
    L += ["", "== 2. the enemy queen within reach of our nearest knight barracks on turns 200-249 (share of turns)"]
    for name, sel in (("lost, behind 1-2 after 199", lambda g: not g["won"] and 1 <= g["d"][199] <= 2), ("lost, behind 3-5 after 199", lambda g: not g["won"] and 3 <= g["d"][199] <= 5),
                      ("lost, behind 6+ after 199", lambda g: not g["won"] and g["d"][199] >= 6), ("won races", lambda g: g["won"])):
        gs = [g for g in races if sel(g) and "bars" in g]
        ds = [LT.bar_dist(g, g["bars"], t) for g in gs for t in range(200, 250)]
        ds = [x for x in ds if x is not None]
        per = [sum(1 for t in range(200, 250) if (LT.bar_dist(g, g["bars"], t) or 9999) < 600) for g in gs]
        L.append("  %-28s %3d games: below 500 %.0f %%, 500-599 %.0f %%, 600-699 %.0f %%, 700-899 %.0f %%, 900+ %.0f %%; games with a turn below 600: %d (%.1f turns a game)" % (
            name, len(gs), 100.0 * sum(1 for x in ds if x < 500) / len(ds), 100.0 * sum(1 for x in ds if 500 <= x < 600) / len(ds),
            100.0 * sum(1 for x in ds if 600 <= x < 700) / len(ds), 100.0 * sum(1 for x in ds if 700 <= x < 900) / len(ds), 100.0 * sum(1 for x in ds if x >= 900) / len(ds),
            sum(1 for x in per if x > 0), mean(per)))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
