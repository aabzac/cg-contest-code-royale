package cr.bot.v23;

import cr.bot.Bot;
import cr.core.Command;
import cr.core.Const;
import cr.core.GameState;
import cr.core.Physics;
import cr.core.Rules;

/**
 * v23 (frozen copy of current at the freeze of 2026-11-19; the archers retired and the safe stand (v22's archer rule off, v21's play against the giant users; with no enemy knight near, the queen tops up an own tower at 700 HP or more from the nearest point of its touch ring outside every enemy tower's range, and LADDER_CLEAR's hold keeps no spot inside one): ARCHERS=0, SAFE_STAND=3, over v22's rules, see cr.bot.v22.GreedyBot; the parameters in this package's Params):
 * The ladder bot of v16's rules: MINES_FIRST mines, a knight barracks (BARRACKS of them, the later ones once
 * BARRACKS_AFTER_TOWERS towers stand, the second one forward), mines up to the income target, then towers near home
 * (beside the towers that stand); the touched tower topped up below TOWER_HP; under knights the defence tower, the
 * kiting bound to the towers and the flight to the best-covered spot; the hold at the towers while a knight is near; late
 * and ahead no walk out; the dead top-ups of a full tower spent on mines. The walk to the next site is {@link RoutePlanner}'s.
 * Since 2026-11-14 the code holds these rules only: the flags of the experiments that were not adopted left with
 * {@link cr.bot.Params}, the frozen versions' parameter class, which keeps their records.
 */
public final class GreedyBot implements Bot {
    /** Collision passes of a turn without spawns, one per creep sub-step (Rules.processCreeps). */
    private static final int PASSES = 5;
    /** A predicted step shorter than this counts as standing still (creeps make a stuck queen wobble by a unit). */
    private static final double MIN_STEP = 2;
    /** Turns a predicted straight walk is followed at most. */
    private static final int HORIZON = 25;
    /** DEAD_MINE: the mine site the queen walks to instead of pumping a full tower (-1: none) and the turn she set out; the walk's limit in turns. */
    private static final int DEAD_WALK = 12;

    private final Params p;
    private final Physics ph = new Physics();
    private RoutePlanner route;
    private int deadSite = -1, deadSince;
    /** RUSH_TOWERS: an enemy knight barracks was seen by turn RUSH_SEEN. */
    private boolean rushSeen;
    /** ARCHERS: archer trainings ordered so far; the turn an enemy giant barracks or giant was first seen (-1: not yet); an enemy giant has been seen in training or out. */
    private int archerReleases, giantSince = -1;
    private boolean giantTrained;
    /** RUSH_TOWERS: the last turn on which an enemy knight barracks marks a rush, and the turn from which the ladder is v20's again whatever stands. */
    private static final int RUSH_SEEN = 30, RUSH_UNTIL = 40;
    private Boolean homeLeft;

    public GreedyBot(Params p) { this.p = p; }

    @Override public String name() { return "v23"; }

    private static boolean free(GameState s, int i) { return s.stType[i] == Const.NONE; }

    private static boolean underEnemyTower(GameState s, int site) {
        for (int j = 0; j < s.nSites; j++) {
            if (s.stType[j] != Const.TOWER || s.stOwner[j] != 1) continue;
            if (Physics.distSq(s.sx[j], s.sy[j], s.sx[site], s.sy[site]) < (double) s.towerRange[j] * s.towerRange[j]) return true;
        }
        return false;
    }

    private static int nearest(GameState s, double x, double y, java.util.function.IntPredicate ok) {
        int best = -1;
        double bd = Double.MAX_VALUE;
        for (int i = 0; i < s.nSites; i++) {
            if (!ok.test(i)) continue;
            double d = Physics.distSq(s.sx[i], s.sy[i], x, y);
            if (d < bd) { bd = d; best = i; }
        }
        return best;
    }

