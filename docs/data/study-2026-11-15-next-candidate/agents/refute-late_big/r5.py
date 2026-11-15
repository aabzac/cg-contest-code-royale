"""Skeptic late_big: (1) when does the rule first change the TRAIN line (G6 horizon); (2) the forward-check measure under the rule;
(3) is 'unspent gold at the end' loss-specific at equal margin; (4) N=27 less the end-only arm: which orders differ and what the removed ones dealt."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1 import load, replay, mean, se, LAST

GG = {v: load(v) for v in ("v17", "v16")}
for ver, G in GG.items():
    print("=====", ver)
    b2 = sorted(min((r["t"] for r in g["us"] if r["B"] >= 2), default=999) for g in G.values())
    print(" second barracks before turn 50: %d games, before 100: %d, ever: %d" % (sum(1 for x in b2 if x < 50), sum(1 for x in b2 if x < 100), sum(1 for x in b2 if x < 999)))
    for N in (999, 27):
        first = []
        for g in G.values():
            a, _ = replay(g, None); b, _ = replay(g, N)
            sa, sb = set(a), set(b)
            d = [t for t, k in a if (t, k) not in sb] + [t for t, k in b if (t, k) not in sa]
            first.append(min(d) if d else 999)
        first.sort()
        ch = [x for x in first if x < 999]
        print(" N=%d: games whose TRAIN lines change %d of %d; first change before turn 50: %d, before 100: %d, before 150: %d; median first change %s" % (N, len(ch), len(first), sum(1 for x in ch if x < 50), sum(1 for x in ch if x < 100), sum(1 for x in ch if x < 150), ch[len(ch) // 2] if ch else None))
    lost = [g for g in G.values() if g["m"]["race"] and not g["m"]["won"]]
    won = [g for g in G.values() if g["m"]["race"] and g["m"]["won"]]
    for N in (None, 999, 27):
        e = [replay(g, N)[1] for g in lost]
        ew = [replay(g, N)[1] for g in won]
        print(" rule %s: lost races ending with 80+ gold: %d of %d (mean gold %.1f); won races %d of %d (mean %.1f)" % (N, sum(1 for x in e if x >= 80), len(e), mean(e), sum(1 for x in ew if x >= 80), len(ew), mean(ew)))
    # N=27 less 999
    for name, sel in (("lost races", lost), ("won races", won)):
        rem_d, rem_n, new1, new2 = 0, 0, 0, 0
        for g in sel:
            a = set(replay(g, 999)[0]); b = set(replay(g, 27)[0]); rec = set(replay(g, None)[0])
            dmg = {w["t"]: w["damage"] for w in g["wv"] if w["us"] == 1 and w["type"] == "K"}
            for t, k in rec:
                if (t, k) in a and (t, k) not in b and t <= LAST:
                    rem_n += 1; rem_d += dmg.get(t, 0)
            new1 += sum(1 for t, k in b if (t, k) not in a and k == 1 and t <= LAST)
            new2 += sum(1 for t, k in b if (t, k) not in a and k >= 2 and t <= LAST)
        print(" N=27 less the end-only arm, %s (n %d): recorded in-time orders kept by 999 and dropped by 27: %d (recorded damage %.0f HP, %.2f each); orders only 27 makes: singles %d, doubles %d" % (name, len(sel), rem_n, rem_d, rem_d / max(1, rem_n), new1, new2))
