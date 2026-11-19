"""Question 1: v22's games with an enemy giant barracks one by one, and the phases around the first giant beside the
play's games with one (where did the archers help, where did they hurt).

Usage (from the worktree's root): python -B -I docs/data/study-2026-11-19-after-v22/agents/archers/games.py OUT.txt

Units: tracks.py. Marks of a v22 game (several can hold):
  held     the first giant took no own tower and our archers dealt half its HP or more;
  late     our first archers started more than 5 turns after the first giant's training (or never);
  drawn    a release of ours whose archers never hit a giant (they hit knights);
  fast     the opponent trained its second giant less than 45 turns after its first (the play's lower quartile is 41,
           its median 60);
  idle     a giant barracks that trained no giant (the hold's 40 turns, then nothing).
The reference for a set of v22's games: the play's games with a giant barracks against the same opponents, each
opponent weighted by its v22 games (opponents the play never met with a giant barracks are left out of both sides).
Phases from the first giant's training s: before it (from the giant barracks), s..s+29, s+30..s+59, s+60 on.
"""
import importlib.util
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("archers_tracks", os.path.join(HERE, "tracks.py"))
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
A = T.P.AR.A


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / float(len(xs)) if xs else float("nan")


def q(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return "-"
    return "%g / %g / %g" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])


def marks(g, s):
    m = []
    gi = s["giants"]
    if gi and "born" in gi[0] and not gi[0]["taken"] and gi[0]["dmg_archer"] >= 100:
        m.append("held")
    if g["grel"] and (not g["arel"] or g["arel"][0] - g["grel"][0] > 5):
        m.append("late")
    left = list(s["archers"])
    for t in g["arel"]:
        pair = [a for a in left if abs(a["born"] - (t + 8)) <= 1][:2]
        for a in pair:
            left.remove(a)
        if pair and all(a["first_G"] is None for a in pair):
            m.append("drawn")
            break
    if len(g["grel"]) >= 2 and g["grel"][1] - g["grel"][0] < 45:
        m.append("fast")
    if g["hasgb"] and not g["grel"]:
        m.append("idle")
    return m


def result(g):
    return "won" if g["won"] else "death" if g["death"] else "race"


def phase_sum(rows, a, b, key):
    return sum(A.fnum(r[key]) for r in rows[a:b])


def phases(g):
    """Per phase around the first giant's training: our HP to knights, theirs, our knight releases, theirs, our towers at the phase's start, their income there."""
    if not g["grel"]:
        return None
    s = g["grel"][0]
    gb = g["gbar"] if g["gbar"] is not None else s
    ts, op = g["ts"], g["op"]
    n = len(ts)
    bounds = [(gb, s), (s, s + 30), (s + 30, s + 60), (s + 60, 250)]
    out = []
    for a, b in bounds:
        if a >= n:
            out.append(None)
            continue
        b = min(b, n)
        rel = sum(int(w["barracks"]) for w in g["wv"] if w["type"] == "K" and a <= int(w["t"]) < b)
        orel = None
        out.append({"kd": phase_sum(ts, a, b, "kd"), "okd": phase_sum(op, a, b, "kd") if op else None, "rel": float(rel),
                    "T": A.fnum(ts[a]["T"]), "oinc": A.fnum(op[a]["income"]) if a < len(op) else None, "turns": b - a,
                    "alive": 1.0})
    return out


