"""Designer late_big: deaths where the enemy queen ended at 13 HP or less (v17): our releases after turn 60 and what met them."""
import sys
sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/late")
import load as L
G = L.load("v17")
rows = []
for gid, g in G.items():
    m = g["m"]
    if not m["dead"]:
        continue
    us, op = g["us"], g["op"]
    n = len(us)
    # first turn the enemy queen is at or below 20 HP
    t20 = next((r["t"] for r in op if r["hp"] <= 20), None)
    rel = [w for w in g["wv"] if w["us"] == 1 and w["type"] == "K"]
    after = [w for w in rel if t20 is not None and w["t"] >= t20]
    idle = sum(1 for r in us if t20 is not None and r["t"] >= t20 and r["gold"] >= 80)
    rows.append((m["oppHpEnd"], gid, m["opp"][:12], n, t20 if t20 is not None else -1, (n - t20) if t20 is not None else 0,
                 len(after), sum(w["barracks"] for w in after), sum(w["damage"] for w in after),
                 L.mean(w["enemyTowers"] for w in after) if after else -1, L.mean(w["enemyTowerHp"] for w in after) if after else -1,
                 idle, us[-1]["gold"], L.mean(r["income"] for r in us if t20 is not None and r["t"] >= t20) if t20 is not None and n > t20 else -1,
                 op[min(n - 1, len(op) - 1)]["T"]))
rows.sort()
print("oppHP gid opp | death turn | enemy first at <=20 HP: turn, turns she then lived | our releases after it: n, batches, damage, enemy towers (mean), their HP sum | turns we held 80+ gold, gold at death, our income | enemy towers at the end")
for r in rows:
    print("%3d %d %-12s | %3d | %4d %4d | %2d %2d %3d %5.1f %6.0f | %3d %3d %4.1f | %d" % r)
low = [r for r in rows if r[0] <= 20 and r[4] >= 0]
print("deaths with the enemy at 20 HP or less at our death: %d; she lived %.0f turns at <=20 HP; our batches in that time %.2f, damage %.1f (%.2f per batch); turns with 80+ gold in hand %.1f; our income %.2f; her towers %.1f" % (
    len(low), L.mean(r[5] for r in low), L.mean(r[7] for r in low), L.mean(r[8] for r in low), sum(r[8] for r in low) / max(1, sum(r[7] for r in low)),
    L.mean(r[11] for r in low), L.mean(r[13] for r in low), L.mean(r[14] for r in low)))
