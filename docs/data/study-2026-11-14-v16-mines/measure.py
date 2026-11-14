"""v16's Gold games beside v15's (2026-11-14): what the dead-turns rule (DEAD_MINE=400, DEAD_CLEAR_HP=11) did on the arena.
From ArenaProbe's csv files (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java) on the 270 placement games of each
version (v15 upload 3's directory holds 34 games played after its placement; they are left out by the placement
snapshot's game list), with the definitions of the experiment's local profiles (docs/data/exp-2026-11-14-dead-turns/measures.py):
  a dead top-up        BUILD TOWER on the own tower she touches at 700 HP or more (the turns the rule converts);
  a real top-up        the same below 700;
  an upgrade           BUILD MINE on the own mine she touches;
  a mine built         the probe's "built MINE" event (late: from turn 50);
  a walk               a MOVE, or a BUILD of a site she does not touch; "clear" when three own towers or more stand and no
                       enemy knight is within 500 of her (the state in which v15 tops up and v16 may walk);
  a contact turn       an enemy knight within 250 of our queen, from turn 50; an episode begins on a contact turn after a
                       turn without one and is "on a walk" / "at a tower" / "other" by the turn before it;
  gold earned          the sum of the income over the turns before the turn named (the rate is paid every turn).
Uncertainty: a bootstrap over games resampled within each version (2000 resamples, seed 1), 95 % intervals of v16 less v15.
The local column is the frozen arm less v15 on the experiment's profiles (200 maps, both seats) against the mirror (v15),
rival1, rival and field, with the same definitions.

Usage (from the repository root):
  python -B -I docs/data/study-2026-11-14-v16-mines/measure.py [--v16 <probe dir>] [--v15 <probe dir>] [--local <profiles dir>]
                                                                [--compare <arena-compare.json>]
Defaults: replays/study/gold-v16-2026-11-14/probe and probe-v15; replays/bench/exp-2026-11-14-dead-turns/profiles; the
compare file of v16 upload 3 in the main checkout (../../../replays/arena/v16/gold/upload-03/checks/arena-compare.json, then
replays/arena/...). Output: stdout (measure.txt beside this file).
"""
import json
import math
import os
import random
import statistics
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "study-2026-11-09-v13-gold"))
from probe_tables import by_game, read  # noqa: E402

AGENTS = {"v15": {6871160: ("arena-6871160-games-2026-11-11.json", "arena-6871160-placement-2026-11-11.json"),
                  6871202: ("arena-6871202-games-2026-11-11.json", "arena-6871202-placement-2026-11-11.json"),
                  6873629: ("arena-6873629-games-2026-11-11.json", "arena-6873629-placement-2026-11-11.json")},
          "v16": {6881398: ("arena-6881398-games-2026-11-14.json", "arena-6881398-placement-2026-11-14.json"),
                  6881967: ("arena-6881967-games-2026-11-14.json", "arena-6881967-placement-2026-11-14.json"),
                  6882053: ("arena-6882053-games-2026-11-14.json", "arena-6882053-placement-2026-11-14.json")}}
NAMES = ("v15", "v16")
BANDS = (("below 17", -99, 17), ("17-20", 17, 20), ("20-22", 20, 22), ("22 and up", 22, 99))
PHASES = (0, 50, 100, 150, 200)
TURNS = (50, 100, 150, 200)
ARM = "DEAD_MINE-400_DEAD_CLEAR_HP-11"
OPP = ("v15", "rival1", "rival", "field")
# Fallbacks when the compare file is not readable: tools/arena_compare.py on the fifteen Gold uploads, 2026-11-14.
SCALE, RATING = 2.894, {"v15": 21.88, "v16": 21.82}


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / float(len(xs)) if xs else float("nan")


def pct(x, n):
    return 100.0 * x / n if n else float("nan")


def boot_diff(a, b, stat, n=2000):
    """95 % interval of stat(b) - stat(a) over games resampled within each version."""
    rnd = random.Random(1)
    xs = sorted(stat([b[rnd.randrange(len(b))] for _ in range(len(b))]) - stat([a[rnd.randrange(len(a))] for _ in range(len(a))]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n)]


# ---------------------------------------------------------------- the turn classes
def full_topup(r):
    return r["cmd"] == "B" and r["what"] == "TOWER" and r["touch"] == r["site"] and r["touchKind"] == "T" and r["touchHp"] >= 700


def real_topup(r):
    return r["cmd"] == "B" and r["what"] == "TOWER" and r["touch"] == r["site"] and r["touchKind"] == "T" and 0 <= r["touchHp"] < 700


def upgrade(r):
    return r["cmd"] == "B" and r["what"] == "MINE" and r["touch"] == r["site"] and r["touchKind"] == "M"


def mine_on_free(r):
    return r["cmd"] == "B" and r["what"] == "MINE" and r["touch"] == r["site"] and r["touchKind"] == "F"


def walking(r):
    return r["cmd"] == "M" or (r["cmd"] == "B" and r["touch"] != r["site"])


def at_tower(r):
    return r["cmd"] == "B" and r["what"] == "TOWER" and r["touch"] == r["site"] and r["touchKind"] == "T"


def clear(r):
    return r["T"] >= 3 and r["k500"] == 0


def phase_sums(rows, f):
    return [sum(f(r) for r in rows if a <= r["t"] < a + 50) for a in PHASES]


