"""(2) v17's opening timeline against the opponents' first wave; (3) the state at the first contact."""
import os
import pickle
import sys
from collections import Counter

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, boot_ci, logit_fit, se_mean, show, ms  # noqa: E402

name = sys.argv[1] if len(sys.argv) > 1 else "v17"
f = pickle.load(open(os.path.join(HERE, "feat2-%s.pkl" % name), "rb"))
us = f[f.us == 1].reset_index(drop=True)
th = f[f.us == 0].reset_index(drop=True)


def q(x):
    x = np.asarray(x, float)
    n = len(x)
    x = x[~np.isnan(x)]
    if not len(x):
        return "-"
    p = np.percentile(x, [10, 25, 50, 75, 90])
    return "med %.0f (q10 %.0f, q25 %.0f, q75 %.0f, q90 %.0f; mean %.1f; n %d of %d)" % (p[2], p[0], p[1], p[3], p[4], x.mean(), len(x), n)


print("== %s: the opening timeline (turn numbers; us=our queen, them=the opponents in the same games)" % name)
for col, label in (("mine1", "first mine built"), ("mine2", "second mine built"), ("barr1", "first knight barracks built"), ("rel1", "first knight release (train starts)"),
                   ("tower1", "first tower built"), ("tw1_500", "first tower at >=500 HP"), ("tw1_700", "first tower at >=700 HP"), ("tower2", "second tower built"),
                   ("tw2_500", "second tower at >=500"), ("tw2_700", "second tower at >=700"), ("tower3", "third tower built"), ("tower4", "fourth tower built"), ("mine3", "third mine built"),
                   ("c1", "first contact (enemy knight within 250)"), ("k800T", "enemy knight first within 800"), ("k500T", "enemy knight first within 500")):
    print("  %-40s us   %s" % (label, q(us[col])))
    print("  %-40s them %s" % ("", q(th[col])))
print("  opening (first 4 builds), us:", Counter(us.open).most_common(8))
print("  opening (first 4 builds), them:", Counter(th.open).most_common(12))
print("  towers at t25/t50: us %.2f / %.2f, them %.2f / %.2f; mines t25/t50: us %.2f / %.2f, them %.2f / %.2f; income t25/t50 us %.2f / %.2f them %.2f / %.2f" % (
    us.T25.mean(), us.T50.mean(), th.T25.mean(), th.T50.mean(), us.M25.mean(), us.M50.mean(), th.M25.mean(), th.M50.mean(), us.inc25.mean(), us.inc50.mean(), th.inc25.mean(), th.inc50.mean()))
print("  tower HP sum t25/t50: us %.0f / %.0f, them %.0f / %.0f" % (us.thp25.mean(), us.thp50.mean(), th.thp25.mean(), th.thp50.mean()))
print("  first tower HP at t20/25/30/40: us %.0f %.0f %.0f %.0f ; second tower HP at t25/30/40/50: us %.0f %.0f %.0f %.0f" % (
    us.tw1Hp20.mean(), us.tw1Hp25.mean(), us.tw1Hp30.mean(), us.tw1Hp40.mean(), us.tw2Hp25.mean(), us.tw2Hp30.mean(), us.tw2Hp40.mean(), us.tw2Hp50.mean()))

print("\n== the opponents' wave against us (incoming)")
for col, label in (("eRel1", "their first knight release turn"), ("eRel1Dist", "its distance to our queen"), ("eRel2", "their second release turn"), ("eRel3", "third"),
                   ("eRelMinDist50", "nearest release before t50")):
    print("  %-40s %s" % (label, q(us[col])))
print("  knights released before t25/30/35/40/50/75 (mean): %s" % " / ".join("%.1f" % us["eKn%d" % h].mean() for h in (25, 30, 35, 40, 50, 75)))
for h in (35, 50):
    c = Counter(np.minimum(us["eKn%d" % h], 16))
    print("  games by enemy knights released before t%d: %s" % (h, ", ".join("%d: %d (%.0f %%)" % (k, c[k], 100 * c[k] / len(us)) for k in sorted(c))))
print("  contact turn minus their release turn: %s" % q(us.c1 - us.eRel1))
print("  first contact before t50: %.0f %% of games; never: %d" % (100 * (us.c1 < 50).mean(), us.c1.isna().sum()))
print("  our release -> their contact: our rel1 %s; their c1 %s; our release dist %s" % (q(us.rel1), q(th.c1), q(us.rel1Dist)))

