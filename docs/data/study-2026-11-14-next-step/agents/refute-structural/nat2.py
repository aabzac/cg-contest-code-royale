"""Walk-cost reading of the lateral term; the opponents' forwardness as the other side; extrapolation range."""
import math, runpy, io, contextlib, sys
import numpy as np
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    G = runpy.run_path('C:/Users/garus/AppData/Local/Temp/claude/9a709b8efab3955c/bc353a4f-2e34-46cf-b5b6-ea474edede66/scratchpad/wf/refute-structural/nat.py')
R, A, logit, ols = G['R'], G['A'], G['logit'], G['ols']
# walk to the barracks: the F dict holds dwalk relative to the actual walk; recompute the actual walk from qpos is not kept,
# so rerun a light pass here.
import csv, json
MAIN = G['MAIN']; SETS = G['SETS']; W, H = G['W'], G['H']
walk = {}
for name, (d, mans) in SETS.items():
    builds, first = {}, {}
    for row in csv.DictReader(open(d + '/events.csv')):
        if row['event'] != 'built' or row['us'] != '1':
            continue
        gid = int(row['gid']); t = int(row['t'])
        builds.setdefault(gid, []).append((t, row['kind'], float(row['x']), float(row['y'])))
    need = {}
    for gid, bl in builds.items():
        bl.sort()
        fb = next((b for b in bl if b[1] == 'BARRACKS-K'), None)
        if fb is None:
            continue
        prev = [b for b in bl if b[0] < fb[0]]
        tq = prev[-1][0] if prev else 0
        need[(gid, tq)] = (fb[2], fb[3], fb[0], tq)
    for row in csv.DictReader(open(d + '/turns.csv')):
        if row['us'] != '1':
            continue
        k = (int(row['gid']), int(row['t']))
        if k in need:
            bx, by, bt, tq = need[k]
            walk[int(row['gid'])] = (math.hypot(float(row['qx']) - bx, float(row['qy']) - by), bt - tq)
S = [r for r in R if r['gid'] in walk]
for r in S:
    r['walk'], r['wturns'] = walk[r['gid']]
print('n', len(S), 'walk mean %.0f sd %.0f; turns from the last build to the barracks mean %.2f' % (A('walk', S).mean(), A('walk', S).std(), A('wturns', S).mean()))
print('corr(walk,|lat|) %.3f corr(walk,f) %.3f corr(walk,bt) %.3f' % (np.corrcoef(A('walk', S), np.abs(A('lat', S)))[0, 1], np.corrcoef(A('walk', S), A('f', S))[0, 1], np.corrcoef(A('walk', S), A('bt', S))[0, 1]))
def show(label, cols, s):
    X = np.column_stack([c(s) for _, c in cols]); b, se = logit(X, A('won', s))
    print(f'logit won ~ {label} (n={len(s)}): ' + ', '.join(f'{n} {b[i+1]:+.3f} ({se[i+1]:.3f})' for i, (n, _) in enumerate(cols)))
    return b
rat = ('rating', lambda s: A('rating', s)); f = ('f/100', lambda s: A('f', s) / 100); al = ('|lat|/100', lambda s: np.abs(A('lat', s)) / 100)
wk = ('walk/100', lambda s: A('walk', s) / 100); bt = ('bt', lambda s: A('bt', s))
show('rating + f', [rat, f], S)
show('rating + |lat|', [rat, al], S)
show('rating + f + walk', [rat, f, wk], S)
show('rating + f + |lat| + walk', [rat, f, al, wk], S)
show('rating + f + |lat| + bt', [rat, f, al, bt], S)
show('rating + bedist + walk', [rat, ('bedist/100', lambda s: A('bedist', s) / 100), wk], S)
b = show('rating + f + walk + bt', [rat, f, wk, bt], S)
for k in ['taken50', 'dealt50', 'T50']:
    s = [r for r in S if not math.isnan(r[k])]
    X = np.column_stack([A('rating', s), A('f', s) / 100, A('walk', s) / 100]); bb, se = ols(X, A(k, s))
    print(f'  OLS {k} ~ rating + f + walk: f {bb[2]:+.2f} ({se[2]:.2f}) walk/100 {bb[3]:+.2f} ({se[3]:.2f})')
print('\nthe other side: our result against the opponents first-barracks position (their own frame)')
show('rating + of', [rat, ('of/100', lambda s: A('of', s) / 100)], R)
show('rating + of + |olat|', [rat, ('of/100', lambda s: A('of', s) / 100), ('|olat|/100', lambda s: np.abs(A('olat', s)) / 100)], R)
for k in ['taken50', 'dealt50']:
    X = np.column_stack([A('rating'), A('of') / 100, np.abs(A('olat')) / 100]); bb, se = ols(X, A(k))
    print(f'  OLS {k} ~ rating + of + |olat|: of/100 {bb[2]:+.2f} ({se[2]:.2f}) |olat|/100 {bb[3]:+.2f} ({se[3]:.2f})')
print('\nextrapolation: share of natural games whose own first barracks is at least as forward as the F-site')
be = A('bedist')
for F in (25, 30, 35, 40):
    fs = np.array([r['fsite'][F]['bedist'] for r in R])
    print(f'  F{F}: F-site bedist median {np.median(fs):.0f}; natural games with bedist <= that: {np.mean(be <= np.median(fs))*100:.1f}%; min natural {be.min():.0f}')
print('\nwin rate by f band (raw) and mean rating')
for lo, hi in [(0, 400), (400, 450), (450, 500), (500, 550), (550, 9999)]:
    s = [r for r in R if lo <= r['f'] < hi]
    print(f'  f {lo:4d}-{hi:4d}: n {len(s):3d} won {np.mean(A("won", s)):.2f} rating {np.mean(A("rating", s)):.2f} |lat| {np.mean(np.abs(A("lat", s))):.0f} dealt50 {np.mean(A("dealt50", s)):.1f} taken50 {np.mean(A("taken50", s)):.1f}')
print('\nwin rate by |lat| band')
for lo, hi in [(0, 100), (100, 200), (200, 300), (300, 9999)]:
    s = [r for r in R if lo <= abs(r['lat']) < hi]
    print(f'  |lat| {lo:4d}-{hi:4d}: n {len(s):3d} won {np.mean(A("won", s)):.2f} rating {np.mean(A("rating", s)):.2f} f {np.mean(A("f", s)):.0f} bt {np.mean(A("bt", s)):.1f} T50 {np.nanmean(A("T50", s)):.2f} dealt50 {np.mean(A("dealt50", s)):.1f} taken50 {np.mean(A("taken50", s)):.1f}')
