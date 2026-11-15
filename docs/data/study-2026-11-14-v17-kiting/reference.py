"""A reference for the half-real step on v17's new scripts that matches v17's field (the v17 kiting study, second round).

The first round read the half-real step on v17's 269 scripts (the recorded v17 less the proxy's v16, kd 0-49: -2.02 +- 0.57)
against the all-era prediction (-1.12, 1,368 scripts of v11-v16) and against v16's own scripts (-1.35), but no prediction
exists for v17's scripts, and in kite-sim.csv the step grows with the era of the scripts. Here the step (current?KITE_SIM=3,
which plays as v17, less v16, per script) is modelled on the 1,368 scripts of kite-sim.csv from features FIXED BEFORE THE
FIRST CONTACT, which both bots share because they give the same lines until then, never from a bot's HP; the models then
predict the mean step for v17's 269 scripts (and v16's 266) from those scripts' own features.

Input (gitignored; the study directory is replays/study/gold-v17-2026-11-14, --study replaces it):
  kite-sim.csv   --kite, default ../../../replays/study/replay-proxy-2026-11-14/kite-sim.csv (or replays/...): cgCounter
                 (src/main/java/cr/referee/Counter.java, cr/tools/CgCounter.java), the bots v16 and current?KITE_SIM=3 on the
                 1,368 Gold scripts of v11-v16 (column version = whose game): the training scripts;
  proxy.csv      cgCounter, the bots v16 and v17 on the scripts of v17's (269) and v16's (266) placements: the targets;
  reference/contact.csv
                 ReferenceProbe.java beside this file: the replay proxy's counterfactual (Counter.run: MapGen.generate(seed, 4),
                 our seat's lines from a live in-process bot with no time limit, the opponent's recorded lines, the turns
                 CgValidate matched, the games the referee ended by removing a player left out) played only up to the first
                 contact, for the bots v16 and v17, on every Gold game of v11-v17 (1,637 scripts); the state before the
                 first-contact turn resolves, a hash of our lines before it, and the starting HP;
  probe-v16/turns.csv, probe-v17/turns.csv
                 ArenaProbe on the placement games (probe.sh step 1): our queen's hp at turn 0, a check of the starting HP.
  The contact probe's run (from the repository root; 45 s at 4 threads; the run of 2026-11-15 01:41 repeated the earlier
  file byte for byte, sha256 below):
    GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
    MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/reference-check-classes docs/data/study-2026-11-14-v17-kiting/ReferenceProbe.java
    R=../../../replays/arena
    MSYS_NO_PATHCONV=1 java -cp "build/reference-check-classes;build/classes/java/main;build/resources/main;$GSON" cr.referee.ReferenceProbe \
      replays/study/gold-v17-2026-11-14/reference/contact.csv aabzac 4 $R/v11/gold $R/v12/gold $R/v13/gold $R/v14/gold $R/v15/gold $R/v16/gold $R/v17/gold

Definitions:
  step (window 0-49 or 0-99)  per script, the HP our queen loses to knights (Counter's kd, phases summed) with bot
                 current?KITE_SIM=3 (training) or v17 (targets) less with bot v16. On v17's scripts that is the recorded v17
                 less the proxy's v16 (the half-real step a); on v16's scripts the proxy's v17 less the recorded v16 (b).
  Counter's four (cgCounter columns; all computed in the counterfactual game of the bot in our seat):
    firstContact     the first turn t on which an enemy knight stands within 250 (exact coordinates) of our queen in the state
                     before turn t resolves; -1: none on the validated turns;
    towersAtContact  our towers standing in that state;
    firstRelease     the first turn on which one of OUR barracks starts training (barracks training after the turn and not
                     before it): our first release, not the opponent's;
    releaseDist      that barracks' distance to the enemy queen's position before that turn.
  early (for window W)  0 <= firstContact < W. The two bots give the same lines before the first contact, so the step is
                 exactly 0 on the other scripts (checked); a model is fitted on the early scripts and predicts 0 for the rest.
  basic features B  the four, our seat and the starting HP (MapGen's first draw from java.util.Random(seed):
                 (nextInt(16) + 5) * 5, replicated here and checked against contact.csv and ArenaProbe's turn-0 hp).
  extended features X  B and the state at the first contact (ReferenceProbe, before that turn resolves): our gold, income
                 (mines' rates), mines, barracks, own creeps, towers' HP, covered (an own tower's range holds her), towers
                 covering her, distance to the nearest own tower and to our corner; the enemy knights alive and within 250 / 500
                 / 800, their HP within 500, the nearest one's distance; the enemy knight barracks, those training, archer and
                 giant barracks, towers and income; the queens' distance; before the contact: the enemy knight barracks that
                 started training, the first one's turn and its distance to our queen, the enemy archer or giant releases;
                 and matched (bot v16 repeats the record's lines on every turn before the first contact: cgCounter's
                 firstLineDiff of bot v16 is -1 or >= firstContact; 1 on every v15, v16 and v17 script). Our HP at the
                 contact is left out (a bot's HP; section 1 prints in how many scripts it differs from the starting HP). A
                 column with no variance over a window's early training scripts is dropped for that window (printed).
  era            the version whose game the script is (11..16 in training); v17's scripts are era 17.
  Era treatments  free: no era term; trend: a linear term in the era, v17 predicted at era 17 (v16's scripts at 16), an
                 extrapolation one era past the data; v16's level: a dummy per era, v17 predicted with v16's dummy.
  OLS            least squares of the step on the early scripts: B or X plus the era terms; HC1 standard errors for the
                 coefficients and the Wald tests; leave-one-out error by the hat matrix (PRESS), by an explicit refit without
                 the script where its leverage is 0.99 or more (a script alone in a rare column; the count is printed).
  kNN            the mean step of the k nearest early training scripts by Euclidean distance on the features standardized over
                 the early training scripts (z-scores clipped at +-3, so a rare value of a near-constant column does not
                 isolate a script); k from leave-one-out on the early training scripts (any k up to n - 1), then fixed. kNN
                 with the trend shifts each training step to the target's era by the era coefficient of the OLS with the same
                 features, y + b (era_target - era); with v16's level, y + (d_16 - d_era) by the dummies of that OLS.
  Lead (fixed before any v17 prediction was computed; training data only): the model and feature set with the smallest
                 leave-one-out error among the era-free OLS-B, OLS-X, kNN-B and kNN-X; the era treatment trend if the linear era
                 coefficient of the OLS with the lead's features differs from 0 (|z| > 1.96, HC1), else free. (The first run's
                 hat formula gave OLS-X an infinite error at 0-49, a script of leverage 1; the explicit refit above computes the
                 same leave-one-out error the rule names. A 10-fold cross-validation with kNN's k chosen inside the folds is
                 printed beside it as context, not as the rule.)
  Uncertainty    the half-real steps: paired by script, mean +- 1.96 SE (normal over scripts), as the first round. A prediction:
                 bootstrap over the training scripts resampled within each era (2000 resamples, random.Random(1)), every model
                 refitted on each resample (k and the standardization fixed); SE = the SD of the resampled predictions, and the
                 95 % percentile interval. z = (measured - predicted) / sqrt(SE^2 + SE_pred^2) (both SEs); the paired z takes the
                 per-script residual step - prediction on the same scripts: mean / sqrt(SD^2 / n + SE_pred^2).
                 Leave one era out: each era's mean step predicted from a fit on the other five (trend: at the era itself, an
                 extrapolation for v11 and v16; v16's level: the dummy of the previous era, v12's for v11), SE by 400
                 resamples within era of the other five (random.Random(1)); chi2 = the sum over the six eras of z^2.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-14-v17-kiting/reference.py [--study <dir>] [--kite <kite-sim.csv>] [--boot 2000] [--boot-loeo 400]
Output: stdout (reference.txt beside this file, with the default resample counts). A few minutes.
"""
import csv
import hashlib
import math
import os
import random
import sys
from collections import Counter, defaultdict

