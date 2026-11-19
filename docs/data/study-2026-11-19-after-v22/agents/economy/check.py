"""Does econ_state.py rebuild the sites the probe saw? Every turn of the play's 696 games, both seats.

Usage (from the repository root of the worktree): python -B -I docs/data/study-2026-11-19-after-v22/agents/economy/check.py OUT.txt

Compared on the state before each turn with the probe's turn row of the seat: the income (the own mines' summed rate),
the own mines and towers, the towers' summed HP (thpSum; a giant's blows are not rebuilt, so the games with a giant are
counted apart), the covered free gold sites (covFreeGold: free, outside the enemy towers' ranges, inside an own tower's
range, gold left), and the gold flow (gold at t+1 = gold at t - the trainings started at t + what the mines paid at t).
Also the map: each built event's site position, maximum rate and gold (the probe's gold is after the build turn's pay).
"""
import importlib.util
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.dirname(os.path.dirname(HERE))
_s = importlib.util.spec_from_file_location("v22_play", os.path.join(STUDY, "play.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
_e = importlib.util.spec_from_file_location("econ_state", os.path.join(HERE, "econ_state.py"))
E = importlib.util.module_from_spec(_e)
_e.loader.exec_module(E)

PROBES = {"v20": "replays/study/gold-v20-2026-11-17/probe-v20", "v21": "replays/study/gold-v21-2026-11-18/probe-v21",
          "v22": "replays/study/gold-v22-2026-11-19/probe-v22"}


def load():
    games = P.play()
    sd = E.seeds(P.A.VERSIONS)
    evs, wvs = {}, {}
    for ver, pr in PROBES.items():
        evs[ver] = E.events(pr)
        wvs[ver] = E.waves(pr)
    return games, sd, evs, wvs


def main():
    out = sys.argv[1]
    games, sd, evs, wvs = load()
    c = Counter()
    bad_games = Counter()
    for g in games:
        gid, us = g["gid"], g["seat"]
        rows = {us: g["ts"], 1 - us: g["op"]}
        ev = {p: evs[g["ver"]].get((gid, p), []) for p in (0, 1)}
        wv = {p: wvs[g["ver"]].get((gid, p), []) for p in (0, 1)}
        giant = bool(g["giants"])
        sx, sy, sr, g0, maxm = E.mapgen(sd[gid])
        for p in (0, 1):
            for e in ev[p]:
                if e["event"] != "built":
                    continue
                i = int(e["site"])
                c["built events"] += 1
                c["built: position exact"] += int(abs(sx[i] - float(e["x"])) < 0.5 and abs(sy[i] - float(e["y"])) < 0.5)
                c["built: maxMine exact"] += int(maxm[i] == int(e["maxMine"]))
        spend = {p: Counter() for p in (0, 1)}
        for p in (0, 1):
            for w in wv[p]:
                spend[p][int(w["t"])] += E.COST[w["type"]] * int(w["barracks"])
        pre = {}

        def hook(t, st):
            for p in (0, 1):
                r = rows[p][t]
                inc = sum(st["rate"][i] for i in range(24) if st["typ"][i] == "M" and st["own"][i] == p)
                nm = sum(1 for i in range(24) if st["typ"][i] == "M" and st["own"][i] == p)
                nt = sum(1 for i in range(24) if st["typ"][i] == "T" and st["own"][i] == p)
                thp = sum(st["hp"][i] for i in range(24) if st["typ"][i] == "T" and st["own"][i] == p)
                mine_t, foe_t = E.towers_of(st, p), E.towers_of(st, 1 - p)
                cfg = sum(1 for i in range(24) if st["typ"][i] == "F" and st["gold"][i] > 0 and not E.covered(st["x"][i], st["y"][i], foe_t)
                          and E.covered(st["x"][i], st["y"][i], mine_t))
                c["turns"] += 1
                ok = True
                for name, a, b in (("income", inc, int(r["income"])), ("mines", nm, int(r["M"])), ("towers", nt, int(r["T"]))):
                    if a == b:
                        c[name + " exact"] += 1
                    else:
                        ok = False
                if giant:
                    c["turns, games with a giant"] += 1
                    c["towers' HP exact, games with a giant"] += int(thp == int(r["thpSum"]))
                    c["covFreeGold exact, games with a giant"] += int(cfg == int(r["covFreeGold"]))
                else:
                    c["turns, games without a giant"] += 1
                    c["towers' HP exact, games without a giant"] += int(thp == int(r["thpSum"]))
                    c["covFreeGold exact, games without a giant"] += int(cfg == int(r["covFreeGold"]))
                if not ok:
                    bad_games[gid] += 1
                pre[(p, t)] = int(r["gold"])
        res = E.replay(sd[gid], rows, ev, wv, hook)
        for p in (0, 1):
            for t in range(res["nT"] - 1):
                if (p, t + 1) not in pre:
                    continue
                c["gold flow turns"] += 1
                c["gold flow exact"] += int(pre[(p, t + 1)] == pre[(p, t)] - spend[p][t] + res["mined"][p][t])
    L = ["The rebuilt sites against the probe (check.py): %d games, %d seat-turns" % (len(games), c["turns"])]
    L.append("  built events %d: the position exact in %d, the maximum rate in %d" % (c["built events"], c["built: position exact"], c["built: maxMine exact"]))
    for k in ("income", "mines", "towers"):
        L.append("  %-8s exact on %d of %d seat-turns (%.3f %%)" % (k, c[k + " exact"], c["turns"], 100.0 * c[k + " exact"] / c["turns"]))
    for cls in ("without a giant", "with a giant"):
        n = c["turns, games " + cls]
        L.append("  games %s: the towers' HP exact on %d of %d seat-turns (%.2f %%), the covered free gold sites on %d (%.2f %%)" % (
            cls, c["towers' HP exact, games " + cls], n, 100.0 * c["towers' HP exact, games " + cls] / max(1, n),
            c["covFreeGold exact, games " + cls], 100.0 * c["covFreeGold exact, games " + cls] / max(1, n)))
    L.append("  the gold flow exact on %d of %d seat-turns (%.3f %%)" % (c["gold flow exact"], c["gold flow turns"], 100.0 * c["gold flow exact"] / c["gold flow turns"]))
    L.append("  games with a mismatch of income, mines or towers: %d (%s)" % (len(bad_games), ", ".join("%d: %d" % kv for kv in bad_games.most_common(8))))
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
