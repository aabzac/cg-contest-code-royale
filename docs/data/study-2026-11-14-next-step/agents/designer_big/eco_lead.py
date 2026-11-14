"""How often the visible enemy mine lead (their standing mines >= ours + 2) holds from turn 50, what our queen does then,
and how it relates to results (v15+v16 Gold placement games; m.pkl from check_bk.py)."""
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
PROBE = {"v16": MAIN + "/replays/study/gold-v16-2026-11-14/probe", "v15": MAIN + "/replays/study/gold-v16-2026-11-14/probe-v15"}
m = pd.read_pickle(os.path.join(HERE, "m.pkl"))
rows = []
for ver, d in PROBE.items():
    t = pd.read_csv(d + "/turns.csv", usecols=["gid", "us", "t", "M", "income", "gold", "cmd", "what", "k250", "k500", "covFreeGold", "T", "hp"])
    t = t[t.gid.isin(set(m[m.ver == ver].gid))]
    a = t[t.us == 1].set_index(["gid", "t"])
    b = t[t.us == 0].set_index(["gid", "t"])[["M", "income"]].rename(columns={"M": "oM", "income": "oinc"})
    j = a.join(b, how="inner").reset_index()
    j["ver"] = ver
    rows.append(j)
j = pd.concat(rows)
w = j[(j.t >= 50) & (j.t < 150)]
w = w.assign(lead=(w.oM >= w.M + 2))
print("turns 50-149 (our turns alive): %d; enemy mines >= ours+2 on %.1f%%" % (len(w), 100 * w.lead.mean()))
g = w.groupby("gid").agg(leadTurns=("lead", "sum"), first=("t", lambda s: np.nan))
first = w[w.lead].groupby("gid").t.min()
mm = m.set_index("gid")
mm["leadTurns"] = g.leadTurns
mm["leadFirst"] = first
mm["leadAny"] = mm.leadTurns.fillna(0) > 0
print("games with the lead at some turn 50-149: %d of %d (%.0f%%); first turn median %.0f" % (
    mm.leadAny.sum(), len(mm), 100 * mm.leadAny.mean(), mm.leadFirst.median()))
print(mm.groupby("leadAny").agg(n=("won", "size"), rating=("rating", "mean"), won=("won", "mean")).round(3).to_string())
lw = w[w.lead]
print("\nOn lead turns: our income %.2f vs theirs %.2f; our mines %.2f vs %.2f; covered free gold sites %.2f; gold %.0f" % (
    lw.income.mean(), lw.oinc.mean(), lw.M.mean(), lw.oM.mean(), lw.covFreeGold.mean(), lw.gold.mean()))
print("  knight within 250: %.0f%%, within 500 (none within 250): %.0f%%, clear of 500: %.0f%%" % (
    100 * (lw.k250 > 0).mean(), 100 * ((lw.k500 > 0) & (lw.k250 == 0)).mean(), 100 * (lw.k500 == 0).mean()))
print("  our queen's command on lead turns (what):")
print((lw.cmd.astype(str) + ":" + lw.what.astype(str)).value_counts(normalize=True).head(8).round(3).to_string())
clear = lw[lw.k500 == 0]
print("  clear-of-500 lead turns with a covered free gold site: %.0f%% of lead turns" % (100 * ((lw.k500 == 0) & (lw.covFreeGold > 0)).mean()))
