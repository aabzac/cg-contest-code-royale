"""(3) The close races of v17 (v16 beside): margins, the last 60 turns on both sides, and the end-game levers.
Definitions:
  race           250 traced turns, both queens alive; margin = our HP - theirs after turn 249
  needed         HP of extra damage (or HP saved) that flips a lost race: -margin + 1 at seat 1, -margin at seat 0 (CG ranks player 0
                 first on an equal score in every known game)
  release        waves.csv row type K (us=1): all our barracks start on that turn under TRAIN_SYNC
  lag(d)         empirical: turns from a release to the first HP the target loses, by the release distance (section C)
  in time        release turn t with t + lagmin(d) <= 249
"""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, boot_mean, fm, se  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def lagmin(d):
    """Earliest turn offset of the first damage after a release from distance d (spawn at the end of t+4, 100 a turn from t+5,
    contact at about 50): calibrated in section C."""
    return 5 + max(0, math.ceil((d - 60) / 100.0)) - 1 + 1


def main():
    for ver in ("v17", "v16"):
        m, t, e, w = load(ver)
        wx = pd.read_pickle(os.path.join(HERE, "waves-%s.pkl" % ver))
        n = len(m)
        races = m[(m.race == 1) & (m.removed == 0)].copy()
        races["needed"] = np.where(races.oseat == 1, -races.margin + 1, -races.margin)
        lost = races[races.won == 0]
        won = races[races.won == 1]
        print("=" * 20, ver, "races %d: won %d lost %d; equal scores: %s" % (len(races), len(won), len(lost),
              races[races.margin == 0][["gid", "oseat", "won", "hpEnd", "opp", "rating"]].to_dict("records")))
        print("A. margins")
        for lab, x in (("lost", lost), ("won", won)):
            a = x.margin.abs()
            print("  %s n=%d: |margin| median %.0f mean %.1f; <=1: %d, <=2: %d, <=3: %d, <=5: %d, <=10: %d, 11-20: %d, >20: %d" % (
                lab, len(x), a.median(), a.mean(), (a <= 1).sum(), (a <= 2).sum(), (a <= 3).sum(), (a <= 5).sum(), (a <= 10).sum(), ((a > 10) & (a <= 20)).sum(), (a > 20).sum()))
        print("  lost races by HP needed to flip (seat-aware): %s" % ", ".join("<=%d: %d" % (k, (lost.needed <= k).sum()) for k in (1, 2, 3, 4, 5, 6, 8, 10, 15, 20)))
        print("  lost races by seat: seat0 %d seat1 %d; won: seat0 %d seat1 %d" % ((lost.oseat == 0).sum(), (lost.oseat == 1).sum(), (won.oseat == 0).sum(), (won.oseat == 1).sum()))

        # index turns
        tu = t[t.us == 1].set_index(["gid", "t"]).sort_index()
        tt = t[t.us == 0].set_index(["gid", "t"]).sort_index()

        def at(df, gid, T, col):
            try:
                return df.at[(gid, T), col]
            except KeyError:
                return np.nan

        # C. empirical lag
        if ver == "v17":
            print("\nC. Empirical lag from a release to the first HP the target loses (releases with exclusive damage > 0, both sides), by distance")
            rows = []
            for r in wx[(wx.type == "K") & (wx.xdmg > 0)].itertuples():
                tg = (tt if r.us == 1 else tu)
                try:
                    g = tg.loc[r.gid]
                except KeyError:
                    continue
                g = g.loc[r.t + 1:r.t + 35]
                f = g[(g.kd > 0)]
                if len(f):
                    rows.append((r.us, r.dist, f.index[0] - r.t, r.t))
            L = pd.DataFrame(rows, columns=["us", "dist", "lag", "t"])
            for lo, hi in ((0, 400), (400, 600), (600, 800), (800, 1000), (1000, 1200), (1200, 1400), (1400, 2000)):
                x = L[(L.dist >= lo) & (L.dist < hi)]
                if len(x):
                    print("   dist %4d-%4d n=%4d lag min %d q10 %.0f median %.0f q90 %.0f | formula lagmin(mid) %d" % (lo, hi, len(x), x.lag.min(), x.lag.quantile(.1), x.lag.median(), x.lag.quantile(.9), lagmin((lo + hi) / 2)))

        # B. the last 60 turns by bucket
        k = wx[(wx.type == "K")].copy()
        k["lagmin"] = k.dist.apply(lagmin)
        k["intime"] = (k.t + k.lagmin <= 249).astype(int)
        ours = k[k.us == 1]
        theirs = k[k.us == 0]

        def bucket_stats(x, lab):
            ids = set(x.gid)
            if not ids:
                return
            a = t[(t.us == 1) & t.gid.isin(ids)]
            b = t[(t.us == 0) & t.gid.isin(ids)]
            ng = len(ids)
            o = ours[ours.gid.isin(ids)]
            th = theirs[theirs.gid.isin(ids)]

            def per(df, lo, hi=250):
                return df[(df.t >= lo) & (df.t < hi)].kd.sum() / ng
            hp = {T: (a[a.t == T].hp.mean(), b[b.t == T].hp.mean()) for T in (150, 190, 200, 220, 240)}
            lead = {T: ((a[a.t == T].set_index("gid").hp - b[b.t == T].set_index("gid").hp) > 0).mean() for T in (100, 150, 190, 200, 220, 240)}
            o190 = o[o.t >= 190]
            th190 = th[th.t >= 190]
            g249 = a[a.t == 249].gold
            og249 = b[b.t == 249].gold
            print("  %-14s n=%3d | HP us/them t150 %.1f/%.1f t190 %.1f/%.1f t200 %.1f/%.1f t220 %.1f/%.1f t240 %.1f/%.1f | we lead at t100 %.0f%% t150 %.0f%% t190 %.0f%% t200 %.0f%% t220 %.0f%% t240 %.0f%%" % (
                lab, ng, hp[150][0], hp[150][1], hp[190][0], hp[190][1], hp[200][0], hp[200][1], hp[220][0], hp[220][1], hp[240][0], hp[240][1],
                100 * lead[100], 100 * lead[150], 100 * lead[190], 100 * lead[200], 100 * lead[220], 100 * lead[240]))
            print("       HP lost to knights: we t190+ %.2f (t200+ %.2f, t220+ %.2f, t240+ %.2f) | they t190+ %.2f (t200+ %.2f, t220+ %.2f, t240+ %.2f)" % (
                per(a, 190), per(a, 200), per(a, 220), per(a, 240), per(b, 190), per(b, 200), per(b, 220), per(b, 240)))
            print("       our releases t190+: %.2f/game (%.1f knights), in time %.2f, too late %.2f (%.0f%% of them; gold in them %.0f/game); dmg per in-time release %.2f, zero %.0f%%; dist %.0f; barracks %.2f" % (
                len(o190) / ng, 4 * o190.barracks.sum() / ng, o190.intime.sum() / ng, (1 - o190.intime).sum() / ng, 100 * (1 - o190.intime).mean() if len(o190) else 0,
                80 * o190[o190.intime == 0].barracks.sum() / ng, o190[o190.intime == 1].xdmg.mean(), 100 * (o190[o190.intime == 1].xdmg == 0).mean(), o190.dist.mean(), o190.barracks.mean()))
            print("       their releases t190+: %.2f/game (%.1f knights), in time %.2f, too late %.2f; dmg per in-time release %.2f, zero %.0f%%; dist %.0f" % (
                len(th190) / ng, 4 * th190.barracks.sum() / ng, th190.intime.sum() / ng, (1 - th190.intime).sum() / ng, th190[th190.intime == 1].xdmg.mean(),
                100 * (th190[th190.intime == 1].xdmg == 0).mean(), th190.dist.mean()))
            print("       gold at turn 249 (start): us mean %.0f median %.0f, >=80 in %.0f%%, >=160 %.0f%% | them mean %.0f, >=80 in %.0f%% | our income t200 %.2f them %.2f | our barracks at 249: %.2f; towers us/them at 249 %.2f/%.2f" % (
                g249.mean(), g249.median(), 100 * (g249 >= 80).mean(), 100 * (g249 >= 160).mean(), og249.mean(), 100 * (og249 >= 80).mean(),
                a[a.t == 200].income.mean(), b[b.t == 200].income.mean(), a[a.t == 249].B.mean(), a[a.t == 249]["T"].mean(), b[b.t == 249]["T"].mean()))

        print("\nB. The last 60 turns by bucket")
        for lab, x in (("lost <=3", lost[lost.margin.abs() <= 3]), ("lost <=5", lost[lost.margin.abs() <= 5]), ("lost <=10", lost[lost.margin.abs() <= 10]),
                       ("lost >10", lost[lost.margin.abs() > 10]), ("won <=3", won[won.margin.abs() <= 3]), ("won <=5", won[won.margin.abs() <= 5]),
                       ("won <=10", won[won.margin.abs() <= 10]), ("won >10", won[won.margin.abs() > 10])):
            bucket_stats(x, lab)

        # who led when: lost races
        print("\nB2. Lost races: where the lead was lost. our lead (our HP - theirs) at t=150/190/200/220 vs the final margin")
        rows = []
        for r in lost.itertuples():
            d = {T: at(tu, r.gid, T, "hp") - at(tt, r.gid, T, "hp") for T in (50, 100, 150, 190, 200, 220)}
            kd_us = t[(t.gid == r.gid) & (t.us == 1) & (t.t >= 200)].kd.sum()
            kd_th = t[(t.gid == r.gid) & (t.us == 0) & (t.t >= 200)].kd.sum()
            rows.append((r.gid, r.margin, r.needed, d[50], d[100], d[150], d[190], d[200], d[220], kd_us, kd_th))
        lr = pd.DataFrame(rows, columns=["gid", "margin", "needed", "d50", "d100", "d150", "d190", "d200", "d220", "kdUs200", "kdTh200"])
        for lab, x in (("all lost", lr), ("needed<=5", lr[lr.needed <= 5]), ("needed<=10", lr[lr.needed <= 10])):
            print("  %-10s n=%d: ahead or level at t50 %d, t100 %d, t150 %d, t190 %d, t200 %d, t220 %d | mean lead t50 %.1f t100 %.1f t150 %.1f t200 %.1f final %.1f | HP lost from t200: us %.2f them %.2f" % (
                lab, len(x), (x.d50 >= 0).sum(), (x.d100 >= 0).sum(), (x.d150 >= 0).sum(), (x.d190 >= 0).sum(), (x.d200 >= 0).sum(), (x.d220 >= 0).sum(),
                x.d50.mean(), x.d100.mean(), x.d150.mean(), x.d200.mean(), x.margin.mean(), x.kdUs200.mean(), x.kdTh200.mean()))
        x = lr[lr.needed <= 10]
        print("  close lost races (needed<=10, n=%d): the swing from t200 (our kd - their kd from t200) mean %.2f; lost the lead after t200 (ahead at 200, lost): %d; behind at 200: %d; level: %d" % (
            len(x), (x.kdUs200 - x.kdTh200).mean(), (x.d200 > 0).sum(), (x.d200 < 0).sum(), (x.d200 == 0).sum()))
        print("    those behind at t200 (LATE_HOLD off): our kd from 200 mean %.2f, their kd from 200 %.2f; those ahead at t200 (LATE_HOLD on): our kd %.2f, their kd %.2f" % (
            x[x.d200 <= 0].kdUs200.mean(), x[x.d200 <= 0].kdTh200.mean(), x[x.d200 > 0].kdUs200.mean(), x[x.d200 > 0].kdTh200.mean()))
        # won races the same split
        rows = []
        for r in won.itertuples():
            d200 = at(tu, r.gid, 200, "hp") - at(tt, r.gid, 200, "hp")
            kd_us = t[(t.gid == r.gid) & (t.us == 1) & (t.t >= 200)].kd.sum()
            kd_th = t[(t.gid == r.gid) & (t.us == 0) & (t.t >= 200)].kd.sum()
            rows.append((r.gid, r.margin, d200, kd_us, kd_th))
        wr = pd.DataFrame(rows, columns=["gid", "margin", "d200", "kdUs200", "kdTh200"])
        print("  won races n=%d: ahead at t200 %d, behind or level %d (came back after 200); HP lost from t200: us %.2f them %.2f; won races ahead at 200: us %.2f them %.2f; behind at 200: us %.2f them %.2f" % (
            len(wr), (wr.d200 > 0).sum(), (wr.d200 <= 0).sum(), wr.kdUs200.mean(), wr.kdTh200.mean(), wr[wr.d200 > 0].kdUs200.mean(), wr[wr.d200 > 0].kdTh200.mean(),
            wr[wr.d200 <= 0].kdUs200.mean(), wr[wr.d200 <= 0].kdTh200.mean()))
        allr = pd.concat([lr.assign(won=0)[["gid", "d200", "kdUs200", "kdTh200", "won"]], wr.assign(won=1)[["gid", "d200", "kdUs200", "kdTh200", "won"]]])
        for lab, x in (("ahead at 200 (hold)", allr[allr.d200 > 0]), ("behind/level at 200 (no hold)", allr[allr.d200 <= 0])):
            print("  races %-30s n=%3d: won %.0f%%; HP lost from t200: us %s, them %s" % (lab, len(x), 100 * x.won.mean(), fm(x.kdUs200), fm(x.kdTh200)))
        for lab, x in (("|lead at 200| <= 5", allr[allr.d200.abs() <= 5]), ("|lead at 200| <= 10", allr[allr.d200.abs() <= 10])):
            a = x[x.d200 > 0]
            b = x[x.d200 <= 0]
            print("  races %-22s ahead n=%d won %.0f%% us %.2f them %.2f | behind/level n=%d won %.0f%% us %.2f them %.2f" % (
                lab, len(a), 100 * a.won.mean(), a.kdUs200.mean(), a.kdTh200.mean(), len(b), 100 * b.won.mean(), b.kdUs200.mean(), b.kdTh200.mean()))
        print()
        lr.to_pickle(os.path.join(HERE, "lostraces-%s.pkl" % ver))
        races.to_pickle(os.path.join(HERE, "races-%s.pkl" % ver))


main()
