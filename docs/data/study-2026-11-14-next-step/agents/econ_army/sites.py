"""Python port of cr.core.MapGen (java.util.Random + the referee's collision passes) to get every site of each game;
then, at the moment our bot picks its first knight barracks (the turn after its second mine), the rule's choice and the
alternatives: how much nearer the enemy corner the barracks could stand, and at what extra queen walk."""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load_all  # noqa: E402

W, H = 1920, 1000
GAP = 90
MASK = (1 << 48) - 1


class JRandom:
    def __init__(self, seed):
        self.s = (seed ^ 0x5DEECE66D) & MASK

    def next(self, bits):
        self.s = (self.s * 0x5DEECE66D + 0xB) & MASK
        r = self.s >> (48 - bits)
        if r >= 1 << (bits - 1) and bits == 32:
            r -= 1 << 32
        return r

    def nextInt(self, n):
        if (n & -n) == n:
            return (n * self.next(31)) >> 31
        while True:
            bits = self.next(31)
            val = bits % n
            if bits - val + (n - 1) < (1 << 31):
                return val


def sample(r, a, b):
    return r.nextInt(b - a + 1) + a


def resize(vx, vy, ln):
    lsq = vx * vx + vy * vy
    if lsq < 1e-12:
        return ln, 0.0
    l = math.sqrt(lsq)
    return vx / l * ln, vy / l * ln


def collision_check(ex, ey, er, em, unit, gap):
    changed = False
    n = len(ex)
    for i in range(n):
        rad = er[i]
        clamp = GAP + rad if em[i] == 0 else rad
        x, y = ex[i], ey[i]
        nx = clamp if x < clamp else (W - clamp if x > W - clamp else x)
        ny = clamp if y < clamp else (H - clamp if y > H - clamp else y)
        if not (unit[i] and nx == 0.0 and ny == 0.0):
            ex[i], ey[i] = nx, ny
        for j in range(n):
            if j == i:
                continue
            overlap = er[i] + er[j] + gap - math.sqrt((ex[i] - ex[j]) ** 2 + (ey[i] - ey[j]) ** 2)
            if overlap <= 1e-6:
                continue
            if em[i] == 0 and em[j] == 0:
                d1 = d2 = 0.5
            elif em[i] == 0:
                d1, d2 = 0.0, 1.0
            elif em[j] == 0:
                d1, d2 = 1.0, 0.0
            else:
                d1 = em[j] / (em[i] + em[j])
                d2 = em[i] / (em[i] + em[j])
            vx, vy = ex[j] - ex[i], ey[j] - ey[i]
            g = 20.0 if (em[i] == 0 and em[j] == 0) else 1.0
            rx, ry = resize(vx, vy, d1 * overlap + (0.0 if (em[i] == 0 and em[j] > 0) else g))
            if not (unit[i] and ex[i] - rx == 0.0 and ey[i] - ry == 0.0):
                ex[i], ey[i] = ex[i] - rx, ey[i] - ry
            rx, ry = resize(vx, vy, d2 * overlap + (0.0 if (em[j] == 0 and em[i] > 0) else g))
            if not (unit[j] and ex[j] + rx == 0.0 and ey[j] + ry == 0.0):
                ex[j], ey[j] = ex[j] + rx, ey[j] + ry
            changed = True
    return changed


def mapgen(seed):
    r = JRandom(seed)
    sample(r, 5, 20)  # queen HP
    pairs = 12
    ex, ey, er, em, un = [], [], [], [], []
    rate, gold = [], []
    for p in range(pairs):
        rt = sample(r, 1, 3)
        g = sample(r, 200, 250)
        rad = sample(r, 60, 90)
        x = r.nextInt(W)
        y = r.nextInt(H)
        ex += [float(x), float(W - x)]
        ey += [float(y), float(H - y)]
        er += [rad, rad]
        em += [0, 0]
        un += [False, False]
        rate += [rt, rt]
        gold += [g, g]
    for it in range(100):
        for p in range(pairs):
            a, b = 2 * p, 2 * p + 1
            mx = (ex[a] + (W - ex[b])) / 2.0
            my = (ey[a] + (H - ey[b])) / 2.0
            ex[a], ey[a] = mx, my
            ex[b], ey[b] = W - mx, H - my
        if not collision_check(ex, ey, er, em, un, GAP):
            break
    sx = [float(round(v)) for v in ex]
    sy = [float(round(v)) for v in ey]
    # java Math.round(double) = floor(x+0.5)
    sx = [float(math.floor(v + 0.5)) for v in ex]
    sy = [float(math.floor(v + 0.5)) for v in ey]
    # fixCollisions with the two queens (units, mass 10000, radius 30) loaded first
    fx = [200.0, W - 200.0] + sx
    fy = [200.0, H - 200.0] + sy
    fr = [30, 30] + er
    fm = [10000, 10000] + em
    fu = [True, True] + un
    for it in range(999):
        if not collision_check(fx, fy, fr, fm, fu, 0.0):
            break
    sx, sy = fx[2:], fy[2:]
    gold2, rate2 = [], []
    for i in range(24):
        d = (sx[i] - W / 2) ** 2 + (sy[i] - H / 2) ** 2
        g, rt = gold[i], rate[i]
        if d < 500 * 500:
            g += 50
            rt += 1
        if d < 200 * 200:
            g += 50
            rt += 1
        gold2.append(g)
        rate2.append(rt)
    return np.array(sx), np.array(sy), np.array(er), np.array(gold2), np.array(rate2)


