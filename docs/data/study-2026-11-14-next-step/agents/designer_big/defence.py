"""Knight damage on threat turns by command class (v16 Gold placement games only; m.pkl)."""
import os
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
m = pd.read_pickle(os.path.join(HERE, "m.pkl"))
ids = set(m[m.ver == "v16"].gid)
t = pd.read_csv(MAIN + "/replays/study/gold-v16-2026-11-14/probe/turns.csv", usecols=["gid", "us", "t", "kd", "cmd", "what", "site", "touch", "targetKind", "touchKind", "k250", "T"])
t = t[t.gid.isin(ids) & (t.us == 1)]
n = len(ids)
th = t[t.k250 > 0].copy()
def cls(r):
    if r.cmd != "B":
        return "MOVE"
    if r.what == "TOWER":
        if r.site == r.touch:
            return "tower on touch (" + str(r.touchKind) + ")"
        return "walk to tower (" + str(r.targetKind) + ")"
    return "other build " + str(r.what)
th["c"] = th.apply(cls, axis=1)
for lo, hi in ((0, 50), (50, 250)):
    x = th[(th.t >= lo) & (th.t < hi)]
    g = x.groupby("c").agg(turns=("kd", "size"), hp=("kd", "sum"))
    g["turns/game"] = g.turns / n
    g["hp/game"] = g.hp / n
    g["hp/turn"] = g.hp / g.turns
    print("turns %d-%d, threat turns (knight within 250), v16, %d games" % (lo, hi, n))
    print(g[["turns/game", "hp/game", "hp/turn"]].round(2).sort_values("hp/game", ascending=False).to_string())
    print()
print("total kd per game: %.1f" % (t.kd.sum() / n))
