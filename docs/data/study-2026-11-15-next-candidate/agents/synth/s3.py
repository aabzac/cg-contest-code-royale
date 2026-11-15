import csv, math
from collections import defaultdict

SCAN = 'C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/scan/'


def load(path, keep):
    d = defaultdict(dict)
    with open(path, newline='') as f:
        for r in csv.DictReader(f):
            if r['bot'] in keep:
                d[r['bot']][(r['gid'], r['seat'])] = r
    return d


def f(r, k):
    try:
        return float(r[k])
    except Exception:
        return float('nan')


def kd049(r):
    return f(r, 'kd0') + f(r, 'kd25')


def kd099(r):
    return kd049(r) + f(r, 'kd50') + f(r, 'kd75')


def ms(xs):
    n = len(xs)
    m = sum(xs) / n
    v = sum((x - m) ** 2 for x in xs) / (n - 1)
    return '%+.2f +- %.2f' % (m, 1.96 * math.sqrt(v / n))


arms = ['v16', 'v16?WAVE_TOWER_HP=600', 'v16?WAVE_TOWER_HP=500', 'v16?WAVE_TOWER_HP=400', 'v16?WAVE_TOWER_HP=300']
a = load(SCAN + 'proxy-dev-v16.csv', set(arms))
b = load(SCAN + 'proxy-dev.csv', {'v17'})
keys = sorted(a['v16'])
c16, c17 = a['v16'], b['v17']


def fc(r):
    try:
        return int(r['firstContact'])
    except Exception:
        return -1


def policy(name, pick):
    d49, d99, comp, changed = [], [], [], 0
    for k in keys:
        arm = pick(fc(c16[k]))
        A = a[arm][k] if arm else c16[k]
        e = kd049(A) - kd049(c16[k])
        d49.append(e)
        d99.append(kd099(A) - kd099(c16[k]))
        comp.append(max(kd049(c17[k]) + e, 0) - kd049(c17[k]))
        if arm and (e != 0 or kd099(A) != kd099(c16[k])):
            changed += 1
    print('%-58s 0-49 %s | 0-99 %s | onto v17 (additive, floored) %s | applied in %.0f%%' % (
        name, ms(d49), ms(d99), ms(comp), 100 * sum(1 for k in keys if pick(fc(c16[k]))) / len(keys)))


C5, C4, C3, C6 = 'v16?WAVE_TOWER_HP=500', 'v16?WAVE_TOWER_HP=400', 'v16?WAVE_TOWER_HP=300', 'v16?WAVE_TOWER_HP=600'
policy('static cap 500', lambda t: C5)
policy('static cap 400', lambda t: C4)
policy('cap 500 only where contact <= 27', lambda t: C5 if 0 <= t <= 27 else None)
policy('cap 400 only where contact <= 27', lambda t: C4 if 0 <= t <= 27 else None)
policy('cap 400 where contact <= 24, 500 at 25-27, none later', lambda t: C4 if 0 <= t <= 24 else (C5 if t <= 27 and t >= 0 else None))
policy('cap 300 <22, 400 at 22-24, 500 at 25-27, none later', lambda t: C3 if 0 <= t < 22 else (C4 if 22 <= t <= 24 else (C5 if 25 <= t <= 27 else None)))
policy('cap 400 where contact <= 24, 600 at 25-27, none later', lambda t: C4 if 0 <= t <= 24 else (C6 if 25 <= t <= 27 else None))
# a one-turn misprediction of the band edges (oracle too optimistic): shift edges by one turn each way
policy('same as line 5 but edges one turn early (23 / 26)', lambda t: C4 if 0 <= t <= 23 else (C5 if 24 <= t <= 26 else None))
policy('same as line 5 but edges one turn late (25 / 28)', lambda t: C4 if 0 <= t <= 25 else (C5 if 26 <= t <= 28 else None))
n = len(keys)
print('share of scripts by control contact turn: <22 %.0f%%, 22-24 %.0f%%, 25-27 %.0f%%, 28+ %.0f%%, none %.0f%%' % (
    100 * sum(0 <= fc(c16[k]) < 22 for k in keys) / n, 100 * sum(22 <= fc(c16[k]) <= 24 for k in keys) / n,
    100 * sum(25 <= fc(c16[k]) <= 27 for k in keys) / n, 100 * sum(fc(c16[k]) >= 28 for k in keys) / n, 100 * sum(fc(c16[k]) < 0 for k in keys) / n))