    @Override
    public Command play(GameState s, int touched, long deadlineNanos) {
        int inc = 0, bar = 0, tow = 0, min = 0, abar = 0;
        for (int i = 0; i < s.nSites; i++) {
            if (s.stOwner[i] != 0) continue;
            if (s.stType[i] == Const.MINE) { inc += s.mineRate[i]; min++; }
            if (s.stType[i] == Const.BARRACKS && s.barrType[i] == Const.KNIGHT) bar++;
            if (s.stType[i] == Const.BARRACKS && s.barrType[i] == Const.ARCHER) abar++;
            if (s.stType[i] == Const.TOWER) tow++;
        }
        // RUSH_TOWERS: an enemy knight barracks seen by turn RUSH_SEEN. Until RUSH_TOWERS own towers stand, with a mine up, the
        // ladder takes its first mines and its income as met, so that the second mine waits for the towers.
        if (p.RUSH_TOWERS > 0 && !rushSeen && s.turn <= RUSH_SEEN)
            for (int i = 0; i < s.nSites; i++)
                if (s.stOwner[i] == 1 && s.stType[i] == Const.BARRACKS && s.barrType[i] == Const.KNIGHT) rushSeen = true;
        final boolean rush = rushSeen && tow < p.RUSH_TOWERS && s.turn < RUSH_UNTIL && min >= 1;
        final int barracks = bar, towers = tow, mines = rush ? Math.max(min, p.MINES_FIRST) : min;
        // ARCHERS: an archer barracks is wanted while none stands and an enemy giant barracks stands or an enemy giant is out.
        final boolean wantArcher = p.ARCHERS > 0 && abar == 0 && giantSeen(s);
        // MINE_WAIT: with the first mines up, the ladder sees the income target as met until the turn and two own towers.
        final int income = rush || p.MINE_WAIT > 0 && min >= p.MINES_FIRST && (s.turn < p.MINE_WAIT || tow < 2) ? Math.max(inc, p.INCOME_TARGET) : inc;
        double qx = s.qx[0], qy = s.qy[0];
        // Home corner: the side we started on (queen 0 starts top-left or bottom-right).
        boolean left = homeLeft(s);
        double hx = left ? 0 : Const.WIDTH, hy = left ? 0 : Const.HEIGHT;

        Command cmd = null;
        int threat = 0;
        for (int i = 0; i < s.nCreeps; i++)
            if (s.cOwner[i] == 1 && s.cType[i] == Const.KNIGHT && Physics.distSq(s.cx[i], s.cy[i], qx, qy) < (double) p.THREAT_RANGE * p.THREAT_RANGE) threat++;
        // LATE_HOLD: late in the game and ahead on HP (the limit's score), the queen stops walking out to build.
        final boolean hold = p.LATE_HOLD > 0 && s.turn >= p.LATE_HOLD && s.hp[0] > s.hp[1];

        if (threat > 0 && p.THREAT_TOWERS_NEAR > 0) {
            // Defence first: another tower near her beats topping up the one she touches.
            double r2 = (double) p.THREAT_RADIUS * p.THREAT_RADIUS;
            int near = 0;
            for (int i = 0; i < s.nSites; i++)
                if (s.stType[i] == Const.TOWER && s.stOwner[i] == 0 && Physics.distSq(s.sx[i], s.sy[i], qx, qy) < r2) near++;
            if (near < p.THREAT_TOWERS_NEAR) {
                int d = nearest(s, qx, qy, i -> free(s, i) && !underEnemyTower(s, i) && Physics.distSq(s.sx[i], s.sy[i], qx, qy) < r2);
                if (d >= 0 && (!hold || d == touched)) cmd = Command.build(d, "TOWER");
            }
        }
        if (cmd == null) cmd = p.KITE_SIM > 0 ? kiteSim(s, qx, qy, deadlineNanos) : kite(s, qx, qy);
        // DEAD_MINE: she reaches the mine site chosen instead of a dead top-up: its mine before the touch rule's other builds.
        if (cmd == null && p.DEAD_MINE > 0 && deadSite >= 0 && touched == deadSite && threat == 0 && free(s, touched) && s.sGold[touched] > 0
            && !underEnemyTower(s, touched))
            cmd = Command.build(touched, "MINE");
        if (cmd == null && touched >= 0 && !underEnemyTower(s, touched)) {
            int t = touched;
            if (s.stType[t] == Const.MINE && s.stOwner[t] == 0 && s.mineRate[t] < s.sMaxMine[t] && threat == 0)
                cmd = Command.build(t, "MINE");
            else if (s.stType[t] == Const.TOWER && s.stOwner[t] == 0) {
                // WAVE_TOWER_HP: the first tower's top-ups end early when the wave would beat the second tower (the ladder follows).
                if (s.towerHp[t] < p.TOWER_HP && !waveLeave(s, t, hold, qx, qy, hx, hy, mines, barracks, income, towers)) cmd = Command.build(t, "TOWER");
            } else if (free(s, t)) {
                if (mines < p.MINES_FIRST && s.sGold[t] > 0 && threat == 0) cmd = Command.build(t, "MINE");
                else if (wantsBarracks(p, barracks, towers)) cmd = Command.build(t, "BARRACKS-KNIGHT");
                else if (wantArcher) cmd = Command.build(t, "BARRACKS-ARCHER");
                else if (income < p.INCOME_TARGET && s.sGold[t] > 0 && threat == 0) cmd = Command.build(t, "MINE");
                else if (towers < p.MAX_TOWERS) cmd = Command.build(t, "TOWER");
            }
        }
        // DEAD_MINE: the errand goes on while it is worth it (no threat, no knight within DEAD_CLEAR, the site still a free gold
        // site or an own mine below its maximum, outside the enemy towers' ranges, at most DEAD_WALK turns), else it is over.
        if (p.DEAD_MINE > 0 && deadSite >= 0) {
            boolean worth = threat == 0 && clearOfKnights(s, qx, qy, p.DEAD_CLEAR, p.DEAD_CLEAR_HP) && !underEnemyTower(s, deadSite)
                && s.turn - deadSince <= DEAD_WALK && (free(s, deadSite) ? s.sGold[deadSite] > 0
                    : s.stType[deadSite] == Const.MINE && s.stOwner[deadSite] == 0 && s.mineRate[deadSite] < s.sMaxMine[deadSite]);
            if (!worth) deadSite = -1;
            else if (cmd == null) cmd = walkTo(s, Command.build(deadSite, "MINE"), touched == deadSite, hx, hy, barracks, income, towers);
        }
        if (cmd == null && threat > 0) {
            int tw = nearest(s, qx, qy, i -> s.stType[i] == Const.TOWER && s.stOwner[i] == 0);
            if (tw >= 0) cmd = Command.build(tw, "TOWER");
            else cmd = Command.move((int) hx, (int) hy);
            // HOLD_OVERLAP: the flight goes to the best-covered spot within reach rather than to her nearest tower.
            if (p.HOLD_OVERLAP > 0 && tw >= 0) {
                Command o = overlapSpot(s, qx, qy, touched, tw, false);
                if (o != null) cmd = o;
            }
        }
        // ARCHERS: the archer barracks before LADDER_CLEAR's hold and the ladder's next site (a knight barracks the ladder wants comes first).
        if (cmd == null && wantArcher && !hold && !wantsBarracks(p, barracks, towers)) {
            int a = archerSite(s, qx, qy, hx, hy);
            if (a >= 0) cmd = walkTo(s, Command.build(a, "BARRACKS-ARCHER"), false, hx, hy, barracks, income, towers);
        }
        // LADDER_CLEAR: an enemy knight within reach but not yet a threat, after the first wave and with two towers up: no
        // walk to a new site; her nearest own tower outside the enemy towers' ranges instead (a top-up when she touches it).
        // HOLD_OVERLAP: the hold stands on the best-covered spot within reach rather than at her nearest tower.
        if (p.LADDER_CLEAR > 0 && cmd == null && !clearOfKnights(s, qx, qy, p.LADDER_CLEAR) && threat == 0 && towers >= 2 && !firstWaveWindow(s, p)) {
            // PRESS_TOWER (PRESS_MODE & 1): against an opponent that booms, the covered free site near her instead of the hold.
            if ((p.PRESS_MODE & 1) != 0) cmd = pressTower(s, qx, qy, touched, towers, hold, hx, hy, barracks, income);
            int tw = cmd != null ? -1 : nearest(s, qx, qy, i -> s.stType[i] == Const.TOWER && s.stOwner[i] == 0 && !underEnemyTower(s, i));
            if (tw >= 0) {
                cmd = Command.build(tw, "TOWER");
                if (p.HOLD_OVERLAP > 0) {
                    Command o = overlapSpot(s, qx, qy, touched, tw, true);
                    if (o != null) cmd = o;
                }
            }
        }
        // PRESS_TOWER (PRESS_MODE & 4): with no knight near either, the ladder's tower phase takes the covered free site near her first.
        if (cmd == null && (p.PRESS_MODE & 4) != 0 && towers >= 2 && !firstWaveWindow(s, p) && !wantsBarracks(p, barracks, towers) && income >= p.INCOME_TARGET)
            cmd = pressTower(s, qx, qy, touched, towers, hold, hx, hy, barracks, income);
        if (cmd == null) {
            int target = hold ? -1 : nextSite(s, qx, qy, hx, hy, p, mines, barracks, income, towers, -1, -1);
            if (target >= 0) {
                String what = !free(s, target) || mines < p.MINES_FIRST && s.sGold[target] > 0 ? "MINE"
                    : wantsBarracks(p, barracks, towers) ? "BARRACKS-KNIGHT" : income < p.INCOME_TARGET ? "MINE" : "TOWER";
                cmd = walkTo(s, Command.build(target, what), false, hx, hy, barracks, income, towers);
            } else {
                int tw = nearest(s, hx, hy, i -> s.stType[i] == Const.TOWER && s.stOwner[i] == 0);
                if (tw >= 0 && p.IDLE_OVERLAP == 1) {
                    // IDLE_OVERLAP: the idle tower is the best-covered one; a planned walk.
                    int it = idleTower(s, hx, hy, tw);
                    cmd = walkTo(s, Command.build(it, "TOWER"), it == touched, hx, hy, barracks, income, towers);
                } else cmd = tw >= 0 ? Command.build(tw, "TOWER") : Command.move((int) hx, (int) hy);
            }
        }
        // DEAD_MINE: the rule in force tops up the tower she touches at DEAD_HP or more (100 HP at most, 10 or less from 790):
        // with no threat and no knight within DEAD_CLEAR she sets out for a gold site or an own mine below its maximum under
        // her towers' cover within DEAD_MINE instead, and the errand holds over the next turns (above).
        if (p.DEAD_MINE > 0 && deadSite < 0 && touched >= 0 && cmd.queen == Command.BUILD && cmd.site == touched && "TOWER".equals(cmd.structure)
            && s.stType[touched] == Const.TOWER && s.stOwner[touched] == 0 && s.towerHp[touched] >= p.DEAD_HP
            && threat == 0 && clearOfKnights(s, qx, qy, p.DEAD_CLEAR, p.DEAD_CLEAR_HP)) {
            int m = deadMineSite(s, qx, qy);
            if (m >= 0) {
                deadSite = m;
                deadSince = s.turn;
                cmd = walkTo(s, Command.build(m, "MINE"), false, hx, hy, barracks, income, towers);
            }
        }
        // SAFE_STAND: with no threat, no stand at the own tower she touches inside an enemy tower's range while the tower holds
        // TOWER_HP or more (a top-up there is worth little); a step along its touch ring to the nearest point outside every
        // enemy range, from where the top-up goes on. A top-up below TOWER_HP stays where she stands.
        if (p.SAFE_STAND > 0 && threat == 0 && touched >= 0 && cmd.queen == Command.BUILD && cmd.site == touched
            && s.stType[touched] == Const.TOWER && s.stOwner[touched] == 0 && s.towerHp[touched] >= p.TOWER_HP
            && underEnemyTowerAt(s, qx, qy)) {
            Command m = safeStand(s, qx, qy, touched);
            if (m != null) cmd = m;
        }

        return cmd.train(train(s));
    }

