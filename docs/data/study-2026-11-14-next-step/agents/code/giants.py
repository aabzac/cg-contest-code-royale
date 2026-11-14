"""Enemy giants, wave size and the defence walks against opponent rating, v16's 270 Gold games.
Usage: giants.py <probe dir> <manifest> [<manifest> ...]"""
import csv, sys, json, collections, statistics as st, math
P = sys.argv[1]
res, rating = {}, {}
for m in sys.argv[2:]:
    for g in json.load(open(m))['games']:
        gid = str(g['gameId'])
        seat = g['seat']
        res[gid] = 1 if g['ranks'][seat] == 0 else 0
        rating[gid] = g['opponent']['ratingAtFetch']
print('games in manifests', len(res), 'wins', sum(res.values()))

giants = collections.defaultdict(int)
for r in csv.DictReader(open(P + '/waves.csv')):
    if r['us'] == '0' and r['type'] == 'G':
        giants[r['gid']] += 1
gg = set(giants)
gids = [g for g in res]
print('games with enemy giant releases', len(gg & set(gids)))


def summ(sel, name):
    w = [res[g] for g in sel]
    rt = [rating[g] for g in sel]
    print(f'  {name}: n={len(sel)} win {sum(w)/len(sel):.3f}, opponent rating mean {st.mean(rt):.2f}, median {st.median(rt):.2f}')


summ([g for g in gids if g in gg], 'enemy giants')
summ([g for g in gids if g not in gg], 'no giants')
# rating-matched: logistic expectation per game from the non-giant games
# bucket by opponent rating
bins = [(0, 18), (18, 20), (20, 22), (22, 30)]
for lo, hi in bins:
    a = [g for g in gids if g in gg and lo <= rating[g] < hi]
    b = [g for g in gids if g not in gg and lo <= rating[g] < hi]
    fa = sum(res[g] for g in a) / len(a) if a else float('nan')
    fb = sum(res[g] for g in b) / len(b) if b else float('nan')
    print(f'  rating {lo}-{hi}: giants n={len(a)} win {fa:.2f}; no giants n={len(b)} win {fb:.2f}')
# expected wins of the giant games at the non-giant win rate of their rating bin
exp = 0
for g in gids:
    if g not in gg: continue
    lo, hi = next(b for b in bins if b[0] <= rating[g] < b[1])
    b = [x for x in gids if x not in gg and lo <= rating[x] < hi]
    exp += sum(res[x] for x in b) / len(b)
print(f'  giant games: wins {sum(res[g] for g in gids if g in gg)}, expected at the no-giant rate of the same rating bin {exp:.1f}')

# damage per our release by barracks count
dmg = collections.defaultdict(list)
for r in csv.DictReader(open(P + '/waves.csv')):
    if r['us'] == '1':
        dmg[r['barracks']].append(int(r['damage']))
for k, v in sorted(dmg.items()):
    print(f'our releases from {k} barracks: n={len(v)}, damage to the enemy queen in the window {st.mean(v):.2f}')
