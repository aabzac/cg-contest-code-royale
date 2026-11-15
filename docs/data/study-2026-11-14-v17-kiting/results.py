"""v17's Gold games beside v16's (2026-11-14): the results, the queen's deaths and whether the two fields compare
(README check 7), and the local column of the results.

Input (written by docs/data/study-2026-11-14-v17-kiting/probe.sh; gitignored, under replays/study/gold-v17-2026-11-14):
  probe-v17/, probe-v16/   ArenaProbe's turns.csv and waves.csv (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java,
                           whose javadoc defines the columns) on the 270 placement games of each version, both seats traced,
                           "us" = 1 on our rows;
  local-<bot>-vs-<opp>/    the same probe on local games, bot v17 or v16 against v16, rival1, rival and field (200 maps
                           1 + 397 k, both seats; game id = seed * 10 + our seat); games.csv: won, draw, turns, score (our
                           queen's HP at the end), oppScore;
  probe-run.log            which local runs have finished (a line "local <bot> vs <opp>: 200 maps -> ...") and whether the
                           whole run has (the sha256sum lines, the last listing local-v16-vs-field/turns.csv);
from docs/data: the manifests arena-<agent>-games-2026-11-14.json (seat, the opponent's pseudo, agent and rating at the
fetch, ranks, scores, frames) and the placement snapshots arena-<agent>-placement-2026-11-14.json (the placement's games:
all 90 of each manifest); and the rating model of tools/arena_compare.py after v17's third placement:
../../../replays/arena/v17/gold/upload-03/checks/arena-compare.json, leagues.gold (the fitted scale, each label's and each
upload's performance rating).

Definitions:
  won            by the manifest's ranks, as tools/arena_compare.py counts (a game with equal scores is a win for the player
                 CG ranks first: player 0 in every known case, docs/rules/inferred.md); S counts an equal score as 1/2;
  score          CG's score of a seat: the queen's HP at the end, 0 when she is dead, -1 when the referee removed the player;
  queen death    our queen at 0 HP or less after the last traced turn (the probe; cross-checked with our score 0); a kill
                 the same for the opponent's queen; both on one turn count as both;
  race           both queens alive after turn 249 (250 traced turns); a lost race is a race lost by the ranks, its margin
                 the opponent's score less ours, "close" when the margin is 10 HP or less (a margin 0 is an equal score);
  contact turn   an enemy knight within 250 of our queen (k250 > 0): the rollout's trigger (KITE_RANGE 250; it then acts
                 when the defence rule builds nothing, and its step is a MOVE);
  death window   the 30 turns ending with the death turn D (t = D-29..D): the HP lost to knights (kd) and to towers (td),
                 the contact turns, the contact turns with a MOVE, the HP lost to knights on contact turns, split by the
                 turn's command (a MOVE: a kiting step, the rollout's in v17, v08's static one in v16; a BUILD: the
                 defence rule, the touch rule or a walk to a site);
  phases         turns 0-24, 25-49, 50-74, 75-99, 100-149, 150-199, 200-249 (the proxy's phases); a phase's hazard is its
                 deaths over the games with both queens alive at its start;
  rating bands   the opponent's rating at the fetch: below 17, 17-20, 20-22, 22 and up (the v16 study's bands);
  the field      the opponent's rating at the fetch; the starting HP (both queens start equal; our row at turn 0); our
                 seat; the opponent's first knight release (waves.csv, us = 0, type K: its turn, and dist, the distance
                 from the releasing barracks to our queen) and its knight releases before turn 50; the opponent's income on
                 its turns.csv row at turn 50 and 100 (the games that reach the turn); the opponents met by both versions
                 (by pseudo; by agent id when the same program).
Uncertainty: a bootstrap over games resampled within each version (2000 resamples, seed 1; boot_diff of
docs/data/study-2026-11-14-v16-mines/measure.py, imported), 95 % intervals of v17 less v16; the death-window measures
resample the deaths; the common-opponent pairs resample the opponents. Local: v17 and v16 against the same opponent on
the same map and seat (game id), the paired difference per map (both seats averaged) as mean +- 1.96 SD / sqrt(maps), the
P2 convention (docs/local-screen.md). Rating model: P(win) = 1 / (1 + exp(-(R - s) / scale)), s the opponent's rating at
the fetch, R the version's performance rating; SD = (won - expected) / sqrt(sum p (1 - p)).

Usage (from the repository root):
  python -B -I docs/data/study-2026-11-14-v17-kiting/results.py [--dir <data dir>] [--compare <arena-compare.json>]
Defaults: replays/study/gold-v17-2026-11-14; the compare file above, then replays/arena/v17/gold/upload-03/checks/.
Output: stdout (results.txt beside this file). Local runs not yet finished are reported as pending.
"""
import importlib.util
import json
import math
import os
import random
import re
import statistics
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("v16_measure", os.path.join(HERE, "..", "study-2026-11-14-v16-mines", "measure.py"))
_v16 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_v16)
boot_diff = _v16.boot_diff

