"""Designer late_big: within giant games (v16+v17), does the line standing when the first giant is ordered predict the result
at equal enemy pressure? And what the queen did between the giant barracks and the first tower lost."""
import sys
import math

sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/late")
import load as L  # noqa: E402

SCALE = 3.136


def rows_of(ver):
    G = L.load(ver)
    rows = []
    for gid, g in G.items():
        rel = sorted(w["t"] for w in g["wv"] if w["us"] == 0 and w["type"] == "G")
        if not rel:
            continue
        us, op = g["us"], g["op"]
        t1 = rel[0]
        gb = [e["t"] for e in g["ev"] if e["us"] == 0 and e["event"] == "built" and e["kind"] == "BARRACKS-G"]
        tgb = min(gb) if gb else t1
        lost = sorted(e["t"] for e in g["ev"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant")
        tf = lost[0] if lost else min(len(us) - 1, t1 + 40)
        i1 = min(t1, len(us) - 1)
        seg = [us[i] for i in range(min(tgb, len(us) - 1), min(tf, len(us)))]
        def share(pred):
            return L.mean(1 if pred(r) else 0 for r in seg) if seg else 0.0
        b2 = [e["t"] for e in g["ev"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "BARRACKS-K"]
        b2 = sorted(b2)
        rows.append({
            "ver": ver, "gid": gid, "won": 1 if g["m"]["won"] else 0, "dead": 1 if g["m"]["dead"] else 0, "rating": g["m"]["rating"],
            "t1": t1, "tgb": tgb, "tf": tf, "T1": us[i1]["T"], "thp1": us[i1]["thpSum"], "Tgb": us[min(tgb, len(us) - 1)]["T"],
            "thpgb": us[min(tgb, len(us) - 1)]["thpSum"],
            "ek40": sum(4 * w["barracks"] for w in g["wv"] if w["us"] == 0 and w["type"] == "K" and t1 <= w["t"] <= t1 + 40),
            "inc_op": op[min(t1 + 10, len(op) - 1)]["income"], "ng": len(rel), "lost": len(lost),
            "seg": len(seg),
            "s_contact": share(lambda r: r["k250"] > 0), "s_k500": share(lambda r: r["k500"] > 0),
            "s_pump_low": share(lambda r: r["cmd"] == "B" and r["what"] == "TOWER" and r["touchKind"] == "T" and r["site"] == r["touch"] and r["touchHp"] < 700),
            "s_pump_full": share(lambda r: r["cmd"] == "B" and r["what"] == "TOWER" and r["touchKind"] == "T" and r["site"] == r["touch"] and r["touchHp"] >= 700),
            "s_tower_site": share(lambda r: r["cmd"] == "B" and r["what"] == "TOWER" and r["targetKind"] == "F"),
            "s_mine": share(lambda r: r["cmd"] == "B" and r["what"] == "MINE"),
            "s_barr": share(lambda r: r["cmd"] == "B" and r["what"].startswith("BARRACKS")),
            "s_move": share(lambda r: r["cmd"] == "M"),
            "b2_in": 1 if any(tgb <= t <= tf for t in b2[1:]) else 0,
            "b2_before": 1 if len([t for t in b2 if t < tgb]) >= 2 else 0,
            "Tf": us[min(tf, len(us) - 1)]["T"], "thpf": us[min(tf, len(us) - 1)]["thpSum"],
        })
    return rows


def main():
    rows = rows_of("v17") + rows_of("v16")
    print("giant games", len(rows))
    X = [[1.0, (r["rating"] - 21) / SCALE, r["T1"] - 4, (r["ek40"] - 10) / 4.0, (r["t1"] - 90) / 30.0, 1.0 if r["ver"] == "v17" else 0.0] for r in rows]
    for name, y in (("win", [r["won"] for r in rows]), ("death", [r["dead"] for r in rows])):
        b, se = L.logit_fit(X, y, ridge=1e-6)
        print("logit(%s) ~ rating, own towers at the first giant order (per tower) %.3f (SE %.3f), enemy knight batches in the next 40 turns (per batch) %.3f (%.3f), order turn/30 %.3f (%.3f), v17 %.3f (%.3f)" % (
            name, b[2], se[2], b[3], se[3], b[4], se[4], b[5], se[5]))
    X = [[1.0, (r["rating"] - 21) / SCALE, (r["thp1"] - 2400) / 700.0, (r["ek40"] - 10) / 4.0, (r["t1"] - 90) / 30.0, 1.0 if r["ver"] == "v17" else 0.0] for r in rows]
    for name, y in (("win", [r["won"] for r in rows]), ("death", [r["dead"] for r in rows])):
        b, se = L.logit_fit(X, y, ridge=1e-6)
        print("logit(%s) ~ rating, own tower HP at the first giant order (per 700 HP) %.3f (SE %.3f), enemy knight batches %.3f (%.3f), order turn/30 %.3f (%.3f)" % (
            name, b[2], se[2], b[3], se[3], b[4], se[4]))
    # table: towers at the order x pressure
    for lo, hi in ((0, 3), (4, 4), (5, 9)):
        for plo, phi in ((0, 8), (9, 99)):
            sel = [r for r in rows if lo <= r["T1"] <= hi and plo <= r["ek40"] <= phi]
            if sel:
                print("  towers at the order %d-%d, enemy knights in the next 40 turns %d-%d: n %d, won %d (%.0f %%), deaths %d, towers lost to giants %.1f, order turn %.0f" % (
                    lo, hi, plo, phi, len(sel), sum(r["won"] for r in sel), 100 * L.mean(r["won"] for r in sel), sum(r["dead"] for r in sel), L.mean(r["lost"] for r in sel), L.mean(r["t1"] for r in sel)))
    # the warning window: from the giant barracks to the first tower lost to a giant
    v17 = [r for r in rows if r["ver"] == "v17"]
    f = lambda k, rs: L.mean(r[k] for r in rs)  # noqa: E731
    for name, rs in (("v17 all giant games", v17), ("v17 deaths", [r for r in v17 if r["dead"]]), ("v17 won", [r for r in v17 if r["won"]])):
        print("%s (n %d): giant barracks at turn %.0f, first giant ordered %.0f, first tower lost (or +40) %.0f; window %.0f turns" % (name, len(rs), f("tgb", rs), f("t1", rs), f("tf", rs), f("seg", rs)))
        print("    own towers: at the barracks %.2f (HP %.0f), at the order %.2f (HP %.0f), at the first loss %.2f (HP %.0f)" % (f("Tgb", rs), f("thpgb", rs), f("T1", rs), f("thp1", rs), f("Tf", rs), f("thpf", rs)))
        print("    her turns in the window: contact %.0f %%, a knight within 500 %.0f %%; top-up below 700 %.0f %%, top-up at 700+ %.0f %%, walk/build a tower site %.0f %%, mine %.0f %%, barracks %.0f %%, MOVE %.0f %%; second barracks built in the window in %d, before it in %d" % (
            100 * f("s_contact", rs), 100 * f("s_k500", rs), 100 * f("s_pump_low", rs), 100 * f("s_pump_full", rs), 100 * f("s_tower_site", rs), 100 * f("s_mine", rs), 100 * f("s_barr", rs), 100 * f("s_move", rs),
            sum(r["b2_in"] for r in rs), sum(r["b2_before"] for r in rs)))


if __name__ == "__main__":
    main()
