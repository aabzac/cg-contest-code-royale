# Deeper skeptic checks: threshold vs dose-response, lateral confound, what drives first-release damage, the opponent analog.
import os, pickle, math, statistics as st
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, HERE); from helpers import logit, ols
rows = pickle.load(open(os.path.join(HERE, "rows.pkl"), "rb"))
W, H = 1920, 1000
dec = [x for x in rows if x['won'] != 0.5]
y = lambda s: [x['won'] for x in s]
print("== threshold vs slope ==")
s = [x for x in dec if x['fwd'] >= 0.19]
print("fwd>=0.19 only (n=%d):" % len(s), logit([[1, x['rating'], x['fwd'] / 0.05] for x in s], y(s), ['1', 'rating', 'fwd05'])[0])
s = [x for x in dec if x['fwd'] >= 0.21]
print("fwd>=0.21 only (n=%d):" % len(s), logit([[1, x['rating'], x['fwd'] / 0.05] for x in s], y(s), ['1', 'rating', 'fwd05'])[0])
print("indicator fwd<0.19 + fwd:", logit([[1, x['rating'], x['fwd'] < 0.19, x['fwd'] / 0.05] for x in dec], y(dec), ['1', 'rating', 'low', 'fwd05'])[0])
print("lateral only:", logit([[1, x['rating'], x['lat'] / 100] for x in dec], y(dec), ['1', 'rating', 'lat100'])[0])
print("edist + home (econ_army model B analog):", logit([[1, x['rating'], x['edist'] / 100, x['home'] / 100] for x in dec], y(dec), ['1', 'rating', 'edist100', 'home100'])[0])
print("fwd + lat + home:", logit([[1, x['rating'], x['fwd'] / 0.05, x['lat'] / 100, x['home'] / 100] for x in dec], y(dec), ['1', 'rating', 'fwd05', 'lat100', 'home100'])[0])
# lateral: where is it? split by side: the barracks 'behind' (x nearer home edge) or 'beside'
print("\n== what lateral does (OLS, with fwd) ==")
for nm, f in [('reldmg', lambda x: x['reldmg']), ('dealt50', lambda x: x['dealt50']), ('taken50', lambda x: x['taken50']), ('dealtL', lambda x: x['dealtL']), ('takenL', lambda x: x['takenL']), ('reld', lambda x: x['reld']), ('relt', lambda x: x['relt'])]:
    print("  %-8s ~ fwd05 + lat100:" % nm, ols([[1, x['fwd'] / 0.05, x['lat'] / 100] for x in rows], [f(x) for x in rows], ['1', 'fwd05', 'lat100'])[0])
# barracks side: |dx| vs |dy| from home
def side(x):
    r = x['r']; bx, by = r['us_bk'][3], r['us_bk'][4]
    hx = 0 if r['seat'] == 0 else W; hy = 0 if r['seat'] == 0 else H
    return abs(bx - hx), abs(by - hy)
