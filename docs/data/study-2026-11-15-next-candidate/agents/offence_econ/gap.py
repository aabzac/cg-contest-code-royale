import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
m, t, e, w = load("v17")
k = w[(w.type == "K")].sort_values(["gid", "us", "t"])
k["gap"] = k.groupby(["gid", "us"]).t.diff()
print(k[k.us == 1].gap.describe())
print(k[k.us == 1].gap.value_counts().sort_index().head(12))
print(k[k.us == 0].gap.value_counts().sort_index().head(12))
