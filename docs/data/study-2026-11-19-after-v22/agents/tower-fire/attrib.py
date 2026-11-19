"""Which rule of MainBot.play (v22's code, 37b866b; v20 and v21 are the same code with ARCHERS=0, and v20 with RUSH_TOWERS=0 too)
printed a recorded queen command: the branches are walked in play()'s order on the bot's view (board.py), and the first whose
condition holds and whose output agrees with the recorded command is named. Where the output needs the step prediction (the
kiting, RoutePlanner's MOVE, overlapSpot), the recorded command stands for it when it is of the branch's kind.

attribute(v, cmd, dead) -> (label, detail); dead is the DEAD_MINE errand's site carried from the previous turns (-1: none),
updated by the caller from the label ("DEAD_MINE start" sets it; a build at it or another rule ends it).
"""
import math

import board as B


def parse(line):
    """('BUILD', site, what) / ('MOVE', x, y) / ('WAIT',) / None."""
    if not line:
        return None
    w = line.split()
    if w[0] == "BUILD" and len(w) >= 3:
        return ("BUILD", int(w[1]), w[2])
    if w[0] == "MOVE" and len(w) >= 3:
        return ("MOVE", int(w[1]), int(w[2]))
    if w[0] == "WAIT":
        return ("WAIT",)
    return None


def touch_rule(v, threat, mines, barracks, towers, income, want_archer):
    """The touch rule's command on the site she touches (None: it gives none). WAVE_TOWER_HP's early end is checked only
    with fewer than two own towers (where it can act); there it is reported as unknown (None, 'wave?')."""
    p, t = v.p, v.touched
    if t < 0 or B.under_enemy_tower(v, t):
        return None
    if v.typ[t] == B.MINE and v.own[t] == 0:
        if v.rate[t] < v.maxmine[t] and threat == 0:
            return ("BUILD", t, "MINE")
        return None
    if v.typ[t] == B.TOWER and v.own[t] == 0:
        if v.thp[t] < p["TOWER_HP"]:
            if towers < 2 and v.thp[t] >= p["WAVE_TOWER_HP"]:
                return ("BUILD", t, "TOWER?")
            return ("BUILD", t, "TOWER")
        return None
    if B.free(v, t):
        if mines < p["MINES_FIRST"] and v.sgold[t] > 0 and threat == 0:
            return ("BUILD", t, "MINE")
        if B.wants_barracks(p, barracks, towers):
            return ("BUILD", t, "BARRACKS-KNIGHT")
        if want_archer:
            return ("BUILD", t, "BARRACKS-ARCHER")
        if income < p["INCOME_TARGET"] and v.sgold[t] > 0 and threat == 0:
            return ("BUILD", t, "MINE")
        if towers < p["MAX_TOWERS"]:
            return ("BUILD", t, "TOWER")
    return None


def dead_mine_site(v):
    p = v.p
    r2 = float(p["DEAD_MINE"]) ** 2
    return B.nearest(v, v.qx, v.qy, lambda i: B.d2(v.sx[i], v.sy[i], v.qx, v.qy) < r2 and not B.under_enemy_tower(v, i)
                     and B.covered_by_own_tower(v, v.sx[i], v.sy[i])
                     and (v.sgold[i] > 0 if B.free(v, i) else (v.typ[i] == B.MINE and v.own[i] == 0 and v.rate[i] < v.maxmine[i])))


def press_site(v, towers, hold):
    p = v.p
    if p["PRESS_TOWER"] <= 0 or towers >= p["MAX_TOWERS"]:
        return -1
    em = sum(1 for i in range(v.n) if v.own[i] == 1 and v.typ[i] == B.MINE)
    if em < p["PRESS_MINES"]:
        return -1
    r2 = float(p["PRESS_TOWER"]) ** 2
    s = B.nearest(v, v.qx, v.qy, lambda i: B.free(v, i) and not B.under_enemy_tower(v, i) and B.d2(v.sx[i], v.sy[i], v.qx, v.qy) < r2
                  and B.covered_by_own_tower(v, v.sx[i], v.sy[i]))
    if s < 0 or (hold and s != v.touched):
        return -1
    return s


