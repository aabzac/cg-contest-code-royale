"""The price of the kiting rollout's decisions on the arena (2026-11-14, second round: the critic's last mechanism request).

Input (replays/study/gold-v17-2026-11-14 by default; PriceProbe.java beside this file wrote the first three):
  prices.csv        one row per decision: a turn of v17's 270 recorded Gold placement games where v16's answer differs from v17's
                    recorded lines (answers-v16.csv, same = 0). On the recorded state at the start of the turn (the record replayed
                    through cr.core.Rules with both players' recorded lines, as Follow / CgValidate rebuild it) and with the
                    opponent's recorded lines fixed: r1 the recorded turn; c1 the turn with v16's answer (queen and TRAIN lines) in
                    place of v17's; r3 the recorded three turns; c3 v16's answer on the turn, then v17's recorded lines on the next
                    two. For each: kd / td the HP our queen loses to knights / to towers (ArenaProbe's split, summed over the
                    turns), loss (all sources), hp at the end, nearK (the distance to the nearest enemy knight at the end, -1 none),
                    k250, cov (the own towers covering her at the end), qx, qy; and the start state's hp0, nearK0, k250_0, cov0;
  prices-check.csv  the second path: ArenaProbe.game (the v13 study's probe, unchanged) on the record with our lines of turn t
                    replaced by v16's answer, rebuilt from turn 0 by its own code, beside PriceProbe's values;
  prices.log        PriceProbe's stdout: the HUD check (the record's HP reproduced), the second path, v16's answers regenerated;
  answers-v16.csv   the decision set and the 270 games;
  probe-v17/turns.csv, probe-v16/turns.csv, proxy.csv  the first round's data: ArenaProbe on the unmodified records (the recorded
                    path's check here) and, through hp.py's own loaders (imported from beside this file), the raw arena step and the
                    half-real step that the per-game sums are set beside.
Definitions:
  price          v16's loss less v17's on the same state, positive = v17's decision saved HP: (i) one turn, c1 less r1; (ii) three
                 turns, c3 less r3; by source: knights (kd), towers (td), both (kd + td);
  phase          the decision's turn: 0-49, 50-99, 100-199, 200-249;
  v17's choice   the forms of v17's recorded queen line and v16's answer as footprint.py reads them (MOVE; BUILD of the touched
                 site, where she stays: a top-up or a new structure; BUILD of another site: a walk to it);
  cover class    cov0, the own towers covering her at the start of the turn (0, 1, 2, 3, 4+);
  per-game sums  a game's prices summed over its decisions on turns 0-49 / 0-99 / all, over v17's 270 games (0 where none).
Uncertainty: v17's games resampled (2000 resamples drawn with random.Random(1) as hp.py's boot_diff draws them, one version),
95 % percentile interval; a per-decision mean is a ratio (the prices summed over the resampled games' decisions / their count).
Usage (from the repository root):
  python -B -I docs/data/study-2026-11-14-v17-kiting/price.py [--dir replays/study/gold-v17-2026-11-14]
Output: stdout (price.txt beside this file).
"""
import csv
import hashlib
import os
import random
import re
import sys
from collections import Counter, defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hp  # noqa: E402  (the first round's loaders and bootstrap, unchanged)

BOOT = 2000
PHASES = (("0-49", 0, 50), ("50-99", 50, 100), ("100-199", 100, 200), ("200-249", 200, 250))
NAMES = {"M": "MOVE", "Bt": "BUILD of the touched site", "Bw": "BUILD of another site (a walk)", "W": "WAIT"}
KINDS = (("both MOVE, to another point", "another MOVE (both MOVE, to another point)"),
         ("v17 BUILD of the touched site where v16 MOVE", "stand: v17 BUILDs the touched site where v16 MOVEs"),
         ("v17 BUILD of another site (a walk) where v16 MOVE", "walk: v17 BUILDs another site (walks to it) where v16 MOVEs"),
         ("v17 MOVE where v16 BUILD of the touched site", "v17 MOVEs where v16 BUILDs the touched site"),
         ("v17 MOVE where v16 BUILD of another site (a walk)", "v17 MOVEs where v16 walks by BUILD"))
