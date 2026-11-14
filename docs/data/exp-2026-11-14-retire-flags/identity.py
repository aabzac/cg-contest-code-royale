"""Compares two bench reports game for game (seed, aSeat -> winner, turns, score), as tools/freeze.py's identity step does."""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
a, b = json.load(open(sys.argv[1], encoding="utf-8")), json.load(open(sys.argv[2], encoding="utf-8"))
ga = {(g["seed"], g["aSeat"]): (g["winner"], g["turns"], list(g["score"])) for g in a["games"]}
gb = {(g["seed"], g["aSeat"]): (g["winner"], g["turns"], list(g["score"])) for g in b["games"]}
differ = [k for k in ga if ga[k] != gb.get(k)]
print("games %d and %d; differ %d%s" % (len(ga), len(gb), len(differ), (": e.g. %s" % differ[:5]) if differ else ""))
for key in ("errorsA", "timeoutsA", "extraLinesA", "slowA", "errorsB", "timeoutsB", "extraLinesB", "slowB"):
    if key in b:
        print("%s=%s" % (key, b[key]), end="  ")
print()
sys.exit(1 if differ else 0)