    /** SAFE_STAND: the margin outside every enemy tower's range that the target point keeps. */
    private static final int SAFE_MARGIN = 30;

    /**
     * SAFE_STAND: of 72 points of the touch ring of the own tower t (RoutePlanner's landing ring, its radius + LANDING_RING
     * from its centre), the one nearest the queen along the ring within SAFE_STAND steps (the engine pushes her out of the
     * site on the way, so she slides along the ring rather than walking the chord), that lies on the board, touches no
     * other site and lies SAFE_MARGIN or more outside every enemy tower's range; of two as near, the one farther outside
     * the nearest enemy range. Null when there is none.
     */
    private Command safeStand(GameState s, double qx, double qy, int t) {
        double rho = s.sr[t] + RoutePlanner.LANDING_RING, reach = (double) p.SAFE_STAND * Const.QUEEN_SPEED;
        double aq = Math.atan2(qy - s.sy[t], qx - s.sx[t]), bestArc = Double.MAX_VALUE, bestOut = -Double.MAX_VALUE;
        int bx = -1, by = -1;
        for (int k = 0; k < 72; k++) {
            double a = k * Math.PI / 36;
            int x = (int) Math.round(s.sx[t] + rho * Math.cos(a)), y = (int) Math.round(s.sy[t] + rho * Math.sin(a));
            if (x < Const.QUEEN_RADIUS || y < Const.QUEEN_RADIUS || x > Const.WIDTH - Const.QUEEN_RADIUS || y > Const.HEIGHT - Const.QUEEN_RADIUS) continue;
            double da = Math.abs(a - aq) % (2 * Math.PI), arc = rho * Math.min(da, 2 * Math.PI - da), out = Double.MAX_VALUE;
            if (arc > reach) continue;
            boolean ok = true;
            for (int i = 0; i < s.nSites && ok; i++) {
                double touch = s.sr[i] + Const.QUEEN_RADIUS + Const.TOUCHING_DELTA;
                if (i != t && Physics.distSq(s.sx[i], s.sy[i], x, y) < touch * touch) ok = false;
                if (s.stType[i] == Const.TOWER && s.stOwner[i] == 1) {
                    double o = Math.sqrt(Physics.distSq(s.sx[i], s.sy[i], x, y)) - s.towerRange[i];
                    if (o < SAFE_MARGIN) ok = false;
                    out = Math.min(out, o);
                }
            }
            if (!ok) continue;
            if (arc < bestArc - 1e-6 || arc <= bestArc + 1e-6 && out > bestOut) { bestArc = arc; bestOut = out; bx = x; by = y; }
        }
        return bx < 0 ? null : Command.move(bx, by);
    }

    /**
     * PRESS_TOWER: BUILD TOWER on the free site nearest the queen within PRESS_TOWER of her whose centre an own tower's
     * range covers, outside the enemy towers' ranges, while the opponent holds PRESS_MINES mines or more and fewer than
     * MAX_TOWERS own towers stand (the walk is {@link #walkTo}'s). Null when the rule is off, when there is no such site,
     * and in LATE_HOLD's hold unless she touches the site.
     */
    private Command pressTower(GameState s, double qx, double qy, int touched, int towers, boolean hold, double hx, double hy, int barracks, int income) {
        if (p.PRESS_TOWER <= 0 || towers >= p.MAX_TOWERS) return null;
        int enemyMines = 0;
        for (int i = 0; i < s.nSites; i++) if (s.stOwner[i] == 1 && s.stType[i] == Const.MINE) enemyMines++;
        if (enemyMines < p.PRESS_MINES) return null;
        double r2 = (double) p.PRESS_TOWER * p.PRESS_TOWER;
        int site = nearest(s, qx, qy, i -> free(s, i) && !underEnemyTower(s, i) && Physics.distSq(s.sx[i], s.sy[i], qx, qy) < r2 && coveredByOwnTower(s, s.sx[i], s.sy[i]));
        if (site < 0 || hold && site != touched) return null;
        return walkTo(s, Command.build(site, "TOWER"), site == touched, hx, hy, barracks, income, towers);
    }

    /** ARCHERS: an enemy giant is out or an enemy giant barracks stands. */
    static boolean giantSeen(GameState s) {
        for (int c = 0; c < s.nCreeps; c++) if (s.cOwner[c] == 1 && s.cType[c] == Const.GIANT) return true;
        for (int i = 0; i < s.nSites; i++) if (s.stOwner[i] == 1 && s.stType[i] == Const.BARRACKS && s.barrType[i] == Const.GIANT) return true;
        return false;
    }

    /**
     * ARCHERS: the archer barracks' site: the free site nearest the queen whose centre an own tower covers, else the
     * free site nearest the midpoint of the queen and home; none under an enemy tower; -1 when no site is free.
     */
    private int archerSite(GameState s, double qx, double qy, double hx, double hy) {
        int a = nearest(s, qx, qy, i -> free(s, i) && !underEnemyTower(s, i) && coveredByOwnTower(s, s.sx[i], s.sy[i]));
        return a >= 0 ? a : nearest(s, (qx + hx) / 2, (qy + hy) / 2, i -> free(s, i) && !underEnemyTower(s, i));
    }

