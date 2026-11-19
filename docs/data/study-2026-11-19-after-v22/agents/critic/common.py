"""The critic's shared loader: the study's play (play.py) and small statistics, written apart from the analysts' code.

Run the critic's scripts from the worktree's root (the loaders read docs/data/... and replays/study/... by relative path):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/critic/<script>.py OUT.txt

Sets:
- play: P.play(), the 696 games (v22's 270, v21's 243 and v20's 183 without an enemy giant barracks);
- v22gb: v22's games with an enemy giant barracks (91);
- playgb: the earlier play's games with an enemy giant barracks: v21's and the v20 games the rule of the early barracks
  would not change (P._cache["changed20"]), as the archers analyst's tracks.sets() defines its reference.
Statistics: means with +- 1.96 SD / sqrt(n); bootstraps over games (2000 resamples, random.Random(7): a seed other than
the analysts' 1, so that agreement is not a shared draw).
"""
import importlib.util
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.dirname(os.path.dirname(HERE))
_s = importlib.util.spec_from_file_location("critic_play", os.path.join(STUDY, "play.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
A = P.A


def f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def sets():
    v20, v21, v22 = P.versions()
    changed = P._cache["changed20"]
    earlier = v21 + [g for g in v20 if g["gid"] not in changed]
    return {"play": P.play(), "v20": v20, "v21": v21, "v22": v22,
            "v22gb": [g for g in v22 if g["hasgb"]], "playgb": [g for g in earlier if g["hasgb"]], "earlier": earlier}


def mean(xs):
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    return sum(xs) / float(len(xs)) if xs else float("nan")


def mci(xs):
    xs = [x for x in xs if x is not None]
    n = len(xs)
    if n < 2:
        return "%.3f (n %d)" % (mean(xs), n)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return "%.3f +- %.3f (n %d)" % (m, 1.96 * sd / math.sqrt(n), n)


def boot(a, b, fn, n=2000, seed=7):
    """fn(b) - fn(a) with the 2.5 / 97.5 percentiles of a bootstrap over the games of each set."""
    rnd = random.Random(seed)
    d0 = fn(b) - fn(a)
    out = []
    for _ in range(n):
        ra = [a[rnd.randrange(len(a))] for _ in a]
        rb = [b[rnd.randrange(len(b))] for _ in b]
        out.append(fn(rb) - fn(ra))
    out.sort()
    return d0, out[int(0.025 * n)], out[int(0.975 * n) - 1]


def quart(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return "-"
    return "%g / %g / %g" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])


def write(path, lines):
    with open(path, "w", encoding="utf-8", newline="\n") as h:
        h.write("\n".join(lines) + "\n")
    print("\n".join(lines))
