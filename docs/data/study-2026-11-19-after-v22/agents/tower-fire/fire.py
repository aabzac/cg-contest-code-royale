"""Our queen under the enemy towers' fire in the play's Gold games (the study of 2026-11-19 after v22, direction "tower-fire"):
which rule of MainBot put her there on each turn she lost HP to an enemy tower, what else stood within reach, and which
turns of all the play's games a rule "out of the enemy towers' range" would act on.

Usage (from the repository root of the worktree; the raw replays are read from the main checkout, read-only):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/tower-fire/fire.py OUT.txt [MAIN_CHECKOUT]

Inputs: the play (../../play.py: 696 games; the study probe's turns.csv gives td, the HP the turn's enemy towers took with the
enemy knights removed) and the recorded CG games (replays/arena/<ver>/gold/upload-0N/games/<gid>.json in the main checkout),
decoded to boards by cgframes.py (a port of cr.tools.CgViewReplay; the queen's position, gold, HP, towers and mines agree with
the probe on 499 of 500 rows of a test game, the miss being the initial position's rounding). The rules: attrib.py walks
MainBot.play's branches in order on the bot's view (board.py) and names the first that agrees with the recorded command.

Definitions:
- in range: her position inside an enemy tower's range (strict, as MainBot.underEnemyTowerAt); the fire: td > 0.
- standing: she touches an own tower and the command is BUILD on it (a top-up, below 700 HP or not).
- a safe point of a tower: a point of its touch ring (r + 33 from the centre, RoutePlanner's landing ring; 72 headings) that
  touches no other site, is not inside a site, and lies outside every enemy tower's range plus a margin of 30 (a topped-up
  enemy tower grows by about 30 in range); its steps: ceil(straight distance / 60).
- the rule "safe stand" (the proposal's counterfactual, inferred): on a standing turn in range with no enemy knight within
  250, a MOVE to the nearest safe point of the same tower when one lies within 3 steps; she is out of range after those steps,
  and the HP of the rest of the stand is saved. A stand is a run of consecutive standing turns at one tower. stand.py replays
  the stands turn by turn instead (she moves again when a range grows over her) and varies the margin and the reach.
- the candidate rules of section 6 (their conditions on the recorded state; the HP "saved", inferred, is the fire on the turns
  B and E change, A's as above, and for C and D the fire of a run of consecutive changed turns whose first turn starts outside
  every range, none when she starts inside one): A SAFE_STAND as above; B overlapSpot's standing option not taken in range (a MOVE to her
  own position while in range); C no idle walk whose straight line crosses an enemy range (the IDLE_OVERLAP tower other than
  the one she touches); D SAFE_LADDER=3, the ladder's straight-walk test on sites of either half (the ladder's target then
  changes); E the flight's tower among those whose centre lies outside every enemy range. A lost race is turned when the HP
  saved reaches the margin (plus one on seat 1: an equal score ranks player 0 first).
"""
import importlib.util
import math
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import attrib as AT  # noqa: E402
import board as B  # noqa: E402
import cgframes as CF  # noqa: E402

