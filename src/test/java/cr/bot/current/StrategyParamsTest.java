package cr.bot.current;

import cr.core.Command;
import cr.core.Const;
import cr.core.GameState;
import cr.core.Protocol;
import cr.core.Rules;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * The strategy parameters on small built positions: the queen at home, a gold site A next to her, a site B without gold
 * and a site C further away. Each test names the version whose rule it pins. Since the retirement of 2026-11-14 the tests
 * of the flags v16 does not use are gone with the flags (their records: {@link cr.bot.Params}); ROUTE=0 keeps the
 * straight BUILD walk in a test, so that the ladder's target shows, and the kiting is always on.
 */
class StrategyParamsTest {
    private static void site(GameState s, int id, int x, int y, int gold, int maxMine) {
        s.nSites = Math.max(s.nSites, id + 1);
        s.sx[id] = x; s.sy[id] = y; s.sr[id] = 70;
        s.sArea[id] = Math.PI * 70 * 70;
        s.sGold[id] = gold; s.sMaxMine[id] = maxMine;
        s.clearStructure(id);
    }

    /** A (gold) at 350,350, B (no gold) at 680,160, C (gold) at 300,700; the queen at 500,350 with 100 gold. */
    private static GameState position() {
        GameState s = new GameState();
        site(s, 0, 350, 350, 300, 3);
        site(s, 1, 680, 160, 0, 0);
        site(s, 2, 300, 700, 300, 3);
        s.qx[0] = 500; s.qy[0] = 350;
        s.qx[1] = 1800; s.qy[1] = 900;
        for (int p = 0; p < 2; p++) { s.active[p] = true; s.hp[p] = s.score[p] = 100; }
        s.gold[0] = 100; s.gold[1] = 100;
        return s;
    }

    /** Plays the bot alone (the opponent waits) for turns and returns the structures it built, as "site:type" in order. */
    private static String builds(GameState s, String params, int turns) {
        MainBot bot = new MainBot(new Params().apply(params));
        Rules rules = new Rules();
        StringBuilder b = new StringBuilder();
        int[] seen = new int[s.nSites];
        java.util.Arrays.fill(seen, Const.NONE);
        for (int t = 0; t < turns; t++) {
            Command c = bot.play(s, Protocol.touchedSite(s, 0), Long.MAX_VALUE);
            assertFalse(c.kill);
            rules.resolve(s, c, Command.waitCmd());
            assertNull(rules.lastKill[0]);
            for (int i = 0; i < s.nSites; i++) {
                int ty = s.stOwner[i] == 0 ? s.stType[i] : Const.NONE;
                if (ty != seen[i] && ty != Const.NONE) b.append(b.length() > 0 ? " " : "").append(i).append(':').append(ty == Const.MINE ? "M" : ty == Const.TOWER ? "T" : "B");
                seen[i] = ty;
            }
        }
        return b.toString();
    }

    @Test
    void minesFirstOpensWithAMineThenTheBarracks() {
        assertTrue(builds(position(), "MINES_FIRST=0,MINE_WAIT=0", 20).startsWith("0:B 2:M"), "v04: the barracks at the nearest site, then a mine (no MINE_WAIT, v18's)");
        assertTrue(builds(position(), "MINES_FIRST=1", 20).startsWith("0:M 1:B"), "a mine at A, then the barracks at the next site");
        assertTrue(builds(position(), "MINES_FIRST=2", 30).startsWith("0:M 2:M 1:B"), "two mines, then the barracks");
    }

    /** With no gold site known, the mines-first phase gives way to the ladder instead of idling. */
    @Test
    void minesFirstWithoutAGoldSiteBuildsTheBarracks() {
        GameState s = position();
        s.sGold[0] = 0; s.sGold[2] = -1;
        assertEquals("0:B", builds(s, "MINES_FIRST=1", 10));
    }

    private static String queen(GameState s, String params) {
        return new MainBot(new Params().apply(params)).play(s, Protocol.touchedSite(s, 0), Long.MAX_VALUE).queenLine();
    }

    /**
     * LADDER_CLEAR (2026-11-09, docs/data/exp-2026-11-09-meet-waves): own towers at A and B at 700 HP, the queen 150 from A
     * with no mine, so the ladder walks her to C for a mine (turn 60, no enemy barracks). An enemy knight 400 away is no
     * threat, so v12 walks; LADDER_CLEAR=500 sends her to A, her nearest tower, 300 does not see the knight, a knight within
     * 250 is the kiting's, one tower or the first-wave window keep the ladder.
     */
    @Test
    void ladderClearHoldsTheQueenAtHerTowerWhileAKnightIsNear() {
        String plain = "ROUTE=0,LADDER_CLEAR=0";   // v12: no ladder gate (500 by default since v13)
        GameState s = position();
        s.turn = 60;
        for (int i : new int[]{0, 1}) { s.stType[i] = Const.TOWER; s.stOwner[i] = 0; s.towerHp[i] = 700; s.towerRange[i] = 400; }
        s.nCreeps = 1; s.cOwner[0] = 1; s.cType[0] = Const.KNIGHT; s.cHp[0] = 25; s.cx[0] = 900; s.cy[0] = 350;
        assertEquals(-1, Protocol.touchedSite(s, 0));
        assertEquals("BUILD 2 MINE", queen(s, plain), "v12: the ladder's mine at C with a knight 400 away");
        assertEquals("BUILD 0 TOWER", queen(s, plain + ",LADDER_CLEAR=500"), "a knight within 500: her nearest tower A");
        assertEquals("BUILD 2 MINE", queen(s, plain + ",LADDER_CLEAR=300"), "the knight is beyond 300");
        s.cx[0] = 700;
        assertTrue(queen(s, plain + ",LADDER_CLEAR=500").startsWith("MOVE"), "a knight within 250 is the kiting's");
        s.cx[0] = 900;
        s.stType[1] = Const.NONE; s.stOwner[1] = -1;
        assertEquals("BUILD 2 MINE", queen(s, plain + ",LADDER_CLEAR=500"), "one tower: the ladder");
        s.stType[1] = Const.TOWER; s.stOwner[1] = 0;
        s.turn = 20;
        site(s, 3, 1600, 800, 300, 3); s.stType[3] = Const.BARRACKS; s.stOwner[3] = 1; s.barrType[3] = Const.KNIGHT;
        assertEquals("BUILD 2 MINE", queen(s, plain + ",LADDER_CLEAR=500"), "the first-wave window: the ladder (the anchor's business)");
        s.turn = 60;
        assertEquals("BUILD 0 TOWER", queen(s, plain + ",LADDER_CLEAR=500"), "past the window: the hold");
    }

    /**
     * LATE_HOLD: an own tower at A (the one nearest home), the queen 150 from it with no mine, so the ladder
     * walks her to C for a mine. Late and ahead on HP she stays with the home tower instead; under threat
     * the defence would walk her to B for a second tower, which the hold leaves to the kiting and the flight.
     */
    @Test
    void lateHoldKeepsTheQueenHomeWhenAheadLate() {
        String plain = "ROUTE=0,LATE_HOLD=0";   // v08's rule; the hold arms set LATE_HOLD after it
        GameState s = position();
        s.stType[0] = Const.TOWER; s.stOwner[0] = 0; s.towerHp[0] = 750; s.towerRange[0] = 300;
        s.turn = 210; s.hp[0] = 50; s.hp[1] = 40;
        assertEquals(-1, Protocol.touchedSite(s, 0));
        assertEquals("BUILD 2 MINE", queen(s, plain), "v08: the ladder's mine at C");
        assertEquals("BUILD 0 TOWER", queen(s, plain + ",LATE_HOLD=200"), "late and ahead: hold at the home tower");
        assertEquals("BUILD 0 TOWER", queen(s, "ROUTE=0"), "the defaults hold since v09");
        assertEquals("BUILD 2 MINE", queen(s, plain + ",LATE_HOLD=220"), "before the hold turn: the ladder");
        s.hp[1] = 50;
        assertEquals("BUILD 2 MINE", queen(s, plain + ",LATE_HOLD=200"), "level on HP: no hold");
        s.hp[1] = 40;
        // a knight within 250, one own tower near: the defence walks to B; the hold leaves that to the kiting (a step under A) or the flight to A
        s.nCreeps = 1; s.cOwner[0] = 1; s.cType[0] = Const.KNIGHT; s.cHp[0] = 25; s.cx[0] = 650; s.cy[0] = 350;
        assertEquals("BUILD 1 TOWER", queen(s, plain), "v08: a second tower at B");
        String late = queen(s, plain + ",LATE_HOLD=200");
        assertTrue(late.startsWith("MOVE") || late.equals("BUILD 0 TOWER"), "the hold: no defence tower at B, the kiting or the flight: " + late);
    }

    @Test
    void towerHpIsTheTopUpThreshold() {
        GameState s = position();
        s.stType[0] = Const.TOWER; s.stOwner[0] = 0; s.towerHp[0] = 500; s.towerRange[0] = 300;
        s.stType[1] = Const.BARRACKS; s.stOwner[1] = 0; s.barrType[1] = Const.KNIGHT;
        s.qx[0] = 350 + 70 + Const.QUEEN_RADIUS + 2; // touching A
        Command v04 = new MainBot(new Params().apply("")).play(s, Protocol.touchedSite(s, 0), Long.MAX_VALUE);
        assertEquals("BUILD 0 TOWER", v04.queenLine(), "700: a touched tower at 500 is topped up");
        Command thin = new MainBot(new Params().apply("TOWER_HP=500")).play(s, Protocol.touchedSite(s, 0), Long.MAX_VALUE);
        assertNotEquals("BUILD 0 TOWER", thin.queenLine(), "500: she walks on");
        s.towerHp[0] = 499;
        Command low = new MainBot(new Params().apply("TOWER_HP=500")).play(s, Protocol.touchedSite(s, 0), Long.MAX_VALUE);
        assertEquals("BUILD 0 TOWER", low.queenLine());
    }

    /** One barracks at A, the income met: the second barracks waits for BARRACKS_AFTER_TOWERS own towers, then takes the next free site before further towers. */
    @Test
    void secondBarracksWaitsForTheTowers() {
        GameState s = position();
        s.stType[0] = Const.BARRACKS; s.stOwner[0] = 0; s.barrType[0] = Const.KNIGHT;
        s.qx[0] = 600; s.qy[0] = 350;
        String p = "MINES_FIRST=0,INCOME_TARGET=0,ROUTE=0,BARRACKS=2,";
        assertEquals("BUILD 1 BARRACKS-KNIGHT", new MainBot(new Params().apply(p + "BARRACKS_AFTER_TOWERS=0")).play(s, -1, Long.MAX_VALUE).queenLine(), "no gate: the second barracks at once");
        assertEquals("BUILD 1 TOWER", new MainBot(new Params().apply(p + "BARRACKS_AFTER_TOWERS=1")).play(s, -1, Long.MAX_VALUE).queenLine(), "gate 1: a tower first");
        // the next-site prediction follows the gate: after that tower the barracks is next (gate 1), or nothing (gate 2 with the tower cap met)
        assertEquals(2, RoutePlanner.nextTarget(s, 1, "TOWER", 650, 200, 0, 0, new Params().apply(p + "MAX_TOWERS=1,BARRACKS_AFTER_TOWERS=1")));
        assertEquals(-1, RoutePlanner.nextTarget(s, 1, "TOWER", 650, 200, 0, 0, new Params().apply(p + "MAX_TOWERS=1,BARRACKS_AFTER_TOWERS=2")));
        s.stType[1] = Const.TOWER; s.stOwner[1] = 0; s.towerHp[1] = 700; s.towerRange[1] = 300;
        assertEquals("BUILD 2 BARRACKS-KNIGHT", new MainBot(new Params().apply(p + "BARRACKS_AFTER_TOWERS=1")).play(s, -1, Long.MAX_VALUE).queenLine(), "the tower stands: the barracks");
        assertEquals("BUILD 2 TOWER", new MainBot(new Params().apply(p + "BARRACKS=1,BARRACKS_AFTER_TOWERS=1")).play(s, -1, Long.MAX_VALUE).queenLine(), "BARRACKS=1: the gate does nothing");
    }

