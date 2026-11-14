# Skeptic checks of the FIRST_FORWARD proposal on v15+v16 Gold probes (recs.pkl from load.py).
import os, pickle, math, statistics as st
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
recs = pickle.load(open(os.path.join(HERE, "recs.pkl"), "rb"))
W, H = 1920, 1000
DIAG = math.hypot(W, H)

def logit(X, y, names):
    X = np.asarray(X, float); y = np.asarray(y, float); b = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ b)); Wt = p * (1 - p)
        Hm = X.T @ (X * Wt[:, None]); g = X.T @ (y - p); b += np.linalg.solve(Hm, g)
    se = np.sqrt(np.diag(np.linalg.inv(Hm)))
    return "  ".join("%s %+.3f (%.3f)" % (n, b[i], se[i]) for i, n in enumerate(names) if n != '1'), b, se

def ols(X, y, names):
    X = np.asarray(X, float); y = np.asarray(y, float)
    c, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ c; s2 = e @ e / (len(y) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return "  ".join("%s %+.2f (%.2f)" % (n, c[i], se[i]) for i, n in enumerate(names) if n != '1'), c, se

def kd_before(turns, t0, t1):
    return sum(v[2] for t, v in turns.items() if t0 <= t < t1)

rows = []
for r in recs:
    if r['us_bk'] is None or not r['us_rel']: continue
    bt, bf, bh, bx, by, bsite = r['us_bk']
    # enemy corner distance of our first BK
    hx = 0 if r['seat'] == 0 else W; hy = 0 if r['seat'] == 0 else H
    ex, ey = W - hx, H - hy
    edist = math.hypot(bx - ex, by - ey)
    lat = abs(((bx - hx) * (ey - hy) - (by - hy) * (ex - hx)) / DIAG)  # lateral offset from the diagonal
    rel = r['us_rel'][0]
    ut, ot = r['us_turns'], r['op_turns']
    hp0 = ut[0][0] if 0 in ut else None
    d = dict(r=r, won=r['won'], rating=r['rating'], fwd=bf, home=bh, edist=edist, lat=lat, bkt=bt,
             relt=rel[0], reld=rel[1], reldmg=rel[3], relET=rel[4],
             dealt50=kd_before(ot, 0, 50), taken50=kd_before(ut, 0, 50), dealtL=kd_before(ot, 50, 200), takenL=kd_before(ut, 50, 200),
             hp0=hp0, seat=r['seat'], ver=r['ver'], up=r['upload'],
             obk=r['op_bk'][1] if r['op_bk'] else None, obkt=r['op_bk'][0] if r['op_bk'] else None,
             m1=r['us_mines3'][0][1] if r['us_mines3'] else None, m2=r['us_mines3'][1][1] if len(r['us_mines3']) > 1 else None,
             t1=r['us_towers'][0] if r['us_towers'] else None, t2=r['us_towers'][1] if len(r['us_towers']) > 1 else None,
             inc100=ut[100][4] if 100 in ut else None, oinc100=ot[100][4] if 100 in ot else None,
             nrel=len(r['us_rel']), nrel_same=sum(1 for w in r['us_rel'] if True),
             )
    rows.append(d)
print("games with our BK and a K release:", len(rows))
fw = sorted(x['fwd'] for x in rows)
n = len(fw)
print("our first BK fwd: mean %.3f median %.3f q10 %.3f q90 %.3f max %.3f; >=0.27 %.1f%%  >=0.30 %.1f%%" % (st.mean(fw), fw[n // 2], fw[n // 10], fw[9 * n // 10], fw[-1],
      100 * sum(f >= 0.27 for f in fw) / n, 100 * sum(f >= 0.30 for f in fw) / n))
print("our first BK: turn median %.1f, homeDist mean %.0f, enemy-corner dist mean %.0f, lateral off-diagonal mean %.0f" % (st.median(x['bkt'] for x in rows), st.mean(x['home'] for x in rows), st.mean(x['edist'] for x in rows), st.mean(x['lat'] for x in rows)))
print("first release: turn median %.1f mean %.1f, dist to enemy queen mean %.0f, damage mean %.2f, enemy towers at release mean %.2f" % (
    st.median(x['relt'] for x in rows), st.mean(x['relt'] for x in rows), st.mean(x['reld'] for x in rows), st.mean(x['reldmg'] for x in rows), st.mean(x['relET'] for x in rows)))
# share of our releases from the first barracks site: releases whose fwd equals first BK's fwd (+-0.002)
tot = same = 0; tot50 = same50 = 0
for x in rows:
    for w in x['r']['us_rel']:
        tot += 1; s = abs(w[2] - x['fwd']) < 0.002
        same += s
        if w[0] >= 50: tot50 += 1; same50 += s
print("releases (nearest-barracks fwd) from the first BK's site: %.1f%% of all (%d), %.1f%% from t50 (%d)" % (100 * same / tot, tot, 100 * same50 / tot50, tot50))

print("\n== correlation of our BK fwd with map/other features ==")
def corr(a, b):
    a = np.array(a, float); b = np.array(b, float); return np.corrcoef(a, b)[0, 1]
sel = [x for x in rows if x['m2'] is not None and x['t1'] and x['t2'] and x['obk'] is not None and x['inc100'] is not None and x['oinc100'] is not None]
print("n", len(sel))
for k, f in [('2nd mine fwd', lambda x: x['m2']), ('1st mine fwd', lambda x: x['m1']), ('1st tower fwd', lambda x: x['t1'][1]), ('2nd tower turn', lambda x: x['t2'][0]),
             ('BK turn', lambda x: x['bkt']), ('opp BK fwd', lambda x: x['obk']), ('opp rating', lambda x: x['rating']), ('hp0', lambda x: x['hp0']),
             ('our inc t100', lambda x: x['inc100']), ('opp inc t100', lambda x: x['oinc100']), ('home', lambda x: x['home']), ('edist', lambda x: x['edist']), ('lateral', lambda x: x['lat']),
             ('taken50', lambda x: x['taken50']), ('dealt50', lambda x: x['dealt50']), ('rel dist', lambda x: x['reld']), ('rel dmg', lambda x: x['reldmg']), ('relET', lambda x: x['relET'])]:
    print("  corr(fwd, %-14s) %+.2f" % (k, corr([x['fwd'] for x in sel], [f(x) for x in sel])))

print("\n== quartiles of our first BK fwd ==")
srt = sorted(rows, key=lambda x: x['fwd'])
for q in range(4):
    part = srt[q * n // 4:(q + 1) * n // 4]
    print(" Q%d n %3d fwd %.3f home %4.0f edist %4.0f lat %3.0f | bk t %.1f rel t %.1f d %4.0f dmg %5.2f eTow %.2f | dealt50 %5.2f taken50 %5.2f dealtL %5.2f takenL %5.2f | won %.3f rating %.2f oBKfwd %.3f hp0 %.0f" % (
        q + 1, len(part), st.mean(x['fwd'] for x in part), st.mean(x['home'] for x in part), st.mean(x['edist'] for x in part), st.mean(x['lat'] for x in part),
        st.mean(x['bkt'] for x in part), st.mean(x['relt'] for x in part), st.mean(x['reld'] for x in part), st.mean(x['reldmg'] for x in part), st.mean(x['relET'] for x in part),
        st.mean(x['dealt50'] for x in part), st.mean(x['taken50'] for x in part), st.mean(x['dealtL'] for x in part), st.mean(x['takenL'] for x in part),
        st.mean(x['won'] for x in part), st.mean(x['rating'] for x in part), st.mean(x['obk'] for x in part if x['obk'] is not None), st.mean(x['hp0'] for x in part)))
# finer bins
print("\n== fwd bins ==")
for lo, hi in [(0, .19), (.19, .21), (.21, .23), (.23, .25), (.25, .27), (.27, .40)]:
    part = [x for x in rows if lo <= x['fwd'] < hi]
    if part: print(" [%.2f,%.2f) n %3d won %.3f rating %.2f rel d %4.0f dmg %5.2f dealt50 %5.2f taken50 %5.2f" % (lo, hi, len(part), st.mean(x['won'] for x in part), st.mean(x['rating'] for x in part),
        st.mean(x['reld'] for x in part), st.mean(x['reldmg'] for x in part), st.mean(x['dealt50'] for x in part), st.mean(x['taken50'] for x in part)))

dec = [x for x in rows if x['won'] != 0.5]
print("\n== win logit models (n=%d decisive) ==" % len(dec))
y = [x['won'] for x in dec]
print("M1 rating+fwd/0.05:   ", logit([[1, x['rating'], x['fwd'] / 0.05] for x in dec], y, ['1', 'rating', 'fwd05'])[0])
s2 = [x for x in dec if x['obk'] is not None]
print("M2 +oppBKfwd+hp0+seat+ver (n=%d):" % len(s2), logit([[1, x['rating'], x['fwd'] / 0.05, x['obk'] / 0.05, x['hp0'] / 10, x['seat'], x['ver'] == 'v16'] for x in s2], [x['won'] for x in s2], ['1', 'rating', 'fwd05', 'oBK05', 'hp0/10', 'seat', 'v16'])[0])
print("M3 +home/100 (along vs across):", logit([[1, x['rating'], x['fwd'] / 0.05, x['lat'] / 100] for x in dec], y, ['1', 'rating', 'fwd05', 'lat100'])[0])
print("M4 mediation +dealt50/10:", logit([[1, x['rating'], x['fwd'] / 0.05, x['dealt50'] / 10] for x in dec], y, ['1', 'rating', 'fwd05', 'dealt50/10'])[0])
print("M5 mediation +dealt50+taken50+dealtL+takenL (/10):", logit([[1, x['rating'], x['fwd'] / 0.05, x['dealt50'] / 10, x['taken50'] / 10, x['dealtL'] / 10, x['takenL'] / 10] for x in dec], y, ['1', 'rating', 'fwd05', 'd50', 't50', 'dL', 'tL'])[0])
print("M6 mediation +first release dmg/10:", logit([[1, x['rating'], x['fwd'] / 0.05, x['reldmg'] / 10] for x in dec], y, ['1', 'rating', 'fwd05', 'reldmg/10'])[0])
for v in ('v15', 'v16'):
    s = [x for x in dec if x['ver'] == v]
    print("M1 %s (n=%d):" % (v, len(s)), logit([[1, x['rating'], x['fwd'] / 0.05] for x in s], [x['won'] for x in s], ['1', 'rating', 'fwd05'])[0])
for v in ('v15', 'v16'):
    for u in (1, 2, 3):
        s = [x for x in dec if x['ver'] == v and x['up'] == u]
        print("   M1 %s upload %d (n=%d):" % (v, u, len(s)), logit([[1, x['rating'], x['fwd'] / 0.05] for x in s], [x['won'] for x in s], ['1', 'rating', 'fwd05'])[0])
for nm, f in [('rating<20', lambda x: x['rating'] < 20), ('20-22', lambda x: 20 <= x['rating'] < 22), ('22+', lambda x: x['rating'] >= 22)]:
    s = [x for x in dec if f(x)]
    print("M1 %s (n=%d):" % (nm, len(s)), logit([[1, x['rating'], x['fwd'] / 0.05] for x in s], [x['won'] for x in s], ['1', 'rating', 'fwd05'])[0])

print("\n== OLS mechanism ==")
A = [[1, x['fwd'] / 0.05] for x in rows]
print("first release dmg ~ fwd05:", ols(A, [x['reldmg'] for x in rows], ['1', 'fwd05'])[0])
print("first release dist ~ fwd05:", ols(A, [x['reld'] for x in rows], ['1', 'fwd05'])[0])
print("first release dmg ~ fwd05 + reld/100 + relET:", ols([[1, x['fwd'] / 0.05, x['reld'] / 100, x['relET']] for x in rows], [x['reldmg'] for x in rows], ['1', 'fwd05', 'reld100', 'relET'])[0])
print("first release dmg ~ edist/100 + home/100:", ols([[1, x['edist'] / 100, x['home'] / 100] for x in rows], [x['reldmg'] for x in rows], ['1', 'edist100', 'home100'])[0])
print("dealt50 ~ fwd05:", ols(A, [x['dealt50'] for x in rows], ['1', 'fwd05'])[0])
print("taken50 ~ fwd05:", ols(A, [x['taken50'] for x in rows], ['1', 'fwd05'])[0])
print("dealtL ~ fwd05:", ols(A, [x['dealtL'] for x in rows], ['1', 'fwd05'])[0])
print("takenL ~ fwd05:", ols(A, [x['takenL'] for x in rows], ['1', 'fwd05'])[0])
print("rel turn ~ fwd05:", ols(A, [x['relt'] for x in rows], ['1', 'fwd05'])[0])
s = [x for x in rows if x['t2']]
print("2nd tower turn ~ home/100:", ols([[1, x['home'] / 100] for x in s], [x['t2'][0] for x in s], ['1', 'home100'])[0], "n", len(s), "mean t2 %.1f" % st.mean(x['t2'][0] for x in s))
print("2nd tower turn ~ fwd05:", ols([[1, x['fwd'] / 0.05] for x in s], [x['t2'][0] for x in s], ['1', 'fwd05'])[0])
s = [x for x in rows if x['inc100'] is not None]
print("our income t100 ~ fwd05:", ols([[1, x['fwd'] / 0.05] for x in s], [x['inc100'] for x in s], ['1', 'fwd05'])[0])
s = [x for x in rows if x['m2'] is not None]
print("BK fwd ~ 2nd mine fwd:", ols([[1, x['m2']] for x in s], [x['fwd'] for x in s], ['1', 'm2fwd'])[0], " mean 2nd mine fwd %.3f" % st.mean(x['m2'] for x in s))
pickle.dump(rows, open(os.path.join(HERE, "rows.pkl"), "wb"))
