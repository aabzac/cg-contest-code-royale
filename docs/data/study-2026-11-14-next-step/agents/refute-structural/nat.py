"""Skeptic re-check of the FIRST_FORWARD natural experiment (read-only on the repo and the main checkout).

Per game (our side, v15+v16 Gold placements): the first BARRACKS-K site we built, decomposed into the projection on the
home->enemy diagonal (fwd, in units) and the perpendicular offset (lat); the HP dealt/taken to knights before t50;
the site set known from all built sites of both players plus their point mirrors; the site nearest the F% points.
"""
import csv, json, math, sys
import numpy as np

MAIN = 'C:/Disk_D/Programming/CG/cg-contest-code-royale'
WT = MAIN + '/.claude/worktrees/bot-strategy-next-step-043939'
W, H = 1920.0, 1000.0
D = math.hypot(W, H)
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
            s = g['seat']; r = g['ranks']; sc = g['scores']
            if sc[0] < 0 or sc[1] < 0:
                continue
            won = 1 if r[s] == 0 and r[1 - s] != 0 else 0
            out[int(g['gameId'])] = dict(seat=s, won=won, rating=g['opponent']['ratingAtFetch'])
    return out


def logit(X, y, iters=60):
    X = np.column_stack([np.ones(len(y)), X])
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ b))
        Hm = X.T @ (X * (p * (1 - p))[:, None])
        b = b + np.linalg.solve(Hm, X.T @ (y - p))
    p = 1 / (1 + np.exp(-X @ b))
    Hm = X.T @ (X * (p * (1 - p))[:, None])
    return b, np.sqrt(np.diag(np.linalg.inv(Hm)))


def ols(X, y):
    X = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    s2 = r @ r / (len(y) - X.shape[1])
    return b, np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))


def geo(x, y, home0):
    # home0: True when our home corner is (0,0)
    if not home0:
        x, y = W - x, H - y
    f = (x * W + y * H) / D          # projection along the diagonal, units from home
    lat = (x * H - y * W) / D        # signed perpendicular: >0 below the diagonal toward the bottom-left? (sign only)
    return f, lat, math.hypot(x, y), math.hypot(W - x, H - y)


