"""The enemy towers on our knights' way: for every knight release of ours in the play's games (play.py), the enemy towers
whose range the straight line from the barracks to the enemy queen (both at the spawn) crosses, those that cover her left
out ("path towers": she can be reached only through the towers that cover her, the others a site could avoid); and for the
forward barracks the same count from the free sites a rule could have taken instead.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/offense/paths.py OUT.txt [ARENA_ROOT]

- A release: the knights of one barracks spawned on one view (extract.trace); its damage the contacts of its knights.
- The forward barracks: our second knight barracks (the probe's second "built BARRACKS-K" event), at fwd 0.35 or more.
- The rule's site (FLANK, inferred, not in the bot): on the turn the forward barracks was built, among the sites free on
  the view before, outside every enemy tower's range, within RADIUS of the point BARRACKS_FORWARD (50 %) of the way from our
  corner to the enemy's, the one with the fewest path towers to the enemy queen then (ties: nearest the point; the bot's
  own site among the candidates). Its path towers are then counted on every later release of the forward barracks, from
  that site to the enemy queen at the release, with the towers of the release's view. The occupancy of the alternative
  site later is not modelled (the real site was a barracks; another structure might have stood on the alternative).
"""
import csv
import importlib.util
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract  # noqa: E402
import views  # noqa: E402

