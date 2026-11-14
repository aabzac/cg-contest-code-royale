"""Loss anatomy of v16's (and v15's) Gold placement games, from ArenaProbe csv files.

Usage (from the repository root of the worktree):
  python -B -I <this>/losses.py [main checkout root]
Inputs: docs/data/arena-*-games/placement manifests (the 6 uploads), probe dirs
  <main>/replays/study/gold-v16-2026-11-14/probe and probe-v15.
"""
import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict

MAIN = sys.argv[1] if len(sys.argv) > 1 else "C:/Disk_D/Programming/CG/cg-contest-code-royale"
PROBE = {"v16": os.path.join(MAIN, "replays/study/gold-v16-2026-11-14/probe"),
         "v15": os.path.join(MAIN, "replays/study/gold-v16-2026-11-14/probe-v15")}
AGENTS = {"v15": {6871160: ("arena-6871160-games-2026-11-11.json", "arena-6871160-placement-2026-11-11.json"),
                  6871202: ("arena-6871202-games-2026-11-11.json", "arena-6871202-placement-2026-11-11.json"),
                  6873629: ("arena-6873629-games-2026-11-11.json", "arena-6873629-placement-2026-11-11.json")},
          "v16": {6881398: ("arena-6881398-games-2026-11-14.json", "arena-6881398-placement-2026-11-14.json"),
                  6881967: ("arena-6881967-games-2026-11-14.json", "arena-6881967-placement-2026-11-14.json"),
                  6882053: ("arena-6882053-games-2026-11-14.json", "arena-6882053-placement-2026-11-14.json")}}
SCALE = 2.894054746942059  # replays/arena/v16/gold/upload-03/checks/arena-compare.json (league gold scale)
BANDS = (("<17", -99, 17), ("17-20", 17, 20), ("20-22", 20, 22), ("22+", 22, 99))
PHASES = (0, 50, 100, 150, 200)
INT = {"gid", "seat", "us", "t", "hp", "hpAfter", "kd", "td", "gold", "income", "site", "touch", "touchHp", "targetCov", "T", "M", "B", "nearTHp", "k250",
       "k500", "k800", "eKnights", "oKnights", "eGiants", "covFree", "covFreeGold", "minesCov", "towersLow", "thpSum", "qCov", "eTow", "kHpMax500", "kHpSum500",
       "kHpSum250", "towersCov", "minTHp", "towersIn510", "towersIn400", "bestCov180", "bestCov300", "bestCovFull300", "barracks", "dist", "enemyTowers",
       "enemyTowerHp", "goldLeft", "damage", "contactTurns", "maxMine", "rate", "covered"}
FLOAT = {"qx", "qy", "targetDist", "nearT", "nearK", "nearCovFree", "nearFree", "fwd", "x", "y", "homeDist", "ownQueenDist", "enemyQueenDist", "minTDist",
         "lowTDist", "lowTCovDist"}


