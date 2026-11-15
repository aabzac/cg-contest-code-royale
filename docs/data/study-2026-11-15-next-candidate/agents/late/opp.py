"""Dead top-ups by the rule in force, and what a tower on a covered free site would be worth (one more tower covering
her on contact turns: an upper bound).
Usage: python -B -I opp.py [name ...]"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean, se, boot_ci
from late import cf_flips, is_topup

T0 = 50


def kstr(r):
    return 0 if r["k250"] <= 2 else (1 if r["k250"] <= 5 else 2)


def run(name):
    G = load(name)
    n = len(G)
    print("\n" + "=" * 100)
    print(name, n, "games")
    # dead top-ups (the touched tower at 700+) from t50 by state
    st = {}
    opp_turns = []
    first_opp = []
    for gid, g in G.items():
        us, op = g["us"], g["op"]
        k = 0
        f = None
        for r in us[T0:]:
            if not (is_topup(r) and r["touchHp"] >= 700):
                continue
            if r["k250"] > 0:
                s = "knight within 250 (she stands and pumps: the rollout's stand or the flight)"
            elif r["k500"] > 0:
                s = "knight within 500 (the hold)"
            elif r["t"] >= 200 and r["hp"] > op[r["t"]]["hp"]:
                s = "late hold (t200+, ahead)"
            elif r["T"] >= 6 and r["income"] >= 3:
                s = "ladder complete (6 towers, income 3+)"
            elif r["T"] >= 6:
                s = "6 towers, income under 3, no gold site known"
            else:
                s = "fewer than 6 towers, no knight within 500"
            a = st.setdefault(s, [0, 0, 0, 0])
            a[0] += 1
            a[1] += 1 if r["T"] < 6 else 0
            cov_site = r["covFree"] > 0 and 0 <= r["nearCovFree"] <= 400
            a[2] += 1 if cov_site else 0
            a[3] += 1 if (cov_site and r["T"] < 6) else 0
            if cov_site and r["k250"] == 0:
                k += 1
                if f is None:
                    f = (r["t"], r["T"])
        opp_turns.append(k)
        if f:
            first_opp.append(f)
    tot = sum(a[0] for a in st.values())
    print("top-ups of the touched tower at 700+ HP from t%d: %.1f a game; by state (share; with fewer than 6 towers; with a free site under own cover within 400; both):" % (T0, tot / n))
    for s, a in sorted(st.items(), key=lambda kv: -kv[1][0]):
        print("  %-78s %5.1f a game (%4.1f %%); T<6 %4.1f; covered free site within 400 %4.1f; both %4.1f" % (s, a[0] / n, 100.0 * a[0] / tot, a[1] / n, a[2] / n, a[3] / n))
    print("  dead top-ups with no knight within 250 and a covered free site within 400: %.1f a game; games with 5+ such turns %d of %d; the first such turn: median t%d with %.1f towers standing (n %d)" % (
        mean(opp_turns), sum(1 for x in opp_turns if x >= 5), n, sorted(t for t, _ in first_opp)[len(first_opp) // 2] if first_opp else -1, mean(T for _, T in first_opp) if first_opp else 0, len(first_opp)))
    # one more tower covering her on every contact turn from t50 (upper bound), and from t100
    rows = [(gid, r) for gid, g in G.items() for r in g["us"] if r["t"] >= T0 and r["k250"] > 0]
    rate = {}
    for _, r in rows:
        k = (min(r["towersCov"], 4), kstr(r))
        a = rate.setdefault(k, [0, 0])
        a[0] += 1
        a[1] += r["kd"]
    for t1, cond, label in ((T0, lambda r: True, "every contact turn from t50"), (100, lambda r: True, "every contact turn from t100"), (T0, lambda r: r["T"] < 6 and r["T"] >= 3, "contact turns from t50 with 3-5 towers standing"),
                            (T0, lambda r: r["T"] < 6 and r["T"] >= 3 and r["eGiants"] == 0, "the same with no giant out")):
        saved = {}
        for gid, r in rows:
            if r["t"] < t1 or not cond(r):
                continue
            c = min(r["towersCov"], 4)
            if c >= 4:
                continue
            a, b = rate.get((c, kstr(r))), rate.get((c + 1, kstr(r)))
            if a and b and a[0] >= 20 and b[0] >= 20:
                saved[gid] = saved.get(gid, 0.0) + max(0.0, a[1] / a[0] - b[1] / b[0])
        xs = [saved.get(gid, 0.0) for gid in G]
        lo, hi = boot_ci(xs)
        r_, d_, a_ = cf_flips(G, saved)
        h = {k: v / 2 for k, v in saved.items()}
        r2, d2, a2 = cf_flips(G, h)
        print("one more own tower covering her on %s: %.2f HP a game (95 %% %.2f..%.2f, rates held fixed); saved: lost races flipped %d, deaths survived %d (ahead then %d); half of it: %d, %d (%d)" % (label, mean(xs), lo, hi, r_, d_, a_, r2, d2, a2))
    # how many towers stand over time, and what the ladder is waiting for when fewer than 6 stand (no knight within 500)
    wait = {}
    cnt = 0
    for g in G.values():
        for r in g["us"][T0:]:
            if r["T"] >= 6 or r["k500"] > 0:
                continue
            cnt += 1
            if is_topup(r):
                s = "top-up under 700" if r["touchHp"] < 700 else "top-up at 700+"
            elif r["cmd"] == "B" and r["what"] == "MINE":
                s = "mine"
            elif r["cmd"] == "B" and r["what"] == "TOWER" and r["targetKind"] == "F":
                s = "new tower (walk or build)"
            elif r["cmd"] == "B" and r["what"].startswith("BARR"):
                s = "barracks"
            elif r["cmd"] == "B" and r["targetKind"] == "T":
                s = "walk to an own tower"
            else:
                s = "MOVE/WAIT"
            wait[s] = wait.get(s, 0) + 1
    print("turns from t%d with fewer than 6 towers and no knight within 500: %.1f a game; her command: %s" % (T0, cnt / n, "; ".join("%s %.1f" % (k, v / n) for k, v in sorted(wait.items(), key=lambda kv: -kv[1]))))
    print("share of the turns from t%d with a knight within 500: %.1f %%; within 250: %.1f %%" % (T0, 100.0 * mean(1 if r["k500"] > 0 else 0 for g in G.values() for r in g["us"][T0:]), 100.0 * mean(1 if r["k250"] > 0 else 0 for g in G.values() for r in g["us"][T0:])))


if __name__ == "__main__":
    for name in (sys.argv[1:] or ["v17", "v16"]):
        run(name)
