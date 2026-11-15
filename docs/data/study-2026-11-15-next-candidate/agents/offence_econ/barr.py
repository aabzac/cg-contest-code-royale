import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from close import prep
for ver in ("v17", "v16"):
    m, t, e, w = prep(ver)
    n = len(m)
    for us in (1, 0):
        b = e[(e.us == us) & e.kind.str.startswith("BARRACKS")]
        built = b[b.event == "built"]; lost = b[b.event == "lost"]
        print(ver, "us" if us else "them", "barracks built/game %.2f (K %.2f); lost/game %.2f by cause %s; games with a loss %d; lost fwd %.3f at t median %.0f; built first fwd %.3f second fwd %.3f" % (
            len(built) / n, (built.kind == "BARRACKS-K").sum() / n, len(lost) / n, lost.cause.value_counts().to_dict(), lost.gid.nunique(), lost.fwd.mean(), lost.t.median(),
            built.sort_values("t").groupby("gid").head(1).fwd.mean(), built.sort_values("t").groupby("gid").nth(1).fwd.mean()))
    lostq = e[(e.us == 1) & (e.kind == "BARRACKS-K") & (e.event == "lost") & (e.cause == "queen")]
    g = m.set_index("gid")
    x = g.loc[lostq.gid.unique()]
    print("  our barracks torn down by her queen: games %d: results %s; vs all %s" % (len(x), x.res.value_counts().to_dict(), g.res.value_counts().to_dict()))
    # turns without any barracks after turn 20 (us)
    u = t[(t.us == 1) & (t.t >= 20)]
    nb = u[u.B == 0].groupby("gid").size()
    print("  games with turns without any barracks after turn 20: %d; mean such turns %.1f; by result %s" % (len(nb), nb.mean() if len(nb) else 0, g.loc[nb.index].res.value_counts().to_dict()))
    one = u[(u.B == 1) & (u.t >= 100)].groupby("gid").size()
    print("  turns from 100 with exactly one barracks: %.1f/game; with two: %.1f/game; with none: %.1f/game" % (one.sum() / n, (u[(u.B >= 2) & (u.t >= 100)]).shape[0] / n, (u[(u.B == 0) & (u.t >= 100)]).shape[0] / n))
