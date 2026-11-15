"""(5) The second and third waves before turn 50-75 in v17's Gold games: the HP by turn, by the enemy release it belongs to,
and the state when each arrives. Usage: python -B -I a7.py [v17|v16]"""
import math
import os
import sys
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import PROBE
from lib import boot, load, mean, med, q, se

sys.stdout.reconfigure(encoding="utf-8")
ver = sys.argv[1] if len(sys.argv) > 1 else "v17"
G = [g for g in load(ver)]
N = len(G)
ids = {g["gid"]: g for g in G}
turns = pd.read_csv(PROBE[ver] + "/turns.csv", usecols=["gid", "us", "t", "kd", "T", "towersCov", "k250", "k500", "thpSum", "cmd", "site", "touch", "touchKind", "what", "kHpSum500", "hp"])
turns = turns[(turns.us == 1) & (turns.t < 100) & (turns.gid.isin(ids))]
wv = pd.read_csv(PROBE[ver] + "/waves.csv")
wv = wv[(wv.us == 0) & (wv.type == "K") & (wv.gid.isin(ids))].sort_values(["gid", "t"])
rel = defaultdict(list)
for r in wv.itertuples(index=False):
    rel[r.gid].append((r.t, r.t + 5 + max(0.0, (r.dist - 250) / 100.0), r.dist, r.barracks))

print("== %s, %d games ==" % (ver, N))
prof = turns.groupby("t").kd.sum() / N
print(" HP lost to knights by turn (mean a game), turns 15-79:")
for lo in range(15, 80, 5):
    print("   t%2d-%2d: %s   sum %.2f" % (lo, lo + 4, " ".join("%.2f" % prof.get(t, 0.0) for t in range(lo, lo + 5)), sum(prof.get(t, 0.0) for t in range(lo, lo + 5))))
con = turns[turns.k250 > 0].groupby("t").size() / N
print(" share of games in contact by turn: " + " ".join("%d:%.0f%%" % (t, 100 * con.get(t, 0.0)) for t in range(18, 76, 3)))

# attribute each turn's HP to the newest enemy release that has arrived
by_wave = defaultdict(lambda: defaultdict(float))     # wave index -> phase -> HP
arrive_state = defaultdict(list)                       # wave index -> list of (gid, arrival turn, T, thpSum, towersCov, in contact already)
tg = {k: g.set_index("t") for k, g in turns.groupby("gid")}
per_game_wave = defaultdict(lambda: defaultdict(float))
for gid, g in ids.items():
    R = rel.get(gid, [])
    if gid not in tg:
        continue
    rows = tg[gid]
    for i, (t0, arr, dist, nb) in enumerate(R):
        a = int(round(arr))
        if a < 100 and a in rows.index:
            r = rows.loc[a]
            prev_contact = a - 1 in rows.index and rows.loc[a - 1].k250 > 0
            arrive_state[min(i + 1, 5)].append(dict(gid=gid, t=a, T=int(r["T"]), thp=int(r.thpSum), cov=int(r.towersCov), merged=bool(prev_contact), rel=t0, dist=dist, nb=nb, hp=int(r.hp)))
    for t, r in rows.iterrows():
        if r.kd <= 0:
            continue
        idx = 0
        for i, (t0, arr, dist, nb) in enumerate(R):
            if arr <= t + 0.5:
                idx = i + 1
        idx = max(1, min(idx, 5))
        ph = "0-24" if t < 25 else "25-49" if t < 50 else "50-74" if t < 75 else "75-99"
        by_wave[idx][ph] += r.kd
        per_game_wave[gid][(idx, ph)] += r.kd
print("\n HP by the enemy knight release it belongs to (the newest release that has arrived; per game over all %d games):" % N)
for i in (1, 2, 3, 4, 5):
    st = arrive_state[i]
    print("   release %s: turns 0-24 %.2f, 25-49 %.2f, 50-74 %.2f, 75-99 %.2f | arrives in %3d games before t100; arrival turn median %s (q25 %s, q75 %s); own towers at arrival %.2f (one or none in %.0f%%), tower HP sum %.0f, covering her %.2f; arrives while the previous is still on her in %.0f%%; release distance %.0f" % (
        ("%d" % i) if i < 5 else "5+", by_wave[i]["0-24"] / N, by_wave[i]["25-49"] / N, by_wave[i]["50-74"] / N, by_wave[i]["75-99"] / N, len(st),
        med([s["t"] for s in st]), q([s["t"] for s in st], 25), q([s["t"] for s in st], 75), mean([s["T"] for s in st]), 100 * mean([s["T"] <= 1 for s in st]) if st else float("nan"), mean([s["thp"] for s in st]), mean([s["cov"] for s in st]),
        100 * mean([s["merged"] for s in st]) if st else float("nan"), mean([s["dist"] for s in st])))
# the second release: by its gap to the first and by the towers at its arrival
print("\n the second release (arrival before turn 50): HP on turns 25-49 attributed to it, by the state at its arrival")
st2 = [s for s in arrive_state[2] if s["t"] < 50]
def hp2(s):
    return per_game_wave[s["gid"]][(2, "0-24")] + per_game_wave[s["gid"]][(2, "25-49")]
def hp1(s):
    return per_game_wave[s["gid"]][(1, "0-24")] + per_game_wave[s["gid"]][(1, "25-49")]