# One BLAS thread: the small least-squares fits run hundreds of times faster than with a thread pool on a loaded processor,
# and the k-nearest distances (and so the neighbour sets) do not depend on the thread count.
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np  # noqa: E402

ARM17 = "current?KITE_SIM=3"
PH = (0, 25, 50, 75, 100, 150, 200)
WINDOWS = (("0-49", 50), ("0-99", 100))
FOUR = ("firstContact", "towersAtContact", "firstRelease", "releaseDist")
FEATS_B = FOUR + ("seat", "startHp")
STATE = ("gold", "income", "mines", "barracks", "ownCreeps", "towerHpSum", "covered", "nCover", "dTower", "dHome", "kAlive", "k250",
         "k500", "k800", "kHp500", "dKnight", "eBarracksK", "eTrainingK", "eBarracksAG", "eTowers", "eIncome", "dQueens",
         "eKnightReleases", "eFirstKnightRelease", "eFirstKnightDist", "eOtherReleases")
FEATS_X = FEATS_B + STATE + ("matched",)
FSETS = (("B", FEATS_B), ("X", FEATS_X))
FAMS = ("OLS", "kNN")
ERAS = (11, 12, 13, 14, 15, 16)
TREATS = ("free", "trend", "v16 level")
BOOT = 2000
BOOT_LOEO = 400
FIRST_ROUND = {"0-49": {"all-era (1,368)": (-1.12, 0.22), "v16's scripts (266)": (-1.35, 0.58)},
               "0-99": {"all-era (1,368)": (-1.79, 0.33), "v16's scripts (266)": (-2.15, 0.79)}}


# ---------------------------------------------------------------- small helpers
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def nsd(xs):
    """n, mean and SE (not 1.96 SE) of a sample."""
    xs = [float(x) for x in xs]
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    return n, m, sd / math.sqrt(n) if n > 1 else 0.0


def start_hp(seed):
    """MapGen.generate(seed, 4): the queens' HP is the first draw, sample(rnd, 5, 20) * 5 = (nextInt(16) + 5) * 5."""
    mask = (1 << 48) - 1
    x = (seed ^ 0x5DEECE66D) & mask
    x = (x * 0x5DEECE66D + 0xB) & mask
    return (((16 * (x >> 17)) >> 31) + 5) * 5  # nextInt(16) for a power of two: (16 * next(31)) >> 31


def phase_sum(r, key, end):
    return sum(int(r[key + str(p)]) for p in PH if p < end)


def gammq(a, x):
    """The regularized upper incomplete gamma function (Numerical Recipes' series and continued fraction)."""
    if x <= 0:
        return 1.0
    lg = -x + a * math.log(x) - math.lgamma(a)
    if x < a + 1:
        ap, s = a, 1.0 / a
        d = s
        for _ in range(10000):
            ap += 1
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-15:
                break
        return 1.0 - s * math.exp(lg)
    b = x + 1 - a
    c = 1e300
    d = 1.0 / b
    h = d
    for i in range(1, 10000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = d if abs(d) > 1e-300 else 1e-300
        c = b + an / c
        c = c if abs(c) > 1e-300 else 1e-300
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1) < 1e-15:
            break
    return math.exp(lg) * h


def chi2_sf(x, k):
    return gammq(k / 2.0, x / 2.0)


def p_two(z):
    return math.erfc(abs(z) / math.sqrt(2))


def fmt_pi(m, se, lo=None, hi=None):
    s = "%+.2f +- %.2f" % (m, 1.96 * se)
    if lo is not None:
        s += " (%+.2f..%+.2f)" % (lo, hi)
    return s


# ---------------------------------------------------------------- loading
def load_pairs(path, b16, b17):
    by = defaultdict(dict)
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            by[int(r["gid"])][r["bot"]] = r
    return {g: (d[b16], d[b17]) for g, d in by.items() if b16 in d and b17 in d}, len(by)


def probe_start(path):
    """gid -> our queen's hp at turn 0 (ArenaProbe turns.csv, our rows us = 1)."""
    out = {}
    with open(path, encoding="utf-8") as f:
        rd = csv.reader(f)
        h = next(rd)
        ig, iu, it, ih = h.index("gid"), h.index("us"), h.index("t"), h.index("hp")
        for r in rd:
            if r[iu] == "1" and r[it] == "0":
                out[int(r[ig])] = int(r[ih])
    return out


def script(a, b, c):
    """One script: era, features (cgCounter's bot v16 row a for the four and the seat, the contact probe's bot v16 row c for the
    rest) and the steps (b's kd less a's)."""
    fc = int(a["firstContact"])
    fl = int(a["firstLineDiff"])
    f = {k: float(a[k]) for k in FOUR}
    f["seat"] = float(a["seat"])
    f["startHp"] = float(c["startHp"])
    for k in STATE:
        f[k] = float(c[k])
    f["matched"] = 1.0 if fl < 0 or fl >= fc else 0.0
    return {"gid": int(a["gid"]), "era": int(a["version"][1:]), "fc": fc, "f": f, "seed": int(a["seed"]),
            "step": {w: phase_sum(b, "kd", w) - phase_sum(a, "kd", w) for _, w in WINDOWS},
            "kd16": {w: phase_sum(a, "kd", w) for _, w in WINDOWS}}


