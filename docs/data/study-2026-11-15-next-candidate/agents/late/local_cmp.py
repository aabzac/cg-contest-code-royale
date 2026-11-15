"""The late-game measures side by side: the arena (v17, v16) and the local probes (v17 and v16 against rival1, rival, field, v16).
Usage: python -B -I local_cmp.py"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean, se, prop_se
from late import is_topup, t_open, cause_low

NAMES = ["v17", "v16", "local-v17-vs-rival1", "local-v16-vs-rival1", "local-v17-vs-rival", "local-v17-vs-field", "local-v17-vs-v16", "local-v16-vs-v16"]


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else float("nan")


def row(name):
    G = load(name)
    n = len(G)
    gs = list(G.values())
    dead = [g for g in gs if g["m"]["dead"]]
    gi = [g for g in gs if any(r["eGiants"] > 0 for r in g["us"])]
    out = {"name": name, "n": n}
    out["won%"] = 100.0 * sum(1 for g in gs if g["m"]["won"]) / n
    out["death%"] = 100.0 * len(dead) / n
    out["deathTurnMed"] = q([g["m"]["n"] - 1 for g in dead], 0.5)
    out["deaths t50-149 / 150-199 / 200-249"] = "%d/%d/%d" % (sum(1 for g in dead if 50 <= g["m"]["n"] - 1 < 150), sum(1 for g in dead if 150 <= g["m"]["n"] - 1 < 200), sum(1 for g in dead if g["m"]["n"] - 1 >= 200))
    out["lostRace%"] = 100.0 * sum(1 for g in gs if g["m"]["race"] and not g["m"]["won"]) / n
    lr = [g for g in gs if g["m"]["race"] and not g["m"]["won"]]
    lb = [g for g in lr if (t_open(g["us"], g["op"]) is None or t_open(g["us"], g["op"]) >= 50)]
    out["lateBleed% of lost races"] = 100.0 * len(lb) / max(1, len(lr))
    out["giants%"] = 100.0 * len(gi) / n
    out["g1 median"] = q([next(r["t"] for r in g["us"] if r["eGiants"] > 0) for g in gi], 0.5) if gi else float("nan")
    out["giants released/giant game"] = mean(sum(w["barracks"] for w in g["wv"] if w["us"] == 0 and w["type"] == "G") for g in gi) if gi else 0
    out["won% giants / none"] = "%.0f / %.0f" % (100.0 * mean(1 if g["m"]["won"] else 0 for g in gi) if gi else float("nan"), 100.0 * mean(1 if g["m"]["won"] else 0 for g in gs if g not in gi) if len(gi) < n else float("nan"))
    out["death% giants / none"] = "%.0f / %.0f" % (100.0 * mean(1 if g["m"]["dead"] else 0 for g in gi) if gi else float("nan"), 100.0 * mean(1 if g["m"]["dead"] else 0 for g in gs if g not in gi) if len(gi) < n else float("nan"))
    out["towers lost to giants/giant game"] = mean(sum(1 for e in g["ev"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant") for g in gi) if gi else 0
    out["income t100 ours/theirs"] = "%.2f / %.2f" % (mean(g["us"][100]["income"] for g in gs if len(g["us"]) > 100), mean(g["op"][100]["income"] for g in gs if len(g["op"]) > 100))
    out["income t100 in giant games ours/theirs"] = ("%.2f / %.2f" % (mean(g["us"][100]["income"] for g in gi if len(g["us"]) > 100), mean(g["op"][100]["income"] for g in gi if len(g["op"]) > 100))) if gi else "-"
    out["income t150 in giant games ours/theirs"] = ("%.2f / %.2f" % (mean(g["us"][150]["income"] for g in gi if len(g["us"]) > 150), mean(g["op"][150]["income"] for g in gi if len(g["op"]) > 150))) if gi else "-"
    out["enemy knights released t50+/game"] = mean(sum(4 * w["barracks"] for w in g["wv"] if w["us"] == 0 and w["type"] == "K" and w["t"] >= 50) for g in gs)
    out["kd t50+ /game"] = mean(sum(r["kd"] for r in g["us"] if r["t"] >= 50) for g in gs)
    out["kd t50-99 / 100-149 / 150-199 / 200-249"] = " / ".join("%.1f" % mean(sum(r["kd"] for r in g["us"] if a <= r["t"] < b) for g in gs) for a, b in ((50, 100), (100, 150), (150, 200), (200, 250)))
    low_t, low_kd, low_g = [], [], []
    for g in gs:
        cz = cause_low(g["us"], g["ev"])
        low_t.append(len(cz))
        low_kd.append(sum(g["us"][t]["kd"] for t in cz))
        low_g.append(sum(g["us"][t]["kd"] for t, c in cz.items() if c == "giant"))
    out["T<=2 turns t50+ /game"] = mean(low_t)
    out["kd on T<=2 turns /game (giant-caused)"] = "%.2f (%.2f)" % (mean(low_kd), mean(low_g))
    out["top-ups t50+ /game (700+, 790+)"] = "%.1f (%.1f, %.1f)" % (mean(sum(1 for r in g["us"] if r["t"] >= 50 and is_topup(r)) for g in gs), mean(sum(1 for r in g["us"] if r["t"] >= 50 and is_topup(r) and r["touchHp"] >= 700) for g in gs),
                                                              mean(sum(1 for r in g["us"] if r["t"] >= 50 and is_topup(r) and r["touchHp"] >= 790) for g in gs))
    out["towers melted t50+ /game"] = mean(sum(1 for e in g["ev"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "melt" and e["t"] >= 50) for g in gs)
    al = [g for g in gs if len(g["us"]) > 200]
    tr = [g for g in al if g["us"][200]["hp"] < g["op"][200]["hp"]]
    ld = [g for g in al if g["us"][200]["hp"] > g["op"][200]["hp"]]
    out["trail at t200: % of alive, won%"] = "%.0f, %.0f" % (100.0 * len(tr) / max(1, len(al)), 100.0 * mean(1 if g["m"]["won"] else 0 for g in tr) if tr else float("nan"))
    out["lead at t200 and lost: n (% of leads)"] = "%d (%.1f)" % (sum(1 for g in ld if not g["m"]["won"]), 100.0 * mean(0 if g["m"]["won"] else 1 for g in ld) if ld else float("nan"))
    out["cover on contact turns t50+ (mean; share <=1)"] = "%.2f; %.0f %%" % (mean(r["towersCov"] for g in gs for r in g["us"] if r["t"] >= 50 and r["k250"] > 0), 100.0 * mean(1 if r["towersCov"] <= 1 else 0 for g in gs for r in g["us"] if r["t"] >= 50 and r["k250"] > 0))
    return out


def main():
    rows = [row(nm) for nm in NAMES]
    keys = [k for k in rows[0] if k not in ("name",)]
    print("measure | " + " | ".join(r["name"].replace("local-", "") for r in rows))
    for k in keys:
        cells = []
        for r in rows:
            v = r[k]
            cells.append("%.2f" % v if isinstance(v, float) else str(v))
        print("%s | %s" % (k, " | ".join(cells)))


if __name__ == "__main__":
    main()
