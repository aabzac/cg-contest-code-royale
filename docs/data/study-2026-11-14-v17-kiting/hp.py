"""v17's Gold games beside v16's (2026-11-14): the HP our queen loses and the replay proxy's forward check (README checks 1-4,
and the step placement by placement).

Input (all written by probe.sh beside this file; gitignored, under replays/study/gold-v17-2026-11-14):
  probe-v17/, probe-v16/   ArenaProbe's turns.csv and waves.csv (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java)
                           on the 270 placement games of each version (v17: agents 6882833, 6882862, 6882887; v16: 6881398,
                           6881967, 6882053); the placement games are those of the placement snapshots
                           docs/data/arena-<agent>-placement-2026-11-14.json, the opponent's rating, our seat and the upload
                           come from the manifests docs/data/arena-<agent>-games-2026-11-14.json (rawDirectory names the upload);
  proxy.csv, proxy.log     cgCounter (src/main/java/cr/tools/CgCounter.java, cr/referee/Counter.java) with the bots v16 and v17
                           on the scripts of both versions' placements;
  the proxy's prediction    ../../../replays/study/replay-proxy-2026-11-14/kite-sim.csv (or replays/...), read only to check that
                           bot v17 plays as the predicted arm current?KITE_SIM=3 on v16's scripts;
  the proxy study's matrix  ../../../replays/study/replay-proxy-2026-11-14/matrix.csv (v11-v16 on the Gold scripts of v11-v16),
                           context only: the earlier steps split by whose scripts they are measured on;
  local-<bot>-vs-<opp>/    the probe on local games (bot v17 and v16; opp v16, rival1, rival, field; 200 maps 1 + 397 k, both
                           seats; game id = seed * 10 + our seat), read only once probe-run.log lists local-v16-vs-field/turns.csv;
                           context for README check 8 (section 6), paired by game id, the interval over maps.

Definitions:
  kd, td           HP our queen loses on a turn to the enemy knights (the turn resolved with the enemy towers silenced) and to
                   the enemy towers (the enemy knights removed): ArenaProbe's columns, the same definition as cgCounter's;
  a window a-b     the turns a..b of the game (both ends included); "the game" is every recorded turn;
  a contact turn   an enemy knight within 250 of our queen before the turn (the probe's k250 > 0, cgCounter's c*);
  the first wave   the opponent's first KNIGHT release (waves.csv, the opponent's rows: a knight barracks that starts
                   training): its turn and its distance to our queen; "knights released before turn 50" counts 4 knights for
                   each knight barracks released on turns 0-49; a game with no knight release before turn 50 has the turn
                   capped at 50, an indicator, and the distance filled with the pooled mean (the indicator absorbs the fill);
  the starting HP  our queen's hp at turn 0; the seat is ours (0 or 1); the rating is the opponent's at the fetch.
  Uncertainty      check 1, 2 and 5: a bootstrap over games resampled within each version (2000 resamples, seed 1; the v16
                   study's boot_diff), 95 % percentile intervals of v17 less v16; the regression dummy is refitted on each
                   resample. Check 3: paired by script, mean +- 1.96 SE (normal over scripts), as the prediction.
  Readings (README, fixed before the traces): against the prediction p (-1.12 on turns 0-49, -1.79 on 0-99): "consistent" if
                   the 95 % interval holds p; "direction shown" if it lies below zero; "refuted" if it lies wholly above p.
                   More than one can hold; every one that holds is printed.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-14-v17-kiting/hp.py [--study <dir>] [--kite <kite-sim.csv>] [--matrix <matrix.csv>]
Default study dir: replays/study/gold-v17-2026-11-14. Output: stdout (hp.txt beside this file).
"""
import csv
import json
import math
import os
import random
import re
import statistics
import sys
from collections import defaultdict

import numpy as np

AGENTS = {"v16": (6881398, 6881967, 6882053), "v17": (6882833, 6882862, 6882887)}
NAMES = ("v16", "v17")
KD_WIN = (("0-24", 0, 25), ("25-49", 25, 50), ("0-49", 0, 50), ("50-99", 50, 100), ("0-99", 0, 100), ("100-149", 100, 150),
          ("150-199", 150, 200), ("200-249", 200, 250), ("the game", 0, 10 ** 6))
TD_WIN = (("0-49", 0, 50), ("0-99", 0, 100), ("the game", 0, 10 ** 6))
PRED = {"0-49": -1.12, "0-99": -1.79}
# The README's prediction rows (mean, 1.96 SE), paired by script on the proxy.
PRED_ROWS = {"all Gold scripts of v11-v16 (1,368)": {"n": 1368, "level": 7.50, "kd0-49": (-1.12, 0.22), "kd0-99": (-1.79, 0.33),
                                                      "kd50-99": (-0.67, 0.24), "c0-99": (-0.76, 0.23)},
             "v16's own placement games (266)": {"n": 266, "level": 8.15, "kd0-49": (-1.35, 0.58), "kd0-99": (-2.15, 0.79),
                                                 "kd50-99": (-0.80, 0.50), "c0-99": (-1.28, 0.53)}}
