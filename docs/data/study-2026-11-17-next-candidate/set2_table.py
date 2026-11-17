"""The replication of the main arms on the second development seed set (seeds 2 + 397 k, k < 500): one line an arm from
the bench reports of `BASE=2 OUT=<dev-set2> dev-sweep.sh ARM ...` and `BASE=2 OUT=<flood> flood-sweep.sh ARM ...`,
judged by tools/bench_pair.py as the sweep is; "-": the series was not run.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-17-next-candidate/set2_table.py OUT.txt [DEV_SET2_DIR] [FLOOD_DIR]
"""
import os
import re
import subprocess
import sys

ARMS = ["SITE_NEAR=100", "PRESS_TOWER=220,PRESS_MODE=5,PRESS_MINES=4", "SITE_NEAR=100,PRESS_TOWER=220,PRESS_MODE=5,PRESS_MINES=4",
        "SITE_NEAR=100,PRESS_TOWER=220,PRESS_MODE=5,PRESS_MINES=4,ARCHERS=2,ARCHER_EARLY=1", "SITE_NEAR=100,ARCHERS=2,ARCHER_EARLY=1",
        "ARCHERS=2", "ARCHERS=2,ARCHER_WALK=0", "ARCHERS=2,ARCHER_EARLY=1", "ARCHERS=2,ARCHER_EARLY=1,ARCHER_WALK=0"]


def pair(args):
    r = subprocess.run([sys.executable, "-B", "-I", "tools/bench_pair.py"] + args, capture_output=True, text=True)
    return r.stdout


def main():
    out = sys.argv[1]
    dev = sys.argv[2] if len(sys.argv) > 2 else "replays/bench/study-2026-11-17-next-candidate/dev-set2"
    flood = sys.argv[3] if len(sys.argv) > 3 else "replays/bench/study-2026-11-17-next-candidate/flood"
    L = ["The main arms on the second development seed set, 2 + 397 k, k < 500 (docs/data/study-2026-11-17-next-candidate/set2_table.py); columns as sweep.txt's.",
         "", "%-84s %-26s %-24s %s" % ("arm", "S against v19 (95 % CI)", "rival1, pp", "flood, pp")]
    for arm in ARMS:
        n = arm.replace(",", "_").replace("=", "-")
        s = d = fl = "-"
        if os.path.exists("%s/%s-v19.json" % (dev, n)):
            m = re.search(r"S = ([0-9.]+) \(95 % CI ([0-9.]+)\.\.([0-9.]+)", pair(["direct", "%s/%s-v19.json" % (dev, n), "--mirror", dev + "/ctrl-v19.json", "--min-lower", "0.5"]))
            s = "%s (%s..%s)" % m.groups()
        for opp, a, b in (("rival1", "%s/%s-rival1.json" % (dev, n), dev + "/ctrl-rival1.json"), ("flood", "%s/%s-flood-2.json" % (flood, n), flood + "/ctrl-flood-2.json")):
            if os.path.exists(a):
                m = re.search(r"delta\s+(-?[0-9.]+) \(95 % CI (-?[0-9.]+)\.\.(-?[0-9.]+)", pair(["common", a, b, "--min-delta", "-0.01"]))
                v = "%+6.2f (%+.2f..%+.2f)" % tuple(100 * float(x) for x in m.groups())
                if opp == "rival1":
                    d = v
                else:
                    fl = v
        L.append("%-84s %-26s %-24s %s" % ("current?" + arm, s, d, fl))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