    /** BARRACKS_FORWARD moves only the second barracks: to the free site nearest to the point that far along home to the enemy's corner. */
    @Test
    void forwardBarracksGoesTowardsTheEnemy() {
        GameState s = position();
        site(s, 3, 1100, 600, 0, 0);
        s.qx[0] = 600; s.qy[0] = 350;
        String p = "MINES_FIRST=0,INCOME_TARGET=0,ROUTE=0,BARRACKS=2,BARRACKS_AFTER_TOWERS=0,";
        assertEquals("BUILD 0 BARRACKS-KNIGHT", new MainBot(new Params().apply(p + "BARRACKS_FORWARD=50")).play(s, -1, Long.MAX_VALUE).queenLine(), "the first barracks at the usual site");
        s.stType[0] = Const.BARRACKS; s.stOwner[0] = 0; s.barrType[0] = Const.KNIGHT;
        assertEquals("BUILD 1 BARRACKS-KNIGHT", new MainBot(new Params().apply(p + "BARRACKS_FORWARD=0")).play(s, -1, Long.MAX_VALUE).queenLine(), "0: the site nearest to the midpoint of the queen and home");
        assertEquals("BUILD 3 BARRACKS-KNIGHT", new MainBot(new Params().apply(p + "BARRACKS_FORWARD=50")).play(s, -1, Long.MAX_VALUE).queenLine(), "50: the site nearest to the centre");
        assertEquals(3, RoutePlanner.nextTarget(s, 1, "TOWER", 650, 200, 0, 0, new Params().apply(p + "BARRACKS_FORWARD=50,BARRACKS_AFTER_TOWERS=1")), "the prediction agrees");
    }

    /**
     * Knights on the queen at her only tower A, a free site B near: with THREAT_TOWERS_NEAR=2 she builds a tower at B before
     * anything else; with no defence rule, two towers near, or B out of THREAT_RADIUS, the kiting (a step under A's cover) or
     * the flight to A follows instead.
     */
    @Test
    void threatBuildsASecondTowerNearby() {
        GameState s = position();
        s.stType[0] = Const.TOWER; s.stOwner[0] = 0; s.towerHp[0] = 400; s.towerRange[0] = 300;
        s.qx[0] = 350 + 70 + Const.QUEEN_RADIUS + 2; s.qy[0] = 350; // touching A at (350,350); B (680,160) is 297 away
        s.nCreeps = 3;
        for (int i = 0; i < 3; i++) { s.cOwner[i] = 1; s.cType[i] = Const.KNIGHT; s.cHp[i] = 25; s.cx[i] = s.qx[0] + 60 + 20 * i; s.cy[i] = 350; }
        int touched = Protocol.touchedSite(s, 0);
        assertEquals(0, touched);
        String none = new MainBot(new Params().apply("THREAT_TOWERS_NEAR=0")).play(s, touched, Long.MAX_VALUE).queenLine();
        assertTrue(none.startsWith("MOVE") || none.equals("BUILD 0 TOWER"), "no defence rule: the kiting or the flight to A: " + none);
        assertEquals("BUILD 1 TOWER", new MainBot(new Params().apply("THREAT_TOWERS_NEAR=2")).play(s, touched, Long.MAX_VALUE).queenLine(), "one tower near: a new one at B");
        assertNotEquals("BUILD 1 TOWER", new MainBot(new Params().apply("THREAT_TOWERS_NEAR=2,THREAT_RADIUS=250")).play(s, touched, Long.MAX_VALUE).queenLine(), "B beyond the radius: no new tower");
        assertNotEquals("BUILD 1 TOWER", new MainBot(new Params().apply("THREAT_TOWERS_NEAR=1")).play(s, touched, Long.MAX_VALUE).queenLine(), "one tower near suffices");
        s.stType[1] = Const.TOWER; s.stOwner[1] = 0; s.towerHp[1] = 200; s.towerRange[1] = 250;
        assertNotEquals("BUILD 1 TOWER", new MainBot(new Params().apply("THREAT_TOWERS_NEAR=2")).play(s, touched, Long.MAX_VALUE).queenLine(), "two towers near: no new tower");
        // the knights 300 away: no threat at 250, a threat at 400
        for (int i = 0; i < 3; i++) s.cx[i] = s.qx[0] + 300;
        assertEquals("BUILD 0 TOWER", new MainBot(new Params().apply("THREAT_TOWERS_NEAR=2")).play(s, touched, Long.MAX_VALUE).queenLine(), "no threat at 250: the touch rule tops A up");
        s.stType[1] = Const.NONE; s.stOwner[1] = -1;
        assertEquals("BUILD 1 TOWER", new MainBot(new Params().apply("THREAT_TOWERS_NEAR=2,THREAT_RANGE=400")).play(s, touched, Long.MAX_VALUE).queenLine(), "THREAT_RANGE=400 sees them");
    }

    /**
     * The kiting bound to the towers (v08): knights east of the queen at her tower A, a second tower B near so that the defence
     * rule has nothing to build; the step must end under an own tower's cover, so under cover she MOVEs west, away from them,
     * and out of reach of any tower the flight to the nearest own tower applies. Knights 400 away are the touch rule's at
     * KITE_RANGE=250 and the kiting's at 500.
     */
    @Test
    void boundKitingStaysUnderTheTowersAndFleesOutOfReach() {
        GameState s = position();
        s.stType[0] = Const.TOWER; s.stOwner[0] = 0; s.towerHp[0] = 400; s.towerRange[0] = 300;
        s.stType[1] = Const.TOWER; s.stOwner[1] = 0; s.towerHp[1] = 400; s.towerRange[1] = 300;
        s.qx[0] = 350 + 70 + Const.QUEEN_RADIUS + 2; s.qy[0] = 350;
        s.nCreeps = 2;
        for (int i = 0; i < 2; i++) { s.cOwner[i] = 1; s.cType[i] = Const.KNIGHT; s.cHp[i] = 25; s.cx[i] = s.qx[0] + 120 + 30 * i; s.cy[i] = 350; }
        int touched = Protocol.touchedSite(s, 0);
        assertEquals(0, touched);
        // v08's static step (KITE_SIM=0; with the rollout of v17 she stands here, kiteSimPlaysThePlansOutOnBothSeats)
        Command k2 = new MainBot(new Params().apply("KITE_SIM=0")).play(s, touched, Long.MAX_VALUE);
        assertEquals(Command.MOVE, k2.queen, "under cover: a kiting MOVE");
        assertTrue(k2.x < s.qx[0], "away from the knights: " + k2.queenLine());
        // the knights 400 away: the touch rule at 250, the kiting at 500
        for (int i = 0; i < 2; i++) s.cx[i] = s.qx[0] + 400 + 30 * i;
        assertEquals("BUILD 0 TOWER", new MainBot(new Params()).play(s, touched, Long.MAX_VALUE).queenLine());
        assertEquals(Command.MOVE, new MainBot(new Params().apply("KITE_RANGE=500,KITE_SIM=0")).play(s, touched, Long.MAX_VALUE).queen);
        // the queen out of every tower's reach (1100, 350: 461 from B, 750 from A, ranges 300), the knights east of her: the flight to the nearest tower
        s.qx[0] = 1100; s.qy[0] = 350;
        for (int i = 0; i < 2; i++) s.cx[i] = s.qx[0] + 120 + 30 * i;
        Command far = new MainBot(new Params()).play(s, -1, Long.MAX_VALUE);
        assertEquals("BUILD 1 TOWER", far.queenLine(), "out of reach: the flight to the nearest own tower B");
    }

    /** v17's kiting rollout (three turns over the 8 best headings), spelled out since the defaults are two turns over the whole fan. */
    private static final String V17_KITE = "KITE_SIM=3,KITE_SIM_TOP=8";

    /**
     * KITE_SIM (experiment 2026-11-14): the position of the bound kiting, two knights 120-150 east of the queen at her tower A
     * under the cover of A and B. v08 steps away; played out by Rules (v17's rollout, {@link #V17_KITE}), the knights (100 a
     * turn) catch her on any covered step while at A both towers fire on them, so standing loses least and the touch rule
     * tops A up. The same on seat 1 (the position mirrored to the bottom-right corner, the relabelling used); under 15 ms
     * left v08's step; out of every tower's reach the flight, as in v16.
     */
    @Test
    void kiteSimPlaysThePlansOutOnBothSeats() {
        GameState s = position();
        s.stType[0] = Const.TOWER; s.stOwner[0] = 0; s.towerHp[0] = 400; s.towerRange[0] = 300;
        s.stType[1] = Const.TOWER; s.stOwner[1] = 0; s.towerHp[1] = 400; s.towerRange[1] = 300;
        s.qx[0] = 350 + 70 + Const.QUEEN_RADIUS + 2; s.qy[0] = 350;
        s.nCreeps = 2;
        for (int i = 0; i < 2; i++) { s.cOwner[i] = 1; s.cType[i] = Const.KNIGHT; s.cHp[i] = 25; s.cx[i] = s.qx[0] + 120 + 30 * i; s.cy[i] = 350; }
        int touched = Protocol.touchedSite(s, 0);
        Command v08 = new MainBot(new Params().apply("KITE_SIM=0")).play(s, touched, Long.MAX_VALUE);
        assertEquals(Command.MOVE, v08.queen, "v08: a kiting MOVE");
        assertEquals("BUILD 0 TOWER", new MainBot(new Params().apply(V17_KITE)).play(s, touched, Long.MAX_VALUE).queenLine(), "played out: she stands");
        assertEquals(v08.queenLine(), new MainBot(new Params().apply(V17_KITE)).play(s, touched, System.nanoTime() + 1_000_000L).queenLine(),
            "under 15 ms left: v08's step");

        GameState m = mirrored(s);
        assertEquals(Command.MOVE, new MainBot(new Params().apply("KITE_SIM=0")).play(m.copy(), Protocol.touchedSite(m, 0), Long.MAX_VALUE).queen, "seat 1, v08");
        assertEquals("BUILD 0 TOWER", new MainBot(new Params().apply(V17_KITE)).play(m, Protocol.touchedSite(m, 0), Long.MAX_VALUE).queenLine(), "seat 1, played out");

        s.qx[0] = 1100; s.qy[0] = 350;
        for (int i = 0; i < 2; i++) s.cx[i] = s.qx[0] + 120 + 30 * i;
        assertEquals("BUILD 1 TOWER", new MainBot(new Params().apply("KITE_SIM=5")).play(s, -1, Long.MAX_VALUE).queenLine(), "out of reach: the flight");
    }

    /**
     * KITE_SIM's relabelling: the view of the player at seat 1, read from the referee's input, turned back to the global
     * seats equals the referee's state in every value the input shows (queens, HP, structures and their owners, tower HP and
     * range, barracks training, creeps in the referee's order); seat 0's view is the state itself.
     */
    @Test
    void toGlobalTurnsASeatOneViewBackIntoTheRefereesState() throws Exception {
        GameState g = cr.core.MapGen.generate(3, 4);
        Rules rules = new Rules();
        cr.bot.Bot[] bots = {cr.bot.BotFactory.create("v16"), cr.bot.BotFactory.create("rival1")};
        Feed[] feeds = {new Feed(), new Feed()};
        cr.core.InputReader[] in = {new cr.core.InputReader(feeds[0]), new cr.core.InputReader(feeds[1])};
        for (int p = 0; p < 2; p++) { feeds[p].push(Protocol.initInput(g)); in[p].readInit(); bots[p].init(in[p].state); }
        int checked = 0;
        for (int t = 0; t < 120 && !g.over; t++) {
            Command[] c = new Command[2];
            for (int p = 0; p < 2; p++) {
                feeds[p].push(Protocol.turnInput(g, p));
                in[p].readTurn();
                c[p] = bots[p].play(in[p].state, in[p].touchedSite, Long.MAX_VALUE);
            }
            for (int me = 0; me < 2; me++) {
                GameState out = new GameState();
                MainBot.toGlobal(in[me].state, out, me);
                for (int p = 0; p < 2; p++) {
                    // the input carries rounded positions (the state is fractional only before the first turn)
                    assertEquals(Math.round(g.qx[p]), out.qx[p], "t" + t); assertEquals(Math.round(g.qy[p]), out.qy[p], "t" + t);
                    assertEquals(g.hp[p], out.hp[p], "t" + t);
                }
                assertEquals(g.gold[me], out.gold[me], "own gold, t" + t);
                for (int i = 0; i < g.nSites; i++) {
                    assertEquals(g.stType[i], out.stType[i], "t" + t + " site " + i);
                    assertEquals(g.stOwner[i], out.stOwner[i], "t" + t + " site " + i);
                    assertEquals(g.towerHp[i], out.towerHp[i]); assertEquals(g.towerRange[i], out.towerRange[i]);
                    assertEquals(g.barrTraining[i], out.barrTraining[i]); assertEquals(g.barrProgress[i], out.barrProgress[i]);
                }
                assertEquals(g.nCreeps, out.nCreeps, "t" + t);
                for (int i = 0; i < g.nCreeps; i++) {
                    assertEquals(g.cOwner[i], out.cOwner[i], "t" + t + " creep " + i); assertEquals(g.cType[i], out.cType[i]);
                    assertEquals(Math.round(g.cx[i]), out.cx[i]); assertEquals(Math.round(g.cy[i]), out.cy[i]); assertEquals(g.cHp[i], out.cHp[i]);
                }
                if (g.nCreeps > 0 && me == 1) checked++;
            }
            rules.resolve(g, c[0], c[1]);
        }
        assertTrue(checked > 20, "turns with creeps compared: " + checked);
    }

