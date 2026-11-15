"""The proxy's reading of every Gold step v11..v17 from retro.csv (cgCounter: bots v11-v17 on every Gold game of v11-v17):
candidate less control, paired by script, HP our queen loses to knights on turns 0-49, 50-99, 0-99 and 100-249 (past the horizon,
context only), contact turns 0-99; on all scripts and on the control's own games (G6's set). Mean with a normal 95 % interval
over scripts and a bootstrap check (2000 resamples, seed 1) for the 0-49 column.
Usage: python -B -I steps.py <retro.csv>"""
import csv, sys, collections, random, math

rows = collections.defaultdict(dict)
meta = {}
for r in csv.DictReader(open(sys.argv[1])):
    rows[r['gid']][r['bot']] = r
    meta[r['gid']] = r['version']


def f(r, cols):
    return sum(float(r[c]) for c in cols)


def stat(v):
    n = len(v)
    m = sum(v) / n
    sd = (sum((x - m) ** 2 for x in v) / (n - 1)) ** 0.5
    se = sd / n ** 0.5
    return m, m - 1.96 * se, m + 1.96 * se


def boot(v):
    rng = random.Random(1)
    n = len(v)
    bs = sorted(sum(v[rng.randrange(n)] for _ in range(n)) / n for _ in range(2000))
    return bs[49], bs[1949]


arena = {'v12': 3.48, 'v13': 1.48, 'v14': 0.50, 'v15': -0.26, 'v16': -0.06, 'v17': 1.00}
vs = ['v11', 'v12', 'v13', 'v14', 'v15', 'v16', 'v17']
print('step        set            n   kd 0-49 (95 %)  [boot]            kd 50-99          kd 0-99           kd 100-249 (context)  contact turns 0-99   arena step')
xs49 = []; xs99 = []; ys = []
for i in range(1, len(vs)):
    c, b = vs[i], vs[i - 1]
    for setname, sel in (('all scripts', None), ("control's games", b), ("candidate's games", c)):
        d49 = []; d5099 = []; d99 = []; dlate = []; dc = []
        for g, m in rows.items():
            if c not in m or b not in m: continue
            if sel is not None and meta[g] != sel: continue
            rc, rb = m[c], m[b]
            d49.append(f(rc, ['kd0', 'kd25']) - f(rb, ['kd0', 'kd25']))
            d5099.append(f(rc, ['kd50', 'kd75']) - f(rb, ['kd50', 'kd75']))
            d99.append(f(rc, ['kd0', 'kd25', 'kd50', 'kd75']) - f(rb, ['kd0', 'kd25', 'kd50', 'kd75']))
            dlate.append(f(rc, ['kd100', 'kd150', 'kd200']) - f(rb, ['kd100', 'kd150', 'kd200']))
            dc.append(f(rc, ['c0', 'c25', 'c50', 'c75']) - f(rb, ['c0', 'c25', 'c50', 'c75']))
        a = stat(d49); b5 = stat(d5099); a99 = stat(d99); al = stat(dlate); ac = stat(dc)
        bl, bh = boot(d49)
        print('%s-%s  %-18s %4d  %+.2f (%+.2f..%+.2f) [%+.2f..%+.2f]  %+.2f (%+.2f..%+.2f)  %+.2f (%+.2f..%+.2f)  %+.2f (%+.2f..%+.2f)  %+.2f (%+.2f..%+.2f)  %+.2f' % (
            c, b, setname, len(d49), a[0], a[1], a[2], bl, bh, b5[0], b5[1], b5[2], a99[0], a99[1], a99[2], al[0], al[1], al[2], ac[0], ac[1], ac[2], arena[c]))
        if setname == 'all scripts':
            xs49.append(a[0]); xs99.append(a99[0]); ys.append(arena[c])


def pearson(x, y):
    n = len(x); mx = sum(x) / n; my = sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y)); sxx = sum((a - mx) ** 2 for a in x); syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


def slope0(x, y):
    return sum(a * b for a, b in zip(x, y)) / sum(a * a for a in x)


print()
print('six Gold steps, all scripts: Pearson(kd 0-49 step, arena step) %.2f; Pearson(kd 0-99 step, arena step) %.2f' % (pearson(xs49, ys), pearson(xs99, ys)))
print('least-squares slope through the origin, rating points per HP: on 0-49 %.2f, on 0-99 %.2f' % (slope0(xs49, ys), slope0(xs99, ys)))
print('levels: HP to knights of each version on its own games (the record), 0-49 / 50-99 / 100-249')
for v in vs:
    a = []; b = []; c = []
    for g, m in rows.items():
        if meta[g] != v or v not in m: continue
        r = m[v]
        a.append(f(r, ['kd0', 'kd25'])); b.append(f(r, ['kd50', 'kd75'])); c.append(f(r, ['kd100', 'kd150', 'kd200']))
    print('  %s on its own %d games: %.2f / %.2f / %.2f' % (v, len(a), sum(a) / len(a), sum(b) / len(b), sum(c) / len(c)))
