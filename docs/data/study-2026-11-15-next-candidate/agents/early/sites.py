"""Site maps (x, y, radius) of the v15-v17 Gold games from frame 0 of the raw replays (the LC_n sprites; radius = scale * 110).
Writes sites.pkl beside this file: gid -> [(x, y, r), ...]. Read-only on the main checkout. Usage: python -B -I sites.py"""
import glob
import json
import os
import pickle
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
PAT = re.compile(r"^U \d+ 1 sx ([\d.]+) i LC_\d+ .*? x (-?\d+) y (-?\d+) z 20$")
out = {}
bad = 0
for ver in ("v15", "v16", "v17"):
    for f in glob.glob("%s/replays/arena/%s/gold/upload-0*/games/*.json" % (MAIN, ver)):
        d = json.load(open(f, encoding="utf-8"))
        v = d["frames"][0]["view"]
        j = json.loads(v[v.find("{"):])
        sites = []
        for s in j["frame"]["entitymodule"]:
            m = PAT.match(s)
            if m:
                sites.append((int(m.group(2)), int(m.group(3)), round(float(m.group(1)) * 110)))
        if len(sites) != 24:
            bad += 1
            print("sites", len(sites), f)
        out[int(d["gameId"])] = sites
pickle.dump(out, open(os.path.join(HERE, "sites.pkl"), "wb"))
print(len(out), "games;", bad, "with a site count other than 24")
