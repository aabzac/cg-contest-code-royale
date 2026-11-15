"""Our mines torn down by enemy knights (events.csv: us=1, lost, MINE, cause creep): how many, when, how near our queen, and
the gold they would still have given (min(site gold left, rate x turns to 250)); beside the mines lost to exhaustion.
Usage: python -B -I mines.py <probe dir> [label]. Bootstrap over games, 2000 resamples, seed 1."""
import csv, sys, collections, random

P = sys.argv[1]
label = sys.argv[2] if len(sys.argv) > 2 else P
games = set()
for r in csv.DictReader(open(P + '/turns.csv')):
    if r['us'] == '1' and r['t'] == '0': games.add(r['gid'])
games = sorted(games)
n = len(games)
gi = {g: i for i, g in enumerate(games)}
lost = [0] * n; gold = [0.0] * n; near = [0] * n; ex = [0] * n
turns = []; qd = []; rates = []; phases = collections.Counter(); cov = collections.Counter()
for r in csv.DictReader(open(P + '/events.csv')):
    if r['us'] != '1' or r['event'] != 'lost' or r['kind'] != 'MINE': continue
    i = gi.get(r['gid'])
    if i is None: continue
    if r['cause'] == 'exhausted': ex[i] += 1
    if r['cause'] != 'creep': continue
    t = int(r['t']); rate = int(r['rate']); g = int(r['gold']); d = float(r['ownQueenDist'])
    lost[i] += 1
    gold[i] += min(max(g, 0), rate * (250 - t))
    if d < 300: near[i] += 1
    turns.append(t); qd.append(d); rates.append(rate)
    phases['0-49' if t < 50 else '50-99' if t < 100 else '100-249'] += 1
    cov[r['covered']] += 1
rng = random.Random(1)
idx = [[rng.randrange(n) for _ in range(n)] for _ in range(2000)]


def boot(v):
    m = sum(v) / n
    bs = sorted(sum(v[i] for i in ix) / n for ix in idx)
    return '%.2f (%.2f..%.2f)' % (m, bs[49], bs[1949])


turns.sort(); qd.sort()
print('== %s: %d games' % (label, n))
print('our mines torn down by enemy knights per game:', boot(lost), '; games with at least one: %d' % sum(1 for x in lost if x))
print('  of them with our queen within 300 of the mine:', boot(near))
print('  gold they would still have given per game (min(site gold, rate x turns left)):', boot(gold))
print('  turn of the loss: median %d, quartiles %d..%d; by phase %s' % (turns[len(turns) // 2], turns[len(turns) // 4], turns[3 * len(turns) // 4], dict(phases)))
print('  our queen distance: median %.0f, quartiles %.0f..%.0f; mean rate %.2f; under own tower cover: %s' % (qd[len(qd) // 2], qd[len(qd) // 4], qd[3 * len(qd) // 4], sum(rates) / len(rates), dict(cov)))
print('our mines exhausted per game:', boot(ex))
