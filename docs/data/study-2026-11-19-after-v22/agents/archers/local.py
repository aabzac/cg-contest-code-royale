"""Question 4: which local opponent trains its giants as the Gold players did against v22's archers? The giant users'
fingerprint in the study probe's rows, the same definitions for the arena and the local games.

Usage (from the worktree's root): python -B -I docs/data/study-2026-11-19-after-v22/agents/archers/local.py OUT.txt

The arena: the play's games and v22's with an enemy giant barracks (tracks.sets(): the probe rows of v20, v21, v22). The
local probes (ArenaProbe local, both seats, our bot first): replays/bench/exp-2026-11-18-archers/probe/<arm>-vs-<opp>-5
(200 maps 5 + 397 k) and replays/bench/study-2026-11-18-after-v21/probe/<label> (100 maps 1 + 397 k); the opponents' specs
are those of mech.sh and probe.sh (gboom = rival1?TOWERS=2,INCOME=15,GIANT_TURN=50 with R0's GIANTS_MAX=2; gboom4 the same
with GIANTS_MAX=4; g3 GIANTS_MAX=3; g2 TOWERS=3; g4 INCOME=10; g5 TOWERS=3,GIANTS_MAX=3,MINES=4).
From the rows alone (our rows us=1: eGiants, the enemy giants on the board before the turn; the opponent's wave rows of
type G: its giant trainings):
- a giant's life: the frames it is counted, the giants matched first in, first out (born when the count rises, gone when
  it falls);
- for a later training (k >= 2): a giant alive (the count on that turn above 0); the gap after the death (the turns
  since the count last fell to 0, when it is 0); the interval from the previous training; its pair with the previous
  giant's life (the slope of the interval on that life: 1 means a giant trained when the last one is gone, whatever it
  costs; 0 means a giant trained on a clock or as the gold comes);
- the rest as the experiment's oppprofile.py (towers lost to giants: our "lost TOWER" events with the cause giant).
"""
import csv
import importlib.util
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))

LOCAL = [
    ("v21 vs gboom (200 maps)", "replays/bench/exp-2026-11-18-archers/probe/v21-vs-gboom-5"),
    ("v22's arm V vs gboom", "replays/bench/exp-2026-11-18-archers/probe/ARCHERS-1_ARCHER_HOLD-1_ARCHER_HOLD_TURNS-40-vs-gboom-5"),
    ("v21 vs gboom4 (200 maps)", "replays/bench/exp-2026-11-18-archers/probe/v21-vs-gboom4-5"),
    ("v22's arm V vs gboom4", "replays/bench/exp-2026-11-18-archers/probe/ARCHERS-1_ARCHER_HOLD-1_ARCHER_HOLD_TURNS-40-vs-gboom4-5"),
    ("v21 vs g3 = gboom, GIANTS_MAX=3 (100 maps)", "replays/bench/study-2026-11-18-after-v21/probe/v21-g3"),
    ("v21 vs g4 = gboom, INCOME=10", "replays/bench/study-2026-11-18-after-v21/probe/v21-g4"),
    ("v21 vs g5 = TOWERS=3,GIANTS_MAX=3,MINES=4", "replays/bench/study-2026-11-18-after-v21/probe/v21-g5"),
    ("v21 vs rival1 (R1; 100 maps)", "replays/bench/study-2026-11-18-after-v21/probe/v21-rival1"),
]


def fnum(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0.0


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / float(len(xs)) if xs else float("nan")


def q(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return "-"
    return "%g/%g/%g" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])