PH = (0, 25, 50, 75, 100, 150, 200)
PH_END = (25, 50, 75, 100, 150, 200, 250)
BINS = (("0-7", 0, 8), ("8-11", 8, 12), ("12-14", 12, 15), ("15-17", 15, 18), ("18-24", 18, 25), ("25 or later, or none", 25, 10 ** 6))
BOOT = 2000


def mean(xs):
    xs = list(xs)
    return sum(xs) / float(len(xs)) if xs else float("nan")


def boot_diff(a, b, stat, n=BOOT):
    """95 % interval of stat(b) - stat(a) over games resampled within each version (the v16 study's function)."""
    rnd = random.Random(1)
    xs = sorted(stat([b[rnd.randrange(len(b))] for _ in range(len(b))]) - stat([a[rnd.randrange(len(a))] for _ in range(len(a))]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n)]


def reading(lo, hi, p):
    out = []
    if lo <= p <= hi:
        out.append("consistent (the interval holds %+.2f)" % p)
    if hi < 0:
        out.append("direction shown (the interval lies below 0)")
    if lo > p:
        out.append("refuted (the interval lies wholly above %+.2f)" % p)
    if lo <= p <= hi and hi >= 0:
        out.append("direction not shown (the interval reaches 0)")
    if hi < p:
        out.append("the interval lies wholly below %+.2f (a step larger than predicted)" % p)
    return "; ".join(out)


def nsd(xs):
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    return n, m, 1.96 * sd / math.sqrt(n) if n > 1 else 0.0


# ---------------------------------------------------------------- loading the probe
def read_turns(path):
    """Our rows (us = 1) of turns.csv: gid -> list of (t, hp, kd, td, k250), and the opponent's: gid -> rows likewise."""
    ours, theirs = defaultdict(list), defaultdict(list)
    with open(path, encoding="utf-8") as f:
        rd = csv.reader(f)
        h = next(rd)
        ix = {k: h.index(k) for k in ("gid", "us", "t", "hp", "kd", "td", "k250")}
        for r in rd:
            row = (int(r[ix["t"]]), int(r[ix["hp"]]), int(r[ix["kd"]]), int(r[ix["td"]]), int(r[ix["k250"]]))
            (ours if r[ix["us"]] == "1" else theirs)[int(r[ix["gid"]])].append(row)
    return ours, theirs


def read_waves(path):
    out = defaultdict(list)
    with open(path, encoding="utf-8") as f:
        for w in csv.DictReader(f):
            out[int(w["gid"])].append({"us": int(w["us"]), "t": int(w["t"]), "type": w["type"], "barracks": int(w["barracks"]), "dist": int(w["dist"])})
    return out


def meta(name):
    out = {}
    for agent in AGENTS[name]:
        snap = json.load(open(os.path.join("docs", "data", "arena-%d-placement-2026-11-14.json" % agent), encoding="utf-8"))
        keep = {g["gameId"] for g in snap["battles"]["games"] if g["done"]}
        assert len(keep) == 90, (name, agent, len(keep))
        m = json.load(open(os.path.join("docs", "data", "arena-%d-games-2026-11-14.json" % agent), encoding="utf-8"))
        up = int(re.search(r"upload-(\d+)", m["rawDirectory"]).group(1))
        assert ("/%s/gold/" % name) in m["rawDirectory"], m["rawDirectory"]
        for g in m["games"]:
            if g["gameId"] not in keep:
                continue
            s = g["seat"]
            out[g["gameId"]] = {"rating": g["opponent"]["ratingAtFetch"], "seat": s, "upload": up, "agent": agent,
                                "removed": min(g["scores"]) < 0, "won": g["ranks"][s] < g["ranks"][1 - s], "scores": g["scores"]}
    assert len(out) == 270, (name, len(out))
    return out


