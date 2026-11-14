"""The DEAD_MINE arms' mechanism beside v15's (2026-11-14), from the probe profiles of profile.sh: for each bot and opponent
the share of games won, the queen's dead turns (top-ups of a tower at 700 or more), her mine upgrades and the mines she
builds, the income at turns 100 and 150, the HP she loses to knights by 50 turns, the contact episodes begun on a walk and
at an own tower with their HP, her deaths, the towers at 100 and 200, and the arm minus v15 on the same maps where it
matters (the dead turns, the upgrades, the mines, the income, the HP on turns 50-199, the deaths, the walking-caught HP).

Usage (from the repository root): python -B -I docs/data/exp-2026-11-14-dead-turns/measures.py [--out <profiles dir>]
Output: stdout (measures.txt beside this file). The definitions are the v13 study's (local_vs_arena.py): a contact turn
has an enemy knight within 250 of our queen; an episode begins on a contact turn after a turn without one, and is "on a
walk" when the turn before it was a BUILD of a site she did not touch or a MOVE, "at a tower" when it was a top-up of the
tower she touched; "us" is the bot named first.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "study-2026-11-09-v13-gold"))
from probe_tables import by_game, read  # noqa: E402
from v13_gold import mean  # noqa: E402

OPP = ("v15", "rival1", "rival", "field")
PHASES = (0, 50, 100, 150, 200)


def full_topup(r):
    return r["cmd"] == "B" and r["what"] == "TOWER" and r["touch"] == r["site"] and r["touchKind"] == "T" and r["touchHp"] >= 700


def upgrade(r):
    return r["cmd"] == "B" and r["what"] == "MINE" and r["touch"] == r["site"] and r["touchKind"] == "M"


def walking(r):
    return r["cmd"] == "M" or r["cmd"] == "B" and r["touch"] != r["site"]


def at_tower(r):
    return r["cmd"] == "B" and r["what"] == "TOWER" and r["touch"] == r["site"] and r["touchKind"] == "T"


def measure(d):
    turns = read(os.path.join(d, "turns.csv"))
    events = read(os.path.join(d, "events.csv"))
    games = {r["gid"]: r for r in read(os.path.join(d, "games.csv"))}
    g = by_game(turns)
    ours = {gid: rows for (gid, us), rows in g.items() if us == 1}
    n = float(len(ours))
    rows = [r for v in ours.values() for r in v]
    m = {"games": int(n), "score": mean([games[gid]["won"] + 0.5 * games[gid]["draw"] for gid in ours if gid in games])}
    m["full"] = sum(1 for r in rows if full_topup(r)) / n
    m["upgrades"] = sum(1 for r in rows if upgrade(r)) / n
    m["mines"] = sum(1 for e in events if e["us"] == 1 and e["event"] == "built" and e["kind"] == "MINE") / n
    m["minesLost"] = sum(1 for e in events if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "MINE") / n
    for t in (50, 100, 150, 200):
        m["income%d" % t] = mean([r["income"] for r in rows if r["t"] == t])
    m["hp"] = [sum(r["kd"] for r in rows if a <= r["t"] < a + 50) / n for a in PHASES]
    m["deaths"] = 100.0 * sum(1 for v in ours.values() if v[-1]["hpAfter"] <= 0) / n
    m["contact"] = sum(1 for r in rows if r["k250"] > 0) / n
    walk_ep = walk_hp = tower_ep = tower_hp = other_ep = other_hp = 0.0
    for v in ours.values():
        prev = None
        for i, r in enumerate(v):
            if r["t"] >= 50 and r["k250"] > 0 and (prev is None or prev["k250"] == 0):
                # the episode's HP: the contact turns that follow until a turn without a knight within 250
                hp = 0
                for q in v[i:]:
                    if q["k250"] == 0:
                        break
                    hp += q["kd"]
                if prev is not None and walking(prev):
                    walk_ep += 1; walk_hp += hp
                elif prev is not None and at_tower(prev):
                    tower_ep += 1; tower_hp += hp
                else:
                    other_ep += 1; other_hp += hp
            prev = r
    m["walkEp"], m["walkHp"], m["towerEp"], m["towerHp"], m["otherEp"], m["otherHp"] = walk_ep / n, walk_hp / n, tower_ep / n, tower_hp / n, other_ep / n, other_hp / n
    for t in (100, 200):
        a = [r for r in rows if r["t"] == t]
        m["towers%d" % t] = (mean([r["T"] for r in a]), sum(r["thpSum"] for r in a) / max(1, sum(r["T"] for r in a)))
    m["length"] = mean([float(len(v)) for v in ours.values()])
    return m


def main(argv):
    out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join("replays", "bench", "exp-2026-11-14-dead-turns", "profiles")
    names = ["v15"] + sorted({d.rsplit("-", 1)[0] for d in os.listdir(out) if os.path.isdir(os.path.join(out, d)) and not d.startswith("v15-")})
    f1 = lambda x: "%.1f" % x
    for opp in OPP:
        print("## against %s (200 maps 1 + 397 k, both seats; 'us' is the bot in the row)" % opp)
        print("| bot | won | dead top-ups a game | upgrades | mines built (lost) | income t50 / t100 / t150 / t200 | HP to knights 0-49 / 50-99 / 100-149 / 150-199 / 200-249 | turns 50-199 | deaths | contact turns | episodes from t50 begun on a walk: a game (HP) | at a tower (HP) | other (HP) | towers @ HP t100 / t200 | length |")
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        base = None
        for name in names:
            d = os.path.join(out, "%s-%s" % (name, opp))
            if not os.path.exists(os.path.join(d, "games.csv")):
                continue
            m = measure(d)
            if name == "v15":
                base = m
            label = "v15" if name == "v15" else "current?" + re.sub(r"(\d)_", r"\1,", re.sub(r"-(\d+)(?=_|$)", r"=\1", name))
            print("| %s | %.1f %% | %s | %s | %s (%s) | %s / %s / %s / %s | %s | %s | %.1f %% | %s | %s (%s) | %s (%s) | %s (%s) | %s @ %.0f / %s @ %.0f | %.0f |" % (
                label, 100 * m["score"], f1(m["full"]), f1(m["upgrades"]), f1(m["mines"]), f1(m["minesLost"]),
                f1(m["income50"]), f1(m["income100"]), f1(m["income150"]), f1(m["income200"]),
                " / ".join(f1(x) for x in m["hp"]), f1(sum(m["hp"][1:4])), m["deaths"], f1(m["contact"]),
                f1(m["walkEp"]), f1(m["walkHp"]), f1(m["towerEp"]), f1(m["towerHp"]), f1(m["otherEp"]), f1(m["otherHp"]),
                f1(m["towers100"][0]), m["towers100"][1], f1(m["towers200"][0]), m["towers200"][1], m["length"]))
            if base is not None and name != "v15":
                print("| ... minus v15 | %+.1f | %+.1f | %+.1f | %+.1f | %+.1f / %+.1f / %+.1f / %+.1f | | %+.1f | %+.1f | %+.1f | %+.1f (%+.1f) | %+.1f (%+.1f) | | %+.1f / %+.1f | |" % (
                    100 * (m["score"] - base["score"]), m["full"] - base["full"], m["upgrades"] - base["upgrades"], m["mines"] - base["mines"],
                    m["income50"] - base["income50"], m["income100"] - base["income100"], m["income150"] - base["income150"], m["income200"] - base["income200"],
                    sum(m["hp"][1:4]) - sum(base["hp"][1:4]), m["deaths"] - base["deaths"], m["contact"] - base["contact"],
                    m["walkEp"] - base["walkEp"], m["walkHp"] - base["walkHp"], m["towerEp"] - base["towerEp"], m["towerHp"] - base["towerHp"],
                    m["towers100"][0] - base["towers100"][0], m["towers200"][0] - base["towers200"][0]))
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
