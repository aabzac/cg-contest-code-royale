"""Is the barracks' lateral term a marker of the whole opening's geometry (mines, first tower, queen at the first wave)?"""
import math, runpy, io, contextlib, csv
import numpy as np
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    G = runpy.run_path('C:/Users/garus/AppData/Local/Temp/claude/9a709b8efab3955c/bc353a4f-2e34-46cf-b5b6-ea474edede66/scratchpad/wf/refute-structural/nat.py')
R, A, logit, geo, SETS = G['R'], G['A'], G['logit'], G['geo'], G['SETS']
idx = {r['gid']: r for r in R}
for name, (d, mans) in SETS.items():
    homes = {}
    for row in csv.DictReader(open(d + '/turns.csv')):
        if row['us'] != '1':
            continue
        gid = int(row['gid']); t = int(row['t'])
        if gid not in idx:
            continue
        if t == 0:
            homes[gid] = float(row['qx']) < 960
        if t in (20, 25):
            f, lat, _, _ = geo(float(row['qx']), float(row['qy']), homes[gid])
            idx[gid][f'q{t}lat'] = lat; idx[gid][f'q{t}f'] = f
    for row in csv.DictReader(open(d + '/events.csv')):
        if row['us'] != '1' or row['event'] != 'built':
            continue
        gid = int(row['gid'])
        if gid not in idx or gid not in homes:
            continue
        r = idx[gid]
        f, lat, _, _ = geo(float(row['x']), float(row['y']), homes[gid])
        if row['kind'] == 'MINE' and int(row['t']) < r['bt']:
            r.setdefault('mlat', []).append(lat); r.setdefault('mf', []).append(f)
        if row['kind'] == 'TOWER' and 't1lat' not in r:
            r['t1lat'] = lat; r['t1f'] = f; r['t1t'] = int(row['t'])
S = [r for r in R if 'mlat' in r and 't1lat' in r and 'q20lat' in r]
for r in S:
    r['mlat_m'] = float(np.mean(r['mlat'])); r['mf_m'] = float(np.mean(r['mf']))
print('n', len(S))
for k in ['mlat_m', 't1lat', 'q20lat', 'q25lat']:
    print(f'  corr(barracks lat, {k}) {np.corrcoef(A("lat", S), A(k, S))[0, 1]:.3f}; mean {A(k, S).mean():.0f}')
def show(lab, cols):
    X = np.column_stack(cols); b, se = logit(X, A('won', S))
    print(f'logit won ~ {lab}: ' + ' '.join(f'{x:+.3f}({y:.3f})' for x, y in zip(b[1:], se[1:])))
rat = A('rating', S); al = np.abs(A('lat', S)) / 100; f = A('f', S) / 100
show('rating + |lat_barracks|', [rat, al])
show('rating + |lat_mines|', [rat, np.abs(A('mlat_m', S)) / 100])
show('rating + |lat_tower1|', [rat, np.abs(A('t1lat', S)) / 100])
show('rating + |lat_q20|', [rat, np.abs(A('q20lat', S)) / 100])
show('rating + |lat_barracks| + |lat_mines| + |lat_tower1| + |lat_q20|', [rat, al, np.abs(A('mlat_m', S)) / 100, np.abs(A('t1lat', S)) / 100, np.abs(A('q20lat', S)) / 100])
show('rating + lat_barracks(signed) + lat_mines(signed)', [rat, A('lat', S) / 100, A('mlat_m', S) / 100])
show('rating + f_barracks + f_q20 + f_tower1', [rat, f, A('q20f', S) / 100, A('t1f', S) / 100])