def seeds():
    import json
    from load import AGENTS, WT
    out = {}
    for ver in AGENTS:
        for man, _ in AGENTS[ver]:
            m = json.load(open(os.path.join(WT, "docs", "data", man), encoding="utf-8"))
            for g in m["games"]:
                out[g["gameId"]] = int(g["seed"])
    return out


def main():
    m, t, e, w = load_all()
    sd = seeds()
    built = e[e.event == "built"]
    lost = e[e.event == "lost"]
    rows = []
    val_ok = val_n = 0
    pos_err = []
    for _, g in m.iterrows():
        gid, seat = g.gid, g.oseat
        sx, sy, sr, sg, smax = mapgen(sd[gid])
        # validate site positions against the probe's events
        for _, ev in built[built.gid == gid].iterrows():
            pos_err.append(abs(sx[ev.site] - ev.x) + abs(sy[ev.site] - ev.y))
        # normalise to our home corner at (0,0)
        if seat == 1:
            nx, ny = W - sx, H - sy
        else:
            nx, ny = sx, sy
        ours = built[(built.gid == gid) & (built.us == 1)].sort_values("t")
        mines = ours[ours.kind == "MINE"]
        bks = ours[ours.kind == "BARRACKS-K"]
        if len(mines) < 2 or len(bks) < 1:
            continue
        tM2 = int(mines.t.iloc[1])
        b1 = bks.iloc[0]
        tb = int(b1.t)
        if tb < tM2:
            continue
        q = t[(t.gid == gid) & (t.us == 1) & (t.t == tM2 + 1)]
        if not len(q):
            continue
        qx, qy = q.qx.iloc[0], q.qy.iloc[0]
        if seat == 1:
            qx, qy = W - qx, H - qy
        # occupied sites at tM2+1
        occ = set()
        for _, ev in pd.concat([built[(built.gid == gid) & (built.t <= tM2)], lost[(lost.gid == gid) & (lost.t <= tM2)]]).sort_values("t").iterrows():
            if ev.event == "built":
                occ.add(ev.site)
            else:
                occ.discard(ev.site)
        free = [i for i in range(24) if i not in occ]
        cx, cy = qx / 2, qy / 2
        dmid = {i: math.hypot(nx[i] - cx, ny[i] - cy) for i in free}
        rule = min(free, key=lambda i: dmid[i])
        val_n += 1
        val_ok += int(rule == b1.site)
        ed = {i: math.hypot(W - nx[i], H - ny[i]) for i in free}
        hd = {i: math.hypot(nx[i], ny[i]) for i in free}
        wk = {i: math.hypot(nx[i] - qx, ny[i] - qy) for i in free}
        actual = int(b1.site)
        rec = {"gid": gid, "tM2": tM2, "tb": tb, "actual": actual, "rule": rule, "ed_act": ed.get(actual, np.nan), "hd_act": hd.get(actual, np.nan), "wk_act": wk.get(actual, np.nan),
               "q_home": math.hypot(qx, qy)}
        for F in (30, 35, 40):
            px, py = F / 100 * W, F / 100 * H
            s = min(free, key=lambda i: math.hypot(nx[i] - px, ny[i] - py))
            rec["ed_F%d" % F], rec["hd_F%d" % F], rec["wk_F%d" % F] = ed[s], hd[s], wk[s]
        for X in (0, 60, 120, 180):
            lim = wk[actual] + X if actual in wk else wk[rule] + X
            cand = [i for i in free if wk[i] <= lim]
            s = min(cand, key=lambda i: ed[i])
            rec["ed_X%d" % X], rec["hd_X%d" % X], rec["wk_X%d" % X] = ed[s], hd[s], wk[s]
        rows.append(rec)
    pe = np.array(pos_err)
    print("site position check vs probe events: %d built events, exact %.1f%%, mean |dx|+|dy| %.2f, max %.1f" % (len(pe), 100 * (pe < 1.0).mean(), pe.mean(), pe.max()))
    print("rule reproduction (first barracks = free site nearest the queen-home midpoint, the turn after the 2nd mine): %d / %d" % (val_ok, val_n))
    r = pd.DataFrame(rows)
    r.to_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sites.pkl"))
    print("\nn=%d games. Actual first barracks: distance to enemy corner %.0f, from home %.0f, queen walk from her spot after mine 2: %.0f (queen %.0f from home)" % (
        len(r), r.ed_act.mean(), r.hd_act.mean(), r.wk_act.mean(), r.q_home.mean()))
    print("alternatives (means; delta vs actual; share of games where the site differs):")
    for k in ("F30", "F35", "F40", "X0", "X60", "X120", "X180"):
        de = r["ed_" + k] - r.ed_act
        dh = r["hd_" + k] - r.hd_act
        dw = r["wk_" + k] - r.wk_act
        print("  %-5s edist %.0f (%+.0f, q25 %+.0f q75 %+.0f) | homeDist %.0f (%+.0f) | queen walk %.0f (%+.0f = %+.1f turns at 60) | differs in %.0f%%" % (
            k, r["ed_" + k].mean(), de.mean(), de.quantile(.25), de.quantile(.75), r["hd_" + k].mean(), dh.mean(), r["wk_" + k].mean(), dw.mean(), dw.mean() / 60, 100 * (de.abs() > 1).mean()))


if __name__ == "__main__":
    main()
