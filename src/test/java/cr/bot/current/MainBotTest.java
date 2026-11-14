package cr.bot.current;

import cr.bot.BotFactory;
import cr.bot.Params;
import cr.core.Command;
import cr.core.Const;
import cr.core.GameState;
import cr.core.InputReader;
import cr.core.Physics;
import cr.referee.Referee;
import org.junit.jupiter.api.Test;

import java.io.IOException;

import static org.junit.jupiter.api.Assertions.*;

class MainBotTest {
    /** v01's and v02's parameters besides UNSTICK (ROUTE=0: the planner would replace UNSTICK; MINES_FIRST=0: the barracks first): the captured positions and the audit's games were played with them. */
    private static final String V02 = "INCOME_TARGET=10,MAX_TOWERS=4,ROUTE=0,MINES_FIRST=0," + "BARRACKS=1,TRAIN_SYNC=0,THREAT_TOWERS_NEAR=0,KITE=0,LATE_HOLD=0,BARRACKS_FORWARD=0,SAFE_LADDER=0,WAVE_ANCHOR=0,LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v05's values of the fields v06 changed: one barracks, 8 towers, the flight to the nearest tower. */
    static final String V05 = "MAX_TOWERS=8,BARRACKS=1,BARRACKS_AFTER_TOWERS=0,TRAIN_SYNC=0,THREAT_TOWERS_NEAR=0,THREAT_RADIUS=400,KITE=0,LATE_HOLD=0,BARRACKS_FORWARD=0,SAFE_LADDER=0,WAVE_ANCHOR=0,LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v06's values of the fields v07 and v09-v12 changed: no kiting, no late hold, the usual barracks site, any ladder site, no anchor. */
    static final String V06 = "KITE=0,LATE_HOLD=0,BARRACKS_FORWARD=0,SAFE_LADDER=0,WAVE_ANCHOR=0,LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v07's values of the fields v08-v12 changed: its own kiting rule, no late hold, the usual barracks site, any ladder site, no anchor. */
    static final String V07 = "KITE=1,KITE_PULL=50,LATE_HOLD=0,BARRACKS_FORWARD=0,SAFE_LADDER=0,WAVE_ANCHOR=0,LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v08's values of the fields v09-v12 changed: no late hold, the usual barracks site, any ladder site, no anchor. */
    static final String V08 = "LATE_HOLD=0,BARRACKS_FORWARD=0,SAFE_LADDER=0,WAVE_ANCHOR=0,LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v09's values of the fields v10-v12 changed: the second barracks at the ladder's usual site, any ladder site, no anchor. */
    static final String V09 = "BARRACKS_FORWARD=0,SAFE_LADDER=0,WAVE_ANCHOR=0,LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v10's values of the fields v11 and v12 changed: a ladder site on the enemy half whatever the walk to it, no anchor. */
    static final String V10 = "SAFE_LADDER=0,WAVE_ANCHOR=0,LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v11's values of the fields v12 and v13 changed: the ladder's tower targets toward the home corner in the first wave too. */
    static final String V11 = "WAVE_ANCHOR=0,WAVE_UNTIL=50,LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v12's values of the fields v13 and v14 changed: the ladder walks whatever knights are within 500. */
    static final String V12 = "LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v13's values of the fields v14 and v15 changed: the hold at her nearest own tower, the idle queen at the tower nearest home. */
    static final String V13 = "HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v14's value of the field v15 changed: the ladder's tower target nearest its point, whatever towers stand. */
    static final String V14 = "SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,";
    /** v15's values of the fields v16 changed: no errand off a full tower's top-up. */
    static final String V15 = "DEAD_MINE=0,DEAD_CLEAR_HP=0,";

    /**
     * A captured position: the init and turn input that seat 1 of v01 against current read on one
     * turn (written by playing the game as Referee.play does; resources cr/bot/current/*.txt).
     */
    private static InputReader position(String name) throws IOException {
        InputReader in = new InputReader(MainBotTest.class.getResourceAsStream(name));
        in.readInit();
        in.readTurn();
        return in;
    }

