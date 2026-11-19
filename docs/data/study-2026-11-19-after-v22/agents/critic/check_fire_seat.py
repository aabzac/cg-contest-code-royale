"""The critic's re-computation of the tower-fire and the seat-ties reports' key numbers from the study probe's rows.

Usage (from the worktree's root): python -B -I docs/data/study-2026-11-19-after-v22/agents/critic/check_fire_seat.py OUT.txt

Tower fire: td = the HP our queen loses to enemy towers on a turn (the probe's split). A race is lost by less than the
towers took when the margin plus our td would have won: player 0 with a margin >= 0 (CG ranks an equal score for player
0), player 1 with a margin >= 1. A stand turn: our queen's command is BUILD on the site she touches (she does not move)
and that site is an own tower (the probe's cmd B, site == touch, touchKind T).
Seat: player 0 is the global seat 0 (CG's first player; the queen starts top-left). Lead at turn t: the margin after
turn t-1 less the seat's need (0 as player 0, 1 as player 1).
"""
import importlib.util
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
_c = importlib.util.spec_from_file_location("critic_common", os.path.join(HERE, "common.py"))
C = importlib.util.module_from_spec(_c)
_c.loader.exec_module(C)
mean, mci, f, quart, boot = C.mean, C.mci, C.f, C.quart, C.boot


