"""What the queen does on the turns she could take or upgrade a mine safely, and what the candidate rules would use.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/economy/safe.py OUT.txt

The play's 696 games (play.py), our seat, the state before each turn (econ_state.py rebuilds the sites; check.txt).
Definitions:
- calm: no enemy knight within 500 of our queen (the probe's k500 = 0); quiet: calm and no enemy knight within 800 and no
  enemy giant on the board;
- a mine site: a free site with gold whose centre an own tower's range covers, outside every enemy tower's range (the
  probe's covFreeGold); an upgrade: an own mine below its maximum rate with the same cover; d: the distance from the
  queen to the site's centre;
- the command (the probe's): "top-up H" a BUILD TOWER on the own tower she touches at H HP (the probe's touchHp); "to a
  tower" a BUILD TOWER of an own tower she does not touch (the hold, the idle tower); "new tower" a BUILD TOWER of a free
  site (walk or build); "mine" a BUILD MINE (walk, build or upgrade); "barracks" a BUILD BARRACKS-*; MOVE (the route's
  waypoints, the hold's spots, the kiting); WAIT;
- the knights' return after a calm turn: the turns until an enemy knight is within 500 of her again (the end of the game
  counts as never); an errand of E turns from a calm turn "meets a knight" when that return is under E.
"""
import importlib.util
import math
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("econ_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
E = C.E
mean, ci, quart = C.mean, C.ci, C.quart
PH = ((0, 30), (30, 60), (60, 100), (100, 150), (150, 250))


def extra(t, st, g):
    """Our mine sites and upgrades this turn: (d, maxm, gold) of each, sorted by d; and the enemy's towers' count."""
    us = g["us"]
    r = g["ts"][t] if t < len(g["ts"]) else None
    if r is None:
        return None
    qx, qy = float(r["qx"]), float(r["qy"])
    mine_t, foe_t = E.towers_of(st, us), E.towers_of(st, 1 - us)
    sites, ups = [], []
    for i in range(24):
        x, y = st["x"][i], st["y"][i]
        if st["typ"][i] == "F" and st["gold"][i] > 0:
            if E.covered(x, y, foe_t) or not E.covered(x, y, mine_t):
                continue
            sites.append((math.hypot(x - qx, y - qy), st["maxm"][i], st["gold"][i], i, E.cover_count(x, y, mine_t)))
        elif st["typ"][i] == "M" and st["own"][i] == us and st["rate"][i] < st["maxm"][i]:
            if E.covered(x, y, foe_t) or not E.covered(x, y, mine_t):
                continue
            ups.append((math.hypot(x - qx, y - qy), st["maxm"][i], st["gold"][i], i))
    sites.sort()
    ups.sort()
    # the gold left in our mines and the turns to the first exhaustion at the current rates
    left = [(st["gold"][i] / float(st["rate"][i])) for i in range(24) if st["typ"][i] == "M" and st["own"][i] == us and st["rate"][i] > 0]
    return {"sites": sites, "ups": ups, "dry": min(left) if left else None}


def kind(r):
    if r["cmd"] == "M":
        return "MOVE"
    if r["cmd"] == "W":
        return "WAIT"
    w = r["what"]
    touching = r["site"] == r["touch"]
    if w == "TOWER":
        if r["targetKind"] == "T":
            if touching:
                h = int(r["touchHp"])
                return "top-up <500" if h < 500 else "top-up 500-699" if h < 700 else "top-up 700-789" if h < 790 else "top-up 790+"
            return "to a tower"
        return "new tower"
    if w == "MINE":
        return "mine"
    return "barracks"


KINDS = ("top-up <500", "top-up 500-699", "top-up 700-789", "top-up 790+", "to a tower", "new tower", "mine", "barracks", "MOVE", "WAIT")


def knights_back(ts):
    """For each turn: the turns until an enemy knight is within 500 of her again (None: not before the end)."""
    n = len(ts)
    out = [None] * n
    nxt = None
    for t in range(n - 1, -1, -1):
        out[t] = (nxt - t) if nxt is not None else None
        if int(ts[t]["k500"]) > 0:
            nxt = t
    return out


def main():
    out = sys.argv[1]
    gs = C.games(extra)
    L = ["The queen's calm turns and the mines within her reach (docs/data/study-2026-11-19-after-v22/agents/economy/safe.py): the play's %d games." % len(gs)]

    # == 1. calm turns by phase and what she does on them
    L += ["", "== 1. our turns by phase: calm (no enemy knight within 500), with a mine site within reach, and the commands (a game; games that reach the phase's start)"]
    for a, b in PH:
        sub = [g for g in gs if len(g["ts"]) > a]
        cnt = Counter()
        cmd_calm_site = Counter()
        cmd_calm = Counter()
        for g in sub:
            for t in range(a, min(b, len(g["ts"]))):
                r = g["ts"][t]
                x = g["extra"][t]
                cnt["turns"] += 1
                if int(r["k500"]) > 0:
                    if int(r["k250"]) > 0:
                        cnt["threat"] += 1
                    else:
                        cnt["hold"] += 1
                    continue
                cnt["calm"] += 1
                k = kind(r)
                cmd_calm[k] += 1
                d = x["sites"][0][0] if x and x["sites"] else None
                if d is not None:
                    cnt["calm, a site"] += 1
                    if d < 400:
                        cnt["calm, a site within 400"] += 1
                        cmd_calm_site[k] += 1
                    elif d < 700:
                        cnt["calm, a site at 400-700"] += 1
                if x and x["ups"]:
                    cnt["calm, an upgrade"] += 1
        n = float(len(sub))
        L.append("  turns %d-%d (%d games): %.1f turns a game; threat %.1f, hold %.1f, calm %.1f; calm with a mine site %.1f (within 400 %.1f, at 400-700 %.1f); calm with an upgrade to make %.2f" % (
            a, b - 1, len(sub), cnt["turns"] / n, cnt["threat"] / n, cnt["hold"] / n, cnt["calm"] / n, cnt["calm, a site"] / n, cnt["calm, a site within 400"] / n,
            cnt["calm, a site at 400-700"] / n, cnt["calm, an upgrade"] / n))
        L.append("    calm turns' commands: %s" % "; ".join("%s %.1f" % (k, cmd_calm[k] / n) for k in KINDS if cmd_calm[k]))
        L.append("    calm turns with a mine site within 400: %s" % "; ".join("%s %.1f" % (k, cmd_calm_site[k] / n) for k in KINDS if cmd_calm_site[k]))

    # == 2. by class
    L += ["", "== 2. the same by class, turns 30-149: calm turns with a mine site within 400 and their commands (a game)"]
    for c in ("giant barracks", "booming", "neither"):
        sub = [g for g in gs if g["cls"] == c]
        cnt = Counter()
        for g in sub:
            for t in range(30, min(150, len(g["ts"]))):
                r = g["ts"][t]
                x = g["extra"][t]
                if int(r["k500"]) > 0 or not (x and x["sites"] and x["sites"][0][0] < 400):
                    continue
                cnt["n"] += 1
                cnt[kind(r)] += 1
        n = float(len(sub))
        L.append("  %-15s %3d games: %.1f turns a game; %s" % (c, len(sub), cnt["n"] / n, "; ".join("%s %.1f" % (k, cnt[k] / n) for k in KINDS if cnt[k])))

    # == 3. the knights' return after a calm turn
    L += ["", "== 3. after a calm turn, the turns until an enemy knight is within 500 of her again (calm turns with a mine site within 400; quartiles; share back within 10 / 20 / 30 turns)"]
    for a, b in PH:
        xs = []
        for g in gs:
            back = knights_back(g["ts"])
            for t in range(a, min(b, len(g["ts"]))):
                r = g["ts"][t]
                x = g["extra"][t]
                if int(r["k500"]) > 0 or not (x and x["sites"] and x["sites"][0][0] < 400):
                    continue
                xs.append(back[t])
        if xs:
            fin = [v for v in xs if v is not None]
            L.append("  turns %d-%d: %d calm turns; back in %s turns (never in %d); within 10 %.0f %%, 20 %.0f %%, 30 %.0f %%" % (
                a, b - 1, len(xs), quart(fin), len(xs) - len(fin), 100.0 * sum(1 for v in fin if v <= 10) / len(xs),
                100.0 * sum(1 for v in fin if v <= 20) / len(xs), 100.0 * sum(1 for v in fin if v <= 30) / len(xs)))

    # == 4. the mine sites: how many, how good
    L += ["", "== 4. the mine sites on calm turns (a mine site: covered, free, gold, outside the enemy towers): the nearest one's distance, its maximum rate and gold, the number within 400"]
    for a, b in PH:
        ds, mm, gg, n400, cov2 = [], [], [], [], []
        for g in gs:
            for t in range(a, min(b, len(g["ts"]))):
                r = g["ts"][t]
                x = g["extra"][t]
                if int(r["k500"]) > 0 or not x:
                    continue
                if x["sites"]:
                    ds.append(x["sites"][0][0])
                    mm.append(x["sites"][0][1])
                    gg.append(x["sites"][0][2])
                    cov2.append(x["sites"][0][4])
                n400.append(sum(1 for s in x["sites"] if s[0] < 400))
        L.append("  turns %d-%d: the nearest site at %s (a site exists on %d of %d calm turns); its maximum rate %.2f, gold %.0f, own towers covering it %.2f; sites within 400 %.2f" % (
            a, b - 1, quart(ds), len(ds), len(n400), mean(mm), mean(gg), mean(cov2), mean(n400)))

    # == 5. the replacement of an exhausted mine: the turns before the exhaustion
    L += ["", "== 5. our mines that ran dry: the 25 turns before, calm turns with a mine site within 400 and the commands; the next own mine's BUILD after it"]
    cnt = Counter()
    nexts, lead = [], []
    nrep = 0
    for g in gs:
        ms = sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])
        for k, m in enumerate(ms):
            if m["cause"] != "exhausted":
                continue
            te = m["end"]
            nrep += 1
            later = [r["t"] for r in ms if r["t"] > te - 25 and r is not m and r["t"] > m["t"]]
            nexts.append(min(later) - te if later else None)
            for t in range(max(0, te - 25), te):
                r = g["ts"][t]
                x = g["extra"][t]
                if int(r["k500"]) > 0:
                    cnt["knight"] += 1
                    continue
                cnt["calm"] += 1
                if x and x["sites"] and x["sites"][0][0] < 400:
                    cnt["calm, a site"] += 1
                    cnt[kind(r)] += 1
            lead.append(g["extra"][max(0, te - 25)]["dry"] if g["extra"][max(0, te - 25)] else None)
    n = float(nrep)
    fin = [v for v in nexts if v is not None]
    L.append("  %d mines ran dry; in the 25 turns before: a knight within 500 on %.1f, calm %.1f, calm with a mine site within 400 %.1f: %s" % (
        nrep, cnt["knight"] / n, cnt["calm"] / n, cnt["calm, a site"] / n, "; ".join("%s %.1f" % (k, cnt[k] / n) for k in KINDS if cnt[k])))
    L.append("  the next own mine's BUILD: %s turns after the exhaustion (negative: built in the 25 turns before it), none in %d" % (quart(fin), len(nexts) - len(fin)))

    # == 6. the dead top-ups and the reach of DEAD_MINE
    L += ["", "== 6. the top-ups of a tower at 700 HP or more on calm turns (a game), by the nearest mine site's distance (DEAD_MINE takes 400)"]
    for a, b in PH:
        sub = [g for g in gs if len(g["ts"]) > a]
        cnt = Counter()
        for g in sub:
            for t in range(a, min(b, len(g["ts"]))):
                r = g["ts"][t]
                x = g["extra"][t]
                k = kind(r)
                if int(r["k500"]) > 0 or k not in ("top-up 700-789", "top-up 790+"):
                    continue
                d = x["sites"][0][0] if x and x["sites"] else None
                cnt["n"] += 1
                cnt["none" if d is None else "<400" if d < 400 else "400-600" if d < 600 else "600-800" if d < 800 else "800+"] += 1
                if x and x["ups"]:
                    cnt["an upgrade"] += 1
        nn = float(len(sub))
        L.append("  turns %d-%d (%d games): %.1f a game; the nearest mine site within 400 %.2f, 400-600 %.2f, 600-800 %.2f, farther %.2f, none %.2f; an upgrade to make %.2f" % (
            a, b - 1, len(sub), cnt["n"] / nn, cnt["<400"] / nn, cnt["400-600"] / nn, cnt["600-800"] / nn, cnt["800+"] / nn, cnt["none"] / nn, cnt["an upgrade"] / nn))

    # == 7. the income below 3 (the ladder's mine phase) and where she is then
    L += ["", "== 7. the turns with our income below 3 (the ladder's mine phase after MINE_WAIT), turns 30-249: the commands and the knights near (a game)"]
    for c in ("all", "giant barracks", "booming", "neither"):
        sub = gs if c == "all" else [g for g in gs if g["cls"] == c]
        cnt = Counter()
        for g in sub:
            for t in range(30, len(g["ts"])):
                r = g["ts"][t]
                if int(r["income"]) >= 3:
                    continue
                cnt["n"] += 1
                cnt["knight within 500"] += int(int(r["k500"]) > 0)
                cnt[kind(r)] += 1
        nn = float(len(sub))
        L.append("  %-15s %.1f turns a game (a knight within 500 on %.1f): %s" % (c, cnt["n"] / nn, cnt["knight within 500"] / nn, "; ".join("%s %.1f" % (k, cnt[k] / nn) for k in KINDS if cnt[k])))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
