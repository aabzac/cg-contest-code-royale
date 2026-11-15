import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L
m = L.mean
for f in ("local-v17-vs-rival1", "local-v17-vs-rival"):
    gs = L.load_local(f)
    rows = []
    for v in gs:
        g = [r["t"] for r in v["rs"] if r["eGiants"] > 0]
        if not g:
            continue
        g1 = g[0]
        kr = sum(w["barracks"] for w in v["waves"] if w["us"] == 0 and w["type"] == "K" and w["t"] >= g1) / max(1.0, (v["last"] - g1) / 25.0)
        rows.append((g1, kr, v["th"][g1]["income"], v["died"], v["won"], v["at"][g1]["T"]))
    print(f, "giant games", len(rows), "g1<100:", sum(1 for r in rows if r[0] < 100), "(deaths %d, wins %d)" % (sum(1 for r in rows if r[0] < 100 and r[3]), sum(1 for r in rows if r[0] < 100 and r[4])),
          "| enemy knight batches per 25 turns after g1: %.2f; enemy income at g1 %.2f; our towers at g1 %.2f" % (m([r[1] for r in rows]), m([r[2] for r in rows]), m([r[5] for r in rows])),
          "| share with >=2.5 batches/25 turns: %.1f%%" % (100 * m([1 if r[1] >= 2.5 else 0 for r in rows])))
for n in ("v17",):
    gs = L.load(n)
    rows = []
    for v in gs:
        g = [r["t"] for r in v["rs"] if r["eGiants"] > 0]
        if not g:
            continue
        g1 = g[0]
        kr = sum(w["barracks"] for w in v["waves"] if w["us"] == 0 and w["type"] == "K" and w["t"] >= g1) / max(1.0, (v["last"] - g1) / 25.0)
        rows.append((g1, kr, v["th"][g1]["income"], v["cls"] == "lost death", v["won"]))
    print(n, "arena giant games", len(rows), "share with >=2.5 batches/25 turns: %.1f%% (deaths in them %d of %d)" % (100 * m([1 if r[1] >= 2.5 else 0 for r in rows]), sum(1 for r in rows if r[1] >= 2.5 and r[3]), sum(1 for r in rows if r[1] >= 2.5)),
          "| mean %.2f" % m([r[1] for r in rows]))
    # no-giant games: enemy batches per 25 turns from turn 86
    ng = [v for v in gs if not any(r["eGiants"] > 0 for r in v["rs"]) and v["last"] > 110]
    kr = [sum(w["barracks"] for w in v["waves"] if w["us"] == 0 and w["type"] == "K" and w["t"] >= 86) / max(1.0, (v["last"] - 86) / 25.0) for v in ng]
    hi = [(v, k) for v, k in zip(ng, kr) if k >= 2.5]
    print("  no-giant games (len>110) n=%d: enemy batches per 25 turns from t86 mean %.2f; >=2.5 in %d games: deaths %d, wins %d" % (len(ng), m(kr), len(hi), sum(1 for v, k in hi if v["cls"] == "lost death"), sum(1 for v, k in hi if v["won"])))
