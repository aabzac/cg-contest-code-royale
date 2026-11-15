"""Designer late_big: what separates the giant games where each giant takes more than two towers (v17, v16).
Old towers (built before the first giant) against towers built with a giant out; the giants' lifetime; the queen's turns."""
import sys
import math

sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/late")
import load as L  # noqa: E402


def analyse(ver):
    G = L.load(ver)
    classes = {"<=1": [], "1-2": [], ">2": []}
    tot_old = tot_new = 0
    for gid, g in G.items():
        rel = sorted(w["t"] for w in g["wv"] if w["us"] == 0 and w["type"] == "G")
        if not rel:
            continue
        us, op = g["us"], g["op"]
        t1 = rel[0]
        # own towers: build and loss events by site
        built = {}
        lost_old = lost_new = 0
        new_built = new_lost5 = new_lost_g = 0
        new_built_contact = 0
        life_new = []
        evs = sorted([e for e in g["ev"] if e["us"] == 1 and e["kind"] == "TOWER"], key=lambda e: e["t"])
        for e in evs:
            if e["event"] == "built":
                built[e["site"]] = e["t"]
                if e["t"] >= t1 and e["cause"] == "free":
                    new_built += 1
                    if e["k500"] > 0:
                        new_built_contact += 1
            elif e["event"] == "lost":
                b = built.get(e["site"], -1)
                if e["cause"] == "giant":
                    if b >= t1:
                        lost_new += 1
                        life_new.append(e["t"] - b)
                        if e["t"] - b <= 5:
                            new_lost5 += 1
                    else:
                        lost_old += 1
        ng = len(rel)
        lost = lost_old + lost_new
        tot_old += lost_old
        tot_new += lost_new
        gt = [r for r in us if r["eGiants"] > 0]
        giant_turns = sum(r["eGiants"] for r in us)
        d = {
            "gid": gid, "won": g["m"]["won"], "dead": g["m"]["dead"], "ng": ng, "lost": lost, "old": lost_old, "new": lost_new,
            "new_built": new_built, "new_lost5": new_lost5, "life": giant_turns / ng, "out": len(gt),
            "ek_out": L.mean(r["eKnights"] for r in gt) if gt else 0.0, "contact_out": L.mean(1 if r["k250"] > 0 else 0 for r in gt) if gt else 0.0,
            "k500_out": L.mean(1 if r["k500"] > 0 else 0 for r in gt) if gt else 0.0,
            "T1": us[min(t1, len(us) - 1)]["T"], "thp1": us[min(t1, len(us) - 1)]["thpSum"], "t1": t1,
            "inc_op": op[min(t1 + 10, len(op) - 1)]["income"], "inc_us": us[min(t1 + 10, len(us) - 1)]["income"],
            "rating": g["m"]["rating"], "kd_out": sum(r["kd"] for r in gt),
            "ek_rel": sum(4 * w["barracks"] for w in g["wv"] if w["us"] == 0 and w["type"] == "K" and t1 <= w["t"] <= t1 + 40),
            "pump700": L.mean(1 if (r["cmd"] == "B" and r["what"] == "TOWER" and r["touchKind"] == "T" and r["touchHp"] >= 700 and r["site"] == r["touch"]) else 0 for r in gt) if gt else 0.0,
            "hp1": us[min(t1, len(us) - 1)]["hp"], "ohp1": op[min(t1, len(op) - 1)]["hp"],
        }
        key = "<=1" if lost <= ng else ("1-2" if lost <= 2 * ng else ">2")
        classes[key].append(d)
    print("=====", ver, "towers lost to giants: built before the first giant %d, built with a giant about %d" % (tot_old, tot_new))
    for key in ("<=1", "1-2", ">2"):
        c = classes[key]
        if not c:
            continue
        f = lambda k: L.mean(x[k] for x in c)  # noqa: E731
        print(" towers lost per giant %s: n %d, won %d, deaths %d, rating %.1f" % (key, len(c), sum(1 for x in c if x["won"]), sum(1 for x in c if x["dead"]), f("rating")))
        print("    giants %.2f; first giant order turn %.0f; our towers then %.2f (HP sum %.0f); HP ours %.1f theirs %.1f; income 10 turns later ours %.1f theirs %.1f" % (
            f("ng"), f("t1"), f("T1"), f("thp1"), f("hp1"), f("ohp1"), f("inc_us"), f("inc_op")))
        print("    old towers lost %.2f, new towers lost %.2f (built with a giant about %.2f, lost within 5 turns %.2f)" % (f("old"), f("new"), f("new_built"), f("new_lost5")))
        print("    giant-turns per giant %.1f; turns with a giant out %.1f; enemy knights alive on them %.2f; knights released in the 40 turns after the first giant order %.1f; contact share %.0f %%, a knight within 500 %.0f %%; HP lost on them %.1f; top-ups at 700+ share %.0f %%" % (
            f("life"), f("out"), f("ek_out"), f("ek_rel"), 100 * f("contact_out"), 100 * f("k500_out"), f("kd_out"), 100 * f("pump700")))
    return classes


if __name__ == "__main__":
    for v in ("v17", "v16"):
        analyse(v)
