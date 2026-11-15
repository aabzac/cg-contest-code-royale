"""(2) Offence, v17's 270 Gold games (v16 as reference on the headline rows): releases per game both sides, damage per release
by the enemy's towers / tower HP / distance / target cover; zero-damage and zero-contact releases; knights that never reach."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, fm, se  # noqa: E402


def enrich(m, t, w):
    """Per release: target's cover at release and at the expected arrival; exclusive window damage/contact; knights alive/near."""
    w = w.sort_values(["gid", "us", "t"]).copy()
    w["next"] = w.groupby(["gid", "us"]).t.shift(-1)
    # target queen's rows: for our release (us=1) target rows are us=0
    idx = {}
    for (gid, us), g in t.groupby(["gid", "us"]):
        idx[(gid, us)] = g.set_index("t")
    rows = []
    for r in w.itertuples():
        tg = idx[(r.gid, 1 - r.us)]
        own = idx[(r.gid, r.us)]
        T = tg.index.max()
        arr = int(r.t + 5 + max(0, np.ceil((r.dist - 250) / 100.0)))
        c0 = tg.towersCov.get(r.t, np.nan)
        hp0 = tg.hp.get(r.t, np.nan)
        ohp0 = own.hp.get(r.t, np.nan)
        ca = tg.towersCov.get(min(arr, T), np.nan)
        end = int(min(r.t + 35, T, (r.next + 5) if not np.isnan(r.next) else 10 ** 9))
        win = tg.loc[r.t + 1:end]
        con = win[win.k250 > 0]
        full = tg.loc[r.t + 1:min(r.t + 35, T)]
        rows.append((c0, ca, hp0, ohp0, arr, con.kd.sum(), len(con), win.k250.max() if len(win) else 0, win.k500.max() if len(win) else 0, win.k800.max() if len(win) else 0,
                     con.towersCov.mean() if len(con) else np.nan, T, full.eKnights.max() if len(full) else 0,
                     tg["T"].get(r.t, np.nan), tg.thpSum.get(r.t, np.nan)))
    cols = ["cov0", "covArr", "tgtHp", "ownHp", "arr", "xdmg", "xcontact", "max250", "max500", "max800", "covContact", "lastT", "maxAlive", "tgtT", "tgtThp"]
    w[cols] = pd.DataFrame(rows, index=w.index, columns=cols)
    w["late"] = (w.arr > w.lastT).astype(int)
    return w


