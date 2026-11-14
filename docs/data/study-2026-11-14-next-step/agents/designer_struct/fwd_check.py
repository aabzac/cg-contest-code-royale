"""Spot-check of the first-knight-barracks natural experiment (designer, 2026-11-14).

Reads the probe events/waves/turns of v16's and v15's Gold games and the arena manifests (read-only).
Per game (our side): first BARRACKS-K site, its distance to the enemy corner, first release, HP lost to knights
before turn 50 on each side, result, opponent rating. Logistic win ~ rating + dist/100 by Newton.
"""
import csv, json, math, sys, os
import numpy as np

MAIN = 'C:/Disk_D/Programming/CG/cg-contest-code-royale'
WT = MAIN + '/.claude/worktrees/bot-strategy-next-step-043939'
SETS = {
    'v16': (MAIN + '/replays/study/gold-v16-2026-11-14/probe',
            ['arena-6881398-games-2026-11-14.json', 'arena-6881967-games-2026-11-14.json', 'arena-6882053-games-2026-11-14.json']),
    'v15': (MAIN + '/replays/study/gold-v16-2026-11-14/probe-v15',
            ['arena-6871160-games-2026-11-11.json', 'arena-6871202-games-2026-11-11.json', 'arena-6873629-games-2026-11-11.json']),
}


def manifest(names):
    out = {}
    for n in names:
        m = json.load(open(WT + '/docs/data/' + n))
        for g in m['games']:
            s = g['seat']
            r = g['ranks']
            sc = g['scores']
            if sc[0] < 0 or sc[1] < 0:
                continue  # referee removal
            won = 1 if r[s] == 0 and r[1 - s] != 0 else 0
            out[int(g['gameId'])] = dict(seat=s, won=won, rating=g['opponent']['ratingAtFetch'],
                                         my=sc[s], their=sc[1 - s])
    return out


def load(dirp, man):
    first = {}
    for row in csv.DictReader(open(dirp + '/events.csv')):
        if row['event'] != 'built' or row['kind'] != 'BARRACKS-K':
            continue
        key = (int(row['gid']), int(row['us']))
        if key in first:
            continue
        x, y = float(row['x']), float(row['y'])
        first[key] = dict(t=int(row['t']), x=x, y=y, home=float(row['homeDist']), fwd=float(row['fwd']))
    rel = {}
    for row in csv.DictReader(open(dirp + '/waves.csv')):
        key = (int(row['gid']), int(row['us']))
        if row['type'] != 'K' or key in rel:
            continue
        rel[key] = dict(t=int(row['t']), dist=float(row['dist']), dmg=float(row['damage']))
    kd50 = {}
    home = {}
    for row in csv.DictReader(open(dirp + '/turns.csv')):
        key = (int(row['gid']), int(row['us']))
        t = int(row['t'])
        if t == 0:
            home[key] = (float(row['qx']), float(row['qy']))
        if t < 50:
            kd50[key] = kd50.get(key, 0.0) + float(row['kd'] or 0)
    rows = []
    for gid, g in man.items():
        k = (gid, 1)
        if k not in first or (gid, 0) not in first or k not in home:
            continue
        hx, hy = home[k]
        ex, ey = (1920.0, 1000.0) if hx < 960 else (0.0, 0.0)
        b = first[k]
        bo = first[(gid, 0)]
        mx, my = (0.0, 0.0) if hx < 960 else (1920.0, 1000.0)
        rows.append(dict(gid=gid, won=g['won'], rating=g['rating'], seat=g['seat'],
                         bedist=math.hypot(b['x'] - ex, b['y'] - ey), bhome=b['home'], bfwd=b['fwd'], bt=b['t'],
                         obedist=math.hypot(bo['x'] - mx, bo['y'] - my), obfwd=bo['fwd'],
                         rel1d=rel.get(k, {}).get('dist', float('nan')), rel1dmg=rel.get(k, {}).get('dmg', float('nan')),
                         taken50=kd50.get(k, 0.0), dealt50=kd50.get((gid, 0), 0.0), margin=g['my'] - g['their']))
    return rows


def logit(X, y, iters=50):
    X = np.column_stack([np.ones(len(y)), X])
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ b))
        W = p * (1 - p)
        H = X.T @ (X * W[:, None])
        b = b + np.linalg.solve(H, X.T @ (y - p))
    p = 1 / (1 + np.exp(-X @ b))
    H = X.T @ (X * (p * (1 - p))[:, None])
    se = np.sqrt(np.diag(np.linalg.inv(H)))
    return b, se