def load_arena(name, d):
    m = meta(name)
    ours, theirs = read_turns(os.path.join(d, "turns.csv"))
    waves = read_waves(os.path.join(d, "waves.csv"))
    assert set(m) <= set(ours), (name, len(set(m) - set(ours)))
    games = []
    for gid, info in m.items():
        rs = sorted(ours[gid])
        v = dict(info)
        v["gid"] = gid
        v["probeKd"] = {p: sum(r[2] for r in rs if p <= r[0] < e) for p, e in zip(PH, PH_END)}
        v["probeTd"] = {p: sum(r[3] for r in rs if p <= r[0] < e) for p, e in zip(PH, PH_END)}
        v["probeC"] = {p: sum(1 for r in rs if p <= r[0] < e and r[4] > 0) for p, e in zip(PH, PH_END)}
        v["kd"] = {w: sum(r[2] for r in rs if a <= r[0] < b) for w, a, b in KD_WIN}
        v["td"] = {w: sum(r[3] for r in rs if a <= r[0] < b) for w, a, b in TD_WIN}
        v["c0-99"] = sum(1 for r in rs if r[0] < 100 and r[4] > 0)
        v["start"] = rs[0][1]
        v["length"] = len(rs)
        kw = sorted((w for w in waves.get(gid, []) if w["us"] == 0 and w["type"] == "K"), key=lambda w: w["t"])
        v["firstT"] = kw[0]["t"] if kw else None
        v["firstDist"] = kw[0]["dist"] if kw else None
        v["k50"] = 4 * sum(w["barracks"] for w in kw if w["t"] < 50)
        games.append(v)
    return games


# ---------------------------------------------------------------- the regression
def design(games, fill):
    rows, ys49, ys99 = [], [], []
    for v in games:
        early = v["firstT"] is not None and v["firstT"] < 50
        rows.append([1.0, 1.0 if v["version"] == "v17" else 0.0, float(v["firstT"]) if early else 50.0, 0.0 if early else 1.0,
                     float(v["firstDist"]) if early else fill, float(v["k50"]), float(v["rating"]), float(v["start"]), float(v["seat"])])
        ys49.append(float(v["kd"]["0-49"]))
        ys99.append(float(v["kd"]["0-99"]))
    return np.array(rows), np.array(ys49), np.array(ys99)


COLS = ("const", "v17", "first release turn (cap 50)", "no knight release before 50", "first release distance", "knights released before 50",
        "opponent's rating", "starting HP", "our seat")


def ols(X, y):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    n, k = X.shape
    xtx = np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(xtx) * (res @ res) / (n - k))
    meat = X.T @ (X * (res ** 2)[:, None])
    hc1 = np.sqrt(np.diag(xtx @ meat @ xtx) * n / (n - k))
    return beta, se, hc1


def boot_dummy(a, b, fill, which, n=BOOT):
    """The v17 dummy refitted on games resampled within each version."""
    rnd = random.Random(1)
    out = []
    for _ in range(n):
        sb = [b[rnd.randrange(len(b))] for _ in range(len(b))]
        sa = [a[rnd.randrange(len(a))] for _ in range(len(a))]
        X, y49, y99 = design(sa + sb, fill)
        beta, *_ = np.linalg.lstsq(X, y49 if which == "0-49" else y99, rcond=None)
        out.append(beta[1])
    out.sort()
    return out[int(0.025 * n)], out[int(0.975 * n)]


def strat(a, b, key):
    """The within-bin difference v17 less v16, weighted by the pooled share of each bin (bins empty on one side left out)."""
    tot, acc = 0, 0.0
    for _, lo, hi in BINS:
        xa = [v["kd"][key] for v in a if lo <= (v["firstT"] if v["firstT"] is not None else 10 ** 5) < hi]
        xb = [v["kd"][key] for v in b if lo <= (v["firstT"] if v["firstT"] is not None else 10 ** 5) < hi]
        if not xa or not xb:
            continue
        w = len(xa) + len(xb)
        acc += w * (mean(xb) - mean(xa))
        tot += w
    return acc / tot


def boot_strat(a, b, key, n=BOOT):
    rnd = random.Random(1)
    out = []
    for _ in range(n):
        sb = [b[rnd.randrange(len(b))] for _ in range(len(b))]
        sa = [a[rnd.randrange(len(a))] for _ in range(len(a))]
        out.append(strat(sa, sb, key))
    out.sort()
    return out[int(0.025 * n)], out[int(0.975 * n)]


# ---------------------------------------------------------------- the proxy
def psum(r, key, a, b):
    return sum(int(r[key + str(p)]) for p in PH if a <= p < b)


