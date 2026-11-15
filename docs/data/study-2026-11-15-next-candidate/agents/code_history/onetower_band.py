"""T=1 against T=2 at the first contact within the same contact-turn band (the opponent's timing held roughly fixed):
HP to knights on turns 0-49 and the share won, v17 and v16 pooled and apart.
Usage: python -B -I onetower_band.py <label> <probe dir> <manifest>... [-- <label> <probe dir> <manifest>...]"""
import csv, sys, json, math, collections

args = sys.argv[1:]
sets = []
cur = []
for a in args:
    if a == '--': sets.append(cur); cur = []
    else: cur.append(a)
sets.append(cur)
allrows = []
for s in sets:
    label, P, mfs = s[0], s[1], s[2:]
    res = {}
    for mf in mfs:
        d = json.load(open(mf, encoding='utf-8'))
        for g in d['games']:
            r = g.get('ranks')
            if r: res[str(g['gameId'])] = 1 if r[g['seat']] == 0 else 0
    first = {}; kd49 = collections.Counter()
    for r in csv.DictReader(open(P + '/turns.csv')):
        if r['us'] != '1': continue
        g = r['gid']
        if int(r['t']) < 50: kd49[g] += int(r['kd'])
        if g not in first and int(r['k250']) > 0: first[g] = (int(r['T']), int(r['t']))
    for g, (T, t) in first.items():
        if g in res and T in (1, 2): allrows.append((label, T, t, kd49[g], res[g]))


def show(rows, name):
    for band, lo, hi in (('contact turn 20-23', 20, 23), ('contact turn 24-27', 24, 27), ('contact turn 22-27', 22, 27), ('contact turn 28+', 28, 99)):
        out = []
        for T in (1, 2):
            v = [r for r in rows if r[1] == T and lo <= r[2] <= hi]
            n = len(v)
            if n < 5: out.append('T=%d: %d games' % (T, n)); continue
            m = sum(r[3] for r in v) / n
            sd = (sum((r[3] - m) ** 2 for r in v) / (n - 1)) ** 0.5
            p = sum(r[4] for r in v) / n
            out.append('T=%d: %3d games, kd0-49 %.2f +- %.2f, won %.1f %% (SE %.1f)' % (T, n, m, sd / n ** 0.5, 100 * p, 100 * math.sqrt(p * (1 - p) / n)))
        print('  %-20s %s | %s' % (band, out[0], out[1]))


for label in sorted(set(r[0] for r in allrows)):
    print('== ' + label); show([r for r in allrows if r[0] == label], label)
print('== pooled'); show(allrows, 'pooled')
