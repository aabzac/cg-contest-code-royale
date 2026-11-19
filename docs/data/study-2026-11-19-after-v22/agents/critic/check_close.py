"""The critic's re-computation of the close-races report's key numbers from the study probe's rows.

Usage (from the worktree's root): python -B -I docs/data/study-2026-11-19-after-v22/agents/critic/check_close.py OUT.txt

Definitions: class neither = no enemy giant barracks and not a booming opponent (inventory.py's classes); a race = a
game that reaches turn 250; the margin after turn t = our HP after turn t less theirs (the probe's hpAfter of row t);
HP dealt = the opponent's kd; a release = a knight wave row weighted by barracks; its damage = the probe's 35-turn window.
"""
import importlib.util
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("critic_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
mean, mci, f, quart = C.mean, C.mci, C.f, C.quart


def margin_after(g, t):
    return f(g["ts"][t]["hpAfter"]) - f(g["op"][t]["hpAfter"])


def main():
    out = sys.argv[1]
    S = C.sets()
    play = S["play"]
    nei = [g for g in play if not g["hasgb"] and not g["boom"]]
    races = [g for g in nei if g["race"]]
    L = ["The critic's check of the close-races report (check_close.py)", ""]
    L.append("== C1. class neither: %d games, %d races, %d lost races (within 5 HP %d, within 2 %d, level as player 1 %d)" % (
        len(nei), len(races), sum(1 for g in races if not g["won"]), sum(1 for g in races if not g["won"] and g["margin"] >= -5),
        sum(1 for g in races if not g["won"] and g["margin"] >= -2), sum(1 for g in races if not g["won"] and g["margin"] == 0)))
    for t in (149, 199):
        rows = Counter()
        for g in races:
            m = margin_after(g, t)
            k = "ahead" if m > 0 else "level P0" if m == 0 and g["seat"] == 0 else "level P1" if m == 0 else "-1..-2" if m >= -2 else "-3..-5" if m >= -5 else "-6..-10" if m >= -10 else "-11-"
            rows[(k, "races")] += 1
            rows[(k, "won")] += g["won"]
        L.append("  after turn %d: %s" % (t, "; ".join("%s %d/%d" % (k, rows[(k, "won")], rows[(k, "races")]) for k in ("ahead", "level P0", "level P1", "-1..-2", "-3..-5", "-6..-10", "-11-") if rows[(k, "races")])))
        lead = [g for g in races if margin_after(g, t) >= 0]
        L.append("    margin >= 0 after %d: won %d of %d; margin > 0: won %d of %d" % (
            t, sum(g["won"] for g in lead), len(lead), sum(g["won"] for g in races if margin_after(g, t) > 0), sum(1 for g in races if margin_after(g, t) > 0)))
    same = sum(1 for g in races if margin_after(g, 249) == margin_after(g, 199))
    L.append("  margin unchanged over turns 200-249: %d of %d races" % (same, len(races)))
    # the seat-aware deficit (player 1 needs one HP more: CG ranks an equal score for player 0)
    deficit = lambda g, t: (1 if g["seat"] == 1 else 0) - margin_after(g, t)
    for t in (149, 199):
        rows = Counter()
        for g in races:
            dfc = deficit(g, t)
            k = "0" if dfc <= 0 else "1-2" if dfc <= 2 else "3-5" if dfc <= 5 else "6-10" if dfc <= 10 else "11+"
            rows[(k, "races")] += 1
            rows[(k, "won")] += g["won"]
        L.append("  seat-aware deficit after turn %d: %s" % (t, "; ".join("%s %d/%d" % (k, rows[(k, "won")], rows[(k, "races")]) for k in ("0", "1-2", "3-5", "6-10", "11+"))))
    lost_sa = [g for g in races if not g["won"] and 1 <= deficit(g, 199) <= 2]
    L.append("  lost races at a seat-aware deficit of 1-2 after 199: %d, of them level as player 1 after 199: %d; HP dealt on 200-249 %s (games with any: %d); our releases 200-249 %s; NitMpez %d" % (
        len(lost_sa), sum(1 for g in lost_sa if margin_after(g, 199) == 0), mci([sum(f(r["kd"]) for r in g["op"][200:250]) for g in lost_sa]),
        sum(1 for g in lost_sa if sum(f(r["kd"]) for r in g["op"][200:250]) > 0),
        mci([float(sum(int(w["barracks"]) for w in g["wv"] if w["type"] == "K" and 200 <= int(w["t"]) < 250)) for g in lost_sa]),
        sum(1 for g in lost_sa if g["opp"] == "NitMpez")))
    lost12 = [g for g in races if not g["won"] and -2 <= margin_after(g, 199) <= -1]
    L.append("")
    L.append("== C2. races lost behind 1-2 HP (raw margin) after turn 199: %d" % len(lost12))
    L.append("  our releases on 200-249 %s; HP dealt on 200-249 (their kd) %s; HP taken (our kd) %s; our gold before turn 200 %s" % (
        mci([float(sum(int(w["barracks"]) for w in g["wv"] if w["type"] == "K" and 200 <= int(w["t"]) < 250)) for g in lost12]),
        mci([sum(f(r["kd"]) for r in g["op"][200:250]) for g in lost12]), mci([sum(f(r["kd"]) for r in g["ts"][200:250]) for g in lost12]),
        mci([f(g["ts"][200]["gold"]) for g in lost12])))
    L.append("  their towers at 200 %s; HP dealt after 199 in any of them: %d games" % (
        mci([f(g["op"][200]["T"]) for g in lost12]), sum(1 for g in lost12 if sum(f(r["kd"]) for r in g["op"][200:250]) > 0)))
    L.append("  the same rows for the play's all races lost behind 1-2 after 199: %d races, dealt %s" % (
        sum(1 for g in play if g["race"] and not g["won"] and -2 <= margin_after(g, 199) <= -1),
        mci([sum(f(r["kd"]) for r in g["op"][200:250]) for g in play if g["race"] and not g["won"] and -2 <= margin_after(g, 199) <= -1])))
    L.append("")
    L.append("== C3. our knight releases from turn 150, class neither, by enemy towers at the release and distance to the enemy queen: damage a release (probe window)")
    for lo, hi, lab in ((4, 5, "4-5"), (6, 99, "6+")):
        cells = []
        for a, b in ((0, 700), (700, 900), (900, 1200), (1200, 9999)):
            xs = [f(w["damage"]) for g in nei for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 150 and lo <= int(w["enemyTowers"]) <= hi and a <= int(w["dist"]) < b]
            cells.append("%d-%d %s" % (a, b, mci(xs)))
        L.append("  towers %-3s: %s" % (lab, "; ".join(cells)))
    L.append("")
    L.append("== C4. the opponents' knight releases against our 5+ towers on turns 150-249 by barracks released together (damage a release; a knight)")
    for lab, gs in (("the play", play), ("class neither", nei)):
        for nb in (1, 2, 3):
            xs = []
            for g in gs:
                for w in g["op"] and [] or []:
                    pass
            xs = [f(w["damage"]) for g in gs for w in owaves(g) if w["type"] == "K" and 150 <= int(w["t"]) < 250 and int(w["enemyTowers"]) >= 5 and int(w["barracks"]) == nb]
            if xs:
                L.append("  %-14s barracks %d: a release %s; a knight %.3f" % (lab, nb, mci(xs), mean(xs) / (4.0 * nb)))
    ours = Counter(int(w["barracks"]) for g in play for w in g["wv"] if w["type"] == "K")
    L.append("  our knight wave rows by barracks together (the play): %s" % dict(ours))
    L.append("")
    L.append("== C5. class neither, an enemy knight barracks built by turn 6 (obar <= 6): our towers at the first contact")
    early = [g for g in nei if g["obar"] is not None and g["obar"] <= 6]
    L.append("  %d games (NitMpez %d); first contact known %d" % (len(early), sum(1 for g in early if g["opp"] == "NitMpez"), sum(1 for g in early if g["fcT"] is not None)))
    for lab, fn in (("0-1 towers", lambda g: g["fcT"] is not None and g["fcT"] <= 1), ("2+ towers", lambda g: g["fcT"] is not None and g["fcT"] >= 2)):
        sub = [g for g in early if fn(g)]
        L.append("  %-10s %2d games: won %s; HP to knights 0-49 %s; contact turn %.1f; NitMpez %d" % (
            lab, len(sub), mci([g["won"] for g in sub]), mci([g["kdp"][0] + g["kdp"][1] for g in sub]), mean(g["fc"] for g in sub), sum(1 for g in sub if g["opp"] == "NitMpez")))
    nit = [g for g in early if g["opp"] == "NitMpez"]
    for lab, fn in (("0-1 towers", lambda g: g["fcT"] is not None and g["fcT"] <= 1), ("2+ towers", lambda g: g["fcT"] is not None and g["fcT"] >= 2)):
        sub = [g for g in nit if fn(g)]
        L.append("  NitMpez only %-10s %2d games: won %s" % (lab, len(sub), mci([g["won"] for g in sub])))
    C.write(out, L)


_OW = {}


def owaves(g):
    """The opponent's wave rows of a game (us=0), read once per probe."""
    import csv
    probe = C.A.VERSIONS[g["ver"]]["probe"]
    if probe not in _OW:
        d = {}
        with open(os.path.join(probe, "waves.csv"), newline="", encoding="utf-8") as h:
            for r in csv.DictReader(h):
                if r["us"] == "0":
                    d.setdefault(int(r["gid"]), []).append(r)
        _OW[probe] = d
    return _OW[probe].get(g["gid"], [])


if __name__ == "__main__":
    main()
