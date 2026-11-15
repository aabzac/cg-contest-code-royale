import csv, random, math, sys
from collections import defaultdict

SCAN = 'C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/scan/'
random.seed(7)


def load(path, keep=None):
    d = defaultdict(dict)
    with open(path, newline='') as f:
        for r in csv.DictReader(f):
            if keep and r['bot'] not in keep:
                continue
            d[r['bot']][(r['gid'], r['seat'])] = r
    return d


def fl(r, k):
    try:
        return float(r[k])
    except Exception:
        return float('nan')


def kd049(r):
    return fl(r, 'kd0') + fl(r, 'kd25')


def kd5099(r):
    return fl(r, 'kd50') + fl(r, 'kd75')


def ms(xs):
    n = len(xs)
    if n == 0:
        return (float('nan'), float('nan'), 0)
    m = sum(xs) / n
    v = sum((x - m) ** 2 for x in xs) / max(1, n - 1)
    return (m, 1.96 * math.sqrt(v / n), n)


def boot(xs, B=2000):
    n = len(xs)
    ms_ = []
    for _ in range(B):
        s = 0.0
        for _ in range(n):
            s += xs[random.randrange(n)]
        ms_.append(s / n)
    ms_.sort()
    return ms_[int(0.025 * B)], ms_[int(0.975 * B)]


def fmt(t):
    return '%+.2f +- %.2f (n %d)' % t


a = load(SCAN + 'proxy-dev-v16.csv')
b = load(SCAN + 'proxy-dev.csv', keep={'v17', 'current?TOWER_HP=500', 'current?TOWER_HP=600', 'current?INCOME_TARGET=2', 'current?KITE_SIM_TOP=24'})
keys = sorted(a['v16'].keys())
print('scripts', len(keys))
c16 = a['v16']
c17 = b['v17']


def div50(r):
    try:
        d = int(r['diverge'])
    except Exception:
        return False
    return 0 <= d < 50


def tac(r):
    try:
        return int(r['towersAtContact'])
    except Exception:
        return -1


def fc(r):
    try:
        return int(r['firstContact'])
    except Exception:
        return -1

print('control v16 kd0-49', fmt(ms([kd049(c16[k]) for k in keys])), ' v17', fmt(ms([kd049(c17[k]) for k in keys])))
print('v17 less v16 0-49', fmt(ms([kd049(c17[k]) - kd049(c16[k]) for k in keys])))

