"""Class-shift model of 'the second tower sooner': a static pump cap against a departure triggered by the knights' distance.
Model: the second tower's build turn moves earlier by the pumps skipped; the contact turn is held; HP on turns 0-49 is the
mean of the lead class the game lands in (lead = contact turn - second tower's build turn). Correlational, calibrated against
the orchestrator's proxy reading of the static cap."""
import sys, csv
from collections import defaultdict
sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/design-early_proxy")
from lib import *


def waves(dirname, side=1):
    w = defaultdict(list)
    with open(dirname + "/waves.csv", newline="") as f:
        for r in csv.DictReader(f):
            if int(r["us"]) == 1 - side and r["type"] == "K":
                w[(r["gid"], r["seat"])].append(int(r["t"]))
    return w


def lead_bins(G):
    """Mean kd 0-49 by lead bin, from games with a contact before 50 and a second tower."""
    bins = defaultdict(list)
    for g in G:
        if g["contact"] is None or g["contact"] >= 50 or g["t2"] is None:
            continue
        bins[binof(g["contact"] - g["t2"])].append(g["kd049"])
    return bins


def binof(lead):
    if lead <= -3: return "<=-3"
    if lead <= -1: return "-2..-1"
    if lead <= 2: return "0..2"
    if lead <= 5: return "3..5"
    return "6+"


ORDER = ["<=-3", "-2..-1", "0..2", "3..5", "6+"]


def run(name, d, side=1):
    G, turns = game_table(d, side)
    W = waves(d, side)
    bins = lead_bins(G)
    print("=== %s ===" % name)
    print(" lead bins (contact - second tower's build turn): " + " | ".join("%s: %.2f (n %d)" % (b, mean(bins[b]), len(bins[b])) for b in ORDER))
    # the enemy opponent's side = other key: waves keyed by the ENEMY's seat row; find per game
    base = mean([g["kd049"] for g in G])
    use = [g for g in G if g["contact"] is not None and g["contact"] < 50 and g["t2"] is not None and g["t1"] is not None and g["leave"] is not None]
    print(" games modelled: %d of %d ; mean kd0-49 all %.2f" % (len(use), len(G), base))

    def predict(shift_fn, label):
        tot = 0.0
        shifts = []
        moved = 0
        before = defaultdict(int); after = defaultdict(int)
        for g in G:
            if g not in use:
                continue
            lead = g["contact"] - g["t2"]
            s = shift_fn(g)
            # a second tower built by the defence rule under contact cannot come later than it did; the shift applies when
            # she left the first tower by her own rule (leave turn <= contact)
            shifts.append(s)
            b0, b1 = binof(lead), binof(lead + s)
            before[b0] += 1; after[b1] += 1
            if b0 != b1:
                moved += 1
            tot += mean(bins[b1]) - mean(bins[b0])
        print(" %-46s mean shift %.2f turns, games shifted %3d, class moved %3d, model kd0-49 change %+.2f HP a game" % (
            label, mean(shifts), sum(1 for s in shifts if s > 0), moved, tot / len(G)))
        return tot / len(G)

    key = lambda g: (g["gid"], g["seat"])

    def wave_coming(g, t):
        rows = turns[key(g)]
        byt = {int(r["t"]): r for r in rows}
        if t in byt and int(byt[t]["eKnights"]) > 0:
            return True
        # enemy release within the next 5 turns (its barracks trains now); waves are keyed by the enemy's seat
        ek = (g["gid"], str(1 - int(g["seat"])))
        return any(t < r <= t + 5 for r in W.get(ek, []))

    def static_cap(npumps):
        def f(g):
            # pumps beyond npumps are skipped if a wave is coming at that pump's turn
            p = g["pumps"]
            if p <= npumps:
                return 0
            t = g["t1"] + 1 + npumps  # the turn of pump number npumps+1
            s = 0
            while t < g["leave"]:
                if wave_coming(g, t):
                    s = g["leave"] - t
                    break
                t += 1
            return s
        return f

    def jit(trig, minp):
        def f(g):
            rows = turns[key(g)]
            byt = {int(r["t"]): r for r in rows}
            t = g["t1"] + 1 + minp
            while t < g["leave"]:
                nk = float(byt[t]["nearK"]) if t in byt else -1
                if 0 <= nk <= trig:
                    return g["leave"] - t
                t += 1
            return 0
        return f

    for n, h in ((5, 600), (4, 500), (3, 400), (2, 300)):
        predict(static_cap(n), "static cap %d (%d pumps) while a wave is coming" % (h, n))
    for trig in (800, 900, 1000, 1100, 1200, 1400):
        for minp in (2, 3):
            predict(jit(trig, minp), "leave when a knight is within %d, min %d pumps" % (trig, minp))
    # how the leave relates to the knights: at the actual leave turn
    lk = [g["leaveK"] for g in use if g["leaveK"] is not None and g["leaveK"] >= 0]
    print(" at the actual leave turn a knight is on the board in %d of %d games; distance quartiles %s" % (
        len(lk), len(use), [sorted(lk)[int(q * (len(lk) - 1))] for q in (0.1, 0.25, 0.5, 0.75, 0.9)] if lk else None))
    # pumps done while a knight was within X
    for trig in (800, 1000, 1200):
        cnt = []
        for g in use:
            rows = turns[key(g)]
            byt = {int(r["t"]): r for r in rows}
            c = 0
            for t in range(g["t1"] + 1, g["leave"]):
                nk = float(byt[t]["nearK"]) if t in byt else -1
                if 0 <= nk <= trig:
                    c += 1
            cnt.append(c)
        print(" pumps of tower 1 made with a knight within %d: %.2f a game; games with 1+: %d, 2+: %d, 3+: %d" % (
            trig, mean(cnt), sum(1 for c in cnt if c >= 1), sum(1 for c in cnt if c >= 2), sum(1 for c in cnt if c >= 3)))
    print()


run("arena v17", STUDY + "/probe-v17")
run("arena v16", STUDY + "/probe-v16")
run("local v17 vs v16", STUDY + "/local-v17-vs-v16")
run("local v17 vs rival1", STUDY + "/local-v17-vs-rival1")
run("local v17 vs field", STUDY + "/local-v17-vs-field")
