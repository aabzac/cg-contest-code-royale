"""Section 3: which gaps correlate with winning once opponent rating is controlled; race margins; lever arithmetic."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load_all, logit_fit  # noqa: E402

m, t, e, w = load_all()
m["res"] = np.where(m.won == 1, np.where(m.race == 1, "won race", np.where(m.killed == 1, "won kill", "won other")),
                    np.where(m.race == 1, "lost race", np.where(m.died == 1, "lost death", "lost other")))
m = m[m.removed == 0].copy()  # opponent removed by referee: not a game
print("games without referee removals:", len(m))
wk = w[w.type == "K"]

# --- race margins
r = m[m.race == 1].copy()
r["margin"] = r.hpEnd - r.oppHpEnd
print("\n4a. HP margin at turn 250 in races (our HP - theirs); n=%d" % len(r))
lost = r[r.won == 0]
won = r[r.won == 1]
print("  lost races n=%d: margin median %.0f; within 1-3 HP: %d, 4-6: %d, 7-10: %d, 11-20: %d, >20: %d; ties (margin 0) %d" % (
    len(lost), lost.margin.median(), ((lost.margin >= -3) & (lost.margin < 0)).sum(), ((lost.margin >= -6) & (lost.margin < -3)).sum(), ((lost.margin >= -10) & (lost.margin < -6)).sum(),
    ((lost.margin >= -20) & (lost.margin < -10)).sum(), (lost.margin < -20).sum(), (lost.margin == 0).sum()))
print("  won races n=%d: margin median %.0f; within 1-3: %d, 4-6: %d, 7-10: %d, 11-20: %d, >20: %d" % (
    len(won), won.margin.median(), ((won.margin <= 3) & (won.margin > 0)).sum(), ((won.margin <= 6) & (won.margin > 3)).sum(), ((won.margin <= 10) & (won.margin > 6)).sum(),
    ((won.margin <= 20) & (won.margin > 10)).sum(), (won.margin > 20).sum()))
for k in (2, 4, 6, 8, 10):
    print("  a uniform +%d HP net shift flips %d lost races (and %d games where margin==0 resolved)" % (k, ((lost.margin >= -k) & (lost.margin < 0)).sum(), 0))

# --- per-game features at fixed turns
def at(T, col, us):
    a = t[(t.t == T) & (t.us == us)].set_index("gid")[col]
    return m.gid.map(a)


for T in (50, 100, 150):
    m["inc%d" % T] = at(T, "income", 1)
    m["oinc%d" % T] = at(T, "income", 0)
    m["mines%d" % T] = at(T, "M", 1)
    m["omines%d" % T] = at(T, "M", 0)
    m["tow%d" % T] = at(T, "T", 1)
    m["otow%d" % T] = at(T, "T", 0)
t = t.sort_values(["gid", "us", "t"])
t["earned"] = t.groupby(["gid", "us"]).income.cumsum() - t.income
for T in (100, 150):
    m["earn%d" % T] = at(T, "earned", 1)
    m["oearn%d" % T] = at(T, "earned", 0)


def kd_sum(us, lo, hi):
    a = t[(t.us == us) & (t.t >= lo) & (t.t < hi)].groupby("gid").kd.sum()
    return m.gid.map(a).fillna(0)


m["kdTaken50"] = kd_sum(1, 0, 50)
m["kdDealt50"] = kd_sum(0, 0, 50)
m["kdTakenL"] = kd_sum(1, 50, 250)
m["kdDealtL"] = kd_sum(0, 50, 250)
for us, nm in ((1, "rel"), (0, "orel")):
    b = wk[wk.us == us]
    m[nm + "100"] = m.gid.map(b[b.t < 100].groupby("gid").size()).fillna(0)
    m[nm + "150"] = m.gid.map(b[b.t < 150].groupby("gid").size()).fillna(0)
    m[nm + "dist"] = m.gid.map(b[b.t >= 30].groupby("gid").dist.mean())
    f = b.sort_values("t").groupby("gid").head(1).set_index("gid")
    m[nm + "1dist"] = m.gid.map(f.dist)
    m[nm + "1t"] = m.gid.map(f.t)
    m[nm + "1dmg"] = m.gid.map(f.damage)
m["oppG"] = m.gid.isin(set(w[(w.type == "G") & (w.us == 0)].gid)).astype(int)
mb = e[(e.event == "built") & (e.kind == "MINE")]
m["omineFwd"] = m.gid.map(mb[mb.us == 0].groupby("gid").fwd.mean())
ml = e[(e.event == "lost") & (e.kind == "MINE") & (e.cause == "creep")]
m["ourMinesKilled"] = m.gid.map(ml[ml.us == 1].groupby("gid").size()).fillna(0)
m["theirMinesKilled"] = m.gid.map(ml[ml.us == 0].groupby("gid").size()).fillna(0)
m.to_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "features.pkl"))

print("\n4b. Logistic regressions: won ~ rating + feature (z-scored feature; coefficient = change in log-odds per 1 SD), all games without removals alive at the feature's turn")
rows = []
feats = ["inc50", "oinc50", "inc100", "oinc100", "inc150", "oinc150", "mines100", "omines100", "tow100", "otow100", "earn100", "oearn100", "earn150", "oearn150",
         "rel100", "orel100", "rel150", "orel150", "reldist", "oreldist", "rel1dist", "orel1dist", "rel1t", "orel1t", "rel1dmg", "orel1dmg",
         "kdTaken50", "kdDealt50", "oppG", "omineFwd", "ourMinesKilled", "theirMinesKilled"]
for sub, cond in (("all", m.won >= 0), ("races only", m.race == 1)):
    print("  -- %s" % sub)
    base = m[cond]
    for f in feats:
        d = base[["won", "rating", f]].dropna()
        x = d[f].values.astype(float)
        sd = x.std()
        if sd == 0:
            continue
        z = (x - x.mean()) / sd
        res = logit_fit(np.column_stack([d.rating.values, z]), d.won.values.astype(float), ["rating", f])
        b, se = res[f]
        br, ser = res["rating"]
        print("     %-16s n=%3d mean %7.2f sd %6.2f | coef/SD %+.3f (z %+.1f) | rating coef %+.3f" % (f, len(d), x.mean(), sd, b, b / se, br))

print("\n4c. Joint model, games alive at 100: won ~ rating + inc100 + oinc100 + rel1dmg + orel1dmg + reldist + oppG (raw units)")
d = m[["won", "rating", "inc100", "oinc100", "rel1dmg", "orel1dmg", "reldist", "oppG", "race"]].dropna()
names = ["rating", "inc100", "oinc100", "rel1dmg", "orel1dmg", "reldist", "oppG"]
res = logit_fit(d[names].values.astype(float), d.won.values.astype(float), names)
for k, (b, se) in res.items():
    print("   %-10s %+.4f (se %.4f, z %+.1f)" % (k, b, se, b / se))
print("   n=%d" % len(d))
d2 = d[d.race == 1]
res = logit_fit(d2[names].values.astype(float), d2.won.values.astype(float), names)
print("  same, races only (n=%d):" % len(d2))
for k, (b, se) in res.items():
    print("   %-10s %+.4f (se %.4f, z %+.1f)" % (k, b, se, b / se))

print("\n4d. Races: HP budget, mean per game (won vs lost): knights dealt / taken before 50 and from 50; towers dealt/taken")
for lab, g in (("won race", won), ("lost race", lost)):
    gg = m[m.gid.isin(g.gid)]
    td_t = t[(t.us == 1) & t.gid.isin(g.gid)].groupby("gid").td.sum().mean()
    td_d = t[(t.us == 0) & t.gid.isin(g.gid)].groupby("gid").td.sum().mean()
    print("  %-9s n=%d start HP %.1f | dealt <50 %.1f, >=50 %.1f, towers %.1f | taken <50 %.1f, >=50 %.1f, towers %.1f | our rel <150 %.1f vs %.1f | income100 %.2f vs %.2f" % (
        lab, len(gg), gg.hpStart.mean(), gg.kdDealt50.mean(), gg.kdDealtL.mean(), td_d, gg.kdTaken50.mean(), gg.kdTakenL.mean(), td_t, gg.rel150.mean(), gg.orel150.mean(),
        gg.inc100.mean(), gg.oinc100.mean()))

print("\n4e. Lever arithmetic: in lost races, how many flip if our knights dealt X more HP from turn 50 (uniform shift)")
for X in (3, 5, 8, 10, 14):
    print("   +%2d HP dealt: %d of %d lost races flip (margin >= -%d); risk none (dealing more cannot lose a won race)" % (X, ((lost.margin >= -X) & (lost.margin < 0)).sum(), len(lost), X))