    /** An in-memory input for InputReader (the referee's feed). */
    private static final class Feed extends java.io.InputStream {
        private byte[] data = new byte[0];
        private int pos;
        void push(String s) {
            byte[] b = s.getBytes(java.nio.charset.StandardCharsets.US_ASCII), n = new byte[data.length - pos + b.length];
            System.arraycopy(data, pos, n, 0, data.length - pos);
            System.arraycopy(b, 0, n, data.length - pos, b.length);
            data = n;
            pos = 0;
        }
        @Override public int read() { return pos < data.length ? data[pos++] & 0xff : -1; }
        @Override public int read(byte[] b, int off, int len) {
            if (pos >= data.length) return -1;
            int k = Math.min(len, data.length - pos);
            System.arraycopy(data, pos, b, off, k);
            pos += k;
            return k;
        }
    }

    /** The position turned by 180 degrees about the board's centre (our queen then starts bottom-right: seat 1). */
    private static GameState mirrored(GameState s) {
        GameState m = s.copy();
        for (int i = 0; i < s.nSites; i++) { m.sx[i] = Const.WIDTH - s.sx[i]; m.sy[i] = Const.HEIGHT - s.sy[i]; }
        for (int p = 0; p < 2; p++) { m.qx[p] = Const.WIDTH - s.qx[p]; m.qy[p] = Const.HEIGHT - s.qy[p]; }
        for (int i = 0; i < s.nCreeps; i++) { m.cx[i] = Const.WIDTH - s.cx[i]; m.cy[i] = Const.HEIGHT - s.cy[i]; }
        return m;
    }

    /** Two own knight barracks under v18's rule (TRAIN_NEAR=0): TRAIN_SYNC=1 trains both or neither; 0 trains whatever the gold allows, in id order. */
    @Test
    void trainSyncReleasesBothBarracksTogether() {
        GameState s = position();
        for (int i = 0; i < 2; i++) { s.stType[i] = Const.BARRACKS; s.stOwner[i] = 0; s.barrType[i] = Const.KNIGHT; }
        MainBot greedy = new MainBot(new Params().apply("TRAIN_SYNC=0,TRAIN_NEAR=0")), sync = new MainBot(new Params().apply("TRAIN_SYNC=1,TRAIN_NEAR=0"));
        s.gold[0] = 100;
        assertArrayEquals(new int[]{0}, greedy.train(s));
        assertArrayEquals(new int[0], sync.train(s), "100 gold covers one barracks: wait");
        s.gold[0] = 160;
        assertArrayEquals(new int[]{0, 1}, greedy.train(s));
        assertArrayEquals(new int[]{0, 1}, sync.train(s));
        s.barrTraining[0] = true;
        s.gold[0] = 200;
        assertArrayEquals(new int[]{1}, greedy.train(s));
        assertArrayEquals(new int[0], sync.train(s), "one barracks trains: wait for it");
        s.barrTraining[0] = false;
        s.stOwner[1] = 1;
        s.gold[0] = 100;
        assertArrayEquals(new int[]{0}, sync.train(s), "one own barracks: as greedy");
    }

    /** TRAIN_NEAR: with two own knight barracks only the one nearest the enemy queen trains, on its own gold; with one, v18's rule. */
    @Test
    void trainNearTrainsOnlyTheBarracksNearestTheEnemyQueen() {
        GameState s = position();
        for (int i = 0; i < 2; i++) { s.stType[i] = Const.BARRACKS; s.stOwner[i] = 0; s.barrType[i] = Const.KNIGHT; }
        MainBot near = new MainBot(new Params().apply("TRAIN_NEAR=1")), v18 = new MainBot(new Params().apply("TRAIN_NEAR=0"));
        s.gold[0] = 100;
        assertArrayEquals(new int[0], v18.train(s), "v18 waits for the gold of both");
        assertArrayEquals(new int[]{1}, near.train(s), "site 1 is the nearer to the enemy queen at 1800,900: it trains on its 80 gold");
        s.gold[0] = 200;
        assertArrayEquals(new int[]{1}, near.train(s), "the gold for both: still the nearest alone");
        s.gold[0] = 79;
        assertArrayEquals(new int[0], near.train(s));
        s.gold[0] = 200;
        s.barrTraining[1] = true;
        assertArrayEquals(new int[0], near.train(s), "the nearest trains: the other waits");
        s.barrTraining[1] = false;
        s.qx[1] = 300; s.qy[1] = 500;
        assertArrayEquals(new int[]{0}, near.train(s), "the enemy queen by site 0: site 0 trains");
        s.qx[1] = 1800; s.qy[1] = 900;
        s.nCreeps = 27;
        for (int i = 0; i < 27; i++) { s.cOwner[i] = 0; s.cType[i] = Const.KNIGHT; s.cHp[i] = 25; s.cx[i] = 1500; s.cy[i] = 900; }
        assertArrayEquals(new int[0], near.train(s), "27 alive + 4 > 30");
        s.nCreeps = 0;
        s.stOwner[1] = 1;
        s.gold[0] = 100;
        assertArrayEquals(new int[]{0}, near.train(s), "one own barracks: v18's rule");
    }

    /** The live cap: a wave is skipped when the creeps alive plus the wave would exceed 30 (the referee refuses the whole line). */
    @Test
    void trainKeepsWithinTheCreepLimit() {
        GameState s = position();
        s.stType[0] = Const.BARRACKS; s.stOwner[0] = 0; s.barrType[0] = Const.KNIGHT;
        s.gold[0] = 100;
        MainBot bot = new MainBot(new Params());
        s.nCreeps = 27;
        for (int i = 0; i < 27; i++) { s.cOwner[i] = 0; s.cType[i] = Const.KNIGHT; s.cHp[i] = 25; s.cx[i] = 1500; s.cy[i] = 900; }
        assertArrayEquals(new int[0], bot.train(s), "27 alive + 4 > 30");
        s.cOwner[26] = 1;
        assertArrayEquals(new int[]{0}, bot.train(s), "26 own alive + 4 = 30");
    }

    /** The ladder complete: the own mine A full, a knight barracks at B, the home tower at 100,100, the queen at 600,350. */
    private static GameState ladderComplete() {
        GameState s = position();
        s.stType[0] = Const.MINE; s.stOwner[0] = 0; s.mineRate[0] = 3; s.sMaxMine[0] = 3; s.sGold[0] = 300;
        s.stType[1] = Const.BARRACKS; s.stOwner[1] = 0; s.barrType[1] = Const.KNIGHT;
        site(s, 3, 100, 100, 0, 0);
        s.stType[3] = Const.TOWER; s.stOwner[3] = 0; s.towerHp[3] = 700; s.towerRange[3] = 400;
        s.qx[0] = 600; s.qy[0] = 350;
        return s;
    }

    private static final String LADDER_DONE = "MINES_FIRST=0,INCOME_TARGET=2,MAX_TOWERS=0,BARRACKS=1,ROUTE=0,THREAT_TOWERS_NEAR=0";

    /**
     * SAFE_LADDER (2026-11-07, docs/data/study-2026-11-07-tower-fire): the ladder wants a third tower and its only free
     * site is D (1500,700) on the enemy half. The straight walk from the queen (600,350) to D passes 44 from an enemy
     * tower E (1100,500, range 300) whose range misses D's centre, so v10 walks through it. SAFE_LADDER=1 drops D and
     * pumps the home tower; with E off the walk (1100,900) it takes D, SAFE_LADDER=2 never does.
     */
    @Test
    void safeLadderKeepsTheQueenOutOfTheEnemyBase() {
        GameState s = ladderComplete();
        s.stType[2] = Const.TOWER; s.stOwner[2] = 0; s.towerHp[2] = 700; s.towerRange[2] = 400;
        site(s, 4, 1500, 700, 300, 3);
        site(s, 5, 1100, 500, 0, 0);
        s.stType[5] = Const.TOWER; s.stOwner[5] = 1; s.towerHp[5] = 500; s.towerRange[5] = 300;
        String p = "MINES_FIRST=0,INCOME_TARGET=2,MAX_TOWERS=3,BARRACKS=1,ROUTE=0,THREAT_TOWERS_NEAR=0";
        assertEquals("BUILD 4 TOWER", queen(s, p + ",SAFE_LADDER=0"), "v10: D through E's range");
        assertEquals("BUILD 3 TOWER", queen(s, p + ",SAFE_LADDER=1"), "the walk to D crosses E's range: pump");
        assertEquals("BUILD 3 TOWER", queen(s, p + ",SAFE_LADDER=2"));
        s.sy[5] = 900;
        assertEquals("BUILD 4 TOWER", queen(s, p + ",SAFE_LADDER=1"), "E off the walk: D");
        assertEquals("BUILD 3 TOWER", queen(s, p + ",SAFE_LADDER=2"), "never a site on the enemy half");
        s.qx[0] = 900; s.qy[0] = 800;
        assertEquals("BUILD 3 TOWER", queen(s, p + ",SAFE_LADDER=1"), "the queen inside E's range: every walk starts in it");
        s.clearStructure(2);
        assertEquals("BUILD 2 TOWER", queen(s, p + ",SAFE_LADDER=1"), "C on our half stays a target from inside the range");
    }

    /** The position mirrored through the board's centre (x -> 1920 - x, y -> 1000 - y): our home becomes the bottom-right corner. */
    private static GameState mirror(GameState s) {
        GameState m = s.copy();
        for (int i = 0; i < m.nSites; i++) { m.sx[i] = Const.WIDTH - s.sx[i]; m.sy[i] = Const.HEIGHT - s.sy[i]; }
        for (int p = 0; p < 2; p++) { m.qx[p] = Const.WIDTH - s.qx[p]; m.qy[p] = Const.HEIGHT - s.qy[p]; }
        for (int i = 0; i < m.nCreeps; i++) { m.cx[i] = Const.WIDTH - s.cx[i]; m.cy[i] = Const.HEIGHT - s.cy[i]; }
        return m;
    }

    /**
     * WAVE_ANCHOR's position: the tower phase (income 3, a knight barracks at (150,450)) with one own tower at (100,100),
     * the queen at (500,350), an enemy knight barracks standing, turn 20. v11's target is B (680,160), nearest the midpoint
     * (250,175) of the queen and the home corner; the anchor at her height, (250,350) for 50 and (0,350) for 100, takes C
     * (300,700) instead.
     */
    private static GameState anchorPosition() {
        GameState s = position();
        s.stType[0] = Const.MINE; s.stOwner[0] = 0; s.mineRate[0] = 3;   // income 3: the tower phase
        site(s, 3, 150, 450, 0, 0); s.stType[3] = Const.BARRACKS; s.stOwner[3] = 0; s.barrType[3] = Const.KNIGHT;
        site(s, 4, 1600, 800, 0, 0); s.stType[4] = Const.BARRACKS; s.stOwner[4] = 1; s.barrType[4] = Const.KNIGHT;
        site(s, 5, 100, 100, 0, 0); s.stType[5] = Const.TOWER; s.stOwner[5] = 0; s.towerHp[5] = 700; s.towerRange[5] = 400;
        s.turn = 20;
        return s;
    }

    /**
     * The ladder's tower target nearest its point, as v12-v14 (SITE_NEAR, 50 by default in v15-v19 and 100 since v20, also
     * counts the towers that stand), with v17's ladder and pump (MINE_WAIT, WAVE_TOWER_HP and WAVE_LEAD are v18's) and
     * without v21's towers before the second mine (RUSH_TOWERS: these positions show an enemy knight barracks) and v22's
     * archers (ARCHERS: one of them closes the first-wave window by turning that barracks into a giant barracks).
     */
    private static final String ANCHOR_PLAIN = "MINES_FIRST=1,ROUTE=0,SITE_NEAR=0,WAVE_ANCHOR=0,MINE_WAIT=0,WAVE_TOWER_HP=0,WAVE_LEAD=0,RUSH_TOWERS=0,ARCHERS=0", ANCHOR_ON = ANCHOR_PLAIN + ",WAVE_UNTIL=50,WAVE_ANCHOR=";

