"""Offline tests of tools/freeze.py: the text transformations of a freeze on small fixtures shaped like the real files, in
LF and CRLF; the anchors' checks; nothing is run or written.

Run: python -B -I -m unittest discover -s tools/tests -p "test_*.py"
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import freeze  # noqa: E402


def crlf(s):
    return s.replace("\n", "\r\n")


PARAMS = """package cr.bot.current;

/** The parameters. */
public final class Params {
    public int INCOME_TARGET = 3;
    /** doc */
    public int DEAD_MINE = 400;
    public int DEAD_HP = 700;
    public static final int NOT_A_PARAM = 1;
    public long SEED = 1;
}
"""

MAIN_BOT = """package cr.bot.current;

import cr.bot.Bot;

/**
 * The ladder bot of v16's rules: MINES_FIRST mines, a knight barracks (BARRACKS of them, the later ones once
 * BARRACKS_AFTER_TOWERS towers stand).
 */
public final class MainBot implements Bot {
    public MainBot(Params p) { this.p = p; }

    @Override public String name() { return "current"; }

    @Override public long queenSteps() { return ph.calls + (approach == null ? 0 : approach.calls()) + (route == null ? 0 : route.calls()); }

    private static boolean free(GameState s, int i) { return s.stType[i] == Const.NONE; }
    static int nextSite(GameState s) { return MainBot.helper(s); }
}
"""

ROUTE = """package cr.bot.current;

/** The ladder's next site ({@link MainBot#nextSite}). */
final class RoutePlanner {
    int next(GameState s) { return MainBot.nextSite(s); }
}
"""

PROPS = """# v16 frozen 2026-11-14: v15 with the dead turns (DEAD_MINE=400, DEAD_CLEAR_HP=11); cr.bot.v16.GreedyBot
PARAMS=INCOME_TARGET=3,DEAD_MINE=400,DEAD_HP=700,DEAD_CLEAR=500,DEAD_CLEAR_HP=11,SEED=1,DEBUG=0
"""

FACTORY = """            case "v15": return new cr.bot.v15.GreedyBot(snapshot("v15").apply(overrides));
            case "v16": return new cr.bot.v16.GreedyBot(snapshot("v16").apply(overrides));
            case "current": return new MainBot(new cr.bot.current.Params().apply(overrides));
            case "v15": return "v15 " + snapshot("v15").apply(overrides);
            case "v16": return "v16 " + snapshot("v16").apply(overrides);
            case "current": return "current " + new cr.bot.current.Params().apply(overrides);
"""

FACTORY_OWN = """            case "v17": return new cr.bot.v17.GreedyBot(new cr.bot.v17.Params().apply(params("v17")).apply(overrides));
            case "current": return new MainBot(new cr.bot.current.Params().apply(overrides));
            case "v17": return "v17 " + new cr.bot.v17.Params().apply(params("v17")).apply(overrides);
            case "current": return "current " + new cr.bot.current.Params().apply(overrides);
