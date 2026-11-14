"""Second pass: phases of the economy and the army, what separates the strong opponents' wins, the fractions of games
showing each behaviour, the loss causes, and the Gold boss game turn by turn.
Usage: python -B -I deeper.py  (needs recs.pkl from compare.py)"""
import os
import pickle
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import BOSS_GAME, PROBES, LEGEND_PROBE, arena_meta, cls, mean, med, read  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
arena, legend = pickle.load(open(os.path.join(HERE, "recs.pkl"), "rb"))
us = [r for r in arena if r["side"] == "us"]
opp = [r for r in arena if r["side"] == "opp"]
by_gid_us = {r["gid"]: r for r in us}
by_gid_opp = {r["gid"]: r for r in opp}
strong = [r for r in opp if r["rating"] >= 22]
strong_ids = {r["gid"] for r in strong}

# ---------------------------------------------------------------- waves and events per phase (raw)
waves, events, turns = {}, {}, {}
for name in ("v15", "v16"):
    m = arena_meta(name)
    for w in read(os.path.join(PROBES[name], "waves.csv")):
        if w["gid"] in m:
            waves.setdefault((w["gid"], w["seat"]), []).append(w)
    for e in read(os.path.join(PROBES[name], "events.csv")):
        if e["gid"] in m:
            events.setdefault((e["gid"], e["seat"]), []).append(e)
lw, le = {}, {}
for w in read(os.path.join(LEGEND_PROBE, "waves.csv")):
    lw.setdefault((w["gid"], w["seat"]), []).append(w)
for e in read(os.path.join(LEGEND_PROBE, "events.csv")):
    le.setdefault((e["gid"], e["seat"]), []).append(e)

PH = (0, 50, 100, 150, 200)


