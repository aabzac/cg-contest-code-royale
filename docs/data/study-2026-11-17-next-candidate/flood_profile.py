"""The flood opponent beside the Gold players it stands for: v19's local games against `rival1?GIANTS=0,TOWERS=2,INCOME=15`
and against `rival1` (the study probe in local mode, 200 development maps, both seats) and v19's Gold games against
sayelr, in its low-tower games without giants, and in all.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-17-next-candidate/flood_profile.py OUT.txt

Inputs: stall.py's (v19's Gold games) and replays/bench/study-2026-11-17-next-candidate/probe/v19-vs-flood and
v19-vs-rival1 (games.csv, turns.csv, waves.csv, events.csv; our bot's rows are us=1). Definitions as stall.py's; a draw
counts as a half win in the local games.
"""
import csv
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stall import VERSIONS, at, f, load, mean  # noqa: E402

PH = [(0, 50), (50, 100), (100, 150), (150, 200), (200, 250)]


def local(p):
    games = {r["gid"]: r for r in csv.DictReader(open(os.path.join(p, "games.csv"), newline="", encoding="utf-8"))}
    st = {n: defaultdict(list) for n in ("turns", "waves")}
    for n in st:
        for r in csv.DictReader(open(os.path.join(p, n + ".csv"), newline="", encoding="utf-8")):
            st[n][(r["gid"], r["us"])].append(r)
    out = []
    for gid, g in games.items():
        us, op = st["turns"][(gid, "1")], st["turns"][(gid, "0")]
        won = float(g["won"]) + 0.5 * float(g["draw"])
        cls = ("kill" if f(op[-1]["hpAfter"]) <= 0 else "won race") if won >= 1 else ("death" if f(us[-1]["hpAfter"]) <= 0 else "lost race")
        out.append({"us": us, "op": op, "wv": st["waves"][(gid, "1")], "owv": st["waves"][(gid, "0")], "n": len(us), "won": won, "cls": cls})
    return out


def prof(name, gs, L):
    n = len(gs)
    c = Counter(g["cls"] for g in gs)
    L.append("%s: %d games, v19 won %.1f %%, deaths %.1f %%, kills %.1f %%, lost races %.1f %%" % (name, n, 100 * mean(g["won"] for g in gs), 100.0 * c["death"] / n, 100.0 * c["kill"] / n, 100.0 * c["lost race"] / n))
    L.append("    the opponent's knight releases a game %.1f (by 50 turns %s); ours %.1f"
             % (mean(sum(1 for w in g["owv"] if w["type"] == "K") for g in gs),
                " / ".join("%.1f" % mean(sum(1 for w in g["owv"] if w["type"] == "K" and a <= int(w["t"]) < b) for g in gs) for a, b in PH),
                mean(sum(1 for w in g["wv"] if w["type"] == "K") for g in gs)))
    L.append("    the opponent's income at turn 50 / 100 / 150 / 200: %s; ours %s"
             % (" / ".join("%.1f" % mean(at(g["op"], t, "income") for g in gs if g["n"] > t) for t in (50, 100, 150, 200)),
                " / ".join("%.1f" % mean(at(g["us"], t, "income") for g in gs if g["n"] > t) for t in (50, 100, 150, 200))))
    L.append("    the opponent's towers at turn 50 / 100 / 150: %s; ours %s; our towers at turn 100: two or fewer in %.0f %%, three in %.0f %%, four or more in %.0f %%"
             % (" / ".join("%.1f" % mean(at(g["op"], t, "T") for g in gs if g["n"] > t) for t in (50, 100, 150)),
                " / ".join("%.1f" % mean(at(g["us"], t, "T") for g in gs if g["n"] > t) for t in (50, 100, 150)),
                100 * mean(at(g["us"], 100, "T") <= 2 for g in gs if g["n"] > 100), 100 * mean(at(g["us"], 100, "T") == 3 for g in gs if g["n"] > 100),
                100 * mean(at(g["us"], 100, "T") >= 4 for g in gs if g["n"] > 100)))
    dt = sorted(g["n"] for g in gs if g["cls"] == "death")
    L.append("    HP to knights, ours / the opponent's, by 50 turns: %s; a knight within 500 of our queen on %.0f %% of turns 30-99; the deaths' median turn %s"
             % ("  ".join("%.1f / %.1f" % (mean(sum(f(r["kd"]) for r in g["us"][a:b]) for g in gs), mean(sum(f(r["kd"]) for r in g["op"][a:b]) for g in gs)) for a, b in PH),
                100 * mean(mean(f(r["k500"]) > 0 for r in g["us"][30:100]) for g in gs if g["n"] > 100), dt[len(dt) // 2] if dt else "-"))


def main():
    out = sys.argv[1]
    G = load(*VERSIONS[0])
    P = "replays/bench/study-2026-11-17-next-candidate/probe/"
    L = ["The flood opponent beside the Gold players it stands for (docs/data/study-2026-11-17-next-candidate/flood_profile.py).", ""]
    prof("Gold, sayelr", [g for g in G if g["opp"] == "sayelr"], L)
    prof("Gold, three towers or fewer at turn 100 and no enemy giants", [g for g in G if g["n"] > 100 and at(g["us"], 100, "T") <= 3 and not any(w["type"] == "G" for w in g["owv"])], L)
    prof("Gold, all v19's games", G, L)
    prof("local, the flood opponent (rival1?GIANTS=0,TOWERS=2,INCOME=15)", local(P + "v19-vs-flood"), L)
    prof("local, rival1", local(P + "v19-vs-rival1"), L)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
