"""The giants and the archers of the play's recorded Gold games, unit by unit, from the recorded viewer states.

Shared by the scripts of this folder. Run from the worktree's root; the raw games are read (read-only) from the main
checkout's replays/arena/<version>/gold/upload-0N/games/<gameId>.json (CR_MAIN overrides where the main checkout is).

Definitions (frames[t] is the state before turn t, as the study probe's row t; see replay.py):
- a unit is one entity id; it is born on the first frame it is seen and dies on the first frame it is gone (it died
  during the turn before); "alive at the end" when it is on the game's last frame.
- an enemy giant's training: the opponent's giant wave rows of the probe (g["grel"], the turn the training started); the
  giant it makes is first seen 10 turns later (matched by that turn, +-1).
- an archer of ours engages a creep on turn t-1 when, on frame t, that creep is the enemy creep nearest the archer (the
  creeps first seen on frame t excluded: they spawn after the attacks) and lies within reach (an archer's radius 25, the
  target's radius, the range 200 and 5); a giant takes 10 from each archer that engages it, other creeps 2.
- a giant's HP lost on turn t-1 (frame t-1 less frame t) is split into aging (1), our archers (10 an engaging archer, at
  most the loss less 1) and the rest (our towers: they fire after the creeps act).
- a giant busts an own tower on turn t-1 when on frame t it touches the tower's site (40 + the site's radius + 5); a
  tower lost to a giant: an own tower on frame t-1 that is gone on frame t with a giant touching its site on frame t (or
  on frame t-1), credited to that giant.
- train(): v22's MainBot.train() rewritten over the recorded state (the barracks' training from the recorded TRAIN
  lines and the build times), so that the alternatives of forms.py can be read turn by turn; checked against v22's
  recorded TRAIN lines (forms.py prints the agreement).
"""
import importlib.util
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.dirname(os.path.dirname(HERE))
_s = importlib.util.spec_from_file_location("archers_replay", os.path.join(HERE, "replay.py"))
RP = importlib.util.module_from_spec(_s)
_s.loader.exec_module(RP)
_p = importlib.util.spec_from_file_location("v22_play", os.path.join(STUDY, "play.py"))
P = importlib.util.module_from_spec(_p)
_p.loader.exec_module(P)

ROOT = os.getcwd().replace("\\", "/")
MAIN = os.environ.get("CR_MAIN") or (ROOT.split("/.claude/worktrees/")[0] if "/.claude/worktrees/" in ROOT else ROOT)
RADIUS = {"K": 20, "A": 25, "G": 40}
BUILD = {"K": 5, "A": 8, "G": 10}
COST = {"K": 80, "A": 100, "G": 140}
COUNT = {"K": 4, "A": 2, "G": 1}


def path(g):
    return "%s/replays/arena/%s/gold/upload-%02d/games/%d.json" % (MAIN, g["ver"], g["upload"], g["gid"])


def d2(ax, ay, bx, by):
    return (ax - bx) ** 2 + (ay - by) ** 2


def train_sites(line):
    if not line:
        return []
    toks = line.split()
    if not toks or toks[0] != "TRAIN":
        return []
    out = []
    for t in toks[1:]:
        try:
            out.append(int(t))
        except ValueError:
            pass
    return out