def game_values(rs, ts, ev, wv):
    """One game of ours: rs our queen's rows, ts the opponent's, ev our events, wv the waves of both sides."""
    v = {"length": len(rs), "start": rs[0]["hp"], "died": rs[-1]["hpAfter"] <= 0, "killed": ts[-1]["hpAfter"] <= 0, "race": len(rs) >= 250}
    v["dead"] = sum(1 for r in rs if full_topup(r))
    v["deadBy"] = phase_sums(rs, lambda r: 1 if full_topup(r) else 0)
    v["deadClear"] = sum(1 for r in rs if full_topup(r) and r["k500"] == 0)
    v["deadGate"] = sum(1 for r in rs if full_topup(r) and r["k500"] > 0 and r["k250"] == 0)
    v["deadThreat"] = sum(1 for r in rs if full_topup(r) and r["k250"] > 0)
    v["deadGoldSite"] = sum(1 for r in rs if full_topup(r) and r["covFreeGold"] > 0)
    v["deadDying"] = sum(1 for r in rs if full_topup(r) and r["k500"] > 0 and r["kHpMax500"] <= 11)
    v["real"] = sum(1 for r in rs if real_topup(r))
    v["upgrades"] = sum(1 for r in rs if upgrade(r))
    v["upgradesLate"] = sum(1 for r in rs if upgrade(r) and r["t"] >= 50)
    v["mineCmdFree"] = sum(1 for r in rs if mine_on_free(r))
    v["minesBuilt"] = sum(1 for e in ev if e["event"] == "built" and e["kind"] == "MINE")
    v["minesLate"] = sum(1 for e in ev if e["event"] == "built" and e["kind"] == "MINE" and e["t"] >= 50)
    v["minesLateBy"] = [sum(1 for e in ev if e["event"] == "built" and e["kind"] == "MINE" and a <= e["t"] < a + 50) for a in PHASES]
    v["firstLateMine"] = min([e["t"] for e in ev if e["event"] == "built" and e["kind"] == "MINE" and e["t"] >= 50] or [None])
    v["minesLost"] = sum(1 for e in ev if e["event"] == "lost" and e["kind"] == "MINE")
    v["minesLostBy"] = Counter(e["cause"] for e in ev if e["event"] == "lost" and e["kind"] == "MINE")
    v["minesLateLost"] = sum(1 for e in ev if e["event"] == "lost" and e["kind"] == "MINE" and e["t"] >= 50)
    v["lateMineRate"] = [e["rate"] for e in ev if e["event"] == "built" and e["kind"] == "MINE" and e["t"] >= 50]
    v["lateMineMax"] = [e["maxMine"] for e in ev if e["event"] == "built" and e["kind"] == "MINE" and e["t"] >= 50]
    v["lateMineCovered"] = sum(1 for e in ev if e["event"] == "built" and e["kind"] == "MINE" and e["t"] >= 50 and e["covered"] == 1)
    v["lateMineFwd"] = [e["fwd"] for e in ev if e["event"] == "built" and e["kind"] == "MINE" and e["t"] >= 50]
    v["towersBuilt"] = sum(1 for e in ev if e["event"] == "built" and e["kind"] == "TOWER")
    v["towersLost"] = sum(1 for e in ev if e["event"] == "lost" and e["kind"] == "TOWER")
    v["walk"] = sum(1 for r in rs if r["t"] >= 50 and walking(r))
    v["walkClear"] = sum(1 for r in rs if r["t"] >= 50 and walking(r) and clear(r))
    v["walkClearBy"] = phase_sums(rs, lambda r: 1 if walking(r) and clear(r) else 0)
    v["clearTurns"] = sum(1 for r in rs if r["t"] >= 50 and clear(r))
    v["topClear"] = sum(1 for r in rs if r["t"] >= 50 and clear(r) and at_tower(r))
    v["wait"] = sum(1 for r in rs if r["cmd"] == "W")
    # The errands as the commands show them: from turn 50 with three own towers or more standing, a BUILD MINE of a site she
    # does not touch (the walk to the mine; v15's ladder walks to its mines before turn 50 and with fewer towers).
    mw = [r["t"] >= 50 and r["T"] >= 3 and r["cmd"] == "B" and r["what"] == "MINE" and r["touch"] != r["site"] for r in rs]
    v["mineWalk"] = sum(1 for x in mw if x)
    v["mineWalkRuns"] = sum(1 for i, x in enumerate(mw) if x and (i == 0 or not mw[i - 1]))
    v["mineWalkContact"] = sum(1 for r, x in zip(rs, mw) if x and r["k250"] > 0)
    v["mineWalkHp"] = sum(r["kd"] for r, x in zip(rs, mw) if x)
    at = {t: next((r for r in rs if r["t"] == t), None) for t in TURNS}
    v["income"] = {t: (at[t]["income"] if at[t] else None) for t in TURNS}
    v["incomeEnd"] = rs[-1]["income"]
    v["gold"] = {t: (sum(r["income"] for r in rs if r["t"] < t) if at[t] else None) for t in TURNS}
    v["goldEnd"] = sum(r["income"] for r in rs)
    v["theirGoldEnd"] = sum(r["income"] for r in ts)
    v["theirIncome"] = {t: next((r["income"] for r in ts if r["t"] == t), None) for t in TURNS}
    v["mines"] = {t: (at[t]["M"] if at[t] else None) for t in TURNS}
    v["minesCov"] = {t: (at[t]["minesCov"] if at[t] else None) for t in TURNS}
    v["towers"] = {t: (at[t]["T"] if at[t] else None) for t in TURNS}
    v["towerHp"] = {t: (at[t]["thpSum"] / float(at[t]["T"]) if at[t] and at[t]["T"] else None) for t in TURNS}
    v["towersLow"] = {t: (at[t]["towersLow"] if at[t] else None) for t in TURNS}
    v["barracks"] = {t: (at[t]["B"] if at[t] else None) for t in TURNS}
    v["kd"] = phase_sums(rs, lambda r: r["kd"])
    v["kdFirst"], v["kd50"], v["kd50_199"] = v["kd"][0], sum(v["kd"][1:]), sum(v["kd"][1:4])
    v["td"] = sum(r["td"] for r in rs)
    v["theirKd"] = phase_sums(ts, lambda r: r["kd"])
    v["theirKdFirst"], v["theirKd50"] = v["theirKd"][0], sum(v["theirKd"][1:])
    con = [r for r in rs if r["t"] >= 50 and r["k250"] > 0]
    v["contact"] = len(con)
    v["contactWalk"] = sum(1 for r in con if walking(r))
    v["contactHp"] = sum(r["kd"] for r in con)
    walk_ep = walk_hp = tower_ep = tower_hp = other_ep = other_hp = 0
    prev = None
    for i, r in enumerate(rs):
        if r["t"] >= 50 and r["k250"] > 0 and (prev is None or prev["k250"] == 0):
            hp = 0
            for q in rs[i:]:
                if q["k250"] == 0:
                    break
                hp += q["kd"]
            if prev is not None and walking(prev):
                walk_ep += 1; walk_hp += hp
            elif prev is not None and at_tower(prev):
                tower_ep += 1; tower_hp += hp
            else:
                other_ep += 1; other_hp += hp
        prev = r
    v.update(walkEp=walk_ep, walkHp=walk_hp, towerEp=tower_ep, towerHp_=tower_hp, otherEp=other_ep, otherHp=other_hp)
    # The cover on the contact turns (the v14 and v15 studies' measure) and where the episodes begin.
    v["conBy"] = {c: sum(1 for r in con if min(r["towersCov"], 4) == c) for c in range(5)}
    v["conHpBy"] = {c: sum(r["kd"] for r in con if min(r["towersCov"], 4) == c) for c in range(5)}
    v["con3"], v["con4"] = sum(1 for r in con if r["towersCov"] >= 3), sum(1 for r in con if r["towersCov"] >= 4)
    v["conNoLine"] = sum(1 for r in con if r["T"] <= 2)
    v["conNoLineHp"] = sum(r["kd"] for r in con if r["T"] <= 2)
    v["conPhase"] = [sum(1 for r in con if a <= r["t"] < a + 50) for a in PHASES[1:]]
    v["conHpPhase"] = [sum(r["kd"] for r in con if a <= r["t"] < a + 50) for a in PHASES[1:]]
    place_ep, place_hp = Counter(), Counter()
    prev = None
    for i, r in enumerate(rs):
        if r["t"] >= 50 and r["k250"] > 0 and (prev is None or prev["k250"] == 0):
            hp = 0
            for q in rs[i:]:
                if q["k250"] == 0:
                    break
                hp += q["kd"]
            if prev is None:
                place = "other"
            elif prev["touchKind"] == "M" or (prev["cmd"] == "B" and prev["what"] == "MINE"):
                place = "on a mine site"
            elif 0 <= prev["nearT"] <= 130:
                place = "at an own tower"
            else:
                place = "on open ground"
            place_ep[place] += 1
            place_hp[place] += hp
        prev = r
    v["placeEp"], v["placeHp"] = place_ep, place_hp
    v["cov3At"] = {t: (at_t["towersCov"] if at_t else None) for t, at_t in ((t, next((r for r in rs if r["t"] == t), None)) for t in TURNS)}
    ours = [w for w in wv if w["us"] == 1]
    theirs = [w for w in wv if w["us"] == 0]
    v["releases"] = sum(1 for w in ours if w["type"] == "K")
    v["releasesBy"] = [sum(1 for w in ours if w["type"] == "K" and a <= w["t"] < a + 50) for a in PHASES]
    v["releasesLate"] = sum(1 for w in ours if w["type"] == "K" and w["t"] >= 100)
    v["giants"] = sum(1 for w in ours if w["type"] == "G")
    v["theirReleases"] = sum(1 for w in theirs if w["type"] == "K")
    v["theirGiants"] = sum(1 for w in theirs if w["type"] == "G")
    v["bar2"] = next((r["t"] for r in rs if r["B"] >= 2), None)
    return v


