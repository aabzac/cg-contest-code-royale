"""The bot's view of a recorded Gold game at a turn, and the parts of MainBot.play (v22's rules, cr/bot/current/MainBot.java at
37b866b) that this study needs, in Python: the tower-fire study of 2026-11-19 (Java runs are the main session's).

view(d, t, seat, ver) builds the board the bot reads before turn t from cgframes.decode(d): player 0 is the bot (owners relative),
hidden site gold and mine size keep the last value seen (InputReader: 225 and 2 before), touched is the single site within
r + 35 of the queen (Protocol.touchedSite). The rule helpers below are ports of MainBot's (underEnemyTower: the site's centre
inside an enemy tower's range, strict; nearest; nextSite with SAFE_LADDER=1, WAVE_ANCHOR, SITE_NEAR; idleTower; firstWaveWindow;
clearOfKnights; wantsBarracks), with v22's defaults. What needs the step prediction (kiteSim, RoutePlanner, overlapSpot) is not
ported: the recorded command stands for it.
"""
import math

WIDTH, HEIGHT = 1920, 1000
QUEEN_RADIUS, TOUCHING_DELTA, QUEEN_SPEED = 30, 5, 60
NONE, MINE, TOWER, BARRACKS = -1, 0, 1, 2
KNIGHT, ARCHER, GIANT = 0, 1, 2

PARAMS = dict(INCOME_TARGET=3, MAX_TOWERS=6, BARRACKS=2, BARRACKS_AFTER_TOWERS=4, BARRACKS_FORWARD=50, THREAT_RANGE=250,
              THREAT_TOWERS_NEAR=2, THREAT_RADIUS=700, KITE_RANGE=250, MINES_FIRST=2, TOWER_HP=700, LATE_HOLD=200, SAFE_LADDER=1,
              WAVE_ANCHOR=50, WAVE_UNTIL=30, LADDER_CLEAR=500, HOLD_OVERLAP=300, IDLE_OVERLAP=1, SITE_NEAR=100, DEAD_MINE=400,
              DEAD_HP=700, DEAD_CLEAR=500, DEAD_CLEAR_HP=11, WAVE_TOWER_HP=400, WAVE_LEAD=2, MINE_WAIT=30, PRESS_TOWER=220,
              PRESS_MODE=5, PRESS_MINES=4, RUSH_TOWERS=2, ARCHERS=40)


def params(ver):
    p = dict(PARAMS)
    if ver in ("v20", "v21"):
        p["ARCHERS"] = 0
    if ver == "v20":
        p["RUSH_TOWERS"] = 0
    return p


def d2(ax, ay, bx, by):
    return (ax - bx) ** 2 + (ay - by) ** 2


def less_int(dsq, r):
    return dsq < float(r * r)


class View(object):
    pass


def track(d, seat, upto):
    """The bot's knowledge of site gold and mine size before turn upto (the last value seen; InputReader's 225 and 2 before)."""
    n = len(d["sites"])
    gold, maxm = [225] * n, [2] * n
    rush_seen = False
    for t in range(0, upto + 1):
        f = d["frames"][t]
        qx, qy = f["queens"][seat]
        for i, (sid, x, y, r) in enumerate(d["sites"]):
            typ, own = f["structures"][i][0], f["structures"][i][1]
            vis = (typ != NONE and own == seat) or less_int(d2(x, y, qx, qy), 300)
            if vis and f["structures"][i][4] is not None:
                gold[i] = f["structures"][i][4]
                if d.get("maxMine"):
                    maxm[i] = d["maxMine"][i]
            if t <= 30 and typ == BARRACKS and own == 1 - seat and f["structures"][i][3] == KNIGHT:
                rush_seen = True
    return gold, maxm, rush_seen