    /**
     * WAVE_ANCHOR (2026-11-07, docs/data/exp-2026-11-07-meet-back) on {@link #anchorPosition()}, on both sides of the board.
     * Outside the window (past WAVE_UNTIL, no enemy knight barracks or knight), for the first tower, in the mine phase and for
     * the first barracks the target is v11's.
     */
    @Test
    void waveAnchorKeepsTheTowerTargetsBack() {
        String p = ANCHOR_PLAIN, on = ANCHOR_ON;
        GameState s = anchorPosition();
        for (GameState x : new GameState[]{s, mirror(s)}) {
            assertEquals("BUILD 1 TOWER", queen(x, p), "v11: B, nearest the midpoint toward the home corner");
            assertEquals("BUILD 1 TOWER", queen(x, p + ",WAVE_ANCHOR=0"), "0 is v11");
            assertEquals("BUILD 2 TOWER", queen(x, on + 50), "the anchor halfway back at her height: C");
            assertEquals("BUILD 2 TOWER", queen(x, on + 100), "the anchor on the back edge: C");
            assertEquals("BUILD 1 TOWER", queen(x, p + ",WAVE_UNTIL=20,WAVE_ANCHOR=50"), "turn 20 is past a window to 20");
            assertEquals("BUILD 2 TOWER", queen(x, p + ",WAVE_UNTIL=21,WAVE_ANCHOR=50"), "turn 20 is inside a window to 21");
            assertEquals("BUILD 2 TOWER", queen(x, p + ",WAVE_UNTIL=0,WAVE_ANCHOR=50"), "WAVE_UNTIL=0: no end");
            assertEquals("BUILD 2 TOWER", queen(x, "MINES_FIRST=1,ROUTE=0"), "the defaults since v12: the anchor at 50 to turn 30");
        }
        // A free site G (100,780) near the back edge: v11 keeps B, the anchor at 50 takes C, at 100 G.
        GameState g = anchorPosition();
        site(g, 6, 100, 780, 0, 0);
        for (GameState x : new GameState[]{g, mirror(g)}) {
            assertEquals("BUILD 1 TOWER", queen(x, p), "v11 still B");
            assertEquals("BUILD 2 TOWER", queen(x, on + 50), "C, 354 from (250,350)");
            assertEquals("BUILD 6 TOWER", queen(x, on + 100), "G, 442 from (0,350)");
        }
        // The window opens on an enemy knight barracks or an enemy knight only.
        s.barrType[4] = Const.GIANT;
        assertEquals("BUILD 1 TOWER", queen(s, on + 50), "no enemy knight barracks or knight: the window is closed");
        s.nCreeps = 1; s.cOwner[0] = 0; s.cType[0] = Const.KNIGHT; s.cHp[0] = 25; s.cx[0] = 1500; s.cy[0] = 700;
        assertEquals("BUILD 1 TOWER", queen(s, on + 50), "our own knight does not open it");
        s.cOwner[0] = 1; s.cType[0] = Const.GIANT;
        assertEquals("BUILD 1 TOWER", queen(s, on + 50), "an enemy giant does not open it");
        s.cType[0] = Const.KNIGHT;
        assertEquals("BUILD 2 TOWER", queen(s, on + 50), "an enemy knight on the board opens it");
        s.nSites = 5;   // no own tower: the first tower keeps v11's choice
        assertEquals("BUILD 1 TOWER", queen(s, on + 50), "the first tower is v11's");
        assertEquals("BUILD 1 TOWER", queen(s, p), "v11 without a tower");
        // The mine phase and the first barracks keep v11's choice: a free site D (600,100) nearest the midpoint.
        GameState mine = anchorPosition();
        mine.mineRate[0] = 2;   // income 2: the mine phase
        site(mine, 6, 600, 100, 300, 3);
        assertEquals("BUILD 6 MINE", queen(mine, p), "v11: the gold site D");
        assertEquals("BUILD 6 MINE", queen(mine, on + 50), "the mine phase is v11's");
        GameState bar = anchorPosition();
        bar.stOwner[3] = 1;     // no own barracks
        site(bar, 6, 600, 100, 0, 0);
        assertEquals("BUILD 6 BARRACKS-KNIGHT", queen(bar, p), "v11: the first barracks at D");
        assertEquals("BUILD 6 BARRACKS-KNIGHT", queen(bar, on + 50), "the first barracks is v11's");
    }

    /** Follows the bot's commands for some turns with the sites-only step (the units stand still) and returns the position. */
    private static GameState follow(GameState from, String params, int turns) {
        GameState s = from.copy();
        MainBot bot = new MainBot(new Params().apply(params));
        cr.core.Physics ph = new cr.core.Physics();
        for (int t = 0; t < turns; t++) {
            int touched = Protocol.touchedSite(s, 0);
            Command c = bot.play(s, touched, Long.MAX_VALUE);
            if (c.queen == Command.MOVE || c.queen == Command.BUILD && c.site != touched) {
                ph.queenStep(s, s.qx[0], s.qy[0], c.queen == Command.MOVE ? c.x : s.sx[c.site], c.queen == Command.MOVE ? c.y : s.sy[c.site], 5);
                s.qx[0] = ph.rx;
                s.qy[0] = ph.ry;
            }
            s.turn++;
        }
        return s;
    }

    /**
     * HOLD_OVERLAP (2026-11-10, docs/data/exp-2026-11-10-overlap): own towers A (range 300) and B at 700 HP, an enemy
     * knight 400 from the queen, turn 60: the ladder gate's hold. Touching A from the west she stands under A alone and
     * v13 holds there; with a reach of three steps she walks to where B covers her too, with one step she stays. Standing
     * between the towers under A alone, v13 walks to A, her nearest; B's touch point lies under both and is taken, unless
     * the knight is within 250 of it. The touched tower below 700 is the touch rule's top-up first.
     */
    @Test
    void holdOverlapStandsWhereTheTowersOverlap() {
        String plain = "ROUTE=0,IDLE_OVERLAP=0,HOLD_OVERLAP=0";   // v13: the hold at her nearest tower (300 and 1 by default since v14)
        GameState s = position();
        s.turn = 60;
        for (int i : new int[]{0, 1}) { s.stType[i] = Const.TOWER; s.stOwner[i] = 0; s.towerHp[i] = 700; }
        s.towerRange[0] = 300; s.towerRange[1] = 350;
        s.qx[0] = 350 - 70 - Const.QUEEN_RADIUS - 2; s.qy[0] = 350;   // touching A from the west, 472 from B
        s.nCreeps = 1; s.cOwner[0] = 1; s.cType[0] = Const.KNIGHT; s.cHp[0] = 25; s.cx[0] = 650; s.cy[0] = 550;   // 449 from her
        assertEquals(0, Protocol.touchedSite(s, 0));
        assertEquals(1, MainBot.cover(s, s.qx[0], s.qy[0]));
        assertEquals("BUILD 0 TOWER", queen(s, plain), "v13: the hold at her nearest tower, under A alone");
        assertEquals("BUILD 0 TOWER", queen(s, plain + ",HOLD_OVERLAP=60"), "one step reaches no better spot: v13's command");
        assertTrue(queen(s, plain + ",HOLD_OVERLAP=180").startsWith("MOVE"), "three steps reach the overlap: " + queen(s, plain + ",HOLD_OVERLAP=180"));
        assertTrue(queen(s, "ROUTE=0").startsWith("MOVE"), "the defaults search five steps since v14");
        GameState after = follow(s, plain + ",HOLD_OVERLAP=180", 3);
        assertEquals(2, MainBot.cover(after, after.qx[0], after.qy[0]), "after three turns both towers cover her at " + after.qx[0] + "," + after.qy[0]);
        GameState stays = follow(after, plain + ",HOLD_OVERLAP=180", 3);
        assertEquals(2, MainBot.cover(stays, stays.qx[0], stays.qy[0]), "and she keeps the cover");

        GameState low = s.copy();
        low.towerHp[0] = 600;
        assertEquals("BUILD 0 TOWER", queen(low, plain + ",HOLD_OVERLAP=180"), "the touched tower below 700: the touch rule's top-up first");
        // Touching her own mine C under A alone: the upgrade is the touch rule's.
        GameState mine = s.copy();
        mine.stType[2] = Const.MINE; mine.stOwner[2] = 0; mine.mineRate[2] = 1;
        mine.qx[0] = 300; mine.qy[0] = 700 - 70 - Const.QUEEN_RADIUS - 2;
        mine.cx[0] = 700; mine.cy[0] = 700;   // 413 from her
        assertEquals(2, Protocol.touchedSite(mine, 0));
        assertEquals(1, MainBot.cover(mine, mine.qx[0], mine.qy[0]));
        assertEquals("BUILD 2 MINE", queen(mine, plain + ",HOLD_OVERLAP=300"), "the touch rule's upgrade first");

        GameState t = s.copy();
        t.towerRange[1] = 200;
        t.qx[0] = 540; t.qy[0] = 330;   // 191 from A, 220 from B: under A alone
        t.cx[0] = 540; t.cy[0] = 730;
        assertEquals(-1, Protocol.touchedSite(t, 0));
        assertEquals(1, MainBot.cover(t, t.qx[0], t.qy[0]));
        assertEquals("BUILD 0 TOWER", queen(t, plain), "v13: her nearest tower A, where A alone covers her");
        assertEquals("BUILD 1 TOWER", queen(t, plain + ",HOLD_OVERLAP=180"), "B's touch point lies under both towers");
        t.cx[0] = 800; t.cy[0] = 100;   // 347 from her, 229 from B's touch point
        assertNotEquals("BUILD 1 TOWER", queen(t, plain + ",HOLD_OVERLAP=180"), "no spot within 250 of the knight");
        t.cx[0] = 540; t.cy[0] = 530;   // 200 from her: the kiting's turn
        assertTrue(queen(t, plain + ",HOLD_OVERLAP=180").startsWith("MOVE"), "a knight within 250 under A's cover: a kiting step");
    }

    /**
     * The tower phase with two own towers: an own mine at (150,150) with rate 3 (the income target met), an own knight
     * barracks at (450,900), own towers T1 (900,300) and T2 (1100,550) with a range of 300, the queen at (600,700). Free
     * sites: X (300,300), 50 from the ladder's midpoint (300,350) and under no tower; Z (700,250), 412 from it and under
     * T1; Y (850,550), 585 from it and under both.
     */
    private static GameState towerSites() {
        GameState s = new GameState();
        site(s, 0, 150, 150, 300, 3); s.stType[0] = Const.MINE; s.stOwner[0] = 0; s.mineRate[0] = 3;
        site(s, 1, 450, 900, 0, 0); s.stType[1] = Const.BARRACKS; s.stOwner[1] = 0; s.barrType[1] = Const.KNIGHT;
        site(s, 2, 300, 300, 300, 3);
        site(s, 3, 850, 550, 300, 3);
        site(s, 4, 700, 250, 0, 0);
        for (int i : new int[]{5, 6}) {
            site(s, i, i == 5 ? 900 : 1100, i == 5 ? 300 : 550, 0, 0);
            s.stType[i] = Const.TOWER; s.stOwner[i] = 0; s.towerHp[i] = 300; s.towerRange[i] = 300;
        }
        s.qx[0] = 600; s.qy[0] = 700;
        s.qx[1] = 1800; s.qy[1] = 900;
        for (int p = 0; p < 2; p++) { s.active[p] = true; s.hp[p] = s.score[p] = 100; }
        s.gold[0] = 100; s.gold[1] = 100;
        return s;
    }

