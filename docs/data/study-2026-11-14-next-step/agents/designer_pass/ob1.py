# Opponents' first knight barracks fwd vs their first wave's damage on our queen and their release turn (v16+v15 Gold probes);
# and our second tower turn vs our first barracks' distance from home.
import csv, statistics as st
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/gold-v16-2026-11-14/"
rows = []; ours = []
for sub in ["probe/", "probe-v15/"]:
    b = {}; w = {}; ob = {}; tw = {}
    for r in csv.DictReader(open(MAIN + sub + "events.csv")):
        g = int(r['gid'])
        if r['event'] == 'built' and r['kind'] == 'BARRACKS-K':
            d = ob if r['us'] == '0' else b
            if g not in d: d[g] = (float(r['fwd']), float(r['homeDist']), int(r['t']))
        if r['event'] == 'built' and r['kind'] == 'TOWER' and r['us'] == '1':
            tw.setdefault(g, []).append(int(r['t']))
    for r in csv.DictReader(open(MAIN + sub + "waves.csv")):
        if r['type'] != 'K' or r['us'] != '0': continue
        g = int(r['gid'])
        if g not in w: w[g] = (int(r['t']), float(r['dist']), float(r['damage']))
    for g in ob:
        if g in w: rows.append((ob[g][0], *w[g]))
    for g in b:
        if g in tw and len(tw[g]) >= 2: ours.append((b[g][1], b[g][2], tw[g][1]))
bands = [(0, .25), (.25, .30), (.30, .35), (.35, .40), (.40, 1)]
print("opponent first BK fwd band: n, release turn, release dist, first-wave damage on us")
for lo, hi in bands:
    s = [r for r in rows if lo <= r[0] < hi]
    if s: print(" [%.2f,%.2f) n %3d t %.1f dist %4.0f dmg %.2f" % (lo, hi, len(s), st.mean(r[1] for r in s), st.mean(r[2] for r in s), st.mean(r[3] for r in s)))
import numpy as np
A = np.array([[1, o[0] / 100] for o in ours]); y = np.array([o[2] for o in ours])
c, *_ = np.linalg.lstsq(A, y, rcond=None); e = y - A @ c; s2 = e @ e / (len(y) - 2); se = np.sqrt(np.diag(s2 * np.linalg.inv(A.T @ A)))
print("our second tower turn ~ first BK homeDist/100: %+.2f turns (%.2f), n %d, mean homeDist %.0f, mean 2nd tower t %.1f" % (c[1], se[1], len(y), st.mean(o[0] for o in ours), st.mean(o[2] for o in ours)))