    private static Command play(String params, InputReader in) {
        return new MainBot(new Params().apply(params)).play(in.state, in.touchedSite, Long.MAX_VALUE);
    }

    private static boolean touches(GameState s, int site) {
        return Physics.distSq(s.sx[site], s.sy[site], s.qx[0], s.qy[0]) < Math.pow(s.sr[site] + Const.QUEEN_RADIUS + Const.TOUCHING_DELTA, 2);
    }

    /**
     * Follows the bot's commands with the sites-only step ({@link Physics#queenStep}) and returns the
     * turns until the queen touches the site, or -1 after maxTurns.
     */
    private static int turnsToTouch(String params, InputReader in, int site, int maxTurns) {
        GameState s = in.state.copy();
        MainBot bot = new MainBot(new Params().apply(params));
        Physics ph = new Physics();
        for (int t = 0; t < maxTurns; t++) {
            if (touches(s, site)) return t;
            Command c = bot.play(s, -1, Long.MAX_VALUE);
            double tx = c.queen == Command.MOVE ? c.x : s.sx[c.site], ty = c.queen == Command.MOVE ? c.y : s.sy[c.site];
            ph.queenStep(s, s.qx[0], s.qy[0], tx, ty, 5);
            s.qx[0] = ph.rx;
            s.qy[0] = ph.ry;
            s.turn++;
        }
        return -1;
    }

    /**
     * Seed 10477, turn 51: the queen at 1802,899 presses against her barracks on site 20, whose centre
     * lies on her line to site 12. BUILD 12 MINE walks her into it and the push puts her back: v01
     * stood here for 43 turns and lost the game.
     */
    @Test
    void aSiteStraightAheadIsWalkedAround() throws IOException {
        InputReader in = position("stall-10477-seat1-turn51.txt");
        GameState s = in.state;
        assertEquals(1802, s.qx[0]);
        assertEquals(899, s.qy[0]);
        assertEquals("BUILD 12 MINE", play(V02 + "UNSTICK=0", in).queenLine());
        Physics ph = new Physics();
        ph.queenStep(s, s.qx[0], s.qy[0], s.sx[12], s.sy[12], 5);
        assertEquals(1802, ph.rx);
        assertEquals(899, ph.ry);

        Command c = play(V02 + "UNSTICK=1", in);
        assertEquals(Command.MOVE, c.queen, c.queenLine());
        ph.queenStep(s, s.qx[0], s.qy[0], c.x, c.y, 5);
        assertTrue(Physics.distSq(ph.rx, ph.ry, s.qx[0], s.qy[0]) >= 20 * 20, "the detour moves her");
        int turns = turnsToTouch(V02 + "UNSTICK=1", in, 12, 20);
        assertTrue(turns > 0 && turns <= 10, "site 12 reached in " + turns + " turns");
        assertEquals(-1, turnsToTouch(V02 + "UNSTICK=0", in, 12, 20));
    }

    /**
     * Seed 10394, turn 98: the queen at 1551,710 touches site 13 and site 8 (so touchedSite is -1),
     * and her line to site 3 runs between them through a gap narrower than she is. v01 stood here
     * for 10, 13 and 17 turns.
     */
    @Test
    void twoSitesThatWedgeTheQueenAreWalkedAround() throws IOException {
        InputReader in = position("wedge-10394-seat1-turn98.txt");
        assertEquals(-1, in.touchedSite);
        assertEquals("BUILD 3 MINE", play(V02 + "UNSTICK=0", in).queenLine());
        assertEquals(Command.MOVE, play(V02 + "UNSTICK=1", in).queen);
        int turns = turnsToTouch(V02 + "UNSTICK=1", in, 3, 25);
        assertTrue(turns > 0 && turns <= 15, "site 3 reached in " + turns + " turns");
        assertEquals(-1, turnsToTouch(V02 + "UNSTICK=0", in, 3, 25));
    }

