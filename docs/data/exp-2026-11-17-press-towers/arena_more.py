"""More of v20's Gold games beside v19's: v19's answers on v20's positions, the deaths, the races, the opponents both met.

Usage (from the repository root of the worktree):
  python -B -I docs/data/exp-2026-11-17-press-towers/arena_more.py OUT.txt
Inputs: arena.sh's files (replays/study/gold-v20-2026-11-17) and arena.py's loader.
- v19's answers: cgAttribute -Pbot=v19 on v20's games; a DIFF game is one where v19 would print another line on some
  turn; its first difference is a TRAIN difference when the queen's command is the same, a BUILD of another site when
  both lines build, a walk otherwise.
- the proxy on the same scripts: cgCounter's rows of v19 and v20 on v20's own games (forward.csv), paired by game; the
  phases after the first one are the record's side of a home script and are not read as a comparison.
- HP to towers: the probe's td column (ours: our rows; theirs: the opponent's rows).
- a race: a game that reaches turn 250; close: the final HP within 5 of each other.
"""
import csv
import math
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import arena as A  # noqa: E402

OUT = "replays/study/gold-v20-2026-11-17"


def med(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else float("nan")


def ci(xs):
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return m, 1.96 * sd / math.sqrt(n)


def main():
    out = sys.argv[1]
    L = ["More of v20's Gold games beside v19's (docs/data/exp-2026-11-17-press-towers/arena_more.py)."]
    # 1. v19's answers
    same = diff = other = 0
    firsts, ndiffs, kinds = [], [], Counter()
    for u in (1, 2, 3):
        for line in open("%s/as-v19-upload-0%d.txt" % (OUT, u), encoding="utf-8", errors="replace"):
            if line.startswith("SAME "):
                same += 1
            elif line.startswith("DIFF "):
                diff += 1
                m = re.search(r"diffs (\d+), first at turn (\d+): recorded \[(.*?) \| (.*?)\] bot \[(.*?) \| (.*?)\]", line)
                if m:
                    ndiffs.append(int(m.group(1)))
                    firsts.append(int(m.group(2)))
                    rq, bq = m.group(3), m.group(5)
                    if rq == bq:
                        kinds["the TRAIN line alone"] += 1
                    elif rq.startswith("BUILD") and bq.startswith("BUILD"):
                        kinds["a BUILD of another site" if rq.split()[1] != bq.split()[1] else "another building on the site"] += 1
                    elif rq.startswith("BUILD") or bq.startswith("BUILD"):
                        kinds["a BUILD against a MOVE"] += 1
                    else:
                        kinds["another MOVE"] += 1
            elif line.startswith(("PARTIAL ", "ERROR ")):
                other += 1
    L.append("")
    L.append("== v19's answers on v20's recorded positions (cgAttribute -Pbot=v19)")
    L.append("  %d games the same, %d differ, %d not compared; in the games that differ %d turns in all (median %d a game); the first difference at turn: median %d, quartiles %d / %d" % (
        same, diff, other, sum(ndiffs), med(ndiffs), med(firsts), sorted(firsts)[len(firsts) // 4], sorted(firsts)[3 * len(firsts) // 4]))
    L.append("  its kind: %s" % ", ".join("%s %d" % kv for kv in kinds.most_common()))
    L.append("  first differences before turn 30: %d; on turns 30-49: %d; on turns 50-99: %d; from turn 100 on: %d" % (
        sum(1 for t in firsts if t < 30), sum(1 for t in firsts if 30 <= t < 50), sum(1 for t in firsts if 50 <= t < 100), sum(1 for t in firsts if t >= 100)))

    v19, v20 = A.load("v19"), A.load("v20")
    both = (("v19", v19), ("v20", v20))

    # 2. the proxy on the same scripts
    rows = defaultdict(dict)
    with open(OUT + "/forward.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[r["gid"]][r["bot"]] = r
    pairs = [(d["v19"], d["v20"]) for d in rows.values() if "v19" in d and "v20" in d]
    L.append("")
    L.append("== the proxy on v20's own scripts (cgCounter, %d scripts, v19 played by the proxy beside the recorded v20)" % len(pairs))

    def fc(r):
        return A.fnum(r["firstContact"]) >= 0
    a1 = sum(1 for a, b in pairs if fc(a) and A.fnum(a["towersAtContact"]) <= 1)
    b1 = sum(1 for a, b in pairs if fc(b) and A.fnum(b["towersAtContact"]) <= 1)
    L.append("  the first contact with one own tower or none: v19 %d scripts (%.1f %%), v20 %d (%.1f %%); its turn (scripts where both have one): v19 %.1f, v20 %.1f" % (
        a1, 100.0 * a1 / len(pairs), b1, 100.0 * b1 / len(pairs),
        A.mean([A.fnum(a["firstContact"]) for a, b in pairs if fc(a) and fc(b)]), A.mean([A.fnum(b["firstContact"]) for a, b in pairs if fc(a) and fc(b)])))
    for name, key in (("HP to knights on turns 0-24", "kd0"), ("on turns 25-49", "kd25")):
        m, h = ci([A.fnum(b[key]) - A.fnum(a[key]) for a, b in pairs])
        L.append("  %s: v19 %.2f, v20 %.2f, v20 less v19 %+.2f +- %.2f" % (name, A.mean([A.fnum(a[key]) for a, b in pairs]), A.mean([A.fnum(b[key]) for a, b in pairs]), m, h))

    # 3. the deaths
    L.append("")
    L.append("== our queen's deaths")
    for name, gs in both:
        d = [g for g in gs if g["death"]]
        L.append("  %s: %d deaths of %d games (%.1f %%): with enemy giants %d (games with giants %d, %.1f %% of them end in a death), without %d (%.1f %% of %d); booming %d of %d (%.1f %%); the death's turn median %d; opponent's rating %.2f" % (
            name, len(d), len(gs), 100.0 * len(d) / len(gs), sum(1 for g in d if g["giants"]), sum(1 for g in gs if g["giants"]),
            100.0 * sum(1 for g in d if g["giants"]) / max(1, sum(1 for g in gs if g["giants"])), sum(1 for g in d if not g["giants"]),
            100.0 * sum(1 for g in d if not g["giants"]) / max(1, sum(1 for g in gs if not g["giants"])), sum(1 for g in gs if not g["giants"]),
            sum(1 for g in d if g["boom"]), sum(1 for g in gs if g["boom"]), 100.0 * sum(1 for g in d if g["boom"]) / max(1, sum(1 for g in gs if g["boom"])),
            med([g["turns"] for g in d]), A.mean([g["rating"] for g in d])))

    # 4. the opponents both met
    per = {n: defaultdict(list) for n in ("v19", "v20")}
    for name, gs in both:
        for g in gs:
            per[name][g["opp"] or "(boss)"].append(g)
    L.append("")
    L.append("== opponents met 5 times or more by both versions: games, won, lost races, deaths; the opponent's rating (v19 | v20)")
    keys = ("won", "race_lost", "death")
    tot = {"v19": [0, 0, 0, 0], "v20": [0, 0, 0, 0]}
    common = []
    for opp in sorted(set(per["v19"]) & set(per["v20"]), key=lambda o: -len(per["v20"][o])):
        a, b = per["v19"][opp], per["v20"][opp]
        if len(a) >= 5 and len(b) >= 5:
            common.append(opp)
            L.append("    %-18s %2d games, %2d won, %2d lost races, %2d deaths, rated %.2f | %2d games, %2d won, %2d lost races, %2d deaths, rated %.2f" % (
                opp, len(a), sum(g["won"] for g in a), sum(g["race_lost"] for g in a), sum(g["death"] for g in a), A.mean([g["rating"] for g in a]),
                len(b), sum(g["won"] for g in b), sum(g["race_lost"] for g in b), sum(g["death"] for g in b), A.mean([g["rating"] for g in b])))
            for k, x in (("v19", a), ("v20", b)):
                tot[k][0] += len(x)
                for i, key in enumerate(keys):
                    tot[k][i + 1] += sum(g[key] for g in x)
    L.append("    together: v19 %d games, %.1f %% won, %.1f %% lost races, %.1f %% deaths | v20 %d games, %.1f %% won, %.1f %% lost races, %.1f %% deaths" % (
        tot["v19"][0], 100.0 * tot["v19"][1] / tot["v19"][0], 100.0 * tot["v19"][2] / tot["v19"][0], 100.0 * tot["v19"][3] / tot["v19"][0],
        tot["v20"][0], 100.0 * tot["v20"][1] / tot["v20"][0], 100.0 * tot["v20"][2] / tot["v20"][0], 100.0 * tot["v20"][3] / tot["v20"][0]))
    w = {k: 0.0 for k in keys}
    n20 = 0
    for opp in common:
        a, b = per["v19"][opp], per["v20"][opp]
        n20 += len(b)
        for k in keys:
            w[k] += len(b) * sum(g[k] for g in a) / float(len(a))
    L.append("    v19's rates against these opponents weighted by v20's games with each: %.1f %% won, %.1f %% lost races, %.1f %% deaths (v20's own above)" % (
        100.0 * w["won"] / n20, 100.0 * w["race_lost"] / n20, 100.0 * w["death"] / n20))
    rest = {n: [g for g in gs if (g["opp"] or "(boss)") not in common] for n, gs in both}
    for name in ("v19", "v20"):
        x = rest[name]
        L.append("    the other opponents, %s: %d games against %d players, %.1f %% won (%d), %d lost races, %d deaths; rated %.2f" % (
            name, len(x), len(set(g["opp"] for g in x)), 100.0 * A.mean([g["won"] for g in x]), sum(g["won"] for g in x), sum(g["race_lost"] for g in x),
            sum(g["death"] for g in x), A.mean([g["rating"] for g in x])))

    # 5. the races
    def td(g, who):
        return sum(A.fnum(r["td"]) for r in (g["ts"] if who == "us" else g["op"]))
    L.append("")
    L.append("== the races (games that reach turn 250): games, won; close ones (within 5 HP) won and lost; HP lost to knights and to towers, ours | theirs")
    for name, gs in both:
        r = [g for g in gs if g["turns"] >= 250]
        close = [g for g in r if abs(g["margin"]) <= 5]
        L.append("  %s: %d races, %d won (%.1f %%); close %d: %d won, %d lost; ours %.2f and %.2f | theirs %.2f and %.2f; the opponent's rating %.2f" % (
            name, len(r), sum(g["won"] for g in r), 100.0 * A.mean([g["won"] for g in r]), len(close), sum(g["won"] for g in close),
            sum(1 - g["won"] for g in close), A.mean([g["kd0_250"] for g in r]), A.mean([td(g, "us") for g in r]),
            A.mean([g["okd0_250"] for g in r]), A.mean([td(g, "op") for g in r]), A.mean([g["rating"] for g in r])))
        for label, sub in (("booming", [g for g in r if g["boom"]]), ("the others", [g for g in r if not g["boom"]])):
            cl = [g for g in sub if abs(g["margin"]) <= 5]
            L.append("     %-10s %3d races, %d won (%.1f %%); close %d: %d won, %d lost; ours %.2f and %.2f | theirs %.2f and %.2f; rated %.2f" % (
                label, len(sub), sum(g["won"] for g in sub), 100.0 * A.mean([g["won"] for g in sub]), len(cl), sum(g["won"] for g in cl), sum(1 - g["won"] for g in cl),
                A.mean([g["kd0_250"] for g in sub]), A.mean([td(g, "us") for g in sub]), A.mean([g["okd0_250"] for g in sub]), A.mean([td(g, "op") for g in sub]),
                A.mean([g["rating"] for g in sub])))
    L.append("  the close races by seat (an equal score is ranked for player 0):")
    for name, gs in both:
        close = [g for g in gs if g["turns"] >= 250 and abs(g["margin"]) <= 5]
        L.append("     %s: as player 0 %d won of %d, as player 1 %d won of %d; equal scores %d (%d as player 1)" % (
            name, sum(g["won"] for g in close if g["seat"] == 0), sum(1 for g in close if g["seat"] == 0), sum(g["won"] for g in close if g["seat"] == 1),
            sum(1 for g in close if g["seat"] == 1), sum(g["tie"] for g in close), sum(g["tie"] for g in close if g["seat"] == 1)))

    # 6. the Gold boss
    L.append("")
    L.append("== the Gold boss")
    for name, gs in both:
        b = [g for g in gs if g["opp"] is None]
        L.append("  %s: %d games, %d won (as player 0 %d of %d, as player 1 %d of %d); %d at turn 250; our HP lost to knights %.1f and to towers %.1f, its %.1f and %.1f; rated %.2f-%.2f" % (
            name, len(b), sum(g["won"] for g in b), sum(g["won"] for g in b if g["seat"] == 0), sum(1 for g in b if g["seat"] == 0),
            sum(g["won"] for g in b if g["seat"] == 1), sum(1 for g in b if g["seat"] == 1), sum(1 for g in b if g["turns"] >= 250),
            A.mean([g["kd0_250"] for g in b]), A.mean([td(g, "us") for g in b]), A.mean([g["okd0_250"] for g in b]), A.mean([td(g, "op") for g in b]),
            min(g["rating"] for g in b), max(g["rating"] for g in b)))

    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
