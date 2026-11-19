"""The last 50 turns of the play's Gold races (class neither): who is within reach, what the enemy's defence looks like
then, what our late knights do by the barracks' distance and the enemy towers, what the comebacks had, and what a
concentrated wave does against a full tower line (the opponents' double releases against ours).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/close-races/late.py OUT.txt

Definitions: timeline.py's (the class neither, a race, the margin m(t), the deficit d(t) by seat). And:
- the enemy queen's cover: her own towers whose range covers her (the opponent's turn rows, towersCov); her depth from
  home: her distance from her own corner (player 0's corner is (0, 0)).
- our knight barracks on a turn: our "built BARRACKS-K" events less our "lost BARRACKS-K" events before the turn (the
  site's x, y from the event); the nearest one's distance to the enemy queen on that turn.
- a release's damage: the probe's (the enemy queen's HP to the owner's knights in the 35 turns after the training
  starts, on turns with the owner's knights within 250 of her; windows overlap); its distance: from the nearest
  releasing barracks to the enemy queen at the start; enemy towers: those standing then.
- a double release: two or more barracks of one side starting knights on the same turn (the probe's barracks column).
Intervals: mean +- 1.96 SD / sqrt(n) over games or releases (releases of one game are not independent; read them as
descriptive).
"""
import csv
import importlib.util
import math
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("close_races_timeline", os.path.join(HERE, "timeline.py"))
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
P, A = T.P, T.A
f = A.fnum
mean, ci = T.mean, T.ci
PROBES = {"v22": "replays/study/gold-v22-2026-11-19/probe-v22", "v21": "replays/study/gold-v21-2026-11-18/probe-v21",
          "v20": "replays/study/gold-v20-2026-11-17/probe-v20"}


