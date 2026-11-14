# Spot-check: our first knight barracks position (probe events) vs first-wave damage and result, v16+v15 Gold games.
import csv, json, math, sys, statistics as st
REPO = "C:/Disk_D/Programming/CG/cg-contest-code-royale/.claude/worktrees/bot-strategy-next-step-043939/docs/data/"
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/"
sets = {
 'v16': (MAIN + "gold-v16-2026-11-14/probe/", ["arena-6881398-games-2026-11-14.json", "arena-6881967-games-2026-11-14.json", "arena-6882053-games-2026-11-14.json"]),
 'v15': (MAIN + "gold-v16-2026-11-14/probe-v15/", ["arena-6871160-games-2026-11-11.json", "arena-6871202-games-2026-11-11.json", "arena-6873629-games-2026-11-11.json"]),
}
import glob, os
rows = []
for ver, (pdir, mans) in sets.items():
    res = {}
    for mf in mans:
        cands = glob.glob(REPO + mf.replace("games-", "games-*").replace(".json", "*.json"))
        path = REPO + mf if os.path.exists(REPO + mf) else (cands[0] if cands else None)
        if path is None:
            print("missing", mf); continue
        m = json.load(open(path))
        for g in m['games']:
            s = g['seat']
            sc = g.get('scores')
            if sc is None or min(sc) < 0: continue
            res[g['gameId']] = (1 if g['ranks'][s] == 0 and sc[s] != sc[1 - s] else (0.5 if sc[s] == sc[1 - s] else 0), g['opponent']['ratingAtFetch'])
    b1 = {}; ob1 = {}
    for r in csv.DictReader(open(pdir + "events.csv")):
        if r['event'] == 'built' and r['kind'] == 'BARRACKS-K':
            gid = int(r['gid']); d = b1 if r['us'] == '1' else ob1
            if gid not in d: d[gid] = (int(r['t']), float(r['fwd']), float(r['homeDist']))
    w1 = {}; ow1 = {}
    for r in csv.DictReader(open(pdir + "waves.csv")):
        if r['type'] != 'K': continue
        gid = int(r['gid']); d = w1 if r['us'] == '1' else ow1
        if gid not in d: d[gid] = (int(r['t']), float(r['dist']), float(r['damage']), int(r['enemyTowers']))
    for gid, (won, rt) in res.items():
        if gid in b1 and gid in w1:
            rows.append((ver, gid, won, rt, *b1[gid], *w1[gid], ow1.get(gid, (None,)*4)[2], ob1.get(gid, (None, None, None))[1]))
print("games", len(rows), {v: sum(1 for r in rows if r[0] == v) for v in sets})
fw = [r[5] for r in rows]
print("our first BK fwd mean %.3f median %.3f q10 %.3f q90 %.3f; share >=0.30: %.1f%%" % (st.mean(fw), st.median(fw), sorted(fw)[len(fw)//10], sorted(fw)[9*len(fw)//10], 100*sum(f >= 0.30 for f in fw)/len(fw)))
print("our first BK turn median", st.median(r[4] for r in rows), "homeDist mean %.0f" % st.mean(r[6] for r in rows))
print("our first K release: turn median", st.median(r[7] for r in rows), "dist mean %.0f" % st.mean(r[8] for r in rows), "damage mean %.2f" % st.mean(r[9] for r in rows), "enemy towers at release mean %.2f" % st.mean(r[10] for r in rows))
# quartiles of fwd
srt = sorted(rows, key=lambda r: r[5]); n = len(srt)
print("\nby quartile of our first BK fwd (low=near home): n, fwd, rel turn, rel dist, rel dmg, enemy towers at rel, won, opp rating")
for q in range(4):
    part = srt[q*n//4:(q+1)*n//4]
    print(" Q%d %3d fwd %.3f t %.1f dist %4.0f dmg %5.2f eTow %.2f won %.3f rating %.2f" % (q+1, len(part), st.mean(r[5] for r in part), st.mean(r[7] for r in part), st.mean(r[8] for r in part), st.mean(r[9] for r in part), st.mean(r[10] for r in part), st.mean(r[2] for r in part), st.mean(r[3] for r in part)))
# logistic: won ~ rating + fwd (per 0.05)
import numpy as np
X = np.array([[1, r[3], r[5] / 0.05] for r in rows if r[2] != 0.5]); y = np.array([r[2] for r in rows if r[2] != 0.5])
b = np.zeros(3)
for _ in range(30):
    p = 1 / (1 + np.exp(-X @ b)); W = p * (1 - p)
    H = X.T @ (X * W[:, None]); g = X.T @ (y - p); b += np.linalg.solve(H, g)
se = np.sqrt(np.diag(np.linalg.inv(H)))
print("\nlogit won ~ rating + fwd/0.05: rating %+.3f (%.3f), fwd per 0.05 %+.3f (%.3f), n=%d" % (b[1], se[1], b[2], se[2], len(y)))
# OLS first release damage ~ fwd
A = np.array([[1, r[5] / 0.05] for r in rows]); yy = np.array([r[9] for r in rows])
c, *_ = np.linalg.lstsq(A, yy, rcond=None); res_ = yy - A @ c; s2 = res_ @ res_ / (len(yy) - 2); sec = np.sqrt(np.diag(s2 * np.linalg.inv(A.T @ A)))
print("OLS first release damage ~ fwd/0.05: %+.2f HP (%.2f)" % (c[1], sec[1]))