    /**
     * WAVE_TOWER_HP: whether the top-ups of the own tower t she touches end now. Fewer than two own towers stand, the tower
     * has WAVE_TOWER_HP or more, and the wave condition holds: with WAVE_LEAD = 0 a knight wave is coming; with WAVE_LEAD
     * &gt; 0 the ladder's next target is a free site that would get a tower and the wave's ETA to it is below the turns the
     * tower needs (the straight walk, floor((d - (r + 35)) / 60) + 1, and the build) plus WAVE_LEAD.
     */
    private boolean waveLeave(GameState s, int t, boolean hold, double qx, double qy, double hx, double hy, int mines, int barracks, int income, int towers) {
        if (p.WAVE_TOWER_HP <= 0 || towers >= 2 || s.towerHp[t] < p.WAVE_TOWER_HP) return false;
        if (p.WAVE_LEAD <= 0) return knightWaveComing(s);
        int x = hold ? -1 : nextSite(s, qx, qy, hx, hy, p, mines, barracks, income, towers, -1, -1);
        if (x < 0 || !free(s, x) || mines < p.MINES_FIRST && s.sGold[x] > 0 || wantsBarracks(p, barracks, towers) || income < p.INCOME_TARGET) return false;
        double d = Math.sqrt(Physics.distSq(qx, qy, s.sx[x], s.sy[x])) - (s.sr[x] + Const.QUEEN_RADIUS + Const.TOUCHING_DELTA);
        int need = (d <= 0 ? 0 : (int) (d / Const.QUEEN_SPEED) + 1) + 1 + p.WAVE_LEAD;
        return waveEta(s, s.sx[x], s.sy[x]) < need;
    }

    /** An enemy knight wave is coming: an enemy knight barracks trains, or enemy knights are on the board. */
    static boolean knightWaveComing(GameState s) {
        for (int i = 0; i < s.nSites; i++)
            if (s.stOwner[i] == 1 && s.stType[i] == Const.BARRACKS && s.barrType[i] == Const.KNIGHT && s.barrTraining[i]) return true;
        for (int i = 0; i < s.nCreeps; i++)
            if (s.cOwner[i] == 1 && s.cType[i] == Const.KNIGHT) return true;
        return false;
    }

    /**
     * WAVE_LEAD: the fewest turns until an enemy knight can be within THREAT_RANGE of (x, y) in a straight line: a knight on
     * the board walks its speed a turn; a training enemy knight barracks releases after the turns left of its training.
     * Double.MAX_VALUE when there is neither.
     */
    double waveEta(GameState s, double x, double y) {
        double eta = Double.MAX_VALUE;
        int v = Const.CREEP_SPEED[Const.KNIGHT];
        for (int i = 0; i < s.nCreeps; i++)
            if (s.cOwner[i] == 1 && s.cType[i] == Const.KNIGHT)
                eta = Math.min(eta, Math.max(0, Math.sqrt(Physics.distSq(s.cx[i], s.cy[i], x, y)) - p.THREAT_RANGE) / v);
        for (int i = 0; i < s.nSites; i++)
            if (s.stOwner[i] == 1 && s.stType[i] == Const.BARRACKS && s.barrType[i] == Const.KNIGHT && s.barrTraining[i])
                eta = Math.min(eta, Const.CREEP_BUILD_TIME[Const.KNIGHT] - s.barrProgress[i]
                    + Math.max(0, Math.sqrt(Physics.distSq(s.sx[i], s.sy[i], x, y)) - p.THREAT_RANGE) / v);
        return eta;
    }

    /**
     * DEAD_MINE's site: the nearest to the queen within DEAD_MINE of a free gold site or an own mine below its maximum, under an
     * own tower's cover and outside the enemy towers' ranges; -1 when none.
     */
    private int deadMineSite(GameState s, double qx, double qy) {
        double r2 = (double) p.DEAD_MINE * p.DEAD_MINE;
        return nearest(s, qx, qy, i -> Physics.distSq(s.sx[i], s.sy[i], qx, qy) < r2 && !underEnemyTower(s, i) && coveredByOwnTower(s, s.sx[i], s.sy[i])
            && (free(s, i) ? s.sGold[i] > 0 : s.stType[i] == Const.MINE && s.stOwner[i] == 0 && s.mineRate[i] < s.sMaxMine[i]));
    }

    /**
     * TRAIN: own idle knight barracks in id order while the gold lasts, each wave kept within the live cap
     * of {@link Const#CREEP_LIMIT} creeps alive plus requested (the referee refuses the whole line
     * otherwise). With TRAIN_SYNC=1 nothing is trained while any own barracks trains or the gold
     * does not cover every own barracks, so that all of them start together. With TRAIN_NEAR, once two or more own knight
     * barracks stand, only the one nearest the enemy queen, on its own gold. With ARCHERS, an own idle archer barracks
     * comes first while an enemy giant is out or in training and has no archers of its own yet.
     */
    int[] train(GameState s) {
        int gold = s.gold[0], units = 0, idle = 0, cost = 0, own = 0, nearest = -1;
        for (int i = 0; i < s.nCreeps; i++) if (s.cOwner[i] == 0) units++;
        int[] train = new int[s.nSites];
        int n = 0;
        double near = Double.MAX_VALUE;
        for (int i = 0; i < s.nSites; i++) {
            if (s.stType[i] != Const.BARRACKS || s.stOwner[i] != 0 || s.barrType[i] != Const.KNIGHT) continue;
            own++;
            double d = Physics.distSq(s.sx[i], s.sy[i], s.qx[1], s.qy[1]);
            if (d < near) { near = d; nearest = i; }
            if (s.barrTraining[i]) idle = Integer.MIN_VALUE;
            else { idle++; cost += Const.CREEP_COST[s.barrType[i]]; }
        }
        int archer = -1;
        if (p.ARCHERS > 0) {
            // ARCHERS: one release of archers a giant (out, or in training at an enemy giant barracks), before the knights; while it
            // is wanted and its gold is short, nothing else trains.
            int giants = 0, archers = 0, ab = -1, ac = Const.CREEP_COST[Const.ARCHER], au = Const.CREEP_COUNT[Const.ARCHER];
            boolean giantBarracks = false;
            for (int i = 0; i < s.nCreeps; i++) {
                if (s.cOwner[i] == 1 && s.cType[i] == Const.GIANT) giants++;
                if (s.cOwner[i] == 0 && s.cType[i] == Const.ARCHER) archers++;
            }
            for (int i = 0; i < s.nSites; i++) {
                if (s.stType[i] != Const.BARRACKS) continue;
                if (s.stOwner[i] == 1 && s.barrType[i] == Const.GIANT) { giantBarracks = true; if (s.barrTraining[i]) giants++; }
                if (s.stOwner[i] != 0 || s.barrType[i] != Const.ARCHER) continue;
                if (s.barrTraining[i]) archers += au;
                else if (ab < 0) ab = i;
            }
            if ((giantBarracks || giants > 0) && giantSince < 0) giantSince = s.turn;
            if (giants > 0) giantTrained = true;
            if (ab >= 0 && giants > 0 && archers < au * giants && units + au <= Const.CREEP_LIMIT) {
                if (gold < ac) return new int[0];
                archer = ab;
                gold -= ac;
                units += au;
                archerReleases++;
            } else if ((giantBarracks || giants > 0) && archerReleases == 0 && (giantTrained || s.turn - giantSince < p.ARCHERS)) {
                // Until the first archers are in training the knights leave their gold unspent, from the sighting of an enemy giant
                // barracks or giant; with no giant seen in training or out the hold ends ARCHERS turns after the sighting.
                gold -= ac;
            }
        }
        if (p.TRAIN_NEAR == 1 && own >= 2) {
            // TRAIN_NEAR: only the barracks nearest the enemy queen trains, as soon as it is idle and its gold is there.
            int c = Const.CREEP_COST[Const.KNIGHT], u = Const.CREEP_COUNT[Const.KNIGHT];
            boolean knights = !s.barrTraining[nearest] && gold >= c && units + u <= Const.CREEP_LIMIT;
            return knights ? (archer >= 0 ? new int[] {archer, nearest} : new int[] {nearest}) : archer >= 0 ? new int[] {archer} : new int[0];
        }
        if (archer >= 0) train[n++] = archer;
        if (p.TRAIN_SYNC == 1 && (idle <= 0 || gold < cost)) return java.util.Arrays.copyOf(train, n);
        for (int i = 0; i < s.nSites; i++) {
            if (s.stType[i] != Const.BARRACKS || s.stOwner[i] != 0 || s.barrTraining[i] || s.barrType[i] != Const.KNIGHT) continue;
            int c = Const.CREEP_COST[s.barrType[i]], u = Const.CREEP_COUNT[s.barrType[i]];
            if (gold < c || units + u > Const.CREEP_LIMIT) continue;
            gold -= c;
            units += u;
            train[n++] = i;
        }
        return java.util.Arrays.copyOf(train, n);
    }