def their_waves():
    out = defaultdict(list)
    for ver, path in PROBES.items():
        with open(os.path.join(path, "waves.csv"), newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["us"] == "0":
                    out[int(r["gid"])].append(r)
    return out


def barracks_at(g):
    """turn -> list of (x, y) of our knight barracks standing before the turn."""
    ev = sorted(g["ev"], key=lambda e: int(e["t"]))
    cur = {}
    out = []
    k = 0
    for t in range(len(g["ts"])):
        while k < len(ev) and int(ev[k]["t"]) < t:
            e = ev[k]
            if e["kind"] == "BARRACKS-K":
                if e["event"] == "built":
                    cur[e["site"]] = (f(e["x"]), f(e["y"]))
                elif e["event"] == "lost":
                    cur.pop(e["site"], None)
            k += 1
        out.append(list(cur.values()))
    return out


def home_dist(r):
    seat = int(r["seat"])
    hx, hy = (0.0, 0.0) if seat == 0 else (1920.0, 1000.0)
    return math.hypot(f(r["qx"]) - hx, f(r["qy"]) - hy)


def bar_dist(g, bars, t):
    q = g["op"][t]
    ds = [math.hypot(x - f(q["qx"]), y - f(q["qy"])) for x, y in bars[t]]
    return min(ds) if ds else None


def late_line(name, gs):
    if not gs:
        return "  %-34s no games" % name
    cov = Counter()
    n = 0
    for g in gs:
        for q in g["op"][200:250]:
            cov[min(3, int(f(q["towersCov"])))] += 1
            n += 1
    return ("  %-34s %3d: their towers at 200 %.2f (HP %.0f), ours %.2f; her own towers covering her on turns 200-249: 0 %.0f %%, 1 %.0f %%, 2 %.0f %%, 3+ %.0f %%; "
            "her distance from home %.0f; our nearest knight barracks from her %.0f; our releases 200-249 %.2f, their damage %.2f HP a game (%.2f a release); "
            "theirs %.2f; we took %.2f, they took %.2f; our gold at 200 %.0f, income %.1f" % (
                name, len(gs), mean(f(g["op"][200]["T"]) for g in gs), mean(f(g["op"][200]["thpSum"]) for g in gs), mean(f(g["ts"][200]["T"]) for g in gs),
                100.0 * cov[0] / n, 100.0 * cov[1] / n, 100.0 * cov[2] / n, 100.0 * cov[3] / n,
                mean(mean(home_dist(q) for q in g["op"][200:250]) for g in gs), mean(mean(bar_dist(g, g["bars"], t) for t in range(200, 250)) for g in gs),
                mean(g["rel200_250"] for g in gs), mean(sum(f(w["damage"]) for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 200) for g in gs),
                mean(f(w["damage"]) for g in gs for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 200),
                mean(g["orel200_250"] for g in gs), mean(g["loss"][5] for g in gs), mean(g["oloss"][5] for g in gs),
                mean(f(g["ts"][200]["gold"]) for g in gs), mean(f(g["ts"][200]["income"]) for g in gs)))


def main():
    out = sys.argv[1]
    p = P.play()
    nei = [T.enrich(g) for g in p if T.neither(g)]
    races = [g for g in nei if g["race"]]
    for g in races:
        g["bars"] = barracks_at(g)
    lost = [g for g in races if not g["won"]]
    won = [g for g in races if g["won"]]
    L = ["The last 50 turns of the play's Gold races, class neither (docs/data/study-2026-11-19-after-v22/agents/close-races/late.py): %d races, %d won, %d lost." % (
        len(races), len(won), len(lost))]

    L += ["", "== 1. the state on turns 200-249 by the deficit after turn 199 (the result in brackets)"]
    for name, sel in (("behind 1-2, lost", lambda g: 1 <= g["d"][199] <= 2 and not g["won"]), ("behind 1-2, won", lambda g: 1 <= g["d"][199] <= 2 and g["won"]),
                      ("behind 3-5, lost", lambda g: 3 <= g["d"][199] <= 5 and not g["won"]), ("behind 3-5, won", lambda g: 3 <= g["d"][199] <= 5 and g["won"]),
                      ("behind 6-10, lost", lambda g: 6 <= g["d"][199] <= 10 and not g["won"]), ("behind 6-10, won", lambda g: 6 <= g["d"][199] <= 10 and g["won"]),
                      ("behind 11+ (all lost)", lambda g: g["d"][199] >= 11), ("level or ahead, won", lambda g: g["d"][199] == 0 and g["won"]),
                      ("level or ahead, lost", lambda g: g["d"][199] == 0 and not g["won"])):
        L.append(late_line(name, [g for g in races if sel(g)]))

    L += ["", "== 2. the comebacks (won races behind after turn 199) and the leads lost after it, one line a game"]
    for g in [g for g in races if g["won"] and g["d"][199] > 0] + [g for g in races if not g["won"] and g["d"][199] == 0]:
        ev = [(int(r["t"]), int(f(r["hp"]) - f(r["hpAfter"])), int(f(q["hp"]) - f(q["hpAfter"]))) for r, q in zip(g["ts"][200:], g["op"][200:])
              if f(r["hp"]) != f(r["hpAfter"]) or f(q["hp"]) != f(q["hpAfter"])]
        L.append("  %d %-14s %s seat %d %s: m199 %+d, m249 %+d; their towers at 200 %d, her cover on turns 200-249 %.1f; our releases from 175 at %s (damage %s; distance %s); "
                 "HP changes after 199 (turn, ours, theirs): %s" % (
                     g["gid"], g["opp"] or "(boss)", g["ver"], g["seat"], "won " if g["won"] else "lost", g["m"][199], g["m"][249], f(g["op"][200]["T"]),
                     mean(f(q["towersCov"]) for q in g["op"][200:250]), [int(w["t"]) for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 175],
                     [int(f(w["damage"])) for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 175], [int(f(w["dist"])) for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 175],
                     ev[:14]))

    L += ["", "== 3. our knight releases from turn 150 on (class neither, all races and the lost ones): HP a release by the barracks' distance to the enemy queen and the enemy towers"]
    for name, gs in (("all races", races), ("lost races", lost)):
        tab = defaultdict(list)
        for g in gs:
            for w in g["wv"]:
                if w["type"] != "K" or int(w["t"]) < 150:
                    continue
                Tn, d = int(w["enemyTowers"]), f(w["dist"])
                tab[("0-3" if Tn <= 3 else "4-5" if Tn <= 5 else "6+", "<700" if d < 700 else "700-899" if d < 900 else "900-1199" if d < 1200 else "1200+")].append(f(w["damage"]))
        for tb in ("0-3", "4-5", "6+"):
            L.append("  %-10s enemy towers %-4s %s" % (name, tb, "; ".join("from %s: %d, %.2f +- %.2f" % ((db, len(tab[(tb, db)])) + ci(tab[(tb, db)]))
                                                                           for db in ("<700", "700-899", "900-1199", "1200+") if len(tab[(tb, db)]) >= 5)))
    dl = [f(w["dist"]) for g in lost for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 200]
    L.append("  our releases on turns 200-249 in the lost races: %d, their distance: below 700 %d, 700-899 %d, 900-1199 %d, 1200+ %d; mean %.0f" % (
        len(dl), sum(1 for d in dl if d < 700), sum(1 for d in dl if 700 <= d < 900), sum(1 for d in dl if 900 <= d < 1200), sum(1 for d in dl if d >= 1200), mean(dl)))

    L += ["", "== 4. a concentrated wave against a full tower line: the opponents' knight releases against our towers, all of the play's games, by the barracks releasing together"]
    ow = their_waves()
    tab = defaultdict(list)
    for g in p:
        for w in ow.get(g["gid"], []):
            if w["type"] != "K":
                continue
            Tn, b = int(w["enemyTowers"]), min(3, int(w["barracks"]))
            tab[("0-3" if Tn <= 3 else "4-5" if Tn <= 5 else "6+", b)].append(f(w["damage"]))
    for tb in ("0-3", "4-5", "6+"):
        L.append("  our towers %-4s %s" % (tb, "; ".join("%d barracks: %d releases, %.2f +- %.2f HP a release (%.2f a barracks)" % (
            (b, len(tab[(tb, b)])) + ci(tab[(tb, b)]) + (mean(tab[(tb, b)]) / b,)) for b in (1, 2, 3) if len(tab[(tb, b)]) >= 5)))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
