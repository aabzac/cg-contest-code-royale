package cr.referee;

import cr.bot.Bot;
import cr.core.Command;
import cr.core.Const;
import cr.core.GameState;
import cr.core.InputReader;
import cr.core.MapGen;
import cr.core.Physics;
import cr.core.Protocol;
import cr.core.Rules;
import cr.submit.Build;

import java.util.List;
import java.util.Objects;

/**
 * The arena replay proxy (2026-11-14, docs/data/study-2026-11-14-replay-proxy/): a recorded game played again with an
 * in-process bot in one seat against the other seat's recorded lines. Two simulations run in lockstep from
 * {@code MapGen.generate(seed, 4)}: the counterfactual (the bot's lines for {@code seat}, the record for the other) and the
 * baseline (the record for both, which is the replay itself where CgValidate matched). The opponent's knights chase the
 * bot's queen and its towers fire by the rules, so what the bot's queen loses to the recorded field is reproduced while the
 * opponent's script still does what it did in the record. The first turn on which the opponent's own state (gold, any of
 * its structures: type, barracks type, training and progress, mine rate, tower HP) or its warnings differ from the
 * baseline's is the divergence; after it the script no longer stands for that opponent. The opponent queen's position is
 * tracked apart: her script moves her as recorded unless a collision with the bot's units differs.
 * <p>
 * The bot's own queen is measured with the definitions of the study probe (ArenaProbe, docs/data/study-2026-11-09-v13-gold):
 * the HP lost to knights on a turn is the loss with the enemy towers silenced, the HP lost to towers the loss with the enemy
 * knights removed; a contact turn has an enemy knight within 250 of the queen before the turn. The opponent's HP loss is
 * reported whole and is biased: her recorded moves do not dodge the bot's new waves.
 */
public final class Counter {
    /** Phase starts: phase k covers turns PHASES[k] to PHASES[k + 1] - 1. */
    public static final int[] PHASES = {0, 25, 50, 75, 100, 150, 200, 250};
    /** Turns after which the bot queen's HP is kept (the HP after the turn, or the last one if the run ended before). */
    public static final int[] HP_AT = {25, 50, 75, 100, 150, 200};

    public enum End {
        /** The record has no more lines (its game ended, or the validated turns are used up). */
        SCRIPT,
        /** The counterfactual game ended first (a queen died). */
        OVER
    }

    public static final class Result {
        /** Turns resolved in the counterfactual. */
        public int turns;
        public End end;
        /** Turns where the bot's lines differ from its seat's record (the turn-0 build marker excused, as in Follow). */
        public int lineDiffs;
        public int firstLineDiff = -1;
        /** First turn (the turn resolved) on which the opponent's state or warnings differ from the baseline's; -1: never. */
        public int diverge = -1;
        public String divergeWhat;
        /** First turn after which the opponent queen stands elsewhere than in the baseline; -1: never. */
        public int oppQueenMoved = -1;
        /** By phase: the bot queen's HP lost to knights and to towers, her contact turns, the opponent queen's HP lost. */
        public final int[] kd = new int[PHASES.length - 1], td = new int[PHASES.length - 1];
        public final int[] contact = new int[PHASES.length - 1], dealt = new int[PHASES.length - 1];
        /** Contact turns with the bot's queen inside an own tower's range (since the KITE_SIM experiment of 2026-11-14). */
        public final int[] covered = new int[PHASES.length - 1];
        /** The same sums on the turns before the divergence only. */
        public final int[] kdClean = new int[PHASES.length - 1];
        public final int[] hpAt = new int[HP_AT.length];
        public int firstContact = -1, towersAtContact = -1;
        public int firstRelease = -1, releaseDist = -1;
        public final int[] hpEnd = new int[2];
        /** The counterfactual's winner when it ended (biased like the dealt HP), -1 while running or on a draw. */
        public int winner = -1;
    }

    private Counter() {}

