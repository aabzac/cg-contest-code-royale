"""(1) v17's results by class, opponent rating band and seat, beside v16's; the rating model's expectation per band.
(2) the turn the HP gap opens and the HP both queens lose to knights (kd) and towers (td) per phase, by class.
Usage: python -B -I a1_split.py   (output: stdout)
"""
import math
import sys
from collections import Counter

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
SCALE, RATING = C.scale_and_ratings()
data = {n: C.load(n) for n in ("v17", "v16")}
P = print

P("Gold scale %.3f; performance ratings (arena-compare.json): v16 %.2f, v17 %.2f" % (SCALE, RATING["v16"], RATING["v17"]))
for n in ("v17", "v16"):
    games = data[n]
    r, info = C.fit_rating(games, SCALE)
    for v in games:
        v["p"] = 1 / (1 + math.exp(-(r - v["rating"]) / SCALE))
    P("=" * 110)
    P("%s: %d games, won %d (%.1f %%); refit rating %.2f; Fisher sum p(1-p) %.1f -> one flipped game = %.4f rating points over the 270 games" % (
        n, len(games), sum(v["won"] for v in games), 100.0 * sum(v["won"] for v in games) / len(games), r, info, SCALE / info))
    kd_all = [sum(v["okd"]) for v in games]
    P("   check: HP to knights a game %.2f (cover.txt: v16 24.34, v17 19.46); to towers %.2f" % (C.mean(kd_all), C.mean([sum(v["otd"]) for v in games])))
    P("1a. Results by class: " + ", ".join("%s %d" % kv for kv in Counter(v["cls"] for v in games).most_common()))
    P("1b. By band: games, won, expected at the fitted rating (diff, SD) | lost: deaths, races (<=10 HP, <=5, <=3) | by seat: seat0 W-L (deaths, lost races), seat1 W-L (deaths, lost races)")
    for b, _, _ in C.BANDS + (("all", 0, 0),):
        gs = [v for v in games if b == "all" or C.band(v["rating"]) == b]
        w = sum(v["won"] for v in gs)
        ew = sum(v["p"] for v in gs)
        sdv = math.sqrt(sum(v["p"] * (1 - v["p"]) for v in gs))
        ld = [v for v in gs if v["cls"] == "lost death"]
        lr = [v for v in gs if v["cls"] == "lost race"]
        cells = []
        for s in (0, 1):
            x = [v for v in gs if v["seat"] == s]
            cells.append("seat%d %d-%d (d %d, r %d)" % (s, sum(v["won"] for v in x), sum(not v["won"] for v in x), sum(v["cls"] == "lost death" for v in x),
                                                         sum(v["cls"] == "lost race" for v in x)))
        P("   %-6s %3d games, won %3d (%.1f %%), exp %5.1f (%+5.1f, %+.1f SD) | deaths %2d (%.1f %%), lost races %2d (%.1f %%; <=10: %d, <=5: %d, <=3: %d), other losses %d | %s" % (
            b, len(gs), w, 100.0 * w / len(gs), ew, w - ew, (w - ew) / sdv if sdv else 0, len(ld), 100.0 * len(ld) / len(gs), len(lr), 100.0 * len(lr) / len(gs),
            sum(1 for v in lr if -v["final"] <= 10), sum(1 for v in lr if -v["final"] <= 5), sum(1 for v in lr if -v["final"] <= 3),
            sum(1 for v in gs if not v["won"]) - len(ld) - len(lr), "; ".join(cells)))
    P("1c. Shares of all 270 games with a 95 %% bootstrap interval: deaths %.1f %% (%s), lost races %.1f %% (%s)" % (
        100 * C.mean([v["cls"] == "lost death" for v in games]), "%.1f..%.1f" % tuple(100 * x for x in C.boot_mean([float(v["cls"] == "lost death") for v in games])),
        100 * C.mean([v["cls"] == "lost race" for v in games]), "%.1f..%.1f" % tuple(100 * x for x in C.boot_mean([float(v["cls"] == "lost race") for v in games]))))
    P("1d. Seat: seat0 won %d of %d (%.1f %%), seat1 won %d of %d (%.1f %%); wins less expected: seat0 %+.1f, seat1 %+.1f" % (
        sum(v["won"] for v in games if v["seat"] == 0), sum(1 for v in games if v["seat"] == 0),
        100.0 * C.mean([v["won"] for v in games if v["seat"] == 0]),
        sum(v["won"] for v in games if v["seat"] == 1), sum(1 for v in games if v["seat"] == 1),
        100.0 * C.mean([v["won"] for v in games if v["seat"] == 1]),
        sum(v["won"] - v["p"] for v in games if v["seat"] == 0), sum(v["won"] - v["p"] for v in games if v["seat"] == 1)))

    P("2a. HP per phase, mean per game of the class: ours lost total (kd/td) | theirs lost total (kd/td) | deficit = ours - theirs")
    P("    class        n  who     | " + " | ".join("%-17s" % p for p in C.PH_NAMES) + " | total")
    for k in ("won race", "won kill", "lost race", "lost death"):
        gs = [v for v in games if v["cls"] == k]
        if not gs:
            continue
        for who, lab in (("o", "ours  "), ("e", "theirs")):
            P("    %-11s %3d %s  | %s | %5.1f (kd %5.1f td %4.1f)" % (
                k if who == "o" else "", len(gs), lab,
                " | ".join("%5.1f (%5.1f/%4.1f)" % (C.mean([v[who + "lost"][p] for v in gs]), C.mean([v[who + "kd"][p] for v in gs]), C.mean([v[who + "td"][p] for v in gs]))
                           for p in range(len(C.PHASES))),
                C.mean([sum(v[who + "lost"]) for v in gs]), C.mean([sum(v[who + "kd"]) for v in gs]), C.mean([sum(v[who + "td"]) for v in gs])))
        P("    %-11s     deficit | %s | %+5.1f" % ("", " | ".join("%+5.1f +- %4.1f   " % (C.mean([v["deficit"][p] for v in gs]), 1.96 * C.se([v["deficit"][p] for v in gs]))
                                                                 for p in range(len(C.PHASES))), C.mean([sum(v["deficit"]) for v in gs])))
        P("    %-11s     games alive at the phase's start: %s" % ("", " ".join("%3d" % sum(1 for v in gs if v["len"] > a) for a, _ in C.PHASES)))
    P("2b. The turn the final gap opens (first turn of the last unbroken stretch with our HP below theirs; for won games, above theirs)")
    for k in ("lost race", "lost death", "won race", "won kill"):
        gs = [v for v in games if v["cls"] == k]
        key = "tOpen" if k.startswith("lost") else "tLead"
        to = sorted(v[key] for v in gs if v[key] is not None)
        hist = Counter(C.phase_of(t) for t in to)
        q = lambda f: to[min(len(to) - 1, int(f * len(to)))] if to else None
        P("    %-10s n=%3d known %3d: quartiles %s / %s / %s; by phase %s; none %d" % (
            k, len(gs), len(to), q(0.25), q(0.5), q(0.75), ", ".join("%s: %d" % (C.PH_NAMES[i], hist.get(i, 0)) for i in range(len(C.PHASES))), len(gs) - len(to)))
    P("2c. HP gap (ours - theirs) after turns 24/49/99/149/199 and at the end, mean (games still running at that turn)")
    for k in ("won race", "won kill", "lost race", "lost death"):
        gs = [v for v in games if v["cls"] == k]
        parts = []
        for t in (24, 49, 99, 149, 199):
            xs = [v["at"][t]["hpAfter"] - v["th"][t]["hpAfter"] for v in gs if t in v["at"] and t in v["th"]]
            parts.append("t%d %+5.1f (n %d)" % (t, C.mean(xs), len(xs)))
        P("    %-10s %s ; end %+5.1f" % (k, " ; ".join(parts), C.mean([v["final"] for v in gs])))
    P("2d. The same by band for the losses: deficit per phase and ours/theirs kd")
    for k in ("lost race", "lost death"):
        for b, _, _ in C.BANDS:
            gs = [v for v in games if v["cls"] == k and C.band(v["rating"]) == b]
            if not gs:
                continue
            P("    %-10s %-6s n=%2d deficit %s | ours kd %s (sum %.1f) | theirs kd %s (sum %.1f) | ours td %.1f theirs td %.1f | start HP %.0f, end HP ours %.1f theirs %.1f" % (
                k, b, len(gs), " ".join("%+5.1f" % C.mean([v["deficit"][p] for v in gs]) for p in range(6)),
                " ".join("%4.1f" % C.mean([v["okd"][p] for v in gs]) for p in range(6)), C.mean([sum(v["okd"]) for v in gs]),
                " ".join("%4.1f" % C.mean([v["ekd"][p] for v in gs]) for p in range(6)), C.mean([sum(v["ekd"]) for v in gs]),
                C.mean([sum(v["otd"]) for v in gs]), C.mean([sum(v["etd"]) for v in gs]), C.mean([v["start"] for v in gs]),
                C.mean([v["rs"][-1]["hpAfter"] for v in gs]), C.mean([v["ts"][-1]["hpAfter"] for v in gs])))

# v17 less v16 for the class shares within each band (bootstrap)
P("=" * 110)
P("v17 less v16, share of the band's games (95 % bootstrap, games resampled within version):")
for b, _, _ in C.BANDS + (("all", 0, 0),):
    a = [v for v in data["v16"] if b == "all" or C.band(v["rating"]) == b]
    c = [v for v in data["v17"] if b == "all" or C.band(v["rating"]) == b]
    cells = []
    for k in ("lost death", "lost race"):
        xa, xb = [100.0 * (v["cls"] == k) for v in a], [100.0 * (v["cls"] == k) for v in c]
        lo, hi = C.boot_diff(xa, xb)
        cells.append("%s %.1f -> %.1f %% (%+.1f, %+.1f..%+.1f)" % (k, C.mean(xa), C.mean(xb), C.mean(xb) - C.mean(xa), lo, hi))
    P("   %-6s n %3d -> %3d: %s" % (b, len(a), len(c), "; ".join(cells)))