def views(d, seat, ver):
    """The bot's views before turns 0, 1, ... in order (the hidden values tracked as InputReader keeps them)."""
    n = len(d["sites"])
    gold, maxm = [225] * n, [2] * n
    rush_seen = False
    for t in range(len(d["frames"]) - 1):
        f = d["frames"][t]
        qx, qy = f["queens"][seat]
        for i, (sid, x, y, r) in enumerate(d["sites"]):
            typ, own = f["structures"][i][0], f["structures"][i][1]
            vis = (typ != NONE and own == seat) or less_int(d2(x, y, qx, qy), 300)
            if vis and f["structures"][i][4] is not None:
                gold[i] = f["structures"][i][4]
                if d.get("maxMine"):
                    maxm[i] = d["maxMine"][i]
            if t <= 30 and typ == BARRACKS and own == 1 - seat and f["structures"][i][3] == KNIGHT:
                rush_seen = True
        yield view(d, t, seat, ver, (list(gold), list(maxm), rush_seen))


def view(d, t, seat, ver, known=None):
    f = d["frames"][t]
    v = View()
    v.t, v.seat, v.ver, v.p = t, seat, ver, params(ver)
    v.sx = [s[1] for s in d["sites"]]
    v.sy = [s[2] for s in d["sites"]]
    v.sr = [s[3] for s in d["sites"]]
    v.n = len(v.sx)
    v.typ, v.own, v.thp, v.trange, v.btype, v.train, v.rate = [], [], [], [], [], [], []
    for i, st in enumerate(f["structures"]):
        typ, owner, p1, p2 = st[0], st[1], st[2], st[3]
        v.typ.append(typ)
        v.own.append(-1 if typ == NONE else (0 if owner == seat else 1))
        v.thp.append(p1 if typ == TOWER else 0)
        v.trange.append(p2 if typ == TOWER else 0)
        v.btype.append(p2 if typ == BARRACKS else -1)
        v.train.append(bool(f["training"][i]) if typ == BARRACKS else False)
        v.rate.append(p1 if typ == MINE else 0)
    v.qx, v.qy = f["queens"][seat]
    v.ex, v.ey = f["queens"][1 - seat]
    v.hp, v.ehp = f["hp"][seat], f["hp"][1 - seat]
    v.gold = f["gold"][seat]
    v.creeps = [(0 if c[0] == seat else 1, c[1], c[2], c[3], c[4] if c[4] is not None else 0) for c in f["creeps"]]
    if known is None:
        known = track(d, seat, t)
    v.sgold, v.maxmine, v.rush_seen = known
    v.touched = -1
    for i in range(v.n):
        if less_int(d2(v.sx[i], v.sy[i], v.qx, v.qy), v.sr[i] + QUEEN_RADIUS + TOUCHING_DELTA):
            if v.touched >= 0:
                v.touched = -1
                break
            v.touched = i
    left = d["frames"][0]["queens"][seat][0] < WIDTH / 2.0
    v.hx, v.hy = (0, 0) if left else (WIDTH, HEIGHT)
    return v


# --- MainBot's helpers -------------------------------------------------------------------------------------------------

def free(v, i):
    return v.typ[i] == NONE


def own_tower(v, i):
    return v.typ[i] == TOWER and v.own[i] == 0


def enemy_tower(v, i):
    return v.typ[i] == TOWER and v.own[i] == 1


def under_enemy_tower(v, site):
    """MainBot.underEnemyTower: the site's centre inside an enemy tower's range."""
    return under_enemy_tower_at(v, v.sx[site], v.sy[site])


def under_enemy_tower_at(v, x, y):
    for j in range(v.n):
        if enemy_tower(v, j) and d2(v.sx[j], v.sy[j], x, y) < float(v.trange[j]) ** 2:
            return True
    return False


def enemy_towers_at(v, x, y):
    return [j for j in range(v.n) if enemy_tower(v, j) and d2(v.sx[j], v.sy[j], x, y) < float(v.trange[j]) ** 2]


def fire_at(v, x, y):
    """The HP a turn of the enemy towers covering (x, y) would take if they shot her (no creep of ours nearer them): 1 + (range - d) / 200 each."""
    s = 0
    for j in enemy_towers_at(v, x, y):
        s += 1 + int((v.trange[j] - math.sqrt(d2(v.sx[j], v.sy[j], x, y))) / 200)
    return s


def covered_by_own_tower(v, x, y):
    return cover(v, x, y) > 0


def cover(v, x, y):
    return sum(1 for i in range(v.n) if own_tower(v, i) and d2(v.sx[i], v.sy[i], x, y) < float(v.trange[i]) ** 2)


