"""The kiting rollout's footprint in v17's Gold games (2026-11-14): on which turns v16 would have commanded something else,
and what v17 did there (the README's check 6, the mechanism).

Input (replays/study/gold-v17-2026-11-14 by default; probe.sh and AnswerProbe.java beside this file):
  answers-v16.csv  AnswerProbe with v16 on v17's 270 placement games: every compared turn of each game followed as
                   cgAttribute follows it (the recorded commands of both players drive the game; v16's memory follows the
                   recorded states), with the recorded and v16's two lines and the touched site;
  answers-v17.csv  the same with v17, the control: every answer must equal the record (the build marker on turn 0 excused);
  as-v16-upload-0N.txt  cgAttribute -Pbot=v16 on the three uploads, for the cross-check of the per-game counts and first turns;
  probe-v17/turns.csv   ArenaProbe on the same games (our rows, us = 1): k250 / k500 (enemy knights within 250 / 500 of our
                   queen), qx, qy, touch, touchKind (F free, T own tower, M own mine, B own barracks, E enemy, N none),
                   touchHp, towersCov, kd.
Definitions:
  a differing turn  the queen line or the TRAIN line of v16 differs from v17's recorded one (cgAttribute's count);
  a contact turn    k250 > 0 (the rollout's trigger is an enemy knight within KITE_RANGE = 250 and the defence rule
                    building nothing); "near" k250 = 0 < k500; "none" k500 = 0;
  a command's form  MOVE; BUILD of the touched site (she stays where she is: a top-up, a new structure, an upgrade);
                    BUILD of another site (a walk); WAIT;
  "stand"           v17's recorded command is a BUILD of the touched site or WAIT where v16 answers MOVE (the rollout found
                    no heading 5 better than standing still, so the touch rule or the flight answered);
  the kiting's form a MOVE 200 from her position (the heading's point, |d - 200| <= 1.5, or nearer when the point was kept
                    on the board, x in {0, 1920} or y in {0, 1000}); other MOVEs are the flight's touch points and the like.
                    The form is read from the command; it does not prove which rule spoke.
Usage (from the repository root):
  python -B -I docs/data/study-2026-11-14-v17-kiting/footprint.py [--dir replays/study/gold-v17-2026-11-14]
Output: stdout (footprint.txt beside this file).
"""
import csv
import hashlib
import math
import os
import re
import statistics
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "study-2026-11-09-v13-gold"))
from probe_tables import read  # noqa: E402

LINE = re.compile(r"^(SAME|DIFF|PARTIAL) (\d+) seat (\d) vs (.*?): compared (\d+) of (\d+) turns \(validated (\d+)\), diffs (\d+)"
                  r"(?:, first at turn (\d+): recorded \[(.*?) \| (.*?)\] bot \[(.*?) \| (.*?)\])?")
PHASES = ((0, 50), (50, 100), (100, 150), (150, 200), (200, 250))
W, H = 1920, 1000


def answers(path):
    out = defaultdict(dict)
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[int(r["gid"])][int(r["t"])] = r
    return out


def form(line, touched):
    p = line.split()
    if p[0] == "MOVE":
        return "M"
    if p[0] == "BUILD":
        return "Bt" if int(p[1]) == touched else "Bw"
    return "W"


def is_kite_form(line, qx, qy):
    p = line.split()
    if p[0] != "MOVE":
        return False
    x, y = int(p[1]), int(p[2])
    d = math.hypot(x - qx, y - qy)
    return abs(d - 200) <= 1.5 or (d < 200 and (x in (0, W) or y in (0, H)))


NAMES = {"M": "MOVE", "Bt": "BUILD of the touched site", "Bw": "BUILD of another site (a walk)", "W": "WAIT"}


def kind(rec, bot, touched):
    fr, fb = form(rec, touched), form(bot, touched)
    if fr == "M" and fb == "M":
        return "both MOVE, to another point"
    if fr == fb == "Bt":
        return "both BUILD the touched site, another structure"
    if fr == fb == "Bw":
        return "both walk by BUILD, another site or structure"
    return "v17 %s where v16 %s" % (NAMES[fr], NAMES[fb])


