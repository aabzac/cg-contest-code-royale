"""The robustness of the arena readings of v17's Gold games beside v16's (2026-11-14, second round): for each headline
measure the exact placement-level permutation test, the two-level bootstrap, the bootstrap seed spread and the
between-placement spread; the step paired by common opponent; the opponent's reaction after the first wave; the rating
model and the end-to-end calibration; the proxy's placebo window (turns 0-24); the robustness of the README's checks 2, 3,
4, 6 and 8; and a closing table of the README's checks 1-8.

Input (gitignored, under replays/study/gold-v17-2026-11-14 by default; written by probe.sh beside this file):
  probe-v16/, probe-v17/   ArenaProbe's turns.csv and waves.csv on the 270 placement games of each version (v16: agents
                           6881398, 6881967, 6882053; v17: 6882833, 6882862, 6882887); "us" = 1 on our rows, 0 on the
                           opponent's; a placement is one upload's 90 games of its placement snapshot;
  proxy.csv                cgCounter with the bots v16 and v17 on the scripts of both versions' placements (kd0..kd200 and
                           c0..c200: the phases starting at turns 0, 25, 50, 75, 100, 150, 200);
  answers-v16.csv          AnswerProbe: v16's two lines on every turn of v17's recorded games ("same" != 1: a differing turn);
  local-<bot>-vs-<opp>/    the probe on local games of v16 and of v17 against v16 and rival1 (200 maps 1 + 397 k, both
                           seats; game id = seed * 10 + our seat): turns.csv and games.csv;
from docs/data: the manifests arena-<agent>-games-2026-11-14.json and the placement snapshots
arena-<agent>-placement-2026-11-14.json; the rating model of tools/arena_compare.py after v17's third placement,
../../../replays/arena/v17/gold/upload-03/checks/arena-compare.json (leagues.gold: verdict, labels, uploads, noise); the
proxy's prediction file ../../../replays/study/replay-proxy-2026-11-14/kite-sim.csv (turns 0-24 only).
The per-game values come from the first round's code, imported, not copied: cover.py (load_arena, game_values: HP to
knights by phase, the contact turns, the cover classes, the episodes; boot_diff, stat_of), results.py (load_arena: won by
the ranks, the queen's death, the upload, the opponent's pseudo; load_local; read_cols; iv), hp.py (load_arena, design: the
adjusted step's regression; read_turns; nsd).

Definitions (the first round's):
  kd a-b            HP our queen loses to enemy knights on turns a..b (both ends included), a game; "the game" = all turns;
  queen deaths      % of games with our queen at 0 HP after the last traced turn; won = % of games won by the manifest's
                    ranks (an equal score goes to the player CG ranks first);
  cover 3+ / 1+     the share of the contact turns (an enemy knight within 250 of our queen) of turns 0-99 with the queen
                    inside the range of 3 or more / 1 or more own towers, a ratio of sums over the games (1+ is the
                    measure of check 5's tripwire, added beside the requested measures);
  HP a contact turn the kd of the contact turns of turns 0-99 over their number (a ratio of sums);
  episodes          runs of consecutive contact turns, a game (the whole game); HP an episode = their kd over their number;
  placement value   the measure on one placement's 90 games (their mean, or the ratio of their sums);
  the step          v17 less v16: on the 270 games of each version (the first round's number) and, at the placement level,
                    the mean of v17's three placement values less the mean of v16's three (the same number for the
                    per-game means; for the ratios it weighs the placements equally instead of by their contact turns).
Methods:
  1. permutation    all 20 ways to call three of the six placement values "v17"; one-sided p = the share of the 20 splits
                    whose difference lies at least as far as the observed one in its own direction (the observed split
                    counts, so p >= 1/20 = 0.05); two-sided p = the share at least as far from zero either way (>= 0.10);
  2. two-level      2000 resamples, random.Random(1); in each, v17 first and then v16: three placements drawn with
     bootstrap      replacement from the version's three, then 90 games drawn with replacement within each drawn
                    placement in turn; the measure on the 270 drawn games; 95 % percentile interval (sorted[50],
                    sorted[1950]). With three placements a side it is rough: the first stage sees the between-placement
                    variance with the factor 2/3, the second adds the within-placement variance again;
     game level     the first round's boot_diff: 270 games drawn with replacement within each version (v17's first),
                    2000 resamples, random.Random(1), the same percentiles; every measure sees the same draws (cover.py's
                    convention), which reproduces the first round's intervals;
  3. seed spread    the game-level bootstrap with random.Random(s), s = 1..20 (2000 resamples each), and with 20,000
                    resamples at s = 1; a binary reading (an interval off zero, an interval holding the README's
                    prediction, an interval above the tripwire's -2) is "stable" when it holds in all 20 seeds or in none
                    and the 20,000-resample interval agrees, "borderline" otherwise; a stable reading is "near the edge"
                    when the seed closest to the threshold meets (or misses) it by less than one SD of that distance over
                    the 20 seeds;
  4. spread         each version's three placement values: their SD (n - 1) and span, against |step|. The v16 study's
                    README: "a measure whose three placements disagree as much as the versions do is not established by
                    270 games a side", read here as: not established when either version's between-placement SD is at
                    least |step| (beside it the span rule, the v16 study's own wording: either span at least |step|).
                    Context: the SE of a placement value from its 90 games alone (a mean: SD / sqrt(90); a ratio: the delta
                    method), Cochran's Q of the six placement values around each version's weighted mean (4 df: do the
                    placements spread more than their games predict?), the placement-level t = step / (pooled SD *
                    sqrt(2/3)), two-sided p with 4 df;
  5. common opponents  the opponents both versions met (the same pseudo); each weighs one: v17's mean against it less
                    v16's, averaged over them; bootstrap over the opponents (2000, random.Random(1), one draw sequence
                    shared by the four measures as results.py shares it, interval sorted[50]..sorted[1949] as results.py,
                    whose wins and deaths it reproduces);
  6. reaction       the opponent's rows of waves.csv (us = 0): a release is a row (a turn on which one or more of its
                    barracks of one type start training); trainings = the sum of the rows' barracks (4 knights each);
                    per 100 turns played = a window's releases over the turns the game reached in it, x 100 (a ratio of
                    sums); the release distance = the mean dist (the probe's: from the nearest barracks released on that
                    turn to our queen) over its knight releases in the window (a ratio of sums); the income = its
                    turns.csv row at turn 50 / 100 / 150 / 200
                    (the games that reach the turn); intervals as the game level (results.iv, cover.boot_diff);
  7. rating model   perfDiff +- perfDiffSe of leagues.gold.verdict (normal 95 % interval and one-sided p); the exact
                    permutation p of the six placement scores and of the six per-upload performance ratings; the end-to-end
                    calibration: the expected rating step = 0.67 points per HP saved on turns 0-99 (the five Gold steps,
                    docs/data/study-2026-11-14-replay-proxy/README.md; docs/data/exp-2026-11-14-kite-sim/README.md: -1.79 HP
                    -> about +1.2) x the HP step; z of the arena's perfDiff (its SE) and of its placement-mean step (SE =
                    the placement SD * sqrt(2/3), the placement SD = M / 2 with the M P1 uses, or Gold's own pooled SD);
  8. placebo        proxy.csv's kd0 (turns 0-24): the half-real steps (bot v17 less bot v16 on the same script, +- 1.96
                    SE) on each script set and the field term (one bot on v17's scripts less on v16's, unpaired, +- 1.96 SE);
  9. other checks   check 2: hp.py's regression refitted on every resample (game level at seeds 1-20 and 20,000, two-level)
                    and, at the placement level, the six placement means of the residuals of the covariates-only fit under
                    the permutation; check 3: the half-real step by placement and a bootstrap over scripts (random.Random(s),
                    seeds 1-20 at 2000 and 20,000 at seed 1); check 4: V1 by placement; check 6: the footprint by placement;
                    check 8: the local step per map (both seats averaged first, 200 maps; +- 1.96 SE as the first round,
                    and a bootstrap over maps at seeds 1-20 and 20,000).
Usage (from the repository root):
  python -B -I docs/data/study-2026-11-14-v17-kiting/robustness.py [--dir <study dir>] [--compare <arena-compare.json>] [--kite <kite-sim.csv>]
Output: stdout (robustness.txt beside this file); about 90 s (a laptop that enters Modern Standby freezes it meanwhile).
"""
import csv
import hashlib
import importlib.util
import itertools
import json
import math
import os
import random
import statistics
import sys
import time
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _module(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cov = _module("v17_cover", "cover.py")
res = _module("v17_results", "results.py")
hpm = _module("v17_hp", "hp.py")

NAMES = ("v16", "v17")
BOOT = 2000
SEEDS = tuple(range(1, 21))
BIG = 20000
PRED = {"kd0-49": -1.12, "kd0-99": -1.79}
TRIP = -2.0
SPLITS = list(itertools.combinations(range(6), 3))
# The proxy's prediction rows (README): ((mean, 1.96 SE) on all Gold scripts of v11-v16, the same on v16's own 266 scripts).
PRED_ROWS = {"kd0-49": ((-1.12, 0.22), (-1.35, 0.58)), "kd0-99": ((-1.79, 0.33), (-2.15, 0.79))}
# The five Gold steps of the proxy study (docs/data/study-2026-11-14-replay-proxy/README.md, "Information"): the HP step on
# turns 0-99 on the 1,368 scripts and the arena performance step, v12-v11 .. v16-v15. Context for the price only.
FIVE = ((-4.38, 3.48), (-2.27, 1.48), (-0.44, 0.50), (-0.03, -0.26), (0.14, -0.06))
PRICE = 0.67


class Measure:
    def __init__(self, key, label, kind, spec, scale, digits, first):
        self.key, self.label, self.kind, self.spec, self.scale, self.digits, self.first = key, label, kind, spec, scale, digits, first


MEASURES = (
    Measure("kd0-24", "HP to knights, turns 0-24 (placebo)", "mean", "kd 0-24", 1, 2, "-0.01 (-0.43..+0.40)"),
    Measure("kd25-49", "HP to knights, turns 25-49", "mean", "kd 25-49", 1, 2, "-0.98 (-2.44..+0.38)"),
    Measure("kd0-49", "HP to knights, turns 0-49", "mean", "kd 0-49", 1, 2, "-0.99 (-2.43..+0.42)"),
    Measure("kd50-99", "HP to knights, turns 50-99", "mean", "kd 50-99", 1, 2, "-0.86 (-1.74..-0.07)"),
    Measure("kd0-99", "HP to knights, turns 0-99", "mean", "kd 0-99", 1, 2, "-1.85 (-3.67..-0.08)"),
    Measure("kdgame", "HP to knights, the game", "mean", "kd 0-249", 1, 2, "-4.88 (-9.00..-0.65)"),
    Measure("died", "queen deaths, %", "mean", "died", 100.0, 1, "-5.9 (-12.2..+0.4)"),
    Measure("won", "games won, %", "mean", "won", 100.0, 1, "+6.3 (-1.9..+14.4)"),
    Measure("cov3", "contact turns 0-99 under 3+ towers, %", "ratio", ("cov3 0-99", "c 0-99"), 100, 1, "+4.2 (+0.2..+8.3)"),
    Measure("hpc", "HP a contact turn, turns 0-99", "ratio", ("kdc 0-99", "c 0-99"), 1, 3, "-0.066 (-0.132..-0.003)"),
    Measure("ep", "contact episodes a game", "mean", "ep all", 1, 2, "+1.05 (+0.07..+2.03)"),
    Measure("hpep", "HP an episode", "ratio", ("ephp all", "ep all"), 1, 3, "-0.732 (-1.208..-0.255)"),
    Measure("cov1", "contact turns 0-99 under 1+ tower, % (check 5)", "ratio", ("cov1 0-99", "c 0-99"), 100, 2, "-0.03 (-0.21..+0.10)"),
)
MBY = {m.key: m for m in MEASURES}


# ---------------------------------------------------------------- small helpers
def f_(x, d):
    return "-" if x is None or (isinstance(x, float) and math.isnan(x)) else ("%%.%df" % d) % x


def s_(x, d):
    return "-" if x is None or (isinstance(x, float) and math.isnan(x)) else ("%%+.%df" % d) % x


def iv_(d, lo, hi, k):
    return "%s (%s..%s)" % (s_(d, k), s_(lo, k), s_(hi, k))


def first_existing(paths):
    return next((p for p in paths if p and os.path.exists(p)), None)


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def t4_two_sided(t):
    """Two-sided p of Student's t with 4 degrees of freedom (the closed form of its distribution function)."""
    a = abs(t)
    u = a / math.sqrt(1.0 + a * a / 4.0)
    return 2.0 * (1.0 - (0.5 + 0.375 * u * (1.0 - a * a / (12.0 * (1.0 + a * a / 4.0)))))


def chi2_4_sf(q):
    return math.exp(-q / 2.0) * (1.0 + q / 2.0)


def short_reading(lo, hi, p):
    """hp.py's reading (the README's rule for checks 1 and 2), in short words; every reading that holds."""
    out = []
    if lo <= p <= hi:
        out.append("consistent")
    if hi < 0:
        out.append("direction shown")
    if lo > p:
        out.append("refuted")
    if lo <= p <= hi and hi >= 0:
        out.append("direction not shown")
    if hi < p:
        out.append("larger than predicted")
    return ", ".join(out)


def readings_of(key, step):
    """The binary readings of a measure's interval: (name, clearance(lo, hi), inclusive). The clearance is the signed
    distance by which the interval meets the reading (off zero: the bound nearer zero, on the step's side; holding p: the
    nearer end's distance from p; above -2: the lower bound's); the reading holds when it is > 0 (>= 0 when inclusive)."""
    out = [("off zero", (lambda lo, hi: -hi) if step < 0 else (lambda lo, hi: lo), False)]
    if key in PRED:
        p = PRED[key]
        out.append(("holds %+.2f" % p, lambda lo, hi, p=p: min(p - lo, hi - p), True))
    if key == "cov1":
        out.append(("above -2", lambda lo, hi: lo - TRIP, False))
    return out


def holds(c, inclusive):
    return c >= 0 if inclusive else c > 0


def plain_reading(key, lo, hi):
    if key in PRED:
        return short_reading(lo, hi, PRED[key])
    if key == "cov1":
        return "above -2" if lo > TRIP else ("below -2" if hi < TRIP else "holds -2")
    return "off zero" if (lo > 0 or hi < 0) else "holds zero"


# ---------------------------------------------------------------- the arena data
def load_arena(base):
    data = {}
    for n in NAMES:
        d = os.path.join(base, "probe-" + n)
        cg = cov.load_arena(n, d)
        rg, _ = res.load_arena(n, d)
        hg = hpm.load_arena(n, d)
        assert [v["gid"] for v in cg] == [v["gid"] for v in rg] == [v["gid"] for v in hg], n
        games = []
        for v, r, h in zip(cg, rg, hg):
            assert bool(v["died"]) == bool(r["died"]) and r["upload"] == h["upload"] and v["length"] == r["length"], v["gid"]
            g = dict(v)
            for k in ("won", "pts", "S", "upload", "agent", "opp", "oppAgent", "rating", "seat", "start", "killed", "race", "oppIncome50", "oppIncome100"):
                g[k] = r[k]
            g["died"] = 1 if v["died"] else 0
            h["version"] = n
            g["hp"] = h
            games.append(g)
        data[n] = games
    return data


def arrays(m, games):
    if m.kind == "mean":
        return np.array([float(g[m.spec]) for g in games])
    return np.array([float(g[m.spec[0]]) for g in games]), np.array([float(g[m.spec[1]]) for g in games])


def value(m, arr, idx=None):
    """The measure on all games (idx None) or on the games idx: a mean, or a ratio of sums (the first round's order of
    operations, so the 270-game values equal its printed ones)."""
    if m.kind == "mean":
        x = arr if idx is None else arr[idx]
        return m.scale * float(x.sum()) / len(x)
    num, den = arr if idx is None else (arr[0][idx], arr[1][idx])
    return m.scale * float(num.sum()) / float(den.sum())


def place_se(m, arr, idx):
    """The SE of a placement value from its own games: a mean SD / sqrt(n); a ratio of sums by the delta method."""
    n = len(idx)
    if m.kind == "mean":
        return m.scale * float(np.std(arr[idx], ddof=1)) / math.sqrt(n)
    num, den = arr[0][idx], arr[1][idx]
    r = num.sum() / den.sum()
    z = num - r * den
    return m.scale * math.sqrt(float((z * z).sum()) / (n * (n - 1))) / float(den.mean())


def game_draws(seed, n, na, nb):
    """boot_diff's draws: in each resample nb indices for v17, then na for v16, from random.Random(seed)."""
    rr = random.Random(seed).randrange
    ia = np.empty((n, na), dtype=np.int32)
    ib = np.empty((n, nb), dtype=np.int32)
    for k in range(n):
        ib[k] = [rr(nb) for _ in range(nb)]
        ia[k] = [rr(na) for _ in range(na)]
    return ia, ib


def two_level_draws(seed, n, groups_a, groups_b):
    """In each resample, for v17 then v16: three placements drawn with replacement, then each drawn placement's games
    drawn with replacement (positions in the version's game list)."""
    rr = random.Random(seed).randrange
    size_a, size_b = sum(len(g) for g in groups_a), sum(len(g) for g in groups_b)
    ia = np.empty((n, size_a), dtype=np.int32)
    ib = np.empty((n, size_b), dtype=np.int32)
    for k in range(n):
        for groups, out in ((groups_b, ib), (groups_a, ia)):
            picks = [rr(len(groups)) for _ in range(len(groups))]
            row = []
            for p in picks:
                g = groups[p]
                row.extend(g[rr(len(g))] for _ in range(len(g)))
            out[k] = row
    return ia, ib


def boot_diffs(m, arr_a, arr_b, ia, ib):
    if m.kind == "mean":
        fa = m.scale * arr_a[ia].sum(axis=1) / ia.shape[1]
        fb = m.scale * arr_b[ib].sum(axis=1) / ib.shape[1]
    else:
        fa = m.scale * arr_a[0][ia].sum(axis=1) / arr_a[1][ia].sum(axis=1)
        fb = m.scale * arr_b[0][ib].sum(axis=1) / arr_b[1][ib].sum(axis=1)
    return fb - fa


def bounds(diffs):
    d = np.sort(np.asarray(diffs, dtype=float))
    d = d[~np.isnan(d)]
    n = len(d)
    return float(d[int(0.025 * n)]), float(d[int(0.975 * n)])


def perm(v16, v17):
    vals = list(v16) + list(v17)
    obs = statistics.fmean(v17) - statistics.fmean(v16)
    ds = [statistics.fmean([vals[i] for i in c]) - statistics.fmean([vals[i] for i in range(6) if i not in c]) for c in SPLITS]
    tol = 1e-9 * max(1.0, max(abs(x) for x in ds))
    if obs < 0:
        p1 = sum(1 for x in ds if x <= obs + tol) / 20.0
    elif obs > 0:
        p1 = sum(1 for x in ds if x >= obs - tol) / 20.0
    else:
        p1 = 1.0
    p2 = sum(1 for x in ds if abs(x) >= abs(obs) - tol) / 20.0
    return obs, p1, p2


def cochran(vals, ses):
    if any(s <= 0 for s in ses):
        return float("nan")
    w = [1.0 / (s * s) for s in ses]
    xbar = sum(wi * xi for wi, xi in zip(w, vals)) / sum(w)
    return sum(wi * (xi - xbar) ** 2 for wi, xi in zip(w, vals))


def spread(v16, v17, se16, se17, step):
    sd16, sd17 = statistics.stdev(v16), statistics.stdev(v17)
    sp16, sp17 = max(v16) - min(v16), max(v17) - min(v17)
    pooled = math.sqrt((sd16 ** 2 + sd17 ** 2) / 2.0)
    t = step / (pooled * math.sqrt(2.0 / 3.0)) if pooled > 0 else float("inf")
    games_sd = math.sqrt(statistics.fmean([s * s for s in list(se16) + list(se17)]))
    q = cochran(v16, se16) + cochran(v17, se17)
    return {"sd16": sd16, "sd17": sd17, "sp16": sp16, "sp17": sp17, "pooled": pooled, "t": t, "pt": t4_two_sided(t) if pooled > 0 else 0.0,
            "games": games_sd, "q": q, "pq": chi2_4_sf(q) if not math.isnan(q) else float("nan"),
            "sdrule": max(sd16, sd17) >= abs(step), "spanrule": max(sp16, sp17) >= abs(step)}


def dummy_boot(X, Y, ia, ib, na):
    """The v17 dummy (column 1) of hp.py's regression refitted on each resample (v16's drawn rows, then v17's)."""
    out = np.empty((len(ia), Y.shape[1]))
    for k in range(len(ia)):
        rows = np.concatenate((ia[k], ib[k] + na))
        beta = np.linalg.lstsq(X[rows], Y[rows], rcond=None)[0]
        out[k] = beta[1]
    return out


def seed_summary(bseeds, big, key, k, step):
    """The seed-spread cells of one measure: (lower min..max (SD), upper min..max (SD), 20,000 interval, readings). A
    stable reading is "near the edge" when the seed closest to the threshold clears it (or misses it) by less than one SD
    of the clearance over the 20 seeds."""
    los = [x[0] for x in bseeds]
    his = [x[1] for x in bseeds]
    k1 = k + 1
    cells = ["%s..%s (SD %s)" % (s_(min(los), k1), s_(max(los), k1), f_(statistics.stdev(los), k1)),
             "%s..%s (SD %s)" % (s_(min(his), k1), s_(max(his), k1), f_(statistics.stdev(his), k1)),
             "%s..%s" % (s_(big[0], k1), s_(big[1], k1))]
    reads = []
    flags = []
    for name, clear, inc in readings_of(key, step):
        cs = [clear(lo, hi) for lo, hi in bseeds]
        held = sum(1 for c in cs if holds(c, inc))
        hb = holds(clear(*big), inc)
        stable = (held == len(cs) and hb) or (held == 0 and not hb)
        closest = min(cs) if held == len(cs) else max(cs)
        sdc = statistics.stdev(cs)
        if not stable:
            label = "BORDERLINE"
        elif abs(closest) < sdc:
            label = "stable, near the edge (the closest seed %s, seed SD %s)" % (s_(closest, k1 + 1), f_(sdc, k1 + 1))
        else:
            label = "stable"
        reads.append("%s: %d of %d, 20,000 %s, %s" % (name, held, len(cs), "yes" if hb else "no", label))
        flags.append((name, held, hb, stable, label))
    return cells, "; ".join(reads), flags


def map_boot(diffs, seed, n):
    rr = random.Random(seed).randrange
    x = np.asarray(diffs, dtype=float)
    m = len(x)
    idx = np.empty((n, m), dtype=np.int32)
    for k in range(n):
        idx[k] = [rr(m) for _ in range(m)]
    return bounds(x[idx].mean(axis=1))


# ---------------------------------------------------------------- main
def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    t_start = time.time()
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    base = arg("--dir", os.path.join("replays", "study", "gold-v17-2026-11-14"))
    cfile = arg("--compare", first_existing([os.path.join("..", "..", "..", "replays", "arena", "v17", "gold", "upload-03", "checks", "arena-compare.json"),
                                             os.path.join("replays", "arena", "v17", "gold", "upload-03", "checks", "arena-compare.json")]))
    kite = arg("--kite", first_existing([os.path.join("..", "..", "..", "replays", "study", "replay-proxy-2026-11-14", "kite-sim.csv"),
                                         os.path.join("replays", "study", "replay-proxy-2026-11-14", "kite-sim.csv")]))
    print("# The robustness of the arena readings: v17's 270 Gold placement games beside v16's 270 (robustness.py)")
    print()
    inputs = [os.path.join("probe-%s" % n, f) for n in NAMES for f in ("turns.csv", "waves.csv")] + ["proxy.csv", "answers-v16.csv"] + [
        os.path.join("local-%s-vs-%s" % (bot, opp), f) for opp in ("v16", "rival1") for bot in NAMES for f in ("turns.csv", "games.csv")]
    for f in inputs:
        print("input %s sha256 %s" % (f.replace("\\", "/"), sha(os.path.join(base, f))))
    print("input %s sha256 %s" % (cfile.replace("\\", "/"), sha(cfile)))
    print("input %s sha256 %s" % (kite.replace("\\", "/"), sha(kite)))

    data = load_arena(base)
    a, b = data["v16"], data["v17"]
    na, nb = len(a), len(b)
    groups = {n: [[i for i, g in enumerate(data[n]) if g["upload"] == u] for u in (1, 2, 3)] for n in NAMES}
    assert na == nb == 270 and all(len(x) == 90 for n in NAMES for x in groups[n])
    for n in NAMES:
        assert all(g["pts"] == g["won"] for g in data[n]), "a game with equal ranks"
    print()
    print("data: %s; v16 %d games, v17 %d; three placements of 90 games each (uploads 1-3 = agents %s and %s)" % (
        base, na, nb, "/".join(str(data["v16"][g[0]]["agent"]) for g in groups["v16"]), "/".join(str(data["v17"][g[0]]["agent"]) for g in groups["v17"])))
    print("game order: sorted by game id = the manifests' order = the first round's order (asserted), so the game-level draws reproduce its intervals")

    arr = {m.key: (arrays(m, a), arrays(m, b)) for m in MEASURES}
    pv, pse = {}, {}
    for m in MEASURES:
        A, B = arr[m.key]
        pv[m.key] = ([value(m, A, np.array(g)) for g in groups["v16"]], [value(m, B, np.array(g)) for g in groups["v17"]])
        pse[m.key] = ([place_se(m, A, np.array(g)) for g in groups["v16"]], [place_se(m, B, np.array(g)) for g in groups["v17"]])

    # ------------------------------------------------ the adjusted step's design (hp.py), for check 2
    ha, hb_ = [g["hp"] for g in a], [g["hp"] for g in b]
    early = [v for v in ha + hb_ if v["firstT"] is not None and v["firstT"] < 50]
    fill = statistics.fmean([v["firstDist"] for v in early])
    X, y49, y99 = hpm.design(ha + hb_, fill)
    Y = np.column_stack((y49, y99))
    beta_full = np.linalg.lstsq(X, Y, rcond=None)[0]

    # ------------------------------------------------ the bootstraps
    print()
    print("Running the bootstraps (game level at seeds 1-20 and 20,000 at seed 1, two-level; the regression refitted on each) ...", file=sys.stderr)
    seedb = {m.key: [] for m in MEASURES}
    seedb["adj0-49"], seedb["adj0-99"] = [], []
    for s in SEEDS:
        ia, ib = game_draws(s, BOOT, na, nb)
        for m in MEASURES:
            seedb[m.key].append(bounds(boot_diffs(m, arr[m.key][0], arr[m.key][1], ia, ib)))
        dd = dummy_boot(X, Y, ia, ib, na)
        seedb["adj0-49"].append(bounds(dd[:, 0]))
        seedb["adj0-99"].append(bounds(dd[:, 1]))
    ia, ib = game_draws(1, BIG, na, nb)
    big = {m.key: bounds(boot_diffs(m, arr[m.key][0], arr[m.key][1], ia, ib)) for m in MEASURES}
    dd = dummy_boot(X, Y, ia, ib, na)
    big["adj0-49"], big["adj0-99"] = bounds(dd[:, 0]), bounds(dd[:, 1])
    del ia, ib
    ia2, ib2 = two_level_draws(1, BOOT, groups["v16"], groups["v17"])
    two = {m.key: bounds(boot_diffs(m, arr[m.key][0], arr[m.key][1], ia2, ib2)) for m in MEASURES}
    dd2 = dummy_boot(X, Y, ia2, ib2, na)
    two["adj0-49"], two["adj0-99"] = bounds(dd2[:, 0]), bounds(dd2[:, 1])

    step = {m.key: value(m, arr[m.key][1]) - value(m, arr[m.key][0]) for m in MEASURES}
    pstep = {m.key: statistics.fmean(pv[m.key][1]) - statistics.fmean(pv[m.key][0]) for m in MEASURES}
    game1 = {k: v[0] for k, v in seedb.items()}

    # ------------------------------------------------ the measures by placement
    print()
    print("## The headline measures by placement")
    print()
    print("| measure | v16: upload 1, 2, 3 | v17: upload 1, 2, 3 | v16 → v17 (270 games) | v17 less v16 (270 games) | difference of the placement means |")
    print("| --- | --- | --- | --- | --- | --- |")
    for m in MEASURES:
        k = m.digits
        v16, v17 = pv[m.key]
        print("| %s | %s | %s | %s → %s | %s | %s |" % (m.label, ", ".join(f_(x, k) for x in v16), ", ".join(f_(x, k) for x in v17),
                                                      f_(value(m, arr[m.key][0]), k), f_(value(m, arr[m.key][1]), k), s_(step[m.key], k), s_(pstep[m.key], k + 1)))
    print()
    print("(The per-game means weigh each placement's 90 games equally, so the two differences agree; for the ratios the placement level weighs "
          "the placements equally, the 270-game value by their denominators.)")

    # ------------------------------------------------ 1. permutation
    print()
    print("## 1. The exact placement-level permutation test (the six placement values, all 20 ways to call three of them v17)")
    print()
    print("| measure | v17 less v16, placement means | one-sided p (its own direction) | two-sided p | v17's three all beyond v16's three |")
    print("| --- | --- | --- | --- | --- |")
    permres = {}
    for m in MEASURES:
        v16, v17 = pv[m.key]
        obs, p1, p2 = perm(v16, v17)
        permres[m.key] = (obs, p1, p2)
        beyond = (min(v17) > max(v16)) if obs > 0 else (max(v17) < min(v16)) if obs < 0 else False
        print("| %s | %s | %.2f | %.2f | %s |" % (m.label, s_(obs, m.digits + 1), p1, p2, "yes" if beyond else "no"))
    print()
    print("With three placements a side the smallest one-sided p is 1/20 = 0.05 (v17's three all beyond v16's three) and the smallest two-sided p is 0.10.")

    # ------------------------------------------------ 2. two-level bootstrap
    print()
    print("## 2. The two-level bootstrap (placements, then games within them) beside the game-level one (2000 resamples, seed 1)")
    print()
    print("| measure | v17 less v16 (270 games) | game level, 95 % | the first round | two-level, 95 % | two-level width / game-level width | reading, game level → two-level |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for m in MEASURES:
        k = m.digits
        g1, tw = game1[m.key], two[m.key]
        mine = iv_(step[m.key], g1[0], g1[1], k)
        rep = "reproduced" if mine == m.first else "DIFFERS: %s" % m.first
        print("| %s | %s | %s..%s | %s | %s..%s | %.2f | %s → %s |" % (m.label, s_(step[m.key], k), s_(g1[0], k), s_(g1[1], k), rep, s_(tw[0], k), s_(tw[1], k),
                                                                     (tw[1] - tw[0]) / (g1[1] - g1[0]), plain_reading(m.key, *g1), plain_reading(m.key, *tw)))
    print()
    print("Readings: for HP to knights on turns 0-49 and 0-99 the README's rule (check 1) against the predictions -1.12 and -1.79; for the tripwire's measure "
          "its place against -2; for the rest whether the interval is off zero.")

    # ------------------------------------------------ 3. seed spread
    print()
    print("## 3. The seed spread of the game-level bootstrap (2000 resamples at each of the seeds 1-20; 20,000 at seed 1)")
    print()
    print("(The bounds over the seeds and at 20,000 carry one digit more than seed 1's, which the first round printed.)")
    print()
    print("| measure | seed 1 | lower bound over the 20 seeds | upper bound over the 20 seeds | 20,000 resamples | binary readings: seeds of 20 holding, 20,000 |")
    print("| --- | --- | --- | --- | --- | --- |")
    seedflags = {}
    for m in MEASURES:
        k = m.digits
        cells, reads, flags = seed_summary(seedb[m.key], big[m.key], m.key, k, step[m.key])
        seedflags[m.key] = flags
        print("| %s | %s..%s | %s | %s |" % (m.label, s_(game1[m.key][0], k), s_(game1[m.key][1], k), " | ".join(cells), reads))
    border = [(m.label, f[0]) for m in MEASURES for f in seedflags[m.key] if not f[3]]
    near = [(m.label, f[0]) for m in MEASURES for f in seedflags[m.key] if f[3] and f[4] != "stable"]
    print()
    print("Borderline readings (a reading that holds in some seeds and not in others, or where 20,000 resamples disagree with all 20 seeds): %s" % (
        "; ".join("%s: %s" % x for x in border) if border else "none"))
    print("Stable but near the edge (the seed closest to the threshold within one seed SD of it): %s" % (
        "; ".join("%s: %s" % x for x in near) if near else "none"))

    # ------------------------------------------------ 4. spread
    print()
    print("## 4. The between-placement spread within each version against the version difference")
    print()
    print("| measure | step (placement means) | v16's three: SD (span) | v17's three: SD (span) | from the games alone: SE of a placement value | Cochran's Q, 4 df (p) | placement t, 4 df (two-sided p) | |step| / larger SD | the v16 study's sentence (SD rule; span rule) |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    sp = {}
    for m in MEASURES:
        k = m.digits
        v16, v17 = pv[m.key]
        s16, s17 = pse[m.key]
        x = spread(v16, v17, s16, s17, pstep[m.key])
        sp[m.key] = x
        larger = max(x["sd16"], x["sd17"])
        print("| %s | %s | %s (%s) | %s (%s) | %s | %s (%s) | %s (%s) | %s | %s; %s |" % (
            m.label, s_(pstep[m.key], k + 1), f_(x["sd16"], k + 1), f_(x["sp16"], k + 1), f_(x["sd17"], k + 1), f_(x["sp17"], k + 1), f_(x["games"], k + 1),
            f_(x["q"], 2), f_(x["pq"], 3), s_(x["t"], 2), f_(x["pt"], 3), f_(abs(pstep[m.key]) / larger, 2) if larger > 0 else "inf",
            "not established (an SD reaches the step)" if x["sdrule"] else "the step exceeds both SDs",
            "a span reaches the step" if x["spanrule"] else "the step exceeds both spans"))
    edge = [m.label for m in MEASURES if max(sp[m.key]["sd16"], sp[m.key]["sd17"]) > 0 and
            0.9 <= abs(pstep[m.key]) / max(sp[m.key]["sd16"], sp[m.key]["sd17"]) <= 1.1]
    print()
    print("At the edge of the SD rule (|step| / the larger SD within 0.9-1.1): %s." % ("; ".join(edge) if edge else "none"))
    print("Cochran's Q compares the six placements' spread around their version's weighted mean with the SE each placement's 90 games give it; "
          "a small p says the placements differ by more than their games, the noise the game-level intervals do not hold. It is not computed "
          "where a placement value has SE 0 (every contact turn of a placement covered).")

    # ------------------------------------------------ 5. common opponents
    print()
    print("## 5. The step paired by common opponent (the same pseudo; each opponent weighs one; bootstrap over opponents, 2000, seed 1)")
    print()
    common = sorted({g["opp"] for g in a} & {g["opp"] for g in b})
    same_agent = len({(g["opp"], g["oppAgent"]) for g in a} & {(g["opp"], g["oppAgent"]) for g in b})
    ca = [g for g in a if g["opp"] in common]
    cb = [g for g in b if g["opp"] in common]
    print("Opponents met by both versions: %d (%d of them with the same agent); games against them: v16 %d, v17 %d; games per opponent: v16 median %s, v17 median %s" % (
        len(common), same_agent, len(ca), len(cb), statistics.median([sum(1 for g in a if g["opp"] == p) for p in common]),
        statistics.median([sum(1 for g in b if g["opp"] == p) for p in common])))
    CM = (("HP to knights, turns 0-49", "kd 0-49", 1.0, 2), ("HP to knights, turns 0-99", "kd 0-99", 1.0, 2), ("games won, %", "pts", 100.0, 1),
          ("queen deaths, %", "died", 100.0, 1))
    per = []
    lv16, lv17 = [], []
    for p in common:
        x16 = [g for g in a if g["opp"] == p]
        x17 = [g for g in b if g["opp"] == p]
        m16 = [statistics.fmean([float(g[key]) for g in x16]) for _, key, _, _ in CM]
        m17 = [statistics.fmean([float(g[key]) for g in x17]) for _, key, _, _ in CM]
        lv16.append(m16)
        lv17.append(m17)
        per.append(tuple(y - x for x, y in zip(m16, m17)))
    rnd = random.Random(1)
    bs = [[] for _ in CM]
    for _ in range(2000):
        smp = [per[rnd.randrange(len(per))] for _ in range(len(per))]
        for j in range(len(CM)):
            bs[j].append(statistics.fmean([x[j] for x in smp]))
    for x in bs:
        x.sort()
    print()
    print("| measure | v16, mean over the opponents | v17 | v17 less v16, each opponent weighs one (95 %) | the raw step on all 270 games (context) |")
    print("| --- | --- | --- | --- | --- |")
    common_res = {}
    for j, (label, key, sc, k) in enumerate(CM):
        mv16 = sc * statistics.fmean([x[j] for x in lv16])
        mv17 = sc * statistics.fmean([x[j] for x in lv17])
        md = sc * statistics.fmean([x[j] for x in per])
        lo, hi = sc * bs[j][50], sc * bs[j][1949]
        common_res[key] = (md, lo, hi)
        rk = {"kd 0-49": "kd0-49", "kd 0-99": "kd0-99", "pts": "won", "died": "died"}[key]
        print("| %s | %s | %s | %s | %s |" % (label, f_(mv16, k), f_(mv17, k), iv_(md, lo, hi, k), iv_(step[rk], game1[rk][0], game1[rk][1], k)))
    print()
    print("(results.txt, the same bootstrap: wins +10.8 points (-1.4..+22.8), deaths -10.5 points (-19.6..-2.0).)")

    # ------------------------------------------------ 6. the opponent's reaction
    print()
    print("## 6. The opponent's reaction after the first wave (its rows of waves.csv and turns.csv; v16's opponents → v17's)")
    print()
    rwin = (("0-24", 0, 25), ("25-49", 25, 50), ("50-99", 50, 100), ("100-249", 100, 250), ("the game", 0, 250))
    contiguity = 0
    for n in NAMES:
        d = os.path.join(base, "probe-" + n)
        waves = defaultdict(list)
        for w in res.read_cols(os.path.join(d, "waves.csv"), {"gid": int, "us": int, "t": int, "type": str, "barracks": int, "dist": int}):
            if w["us"] == 0:
                waves[w["gid"]].append(w)
        inc, last, cnt = {}, defaultdict(int), defaultdict(int)
        for r in res.read_cols(os.path.join(d, "turns.csv"), {"gid": int, "us": int, "t": int, "income": int}):
            if r["us"] == 0 and r["t"] in (50, 100, 150, 200):
                inc[(r["gid"], r["t"])] = r["income"]
            if r["us"] == 1:
                cnt[r["gid"]] += 1
                last[r["gid"]] = max(last[r["gid"]], r["t"])
        for g in data[n]:
            gid, L = g["gid"], g["length"]
            if not (cnt[gid] == L and last[gid] == L - 1):
                contiguity += 1
            ws = waves.get(gid, [])
            for name, lo, hi in rwin:
                g["oK " + name] = sum(1 for w in ws if w["type"] == "K" and lo <= w["t"] < hi)
                g["oKt " + name] = sum(w["barracks"] for w in ws if w["type"] == "K" and lo <= w["t"] < hi)
                g["oKd " + name] = sum(w["dist"] for w in ws if w["type"] == "K" and lo <= w["t"] < hi)
                g["played " + name] = max(0, min(L, hi) - lo)
            g["oKn 25-99"] = sum(1 for w in ws if w["type"] == "K" and 25 <= w["t"] < 100)
            g["oKd 25-99"] = sum(w["dist"] for w in ws if w["type"] == "K" and 25 <= w["t"] < 100)
            for typ, nm in (("G", "giant"), ("A", "archer")):
                g["o%s" % typ] = sum(1 for w in ws if w["type"] == typ)
                g["o%s any" % typ] = 100.0 if g["o%s" % typ] > 0 else 0.0
                g["o%s 100-249" % typ] = sum(1 for w in ws if w["type"] == typ and 100 <= w["t"] < 250)
            for t in (50, 100, 150, 200):
                g["oInc %d" % t] = inc.get((gid, t))
        assert all(g["oInc 50"] == g["oppIncome50"] and g["oInc 100"] == g["oppIncome100"] for g in data[n])
    print("Our rows are contiguous from turn 0 in every game (turns played in a window = the game's length clipped to it): %s" % ("yes" if contiguity == 0 else "NO (%d games)" % contiguity))
    print()
    print("| measure | v16's opponents → v17's | v17's less v16's (95 %) |")
    print("| --- | --- | --- |")

    def mean_row(label, key, digits, scale=1.0):
        out = res.iv([g[key] for g in a], [g[key] for g in b], digits, scale)
        print("| %s | %s |" % (label, out))

    def ratio_row(label, num, den, digits, scale):
        st = cov.stat_of("ratio", (num, den), scale)
        lo, hi = cov.boot_diff(a, b, "ratio", (num, den), scale)
        print("| %s | %s → %s | %s (%s..%s) |" % (label, f_(st(a), digits), f_(st(b), digits), s_(st(b) - st(a), digits), s_(lo, digits), s_(hi, digits)))

    print("| **Turns played** | | |")
    for name, _, _ in rwin[1:]:
        mean_row("turns played, %s, a game" % (name if name == "the game" else "turns " + name), "played " + name, 1)
    print("| **Knight releases (a release: a turn on which one or more of its knight barracks start training)** | | |")
    for name, _, _ in rwin:
        mean_row("knight releases, turns %s, a game" % name, "oK " + name, 2)
        ratio_row("... per 100 turns played", "oK " + name, "played " + name, 2, 100)
    print("| **Knight trainings (the releases' barracks; 4 knights each)** | | |")
    for name, _, _ in rwin:
        mean_row("knight trainings, turns %s, a game" % name, "oKt " + name, 2)
        ratio_row("... per 100 turns played", "oKt " + name, "played " + name, 2, 100)
    print("| **Giants and archers** | | |")
    for typ, nm, art in (("G", "giant", "a"), ("A", "archer", "an")):
        mean_row("%s releases, the game" % nm, "o%s" % typ, 2)
        ratio_row("... per 100 turns played", "o%s" % typ, "played the game", 3, 100)
        mean_row("... on turns 100-249", "o%s 100-249" % typ, 2)
        mean_row("games with %s %s release, %%" % (art, nm), "o%s any" % typ, 1)
    print("| **The knights' release distance (the releasing barracks to our queen), a release** | | |")
    ratio_row("knight releases on turns 0-24", "oKd 0-24", "oK 0-24", 0, 1)
    ratio_row("knight releases on turns 25-99", "oKd 25-99", "oKn 25-99", 0, 1)
    ratio_row("knight releases on turns 100-249", "oKd 100-249", "oK 100-249", 0, 1)
    print("| **The opponent's income (its row at the turn; the games that reach it)** | | |")
    for t in (50, 100, 150, 200):
        mean_row("income at turn %d%s" % (t, " (results.txt's row)" if t in (50, 100) else ""), "oInc %d" % t, 2)
    print()
    print("Games reaching turn 150 / 200: v16 %d / %d, v17 %d / %d." % (
        sum(1 for g in a if g["oInc 150"] is not None), sum(1 for g in a if g["oInc 200"] is not None),
        sum(1 for g in b if g["oInc 150"] is not None), sum(1 for g in b if g["oInc 200"] is not None)))

    # ------------------------------------------------ 7. the rating model
    print()
    print("## 7. The rating model as P1 states it, and the end-to-end calibration")
    print()
    gold = json.load(open(cfile, encoding="utf-8"))["leagues"]["gold"]
    ver = gold["verdict"]
    pdiff, pse_ = ver["perfDiff"], ver["perfDiffSe"]
    z_perf = pdiff / pse_
    p_one = 0.5 * math.erfc(z_perf / math.sqrt(2.0))
    print("- P1's verdict (leagues.gold.verdict): %s (%s); placement-mean step %+.2f against -M = %.2f; performance step %+.2f +- %.2f (SE), "
          "95 %% normal %+.2f..%+.2f, z %+.2f, one-sided p %.3f" % (ver["decision"], ver["why"], ver["meanDiff"], -ver["M"], pdiff, pse_,
                                                                   pdiff - 1.96 * pse_, pdiff + 1.96 * pse_, z_perf, p_one))
    sc16, sc17 = gold["labels"]["v16"]["placementScores"], gold["labels"]["v17"]["placementScores"]
    sc_obs, sc_p1, sc_p2 = perm(sc16, sc17)
    scsd16, scsd17 = statistics.stdev(sc16), statistics.stdev(sc17)
    pooled = math.sqrt((scsd16 ** 2 + scsd17 ** 2) / 2)
    tsc = sc_obs / (pooled * math.sqrt(2.0 / 3.0))
    print("- the placement scores: v16 %s, v17 %s; step %+.2f; exact permutation one-sided p %.2f, two-sided %.2f (v17's three all above v16's: %s); "
          "SD within v16 %.2f, v17 %.2f; placement t %+.2f, 4 df, two-sided p %.3f" % (
              ", ".join("%.2f" % x for x in sc16), ", ".join("%.2f" % x for x in sc17), sc_obs, sc_p1, sc_p2, "yes" if min(sc17) > max(sc16) else "no",
              scsd16, scsd17, tsc, t4_two_sided(tsc)))
    up = {u["agent"]: u for u in gold["uploads"]}
    pr16 = [up[ag]["performance"] for ag in (6881398, 6881967, 6882053)]
    pr17 = [up[ag]["performance"] for ag in (6882833, 6882862, 6882887)]
    obs_r, q1, q2 = perm(pr16, pr17)
    print("- the per-upload performance ratings: v16 %s, v17 %s; step of the means %+.2f; exact permutation one-sided p %.2f, two-sided %.2f "
          "(v17's lowest %.2f against v16's highest %.2f)" % (", ".join("%.2f" % x for x in pr16), ", ".join("%.2f" % x for x in pr17), obs_r, q1, q2, min(pr17), max(pr16)))
    noise = gold["noise"]
    sd_m = ver["M"] / 2.0
    sd_own = noise["pooledSd"]
    print("- the placement noise: the M P1 uses %.2f (%s, borrowed from %s) is 2 SD, so a placement score's SD is %.2f and the SE of a three-a-side "
          "step %.2f; Gold's own pooled SD %.2f (%d df) gives %.2f" % (
              ver["M"], "decided %s" % noise["borrowed"]["decided"], noise["borrowed"]["from"], sd_m, sd_m * math.sqrt(2.0 / 3.0), sd_own, noise["df"],
              sd_own * math.sqrt(2.0 / 3.0)))
    print()
    xs, ys = [p[0] for p in FIVE], [p[1] for p in FIVE]
    slope = sum(x * y for x, y in FIVE) / sum(x * x for x in xs)
    print("The end-to-end calibration (an inference on five points; the price %.2f rating points per HP saved on turns 0-99 is the experiment's, "
          "the mean of v12's 0.69 and v13's 0.65; the least-squares slope through the origin of the five steps is %.2f, context):" % (PRICE, -slope))
    print()
    print("| HP step on turns 0-99 used | HP | expected rating step at %.2f | arena performance step %+.2f +- %.2f: z | arena placement-mean step %+.2f: z (SE %.2f by M; %.2f by Gold's own SD) |" % (
        PRICE, pdiff, pse_, ver["meanDiff"], sd_m * math.sqrt(2.0 / 3.0), sd_own * math.sqrt(2.0 / 3.0)))
    print("| --- | --- | --- | --- | --- |")
    prox = list(csv.DictReader(open(os.path.join(base, "proxy.csv"), encoding="utf-8")))
    byp = defaultdict(dict)
    for r in prox:
        byp[int(r["gid"])][r["bot"]] = r
    paired = {g: d for g, d in byp.items() if "v16" in d and "v17" in d}
    pver = {g: d["v16"]["version"] for g, d in paired.items()}

    def half(vs, key, lo_, hi_, gids=None):
        gs = sorted(g for g in paired if pver[g] in vs and (gids is None or g in gids))
        return hpm.nsd([hpm.psum(paired[g]["v17"], key, lo_, hi_) - hpm.psum(paired[g]["v16"], key, lo_, hi_) for g in gs])

    hr17 = half(("v17",), "kd", 0, 100)
    hrb = half(("v16", "v17"), "kd", 0, 100)
    rows7 = (("the proxy's prediction (1,368 scripts of v11-v16; the experiment's)", -1.79), ("the half-real step on v17's 269 scripts", hr17[1]),
             ("the half-real step on both script sets (535)", hrb[1]), ("the raw arena step (270 games a side)", step["kd0-99"]))
    for label, hpst in rows7:
        e = -PRICE * hpst
        print("| %s | %+.2f | %+.2f | %+.2f | %+.2f; %+.2f |" % (label, hpst, e, (pdiff - e) / pse_, (ver["meanDiff"] - e) / (sd_m * math.sqrt(2.0 / 3.0)),
                                                               (ver["meanDiff"] - e) / (sd_own * math.sqrt(2.0 / 3.0))))
    print()
    print("- read backwards at the same price: the arena's performance step %+.2f is %.2f HP saved on turns 0-99, its placement-mean step %+.2f is %.2f HP "
          "(the raw arena HP step %+.2f, the half-real %+.2f)" % (pdiff, pdiff / PRICE, ver["meanDiff"], ver["meanDiff"] / PRICE, step["kd0-99"], hr17[1]))

    # ------------------------------------------------ 8. the placebo window on the proxy
    print()
    print("## 8. The placebo window, turns 0-24, on the proxy (proxy.csv, the phase from turn 0: kd0, c0)")
    print()
    print("| scripts | n | bot v16, kd 0-24 | bot v17, kd 0-24 | half-real step, kd 0-24 (+- 1.96 SE) | ... contact turns 0-24 | for scale: the step on kd 25-49 |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for label, vs in (("v17's placements (recorded v17 less the proxy's v16)", ("v17",)), ("v16's placements (the proxy's v17 less recorded v16)", ("v16",)),
                      ("both", ("v16", "v17"))):
        gs = sorted(g for g in paired if pver[g] in vs)
        n0, m0, h0 = half(vs, "kd", 0, 25)
        _, mc, hc = half(vs, "c", 0, 25)
        _, m25, h25 = half(vs, "kd", 25, 50)
        print("| %s | %d | %.2f | %.2f | %+.2f +- %.2f (%+.2f..%+.2f) | %+.2f +- %.2f | %+.2f +- %.2f |" % (
            label, n0, statistics.fmean([hpm.psum(paired[g]["v16"], "kd", 0, 25) for g in gs]), statistics.fmean([hpm.psum(paired[g]["v17"], "kd", 0, 25) for g in gs]),
            m0, h0, m0 - h0, m0 + h0, mc, hc, m25, h25))
    s17 = sorted(g for g in paired if pver[g] == "v17")
    s16 = sorted(g for g in paired if pver[g] == "v16")
    print()
    print("The field term on turns 0-24 (the same bot on v17's scripts less on v16's; unpaired, +- 1.96 SE):")
    for bot in NAMES:
        n1, m1, h1 = hpm.nsd([hpm.psum(paired[g][bot], "kd", 0, 25) for g in s17])
        n2, m2, h2 = hpm.nsd([hpm.psum(paired[g][bot], "kd", 0, 25) for g in s16])
        print("- bot %s: %.2f on v17's scripts, %.2f on v16's: %+.2f +- %.2f" % (bot, m1, m2, m1 - m2, math.sqrt(h1 ** 2 + h2 ** 2)))
    rec = statistics.fmean([hpm.psum(paired[g]["v17"], "kd", 0, 25) for g in s17]) - statistics.fmean([hpm.psum(paired[g]["v16"], "kd", 0, 25) for g in s16])
    print("- recorded v17 less recorded v16 on the proxy's scripts %+.2f = half-real %+.2f + field (bot v16) %+.2f" % (
        rec, half(("v17",), "kd", 0, 25)[1], rec - half(("v17",), "kd", 0, 25)[1]))
    ks = defaultdict(dict)
    for r in csv.DictReader(open(kite, encoding="utf-8")):
        ks[int(r["gid"])][r["bot"]] = r
    arm = "current?KITE_SIM=3"
    kp = [g for g, d in ks.items() if "v16" in d and arm in d]
    n_, m_, h_ = hpm.nsd([hpm.psum(ks[g][arm], "kd", 0, 25) - hpm.psum(ks[g]["v16"], "kd", 0, 25) for g in kp])
    n2_, m2_, h2_ = hpm.nsd([hpm.psum(ks[g][arm], "kd", 0, 25) - hpm.psum(ks[g]["v16"], "kd", 0, 25) for g in kp if ks[g]["v16"]["version"] == "v16"])
    print("- the prediction's file (%s less v16, paired by script): all %d Gold scripts of v11-v16 %+.2f +- %.2f; v16's %d %+.2f +- %.2f (the README: -0.01)" % (
        arm, n_, m_, h_, n2_, m2_, h2_))
    print("- the raw arena step on turns 0-24 (section 2): %s" % iv_(step["kd0-24"], game1["kd0-24"][0], game1["kd0-24"][1], 2))

    # ------------------------------------------------ 9. the other checks
    print()
    print("## 9. The robustness of the README's checks 2, 3, 4, 6 and 8 (for the closing table)")
    print()
    print("### Check 2: the adjusted step (hp.py's regression: the v17 dummy with the first wave, the rating, the starting HP and the seat held)")
    print()
    print("| outcome | v17 dummy | game level, seed 1 (the first round) | lower bound over seeds 1-20 | upper bound over seeds 1-20 | 20,000 | two-level | readings: game level; two-level | seeds: consistent / direction shown, of 20; 20,000 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    first2 = {"adj0-49": "-2.08..+0.57", "adj0-99": "-3.14..+0.15"}
    adjres = {}
    for j, (key, pk) in enumerate((("adj0-49", "kd0-49"), ("adj0-99", "kd0-99"))):
        d1 = float(beta_full[1, j])
        lo1, hi1 = seedb[key][0]
        los, his = [x[0] for x in seedb[key]], [x[1] for x in seedb[key]]
        p = PRED[pk]
        cons = sum(1 for lo, hi in seedb[key] if lo <= p <= hi)
        dirs = sum(1 for lo, hi in seedb[key] if hi < 0)
        closest = min(his) if dirs == 0 else max(his)
        near = "the closest seed's upper bound %+.3f, seed SD %.3f: %s" % (
            closest, statistics.stdev(his), "near the edge" if (dirs in (0, len(his)) and abs(closest) < statistics.stdev(his)) else
            ("BORDERLINE" if 0 < dirs < len(his) else "not near the edge"))
        mine = "%+.2f..%+.2f" % (lo1, hi1)
        adjres[key] = (d1, lo1, hi1, two[key], cons, dirs, big[key], near)
        print("| HP to knights, turns %s | %+.2f | %s (%s) | %+.2f..%+.2f | %+.2f..%+.2f | %+.2f..%+.2f | %+.2f..%+.2f | %s; %s | %d / %d; %s / %s; direction shown: %s |" % (
            pk[2:], d1, mine, "reproduced" if mine == first2[key] else "DIFFERS: " + first2[key], min(los), max(los), min(his), max(his), big[key][0], big[key][1],
            two[key][0], two[key][1], short_reading(lo1, hi1, p), short_reading(two[key][0], two[key][1], p), cons, dirs,
            "yes" if big[key][0] <= p <= big[key][1] else "no", "yes" if big[key][1] < 0 else "no", near))
    Xc = np.delete(X, 1, axis=1)
    resid = Y - Xc @ np.linalg.lstsq(Xc, Y, rcond=None)[0]
    print()
    print("Placement level: the residuals of the covariates-only fit (the v17 dummy left out), averaged within each placement, under the permutation:")
    adjperm = {}
    for j, pk in enumerate(("0-49", "0-99")):
        e16 = [float(resid[np.array(g), j].mean()) for g in groups["v16"]]
        e17 = [float(resid[na + np.array(g), j].mean()) for g in groups["v17"]]
        obs, p1, p2 = perm(e16, e17)
        adjperm[pk] = (obs, p1, p2, e16, e17)
        print("- turns %s: v16 %s, v17 %s; step of the adjusted placement means %+.2f; one-sided p %.2f, two-sided %.2f; SD within v16 %.2f, v17 %.2f" % (
            pk, ", ".join("%+.2f" % x for x in e16), ", ".join("%+.2f" % x for x in e17), obs, p1, p2, statistics.stdev(e16), statistics.stdev(e17)))

    print()
    print("### Check 3: the half-real step by placement, and a bootstrap over scripts")
    print()
    print("| scripts | n | kd 0-49 (+- 1.96 SE) | kd 0-99 (+- 1.96 SE) |")
    print("| --- | --- | --- | --- |")
    hstep = {}
    for vs in NAMES:
        for u in ("01", "02", "03"):
            gids = {g for g in paired if pver[g] == vs and paired[g]["v16"]["upload"] == u}
            n49, m49, h49 = half((vs,), "kd", 0, 50, gids)
            n99, m99, h99 = half((vs,), "kd", 0, 100, gids)
            hstep[(vs, u)] = (m49, h49 / 1.96, m99, h99 / 1.96)
            print("| %s's upload %s | %d | %+.2f +- %.2f | %+.2f +- %.2f |" % (vs, u, n49, m49, h49, m99, h99))
    hq = {}
    for j, key in ((0, "kd0-49"), (2, "kd0-99")):
        parts = []
        qtot = 0.0
        for vs in NAMES:
            vals = [hstep[(vs, u)][j] for u in ("01", "02", "03")]
            ses = [hstep[(vs, u)][j + 1] for u in ("01", "02", "03")]
            q = cochran(vals, ses)
            qtot += q
            parts.append("%s's three SD %.2f (one placement's SE %.2f)" % (vs, statistics.stdev(vals), statistics.fmean(ses)))
        neg = sum(1 for k_ in hstep if hstep[k_][j] < 0)
        hq[key] = (neg, qtot, chi2_4_sf(qtot))
        print("- %s: %s; Cochran's Q %.2f, 4 df, p %.3f; negative in %d of the 6 placements" % (key, "; ".join(parts), qtot, chi2_4_sf(qtot), neg))
    print()
    print("A percentile bootstrap over v17's 269 scripts in place of the normal interval (random.Random(s); 2000 resamples at seeds 1-20, 20,000 at seed 1):")
    print()
    print("| measure | half-real step (+- 1.96 SE) | seed 1 | lower bound over seeds 1-20 | upper bound over seeds 1-20 | 20,000 | holds the 1,368-row prediction: seeds of 20, 20,000 | holds the 266-row prediction | off zero |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    hboot = {}
    for key, lo_, hi_ in (("kd0-49", 0, 50), ("kd0-99", 0, 100)):
        x = np.array([hpm.psum(paired[g]["v17"], "kd", lo_, hi_) - hpm.psum(paired[g]["v16"], "kd", lo_, hi_) for g in s17], dtype=float)
        n_, m_, h_ = hpm.nsd(list(x))
        sb = [map_boot(x, s, BOOT) for s in SEEDS]
        bg = map_boot(x, 1, BIG)
        pa, pb = PRED_ROWS[key][0][0], PRED_ROWS[key][1][0]
        cells = []
        for p in (pa, pb):
            cells.append("%d, %s (normal: %s)" % (sum(1 for lo, hi in sb if lo <= p <= hi), "yes" if bg[0] <= p <= bg[1] else "no", "yes" if m_ - h_ <= p <= m_ + h_ else "no"))
        off = "%d, %s" % (sum(1 for lo, hi in sb if hi < 0 or lo > 0), "yes" if (bg[1] < 0 or bg[0] > 0) else "no")
        hboot[key] = (m_, h_, sb, bg)
        print("| %s | %+.2f +- %.2f | %+.2f..%+.2f | %+.2f..%+.2f | %+.2f..%+.2f | %+.2f..%+.2f | %s | %s | %s |" % (
            key, m_, h_, sb[0][0], sb[0][1], min(x_[0] for x_ in sb), max(x_[0] for x_ in sb), min(x_[1] for x_ in sb), max(x_[1] for x_ in sb), bg[0], bg[1],
            cells[0], cells[1], off))

    print()
    print("### Check 4: V1 identity by placement (each bot on its own version's scripts)")
    print()
    v1 = {}
    for vs in NAMES:
        cells = []
        for u in ("01", "02", "03"):
            own = [byp[g][vs] for g in byp if vs in byp[g] and byp[g][vs]["version"] == vs and byp[g][vs]["upload"] == u]
            ld = sum(1 for r in own if int(r["lineDiffs"]) > 0)
            dv = sum(1 for r in own if int(r["diverge"]) >= 0)
            v1[(vs, u)] = (len(own), ld, dv)
            cells.append("upload %s: %d scripts, line differences in %d, the opponent diverges in %d" % (u, len(own), ld, dv))
        print("- bot %s on %s's scripts: %s" % (vs, vs, "; ".join(cells)))

    print()
    print("### Check 6: the footprint by placement (v16's answers on v17's recorded games; answers-v16.csv joined with probe-v17's k250)")
    print()
    k250 = {}
    for r in res.read_cols(os.path.join(base, "probe-v17", "turns.csv"), {"gid": int, "us": int, "t": int, "k250": int}):
        if r["us"] == 1:
            k250[(r["gid"], r["t"])] = r["k250"]
    upl = {g["gid"]: g["upload"] for g in b}
    fp = defaultdict(lambda: [0, 0, 0, 0])   # turns, contact turns, differing turns, differing turns on contact turns
    with open(os.path.join(base, "answers-v16.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            gid, t = int(r["gid"]), int(r["t"])
            u = upl[gid]
            c = k250[(gid, t)] > 0
            dif = r["same"] != "1"
            x = fp[u]
            x[0] += 1
            x[1] += c
            x[2] += dif
            x[3] += dif and c
    print("| v17's upload | turns compared | contact turns | differing turns | of them on contact turns | differing rate on contact turns |")
    print("| --- | --- | --- | --- | --- | --- |")
    for u in (1, 2, 3):
        t_, c_, d_, dc_ = fp[u]
        print("| %d | %d | %d | %d | %d (%.1f %%) | %.1f %% |" % (u, t_, c_, d_, dc_, 100.0 * dc_ / d_, 100.0 * dc_ / c_))
    tot = [sum(fp[u][i] for u in (1, 2, 3)) for i in range(4)]
    print("| all | %d | %d | %d | %d (%.1f %%) | %.1f %% |" % (tot[0], tot[1], tot[2], tot[3], 100.0 * tot[3] / tot[2], 100.0 * tot[3] / tot[1]))

    print()
    print("### Check 8: the local column, per map (both seats averaged first, 200 maps); +- 1.96 SE as the first round, and a bootstrap over maps")
    print()
    print("| opponent | measure | v16 → v17 | v17 less v16 (+- 1.96 SE over maps) | map bootstrap, seed 1 | lower bound over seeds 1-20 | upper bound over seeds 1-20 | 20,000 | off zero: normal; seeds of 20; 20,000 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    local = {}
    for opp in ("v16", "rival1"):
        per_bot = {}
        for bot in NAMES:
            d = os.path.join(base, "local-%s-vs-%s" % (bot, opp))
            ours, _ = hpm.read_turns(os.path.join(d, "turns.csv"))
            rr_, bad = res.load_local(d)
            assert bad == 0 and set(ours) == set(rr_)
            per_bot[bot] = {gid: {"kd0-49": sum(r[2] for r in rs if r[0] < 50), "kd0-99": sum(r[2] for r in rs if r[0] < 100), "died": 100.0 * rr_[gid]["died"],
                                  "S": rr_[gid]["S"], "seed": rr_[gid]["seed"]} for gid, rs in ours.items()}
        gids = sorted(set(per_bot["v16"]) & set(per_bot["v17"]))
        for key, label, k in (("kd0-49", "HP to knights, turns 0-49", 2), ("kd0-99", "HP to knights, turns 0-99", 2), ("died", "queen deaths, %", 1), ("S", "S", 3)):
            bymap = defaultdict(list)
            lv = defaultdict(list)
            for gid in gids:
                bymap[per_bot["v17"][gid]["seed"]].append(per_bot["v17"][gid][key] - per_bot["v16"][gid][key])
                lv["v16"].append(per_bot["v16"][gid][key])
                lv["v17"].append(per_bot["v17"][gid][key])
            diffs = [statistics.fmean(x) for s_k, x in sorted(bymap.items()) if len(x) == 2]
            n_, m_, h_ = hpm.nsd(diffs)
            sb = [map_boot(diffs, s, BOOT) for s in SEEDS]
            bg = map_boot(diffs, 1, BIG)
            offn = (m_ + h_ < 0) or (m_ - h_ > 0)
            offs = sum(1 for lo, hi in sb if hi < 0 or lo > 0)
            offb = bg[1] < 0 or bg[0] > 0
            local[(opp, key)] = (m_, h_, offn, offs, offb, bg)
            print("| %s | %s | %s → %s | %s +- %s | %s..%s | %s..%s | %s..%s | %s..%s | %s; %d; %s |" % (
                opp, label, f_(statistics.fmean(lv["v16"]), k), f_(statistics.fmean(lv["v17"]), k), s_(m_, k), f_(h_, k), s_(sb[0][0], k), s_(sb[0][1], k),
                s_(min(x[0] for x in sb), k), s_(max(x[0] for x in sb), k), s_(min(x[1] for x in sb), k), s_(max(x[1] for x in sb), k), s_(bg[0], k), s_(bg[1], k),
                "yes" if offn else "no", offs, "yes" if offb else "no"))
    print()
    print("(The mirror: v16 against v16 scores 1/2 on every map, so S's step against v16 is v17's S less 0.5.)")

    # ------------------------------------------------ the closing table
    print()
    print("## The README's checks 1-8: the reading under the README's rule, its placement-level and its seed robustness")
    print()
    print("| README check | reading under the README's rule (the first round's, reproduced here) | placement level | seeds |")
    print("| --- | --- | --- | --- |")

    def pl(key):
        obs, p1, p2 = permres[key]
        m = MBY[key]
        tw = two[key]
        larger = max(sp[key]["sd16"], sp[key]["sd17"])
        return "%s: permutation one-sided p %.2f (two-sided %.2f); two-level %s..%s (%s); SD rule: %s (|step| / larger SD %s)" % (
            m.label, p1, p2, s_(tw[0], m.digits), s_(tw[1], m.digits), plain_reading(key, *tw),
            "not established" if sp[key]["sdrule"] else "step beyond both SDs", f_(abs(pstep[key]) / larger, 2) if larger > 0 else "inf")

    def sd(key):
        m = MBY[key]
        return "%s: %s" % (m.label, "; ".join("%s %d of 20, 20,000 %s (%s)" % (name, held, "yes" if hb else "no", label)
                                              for name, held, hb, st, label in seedflags[key]))

    r1 = "; ".join("HP to knights, turns %s %s: %s" % (k[2:], iv_(step[k], game1[k][0], game1[k][1], 2), short_reading(game1[k][0], game1[k][1], PRED[k]))
                   for k in ("kd0-49", "kd0-99"))
    print("| 1. the raw arena step | %s | %s | %s |" % (r1, "; ".join(pl(k) for k in ("kd0-49", "kd0-99")), "; ".join(sd(k) for k in ("kd0-49", "kd0-99"))))
    r2 = "; ".join("turns %s %+.2f (%+.2f..%+.2f): %s" % (pk[2:], adjres[k][0], adjres[k][1], adjres[k][2], short_reading(adjres[k][1], adjres[k][2], PRED[pk]))
                   for k, pk in (("adj0-49", "kd0-49"), ("adj0-99", "kd0-99")))
    p2_ = "; ".join("turns %s: residual placement means' permutation one-sided p %.2f (two-sided %.2f); two-level %+.2f..%+.2f (%s)" % (
        pk[2:], adjperm[pk[2:]][1], adjperm[pk[2:]][2], adjres[k][3][0], adjres[k][3][1], short_reading(adjres[k][3][0], adjres[k][3][1], PRED[pk]))
                    for k, pk in (("adj0-49", "kd0-49"), ("adj0-99", "kd0-99")))
    s2_ = "; ".join("turns %s: consistent %d of 20, direction shown %d of 20 (%s); 20,000 %+.2f..%+.2f (%s)" % (
        pk[2:], adjres[k][4], adjres[k][5], adjres[k][7], adjres[k][6][0], adjres[k][6][1], short_reading(adjres[k][6][0], adjres[k][6][1], PRED[pk]))
                    for k, pk in (("adj0-49", "kd0-49"), ("adj0-99", "kd0-99")))
    print("| 2. the adjusted step | %s | %s | %s |" % (r2, p2_, s2_))
    def against(key, row):
        m_, h_ = hboot[key][0], hboot[key][1]
        p_, ph_ = PRED_ROWS[key][row]
        z = (m_ - p_) / math.sqrt((h_ / 1.96) ** 2 + (ph_ / 1.96) ** 2)
        return "%s %+.2f (%s, z %+.2f)" % ("holds" if m_ - h_ <= p_ <= m_ + h_ else "lies off", p_, "1,368 scripts" if row == 0 else "v16's 266", z)

    r3 = "; ".join("%s on v17's 269 scripts %+.2f +- %.2f: the measured interval %s and %s" % (key, hboot[key][0], hboot[key][1], against(key, 0), against(key, 1))
                   for key in ("kd0-49", "kd0-99"))
    p3 = "; ".join("%s: negative in %d of 6 placements, Cochran's Q p %.3f" % (key, hq[key][0], hq[key][2]) for key in ("kd0-49", "kd0-99"))
    s3 = "; ".join("%s script bootstrap: holds %+.2f in %d of 20 seeds (20,000 %s), holds %+.2f in %d of 20 (20,000 %s)" % (
        key, PRED_ROWS[key][0][0], sum(1 for lo, hi in hboot[key][2] if lo <= PRED_ROWS[key][0][0] <= hi), "yes" if hboot[key][3][0] <= PRED_ROWS[key][0][0] <= hboot[key][3][1] else "no",
        PRED_ROWS[key][1][0], sum(1 for lo, hi in hboot[key][2] if lo <= PRED_ROWS[key][1][0] <= hi), "yes" if hboot[key][3][0] <= PRED_ROWS[key][1][0] <= hboot[key][3][1] else "no")
                   for key in ("kd0-49", "kd0-99"))
    print("| 3. the half-real step | %s | %s | %s |" % (r3, p3, s3))
    v1tot = sum(v1[k][0] for k in v1)
    v1bad = sum(v1[k][1] + v1[k][2] for k in v1)
    print("| 4. V1 identity | %d of %d scripts repeat every recorded command, the opponent never diverges | %s | deterministic, no resampling |" % (
        v1tot - sum(1 for k in v1 if v1[k][1] or v1[k][2]), v1tot,
        "line differences or divergences in %d scripts; per placement: %s" % (v1bad, ", ".join("%s/%s %d" % (k[0], k[1], v1[k][1] + v1[k][2]) for k in sorted(v1)))))
    c1 = game1["cov1"]
    print("| 5. the cover tripwire | covered share %s points %s: %s | %s | %s |" % (
        s_(step["cov1"], 2), "(%s..%s)" % (s_(c1[0], 2), s_(c1[1], 2)), "passes (the point estimate is above -2 and the interval lies above -2)" if step["cov1"] >= TRIP and c1[0] > TRIP else "see section 3",
        pl("cov1"), sd("cov1")))
    hpc = game1["hpc"]
    print("| 6. the mechanism | v16 differs on %d turns, %d of them contact turns (%.1f %%); HP a contact turn on turns 0-99 %s: %s | the differing turns on contact turns in each v17 placement: %s; %s | %s |" % (
        tot[2], tot[3], 100.0 * tot[3] / tot[2], iv_(step["hpc"], hpc[0], hpc[1], 3), plain_reading("hpc", *hpc),
        ", ".join("%.1f %%" % (100.0 * fp[u][3] / fp[u][2]) for u in (1, 2, 3)), pl("hpc"), sd("hpc")))
    print("| 7. the deaths and the results | deaths %s (%s), wins %s (%s); the rating model: performance %+.2f +- %.2f, %s | %s; %s; placement scores' permutation one-sided p %.2f, the per-upload performance ratings' %.2f | %s; %s |" % (
        iv_(step["died"], game1["died"][0], game1["died"][1], 1), plain_reading("died", *game1["died"]), iv_(step["won"], game1["won"][0], game1["won"][1], 1),
        plain_reading("won", *game1["won"]), pdiff, pse_, ver["decision"], pl("died"), pl("won"), sc_p1, q1, sd("died"), sd("won")))
    l8 = "; ".join("%s vs %s %+.*f +- %.*f" % (MBY.get(key, None).label if key in MBY else key, opp, 2 if key.startswith("kd") else (1 if key == "died" else 3), local[(opp, key)][0],
                                              2 if key.startswith("kd") else (1 if key == "died" else 3), local[(opp, key)][1])
                   for opp in ("v16", "rival1") for key in ("kd0-49", "died", "S"))
    s8 = "; ".join("%s vs %s: off zero normal %s, %d of 20 seeds, 20,000 %s" % (key, opp, "yes" if local[(opp, key)][2] else "no", local[(opp, key)][3], "yes" if local[(opp, key)][4] else "no")
                   for opp in ("v16", "rival1") for key in ("kd0-49", "kd0-99", "died", "S"))
    print("| 8. the local column | descriptive, the README sets no rule: %s | not applicable: local games have no placements (the unit is the map, both seats averaged) | %s |" % (l8, s8))
    print()
    print("elapsed %.0f s" % (time.time() - t_start), file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
