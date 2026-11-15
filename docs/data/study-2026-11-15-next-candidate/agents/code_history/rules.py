"""HP our queen loses to knights by the rule behind her command, v17's and v16's Gold placement games (ArenaProbe turns.csv).
Usage: python -B -I rules.py <probe dir> [label]
State: contact = an enemy knight within 250 before the turn (k250>0); approach = none within 250, one within 500; far = none within 500.
Command class from cmd/what/site/touch/targetKind. kd = knight damage on the turn of the command.
Per-game means with a bootstrap over games (2000 resamples, seed 1)."""
import csv, sys, collections, random

P = sys.argv[1]
label = sys.argv[2] if len(sys.argv) > 2 else P


def cls(r):
    c, what, site, touch, gk = r['cmd'], r['what'], r['site'], r['touch'], r['targetKind']
    if c == 'M': return 'MOVE'
    if c == 'W': return 'WAIT'
    if what == 'TOWER':
        if gk == 'F': return 'new tower, touched free site' if site == touch else 'walk to a free site for a tower'
        if gk == 'T': return 'top-up of the touched own tower' if site == touch else 'walk to an own tower'
        return 'TOWER other ' + gk
    if what == 'MINE':
        return 'mine on the touched site' if site == touch else 'walk to a mine site'
    if what.startswith('BARRACKS'):
        return 'barracks on the touched site' if site == touch else 'walk to a barracks site'
    return 'other ' + c + ' ' + what


def phase(t):
    return '0-49' if t < 50 else '50-99' if t < 100 else '100-249'


games = []
gidx = {}
# per game: dict key -> [turns, kd]
per = []
tot = []
for r in csv.DictReader(open(P + '/turns.csv')):
    if r['us'] != '1': continue
    g = r['gid']
    if g not in gidx:
        gidx[g] = len(games); games.append(g); per.append(collections.defaultdict(lambda: [0, 0])); tot.append(collections.defaultdict(float))
    d = per[gidx[g]]
    t = int(r['t']); kd = int(r['kd']); k250 = int(r['k250']); k500 = int(r['k500']); T = int(r['T'])
    state = 'contact' if k250 > 0 else 'approach' if k500 > 0 else 'far'
    k = cls(r)
    for key in ((state, 'all', k), (state, phase(t), k), (state, 'all', '*'), (state, phase(t), '*'),
                ('any', 'all', '*'), ('any', phase(t), '*')):
        d[key][0] += 1; d[key][1] += kd
    # the hold's and the ladder's states inside 'approach'
    if state == 'approach':
        sub = 'approach, T>=2 and t>=30 (hold state)' if T >= 2 and t >= 30 else 'approach, T<2 or t<30 (no hold)'
        for key in ((sub, 'all', k), (sub, 'all', '*')):
            d[key][0] += 1; d[key][1] += kd
    if state == 'contact':
        sub = 'contact, T<2' if T < 2 else 'contact, T>=2'
        for key in ((sub, 'all', k), (sub, 'all', '*'), (sub, phase(t), '*'), (sub, phase(t), k)):
            d[key][0] += 1; d[key][1] += kd
        q = int(r['qCov'])
        sub = 'contact, qCov=%s' % (q if q < 3 else '3+')
        for key in ((sub, 'all', '*'), (sub, phase(t), '*')):
            d[key][0] += 1; d[key][1] += kd

n = len(games)
rng = random.Random(1)
idx = [[rng.randrange(n) for _ in range(n)] for _ in range(2000)]


def boot(vals):
    m = sum(vals) / n
    bs = sorted(sum(vals[i] for i in ix) / n for ix in idx)
    return m, bs[49], bs[1949]


keys = set()
for d in per: keys.update(d.keys())
print('== %s: %d games' % (label, n))
print('%-42s %-8s %-36s %9s %22s %8s' % ('state', 'phase', 'command class', 'turns/g', 'kd/g (95 % boot)', 'kd/turn'))
order = sorted(keys, key=lambda k: (k[0], k[1], -sum(d[k][1] for d in per if k in d)))
for k in order:
    turns = [d[k][0] if k in d else 0 for d in per]
    kds = [d[k][1] if k in d else 0 for d in per]
    if sum(turns) < n * 0.05 and k[2] != '*': continue
    m, lo, hi = boot(kds)
    tt = sum(turns)
    print('%-42s %-8s %-36s %9.2f %7.2f (%5.2f..%5.2f) %8.3f' % (k[0], k[1], k[2], tt / n, m, lo, hi, sum(kds) / max(1, tt)))
