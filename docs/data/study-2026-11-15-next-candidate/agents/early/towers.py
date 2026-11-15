"""Per-turn HP of each own tower before turn 80, simulated from the commands (new tower 200, top-up +100 to 800, melt 4 a
turn) and checked against the probe's thpSum. Writes tw-<version>.pkl: {(gid, us): {'hp': {site: {t: hp at the start of turn t}},
'built': {site: t}, 'ok': share of turns < 60 where the sum matches thpSum}}."""
import os
import pickle
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, raw  # noqa: E402

HORIZON = 80


def build(name):
    t, e, w = raw(name)
    out = {}
    bad = 0
    tot = 0
    eb = e[(e.kind == "TOWER")]
    evg = {k: v for k, v in eb.groupby(["gid", "us"])}
    for (gid, us), q in t[t.t < HORIZON].groupby(["gid", "us"]):
        q = q.sort_values("t")
        ev = evg.get((gid, us))
        builtAt = {}
        lostAt = {}
        if ev is not None:
            for r in ev.itertuples():
                if r.event == "built":
                    builtAt.setdefault((r.site, r.t), 1)
                else:
                    lostAt[(r.site, r.t)] = r.cause
        hp = {}       # site -> current hp (start of turn)
        hist = {}
        first = {}
        match = 0
        n = 0
        for r in q.itertuples():
            # record state at the start of the turn
            for s, h in hp.items():
                hist.setdefault(s, {})[r.t] = h
            if r.t < 60:
                n += 1
                if sum(hp.values()) == r.thpSum and len(hp) == r.T:
                    match += 1
            # the command
            if r.cmd == "B" and r.what == "TOWER" and r.touch == r.site:
                if r.site in hp:
                    hp[r.site] = min(800, hp[r.site] + 100)
                elif (r.site, r.t) in builtAt:
                    hp[r.site] = 200
                    first.setdefault(r.site, r.t)
            # losses (melt / giant / rebuilt as something else)
            for (s, tt), cause in list(lostAt.items()):
                if tt == r.t and s in hp and not (r.cmd == "B" and r.what == "TOWER" and r.site == s):
                    del hp[s]
            # melt
            for s in list(hp):
                hp[s] -= 4
                if hp[s] <= 0:
                    del hp[s]
        out[(gid, us)] = {"hp": hist, "built": first, "ok": match / max(1, n)}
        tot += 1
        if match < n:
            bad += 1
    pickle.dump(out, open(os.path.join(HERE, "tw-%s.pkl" % name), "wb"))
    oks = np.array([v["ok"] for v in out.values()])
    print(name, "sides", tot, "with any mismatch before turn 60:", bad, "mean match share %.4f" % oks.mean(), "us-only mismatches:",
          sum(1 for (g, u), v in out.items() if u == 1 and v["ok"] < 1))
    return out


if __name__ == "__main__":
    for name in ("v17", "v16"):
        build(name)