def phase_table(label, recs, wv, ev):
    n = len(recs)
    kb = [0.0] * 5
    gb = [0.0] * 5
    dmg = [0.0] * 5
    alive = [0] * 5
    tl = Counter()
    ml = Counter()
    for r in recs:
        k = (r["gid"], r["seat"])
        for w in wv.get(k, []):
            i = min(w["t"] // 50, 4)
            if w["type"] == "K":
                kb[i] += w["barracks"]
                dmg[i] += w["damage"]
            elif w["type"] == "G":
                gb[i] += w["barracks"]
        for i, a in enumerate(PH):
            if r["f"]["turns"] > a:
                alive[i] += 1
        for e in ev.get(k, []):
            if e["event"] == "lost" and e["kind"] == "TOWER":
                tl[e["cause"]] += 1
            if e["event"] == "lost" and e["kind"] == "MINE":
                ml[e["cause"]] += 1
    print("%-18s knight batches per game alive by phase %s; giant batches %s; damage per knight release window %s; towers lost by cause per game %s; mines lost by cause per game %s" % (
        label, " ".join("%.2f" % (kb[i] / max(1, alive[i])) for i in range(5)), " ".join("%.2f" % (gb[i] / max(1, alive[i])) for i in range(5)),
        " ".join("%.1f" % (dmg[i] / kb[i] if kb[i] else 0) for i in range(5)),
        {c: round(v / float(n), 2) for c, v in tl.items()}, {c: round(v / float(n), 2) for c, v in ml.items()}))


print("## A. Army and losses by phase (t0-49, 50-99, 100-149, 150-199, 200-249)")
phase_table("us vs 22+", [by_gid_us[g] for g in strong_ids], waves, events)
phase_table("opp 22+", strong, waves, events)
phase_table("us vs <20", [r for r in us if r["rating"] < 20], waves, events)
phase_table("opp <20", [r for r in opp if r["rating"] < 20], waves, events)
phase_table("legend", legend, lw, le)

print("\n## B. HP difference (us minus them) at turns, games against 22+ (mean; median)")
for res, lab in ((None, "all"), (True, "we won"), (False, "we lost")):
    gs = [g for g in strong_ids if res is None or by_gid_us[g]["won_side"] == res]
    parts = []
    for t in (25, 50, 100, 150, 200):
        d = [by_gid_us[g]["f"]["hp%d" % t] - by_gid_opp[g]["f"]["hp%d" % t] for g in gs if by_gid_us[g]["f"]["hp%d" % t] is not None]
        parts.append("t%d %+.1f (%+.0f, n %d)" % (t, mean(d), med(d), len(d)))
    fin = [by_gid_us[g]["f"]["finalHp"] - by_gid_opp[g]["f"]["finalHp"] for g in gs]
    print("  %-8s %d games: %s; final %+.1f" % (lab, len(gs), "; ".join(parts), mean(fin)))
    print("           HP to knights by phase, ours %s | theirs %s" % (
        " ".join("%.1f" % mean([by_gid_us[g]["f"]["kdPhase"][i] for g in gs]) for i in range(5)),
        " ".join("%.1f" % mean([by_gid_opp[g]["f"]["kdPhase"][i] for g in gs]) for i in range(5))))
    print("           deaths ours %d, theirs %d; races (t250) %d" % (sum(1 for g in gs if by_gid_us[g]["f"]["died"]), sum(1 for g in gs if by_gid_opp[g]["f"]["died"]),
                                                                    sum(1 for g in gs if by_gid_us[g]["f"]["turns"] >= 250)))

print("\n## C. What separates the strong opponents' wins from their losses against us (opp 22+), and our side")
keys = [("inc100", "income t100"), ("inc150", "income t150"), ("maxIncome", "max income"), ("minesBuilt", "mines built"), ("upgrades", "upgrades"),
        ("kRelPer100", "K releases/100t"), ("bkFirstFwd", "first BK fwd"), ("firstRelDist", "first rel dist"), ("T100", "towers t100"),
        ("thp100", "HP/tower t100"), ("topups", "top-ups"), ("contact", "contact turns"), ("kd", "HP to knights"), ("gRel", "giant releases"),
        ("firstRelDmg", "1st release dmg to us"), ("fwDmg", "HP lost to our 1st wave")]
for k, lab in keys:
    a = [r["f"][k] for r in strong if r["won_side"]]
    b = [r["f"][k] for r in strong if not r["won_side"]]
    ua = [by_gid_us[r["gid"]]["f"][k] for r in strong if r["won_side"]]
    ub = [by_gid_us[r["gid"]]["f"][k] for r in strong if not r["won_side"]]
    print("  %-24s strong won %6.2f | strong lost %6.2f || us when lost %6.2f | us when won %6.2f" % (lab, mean(a), mean(b), mean(ua), mean(ub)))

print("\n## D. Fractions of player-games showing each behaviour")
groups = {"us all": us, "us vs 22+": [by_gid_us[g] for g in strong_ids], "opp 22+": strong, "opp 22+ won": [r for r in strong if r["won_side"]],
          "opp 20-22": [r for r in opp if 20 <= r["rating"] < 22], "opp <20": [r for r in opp if r["rating"] < 20], "legend": legend,
          "legend won": [r for r in legend if r["won_side"]]}
tests = [
    ("3+ mines standing at t100", lambda f: f["M100"] is not None and f["M100"] >= 3),
    ("income >= 5 at t100", lambda f: f["inc100"] is not None and f["inc100"] >= 5),
    ("income >= 5 at t150", lambda f: f["inc150"] is not None and f["inc150"] >= 5),
    ("third mine before t60", lambda f: f["mine3"] is not None and f["mine3"] < 60),
    ("6+ mines built", lambda f: f["minesBuilt"] >= 6),
    ("max income >= 8", lambda f: f["maxIncome"] >= 8),
    ("first BK fwd >= 0.30", lambda f: f["bkFirstFwd"] is not None and f["bkFirstFwd"] >= 0.30),
    ("first BK homeDist >= 650", lambda f: f["bkFirstHome"] is not None and f["bkFirstHome"] >= 650),
    ("K releases >= 5 per 100 turns", lambda f: f["kRelPer100"] >= 5),
    ("trains giants", lambda f: f["gRel"] > 0),
    ("top-ups <= 25% of turns", lambda f: f["topups"] <= 0.25 * f["turns"]),
    ("pump>=700 <= 5% of turns", lambda f: f["cls"]["pump>=700"] <= 0.05),
    ("MOVE no knights >= 25% of turns", lambda f: f["cls"]["move"] >= 0.25),
    ("kite <= 12% of turns", lambda f: f["cls"]["kite"] <= 0.12),
    ("HP/tower t100 <= 550", lambda f: f["thp100"] is not None and f["T100"] and f["thp100"] <= 550),
    ("towers at t100 <= 3", lambda f: f["T100"] is not None and f["T100"] <= 3),
    ("last new structure after t200", lambda f: f["lastNewBuild"] is not None and f["lastNewBuild"] >= 200),
    ("contact turns <= 35", lambda f: f["contact"] <= 35),
]
print("  %-34s" % "" + " ".join("%11s" % k[:11] for k in groups))
for lab, fn in tests:
    vals = []
    for k, rs in groups.items():
        xs = [fn(r["f"]) for r in rs]
        vals.append("%.0f%%" % (100.0 * sum(1 for x in xs if x) / len(xs)))
    print("  %-34s" % lab + " ".join("%11s" % v for v in vals))

print("\n## E. Our win rate against 22+ by the opponent's style (games)")
for lab, fn in tests:
    a = [r for r in strong if fn(r["f"])]
    b = [r for r in strong if not fn(r["f"])]
    wa = sum(1 for r in a if not r["won_side"])
    wb = sum(1 for r in b if not r["won_side"])
    print("  %-34s with: we win %d/%d (%.0f%%); without: %d/%d (%.0f%%)" % (lab, wa, len(a), 100.0 * wa / max(1, len(a)), wb, len(b), 100.0 * wb / max(1, len(b))))

print("\n## F. Our win rate over ALL 540 games by the opponent's economy and barracks (rating bands kept apart)")
for lo, hi in ((0, 20), (20, 22), (22, 99)):
    rs = [r for r in opp if lo <= r["rating"] < hi]
    for lab, fn in (("opp income>=5 at t100", lambda f: f["inc100"] is not None and f["inc100"] >= 5),
                    ("opp first BK fwd>=0.30", lambda f: f["bkFirstFwd"] is not None and f["bkFirstFwd"] >= 0.30),
                    ("opp trains giants", lambda f: f["gRel"] > 0)):
        a = [r for r in rs if fn(r["f"])]
        b = [r for r in rs if not fn(r["f"])]
        print("  rating %2d-%2d %-24s with: %d/%d (%.0f%%) | without: %d/%d (%.0f%%)" % (lo, hi, lab, sum(1 for r in a if not r["won_side"]), len(a),
              100.0 * sum(1 for r in a if not r["won_side"]) / max(1, len(a)), sum(1 for r in b if not r["won_side"]), len(b),
              100.0 * sum(1 for r in b if not r["won_side"]) / max(1, len(b))))
