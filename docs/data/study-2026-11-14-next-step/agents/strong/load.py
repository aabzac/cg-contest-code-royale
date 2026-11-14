"""Shared loader for the strong-players comparison (2026-11-14, workflow label 'strong').
Reads ArenaProbe csv files (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java) of v15/v16's Gold placement games
(main checkout replays/study/gold-v16-2026-11-14/probe{,-v15}) and of the Legend top corpus (probe run into this scratch dir),
and computes one feature record per player-game."""
import csv
import json
import os
import statistics
from collections import Counter, defaultdict

REPO = "C:/Disk_D/Programming/CG/cg-contest-code-royale/.claude/worktrees/bot-strategy-next-step-043939"
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
HERE = os.path.dirname(os.path.abspath(__file__))
PROBES = {"v16": MAIN + "/replays/study/gold-v16-2026-11-14/probe", "v15": MAIN + "/replays/study/gold-v16-2026-11-14/probe-v15"}
LEGEND_PROBE = HERE + "/legend-probe"
LEGEND_FEAT = MAIN + "/replays/study/gold-v12-2026-11-08/features-legend.csv"
AGENTS = {"v15": {6871160: ("arena-6871160-games-2026-11-11.json", "arena-6871160-placement-2026-11-11.json"),
                  6871202: ("arena-6871202-games-2026-11-11.json", "arena-6871202-placement-2026-11-11.json"),
                  6873629: ("arena-6873629-games-2026-11-11.json", "arena-6873629-placement-2026-11-11.json")},
          "v16": {6881398: ("arena-6881398-games-2026-11-14.json", "arena-6881398-placement-2026-11-14.json"),
                  6881967: ("arena-6881967-games-2026-11-14.json", "arena-6881967-placement-2026-11-14.json"),
                  6882053: ("arena-6882053-games-2026-11-14.json", "arena-6882053-placement-2026-11-14.json")}}
BOSS_GAME = 920054964

INT = {"gid", "seat", "us", "t", "hp", "hpAfter", "kd", "td", "gold", "income", "site", "touch", "touchHp", "targetCov", "T", "M", "B", "nearTHp", "k250", "k500",
       "k800", "eKnights", "oKnights", "eGiants", "covFree", "covFreeGold", "minesCov", "towersLow", "thpSum", "qCov", "eTow", "barracks", "dist", "enemyTowers",
       "enemyTowerHp", "goldLeft", "damage", "contactTurns", "maxMine", "rate", "covered", "kHpMax500", "kHpSum500", "kHpSum250", "towersCov", "minTHp",
       "towersIn510", "towersIn400", "bestCov180", "bestCov300", "bestCovFull300"}
FLOAT = {"qx", "qy", "targetDist", "nearT", "nearK", "nearCovFree", "nearFree", "fwd", "x", "y", "homeDist", "ownQueenDist", "enemyQueenDist", "minTDist",
         "lowTDist", "lowTCovDist"}
W, H = 1920, 1000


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
    return sum(xs) / float(len(xs)) if xs else None


def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else float("nan")


def placement_ids(snapshot):
    p = json.load(open(os.path.join(REPO, "docs", "data", snapshot), encoding="utf-8"))
    return {g["gameId"] for g in p["battles"]["games"] if g["done"]}


def arena_meta(name):
    out = {}
    for upload, (agent, (manifest, snapshot)) in enumerate(sorted(AGENTS[name].items()), 1):
        keep = placement_ids(snapshot)
        m = json.load(open(os.path.join(REPO, "docs", "data", manifest), encoding="utf-8"))
        for g in m["games"]:
            if g["gameId"] not in keep:
                continue
            seat = g["seat"]
            out[g["gameId"]] = {"rating": g["opponent"]["ratingAtFetch"], "opp": g["opponent"]["pseudo"] or str(g["opponent"]["agentId"]),
                                "oppAgent": g["opponent"]["agentId"], "seat": seat, "upload": upload,
                                "won": g["ranks"][seat] < g["ranks"][1 - seat], "scores": g["scores"], "version": name}
    return out


# ---------------------------------------------------------------- turn classes
def cls(r):
    """What the queen does on a turn (probe columns)."""
    if r["cmd"] == "M":
        return "kite" if r["k250"] > 0 else "move"
    if r["cmd"] == "B":
        touching = r["touch"] == r["site"]
        if r["what"] == "TOWER" and touching and r["touchKind"] == "T":
            if r["k250"] > 0:
                return "topup-under-knights"
            return "pump>=700" if r["touchHp"] >= 700 else "topup<700"
        if not touching:
            return "walk-to-build" if r["k250"] == 0 else "walk-under-knights"
        if r["what"] == "MINE" and r["touchKind"] == "M":
            return "upgrade"
        return "build-on-touch"
    return "wait"