# By the number of knights before 50
print("\n== HP by t50 by the knights the opponent released before turn 50 (us)")
print("| knights released <t50 | games | kd 0-24 | kd 25-49 | kd 0-49 | kd 50-74 | won | opp rating | eRel1 | eRel1Dist | c1 |")
for lo, hi, lab in ((0, 1, "0"), (4, 5, "4"), (8, 9, "8"), (12, 13, "12"), (16, 99, "16+")):
    g = us[(us.eKn50 >= lo) & (us.eKn50 < hi)]
    if len(g):
        print("| %s | %d | %s | %s | %s | %s | %.0f %% | %.2f | %.1f | %.0f | %.1f |" % (lab, len(g), ms(g.kd0_25), ms(g.kd25_50), ms(g.kd0_50), ms(g.kd50_75), 100 * g.won.mean(), g.rating.mean(),
                                                                         g.eRel1.mean(), g.eRel1Dist.mean(), g.c1.mean()))

print("\n== (3) the state at the first contact (us), games with a contact before turn 50")
wc = us[us.c1 < 50].copy()
print("  games %d of %d; c1 %s" % (len(wc), len(us), q(wc.c1)))
print("  towers standing: %s" % ", ".join("%d: %d (%.0f %%)" % (k, v, 100 * v / len(wc)) for k, v in sorted(Counter(wc.c1T).items())))
print("  covering her: %s" % ", ".join("%d: %d" % (k, v) for k, v in sorted(Counter(wc.c1Cov).items())))
print("  tower1 HP at c1: %s" % q(wc.tw1HpAtC1))
print("  tower2 HP at c1 (0 = not built): %s" % q(wc.tw2HpAtC1))
print("  tower HP sum at c1: %s" % q(wc.c1ThpSum))
print("  queen -> nearest own tower at c1: %s" % q(wc.c1NearT.where(wc.c1NearT >= 0)))
print("  knights within 250/500/800 at c1: %.2f / %.2f / %.2f; their HP sum within 500: %.1f" % (wc.c1K250.mean(), wc.c1K500.mean(), wc.c1K800.mean(), wc.c1KHp500.mean()))
print("  activity on the contact turn:", Counter(wc.c1Act).most_common())
print("  activity on the turn before :", Counter(wc.c1ActPrev).most_common())
print("  activity when knights first within 500:", Counter(wc.k500Act).most_common())
print("  activity when knights first within 800:", Counter(wc.k800Act).most_common())


def adj(g, allg, label, col="kd0_50"):
    """Group row: n, HP by 50, win rate, win rate less the rating-expected one."""
    return "| %s | %d (%.0f %%) | %s | %s | %s | %.0f %% | %+.1f | %.2f | %.1f | %.0f | %.2f |" % (
        label, len(g), 100 * len(g) / len(allg), ms(g.kd0_50), ms(g.ep1Hp), ms(g.kd50_75), 100 * g.won.mean(), 100 * (g.won - g.pexp).mean(), g.rating.mean(), g.c1.mean(),
        g.eRel1Dist.mean(), g.eKn50.mean() / 4)


# expected win by rating alone (fit on all games of the version)
b, se, _, _ = logit_fit(us[["rating"]].values, us.won.values)
us["pexp"] = 1 / (1 + np.exp(-(b[0] + b[1] * us.rating)))
wc = us[us.c1 < 50].copy()
hdr = "| group | games | kd 0-49 | 1st episode HP | kd 50-74 | won | won less rating-expected (pp) | opp rating | c1 | eRel1Dist | releases <t50 |"
print("\n-- by own towers standing at the first contact")
print(hdr)
for T in (0, 1, 2, 3):
    g = wc[(wc.c1T == T) if T < 3 else (wc.c1T >= 3)]
    if len(g):
        print(adj(g, wc, "%s towers" % ("3+" if T == 3 else T)))
print("\n-- by the second tower against the first contact")
print(hdr)
d = wc.tower2 - wc.c1
for lab, m in (("t2 built 6+ turns before c1", d <= -6), ("t2 built 3-5 before", (d >= -5) & (d <= -3)), ("t2 built 1-2 before", (d >= -2) & (d <= -1)),
               ("t2 built on c1 or 1-2 after", (d >= 0) & (d <= 2)), ("t2 built 3-5 after", (d >= 3) & (d <= 5)), ("t2 6+ after or never", (d >= 6) | d.isna())):
    g = wc[m]
    if len(g):
        print(adj(g, wc, lab))
print("\n-- by tower1's HP at the contact")
print(hdr)
for lo, hi in ((0, 1), (1, 400), (400, 600), (600, 700), (700, 801)):
    g = wc[(wc.tw1HpAtC1 >= lo) & (wc.tw1HpAtC1 < hi)]
    if len(g):
        print(adj(g, wc, "tower1 HP %d-%d" % (lo, hi - 1)))
print("\n-- by tower2's HP at the contact")
print(hdr)
for lo, hi in ((0, 1), (1, 300), (300, 500), (500, 700), (700, 801)):
    g = wc[(wc.tw2HpAtC1 >= lo) & (wc.tw2HpAtC1 < hi)]
    if len(g):
        print(adj(g, wc, "tower2 HP %d-%d" % (lo, hi - 1)))
