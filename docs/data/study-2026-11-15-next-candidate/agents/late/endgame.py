"""The last 50 turns: unspent gold under TRAIN_SYNC at the end of races, what a release late in the game is worth, the
late-bleed races one by one, and the walk-outs priced within strata.
Usage: python -B -I endgame.py [name ...]"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load, mean, se, boot_ci, boot_diff
from late import t_open, is_topup, episodes, cf_flips
from walkouts import purpose


def run(name):
    G = load(name)
    n = len(G)
    print("\n" + "=" * 100)
    print(name, n, "games")
    races = [g for g in G.values() if g["m"]["race"]]
    lost = [g for g in races if not g["m"]["won"]]
    # --- our knight releases late: damage per release (waves.csv: the enemy queen's HP lost to knights in the next 35 turns on contact turns)
    for a, b in ((150, 200), (200, 215), (215, 230), (230, 250)):
        w = [x for g in G.values() for x in g["wv"] if x["us"] == 1 and x["type"] == "K" and a <= x["t"] < b]
        if w:
            print("our knight releases on turns %d-%d: %d (%.2f a game), barracks a release %.2f, damage %.2f a release (%.2f a barracks batch of 4), contact turns %.1f; with one barracks: n %d, damage %.2f" % (
                a, b - 1, len(w), len(w) / n, mean(x["barracks"] for x in w), mean(x["damage"] for x in w), sum(x["damage"] for x in w) / sum(x["barracks"] for x in w), mean(x["contactTurns"] for x in w),
                sum(1 for x in w if x["barracks"] == 1), mean(x["damage"] for x in w if x["barracks"] == 1) if any(x["barracks"] == 1 for x in w) else float("nan")))
    # --- unspent gold at the end of races
    def tail(g):
        us = g["us"]
        rel = [x["t"] for x in g["wv"] if x["us"] == 1 and x["type"] == "K"]
        last = max(rel) if rel else -1
        # the first turn after the last release with 80 gold or more and a knight barracks standing
        t80 = next((r["t"] for r in us if r["t"] > last and r["gold"] >= 80 and r["B"] >= 1), None)
        return last, t80, us[-1]["gold"], us[-1]["B"]
    for label, gs in (("lost races", lost), ("won races", [g for g in races if g["m"]["won"]])):
        tl = [tail(g) for g in gs]
        print("%s (n %d): gold at turn 249 mean %.0f; 80+ with a barracks standing: %d; of them the 80th gold was in hand by turn 225: %d, by 232: %d, by 240: %d; two barracks standing in %d of the 80+ games" % (
            label, len(gs), mean(t[2] for t in tl), sum(1 for t in tl if t[2] >= 80 and t[3] >= 1), sum(1 for t in tl if t[2] >= 80 and t[3] >= 1 and t[1] is not None and t[1] <= 225),
            sum(1 for t in tl if t[2] >= 80 and t[3] >= 1 and t[1] is not None and t[1] <= 232), sum(1 for t in tl if t[2] >= 80 and t[3] >= 1 and t[1] is not None and t[1] <= 240),
            sum(1 for t in tl if t[2] >= 80 and t[3] >= 2)))
    # lost races by margin with an unspent batch that could have been released by 225 / 232
    print("lost races by margin (their HP less ours at the end) and an unspent batch (80+ gold at the end, in hand by turn 232 with a barracks):")
    for lo, hi in ((0, 1), (2, 3), (4, 5), (6, 10), (11, 99)):
        gs = [g for g in lost if lo <= g["m"]["oppHpEnd"] - g["m"]["hpEnd"] <= hi]
        k = 0
        for g in gs:
            last, t80, gold, b = tail(g)
            if gold >= 80 and b >= 1 and t80 is not None and t80 <= 232:
                k += 1
        print("  margin %d-%d: %d lost races, with the unspent batch %d" % (lo, hi, len(gs), k))
    # --- the late-bleed races one by one
    print("late-bleed lost races (the gap opens from t50), one by one: gid, rating, tOpen, end ours:theirs, start HP, kd by phase 50-99/100-149/150-199/200-249, giants (first turn), towers at 150/200/249, towers lost giants/melt, kd from t50 on turns covered by <=1 own tower, on defence builds, in episodes begun off home, our income at 150 vs theirs")
    for g in sorted(lost, key=lambda g: g["m"]["oppHpEnd"] - g["m"]["hpEnd"]):
        us, op = g["us"], g["op"]
        to = t_open(us, op)
        if to is not None and to < 50:
            continue
        gt = [r["t"] for r in us if r["eGiants"] > 0]
        ph = [sum(r["kd"] for r in us if a <= r["t"] < b) for a, b in ((50, 100), (100, 150), (150, 200), (200, 250))]
        lostT = [e for e in g["ev"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER"]
        off = 0
        for (a, b) in episodes(us, 50, gap=2):
            ta = a - 1
            while ta > max(0, a - 25) and us[ta]["k800"] > 0:
                ta -= 1
            if purpose(us, ta) != "home":
                off += sum(r["kd"] for r in us[a:b + 1])
        print("  %d %.1f tOpen %s end %d:%d start %d | %s | giants %s | T %d/%d/%d lost %d/%d | cover<=1 %d, defence %d, off-home episodes %d | income %d vs %d" % (
            us[0]["gid"], g["m"]["rating"], to, g["m"]["hpEnd"], g["m"]["oppHpEnd"], g["m"]["startHp"], "/".join(map(str, ph)), gt[0] if gt else "-", us[150]["T"], us[200]["T"], us[249]["T"],
            sum(1 for e in lostT if e["cause"] == "giant"), sum(1 for e in lostT if e["cause"] == "melt"),
            sum(r["kd"] for r in us if r["t"] >= 50 and r["towersCov"] <= 1), sum(r["kd"] for r in us if r["t"] >= 50 and r["cmd"] == "B" and r["what"] == "TOWER" and r["targetKind"] == "F" and r["k250"] > 0),
            off, us[150]["income"], op[150]["income"]))
    # --- walk-outs priced within strata (the episode's peak knights within 250: 1-2 / 3-5 / 6+; own towers standing at the alarm: <=2 / 3-4 / 5+)
    eps = []
    for gid, g in G.items():
        us = g["us"]
        for (a, b) in episodes(us, 50, gap=2):
            ta = a - 1
            while ta > max(0, a - 25) and us[ta]["k800"] > 0:
                ta -= 1
            p = purpose(us, ta)
            k = max(r["k250"] for r in us[a:b + 1])
            eps.append((gid, p, sum(r["kd"] for r in us[a:b + 1]), 0 if k <= 2 else (1 if k <= 5 else 2), 0 if us[ta]["T"] <= 2 else (1 if us[ta]["T"] <= 4 else 2), us[ta]["income"]))
    base = {}
    for e in eps:
        if e[1] == "home":
            base.setdefault((e[3], e[4]), []).append(e[2])
    saved = {}
    tot = {}
    for e in eps:
        if e[1] == "home":
            continue
        b = base.get((e[3], e[4]))
        if not b:
            continue
        ex = e[2] - mean(b)
        key = e[1] if e[1] != "mine" else ("mine, income <3" if e[5] < 3 else "mine, income 3+")
        t = tot.setdefault(key, [0, 0.0])
        t[0] += 1
        t[1] += ex
        saved[e[0]] = saved.get(e[0], 0.0) + ex
    print("walk-outs within strata (peak knights x towers standing at the alarm), excess over a home start:")
    for k, (c, ex) in sorted(tot.items(), key=lambda kv: -kv[1][0]):
        print("  %-22s n %4d, excess %+.2f an episode, %+.2f HP a game" % (k, c, ex / c, ex / n))
    xs = [saved.get(gid, 0.0) for gid in G]
    lo, hi = boot_ci(xs)
    print("  all off-home starts: excess %+.2f HP a game (95 %% %+.2f..%+.2f; games resampled, the home baseline held fixed)" % (mean(xs), lo, hi))
    pos = {k: max(0.0, v) for k, v in saved.items()}
    r_, d_, a_ = cf_flips(G, pos)
    print("  counterfactual, each game's net stratum excess saved (where positive): lost races flipped %d, deaths survived %d (ahead then %d)" % (r_, d_, a_))


if __name__ == "__main__":
    for name in (sys.argv[1:] or ["v17", "v16"]):
        run(name)
