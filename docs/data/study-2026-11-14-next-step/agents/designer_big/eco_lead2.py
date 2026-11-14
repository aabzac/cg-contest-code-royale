"""On lead turns clear of knights within 500 (t 50-149): what the queen does, by touched kind and target."""
import os
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
PROBE = {"v16": MAIN + "/replays/study/gold-v16-2026-11-14/probe", "v15": MAIN + "/replays/study/gold-v16-2026-11-14/probe-v15"}
m = pd.read_pickle(os.path.join(HERE, "m.pkl"))
rows = []
for ver, d in PROBE.items():
    t = pd.read_csv(d + "/turns.csv", usecols=["gid", "us", "t", "M", "B", "T", "income", "cmd", "what", "touchKind", "touchHp", "targetKind", "targetCov", "targetDist", "k500", "covFreeGold", "nearCovFree", "site", "touch"])
    t = t[t.gid.isin(set(m[m.ver == ver].gid))]
    a = t[t.us == 1].set_index(["gid", "t"])
    b = t[t.us == 0].set_index(["gid", "t"])[["M"]].rename(columns={"M": "oM"})
    j = a.join(b, how="inner").reset_index()
    j["ver"] = ver
    rows.append(j)
j = pd.concat(rows)
w = j[(j.t >= 50) & (j.t < 150) & (j.oM >= j.M + 2) & (j.k500 == 0)]
print("lead & clear turns:", len(w), "per game %.1f" % (len(w) / len(m)))
print("our T, B, income means: %.2f %.2f %.2f; share with T>=4 and B<2 (second barracks wanted): %.2f" % (w["T"].mean(), w.B.mean(), w.income.mean(), ((w["T"] >= 4) & (w.B < 2)).mean()))
w = w.assign(act=w.cmd.astype(str) + ":" + w.what.fillna("").astype(str).where(w.cmd == "B", "move") + ":" + w.touchKind.astype(str))
w["build_on_touch"] = (w.cmd == "B") & (w.site == w.touch)
print("commands (cmd:what:touchKind):")
print(w.act.value_counts(normalize=True).head(12).round(3).to_string())
print("targetKind:")
print(w.targetKind.value_counts(normalize=True).head(8).round(3).to_string())
tw = w[(w.cmd == "B") & (w.what == "TOWER") & w.build_on_touch]
print("top-ups on touch: %.0f%% of lead-clear turns; touched tower HP median %.0f, share >=700 %.2f" % (100 * len(tw) / len(w), tw.touchHp.median(), (tw.touchHp >= 700).mean()))
print("covered free gold site exists: %.0f%%, nearest covered free (median) %.0f" % (100 * (w.covFreeGold > 0).mean(), w.nearCovFree.median()))