CLASSES = ("topup<700", "pump>=700", "topup-under-knights", "upgrade", "build-on-touch", "walk-to-build", "walk-under-knights", "kite", "move", "wait")


def home(seat):
    return (0.0, 0.0) if seat == 0 else (float(W), float(H))


def fwd_of(seat, x, y):
    hx, hy = home(seat)
    ex, ey = W - hx, H - hy
    dx, dy = ex - hx, ey - hy
    return ((x - hx) * dx + (y - hy) * dy) / (dx * dx + dy * dy)


def short(kind):
    return {"MINE": "M", "TOWER": "T", "BARRACKS-K": "BK", "BARRACKS-A": "BA", "BARRACKS-G": "BG"}.get(kind, kind)


TS = (25, 50, 75, 100, 150, 200)


def features(rs, ts, ev, wv_own, wv_foe):
    """One player-game: rs the player's rows (sorted by t), ts the other side's rows, ev the player's events,
    wv_own the player's releases, wv_foe the other side's releases."""
    seat = rs[0]["seat"]
    n = len(rs)
    f = {"turns": n, "died": rs[-1]["hpAfter"] <= 0, "killed": ts[-1]["hpAfter"] <= 0, "finalHp": rs[-1]["hpAfter"], "startHp": rs[0]["hp"],
         "foeFinalHp": ts[-1]["hpAfter"]}
    built = sorted([e for e in ev if e["event"] == "built"], key=lambda e: e["t"])
    first = {}
    for e in built:
        first.setdefault(short(e["kind"]), e["t"])
    f["firstM"], f["firstT"], f["firstBK"] = first.get("M"), first.get("T"), first.get("BK")
    f["firstBG"], f["firstBA"] = first.get("BG"), first.get("BA")
    f["opening"] = " ".join(short(e["kind"]) for e in built[:3])
    f["opening4"] = " ".join(short(e["kind"]) for e in built[:4])
    nth_tower = [e["t"] for e in built if e["kind"] == "TOWER"]
    f["tower2"] = nth_tower[1] if len(nth_tower) > 1 else None
    f["tower3"] = nth_tower[2] if len(nth_tower) > 2 else None
    nth_mine = [e["t"] for e in built if e["kind"] == "MINE"]
    f["mine2"] = nth_mine[1] if len(nth_mine) > 1 else None
    f["mine3"] = nth_mine[2] if len(nth_mine) > 2 else None
    mines = [e for e in built if e["kind"] == "MINE"]
    f["minesBuilt"] = len(mines)
    f["mineHomeDist"] = [e["homeDist"] for e in mines]
    f["mineFwd"] = [e["fwd"] for e in mines]
    f["mineMax"] = [e["maxMine"] for e in mines]
    f["mineCovered"] = [e["covered"] for e in mines]
    f["towersBuilt"] = sum(1 for e in built if e["kind"] == "TOWER")
    f["towerHomeDist"] = [e["homeDist"] for e in built if e["kind"] == "TOWER"]
    f["towerFwd"] = [e["fwd"] for e in built if e["kind"] == "TOWER"]
    bk = [e for e in built if e["kind"] == "BARRACKS-K"]
    f["bkBuilt"] = len(bk)
    f["bkFwd"] = [e["fwd"] for e in bk]
    f["bkHomeDist"] = [e["homeDist"] for e in bk]
    f["bkFirstFwd"] = bk[0]["fwd"] if bk else None
    f["bkFirstHome"] = bk[0]["homeDist"] if bk else None
    f["bgBuilt"] = sum(1 for e in built if e["kind"] == "BARRACKS-G")
    f["baBuilt"] = sum(1 for e in built if e["kind"] == "BARRACKS-A")
    lost = [e for e in ev if e["event"] == "lost"]
    f["minesLost"] = sum(1 for e in lost if e["kind"] == "MINE" and e["cause"] != "rebuilt")
    f["minesLostCreep"] = sum(1 for e in lost if e["kind"] == "MINE" and e["cause"] in ("creep", "queen"))
    f["towersLost"] = sum(1 for e in lost if e["kind"] == "TOWER" and e["cause"] != "rebuilt")
    f["bkLost"] = sum(1 for e in lost if e["kind"].startswith("BARRACKS") and e["cause"] != "rebuilt")
    f["lastNewBuild"] = built[-1]["t"] if built else None
    at = {r["t"]: r for r in rs}
    for t in TS:
        r = at.get(t)
        f["T%d" % t] = r["T"] if r else None
        f["M%d" % t] = r["M"] if r else None
        f["B%d" % t] = r["B"] if r else None
        f["inc%d" % t] = r["income"] if r else None
        f["thp%d" % t] = (r["thpSum"] / float(r["T"]) if r["T"] else 0.0) if r else None
        f["thpSum%d" % t] = r["thpSum"] if r else None
        f["hp%d" % t] = r["hp"] if r else None
        f["oK%d" % t] = r["oKnights"] if r else None
        f["gold%d" % t] = r["gold"] if r else None
        f["earned%d" % t] = sum(q["income"] for q in rs if q["t"] < t) if r else None
    f["maxIncome"] = max(r["income"] for r in rs)
    f["earned"] = sum(r["income"] for r in rs)
    f["earnedPer100"] = 100.0 * f["earned"] / n
    f["bank"] = mean([r["gold"] for r in rs])
    f["upgrades"] = sum(1 for r in rs if cls(r) == "upgrade")
    c = Counter(cls(r) for r in rs)
    f["cls"] = {k: c.get(k, 0) / float(n) for k in CLASSES}
    c50 = Counter(cls(r) for r in rs if r["t"] >= 50)
    n50 = sum(c50.values())
    f["cls50"] = {k: c50.get(k, 0) / float(n50) for k in CLASSES} if n50 else None
    c0 = Counter(cls(r) for r in rs if r["t"] < 50)
    n0 = sum(c0.values())
    f["cls0"] = {k: c0.get(k, 0) / float(n0) for k in CLASSES} if n0 else None
    f["topups"] = c.get("topup<700", 0) + c.get("pump>=700", 0) + c.get("topup-under-knights", 0)
    # Contact: an enemy knight within 250 of the queen.
    con = [r for r in rs if r["k250"] > 0]
    f["contact"] = len(con)
    f["contactShare"] = len(con) / float(n)
    f["kd"] = sum(r["kd"] for r in rs)
    f["td"] = sum(r["td"] for r in rs)
    f["kdCon"] = sum(r["kd"] for r in con)
    f["kdPhase"] = [sum(r["kd"] for r in rs if a <= r["t"] < a + 50) for a in (0, 50, 100, 150, 200)]
    f["conPhase"] = [sum(1 for r in con if a <= r["t"] < a + 50) for a in (0, 50, 100, 150, 200)]
    f["foeKdPhase"] = [sum(r["kd"] for r in ts if a <= r["t"] < a + 50) for a in (0, 50, 100, 150, 200)]
    f["conCov"] = Counter(min(r["towersCov"], 3) for r in con)
    f["conCovHp"] = Counter()
    for r in con:
        f["conCovHp"][min(r["towersCov"], 3)] += r["kd"]
    f["firstContact"] = min([r["t"] for r in con] or [None])
    # Where the queen stands: her forward share, uncovered turns, distance to the nearest own tower.
    f["qFwd"] = mean([fwd_of(seat, r["qx"], r["qy"]) for r in rs if r["t"] >= 50])
    f["qFwdAll"] = mean([fwd_of(seat, r["qx"], r["qy"]) for r in rs])
    f["uncov50"] = mean([1.0 if r["towersCov"] == 0 else 0.0 for r in rs if r["t"] >= 50])
    f["cov2_50"] = mean([1.0 if r["towersCov"] >= 2 else 0.0 for r in rs if r["t"] >= 50])
    # Moves away from towers: MOVE turns (no knights within 250) that end farther from the nearest own tower.
    away = 0
    for a, b in zip(rs, rs[1:]):
        if a["cmd"] == "M" and a["k250"] == 0 and a["nearT"] >= 0 and b["nearT"] >= 0 and b["nearT"] > a["nearT"] + 20:
            away += 1
    f["movesAway"] = away / float(n)
    # Releases (training starts) of the player: knights, giants, archers.
    kr = [w for w in wv_own if w["type"] == "K"]
    f["kRel"] = len(kr)
    f["kRelPer100"] = 100.0 * len(kr) / n
    f["kBatches"] = sum(w["barracks"] for w in kr)
    f["kBatchesPer100"] = 100.0 * f["kBatches"] / n
    f["gRel"] = sum(1 for w in wv_own if w["type"] == "G")
    f["aRel"] = sum(1 for w in wv_own if w["type"] == "A")
    f["firstRel"] = kr[0]["t"] if kr else None
    f["firstRelDist"] = kr[0]["dist"] if kr else None
    f["firstRelDmg"] = kr[0]["damage"] if kr else None
    f["firstRelCon"] = kr[0]["contactTurns"] if kr else None
    f["firstRelFoeTowers"] = kr[0]["enemyTowers"] if kr else None
    f["firstRelFoeTowerHp"] = kr[0]["enemyTowerHp"] if kr else None
    f["relDist"] = [w["dist"] for w in kr]
    f["relGoldLeft"] = [w["goldLeft"] for w in kr]
    f["relDmg"] = [w["damage"] for w in kr]
    f["rel2"] = kr[1]["t"] if len(kr) > 1 else None
    f["kRel50"] = sum(1 for w in kr if w["t"] < 50)
    f["kRel100"] = sum(1 for w in kr if w["t"] < 100)
    f["doubleRel"] = sum(1 for w in kr if w["barracks"] >= 2)
    # How the player meets the other side's first knight release.
    fk = [w for w in wv_foe if w["type"] == "K"]
    if fk:
        t0 = fk[0]["t"]
        win = [r for r in rs if t0 < r["t"] <= t0 + 35]
        f["fwT0"] = t0
        f["fwDmg"] = sum(r["kd"] for r in win if r["k250"] > 0)
        f["fwCon"] = sum(1 for r in win if r["k250"] > 0)
        first_con = next((r for r in win if r["k250"] > 0), None)
        f["fwConT"] = first_con["t"] if first_con else None
        f["fwTowersAtCon"] = first_con["T"] if first_con else (win[0]["T"] if win else None)
        f["fwTowerHpAtCon"] = first_con["thpSum"] if first_con else (win[0]["thpSum"] if win else None)
        f["fwCovAtCon"] = mean([r["towersCov"] for r in win if r["k250"] > 0]) if first_con else None
        f["fwCls"] = Counter(cls(r) for r in win)
        f["fwWinLen"] = len(win)
        f["fwFoeBatch"] = fk[0]["barracks"]
        f["fwFoeDist"] = fk[0]["dist"]
        f["fwTowersAtRel"] = next((r["T"] for r in rs if r["t"] == t0), None)
        f["fwOwnRelBefore"] = sum(1 for w in wv_own if w["type"] == "K" and w["t"] <= t0)
    else:
        f["fwT0"] = None
    return f


