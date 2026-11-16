"""v18's contact episodes from turn 50 in Gold: the cover they begin under, what she was doing, and what was within reach.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-16-next-candidate/episodes.py OUT.txt [--probe DIR]

Inputs and the game classes as losses.py; the kinds of a turn as mid.py.
- a contact episode: it begins on a turn from 50 on with an enemy knight within 250 of our queen after 3 or more turns
  with none, and ends before the next 3 such turns; its cost is the HP she loses to knights in it.
- cover: towersCov, the own towers whose range covers her, on the episode's first turn; "5 before": on the turn 5 turns
  before it. bestCov300: the most own towers covering a point within 300 of her (the probe's 24 headings by 5 rings and
  the own towers' touch points) on that earlier turn: what a walk of 5 turns could reach.
- the warning: the first turn before the episode with an enemy knight within 500 (the hold's trigger) and within 800.
"""
import sys
from collections import Counter, defaultdict

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from losses import load, fnum, mean, med, section  # noqa: E402
from mid import kind  # noqa: E402


def lv(c):
    c = int(c)
    return "4+" if c >= 4 else str(c)


LEVELS = ["0", "1", "2", "3", "4+"]


def episodes(g):
    ts = g["ts"]
    res, i, n = [], 50, len(ts)
    while i < n:
        if fnum(ts[i]["k250"]) > 0 and all(fnum(ts[j]["k250"]) == 0 for j in range(max(0, i - 3), i)):
            j, quiet = i, 0
            while j < n and quiet < 3:
                quiet = quiet + 1 if fnum(ts[j]["k250"]) == 0 else 0
                j += 1
            end = j - quiet if quiet >= 3 else j
            w500 = i
            while w500 > 0 and fnum(ts[w500 - 1]["k500"]) > 0:
                w500 -= 1
            w800 = i
            while w800 > 0 and fnum(ts[w800 - 1]["k800"]) > 0:
                w800 -= 1
            b5 = ts[max(0, i - 5)]
            res.append({"t": i, "len": end - i, "kd": sum(fnum(r["kd"]) for r in ts[i:end]), "cov": int(fnum(ts[i]["towersCov"])), "T": int(fnum(ts[i]["T"])),
                        "cov5": int(fnum(b5["towersCov"])), "best5": int(fnum(b5["bestCov300"])), "kind5": kind(b5), "kind1": kind(ts[max(0, i - 1)]),
                        "warn500": i - w500, "warn800": i - w800, "knights": int(fnum(ts[i]["k500"])), "khp": fnum(ts[i]["kHpSum500"]),
                        "maxcov": max(int(fnum(r["towersCov"])) for r in ts[i:end]), "cls": g["cls"]})
            i = max(end, i + 1)
        else:
            i += 1
    return res


