"""The replay proxy's error where the true answer is known (2026-11-14, the v17 kiting study's second round).

Local games of v17, v16 and v15 against four bot opponents are each played for real and then replayed through the arena
replay proxy (cr.referee.Counter) with another bot in our seat against the opponent's recorded lines, so every proxy
estimate of the step v17 less v16 can be set against the true step on the same opponent, map and seat. The arena's
half-real steps and the original prediction are then read against these local errors.

Input (gitignored, under replays/study/gold-v17-2026-11-14 unless named; --study replaces that directory):
  local-proxy.csv      LocalProxyProbe.java beside this file, run with its defaults: for each opponent X (v16, rival1, rival,
                       field), map seed 1 + 397 k (k < 200) and our seat s (0, 1), the real local games of v17, v16 and v15
                       against X (cr.referee.Referee, turn limit 10 s, so v17's rollout never takes its 15 ms fallback), and
                       Counter.run on each game's script with the game's own bot (identity) and the counterfactual bots (v16
                       on the v17 games, v17 on the v16 games, v17 and v16 on the v15 games); one row per (X, seed, seat,
                       script, bot);
  local-proxy-v11.csv  the same probe with the script version v11 (bots v11, v17, v16): a third party farther from v16 than
                       v15 (optional; without it the sections that need it fall back to v15's games or are skipped);
  local-<bot>-vs-<X>/  the first round's local traces (probe.sh step 4: ArenaProbe.local, turn limit 50 ms), bots v17 and v16:
                       turns.csv (our rows, us = 1) and games.csv; the real games here must repeat them;
  proxy.csv            cgCounter, bots v16 and v17 on the arena placements of v17 and v16 (the first round's half-real steps);
  kite-sim.csv         --kite, default ../../../replays/study/replay-proxy-2026-11-14/kite-sim.csv (or replays/...): the
                       proxy's prediction, bots v16 and current?KITE_SIM=3 (which plays as v17) on the 1,368 Gold scripts of
                       v11-v16; column version = whose game.

Definitions (per opponent X, map and seat; a measure is our queen's HP lost to knights on turns 0-49, 0-99 or 50-99, or the
contact turns, an enemy knight within 250 of her before the turn, on turns 0-99: Counter's phases summed):
  realV          the real game of V against X, measured by the identity run on its script (which repeats the game);
  cfB(SV)        the proxy: bot B in our seat of the script of V's real game, X replaying its recorded lines (X does not react);
  T              the true step real17 - real16 (the same opponent bot, map and seat);
  P              the third-party prediction cf17(S15) - cf16(S15): both bots counterfactual on another version's games, as the
                 arena prediction was made on the Gold scripts of v11-v16; P11 the same on v11's games;
  Ha             real17 - cf16(S17), the half-real step on v17's scripts; Hb = cf17(S16) - real16, on v16's scripts;
  Hs             (Ha + Hb) / 2, the symmetric half-real step;
  error          estimate - T, so Ha - T = real16 - cf16(S17) (bias a: v16 on a v17-shaped script against v16's real game),
                 Hb - T = cf17(S16) - real17 (bias b), Hs - T = (bias a + bias b) / 2,
                 P - T = [cf17(S15) - real17] - [cf16(S15) - real16];
  ratio          mean estimate / mean T (printed only where T's interval excludes 0);
  diverged by h  Counter.diverge in 0..h-1: the opponent's own state (gold, structures) or warnings first differ from its
                 script's on a turn below h, so its recorded lines no longer fit; "not diverged by 50" keeps a game when every
                 counterfactual run the estimate uses has diverge -1 or >= 50 (a selection on the outcome: context only);
  the mix        the local analog of the arena prediction's 1,368 scripts: v12-v15's share read by P (v15's games), v11's share
                 by P11, v16's share by Hb (on v16's own scripts the prediction is the half-real step), weights by the counts
                 in kite-sim.csv; its third party alone: v12-v15 by P and v11 by P11;
  the level      bot v16's HP lost to knights on the same scripts (arena) or real16 (local); the relative step = step / level.
Uncertainty: local games are paired by map: the two seats of a map are averaged first (pooled over the four opponents with
  equal weight: the eight games of a map), mean +- 1.96 SE over the 200 maps; a ratio takes the delta-method SE over maps.
  Arena half-real steps and the prediction: paired by script, mean +- 1.96 SE over the scripts, as in the first round (a
  relative step: delta method over scripts). An arena value less a local error, and a difference of two arena values:
  bootstrap, 2000 resamples, random.Random(1), the arena's scripts resampled within each version (and the 200 local maps
  resampled), 95 % percentile interval (the v16 study's boot_diff convention).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-14-v17-kiting/bias.py [--study <dir>] [--kite <kite-sim.csv>]
Output: stdout (bias.txt beside this file).
"""
import csv
import hashlib
import math
import os
import random
import sys
from collections import defaultdict

OPPS = ("v16", "rival1", "rival", "field")
PH = (0, 25, 50, 75, 100, 150, 200)
MEAS = (("kd 0-49", ("kd0", "kd25")), ("kd 0-99", ("kd0", "kd25", "kd50", "kd75")), ("kd 50-99", ("kd50", "kd75")),
        ("contact turns 0-99", ("c0", "c25", "c50", "c75")))
MCOLS = dict(MEAS)
RUNS = {"real17": ("v17", "v17"), "real16": ("v16", "v16"), "real15": ("v15", "v15"),
        "cf16(S17)": ("v17", "v16"), "cf17(S16)": ("v16", "v17"), "cf17(S15)": ("v15", "v17"), "cf16(S15)": ("v15", "v16"),
        "real11": ("v11", "v11"), "cf17(S11)": ("v11", "v17"), "cf16(S11)": ("v11", "v16")}
MAIN_RUNS = ("real17", "real16", "real15", "cf16(S17)", "cf17(S16)", "cf17(S15)", "cf16(S15)")
V11_RUNS = ("real11", "cf17(S11)", "cf16(S11)")
CF = ("cf16(S17)", "cf17(S16)", "cf17(S15)", "cf16(S15)")
EST = ("P", "Ha", "Hb", "Hs")
USES = {"P": ("cf17(S15)", "cf16(S15)"), "Ha": ("cf16(S17)",), "Hb": ("cf17(S16)",), "Hs": ("cf16(S17)", "cf17(S16)"),
        "P11": ("cf17(S11)", "cf16(S11)")}
LABEL = {"P": "P = cf17(S15) - cf16(S15), the third party", "Ha": "Ha = real17 - cf16(S17), v17's scripts",
         "Hb": "Hb = cf17(S16) - real16, v16's scripts", "Hs": "Hs = (Ha + Hb) / 2", "P11": "P11 = cf17(S11) - cf16(S11), the third party v11"}
BOOT = 2000
ARENA17 = "current?KITE_SIM=3"
THIRD = ("v11", "v12", "v13", "v14", "v15")


# ---------------------------------------------------------------- small statistics
def mean(xs):
    xs = list(xs)
    return sum(xs) / float(len(xs)) if xs else float("nan")


def nsd(xs):
    """n, mean, 1.96 SE."""
    xs = list(xs)
    n = len(xs)
    if n == 0:
        return 0, float("nan"), float("nan")
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    return n, m, 1.96 * sd / math.sqrt(n) if n > 1 else 0.0