rows = []
for name, (d, mans) in SETS.items():
    man = manifest(mans)
    first, sites, mines2 = {}, {}, {}
    builds = {}
    for row in csv.DictReader(open(d + '/events.csv')):
        gid = int(row['gid']); us = int(row['us']); t = int(row['t'])
        x, y = float(row['x']), float(row['y'])
        if row['event'] == 'built':
            ss = sites.setdefault(gid, {})
            sid = int(row['site'])
            ss[sid] = (x, y)
            builds.setdefault((gid, us), []).append((t, row['kind'], sid, x, y))
            if row['kind'] == 'BARRACKS-K' and (gid, us) not in first:
                first[(gid, us)] = (t, sid, x, y)
    rel = {}
    allrel = {}
    for row in csv.DictReader(open(d + '/waves.csv')):
        key = (int(row['gid']), int(row['us']))
        if row['type'] != 'K':
            continue
        allrel.setdefault(key, []).append((int(row['t']), int(row['barracks']), float(row['dist']), float(row['fwd']), float(row['damage'])))
    kd50, home, qpos, T50, inc50, inc100, dead = {}, {}, {}, {}, {}, {}, {}
    for row in csv.DictReader(open(d + '/turns.csv')):
        key = (int(row['gid']), int(row['us'])); t = int(row['t'])
        if t == 0:
            home[key] = float(row['qx']) < 960
        if t < 50:
            kd50[key] = kd50.get(key, 0.0) + float(row['kd'] or 0)
        qpos[(key, t)] = (float(row['qx']), float(row['qy']))
        if t == 50:
            T50[key] = int(row['T']); inc50[key] = int(row['income'])
        if t == 100:
            inc100[key] = int(row['income'])
    for gid, g in man.items():
        k = (gid, 1)
        if k not in first or (gid, 0) not in first or k not in home:
            continue
        h0 = home[k]
        bt, bsid, bx, by = first[k]
        f, lat, bh, be = geo(bx, by, h0)
        ot, osid, ox, oy = first[(gid, 0)]
        of_, olat, oh, oe = geo(ox, oy, not h0)   # their own frame
        # known sites (built by anyone) plus point mirrors
        ss = dict(sites[gid])
        pts = {}
        for sid, (x, y) in ss.items():
            pts[(round(x), round(y))] = sid
            pts[(round(W - x), round(H - y))] = sid
        # our builds before the barracks
        bl = sorted(builds.get(k, []))
        before = [(x, y) for (t, kind, sid, x, y) in bl if t < bt or (t == bt and sid != bsid)]
        # queen position when the 2nd structure was built (mine 2) -> walk to barracks site vs to F sites
        nonb = [b for b in bl if b[0] < bt]
        qs = qpos.get((k, nonb[-1][0]), None) if nonb else qpos.get((k, 0))
        fsite = {}
        for F in (25, 30, 35, 40):
            fx, fy = (F / 100 * W, F / 100 * H) if h0 else (W - F / 100 * W, H - F / 100 * H)
            best, bd = None, 1e18
            for (x, y) in pts:
                if any(abs(x - bx2) < 1 and abs(y - by2) < 1 for (bx2, by2) in before):
                    continue
                dd = (x - fx) ** 2 + (y - fy) ** 2
                if dd < bd:
                    bd, best = dd, (x, y)
            sf, slat, sh, se = geo(best[0], best[1], h0)
            walk_now = math.hypot(qs[0] - bx, qs[1] - by) if qs else float('nan')
            walk_f = math.hypot(qs[0] - best[0], qs[1] - best[1]) if qs else float('nan')
            fsite[F] = dict(bedist=se, bhome=sh, fwd=sf, lat=slat, same=abs(best[0] - bx) < 1 and abs(best[1] - by) < 1,
                            dwalk=walk_f - walk_now, dpt=math.sqrt(bd))
        rels = sorted(allrel.get(k, []))
        r1 = rels[0] if rels else None
        rows.append(dict(set=name, gid=gid, won=g['won'], rating=g['rating'], bt=bt, f=f, lat=lat, bhome=bh, bedist=be,
                         of=of_, olat=olat, ohome=oh, obedist=math.hypot((0 if h0 else W) - ox, (0 if h0 else H) - oy),
                         taken50=kd50.get(k, 0.0), dealt50=kd50.get((gid, 0), 0.0), T50=T50.get(k, np.nan),
                         inc50=inc50.get(k, np.nan), inc100=inc100.get(k, np.nan), nsites=len(ss) * 2,
                         r1d=r1[2] if r1 else np.nan, r1dmg=r1[4] if r1 else np.nan, r1t=r1[0] if r1 else np.nan,
                         nrel=len(rels), fsite=fsite))

R = rows
A = lambda k, s=None: np.array([r[k] for r in (s if s is not None else R)], dtype=float)
print('n games', len(R), ' v16', sum(r['set'] == 'v16' for r in R), ' v15', sum(r['set'] == 'v15' for r in R))
for k in ['f', 'lat', 'bhome', 'bedist', 'of', 'olat', 'bt', 'r1d', 'r1t', 'r1dmg', 'dealt50', 'taken50']:
    a = A(k); a = a[~np.isnan(a)]
    print(f'  {k:8s} mean {a.mean():8.1f} sd {a.std():7.1f} q10 {np.quantile(a, .1):8.1f} q90 {np.quantile(a, .9):8.1f}')
print('  |lat| mean %.1f; f as fraction of D: mean %.3f' % (np.abs(A('lat')).mean(), A('f').mean() / D))
print('corr(f, lat) %.3f corr(bedist,|lat|) %.3f corr(bedist,f) %.3f corr(bhome,|lat|) %.3f' % (
    np.corrcoef(A('f'), A('lat'))[0, 1], np.corrcoef(A('bedist'), np.abs(A('lat')))[0, 1],
    np.corrcoef(A('bedist'), A('f'))[0, 1], np.corrcoef(A('bhome'), np.abs(A('lat')))[0, 1]))