def ols(X, y):
    X = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    s2 = r @ r / (len(y) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return b, se


allrows = []
for name, (d, mans) in SETS.items():
    man = manifest(mans)
    rows = load(d, man)
    for r in rows:
        r['set'] = name
    allrows += rows
    print(f'{name}: {len(rows)} games with both first barracks (manifest games {len(man)})')

def arr(rows, k):
    return np.array([r[k] for r in rows], dtype=float)

R = allrows
print(f'\npooled n={len(R)}')
for k in ['bedist', 'bhome', 'bfwd', 'bt', 'obedist', 'obfwd', 'rel1d', 'rel1dmg', 'taken50', 'dealt50']:
    a = arr(R, k)
    a = a[~np.isnan(a)]
    print(f'  {k:8s} mean {a.mean():8.3f}  sd {a.std():7.3f}  q10 {np.quantile(a,0.1):8.3f} q90 {np.quantile(a,0.9):8.3f}')
print(f'  our first-barracks fwd >= 0.30 in {np.mean(arr(R,"bfwd")>=0.30)*100:.1f}% ; theirs {np.mean(arr(R,"obfwd")>=0.30)*100:.1f}%')

# placebo: does our barracks distance correlate with the opponent's rating or the opponent's barracks?
print('\ncorr(bedist, rating) %.3f; corr(bedist, obedist) %.3f; corr(bedist, bhome) %.3f' % (
    np.corrcoef(arr(R, 'bedist'), arr(R, 'rating'))[0, 1], np.corrcoef(arr(R, 'bedist'), arr(R, 'obedist'))[0, 1],
    np.corrcoef(arr(R, 'bedist'), arr(R, 'bhome'))[0, 1]))

# quartiles
q = np.quantile(arr(R, 'bedist'), [0.25, 0.5, 0.75])
print('\nby quartile of our first barracks distance to the enemy corner:')
print('  band            n   rating  won   rel1d  rel1dmg dealt50 taken50')
for lo, hi in [(-1, q[0]), (q[0], q[1]), (q[1], q[2]), (q[2], 9e9)]:
    s = [r for r in R if lo < r['bedist'] <= hi]
    print(f'  {lo:6.0f}-{min(hi,9999):6.0f} {len(s):4d} {np.mean(arr(s,"rating")):7.2f} {np.mean(arr(s,"won")):.2f} '
          f'{np.nanmean(arr(s,"rel1d")):7.0f} {np.nanmean(arr(s,"rel1dmg")):7.2f} {np.mean(arr(s,"dealt50")):7.2f} {np.mean(arr(s,"taken50")):7.2f}')

y = arr(R, 'won')
for label, cols in [('rating + bedist', ['rating', 'bedist']),
                    ('rating + bedist + obedist', ['rating', 'bedist', 'obedist']),
                    ('rating + bedist + bhome + obedist', ['rating', 'bedist', 'bhome', 'obedist'])]:
    X = np.column_stack([arr(R, c) / (100.0 if c != 'rating' else 1.0) for c in cols])
    b, se = logit(X, y)
    print(f'\nlogit won ~ {label}: ' + ', '.join(f'{c} {b[i+1]:+.3f} ({se[i+1]:.3f})' for i, c in enumerate(cols)))
for name in ['v15', 'v16']:
    s = [r for r in R if r['set'] == name]
    X = np.column_stack([arr(s, 'rating'), arr(s, 'bedist') / 100])
    b, se = logit(X, arr(s, 'won'))
    print(f'  {name} n={len(s)}: bedist/100 {b[2]:+.3f} ({se[2]:.3f})')

for k in ['dealt50', 'taken50', 'rel1dmg']:
    s = [r for r in R if not math.isnan(r[k])]
    X = np.column_stack([arr(s, 'rating'), arr(s, 'bedist') / 100, arr(s, 'obedist') / 100])
    b, se = ols(X, arr(s, k))
    print(f'OLS {k} ~ rating + bedist/100 + obedist/100: bedist {b[2]:+.2f} ({se[2]:.2f}); obedist {b[3]:+.2f} ({se[3]:.2f})')

# opponents' forward barracks vs our HP before t50 (their lever, as seen on us)
print('\ntheir first barracks fwd band -> our HP to knights before t50, our win rate:')
for lo, hi in [(0, 0.25), (0.25, 0.30), (0.30, 0.35), (0.35, 0.40), (0.40, 1)]:
    s = [r for r in R if lo <= r['obfwd'] < hi]
    if s:
        print(f'  {lo:.2f}-{hi:.2f} n={len(s):3d} taken50 {np.mean(arr(s,"taken50")):5.2f} dealt50 {np.mean(arr(s,"dealt50")):5.2f} won {np.mean(arr(s,"won")):.2f} rating {np.mean(arr(s,"rating")):.2f}')