def main():
    out = sys.argv[1]
    probe = "replays/study/gold-v18-2026-11-16/probe-v18"
    if "--probe" in sys.argv:
        probe = sys.argv[sys.argv.index("--probe") + 1]
    games = load(probe)
    n = float(len(games))
    eps = [e for g in games for e in episodes(g)]
    total = sum(e["kd"] for e in eps)
    after50 = sum(fnum(r["kd"]) for g in games for r in g["ts"][50:250])
    L = ["v18's contact episodes from turn 50 in Gold: %d games, %d episodes (docs/data/study-2026-11-16-next-candidate/episodes.py)." % (len(games), len(eps))]
    L.append("  %.2f episodes a game, %.1f turns each, %.2f HP each; %.2f HP a game of the %.2f lost to knights from turn 50 on" % (
        len(eps) / n, mean([e["len"] for e in eps]), mean([e["kd"] for e in eps]), total / n, after50 / n))

    section(L, "1. by the cover on the episode's first turn: episodes a game, HP an episode, HP a game")
    for c in LEVELS:
        sub = [e for e in eps if lv(e["cov"]) == c]
        if sub:
            L.append("  cover %-2s: %.2f a game, %.2f HP each (%.1f turns, %.1f knights within 500, their HP %.0f), %.2f HP a game; towers standing %.1f" % (
                c, len(sub) / n, mean([e["kd"] for e in sub]), mean([e["len"] for e in sub]), mean([e["knights"] for e in sub]), mean([e["khp"] for e in sub]),
                sum(e["kd"] for e in sub) / n, mean([e["T"] for e in sub])))
    section(L, "2. by the towers standing on the first turn")
    for t in range(0, 8):
        sub = [e for e in eps if e["T"] == t]
        if len(sub) >= 10:
            L.append("  T %d: %.2f a game, %.2f HP each, %.2f HP a game; cover %.2f; cover 2 or less in %.0f %%" % (
                t, len(sub) / n, mean([e["kd"] for e in sub]), sum(e["kd"] for e in sub) / n, mean([e["cov"] for e in sub]), 100.0 * mean([1.0 if e["cov"] <= 2 else 0.0 for e in sub])))

    section(L, "3. the cover 5 turns before against the best within 300 of her then (what a 5-turn walk reaches), episodes with 3 or more towers standing")
    sub3 = [e for e in eps if e["T"] >= 3]
    L.append("  %d episodes (%.2f a game), %.2f HP a game" % (len(sub3), len(sub3) / n, sum(e["kd"] for e in sub3) / n))
    tab = defaultdict(list)
    for e in sub3:
        tab[(lv(e["cov"]), lv(e["best5"]))].append(e)
    for c in LEVELS:
        cells = []
        for b in LEVELS:
            x = tab.get((c, b))
            if x:
                cells.append("best %s: %d (%.2f HP)" % (b, len(x), mean([e["kd"] for e in x])))
        if cells:
            L.append("  begun under cover %-2s  %s" % (c, ", ".join(cells)))
    short = [e for e in sub3 if e["cov"] < e["best5"]]
    L.append("  begun under less than the best reachable: %d episodes (%.2f a game), %.2f HP each, %.2f HP a game; under the best: %d, %.2f HP each" % (
        len(short), len(short) / n, mean([e["kd"] for e in short]), sum(e["kd"] for e in short) / n,
        len(sub3) - len(short), mean([e["kd"] for e in sub3 if e["cov"] >= e["best5"]])))
    # What it would save: each episode begun below the best reachable priced at the mean of the episodes begun at that best cover.
    price = {c: mean([e["kd"] for e in sub3 if lv(e["cov"]) == c]) for c in LEVELS}
    save = sum(e["kd"] - price[lv(e["best5"])] for e in short if price[lv(e["best5"])] == price[lv(e["best5"])])
    L.append("  priced at the mean cost of the episodes begun under that best cover (%s): %.2f HP a game less" % (
        ", ".join("%s %.2f" % (c, price[c]) for c in LEVELS if price[c] == price[c]), save / n))

    section(L, "4. what she was doing: the turn before the episode and 5 turns before (episodes a game, HP each)")
    for key, name in (("kind1", "the turn before"), ("kind5", "5 turns before")):
        cnt = defaultdict(list)
        for e in eps:
            cnt[e[key]].append(e)
        L.append("  %s: %s" % (name, ", ".join("%s %.2f (%.2f HP)" % (k, len(v) / n, mean([e["kd"] for e in v])) for k, v in sorted(cnt.items(), key=lambda kv: -len(kv[1])))))

    section(L, "5. the warning: turns from the first knight within 500 / within 800 to the contact")
    L.append("  within 500: median %d (quartiles %d / %d); within 800: median %d (quartiles %d / %d)" % (
        med([e["warn500"] for e in eps]), sorted(e["warn500"] for e in eps)[len(eps) // 4], sorted(e["warn500"] for e in eps)[(3 * len(eps)) // 4],
        med([e["warn800"] for e in eps]), sorted(e["warn800"] for e in eps)[len(eps) // 4], sorted(e["warn800"] for e in eps)[(3 * len(eps)) // 4]))
    for lo, hi in ((0, 2), (2, 4), (4, 7), (7, 99)):
        sub = [e for e in eps if lo <= e["warn500"] < hi]
        if sub:
            L.append("  a warning of %d-%d turns at 500: %.2f a game, %.2f HP each, cover %.2f" % (lo, hi - 1, len(sub) / n, mean([e["kd"] for e in sub]), mean([e["cov"] for e in sub])))

    section(L, "6. by class: episodes a game, HP each, the share begun under cover 2 or less, under less than the best reachable")
    for c in ("kill", "won race", "lost race", "death"):
        sub = [e for e in eps if e["cls"] == c]
        m = float(sum(1 for g in games if g["cls"] == c))
        if sub:
            L.append("  %-10s %.2f a game, %.2f HP each, %.2f HP a game; cover 2 or less %.0f %% (%.2f HP each; cover 3 or more %.2f); below the best reachable %.0f %%; knights within 500 %.1f" % (
                c, len(sub) / m, mean([e["kd"] for e in sub]), sum(e["kd"] for e in sub) / m, 100.0 * mean([1.0 if e["cov"] <= 2 else 0.0 for e in sub]),
                mean([e["kd"] for e in sub if e["cov"] <= 2]), mean([e["kd"] for e in sub if e["cov"] >= 3]),
                100.0 * mean([1.0 if e["cov"] < e["best5"] else 0.0 for e in sub]), mean([e["knights"] for e in sub])))

    section(L, "7. by phase: episodes a game, HP each; cover at the start; the wave's size")
    for a, b in ((50, 100), (100, 150), (150, 200), (200, 250)):
        sub = [e for e in eps if a <= e["t"] < b]
        if sub:
            L.append("  turns %3d-%3d: %.2f a game, %.2f HP each, %.2f HP a game; cover %.2f (2 or less in %.0f %%); towers standing %.1f; knights within 500 %.1f (HP %.0f)" % (
                a, b, len(sub) / n, mean([e["kd"] for e in sub]), sum(e["kd"] for e in sub) / n, mean([e["cov"] for e in sub]),
                100.0 * mean([1.0 if e["cov"] <= 2 else 0.0 for e in sub]), mean([e["T"] for e in sub]), mean([e["knights"] for e in sub]), mean([e["khp"] for e in sub])))

    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
