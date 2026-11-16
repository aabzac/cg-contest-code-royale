"""Where v18's queen loses HP to knights after the opening: by the own towers covering her and by what took her there.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-16-next-candidate/late.py OUT.txt [--probe DIR]

Inputs and the game classes as losses.py. Per turn of ours (the probe's us=1 rows): kd, the HP lost to knights that turn;
towersCov, the own towers whose range covers the queen; T, the own towers standing; the command (B site what, or M).

- cover level: towersCov 0, 1, 2, 3, 4+.
- an outing: a maximal run of turns from turn 50 on, with two or more own towers standing, where fewer than two own towers
  cover her. Its purpose: the last BUILD command of ours from 5 turns before its start to its end: "mine" (what MINE),
  "tower" (a TOWER on a site that is not a touched own tower), "barracks", "top-up" (TOWER on the touched own tower: she
  stands at an outer tower), else "move" (MOVE commands only: kiting, the flight, a planned walk).
- the ladder's state: towers standing, the turn of the n-th tower built and of the second barracks.
"""
import sys
from collections import Counter, defaultdict

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from losses import load, fnum, mean, med, PHASES, section  # noqa: E402

LEVELS = ["0", "1", "2", "3", "4+"]


def level(r):
    c = int(fnum(r["towersCov"]))
    return "4+" if c >= 4 else str(c)


def purpose_of(r):
    if r["cmd"] != "B":
        return None
    if r["what"] == "MINE":
        return "mine"
    if r["what"].startswith("BARRACKS"):
        return "barracks"
    if r["what"] == "TOWER":
        return "top-up" if r["touchKind"] == "T" and r["site"] == r["touch"] else "tower"
    return None


def outings(g):
    ts = g["ts"]
    res, i, n = [], 50, len(ts)
    while i < n:
        r = ts[i]
        if fnum(r["T"]) >= 2 and fnum(r["towersCov"]) < 2:
            j = i
            while j < n and fnum(ts[j]["T"]) >= 2 and fnum(ts[j]["towersCov"]) < 2:
                j += 1
            pur = None
            for k in range(max(0, i - 5), j):
                p = purpose_of(ts[k])
                if p:
                    pur = p
            res.append({"start": i, "len": j - i, "kd": sum(fnum(x["kd"]) for x in ts[i:j]), "purpose": pur or "move",
                        "k250": sum(1 for x in ts[i:j] if fnum(x["k250"]) > 0)})
            i = j
        else:
            i += 1
    return res