def main():
    for ver in ("v17", "v16"):
        m, t, e, w = load(ver)
        n = len(m)
        cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "waves-%s.pkl" % ver)
        if os.path.exists(cache):
            w = pd.read_pickle(cache)
        else:
            w = enrich(m, t, w)
            w.to_pickle(cache)
        w = w.merge(m[["gid", "res", "rating"]], on="gid")
        wk = w[w.type == "K"]
        print("=" * 20, ver, n, "games")
        print("2a. Releases per game by type (a release = barracks of one type starting on one turn)")
        for us in (1, 0):
            x = w[w.us == us]
            k = x[x.type == "K"]
            ph = [len(k[(k.t >= lo) & (k.t < lo + 50)]) / n for lo in (0, 50, 100, 150, 200)]
            kn = [4 * k[(k.t >= lo) & (k.t < lo + 50)].barracks.sum() / n for lo in (0, 50, 100, 150, 200)]
            print("  %s: K %.2f/game (barracks-trainings %.2f = %.1f knights), A %.2f, G %.2f; K by phase %s; knights by phase %s; dist median %.0f mean %.0f; fwd %.3f" % (
                "us  " if us else "them", len(k) / n, k.barracks.sum() / n, 4 * k.barracks.sum() / n, len(x[x.type == "A"]) / n, len(x[x.type == "G"]) / n,
                " ".join("%.2f" % v for v in ph), " ".join("%.1f" % v for v in kn), k.dist.median(), k.dist.mean(), k.fwd.mean()))
        g = w[(w.us == 0) & (w.type == "G")]
        print("  opponents' giants: %d games (%.1f%%), first at turn median %.0f" % (g.gid.nunique(), 100 * g.gid.nunique() / n, g.groupby("gid").t.min().median() if len(g) else float("nan")))
        print("\n2b. By result: releases/game, damage per K release (35-turn window; and exclusive window), enemy towers at release, HP/tower, dist")
        for r in ("won race", "won kill", "lost race", "lost death"):
            ng = (m.res == r).sum()
            for us in (1, 0):
                x = wk[(wk.us == us) & (wk.res == r)]
                print("  %-10s n=%3d %s: rel %.1f knights %.1f dmg/rel %.2f (excl %.2f) eTow %.2f hp/tow %.0f dist %.0f goldLeft %.0f zero-dmg %.0f%% no-contact %.0f%%" % (
                    r, ng, "us  " if us else "them", len(x) / ng, 4 * x.barracks.sum() / ng, x.damage.mean(), x.xdmg.mean(), x.enemyTowers.mean(),
                    (x.enemyTowerHp / x.enemyTowers.clip(lower=1)).mean(), x.dist.mean(), x.goldLeft.mean(), 100 * (x.xdmg == 0).mean(), 100 * (x.xcontact == 0).mean()))
        print("\n2c. Damage per K release by phase (exclusive window = to the next release's spawn, at most 35 turns): n, dmg, zero-dmg share, no-contact share (no knight within 250), max knights within 250")
        for us in (1, 0):
            for lo, hi in ((0, 30), (30, 50), (50, 100), (100, 150), (150, 200), (200, 215), (215, 250)):
                x = wk[(wk.us == us) & (wk.t >= lo) & (wk.t < hi)]
                if not len(x):
                    continue
                print("  %s t%3d-%3d: n=%4d (%.2f/game) dmg %.2f [35w %.2f] zero-dmg %.0f%% no-contact %.0f%% max250 %.2f max800 %.2f of %.1f knights; eTow %.2f hp/tow %.0f dist %.0f cov0 %.2f covArr %.2f" % (
                    "us  " if us else "them", lo, hi - 1, len(x), len(x) / n, x.xdmg.mean(), x.damage.mean(), 100 * (x.xdmg == 0).mean(), 100 * (x.xcontact == 0).mean(),
                    x.max250.mean(), x.max800.mean(), 4 * x.barracks.mean(), x.enemyTowers.mean(), (x.enemyTowerHp / x.enemyTowers.clip(lower=1)).mean(), x.dist.mean(), x.cov0.mean(), x.covArr.mean()))
        late = wk[wk.t >= 50]
        print("\n2d. From turn 50: damage per K release (exclusive window) by the target queen's cover at release (cov0) and at the expected arrival (covArr)")
        for us in (1, 0):
            x = late[late.us == us]
            for col in ("cov0", "covArr"):
                s = []
                for lo, hi, lab in ((0, 1, "0"), (1, 2, "1"), (2, 3, "2"), (3, 4, "3"), (4, 99, "4+")):
                    y = x[(x[col] >= lo) & (x[col] < hi)]
                    s.append("%s: n=%d (%.0f%%) dmg %.2f zero %.0f%%" % (lab, len(y), 100 * len(y) / len(x), y.xdmg.mean(), 100 * (y.xdmg == 0).mean()))
                print("  %s %s: %s" % ("us  " if us else "them", col, "; ".join(s)))
        print("\n2e. From turn 50: by enemy towers standing, enemy tower HP sum, release distance")
        for us in (1, 0):
            x = late[late.us == us]
            s = []
            for lo, hi in ((0, 2), (2, 4), (4, 6), (6, 99)):
                y = x[(x.enemyTowers >= lo) & (x.enemyTowers < hi)]
                s.append("tow %d-%s: n=%d dmg %.2f zero %.0f%%" % (lo, hi - 1 if hi < 99 else "+", len(y), y.xdmg.mean(), 100 * (y.xdmg == 0).mean()))
            print("  %s %s" % ("us  " if us else "them", "; ".join(s)))
            s = []
            for lo, hi in ((0, 1000), (1000, 2000), (2000, 3000), (3000, 4000), (4000, 9999)):
                y = x[(x.enemyTowerHp >= lo) & (x.enemyTowerHp < hi)]
                s.append("thp %d-%d: n=%d dmg %.2f zero %.0f%%" % (lo, hi, len(y), y.xdmg.mean(), 100 * (y.xdmg == 0).mean()))
            print("  %s %s" % ("us  " if us else "them", "; ".join(s)))
            s = []
            for lo, hi in ((0, 500), (500, 700), (700, 900), (900, 1100), (1100, 1300), (1300, 9999)):
                y = x[(x.dist >= lo) & (x.dist < hi)]
                s.append("dist %d-%d: n=%d (%.0f%%) dmg %.2f zero %.0f%% noContact %.0f%%" % (lo, hi, len(y), 100 * len(y) / len(x), y.xdmg.mean(), 100 * (y.xdmg == 0).mean(), 100 * (y.xcontact == 0).mean()))
            print("  %s %s" % ("us  " if us else "them", "; ".join(s)))
        print("\n2f. OLS of exclusive damage per K release from turn 50: dmg ~ covArr + enemyTowers + dist/100 + barracks + (t-150)/50")
        for us in (1, 0):
            x = late[(late.us == us)].dropna(subset=["covArr"])
            X = np.column_stack([np.ones(len(x)), x.covArr, x.enemyTowers, x.dist / 100, x.barracks, (x.t - 150) / 50])
            y = x.xdmg.values.astype(float)
            b, *_ = np.linalg.lstsq(X, y, rcond=None)
            resid = y - X @ b
            cov = np.linalg.inv(X.T @ X) * resid.var(ddof=X.shape[1])
            sd = np.sqrt(np.diag(cov))
            print("  %s n=%d: %s" % ("us  " if us else "them", len(x), ", ".join("%s %+.2f (se %.2f)" % (nm, bb, ss) for nm, bb, ss in zip(["const", "covArr", "eTowers", "dist/100", "barracks", "(t-150)/50"], b, sd))))
        print("\n2g. Our releases from turn 50 that do damage vs none: profiles")
        x = late[late.us == 1]
        for lab, y in (("dmg 0", x[x.xdmg == 0]), ("dmg 1-3", x[(x.xdmg >= 1) & (x.xdmg <= 3)]), ("dmg 4-9", x[(x.xdmg >= 4) & (x.xdmg <= 9)]), ("dmg 10+", x[x.xdmg >= 10])):
            print("  %-8s n=%4d (%.0f%%): barracks %.2f dist %.0f eTow %.2f thp %.0f cov0 %.2f covArr %.2f covContact %.2f max250 %.2f max800 %.2f contact %.1f tgtHp %.0f" % (
                lab, len(y), 100 * len(y) / len(x), y.barracks.mean(), y.dist.mean(), y.enemyTowers.mean(), y.enemyTowerHp.mean(), y.cov0.mean(), y.covArr.mean(),
                y.covContact.mean(), y.max250.mean(), y.max800.mean(), y.xcontact.mean(), y.tgtHp.mean()))
        print("  share of all damage from turn 50 delivered by the top 10%% of releases: %.0f%%; by releases with covArr<=1: %.0f%% (they are %.0f%% of releases)" % (
            100 * x.sort_values("xdmg", ascending=False).head(len(x) // 10).xdmg.sum() / x.xdmg.sum(), 100 * x[x.covArr <= 1].xdmg.sum() / x.xdmg.sum(), 100 * (x.covArr <= 1).mean()))
        print("\n2h. Knights that never reach: our K releases from turn 50, by how many of the release's knights came within 250 / 500 / 800 of the enemy queen (max simultaneous)")
        for us in (1, 0):
            x = late[late.us == us]
            kn = 4 * x.barracks
            print("  %s: n=%d knights/release %.2f | none within 800: %.0f%% | none within 500: %.0f%% | none within 250: %.0f%% | mean max within 250: %.2f (%.0f%% of knights), within 500: %.2f, within 800: %.2f" % (
                "us  " if us else "them", len(x), kn.mean(), 100 * (x.max800 == 0).mean(), 100 * (x.max500 == 0).mean(), 100 * (x.max250 == 0).mean(),
                x.max250.mean(), 100 * (x.max250 / kn).clip(upper=1).mean(), x.max500.mean(), x.max800.mean()))
        print("\n2i. One barracks vs two (sync) from turn 100: per release and per barracks")
        for us in (1, 0):
            for nb in (1, 2):
                x = wk[(wk.us == us) & (wk.t >= 100) & (wk.barracks == nb)]
                if len(x):
                    print("  %s %d barracks: n=%d dmg %.2f (per barracks %.2f) dist %.0f zero %.0f%% max250 %.2f" % ("us  " if us else "them", nb, len(x), x.xdmg.mean(), x.xdmg.mean() / nb, x.dist.mean(), 100 * (x.xdmg == 0).mean(), x.max250.mean()))
        print("\n2j. HP dealt / taken by knights per game by phase and result")
        tt = t.merge(m[["gid", "res"]], on="gid")
        for r in ("won race", "lost race", "won kill", "lost death"):
            ng = (m.res == r).sum()
            a = tt[(tt.us == 1) & (tt.res == r)]
            b = tt[(tt.us == 0) & (tt.res == r)]
            pa = [a[(a.t >= lo) & (a.t < lo + 50)].kd.sum() / ng for lo in (0, 50, 100, 150, 200)]
            pb = [b[(b.t >= lo) & (b.t < lo + 50)].kd.sum() / ng for lo in (0, 50, 100, 150, 200)]
            print("  %-10s n=%3d: we take %s = %.1f (towers %.1f) | we deal %s = %.1f (towers %.1f)" % (
                r, ng, "/".join("%.1f" % v for v in pa), sum(pa), a.td.sum() / ng, "/".join("%.1f" % v for v in pb), sum(pb), b.td.sum() / ng))
        print("\n2k. HP per knight trained by phase (target's kd in phase / knights released in phase)")
        for us in (1, 0):
            s = []
            for lo in (0, 50, 100, 150, 200):
                kn = 4 * wk[(wk.us == us) & (wk.t >= lo) & (wk.t < lo + 50)].barracks.sum()
                d = t[(t.us == 1 - us) & (t.t >= lo) & (t.t < lo + 50)].kd.sum()
                s.append("%d: %.2f" % (lo, d / kn))
            print("  %s knights: %s" % ("our  " if us else "their", "; ".join(s)))
        print()


main()
