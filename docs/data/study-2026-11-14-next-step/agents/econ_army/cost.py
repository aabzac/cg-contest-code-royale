"""Cost side of a forward first barracks: how many games have the second tower up only just before the first enemy
contact (a delay of d turns would leave one tower at contact), and the HP difference between the two cases."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load_all  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
m = pd.read_pickle(os.path.join(HERE, "features3.pkl"))
_, t, e, w = load_all()
u = t[(t.us == 1) & (t.t < 80)]
contact = u[u.k250 > 0].groupby("gid").t.min()
m["contact"] = m.gid.map(contact)
m["slack"] = m.contact - m.tow2t  # turns between the second tower and the first contact
d = m.dropna(subset=["contact", "tow2t"])
print("games with a first contact before turn 80 and a second tower: %d of %d; contact turn median %.0f; second tower median %.0f" % (len(d), len(m), d.contact.median(), d.tow2t.median()))
print("slack = contact - second tower: <=0 (one tower at contact) %.0f%%; 1-2 turns %.0f%%; 3-4 %.0f%%; >=5 %.0f%%" % (
    100 * (d.slack <= 0).mean(), 100 * ((d.slack >= 1) & (d.slack <= 2)).mean(), 100 * ((d.slack >= 3) & (d.slack <= 4)).mean(), 100 * (d.slack >= 5).mean()))
for lo, hi, lab in ((-99, 0, "<=0"), (1, 2, "1-2"), (3, 4, "3-4"), (5, 99, ">=5")):
    x = d[(d.slack >= lo) & (d.slack <= hi)]
    print("  slack %-4s n=%3d HP to knights before 50 %.1f, won %.0f%%, rating %.2f" % (lab, len(x), x.kdTaken50.mean(), 100 * x.won.mean(), x.rating.mean()))
one = d[d.slack <= 0]
two = d[d.slack >= 1]
dh = one.kdTaken50.mean() - two.kdTaken50.mean()
for delay in (1, 2, 3):
    p = ((d.slack >= 1) & (d.slack <= delay)).mean()
    print("  a delay of %d turn(s) to the second tower moves %.0f%% of games to one tower at contact: expected +%.1f HP before turn 50 per game (at %.1f HP a moved game)" % (
        delay, 100 * p, p * dh, dh))
