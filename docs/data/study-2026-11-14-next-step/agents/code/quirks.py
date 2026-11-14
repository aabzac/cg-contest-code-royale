"""Code-quirk measurements on v16's 270 Gold games (probe CSVs). Usage: quirks.py <probe dir>"""
import csv, sys, collections, statistics as st
P = sys.argv[1]
turns = collections.defaultdict(dict)   # gid -> {(us,t): row}
last_t = collections.defaultdict(int)
for r in csv.DictReader(open(P + '/turns.csv')):
    g = r['gid']; u = int(r['us']); t = int(r['t'])
    turns[g][(u, t)] = r
    last_t[g] = max(last_t[g], t)
games = sorted(turns)
print('games', len(games))


def I(r, k):
    return int(float(r[k]))


res = {}
for g in games:
    T = last_t[g]
    a, b = turns[g].get((1, T)), turns[g].get((0, T))
    ha, hb = I(a, 'hpAfter'), I(b, 'hpAfter')
    res[g] = 'W' if ha > hb else 'L' if ha < hb else 'D'
print('results (final hpAfter)', collections.Counter(res.values()))

# 1. TRAIN_SYNC banking
n2 = held = rich = 0
n1 = held1 = 0
for g in games:
    for (u, t), r in turns[g].items():
        if u != 1:
            continue
        B, gold = I(r, 'B'), I(r, 'gold')
        if B >= 2:
            n2 += 1
            if 80 <= gold < 160: held += 1
            if gold >= 160: rich += 1
        elif B == 1:
            n1 += 1
            if gold >= 80: held1 += 1
print(f'1. our turns with >=2 own barracks: {n2} ({n2/len(games):.1f}/game); gold 80-159 (sync holds): {held} ({held/n2:.1%}); gold>=160: {rich} ({rich/n2:.1%})')
print(f'   turns with 1 barracks: {n1}; gold>=80: {held1} ({held1/n1:.1%})')
endgold = collections.defaultdict(list)
for g in games:
    r = turns[g][(1, last_t[g])]
    endgold[res[g]].append(I(r, 'gold'))
for k, v in sorted(endgold.items()):
    print(f'   gold at the last turn, result {k}: n={len(v)} mean {st.mean(v):.0f}, >=80 in {sum(x >= 80 for x in v)}')

# 2. waves
rel = collections.defaultdict(list)
for r in csv.DictReader(open(P + '/waves.csv')):
    rel[(r['gid'], r['us'])].append(r)
ours = [w for (g, u), ws in rel.items() if u == '1' for w in ws]
opp = [w for (g, u), ws in rel.items() if u == '0' for w in ws]
print(f'2. releases: ours {len(ours)} ({len(ours)/len(games):.2f}/game), opponents {len(opp)} ({len(opp)/len(games):.2f}/game)')
print('   ours by (type, barracks started together):', dict(collections.Counter((w['type'], w['barracks']) for w in ours)))
print('   opponents by type:', dict(collections.Counter(w['type'] for w in opp)))
s1 = s1n = 0
for w in ours:
    g, t = w['gid'], int(w['t'])
    r = turns[g].get((1, t))
    if r and I(r, 'B') >= 2:
        s1n += 1
        if w['barracks'] == '1': s1 += 1
print(f'   our releases with >=2 barracks standing: {s1n}, of them from one barracks only: {s1}')
print(f'   damage to the enemy queen per release (within the probe window): ours {st.mean(int(w["damage"]) for w in ours):.2f}, opp {st.mean(int(w["damage"]) for w in opp):.2f}')

# 3. LATE_HOLD and DEAD_MINE
cnt = hp_lost = walk = 0
gw = set()
for g in games:
    for (u, t), r in turns[g].items():
        if u != 1 or t < 200: continue
        e = turns[g].get((0, t))
        if not e: continue
        if I(r, 'hp') > I(e, 'hp') and r['cmd'] == 'B' and r['what'] == 'MINE':
            cnt += 1
            hp_lost += I(r, 'hp') - I(r, 'hpAfter')
            if r['site'] != r['touch']:
                walk += 1; gw.add(g)
print(f'3. turns t>=200 with our HP lead and BUILD MINE: {cnt}; walking to it (site != touched): {walk} in {len(gw)} games; HP lost on all of them {hp_lost}')

# 4. barracks
ev = list(csv.DictReader(open(P + '/events.csv')))
bl = [e for e in ev if e['us'] == '1' and e['event'] == 'lost' and e['kind'] == 'BARRACKS-K' and e['cause'] == 'queen']
print(f'4. our knight barracks lost to the enemy queen: {len(bl)} in {len(set(e["gid"] for e in bl))} games; fwd mean {st.mean(float(e["fwd"]) for e in bl):.2f}; turn median {st.median(int(e["t"]) for e in bl)}')
print('   results of those games', dict(collections.Counter(res[g] for g in set(e['gid'] for e in bl))))
bb = collections.defaultdict(list)
for e in ev:
    if e['us'] == '1' and e['event'] == 'built' and e['kind'] == 'BARRACKS-K': bb[e['gid']].append(e)