def ratio_of(es, ts):
    """mean(es) / mean(ts) over paired samples, with the delta-method 1.96 SE."""
    n = len(es)
    me, mt = mean(es), mean(ts)
    if n < 2 or mt == 0:
        return float("nan"), float("nan")
    r = me / mt
    z = [e - r * t for e, t in zip(es, ts)]
    mz = mean(z)
    return r, 1.96 * math.sqrt(sum((x - mz) ** 2 for x in z) / (n - 1)) / math.sqrt(n) / abs(mt)


def pm(m, h):
    return "%+.2f +- %.2f" % (m, h)


def where0(m, h):
    return "above 0" if m - h > 0 else "below 0" if m + h < 0 else "holds 0"


def sha256(path):
    d = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def phase(t):
    k = 0
    for i, p in enumerate(PH):
        if t >= p:
            k = i
    return k


def val(row, cols):
    return sum(int(row[c]) for c in cols)


# ---------------------------------------------------------------- the local games
def load(path, into):
    n = 0
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            into[(r["opp"], int(r["seed"]), int(r["seat"]), r["script"], r["bot"])] = r
            n += 1
    return n


def games_of(rows, runs):
    """(opp, seed, seat) -> {run name: row} for the games that have every named run."""
    want = {RUNS[n]: n for n in runs}
    g = defaultdict(dict)
    for (opp, seed, seat, script, bot), r in rows.items():
        name = want.get((script, bot))
        if name is not None:
            g[(opp, seed, seat)][name] = r
    return {k: v for k, v in g.items() if all(n in v for n in runs)}


def est(name, v, cols):
    """An estimate on one game; name may be a weight dict {estimate: weight} (the mix)."""
    if isinstance(name, dict):
        return sum(w * est(e, v, cols) for e, w in name.items())
    x = lambda run: val(v[run], cols)
    if name == "T":
        return x("real17") - x("real16")
    if name == "P":
        return x("cf17(S15)") - x("cf16(S15)")
    if name == "P11":
        return x("cf17(S11)") - x("cf16(S11)")
    if name == "Ha":
        return x("real17") - x("cf16(S17)")
    if name == "Hb":
        return x("cf17(S16)") - x("real16")
    if name == "Hs":
        return (x("real17") - x("cf16(S17)") + x("cf17(S16)") - x("real16")) / 2.0
    raise ValueError(name)


def err(name, v, cols):
    """estimate - T (for a mix, weights summing to 1)."""
    return est(name, v, cols) - est("T", v, cols)


def per_map(G, opp, f, keep=None):
    """{seed: mean of f over the games of the map} for one opponent (or all four: opp None), the games kept by keep."""
    acc = defaultdict(list)
    for k, v in G.items():
        if opp is not None and k[0] != opp:
            continue
        if keep is not None and not keep(v):
            continue
        acc[k[1]].append(f(v))
    return {s: sum(xs) / len(xs) for s, xs in acc.items()}


def stat(G, opp, f, keep=None):
    return nsd(per_map(G, opp, f, keep).values())


def ratio(G, opp, fe, ft):
    """mean(fe) / mean(ft) over maps, with the delta-method 1.96 SE."""
    e, t = per_map(G, opp, fe), per_map(G, opp, ft)
    seeds = sorted(set(e) & set(t))
    return ratio_of([e[s] for s in seeds], [t[s] for s in seeds])


def ratio_cell(G, opp, e, cols):
    n, mt, ht = stat(G, opp, lambda v: est("T", v, cols))
    if mt - ht <= 0 <= mt + ht:
        return "(T holds 0)"
    r, h = ratio(G, opp, lambda v: est(e, v, cols), lambda v: est("T", v, cols))
    return "%.2f +- %.2f" % (r, h)


def not_div(v, runs, h=50):
    return all(not 0 <= int(v[r]["diverge"]) < h for r in runs)


