"""The mechanism measures and tripwires of the wave-lead experiment, from the study probe's local games.

Usage (from the repository root):
  python -B -I docs/data/exp-2026-11-15-wave-lead/mech.py OUT.txt LABEL=DIR [LABEL=DIR ...]

Each DIR holds turns.csv, events.csv, waves.csv and games.csv of `ArenaProbe local BOT OPP MAPS BASE STRIDE DIR`
(docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java); the rows of our bot are us=1. The first DIR is the control:
the other columns also give their difference from it, paired by game (the same map and seat), mean +- 1.96 SE.

Definitions (a game is one map and seat):
- first contact: the first turn with an enemy knight within 250 of our queen (k250 > 0); its towers: own towers standing
  on that turn (T);
- second tower: the turn of our second "built TOWER" event; its lead: the first contact's turn less that turn (positive:
  the tower stood first; games with no contact are left out of the lead classes);
- top-ups of the first tower: our BUILD TOWER commands on the touched own tower that is the first tower's site, before the
  second tower is built;
- HP to knights: kd summed over the phase; tower HP at turn 50 / 100: thpSum on that turn (0 when the game is over);
- first tower lost: a "lost TOWER" event on the first tower's site before the turn;
- gold mined by turn N: the income summed over the turns below N; trainings: our knight releases (waves.csv) below N;
- death: our final score is 0 or less.
"""
import csv
import math
import os
import sys
from collections import defaultdict


def fnum(v):
    try:
        return float(v)
    except ValueError:
        return 0.0


