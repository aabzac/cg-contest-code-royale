"""The walk the first contact interrupts (2026-11-14, the first-wave study's section 9): in the 540 Gold games of v15 and
v16, for our games whose first contact finds one own tower standing, what the queen's command on the contact turn is (the
defence rule's walk to a second tower, a ladder build, a top-up, a step), what she did on the turns between her first
tower and the contact, her income and mines then, and the same for the games where two towers stood. Same inputs and
definitions as wave.py (the probe files of the v16 measurement, the first contact = the first turn with an enemy knight
within 250).

Usage (from the repository root): python -B -I docs/data/study-2026-11-14-first-wave/walks.py [--v16 <probe dir>] [--v15 <probe dir>]
Output: stdout (walks.txt beside this file).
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


def kind(r):
    """What the queen's command does: the touch rule, a walk to a free site by type, a step."""
    if r["cmd"] == "M":
        return "MOVE (kiting/fleeing)" if r["k250"] > 0 else "MOVE (a walk)"
    if r["cmd"] != "B":
        return "WAIT"
    if r["touch"] == r["site"]:
        if r["what"] == "TOWER" and r["touchKind"] == "T":
            return "top-up of a tower"
        if r["what"] == "MINE" and r["touchKind"] == "M":
            return "mine upgrade"
        return "build on the touched site (%s)" % r["what"]
    cov = "covered" if r["targetCov"] > 0 else "uncovered"
    return "walk to a %s site for a %s (%s)" % ("free" if r["targetKind"] == "F" else r["targetKind"], r["what"], cov)


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    dirs = {"v16": arg("--v16", os.path.join("replays", "study", "gold-v16-2026-11-14", "probe")),
            "v15": arg("--v15", os.path.join("replays", "study", "gold-v16-2026-11-14", "probe-v15"))}
    games = []
    for name in ("v15", "v16"):
        m = meta(name)
        g = by_game(read(os.path.join(dirs[name], "turns.csv")))
        ev = defaultdict(list)
        for e in read(os.path.join(dirs[name], "events.csv")):
            ev[(e["gid"], e["us"])].append(e)
        for gid, info in m.items():
            rows = g[(gid, 1)]
            first50 = [r for r in rows if r["t"] < 50]
            c1 = next((r for r in first50 if r["k250"] > 0), None)
            towers = sorted(e["t"] for e in ev[(gid, 1)] if e["event"] == "built" and e["kind"] == "TOWER")
            games.append({"gid": gid, "version": name, "won": info["won"], "rows": rows, "c1": c1, "kd50": sum(r["kd"] for r in first50),
                          "tower1": towers[0] if towers else None, "tower2": towers[1] if len(towers) > 1 else None,
                          "died": rows[-1]["hpAfter"] <= 0, "race": len(rows) >= 250})
    withc = [v for v in games if v["c1"] is not None]
    print("games: %d, with a first contact before turn 50: %d" % (len(games), len(withc)))

    for T in (1, 2):
        sel = [v for v in withc if v["c1"]["T"] == T]
        print("\n## %d own tower%s at the first contact: %d games, HP by t50 %.1f, won %.0f %%, 1st tower at turn %.1f (median), 2nd at %s, contact at %.1f, income then %.2f, mines %.2f, gold %.0f" % (
            T, "" if T == 1 else "s", len(sel), mean([v["kd50"] for v in sel]), 100.0 * sum(1 for v in sel if v["won"]) / len(sel),
            med([v["tower1"] for v in sel]), "%.1f" % med([v["tower2"] for v in sel if v["tower2"] is not None]), med([v["c1"]["t"] for v in sel]),
            mean([v["c1"]["income"] for v in sel]), mean([v["c1"]["M"] for v in sel]), mean([v["c1"]["gold"] for v in sel])))
        # the command on the contact turn
        c = Counter(kind(v["c1"]) for v in sel)
        print("\nThe command on the contact turn:\n")
        print("| command | games | HP by t50 | won | target distance (mean) | 2nd tower by (median turn) |")
        print("| --- | --- | --- | --- | --- | --- |")
        for k, n in c.most_common():
            s = [v for v in sel if kind(v["c1"]) == k]
            dist = [v["c1"]["targetDist"] for v in s if v["c1"]["cmd"] == "B" and v["c1"]["touch"] != v["c1"]["site"]]
            print("| %s | %d | %.1f | %.0f %% | %s | %s |" % (k, n, mean([v["kd50"] for v in s]), 100.0 * sum(1 for v in s if v["won"]) / n,
                                                           "%.0f" % mean(dist) if dist else "-", "%.1f" % med([v["tower2"] for v in s if v["tower2"] is not None])))
        # the turns between the first tower and the contact
        print("\nHer commands on the turns after the first tower and before the contact (turns tower1+1 .. c1-1), summed over the games, a game:\n")
        c = Counter(); turns = 0.0
        for v in sel:
            if v["tower1"] is None:
                continue
            for r in v["rows"]:
                if v["tower1"] < r["t"] < v["c1"]["t"]:
                    c[kind(r)] += 1; turns += 1
        print("| command | turns a game | share |")
        print("| --- | --- | --- |")
        for k, n in c.most_common():
            print("| %s | %.2f | %.0f %% |" % (k, n / len(sel), 100.0 * n / turns))
        print("- turns between the first tower and the contact: %.1f a game" % (turns / len(sel)))
        # the income phase: was the ladder still building mines (income below 3)?
        low = [v for v in sel if v["c1"]["income"] < 3]
        print("- income below 3 at the contact (the ladder still in its income phase): %d games (%.0f %%), HP by t50 %.1f; income 3 or more: %d, HP %.1f" % (
            len(low), 100.0 * len(low) / len(sel), mean([v["kd50"] for v in low]), len(sel) - len(low), mean([v["kd50"] for v in sel if v["c1"]["income"] >= 3])))
        gold = [v for v in sel if v["c1"]["gold"] >= 100]
        print("- gold for a building at the contact (100 or more): %d games (%.0f %%)" % (len(gold), 100.0 * len(gold) / len(sel)))

    # the second tower's timing against the contact, all games with a contact
    print("\n## The second tower against the first contact (all %d games with a contact)\n" % len(withc))
    print("| 2nd tower | games | HP by t50 | won | income at the contact | mines |")
    print("| --- | --- | --- | --- | --- | --- |")
    for label, f in (("built before the contact (k250 = 0 then)", lambda v: v["tower2"] is not None and v["tower2"] < v["c1"]["t"]),
                     ("built on the contact turn or after", lambda v: v["tower2"] is not None and v["tower2"] >= v["c1"]["t"]),
                     ("never (one tower or none)", lambda v: v["tower2"] is None)):
        s = [v for v in withc if f(v)]
        if s:
            print("| %s | %d | %.1f | %.0f %% | %.2f | %.2f |" % (label, len(s), mean([v["kd50"] for v in s]), 100.0 * sum(1 for v in s if v["won"]) / len(s),
                                                                 mean([v["c1"]["income"] for v in s]), mean([v["c1"]["M"] for v in s])))
    # what the second tower's turn looks like when built after the contact: under a threat?
    after = [v for v in withc if v["tower2"] is not None and v["tower2"] >= v["c1"]["t"]]
    k = Counter()
    for v in after:
        r = next((r for r in v["rows"] if r["t"] == v["tower2"] - 1), None)
        k["a knight within 250 the turn before" if r is not None and r["k250"] > 0 else "no knight within 250 the turn before"] += 1
    print("- the second tower built after the contact: %s" % ", ".join("%s in %d" % (a, b) for a, b in k.most_common()))


if __name__ == "__main__":
    main(sys.argv[1:])
