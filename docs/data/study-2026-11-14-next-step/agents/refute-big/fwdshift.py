"""F30/F35 alternative sites (econ_army/sites.pkl): mean forwardness and lateral shift, and the associations of v15+v16
(mech.py's OLS per 0.1 fwd / per 100 lateral, rating-controlled) applied to them."""
import os
import numpy as np
import pandas as pd
WF = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = pd.read_pickle(os.path.join(WF, "econ_army", "sites.pkl"))
D = np.hypot(1920, 1000)
def lf(hd, ed):
    pr = (hd ** 2 - ed ** 2 + D ** 2) / (2 * D)
    return np.sqrt(np.maximum(hd ** 2 - pr ** 2, 0)), pr / D
la, fa = lf(a.hd_act, a.ed_act)
coef = {"rdmg": (13.13, 0.35), "dealt50": (13.24, 0.31), "takenL": (11.52, 4.23), "taken50": (1.47, 1.03), "t2tower": (2.10, 0.53)}
for k in ("F30", "F35"):
    l, f = lf(a["hd_" + k], a["ed_" + k])
    df, dl = (f - fa).mean(), (l - la).mean()
    print("%s: fwd %.3f -> %.3f (%+.3f), lateral %.0f -> %.0f (%+.0f)" % (k, fa.mean(), f.mean(), df, la.mean(), l.mean(), dl))
    for y, (cf, cl) in coef.items():
        print("   %-8s fwd part %+.2f, lateral part %+.2f, total %+.2f" % (y, cf * df * 10, cl * dl / 100, cf * df * 10 + cl * dl / 100))
