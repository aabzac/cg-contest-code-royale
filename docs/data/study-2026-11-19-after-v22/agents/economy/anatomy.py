"""Where our income goes flat: the play's 696 Gold games (v22's 270, v21's 243 and v20's 183 without a giant barracks),
the sites rebuilt turn by turn (econ_state.py, check.txt).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/economy/anatomy.py OUT.txt

Definitions (the state before a turn; a side is one game's seat; "ours" our seat, "theirs" the opponent's):
- inc: the own mines' summed rate; cap: their summed maximum rate; gap = cap - inc (the upgrades not made);
- gold in the mines: the gold left in the own mines; free gold on the half: the gold of the free sites nearer the own
  corner than the enemy's, outside the enemy towers' ranges; covered: the same inside an own tower's range (any half);
- a mine's record: built (the turn of the BUILD), its maximum rate and gold, the turn it first reached its maximum, its
  end (exhausted: its gold ran out; creep: an enemy unit tore it down; queen: the enemy queen did; at once: torn down on
  the turn it was built; rebuilt: replaced by an own building; end: standing at the game's end), the gold it paid, the
  gold left at its end;
- the valley after a mine's loss: from the loss, the turns until the income is back at its level before the loss (or
  the game ends), and the rate-turns missing in them (the summed shortfall);
- the classes: the inventory's (a giant barracks of theirs; else a booming opponent: four mines before turn 120; else
  neither).
Intervals: mean +- 1.96 SD / sqrt(n) over the sides.
"""
import importlib.util
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("econ_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
mean, ci, quart = C.mean, C.ci, C.quart

TURNS = (25, 50, 75, 100, 125, 150, 200)
CLASSES = ("giant barracks", "booming", "neither")


def at(g, p, key, t):
    xs = g["econ"][p][key]
    return xs[t] if t < len(xs) else None


def anatomy(L, name, gs, side):
    L.append("  %s, %d games (%s)" % (name, len(gs), side))
    for t in TURNS:
        sub = [g for g in gs if t < len(g["econ"][g[side]]["inc"])]
        if not sub:
            continue
        def m(k):
            return mean(at(g, g[side], k, t) for g in sub)
        L.append("    turn %3d (%3d games): mines %.2f, maximum %.2f, income %.2f, upgrades not made %.2f; gold in the mines %4.0f; free gold on the half %4.0f, of it covered %4.0f (%.2f sites)" % (
            t, len(sub), m("nM"), m("cap"), m("inc"), m("gap"), m("goldMines"), m("freeHalf"), m("freeCov"), m("nCovGold")))


def mine_order(L, name, gs, side, upto=5):
    L.append("  %s, %d sides (%s): the mines in the order they are built" % (name, len(gs), side))
    per = [sorted(g["econ"][g[side]]["mines"], key=lambda r: r["t"]) for g in gs]
    for k in range(upto):
        xs = [ms[k] for ms in per if len(ms) > k]
        if not xs:
            break
        causes = Counter(r["cause"] for r in xs)
        L.append("    mine %d: built by %3d sides on turn %s; maximum rate %.2f, gold %3.0f; at its maximum %s turns after the build (never in %d); "
                 "lived %s turns; paid %3.0f, left %3.0f; its end: %s" % (
                     k + 1, len(xs), quart(r["t"] for r in xs), mean(r["maxm"] for r in xs), mean(r["gold"] for r in xs),
                     quart(r["full"] - r["t"] for r in xs if r["full"] is not None), sum(1 for r in xs if r["full"] is None),
                     quart(r["end"] - r["t"] for r in xs), mean(r["paid"] for r in xs), mean(r["left"] for r in xs),
                     ", ".join("%s %d" % kv for kv in causes.most_common())))
    allm = [r for ms in per for r in ms]
    L.append("    mines a side %.2f; ended by: %s (a side); gold paid by the mines a side %.0f" % (
        len(allm) / float(len(gs)), ", ".join("%s %.2f" % (k, v / float(len(gs))) for k, v in Counter(r["cause"] for r in allm).most_common()),
        sum(r["paid"] for r in allm) / float(len(gs))))


def valleys(L, name, gs, side):
    """The income after an own mine's loss (exhausted or torn down)."""
    rows = defaultdict(list)
    for g in gs:
        inc = g["econ"][g[side]]["inc"]
        nT = len(inc)
        for r in g["econ"][g[side]]["mines"]:
            if r["cause"] not in ("exhausted", "creep", "queen"):
                continue
            te = r["end"]
            if te + 1 >= nT:
                continue
            before = inc[te]
            k, miss = te + 1, 0
            while k < nT and inc[k] < before:
                miss += before - inc[k]
                k += 1
            rows[r["cause"] if r["cause"] != "queen" else "creep"].append((te, k - te - 1 if k < nT else None, miss, k >= nT, r["rates"][-1] if r["rates"] else 0))
    for cause, xs in sorted(rows.items()):
        rec = [x for x in xs if not x[3]]
        L.append("    %s (%s): %d losses, on turn %s; the income back at its level %s turns later (%d of them never before the end); "
                 "rate-turns missing %.0f a loss (%.0f a side); the lost mine's last rate %.2f" % (
                     name, cause, len(xs), quart(x[0] for x in xs), quart(x[1] for x in rec), len(xs) - len(rec), mean(x[2] for x in xs),
                     sum(x[2] for x in xs) / float(len(gs)), mean(x[4] for x in xs)))


def unmined(L, name, gs, side):
    for t in (100, 150, None):
        sub = [g for g in gs if t is None or t < len(g["econ"][g[side]]["inc"])]
        if not sub:
            continue
        def v(g, k):
            xs = g["econ"][g[side]][k]
            return xs[-1] if t is None else xs[t]
        L.append("    %s at %s (%d sides): gold in the own mines %.0f; free gold on the half %.0f, covered %.0f (%.2f sites); mined so far %.0f; the "
                 "gap's rate-turns so far %.0f" % (
                     name, "the end" if t is None else "turn %d" % t, len(sub), mean(v(g, "goldMines") for g in sub), mean(v(g, "freeHalf") for g in sub),
                     mean(v(g, "freeCov") for g in sub), mean(v(g, "nCovGold") for g in sub),
                     mean(sum(g["econ"][g[side]]["mined"][:t] if t is not None else g["econ"][g[side]]["mined"]) for g in sub),
                     mean(sum(g["econ"][g[side]]["gap"][:t] if t is not None else g["econ"][g[side]]["gap"]) for g in sub)))


def gap_by_phase(L, name, gs, side):
    parts = []
    for a, b in ((0, 50), (50, 100), (100, 150), (150, 250)):
        xs = [sum(g["econ"][g[side]]["gap"][a:b]) for g in gs if len(g["econ"][g[side]]["gap"]) > a]
        mu, h = ci(xs)
        parts.append("%d-%d %.1f +- %.1f" % (a, b - 1, mu, h))
    L.append("    %s: the upgrades not made, rate-turns a side by phase: %s" % (name, "; ".join(parts)))


def mined_by_phase(L, name, gs, side):
    parts = []
    for a, b in ((0, 50), (50, 100), (100, 150), (150, 200), (200, 250)):
        xs = [sum(g["econ"][g[side]]["mined"][a:b]) for g in gs if len(g["econ"][g[side]]["mined"]) > b - 1]
        parts.append("%d-%d %.0f (%d)" % (a, b - 1, mean(xs), len(xs)))
    L.append("    %s: gold mined by phase (sides that reach the phase's end): %s" % (name, "; ".join(parts)))


def main():
    out = sys.argv[1]
    gs = C.games()
    L = ["Where our income goes flat (docs/data/study-2026-11-19-after-v22/agents/economy/anatomy.py): the play's %d games." % len(gs)]
    L += ["", "== 1. the income's parts by turn (the state before the turn; sides that reach it)"]
    anatomy(L, "ours, all games", gs, "us")
    anatomy(L, "theirs, all games", gs, "them")
    for c in CLASSES:
        sub = [g for g in gs if g["cls"] == c]
        anatomy(L, "ours, " + c, sub, "us")
        anatomy(L, "theirs, " + c, sub, "them")

    L += ["", "== 2. the mines in build order"]
    mine_order(L, "ours, all games", gs, "us", 6)
    mine_order(L, "theirs, all games", gs, "them", 6)
    for c in CLASSES:
        sub = [g for g in gs if g["cls"] == c]
        mine_order(L, "ours, " + c, sub, "us", 4)
        mine_order(L, "theirs, " + c, sub, "them", 5)

    L += ["", "== 3. the income after an own mine is lost"]
    valleys(L, "ours", gs, "us")
    valleys(L, "theirs", gs, "them")
    for c in CLASSES:
        sub = [g for g in gs if g["cls"] == c]
        valleys(L, "ours, " + c, sub, "us")

    L += ["", "== 4. the upgrades not made and the gold mined"]
    gap_by_phase(L, "ours", gs, "us")
    gap_by_phase(L, "theirs", gs, "them")
    mined_by_phase(L, "ours", gs, "us")
    mined_by_phase(L, "theirs", gs, "them")
    for c in CLASSES:
        sub = [g for g in gs if g["cls"] == c]
        mined_by_phase(L, "ours, " + c, sub, "us")
        mined_by_phase(L, "theirs, " + c, sub, "them")
    for res, f in (("won", lambda g: g["won"]), ("lost races", lambda g: g["race_lost"]), ("deaths", lambda g: g["death"])):
        sub = [g for g in gs if f(g)]
        mined_by_phase(L, "ours, " + res, sub, "us")

    L += ["", "== 5. the gold left: in the mines, on the half, under cover"]
    unmined(L, "ours", gs, "us")
    unmined(L, "theirs", gs, "them")
    for c in CLASSES:
        sub = [g for g in gs if g["cls"] == c]
        unmined(L, "ours, " + c, sub, "us")

    L += ["", "== 6. our third mine: when, at what income, under cover (the probe's built event), a knight near"]
    rows = []
    for g in gs:
        ms = sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])
        if len(ms) < 3:
            continue
        r = ms[2]
        ev = next((e for e in g["ev"] if e["event"] == "built" and e["kind"] == "MINE" and int(e["t"]) == r["t"] and int(e["site"]) == r["site"]), None)
        inc = g["econ"][g["us"]]["inc"][r["t"]]
        rows.append((g, r, ev, inc))
    L.append("  %d of %d games have a third mine; built on turn %s; the income at its build %s (3 or more in %d: not the ladder's mine phase); covered %d; "
             "an enemy knight within 500 of the queen %d; mines standing at its build: %s" % (
                 len(rows), len(gs), quart(r["t"] for _, r, _, _ in rows), quart(inc for _, _, _, inc in rows), sum(1 for _, _, _, inc in rows if inc >= 3),
                 sum(1 for _, _, ev, _ in rows if ev is not None and ev["covered"] == "1"), sum(1 for _, _, ev, _ in rows if ev is not None and int(ev["k500"]) > 0),
                 dict(Counter(g["econ"][g["us"]]["nM"][r["t"]] for g, r, _, _ in rows))))
    for c in CLASSES:
        sub = [x for x in rows if x[0]["cls"] == c]
        n = sum(1 for g in gs if g["cls"] == c)
        L.append("    %-15s %3d of %3d games, on turn %s" % (c, len(sub), n, quart(r["t"] for _, r, _, _ in sub)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