def nearest(v, x, y, ok):
    best, bd = -1, float("inf")
    for i in range(v.n):
        if not ok(i):
            continue
        dd = d2(v.sx[i], v.sy[i], x, y)
        if dd < bd:
            bd, best = dd, i
    return best


def knights(v, owner=1):
    return [c for c in v.creeps if c[0] == owner and c[1] == KNIGHT]


def clear_of_knights(v, x, y, r, min_hp=0):
    if r <= 0:
        return True
    for c in knights(v):
        if c[4] > min_hp and d2(c[2], c[3], x, y) < float(r) ** 2:
            return False
    return True


def threat(v):
    r = v.p["THREAT_RANGE"]
    return sum(1 for c in knights(v) if d2(c[2], c[3], v.qx, v.qy) < float(r) ** 2)


def wants_barracks(p, barracks, towers):
    return barracks < p["BARRACKS"] and (barracks == 0 or towers >= p["BARRACKS_AFTER_TOWERS"])


def first_wave_window(v):
    p = v.p
    if p["WAVE_UNTIL"] > 0 and v.t >= p["WAVE_UNTIL"]:
        return False
    for i in range(v.n):
        if v.own[i] == 1 and v.typ[i] == BARRACKS and v.btype[i] == KNIGHT:
            return True
    return any(True for c in knights(v))


def giant_seen(v):
    if any(c[0] == 1 and c[1] == GIANT for c in v.creeps):
        return True
    return any(v.own[i] == 1 and v.typ[i] == BARRACKS and v.btype[i] == GIANT for i in range(v.n))


def walk_under_enemy_tower(v, x, y, i):
    d = math.sqrt(d2(x, y, v.sx[i], v.sy[i]))
    stop = v.sr[i] + QUEEN_RADIUS + TOUCHING_DELTA
    w = 0.0
    while w <= d - stop:
        f = w / d
        if under_enemy_tower_at(v, x + f * (v.sx[i] - x), y + f * (v.sy[i] - y)):
            return True
        w += 20
    return False


def safe_ladder(v, wx, wy, i):
    p = v.p
    if p["SAFE_LADDER"] == 0:
        return True
    if p["SAFE_LADDER"] == 3:
        # the proposal's mode (not in the bot): any site, either half, only while the straight walk stays out of every range
        return not walk_under_enemy_tower(v, wx, wy, i)
    if d2(v.sx[i], v.sy[i], v.hx, v.hy) <= d2(v.sx[i], v.sy[i], WIDTH - v.hx, HEIGHT - v.hy):
        return True
    return p["SAFE_LADDER"] == 1 and not walk_under_enemy_tower(v, wx, wy, i)


def counts(v):
    inc = bar = tow = mn = abar = 0
    for i in range(v.n):
        if v.own[i] != 0:
            continue
        if v.typ[i] == MINE:
            inc += v.rate[i]
            mn += 1
        if v.typ[i] == BARRACKS and v.btype[i] == KNIGHT:
            bar += 1
        if v.typ[i] == BARRACKS and v.btype[i] == ARCHER:
            abar += 1
        if v.typ[i] == TOWER:
            tow += 1
    return inc, bar, tow, mn, abar


def ladder_state(v):
    """play()'s counts: (mines, barracks, towers, income, wantArcher, rush) as the ladder sees them."""
    p = v.p
    inc, bar, tow, mn, abar = counts(v)
    rush = p["RUSH_TOWERS"] > 0 and v.rush_seen and tow < p["RUSH_TOWERS"] and v.t < 40 and mn >= 1
    mines = max(mn, p["MINES_FIRST"]) if rush else mn
    want_archer = p["ARCHERS"] > 0 and abar == 0 and giant_seen(v)
    income = max(inc, p["INCOME_TARGET"]) if (rush or p["MINE_WAIT"] > 0 and mn >= p["MINES_FIRST"] and (v.t < p["MINE_WAIT"] or tow < 2)) else inc
    return mines, bar, tow, income, want_archer, rush


