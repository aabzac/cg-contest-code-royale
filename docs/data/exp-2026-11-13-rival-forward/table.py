"""The rival R1's calibration table (2026-11-13): the study probe's measures of v15 against each local opponent, beside the
arena (v13's 180 Gold games, probed by docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java), in the arena studies'
terms: the opponent's knight releases from turn 50 (how far from our queen, what they cost her), our HP lost to knights
by 50 turns, the deaths, the opponent's economy and line, our dead turns, and the bench S of v15 (runs.txt).

Usage (from the repository root):
  python -B -I docs/data/exp-2026-11-13-rival-forward/table.py [--out <dir>] [--arena-root <dir>]
    --out         the calibration's output directory (default replays/bench/exp-2026-11-13-rival-forward): probe/<name>/, runs.txt
    --arena-root  the directory of the arena probes (default ../../../replays/study: the main checkout's gitignored
                  copies, seen from a worktree): gold-v13-2026-11-09/probe (v13's 180 Gold games, the v13 study),
                  gold-v15-2026-11-11/probe (v15's uploads 1-2, 180 games) and probe-u3 (upload 3, 90 games), each
                  shown when present
Output: stdout (calib.txt beside this file). The definitions are the v13 study's (local_vs_arena.py, checks.py section 6):
a release's distance is from the releasing barracks to the enemy queen, its damage the HP she loses to the releaser's
knights within 250 in the next 35 turns (windows overlap); "us" is v15 in the local rows and the named version in the
arena rows.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "study-2026-11-09-v13-gold"))
from probe_tables import by_game, read  # noqa: E402
from v13_gold import mean  # noqa: E402

PHASES = (0, 50, 100, 150, 200)
ARENA = (("arena: v13's Gold games (v13 is 'us')", os.path.join("gold-v13-2026-11-09", "probe")),
         ("arena: v15's Gold games, uploads 1-2 (v15 is 'us')", os.path.join("gold-v15-2026-11-11", "probe")),
         ("arena: v15's upload 3", os.path.join("gold-v15-2026-11-11", "probe-u3")))


def full_topup(r):
    return r["cmd"] == "B" and r["what"] == "TOWER" and r["touch"] == r["site"] and r["touchKind"] == "T" and r["touchHp"] >= 700


def gate(r):
    return r["t"] >= 30 and r["T"] >= 2 and r["k500"] > 0 and r["k250"] == 0


def measure(d):
    turns = read(os.path.join(d, "turns.csv"))
    waves = [w for w in read(os.path.join(d, "waves.csv")) if w["type"] == "K"]
    events = read(os.path.join(d, "events.csv"))
    g = by_game(turns)
    ours = {gid: rows for (gid, us), rows in g.items() if us == 1}
    theirs = {gid: rows for (gid, us), rows in g.items() if us == 0}
    n = float(len(ours))
    our_rows = [r for rows in ours.values() for r in rows]
    their_rows = [r for rows in theirs.values() for r in rows]
    rel = [w for w in waves if w["us"] == 0 and w["t"] >= 50]
    m = {"games": int(n), "length": mean([float(len(r)) for r in ours.values()]), "limit": 100.0 * sum(1 for r in ours.values() if len(r) >= 250) / n}
    m["ahead"] = 100.0 * sum(1 for gid, rows in ours.items() if rows[-1]["hpAfter"] > theirs[gid][-1]["hpAfter"]) / n
    m["deaths"] = 100.0 * sum(1 for rows in ours.values() if rows[-1]["hpAfter"] <= 0) / n
    m["kills"] = 100.0 * sum(1 for rows in theirs.values() if rows[-1]["hpAfter"] <= 0) / n
    m["rel"] = len(rel) / n
    m["relAll"] = sum(1 for w in waves if w["us"] == 0) / n
    m["dist"] = mean([w["dist"] for w in rel])
    m["near"] = 100.0 * sum(1 for w in rel if w["dist"] < 1000) / max(1, len(rel))
    m["far"] = 100.0 * sum(1 for w in rel if w["dist"] >= 1200) / max(1, len(rel))
    m["damage"] = mean([w["damage"] for w in rel])
    m["ourRel"] = sum(1 for w in waves if w["us"] == 1 and w["t"] >= 50) / n
    m["ourDamage"] = mean([w["damage"] for w in waves if w["us"] == 1 and w["t"] >= 50])
    m["ourHp"] = [sum(r["kd"] for r in our_rows if a <= r["t"] < a + 50) / n for a in PHASES]
    m["theirHp"] = [sum(r["kd"] for r in their_rows if a <= r["t"] < a + 50) / n for a in PHASES]
    m["contact"] = sum(1 for r in our_rows if r["k250"] > 0) / n
    m["gate"] = sum(1 for r in our_rows if gate(r)) / n
    m["full"] = sum(1 for r in our_rows if full_topup(r)) / n
    m["eKnights"] = mean([r["eKnights"] for r in our_rows if r["t"] >= 50])
    for t in (100, 150):
        m["income%d" % t] = (mean([r["income"] for r in our_rows if r["t"] == t]), mean([r["income"] for r in their_rows if r["t"] == t]))
    for t in (100, 200):
        a = [r for r in our_rows if r["t"] == t]
        b = [r for r in their_rows if r["t"] == t]
        m["towers%d" % t] = (mean([r["T"] for r in a]), sum(r["thpSum"] for r in a) / max(1, sum(r["T"] for r in a)),
                             mean([r["T"] for r in b]), sum(r["thpSum"] for r in b) / max(1, sum(r["T"] for r in b)))
    m["mines"] = (sum(1 for e in events if e["us"] == 1 and e["event"] == "built" and e["kind"] == "MINE") / n,
                  sum(1 for e in events if e["us"] == 0 and e["event"] == "built" and e["kind"] == "MINE") / n)
    m["barracks"] = mean([r["B"] for r in their_rows if r["t"] == 100])
    return m


def bench_scores(path):
    """v15's S against each opponent spec from the bench lines of runs.txt, keyed by the probe directory's name."""
    out = {}
    if not os.path.exists(path):
        return out
    for line in open(path, encoding="utf-8"):
        mm = re.match(r"^v15 vs (\S+): maps=(\d+) games=(\d+) score=([\d.]+) \+-([\d.]+)", line.strip())
        if not mm:
            continue
        spec = mm.group(1)
        name = "r0" if spec == "rival" else "field" if spec == "field" else "mirror" if spec == "v15" else spec.split("?", 1)[1].replace(",", "_").replace("=", "-")
        out[name] = (float(mm.group(4)), float(mm.group(5)), int(mm.group(2)))
    return out


def main(argv):
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    out = arg("--out", os.path.join("replays", "bench", "exp-2026-11-13-rival-forward"))
    root = arg("--arena-root", os.path.join("..", "..", "..", "replays", "study"))
    scores = bench_scores(os.path.join(out, "runs.txt"))
    rows = []
    for label, sub in ARENA:
        if os.path.exists(os.path.join(root, sub, "waves.csv")):
            rows.append((label, measure(os.path.join(root, sub)), None))
    probe = os.path.join(out, "probe")
    order = ["mirror", "field", "r0"] + sorted(d for d in os.listdir(probe) if d not in ("mirror", "field", "r0")) if os.path.isdir(probe) else []
    for name in order:
        d = os.path.join(probe, name)
        if os.path.exists(os.path.join(d, "waves.csv")):
            label = {"mirror": "v15 (the mirror)", "field": "field", "r0": "rival (R0)"}.get(name, "rival?" + name)
            rows.append((label, measure(d), scores.get(name)))
    f1 = lambda x: "%.1f" % x
    f2 = lambda x: "%.2f" % x
    print("1. The pressure: the opponent's knight releases from turn 50 and what our queen loses (v15 is 'us' in every local row; the arena rows name their version)")
    print("| opponent | games | v15's S (bench, 500 maps) | ahead on HP at the end | our queen dead | theirs dead | their releases a game from t50 (all) | away (mean) | below 1,000 | 1,200 or more | damage a release | our releases from t50, damage | our HP to knights 0-49 / 50-99 / 100-149 / 150-199 / 200-249 | turns 50-199 | their HP to our knights, the same |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for label, m, sc in rows:
        s = "%.3f +-%.3f" % (sc[0], sc[1]) if sc else "-"
        print("| %s | %d | %s | %.0f %% | %.0f %% | %.0f %% | %s (%s) | %.0f | %.0f %% | %.0f %% | %s | %s, %s | %s | %s | %s |" % (
            label, m["games"], s, m["ahead"], m["deaths"], m["kills"], f1(m["rel"]), f1(m["relAll"]), m["dist"], m["near"], m["far"], f2(m["damage"]),
            f1(m["ourRel"]), f2(m["ourDamage"]), " / ".join(f1(x) for x in m["ourHp"]), f1(sum(m["ourHp"][1:4])), " / ".join(f1(x) for x in m["theirHp"])))
    print()
    print("2. The economy, the line and the dead turns (ours / theirs)")
    print("| opponent | income t100 | income t150 | towers @ HP t100 | towers @ HP t200 | mines built a game | their barracks t100 | our contact turns a game | our gate-state turns | our top-ups of a full tower | enemy knights alive from t50 | at the limit (mean length) |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for label, m, sc in rows:
        print("| %s | %s / %s | %s / %s | %s @ %.0f / %s @ %.0f | %s @ %.0f / %s @ %.0f | %s / %s | %s | %s | %s | %s | %s | %.0f %% (%.0f) |" % (
            label, f1(m["income100"][0]), f1(m["income100"][1]), f1(m["income150"][0]), f1(m["income150"][1]),
            f1(m["towers100"][0]), m["towers100"][1], f1(m["towers100"][2]), m["towers100"][3],
            f1(m["towers200"][0]), m["towers200"][1], f1(m["towers200"][2]), m["towers200"][3],
            f1(m["mines"][0]), f1(m["mines"][1]), f1(m["barracks"]), f1(m["contact"]), f1(m["gate"]), f1(m["full"]), f1(m["eKnights"]), m["limit"], m["length"]))


if __name__ == "__main__":
    main(sys.argv[1:])