print("\n-- by total tower HP at the contact")
print(hdr)
for lo, hi in ((0, 500), (500, 800), (800, 1000), (1000, 1200), (1200, 1400), (1400, 9999)):
    g = wc[(wc.c1ThpSum >= lo) & (wc.c1ThpSum < hi)]
    if len(g):
        print(adj(g, wc, "tower HP sum %d-%d" % (lo, hi - 1)))
print("\n-- by the activity on the turn before the contact")
print(hdr)
for a, n in Counter(wc.c1ActPrev).most_common():
    g = wc[wc.c1ActPrev == a]
    print(adj(g, wc, str(a)))
print("\n-- by the activity when the knights are first within 500")
print(hdr)
for a, n in Counter(wc.k500Act).most_common():
    g = wc[wc.k500Act == a]
    print(adj(g, wc, str(a)))
print("\n-- by the queen's distance to her nearest tower at the contact")
print(hdr)
for lo, hi in ((-1, 0), (0, 100), (100, 150), (150, 250), (250, 400), (400, 9999)):
    g = wc[(wc.c1NearT >= lo) & (wc.c1NearT < hi)]
    if len(g):
        print(adj(g, wc, "nearT %d-%d" % (lo, hi)))
print("\n-- by cover at the contact (own towers covering the queen)")
print(hdr)
for c in (0, 1, 2, 3):
    g = wc[(wc.c1Cov == c) if c < 3 else (wc.c1Cov >= 3)]
    if len(g):
        print(adj(g, wc, "cover %s" % ("3+" if c == 3 else c)))
print("\n-- one tower at contact, split by what she does the turn before")
print(hdr)
one = wc[wc.c1T == 1]
for a, n in Counter(one.c1ActPrev).most_common():
    print(adj(one[one.c1ActPrev == a], wc, "1 tower, prev " + str(a)))
print("\n-- two towers at contact, split by tower2 HP")
print(hdr)
two = wc[wc.c1T == 2]
for lo, hi in ((1, 300), (300, 500), (500, 700), (700, 801)):
    g = two[(two.tw2HpAtC1 >= lo) & (two.tw2HpAtC1 < hi)]
    if len(g):
        print(adj(g, wc, "2 towers, tower2 HP %d-%d" % (lo, hi - 1)))
print("\n-- no contact before turn 50")
g = us[~(us.c1 < 50)]
print("  %d games, kd0-49 %.2f, won %.0f %%, less expected %+.1f pp, rating %.2f, eRel1 %s" % (len(g), g.kd0_50.mean(), 100 * g.won.mean(), 100 * (g.won - g.pexp).mean(), g.rating.mean(), q(g.eRel1)))

print("\n== where the HP goes on contact turns before t50 (us), per game")
n = len(us)
for k in ("topup", "buildTower", "walk", "kite", "other"):
    print("  %-11s %.2f HP on %.2f turns (%.2f a turn)" % (k, us["con_%sHp" % k].sum() / n, us["con_%s" % k].sum() / n, us["con_%sHp" % k].sum() / max(1, us["con_%s" % k].sum())))
for c in (0, 1, 2, 3):
    print("  cover %s: %.2f HP on %.2f turns (%.2f a turn);   towers standing %s: %.2f HP on %.2f turns (%.2f a turn)" % (
        "3+" if c == 3 else c, us["hpCov%d" % c].sum() / n, us["tCov%d" % c].sum() / n, us["hpCov%d" % c].sum() / max(1, us["tCov%d" % c].sum()),
        "3+" if c == 3 else c, us["hpT%d" % c].sum() / n, us["tT%d" % c].sum() / n, us["hpT%d" % c].sum() / max(1, us["tT%d" % c].sum())))
print("  them:")
n = len(th)
for k in ("topup", "buildTower", "walk", "kite", "other"):
    print("  %-11s %.2f HP on %.2f turns (%.2f a turn)" % (k, th["con_%sHp" % k].sum() / n, th["con_%s" % k].sum() / n, th["con_%sHp" % k].sum() / max(1, th["con_%s" % k].sum())))
for c in (0, 1, 2, 3):
    print("  cover %s: %.2f HP on %.2f turns (%.2f a turn);   towers standing %s: %.2f HP on %.2f turns (%.2f a turn)" % (
        "3+" if c == 3 else c, th["hpCov%d" % c].sum() / n, th["tCov%d" % c].sum() / n, th["hpCov%d" % c].sum() / max(1, th["tCov%d" % c].sum()),
        "3+" if c == 3 else c, th["hpT%d" % c].sum() / n, th["tT%d" % c].sum() / n, th["hpT%d" % c].sum() / max(1, th["tT%d" % c].sum())))
