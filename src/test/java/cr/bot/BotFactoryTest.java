package cr.bot;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class BotFactoryTest {
    @Test
    void frozenSnapshotIsIndependentOfLiveDefaults() throws Exception {
        Params v01 = BotFactory.snapshot("v01");
        assertEquals(10, v01.INCOME_TARGET);
        assertEquals(4, v01.MAX_TOWERS);
        assertEquals(1, v01.BARRACKS);
        assertEquals(0, v01.UNSTICK);
        Params v02 = BotFactory.snapshot("v02");
        assertEquals(v01.toString().replace("UNSTICK=0", "UNSTICK=1"), v02.toString());
        Params v03 = BotFactory.snapshot("v03");
        assertEquals(v02.toString().replace("INCOME_TARGET=10", "INCOME_TARGET=3").replace("MAX_TOWERS=4", "MAX_TOWERS=8"), v03.toString());
        Params v04 = BotFactory.snapshot("v04");
        assertEquals(v03.toString().replace("ROUTE=0", "ROUTE=1"), v04.toString());
        Params v05 = BotFactory.snapshot("v05");
        assertEquals(v04.toString().replace("MINES_FIRST=0", "MINES_FIRST=2"), v05.toString());
        Params v06 = BotFactory.snapshot("v06");
        assertEquals(v05.toString().replace("MAX_TOWERS=8", "MAX_TOWERS=6").replace("BARRACKS=1", "BARRACKS=2").replace("BARRACKS_AFTER_TOWERS=0", "BARRACKS_AFTER_TOWERS=4")
            .replace("TRAIN_SYNC=0", "TRAIN_SYNC=1").replace("THREAT_TOWERS_NEAR=0", "THREAT_TOWERS_NEAR=2").replace("THREAT_RADIUS=400", "THREAT_RADIUS=500"), v06.toString());
        Params v07 = BotFactory.snapshot("v07");
        assertEquals(v06.toString().replace("KITE=0", "KITE=1"), v07.toString());
        Params v08 = BotFactory.snapshot("v08");
        assertEquals(v07.toString().replace("KITE=1", "KITE=2").replace("KITE_PULL=50", "KITE_PULL=100"), v08.toString());
        Params v09 = BotFactory.snapshot("v09");
        assertEquals(v08.toString().replace("LATE_HOLD=0", "LATE_HOLD=200"), v09.toString());
        Params v10 = BotFactory.snapshot("v10");
        assertEquals(v09.toString().replace("BARRACKS_FORWARD=0", "BARRACKS_FORWARD=50"), v10.toString());
        Params v11 = BotFactory.snapshot("v11");
        assertEquals(v10.toString().replace("SAFE_LADDER=0", "SAFE_LADDER=1"), v11.toString());
        Params v12 = BotFactory.snapshot("v12");
        assertEquals(v11.toString().replace("WAVE_ANCHOR=0", "WAVE_ANCHOR=50").replace("WAVE_UNTIL=50", "WAVE_UNTIL=30"), v12.toString());
        Params v13 = BotFactory.snapshot("v13");
        assertEquals(v12.toString().replace("LADDER_CLEAR=0", "LADDER_CLEAR=500"), v13.toString());
        Params v14 = BotFactory.snapshot("v14");
        assertEquals(v13.toString().replace("HOLD_OVERLAP=0", "HOLD_OVERLAP=300").replace("IDLE_OVERLAP=0", "IDLE_OVERLAP=1"), v14.toString());
        Params v15 = BotFactory.snapshot("v15");
        assertEquals(v14.toString().replace("SITE_NEAR=0", "SITE_NEAR=50"), v15.toString());
        Params v16 = BotFactory.snapshot("v16");
        assertEquals(v15.toString().replace("DEAD_MINE=0", "DEAD_MINE=400").replace("DEAD_CLEAR_HP=0", "DEAD_CLEAR_HP=11"), v16.toString());
        // the live defaults (cr.bot.current.Params, the parameters v16's rules use since the retirement of 2026-11-14) are v16's
        // on every field that remains, and every remaining field is one of v16's
        // KITE_SIM and its weights (experiment 2026-11-14) came after v16's snapshot: restricted's map gives their values before v17
        // (the keys are v17's own snapshot's, so parameters added to the live class later do not touch this chain)
        assertEquals(restricted(BotFactory.params("v16"), BotFactory.params("v17"), java.util.Map.of("KITE_SIM", "0", "KITE_SIM_W", "100", "KITE_SIM_PLAN", "0", "KITE_SIM_TOP", "8")).replace("KITE_SIM=0", "KITE_SIM=3"), BotFactory.params("v17"));
        // WAVE_TOWER_HP, WAVE_LEAD and MINE_WAIT (experiment 2026-11-15, off) came after v17's snapshot: restricted's map gives their values
        assertEquals(restricted(BotFactory.params("v17"), BotFactory.params("v18"), java.util.Map.of("WAVE_LEAD", "0", "WAVE_TOWER_HP", "0", "MINE_WAIT", "0")).replace("WAVE_LEAD=0", "WAVE_LEAD=2").replace("WAVE_TOWER_HP=0", "WAVE_TOWER_HP=400").replace("MINE_WAIT=0", "MINE_WAIT=30"), BotFactory.params("v18"));
        // TRAIN_NEAR (experiment 2026-11-16, off) came after v18's snapshot: the live defaults are v18's with it at 0
        assertEquals(restricted(BotFactory.params("v18"), BotFactory.params("v19"), java.util.Map.of("TRAIN_NEAR", "0")).replace("TRAIN_NEAR=0", "TRAIN_NEAR=1").replace("THREAT_RADIUS=500", "THREAT_RADIUS=700"), BotFactory.params("v19"));
        // PRESS_TOWER (experiment 2026-11-17, off) with its PRESS_MODE and PRESS_MINES came after v19's snapshot: the live defaults are v19's with it at 0
        assertEquals(restricted(BotFactory.params("v19"), BotFactory.params("v20"), java.util.Map.of("PRESS_TOWER", "0", "PRESS_MODE", "5", "PRESS_MINES", "4")).replace("SITE_NEAR=50", "SITE_NEAR=100").replace("PRESS_TOWER=0", "PRESS_TOWER=220"), BotFactory.params("v20"));
        // RUSH_TOWERS (experiment 2026-11-18, off) came after v20's snapshot: the live defaults are v20's with it at 0
        assertEquals(restricted(BotFactory.params("v20"), BotFactory.params("v21"), java.util.Map.of("RUSH_TOWERS", "0")).replace("RUSH_TOWERS=0", "RUSH_TOWERS=2"), BotFactory.params("v21"));
        // ARCHERS (experiment 2026-11-18, off) came after v21's snapshot: the live defaults are v21's with it at 0
        assertEquals(restricted(BotFactory.params("v21"), BotFactory.params("v22"), java.util.Map.of("ARCHERS", "0")).replace("ARCHERS=0", "ARCHERS=40"), BotFactory.params("v22"));
        // SAFE_STAND (experiment 2026-11-19, off) came after v22's snapshot: the live defaults are v22's with it at 0
        assertEquals(restricted(BotFactory.params("v22"), BotFactory.params("v23"), java.util.Map.of("SAFE_STAND", "0")).replace("ARCHERS=40", "ARCHERS=0").replace("SAFE_STAND=0", "SAFE_STAND=3"), BotFactory.params("v23"));
        assertEquals(restricted(BotFactory.params("v23"), BotFactory.params("v24"), java.util.Map.of()).replace("KITE_SIM=3", "KITE_SIM=2").replace("KITE_SIM_TOP=8", "KITE_SIM_TOP=24"), BotFactory.params("v24"));
        assertEquals(new cr.bot.current.Params().toString(), BotFactory.params("v24"), "the live defaults are v24's until the next champion");
        // every field of the shared class must be present in each snapshot of v01-v16, so new live defaults cannot leak in silently
        for (String version : new String[]{"v01", "v02", "v03", "v04", "v05", "v06", "v07", "v08", "v09", "v10", "v11", "v12", "v13", "v14", "v15", "v16"})
            assertEquals(fieldsOf(Params.class), keysOf(BotFactory.params(version)), version);
        // the versions frozen since the retirement of 2026-11-14 have their own Params class: its fields are the snapshot's keys
        for (String version : OWN_PARAMS)
            assertEquals(fieldsOf(Class.forName("cr.bot." + version + ".Params")), keysOf(BotFactory.params(version)), version);
    }

    /** The versions with their own Params class (tools/freeze.py appends each freeze). */
    static final String[] OWN_PARAMS = new String[]{"v17", "v18", "v19", "v20", "v21", "v22", "v23", "v24"};

    static java.util.Set<String> keysOf(String params) {
        java.util.Set<String> keys = new java.util.TreeSet<>();
        for (String kv : params.split(",")) keys.add(kv.substring(0, kv.indexOf('=')).trim());
        return keys;
    }

    static java.util.Set<String> fieldsOf(Class<?> params) {
        java.util.Set<String> fields = new java.util.TreeSet<>();
        for (java.lang.reflect.Field f : params.getFields())
            if (!java.lang.reflect.Modifier.isStatic(f.getModifiers())) fields.add(f.getName());
        return fields;
    }

    @Test
    void unknownBotsAndParamsFail() {
        assertThrows(IllegalArgumentException.class, () -> BotFactory.create("v99"));
        assertThrows(IllegalArgumentException.class, () -> BotFactory.create("current?NO_SUCH=1"));
        assertThrows(IllegalArgumentException.class, () -> BotFactory.snapshot("v99"));
    }

    /** Their parameters are fixed when they are built: an override would be dropped silently. */
    @Test
    void programsAndV00TakeNoParameters() {
        assertThrows(IllegalArgumentException.class, () -> BotFactory.create("submit?MAX_TOWERS=3"));
        assertThrows(IllegalArgumentException.class, () -> BotFactory.create("boss?MAX_TOWERS=3"));
        assertThrows(IllegalArgumentException.class, () -> BotFactory.create("boss4?MAX_TOWERS=3"));
        assertThrows(IllegalArgumentException.class, () -> BotFactory.create("old?MAX_TOWERS=3"));
        assertThrows(IllegalArgumentException.class, () -> BotFactory.create("v00?MAX_TOWERS=3"));
    }

    @Test
    void overridesApplyOnTopOfSnapshot() {
        assertEquals("v01", BotFactory.create("v01?MAX_TOWERS=2").name());
    }

    /** Experiment records name what played: every parameter of an in-process bot, a program's source hash. */
    /** The rival R0 (P2's gate G5): FieldBot with FieldParams.RIVAL before the overrides; the same games as the spelled-out field spec. */
    @Test
    void rivalIsTheFieldBotWithTheRivalParameters() {
        cr.bot.field.FieldParams r0 = new cr.bot.field.FieldParams().apply(cr.bot.field.FieldParams.RIVAL);
        assertEquals("rival " + r0, BotFactory.describe("rival"));
        assertEquals("rival " + new cr.bot.field.FieldParams().apply(cr.bot.field.FieldParams.RIVAL).apply("TOWERS=3"), BotFactory.describe("rival?TOWERS=3"));
        assertTrue(BotFactory.describe("rival").contains("KITE=1") && BotFactory.describe("rival").contains("GIANTS_MAX=2"));
        for (long seed = 1; seed <= 3; seed++) {
            cr.referee.Referee.Result a = cr.referee.Referee.play(seed, BotFactory.create("rival"), BotFactory.create("v09"), false, 50);
            cr.referee.Referee.Result b = cr.referee.Referee.play(seed, BotFactory.create("field?" + cr.bot.field.FieldParams.RIVAL), BotFactory.create("v09"), false, 50);
            assertEquals(b.winner, a.winner, "seed " + seed);
            assertEquals(b.turns, a.turns, "seed " + seed);
            assertArrayEquals(b.score, a.score, "seed " + seed);
        }
    }

    /**
     * The rival R1 (P2's gate G5 since PV6, 2026-11-14): FieldParams.RIVAL1 is R0 with BARRACKS_FORWARD=35 before the
     * overrides; it describes itself as the spelled-out rival spec does and plays the same games.
     */
    @Test
    void rival1IsR0WithTheForwardBarracks() {
        cr.bot.field.FieldParams r1 = new cr.bot.field.FieldParams().apply(cr.bot.field.FieldParams.RIVAL1);
        assertEquals("rival1 " + r1, BotFactory.describe("rival1"));
        assertEquals("rival1 " + new cr.bot.field.FieldParams().apply(cr.bot.field.FieldParams.RIVAL1).apply("TOWERS=3"), BotFactory.describe("rival1?TOWERS=3"));
        assertTrue(BotFactory.describe("rival1").contains("BARRACKS_FORWARD=35") && BotFactory.describe("rival1").contains("GIANTS_MAX=2"));
        assertEquals(BotFactory.describe("rival?BARRACKS_FORWARD=35").replace("rival ", "rival1 "), BotFactory.describe("rival1"), "the same parameters as the arm of the calibration");
        for (long seed = 1; seed <= 3; seed++) {
            cr.referee.Referee.Result a = cr.referee.Referee.play(seed, BotFactory.create("rival1"), BotFactory.create("v15"), false, 50);
            cr.referee.Referee.Result b = cr.referee.Referee.play(seed, BotFactory.create("rival?BARRACKS_FORWARD=35"), BotFactory.create("v15"), false, 50);
            assertEquals(b.winner, a.winner, "seed " + seed);
            assertEquals(b.turns, a.turns, "seed " + seed);
            assertArrayEquals(b.score, a.score, "seed " + seed);
        }
    }

    @Test
    void describeGivesTheEffectiveConfiguration() {
        assertEquals("current " + new cr.bot.current.Params().apply("MAX_TOWERS=3"), BotFactory.describe("current?MAX_TOWERS=3"));
        assertEquals("v01 " + BotFactory.snapshot("v01").apply("MAX_TOWERS=2"), BotFactory.describe("v01?MAX_TOWERS=2"));
        assertEquals("v02 " + BotFactory.snapshot("v02"), BotFactory.describe("v02"));
        assertEquals("v03 " + BotFactory.snapshot("v03"), BotFactory.describe("v03"));
        assertEquals("v04 " + BotFactory.snapshot("v04"), BotFactory.describe("v04"));
        assertEquals("v05 " + BotFactory.snapshot("v05"), BotFactory.describe("v05"));
        assertEquals("v06 " + BotFactory.snapshot("v06"), BotFactory.describe("v06"));
        assertEquals("v07 " + BotFactory.snapshot("v07"), BotFactory.describe("v07"));
        assertEquals("v08 " + BotFactory.snapshot("v08"), BotFactory.describe("v08"));
        assertEquals("v09 " + BotFactory.snapshot("v09"), BotFactory.describe("v09"));
        assertEquals("v10 " + BotFactory.snapshot("v10"), BotFactory.describe("v10"));
        assertEquals("v11 " + BotFactory.snapshot("v11"), BotFactory.describe("v11"));
        assertEquals("v12 " + BotFactory.snapshot("v12"), BotFactory.describe("v12"));
        assertEquals("v13 " + BotFactory.snapshot("v13"), BotFactory.describe("v13"));
        assertEquals("v14 " + BotFactory.snapshot("v14"), BotFactory.describe("v14"));
        assertEquals("v15 " + BotFactory.snapshot("v15"), BotFactory.describe("v15"));
        assertEquals("proc:java -cp x Player", BotFactory.describe("proc:java -cp x Player"));
        assertTrue(BotFactory.describe("boss").matches("boss sha256=([0-9a-f]{64}|missing)"));
        assertTrue(BotFactory.describe("old").matches("old sha256=([0-9a-f]{64}|missing)"));
        assertThrows(IllegalArgumentException.class, () -> BotFactory.describe("v99"));
    }
    /**
     * The "K=v,..." of a snapshot restricted to the keys of the live parameters, in the live order; a live key the snapshot
     * lacks (a parameter added since) takes its value from missing, the old value tools/freeze.py records at the freeze.
     */
    static String restricted(String full, String live, java.util.Map<String, String> missing) {
        java.util.Map<String, String> values = new java.util.LinkedHashMap<>();
        for (String kv : full.split(",")) values.put(kv.substring(0, kv.indexOf('=')), kv.substring(kv.indexOf('=') + 1));
        java.util.List<String> out = new java.util.ArrayList<>();
        for (String kv : live.split(",")) {
            String k = kv.substring(0, kv.indexOf('='));
            String v = values.containsKey(k) ? values.get(k) : missing.get(k);
            assertTrue(v != null, "a live parameter the snapshot does not know and no old value for it: " + k);
            out.add(k + "=" + v);
        }
        return String.join(",", out);
    }
}