def archer_site(v):
    a = B.nearest(v, v.qx, v.qy, lambda i: B.free(v, i) and not B.under_enemy_tower(v, i) and B.covered_by_own_tower(v, v.sx[i], v.sy[i]))
    if a >= 0:
        return a
    return B.nearest(v, (v.qx + v.hx) / 2.0, (v.qy + v.hy) / 2.0, lambda i: B.free(v, i) and not B.under_enemy_tower(v, i))


def attribute(v, cmd, dead):
    p = v.p
    mines, barracks, towers, income, want_archer, rush = B.ladder_state(v)
    threat = B.threat(v)
    hold = p["LATE_HOLD"] > 0 and v.t >= p["LATE_HOLD"] and v.hp > v.ehp
    c = cmd
    kind = c[0] if c else None
    det = {"threat": threat, "hold": hold, "towers": towers, "touched": v.touched}

    def is_build(site=None, what=None):
        return kind == "BUILD" and (site is None or c[1] == site) and (what is None or c[2] == what)

    # 1. Defence: a tower on a free site near her when fewer than two own towers stand within THREAT_RADIUS.
    if threat > 0 and p["THREAT_TOWERS_NEAR"] > 0:
        r2 = float(p["THREAT_RADIUS"]) ** 2
        near = sum(1 for i in range(v.n) if B.own_tower(v, i) and B.d2(v.sx[i], v.sy[i], v.qx, v.qy) < r2)
        if near < p["THREAT_TOWERS_NEAR"]:
            dsite = B.nearest(v, v.qx, v.qy, lambda i: B.free(v, i) and not B.under_enemy_tower(v, i) and B.d2(v.sx[i], v.sy[i], v.qx, v.qy) < r2)
            if dsite >= 0 and (not hold or dsite == v.touched):
                if is_build(dsite, "TOWER"):
                    return "defence tower", det
                det["mismatch"] = "defence expected BUILD %d TOWER" % dsite
    # 2. The kiting: a knight within KITE_RANGE; a MOVE (or none).
    kite_on = any(B.d2(k[2], k[3], v.qx, v.qy) < float(p["KITE_RANGE"]) ** 2 for k in B.knights(v))
    if kite_on and kind == "MOVE":
        return "kiting (or the flight's overlap move)", det
    # 3. DEAD_MINE's arrival.
    tr = touch_rule(v, threat, mines, barracks, towers, income, want_archer)
    t = v.touched
    if (dead >= 0 and t == dead and threat == 0 and B.free(v, t) and v.sgold[t] > 0 and not B.under_enemy_tower(v, t)
            and is_build(t, "MINE")):
        return "DEAD_MINE arrival (mine built)", det
    # 4. The touch rule.
    if tr is not None and is_build(tr[1]) and (c[2] == tr[2] or tr[2] == "TOWER?" and c[2] == "TOWER"):
        what = {"TOWER": "top-up", "MINE": "mine"}.get(c[2], "build")
        if B.own_tower(v, t):
            return "touch rule: top-up (tower below 700)", det
        if v.typ[t] == B.MINE:
            return "touch rule: mine upgrade", det
        return "touch rule: %s on the free site" % c[2], det
    # 5. DEAD_MINE's errand under way.
    if dead >= 0:
        worth = (threat == 0 and B.clear_of_knights(v, v.qx, v.qy, p["DEAD_CLEAR"], p["DEAD_CLEAR_HP"]) and not B.under_enemy_tower(v, dead)
                 and (v.sgold[dead] > 0 if B.free(v, dead) else (v.typ[dead] == B.MINE and v.own[dead] == 0 and v.rate[dead] < v.maxmine[dead])))
        if worth and (is_build(dead, "MINE") or kind == "MOVE"):
            return "DEAD_MINE errand (walk)", det
    # 6. The flight under threat: her nearest own tower (no enemy-range test), or overlapSpot's spot.
    if threat > 0:
        tw = B.nearest(v, v.qx, v.qy, lambda i: B.own_tower(v, i))
        if kind == "BUILD" and B.own_tower(v, c[1]):
            det["flight_nearest"] = tw
            return "flight: %s" % ("nearest own tower" if c[1] == tw else "overlapSpot's touch point"), det
        if kind == "MOVE":
            return "flight: overlapSpot's move", det
        if tw < 0 and kind == "MOVE":
            return "flight: home", det
    # 7. ARCHERS: the archer barracks' walk.
    if want_archer and not hold and not B.wants_barracks(p, barracks, towers):
        a = archer_site(v)
        if a >= 0 and (is_build(a, "BARRACKS-ARCHER") or kind == "MOVE"):
            return "ARCHERS: the archer barracks' walk", det
    # 8. LADDER_CLEAR's hold (with PRESS_TOWER mode 1 first).
    fww = B.first_wave_window(v)
    if p["LADDER_CLEAR"] > 0 and not B.clear_of_knights(v, v.qx, v.qy, p["LADDER_CLEAR"]) and threat == 0 and towers >= 2 and not fww:
        ps = press_site(v, towers, hold) if (p["PRESS_MODE"] & 1) else -1
        if ps >= 0 and (is_build(ps, "TOWER") or is_build(ps, "MINE") or kind == "MOVE"):
            return "PRESS_TOWER in the hold", det
        tw = B.nearest(v, v.qx, v.qy, lambda i: B.own_tower(v, i) and not B.under_enemy_tower(v, i))
        if tw >= 0:
            if kind == "BUILD" and B.own_tower(v, c[1]):
                return "LADDER_CLEAR's hold: %s" % ("nearest safe tower" if c[1] == tw else "overlapSpot's touch point"), det
            if kind == "MOVE":
                return "LADDER_CLEAR's hold: overlapSpot's move", det
    # 9. PRESS_TOWER mode 4.
    if (p["PRESS_MODE"] & 4) and towers >= 2 and not fww and not B.wants_barracks(p, barracks, towers) and income >= p["INCOME_TARGET"]:
        ps = press_site(v, towers, hold)
        if ps >= 0 and (is_build(ps) or kind == "MOVE"):
            return "PRESS_TOWER (tower phase)", det
    # 10. The ladder's next site, else the idle tower.
    target = -1 if hold else B.next_site(v, v.qx, v.qy, mines, barracks, income, towers)
    det["next"] = target
    if target >= 0:
        if is_build(target) or kind == "MOVE":
            return "ladder: walk to the next site", det
    else:
        tw = B.nearest(v, v.hx, v.hy, lambda i: B.own_tower(v, i))
        it = B.idle_tower(v, tw) if tw >= 0 else -1
        det["idle"] = it
        if it >= 0 and is_build(it, "TOWER"):
            return "idle tower (%s)" % ("standing at it" if it == t else "walking to it"), det
        if it >= 0 and kind == "MOVE":
            return "idle tower (route move)", det
    # 11. DEAD_MINE's start: the rule in force tops up the full tower she touches; she sets out for a mine instead.
    if kind == "BUILD" and c[2] == "MINE" and t >= 0 and B.own_tower(v, t) and v.thp[t] >= p["DEAD_HP"] and threat == 0:
        return "DEAD_MINE start (from a full tower)", det
    if kind == "MOVE" and t >= 0 and B.own_tower(v, t) and v.thp[t] >= p["DEAD_HP"] and threat == 0:
        return "DEAD_MINE start (route move)", det
    if kind == "BUILD" and c[2] == "MINE" and threat == 0:
        return "DEAD_MINE errand (walk, inferred)", det
    det["mismatch"] = det.get("mismatch", "") + " none matched"
    return "unattributed", det