# ---------------------------------------------------------------- models
def design(F, era, treat, levels):
    """The OLS design: [1, F] (free), [1, era - 16, F] (trend), [one indicator per era level, F] (v16 level)."""
    n = F.shape[0]
    if treat == "v16 level":
        cols = [(era == e).astype(float) for e in levels]
    else:
        cols = [np.ones(n)]
        if treat == "trend":
            cols.append(era - 16.0)
    return np.column_stack(cols + [F])


def ols(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def hc1(X, y, beta):
    e = y - X @ beta
    n, p = X.shape
    xtxi = np.linalg.pinv(X.T @ X)
    meat = (X * (e ** 2)[:, None]).T @ X
    return xtxi @ meat @ xtxi * n / float(n - p)


def press(X, y, beta):
    """Leave-one-out squared error of least squares: by the hat matrix (rank-safe, from the SVD's column space), and by an
    explicit refit without the script (minimum-norm least squares) where its leverage is 0.99 or more (a script alone in a
    rare column, whose own residual the hat formula divides by 0). Returns the error and the number of refits."""
    u, s, _ = np.linalg.svd(X, full_matrices=False)
    r = int(np.sum(s > s[0] * 1e-10))
    h = (u[:, :r] ** 2).sum(axis=1)
    e = y - X @ beta
    loo = np.empty(len(y))
    ok = h < 0.99
    loo[ok] = e[ok] / (1 - h[ok])
    for i in np.where(~ok)[0]:
        m = np.arange(len(y)) != i
        loo[i] = y[i] - X[i] @ ols(X[m], y[m])
    return float(np.mean(loo ** 2)), int((~ok).sum())


def zscores(Ftr, *others):
    mu = Ftr.mean(axis=0)
    sd = Ftr.std(axis=0, ddof=1)
    sd = np.where(sd > 0, sd, 1.0)  # a column constant in a cross-validation fold
    f = lambda F: np.clip((F - mu) / sd, -3, 3)
    return [f(Ftr)] + [f(F) for F in others]


def dist(A, B):
    d2 = (A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None, :] - 2 * A @ B.T
    return np.sqrt(np.maximum(d2, 0))


def loo_k(Z, y):
    """k with the smallest leave-one-out squared error of the k-nearest mean (any k up to n - 1), its error, the whole curve."""
    D = dist(Z, Z)
    np.fill_diagonal(D, np.inf)
    kmax = len(y) - 1
    order = np.argsort(D, axis=1, kind="stable")[:, :kmax]
    preds = np.cumsum(y[order], axis=1) / np.arange(1, kmax + 1)
    mse = ((preds - y[:, None]) ** 2).mean(axis=0)
    k = int(np.argmin(mse)) + 1
    return k, float(mse[k - 1]), mse


def cv10(Fs, y):
    """Context for the lead rule: 10-fold cross-validated squared error of the era-free models (folds from random.Random(1)),
    kNN standardized on the training folds and its k chosen by leave-one-out inside them, so no tuning sees the held-out fold."""
    perm = list(range(len(y)))
    random.Random(1).shuffle(perm)
    fold = np.empty(len(y), dtype=int)
    fold[perm] = np.arange(len(y)) % 10
    out = defaultdict(float)
    for f in range(10):
        tr, te = fold != f, fold == f
        for fs, F in Fs.items():
            ones_tr, ones_te = np.ones((tr.sum(), 1)), np.ones((te.sum(), 1))
            b = ols(np.hstack([ones_tr, F[tr]]), y[tr])
            out[("OLS", fs)] += float(((y[te] - np.hstack([ones_te, F[te]]) @ b) ** 2).sum())
            Z = zscores(F[tr], F[te])
            k = loo_k(Z[0], y[tr])[0]
            idx = np.argpartition(dist(Z[1], Z[0]), k - 1, axis=1)[:, :k]
            out[("kNN", fs)] += float(((y[te] - y[tr][idx].mean(axis=1)) ** 2).sum())
    return {m: v / len(y) for m, v in out.items()}


def era_shift(treat, beta_trend, beta_lvl, levels, era_tr, era_target):
    """kNN's outcome shift to the target's era: by the OLS trend's era coefficient or by the OLS dummies."""
    if treat == "free":
        return np.zeros(len(era_tr))
    if treat == "trend":
        return beta_trend[1] * (era_target - era_tr)
    d = dict(zip(levels, beta_lvl[:len(levels)]))
    return d[era_target] - np.array([d[e] for e in era_tr])


class Fit:
    """Every model for one window and feature set, fitted on a set of early training scripts (rows of the early arrays; a
    bootstrap resample repeats some)."""

    def __init__(self, F, y, era, rows, levels, k):
        self.levels = levels
        self.era = era[rows]
        self.y = y[rows]
        self.rows = rows
        self.k = k
        self.beta = {t: ols(design(F[rows], self.era, t, levels), self.y) for t in TREATS}

    def ols(self, t, FT, era_assign):
        return design(FT, np.full(FT.shape[0], float(era_assign)), t, self.levels) @ self.beta[t]

    def neighbours(self, DT):
        """DT: target x (all early training scripts); the fit's rows select the columns."""
        return np.argpartition(DT[:, self.rows], self.k - 1, axis=1)[:, :self.k]

    def knn(self, t, idx, era_assign):
        shift = era_shift(t, self.beta["trend"], self.beta["v16 level"], self.levels, self.era, era_assign)
        return (self.y + shift)[idx].mean(axis=1)


# ---------------------------------------------------------------- main
def main(argv):
    global BOOT, BOOT_LOEO
    sys.stdout.reconfigure(encoding="utf-8")
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    BOOT = int(arg("--boot", BOOT))
    BOOT_LOEO = int(arg("--boot-loeo", BOOT_LOEO))
    study = arg("--study", os.path.join("replays", "study", "gold-v17-2026-11-14"))
    kite_path = arg("--kite", next((p for p in (os.path.join("..", "..", "..", "replays", "study", "replay-proxy-2026-11-14", "kite-sim.csv"),
                                                os.path.join("replays", "study", "replay-proxy-2026-11-14", "kite-sim.csv")) if os.path.exists(p)), None))
    proxy_path = os.path.join(study, "proxy.csv")
    contact_path = os.path.join(study, "reference", "contact.csv")
    probe_paths = [os.path.join(study, "probe-%s" % v, "turns.csv") for v in ("v16", "v17")]
    print("# A reference for the half-real step on v17's new scripts (reference.py)\n")
    print("Inputs (sha256):")
    for p in (kite_path, proxy_path, contact_path) + tuple(probe_paths):
        print("- %s %s" % (p, sha256(p)))

    kite, kite_n = load_pairs(kite_path, "v16", ARM17)
    proxy, proxy_n = load_pairs(proxy_path, "v16", "v17")
    contact, contact_n = load_pairs(contact_path, "v16", "v17")

    # ------------------------------------------------------------ 1. the features and the two bots
    print("\n## 1. The pre-contact features, and whether the two bots share them\n")
    print("Counter.java (cgCounter's columns), all in the counterfactual game of the bot in our seat: firstContact = the first turn t with an "
          "enemy knight within 250 of our queen (exact coordinates) in the state before turn t resolves (-1: none); towersAtContact = our "
          "towers standing then; firstRelease = the first turn on which one of OUR barracks starts training (our first release, not the "
          "opponent's); releaseDist = that barracks' distance to the enemy queen before that turn.\n")
    for name, d, total, b17 in (("kite-sim.csv", kite, kite_n, ARM17), ("proxy.csv", proxy, proxy_n, "v17")):
        diff = {k: sorted(g for g, (a, b) in d.items() if a[k] != b[k]) for k in FOUR}
        print("- %s: %d scripts with both bots (of %d); scripts where bot v16 and bot %s differ: %s" % (
            name, len(d), total, b17, ", ".join("%s %d%s" % (k, len(v), (" " + str(v[:10])) if v else "") for k, v in diff.items())))
    state_cols = list(next(iter(contact.values()))[0].keys())
    state_cols = state_cols[state_cols.index("startHp"):]
    cdiff = Counter(c for g, (a, b) in contact.items() for c in state_cols if a[c] != b[c])
    print("- contact.csv (ReferenceProbe, the counterfactual up to the first contact): %d scripts (of %d) for both bots; our lines before the "
          "first contact (a hash) and all %d columns from startHp on equal for v16 and v17 in %d of %d%s" % (
              len(contact), contact_n, len(state_cols), sum(1 for g, (a, b) in contact.items() if all(a[c] == b[c] for c in state_cols)),
              len(contact), (", differing columns: %s" % dict(cdiff)) if cdiff else ""))
    for name, d in (("kite-sim.csv", kite), ("proxy.csv", proxy)):
        miss = [g for g in d if g not in contact]
        bad = [g for g in d if g in contact and any(d[g][0][k] != contact[g][0][k] for k in FOUR + ("seat", "seed", "version"))]
        print("  - its four columns, seat, seed and version equal %s's for bot v16 in %d of %d scripts (missing in contact.csv: %d)" % (
            name, len(d) - len(miss) - len(bad), len(d), len(miss)))
    rep_bad = [g for g, (a, b) in contact.items() if start_hp(int(a["seed"])) != int(a["startHp"])]
    probe = {}
    for p in probe_paths:
        probe.update(probe_start(p))
    pr = [g for g in proxy if g in probe]
    pr_bad = [g for g in pr if probe[g] != start_hp(int(proxy[g][0]["seed"]))]
    print("- the starting HP, (nextInt(16) + 5) * 5 of java.util.Random(seed) (MapGen's first draw), replicated here: equals contact.csv's startHp "
          "in %d of %d scripts, ArenaProbe's turn-0 hp in %d of %d placement scripts of proxy.csv" % (
              len(contact) - len(rep_bad), len(contact), len(pr) - len(pr_bad), len(pr)))
    allpairs = dict(kite)
    allpairs.update({g: v for g, v in proxy.items() if g not in kite})
    order = Counter()
    for g, (a, b) in allpairs.items():
        fc, fr = int(a["firstContact"]), int(a["firstRelease"])
        order["no contact" if fc < 0 else "our first release before the contact" if 0 <= fr < fc else "no release before the contact"] += 1
    print("- on the %d distinct scripts of both files: %s" % (len(allpairs), dict(order)))
    hp_moved = [g for g, (a, b) in contact.items() if int(a["firstContact"]) >= 0 and a["hp"] != a["startHp"]]
    print("- our queen's HP at the first contact differs from the starting HP in %d scripts (towers' fire before the contact)" % len(hp_moved))
    erel = [g for g in contact if int(contact[g][0]["firstContact"]) >= 0 and int(contact[g][0]["eFirstKnightRelease"]) < 0]
    print("- an enemy knight release before the first contact in every script with a contact: %s (missing in %d)" % (
        "yes" if not erel else "no", len(erel)))
    for wname, w in WINDOWS:
        z = [g for g, (a, b) in kite.items() if not 0 <= int(a["firstContact"]) < w]
        nz = [g for g in z if phase_sum(kite[g][1], "kd", w) != phase_sum(kite[g][0], "kd", w)]
        zp = [g for g, (a, b) in proxy.items() if not 0 <= int(a["firstContact"]) < w]
        nzp = [g for g in zp if phase_sum(proxy[g][1], "kd", w) != phase_sum(proxy[g][0], "kd", w)]
        print("- window %s: scripts with no contact before turn %d: kite-sim %d (step not 0 in %d), proxy %d (step not 0 in %d)" % (
            wname, w, len(z), len(nz), len(zp), len(nzp)))
    same = sum(1 for g, (a, b) in proxy.items() if g in kite and all(
        a["kd%d" % p] == kite[g][0]["kd%d" % p] and b["kd%d" % p] == kite[g][1]["kd%d" % p] for p in PH))
    print("- v16's scripts in both files: kd of both bots equal in every phase in %d of %d" % (same, sum(1 for g in proxy if g in kite)))

    # ------------------------------------------------------------ the scripts
    train = [script(kite[g][0], kite[g][1], contact[g][0]) for g in sorted(kite)]
    v17 = [script(proxy[g][0], proxy[g][1], contact[g][0]) for g in sorted(proxy) if proxy[g][0]["version"] == "v17"]
    v16 = [script(proxy[g][0], proxy[g][1], contact[g][0]) for g in sorted(proxy) if proxy[g][0]["version"] == "v16"]
    assert all(s["era"] == 17 for s in v17) and all(s["era"] == 16 for s in v16)
    mt = Counter((s["era"], s["f"]["matched"]) for s in train + v17)
    print("- matched (bot v16 repeats the record's lines on every turn before the first contact): " + ", ".join(
        "v%d %d of %d" % (e, mt[(e, 1.0)], mt[(e, 1.0)] + mt[(e, 0.0)]) for e in ERAS + (17,)))

    def arrays(ss, feats):
        return np.array([[s["f"][k] for k in feats] for s in ss], dtype=float)

    ERA_tr = np.array([s["era"] for s in train], dtype=float)
    data = {}
    for wname, w in WINDOWS:
        d = {"y": np.array([s["step"][w] for s in train], dtype=float)}
        d["early"] = np.array([0 <= s["fc"] < w for s in train])
        d["rows_all"] = np.where(d["early"])[0]
        d["pos"] = np.full(len(train), -1)
        d["pos"][d["rows_all"]] = np.arange(len(d["rows_all"]))
        d["y_e"] = d["y"][d["rows_all"]]
        d["era_e"] = ERA_tr[d["rows_all"]]
        for tname, ts in (("v17", v17), ("v16", v16)):
            d[tname] = {"y": np.array([s["step"][w] for s in ts], dtype=float), "early": np.array([0 <= s["fc"] < w for s in ts]), "n": len(ts)}
        data[wname] = d

    # ------------------------------------------------------------ 2. the scripts by era
    print("\n## 2. The training scripts by era, and v17's scripts\n")
    print("step = current?KITE_SIM=3 (training) or v17 (targets) less v16, per script, mean +- 1.96 SE; bot v16's kd 0-49 for context only; "
          "feature means over the scripts with a contact before turn 50.\n")
    show = ("firstContact", "towersAtContact", "firstRelease", "releaseDist", "seat", "startHp", "kAlive", "k500", "kHp500", "nCover",
            "eFirstKnightRelease", "eFirstKnightDist", "dQueens", "matched")
    print("| scripts | n | contact before 50 | bot v16 kd 0-49 | step 0-49 | step 0-99 | " + " | ".join(show) + " |")
    print("| --- | --- | --- | --- | --- | --- | " + " | ".join("---" for _ in show) + " |")
    groups = [("v%d" % e, [s for s in train if s["era"] == e]) for e in ERAS] + [("all training", train), ("v17's (target)", v17),
                                                                                  ("v16's (proxy.csv)", v16)]
    for label, ss in groups:
        early = [s for s in ss if 0 <= s["fc"] < 50]
        cells = []
        for _, w in WINDOWS:
            n, m, se = nsd([s["step"][w] for s in ss])
            cells.append(fmt_pi(m, se))
        feats = " | ".join("%.2f" % (sum(s["f"][k] for s in early) / len(early)) for k in show)
        print("| %s | %d | %.3f | %.2f | %s | %s | %s |" % (label, len(ss), len(early) / float(len(ss)), sum(s["kd16"][50] for s in ss) / len(ss),
                                                          cells[0], cells[1], feats))
    half = {}
    for wname, w in WINDOWS:
        for tname in ("v17", "v16"):
            half[(wname, tname)] = nsd(data[wname][tname]["y"])
    print("\nThe half-real steps (the first round's): " + "; ".join(
        "%s on %s's scripts %s (n %d)" % (wn, t, fmt_pi(half[(wn, t)][1], half[(wn, t)][2]), half[(wn, t)][0])
        for wn, _ in WINDOWS for t in ("v17", "v16")))

    # era-only references (no features): a line through the eras evaluated at 17
    rnd = random.Random(1)
    strata = {e: [i for i, s in enumerate(train) if s["era"] == e] for e in ERAS}
    resamples = []
    for _ in range(BOOT):
        idx = []
        for e in ERAS:
            st = strata[e]
            idx.extend(st[rnd.randrange(len(st))] for _ in range(len(st)))
        resamples.append(np.array(idx))
    print("\nEra-only references (no features; bootstrap over the training scripts within era, %d resamples, random.Random(1)):" % BOOT)
    eraonly = {}
    for wname, w in WINDOWS:
        y = data[wname]["y"]
        Xe = np.column_stack([np.ones(len(y)), ERA_tr - 16.0])
        b = ols(Xe, y)
        bs = np.array([(lambda bb: (bb[0] + bb[1], bb[1]))(ols(Xe[idx], y[idx])) for idx in resamples])
        eraonly[wname] = (b[0] + b[1], float(bs[:, 0].std(ddof=1)))
        print("- %s: the line through the eras %+.3f per era (+- %.3f), at era 16 %+.2f, at era 17 %s; the all-era mean %+.2f, v16's era %+.2f" % (
            wname, b[1], 1.96 * bs[:, 1].std(ddof=1), b[0], fmt_pi(b[0] + b[1], bs[:, 0].std(ddof=1), *np.percentile(bs[:, 0], [2.5, 97.5])),
            y.mean(), y[ERA_tr == 16].mean()))

    # ------------------------------------------------------------ 3. the models
    print("\n## 3. The models on the training scripts (early scripts of the window; the others predict 0)\n")
    lead = {}
    for wname, w in WINDOWS:
        d = data[wname]
        rows = d["rows_all"]
        y, era = d["y_e"], d["era_e"]
        print("### Window %s: %d early training scripts (of %d); the null (mean) squared error %.2f\n" % (wname, len(rows), len(train), float(np.var(y))))
        cv, coef = {}, {}
        for fs, feats in FSETS:
            Fall = arrays(train, feats)[rows]
            keep = Fall.std(axis=0, ddof=1) > 0
            kept = tuple(k for k, kk in zip(feats, keep) if kk)
            if not keep.all():
                print("- %s: dropped for no variance over the early training scripts: %s" % (fs, [k for k, kk in zip(feats, keep) if not kk]))
            F = Fall[:, keep]
            Ft = {t: arrays(ts, feats)[:, keep] for t, ts in (("v17", v17), ("v16", v16))}
            d[fs] = {"F": F, "T": Ft, "feats": kept}
            for t in TREATS:
                X = design(F, era, t, ERAS)
                beta = ols(X, y)
                V = hc1(X, y, beta)
                r2 = 1 - float(np.sum((y - X @ beta) ** 2)) / float(np.sum((y - y.mean()) ** 2))
                coef[(fs, t)] = (beta, V, r2) + press(X, y, beta)
            cv[("OLS", fs)] = coef[(fs, "free")][3]
            Zs = zscores(F, Ft["v17"][d["v17"]["early"]], Ft["v16"][d["v16"]["early"]])
            k, mse, curve = loo_k(Zs[0], y)
            d[fs].update({"k": k, "Z": Zs[0], "D": {"v17": dist(Zs[1], Zs[0]), "v16": dist(Zs[2], Zs[0])}, "curve": curve})
            cv[("kNN", fs)] = mse
        print("\nOLS, era-free (HC1 SE; per SD = the coefficient times the feature's SD over the early training scripts):\n")
        print("| term | B: coef | B: HC1 SE | X: coef | X: HC1 SE | X: z | X: per SD |")
        print("| --- | --- | --- | --- | --- | --- | --- |")
        bB, VB = coef[("B", "free")][:2]
        bX, VX = coef[("X", "free")][:2]
        sdx = d["X"]["F"].std(axis=0, ddof=1)
        print("| const | %+.4f | %.4f | %+.4f | %.4f | %+.2f | |" % (bB[0], math.sqrt(VB[0, 0]), bX[0], math.sqrt(VX[0, 0]), bX[0] / math.sqrt(VX[0, 0])))
        for j, k in enumerate(d["X"]["feats"]):
            if k in d["B"]["feats"]:
                i = d["B"]["feats"].index(k)
                bcell = "%+.4f | %.4f" % (bB[i + 1], math.sqrt(VB[i + 1, i + 1]))
            else:
                bcell = " | "
            seX = math.sqrt(VX[j + 1, j + 1])
            print("| %s | %s | %+.4f | %.4f | %+.2f | %+.3f |" % (k, bcell, bX[j + 1], seX, bX[j + 1] / seX, bX[j + 1] * sdx[j]))
        print("\nFit and cross-validation (leave-one-out squared error; the null %.2f):\n" % float(np.var(y)))
        print("| model | R^2, era-free | LOO error, era-free | given the features: the linear era coefficient (HC1 SE, z, p) | the era dummies' joint Wald test | R^2 with the dummies |")
        print("| --- | --- | --- | --- | --- | --- |")
        trend_z = {}
        for fs, feats in FSETS:
            bt, Vt = coef[(fs, "trend")][:2]
            z = bt[1] / math.sqrt(Vt[1, 1])
            trend_z[fs] = z
            bl, Vl = coef[(fs, "v16 level")][:2]
            R = np.zeros((len(ERAS) - 1, len(bl)))
            for i in range(1, len(ERAS)):
                R[i - 1, 0] = -1
                R[i - 1, i] = 1
            rb = R @ bl
            wald = float(rb @ np.linalg.solve(R @ Vl @ R.T, rb))
            print("| OLS-%s | %.4f | %.3f (%d by refit) | %+.3f per era (%.3f, z %+.2f, p %.3f) | chi2 %.2f, %d df, p %.3f | %.4f |" % (
                fs, coef[(fs, "free")][2], cv[("OLS", fs)], coef[(fs, "free")][4], bt[1], math.sqrt(Vt[1, 1]), z, p_two(z), wald,
                len(ERAS) - 1, chi2_sf(wald, len(ERAS) - 1), coef[(fs, "v16 level")][2]))
        for fs, feats in FSETS:
            c = d[fs]["curve"]
            print("| kNN-%s | | %.3f (k %d; at k 25 %.3f, 100 %.3f, 300 %.3f, 600 %.3f, %d %.3f) | | | |" % (
                fs, cv[("kNN", fs)], d[fs]["k"], c[24], c[99], c[299], c[599], len(c), c[-1]))
        best = min(cv, key=lambda m: cv[m])
        treat = "trend" if abs(trend_z[best[1]]) > 1.96 else "free"
        lead[wname] = (best[0], best[1], treat)
        c10 = cv10({fs: d[fs]["F"] for fs, _ in FSETS}, y)
        print("\nContext, not the rule: 10-fold cross-validated error with kNN's k chosen inside the training folds (the leave-one-out error of "
              "kNN above is the minimum of its own curve, slightly optimistic): " + ", ".join(
                  "%s-%s %.3f" % (m[0], m[1], c10[m]) for m in sorted(c10, key=lambda m: c10[m])))
        print("\nLead by the rule (training data only): %s-%s, the smallest leave-one-out error (%.3f; the next %s-%s %.3f); era treatment %s "
              "(the linear era coefficient of OLS-%s given its features: z %+.2f, %s 1.96).\n" % (
                  best[0], best[1], cv[best], *sorted(cv, key=lambda m: cv[m])[1], sorted(cv.values())[1], treat, best[1], trend_z[best[1]],
                  "beyond" if treat == "trend" else "within"))

    # ------------------------------------------------------------ 4. predictions, bootstrap
    def predict_all(wname, sel):
        """Every model fitted on the early training rows sel; each target's predicted mean step (0 for the scripts with no contact
        before the window's end) and the per-script predictions of its early scripts."""
        d = data[wname]
        out = {}
        for fs, feats in FSETS:
            fit = Fit(d[fs]["F"], d["y_e"], d["era_e"], sel, ERAS, d[fs]["k"])
            for tname in ("v17", "v16"):
                T = d[tname]
                FT = d[fs]["T"][tname][T["early"]]
                idx = fit.neighbours(d[fs]["D"][tname])
                for t in TREATS:
                    ea = 16 if t == "v16 level" or tname == "v16" else 17
                    for fam, p in (("OLS", fit.ols(t, FT, ea)), ("kNN", fit.knn(t, idx, ea))):
                        out[(tname, fam, fs, t)] = (float(p.sum()) / T["n"], p)
        return out

    full = {wname: predict_all(wname, np.arange(len(data[wname]["rows_all"]))) for wname, _ in WINDOWS}
    boot = {wname: defaultdict(list) for wname, _ in WINDOWS}
    for idx in resamples:
        for wname, w in WINDOWS:
            pos = data[wname]["pos"][idx]
            for key, (m, _) in predict_all(wname, pos[pos >= 0]).items():
                boot[wname][key].append(m)

    def pred(wname, key):
        m = full[wname][key][0]
        bs = np.array(boot[wname][key])
        lo, hi = np.percentile(bs, [2.5, 97.5])
        return m, float(bs.std(ddof=1)), float(lo), float(hi)

    keys_models = [(fam, fs) for fam in FAMS for fs, _ in FSETS]
    print("\n## 4. Predictions for v17's 269 scripts\n")
    print("A prediction is the mean over the target's scripts (0 where the first contact comes at or after the window's end); +- 1.96 SE of the "
          "bootstrap (%d resamples within era of the training scripts), the 95 %% percentile interval in brackets. z against the half-real step "
          "on the same scripts with both SEs; paired z: the per-script residual (step less prediction) on the same scripts.\n" % BOOT)
    summary = {}
    for wname, w in WINDOWS:
        n, m, se = half[(wname, "v17")]
        T = data[wname]["v17"]
        print("### Window %s: the half-real step on v17's scripts %s (n %d; %d with a contact before turn %d)\n" % (
            wname, fmt_pi(m, se), n, int(T["early"].sum()), w))
        print("| model | era-free | trend, v17 at era 17 | v16's era level |")
        print("| --- | --- | --- | --- |")
        for fam, fs in keys_models:
            cells = []
            for t in TREATS:
                key = ("v17", fam, fs, t)
                pm, pse, lo, hi = pred(wname, key)
                z = (m - pm) / math.sqrt(se ** 2 + pse ** 2)
                fp = np.zeros(T["n"])
                fp[T["early"]] = full[wname][key][1]
                rn, rm, rse = nsd(T["y"] - fp)
                zp = rm / math.sqrt(rse ** 2 + pse ** 2)
                summary[(wname, fam, fs, t)] = (pm, pse, lo, hi, z, zp)
                mark = " **lead**" if lead[wname] == (fam, fs, t) else ""
                cells.append("%s; z %+.2f, paired z %+.2f%s" % (fmt_pi(pm, pse, lo, hi), z, zp, mark))
            print("| %s-%s | %s |" % (fam, fs, " | ".join(cells)))
        lf = lead[wname]
        pm, pse, lo, hi, z, zp = summary[(wname,) + lf]
        print("\n- Lead %s-%s (%s): the reference for v17's scripts %s; the half-real step %+.2f less it %+.2f, z %+.2f (p %.3f), paired z %+.2f." % (
            lf[0], lf[1], lf[2], fmt_pi(pm, pse, lo, hi), m, m - pm, z, p_two(z), zp))
        for label, (pm2, ph2) in FIRST_ROUND[wname].items():
            z2 = (m - pm2) / math.sqrt(se ** 2 + (ph2 / 1.96) ** 2)
            print("- the first round's reference, %s, %+.2f +- %.2f: z %+.2f" % (label, pm2, ph2, z2))
        e17, e17se = eraonly[wname]
        print("- the era-only line at era 17 (no features) %s: z %+.2f\n" % (fmt_pi(e17, e17se), (m - e17) / math.sqrt(se ** 2 + e17se ** 2)))

    # ------------------------------------------------------------ 5. the symmetric estimate
    print("## 5. The symmetric estimate: the mean of the two halves against the same reference averaged over both script sets\n")
    print("The halves: a on v17's scripts (recorded v17 less the proxy's v16), b on v16's scripts (the proxy's v17 less the recorded v16); "
          "(a + b) / 2 with SE sqrt(SE_a^2 + SE_b^2) / 2. The reference: (prediction on v17's scripts + prediction on v16's) / 2, its SE from the "
          "same bootstrap resamples (v16's scripts are training scripts, so their prediction is in-sample).\n")
    sym = {}
    for wname, w in WINDOWS:
        na, ma, sea = half[(wname, "v17")]
        nb, mb, seb = half[(wname, "v16")]
        ms = (ma + mb) / 2
        ses = math.sqrt(sea ** 2 + seb ** 2) / 2
        print("### Window %s: (a + b) / 2 = (%+.2f %+.2f) / 2 = %s\n" % (wname, ma, mb, fmt_pi(ms, ses)))
        print("| model | era-free | trend (v17 at 17, v16 at 16) | v16's era level |")
        print("| --- | --- | --- | --- |")
        for fam, fs in keys_models:
            cells = []
            for t in TREATS:
                rs = (full[wname][("v17", fam, fs, t)][0] + full[wname][("v16", fam, fs, t)][0]) / 2
                bs = (np.array(boot[wname][("v17", fam, fs, t)]) + np.array(boot[wname][("v16", fam, fs, t)])) / 2
                rse = float(bs.std(ddof=1))
                z = (ms - rs) / math.sqrt(ses ** 2 + rse ** 2)
                sym[(wname, fam, fs, t)] = (rs, rse, z)
                mark = " **lead**" if lead[wname] == (fam, fs, t) else ""
                cells.append("%s; z %+.2f%s" % (fmt_pi(rs, rse), z, mark))
            print("| %s-%s | %s |" % (fam, fs, " | ".join(cells)))
        for label, (pm2, ph2) in FIRST_ROUND[wname].items():
            print("- the first round's reference, %s, %+.2f +- %.2f: z %+.2f" % (label, pm2, ph2, (ms - pm2) / math.sqrt(ses ** 2 + (ph2 / 1.96) ** 2)))
        print("")

    # ------------------------------------------------------------ 6. sanity: v16's scripts
    print("## 6. Sanity: the same models on v16's 266 scripts (training scripts: in-sample)\n")
    for wname, w in WINDOWS:
        nb, mb, seb = half[(wname, "v16")]
        print("### Window %s: their actual step %s\n" % (wname, fmt_pi(mb, seb)))
        print("| model | era-free | trend (at era 16) | v16's era level |")
        print("| --- | --- | --- | --- |")
        for fam, fs in keys_models:
            cells = []
            for t in TREATS:
                pm, pse, lo, hi = pred(wname, ("v16", fam, fs, t))
                mark = " **lead**" if lead[wname] == (fam, fs, t) else ""
                cells.append("%s; actual less it %+.2f%s" % (fmt_pi(pm, pse), mb - pm, mark))
            print("| %s-%s | %s |" % (fam, fs, " | ".join(cells)))
        print("")

    # ------------------------------------------------------------ 7. leave one era out
    print("## 7. Leave one era out: each era's mean step predicted from the other five\n")
    print("Trend: at the era itself (v11 and v16 are extrapolations, v16 one era past the others as v17 is past v16); v16's level: the "
          "previous era's dummy (v12's for v11). +- 1.96 SE; the prediction's SE from %d resamples within era of the other eras; z with both "
          "SEs; chi2 = the sum of the six z^2 (6 df); RMS = the root of the n-weighted mean squared residual.\n" % BOOT_LOEO)
    loeo = {}
    for wname, w in WINDOWS:
        d = data[wname]
        res = defaultdict(dict)
        actual = {}
        for e in ERAS:
            others = tuple(x for x in ERAS if x != e)
            keep = np.where(d["era_e"] != e)[0]
            tgt_all = [i for i, s in enumerate(train) if s["era"] == e]
            n_e = len(tgt_all)
            tgt_early = d["pos"][[i for i in tgt_all if d["early"][i]]]
            actual[e] = nsd(d["y"][tgt_all])
            prev = e - 1 if e > 11 else 12
            Dfull = {fs: dist(d[fs]["Z"][tgt_early], d[fs]["Z"]) for fs, _ in FSETS}

            def one(sel):
                out = {}
                for fs, feats in FSETS:
                    fit = Fit(d[fs]["F"], d["y_e"], d["era_e"], sel, others, d[fs]["k"])
                    FT = d[fs]["F"][tgt_early]
                    idx = fit.neighbours(Dfull[fs])
                    for t in TREATS:
                        ea = prev if t == "v16 level" else e
                        out[("OLS", fs, t)] = float(fit.ols(t, FT, ea).sum()) / n_e
                        out[("kNN", fs, t)] = float(fit.knn(t, idx, ea).sum()) / n_e
                return out

            point = one(keep)
            rnd2 = random.Random(1)
            strata_o = {x: strata[x] for x in others}
            bl = defaultdict(list)
            for _ in range(BOOT_LOEO):
                idx = []
                for x in others:
                    st2 = strata_o[x]
                    idx.extend(st2[rnd2.randrange(len(st2))] for _ in range(len(st2)))
                pos = d["pos"][np.array(idx)]
                for key, v in one(pos[pos >= 0]).items():
                    bl[key].append(v)
            for key, v in point.items():
                res[key][e] = (v, float(np.std(bl[key], ddof=1)))
        keys = [(fam, fs, t) for fam, fs in keys_models for t in TREATS]
        print("### Window %s\n" % wname)
        print("| era | n | actual | " + " | ".join("%s-%s %s" % k for k in keys) + " |")
        print("| --- | --- | --- | " + " | ".join("---" for _ in keys) + " |")
        for e in ERAS:
            n_e, mm, se_e = actual[e]
            cells = []
            for k in keys:
                v, sv = res[k][e]
                cells.append("%+.2f +- %.2f (z %+.2f)" % (v, 1.96 * sv, (mm - v) / math.sqrt(se_e ** 2 + sv ** 2)))
            print("| v%d | %d | %s | %s |" % (e, n_e, fmt_pi(mm, se_e), " | ".join(cells)))
        cells = []
        for k in keys:
            chi = sum((actual[e][1] - res[k][e][0]) ** 2 / (actual[e][2] ** 2 + res[k][e][1] ** 2) for e in ERAS)
            rms = math.sqrt(sum(actual[e][0] * (actual[e][1] - res[k][e][0]) ** 2 for e in ERAS) / sum(actual[e][0] for e in ERAS))
            loeo[(wname,) + k] = (chi, rms)
            cells.append("chi2 %.2f (p %.3f), RMS %.2f" % (chi, chi2_sf(chi, len(ERAS)), rms))
        print("| summary | | | %s |" % " | ".join(cells))
        pooled = sum(actual[e][0] * actual[e][1] for e in ERAS) / sum(actual[e][0] for e in ERAS)
        spread = sum((actual[e][1] - pooled) ** 2 / actual[e][2] ** 2 for e in ERAS)
        lf = lead[wname]
        print("\n- the era means around their pooled mean %+.2f: chi2 %.2f (5 df, p %.3f); the lead %s-%s (%s) with v16 left out: predicted "
              "%+.2f +- %.2f, actual %s\n" % (pooled, spread, chi2_sf(spread, len(ERAS) - 1), lf[0], lf[1], lf[2], res[lf][16][0],
                                              1.96 * res[lf][16][1], fmt_pi(actual[16][1], actual[16][2])))

    # ------------------------------------------------------------ readings
    print("## Readings\n")
    for wname, w in WINDOWS:
        n, m, se = half[(wname, "v17")]
        lf = lead[wname]
        pm, pse, lo, hi, z, zp = summary[(wname,) + lf]
        rs, rse, zs = sym[(wname,) + lf]
        ms = (half[(wname, "v17")][1] + half[(wname, "v16")][1]) / 2
        ses = math.sqrt(half[(wname, "v17")][2] ** 2 + half[(wname, "v16")][2] ** 2) / 2
        alt = "trend" if lf[2] == "free" else "free"
        pa, psa, loa, hia, za, zpa = summary[(wname, lf[0], lf[1], alt)]
        pl, psl, lol, hil, zl, zpl = summary[(wname, lf[0], lf[1], "v16 level")]
        span = [summary[(wname, fam, fs, t)][0] for fam, fs in keys_models for t in TREATS]
        zspan = [summary[(wname, fam, fs, t)][4] for fam, fs in keys_models for t in TREATS]
        zsym = [sym[(wname, fam, fs, t)][2] for fam, fs in keys_models for t in TREATS]
        print("- %s: the half-real step on v17's scripts %s against the lead reference %s-%s %s %s: z %+.2f (paired %+.2f); against the %s "
              "variant %s: z %+.2f; against v16's era level %s: z %+.2f. All twelve variants: references %+.2f..%+.2f, z %+.2f..%+.2f, "
              "below -1.96 in %d of 12." % (
                  wname, fmt_pi(m, se), lf[0], lf[1], lf[2], fmt_pi(pm, pse, lo, hi), z, zp, alt, fmt_pi(pa, psa, loa, hia), za,
                  fmt_pi(pl, psl, lol, hil), zl, min(span), max(span), min(zspan), max(zspan), sum(1 for x in zspan if x < -1.96)))
        print("  The symmetric estimate %s against the lead's reference averaged over both script sets %s: z %+.2f; all twelve variants: "
              "z %+.2f..%+.2f, below -1.96 in %d of 12." % (fmt_pi(ms, ses), fmt_pi(rs, rse), zs, min(zsym), max(zsym),
                                                            sum(1 for x in zsym if x < -1.96)))
        chi, rms = loeo[(wname,) + lf]
        print("  The lead's leave-one-era-out check: chi2 %.2f over the six eras (6 df, p %.3f), RMS %.2f." % (chi, chi2_sf(chi, len(ERAS)), rms))


if __name__ == "__main__":
    main(sys.argv[1:])