    /**
     * SITE_NEAR (2026-11-10, docs/data/exp-2026-11-10-tower-sites) on {@link #towerSites()}, on both sides of the board.
     * v14's ladder takes X, nearest its midpoint. SITE_NEAR=P adds P % of the distance to the second-nearest own tower (the
     * nearest while one stands). The first tower, the mine phase and the first barracks keep v14's choice; in the first-wave
     * window the distance is taken to the anchor; the planner's next target counts the tower being built. SITE_NEAR=50 was
     * the default of v15-v19; v20's is 100 (experiment 2026-11-17, docs/data/exp-2026-11-17-press-towers).
     */
    @Test
    void siteNearChoosesTheTowersSites() {
        String p = "MINES_FIRST=1,BARRACKS=1,ROUTE=0,SITE_NEAR=0,MINE_WAIT=0";   // v14's ladder (SITE_NEAR=50 by default in v15-v19 and 100 since v20, MINE_WAIT=30 since v18)
        GameState s = towerSites();
        assertEquals(-1, Protocol.touchedSite(s, 0));
        assertEquals(0, MainBot.cover(s, 300, 300));
        assertEquals(1, MainBot.cover(s, 700, 250));
        assertEquals(2, MainBot.cover(s, 850, 550));
        for (GameState x : new GameState[]{s, mirror(s)}) {
            assertEquals("BUILD 2 TOWER", queen(x, p), "v14: X, nearest the midpoint");
            assertEquals("BUILD 2 TOWER", queen(x, p + ",SITE_NEAR=50"), "X 50 + 419, Z 412 + 250, Y 585 + 127");
            assertEquals("BUILD 3 TOWER", queen(x, p + ",SITE_NEAR=100"), "X 50 + 838, Z 412 + 500, Y 585 + 255");
            assertEquals("BUILD 3 TOWER", queen(x, p + ",SITE_NEAR=200"));
        }
        // The defaults: SITE_NEAR=50 in v15-v19, 100 since v20. With the queen at (900,800) the midpoint is (450,400): v14 takes
        // X, 180 from it; v15 takes Z (292 + 250) before Y (427 + 127) and X (180 + 419); v20 takes Y (427 + 255) before Z
        // (292 + 500) and X (180 + 838).
        GameState far = s.copy();
        far.qx[0] = 900; far.qy[0] = 800;
        for (GameState x : new GameState[]{far, mirror(far)}) {
            assertEquals(-1, Protocol.touchedSite(x, 0));
            assertEquals("BUILD 2 TOWER", queen(x, p), "v14: X");
            assertEquals("BUILD 4 TOWER", queen(x, "MINES_FIRST=1,BARRACKS=1,ROUTE=0,SITE_NEAR=50"), "the default of v15-v19: Z");
            assertEquals("BUILD 4 TOWER", queen(x, p + ",SITE_NEAR=50"));
            assertEquals("BUILD 3 TOWER", queen(x, "MINES_FIRST=1,BARRACKS=1,ROUTE=0,SITE_NEAR=100"), "the default since v20: Y");
            assertEquals("BUILD 3 TOWER", queen(x, p + ",SITE_NEAR=100"));
        }
        // One own tower (T2 is a mine): the distance to the nearest own tower counts.
        GameState one = s.copy();
        one.stType[6] = Const.MINE; one.mineRate[6] = 1;
        for (GameState x : new GameState[]{one, mirror(one)}) {
            assertEquals("BUILD 2 TOWER", queen(x, p), "v14 with one tower");
            assertEquals("BUILD 2 TOWER", queen(x, p + ",SITE_NEAR=50"), "X 50 + 300, Z 412 + 103");
            assertEquals("BUILD 4 TOWER", queen(x, p + ",SITE_NEAR=100"), "X 50 + 600, Z 412 + 206, Y 585 + 255");
        }
        // No own tower: the first tower is v14's.
        GameState none = one.copy();
        none.stType[5] = Const.MINE; none.mineRate[5] = 1;
        assertEquals("BUILD 2 TOWER", queen(none, p + ",SITE_NEAR=200"), "the first tower is v14's");
        // The mine phase and the first barracks keep v14's choice.
        GameState mine = s.copy();
        mine.mineRate[0] = 2;
        assertEquals("BUILD 2 MINE", queen(mine, p), "v14: the gold site X");
        assertEquals("BUILD 2 MINE", queen(mine, p + ",SITE_NEAR=200"), "the mine phase is v14's");
        GameState bar = s.copy();
        bar.clearStructure(1);
        assertEquals("BUILD 2 BARRACKS-KNIGHT", queen(bar, p), "v14: the first barracks at X");
        assertEquals("BUILD 2 BARRACKS-KNIGHT", queen(bar, p + ",SITE_NEAR=200"), "the first barracks is v14's");
        // The first-wave window (turn 20, an enemy knight barracks): the distance is taken to the anchor (300,700).
        GameState wave = s.copy();
        wave.turn = 20;
        site(wave, 7, 1600, 800, 0, 0); wave.stType[7] = Const.BARRACKS; wave.stOwner[7] = 1; wave.barrType[7] = Const.KNIGHT;
        for (GameState x : new GameState[]{wave, mirror(wave)}) {
            assertEquals("BUILD 2 TOWER", queen(x, p), "v14 in the window: X, 400 from the anchor");
        }
        // The planner's next target after a tower at Z, from her landing (620,320): no tower stands, the free sites are Y and
        // Q (150,450). v14 takes Q, 331 from the midpoint (310,160); the tower being built at Z counts as the nearest tower.
        GameState plan = none.copy();
        plan.stType[2] = Const.MINE; plan.stOwner[2] = 0; plan.mineRate[2] = 1;
        site(plan, 7, 150, 450, 0, 0);
        GameState planM = mirror(plan);
        assertEquals(7, RoutePlanner.nextTarget(plan, 4, "TOWER", 620, 320, 0, 0, new Params().apply(p)), "v14: Q");
        assertEquals(7, RoutePlanner.nextTarget(plan, 4, "TOWER", 620, 320, 0, 0, new Params().apply(p + ",SITE_NEAR=100")), "Q 331 + 585, Y 666 + 335");
        assertEquals(3, RoutePlanner.nextTarget(plan, 4, "TOWER", 620, 320, 0, 0, new Params().apply(p + ",SITE_NEAR=200")), "Q 331 + 1170, Y 666 + 671");
        assertEquals(3, RoutePlanner.nextTarget(planM, 4, "TOWER", Const.WIDTH - 620, Const.HEIGHT - 320, Const.WIDTH, Const.HEIGHT,
            new Params().apply(p + ",SITE_NEAR=200")), "the same on the right side");
        assertEquals(7, RoutePlanner.nextTarget(plan, 4, "BARRACKS-KNIGHT", 620, 320, 0, 0, new Params().apply(p + ",SITE_NEAR=200")),
            "a barracks at Z is no tower: v14's Q");
    }

    /**
     * IDLE_OVERLAP on the complete ladder: the home tower H (100,100) stands alone, the towers D (900,500) and E (1100,400)
     * cover each other. v13 idles at H; IDLE_OVERLAP at D, the better covered of the two nearer the home corner, or at E
     * when D lies inside an enemy tower's range.
     */
    @Test
    void idleOverlapChoosesTheIdleTower() {
        GameState s = ladderComplete();
        site(s, 4, 900, 500, 0, 0); s.stType[4] = Const.TOWER; s.stOwner[4] = 0; s.towerHp[4] = 700; s.towerRange[4] = 400;
        site(s, 5, 1100, 400, 0, 0); s.stType[5] = Const.TOWER; s.stOwner[5] = 0; s.towerHp[5] = 700; s.towerRange[5] = 400;
        String v13 = LADDER_DONE + ",IDLE_OVERLAP=0";   // the idle tower nearest home (IDLE_OVERLAP=1 by default since v14)
        assertEquals("BUILD 3 TOWER", queen(s, v13), "v13: the tower nearest home");
        assertEquals("BUILD 4 TOWER", queen(s, v13 + ",IDLE_OVERLAP=1"), "D and E cover each other; D is nearer the corner");
        assertEquals("BUILD 4 TOWER", queen(s, LADDER_DONE), "the default since v14");
        site(s, 6, 1000, 800, 0, 0); s.stType[6] = Const.TOWER; s.stOwner[6] = 1; s.towerHp[6] = 500; s.towerRange[6] = 400;   // 316 from D, 412 from E
        assertEquals("BUILD 5 TOWER", queen(s, v13 + ",IDLE_OVERLAP=1"), "D lies inside an enemy tower's range: E is the idle tower");
    }

    /**
     * DEAD_MINE (2026-11-14): the top-up of a full tower (800 HP at A, the idle rule's) becomes a walk to the gold site D
     * within reach under A's cover; not from a tower below DEAD_HP (the touch rule's real top-up), not with a knight within
     * DEAD_CLEAR (the hold stands) unless DEAD_CLEAR is lowered or the knight is dying (DEAD_CLEAR_HP), never under a threat.
     * The bot keeps the site: on the way the walk goes on, on arrival the mine is built before the touch rule's tower, an own
     * mine below its maximum is upgraded, and a full mine ends the errand.
     */
    @Test
    void deadMineTurnsFullTowerTopUpsIntoMines() {
        String base = "ROUTE=0,IDLE_OVERLAP=0,HOLD_OVERLAP=0,MINES_FIRST=0,BARRACKS=0,INCOME_TARGET=0,MAX_TOWERS=2,DEAD_MINE=0,DEAD_CLEAR_HP=0";   // v15: no errand
        GameState s = position();
        s.turn = 60;
        site(s, 3, 600, 500, 300, 3);   // D: a gold site 211 from the queen at A's touch point, 292 from A
        for (int i : new int[]{0, 1}) { s.stType[i] = Const.TOWER; s.stOwner[i] = 0; s.towerHp[i] = 800; s.towerRange[i] = 400; }
        s.qx[0] = 350 + 70 + Const.QUEEN_RADIUS + 2; s.qy[0] = 350;   // touching A from the east
        assertEquals(0, Protocol.touchedSite(s, 0));
        assertEquals("BUILD 0 TOWER", queen(s, base), "v15: the idle queen pumps the full tower");
        assertEquals("BUILD 3 MINE", queen(s, base + ",DEAD_MINE=300"), "the gold site under cover within 300 instead");
        assertEquals("BUILD 0 TOWER", queen(s, base + ",DEAD_MINE=150"), "no site within 150");
        GameState low = s.copy();
        low.towerHp[0] = 600;
        assertEquals("BUILD 0 TOWER", queen(low, base + ",DEAD_MINE=300"), "a tower below 700: the touch rule's real top-up");
        low.towerHp[0] = 780;
        assertEquals("BUILD 0 TOWER", queen(low, base + ",DEAD_MINE=300,DEAD_HP=790"), "780 is below DEAD_HP=790");
        low.towerHp[0] = 795;
        assertEquals("BUILD 3 MINE", queen(low, base + ",DEAD_MINE=300,DEAD_HP=790"), "795 is a dead top-up at DEAD_HP=790");
        GameState own = s.copy();
        own.stType[3] = Const.MINE; own.stOwner[3] = 0; own.mineRate[3] = 1;
        assertEquals("BUILD 3 MINE", queen(own, base + ",DEAD_MINE=300"), "an own mine below its maximum is a target too");
        own.mineRate[3] = 3;
        assertEquals("BUILD 0 TOWER", queen(own, base + ",DEAD_MINE=300"), "a full mine is not");
        GameState far = s.copy();
        site(far, 4, 650, 330, 300, 3);   // E: 199 from the queen (nearer than D), 301 from A (covered), 173 from B
        assertEquals("BUILD 4 MINE", queen(far, base + ",DEAD_MINE=300"), "the nearest gold site, E");
        far.stOwner[1] = 1; far.towerHp[1] = 200; far.towerRange[1] = 200;   // B is the enemy's tower of range 200: E lies in it, D and A do not
        assertEquals("BUILD 3 MINE", queen(far, base + ",DEAD_MINE=300,MAX_TOWERS=1"), "E lies under the enemy tower B: D instead (the ladder complete with one tower)");
        // The gate's state: a knight within 500 (none within 250) keeps her at the tower unless DEAD_CLEAR allows it.
        GameState gate = s.copy();
        gate.nCreeps = 1; gate.cOwner[0] = 1; gate.cType[0] = Const.KNIGHT; gate.cHp[0] = 25; gate.cx[0] = 900; gate.cy[0] = 450;   // 459 from her
        assertEquals("BUILD 0 TOWER", queen(gate, base + ",DEAD_MINE=300"), "a knight within DEAD_CLEAR=500: the hold's top-up stands");
        assertEquals("BUILD 3 MINE", queen(gate, base + ",DEAD_MINE=300,DEAD_CLEAR=250"), "DEAD_CLEAR=250: the mine");
        gate.cHp[0] = 8;
        assertEquals("BUILD 3 MINE", queen(gate, base + ",DEAD_MINE=300,DEAD_CLEAR_HP=11"), "a dying knight does not count");
        gate.cHp[0] = 25; gate.cx[0] = 650; gate.cy[0] = 350;   // 198 from her: a threat
        String threatened = queen(gate, base + ",DEAD_MINE=300,DEAD_CLEAR=250");
        assertTrue(threatened.startsWith("MOVE") || threatened.equals("BUILD 0 TOWER"), "under a threat: the kiting step or the flight, no errand: " + threatened);

        // The errand over turns, one bot: set out from A (the hold, a knight within 500, DEAD_CLEAR=250, the ladder wanting a
        // third tower), the walk goes on between the sites, on arrival the mine comes before the touch rule's tower, then the
        // upgrade, and the full mine ends it.
        GameState run = s.copy();
        run.nCreeps = 1; run.cOwner[0] = 1; run.cType[0] = Const.KNIGHT; run.cHp[0] = 25; run.cx[0] = 900; run.cy[0] = 450;
        Params p = new Params().apply(base + ",DEAD_MINE=300,DEAD_CLEAR=250,MAX_TOWERS=3");
        MainBot bot = new MainBot(p);
        assertEquals("BUILD 0 TOWER", new MainBot(new Params().apply(base + ",MAX_TOWERS=3")).play(run, 0, Long.MAX_VALUE).queenLine(), "v15 in the gate's state: the hold at A");
        assertEquals("BUILD 3 MINE", bot.play(run, 0, Long.MAX_VALUE).queenLine(), "sets out for D");
        run.qx[0] = 520; run.qy[0] = 420;   // between A and D, touching neither
        assertEquals(-1, Protocol.touchedSite(run, 0));
        assertEquals("BUILD 3 MINE", bot.play(run, -1, Long.MAX_VALUE).queenLine(), "the walk goes on");
        run.qx[0] = 600 - 70 - Const.QUEEN_RADIUS - 2; run.qy[0] = 500;   // touching D from the west
        assertEquals(3, Protocol.touchedSite(run, 0));
        assertEquals("BUILD 3 TOWER", new MainBot(new Params().apply(base + ",MAX_TOWERS=3")).play(run, 3, Long.MAX_VALUE).queenLine(), "a fresh bot: the touch rule's third tower on D");
        assertEquals("BUILD 3 MINE", bot.play(run, 3, Long.MAX_VALUE).queenLine(), "the errand's mine first");
        run.stType[3] = Const.MINE; run.stOwner[3] = 0; run.mineRate[3] = 1;
        assertEquals("BUILD 3 MINE", bot.play(run, 3, Long.MAX_VALUE).queenLine(), "the touch rule upgrades it");
        run.mineRate[3] = 3;
        assertEquals("BUILD 0 TOWER", bot.play(run, 3, Long.MAX_VALUE).queenLine(), "full: the errand ends, the hold's walk back to A");
        // A threat ends the errand too.
        MainBot fled = new MainBot(p);
        run.stType[3] = Const.NONE; run.stOwner[3] = -1; run.mineRate[3] = 0; run.qx[0] = 452; run.qy[0] = 350;
        assertEquals("BUILD 3 MINE", fled.play(run, 0, Long.MAX_VALUE).queenLine());
        run.qx[0] = 520; run.qy[0] = 420; run.cx[0] = 650; run.cy[0] = 350;   // the knight 148 from her
        String flight = fled.play(run, -1, Long.MAX_VALUE).queenLine();
        assertTrue(flight.startsWith("MOVE") || flight.equals("BUILD 0 TOWER"), "under a threat: the kiting step or the flight, the errand dropped: " + flight);
        run.cx[0] = 900;
        assertEquals("BUILD 0 TOWER", fled.play(run, -1, Long.MAX_VALUE).queenLine(), "the errand is over: the hold's walk to A, no new errand off a walk");
    }

