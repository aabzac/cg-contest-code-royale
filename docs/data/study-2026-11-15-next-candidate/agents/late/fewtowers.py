"""Task 3: turns from 50 on with two own towers or fewer standing: games, HP, and why the towers are missing.
Task 5 (part): the defence rule's walk to a new tower under contact against the kiting, by cover.
Works on the arena versions and on local folders (argument list)."""
import os
import sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import load as L
from deaths import cmd_kind

m = L.mean


def reason(v, t, built, lost):
    """Why T <= 2 at turn t: the towers ever built by t, the towers lost by t and how."""
    nb = sum(1 for b in built if b <= t)
    if nb <= 2:
        return "never built a third"
    c = Counter(cause for (lt, cause) in lost if lt <= t)
    # the T<=2 state needs (nb - T) losses: attribute to the majority cause of the losses so far
    if not c:
        return "other"
    k = c.most_common(1)[0][0]
    return {"giant": "destroyed by giants", "melt": "melted (not topped up)", "rebuilt": "rebuilt over"}[k]


def run(name, gs):
    P = print
    P("=" * 110)
    n = len(gs)
    tot_turns = tot_kd = 0
    low_turns = low_kd = 0
    games_low = 0
    why_turns = Counter()
    why_kd = Counter()
    why_games = defaultdict(set)
    kd_by_T = defaultdict(int)
    turns_by_T = Counter()
    con_by_T = Counter()
    cmd_low = Counter()
    kd_cmd_low = defaultdict(int)
    per_game_low_kd = []
    cls_low = defaultdict(list)
    for v in gs:
        ev = [e for e in v["events"] if e["us"] == 1 and e["kind"] == "TOWER"]
        built = sorted(e["t"] for e in ev if e["event"] == "built" and e["cause"] == "free")
        lost = sorted((e["t"], e["cause"]) for e in ev if e["event"] == "lost")
        g_low = 0
        g_kd = 0
        for r in v["rs"]:
            if r["t"] < 50:
                continue
            tot_turns += 1
            tot_kd += r["kd"]
            T = min(r["T"], 6)
            kd_by_T[T] += r["kd"]
            turns_by_T[T] += 1
            if r["k250"] > 0:
                con_by_T[T] += 1
            if r["T"] <= 2:
                low_turns += 1
                low_kd += r["kd"]
                g_low += 1
                g_kd += r["kd"]
                w = reason(v, r["t"], built, lost)
                why_turns[w] += 1
                why_kd[w] += r["kd"]
                why_games[w].add(v["gid"])
                cmd_low[cmd_kind(r)] += 1
                kd_cmd_low[cmd_kind(r)] += r["kd"]
        if g_low:
            games_low += 1
        per_game_low_kd.append(g_kd)
        cls_low[v["cls"]].append(g_kd)
    lo, hi = L.boot_ci(per_game_low_kd)
    P("%s: %d games. From turn 50: HP to knights %.2f a game; on turns with <=2 own towers: %.2f a game (95%% %.2f..%.2f; %.0f%% of the from-50 HP), %.1f turns a game, in %d games (%.0f%%)" % (
        name, n, tot_kd / float(n), low_kd / float(n), lo, hi, 100.0 * low_kd / max(1, tot_kd), low_turns / float(n), games_low, 100.0 * games_low / n))
    P("  by own towers standing (turns >= 50): T: turns a game, contact share, HP a game, HP per contact turn")
    for T in range(0, 7):
        if turns_by_T[T]:
            P("    T=%d%s turns %.1f, contact %.0f%%, HP %.2f, HP/contact turn %.3f" % (T, "+" if T == 6 else " ", turns_by_T[T] / float(n), 100.0 * con_by_T[T] / turns_by_T[T], kd_by_T[T] / float(n), kd_by_T[T] / float(max(1, con_by_T[T]))))
    P("  why <=2 towers (turns >= 50): reason: turns a game, HP a game, games")
    for w, x in why_turns.most_common():
        P("    %-26s turns %.1f, HP %.2f, games %d" % (w, x / float(n), why_kd[w] / float(n), len(why_games[w])))
    P("  the queen's turns with <=2 towers: " + ", ".join("%s %.1f (%.2f HP/turn)" % (k, x / float(n), kd_cmd_low[k] / float(x)) for k, x in cmd_low.most_common(9)))
    P("  HP on <=2-tower turns a game by result: " + ", ".join("%s %.1f (n=%d)" % (k, m(x), len(x)) for k, x in sorted(cls_low.items())))
    # ---- the defence rule's walk against the kiting, on contact turns from 50, by cover
    P("  contact turns from turn 50 by the queen's command and the own towers covering her: turns a game (HP per turn)")
    tab = defaultdict(lambda: [0, 0])
    for v in gs:
        for r in v["rs"]:
            if r["t"] < 50 or r["k250"] == 0:
                continue
            k = cmd_kind(r)
            k = {"walkNewT": "defence walk/new tower", "newT": "defence walk/new tower", "move": "move (kiting)", "topup": "top-up <700", "deadTop": "top-up >=700", "walkT": "walk to tower"}.get(k, "other")
            c = min(3, r["towersCov"])
            tab[(k, c)][0] += 1
            tab[(k, c)][1] += r["kd"]
            tab[(k, 9)][0] += 1
            tab[(k, 9)][1] += r["kd"]
    for k in ("move (kiting)", "defence walk/new tower", "top-up <700", "top-up >=700", "walk to tower", "other"):
        P("    %-24s " % k + " | ".join("cov %s: %.2f (%.2f)" % ("all" if c == 9 else str(c) + ("+" if c == 3 else ""), tab[(k, c)][0] / float(n), tab[(k, c)][1] / float(max(1, tab[(k, c)][0]))) for c in (0, 1, 2, 3, 9)))
    dw = tab[("defence walk/new tower", 9)]
    P("  defence walk/new tower under contact from turn 50: %.2f turns and %.2f HP a game (%.0f%% of the from-50 HP)" % (dw[0] / float(n), dw[1] / float(n), 100.0 * dw[1] / max(1, tot_kd)))
    # the same split by giants on board
    for lab, cond in (("enemy giant on the board", lambda r: r["eGiants"] > 0), ("no giant on the board", lambda r: r["eGiants"] == 0)):
        t2 = defaultdict(lambda: [0, 0])
        for v in gs:
            for r in v["rs"]:
                if r["t"] < 50 or r["k250"] == 0 or not cond(r):
                    continue
                k = cmd_kind(r)
                k = "defence" if k in ("walkNewT", "newT") else "move" if k == "move" else "other"
                t2[k][0] += 1
                t2[k][1] += r["kd"]
        P("    %-26s move %.2f turns a game (%.2f HP/turn), defence walk/new tower %.2f (%.2f), other %.2f (%.2f)" % (
            lab, t2["move"][0] / float(n), t2["move"][1] / float(max(1, t2["move"][0])), t2["defence"][0] / float(n), t2["defence"][1] / float(max(1, t2["defence"][0])),
            t2["other"][0] / float(n), t2["other"][1] / float(max(1, t2["other"][0]))))


def main():
    for nme in ("v17", "v16"):
        run(nme, L.load(nme))
    for f in ("local-v17-vs-rival1", "local-v17-vs-v16", "local-v17-vs-field", "local-v17-vs-rival"):
        gs = L.load_local(f)
        run(f, gs)


if __name__ == "__main__":
    main()
