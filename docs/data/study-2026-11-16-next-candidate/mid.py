"""v18's midgame in Gold: the towers standing by class, what fills the turns between the towers, the releases by distance.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-16-next-candidate/mid.py OUT.txt [--probe DIR]

Inputs and the game classes as losses.py.
- hold turn: an enemy knight within 500 of the queen and none within 250 (LADDER_CLEAR's state once two towers stand).
- contact turn: an enemy knight within 250.
- a walk turn: a BUILD on a site she does not touch, by what it would build ("new tower": TOWER on a free site; "own
  tower": TOWER on an own tower, the hold, the flight or the idle walk; "mine": MINE on a free site or an own mine;
  "barracks"); a MOVE turn: kiting, the flight or a planned detour.
- a dead top-up: a BUILD TOWER on the touched own tower with 700 HP or more.
"""
import sys
from collections import Counter

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from losses import load, fnum, mean, med, at, section  # noqa: E402

CLS = ["kill", "won race", "lost race", "death"]
SPANS = [(50, 100), (100, 150), (150, 200), (200, 250)]


def kind(r):
    if r["cmd"] == "M":
        return "move"
    if r["cmd"] != "B":
        return "wait"
    touch = r["site"] == r["touch"]
    if r["what"] == "TOWER":
        if touch:
            if r["touchKind"] == "T":
                return "dead top-up" if fnum(r["touchHp"]) >= 700 else "top-up"
            return "build tower"
        return "walk: own tower" if r["targetKind"] == "T" else "walk: new tower"
    if r["what"] == "MINE":
        return ("upgrade mine" if r["touchKind"] == "M" else "build mine") if touch else "walk: mine"
    if r["what"].startswith("BARRACKS"):
        return "build barracks" if touch else "walk: barracks"
    return "other"


KINDS = ["top-up", "dead top-up", "build tower", "walk: new tower", "walk: own tower", "build mine", "upgrade mine", "walk: mine", "build barracks",
         "walk: barracks", "move"]