    /** A BUILD whose straight walk makes progress is left alone. */
    @Test
    void aFreeWalkKeepsTheBuild() throws IOException {
        InputReader in = position("stall-10477-seat1-turn51.txt");
        GameState s = in.state;
        s.qx[0] = 1700;   // away from site 20, the line to site 12 is clear
        s.qy[0] = 700;
        Command off = play(V02 + "UNSTICK=0", in), on = play(V02 + "UNSTICK=1", in);
        assertEquals(Command.BUILD, on.queen);
        assertEquals(off.queenLine(), on.queenLine());
    }

    /** With UNSTICK off, current plays v01's games command for command. */
    @Test
    void withUnstickOffCurrentPlaysAsV01() {
        for (long seed = 10470; seed < 10480; seed++) {
            Referee.Result mirror = Referee.play(seed, BotFactory.create("v01"), BotFactory.create("v01"), true, 50);
            Referee.Result c0 = Referee.play(seed, BotFactory.create("current?" + V02 + "UNSTICK=0"), BotFactory.create("v01"), true, 50);
            Referee.Result c1 = Referee.play(seed, BotFactory.create("v01"), BotFactory.create("current?" + V02 + "UNSTICK=0"), true, 50);
            assertEquals(mirror.replay, c0.replay, "seed " + seed + " seat 0");
            assertEquals(mirror.replay, c1.replay, "seed " + seed + " seat 1");
        }
    }

    /** With v02's parameters, current plays the frozen v02's games command for command (seeds with UNSTICK detours). */
    @Test
    void withV02ParamsCurrentPlaysAsV02() {
        assertSamePlay("current?" + V02 + "UNSTICK=1", "v02", new long[]{10035, 10062, 10206, 10394, 10477, 200002, 200035, 200060});
    }

    /** With ROUTE off (v03's parameters), current plays the frozen v03's games command for command. */
    @Test
    void withV03ParamsCurrentPlaysAsV03() {
        assertSamePlay("current?ROUTE=0,MINES_FIRST=0," + V05, "v03", new long[]{100000, 100001, 100002, 10394, 10477, 202000, 202001, 202002});
    }

    /** With the barracks first (v04's parameters), current plays the frozen v04's games command for command (seeds with slides and screened maps). */
    @Test
    void withV04ParamsCurrentPlaysAsV04() {
        assertSamePlay("current?MINES_FIRST=0," + V05, "v04", new long[]{100000, 110135, 110098, 10394, 208000, 208001, 208002, 404000});
    }

    /** With v05's parameters (one barracks, 8 towers, the flight to the nearest tower), current plays the frozen v05's games command for command (fixture seeds, screened and evaluated maps). */
    @Test
    void withV05ParamsCurrentPlaysAsV05() {
        assertSamePlay("current?" + V05, "v05", new long[]{100000, 110135, 10394, 10477, 210000, 210001, 210002, 406000});
    }

    /** With v06's parameters (no kiting), current plays the frozen v06's games command for command (fixture seeds, screened and evaluated maps). */
    @Test
    void withV06ParamsCurrentPlaysAsV06() {
        assertSamePlay("current?" + V06, "v06", new long[]{100000, 110135, 10394, 10477, 214000, 214001, 214002, 410000});
    }

    /** With v07's parameters (its kiting rule), current plays the frozen v07's games command for command (fixture seeds, screened and evaluated maps). */
    @Test
    void withV07ParamsCurrentPlaysAsV07() {
        assertSamePlay("current?" + V07, "v07", new long[]{100000, 110135, 10394, 10477, 216000, 216001, 216002, 412000});
    }

    /** With v08's parameters (no late hold), current plays the frozen v08's games command for command (fixture seeds, screened and evaluated maps). */
    @Test
    void withV08ParamsCurrentPlaysAsV08() {
        assertSamePlay("current?" + V08, "v08", new long[]{100000, 110135, 10394, 10477, 218000, 218001, 218002, 414000});
    }

