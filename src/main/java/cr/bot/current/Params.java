package cr.bot.current;

import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.List;

/**
 * The parameters of {@link MainBot} as public fields; {@link #apply(String)} takes "K=v,K2=v" and unknown keys fail.
 * Since 2026-11-14 this class holds the parameters v16's rules use; the flags of the experiments that were not adopted
 * (APPROACH, UNSTICK, INCOME_LATE and its safety conditions, UPGRADE, WAVE_TOWERS, TOPUP_FROM, WAVE_TOWER_HP, the giants,
 * the archers, GIANT_GUARD, RELEASE_NEAR, DEFENCE_FWD, STAND_REACH, KITE's first rule with KITE_COVER, KITE_MAX,
 * KITE_OVERLAP, LADDER_CLEAR_MAX, OVERLAP_FIRST, OVERLAP_TOUCH, PUMP_LOW, CLEAR_HP, CLEAR_TOUCH, SITE_COVER) left the code
 * and the artifact with their records in {@link cr.bot.Params}, the parameter class of the frozen versions v01-v16, whose
 * javadoc keeps each flag's history and evidence. The frozen copy of this bot at a freeze takes this class with it.
 */
public final class Params {
    /** Income target before the ladder builds towers (3 since v03). */
    public int INCOME_TARGET = 3;
    /** Towers kept before further ones are skipped (6 since v06). */
    public int MAX_TOWERS = 6;
    /** Knight barracks the ladder builds (2 since v06). */
    public int BARRACKS = 2;
    /** Own towers that must stand before the second and every later barracks (4 since v06). */
    public int BARRACKS_AFTER_TOWERS = 4;
    /**
     * Where the second and every later barracks goes: 0, the ladder's usual site; otherwise the free site, not under an
     * enemy tower, nearest to the point this many percent of the way from the home corner to the enemy's (50 since v10).
     */
    public int BARRACKS_FORWARD = 50;
    /** 1: TRAIN only when every own knight barracks is idle and the gold covers all of them, so they release together (since v06). */
    public int TRAIN_SYNC = 1;
    /** Enemy knights closer than this to the queen are the threat that stops her builds and sends her to a tower. */
    public int THREAT_RANGE = 250;
    /**
     * Under threat, with fewer than this many own towers within THREAT_RADIUS of the queen, she builds a new tower on the
     * nearest free site within that radius (not under an enemy tower) before anything else (2 since v06).
     */
    public int THREAT_TOWERS_NEAR = 2;
    /** The radius around the queen for THREAT_TOWERS_NEAR: own towers counted and free sites considered (500 since v06). */
    public int THREAT_RADIUS = 700;
    /** Knights closer than this start the kiting (the step that leaves her farthest from the nearest knight, under cover). */
    public int KITE_RANGE = 250;
    /**
     * The kiting bound to the towers (v08's rule): every step ends within an own tower's range and the score is the distance
     * to the nearest knight less this many percent of the distance to the nearest own tower; with no covered step the flight.
     */
    public int KITE_PULL = 100;
    /** 1: the walk to a site she does not touch is planned around the sites ({@link RoutePlanner}, since v04); 0: the straight BUILD walk. */
    public int ROUTE = 1;
    /** Own mines built before the knight barracks (2 since v05). */
    public int MINES_FIRST = 2;
    /** Tower HP below which the queen tops up an own tower she touches. */
    public int TOWER_HP = 700;
    /**
     * T &gt; 0: from turn T on, while our queen has more HP than the enemy's (the score at the limit), no walk to the ladder's
     * next site and the defence builds only on the site she touches (200 since v09).
     */
    public int LATE_HOLD = 200;
    /**
     * The ladder's sites on the enemy half: 1, a target only while the straight walk to it stays out of every enemy tower's
     * range (since v11); 2, never; 0, always.
     */
    public int SAFE_LADDER = 1;
    /**
     * A &gt; 0: in the first-wave window (an enemy knight barracks or knight out, before WAVE_UNTIL), once an own tower stands
     * or is planned, the ladder's tower target is the free site nearest the point at the walker's height A % of the way to
     * the back edge (50 and 30 since v12).
     */
    public int WAVE_ANCHOR = 50;
    public int WAVE_UNTIL = 30;
    /**
     * R &gt; 0: after the first-wave window and with two own towers, while an enemy knight is within R of the queen and none
     * within THREAT_RANGE, the walk to the ladder's next site becomes a walk to her nearest own tower outside the enemy
     * towers' ranges (the hold; 500 since v13).
     */
    public int LADDER_CLEAR = 500;
    /**
     * R &gt; 0: the hold and the flight take the spot with the most own towers covering it within ceil(R / 60) steps (an own
     * tower's touch point, where she stands, or a heading) instead of her nearest tower (300 since v14).
     */
    public int HOLD_OVERLAP = 300;
    /** 1: the idle queen goes to the own tower with the most own towers covering its centre, not the one nearest home (since v14). */
    public int IDLE_OVERLAP = 1;
    /**
     * P &gt; 0: the ladder's tower target, once a tower stands or is planned, is the free site with the smallest distance to
     * the ladder's point plus P % of the distance to the second-nearest own tower (the nearest while one stands; 50 since v15).
     */
    public int SITE_NEAR = 100;
    /**
     * R &gt; 0: when the rule in force tops up the own tower she touches at DEAD_HP or more, with no knight within THREAT_RANGE
     * and none above DEAD_CLEAR_HP within DEAD_CLEAR, she walks instead to the nearest free gold site or own mine below its
     * maximum within R, under an own tower's cover and outside the enemy towers' ranges, builds or upgrades it and comes
     * back; the errand holds at most 12 turns (400, 700, 500 and 11 since v16).
     */
    public int DEAD_MINE = 400;
    public int DEAD_HP = 700;
    public int DEAD_CLEAR = 500;
    public int DEAD_CLEAR_HP = 11;
    /**
     * H &gt; 0 (experiment 2026-11-14, docs/data/exp-2026-11-14-kite-sim/): when the kiting acts, its 24 headings and standing
     * still are played out for H turns by Rules on a copy of the state (the knights move, the towers fire, the enemy queen
     * waits, no new training); the score is the distance to the nearest knight at the end less KITE_PULL % of the distance
     * to the nearest own tower, less KITE_SIM_W per HP lost; KITE_SIM_PLAN 0 keeps the heading for H turns, 1 takes the first
     * step and stands. v08's binding and the margin of 5 over standing are kept; only the KITE_SIM_TOP headings best by v08's
     * static score are played out (the work of a turn bounded); under 15 ms left, v08's static step. 0: off.
     */
    public int KITE_SIM = 2;
    public int KITE_SIM_W = 100;
    public int KITE_SIM_PLAN = 0;
    public int KITE_SIM_TOP = 24;
    /**
     * H &gt; 0 (experiment 2026-11-15, docs/data/exp-2026-11-15-wave-lead/): while fewer than two own towers stand and the
     * wave condition holds, the own tower she touches is topped up only while its HP is below H instead of TOWER_HP, so she
     * leaves for the second tower sooner. The wave condition: with WAVE_LEAD = 0 a knight wave is coming (an enemy knight
     * barracks trains or an enemy knight is out; v16's retired cap); with WAVE_LEAD = L &gt; 0 the ladder's next target is a
     * tower site and the wave's straight-line ETA to it (to within THREAT_RANGE; knights out, or the turns left of a
     * training plus the walk) is below the turns the tower needs (the queen's straight walk and the build) plus L. 0: off.
     */
    public int WAVE_TOWER_HP = 400;
    public int WAVE_LEAD = 2;
    /**
     * T &gt; 0 (same experiment): once MINES_FIRST mines stand, the ladder's income phase (a further mine while the income is
     * below INCOME_TARGET) waits while the turn is below T or fewer than two own towers stand. 0: off.
     */
    public int MINE_WAIT = 30;
    /**
     * 1 (experiment 2026-11-16, docs/data/exp-2026-11-16-train-near/): once two or more own knight barracks stand, only the
     * one nearest the enemy queen is trained, as soon as it is idle and its gold is there; the others are not trained (the
     * knights of a barracks far from her arrive with half their life). With one own knight barracks, v18's rule. 0: off.
     */
    public int TRAIN_NEAR = 1;
    /**
     * PRESS_TOWER = D &gt; 0 (experiment 2026-11-17, docs/data/exp-2026-11-17-press-towers/): towers in the gaps against an
     * opponent that booms. After the first-wave window, with two or more own towers and fewer than MAX_TOWERS, while the
     * opponent holds PRESS_MINES mines or more, the queen takes the free site nearest her within D of her (centre to
     * centre) whose centre an own tower's range covers, outside the enemy towers' ranges: with PRESS_MODE &amp; 1 where
     * LADDER_CLEAR would hold her (an enemy knight within LADDER_CLEAR, none within THREAT_RANGE); with PRESS_MODE &amp; 4,
     * with no knight that near, in the ladder's tower phase before the ladder's own target. On the site the touch rule
     * builds what the ladder wants there (a tower, or a mine while the income is below its target and the site has gold).
     * In LATE_HOLD's hold only the site she touches. 0: off (v19).
     */
    public int PRESS_TOWER = 220;
    public int PRESS_MODE = 5;
    public int PRESS_MINES = 4;
    /**
     * RUSH_TOWERS=N &gt; 0 (experiment 2026-11-18, docs/data/exp-2026-11-18-rush-towers): towers before the second mine
     * against an early barracks. An enemy knight barracks seen on a turn up to 30 marks a rush (a latch). From then, until
     * N own towers stand, with an own mine up and before turn 40, the ladder takes its first mines (MINES_FIRST) as built
     * and its income target as met, so that a mine not yet built waits for the towers: mine, barracks, tower, tower,
     * mine. The knight barracks keeps its place. 0: off (v20).
     */
    public int RUSH_TOWERS = 2;
    /**
     * ARCHERS (2026-11-18, docs/data/exp-2026-11-18-archers): the answer to the enemy's giants. N &gt; 0: while no own archer
     * barracks stands and an enemy giant barracks stands or an enemy giant is out, an archer barracks on the free site nearest
     * the queen under an own tower's cover (none: the free site nearest the midpoint of the queen and home), before
     * LADDER_CLEAR's hold and the ladder's next site; on a free site she touches it comes after the first mines and a knight
     * barracks the ladder wants (not in LATE_HOLD's hold). One release of archers a giant (out, or in training at an enemy
     * giant barracks) is trained before the knights; while it is wanted and its gold is short, nothing else trains. From the
     * first sighting of an enemy giant barracks or giant until the first archers are in training the knights leave the
     * archers' 100 gold unspent; that hold ends N turns after the sighting while no enemy giant has been seen in training or
     * out, and is back once one is. 0: off (v21).
     */
    public int ARCHERS = 0;
    /**
     * SAFE_STAND = N &gt; 0 (2026-11-19, docs/data/study-2026-11-19-after-v22, findings 7, 11 and 14;
     * docs/data/exp-2026-11-19-retire-archers): with no enemy knight within THREAT_RANGE of her, a BUILD on the own tower
     * the queen touches, at TOWER_HP or more, while she stands inside an enemy tower's range becomes a MOVE to the nearest
     * point of that tower's touch ring (RoutePlanner's landing ring) within N steps along the ring that touches no other
     * site and lies 30 or more outside every enemy tower's range (the margin belongs to that point; she tops up from the
     * first stop outside the range); a top-up below TOWER_HP stays where she stands. In LADDER_CLEAR's hold with
     * HOLD_OVERLAP, the spot where she stands and the end of the walk to the base tower count for nothing when they lie
     * inside an enemy tower's range; the flight under a threat is v22's. 0: off (v22).
     */
    public int SAFE_STAND = 3;

