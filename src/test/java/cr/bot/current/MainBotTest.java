package cr.bot.current;

import cr.bot.BotFactory;
import cr.referee.Referee;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * The version chain: with an older version's values of the fields the later versions changed, current plays that frozen
 * version's games command for command. Since the retirement of 2026-11-14 (the flags v16 does not use left the code)
 * the chain reaches back to v08, the first version with the kiting bound to the towers and the route planner; v01-v07 are
 * reached by their frozen classes only.
 */
class MainBotTest {
    /** v08's values of the fields v09-v16 changed: no late hold, the usual barracks site, any ladder site, no anchor, no gate, no overlap, no sites rule, no errand. */
    static final String V08 = "LATE_HOLD=0,BARRACKS_FORWARD=0,SAFE_LADDER=0,WAVE_ANCHOR=0,LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,KITE_SIM=0,WAVE_LEAD=0,WAVE_TOWER_HP=0,MINE_WAIT=0,TRAIN_NEAR=0,THREAT_RADIUS=500,PRESS_TOWER=0,RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM_TOP=8,";
    /** v09's values of the fields v10-v16 changed: the second barracks at the ladder's usual site, any ladder site, no anchor. */
    static final String V09 = "BARRACKS_FORWARD=0,SAFE_LADDER=0,WAVE_ANCHOR=0,LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,KITE_SIM=0,WAVE_LEAD=0,WAVE_TOWER_HP=0,MINE_WAIT=0,TRAIN_NEAR=0,THREAT_RADIUS=500,PRESS_TOWER=0,RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM_TOP=8,";
    /** v10's values of the fields v11-v16 changed: a ladder site on the enemy half whatever the walk to it, no anchor. */
    static final String V10 = "SAFE_LADDER=0,WAVE_ANCHOR=0,LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,KITE_SIM=0,WAVE_LEAD=0,WAVE_TOWER_HP=0,MINE_WAIT=0,TRAIN_NEAR=0,THREAT_RADIUS=500,PRESS_TOWER=0,RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM_TOP=8,";
    /** v11's values of the fields v12-v16 changed: the ladder's tower targets toward the home corner in the first wave too. */
    static final String V11 = "WAVE_ANCHOR=0,WAVE_UNTIL=50,LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,KITE_SIM=0,WAVE_LEAD=0,WAVE_TOWER_HP=0,MINE_WAIT=0,TRAIN_NEAR=0,THREAT_RADIUS=500,PRESS_TOWER=0,RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM_TOP=8,";
    /** v12's values of the fields v13-v16 changed: the ladder walks whatever knights are within 500. */
    static final String V12 = "LADDER_CLEAR=0,HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,KITE_SIM=0,WAVE_LEAD=0,WAVE_TOWER_HP=0,MINE_WAIT=0,TRAIN_NEAR=0,THREAT_RADIUS=500,PRESS_TOWER=0,RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM_TOP=8,";
    /** v13's values of the fields v14-v16 changed: the hold at her nearest own tower, the idle queen at the tower nearest home. */
    static final String V13 = "HOLD_OVERLAP=0,IDLE_OVERLAP=0,SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,KITE_SIM=0,WAVE_LEAD=0,WAVE_TOWER_HP=0,MINE_WAIT=0,TRAIN_NEAR=0,THREAT_RADIUS=500,PRESS_TOWER=0,RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM_TOP=8,";
    /** v14's values of the fields v15 and v16 changed: the ladder's tower target nearest its point, whatever towers stand. */
    static final String V14 = "SITE_NEAR=0,DEAD_MINE=0,DEAD_CLEAR_HP=0,KITE_SIM=0,WAVE_LEAD=0,WAVE_TOWER_HP=0,MINE_WAIT=0,TRAIN_NEAR=0,THREAT_RADIUS=500,PRESS_TOWER=0,RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM_TOP=8,";
    /** v15's values of the fields v16 changed: no errand off a full tower's top-up. */
    static final String V15 = "DEAD_MINE=0,DEAD_CLEAR_HP=0,KITE_SIM=0,WAVE_LEAD=0,WAVE_TOWER_HP=0,MINE_WAIT=0,TRAIN_NEAR=0,THREAT_RADIUS=500,SITE_NEAR=50,PRESS_TOWER=0,RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM_TOP=8,";
    /** v16's values of the fields v17 changed: v16 with the kiting step chosen by a 3-turn rollout through Rules (the 8 headings best by v08's static score and standing still played out with the knights moving and the towers firing; v08's binding kept). */
    static final String V16 = "KITE_SIM=0,WAVE_LEAD=0,WAVE_TOWER_HP=0,MINE_WAIT=0,TRAIN_NEAR=0,THREAT_RADIUS=500,SITE_NEAR=50,PRESS_TOWER=0,RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM_TOP=8,";
    /** v17's values of the fields v18 changed: the second tower before the first wave (while one own tower stands, its top-ups end from 400 HP when the visible knight wave's straight-line ETA to the next tower site is below the walk and the build plus 2 turns; the ladder's third mine waits for turn 30 and two own towers). */
    static final String V17 = "WAVE_LEAD=0,WAVE_TOWER_HP=0,MINE_WAIT=0,TRAIN_NEAR=0,THREAT_RADIUS=500,SITE_NEAR=50,PRESS_TOWER=0,RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM=3,KITE_SIM_TOP=8,";
    /** v18's values of the fields v19 changed: the nearest barracks training alone (once two own knight barracks stand, only the one nearest the enemy queen trains, as soon as it is idle and has its 80 gold; the defence rule's radius is 700 instead of 500). */
    static final String V18 = "TRAIN_NEAR=0,THREAT_RADIUS=500,SITE_NEAR=50,PRESS_TOWER=0,RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM=3,KITE_SIM_TOP=8,";
    /** v19's values of the fields v20 changed: the towers in the gaps on tighter sites (against an opponent holding four mines or more the queen takes the free site within 220 of her under an own tower's cover, where LADDER_CLEAR would hold her at her towers and before the ladder's own tower site; the tower-site choice weighs the distance to the second-nearest own tower at 100 instead of 50). */
    static final String V19 = "SITE_NEAR=50,PRESS_TOWER=0,RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM=3,KITE_SIM_TOP=8,";
    /** v20's values of the fields v21 changed: the towers before the second mine against an early barracks (once an enemy knight barracks has been seen by turn 30, the second mine waits until two own towers stand: mine, barracks, tower, tower, mine). */
    static final String V20 = "RUSH_TOWERS=0,ARCHERS=0,SAFE_STAND=0,KITE_SIM=3,KITE_SIM_TOP=8,";
    /** v21's values of the fields v22 changed: the archers against the enemy's giants (once an enemy giant barracks stands or an enemy giant is out, an archer barracks on the covered free site nearest the queen and one release of archers a giant before the knights; the knights leave the archers' 100 gold unspent from the sighting until the first archers train, for 40 turns while no giant has been trained). */
    static final String V21 = "ARCHERS=0,SAFE_STAND=0,KITE_SIM=3,KITE_SIM_TOP=8,";
    /** v22's values of the fields v23 changed: the archers retired and the safe stand (v22's archer rule off, v21's play against the giant users; with no enemy knight near, the queen tops up an own tower at 700 HP or more from the nearest point of its touch ring outside every enemy tower's range, and LADDER_CLEAR's hold keeps no spot inside one). */
    static final String V22 = "ARCHERS=40,SAFE_STAND=0,KITE_SIM=3,KITE_SIM_TOP=8,";
    /** v23's values of the fields v24 changed: the kiting rollout on two turns over the whole fan (every heading that passes v08's binding, at most 24 rather than the 8 best by v08's static score, and standing still played out for two turns rather than three). */
    static final String V23 = "KITE_SIM=3,KITE_SIM_TOP=8,";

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