y = A('won')
def show(label, cols, s=None):
    s = s if s is not None else R
    X = np.column_stack([c(s) for _, c in cols])
    b, se = logit(X, A('won', s))
    print(f'logit won ~ {label} (n={len(s)}): ' + ', '.join(f'{n} {b[i + 1]:+.3f} ({se[i + 1]:.3f})' for i, (n, _) in enumerate(cols)))
    return b, se

rat = ('rating', lambda s: A('rating', s))
c100 = lambda k: (k + '/100', lambda s: A(k, s) / 100)
absl = ('|lat|/100', lambda s: np.abs(A('lat', s)) / 100)
sgl = ('lat/100', lambda s: A('lat', s) / 100)
print()
show('rating + bedist', [rat, c100('bedist')])
show('rating + bedist + bhome', [rat, c100('bedist'), c100('bhome')])
show('rating + fwd + |lat|', [rat, c100('f'), absl])
show('rating + fwd + signed lat', [rat, c100('f'), sgl])
show('rating + fwd + |lat| + obedist', [rat, c100('f'), absl, c100('obedist')])
for nm in ['v15', 'v16']:
    s = [r for r in R if r['set'] == nm]
    show(f'{nm}: rating + fwd + |lat|', [rat, c100('f'), absl], s)
print('\nmediation (does the barracks site act through the first-50-turn HP?)')
show('rating + bedist + dealt50 + taken50', [rat, c100('bedist'), ('dealt50', lambda s: A('dealt50', s)), ('taken50', lambda s: A('taken50', s))])
show('rating + fwd + |lat| + dealt50 + taken50', [rat, c100('f'), absl, ('dealt50', lambda s: A('dealt50', s)), ('taken50', lambda s: A('taken50', s))])
print('\nOLS of the HP channel on fwd and |lat| (rating, obedist controls)')
for k in ['dealt50', 'taken50', 'r1dmg', 'r1d']:
    s = [r for r in R if not math.isnan(r[k])]
    X = np.column_stack([A('rating', s), A('f', s) / 100, np.abs(A('lat', s)) / 100, A('obedist', s) / 100])
    b, se = ols(X, A(k, s))
    print(f'  {k:8s}: fwd/100 {b[2]:+.2f} ({se[2]:.2f})  |lat|/100 {b[3]:+.2f} ({se[3]:.2f})  obedist/100 {b[4]:+.2f} ({se[4]:.2f})')

print('\ngeometry confounders: OLS of our income/towers on the site position')
for k in ['inc50', 'inc100', 'T50', 'bt']:
    s = [r for r in R if not math.isnan(r[k])]
    X = np.column_stack([A('rating', s), A('f', s) / 100, np.abs(A('lat', s)) / 100])
    b, se = ols(X, A(k, s))
    print(f'  {k:6s}: fwd/100 {b[2]:+.3f} ({se[2]:.3f})  |lat|/100 {b[3]:+.3f} ({se[3]:.3f})')
show('rating + bedist + inc100 + T50', [rat, c100('bedist'), ('inc100', lambda s: A('inc100', s)), ('T50', lambda s: A('T50', s))],
     [r for r in R if not math.isnan(r['inc100']) and not math.isnan(r['T50'])])

print('\nF-point sites (known sites = built by anyone + point mirrors; excluding our own earlier builds)')
for F in (25, 30, 35, 40):
    fs = [r['fsite'][F] for r in R]
    be = np.array([x['bedist'] for x in fs]); bh = np.array([x['bhome'] for x in fs]); ff = np.array([x['fwd'] for x in fs])
    ll = np.abs(np.array([x['lat'] for x in fs])); same = np.mean([x['same'] for x in fs])
    dw = np.array([x['dwalk'] for x in fs]); dw = dw[~np.isnan(dw)]
    dbe = be - A('bedist'); dbh = bh - A('bhome'); dff = ff - A('f'); dll = ll - np.abs(A('lat'))
    # predicted logit change from the two natural-experiment models
    print(f'  F{F}: same site as now {same * 100:.0f}%; site bedist mean {be.mean():.0f} (q10 {np.quantile(be, .1):.0f}); '
          f'dbedist {dbe.mean():+.0f}, dbhome {dbh.mean():+.0f}, dfwd {dff.mean():+.0f}, d|lat| {dll.mean():+.0f}; '
          f'dwalk from the queen after the last pre-barracks build {dw.mean():+.0f} (median {np.median(dw):+.0f})')
    globals()[f'D{F}'] = (dbe, dbh, dff, dll)

