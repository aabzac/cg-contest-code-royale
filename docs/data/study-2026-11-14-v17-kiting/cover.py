"""The cover and the contacts in v17's Gold games beside v16's (2026-11-14): the README's checks 5 (the cover tripwire) and
6 (the HP a contact turn), with the local column of check 8.

Input: ArenaProbe's turns.csv (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java; probe.sh beside this file) for
the 270 placement games of each version (probe-v17, probe-v16; the placement snapshots' game lists, 90 an upload, are
asserted) and for the local games of v17 and of v16 against v16, rival1, rival and field (local-<bot>-vs-<opp>; 200 maps
1 + 397 k, both seats, game id = seed * 10 + our seat). Our queen's rows only (us = 1).

Definitions (the probe's columns; turn t is the state before the turn):
  a contact turn      k250 > 0: an enemy knight within 250 of our queen (the v16 study's definition, here from turn 0);
  covered             towersCov >= 1: her position inside the range of at least one own tower (>= 2, >= 3, >= 4 likewise);
  HP to knights       kd, the HP she loses to knights on the turn; "a contact turn's HP" is the kd summed over the contact
                      turns of a set divided by their number (a pooled ratio over the games);
  nearK               the distance to the nearest enemy knight, its mean over the contact turns (pooled);
  an episode          a run of consecutive contact turns; it begins on a contact turn after a turn without one (or on the
                      game's first row); its HP is the kd summed over its turns; by the phase of its first turn;
  phases              turns 0-24, 25-49, 0-49, 50-99, 0-99, 100-199, 200-249, 0-249 (t in [a, b)).
Per-game measures are means over all games of a version (a game that ended earlier counts 0 in the later phases); shares
and per-turn HP are ratios of sums over the games.
Uncertainty, arena: v17 less v16 with a bootstrap over games resampled within each version (2000 resamples, seed 1, 95 %
interval; the v16 study's boot_diff: one random.Random(1) a measure, v17's games drawn before v16's in each resample, so
every measure sees the same resamples). Local: v17 less v16 against the same opponent, paired by game id (the same map and
seat), mean difference +- 1.96 SE; for a ratio of sums R = sum(y) / sum(x) the paired difference uses the linearised
per-game value (y - R x) / mean(x) of each arm (the delta method).
Reading of the tripwire (README check 5, the experiment's bar 5): it fails if the covered share of the contact turns on
turns 0-99 is lower for v17 than for v16 by more than 2 points (the point estimate); the interval's place against -2 is
printed beside it. The same for turns 0-249 as context.

Usage (from the repository root):
  python -B -I docs/data/study-2026-11-14-v17-kiting/cover.py [--dir replays/study/gold-v17-2026-11-14]
Output: stdout (cover.txt beside this file). The local column is printed for each opponent whose two directories hold a
games.csv; the script checks that probe-run.log ends with the sha256 lines (the local runs complete) and says so.
"""
import hashlib
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "study-2026-11-09-v13-gold"))
from probe_tables import by_game, read  # noqa: E402

AGENTS = {"v16": {6881398: ("arena-6881398-games-2026-11-14.json", "arena-6881398-placement-2026-11-14.json"),
                  6881967: ("arena-6881967-games-2026-11-14.json", "arena-6881967-placement-2026-11-14.json"),
                  6882053: ("arena-6882053-games-2026-11-14.json", "arena-6882053-placement-2026-11-14.json")},
          "v17": {6882833: ("arena-6882833-games-2026-11-14.json", "arena-6882833-placement-2026-11-14.json"),
                  6882862: ("arena-6882862-games-2026-11-14.json", "arena-6882862-placement-2026-11-14.json"),
                  6882887: ("arena-6882887-games-2026-11-14.json", "arena-6882887-placement-2026-11-14.json")}}
OPP = ("v16", "rival1", "rival", "field")
PH = (("0-24", 0, 25), ("25-49", 25, 50), ("0-49", 0, 50), ("50-99", 50, 100), ("0-99", 0, 100), ("100-199", 100, 200),
      ("200-249", 200, 250), ("0-249", 0, 250))