_s = importlib.util.spec_from_file_location("v22_play", os.path.join(HERE, "..", "..", "play.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
A = P.A
MARGIN = 30
REACH = 3


def main_checkout():
    """The main checkout that holds replays/arena: the folder above .claude/worktrees when run from a worktree, else the root."""
    root = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
    k = root.replace("\\", "/").find("/.claude/worktrees/")
    return root[:k] if k >= 0 else root


def raw_path(main, g):
    return os.path.join(main, "replays", "arena", g["ver"], "gold", "upload-%02d" % g["upload"], "games", "%d.json" % g["gid"])


def safe_points(v, site, margin=MARGIN):
    out = []
    for (x, y) in B.ring_points(v, site):
        if any(B.d2(v.sx[j], v.sy[j], x, y) < float(v.trange[j] + margin) ** 2 for j in range(v.n) if B.enemy_tower(v, j)):
            continue
        out.append((x, y))
    return out


def nearest_safe(v, site, margin=MARGIN):
    """(steps, x, y, cover) of the safe point of the site nearest the queen, or None."""
    best = None
    for (x, y) in safe_points(v, site, margin):
        dd = math.sqrt(B.d2(x, y, v.qx, v.qy))
        if best is None or dd < best[0]:
            best = (dd, x, y)
    if best is None:
        return None
    return (int(math.ceil(best[0] / 60.0)), best[1], best[2], B.cover(v, best[1], best[2]))


def straight_crosses(v, x, y, tx, ty, stop):
    """The straight walk from (x, y) toward (tx, ty), until within stop of it, passes through an enemy tower's range (every 20)."""
    d = math.sqrt(B.d2(x, y, tx, ty))
    w = 0.0
    while w <= d - stop:
        f = w / d if d > 0 else 0
        if B.under_enemy_tower_at(v, x + f * (tx - x), y + f * (ty - y)):
            return True
        w += 20
    return False


CODE_PATHS = [
    "defence tower (threat, THREAT_TOWERS_NEAR): the free site's centre outside every enemy range; the walk a straight BUILD (no path test)",
    "kiting (kite / kiteSim): every candidate step must end outside every enemy range (underEnemyTowerAt); KITE_SIM's rollout counts the towers' fire",
    "DEAD_MINE (start, errand, arrival): the mine site's centre outside every enemy range; the walk RoutePlanner's",
    "touch rule (top-up, mine, build on the touched site): the touched site's centre outside every enemy range; her own position untested",
    "flight (threat > 0): her nearest own tower, NO enemy-range test; overlapSpot may replace it (below), else it stands",
    "overlapSpot (HOLD_OVERLAP, flight and hold): a touch point needs its tower's centre and the point outside every range; a heading's points too; "
    "the option 'stand where she is' is NOT tested",
    "ARCHERS: the archer site's centre outside every enemy range; the walk RoutePlanner's",
    "LADDER_CLEAR's hold: her nearest own tower whose centre lies outside every enemy range; the walk a straight BUILD (no path test); overlapSpot as above",
    "PRESS_TOWER: the free site's centre outside every enemy range; the walk RoutePlanner's",
    "the ladder (nextSite): the site's centre outside every enemy range; SAFE_LADDER=1 adds the straight-walk test for sites on the enemy half only",
    "the idle tower (IDLE_OVERLAP): towers whose centre lies in an enemy range only when no other stands; the walk RoutePlanner's; her stand untested",
    "RoutePlanner (every walkTo): a plan's steps must stay out of every range (safeSegment), but with no such plan (she starts in a range, or no detour "
    "of up to 3 MOVEs then straight clears it) it returns the straight BUILD, through the range",
]
RULES = ("A", "B", "C", "D", "E")
D_ALT, C_ALT, E_ALT = Counter(), Counter(), Counter()
NAMES = {
    "A": "SAFE_STAND: standing at an own tower in range, no knight within 250 -> the nearest safe point of it within 3 steps",
    "B": "OVERLAP_STAND: overlapSpot's 'stand where she is' not taken in range",
    "C": "IDLE_SAFE: no idle walk whose straight line crosses an enemy range",
    "D": "SAFE_LADDER=3: no ladder target (either half) whose straight walk crosses an enemy range",
    "E": "FLIGHT_SAFE: the flight's tower among those with the centre outside every enemy range",
}


def rule_acts(v, lab, det, c, inr):
    """The candidate rules that would change this turn's command (their conditions on the recorded state)."""
    acts = set()
    threat = det["threat"]
    stand = c is not None and c[0] == "BUILD" and v.touched >= 0 and c[1] == v.touched and B.own_tower(v, v.touched)
    if stand and inr and threat == 0:
        ns = nearest_safe(v, v.touched)
        if ns is not None and ns[0] <= REACH:
            acts.add("A")
    if c is not None and c[0] == "MOVE" and c[1] == v.qx and c[2] == v.qy and inr:
        acts.add("B")
    if lab.startswith("idle tower (walking") or lab == "idle tower (route move)":
        it = det.get("idle", -1)
        if it >= 0 and it != v.touched and B.walk_under_enemy_tower(v, v.qx, v.qy, it):
            acts.add("C")
            # what she would do instead: stay at the own tower she touches (its stand in range or not), or no tower to stay at
            t = v.touched
            if t >= 0 and B.own_tower(v, t):
                C_ALT["stays at the own tower she touches, %s" % ("her stand in range" if inr else "her stand out of range")] += 1
            else:
                C_ALT["touches no own tower (the walk stands)" if not inr else "touches no own tower, in range"] += 1
    if lab == "ladder: walk to the next site":
        tgt = det.get("next", -1)
        if tgt >= 0 and B.walk_under_enemy_tower(v, v.qx, v.qy, tgt):
            acts.add("D")
            # what the ladder takes instead under SAFE_LADDER=3: another site (the same structure kind) or none (the idle tower)
            p0 = v.p
            v.p = dict(p0, SAFE_LADDER=3)
            mines, barracks, towers, income, want_archer, rush = B.ladder_state(v)
            alt = B.next_site(v, v.qx, v.qy, mines, barracks, income, towers)
            v.p = p0
            what = c[2] if c is not None and c[0] == "BUILD" else "MOVE"
            D_ALT[(what, ("another site" if alt >= 0 else "none (idle)") + (", she starts in range" if inr else ", she starts out of range"))] += 1
    if lab == "flight: nearest own tower" and c is not None and c[0] == "BUILD" and B.under_enemy_tower(v, c[1]):
        safe = B.nearest(v, v.qx, v.qy, lambda j: B.own_tower(v, j) and not B.under_enemy_tower(v, j))
        if safe >= 0:
            acts.add("E")
            extra = (math.sqrt(B.d2(v.sx[safe], v.sy[safe], v.qx, v.qy)) - v.sr[safe]) - (math.sqrt(B.d2(v.sx[c[1]], v.sy[c[1]], v.qx, v.qy)) - v.sr[c[1]])
            E_ALT[int(math.ceil(max(0.0, extra) / 60.0))] += 1
    return acts


def group(label):
    if label.startswith("idle tower"):
        return "idle tower (IDLE_OVERLAP)"
    if label.startswith("LADDER_CLEAR"):
        return "LADDER_CLEAR's hold"
    if label.startswith("flight") or label.startswith("kiting") or label.startswith("defence"):
        return "under threat (flight, kiting, defence)"
    if label.startswith("touch rule: top-up"):
        return "touch rule's top-up (below 700)"
    if label.startswith("ladder"):
        return "ladder's walk to its next site"
    if label.startswith("ARCHERS") or "ARCHER" in label:
        return "ARCHERS' barracks"
    if label.startswith("DEAD_MINE"):
        return "DEAD_MINE"
    return "other (" + label + ")"


def scan(main, g, keep_all):
    """Every turn of a game: (t, label, cmd, view summary)."""
    d = CF.decode(raw_path(main, g))
    seat = g["seat"]
    tdr = {int(r["t"]): A.fnum(r["td"]) for r in g["ts"]}
    rows = []
    dead = -1
    for v in B.views(d, seat, g["ver"]):
        t = v.t
        q0, _ = CF.lines(d["frames"][t + 1]["cmds"][seat])
        c = AT.parse(q0)
        lab, det = AT.attribute(v, c, dead)
        if lab.startswith("DEAD_MINE start"):
            dead = AT.dead_mine_site(v)
        elif lab.startswith("DEAD_MINE"):
            if c and c[0] == "BUILD" and c[1] == v.touched:
                dead = -1
        else:
            dead = -1
        inr = B.enemy_towers_at(v, v.qx, v.qy)
        td = tdr.get(t, 0.0)
        acts = rule_acts(v, lab, det, c, inr)
        if not keep_all and not inr and td <= 0 and not acts:
            continue
        stand = c is not None and c[0] == "BUILD" and v.touched >= 0 and c[1] == v.touched and B.own_tower(v, v.touched)
        r = {"t": t, "label": lab, "cmd": q0, "td": td, "inr": len(inr), "stand": stand, "threat": det["threat"],
             "k500": sum(1 for k in B.knights(v) if B.d2(k[2], k[3], v.qx, v.qy) < 500 ** 2), "touched": v.touched,
             "thp": v.thp[v.touched] if v.touched >= 0 and B.own_tower(v, v.touched) else -1, "hp": v.hp, "ehp": v.ehp,
             "fire": B.fire_at(v, v.qx, v.qy), "centre": B.under_enemy_tower(v, v.touched) if v.touched >= 0 else None, "acts": acts}
        if inr or td > 0:
            if stand:
                ns = nearest_safe(v, v.touched)
                r["same"] = ns
            # the nearest safe point of any own tower, and the target's own safe points for a walk
            best = None
            for j in range(v.n):
                if not B.own_tower(v, j):
                    continue
                ns = nearest_safe(v, j)
                if ns and (best is None or ns[0] < best[1][0]):
                    best = (j, ns)
            r["any"] = best
            if c is not None and c[0] == "BUILD" and c[1] != v.touched:
                tgt = c[1]
                r["target"] = tgt
                r["target_centre"] = B.under_enemy_tower(v, tgt)
                r["target_safe"] = len(safe_points(v, tgt)) > 0
                r["crosses"] = straight_crosses(v, v.qx, v.qy, v.sx[tgt], v.sy[tgt], v.sr[tgt] + 35)
                r["target_kind"] = "own tower" if B.own_tower(v, tgt) else ("free" if B.free(v, tgt) else "other")
        rows.append(r)
    return rows


def stands(rows):
    """Runs of consecutive standing turns in range with no knight within 250 at one tower: [(tower, [rows])]."""
    out, cur = [], None
    for r in rows:
        ok = r["stand"] and r["inr"] > 0 and r["threat"] == 0
        if ok and cur is not None and cur[0] == r["touched"] and cur[1][-1]["t"] == r["t"] - 1:
            cur[1].append(r)
            continue
        if cur is not None:
            out.append(cur)
            cur = None
        if ok:
            cur = (r["touched"], [r])
    if cur is not None:
        out.append(cur)
    return out


def saved_safe_stand(run):
    """The HP the rule "safe stand" would save on a stand (inferred): she sets out on the stand's first turn and is at the safe
    point at the end of turn steps - 1 of it (the towers fire at the turn's end), so the fire from that turn on is saved."""
    first = run[1][0]
    ns = first.get("same")
    if ns is None or ns[0] > REACH:
        return 0.0, None
    steps = ns[0]
    return sum(r["td"] for r in run[1][steps - 1:]), steps


def main():
    out = sys.argv[1]
    main_dir = sys.argv[2] if len(sys.argv) > 2 else main_checkout()
    games = P.play()
    L = ["Our queen under the enemy towers' fire in the play's Gold games (docs/data/study-2026-11-19-after-v22/agents/tower-fire/fire.py)."]
    fire = [g for g in games if g["td"] > 0]
    L.append("the play: %d games (%s); games with HP to enemy towers: %d (%s), %.0f HP in all (%s)" % (
        len(games), ", ".join("%s %d" % kv for kv in sorted(Counter(g["ver"] for g in games).items())), len(fire),
        ", ".join("%s %d" % kv for kv in sorted(Counter(g["ver"] for g in fire).items())), sum(g["td"] for g in fire),
        ", ".join("%s %.0f" % (v, sum(g["td"] for g in fire if g["ver"] == v)) for v in ("v20", "v21", "v22"))))
    L.append("  their results: won %d, deaths %d, lost races %d (lost by less than the towers took: %d; by as much: %d); HP to towers a game over all games %.3f" % (
        sum(g["won"] for g in fire), sum(g["death"] for g in fire), sum(g["race_lost"] for g in fire),
        sum(1 for g in fire if g["race_lost"] and -g["margin"] < g["td"]), sum(1 for g in fire if g["race_lost"] and -g["margin"] == g["td"]),
        sum(g["td"] for g in games) / len(games)))

    # Scan: the fire games turn by turn (every turn, for the rules' runs), then all games' in-range turns.
    per = {}
    for g in fire:
        per[g["gid"]] = scan(main_dir, g, True)
    allrows = {}
    for g in games:
        if g["gid"] in per:
            allrows[g["gid"]] = [r for r in per[g["gid"]] if r["inr"] or r["td"] > 0 or r["acts"]]
        else:
            allrows[g["gid"]] = scan(main_dir, g, False)

    L += ["", "== 0. the enemy-range tests of MainBot.play's branches (cr/bot/current/MainBot.java, RoutePlanner.java at 37b866b; read, not run)"]
    L += ["  " + x for x in CODE_PATHS]
    L += ["", "== 1. the fire turns by the rule that printed the command (attrib.py): HP, turns, games"]
    hp, tn, gs = Counter(), Counter(), defaultdict(set)
    hpg, tng, gsg = Counter(), Counter(), defaultdict(set)
    for g in fire:
        for r in per[g["gid"]]:
            if r["td"] > 0:
                hp[r["label"]] += r["td"]; tn[r["label"]] += 1; gs[r["label"]].add(g["gid"])
                k = group(r["label"])
                hpg[k] += r["td"]; tng[k] += 1; gsg[k].add(g["gid"])
    for k, x in hpg.most_common():
        L.append("  %-45s %4.0f HP on %3d turns in %2d games" % (k, x, tng[k], len(gsg[k])))
        for lab, y in hp.most_common():
            if group(lab) == k:
                L.append("      %-55s %4.0f HP on %3d turns in %2d games" % (lab, y, tn[lab], len(gs[lab])))
    st = [r for g in fire for r in per[g["gid"]] if r["td"] > 0]
    stand = [r for r in st if r["stand"]]
    L.append("  standing at an own tower (touching it, BUILD on it): %.0f HP on %d turns; the tower at 700 HP or more on %d of them (%.0f HP: a top-up worth "
             "nothing); its centre outside every enemy range on %d (%.0f HP); no knight within 250 on %d (%.0f HP), none within 500 on %d (%.0f HP)" % (
                 sum(r["td"] for r in stand), len(stand), sum(1 for r in stand if r["thp"] >= 700), sum(r["td"] for r in stand if r["thp"] >= 700),
                 sum(1 for r in stand if not r["centre"]), sum(r["td"] for r in stand if not r["centre"]), sum(1 for r in stand if r["threat"] == 0),
                 sum(r["td"] for r in stand if r["threat"] == 0), sum(1 for r in stand if r["k500"] == 0), sum(r["td"] for r in stand if r["k500"] == 0)))
    walk = [r for r in st if not r["stand"]]
    L.append("  not standing (walking, moving, building elsewhere): %.0f HP on %d turns; a BUILD walk to another site on %d (%.0f HP): to an own tower %d, "
             "to a free site %d; the straight walk to the target crosses an enemy range on %d of them; the target's centre in range on %d; the target "
             "has a safe point on %d" % (
                 sum(r["td"] for r in walk), len(walk), sum(1 for r in walk if "target" in r), sum(r["td"] for r in walk if "target" in r),
                 sum(1 for r in walk if r.get("target_kind") == "own tower"), sum(1 for r in walk if r.get("target_kind") == "free"),
                 sum(1 for r in walk if r.get("crosses")), sum(1 for r in walk if r.get("target_centre")), sum(1 for r in walk if r.get("target_safe"))))
    L.append("  the fire's damage a turn: 1 HP on %d turns, 2 on %d, 3 or more on %d; the towers' damage at her position as the board computes it agrees with td on %d of %d turns" % (
        sum(1 for r in st if r["td"] == 1), sum(1 for r in st if r["td"] == 2), sum(1 for r in st if r["td"] >= 3),
        sum(1 for r in st if r["fire"] == r["td"]), len(st)))

    L += ["", "== 2. the standing turns in range: is there a safe point of the same tower, of another one (margin %d)?" % MARGIN]
    for name, f in (("all standing fire turns", lambda r: True), ("no knight within 250", lambda r: r["threat"] == 0),
                    ("a knight within 250", lambda r: r["threat"] > 0)):
        sub = [r for r in stand if f(r)]
        if not sub:
            continue
        same = [r for r in sub if r.get("same")]
        L.append("  %-26s %3d turns, %3.0f HP: a safe point of the same tower on %d turns (%.0f HP; steps %s; own towers covering it %s); none, but one of "
                 "another own tower on %d (steps %s); none at all %d" % (
                     name, len(sub), sum(r["td"] for r in sub), len(same), sum(r["td"] for r in same),
                     dict(sorted(Counter(r["same"][0] for r in same).items())), dict(sorted(Counter(r["same"][3] for r in same).items())),
                     sum(1 for r in sub if not r.get("same") and r.get("any")), dict(sorted(Counter(r["any"][1][0] for r in sub if not r.get("same") and r.get("any")).items())),
                     sum(1 for r in sub if not r.get("same") and not r.get("any"))))

    L += ["", "== 3. game by game: result, margin, HP to towers, by rule; the first fire turn's alternative"]
    for g in sorted(fire, key=lambda g: -g["td"]):
        rows = [r for r in per[g["gid"]] if r["td"] > 0]
        by = Counter()
        for r in rows:
            by[group(r["label"])] += r["td"]
        res = "won " if g["won"] else ("died" if g["death"] else "lost")
        flip = ""
        if g["race_lost"]:
            need = -g["margin"] + (0 if g["seat"] == 0 else 1)
            flip = "; %s" % ("the towers' HP would turn it (needs %d)" % need if g["td"] >= need else "needs %d more than the towers took" % (need - g["td"]))
        L.append("  %d %s up%d seat %d vs %-16s %s margin %+4d, rating %5.2f; towers took %2.0f HP on %2d turns (%d-%d)%s" % (
            g["gid"], g["ver"], g["upload"], g["seat"], g["opp"] or "(boss)", res, g["margin"], g["rating"] or 0, g["td"], len(rows),
            rows[0]["t"], rows[-1]["t"], flip))
        L.append("      by rule: %s" % "; ".join("%s %.0f" % kv for kv in by.most_common()))
        runs = stands(per[g["gid"]])
        for tw, run in runs:
            hp_run = sum(r["td"] for r in run)
            if hp_run <= 0:
                continue
            first = run[0]
            s = first.get("same")
            L.append("      stand at tower %d, turns %d-%d (%d turns in range, %.0f HP), its HP %d at the start, %s; %s" % (
                tw, run[0]["t"], run[-1]["t"], len(run), hp_run, first["thp"], Counter(group(r["label"]) for r in run).most_common(1)[0][0],
                "a safe point of it %d step(s) away, covered by %d own tower(s)" % (s[0], s[3]) if s else (
                    "no safe point on it; the nearest safe point of another own tower (%d) %d steps away" % (first["any"][0], first["any"][1][0]) if first.get("any") else "no safe point at any own tower")))
        wk = [r for r in rows if "target" in r]
        if wk:
            L.append("      walks under fire: %s" % "; ".join("t%d %s (%s %s, centre in range %s, safe point %s, straight walk crosses %s)" % (
                r["t"], r["cmd"], group(r["label"]), r["target_kind"], "yes" if r["target_centre"] else "no", "yes" if r["target_safe"] else "no",
                "yes" if r["crosses"] else "no") for r in wk[:6]) + (" ..." if len(wk) > 6 else ""))

    L += ["", "== 4. all the play's games: the turns in an enemy tower's range (the rule's reach)"]
    inr = [(g, r) for g in games for r in allrows[g["gid"]] if r["inr"] > 0]
    L.append("  turns in range: %d in %d games; with fire %d (%.0f HP); a knight within 250 on %d; standing at an own tower on %d (%d games), with fire %d" % (
        len(inr), len(set(g["gid"] for g, r in inr)), sum(1 for g, r in inr if r["td"] > 0), sum(r["td"] for g, r in inr),
        sum(1 for g, r in inr if r["threat"] > 0), sum(1 for g, r in inr if r["stand"]), len(set(g["gid"] for g, r in inr if r["stand"])),
        sum(1 for g, r in inr if r["stand"] and r["td"] > 0)))
    fire_out = [(g, r) for g in games for r in allrows[g["gid"]] if r["td"] > 0 and r["inr"] == 0]
    L.append("  fire turns that start outside every range (she walks in during the turn): %d (%.0f HP)" % (len(fire_out), sum(r["td"] for g, r in fire_out)))
    by = Counter()
    byh = Counter()
    byg = defaultdict(set)
    for g, r in inr:
        k = group(r["label"]) + (", standing" if r["stand"] else ", not standing")
        by[k] += 1
        byh[k] += r["td"]
        byg[k].add(g["gid"])
    for k, n in by.most_common():
        L.append("    %-60s %4d turns in %3d games, %4.0f HP" % (k, n, len(byg[k]), byh[k]))

    L += ["", "== 5. the rule \"safe stand\" (counterfactual, inferred): a stand in range with no knight within 250 -> the nearest safe point of the same tower within %d steps" % REACH]
    tot_runs = tot_turns = acted_runs = 0
    saved = 0.0
    saved_g = Counter()
    games_acted = set()
    steps_c = Counter()
    for g in games:
        for tw, run in stands(allrows[g["gid"]]):
            tot_runs += 1
            tot_turns += len(run)
            s, steps = saved_safe_stand((tw, run))
            if steps is not None:
                acted_runs += 1
                steps_c[steps] += 1
                games_acted.add(g["gid"])
                saved += s
                saved_g[g["gid"]] += s
    L.append("  stands in range with no knight within 250: %d (%d turns) in %d games; the rule acts on %d of them (in %d games; steps %s)" % (
        tot_runs, tot_turns, len(set(g["gid"] for g in games for _ in stands(allrows[g["gid"]]))), acted_runs, len(games_acted), dict(sorted(steps_c.items()))))
    L.append("  HP saved (the stand's fire after the step): %.0f of the %.0f HP of all fire, in %d games" % (saved, sum(g["td"] for g in games), sum(1 for x in saved_g.values() if x > 0)))
    for g in sorted(games, key=lambda g: -saved_g.get(g["gid"], 0)):
        x = saved_g.get(g["gid"], 0)
        if x <= 0:
            continue
        need = -g["margin"] + (0 if g["seat"] == 0 else 1) if g["race_lost"] else None
        L.append("    %d %-16s %s margin %+d: saved %.0f%s" % (g["gid"], g["opp"] or "(boss)", "won " if g["won"] else ("died" if g["death"] else "lost"),
                                                        g["margin"], x, ("; turns the race" if need is not None and x >= need else ("; needs %d" % need if need is not None else ""))))

    L += ["", "== 6. the candidate rules over all the play's games: the turns each would change, the fire on them, the HP saved (inferred) and the lost races it turns"]
    need = {g["gid"]: (-g["margin"] + (0 if g["seat"] == 0 else 1)) for g in games if g["race_lost"]}
    saved_by = {k: Counter() for k in RULES}
    for g in games:
        rows = allrows[g["gid"]]
        for tw, run in stands(rows):
            s, steps = saved_safe_stand((tw, run))
            saved_by["A"][g["gid"]] += s
        for r in rows:
            for k in ("B", "E"):
                if k in r["acts"]:
                    saved_by[k][g["gid"]] += r["td"]
        # C and D change a walk only where it starts: a run of consecutive turns the rule would change is saved whole when its
        # first turn starts outside every range (she would not set out), and not at all when she is already in a range (every
        # straight walk from there crosses one, so the rule leaves the command as it is).
        for k in ("C", "D"):
            seq = []
            for r in rows + [None]:
                if r is not None and k in r["acts"] and (not seq or seq[-1]["t"] == r["t"] - 1):
                    seq.append(r)
                    continue
                if seq and seq[0]["inr"] == 0:
                    saved_by[k][g["gid"]] += sum(x["td"] for x in seq)
                seq = [r] if r is not None and k in r["acts"] else []
    for k in RULES:
        acted = [(g, r) for g in games for r in allrows[g["gid"]] if k in r["acts"]]
        ag = set(g["gid"] for g, r in acted)
        fg = set(g["gid"] for g, r in acted if r["td"] > 0)
        turned = sorted(gid for gid, x in saved_by[k].items() if gid in need and x > 0 and x >= need[gid])
        L.append("  %s. %s" % (k, NAMES[k]))
        L.append("      acts on %d turns in %d games (%d with v22's commands, %d v21's, %d v20's); with fire on %d of those turns in %d games (%.0f HP); "
                 "HP saved %.0f in %d games; lost races it turns alone: %d %s" % (
                     len(acted), len(ag), sum(1 for g in games if g["gid"] in ag and g["ver"] == "v22"), sum(1 for g in games if g["gid"] in ag and g["ver"] == "v21"),
                     sum(1 for g in games if g["gid"] in ag and g["ver"] == "v20"), sum(1 for g, r in acted if r["td"] > 0), len(fg),
                     sum(r["td"] for g, r in acted), sum(saved_by[k].values()), sum(1 for x in saved_by[k].values() if x > 0), len(turned), turned))
        L.append("      the games it acts in without fire on those turns: %d" % len(ag - fg))
    tot = Counter()
    for k in RULES:
        for gid, x in saved_by[k].items():
            tot[gid] += x
    for combo in (("A",), ("A", "B"), ("A", "B", "C"), ("A", "B", "C", "D"), ("A", "B", "C", "D", "E")):
        s = Counter()
        for k in combo:
            for gid, x in saved_by[k].items():
                s[gid] += x
        turned = sorted(gid for gid, x in s.items() if gid in need and x >= need[gid])
        L.append("  together %-12s HP saved %4.0f of %.0f; lost races turned %d of %d (%s)" % (
            "+".join(combo), sum(s.values()), sum(g["td"] for g in games), len(turned),
            sum(1 for g in fire if g["race_lost"] and -g["margin"] + (0 if g["seat"] == 0 else 1) <= g["td"]), turned))
    L.append("  D's turns by the walk's structure and what SAFE_LADDER=3 takes instead (the walker's straight-walk test on every site): %s" % (
        "; ".join("%s -> %s: %d" % (k[0], k[1], n) for k, n in sorted(D_ALT.items(), key=lambda kv: -kv[1]))))
    L.append("  C's turns by what she would do instead: %s" % "; ".join("%s %d" % kv for kv in C_ALT.most_common()))
    L.append("  E's turns by the extra walk to the nearest own tower with its centre outside every range (steps beyond the nearest tower's): %s" % (
        dict(sorted(E_ALT.items()))))
    L.append("  the lost races the towers' HP could turn (their need: the margin, plus 1 on seat 1), with each rule's saving:")
    for g in sorted(fire, key=lambda g: g["margin"]):
        if not g["race_lost"] or need[g["gid"]] > g["td"]:
            continue
        L.append("    %d %-16s seat %d margin %+d needs %d; towers took %.0f: %s" % (
            g["gid"], g["opp"] or "(boss)", g["seat"], g["margin"], need[g["gid"]], g["td"],
            ", ".join("%s %.0f" % (k, saved_by[k][g["gid"]]) for k in RULES if saved_by[k][g["gid"]] > 0) or "no rule"))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