def tracks(g):
    """The game's units and the per-frame counts (see the module's docstring)."""
    r = RP.decode(path(g))
    me, op = g["seat"], 1 - g["seat"]
    F = r["frames"]
    n = len(F)
    sites = r["sites"]
    units = {}
    for t, fr in enumerate(F):
        for (eid, owner, typ, x, y, hp) in fr["creeps"]:
            u = units.get(eid)
            if u is None:
                u = units[eid] = {"eid": eid, "owner": owner, "type": typ, "born": t, "last": t, "hp": {}, "pos": {}}
            u["last"] = t
            u["hp"][t] = hp
            u["pos"][t] = (x, y)
    for u in units.values():
        u["died"] = None if u["last"] == n - 1 else u["last"] + 1
        u["life"] = (u["last"] + 1 if u["died"] is None else u["died"]) - u["born"]
    by_frame = [[] for _ in range(n)]
    for u in units.values():
        for t in u["pos"]:
            by_frame[t].append(u)
    # own towers per frame: site -> (hp, range)
    towers = []
    for fr in F:
        towers.append({s: (v[2], v[3]) for s, v in fr["structures"].items() if v[0] == "T" and v[1] == me})
    giants = sorted((u for u in units.values() if u["owner"] == op and u["type"] == "G"), key=lambda u: (u["born"], u["eid"]))
    archers = sorted((u for u in units.values() if u["owner"] == me and u["type"] == "A"), key=lambda u: (u["born"], u["eid"]))
    for u in giants:
        u.update({"dmg_archer": 0, "dmg_tower": 0, "dmg_age": 0, "busts": [], "taken": [], "eng_turns": 0, "first_eng": None})
    for a in archers:
        a.update({"eng_G": 0, "eng_K": 0, "eng_A": 0, "eng_none": 0, "first_G": None, "giants_hit": set()})
    # engagements: on frame t (t >= 1) the archers' targets of turn t-1
    for t in range(1, n):
        alive = [u for u in by_frame[t] if u["born"] < t]
        gone = [u for u in by_frame[t - 1] if u["died"] == t]
        foes = [u for u in alive + gone if u["owner"] == op]
        for a in by_frame[t]:
            if a["owner"] != me or a["type"] != "A" or a["born"] >= t:
                continue
            ax, ay = a["pos"][t]
            best, bd = None, None
            for f in foes:
                fx, fy = f["pos"][t] if t in f["pos"] else f["pos"][t - 1]
                dd = d2(ax, ay, fx, fy)
                if best is None or dd < bd:
                    best, bd = f, dd
            if best is None:
                a["eng_none"] += 1
                continue
            reach = 25 + RADIUS[best["type"]] + 200 + 5
            if bd < reach * reach:
                a["eng_" + best["type"]] += 1
                if best["type"] == "G":
                    if a["first_G"] is None:
                        a["first_G"] = t - a["born"]
                    a["giants_hit"].add(best["eid"])
                    best.setdefault("_hits", {}).setdefault(t, 0)
                    best["_hits"][t] += 1
            else:
                a["eng_none"] += 1
    for u in giants:
        hits = u.pop("_hits", {})
        ts = sorted(u["hp"])
        for t in ts:
            if t - 1 in u["hp"]:
                loss = u["hp"][t - 1] - u["hp"][t]
                k = hits.get(t, 0)
                arch = min(max(loss - 1, 0), 10 * k)
                u["dmg_age"] += 1
                u["dmg_archer"] += arch
                u["dmg_tower"] += max(loss - 1 - arch, 0)
                if k:
                    u["eng_turns"] += 1
                    if u["first_eng"] is None:
                        u["first_eng"] = t
        if u["died"] is not None and u["hp"].get(u["last"]) is not None:
            # the turn it died: what was left of its HP; the engaging archers on the frame it is gone are not known, so
            # the archers present within reach of its last position are counted
            t = u["died"]
            left = u["hp"][u["last"]]
            gx, gy = u["pos"][u["last"]]
            k = 0
            for a in by_frame[t] if t < n else []:
                if a["owner"] == me and a["type"] == "A" and a["born"] < t:
                    ax, ay = a["pos"][t]
                    if d2(ax, ay, gx, gy) < (25 + 40 + 200 + 5) ** 2:
                        k += 1
            arch = min(max(left - 1, 0), 10 * k)
            u["dmg_age"] += 1
            u["dmg_archer"] += arch
            u["dmg_tower"] += max(left - 1 - arch, 0)
            u["killed_by_archers"] = 1 if arch > 0 else 0
        else:
            u["killed_by_archers"] = 0
        u["hp_born"] = u["hp"][u["born"]]
    # busts and towers taken
    for t in range(1, n):
        gs = [u for u in by_frame[t] if u["owner"] == op and u["type"] == "G"]
        for u in gs:
            gx, gy = u["pos"][t]
            for s in sorted(towers[t - 1]):
                x, y, rad = sites[s]
                if d2(gx, gy, x, y) < (40 + rad + 5 + 1) ** 2:
                    u["busts"].append((t - 1, s))
                    break
        for s in towers[t - 1]:
            if s in towers[t]:
                continue
            x, y, rad = sites[s]
            hp_before = towers[t - 1][s][0]
            if hp_before is not None and hp_before <= 4:
                continue  # melted
            cand = [u for u in by_frame[t] + by_frame[t - 1] if u["owner"] == op and u["type"] == "G"]
            best, bd = None, None
            for u in cand:
                gx, gy = u["pos"][t] if t in u["pos"] else u["pos"][t - 1]
                dd = d2(gx, gy, x, y)
                if best is None or dd < bd:
                    best, bd = u, dd
            if best is not None and bd < (40 + rad + 5 + 30) ** 2:
                if (t - 1, s) not in best["taken"]:
                    best["taken"].append((t - 1, s))
    for u in giants:
        u["first_bust"] = u["busts"][0][0] if u["busts"] else None
        x, y = u["pos"][u["born"]]
        tw = towers[u["born"]]
        u["tower_dist_born"] = min((math.sqrt(d2(x, y, sites[s][0], sites[s][1])) for s in tw), default=None)
        u["archers_born"] = sum(1 for a in by_frame[u["born"]] if a["owner"] == me and a["type"] == "A")
        u["towers_born"] = len(tw)
    for a in archers:
        a["giants_hit"] = len(a["giants_hit"])
    counts = []
    for t in range(n):
        fr = F[t]
        c = {"our_A": 0, "our_K": 0, "op_G": 0, "op_K": 0, "op_A": 0}
        for (eid, owner, typ, x, y, hp) in fr["creeps"]:
            if owner == me and typ in ("A", "K"):
                c["our_" + typ] += 1
            elif owner == op:
                c["op_" + typ] += 1
        c["gold"] = fr["gold"][me]
        c["ogold"] = fr["gold"][op]
        c["T"] = len(towers[t])
        counts.append(c)
    return {"r": r, "me": me, "op": op, "n": n, "units": units, "giants": giants, "archers": archers, "towers": towers, "counts": counts,
            "by_frame": by_frame}


