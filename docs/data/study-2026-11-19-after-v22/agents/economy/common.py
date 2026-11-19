"""The economy study's loader: the play's 696 games (play.py) with their sites rebuilt turn by turn (econ_state.py).

games() returns the play's game dicts, each with:
  seed; cls ("giant barracks", "booming", "neither": the inventory's exclusive classes); and per global seat p in (0, 1):
  econ[p] = {"inc", "cap", "nM", "gap", "goldMines", "freeHalf", "freeCov", "nCovGold": per-turn lists (the state before
  the turn: the own mines' summed rate, their summed maximum, their number, maximum less rate, the gold left in them, the
  gold of the free sites on p's half outside the enemy towers' ranges, the same inside an own tower's range, the number of
  such covered free gold sites); "mined": the gold paid turn by turn; "mines": the mines' records (econ_state.replay)}.
  g["us"] is our global seat (g["seat"]), g["them"] the other.
Per-turn hooks for other measures are passed as extra(t, st, g) and their returns collected in g["extra"].
"""
import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.dirname(os.path.dirname(HERE))
_s = importlib.util.spec_from_file_location("v22_play", os.path.join(STUDY, "play.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
_e = importlib.util.spec_from_file_location("econ_state", os.path.join(HERE, "econ_state.py"))
E = importlib.util.module_from_spec(_e)
_e.loader.exec_module(E)

PROBES = {"v20": "replays/study/gold-v20-2026-11-17/probe-v20", "v21": "replays/study/gold-v21-2026-11-18/probe-v21",
          "v22": "replays/study/gold-v22-2026-11-19/probe-v22"}
W, H = 1920, 1000


def cls(g):
    if g["hasgb"]:
        return "giant barracks"
    if g["boom"]:
        return "booming"
    return "neither"


def on_half(p, x, y):
    hx, hy = (0, 0) if p == 0 else (W, H)
    return (x - hx) ** 2 + (y - hy) ** 2 <= (x - (W - hx)) ** 2 + (y - (H - hy)) ** 2


def games(extra=None):
    gs = P.play()
    sd = E.seeds(P.A.VERSIONS)
    evs = {v: E.events(pr) for v, pr in PROBES.items()}
    wvs = {v: E.waves(pr) for v, pr in PROBES.items()}
    for g in gs:
        gid, us = g["gid"], g["seat"]
        g["seed"] = sd[gid]
        g["us"], g["them"] = us, 1 - us
        g["cls"] = cls(g)
        rows = {us: g["ts"], 1 - us: g["op"]}
        ev = {p: evs[g["ver"]].get((gid, p), []) for p in (0, 1)}
        wv = {p: wvs[g["ver"]].get((gid, p), []) for p in (0, 1)}
        g["oev"] = ev[1 - us]
        g["owv"] = wv[1 - us]
        econ = {p: {k: [] for k in ("inc", "cap", "nM", "gap", "goldMines", "freeHalf", "freeCov", "nCovGold")} for p in (0, 1)}
        g["extra"] = []

        def hook(t, st):
            for p in (0, 1):
                e = econ[p]
                inc = cap = nm = gm = 0
                for i in range(24):
                    if st["typ"][i] == "M" and st["own"][i] == p:
                        inc += st["rate"][i]
                        cap += st["maxm"][i]
                        nm += 1
                        gm += st["gold"][i]
                mine_t, foe_t = E.towers_of(st, p), E.towers_of(st, 1 - p)
                fh = fc = nc = 0
                for i in range(24):
                    if st["typ"][i] != "F" or st["gold"][i] <= 0:
                        continue
                    x, y = st["x"][i], st["y"][i]
                    if E.covered(x, y, foe_t):
                        continue
                    if on_half(p, x, y):
                        fh += st["gold"][i]
                    if E.covered(x, y, mine_t):
                        fc += st["gold"][i]
                        nc += 1
                e["inc"].append(inc)
                e["cap"].append(cap)
                e["nM"].append(nm)
                e["gap"].append(cap - inc)
                e["goldMines"].append(gm)
                e["freeHalf"].append(fh)
                e["freeCov"].append(fc)
                e["nCovGold"].append(nc)
            if extra is not None:
                g["extra"].append(extra(t, st, g))
        res = E.replay(g["seed"], rows, ev, wv, hook)
        for p in (0, 1):
            econ[p]["mined"] = res["mined"][p]
            econ[p]["mines"] = res["mines"][p]
        g["econ"] = econ
    return gs


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def ci(xs):
    """mean and the half-width of its 95 % interval (1.96 SD / sqrt n)."""
    xs = [x for x in xs if x is not None]
    n = len(xs)
    if n < 2:
        return (xs[0] if xs else float("nan")), float("nan")
    mu = sum(xs) / n
    sd = math.sqrt(sum((x - mu) ** 2 for x in xs) / (n - 1))
    return mu, 1.96 * sd / math.sqrt(n)


def quart(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return "- / - / -"
    return "%.0f / %.0f / %.0f" % (xs[len(xs) // 4], xs[len(xs) // 2], xs[(3 * len(xs)) // 4])