    /**
     * The wave rule's position (experiment 2026-11-15, docs/data/exp-2026-11-15-wave-lead): {@link #anchorPosition()} with the
     * queen touching her only tower (site 5 at 100,100) at 484 HP, turn 18; the ladder's next site is B (680,160) for a
     * tower, a straight walk of 7 turns (482 less the 105 of the touch, by 60), so the second tower needs 8 turns.
     */
    private static GameState wavePosition() {
        GameState s = anchorPosition();
        s.turn = 18;
        s.towerHp[5] = 484; s.towerRange[5] = 400;
        s.qx[0] = 100 + 70 + Const.QUEEN_RADIUS + 2; s.qy[0] = 100;
        return s;
    }

    private static void knight(GameState s, int x, int y) {
        s.nCreeps = 1; s.cOwner[0] = 1; s.cType[0] = Const.KNIGHT; s.cHp[0] = 25; s.cx[0] = x; s.cy[0] = y;
    }

    /**
     * WAVE_TOWER_HP with WAVE_LEAD=0, v16's retired cap: while one own tower stands and a knight wave is coming (the enemy
     * knight barracks trains, or a knight is out), the touched tower is topped up only below the cap; then the ladder walks.
     */
    @Test
    void waveTowerHpEndsTheFirstTowersTopUpsWhileAWaveComes() {
        String p = ANCHOR_PLAIN;
        for (GameState s : new GameState[]{wavePosition(), mirror(wavePosition())}) {
            assertEquals(5, Protocol.touchedSite(s, 0));
            assertEquals("BUILD 5 TOWER", queen(s, p + ",WAVE_TOWER_HP=400"), "the enemy barracks idle, no knight out: no wave, the top-up");
            s.barrTraining[4] = true; s.barrProgress[4] = 1;
            assertEquals("BUILD 5 TOWER", queen(s, p), "v17: the top-up to 700");
            assertEquals("BUILD 1 TOWER", queen(s, p + ",WAVE_TOWER_HP=400"), "the barracks trains and the tower has 484: the ladder's walk to B");
            assertEquals("BUILD 5 TOWER", queen(s, p + ",WAVE_TOWER_HP=500"), "484 is below a cap of 500");
            s.barrTraining[4] = false; s.barrProgress[4] = 0;
            knight(s, s.qx[0] < 960 ? 1700 : 220, s.qx[0] < 960 ? 900 : 100);
            assertEquals("BUILD 1 TOWER", queen(s, p + ",WAVE_TOWER_HP=400"), "a knight is out, however far");
            s.stType[1] = Const.TOWER; s.stOwner[1] = 0; s.towerHp[1] = 300; s.towerRange[1] = 300;
            assertEquals("BUILD 5 TOWER", queen(s, p + ",WAVE_TOWER_HP=400"), "two towers stand: v17's top-up");
        }
    }

    /**
     * WAVE_LEAD: the top-ups end only when the wave's straight ETA to the next tower site B is below the turns the tower
     * needs (8) plus the lead. A knight 1000 from B is 7.5 turns away, one 1427 away 11.8; the enemy barracks, 1121 from B,
     * is 8.7 turns of walk plus the turns left of its training.
     */
    @Test
    void waveLeadLeavesTheFirstTowerOnlyWhenTheWaveWouldBeatTheSecond() {
        String p = ANCHOR_PLAIN + ",WAVE_TOWER_HP=400,WAVE_LEAD=";
        for (int side = 0; side < 2; side++) {
            GameState s = wavePosition();
            assertEquals("BUILD 5 TOWER", queen(side == 0 ? s : mirror(s), p + 2), "no wave in sight: the full pump");
            knight(s, 1680, 160);
            assertEquals("BUILD 1 TOWER", queen(side == 0 ? s : mirror(s), p + 2), "7.5 turns away against 8 + 2: she leaves for B");
            assertEquals("BUILD 1 TOWER", queen(side == 0 ? s : mirror(s), p + 1), "7.5 against 8 + 1");
            knight(s, 1900, 900);
            assertEquals("BUILD 5 TOWER", queen(side == 0 ? s : mirror(s), p + 2), "11.8 turns away: the top-up");
            assertEquals("BUILD 1 TOWER", queen(side == 0 ? s : mirror(s), p + 4), "11.8 against 8 + 4");
            assertEquals("BUILD 1 TOWER", queen(side == 0 ? s : mirror(s), ANCHOR_PLAIN + ",WAVE_TOWER_HP=400"), "the static cap leaves for any knight");
            s.nCreeps = 0;
            s.barrTraining[4] = true; s.barrProgress[4] = 4;
            assertEquals("BUILD 1 TOWER", queen(side == 0 ? s : mirror(s), p + 2), "the barracks releases in 1 turn: 9.7 against 10");
            assertEquals("BUILD 5 TOWER", queen(side == 0 ? s : mirror(s), p + 1), "9.7 against 9");
            s.barrProgress[4] = 1;
            assertEquals("BUILD 5 TOWER", queen(side == 0 ? s : mirror(s), p + 2), "4 turns left of the training: 12.7");
            s.barrProgress[4] = 4;
            s.towerHp[5] = 388;
            assertEquals("BUILD 5 TOWER", queen(side == 0 ? s : mirror(s), p + 2), "388 is below the 400 she may leave at");
            s.towerHp[5] = 484;
            s.mineRate[0] = 2;
            assertEquals("BUILD 5 TOWER", queen(side == 0 ? s : mirror(s), p + 2), "the ladder's next is a mine (income 2), not a tower: the top-up");
            assertEquals("BUILD 2 MINE", queen(side == 0 ? s : mirror(s), ANCHOR_PLAIN + ",WAVE_TOWER_HP=400"), "the static cap leaves for whatever the ladder wants");
        }
    }

    /**
     * MINE_WAIT: two first mines of rate 1 give income 2, below the target 3. v17 takes a third mine before the first tower;
     * with MINE_WAIT=30 the ladder sees the target as met until turn 30 and two own towers, so two towers come first.
     */
    @Test
    void mineWaitPutsTheThirdMineAfterTheSecondTower() {
        GameState s = position();
        s.sMaxMine[0] = 1; s.sMaxMine[2] = 1;
        site(s, 3, 700, 600, 300, 3);
        site(s, 4, 150, 150, 0, 0);
        site(s, 5, 150, 500, 0, 0);
        site(s, 6, 550, 120, 0, 0);
        String v17 = builds(s.copy(), "ROUTE=0,MINE_WAIT=0", 60).replaceAll("\\d+:", "").replace(" ", "");
        assertTrue(v17.startsWith("MMBM"), "v17: the third mine before the towers: " + v17);
        String wait = builds(s.copy(), "ROUTE=0,MINE_WAIT=30", 60).replaceAll("\\d+:", "").replace(" ", "");
        assertTrue(wait.startsWith("MMBTT"), "two towers first: " + wait);
        assertEquals(3, wait.chars().filter(c -> c == 'M').count(), "the third mine follows: " + wait);
    }
    /**
     * The position of the experiment of 2026-11-17 (docs/data/exp-2026-11-17-press-towers): {@link #position()} at turn 60 with
     * own towers at A and B (700 HP, range 400); D, a free site without gold at 600,450 (141 from the queen at 500,350 and
     * 269 from A, so under A's cover); E, a free site without gold at 200,250 (316 from her), which the ladder takes for
     * its next tower; and four enemy mines far away (sites 5-8).
     */
    private static GameState pressPosition() {
        GameState s = position();
        s.turn = 60;
        for (int i : new int[]{0, 1}) { s.stType[i] = Const.TOWER; s.stOwner[i] = 0; s.towerHp[i] = 700; s.towerRange[i] = 400; }
        site(s, 3, 600, 450, 0, 0);
        site(s, 4, 200, 250, 0, 0);
        int[][] at = {{1300, 700}, {1500, 700}, {1700, 700}, {1500, 900}};
        for (int i = 0; i < 4; i++) { site(s, 5 + i, at[i][0], at[i][1], 100, 2); s.stType[5 + i] = Const.MINE; s.stOwner[5 + i] = 1; s.mineRate[5 + i] = 1; }
        return s;
    }

    private static final String PRESS_BASE = "ROUTE=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,MINES_FIRST=0,INCOME_TARGET=0,BARRACKS=0,DEAD_MINE=0";

