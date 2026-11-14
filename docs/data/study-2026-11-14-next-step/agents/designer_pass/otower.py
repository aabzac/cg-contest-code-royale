# When do opponents raise their first tower (v16+v15 Gold probes), and our first-release damage by enemy towers at release.
import csv, statistics as st
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/gold-v16-2026-11-14/"
for sub in ["probe/", "probe-v15/"]:
    ft = {}; ourft = {}; tw2 = {}
    for r in csv.DictReader(open(MAIN + sub + "events.csv")):
        if r['event'] == 'built' and r['kind'] == 'TOWER':
            g = int(r['gid'])
            d = ft if r['us'] == '0' else ourft
            if g not in d: d[g] = int(r['t'])
            elif r['us'] == '1' and g not in tw2: tw2[g] = int(r['t'])
    v = sorted(ft.values()); n = len(v)
    print(sub, "opp first tower turn: q10 %d q25 %d median %d q75 %d; share by t10 %.0f%% t12 %.0f%% t14 %.0f%% t16 %.0f%%" % (v[n//10], v[n//4], v[n//2], v[3*n//4], 100*sum(x<=10 for x in v)/n, 100*sum(x<=12 for x in v)/n, 100*sum(x<=14 for x in v)/n, 100*sum(x<=16 for x in v)/n))
    o = sorted(ourft.values()); m = len(o); t2 = sorted(tw2.values()); k = len(t2)
    print("   our first tower median %d, second tower median %d (q25 %d q75 %d)" % (o[m//2], t2[k//2], t2[k//4], t2[3*k//4]))
    w = {}
    for r in csv.DictReader(open(MAIN + sub + "waves.csv")):
        if r['type'] != 'K' or r['us'] != '1': continue
        g = int(r['gid'])
        if g not in w: w[g] = (int(r['enemyTowers']), float(r['damage']), float(r['dist']), int(r['t']))
    for et in (0, 1):
        sel = [x for x in w.values() if x[0] == et]
        if sel: print("   our first release with %d enemy towers: n %d dmg %.2f dist %.0f turn %.1f" % (et, len(sel), st.mean(x[1] for x in sel), st.mean(x[2] for x in sel), st.mean(x[3] for x in sel)))
