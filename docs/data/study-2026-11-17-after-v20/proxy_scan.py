"""The pilot arms on the replay proxy: each arm of cgCounter's csv paired with the control by script.

Usage: python -B -I docs/data/study-2026-11-17-after-v20/proxy_scan.py PROXY.csv OUT.txt --control v20 [--title TEXT]

A script is one recorded game and seat. For each arm:
- changed: the scripts where the arm's row differs from the control's in any measured column (the gate opened and the
  game went another way); the rest are the control's games.
- on the changed scripts, the arm less the control, paired, with a 95 % interval (1.96 SD / sqrt n): the HP to knights
  by phase, the HP to towers, the queen's HP at turns 50 and 100 and at the script's end, the own towers at the first
  contact and its turn, the deaths (hpEnd of 0 or less).
- the end of the script is read with the caution of the study of 2026-11-17: the opponent's recorded commands go on
  after the game has left the record, and the damage dealt is biased (the recorded enemy queen does not dodge new
  waves), so the dealt columns are context only.
- early: the scripts where the control's first contact comes by turn 21 (the mark of an early wave).
"""
import csv
import math
import sys
from collections import defaultdict

KD = ["kd0", "kd25", "kd50", "kd75", "kd100", "kd150", "kd200"]
TD = ["td0", "td25", "td50", "td75", "td100", "td150", "td200"]
DEALT = ["dealt0", "dealt25", "dealt50", "dealt75", "dealt100", "dealt150", "dealt200"]
CMP = KD + TD + DEALT + ["hp25", "hp50", "hp75", "hp100", "hp150", "hp200", "hpEnd", "oppHpEnd", "firstContact", "towersAtContact", "firstRelease", "turns"]


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def ci(d):
    d = [x for x in d if x == x]
    n = len(d)
    if n < 2:
        return (d[0] if d else float("nan")), float("nan"), n
    mu = sum(d) / n
    sd = math.sqrt(sum((x - mu) ** 2 for x in d) / (n - 1))
    return mu, 1.96 * sd / math.sqrt(n), n


def line(label, pairs, fn):
    a = [fn(x) for x, _ in pairs]
    b = [fn(y) for _, y in pairs]
    mu, h, n = ci([y - x for x, y in zip(a, b)])
    return "    %-34s control %7.2f, arm %7.2f, arm less control %+6.2f +- %.2f" % (label, sum(a) / len(a), sum(b) / len(b), mu, h)


def block(title, pairs):
    if len(pairs) < 2:
        return ["  %s: %d scripts" % (title, len(pairs))]
    L = ["  %s: %d scripts" % (title, len(pairs))]
    L.append(line("HP to knights, turns 0-24", pairs, lambda r: f(r["kd0"])))
    L.append(line("HP to knights, turns 25-49", pairs, lambda r: f(r["kd25"])))
    L.append(line("HP to knights, turns 0-49", pairs, lambda r: f(r["kd0"]) + f(r["kd25"])))
    L.append(line("HP to knights, turns 50-99", pairs, lambda r: f(r["kd50"]) + f(r["kd75"])))
    L.append(line("HP to knights, turns 100-249", pairs, lambda r: f(r["kd100"]) + f(r["kd150"]) + f(r["kd200"])))
    L.append(line("HP to towers, the game", pairs, lambda r: sum(f(r[k]) for k in TD)))
    L.append(line("the queen's HP at turn 50", pairs, lambda r: f(r["hp50"])))
    L.append(line("the queen's HP at turn 100", pairs, lambda r: f(r["hp100"])))
    L.append(line("the queen's HP at the script's end", pairs, lambda r: f(r["hpEnd"])))
    L.append(line("own towers at the first contact", pairs, lambda r: f(r["towersAtContact"]) if f(r["firstContact"]) >= 0 else float("nan")))
    L.append(line("the first contact's turn", pairs, lambda r: f(r["firstContact"]) if f(r["firstContact"]) >= 0 else float("nan")))
    L.append(line("our first release's turn", pairs, lambda r: f(r["firstRelease"]) if f(r["firstRelease"]) >= 0 else float("nan")))
    L.append(line("dealt on turns 0-49 (biased)", pairs, lambda r: f(r["dealt0"]) + f(r["dealt25"])))
    L.append(line("dealt on turns 50-249 (biased)", pairs, lambda r: sum(f(r[k]) for k in DEALT[2:])))
    da = sum(1 for x, _ in pairs if f(x["hpEnd"]) <= 0)
    db = sum(1 for _, y in pairs if f(y["hpEnd"]) <= 0)
    one = sum(1 for x, y in pairs if f(x["towersAtContact"]) <= 1 and f(x["firstContact"]) >= 0)
    oneb = sum(1 for x, y in pairs if f(y["towersAtContact"]) <= 1 and f(y["firstContact"]) >= 0)
    off = sum(1 for _, y in pairs if 0 <= f(y["diverge"]) < 50)
    offc = sum(1 for x, _ in pairs if 0 <= f(x["diverge"]) < 50)
    L.append("    deaths: control %d, arm %d; first contact with one own tower or none: control %d, arm %d; the opponent's script off the record before turn 50: control %d, arm %d" % (
        da, db, one, oneb, offc, off))
    return L


def main():
    path, out = sys.argv[1], sys.argv[2]
    control = sys.argv[sys.argv.index("--control") + 1]
    rows = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows[(r["gid"], r["seat"])][r["bot"]] = r
    bots = sorted({b for d in rows.values() for b in d})
    arms = [b for b in bots if b != control]
    title = sys.argv[sys.argv.index("--title") + 1] if "--title" in sys.argv else "The pilot arms on the replay proxy"
    L = ["%s (docs/data/study-2026-11-17-after-v20/proxy_scan.py): %d scripts, control %s." % (title, len(rows), control)]
    for arm in arms:
        pairs = [(d[control], d[arm]) for d in rows.values() if control in d and arm in d]
        changed = [(x, y) for x, y in pairs if any(x[k] != y[k] for k in CMP)]
        L += ["", "== %s: %d scripts, %d changed (%.1f %%)" % (arm, len(pairs), len(changed), 100.0 * len(changed) / max(1, len(pairs)))]
        L += block("all scripts", pairs)
        L += block("the changed scripts", changed)
        L += block("changed, the control's first contact by turn 21", [(x, y) for x, y in changed if 0 <= f(x["firstContact"]) <= 21])
        L += block("changed, the control's first contact after turn 21", [(x, y) for x, y in changed if f(x["firstContact"]) > 21])
        L += block("changed, on the record to the end with the arm", [(x, y) for x, y in changed if f(y["diverge"]) < 0])
        byv = defaultdict(list)
        for x, y in changed:
            byv[x["version"]].append((x, y))
        L.append("  the changed scripts by the recorded version: %s" % ", ".join("%s %d" % (v, len(p)) for v, p in sorted(byv.items())))
        byo = defaultdict(list)
        for x, y in changed:
            byo[x["opp"]].append((x, y))
        L.append("  the changed scripts by the opponent: %s" % ", ".join("%s %d" % (o, len(p)) for o, p in sorted(byo.items(), key=lambda kv: -len(kv[1]))[:14]))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