def main():
    out = sys.argv[1]
    probe = "replays/study/gold-v18-2026-11-16/probe-v18"
    if "--probe" in sys.argv:
        probe = sys.argv[sys.argv.index("--probe") + 1]
    games = load(probe)
    n = float(len(games))
    by = {c: [g for g in games if g["cls"] == c] for c in CLS}
    L = ["v18's midgame in Gold: %d games (docs/data/study-2026-11-16-next-candidate/mid.py)." % len(games)]

    section(L, "1. own towers standing / covering the queen / summed tower HP at a turn, by class (games still running)")
    for c in CLS + ["all"]:
        sub = games if c == "all" else by[c]
        L.append("  %-10s %s" % (c, "  ".join("t%d %.2f/%.2f/%.0f" % (
            t, mean([at(g["ts"], t, "T") for g in sub if g["len"] > t]), mean([at(g["ts"], t, "towersCov") for g in sub if g["len"] > t]),
            mean([at(g["ts"], t, "thpSum") for g in sub if g["len"] > t])) for t in (50, 75, 100, 125, 150, 175, 200, 225))))
    L.append("  the opponent's, the same (towers / covering their queen / summed HP):")
    for c in CLS + ["all"]:
        sub = games if c == "all" else by[c]
        L.append("  %-10s %s" % (c, "  ".join("t%d %.2f/%.2f/%.0f" % (
            t, mean([at(g["os"], t, "T") for g in sub if g["len"] > t]), mean([at(g["os"], t, "towersCov") for g in sub if g["len"] > t]),
            mean([at(g["os"], t, "thpSum") for g in sub if g["len"] > t])) for t in (50, 75, 100, 125, 150, 175, 200, 225))))

    section(L, "2. our queen's turns a game by kind and phase (all games); HP to knights on them after the slash")
    for a, b in SPANS:
        rows = [r for g in games for r in g["ts"][a:b]]
        cnt, kd = Counter(), Counter()
        for r in rows:
            k = kind(r)
            cnt[k] += 1
            kd[k] += fnum(r["kd"])
        L.append("  turns %3d-%3d: %s" % (a, b, ", ".join("%s %.1f/%.2f" % (k, cnt[k] / n, kd[k] / n) for k in KINDS if cnt[k])))
        hold = sum(1 for r in rows if fnum(r["k500"]) > 0 and fnum(r["k250"]) == 0)
        cont = sum(1 for r in rows if fnum(r["k250"]) > 0)
        L.append("                 hold turns %.1f, contact turns %.1f, free turns %.1f; income below 3 on %.1f, below 3 with fewer than 6 towers on %.1f" % (
            hold / n, cont / n, (len(rows) - hold - cont) / n, sum(1 for r in rows if fnum(r["income"]) < 3) / n,
            sum(1 for r in rows if fnum(r["income"]) < 3 and fnum(r["T"]) < 6) / n))
    for c in ("lost race", "won race"):
        m = float(len(by[c]))
        for a, b in SPANS:
            rows = [r for g in by[c] for r in g["ts"][a:b]]
            cnt = Counter(kind(r) for r in rows)
            hold = sum(1 for r in rows if fnum(r["k500"]) > 0 and fnum(r["k250"]) == 0)
            cont = sum(1 for r in rows if fnum(r["k250"]) > 0)
            L.append("  %-9s turns %3d-%3d: hold %.1f, contact %.1f; %s" % (c, a, b, hold / m, cont / m, ", ".join("%s %.1f" % (k, cnt[k] / m) for k in KINDS if cnt[k])))

    section(L, "3. between the fourth tower and the fifth (games with both): what the turns went to")
    rows = []
    for g in games:
        tb = [int(e["t"]) for e in g["ev"] if e["event"] == "built" and e["kind"] == "TOWER"]
        if len(tb) < 5:
            continue
        a, b = tb[3] + 1, tb[4]
        seg = g["ts"][a:b]
        cnt = Counter(kind(r) for r in seg)
        rows.append({"gap": b - a + 1, "cnt": cnt, "hold": sum(1 for r in seg if fnum(r["k500"]) > 0 and fnum(r["k250"]) == 0),
                     "contact": sum(1 for r in seg if fnum(r["k250"]) > 0), "kd": sum(fnum(r["kd"]) for r in seg),
                     "mines": sum(1 for e in g["ev"] if e["event"] == "built" and e["kind"] == "MINE" and a <= int(e["t"]) < b),
                     "barracks": sum(1 for e in g["ev"] if e["event"] == "built" and e["kind"] == "BARRACKS-K" and a <= int(e["t"]) < b),
                     "lost": sum(1 for e in g["ev"] if e["event"] == "lost" and e["kind"] == "TOWER" and a <= int(e["t"]) < b), "cls": g["cls"]})
    if rows:
        m = float(len(rows))
        L.append("  %d games; the gap %.1f turns (median %d); in it: hold %.1f, contact %.1f, HP to knights %.2f; mines built %.2f, the second barracks %.2f, towers lost %.2f" % (
            len(rows), mean([r["gap"] for r in rows]), med([r["gap"] for r in rows]), mean([r["hold"] for r in rows]), mean([r["contact"] for r in rows]),
            mean([r["kd"] for r in rows]), mean([r["mines"] for r in rows]), mean([r["barracks"] for r in rows]), mean([r["lost"] for r in rows])))
        L.append("  turns by kind: " + ", ".join("%s %.1f" % (k, sum(r["cnt"][k] for r in rows) / m) for k in KINDS))
        for name, test in (("with the barracks in the gap", lambda r: r["barracks"] > 0), ("without", lambda r: r["barracks"] == 0)):
            sub = [r for r in rows if test(r)]
            if sub:
                L.append("  %s: %d games, the gap %.1f (median %d), hold %.1f, mines %.2f, HP %.2f" % (
                    name, len(sub), mean([r["gap"] for r in sub]), med([r["gap"] for r in sub]), mean([r["hold"] for r in sub]), mean([r["mines"] for r in sub]),
                    mean([r["kd"] for r in sub])))
    never5 = [g for g in games if sum(1 for e in g["ev"] if e["event"] == "built" and e["kind"] == "TOWER") == 4]
    L.append("  games that built exactly four towers: %d (%s); their length %.0f, their second barracks built in %d" % (
        len(never5), ", ".join("%s %d" % (c, sum(1 for g in never5 if g["cls"] == c)) for c in CLS), mean([g["len"] for g in never5]),
        sum(1 for g in never5 if sum(1 for e in g["ev"] if e["event"] == "built" and e["kind"] == "BARRACKS-K") >= 2)))

    section(L, "4. our knight releases by the distance to the enemy queen at the release (one barracks; both)")
    wv = [(g, w) for g in games for w in g["wv"] if w["type"] == "K"]
    for nb in ("1", "2"):
        for lo, hi in ((0, 700), (700, 900), (900, 1100), (1100, 1300), (1300, 9999)):
            sub = [w for _, w in wv if w["barracks"] == nb and lo <= fnum(w["dist"]) < hi]
            if len(sub) >= 20:
                L.append("  barracks %s, distance %4d-%4d: %4d releases, damage %.2f, contact turns %.1f, enemy towers %.1f; against 3 towers or more %.2f (%d), against fewer %.2f (%d)" % (
                    nb, lo, hi, len(sub), mean([fnum(w["damage"]) for w in sub]), mean([fnum(w["contactTurns"]) for w in sub]), mean([fnum(w["enemyTowers"]) for w in sub]),
                    mean([fnum(w["damage"]) for w in sub if int(w["enemyTowers"]) >= 3]), sum(1 for w in sub if int(w["enemyTowers"]) >= 3),
                    mean([fnum(w["damage"]) for w in sub if int(w["enemyTowers"]) < 3]), sum(1 for w in sub if int(w["enemyTowers"]) < 3)))
    L.append("  theirs, one barracks:")
    owv = [(g, w) for g in games for w in g["owv"] if w["type"] == "K"]
    for lo, hi in ((0, 700), (700, 900), (900, 1100), (1100, 1300), (1300, 9999)):
        sub = [w for _, w in owv if w["barracks"] == "1" and lo <= fnum(w["dist"]) < hi]
        if len(sub) >= 20:
            L.append("  distance %4d-%4d: %4d releases, damage %.2f, contact turns %.1f, our towers %.1f; against 4 or more %.2f (%d), against fewer %.2f (%d)" % (
                lo, hi, len(sub), mean([fnum(w["damage"]) for w in sub]), mean([fnum(w["contactTurns"]) for w in sub]), mean([fnum(w["enemyTowers"]) for w in sub]),
                mean([fnum(w["damage"]) for w in sub if int(w["enemyTowers"]) >= 4]), sum(1 for w in sub if int(w["enemyTowers"]) >= 4),
                mean([fnum(w["damage"]) for w in sub if int(w["enemyTowers"]) < 4]), sum(1 for w in sub if int(w["enemyTowers"]) < 4)))

    section(L, "5. our first release: its turn, the enemy's towers then, its damage; the first barracks' forward share")
    first = [(g, g["wv"][0]) for g in games if g["wv"]]
    L.append("  %d games: the turn median %d (quartiles %d / %d), distance %.0f, enemy towers at the release: %s; damage %.2f" % (
        len(first), med([int(w["t"]) for _, w in first]), sorted(int(w["t"]) for _, w in first)[len(first) // 4], sorted(int(w["t"]) for _, w in first)[(3 * len(first)) // 4],
        mean([fnum(w["dist"]) for _, w in first]), ", ".join("%d: %d (damage %.1f)" % (k, sum(1 for _, w in first if int(w["enemyTowers"]) == k),
                                                                                         mean([fnum(w["damage"]) for _, w in first if int(w["enemyTowers"]) == k]))
                                                             for k in range(0, 4)), mean([fnum(w["damage"]) for _, w in first])))
    ofirst = [(g, g["owv"][0]) for g in games if g["owv"]]
    L.append("  theirs: the turn median %d (quartiles %d / %d), distance %.0f, our towers at the release: %s; damage %.2f" % (
        med([int(w["t"]) for _, w in ofirst]), sorted(int(w["t"]) for _, w in ofirst)[len(ofirst) // 4], sorted(int(w["t"]) for _, w in ofirst)[(3 * len(ofirst)) // 4],
        mean([fnum(w["dist"]) for _, w in ofirst]), ", ".join("%d: %d (damage %.1f)" % (k, sum(1 for _, w in ofirst if int(w["enemyTowers"]) == k),
                                                                                           mean([fnum(w["damage"]) for _, w in ofirst if int(w["enemyTowers"]) == k]))
                                                               for k in range(0, 4)), mean([fnum(w["damage"]) for _, w in ofirst])))
    b1 = [e for g in games for e in [x for x in g["ev"] if x["event"] == "built" and x["kind"] == "BARRACKS-K"][:1]]
    ob1 = [e for g in games for e in [x for x in g["oev"] if x["event"] == "built" and x["kind"].startswith("BARRACKS")][:1]]
    L.append("  our first barracks: turn median %d, forward share %.2f, home distance %.0f; theirs: turn median %d, forward share %.2f, home distance %.0f" % (
        med([int(e["t"]) for e in b1]), mean([fnum(e["fwd"]) for e in b1]), mean([fnum(e["homeDist"]) for e in b1]),
        med([int(e["t"]) for e in ob1]), mean([fnum(e["fwd"]) for e in ob1]), mean([fnum(e["homeDist"]) for e in ob1])))

    section(L, "6. dead top-ups (the touched own tower at 700 HP or more) a game by phase, and what else was there")
    for a, b in [(0, 50)] + SPANS:
        rows = [r for g in games for r in g["ts"][a:b] if kind(r) == "dead top-up"]
        m = max(1, len(rows))
        L.append("  turns %3d-%3d: %.1f a game; a knight within 500 on %.0f %%; another own tower below 600 HP on %.0f %% (within 300 of her: %.0f %%); a free gold site under cover on %.0f %%; towers standing %.1f, fewer than 6 on %.0f %%" % (
            a, b, len(rows) / n, 100.0 * sum(1 for r in rows if fnum(r["k500"]) > 0) / m, 100.0 * sum(1 for r in rows if fnum(r["towersLow"]) > 0) / m,
            100.0 * sum(1 for r in rows if 0 <= fnum(r["lowTDist"]) < 300) / m, 100.0 * sum(1 for r in rows if fnum(r["covFreeGold"]) > 0) / m,
            mean([fnum(r["T"]) for r in rows]) if rows else float("nan"), 100.0 * sum(1 for r in rows if fnum(r["T"]) < 6) / m))

    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