STR = {"upload", "recQueen", "recTrain", "botQueen", "botTrain"}


def form(line, touched):
    """As footprint.py."""
    p = line.split()
    if p[0] == "MOVE":
        return "M"
    if p[0] == "BUILD":
        return "Bt" if int(p[1]) == touched else "Bw"
    return "W"


def kind(rec, bot, touched):
    """As footprint.py."""
    fr, fb = form(rec, touched), form(bot, touched)
    if fr == "M" and fb == "M":
        return "both MOVE, to another point"
    if fr == fb == "Bt":
        return "both BUILD the touched site, another structure"
    if fr == fb == "Bw":
        return "both walk by BUILD, another site or structure"
    return "v17 %s where v16 %s" % (NAMES[fr], NAMES[fb])


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def pct(x, n):
    return 100.0 * x / n if n else float("nan")


class Boot:
    """v17's games resampled: M[r, g] = how often game g is drawn in resample r (random.Random(1), one version, as boot_diff)."""

    def __init__(self, games):
        self.games = games
        self.ix = {g: i for i, g in enumerate(games)}
        rnd = random.Random(1)
        n = len(games)
        self.M = np.zeros((BOOT, n))
        for r in range(BOOT):
            for _ in range(n):
                self.M[r, rnd.randrange(n)] += 1

    def vec(self, rows, f, sel=None):
        """Per game: the sum of f over the selected decisions and their count."""
        s, c = np.zeros(len(self.games)), np.zeros(len(self.games))
        for r in rows:
            if sel is None or sel(r):
                i = self.ix[r["gid"]]
                s[i] += f(r)
                c[i] += 1
        return s, c

    @staticmethod
    def _q(vals):
        vals = np.sort(vals)
        n = len(vals)
        return vals[int(0.025 * n)], vals[int(0.975 * n)]

    def ratio(self, s, c):
        """A per-decision mean and its interval; resamples without a decision in the cell are left out (their number is returned)."""
        if c.sum() == 0:
            return float("nan"), float("nan"), float("nan"), BOOT
        num, den = self.M @ s, self.M @ c
        ok = den > 0
        lo, hi = self._q(num[ok] / den[ok])
        return s.sum() / c.sum(), lo, hi, int((~ok).sum())

    def per_game(self, s):
        """The mean over all games of a per-game value (games without a decision count 0) and its interval."""
        lo, hi = self._q(self.M @ s / len(self.games))
        return s.mean(), lo, hi


