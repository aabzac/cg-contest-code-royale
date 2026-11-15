"""Compact timeline of one game: python -B -I detail.py <version> <gid> [from] [to] [step]"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L
from deaths import cmd_kind


def main():
    name, gid = sys.argv[1], int(sys.argv[2])
    a = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    b = int(sys.argv[4]) if len(sys.argv) > 4 else 250
    step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    v = [g for g in L.load(name) if g["gid"] == gid][0]
    print(gid, v["cls"], "opp", v["opp"], "r=%.1f" % v["rating"], "seat", v["seat"], "start", v["start"], "len", v["len"])
    ev = {}
    for e in v["events"]:
        ev.setdefault(e["t"], []).append(("us " if e["us"] else "opp ") + e["event"] + " " + e["kind"] + " " + e["cause"] + " s%d" % e["site"] + (" qd%.0f" % e["ownQueenDist"]))
    wv = {}
    for w in v["waves"]:
        wv.setdefault(w["t"], []).append(("us " if w["us"] else "opp ") + "REL " + w["type"] + "x%d d%d" % (w["barracks"], w["dist"]))
    for t in range(a, b, step):
        r = v["at"].get(t)
        e = v["th"].get(t)
        if not r or not e:
            break
        print("t%3d hp %3d/%3d kd %d gold %3d/%3d inc %2d/%2d T%d(%4d,low%d) M%d B%d cov%d k250 %d k500 %d eK %2d oK %2d G%d %-9s site %2d touch %2d(%s,%d) q(%4.0f,%4.0f) %s %s" % (
            t, r["hp"], e["hp"], r["kd"], r["gold"], e["gold"], r["income"], e["income"], r["T"], r["thpSum"], r["towersLow"], r["M"], r["B"], r["towersCov"], r["k250"], r["k500"], r["eKnights"], r["oKnights"], r["eGiants"],
            cmd_kind(r), r["site"], r["touch"], r["touchKind"], r["touchHp"], r["qx"], r["qy"], "; ".join(ev.get(t, [])), "; ".join(wv.get(t, []))))


if __name__ == "__main__":
    main()
