"""The critic's extra checks behind the ranking: (1) the v19 mirror's late standoff (the close-races report's claim that
the direct match can show a late rule), from the local probe in the main checkout; (2) what else differs between the
opponents' pairs and singles inside the offense report's cells (the spawn's turn, the distance, our towers' HP, how
forward the barracks stand), from the offense analyst's releases.csv.

Usage (from the worktree's root):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/critic/check_extra.py MIRROR_PROBE_DIR CACHE_DIR OUT.txt
MIRROR_PROBE_DIR: <main checkout>/replays/bench/study-2026-11-17-next-candidate/probe/v19-vs-v19 (ArenaProbe local:
the game id is seed * 10 + A's seat, us=1 is bot A; games.csv has won and draw; an equal score is a draw locally).
"""
import csv
import importlib.util
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("critic_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
mean, mci, f = C.mean, C.mci, C.f


def main():
    mdir, cache, out = sys.argv[1], sys.argv[2], sys.argv[3]
    L = ["The critic's extra checks (check_extra.py)", ""]
    games = {}
    with open(os.path.join(mdir, "games.csv"), newline="", encoding="utf-8") as h:
        for r in csv.DictReader(h):
            games[int(r["gid"])] = r
    hp = defaultdict(dict)
    with open(os.path.join(mdir, "turns.csv"), newline="", encoding="utf-8") as h:
        for r in csv.DictReader(h):
            t = int(r["t"])
            if t in (199, 249) or t >= 200:
                hp[(int(r["gid"]), r["us"])][t] = r
    waves = defaultdict(list)
    with open(os.path.join(mdir, "waves.csv"), newline="", encoding="utf-8") as h:
        for r in csv.DictReader(h):
            if r["us"] == "1" and r["type"] == "K":
                waves[int(r["gid"])].append(r)
    rows = defaultdict(list)
    for gid, gm in games.items():
        if int(gm["turns"]) < 250:
            continue
        a, b = hp.get((gid, "1"), {}), hp.get((gid, "0"), {})
        if 199 not in a or 199 not in b:
            continue
        m = f(a[199]["hpAfter"]) - f(b[199]["hpAfter"])
        k = "ahead" if m > 0 else "level" if m == 0 else "1-2" if m >= -2 else "3-5" if m >= -5 else "6-10" if m >= -10 else "11+"
        score = f(gm["won"]) + 0.5 * f(gm["draw"])
        rel = [w for w in waves[gid] if int(w["t"]) >= 200]
        dealt = sum(f(b[t]["kd"]) for t in range(200, 250) if t in b)
        taken = sum(f(a[t]["kd"]) for t in range(200, 250) if t in a)
        rows[k].append((score, len(rel), sum(f(w["damage"]) for w in rel), dealt, taken))
    L.append("== X1. the v19 mirror (%d games): races by our margin after turn 199 (the score: a draw counts a half)" % len(games))
    for k in ("ahead", "level", "1-2", "3-5", "6-10", "11+"):
        xs = rows.get(k, [])
        if xs:
            L.append("  %-6s %3d races: score %.2f; our releases on 200-249 %.2f, their window damage %.2f a release; HP dealt on 200-249 %.2f, taken %.2f" % (
                k, len(xs), mean(x[0] for x in xs), mean(x[1] for x in xs), sum(x[2] for x in xs) / max(1, sum(x[1] for x in xs)), mean(x[3] for x in xs), mean(x[4] for x in xs)))
    L.append("")
    # (2) pairs against singles: what else differs
    S = C.sets()
    rel = defaultdict(list)
    with open(os.path.join(cache, "releases.csv"), newline="", encoding="utf-8") as h:
        for r in csv.DictReader(h):
            rel[(r["set"], int(r["gid"]), int(r["side"]))].append(r)
    cells = defaultdict(lambda: {"pair": [], "single": []})
    for g in S["play"]:
        by = defaultdict(list)
        for r in rel.get((g["ver"], g["gid"], 1 - g["seat"]), []):
            by[int(r["spawn"])].append(r)
        for sp, x in by.items():
            if sp < 30:
                continue
            if len(x) == 1 and int(x[0]["n"]) == 4:
                kind = "single"
            elif len(x) == 2 and all(int(r["n"]) == 4 for r in x) and abs(f(x[0]["d0"]) - f(x[1]["d0"])) < 200:
                kind = "pair"
            else:
                continue
            cov = f(x[0]["qcov0"])
            cb = "0-1" if cov < 2 else "2" if cov < 3 else "3+"
            etw = f(x[0]["etw0"])
            cells[(g["opp"] or "(boss)", cb)][kind].append({
                "spawn": sp, "d0": mean(f(r["d0"]) for r in x), "thp": f(x[0]["ethp0"]) / etw if etw else None, "etw": etw,
                "fwd": max(f(r["fwd"]) for r in x), "dmg": sum(f(r["dmg"]) for r in x) / (4.0 * len(x))})
    use = {k: v for k, v in cells.items() if v["pair"] and len(v["single"]) >= 3}
    L.append("== X2. the opponents' pairs and singles inside the offense report's cells (player x our cover, a pair and 3 singles or more), means weighted by the cell's pairs")
    w = sum(len(v["pair"]) for v in use.values())
    for key in ("spawn", "d0", "thp", "etw", "fwd", "dmg"):
        pm = sum(len(v["pair"]) * mean(x[key] for x in v["pair"]) for v in use.values()) / w
        sm = sum(len(v["pair"]) * mean(x[key] for x in v["single"]) for v in use.values()) / w
        L.append("  %-6s pairs %.3f, singles %.3f" % (key, pm, sm))
    allp = [x for v in use.values() for x in v["pair"]]
    L.append("  %d pairs in %d cells; pairs whose farther barracks stands at fwd >= 0.35 (both forward of the 35 %% line is not known): %d; from below 750 both: %d" % (
        len(allp), len(use), sum(1 for x in allp if x["fwd"] >= 0.35), sum(1 for x in allp if x["d0"] < 750)))
    C.write(out, L)


if __name__ == "__main__":
    main()
