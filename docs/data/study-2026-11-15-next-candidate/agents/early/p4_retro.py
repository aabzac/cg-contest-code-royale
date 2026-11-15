"""The proxy's matrix as a within-script natural experiment: the same opponent script (same map, same recorded opponent
commands), different bots of ours (v11..v17). Does the bot that has two towers at the first contact lose less HP on turns
0-49 than the bot that has one, on the SAME script? Script fixed effects + bot fixed effects."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import MAIN, ols, se_mean, ms  # noqa: E402

r = pd.read_csv(MAIN + "/replays/study/pv7-2026-11-15/retro.csv")
r["kd49"] = r.kd0 + r.kd25
r["kd99"] = r.kd0 + r.kd25 + r.kd50 + r.kd75
print("rows", len(r), "scripts", r.gid.nunique(), "bots", sorted(r.bot.unique()), "versions", sorted(r.version.unique()))
# identity check: bot == version rows repeat the record
own = r[r.bot == r.version]
print("own rows: lineDiffs==0 in %.1f %%" % (100 * (own.lineDiffs == 0).mean()))
print("divergence before t50 by bot (share of scripts):")
for b in sorted(r.bot.unique()):
    x = r[r.bot == b]
    print("  %s: n %d, diverge<50 %.1f %%, kd49 %.2f, firstContact med %.0f, towersAtContact mean %.2f, share with 1 tower %.0f %%" % (
        b, len(x), 100 * ((x.diverge >= 0) & (x.diverge < 50)).mean(), x.kd49.mean(), x.firstContact[x.firstContact >= 0].median(), x.towersAtContact[x.firstContact >= 0].mean(),
        100 * (x.towersAtContact[x.firstContact >= 0] == 1).mean()))

print("\n== levels on v17's scripts by bot")
s17 = r[r.version == "v17"]
for b in sorted(s17.bot.unique()):
    x = s17[s17.bot == b]
    c = x[(x.firstContact >= 0) & (x.firstContact < 50)]
    print("  %s: n %d kd0 %.2f kd25 %.2f kd49 %.2f +- %.2f | contact<50 in %d, towersAtContact 1: %.0f %%, 2: %.0f %%; kd49 with 1 tower %.2f (n %d), with 2+ %.2f (n %d)" % (
        b, len(x), x.kd0.mean(), x.kd25.mean(), x.kd49.mean(), se_mean(x.kd49), len(c), 100 * (c.towersAtContact == 1).mean(), 100 * (c.towersAtContact >= 2).mean(),
        c[c.towersAtContact == 1].kd49.mean(), (c.towersAtContact == 1).sum(), c[c.towersAtContact >= 2].kd49.mean(), (c.towersAtContact >= 2).sum()))


def within(df, bots, label):
    """Script FE + bot FE regression of kd49 on two = (towersAtContact >= 2), over scripts where every bot has a contact < 50."""
    x = df[df.bot.isin(bots) & (df.firstContact >= 0) & (df.firstContact < 50)].copy()
    cnt = x.groupby("gid").bot.nunique()
    x = x[x.gid.isin(cnt[cnt == len(bots)].index)]
    x["two"] = (x.towersAtContact >= 2).astype(float)
    # demean by script and by bot (two-way FE for a balanced panel)
    for col in ("kd49", "two", "firstContact", "kd99"):
        x[col + "_d"] = x[col] - x.groupby("gid")[col].transform("mean") - x.groupby("bot")[col].transform("mean") + x[col].mean()
    varying = x.groupby("gid").two.nunique()
    nv = (varying > 1).sum()
    # OLS on demeaned with cluster-robust SE by script
    for ycol in ("kd49", "kd99"):
        for cols in (["two_d"], ["two_d", "firstContact_d"]):
            X = x[cols].values
            y = x[ycol + "_d"].values
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            res = y - X @ b
            XtXi = np.linalg.pinv(X.T @ X)
            meat = np.zeros((X.shape[1], X.shape[1]))
            for g, idx in x.groupby("gid").indices.items():
                s = X[idx].T @ res[idx]
                meat += np.outer(s, s)
            se = np.sqrt(np.diag(XtXi @ meat @ XtXi))
            print("  %s | %s ~ %s: scripts %d (two differs across bots in %d), rows %d: two = %+.2f +- %.2f%s" % (
                label, ycol, "+".join(cols), x.gid.nunique(), nv, len(x), b[0], se[0], (" ; firstContact %+.2f +- %.2f" % (b[1], se[1])) if len(cols) > 1 else ""))
    return x


print("\n== within-script effect of having two towers at the first contact")
for bots in (["v12", "v13", "v14", "v15", "v16"], ["v13", "v14", "v15", "v16"], ["v14", "v15"], ["v15", "v16"], ["v11", "v12"], ["v16", "v17"]):
    within(r, bots, "all Gold scripts, bots " + ",".join(bots))
for bots in (["v12", "v13", "v14", "v15", "v16"], ["v14", "v15"]):
    within(r[r.version == "v17"], bots, "v17's scripts, bots " + ",".join(bots))
    within(r[r.version.isin(["v15", "v16", "v17"])], bots, "v15-v17 scripts, bots " + ",".join(bots))

# pairwise: scripts where bot A has 1 tower and bot B has 2 at contact
print("\n== pairwise on the same script: one bot with 1 tower at contact, the other with 2+ (kd49 difference: one-tower bot less two-tower bot)")
piv_t = r.pivot(index="gid", columns="bot", values="towersAtContact")
piv_k = r.pivot(index="gid", columns="bot", values="kd49")
piv_c = r.pivot(index="gid", columns="bot", values="firstContact")
for a, b in (("v14", "v15"), ("v13", "v14"), ("v12", "v13"), ("v15", "v16"), ("v16", "v17"), ("v12", "v15"), ("v12", "v16")):
    ok = (piv_c[a] >= 0) & (piv_c[a] < 50) & (piv_c[b] >= 0) & (piv_c[b] < 50)
    m1 = ok & (piv_t[a] == 1) & (piv_t[b] >= 2)
    m2 = ok & (piv_t[a] >= 2) & (piv_t[b] == 1)
    same = ok & ((piv_t[a] >= 2) == (piv_t[b] >= 2))
    d1 = (piv_k[a] - piv_k[b])[m1]
    d2 = (piv_k[b] - piv_k[a])[m2]
    dsame = (piv_k[a] - piv_k[b])[same]
    allv = np.concatenate([d1.values, d2.values])
    print("  %s vs %s: %s has 1 & %s has 2+: n %d, diff %s; reverse: n %d, diff %s; pooled (1-tower bot less 2-tower bot) n %d: %s; same tower class n %d: a-b %s; c1 diff in pooled %.2f" % (
        a, b, a, b, len(d1), ms(d1), len(d2), ms(d2), len(allv), ms(allv), same.sum(), ms(dsame),
        np.concatenate([(piv_c[a] - piv_c[b])[m1].values, (piv_c[b] - piv_c[a])[m2].values]).mean() if len(allv) else float("nan")))
