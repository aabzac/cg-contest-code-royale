"""(2) v17's opening timeline against the opponents' first releases; (3) the state at the first contact, classes with their
HP cost by turn 50 and win rate at equal rating. Usage: python -B -I a2.py"""
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SCALE, boot, load, logit, mean, med, q, se, show

sys.stdout.reconfigure(encoding="utf-8")
G = load("v17")
N = len(G)


def line(label, xs, n=None):
    xs = [x for x in xs if x is not None]
    n = n or N
    print("  %-46s n %3d (%.0f%%) mean %6.1f  q10 %5.0f q25 %5.0f median %5.0f q75 %5.0f q90 %5.0f" % (label, len(xs), 100.0 * len(xs) / n, mean(xs), q(xs, 10), q(xs, 25), med(xs), q(xs, 75), q(xs, 90)))


print("== (2) timeline, v17, %d games ==" % N)
print(" openings (first 5 builds; M mine, B barracks, T tower):", Counter(g["open5"] for g in G).most_common(8))
print(" opponents' openings (first 3):", Counter(g["them"]["open3"] for g in G).most_common(10))
for k, lab in (("mine1", "first mine"), ("mine2", "second mine"), ("mine3", "third mine"), ("bk1", "knight barracks"), ("rel1", "our first knight release"), ("tw1", "first tower built"), ("tw1_700", "first tower known at >=700 HP"), ("tw2", "second tower built"), ("tw3", "third tower built"), ("tw4", "fourth tower built"),
               ("eBk1", "ENEMY knight barracks built"), ("eRel1", "ENEMY first knight release"), ("eRel1Dist", "  its distance to our queen"), ("eRel2", "ENEMY second knight release"), ("eRel3", "ENEMY third knight release"),
               ("v800", "first enemy knight within 800"), ("v500", "first enemy knight within 500"), ("c1", "first contact (knight within 250)")):
    line(lab, [g[k] for g in G])
print("  second tower built by turn 50: %d games; third by 50: %d; first tower at 700 by 50: %d" % (sum(1 for g in G if g["tw2"] is not None and g["tw2"] < 50), sum(1 for g in G if g["tw3"] is not None and g["tw3"] < 50), sum(1 for g in G if g["tw1_700"] is not None and g["tw1_700"] < 50)))
for tt in (15, 20, 25, 30, 35, 40, 50):
    xs = [g["T@%d" % tt] for g in G if g["T@%d" % tt] is not None]
    c = Counter(min(x, 4) for x in xs)
    print("  towers standing at turn %d: mean %.2f; 0:%d 1:%d 2:%d 3:%d 4+:%d ; tower HP sum %.0f; mines %.2f income %.2f" % (tt, mean(xs), c[0], c[1], c[2], c[3], c[4], mean([g["thp@%d" % tt] for g in G]), mean([g["M@%d" % tt] for g in G]), mean([g["inc@%d" % tt] for g in G])))
print("  gaps: contact - tower1 %.1f (median %.0f); contact - tower2 %.1f (median %.0f); contact - enemy release %.1f (median %.0f); tower1 - enemy release %.1f" % (
    mean([g["c1"] - g["tw1"] for g in G if g["c1"] is not None and g["tw1"] is not None]), med([g["c1"] - g["tw1"] for g in G if g["c1"] is not None and g["tw1"] is not None]),
    mean([g["c1"] - g["tw2"] for g in G if g["c1"] is not None and g["tw2"] is not None]), med([g["c1"] - g["tw2"] for g in G if g["c1"] is not None and g["tw2"] is not None]),
    mean([g["c1"] - g["eRel1"] for g in G if g["c1"] is not None and g["eRel1"] is not None]), med([g["c1"] - g["eRel1"] for g in G if g["c1"] is not None and g["eRel1"] is not None]),
    mean([g["tw1"] - g["eRel1"] for g in G if g["tw1"] is not None and g["eRel1"] is not None])))
