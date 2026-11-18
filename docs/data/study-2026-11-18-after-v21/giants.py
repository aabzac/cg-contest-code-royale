"""The enemy's giants in the play's Gold games (v21's 371 and the 266 of v20 the rule of the early barracks would not
change): who trains them, when, what a giant takes, what the queen does meanwhile, and the result by the towers lost.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-18-after-v21/giants.py OUT.txt

Definitions (losses.py's, and):
- a giant: one giant release of the opponent (a wave row of type G; the barracks column is the number released together).
- a tower lost to a giant: the probe's "lost TOWER" event with the cause "giant".
- giant-turns: the enemy giants on the board summed over our turns (the eGiants column).
- the giant barracks: the opponent's "built BARRACKS-G" event.
"""
import csv
import importlib.util
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("after_v21_losses", os.path.join(HERE, "losses.py"))
Lz = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(Lz)
R, A = Lz.R, Lz.A


def quart(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return "- / - / -"
    return "%.0f / %.0f / %.0f" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])


def m(xs):
    return A.mean(list(xs))


def opp_rows(ver):
    """gid -> the opponent's waves and events."""
    probe = A.VERSIONS[ver]["probe"]
    waves, events = defaultdict(list), defaultdict(list)
    for name, store in (("waves", waves), ("events", events)):
        with open(os.path.join(probe, name + ".csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["us"] == "0":
                    store[r["gid"]].append(r)
    return waves, events


def main():
    out = sys.argv[1]
    v20 = Lz.enrich(R.load("v20"))
    v21 = Lz.enrich(R.load("v21"))
    changed, _ = R.changed_for_v20()
    extra = {}
    for ver in ("v20", "v21"):
        extra[ver] = opp_rows(ver)
    play = []
    for ver, gs in (("v21", v21), ("v20", [g for g in v20 if g["gid"] not in changed])):
        waves, events = extra[ver]
        for g in gs:
            g["ver"] = ver
            g["owv"] = sorted(waves.get(str(g["gid"]), []), key=lambda r: int(r["t"]))
            g["oev"] = sorted(events.get(str(g["gid"]), []), key=lambda r: int(r["t"]))
            g["grel"] = [int(w["t"]) for w in g["owv"] if w["type"] == "G" for _ in range(int(w["barracks"]))]
            g["arel"] = [int(w["t"]) for w in g["owv"] if w["type"] == "A"]
            g["gbar"] = next((int(e["t"]) for e in g["oev"] if e["event"] == "built" and e["kind"] == "BARRACKS-G"), None)
            g["tlost"] = sorted(int(e["t"]) for e in g["ev"] if e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant")
            g["our_arch"] = sum(1 for w in g["wv"] if w["type"] == "A")
            play.append(g)
    gg = [g for g in play if g["grel"]]
    L = ["The enemy's giants in the play's Gold games (docs/data/study-2026-11-18-after-v21/giants.py): %d games, %d with enemy giants (%.1f %%)." % (
        len(play), len(gg), 100.0 * len(gg) / len(play))]

    L += ["", "== 1. the result by the giants released and by the own towers lost to them"]
    rest = [g for g in play if not g["grel"]]
    L.append(Lz.summary("giant games", gg))
    L.append(Lz.summary("the other games", rest))
    for lo, hi in ((1, 1), (2, 2), (3, 4), (5, 99)):
        L.append(Lz.summary("giants released: %s" % ("%d" % lo if lo == hi else "%d-%d" % (lo, hi) if hi < 99 else "%d or more" % lo), [g for g in gg if lo <= len(g["grel"]) <= hi]))
    for lo, hi in ((0, 0), (1, 2), (3, 4), (5, 6), (7, 99)):
        L.append(Lz.summary("towers lost to giants: %s" % ("%d" % lo if lo == hi else "%d-%d" % (lo, hi) if hi < 99 else "%d or more" % lo), [g for g in gg if lo <= len(g["tlost"]) <= hi]))
    L.append("  by the opponent's rating: " + "; ".join("%s: giants in %.0f %% of %d games" % (
        "%d-%d" % (lo, hi), 100 * m(1.0 if g["grel"] else 0.0 for g in play if lo <= (g["rating"] or 0) < hi), sum(1 for g in play if lo <= (g["rating"] or 0) < hi))
        for lo, hi in ((-99, 20), (20, 22), (22, 24), (24, 26), (26, 99))))

    L += ["", "== 2. what a giant does"]
    rel = sum(len(g["grel"]) for g in gg)
    gt = sum(sum(A.fnum(r["eGiants"]) for r in g["ts"]) for g in gg)
    lost = sum(len(g["tlost"]) for g in gg)
    L.append("  %d giants released in %d games (%.2f a giant game); a giant is on the board %.1f turns; own towers lost to giants %d: %.2f a giant, %.2f a giant game" % (
        rel, len(gg), rel / len(gg), gt / rel, lost, lost / rel, lost / len(gg)))
    L.append("  the turns (quartiles): the giant barracks built %s; the first giant released %s; the second %s; our first tower lost to a giant %s (%d games); the last giant released %s" % (
        quart(g["gbar"] for g in gg), quart(g["grel"][0] for g in gg), quart(g["grel"][1] for g in gg if len(g["grel"]) > 1), quart(g["tlost"][0] for g in gg if g["tlost"]),
        sum(1 for g in gg if g["tlost"]), quart(g["grel"][-1] for g in gg)))
    L.append("  from the giant barracks to the first giant: %s turns; from the first giant to our first tower lost: %s turns" % (
        quart(g["grel"][0] - g["gbar"] for g in gg if g["gbar"] is not None), quart(g["tlost"][0] - g["grel"][0] for g in gg if g["tlost"])))
    at = [(g, g["ts"][min(g["grel"][0], len(g["ts"]) - 1)], g["op"][min(g["grel"][0], len(g["op"]) - 1)]) for g in gg]
    L.append("  at the first giant's release: own towers %.2f, own knight barracks %.2f, our gold %.0f, our income %.1f; the opponent's income %.1f, its towers %.2f, its mines %.2f; our queen's HP %.1f, theirs %.1f" % (
        m(A.fnum(r["T"]) for _, r, _ in at), m(A.fnum(r["B"]) for _, r, _ in at), m(A.fnum(r["gold"]) for _, r, _ in at), m(A.fnum(r["income"]) for _, r, _ in at),
        m(A.fnum(o["income"]) for _, _, o in at), m(A.fnum(o["T"]) for _, _, o in at), m(A.fnum(o["M"]) for _, _, o in at), m(A.fnum(r["hp"]) for _, r, _ in at), m(A.fnum(o["hp"]) for _, _, o in at)))
    gturns = [r for g in gg for r in g["ts"] if A.fnum(r["eGiants"]) > 0]
    L.append("  the %.1f turns a giant game with a giant on the board: enemy giants out %.2f, enemy knights out %.1f, a knight within 500 of our queen on %.0f %% of them, within 250 on %.0f %%; own towers %.2f; our gold %.0f; "
             "her commands: %s" % (len(gturns) / len(gg), m(A.fnum(r["eGiants"]) for r in gturns), m(A.fnum(r["eKnights"]) for r in gturns), 100 * m(1.0 if A.fnum(r["k500"]) > 0 else 0.0 for r in gturns),
                                   100 * m(1.0 if A.fnum(r["k250"]) > 0 else 0.0 for r in gturns), m(A.fnum(r["T"]) for r in gturns), m(A.fnum(r["gold"]) for r in gturns),
                                   ", ".join("%s %.0f %%" % (k, 100.0 * v / len(gturns)) for k, v in Counter(r["cmd"] + ("-" + r["what"] + ("/" + r["targetKind"]) if r["cmd"] == "B" else "") for r in gturns).most_common(7))))
    # gold we hold and spend while giants are out
    L.append("  our knight releases while a giant is out: %.2f a giant game; our gold at the first giant's release: below 100 in %.0f %% of the games, 100-199 in %.0f %%, 200 or more in %.0f %%" % (
        m(sum(1 for w in g["wv"] if w["type"] == "K" and int(w["t"]) < len(g["ts"]) and A.fnum(g["ts"][int(w["t"])]["eGiants"]) > 0) for g in gg),
        100 * m(1.0 if A.fnum(r["gold"]) < 100 else 0.0 for _, r, _ in at), 100 * m(1.0 if 100 <= A.fnum(r["gold"]) < 200 else 0.0 for _, r, _ in at),
        100 * m(1.0 if A.fnum(r["gold"]) >= 200 else 0.0 for _, r, _ in at)))
    L.append("  our gold income over the 60 turns from the giant barracks: %.0f; over the 60 turns from the first giant: %.0f" % (
        m(sum(A.fnum(r["income"]) for r in g["ts"][g["gbar"]:g["gbar"] + 60]) for g in gg if g["gbar"] is not None), m(sum(A.fnum(r["income"]) for r in g["ts"][g["grel"][0]:g["grel"][0] + 60]) for g in gg)))
    nxt = []
    never = 0
    for g in gg:
        built = sorted(int(e["t"]) for e in g["ev"] if e["event"] == "built" and e["kind"] == "TOWER")
        for t in g["tlost"]:
            b = next((x for x in built if x > t), None)
            if b is None:
                never += 1
            else:
                nxt.append(b - t)
    L.append("  after a tower is lost to a giant the next own tower is built %s turns later (quartiles; %d of %d), never in %d" % (quart(nxt), len(nxt), lost, never))
    L.append("  own archers in these games: %d releases; enemy archers: %d releases in %d games" % (sum(g["our_arch"] for g in gg), sum(len(g["arel"]) for g in play), sum(1 for g in play if g["arel"])))

    L += ["", "== 3. who trains them (giant games of the games met; giants a giant game; towers lost a giant game; won; deaths)"]
    by = defaultdict(list)
    for g in play:
        by[g["opp"] or "(boss)"].append(g)
    for k in sorted(by, key=lambda k: -sum(1 for g in by[k] if g["grel"])):
        gs = [g for g in by[k] if g["grel"]]
        if len(gs) < 2:
            continue
        L.append("  %-18s %2d of %2d games; giants %.2f; the barracks at %s, the first giant at %s; towers lost %.2f; won %2d (%.0f %%), deaths %2d, lost races %2d; without giants won %d of %d; "
                 "its income at 100 %.1f, towers at 100 %.2f, knight releases %.1f" % (
                     k, len(gs), len(by[k]), m(len(g["grel"]) for g in gs), quart(g["gbar"] for g in gs), quart(g["grel"][0] for g in gs), m(len(g["tlost"]) for g in gs),
                     sum(g["won"] for g in gs), 100 * m(g["won"] for g in gs), sum(g["death"] for g in gs), sum(g["race_lost"] for g in gs),
                     sum(g["won"] for g in by[k] if not g["grel"]), sum(1 for g in by[k] if not g["grel"]), m(g["oinc100"] for g in gs), m(g["oT100"] for g in gs), m(g["orel"] for g in gs)))

    L += ["", "== 4. the giant games by the own towers lost: the towers standing and the HP to knights (turns 100-149, 150-199, 200-249)"]
    for lo, hi in ((0, 0), (1, 2), (3, 4), (5, 6), (7, 99)):
        gs = [g for g in gg if lo <= len(g["tlost"]) <= hi]
        if not gs:
            continue
        L.append("  towers lost %-10s %3d games: giants %.2f; own towers at 100 %.2f, 150 %.2f, 200 %.2f; HP to knights %.1f %.1f %.1f; the opponent's income at 100 %.1f, 150 %.1f; ours %.1f, %.1f; "
                 "our knight releases from turn 100 %.1f, theirs %.1f" % (
                     "%d" % lo if lo == hi else "%d-%d" % (lo, hi) if hi < 99 else "%d or more" % lo, len(gs), m(len(g["grel"]) for g in gs), m(g["T100"] for g in gs), m(g["T150"] for g in gs),
                     m(g["T200"] for g in gs), m(g["kdp"][3] for g in gs), m(g["kdp"][4] for g in gs), m(g["kdp"][5] for g in gs), m(g["oinc100"] for g in gs), m(g["oinc150"] for g in gs),
                     m(g["inc100"] for g in gs), m(g["inc150"] for g in gs), m(g["rel100_250"] for g in gs), m(g["orel100_250"] for g in gs)))

    L += ["", "== 5. the towers a giant takes: the tower's HP at the first hit is not in the probe; the queen's place when a tower falls to a giant"]
    rows = []
    for g in gg:
        for t in g["tlost"]:
            if t < len(g["ts"]):
                rows.append(g["ts"][t])
    L.append("  %d towers lost to giants: at the fall her command is %s; a knight within 250 on %.0f %% of those turns, within 500 on %.0f %%; own towers left %.2f; her gold %.0f" % (
        len(rows), ", ".join("%s %.0f %%" % (k, 100.0 * v / len(rows)) for k, v in Counter(r["cmd"] + ("-" + r["what"] + "/" + r["targetKind"] if r["cmd"] == "B" else "") for r in rows).most_common(6)),
        100 * m(1.0 if A.fnum(r["k250"]) > 0 else 0.0 for r in rows), 100 * m(1.0 if A.fnum(r["k500"]) > 0 else 0.0 for r in rows), m(A.fnum(r["T"]) for r in rows), m(A.fnum(r["gold"]) for r in rows)))

    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("wrote", out, len(L), "lines")


if __name__ == "__main__":
    main()
