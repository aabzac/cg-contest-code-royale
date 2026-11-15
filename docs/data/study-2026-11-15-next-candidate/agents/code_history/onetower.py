"""The first wave met with one own tower (T=1 on the first contact turn) against two, in the probe's turns.csv:
HP to knights on turns 0-49 by the command class and by the towers standing on the turn, the turns from the first contact
to the second tower, the HP lost before and after it stands, the first tower's HP and the target's distance at the contact.
Usage: python -B -I onetower.py <probe dir> [label]. SE over games; bootstrap (2000, seed 1) for the per-game means of all games."""
import csv, sys, collections, random

P = sys.argv[1]
label = sys.argv[2] if len(sys.argv) > 2 else P


def cls(r):
    c, what, site, touch, gk = r['cmd'], r['what'], r['site'], r['touch'], r['targetKind']
    if c == 'M': return 'MOVE'
    if c == 'W': return 'WAIT'
    if what == 'TOWER':
        if gk == 'F': return 'new tower on the touched free site' if site == touch else 'walk to a free site for a tower'
        if gk == 'T': return 'top-up of the touched own tower' if site == touch else 'walk to an own tower'
    if what == 'MINE': return 'mine (touched or walk)'
    if what.startswith('BARRACKS'): return 'barracks (touched or walk)'
    return 'other'


rows = collections.defaultdict(list)
for r in csv.DictReader(open(P + '/turns.csv')):
    if r['us'] != '1': continue
    if int(r['t']) < 50: rows[r['gid']].append(r)
groups = collections.defaultdict(list)
for g, rs in rows.items():
    rs.sort(key=lambda r: int(r['t']))
    fc = next((r for r in rs if int(r['k250']) > 0), None)
    if fc is None: continue
    T0 = int(fc['T'])
    key = 'T=1 at the first contact' if T0 == 1 else 'T=2 at the first contact' if T0 == 2 else None
    if key is None: continue
    tfc = int(fc['t'])
    t2 = next((int(r['t']) for r in rs if int(r['t']) >= tfc and int(r['T']) >= 2), None)
    d = {'kd49': 0, 'before2': 0, 'after2': 0, 'cls': collections.Counter(), 'clsT': collections.Counter(), 'tfc': tfc,
         'wait2': (t2 - tfc) if t2 is not None else None, 'thp': int(fc['nearTHp']), 'k250': int(fc['k250']), 'k500': int(fc['k500']),
         'fccls': cls(fc), 'tdist': float(fc['targetDist']), 'hp50': None, 'contact': 0}
    for r in rs:
        kd = int(r['kd']); t = int(r['t'])
        d['kd49'] += kd
        if int(r['k250']) > 0:
            d['contact'] += 1
            d['cls'][cls(r)] += kd
            d['clsT'][(cls(r), 'T<2' if int(r['T']) < 2 else 'T>=2')] += 1
        if t >= tfc:
            if t2 is None or t < t2: d['before2'] += kd
            else: d['after2'] += kd
    groups[key].append(d)


def ms(v):
    n = len(v); m = sum(v) / n
    sd = (sum((x - m) ** 2 for x in v) / max(1, n - 1)) ** 0.5
    return '%.2f +- %.2f' % (m, sd / n ** 0.5)


print('== %s' % label)
for key in sorted(groups):
    G = groups[key]; n = len(G)
    print('%s: %d games' % (key, n))
    print('  HP to knights on turns 0-49: %s; contact turns before turn 50: %s' % (ms([d['kd49'] for d in G]), ms([d['contact'] for d in G])))
    print('  first contact turn: %s; the first (nearest) tower HP then: %s; knights within 250 / 500 then: %s / %s' % (
        ms([d['tfc'] for d in G]), ms([d['thp'] for d in G]), ms([d['k250'] for d in G]), ms([d['k500'] for d in G])))
    w = [d['wait2'] for d in G if d['wait2'] is not None]
    print('  turns from the first contact to two towers standing: %s (in %d games; never before turn 50 in %d)' % (ms(w) if w else '-', len(w), n - len(w)))
    print('  HP lost from the first contact until two towers stand: %s; after: %s' % (ms([d['before2'] for d in G]), ms([d['after2'] for d in G])))
    c = collections.Counter(d['fccls'] for d in G)
    print('  command on the first contact turn: %s' % ', '.join('%s %d' % kv for kv in c.most_common()))
    tot = collections.Counter()
    for d in G: tot.update(d['cls'])
    print('  HP per game on contact turns before 50, by command: %s' % ', '.join('%s %.2f' % (k, v / n) for k, v in tot.most_common()))
    tt = collections.Counter()
    for d in G: tt.update(d['clsT'])
    print('  contact turns per game, by command and towers: %s' % ', '.join('%s/%s %.2f' % (k[0], k[1], v / n) for k, v in tt.most_common(8)))
    wd = [d['tdist'] for d in G if d['fccls'] == 'walk to a free site for a tower']
    if wd: print('  the site walked to on the first contact turn: %s away (%d games)' % (ms(wd), len(wd)))
