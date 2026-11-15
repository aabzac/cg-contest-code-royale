"""Designer late_big: spot-checks and the giants' timeline on v17's (and v16's) Gold games.
Reads the late reader's cached pickles (read-only) through its loader."""
import sys
import math
import random

sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/late")
import load as L  # noqa: E402


def q(xs, p):
    xs = sorted(xs)
    if not xs:
        return float("nan")
    i = min(len(xs) - 1, max(0, int(round(p * (len(xs) - 1)))))
    return xs[i]


def main(ver):
    G = L.load(ver)
    n = len(G)
    won = sum(1 for g in G.values() if g["m"]["won"])
    dead = sum(1 for g in G.values() if g["m"]["dead"])
    print("=====", ver, "games", n, "won", won, "deaths", dead)
    giant_games = []
    for gid, g in G.items():
        rel = [w for w in g["wv"] if w["us"] == 0 and w["type"] == "G"]
        if rel:
            giant_games.append(gid)
    print("giant games", len(giant_games), "deaths in them", sum(1 for x in giant_games if G[x]["m"]["dead"]),
          "won", sum(1 for x in giant_games if G[x]["m"]["won"]))
    # timeline
    gb_t, g1_t, warn, tl1, gold_gb, gold_g1, bar_gb, bar_g1, cov_gb = [], [], [], [], [], [], [], [], []
    ek_g1 = []
    lost_g = []
    rows = []
    for gid in giant_games:
        g = G[gid]
        us = g["us"]
        gb = [e for e in g["ev"] if e["us"] == 0 and e["event"] == "built" and e["kind"] == "BARRACKS-G"]
        rel = sorted(w["t"] for w in g["wv"] if w["us"] == 0 and w["type"] == "G")
        tl = sorted(e["t"] for e in g["ev"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant")
        lost_g.append(len(tl))
        t_gb = min(e["t"] for e in gb) if gb else None
        t_g1 = rel[0]
        if t_gb is not None:
            gb_t.append(t_gb)
            warn.append(t_g1 - t_gb)
            if t_gb < len(us):
                gold_gb.append(us[t_gb]["gold"])
                bar_gb.append(us[t_gb]["B"])
                cov_gb.append(us[t_gb]["covFree"])
        g1_t.append(t_g1)
        if t_g1 < len(us):
            gold_g1.append(us[t_g1]["gold"])
            bar_g1.append(us[t_g1]["B"])
            ek_g1.append(us[t_g1]["eKnights"])
        if tl:
            tl1.append(tl[0] - t_g1)
        rows.append((gid, t_gb, t_g1, len(rel), len(tl), g["m"]["dead"], g["m"]["won"]))
    print("giant barracks built: n", len(gb_t), "turn quartiles", q(gb_t, .25), q(gb_t, .5), q(gb_t, .75))
    print("first giant release (waves) turn quartiles", q(g1_t, .25), q(g1_t, .5), q(g1_t, .75))
    print("warning barracks-built -> first giant release: quartiles", q(warn, .25), q(warn, .5), q(warn, .75), "mean %.1f" % L.mean(warn))
    print("first tower lost to a giant after the first release: quartiles", q(tl1, .25), q(tl1, .5), q(tl1, .75), "n", len(tl1))
    print("our gold when the giant barracks is built: mean %.0f, >=100 in %d of %d; at first release mean %.0f, >=100 in %d of %d" % (
        L.mean(gold_gb), sum(1 for x in gold_gb if x >= 100), len(gold_gb), L.mean(gold_g1), sum(1 for x in gold_g1 if x >= 100), len(gold_g1)))
    print("our knight barracks when the giant barracks is built: mean %.2f (2 in %d of %d); at first release %.2f (2 in %d)" % (
        L.mean(bar_gb), sum(1 for x in bar_gb if x >= 2), len(bar_gb), L.mean(bar_g1), sum(1 for x in bar_g1 if x >= 2)))
    print("free sites under own cover when the giant barracks is built: mean %.2f, none in %d" % (L.mean(cov_gb), sum(1 for x in cov_gb if x == 0)))
    print("enemy knights alive at the first giant release: mean %.2f, zero in %d of %d" % (L.mean(ek_g1), sum(1 for x in ek_g1 if x == 0), len(ek_g1)))
    print("towers lost to giants a giant game: %.2f" % L.mean(lost_g))
    # gold reachable in the 12 turns after the giant barracks is built (max gold seen, before spending) and income then
    reach = []
    for gid in giant_games:
        g = G[gid]
        us = g["us"]
        gb = [e["t"] for e in g["ev"] if e["us"] == 0 and e["event"] == "built" and e["kind"] == "BARRACKS-G"]
        if not gb:
            continue
        t0 = min(gb)
        # gold in hand plus income over the next 12 turns plus what was spent on knights in that window
        spent = sum(80 * w["barracks"] for w in g["wv"] if w["us"] == 1 and w["type"] == "K" and t0 <= w["t"] <= t0 + 12)
        t1 = min(len(us) - 1, t0 + 12)
        reach.append(us[t1]["gold"] + spent)
    print("gold in hand 12 turns after the giant barracks is built, knight spending of the window added back: mean %.0f; >=100 in %d of %d" % (
        L.mean(reach), sum(1 for x in reach if x >= 100), len(reach)))
    # every giant release: enemy knights alive during the 20 turns after it (is the giant the only enemy creep?)
    alone, tot = 0, 0
    kn_after = []
    per_rel = []
    for gid in giant_games:
        g = G[gid]
        us = g["us"]
        for w in g["wv"]:
            if w["us"] == 0 and w["type"] == "G":
                t0 = w["t"]
                seg = [us[t]["eKnights"] for t in range(t0, min(len(us), t0 + 20))]
                if not seg:
                    continue
                tot += 1
                z = sum(1 for x in seg if x == 0) / len(seg)
                per_rel.append(z)
                kn_after.append(L.mean(seg))
    print("giant releases %d: share of the 20 turns after a release with no enemy knight alive: mean %.2f; releases with 15+ of 20 such turns: %d; mean enemy knights alive %.2f" % (
        tot, L.mean(per_rel), sum(1 for z in per_rel if z >= 0.75), L.mean(kn_after)))
    # number of giants released per giant game and gaps between releases
    nrel = [r[3] for r in rows]
    print("giant releases a giant game: mean %.2f; 1: %d, 2: %d, 3: %d, 4+: %d" % (L.mean(nrel), sum(1 for x in nrel if x == 1), sum(1 for x in nrel if x == 2), sum(1 for x in nrel if x == 3), sum(1 for x in nrel if x >= 4)))
    # outcomes by class in giant games, with race margins
    cls = {"death": 0, "kill": 0, "wonrace": 0, "lostrace": 0, "other": 0}
    wm, lm = [], []
    for gid in giant_games:
        m = G[gid]["m"]
        if m["dead"]:
            cls["death"] += 1
        elif m["kill"]:
            cls["kill"] += 1
        elif m["race"] and m["won"]:
            cls["wonrace"] += 1
            wm.append(m["hpEnd"] - m["oppHpEnd"])
        elif m["race"]:
            cls["lostrace"] += 1
            lm.append(m["oppHpEnd"] - m["hpEnd"])
        else:
            cls["other"] += 1
    print("giant games by class", cls)
    print("  won-race margins sorted", sorted(wm))
    print("  lost-race margins sorted", sorted(lm))
    # our knight batches released after the first giant, and their damage
    nb, dmg, dmg_per = [], [], []
    for gid in giant_games:
        g = G[gid]
        t1 = min(w["t"] for w in g["wv"] if w["us"] == 0 and w["type"] == "G")
        rel = [w for w in g["wv"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= t1]
        nb.append(sum(w["barracks"] for w in rel))
        dmg.append(sum(w["damage"] for w in rel))
        for w in rel:
            dmg_per.append(w["damage"] / w["barracks"])
    print("our knight batches (barracks-trainings) after the first giant: %.2f a giant game = %.0f gold; damage of those releases %.1f a game; %.2f HP per batch (n releases %d), zero-damage releases %.0f %%" % (
        L.mean(nb), 80 * L.mean(nb), L.mean(dmg), sum(dmg) / max(1, sum(nb)), len(dmg_per), 100 * sum(1 for x in dmg_per if x == 0) / max(1, len(dmg_per))))
    # the same by class
    for name, pred in (("deaths", lambda m: m["dead"]), ("kills", lambda m: m["kill"] and not m["dead"]), ("won races", lambda m: m["race"] and m["won"]), ("lost races", lambda m: m["race"] and not m["won"])):
        xs_b, xs_d = [], []
        for gid in giant_games:
            g = G[gid]
            if not pred(g["m"]):
                continue
            t1 = min(w["t"] for w in g["wv"] if w["us"] == 0 and w["type"] == "G")
            rel = [w for w in g["wv"] if w["us"] == 1 and w["type"] == "K" and w["t"] >= t1]
            xs_b.append(sum(w["barracks"] for w in rel))
            xs_d.append(sum(w["damage"] for w in rel))
        if xs_b:
            print("   %-10s n %2d: batches after the first giant %.2f, damage %.1f, per batch %.2f" % (name, len(xs_b), L.mean(xs_b), L.mean(xs_d), sum(xs_d) / max(1, sum(xs_b))))
    return G, giant_games


if __name__ == "__main__":
    for v in ("v17", "v16"):
        main(v)
