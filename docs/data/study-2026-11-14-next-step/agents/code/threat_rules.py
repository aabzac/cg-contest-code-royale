"""Knight damage to our queen by the rule category of her command, on turns with an enemy knight within 250 (k250>0)
and on all turns. Usage: threat_rules.py <probe dir>"""
import csv, sys, collections
P = sys.argv[1]
cat_turns = collections.Counter(); cat_kd = collections.Counter()
all_turns = collections.Counter(); all_kd = collections.Counter()
games = set()


def cat(r):
    c, what, site, touch, tk, gk = r['cmd'], r['what'], r['site'], r['touch'], r['touchKind'], r['targetKind']
    if c == 'M': return 'MOVE (kite / overlap spot / home)'
    if what == 'TOWER':
        if gk == 'F': return 'tower on free site, touched' if site == touch else 'walk to free site for a tower'
        if gk == 'T': return 'top-up of touched own tower' if site == touch else 'walk to own tower (flight/hold/idle)'
    if what == 'MINE':
        return 'mine at touched site' if site == touch else 'walk to mine site'
    if what.startswith('BARRACKS'):
        return 'barracks at touched site' if site == touch else 'walk to barracks site'
    return 'other ' + c + ' ' + what


for r in csv.DictReader(open(P + '/turns.csv')):
    if r['us'] != '1': continue
    games.add(r['gid'])
    k = cat(r)
    kd = int(r['kd'])
    all_turns[k] += 1; all_kd[k] += kd
    if int(r['k250']) > 0:
        cat_turns[k] += 1; cat_kd[k] += kd
n = len(games)
print(f'games {n}')
print(f'{"category":42s} {"threat turns/g":>14s} {"kd/g":>6s} {"kd/turn":>7s} | {"all turns/g":>11s} {"kd/g":>6s}')
for k in sorted(all_turns, key=lambda k: -all_kd[k]):
    t, d = cat_turns[k], cat_kd[k]
    print(f'{k:42s} {t/n:14.2f} {d/n:6.2f} {d/max(1,t):7.2f} | {all_turns[k]/n:11.2f} {all_kd[k]/n:6.2f}')
print(f'{"total":42s} {sum(cat_turns.values())/n:14.2f} {sum(cat_kd.values())/n:6.2f} | {sum(all_turns.values())/n:11.2f} {sum(all_kd.values())/n:6.2f}')
