"""Why a knight release hurts our queen as much as it does (2026-11-13): the opponent's releases from turn 50 in the probe
files, by the releasing barracks' distance to our queen, with the turns the releaser's knights spend within 250 of her
in the 35-turn window (contactTurns), the HP each such turn costs, and our line at the release (the defender's towers and
their HP). The arena (v13's Gold games) beside the local opponents, as table.py.

Usage (from the repository root):
  python -B -I docs/data/exp-2026-11-13-rival-forward/releases.py [--out <dir>] [--arena-root <dir>] [NAME ...]
    the arena probes as table.py takes them (v13's Gold games; v15's uploads 1-2 and upload 3), each shown when present
Output: stdout (releases.txt beside this file).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "study-2026-11-09-v13-gold"))
from probe_tables import read  # noqa: E402
from v13_gold import mean  # noqa: E402
sys.path.insert(0, HERE)
from table import ARENA  # noqa: E402

BINS = ((0, 800), (800, 1000), (1000, 1200), (1200, 9999))


def report(label, d):
    waves = read(os.path.join(d, "waves.csv"))
    turns = read(os.path.join(d, "turns.csv"))
    games = len({(r["gid"]) for r in turns if r["us"] == 1})
    rel = [w for w in waves if w["type"] == "K" and w["us"] == 0 and w["t"] >= 50]
    first = [w for w in waves if w["type"] == "K" and w["us"] == 0 and w["t"] < 50]
    # our queen's state on the release turn: walking to a site (a BUILD of a site she does not touch, or a MOVE with no knight within 250)
    state = {}
    for r in turns:
        if r["us"] == 1:
            state[(r["gid"], r["t"])] = r
    print("%s: %d games, %.1f releases a game from turn 50, %.1f before" % (label, games, len(rel) / games, len(first) / games))
    for lo, hi in BINS:
        x = [w for w in rel if lo <= w["dist"] < hi]
        if not x:
            continue
        ct = mean([w["contactTurns"] for w in x])
        dmg = mean([w["damage"] for w in x])
        print("   from %4d-%4d away: %4.1f a game (%2.0f %%), damage %.2f, contact turns %.1f, HP a contact turn %.2f, our towers at the release %.1f @ %.0f HP, enemy knights alive %.1f" % (
            lo, min(hi, 1999), len(x) / games, 100.0 * len(x) / len(rel), dmg, ct, dmg / ct if ct else float("nan"),
            mean([w["enemyTowers"] for w in x]), mean([w["enemyTowerHp"] for w in x]) / max(1e-9, mean([w["enemyTowers"] for w in x])),
            mean([state[(w["gid"], w["t"])]["eKnights"] for w in x if (w["gid"], w["t"]) in state])))
    ct = mean([w["contactTurns"] for w in rel])
    print("   all from turn 50: damage %.2f, contact turns %.1f, HP a contact turn %.2f; releases that reach her (a contact turn) %.0f %%, damage of those %.2f" % (
        mean([w["damage"] for w in rel]), ct, mean([w["damage"] for w in rel]) / ct if ct else float("nan"),
        100.0 * sum(1 for w in rel if w["contactTurns"] > 0) / max(1, len(rel)), mean([w["damage"] for w in rel if w["contactTurns"] > 0])))
    walking = [w for w in rel if (w["gid"], w["t"]) in state and state[(w["gid"], w["t"])]["cmd"] == "B" and state[(w["gid"], w["t"])]["touch"] != state[(w["gid"], w["t"])]["site"]]
    at_tower = [w for w in rel if (w["gid"], w["t"]) in state and state[(w["gid"], w["t"])]["cmd"] == "B" and state[(w["gid"], w["t"])]["touch"] == state[(w["gid"], w["t"])]["site"] and state[(w["gid"], w["t"])]["touchKind"] == "T"]
    print("   our queen at the release: walking to a site in %.0f %% (damage %.2f), topping up an own tower in %.0f %% (damage %.2f); towers covering her %.1f, HP %.0f" % (
        100.0 * len(walking) / max(1, len(rel)), mean([w["damage"] for w in walking]), 100.0 * len(at_tower) / max(1, len(rel)), mean([w["damage"] for w in at_tower]),
        mean([state[(w["gid"], w["t"])]["towersCov"] for w in rel if (w["gid"], w["t"]) in state]), mean([state[(w["gid"], w["t"])]["hp"] for w in rel if (w["gid"], w["t"]) in state])))
    if first:
        print("   before turn 50: damage %.2f, contact turns %.1f, from %.0f away" % (mean([w["damage"] for w in first]), mean([w["contactTurns"] for w in first]), mean([w["dist"] for w in first])))


def main(argv):
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    out = arg("--out", os.path.join("replays", "bench", "exp-2026-11-13-rival-forward"))
    root = arg("--arena-root", os.path.join("..", "..", "..", "replays", "study"))
    names = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or not argv[i - 1].startswith("--"))] or ["mirror", "r0", "BARRACKS_FORWARD-35", "BARRACKS_FORWARD-40", "BARRACKS_FORWARD-45", "BARRACKS_FORWARD-50", "BARRACKS_SECOND-50"]
    for label, sub in ARENA:
        if os.path.exists(os.path.join(root, sub, "waves.csv")):
            report(label, os.path.join(root, sub))
    for n in names:
        d = os.path.join(out, "probe", n)
        if os.path.exists(os.path.join(d, "waves.csv")):
            report({"mirror": "v15 (the mirror)", "r0": "rival (R0)"}.get(n, "rival?" + n), d)


if __name__ == "__main__":
    main(sys.argv[1:])