    /**
     * @param recorded per player, the two recorded lines of each turn (null for a missing line)
     * @param maxTurns use at most this many recorded turns (the turns CgValidate matched)
     */
    public static Result run(long seed, int seat, List<List<String[]>> recorded, Bot bot, int maxTurns) {
        if (bot instanceof ProcessBot) throw new IllegalArgumentException("in-process bots only: " + bot.name());
        int opp = 1 - seat;
        GameState cf = MapGen.generate(seed, 4), base = cf.copy();
        GameState knightsOnly = new GameState(), towersOnly = new GameState();
        Rules cfRules = new Rules(), baseRules = new Rules(), probe = new Rules();
        Referee.Feed feed = new Referee.Feed();
        InputReader reader = new InputReader(feed);
        Result r = new Result();
        feed.push(Protocol.initInput(cf));
        read(reader, true);
        bot.init(reader.state);
        int n = Math.min(Math.min(recorded.get(0).size(), recorded.get(1).size()), maxTurns);
        String marker = n > 0 && recorded.get(seat).get(0)[1] != null ? Build.decode(recorded.get(seat).get(0)[1]) : null;
        java.util.Arrays.fill(r.hpAt, -1);
        int t = 0;
        for (; t < n && !cf.over && !base.over; t++) {
            String[] mine = recorded.get(seat).get(t), theirs = recorded.get(opp).get(t);
            if (mine[0] == null || mine[1] == null || theirs[0] == null || theirs[1] == null) break;

            feed.push(Protocol.turnInput(cf, seat));
            read(reader, false);
            Command c = bot.play(reader.state, reader.touchedSite, Long.MAX_VALUE);
            String l0 = c.queenLine(), l1 = c.trainLine();
            boolean excused = t == 0 && marker != null && l1.equals("TRAIN");
            if (!Objects.equals(l0, mine[0]) || !excused && !Objects.equals(l1, mine[1])) {
                if (r.lineDiffs++ == 0) r.firstLineDiff = t;
            }

            Command ours = Command.parse(l0, l1, cf.nSites), them = Command.parse(theirs[0], theirs[1], cf.nSites);
            Command c0 = seat == 0 ? ours : them, c1 = seat == 0 ? them : ours;
            int ph = phase(t);

            // The probe's split of the bot queen's loss: enemy towers silenced, enemy knights removed.
            knightsOnly.copyFrom(cf);
            for (int i = 0; i < knightsOnly.nSites; i++)
                if (knightsOnly.stType[i] == Const.TOWER && knightsOnly.stOwner[i] == opp) knightsOnly.towerRange[i] = 0;
            towersOnly.copyFrom(cf);
            for (int i = 0; i < towersOnly.nCreeps; i++)
                if (towersOnly.cOwner[i] == opp && towersOnly.cType[i] == Const.KNIGHT) towersOnly.cHp[i] = 0;
            towersOnly.removeDeadCreeps();
            probe.resolve(knightsOnly, c0, c1);
            probe.resolve(towersOnly, c0, c1);
            int hp = cf.hp[seat], oppHp = cf.hp[opp];
            r.kd[ph] += hp - knightsOnly.hp[seat];
            r.td[ph] += hp - towersOnly.hp[seat];
            if (r.diverge < 0) r.kdClean[ph] += hp - knightsOnly.hp[seat];

            boolean near = false;
            for (int i = 0; i < cf.nCreeps; i++)
                if (cf.cOwner[i] == opp && cf.cType[i] == Const.KNIGHT
                    && Physics.distSq(cf.cx[i], cf.cy[i], cf.qx[seat], cf.qy[seat]) < 250.0 * 250.0) near = true;
            if (near) {
                r.contact[ph]++;
                for (int i = 0; i < cf.nSites; i++)
                    if (cf.stType[i] == Const.TOWER && cf.stOwner[i] == seat
                        && Physics.distSq(cf.sx[i], cf.sy[i], cf.qx[seat], cf.qy[seat]) < (double) cf.towerRange[i] * cf.towerRange[i]) {
                        r.covered[ph]++;
                        break;
                    }
                if (r.firstContact < 0) {
                    r.firstContact = t;
                    r.towersAtContact = 0;
                    for (int i = 0; i < cf.nSites; i++) if (cf.stType[i] == Const.TOWER && cf.stOwner[i] == seat) r.towersAtContact++;
                }
            }
            boolean[] training = new boolean[cf.nSites];
            for (int i = 0; i < cf.nSites; i++) training[i] = cf.stType[i] == Const.BARRACKS && cf.stOwner[i] == seat && cf.barrTraining[i];
            double eqx = cf.qx[opp], eqy = cf.qy[opp];

            cfRules.resolve(cf, c0, c1);
            Command b0 = seat == 0 ? Command.parse(mine[0], mine[1], base.nSites) : them;
            Command b1 = seat == 0 ? them : Command.parse(mine[0], mine[1], base.nSites);
            baseRules.resolve(base, b0, b1);
            r.turns++;
            r.dealt[ph] += oppHp - cf.hp[opp];

            if (r.firstRelease < 0)
                for (int i = 0; i < cf.nSites; i++)
                    if (!training[i] && cf.stType[i] == Const.BARRACKS && cf.stOwner[i] == seat && cf.barrTraining[i]) {
                        r.firstRelease = t;
                        r.releaseDist = (int) Math.round(Math.sqrt(Physics.distSq(cf.sx[i], cf.sy[i], eqx, eqy)));
                        break;
                    }
            for (int k = 0; k < HP_AT.length; k++) if (t + 1 == HP_AT[k]) r.hpAt[k] = cf.hp[seat];
            if (r.diverge < 0) {
                String what = opponentDiff(cf, base, opp, cfRules.lastWarning[opp], baseRules.lastWarning[opp]);
                if (what != null) { r.diverge = t; r.divergeWhat = what; }
            }
            if (r.oppQueenMoved < 0 && (cf.qx[opp] != base.qx[opp] || cf.qy[opp] != base.qy[opp])) r.oppQueenMoved = t;
        }
        r.end = cf.over ? End.OVER : End.SCRIPT;
        for (int k = 0; k < HP_AT.length; k++) if (r.hpAt[k] < 0) r.hpAt[k] = cf.hp[seat];
        r.hpEnd[0] = cf.hp[seat];
        r.hpEnd[1] = cf.hp[opp];
        if (cf.over) {
            int w = cf.winner();
            r.winner = w < 0 ? -1 : w == seat ? 0 : 1;
        }
        return r;
    }

