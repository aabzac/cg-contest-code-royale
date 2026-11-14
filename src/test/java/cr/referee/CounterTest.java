package cr.referee;

import cr.bot.BotFactory;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class CounterTest {
    private static final long SEED = 3;

    /** The recorded bot in its own seat reproduces the game: no line differs, the opponent never diverges. */
    @Test
    void theRecordedBotReproducesItsGameOnBothSeats() {
        for (int seat = 0; seat < 2; seat++) {
            Referee.Result played = seat == 0
                ? Referee.play(SEED, BotFactory.create("v16"), BotFactory.create("rival1"), true, 5000)
                : Referee.play(SEED, BotFactory.create("rival1"), BotFactory.create("v16"), true, 5000);
            List<List<String[]>> rec = recorded(played);
            Counter.Result r = Counter.run(SEED, seat, rec, BotFactory.create("v16"), Integer.MAX_VALUE);
            assertEquals(rec.get(0).size(), r.turns, "seat " + seat);
            assertEquals(0, r.lineDiffs, "seat " + seat);
            assertEquals(-1, r.diverge, "seat " + seat + ": " + r.divergeWhat);
            assertEquals(-1, r.oppQueenMoved, "seat " + seat);
            assertEquals(Counter.End.OVER, r.end, "the record ends with its game");
            assertEquals(played.score[seat], r.hpEnd[0], "seat " + seat);
            assertEquals(played.score[1 - seat], r.hpEnd[1], "seat " + seat);
            assertEquals(Arrays.stream(r.kd).sum(), Arrays.stream(r.kdClean).sum(), "nothing diverged");
            assertTrue(r.firstContact > 0 && r.towersAtContact >= 0, "seat " + seat);
            assertTrue(r.firstRelease > 0 && r.releaseDist > 0, "seat " + seat);
        }
    }

    /** Another bot in the seat changes the game against the same recorded opponent, and the divergence is caught. */
    @Test
    void aWaitingBotLosesMoreAgainstTheSameScriptAndTheOpponentDiverges() {
        List<List<String[]>> rec = recorded(Referee.play(SEED, BotFactory.create("v16"), BotFactory.create("rival1"), true, 5000));
        Counter.Result own = Counter.run(SEED, 0, rec, BotFactory.create("v16"), Integer.MAX_VALUE);
        Counter.Result idle = Counter.run(SEED, 0, rec, BotFactory.create("v00"), Integer.MAX_VALUE);
        assertEquals(0, idle.firstLineDiff);
        assertTrue(idle.lineDiffs > 0);
        assertTrue(Arrays.stream(idle.kd).sum() > Arrays.stream(own.kd).sum(), "a queen that waits loses more to the knights");
        assertEquals(-1, idle.firstRelease, "v00 trains nothing");
        // v16's knights tore down mines and pushed the opponent's queen in the record; without them its state departs.
        assertTrue(idle.diverge >= 0);
        assertNotNull(idle.divergeWhat);
        assertTrue(Arrays.stream(idle.kdClean).sum() <= Arrays.stream(idle.kd).sum());
    }

    @Test
    void theRunStopsAtTheTurnLimitAndAtAMissingRecord() {
        List<List<String[]>> rec = recorded(Referee.play(SEED, BotFactory.create("v16"), BotFactory.create("rival1"), true, 5000));
        Counter.Result limited = Counter.run(SEED, 0, rec, BotFactory.create("v16"), 10);
        assertEquals(10, limited.turns);
        assertEquals(Counter.End.SCRIPT, limited.end);
        assertEquals(limited.hpAt[0], limited.hpEnd[0], "the HP after turn 25 is the last one when the run ends before");

        rec.get(1).set(30, new String[]{null, null});
        Counter.Result cut = Counter.run(SEED, 0, rec, BotFactory.create("v16"), Integer.MAX_VALUE);
        assertEquals(30, cut.turns);
        assertEquals(Counter.End.SCRIPT, cut.end);
    }

    /** A recorded turn-0 build marker is excused for a bot with an empty TRAIN line, as in Follow. */
    @Test
    void aRecordedMarkerIsExcused() {
        List<List<String[]>> rec = recorded(Referee.play(SEED, BotFactory.create("v16"), BotFactory.create("rival1"), true, 5000));
        rec.get(0).set(0, new String[]{rec.get(0).get(0)[0], "TRAIN 5 11 10 12 14 6 8 9"});
        Counter.Result r = Counter.run(SEED, 0, rec, BotFactory.create("v16"), Integer.MAX_VALUE);
        assertEquals(0, r.lineDiffs);
        assertEquals(-1, r.diverge, "the marker only makes the referee warn our seat");
    }

    @Test
    void phasesCoverTheTurns() {
        assertEquals(0, Counter.phase(0));
        assertEquals(0, Counter.phase(24));
        assertEquals(1, Counter.phase(25));
        assertEquals(2, Counter.phase(49 + 1));
        assertEquals(6, Counter.phase(249));
    }

    /** Recorded lines per player from a local game's replay ("p l0 | l1" per player and turn). */
    private static List<List<String[]>> recorded(Referee.Result r) {
        List<List<String[]>> rec = List.of(new ArrayList<>(), new ArrayList<>());
        for (String line : r.replay) {
            String rest = line.substring(2);
            rec.get(line.charAt(0) - '0').add(rest.equals("<none>") ? new String[]{null, null} : rest.split(" \\| ", 2));
        }
        return rec;
    }
}
