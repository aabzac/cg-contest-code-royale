"""The death classes on local probes beside the arena's (deaths.py's features and rule)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean
from deaths import feat, classify
for name in ("v17", "v16", "local-v17-vs-rival1", "local-v16-vs-rival1", "local-v17-vs-rival", "local-v17-vs-v16", "local-v16-vs-v16"):
    G = load(name)
    rows = []
    for gid, g in G.items():
        if g["m"]["dead"]:
            f = feat(g); f["cls"] = classify(f); rows.append(f)
    n = len(G)
    cl = {}
    for f in rows:
        cl[f["cls"][:1]] = cl.get(f["cls"][:1], 0) + 1
    if not rows:
        print(name, "no deaths"); continue
    gcl = [f for f in rows if f["cls"].startswith("G")]
    print("%-22s games %d deaths %d (%.1f %%): G %d N %d P %d W %d (O %d M %d) | all deaths: death turn median %d, enemy knights in the last 60 turns %.1f (ours %.1f), income ours/theirs at D-30 %.1f/%.1f, HP at D-60 %.0f, towers at D-30 %.1f, lost to giants %.1f, ahead at t100 %d of %d, opp HP at our death %.0f" % (
        name, n, len(rows), 100.0 * len(rows) / n, cl.get("G", 0), cl.get("N", 0), cl.get("P", 0), cl.get("W", 0), cl.get("O", 0), cl.get("M", 0),
        sorted(f["D"] for f in rows)[len(rows) // 2], mean(f["kRelSum"] for f in rows), mean(f["ourRel_w"] for f in rows), mean(f["inc-30"] for f in rows), mean(f["oinc-30"] for f in rows),
        mean(f["hp-60"] for f in rows), mean(f["T-30"] for f in rows), mean(f["lostG"] for f in rows),
        sum(1 for f in rows if f["ahead100"] is not None and f["ahead100"] > 0), sum(1 for f in rows if f["ahead100"] is not None), mean(f["ohp-0"] for f in rows)))
    if gcl:
        print("   G class: enemy knights in the last 60 turns %.1f, income %.1f/%.1f, first giant median t%d, death turn median %d, kd on BUILD free %.1f of %.1f" % (mean(f["kRelSum"] for f in gcl), mean(f["inc-30"] for f in gcl), mean(f["oinc-30"] for f in gcl),
              sorted(f["g1"] for f in gcl)[len(gcl) // 2], sorted(f["D"] for f in gcl)[len(gcl) // 2], mean(f["kd_Bfree"] for f in gcl), mean(f["kd_w"] for f in gcl)))