def load_local(d):
    games = {}
    with open(os.path.join(d, "games.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            games[r["gid"]] = r
    st = {}
    for name in ("turns", "events", "waves"):
        st[name] = defaultdict(list)
        with open(os.path.join(d, name + ".csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                st[name][(r["gid"], r["us"])].append(r)
    out = []
    for gid, g in games.items():
        ts = sorted(st["turns"][(gid, "1")], key=lambda r: int(r["t"]))
        op = sorted(st["turns"][(gid, "0")], key=lambda r: int(r["t"]))
        ev, oev = st["events"][(gid, "1")], st["events"][(gid, "0")]
        wv, owv = st["waves"][(gid, "1")], st["waves"][(gid, "0")]
        m = {"won": fnum(g["won"]) + 0.5 * fnum(g["draw"]), "death": 1.0 if fnum(g["score"]) <= 0 else 0.0, "kill": 1.0 if fnum(g["oppScore"]) <= 0 else 0.0,
             "ts": ts, "op": op, "ev": ev, "wv": wv, "owv": owv, "oev": oev}
        out.append(m)
    return out


def enrich(m):
    ts, op, ev, wv, owv, oev = m["ts"], m["op"], m["ev"], m["wv"], m["owv"], m["oev"]
    m["grel"] = sorted(int(w["t"]) for w in owv if w["type"] == "G" for _ in range(int(w["barracks"])))
    m["gbar"] = min((int(e["t"]) for e in oev if e["event"] == "built" and e["kind"] == "BARRACKS-G"), default=None)
    m["ntl"] = float(sum(1 for e in ev if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant"))
    m["rel"] = float(sum(int(w["barracks"]) for w in wv if w["type"] == "K"))
    m["orel"] = float(sum(int(w["barracks"]) for w in owv if w["type"] == "K"))
    m["nar"] = float(sum(1 for w in wv if w["type"] == "A"))
    m["arel1"] = min((int(w["t"]) for w in wv if w["type"] == "A"), default=None)
    m["oinc100"] = fnum(op[100]["income"]) if len(op) > 100 else None
    m["oinc75"] = fnum(op[75]["income"]) if len(op) > 75 else None
    m["oM100"] = fnum(op[100]["M"]) if len(op) > 100 else None
    m["n"] = len(ts)
    m["rel50_100"] = float(sum(int(w["barracks"]) for w in wv if w["type"] == "K" and 50 <= int(w["t"]) < 100))
    # giants' lives from the counts (FIFO)
    cnt = [int(fnum(r["eGiants"])) for r in ts]
    alive, lives, deaths = [], [], []
    prev = 0
    for t, c in enumerate(cnt):
        if c > prev:
            for _ in range(c - prev):
                alive.append(t)
        elif c < prev:
            for _ in range(prev - c):
                b = alive.pop(0)
                lives.append((b, t - b))
                deaths.append(t)
        prev = c
    m["lives"] = [x[1] for x in lives]
    m["lives_born"] = lives
    rows = []
    for k, s in enumerate(m["grel"]):
        if k == 0:
            continue
        c = cnt[s] if s < len(cnt) else None
        last0 = None
        if c == 0:
            d = [t for t in deaths if t <= s]
            last0 = s - d[-1] if d else None
        # the previous giant's life: the giant born near the previous training + 10
        pb = m["grel"][k - 1] + 10
        pl = next((L for (b, L) in lives if abs(b - pb) <= 1), None)
        rows.append({"alive": c, "gap": last0, "interval": s - m["grel"][k - 1], "prev_life": pl})
    m["re"] = rows
    return m


def line(name, gs):
    gg = [g for g in gs if g["grel"]]
    if not gg:
        return "  %-46s no giant games" % name
    re = [r for g in gg for r in g["re"]]
    lives = [L for g in gg for L in g["lives"]]
    pts = [(r["prev_life"], r["interval"]) for r in re if r["prev_life"] is not None]
    slope = float("nan")
    if len(pts) > 3:
        mx, my = mean(p[0] for p in pts), mean(p[1] for p in pts)
        sxx = sum((p[0] - mx) ** 2 for p in pts)
        sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
        slope = sxy / sxx if sxx else float("nan")
        icpt = my - slope * mx
    else:
        icpt = float("nan")
    ng = [len(g["grel"]) for g in gg]
    leads = [g["grel"][0] - g["gbar"] - 1 for g in gg if g["gbar"] is not None]
    a1 = [g["arel1"] - g["grel"][0] for g in gg if g.get("arel1") is not None]
    s = ("  %-46s %4d games, giants in %3.0f %%; %.2f a giant game (3 or more %3.0f %%); the barracks %s, the first giant %s; the lead (sighting to the first "
         "training) %s, 5 turns or less in %3.0f %%; life %s (mean %.1f); "
         "the interval %s; a giant alive at a later training %3.0f %%; gap after the death %s; interval = %.0f + %.2f x the previous life (%d pairs)\n"
         "  %-46s won %.3f (giant games %.3f), deaths %4.1f %% (giant games %4.1f %%), kills %4.1f %%; towers lost to giants %.2f a giant game, %.2f a giant; "
         "our knight releases %.1f (turns 50-99 %.2f), archer releases %.2f (the first %s turns after the first giant's training, within 5 in %s); theirs %.1f; "
         "their income at 75 %.1f, at 100 %.1f; their mines at 100 %.2f" % (
             name, len(gs), 100.0 * len(gg) / len(gs), mean(ng), 100.0 * sum(1 for v in ng if v >= 3) / len(gg), q(g["gbar"] for g in gg), q(g["grel"][0] for g in gg),
             q(leads), 100.0 * sum(1 for v in leads if v <= 5) / max(1, len(leads)),
             q(lives), mean(lives), q(r["interval"] for r in re), 100 * mean(1.0 if r["alive"] else 0.0 for r in re), q(r["gap"] for r in re), icpt, slope, len(pts),
             "", mean(g["won"] for g in gs), mean(g["won"] for g in gg), 100 * mean(g["death"] for g in gs), 100 * mean(g["death"] for g in gg),
             100 * mean(g["kill"] for g in gs), mean(g["ntl"] for g in gg), sum(g["ntl"] for g in gg) / max(1, sum(ng)),
             mean(g["rel"] for g in gg), mean(g["rel50_100"] for g in gg), mean(g["nar"] for g in gg), q(a1),
             ("%.0f %%" % (100.0 * sum(1 for v in a1 if v <= 5) / len(a1))) if a1 else "-", mean(g["orel"] for g in gg),
             mean(g["oinc75"] for g in gg), mean(g["oinc100"] for g in gg), mean(g["oM100"] for g in gg)))
    return s


def main():
    out = sys.argv[1]
    _s = importlib.util.spec_from_file_location("archers_tracks", os.path.join(HERE, "tracks.py"))
    T = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(T)
    v20, v21, v22, v22gb, playgb, play = T.sets()
    L = ["Question 4: the giant users' fingerprint, the arena beside the local opponents (docs/data/study-2026-11-19-after-v22/agents/archers/local.py).",
         "Arena games from the probe rows of the games with an enemy giant barracks; local games: every game of the probe (both seats).", ""]
    arena = []
    for name, gs in (("Gold, the play (giant barracks games)", playgb), ("Gold, v22 (giant barracks games)", v22gb)):
        ms = []
        for g in gs:
            m = {"won": g["won"], "death": g["death"], "kill": g["kill"], "ts": g["ts"], "op": g["op"], "ev": g["ev"], "wv": g["wv"],
                 "owv": [], "oev": []}
            # the opponent's wave rows and events are not in the game dict: the giant trainings are (grel)
            m = enrich_arena(m, g)
            ms.append(m)
        arena.append((name, ms))
        L.append(line(name, ms))
    L.append("")
    for name, d in LOCAL:
        if not os.path.exists(os.path.join(d, "games.csv")):
            L.append("  %-46s (missing: %s)" % (name, d))
            continue
        ms = [enrich(m) for m in load_local(d)]
        L.append(line(name, ms))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


def enrich_arena(m, g):
    """The arena game's rows in the local loader's shape: the opponent's giant trainings from g["grel"], the giant
    barracks from g["gbar"] (both from the probe's opponent rows)."""
    m["owv"] = [{"type": "G", "t": str(t), "barracks": "1"} for t in g["grel"]] + [{"type": "K", "t": "0", "barracks": "1"}] * int(g["orel"])
    m["oev"] = [{"event": "built", "kind": "BARRACKS-G", "t": str(g["gbar"])}] if g["gbar"] is not None else []
    return enrich(m)


if __name__ == "__main__":
    main()
