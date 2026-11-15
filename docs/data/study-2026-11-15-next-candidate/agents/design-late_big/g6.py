"""Designer late_big: one row per v17 giant game with a death (and per lost race with giants): the timeline of the collapse."""
import sys

sys.path.insert(0, "C:/Users/garus/AppData/Local/Temp/claude/6e9fb17ea8b4948e/768d7fbc-6839-4e2a-abe6-921822a7b70e/scratchpad/wf/late")
import load as L  # noqa: E402


def main(ver):
    G = L.load(ver)
    rows = []
    for gid, g in G.items():
        rel = sorted(w["t"] for w in g["wv"] if w["us"] == 0 and w["type"] == "G")
        if not rel:
            continue
        m = g["m"]
        us, op = g["us"], g["op"]
        gb = [e["t"] for e in g["ev"] if e["us"] == 0 and e["event"] == "built" and e["kind"] == "BARRACKS-G"]
        tgb = min(gb) if gb else -1
        lost = sorted(e["t"] for e in g["ev"] if e["us"] == 1 and e["event"] == "lost" and e["kind"] == "TOWER" and e["cause"] == "giant")
        tf = lost[0] if lost else -1
        b2 = sorted(e["t"] for e in g["ev"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "BARRACKS-K")
        tb2 = b2[1] if len(b2) > 1 else -1
        at = lambda t, k, side=us: side[min(max(t, 0), len(side) - 1)][k]  # noqa: E731
        tw_built = sorted(e["t"] for e in g["ev"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "TOWER" and e["cause"] == "free")
        t4 = tw_built[3] if len(tw_built) > 3 else -1
        mines_w = sum(1 for e in g["ev"] if e["us"] == 1 and e["event"] == "built" and e["kind"] == "MINE" and tgb <= e["t"] <= (tf if tf > 0 else tgb + 50))
        ek_w = sum(4 * w["barracks"] for w in g["wv"] if w["us"] == 0 and w["type"] == "K" and tgb <= w["t"] <= (tf if tf > 0 else tgb + 50))
        cls = "death" if m["dead"] else ("kill" if m["kill"] else ("won race" if m["won"] else "lost race"))
        rows.append((cls, gid, m["opp"][:14], m["rating"], m["seat"], tgb, rel[0], len(rel), at(tgb, "T"), at(tgb, "thpSum"), at(rel[0], "T"), tf,
                     at(tf, "T") if tf > 0 else -1, at(tf, "thpSum") if tf > 0 else -1, t4, tb2, mines_w, ek_w, len(lost), len(us),
                     at(rel[0], "hp"), at(rel[0], "hp", op), m["hpEnd"], m["oppHpEnd"], at(rel[0], "income"), at(rel[0], "income", op)))
    rows.sort(key=lambda r: (r[0], r[5]))
    print("=====", ver)
    print("class      gid        opponent       rating seat | gBarr gOrder nG | T@gBarr thp | T@order | 1stLost T thp | tower4 barr2 | mines,eKn in window | lostG | end | hp us/op @order -> end | income us/op @order")
    for r in rows:
        if r[0] in ("death", "lost race"):
            print("%-9s %d %-14s %5.1f %d | %4d %4d %2d | %d %5d | %d | %4d %2d %5d | %4d %4d | %d %3d | %2d | %3d | %3d/%3d -> %3d/%3d | %d/%d" % r)
    # summary: deaths by the turn of the giant barracks
    d = [r for r in rows if r[0] == "death"]
    for lo, hi in ((0, 49), (50, 69), (70, 99), (100, 250)):
        sel = [r for r in rows if lo <= r[5] <= hi]
        dd = [r for r in sel if r[0] == "death"]
        if sel:
            print("giant barracks built on turns %d-%d: games %d, deaths %d, won %d; own towers then %.2f; first tower lost %.0f turns after it (n %d); towers at the first loss %.2f" % (
                lo, hi, len(sel), len(dd), sum(1 for r in sel if r[0] in ("kill", "won race")), L.mean(r[8] for r in sel),
                L.mean(r[11] - r[5] for r in sel if r[11] > 0), sum(1 for r in sel if r[11] > 0), L.mean(r[12] for r in sel if r[11] > 0)))


if __name__ == "__main__":
    main("v17")