def load_probe(d, meta=None, legend=False):
    """Returns list of player-game records: {gid, seat, side ('us'/'opp'/'legend'), info..., f: features}."""
    turns = read(os.path.join(d, "turns.csv"))
    events = read(os.path.join(d, "events.csv"))
    waves = read(os.path.join(d, "waves.csv"))
    rows = defaultdict(list)
    for r in turns:
        if meta is not None and r["gid"] not in meta:
            continue
        rows[(r["gid"], r["seat"])].append(r)
    ev = defaultdict(list)
    for e in events:
        ev[(e["gid"], e["seat"])].append(e)
    wv = defaultdict(list)
    for w in waves:
        wv[(w["gid"], w["seat"])].append(w)
    for k in wv:
        wv[k].sort(key=lambda w: w["t"])
    out = []
    gids = sorted({g for g, s in rows})
    for gid in gids:
        for seat in (0, 1):
            rs = sorted(rows[(gid, seat)], key=lambda r: r["t"])
            ts = sorted(rows[(gid, 1 - seat)], key=lambda r: r["t"])
            if not rs or not ts:
                continue
            rec = {"gid": gid, "seat": seat}
            if meta is not None:
                info = meta[gid]
                rec.update(info)
                rec["ourSeat"] = info["seat"]
                rec["seat"] = seat
                rec["side"] = "us" if seat == info["seat"] else "opp"
                rec["won_side"] = info["won"] if rec["side"] == "us" else not info["won"]
            rec["f"] = features(rs, ts, ev[(gid, seat)], wv[(gid, seat)], wv[(gid, 1 - seat)])
            out.append(rec)
    return out


def load_arena():
    recs = []
    for name in ("v15", "v16"):
        m = arena_meta(name)
        assert len(m) == 270, (name, len(m))
        recs += load_probe(PROBES[name], m)
    return recs


def load_legend():
    feat = list(csv.DictReader(open(LEGEND_FEAT, encoding="utf-8")))
    res = {(int(r["gameId"]), int(r["seat"])): r for r in feat}
    recs = load_probe(LEGEND_PROBE)
    for r in recs:
        fr = res.get((r["gid"], r["seat"]))
        r["side"] = "legend"
        r["won_side"] = fr is not None and int(fr["rank"]) < int(fr["oppRank"])
        r["pseudo"] = fr["pseudo"] if fr else None
        r["tie"] = fr is not None and int(fr["rank"]) == int(fr["oppRank"])
    return recs
