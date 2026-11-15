"""Skeptic's recomputation 1: arena probe classes (v17, v16), results at equal rating, tower timing vs contact timing."""
import csv, json, math, os, random
from collections import defaultdict, Counter
import numpy as np

MAIN = "C:/Disk_D/Programming/CG/cg-contest-code-royale"
WT = MAIN + "/.claude/worktrees/next-bot-strategy-candidate-f6620f"
STUDY = MAIN + "/replays/study/gold-v17-2026-11-14"
MAN = {"v17": ["6882833", "6882862", "6882887"], "v16": ["6881398", "6881967", "6882053"]}


def results(ver):
    out = {}
    for a in MAN[ver]:
        d = json.load(open(WT + "/docs/data/arena-%s-games-2026-11-14.json" % a))
        for g in d["games"]:
            seat = g["seat"]
            ranks = g["ranks"]
            win = 1.0 if ranks[seat] < ranks[1 - seat] else (0.0 if ranks[seat] > ranks[1 - seat] else 0.5)
            out[str(g["gameId"])] = (win, g["opponent"]["ratingAtFetch"], g["opponent"]["pseudo"], seat)
    return out


def table(ver):
    d = STUDY + "/probe-" + ver
    rows = defaultdict(list)
    with open(d + "/turns.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["us"] == "1":
                rows[r["gid"]].append(r)
    ev = defaultdict(list)
    seen = set()
    with open(d + "/events.csv", newline="") as f:
        for r in csv.DictReader(f):
            k = (r["gid"], r["us"], r["t"], r["event"], r["kind"], r["site"])
            if k in seen:
                continue
            seen.add(k)
            ev[(r["gid"], r["us"])].append(r)
    res = results(ver)
    G = []
    for gid, rs in rows.items():
        rs.sort(key=lambda r: int(r["t"]))
        g = {"gid": gid, "ver": ver}
        g["kd049"] = sum(int(r["kd"]) for r in rs if int(r["t"]) < 50)
        g["kd5099"] = sum(int(r["kd"]) for r in rs if 50 <= int(r["t"]) < 100)
        c = [int(r["t"]) for r in rs if int(r["k250"]) > 0]
        g["contact"] = min(c) if c else None
        byt = {int(r["t"]): r for r in rs}
        g["Tc"] = int(byt[g["contact"]]["T"]) if c else None
        b = sorted([e for e in ev[(gid, "1")] if e["event"] == "built"], key=lambda e: int(e["t"]))
        g["order"] = "".join(e["kind"][0] for e in b[:4])
        tw = [e for e in b if e["kind"] == "TOWER"]
        g["t1"] = int(tw[0]["t"]) if tw else None
        g["t2"] = int(tw[1]["t"]) if len(tw) > 1 else None
        mn = [e for e in b if e["kind"] == "MINE"]
        g["m3"] = int(mn[2]["t"]) if len(mn) > 2 else None
        g["inc30"] = int(byt[30]["income"]) if 30 in byt else None
        g["inc100"] = int(byt[100]["income"]) if 100 in byt else None
        g["last"] = max(byt)
        g["hpEnd"] = int(rs[-1]["hpAfter"])
        if gid in res:
            g["win"], g["opp"], g["oppName"], g["seat"] = res[gid]
        G.append(g)
    return G


def mse(v):
    v = np.array(list(v), float)
    if len(v) == 0:
        return "nan (n 0)"
    return "%.2f +- %.2f (n %d)" % (v.mean(), v.std(ddof=1) / math.sqrt(len(v)) if len(v) > 1 else float("nan"), len(v))


def logit(X, y, names):
    X = np.array(X, float)
    y = np.array(y, float)
    b = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ b))
        W = p * (1 - p)
        H = X.T @ (X * W[:, None])
        g = X.T @ (y - p)
        step = np.linalg.solve(H, g)
        b += step
        if np.abs(step).max() < 1e-9:
            break
    cov = np.linalg.inv(H)
    return {n: (b[i], math.sqrt(cov[i, i])) for i, n in enumerate(names)}


def ols(X, y, names):
    X = np.array(X, float)
    y = np.array(y, float)
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    s2 = (r @ r) / (len(y) - X.shape[1])
    cov = s2 * np.linalg.inv(X.T @ X)
    return {n: (b[i], math.sqrt(cov[i, i])) for i, n in enumerate(names)}


def show(d):
    return " ; ".join("%s %.3f +- %.3f" % (k, v[0], v[1]) for k, v in d.items())