PM = (("kd0-49", "kd", 0, 50), ("kd0-99", "kd", 0, 100), ("kd50-99", "kd", 50, 100), ("c0-99", "c", 0, 100))


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    study = arg("--study", os.path.join("replays", "study", "gold-v17-2026-11-14"))
    kite = arg("--kite", next((p for p in (os.path.join("..", "..", "..", "replays", "study", "replay-proxy-2026-11-14", "kite-sim.csv"),
                                           os.path.join("replays", "study", "replay-proxy-2026-11-14", "kite-sim.csv")) if os.path.exists(p)), None))
    matrix = arg("--matrix", next((p for p in (os.path.join("..", "..", "..", "replays", "study", "replay-proxy-2026-11-14", "matrix.csv"),
                                               os.path.join("replays", "study", "replay-proxy-2026-11-14", "matrix.csv")) if os.path.exists(p)), None))
    data = {}
    for n in NAMES:
        data[n] = load_arena(n, os.path.join(study, "probe-" + n))
        for v in data[n]:
            v["version"] = n
    a, b = data["v16"], data["v17"]
    print("study data: %s; v16 %d games, v17 %d games (the placement games)" % (study, len(a), len(b)))
    for n, g in (("v16", a), ("v17", b)):
        print("- %s: the referee removed a player in %d games; opponents' median rating %.2f; starting HP mean %.2f; seat 1 in %d games; "
              "the opponent released no knight before turn 50 in %d games (none at all in %d)" % (
                  n, sum(1 for v in g if v["removed"]), statistics.median(v["rating"] for v in g), mean(v["start"] for v in g),
                  sum(1 for v in g if v["seat"] == 1), sum(1 for v in g if v["firstT"] is None or v["firstT"] >= 50), sum(1 for v in g if v["firstT"] is None)))

    # ------------------------------------------------------------ 1. the raw step
    print("\n## 1. The raw arena step: v17's 270 placement games less v16's 270 (different opponents)\n")
    print("Bootstrap over games resampled within each version, %d resamples, seed 1, 95 %% percentile interval.\n" % BOOT)
    print("| HP our queen loses, a game | v16 | v17 | v17 less v16 | 95 % interval |")
    print("| --- | --- | --- | --- | --- |")
    raw = {}
    for w, _, _ in KD_WIN:
        st = lambda g, w=w: mean(v["kd"][w] for v in g)
        lo, hi = boot_diff(a, b, st)
        raw[w] = (st(b) - st(a), lo, hi)
        print("| to knights, turns %s | %.2f | %.2f | %+.2f | %+.2f..%+.2f |" % (w, st(a), st(b), st(b) - st(a), lo, hi))
    for w, _, _ in TD_WIN:
        st = lambda g, w=w: mean(v["td"][w] for v in g)
        lo, hi = boot_diff(a, b, st)
        print("| to towers, turns %s | %.2f | %.2f | %+.2f | %+.2f..%+.2f |" % (w, st(a), st(b), st(b) - st(a), lo, hi))
    st = lambda g: mean(v["c0-99"] for v in g)
    lo, hi = boot_diff(a, b, st)
    print("| contact turns 0-99, a game (context) | %.2f | %.2f | %+.2f | %+.2f..%+.2f |" % (st(a), st(b), st(b) - st(a), lo, hi))
    print()
    for w in ("0-49", "0-99"):
        d, lo, hi = raw[w]
        print("- Reading, turns %s (prediction %+.2f): %+.2f (%+.2f..%+.2f): %s." % (w, PRED[w], d, lo, hi, reading(lo, hi, PRED[w])))

    # ------------------------------------------------------------ 2. the adjusted step
    print("\n## 2. The adjusted step: the opponent's first wave held fixed\n")
    ft = sorted(v["firstT"] for v in a + b if v["firstT"] is not None and v["firstT"] < 50)
    early = [v for v in a + b if v["firstT"] is not None and v["firstT"] < 50]
    fill = mean(v["firstDist"] for v in early)
    for n, g in (("v16", a), ("v17", b)):
        e = [v for v in g if v["firstT"] is not None and v["firstT"] < 50]
        print("- %s: the opponent's first knight release before turn 50 in %d games: turn mean %.2f (median %.0f), distance to our queen mean %.0f; "
              "knights released before turn 50 mean %.2f; opponent's rating mean %.2f; starting HP mean %.2f; seat mean %.3f" % (
                  n, len(e), mean(v["firstT"] for v in e), statistics.median(v["firstT"] for v in e), mean(v["firstDist"] for v in e),
                  mean(v["k50"] for v in g), mean(v["rating"] for v in g), mean(v["start"] for v in g), mean(v["seat"] for v in g)))
    print("- the distance filled for the games with no release before turn 50: %.0f (the pooled mean of the %d others)\n" % (fill, len(early)))
    X, y49, y99 = design(a + b, fill)
    adj = {}
    for key, y in (("0-49", y49), ("0-99", y99)):
        beta, se, hc1 = ols(X, y)
        lo, hi = boot_dummy(a, b, fill, key)
        adj[key] = (beta[1], lo, hi)
        r2 = 1 - ((y - X @ beta) ** 2).sum() / ((y - y.mean()) ** 2).sum()
        print("OLS, HP lost to knights on turns %s (n %d, R^2 %.3f):" % (key, len(y), r2))
        print("| term | coefficient | SE | HC1 SE |")
        print("| --- | --- | --- | --- |")
        for c, bb, s1, s2 in zip(COLS, beta, se, hc1):
            print("| %s | %+.4f | %.4f | %.4f |" % (c, bb, s1, s2))
        print("- the v17 dummy: %+.2f, bootstrap (games resampled within version, %d refits, seed 1) %+.2f..%+.2f; normal with HC1 %+.2f..%+.2f" % (
            beta[1], BOOT, lo, hi, beta[1] - 1.96 * hc1[1], beta[1] + 1.96 * hc1[1]))
        print("- Reading, turns %s (prediction %+.2f): %s.\n" % (key, PRED[key], reading(lo, hi, PRED[key])))
    print("Stratified by the turn of the opponent's first knight release (within-bin v17 less v16, weighted by the pooled share of the bin):\n")
    print("| first release turn | v16 games | v17 games | v16 kd 0-49 | v17 kd 0-49 | step | v16 kd 0-99 | v17 kd 0-99 | step |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for label, lo_, hi_ in BINS:
        xa = [v for v in a if lo_ <= (v["firstT"] if v["firstT"] is not None else 10 ** 5) < hi_]
        xb = [v for v in b if lo_ <= (v["firstT"] if v["firstT"] is not None else 10 ** 5) < hi_]
        m = lambda g, k: mean(v["kd"][k] for v in g)
        print("| %s | %d | %d | %.2f | %.2f | %+.2f | %.2f | %.2f | %+.2f |" % (label, len(xa), len(xb), m(xa, "0-49"), m(xb, "0-49"), m(xb, "0-49") - m(xa, "0-49"),
                                                                            m(xa, "0-99"), m(xb, "0-99"), m(xb, "0-99") - m(xa, "0-99")))
    print()
    for key in ("0-49", "0-99"):
        d = strat(a, b, key)
        lo, hi = boot_strat(a, b, key)
        print("- stratified step, turns %s: %+.2f (%+.2f..%+.2f); reading against %+.2f: %s." % (key, d, lo, hi, PRED[key], reading(lo, hi, PRED[key])))

    # ------------------------------------------------------------ 3. the half-real step
    print("\n## 3. The half-real step on the proxy (proxy.csv, paired by script, mean +- 1.96 SE)\n")
    rows = list(csv.DictReader(open(os.path.join(study, "proxy.csv"), encoding="utf-8")))
    by = defaultdict(dict)
    for r in rows:
        by[int(r["gid"])][r["bot"]] = r
    paired = {g: d for g, d in by.items() if "v16" in d and "v17" in d}
    ver = {g: d["v16"]["version"] for g, d in paired.items()}
    print("proxy.csv: %d rows, %d scripts with both bots (v17's %d, v16's %d)" % (len(rows), len(paired), sum(1 for g in ver if ver[g] == "v17"),
                                                                                sum(1 for g in ver if ver[g] == "v16")))
    print("On v17's scripts bot v17 is the record (check 4 below), so bot v17 less bot v16 = the recorded v17 less the proxy's v16; on v16's scripts it is the proxy's v17 less the recorded v16.\n")
    print("| scripts | n | bot v16, kd 0-49 | bot v17, kd 0-49 | kd 0-49 | kd 0-99 | kd 50-99 | contact turns 0-99 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    half = {}
    for label, vs in (("v17's placements", ("v17",)), ("v16's placements", ("v16",)), ("both", ("v16", "v17"))):
        gs = sorted(g for g in paired if ver[g] in vs)
        cells = []
        for name, key, lo_, hi_ in PM:
            n, m, h = nsd([psum(paired[g]["v17"], key, lo_, hi_) - psum(paired[g]["v16"], key, lo_, hi_) for g in gs])
            half[(label, name)] = (n, m, h)
            cells.append("%+.2f +- %.2f (%+.2f..%+.2f)" % (m, h, m - h, m + h))
        print("| %s | %d | %.2f | %.2f | %s |" % (label, len(gs), mean(psum(paired[g]["v16"], "kd", 0, 50) for g in gs),
                                                   mean(psum(paired[g]["v17"], "kd", 0, 50) for g in gs), " | ".join(cells)))
    for label, p in PRED_ROWS.items():
        print("| prediction: %s | %d | %.2f | | %s |" % (label, p["n"], p["level"], " | ".join("%+.2f +- %.2f" % p[k] for k, *_ in PM)))
    print("\nAgainst the predictions (z = (measured - predicted) / sqrt(SE^2 + SE_pred^2); the v17 scripts are games the prediction did not see):")
    for label in ("v17's placements", "v16's placements", "both"):
        for plabel, p in PRED_ROWS.items():
            parts = []
            for name, *_ in PM:
                n, m, h = half[(label, name)]
                pm, ph = p[name]
                z = (m - pm) / math.sqrt((h / 1.96) ** 2 + (ph / 1.96) ** 2)
                parts.append("%s %+.2f vs %+.2f: %s, z %+.2f" % (name, m, pm, "inside the measured interval" if m - h <= pm <= m + h else "outside the measured interval", z))
            print("- %s against %s: %s" % (label, plabel, "; ".join(parts)))
    print("  (v16's placements are the scripts of the prediction's second row: there the same computation must repeat it, not test it.)")
    if kite:
        ks = defaultdict(dict)
        for r in csv.DictReader(open(kite, encoding="utf-8")):
            ks[int(r["gid"])][r["bot"]] = r
        cols = [c for c in rows[0].keys() if c[:2] in ("kd", "td", "cc") or re.fullmatch(r"c\d+", c) or c in ("lineDiffs", "firstLineDiff", "diverge", "turns", "end")]
        same17 = same16 = tot = 0
        diff_ids = []
        for g in sorted(gg for gg in paired if ver[gg] == "v16"):
            if g not in ks or "current?KITE_SIM=3" not in ks[g]:
                continue
            tot += 1
            s17 = all(paired[g]["v17"][c] == ks[g]["current?KITE_SIM=3"][c] for c in cols)
            s16 = all(paired[g]["v16"][c] == ks[g]["v16"][c] for c in cols)
            same17 += s17
            same16 += s16
            if not (s17 and s16):
                diff_ids.append(g)
        print("- the prediction's file %s: on %d of v16's scripts bot v17 equals the arm current?KITE_SIM=3 in %d and bot v16 equals bot v16 in %d "
              "(columns %s)%s" % (kite, tot, same17, same16, ",".join(cols), ("; differ: %s" % diff_ids[:20]) if diff_ids else ""))
    else:
        print("- the prediction's kite-sim.csv was not found: bot v17 is not checked against the arm current?KITE_SIM=3")

    # context: the raw step split into the half-real step and the difference of the two fields with the bot held fixed
    print("\nContext (not a README check): the raw step on the proxy's scripts = the half-real step on v17's scripts + the field difference "
          "(the same bot on v17's scripts less on v16's; unpaired, +- 1.96 SE):")
    s17 = sorted(g for g in paired if ver[g] == "v17")
    s16 = sorted(g for g in paired if ver[g] == "v16")
    for name, key, lo_, hi_ in PM:
        rec = mean(psum(paired[g]["v17"], key, lo_, hi_) for g in s17) - mean(psum(paired[g]["v16"], key, lo_, hi_) for g in s16)
        parts = []
        for bot in NAMES:
            x = [psum(paired[g][bot], key, lo_, hi_) for g in s17]
            y = [psum(paired[g][bot], key, lo_, hi_) for g in s16]
            n1, m1, h1 = nsd(x)
            n2, m2, h2 = nsd(y)
            parts.append("bot %s %.2f on v17's scripts, %.2f on v16's: %+.2f +- %.2f" % (bot, m1, m2, m1 - m2, math.sqrt(h1 ** 2 + h2 ** 2)))
        print("- %s: recorded v17 less recorded v16 %+.2f = half-real %+.2f + field (bot v16) %+.2f; %s" % (
            name, rec, half[("v17's placements", name)][1], rec - half[("v17's placements", name)][1], "; ".join(parts)))

    # context: how far the scripts carry the counterfactual bot, and the same asymmetry on the earlier steps
    print("\nContext (not a README check): the opponent diverges from its script under the counterfactual bot before turn 50 / 75 / 100, "
          "and the step on the scripts not diverged by then (kd 0-49 on those not diverged by 50, kd 0-99 on those not diverged by 100):")
    for label, vs, cf in (("v17's placements, bot v16 counterfactual", "v17", "v16"), ("v16's placements, bot v17 counterfactual", "v16", "v17")):
        gs = [g for g in paired if ver[g] == vs]
        sh = ["%.1f %%" % (100.0 * sum(1 for g in gs if 0 <= int(paired[g][cf]["diverge"]) < h) / len(gs)) for h in (50, 75, 100)]
        c50 = [g for g in gs if not 0 <= int(paired[g][cf]["diverge"]) < 50]
        c100 = [g for g in gs if not 0 <= int(paired[g][cf]["diverge"]) < 100]
        n1, m1, h1 = nsd([psum(paired[g]["v17"], "kd", 0, 50) - psum(paired[g]["v16"], "kd", 0, 50) for g in c50])
        n2, m2, h2 = nsd([psum(paired[g]["v17"], "kd", 0, 100) - psum(paired[g]["v16"], "kd", 0, 100) for g in c100])
        print("- %s: diverged %s; kd 0-49 %+.2f +- %.2f (n %d); kd 0-99 %+.2f +- %.2f (n %d)" % (label, " / ".join(sh), m1, h1, n1, m2, h2, n2))
    if matrix:
        mx = defaultdict(dict)
        for r in csv.DictReader(open(matrix, encoding="utf-8")):
            mx[int(r["gid"])][r["bot"]] = r
        print("The same split on the earlier steps (the proxy study's matrix %s: newer bot less older bot, on the older's and on the newer's own "
              "scripts; a recorded bot on its own scripts meets the script it shaped):" % matrix)
        for old, new in (("v11", "v12"), ("v12", "v13"), ("v13", "v14"), ("v14", "v15"), ("v15", "v16")):
            cells = []
            for vs in (old, new):
                gs = [g for g, d in mx.items() if old in d and new in d and d[old]["version"] == vs]
                for k, e in ((0, 50), (0, 100)):
                    n, m, h = nsd([psum(mx[g][new], "kd", k, e) - psum(mx[g][old], "kd", k, e) for g in gs])
                    cells.append("%s's scripts (%d) kd %d-%d %+.2f +- %.2f" % (vs, n, k, e - 1, m, h))
            print("- %s less %s: %s" % (new, old, "; ".join(cells)))

    # definition consistency: the identity bot's kd against the probe's recorded kd on the same game and phase
    print("\nDefinition consistency: cgCounter's identity bot (bot = the script's own version) against the probe's recorded game, by phase "
          "(0-24, 25-49, 50-74, 75-99, 100-149, 150-199, 200-249)")
    probe = {v["gid"]: v for v in a + b}
    for key, pk in (("kd", "probeKd"), ("td", "probeTd"), ("c", "probeC")):
        pairs = match = 0
        worst = (0, None, None)
        per_game_ok = 0
        n_games = 0
        for g, d in paired.items():
            r = d[ver[g]]
            if g not in probe:
                continue
            n_games += 1
            ok = True
            for p in PH:
                x, y = int(r[key + str(p)]), probe[g][pk][p]
                pairs += 1
                if x == y:
                    match += 1
                else:
                    ok = False
                if abs(x - y) > abs(worst[0]):
                    worst = (x - y, g, p)
            per_game_ok += ok
        print("- %s: %d of %d game-phases equal (%.2f %%), %d of %d games equal in every phase; largest gap %+d%s" % (
            key, match, pairs, 100.0 * match / pairs, per_game_ok, n_games, worst[0],
            (" (game %d, phase from turn %d)" % (worst[1], worst[2])) if worst[1] is not None else ""))

    # ------------------------------------------------------------ 4. V1 identity
    print("\n## 4. V1 identity on the new games: each bot on its own version's scripts\n")
    skipped = [int(x) for x in re.findall(r"skip: the referee removed a player (\d+)\.json", open(os.path.join(study, "proxy.log"), encoding="utf-8").read())]
    allmeta = {v["gid"]: v for v in a + b}
    for n in NAMES:
        own = [paired[g][n] for g in paired if ver[g] == n]
        sk = [g for g in skipped if g in allmeta and allmeta[g]["version"] == n]
        ld = [int(r["gid"]) for r in own if int(r["lineDiffs"]) > 0]
        dv = [int(r["gid"]) for r in own if int(r["diverge"]) >= 0]
        mv = [int(r["gid"]) for r in own if int(r["oppQueenMoved"]) >= 0]
        short = [int(r["gid"]) for r in own if int(r["turns"]) != int(r["validated"])]
        unval = [int(r["gid"]) for r in own if int(r["validated"]) != int(r["recordTurns"])]
        ends = defaultdict(int)
        for r in own:
            ends[r["end"]] += 1
        print("- bot %s on %s's scripts: %d scripts (of %d placement games; skipped by cgCounter, the referee removed a player: %d %s); "
              "lines differ in %d %s; the opponent diverges in %d %s; the opponent's queen moved in %d %s; the run stops short of the validated "
              "turns in %d %s; validated short of the record in %d %s; ends %s" % (
                  n, n, len(own), sum(1 for v in allmeta.values() if v["version"] == n), len(sk), sk, len(ld), ld, len(dv), dv, len(mv), mv,
                  len(short), short, len(unval), unval, dict(ends)))
        for g in sk:
            v = allmeta[g]
            print("  - skipped %d: upload %d, our seat %d, scores %s" % (g, v["upload"], v["seat"], v["scores"]))
    unknown = [g for g in skipped if g not in allmeta]
    if unknown:
        print("- skipped games not among the placement games: %s" % unknown)
    print("- the placement games the referee cut short (a score below 0), by the manifests: v16 %d, v17 %d" % (
        sum(1 for v in a if v["removed"]), sum(1 for v in b if v["removed"])))

    # ------------------------------------------------------------ 5. by placement
    print("\n## 5. Placement by placement\n")
    print("| version, upload | games | opp. median | kd 0-49 (+- 1.96 SE) | kd 0-99 (+- 1.96 SE) | proxy v17 less v16 on its scripts, kd 0-49 | ... kd 0-99 |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for n, g in (("v16", a), ("v17", b)):
        for u in (1, 2, 3):
            x = [v for v in g if v["upload"] == u]
            _, m49, h49 = nsd([v["kd"]["0-49"] for v in x])
            _, m99, h99 = nsd([v["kd"]["0-99"] for v in x])
            gs = [gg for gg in paired if ver[gg] == n and allmeta[gg]["upload"] == u]
            _, p49, q49 = nsd([psum(paired[gg]["v17"], "kd", 0, 50) - psum(paired[gg]["v16"], "kd", 0, 50) for gg in gs])
            _, p99, q99 = nsd([psum(paired[gg]["v17"], "kd", 0, 100) - psum(paired[gg]["v16"], "kd", 0, 100) for gg in gs])
            print("| %s/upload-%d | %d | %.2f | %.2f +- %.2f | %.2f +- %.2f | %+.2f +- %.2f (n %d) | %+.2f +- %.2f |" % (
                n, u, len(x), statistics.median(v["rating"] for v in x), m49, h49, m99, h99, p49, q49, len(gs), p99, q99))
    print("\nThe raw step with one placement left out (bootstrap as in check 1):\n")
    print("| left out | kd 0-49: v17 less v16 (95 %) | kd 0-99 |")
    print("| --- | --- | --- |")
    for n in NAMES:
        for u in (1, 2, 3):
            aa = [v for v in a if not (n == "v16" and v["upload"] == u)]
            bb = [v for v in b if not (n == "v17" and v["upload"] == u)]
            cells = []
            for w in ("0-49", "0-99"):
                st = lambda g, w=w: mean(v["kd"][w] for v in g)
                lo, hi = boot_diff(aa, bb, st)
                cells.append("%+.2f (%+.2f..%+.2f)" % (st(bb) - st(aa), lo, hi))
            print("| %s/upload-%d | %s |" % (n, u, " | ".join(cells)))

    # ------------------------------------------------------------ 6. the local counterpart (context for README check 8)
    print("\n## 6. The local counterpart of the HP (the same probe on local games; context, README check 8 is measured elsewhere)\n")
    log = os.path.join(study, "probe-run.log")
    done = os.path.exists(log) and "local-v16-vs-field/turns.csv" in open(log, encoding="utf-8").read()
    if not done:
        print("pending: %s does not yet list local-v16-vs-field/turns.csv" % log)
        return
    print("200 maps 1 + 397 k, both seats; v17 less v16 paired by game id (same map, same seat); the interval is +- 1.96 SE over maps "
          "(the two seats of a map averaged first).\n")
    print("| opponent | games | kd 0-24 | kd 25-49 | kd 0-49 | kd 50-99 | kd 0-99 | kd the game | contact turns 0-99 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    wins = (("0-24", 0, 25), ("25-49", 25, 50), ("0-49", 0, 50), ("50-99", 50, 100), ("0-99", 0, 100), ("the game", 0, 10 ** 6))
    for opp in ("v16", "rival1", "rival", "field"):
        per = {}
        for bot in NAMES:
            ours, _ = read_turns(os.path.join(study, "local-%s-vs-%s" % (bot, opp), "turns.csv"))
            per[bot] = {gid: {w: sum(r[2] for r in rs if a_ <= r[0] < b_) for w, a_, b_ in wins} | {"c": sum(1 for r in rs if r[0] < 100 and r[4] > 0)}
                        for gid, rs in ours.items()}
        common = sorted(set(per["v16"]) & set(per["v17"]))
        cells = []
        for w in [x[0] for x in wins] + ["c"]:
            bymap = defaultdict(list)
            for gid in common:
                bymap[gid // 10].append(per["v17"][gid][w] - per["v16"][gid][w])
            n, m, h = nsd([mean(x) for x in bymap.values()])
            l16 = mean(per["v16"][gid][w] for gid in common)
            l17 = mean(per["v17"][gid][w] for gid in common)
            cells.append("%.2f → %.2f, %+.2f +- %.2f" % (l16, l17, m, h))
        print("| %s | %d | %s |" % (opp, len(common), " | ".join(cells)))


if __name__ == "__main__":
    main(sys.argv[1:])
