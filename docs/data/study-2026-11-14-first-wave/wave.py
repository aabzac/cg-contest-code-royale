"""The first wave in v15's and v16's 540 Gold placement games (2026-11-14): where the 8 HP a game the queen loses to knights
before turn 50 go, beside what the opponents' queens lose to our first wave. From the probe files of the v16 measurement
(replays/study/gold-v16-2026-11-14/probe and probe-v15, docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java) and the
manifests; the opponents are "theirs" (us = 0 rows). Definitions:
  the first release    the first turn a side's knight barracks starts training (waves.csv, type K);
  the first contact    the first turn an enemy knight is within 250 of the queen (k250 > 0); an episode runs over the
                       following turns until none is within 250;
  a turn's class       standing: BUILD of the site she touches; walking: BUILD of a site she does not touch, or a MOVE
                       with no knight within 250; kiting/fleeing: a MOVE with a knight within 250;
  the first 50 turns   turns 0-49 (kd summed), the first wave's window of the measurements.

Usage (from the repository root): python -B -I docs/data/study-2026-11-14-first-wave/wave.py [--v16 <probe dir>] [--v15 <probe dir>]
Output: stdout (wave.txt beside this file).
"""
import os
import statistics
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "study-2026-11-09-v13-gold"))
sys.path.insert(0, os.path.join(HERE, "..", "study-2026-11-14-v16-mines"))
from probe_tables import by_game, read  # noqa: E402
from measure import meta  # noqa: E402


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / float(len(xs)) if xs else float("nan")


def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else float("nan")


def pct(x, n):
    return 100.0 * x / n if n else float("nan")


def cls(r):
    if r["cmd"] == "B" and r["touch"] == r["site"]:
        return "standing"
    if r["cmd"] == "M" and r["k250"] > 0:
        return "kiting"
    return "walking"


def side(rows, waves, mine, theirs_waves):
    """The first wave of one side in one game: rows are that side's queen's turns, waves its releases, theirs_waves the other's."""
    v = {}
    first50 = [r for r in rows if r["t"] < 50]
    v["kd50"] = sum(r["kd"] for r in first50)
    v["kdByTurn"] = {r["t"]: r["kd"] for r in first50}
    rel = sorted(w["t"] for w in waves if w["type"] == "K")
    erel = sorted((w["t"], w["dist"], w["fwd"]) for w in theirs_waves if w["type"] == "K")
    v["ourRelease"] = rel[0] if rel else None
    v["ourSecondRelease"] = rel[1] if len(rel) > 1 else None
    v["theirRelease"] = erel[0][0] if erel else None
    v["theirReleaseDist"] = erel[0][1] if erel else None
    v["theirReleaseFwd"] = erel[0][2] if erel else None
    v["theirSecond"] = erel[1][0] if len(erel) > 1 else None
    con = [r for r in first50 if r["k250"] > 0]
    v["contactTurns"] = len(con)
    v["contactHp"] = sum(r["kd"] for r in con)
    v["noContactHp"] = v["kd50"] - v["contactHp"]
    c1 = next((r for r in first50 if r["k250"] > 0), None)
    v["c1"] = c1["t"] if c1 else None
    if c1:
        v["c1T"], v["c1Cov"], v["c1Class"], v["c1Knights"], v["c1Fwd"] = c1["T"], c1["towersCov"], cls(c1), c1["k500"], None
        v["c1AtTower"] = 0 <= c1["nearT"] <= 130
        v["c1TouchTower"] = c1["touchKind"] == "T"
        # the first episode
        ep, i = [], rows.index(c1)
        for q in rows[i:]:
            if q["k250"] == 0:
                break
            ep.append(q)
        v["ep1Len"], v["ep1Hp"] = len(ep), sum(q["kd"] for q in ep)
        v["ep1Towers"] = ep[-1]["T"] if ep else c1["T"]
    else:
        v["c1T"] = v["c1Cov"] = v["c1Class"] = v["c1Knights"] = v["c1AtTower"] = v["c1TouchTower"] = v["ep1Len"] = v["ep1Hp"] = v["ep1Towers"] = None
    v["hpByClass"] = Counter()
    v["turnsByClass"] = Counter()
    for r in con:
        v["hpByClass"][cls(r)] += r["kd"]
        v["turnsByClass"][cls(r)] += 1
    v["hpByCov"] = Counter()
    v["turnsByCov"] = Counter()
    for r in con:
        c = min(r["towersCov"], 3)
        v["hpByCov"][c] += r["kd"]
        v["turnsByCov"][c] += 1
    v["hpByT"] = Counter()
    for r in con:
        v["hpByT"][min(r["T"], 3)] += r["kd"]
    at = {t: next((r for r in rows if r["t"] == t), None) for t in (20, 25, 30, 40, 50)}
    v["towersAt"] = {t: (at[t]["T"] if at[t] else None) for t in at}
    v["mines25"] = at[25]["M"] if at[25] else None
    v["income25"] = at[25]["income"] if at[25] else None
    v["gold25"] = at[25]["gold"] if at[25] else None
    towers_built = sorted(e["t"] for e in mine if e["event"] == "built" and e["kind"] == "TOWER")
    v["tower1"], v["tower2"] = (towers_built[0] if towers_built else None), (towers_built[1] if len(towers_built) > 1 else None)
    barracks = sorted(e["t"] for e in mine if e["event"] == "built" and e["kind"].startswith("BARRACKS"))
    v["barracks1"] = barracks[0] if barracks else None
    v["start"] = rows[0]["hp"]
    v["hpAt50"] = at[50]["hp"] if at[50] else rows[-1]["hpAfter"]
    return v


