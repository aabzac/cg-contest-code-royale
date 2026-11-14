# Build one record per (game) for v15+v16 Gold probes: our first knight barracks, releases, HP exchanges, result, rating.
import csv, json, os, pickle, math
REPO = "C:/Disk_D/Programming/CG/cg-contest-code-royale/.claude/worktrees/bot-strategy-next-step-043939/docs/data/"
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/gold-v16-2026-11-14/"
SETS = {
    'v16': (MAIN + "probe/", ["arena-6881398-games-2026-11-14.json", "arena-6881967-games-2026-11-14.json", "arena-6882053-games-2026-11-14.json"]),
    'v15': (MAIN + "probe-v15/", ["arena-6871160-games-2026-11-11.json", "arena-6871202-games-2026-11-11.json", "arena-6873629-games-2026-11-11.json"]),
}
W, H = 1920, 1000
DIAG = math.hypot(W, H)
HERE = os.path.dirname(os.path.abspath(__file__))

def build():
    recs = []
    for ver, (pdir, mans) in SETS.items():
        meta = {}
        for k, mf in enumerate(mans):
            m = json.load(open(REPO + mf))
            for g in m['games']:
                s = g['seat']; sc = g.get('scores')
                if sc is None or min(sc) < 0: continue
                won = 0.5 if sc[0] == sc[1] else (1.0 if g['ranks'][s] == 0 else 0.0)
                meta[g['gameId']] = dict(ver=ver, upload=k + 1, seat=s, won=won, rating=g['opponent']['ratingAtFetch'], opp=g['opponent']['pseudo'], seed=g['seed'])
        ev = {}
        for r in csv.DictReader(open(pdir + "events.csv")):
            gid = int(r['gid'])
            if gid not in meta: continue
            ev.setdefault(gid, []).append(r)
        wv = {}
        for r in csv.DictReader(open(pdir + "waves.csv")):
            gid = int(r['gid'])
            if gid not in meta: continue
            wv.setdefault(gid, []).append(r)
        tu = {}
        for r in csv.DictReader(open(pdir + "turns.csv")):
            gid = int(r['gid'])
            if gid not in meta: continue
            d = tu.setdefault(gid, {'us': {}, 'op': {}})
            side = 'us' if r['us'] == '1' else 'op'
            d[side][int(r['t'])] = (int(r['hp']), int(r['hpAfter']), int(r['kd']), int(r['td']), int(r['income']), float(r['qx']), float(r['qy']), int(r['T']), int(r['M']), int(r['B']))
        for gid, mt in meta.items():
            if gid not in tu or gid not in ev: continue
            rec = dict(gid=gid, **mt)
            for side, u in (('us', '1'), ('op', '0')):
                bk = [e for e in ev[gid] if e['us'] == u and e['event'] == 'built' and e['kind'] == 'BARRACKS-K']
                rec[side + '_bk'] = (int(bk[0]['t']), float(bk[0]['fwd']), float(bk[0]['homeDist']), float(bk[0]['x']), float(bk[0]['y']), int(bk[0]['site'])) if bk else None
                rec[side + '_nbk'] = len(bk)
                mines = [e for e in ev[gid] if e['us'] == u and e['event'] == 'built' and e['kind'] == 'MINE']
                rec[side + '_mines3'] = [(int(e['t']), float(e['fwd']), float(e['homeDist'])) for e in mines[:3]]
                tw = [e for e in ev[gid] if e['us'] == u and e['event'] == 'built' and e['kind'] == 'TOWER']
                rec[side + '_towers'] = [(int(e['t']), float(e['fwd']), float(e['homeDist'])) for e in tw[:4]]
                ks = [w for w in wv.get(gid, []) if w['us'] == u and w['type'] == 'K']
                rec[side + '_rel'] = [(int(w['t']), float(w['dist']), float(w['fwd']), int(w['damage']), int(w['enemyTowers']), int(w['barracks'])) for w in ks]
                tt = tu[gid][side]
                rec[side + '_turns'] = tt
            recs.append(rec)
    return recs

if __name__ == "__main__":
    recs = build()
    pickle.dump(recs, open(os.path.join(HERE, "recs.pkl"), "wb"))
    print("records", len(recs), {v: sum(1 for r in recs if r['ver'] == v) for v in SETS})
