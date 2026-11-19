package cr.bot.field;

import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.List;

/** Tunables of {@link FieldBot} as public fields; {@link #apply(String)} takes "K=v,K2=v" as cr.bot.Params does. */
public final class FieldParams {
    /**
     * The rival R0 (spec "rival"): the field ladder with v08's kiting, two mines first, top-ups to 700 and at most
     * two giants from turn 80; P2's gate G5 from PV4 (2026-11-06, docs/data/exp-2026-11-06-rival/) to PV6
     * (2026-11-14), kept as a spec for the earlier reports.
     */
    public static final String RIVAL = "KITE=1,MINES_FIRST=2,TOWER_HP=700,GIANTS=1,GIANT_TURN=80,GIANTS_MAX=2";
    /**
     * The rival R1 (spec "rival1"): R0 with its knight barracks on the free site nearest the point 35 % of the way from
     * its corner to the enemy's, so that its waves come from about 950 away as the Gold field's do (R0 about 1,200);
     * P2's gate G5 since PV6 (2026-11-14, the user's decision on docs/data/exp-2026-11-13-rival-forward/): v15 scores
     * 0.587 against it (0.873 against R0) and v11-v15 are ordered with every step off zero.
     */
    public static final String RIVAL1 = RIVAL + ",BARRACKS_FORWARD=35";

    /** Income the bot upgrades its mines and takes gold sites towards, once the towers stand. */
    public int INCOME = 8;
    /** Mines taken before the tower line is completed. */
    public int MINES = 3;
    /** Towers kept; further free sites are not taken for towers. */
    public int TOWERS = 4;
    /** A touched own tower below this is topped up (600: 450 and 800 lose 20 and 23 pp against v06 in the calibration). */
    public int TOWER_HP = 600;
    /** 1: a giant barracks once the enemy holds GIANT_TOWERS towers; giants are trained before knights while the enemy has towers (off by default: the giants cost the knight waves and 20 pp against v06). */
    public int GIANTS = 0;
    public int GIANT_TOWERS = 2;
    /** Under threat (enemy knights closer than THREAT_RANGE), fewer own towers than this within THREAT_RADIUS makes her build another. */
    public int THREAT_TOWERS_NEAR = 2;
    public int THREAT_RADIUS = 500;
    public int THREAT_RANGE = 250;
    /**
     * 1: under enemy knights within KITE_RANGE the queen kites within her towers' cover, as v08's KITE=2 (every
     * step ends within an own tower's range; the score is the distance to the nearest knight minus KITE_PULL
     * percent of the distance to the nearest own tower). 0 (default): she stands at her towers, as the field
     * opponent of PV2. Added 2026-11-06 for an opponent that plays like the strongest Silver players, who kite
     * and expand (docs/data/exp-2026-11-06-rival/).
     */
    public int KITE = 0;
    public int KITE_RANGE = 250;
    public int KITE_PULL = 100;
    /** Mines before the knight barracks (1: the field opponent's opening, a mine first; the strongest Silver players open with two). */
    public int MINES_FIRST = 1;
    /** With GIANTS=1: the giant barracks not before this turn (0: whenever the enemy holds GIANT_TOWERS towers; the strongest Silver players build it around turn 84). */
    public int GIANT_TURN = 0;
    /** With GIANTS=1: at most this many giant trainings in a game (0: no limit; the strongest Silver players train one or two). */
    public int GIANTS_MAX = 0;
    /**
     * BARRACKS_FORWARD=F &gt; 0: the knight barracks on the free site (not under an enemy tower) nearest the point F % of
     * the way from the home corner to the enemy's (50: the board's centre), not the plan's site nearest the midpoint of
     * the queen and home; while it is wanted, a touched free site that is not that site gets no barracks. 0 (default):
     * the plan's site, as `field` and R0. Added 2026-11-13 for the rival R1 (docs/data/exp-2026-11-13-rival-forward/):
     * the Gold field releases its knights from about 1,000 away, R0 from about 1,230, and its waves hurt half as much.
     */
    public int BARRACKS_FORWARD = 0;
    /**
     * BARRACKS_SECOND=F &gt; 0: once TOWERS towers stand and one knight barracks, a second knight barracks on the free site
     * nearest the point F % of the way from the home corner to the enemy's, before the giant barracks and the income
     * mines (a touched free site that is not that site gets what the plan's later items want there); with two knight
     * barracks the knights are trained from the one nearer the enemy queen first. 0 (default): one knight barracks.
     * Same experiment (our own v10 builds its second barracks at the centre).
     */
    public int BARRACKS_SECOND = 0;
    /**
     * Knobs of the study of 2026-11-19 (docs/data/study-2026-11-19-after-v22, calib.txt), off by default: giant users as
     * the Gold players play them against archers. GIANT_WAIT=1: a giant is trained only while no own giant is on the
     * board and no own giant barracks trains, and the knights wait for the giant's 140 gold only then (the Gold players
     * train their next giant once the last one is gone and their gold is back at 140). GIANT_SAVE=1: the giant barracks
     * is wanted only with 140 gold in hand, and while it is otherwise due the knights wait below 140; on the turn the gold
     * reaches 140 the knights may still spend it, so the barracks comes late (gboomI: turn 102 / 144 / 182 against the Gold
     * users' 54 / 69 / 94) and the first giant 6 / 8 / 10 turns after it (calib.txt). It was meant to train the first giant
     * on the barracks' next turn, as a fifth to a quarter of the Gold giant games do; it does not.
     */
    public int GIANT_WAIT = 0;
    public int GIANT_SAVE = 0;
    public long SEED = 1;

    public FieldParams apply(String spec) {
        if (spec == null || spec.isBlank()) return this;
        for (String kv : spec.split(",")) {
            if (kv.isBlank()) continue;
            int eq = kv.indexOf('=');
            if (eq < 0) throw new IllegalArgumentException("bad param " + kv);
            String k = kv.substring(0, eq).trim(), v = kv.substring(eq + 1).trim();
            try {
                Field f = FieldParams.class.getField(k);
                if (f.getType() == int.class) f.setInt(this, Integer.parseInt(v));
                else if (f.getType() == long.class) f.setLong(this, Long.parseLong(v));
                else throw new IllegalArgumentException("unsupported type " + k);
            } catch (NoSuchFieldException | IllegalAccessException e) {
                throw new IllegalArgumentException("unknown param " + k, e);
            }
        }
        return this;
    }

    @Override
    public String toString() {
        List<String> r = new ArrayList<>();
        for (Field f : FieldParams.class.getFields()) {
            if (Modifier.isStatic(f.getModifiers())) continue;
            try { r.add(f.getName() + "=" + f.get(this)); } catch (IllegalAccessException e) { throw new IllegalStateException(e); }
        }
        return String.join(",", r);
    }
}
