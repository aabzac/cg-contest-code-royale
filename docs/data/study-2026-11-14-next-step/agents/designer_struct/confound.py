"""Confound check for the first-barracks natural experiment: the maps are point-symmetric, so a forward site for our
barracks means a mirrored forward site on the enemy's side. Control for the enemy queen's own position in the opening
(mean distance from her home corner over turns 12-30) and her mine distances; also our queen's position."""
import csv, math, sys
import numpy as np
sys.path.insert(0, '.')
exec(open('fwd_check.py').read().split("allrows = []")[0])  # reuse loaders and helpers

def qpos(dirp):
    acc = {}
    for row in csv.DictReader(open(dirp + '/turns.csv')):
        t = int(row['t'])
        key = (int(row['gid']), int(row['us']))
        if t == 0:
            acc.setdefault(key, {})['home'] = (float(row['qx']), float(row['qy']))
        if 12 <= t <= 30:
            h = acc.setdefault(key, {}).get('home')
            if h is None: continue
            d = math.hypot(float(row['qx']) - h[0], float(row['qy']) - h[1])
            a = acc[key]; a['s'] = a.get('s', 0) + d; a['n'] = a.get('n', 0) + 1
    return {k: v['s'] / v['n'] for k, v in acc.items() if v.get('n')}

def mines(dirp):
    m = {}
    for row in csv.DictReader(open(dirp + '/events.csv')):
        if row['event'] == 'built' and row['kind'] == 'MINE' and int(row['t']) < 30:
            key = (int(row['gid']), int(row['us']))
            m.setdefault(key, []).append(float(row['homeDist']))
    return {k: np.mean(v) for k, v in m.items()}

R = []
for name, (d, mans) in SETS.items():
    man = manifest(mans)
    rows = load(d, man)
    qp = qpos(d); mn = mines(d)
    for r in rows:
        r['eq'] = qp.get((r['gid'], 0), float('nan')); r['oq'] = qp.get((r['gid'], 1), float('nan'))
        r['emine'] = mn.get((r['gid'], 0), float('nan')); r['omine'] = mn.get((r['gid'], 1), float('nan'))
        r['set'] = name
    R += rows
R = [r for r in R if not any(math.isnan(r[k]) for k in ['eq', 'oq', 'emine', 'omine'])]
print('n', len(R))
def arr(rows, k): return np.array([r[k] for r in rows], dtype=float)
for k in ['eq', 'oq', 'emine', 'omine']:
    print(f'corr(bedist, {k}) {np.corrcoef(arr(R,"bedist"), arr(R,k))[0,1]:+.3f}  mean {arr(R,k).mean():.0f}')
y = arr(R, 'dealt50')
for cols in [['rating', 'bedist', 'obedist'], ['rating', 'bedist', 'obedist', 'eq', 'emine'], ['rating', 'bedist', 'obedist', 'eq', 'emine', 'oq', 'omine']]:
    X = np.column_stack([arr(R, c) / (1 if c == 'rating' else 100) for c in cols])
    b, se = ols(X, y)
    print('dealt50 ~ ' + ' + '.join(cols) + ': ' + ', '.join(f'{c} {b[i+1]:+.2f} ({se[i+1]:.2f})' for i, c in enumerate(cols)))
    b, se = ols(X, arr(R, 'taken50'))
    print('taken50 ~ same: ' + ', '.join(f'{c} {b[i+1]:+.2f} ({se[i+1]:.2f})' for i, c in enumerate(cols)))
    b, se = logit(X, arr(R, 'won'))
    print('logit won ~ same: ' + ', '.join(f'{c} {b[i+1]:+.3f} ({se[i+1]:.3f})' for i, c in enumerate(cols)))
