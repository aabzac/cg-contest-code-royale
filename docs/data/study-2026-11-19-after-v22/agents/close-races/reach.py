"""How many games a late rule that acts while the score does not win could change: the play's Gold races (all classes and
class neither) by the deficit at a turn T, the races it would act in that were won anyway (the price set), the gold a
synchronized double release needs, and the same counts in the local mirrors (v18's and v19's probes of the earlier
studies) that would show such a rule; plus what a concentrated release takes from a full tower line (the opponents'
releases against our five or more towers, and the top of Legend's).

Usage (from the repository root of the worktree; the mirrors' probes are read from the main checkout):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/close-races/reach.py OUT.txt

Definitions: timeline.py's deficit d(t) (player 1 needs one HP more; CG ranks an equal score for player 0). The local
referee scores an equal score as a draw, so in the mirrors the deficit is max(0, -m) and a level race counts apart.
A release's damage, distance and the towers are the probe's (late.py).
"""
import csv
import importlib.util
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("close_races_late", os.path.join(HERE, "late.py"))
LT = importlib.util.module_from_spec(_s)
_s.loader.exec_module(LT)
T, P, A = LT.T, LT.P, LT.A
f = A.fnum
mean, ci = T.mean, T.ci
MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/bench"
MIRRORS = (("v19 mirror (200 maps 1 + 397 k, both seats)", MAIN + "/study-2026-11-17-next-candidate/probe/v19-vs-v19"),
           ("v18 mirror (the same maps)", MAIN + "/study-2026-11-16-next-candidate/probe/v18-vs-v18"))
LEGEND = "replays/study/after-v21-2026-11-18/probe-legend"


def band(d):
    return "0" if d == 0 else "1-2" if d <= 2 else "3-5" if d <= 5 else "6-10" if d <= 10 else "11+"