    /**
     * The kiting bound to the towers (v08): with enemy knights within KITE_RANGE, the MOVE (200 ahead on the heading, kept on
     * the board) whose predicted step leaves the queen farthest from the nearest of them less KITE_PULL percent of the
     * distance to her nearest own tower, at least 5 better than standing; the step must move her, end outside enemy tower
     * range and within an own tower's range. Ties: the step ending nearer to her nearest own tower. Null when no knight is
     * within range or no step gains (the flight follows).
     */
    private Command kite(GameState s, double qx, double qy) {
        double r2 = (double) p.KITE_RANGE * p.KITE_RANGE, d0 = Double.MAX_VALUE;
        int n = 0;
        for (int i = 0; i < s.nCreeps; i++) {
            if (s.cOwner[i] != 1 || s.cType[i] != Const.KNIGHT) continue;
            double d = Physics.distSq(s.cx[i], s.cy[i], qx, qy);
            if (d < r2) n++;
            if (d < d0) d0 = d;
        }
        if (n == 0) return null;
        double pull = p.KITE_PULL / 100.0;
        double a0 = Math.atan2(qy - Const.HEIGHT / 2.0, qx - Const.WIDTH / 2.0);
        Command best = null;
        double bestScore = Math.sqrt(d0) - pull * Math.sqrt(nearestOwnTowerSq(s, qx, qy)) + 5, bestTower = Double.MAX_VALUE;
        for (int k = 0; k < 24; k++) {
            double a = a0 + k * Math.PI / 12;
            Command m = heading(qx, qy, a);
            ph.queenStep(s, qx, qy, m.x, m.y, PASSES);
            double x = ph.rx, y = ph.ry;
            if (Physics.distSq(x, y, qx, qy) < MIN_STEP * MIN_STEP) continue;
            if (underEnemyTowerAt(s, x, y)) continue;
            if (!coveredByOwnTower(s, x, y)) continue;
            double near = Double.MAX_VALUE;
            for (int i = 0; i < s.nCreeps; i++)
                if (s.cOwner[i] == 1 && s.cType[i] == Const.KNIGHT) near = Math.min(near, Physics.distSq(s.cx[i], s.cy[i], x, y));
            double tower = nearestOwnTowerSq(s, x, y);
            double score = Math.sqrt(near) - pull * Math.sqrt(tower);
            if (score > bestScore || score == bestScore && tower < bestTower) { bestScore = score; bestTower = tower; best = m; }
        }
        return best;
    }

    /**
     * KITE_SIM: v08's kiting with each plan played out by {@link Rules} for KITE_SIM turns instead of scored with the knights
     * standing (the trigger, the 24 headings, the binding of the first step and the margin of 5 over standing as in
     * {@link #kite}). Under 15 ms left of the turn, v08's static step.
     */
    private Command kiteSim(GameState s, double qx, double qy, long deadlineNanos) {
        double r2 = (double) p.KITE_RANGE * p.KITE_RANGE;
        boolean any = false;
        for (int i = 0; i < s.nCreeps && !any; i++)
            any = s.cOwner[i] == 1 && s.cType[i] == Const.KNIGHT && Physics.distSq(s.cx[i], s.cy[i], qx, qy) < r2;
        if (!any) return null;
        if (deadlineNanos - System.nanoTime() < 15_000_000L) return kite(s, qx, qy);
        if (rules == null) { rules = new Rules(); start = new GameState(); sim = new GameState(); }
        // The players at their global seats: the referee resolves collisions in seat order (player 0 starts top-left).
        me = homeLeft(s) ? 0 : 1;
        toGlobal(s, start, me);
        // Units that cannot reach her within the plan (a knight walks 100 a turn) are left out of it: they cost collisions only.
        double reach = 100.0 * p.KITE_SIM + 200;
        for (int i = 0; i < start.nCreeps; i++)
            if (Physics.distSq(start.cx[i], start.cy[i], start.qx[me], start.qy[me]) > reach * reach) start.cHp[i] = 0;
        start.removeDeadCreeps();
        // So are the spawns of barracks beyond that reach (a spawn resolves its collisions to the end, the costly part).
        for (int i = 0; i < start.nSites; i++)
            if (start.stType[i] == Const.BARRACKS && Physics.distSq(start.sx[i], start.sy[i], start.qx[me], start.qy[me]) > reach * reach)
                start.barrTraining[i] = false;
        // The headings that pass v08's binding on the predicted first step, ranked by v08's static score (ties: nearer a
        // tower); the KITE_SIM_TOP best are played out, which bounds the work of a turn.
        double pull = p.KITE_PULL / 100.0;
        double a0 = Math.atan2(qy - Const.HEIGHT / 2.0, qx - Const.WIDTH / 2.0);
        int n = 0;
        for (int k = 0; k < 24; k++) {
            double a = a0 + k * Math.PI / 12;
            Command m = heading(qx, qy, a);
            ph.queenStep(s, qx, qy, m.x, m.y, PASSES);
            double x = ph.rx, y = ph.ry;
            if (Physics.distSq(x, y, qx, qy) < MIN_STEP * MIN_STEP || underEnemyTowerAt(s, x, y) || !coveredByOwnTower(s, x, y)) continue;
            double near = Double.MAX_VALUE;
            for (int i = 0; i < s.nCreeps; i++)
                if (s.cOwner[i] == 1 && s.cType[i] == Const.KNIGHT) near = Math.min(near, Physics.distSq(s.cx[i], s.cy[i], x, y));
            double tower = nearestOwnTowerSq(s, x, y);
            candA[n] = a;
            candScore[n] = Math.sqrt(near) - pull * Math.sqrt(tower);
            candTower[n++] = tower;
        }
        for (int i = 1; i < n; i++)
            for (int j = i; j > 0 && (candScore[j] > candScore[j - 1] || candScore[j] == candScore[j - 1] && candTower[j] < candTower[j - 1]); j--) {
                double t = candA[j]; candA[j] = candA[j - 1]; candA[j - 1] = t;
                t = candScore[j]; candScore[j] = candScore[j - 1]; candScore[j - 1] = t;
                t = candTower[j]; candTower[j] = candTower[j - 1]; candTower[j - 1] = t;
            }
        if (n == 0) return null;
        double bestScore = rollout(Double.NaN) + 5, bestTower = Double.MAX_VALUE;
        Command best = null;
        for (int c = 0; c < Math.min(n, p.KITE_SIM_TOP); c++) {
            double score = rollout(candA[c]);
            if (score > bestScore || score == bestScore && endTower < bestTower) { bestScore = score; bestTower = endTower; best = heading(qx, qy, candA[c]); }
        }
        return best;
    }