    /** With v12's parameters (the first-wave anchor, no gate), current plays the frozen v12's games command for command (fixture seeds and PV3 screen block 5's maps). */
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

    /** With v16's parameters (the fields v17 changed: KITE_SIM=0), current plays the frozen v16's games command for command (fixture seeds and PV3 screen block 9's maps). */
    @Test
    void withV16ParamsCurrentPlaysAsV16() {
        assertSamePlay("current?" + V16, "v16", new long[]{100000, 110135, 10394, 10477, 1009000000, 1009000397, 1009000794});
    }

    /** With v17's parameters (the fields v18 changed: WAVE_LEAD=0,WAVE_TOWER_HP=0,MINE_WAIT=0), current plays the frozen v17's games command for command (fixture seeds and PV3 screen block 10's maps). */
    @Test
    void withV17ParamsCurrentPlaysAsV17() {
        assertSamePlay("current?" + V17, "v17", new long[]{100000, 110135, 10394, 10477, 1010000000, 1010000397, 1010000794});
    }

    /** With v18's parameters (the fields v19 changed: TRAIN_NEAR=0,THREAT_RADIUS=500), current plays the frozen v18's games command for command (fixture seeds and PV3 screen block 11's maps). */
    @Test
    void withV18ParamsCurrentPlaysAsV18() {
        assertSamePlay("current?" + V18, "v18", new long[]{100000, 110135, 10394, 10477, 1011000000, 1011000397, 1011000794});
    }