print('\npredicted dlogit for F30 under each model (mean over games, linear):')
dbe, dbh, dff, dll = D30
for label, cols, deltas in [('bedist only', [rat, c100('bedist')], [dbe / 100]),
                            ('bedist + bhome', [rat, c100('bedist'), c100('bhome')], [dbe / 100, dbh / 100]),
                            ('fwd + |lat|', [rat, c100('f'), absl], [dff / 100, dll / 100])]:
    X = np.column_stack([c(R) for _, c in cols])
    b, se = logit(X, A('won'))
    Xc = np.column_stack([np.ones(len(R)), X])
    cov = np.linalg.inv(Xc.T @ (Xc * ((lambda p: p * (1 - p))(1 / (1 + np.exp(-Xc @ b))))[:, None]))
    g = np.zeros(len(b)); g[2:2 + len(deltas)] = [dd.mean() for dd in deltas]
    eff = g @ b; sd = math.sqrt(g @ cov @ g)
    print(f'  {label:16s}: {eff:+.3f} logit (se {sd:.3f}) -> {eff * 2.894:+.2f} points at scale 2.894')

print('\nour K releases (all) by release distance to the enemy queen: damage in the 35-turn window')
rr = []
for name, (d, mans) in SETS.items():
    man = manifest(mans)
    for row in csv.DictReader(open(d + '/waves.csv')):
        if row['type'] != 'K' or int(row['gid']) not in man:
            continue
        rr.append((int(row['us']), int(row['t']), float(row['dist']), float(row['damage'])))
for us in (1, 0):
    print('  ours' if us else '  theirs (on us)')
    for lo, hi in [(0, 800), (800, 1000), (1000, 1200), (1200, 1400), (1400, 9999)]:
        s = [x for x in rr if x[0] == us and lo <= x[2] < hi]
        e = [x for x in s if x[1] < 50]
        if s:
            print(f'    {lo:4d}-{hi:4d}: n {len(s):4d} dmg {np.mean([x[3] for x in s]):5.2f} | before t50 n {len(e):4d} dmg {np.mean([x[3] for x in e]) if e else float("nan"):5.2f}')

print('\nfirst release of ours: damage by release distance band (rating-adjusted OLS slope per 100)')
s = [r for r in R if not math.isnan(r['r1d'])]
X = np.column_stack([A('rating', s), A('r1d', s) / 100])
b, se = ols(X, A('r1dmg', s))
print(f'  r1dmg ~ rating + r1d/100: {b[2]:+.2f} ({se[2]:.2f}); mean r1d {A("r1d", s).mean():.0f}, mean r1t {A("r1t", s).mean():.1f}')
X = np.column_stack([A('rating', s), A('r1d', s) / 100, A('bedist', s) / 100])
b, se = ols(X, A('r1dmg', s))
print(f'  r1dmg ~ rating + r1d/100 + bedist/100: r1d {b[2]:+.2f} ({se[2]:.2f}) bedist {b[3]:+.2f} ({se[3]:.2f})')
X = np.column_stack([A('rating', s), A('r1d', s) / 100])
b, se = logit(X, A('won', s))
print(f'  logit won ~ rating + r1d/100: {b[2]:+.3f} ({se[2]:.3f})')
X = np.column_stack([A('rating', s), A('r1d', s) / 100, A('bedist', s) / 100])
b, se = logit(X, A('won', s))
print(f'  logit won ~ rating + r1d/100 + bedist/100: r1d {b[2]:+.3f} ({se[2]:.3f}) bedist {b[3]:+.3f} ({se[3]:.3f})')