def read_trace(study, bot, opp):
    """The first round's local trace of bot against opp: per game id our commands' hash, kd/td/contact by phase, games.csv."""
    d = os.path.join(study, "local-%s-vs-%s" % (bot, opp))
    seq = defaultdict(list)
    kd, td, c = defaultdict(lambda: [0] * 7), defaultdict(lambda: [0] * 7), defaultdict(lambda: [0] * 7)
    with open(os.path.join(d, "turns.csv"), encoding="utf-8") as f:
        rd = csv.reader(f)
        h = next(rd)
        ix = {k: h.index(k) for k in ("gid", "us", "t", "kd", "td", "k250", "cmd", "site", "what")}
        for r in rd:
            if r[ix["us"]] != "1":
                continue
            g, t = int(r[ix["gid"]]), int(r[ix["t"]])
            seq[g].append((t, "%s,%s,%s" % (r[ix["cmd"]], r[ix["site"]], r[ix["what"]])))
            k = phase(t)
            kd[g][k] += int(r[ix["kd"]])
            td[g][k] += int(r[ix["td"]])
            c[g][k] += 1 if int(r[ix["k250"]]) > 0 else 0
    games = {}
    with open(os.path.join(d, "games.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            games[int(r["gid"])] = r
    hashes = {g: hashlib.sha256(";".join(tok for _, tok in sorted(v)).encode("utf-8")).hexdigest()[:16] for g, v in seq.items()}
    return hashes, kd, td, c, games


# ---------------------------------------------------------------- the arena
def arena_groups(path, bot17, bot16):
    """version -> list of {"v17": row, "v16": row}, the scripts with both bots."""
    by, ver = defaultdict(dict), {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["bot"] in (bot17, bot16):
                by[r["gid"]]["v17" if r["bot"] == bot17 else "v16"] = r
                ver[r["gid"]] = r["version"]
    out = defaultdict(list)
    for g in sorted(by):
        if len(by[g]) == 2:
            out[ver[g]].append(by[g])
    return out


def steps(groups, cols):
    """Per group, the per-script step bot v17 less bot v16."""
    return [[val(d["v17"], cols) - val(d["v16"], cols) for d in g] for g in groups]


def boot(samples, stat_fn, n=None):
    """95 % percentile interval of stat_fn(resampled samples): each sample (a list) resampled within itself, in order, one
    random.Random(1) stream (the v16 study's boot_diff, generalised to several samples)."""
    n = BOOT if n is None else n
    rr = random.Random(1).randrange
    xs = []
    for _ in range(n):
        res = []
        for s in samples:
            k = len(s)
            res.append([s[rr(k)] for _ in range(k)])
        xs.append(stat_fn(res))
    xs.sort()
    return xs[int(0.025 * n)], xs[int(0.975 * n)]


def pooled_mean(groups):
    return sum(sum(g) for g in groups) / float(sum(len(g) for g in groups))


def release_turns(path, keep=None):
    """gid -> the opponent's knight release turns (waves.csv rows with us = 0, type K), for the game ids in keep (or all)."""
    rel = defaultdict(list)
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["us"] == "0" and r["type"] == "K" and (keep is None or r["gid"] in keep):
                rel[r["gid"]].append(int(r["t"]))
    return {g: sorted(v) for g, v in rel.items()}


def quant(xs):
    """median (10th..90th percentile) of a list, or '-'."""
    xs = sorted(xs)
    if not xs:
        return "-"
    return "%g (%g..%g)" % (xs[len(xs) // 2], xs[len(xs) // 10], xs[(9 * len(xs)) // 10])


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    study = os.path.join("replays", "study", "gold-v17-2026-11-14")
    kite = None
    i = 0
    while i < len(argv):
        if argv[i] == "--study":
            study = argv[i + 1]
            i += 2
        elif argv[i] == "--kite":
            kite = argv[i + 1]
            i += 2
        else:
            raise SystemExit("unknown argument " + argv[i])
    if kite is None:
        for c in (os.path.join("..", "..", "..", "replays", "study", "replay-proxy-2026-11-14", "kite-sim.csv"),
                  os.path.join("replays", "study", "replay-proxy-2026-11-14", "kite-sim.csv")):
            if os.path.exists(c):
                kite = c
                break

    main_csv, v11_csv = os.path.join(study, "local-proxy.csv"), os.path.join(study, "local-proxy-v11.csv")
    rows = {}
    n_main = load(main_csv, rows)
    print("data: %s (%d rows, sha256 %s)" % (main_csv, n_main, sha256(main_csv)))
    have11 = os.path.exists(v11_csv)
    if have11:
        n11 = load(v11_csv, rows)
        print("      %s (%d rows, sha256 %s; the third party v11)" % (v11_csv, n11, sha256(v11_csv)))
    G = games_of(rows, MAIN_RUNS)
    G11 = games_of(rows, MAIN_RUNS + V11_RUNS) if have11 else {}
    proxy_csv = os.path.join(study, "proxy.csv")
    print("      %s (sha256 %s)" % (proxy_csv, sha256(proxy_csv)))
    print("      %s (sha256 %s)" % (kite, sha256(kite) if kite else "-"))

    # ============================================================ 0. checks
    print("\n## 0. Checks\n")
    for opp in OPPS:
        nr = sum(1 for k in rows if k[0] == opp and k[3] in ("v17", "v16", "v15"))
        print("- %s: %d rows of the main run (200 maps x 2 seats x 7 runs = 2800 expected), %d complete games (map and seat; 400 "
              "expected)%s" % (opp, nr, sum(1 for k in G if k[0] == opp),
                               "; v11 rows %d (1200 expected)" % sum(1 for k in rows if k[0] == opp and k[3] == "v11") if have11 else ""))
    real = [r for k, r in rows.items() if k[3] == k[4]]
    for ver in ("v17", "v16", "v15", "v11"):
        rr = [r for r in real if r["script"] == ver]
        if rr:
            ms = sorted(float(r["realMaxMs"]) for r in rr)
            print("- the real games of %s: %d; with a referee error %d; with a turn over the 10 s limit %d; our bot's longest turn after "
                  "turn 0: %.1f ms (median of the games' longest %.1f ms)" % (
                      ver, len(rr), sum(1 for r in rr if r["realError"]), sum(1 for r in rr if int(r["realSlow"]) > 0), ms[-1], ms[len(ms) // 2]))

    print("\nIdentity: each version's own bot on its real game's script must repeat the game.\n")
    print("| script = bot | runs | lines differ | opponent diverges | opponent's queen moved | turns differ from the game | end not OVER "
          "| our HP at the end differs from our score | theirs differs | the winner differs |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for ver in ("v17", "v16", "v15", "v11"):
        rr = [r for r in real if r["script"] == ver]
        if rr:
            print("| %s | %d | %d | %d | %d | %d | %d | %d | %d | %d |" % (
                ver, len(rr), sum(1 for r in rr if int(r["lineDiffs"]) != 0), sum(1 for r in rr if int(r["diverge"]) >= 0),
                sum(1 for r in rr if int(r["oppQueenMoved"]) >= 0), sum(1 for r in rr if r["turns"] != r["realTurns"]),
                sum(1 for r in rr if r["end"] != "OVER"), sum(1 for r in rr if r["hpEnd"] != r["realScore"]),
                sum(1 for r in rr if r["oppHpEnd"] != r["realOppScore"]), sum(1 for r in rr if r["winner"] != r["realWinner"])))

    print("\nThe first round's local traces (ArenaProbe.local, turn limit 50 ms) against the real games here (10 s), game by game "
          "(gid = seed * 10 + our seat; the identity run's kd, td and contact by Counter phase against the trace's our rows):\n")
    print("| bot vs opponent | games | our queen's commands equal | kd by phase equal | td by phase equal | contact by phase equal "
          "| turns, scores and result equal | all equal |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    mism = []
    for bot in ("v17", "v16"):
        for opp in OPPS:
            hashes, kd, td, c, games = read_trace(study, bot, opp)
            rr = [r for k, r in rows.items() if k[0] == opp and k[3] == bot and k[4] == bot]
            eq = defaultdict(int)
            for r in rr:
                g = int(r["gid"])
                ok = {"h": hashes.get(g) == r["realHash"],
                      "kd": kd.get(g) == [int(r["kd%d" % p]) for p in PH],
                      "td": td.get(g) == [int(r["td%d" % p]) for p in PH],
                      "c": c.get(g) == [int(r["c%d" % p]) for p in PH]}
                gm = games.get(g)
                res = None if gm is None else -1 if gm["draw"] == "1" else 0 if gm["won"] == "1" else 1
                ok["g"] = gm is not None and gm["turns"] == r["realTurns"] and gm["score"] == r["realScore"] \
                    and gm["oppScore"] == r["realOppScore"] and str(res) == r["realWinner"]
                ok["all"] = all(ok.values())
                for name, o in ok.items():
                    eq[name] += 1 if o else 0
                if not ok["all"]:
                    mism.append((bot, opp, g, ok))
            print("| %s vs %s | %d | %d | %d | %d | %d | %d | %d |" % (bot, opp, len(rr), eq["h"], eq["kd"], eq["td"], eq["c"], eq["g"], eq["all"]))
    if mism:
        print("- mismatches (bot, opponent, gid, which equal): " + "; ".join("%s %s %d %s" % (b, o, g, ok) for b, o, g, ok in mism[:30])
              + (" ... and %d more" % (len(mism) - 30) if len(mism) > 30 else ""))
    else:
        print("- no mismatch: the 50 ms run took no 15 ms fallback that changed a command, so the first round's local column is the "
              "true step measured here.")

    print("\nCensoring: counterfactual runs whose script ends before turn 100 (the real game ended, the counterfactual queens still "
          "stand) and runs where a queen dies before turn 100 (of 1,600 each); the real games that end before turn 100 and 50:")
    for cf in CF:
        rr = [v[cf] for v in G.values()]
        print("- %s: the script ends first before turn 100: %d; a queen dies before turn 100: %d" % (
            cf, sum(1 for r in rr if r["end"] == "SCRIPT" and int(r["turns"]) < 100),
            sum(1 for r in rr if r["end"] == "OVER" and int(r["turns"]) < 100)))
    for rl in ("real17", "real16", "real15"):
        rr = [v[rl] for v in G.values()]
        print("- %s: the game ends before turn 100: %d (we win %d); before turn 50: %d" % (
            rl, sum(1 for r in rr if int(r["realTurns"]) < 100), sum(1 for r in rr if int(r["realTurns"]) < 100 and r["realWinner"] == "0"),
            sum(1 for r in rr if int(r["realTurns"]) < 50)))

    # ============================================================ 1. the true step and the estimates
    print("\n## 1. The true step T and the proxy's estimates, with their errors (estimate - T)\n")
    print("Paired by map: the two seats averaged (pooled: the eight games of a map, the four opponents weighted equally), "
          "mean +- 1.96 SE over 200 maps. Ha - T = real16 - cf16(S17) (bias a), Hb - T = cf17(S16) - real17 (bias b).\n")
    for mname, cols in MEAS:
        print("### %s\n" % mname)
        print("| opponent | real16 | real17 | T | P | P - T | Ha | Ha - T (bias a) | Hb | Hb - T (bias b) | Hs | Hs - T |")
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for opp in OPPS + (None,):
            cells = ["%.2f" % stat(G, opp, lambda v, r=run: val(v[r], cols))[1] for run in ("real16", "real17")]
            cells.append(pm(*stat(G, opp, lambda v: est("T", v, cols))[1:]))
            for e in EST:
                cells.append(pm(*stat(G, opp, lambda v, e=e: est(e, v, cols))[1:]))
                cells.append(pm(*stat(G, opp, lambda v, e=e: err(e, v, cols))[1:]))
            print("| %s | %s |" % (opp or "pooled", " | ".join(cells)))
        print("\nThe estimate as a share of the true step (mean estimate / mean T, delta-method +- 1.96 SE over maps; only where T's "
              "interval excludes 0):\n")
        print("| opponent | P / T | Ha / T | Hb / T | Hs / T |")
        print("| --- | --- | --- | --- | --- |")
        for opp in OPPS + (None,):
            print("| %s | %s |" % (opp or "pooled", " | ".join(ratio_cell(G, opp, e, cols) for e in EST)))
        print()

    # ============================================================ 2. the third party's error split
    print("## 2. The third party's error split: each bot's level on v15's scripts less its real game\n")
    late15 = 100.0 * sum(1 for v in G.values() if not 0 <= int(v["cf16(S15)"]["firstLineDiff"]) < 50) / len(G)
    p49, hb49 = stat(G, None, lambda v: est("P", v, MCOLS["kd 0-49"]))[1], stat(G, None, lambda v: est("Hb", v, MCOLS["kd 0-49"]))[1]
    print("P - T = [cf17(S15) - real17] - [cf16(S15) - real16]; a level shift is + when the proxy's bot loses more than in its real "
          "game. On v15's scripts v16's lines first differ from the record on turn 50 or later (or never) in %.1f %% of the runs "
          "(section 3), so on turns 0-49 P is nearly Hb (pooled P %+.2f, Hb %+.2f); v11's games (section 5) are the third party "
          "that differs early.\n" % (late15, p49, hb49))
    for mname, cols in MEAS[:3]:
        print("| %s, opponent | real15 | cf17(S15) - real17 | cf16(S15) - real16 | P - T |" % mname)
        print("| --- | --- | --- | --- | --- |")
        for opp in OPPS + (None,):
            print("| %s | %.2f | %s | %s | %s |" % (
                opp or "pooled", stat(G, opp, lambda v: val(v["real15"], cols))[1],
                pm(*stat(G, opp, lambda v: val(v["cf17(S15)"], cols) - val(v["real17"], cols))[1:]),
                pm(*stat(G, opp, lambda v: val(v["cf16(S15)"], cols) - val(v["real16"], cols))[1:]),
                pm(*stat(G, opp, lambda v: err("P", v, cols))[1:])))
        print()

    # ============================================================ 3. how far the scripts hold
    print("## 3. How far the scripts hold: the opponent diverged from its script\n")
    print("Share of counterfactual runs diverged by turn 50 / 75 / 100, % (+- 1.96 SE over maps for the share by 50):\n")
    cfs = CF + (("cf17(S11)", "cf16(S11)") if have11 else ())
    print("| run | " + " | ".join(OPPS) + " | pooled |")
    print("| --- | " + " | ".join("---" for _ in OPPS) + " | --- |")
    loc_div = {}
    for cf in cfs:
        GG = G11 if cf.endswith("(S11)") else G
        cells = []
        for opp in OPPS + (None,):
            parts = [stat(GG, opp, lambda v, h=h: 100.0 if 0 <= int(v[cf]["diverge"]) < h else 0.0) for h in (50, 75, 100)]
            loc_div[(cf, opp)] = [p[1] for p in parts]
            cells.append("%.1f / %.1f / %.1f (+- %.1f)" % (parts[0][1], parts[1][1], parts[2][1], parts[0][2]))
        print("| %s | %s |" % (cf, " | ".join(cells)))
    print("\nThe counterfactual bot's first line that differs from the script's own bot (Counter.firstLineDiff): % of runs before "
          "turn 25 / 50, and the median turn of the first difference (a run that never differs counts as 250):\n")
    print("| run | " + " | ".join(OPPS) + " |")
    print("| --- | " + " | ".join("---" for _ in OPPS) + " |")
    for cf in cfs:
        GG = G11 if cf.endswith("(S11)") else G
        cells = []
        for opp in OPPS:
            fl = sorted(250 if int(v[cf]["firstLineDiff"]) < 0 else int(v[cf]["firstLineDiff"]) for k, v in GG.items() if k[0] == opp)
            cells.append("%.1f / %.1f, median %d" % (100.0 * sum(1 for x in fl if x < 25) / len(fl), 100.0 * sum(1 for x in fl if x < 50) / len(fl),
                                                      fl[len(fl) // 2]))
        print("| %s | %s |" % (cf, " | ".join(cells)))

    proxy = arena_groups(proxy_csv, "v17", "v16")
    ks = arena_groups(kite, ARENA17, "v16") if kite and os.path.exists(kite) else {}
    print("\nThe same shares on the arena (proxy.csv; kite-sim.csv for the third-party scripts), % of scripts, by turn 50 / 75 / 100:\n")
    print("| arena run | scripts | diverged by 50 / 75 / 100 | local counterpart (pooled) |")
    print("| --- | --- | --- | --- |")
    arena_div = {}
    for label, groups, bot, loc in (("bot v16 on v17's placements", [proxy.get("v17", [])], "v16", "cf16(S17)"),
                                    ("bot v17 on v16's placements", [proxy.get("v16", [])], "v17", "cf17(S16)"),
                                    ("bot v17 on v11-v15's scripts", [ks.get(v, []) for v in THIRD], "v17", "cf17(S15)"),
                                    ("bot v16 on v11-v15's scripts", [ks.get(v, []) for v in THIRD], "v16", "cf16(S15)"),
                                    ("bot v17 on v11's scripts", [ks.get("v11", [])], "v17", "cf17(S11)"),
                                    ("bot v16 on v11's scripts", [ks.get("v11", [])], "v16", "cf16(S11)"),
                                    ("bot v17 on v15's scripts", [ks.get("v15", [])], "v17", "cf17(S15)"),
                                    ("bot v16 on v15's scripts", [ks.get("v15", [])], "v16", "cf16(S15)")):
        rr = [d[bot] for g in groups for d in g]
        if not rr or (loc, None) not in loc_div:
            continue
        sh = [100.0 * sum(1 for r in rr if 0 <= int(r["diverge"]) < h) / len(rr) for h in (50, 75, 100)]
        arena_div[label] = sh
        lc = loc_div[(loc, None)]
        print("| %s | %d | %.1f / %.1f / %.1f | %s %.1f / %.1f / %.1f |" % (label, len(rr), sh[0], sh[1], sh[2], loc, lc[0], lc[1], lc[2]))

    print("\nWhen the opponents release and when v16 and v17 part: the opponent's first and second knight release (the turn a knight "
          "barracks starts training; ArenaProbe's waves.csv, the opponent's rows) and the first turn where the counterfactual "
          "bot's line differs from the record (v16's and v17's lines are the same before it), median (10th..90th percentile). "
          "Local: the real games of v16 (the first round's local traces, which the games here repeat); arena: the placements' "
          "probe files, the games the proxy ran on.\n")
    print("| games | n | opponent's first knight release | second | first line where v16 and v17 differ | share of games with the "
          "second release before that line, % |")
    print("| --- | --- | --- | --- | --- | --- |")
    part_rows = []
    for opp in OPPS:
        rel = release_turns(os.path.join(study, "local-v16-vs-%s" % opp, "waves.csv"))
        part = {str(k[1] * 10 + k[2]): int(v["cf16(S17)"]["firstLineDiff"]) for k, v in G.items() if k[0] == opp}
        part_rows.append(("local, %s" % opp, rel, part))
    for label, ver, probe_dir, bot in (("arena, v16's placements", "v16", "probe-v16", "v17"), ("arena, v17's placements", "v17", "probe-v17", "v16")):
        wp = os.path.join(study, probe_dir, "waves.csv")
        if not os.path.exists(wp) or not proxy.get(ver):
            continue
        part = {d[bot]["gid"]: int(d[bot]["firstLineDiff"]) for d in proxy[ver]}
        part_rows.append((label, release_turns(wp, set(part)), part))
    parting = {}
    for label, rel, part in part_rows:
        gids = sorted(part)
        first = [rel[g][0] for g in gids if g in rel]
        second = [rel[g][1] for g in gids if g in rel and len(rel[g]) > 1]
        fl = [250 if part[g] < 0 else part[g] for g in gids]
        before = [1 if g in rel and len(rel[g]) > 1 and rel[g][1] < (250 if part[g] < 0 else part[g]) else 0 for g in gids]
        parting[label] = (sorted(first)[len(first) // 2] if first else -1, sorted(second)[len(second) // 2] if second else -1,
                          sorted(fl)[len(fl) // 2], 100.0 * sum(before) / len(before))
        print("| %s | %d | %s | %s | %s | %.1f |" % (label, len(gids), quant(first), quant(second), quant(fl), 100.0 * sum(before) / len(before)))

    # ============================================================ 4. the errors on the runs not diverged by 50
    print("\n## 4. The errors on the games whose counterfactual runs have not diverged by turn 50\n")
    print("A game counts for an estimate when every counterfactual run the estimate uses has diverge -1 or >= 50 (a selection on the "
          "outcome: context, not a correction). Mean +- 1.96 SE over the maps with at least one such game; (games kept of 1,600 "
          "pooled, 400 an opponent). The last four columns repeat section 1 on all games.\n")
    for mname, cols in MEAS:
        print("| %s, opponent | P - T | Ha - T | Hb - T | Hs - T | all games: P - T | Ha - T | Hb - T | Hs - T |" % mname)
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for opp in OPPS + (None,):
            cells, alls = [], []
            for e in EST:
                keep = lambda v, e=e: not_div(v, USES[e])
                ng = sum(1 for k, v in G.items() if (opp is None or k[0] == opp) and keep(v))
                n, m, h = stat(G, opp, lambda v, e=e: err(e, v, cols), keep)
                cells.append("%s (%d)" % (pm(m, h), ng))
                alls.append(pm(*stat(G, opp, lambda v, e=e: err(e, v, cols))[1:]))
            print("| %s | %s | %s |" % (opp or "pooled", " | ".join(cells), " | ".join(alls)))
        print()

    # ============================================================ 5. a farther third party
    if have11:
        print("## 5. A third party farther from v16: v11 (before the first-wave defence)\n")
        print("P11 = cf17(S11) - cf16(S11) on the real games of v11 against the same opponent, map and seat; T from the main run.\n")
        print("| opponent | measure | real11 | real16 | T | P11 | P11 - T | P11 / T | P (v15) - T |")
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for opp in OPPS + (None,):
            for mname, cols in MEAS:
                print("| %s | %s | %.2f | %.2f | %s | %s | %s | %s | %s |" % (
                    opp or "pooled", mname, stat(G11, opp, lambda v: val(v["real11"], cols))[1], stat(G11, opp, lambda v: val(v["real16"], cols))[1],
                    pm(*stat(G11, opp, lambda v: est("T", v, cols))[1:]), pm(*stat(G11, opp, lambda v: est("P11", v, cols))[1:]),
                    pm(*stat(G11, opp, lambda v: err("P11", v, cols))[1:]), ratio_cell(G11, opp, "P11", cols),
                    pm(*stat(G11, opp, lambda v: err("P", v, cols))[1:])))
        print()

    # ============================================================ 6. the arena
    print("## 6. The arena's numbers read against the local errors\n")
    nv = {v: len(g) for v, g in ks.items()}
    n_all, n_third, n16, n11 = sum(nv.values()), sum(nv.get(v, 0) for v in THIRD), nv.get("v16", 0), nv.get("v11", 0)
    n17a, n16a = len(proxy.get("v17", [])), len(proxy.get("v16", []))
    print("Arena values recomputed, paired by script, mean +- 1.96 SE: proxy.csv (scripts: %s) for the half-real steps, kite-sim.csv "
          "(scripts: %s) for the prediction." % (", ".join("%s %d" % (v, len(g)) for v, g in sorted(proxy.items())),
                                                 ", ".join("%s %d" % (v, nv[v]) for v in sorted(nv))))
    # each arena estimate: label, the arena's script groups, its matched local error (an estimate name or a weight dict), G
    GM = G11 if have11 else G
    arena = [("Ha: v17's placements, recorded v17 less proxy v16", [proxy.get("v17", [])], "Ha", G),
             ("Hb: v16's placements, proxy v17 less recorded v16", [proxy.get("v16", [])], "Hb", G),
             ("Hs: both placements, pooled over %d scripts" % (n17a + n16a), [proxy.get("v17", []), proxy.get("v16", [])],
              {"Ha": n17a / float(n17a + n16a), "Hb": n16a / float(n17a + n16a)}, G)]
    if ks:
        mix_all = {"P": (n_third - n11) / float(n_all), "P11": n11 / float(n_all), "Hb": n16 / float(n_all)} if have11 \
            else {"P": n_third / float(n_all), "Hb": n16 / float(n_all)}
        mix_third = {"P": (n_third - n11) / float(n_third), "P11": n11 / float(n_third)} if have11 else "P"
        arena += [("the prediction: all %d Gold scripts of v11-v16" % n_all, [ks[v] for v in sorted(ks)], mix_all, GM),
                  ("its third party: the %d scripts of v11-v15" % n_third, [ks[v] for v in THIRD if v in ks], mix_third, GM),
                  ("v15's %d scripts" % nv.get("v15", 0), [ks.get("v15", [])], "P", G)]
        if have11:
            arena.append(("v11's %d scripts" % n11, [ks.get("v11", [])], "P11", G11))

    def describe_err(e):
        if isinstance(e, dict):
            return " + ".join("%.3f (%s - T)" % (w, k) for k, w in e.items())
        return "%s - T" % e

    print("\nThe local error matched to each (the same kind of script; the prediction's mix weighted by its script counts):")
    for label, groups, e, GG in arena:
        print("- %s: %s" % (label, describe_err(e)))
    print("\n| arena estimate | n | bot v16's level, kd 0-49 | bot v17's level | kd 0-49 | kd 0-99 | kd 50-99 | contact turns 0-99 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for label, groups, e, GG in arena:
        flat = [d for g in groups for d in g]
        print("| %s | %d | %.2f | %.2f | %s |" % (
            label, len(flat), mean(val(d["v16"], MCOLS["kd 0-49"]) for d in flat), mean(val(d["v17"], MCOLS["kd 0-49"]) for d in flat),
            " | ".join(pm(*nsd([x for g in steps(groups, cols) for x in g])[1:]) for _, cols in MEAS)))

    corrected = {}
    for mname, cols in MEAS:
        print("\n### %s: the arena value less the matched local error\n" % mname)
        print("Additive: the arena value less the local error (pooled, bootstrap interval; and the range with each opponent's error). "
              "Multiplicative (context, where T's interval excludes 0): the arena value divided by the local ratio estimate / T, "
              "pooled, delta-method interval.\n")
        print("| arena estimate | arena | local error: v16 | rival1 | rival | field | pooled | arena less the pooled error (95 %) "
              "| arena less each opponent's error | local ratio, pooled | arena / local ratio |")
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        n_t, m_t, h_t = stat(G, None, lambda v: est("T", v, cols))
        for label, groups, e, GG in arena:
            xs = steps(groups, cols)
            n, am, ah = nsd([x for g in xs for x in g])
            errs = {o: stat(GG, o, lambda v: err(e, v, cols)) for o in OPPS + (None,)}
            local = list(per_map(GG, None, lambda v: err(e, v, cols)).values())
            lo, hi = boot(xs + [local], lambda s: pooled_mean(s[:-1]) - mean(s[-1]))
            each = [am - errs[o][1] for o in OPPS]
            if m_t - h_t <= 0 <= m_t + h_t:
                rcell, dcell = "(T holds 0)", ""
            else:
                r, rh = ratio(GG, None, lambda v: est(e, v, cols), lambda v: est("T", v, cols))
                div = am / r
                dh = abs(div) * math.sqrt((ah / am) ** 2 + (rh / r) ** 2) if am else float("nan")
                rcell, dcell = "%.2f +- %.2f" % (r, rh), pm(div, dh)
            corrected[(label, mname)] = (am, ah, errs[None], am - errs[None][1], lo, hi, min(each), max(each))
            print("| %s | %s | %s | %s | %+.2f (%+.2f..%+.2f) | %+.2f..%+.2f | %s | %s |" % (
                label, pm(am, ah), " | ".join(pm(errs[o][1], errs[o][2]) for o in OPPS), pm(errs[None][1], errs[None][2]),
                am - errs[None][1], lo, hi, min(each), max(each), rcell, dcell))

    # --- differences between the arena estimates, against what the local errors expect of them
    print("\n### Differences between the arena estimates\n")
    print("Arena: bootstrap (scripts resampled within each version). The local errors' expectation of the same difference if both "
          "estimates measured one true step on one field (as locally): the difference of the matched local errors, pooled, mean "
          "+- 1.96 SE over maps. An arena difference beyond that is the difference of the fields (and noise), or a bias the local "
          "opponents do not show.\n")
    print("| difference | measure | arena (95 %) | local expectation |")
    print("| --- | --- | --- | --- |")
    by_label = {a[0]: a for a in arena}
    lab = [a[0] for a in arena]
    pairs = [(lab[0], lab[1])]
    if ks:
        pairs += [(lab[2], lab[4]), (lab[2], lab[3]), (lab[0], lab[4])]
    diffs = {}
    needs11 = lambda e: e == "P11" or isinstance(e, dict) and "P11" in e
    for a_lab, b_lab in pairs:
        _, ga, ea, Ga = by_label[a_lab]
        _, gb, eb, Gb = by_label[b_lab]
        Gab = G11 if needs11(ea) or needs11(eb) else G
        for mname, cols in MEAS:
            xa, xb = steps(ga, cols), steps(gb, cols)
            d = pooled_mean(xa) - pooled_mean(xb)
            lo, hi = boot(xa + xb, lambda s, k=len(xa): pooled_mean(s[:k]) - pooled_mean(s[k:]))
            le = stat(Gab, None, lambda v: err(ea, v, cols) - err(eb, v, cols))
            diffs[(a_lab, b_lab, mname)] = (d, lo, hi, le[1], le[2])
            print("| (%s) less (%s) | %s | %+.2f (%+.2f..%+.2f) | %s |" % (a_lab.split(":")[0], b_lab.split(":")[0], mname, d, lo, hi, pm(le[1], le[2])))

    # --- the relative step: the step as a share of v16's loss on the same scripts
    print("\n### The step as a share of bot v16's loss on the same scripts (the relative step)\n")
    print("Arena: step / bot v16's HP lost to knights on the same scripts, delta method over scripts (on v17's scripts bot v17 is the "
          "record, on v16's bot v16; elsewhere both bots are counterfactual). Local: T / real16, delta method over maps.\n")
    print("| scripts | n | kd 0-49: v16's level | step | relative step, % | kd 0-99: v16's level | step | relative step, % |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    sets = [("v%d's" % k, [ks.get("v%d" % k, [])]) for k in range(11, 16)] + [("v16's placements", [proxy.get("v16", [])]),
                                                                             ("v17's placements", [proxy.get("v17", [])]),
                                                                             ("v11-v15's (the prediction's third party)", [ks.get(v, []) for v in THIRD]),
                                                                             ("all 1,368 of the prediction", [ks[v] for v in sorted(ks)]),
                                                                             ("both placements (%d)" % (n17a + n16a), [proxy.get("v17", []), proxy.get("v16", [])])]
    rel = {}
    for label, groups in sets:
        flat = [d for g in groups for d in g]
        if not flat:
            continue
        cells = []
        for mname in ("kd 0-49", "kd 0-99"):
            cols = MCOLS[mname]
            lv = [val(d["v16"], cols) for d in flat]
            st = [val(d["v17"], cols) - val(d["v16"], cols) for d in flat]
            r, h = ratio_of(st, lv)
            rel[(label, mname)] = (mean(lv), mean(st), r, h)
            cells.append("%.2f | %+.2f | %.1f +- %.1f" % (mean(lv), mean(st), 100 * r, 100 * h))
        print("| arena: %s | %d | %s |" % (label, len(flat), " | ".join(cells)))
    for opp in OPPS + (None,):
        cells = []
        for mname in ("kd 0-49", "kd 0-99"):
            cols = MCOLS[mname]
            r, h = ratio(G, opp, lambda v: est("T", v, cols), lambda v: val(v["real16"], cols))
            rel[("local " + (opp or "pooled"), mname)] = (stat(G, opp, lambda v: val(v["real16"], cols))[1], stat(G, opp, lambda v: est("T", v, cols))[1], r, h)
            cells.append("%.2f | %+.2f | %.1f +- %.1f" % (stat(G, opp, lambda v: val(v["real16"], cols))[1], stat(G, opp, lambda v: est("T", v, cols))[1], 100 * r, 100 * h))
        print("| local: %s (T) | %d | %s |" % (opp or "pooled", 800 if opp is None else 400, " | ".join(cells)))

    # ============================================================ 7. reading
    print("\n## 7. Reading\n")
    print("Every number below is computed above; the wording follows the intervals.\n")
    print("The local test (bot opponents; the true step known):\n")
    worst = {}
    for mname, cols in MEAS:
        tt = stat(G, None, lambda v: est("T", v, cols))
        errs = {e: stat(G, None, lambda v, e=e: err(e, v, cols)) for e in EST}
        per = [(abs(stat(G, o, lambda v, e=e: err(e, v, cols))[1]), e, o, stat(G, o, lambda v, e=e: err(e, v, cols)),
                stat(G, o, lambda v: est("T", v, cols))[1]) for e in EST for o in OPPS]
        w = max(per)
        worst[mname] = w
        print("- %s: the true step T, pooled, %s (%s); by opponent %s. Pooled errors: %s. The largest error of any estimate against "
              "any one opponent: %s on %s, %s (that opponent's T %+.2f)." % (
                  mname, pm(tt[1], tt[2]), where0(tt[1], tt[2]),
                  ", ".join("%s %s" % (o, pm(*stat(G, o, lambda v: est("T", v, cols))[1:])) for o in OPPS),
                  "; ".join("%s %s (%s)" % (e, pm(errs[e][1], errs[e][2]), where0(errs[e][1], errs[e][2])) for e in EST),
                  w[1], w[2], pm(w[3][1], w[3][2]), w[4]))
    if have11:
        e11 = {m: stat(G11, None, lambda v, cols=cols: err("P11", v, cols)) for m, cols in MEAS}
        early = {cf: 100.0 * sum(1 for v in G11.values() if 0 <= int(v[cf]["firstLineDiff"]) < 25) / len(G11) for cf in ("cf17(S11)", "cf16(S11)")}
        print("- The third party far from v16: on v11's games, where v17's and v16's lines leave the record before turn 25 in %.1f %% "
              "and %.1f %% of the runs and the opponent diverged by turn 50 in %.1f %% and %.1f %% (pooled), P11 - T is %s." % (
                  early["cf17(S11)"], early["cf16(S11)"], loc_div[("cf17(S11)", None)][0], loc_div[("cf16(S11)", None)][0],
                  "; ".join("%s %s" % (m, pm(e11[m][1], e11[m][2])) for m, _ in MEAS)))
    gaps = []
    for mname, cols in MEAS:
        for e in EST:
            keep = lambda v, e=e: not_div(v, USES[e])
            n1, m1, h1 = stat(G, None, lambda v, e=e: err(e, v, cols), keep)
            m0 = stat(G, None, lambda v, e=e: err(e, v, cols))[1]
            gaps.append((abs(m1 - m0), mname, e, m1, h1, m0))
    gmax = max(gaps)
    dl = [loc_div[(cf, None)][0] for cf in ("cf16(S17)", "cf17(S16)", "cf17(S15)")]
    dlf = [loc_div[(cf, "field")][0] for cf in ("cf16(S17)", "cf17(S16)", "cf17(S15)")]
    da = [arena_div[k][0] for k in ("bot v16 on v17's placements", "bot v17 on v16's placements", "bot v17 on v11-v15's scripts") if k in arena_div]
    print("- Restricted to the games whose counterfactual runs had not diverged by turn 50, the pooled errors move by at most %.2f "
          "(%s, %s: %s against %s on all games), %s every interval of the restricted errors (section 4). By turn 50 the local "
          "runs cf16(S17), cf17(S16) and cf17(S15) diverged in %.1f-%.1f %% (pooled; against field %.1f-%.1f %%)%s." % (
              gmax[0], gmax[2], gmax[1], pm(gmax[3], gmax[4]), "%+.2f" % gmax[5],
              "inside" if all(g[0] <= g[4] for g in gaps) else "not always inside", min(dl), max(dl), min(dlf), max(dlf),
              ", their arena counterparts (bot v16 on v17's placements, bot v17 on v16's and on v11-v15's scripts) in %.1f-%.1f %% "
              "(section 3)" % (min(da), max(da)) if da else ""))
    loc_lab = ["local, %s" % o for o in OPPS if "local, %s" % o in parting]
    if loc_lab:
        print("- When the waves leave: locally the opponent's first knight release comes at a median turn of %s and the second at "
              "%s, while v16's and v17's lines first differ at a median turn of %s (by opponent %s); the second release precedes that "
              "line in %s %% of the games.%s" % (
                  "-".join(str(x) for x in (min(parting[l][0] for l in loc_lab), max(parting[l][0] for l in loc_lab))),
                  "-".join(str(x) for x in (min(parting[l][1] for l in loc_lab), max(parting[l][1] for l in loc_lab))),
                  "-".join(str(x) for x in (min(parting[l][2] for l in loc_lab), max(parting[l][2] for l in loc_lab))),
                  ", ".join(l.split(", ")[1] for l in loc_lab),
                  "-".join("%.0f" % x for x in (min(parting[l][3] for l in loc_lab), max(parting[l][3] for l in loc_lab))),
                  "".join(" On the arena (%s): the first release at %d, the second at %d, the lines part at %d, the second release first "
                          "in %.0f %% of the games." % (l.split(", ")[1], parting[l][0], parting[l][1], parting[l][2], parting[l][3])
                          for l in ("arena, v16's placements", "arena, v17's placements") if l in parting)))

    print("\nThe arena's numbers against the local errors:\n")
    for mname in ("kd 0-49", "kd 0-99", "contact turns 0-99"):
        parts = []
        for label in lab[:4]:
            c = corrected.get((label, mname))
            if c is None:
                continue
            parts.append("%s %+.2f -> %+.2f (%+.2f..%+.2f)" % (label.split(":")[0], c[0], c[3], c[4], c[5]))
        print("- %s, the arena value -> less the matched pooled local error: %s." % (mname, "; ".join(parts)))
    hs49 = corrected[(lab[2], "kd 0-49")]
    hs99 = corrected[(lab[2], "kd 0-99")]
    mx49 = max(abs(corrected[(l, "kd 0-49")][2][1]) for l in lab)
    mx99 = max(abs(corrected[(l, "kd 0-99")][2][1]) for l in lab)
    if ks:
        d_hab = diffs[(lab[0], lab[1], "kd 0-49")]
        d_hsp = diffs[(lab[2], lab[4], "kd 0-49")]
        d_hsall = diffs[(lab[2], lab[3], "kd 0-49")]
        c_hab = diffs[(lab[0], lab[1], "contact turns 0-99")]
        r_all = rel[("all 1,368 of the prediction", "kd 0-49")]
        r_t = rel[("v11-v15's (the prediction's third party)", "kd 0-49")]
        r16 = rel[("v16's placements", "kd 0-49")]
        r17 = rel[("v17's placements", "kd 0-49")]
        rboth = rel[("both placements (%d)" % (n17a + n16a), "kd 0-49")]
        r1 = rel[("local rival1", "kd 0-49")]
        rp = rel[("local pooled", "kd 0-49")]
        print("- Taking the matched local error off moves no arena value by more than %.2f HP on turns 0-49 or %.2f on turns 0-99, so "
              "neither the proxy's mechanics nor reactions of the bots' kind explain the differences between the four numbers. On "
              "turns 0-49: Hs less the prediction %+.2f (%+.2f..%+.2f) on the arena, %s expected locally; Hs less the prediction's "
              "third party %+.2f (%+.2f..%+.2f), %s expected; Ha less Hb %+.2f (%+.2f..%+.2f), %s expected." % (
                  mx49, mx99, d_hsall[0], d_hsall[1], d_hsall[2], pm(d_hsall[3], d_hsall[4]), d_hsp[0], d_hsp[1], d_hsp[2],
                  pm(d_hsp[3], d_hsp[4]), d_hab[0], d_hab[1], d_hab[2], pm(d_hab[3], d_hab[4])))
        print("- The four numbers were measured on different scripts. On turns 0-49 bot v16 loses %.2f HP on the prediction's %d "
              "scripts (%.2f on its third party of v11-v15), %.2f on v16's placements and %.2f on v17's; the step is %.1f +- %.1f %% "
              "of that loss on the prediction's scripts (%.1f +- %.1f %% on the third party), %.1f +- %.1f %% on v16's placements, "
              "%.1f +- %.1f %% on v17's and %.1f +- %.1f %% on both; locally %.1f +- %.1f %% pooled and %.1f +- %.1f %% against "
              "rival1 (%.2f HP, the local level nearest the arena's)." % (
                  r_all[0], n_all, r_t[0], r16[0], r17[0], 100 * r_all[2], 100 * r_all[3], 100 * r_t[2], 100 * r_t[3],
                  100 * r16[2], 100 * r16[3], 100 * r17[2], 100 * r17[3], 100 * rboth[2], 100 * rboth[3],
                  100 * rp[2], 100 * rp[3], 100 * r1[2], 100 * r1[3], r1[0]))
        print("- The contact turns, where the local half-real steps do carry opposite biases (Ha %s, Hb %s), show the %s sign on the "
              "arena: Ha less Hb %+.2f (%+.2f..%+.2f) there, %s expected locally; taking the local biases off brings the arena's Ha "
              "and Hb to %+.2f and %+.2f." % (
                  pm(*stat(G, None, lambda v: err("Ha", v, MCOLS["contact turns 0-99"]))[1:]),
                  pm(*stat(G, None, lambda v: err("Hb", v, MCOLS["contact turns 0-99"]))[1:]),
                  "same" if (c_hab[0] > 0) == (c_hab[3] > 0) else "opposite", c_hab[0], c_hab[1], c_hab[2], pm(c_hab[3], c_hab[4]),
                  corrected[(lab[0], "contact turns 0-99")][3], corrected[(lab[1], "contact turns 0-99")][3]))
        hab0 = d_hab[1] <= 0 <= d_hab[2]
        hsp0 = d_hsall[1] <= 0 <= d_hsall[2]
        print("- Plainly: the half-real mean, %+.2f (%+.2f..%+.2f) HP on turns 0-49 and %+.2f (%+.2f..%+.2f) on turns 0-99, is the "
              "proxy's measurement of v17's step against the field of the two placements of 2026-11-14; %+.2f on v17's scripts and "
              "%+.2f on v16's are its halves, and their difference (%+.2f, %+.2f..%+.2f) %s. The prediction %+.2f is the step on the "
              "older scripts it was made on, where bot v16 lost %.2f HP against %.2f on the placements' and the step was %.1f %% of "
              "the loss against %.1f %%; %s. None of the four needs a correction for the proxy itself: against opponents that react "
              "as these bots do, the proxy repeats the true step on turns 0-49 within %.2f HP for these mixes of scripts (%.2f "
              "against any one opponent)." % (
                  hs49[3], hs49[4], hs49[5], hs99[3], hs99[4], hs99[5], corrected[(lab[0], "kd 0-49")][0], corrected[(lab[1], "kd 0-49")][0],
                  d_hab[0], d_hab[1], d_hab[2], "is within the arena's noise" if hab0 else "lies outside the arena's noise",
                  corrected[(lab[3], "kd 0-49")][0], r_all[0], rboth[0], abs(100 * r_all[2]), abs(100 * rboth[2]),
                  "the step on the placements' scripts is larger by %.2f (%+.2f..%+.2f), a difference the local errors leave to the "
                  "scripts rather than to the method" % (-d_hsall[0], -d_hsall[2], -d_hsall[1]) if not hsp0 else
                  "the two do not differ beyond the arena's noise (%+.2f, %+.2f..%+.2f)" % (d_hsall[0], d_hsall[1], d_hsall[2]),
                  mx49, worst["kd 0-49"][0]))

    print("\nWhat the local errors cannot tell:")
    print("- The local opponents' trainings do not answer our queen: FieldBot (field, rival, rival1) trains whenever its gold and the "
          "unit cap allow, its barracks in site order (giants first when it has them); v16 releases its knights when none of its "
          "knight barracks is training and its gold pays for all of them (RELEASE_NEAR=0). So their waves leave as recorded until "
          "their own gold or structures change (the divergence, section 3), and the bots answer our play only through their gold, "
          "their threat towers, their kiting and (rival, rival1) giants against our towers. An arena opponent that times or places "
          "its releases by our queen, or whose queen and towers answer v17's kiting otherwise, has a reaction this test did not "
          "exercise; its size on the arena is not measured here.")
    if ks:
        print("- Of such a reaction, the part that moves both halves of the half-real step alike stays in Hs and in the prediction: "
              "the local test bounds it for the bots (Hs - T %s, P - T %s on turns 0-49) and cannot bound it for the arena's players. "
              "The part of opposite sign on the two halves (the home-script kind, which the local contact turns show: Ha %s, Hb %s) "
              "cancels in Hs; on the arena it would show as Ha less Hb, %+.2f (%+.2f..%+.2f) on turns 0-49." % (
                  pm(*stat(G, None, lambda v: err("Hs", v, MCOLS["kd 0-49"]))[1:]), pm(*stat(G, None, lambda v: err("P", v, MCOLS["kd 0-49"]))[1:]),
                  pm(*stat(G, None, lambda v: err("Ha", v, MCOLS["contact turns 0-99"]))[1:]),
                  pm(*stat(G, None, lambda v: err("Hb", v, MCOLS["contact turns 0-99"]))[1:]), d_hab[0], d_hab[1], d_hab[2]))
    lp = [parting[l][2] for l in loc_lab]
    print("- The test covers this step: a kiting change whose lines part from v16's at a median turn of %s locally, after the first "
          "waves. A candidate that changes the opponent's economy or its waves earlier gives the scripts more to get wrong; on this "
          "step the contact turns already carry biases of %s (Ha) and %s (Hb) a game." % (
              "-".join(str(x) for x in (min(lp), max(lp))) if lp else "?",
              pm(*stat(G, None, lambda v: err("Ha", v, MCOLS["contact turns 0-99"]))[1:]),
              pm(*stat(G, None, lambda v: err("Hb", v, MCOLS["contact turns 0-99"]))[1:])))
    tt49 = stat(G, None, lambda v: est("T", v, MCOLS["kd 0-49"]))
    print("- The local opponents are four bots of our own making; the local step on turns 0-49 (T %s pooled) is %.0f %% of the arena's "
          "half-real mean, %.0f %% of it as a share of v16's loss." % (
              pm(tt49[1], tt49[2]), 100 * tt49[1] / hs49[0], 100 * rel[("local pooled", "kd 0-49")][2] / rel[("both placements (%d)" % (n17a + n16a), "kd 0-49")][2]))
    print("- The arena's own scatter stays: the half-real mean carries +- %.2f HP on turns 0-49 and the prediction +- %.2f, and the "
          "placements hold no measurement free of the proxy that is precise enough to bound a bias only the arena brings (the raw "
          "step, v17's games less v16's, also carries the difference of the two fields)." % (hs49[1], corrected[(lab[3], "kd 0-49")][1]))
    print("- The deaths and the results stay outside the proxy (after a divergence the opponent is its script, and the "
          "opponent's HP is biased: its recorded moves do not dodge our new waves).")


if __name__ == "__main__":
    main(sys.argv[1:])
