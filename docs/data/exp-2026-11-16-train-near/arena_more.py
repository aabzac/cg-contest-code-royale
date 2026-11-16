"""More of v19's Gold games beside v18's: v18's answers on v19's positions, the deaths, the defence towers.

Usage (from the repository root of the worktree):
  python -B -I docs/data/exp-2026-11-16-train-near/arena_more.py OUT.txt
Inputs: arena.sh's files (replays/study/gold-v19-2026-11-16) and arena.py's loader.
- v18's answers: cgAttribute -Pbot=v18 on v19's games; a DIFF game is one where v18 would print another line on some
  turn; its first difference is a TRAIN difference when the queen's command is the same.
- a defence tower: a BUILD TOWER on a free site with an enemy knight within 250 of our queen.
"""
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import arena as A  # noqa: E402
import csv, os  # noqa: E402


def med(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else float("nan")


def main():
    out = sys.argv[1]
    L = ["More of v19's Gold games beside v18's (docs/data/exp-2026-11-16-train-near/arena_more.py)."]
    # 1. v18's answers
    same = diff = other = 0
    firsts, ndiffs, kinds = [], [], Counter()
    for u in (1, 2, 3):
        for line in open("replays/study/gold-v19-2026-11-16/as-v18-upload-0%d.txt" % u, encoding="utf-8", errors="replace"):
            if line.startswith("SAME "):
                same += 1
            elif line.startswith("DIFF "):
                diff += 1
                m = re.search(r"diffs (\d+), first at turn (\d+): recorded \[(.*?) \| (.*?)\] bot \[(.*?) \| (.*?)\]", line)
                if m:
                    ndiffs.append(int(m.group(1)))
                    firsts.append(int(m.group(2)))
                    kinds["TRAIN only" if m.group(3) == m.group(5) else "the queen's command"] += 1
            elif line.startswith(("PARTIAL ", "ERROR ")):
                other += 1
    L.append("")
    L.append("== v18's answers on v19's recorded positions (cgAttribute -Pbot=v18)")
    L.append("  %d games the same, %d differ, %d not compared; in the games that differ %d turns in all (median %d a game); the first difference at turn: median %d, quartiles %d / %d; its kind: %s" % (
        same, diff, other, sum(ndiffs), med(ndiffs), med(firsts), sorted(firsts)[len(firsts) // 4], sorted(firsts)[3 * len(firsts) // 4],
        ", ".join("%s %d" % kv for kv in kinds.most_common())))
    L.append("  first differences before turn 50: %d; on turns 50-99: %d; from turn 100 on: %d" % (
        sum(1 for t in firsts if t < 50), sum(1 for t in firsts if 50 <= t < 100), sum(1 for t in firsts if t >= 100)))

    v18, v19 = A.load("v18"), A.load("v19")
    # 2. the deaths
    L.append("")
    L.append("== our queen's deaths")
    for name, gs in (("v18", v18), ("v19", v19)):
        d = [g for g in gs if g["death"]]
        L.append("  %s: %d deaths of %d games (%.1f %%): with enemy giants %d (games with giants %d, %.1f %% of them end in a death), without %d (%.1f %% of %d); the death's turn median %d; opponent's rating %.2f" % (
            name, len(d), len(gs), 100.0 * len(d) / len(gs), sum(1 for g in d if g["giants"]), sum(1 for g in gs if g["giants"]),
            100.0 * sum(1 for g in d if g["giants"]) / max(1, sum(1 for g in gs if g["giants"])), sum(1 for g in d if not g["giants"]),
            100.0 * sum(1 for g in d if not g["giants"]) / max(1, sum(1 for g in gs if not g["giants"])), sum(1 for g in gs if not g["giants"]),
            med([g["turns"] for g in d]), A.mean([g["rating"] for g in d])))
    per = {n: defaultdict(list) for n in ("v18", "v19")}
    for name, gs in (("v18", v18), ("v19", v19)):
        for g in gs:
            per[name][g["opp"] or "(boss)"].append(g)
    L.append("  opponents met 5 times or more by both versions: games, deaths, lost races, won (v18 | v19)")
    tot = {"v18": [0, 0, 0, 0], "v19": [0, 0, 0, 0]}
    for opp in sorted(set(per["v18"]) & set(per["v19"]), key=lambda o: -len(per["v19"][o])):
        a, b = per["v18"][opp], per["v19"][opp]
        if len(a) >= 5 and len(b) >= 5:
            L.append("    %-18s %2d games, %2d deaths, %2d lost races, %2d won | %2d games, %2d deaths, %2d lost races, %2d won" % (
                opp, len(a), sum(g["death"] for g in a), sum(g["race_lost"] for g in a), sum(g["won"] for g in a),
                len(b), sum(g["death"] for g in b), sum(g["race_lost"] for g in b), sum(g["won"] for g in b)))
            for k, x in (("v18", a), ("v19", b)):
                tot[k][0] += len(x); tot[k][1] += sum(g["death"] for g in x); tot[k][2] += sum(g["race_lost"] for g in x); tot[k][3] += sum(g["won"] for g in x)
    L.append("    together: v18 %d games, %.1f %% deaths, %.1f %% lost races, %.1f %% won | v19 %d games, %.1f %% deaths, %.1f %% lost races, %.1f %% won" % (
        tot["v18"][0], 100.0 * tot["v18"][1] / tot["v18"][0], 100.0 * tot["v18"][2] / tot["v18"][0], 100.0 * tot["v18"][3] / tot["v18"][0],
        tot["v19"][0], 100.0 * tot["v19"][1] / tot["v19"][0], 100.0 * tot["v19"][2] / tot["v19"][0], 100.0 * tot["v19"][3] / tot["v19"][0]))
    # the same opponents weighted as v19 met them: v18's rates at v19's mix
    w18 = {"death": 0.0, "race_lost": 0.0, "won": 0.0}
    n19 = 0
    for opp in set(per["v18"]) & set(per["v19"]):
        a, b = per["v18"][opp], per["v19"][opp]
        if len(a) >= 5 and len(b) >= 5:
            n19 += len(b)
            for k in w18:
                w18[k] += len(b) * sum(g[k] for g in a) / float(len(a))
    L.append("    v18's rates against these opponents weighted by v19's games with each: %.1f %% deaths, %.1f %% lost races, %.1f %% won (v19's own above)" % (
        100.0 * w18["death"] / n19, 100.0 * w18["race_lost"] / n19, 100.0 * w18["won"] / n19))

    # 3. the defence towers and the contact turns
    L.append("")
    L.append("== the defence rule (THREAT_RADIUS 700 against 500): BUILD TOWER on a free site with a knight within 250, a game")
    for name in ("v18", "v19"):
        spec = A.VERSIONS[name]
        n = cnt = cnt50 = cont = 0
        games = set()
        with open(os.path.join(spec["probe"], "turns.csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["us"] != "1":
                    continue
                games.add(r["gid"])
                if A.fnum(r["k250"]) > 0:
                    cont += 1
                    if r["cmd"] == "B" and r["what"] == "TOWER" and r["touchKind"] != "T" and r["targetKind"] == "F":
                        cnt += 1
                        if int(r["t"]) >= 50:
                            cnt50 += 1
        L.append("  %s: %.2f a game (%.2f from turn 50 on); contact turns %.1f a game" % (name, cnt / float(len(games)), cnt50 / float(len(games)), cont / float(len(games))))

    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