    /** With v19's parameters (the fields v20 changed: SITE_NEAR=50,PRESS_TOWER=0), current plays the frozen v19's games command for command (fixture seeds and PV3 screen block 12's maps). */
    @Test
    void withV19ParamsCurrentPlaysAsV19() {
        assertSamePlay("current?" + V19, "v19", new long[]{100000, 110135, 10394, 10477, 1012000000, 1012000397, 1012000794});
    }

    /** With v20's parameters (the fields v21 changed: RUSH_TOWERS=0), current plays the frozen v20's games command for command (fixture seeds and PV3 screen block 13's maps). */
    @Test
    void withV20ParamsCurrentPlaysAsV20() {
        assertSamePlay("current?" + V20, "v20", new long[]{100000, 110135, 10394, 10477, 1013000000, 1013000397, 1013000794});
    }

    /** With v21's parameters (the fields v22 changed: ARCHERS=0), current plays the frozen v21's games command for command (fixture seeds and PV3 screen block 14's maps). */
    @Test
    void withV21ParamsCurrentPlaysAsV21() {
        assertSamePlay("current?" + V21, "v21", new long[]{100000, 110135, 10394, 10477, 1014000000, 1014000397, 1014000794});
    }

    /** With v22's parameters (the fields v23 changed: ARCHERS=40,SAFE_STAND=0), current plays the frozen v22's games command for command (fixture seeds and PV3 screen block 15's maps). */
    @Test
    void withV22ParamsCurrentPlaysAsV22() {
        assertSamePlay("current?" + V22, "v22", new long[]{100000, 110135, 10394, 10477, 1015000000, 1015000397, 1015000794});
    }

    /** With v23's parameters (the fields v24 changed: KITE_SIM=3,KITE_SIM_TOP=8), current plays the frozen v23's games command for command (fixture seeds and PV3 screen block 17's maps). */
    @Test
    void withV23ParamsCurrentPlaysAsV23() {
        assertSamePlay("current?" + V23, "v23", new long[]{100000, 110135, 10394, 10477, 1017000000, 1017000397, 1017000794});
    }

    /** With its defaults (the defaults since v24), current plays the frozen v24's games command for command (fixture seeds and PV3 screen block 18's maps). */
    @Test
    void withDefaultsCurrentPlaysAsV24() {
        assertSamePlay("current", "v24", new long[]{100000, 110135, 10394, 10477, 1018000000, 1018000397, 1018000794});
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
