package cr.tools;

import cr.bot.BotFactory;
import cr.referee.Referee;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

class StallScanTest {
    /** The stall streaks of bot on seat 1 against v01. */
    private static List<StallScan.Streak> scan(long seed, String bot) {
        return StallScan.streaks(seed, 1, Referee.play(seed, BotFactory.create("v01"), BotFactory.create(bot), true, 50));
    }

    private static int longest(List<StallScan.Streak> streaks) {
        return streaks.stream().mapToInt(StallScan.Streak::length).max().orElse(0);
    }

    /**
     * The audit's worst stalls (StallScan current v01 500 10000; presubmit audit 2026-10-29) with the straight BUILD walk
     * (ROUTE=0 with v08's kiting, KITE_SIM=0, v17's ladder, MINE_WAIT=0 and WAVE_TOWER_HP=0, and v20's opening,
     * RUSH_TOWERS=0: v01 builds its knight barracks early; the kiting, always on since 2026-11-14, does not reach these
     * turns) and the same
     * games with the route planner at today's defaults: seed 10477 head-on (43 turns on BUILD 12 MINE) and seed 10394 wedged
     * between two sites (17 turns on BUILD 3 MINE in the audit, 15 with v08's kiting on; v17's rollout changes that game, 26).
     * UNSTICK's detour ended them first (2026-10-30); it left the code on 2026-11-14 with ROUTE in its place.
     */
    @Test
    void routeEndsTheAuditsStalls() {
        List<StallScan.Streak> headOn = scan(10477, "current?INCOME_TARGET=10,MAX_TOWERS=4,ROUTE=0,MINES_FIRST=0,BARRACKS=1,TRAIN_SYNC=0,THREAT_TOWERS_NEAR=0,KITE_SIM=0,MINE_WAIT=0,WAVE_TOWER_HP=0,RUSH_TOWERS=0");
        assertEquals(43, longest(headOn));
        StallScan.Streak worst = headOn.stream().filter(k -> k.length() == 43).findFirst().orElseThrow();
        assertEquals(51, worst.firstTurn());
        assertEquals("BUILD 12 MINE", worst.command());
        assertEquals(15, longest(scan(10394, "current?INCOME_TARGET=10,MAX_TOWERS=4,ROUTE=0,MINES_FIRST=0,BARRACKS=1,TRAIN_SYNC=0,THREAT_TOWERS_NEAR=0,KITE_SIM=0,MINE_WAIT=0,WAVE_TOWER_HP=0,RUSH_TOWERS=0")),
            "17 in the audit's game without kiting; the kiting, always on since 2026-11-14, changes that game a little");
        assertTrue(longest(scan(10477, "current?INCOME_TARGET=10,MAX_TOWERS=4,ROUTE=1,MINES_FIRST=0,BARRACKS=1,TRAIN_SYNC=0,THREAT_TOWERS_NEAR=0")) <= 2);
        assertTrue(longest(scan(10394, "current?INCOME_TARGET=10,MAX_TOWERS=4,ROUTE=1,MINES_FIRST=0,BARRACKS=1,TRAIN_SYNC=0,THREAT_TOWERS_NEAR=0")) <= 2);
    }
}