PHK = [p[0] for p in PH]
CLS = ("0", "1", "2", "3", "4+")
EP_PH = (("0-49", 0, 50), ("50-99", 50, 100), ("100-249", 100, 250))
NBOOT = 2000


# ---------------------------------------------------------------- per game
def game_values(rs):
    """One game of ours: rs our queen's rows in turn order."""
    v = {"length": len(rs), "died": rs[-1]["hpAfter"] <= 0}
    for name, a, b in PH:
        ph = [r for r in rs if a <= r["t"] < b]
        con = [r for r in ph if r["k250"] > 0]
        v["turns " + name] = len(ph)
        v["c " + name] = len(con)
        v["kd " + name] = sum(r["kd"] for r in ph)
        v["kdc " + name] = sum(r["kd"] for r in con)
        v["near " + name] = sum(r["nearK"] for r in con)
        for k in (1, 2, 3, 4):
            v["cov%d %s" % (k, name)] = sum(1 for r in con if r["towersCov"] >= k)
        for i, c in enumerate(CLS):
            cls = [r for r in con if min(r["towersCov"], 4) == i]
            v["cls%s %s" % (c, name)] = len(cls)
            v["clshp%s %s" % (c, name)] = sum(r["kd"] for r in cls)
    # episodes
    eps = []
    prev = None
    for i, r in enumerate(rs):
        if r["k250"] > 0 and (prev is None or prev["k250"] == 0):
            hp = n = 0
            for q in rs[i:]:
                if q["k250"] == 0:
                    break
                hp += q["kd"]
                n += 1
            eps.append((r["t"], n, hp))
        prev = r
    v["ep all"] = len(eps)
    v["ephp all"] = sum(e[2] for e in eps)
    v["eplen all"] = sum(e[1] for e in eps)
    v["epdmg all"] = sum(1 for e in eps if e[2] > 0)
    for name, a, b in EP_PH:
        sel = [e for e in eps if a <= e[0] < b]
        v["ep " + name] = len(sel)
        v["ephp " + name] = sum(e[2] for e in sel)
        v["eplen " + name] = sum(e[1] for e in sel)
        v["epdmg " + name] = sum(1 for e in sel if e[2] > 0)
    return v


# ---------------------------------------------------------------- loading
def placement_ids(snapshot):
    p = json.load(open(os.path.join("docs", "data", snapshot), encoding="utf-8"))
    return {g["gameId"] for g in p["battles"]["games"] if g["done"]}


def load_arena(name, d):
    keep = set()
    for agent, (manifest, snapshot) in sorted(AGENTS[name].items()):
        ids = placement_ids(snapshot)
        assert len(ids) == 90, (name, agent, len(ids))
        m = json.load(open(os.path.join("docs", "data", manifest), encoding="utf-8"))
        assert ids <= {g["gameId"] for g in m["games"]}, (name, agent)
        keep |= ids
    g = by_game(read(os.path.join(d, "turns.csv")))
    ours = {gid: rows for (gid, us), rows in g.items() if us == 1 and gid in keep}
    assert set(ours) == keep, (name, len(ours), len(keep))
    out = []
    for gid in sorted(ours):
        rows = sorted(ours[gid], key=lambda r: r["t"])
        v = game_values(rows)
        v["gid"] = gid
        out.append(v)
    return out


def load_local(d):
    g = by_game(read(os.path.join(d, "turns.csv")))
    res = {r["gid"]: r for r in read(os.path.join(d, "games.csv"))}
    out = {}
    for (gid, us), rows in g.items():
        if us != 1:
            continue
        v = game_values(sorted(rows, key=lambda r: r["t"]))
        v["gid"] = gid
        v["score"] = res[gid]["won"] + 0.5 * res[gid]["draw"]
        out[gid] = v
    assert set(out) == set(res), (d, len(out), len(res))
    return out


def local_complete(base):
    log = os.path.join(base, "probe-run.log")
    if not os.path.exists(log):
        return False
    text = open(log, encoding="utf-8", errors="replace").read()
    return "local-v16-vs-field/turns.csv" in text.replace("\\", "/")