AGENTS = {"v16": (6881398, 6881967, 6882053), "v17": (6882833, 6882862, 6882887)}
NAMES = ("v16", "v17")
BANDS = (("below 17", -99, 17), ("17-20", 17, 20), ("20-22", 20, 22), ("22 and up", 22, 99))
PHASES = ((0, 25), (25, 50), (50, 75), (75, 100), (100, 150), (150, 200), (200, 250))
HP_BINS = ((25, 40), (45, 60), (65, 80), (85, 100))
LOCAL_OPP = ("v16", "rival1", "rival", "field")
WINDOW = 30
TURN_COLS = {"gid": int, "us": int, "t": int, "hp": int, "hpAfter": int, "kd": int, "td": int, "income": int, "k250": int, "cmd": str}
WAVE_COLS = {"gid": int, "us": int, "t": int, "type": str, "dist": int}


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / float(len(xs)) if xs else float("nan")


def fmean(xs):
    return sum(xs) / float(len(xs))


def read_cols(path, cols):
    """The named columns of a probe csv (the probe writes no quoted fields), converted as cols says."""
    with open(path, encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split(",")
        idx = [(c, header.index(c), conv) for c, conv in cols.items()]
        out = []
        for line in f:
            p = line.rstrip("\n").split(",")
            out.append({c: conv(p[i]) for c, i, conv in idx})
    return out


def group(rows):
    d = {}
    for r in rows:
        d.setdefault((r["gid"], r["us"]), []).append(r)
    for v in d.values():
        v.sort(key=lambda r: r["t"])
    return d


def iv(a, b, digits=1, scale=1.0, stat=None):
    """'x -> y | d (lo..hi)' for per-game values of v16 (a) and v17 (b); None values are left out."""
    a = [scale * x for x in a if x is not None]
    b = [scale * x for x in b if x is not None]
    stat = stat or fmean
    lo, hi = boot_diff(a, b, stat)
    f = "%%.%df" % digits
    g = "%%+.%df" % digits
    return "%s → %s | %s (%s..%s)" % (f % stat(a), f % stat(b), g % (stat(b) - stat(a)), g % lo, g % hi)


# ---------------------------------------------------------------- the arena games
def manifest_games(name):
    out = {}
    for upload, agent in enumerate(AGENTS[name], 1):
        snap = json.load(open(os.path.join("docs", "data", "arena-%d-placement-2026-11-14.json" % agent), encoding="utf-8"))
        keep = {g["gameId"] for g in snap["battles"]["games"] if g["done"]}
        m = json.load(open(os.path.join("docs", "data", "arena-%d-games-2026-11-14.json" % agent), encoding="utf-8"))
        n = 0
        for g in m["games"]:
            if g["gameId"] not in keep:
                continue
            n += 1
            s = g["seat"]
            me, opp = g["ranks"][s], g["ranks"][1 - s]
            out[g["gameId"]] = {"gid": g["gameId"], "upload": upload, "agent": agent, "seat": s, "opp": g["opponent"]["pseudo"],
                                "oppAgent": g["opponent"]["agentId"], "rating": g["opponent"]["ratingAtFetch"], "frames": g["frames"],
                                "won": 1 if me < opp else 0, "pts": 1.0 if me < opp else 0.0 if me > opp else 0.5,
                                "ourScore": g["scores"][s], "theirScore": g["scores"][1 - s], "equal": g["scores"][0] == g["scores"][1],
                                "oppRemoved": g["scores"][1 - s] < 0, "usRemoved": g["scores"][s] < 0, "player0": "us" if s == 0 else "the opponent"}
        assert n == 90 == len(keep), (name, agent, n, len(keep))
    return out


def load_arena(name, d):
    meta = manifest_games(name)
    tg = group(read_cols(os.path.join(d, "turns.csv"), TURN_COLS))
    waves = {}
    for w in read_cols(os.path.join(d, "waves.csv"), WAVE_COLS):
        waves.setdefault(w["gid"], []).append(w)
    games = []
    checks = Counter({k: 0 for k in ("length differs ((frames - 1) / 2 against the traced turns)", "our score differs from our queen's HP at the end",
                                     "their score differs from their queen's HP at the end", "death by the probe differs from our score 0",
                                     "the ranks differ from the end state")})
    for gid, m in meta.items():
        rs, ts = tg[(gid, 1)], tg[(gid, 0)]
        v = dict(m)
        v["length"] = len(rs)
        v["start"] = rs[0]["hp"]
        v["died"] = rs[-1]["hpAfter"] <= 0
        v["killed"] = ts[-1]["hpAfter"] <= 0
        v["race"] = not v["died"] and not v["killed"] and len(rs) >= 250
        v["lostRace"] = v["race"] and not v["won"]
        v["wonRace"] = v["race"] and v["won"]
        v["margin"] = m["theirScore"] - m["ourScore"] if v["race"] else None
        v["closeLost"] = v["lostRace"] and v["margin"] <= 10
        v["closeWon"] = v["wonRace"] and v["margin"] >= -10
        v["deathTurn"] = rs[-1]["t"] if v["died"] else None
        v["S"] = 0.5 if m["equal"] and not m["oppRemoved"] and not m["usRemoved"] else float(m["won"])
        # The checks of the manifest against the probe.
        checks["games"] += 1
        if (m["frames"] - 1) // 2 != len(rs):
            checks["length differs ((frames - 1) / 2 against the traced turns)"] += 1
        if not m["oppRemoved"] and not m["usRemoved"]:
            if m["ourScore"] != max(0, rs[-1]["hpAfter"]):
                checks["our score differs from our queen's HP at the end"] += 1
            if m["theirScore"] != max(0, ts[-1]["hpAfter"]):
                checks["their score differs from their queen's HP at the end"] += 1
            if v["died"] != (m["ourScore"] == 0):
                checks["death by the probe differs from our score 0"] += 1
            probe_win = (v["killed"] and not v["died"]) or (v["race"] and rs[-1]["hpAfter"] > ts[-1]["hpAfter"])
            probe_loss = (v["died"] and not v["killed"]) or (v["race"] and rs[-1]["hpAfter"] < ts[-1]["hpAfter"])
            if (probe_win and not m["won"]) or (probe_loss and m["won"]):
                checks["the ranks differ from the end state"] += 1
        if v["died"]:
            win = [r for r in rs if r["t"] >= v["deathTurn"] - WINDOW + 1]
            v["wKd"] = sum(r["kd"] for r in win)
            v["wTd"] = sum(r["td"] for r in win)
            v["wContact"] = sum(1 for r in win if r["k250"] > 0)
            v["wContactMove"] = sum(1 for r in win if r["k250"] > 0 and r["cmd"] == "M")
            v["wContactKd"] = sum(r["kd"] for r in win if r["k250"] > 0)
            v["wMoveKd"] = sum(r["kd"] for r in win if r["k250"] > 0 and r["cmd"] == "M")
            v["wBuildKd"] = sum(r["kd"] for r in win if r["k250"] > 0 and r["cmd"] != "M")
            v["wStartHp"] = win[0]["hp"]
            v["deathContact"] = rs[-1]["k250"] > 0
            v["gameKd"] = sum(r["kd"] for r in rs)
            v["gameTd"] = sum(r["td"] for r in rs)
        # The opponent's first wave and economy (the field).
        ks = sorted((w for w in waves.get(gid, []) if w["us"] == 0 and w["type"] == "K"), key=lambda w: w["t"])
        v["oppFirstT"] = ks[0]["t"] if ks else None
        v["oppFirstDist"] = ks[0]["dist"] if ks else None
        v["oppK50"] = sum(1 for w in ks if w["t"] < 50)
        v["oppFirst50"] = 1 if ks and ks[0]["t"] < 50 else 0
        tat = {r["t"]: r for r in ts}
        v["oppIncome50"] = tat[50]["income"] if 50 in tat else None
        v["oppIncome100"] = tat[100]["income"] if 100 in tat else None
        games.append(v)
    return games, checks


def stand(g):
    n = len(g)
    won = [v for v in g if v["won"]]
    lost = [v for v in g if not v["won"]]
    return ("%3d games, won %3d (%.1f %%): races %d, kills %d, other %d; lost %3d: races %d (within 10 HP %d), deaths %d, other %d; "
            "equal scores %d; opponent removed %d" % (
                n, len(won), 100.0 * len(won) / n, sum(1 for v in won if v["race"]), sum(1 for v in won if v["killed"] and not v["race"]),
                sum(1 for v in won if not v["race"] and not v["killed"]), len(lost), sum(1 for v in lost if v["race"]),
                sum(1 for v in lost if v["closeLost"]), sum(1 for v in lost if v["died"]), sum(1 for v in lost if not v["race"] and not v["died"]),
                sum(1 for v in g if v["equal"]), sum(1 for v in g if v["oppRemoved"])))


def logistic(r, s, scale):
    return 1.0 / (1.0 + math.exp(-(r - s) / scale))


def expect(games, r, scale):
    ps = [logistic(r, v["rating"], scale) for v in games]
    e = sum(ps)
    sd = math.sqrt(sum(p * (1 - p) for p in ps))
    w = sum(v["pts"] for v in games)
    return len(games), w, e, (w - e) / sd if sd else 0.0


# ---------------------------------------------------------------- the local games
def local_status(log):
    done, final = set(), False
    if os.path.exists(log):
        for line in open(log, encoding="utf-8", errors="replace"):
            m = re.match(r"local (\S+) vs (\S+): (\d+) maps -> ", line)
            if m:
                done.add((m.group(1), m.group(2)))
            if re.match(r"^[0-9a-f]{64} ", line) and "local-v16-vs-field/turns.csv" in line.replace("\\", "/"):
                final = True
    return done, final


def load_local(d):
    """gid -> {S, died, deathTurn, seed, seat} for the first-named bot's games."""
    res = {}
    for line in open(os.path.join(d, "games.csv"), encoding="utf-8").read().splitlines()[1:]:
        gid, seed, seat, won, draw, turns, score, opp = (int(x) for x in line.split(","))
        res[gid] = {"seed": seed, "seat": seat, "S": won + 0.5 * draw, "won": won, "draw": draw, "turns": turns, "score": score, "oppScore": opp}
    last = {}
    for r in read_cols(os.path.join(d, "turns.csv"), {"gid": int, "us": int, "t": int, "hpAfter": int}):
        if r["us"] == 1 and (r["gid"] not in last or r["t"] >= last[r["gid"]]["t"]):
            last[r["gid"]] = r
    bad = 0
    for gid, v in res.items():
        r = last[gid]
        v["died"] = 1 if r["hpAfter"] <= 0 else 0
        v["deathTurn"] = r["t"] if v["died"] else None
        if v["died"] != (1 if v["score"] <= 0 else 0):
            bad += 1
    return res, bad


def per_map(res, key):
    maps = {}
    for v in res.values():
        maps.setdefault(v["seed"], []).append(v[key] if not callable(key) else key(v))
    return {s: fmean(x) for s, x in maps.items() if len(x) == 2}


def ci(xs):
    n = len(xs)
    m = fmean(xs)
    sd = statistics.stdev(xs) if n > 1 else 0.0
    return m, 1.96 * sd / math.sqrt(n)


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    base = arg("--dir", os.path.join("replays", "study", "gold-v17-2026-11-14"))
    compare = arg("--compare", None)
    cfile = None
    for c in ([compare] if compare else []) + [os.path.join("..", "..", "..", "replays", "arena", "v17", "gold", "upload-03", "checks", "arena-compare.json"),
                                               os.path.join("replays", "arena", "v17", "gold", "upload-03", "checks", "arena-compare.json")]:
        if c and os.path.exists(c):
            cfile = c
            break
    gold = json.load(open(cfile, encoding="utf-8"))["leagues"]["gold"]
    scale = gold["scale"]
    rating = {k: gold["labels"][k]["performance"] for k in NAMES}
    up_rating = {u["agent"]: (u["performance"], u["performanceSe"], u["placement"]) for u in gold["uploads"]}
    data, checks = {}, {}
    for n in NAMES:
        data[n], checks[n] = load_arena(n, os.path.join(base, "probe-%s" % n))
    a, b = data["v16"], data["v17"]
    print("data: %s; rating model: %s (scale %.3f, v16 %.2f, v17 %.2f)" % (base, cfile, scale, rating["v16"], rating["v17"]))
    for n in NAMES:
        print("manifest against the probe, %s: %d games; mismatches: %s" % (n, checks[n]["games"], "; ".join(
            "%s: %d" % (k, c) for k, c in sorted(checks[n].items()) if k != "games")))

    # ------------------------------------------------------------ 1. results
    print("\n## 1. The results (the 270 placement games of each version)\n")
    for n, g in (("v16", a), ("v17", b)):
        print("- %s: %s" % (n, stand(g)))
        for u in (1, 2, 3):
            gu = [v for v in g if v["upload"] == u]
            print("  - upload %d: %s" % (u, stand(gu)))
        eq = [v for v in g if v["equal"]]
        print("  - equal scores: %s" % ("; ".join("%d (%d:%d, player 0 was %s, counted %s by the ranks)" % (
            v["gid"], v["ourScore"], v["theirScore"], v["player0"], "won" if v["won"] else "lost") for v in eq) or "none"))
    print("\n| measure | v16 → v17 | v17 less v16 (95 %) |\n| --- | --- | --- |")
    rows = [("games won, % (the ranks)", "won", 1, 100.0), ("S, % (an equal score 1/2)", "S", 1, 100.0), ("queen deaths, %", "died", 1, 100.0),
            ("enemy queens killed, %", "killed", 1, 100.0), ("games to turn 250 with both queens alive, %", "race", 1, 100.0),
            ("lost races, %", "lostRace", 1, 100.0), ("... lost by 10 HP or less, %", "closeLost", 1, 100.0), ("won races, %", "wonRace", 1, 100.0),
            ("... won by 10 HP or less, %", "closeWon", 1, 100.0), ("equal scores, %", "equal", 1, 100.0), ("opponent removed, %", "oppRemoved", 1, 100.0)]
    for label, key, digits, sc in rows:
        print("| %s | %s |" % (label, iv([float(v[key]) for v in a], [float(v[key]) for v in b], digits, sc)))
    print("| game length, turns | %s |" % iv([v["length"] for v in a], [v["length"] for v in b], 1))
    print("| the race's margin (their HP less ours at the end), over races | %s |" % iv([v["margin"] for v in a], [v["margin"] for v in b], 1))
    print("| ... over lost races | %s |" % iv([v["margin"] for v in a if v["lostRace"]], [v["margin"] for v in b if v["lostRace"]], 1))
    print("| ... over won races | %s |" % iv([v["margin"] for v in a if v["wonRace"]], [v["margin"] for v in b if v["wonRace"]], 1))
    print("\nThe lost races by margin (the opponent's HP less ours at turn 250):")
    for n, g in (("v16", a), ("v17", b)):
        ms = [v["margin"] for v in g if v["lostRace"]]
        bins = Counter("0 (equal)" if m == 0 else "1-5" if m <= 5 else "6-10" if m <= 10 else "11-20" if m <= 20 else "21-40" if m <= 40 else "41+" for m in ms)
        print("- %s: %d lost races, %s; median margin %s" % (n, len(ms), ", ".join("%s %d" % (k, bins[k]) for k in ("0 (equal)", "1-5", "6-10", "11-20", "21-40", "41+")),
                                                             statistics.median(ms) if ms else "-"))
        ms = [v["margin"] for v in g if v["wonRace"]]
        bins = Counter("0 (equal)" if m == 0 else "1-5" if m <= 5 else "6-10" if m <= 10 else "11-20" if m <= 20 else "21-40" if m <= 40 else "41+" for m in (-x for x in ms))
        print("  won races by margin (ours less theirs): %d, %s" % (len(ms), ", ".join("%s %d" % (k, bins[k]) for k in ("0 (equal)", "1-5", "6-10", "11-20", "21-40", "41+"))))

    print("\n### By the opponent's rating at the fetch\n")
    print("| opponents rated | version | games | won | deaths | kills | lost races (within 10 HP) | won, v17 less v16 (95 %) | deaths, v17 less v16 (95 %) | lost races, v17 less v16 (95 %) |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for label, lo, hi in BANDS:
        xa = [v for v in a if lo <= v["rating"] < hi]
        xb = [v for v in b if lo <= v["rating"] < hi]
        cells = []
        for key in ("won", "died", "lostRace"):
            pa, pb = [100.0 * v[key] for v in xa], [100.0 * v[key] for v in xb]
            l, h = boot_diff(pa, pb, fmean)
            cells.append("%+.1f (%+.1f..%+.1f)" % (fmean(pb) - fmean(pa), l, h))
        for n, x, extra in (("v16", xa, ["", "", ""]), ("v17", xb, cells)):
            print("| %s | %s | %d | %d (%.1f %%) | %d (%.1f %%) | %d | %d (%d) | %s | %s | %s |" % (
                label, n, len(x), sum(v["won"] for v in x), 100.0 * sum(v["won"] for v in x) / len(x), sum(v["died"] for v in x),
                100.0 * sum(v["died"] for v in x) / len(x), sum(v["killed"] for v in x), sum(v["lostRace"] for v in x), sum(v["closeLost"] for v in x),
                extra[0], extra[1], extra[2]))

    print("\n### Placement by placement\n")
    print("| version, upload | placement score | performance rating (SE) | games, won | deaths | kills | lost races (within 10 HP) | equal scores | opponent removed | opponents' median | start HP mean |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for n, g in (("v16", a), ("v17", b)):
        for u, agent in enumerate(AGENTS[n], 1):
            x = [v for v in g if v["upload"] == u]
            perf, se, place = up_rating[agent]
            print("| %s/upload-%d | %.2f | %.2f (%.2f) | %d, %d (%.1f %%) | %d (%.1f %%) | %d | %d (%d) | %d | %d | %.2f | %.1f |" % (
                n, u, place, perf, se, len(x), sum(v["won"] for v in x), 100.0 * sum(v["won"] for v in x) / len(x), sum(v["died"] for v in x),
                100.0 * sum(v["died"] for v in x) / len(x), sum(v["killed"] for v in x), sum(v["lostRace"] for v in x), sum(v["closeLost"] for v in x),
                sum(v["equal"] for v in x), sum(v["oppRemoved"] for v in x), statistics.median(v["rating"] for v in x), mean([v["start"] for v in x])))
    for n, g in (("v16", a), ("v17", b)):
        w = [100.0 * sum(v["won"] for v in g if v["upload"] == u) / 90 for u in (1, 2, 3)]
        dd = [100.0 * sum(v["died"] for v in g if v["upload"] == u) / 90 for u in (1, 2, 3)]
        print("- %s: the three placements' wins span %.1f..%.1f %% (SD %.1f points), deaths %.1f..%.1f %% (SD %.1f points)" % (
            n, min(w), max(w), statistics.stdev(w), min(dd), max(dd), statistics.stdev(dd)))

    # ------------------------------------------------------------ 2. deaths
    print("\n## 2. The deaths\n")
    da = [v for v in a if v["died"]]
    db = [v for v in b if v["died"]]
    print("v16: %d deaths in %d games; v17: %d in %d.\n" % (len(da), len(a), len(db), len(b)))
    print("| death on turns | v16: deaths, % of games, hazard | v17: deaths, % of games, hazard | % of games, v17 less v16 (95 %) |")
    print("| --- | --- | --- | --- |")
    for lo, hi in PHASES + ((0, 50), (50, 250), (0, 250)):
        cells = []
        for g in (a, b):
            k = sum(1 for v in g if v["died"] and lo <= v["deathTurn"] < hi)
            alive = sum(1 for v in g if v["length"] > lo)
            cells.append("%d, %.1f %%, %.1f %% of %d" % (k, 100.0 * k / len(g), 100.0 * k / alive if alive else float("nan"), alive))
        pa = [100.0 if v["died"] and lo <= v["deathTurn"] < hi else 0.0 for v in a]
        pb = [100.0 if v["died"] and lo <= v["deathTurn"] < hi else 0.0 for v in b]
        l, h = boot_diff(pa, pb, fmean)
        print("| %d-%d | %s | %s | %+.1f (%+.1f..%+.1f) |" % (lo, hi - 1, cells[0], cells[1], fmean(pb) - fmean(pa), l, h))
    print("\nThe death turns: v16 median %s (quartiles %s, %s); v17 median %s (quartiles %s, %s)" % (
        statistics.median(v["deathTurn"] for v in da), sorted(v["deathTurn"] for v in da)[len(da) // 4], sorted(v["deathTurn"] for v in da)[3 * len(da) // 4],
        statistics.median(v["deathTurn"] for v in db), sorted(v["deathTurn"] for v in db)[len(db) // 4], sorted(v["deathTurn"] for v in db)[3 * len(db) // 4]))

    print("\n### The 30 turns before each death (means over the deaths; the interval resamples the deaths)\n")
    print("| measure, a death | v16 → v17 | v17 less v16 (95 %) |\n| --- | --- | --- |")
    for label, key, digits in (("HP at the window's start", "wStartHp", 1), ("HP lost to knights in the window", "wKd", 1), ("HP lost to towers in the window", "wTd", 1),
                               ("contact turns in the window", "wContact", 1), ("... with a MOVE (the rollout's step)", "wContactMove", 1),
                               ("HP lost to knights on contact turns in the window", "wContactKd", 1),
                               ("... on contact turns with a MOVE", "wMoveKd", 1), ("... on contact turns with a BUILD (the defence or touch rules)", "wBuildKd", 1),
                               ("HP lost to knights in the game", "gameKd", 1),
                               ("HP lost to towers in the game", "gameTd", 1)):
        print("| %s | %s |" % (label, iv([v[key] for v in da], [v[key] for v in db], digits)))
    for label, f in (("the death turn is a contact turn, %", lambda v: 100.0 if v["deathContact"] else 0.0),
                     ("knights took more than towers in the window, %", lambda v: 100.0 if v["wKd"] > v["wTd"] else 0.0),
                     ("no contact turn in the window, %", lambda v: 100.0 if v["wContact"] == 0 else 0.0),
                     ("10 contact turns or more in the window, %", lambda v: 100.0 if v["wContact"] >= 10 else 0.0)):
        print("| %s | %s |" % (label, iv([f(v) for v in da], [f(v) for v in db], 1)))
    for n, d in (("v16", da), ("v17", db)):
        tot_k, tot_t = sum(v["wKd"] for v in d), sum(v["wTd"] for v in d)
        print("- %s: in the windows %d HP to knights (%d of it on contact turns, %.0f %%) and %d to towers; the knights' share %.0f %%" % (
            n, tot_k, sum(v["wContactKd"] for v in d), 100.0 * sum(v["wContactKd"] for v in d) / max(1, tot_k), tot_t, 100.0 * tot_k / max(1, tot_k + tot_t)))
    print("\nDeaths as a share of all games, by the window's kind (v17 less v16, 95 %):")
    for label, f in (("knights took more than towers in the window", lambda v: v["died"] and v["wKd"] > v["wTd"]),
                     ("towers took as much or more", lambda v: v["died"] and v["wKd"] <= v["wTd"]),
                     ("with 1 contact turn or more in the window", lambda v: v["died"] and v["wContact"] > 0),
                     ("with no contact turn in the window", lambda v: v["died"] and v["wContact"] == 0)):
        print("- %s: %s" % (label, iv([100.0 if f(v) else 0.0 for v in a], [100.0 if f(v) else 0.0 for v in b], 1)))
    print("\nDeaths by the starting HP (both queens start equal):")
    for lo, hi in HP_BINS:
        cells = []
        for n, g in (("v16", a), ("v17", b)):
            x = [v for v in g if lo <= v["start"] <= hi]
            cells.append("%s %d of %d (%.1f %%), won %.1f %%" % (n, sum(v["died"] for v in x), len(x), 100.0 * sum(v["died"] for v in x) / len(x),
                                                                  100.0 * sum(v["won"] for v in x) / len(x)))
        print("- start HP %d-%d: %s" % (lo, hi, "; ".join(cells)))

    # ------------------------------------------------------------ 3. rating model
    print("\n## 3. Against the rating model (P(win) = 1 / (1 + exp(-(R - s) / %.3f)); R: v16 %.2f, v17 %.2f; wins by the ranks)\n" % (scale, rating["v16"], rating["v17"]))
    print("| opponents rated | v16 at its rating: games, won, expected, SD | v17 at its rating | v17's field at v16's rating: expected, v17 won, SD | v16's field at v17's rating: expected, v16 won, SD |")
    print("| --- | --- | --- | --- | --- |")
    for label, lo, hi in BANDS + (("all", -99, 99),):
        xa = [v for v in a if lo <= v["rating"] < hi]
        xb = [v for v in b if lo <= v["rating"] < hi]
        c1 = expect(xa, rating["v16"], scale)
        c2 = expect(xb, rating["v17"], scale)
        c3 = expect(xb, rating["v16"], scale)
        c4 = expect(xa, rating["v17"], scale)
        print("| %s | %d, %.0f, %.1f, %+.1f | %d, %.0f, %.1f, %+.1f | %.1f, %.0f, %+.1f | %.1f, %.0f, %+.1f |" % (
            label, c1[0], c1[1], c1[2], c1[3], c2[0], c2[1], c2[2], c2[3], c3[2], c3[1], c3[3], c4[2], c4[1], c4[3]))
    for n, g in (("v16", a), ("v17", b)):
        for u, agent in enumerate(AGENTS[n], 1):
            x = [v for v in g if v["upload"] == u]
            c = expect(x, rating[n], scale)
            o = expect(x, rating["v16" if n == "v17" else "v17"], scale)
            print("- %s upload %d: won %.0f of %d; at %s's rating %.1f expected (%+.1f SD); at the other version's rating %.1f (%+.1f SD)" % (
                n, u, c[1], c[0], n, c[2], c[3], o[2], o[3]))
    eqa = sum(1 for v in a if v["equal"] and v["won"]) - sum(1 for v in a if v["equal"] and not v["won"])
    eqb = sum(1 for v in b if v["equal"] and v["won"]) - sum(1 for v in b if v["equal"] and not v["won"])
    print("- The equal scores as draws (1/2 each) move v16's points by %+.1f and v17's by %+.1f." % (-0.5 * eqa, -0.5 * eqb))

    # ------------------------------------------------------------ 4. the fields
    print("\n## 4. The two fields (v16's opponents → v17's opponents)\n")
    print("| measure | v16's field → v17's field | v17's less v16's (95 %) |\n| --- | --- | --- |")
    print("| opponent's rating at the fetch, mean | %s |" % iv([v["rating"] for v in a], [v["rating"] for v in b], 2))
    print("| ... median | %s |" % iv([v["rating"] for v in a], [v["rating"] for v in b], 2, stat=statistics.median))
    for label, lo, hi in BANDS:
        print("| opponents rated %s, %% | %s |" % (label, iv([100.0 if lo <= v["rating"] < hi else 0.0 for v in a], [100.0 if lo <= v["rating"] < hi else 0.0 for v in b], 1)))
    print("| the starting HP, mean | %s |" % iv([v["start"] for v in a], [v["start"] for v in b], 1))
    for lo, hi in HP_BINS:
        print("| starting HP %d-%d, %% | %s |" % (lo, hi, iv([100.0 if lo <= v["start"] <= hi else 0.0 for v in a], [100.0 if lo <= v["start"] <= hi else 0.0 for v in b], 1)))
    print("| our seat 0, %% | %s |" % iv([100.0 if v["seat"] == 0 else 0.0 for v in a], [100.0 if v["seat"] == 0 else 0.0 for v in b], 1))
    print("| the opponent's first knight release: turn, mean | %s |" % iv([v["oppFirstT"] for v in a], [v["oppFirstT"] for v in b], 1))
    print("| ... turn, median | %s |" % iv([v["oppFirstT"] for v in a], [v["oppFirstT"] for v in b], 1, stat=statistics.median))
    print("| ... before turn 50, %% of games | %s |" % iv([100.0 * v["oppFirst50"] for v in a], [100.0 * v["oppFirst50"] for v in b], 1))
    print("| ... distance from its barracks to our queen | %s |" % iv([v["oppFirstDist"] for v in a], [v["oppFirstDist"] for v in b], 0))
    print("| ... the same, releases before turn 50 only | %s |" % iv([v["oppFirstDist"] for v in a if v["oppFirst50"]], [v["oppFirstDist"] for v in b if v["oppFirst50"]], 0))
    print("| the opponent's knight releases before turn 50 | %s |" % iv([v["oppK50"] for v in a], [v["oppK50"] for v in b], 2))
    print("| the opponent's income at turn 50 | %s |" % iv([v["oppIncome50"] for v in a], [v["oppIncome50"] for v in b], 2))
    print("| the opponent's income at turn 100 | %s |" % iv([v["oppIncome100"] for v in a], [v["oppIncome100"] for v in b], 2))
    print("\nThe fields' difficulty by the rating model: at v16's rating v16's field expects %.1f wins and v17's %.1f; at v17's rating %.1f and %.1f." % (
        expect(a, rating["v16"], scale)[2], expect(b, rating["v16"], scale)[2], expect(a, rating["v17"], scale)[2], expect(b, rating["v17"], scale)[2]))
    print("Games without a traced row at turn 50 / 100: v16 %d / %d, v17 %d / %d; without any knight release by the opponent: v16 %d, v17 %d." % (
        sum(1 for v in a if v["oppIncome50"] is None), sum(1 for v in a if v["oppIncome100"] is None), sum(1 for v in b if v["oppIncome50"] is None),
        sum(1 for v in b if v["oppIncome100"] is None), sum(1 for v in a if v["oppFirstT"] is None), sum(1 for v in b if v["oppFirstT"] is None)))
    pa_, pb_ = {v["opp"] for v in a}, {v["opp"] for v in b}
    common = pa_ & pb_
    aa_, ab_ = {(v["opp"], v["oppAgent"]) for v in a}, {(v["opp"], v["oppAgent"]) for v in b}
    print("\nOpponents: v16 met %d players, v17 %d; %d met both (by pseudo), %d of them with the same agent (program); v16's games against them %d, v17's %d." % (
        len(pa_), len(pb_), len(common), len(aa_ & ab_), sum(1 for v in a if v["opp"] in common), sum(1 for v in b if v["opp"] in common)))
    drift = [mean([v["rating"] for v in b if v["opp"] == p]) - mean([v["rating"] for v in a if v["opp"] == p]) for p in sorted(common)]
    print("The same opponent's rating at v17's fetch less at v16's: mean %+.2f, median %+.2f over %d opponents." % (fmean(drift), statistics.median(drift), len(drift)))
    ca = [v for v in a if v["opp"] in common]
    cb = [v for v in b if v["opp"] in common]
    print("Against the common opponents: v16 won %d of %d (%.1f %%), v17 %d of %d (%.1f %%); their rating mean %.2f and %.2f; v16 died in %d, v17 in %d." % (
        sum(v["won"] for v in ca), len(ca), 100.0 * sum(v["won"] for v in ca) / len(ca), sum(v["won"] for v in cb), len(cb), 100.0 * sum(v["won"] for v in cb) / len(cb),
        mean([v["rating"] for v in ca]), mean([v["rating"] for v in cb]), sum(v["died"] for v in ca), sum(v["died"] for v in cb)))
    per = []
    for p in sorted(common):
        x16 = [v for v in a if v["opp"] == p]
        x17 = [v for v in b if v["opp"] == p]
        per.append((fmean([v["pts"] for v in x17]) - fmean([v["pts"] for v in x16]), fmean([v["died"] for v in x17]) - fmean([v["died"] for v in x16])))
    rnd = random.Random(1)
    bs_w, bs_d = [], []
    for _ in range(2000):
        s = [per[rnd.randrange(len(per))] for _ in range(len(per))]
        bs_w.append(fmean([x[0] for x in s]))
        bs_d.append(fmean([x[1] for x in s]))
    bs_w.sort()
    bs_d.sort()
    print("Paired by opponent (each common opponent weighs one; v17's mean less v16's against it; bootstrap over opponents, 2000, seed 1): "
          "wins %+.1f points (%+.1f..%+.1f), deaths %+.1f points (%+.1f..%+.1f)." % (
              100 * fmean([x[0] for x in per]), 100 * bs_w[50], 100 * bs_w[1949], 100 * fmean([x[1] for x in per]), 100 * bs_d[50], 100 * bs_d[1949]))

    # ------------------------------------------------------------ 5. local
    print("\n## 5. The local games (200 maps 1 + 397 k, both seats; v17 and v16 against the same opponent paired by game id)\n")
    log = os.path.join(base, "probe-run.log")
    done, final = local_status(log)
    print("probe-run.log: the whole run %s; finished local runs: %s" % ("finished (the sha256sum lines list local-v16-vs-field/turns.csv)" if final else "NOT finished",
                                                                       ", ".join("%s vs %s" % x for x in sorted(done)) or "none"))
    arena_d = boot_diff([100.0 * v["died"] for v in a], [100.0 * v["died"] for v in b], fmean)
    arena_d50 = boot_diff([100.0 if v["died"] and v["deathTurn"] < 50 else 0.0 for v in a], [100.0 if v["died"] and v["deathTurn"] < 50 else 0.0 for v in b], fmean)
    print("\n| opponent | maps | v16: S, deaths | v17: S, deaths | S, v17 less v16 (95 %) | deaths, v17 less v16, points (95 %) | deaths before turn 50, v17 less v16 | local game-id pairs, the probe's death against score 0 mismatches |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    pending = []
    for opp in LOCAL_OPP:
        if ("v17", opp) not in done or ("v16", opp) not in done:
            pending.append(opp)
            print("| %s | pending | | | | | | |" % opp)
            continue
        r17, bad17 = load_local(os.path.join(base, "local-v17-vs-%s" % opp))
        r16, bad16 = load_local(os.path.join(base, "local-v16-vs-%s" % opp))
        gids = sorted(set(r17) & set(r16))
        s17, s16 = per_map({g: r17[g] for g in gids}, "S"), per_map({g: r16[g] for g in gids}, "S")
        d17, d16 = per_map({g: r17[g] for g in gids}, "died"), per_map({g: r16[g] for g in gids}, "died")
        e17 = per_map({g: r17[g] for g in gids}, lambda v: 1 if v["died"] and v["deathTurn"] < 50 else 0)
        e16 = per_map({g: r16[g] for g in gids}, lambda v: 1 if v["died"] and v["deathTurn"] < 50 else 0)
        maps = sorted(set(s17) & set(s16))
        ms17, h17 = ci([s17[m] for m in maps])
        ms16, h16 = ci([s16[m] for m in maps])
        md, hd = ci([s17[m] - s16[m] for m in maps])
        dd, hdd = ci([100.0 * (d17[m] - d16[m]) for m in maps])
        de, hde = ci([100.0 * (e17[m] - e16[m]) for m in maps])
        print("| %s | %d | %.3f ± %.3f, %.1f %% (%d) | %.3f ± %.3f, %.1f %% (%d) | %+.3f (%+.3f..%+.3f) | %+.1f (%+.1f..%+.1f) | %+.1f (%+.1f..%+.1f) | %d, %d / %d |" % (
            opp, len(maps), ms16, h16, 100.0 * fmean([d16[m] for m in maps]), sum(r16[g]["died"] for g in gids), ms17, h17, 100.0 * fmean([d17[m] for m in maps]),
            sum(r17[g]["died"] for g in gids), md, md - hd, md + hd, dd, dd - hdd, dd + hdd, de, de - hde, de + hde, len(gids), bad16, bad17))
        if opp == "v16":
            print("|  | | (the mirror: v16 against v16 scores 1/2 on every map) | | | | | |")
    print("| arena (270 games each, bootstrap) | | %.1f %% deaths | %.1f %% deaths | | %+.1f (%+.1f..%+.1f) | %+.1f (%+.1f..%+.1f) | |" % (
        100.0 * fmean([v["died"] for v in a]), 100.0 * fmean([v["died"] for v in b]), 100.0 * (fmean([v["died"] for v in b]) - fmean([v["died"] for v in a])),
        arena_d[0], arena_d[1], fmean([100.0 if v["died"] and v["deathTurn"] < 50 else 0.0 for v in b]) - fmean([100.0 if v["died"] and v["deathTurn"] < 50 else 0.0 for v in a]),
        arena_d50[0], arena_d50[1]))
    if pending:
        print("\nLocal part PENDING for: %s (re-run this script when probe-run.log lists them)." % ", ".join(pending))


if __name__ == "__main__":
    main(sys.argv[1:])
