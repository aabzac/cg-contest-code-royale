"""The Gold boss game 920054964 (v15 upload 3, boss on seat 0, us on seat 1), turn by turn from ArenaProbe rows."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import PROBES, read, cls
G = 920054964
d = PROBES["v15"]
rows = [r for r in read(os.path.join(d, "turns.csv")) if r["gid"] == G]
ev = [e for e in read(os.path.join(d, "events.csv")) if e["gid"] == G]
wv = [w for w in read(os.path.join(d, "waves.csv")) if w["gid"] == G]
print("events (seat 0 = boss):")
for e in sorted(ev, key=lambda e: (e["t"], e["seat"])):
    print("  t%3d seat %d %-5s %-11s %-9s site %2d home %4.0f fwd %.3f maxMine %d rate %d covered %d k500 %d" % (e["t"], e["seat"], e["event"], e["kind"], e["cause"], e["site"], e["homeDist"], e["fwd"], e["maxMine"], e["rate"], e["covered"], e["k500"]))
print("releases:")
for w in wv:
    print("  t%3d seat %d %s barracks %d dist %d fwd %.3f enemyTowers %d hp %d goldLeft %d damage %d contact %d" % (w["t"], w["seat"], w["type"], w["barracks"], w["dist"], w["fwd"], w["enemyTowers"], w["enemyTowerHp"], w["goldLeft"], w["damage"], w["contactTurns"]))
by = {}
for r in rows:
    by.setdefault(r["t"], {})[r["seat"]] = r
print("turns 0-70 and every 10th after (boss | us): t cls hp T M B inc gold thp k250 k500 nearK towersCov oKnights qx,qy")
for t in sorted(by):
    if t > 70 and t % 10:
        continue
    out = []
    for s in (0, 1):
        r = by[t].get(s)
        if r is None:
            out.append("-"); continue
        out.append("%-19s hp%2d T%d M%d B%d i%2d g%3d thp%4d k%d/%d nK%4.0f cov%d oK%d (%4.0f,%3.0f) %s%s" % (cls(r), r["hp"], r["T"], r["M"], r["B"], r["income"], r["gold"], r["thpSum"], r["k250"], r["k500"], r["nearK"], r["towersCov"], r["oKnights"], r["qx"], r["qy"], r["cmd"], (" " + r["what"]) if r["what"] else ""))
    print("t%3d | %s | %s" % (t, out[0], out[1]))