print("\n== barracks position from home (|dx|,|dy|) by lateral tercile ==")
srt = sorted(rows, key=lambda x: x['lat']); n = len(srt)
for q in range(3):
    part = srt[q * n // 3:(q + 1) * n // 3]
    dx = st.mean(side(x)[0] for x in part); dy = st.mean(side(x)[1] for x in part)
    above = sum(1 for x in part if side(x)[1] / max(1, side(x)[0]) > 1000 / 1920) / len(part)
    print(" T%d lat %3.0f |dx| %4.0f |dy| %4.0f share on the y side of the diagonal %.2f | fwd %.3f won %.3f taken50 %.2f takenL %.2f dealt50 %.2f" % (
        q + 1, st.mean(x['lat'] for x in part), dx, dy, above, st.mean(x['fwd'] for x in part), st.mean(x['won'] for x in part), st.mean(x['taken50'] for x in part), st.mean(x['takenL'] for x in part), st.mean(x['dealt50'] for x in part)))

print("\n== first-release damage: our barracks geometry vs the enemy queen's position at release ==")
D = []
for x in rows:
    r = x['r']; t = x['relt']; ot = r['op_turns']
    if t not in ot: continue
    eqx, eqy = ot[t][5], ot[t][6]
    ehx = W if r['seat'] == 0 else 0; ehy = H if r['seat'] == 0 else 0
    eqhome = math.hypot(eqx - ehx, eqy - ehy)
    eT = ot[t][7]
    D.append((x, eqhome, eT))
print("n", len(D))
print("reldmg ~ edist100 + enemy queen home dist/100 + enemy towers:", ols([[1, x['edist'] / 100, e / 100, t] for x, e, t in D], [x['reldmg'] for x, e, t in D], ['1', 'edist100', 'eqHome100', 'eT'])[0])
print("reldmg ~ fwd05 + enemy queen home dist/100 + enemy towers:", ols([[1, x['fwd'] / 0.05, e / 100, t] for x, e, t in D], [x['reldmg'] for x, e, t in D], ['1', 'fwd05', 'eqHome100', 'eT'])[0])
print("corr(fwd, enemy queen home dist at release) %+.2f" % np.corrcoef([x['fwd'] for x, e, t in D], [e for x, e, t in D])[0, 1])
print("reldmg ~ reld100 alone:", ols([[1, x['reld'] / 100] for x, e, t in D], [x['reldmg'] for x, e, t in D], ['1', 'reld100'])[0])
print("reldmg ~ edist100 alone:", ols([[1, x['edist'] / 100] for x, e, t in D], [x['reldmg'] for x, e, t in D], ['1', 'edist100'])[0])

print("\n== value of HP dealt/taken before t50 for the win ==")
print("won ~ rating + dealt50/10:", logit([[1, x['rating'], x['dealt50'] / 10] for x in dec], y(dec), ['1', 'rating', 'dealt50/10'])[0])
print("won ~ rating + dealt50/10 + taken50/10:", logit([[1, x['rating'], x['dealt50'] / 10, x['taken50'] / 10] for x in dec], y(dec), ['1', 'rating', 'd50/10', 't50/10'])[0])
print("won ~ rating + reldmg/10:", logit([[1, x['rating'], x['reldmg'] / 10] for x in dec], y(dec), ['1', 'rating', 'reldmg/10'])[0])
print("corr(dealt50, taken50) %+.2f, corr(dealt50, dealtL) %+.2f" % (np.corrcoef([x['dealt50'] for x in rows], [x['taken50'] for x in rows])[0, 1], np.corrcoef([x['dealt50'] for x in rows], [x['dealtL'] for x in rows])[0, 1]))

print("\n== the opponent analog: their first BK fwd (wide range) ==")
s = [x for x in dec if x['obk'] is not None]
print("won ~ rating + oBK fwd/0.05 (n=%d):" % len(s), logit([[1, x['rating'], x['obk'] / 0.05] for x in s], y(s), ['1', 'rating', 'oBK05'])[0])
print("won ~ rating + oBK fwd/0.05 + our fwd/0.05:", logit([[1, x['rating'], x['obk'] / 0.05, x['fwd'] / 0.05] for x in s], y(s), ['1', 'rating', 'oBK05', 'fwd05'])[0])
s2 = [x for x in rows if x['obk'] is not None]
print("taken50 ~ oBK fwd/0.05:", ols([[1, x['obk'] / 0.05] for x in s2], [x['taken50'] for x in s2], ['1', 'oBK05'])[0])
print("takenL ~ oBK fwd/0.05:", ols([[1, x['obk'] / 0.05] for x in s2], [x['takenL'] for x in s2], ['1', 'oBK05'])[0])
print("dealt50 ~ oBK fwd/0.05 (their walk cost?):", ols([[1, x['obk'] / 0.05] for x in s2], [x['dealt50'] for x in s2], ['1', 'oBK05'])[0])
print("opponent BK fwd: mean %.3f, sd %.3f, q10 %.3f q90 %.3f" % (st.mean(x['obk'] for x in s2), st.pstdev(x['obk'] for x in s2), sorted(x['obk'] for x in s2)[len(s2) // 10], sorted(x['obk'] for x in s2)[9 * len(s2) // 10]))
for lo, hi in [(0, .25), (.25, .30), (.30, .35), (.35, .40), (.40, 1)]:
    p = [x for x in s2 if lo <= x['obk'] < hi]
    pd = [x for x in p if x['won'] != 0.5]
    print("  oBK [%.2f,%.2f) n %3d our won %.3f opp rating %.2f taken50 %5.2f takenL %5.2f dealt50 %5.2f oBK t %.1f" % (lo, hi, len(p), st.mean(x['won'] for x in p), st.mean(x['rating'] for x in p),
          st.mean(x['taken50'] for x in p), st.mean(x['takenL'] for x in p), st.mean(x['dealt50'] for x in p), st.mean(x['obkt'] for x in p)))
# rating-adjusted expected win by bin: residual
s = [x for x in dec if x['obk'] is not None]
_, b, _ = logit([[1, x['rating']] for x in s], y(s), ['1', 'rating'])
for lo, hi in [(0, .25), (.25, .30), (.30, .35), (.35, .40), (.40, 1)]:
    p = [x for x in s if lo <= x['obk'] < hi]
    exp = st.mean(1 / (1 + math.exp(-(b[0] + b[1] * x['rating']))) for x in p)
    print("  oBK [%.2f,%.2f) decisive n %3d: our won %.3f vs rating-expected %.3f (diff %+.3f, se~%.3f)" % (lo, hi, len(p), st.mean(x['won'] for x in p), exp, st.mean(x['won'] for x in p) - exp, math.sqrt(exp * (1 - exp) / len(p))))