def sets():
    """(v20, v21, v22, v22's games with an enemy giant barracks, the play's (v21's 371 and the 266 of v20 the rule of the
    early barracks would not change; docs/data/exp-2026-11-18-archers/arena.py) with one)."""
    v20, v21, v22 = P.versions()
    changed = P._cache["changed20"]
    play = v21 + [g for g in v20 if g["gid"] not in changed]
    return v20, v21, v22, [g for g in v22 if g["hasgb"]], [g for g in play if g["hasgb"]], play


def summary(g, tr):
    """The light per-game record the analyses use: the game's dict fields plus the units without their per-frame tracks."""
    keep = ("eid", "born", "died", "last", "life", "hp_born", "dmg_archer", "dmg_tower", "dmg_age", "busts", "taken", "eng_turns", "first_eng",
            "first_bust", "tower_dist_born", "archers_born", "towers_born", "killed_by_archers", "eng_G", "eng_K", "eng_A", "eng_none", "first_G",
            "giants_hit")
    m, left = match_giants(g, tr)
    gi = []
    for s, u in m:
        d = {"train": s}
        if u is not None:
            d.update({k: u[k] for k in keep if k in u})
        gi.append(d)
    ar = [{k: a[k] for k in keep if k in a} for a in tr["archers"]]
    return {"giants": gi, "unmatched": len(left), "archers": ar, "counts": tr["counts"], "n": tr["n"]}


def summaries(gs):
    """gid -> summary(g, tracks(g)) for the games; with CR_ARCHERS_CACHE set to a directory, cached there by game id
    (pickle), so that the scripts of this folder decode each game once."""
    import pickle
    cache = os.environ.get("CR_ARCHERS_CACHE")
    out = {}
    for g in gs:
        f = os.path.join(cache, "%d.pkl" % g["gid"]) if cache else None
        if f and os.path.exists(f):
            with open(f, "rb") as h:
                out[g["gid"]] = pickle.load(h)
            continue
        s = summary(g, tracks(g))
        out[g["gid"]] = s
        if f:
            os.makedirs(cache, exist_ok=True)
            with open(f, "wb") as h:
                pickle.dump(s, h)
    return out


def match_giants(g, tr):
    """The opponent's giant trainings (g["grel"]) matched to the giants seen: a list of (training turn, giant or None)."""
    left = list(tr["giants"])
    out = []
    for s in g["grel"]:
        hit = None
        for u in left:
            if abs(u["born"] - (s + 10)) <= 1:
                hit = u
                break
        if hit is not None:
            left.remove(hit)
        out.append((s, hit))
    return out, left


def barracks_state(tr, who):
    """Per frame t: {site: (kind, training, the training's start turn or None)} for the barracks of player `who`, the training
    read from the recorded TRAIN lines of that player (a training started on turn t' runs on the frames t' + 1 .. t' + build - 1)."""
    F = tr["r"]["frames"]
    n = tr["n"]
    started = {}
    out = []
    for t in range(n):
        fr = F[t]
        cur = {}
        for s, v in fr["structures"].items():
            if v[0] == "B" and v[1] == who:
                kind = v[3]
                t0 = started.get(s)
                busy = t0 is not None and t0[1] == kind and t0[0] < t < t0[0] + BUILD[kind]
                cur[s] = (kind, busy, t0[0] if busy else None)
        out.append(cur)
        # the turn t's TRAIN line: frames[t + 1]["cmds"]; the referee takes it whole or not at all
        if t + 1 < n:
            q, line = RP.lines(F[t + 1]["cmds"][who])
            ss = train_sites(line)
            if ss and len(set(ss)) == len(ss) and all(s in cur and not cur[s][1] for s in ss):
                cost = sum(COST[cur[s][0]] for s in ss)
                units = sum(1 for c in fr["creeps"] if c[1] == who) + sum(COUNT[cur[s][0]] for s in ss)
                if fr["gold"][who] is not None and cost <= fr["gold"][who] and units <= 30:
                    for s in ss:
                        started[s] = (t, cur[s][0])
    return out
