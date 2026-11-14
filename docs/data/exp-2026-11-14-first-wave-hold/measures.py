"""The first-wave arms' mechanism beside v16's (2026-11-14), from the probe profiles of profile.sh: for each bot and
opponent the share of games won, the HP the queen loses to knights by turn 50 and on turns 50-199, her first contact (the
turn, the own towers standing then, the games met with one tower, the games met walking to a site), the first and the
second tower's turns, the top-ups of the first tower before the contact, the deaths by turn 50 and in all, the mines and
the income at turns 50 and 100, the towers at 100, the length, and the arm minus v16 on the same maps.

Usage (from the repository root): python -B -I docs/data/exp-2026-11-14-first-wave-hold/measures.py [--out <profiles dir>]
Output: stdout (measures.txt beside this file). The definitions are the first-wave study's (walks.py): a contact turn has
an enemy knight within 250 of our queen, the first contact is the first such turn before turn 50; "walking" at the
contact is a BUILD of a site she does not touch; "us" is the bot named first.
"""
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "study-2026-11-09-v13-gold"))
from probe_tables import by_game, read  # noqa: E402

OPP = ("v16", "rival1", "rival", "field")


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / float(len(xs)) if xs else float("nan")


def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else float("nan")


def measure(d):
    turns = read(os.path.join(d, "turns.csv"))
    events = read(os.path.join(d, "events.csv"))
    games = {r["gid"]: r for r in read(os.path.join(d, "games.csv"))}
    g = by_game(turns)
    ours = {gid: rows for (gid, us), rows in g.items() if us == 1}
    n = float(len(ours))
    m = {"games": int(n), "score": mean([games[gid]["won"] + 0.5 * games[gid]["draw"] for gid in ours if gid in games])}
    towers = {}
    for e in events:
        if e["us"] == 1 and e["event"] == "built" and e["kind"] == "TOWER":
            towers.setdefault(e["gid"], []).append(e["t"])
    c1t, c1T, one, walking, t1, t2, topups, kd50, kd50_199, died50, died = [], [], 0, 0, [], [], [], [], [], 0, 0
    for gid, rows in ours.items():
        first50 = [r for r in rows if r["t"] < 50]
        kd50.append(sum(r["kd"] for r in first50))
        kd50_199.append(sum(r["kd"] for r in rows if 50 <= r["t"] < 200))
        tw = sorted(towers.get(gid, []))
        t1.append(tw[0] if tw else None)
        t2.append(tw[1] if len(tw) > 1 else None)
        c1 = next((r for r in first50 if r["k250"] > 0), None)
        if c1 is not None:
            c1t.append(c1["t"]); c1T.append(c1["T"])
            one += c1["T"] <= 1
            walking += c1["cmd"] == "B" and c1["touch"] != c1["site"]
            if tw:
                topups.append(sum(1 for r in rows if tw[0] < r["t"] < c1["t"] and r["cmd"] == "B" and r["what"] == "TOWER" and r["touch"] == r["site"] and r["touchKind"] == "T"))
        last50 = first50[-1] if first50 else None
        died50 += last50 is not None and last50["hpAfter"] <= 0 and len(rows) < 50
        died += rows[-1]["hpAfter"] <= 0
    m["kd50"], m["kd50_199"] = mean(kd50), mean(kd50_199)
    m["contacts"] = 100.0 * len(c1t) / n
    m["c1"], m["c1T"], m["one"], m["walking"] = med(c1t), mean(c1T), 100.0 * one / n, 100.0 * walking / n
    m["t1"], m["t2"], m["t2None"] = med(t1), med(t2), 100.0 * sum(1 for x in t2 if x is None) / n
    m["topups"] = mean(topups)
    m["died50"], m["died"] = 100.0 * died50 / n, 100.0 * died / n
    rows = [r for v in ours.values() for r in v]
    for t in (50, 100):
        a = [r for r in rows if r["t"] == t]
        m["mines%d" % t], m["income%d" % t], m["towers%d" % t] = mean([r["M"] for r in a]), mean([r["income"] for r in a]), mean([r["T"] for r in a])
    m["length"] = mean([float(len(v)) for v in ours.values()])
    return m


def main(argv):
    out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join("replays", "bench", "exp-2026-11-14-first-wave-hold", "profiles")
    names = ["v16"] + sorted({d.rsplit("-", 1)[0] for d in os.listdir(out) if os.path.isdir(os.path.join(out, d)) and not d.startswith("v16-")})
    f1 = lambda x: "%.1f" % x
    f2 = lambda x: "%.2f" % x
    for opp in OPP:
        if not any(os.path.exists(os.path.join(out, "%s-%s" % (name, opp), "games.csv")) for name in names):
            continue
        print("## against %s (200 maps 1 + 397 k, both seats; 'us' is the bot in the row)" % opp)
        print("| bot | won | HP to knights by t50 | turns 50-199 | games with a contact by t50 | 1st contact (median turn) | towers then | met with one tower or none | met walking to a site | 1st tower (median turn) | 2nd tower (never) | top-ups of the 1st tower before the contact | deaths by t50 | deaths | mines t50 / t100 | income t50 / t100 | towers t50 / t100 | length |")
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        base = None
        for name in names:
            d = os.path.join(out, "%s-%s" % (name, opp))
            if not os.path.exists(os.path.join(d, "games.csv")):
                continue
            m = measure(d)
            if name == "v16":
                base = m
            label = "v16" if name == "v16" else "current?" + re.sub(r"(\d)_", r"\1,", re.sub(r"-(\d+)(?=_|$)", r"=\1", name))
            print("| %s | %.1f %% | %s | %s | %.0f %% | %s | %s | %.0f %% | %.0f %% | %s | %s (%.0f %%) | %s | %.1f %% | %.1f %% | %s / %s | %s / %s | %s / %s | %.0f |" % (
                label, 100 * m["score"], f1(m["kd50"]), f1(m["kd50_199"]), m["contacts"], f1(m["c1"]), f2(m["c1T"]), m["one"], m["walking"],
                f1(m["t1"]), f1(m["t2"]), m["t2None"], f1(m["topups"]), m["died50"], m["died"],
                f2(m["mines50"]), f2(m["mines100"]), f2(m["income50"]), f2(m["income100"]), f2(m["towers50"]), f2(m["towers100"]), m["length"]))
            if base is not None and name != "v16":
                print("| ... minus v16 | %+.1f | %+.1f | %+.1f | %+.0f | %+.1f | %+.2f | %+.0f | %+.0f | %+.1f | %+.1f | %+.1f | %+.1f | %+.1f | %+.2f / %+.2f | %+.2f / %+.2f | %+.2f / %+.2f | %+.0f |" % (
                    100 * (m["score"] - base["score"]), m["kd50"] - base["kd50"], m["kd50_199"] - base["kd50_199"], m["contacts"] - base["contacts"],
                    m["c1"] - base["c1"], m["c1T"] - base["c1T"], m["one"] - base["one"], m["walking"] - base["walking"], m["t1"] - base["t1"], m["t2"] - base["t2"],
                    m["topups"] - base["topups"], m["died50"] - base["died50"], m["died"] - base["died"],
                    m["mines50"] - base["mines50"], m["mines100"] - base["mines100"], m["income50"] - base["income50"], m["income100"] - base["income100"],
                    m["towers50"] - base["towers50"], m["towers100"] - base["towers100"], m["length"] - base["length"]))
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
