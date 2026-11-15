"""Enemy giants in v17's (and v16's) Gold games: share, result at equal rating, what they destroy and what our queen does.
Usage: python -B -I giants.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean, se, boot_ci, boot_diff, prop_se, logit_fit

SCALE = 3.136
R = {"v16": 21.89, "v17": 22.89}


def q(xs, p):
    xs = sorted(xs)
    if not xs:
        return float("nan")
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def gfeat(g):
    us, op, ev, wv, m = g["us"], g["op"], g["ev"], g["wv"], g["m"]
    gt = [r["t"] for r in us if r["eGiants"] > 0]
    f = {"giants": bool(gt), "won": m["won"], "dead": m["dead"], "race": m["race"], "rating": m["rating"], "n": m["n"], "start": m["startHp"]}
    f["gRel"] = sum(w["barracks"] for w in wv if w["us"] == 0 and w["type"] == "G")
    f["gRelT"] = [w["t"] for w in wv if w["us"] == 0 and w["type"] == "G"]
    f["oppArch"] = sum(w["barracks"] for w in wv if w["us"] == 0 and w["type"] == "A")
    lost = [e for e in ev if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] != "rebuilt"]
    f["lostG"] = sum(1 for e in lost if e["cause"] == "giant")
    f["lostM"] = sum(1 for e in lost if e["cause"] == "melt")
    f["maxT"] = max(r["T"] for r in us)
    f["kdAll"] = sum(r["kd"] for r in us)
    f["kd50"] = sum(r["kd"] for r in us if r["t"] >= 50)
    f["incT100"] = us[100]["income"] if len(us) > 100 else None
    f["oincT100"] = op[100]["income"] if len(op) > 100 else None
    f["incT75"] = us[75]["income"] if len(us) > 75 else None
    f["oincT75"] = op[75]["income"] if len(op) > 75 else None
    if not gt:
        return f
    g1 = gt[0]
    f["g1"] = g1
    f["gTurns"] = len(gt)
    f["gMax"] = max(r["eGiants"] for r in us)
    f["T_g1"] = us[g1]["T"]
    f["thp_g1"] = us[g1]["thpSum"]
    f["hp_g1"] = us[g1]["hp"]
    f["ohp_g1"] = op[g1]["hp"]
    f["inc_g1"] = us[g1]["income"]
    f["oinc_g1"] = op[g1]["income"]
    f["gold_g1"] = us[g1]["gold"]
    f["covFree_g1"] = us[g1]["covFree"]
    f["B_g1"] = us[g1]["B"]
    for d in (25, 50, 75):
        f["T_g1+%d" % d] = us[g1 + d]["T"] if g1 + d < len(us) else None
        f["thp_g1+%d" % d] = us[g1 + d]["thpSum"] if g1 + d < len(us) else None
    lg = sorted(e["t"] for e in lost if e["cause"] == "giant")
    f["firstLost"] = (lg[0] - g1) if lg else None
    f["lostG25"] = sum(1 for t in lg if t < g1 + 25)
    f["lostG50"] = sum(1 for t in lg if t < g1 + 50)
    # the queen's turns while a giant is out
    gr = [r for r in us if r["eGiants"] > 0]
    f["g_topup"] = sum(1 for r in gr if r["cmd"] == "B" and r["targetKind"] == "T" and r["site"] == r["touch"])
    f["g_topup700"] = sum(1 for r in gr if r["cmd"] == "B" and r["targetKind"] == "T" and r["site"] == r["touch"] and r["touchHp"] >= 700)
    f["g_walkT"] = sum(1 for r in gr if r["cmd"] == "B" and r["targetKind"] == "T" and r["site"] != r["touch"])
    f["g_newT"] = sum(1 for r in gr if r["cmd"] == "B" and r["targetKind"] == "F" and r["what"] == "TOWER")
    f["g_mine"] = sum(1 for r in gr if r["cmd"] == "B" and r["what"] == "MINE")
    f["g_barr"] = sum(1 for r in gr if r["cmd"] == "B" and r["what"].startswith("BARRACKS"))
    f["g_move"] = sum(1 for r in gr if r["cmd"] == "M")
    f["g_contact"] = sum(1 for r in gr if r["k250"] > 0)
    f["g_kd"] = sum(r["kd"] for r in gr)
    f["g_gold"] = mean(r["gold"] for r in gr)
    f["g_goldMax"] = max(r["gold"] for r in gr)
    f["g_covFree"] = mean(r["covFree"] for r in gr)
    f["g_nearFree"] = mean(r["nearFree"] for r in gr if r["nearFree"] >= 0)
    f["g_income"] = mean(r["income"] for r in gr)
    f["g_oincome"] = mean(r["income"] for r in op if r["t"] >= g1)
    f["g_T"] = mean(r["T"] for r in gr)
    f["g_cov"] = mean(r["towersCov"] for r in gr if r["k250"] > 0) if f["g_contact"] else float("nan")
    # rebuilt towers after g1 and how long each lives
    built = [e for e in ev if e["us"] == 1 and e["event"] == "built" and e["kind"] == "TOWER" and e["cause"] == "free" and e["t"] >= g1]
    f["builtAfter"] = len(built)
    lives = []
    for b in built:
        end = [e["t"] for e in lost if e["site"] == b["site"] and e["t"] > b["t"]]
        lives.append(((min(end) - b["t"]) if end else None, b["t"]))
    f["lives"] = lives
    f["ourKafter"] = sum(w["barracks"] for w in wv if w["us"] == 1 and w["type"] == "K" and w["t"] >= g1)
    f["ourKgold"] = 80 * f["ourKafter"]
    f["eKafter"] = sum(4 * w["barracks"] for w in wv if w["us"] == 0 and w["type"] == "K" and w["t"] >= g1)
    f["hpLostAfter"] = us[g1]["hp"] - us[-1]["hpAfter"]
    f["ohpLostAfter"] = op[g1]["hp"] - op[-1]["hpAfter"]
    return f


def main():
    pooled = []
    for v in ("v17", "v16"):
        G = load(v)
        F = {gid: gfeat(g) for gid, g in G.items()}
        gg = [f for f in F.values() if f["giants"]]
        ng = [f for f in F.values() if not f["giants"]]
        n = len(F)
        print("\n===== %s =====" % v)
        print("games with enemy giants: %d of %d (%.1f %% +- %.1f); by a G release in waves.csv: %d" % (len(gg), n, 100.0 * len(gg) / n, 100 * prop_se(len(gg), n), sum(1 for f in F.values() if f["gRel"] > 0)))
        for name, grp in (("giants", gg), ("no giants", ng)):
            exp = sum(1 / (1 + math.exp(-(R[v] - f["rating"]) / SCALE)) for f in grp)
            var = sum((lambda p: p * (1 - p))(1 / (1 + math.exp(-(R[v] - f["rating"]) / SCALE))) for f in grp)
            won = sum(1 for f in grp if f["won"])
            print("  %-9s n %3d  rating mean %.2f  won %3d (%.1f %%)  expected at the version's rating %.1f  diff %+.1f (%.1f SD)  deaths %d (%.1f %%)  lost races %d  kd game %.1f  kd from t50 %.1f" % (
                name, len(grp), mean(f["rating"] for f in grp), won, 100.0 * won / len(grp), exp, won - exp, (won - exp) / math.sqrt(var),
                sum(1 for f in grp if f["dead"]), 100.0 * sum(1 for f in grp if f["dead"]) / len(grp), sum(1 for f in grp if f["race"] and not f["won"]),
                mean(f["kdAll"] for f in grp), mean(f["kd50"] for f in grp)))
        X = [[1.0, (f["rating"] - 21) / SCALE, 1.0 if f["giants"] else 0.0] for f in F.values()]
        y = [1.0 if f["won"] else 0.0 for f in F.values()]
        b, s = logit_fit(X, y)
        print("  logit(win) = %.2f + %.2f (rating-21)/%.3f + giants * %.2f (SE %.2f, z %.2f)" % (b[0], b[1], SCALE, b[2], s[2], b[2] / s[2]))
        yd = [1.0 if f["dead"] else 0.0 for f in F.values()]
        b2, s2 = logit_fit(X, yd)
        print("  logit(death) giants coefficient %+.2f (SE %.2f, z %.2f)" % (b2[2], s2[2], b2[2] / s2[2]))
        for f in F.values():
            pooled.append((v, f))
        # the giants' games
        print("  first giant on the board: turn quartiles %d / %d / %d; giants released a game %.2f (max on board mean %.2f); giant turns a game %.0f; opp archers released in %d games" % (
            q([f["g1"] for f in gg], 0.25), q([f["g1"] for f in gg], 0.5), q([f["g1"] for f in gg], 0.75), mean(f["gRel"] for f in gg), mean(f["gMax"] for f in gg), mean(f["gTurns"] for f in gg),
            sum(1 for f in F.values() if f["oppArch"] > 0)))
        print("  at the first giant: our towers %.2f (thpSum %.0f), HP ours %.1f theirs %.1f (we lead in %.0f %%), income ours %.2f theirs %.2f, gold %.0f, barracks %.2f, free sites under our cover %.2f" % (
            mean(f["T_g1"] for f in gg), mean(f["thp_g1"] for f in gg), mean(f["hp_g1"] for f in gg), mean(f["ohp_g1"] for f in gg),
            100.0 * sum(1 for f in gg if f["hp_g1"] > f["ohp_g1"]) / len(gg), mean(f["inc_g1"] for f in gg), mean(f["oinc_g1"] for f in gg), mean(f["gold_g1"] for f in gg),
            mean(f["B_g1"] for f in gg), mean(f["covFree_g1"] for f in gg)))
        for d in (25, 50, 75):
            xs = [f for f in gg if f["T_g1+%d" % d] is not None]
            print("  %d turns later (n %d): towers %.2f (from %.2f at g1 in the same games), thpSum %.0f (from %.0f)" % (d, len(xs), mean(f["T_g1+%d" % d] for f in xs), mean(f["T_g1"] for f in xs), mean(f["thp_g1+%d" % d] for f in xs), mean(f["thp_g1"] for f in xs)))
        fl = [f["firstLost"] for f in gg if f["firstLost"] is not None]
        print("  towers lost to giants a giant game %.2f (melt %.2f); games losing 1+ %d, 2+ %d, 4+ %d; the first one falls %d turns after the first giant (median; quartiles %d, %d; n %d); lost within 25 turns %.2f, within 50 %.2f" % (
            mean(f["lostG"] for f in gg), mean(f["lostM"] for f in gg), sum(1 for f in gg if f["lostG"] >= 1), sum(1 for f in gg if f["lostG"] >= 2), sum(1 for f in gg if f["lostG"] >= 4),
            q(fl, 0.5), q(fl, 0.25), q(fl, 0.75), len(fl), mean(f["lostG25"] for f in gg), mean(f["lostG50"] for f in gg)))
        tot = sum(f["gTurns"] for f in gg)
        print("  our queen on the %d turns with a giant out (%.0f a game): top-up of the touched tower %.1f %% (%.1f %% of all at 700+ HP), walk to an own tower %.1f %%, new tower (BUILD on a free site) %.1f %%, mine %.1f %%, barracks %.1f %%, MOVE %.1f %%; contact turns %.1f %%; kd on them %.1f a game" % (
            tot, tot / len(gg), 100.0 * sum(f["g_topup"] for f in gg) / tot, 100.0 * sum(f["g_topup700"] for f in gg) / tot, 100.0 * sum(f["g_walkT"] for f in gg) / tot,
            100.0 * sum(f["g_newT"] for f in gg) / tot, 100.0 * sum(f["g_mine"] for f in gg) / tot, 100.0 * sum(f["g_barr"] for f in gg) / tot,
            100.0 * sum(f["g_move"] for f in gg) / tot, 100.0 * sum(f["g_contact"] for f in gg) / tot, mean(f["g_kd"] for f in gg)))
        lives = [l for f in gg for (l, t) in f["lives"]]
        dead_l = [l for l in lives if l is not None]
        print("  towers built on a free site after the first giant: %.2f a giant game (%d in all); of them lost later %d (%.0f %%), median life of those %d turns, lost within 5 turns %d, within 10 turns %d, within 20 %d" % (
            mean(f["builtAfter"] for f in gg), len(lives), len(dead_l), 100.0 * len(dead_l) / max(1, len(lives)), q(dead_l, 0.5),
            sum(1 for l in dead_l if l <= 5), sum(1 for l in dead_l if l <= 10), sum(1 for l in dead_l if l <= 20)))
        print("  available while giants are out: our gold mean %.0f (max in the spell mean %.0f; games reaching 100 gold at some giant turn %d of %d), income ours %.2f theirs %.2f, free sites under our towers' cover %.2f, nearest free site %.0f away; our knight batches after the first giant %.2f a game = %.0f gold (an archer pair costs 100)" % (
            mean(f["g_gold"] for f in gg), mean(f["g_goldMax"] for f in gg), sum(1 for f in gg if f["g_goldMax"] >= 100), len(gg), mean(f["g_income"] for f in gg), mean(f["g_oincome"] for f in gg),
            mean(f["g_covFree"] for f in gg), mean(f["g_nearFree"] for f in gg), mean(f["ourKafter"] for f in gg), mean(f["ourKgold"] for f in gg)))
        print("  after the first giant: HP lost ours %.1f, theirs %.1f; enemy knights released %.1f, ours %.1f" % (mean(f["hpLostAfter"] for f in gg), mean(f["ohpLostAfter"] for f in gg), mean(f["eKafter"] for f in gg), 4 * mean(f["ourKafter"] for f in gg)))
        # by towers lost to giants
        print("  result by towers lost to giants:")
        for lo, hi in ((0, 0), (1, 1), (2, 3), (4, 99)):
            xs = [f for f in gg if lo <= f["lostG"] <= hi]
            if xs:
                exp = sum(1 / (1 + math.exp(-(R[v] - f["rating"]) / SCALE)) for f in xs)
                print("    lost %d-%d: n %d, won %d (expected %.1f), deaths %d, lost races %d, rating %.1f, our income at g1 %.1f theirs %.1f, g1 median %d" % (lo, hi, len(xs), sum(1 for f in xs if f["won"]), exp,
                      sum(1 for f in xs if f["dead"]), sum(1 for f in xs if f["race"] and not f["won"]), mean(f["rating"] for f in xs), mean(f["inc_g1"] for f in xs), mean(f["oinc_g1"] for f in xs), q([f["g1"] for f in xs], 0.5)))
        # income at t100 in giant vs non-giant games
        for name, grp in (("giants", gg), ("no giants", ng)):
            xs = [f for f in grp if f["incT100"] is not None]
            print("  income at t100, %s (n %d): ours %.2f theirs %.2f; at t75: ours %.2f theirs %.2f" % (name, len(xs), mean(f["incT100"] for f in xs), mean(f["oincT100"] for f in xs),
                  mean(f["incT75"] for f in grp if f["incT75"] is not None), mean(f["oincT75"] for f in grp if f["oincT75"] is not None)))
    # pooled logit
    X = [[1.0, (f["rating"] - 21) / SCALE, 1.0 if v == "v17" else 0.0, 1.0 if f["giants"] else 0.0] for v, f in pooled]
    y = [1.0 if f["won"] else 0.0 for v, f in pooled]
    b, s = logit_fit(X, y)
    print("\npooled v16+v17 (540): logit(win) giants coefficient %+.2f (SE %.2f, z %.2f); version v17 %+.2f (SE %.2f)" % (b[3], s[3], b[3] / s[3], b[2], s[2]))
    X2 = [[1.0, (f["rating"] - 21) / SCALE, 1.0 if v == "v17" else 0.0, 1.0 if f["giants"] else 0.0, (1.0 if f["giants"] else 0.0) * (1.0 if v == "v17" else 0.0)] for v, f in pooled]
    b, s = logit_fit(X2, y)
    print("with the interaction: giants %+.2f (SE %.2f), giants x v17 %+.2f (SE %.2f)" % (b[3], s[3], b[4], s[4]))


if __name__ == "__main__":
    main()