# ---------------------------------------------------------------- measures: (label, kind, spec, digits, scale)
# kind "mean": spec = key (a per-game mean); kind "ratio": spec = (numerator key, denominator key).
def measures():
    out = [("## Contact turns (an enemy knight within 250), a game", None, None, 0, 1)]
    for p in ("0-49", "50-99", "0-99", "100-199", "200-249", "0-249"):
        out.append(("contact turns, turns %s" % p, "mean", "c " + p, 2, 1))
    out.append(("## HP lost to knights, a game (all of it on contact turns: the check line above the table)", None, None, 0, 1))
    for p in PHK:
        out.append(("HP to knights, turns %s" % p, "mean", "kd " + p, 2, 1))
    out.append(("## The cover: share of the contact turns with the queen inside >= k own towers' range, %", None, None, 0, 1))
    for p in ("0-49", "50-99", "0-99", "100-199", "0-249"):
        for k in (1, 2, 3, 4):
            out.append(("towersCov >= %d, turns %s" % (k, p), "ratio", ("cov%d %s" % (k, p), "c " + p), 1, 100))
    out.append(("## HP lost to knights a contact turn, by phase", None, None, 0, 1))
    for p in PHK:
        out.append(("HP a contact turn, turns %s" % p, "ratio", ("kdc " + p, "c " + p), 3, 1))
    for p in ("0-99", "0-249"):
        out.append(("## Contact turns and HP by the cover class (towersCov), turns %s" % p, None, None, 0, 1))
        for c in CLS:
            out.append(("contact turns with towersCov %s, a game" % c, "mean", "cls%s %s" % (c, p), 2, 1))
            out.append(("... HP to knights on them, a game", "mean", "clshp%s %s" % (c, p), 2, 1))
            out.append(("... HP a contact turn", "ratio", ("clshp%s %s" % (c, p), "cls%s %s" % (c, p)), 3, 1))
    out.append(("## Distance to the nearest enemy knight on contact turns (mean)", None, None, 0, 1))
    for p in ("0-49", "50-99", "0-99", "100-199", "0-249"):
        out.append(("nearK on contact turns, turns %s" % p, "ratio", ("near " + p, "c " + p), 1, 1))
    out.append(("## Contact episodes (a run of contact turns), by the phase of the first turn", None, None, 0, 1))
    for p in ("all", "0-49", "50-99", "100-249"):
        out.append(("episodes a game, %s" % p, "mean", "ep " + p, 2, 1))
        out.append(("... with HP lost to knights, a game", "mean", "epdmg " + p, 2, 1))
        out.append(("... HP to knights in them, a game", "mean", "ephp " + p, 2, 1))
        out.append(("... HP an episode", "ratio", ("ephp " + p, "ep " + p), 3, 1))
        out.append(("... turns an episode", "ratio", ("eplen " + p, "ep " + p), 2, 1))
    return out


def stat_of(kind, spec, scale):
    if kind == "mean":
        return lambda g: scale * sum(v[spec] for v in g) / float(len(g))
    n, d = spec
    return lambda g: (scale * sum(v[n] for v in g) / float(sum(v[d] for v in g))) if sum(v[d] for v in g) else float("nan")


_RESAMPLES = {}


def resamples(na, nb):
    """The index lists of boot_diff's draws (v17's games first, then v16's, in each of the NBOOT resamples)."""
    key = (na, nb)
    if key not in _RESAMPLES:
        rnd = random.Random(1)
        lst = []
        for _ in range(NBOOT):
            ib = [rnd.randrange(nb) for _ in range(nb)]
            ia = [rnd.randrange(na) for _ in range(na)]
            lst.append((ia, ib))
        _RESAMPLES[key] = lst
    return _RESAMPLES[key]