    /** KITE_SIM's candidate headings, their static scores and their tower distances. */
    private final double[] candA = new double[24], candScore = new double[24], candTower = new double[24];

    /**
     * The bot's view (player 0 is itself) relabelled into g with the players at their global seats: as it is for seat 0;
     * for seat 1 the owners, the queens and the creep blocks swapped (the global player 0's creeps first, each block in its
     * order), so that Rules resolves collisions in the referee's order. Hidden values stay the view's.
     */
    static void toGlobal(GameState s, GameState g, int me) {
        g.copyFrom(s);
        g.over = false;
        g.active[0] = g.active[1] = true;
        if (me == 0) return;
        for (int i = 0; i < s.nSites; i++) if (s.stOwner[i] >= 0) g.stOwner[i] = 1 - s.stOwner[i];
        for (int p2 = 0; p2 < 2; p2++) {
            g.qx[p2] = s.qx[1 - p2]; g.qy[p2] = s.qy[1 - p2];
            g.hp[p2] = s.hp[1 - p2]; g.score[p2] = s.score[1 - p2]; g.gold[p2] = s.gold[1 - p2];
        }
        int k = 0;
        for (int owner = 1; owner >= 0; owner--)
            for (int i = 0; i < s.nCreeps; i++) {
                if (s.cOwner[i] != owner) continue;
                g.cx[k] = s.cx[i]; g.cy[k] = s.cy[i]; g.cType[k] = s.cType[i]; g.cHp[k] = s.cHp[i];
                g.cOwner[k++] = 1 - owner;
            }
    }

    /** KITE_SIM's scratch: the rules, the starting state at the global seats, the played state, our seat in them. */
    private Rules rules;
    private GameState start, sim;
    private int me;
    /** The distance squared to the nearest own tower at the end of the last rollout. */
    private double endTower;

    /** One plan from {@link #start} (a = NaN: standing still); its score, with endTower set. */
    private double rollout(double a) {
        sim.copyFrom(start);
        Command wait = Command.waitCmd();
        int hp0 = sim.hp[me];
        for (int t = 0; t < p.KITE_SIM && !sim.over; t++) {
            Command ours = Double.isNaN(a) || t > 0 && p.KITE_SIM_PLAN == 1 ? wait : heading(sim.qx[me], sim.qy[me], a);
            rules.resolve(sim, me == 0 ? ours : wait, me == 0 ? wait : ours);
        }
        double x = sim.qx[me], y = sim.qy[me], near = 600, tower = Double.MAX_VALUE;
        for (int i = 0; i < sim.nCreeps; i++)
            if (sim.cOwner[i] != me && sim.cType[i] == Const.KNIGHT) near = Math.min(near, Math.sqrt(Physics.distSq(sim.cx[i], sim.cy[i], x, y)));
        for (int i = 0; i < sim.nSites; i++)
            if (sim.stType[i] == Const.TOWER && sim.stOwner[i] == me) tower = Math.min(tower, Physics.distSq(sim.sx[i], sim.sy[i], x, y));
        endTower = tower == Double.MAX_VALUE ? 0 : tower;
        return near - p.KITE_PULL / 100.0 * Math.sqrt(endTower) - p.KITE_SIM_W * (hp0 - sim.hp[me]);
    }

    /** The walk to a BUILD target: as it is when the queen touches the site or ROUTE is off, else {@link RoutePlanner}'s plan. */
    private Command walkTo(GameState s, Command build, boolean touching, double hx, double hy, int barracks, int income, int towers) {
        if (touching || p.ROUTE != 1) return build;
        if (route == null) route = new RoutePlanner();
        return route.plan(s, build, hx, hy, p, barracks, income, towers);
    }

    private static double nearestOwnTowerSq(GameState s, double x, double y) {
        double tower = Double.MAX_VALUE;
        for (int i = 0; i < s.nSites; i++)
            if (s.stType[i] == Const.TOWER && s.stOwner[i] == 0) tower = Math.min(tower, Physics.distSq(s.sx[i], s.sy[i], x, y));
        return tower == Double.MAX_VALUE ? 0 : tower;
    }

    private static boolean coveredByOwnTower(GameState s, double x, double y) {
        for (int i = 0; i < s.nSites; i++)
            if (s.stType[i] == Const.TOWER && s.stOwner[i] == 0 && Physics.distSq(s.sx[i], s.sy[i], x, y) < (double) s.towerRange[i] * s.towerRange[i]) return true;
        return false;
    }

    private static boolean underEnemyTowerAt(GameState s, double x, double y) {
        for (int j = 0; j < s.nSites; j++)
            if (s.stType[j] == Const.TOWER && s.stOwner[j] == 1 && Physics.distSq(s.sx[j], s.sy[j], x, y) < (double) s.towerRange[j] * s.towerRange[j]) return true;
        return false;
    }

    /** No enemy knight within r of (x, y); r = 0 is always clear. */
    static boolean clearOfKnights(GameState s, double x, double y, int r) {
        return clearOfKnights(s, x, y, r, 0);
    }

    /** No enemy knight with more than minHp HP within r of (x, y) (minHp = 0 counts every knight); r = 0 is always clear. */
    static boolean clearOfKnights(GameState s, double x, double y, int r, int minHp) {
        if (r <= 0) return true;
        for (int i = 0; i < s.nCreeps; i++)
            if (s.cOwner[i] == 1 && s.cType[i] == Const.KNIGHT && s.cHp[i] > minHp && Physics.distSq(s.cx[i], s.cy[i], x, y) < (double) r * r) return false;
        return true;
    }

    /** The own towers whose range covers (x, y). */
    static int cover(GameState s, double x, double y) {
        int n = 0;
        for (int i = 0; i < s.nSites; i++)
            if (s.stType[i] == Const.TOWER && s.stOwner[i] == 0 && Physics.distSq(s.sx[i], s.sy[i], x, y) < (double) s.towerRange[i] * s.towerRange[i]) n++;
        return n;
    }

