"""Where v19's queen dies in Gold and what the towers standing have to do with it: its 270 games of 2026-11-16 beside
v18's 288, from the study probe's files and the games manifests.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-17-next-candidate/stall.py OUT.txt

Inputs: docs/data/arena-<agent>-games-2026-11-16.json and the probe of docs/data/exp-2026-11-16-train-near/arena.sh
(replays/study/gold-v19-2026-11-16/probe-v19 and probe-v18: turns.csv, events.csv, waves.csv; rows us=1 are ours).

Definitions:
- won: CG's rank 0 for our seat; death: lost with our final HP 0 or less; lost race: lost otherwise; kill: won with the
  enemy queen's final HP 0 or less; won race: won otherwise.
- T: own towers standing on the state before the turn; a game shorter than the turn asked for is left out of that row.
- threat turn: an enemy knight within 250 of our queen; hold turn: one within 500 and none within 250; clear: neither.
- cover: the own towers whose range holds the queen (the probe's towersCov).
- a covered free site: a free site outside the enemy towers' ranges whose centre an own tower's range holds; its distance
  is from the queen to its centre (the probe's nearCovFree).
- dead top-up: BUILD TOWER on the own tower she touches at 700 HP or more.
- a dropped walk: BUILD on a free site she does not touch, followed the next turn by another command, the site not built
  by us within two turns.
"""
import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict

VERSIONS = [("v19", [6888458, 6888575, 6888767]), ("v18", [6885898, 6885932, 6886131])]
CLS = ["kill", "won race", "lost race", "death"]
PH = [(0, 25), (25, 50), (50, 75), (75, 100), (100, 150), (150, 200), (200, 250)]


def f(v):
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0.0


def at(rows, t, k):
    return f(rows[min(t, len(rows) - 1)][k])


