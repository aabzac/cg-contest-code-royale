"""Every knight of both sides in the recorded games, traced from its spawn to its end through the viewer frames
(views.py): where its 25 HP went (the walk, the chase, the contact that is the damage it deals, the towers' fire) and
where it ended. Writes two csv files into OUTDIR (heavy, kept out of Git; sha256 printed):

  knights.csv  one row a knight: gid, set, side, kid, spawn (the view of its spawn: the release's training started on
               turn spawn - 4), x0, y0 (where it spawned), site (the barracks: the site nearest the spawn), fwd (the
               barracks' site along its owner's diagonal, 0 home .. 1 the enemy's corner), d0 (to the enemy queen at the
               spawn), qcov0 (the enemy towers whose range covers the enemy queen then), etw0 / ethp0 (the enemy towers and
               their HP), mates0 (own knights alive then, other releases), life (turns it lived after the spawn), walk
               (turns until it first stood within 250 of the enemy queen; life if never), hparr (its HP then; -1 never),
               near (turns within 250 not in contact), contact (turns in contact: the HP it took from her), away (turns
               at 250 or more after the first arrival), firew / firen (HP taken from fire before the arrival / after it),
               cause (aged: HP 1 before the last turn; fire: more; end: alive when the game ended; lost: vanished with HP
               left), dview, ddist (to the enemy queen when it ended), dcov (enemy towers whose range covered where it
               ended), qcovc (contact turns with the enemy queen inside one of her towers' ranges), qcovn (turns within
               250 with her so covered), fc (the first contact's view; -1 none), arrv (the view it first stood within 250
               of her; -1 never), qcova (her towers covering her then), packa (own knights alive within 300 of her then,
               itself included), gauntlet (distinct enemy towers whose range it stood in before the arrival).
  releases.csv one row a release (the knights of one side spawned on one view from one barracks): gid, set, side,
               spawn, site, n, fwd, d0, qcov0, etw0, ethp0, mates0, gold (the owner's gold on the training's turn, after
               paying), dmg (the release's contacts), reach (knights with a contact), hparr (mean), walk (mean), fire
               (sum), firedeaths, aged, lifesum.
  turns.csv    one row a game, side and view: contacts (the side's knights in contact) and the enemy queen's HP after
               the turn, for the check against the probe's kd.

Contact: a knight alive before the turn ends it within CONTACT of the enemy queen (the referee's 20 + 30 + 5 on the
rounded positions; checked against the probe's HP to knights by turn on 40 v22 games: 1,795 contacts against the
probe's 1,809 HP, the count equal on 17,516 of 17,568 turns; 54.5 and 55.5 agree less). Fire on turn k: the HP a knight lost on the turn
beyond the 1 of ageing (towers, and archers where there are any). Tower ranges are those of the view before the turn
(a tower shoots with the range of the turn before, then melts).

Usage (from the repository root of the worktree):
  python -B -I docs/data/study-2026-11-19-after-v22/agents/offense/extract.py OUTDIR [ARENA_ROOT]
ARENA_ROOT is the main checkout's replays directory (default C:/Disk_D/Programming/CG/cg-contest-code-royale/replays).
Sets: v20, v21, v22 (every Gold game of the uploads, folders arena/<v>/gold/upload-0N/games) and legend
(cg/legend-top, 88 games of the top of Legend, 2026-10-28).
"""
import csv
import hashlib
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import views  # noqa: E402

CONTACT = 55.0
NEAR = 250.0
W, H = 1920, 1000