# ---------------------------------------------------------------- loading
def placement_ids(snapshot):
    p = json.load(open(os.path.join("docs", "data", snapshot), encoding="utf-8"))
    return {g["gameId"] for g in p["battles"]["games"] if g["done"]}


def meta(name):
    out = {}
    for upload, (agent, (manifest, snapshot)) in enumerate(sorted(AGENTS[name].items()), 1):
        keep = placement_ids(snapshot)
        assert len(keep) == 90, (name, agent, len(keep))
        m = json.load(open(os.path.join("docs", "data", manifest), encoding="utf-8"))
        for g in m["games"]:
            if g["gameId"] not in keep:
                continue
            seat = g["seat"]
            out[g["gameId"]] = {"rating": g["opponent"]["ratingAtFetch"], "opponent": g["opponent"]["pseudo"], "seat": seat, "upload": upload,
                                "won": g["ranks"][seat] < g["ranks"][1 - seat], "scores": g["scores"], "removed": min(g["scores"]) < 0}
    return out


def load_arena(name, d):
    m = meta(name)
    turns = read(os.path.join(d, "turns.csv"))
    g = by_game(turns)
    ours = {gid: rows for (gid, us), rows in g.items() if us == 1 and gid in m}
    theirs = {gid: rows for (gid, us), rows in g.items() if us == 0 and gid in m}
    assert set(ours) == set(m) == set(theirs), (name, len(ours), len(m), len(theirs))
    ev, wv = {}, {}
    for e in read(os.path.join(d, "events.csv")):
        if e["us"] == 1:
            ev.setdefault(e["gid"], []).append(e)
    for w in read(os.path.join(d, "waves.csv")):
        wv.setdefault(w["gid"], []).append(w)
    games = []
    for gid, info in m.items():
        v = game_values(ours[gid], theirs[gid], ev.get(gid, []), wv.get(gid, []))
        v.update(info)
        v["gid"] = gid
        games.append(v)
    return games