    /** How deep (x, y) lies inside the own towers' ranges: the sum over the covering towers of the range less the distance. */
    private static double depth(GameState s, double x, double y) {
        double d = 0;
        for (int i = 0; i < s.nSites; i++) {
            if (s.stType[i] != Const.TOWER || s.stOwner[i] != 0) continue;
            double r = s.towerRange[i] - Math.sqrt(Physics.distSq(s.sx[i], s.sy[i], x, y));
            if (r > 0) d += r;
        }
        return d;
    }

    /**
     * HOLD_OVERLAP: the command for the spot with the most own towers covering it among those within
     * ceil(HOLD_OVERLAP / 60) steps of the queen, or null when none is better covered than the end of v13's straight walk
     * to its tower (base). The spots: her position; the touch points of own towers outside enemy ranges on the straight
     * walk to them; the predicted positions on 24 headings. None inside an enemy tower's range, and in the hold (no knight
     * within THREAT_RANGE of her) none within THREAT_RANGE of an enemy knight. Among the best covered: an own tower's
     * touch point (the fewest steps first; the one she touches is a top-up), then standing, then the fewest steps on a
     * heading (the deepest inside the ranges on a tie); a tie between a spot off the towers and a touch point goes to the towers.
     */
    private Command overlapSpot(GameState s, double qx, double qy, int touched, int base, boolean hold) {
        int reach = (p.HOLD_OVERLAP + Const.QUEEN_SPEED - 1) / Const.QUEEN_SPEED;
        double x = qx, y = qy;
        for (int n = 0; n < HORIZON && !touches(s, base, x, y); n++) {
            if (!advances(s, x, y, base)) break;
            x = ph.rx;
            y = ph.ry;
        }
        // At the towers: the end of v13's walk, then the best-covered touch point within reach that beats it. SAFE_STAND, in
        // LADDER_CLEAR's hold: an end inside an enemy tower's range counts for nothing, so the hold does not walk back into it.
        final boolean safeHold = p.SAFE_STAND > 0 && hold;
        int touch = safeHold && underEnemyTowerAt(s, x, y) ? -1 : cover(s, x, y), touchSteps = 0, touchTower = -1;
        for (int j = 0; j < s.nSites; j++) {
            if (s.stType[j] != Const.TOWER || s.stOwner[j] != 0 || underEnemyTower(s, j)) continue;
            double tx = qx, ty = qy;
            int n = 0;
            while (n < reach && !touches(s, j, tx, ty) && advances(s, tx, ty, j)) {
                tx = ph.rx;
                ty = ph.ry;
                n++;
            }
            if (!touches(s, j, tx, ty) || underEnemyTowerAt(s, tx, ty) || hold && !clearOfKnights(s, tx, ty, p.THREAT_RANGE)) continue;
            int c = cover(s, tx, ty);
            if (c > touch || c == touch && touchTower >= 0 && n < touchSteps) {
                touch = c;
                touchSteps = n;
                touchTower = j;
            }
        }
        // Off the towers: where she stands, then a heading that beats it.
        // SAFE_STAND, in LADDER_CLEAR's hold (no threat): where she stands inside an enemy tower's range is no spot to keep.
        int open = safeHold && underEnemyTowerAt(s, qx, qy) ? -1 : cover(s, qx, qy), openSteps = 0;
        double openDepth = 0;
        Command openMove = null;
        double a0 = Math.atan2(qy - Const.HEIGHT / 2.0, qx - Const.WIDTH / 2.0);
        for (int k = 0; k < 24; k++) {
            double a = a0 + k * Math.PI / 12, fx = qx, fy = qy;
            Command first = null;
            for (int n = 1; n <= reach; n++) {
                Command m = heading(fx, fy, a);
                if (!steps(s, fx, fy, m.x, m.y)) break;
                fx = ph.rx;
                fy = ph.ry;
                if (n == 1) first = m;
                if (underEnemyTowerAt(s, fx, fy) || hold && !clearOfKnights(s, fx, fy, p.THREAT_RANGE)) break;
                int c = cover(s, fx, fy);
                if (c < open || c == open && openMove == null) continue;
                double d = depth(s, fx, fy);
                if (c > open || n < openSteps || n == openSteps && d > openDepth) {
                    open = c;
                    openSteps = n;
                    openDepth = d;
                    openMove = first;
                }
            }
        }
        // A tie goes to the towers (v14).
        if (open > touch) return openMove != null ? openMove : Command.move((int) qx, (int) qy);
        return touchTower >= 0 ? Command.build(touchTower, "TOWER") : null;
    }

    /**
     * The idle queen's tower: def (the own tower nearest the home corner), or with IDLE_OVERLAP the own tower with the most
     * own towers covering its centre (a tie: nearer the corner). Towers inside an enemy tower's range are candidates only
     * when no other stands.
     */
    private int idleTower(GameState s, double hx, double hy, int def) {
        boolean anySafe = false;
        for (int i = 0; i < s.nSites; i++)
            if (s.stType[i] == Const.TOWER && s.stOwner[i] == 0 && !underEnemyTower(s, i)) anySafe = true;
        final boolean safeOnly = anySafe;
        int tw = def;
        if (p.IDLE_OVERLAP == 1) {
            int bestCover = -1;
            double bd = Double.MAX_VALUE;
            for (int i = 0; i < s.nSites; i++) {
                if (s.stType[i] != Const.TOWER || s.stOwner[i] != 0 || safeOnly && underEnemyTower(s, i)) continue;
                int c = cover(s, s.sx[i], s.sy[i]);
                double d = Physics.distSq(s.sx[i], s.sy[i], hx, hy);
                if (c > bestCover || c == bestCover && d < bd) {
                    bestCover = c;
                    bd = d;
                    tw = i;
                }
            }
        }
        return tw;
    }

    /**
     * Whether the ladder wants a knight barracks next: fewer than BARRACKS stand, and the second and
     * later ones wait until BARRACKS_AFTER_TOWERS own towers stand.
     */
    static boolean wantsBarracks(Params p, int barracks, int towers) {
        return barracks < p.BARRACKS && (barracks == 0 || towers >= p.BARRACKS_AFTER_TOWERS);
    }

