"""Giant games of v17 (and v16): what differs between our wins and our deaths, at the first giant and after; within the
top giant opponents; and what the towers' layout was (the queen's own choices before the giant)."""
import math
import os
import sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L
from deaths import cmd_kind

m = L.mean


def enrich(v):
    g = [r["t"] for r in v["rs"] if r["eGiants"] > 0]
    v["g1"] = g[0] if g else None
    if v["g1"] is None:
        return
    g1 = v["g1"]
    at, th = v["at"], v["th"]
    ev = [e for e in v["events"] if e["us"] == 1 and e["kind"] == "TOWER"]
    # towers standing at g1: sites built before g1 and not lost before g1
    alive = {}
    for e in sorted(ev, key=lambda e: e["t"]):
        if e["t"] >= g1:
            break
        if e["event"] == "built":
            alive[e["site"]] = e
        elif e["site"] in alive and e["cause"] != "rebuilt":
            del alive[e["site"]]
    pts = [(e["x"], e["y"]) for e in alive.values()]
    v["spread"] = m([math.hypot(a[0] - b[0], a[1] - b[1]) for i, a in enumerate(pts) for b in pts[i + 1:]]) if len(pts) >= 2 else None
    v["fwdT"] = m([e["fwd"] for e in alive.values()]) if alive else None
    v["maxFwdT"] = max([e["fwd"] for e in alive.values()]) if alive else None
    v["f"] = {
        "start": v["start"], "g1": g1, "hp": at[g1]["hp"], "ehp": th[g1]["hp"], "T": at[g1]["T"], "thp": at[g1]["thpSum"], "inc": at[g1]["income"], "einc": th[g1]["income"],
        "einc25": th[g1 + 25]["income"] if g1 + 25 in th else None, "inc25": at[g1 + 25]["income"] if g1 + 25 in at else None, "B": at[g1]["B"], "eM": th[g1]["M"], "eT": th[g1]["T"],
        "grel": sum(w["barracks"] for w in v["waves"] if w["us"] == 0 and w["type"] == "G"),
        "krel": sum(w["barracks"] for w in v["waves"] if w["us"] == 0 and w["type"] == "K" and w["t"] >= g1) / max(1.0, (v["last"] - g1) / 25.0),
        "okrel": sum(w["barracks"] for w in v["waves"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= g1) / max(1.0, (v["last"] - g1) / 25.0),
        "lostG": sum(1 for e in ev if e["event"] == "lost" and e["cause"] == "giant"),
        "lostG50": sum(1 for e in ev if e["event"] == "lost" and e["cause"] == "giant" and e["t"] < g1 + 50),
        "spread": v["spread"], "fwdT": v["fwdT"], "maxFwdT": v["maxFwdT"], "gold": at[g1]["gold"], "egold": th[g1]["gold"], "eB": th[g1]["B"],
        "dealtBefore": sum(r["kd"] + r["td"] for r in v["ts"] if r["t"] < g1), "lostBefore": sum(r["kd"] for r in v["rs"] if r["t"] < g1),
    }


def table(lab, groups):
    keys = ("start", "g1", "hp", "ehp", "T", "thp", "spread", "fwdT", "maxFwdT", "inc", "einc", "inc25", "einc25", "gold", "egold", "B", "eB", "eM", "eT", "grel", "krel", "okrel", "lostG50", "lostG", "dealtBefore", "lostBefore")
    print(lab)
    print("    %-12s" % "" + " ".join("%-18s" % ("%s n=%d" % (g, len(x))) for g, x in groups))
    for k in keys:
        print("    %-12s" % k + " ".join("%-18s" % ("%.2f (SE %.2f)" % (m([v["f"][k] for v in x]), L.se([v["f"][k] for v in x if v["f"][k] is not None]))) for g, x in groups))


def main():
    for n in ("v17", "v16"):
        gs = L.load(n)
        for v in gs:
            enrich(v)
        gg = [v for v in gs if v["g1"] is not None]
        print("=" * 110)
        table("%s giant games" % n, (("wins", [v for v in gg if v["won"]]), ("deaths", [v for v in gg if v["cls"] == "lost death"]), ("lost races", [v for v in gg if v["cls"] == "lost race"])))
        top = ("Temba", "IFleeXyZz", "PACO_SponQy", "yoyo_305", "ChuOkupai", "PACO_Adel-Le-bogoss-du-59", "YALOKGAR", "cdurbin")
        tg = [v for v in gg if v["opp"] in top]
        table("%s giant games against the 8 regular giant players" % n, (("wins", [v for v in tg if v["won"]]), ("deaths", [v for v in tg if v["cls"] == "lost death"])))
        # logit death within giant games
        X = [[1.0, v["rating"] - 21.0, (v["f"]["einc"] - 7) / 3.0, (v["f"]["g1"] - 95) / 30.0, (v["f"]["T"] - 4.0), (v["f"]["hp"] - v["f"]["ehp"]) / 10.0] for v in gg]
        y = [1 if v["cls"] == "lost death" else 0 for v in gg]
        b, se = L.logit_fit(X, y)
        print("  %s giant games (n=%d): logit death ~ rating %+.2f (%.2f) + enemy income at g1 /3 %+.2f (%.2f) + first giant turn /30 %+.2f (%.2f) + our towers at g1 %+.2f (%.2f) + HP lead /10 %+.2f (%.2f)" % (
            n, len(gg), b[1], se[1], b[2], se[2], b[3], se[3], b[4], se[4], b[5], se[5]))
        # early giants
        for lab, g in (("first giant before turn 100", [v for v in gg if v["g1"] < 100]), ("turn 100-149", [v for v in gg if 100 <= v["g1"] < 150]), ("turn 150+", [v for v in gg if v["g1"] >= 150])):
            c = Counter(v["cls"] for v in g)
            print("    %-28s n=%2d wins %d deaths %d lost races %d | towers lost to giants %.1f" % (lab, len(g), sum(v["won"] for v in g), c["lost death"], c["lost race"], m([v["f"]["lostG"] for v in g])))


if __name__ == "__main__":
    main()