def boot_diff(a, b, kind, spec, scale):
    """95 % interval of stat(b) - stat(a), games resampled within each version (the v16 study's boot_diff)."""
    if kind == "mean":
        xa = [v[spec] for v in a]
        xb = [v[spec] for v in b]
        f = lambda xs, idx: scale * sum(xs[i] for i in idx) / float(len(idx))
        diffs = [f(xb, ib) - f(xa, ia) for ia, ib in resamples(len(a), len(b))]
    else:
        n, d = spec
        na_, da_ = [v[n] for v in a], [v[d] for v in a]
        nb_, db_ = [v[n] for v in b], [v[d] for v in b]

        def f(nums, dens, idx):
            s = sum(dens[i] for i in idx)
            return scale * sum(nums[i] for i in idx) / float(s) if s else float("nan")
        diffs = [f(nb_, db_, ib) - f(na_, da_, ia) for ia, ib in resamples(len(a), len(b))]
    diffs = sorted(x for x in diffs if not math.isnan(x))
    if not diffs:
        return float("nan"), float("nan")
    m = len(diffs)
    return diffs[int(0.025 * m)], diffs[int(0.975 * m)]


def paired(a, b, kind, spec, scale):
    """Local: (level a, level b, mean difference, 1.96 SE) over games paired by id (a, b: dicts gid -> values)."""
    ids = sorted(set(a) & set(b))
    n = len(ids)
    if kind == "mean":
        da = [scale * a[i][spec] for i in ids]
        db = [scale * b[i][spec] for i in ids]
        d = [y - x for x, y in zip(da, db)]
        md = sum(d) / n
        sd = math.sqrt(sum((x - md) ** 2 for x in d) / (n - 1)) if n > 1 else float("nan")
        return sum(da) / n, sum(db) / n, md, 1.96 * sd / math.sqrt(n)
    num, den = spec
    ya, xa = [a[i][num] for i in ids], [a[i][den] for i in ids]
    yb, xb = [b[i][num] for i in ids], [b[i][den] for i in ids]
    if sum(xa) == 0 or sum(xb) == 0:
        return float("nan"), float("nan"), float("nan"), float("nan")
    ra, rb = sum(ya) / float(sum(xa)), sum(yb) / float(sum(xb))
    mxa, mxb = sum(xa) / float(n), sum(xb) / float(n)
    z = [(yb[k] - rb * xb[k]) / mxb - (ya[k] - ra * xa[k]) / mxa for k in range(n)]
    mz = sum(z) / n
    sd = math.sqrt(sum((x - mz) ** 2 for x in z) / (n - 1)) if n > 1 else float("nan")
    return scale * ra, scale * rb, scale * (rb - ra), scale * 1.96 * sd / math.sqrt(n)


def fmt(x, digits):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    return ("%%.%df" % digits) % x