def next_site(v, wx, wy, mines, barracks, income, towers, skip=-1, planned=-1):
    p = v.p
    cx, cy = (wx + v.hx) / 2.0, (wy + v.hy) / 2.0

    def ok(i):
        return i != skip and not under_enemy_tower(v, i) and safe_ladder(v, wx, wy, i)
    if mines < p["MINES_FIRST"]:
        t = nearest(v, cx, cy, lambda i: ok(i) and free(v, i) and v.sgold[i] > 0)
        if t >= 0:
            return t
    want_b = wants_barracks(p, barracks, towers)
    if not want_b and income >= p["INCOME_TARGET"] and towers >= p["MAX_TOWERS"]:
        return -1
    if want_b and barracks >= 1 and p["BARRACKS_FORWARD"] > 0:
        f = p["BARRACKS_FORWARD"] / 100.0
        fx, fy = v.hx + f * (WIDTH - 2 * v.hx), v.hy + f * (HEIGHT - 2 * v.hy)
        t = nearest(v, fx, fy, lambda i: ok(i) and free(v, i))
        if t >= 0:
            return t
    mine_phase = not want_b and income < p["INCOME_TARGET"]
    anchor = p["WAVE_ANCHOR"] > 0 and not want_b and not mine_phase and towers >= 1 and first_wave_window(v)
    ax = wx + (v.hx - wx) * (p["WAVE_ANCHOR"] / 100.0) if anchor else cx
    ay = wy if anchor else cy
    if p["SITE_NEAR"] > 0 and not want_b and not mine_phase and towers >= 1:
        best, bs = -1, float("inf")
        for i in range(v.n):
            if not ok(i) or not free(v, i):
                continue
            a1 = a2 = float("inf")
            for j in range(v.n):
                if not (own_tower(v, j) or j == planned):
                    continue
                dd = d2(v.sx[j], v.sy[j], v.sx[i], v.sy[i])
                if dd < a1:
                    a2, a1 = a1, dd
                elif dd < a2:
                    a2 = dd
            if a2 == float("inf"):
                a2 = 0 if a1 == float("inf") else a1
            score = math.sqrt(d2(v.sx[i], v.sy[i], ax, ay)) + p["SITE_NEAR"] / 100.0 * math.sqrt(a2)
            if score < bs:
                bs, best = score, i
        return best
    return nearest(v, ax, ay, lambda i: ok(i) and free(v, i) and (not mine_phase or v.sgold[i] > 0))


def idle_tower(v, default):
    any_safe = any(own_tower(v, i) and not under_enemy_tower(v, i) for i in range(v.n))
    tw = default
    best_cover, bd = -1, float("inf")
    for i in range(v.n):
        if not own_tower(v, i) or (any_safe and under_enemy_tower(v, i)):
            continue
        c = cover(v, v.sx[i], v.sy[i])
        dd = d2(v.sx[i], v.sy[i], v.hx, v.hy)
        if c > best_cover or (c == best_cover and dd < bd):
            best_cover, bd, tw = c, dd, i
    return tw


def touches(v, site, x, y):
    return less_int(d2(v.sx[site], v.sy[site], x, y), v.sr[site] + QUEEN_RADIUS + TOUCHING_DELTA)


def blocked(v, x, y):
    """The queen cannot stand at (x, y): off the board or overlapping a site (centre nearer than r + 30)."""
    if x < QUEEN_RADIUS or y < QUEEN_RADIUS or x > WIDTH - QUEEN_RADIUS or y > HEIGHT - QUEEN_RADIUS:
        return True
    return any(d2(v.sx[i], v.sy[i], x, y) < float(v.sr[i] + QUEEN_RADIUS) ** 2 for i in range(v.n))


def ring_points(v, site, k=72):
    """Standing points touching the site alone at r + 33 from its centre (RoutePlanner's landing ring), on k headings."""
    rho = v.sr[site] + QUEEN_RADIUS + 3
    out = []
    for a in range(k):
        ang = 2 * math.pi * a / k
        x, y = v.sx[site] + rho * math.cos(ang), v.sy[site] + rho * math.sin(ang)
        if blocked(v, x, y):
            continue
        if any(i != site and touches(v, i, x, y) for i in range(v.n)):
            continue
        out.append((x, y))
    return out