    /**
     * The ladder's next site to take for the walker at (wx, wy) (the queen, or ROUTE's landing point), the nearest to
     * the midpoint of the walker and home, or -1 when the ladder is complete; site skip is left out. Counts are the
     * bot's own structures. (hx, hy) is the home corner, for the forward second barracks (BARRACKS_FORWARD).
     * A free gold site while fewer than MINES_FIRST mines stand; otherwise, until the barracks, the
     * income target and the tower cap are met, a free site, which needs gold in the mine phase (the
     * barracks built, the income below its target). Sites under an enemy tower are never targets, nor, with SAFE_LADDER,
     * sites on the enemy half that the straight walk reaches only through an enemy tower's range (1) or at all (2). With
     * WAVE_ANCHOR, in the first-wave window the tower-phase target, once a tower stands or is planned, is the nearest to the
     * point at the walker's height WAVE_ANCHOR % of the way to the back edge instead. With SITE_NEAR the tower-phase target,
     * once a tower stands or is planned, is the free site with the smallest distance to that point plus SITE_NEAR % of the
     * distance to the second-nearest own tower (the nearest while one stands); planned is the site of a tower being built,
     * counted as an own tower, or -1.
     */
    static int nextSite(GameState s, double wx, double wy, double hx, double hy, Params p, int mines, int barracks, int income, int towers, int skip, int planned) {
        double cx = (wx + hx) / 2, cy = (wy + hy) / 2;
        java.util.function.IntPredicate ok = i -> i != skip && !underEnemyTower(s, i) && safeLadder(s, p, wx, wy, hx, hy, i);
        if (mines < p.MINES_FIRST) {
            int t = nearest(s, cx, cy, i -> ok.test(i) && free(s, i) && s.sGold[i] > 0);
            if (t >= 0) return t;
        }
        boolean wantBarracks = wantsBarracks(p, barracks, towers);
        if (!wantBarracks && income >= p.INCOME_TARGET && towers >= p.MAX_TOWERS) return -1;
        if (wantBarracks && barracks >= 1 && p.BARRACKS_FORWARD > 0) {
            // The second barracks forward: the free site nearest to the point BARRACKS_FORWARD % of the way from home to the enemy's corner.
            double f = p.BARRACKS_FORWARD / 100.0, fx = hx + f * (Const.WIDTH - 2 * hx), fy = hy + f * (Const.HEIGHT - 2 * hy);
            int t = nearest(s, fx, fy, i -> ok.test(i) && free(s, i));
            if (t >= 0) return t;
        }
        boolean minePhase = !wantBarracks && income < p.INCOME_TARGET;
        // WAVE_ANCHOR: in the first-wave window, once a tower stands or is planned, the tower target is the free site nearest
        // the point at the walker's height WAVE_ANCHOR % of the way to the back edge, not the midpoint toward the home corner.
        boolean anchor = p.WAVE_ANCHOR > 0 && !wantBarracks && !minePhase && towers >= 1 && firstWaveWindow(s, p);
        double ax = anchor ? wx + (hx - wx) * (p.WAVE_ANCHOR / 100.0) : cx, ay = anchor ? wy : cy;
        if (p.SITE_NEAR > 0 && !wantBarracks && !minePhase && towers >= 1) {
            // SITE_NEAR: the free site by its distance to the ladder's point and its distance to the second-nearest own tower.
            int best = -1;
            double bs = Double.MAX_VALUE;
            for (int i = 0; i < s.nSites; i++) {
                if (!ok.test(i) || !free(s, i)) continue;
                double d1 = Double.MAX_VALUE, d2 = Double.MAX_VALUE;
                for (int j = 0; j < s.nSites; j++) {
                    boolean own = s.stType[j] == Const.TOWER && s.stOwner[j] == 0;
                    if (!own && j != planned) continue;
                    double d = Physics.distSq(s.sx[j], s.sy[j], s.sx[i], s.sy[i]);
                    if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d;
                }
                if (d2 == Double.MAX_VALUE) d2 = d1 == Double.MAX_VALUE ? 0 : d1;
                double score = Math.sqrt(Physics.distSq(s.sx[i], s.sy[i], ax, ay)) + p.SITE_NEAR / 100.0 * Math.sqrt(d2);
                if (score < bs) { bs = score; best = i; }
            }
            return best;
        }
        return nearest(s, ax, ay, i -> ok.test(i) && free(s, i) && (!minePhase || s.sGold[i] > 0));
    }

    /**
     * WAVE_ANCHOR's first-wave window: an enemy knight barracks stands (training or not) or an enemy knight is on the
     * board, and the turn is below WAVE_UNTIL (0: no end).
     */
    static boolean firstWaveWindow(GameState s, Params p) {
        if (p.WAVE_UNTIL > 0 && s.turn >= p.WAVE_UNTIL) return false;
        for (int i = 0; i < s.nSites; i++)
            if (s.stOwner[i] == 1 && s.stType[i] == Const.BARRACKS && s.barrType[i] == Const.KNIGHT) return true;
        for (int i = 0; i < s.nCreeps; i++)
            if (s.cOwner[i] == 1 && s.cType[i] == Const.KNIGHT) return true;
        return false;
    }

    /**
     * SAFE_LADDER: whether site i may be the ladder's target for the walker at (wx, wy). A site on our half (not nearer
     * the enemy's corner than ours) always may; one on the enemy half with SAFE_LADDER=1 only while the straight walk to
     * it stays out of every enemy tower's range, with 2 never.
     */
    static boolean safeLadder(GameState s, Params p, double wx, double wy, double hx, double hy, int i) {
        if (p.SAFE_LADDER == 0) return true;
        if (Physics.distSq(s.sx[i], s.sy[i], hx, hy) <= Physics.distSq(s.sx[i], s.sy[i], Const.WIDTH - hx, Const.HEIGHT - hy)) return true;
        return p.SAFE_LADDER == 1 && !walkUnderEnemyTower(s, wx, wy, i);
    }

    /** Whether the straight walk from (x, y) to site i, until she touches it, passes through an enemy tower's range (checked every 20). */
    static boolean walkUnderEnemyTower(GameState s, double x, double y, int i) {
        double d = Math.sqrt(Physics.distSq(x, y, s.sx[i], s.sy[i])), stop = s.sr[i] + Const.QUEEN_RADIUS + Const.TOUCHING_DELTA;
        for (double w = 0; w <= d - stop; w += 20) {
            double f = w / d;
            if (underEnemyTowerAt(s, x + f * (s.sx[i] - x), y + f * (s.sy[i] - y))) return true;
        }
        return false;
    }

    private static boolean touches(GameState s, int site, double x, double y) {
        return Physics.lessInt(Physics.distSq(s.sx[site], s.sy[site], x, y), s.sr[site] + Const.QUEEN_RADIUS + Const.TOUCHING_DELTA);
    }

    /** Whether walking from (x,y) towards (tx,ty) moves the queen at least {@link #MIN_STEP}; she ends in ph.rx, ph.ry. */
    private boolean steps(GameState s, double x, double y, double tx, double ty) {
        ph.queenStep(s, x, y, tx, ty, PASSES);
        return Physics.distSq(ph.rx, ph.ry, x, y) >= MIN_STEP * MIN_STEP;
    }

    /** Whether the straight step from (x,y) towards the site makes her touch it or moves her; she ends in ph.rx, ph.ry. */
    private boolean advances(GameState s, double x, double y, int site) {
        return steps(s, x, y, s.sx[site], s.sy[site]) || touches(s, site, ph.rx, ph.ry);
    }

    /** A MOVE 200 ahead on the heading, kept on the board. */
    private static Command heading(double x, double y, double a) {
        return Command.move((int) Math.max(0, Math.min(Const.WIDTH, Math.round(x + 200 * Math.cos(a)))),
            (int) Math.max(0, Math.min(Const.HEIGHT, Math.round(y + 200 * Math.sin(a)))));
    }

    private boolean homeLeft(GameState s) {
        if (homeLeft == null) homeLeft = s.qx[0] < Const.WIDTH / 2.0;
        return homeLeft;
    }
}