def sfmt(x, digits):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    return ("%%+.%df" % digits) % x


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    base = arg("--dir", os.path.join("replays", "study", "gold-v17-2026-11-14"))
    a = load_arena("v16", os.path.join(base, "probe-v16"))
    b = load_arena("v17", os.path.join(base, "probe-v17"))
    done = local_complete(base)
    local = {}
    for opp in OPP:
        d16, d17 = os.path.join(base, "local-v16-vs-%s" % opp), os.path.join(base, "local-v17-vs-%s" % opp)
        if done and os.path.exists(os.path.join(d16, "games.csv")) and os.path.exists(os.path.join(d17, "games.csv")):
            l16, l17 = load_local(d16), load_local(d17)
            assert set(l16) == set(l17), (opp, len(l16), len(l17))
            local[opp] = (l16, l17)
    print("# The cover and the contacts: v17's 270 Gold placement games less v16's 270 (cover.py)")
    print()
    for f in [os.path.join("probe-v16", "turns.csv"), os.path.join("probe-v17", "turns.csv")] + [
            os.path.join("local-%s-vs-%s" % (bot, opp), "turns.csv") for opp in OPP for bot in ("v16", "v17") if opp in local]:
        print("input %s sha256 %s" % (f.replace("\\", "/"), hashlib.sha256(open(os.path.join(base, f), "rb").read()).hexdigest()))
    print()
    print("arena: v16 %d games (mean length %.1f turns, our queen died in %d), v17 %d games (mean length %.1f, died in %d)" % (
        len(a), sum(v["length"] for v in a) / float(len(a)), sum(1 for v in a if v["died"]),
        len(b), sum(v["length"] for v in b) / float(len(b)), sum(1 for v in b if v["died"])))
    print("HP lost to knights off the contact turns (k250 = 0), turns 0-249, summed over the games: v16 %d of %d, v17 %d of %d" % (
        sum(v["kd 0-249"] - v["kdc 0-249"] for v in a), sum(v["kd 0-249"] for v in a), sum(v["kd 0-249"] - v["kdc 0-249"] for v in b),
        sum(v["kd 0-249"] for v in b)))
    print("local runs complete (probe-run.log lists local-v16-vs-field/turns.csv): %s" % ("yes" if done else "NO, the local column is pending"))
    for opp in OPP:
        if opp in local:
            l16, l17 = local[opp]
            print("local vs %-6s: %d games paired by id; v16 S %.3f, mean length %.1f, died %d; v17 S %.3f, mean length %.1f, died %d" % (
                opp, len(l16), sum(v["score"] for v in l16.values()) / len(l16), sum(v["length"] for v in l16.values()) / float(len(l16)),
                sum(1 for v in l16.values() if v["died"]), sum(v["score"] for v in l17.values()) / len(l17),
                sum(v["length"] for v in l17.values()) / float(len(l17)), sum(1 for v in l17.values() if v["died"])))
        else:
            print("local vs %-6s: pending" % opp)
    print()

    ms = measures()
    print("## The cover tripwire (README check 5)")
    print()
    for p in ("0-99", "0-249"):
        st = stat_of("ratio", ("cov1 " + p, "c " + p), 100)
        lo, hi = boot_diff(a, b, "ratio", ("cov1 " + p, "c " + p), 100)
        d = st(b) - st(a)
        verdict = "passes" if d >= -2 else "FAILS"
        where = "the interval lies above -2" if lo > -2 else ("the interval lies below -2" if hi < -2 else "the interval holds -2")
        print("- covered share (towersCov >= 1) of the contact turns, turns %s: v16 %.2f %% -> v17 %.2f %%, %+.2f points (95 %% %+.2f..%+.2f); "
              "the tripwire (fails below -2 points)%s: %s, %s" % (p, st(a), st(b), d, lo, hi, "" if p == "0-99" else " as context", verdict, where))
        for opp in OPP:
            if opp in local:
                la, lb, md, hw = paired(local[opp][0], local[opp][1], "ratio", ("cov1 " + p, "c " + p), 100)
                print("    local vs %-6s: v16 %.2f %% -> v17 %.2f %%, %+.2f +- %.2f points" % (opp, la, lb, md, hw))
    print()

    print("## The arena: v16 -> v17 and v17 less v16 (95 % bootstrap interval over games)")
    print()
    print("| measure | v16 | v17 | v17 less v16 (95 %) |")
    print("| --- | --- | --- | --- |")
    for label, kind, spec, digits, scale in ms:
        if kind is None:
            print("| **%s** | | | |" % label.lstrip("# "))
            continue
        st = stat_of(kind, spec, scale)
        lo, hi = boot_diff(a, b, kind, spec, scale)
        print("| %s | %s | %s | %s (%s..%s) |" % (label, fmt(st(a), digits), fmt(st(b), digits), sfmt(st(b) - st(a), digits), sfmt(lo, digits), sfmt(hi, digits)))
    print()

    print("## The local column: v17 less v16 against the same opponent, paired by game id (mean difference +- 1.96 SE; v16 -> v17 levels)")
    print()
    if not local:
        print("pending: the local runs are not complete")
        return
    print("| measure | %s |" % " | ".join("vs %s" % o for o in OPP if o in local))
    print("| --- |%s" % (" --- |" * len(local)))
    for label, kind, spec, digits, scale in ms:
        if kind is None:
            print("| **%s** |%s" % (label.lstrip("# "), " |" * len(local)))
            continue
        cells = []
        for opp in OPP:
            if opp not in local:
                continue
            la, lb, md, hw = paired(local[opp][0], local[opp][1], kind, spec, scale)
            cells.append("%s -> %s: %s +- %s" % (fmt(la, digits), fmt(lb, digits), sfmt(md, digits), fmt(hw, digits)))
        print("| %s | %s |" % (label, " | ".join(cells)))


if __name__ == "__main__":
    main(sys.argv)