for lab, f in (("all", lambda s: True), ("one tower or none at its arrival", lambda s: s["T"] <= 1), ("two towers", lambda s: s["T"] == 2), ("three or more", lambda s: s["T"] >= 3),
               ("arrives while wave 1 is on her (merged)", lambda s: s["merged"]), ("arrives after wave 1 has gone", lambda s: not s["merged"]),
               ("two towers, tower HP sum < 1100", lambda s: s["T"] == 2 and s["thp"] < 1100), ("two towers, tower HP sum >= 1100", lambda s: s["T"] == 2 and s["thp"] >= 1100),
               ("arrival before turn 30", lambda s: s["t"] < 30), ("arrival turns 30-39", lambda s: 30 <= s["t"] < 40), ("arrival turns 40-49", lambda s: 40 <= s["t"] < 50)):
    S = [s for s in st2 if f(s)]
    if S:
        print("   %-44s %3d games (%2.0f%%): wave-2 HP %.2f (SE %.2f), wave-1 HP in the same games %.2f; kd0_49 %.1f; won %.0f%%; arrival t %.1f; gap to the first release %.1f" % (lab, len(S), 100.0 * len(S) / N, mean([hp2(s) for s in S]), se([hp2(s) for s in S]),
              mean([hp1(s) for s in S]), mean([ids[s["gid"]]["kd0_49"] for s in S]), 100 * mean([ids[s["gid"]]["won"] for s in S]), mean([s["t"] for s in S]), mean([s["t"] - 0 for s in S]) - mean([ids[s["gid"]]["eRel1"] + 5 + max(0, (ids[s["gid"]]["eRel1Dist"] - 250) / 100.0) for s in S])))
print("\n the third release (arrival before turn 75): HP attributed to it on turns 25-74, by the state at its arrival")
st3 = [s for s in arrive_state[3] if s["t"] < 75]
def hp3(s):
    return per_game_wave[s["gid"]][(3, "25-49")] + per_game_wave[s["gid"]][(3, "50-74")]
for lab, f in (("all", lambda s: True), ("two towers or fewer at its arrival", lambda s: s["T"] <= 2), ("three or more", lambda s: s["T"] >= 3), ("arrival before turn 40", lambda s: s["t"] < 40), ("arrival 40-49", lambda s: 40 <= s["t"] < 50), ("arrival 50-74", lambda s: s["t"] >= 50),
               ("merged with the previous", lambda s: s["merged"]), ("not merged", lambda s: not s["merged"])):
    S = [s for s in st3 if f(s)]
    if S:
        print("   %-44s %3d games (%2.0f%%): wave-3 HP %.2f (SE %.2f); arrival t %.1f; towers %.2f" % (lab, len(S), 100.0 * len(S) / N, mean([hp3(s) for s in S]), se([hp3(s) for s in S]), mean([s["t"] for s in S]), mean([s["T"] for s in S])))
# first wave alone vs. double release
print("\n the first two releases: by the gap between them")
for lab, f in (("second release within 6 turns of the first (8 knights in a row)", lambda g: g["eRel2"] is not None and g["eRel2"] - g["eRel1"] <= 6), ("7-14 turns", lambda g: g["eRel2"] is not None and 7 <= g["eRel2"] - g["eRel1"] <= 14),
               ("15+ turns or none", lambda g: g["eRel1"] is not None and (g["eRel2"] is None or g["eRel2"] - g["eRel1"] >= 15))):
    S = [g for g in G if g["eRel1"] is not None and f(g)]
    lo, hi = boot([g["kd0_49"] for g in S])
    print("   %-64s %3d games (%2.0f%%): kd0_49 %.1f (%.1f..%.1f), kd0_24 %.1f, kd25_49 %.1f, kd50_74 %.1f; won %.0f%%; rating %.2f; first release t %.1f dist %.0f; towers at first contact %.2f" % (lab, len(S), 100.0 * len(S) / N, mean([g["kd0_49"] for g in S]), lo, hi,
          mean([g["kd0"] for g in S]), mean([g["kd25"] for g in S]), mean([g["kd50"] for g in S]), 100 * mean([g["won"] for g in S]), mean([g["rating"] for g in S]), mean([g["eRel1"] for g in S]), mean([g["eRel1Dist"] for g in S]), mean([g["c1_T"] for g in S if g["c1_T"] is not None])))
# episodes
print("\n contact episodes that begin before turn 75 (a gap of more than 3 turns ends an episode):")
for i in range(4):
    E = [(g, g["eps"][i]) for g in G if len(g["eps"]) > i and g["eps"][i]["start"] < 75]
    if E:
        print("   episode %d: %3d games; starts t %.1f (median %.0f); %.1f contact turns; HP %.2f a game with it (%.2f over all games); towers at its start %.2f, covering %.2f; knights within 500 (max) %.1f; she is %s" % (
            i + 1, len(E), mean([e["start"] for _, e in E]), med([e["start"] for _, e in E]), mean([e["turns"] for _, e in E]), mean([e["hp"] for _, e in E]), sum(e["hp"] for _, e in E) / N, mean([e["T0"] for _, e in E]), mean([e["cov0"] for _, e in E]),
            mean([e["maxk"] for _, e in E]), Counter(e["cls0"] for _, e in E).most_common(4)))
# turns 50-74
print("\n turns 50-74: HP %.2f a game; games with any %.0f%%; with 5+ %.0f%%; by towers standing at turn 50: " % (mean([g["kd50"] for g in G]), 100 * mean([g["kd50"] > 0 for g in G]), 100 * mean([g["kd50"] >= 5 for g in G])) +
      "; ".join("%s towers: %.2f HP (n %d)" % (k, mean([g["kd50"] for g in G if g["T@50"] is not None and min(g["T@50"], 4) == k]), sum(1 for g in G if g["T@50"] is not None and min(g["T@50"], 4) == k)) for k in (2, 3, 4)))
print(" turns 75-99: HP %.2f a game; with any %.0f%%" % (mean([g["kd75"] for g in G]), 100 * mean([g["kd75"] > 0 for g in G])))