ALL = {}
for ver in ("v17", "v16"):
    G = table(ver)
    ALL[ver] = G
    print("=== arena %s: %d games, %d with result ===" % (ver, len(G), sum(1 for g in G if "win" in g)))
    print(" kd0-49 %s ; kd50-99 %s" % (mse(g["kd049"] for g in G), mse(g["kd5099"] for g in G)))
    one = [g for g in G if g["contact"] is not None and g["contact"] < 50 and g["Tc"] <= 1]
    two = [g for g in G if g["contact"] is not None and g["contact"] < 50 and g["Tc"] >= 2]
    print(" contact<50 with <=1 tower: n %d kd %s won %.1f%% contact %.1f | with 2+: n %d kd %s won %.1f%% contact %.1f" % (
        len(one), mse(g["kd049"] for g in one), 100 * np.mean([g["win"] for g in one]), np.mean([g["contact"] for g in one]),
        len(two), mse(g["kd049"] for g in two), 100 * np.mean([g["win"] for g in two]), np.mean([g["contact"] for g in two])))
    # contact-turn distribution and t2 distribution
    cs = [g["contact"] for g in G if g["contact"] is not None and g["contact"] < 50]
    t2 = [g["t2"] for g in G if g["t2"] is not None]
    print(" contact turn: mean %.1f sd %.1f ; t2: mean %.1f sd %.1f ; quantiles t2 %s" % (
        np.mean(cs), np.std(cs), np.mean(t2), np.std(t2), np.percentile(t2, [5, 25, 50, 75, 95])))
    # lead = contact - t2 : histogram
    lead = Counter()
    for g in G:
        if g["contact"] is not None and g["contact"] < 50 and g["t2"] is not None:
            lead[max(-6, min(8, g["contact"] - g["t2"]))] += 1
    print(" lead (contact - t2), clipped to -6..8:", sorted(lead.items()))
    # kd049 by lead value
    by = defaultdict(list)
    for g in G:
        if g["contact"] is not None and g["contact"] < 50 and g["t2"] is not None:
            by[max(-6, min(8, g["contact"] - g["t2"]))].append(g["kd049"])
    print(" kd0-49 by lead:", " | ".join("%d: %.1f (n %d)" % (k, np.mean(v), len(v)) for k, v in sorted(by.items())))
    # two-turn shift model on kd049: each game takes the mean kd of games with lead+2 (cells pooled) -- a class-shift upper frame
    cell = {k: np.mean(v) for k, v in by.items()}
    sh = []
    for g in G:
        if g["contact"] is not None and g["contact"] < 50 and g["t2"] is not None:
            l = max(-6, min(8, g["contact"] - g["t2"]))
            l2 = min(8, l + 2)
            sh.append(cell[l2] - cell[l])
        else:
            sh.append(0.0)
    print(" naive 2-turn class shift of kd0-49 (every game, cell means): %.2f a game" % np.mean(sh))
    # OLS kd049 ~ contact + t2 (games with contact < 50)
    S = [g for g in G if g["contact"] is not None and g["contact"] < 50 and g["t2"] is not None]
    print(" OLS kd0-49 ~ 1 + contact + t2:", show(ols([[1, g["contact"] - 25, g["t2"] - 24] for g in S], [g["kd049"] for g in S], ["c", "contact", "t2"])))
    print(" OLS kd0-49 ~ 1 + contact + t2 + MMBM:", show(ols([[1, g["contact"] - 25, g["t2"] - 24, 1.0 if g["order"] == "MMBM" else 0.0] for g in S], [g["kd049"] for g in S], ["c", "contact", "t2", "MMBM"])))
    S = [g for g in S if "win" in g and g["win"] != 0.5]
    print(" logit win ~ 1 + rating + contact + t2:", show(logit([[1, g["opp"] - 21, g["contact"] - 25, g["t2"] - 24] for g in S], [g["win"] for g in S], ["c", "rating", "contact", "t2"])))
    print(" logit win ~ 1 + rating + lead:", show(logit([[1, g["opp"] - 21, g["contact"] - g["t2"]] for g in S], [g["win"] for g in S], ["c", "rating", "lead"])))
    # MMBM
    for o in ("MMBT", "MMBM"):
        S2 = [g for g in G if g["order"] == o and "win" in g]
        print(" order %s n %d won %.1f%% opp %.2f kd0-49 %s contact %.1f inc30 %.2f inc100 %.2f t1 %.1f t2 %.1f m3 %s" % (
            o, len(S2), 100 * np.mean([g["win"] for g in S2]), np.mean([g["opp"] for g in S2]), mse(g["kd049"] for g in S2),
            np.mean([g["contact"] for g in S2 if g["contact"] is not None]),
            np.mean([g["inc30"] for g in S2 if g["inc30"] is not None]), np.mean([g["inc100"] for g in S2 if g["inc100"] is not None]),
            np.mean([g["t1"] for g in S2 if g["t1"] is not None]), np.mean([g["t2"] for g in S2 if g["t2"] is not None]),
            "%.1f" % np.mean([g["m3"] for g in S2 if g["m3"] is not None]) if any(g["m3"] is not None for g in S2) else "-"))
    S3 = [g for g in G if "win" in g and g["order"] in ("MMBT", "MMBM")]
    print(" logit win ~ 1 + rating + MMBM:", show(logit([[1, g["opp"] - 21, 1.0 if g["order"] == "MMBM" else 0.0] for g in S3], [g["win"] for g in S3], ["c", "rating", "MMBM"])))
    print(" logit win ~ 1 + rating + kd0-49:", show(logit([[1, g["opp"] - 21, g["kd049"]] for g in S3], [g["win"] for g in S3], ["c", "rating", "kd049"])))
    print()

P = [g for v in ALL for g in ALL[v] if "win" in g and g["order"] in ("MMBT", "MMBM")]
print("pooled v16+v17: MMBM n %d won %.1f%% ; MMBT n %d won %.1f%%" % (
    sum(1 for g in P if g["order"] == "MMBM"), 100 * np.mean([g["win"] for g in P if g["order"] == "MMBM"]),
    sum(1 for g in P if g["order"] == "MMBT"), 100 * np.mean([g["win"] for g in P if g["order"] == "MMBT"])))
print(" logit win ~ 1 + rating + v17 + MMBM:", show(logit([[1, g["opp"] - 21, 1.0 if g["ver"] == "v17" else 0.0, 1.0 if g["order"] == "MMBM" else 0.0] for g in P], [g["win"] for g in P], ["c", "rating", "v17", "MMBM"])))