def main():
    out = sys.argv[1]
    probe = "replays/study/gold-v18-2026-11-16/probe-v18"
    if "--probe" in sys.argv:
        probe = sys.argv[sys.argv.index("--probe") + 1]
    games = load(probe)
    n = float(len(games))
    L = ["Where v18's queen loses HP after the opening: %d Gold games (docs/data/study-2026-11-16-next-candidate/late.py)." % len(games)]

    section(L, "1. HP to knights a game by phase and by the own towers covering her that turn (turns a game in brackets; HP per 100 such turns after the slash)")
    for a, b in PHASES:
        cells = []
        for lv in LEVELS:
            rows = [r for g in games for r in g["ts"][a:b] if level(r) == lv]
            kd = sum(fnum(r["kd"]) for r in rows)
            cells.append("%s: %.2f (%.1f) /%.1f" % (lv, kd / n, len(rows) / n, 100.0 * kd / max(1, len(rows))))
        L.append("  turns %3d-%3d  %s" % (a, b, "   ".join(cells)))
    for name, sub in (("lost races", [g for g in games if g["cls"] == "lost race"]), ("won races", [g for g in games if g["cls"] == "won race"]),
                      ("deaths", [g for g in games if g["cls"] == "death"])):
        cells = []
        for lv in LEVELS:
            rows = [r for g in sub for r in g["ts"][100:250] if level(r) == lv]
            kd = sum(fnum(r["kd"]) for r in rows)
            cells.append("%s: %.2f (%.1f) /%.1f" % (lv, kd / len(sub), len(rows) / float(len(sub)), 100.0 * kd / max(1, len(rows))))
        L.append("  %-10s turns 100-249  %s" % (name, "   ".join(cells)))

    section(L, "2. the same by the own towers standing (T) that turn, turns 100-249")
    for lo, hi in ((0, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 99)):
        rows = [r for g in games for r in g["ts"][100:250] if lo <= fnum(r["T"]) < hi]
        kd = sum(fnum(r["kd"]) for r in rows)
        cov = mean([fnum(r["towersCov"]) for r in rows]) if rows else float("nan")
        L.append("  T %d-%d: %.2f HP a game on %.1f turns a game (%.1f per 100 turns); towers covering her %.2f; a knight within 250 on %.1f %% of them" % (
            lo, hi - 1, kd / n, len(rows) / n, 100.0 * kd / max(1, len(rows)), cov, 100.0 * sum(1 for r in rows if fnum(r["k250"]) > 0) / max(1, len(rows))))

    section(L, "3. outings from turn 50 (fewer than two own towers cover her while two or more stand), by purpose")
    allo = [(g, o) for g in games for o in outings(g)]
    tot_kd = sum(o["kd"] for _, o in allo)
    after50 = sum(fnum(r["kd"]) for g in games for r in g["ts"][50:250])
    L.append("  %d outings, %.1f a game, %.1f turns each; HP to knights in them %.2f a game of %.2f lost from turn 50 on (%.0f %%)" % (
        len(allo), len(allo) / n, mean([o["len"] for _, o in allo]), tot_kd / n, after50 / n, 100.0 * tot_kd / max(1e-9, after50)))
    for pur in ("mine", "tower", "barracks", "top-up", "move"):
        sub = [o for _, o in allo if o["purpose"] == pur]
        if sub:
            L.append("  %-9s %5d outings (%.2f a game), %4.1f turns each, HP %.2f a game (%.2f an outing), with a knight within 250 in %4.1f %% of them" % (
                pur, len(sub), len(sub) / n, mean([o["len"] for o in sub]), sum(o["kd"] for o in sub) / n, mean([o["kd"] for o in sub]),
                100.0 * mean([1.0 if o["k250"] > 0 else 0.0 for o in sub])))
    for a, b in PHASES[1:]:
        cells = []
        for pur in ("mine", "tower", "barracks", "top-up", "move"):
            sub = [o for _, o in allo if o["purpose"] == pur and a <= o["start"] < b]
            cells.append("%s %.2f (%.2f)" % (pur, sum(o["kd"] for o in sub) / n, len(sub) / n))
        L.append("  turns %3d-%3d, HP a game (outings a game): %s" % (a, b, ", ".join(cells)))
    for name, cls in (("lost races", "lost race"), ("won races", "won race"), ("deaths", "death"), ("kills", "kill")):
        sub = [(g, o) for g, o in allo if g["cls"] == cls]
        m = float(sum(1 for g in games if g["cls"] == cls))
        L.append("  %-10s HP in outings a game %.2f: %s" % (name, sum(o["kd"] for _, o in sub) / m, ", ".join(
            "%s %.2f" % (pur, sum(o["kd"] for _, o in sub if o["purpose"] == pur) / m) for pur in ("mine", "tower", "barracks", "top-up", "move"))))

    section(L, "4. the ladder: the turn of the n-th own tower built (games that built it), and the towers standing")
    for k in range(1, 9):
        ts = []
        for g in games:
            b = [int(e["t"]) for e in g["ev"] if e["event"] == "built" and e["kind"] == "TOWER"]
            if len(b) >= k:
                ts.append(b[k - 1])
        if ts:
            L.append("  tower %d: built in %3d games, median turn %3d, quartiles %s" % (k, len(ts), med(ts), "%d / %d" % (sorted(ts)[len(ts) // 4], sorted(ts)[(3 * len(ts)) // 4])))
    mx = Counter(int(max(fnum(r["T"]) for r in g["ts"])) for g in games)
    L.append("  the most own towers standing at once, games: " + ", ".join("%d: %d" % (k, v) for k, v in sorted(mx.items())))
    b2 = []
    for g in games:
        b = [int(e["t"]) for e in g["ev"] if e["event"] == "built" and e["kind"] == "BARRACKS-K"]
        t4 = [int(e["t"]) for e in g["ev"] if e["event"] == "built" and e["kind"] == "TOWER"]
        if len(b) >= 2 and len(t4) >= 4:
            later = [t for t in t4 if t > b[1]]
            b2.append((b[1] - t4[3], (later[0] - b[1]) if later else None))
    L.append("  the second barracks comes %s turns after the fourth tower (median; %d games); the next tower %s turns after it (median; built in %d of them)" % (
        med([x[0] for x in b2]), len(b2), med([x[1] for x in b2]), sum(1 for x in b2 if x[1] is not None)))
    fwd = [fnum(e["fwd"]) for g in games for e in [x for x in g["ev"] if x["event"] == "built" and x["kind"] == "BARRACKS-K"][1:2]]
    L.append("  the second barracks' site: forward share %.2f (mean), its distance from home %.0f" % (
        mean(fwd), mean([fnum(e["homeDist"]) for g in games for e in [x for x in g["ev"] if x["event"] == "built" and x["kind"] == "BARRACKS-K"][1:2]])))

    section(L, "5. the walk for the second barracks: HP to knights from the fourth tower's build to the barracks' build and in the 10 turns after it")
    rows = []
    for g in games:
        b = [int(e["t"]) for e in g["ev"] if e["event"] == "built" and e["kind"] == "BARRACKS-K"]
        t4 = [int(e["t"]) for e in g["ev"] if e["event"] == "built" and e["kind"] == "TOWER"]
        if len(b) >= 2 and len(t4) >= 4 and b[1] > t4[3]:
            walk = sum(fnum(r["kd"]) for r in g["ts"][t4[3]:b[1] + 1])
            back = sum(fnum(r["kd"]) for r in g["ts"][b[1] + 1:b[1] + 11])
            unc = sum(1 for r in g["ts"][t4[3]:b[1] + 11] if fnum(r["towersCov"]) < 1)
            rows.append((walk, back, unc, g["cls"]))
    if rows:
        L.append("  %d games: HP on the way %.2f, in the 10 turns after %.2f; turns outside every own tower's range %.1f; by class: %s" % (
            len(rows), mean([x[0] for x in rows]), mean([x[1] for x in rows]), mean([x[2] for x in rows]),
            ", ".join("%s %.2f" % (c, mean([x[0] + x[1] for x in rows if x[3] == c])) for c in ("kill", "won race", "lost race", "death"))))

    section(L, "6. mines after turn 50: built a game, the walk's cover, and what happened to them")
    late = [(g, e) for g in games for e in g["ev"] if e["event"] == "built" and e["kind"] == "MINE" and int(e["t"]) >= 50]
    L.append("  %d late mines (%.2f a game): covered by an own tower at the build %.1f %%, home distance %.0f, forward share %.2f, site gold %.0f, maxMine %.2f, a knight within 500 at the build %.1f %%" % (
        len(late), len(late) / n, 100.0 * mean([1.0 if fnum(e["covered"]) > 0 else 0.0 for _, e in late]), mean([fnum(e["homeDist"]) for _, e in late]),
        mean([fnum(e["fwd"]) for _, e in late]), mean([fnum(e["gold"]) for _, e in late]), mean([fnum(e["maxMine"]) for _, e in late]),
        100.0 * mean([1.0 if fnum(e["k500"]) > 0 else 0.0 for _, e in late])))
    for cov in (1, 0):
        sub = [(g, e) for g, e in late if (fnum(e["covered"]) > 0) == bool(cov)]
        if not sub:
            continue
        life, creep, gold = [], 0, []
        for g, e in sub:
            lost = next((x for x in g["ev"] if x["event"] == "lost" and x["kind"] == "MINE" and x["site"] == e["site"] and int(x["t"]) > int(e["t"])), None)
            end = int(lost["t"]) if lost else g["len"]
            life.append(end - int(e["t"]))
            if lost and lost["cause"] == "creep":
                creep += 1
        L.append("  %s: %d mines, life %.1f turns (median %d), lost to creeps %.1f %%" % (
            "covered" if cov else "uncovered", len(sub), mean(life), med(life), 100.0 * creep / len(sub)))

    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
