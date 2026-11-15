"""The races of v17 (v16 beside): the first wave on both sides in won races, lost races decided before turn 50 and the others;
the bands below 17, 17-20 and 22+; the opponents we lose to more than the rating expects.
Usage: python -B -I a7_firstwave.py
"""
import math
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
data = {n: C.load(n) for n in ("v17", "v16")}
P = print
SCALE, RATING = C.scale_and_ratings()


def first_contact(rows):
    for r in rows:
        if r["k250"] > 0:
            return r
    return None


def features(v):
    f = {}
    fo = first_contact(v["rs"])
    fe = first_contact(v["ts"])
    f["oFirstT"] = fo["t"] if fo else None
    f["oTatContact"] = fo["T"] if fo else None
    f["oCovAtContact"] = fo["towersCov"] if fo else None
    f["eFirstT"] = fe["t"] if fe else None
    f["eTatContact"] = fe["T"] if fe else None
    f["eCovAtContact"] = fe["towersCov"] if fe else None
    eps = C.episodes(v["rs"])
    f["oFirstEpHp"] = sum(r["kd"] for r in eps[0]) if eps else 0
    f["oFirstEpLen"] = len(eps[0]) if eps else 0
    eps_e = C.episodes(v["ts"])
    f["eFirstEpHp"] = sum(r["kd"] for r in eps_e[0]) if eps_e else 0
    ok = sorted((w for w in v["waves"] if w["us"] == 1 and w["type"] == "K"), key=lambda w: w["t"])
    ek = sorted((w for w in v["waves"] if w["us"] == 0 and w["type"] == "K"), key=lambda w: w["t"])
    f["oRelT"] = ok[0]["t"] if ok else None
    f["oRelDist"] = ok[0]["dist"] if ok else None
    f["eRelT"] = ek[0]["t"] if ek else None
    f["eRelDist"] = ek[0]["dist"] if ek else None
    f["oRel50"] = sum(1 for w in ok if w["t"] < 50)
    f["eRel50"] = sum(1 for w in ek if w["t"] < 50)
    f["oKd50"] = v["okd"][0] + v["okd"][1]
    f["eKd50"] = v["ekd"][0] + v["ekd"][1]
    # contact turns before turn 50 and HP a contact turn
    f["oContact50"] = sum(1 for r in v["rs"] if r["t"] < 50 and r["k250"] > 0)
    f["eContact50"] = sum(1 for r in v["ts"] if r["t"] < 50 and r["k250"] > 0)
    # towers at turn 30 and 40
    for t in (25, 30, 40):
        f["oT%d" % t] = v["at"][t]["T"] if t in v["at"] else None
        f["eT%d" % t] = v["th"][t]["T"] if t in v["th"] else None
    f["eMines30"] = v["th"][30]["M"] if 30 in v["th"] else None
    f["oMines30"] = v["at"][30]["M"] if 30 in v["at"] else None
    return f


def show(label, gs):
    fs = [features(v) for v in gs]
    m = lambda k: C.mean([f[k] for f in fs])
    P("   %-34s n %3d | their 1st release t%.1f from %4.0f, %.2f before t50; our 1st contact t%.1f with T %.2f (T<=1: %2.0f %%), cover %.2f; our 1st episode %.1f HP; our kd<50 %.1f on %.1f contact turns"
      % (label, len(gs), m("eRelT"), m("eRelDist"), m("eRel50"), m("oFirstT"), m("oTatContact"), 100 * C.mean([f["oTatContact"] <= 1 for f in fs if f["oTatContact"] is not None]),
         m("oCovAtContact"), m("oFirstEpHp"), m("oKd50"), m("oContact50")))
    P("   %-34s       | our 1st release t%.1f from %4.0f, %.2f before t50; their 1st contact t%.1f with T %.2f (T<=1: %2.0f %%), cover %.2f; their 1st episode %.1f HP; their kd<50 %.1f on %.1f contact turns; towers at t30 ours %.2f theirs %.2f"
      % ("", m("oRelT"), m("oRelDist"), m("oRel50"), m("eFirstT"), m("eTatContact"), 100 * C.mean([f["eTatContact"] <= 1 for f in fs if f["eTatContact"] is not None]),
         m("eCovAtContact"), m("eFirstEpHp"), m("eKd50"), m("eContact50"), m("oT30"), m("eT30")))