"""

LOCAL_GAMES = """        new Choice("v15", "v15", "Башни рядом с башнями: выбранная на арене версия", "v15"),
        new Choice("v16", "v16", "Шахта вместо подкачки: замороженный локальный чемпион", "v16"),
            "defaults", Map.of("bot0", "current", "bot1", "v16"));
            for (String version : List.of("v01", "v15", "v16")) {
"""

LOCAL_GAMES_TEST = """            assertEquals(19, choices.getAsJsonArray("bots").size());
            assertEquals("v16", choices.getAsJsonObject("defaults").get("bot1").getAsString());
"""

MAIN_BOT_TEST = """class MainBotTest {
    private static final String V02 = "INCOME_TARGET=10,MAX_TOWERS=4," + "BARRACKS=1,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v14's value. */
    static final String V14 = "SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v15's values of the fields v16 changed: no errand off a full tower's top-up. */
    static final String V15 = "DEAD_MINE=0,DEAD_CLEAR_HP=0,";

    /** With v15's parameters (no errand off a full tower's top-up), current plays the frozen v15's games command for command (fixture seeds and PV3 screen block 8's maps). */
    @Test
    void withV15ParamsCurrentPlaysAsV15() {
        assertSamePlay("current?" + V15, "v15", new long[]{100000, 1008000000});
    }

    /** With its defaults (DEAD_MINE=400 with DEAD_CLEAR_HP=11 since v16), current plays the frozen v16's games command for command (fixture seeds and PV3 screen block 9's maps). */
    @Test
    void withDefaultsCurrentPlaysAsV16() {
        assertSamePlay("current", "v16", new long[]{100000, 110135, 10394, 10477, 1009000000, 1009000397, 1009000794});
    }

    private static void assertSamePlay(String bot, String frozen, long[] seeds) {
    }
}
"""

FACTORY_TEST = """        Params v16 = BotFactory.snapshot("v16");
        assertEquals(v15.toString().replace("DEAD_MINE=0", "DEAD_MINE=400").replace("DEAD_CLEAR_HP=0", "DEAD_CLEAR_HP=11"), v16.toString());
        assertEquals(restricted(BotFactory.params("v16"), new cr.bot.current.Params().toString(), java.util.Map.of()), new cr.bot.current.Params().toString(),
            "the live defaults are v16's until the next champion");
        for (String version : new String[]{"v01", "v15", "v16"})
            assertEquals(fieldsOf(Params.class), keysOf(BotFactory.params(version)), version);
    }

    static final String[] OWN_PARAMS = new String[]{};
"""

FACTORY_TEST_OWN = """        assertEquals(new cr.bot.current.Params().toString(), BotFactory.params("v17"), "the live defaults are v17's until the next champion");
    static final String[] OWN_PARAMS = new String[]{"v17"};
"""

STATUS = """# Status