def structure(r):
    """What v17 did by a BUILD of the touched site (the probe's row)."""
    if r["touchKind"] == "T" and r["what"] == "TOWER":
        return "a top-up of the own tower (%s)" % ("below 700" if 0 <= r["touchHp"] < 700 else "700 or more")
    if r["touchKind"] == "M" and r["what"] == "MINE":
        return "a mine upgrade"
    if r["touchKind"] == "F":
        return "a new %s on a free site" % r["what"].lower()
    return "%s on a %s site" % (r["what"], r["touchKind"])


def pct(x, n):
    return 100.0 * x / n if n else float("nan")


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    arg = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    base = arg("--dir", os.path.join("replays", "study", "gold-v17-2026-11-14"))
    a16 = answers(os.path.join(base, "answers-v16.csv"))
    a17 = answers(os.path.join(base, "answers-v17.csv"))
    probe = {}
    for r in read(os.path.join(base, "probe-v17", "turns.csv")):
        if r["us"] == 1:
            probe[(r["gid"], r["t"])] = r
    print("# The kiting rollout's footprint: v16's answers on v17's 270 recorded Gold games (footprint.py)")
    print()
    for f in ("answers-v16.csv", "answers-v17.csv", os.path.join("probe-v17", "turns.csv")):
        print("input %s sha256 %s" % (f.replace("\\", "/"), hashlib.sha256(open(os.path.join(base, f), "rb").read()).hexdigest()))
    print()

    # ------------------------------------------------ the control
    turns17 = sum(len(g) for g in a17.values())
    diff17 = [(gid, t) for gid, g in a17.items() for t, r in g.items() if r["same"] != "1"]
    marker17 = sum(1 for g in a17.values() for r in g.values() if r["marker"] == "1")
    print("## 1. The control: v17's answers on its own games")
    print()
    print("- %d games, %d turns compared; turns where v17's lines differ from the record: %d; turn-0 build markers excused (an empty "
          "TRAIN against the recorded marker): %d" % (len(a17), turns17, len(diff17), marker17))
    for gid, t in diff17[:10]:
        r = a17[gid][t]
        print("    differs: game %d turn %d: recorded [%s | %s] v17 [%s | %s]" % (gid, t, r["recQueen"], r["recTrain"], r["botQueen"], r["botTrain"]))
    print()

    # ------------------------------------------------ the cross-check with cgAttribute
    att = {}
    for u in (1, 2, 3):
        for line in open(os.path.join(base, "as-v16-upload-0%d.txt" % u), encoding="utf-8", errors="replace"):
            m = LINE.match(line)
            if m:
                att[int(m.group(2))] = {"verdict": m.group(1), "compared": int(m.group(5)), "turns": int(m.group(6)), "diffs": int(m.group(8)),
                                        "first": int(m.group(9)) if m.group(9) else -1, "rec": m.group(10), "bot": m.group(12), "upload": u}
    ok = bad = 0
    mism = []
    for gid in sorted(att):
        g = a16.get(gid, {})
        diffs = sum(1 for r in g.values() if r["same"] != "1")
        first = min([t for t, r in g.items() if r["same"] != "1"] or [-1])
        same_first = first < 0 or (g[first]["recQueen"] == att[gid]["rec"] and g[first]["botQueen"] == att[gid]["bot"])
        if diffs == att[gid]["diffs"] and first == att[gid]["first"] and len(g) == att[gid]["compared"] and same_first:
            ok += 1
        else:
            bad += 1
            mism.append((gid, diffs, att[gid]["diffs"], first, att[gid]["first"], len(g), att[gid]["compared"]))
    print("## 2. The cross-check with cgAttribute -Pbot=v16 (as-v16-upload-0N.txt)")
    print()
    print("- %d games in cgAttribute's output, %d in answers-v16.csv; the count of differing turns, the first differing turn (with its "
          "two queen lines) and the turns compared agree in %d games, disagree in %d" % (len(att), len(a16), ok, bad))
    for x in mism[:10]:
        print("    game %d: diffs %d / cgAttribute %d, first %d / %d, compared %d / %d" % x)
    print()

    # ------------------------------------------------ the footprint
    rows = []
    touch_off = Counter()
    for gid, g in a16.items():
        for t, r in g.items():
            p = probe.get((gid, t))
            assert p is not None, (gid, t)
            if int(r["touched"]) != p["touch"]:
                touch_off["turn 0" if t == 0 else "later"] += 1
            rows.append((gid, t, r, p))
    n = len(rows)
    dif = [x for x in rows if x[2]["same"] != "1"]
    qdif = [x for x in dif if x[2]["recQueen"] != x[2]["botQueen"]]
    tdif = [x for x in dif if x[2]["recTrain"] != x[2]["botTrain"] and not (x[1] == 0 and x[2]["botTrain"] == "TRAIN")]
    games_d = {x[0] for x in dif}
    per_game = Counter(x[0] for x in dif)
    turns_g = Counter(x[0] for x in rows)
    print("## 3. The footprint")
    print()
    print("- %d games, %d turns (the probe's rows joined on game and turn): v16 commands differently in %d games (%d the same "
          "throughout), on %d turns (%.2f %% of the turns)" % (len(a16), n, len(games_d), len(a16) - len(games_d), len(dif), pct(len(dif), n)))
    print("- the touched site the referee reports (the bot's input, used for the forms) and the probe's geometric touch disagree on "
          "turn 0 of %d games and on %d later turns" % (touch_off["turn 0"], touch_off["later"]))
    d = sorted(per_game[g] for g in a16)
    dd = sorted(per_game[g] for g in games_d)
    print("- differing turns a game: mean %.1f over all games; in a game with a difference median %d, quartiles %d and %d, the most %d" % (
        sum(d) / float(len(d)), statistics.median(dd), dd[len(dd) // 4], dd[3 * len(dd) // 4], dd[-1]))
    print("- the queen's line differs on %d of them, the TRAIN line on %d (both on %d)" % (
        len(qdif), len(tdif), len({(x[0], x[1]) for x in qdif} & {(x[0], x[1]) for x in tdif})))
    firsts = sorted(min(x[1] for x in dif if x[0] == g) for g in games_d)
    print("- the first differing turn: median %d, quartiles %d and %d, the earliest %d" % (
        statistics.median(firsts), firsts[len(firsts) // 4], firsts[3 * len(firsts) // 4], firsts[0]))
    first_con = {}
    for gid, t, r, p in rows:
        if p["k250"] > 0 and (gid not in first_con or t < first_con[gid]):
            first_con[gid] = t
    lag = Counter()
    for g in games_d:
        f = min(x[1] for x in dif if x[0] == g)
        k = f - first_con[g]
        lag["on the first contact turn" if k == 0 else "1-5 turns later" if k <= 5 else "6-20 turns later" if k <= 20 else "more than 20 turns later"] += 1
    print("- the first differing turn against the game's first contact turn: %s" % ", ".join(
        "%s %d" % (k, lag[k]) for k in ("on the first contact turn", "1-5 turns later", "6-20 turns later", "more than 20 turns later")))
    nodiff = [g for g in a16 if g not in games_d]
    print("- the %d games without a difference: %s" % (len(nodiff), "; ".join(
        "%d (%d turns, %d contact turns)" % (g, turns_g[g], sum(1 for x in rows if x[0] == g and x[3]["k250"] > 0)) for g in sorted(nodiff))))
    print()

    def cls(p):
        return "contact" if p["k250"] > 0 else ("near" if p["k500"] > 0 else "none")
    print("### 3a. By the nearest enemy knight (the turn's state)")
    print()
    print("| class | turns | share of all turns | differing turns | share of the differing turns | differing rate |")
    print("| --- | --- | --- | --- | --- | --- |")
    for c, label in (("contact", "an enemy knight within 250 (contact)"), ("near", "within 500, none within 250"), ("none", "none within 500")):
        nt = sum(1 for x in rows if cls(x[3]) == c)
        nd = sum(1 for x in dif if cls(x[3]) == c)
        print("| %s | %d | %.1f %% | %d | %.1f %% | %.1f %% |" % (label, nt, pct(nt, n), nd, pct(nd, len(dif)), pct(nd, nt)))
    print()
    print("- off the contact turns, the turns since the last contact turn of the game (a differing turn with k250 = 0): %s" % (
        ", ".join("%s %d" % (k, v) for k, v in since_contact(rows, dif))))
    print()

    print("### 3b. By phase")
    print()
    print("| turns | turns compared | contact turns | differing turns | of them on contact turns | differing rate on contact turns | off contact |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for lo, hi in PHASES:
        r_ = [x for x in rows if lo <= x[1] < hi]
        c_ = [x for x in r_ if x[3]["k250"] > 0]
        d_ = [x for x in dif if lo <= x[1] < hi]
        dc = [x for x in d_ if x[3]["k250"] > 0]
        print("| %d-%d | %d | %d | %d | %d (%.1f %%) | %.1f %% | %.1f %% |" % (
            lo, hi - 1, len(r_), len(c_), len(d_), len(dc), pct(len(dc), len(d_)), pct(len(dc), len(c_)), pct(len(d_) - len(dc), len(r_) - len(c_))))
    print()

    print("### 3c. What v17 did where v16 differs (the queen's line; v17's recorded command against v16's answer)")
    print()
    print("| kind | differing turns | on contact turns | near | none | v17's towersCov 0/1/2/3/4+ there | v17's HP to knights on the turn, a turn |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    kinds = Counter()
    by = defaultdict(Counter)
    cov = defaultdict(Counter)
    kd = Counter()
    for gid, t, r, p in qdif:
        k = kind(r["recQueen"], r["botQueen"], int(r["touched"]))
        kinds[k] += 1
        by[k][cls(p)] += 1
        cov[k][min(p["towersCov"], 4)] += 1
        kd[k] += p["kd"]
    for k, c in kinds.most_common():
        print("| %s | %d (%.1f %%) | %d | %d | %d | %s | %.3f |" % (k, c, pct(c, len(qdif)), by[k]["contact"], by[k]["near"], by[k]["none"],
                                                             "/".join(str(cov[k][i]) for i in range(5)), kd[k] / float(c)))
    print("| the TRAIN line only | %d | %d | %d | %d | | |" % (
        len(dif) - len(qdif), sum(1 for x in dif if x not in qdif and cls(x[3]) == "contact"),
        sum(1 for x in dif if x not in qdif and cls(x[3]) == "near"), sum(1 for x in dif if x not in qdif and cls(x[3]) == "none")))
    same_con = [x for x in rows if x[3]["k250"] > 0 and x[2]["same"] == "1"]
    print("| (contact turns where v16 answers as v17 did) | %d | %d | | | %s | %.3f |" % (
        len(same_con), len(same_con), "/".join(str(sum(1 for x in same_con if min(x[3]["towersCov"], 4) == i)) for i in range(5)),
        sum(x[3]["kd"] for x in same_con) / float(max(1, len(same_con)))))
    print()
    print("The HP column is v17's own loss on that turn of the record (what the turn cost where v17 chose so), not a comparison with "
          "what v16's answer would have cost.")
    print()
    print("- v17's BUILDs of the touched site on differing turns, by what they did: %s" % "; ".join(
        "%s %d" % (k, v) for k, v in Counter(structure(p) for gid, t, r, p in qdif if form(r["recQueen"], int(r["touched"])) == "Bt").most_common()))
    print("- v16's BUILDs of the touched site on differing turns (on v17's positions): %s" % "; ".join(
        "%s %d" % (k, v) for k, v in Counter(bstructure(r["botQueen"], p) for gid, t, r, p in qdif if form(r["botQueen"], int(r["touched"])) == "Bt").most_common()))
    print()

    print("### 3d. Stand or step: the contact turns")
    print()
    con = [x for x in rows if x[3]["k250"] > 0]
    tab = Counter((form(x[2]["recQueen"], int(x[2]["touched"])), form(x[2]["botQueen"], int(x[2]["touched"]))) for x in con)
    forms = ("M", "Bt", "Bw", "W")
    print("%d contact turns. v17's recorded command (rows) against v16's answer (columns), the same turn:" % len(con))
    print()
    print("| v17 \\ v16 | %s | all |" % " | ".join(NAMES[f] for f in forms))
    print("| --- |%s --- |" % (" --- |" * len(forms)))
    for fr in forms:
        print("| %s | %s | %d |" % (NAMES[fr], " | ".join(str(tab[(fr, fb)]) for fb in forms), sum(tab[(fr, fb)] for fb in forms)))
    print("| all | %s | %d |" % (" | ".join(str(sum(tab[(fr, fb)] for fr in forms)) for fb in forms), len(con)))
    print()
    v16move = [x for x in con if form(x[2]["botQueen"], int(x[2]["touched"])) == "M"]
    stand = [x for x in v16move if form(x[2]["recQueen"], int(x[2]["touched"])) in ("Bt", "W")]
    same_move = [x for x in v16move if x[2]["recQueen"] == x[2]["botQueen"]]
    other_move = [x for x in v16move if form(x[2]["recQueen"], int(x[2]["touched"])) == "M" and x[2]["recQueen"] != x[2]["botQueen"]]
    walk = [x for x in v16move if form(x[2]["recQueen"], int(x[2]["touched"])) == "Bw"]
    print("- contact turns where v16 answers MOVE: %d. v17 makes the same MOVE on %d (%.1f %%), another MOVE on %d (%.1f %%), stands "
          "(BUILD of the touched site or WAIT) on %d (%.1f %%), walks by BUILD on %d (%.1f %%)" % (
              len(v16move), len(same_move), pct(len(same_move), len(v16move)), len(other_move), pct(len(other_move), len(v16move)),
              len(stand), pct(len(stand), len(v16move)), len(walk), pct(len(walk), len(v16move))))
    print("- so the rollout chose no heading where v16 stepped (v17 does not MOVE where v16 MOVEs) on %d (%.1f %%) of these turns: the "
          "stand %d, and %d where the turn then went to the flight's walk by BUILD to an own tower she does not touch" % (
              len(stand) + len(walk), pct(len(stand) + len(walk), len(v16move)), len(stand), len(walk)))
    v16kite = [x for x in v16move if is_kite_form(x[2]["botQueen"], x[3]["qx"], x[3]["qy"])]
    print("- of v16's MOVEs, in the kiting's form (a point 200 away): %d. There v17 makes the same MOVE on %d (%.1f %%), another MOVE in the "
          "kiting's form on %d (%.1f %%), another MOVE on %d, stands on %d (%.1f %%), walks by BUILD on %d" % (
              len(v16kite), sum(1 for x in v16kite if x[2]["recQueen"] == x[2]["botQueen"]),
              pct(sum(1 for x in v16kite if x[2]["recQueen"] == x[2]["botQueen"]), len(v16kite)),
              sum(1 for x in v16kite if x[2]["recQueen"] != x[2]["botQueen"] and is_kite_form(x[2]["recQueen"], x[3]["qx"], x[3]["qy"])),
              pct(sum(1 for x in v16kite if x[2]["recQueen"] != x[2]["botQueen"] and is_kite_form(x[2]["recQueen"], x[3]["qx"], x[3]["qy"])), len(v16kite)),
              sum(1 for x in v16kite if form(x[2]["recQueen"], int(x[2]["touched"])) == "M" and x[2]["recQueen"] != x[2]["botQueen"]
                  and not is_kite_form(x[2]["recQueen"], x[3]["qx"], x[3]["qy"])),
              sum(1 for x in v16kite if form(x[2]["recQueen"], int(x[2]["touched"])) in ("Bt", "W")),
              pct(sum(1 for x in v16kite if form(x[2]["recQueen"], int(x[2]["touched"])) in ("Bt", "W")), len(v16kite)),
              sum(1 for x in v16kite if form(x[2]["recQueen"], int(x[2]["touched"])) == "Bw")))
    v17kite_new = [x for x in con if is_kite_form(x[2]["recQueen"], x[3]["qx"], x[3]["qy"]) and form(x[2]["botQueen"], int(x[2]["touched"])) != "M"]
    print("- the other way: contact turns where v17 MOVEs in the kiting's form and v16 does not MOVE: %d (v16 builds on the touched site "
          "on %d, walks by BUILD on %d)" % (len(v17kite_new), sum(1 for x in v17kite_new if form(x[2]["botQueen"], int(x[2]["touched"])) == "Bt"),
                                            sum(1 for x in v17kite_new if form(x[2]["botQueen"], int(x[2]["touched"])) == "Bw")))
    print("- the stand turns (v17 stands where v16 MOVEs, contact): %d, by what v17 did: %s; with towersCov 0/1/2/3/4+: %s; by phase %s; "
          "HP to knights on the turn %.2f a turn (the same turn of the record, v17's)" % (
              len(stand), "; ".join("%s %d" % (k, v) for k, v in Counter(structure(x[3]) if form(x[2]["recQueen"], int(x[2]["touched"])) == "Bt" else "WAIT"
                                                                          for x in stand).most_common()),
              "/".join(str(sum(1 for x in stand if min(x[3]["towersCov"], 4) == c)) for c in range(5)),
              ", ".join("%d-%d %d" % (lo, hi - 1, sum(1 for x in stand if lo <= x[1] < hi)) for lo, hi in PHASES),
              sum(x[3]["kd"] for x in stand) / float(max(1, len(stand)))))
    print("- all contact turns: v17 stands (BUILD of the touched site or WAIT) on %d of %d (%.1f %%); v16's answers stand on %d (%.1f %%); "
          "v17 MOVEs on %d (%.1f %%), v16 on %d (%.1f %%)" % (
              sum(1 for x in con if form(x[2]["recQueen"], int(x[2]["touched"])) in ("Bt", "W")), len(con),
              pct(sum(1 for x in con if form(x[2]["recQueen"], int(x[2]["touched"])) in ("Bt", "W")), len(con)),
              sum(1 for x in con if form(x[2]["botQueen"], int(x[2]["touched"])) in ("Bt", "W")),
              pct(sum(1 for x in con if form(x[2]["botQueen"], int(x[2]["touched"])) in ("Bt", "W")), len(con)),
              sum(1 for x in con if form(x[2]["recQueen"], int(x[2]["touched"])) == "M"), pct(sum(1 for x in con if form(x[2]["recQueen"], int(x[2]["touched"])) == "M"), len(con)),
              len(v16move), pct(len(v16move), len(con))))
    print()
    print("### 3e. The stand rate by phase (contact turns where v16 answers MOVE)")
    print()
    print("| turns | contact turns | v16 MOVEs | v17 the same MOVE | another MOVE | stands | walks |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for lo, hi in PHASES:
        c_ = [x for x in con if lo <= x[1] < hi]
        m_ = [x for x in v16move if lo <= x[1] < hi]
        print("| %d-%d | %d | %d | %d | %d | %d (%.1f %%) | %d |" % (
            lo, hi - 1, len(c_), len(m_), sum(1 for x in m_ if x in same_move), sum(1 for x in m_ if x in other_move),
            sum(1 for x in m_ if x in stand), pct(sum(1 for x in m_ if x in stand), len(m_)), sum(1 for x in m_ if x in walk)))


def bstructure(line, p):
    """What v16's BUILD of the touched site would do, by the probe's row of the turn."""
    s = line.split()[2]
    if p["touchKind"] == "T" and s == "TOWER":
        return "a top-up of the own tower (%s)" % ("below 700" if 0 <= p["touchHp"] < 700 else "700 or more")
    if p["touchKind"] == "M" and s == "MINE":
        return "a mine upgrade"
    if p["touchKind"] == "F":
        return "a new %s on a free site" % s.lower()
    return "%s on a %s site" % (s, p["touchKind"])


def since_contact(rows, dif):
    """For the differing turns with k250 = 0: the turns since the game's last contact turn, binned."""
    last = {}
    by_game = defaultdict(list)
    for x in rows:
        by_game[x[0]].append(x)
    since = {}
    for gid, xs in by_game.items():
        lc = None
        for x in sorted(xs, key=lambda y: y[1]):
            if x[3]["k250"] > 0:
                lc = x[1]
            since[(gid, x[1])] = None if lc is None else x[1] - lc
    bins = Counter()
    for x in dif:
        if x[3]["k250"] > 0:
            continue
        s = since[(x[0], x[1])]
        b = "no contact yet" if s is None else "1 turn" if s == 1 else "2-5 turns" if s <= 5 else "6-20 turns" if s <= 20 else "more than 20"
        bins[b] += 1
    order = ("1 turn", "2-5 turns", "6-20 turns", "more than 20", "no contact yet")
    return [(k, bins[k]) for k in order]


if __name__ == "__main__":
    main(sys.argv)
