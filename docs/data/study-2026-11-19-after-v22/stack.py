"""How often the Gold giant users stack their giants (one alive while the next trains), the trigger of the pilot's
ARCHER_STACK: the share of giant games with a stack, the turn of the first stack, and the giants trained before it;
Gold beside local probes, with the archers analyst's definitions (agents/archers/local.py: a training with a giant
alive is a later training whose turn has an enemy giant counted on the board).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/stack.py OUT.txt LABEL=DIR [LABEL=DIR ...]
Each DIR holds an ArenaProbe local run, as calib.py reads them.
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


def q(xs):
    xs = sorted(xs)
    if not xs:
        return "-"
    return "%g/%g/%g" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])


def row(name, ms):
    gg = [m for m in ms if m["grel"]]
    first, before, won_s, won_n = [], [], [], []
    for m in gg:
        s = next((m["grel"][k + 1] for k, r in enumerate(m["re"]) if r["alive"]), None)
        if s is None:
            won_n.append(m["won"])
            continue
        first.append(s)
        before.append(sum(1 for t in m["grel"] if t < s))
        won_s.append(m["won"])
    n = len(gg)
    return ("  %-44s %3d giant games; a stack in %3d (%4.1f %%), the first on turn %s, after %s giants; won with a stack %.3f, "
            "without %.3f" % (name, n, len(first), 100.0 * len(first) / max(1, n), q(first), q(before),
                              sum(won_s) / max(1, len(won_s)), sum(won_n) / max(1, len(won_n))))


def main():
    out, specs = sys.argv[1], sys.argv[2:]
    v20, v21, v22, v22gb, playgb, play = T.sets()
    L = ["The giant users' stacks (docs/data/study-2026-11-19-after-v22/stack.py): a giant game has a stack when a later "
         "training finds an earlier giant of theirs on the board (ARCHER_STACK's trigger; the archers analyst's counts).", ""]
    for name, gs in (("Gold, the play (giant barracks games)", playgb), ("Gold, v22 (giant barracks games)", v22gb)):
        ms = []
        for g in gs:
            m = {"won": g["won"], "death": g["death"], "kill": g["kill"], "ts": g["ts"], "op": g["op"], "ev": g["ev"], "wv": g["wv"], "owv": [], "oev": []}
            ms.append(LP.enrich_arena(m, g))
        L.append(row(name, ms))
    for spec in specs:
        label, d = spec.rsplit("=", 1)
        if not os.path.exists(os.path.join(d, "games.csv")):
            L.append("  %-44s (missing: %s)" % (label, d))
            continue
        L.append(row(label, [LP.enrich(m) for m in LP.load_local(d)]))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