def mirror(path):
    games = {}
    with open(os.path.join(path, "games.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            games[r["gid"]] = r
    hp = defaultdict(dict)
    with open(os.path.join(path, "turns.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            t = int(r["t"])
            if t in (149, 174, 199, 249):
                hp[(r["gid"], r["us"])][t] = f(r["hpAfter"])
    out = []
    for gid, g in games.items():
        a, b = hp.get((gid, "1"), {}), hp.get((gid, "0"), {})
        if int(g["turns"]) < 250 or 199 not in a or 199 not in b:
            continue
        res = 1.0 if g["won"] == "1" else 0.5 if g["draw"] == "1" else 0.0
        out.append((res, {t: a[t] - b[t] for t in (149, 174, 199)}))
    return len(games), out


def mirror_late(path):
    """The mirror's races by the margin after turn 199: HP dealt and taken on turns 200-249, our releases and their HP,
    the opponent's towers and its queen's cover, our queen's commands, the score."""
    games = {}
    with open(os.path.join(path, "games.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            games[r["gid"]] = r
    rows = defaultdict(dict)
    with open(os.path.join(path, "turns.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            t = int(r["t"])
            if t >= 199:
                rows[(r["gid"], r["us"])][t] = r
    waves = defaultdict(list)
    with open(os.path.join(path, "waves.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            if r["type"] == "K" and int(r["t"]) >= 200:
                waves[(r["gid"], r["us"])].append(r)
    groups = defaultdict(list)
    for gid, g in games.items():
        a, b = rows[(gid, "1")], rows[(gid, "0")]
        if 249 not in a or 249 not in b:
            continue
        m = f(a[199]["hpAfter"]) - f(b[199]["hpAfter"])
        k = "ahead" if m > 0 else "level" if m == 0 else "behind 1-2" if m >= -2 else "behind 3-5" if m >= -5 else "behind 6+"
        cmd = Counter("top-up" if a[t]["cmd"] == "B" and a[t]["what"] == "TOWER" and a[t]["targetKind"] == "T" else "move" if a[t]["cmd"] == "M"
                      else "mine" if a[t]["what"] == "MINE" else "other" for t in range(200, 250))
        groups[k].append(dict(dealt=sum(f(b[t]["kd"]) for t in range(200, 250)), taken=sum(f(a[t]["kd"]) + f(a[t]["td"]) for t in range(200, 250)),
                              rel=sum(int(w["barracks"]) for w in waves[(gid, "1")]), dmg=[f(w["damage"]) for w in waves[(gid, "1")]], T=f(b[200]["T"]),
                              cov=mean(f(b[t]["towersCov"]) for t in range(200, 250)), cmd=cmd, res=1.0 if g["won"] == "1" else 0.5 if g["draw"] == "1" else 0.0))
    out = []
    for k in ("ahead", "level", "behind 1-2", "behind 3-5", "behind 6+"):
        gs = groups[k]
        if not gs:
            continue
        cm = Counter()
        for x in gs:
            cm.update(x["cmd"])
        n = sum(cm.values())
        out.append("    %-11s %3d races, score %.2f: HP dealt on turns 200-249 %.2f, taken %.2f; our releases %.2f (%.2f HP a release); the opponent's towers %.2f, its queen's cover %.2f; our queen: %s" % (
            k, len(gs), mean(x["res"] for x in gs), mean(x["dealt"] for x in gs), mean(x["taken"] for x in gs), mean(x["rel"] for x in gs), mean(d for x in gs for d in x["dmg"]),
            mean(x["T"] for x in gs), mean(x["cov"] for x in gs), ", ".join("%s %.0f %%" % (c, 100.0 * v / n) for c, v in cm.most_common())))
    return out


def main():
    out = sys.argv[1]
    p = P.play()
    for g in p:
        T.enrich(g)
    allr = [g for g in p if g["race"]]
    nei = [g for g in allr if T.neither(g)]
    L = ["How many games a late rule could change (docs/data/study-2026-11-19-after-v22/agents/close-races/reach.py)."]
    L += ["", "== 1. the play's races by the deficit after turn T: races (won); the lost ones are the rule's targets, the won ones behind are its price set"]
    for name, gs in (("all classes (%d games, %d races)" % (len(p), len(allr)), allr), ("class neither (%d races)" % len(nei), nei)):
        L.append("  %s" % name)
        for t in (124, 149, 174, 199, 224):
            c, w = Counter(), Counter()
            for g in gs:
                k = band(g["d"][t])
                c[k] += 1
                w[k] += g["won"]
            L.append("    after turn %d: %s; behind and lost %d, behind and won %d" % (t, "; ".join("%s %d (%d won)" % (k, c[k], w[k]) for k in ("0", "1-2", "3-5", "6-10", "11+")),
                                                                                       sum(c[k] - w[k] for k in ("1-2", "3-5", "6-10", "11+")), sum(w[k] for k in ("1-2", "3-5", "6-10", "11+"))))
        lost = [g for g in gs if not g["won"]]
        L.append("    the lost races within reach after turn 199 (deficit 1-5): %d, of them equal at the end as player 1 %d; after turn 149: %d" % (
            sum(1 for g in lost if 1 <= g["d"][199] <= 5), sum(1 for g in lost if 1 <= g["d"][199] <= 5 and g["margin"] == 0),
            sum(1 for g in lost if 1 <= g["d"][149] <= 5)))
    L += ["", "== 2. gold for a synchronized double release (160) in the lost races behind 1-5 after turn T (class neither)"]
    lost = [g for g in nei if not g["won"]]
    for t in (149, 174, 199):
        sub = [g for g in lost if 1 <= g["d"][t] <= 5]
        if not sub:
            continue
        reach160 = []
        for g in sub:
            gold = f(g["ts"][t + 1]["gold"])
            inc = sum(f(r["income"]) for r in g["ts"][t + 1:]) / max(1, len(g["ts"][t + 1:]))
            need = max(0.0, 160 - gold)
            reach160.append(t + 1 + (need / inc if inc > 0 else 999))
        L.append("  from turn %d: %d races; gold %.0f, income over the rest %.1f; 160 gold first held (no other training) at turn %s; own knight barracks %.2f; their towers %.2f" % (
            t + 1, len(sub), mean(f(g["ts"][t + 1]["gold"]) for g in sub), mean(sum(f(r["income"]) for r in g["ts"][t + 1:]) / len(g["ts"][t + 1:]) for g in sub),
            "%.0f / %.0f / %.0f" % tuple(sorted(reach160)[k] for k in (len(reach160) // 4, len(reach160) // 2, 3 * len(reach160) // 4)),
            mean(sum(1 for e in g["ev"] if e["kind"] == "BARRACKS-K" and e["event"] == "built" and int(e["t"]) <= t)
                 - sum(1 for e in g["ev"] if e["kind"] == "BARRACKS-K" and e["event"] == "lost" and int(e["t"]) <= t) for g in sub),
            mean(f(g["op"][t + 1]["T"]) for g in sub)))
    L += ["", "== 3. a concentrated release against a full tower line"]
    ow = LT.their_waves()
    tab = defaultdict(list)
    for g in p:
        for w in ow.get(g["gid"], []):
            if w["type"] != "K" or int(w["enemyTowers"]) < 5:
                continue
            b = min(3, int(w["barracks"]))
            tab[(b, "turns 0-149" if int(w["t"]) < 150 else "turns 150-249")].append(f(w["damage"]))
    for k in sorted(tab):
        if len(tab[k]) >= 5:
            L.append("  the opponents' releases against our five or more towers, %d barracks together, %s: %d releases, %.2f +- %.2f HP a release" % ((k[0], k[1], len(tab[k])) + ci(tab[k])))
    our = defaultdict(list)
    for g in p:
        for w in g["wv"]:
            if w["type"] == "K" and int(w["enemyTowers"]) >= 5:
                our["turns 0-149" if int(w["t"]) < 150 else "turns 150-249"].append(f(w["damage"]))
    for k in sorted(our):
        L.append("  ours (one barracks a release, TRAIN_NEAR) against five or more enemy towers, %s: %d releases, %.2f +- %.2f HP a release" % ((k, len(our[k])) + ci(our[k])))
    if os.path.exists(os.path.join(LEGEND, "waves.csv")):
        leg = defaultdict(list)
        with open(os.path.join(LEGEND, "waves.csv"), newline="", encoding="utf-8") as fh:
            for w in csv.DictReader(fh):
                if w["type"] == "K" and int(w["enemyTowers"]) >= 5:
                    leg[min(3, int(w["barracks"]))].append(f(w["damage"]))
        L.append("  the top of Legend (88 games, both sides), against five or more towers: %s" % "; ".join(
            "%d barracks together %d releases, %.2f +- %.2f HP" % ((b, len(leg[b])) + ci(leg[b])) for b in sorted(leg) if len(leg[b]) >= 5))
    L += ["", "== 4. the local mirrors: races by the deficit after turn T, and their score (an equal score is a draw locally)"]
    for name, path in MIRRORS:
        if not os.path.exists(os.path.join(path, "games.csv")):
            L.append("  %s: not found" % name)
            continue
        n, rows = mirror(path)
        L.append("  %s: %d games, %d races" % (name, n, len(rows)))
        for t in (149, 174, 199):
            c, s = Counter(), Counter()
            for res, m in rows:
                k = "ahead" if m[t] > 0 else "level" if m[t] == 0 else band(-m[t])
                c[k] += 1
                s[k] += res
            L.append("    after turn %d: %s" % (t, "; ".join("%s %d (score %.2f)" % (k, c[k], s[k] / c[k]) for k in ("ahead", "level", "1-2", "3-5", "6-10", "11+") if c[k])))
    L += ["", "== 5. the last 50 turns of the v19 mirror by the margin after turn 199 (beside late.py's section 1 for the arena)"]
    L += mirror_late(MIRRORS[0][1])
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