def load(label, agents):
    probe = "replays/study/gold-v19-2026-11-16/probe-" + label
    man = {}
    for i, a in enumerate(agents):
        for g in json.load(open("docs/data/arena-%d-games-2026-11-16.json" % a, encoding="utf-8"))["games"]:
            g = dict(g)
            g["upload"] = i + 1
            man[str(g["gameId"])] = g
    store = {n: defaultdict(list) for n in ("turns", "events", "waves")}
    for name, s in store.items():
        with open(os.path.join(probe, name + ".csv"), newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                s[(r["gid"], r["us"])].append(r)
    games = []
    for gid, m in man.items():
        us = sorted(store["turns"].get((gid, "1"), []), key=lambda r: int(r["t"]))
        op = sorted(store["turns"].get((gid, "0"), []), key=lambda r: int(r["t"]))
        if not us:
            continue
        won = m["ranks"][m["seat"]] == 0
        hp_end, ohp_end = f(us[-1]["hpAfter"]), f(op[-1]["hpAfter"])
        cls = ("kill" if ohp_end <= 0 else "won race") if won else ("death" if hp_end <= 0 else "lost race")
        opp = m.get("opponent") or {}
        games.append({"gid": gid, "opp": opp.get("pseudo") or "(boss)", "rating": opp.get("ratingAtFetch") or 0.0, "cls": cls, "won": won,
                      "us": us, "op": op, "n": len(us), "upload": m["upload"],
                      "ev": sorted(store["events"].get((gid, "1"), []), key=lambda r: int(r["t"])),
                      "oev": sorted(store["events"].get((gid, "0"), []), key=lambda r: int(r["t"])),
                      "wv": store["waves"].get((gid, "1"), []), "owv": store["waves"].get((gid, "0"), [])})
    games.sort(key=lambda g: int(g["gid"]))
    return games


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def quart(xs):
    xs = sorted(xs)
    return [xs[len(xs) // 4], xs[len(xs) // 2], xs[3 * len(xs) // 4]] if xs else []


def towers_at(g, t):
    return min(6, int(at(g["us"], t, "T")))


def main():
    out = sys.argv[1]
    data = {label: load(label, agents) for label, agents in VERSIONS}
    L = ["Where v19's queen dies in Gold and the towers standing: %d games of v19 beside %d of v18 (docs/data/study-2026-11-17-next-candidate/stall.py)."
         % (len(data["v19"]), len(data["v18"]))]

    L += ["", "== 1. the result by the own towers standing at turn 100 (games that reach it)"]
    for label, G in data.items():
        L.append("  %s:" % label)
        for T in range(1, 7):
            gs = [g for g in G if g["n"] > 100 and towers_at(g, 100) == T]
            if not gs:
                continue
            c = Counter(g["cls"] for g in gs)
            L.append("    T = %d: %3d games, won %5.1f %%, deaths %2d (%4.1f %%), lost races %2d; the opponent's rating %.2f, its knight releases by turn 100 %.1f, "
                     "its income at 100 %.1f; a knight within 500 on %2.0f %% of turns 30-99, within 250 on %2.0f %%"
                     % (T, len(gs), 100 * mean(g["won"] for g in gs), c["death"], 100 * c["death"] / len(gs), c["lost race"], mean(g["rating"] for g in gs),
                        mean(sum(1 for w in g["owv"] if int(w["t"]) < 100 and w["type"] == "K") for g in gs), mean(at(g["op"], 100, "income") for g in gs),
                        100 * mean(mean(f(r["k500"]) > 0 for r in g["us"][30:100]) for g in gs), 100 * mean(mean(f(r["k250"]) > 0 for r in g["us"][30:100]) for g in gs)))
        low = [g for g in G if g["n"] > 100 and towers_at(g, 100) <= 3]
        high = [g for g in G if g["n"] > 100 and towers_at(g, 100) >= 4]
        early = [g for g in G if g["n"] <= 100]
        L.append("    three towers or fewer at turn 100: %d games, won %.1f %% (%d), %d deaths, %d lost races; four or more: %d games, won %.1f %% (%d), %d deaths, %d lost races; "
                 "over before turn 100: %d games (%d kills, %d deaths)"
                 % (len(low), 100 * mean(g["won"] for g in low), sum(g["won"] for g in low), sum(g["cls"] == "death" for g in low), sum(g["cls"] == "lost race" for g in low),
                    len(high), 100 * mean(g["won"] for g in high), sum(g["won"] for g in high), sum(g["cls"] == "death" for g in high), sum(g["cls"] == "lost race" for g in high),
                    len(early), sum(g["cls"] == "kill" for g in early), sum(g["cls"] == "death" for g in early)))

    G = data["v19"]
    n = len(G)
    L += ["", "== 2. v19: the own towers standing at a turn by the result (mean; the games with 2 / 3 / 4 / 5 / 6 towers)"]
    for t in (50, 75, 100, 150):
        row = []
        for cls in CLS:
            gs = [g for g in G if g["cls"] == cls and g["n"] > t]
            c = Counter(towers_at(g, t) for g in gs)
            row.append("%s %.2f (%s)" % (cls, mean(at(g["us"], t, "T") for g in gs), " / ".join(str(c[k]) for k in range(2, 7))))
        L.append("  turn %3d: %s" % (t, "; ".join(row)))
    L.append("  the turn the n-th own tower first stands (quartiles) and the games where it never does:")
    for k in range(1, 7):
        ts = [next((int(r["t"]) for r in g["us"] if int(f(r["T"])) >= k), None) for g in G]
        L.append("    tower %d: %s, never in %d games" % (k, " / ".join(str(x) for x in quart([t for t in ts if t is not None])), sum(t is None for t in ts)))

    L += ["", "== 3. v19: HP to knights a game by the own towers standing that turn (rows) and the phase (columns); in brackets the threat turns a game"]
    tab, thr = defaultdict(float), defaultdict(float)
    for g in G:
        for r in g["us"]:
            t, T = int(r["t"]), min(5, int(f(r["T"])))
            p = next(i for i, (a, b) in enumerate(PH) if a <= t < b)
            tab[(T, p)] += f(r["kd"])
            thr[(T, p)] += f(r["k250"]) > 0
    L.append("          " + "  ".join("%12s" % ("%d-%d" % ab) for ab in PH) + "    the game")
    for T in range(0, 6):
        L.append("  T = %d%s  " % (T, "+" if T == 5 else " ") + "  ".join("%5.2f [%4.1f]" % (tab[(T, p)] / n, thr[(T, p)] / n) for p in range(len(PH)))
                 + "   %5.2f [%4.1f]" % (sum(tab[(T, p)] for p in range(len(PH))) / n, sum(thr[(T, p)] for p in range(len(PH))) / n))
    L.append("  all     " + "  ".join("%5.2f [%4.1f]" % (sum(tab[(T, p)] for T in range(6)) / n, sum(thr[(T, p)] for T in range(6)) / n) for p in range(len(PH)))
             + "   %5.2f [%4.1f]" % (sum(tab.values()) / n, sum(thr.values()) / n))

    L += ["", "== 4. v19: HP to knights on a threat turn (turns 30-249) by the own towers standing (rows) and covering her (columns): turns, HP a turn"]
    hp = defaultdict(lambda: [0, 0.0])
    for g in G:
        for r in g["us"][30:]:
            if f(r["k250"]) > 0:
                k = (min(4, int(f(r["T"]))), min(3, int(f(r["towersCov"]))))
                hp[k][0] += 1
                hp[k][1] += f(r["kd"])
    for T in (1, 2, 3, 4):
        L.append("  T = %d%s: " % (T, "+" if T == 4 else " ") + "   ".join("cover %d%s: %5d turns, %.2f" % (c, "+" if c == 3 else "", hp[(T, c)][0], hp[(T, c)][1] / max(1, hp[(T, c)][0]))
                                                                        for c in range(4) if hp[(T, c)][0] >= 20))

    L += ["", "== 5. v19: the deaths"]
    D = [g for g in G if g["cls"] == "death"]
    L.append("  %d deaths, the turn (quartiles) %s; with enemy giants %d; by the towers at turn 100: %s; before turn 100: %d"
             % (len(D), " / ".join(str(x) for x in quart([g["n"] for g in D])), sum(any(w["type"] == "G" for w in g["owv"]) for g in D),
                ", ".join("%d: %d" % (T, sum(g["n"] > 100 and towers_at(g, 100) == T for g in D)) for T in range(1, 7)), sum(g["n"] <= 100 for g in D)))
    c = Counter(g["opp"] for g in D)
    met = Counter(g["opp"] for g in G)
    L.append("  by opponent (deaths of games met): " + ", ".join("%s %d of %d" % (o, k, met[o]) for o, k in c.most_common(8)))
    for name, gs in (("deaths", D), ("lost races", [g for g in G if g["cls"] == "lost race"]), ("won races", [g for g in G if g["cls"] == "won race"])):
        L.append("  %-10s income at turn 100 / 150 ours %.1f / %.1f, theirs %.1f / %.1f; knight releases on turns 100-199 ours %.1f, theirs %.1f; own mines lost to creeps %.1f; "
                 "the towers standing at 100 / 150 ours %.1f / %.1f, theirs %.1f / %.1f"
                 % (name, mean(at(g["us"], 100, "income") for g in gs), mean(at(g["us"], 150, "income") for g in gs), mean(at(g["op"], 100, "income") for g in gs),
                    mean(at(g["op"], 150, "income") for g in gs), mean(sum(1 for w in g["wv"] if 100 <= int(w["t"]) < 200) for g in gs),
                    mean(sum(1 for w in g["owv"] if 100 <= int(w["t"]) < 200 and w["type"] == "K") for g in gs),
                    mean(sum(1 for e in g["ev"] if e["event"] == "lost" and e["kind"].startswith("MINE") and e["cause"] == "creep") for g in gs),
                    mean(at(g["us"], 100, "T") for g in gs), mean(at(g["us"], 150, "T") for g in gs), mean(at(g["op"], 100, "T") for g in gs), mean(at(g["op"], 150, "T") for g in gs)))
    last = defaultdict(float)
    for g in D:
        for r in g["us"][-40:]:
            last[min(3, int(f(r["towersCov"])))] += f(r["kd"])
            last["T%d" % min(4, int(f(r["T"])))] += f(r["kd"])
    L.append("  a death's last 40 turns: HP to knights %.1f, by the cover that turn: none %.1f, one %.1f, two %.1f, three or more %.1f; by the towers standing: 0-1 %.1f, 2 %.1f, 3 %.1f, 4+ %.1f"
             % (sum(last[c] for c in range(4)) / len(D), last[0] / len(D), last[1] / len(D), last[2] / len(D), last[3] / len(D),
                (last["T0"] + last["T1"]) / len(D), last["T2"] / len(D), last["T3"] / len(D), last["T4"] / len(D)))

    L += ["", "== 6. v19: turns 30-199 with fewer than 6 own towers, a game, by the towers at turn 100 and by the result"]
    keys = ["threat", "hold", "clear", "dead top-up", "dead top-up, no threat, a covered free site within 300", "threat, a covered free site within 220", "within 300",
            "hold, a covered free site within 220", "hold within 300", "threat, she touches a free site"]
    rows = []
    for g in G:
        c = Counter()
        for r in g["us"][30:200]:
            if int(f(r["T"])) >= 6:
                continue
            k250, k500 = f(r["k250"]) > 0, f(r["k500"]) > 0
            near, cov = f(r["nearCovFree"]), f(r["covFree"]) > 0
            dead = r["cmd"] == "B" and r["what"] == "TOWER" and r["touchKind"] == "T" and r["site"] == r["touch"] and f(r["touchHp"]) >= 700
            c["threat" if k250 else "hold" if k500 else "clear"] += 1
            c["dead top-up"] += dead
            c[keys[4]] += dead and not k250 and cov and near <= 300
            if k250:
                c[keys[5]] += cov and near <= 220
                c[keys[6]] += cov and near <= 300
                c[keys[9]] += r["touchKind"] == "F"
            elif k500:
                c[keys[7]] += cov and near <= 220
                c[keys[8]] += cov and near <= 300
        rows.append((g, c))

    def show(name, sel):
        rs = [c for g, c in rows if sel(g)]
        if rs:
            L.append("  %-18s %3d games: " % (name, len(rs)) + "; ".join("%s %.1f" % (k, mean(c[k] for c in rs)) for k in keys))
    show("all", lambda g: True)
    for T in (2, 3, 4, 5):
        show("T = %d at turn 100" % T, lambda g, T=T: g["n"] > 100 and towers_at(g, 100) == T)
    for cls in CLS:
        show(cls, lambda g, cls=cls: g["cls"] == cls)

    L += ["", "== 7. v19: walks to a free site dropped when a knight comes within 500 (none within 250), from turn 30"]
    ab = []
    for g in G:
        us = g["us"]
        builds = defaultdict(list)
        for e in g["ev"]:
            if e["event"] == "built":
                builds[e["site"]].append(int(e["t"]))
        for i in range(30, len(us) - 1):
            r, nx = us[i], us[i + 1]
            if r["cmd"] != "B" or r["targetKind"] != "F" or r["site"] == r["touch"] or (nx["cmd"] == "B" and nx["site"] == r["site"]):
                continue
            if any(i <= t <= i + 2 for t in builds[r["site"]]):
                continue
            if f(nx["k500"]) > 0 and f(nx["k250"]) == 0:
                ab.append((g, i, r["what"], f(r["targetDist"]), f(nx["nearK"])))
    L.append("  %d dropped walks, %.2f a game: %s; the target's centre then %s away (quartiles), within 260 in %.0f %%; the nearest knight %s away"
             % (len(ab), len(ab) / n, ", ".join("%s %d" % kv for kv in Counter(a[2] for a in ab).most_common()), " / ".join("%.0f" % x for x in quart([a[3] for a in ab])),
                100 * mean(a[3] <= 260 for a in ab), " / ".join("%.0f" % x for x in quart([a[4] for a in ab]))))
    for T in (2, 3, 4, 5, 6):
        gs = [g for g in G if g["n"] > 100 and towers_at(g, 100) == T]
        L.append("    T = %d at turn 100: %.2f a game before turn 150" % (T, mean(sum(1 for a in ab if a[0] is g and a[1] < 150) for g in gs)))

    L += ["", "== 8. v19: HP to knights, ours / the enemy queen's, by phase (%s) against the opponents met most" % ", ".join("%d-%d" % ab for ab in PH)]

    def line(name, gs):
        if gs:
            L.append("  %-20s %3d games, won %3.0f %%: " % (name, len(gs), 100 * mean(g["won"] for g in gs))
                     + "  ".join("%.2f / %.2f" % (mean(sum(f(r["kd"]) for r in g["us"][a:b]) for g in gs), mean(sum(f(r["kd"]) for r in g["op"][a:b]) for g in gs)) for a, b in PH)
                     + "; towers at 100 ours %.1f, theirs %.1f; deaths %d" % (mean(at(g["us"], 100, "T") for g in gs), mean(at(g["op"], 100, "T") for g in gs), sum(g["cls"] == "death" for g in gs)))
    line("all", G)
    line("the Gold boss", [g for g in G if g["opp"] == "(boss)"])
    line("rated 26 or more", [g for g in G if g["rating"] >= 26])
    line("lost races", [g for g in G if g["cls"] == "lost race"])
    line("lost by 5 HP or less", [g for g in G if g["cls"] == "lost race" and f(g["op"][-1]["hpAfter"]) - f(g["us"][-1]["hpAfter"]) <= 5])
    line("won races", [g for g in G if g["cls"] == "won race"])
    line("deaths", D)
    for o, _ in met.most_common(9):
        line(o, [g for g in G if g["opp"] == o])

    L += ["", "== 9. v19: the opponent's mines standing and the result (the opponent's M column: its own mines on the state before the turn)"]

    def first_mines(g, k):
        return next((int(r["t"]) for r in g["op"] if f(r["M"]) >= k), None)
    for k in (3, 4, 5):
        hit = [first_mines(g, k) for g in G]
        L.append("  the opponent holds %d mines or more at some turn in %d games (%.0f %%), first at turn %s (quartiles): %s"
                 % (k, sum(t is not None for t in hit), 100 * mean(t is not None for t in hit), " / ".join(str(x) for x in quart([t for t in hit if t is not None])),
                    ", ".join("%s %d of %d" % (c, sum(first_mines(g, k) is not None for g in G if g["cls"] == c), sum(g["cls"] == c for g in G)) for c in CLS)))
    for name, gs in (("the opponent at 4 mines or more before turn 120", [g for g in G if (first_mines(g, 4) or 999) < 120]),
                     ("the other games", [g for g in G if (first_mines(g, 4) or 999) >= 120])):
        c = Counter(g["cls"] for g in gs)
        L.append("  %-48s %3d games, won %4.1f %%, deaths %2d (%4.1f %%), lost races %2d, kills %2d; the opponent's rating %.2f; own towers at turn 100 %.1f"
                 % (name, len(gs), 100 * mean(g["won"] for g in gs), c["death"], 100.0 * c["death"] / len(gs), c["lost race"], c["kill"], mean(g["rating"] for g in gs),
                    mean(at(g["us"], 100, "T") for g in gs if g["n"] > 100)))
    gate = Counter()
    opened = 0
    for g in G:
        o = False
        for r, q in zip(g["us"], g["op"]):
            if int(r["t"]) < 30 or f(q["M"]) < 4 or int(f(r["T"])) >= 6:
                continue
            o = True
            st = "threat" if f(r["k250"]) > 0 else "hold" if f(r["k500"]) > 0 else "clear"
            gate[st] += 1
            if st != "threat" and f(r["covFree"]) > 0 and f(r["nearCovFree"]) < 220:
                gate[st + " with a covered free site within 220"] += 1
        opened += o
    L.append("  turns from 30 on with the opponent at 4 mines or more and fewer than 6 own towers: in %d games, %.1f a game there: %s"
             % (opened, sum(gate[k] for k in ("threat", "hold", "clear")) / opened, ", ".join("%s %.1f" % (k, v / opened) for k, v in gate.most_common())))

    L += ["", "== 10. v19: the second tower's distance from the first and the first waves (the centres' distance at the second tower's build)"]
    rows = []
    for g in G:
        tb = [e for e in g["ev"] if e["event"] == "built" and e["kind"].startswith("TOWER")]
        if len(tb) >= 2:
            rows.append((math.hypot(f(tb[0]["x"]) - f(tb[1]["x"]), f(tb[0]["y"]) - f(tb[1]["y"])), sum(f(r["kd"]) for r in g["us"][25:50]), g["won"]))
    L.append("  quartiles %s" % " / ".join("%.0f" % x for x in quart([r[0] for r in rows])))
    for lo, hi in ((0, 250), (250, 300), (300, 350), (350, 420), (420, 9999)):
        rs = [r for r in rows if lo <= r[0] < hi]
        if rs:
            L.append("  %s apart: %3d games, HP to knights on turns 25-49 %.2f, won %.0f %%"
                     % ("%d-%d" % (lo, hi) if hi < 9999 else "%d or more" % lo, len(rs), mean(r[1] for r in rs), 100 * mean(r[2] for r in rs)))

    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