print('   our knight barracks built per game:', dict(sorted(collections.Counter(len(v) for v in bb.values()).items())), 'games with none', len(games) - len(bb))
sec = [v[1] for v in bb.values() if len(v) >= 2]
print(f'   second barracks built: n={len(sec)}, fwd mean {st.mean(float(e["fwd"]) for e in sec):.3f}, fwd<0.35: {sum(float(e["fwd"]) < 0.35 for e in sec)}, turn median {st.median(int(e["t"]) for e in sec)}')
fst = [v[0] for v in bb.values()]
print(f'   first barracks: turn median {st.median(int(e["t"]) for e in fst)}, fwd mean {st.mean(float(e["fwd"]) for e in fst):.3f}')
ob = collections.defaultdict(list)
for e in ev:
    if e['us'] == '0' and e['event'] == 'built' and e['kind'].startswith('BARRACKS'): ob[e['gid']].append(e)
print(f'   opponents: barracks built per game {sum(len(v) for v in ob.values())/len(games):.2f}; first barracks turn median {st.median(int(v[0]["t"]) for v in ob.values())}, fwd mean {st.mean(float(v[0]["fwd"]) for v in ob.values()):.3f}')

# 5. mines
for u in ('1', '0'):
    mm = [int(e['maxMine']) for e in ev if e['us'] == u and e['event'] == 'built' and e['kind'] == 'MINE']
    hd = [float(e['homeDist']) for e in ev if e['us'] == u and e['event'] == 'built' and e['kind'] == 'MINE']
    print(f'5. us={u} mines built {len(mm)} ({len(mm)/len(games):.2f}/game), maxMine mean {st.mean(mm):.2f}, {dict(sorted(collections.Counter(mm).items()))}, homeDist mean {st.mean(hd):.0f}')
for u in (1, 0):
    up = sum(1 for g in games for (uu, t), r in turns[g].items() if uu == u and r['cmd'] == 'B' and r['what'] == 'MINE' and r['touchKind'] == 'M' and r['touch'] == r['site'])
    print(f'   us={u} mine upgrade turns: {up} ({up/len(games):.1f}/game)')

# 6. giants
tg = [e for e in ev if e['us'] == '1' and e['event'] == 'lost' and e['kind'] == 'TOWER' and e['cause'] == 'giant']
gg = set(g for g in games if any(I(r, 'eGiants') > 0 for (u, t), r in turns[g].items() if u == 1))
print(f'6. our towers lost (probe cause "giant" = not melt): {len(tg)} in {len(set(e["gid"] for e in tg))} games; games with enemy giants seen: {len(gg)}')
print('   results with enemy giants', dict(collections.Counter(res[g] for g in gg)), 'without', dict(collections.Counter(res[g] for g in games if g not in gg)))
tgg = [e for e in tg if e['gid'] in gg]
print(f'   of those tower losses, in games with enemy giants: {len(tgg)}')

# 7. defence rule walks
dw = dwl = 0
for g in games:
    for (u, t), r in turns[g].items():
        if u == 1 and I(r, 'k250') > 0 and r['cmd'] == 'B' and r['what'] == 'TOWER' and r['targetKind'] == 'F' and r['site'] != r['touch']:
            dw += 1; dwl += I(r, 'hp') - I(r, 'hpAfter')
print(f'7. threat turns walking to a free site for a tower (defence rule): {dw} ({dw/len(games):.2f}/game), HP lost on them {dwl} ({dwl/len(games):.2f}/game)')

# 8. pumping
for u in (1, 0):
    dead = sum(1 for g in games for (uu, t), r in turns[g].items() if uu == u and r['cmd'] == 'B' and r['what'] == 'TOWER' and r['touchKind'] == 'T' and r['touch'] == r['site'] and I(r, 'touchHp') >= 790)
    pump = sum(1 for g in games for (uu, t), r in turns[g].items() if uu == u and r['cmd'] == 'B' and r['what'] == 'TOWER' and r['touchKind'] == 'T' and r['touch'] == r['site'])
    print(f'8. us={u} tower top-ups {pump/len(games):.1f}/game, of them at >=790 HP {dead/len(games):.1f}/game')

# 9. length, commands
L = [last_t[g] + 1 for g in games]
print(f'9. mean game length {st.mean(L):.1f}, games reaching 250 turns: {sum(x >= 250 for x in L)}')
print('   our command mix', dict(collections.Counter(r['cmd'] for g in games for (u, t), r in turns[g].items() if u == 1)))
print('   opp command mix', dict(collections.Counter(r['cmd'] for g in games for (u, t), r in turns[g].items() if u == 0)))
