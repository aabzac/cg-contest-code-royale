"""Why one tower or two stand when the first wave arrives at the same turn: our own timeline before the contact, for the games
whose first contact falls on turns 24-27 (and all), T=1 against T=2 at the contact; v16 and v17 pooled (their play before the
first contact is the same rule set). From turns.csv (us=1): the turn of the first barracks command on the touched site, the first
tower, mines and income when the first tower is built, the top-ups of the first tower before the contact, the turn she first
walks to a free site for the second tower and its distance then, the enemy's first release turn and distance (waves.csv us=0).
Usage: python -B -I timeline.py <probe dir> [<probe dir> ...]"""
import csv, sys, collections


def ms(v):
    v = [x for x in v if x is not None]
    n = len(v)
    if n == 0: return '-'
    m = sum(v) / n
    sd = (sum((x - m) ** 2 for x in v) / max(1, n - 1)) ** 0.5
    return '%.2f +- %.2f' % (m, sd / n ** 0.5)


G = []
for P in sys.argv[1:]:
    rows = collections.defaultdict(list)
    for r in csv.DictReader(open(P + '/turns.csv')):
        if r['us'] == '1' and int(r['t']) < 60: rows[r['gid']].append(r)
    rel = {}
    for r in csv.DictReader(open(P + '/waves.csv')):
        if r['us'] == '0' and r['type'] == 'K' and r['gid'] not in rel: rel[r['gid']] = (int(r['t']), float(r['dist']))
    for g, rs in rows.items():
        rs.sort(key=lambda r: int(r['t']))
        fc = next((r for r in rs if int(r['k250']) > 0), None)
        if fc is None or int(fc['T']) not in (1, 2): continue
        tfc = int(fc['t'])
        d = {'T': int(fc['T']), 'tfc': tfc, 'rel': rel.get(g, (None, None))[0], 'reld': rel.get(g, (None, None))[1]}
        t1 = next((int(r['t']) for r in rs if int(r['T']) >= 1), None)
        d['t1'] = t1
        r1 = next((r for r in rs if int(r['T']) >= 1), None)
        d['m1'] = int(r1['M']) if r1 else None
        d['inc1'] = int(r1['income']) if r1 else None
        d['bar'] = next((int(r['t']) for r in rs if int(r['B']) >= 1), None)
        d['topups'] = sum(1 for r in rs if int(r['t']) < tfc and r['cmd'] == 'B' and r['what'] == 'TOWER' and r['targetKind'] == 'T' and r['site'] == r['touch'])
        d['mineturns'] = sum(1 for r in rs if int(r['t']) < tfc and r['cmd'] == 'B' and r['what'] == 'MINE')
        w = next((r for r in rs if t1 is not None and int(r['t']) >= t1 and r['cmd'] == 'B' and r['what'] == 'TOWER' and r['targetKind'] == 'F' and int(r['T']) >= 1), None)
        d['walk2'] = int(w['t']) if w else None
        d['walk2dist'] = float(w['targetDist']) if w else None
        d['walk2hp'] = int(w['nearTHp']) if w else None
        t2 = next((int(r['t']) for r in rs if int(r['T']) >= 2), None)
        d['t2'] = t2
        G.append(d)

for band, lo, hi in (('first contact on turns 24-27', 24, 27), ('first contact on turns 20-23', 20, 23), ('all first contacts', 0, 99)):
    print('== ' + band)
    for T in (1, 2):
        v = [d for d in G if d['T'] == T and lo <= d['tfc'] <= hi]
        if len(v) < 5: print('  T=%d: %d games' % (T, len(v))); continue
        print('  T=%d at the contact: %d games; contact turn %s; enemy first release turn %s from %s' % (T, len(v), ms([d['tfc'] for d in v]), ms([d['rel'] for d in v]), ms([d['reld'] for d in v])))
        print('      first barracks stands at turn %s; first tower at %s with %s mines and income %s; mine commands before the contact %s' % (
            ms([d['bar'] for d in v]), ms([d['t1'] for d in v]), ms([d['m1'] for d in v]), ms([d['inc1'] for d in v]), ms([d['mineturns'] for d in v])))
        print('      top-ups of own towers before the contact %s; first walk/build command for the second tower at turn %s (first tower HP then %s, site %s away); second tower stands at %s' % (
            ms([d['topups'] for d in v]), ms([d['walk2'] for d in v]), ms([d['walk2hp'] for d in v]), ms([d['walk2dist'] for d in v]), ms([d['t2'] for d in v])))
