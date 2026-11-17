"""The enemy's giants in v19's Gold games: who trains them, when, what a giant takes, and what the losses are made of.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-17-next-candidate/giants.py OUT.txt

Inputs and definitions as stall.py's (the same loader). A giant game: the opponent releases at least one giant (a wave
row of type G; one release is one giant). A tower lost to a giant: the probe's event "lost" of a TOWER with the cause
"giant". Giant-turns: the enemy giants on the board summed over our turns. The classes of the losses are exclusive, in
the order written.
"""
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stall import VERSIONS, at, f, load, mean, quart  # noqa: E402


def lost_to_giants(g):
    return sum(1 for e in g["ev"] if e["event"] == "lost" and e["kind"].startswith("TOWER") and e["cause"] == "giant")


def giant_releases(g):
    return [int(w["t"]) for w in g["owv"] if w["type"] == "G"]


def main():
    out = sys.argv[1]
    data = {label: load(label, agents) for label, agents in VERSIONS}
    G = data["v19"]
    n = len(G)
    L = ["The enemy's giants in v19's Gold games: %d games (docs/data/study-2026-11-17-next-candidate/giants.py)." % n]

    L += ["", "== 1. giant games and their result by the own towers lost to giants"]
    for label, gs_all in data.items():
        gg = [g for g in gs_all if giant_releases(g)]
        rest = [g for g in gs_all if not giant_releases(g)]
        L.append("  %s: %d giant games of %d (%.1f %%), won %.1f %%, %d deaths, %d lost races; the others won %.1f %%, %d deaths, %d lost races; the opponent's rating %.2f against %.2f"
                 % (label, len(gg), len(gs_all), 100.0 * len(gg) / len(gs_all), 100 * mean(g["won"] for g in gg), sum(g["cls"] == "death" for g in gg),
                    sum(g["cls"] == "lost race" for g in gg), 100 * mean(g["won"] for g in rest), sum(g["cls"] == "death" for g in rest),
                    sum(g["cls"] == "lost race" for g in rest), mean(g["rating"] for g in gg), mean(g["rating"] for g in rest)))
        for lo, hi in ((0, 1), (2, 3), (4, 5), (6, 99)):
            gs = [g for g in gg if lo <= lost_to_giants(g) <= hi]
            if gs:
                L.append("    towers lost to giants %s: %2d games, won %3.0f %% (%d), %2d deaths, %2d lost races; own towers standing at turn 150 %.1f; HP to knights from turn 100 on %.1f"
                         % ("%d-%d" % (lo, hi) if hi < 99 else "%d or more" % lo, len(gs), 100 * mean(g["won"] for g in gs), sum(g["won"] for g in gs),
                            sum(g["cls"] == "death" for g in gs), sum(g["cls"] == "lost race" for g in gs), mean(at(g["us"], 150, "T") for g in gs if g["n"] > 150),
                            mean(sum(f(r["kd"]) for r in g["us"][100:]) for g in gs)))
        big = [g for g in gg if lost_to_giants(g) >= 4]
        L.append("    four towers or more lost to giants: %d games, won %d, %d deaths, %d lost races: %d of the version's %d losses"
                 % (len(big), sum(g["won"] for g in big), sum(g["cls"] == "death" for g in big), sum(g["cls"] == "lost race" for g in big),
                    sum(not g["won"] for g in big), sum(not g["won"] for g in gs_all)))

    gg = [g for g in G if giant_releases(g)]
    rel = sum(len(giant_releases(g)) for g in gg)
    turns = sum(sum(f(r["eGiants"]) for r in g["us"]) for g in gg)
    lost = sum(lost_to_giants(g) for g in gg)
    L += ["", "== 2. v19: what a giant does"]
    L.append("  %d giants released in %d games (%.2f a giant game); a giant is on the board %.1f turns; own towers lost to giants %d, %.2f a giant, %.2f a giant game"
             % (rel, len(gg), rel / len(gg), turns / rel, lost, lost / rel, lost / len(gg)))
    gb = [(g, min(int(e["t"]) for e in g["oev"] if e["event"] == "built" and e["kind"].startswith("BARRACKS-G"))) for g in gg
          if any(e["event"] == "built" and e["kind"].startswith("BARRACKS-G") for e in g["oev"])]
    fl = [min(int(e["t"]) for e in g["ev"] if e["event"] == "lost" and e["kind"].startswith("TOWER") and e["cause"] == "giant") for g in gg if lost_to_giants(g)]
    L.append("  the turns (quartiles): the enemy's giant barracks first built %s; its first giant released %s (%s turns after the barracks); our first tower lost to a giant %s (%d games)"
             % (" / ".join(str(x) for x in quart([t for _, t in gb])), " / ".join(str(x) for x in quart([min(giant_releases(g)) for g in gg])),
                " / ".join(str(x) for x in quart([min(giant_releases(g)) - t for g, t in gb])), " / ".join(str(x) for x in quart(fl)), len(fl)))
    st = [(g, min(giant_releases(g))) for g in gg]
    L.append("  at the first giant's release: own towers %.1f, own knight barracks %.2f (two in %.0f %% of the games), our gold %.0f, our income %.1f; the opponent's income %.1f, its towers %.1f"
             % (mean(at(g["us"], t, "T") for g, t in st), mean(at(g["us"], t, "B") for g, t in st), 100 * mean(at(g["us"], t, "B") >= 2 for g, t in st),
                mean(at(g["us"], t, "gold") for g, t in st), mean(at(g["us"], t, "income") for g, t in st), mean(at(g["op"], t, "income") for g, t in st),
                mean(at(g["op"], t, "T") for g, t in st)))
    rows = [r for g in gg for r in g["us"] if f(r["eGiants"]) > 0]
    L.append("  the %.1f turns a giant game with a giant on the board: enemy knights on the board %.1f, a knight within 500 of our queen on %.0f %% of them, own towers %.1f, our gold %.0f"
             % (len(rows) / len(gg), mean(f(r["eKnights"]) for r in rows), 100 * mean(f(r["k500"]) > 0 for r in rows), mean(f(r["T"]) for r in rows), mean(f(r["gold"]) for r in rows)))
    back = []
    for g in gg:
        for e in g["ev"]:
            if e["event"] == "lost" and e["kind"].startswith("TOWER") and e["cause"] == "giant":
                t = int(e["t"])
                nb = next((int(b["t"]) for b in g["ev"] if b["event"] == "built" and b["kind"].startswith("TOWER") and int(b["t"]) > t), None)
                back.append(None if nb is None else nb - t)
    done = [b for b in back if b is not None]
    L.append("  after a tower is lost to a giant the next own tower is built %s turns later (quartiles; %d of %d), never in %d"
             % (" / ".join(str(x) for x in quart(done)), len(done), len(back), sum(b is None for b in back)))
    users, met = Counter(), Counter()
    for g in G:
        met[g["opp"]] += 1
        users[g["opp"]] += bool(giant_releases(g))
    L.append("  who trains them (giant games of the games met): " + ", ".join("%s %d of %d" % (o, k, met[o]) for o, k in users.most_common(8) if k))
    for lo, hi in ((0, 22), (22, 24), (24, 99)):
        gs = [g for g in G if lo <= g["rating"] < hi]
        L.append("    opponents rated %d-%d: giants in %.0f %% of %d games" % (lo, hi, 100 * mean(bool(giant_releases(g)) for g in gs), len(gs)))

    L += ["", "== 3. v19: HP to knights from turn 100 on with two own towers or fewer standing, by how the game got there"]
    tab, games = defaultdict(float), defaultdict(set)
    for g in G:
        most, lg = 0, lost_to_giants(g)
        for r in g["us"]:
            T = int(f(r["T"]))
            most = max(most, T)
            if int(r["t"]) < 100 or T > 2:
                continue
            k = "never more than three towers" if most <= 3 else "four towers or more stood, giants took towers" if lg else "four towers or more stood, no tower lost to giants"
            tab[k] += f(r["kd"])
            games[k].add(g["gid"])
    L.append("  %.2f HP a game of the %.2f lost to knights from turn 100 on" % (sum(tab.values()) / n, mean(sum(f(r["kd"]) for r in g["us"][100:]) for g in G)))
    for k in sorted(tab, key=lambda x: -tab[x]):
        L.append("    %-52s %.2f HP a game, in %d games (%.1f HP each)" % (k, tab[k] / n, len(games[k]), tab[k] / len(games[k])))

    L += ["", "== 4. v19: the %d losses by class" % sum(not g["won"] for g in G)]
    cls = Counter()
    won = Counter()
    for g in G:
        lg = lost_to_giants(g)
        k = ("giants take four towers or more" if lg >= 4 else "three towers or fewer at turn 100, no such giants" if g["n"] > 100 and int(at(g["us"], 100, "T")) <= 3
             else "over before turn 100" if g["n"] <= 100 else "four towers or more at turn 100, no such giants")
        cls[(k, g["cls"])] += 1
        won[k] += g["won"]
    for k in ("giants take four towers or more", "three towers or fewer at turn 100, no such giants", "four towers or more at turn 100, no such giants", "over before turn 100"):
        tot = sum(v for (kk, _), v in cls.items() if kk == k)
        L.append("  %-52s %3d games, won %3d (%2.0f %%), deaths %2d, lost races %2d" % (k, tot, won[k], 100.0 * won[k] / tot, cls[(k, "death")], cls[(k, "lost race")]))

    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