for n in ("v17", "v16"):
    games = data[n]
    r_fit, info = C.fit_rating(games, SCALE)
    pt = SCALE / info
    for v in games:
        v["p"] = 1 / (1 + math.exp(-(r_fit - v["rating"]) / SCALE))
        d50 = -(v["at"][49]["hpAfter"] - v["th"][49]["hpAfter"]) if 49 in v["at"] and 49 in v["th"] else None
        v["d50"] = d50
        v["early"] = v["cls"] == "lost race" and v["tOpen"] is not None and v["tOpen"] < 50
    P("=" * 110)
    P("%s: the first wave on both sides" % n)
    show("won races", [v for v in games if v["cls"] == "won race"])
    show("lost races, gap opens < turn 50", [v for v in games if v["early"]])
    show("lost races, gap opens later", [v for v in games if v["cls"] == "lost race" and not v["early"]])
    show("won kills", [v for v in games if v["cls"] == "won kill"])
    show("deaths", [v for v in games if v["cls"] == "lost death"])
    show("all games", games)
    P("   our first contact by own towers (all games): " + "; ".join(
        "T=%s: n %d, 1st episode %.1f HP, kd<50 %.1f, won %.0f %% (expected %.0f %%)" % (
            lab, len(gs), C.mean([features(v)["oFirstEpHp"] for v in gs]), C.mean([v["okd"][0] + v["okd"][1] for v in gs]), 100 * C.mean([v["won"] for v in gs]),
            100 * C.mean([v["p"] for v in gs]))
        for lab, gs in (("<=1", [v for v in games if (features(v)["oTatContact"] or 0) <= 1 and features(v)["oFirstT"] is not None]),
                        ("2", [v for v in games if features(v)["oTatContact"] == 2]), (">=3", [v for v in games if (features(v)["oTatContact"] or 0) >= 3]))))
    P("   race result by the HP gap after turn 49 (races only): " + "; ".join(
        "%s: n %d, won %d (%.0f %%)" % (lab, len(gs), sum(v["won"] for v in gs), 100 * C.mean([v["won"] for v in gs]) if gs else 0)
        for lab, gs in (("behind by 10+", [v for v in games if v["how"] == "race" and v["d50"] >= 10]),
                        ("behind 4..9", [v for v in games if v["how"] == "race" and 4 <= v["d50"] <= 9]),
                        ("behind 1..3", [v for v in games if v["how"] == "race" and 1 <= v["d50"] <= 3]),
                        ("level", [v for v in games if v["how"] == "race" and v["d50"] == 0]),
                        ("ahead 1..3", [v for v in games if v["how"] == "race" and -3 <= v["d50"] <= -1]),
                        ("ahead 4..9", [v for v in games if v["how"] == "race" and -9 <= v["d50"] <= -4]),
                        ("ahead 10+", [v for v in games if v["how"] == "race" and v["d50"] <= -10]))))
    P("   all games by the HP gap after turn 49: " + "; ".join(
        "%s: n %d, won %.0f %%, died %.0f %%" % (lab, len(gs), 100 * C.mean([v["won"] for v in gs]) if gs else 0, 100 * C.mean([v["died"] for v in gs]) if gs else 0)
        for lab, gs in (("behind by 10+", [v for v in games if v["d50"] is not None and v["d50"] >= 10]),
                        ("behind 1..9", [v for v in games if v["d50"] is not None and 1 <= v["d50"] <= 9]),
                        ("level", [v for v in games if v["d50"] == 0]),
                        ("ahead 1..9", [v for v in games if v["d50"] is not None and -9 <= v["d50"] <= -1]),
                        ("ahead 10+", [v for v in games if v["d50"] is not None and v["d50"] <= -10]))))
    # after turn 50 in races: do we close or lose ground?
    races = [v for v in games if v["how"] == "race"]
    P("   races: HP change of the gap from turn 50 to the end (ours - theirs): mean %+.2f (lost races %+.2f, won races %+.2f); ours kd after 50 %.1f, theirs %.1f" % (
        C.mean([v["final"] + v["d50"] for v in races]), C.mean([v["final"] + v["d50"] for v in races if not v["won"]]), C.mean([v["final"] + v["d50"] for v in races if v["won"]]),
        C.mean([sum(v["okd"][2:]) for v in races]), C.mean([sum(v["ekd"][2:]) for v in races])))

    P("%s: bands" % n)
    for b, _, _ in C.BANDS:
        gs = [v for v in games if C.band(v["rating"]) == b]
        lr = [v for v in gs if v["cls"] == "lost race"]
        P("   %-6s n %3d: kd<50 ours %.1f theirs %.1f; kd 50+ ours %.1f theirs %.1f; lost races %d: early (tOpen<50) %d; margins %s" % (
            b, len(gs), C.mean([v["okd"][0] + v["okd"][1] for v in gs]), C.mean([v["ekd"][0] + v["ekd"][1] for v in gs]), C.mean([sum(v["okd"][2:]) for v in gs]),
            C.mean([sum(v["ekd"][2:]) for v in gs]), len(lr), sum(v["early"] for v in lr), sorted(-v["final"] for v in lr)))
        show("  band %s, all games" % b, gs)

    P("%s: opponents met 3+ times: games, won, expected (diff); deaths, lost races; rating" % n)
    by = defaultdict(list)
    for v in games:
        by[v["opp"]].append(v)
    rows = []
    for k, gs in by.items():
        if len(gs) >= 3:
            rows.append((sum(v["won"] for v in gs) - sum(v["p"] for v in gs), k, gs))
    for d, k, gs in sorted(rows)[:14]:
        P("   %-28s %2d games, won %2d, expected %4.1f (%+.1f); deaths %d, lost races %d; rating %.2f; giants in %d" % (
            (k or "?")[:28], len(gs), sum(v["won"] for v in gs), sum(v["p"] for v in gs), d, sum(v["cls"] == "lost death" for v in gs), sum(v["cls"] == "lost race" for v in gs),
            C.mean([v["rating"] for v in gs]), sum(1 for v in gs if max(r["eGiants"] for r in v["rs"]) > 0)))
    P("   ... and the best:")
    for d, k, gs in sorted(rows)[-6:]:
        P("   %-28s %2d games, won %2d, expected %4.1f (%+.1f); rating %.2f" % ((k or "?")[:28], len(gs), sum(v["won"] for v in gs), sum(v["p"] for v in gs), d, C.mean([v["rating"] for v in gs])))

    if n == "v17":
        P("v17: every loss to an opponent rated below 20 (below 17 first)")
        for v in sorted([v for v in games if not v["won"] and v["rating"] < 20], key=lambda v: v["rating"]):
            f = features(v)
            a100, e100 = v["at"].get(100), v["th"].get(100)
            P("   %d %-18s %5.2f s%d %-10s hp %3d end %3d:%3d tOpen %s | 1st contact t%s T%s ep %d HP | kd ours %s theirs %s | t100 T %s|%s inc %s|%s | giants %s" % (
                v["gid"], (v["opp"] or "?")[:18], v["rating"], v["seat"], v["cls"], v["start"], v["rs"][-1]["hpAfter"], v["ts"][-1]["hpAfter"], v["tOpen"], f["oFirstT"], f["oTatContact"],
                f["oFirstEpHp"], " ".join("%d" % x for x in v["okd"]), " ".join("%d" % x for x in v["ekd"]), a100["T"] if a100 else "-", e100["T"] if e100 else "-",
                a100["income"] if a100 else "-", e100["income"] if e100 else "-", "y" if max(r["eGiants"] for r in v["rs"]) > 0 else "n"))
        P("v17: every lost race against 22+")
        for v in sorted([v for v in games if v["cls"] == "lost race" and v["rating"] >= 22], key=lambda v: -v["final"]):
            f = features(v)
            P("   %d %-18s %5.2f s%d hp %3d end %3d:%3d tOpen %s | 1st contact t%s T%s ep %d HP; their 1st contact t%s T%s ep %d HP | kd ours %s theirs %s | giants %s" % (
                v["gid"], (v["opp"] or "?")[:18], v["rating"], v["seat"], v["start"], v["rs"][-1]["hpAfter"], v["ts"][-1]["hpAfter"], v["tOpen"], f["oFirstT"], f["oTatContact"],
                f["oFirstEpHp"], f["eFirstT"], f["eTatContact"], f["eFirstEpHp"], " ".join("%d" % x for x in v["okd"]), " ".join("%d" % x for x in v["ekd"]),
                "y" if max(r["eGiants"] for r in v["rs"]) > 0 else "n"))
