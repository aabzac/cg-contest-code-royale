"""Designer late_big: TRAIN_WAIT=N by N: in-time trainings gained over sync, the share of trainings sent as singles while two barracks stand, by class (v17)."""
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
        base = None
        line = " %-10s n %3d:" % (name, len(sel))
        for rule, wn in (("sync", 0), ("wait", 999), ("wait", 80), ("wait", 40), ("wait", 27), ("wait", 15), ("wait", 0)):
            it, singles, doubles, early = [], 0, 0, []
            for g in sel:
                o, gold = t1.replay(g, 100, rule, wn)
                last = min(t1.LAST, len(g["us"]) - 8) if g["m"]["dead"] else t1.LAST
                it.append(sum(k for t, k in o if t <= last))
                for t, k in o:
                    if g["us"][t]["B"] >= 2:
                        if k == 1:
                            singles += 1
                        else:
                            doubles += 1
            if rule == "sync":
                base = it
                line += " sync %.2f in time (doubles %.2f a game)" % (L.mean(it), doubles / len(sel))
            else:
                line += " | N=%d %+.2f (more in %d; singles %.2f, doubles %.2f a game)" % (wn, L.mean(it) - L.mean(base), sum(1 for a, b in zip(it, base) if a > b), singles / len(sel), doubles / len(sel))
        print(line)
