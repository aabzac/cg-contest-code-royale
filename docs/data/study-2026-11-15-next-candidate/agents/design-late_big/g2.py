"""Designer late_big: what the tower line is worth in giant games (v16+v17), and how often a guard or an interception is possible.
Read-only on the probe data through the late reader's loader and caches."""
import sys
import math
import random

sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/late")
import load as L  # noqa: E402

SCALE = 3.136


def giant_rows(ver):
    G = L.load(ver)
    rows = []
    for gid, g in G.items():
        rel = sorted(w["t"] for w in g["wv"] if w["us"] == 0 and w["type"] == "G")
        if not rel:
            continue
        us, op = g["us"], g["op"]
        m = g["m"]
        t1 = rel[0]
        lost = sorted(e["t"] for e in g["ev"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant")
        ek_rel = sum(4 * w["barracks"] for w in g["wv"] if w["us"] == 0 and w["type"] == "K" and w["t"] >= t1)
        kd_after = sum(r["kd"] for r in us if r["t"] >= t1)
        i1 = min(t1, len(us) - 1)
        rows.append({
            "gid": gid, "ver": ver, "won": 1 if m["won"] else 0, "dead": 1 if m["dead"] else 0, "kill": 1 if m["kill"] else 0,
            "rating": m["rating"], "ng": len(rel), "t1": t1, "lost": len(lost), "ek": ek_rel, "kd": kd_after,
            "inc_us": us[i1]["income"], "inc_op": op[min(t1, len(op) - 1)]["income"], "hp1": us[i1]["hp"], "ohp1": op[min(t1, len(op) - 1)]["hp"],
            "T1": us[i1]["T"], "n": len(us), "hpEnd": m["hpEnd"], "oppHpEnd": m["oppHpEnd"], "lost_t": lost, "rel": rel,
        })
    return G, rows


def ols(X, y):
    k = len(X[0])
    XtX = [[sum(x[i] * x[j] for x in X) for j in range(k)] for i in range(k)]
    Xty = [sum(x[i] * yy for x, yy in zip(X, y)) for i in range(k)]
    inv = L.invert(XtX)
    b = [sum(inv[i][j] * Xty[j] for j in range(k)) for i in range(k)]
    res = [yy - sum(bi * xi for bi, xi in zip(b, x)) for x, yy in zip(X, y)]
    s2 = sum(r * r for r in res) / max(1, len(y) - k)
    se = [math.sqrt(max(0.0, s2 * inv[i][i])) for i in range(k)]
    return b, se


def main():
    allrows = []
    Gs = {}
    for v in ("v17", "v16"):
        G, rows = giant_rows(v)
        Gs[v] = G
        allrows += rows
    print("giant games pooled", len(allrows), "won", sum(r["won"] for r in allrows), "deaths", sum(r["dead"] for r in allrows))
    # 1. logit(win) on towers lost to giants at equal rating, giants released, first giant turn, opp income at g1
    for name, rows in (("v17", [r for r in allrows if r["ver"] == "v17"]), ("v16+v17", allrows)):
        X = [[1.0, (r["rating"] - 21) / SCALE, r["lost"], 1.0 if r["ver"] == "v17" else 0.0] for r in rows]
        if name == "v17":
            X = [x[:3] for x in X]
        b, se = L.logit_fit(X, [r["won"] for r in rows])
        print("%s logit(win) ~ rating + towers lost to giants: per tower %.3f (SE %.3f)" % (name, b[2], se[2]))
        X = [[1.0, (r["rating"] - 21) / SCALE, r["lost"], r["ng"], (r["t1"] - 90) / 30.0, r["inc_op"] - r["inc_us"]] + ([1.0 if r["ver"] == "v17" else 0.0] if name != "v17" else []) for r in rows]
        b, se = L.logit_fit(X, [r["won"] for r in rows], ridge=1e-6)
        print("   with giants released, first giant turn/30, income lead at g1: per tower %.3f (SE %.3f); per giant %.3f (%.3f); g1 turn/30 %.3f (%.3f); income lead %.3f (%.3f)" % (
            b[2], se[2], b[3], se[3], b[4], se[4], b[5], se[5]))
        X = [[1.0, (r["rating"] - 21) / SCALE, r["lost"], r["ng"], (r["t1"] - 90) / 30.0, r["inc_op"] - r["inc_us"]] + ([1.0 if r["ver"] == "v17" else 0.0] if name != "v17" else []) for r in rows]
        b, se = L.logit_fit(X, [r["dead"] for r in rows], ridge=1e-6)
        print("   logit(death): per tower %.3f (SE %.3f); per giant %.3f (%.3f)" % (b[2], se[2], b[3], se[3]))
        # towers lost per giant released
        print("   towers lost per giant released: %.2f; games where towers lost <= giants released: %d of %d (won %d)" % (
            sum(r["lost"] for r in rows) / sum(r["ng"] for r in rows), sum(1 for r in rows if r["lost"] <= r["ng"]), len(rows),
            sum(r["won"] for r in rows if r["lost"] <= r["ng"])))
        # outcome by towers lost per giant
        for lo, hi in ((0, 1.0), (1.0001, 2.0), (2.0001, 99)):
            sel = [r for r in rows if lo <= r["lost"] / r["ng"] <= hi]
            if sel:
                exp = sum(1 / (1 + math.exp((r["rating"] - (22.89 if r["ver"] == "v17" else 22.0)) / SCALE)) for r in sel)
                print("   towers lost per giant in [%.1f, %.1f]: n %d, won %d (%.0f %%), expected at the version's rating %.1f, deaths %d, giants %.2f, g1 turn median %d, opp income lead at g1 %.1f" % (
                    lo, hi, len(sel), sum(r["won"] for r in sel), 100 * L.mean(r["won"] for r in sel), exp, sum(r["dead"] for r in sel), L.mean(r["ng"] for r in sel),
                    sorted(r["t1"] for r in sel)[len(sel) // 2], L.mean(r["inc_op"] - r["inc_us"] for r in sel)))
        # HP lost after the first giant per enemy knight released, on towers lost
        X = [[1.0, r["ek"], r["lost"]] for r in rows]
        b, se = ols(X, [r["kd"] for r in rows])
        print("   OLS HP lost to knights after the first giant ~ enemy knights released after it + towers lost: per knight %.3f (%.3f), per tower lost %.2f (%.2f)" % (b[1], se[1], b[2], se[2]))
    # 2. HP lost per contact turn and per turn by own towers standing, turns >= 100, giant games against the other games (v17)
    G = Gs["v17"]
    gg = set(r["gid"] for r in allrows if r["ver"] == "v17")
    for name, sel in (("giant games", [g for gid, g in G.items() if gid in gg]), ("other games", [g for gid, g in G.items() if gid not in gg])):
        by = {}
        for g in sel:
            for r in g["us"]:
                if r["t"] < 100:
                    continue
                key = "T<=2" if r["T"] <= 2 else ("T=3" if r["T"] == 3 else "T>=4")
                a = by.setdefault(key, [0, 0, 0.0, 0])
                a[0] += 1
                a[1] += 1 if r["k250"] > 0 else 0
                a[2] += r["kd"]
                a[3] += r["k250"]
        for key in ("T<=2", "T=3", "T>=4"):
            if key in by:
                a = by[key]
                print("   v17 %s, turns 100+: %s: turns a game %.1f, contact share %.0f %%, HP a turn %.3f, HP a contact turn %.2f, knights within 250 a contact turn %.2f" % (
                    name, key, a[0] / len(sel), 100 * a[1] / a[0], a[2] / a[0], a[2] / max(1, a[1]), a[3] / max(1, a[1])))
    # 3. feasibility of a guard: for every own tower lost to a giant, the 12 turns before the loss
    for v in ("v17", "v16"):
        G = Gs[v]
        n = free8 = free_first = nfirst = near = 0
        free_share = []
        for r in [x for x in allrows if x["ver"] == v]:
            g = G[r["gid"]]
            us = g["us"]
            evs = sorted([e for e in g["ev"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant"], key=lambda e: e["t"])
            for k, e in enumerate(evs):
                t = e["t"]
                seg = [us[i] for i in range(max(0, t - 12), min(len(us), t))]
                if not seg:
                    continue
                fr = sum(1 for x in seg if x["k500"] == 0) / len(seg)
                free_share.append(fr)
                n += 1
                if fr >= 0.67:
                    free8 += 1
                if e["ownQueenDist"] <= 400:
                    near += 1
                if k == 0:
                    nfirst += 1
                    if fr >= 0.67:
                        free_first += 1
        print("%s: towers lost to giants %d; in the 12 turns before the loss no knight within 500 of the queen on %.0f %% of turns; on 8+ of the 12 turns in %d (%.0f %%); for the first one of a game %d of %d (%.0f %%); queen within 400 of the tower when it fell %d (%.0f %%)" % (
            v, n, 100 * L.mean(free_share), free8, 100 * free8 / n, free_first, nfirst, 100 * free_first / nfirst, near, 100 * near / n))
    # 4. the giant deaths: HP at the first tower lost to a giant, enemy HP then and at our death, turns left
    for v in ("v17", "v16"):
        G = Gs[v]
        rows = [r for r in allrows if r["ver"] == v and r["dead"] and r["lost_t"]]
        out = []
        for r in rows:
            g = G[r["gid"]]
            us, op = g["us"], g["op"]
            tf = r["lost_t"][0]
            hp_f = us[min(tf, len(us) - 1)]["hp"]
            ohp_f = op[min(tf, len(op) - 1)]["hp"]
            ek = sum(4 * w["barracks"] for w in g["wv"] if w["us"] == 0 and w["type"] == "K" and w["t"] >= tf)
            kd = sum(x["kd"] for x in us if x["t"] >= tf)
            # the rate before the collapse: HP per enemy knight released from turn 50 to tf
            ek0 = sum(4 * w["barracks"] for w in g["wv"] if w["us"] == 0 and w["type"] == "K" and 50 <= w["t"] < tf)
            kd0 = sum(x["kd"] for x in us if 50 <= x["t"] < tf)
            out.append((r["gid"], tf, hp_f, ohp_f, r["n"], r["oppHpEnd"], ek, kd, ek0, kd0, r["ng"], r["lost"]))
        print(v, "deaths with a tower lost to a giant:", len(out))
        print("   mean: first tower lost at turn %.0f, our HP then %.1f, theirs %.1f; death turn %.0f; their HP at our death %.1f; enemy knights released after it %.1f, HP lost after it %.1f (%.2f per knight); before it from turn 50: %.1f knights, %.1f HP (%.2f per knight)" % (
            L.mean(o[1] for o in out), L.mean(o[2] for o in out), L.mean(o[3] for o in out), L.mean(o[4] for o in out), L.mean(o[5] for o in out),
            L.mean(o[6] for o in out), L.mean(o[7] for o in out), sum(o[7] for o in out) / max(1, sum(o[6] for o in out)),
            L.mean(o[8] for o in out), L.mean(o[9] for o in out), sum(o[9] for o in out) / max(1, sum(o[8] for o in out))))
        # counterfactual: after the first tower lost, each enemy knight costs RATE HP (the line kept); the enemy releases at its recorded rate until turn 250
        for rate in (0.6, 0.8, 1.11):
            surv = ahead = 0
            for (gid, tf, hp_f, ohp_f, n, ohe, ek, kd, ek0, kd0, ng, lost) in out:
                dur = max(1, n - tf)
                ek_full = ek * (250 - tf) / dur
                hp250 = hp_f - rate * ek_full
                if hp250 > 0:
                    surv += 1
                    if hp250 > ohe:
                        ahead += 1
            print("   counterfactual, %.2f HP per enemy knight after the first tower lost (the recorded release rate kept to turn 250): alive at 250 in %d of %d, and above the enemy's HP at our recorded death in %d" % (rate, surv, len(out), ahead))


if __name__ == "__main__":
    main()
