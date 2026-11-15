"""Per-game opening table from an ArenaProbe directory (turns.csv, events.csv). Read-only."""
import csv, os, random, math
from collections import defaultdict

MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
STUDY = MAIN + "/replays/study/gold-v17-2026-11-14"


def load(dirname, side=1):
    """Rows of our side (us == side) per (gid, seat), ordered by turn; events per (gid, seat)."""
    turns = defaultdict(list)
    with open(os.path.join(dirname, "turns.csv"), newline="") as f:
        for r in csv.DictReader(f):
            if int(r["us"]) != side:
                continue
            turns[(r["gid"], r["seat"])].append(r)
    for k in turns:
        turns[k].sort(key=lambda r: int(r["t"]))
    ev = defaultdict(list)
    seen = set()
    with open(os.path.join(dirname, "events.csv"), newline="") as f:
        for r in csv.DictReader(f):
            key = (r["gid"], r["seat"], r["us"], r["t"], r["event"], r["kind"], r["site"])
            if key in seen:
                continue
            seen.add(key)
            ev[(r["gid"], r["seat"], int(r["us"]))].append(r)
    return turns, ev


def game_table(dirname, side=1):
    turns, ev = load(dirname, side)
    out = []
    for (gid, seat), rows in turns.items():
        g = {"gid": gid, "seat": seat}
        byt = {int(r["t"]): r for r in rows}
        g["last"] = max(byt)
        g["hp0"] = int(rows[0]["hp"])
        g["kd049"] = sum(int(r["kd"]) for r in rows if int(r["t"]) < 50)
        g["kd5099"] = sum(int(r["kd"]) for r in rows if 50 <= int(r["t"]) < 100)
        g["kd2549"] = sum(int(r["kd"]) for r in rows if 25 <= int(r["t"]) < 50)
        # our builds in order
        mine = [e for e in ev.get((gid, seat, side), []) if e["event"] == "built"]
        mine.sort(key=lambda e: int(e["t"]))
        order = "".join(e["kind"][0] for e in mine[:5])
        g["order"] = order
        tw = [e for e in mine if e["kind"] == "TOWER"]
        g["t1"] = int(tw[0]["t"]) if tw else None
        g["t2"] = int(tw[1]["t"]) if len(tw) > 1 else None
        g["t3"] = int(tw[2]["t"]) if len(tw) > 2 else None
        g["t1site"] = tw[0]["site"] if tw else None
        g["t2site"] = tw[1]["site"] if len(tw) > 1 else None
        bk = [e for e in mine if e["kind"].startswith("BARRACKS")]
        g["tb"] = int(bk[0]["t"]) if bk else None
        mn = [e for e in mine if e["kind"] == "MINE"]
        g["m3"] = int(mn[2]["t"]) if len(mn) > 2 else None
        # enemy knight barracks
        eb = [e for e in ev.get((gid, str(1 - int(seat)), 1 - side), []) if e["event"] == "built" and e["kind"] == "BARRACKS-K"]
        g["ebar"] = min(int(e["t"]) for e in eb) if eb else None
        # first contact (knight within 250)
        c = [int(r["t"]) for r in rows if int(r["k250"]) > 0]
        g["contact"] = min(c) if c else None
        g["Tc"] = int(byt[g["contact"]]["T"]) if c else None
        # first turn enemy knights are on the board / within 1000, 800, 500
        seen = [int(r["t"]) for r in rows if int(r["eKnights"]) > 0]
        g["seen"] = min(seen) if seen else None
        for lim in (1100, 1000, 900, 800, 700, 500):
            w = [int(r["t"]) for r in rows if 0 <= float(r["nearK"]) <= lim]
            g["k%d" % lim] = min(w) if w else None
        # pumps of the first tower before she leaves it: turns after t1 touching t1site with a TOWER build on it
        g["pumps"] = None
        g["leave"] = None
        if g["t1"] is not None:
            p = 0
            t = g["t1"] + 1
            while t in byt:
                r = byt[t]
                if r["cmd"] == "B" and r["site"] == g["t1site"] and r["what"] == "TOWER" and r["touch"] == g["t1site"]:
                    p += 1
                    t += 1
                else:
                    break
            g["pumps"] = p
            g["leave"] = t  # first turn she does something else
            g["leaveHp"] = int(byt[t]["nearTHp"]) if t in byt and byt[t]["nearTHp"] not in ("", "-1") else None
            g["leaveK"] = float(byt[t]["nearK"]) if t in byt else None
            g["leaveCmd"] = (byt[t]["cmd"], byt[t]["what"], byt[t]["site"]) if t in byt else None
            g["t1nearK"] = float(byt[g["t1"]]["nearK"]) if g["t1"] in byt else None
        out.append(g)
    return out, turns


def mean(v):
    v = list(v)
    return sum(v) / len(v) if v else float("nan")


def se(v):
    v = list(v)
    n = len(v)
    if n < 2:
        return float("nan")
    m = sum(v) / n
    return math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1) / n)


def boot(vals, fn=mean, n=2000, seed=7):
    rnd = random.Random(seed)
    vals = list(vals)
    k = len(vals)
    res = sorted(fn([vals[rnd.randrange(k)] for _ in range(k)]) for _ in range(n))
    return res[int(0.025 * n)], res[int(0.975 * n)]


def ms(v, d=2):
    v = list(v)
    return ("%." + str(d) + "f +- %." + str(d) + "f (n %d)") % (mean(v), se(v), len(v))