    /** With v09's parameters (the second barracks at the usual site), current plays the frozen v09's games command for command (fixture seeds and PV3 screen block 0's maps). */
    @Test
    void withV09ParamsCurrentPlaysAsV09() {
        assertSamePlay("current?" + V09, "v09", new long[]{100000, 110135, 10394, 10477, 1000000000, 1000000397, 1000000794});
    }

    /** With v10's parameters (any ladder site on the enemy half), current plays the frozen v10's games command for command (fixture seeds and PV3 screen block 3's maps). */
    @Test
    void withV10ParamsCurrentPlaysAsV10() {
        assertSamePlay("current?" + V10, "v10", new long[]{100000, 110135, 10394, 10477, 1003000000, 1003000397, 1003000794});
    }

    /** With v11's parameters (no anchor), current plays the frozen v11's games command for command (fixture seeds and PV3 screen block 4's maps). */
    @Test
    void withV11ParamsCurrentPlaysAsV11() {
        assertSamePlay("current?" + V11, "v11", new long[]{100000, 110135, 10394, 10477, 1004000000, 1004000397, 1004000794});
    }

    /** With its defaults (the first-wave anchor since v12), current plays the frozen v12's games command for command (fixture seeds and PV3 screen block 5's maps). */
    @Test
    void withV12ParamsCurrentPlaysAsV12() {
        assertSamePlay("current?" + V12, "v12", new long[]{100000, 110135, 10394, 10477, 1005000000, 1005000397, 1005000794});
    }

    /** With v13's parameters (no overlap search), current plays the frozen v13's games command for command (fixture seeds and PV3 screen block 6's maps). */
    @Test
    void withV13ParamsCurrentPlaysAsV13() {
        assertSamePlay("current?" + V13, "v13", new long[]{100000, 110135, 10394, 10477, 1006000000, 1006000397, 1006000794});
    }

    /** With v14's parameters (the ladder's tower target nearest its point), current plays the frozen v14's games command for command (fixture seeds and PV3 screen block 7's maps). */
    @Test
    void withV14ParamsCurrentPlaysAsV14() {
        assertSamePlay("current?" + V14, "v14", new long[]{100000, 110135, 10394, 10477, 1007000000, 1007000397, 1007000794});
    }

    /** With v15's parameters (no errand off a full tower's top-up), current plays the frozen v15's games command for command (fixture seeds and PV3 screen block 8's maps). */
    @Test
    void withV15ParamsCurrentPlaysAsV15() {
        assertSamePlay("current?" + V15, "v15", new long[]{100000, 110135, 10394, 10477, 1008000000, 1008000397, 1008000794});
    }

    /** With its defaults (DEAD_MINE=400 with DEAD_CLEAR_HP=11 since v16), current plays the frozen v16's games command for command (fixture seeds and PV3 screen block 9's maps). */
    @Test
    void withDefaultsCurrentPlaysAsV16() {
        assertSamePlay("current", "v16", new long[]{100000, 110135, 10394, 10477, 1009000000, 1009000397, 1009000794});
    }

    /** bot and frozen play the same commands on both seats against v01 and v02. */
    private static void assertSamePlay(String bot, String frozen, long[] seeds) {
        for (long seed : seeds) {
            for (String opp : new String[]{"v01", "v02"}) {
                Referee.Result v0 = Referee.play(seed, BotFactory.create(frozen), BotFactory.create(opp), true, 50);
                Referee.Result c0 = Referee.play(seed, BotFactory.create(bot), BotFactory.create(opp), true, 50);
                Referee.Result v1 = Referee.play(seed, BotFactory.create(opp), BotFactory.create(frozen), true, 50);
                Referee.Result c1 = Referee.play(seed, BotFactory.create(opp), BotFactory.create(bot), true, 50);
                assertEquals(v0.replay, c0.replay, bot + " seed " + seed + " seat 0 against " + opp);
                assertEquals(v1.replay, c1.replay, bot + " seed " + seed + " seat 1 against " + opp);
            }
        }
    }
}
