"""Stratified check: forwardness within lateral bands; release distance with the lateral term; model fit."""
import math, runpy, io, contextlib
import numpy as np
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    G = runpy.run_path('C:/Users/garus/AppData/Local/Temp/claude/9a709b8efab3955c/bc353a4f-2e34-46cf-b5b6-ea474edede66/scratchpad/wf/refute-structural/nat.py')
R, A, logit = G['R'], G['A'], G['logit']
def ll(cols, s):
    X = np.column_stack([c for c in cols]); b, se = logit(X, A('won', s))
    Xc = np.column_stack([np.ones(len(s)), X]); p = 1 / (1 + np.exp(-Xc @ b)); y = A('won', s)
    return b, se, float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))
rat = A('rating'); f = A('f') / 100; al = np.abs(A('lat')) / 100; be = A('bedist') / 100
for lab, cols in [('rating', [rat]), ('rating+f', [rat, f]), ('rating+bedist', [rat, be]), ('rating+|lat|', [rat, al]), ('rating+f+|lat|', [rat, f, al])]:
    b, se, L = ll(cols, R)
    print(f'{lab:16s} logLik {L:8.2f}  coefs ' + ' '.join(f'{x:+.3f}({y:.3f})' for x, y in zip(b[1:], se[1:])))
s = [r for r in R if not math.isnan(r['r1d'])]
b, se, L = ll([A('rating', s), A('r1d', s) / 100, np.abs(A('lat', s)) / 100], s)
print(f'rating + r1d/100 + |lat|/100 (n={len(s)}): r1d {b[2]:+.3f} ({se[2]:.3f}) |lat| {b[3]:+.3f} ({se[3]:.3f})')
b, se, L = ll([A('rating', s), A('r1dmg', s), np.abs(A('lat', s)) / 100], s)
print(f'rating + r1dmg + |lat|/100: r1dmg {b[2]:+.4f} ({se[2]:.4f}) |lat| {b[3]:+.3f} ({se[3]:.3f})')
print('\nwithin |lat| bands: win rate by f split at the band median (rating-adjusted residual = won - logistic(rating) fit)')
b0, _, _ = ll([rat], R)
exp = 1 / (1 + np.exp(-(b0[0] + b0[1] * rat)))
res = A('won') - exp
tot = []
for lo, hi in [(0, 100), (100, 200), (200, 300), (300, 9999)]:
    idx = [i for i, r in enumerate(R) if lo <= abs(r['lat']) < hi]
    fv = np.array([R[i]['f'] for i in idx]); med = np.median(fv)
    back = [i for i in idx if R[i]['f'] < med]; fwd = [i for i in idx if R[i]['f'] >= med]
    df = np.mean([R[i]['f'] for i in fwd]) - np.mean([R[i]['f'] for i in back])
    d = res[fwd].mean() - res[back].mean()
    sd = math.sqrt(res[fwd].var() / len(fwd) + res[back].var() / len(back))
    tot.append((d, sd, len(idx)))
    print(f'  |lat| {lo:3d}-{hi:4d}: n {len(idx):3d}; forward half minus back half: f +{df:.0f} units, win residual {d:+.3f} (se {sd:.3f}); dealt50 {np.mean(A("dealt50", [R[i] for i in fwd])) - np.mean(A("dealt50", [R[i] for i in back])):+.1f}')
w = np.array([1 / x[1] ** 2 for x in tot]); d = np.array([x[0] for x in tot])
print(f'  inverse-variance pooled forward-minus-back win residual {np.sum(w * d) / np.sum(w):+.3f} (se {1 / math.sqrt(np.sum(w)):.3f})')
