"""Is the cost of a first contact with one tower the tower count or the wave? The first episode's HP by own towers at the first
contact, stratified by the wave's strength at the contact (knights within 500 and their HP sum) and by the contact turn;
v16 + v17 pooled (540 games) and v17 alone. Also the second tower's HP in the episode.
Usage: python -B -I a11_wavecontrol.py
"""
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
data = {n: C.load(n) for n in ("v17", "v16")}
P = print


def first(v):
    eps = C.episodes(v["rs"])
    if not eps or eps[0][0]["t"] >= 50:
        return None
    e = eps[0]
    r0 = e[0]
    # the wave at its strongest within the first three contact turns (knights still arriving)
    k = max(r["k500"] for r in e[:3])
    hp = max(r["kHpSum500"] for r in e[:3])
    return {"T": r0["T"], "t0": r0["t"], "kd": sum(r["kd"] for r in e), "len": len(e), "k500": k, "hp500": hp, "won": v["won"], "cls": v["cls"],
            "kd50": v["okd"][0] + v["okd"][1]}


for lab, games in (("v17", data["v17"]), ("v16 + v17", data["v16"] + data["v17"])):
    fs = [f for f in (first(v) for v in games) if f is not None]
    P("=" * 100)
    P("%s: %d games with a first contact before turn 50" % (lab, len(fs)))
    for name, key, cuts in (("knights within 500 (max of the first 3 contact turns)", "k500", ((0, 2), (3, 4), (5, 8), (9, 99))),
                            ("their HP sum within 500", "hp500", ((0, 39), (40, 59), (60, 79), (80, 999))),
                            ("first contact turn", "t0", ((0, 21), (22, 25), (26, 30), (31, 49)))):
        P("   by %s: T <= 1 | T == 2 (n, first-episode HP +- 1.96 SE, turns, HP to knights before turn 50, won %%)" % name)
        for lo, hi in cuts:
            a = [f for f in fs if lo <= f[key] <= hi and f["T"] <= 1]
            b = [f for f in fs if lo <= f[key] <= hi and f["T"] == 2]
            cell = lambda x: ("n %3d, %5.2f +- %4.2f HP, %4.1f turns, kd<50 %5.2f, won %3.0f %%" % (
                len(x), C.mean([f["kd"] for f in x]), 1.96 * C.se([f["kd"] for f in x]) if len(x) > 1 else 0, C.mean([f["len"] for f in x]), C.mean([f["kd50"] for f in x]),
                100 * C.mean([f["won"] for f in x]))) if x else "n   0"
            d = (C.mean([f["kd"] for f in a]) - C.mean([f["kd"] for f in b])) if a and b else float("nan")
            P("      %3d-%-3d  %s | %s | T<=1 less T==2: %+.2f HP" % (lo, hi, cell(a), cell(b), d))
    # a stratified difference: weights = the T<=1 games' distribution over the knight-HP strata
    num = den = 0.0
    for lo, hi in ((0, 39), (40, 59), (60, 79), (80, 999)):
        a = [f for f in fs if lo <= f["hp500"] <= hi and f["T"] <= 1]
        b = [f for f in fs if lo <= f["hp500"] <= hi and f["T"] == 2]
        if a and b:
            num += len(a) * (C.mean([f["kd"] for f in a]) - C.mean([f["kd"] for f in b]))
            den += len(a)
    raw = C.mean([f["kd"] for f in fs if f["T"] <= 1]) - C.mean([f["kd"] for f in fs if f["T"] == 2])
    P("   raw difference T<=1 less T==2: %+.2f HP; at equal knight-HP stratum (weighted by the T<=1 games): %+.2f HP" % (raw, num / den))
    P("   the wave met with T <= 1 vs T == 2: knights within 500 %.2f vs %.2f; their HP sum %.1f vs %.1f; contact turn %.1f vs %.1f" % (
        C.mean([f["k500"] for f in fs if f["T"] <= 1]), C.mean([f["k500"] for f in fs if f["T"] == 2]), C.mean([f["hp500"] for f in fs if f["T"] <= 1]),
        C.mean([f["hp500"] for f in fs if f["T"] == 2]), C.mean([f["t0"] for f in fs if f["T"] <= 1]), C.mean([f["t0"] for f in fs if f["T"] == 2])))
