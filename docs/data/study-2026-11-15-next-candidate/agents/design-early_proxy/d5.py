"""The ETA rule on the recorded games (class-shift model as in d2.py): at each top-up turn of the first tower the wave's ETA
(knights on the board: (distance to the queen - 250) / 100; a release within the next 5 turns: turns to it plus its
distance) against the walk to the second site plus the build plus LEAD turns. Reports the pumps given up, the games it
acts in, the modelled HP change, by the control's first-contact band; the static cap beside it."""
import sys, csv
from collections import defaultdict
sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/design-early_proxy")
from lib import *


def waves(dirname, side=1):
    w = defaultdict(list)
    with open(dirname + "/waves.csv", newline="") as f:
        for r in csv.DictReader(f):
            if int(r["us"]) == 1 - side and r["type"] == "K":
                w[(r["gid"], r["seat"])].append((int(r["t"]), float(r["dist"])))
    return w


def binof(lead):
    if lead <= -3: return "<=-3"
    if lead <= -1: return "-2..-1"
    if lead <= 2: return "0..2"
    if lead <= 5: return "3..5"
    return "6+"


def cband(c):
    if c < 22: return "<22"
    if c <= 24: return "22-24"
    if c <= 27: return "25-27"
    if c <= 31: return "28-31"
    return "32+"


CB = ["<22", "22-24", "25-27", "28-31", "32+"]


def run(name, d):
    G, turns = game_table(d)
    W = waves(d)
    bins = defaultdict(list)
    for g in G:
        if g["contact"] is None or g["contact"] >= 50 or g["t2"] is None:
            continue
        bins[binof(g["contact"] - g["t2"])].append(g["kd049"])
    use = [g for g in G if g["contact"] is not None and g["contact"] < 50 and g["t2"] is not None and g["t1"] is not None and g["leave"] is not None]
    print("=== %s: %d games, %d modelled ===" % (name, len(G), len(use)))
    print(" control by contact band: " + " | ".join("%s n %d kd %.2f lead %.1f pumps %.1f" % (
        b, len([g for g in use if cband(g["contact"]) == b]), mean([g["kd049"] for g in use if cband(g["contact"]) == b]),
        mean([g["contact"] - g["t2"] for g in use if cband(g["contact"]) == b]), mean([g["pumps"] for g in use if cband(g["contact"]) == b])) for b in CB))

    def eta(g, t, byt):
        e = 1e9
        if t in byt:
            nk = float(byt[t]["nearK"])
            if nk >= 0:
                e = max(0.0, nk - 250) / 100.0
        ek = (g["gid"], str(1 - int(g["seat"])))
        for (r, dist) in W.get(ek, []):
            if t < r <= t + 5:
                e = min(e, (r - t) + max(0.0, dist - 250) / 100.0)
        return e

    def shift_eta(lead, minp):
        def f(g):
            byt = {int(r["t"]): r for r in turns[(g["gid"], g["seat"])]}
            Wk = g["t2"] - g["leave"]  # walk turns from leaving to the build command
            if Wk < 0 or g["leave"] > g["contact"]:
                # she never left by her own rule before the contact: the walk is unknown; take 3 turns
                Wk = 3
            t = g["t1"] + 1 + minp
            while t < g["leave"]:
                if eta(g, t, byt) < Wk + 1 + lead:
                    return g["leave"] - t
                t += 1
            return 0
        return f

    def shift_static(npumps):
        def f(g):
            byt = {int(r["t"]): r for r in turns[(g["gid"], g["seat"])]}
            t = g["t1"] + 1 + npumps
            while t < g["leave"]:
                if eta(g, t, byt) < 1e8 or (t in byt and int(byt[t]["eKnights"]) > 0):
                    return g["leave"] - t
                t += 1
            return 0
        return f

    def predict(fn, label):
        tot = 0.0
        sh = []
        byband = defaultdict(lambda: [0.0, 0, 0.0])
        for g in use:
            lead = g["contact"] - g["t2"]
            s = fn(g)
            sh.append(s)
            dv = mean(bins[binof(lead + s)]) - mean(bins[binof(lead)])
            tot += dv
            bb = byband[cband(g["contact"])]
            bb[0] += dv; bb[1] += 1; bb[2] += s
        print(" %-34s acts in %3d games (%.0f%%), pumps given up %.2f a game; model kd0-49 %+.2f a game | by band: %s" % (
            label, sum(1 for s in sh if s > 0), 100.0 * sum(1 for s in sh if s > 0) / len(G), sum(sh) / len(G), tot / len(G),
            " ".join("%s %+.2f (%.1f pumps)" % (b, byband[b][0] / max(1, byband[b][1]), byband[b][2] / max(1, byband[b][1])) for b in CB)))

    for n, h in ((5, 600), (4, 500), (3, 400), (2, 300)):
        predict(shift_static(n), "static cap %d" % h)
    for lead in (2, 3, 4):
        for minp, h in ((3, 400), (2, 300), (0, 200)):
            predict(shift_eta(lead, minp), "ETA lead %d, floor %d" % (lead, h))
    print()


run("arena v17", STUDY + "/probe-v17")
run("arena v16", STUDY + "/probe-v16")
run("local v17 vs v16", STUDY + "/local-v17-vs-v16")
run("local v17 vs rival1", STUDY + "/local-v17-vs-rival1")
run("local v17 vs field", STUDY + "/local-v17-vs-field")
