"""The sites of every game of the play, turn by turn, for the economy study (agents/economy, 2026-11-19).

The study probe's rows (replays/study/gold-v2x-*/probe-v2x: turns, events, waves) carry the queen's command, what
stands and the incomes, but not the sites one by one: a mine's rate against its maximum, the gold left in it, a free
site's gold. This module rebuilds them in Python, without Java:
- the map: a port of cr.core.MapGen (java.util.Random(seed), the referee's collision passes), copied from
  docs/data/study-2026-11-14-next-step/agents/econ_army/sites.py (validated there on 14,867 build events) without numpy;
  every site's position, radius, gold and maximum mine rate;
- the turns: the referee's order (Referee.kt gameTurn): the builds of both queens (a BUILD whose site she touches at the
  turn's start, not owned by the enemy; two builds on one site: the one of the player index turn % 2 is dropped), the
  structures the creeps, the giants and the queens tear down (the probe's "lost" events of the turn with the cause
  creep, queen or giant), then the structures act (a mine pays min(rate, gold) and is gone at gold 0; a tower melts 4 HP
  and its range is int(sqrt((HP * 1000 + pi r^2) / pi))).
A giant's blows on a tower are not rebuilt (only its loss, from the event): in the games with giants a tower's HP and
range run high until it falls. check() compares the rebuilt state with the probe's columns on every turn (income, mines,
towers, the towers' summed HP, the covered free gold sites, the gold flow).

Seats are global (0: the player who starts top-left). Run with python -B -I.
"""
import csv
import json
import math
import os
from collections import defaultdict

W, H = 1920, 1000
GAP = 90
MASK = (1 << 48) - 1
HERE = os.path.dirname(os.path.abspath(__file__))
COST = {"K": 80, "A": 100, "G": 140}


class JRandom:
    def __init__(self, seed):
        self.s = (seed ^ 0x5DEECE66D) & MASK

    def next(self, bits):
        self.s = (self.s * 0x5DEECE66D + 0xB) & MASK
        r = self.s >> (48 - bits)
        if r >= 1 << (bits - 1) and bits == 32:
            r -= 1 << 32
        return r

    def nextInt(self, n):
        if (n & -n) == n:
            return (n * self.next(31)) >> 31
        while True:
            bits = self.next(31)
            val = bits % n
            if bits - val + (n - 1) < (1 << 31):
                return val


def _sample(r, a, b):
    return r.nextInt(b - a + 1) + a


def _resize(vx, vy, ln):
    lsq = vx * vx + vy * vy
    if lsq < 1e-12:
        return ln, 0.0
    l = math.sqrt(lsq)
    return vx / l * ln, vy / l * ln


def _collision_check(ex, ey, er, em, unit, gap):
    changed = False
    n = len(ex)
    for i in range(n):
        rad = er[i]
        clamp = GAP + rad if em[i] == 0 else rad
        x, y = ex[i], ey[i]
        nx = clamp if x < clamp else (W - clamp if x > W - clamp else x)
        ny = clamp if y < clamp else (H - clamp if y > H - clamp else y)
        if not (unit[i] and nx == 0.0 and ny == 0.0):
            ex[i], ey[i] = nx, ny
        for j in range(n):
            if j == i:
                continue
            overlap = er[i] + er[j] + gap - math.sqrt((ex[i] - ex[j]) ** 2 + (ey[i] - ey[j]) ** 2)
            if overlap <= 1e-6:
                continue
            if em[i] == 0 and em[j] == 0:
                d1 = d2 = 0.5
            elif em[i] == 0:
                d1, d2 = 0.0, 1.0
            elif em[j] == 0:
                d1, d2 = 1.0, 0.0
            else:
                d1 = em[j] / (em[i] + em[j])
                d2 = em[i] / (em[i] + em[j])
            vx, vy = ex[j] - ex[i], ey[j] - ey[i]
            g = 20.0 if (em[i] == 0 and em[j] == 0) else 1.0
            rx, ry = _resize(vx, vy, d1 * overlap + (0.0 if (em[i] == 0 and em[j] > 0) else g))
            if not (unit[i] and ex[i] - rx == 0.0 and ey[i] - ry == 0.0):
                ex[i], ey[i] = ex[i] - rx, ey[i] - ry
            rx, ry = _resize(vx, vy, d2 * overlap + (0.0 if (em[j] == 0 and em[i] > 0) else g))
            if not (unit[j] and ex[j] + rx == 0.0 and ey[j] + ry == 0.0):
                ex[j], ey[j] = ex[j] + rx, ey[j] + ry
            changed = True
    return changed


