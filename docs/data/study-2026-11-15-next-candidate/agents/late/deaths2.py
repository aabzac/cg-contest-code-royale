"""Class details of the deaths (after deaths.py wrote deaths.pkl) and the giants / no-giants split with intervals."""
import os, sys, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean, se, boot_ci, boot_diff
out = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "deaths.pkl"), "rb"))
for v in ("v16", "v17"):
    G = load(v)
    gi = {gid for gid, g in G.items() if any(r["eGiants"] > 0 for r in g["us"])}
    d = out[v]
    print("%s: deaths %d; in games with enemy giants %d of %d (%.1f %%), without %d of %d (%.1f %%)" % (v, len(d), sum(1 for f in d if f["gid"] in gi), len(gi), 100.0 * sum(1 for f in d if f["gid"] in gi) / len(gi),
          sum(1 for f in d if f["gid"] not in gi), len(G) - len(gi), 100.0 * sum(1 for f in d if f["gid"] not in gi) / (len(G) - len(gi))))
G16, G17 = load("v16"), load("v17")
def ind(G, giants):
    xs = []
    for gid, g in G.items():
        has = any(r["eGiants"] > 0 for r in g["us"])
        if has == giants:
            xs.append(1 if g["m"]["dead"] else 0)
    return xs
for giants in (True, False):
    a, b = ind(G16, giants), ind(G17, giants)
    lo, hi = boot_diff(a, b)
    print("death rate, games %s giants: v16 %.1f %% (n %d) -> v17 %.1f %% (n %d), diff %+.1f pp (95 %% %+.1f..%+.1f)" % ("with" if giants else "without", 100 * mean(a), len(a), 100 * mean(b), len(b), 100 * (mean(b) - mean(a)), 100 * lo, 100 * hi))
# deaths as a share of all 270 games by giants presence
for giants in (True, False):
    a = [1 if (g["m"]["dead"] and any(r["eGiants"] > 0 for r in g["us"]) == giants) else 0 for g in G16.values()]
    b = [1 if (g["m"]["dead"] and any(r["eGiants"] > 0 for r in g["us"]) == giants) else 0 for g in G17.values()]
    lo, hi = boot_diff(a, b)
    print("deaths %s giants as a share of all games: v16 %d -> v17 %d, diff %+.1f pp (%+.1f..%+.1f)" % ("with" if giants else "without", sum(a), sum(b), 100 * (mean(b) - mean(a)), 100 * lo, 100 * hi))
for v in ("v16", "v17"):
    d = out[v]
    print("\n%s by class:" % v)
    for c in sorted(set(f["cls"] for f in d)):
        b = [f for f in d if f["cls"] == c]
        n = len(b)
        print(" %s n=%d" % (c, n))
        print("   death turn median %d (min %d, max %d); start HP mean %.0f; HP at D-60 %.0f, D-30 %.0f; opp rating %.1f; opp HP at our death %.0f (<=10 in %d)" % (sorted(f["D"] for f in b)[n // 2], min(f["D"] for f in b), max(f["D"] for f in b),
              mean(f["start"] for f in b), mean(f["hp-60"] for f in b), mean(f["hp-30"] for f in b), mean(f["rating"] for f in b), mean(f["ohp-0"] for f in b), sum(1 for f in b if f["ohp-0"] <= 10)))
        print("   towers: max %.1f; at D-60 %.1f, D-30 %.1f, D-10 %.1f, at death %.1f; thpSum D-30 %.0f; lost to giants %.1f (in the window %.1f), melted %.1f; built on a free site in the window %.1f" % (
              mean(f["maxT"] for f in b), mean(f["T-60"] for f in b), mean(f["T-30"] for f in b), mean(f["T-10"] for f in b), mean(f["T-0"] for f in b), mean(f["thp-30"] for f in b),
              mean(f["lostG"] for f in b), mean(f["lostG_w"] for f in b), mean(f["lostM"] for f in b), mean(f["builtT_w"] for f in b)))
        print("   income ours/theirs at D-60 %.1f/%.1f, D-30 %.1f/%.1f, at death %.1f/%.1f; mines at D-30 %.1f; barracks %.1f; gold at D-30 ours %.0f theirs %.0f" % (
              mean(f["inc-60"] for f in b), mean(f["oinc-60"] for f in b), mean(f["inc-30"] for f in b), mean(f["oinc-30"] for f in b), mean(f["inc-0"] for f in b), mean(f["oinc-0"] for f in b), mean(f["M-30"] for f in b), mean(f["B-30"] for f in b),
              mean(f["gold-30"] for f in b), mean(f["ogold-30"] for f in b)))
        print("   enemy knights released in the 60 turns %.1f (by 25 turns: %.1f / %.1f / %.1f(10 turns)); ours %.1f; first giant turn median %s (giants in %d); knights within 250 at the peak %.1f" % (
              mean(f["kRelSum"] for f in b), mean(f["kRel"][0] for f in b), mean(f["kRel"][1] for f in b), mean(f["kRel"][2] for f in b), mean(f["ourRel_w"] for f in b),
              (sorted(f["g1"] for f in b if f["g1"] >= 0)[len([f for f in b if f["g1"] >= 0]) // 2] if any(f["g1"] >= 0 for f in b) else "-"), sum(1 for f in b if f["g1"] >= 0), mean(f["k250max"] for f in b)))
        tot = sum(f["kd_w"] for f in b)
        print("   HP lost to knights in the window %.1f: by cover 0/1/2/3+ %.0f/%.0f/%.0f/%.0f %%; by command: top-up %.0f %%, BUILD on a free site %.0f %%, MOVE %.0f %%, other BUILD %.0f %%; under an enemy tower %.0f %%; contact turns %.1f, covered %.0f %%, mean cover %.2f" % (
              tot / n, 100.0 * sum(f["kd_cov0"] for f in b) / tot, 100.0 * sum(f["kd_cov1"] for f in b) / tot, 100.0 * sum(f["kd_cov2"] for f in b) / tot, 100.0 * sum(f["kd_cov3"] for f in b) / tot,
              100.0 * sum(f["kd_Btow"] for f in b) / tot, 100.0 * sum(f["kd_Bfree"] for f in b) / tot, 100.0 * sum(f["kd_M"] for f in b) / tot, 100.0 * sum(f["kd_B"] - f["kd_Btow"] - f["kd_Bfree"] for f in b) / tot,
              100.0 * sum(f["kd_eTow"] for f in b) / tot, mean(f["con"] for f in b), 100.0 * sum(f["conCov"] for f in b) / sum(f["con"] for f in b), mean(f["covMean"] for f in b)))
        print("   her turns in the window: top-ups %.1f (at 700+ %.1f), BUILD on/to a free site %.1f, BUILD mine %.1f, MOVE %.1f; ahead on HP at t100 in %d of %d" % (
              mean(f["nB_T"] for f in b), mean(f["nB_T700"] for f in b), mean(f["nB_F"] for f in b), mean(f["nB_M"] for f in b), mean(f["nM"] for f in b),
              sum(1 for f in b if f["ahead100"] is not None and f["ahead100"] > 0), sum(1 for f in b if f["ahead100"] is not None)))