_s = importlib.util.spec_from_file_location("v22_play", os.path.join(HERE, "..", "..", "play.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
W, H = 1920, 1000
RADII = (300, 450)


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def path_towers(bx, by, qx, qy, towers, e):
    n = 0
    for (s, o, tx, ty, r, h) in towers:
        if o != e or r is None:
            continue
        if math.hypot(tx - qx, ty - qy) < r:
            continue
        if seg_dist(tx, ty, bx, by, qx, qy) < r:
            n += 1
    return n


def under_enemy(x, y, towers, e):
    return any(o == e and r is not None and math.hypot(tx - x, ty - y) < r for (s, o, tx, ty, r, h) in towers)


def main():
    out = sys.argv[1]
    root = sys.argv[2] if len(sys.argv) > 2 else "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays"
    games = P.play()
    fs = {v: extract.files(root, v) for v in ("v20", "v21", "v22")}
    rows = []      # (game, release dict, path towers, cover at spawn, forward?)
    alt = []       # per forward release: (game, actual path towers, rule's path towers by radius, dmg, n, cover)
    nb = 0
    for g in games:
        path = fs[g["ver"]].get(g["gid"])
        if path is None:
            continue
        v = views.load(path)
        p, e = g["seat"], 1 - g["seat"]
        krows, rels, _ = extract.trace(v, p)
        turns = v["turns"]
        sites = v["sites"]
        bars = [(int(x["t"]), int(x["site"])) for x in g["ev"] if x["event"] == "built" and x["kind"] == "BARRACKS-K"]
        fwd_site, fwd_turn = (bars[1][1], bars[1][0]) if len(bars) >= 2 else (None, None)
        hx, hy = (0, 0) if p == 0 else (W, H)
        fx, fy = hx + 0.5 * (W - 2 * hx), hy + 0.5 * (H - 2 * hy)
        choice = {}
        if fwd_site is not None and 1 <= fwd_turn < len(turns):
            nb += 1
            pre = turns[fwd_turn - 1]
            q = pre["q"][e]
            for R in RADII:
                cands = [s for s, (sx, sy, sr) in sites.items() if (pre["st"].get(s, -1) == -1 or s == fwd_site)
                         and math.hypot(sx - fx, sy - fy) < R and not under_enemy(sx, sy, pre["tw"], e)]
                if fwd_site not in cands:
                    cands.append(fwd_site)
                best = min(cands, key=lambda s: (path_towers(sites[s][0], sites[s][1], q[0], q[1], pre["tw"], e),
                                                 math.hypot(sites[s][0] - fx, sites[s][1] - fy)))
                choice[R] = best
        for r in rels:
            s = int(r["spawn"])
            t = turns[s]
            q = t["q"][e]
            bx, by = sites[r["site"]][0], sites[r["site"]][1]
            pt = path_towers(bx, by, q[0], q[1], t["tw"], e)
            cov = extract.cover(t["tw"], e, q[0], q[1])
            fwd = r["site"] == fwd_site and s > fwd_turn
            rows.append((g, r, pt, cov, fwd))
            if fwd and choice:
                ch = {R: path_towers(sites[c][0], sites[c][1], q[0], q[1], t["tw"], e) for R, c in choice.items()}
                moved = {R: choice[R] != fwd_site for R in choice}
                alt.append((g, pt, ch, r["dmg"], r["n"], cov, moved, s))
    L = ["The enemy towers on our knights' way (docs/data/study-2026-11-19-after-v22/agents/offense/paths.py): the play's %d games, %d releases, "
         "%d games with a forward barracks." % (len(games), len(rows), nb)]
    L.append("")
    L.append("== 1. a release's damage by the path towers (the straight line barracks -> her at the spawn; the towers covering her left out) and her cover at the spawn")
    L.append("   spawn from turn 50; per release (4 knights): mean damage, releases")
    for ca, cb in ((0, 1), (1, 2), (2, 3), (3, 99)):
        cells = []
        for pa, pb in ((0, 1), (1, 2), (2, 99)):
            sub = [r["dmg"] for (g, r, pt, cov, fw) in rows if r["spawn"] >= 50 and ca <= cov < cb and pa <= pt < pb]
            cells.append("%5.2f (n %4d)" % (sum(sub) / len(sub), len(sub)) if sub else "      -       ")
        L.append("   cover %d%s: path 0 %s | 1 %s | 2+ %s" % (ca, "+" if cb > 50 else " ", cells[0], cells[1], cells[2]))
    for lab, sel in (("home barracks", lambda fw: not fw), ("forward barracks", lambda fw: fw)):
        sub = [(r, pt, cov) for (g, r, pt, cov, fw) in rows if r["spawn"] >= 50 and sel(fw)]
        if sub:
            L.append("   %s, from turn 50: %d releases, path towers %.2f (none in %.0f %%), cover %.2f, damage %.2f" % (
                lab, len(sub), sum(pt for _, pt, _ in sub) / len(sub), 100.0 * sum(1 for _, pt, _ in sub if pt == 0) / len(sub),
                sum(c for _, _, c in sub) / len(sub), sum(r["dmg"] for r, _, _ in sub) / len(sub)))
    L.append("")
    L.append("== 2. the forward barracks' releases: path towers from the site the bot took and from the rule's site (FLANK, inferred)")
    for R in RADII:
        sub = [a for a in alt if R in a[2]]
        if not sub:
            continue
        act = sum(a[1] for a in sub) / len(sub)
        rul = sum(a[2][R] for a in sub) / len(sub)
        moved = sum(1 for a in sub if a[6][R])
        games_moved = len({a[0]["gid"] for a in sub if a[6][R]})
        better = sum(1 for a in sub if a[2][R] < a[1])
        worse = sum(1 for a in sub if a[2][R] > a[1])
        L.append("   radius %d: %d releases in %d games; path towers %.2f -> %.2f; the rule takes another site in %d games (%d releases); fewer path towers on %d releases, more on %d" % (
            R, len(sub), len({a[0]["gid"] for a in sub}), act, rul, games_moved, moved, better, worse))
        # the damage of the releases by their actual path towers, within cover, to price one path tower
        for ca, cb in ((0, 2), (2, 3), (3, 99)):
            s0 = [a[3] for a in sub if ca <= a[5] < cb and a[1] == 0]
            s1 = [a[3] for a in sub if ca <= a[5] < cb and a[1] >= 1]
            ch = [a for a in sub if ca <= a[5] < cb and a[1] >= 1 and a[2][R] == 0]
            if s0 and s1:
                L.append("      cover %d-%d: damage with no path tower %.2f (n %d), with one or more %.2f (n %d); releases the rule clears of path towers %d" % (
                    ca, cb - 1 if cb < 50 else 9, sum(s0) / len(s0), len(s0), sum(s1) / len(s1), len(s1), len(ch)))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
