# Upper-bound estimate of the replay proxy's script decay from the probe events:
# (a) first turn our knights destroy an opponent mine (their gold then depends on our knights),
# (b) first turn the opponent builds on a site in our half (fwd > 0.5 from their home), where a changed bot might stand first.
import csv, sys, collections
base = 'C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/gold-v16-2026-11-14/'
for name in ('probe', 'probe-v15'):
    ev = list(csv.DictReader(open(base + name + '/events.csv')))
    games = set((r['gid'], r['seat']) for r in ev if r['us'] == '1')
    firstMine = {}; firstHalf = {}; firstOurMineLost = {}
    for r in ev:
        g = r['gid']; t = int(r['t'])
        if r['us'] == '0' and r['event'] == 'lost' and r['kind'] == 'MINE' and r['cause'] == 'creep':
            firstMine[g] = min(firstMine.get(g, 999), t)
        if r['us'] == '0' and r['event'] == 'built' and float(r['fwd'] or 0) > 0.5:
            firstHalf[g] = min(firstHalf.get(g, 999), t)
        if r['us'] == '1' and r['event'] == 'lost' and r['kind'] == 'MINE' and r['cause'] in ('creep', 'queen'):
            firstOurMineLost[g] = min(firstOurMineLost.get(g, 999), t)
    gids = set(g for g, s in games)
    n = len(gids)
    print(name, 'games', n)
    for T in (30, 40, 50, 75, 100, 150):
        a = sum(1 for g in gids if firstMine.get(g, 999) < T)
        b = sum(1 for g in gids if firstHalf.get(g, 999) < T)
        ab = sum(1 for g in gids if min(firstMine.get(g, 999), firstHalf.get(g, 999)) < T)
        print(f'  by t{T}: opp mine destroyed by our knights {a/n:.1%}; opp builds in our half {b/n:.1%}; either {ab/n:.1%}')
