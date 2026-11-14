# Upper bound of the first-wave channel by HP accounting: shift the enemy queen's HP by -X from turn 50 on (our first waves
# deal X more) and ours by -c (the second-tower delay); count flipped results. No reaction by anyone (an upper bound).
import os, pickle, math, statistics as st, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from helpers import logit, ols
rows = pickle.load(open(os.path.join(HERE, "rows.pkl"), "rb"))
SCALE = 2.894
def final(x):
    ut, ot = x['r']['us_turns'], x['r']['op_turns']
    T = max(ut)
    return T, ut, ot
def outcome(x, X, c, tshift=50):
    T, ut, ot = final(x)
    # queen HP after each turn, with the shift applied from turn tshift on
    def hp(tt, t, d): return tt[t][1] - (d if t >= tshift else 0)
    for t in range(0, T + 1):
        if t not in ut or t not in ot: continue
        a, b = hp(ut, t, c), hp(ot, t, X)
        if a <= 0 or b <= 0:
            if a <= 0 and b <= 0: return 0.5
            return 1.0 if b <= 0 else 0.0
    a, b = hp(ut, T, c), hp(ot, T, X)
    return 1.0 if a > b else (0.0 if a < b else 0.5)
v16 = [x for x in rows if x['ver'] == 'v16']
for name, S in (('v16', v16), ('v15+v16', rows)):
    base = [outcome(x, 0, 0) for x in S]
    rec = [x['won'] for x in S]
    agree = sum(1 for a, b in zip(base, rec) if a == b) / len(S)
    print("%s n %d: recorded won %.3f, reconstructed %.3f (agree %.1f%%)" % (name, len(S), st.mean(rec), st.mean(base), 100 * agree))
    for X, c, lab in ((9.7, 1.3, 'F30 first-wave only'), (14.0, 2.1, 'F35 first-wave only'), (9.7 + 5.7, 1.3, 'F30 + midgame dealt'), (14.0 + 8.3, 2.1, 'F35 + midgame dealt'),
                      (6.7 * 1.8, 0.6 * 1.8 + 4.5 * 1.8, 'F30 lateral-controlled arena slopes')):
        new = [outcome(x, X, c) for x in S]
        d = st.mean(new) - st.mean(base)
        p = st.mean(base)
        print("   %-36s X %+5.1f c %+4.1f: won %.3f -> %.3f (%+.3f); ~%+.2f logit ~%+.2f points (upper bound, no reaction)" % (lab, X, c, p, st.mean(new), d, d / (p * (1 - p)), SCALE * d / (p * (1 - p))))
# what fraction of v16 losses are races vs deaths, and the margin distribution of lost races
lost = [x for x in v16 if x['won'] == 0]
races = []; deaths = 0
for x in lost:
    T, ut, ot = final(x)
    if ut[T][1] <= 0: deaths += 1
    else: races.append(ot[T][1] - ut[T][1])
print("\nv16 losses %d: deaths %d, races %d; lost-race margins: <=5 %d, <=10 %d, <=15 %d, <=25 %d" % (len(lost), deaths, len(races), sum(m <= 5 for m in races), sum(m <= 10 for m in races), sum(m <= 15 for m in races), sum(m <= 25 for m in races)))
# required win-rate change for M = 2.46 points
p = st.mean(x['won'] for x in v16)
print("v16 win rate %.3f; M = 2.46 points = %.2f logit ~ %+.3f win rate at this p" % (p, 2.46 / SCALE, 2.46 / SCALE * p * (1 - p)))