def load(d):
    games = {}
    with open(os.path.join(d, "games.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            games[r["gid"]] = r
    turns = defaultdict(list)
    with open(os.path.join(d, "turns.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["us"] == "1":
                turns[r["gid"]].append(r)
    events = defaultdict(list)
    with open(os.path.join(d, "events.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["us"] == "1":
                events[r["gid"]].append(r)
    waves = defaultdict(list)
    with open(os.path.join(d, "waves.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["us"] == "1":
                waves[r["gid"]].append(r)
    out = {}
    for gid, g in games.items():
        ts = sorted(turns[gid], key=lambda r: int(r["t"]))
        ev = sorted(events[gid], key=lambda r: int(r["t"]))
        m = {"key": (g["seed"], g["seat"]), "won": fnum(g["won"]) + 0.5 * fnum(g["draw"]), "death": 1.0 if fnum(g["score"]) <= 0 else 0.0,
             "turns": fnum(g["turns"])}
        fc = next((r for r in ts if fnum(r["k250"]) > 0), None)
        m["fc"] = int(fc["t"]) if fc else None
        m["fcT"] = fnum(fc["T"]) if fc else None
        built = [e for e in ev if e["event"] == "built" and e["kind"] == "TOWER"]
        m["t1"] = int(built[0]["t"]) if built else None
        m["t2"] = int(built[1]["t"]) if len(built) > 1 else None
        first = built[0]["site"] if built else None
        end2 = m["t2"] if m["t2"] is not None else 10 ** 9
        m["topups"] = sum(1 for r in ts if first is not None and int(r["t"]) < end2 and r["cmd"] == "B" and r["what"] == "TOWER"
                          and r["site"] == first and r["touch"] == first and r["touchKind"] == "T")
        for a, b in ((0, 50), (50, 100), (100, 250), (25, 50)):
            m["kd%d_%d" % (a, b)] = sum(fnum(r["kd"]) for r in ts if a <= int(r["t"]) < b)
        for t in (50, 100):
            row = next((r for r in ts if int(r["t"]) == t), None)
            m["thp%d" % t] = fnum(row["thpSum"]) if row else 0.0
            m["T%d" % t] = fnum(row["T"]) if row else 0.0
            m["lost1_%d" % t] = 1.0 if first is not None and any(e["event"] == "lost" and e["kind"] == "TOWER" and e["site"] == first
                                                              and int(e["t"]) < t for e in ev) else 0.0
        for n in (100, 150):
            m["gold%d" % n] = sum(fnum(r["income"]) for r in ts if int(r["t"]) < n)
            m["train%d" % n] = float(sum(1 for w in waves[gid] if w["type"] == "K" and int(w["t"]) < n))
        out[m["key"]] = m
    return out


def mci(xs):
    n = len(xs)
    if n == 0:
        return float("nan"), float("nan")
    mu = sum(xs) / n
    sd = math.sqrt(sum((x - mu) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    return mu, 1.96 * sd / math.sqrt(n)


MEASURES = [
    ("score (win 1, draw 1/2)", lambda m: m["won"]),
    ("our queen's deaths, share of games", lambda m: m["death"]),
    ("first contact with one own tower or none, share of games", lambda m: 1.0 if m["fc"] is not None and m["fcT"] <= 1 else 0.0),
    ("first contact, turn (games with one)", lambda m: m["fc"]),
    ("towers at the first contact", lambda m: m["fcT"]),
    ("second tower, turn", lambda m: m["t2"]),
    ("second tower's lead over the contact, turns", lambda m: None if m["fc"] is None or m["t2"] is None else m["fc"] - m["t2"]),
    ("lead 3+ turns, share", lambda m: None if m["fc"] is None or m["t2"] is None else float(m["fc"] - m["t2"] >= 3)),
    ("lead 1-2 turns, share", lambda m: None if m["fc"] is None or m["t2"] is None else float(1 <= m["fc"] - m["t2"] <= 2)),
    ("lead 0..-2 turns, share", lambda m: None if m["fc"] is None or m["t2"] is None else float(-2 <= m["fc"] - m["t2"] <= 0)),
    ("second tower 3+ turns late, share", lambda m: None if m["fc"] is None or m["t2"] is None else float(m["fc"] - m["t2"] <= -3)),
    ("top-ups of the first tower before the second", lambda m: float(m["topups"])),
    ("games with fewer than 6 such top-ups, share", lambda m: float(m["topups"] < 6)),
    ("HP to knights, turns 0-49", lambda m: m["kd0_50"]),
    ("HP to knights, turns 25-49", lambda m: m["kd25_50"]),
    ("HP to knights, turns 50-99", lambda m: m["kd50_100"]),
    ("HP to knights, turns 100-249", lambda m: m["kd100_250"]),
    ("summed own tower HP at turn 50", lambda m: m["thp50"]),
    ("summed own tower HP at turn 100", lambda m: m["thp100"]),
    ("own towers at turn 50", lambda m: m["T50"]),
    ("own towers at turn 100", lambda m: m["T100"]),
    ("first tower lost before turn 50, share", lambda m: m["lost1_50"]),
    ("first tower lost before turn 100, share", lambda m: m["lost1_100"]),
    ("gold mined by turn 100", lambda m: m["gold100"]),
    ("gold mined by turn 150", lambda m: m["gold150"]),
    ("knight trainings by turn 100", lambda m: m["train100"]),
    ("knight trainings by turn 150", lambda m: m["train150"]),
]


def main():
    out, specs = sys.argv[1], sys.argv[2:]
    data = [(s.split("=", 1)[0], load(s.split("=", 1)[1])) for s in specs]
    ctrl_label, ctrl = data[0]
    lines = ["Mechanism measures from the probe's local games; control %s (%d games)." % (ctrl_label, len(ctrl)),
             "Each cell: the mean; for the other bots also the paired difference from the control, +- 1.96 SE.", ""]
    for name, f in MEASURES:
        cells = []
        for label, d in data:
            vals = [f(m) for m in d.values()]
            vals = [v for v in vals if v is not None]
            mu, _ = mci(vals)
            cell = "%s %.3f" % (label, mu)
            if d is not ctrl:
                diffs = []
                for k, m in d.items():
                    c = ctrl.get(k)
                    if c is None:
                        continue
                    a, b = f(m), f(c)
                    if a is None or b is None:
                        continue
                    diffs.append(a - b)
                dm, dci = mci(diffs)
                cell += " (%+.3f +- %.3f, n %d)" % (dm, dci, len(diffs))
            cells.append(cell)
        lines.append("%-58s %s" % (name, " | ".join(cells)))
    # the class split: the control's first contact with one tower or none against two or more, the score by class
    lines.append("")
    lines.append("By the control's class (its first contact with <= 1 own tower / with >= 2 / none), paired by game:")
    for label, d in data[1:]:
        for cname, test in (("control met the wave with <= 1 tower", lambda c: c["fc"] is not None and c["fcT"] <= 1),
                            ("control met the wave with >= 2 towers", lambda c: c["fc"] is not None and c["fcT"] >= 2),
                            ("control had no contact", lambda c: c["fc"] is None)):
            keys = [k for k, c in ctrl.items() if test(c) and k in d]
            if not keys:
                continue
            ds, dk, dt = mci([d[k]["won"] - ctrl[k]["won"] for k in keys]), mci([d[k]["kd0_50"] - ctrl[k]["kd0_50"] for k in keys]), \
                mci([d[k]["topups"] - ctrl[k]["topups"] for k in keys])
            lines.append("  %s, %s (%d games): score %+.3f +- %.3f, HP to knights 0-49 %+.2f +- %.2f, top-ups %+.2f +- %.2f, control's score %.3f" % (
                label, cname, len(keys), ds[0], ds[1], dk[0], dk[1], dt[0], dt[1], sum(ctrl[k]["won"] for k in keys) / len(keys)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