def dist(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


def fwd(owner, x, y):
    hx, hy = (0, 0) if owner == 0 else (W, H)
    ex, ey = W - hx, H - hy
    dx, dy = ex - hx, ey - hy
    return ((x - hx) * dx + (y - hy) * dy) / float(dx * dx + dy * dy)


def cover(towers, owner, x, y):
    n = 0
    for (s, o, tx, ty, r, h) in towers:
        if o == owner and r is not None and (tx - x) ** 2 + (ty - y) ** 2 < r * r:
            n += 1
    return n


def trace(g, p):
    """The knights of side p in game g: (knight rows, release rows, contacts by view)."""
    e = 1 - p
    turns = g["turns"]
    n = len(turns)
    sites = g["sites"]
    first = {}
    for k, t in enumerate(turns):
        for cid, c in t["c"].items():
            if c[0] == p and c[1] == 0 and cid not in first:
                first[cid] = k
    contacts = [0] * n
    rows = []
    for cid, s in first.items():
        c0 = turns[s]["c"][cid]
        x0, y0 = c0[2], c0[3]
        site = min(sites, key=lambda i: (sites[i][0] - x0) ** 2 + (sites[i][1] - y0) ** 2)
        q0 = turns[s]["q"][e]
        tw0 = turns[s]["tw"]
        etw = [t for t in tw0 if t[1] == e]
        mates = sum(1 for cid2, c in turns[s]["c"].items() if c[0] == p and c[1] == 0 and c[4] is not None and c[4] > 0 and first.get(cid2, s) < s)
        r = {"kid": cid, "spawn": s, "x0": x0, "y0": y0, "site": site, "fwd": round(fwd(p, sites[site][0], sites[site][1]), 3),
             "d0": round(dist(x0, y0, q0[0], q0[1])), "qcov0": cover(tw0, e, q0[0], q0[1]), "etw0": len(etw),
             "ethp0": sum(t[5] or 0 for t in etw), "mates0": mates, "hp0": c0[4]}
        hp_prev = c0[4]
        life = walk = near = contact = away = 0
        firew = firen = 0
        hparr = -1
        arrived = False
        cause = "end"
        dview, ddist, dcov = -1, -1, -1
        qcovc = qcovn = 0
        fc = -1
        arrv, qcova, packa = -1, -1, -1
        gauntlet = set()
        k = s + 1
        while k < n:
            c = turns[k]["c"].get(cid)
            if c is None or hp_prev is None or hp_prev <= 0:
                cause = "lost"
                dview = k
                break
            hp = c[4] if c[4] is not None else 0
            x, y = c[2], c[3]
            q = turns[k]["q"][e]
            d = dist(x, y, q[0], q[1])
            life += 1
            qn = cover(turns[k - 1]["tw"], e, q[0], q[1])
            qc = qn > 0
            if not arrived:
                for (ts_, o_, tx_, ty_, r_, h_) in turns[k - 1]["tw"]:
                    if o_ == e and r_ is not None and (tx_ - x) ** 2 + (ty_ - y) ** 2 < r_ * r_:
                        gauntlet.add(ts_)
            if d < CONTACT:
                contact += 1
                contacts[k] += 1
                if fc < 0:
                    fc = k
                if qc:
                    qcovc += 1
            if d < NEAR:
                if not arrived:
                    arrived = True
                    hparr = hp_prev
                    arrv, qcova = k, qn
                    packa = sum(1 for c2 in turns[k]["c"].values() if c2[0] == p and c2[1] == 0 and c2[4] is not None and c2[4] > 0
                                and (c2[2] - q[0]) ** 2 + (c2[3] - q[1]) ** 2 < 300.0 * 300.0)
                if d >= CONTACT:
                    near += 1
                if qc:
                    qcovn += 1
            else:
                if arrived:
                    away += 1
                else:
                    walk += 1
            fire = max(0, hp_prev - hp - 1)
            dead = hp <= 0 or not c[5]
            if dead and hp > 0:
                fire = 0
            if arrived:
                firen += fire
            else:
                firew += fire
            if dead:
                # the death turn's fire is what it had left after ageing (a lower bound: overkill is not seen)
                cause = "lost" if hp > 0 else "aged" if hp_prev <= 1 else "fire"
                dview = k
                ddist = round(d)
                dcov = cover(turns[k - 1]["tw"], e, x, y)
                break
            hp_prev = hp
            k += 1
        if cause == "end":
            dview = n - 1
        r.update({"life": life, "walk": walk if arrived else life, "hparr": hparr, "near": near, "contact": contact, "away": away,
                  "firew": firew, "firen": firen, "cause": cause, "dview": dview, "ddist": ddist, "dcov": dcov, "qcovc": qcovc,
                  "qcovn": qcovn, "fc": fc, "arrv": arrv, "qcova": qcova, "packa": packa, "gauntlet": len(gauntlet)})
        rows.append(r)
    # releases: knights spawned on one view from one barracks
    groups = {}
    for r in rows:
        groups.setdefault((r["spawn"], r["site"]), []).append(r)
    rels = []
    for (s, site), ks in sorted(groups.items()):
        rt = max(0, s - 4)
        gold = turns[rt]["gold"][p] if turns[rt]["gold"][p] is not None else -1
        arr = [x["hparr"] for x in ks if x["hparr"] >= 0]
        rels.append({"spawn": s, "site": site, "n": len(ks), "fwd": ks[0]["fwd"], "d0": round(sum(x["d0"] for x in ks) / len(ks)),
                     "qcov0": ks[0]["qcov0"], "etw0": ks[0]["etw0"], "ethp0": ks[0]["ethp0"], "mates0": ks[0]["mates0"], "gold": gold,
                     "dmg": sum(x["contact"] for x in ks), "reach": sum(1 for x in ks if x["contact"] > 0),
                     "hparr": round(sum(arr) / len(arr), 2) if arr else -1, "walk": round(sum(x["walk"] for x in ks) / len(ks), 2),
                     "fire": sum(x["firew"] + x["firen"] for x in ks), "firedeaths": sum(1 for x in ks if x["cause"] == "fire"),
                     "aged": sum(1 for x in ks if x["cause"] == "aged"), "lifesum": sum(x["life"] for x in ks)})
    return rows, rels, contacts


KCOLS = ["gid", "set", "side", "kid", "spawn", "x0", "y0", "site", "fwd", "d0", "qcov0", "etw0", "ethp0", "mates0", "hp0", "life", "walk",
         "hparr", "near", "contact", "away", "firew", "firen", "cause", "dview", "ddist", "dcov", "qcovc", "qcovn", "fc", "arrv", "qcova",
         "packa", "gauntlet"]
RCOLS = ["gid", "set", "side", "spawn", "site", "n", "fwd", "d0", "qcov0", "etw0", "ethp0", "mates0", "gold", "dmg", "reach", "hparr", "walk",
         "fire", "firedeaths", "aged", "lifesum"]


def files(root, ver):
    out = {}
    base = os.path.join(root, "arena", ver, "gold")
    for u in sorted(os.listdir(base)):
        gd = os.path.join(base, u, "games")
        if not os.path.isdir(gd):
            continue
        for f in os.listdir(gd):
            if f.endswith(".json"):
                out[int(f[:-5])] = os.path.join(gd, f)
    return out


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def main():
    outdir = sys.argv[1]
    root = sys.argv[2] if len(sys.argv) > 2 else "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays"
    os.makedirs(outdir, exist_ok=True)
    sets = [(v, files(root, v)) for v in ("v20", "v21", "v22")]
    leg = os.path.join(root, "cg", "legend-top")
    sets.append(("legend", {int(f[:-5]): os.path.join(leg, f) for f in os.listdir(leg) if f.endswith(".json")}))
    kf = open(os.path.join(outdir, "knights.csv"), "w", newline="", encoding="utf-8")
    rf = open(os.path.join(outdir, "releases.csv"), "w", newline="", encoding="utf-8")
    tf = open(os.path.join(outdir, "turns.csv"), "w", newline="", encoding="utf-8")
    kw, rw, tw = csv.writer(kf), csv.writer(rf), csv.writer(tf)
    kw.writerow(KCOLS)
    rw.writerow(RCOLS)
    tw.writerow(["gid", "set", "side", "view", "contacts", "ehp"])
    t0 = time.time()
    ng = 0
    for name, fs in sets:
        for gid, path in sorted(fs.items()):
            try:
                g = views.load(path)
            except Exception as ex:  # a broken file is reported, not fatal
                print("skip %s: %s" % (path, ex))
                continue
            ng += 1
            for p in (0, 1):
                rows, rels, contacts = trace(g, p)
                for r in rows:
                    kw.writerow([gid, name, p] + [r[c] for c in KCOLS[3:]])
                for r in rels:
                    rw.writerow([gid, name, p] + [r[c] for c in RCOLS[3:]])
                for k, t in enumerate(g["turns"]):
                    tw.writerow([gid, name, p, k, contacts[k], t["hp"][1 - p]])
        print("%s: %d games, %.0f s" % (name, len(fs), time.time() - t0))
    kf.close()
    rf.close()
    tf.close()
    for f in ("knights.csv", "releases.csv", "turns.csv"):
        print("%s sha256 %s" % (f, sha(os.path.join(outdir, f))))
    print("games %d" % ng)


if __name__ == "__main__":
    main()