def main():
    out = sys.argv[1]
    S = C.sets()
    play = S["play"]
    L = ["The critic's check of the tower-fire and seat-ties reports (check_fire_seat.py)", ""]
    L.append("== F1. HP to enemy towers (our td)")
    tot = sum(g["td"] for g in play)
    fire = [g for g in play if g["td"] > 0]
    L.append("  %.0f HP in %d of %d games; by version: %s" % (tot, len(fire), len(play), ", ".join(
        "%s %.0f HP / %d games" % (v, sum(g["td"] for g in play if g["ver"] == v), sum(1 for g in fire if g["ver"] == v)) for v in ("v20", "v21", "v22"))))
    L.append("  fire games: won %d, deaths %d, lost races %d" % (sum(g["won"] for g in fire), sum(g["death"] for g in fire), sum(g["race_lost"] for g in fire)))
    turned = [g for g in play if g["race_lost"] and g["margin"] + g["td"] >= (1 if g["seat"] == 1 else 0)]
    L.append("  lost races the towers' HP would have won: %d: %s" % (len(turned), ", ".join(
        "%d %s seat %d margin %+d td %.0f" % (g["gid"], g["opp"] or "(boss)", g["seat"], g["margin"], g["td"]) for g in turned)))
    # stand turns
    st = [(g, r) for g in play for r in g["ts"] if r["cmd"] == "B" and r["site"] == r["touch"] and r["touchKind"] == "T"]
    std = [(g, r) for g, r in st if f(r["td"]) > 0]
    L.append("  stand turns at a touched own tower with fire: %d turns, %.0f HP, %d games" % (len(std), sum(f(r["td"]) for g, r in std), len(set(g["gid"] for g, r in std))))
    calm = [(g, r) for g, r in std if f(r["k250"]) == 0]
    L.append("    with no enemy knight within 250: %d turns, %.0f HP, %d games; the tower at 700+ HP on %d of them (%.0f HP)" % (
        len(calm), sum(f(r["td"]) for g, r in calm), len(set(g["gid"] for g, r in calm)),
        sum(1 for g, r in calm if f(r["touchHp"]) >= 700), sum(f(r["td"]) for g, r in calm if f(r["touchHp"]) >= 700)))
    for gid in (924553701,):
        g = next((x for x in play if x["gid"] == gid), None)
        if g:
            L.append("    %d: margin %+d, seat %d, td %.0f, calm stand td %.0f" % (gid, g["margin"], g["seat"], g["td"], sum(f(r["td"]) for x, r in calm if x["gid"] == gid)))
    all_td_turns = [(g, r) for g in play for r in g["ts"] if f(r["td"]) > 0]
    L.append("  all fire turns %d (%.0f HP); by our command: %s" % (len(all_td_turns), sum(f(r["td"]) for g, r in all_td_turns), dict(Counter(
        "stand-T" if (r["cmd"] == "B" and r["site"] == r["touch"] and r["touchKind"] == "T") else r["cmd"] + "-" + r["targetKind"] for g, r in all_td_turns))))
    L.append("")
    L.append("== S1. results by seat")
    for s in (0, 1):
        gs = [g for g in play if g["seat"] == s]
        nt = [g for g in gs if not g["tie"]]
        L.append("  player %d: %d games, won %.3f; without ties %d games, won %.3f; ties %d (won %d); deaths %d" % (
            s, len(gs), mean(g["won"] for g in gs), len(nt), mean(g["won"] for g in nt), sum(1 for g in gs if g["tie"]),
            sum(1 for g in gs if g["tie"] and g["won"]), sum(1 for g in gs if g["death"])))
    p0 = [g for g in play if g["seat"] == 0]
    p1 = [g for g in play if g["seat"] == 1]
    d = boot(p1, p0, lambda gs: mean(g["won"] for g in gs))
    L.append("  player 0 less player 1: %+.3f (%+.3f..%+.3f)" % d)
    d = boot([g for g in p1 if not g["tie"]], [g for g in p0 if not g["tie"]], lambda gs: mean(g["won"] for g in gs))
    L.append("  without ties: %+.3f (%+.3f..%+.3f)" % d)
    ties = [g for g in play if g["tie"]]
    pure = [g for g in ties if g["kd"] == 0 and g["okd"] == 0 and g["td"] == 0 and g["otd"] == 0]
    L.append("  ties %d: player 0 %d, player 1 %d; no HP lost by either queen: player 0 %d, player 1 %d; by opponent %s" % (
        len(ties), sum(1 for g in ties if g["seat"] == 0), sum(1 for g in ties if g["seat"] == 1), sum(1 for g in pure if g["seat"] == 0),
        sum(1 for g in pure if g["seat"] == 1), dict(Counter(g["opp"] or "(boss)" for g in ties).most_common(3))))
    L.append("  homeLeft at turn 0 against the seat: player 0 with x < 960 %d of %d; player 1 with x > 960 %d of %d" % (
        sum(1 for g in p0 if f(g["ts"][0]["qx"]) < 960), len(p0), sum(1 for g in p1 if f(g["ts"][0]["qx"]) > 960), len(p1)))
    L.append("")
    L.append("== S2. the lead at turn 200 (after turn 199) in races")
    races = [g for g in play if g["race"]]
    lead = lambda g: (f(g["ts"][199]["hpAfter"]) - f(g["op"][199]["hpAfter"])) - (1 if g["seat"] == 1 else 0)
    for v in (-1, 0):
        sub = [g for g in races if lead(g) == v]
        L.append("  lead %+d: %d races (player 0 %d, player 1 %d), won %d" % (v, len(sub), sum(1 for g in sub if g["seat"] == 0), sum(1 for g in sub if g["seat"] == 1), sum(g["won"] for g in sub)))
    lm1 = [g for g in races if lead(g) == -1 and not g["won"]]
    L.append("  lead -1 and not won: %d races; our releases on 200-249 %s; HP dealt on 200-249 %s; gold before turn 249 %s (80+ in %d)" % (
        len(lm1), mci([float(sum(int(w["barracks"]) for w in g["wv"] if w["type"] == "K" and int(w["t"]) >= 200)) for g in lm1]),
        mci([sum(f(r["kd"]) for r in g["op"][200:250]) for g in lm1]), mci([f(g["ts"][249]["gold"]) for g in lm1]),
        sum(1 for g in lm1 if f(g["ts"][249]["gold"]) >= 80)))
    C.write(out, L)


if __name__ == "__main__":
    main()
