import csv, json, math, random, glob
from collections import defaultdict

MAIN = 'C:/Disk_D/Programming/CG/cg-contest-code-royale/'
WT = MAIN + '.claude/worktrees/next-bot-strategy-candidate-f6620f/'
random.seed(3)


def ms(xs):
    n = len(xs)
    if not n:
        return (float('nan'), float('nan'), 0)
    m = sum(xs) / n
    v = sum((x - m) ** 2 for x in xs) / max(1, n - 1)
    return (m, math.sqrt(v / n), n)


def run(ver, manifests):
    res = {}
    for a in manifests:
        j = json.load(open(WT + 'docs/data/arena-%s-games-2026-11-14.json' % a, encoding='utf-8'))
        for g in j['games']:
            seat = g['seat']
            ranks = g.get('ranks')
            win = None
            if ranks:
                win = 1 if ranks[seat] == 0 and ranks[1 - seat] != 0 else (0 if ranks[seat] != 0 else 0.5)
            res[str(g['gameId'])] = (win, g['opponent'].get('ratingAtFetch'))
    games = defaultdict(list)
    with open(MAIN + 'replays/study/gold-v17-2026-11-14/probe-%s/turns.csv' % ver, newline='') as f:
        for r in csv.DictReader(f):
            if r['us'] != '1':
                continue
            games[r['gid']].append(r)
    one, two, none = [], [], []
    w1, w2 = [], []
    lead_stats = defaultdict(list)
    for gid, rows in games.items():
        rows.sort(key=lambda r: int(r['t']))
        kd = sum(float(r['kd']) for r in rows if int(r['t']) < 50)
        fc = None
        for r in rows:
            if int(r['t']) < 50 and int(r['k250']) > 0:
                fc = r
                break
        if fc is None:
            none.append(kd)
            continue
        T = int(fc['T'])
        # turn the second tower first stands
        t2 = None
        for r in rows:
            if int(r['T']) >= 2:
                t2 = int(r['t'])
                break
        if t2 is not None:
            lead = int(fc['t']) - t2
            b = 'lead>=3' if lead >= 3 else ('lead 1-2' if lead >= 1 else ('lead 0..-2' if lead >= -2 else 'late 3+'))
            lead_stats[b].append(kd)
        win = res.get(gid, (None, None))[0]
        if T <= 1:
            one.append(kd)
            if win is not None:
                w1.append(win)
        else:
            two.append(kd)
            if win is not None:
                w2.append(win)
    print(ver, 'games', len(games), 'one tower at first contact: n %d kd0-49 %.2f +- %.2f(SE)' % (len(one), ms(one)[0], ms(one)[1]),
          '| two+: n %d %.2f +- %.2f' % (len(two), ms(two)[0], ms(two)[1]), '| no contact', len(none))
    allk = one + two + none
    print('   all games kd 0-49 %.2f +- %.2f' % (ms(allk)[0], ms(allk)[1]))
    print('   won: one tower %.1f%% of %d ; two+ %.1f%% of %d' % (100 * sum(w1) / len(w1), len(w1), 100 * sum(w2) / len(w2), len(w2)))
    exc = (ms(one)[0] - ms(two)[0]) * len(one) / len(games)
    print('   excess HP a game = (%.2f - %.2f) x %d/%d = %.2f' % (ms(one)[0], ms(two)[0], len(one), len(games), exc))
    for b in ['lead>=3', 'lead 1-2', 'lead 0..-2', 'late 3+']:
        m = ms(lead_stats[b])
        print('   second tower %-11s n %3d kd0-49 %.2f +- %.2f' % (b, m[2], m[0], m[1]))


run('v17', ['6882833', '6882862', '6882887'])
run('v16', ['6881398', '6881967', '6882053'])