    public Params copy() {
        Params p = new Params();
        p.apply(toString());
        return p;
    }

    public Params apply(String spec) {
        if (spec == null || spec.isBlank()) return this;
        for (String kv : spec.split(",")) {
            if (kv.isBlank()) continue;
            int eq = kv.indexOf('=');
            if (eq < 0) throw new IllegalArgumentException("bad param " + kv);
            String k = kv.substring(0, eq).trim(), v = kv.substring(eq + 1).trim();
            try {
                Field f = Params.class.getField(k);
                if (f.getType() == int.class) f.setInt(this, Integer.parseInt(v));
                else if (f.getType() == long.class) f.setLong(this, Long.parseLong(v));
                else throw new IllegalArgumentException("unsupported type " + k);
            } catch (NoSuchFieldException | IllegalAccessException e) {
                throw new IllegalArgumentException("unknown param " + k, e);
            }
        }
        return this;
    }

    /** Full effective configuration "K=v,..." in field order. */
    @Override
    public String toString() {
        List<String> r = new ArrayList<>();
        for (Field f : Params.class.getFields()) {
            if (Modifier.isStatic(f.getModifiers())) continue;
            try { r.add(f.getName() + "=" + f.get(this)); } catch (IllegalAccessException e) { throw new IllegalStateException(e); }
        }
        return String.join(",", r);
    }
}