# knights before turn 50
c = Counter(g["eRelN50"] for g in G)
print("  enemy knight releases before turn 50: " + ", ".join("%d: %d games (%.0f%%)" % (k, c[k], 100.0 * c[k] / N) for k in sorted(c)))
c = Counter(min(g["eKn50"], 20) for g in G)
print("  enemy knights released before turn 50: " + ", ".join("%d%s: %d" % (k, "+" if k == 20 else "", c[k]) for k in sorted(c)), "; mean %.1f" % mean([g["eKn50"] for g in G]))
c = Counter(min(g["eKn35"], 12) for g in G)
print("  enemy knights released before turn 35: " + ", ".join("%d: %d" % (k, c[k]) for k in sorted(c)))
print("  share with 4 knights exactly before t50: %.0f%%; 8+: %.0f%%; 12+: %.0f%%; none: %.0f%%" % (100.0 * sum(1 for g in G if g["eKn50"] == 4) / N, 100.0 * sum(1 for g in G if g["eKn50"] >= 8) / N, 100.0 * sum(1 for g in G if g["eKn50"] >= 12) / N, 100.0 * sum(1 for g in G if g["eKn50"] == 0) / N))
print("  gap between the enemy's 1st and 2nd release: mean %.1f median %.0f q25 %.0f q75 %.0f; share with the 2nd release within 12 turns of the 1st: %.0f%%" % (
    mean([g["eRel2"] - g["eRel1"] for g in G if g["eRel2"] is not None]), med([g["eRel2"] - g["eRel1"] for g in G if g["eRel2"] is not None]),
    q([g["eRel2"] - g["eRel1"] for g in G if g["eRel2"] is not None], 25), q([g["eRel2"] - g["eRel1"] for g in G if g["eRel2"] is not None], 75),
    100.0 * sum(1 for g in G if g["eRel2"] is not None and g["eRel2"] - g["eRel1"] <= 12) / N))
print("  enemy's first release has 2 barracks (8 knights at once): %d games" % sum(1 for g in G if g["eRel1Barr"] is not None and g["eRel1Barr"] >= 2))

# HP by kd vs knights before 50
print("\n  HP on turns 0-49 by enemy knights released before turn 50:")
for lo, hi in ((0, 1), (4, 5), (8, 9), (12, 13), (16, 99)):
    s = [g for g in G if lo <= g["eKn50"] < hi]
    if s:
        l, h = boot([g["kd0_49"] for g in s])
        print("    %2d%s knights: %3d games  kd0_49 %.1f (%.1f..%.1f)  kd25_49 %.1f  won %.0f%%  rating %.2f  1st release turn %.1f dist %.0f" % (lo, "+" if hi == 99 else " ", len(s), mean([g["kd0_49"] for g in s]), l, h, mean([g["kd25"] for g in s]), 100 * mean([g["won"] for g in s]), mean([g["rating"] for g in s]), mean([g["eRel1"] for g in s]), mean([g["eRel1Dist"] for g in s])))

print("\n== (3) the state at the first contact (knight within 250) ==")
C = [g for g in G if g["c1"] is not None and g["c1"] < 50]
print("  games with a first contact before turn 50: %d of %d; no contact before 50: %d (their kd0_49 %.1f, won %.0f%%)" % (len(C), N, N - len(C), mean([g["kd0_49"] for g in G if g not in C]), 100 * mean([g["won"] for g in G if g not in C])))
line("towers standing at contact", [g["c1_T"] for g in C], len(C))
line("towers covering her at contact", [g["c1_towersCov"] for g in C], len(C))
line("tower HP sum at contact", [g["c1_thpSum"] for g in C], len(C))
line("first tower HP at contact (T==1 games)", [g["c1_thpSum"] for g in C if g["c1_T"] == 1], len(C))
line("nearest tower's HP at contact", [g["c1_nearTHp"] for g in C if g["c1_T"] >= 1], len(C))
line("queen's distance to nearest own tower", [g["c1_nearT"] for g in C if g["c1_T"] >= 1], len(C))
line("knights within 500 at contact", [g["c1_k500"] for g in C], len(C))
line("income at contact", [g["c1_income"] for g in C], len(C))
line("gold at contact", [g["c1_gold"] for g in C], len(C))
line("top-ups before contact", [g["topups_c1"] for g in C], len(C))
print("  what she does on the contact turn:", Counter(g["c1_cls"] for g in C).most_common())
print("  what she does when a knight is first within 500:", Counter(g["v500_cls"] for g in G if g["v500"] is not None and g["v500"] < 50).most_common())
print("  what she does when a knight is first within 800:", Counter(g["v800_cls"] for g in G if g["v800"] is not None and g["v800"] < 50).most_common())
print("  what she does on the enemy's release turn:", Counter(g["er_cls"] for g in G if g["eRel1"] is not None and g["eRel1"] < 50).most_common())

H = [g for g in G if not g["removed"]]
rmean = mean([g["rating"] for g in H])