    /**
     * PRESS_TOWER: against an opponent that holds PRESS_MINES mines, the covered free site within PRESS_TOWER of her instead
     * of LADDER_CLEAR's hold (PRESS_MODE &amp; 1) and before the ladder's own tower site (PRESS_MODE &amp; 4); v19 (PRESS_TOWER=0;
     * 220 is the default since v20) holds at her nearest tower and walks to the ladder's site.
     */
    @Test
    void pressTowerTakesTheCoveredSiteNearHerAgainstABoomingOpponent() {
        String base = PRESS_BASE, v19 = base + ",PRESS_TOWER=0";
        for (int side = 0; side < 2; side++) {
            GameState held = pressPosition();
            knight(held, 900, 350);   // 400 from her: within LADDER_CLEAR, no threat
            GameState s = side == 0 ? held : mirrored(held);
            assertEquals(-1, Protocol.touchedSite(s, 0));
            assertEquals("BUILD 0 TOWER", queen(s, v19), "v19: the hold at her nearest tower A");
            assertEquals("BUILD 3 TOWER", queen(s, base + ",PRESS_TOWER=220"), "four enemy mines: D, the covered free site 141 from her");
            assertEquals("BUILD 0 TOWER", queen(s, base + ",PRESS_TOWER=120"), "D is beyond 120");
            assertEquals("BUILD 0 TOWER", queen(s, base + ",PRESS_TOWER=220,PRESS_MINES=5"), "four mines are below a gate of five");
            assertEquals("BUILD 3 TOWER", queen(s, base + ",PRESS_TOWER=220,PRESS_MINES=0"), "no gate");
            assertEquals("BUILD 0 TOWER", queen(s, base + ",PRESS_TOWER=220,PRESS_MODE=4"), "the hold's part is off");
            assertEquals("BUILD 0 TOWER", queen(s, base + ",PRESS_TOWER=220,MAX_TOWERS=2"), "the tower cap is reached");
            assertEquals("BUILD 3 TOWER", queen(s, base + ",PRESS_TOWER=220,INCOME_TARGET=3"), "the hold's part does not ask for the income");
            GameState clear = s.copy();
            clear.nCreeps = 0;
            assertEquals("BUILD 4 TOWER", queen(clear, v19), "v19 with no knight near: the ladder's tower site E");
            assertEquals("BUILD 3 TOWER", queen(clear, base + ",PRESS_TOWER=220"), "D before the ladder's own site");
            assertEquals("BUILD 4 TOWER", queen(clear, base + ",PRESS_TOWER=220,PRESS_MODE=1"), "the ladder's part is off");
            assertEquals("BUILD 2 MINE", queen(clear, base + ",PRESS_TOWER=220,INCOME_TARGET=3"), "the ladder's mine phase keeps its site C");
        }
        GameState s = pressPosition();
        knight(s, 900, 350);
        GameState few = s.copy();
        few.clearStructure(8);
        assertEquals("BUILD 0 TOWER", queen(few, base + ",PRESS_TOWER=220"), "three enemy mines: the hold");
        GameState bare = s.copy();
        bare.towerRange[0] = bare.towerRange[1] = 250;
        assertEquals("BUILD 0 TOWER", queen(bare, base + ",PRESS_TOWER=220"), "D lies under no own tower's range");
        GameState shot = s.copy();
        site(shot, 9, 760, 560, 0, 0);
        shot.stType[9] = Const.TOWER; shot.stOwner[9] = 1; shot.towerHp[9] = 300; shot.towerRange[9] = 250;   // 194 from D, 334 from her
        assertEquals("BUILD 0 TOWER", queen(shot, base + ",PRESS_TOWER=220"), "D lies under an enemy tower");
        GameState early = s.copy();
        early.turn = 20;
        assertEquals(queen(early, v19), queen(early, base + ",PRESS_TOWER=220"), "the first-wave window is the anchor's");
        assertEquals("BUILD 4 TOWER", queen(early, base + ",PRESS_TOWER=220"));
        GameState late = s.copy();
        late.turn = 210; late.hp[0] = 50; late.hp[1] = 40;
        assertEquals("BUILD 0 TOWER", queen(late, base + ",PRESS_TOWER=220"), "LATE_HOLD's hold: no walk to D");
        // On the site the touch rule builds what the ladder wants there: a mine while the income is below its target and the site has gold.
        GameState on = s.copy();
        on.qx[0] = 600 - 70 - Const.QUEEN_RADIUS - 2; on.qy[0] = 450;   // touching D from the west, 418 from the knight
        assertEquals(3, Protocol.touchedSite(on, 0));
        assertEquals("BUILD 3 TOWER", queen(on, base + ",PRESS_TOWER=220"));
        on.sGold[3] = 200; on.sMaxMine[3] = 2;
        assertEquals("BUILD 3 MINE", queen(on, base + ",PRESS_TOWER=220,INCOME_TARGET=3"), "the touch rule's mine on a gold site");
    }

    /**
     * The opening's position of the experiment of 2026-11-18 (docs/data/exp-2026-11-18-rush-towers): {@link #position()} with
     * a third gold site (700,600), three free sites without gold near home and an enemy knight barracks far away (site 7).
     */
    private static GameState rushPosition() {
        GameState s = position();
        site(s, 3, 700, 600, 300, 3);
        site(s, 4, 150, 150, 0, 0);
        site(s, 5, 150, 500, 0, 0);
        site(s, 6, 550, 120, 0, 0);
        site(s, 7, 1600, 800, 0, 0); s.stType[7] = Const.BARRACKS; s.stOwner[7] = 1; s.barrType[7] = Const.KNIGHT;
        return s;
    }

    private static String order(GameState s, String params) {
        return builds(s.copy(), "ROUTE=0," + params, 70).replaceAll("\\d+:", "").replace(" ", "");
    }

    /**
     * RUSH_TOWERS: with an enemy knight barracks seen by turn 30, a mine not yet built waits until RUSH_TOWERS own towers
     * stand; the first mine and the knight barracks keep their place. v20 (RUSH_TOWERS=0) builds two mines, the barracks
     * and then the towers.
     */
    @Test
    void rushTowersPutTheTowersBeforeTheSecondMine() {
        for (int side = 0; side < 2; side++) {
            GameState s = side == 0 ? rushPosition() : mirror(rushPosition());
            assertTrue(order(s, "RUSH_TOWERS=0").startsWith("MMBTT"), "v20: two mines, the barracks, the towers: " + order(s, "RUSH_TOWERS=0"));
            assertTrue(order(s, "RUSH_TOWERS=2").startsWith("MBTTM"), "the first mine, the barracks, two towers, the second mine: " + order(s, "RUSH_TOWERS=2"));
            assertTrue(order(s, "RUSH_TOWERS=1").startsWith("MBTMT"), "with 1 one tower is enough: " + order(s, "RUSH_TOWERS=1"));
            GameState none = s.copy();
            none.barrType[7] = Const.GIANT;
            assertEquals(order(none, "RUSH_TOWERS=0"), order(none, "RUSH_TOWERS=2"), "an enemy giant barracks is no rush");
            none.clearStructure(7);
            assertEquals(order(none, "RUSH_TOWERS=0"), order(none, "RUSH_TOWERS=2"), "no enemy barracks, no rush");
            GameState late = s.copy();
            late.turn = 20;
            assertTrue(order(late, "RUSH_TOWERS=2").startsWith("MBTMT"), "from turn 40 the ladder is v20's: the second mine before the second tower: " + order(late, "RUSH_TOWERS=2"));
            late = s.copy();
            late.turn = 30;
            assertTrue(order(late, "RUSH_TOWERS=2").startsWith("MBM"), "a barracks first seen on turn 30 marks a rush, over at turn 40: " + order(late, "RUSH_TOWERS=2"));
            late = s.copy();
            late.turn = 31;
            assertEquals(order(late, "RUSH_TOWERS=0"), order(late, "RUSH_TOWERS=2"), "a barracks first seen on turn 31 is no rush");
        }
    }

    /**
     * SAFE_STAND's position (2026-11-19, docs/data/exp-2026-11-19-retire-archers): the ladder complete (an own full mine A at
     * 300,650, an own knight barracks B at 700,600, the home tower D at 300,300 with 700 HP; a free gold site C at 1000,700
     * outside D's cover), the queen touching D from 402,300, so the idle rule tops D up there, and an enemy tower E at
     * 620,320 with 181 HP (range 250), 219 from her. Every site lies 160 or more from the board's edges, as on a real map.
     */
    private static GameState standPosition() {
        GameState s = new GameState();
        site(s, 0, 300, 650, 300, 3); s.stType[0] = Const.MINE; s.stOwner[0] = 0; s.mineRate[0] = 3;
        site(s, 1, 700, 600, 0, 0); s.stType[1] = Const.BARRACKS; s.stOwner[1] = 0; s.barrType[1] = Const.KNIGHT;
        site(s, 2, 1000, 700, 300, 3);
        site(s, 3, 300, 300, 0, 0); s.stType[3] = Const.TOWER; s.stOwner[3] = 0; s.towerHp[3] = 700; s.towerRange[3] = 400;
        site(s, 4, 620, 320, 0, 0); s.stType[4] = Const.TOWER; s.stOwner[4] = 1; s.towerHp[4] = 181; s.towerRange[4] = 250;
        s.qx[0] = 300 + 70 + Const.QUEEN_RADIUS + 2; s.qy[0] = 300;
        s.qx[1] = 1700; s.qy[1] = 800;
        for (int p = 0; p < 2; p++) { s.active[p] = true; s.hp[p] = s.score[p] = 100; }
        s.gold[0] = 0; s.gold[1] = 100;
        return s;
    }

    /**
     * SAFE_STAND on {@link #standPosition()}: v22 (SAFE_STAND=0) tops D up where she stands, under E. SAFE_STAND=3 sends her
     * along D's touch ring to its nearest point 30 or more outside E's range; the walk, pushed out of D on the way, keeps her
     * touching D, and the top-up goes on from the first stop outside the range. Nothing changes when D is below TOWER_HP (the
     * touch rule's top-up, as it may be needed now), outside E's range, with a knight within THREAT_RANGE, or when the safe
     * point lies beyond the reach (one step); a site beside the nearest point moves the target on.
     */
    @Test
    void safeStandStepsAlongTheRingOffAnEnemyTowersRange() {
        String off = LADDER_DONE + ",SAFE_STAND=0", on = LADDER_DONE + ",SAFE_STAND=3";
        for (int side = 0; side < 2; side++) {
            GameState s = side == 0 ? standPosition() : mirror(standPosition());
            assertEquals(3, Protocol.touchedSite(s, 0));
            assertEquals("BUILD 3 TOWER", queen(s, off), "v22: the idle top-up of D where she stands, under E");
            double[] t = target(queen(s, on));
            assertTrue(Math.abs(dist(s.sx[3], s.sy[3], t) - (70 + Const.QUEEN_RADIUS + 3)) <= 1, "on D's touch ring: " + t[0] + "," + t[1]);
            assertTrue(dist(s.sx[4], s.sy[4], t) >= 250 + 30, "30 or more outside E's range");
            double da = Math.abs(Math.atan2(t[1] - s.sy[3], t[0] - s.sx[3]) - Math.atan2(s.qy[0] - s.sy[3], s.qx[0] - s.sx[3])) % (2 * Math.PI);
            assertTrue(103 * Math.min(da, 2 * Math.PI - da) <= 3 * Const.QUEEN_SPEED, "within three steps along the ring");
            // the walk: every stop touches D, and she ends outside E's range with the top-up going on
            GameState w = s;
            boolean out = false;
            for (int turn = 0; turn < 4 && !out; turn++) {
                w = follow(w, on, 1);
                assertEquals(3, Protocol.touchedSite(w, 0), "turn " + turn + ": she still touches D at " + w.qx[0] + "," + w.qy[0]);
                out = dist(w.sx[4], w.sy[4], new double[]{w.qx[0], w.qy[0]}) >= 250;
            }
            assertTrue(out, "outside E's range within four turns");
            assertEquals("BUILD 3 TOWER", queen(w, on), "the top-up from the first stop outside the range");
            GameState low = s.copy();
            low.towerHp[3] = 600;
            assertEquals("BUILD 3 TOWER", queen(low, on), "D below TOWER_HP: the touch rule's top-up where she stands");
            GameState far = s.copy();
            far.towerHp[4] = 55; far.towerRange[4] = 150;
            assertEquals(queen(far, off), queen(far, on), "outside E's range: v22's command");
            GameState threat = s.copy();
            knight(threat, (int) s.qx[0], (int) s.qy[0] + (side == 0 ? 190 : -190));
            String flight = ",KITE_RANGE=150,HOLD_OVERLAP=0";
            assertEquals("BUILD 3 TOWER", queen(threat, off + flight), "a knight within THREAT_RANGE, beyond the kiting's: the flight to D, touched");
            assertEquals("BUILD 3 TOWER", queen(threat, on + flight), "under a threat the top-up stays");
            assertEquals(queen(s, off), queen(s, LADDER_DONE + ",SAFE_STAND=1"), "the safe point beyond one step: v22's command");
            GameState beside = s.copy();
            site(beside, 5, side == 0 ? 430 : Const.WIDTH - 430, side == 0 ? 170 : Const.HEIGHT - 170, 0, 0);
            double[] b = target(queen(beside, on));
            assertTrue(dist(beside.sx[5], beside.sy[5], b) >= 70 + Const.QUEEN_RADIUS + Const.TOUCHING_DELTA, "the target touches no other site: " + b[0] + "," + b[1]);
            assertTrue(dist(s.sx[4], s.sy[4], b) >= 250 + 30, "and lies outside E's range");
            assertNotEquals(t[0] + "," + t[1], b[0] + "," + b[1], "the site beside the nearest point moves the target on");
        }
    }

