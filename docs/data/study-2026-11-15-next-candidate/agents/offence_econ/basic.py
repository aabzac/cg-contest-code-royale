"""Basic outcome table for v17 and v16: checks the loader against the records (178 wins, 36 deaths, 56 lost races...)."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load

for ver in ("v17", "v16"):
    m, t, e, w = load(ver)
    print(ver, "games", len(m), "wins", m.won.sum(), "ties", m.tie.sum(), "removed", m.removed.sum())
    print("  died", m.died.sum(), "killed", m.killed.sum(), "race", m.race.sum(), "length mean", m.length.mean())
    race = m[(m.race == 1) & (m.died == 0) & (m.killed == 0)]
    print("  races", len(race), "won", (race.won == 1).sum(), "lost", (race.won == 0).sum(), "ties in races", race.tie.sum())
    lost = race[race.won == 0]
    lost = lost.assign(margin=lost.oppHpEnd - lost.hpEnd)
    print("  lost race margins: <=3", (lost.margin <= 3).sum(), "<=5", (lost.margin <= 5).sum(), "<=10", (lost.margin <= 10).sum(), "mean", lost.margin.mean())
    print("  margin==0 in lost", (lost.margin == 0).sum(), "margin<0", (lost.margin < 0).sum())
    wonr = race[race.won == 1]
    wonr = wonr.assign(margin=wonr.hpEnd - wonr.oppHpEnd)
    print("  won race margins: <=3", (wonr.margin <= 3).sum(), "<=5", (wonr.margin <= 5).sum(), "<=10", (wonr.margin <= 10).sum(), "mean", wonr.margin.mean())
    print("  margin==0 in won", (wonr.margin == 0).sum())
    # games that end before 250 w/o death?
    odd = m[(m.race == 0) & (m.died == 0) & (m.killed == 0)]
    print("  short without death:", len(odd), odd[["gid", "length", "won", "removed", "hpEnd", "oppHpEnd"]].to_string() if len(odd) else "")
    both = m[(m.died == 1) & (m.killed == 1)]
    print("  both died:", len(both), both[["gid", "length", "won", "oseat", "hpEnd", "oppHpEnd"]].to_string() if len(both) else "")
    eq = m[(m.hpEnd == m.oppHpEnd)]
    print("  equal final hp:", len(eq), eq[["gid", "length", "won", "tie", "oseat", "hpEnd", "oppHpEnd", "score", "oscore"]].to_string() if len(eq) else "")
    print("  turns columns:", t.t.max(), "rows", len(t))
