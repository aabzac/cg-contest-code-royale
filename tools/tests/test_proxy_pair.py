"""Offline tests of tools/proxy_pair.py (the replay proxy's rows paired as gate G6 of policy P2, PV7).

Run: python -B -I -m unittest discover -s tools/tests -p "test_*.py"   (no network)
"""
import contextlib
import csv
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import proxy_pair  # noqa: E402

# cr.tools.CgCounter.HEADER, as the proxy writes it.
HEADER = ("gid,version,league,upload,seat,opp,seed,validated,recordTurns,bot,turns,end,lineDiffs,firstLineDiff,"
          "diverge,divergeWhat,oppQueenMoved,kd0,kd25,kd50,kd75,kd100,kd150,kd200,td0,td25,td50,td75,td100,td150,td200,"
          "c0,c25,c50,c75,c100,c150,c200,dealt0,dealt25,dealt50,dealt75,dealt100,dealt150,dealt200,kdClean0,kdClean25,kdClean50,"
          "kdClean75,kdClean100,kdClean150,kdClean200,cc0,cc25,cc50,cc75,cc100,cc150,cc200,hp25,hp50,hp75,hp100,hp150,hp200,"
          "firstContact,towersAtContact,firstRelease,releaseDist,hpEnd,oppHpEnd,winner").split(",")


def row(gid, version, bot, kd, contact, covered, line_diffs=0, diverge=-1, league="gold"):
    """kd, contact and covered: the values of the phases 0, 25, 50, 75 (the later phases 0)."""
    r = {k: "0" for k in HEADER}
    r.update(gid=str(gid), version=version, league=league, upload="01", opp="someone", end="OVER", bot=bot, divergeWhat="",
             lineDiffs=str(line_diffs), firstLineDiff="-1" if line_diffs == 0 else "30", diverge=str(diverge))
    for name, values in (("kd", kd), ("c", contact), ("cc", covered)):
        for p, v in zip((0, 25, 50, 75), values):
            r["%s%d" % (name, p)] = str(v)
    return r


def scripts(version, deltas, cand="cand", ctrl="ctrl", start=0, v1=None, cand_cover=10, ctrl_cover=10,
            diverge=lambda i: -1, league="gold", later=0):
    """One script per delta: the candidate's HP to knights on turns 25-49 is the control's plus the delta, on 50-74 plus
    later. Each bot has 10 contact turns on turns 25-49, *_cover of them covered. v1 names the bot that repeats its
    record (lineDiffs 0, no divergence); the other one's lines differ."""
    rows = []
    for i, d in enumerate(deltas):
        base = 6 + i % 3
        for bot, extra, cov, div in ((ctrl, 0, ctrl_cover, -1), (cand, d, cand_cover, diverge(i))):
            rec = bot == v1
            rows.append(row(start + i, version, bot, kd=(2, base + extra, 1 + (later if bot == cand else 0), 1),
                            contact=(0, 10, 0, 0), covered=(0, cov, 0, 0), line_diffs=0 if rec else 1,
                            diverge=-1 if rec else div, league=league))
    return rows


class ProxyPairTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def csv(self, rows, name="proxy.csv", header=HEADER):
        p = os.path.join(self.dir.name, name)
        with open(p, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=header, extrasaction="ignore", lineterminator="\r\n")
            w.writeheader()
            w.writerows(rows)
        return p

    def run_main(self, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = proxy_pair.main([str(a) for a in argv])
        return code, buf.getvalue()

    def gate(self, path, cand="cand", ctrl="v17", measure="v17", *extra, out=None):
        args = ["gate", path, "--candidate", cand, "--control", ctrl, "--measure", measure] + list(extra)
        if out:
            args += ["--out", out]
        return self.run_main(*args)

    def summary(self, path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def test_g6_passes_when_the_candidate_saves_hp(self):
        rows = scripts("v17", [-1, -2] * 60, cand="current?KITE_SIM=3", ctrl="v17", v1="v17")
        rows += scripts("v16", [-1] * 40, cand="current?KITE_SIM=3", ctrl="v17", start=1000)
        out = os.path.join(self.dir.name, "g6.json")
        code, text = self.gate(self.csv(rows), "current?KITE_SIM=3", out=out)
        self.assertEqual(code, 0, text)
        s = self.summary(out)
        self.assertEqual((s["gate"], s["policy"], s["verdict"]), ("G6", "P2", "pass"))
        self.assertEqual(s["measure"], {"version": "v17", "league": "gold", "scripts": 120})
        self.assertAlmostEqual(s["delta049"]["mean"], -1.5)
        self.assertLess(s["delta049"]["upper"], 0)
        self.assertAlmostEqual(s["delta099"]["mean"], -1.5)
        self.assertAlmostEqual(s["expectedPoints"], 0.67 * 1.5)
        self.assertEqual(s["linesDiffer"], {"candidate": 120, "control": 0})
        self.assertEqual(s["context"]["v16"]["scripts"], 40)
        self.assertAlmostEqual(s["context"]["v16"]["delta049"]["mean"], -1.0)
        self.assertAlmostEqual(s["contextAll"]["delta049"]["mean"], -1.0)
        self.assertAlmostEqual(s["level"]["control kd 0-49"], 2 + 7)

    def test_the_margin_is_on_the_mean_and_inclusive(self):
        code, text = self.gate(self.csv(scripts("v17", [0, 1] * 60, ctrl="v17", v1="v17")))
        self.assertEqual(code, 0, text)
        code, text = self.gate(self.csv(scripts("v17", [0, 1, 1, 0, 1] * 24, ctrl="v17", v1="v17")))
        self.assertEqual(code, 1, text)
        self.assertRegex(text, r"gate delta049 <= 0\.5 +FAIL")
        code, text = self.gate(self.csv(scripts("v17", [0, 1, 1, 0, 1] * 24, ctrl="v17", v1="v17")), "cand", "v17", "v17",
                               "--max-up", "0.6")
        self.assertEqual(code, 0, text)

    def test_hp_after_turn_50_is_context(self):
        code, text = self.gate(self.csv(scripts("v17", [0] * 120, ctrl="v17", v1="v17", later=3)), out=os.path.join(self.dir.name, "s.json"))
        self.assertEqual(code, 0, text)
        s = self.summary(os.path.join(self.dir.name, "s.json"))
        self.assertAlmostEqual(s["delta5099"]["mean"], 3.0)
        self.assertAlmostEqual(s["expectedPoints"], -0.67 * 3)

    def test_the_cover_tripwire(self):
        code, text = self.gate(self.csv(scripts("v17", [-1] * 120, ctrl="v17", v1="v17", cand_cover=7)))
        self.assertEqual(code, 1, text)
        self.assertIn("drop +30.00 points", text)
        rows = scripts("v17", [-1] * 120, ctrl="v17", v1="v17")
        for r in rows[1:40:2]:
            r["cc25"] = "9"
        code, text = self.gate(self.csv(rows))
        self.assertEqual(code, 0, text)
        self.assertIn("drop +1.67 points", text)

    def test_g6_is_not_read_when_the_opponent_diverges_before_turn_50(self):
        out = os.path.join(self.dir.name, "g6.json")
        early = scripts("v17", [-1] * 100, ctrl="v17", v1="v17", diverge=lambda i: 30 if i < 20 else -1)
        code, text = self.gate(self.csv(early), out=out)
        self.assertEqual(code, 3, text)
        self.assertEqual(self.summary(out)["verdict"], "unread")
        self.assertIn("G6 not read", text)
        almost = scripts("v17", [-1] * 100, ctrl="v17", v1="v17", diverge=lambda i: 30 if i < 19 else 60)
        code, text = self.gate(self.csv(almost))
        self.assertEqual(code, 0, text)
        self.assertIn("by turn 50 / 75: with the candidate 19.0 / 100.0 %", text)

    def test_a_bot_named_as_the_measured_version_repeats_its_record(self):
        rows = scripts("v17", [-1] * 120, ctrl="v17", v1="v17")
        rows[0]["lineDiffs"] = "2"
        code, text = self.gate(self.csv(rows))
        self.assertEqual(code, 2, text)
        self.assertIn("V1", text)
        rows = scripts("v17", [-1] * 120, ctrl="v17", v1="v17")
        rows[2]["diverge"] = "40"
        self.assertEqual(self.gate(self.csv(rows))[0], 2)
        # A control that is not the measured version is a counterfactual: its lines may differ.
        rows = scripts("v16", [-1] * 120, ctrl="v17")
        self.assertEqual(self.gate(self.csv(rows), measure="v16")[0], 0)

    def test_inconsistent_inputs_are_refused(self):
        good = scripts("v17", [-1] * 120, ctrl="v17", v1="v17")
        self.assertEqual(self.gate(self.csv(good[:-1]))[0], 2)  # the last script lacks the candidate
        a, b = self.csv(good, "a.csv"), self.csv(good[:2], "b.csv")
        code, text = self.run_main("gate", a, b, "--candidate", "cand", "--control", "v17", "--measure", "v17")
        self.assertEqual(code, 2, text)
        self.assertIn("appears twice", text)
        self.assertEqual(self.gate(self.csv(good[:198]))[0], 2)  # 99 scripts
        self.assertEqual(self.gate(self.csv(good[:198]), "cand", "v17", "v17", "--min-scripts", "99")[0], 0)
        mixed = scripts("v17", [-1] * 100, ctrl="v17", v1="v17") + scripts("v17", [-1] * 20, ctrl="v17", v1="v17", start=500, league="silver")
        code, text = self.gate(self.csv(mixed))
        self.assertEqual(code, 2, text)
        self.assertIn("several leagues", text)
        self.assertEqual(self.gate(self.csv(good, header=[h for h in HEADER if h != "cc25"]))[0], 2)
        self.assertEqual(self.gate(self.csv(good), "v17")[0], 2)  # the candidate is the control
        self.assertEqual(self.gate(self.csv(good), "nobody")[0], 2)
        bad = scripts("v17", [-1] * 120, ctrl="v17", v1="v17")
        bad[5]["kd25"] = "x"
        self.assertEqual(self.gate(self.csv(bad))[0], 2)

    def test_a_comma_in_a_spec_reads_as_a_semicolon(self):
        rows = scripts("v17", [-1] * 120, cand="current?A=1;B=2", ctrl="v17", v1="v17")
        code, text = self.gate(self.csv(rows), "current?A=1,B=2")
        self.assertEqual(code, 0, text)
        self.assertIn("candidate current?A=1;B=2", text)

    def test_the_summary_names_its_inputs(self):
        p = self.csv(scripts("v17", [-1] * 120, ctrl="v17", v1="v17"))
        out = os.path.join(self.dir.name, "g6.json")
        self.gate(p, out=out)
        s = self.summary(out)
        with open(p, "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()
        self.assertEqual(s["inputs"], [{"path": p, "sha256": sha, "rows": 240}])
        self.assertEqual(s["limits"], {"maxUp": 0.5, "maxCoverDrop": 2.0, "maxDiverge": 0.2, "minScripts": 100})

    def test_the_forward_check(self):
        g6 = os.path.join(self.dir.name, "g6.json")
        code, _ = self.gate(self.csv(scripts("v17", [0, -3] * 60, cand="current?X=1", ctrl="v17", v1="v17"), "g6.csv"),
                            "current?X=1", out=g6)
        self.assertEqual(code, 0)  # -1.5 (-1.77..-1.23)

        def forward(deltas, ctrl="v17", cand="v18", version="v18"):
            p = self.csv(scripts(version, deltas, cand=cand, ctrl=ctrl, v1=cand), "fw.csv")
            out = os.path.join(self.dir.name, "fw.json")
            code, text = self.run_main("forward", p, "--candidate", cand, "--control", ctrl, "--g6", g6, "--out", out)
            return code, text, (self.summary(out) if code in (0, 1) else None)

        code, text, s = forward([0, -4] * 60)  # -2.0 (-2.36..-1.64): the intervals overlap
        self.assertEqual((code, s["verdict"]), (0, "agrees"), text)
        self.assertEqual(s["g6"]["candidate"], "current?X=1")
        self.assertAlmostEqual(s["delta049"]["mean"], -2.0)
        code, text, s = forward([-1, -3] * 60)  # -2.0 (-2.18..-1.82): they do not
        self.assertEqual((code, s["verdict"]), (1, "contradicts"), text)
        code, text, s = forward([0, 1] * 60)
        self.assertEqual((code, s["verdict"]), (1, "contradicts"), text)
        self.assertEqual(forward([-1] * 120, ctrl="v16")[0], 2)  # not the G6 summary's control
        self.assertEqual(forward([-1] * 120, version="v17")[0], 2)  # no script of the candidate
        rows = scripts("v18", [-1] * 120, cand="v18", ctrl="v17", v1="v18")
        rows[1]["lineDiffs"] = "1"  # the recorded candidate must repeat its record
        p = self.csv(rows, "fw.csv")
        self.assertEqual(self.run_main("forward", p, "--candidate", "v18", "--control", "v17", "--g6", g6)[0], 2)
        p = self.csv(scripts("v18", [-1] * 120, cand="v18", ctrl="v17", v1="v18"), "fw.csv")
        self.assertEqual(self.run_main("forward", p, "--candidate", "v18", "--control", "v17", "--g6", p)[0], 2)

    def test_the_g6_summary_hash_does_not_depend_on_the_checkouts_line_endings(self):
        g6 = os.path.join(self.dir.name, "g6.json")
        self.gate(self.csv(scripts("v17", [0, -3] * 60, cand="current?X=1", ctrl="v17", v1="v17"), "g6.csv"), "current?X=1",
                  out=g6)
        with open(g6, "rb") as f:
            lf = f.read()
        self.assertNotIn(b"\r\n", lf)
        crlf = os.path.join(self.dir.name, "g6-crlf.json")  # as core.autocrlf checks the committed summary out
        with open(crlf, "wb") as f:
            f.write(lf.replace(b"\n", b"\r\n"))
        p = self.csv(scripts("v18", [0, -4] * 60, cand="v18", ctrl="v17", v1="v18"), "fw.csv")
        hashes = []
        for path in (g6, crlf):
            out = os.path.join(self.dir.name, "fw.json")
            code, text = self.run_main("forward", p, "--candidate", "v18", "--control", "v17", "--g6", path, "--out", out)
            self.assertEqual(code, 0, text)
            hashes.append(self.summary(out)["g6"]["sha256"])
        self.assertEqual(hashes, [hashlib.sha256(lf).hexdigest()] * 2)


if __name__ == "__main__":
    unittest.main()