def load_local(d):
    """A local profile (the probe's local mode): the games of the first-named bot on both seats."""
    turns = read(os.path.join(d, "turns.csv"))
    g = by_game(turns)
    res = {r["gid"]: r for r in read(os.path.join(d, "games.csv"))}
    ev, wv = {}, {}
    for e in read(os.path.join(d, "events.csv")):
        if e["us"] == 1:
            ev.setdefault(e["gid"], []).append(e)
    for w in read(os.path.join(d, "waves.csv")):
        wv.setdefault(w["gid"], []).append(w)
    games = []
    for (gid, us), rows in g.items():
        if us != 1:
            continue
        v = game_values(rows, g[(gid, 0)], ev.get(gid, []), wv.get(gid, []))
        v["won"] = res[gid]["won"] == 1 or (res[gid]["draw"] == 1 and False)
        v["score"] = res[gid]["won"] + 0.5 * res[gid]["draw"]
        v["gid"] = gid
        games.append(v)
    return games


# ---------------------------------------------------------------- statistics over game lists
def a_game(key, sub=None, scale=1.0):
    if sub is None:
        return lambda g: scale * sum(v[key] for v in g) / float(len(g))
    return lambda g: scale * sum(v[key][sub] for v in g) / float(len(g))


def at(key, t, scale=1.0):
    """Mean of key[t] over the games that reached turn t."""
    return lambda g: scale * mean([v[key][t] for v in g if v[key][t] is not None])


def share(key, scale=100.0):
    return lambda g: scale * sum(1 for v in g if v[key]) / float(len(g))


def ratio(num, den, scale=1.0):
    return lambda g: scale * sum(num(v) for v in g) / float(max(1, sum(den(v) for v in g)))


def fmt(x, digits=1):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    return ("%%.%df" % digits) % x


def row(label, a, b, stat, digits=1, local=None, unit=""):
    lo, hi = boot_diff(a, b, stat)
    d = stat(b) - stat(a)
    loc = ""
    if local:
        loc = " | " + " / ".join(("%+." + str(digits) + "f") % (stat(local[opp][1]) - stat(local[opp][0])) if opp in local else "-" for opp in OPP)
    return "| %s | %s → %s%s | %s (%s..%s) |%s" % (label, fmt(stat(a), digits), fmt(stat(b), digits), unit, ("%+." + str(digits) + "f") % d,
                                                     ("%+." + str(digits) + "f") % lo, ("%+." + str(digits) + "f") % hi, loc)


def head(local):
    if local:
        return ("| | arena, v15 → v16 | difference (95 %) | local, the arm less v15: mirror / rival1 / rival / field |\n"
                "| --- | --- | --- | --- |")
    return "| | arena, v15 → v16 | difference (95 %) |\n| --- | --- | --- |"


