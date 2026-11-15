"""Every death of v17 (36) and v16 (52): the 60 turns before the death turn D. Output: a row per death and class counts.
Usage: python -B -I deaths.py"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean, se, boot_ci, boot_diff, prop_se

W = 60


def feat(g):
    us, op, ev, wv, m = g["us"], g["op"], g["ev"], g["wv"], g["m"]
    D = us[-1]["t"]
    a = max(0, D - W + 1)
    win = [r for r in us if r["t"] >= a]
    f = {"D": D, "rating": m["rating"], "opp": m["opp"], "up": m["upload"], "start": m["startHp"]}
    def at(t, k, rows=us):
        t = max(0, min(t, len(rows) - 1))
        return rows[t][k]
    for lag in (60, 30, 10, 0):
        f["hp-%d" % lag] = at(D - lag, "hp")
        f["T-%d" % lag] = at(D - lag, "T")
        f["thp-%d" % lag] = at(D - lag, "thpSum")
        f["inc-%d" % lag] = at(D - lag, "income")
        f["oinc-%d" % lag] = at(D - lag, "income", op)
        f["ohp-%d" % lag] = at(D - lag, "hp", op)
    f["maxT"] = max(r["T"] for r in us)
    f["maxTturn"] = next(r["t"] for r in us if r["T"] == f["maxT"])
    f["M-30"] = at(D - 30, "M")
    f["B-30"] = at(D - 30, "B")
    # towers lost
    lost = [e for e in ev if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] != "rebuilt"]
    f["lostG"] = sum(1 for e in lost if e["cause"] == "giant")
    f["lostM"] = sum(1 for e in lost if e["cause"] == "melt")
    f["lostG_w"] = sum(1 for e in lost if e["cause"] == "giant" and e["t"] >= a)
    f["lostM_w"] = sum(1 for e in lost if e["cause"] == "melt" and e["t"] >= a)
    f["lostG_pre"] = f["lostG"] - f["lostG_w"]
    built_w = [e for e in ev if e["us"] == 1 and e["event"] == "built" and e["kind"] == "TOWER" and e["cause"] == "free" and e["t"] >= a]
    f["builtT_w"] = len(built_w)
    # giants
    gt = [r["t"] for r in us if r["eGiants"] > 0]
    f["g1"] = gt[0] if gt else -1
    f["gTurns_w"] = sum(1 for r in win if r["eGiants"] > 0)
    f["gMax"] = max(r["eGiants"] for r in us)
    f["gRel"] = sum(w["barracks"] for w in wv if w["us"] == 0 and w["type"] == "G")
    f["aRel"] = sum(w["barracks"] for w in wv if w["us"] == 0 and w["type"] == "A")
    # knights released by the enemy in the window per 25 turns (4 a barracks) and ours
    kr = [0, 0, 0]
    for w in wv:
        if w["us"] == 0 and w["type"] == "K" and a <= w["t"] <= D:
            kr[min(2, (w["t"] - a) // 25)] += 4 * w["barracks"]
    f["kRel"] = kr
    f["kRelSum"] = sum(kr)
    f["ourRel_w"] = sum(4 * w["barracks"] for w in wv if w["us"] == 1 and w["type"] == "K" and a <= w["t"] <= D)
    f["kRelGame"] = sum(4 * w["barracks"] for w in wv if w["us"] == 0 and w["type"] == "K")
    f["ourRelGame"] = sum(4 * w["barracks"] for w in wv if w["us"] == 1 and w["type"] == "K")
    # contact and cover
    con = [r for r in win if r["k250"] > 0]
    f["con"] = len(con)
    f["conCov"] = sum(1 for r in con if r["qCov"] == 1)
    f["covMean"] = mean(r["towersCov"] for r in con) if con else float("nan")
    f["kd_w"] = sum(r["kd"] for r in win)
    f["td_w"] = sum(r["td"] for r in win)
    f["kd_cov0"] = sum(r["kd"] for r in win if r["towersCov"] == 0)
    f["kd_cov1"] = sum(r["kd"] for r in win if r["towersCov"] == 1)
    f["kd_cov2"] = sum(r["kd"] for r in win if r["towersCov"] == 2)
    f["kd_cov3"] = sum(r["kd"] for r in win if r["towersCov"] >= 3)
    f["kd_B"] = sum(r["kd"] for r in win if r["cmd"] == "B")
    f["kd_M"] = sum(r["kd"] for r in win if r["cmd"] == "M")
    f["kd_Bfree"] = sum(r["kd"] for r in win if r["cmd"] == "B" and r["targetKind"] == "F")
    f["kd_Btow"] = sum(r["kd"] for r in win if r["cmd"] == "B" and r["targetKind"] == "T")
    f["kd_eTow"] = sum(r["kd"] for r in win if r["eTow"] > 0)
    f["k250max"] = max(r["k250"] for r in win)
    f["khp250max"] = max(r["kHpSum250"] for r in win)
    f["eKmax"] = max(r["eKnights"] for r in win)
    # the largest loss in any 15-turn span of the window
    best = 0
    for i in range(len(win)):
        s = sum(r["kd"] for r in win[i:i + 15])
        best = max(best, s)
    f["kd15"] = best
    f["kdLast15"] = sum(r["kd"] for r in win[-15:])
    f["hp-15"] = at(D - 14, "hp")
    # low towers while she pumps
    f["lowMean"] = mean(r["towersLow"] for r in win)
    f["thpPerT-30"] = (f["thp-30"] / f["T-30"]) if f["T-30"] else 0
    # command mix in the window
    f["nB_T"] = sum(1 for r in win if r["cmd"] == "B" and r["targetKind"] == "T")
    f["nB_T700"] = sum(1 for r in win if r["cmd"] == "B" and r["targetKind"] == "T" and r["touchKind"] == "T" and r["touchHp"] >= 700 and r["site"] == r["touch"])
    f["nB_F"] = sum(1 for r in win if r["cmd"] == "B" and r["targetKind"] == "F")
    f["nB_M"] = sum(1 for r in win if r["cmd"] == "B" and r["targetKind"] == "M")
    f["nM"] = sum(1 for r in win if r["cmd"] == "M")
    f["ahead100"] = (at(100, "hp") - at(100, "hp", op)) if D >= 100 else None
    f["gold-30"] = at(D - 30, "gold")
    f["ogold-30"] = at(D - 30, "gold", op)
    return f


def classify(f):
    """Mechanism of a death, first rule that matches (definitions printed below)."""
    kd = max(1, f["kd_w"])
    # 1 giants broke the line: two or more towers lost to giants before the death (anywhere), and the towers at D-10 fewer than the peak by 2+
    if f["lostG"] >= 3 or (f["lostG"] >= 2 and f["T-10"] <= f["maxT"] - 2):
        return "G giants broke the line (3+ towers lost to giants, or 2 and the line down by 2+)"
    if f["maxT"] <= 2:
        return "N never had a line (max 2 towers)"
    if f["kd_cov0"] / kd >= 0.4:
        return "O off cover (40 %+ of the HP lost with no own tower covering her)"
    if f["lostM"] >= 2 and f["T-10"] <= f["maxT"] - 2:
        return "M towers melted (2+ lost to melt, line down by 2+)"
    if f["kd15"] >= 0.6 * f["hp-60"] and f["kd15"] >= 25:
        return "W one wave (60 %+ of the HP at D-60 and 25+ HP inside 15 turns)"
    return "P out-produced under a standing line"


def main():
    out = {}
    for v in ("v17", "v16"):
        G = load(v)
        rows = []
        for gid, g in G.items():
            if not g["m"]["dead"]:
                continue
            f = feat(g)
            f["gid"] = gid
            f["cls"] = classify(f)
            rows.append(f)
        rows.sort(key=lambda f: (f["cls"], f["D"]))
        out[v] = rows
        print("\n===== %s: %d deaths =====" % (v, len(rows)))
        hdr = "gid        up D   rat  st | hp60 hp30 hp10 | T60 T30 T10 T0 maxT | thp30 thp10 | lostG lostM(w) bltW | g1  gRel | inc60 oinc60 inc30 oinc30 | kRel25x3  our | con cov%% covMean | kd: c0 c1 c2 c3+ | B(T/F) M | kd15 k250mx | ohp0 | cls"
        print(hdr)
        for f in rows:
            print("%d %d %3d %5.1f %3d | %3d %3d %3d | %d %d %d %d %d | %4d %4d | %d %d(%d) %d | %3d %2d | %2d %2d %2d %2d | %s %2d | %2d %3.0f %.1f | %2d %2d %2d %2d | %2d(%2d/%2d) %2d | %2d %2d | %3d | %s" % (
                f["gid"], f["up"], f["D"], f["rating"], f["start"], f["hp-60"], f["hp-30"], f["hp-10"],
                f["T-60"], f["T-30"], f["T-10"], f["T-0"], f["maxT"], f["thp-30"], f["thp-10"],
                f["lostG"], f["lostM"], f["lostM_w"], f["builtT_w"], f["g1"], f["gRel"],
                f["inc-60"], f["oinc-60"], f["inc-30"], f["oinc-30"], "/".join(map(str, f["kRel"])), f["ourRel_w"],
                f["con"], 100.0 * f["conCov"] / max(1, f["con"]), f["covMean"],
                f["kd_cov0"], f["kd_cov1"], f["kd_cov2"], f["kd_cov3"], f["kd_B"], f["kd_Btow"], f["kd_Bfree"], f["kd_M"],
                f["kd15"], f["k250max"], f["ohp-0"], f["cls"][:1]))
    print("\n===== classes =====")
    cls = sorted(set(f["cls"] for v in out for f in out[v]))
    for c in cls:
        a = [f for f in out["v16"] if f["cls"] == c]
        b = [f for f in out["v17"] if f["cls"] == c]
        # difference of shares of 270 games with a bootstrap over games (binary indicators)
        xa = [1] * len(a) + [0] * (270 - len(a))
        xb = [1] * len(b) + [0] * (270 - len(b))
        lo, hi = boot_diff(xa, xb)
        print("%-70s v16 %2d (%.1f %%)  v17 %2d (%.1f %%)  diff %+.1f pp (%+.1f..%+.1f)" % (c, len(a), len(a) / 2.7, len(b), len(b) / 2.7, (len(b) - len(a)) / 2.7, 100 * lo, 100 * hi))
    for v in ("v16", "v17"):
        print("\n--- %s class means ---" % v)
        print("class n | D | rating | hp60 | T30 T10 maxT | thp30 | lostG lostM | income us/opp at D-30 | kRel window (enemy/ours) | game releases enemy/ours | contact turns, covered %, mean cover | kd by cover 0/1/2/3+ | kd on B(T top-up)/B(free)/M | giants in game % | ahead at t100 %")
        for c in cls:
            b = [f for f in out[v] if f["cls"] == c]
            if not b:
                continue
            n = len(b)
            ah = [f["ahead100"] for f in b if f["ahead100"] is not None]
            print("%s n=%d | %.0f | %.1f | %.0f | %.1f %.1f %.1f | %.0f | %.1f %.1f | %.1f/%.1f | %.1f/%.1f | %.1f/%.1f | %.1f, %.0f %%, %.2f | %.1f/%.1f/%.1f/%.1f | %.1f/%.1f/%.1f | %.0f %% | %.0f %% (n %d)" % (
                c[:1], n, mean(f["D"] for f in b), mean(f["rating"] for f in b), mean(f["hp-60"] for f in b),
                mean(f["T-30"] for f in b), mean(f["T-10"] for f in b), mean(f["maxT"] for f in b), mean(f["thp-30"] for f in b),
                mean(f["lostG"] for f in b), mean(f["lostM"] for f in b), mean(f["inc-30"] for f in b), mean(f["oinc-30"] for f in b),
                mean(f["kRelSum"] for f in b), mean(f["ourRel_w"] for f in b), mean(f["kRelGame"] for f in b), mean(f["ourRelGame"] for f in b),
                mean(f["con"] for f in b), 100.0 * sum(f["conCov"] for f in b) / max(1, sum(f["con"] for f in b)), mean(f["covMean"] for f in b),
                mean(f["kd_cov0"] for f in b), mean(f["kd_cov1"] for f in b), mean(f["kd_cov2"] for f in b), mean(f["kd_cov3"] for f in b),
                mean(f["kd_Btow"] for f in b), mean(f["kd_Bfree"] for f in b), mean(f["kd_M"] for f in b),
                100.0 * sum(1 for f in b if f["g1"] >= 0) / n, 100.0 * sum(1 for x in ah if x > 0) / max(1, len(ah)), len(ah)))
    import pickle
    pickle.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "deaths.pkl"), "wb"))


if __name__ == "__main__":
    main()