def adj(groups, label):
    """groups: list of (name, predicate). Table: n, kd0_49, win %, and the logit dummy at equal opponent rating against the first group."""
    print("\n  -- %s --" % label)
    rows = [(n, [g for g in H if f(g)]) for n, f in groups]
    used = [g for _, s in rows for g in s]
    y = np.array([g["won"] for g in used], float)
    cols = [np.ones(len(used)), np.array([g["rating"] - rmean for g in used])]
    for n, s in rows[1:]:
        ids = set(id(g) for g in s)
        cols.append(np.array([1.0 if id(g) in ids else 0.0 for g in used]))
    try:
        b, sd, ll = logit(np.column_stack(cols), y)
    except Exception as e:
        b, sd = None, None
    for i, (n, s) in enumerate(rows):
        if not s:
            print("    %-44s   0" % n)
            continue
        kl, kh = boot([g["kd0_49"] for g in s]) if len(s) > 3 else (float("nan"), float("nan"))
        extra = "(reference)" if i == 0 else ("logit vs ref at equal rating %+.2f SE %.2f (z %+.1f) = %+.2f rating pts" % (b[1 + i], sd[1 + i], b[1 + i] / sd[1 + i], b[1 + i] * SCALE) if b is not None else "")
        print("    %-44s %3d (%2.0f%%) kd0_49 %5.1f (%4.1f..%4.1f) kd25_49 %5.1f ep1 %4.1f | won %3.0f%% deaths %2d lostRaces %2d | rating %.2f startHp %.0f c1 %.0f eRel1 %.1f eDist %.0f | %s" % (
            n, len(s), 100.0 * len(s) / len(H), mean([g["kd0_49"] for g in s]), kl, kh, mean([g["kd25"] for g in s]), mean([g["eps"][0]["hp"] if g["eps"] else 0 for g in s]), 100 * mean([g["won"] for g in s]),
            sum(g["died"] for g in s), sum(1 for g in s if not g["won"] and not g["died"]), mean([g["rating"] for g in s]), mean([g["startHp"] for g in s]), med([g["c1"] for g in s]), mean([g["eRel1"] for g in s]), mean([g["eRel1Dist"] for g in s]), extra))


has = lambda g: g["c1"] is not None and g["c1"] < 50
adj([("two towers at contact", lambda g: has(g) and g["c1_T"] == 2), ("no tower", lambda g: has(g) and g["c1_T"] == 0), ("one tower", lambda g: has(g) and g["c1_T"] == 1), ("three or more", lambda g: has(g) and g["c1_T"] >= 3), ("no contact before 50", lambda g: not has(g))], "own towers standing at the first contact")
adj([("2nd tower 3+ turns before contact", lambda g: has(g) and g["tw2"] is not None and g["tw2"] <= g["c1"] - 3), ("within 2 turns either way", lambda g: has(g) and g["tw2"] is not None and abs(g["tw2"] - g["c1"]) <= 2),
     ("3+ turns after contact", lambda g: has(g) and g["tw2"] is not None and g["tw2"] >= g["c1"] + 3), ("no 2nd tower", lambda g: has(g) and g["tw2"] is None)], "the second tower against the first contact")
adj([("kiting (MOVE)", lambda g: has(g) and g["c1_cls"] == "kite"), ("standing: top-up of the tower she touches", lambda g: has(g) and g["c1_cls"] == "stand-topup"), ("standing: build on the site she touches", lambda g: has(g) and g["c1_cls"] == "stand-build"),
     ("walking to a tower site", lambda g: has(g) and g["c1_cls"] == "walk-tower"), ("walking to a mine/barracks site", lambda g: has(g) and g["c1_cls"] in ("walk-mine", "walk-barracks"))], "what she does on the first contact turn")
