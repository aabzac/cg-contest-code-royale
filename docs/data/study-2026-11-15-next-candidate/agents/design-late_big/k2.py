"""Designer late_big: the 'kill race' state: the enemy queen at LOW HP or less while we lead by LEAD or more, entered by turn 200.
Results of the games that enter it, time spent in it, our income, releases and their damage, free gold sites under cover."""
import sys, math
sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/late")
import load as L

def run(ver, LOW, LEAD):
    G = L.load(ver)
    rows = []
    for gid, g in G.items():
        us, op = g["us"], g["op"]
        n = min(len(us), len(op))
        t0 = next((t for t in range(n) if op[t]["hp"] <= LOW and us[t]["hp"] - op[t]["hp"] >= LEAD), None)
        if t0 is None or t0 > 200:
            continue
        m = g["m"]
        cls = "death" if m["dead"] else ("kill" if m["kill"] else ("won race" if m["won"] else "lost race"))
        seg = us[t0:n]
        rel = [w for w in g["wv"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= t0]
        giants = any(w["us"] == 0 and w["type"] == "G" for w in g["wv"])
        rows.append({"cls": cls, "t0": t0, "dur": n - t0, "inc": L.mean(r["income"] for r in seg), "batches": sum(w["barracks"] for w in rel),
                     "dmg": sum(w["damage"] for w in rel), "hp0": us[t0]["hp"], "ohp0": op[t0]["hp"], "ohpEnd": m["oppHpEnd"], "hpEnd": m["hpEnd"],
                     "covGold": L.mean(r["covFreeGold"] for r in seg), "idle": sum(1 for r in seg if r["gold"] >= 80), "giants": giants,
                     "oinc": L.mean(r["income"] for r in op[t0:n]), "k500": L.mean(1 if r["k500"] > 0 else 0 for r in seg),
                     "eT": L.mean(r["T"] for r in op[t0:n]), "low_inc": L.mean(1 if r["income"] <= 1 else 0 for r in seg), "rating": m["rating"],
                     "pump700": L.mean(1 if (r["cmd"] == "B" and r["what"] == "TOWER" and r["touchKind"] == "T" and r["site"] == r["touch"] and r["touchHp"] >= 700) else 0 for r in seg),
                     "mine": L.mean(1 if (r["cmd"] == "B" and r["what"] == "MINE") else 0 for r in seg), "start": us[0]["hp"]})
    print("== %s: enemy at %d HP or less while we lead by %d or more, entered by turn 200: %d of %d games" % (ver, LOW, LEAD, len(rows), len(G)))
    for c in ("kill", "won race", "lost race", "death"):
        s = [r for r in rows if r["cls"] == c]
        if not s:
            continue
        f = lambda k: L.mean(r[k] for r in s)
        print("   %-9s n %3d: entered at turn %.0f (HP %.0f against %.0f; start HP %.0f), %.0f turns in it; our income %.2f (1 or less on %.0f %% of turns), theirs %.2f; our batches %.2f, damage %.1f (%.2f a batch); 80+ gold in hand on %.1f turns; free gold sites under cover %.2f; a knight within 500 on %.0f %%; top-ups at 700+ %.0f %%, mine commands %.0f %%; her towers %.1f; with giants %d; her HP at the end %.1f" % (
            c, len(s), f("t0"), f("hp0"), f("ohp0"), f("start"), f("dur"), f("inc"), 100 * f("low_inc"), f("oinc"), f("batches"), f("dmg"),
            sum(r["dmg"] for r in s) / max(1, sum(r["batches"] for r in s)), f("idle"), f("covGold"), 100 * f("k500"), 100 * f("pump700"), 100 * f("mine"), f("eT"),
            sum(1 for r in s if r["giants"]), f("ohpEnd")))
    lost = [r for r in rows if r["cls"] in ("death", "lost race")]
    print("   lost %d of %d (%.0f %%); of the lost, her HP at the end <=5 in %d, <=10 in %d, <=15 in %d" % (
        len(lost), len(rows), 100.0 * len(lost) / max(1, len(rows)), sum(1 for r in lost if r["ohpEnd"] <= 5), sum(1 for r in lost if r["ohpEnd"] <= 10), sum(1 for r in lost if r["ohpEnd"] <= 15)))
    return rows

for ver in ("v17", "v16"):
    for LOW, LEAD in ((20, 15), (25, 10), (15, 20)):
        run(ver, LOW, LEAD)
