"""What does the barracks' lateral offset do: knight damage over the game, the first barracks lost to the enemy queen."""
import math, runpy, io, contextlib, csv
import numpy as np
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    G = runpy.run_path('C:/Users/garus/AppData/Local/Temp/claude/9a709b8efab3955c/bc353a4f-2e34-46cf-b5b6-ea474edede66/scratchpad/wf/refute-structural/nat.py')
R, A, ols, SETS = G['R'], G['A'], G['ols'], G['SETS']
idx = {r['gid']: r for r in R}
for name, (d, mans) in SETS.items():
    for row in csv.DictReader(open(d + '/turns.csv')):
        gid = int(row['gid'])
        if gid not in idx:
            continue
        t = int(row['t']); kd = float(row['kd'] or 0)
        r = idx[gid]
        if row['us'] == '0':
            r['dealtAll'] = r.get('dealtAll', 0) + kd
            if 50 <= t < 150: r['dealt50_150'] = r.get('dealt50_150', 0) + kd
        else:
            r['takenAll'] = r.get('takenAll', 0) + kd
            if 50 <= t < 150: r['taken50_150'] = r.get('taken50_150', 0) + kd
        r['turns'] = max(r.get('turns', 0), t)
    for row in csv.DictReader(open(d + '/events.csv')):
        gid = int(row['gid'])
        if gid not in idx or row['us'] != '1' or row['event'] != 'lost' or row['kind'] != 'BARRACKS-K':
            continue
        r = idx[gid]
        if 'lostFirst' not in r and int(row['site']) is not None:
            r['bLostQ'] = r.get('bLostQ', 0) + (1 if row['cause'] == 'queen' else 0)
for r in R:
    r.setdefault('bLostQ', 0)
for k in ['dealtAll', 'takenAll', 'dealt50_150', 'taken50_150', 'bLostQ', 'turns']:
    s = [r for r in R if k in r]
    X = np.column_stack([A('rating', s), A('f', s) / 100, np.abs(A('lat', s)) / 100]); b, se = ols(X, A(k, s))
    print(f'OLS {k:12s} ~ rating + f + |lat|: mean {A(k, s).mean():6.2f}; f/100 {b[2]:+.2f} ({se[2]:.2f}); |lat|/100 {b[3]:+.2f} ({se[3]:.2f})')
print('\nwith the opponent first barracks forwardness (their frame) and lateral as controls:')
for k in ['dealtAll', 'takenAll', 'dealt50_150', 'taken50_150', 'turns']:
    s = [r for r in R if k in r]
    X = np.column_stack([A('rating', s), A('f', s) / 100, np.abs(A('lat', s)) / 100, A('of', s) / 100, np.abs(A('olat', s)) / 100]); b, se = ols(X, A(k, s))
    print(f'OLS {k:12s}: f/100 {b[2]:+.2f} ({se[2]:.2f}); |lat|/100 {b[3]:+.2f} ({se[3]:.2f}); of/100 {b[4]:+.2f} ({se[4]:.2f})')
print('corr(f, of) %.3f' % np.corrcoef(A('f'), A('of'))[0, 1])
