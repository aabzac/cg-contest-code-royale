# Within the fwd>=0.19 range: the damage mechanism holds, does the win follow? And the low tail's profile.
import os, pickle, sys, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from helpers import logit, ols
rows = pickle.load(open(os.path.join(HERE, "rows.pkl"), "rb"))
hi = [x for x in rows if x['fwd'] >= 0.19]; lo = [x for x in rows if x['fwd'] < 0.19]
A = lambda s: [[1, x['fwd'] / 0.05] for x in s]
for nm, f in [('reldmg', 'reldmg'), ('dealt50', 'dealt50'), ('taken50', 'taken50'), ('dealtL', 'dealtL'), ('takenL', 'takenL')]:
    print("fwd>=0.19 n %d: %-7s ~ fwd05" % (len(hi), nm), ols(A(hi), [x[f] for x in hi], ['1', 'fwd05'])[0])
dec = [x for x in hi if x['won'] != 0.5]
print("fwd>=0.19 won ~ rating + dealt50/10:", logit([[1, x['rating'], x['dealt50'] / 10] for x in dec], [x['won'] for x in dec], ['1', 'rating', 'd50/10'])[0])
for nm, s in (('fwd<0.19', lo), ('fwd>=0.19', hi)):
    print("%-9s n %3d won %.3f rating %.2f lat %3.0f home %3.0f | dealt50 %5.2f taken50 %5.2f dealtL %5.2f takenL %5.2f | 2nd tower t %.1f" % (nm, len(s), st.mean(x['won'] for x in s), st.mean(x['rating'] for x in s),
        st.mean(x['lat'] for x in s), st.mean(x['home'] for x in s), st.mean(x['dealt50'] for x in s), st.mean(x['taken50'] for x in s), st.mean(x['dealtL'] for x in s), st.mean(x['takenL'] for x in s),
        st.mean(x['t2'][0] for x in s if x['t2'])))
# v16 only within range
d16 = [x for x in dec if x['ver'] == 'v16']
print("v16 fwd>=0.19 (n=%d):" % len(d16), logit([[1, x['rating'], x['fwd'] / 0.05] for x in d16], [x['won'] for x in d16], ['1', 'rating', 'fwd05'])[0])