def load(name, d):
    m = meta(name)
    turns = read(os.path.join(d, "turns.csv"))
    g = by_game(turns)
    ev, wv = defaultdict(list), defaultdict(list)
    for e in read(os.path.join(d, "events.csv")):
        ev[(e["gid"], e["us"])].append(e)
    for w in read(os.path.join(d, "waves.csv")):
        wv[(w["gid"], w["us"])].append(w)
    ours, theirs = [], []
    for gid, info in m.items():
        o = side(g[(gid, 1)], wv[(gid, 1)], ev[(gid, 1)], wv[(gid, 0)])
        t = side(g[(gid, 0)], wv[(gid, 0)], ev[(gid, 0)], wv[(gid, 1)])
        o.update(info); o["gid"] = gid; o["version"] = name
        o["died"] = g[(gid, 1)][-1]["hpAfter"] <= 0
        o["race"] = len(g[(gid, 1)]) >= 250
        o["theirKd50"] = t["kd50"]
        t["won"] = not info["won"]; t["gid"] = gid; t["rating"] = info["rating"]; t["version"] = name
        ours.append(o)
        theirs.append(t)
    return ours, theirs


def table(title, rows, cols):
    print("\n" + title + "\n")
    print("| " + " | ".join(c[0] for c in cols) + " |")
    print("|" + "|".join(" --- " for _ in cols) + "|")
    for label, games in rows:
        print("| " + " | ".join([label] + [c[1](games) for c in cols[1:]]) + " |")


def f1(x):
    return "-" if x is None or x != x else "%.1f" % x