def ci(t, d=3):
    m, lo, hi = t[:3]
    if m != m:
        return "-"
    f = "%+." + str(d) + "f"
    return (f + " (" + f + ".." + f + ")") % (m, lo, hi)


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    base = arg("--dir", os.path.join("replays", "study", "gold-v17-2026-11-14"))
    P = {k: os.path.join(base, *k.split("/")) for k in ("prices.csv", "prices-check.csv", "prices.log", "answers-v16.csv",
                                                       "probe-v17/turns.csv", "probe-v16/turns.csv", "proxy.csv")}
    print("# The price of the kiting rollout's decisions: v16's answer in place of v17's on v17's recorded Gold states (price.py)")
    print()
    for k, p in P.items():
        print("input %s sha256 %s" % (k, sha(p)))
    print()

    # ------------------------------------------------------------------ data
    ans = defaultdict(dict)
    with open(P["answers-v16.csv"], encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ans[int(r["gid"])][int(r["t"])] = r
    games = sorted(ans)
    dec_set = {(g, t) for g in ans for t, r in ans[g].items() if r["same"] != "1"}
    rows = []
    with open(P["prices.csv"], encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = {}
            for k, v in r.items():
                d[k] = v if k in STR else (float(v) if "nearK" in k else int(v))
            rows.append(d)
    for r in rows:
        r["p1k"] = r["c1kd"] - r["r1kd"]
        r["p1t"] = r["c1td"] - r["r1td"]
        r["p1"] = r["p1k"] + r["p1t"]
        r["p3k"] = r["c3kd"] - r["r3kd"]
        r["p3t"] = r["c3td"] - r["r3td"]
        r["p3"] = r["p3k"] + r["p3t"]
        r["kind"] = kind(r["recQueen"], r["botQueen"], r["touched"])
        r["phase"] = next(n for n, lo, hi in PHASES if lo <= r["t"] < hi)
        r["covc"] = min(r["cov0"], 4)
    B = Boot(games)

    # ------------------------------------------------------------------ 1. checks
    print("## 1. The checks")
    print()
    got = {(r["gid"], r["t"]) for r in rows}
    print("- the decisions: %d rows of prices.csv in %d games; answers-v16.csv has %d games and %d turns with same = 0 in %d games; the two sets "
          "of (game, turn) %s" % (len(rows), len({r["gid"] for r in rows}), len(games), len(dec_set), len({g for g, _ in dec_set}),
                                  "are equal" if got == dec_set and len(got) == len(rows) else "DIFFER (%d only in prices.csv, %d only in the answers)" % (
                                      len(got - dec_set), len(dec_set - got))))
    print("- PriceProbe's own checks (prices.log):")
    for line in open(P["prices.log"], encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith(("games ", "recorded lines", "plays reaching", "turns of the plays", "hud check", "second path", "  c1", "  c3", "regen check", "  regen", "  hud",
                            "  second", "  recorded")) or line.startswith("-> "):
            print("    " + line.replace("\\", "/"))
    # the second path, recounted from the csv
    cmp = defaultdict(lambda: [0, 0])
    nchk = alleq = 0
    with open(P["prices-check.csv"], encoding="utf-8") as f:
        rd = csv.reader(f)
        h = next(rd)
        fields = [c[5:] for c in h[2::2]]
        for r in rd:
            nchk += 1
            ok = True
            for k, fld in enumerate(fields):
                m, p = r[2 + 2 * k], r[3 + 2 * k]
                if m == "NA" and p == "NA":
                    continue
                cmp[fld][0] += 1
                if m == p:
                    cmp[fld][1] += 1
                else:
                    ok = False
            alleq += ok
    print("- the second path recounted from prices-check.csv (ArenaProbe.game on the record with our lines of turn t replaced by v16's answer, rebuilt "
          "from turn 0; its rows t..t+3): %d decisions, every field equal on %d; by field (compared / equal): %s" % (
              nchk, alleq, ", ".join("%s %d/%d" % (k, v[0], v[1]) for k, v in sorted(cmp.items()))))
    # the recorded path against the first round's probe (ArenaProbe on the unmodified record), every decision
    probe = {}
    with open(P["probe-v17/turns.csv"], encoding="utf-8") as f:
        rd = csv.reader(f)
        h = next(rd)
        ix = {k: h.index(k) for k in ("gid", "us", "t", "hp", "hpAfter", "kd", "td", "qx", "qy", "k250", "nearK", "towersCov")}
        for x in rd:
            if x[ix["us"]] != "1":
                continue
            probe[(int(x[ix["gid"]]), int(x[ix["t"]]))] = {k: (float(x[i]) if k in ("nearK", "qx", "qy") else int(x[i])) for k, i in ix.items()}
    chk = defaultdict(lambda: [0, 0])

    def same(name, a, b, tol=0.0):
        chk[name][0] += 1
        chk[name][1] += abs(a - b) <= tol

    for r in rows:
        g, t = r["gid"], r["t"]
        p0 = probe.get((g, t))
        if p0 is None:
            chk["a probe row at t"][0] += 1
            continue
        same("hp0", r["hp0"], p0["hp"])
        same("nearK0 (to the probe's rounding)", r["nearK0"], p0["nearK"], 0.5005)
        same("k250_0", r["k250_0"], p0["k250"])
        same("cov0", r["cov0"], p0["towersCov"])
        same("r1kd", r["r1kd"], p0["kd"])
        same("r1td", r["r1td"], p0["td"])
        same("r1hp (hpAfter)", r["r1hp"], p0["hpAfter"])
        p1 = probe.get((g, t + 1))
        if p1 is not None:
            for a, b, tol in (("r1hp", "hp", 0), ("r1nearK", "nearK", 0.5005), ("r1k250", "k250", 0), ("r1cov", "towersCov", 0), ("r1qx", "qx", 0), ("r1qy", "qy", 0)):
                same(a + " = row t+1", r[a], p1[b], tol)
        win = [probe.get((g, t + k)) for k in range(r["r3turns"])]
        if all(w is not None for w in win) and win:
            same("r3kd = sum of rows t..", r["r3kd"], sum(w["kd"] for w in win))
            same("r3td = sum of rows t..", r["r3td"], sum(w["td"] for w in win))
            same("r3hp = hpAfter of the last row", r["r3hp"], win[-1]["hpAfter"])
        p3 = probe.get((g, t + 3)) if r["r3turns"] == 3 else None
        if p3 is not None:
            for a, b, tol in (("r3hp", "hp", 0), ("r3nearK", "nearK", 0.5005), ("r3k250", "k250", 0), ("r3cov", "towersCov", 0), ("r3qx", "qx", 0), ("r3qy", "qy", 0)):
                same(a + " = row t+3", r[a], p3[b], tol)
    print("- the recorded plays r1 / r3 against the first round's probe-v17/turns.csv (ArenaProbe on the unmodified record), every decision "
          "(compared / equal): %s" % ", ".join("%s %d/%d" % (k, v[0], v[1]) for k, v in chk.items()))
    over = Counter()
    excess = Counter()
    for r in rows:
        for pth in ("r1", "c1", "r3", "c3"):
            if r[pth + "kd"] + r[pth + "td"] != r[pth + "loss"]:
                over[pth] += 1
                excess[r[pth + "loss"] - r[pth + "kd"] - r[pth + "td"]] += 1
    gl = [line.strip() for line in open(P["prices.log"], encoding="utf-8") if line.strip().startswith("split gap:")]
    pushed = 0
    for x in gl:
        hits = re.findall(r"enemy tower \d+ of range (\d+): ([\d.]+) away after the turn, ([\d.]+) with the knights removed", x)
        pushed += any(float(a) < int(rr) <= float(b) for rr, a, b in hits)
    capped = sum(v for k, v in excess.items() if k < 0)
    print("- ArenaProbe's split counts each source alone: plays where kd + td differs from the play's whole loss: %s; the whole loss less kd + td "
          "there: %s. PriceProbe diagnoses every such turn (%d turns in prices.log); on %d of them an enemy tower's range, the one it shoots with on "
          "the turn, holds her position after the turn but not her position in td's copy, where the enemy knights are removed: their collisions "
          "push her into the tower's range, so that hit needs both sources and neither one-source copy sees it. A death capping the loss below "
          "kd + td (the other way the two can differ): %d plays. The prices by both sources below leave such hits out; the whole-loss rows of "
          "section 2 keep them:" % (", ".join("%s %d" % (p, over[p]) for p in ("r1", "c1", "r3", "c3")),
                                    ", ".join("%+d on %d" % (k, v) for k, v in sorted(excess.items())) or "none", len(gl), pushed, capped))
    for x in gl:
        print("    " + x)
    short = sum(1 for r in rows if r["r3turns"] < 3)
    uneq = sum(1 for r in rows if r["r3turns"] != r["c3turns"])
    print("- three-turn plays cut short (the game over or the record ended): %d decisions; the recorded and v16's play resolve different numbers of "
          "turns on %d" % (short, uneq))
    print()

    # ------------------------------------------------------------------ 2. the prices
    print("## 2. The prices, a decision (v16's loss less v17's on the same state; positive = v17's decision saved HP)")
    print()
    print("Interval: v17's games resampled (2000, random.Random(1)), 95 % percentile; a decision's mean is the ratio of the resampled sums.")
    print()
    print("| window, source | decisions | v17's loss (the record), a decision | v16's loss (its answer), a decision | price, a decision (95 %) | sum over the decisions |")
    print("| --- | --- | --- | --- | --- | --- |")
    for label, rk, ck in (("1 turn, knights", "r1kd", "c1kd"), ("1 turn, towers", "r1td", "c1td"), ("3 turns, knights", "r3kd", "c3kd"),
                          ("3 turns, towers", "r3td", "c3td")):
        s, c = B.vec(rows, lambda r, rk=rk, ck=ck: r[ck] - r[rk])
        print("| %s | %d | %.3f | %.3f | %s | %+d |" % (label, len(rows), sum(r[rk] for r in rows) / len(rows), sum(r[ck] for r in rows) / len(rows),
                                                      ci(B.ratio(s, c)), int(s.sum())))
    for label, f in (("1 turn, both sources", lambda r: r["p1"]), ("3 turns, both sources", lambda r: r["p3"]),
                     ("turns t+1 and t+2 alone, knights (3 turns less 1)", lambda r: r["p3k"] - r["p1k"])):
        s, c = B.vec(rows, f)
        print("| %s | %d | | | %s | %+d |" % (label, len(rows), ci(B.ratio(s, c)), int(s.sum())))
    for label, rk, ck in (("1 turn, the whole loss (the state's own resolution)", "r1loss", "c1loss"), ("3 turns, the whole loss", "r3loss", "c3loss")):
        s, c = B.vec(rows, lambda r, rk=rk, ck=ck: r[ck] - r[rk])
        print("| %s | %d | %.3f | %.3f | %s | %+d |" % (label, len(rows), sum(r[rk] for r in rows) / len(rows), sum(r[ck] for r in rows) / len(rows),
                                                      ci(B.ratio(s, c)), int(s.sum())))
    print()

    # ------------------------------------------------------------------ 3. how many decisions cost HP
    print("## 3. How many decisions cost HP")
    print()
    print("| window, source | price < 0: v17's choice lost more (95 %) | price = 0 | price > 0: v17's choice saved (95 %) | HP saved on the > 0 | HP lost on the < 0 | net |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for label, key in (("1 turn, knights", "p1k"), ("1 turn, both", "p1"), ("3 turns, knights", "p3k"), ("3 turns, both", "p3")):
        neg = [r for r in rows if r[key] < 0]
        pos = [r for r in rows if r[key] > 0]
        sn, cn = B.vec(rows, lambda r, key=key: 100.0 * (r[key] < 0))
        sp, cp = B.vec(rows, lambda r, key=key: 100.0 * (r[key] > 0))
        mn, ln, hn, _ = B.ratio(sn, cn)
        mp, lp, hp_, _ = B.ratio(sp, cp)
        print("| %s | %d (%.1f %%, %.1f..%.1f) | %d (%.1f %%) | %d (%.1f %%, %.1f..%.1f) | %+d | %+d | %+d |" % (
            label, len(neg), mn, ln, hn, len(rows) - len(neg) - len(pos), pct(len(rows) - len(neg) - len(pos), len(rows)), len(pos), mp, lp, hp_,
            sum(r[key] for r in pos), sum(r[key] for r in neg), sum(r[key] for r in rows)))
    print()
    for label, key in (("1 turn, knights", "p1k"), ("3 turns, knights", "p3k")):
        c = Counter(r[key] for r in rows)
        print("- the price's distribution, %s: %s" % (label, ", ".join("%+d: %d" % (k, c[k]) for k in sorted(c))))
    for w in ("1", "3"):
        dr = [r for r in rows if r["r" + w + "hp"] == 0]
        dc = [r for r in rows if r["c" + w + "hp"] == 0]
        alive = [r for r in dr if r["c" + w + "hp"] > 0]
        cut = sum(1 for r in alive if r["c" + w + "turns"] < int(w))
        print("- plays ending with her death, %s turn%s: the record %d, v16's answer %d (v16's answer survives where the record dies on %d, %d of them "
              "only because the record, and so the play, ends with v17's death before the window does; dies where the record survives on %d)" % (
                  w, "" if w == "1" else "s", len(dr), len(dc), len(alive), cut, sum(1 for r in dc if r["r" + w + "hp"] > 0)))
    print()

    # ------------------------------------------------------------------ 4-6. by phase, choice, cover
    def table(title, classes, sel_of, note=None):
        print(title)
        print()
        if note:
            print(note)
            print()
        print("| class | decisions | v17's loss to knights, 1 turn | price, 1 turn, knights (95 %) | price, 3 turns, knights (95 %) | price, 3 turns, both "
              "(95 %) | cost HP / saved HP, 3 turns, both |")
        print("| --- | --- | --- | --- | --- | --- | --- |")
        for cls, label in classes:
            sub = [r for r in rows if sel_of(r) == cls]
            if not sub:
                print("| %s | 0 | | | | | |" % label)
                continue
            cells = []
            for key in ("p1k", "p3k", "p3"):
                s, c = B.vec(rows, lambda r, key=key: r[key], lambda r, cls=cls: sel_of(r) == cls)
                m, lo, hi, dropped = B.ratio(s, c)
                cells.append(ci((m, lo, hi)) + (" [%d resamples empty]" % dropped if dropped else ""))
            print("| %s | %d | %.3f | %s | %d / %d |" % (label, len(sub), sum(r["r1kd"] for r in sub) / len(sub), " | ".join(cells),
                                                         sum(1 for r in sub if r["p3"] < 0), sum(1 for r in sub if r["p3"] > 0)))
        print()

    table("## 4. By phase (the decision's turn)", [(n, n) for n, _, _ in PHASES], lambda r: r["phase"])
    kc = Counter(r["kind"] for r in rows)
    extra = [(k, k) for k in kc if k not in dict(KINDS)]
    table("## 5. By v17's choice (v17's recorded queen line against v16's answer)", list(KINDS) + extra, lambda r: r["kind"],
          "Counts as footprint.txt 3c: %s." % "; ".join("%s %d" % (k, kc[k]) for k, _ in list(KINDS) + extra))
    table("## 6. By the cover class (own towers covering her at the start of the turn)", [(c, "%d%s" % (c, "+" if c == 4 else "")) for c in range(5)],
          lambda r: r["covc"])
    print("By phase and choice (price, 3 turns, knights, a decision; decisions in brackets):")
    print()
    print("| choice | %s |" % " | ".join(n for n, _, _ in PHASES))
    print("| --- |%s" % (" --- |" * len(PHASES)))
    for k, label in KINDS:
        cells = []
        for n, _, _ in PHASES:
            sub = [r for r in rows if r["kind"] == k and r["phase"] == n]
            cells.append("%+.3f (%d)" % (sum(r["p3k"] for r in sub) / len(sub), len(sub)) if sub else "-")
        print("| %s | %s |" % (label, " | ".join(cells)))
    print()

    # ------------------------------------------------------------------ 7. where she ends
    print("## 7. Where she ends: the nearest enemy knight and the cover at the end of the play (v17's record less v16's answer)")
    print()
    print("| class | decisions | nearK at the end, 1 turn: v17 less v16 (95 %) | the same, 3 turns | cov at the end, 1 turn: v17 less v16 | 3 turns | "
          "no knight within 250 at the end, 1 turn: v17 / v16 | 3 turns: v17 / v16 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for cls, label in [("all", "all decisions")] + list(KINDS):
        sel = (lambda r: True) if cls == "all" else (lambda r, cls=cls: r["kind"] == cls)
        sub = [r for r in rows if sel(r)]
        if not sub:
            print("| %s | 0 | | | | | | |" % label)
            continue
        cells = []
        for w in ("1", "3"):
            s, c = B.vec(rows, lambda r, w=w: r["r" + w + "nearK"] - r["c" + w + "nearK"], lambda r, w=w: sel(r) and r["r" + w + "nearK"] >= 0 and r["c" + w + "nearK"] >= 0)
            cells.append(ci(B.ratio(s, c), 1) + " [n %d]" % int(c.sum()))
        for w in ("1", "3"):
            s, c = B.vec(rows, lambda r, w=w: r["r" + w + "cov"] - r["c" + w + "cov"], sel)
            cells.append(ci(B.ratio(s, c), 3))
        for w in ("1", "3"):
            cells.append("%.1f %% / %.1f %%" % (pct(sum(1 for r in sub if r["r" + w + "k250"] == 0), len(sub)), pct(sum(1 for r in sub if r["c" + w + "k250"] == 0), len(sub))))
        print("| %s | %d | %s |" % (label, len(sub), " | ".join(cells)))
    print()

    # ------------------------------------------------------------------ 8. per-game sums beside the arena steps
    print("## 8. The prices summed over a game, beside the measured arena steps")
    print()
    a16 = hp.load_arena("v16", os.path.join(base, "probe-v16"))
    a17 = hp.load_arena("v17", os.path.join(base, "probe-v17"))
    raw = {}
    for w in ("0-49", "0-99"):
        st = lambda g, w=w: hp.mean(v["kd"][w] for v in g)
        lo, hi = hp.boot_diff(a16, a17, st)
        raw[w] = (st(a17) - st(a16), lo, hi)
    rec17 = {v["gid"]: v for v in a17}
    prox = list(csv.DictReader(open(P["proxy.csv"], encoding="utf-8")))
    by = defaultdict(dict)
    for r in prox:
        by[int(r["gid"])][r["bot"]] = r
    v17s = sorted(g for g, d in by.items() if "v16" in d and "v17" in d and d["v16"]["version"] == "v17")
    half = {}
    for w, lo_, hi_ in (("0-49", 0, 50), ("0-99", 0, 100)):
        half[w] = hp.nsd([hp.psum(by[g]["v17"], "kd", lo_, hi_) - hp.psum(by[g]["v16"], "kd", lo_, hi_) for g in v17s])
    missing = [g for g in games if g not in rec17]
    print("- v17's games: %d in answers-v16.csv, %d of them in hp.py's placement set (missing %s); %d decisions fall in games outside it" % (
        len(games), len(games) - len(missing), missing, sum(1 for r in rows if r["gid"] not in rec17)))
    print("- the measured steps are v17's loss less v16's (negative = v17 lost less); the price sums are v16's loss less v17's, so a sum is set "
          "beside the step with its sign turned (+ = v17 lost less in both):")
    for w in ("0-49", "0-99"):
        d, lo, hi = raw[w]
        n, m, h = half[w]
        print("  - turns %s: the raw arena step (hp.py check 1, v17's 270 games less v16's 270, different opponents) %+.2f (%+.2f..%+.2f), turned %+.2f "
              "(%+.2f..%+.2f); the half-real step on v17's scripts (hp.py check 3, recorded v17 less the proxy's v16 playing the whole game) %+.2f +- %.2f "
              "(n %d), turned %+.2f; v17's recorded HP to knights a game %.2f" % (w, d, lo, hi, -d, -hi, -lo, m, h, n, -m,
                                                                                hp.mean(rec17[g]["kd"][w] for g in games if g in rec17)))
    print()
    print("| a game (v17's 270 games, 0 where no decision) | decisions a game | v17's loss on them, 1 turn, knights | v16's answers' loss, 1 turn, knights | "
          "1 turn, knights (95 %) | 1 turn, both | 3 turns, knights | 3 turns, both | turned arena step, raw | turned half-real step |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    sums = {}
    for w, lo_, hi_ in (("0-49", 0, 50), ("0-99", 0, 100), ("0-249", 0, 250)):
        sel = lambda r, lo_=lo_, hi_=hi_: lo_ <= r["t"] < hi_
        cells = []
        for key in ("p1k", "p1", "p3k", "p3"):
            s, _ = B.vec(rows, lambda r, key=key: r[key], sel)
            sums[(w, key)] = B.per_game(s)
            cells.append(ci(sums[(w, key)], 2))
        nd = sum(1 for r in rows if sel(r))
        rawc = "%+.2f (%+.2f..%+.2f)" % (-raw[w][0], -raw[w][2], -raw[w][1]) if w in raw else ""
        halfc = "%+.2f +- %.2f" % (-half[w][1], half[w][2]) if w in half else ""
        print("| turns %s | %.2f | %.2f | %.2f | %s | %s | %s |" % (w, nd / len(games), sum(r["r1kd"] for r in rows if sel(r)) / len(games),
                                                                 sum(r["c1kd"] for r in rows if sel(r)) / len(games), " | ".join(cells), rawc, halfc))
    print()
    for w in ("0-49", "0-99"):
        print("- turns %s, knights: the one-turn sum %+.2f is %.0f %% of the turned half-real step (%+.2f) and %.0f %% of the turned raw step (%+.2f); the "
              "three-turn sum %+.2f is %.0f %% and %.0f %%" % (
                  w, sums[(w, "p1k")][0], pct(sums[(w, "p1k")][0], -half[w][1]), -half[w][1], pct(sums[(w, "p1k")][0], -raw[w][0]), -raw[w][0],
                  sums[(w, "p3k")][0], pct(sums[(w, "p3k")][0], -half[w][1]), pct(sums[(w, "p3k")][0], -raw[w][0])))
    consec = sum(1 for r in rows if (r["gid"], r["t"] + 1) in got or (r["gid"], r["t"] + 2) in got)
    nxt = sum(1 for r in rows if (r["gid"], r["t"] + 1) in got)
    runs = []
    per = defaultdict(list)
    for g, t in got:
        per[g].append(t)
    for g in games:
        ts = sorted(per.get(g, []))
        k = 0
        for i, t in enumerate(ts):
            k += 1
            if i + 1 == len(ts) or ts[i + 1] != t + 1:
                runs.append(k)
                k = 0
    print("- the windows overlap: %d of the %d decisions (%.1f %%) have another decision on one of the next two turns of their game (%d on the very next), "
          "so the three-turn sums count the HP of one turn up to three times; the decisions form %d runs of consecutive turns, %.2f decisions a run "
          "(the longest %d)" % (consec, len(rows), pct(consec, len(rows)), nxt, len(runs), sum(runs) / float(len(runs)), max(runs)))
    print()
    print("Why the sums are not the arena step (they are not additive):")
    print("1. A price changes one decision in v17's game and keeps the rest of v17's record: in (i) the game is v17's again from the next turn, in (ii)"
          " two turns later. In v16's own games the first different decision (median turn 27, footprint.txt) moves the queen elsewhere, and every"
          " later turn starts from v16's positions under v16's rules: other contact turns, other knight paths, other decisions. The prices are"
          " marginal effects along v17's trajectory, not the difference of two trajectories; they add up only if each decision's effect is local"
          " and the effects do not interact, and the overlap above shows they share the turns they act on.")
    print("2. Each window sees part of a decision's effect: one turn only the immediate HP (a knight in reach or not), three turns the next two turns"
          " under v17's recorded commands; what the position is worth later (the episode's length, the next wave) is outside both. The three-turn"
          " windows overlap (above), so their sum counts some HP twice or three times, while the one-turn sum leaves out the delayed part.")
    print("3. The 2,035 contact turns where v16 answers as v17 did (footprint.txt 3c) and the turns without contact price 0 here, though in v16's"
          " own games they are reached from other states; the contacts v17 avoided altogether are not decisions at all.")
    print("4. The raw arena step compares v17's 270 games with v16's 270 against different opponents (its interval is about +-1.4 HP on turns"
          " 0-49) and carries the field difference (hp.txt section 3: +0.99 on turns 0-49 for bot v16 on v17's scripts against v16's). The half-real"
          " step on v17's scripts removes the field, but there the proxy's v16 plays the whole game from its own positions (point 1), against the"
          " opponent's recorded commands, as here.")
    print()
    print("The counterfactual's crudeness:")
    print("- the later turns keep v17's recorded commands: in (ii) the two turns after the decision are v17's lines, chosen for v17's positions; a"
          " MOVE target (a kiting point 200 from where v17 stood) is another heading from v16's position, and a BUILD of a site she no longer"
          " touches becomes a walk to it. Neither bot would have chosen those lines from the counterfactual position;")
    print("- the opponent does not react: its queen's moves, its builds and its trainings are its recorded lines; only its knights react, since they"
          " move by the rules toward wherever our queen is;")
    print("- the price counts our queen's HP inside the window and nothing else: a stand is a top-up of the tower she touches (footprint.txt 3d),"
          " whose HP and range pay later (the range used on the turn is the one set at the end of the previous turn), so most of its value lies"
          " outside one turn and part outside three; the tower's own HP, the knights killed and the gold are not priced;")
    print("- ArenaProbe's split counts each source alone (kd with the enemy towers silenced, td with the enemy knights removed): a tower hit that"
          " needs the knights' push falls in neither (section 1 lists every such turn; the whole-loss rows of section 2 include them).")


if __name__ == "__main__":
    main(sys.argv[1:])
