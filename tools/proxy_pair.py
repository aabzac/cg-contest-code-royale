"""Pairs the arena replay proxy's rows as policy P2's gate G6 judges a candidate (PV7; docs/local-screen.md, .ai/project.md).

Usage:
  python -I tools/proxy_pair.py gate CSV [CSV ...] --candidate SPEC --control SPEC --measure VERSION
                                [--max-up 0.5] [--max-cover-drop 2] [--max-diverge 0.2] [--min-scripts 100]
                                [--points-per-hp 0.67] [--out SUMMARY.json]
  python -I tools/proxy_pair.py forward CSV [CSV ...] --candidate VERSION --control SPEC --g6 SUMMARY.json
                                [--min-scripts 100] [--out SUMMARY.json]

A csv is written by ./gradlew cgCounter (cr.tools.CgCounter, cr.referee.Counter): one row per recorded game (a script)
and bot, the bot playing our seat against the opponent's recorded lines on the turns cgValidate matched. The candidate
and the control are paired by script; means and 95 % intervals are over scripts, mean +- 1.96 SD / sqrt(scripts). The
measured scripts are the games of one version (the csv's version column, read from the replay's path
arena/<version>/<league>/upload-NN), all of one league; the other scripts are context.

gate     G6 (PV7). --measure is the selected version. On its scripts:
         - the candidate's HP lost to knights on turns 0-49 (kd0 + kd25) less the control's, the mean over scripts, is
           at most --max-up (0.5 HP);
         - the share of contact turns on turns 0-99 with our queen inside an own tower's range (cc / c, pooled over
           the scripts) is at most --max-cover-drop (2 points) below the control's.
         G6 is read only when the opponent's script diverges before turn 50 in fewer than --max-diverge (20 %) of the
         candidate's measured scripts (V2's bar); otherwise it is not read (exit 3) and the record says so.
         Context, not judged: turns 0-99 and 50-99, the contact turns, the divergence by turns 50 and 75, the scripts the
         candidate plays differently from the record, each other version's scripts, and the expected rating step at
         --points-per-hp (0.67) per HP saved on turns 0-99 (an inference on the Gold steps).
forward  The forward check after an upload: --candidate is the uploaded candidate's frozen version, measured on its own
         games (the recorded candidate less the proxy's control, which must be the G6 summary's control). It agrees with
         the G6 summary when the two 95 % intervals of the step on turns 0-49 overlap, and contradicts it otherwise
         (PV7 is then reviewed before the next decision). The G6 summary's sha256 is taken with CRLF read as LF: the
         summary is committed, and a checkout's line endings (core.autocrlf) must not change it. A csv's sha256 is of its
         bytes on disk, as sha256sum prints it (the csvs stay out of Git).

A bot named as the measured version must repeat its record on every measured script (V1: no line differs from the
record and the opponent never diverges); otherwise the proxy is broken and the input invalid. A spec's parameters are
joined by ';' in the csv (current?K=v;K2=v); a ',' in --candidate or --control reads as ';'.
Exit code: 0 when G6 passes (forward: agrees), 1 when it fails (forward: contradicts), 2 when the input is invalid,
3 when G6 is not read.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import sys

Z = 1.96
EPS = 1e-12
PHASES = (0, 25, 50, 75, 100, 150, 200)
SERIES = ("kd", "c", "cc")
INTS = ("lineDiffs", "diverge") + tuple("%s%d" % (k, p) for k in SERIES for p in PHASES)
NEED = ("gid", "version", "league", "bot") + INTS


class Invalid(ValueError):
    pass


def spec(s):
    return s.replace(",", ";")


def load(paths):
    """{(gid, bot): row} over every csv, and the inputs (path, sha256, rows)."""
    rows, inputs = {}, []
    for path in paths:
        with open(path, "rb") as f:
            data = f.read()
        try:
            reader = csv.DictReader(io.StringIO(data.decode("utf-8")))
            missing = [k for k in NEED if k not in (reader.fieldnames or ())]
        except (UnicodeDecodeError, csv.Error) as e:
            raise Invalid("%s: not a cgCounter csv (%s)" % (path, e))
        if missing:
            raise Invalid("%s: not a cgCounter csv (no %s)" % (path, ", ".join(missing)))
        n = 0
        for r in reader:
            key = (r["gid"], r["bot"])
            if key in rows:
                raise Invalid("%s: game %s with bot %s appears twice" % (path, r["gid"], r["bot"]))
            try:
                row = {k: int(r[k]) for k in INTS}
            except (TypeError, ValueError):
                raise Invalid("%s: game %s with bot %s has a non-integer measure" % (path, r["gid"], r["bot"]))
            row.update(gid=r["gid"], version=r["version"], league=r["league"])
            rows[key] = row
            n += 1
        inputs.append({"path": path, "sha256": hashlib.sha256(data).hexdigest(), "rows": n})
    return rows, inputs


def window(r, series, a, b):
    return sum(r["%s%d" % (series, p)] for p in PHASES if a <= p < b)


def interval(values):
    n = len(values)
    mean = sum(values) / n
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1)) if n > 1 else 0.0
    half = Z * sd / math.sqrt(n)
    return {"n": n, "mean": mean, "sd": sd, "lower": mean - half, "upper": mean + half}


def pairs(rows, cand, ctrl):
    """{gid: (candidate's row, control's row)} over the scripts either bot played; each needs both."""
    if cand == ctrl:
        raise Invalid("the candidate and the control are the same spec %r" % cand)
    games = {}
    for (gid, bot), r in rows.items():
        if bot in (cand, ctrl):
            games.setdefault(gid, {})[bot] = r
    if not games:
        raise Invalid("no row of %r or %r; the csv's bots are %s" % (cand, ctrl, sorted({b for _, b in rows})))
    missing = sorted(g for g, d in games.items() if len(d) < 2)
    if missing:
        raise Invalid("%d scripts lack one of %r and %r, e.g. %s" % (len(missing), cand, ctrl, missing[:5]))
    return {g: (d[cand], d[ctrl]) for g, d in games.items()}


def measured(pr, version, min_scripts):
    meas = {g: p for g, p in pr.items() if p[1]["version"] == version}
    if len(meas) < min_scripts:
        raise Invalid("%d scripts of %s, fewer than %d" % (len(meas), version, min_scripts))
    leagues = sorted({p[1]["league"] for p in meas.values()})
    if len(leagues) != 1:
        raise Invalid("the scripts of %s come from several leagues %s; PV7 reads one league" % (version, leagues))
    return meas, leagues[0]


def check_v1(meas, side, name):
    """The bot named as the measured version repeats its record on every one of its scripts."""
    bad = sorted(g for g, p in meas.items() if p[side]["lineDiffs"] != 0 or p[side]["diverge"] >= 0)
    if bad:
        raise Invalid("%s does not repeat its record on %d of its %d scripts (V1), e.g. %s: the proxy is broken"
                      % (name, len(bad), len(meas), bad[:5]))


def cover(rs):
    c = sum(window(r, "c", 0, 100) for r in rs)
    if c == 0:
        raise Invalid("no contact turn on turns 0-99 in the measured scripts")
    return 100.0 * sum(window(r, "cc", 0, 100) for r in rs) / c


def diverged(rs, turn):
    return sum(1 for r in rs if 0 <= r["diverge"] < turn) / len(rs)


def steps(ps):
    ps = list(ps)

    def d(series, a, b):
        return interval([window(c, series, a, b) - window(k, series, a, b) for c, k in ps])
    return {"delta049": d("kd", 0, 50), "delta099": d("kd", 0, 100), "delta5099": d("kd", 50, 100),
            "contact099": d("c", 0, 100)}


def summary(pr, meas, league, cand, ctrl, version):
    rc, rk = [p[0] for p in meas.values()], [p[1] for p in meas.values()]
    out = {"candidate": cand, "control": ctrl, "measure": {"version": version, "league": league, "scripts": len(meas)}}
    out.update(steps(meas.values()))
    out["level"] = {"control kd 0-49": sum(window(r, "kd", 0, 50) for r in rk) / len(rk),
                    "control kd 0-99": sum(window(r, "kd", 0, 100) for r in rk) / len(rk)}
    out["cover"] = {"control": cover(rk), "candidate": cover(rc)}
    out["cover"]["drop"] = out["cover"]["control"] - out["cover"]["candidate"]
    out["diverge"] = {"candidate": {"by50": diverged(rc, 50), "by75": diverged(rc, 75)},
                      "control": {"by50": diverged(rk, 50), "by75": diverged(rk, 75)}}
    out["linesDiffer"] = {"candidate": sum(1 for r in rc if r["lineDiffs"] > 0),
                          "control": sum(1 for r in rk if r["lineDiffs"] > 0)}
    out["context"] = {}
    for v in sorted({p[1]["version"] for p in pr.values()} - {version}):
        ps = [p for p in pr.values() if p[1]["version"] == v]
        s = steps(ps)
        out["context"][v] = {"scripts": len(ps), "delta049": s["delta049"], "delta099": s["delta099"]}
    rest = [p for p in pr.values() if p[1]["version"] != version]
    if rest:
        s = steps(rest)
        out["contextAll"] = {"scripts": len(rest), "delta049": s["delta049"], "delta099": s["delta099"]}
    return out


def gate(rows, args):
    cand, ctrl = spec(args.candidate), spec(args.control)
    pr = pairs(rows, cand, ctrl)
    meas, league = measured(pr, args.measure, args.min_scripts)
    for side, name in ((0, cand), (1, ctrl)):
        if name == args.measure:
            check_v1(meas, side, name)
    out = summary(pr, meas, league, cand, ctrl, args.measure)
    out["expectedPoints"] = -args.points_per_hp * out["delta099"]["mean"]
    out["pointsPerHp"] = args.points_per_hp
    out["read"] = out["diverge"]["candidate"]["by50"] < args.max_diverge - EPS
    out["gates"] = {"delta049 <= %g" % args.max_up: out["delta049"]["mean"] <= args.max_up + EPS,
                    "cover drop <= %g" % args.max_cover_drop: out["cover"]["drop"] <= args.max_cover_drop + EPS}
    out["limits"] = {"maxUp": args.max_up, "maxCoverDrop": args.max_cover_drop, "maxDiverge": args.max_diverge,
                     "minScripts": args.min_scripts}
    out["verdict"] = "unread" if not out["read"] else "pass" if all(out["gates"].values()) else "fail"
    return out


def forward(rows, args):
    cand, ctrl = spec(args.candidate), spec(args.control)
    with open(args.g6, "rb") as f:
        data = f.read()
    try:
        g6 = json.loads(data.decode("utf-8"))
        pred = g6["delta049"]
        g6_ctrl = g6["control"]
        lo, hi = float(pred["lower"]), float(pred["upper"])
    except (ValueError, KeyError, TypeError) as e:
        raise Invalid("%s: not a G6 summary (%s)" % (args.g6, e))
    if g6.get("gate") != "G6":
        raise Invalid("%s: not a G6 summary" % args.g6)
    if g6_ctrl != ctrl:
        raise Invalid("the G6 summary's control is %r, not %r: the forward step needs the same control" % (g6_ctrl, ctrl))
    pr = pairs(rows, cand, ctrl)
    if not any(p[1]["version"] == cand for p in pr.values()):
        raise Invalid("no script of %r: the forward check measures the uploaded candidate on its own games, so --candidate"
                      " is its frozen version" % cand)
    meas, league = measured(pr, cand, args.min_scripts)
    check_v1(meas, 0, cand)
    out = summary(pr, meas, league, cand, ctrl, cand)
    step = out["delta049"]
    out["g6"] = {"path": args.g6, "sha256": hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest(), "candidate": g6.get("candidate"),
                 "measure": g6.get("measure"), "delta049": pred}
    out["agrees"] = not (step["upper"] < lo - EPS or step["lower"] > hi + EPS)
    out["verdict"] = "agrees" if out["agrees"] else "contradicts"
    return out


def fmt(iv, digits=3):
    f = "%%+.%df (95 %%%% CI %%+.%df..%%+.%df)" % (digits, digits, digits)
    return f % (iv["mean"], iv["lower"], iv["upper"])


def report(out):
    for i in out["inputs"]:
        print("input %s sha256 %s: %d rows" % (i["path"], i["sha256"][:12], i["rows"]))
    m = out["measure"]
    print("%s: candidate %s, control %s, measured on the %d %s scripts of %s"
          % (out["mode"], out["candidate"], out["control"], m["scripts"], m["league"], m["version"]))
    print("control's HP to knights: turns 0-49 %.3f, 0-99 %.3f" % (out["level"]["control kd 0-49"], out["level"]["control kd 0-99"]))
    print("candidate less control, HP to knights: turns 0-49 %s; 0-99 %s; 50-99 %s"
          % (fmt(out["delta049"]), fmt(out["delta099"]), fmt(out["delta5099"])))
    print("contact turns 0-99 %s; covered share of contact turns 0-99: control %.2f %%, candidate %.2f %% (drop %+.2f points)"
          % (fmt(out["contact099"]), out["cover"]["control"], out["cover"]["candidate"], out["cover"]["drop"]))
    dv = out["diverge"]
    print("the opponent diverges by turn 50 / 75: with the candidate %.1f / %.1f %%, with the control %.1f / %.1f %%"
          % (100 * dv["candidate"]["by50"], 100 * dv["candidate"]["by75"], 100 * dv["control"]["by50"], 100 * dv["control"]["by75"]))
    print("scripts where lines differ from the record: candidate %d, control %d"
          % (out["linesDiffer"]["candidate"], out["linesDiffer"]["control"]))
    for v, c in out["context"].items():
        print("context %s scripts (%d): turns 0-49 %s; 0-99 %s" % (v, c["scripts"], fmt(c["delta049"]), fmt(c["delta099"])))
    if "contextAll" in out:
        c = out["contextAll"]
        print("context, every other script (%d): turns 0-49 %s; 0-99 %s" % (c["scripts"], fmt(c["delta049"]), fmt(c["delta099"])))
    if out["mode"] == "gate":
        print("expected rating step (context, %.2f points per HP saved on turns 0-99): %+.2f" % (out["pointsPerHp"], out["expectedPoints"]))
        if not out["read"]:
            print("G6 not read: the opponent diverges before turn 50 in %.1f %% of the scripts (limit %.0f %%)"
                  % (100 * dv["candidate"]["by50"], 100 * out["limits"]["maxDiverge"]))
        for name, ok in out["gates"].items():
            print("gate %-20s %s" % (name, "pass" if ok else "FAIL"))
    else:
        g = out["g6"]
        print("G6 reading (%s, candidate %s, on %s): turns 0-49 %s" % (g["path"], g["candidate"], (g["measure"] or {}).get("version"), fmt(g["delta049"])))
    print("verdict: %s" % out["verdict"])


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="mode", required=True)
    g = sub.add_parser("gate")
    g.add_argument("--measure", required=True)
    g.add_argument("--max-up", type=float, default=0.5)
    g.add_argument("--max-cover-drop", type=float, default=2.0)
    g.add_argument("--max-diverge", type=float, default=0.2)
    g.add_argument("--points-per-hp", type=float, default=0.67)
    f = sub.add_parser("forward")
    f.add_argument("--g6", required=True)
    for p in (g, f):
        p.add_argument("csv", nargs="+")
        p.add_argument("--candidate", required=True)
        p.add_argument("--control", required=True)
        p.add_argument("--min-scripts", type=int, default=100)
        p.add_argument("--out")
    args = ap.parse_args(argv)
    try:
        rows, inputs = load(args.csv)
        out = gate(rows, args) if args.mode == "gate" else forward(rows, args)
    except (Invalid, OSError) as e:
        print("invalid: %s" % e)
        return 2
    out = {"mode": args.mode, "policy": "P2", "gate": "G6" if args.mode == "gate" else "G6 forward check", "inputs": inputs, **out}
    report(out)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(out, fh, indent=1)
            fh.write("\n")
    return {"pass": 0, "agrees": 0, "fail": 1, "contradicts": 1, "unread": 3}[out["verdict"]]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