def f2(x):
    return "-" if x is None or x != x else "%.2f" % x


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    dirs = {"v16": arg("--v16", os.path.join("replays", "study", "gold-v16-2026-11-14", "probe")),
            "v15": arg("--v15", os.path.join("replays", "study", "gold-v16-2026-11-14", "probe-v15"))}
    ours, theirs = [], []
    for name in ("v15", "v16"):
        o, t = load(name, dirs[name])
        ours += o
        theirs += t
    n = len(ours)
    print("games: %d (v15 270, v16 270); 'us' is our queen, 'them' the opponents' queens in the same games" % n)

    # 1. the size and the shape
    print("\n## 1. The first 50 turns: the HP, the releases, the contact\n")
    cols = [("", None),
            ("games", lambda g: "%d" % len(g)),
            ("HP to knights by t50, a game", lambda g: f1(mean([v["kd50"] for v in g]))),
            ("games with 0", lambda g: "%.0f %%" % pct(sum(1 for v in g if v["kd50"] == 0), len(g))),
            ("10+", lambda g: "%.0f %%" % pct(sum(1 for v in g if v["kd50"] >= 10), len(g))),
            ("20+", lambda g: "%.0f %%" % pct(sum(1 for v in g if v["kd50"] >= 20), len(g))),
            ("our 1st release (median turn)", lambda g: f1(med([v["ourRelease"] for v in g]))),
            ("their 1st release", lambda g: f1(med([v["theirRelease"] for v in g]))),
            ("their release's distance to our queen", lambda g: f1(mean([v["theirReleaseDist"] for v in g]))),
            ("1st contact (median turn)", lambda g: f1(med([v["c1"] for v in g]))),
            ("games with a contact by t50", lambda g: "%.0f %%" % pct(sum(1 for v in g if v["c1"] is not None), len(g))),
            ("towers at the 1st contact", lambda g: f2(mean([v["c1T"] for v in g]))),
            ("covering her", lambda g: f2(mean([v["c1Cov"] for v in g]))),
            ("1st episode: turns, HP", lambda g: "%s, %s" % (f1(mean([v["ep1Len"] for v in g])), f1(mean([v["ep1Hp"] for v in g])))),
            ("contact turns by t50, HP", lambda g: "%s, %s" % (f1(mean([v["contactTurns"] for v in g])), f1(mean([v["contactHp"] for v in g])))),
            ("HP off contact turns", lambda g: f1(mean([v["noContactHp"] for v in g])))]
    table("", [("us, both versions", ours), ("us, v15", [v for v in ours if v["version"] == "v15"]), ("us, v16", [v for v in ours if v["version"] == "v16"]),
               ("them", theirs)], cols)

    # 2. where the HP goes: the class of the turn and the cover
    print("\n## 2. Where the HP goes on the contact turns before turn 50 (a game)\n")
    for label, g in (("us", ours), ("them", theirs)):
        hp = Counter(); turns = Counter(); cov = Counter(); covt = Counter(); byT = Counter()
        for v in g:
            hp.update(v["hpByClass"]); turns.update(v["turnsByClass"]); cov.update(v["hpByCov"]); covt.update(v["turnsByCov"]); byT.update(v["hpByT"])
        print("- %s: by the turn's class: %s; by the own towers covering her: %s; by the own towers standing: %s" % (
            label,
            ", ".join("%s %.1f HP on %.1f turns (%.2f a turn)" % (k, hp[k] / len(g), turns[k] / len(g), hp[k] / max(1, turns[k])) for k in ("standing", "walking", "kiting")),
            ", ".join("%s: %.1f HP on %.1f turns (%.2f a turn)" % (("3+" if c == 3 else str(c)), cov[c] / len(g), covt[c] / len(g), cov[c] / max(1, covt[c])) for c in (0, 1, 2, 3)),
            ", ".join("%s: %.1f HP" % (("3+" if c == 3 else str(c)), byT[c] / len(g)) for c in (0, 1, 2, 3))))

    # 3. the state at the first contact
    print("\n## 3. The first contact: what she is doing and what stands (us, both versions)\n")
    withc = [v for v in ours if v["c1"] is not None]
    print("| state at the 1st contact | games | HP by t50 | 1st episode HP | 1st contact turn (median) | towers then | lost races (of the games) | deaths |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    groups = [("standing at a tower (a top-up)", lambda v: v["c1Class"] == "standing" and v["c1TouchTower"]),
              ("standing at another site (a build)", lambda v: v["c1Class"] == "standing" and not v["c1TouchTower"]),
              ("walking", lambda v: v["c1Class"] == "walking"),
              ("kiting or fleeing already", lambda v: v["c1Class"] == "kiting")]
    for label, f in groups:
        g = [v for v in withc if f(v)]
        if g:
            print("| %s | %d | %s | %s | %s | %s | %d | %d |" % (label, len(g), f1(mean([v["kd50"] for v in g])), f1(mean([v["ep1Hp"] for v in g])), f1(med([v["c1"] for v in g])),
                                                        f2(mean([v["c1T"] for v in g])), sum(1 for v in g if v["race"] and not v["won"]), sum(1 for v in g if v["died"])))
    print()
    print("| own towers at the 1st contact | games | HP by t50 | 1st episode HP | 1st contact turn | 2nd tower built (median turn) | lost races | won |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for T in (0, 1, 2, 3):
        g = [v for v in withc if (v["c1T"] == T if T < 3 else v["c1T"] >= 3)]
        if g:
            print("| %s | %d | %s | %s | %s | %s | %d | %.0f %% |" % (("3+" if T == 3 else str(T)), len(g), f1(mean([v["kd50"] for v in g])), f1(mean([v["ep1Hp"] for v in g])), f1(med([v["c1"] for v in g])),
                                                             f1(med([v["tower2"] for v in g])), sum(1 for v in g if v["race"] and not v["won"]), pct(sum(1 for v in g if v["won"]), len(g))))
    print()
    print("| the 2nd tower against the 1st contact | games | HP by t50 | 1st episode HP | won |")
    print("| --- | --- | --- | --- | --- |")
    for label, f in (("built 3+ turns before the contact", lambda v: v["tower2"] is not None and v["tower2"] <= v["c1"] - 3),
                     ("within 2 turns either way", lambda v: v["tower2"] is not None and abs(v["tower2"] - v["c1"]) <= 2),
                     ("3+ turns after the contact", lambda v: v["tower2"] is not None and v["tower2"] >= v["c1"] + 3),
                     ("no 2nd tower by the end", lambda v: v["tower2"] is None)):
        g = [v for v in withc if f(v)]
        if g:
            print("| %s | %d | %s | %s | %.0f %% |" % (label, len(g), f1(mean([v["kd50"] for v in g])), f1(mean([v["ep1Hp"] for v in g])), pct(sum(1 for v in g if v["won"]), len(g))))

    # 4. the timing: the enemy release and the contact
    print("\n## 4. The timing (us): the enemy's first release, its distance, the contact turn and the HP\n")
    print("| enemy's 1st release | games | release distance to our queen (mean) | 1st contact turn (median) | towers at contact | HP by t50 | 1st episode HP | their 2nd release by (median) |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for label, lo, hi in (("by turn 10", 0, 11), ("turns 11-15", 11, 16), ("turns 16-20", 16, 21), ("turns 21-30", 21, 31), ("later or none", 31, 999)):
        g = [v for v in ours if (v["theirRelease"] if v["theirRelease"] is not None else 998) >= lo and (v["theirRelease"] if v["theirRelease"] is not None else 998) < hi]
        if g:
            print("| %s | %d | %s | %s | %s | %s | %s | %s |" % (label, len(g), f1(mean([v["theirReleaseDist"] for v in g])), f1(med([v["c1"] for v in g])), f2(mean([v["c1T"] for v in g])),
                                                        f1(mean([v["kd50"] for v in g])), f1(mean([v["ep1Hp"] for v in g])), f1(med([v["theirSecond"] for v in g]))))
    print()
    print("| the release's distance to our queen | games | 1st contact turn | HP by t50 | 1st episode HP |")
    print("| --- | --- | --- | --- | --- |")
    for label, lo, hi in (("under 900", 0, 900), ("900-1100", 900, 1100), ("1100-1300", 1100, 1300), ("1300 and more", 1300, 9999)):
        g = [v for v in ours if v["theirReleaseDist"] is not None and lo <= v["theirReleaseDist"] < hi]
        if g:
            print("| %s | %d | %s | %s | %s |" % (label, len(g), f1(med([v["c1"] for v in g])), f1(mean([v["kd50"] for v in g])), f1(mean([v["ep1Hp"] for v in g]))))

    # 5. the per-turn profile
    print("\n## 5. HP lost to knights by turn (mean over the games, both versions): us and them\n")
    for label, g in (("us", ours), ("them", theirs)):
        prof = [sum(v["kdByTurn"].get(t, 0) for v in g) / len(g) for t in range(50)]
        print("- %s: %s" % (label, " ".join("%d:%.2f" % (t, prof[t]) for t in range(50) if prof[t] >= 0.05)))
        print("  peak turn %d; HP before turn 25 %.1f, turns 25-34 %.1f, 35-49 %.1f" % (max(range(50), key=lambda t: prof[t]), sum(prof[:25]), sum(prof[25:35]), sum(prof[35:50])))

    # 6. the races and the deaths
    print("\n## 6. The result and the first wave (us)\n")
    races_w = [v for v in ours if v["race"] and v["won"]]
    races_l = [v for v in ours if v["race"] and not v["won"]]
    deaths = [v for v in ours if v["died"]]
    kills = [v for v in ours if not v["race"] and v["won"]]
    for label, g in (("won races", races_w), ("lost races", races_l), ("deaths", deaths), ("kills", kills)):
        print("- %s (%d): HP by t50 %s, their queen's %s; behind at t50 (we lost more than they did) in %d; 1st contact at turn %s; towers at contact %s; our 1st release %s, theirs %s" % (
            label, len(g), f1(mean([v["kd50"] for v in g])), f1(mean([v["theirKd50"] for v in g])), sum(1 for v in g if v["kd50"] > v["theirKd50"]),
            f1(med([v["c1"] for v in g])), f2(mean([v["c1T"] for v in g])), f1(med([v["ourRelease"] for v in g])), f1(med([v["theirRelease"] for v in g]))))
    print("- HP by t50 against the result: games with 0-4 HP won %.0f %% (%d), 5-14 %.0f %% (%d), 15-24 %.0f %% (%d), 25+ %.0f %% (%d)" % tuple(
        x for lo, hi in ((0, 5), (5, 15), (15, 25), (25, 999)) for x in (pct(sum(1 for v in ours if lo <= v["kd50"] < hi and v["won"]), max(1, sum(1 for v in ours if lo <= v["kd50"] < hi))),
                                                                       sum(1 for v in ours if lo <= v["kd50"] < hi))))

    # 7. by the opponents' band
    print("\n## 7. By the opponents' rating (us): the first wave\n")
    print("| opponents rated | games | HP by t50 | their queen's | their 1st release (median) | its distance | 1st contact | towers at contact | kiting HP | walking HP | standing HP |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for label, lo, hi in (("below 17", -99, 17), ("17-20", 17, 20), ("20-22", 20, 22), ("22 and up", 22, 99)):
        g = [v for v in ours if lo <= v["rating"] < hi]
        hp = Counter()
        for v in g:
            hp.update(v["hpByClass"])
        print("| %s | %d | %s | %s | %s | %s | %s | %s | %.1f | %.1f | %.1f |" % (label, len(g), f1(mean([v["kd50"] for v in g])), f1(mean([v["theirKd50"] for v in g])),
                                                                      f1(med([v["theirRelease"] for v in g])), f1(mean([v["theirReleaseDist"] for v in g])), f1(med([v["c1"] for v in g])),
                                                                      f2(mean([v["c1T"] for v in g])), hp["kiting"] / len(g), hp["walking"] / len(g), hp["standing"] / len(g)))

    # 8. them: what the opponents' queens do at their first contact
    print("\n## 8. The opponents' queens at their first contact with our wave (them)\n")
    withc = [v for v in theirs if v["c1"] is not None]
    print("| state | games | HP by t50 | 1st episode HP | towers then | covering |")
    print("| --- | --- | --- | --- | --- | --- |")
    for label, f in groups:
        g = [v for v in withc if f(v)]
        if g:
            print("| %s | %d | %s | %s | %s | %s |" % (label, len(g), f1(mean([v["kd50"] for v in g])), f1(mean([v["ep1Hp"] for v in g])), f2(mean([v["c1T"] for v in g])), f2(mean([v["c1Cov"] for v in g]))))
    print("- their towers at turn 25: %s (us %s); their mines at 25: %s (us %s); their income at 25: %s (us %s); their 1st tower built at turn %s (us %s), 2nd at %s (us %s); their 1st barracks at %s (us %s)" % (
        f2(mean([v["towersAt"][25] for v in theirs])), f2(mean([v["towersAt"][25] for v in ours])), f2(mean([v["mines25"] for v in theirs])), f2(mean([v["mines25"] for v in ours])),
        f2(mean([v["income25"] for v in theirs])), f2(mean([v["income25"] for v in ours])), f1(med([v["tower1"] for v in theirs])), f1(med([v["tower1"] for v in ours])),
        f1(med([v["tower2"] for v in theirs])), f1(med([v["tower2"] for v in ours])), f1(med([v["barracks1"] for v in theirs])), f1(med([v["barracks1"] for v in ours]))))
    print("- our release's distance to their queen %s against theirs to ours %s; our first release at turn %s, theirs %s" % (
        f1(mean([v["theirReleaseDist"] for v in theirs])), f1(mean([v["theirReleaseDist"] for v in ours])), f1(med([v["ourRelease"] for v in ours])), f1(med([v["theirRelease"] for v in ours]))))


if __name__ == "__main__":
    main(sys.argv[1:])
