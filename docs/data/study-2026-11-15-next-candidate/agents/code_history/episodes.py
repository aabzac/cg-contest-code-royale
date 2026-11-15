"""Contact episodes of our queen (maximal runs of turns with an enemy knight within 250 before the turn) in the probe's
turns.csv: HP lost to knights per game by the episode's start state. Usage: python -B -I episodes.py <probe dir> [label]
Start state: the phase of the first contact turn, the own towers covering her then (towersCov), the own towers standing (T),
and the command class of the turn before the episode (what she was doing when the knights came within 250).
Bootstrap over games, 2000 resamples, seed 1."""
import csv, sys, collections, random

P = sys.argv[1]
label = sys.argv[2] if len(sys.argv) > 2 else P


def cls(r):
    c, what, site, touch, gk = r['cmd'], r['what'], r['site'], r['touch'], r['targetKind']
    if c == 'M': return 'MOVE'
    if c == 'W': return 'WAIT'
    if what == 'TOWER':
        if gk == 'F': return 'building a tower on a touched free site' if site == touch else 'walking to a free site for a tower'
        if gk == 'T': return 'topping up the touched own tower' if site == touch else 'walking to an own tower'
        return 'TOWER other'
    if what == 'MINE':
        return 'building/upgrading a mine on the touched site' if site == touch else 'walking to a mine site'
    if what.startswith('BARRACKS'):
        return 'building a barracks on the touched site' if site == touch else 'walking to a barracks site'
    return 'other'


def phase(t):
    return '0-49' if t < 50 else '50-99' if t < 100 else '100-249'


rows = collections.defaultdict(list)
for r in csv.DictReader(open(P + '/turns.csv')):
    if r['us'] != '1': continue
    rows[r['gid']].append(r)
games = sorted(rows)
n = len(games)
per = []  # per game dict key -> [episodes, kd, turns]
first = []  # per game: (T at first contact, kd0-49, first contact turn)
for g in games:
    rs = sorted(rows[g], key=lambda r: int(r['t']))
    d = collections.defaultdict(lambda: [0, 0, 0])
    ep = None
    prev = None
    fc = None
    kd49 = 0
    for r in rs:
        t = int(r['t']); kd = int(r['kd']); k250 = int(r['k250'])
        if t < 50: kd49 += kd
        if k250 > 0:
            if fc is None: fc = (int(r['T']), t, int(r['towersCov']), cls(prev) if prev else 'none')
            if ep is None:
                cov = int(r['towersCov']); T = int(r['T'])
                before = cls(prev) if prev else 'none'
                pk500 = int(prev['k500']) if prev else 0
                ep = [phase(t), cov, T, before, pk500, 0, 0]
            ep[5] += kd; ep[6] += 1
        else:
            if ep is not None:
                ph, cov, T, before, pk500, kdsum, turns = ep
                covs = str(cov) if cov < 3 else '3+'
                for key in (('all', 'all'), (ph, 'all'), ('all', 'cov ' + covs), (ph, 'cov ' + covs), ('all', 'before: ' + before), (ph, 'before: ' + before),
                            ('all', 'T ' + (str(T) if T < 3 else '3+')), (ph, 'T ' + (str(T) if T < 3 else '3+')),
                            ('all', 'warned (a knight within 500 the turn before)' if pk500 > 0 else 'not warned'),
                            (ph, 'warned (a knight within 500 the turn before)' if pk500 > 0 else 'not warned')):
                    d[key][0] += 1; d[key][1] += kdsum; d[key][2] += turns
                ep = None
        prev = r
    if ep is not None:
        ph, cov, T, before, pk500, kdsum, turns = ep
        covs = str(cov) if cov < 3 else '3+'
        for key in (('all', 'all'), (ph, 'all'), ('all', 'cov ' + covs), (ph, 'cov ' + covs), ('all', 'before: ' + before), (ph, 'before: ' + before),
                    ('all', 'T ' + (str(T) if T < 3 else '3+')), (ph, 'T ' + (str(T) if T < 3 else '3+'))):
            d[key][0] += 1; d[key][1] += kdsum; d[key][2] += turns
    per.append(d)
    first.append((fc, kd49))

rng = random.Random(1)
idx = [[rng.randrange(n) for _ in range(n)] for _ in range(2000)]


def boot(vals):
    m = sum(vals) / n
    bs = sorted(sum(vals[i] for i in ix) / n for ix in idx)
    return m, bs[49], bs[1949]


keys = set()
for d in per: keys.update(d.keys())
print('== %s: %d games' % (label, n))
print('%-8s %-52s %8s %8s %24s %8s' % ('phase', 'episode start', 'ep/g', 'turns/ep', 'kd/g (95 % boot)', 'kd/ep'))
for k in sorted(keys, key=lambda k: (k[0], k[1].split(' ')[0], -sum(d[k][1] for d in per if k in d))):
    e = [d[k][0] if k in d else 0 for d in per]
    kd = [d[k][1] if k in d else 0 for d in per]
    tn = [d[k][2] if k in d else 0 for d in per]
    if sum(e) < 10: continue
    m, lo, hi = boot(kd)
    print('%-8s %-52s %8.2f %8.2f %8.2f (%5.2f..%5.2f) %8.2f' % (k[0], k[1], sum(e) / n, sum(tn) / max(1, sum(e)), m, lo, hi, sum(kd) / max(1, sum(e))))

print()
print('first contact: towers standing then, HP to knights on turns 0-49')
by = collections.defaultdict(list)
for fc, kd49 in first:
    if fc is None: by['no contact'].append(kd49); continue
    by['T=%s at first contact' % (fc[0] if fc[0] < 3 else '3+')].append(kd49)
    by['first contact while: ' + fc[3]].append(kd49)
    by['first contact turn %s' % ('<20' if fc[1] < 20 else '20-24' if fc[1] < 25 else '25-29' if fc[1] < 30 else '30+')].append(kd49)
for k in sorted(by):
    v = by[k]
    m = sum(v) / len(v)
    sd = (sum((x - m) ** 2 for x in v) / max(1, len(v) - 1)) ** 0.5
    print('  %-62s games %4d  kd0-49 %6.2f +- %5.2f (SE)' % (k, len(v), m, sd / len(v) ** 0.5))