_maps = {}


def mapgen(seed):
    """(x, y, r, gold, maxm) lists of the 24 sites of the map of this seed (level 4: 12 pairs)."""
    seed = int(seed)
    if seed in _maps:
        return _maps[seed]
    r = JRandom(seed)
    _sample(r, 5, 20)  # the queens' HP
    ex, ey, er, em, un, rate, gold = [], [], [], [], [], [], []
    for _ in range(12):
        rt = _sample(r, 1, 3)
        g = _sample(r, 200, 250)
        rad = _sample(r, 60, 90)
        x = r.nextInt(W)
        y = r.nextInt(H)
        ex += [float(x), float(W - x)]
        ey += [float(y), float(H - y)]
        er += [rad, rad]
        em += [0, 0]
        un += [False, False]
        rate += [rt, rt]
        gold += [g, g]
    for _ in range(100):
        for p in range(12):
            a, b = 2 * p, 2 * p + 1
            mx = (ex[a] + (W - ex[b])) / 2.0
            my = (ey[a] + (H - ey[b])) / 2.0
            ex[a], ey[a] = mx, my
            ex[b], ey[b] = W - mx, H - my
        if not _collision_check(ex, ey, er, em, un, GAP):
            break
    sx = [float(math.floor(v + 0.5)) for v in ex]
    sy = [float(math.floor(v + 0.5)) for v in ey]
    # The gold and the rate bonus near the centre are set on these positions (MapGen.java, the referee's buildMap),
    # before the collision passes with the queens, which can still move a site when the 100 passes left an overlap.
    bx, by = list(sx), list(sy)
    fx = [200.0, W - 200.0] + sx
    fy = [200.0, H - 200.0] + sy
    fr = [30, 30] + er
    fm = [10000, 10000] + em
    fu = [True, True] + un
    for _ in range(999):
        if not _collision_check(fx, fy, fr, fm, fu, 0.0):
            break
    sx, sy = fx[2:], fy[2:]
    g2, m2 = [], []
    for i in range(24):
        d = (bx[i] - W / 2) ** 2 + (by[i] - H / 2) ** 2
        g, rt = gold[i], rate[i]
        if d < 500 * 500:
            g += 50
            rt += 1
        if d < 200 * 200:
            g += 50
            rt += 1
        g2.append(g)
        m2.append(rt)
    out = (sx, sy, er, g2, m2)
    _maps[seed] = out
    return out


def seeds(versions):
    """gid -> seed from the games manifests of the versions (A.VERSIONS entries: agents, date)."""
    out = {}
    for spec in versions.values():
        for a in spec["agents"]:
            path = "docs/data/arena-%d-games-%s.json" % (a, spec["date"])
            if not os.path.exists(path):
                continue
            for g in json.load(open(path, encoding="utf-8"))["games"]:
                out[int(g["gameId"])] = int(g["seed"])
    return out


