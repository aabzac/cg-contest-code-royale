"""(4) The 56 lost races of v17 classified (decided before turn 50 / midgame bleed / last 50 turns), the margin distributions of
lost and won races; (5) flips at stake per bucket if its deficit were halved; v16 beside.

Definitions:
  margin        their HP less ours at turn 250 (a lost race: >= 0; 0 = equal score, lost when the opponent is player 0).
  tOpen         first turn of the last unbroken stretch with our HP below theirs.
  class by tOpen: before turn 50 / turns 50-199 (midgame bleed) / turns 200-249 (last 50 turns).
  class by the largest part: D50 = deficit after turn 49, D200 - D50 the midgame's, Dend - D200 the last 50 turns'; the game goes to
                the largest of the three parts.
  flip (race)   margin - saved HP < 0, or == 0 with us as player 0 (CG ranks player 0 first on equal scores).
  flip (death)  optimistic: final hpAfter + saved > 0 ("survives the death turn"); conservative: saved HP also covers the HP she would
                lose from the death turn to turn 249 at the rate of her last 15 turns, and she ends above the opponent's HP at
                the death turn.
Usage: python -B -I a4_races.py
"""
import math
import os
import random
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
data = {n: C.load(n) for n in ("v17", "v16")}
P = print
SCALE, RATING = C.scale_and_ratings()
PT = {}
for n in data:
    r, info = C.fit_rating(data[n], SCALE)
    PT[n] = SCALE / info


def gap_at(v, t):
    if t in v["at"] and t in v["th"]:
        return v["at"][t]["hpAfter"] - v["th"][t]["hpAfter"]
    return None


def race_flip(v, saved):
    m = -v["final"] - saved   # their HP less ours after the saving
    return m < 0 or (m == 0 and v["seat"] == 0)


def death_flip(v, saved, conservative):
    hp_end = v["rs"][-1]["hpAfter"] + saved
    if hp_end <= 0:
        return False
    if not conservative:
        return True
    last = v["rs"][-15:]
    rate = sum(r["kd"] + r["td"] for r in last) / float(len(last))
    left = 250 - v["len"]
    hp250 = hp_end - rate * left
    return hp250 > 0 and hp250 > v["ts"][-1]["hpAfter"]


