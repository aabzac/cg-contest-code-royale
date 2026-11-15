"""The proxy's matrix on v17's scripts: what each frozen bot (v11-v17) loses to knights on turns 0-49 against the same recorded
opponents, by the class of the game (v17's record: towers at the first contact, the second tower's lead, tower 2's place).
Usage: python -B -I a8retro.py"""
import os
import pickle
import sys
from collections import defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import boot, load, mean, se

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
R = pd.read_csv("C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/pv7-2026-11-15/retro.csv")
print("rows", len(R), "versions", sorted(R.version.unique()), "bots", sorted(R.bot.unique()), "leagues", sorted(R.league.unique()))
S = R[(R.version == "v17") & (R.league == "gold")].copy()
S["k49"] = S.kd0 + S.kd25
S["k99"] = S.k49 + S.kd50 + S.kd75
S["cc49"] = S.cc0 + S.cc25
S["c49"] = S.c0 + S.c25
print("v17 scripts: games", S.gid.nunique())
piv = S.pivot(index="gid", columns="bot", values="k49")
piv99 = S.pivot(index="gid", columns="bot", values="k99")
div = S.pivot(index="gid", columns="bot", values="diverge")
tac = S.pivot(index="gid", columns="bot", values="towersAtContact")
fc = S.pivot(index="gid", columns="bot", values="firstContact")
print("\n bot      kd0-49 (SE)   kd0-99   first contact   towers at contact   diverged before t50   paired diff to v17 on 0-49 (SE)")
for b in sorted(piv.columns):
    dd = (piv[b] - piv["v17"]).dropna()
    dv = div[b]
    print("  %-5s  %5.2f (%.2f)   %5.2f     %5.1f          %.2f               %4.1f%%                %+.2f (%.2f)" % (b, piv[b].mean(), piv[b].sem(), piv99[b].mean(), fc[b][fc[b] >= 0].mean(), tac[b][fc[b] >= 0].mean(),
          100 * ((dv >= 0) & (dv < 50)).mean(), dd.mean(), dd.sem()))
# steps between consecutive versions on v17's scripts
print("\n steps on v17's scripts (paired by game), HP to knights on turns 0-49 and 0-99:")
bots = sorted(piv.columns)
for a, b in zip(bots[:-1], bots[1:]):
    d49 = (piv[b] - piv[a]).dropna()
    d99 = (piv99[b] - piv99[a]).dropna()
    print("   %s -> %s: 0-49 %+.2f (SE %.2f; games changed %.0f%%), 0-99 %+.2f (SE %.2f)" % (a, b, d49.mean(), d49.sem(), 100 * (d49 != 0).mean(), d99.mean(), d99.sem()))
# by class of the game in v17's record
G = {g["gid"]: g for g in load("v17")}
room = pickle.load(open(os.path.join(HERE, "room.pkl"), "rb"))
def cls_lead(g):
    if g["c1"] is None or g["c1"] >= 50 or g["tw2"] is None:
        return "no contact"
    l = g["c1"] - g["tw2"]
    return "lead>=3" if l >= 3 else "lead 0..2" if l >= 0 else "lead<0"
def cls_rank(g):
    r = room.get(g["gid"])
    if r is None or r["tw2_rank_from_front"] is None:
        return "?"
    return "tw2 front (rank 0)" if r["tw2_rank_from_front"] == 0 else "rank 1" if r["tw2_rank_from_front"] == 1 else "rank 2+"
for name, f in (("the second tower's lead in v17's record", cls_lead), ("tower 2's rank from the front among the opening sites", cls_rank)):
    print("\n by %s: mean kd0-49 of each bot on those scripts" % name)
    groups = defaultdict(list)
    for gid in piv.index:
        if gid in G:
            groups[f(G[gid])].append(gid)
    for k in sorted(groups):
        ids = groups[k]
        print("   %-22s n %3d: " % (k, len(ids)) + "  ".join("%s %.1f" % (b, piv.loc[ids, b].mean()) for b in bots) + "   | v11-v17 %+.1f (SE %.1f), v12-v17 %+.1f (SE %.1f), v16-v17 %+.1f (SE %.1f)" % (
            (piv.loc[ids, "v11"] - piv.loc[ids, "v17"]).mean(), (piv.loc[ids, "v11"] - piv.loc[ids, "v17"]).sem(), (piv.loc[ids, "v12"] - piv.loc[ids, "v17"]).mean(), (piv.loc[ids, "v12"] - piv.loc[ids, "v17"]).sem(),
            (piv.loc[ids, "v16"] - piv.loc[ids, "v17"]).mean(), (piv.loc[ids, "v16"] - piv.loc[ids, "v17"]).sem()))
# the best of the seven bots on each script: the floor the scripts allow among rules already written
best = piv.min(axis=1)
print("\n the lowest kd0-49 among the seven bots on each script: mean %.2f (v17 %.2f): %.2f HP a game below v17; v17 is the lowest (or tied) on %.0f%% of the scripts" % (best.mean(), piv["v17"].mean(), piv["v17"].mean() - best.mean(), 100 * (piv["v17"] <= best).mean()))
# where v17 is beaten by >= 5 HP by an earlier bot
worse = piv[(piv["v17"] - best) >= 5]
print(" scripts where an earlier bot loses 5+ HP less than v17: %d (%.0f%%); v17's kd0-49 there %.1f, the best %.1f" % (len(worse), 100.0 * len(worse) / len(piv), worse["v17"].mean(), worse.min(axis=1).mean()))