    /** The point of a "MOVE x y" queen line. */
    private static double[] target(String line) {
        assertTrue(line.startsWith("MOVE "), "a MOVE: " + line);
        String[] xy = line.split(" ");
        return new double[]{Double.parseDouble(xy[1]), Double.parseDouble(xy[2])};
    }

    private static double dist(double x, double y, double[] p) {
        return Math.sqrt(cr.core.Physics.distSq(x, y, p[0], p[1]));
    }

    /**
     * SAFE_STAND in LADDER_CLEAR's hold with HOLD_OVERLAP (the position of {@link #holdOverlapStandsWhereTheTowersOverlap()}:
     * own towers A and B at 700 HP, an enemy knight 449 from the queen at turn 60, which is the hold): after the hold's walk to
     * where both towers cover her, an enemy tower E at 160,160 (181 HP, range 250) covers her spot but neither tower's centre,
     * so the hold's base is still A and her spot beats A's touch point. Over the next four turns v22 keeps her inside E's
     * range; SAFE_STAND=3 takes her out of it. Under a threat the flight is v22's.
     */
    @Test
    void safeStandTakesTheHoldOutOfAnEnemyRange() {
        String plain = "ROUTE=0,IDLE_OVERLAP=0,HOLD_OVERLAP=180";
        GameState s = position();
        s.turn = 60;
        for (int i : new int[]{0, 1}) { s.stType[i] = Const.TOWER; s.stOwner[i] = 0; s.towerHp[i] = 700; }
        s.towerRange[0] = 300; s.towerRange[1] = 350;
        s.qx[0] = 350 - 70 - Const.QUEEN_RADIUS - 2; s.qy[0] = 350;
        s.nCreeps = 1; s.cOwner[0] = 1; s.cType[0] = Const.KNIGHT; s.cHp[0] = 25; s.cx[0] = 650; s.cy[0] = 550;
        GameState after = follow(s, plain, 3);   // the hold's walk to the overlap of A and B
        assertEquals(2, MainBot.cover(after, after.qx[0], after.qy[0]));
        GameState shot = after.copy();
        site(shot, 3, 160, 160, 0, 0);
        shot.stType[3] = Const.TOWER; shot.stOwner[3] = 1; shot.towerHp[3] = 181; shot.towerRange[3] = 250;
        assertTrue(dist(160, 160, new double[]{after.qx[0], after.qy[0]}) < 250, "E covers her spot");
        GameState v22 = follow(shot, plain + ",SAFE_STAND=0", 4), safe = follow(shot, plain + ",SAFE_STAND=3", 4);
        assertTrue(dist(shot.sx[3], shot.sy[3], new double[]{v22.qx[0], v22.qy[0]}) < 250, "v22 holds inside E's range: " + v22.qx[0] + "," + v22.qy[0]);
        assertTrue(dist(shot.sx[3], shot.sy[3], new double[]{safe.qx[0], safe.qy[0]}) >= 250, "SAFE_STAND: the hold leaves it: " + safe.qx[0] + "," + safe.qy[0]);
        GameState threat = shot.copy();
        threat.cx[0] = after.qx[0] + 200; threat.cy[0] = after.qy[0];   // 200 from her: a threat
        assertEquals(queen(threat, plain + ",SAFE_STAND=0,KITE_RANGE=150"), queen(threat, plain + ",SAFE_STAND=3,KITE_RANGE=150"), "under a threat: v22's flight");
    }

    /**
     * The position of the experiment of 2026-11-18 (docs/data/exp-2026-11-18-archers): {@link #pressPosition()} (own towers at
     * A and B at their full 700 HP, the queen between them, the covered free site D 141 from her, the covered free site E 316
     * from her, the gold site C, four enemy mines) with an enemy giant barracks far away (site 9).
     */
    private static GameState giantPosition() {
        GameState s = pressPosition();
        site(s, 9, 1500, 450, 0, 0);
        s.stType[9] = Const.BARRACKS; s.stOwner[9] = 1; s.barrType[9] = Const.GIANT;
        return s;
    }

    /**
     * ARCHERS: once an enemy giant barracks stands or an enemy giant is out, an archer barracks on the covered free site
     * nearest the queen, before LADDER_CLEAR's hold and the ladder's next site; v21 (ARCHERS=0) builds its towers.
     */
    @Test
    void archersBuildTheirBarracksOnceAGiantBarracksIsSeen() {
        String v21 = PRESS_BASE + ",ARCHERS=0", on = PRESS_BASE + ",ARCHERS=40";
        for (int side = 0; side < 2; side++) {
            GameState s = side == 0 ? giantPosition() : mirrored(giantPosition());
            assertEquals(-1, Protocol.touchedSite(s, 0));
            assertEquals("BUILD 3 TOWER", queen(s, v21), "v21: a tower on D, the covered site near her (four enemy mines)");
            assertEquals("BUILD 3 BARRACKS-ARCHER", queen(s, on), "an enemy giant barracks: the archer barracks on D");
            GameState few = s.copy();
            few.clearStructure(8);
            assertEquals("BUILD 4 TOWER", queen(few, v21), "v21 against three enemy mines: the ladder's tower site E");
            assertEquals("BUILD 3 BARRACKS-ARCHER", queen(few, on), "D, the covered free site nearest her, before the ladder's site");
            GameState held = few.copy();
            knight(held, side == 0 ? 900 : Const.WIDTH - 900, side == 0 ? 350 : Const.HEIGHT - 350);   // 400 from her: within LADDER_CLEAR, no threat
            assertEquals("BUILD 0 TOWER", queen(held, v21), "v21: the hold at her nearest tower A");
            assertEquals("BUILD 3 BARRACKS-ARCHER", queen(held, on), "the archer barracks before the hold");
            GameState none = s.copy();
            none.clearStructure(9);
            assertEquals(queen(none, v21), queen(none, on), "no giant barracks and no giant: v21's command");
            none.nCreeps = 1; none.cOwner[0] = 1; none.cType[0] = Const.GIANT; none.cHp[0] = 200; none.cx[0] = s.sx[9]; none.cy[0] = s.sy[9];
            assertEquals("BUILD 3 BARRACKS-ARCHER", queen(none, on), "an enemy giant that is out asks for it too");
            GameState knights = s.copy();
            knights.barrType[9] = Const.KNIGHT;
            assertEquals(queen(knights, v21), queen(knights, on), "an enemy knight barracks is no giant barracks");
            GameState built = s.copy();
            built.stType[4] = Const.BARRACKS; built.stOwner[4] = 0; built.barrType[4] = Const.ARCHER;
            assertEquals("BUILD 3 TOWER", queen(built, on), "an own archer barracks stands: the ladder goes on");
            GameState shot = s.copy();
            site(shot, 10, (int) s.sx[3] + (side == 0 ? 160 : -160), (int) s.sy[3] + (side == 0 ? 110 : -110), 0, 0);
            shot.stType[10] = Const.TOWER; shot.stOwner[10] = 1; shot.towerHp[10] = 300; shot.towerRange[10] = 250;   // 194 from D
            assertEquals("BUILD 4 BARRACKS-ARCHER", queen(shot, on), "D lies under an enemy tower: E, the next covered free site");
            GameState bare = s.copy();
            bare.towerRange[0] = bare.towerRange[1] = 150;
            assertEquals("BUILD 4 BARRACKS-ARCHER", queen(bare, on), "no free site under cover: the free site nearest the midpoint of her and home");
            GameState late = s.copy();
            late.turn = 210; late.hp[0] = 50; late.hp[1] = 40;
            assertEquals(queen(late, v21), queen(late, on), "LATE_HOLD's hold: no walk to the site");
            assertEquals(queen(s, v21.replace("BARRACKS=0", "BARRACKS=1")), queen(s, on.replace("BARRACKS=0", "BARRACKS=1")), "a knight barracks the ladder wants comes first");
            GameState touch = s.copy();
            touch.qx[0] = s.sx[3] + (side == 0 ? -1 : 1) * (70 + Const.QUEEN_RADIUS + 2); touch.qy[0] = s.sy[3];   // touching D
            assertEquals(3, Protocol.touchedSite(touch, 0));
            assertEquals("BUILD 3 TOWER", queen(touch, v21));
            assertEquals("BUILD 3 BARRACKS-ARCHER", queen(touch, on), "the touch rule builds it on the free site she touches");
            assertEquals("BUILD 3 BARRACKS-KNIGHT", queen(touch, on.replace("BARRACKS=0", "BARRACKS=1")), "after a knight barracks the ladder wants");
        }
    }

    /**
     * ARCHERS, the training: one release of archers a giant (out, or in training) before the knights, nothing else while its
     * gold is short; until the first archers are in training the knights leave 100 gold unspent from the sighting of the
     * giant barracks, for ARCHERS turns while no giant has been seen in training or out.
     */
    @Test
    void archersTrainBeforeTheKnightsAndTheirGoldIsKeptFromTheSighting() {
        GameState s = giantPosition();
        s.stType[2] = Const.BARRACKS; s.stOwner[2] = 0; s.barrType[2] = Const.KNIGHT;   // an own knight barracks at C
        s.stType[3] = Const.BARRACKS; s.stOwner[3] = 0; s.barrType[3] = Const.ARCHER;   // an own archer barracks at D
        MainBot v21 = new MainBot(new Params().apply("ARCHERS=0")), on = new MainBot(new Params().apply("ARCHERS=40"));
        s.gold[0] = 150;
        assertArrayEquals(new int[]{2}, v21.train(s), "v21 trains its knights");
        assertArrayEquals(new int[0], on.train(s), "the hold from the sighting (turn 60): 150 gold less the archers' 100 is below a knight wave");
        s.gold[0] = 180;
        assertArrayEquals(new int[]{2}, on.train(s), "the knights train on what is above the hold");
        s.gold[0] = 150;
        s.turn = 99;
        assertArrayEquals(new int[0], on.train(s), "39 turns after the sighting the hold stands");
        s.turn = 100;
        assertArrayEquals(new int[]{2}, on.train(s), "40 turns after the sighting with no giant trained it is over");
        assertArrayEquals(new int[0], new MainBot(new Params().apply("ARCHERS=250")).train(s), "a bot that first sees the barracks now holds");
        s.barrTraining[9] = true;   // the enemy giant barracks trains
        s.gold[0] = 99;
        assertArrayEquals(new int[]{2}, v21.train(s));
        assertArrayEquals(new int[0], on.train(s), "a giant in training: the archers are wanted, and nothing else trains on 99 gold");
        s.gold[0] = 180;
        assertArrayEquals(new int[]{3, 2}, on.train(s), "the archers first, the knights on the rest");
        s.barrTraining[3] = true;   // the archers train
        s.gold[0] = 80;
        assertArrayEquals(new int[]{2}, on.train(s), "one release a giant, and no hold once the first archers are in training");
        s.barrTraining[3] = false;
        s.barrTraining[9] = false;
        s.nCreeps = 3;
        s.cOwner[0] = 1; s.cType[0] = Const.GIANT; s.cHp[0] = 150; s.cx[0] = 1200; s.cy[0] = 450;
        for (int i = 1; i < 3; i++) { s.cOwner[i] = 0; s.cType[i] = Const.ARCHER; s.cHp[i] = 40; s.cx[i] = 700; s.cy[i] = 400; }
        assertArrayEquals(new int[]{2}, on.train(s), "the giant is out and its two archers are alive: the knights");
        s.barrTraining[9] = true;   // a second giant in training
        s.gold[0] = 99;
        assertArrayEquals(new int[0], on.train(s), "a second giant: its archers wait for their gold, and so do the knights");
        s.gold[0] = 100;
        assertArrayEquals(new int[]{3}, on.train(s));
        // No own archer barracks yet and a giant already in training: the hold stands whatever the turn.
        GameState bare = giantPosition();
        bare.stType[2] = Const.BARRACKS; bare.stOwner[2] = 0; bare.barrType[2] = Const.KNIGHT;
        bare.barrTraining[9] = true;
        bare.gold[0] = 150;
        MainBot fresh = new MainBot(new Params().apply("ARCHERS=40"));
        assertArrayEquals(new int[0], fresh.train(bare));
        bare.turn = 200;
        assertArrayEquals(new int[0], fresh.train(bare), "a giant has been seen in training: the limit does not end the hold");
        bare.gold[0] = 180;
        assertArrayEquals(new int[]{2}, fresh.train(bare));
        bare.clearStructure(9);
        bare.gold[0] = 80;
        assertArrayEquals(new int[]{2}, fresh.train(bare), "no giant barracks and no giant: no hold");
    }
}