def stand(games):
    n = len(games)
    won = [v for v in games if v["won"]]
    lost = [v for v in games if not v["won"]]
    return "%3d games, won %3d (%2.0f %%): races %d, kills %d, other %d; lost %3d: races %d, deaths %d, other %d" % (
        n, len(won), pct(len(won), n), sum(1 for v in won if v["race"]), sum(1 for v in won if v["killed"] and not v["race"]),
        sum(1 for v in won if not v["race"] and not v["killed"]), len(lost), sum(1 for v in lost if v["race"]), sum(1 for v in lost if v["died"]),
        sum(1 for v in lost if not v["race"] and not v["died"]))


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    dirs = {"v16": arg("--v16", os.path.join("replays", "study", "gold-v16-2026-11-14", "probe")),
            "v15": arg("--v15", os.path.join("replays", "study", "gold-v16-2026-11-14", "probe-v15"))}
    local_dir = arg("--local", os.path.join("replays", "bench", "exp-2026-11-14-dead-turns", "profiles"))
    compare = arg("--compare", None)
    scale, rating = SCALE, dict(RATING)
    for c in ([compare] if compare else []) + [os.path.join("..", "..", "..", "replays", "arena", "v16", "gold", "upload-03", "checks", "arena-compare.json"),
                                               os.path.join("replays", "arena", "v16", "gold", "upload-03", "checks", "arena-compare.json")]:
        if c and os.path.exists(c):
            gold = json.load(open(c, encoding="utf-8"))["leagues"]["gold"]
            scale = gold["scale"]
            rating = {k: gold["labels"][k]["performance"] for k in NAMES}
            print("rating model: %s (scale %.3f, v15 %.2f, v16 %.2f)" % (c, scale, rating["v15"], rating["v16"]))
            break
    else:
        print("rating model: the fallback values (scale %.3f, v15 %.2f, v16 %.2f)" % (scale, rating["v15"], rating["v16"]))
    data = {n: load_arena(n, dirs[n]) for n in NAMES}
    a, b = data["v15"], data["v16"]
    local = {}
    for opp in OPP:
        d0, d1 = os.path.join(local_dir, "v15-%s" % opp), os.path.join(local_dir, "%s-%s" % (ARM, opp))
        if os.path.exists(os.path.join(d0, "games.csv")) and os.path.exists(os.path.join(d1, "games.csv")):
            local[opp] = (load_local(d0), load_local(d1))
    print("local profiles: %s" % (", ".join("%s (%d and %d games)" % (opp, len(local[opp][0]), len(local[opp][1])) for opp in OPP if opp in local) or "none"))

    print("\n## 1. The games (the 270 placement games of each version)\n")
    for n, g in (("v15", a), ("v16", b)):
        print("- %s: %s" % (n, stand(g)))
        for u in (1, 2, 3):
            gu = [v for v in g if v["upload"] == u]
            print("  - upload %d: %s; opponents' median %.2f" % (u, stand(gu), statistics.median(v["rating"] for v in gu)))
        print("  - opponents' median %.2f; the referee removed the opponent in %d games; start HP mean %.1f; game length mean %.0f turns, %d at turn 250" % (
            statistics.median(v["rating"] for v in g), sum(1 for v in g if v["removed"]), mean([v["start"] for v in g]), mean([v["length"] for v in g]),
            sum(1 for v in g if v["race"])))

    print("\n## 2. The queen's turns: the dead top-ups and what replaced them\n")
    print(head(local))
    print(row("dead top-ups (a tower at 700 HP or more), a game", a, b, a_game("dead"), 1, local))
    print(row("... with no enemy knight within 500", a, b, a_game("deadClear"), 1, local))
    print(row("... in the gate's state (a knight within 500, none within 250)", a, b, a_game("deadGate"), 1, local))
    print(row("... in the gate's state with every knight within 500 at 11 HP or less", a, b, a_game("deadDying"), 1, local))
    print(row("... under a threat (a knight within 250)", a, b, a_game("deadThreat"), 1, local))
    print(row("... with a free gold site under our towers' cover somewhere", a, b, a_game("deadGoldSite"), 1, local))
    for i, ph in enumerate(PHASES):
        print(row("... on turns %d-%d" % (ph, ph + 49), a, b, a_game("deadBy", i), 1, local))
    print(row("real top-ups (below 700), a game", a, b, a_game("real"), 1, local))
    print(row("mine upgrades, a game", a, b, a_game("upgrades"), 1, local))
    print(row("... from turn 50", a, b, a_game("upgradesLate"), 1, local))
    print(row("mines built, a game", a, b, a_game("minesBuilt"), 2, local))
    print(row("... from turn 50 (the errands' mines)", a, b, a_game("minesLate"), 2, local))
    for i, ph in enumerate(PHASES):
        print(row("... built on turns %d-%d" % (ph, ph + 49), a, b, a_game("minesLateBy", i), 2, local))
    print(row("games with a mine built from turn 50, %", a, b, lambda g: 100.0 * sum(1 for v in g if v["minesLate"] > 0) / len(g), 1, local))
    print(row("mines lost, a game", a, b, a_game("minesLost"), 2, local))
    print(row("... lost from turn 50", a, b, a_game("minesLateLost"), 2, local))
    print(row("walk turns from turn 50, a game", a, b, a_game("walk"), 1, local))
    print(row("... clear walks (three own towers or more, no knight within 500)", a, b, a_game("walkClear"), 1, local))
    for i, ph in enumerate(PHASES[1:], 1):
        print(row("... clear walks on turns %d-%d" % (ph, ph + 49), a, b, a_game("walkClearBy", i), 1, local))
    print(row("clear turns from turn 50, a game", a, b, a_game("clearTurns"), 1, local))
    print(row("... of them top-ups at a tower", a, b, a_game("topClear"), 1, local))
    print(row("WAIT turns, a game", a, b, a_game("wait"), 1, local))
    print(row("walks to a mine by BUILD MINE from turn 50 with three towers or more: turns, a game", a, b, a_game("mineWalk"), 2, local))
    print(row("... runs of such turns (errands begun), a game", a, b, a_game("mineWalkRuns"), 2, local))
    print(row("... games with one, %", a, b, lambda g: 100.0 * sum(1 for v in g if v["mineWalkRuns"] > 0) / len(g), 1, local))
    print(row("... of those turns, contact turns", a, b, a_game("mineWalkContact"), 2, local))
    print(row("... HP lost to knights on them, a game", a, b, a_game("mineWalkHp"), 2, local))
    late = [v for v in b if v["firstLateMine"] is not None]
    if late:
        f = sorted(v["firstLateMine"] for v in late)
        print("\nv16's first mine from turn 50: turn %d (median), quartiles %d and %d, in %d of %d games; the late mines' rate at birth %.2f (max %.2f), %.0f %% under an own tower's cover, %.0f %% of the way to the enemy corner" % (
            statistics.median(f), f[len(f) // 4], f[3 * len(f) // 4], len(late), len(b), mean([x for v in b for x in v["lateMineRate"]]), mean([x for v in b for x in v["lateMineMax"]]),
            100.0 * sum(v["lateMineCovered"] for v in b) / max(1, sum(v["minesLate"] for v in b)), 100.0 * mean([x for v in b for x in v["lateMineFwd"]])))
    f = sorted(v["firstLateMine"] for v in a if v["firstLateMine"] is not None)
    if f:
        print("v15's: turn %d (median), in %d of %d games; rate at birth %.2f, %.0f %% covered" % (statistics.median(f), len(f), len(a), mean([x for v in a for x in v["lateMineRate"]]),
                                                                                                100.0 * sum(v["lateMineCovered"] for v in a) / max(1, sum(v["minesLate"] for v in a))))
    for n, g in (("v15", a), ("v16", b)):
        c = Counter()
        for v in g:
            c.update(v["minesLostBy"])
        print("%s's mines lost by cause: %s" % (n, ", ".join("%s %d" % (k, c[k]) for k in sorted(c))))

    print("\n## 3. The economy and the army\n")
    print(head(local))
    for t in TURNS:
        print(row("income at turn %d" % t, a, b, at("income", t), 2, local))
    print(row("income at the end", a, b, a_game("incomeEnd"), 2, local))
    for t in TURNS:
        print(row("gold earned by turn %d" % t, a, b, at("gold", t), 0, local))
    print(row("gold earned in the game", a, b, a_game("goldEnd"), 0, local))
    print(row("the opponent's gold earned in the game", a, b, a_game("theirGoldEnd"), 0, local))
    for t in (100, 200):
        print(row("the opponent's income at turn %d" % t, a, b, at("theirIncome", t), 2, local))
    for t in (100, 200):
        print(row("own mines at turn %d" % t, a, b, at("mines", t), 2, local))
    for t in (100, 200):
        print(row("own towers at turn %d" % t, a, b, at("towers", t), 2, local))
        print(row("... their mean HP", a, b, at("towerHp", t), 0, local))
        print(row("... below 700 HP", a, b, at("towersLow", t), 2, local))
    print(row("towers built, a game", a, b, a_game("towersBuilt"), 2, local))
    print(row("towers lost, a game", a, b, a_game("towersLost"), 2, local))
    print(row("knight releases, a game", a, b, a_game("releases"), 1, local))
    for i, ph in enumerate(PHASES):
        print(row("... on turns %d-%d" % (ph, ph + 49), a, b, a_game("releasesBy", i), 1, local))
    print(row("giant releases, a game", a, b, a_game("giants"), 2, local))
    print(row("the opponent's knight releases, a game", a, b, a_game("theirReleases"), 1, local))
    print(row("games with the second barracks, %", a, b, lambda g: 100.0 * sum(1 for v in g if v["bar2"] is not None) / len(g), 1, local))
    print(row("the turn of the second barracks", a, b, lambda g: mean([v["bar2"] for v in g if v["bar2"] is not None]), 1, local))

    print("\n## 4. The HP, the contact and the deaths\n")
    print(head(local))
    for i, ph in enumerate(PHASES):
        print(row("HP lost to knights on turns %d-%d, a game" % (ph, ph + 49), a, b, a_game("kd", i), 1, local))
    print(row("HP lost to knights from turn 50", a, b, a_game("kd50"), 1, local))
    print(row("HP lost to knights on turns 50-199 (the experiment's tripwire)", a, b, a_game("kd50_199"), 1, local))
    print(row("HP lost to enemy towers", a, b, a_game("td"), 1, local))
    print(row("the opponent's HP lost to our knights before turn 50", a, b, a_game("theirKdFirst"), 1, local))
    print(row("... from turn 50", a, b, a_game("theirKd50"), 1, local))
    print(row("contact turns from turn 50, a game", a, b, a_game("contact"), 1, local))
    print(row("... on a walk", a, b, a_game("contactWalk"), 1, local))
    print(row("episodes from turn 50 begun on a walk, a game", a, b, a_game("walkEp"), 2, local))
    print(row("... their HP", a, b, a_game("walkHp"), 1, local))
    print(row("episodes begun at a tower (a top-up the turn before)", a, b, a_game("towerEp"), 2, local))
    print(row("... their HP", a, b, a_game("towerHp_"), 1, local))
    print(row("other episodes", a, b, a_game("otherEp"), 2, local))
    print(row("... their HP", a, b, a_game("otherHp"), 1, local))
    print(row("queen deaths, %", a, b, share("died"), 1, local))
    print(row("enemy queens killed, %", a, b, share("killed"), 1, local))
    print(row("games to turn 250, %", a, b, share("race"), 1, local))
    print(row("games won, %", a, b, share("won"), 1, local))

    print("\n## 5. By the opponents' rating (at the fetch)\n")
    print("| opponents rated | version | games, won | deaths | lost races | dead top-ups | mines from t50 | income t100 | HP to knights 50-199 | HP before t50 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for label, lo, hi in BANDS:
        for n, g in (("v15", a), ("v16", b)):
            x = [v for v in g if lo <= v["rating"] < hi]
            if not x:
                print("| %s | %s | 0 | | | | | | | |" % (label, n))
                continue
            print("| %s | %s | %d, %.0f %% | %d | %d | %.1f | %.2f | %.2f | %.1f | %.1f |" % (
                label, n, len(x), pct(sum(1 for v in x if v["won"]), len(x)), sum(1 for v in x if v["died"]), sum(1 for v in x if not v["won"] and v["race"]),
                a_game("dead")(x), a_game("minesLate")(x), at("income", 100)(x), a_game("kd50_199")(x), a_game("kdFirst")(x)))

    print("\n## 6. Against the rating model (the logistic curve of tools/arena_compare.py at scale %.2f; each version at its own rating, v15 %.2f, v16 %.2f)\n" % (
        scale, rating["v15"], rating["v16"]))
    print("| opponents rated | v15: games, won, expected, SD | v16: games, won, expected, SD |")
    print("| --- | --- | --- |")
    for label, lo, hi in BANDS + (("all", -99, 99),):
        cells = []
        for n, g in (("v15", a), ("v16", b)):
            x = [v for v in g if lo <= v["rating"] < hi]
            ps = [1.0 / (1.0 + math.exp(-(rating[n] - v["rating"]) / scale)) for v in x]
            exp_, sd = sum(ps), math.sqrt(sum(p * (1 - p) for p in ps))
            won = sum(1 for v in x if v["won"])
            cells.append("%d, %d, %.1f, %+.1f" % (len(x), won, exp_, (won - exp_) / sd if sd else 0.0))
        print("| %s | %s | %s |" % (label, cells[0], cells[1]))
    # v16's games at v15's rating: what v15 would be expected to win against v16's field
    ps = [1.0 / (1.0 + math.exp(-(rating["v15"] - v["rating"]) / scale)) for v in b]
    print("\nv16's field at v15's rating expects %.1f wins; v16 won %d (%+.1f SD). v15's field at v16's rating expects %.1f; v15 won %d (%+.1f SD)." % (
        sum(ps), sum(1 for v in b if v["won"]), (sum(1 for v in b if v["won"]) - sum(ps)) / math.sqrt(sum(p * (1 - p) for p in ps)),
        sum(1.0 / (1.0 + math.exp(-(rating["v16"] - v["rating"]) / scale)) for v in a), sum(1 for v in a if v["won"]),
        (sum(1 for v in a if v["won"]) - sum(1.0 / (1.0 + math.exp(-(rating["v16"] - v["rating"]) / scale)) for v in a))
        / math.sqrt(sum(p * (1 - p) for p in [1.0 / (1.0 + math.exp(-(rating["v16"] - v["rating"]) / scale)) for v in a]))))

    print("\n## 7. v16's three placements, and v15's, one by one\n")
    print("| version, upload | games, won | dead top-ups | mines from t50 | upgrades | income t100 / t200 | gold earned | HP to knights <50 / 50-199 | deaths | clear walks | opp. median |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for n, g in (("v15", a), ("v16", b)):
        for u in (1, 2, 3):
            x = [v for v in g if v["upload"] == u]
            print("| %s/upload-%d | %d, %.0f %% | %.1f | %.2f | %.1f | %.2f / %.2f | %.0f | %.1f / %.1f | %.1f %% | %.1f | %.2f |" % (
                n, u, len(x), pct(sum(1 for v in x if v["won"]), len(x)), a_game("dead")(x), a_game("minesLate")(x), a_game("upgrades")(x),
                at("income", 100)(x), at("income", 200)(x), a_game("goldEnd")(x), a_game("kdFirst")(x), a_game("kd50_199")(x), share("died")(x),
                a_game("walkClear")(x), statistics.median(v["rating"] for v in x)))

    print("\n## 8. The games the errands changed most: v16's games with two late mines or more\n")
    many = sorted([v for v in b if v["minesLate"] >= 2], key=lambda v: -v["minesLate"])
    print("%d of %d games; won %d; deaths %d; income at turn 200 %.2f (the other games %.2f); HP to knights 50-199 %.1f (%.1f)" % (
        len(many), len(b), sum(1 for v in many if v["won"]), sum(1 for v in many if v["died"]), at("income", 200)(many) if many else float("nan"),
        at("income", 200)([v for v in b if v["minesLate"] < 2]), a_game("kd50_199")(many) if many else float("nan"), a_game("kd50_199")([v for v in b if v["minesLate"] < 2])))
    none = [v for v in b if v["minesLate"] == 0]
    print("v16's games without a late mine: %d; their dead top-ups %.1f a game (the games with one %.1f); won %.0f %%; length %.0f turns" % (
        len(none), a_game("dead")(none) if none else float("nan"), a_game("dead")([v for v in b if v["minesLate"] > 0]), share("won")(none) if none else float("nan"),
        mean([v["length"] for v in none])))

    def cover_rows(a, b, local):
        print(head(local))
        print(row("dead top-ups per 100 turns", a, b, ratio(lambda v: v["dead"], lambda v: v["length"], 100.0), 1, local))
        print(row("contact turns from turn 50 per 100 turns", a, b, ratio(lambda v: v["contact"], lambda v: v["length"], 100.0), 1, local))
        print(row("HP lost to knights per contact turn", a, b, ratio(lambda v: v["contactHp"], lambda v: v["contact"]), 2, local))
        for i, ph in enumerate(PHASES[1:]):
            print(row("... on turns %d-%d" % (ph, ph + 49), a, b, ratio(lambda v, i=i: v["conHpPhase"][i], lambda v, i=i: v["conPhase"][i]), 2, local))
        print(row("contact turns under three own towers or more, %", a, b, ratio(lambda v: v["con3"], lambda v: v["contact"], 100.0), 1, local))
        print(row("... under four or more, %", a, b, ratio(lambda v: v["con4"], lambda v: v["contact"], 100.0), 1, local))
        print(row("... with two own towers or fewer standing (no line), %", a, b, ratio(lambda v: v["conNoLine"], lambda v: v["contact"], 100.0), 1, local))
        for c, name in ((0, "none"), (1, "one"), (2, "two"), (3, "three"), (4, "four or more")):
            print(row("contact turns under %s own tower(s), a game" % name, a, b, a_game("conBy", c), 1, local))
            print(row("... their HP, a game", a, b, a_game("conHpBy", c), 1, local))
            print(row("... HP a contact turn", a, b, ratio(lambda v, c=c: v["conHpBy"][c], lambda v, c=c: v["conBy"][c]), 2, local))
        print(row("HP on contact turns with no line, a game", a, b, a_game("conNoLineHp"), 1, local))
        for place in ("at an own tower", "on a mine site", "on open ground"):
            print(row("episodes from turn 50 begun %s, a game" % place, a, b, lambda g, p=place: sum(v["placeEp"][p] for v in g) / float(len(g)), 2, local))
            print(row("... their HP, a game", a, b, lambda g, p=place: sum(v["placeHp"][p] for v in g) / float(len(g)), 1, local))
        for t in (100, 150, 200):
            print(row("own towers covering her at turn %d" % t, a, b, at("cov3At", t), 2, local))

    print("\n## 9. The cover on the contact turns and where the episodes begin (the v14 and v15 studies' measures)\n")
    cover_rows(a, b, local)

    print("\n## 10. The 20-22 band alone (v15 %d games, v16 %d): the band with the largest HP difference\n" % (
        sum(1 for v in a if 20 <= v["rating"] < 22), sum(1 for v in b if 20 <= v["rating"] < 22)))
    a2 = [v for v in a if 20 <= v["rating"] < 22]
    b2 = [v for v in b if 20 <= v["rating"] < 22]
    print(head(None))
    print(row("games won, %", a2, b2, share("won"), 1))
    print(row("queen deaths, %", a2, b2, share("died"), 1))
    print(row("HP lost to knights before turn 50", a2, b2, a_game("kdFirst"), 1))
    print(row("HP lost to knights on turns 50-199", a2, b2, a_game("kd50_199"), 1))
    print(row("dead top-ups, a game", a2, b2, a_game("dead"), 1))
    print(row("mines built from turn 50", a2, b2, a_game("minesLate"), 2))
    print(row("income at turn 100", a2, b2, at("income", 100), 2))
    print(row("the opponent's knight releases, a game", a2, b2, a_game("theirReleases"), 1))
    print(row("the opponent's gold earned", a2, b2, a_game("theirGoldEnd"), 0))
    print(row("contact turns from turn 50, a game", a2, b2, a_game("contact"), 1))
    print(row("HP lost to knights per contact turn", a2, b2, ratio(lambda v: v["contactHp"], lambda v: v["contact"]), 2))
    print(row("contact turns under three own towers or more, %", a2, b2, ratio(lambda v: v["con3"], lambda v: v["contact"], 100.0), 1))
    print(row("episodes begun on a walk, a game (HP)", a2, b2, a_game("walkEp"), 2))
    print(row("... their HP", a2, b2, a_game("walkHp"), 1))
    print(row("episodes begun at a tower, a game", a2, b2, a_game("towerEp"), 2))
    print(row("... their HP", a2, b2, a_game("towerHp_"), 1))
    for u in (1, 2, 3):
        x = [v for v in b2 if v["upload"] == u]
        print("- v16 upload %d in the band: %d games, won %.0f %%, deaths %d, HP 50-199 %.1f, dead top-ups %.1f" % (
            u, len(x), share("won")(x) if x else float("nan"), sum(1 for v in x if v["died"]), a_game("kd50_199")(x) if x else float("nan"), a_game("dead")(x) if x else float("nan")))
    for u in (1, 2, 3):
        x = [v for v in a2 if v["upload"] == u]
        print("- v15 upload %d in the band: %d games, won %.0f %%, deaths %d, HP 50-199 %.1f, dead top-ups %.1f" % (
            u, len(x), share("won")(x) if x else float("nan"), sum(1 for v in x if v["died"]), a_game("kd50_199")(x) if x else float("nan"), a_game("dead")(x) if x else float("nan")))


if __name__ == "__main__":
    main(sys.argv[1:])
