"""Designer late_big: the end-only variant of the TRAIN rule (a single only when the double cannot be ordered by turn LAST) against no wait."""
import sys
sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/late")
sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/design-late_big")
import load as L
import t1

for ver in ("v17", "v16"):
    G = L.load(ver)
    print("=====", ver)
    for name, pred in (("lost races", lambda m: m["race"] and not m["won"]), ("won races", lambda m: m["race"] and m["won"]), ("deaths", lambda m: m["dead"]), ("kills", lambda m: m["kill"] and not m["dead"])):
        sel = [g for g in G.values() if pred(g["m"]) and len(g["us"]) > 100]
        out = []
        for rule, wn in (("sync", 0), ("wait", 999), ("wait", 15), ("wait", 0)):
            it, first = [], []
            for g in sel:
                o, gold = t1.replay(g, 100, rule, wn)
                last = min(t1.LAST, len(g["us"]) - 8) if g["m"]["dead"] else t1.LAST
                it.append(sum(k for t, k in o if t <= last))
            out.append(it)
        base = out[0]
        print(" %-10s n %3d: sync %.2f; end-only +%.2f (games with more %d); wait 15 +%.2f (%d); no wait +%.2f (%d)" % (
            name, len(sel), L.mean(base), L.mean(out[1]) - L.mean(base), sum(1 for a, b in zip(out[1], base) if a > b),
            L.mean(out[2]) - L.mean(base), sum(1 for a, b in zip(out[2], base) if a > b), L.mean(out[3]) - L.mean(base), sum(1 for a, b in zip(out[3], base) if a > b)))
    # lost races within 3 HP: which gain under the end-only rule, and the turn of the extra order
    rows = []
    for g in G.values():
        m = g["m"]
        if not (m["race"] and not m["won"]):
            continue
        a, _ = t1.replay(g, 100, "sync", 0)
        b, _ = t1.replay(g, 100, "wait", 999)
        ia = sum(k for t, k in a if t <= t1.LAST)
        ib = sum(k for t, k in b if t <= t1.LAST)
        extra = [t for t, k in b if t <= t1.LAST and (t, k) not in a]
        rows.append((m["oppHpEnd"] - m["hpEnd"], ib - ia, extra[-1] if extra else -1, m["seat"]))
    for lo, hi in ((0, 1), (2, 3), (4, 5), (6, 10), (11, 99)):
        sel = [r for r in rows if lo <= r[0] <= hi]
        print("  end-only, lost by %d-%d HP: %d races, gaining a training %d; turn of the extra order: %s" % (lo, hi, len(sel), sum(1 for r in sel if r[1] > 0), sorted(r[2] for r in sel if r[1] > 0)))
    # idle gold: two-barracks turns from turn 100 with 80-159 in hand and nothing training, per game; how long each spell lasts
    spells = []
    for g in G.values():
        us = g["us"]
        run = 0
        for r in us:
            if r["t"] >= 100 and r["B"] >= 2 and 80 <= r["gold"] < 160:
                run += 1
            else:
                if run:
                    spells.append(run)
                run = 0
        if run:
            spells.append(run)
    spells.sort()
    print(" spells of 80-159 gold in hand with two barracks from turn 100: %.2f a game, median %d turns, q75 %d, q90 %d; 20+ turns: %d (%.2f a game)" % (
        len(spells) / len(G), spells[len(spells) // 2], spells[int(.75 * len(spells))], spells[int(.9 * len(spells))], sum(1 for s in spells if s >= 20), sum(1 for s in spells if s >= 20) / len(G)))
