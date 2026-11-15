"""Pools the paired deltas of several seed sets against one opponent, and counts our queen's deaths, from bench reports.

Usage (from the repository root):
  python -B -I docs/data/exp-2026-11-15-wave-lead/pool.py CAND.json:CTRL.json [CAND.json:CTRL.json ...]

Each pair is the candidate's and the control's report against the same opponent on the same maps (tools/bench_pair.py's
"common" input). A map's score is the mean of its two games (win 1, draw 1/2, loss 0); the delta is the candidate's map
score less the control's; the pooled mean and its 95 % interval (mean +- 1.96 SD / sqrt(maps)) are over the maps of all
pairs. A death is a game botA lost with its final score 0 or less; the share is over games, its difference paired by game.
The candidate's failures (errors, timeouts, extra lines; slow turns apart) are listed. tools/bench_pair.py does the reading.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
import bench_pair as bp  # noqa: E402


def death(g):
    return 1.0 if bp.points(g) == 0.0 and g["score"][g["aSeat"]] <= 0 else 0.0


def main():
    deltas, ddeath, cs, ks, dc, dk = [], [], [], [], [], []
    fails = {k: 0 for k in bp.CANDIDATE_FAILURES}
    for spec in sys.argv[1:]:
        a, b = spec.split(":")
        cand, ctrl = bp.load(a), bp.load(b)
        ma, mb = bp.by_map(cand), bp.by_map(ctrl)
        assert set(ma) == set(mb), "different maps: %s" % spec
        d = [bp.map_score(ma[s]) - bp.map_score(mb[s]) for s in sorted(ma)]
        iv = bp.interval(d)
        print("%s: %d maps, candidate %.4f, control %.4f, delta %+.4f (%+.4f..%+.4f)" % (
            os.path.basename(a), len(d), sum(bp.map_score(ma[s]) for s in ma) / len(ma), sum(bp.map_score(mb[s]) for s in mb) / len(mb),
            iv["mean"], iv["lower"], iv["upper"]))
        deltas += d
        for s in sorted(ma):
            cs.append(bp.map_score(ma[s]))
            ks.append(bp.map_score(mb[s]))
            for g, h in zip(ma[s], mb[s]):
                dc.append(death(g))
                dk.append(death(h))
                ddeath.append(death(g) - death(h))
                for k in bp.failures(g, "A", bp.CANDIDATE_FAILURES):
                    fails[k] += 1
    iv = bp.interval(deltas)
    print("pooled: %d maps, candidate %.4f, control %.4f, delta %+.4f (95 %% CI %+.4f..%+.4f, SD %.3f)" % (
        len(deltas), sum(cs) / len(cs), sum(ks) / len(ks), iv["mean"], iv["lower"], iv["upper"], iv["sd"]))
    dv = bp.interval(ddeath)
    print("our queen's deaths: candidate %.4f, control %.4f of the games, difference %+.4f (%+.4f..%+.4f)" % (
        sum(dc) / len(dc), sum(dk) / len(dk), dv["mean"], dv["lower"], dv["upper"]))
    print("candidate failures (games): %s" % fails)


if __name__ == "__main__":
    main()
