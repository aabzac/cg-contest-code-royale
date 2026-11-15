"""Designer late_big: the class 'enemy giant barracks built before turn 70' (v17, v16): results against the rating's expectation,
and the queen's turns between the giant barracks and the first tower lost to a giant that a giant alert could redirect."""
import sys, math, random
sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/late")
import load as L

RV = {"v17": 22.89, "v16": 21.95}
SCALE = 3.136

def expw(r, R):
    return 1 / (1 + math.exp((r - R) / SCALE))

for ver in ("v17", "v16"):
    G = L.load(ver)
    # fitted rating of the version: solve sum(expected) = wins
    lo, hi = 10.0, 35.0
    wins = sum(1 for g in G.values() if g["m"]["won"])
    for _ in range(60):
        mid = (lo + hi) / 2
        if sum(expw(g["m"]["rating"], mid) for g in G.values()) < wins:
            lo = mid
        else:
            hi = mid
    R = (lo + hi) / 2
    print("=====", ver, "performance rating at scale 3.136: %.2f" % R)
    cl = {"gb<50": [], "gb50-69": [], "gb70+": [], "none": []}
    for gid, g in G.items():
        gb = [e["t"] for e in g["ev"] if e["us"] == 0 and e["event"] == "built" and e["kind"] == "BARRACKS-G"]
        if not gb:
            cl["none"].append(g)
            continue
        t = min(gb)
        cl["gb<50" if t < 50 else ("gb50-69" if t < 70 else "gb70+")].append(g)
    for k in ("gb<50", "gb50-69", "gb70+", "none"):
        sel = cl[k]
        e = sum(expw(g["m"]["rating"], R) for g in sel)
        v = sum(expw(g["m"]["rating"], R) * (1 - expw(g["m"]["rating"], R)) for g in sel)
        w = sum(1 for g in sel if g["m"]["won"])
        print(" enemy giant barracks %-8s: games %3d, won %3d, expected %.1f (%+.1f, %+.2f SD), deaths %d, lost races %d, opp rating %.1f" % (
            k, len(sel), w, e, w - e, (w - e) / math.sqrt(v) if v > 0 else 0, sum(1 for g in sel if g["m"]["dead"]),
            sum(1 for g in sel if g["m"]["race"] and not g["m"]["won"]), L.mean(g["m"]["rating"] for g in sel)))
    early = cl["gb<50"] + cl["gb50-69"]
    e = sum(expw(g["m"]["rating"], R) for g in early); w = sum(1 for g in early if g["m"]["won"])
    v = sum(expw(g["m"]["rating"], R) * (1 - expw(g["m"]["rating"], R)) for g in early)
    print(" before turn 70 together: games %d, won %d, expected %.1f (%+.1f, %+.2f SD), deaths %d" % (len(early), w, e, w - e, (w - e) / math.sqrt(v), sum(1 for g in early if g["m"]["dead"])))
    # the window in the early class
    red, free, win, tsite, pumpl, pumph, mine, barr, hold_move, contact = [], [], [], [], [], [], [], [], [], []
    thp_gain = []
    for g in early:
        us = g["us"]
        tgb = min(e["t"] for e in g["ev"] if e["us"] == 0 and e["event"] == "built" and e["kind"] == "BARRACKS-G")
        lost = sorted(e["t"] for e in g["ev"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant")
        tf = lost[0] if lost else min(len(us) - 1, tgb + 46)
        seg = [us[i] for i in range(max(tgb, 30), min(tf, len(us)))]
        if not seg:
            continue
        win.append(len(seg))
        fr = [r for r in seg if r["k500"] == 0]
        free.append(len(fr))
        m = sum(1 for r in fr if r["cmd"] == "B" and r["what"] == "MINE")
        b = sum(1 for r in fr if r["cmd"] == "B" and r["what"].startswith("BARRACKS"))
        ph = sum(1 for r in fr if r["cmd"] == "B" and r["what"] == "TOWER" and r["touchKind"] == "T" and r["site"] == r["touch"] and r["touchHp"] >= 700)
        pl = sum(1 for r in fr if r["cmd"] == "B" and r["what"] == "TOWER" and r["touchKind"] == "T" and r["site"] == r["touch"] and r["touchHp"] < 700)
        ts = sum(1 for r in fr if r["cmd"] == "B" and r["what"] == "TOWER" and r["targetKind"] == "F")
        mv = sum(1 for r in fr if r["cmd"] == "M")
        mine.append(m); barr.append(b); pumph.append(ph); pumpl.append(pl); tsite.append(ts); hold_move.append(mv)
        contact.append(sum(1 for r in seg if r["k250"] > 0))
        red.append(m + b + mv)
        thp_gain.append(us[min(tf, len(us) - 1)]["thpSum"] - us[min(tgb, len(us) - 1)]["thpSum"])
    print(" the window (giant barracks, not before turn 30, to the first tower lost to a giant or +46) in the early class: %.1f turns, of them no knight within 500 on %.1f, contact on %.1f" % (L.mean(win), L.mean(free), L.mean(contact)))
    print("   on the turns with no knight within 500: tower site %.1f, top-up below 700 %.1f, top-up at 700+ %.1f, mine %.1f, barracks %.1f, MOVE %.1f; mine+barracks+MOVE %.1f (95 %% %.1f..%.1f); tower HP sum change over the window %+.0f" % (
        L.mean(tsite), L.mean(pumpl), L.mean(pumph), L.mean(mine), L.mean(barr), L.mean(hold_move), L.mean(red), *L.boot_ci(red), L.mean(thp_gain)))