def events(probe):
    """(gid, global seat of the owner) -> the probe's events of that side, in turn order."""
    ev = defaultdict(list)
    with open(os.path.join(probe, "events.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ev[(int(r["gid"]), int(r["seat"]))].append(r)
    for k in ev:
        ev[k].sort(key=lambda r: int(r["t"]))
    return ev


def waves(probe):
    """(gid, global seat) -> the probe's wave rows (training starts) of that side."""
    wv = defaultdict(list)
    with open(os.path.join(probe, "waves.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            wv[(int(r["gid"]), int(r["seat"]))].append(r)
    return wv


def _covered(i_x, i_y, towers):
    for (tx, ty, rng) in towers:
        if (tx - i_x) ** 2 + (ty - i_y) ** 2 < rng * rng:
            return True
    return False


def _cover_count(x, y, towers):
    n = 0
    for (tx, ty, rng) in towers:
        if (tx - x) ** 2 + (ty - y) ** 2 < rng * rng:
            n += 1
    return n


def replay(seed, rows, evs, wvs=None, hook=None):
    """Rebuild the sites of one game.

    rows: {global seat: the probe's turn rows of that seat, in turn order}; evs: {global seat: its events};
    wvs: {global seat: its wave rows} (for the gold check). hook(t, st) is called on the state before each turn's
    resolution with st a dict: typ, own, rate, gold, hp, rng (lists by site), the map (x, y, r, maxm), and the turn's
    rows. Returns per seat: the per-turn list of what was mined, the mines' records, and the check counters.
    """
    sx, sy, sr, g0, maxm = mapgen(seed)
    n = 24
    typ = ["F"] * n
    own = [-1] * n
    rate = [0] * n
    gold = list(g0)
    hp = [0] * n
    rng = [0] * n
    area = [math.pi * r * r for r in sr]
    nT = min(len(rows[0]), len(rows[1]))
    lost = {0: defaultdict(list), 1: defaultdict(list)}
    tower_lost = {0: [], 1: []}  # (turn, site) of the towers lost to a giant (or melted after a giant's blows)
    for p in (0, 1):
        for e in evs.get(p, []):
            if e["event"] == "lost" and (e["cause"] in ("creep", "queen", "giant") or e["kind"] == "TOWER" and e["cause"] == "melt"):
                lost[p][int(e["t"])].append(e)
            if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] in ("giant", "melt"):
                tower_lost[p].append((int(e["t"]), int(e["site"])))
    mined = {0: [0] * nT, 1: [0] * nT}
    # The mines' records: one per mine built (site, owner, turn built, maxm, gold at the build, the turn it first reached
    # its maximum, the end turn and cause, the gold it paid, the gold left at its end), and the rate turn by turn.
    mines = {0: [], 1: []}
    cur = {}  # site -> its open record
    btype = [None] * n  # a barracks' creep type (K, A, G)
    # A barracks trains on the build checks of turns t0 .. t0 + buildTime - 1 after a training started at t0 (Barracks.act);
    # a BUILD on an own training barracks is refused. The wave rows do not name the barracks: any own barracks of that
    # type that started a training then counts as training.
    bt = {"K": 5, "A": 8, "G": 10}
    training = {0: defaultdict(set), 1: defaultdict(set)}
    for p in (0, 1):
        for w in (wvs or {}).get(p, []):
            for k in range(bt[w["type"]]):
                training[p][int(w["t"]) + k].add(w["type"])
    st = {"typ": typ, "own": own, "rate": rate, "gold": gold, "hp": hp, "rng": rng, "x": sx, "y": sy, "r": sr, "maxm": maxm, "g0": g0}
    for t in range(nT):
        if hook is not None:
            hook(t, st)
        sched = []
        for p in (0, 1):
            r = rows[p][t]
            if r["cmd"] != "B" or r["site"] != r["touch"]:
                continue
            i = int(r["site"])
            if i < 0:
                continue
            if typ[i] != "F" and own[i] == 1 - p:
                continue
            if typ[i] == "B" and not r["what"].startswith("BARRACKS"):
                # A rebuild of an own barracks is refused while it trains. The next turn's row tells (as many barracks
                # as before: refused); on the last turn the trainings of the wave rows do.
                if t + 1 < nT:
                    nb = sum(1 for j in range(n) if typ[j] == "B" and own[j] == p)
                    if int(rows[p][t + 1]["B"]) >= nb:
                        continue
                elif btype[i] in training[p].get(t, ()):
                    continue
            sched.append((p, i, r["what"]))
        if len(sched) == 2 and sched[0][1] == sched[1][1]:
            sched.pop(t % 2)
        for p, i, what in sched:
            if what == "MINE":
                if typ[i] == "M" and own[i] == p:
                    if rate[i] < maxm[i]:
                        rate[i] += 1
                        if rate[i] == maxm[i] and cur[i]["full"] is None:
                            cur[i]["full"] = t
                        cur[i]["ups"] += 1
                else:
                    if i in cur:
                        _close(cur.pop(i), t, "rebuilt", gold[i])
                    typ[i], own[i], rate[i], hp[i], rng[i] = "M", p, 1, 0, 0
                    rec = {"site": i, "own": p, "t": t, "maxm": maxm[i], "gold": gold[i], "full": t if maxm[i] == 1 else None, "end": None,
                           "cause": None, "paid": 0, "left": None, "ups": 0, "rates": []}
                    cur[i] = rec
                    mines[p].append(rec)
            elif what == "TOWER":
                if typ[i] == "T" and own[i] == p:
                    hp[i] = min(hp[i] + 100, 800)
                else:
                    if i in cur:
                        _close(cur.pop(i), t, "rebuilt", gold[i])
                    typ[i], own[i], rate[i], hp[i], rng[i] = "T", p, 0, 200, 0
            elif what.startswith("BARRACKS"):
                if i in cur:
                    _close(cur.pop(i), t, "rebuilt", gold[i])
                typ[i], own[i], rate[i], hp[i], rng[i] = "B", p, 0, 0, 0
                btype[i] = what.split("-")[1][0] if "-" in what else "K"
        for p in (0, 1):
            for e in lost[p].get(t, []):
                i = int(e["site"])
                if typ[i] == "F" or own[i] != p:
                    continue
                if i in cur:
                    _close(cur.pop(i), t, e["cause"], gold[i])
                typ[i], own[i], rate[i], hp[i], rng[i] = "F", -1, 0, 0, 0
        # A mine built this turn on a site a creep or the enemy queen stands on is torn down in the same turn: no event
        # (the type is the same before and after). The next turn's row tells: fewer own mines than rebuilt.
        if t + 1 < nT:
            for p, i, what in sched:
                if what == "MINE" and typ[i] == "M" and own[i] == p and cur.get(i) is not None and cur[i]["t"] == t:
                    nm = sum(1 for j in range(n) if typ[j] == "M" and own[j] == p and not (j != i and gold[j] <= rate[j]))
                    if nm > int(rows[p][t + 1]["M"]):
                        _close(cur.pop(i), t, "at once", gold[i])
                        typ[i], own[i], rate[i] = "F", -1, 0
        for i in range(n):
            if typ[i] == "M":
                cash = min(rate[i], gold[i])
                gold[i] -= cash
                mined[own[i]][t] += cash
                rec = cur.get(i)
                if rec is not None:
                    rec["paid"] += cash
                    rec["rates"].append(rate[i])
                if gold[i] <= 0:
                    if rec is not None:
                        _close(cur.pop(i), t, "exhausted", 0)
                    typ[i], own[i], rate[i] = "F", -1, 0
            elif typ[i] == "T":
                hp[i] -= 4
                if hp[i] <= 0:
                    typ[i], own[i], hp[i], rng[i] = "F", -1, 0, 0
                else:
                    rng[i] = int(math.sqrt((hp[i] * 1000 + area[i]) / math.pi))
        # A giant's blows are not rebuilt: when the next row's summed tower HP is below the rebuilt sum, the difference is
        # taken from the own tower that is lost next to a giant (or melts after its blows), the one the giant is on.
        if t + 1 < nT:
            for p in (0, 1):
                d = sum(hp[j] for j in range(n) if typ[j] == "T" and own[j] == p) - int(rows[p][t + 1]["thpSum"])
                if d <= 0:
                    continue
                for (tl, j) in tower_lost[p]:
                    if tl > t and typ[j] == "T" and own[j] == p:
                        hp[j] = max(1, hp[j] - d)
                        rng[j] = int(math.sqrt((hp[j] * 1000 + area[j]) / math.pi))
                        break
    for i, rec in list(cur.items()):
        _close(rec, nT, "end", gold[i])
    return {"mined": mined, "mines": mines, "nT": nT}


def _close(rec, t, cause, left):
    rec["end"] = t
    rec["cause"] = cause
    rec["left"] = left


def towers_of(st, p):
    return [(st["x"][i], st["y"][i], st["rng"][i]) for i in range(24) if st["typ"][i] == "T" and st["own"][i] == p]


def cover_count(x, y, towers):
    return _cover_count(x, y, towers)


def covered(x, y, towers):
    return _covered(x, y, towers)
