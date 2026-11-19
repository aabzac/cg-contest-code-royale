"""The second mine's site by its rate: on the play's recorded openings, the site the ladder took (the free gold site
nearest the midpoint of the queen and home) against the best maximum rate within a little more walk, and the gold before
turn 50 and 100 it would change.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/economy/opening.py OUT.txt

The second mine's walk starts on the turn after the first mine is at its maximum (the touch rule upgrades it first);
the queen's position then is the probe's. A candidate: a free site with gold on the own half, not the first mine's,
whose maximum rate the bot knows by then (its centre within 300 of the queen on some turn so far: QUEEN_VISION), within
X more walk than the ladder's site (X = 60, 120, 180). The alternative: the highest maximum among them, ties to the
nearest. The gold of the second mine by turn T: its rate path from the record (built, upgraded one a turn to its
maximum), against the alternative built later by the extra walk (rounded up to turns of 60) and upgraded the same way,
each capped by the site's gold. The first knight barracks follows the second mine, so the delay is also the barracks'.
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("econ_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
E = C.E
mean, ci, quart = C.mean, C.ci, C.quart


def gold_by(t_build, maxm, gold, T):
    """The gold a mine built at t_build (rate 1, upgraded one a turn from the next turn to maxm) pays by turn T."""
    tot, rate = 0, 1
    for t in range(t_build, T):
        if t > t_build and rate < maxm:
            rate += 1
        tot += min(rate, gold - tot)
        if tot >= gold:
            break
    return tot


def main():
    out = sys.argv[1]
    gs = C.games()
    L = ["The second mine's site by its rate (docs/data/study-2026-11-19-after-v22/agents/economy/opening.py): the play's %d games." % len(gs)]
    for X in (60, 120, 180):
        rows = []
        for g in gs:
            ms = sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])
            if len(ms) < 2 or ms[1]["t"] > 15:
                continue
            m1, m2 = ms[0], ms[1]
            t0 = (m1["full"] if m1["full"] is not None else m1["t"]) + 1
            if t0 >= len(g["ts"]) or t0 > m2["t"]:
                t0 = m2["t"]
            sx, sy, sr, g0, maxm = E.mapgen(g["seed"])
            r0 = g["ts"][t0]
            qx, qy = float(r0["qx"]), float(r0["qy"])
            seen = set()
            for t in range(0, t0 + 1):
                rx, ry = float(g["ts"][t]["qx"]), float(g["ts"][t]["qy"])
                for i in range(24):
                    if math.hypot(sx[i] - rx, sy[i] - ry) <= 300:
                        seen.add(i)
            d2 = math.hypot(sx[m2["site"]] - qx, sy[m2["site"]] - qy)
            cands = [i for i in range(24) if i != m1["site"] and i in seen and C.on_half(g["us"], sx[i], sy[i])
                     and math.hypot(sx[i] - qx, sy[i] - qy) <= d2 + X]
            if m2["site"] not in cands:
                cands.append(m2["site"])
            best = max(cands, key=lambda i: (maxm[i], -math.hypot(sx[i] - qx, sy[i] - qy)))
            extra_walk = max(0.0, math.hypot(sx[best] - qx, sy[best] - qy) - d2)
            delay = int(math.ceil(extra_walk / 60.0))
            row = {"g": g, "better": maxm[best] > m2["maxm"], "dm": maxm[best] - m2["maxm"], "delay": delay}
            for T in (50, 100):
                a = gold_by(m2["t"], m2["maxm"], m2["gold"], T)
                b = gold_by(m2["t"] + delay, maxm[best], g0[best], T) if row["better"] else a
                row["d%d" % T] = b - a
            rows.append(row)
        bt = [r for r in rows if r["better"]]
        L.append("  X %3d: %d openings; a better known site in %d (%.0f %%): its maximum +%.2f, the extra walk %s turns; the second mine's gold by turn 50 %+.0f, by turn 100 %+.0f "
                 "there; over all openings %+.1f and %+.1f a game; those games: won %.1f %%, deaths %d, booming %d, a giant barracks %d" % (
                     X, len(rows), len(bt), 100.0 * len(bt) / max(1, len(rows)), mean(r["dm"] for r in bt), quart(r["delay"] for r in bt),
                     mean(r["d50"] for r in bt), mean(r["d100"] for r in bt), sum(r["d50"] for r in rows) / float(len(rows)), sum(r["d100"] for r in rows) / float(len(rows)),
                     100.0 * mean(r["g"]["won"] for r in bt), sum(r["g"]["death"] for r in bt), sum(1 for r in bt if r["g"]["cls"] == "booming"),
                     sum(1 for r in bt if r["g"]["cls"] == "giant barracks")))
    # what our opening mines are against what the home sites offer
    caps, bests = [], []
    for g in gs:
        ms = sorted(g["econ"][g["us"]]["mines"], key=lambda r: r["t"])
        if len(ms) < 2:
            continue
        sx, sy, sr, g0, maxm = E.mapgen(g["seed"])
        hx, hy = (0, 0) if g["us"] == 0 else (1920, 1000)
        home = sorted(range(24), key=lambda i: math.hypot(sx[i] - hx, sy[i] - hy))[:4]
        caps.append(ms[0]["maxm"] + ms[1]["maxm"])
        bests.append(sum(sorted((maxm[i] for i in home), reverse=True)[:2]))
    L.append("  the opening's two mines: summed maximum %.2f; the best two of the four sites nearest home %.2f" % (mean(caps), mean(bests)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