for arm in ['v16?WAVE_TOWER_HP=600', 'v16?WAVE_TOWER_HP=500', 'v16?WAVE_TOWER_HP=400', 'v16?WAVE_TOWER_HP=300', 'v16?WAVE_TOWERS=2', 'v16?INCOME_TARGET=2', 'v16?INCOME_TARGET=2;WAVE_TOWER_HP=500']:
    A = a[arm]
    d = [kd049(A[k]) - kd049(c16[k]) for k in keys]
    d2 = [kd5099(A[k]) - kd5099(c16[k]) for k in keys]
    lo, hi = boot(d)
    print('\n==', arm)
    print(' all 0-49', fmt(ms(d)), 'boot %.2f..%.2f' % (lo, hi), '| 50-99', fmt(ms(d2)), '| div50 %.1f%%' % (100 * sum(div50(A[k]) for k in keys) / len(keys)))
    one = [k for k in keys if 0 <= tac(c16[k]) <= 1 and 0 <= fc(c16[k]) < 50]
    two = [k for k in keys if tac(c16[k]) >= 2 and 0 <= fc(c16[k]) < 50]
    print(' control one tower at contact:', fmt(ms([kd049(A[k]) - kd049(c16[k]) for k in one])), ' 50-99', fmt(ms([kd5099(A[k]) - kd5099(c16[k]) for k in one])))
    print(' control two+ towers at contact:', fmt(ms([kd049(A[k]) - kd049(c16[k]) for k in two])), ' 50-99', fmt(ms([kd5099(A[k]) - kd5099(c16[k]) for k in two])))
    conv = [k for k in one if tac(A[k]) >= 2]
    notc = [k for k in one if tac(A[k]) <= 1]
    print(' converted one->two: %d (%.1f%% of scripts)' % (len(conv), 100 * len(conv) / len(keys)), fmt(ms([kd049(A[k]) - kd049(c16[k]) for k in conv])), '| not converted', fmt(ms([kd049(A[k]) - kd049(c16[k]) for k in notc])))
    und = [k for k in keys if not div50(A[k]) and not div50(c16[k])]
    print(' undiverged both', fmt(ms([kd049(A[k]) - kd049(c16[k]) for k in und])))
    # by v17 class: scripts where v17 still meets the wave with one tower
    one17 = [k for k in keys if 0 <= tac(c17[k]) <= 1 and 0 <= fc(c17[k]) < 50]
    print(' scripts where v17 meets the wave with one tower (%d): v16-base arm effect' % len(one17), fmt(ms([kd049(A[k]) - kd049(c16[k]) for k in one17])), '; v17 already saved there', fmt(ms([kd049(c17[k]) - kd049(c16[k]) for k in one17])))
    # compositions for the v17 base
    prop = []
    add = []
    for k in keys:
        base16 = kd049(c16[k]); base17 = kd049(c17[k]); eff = kd049(A[k]) - base16
        if base16 > 0:
            prop.append(eff * base17 / base16 if eff < 0 else eff)
        else:
            prop.append(eff)
        add.append(max(base17 + eff, 0) - base17)
    print(' composition onto v17: proportional', fmt(ms(prop)), '| additive floored', fmt(ms(add)))
    # contact bands
    for lo_, hi_ in [(0, 21), (22, 24), (25, 27), (28, 31), (32, 49)]:
        ks = [k for k in keys if lo_ <= fc(c16[k]) <= hi_]
        print('  contact %d-%d' % (lo_, hi_), fmt(ms([kd049(A[k]) - kd049(c16[k]) for k in ks])), ' 50-99', fmt(ms([kd5099(A[k]) - kd5099(c16[k]) for k in ks])))

print('\n== v17 base arms')
for arm in ['current?TOWER_HP=600', 'current?TOWER_HP=500', 'current?INCOME_TARGET=2', 'current?KITE_SIM_TOP=24']:
    A = b[arm]
    one = [k for k in keys if 0 <= tac(c17[k]) <= 1 and 0 <= fc(c17[k]) < 50]
    two = [k for k in keys if tac(c17[k]) >= 2 and 0 <= fc(c17[k]) < 50]
    print(arm, 'all 0-49', fmt(ms([kd049(A[k]) - kd049(c17[k]) for k in keys])), '50-99', fmt(ms([kd5099(A[k]) - kd5099(c17[k]) for k in keys])))
    print('   one tower:', fmt(ms([kd049(A[k]) - kd049(c17[k]) for k in one])), '50-99', fmt(ms([kd5099(A[k]) - kd5099(c17[k]) for k in one])))
    print('   two+     :', fmt(ms([kd049(A[k]) - kd049(c17[k]) for k in two])), '50-99', fmt(ms([kd5099(A[k]) - kd5099(c17[k]) for k in two])))
    und = [k for k in keys if not div50(A[k]) and not div50(c17[k])]
    print('   undiverged both', fmt(ms([kd049(A[k]) - kd049(c17[k]) for k in und])), ' diverged', fmt(ms([kd049(A[k]) - kd049(c17[k]) for k in keys if k not in set(und)])))

# v17 headroom on dev scripts
one17 = [k for k in keys if 0 <= tac(c17[k]) <= 1 and 0 <= fc(c17[k]) < 50]
two17 = [k for k in keys if tac(c17[k]) >= 2 and 0 <= fc(c17[k]) < 50]
print('\nv17 on dev scripts: one tower', fmt(ms([kd049(c17[k]) for k in one17])), ' two+', fmt(ms([kd049(c17[k]) for k in two17])), ' share one %.1f%%' % (100 * len(one17) / len(keys)))
