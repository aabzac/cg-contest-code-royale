"""Three side tables of the close-races study: the HP the lost races needed to win (the ceiling of a late rule), the
very early enemy barracks and our towers at the first contact (NitMpez's rush), and the enemy towers' fire on our queen
(the races it decided and what she was doing).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/close-races/extras.py OUT.txt

Definitions: timeline.py's. Needed HP: the HP more we would have needed at the end: -margin as player 0, 1 - margin as
player 1. The enemy's first knight barracks: the turn of its BUILD (obar, the loaders'). The first contact: the first turn
with an enemy knight within 250 of our queen; fcT our towers then. The enemy towers' fire: our HP lost to towers (td); a
race it decided: lost with td >= the needed HP. Inside an enemy tower's range: eTow > 0 on our turn row.
"""
import importlib.util
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("close_races_timeline", os.path.join(HERE, "timeline.py"))
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
P, A = T.P, T.A
f = A.fnum
mean, ci = T.mean, T.ci


def need(g):
    return -g["margin"] if g["seat"] == 0 else 1 - g["margin"]


def main():
    out = sys.argv[1]
    p = P.play()
    for g in p:
        T.enrich(g)
    L = ["Side tables of the close-races study (docs/data/study-2026-11-19-after-v22/agents/close-races/extras.py): %d games." % len(p)]
    L += ["", "== 1. the HP the lost races needed to win (the ceiling of a rule that adds damage late)"]
    for name, sel in (("the play", lambda g: True), ("class neither", T.neither)):
        lost = [g for g in p if g["race_lost"] and sel(g)]
        c = Counter(int(need(g)) for g in lost)
        L.append("  %s: %d lost races; needed 1 HP %d, 2 %d, 3 %d, 4-5 %d, 6-10 %d, more %d; needed 2 or less by opponent: %s; by version: %s" % (
            name, len(lost), c[1], c[2], c[3], c[4] + c[5], sum(c[k] for k in range(6, 11)), sum(v for k, v in c.items() if k > 10),
            ", ".join("%s %d" % kv for kv in Counter(g["opp"] or "(boss)" for g in lost if need(g) <= 2).most_common(6)),
            ", ".join("%s %d of %d games" % (v, sum(1 for g in lost if need(g) <= 2 and g["ver"] == v), sum(1 for g in p if g["ver"] == v)) for v in ("v20", "v21", "v22"))))
    L += ["", "== 2. the enemy's first knight barracks and our towers at the first contact (class neither)"]
    nei = [g for g in p if T.neither(g)]
    for name, sel in (("its first knight barracks by turn 6", lambda g: g["obar"] is not None and g["obar"] <= 6),
                      ("on turns 7-15", lambda g: g["obar"] is not None and 7 <= g["obar"] <= 15), ("later or none", lambda g: g["obar"] is None or g["obar"] > 15)):
        gs = [g for g in nei if sel(g)]
        L.append("  %-36s %3d games, won %.1f %%, lost races %d (within 5 HP %d), deaths %d; our openings %s; our first tower at %.1f, the second at %.1f, our first release at %.1f; opponents %s" % (
            name, len(gs), 100 * mean(g["won"] for g in gs), sum(g["race_lost"] for g in gs), sum(1 for g in gs if g["race_lost"] and -g["margin"] <= 5), sum(g["death"] for g in gs),
            ", ".join("%s %d" % kv for kv in Counter(g["open"][:3] for g in gs).most_common(3)), mean(g["t1"] for g in gs), mean(g["t2"] for g in gs), mean(g["rel1"] for g in gs),
            ", ".join("%s %d" % kv for kv in Counter(g["opp"] or "(boss)" for g in gs).most_common(4))))
        for k, label in ((1, "one own tower or none"), (2, "two or more")):
            sub = [g for g in gs if g["fcT"] is not None and min(2, g["fcT"]) == k]
            if sub:
                lo, hi = [], []
                L.append("    the first contact with %-21s %3d games, won %5.1f %% (+- %.1f), HP to knights on turns 0-49 %.2f +- %.2f (theirs %.2f), the contact at turn %.1f, our second tower at %.1f; lost within 5 HP %d" % (
                    label + ":", len(sub), 100 * mean(g["won"] for g in sub), 100 * ci([g["won"] for g in sub])[1], ci([g["kd0_50"] for g in sub])[0], ci([g["kd0_50"] for g in sub])[1],
                    mean(g["okd0_50"] for g in sub), mean(g["fc"] for g in sub), mean(g["t2"] for g in sub), sum(1 for g in sub if g["race_lost"] and -g["margin"] <= 5)))
    L += ["", "== 3. the enemy towers' fire on our queen"]
    for name, sel in (("the play", lambda g: True), ("class neither", T.neither), ("v22's games", lambda g: g["ver"] == "v22")):
        gs = [g for g in p if sel(g)]
        tw = [g for g in gs if g["td"] > 0]
        dec = [g for g in tw if g["race_lost"] and g["td"] >= need(g)]
        L.append("  %s: %d games with HP to enemy towers, %.0f HP; lost races among them %d, decided by it %d (%s); deaths among them %d" % (
            name, len(tw), sum(g["td"] for g in tw), sum(g["race_lost"] for g in tw), len(dec), ", ".join("%d %s %+d td %d" % (g["gid"], g["opp"] or "(boss)", g["margin"], g["td"]) for g in dec),
            sum(g["death"] for g in tw)))
    acts = Counter()
    hp = 0.0
    turns = 0
    late = 0
    hold = 0
    for g in p:
        for r, q in zip(g["ts"], g["op"]):
            if f(r["eTow"]) > 0:
                turns += 1
                hp += f(r["td"])
                acts[T.cmd_kind(r) + ("" if r["cmd"] != "B" else " (touching)" if r["site"] == r["touch"] else " (walking)")] += 1
                if int(r["t"]) >= 200:
                    late += 1
                    if f(r["hp"]) > f(q["hp"]):
                        hold += 1
    L.append("  our turns inside an enemy tower's range (the play): %d, %.0f HP; from turn 200 %d, of them in LATE_HOLD's hold %d; what she did: %s" % (
        turns, hp, late, hold, ", ".join("%s %d" % kv for kv in acts.most_common(8))))
    L += ["", "== 4. the queen's late turns when the score does not win (turns 200-249, class neither races): the top-ups by the touched tower's HP"]
    nr = [g for g in nei if g["race"]]
    c = Counter()
    for g in nr:
        for t in range(200, 250):
            r = g["ts"][t]
            if g["d"][t - 1] == 0:
                continue
            c["turns"] += 1
            if r["cmd"] == "B" and r["what"] == "TOWER" and r["targetKind"] == "T" and r["site"] == r["touch"]:
                hp_t = f(r["touchHp"])
                c["top-up, the tower at 700 or more (no effect beyond 800)" if hp_t >= 700 else "top-up, the tower below 700"] += 1
            elif r["cmd"] == "B" and r["what"] == "MINE":
                c["mine (an errand or an upgrade)"] += 1
            elif r["cmd"] == "M":
                c["move"] += 1
            else:
                c["other"] += 1
    n = c.pop("turns")
    L.append("  %d turns: %s" % (n, ", ".join("%s %.1f %%" % (k, 100.0 * v / n) for k, v in c.most_common())))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
