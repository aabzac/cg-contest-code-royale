"""The giant users' fingerprint: the Gold giant games beside local probes, with the archers analyst's definitions
(agents/archers/local.py: a giant's life from the counts, a giant alive at a later training, the slope of the interval on
the previous giant's life, the lead from the giant barracks to the first training, towers lost to giants, ...).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/calib.py OUT.txt LABEL=DIR [LABEL=DIR ...]
Each DIR holds an ArenaProbe local run (games.csv, turns.csv, events.csv, waves.csv); LABEL may contain '=' only before
the last one.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


LP = load("archers_local", os.path.join(HERE, "agents", "archers", "local.py"))
T = load("archers_tracks", os.path.join(HERE, "agents", "archers", "tracks.py"))


def main():
    out, specs = sys.argv[1], sys.argv[2:]
    v20, v21, v22, v22gb, playgb, play = T.sets()
    L = ["The giant users' fingerprint, Gold beside local probes (docs/data/study-2026-11-19-after-v22/calib.py, the archers analyst's definitions).", ""]
    for name, gs in (("Gold, the play (giant barracks games)", playgb), ("Gold, v22 (giant barracks games)", v22gb)):
        ms = []
        for g in gs:
            m = {"won": g["won"], "death": g["death"], "kill": g["kill"], "ts": g["ts"], "op": g["op"], "ev": g["ev"], "wv": g["wv"], "owv": [], "oev": []}
            ms.append(LP.enrich_arena(m, g))
        L.append(LP.line(name, ms))
    L.append("")
    for spec in specs:
        label, d = spec.rsplit("=", 1)
        if not os.path.exists(os.path.join(d, "games.csv")):
            L.append("  %-46s (missing: %s)" % (label, d))
            continue
        L.append(LP.line(label, [LP.enrich(m) for m in LP.load_local(d)]))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
