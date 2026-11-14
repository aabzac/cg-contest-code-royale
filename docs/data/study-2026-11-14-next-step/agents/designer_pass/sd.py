# SD of our first-release damage and of HP dealt/taken before t50 per game (v16 probe), for the arena transfer test's power.
import csv, statistics as st
P = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/gold-v16-2026-11-14/probe/"
w = {}
for r in csv.DictReader(open(P + "waves.csv")):
    if r['type'] == 'K' and r['us'] == '1':
        g = int(r['gid'])
        if g not in w: w[g] = float(r['damage'])
v = list(w.values())
print("first release damage: n %d mean %.2f sd %.2f se(90 games) %.2f se(270) %.2f" % (len(v), st.mean(v), st.stdev(v), st.stdev(v) / 90 ** .5, st.stdev(v) / 270 ** .5))
dealt = {}; taken = {}
for r in csv.DictReader(open(P + "turns.csv")):
    if int(r['t']) >= 50: continue
    g = (r['gid'], r['seat'])
    k = float(r['kd'] or 0)
    if r['us'] == '1': taken[r['gid']] = taken.get(r['gid'], 0) + k
    else: dealt[r['gid']] = dealt.get(r['gid'], 0) + k
for name, d in (("HP our queen lost to knights t<50", taken), ("HP enemy queen lost to knights t<50", dealt)):
    x = list(d.values()); print("%s: n %d mean %.2f sd %.2f se(90) %.2f" % (name, len(x), st.mean(x), st.stdev(x), st.stdev(x) / 90 ** .5))
