"""Raw per-death table (v17 and v16): the 60 turns before the death."""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L

W = 60


def feat(v):
    D = v["last"]
    at, th = v["at"], v["th"]
    f = {"gid": v["gid"], "D": D, "start": v["start"], "rating": v["rating"], "opp": v["opp"], "seat": v["seat"], "upload": v["upload"]}
    lo = max(0, D - W)
    win = [at[t] for t in range(lo, D + 1) if t in at]
    f["hpS"] = [at[max(0, D - k)]["hp"] for k in (60, 45, 30, 15, 5)]
    f["TS"] = [at[max(0, D - k)]["T"] for k in (60, 45, 30, 15, 5, 0)]
    f["thpS"] = [at[max(0, D - k)]["thpSum"] for k in (60, 45, 30, 15, 5, 0)]
    f["maxT"] = max(r["T"] for r in v["rs"])
    f["T50"] = at[50]["T"] if 50 in at else None
    f["T100"] = at[100]["T"] if 100 in at else None
    ev = [e for e in v["events"] if e["us"] == 1]
    lostT = [e for e in ev if e["event"] == "lost" and e["kind"] == "TOWER"]
    f["lostW"] = Counter(e["cause"] for e in lostT if lo <= e["t"] <= D)
    f["lostAll"] = Counter(e["cause"] for e in lostT)
    f["builtTW"] = sum(1 for e in ev if e["event"] == "built" and e["kind"] == "TOWER" and lo <= e["t"] <= D)
    g = [r["t"] for r in v["rs"] if r["eGiants"] > 0]
    f["g1"] = g[0] if g else None
    f["gTurnsW"] = sum(1 for r in win if r["eGiants"] > 0)
    f["gMax"] = max(r["eGiants"] for r in v["rs"])
    f["gRel"] = sum(w["barracks"] for w in v["waves"] if w["us"] == 0 and w["type"] == "G")
    f["incU"] = [at[max(0, D - k)]["income"] for k in (60, 30, 0)]
    f["incE"] = [th[max(0, D - k)]["income"] if max(0, D - k) in th else None for k in (60, 30, 0)]
    f["inc100"] = (at[100]["income"], th[100]["income"]) if 100 in at and 100 in th else None
    kw = [w for w in v["waves"] if w["us"] == 0 and w["type"] == "K"]
    f["kRel"] = [sum(w["barracks"] for w in kw if D - a < w["t"] <= D - b) for a, b in ((75, 50), (50, 25), (25, 0))]
    f["kRelAll"] = sum(w["barracks"] for w in kw)
    f["ourK"] = [sum(w["barracks"] for w in v["waves"] if w["us"] == 1 and w["type"] == "K" and D - a < w["t"] <= D - b) for a, b in ((75, 50), (50, 25), (25, 0))]
    con = [r for r in win if r["k250"] > 0]
    f["con"] = len(con)
    f["conCov"] = sum(1 for r in con if r["towersCov"] >= 1)
    f["kdByCov"] = [sum(r["kd"] for r in win if min(3, r["towersCov"]) == c) for c in range(4)]
    f["kdW"] = sum(r["kd"] for r in win)
    f["tdW"] = sum(r["td"] for r in win)
    f["kd15"] = sum(r["kd"] for r in win if r["t"] > D - 15)
    f["kd30"] = sum(r["kd"] for r in win if r["t"] > D - 30)
    f["kHpMax"] = max(r["kHpSum500"] for r in win)
    f["eKmax"] = max(r["eKnights"] for r in win)
    c = Counter()
    for r in win:
        if r["cmd"] == "M":
            c["move"] += 1
        elif r["cmd"] == "W":
            c["wait"] += 1
        else:
            w = r["what"]
            if w == "TOWER":
                c["topup" if r["targetKind"] == "T" else "newT"] += 1
                if r["targetKind"] == "T" and r["touch"] == r["site"] and r["touchHp"] >= 700:
                    c["deadTop"] += 1
            elif w == "MINE":
                c["mine"] += 1
            else:
                c["barr"] += 1
    f["cmd"] = c
    f["gold"] = at[D]["gold"]
    f["goldMaxW"] = max(r["gold"] for r in win)
    f["B"] = at[D]["B"]
    f["M"] = [at[max(0, D - k)]["M"] for k in (60, 30, 0)]
    f["eHp"] = th[D]["hp"] if D in th else None
    f["hpGap100"] = (at[100]["hp"] - th[100]["hp"]) if 100 in at and 100 in th else None
    f["hpGapW"] = at[lo]["hp"] - th[lo]["hp"] if lo in th else None
    f["covFree"] = [at[max(0, D - k)]["covFree"] for k in (60, 30, 0)]
    return f


def main():
    for n in ("v17", "v16"):
        gs = [v for v in L.load(n) if v["cls"] == "lost death"]
        gs.sort(key=lambda v: v["last"])
        print("=" * 60, n, len(gs), "deaths")
        for v in gs:
            f = feat(v)
            print("%d D=%3d st=%3d r=%.1f %-14s | hp %s | T %s maxT %d | thp %s | lostW %s all %s builtW %d | g1 %s gTW %d gRel %d | incU %s incE %s | eK rel %s (all %d) ourK %s | con %d cov %d kdByCov %s kdW %d td %d kd30 %d kd15 %d | kHpMax %d eKmax %d | cmd %s | gold %d (max %d) B %d M %s | eHp %s gapW %s covFree %s" % (
                f["gid"], f["D"], f["start"], f["rating"], f["opp"][:14], f["hpS"], f["TS"], f["maxT"], f["thpS"], dict(f["lostW"]), dict(f["lostAll"]), f["builtTW"],
                f["g1"], f["gTurnsW"], f["gRel"], f["incU"], f["incE"], f["kRel"], f["kRelAll"], f["ourK"], f["con"], f["conCov"], f["kdByCov"], f["kdW"], f["tdW"], f["kd30"], f["kd15"],
                f["kHpMax"], f["eKmax"], dict(f["cmd"]), f["gold"], f["goldMaxW"], f["B"], f["M"], f["eHp"], f["hpGapW"], f["covFree"]))


if __name__ == "__main__":
    main()