for n in ("v17", "v16"):
    games = data[n]
    lr = [v for v in games if v["cls"] == "lost race"]
    wr = [v for v in games if v["cls"] == "won race"]
    ld = [v for v in games if v["cls"] == "lost death"]
    P("=" * 110)
    P("%s: lost races %d, won races %d, deaths %d; one flip = %.4f rating points (Fisher; the task's round figure 0.05)" % (n, len(lr), len(wr), len(ld), PT[n]))
    P("4a. Lost races by tOpen: before turn 50: %d, turns 50-199: %d, turns 200-249: %d, never (equal score): %d" % (
        sum(1 for v in lr if v["tOpen"] is not None and v["tOpen"] < 50), sum(1 for v in lr if v["tOpen"] is not None and 50 <= v["tOpen"] < 200),
        sum(1 for v in lr if v["tOpen"] is not None and v["tOpen"] >= 200), sum(1 for v in lr if v["tOpen"] is None)))
    parts = Counter()
    rows = []
    for v in lr:
        d50, d200, dend = -gap_at(v, 49), -gap_at(v, 199), -v["final"]
        p = (d50, d200 - d50, dend - d200)
        k = ("before turn 50", "midgame bleed 50-199", "last 50 turns")[max(range(3), key=lambda i: p[i])]
        v["part"] = k
        v["parts"] = p
        parts[k] += 1
        rows.append(p)
    P("4b. Lost races by the largest part of the final deficit: %s" % dict(parts))
    P("    mean parts: before 50 %+.1f, turns 50-199 %+.1f, last 50 %+.1f; final margin mean %.1f, median %s" % (
        C.mean([p[0] for p in rows]), C.mean([p[1] for p in rows]), C.mean([p[2] for p in rows]), C.mean([-v["final"] for v in lr]),
        sorted(-v["final"] for v in lr)[len(lr) // 2]))
    P("    cross table tOpen class x largest part:")
    ct = Counter()
    for v in lr:
        a = "none" if v["tOpen"] is None else "<50" if v["tOpen"] < 50 else "50-199" if v["tOpen"] < 200 else "200+"
        ct[(a, v["part"])] += 1
    for k, c in sorted(ct.items()):
        P("       tOpen %-7s %-22s %d" % (k[0], k[1], c))
    for k in ("before turn 50", "midgame bleed 50-199", "last 50 turns"):
        gs = [v for v in lr if v["part"] == k]
        if not gs:
            continue
        P("    %-22s n %2d: margin mean %.1f (<=3: %d, <=5: %d, <=10: %d); ours kd by phase %s; theirs kd %s; bands %s; start HP %.0f" % (
            k, len(gs), C.mean([-v["final"] for v in gs]), sum(1 for v in gs if -v["final"] <= 3), sum(1 for v in gs if -v["final"] <= 5),
            sum(1 for v in gs if -v["final"] <= 10), " ".join("%.1f" % C.mean([v["okd"][p] for v in gs]) for p in range(6)),
            " ".join("%.1f" % C.mean([v["ekd"][p] for v in gs]) for p in range(6)), dict(Counter(C.band(v["rating"]) for v in gs)), C.mean([v["start"] for v in gs])))
    P("4c. Margins. Lost races: " + ", ".join("<=%d: %d" % (k, sum(1 for v in lr if -v["final"] <= k)) for k in (0, 1, 2, 3, 5, 10, 20)) + " of %d" % len(lr))
    P("             Won races:  " + ", ".join("<=%d: %d" % (k, sum(1 for v in wr if v["final"] <= k)) for k in (0, 1, 2, 3, 5, 10, 20)) + " of %d" % len(wr))
    P("    lost-race margins sorted: %s" % sorted(-v["final"] for v in lr))
    P("    won-race margins sorted (first 40): %s" % sorted(v["final"] for v in wr)[:40])
    P("    density near zero: races decided by 1-3 HP: lost %d, won %d; by 4-6: lost %d, won %d; by 7-10: lost %d, won %d" % (
        sum(1 for v in lr if 0 <= -v["final"] <= 3), sum(1 for v in wr if v["final"] <= 3), sum(1 for v in lr if 4 <= -v["final"] <= 6),
        sum(1 for v in wr if 4 <= v["final"] <= 6), sum(1 for v in lr if 7 <= -v["final"] <= 10), sum(1 for v in wr if 7 <= v["final"] <= 10)))
    P("4d. A uniform HP shift in every race (x HP saved by us, or lost): net flips of 270 (rating points)")
    for x in (1, 2, 3, 5):
        gain = sum(1 for v in lr if race_flip(v, x))
        loss = sum(1 for v in wr if (v["final"] - x < 0) or (v["final"] - x == 0 and v["seat"] == 1))
        P("    +%d HP: %2d lost races flip (%+.2f points); -%d HP: %2d won races flip (%+.2f)" % (x, gain, gain * PT[n], x, loss, -loss * PT[n]))

    P("5a. Flips if OUR HP lost to knights in the phase were halved: lost races (of %d) | deaths surviving the death turn / conservative (of %d)" % (len(lr), len(ld)))
    rnd_ci = {}
    for p in range(6):
        f = sum(1 for v in lr if race_flip(v, v["okd"][p] / 2.0))
        fd_o = sum(1 for v in ld if death_flip(v, v["okd"][p] / 2.0, False))
        fd_c = sum(1 for v in ld if death_flip(v, v["okd"][p] / 2.0, True))
        # bootstrap over all games for the race flips
        lo, hi = C.boot_stat(games, lambda gs, p=p: sum(1 for v in gs if v["cls"] == "lost race" and race_flip(v, v["okd"][p] / 2.0)), n=1000)
        P("    %-8s races %2d (95 %% %d..%d; %.2f points) | deaths %2d / %2d (%.2f / %.2f points) | HP saved a game: all games %.2f, lost races %.2f, deaths %.2f" % (
            C.PH_NAMES[p], f, lo, hi, f * PT[n], fd_o, fd_c, fd_o * PT[n], fd_c * PT[n], C.mean([v["okd"][p] / 2.0 for v in games]),
            C.mean([v["okd"][p] / 2.0 for v in lr]), C.mean([v["okd"][p] / 2.0 for v in ld])))
    for lab, ph in (("0-49", (0, 1)), ("50-99", (2,)), ("100-249", (3, 4, 5)), ("all", (0, 1, 2, 3, 4, 5))):
        s = lambda v: sum(v["okd"][p] for p in ph) / 2.0
        f = sum(1 for v in lr if race_flip(v, s(v)))
        lo, hi = C.boot_stat(games, lambda gs: sum(1 for v in gs if v["cls"] == "lost race" and race_flip(v, s(v))), n=1000)
        fd_o = sum(1 for v in ld if death_flip(v, s(v), False))
        fd_c = sum(1 for v in ld if death_flip(v, s(v), True))
        P("    %-8s races %2d (95 %% %d..%d; %.2f points) | deaths %2d / %2d (%.2f / %.2f points)" % (lab, f, lo, hi, f * PT[n], fd_o, fd_c, fd_o * PT[n], fd_c * PT[n]))
    P("5b. Flips if the phase's positive DEFICIT (ours less theirs) were halved: lost races | deaths optimistic / conservative")
    for p in range(6):
        f = sum(1 for v in lr if race_flip(v, max(0, v["deficit"][p]) / 2.0))
        fd_o = sum(1 for v in ld if death_flip(v, max(0, v["deficit"][p]) / 2.0, False))
        fd_c = sum(1 for v in ld if death_flip(v, max(0, v["deficit"][p]) / 2.0, True))
        P("    %-8s races %2d | deaths %2d / %2d" % (C.PH_NAMES[p], f, fd_o, fd_c))
    P("5c. Flips if THEIR queen lost 50 %% more HP to our knights in the phase (offence): lost races")
    for lab, ph in (("0-49", (0, 1)), ("50-99", (2,)), ("100-249", (3, 4, 5)), ("all", (0, 1, 2, 3, 4, 5))):
        f = sum(1 for v in lr if race_flip(v, sum(v["ekd"][p] for p in ph) / 2.0))
        P("    %-8s races %2d (%.2f points); extra HP dealt a lost race %.2f" % (lab, f, f * PT[n], C.mean([sum(v["ekd"][p] for p in ph) / 2.0 for v in lr])))

# buckets by contact situation: kd on contact turns under a condition, halved
P("=" * 110)
P("5d. v17 (v16): flips if the HP lost to knights in the bucket were halved. races flipped of the lost races | deaths optimistic / conservative | HP a game in the bucket")


def bucket_kd(v, cond):
    return sum(r["kd"] for r in v["rs"] if r["k250"] > 0 and cond(r))


BUCKETS = (
    ("T <= 1 on the contact turn", lambda r: r["T"] <= 1),
    ("T == 2", lambda r: r["T"] == 2),
    ("T <= 2", lambda r: r["T"] <= 2),
    ("T >= 3", lambda r: r["T"] >= 3),
    ("towersCov <= 1", lambda r: r["towersCov"] <= 1),
    ("towersCov == 2", lambda r: r["towersCov"] == 2),
    ("towersCov >= 3", lambda r: r["towersCov"] >= 3),
    ("turns 0-49 and T <= 1", lambda r: r["t"] < 50 and r["T"] <= 1),
    ("turns 0-49 and T == 2", lambda r: r["t"] < 50 and r["T"] == 2),
    ("turns 100-249 and T <= 2", lambda r: r["t"] >= 100 and r["T"] <= 2),
    ("turns 100-249 and T >= 3", lambda r: r["t"] >= 100 and r["T"] >= 3),
    ("cmd: walk to a free site TOWER (defence walk)", lambda r: r["cmd"] == "B" and r["site"] != r["touch"] and r["targetKind"] == "F" and r["what"] == "TOWER"),
    ("cmd: BUILD TOWER on the touched free site", lambda r: r["cmd"] == "B" and r["site"] == r["touch"] and r["targetKind"] == "F" and r["what"] == "TOWER"),
    ("cmd: defence walk + build (both rows above)", lambda r: r["cmd"] == "B" and r["targetKind"] == "F" and r["what"] == "TOWER"),
    ("cmd: pump of the touched own tower", lambda r: r["cmd"] == "B" and r["site"] == r["touch"] and r["targetKind"] == "T"),
    ("cmd: MOVE (kiting step)", lambda r: r["cmd"] == "M"),
    ("k250 >= 5 (swarm)", lambda r: r["k250"] >= 5),
    ("k250 3-4", lambda r: 3 <= r["k250"] <= 4),
    ("k250 <= 2", lambda r: r["k250"] <= 2),
    ("enemy giants on the field", lambda r: r["eGiants"] > 0),
)
for lab, cond in BUCKETS:
    cells = []
    for n in ("v17", "v16"):
        games = data[n]
        lr = [v for v in games if v["cls"] == "lost race"]
        ld = [v for v in games if v["cls"] == "lost death"]
        f = sum(1 for v in lr if race_flip(v, bucket_kd(v, cond) / 2.0))
        fo = sum(1 for v in ld if death_flip(v, bucket_kd(v, cond) / 2.0, False))
        fc = sum(1 for v in ld if death_flip(v, bucket_kd(v, cond) / 2.0, True))
        hp = C.mean([bucket_kd(v, cond) for v in games])
        if n == "v17":
            lo, hi = C.boot_stat(games, lambda gs: sum(1 for v in gs if v["cls"] == "lost race" and race_flip(v, bucket_kd(v, cond) / 2.0)), n=500)
            cells.append("v17 races %2d (%d..%d) deaths %2d / %2d, %.2f HP/game -> %.2f..%.2f points" % (f, lo, hi, fo, fc, hp, (f + fc) * PT[n], (f + fo) * PT[n]))
        else:
            cells.append("v16 races %2d deaths %2d / %2d, %.2f HP/game" % (f, fo, fc, hp))
    P("    %-46s %s | %s" % (lab, cells[0], cells[1]))