adj([("one tower, its HP >= 600", lambda g: has(g) and g["c1_T"] == 1 and g["c1_thpSum"] >= 600), ("one tower, 400-599", lambda g: has(g) and g["c1_T"] == 1 and 400 <= g["c1_thpSum"] < 600), ("one tower, < 400", lambda g: has(g) and g["c1_T"] == 1 and g["c1_thpSum"] < 400)], "one tower at contact: its HP")
adj([("two towers, HP sum >= 1100", lambda g: has(g) and g["c1_T"] == 2 and g["c1_thpSum"] >= 1100), ("two towers, 800-1099", lambda g: has(g) and g["c1_T"] == 2 and 800 <= g["c1_thpSum"] < 1100), ("two towers, < 800", lambda g: has(g) and g["c1_T"] == 2 and g["c1_thpSum"] < 800)], "two towers at contact: HP sum")
adj([("covered by 2+ own towers at contact", lambda g: has(g) and g["c1_towersCov"] >= 2), ("covered by 1", lambda g: has(g) and g["c1_towersCov"] == 1), ("covered by none", lambda g: has(g) and g["c1_towersCov"] == 0)], "own towers covering her at the first contact")
adj([("nearest tower within 130", lambda g: has(g) and g["c1_T"] >= 1 and g["c1_nearT"] <= 130), ("130-250", lambda g: has(g) and g["c1_T"] >= 1 and 130 < g["c1_nearT"] <= 250), ("250-400", lambda g: has(g) and g["c1_T"] >= 1 and 250 < g["c1_nearT"] <= 400), ("> 400", lambda g: has(g) and g["c1_T"] >= 1 and g["c1_nearT"] > 400)], "queen's distance to her nearest tower at the first contact")
adj([("contact turn >= 30", lambda g: has(g) and g["c1"] >= 30), ("25-29", lambda g: has(g) and 25 <= g["c1"] < 30), ("20-24", lambda g: has(g) and 20 <= g["c1"] < 25), ("< 20", lambda g: has(g) and g["c1"] < 20)], "the first contact's turn")
adj([("4 knights or fewer within 500 at contact", lambda g: has(g) and g["c1_k500"] <= 4), ("5-8", lambda g: has(g) and 5 <= g["c1_k500"] <= 8), ("9+", lambda g: has(g) and g["c1_k500"] >= 9)], "knights within 500 at contact")
# cross: towers x class
print("\n  -- towers at contact x class: games, kd0_49, won --")
for T in (1, 2, 3):
    for c in ("kite", "stand-topup", "stand-build", "walk-tower", "walk-mine"):
        s = [g for g in H if has(g) and (g["c1_T"] == T if T < 3 else g["c1_T"] >= 3) and g["c1_cls"] == c]
        if len(s) >= 3:
            print("    T=%d%s %-12s %3d games kd0_49 %5.1f (SE %.1f) won %3.0f%% c1 %.0f rating %.2f nearT %.0f thp %.0f" % (T, "+" if T == 3 else " ", c, len(s), mean([g["kd0_49"] for g in s]), se([g["kd0_49"] for g in s]), 100 * mean([g["won"] for g in s]), med([g["c1"] for g in s]), mean([g["rating"] for g in s]), mean([g["c1_nearT"] for g in s]), mean([g["c1_thpSum"] for g in s])))
# what the turns between tower 1 and contact go to
tot = Counter()
n = 0
for g in C:
    if g["preTurns"]:
        tot.update(g["pre"])
        n += 1
print("\n  turns between the first tower and the first contact (%d games, %.1f turns a game): %s" % (n, sum(tot.values()) / n, ", ".join("%s %.2f" % (k, v / n) for k, v in tot.most_common())))
for T in (1, 2):
    tot = Counter(); n = 0
    for g in C:
        if g["preTurns"] and g["c1_T"] == T:
            tot.update(g["pre"]); n += 1
    print("    with %d tower(s) at contact (%d games, %.1f turns): %s ; top-ups before contact %.1f ; tower1 at turn %.1f, contact %.1f, enemy release %.1f dist %.0f" % (T, n, sum(tot.values()) / max(1, n), ", ".join("%s %.2f" % (k, v / n) for k, v in tot.most_common()),
          mean([g["topups_c1"] for g in C if g["c1_T"] == T]), mean([g["tw1"] for g in C if g["c1_T"] == T]), mean([g["c1"] for g in C if g["c1_T"] == T]), mean([g["eRel1"] for g in C if g["c1_T"] == T]), mean([g["eRel1Dist"] for g in C if g["c1_T"] == T])))
# HP by class and cover
for tag, lab in (("a", "turns 0-49"), ("b", "turns 50-74")):
    hp, tr, cov, tcov, byT = Counter(), Counter(), Counter(), Counter(), Counter()
    for g in G:
        hp.update(g["hpByCls_" + tag]); tr.update(g["turnsByCls_" + tag]); cov.update(g["hpByCov_" + tag]); tcov.update(g["turnsByCov_" + tag]); byT.update(g["hpByT_" + tag])
    print("\n  where the HP goes on %s (per game; contact turns or turns with damage):" % lab)
    print("    by the turn's class: " + "; ".join("%s %.2f HP on %.2f turns (%.2f/turn)" % (k, hp[k] / N, tr[k] / N, hp[k] / max(1, tr[k])) for k, _ in tr.most_common()))
    print("    by own towers covering her: " + "; ".join("%s: %.2f HP on %.2f turns (%.2f/turn)" % ("3+" if k == 3 else k, cov[k] / N, tcov[k] / N, cov[k] / max(1, tcov[k])) for k in sorted(tcov)))
    print("    by own towers standing: " + "; ".join("%s: %.2f HP" % ("3+" if k == 3 else k, byT[k] / N) for k in sorted(byT)))
