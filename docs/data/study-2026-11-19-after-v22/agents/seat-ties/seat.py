"""Can the bot know its seat? The starting corner of each player's queen in every recorded CG game.

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/seat-ties/seat.py OUT.txt [ROOT ...]
ROOT defaults to the main checkout's replays/arena, replays/cg and replays/cg2 (read-only; CG's replay JSON).

The referee (refs/referee-csj, Referee.kt init) puts gameManager.activePlayers[0]'s queen at (200, 200) and [1]'s at
(1720, 800) before one fixCollisions pass, and colours player 1 blue (isSecondPlayer), player 0 red (Characters.kt,
"Unite_Base_Bleu" / "Unite_Base_Rouge"). The replay's first view registers two entities of type "Queen"; entity q - 2 is
the queen's base circle, whose image names her colour, and "U q ... x X y Y" is her position. The agents list's "index"
is the player index. A game counts as "seat by corner" when the red queen starts with x < 960 and the blue one with
x > 960, with the red's y < 540 and the blue's y > 540.
"""
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays"
ROOTS = [MAIN + "/arena", MAIN + "/cg", MAIN + "/cg2"]
POS = re.compile(r"(?:^| )(x|y) (-?\d+(?:\.\d+)?)(?= |$)")
IMG = re.compile(r"(?:^| )i (\S+)")


def view_frame(raw):
    if not raw or "\n" not in raw:
        return None
    body = raw[raw.index("\n") + 1:].strip()
    if not body:
        return None
    o = json.loads(body)
    return o.get("frame", o)


def queens(game):
    """{colour: (x, y)} from the first view (and the first keyframes if a position is missing there)."""
    ids, pos, img = [], defaultdict(dict), {}
    for k, f in enumerate(game["frames"][:6]):
        fr = view_frame(f.get("view"))
        if fr is None:
            continue
        tt = fr.get("tooltips") or []
        if tt:
            for key, val in tt[0].items():
                if val.get("type") == "Queen" and int(key) not in ids:
                    ids.append(int(key))
        for e in fr.get("entitymodule", []):
            p = e.split(" ", 3)
            if len(p) < 4 or p[0] != "U":
                continue
            eid = int(p[1])
            for m in POS.finditer(p[3]):
                pos[eid].setdefault(m.group(1), float(m.group(2)))
            m = IMG.search(p[3])
            if m and eid not in img:
                img[eid] = m.group(1)
        if ids and all("x" in pos[q] and "y" in pos[q] for q in ids) and all((q - 2) in img for q in ids):
            break
    out = {}
    for q in ids:
        col = {"Unite_Base_Rouge": "red", "Unite_Base_Bleu": "blue"}.get(img.get(q - 2))
        if col and "x" in pos[q] and "y" in pos[q]:
            out[col] = (pos[q]["x"], pos[q]["y"])
    return out


def league_of(path):
    p = path.replace("\\", "/")
    m = re.search(r"/arena/[^/]+/([^/]+)/", p)
    if m:
        return m.group(1)
    return "cg" if "/cg/" in p else "cg2" if "/cg2/" in p else "?"


def main():
    out = sys.argv[1]
    roots = sys.argv[2:] or ROOTS
    files = []
    for r in roots:
        pat = os.path.join(r, "**", "games", "*.json") if r.rstrip("/").endswith("arena") else os.path.join(r, "**", "*.json")
        files += sorted(glob.glob(pat, recursive=True))
    stats = Counter()
    by_league = defaultdict(Counter)
    our_seat = defaultdict(Counter)
    red_xy, blue_xy = [], []
    odd = []
    seen = set()
    for path in files:
        try:
            g = json.load(open(path, encoding="utf-8"))
        except (ValueError, OSError):
            stats["unreadable"] += 1
            continue
        if not isinstance(g, dict) or "frames" not in g or "agents" not in g or not g["frames"]:
            stats["not a game"] += 1
            continue
        gid = g.get("gameId")
        if gid in seen:
            stats["duplicate gameId"] += 1
            continue
        seen.add(gid)
        try:
            q = queens(g)
        except (ValueError, KeyError, IndexError):
            q = {}
        lg = league_of(path)
        if "red" not in q or "blue" not in q:
            stats["no queens decoded"] += 1
            odd.append("%s: no queens decoded" % path)
            continue
        stats["games"] += 1
        (rx, ry), (bx, by) = q["red"], q["blue"]
        red_xy.append((rx, ry))
        blue_xy.append((bx, by))
        ok = rx < 960 and ry < 540 and bx > 960 and by > 540
        stats["seat by corner" if ok else "other"] += 1
        by_league[lg]["games"] += 1
        by_league[lg]["seat by corner" if ok else "other"] += 1
        if not ok:
            odd.append("%s: red %s blue %s" % (path, q["red"], q["blue"]))
        idx = {a["index"]: (a.get("codingamer") or {}).get("pseudo") for a in g["agents"]}
        for i, ps in idx.items():
            if ps == "aabzac":
                our_seat[lg][i] += 1
    L = ["The queens' starting corners in the recorded CG games (docs/data/study-2026-11-19-after-v22/agents/seat-ties/seat.py)."]
    L.append("files %d; %s" % (len(files), ", ".join("%s %d" % kv for kv in sorted(stats.items()))))
    for lg, c in sorted(by_league.items()):
        L.append("  %-8s %5d games: red (player 0) top-left and blue (player 1) bottom-right in %d, otherwise %d; our seat: player 0 %d, player 1 %d" % (
            lg, c["games"], c["seat by corner"], c["other"], our_seat[lg][0], our_seat[lg][1]))
    if red_xy:
        L.append("  red queen's start: x %d..%d, y %d..%d; blue queen's start: x %d..%d, y %d..%d (before the first turn; fixCollisions moves her off a site)" % (
            min(x for x, _ in red_xy), max(x for x, _ in red_xy), min(y for _, y in red_xy), max(y for _, y in red_xy),
            min(x for x, _ in blue_xy), max(x for x, _ in blue_xy), min(y for _, y in blue_xy), max(y for _, y in blue_xy)))
        L.append("  red at exactly (200, 200): %d; blue at exactly (1720, 800): %d" % (
            sum(1 for p in red_xy if p == (200.0, 200.0)), sum(1 for p in blue_xy if p == (1720.0, 800.0))))
    for o in odd[:40]:
        L.append("    " + o)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
