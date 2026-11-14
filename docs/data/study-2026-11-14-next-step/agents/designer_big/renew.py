"""Our opening mines' exhaustion and the lag to the next mine (v15+v16 Gold placement)."""
import os
import numpy as np
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
PROBE = {"v16": MAIN + "/replays/study/gold-v16-2026-11-14/probe", "v15": MAIN + "/replays/study/gold-v16-2026-11-14/probe-v15"}
m = pd.read_pickle(os.path.join(HERE, "m.pkl")).set_index("gid")
E = []
T = []
for ver, d in PROBE.items():
    e = pd.read_csv(d + "/events.csv"); e = e[e.gid.isin(set(m[m.ver == ver].index))]
    t = pd.read_csv(d + "/turns.csv", usecols=["gid", "us", "t", "income", "M"]); t = t[t.gid.isin(set(m[m.ver == ver].index)) & (t.us == 1)]
    E.append(e); T.append(t)
e = pd.concat(E); t = pd.concat(T)
print("event/cause combos for our mines:")
print(e[(e.us == 1) & (e.kind == "MINE")].groupby(["event", "cause"]).size().to_string())
mine = e[(e.us == 1) & (e.kind == "MINE")]
ex = mine[(mine.event != "built") & (mine.cause.astype(str).str.contains("exh|gold|depl", case=False))]
first_ex = ex.groupby("gid").t.min()
built = mine[mine.event == "built"]
rows = []
for g, fx in first_ex.items():
    b = built[(built.gid == g) & (built.t > fx)].t
    nb = b.min() if len(b) else np.nan
    tg = t[t.gid == g].set_index("t").income
    inc_before = tg.get(fx - 1, np.nan)
    inc_after = tg.get(fx + 1, np.nan)
    rows.append((g, fx, nb, inc_before, inc_after))
r = pd.DataFrame(rows, columns=["gid", "fx", "nextBuilt", "incBefore", "incAfter"])
print("games with an exhausted own mine: %d of %d; first exhaustion t median %.0f (q25 %.0f q75 %.0f)" % (len(r), len(m), r.fx.median(), r.fx.quantile(.25), r.fx.quantile(.75)))
print("income just before / after: %.2f / %.2f; next own mine built after it: median lag %.0f turns (none in %.0f%%)" % (
    r.incBefore.mean(), r.incAfter.mean(), (r.nextBuilt - r.fx).median(), 100 * r.nextBuilt.isna().mean()))
# opening mines: first two built
op = built.sort_values("t").groupby("gid").head(2)
print("opening mines: maxMine mean %.2f, gold at build mean %.0f, homeDist %.0f" % (op.maxMine.mean(), op.gold.mean(), op.homeDist.mean()))