- Date: 2026-11-14. Phase 3 (strength).
- Local champion and `current` defaults: **v16** = v15 with the dead turns, frozen 2026-11-14 by the user's decision.
- Previous local champion: v15 (2026-11-11 to 2026-11-14) = v14 with the sites.
"""


class TransformTest(unittest.TestCase):
    def both(self, text):
        return (text, crlf(text))

    def assertEndings(self, before, after):
        """The output keeps the input's line endings: all CRLF or all LF, never mixed."""
        if "\r" in before:
            self.assertEqual(after.count("\n"), after.count("\r\n"), "a bare LF in CRLF output")
        else:
            self.assertNotIn("\r", after)

    def test_parse_params(self):
        self.assertEqual([("DEAD_HP", "790"), ("A_1", "-2")], freeze.parse_params("DEAD_HP=790, A_1=-2"))
        for bad in ("", "DEAD_HP", "dead_hp=1", "DEAD_HP=x", "DEAD_HP=1,DEAD_HP=2"):
            with self.assertRaises(freeze.FreezeError, msg=bad):
                freeze.parse_params(bad)
        self.assertEqual(17, freeze.version_number("v17"))
        with self.assertRaises(freeze.FreezeError):
            freeze.version_number("17")

    def test_set_defaults_keeps_the_rest_and_records_the_old_values(self):
        for text in self.both(PARAMS):
            out, old = freeze.set_defaults(text, [("DEAD_HP", "790"), ("INCOME_TARGET", "4")])
            self.assertEqual({"DEAD_HP": "700", "INCOME_TARGET": "3"}, old)
            self.assertIn("public int DEAD_HP = 790;", out)
            self.assertIn("public int INCOME_TARGET = 4;", out)
            self.assertIn("public int DEAD_MINE = 400;", out)
            self.assertEqual(text.count("\r"), out.count("\r"))
        with self.assertRaises(freeze.FreezeError):
            freeze.set_defaults(PARAMS, [("NOPE", "1")])
        with self.assertRaises(freeze.FreezeError):
            freeze.set_defaults(PARAMS, [("DEAD_HP", "700")])

    def test_frozen_copy_renames_and_drops_queen_steps(self):
        for text in self.both(MAIN_BOT):
            out = freeze.frozen_copy(text, "v17", "v16", "2026-11-15", "the errand off 790 HP only", "DEAD_HP=790")
            self.assertIn("package cr.bot.v17;", out)
            self.assertIn(" * v17 (frozen copy of current at the freeze of 2026-11-15; the errand off 790 HP only: DEAD_HP=790, over v16's rules", out)
            self.assertIn(" * The ladder bot of v16's rules: MINES_FIRST mines", out)
            self.assertLess(out.index(" * v17 (frozen copy"), out.index(" * The ladder bot"))
            self.assertIn('@Override public String name() { return "v17"; }', out)
            self.assertNotIn("queenSteps", out)
            self.assertNotIn("MainBot", out)
            self.assertIn("public final class GreedyBot implements Bot", out)
            self.assertIn("GreedyBot.helper(s)", out)
            self.assertEndings(text, out)
        planner = freeze.frozen_planner(ROUTE, "v17", "RoutePlanner")
        self.assertIn("package cr.bot.v17;", planner)
        self.assertIn("GreedyBot#nextSite", planner)
        self.assertNotIn("MainBot", planner)
        for text in self.both(PARAMS):
            params = freeze.frozen_params(text, "v17")
            self.assertIn("package cr.bot.v17;", params)
            self.assertIn("public final class Params {", params)
            self.assertNotIn("cr.bot.current", params)
            self.assertEndings(text, params)

    def test_snapshot_is_the_fields_of_params_with_the_new_values(self):
        for text in self.both(PARAMS):
            changed, _ = freeze.set_defaults(text, [("DEAD_HP", "790")])
            out = freeze.snapshot(changed, "v17", "v16", "2026-11-15", "the errand off 790 HP only", [("DEAD_HP", "790")], "docs/data/exp-x", "S 0.51")
            lines = out.split("\r\n" if "\r" in text else "\n")
            self.assertTrue(lines[0].startswith("# v17 frozen 2026-11-15: v16 with the errand off 790 HP only (DEAD_HP=790); cr.bot.v17.GreedyBot"))
            self.assertIn("P2 docs/data/exp-x (S 0.51)", lines[0])
            self.assertEqual("PARAMS=INCOME_TARGET=3,DEAD_MINE=400,DEAD_HP=790,SEED=1", lines[1], "the fields in order, the static constant left out")
        with self.assertRaises(freeze.FreezeError):
            freeze.snapshot(PARAMS, "v17", "v16", "d", "x", [("DEAD_HP", "790")], None, None)   # the defaults not set

    def test_factory_local_games_and_their_tests(self):
        for text in self.both(FACTORY):
            out = freeze.factory_cases(text, "v17", "v16")
            self.assertIn('case "v17": return new cr.bot.v17.GreedyBot(new cr.bot.v17.Params().apply(params("v17")).apply(overrides));', out)
            self.assertIn('case "v17": return "v17 " + new cr.bot.v17.Params().apply(params("v17")).apply(overrides);', out)
            self.assertEqual(out.count("v16"), FACTORY.count("v16"))
            self.assertLess(out.index('case "v16": return new'), out.index('case "v17": return new'))
            self.assertLess(out.index('case "v17": return new'), out.index('case "current": return new'))
            self.assertEndings(text, out)
        for text in self.both(FACTORY_OWN):
            out = freeze.factory_cases(text, "v18", "v17")
            self.assertIn('case "v18": return new cr.bot.v18.GreedyBot(new cr.bot.v18.Params().apply(params("v18")).apply(overrides));', out)
            self.assertIn('case "v18": return "v18 " + new cr.bot.v18.Params().apply(params("v18")).apply(overrides);', out)
        for text in self.both(LOCAL_GAMES):
            out = freeze.local_games(text, "v17", "v16", "Описание v17")
            self.assertIn('new Choice("v17", "v17", "Описание v17", "v17"),', out)
            self.assertIn('new Choice("v16", "v16", "Шахта вместо подкачки: прежняя замороженная версия", "v16"),', out)
            self.assertIn('"defaults", Map.of("bot0", "current", "bot1", "v17"));', out)
            self.assertIn('List.of("v01", "v15", "v16", "v17")) {', out)
            self.assertLess(out.index('"v16", "v16"'), out.index('"v17", "v17"'))
        for text in self.both(LOCAL_GAMES_TEST):
            out = freeze.local_games_test(text, "v17", "v16")
            self.assertIn('assertEquals(20, choices.getAsJsonArray("bots").size());', out)
            self.assertIn('assertEquals("v17", choices', out)
        self.assertIn("['bot1', 'v17']", freeze.local_js("['bot0', 'current'], ['bot1', 'v16']", "v17", "v16"))
        self.assertEqual("v00–v17 or v00–v17", freeze.visualizer_md("v00–v16 or v00–v16", "v17", "v16"))
        self.assertEqual("`v00`–`v17` `v01`–`v17` из v00–v17 и current",
                         freeze.project_md("`v00`–`v16` `v01`–`v16` из v00–v16 и current", "v17", "v16"))

    def test_main_bot_test_chain(self):
        for text in self.both(MAIN_BOT_TEST):
            out = freeze.main_bot_test(text, "v17", "v16", {"DEAD_HP": "700"}, "the errand off 790 HP only", 10)
            nl = "\r\n" if "\r" in text else "\n"
            self.assertIn('"INCOME_TARGET=10,MAX_TOWERS=4," + "BARRACKS=1,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,DEAD_HP=700,";', out)
            self.assertIn('static final String V15 = "DEAD_MINE=0,DEAD_CLEAR_HP=0,DEAD_HP=700,";', out)
            self.assertIn("    /** v16's values of the fields v17 changed: the errand off 790 HP only. */" + nl + '    static final String V16 = "DEAD_HP=700,";', out)
            self.assertIn("/** With v16's parameters (the fields v17 changed: DEAD_HP=700), current plays the frozen v16's games command for command (fixture seeds and PV3 screen block 9's maps). */", out)
            self.assertIn("void withV16ParamsCurrentPlaysAsV16() {", out)
            self.assertIn('assertSamePlay("current?" + V16, "v16", new long[]{100000, 110135, 10394, 10477, 1009000000, 1009000397, 1009000794});', out)
            self.assertIn("void withDefaultsCurrentPlaysAsV17() {", out)
            self.assertIn('assertSamePlay("current", "v17", new long[]{100000, 110135, 10394, 10477, 1010000000, 1010000397, 1010000794});', out)
            self.assertIn("(the defaults since v17), current plays the frozen v17's games command for command (fixture seeds and PV3 screen block 10's maps). */", out)
            self.assertNotIn("withDefaultsCurrentPlaysAsV16", out)
            self.assertLess(out.index("withV16ParamsCurrentPlaysAsV16"), out.index("withDefaultsCurrentPlaysAsV17"))
            self.assertLess(out.index("withDefaultsCurrentPlaysAsV17"), out.index("private static void assertSamePlay"))
            self.assertEndings(text, out)
            # a field that changes a second time (SITE_NEAR: 0 until v14, 50 since v15, now another value): the constants
            # that carry their own value keep it, the others get the previous version's
            again = freeze.main_bot_test(text, "v17", "v16", {"SITE_NEAR": "50", "PRESS_TOWER": "0"}, "tighter sites", 10)
            self.assertIn('"INCOME_TARGET=10,MAX_TOWERS=4," + "BARRACKS=1,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,PRESS_TOWER=0,";', again)
            self.assertIn('static final String V14 = "SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,PRESS_TOWER=0,";', again)
            self.assertIn('static final String V15 = "DEAD_MINE=0,DEAD_CLEAR_HP=0,SITE_NEAR=50,PRESS_TOWER=0,";', again)
            self.assertIn('static final String V16 = "SITE_NEAR=50,PRESS_TOWER=0,";', again)
            self.assertEqual(2, again.count("SITE_NEAR=0,"), "the older versions' own values stay")
            self.assertEqual(3, again.count("SITE_NEAR=50"), "V15, V16 and the renamed test's javadoc")
            self.assertEndings(text, again)

    def test_factory_test_chain(self):
        prev = "INCOME_TARGET=3,DEAD_MINE=400,DEAD_HP=700,SEED=1"
        for text in self.both(FACTORY_TEST):
            out = freeze.factory_test(text, "v17", "v16", [("DEAD_HP", "790")], {"DEAD_HP": "700"}, prev)
            self.assertIn('assertEquals(restricted(BotFactory.params("v16"), BotFactory.params("v17"), java.util.Map.of()).replace("DEAD_HP=700", "DEAD_HP=790"), BotFactory.params("v17"));', out)
            self.assertIn('assertEquals(new cr.bot.current.Params().toString(), BotFactory.params("v17"), "the live defaults are v17\'s until the next champion");', out)
            self.assertNotIn("the live defaults are v16's", out)
            self.assertIn('OWN_PARAMS = new String[]{"v17"}', out)
            self.assertIn('new String[]{"v01", "v15", "v16"}', out, "the shared class's versions stay")
            self.assertEndings(text, out)
            # a key the previous snapshot lacks (added for the candidate) gets its old value through the map
            added = freeze.factory_test(text, "v17", "v16", [("DEAD_HP", "790"), ("NEW_KEY", "5")], {"DEAD_HP": "700", "NEW_KEY": "0"}, prev)
            self.assertIn('java.util.Map.of("NEW_KEY", "0")).replace("DEAD_HP=700", "DEAD_HP=790").replace("NEW_KEY=0", "NEW_KEY=5")', added)
            # keys added since and left at their defaults come in with those defaults (KITE_SIM's weights at v17's freeze)
            live = [("INCOME_TARGET", "3"), ("DEAD_MINE", "400"), ("DEAD_HP", "700"), ("KITE_SIM", "3"), ("KITE_SIM_W", "100"), ("KITE_SIM_TOP", "8")]
            kept = freeze.factory_test(text, "v17", "v16", [("KITE_SIM", "3")], {"KITE_SIM": "0"}, prev, live)
            self.assertIn('java.util.Map.of("KITE_SIM", "0", "KITE_SIM_W", "100", "KITE_SIM_TOP", "8")).replace("KITE_SIM=0", "KITE_SIM=3"), BotFactory.params("v17"));', kept)
        for text in self.both(FACTORY_TEST_OWN):
            out = freeze.factory_test(text, "v18", "v17", [("DEAD_HP", "795")], {"DEAD_HP": "790"}, "INCOME_TARGET=3,DEAD_MINE=400,DEAD_HP=790,SEED=1")
            self.assertIn('OWN_PARAMS = new String[]{"v17", "v18"}', out)
            self.assertIn('restricted(BotFactory.params("v17"), BotFactory.params("v18"), java.util.Map.of()).replace("DEAD_HP=790", "DEAD_HP=795"), BotFactory.params("v18")', out)

    def test_status_update(self):
        for text in self.both(STATUS):
            out = freeze.status_update(text, "v17", "v16", "2026-11-15", "- Local champion and `current` defaults: **v17** = v16 with X.\n  More.")
            self.assertIn("- Date: 2026-11-15.", out)
            self.assertIn("- Local champion and `current` defaults: **v17** = v16 with X.", out)
            self.assertIn("- Previous local champion: v16 (2026-11-14 to 2026-11-15) = v15 with the dead turns, frozen 2026-11-14", out)
            self.assertIn("- Previous local champion: v15 (2026-11-11 to 2026-11-14)", out)
            self.assertLess(out.index("**v17**"), out.index("Previous local champion: v16"))
            # the champion's bullet is wrapped: the date may stand on the line after "frozen"
            wrapped = text.replace("frozen 2026-11-14 by", "frozen" + ("\r\n" if "\r\n" in text else "\n") + "  2026-11-14 by")
            self.assertNotEqual(wrapped, text)
            out = freeze.status_update(wrapped, "v17", "v16", "2026-11-15", "- Local champion and `current` defaults: **v17** = v16 with X.")
            self.assertIn("- Previous local champion: v16 (2026-11-14 to 2026-11-15) = v15 with the dead turns, frozen", out)

    def test_wrap(self):
        w = freeze.wrap("a " * 80, width=40)
        self.assertTrue(all(len(l) <= 40 for l in w.split("\n")))
        self.assertTrue(w.split("\n")[1].startswith("  "))


if __name__ == "__main__":
    unittest.main()