def main():
    out = sys.argv[1]
    v20, v21, v22, v22gb, playgb, play = T.sets()
    S = T.summaries(v22gb + playgb)
    L = ["Question 1: v22's games with an enemy giant barracks one by one (docs/data/study-2026-11-19-after-v22/agents/archers/games.py).", ""]
    L.append("== 1. the games (gid, upload, opponent, rating; result, turns; the giant barracks; the giants' trainings; our archer releases; per giant: "
             "life/towers taken/archers' HP; our knight releases; their income at 100; marks)")
    for g in sorted(v22gb, key=lambda g: (g["opp"] or "", g["gid"])):
        s = S[g["gid"]]
        gi = " ".join("%s/%d/%d" % (x.get("life", "-"), len(x.get("taken", [])), x.get("dmg_archer", 0)) for x in s["giants"])
        L.append("  %d u%d %-18s %5.2f %-5s %3d | gb %-3s G %-16s A %-16s | %-26s | K %2d | inc %4.1f | %s" % (
            g["gid"], g["upload"], (g["opp"] or "(boss)")[:18], g["rating"] or 0, result(g), g["turns"], g["gbar"] if g["gbar"] is not None else "-",
            ",".join(str(t) for t in g["grel"]) or "-", ",".join(str(t) for t in g["arel"]) or "-", gi or "-", int(g["rel"]),
            g["oinc100"] if g["oinc100"] is not None else float("nan"), " ".join(marks(g, s))))
    L.append("")
    # the classes
    L.append("== 2. v22's giant-barracks games by mark, beside the play's games with a giant barracks against the same opponents (at v22's mix)")
    by_opp = defaultdict(list)
    for g in playgb:
        by_opp[g["opp"]].append(g)

    def ref(gs, f):
        num = den = 0.0
        for g in gs:
            pa = by_opp.get(g["opp"])
            if not pa:
                continue
            num += mean(f(x) for x in pa)
            den += 1
        return num / den if den else float("nan"), int(den)

    measures = (("won", lambda g: g["won"]), ("deaths", lambda g: g["death"]), ("towers lost to giants", lambda g: g["ntl"]),
                ("giants trained", lambda g: g["ngi"]), ("our knight releases", lambda g: g["rel"]), ("their income at 100", lambda g: g["oinc100"]))
    groups = [("all", lambda g, m: True)] + [(k, (lambda k: lambda g, m: k in m)(k)) for k in ("held", "late", "drawn", "fast", "idle")] + [
        ("held and not fast", lambda g, m: "held" in m and "fast" not in m), ("held and fast", lambda g, m: "held" in m and "fast" in m),
        ("late or drawn", lambda g, m: "late" in m or "drawn" in m)]
    for label, f in groups:
        sub = [g for g in v22gb if f(g, marks(g, S[g["gid"]]))]
        if not sub:
            continue
        cells = []
        for name, fn in measures:
            r, n = ref(sub, fn)
            cells.append("%s %.2f (ref %.2f)" % (name, mean(fn(g) for g in sub), r))
        L.append("  %-18s %2d games (%d with a reference): %s" % (label, len(sub), ref(sub, measures[0][1])[1], "; ".join(cells)))
    L.append("")
    L.append("== 2b. on time against late (v22's first archers within 5 turns of the first giant's training s, or later or never), and by the "
             "lead (the turns from the sighting of the giant barracks to the first giant's training), each beside the play's games with a giant "
             "barracks against the same opponents; v22 less the reference with a bootstrap (v22's games of the class resampled, and each "
             "opponent's play games resampled; 2000 resamples, random.Random(1))")
    import random
    rnd = random.Random(1)

    def lead(g):
        return g["grel"][0] - g["gbar"] - 1 if g["grel"] and g["gbar"] is not None else None

    def first_taken(g):
        x = S[g["gid"]]["giants"]
        return float(len(x[0].get("taken", []))) if x else None

    def later_taken(g):
        x = S[g["gid"]]["giants"]
        return float(sum(len(y.get("taken", [])) for y in x[1:])) if x else None
    measures = measures + (("the first giant's towers", first_taken), ("the later giants' towers", later_taken))
    for label, f in (("on time", lambda g: g["grel"] and g["arel"] and g["arel"][0] - g["grel"][0] <= 5),
                     ("late", lambda g: g["grel"] and not (g["arel"] and g["arel"][0] - g["grel"][0] <= 5)),
                     ("lead <= 5", lambda g: lead(g) is not None and lead(g) <= 5),
                     ("lead 6-10", lambda g: lead(g) is not None and 6 <= lead(g) <= 10),
                     ("lead >= 11", lambda g: lead(g) is not None and lead(g) >= 11)):
        sub = [g for g in v22gb if f(g) and by_opp.get(g["opp"])]
        for name, fn in measures:
            def pairs(vs, refs):
                out = []
                for g in vs:
                    a = fn(g)
                    b = mean(fn(x) for x in refs[g["opp"]])
                    if a is not None and not math.isnan(b):
                        out.append((a, b))
                return out

            def diff(vs, refs):
                p = pairs(vs, refs)
                return mean(a for a, b in p) - mean(b for a, b in p)
            p0 = pairs(sub, by_opp)
            d0 = diff(sub, by_opp)
            ds = []
            for _ in range(2000):
                vs = [sub[rnd.randrange(len(sub))] for _ in sub]
                refs = {o: [p[rnd.randrange(len(p))] for _ in p] for o, p in by_opp.items() if o in set(g["opp"] for g in vs)}
                ds.append(diff(vs, refs))
            ds.sort()
            L.append("  %-10s %2d games: %-26s v22 %.2f, reference %.2f, difference %+.2f (%+.2f..%+.2f) on %d games" % (
                label, len(sub), name, mean(a for a, b in p0), mean(b for a, b in p0), d0, ds[50], ds[1949], len(p0)))
        opps = defaultdict(lambda: [0, 0.0])
        for g in sub:
            opps[g["opp"]][0] += 1
            opps[g["opp"]][1] += g["won"]
        L.append("  %-8s by opponent (games, won | the play's rate): %s" % (label, ", ".join(
            "%s %d, %d | %.2f" % (o, n, w, mean(x["won"] for x in by_opp[o])) for o, (n, w) in sorted(opps.items(), key=lambda kv: -kv[1][0]))))
        leads = [g["grel"][0] - (g["gbar"] + 1) for g in sub if g["gbar"] is not None]
        L.append("  %-8s the turns from the sighting of the giant barracks to the first giant's training: %s" % (label, q(leads)))
        L.append("  %-8s our archer barracks built %s turns after the first giant's training (games with one: %d); our gold at that training %s; "
                 "at the sighting %s; our income there %.2f; own towers there %.2f" % (
                     label, q((g["abar"] - g["grel"][0]) if g["abar"] is not None else None for g in sub), sum(1 for g in sub if g["abar"] is not None),
                     q(A.fnum(g["ts"][g["grel"][0]]["gold"]) for g in sub if g["grel"][0] < len(g["ts"])),
                     q(A.fnum(g["ts"][g["gbar"] + 1]["gold"]) for g in sub if g["gbar"] is not None and g["gbar"] + 1 < len(g["ts"])),
                     mean(A.fnum(g["ts"][g["grel"][0]]["income"]) for g in sub if g["grel"][0] < len(g["ts"])),
                     mean(A.fnum(g["ts"][g["grel"][0]]["T"]) for g in sub if g["grel"][0] < len(g["ts"]))))
    L.append("")
    L.append("== 3. the phases around the first giant's training s (games with a giant trained): our HP to knights; their HP to our knights; "
             "our knight releases; own towers at the phase's start; their income there (mean over the games that reach the phase)")
    names = ("from the giant barracks to s", "s .. s+29", "s+30 .. s+59", "s+60 on")
    for name, gs in (("the play", [g for g in playgb if g["grel"]]), ("v22", [g for g in v22gb if g["grel"]])):
        ph = [phases(g) for g in gs]
        for i, label in enumerate(names):
            xs = [p[i] for p in ph if p and p[i]]
            L.append("  %-8s %-30s %3d games: ours %5.2f, theirs %5.2f, our releases %.2f, own towers %.2f, their income %.2f, turns %.1f" % (
                name, label, len(xs), mean(x["kd"] for x in xs), mean(x["okd"] for x in xs), mean(x["rel"] for x in xs), mean(x["T"] for x in xs),
                mean(x["oinc"] for x in xs), mean(x["turns"] for x in xs)))
    L.append("")
    L.append("== 4. the 30 turns from the first giant's training s (s .. s+29) by our knight releases there: the opponent's income at s and at s+30, "
             "its mines, its mines lost to our creeps there, the turns its queen builds a mine there, the turns one of our knights is within 500 of it")
    import csv
    probes = {"v20": "replays/study/gold-v20-2026-11-17/probe-v20", "v21": "replays/study/gold-v21-2026-11-18/probe-v21",
              "v22": "replays/study/gold-v22-2026-11-19/probe-v22"}
    oev = defaultdict(list)
    for v, d in probes.items():
        with open(os.path.join(d, "events.csv"), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["us"] == "0":
                    oev[int(r["gid"])].append(r)
    for name, gs in (("the play", [g for g in playgb if g["grel"]]), ("v22", [g for g in v22gb if g["grel"]])):
        rows = []
        for g in gs:
            s0 = g["grel"][0]
            op = g["op"]
            if s0 + 30 >= len(op):
                continue
            rel = sum(int(w["barracks"]) for w in g["wv"] if w["type"] == "K" and s0 <= int(w["t"]) < s0 + 30)
            lost = sum(1 for e in oev.get(g["gid"], []) if e["event"] == "lost" and e["kind"] == "MINE" and e["cause"] == "creep" and s0 <= int(e["t"]) < s0 + 30)
            bm = sum(1 for r in op[s0:s0 + 30] if r["cmd"] == "B" and r["what"] == "MINE")
            thr = sum(1 for r in op[s0:s0 + 30] if A.fnum(r["k500"]) > 0)
            rows.append((rel, A.fnum(op[s0]["income"]), A.fnum(op[s0 + 30]["income"]), A.fnum(op[s0]["M"]), A.fnum(op[s0 + 30]["M"]), lost, bm, thr))
        for lo, hi, lab in ((0, 99, "all"), (0, 0, "0"), (1, 1, "1"), (2, 99, "2 or more")):
            sub = [r for r in rows if lo <= r[0] <= hi]
            if not sub:
                continue
            L.append("  %-8s our releases %-9s %3d games: their income %.2f -> %.2f (%+.2f), mines %.2f -> %.2f, mines lost to our creeps %.2f, "
                     "their BUILD MINE turns %.1f, our knight within 500 of their queen on %.1f turns" % (
                         name, lab, len(sub), mean(r[1] for r in sub), mean(r[2] for r in sub), mean(r[2] - r[1] for r in sub), mean(r[3] for r in sub),
                         mean(r[4] for r in sub), mean(r[5] for r in sub), mean(r[6] for r in sub), mean(r[7] for r in sub)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