def read(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            for k, v in r.items():
                if k in INT:
                    r[k] = int(v)
                elif k in FLOAT:
                    r[k] = float(v)
            rows.append(r)
    return rows


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / float(len(xs)) if xs else float("nan")


def band(r):
    for name, lo, hi in BANDS:
        if lo <= r < hi:
            return name


def meta(name):
    out = {}
    for upload, (agent, (manifest, snapshot)) in enumerate(sorted(AGENTS[name].items()), 1):
        p = json.load(open(os.path.join("docs", "data", snapshot), encoding="utf-8"))
        keep = {g["gameId"] for g in p["battles"]["games"] if g["done"]}
        assert len(keep) == 90, (name, agent, len(keep))
        m = json.load(open(os.path.join("docs", "data", manifest), encoding="utf-8"))
        for g in m["games"]:
            if g["gameId"] not in keep:
                continue
            seat = g["seat"]
            out[g["gameId"]] = {"rating": g["opponent"]["ratingAtFetch"], "opp": g["opponent"]["pseudo"], "seat": seat, "upload": upload,
                                "won": g["ranks"][seat] < g["ranks"][1 - seat], "scores": g["scores"], "removed": min(g["scores"]) < 0}
    return out


def fit_rating(games):
    r = 20.0
    for _ in range(100):
        p = [1 / (1 + math.exp(-(r - s) / SCALE)) for _, s in games]
        grad = sum(y - q for (y, _), q in zip(games, p)) / SCALE
        curv = sum(q * (1 - q) for q in p) / SCALE ** 2
        r += grad / curv
    p = [1 / (1 + math.exp(-(r - s) / SCALE)) for _, s in games]
    return r, sum(q * (1 - q) for q in p)


def phase_of(t):
    return min(4, t // 50)


def walking(r):
    return r["cmd"] == "M" or (r["cmd"] == "B" and r["touch"] != r["site"])


def game(rs, ts, info):
    v = dict(info)
    v["len"] = len(rs)
    v["start"] = rs[0]["hp"]
    v["died"] = rs[-1]["hpAfter"] <= 0
    v["killed"] = ts[-1]["hpAfter"] <= 0
    v["final"] = rs[-1]["hpAfter"] - ts[-1]["hpAfter"]
    if v["removed"]:
        c = "removed"
    elif v["died"] and v["killed"]:
        c = "double death"
    elif v["died"]:
        c = "death"
    elif v["killed"]:
        c = "kill"
    else:
        c = "race"
    v["how"] = c
    v["cls"] = ("won " if v["won"] else "lost ") + c
    # per phase losses
    for who, rows in (("o", rs), ("e", ts)):
        v[who + "kd"] = [0] * 5
        v[who + "td"] = [0] * 5
        v[who + "lost"] = [0] * 5
        for r in rows:
            p = phase_of(r["t"])
            v[who + "kd"][p] += r["kd"]
            v[who + "td"][p] += r["td"]
            v[who + "lost"][p] += r["hp"] - r["hpAfter"]
    v["deficit"] = [v["olost"][p] - v["elost"][p] for p in range(5)]
    # gap series after each turn
    th = {r["t"]: r for r in ts}
    gap = []
    for r in rs:
        e = th.get(r["t"])
        if e is None:
            break
        gap.append((r["t"], r["hpAfter"] - e["hpAfter"]))
    v["gap"] = gap
    # last turn after which the gap stays negative (the opening of the losing deficit)
    t_open = None
    for t, g in reversed(gap):
        if g >= 0:
            break
        t_open = t
    v["tOpen"] = t_open
    # the 25-turn window of the largest gap drop
    gd = dict(gap)
    best, bt = 0, None
    for t, g in gap:
        g0 = gd.get(t - 25, 0 if t >= 25 else None)
        if t < 25:
            g0 = 0
        if g0 is None:
            continue
        if g - g0 < best:
            best, bt = g - g0, t - 25
    v["worstDrop"], v["worstAt"] = best, bt
    v["rs"], v["ts"] = rs, ts
    at = {r["t"]: r for r in rs}
    v["at"] = at
    v["th"] = th
    return v


def load(name):
    m = meta(name)
    g = defaultdict(list)
    for r in read(os.path.join(PROBE[name], "turns.csv")):
        if r["gid"] in m:
            g[(r["gid"], r["us"])].append(r)
    games = []
    for gid, info in m.items():
        rs = sorted(g[(gid, 1)], key=lambda r: r["t"])
        ts = sorted(g[(gid, 0)], key=lambda r: r["t"])
        assert rs and ts, (name, gid)
        v = game(rs, ts, info)
        v["gid"] = gid
        games.append(v)
    r, info = fit_rating([(1 if v["won"] else 0, v["rating"]) for v in games])
    for v in games:
        v["p"] = 1 / (1 + math.exp(-(r - v["rating"]) / SCALE))
    waves = defaultdict(list)
    for w in read(os.path.join(PROBE[name], "waves.csv")):
        if w["gid"] in m:
            waves[w["gid"]].append(w)
    events = defaultdict(list)
    for e in read(os.path.join(PROBE[name], "events.csv")):
        if e["gid"] in m:
            events[e["gid"]].append(e)
    for v in games:
        v["waves"] = waves[v["gid"]]
        v["events"] = events[v["gid"]]
    return games, r, info


def f1(x, d=1):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    return ("%." + str(d) + "f") % x


def main():
    data = {}
    for n in ("v16", "v15"):
        data[n] = load(n)
    out = []
    P = out.append
    for n in ("v16", "v15"):
        games, r, info = data[n]
        P("=" * 100)
        P("%s: %d games, won %d; fitted rating %.2f (scale %.3f), Fisher sum p(1-p) %.1f -> one flipped game = %.3f rating points over these 270 games, %.3f over one 90-game placement" % (
            n, len(games), sum(v["won"] for v in games), r, SCALE, info, SCALE / info, 3 * SCALE / info))
        P("1. Results by class")
        c = Counter(v["cls"] for v in games)
        for k, x in c.most_common():
            P("   %-20s %3d" % (k, x))
        P("2. Losses by band x class (and wins / expected wins at the fitted rating)")
        P("   band   games  won  exp.won  diff   | lost death  lost race  (race lost by <=10 HP) other  | seat0 W-L  seat1 W-L")
        for b, _, _ in BANDS + (("all", 0, 0),):
            gs = [v for v in games if b == "all" or band(v["rating"]) == b]
            w = sum(v["won"] for v in gs)
            ew = sum(v["p"] for v in gs)
            sd = math.sqrt(sum(v["p"] * (1 - v["p"]) for v in gs))
            ld = sum(1 for v in gs if v["cls"] == "lost death")
            lr = sum(1 for v in gs if v["cls"] == "lost race")
            lr10 = sum(1 for v in gs if v["cls"] == "lost race" and v["final"] >= -10)
            lo = sum(1 for v in gs if not v["won"] and v["cls"] not in ("lost death", "lost race"))
            s0 = [v for v in gs if v["seat"] == 0]
            s1 = [v for v in gs if v["seat"] == 1]
            P("   %-6s %4d  %4d  %6.1f  %+5.1f (%+.1f SD) | %4d        %4d       (%3d)                  %3d    | %3d-%-3d    %3d-%-3d" % (
                b, len(gs), w, ew, w - ew, (w - ew) / sd if sd else 0, ld, lr, lr10, lo, sum(v["won"] for v in s0), sum(not v["won"] for v in s0),
                sum(v["won"] for v in s1), sum(not v["won"] for v in s1)))
        P("   losses by seat x class: " + ", ".join("seat%d %s %d" % (s, k, sum(1 for v in games if v["seat"] == s and v["cls"] == k))
                                                  for s in (0, 1) for k in ("lost death", "lost race")))
        P("3. HP per phase (mean per game): ours lost (kd / td) vs theirs lost (kd / td); deficit = ours - theirs")
        P("   class         n  | " + " | ".join("%3d-%3d" % (a, a + 50) for a in PHASES) + " | total")
        for k in ("won race", "won kill", "lost race", "lost death"):
            gs = [v for v in games if v["cls"] == k]
            if not gs:
                continue
            line_o = []
            line_e = []
            line_d = []
            for p in range(5):
                line_o.append("%4.1f(%4.1f/%3.1f)" % (mean([v["olost"][p] for v in gs]), mean([v["okd"][p] for v in gs]), mean([v["otd"][p] for v in gs])))
                line_e.append("%4.1f(%4.1f/%3.1f)" % (mean([v["elost"][p] for v in gs]), mean([v["ekd"][p] for v in gs]), mean([v["etd"][p] for v in gs])))
                line_d.append("%+15.1f" % mean([v["deficit"][p] for v in gs]))
            P("   %-11s %3d ours  %s | %4.1f" % (k, len(gs), " | ".join(line_o), mean([sum(v["olost"]) for v in gs])))
            P("   %-11s     theirs%s | %4.1f" % ("", " | ".join(line_e), mean([sum(v["elost"]) for v in gs])))
            P("   %-11s     defic.%s | %+4.1f" % ("", " | ".join(line_d), mean([sum(v["deficit"]) for v in gs])))
            # games alive at each phase start
            P("   %-11s     alive at phase start: %s" % ("", " ".join("%3d" % sum(1 for v in gs if v["len"] > a) for a in PHASES)))
        P("4. Deficit per phase by band (losses only; lost race / lost death), mean per game")
        for k in ("lost race", "lost death"):
            for b, _, _ in BANDS:
                gs = [v for v in games if v["cls"] == k and band(v["rating"]) == b]
                if not gs:
                    continue
                P("   %-10s %-6s n=%3d deficit %s | ours kd %s | ours td %s | theirs kd %s | theirs td %s" % (
                    k, b, len(gs), " ".join("%+5.1f" % mean([v["deficit"][p] for v in gs]) for p in range(5)),
                    " ".join("%4.1f" % mean([v["okd"][p] for v in gs]) for p in range(5)),
                    " ".join("%4.1f" % mean([v["otd"][p] for v in gs]) for p in range(5)),
                    " ".join("%4.1f" % mean([v["ekd"][p] for v in gs]) for p in range(5)),
                    " ".join("%4.1f" % mean([v["etd"][p] for v in gs]) for p in range(5))))
        P("5. Counterfactual flips (lost races: margin + half the phase's positive deficit > 0, tie to seat 0;")
        P("   deaths: survives if our loss less half the phase's positive deficit < start HP; 'ahead' = survives and HP > theirs at the death turn)")
        lr = [v for v in games if v["cls"] == "lost race"]
        ld = [v for v in games if v["cls"] == "lost death"]

        def race_flip(v, red):
            m = v["final"] + red
            return m > 0 or (m == 0 and v["seat"] == 0)

        for p in range(5):
            fr = sum(1 for v in lr if race_flip(v, max(0, v["deficit"][p]) / 2.0))
            fr_kd = sum(1 for v in lr if race_flip(v, v["okd"][p] / 2.0))
            fr_td = sum(1 for v in lr if race_flip(v, v["otd"][p] / 2.0))
            sv = ah = sv_kd = ah_kd = 0
            for v in ld:
                red = max(0, v["deficit"][p]) / 2.0
                hp_end = v["rs"][-1]["hpAfter"] + red
                if hp_end > 0:
                    sv += 1
                    if hp_end > v["ts"][-1]["hpAfter"]:
                        ah += 1
                red = v["okd"][p] / 2.0
                hp_end = v["rs"][-1]["hpAfter"] + red
                if hp_end > 0:
                    sv_kd += 1
                    if hp_end > v["ts"][-1]["hpAfter"]:
                        ah_kd += 1
            P("   phase %3d-%3d: races flipped by halving the deficit %2d of %d (halving our kd %2d, our td %2d); deaths survived %2d of %d (ahead %2d); halving our kd: survived %2d (ahead %2d)" % (
                PHASES[p], PHASES[p] + 50, fr, len(lr), fr_kd, fr_td, sv, len(ld), ah, sv_kd, ah_kd))
        fr = sum(1 for v in lr if race_flip(v, sum(max(0, d) for d in v["deficit"]) / 2.0))
        P("   all phases' positive deficits halved: races flipped %d of %d" % (fr, len(lr)))
        P("   lost-race margin distribution (our final HP - theirs): " + ", ".join("%s %d" % (lab, sum(1 for v in lr if lo <= -v["final"] <= hi))
                                                                          for lab, lo, hi in (("0", 0, 0), ("1-5", 1, 5), ("6-10", 6, 10), ("11-20", 11, 20), ("21-40", 21, 40), (">40", 41, 999))))
        P("   death turn distribution: " + ", ".join("%d-%d %d" % (a, a + 49, sum(1 for v in ld if a <= v["len"] - 1 < a + 50)) for a in PHASES))
        P("   deaths: HP needed to survive (1 - final hpAfter) median %s; our HP at turn (death-25) mean %.1f vs theirs %.1f; final enemy HP mean %.1f" % (
            sorted(1 - v["rs"][-1]["hpAfter"] for v in ld)[len(ld) // 2] if ld else "-",
            mean([v["at"].get(v["len"] - 26, v["rs"][0])["hpAfter"] for v in ld]),
            mean([v["th"].get(v["len"] - 26, v["ts"][0])["hpAfter"] for v in ld]), mean([v["ts"][-1]["hpAfter"] for v in ld])))
        P("   deaths: the last 25 turns: our kd %.1f td %.1f; enemy knights within 250 at death-1 %.1f, within 500 %.1f; our towers %.1f, towersCov %.1f, enemy giants %.1f" % (
            mean([sum(r["kd"] for r in v["rs"][-25:]) for v in ld]), mean([sum(r["td"] for r in v["rs"][-25:]) for v in ld]),
            mean([v["rs"][-1]["k250"] for v in ld]), mean([v["rs"][-1]["k500"] for v in ld]), mean([v["rs"][-1]["T"] for v in ld]),
            mean([v["rs"][-1]["towersCov"] for v in ld]), mean([v["rs"][-1]["eGiants"] for v in ld])))
        P("6. When the losing gap opens (last turn after which our HP stays below theirs) and the 25-turn window of the largest gap drop")
        for k in ("lost race", "lost death", "won race"):
            gs = [v for v in games if v["cls"] == k]
            to = [v["tOpen"] for v in gs if v["tOpen"] is not None]
            to.sort()
            hist = Counter(min(4, t // 50) for t in to)
            P("   %-10s n=%3d tOpen known %3d, median %s, by phase %s; never behind at the end %d; worst drop window start median %s, drop mean %.1f" % (
                k, len(gs), len(to), to[len(to) // 2] if to else "-", [hist.get(i, 0) for i in range(5)], len(gs) - len(to),
                sorted(v["worstAt"] for v in gs if v["worstAt"] is not None)[len(gs) // 2] if gs else "-", mean([v["worstDrop"] for v in gs])))
        P("7. State in the 25-turn worst-drop window (means over window turns), ours | theirs")
        cols = ("T", "towersCov", "qCov", "k250", "k500", "eGiants", "income", "M", "B", "oKnights", "eKnights")
        P("   class       n  " + " ".join("%9s" % c for c in cols) + "  walk%  | kd/turn td/turn")
        for k in ("lost race", "lost death", "won race", "won kill"):
            gs = [v for v in games if v["cls"] == k and v["worstAt"] is not None]
            if not gs:
                continue
            for who in ("o", "e"):
                vals = defaultdict(list)
                for v in gs:
                    src = v["at"] if who == "o" else v["th"]
                    for t in range(v["worstAt"], v["worstAt"] + 25):
                        r = src.get(t)
                        if r is None:
                            continue
                        for cc in cols:
                            vals[cc].append(r[cc])
                        vals["walk"].append(1 if walking(r) else 0)
                        vals["kd"].append(r["kd"])
                        vals["td"].append(r["td"])
                P("   %-10s %3d %s %s  %5.1f  | %5.2f %5.2f" % (k if who == "o" else "", len(gs), "ours  " if who == "o" else "theirs",
                                                          " ".join("%9.2f" % mean(vals[cc]) for cc in cols), 100 * mean(vals["walk"]), mean(vals["kd"]), mean(vals["td"])))
        P("   worst-drop window start by phase: " + ", ".join("%s %s" % (k, [sum(1 for v in games if v["cls"] == k and v["worstAt"] is not None and min(4, max(0, v["worstAt"]) // 50) == i) for i in range(5)])
                                                     for k in ("lost race", "lost death")))
        P("8. State at turns 50/100/150 by class (ours | theirs): towers T, income, mines M, knights alive (oKnights), our HP-their HP")
        for k in ("won race", "won kill", "lost race", "lost death"):
            gs = [v for v in games if v["cls"] == k]
            parts = []
            for t in (50, 100, 150):
                o = [v["at"][t] for v in gs if t in v["at"]]
                e = [v["th"][t] for v in gs if t in v["th"]]
                parts.append("t%d(n%d) T %.1f|%.1f inc %.1f|%.1f M %.1f|%.1f kn %.1f|%.1f gap %+.1f" % (
                    t, len(o), mean([r["T"] for r in o]), mean([r["T"] for r in e]), mean([r["income"] for r in o]), mean([r["income"] for r in e]),
                    mean([r["M"] for r in o]), mean([r["M"] for r in e]), mean([r["oKnights"] for r in o]), mean([r["oKnights"] for r in e]),
                    mean([v["at"][t]["hpAfter"] - v["th"][t]["hpAfter"] for v in gs if t in v["at"] and t in v["th"]])))
            P("   %-10s %3d %s" % (k, len(gs), " ; ".join(parts)))
        P("9. Waves: knight releases per game (ours | theirs), mean damage per release; giants released (ours | theirs)")
        for k in ("won race", "won kill", "lost race", "lost death"):
            gs = [v for v in games if v["cls"] == k]
            ok = [w for v in gs for w in v["waves"] if w["us"] == 1 and w["type"] == "K"]
            ek = [w for v in gs for w in v["waves"] if w["us"] == 0 and w["type"] == "K"]
            og = [w for v in gs for w in v["waves"] if w["us"] == 1 and w["type"] == "G"]
            eg = [w for v in gs for w in v["waves"] if w["us"] == 0 and w["type"] == "G"]
            oa = [w for v in gs for w in v["waves"] if w["us"] == 1 and w["type"] == "A"]
            ea = [w for v in gs for w in v["waves"] if w["us"] == 0 and w["type"] == "A"]
            P("   %-10s %3d K releases %.1f|%.1f dmg/rel %.2f|%.2f dist %.0f|%.0f; giants %.2f|%.2f (games with enemy giants %d%%); archers %.2f|%.2f" % (
                k, len(gs), len(ok) / len(gs), len(ek) / len(gs), mean([w["damage"] for w in ok]), mean([w["damage"] for w in ek]),
                mean([w["dist"] for w in ok]), mean([w["dist"] for w in ek]), len(og) / len(gs), len(eg) / len(gs),
                100 * sum(1 for v in gs if any(w["us"] == 0 and w["type"] == "G" for w in v["waves"])) / len(gs), len(oa) / len(gs), len(ea) / len(gs)))
        P("10. Tower losses (events): our towers lost per game by cause; mines lost by cause")
        for k in ("won race", "won kill", "lost race", "lost death"):
            gs = [v for v in games if v["cls"] == k]
            tl = Counter(e["cause"] for v in gs for e in v["events"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER")
            ml = Counter(e["cause"] for v in gs for e in v["events"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "MINE")
            etl = Counter(e["cause"] for v in gs for e in v["events"] if e["us"] == 0 and e["event"] == "lost" and e["kind"] == "TOWER")
            eml = Counter(e["cause"] for v in gs for e in v["events"] if e["us"] == 0 and e["event"] == "lost" and e["kind"] == "MINE")
            P("   %-10s ours towers %s mines %s | theirs towers %s mines %s" % (
                k, {a: round(b / len(gs), 2) for a, b in tl.items()}, {a: round(b / len(gs), 2) for a, b in ml.items()},
                {a: round(b / len(gs), 2) for a, b in etl.items()}, {a: round(b / len(gs), 2) for a, b in eml.items()}))
    # loss lists
    for n in ("v16",):
        games = data[n][0]
        P("=" * 100)
        P("11. %s: every loss to an opponent rated below 17" % n)
        for v in sorted([v for v in games if not v["won"] and v["rating"] < 17], key=lambda v: v["rating"]):
            a100 = v["at"].get(100)
            e100 = v["th"].get(100)
            P("   %d %-14s %5.2f seat%d %-11s len %3d final %+4d tOpen %s worst drop %+d at %s | deficit/phase %s | ours kd %s td %s | theirs kd %s | t100 T %s|%s inc %s|%s gold earned %d|%d eGiants max %d" % (
                v["gid"], v["opp"][:14], v["rating"], v["seat"], v["cls"], v["len"], v["final"], v["tOpen"], v["worstDrop"], v["worstAt"],
                " ".join("%+d" % d for d in v["deficit"]), sum(v["okd"]), sum(v["otd"]), sum(v["ekd"]),
                a100["T"] if a100 else "-", e100["T"] if e100 else "-", a100["income"] if a100 else "-", e100["income"] if e100 else "-",
                sum(r["income"] for r in v["rs"]), sum(r["income"] for r in v["ts"]), max(r["eGiants"] for r in v["rs"])))
    out_s = "\n".join(out)
    print(out_s)


if __name__ == "__main__":
    main()
