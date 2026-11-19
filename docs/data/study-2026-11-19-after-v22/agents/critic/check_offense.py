"""The critic's re-computation of the offense report's key numbers: the pair multiplier (two barracks released
together against one, a knight's damage within player and cover), once from the study probe's wave rows (independent of
the analyst's viewer-frame extraction) and once from the analyst's releases.csv with the critic's own grouping and an
extra stratum (the spawn's phase); our forward releases at cover 3+; the probe's totals.

Usage (from the worktree's root):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/critic/check_offense.py CACHE_DIR OUT.txt
CACHE_DIR: the offense analyst's extract.py output (releases.csv; sha256 35da60f3... as its report states).

Probe version of a pair: an opponent's knight wave row with barracks = 2 (two barracks started training on one turn; the
probe does not give the second one's distance, so "apart" pairs are included); its damage is the probe's 35-turn window
(HP our queen lost on turns with their knights within 250 of her; windows overlap), a knight's share = damage / (4 x
barracks). Cover = our own towers covering our queen on the release turn (the probe's towersCov on our row t).
Within player and cover: cells (player, cover 0-1 / 2 / 3+ [, phase]) with a pair and 3 singles or more; the means of
the cells weighted by their pairs; the ratio's interval by a bootstrap over players (2000, random.Random(7)).
"""
import csv
import importlib.util
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("critic_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
mean, mci, f = C.mean, C.mci, C.f

COV = ((0, 2, "0-1"), (2, 3, "2"), (3, 99, "3+"))
PH = ((30, 100, "30-99"), (100, 200, "100-199"), (200, 999, "200+"))


def within(players, phase):
    """players: name -> list of (kind, cover, phase index, damage a knight). Returns (pairs, cells, pair mean, single mean)."""
    cells = []
    for o, xs in players.items():
        keys = set((c, p if phase else 0) for k, c, p, d in xs)
        for key in keys:
            pp = [d for k, c, p, d in xs if k == "pair" and (c, p if phase else 0) == key]
            ss = [d for k, c, p, d in xs if k == "single" and (c, p if phase else 0) == key]
            if pp and len(ss) >= 3:
                cells.append((len(pp), mean(pp), mean(ss)))
    w = sum(c[0] for c in cells)
    if not w:
        return None
    return w, len(cells), sum(c[0] * c[1] for c in cells) / w, sum(c[0] * c[2] for c in cells) / w


def boot(players, phase, n=2000):
    rnd = random.Random(7)
    keys = list(players)
    rat = []
    for _ in range(n):
        smp = {}
        for i in range(len(keys)):
            k = keys[rnd.randrange(len(keys))]
            smp[(k, i)] = players[k]
        r = within(smp, phase)
        if r and r[3] > 0:
            rat.append(r[2] / r[3])
    rat.sort()
    return rat[int(0.025 * len(rat))], rat[int(0.975 * len(rat)) - 1]


def cov_bin(c):
    return next(lab for a, b, lab in COV if a <= c < b)


def ph_bin(t):
    return next((lab for a, b, lab in PH if a <= t < b), None)


def report(L, name, players):
    for phase in (False, True):
        w = within(players, phase)
        if not w:
            L.append("  %-44s no cells" % name)
            continue
        lo, hi = boot(players, phase)
        npl = sum(1 for v in players.values() if any(k == "pair" for k, c, p, d in v))
        L.append("  %-44s %s: %d pairs in %d cells (%d players with pairs); a knight %.3f in a pair against %.3f single: x%.2f (%.2f..%.2f)" % (
            name, "player x cover x phase" if phase else "player x cover", w[0], w[1], npl, w[2], w[3], w[2] / w[3], lo, hi))


def main():
    cache, out = sys.argv[1], sys.argv[2]
    S = C.sets()
    play = S["play"]
    L = ["The critic's check of the offense report (check_offense.py)", ""]
    L.append("== O0. the probe's totals over the play: HP dealt to the enemy queen by knights %.0f; our knight wave rows %d, with 2+ barracks together %d" % (
        sum(g["okd0_250"] for g in play), sum(1 for g in play for w in g["wv"] if w["type"] == "K"),
        sum(1 for g in play for w in g["wv"] if w["type"] == "K" and int(w["barracks"]) >= 2)))
    # the probe's opponent wave rows
    ow = {}
    for v in ("v20", "v21", "v22"):
        with open(os.path.join(C.A.VERSIONS[v]["probe"], "waves.csv"), newline="", encoding="utf-8") as h:
            for r in csv.DictReader(h):
                if r["us"] == "0" and r["type"] == "K":
                    ow.setdefault((v, int(r["gid"])), []).append(r)
    pl = defaultdict(list)
    for g in play:
        for w in ow.get((g["ver"], g["gid"]), []):
            t = int(w["t"])
            nb = int(w["barracks"])
            if t < 30 or nb > 2 or t >= len(g["ts"]):
                continue
            pl[g["opp"] or "(boss)"].append(("pair" if nb == 2 else "single", cov_bin(f(g["ts"][t]["towersCov"])), ph_bin(t), f(w["damage"]) / (4.0 * nb)))
    L.append("")
    L.append("== O1. the probe: the opponents' releases against us from turn 30, pairs (2 barracks on one turn) against singles")
    L.append("  pairs %d, singles %d" % (sum(1 for v in pl.values() for x in v if x[0] == "pair"), sum(1 for v in pl.values() for x in v if x[0] == "single")))
    report(L, "probe window, all distances", pl)
    # by cover, pooled (not within player)
    for a, b, lab in COV:
        pp = [d for v in pl.values() for k, c, p, d in v if k == "pair" and c == lab]
        ss = [d for v in pl.values() for k, c, p, d in v if k == "single" and c == lab]
        L.append("    pooled, our cover %-3s: pair %s, single %s a knight" % (lab, mci(pp), mci(ss)))
    # the analyst's releases.csv, the critic's grouping
    rel = defaultdict(list)
    with open(os.path.join(cache, "releases.csv"), newline="", encoding="utf-8") as h:
        for r in csv.DictReader(h):
            rel[(r["set"], int(r["gid"]), int(r["side"]))].append(r)
    pl2 = defaultdict(list)
    pl2near = defaultdict(list)
    for g in play:
        rs = rel.get((g["ver"], g["gid"], 1 - g["seat"]), [])
        by = defaultdict(list)
        for r in rs:
            by[int(r["spawn"])].append(r)
        for sp, x in by.items():
            if sp < 30:
                continue
            if len(x) == 1 and int(x[0]["n"]) == 4:
                kind = "single"
            elif len(x) == 2 and all(int(r["n"]) == 4 for r in x) and abs(f(x[0]["d0"]) - f(x[1]["d0"])) < 200:
                kind = "pair"
            else:
                continue
            d = sum(f(r["dmg"]) for r in x) / (4.0 * len(x))
            row = (kind, cov_bin(f(x[0]["qcov0"])), ph_bin(sp), d)
            pl2[g["opp"] or "(boss)"].append(row)
            if all(f(r["d0"]) < 750 for r in x):
                pl2near[g["opp"] or "(boss)"].append(row)
    L.append("")
    L.append("== O2. the analyst's releases.csv (exact contacts), the critic's grouping: pairs = two 4-knight releases on one view whose distances differ by < 200")
    report(L, "contacts, all distances", pl2)
    report(L, "contacts, both from below 750", pl2near)
    for a, b, lab in COV:
        pp = [d for v in pl2.values() for k, c, p, d in v if k == "pair" and c == lab]
        ss = [d for v in pl2.values() for k, c, p, d in v if k == "single" and c == lab]
        L.append("    pooled, our cover %-3s: pair %s, single %s a knight" % (lab, mci(pp), mci(ss)))
    # pairs by player
    cnt = sorted(((o, sum(1 for x in v if x[0] == "pair")) for o, v in pl2.items()), key=lambda kv: -kv[1])
    L.append("  pairs by player (top): %s" % ", ".join("%s %d" % kv for kv in cnt[:10]))
    # leave-one-player-out on the top pair users
    for o, n in cnt[:3]:
        sub = {k: v for k, v in pl2.items() if k != o}
        w = within(sub, False)
        if w:
            L.append("  without %s (%d pairs): x%.2f on %d pairs" % (o, n, w[2] / w[3], w[0]))
    # our forward releases
    L.append("")
    L.append("== O3. our releases from turn 50 (releases.csv, our side): forward (fwd >= 0.35) and home, by the enemy queen's cover at the spawn")
    ours = [r for g in play for r in rel.get((g["ver"], g["gid"], g["seat"]), []) if int(r["spawn"]) >= 50]
    for lab, sel in (("forward", lambda r: f(r["fwd"]) >= 0.35), ("home", lambda r: f(r["fwd"]) < 0.35)):
        sub = [r for r in ours if sel(r)]
        L.append("  %-7s %s a release; cover 3+ %s; share at cover 3+ %.2f" % (
            lab, mci([f(r["dmg"]) for r in sub]), mci([f(r["dmg"]) for r in sub if f(r["qcov0"]) >= 3]), mean(1.0 if f(r["qcov0"]) >= 3 else 0.0 for r in sub)))
    # the release damage by cover (all of ours, all turns)
    allours = [r for g in play for r in rel.get((g["ver"], g["gid"], g["seat"]), [])]
    L.append("  all our releases by cover at the spawn: %s" % " | ".join("%s %s" % (lab, mci([f(r["dmg"]) for r in allours if a <= f(r["qcov0"]) < b]))
                                                                       for a, b, lab in ((0, 1, "0"), (1, 2, "1"), (2, 3, "2"), (3, 99, "3+"))))
    C.write(out, L)


if __name__ == "__main__":
    main()