    /** The input comes from an in-memory feed, so a read error is a bug. */
    private static void read(InputReader reader, boolean init) {
        try {
            if (init) reader.readInit(); else reader.readTurn();
        } catch (java.io.IOException e) {
            throw new java.io.UncheckedIOException(e);
        }
    }

    static int phase(int t) {
        for (int k = PHASES.length - 2; k >= 0; k--) if (t >= PHASES[k]) return k;
        return 0;
    }

    /** What of the opponent's own state or warnings differs between the two simulations after a turn, or null. */
    static String opponentDiff(GameState a, GameState b, int p, String warnA, String warnB) {
        if (a.gold[p] != b.gold[p]) return "gold " + a.gold[p] + " vs " + b.gold[p];
        for (int i = 0; i < a.nSites; i++) {
            boolean ownA = a.stType[i] != Const.NONE && a.stOwner[i] == p, ownB = b.stType[i] != Const.NONE && b.stOwner[i] == p;
            if (!ownA && !ownB) continue;
            if (ownA != ownB || a.stType[i] != b.stType[i]) return "site " + i + " structure";
            if (a.mineRate[i] != b.mineRate[i] || a.towerHp[i] != b.towerHp[i] || a.barrType[i] != b.barrType[i]
                || a.barrTraining[i] != b.barrTraining[i] || a.barrProgress[i] != b.barrProgress[i]) return "site " + i + " state";
        }
        if (!Objects.equals(warnA, warnB)) return "warning " + warnA + " vs " + warnB;
        return null;
    }
}
