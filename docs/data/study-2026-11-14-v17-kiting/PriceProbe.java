import cr.bot.Bot;
import cr.bot.BotFactory;
import cr.core.Command;
import cr.core.Const;
import cr.core.GameState;
import cr.core.MapGen;
import cr.core.Physics;
import cr.core.Rules;
import cr.referee.Follow;
import cr.tools.CgReplay;
import cr.tools.CgValidate;

import java.io.BufferedReader;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.stream.Stream;

/**
 * Study probe (2026-11-14, docs/data/study-2026-11-14-v17-kiting, second round): the price of the kiting rollout's decisions
 * on the arena. Not part of the build; compiled against build/classes/java/main together with the v13 study's ArenaProbe
 * (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java, unchanged), which serves as the second path of the check.
 * <p>
 * Input: answers-v16.csv (AnswerProbe with v16 on v17's recorded games: v16's two lines on every compared turn, with v16's
 * memory following the recorded states) and v17's recorded games. A decision is a row of answers-v16.csv with same = 0 (v16's
 * lines differ from v17's recorded ones; 10,626 turns in 265 games, all of them contact turns by footprint.txt).
 * <p>
 * Each game is rebuilt as cr.referee.Follow and cr.tools.CgValidate rebuild it: MapGen.generate(seed, 4), then
 * Rules.resolve with both players' recorded lines turn by turn (the lines split as CgAttribute.lines splits them, the seat by
 * agent id). On the state at the start of each decision turn t, four plays, each on a copy, with the opponent's recorded lines
 * fixed:
 *   r1  turn t with our recorded (v17's) lines: the record;
 *   c1  turn t with v16's answer (its queen line and TRAIN line) in place of ours;
 *   r3  turns t, t+1, t+2 with our recorded lines: the record;
 *   c3  v16's answer on turn t, then our recorded lines on t+1 and t+2 (a MOVE target is a point and a BUILD of a site she does
 *       not touch walks to it, so v17's later lines stay meaningful from another position).
 * A play stops early when the game is over or the record ends (the columns r3turns / c3turns say how many turns it resolved).
 * Definitions, per play:
 *   kd, td  the HP our queen loses to knights and to towers, ArenaProbe's split on each turn: kd from a copy with the
 *           opponent's towers' ranges set to 0, td from a copy with the opponent's knights removed, both resolved with the
 *           turn's commands; summed over the play's turns. Each source is counted alone, so kd + td can differ from the
 *           turn's whole loss: more when together they would take more HP than she has, less when a hit needs both (the
 *           knights' collisions moving her across an enemy tower's range boundary). Every such turn is printed ("split gap")
 *           with her position after the turn and in td's copy and the enemy towers whose range holds one and not the other;
 *   loss    the HP she loses in the play (all sources, the state's own resolution); hp her HP at the end;
 *   nearK   at the end, the distance from her to the nearest enemy knight (-1: none); k250 the enemy knights within 250;
 *   cov     at the end, the own towers whose range covers her (ArenaProbe's towersCov); qx, qy her position.
 * The start state's hp0, nearK0, k250_0 and cov0 are the same quantities before turn t (ArenaProbe's row of turn t).
 * Checks printed on stdout (the numbers also go to the csv files for price.py):
 *   hud     the record's end HP (r1 after turn t, r3 after its last turn) against the queen HP the CG replay's HUD shows after
 *           that turn (read as CgValidate reads it): the recorded lines resolved on the rebuilt states must reproduce the
 *           recorded HP exactly;
 *   lines   our recorded lines at t against answers-v16.csv's recQueen / recTrain;
 *   second path (--recheck K: every K-th decision in file order, 1 = all): ArenaProbe.game on the record with our lines of
 *           turn t replaced by v16's answer and cut after turn t+3, rebuilt from turn 0 by ArenaProbe's own code; its rows t..t+2
 *           must give c1's and c3's kd, td and HP, its rows t+1 and t+3 (the states after turn t and after t+2) c1's and c3's
 *           end HP, nearK, k250, towersCov and position. The rows go to the check csv;
 *   regen   (--regen v16) v16 run again through Follow on every game as AnswerProbe runs it (a fresh BotFactory.create per game,
 *           a 10 000 ms deadline, so the answers do not depend on time); every answer must equal answers-v16.csv's botQueen /
 *           botTrain.
 * Usage (from the repository root; GSON is the gson jar of the Gradle cache, see probe.sh; MSYS_NO_PATHCONV=1 under Git Bash):
 *   javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/price-probe-classes \
 *         docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java docs/data/study-2026-11-14-v17-kiting/PriceProbe.java
 *   java -cp "build/price-probe-classes;build/classes/java/main;build/resources/main;$GSON" PriceProbe [--recheck K] [--regen v16]
 *        [--games N] &lt;answers-v16.csv&gt; &lt;agentId,agentId,...&gt; &lt;prices.csv&gt; &lt;prices-check.csv&gt; &lt;replay files or directories...&gt;
 * The study's run (R = ../../../replays):
 *   PriceProbe --recheck 1 --regen v16 replays/study/gold-v17-2026-11-14/answers-v16.csv 6882833,6882862,6882887
 *     replays/study/gold-v17-2026-11-14/prices.csv replays/study/gold-v17-2026-11-14/prices-check.csv $R/arena/v17/gold/upload-0{1,2,3}/games
 * Nothing here depends on time (no bot is timed: v16's answers come from the csv; the regen check gives v16 10 s a turn).
 */
public final class PriceProbe {
    static final long TURN_MS = 10_000;
    static final String ANSWERS_HEADER = "gid,seat,t,touched,recQueen,botQueen,recTrain,botTrain,same,marker";
    /** ArenaProbe's turns.csv columns (ArenaProbe.headers); game() writes the rows without the header. */
    static final List<String> PROBE_COLS = Arrays.asList(("gid,seat,us,t,hp,hpAfter,kd,td,gold,income,qx,qy,cmd,site,what,touch,touchKind,touchHp,"
        + "targetKind,targetCov,targetDist,T,M,B,nearT,nearTHp,k250,k500,k800,nearK,eKnights,oKnights,eGiants,covFree,covFreeGold,nearCovFree,"
        + "nearFree,minesCov,towersLow,thpSum,qCov,eTow,kHpMax500,kHpSum500,kHpSum250,towersCov,minTHp,minTDist,lowTDist,lowTCovDist,towersIn510,"
        + "towersIn400,bestCov180,bestCov300,bestCovFull300").split(","));
    static final int P_SEAT = PROBE_COLS.indexOf("seat"), P_T = PROBE_COLS.indexOf("t"), P_HP = PROBE_COLS.indexOf("hp"),
        P_HPA = PROBE_COLS.indexOf("hpAfter"), P_KD = PROBE_COLS.indexOf("kd"), P_TD = PROBE_COLS.indexOf("td"), P_QX = PROBE_COLS.indexOf("qx"),
        P_QY = PROBE_COLS.indexOf("qy"), P_K250 = PROBE_COLS.indexOf("k250"), P_NEARK = PROBE_COLS.indexOf("nearK"),
        P_COV = PROBE_COLS.indexOf("towersCov");

    /** A row of answers-v16.csv. */
    static final class Answer {
        int seat, t, touched;
        String recQueen, botQueen, recTrain, botTrain;
        boolean same;
    }

    /** What one play did. */
    static final class Outcome {
        int turns, kd, td, loss, hp, k250, cov;
        double nearK = -1, qx, qy;
        boolean over;
        /** The turns whose loss differs from kd + td, with the diagnosis of {@link #gap}. */
        final List<String> gaps = new ArrayList<>();
    }

    /** The wrapped bot of the regen check (as AnswerProbe.Logging): forwards and keeps its two lines of every turn. */
    static final class Logging implements Bot {
        final Bot inner;
        final List<String[]> answers = new ArrayList<>();

        Logging(Bot inner) { this.inner = inner; }

        @Override public String name() { return inner.name(); }

        @Override public void init(GameState s) { inner.init(s); }

        @Override public Command play(GameState s, int touchedSite, long deadlineNanos) {
            Command c = inner.play(s, touchedSite, deadlineNanos);
            answers.add(new String[]{Integer.toString(touchedSite), c.queenLine(), c.trainLine()});
            return c;
        }
    }

    public static void main(String[] args) throws Exception {
        List<String> rest = new ArrayList<>();
        int every = 0, limit = Integer.MAX_VALUE;
        String regen = null;
        for (int i = 0; i < args.length; i++) {
            switch (args[i]) {
                case "--recheck": every = Integer.parseInt(args[++i]); break;
                case "--regen": regen = args[++i]; break;
                case "--games": limit = Integer.parseInt(args[++i]); break;
                default: rest.add(args[i]);
            }
        }
        if (rest.size() < 5) {
            System.err.println("usage: PriceProbe [--recheck K] [--regen v16] [--games N] <answers-v16.csv> <agentId,...> <prices.csv> <prices-check.csv> <replays...>");
            System.exit(2);
        }
        long t0 = System.nanoTime();
        Map<Long, TreeMap<Integer, Answer>> answers = readAnswers(Paths.get(rest.get(0)));
        Set<Long> agents = new HashSet<>();
        for (String a : rest.get(1).split(",")) agents.add(Long.parseLong(a.trim()));
        Path out = Paths.get(rest.get(2)), checkOut = Paths.get(rest.get(3));
        if (out.getParent() != null) Files.createDirectories(out.getParent());
        if (checkOut.getParent() != null) Files.createDirectories(checkOut.getParent());
        List<Path> files = new ArrayList<>();
        for (int i = 4; i < rest.size(); i++) {
            Path p = Paths.get(rest.get(i));
            if (Files.isDirectory(p)) try (Stream<Path> s = Files.walk(p)) {
                s.filter(f -> f.getFileName().toString().matches("\\d+\\.json")).sorted().forEach(files::add);
            }
            else files.add(p);
        }
        int expected = 0;
        Set<Long> expectedGames = new HashSet<>();
        for (Map.Entry<Long, TreeMap<Integer, Answer>> e : answers.entrySet())
            for (Answer a : e.getValue().values()) if (!a.same) { expected++; expectedGames.add(e.getKey()); }
        System.out.println("answers: " + answers.size() + " games, " + expected + " decisions (same = 0) in " + expectedGames.size() + " games");
        if (regen != null) System.out.println("regen bot " + regen + ": " + BotFactory.describe(regen));

        int games = 0, decisions = 0, lineMismatch = 0, beyondValid = 0, noAnswers = 0, gaps = 0;
        List<String> gapLines = new ArrayList<>();
        int hud1Eq = 0, hud1Ne = 0, hud3Eq = 0, hud3Ne = 0;
        int rechecked = 0, recheckAllEq = 0;
        Map<String, int[]> recheckField = new TreeMap<>();   // field -> {compared, equal}
        long regenRows = 0, regenMismatch = 0;
        int regenCountMismatch = 0;
        List<String> examples = new ArrayList<>();
        try (PrintWriter w = new PrintWriter(Files.newBufferedWriter(out, StandardCharsets.UTF_8));
             PrintWriter cw = new PrintWriter(Files.newBufferedWriter(checkOut, StandardCharsets.UTF_8))) {
            StringBuilder h = new StringBuilder("gid,upload,seat,t,n,valid,touched,recQueen,recTrain,botQueen,botTrain,hp0,nearK0,k250_0,cov0,hud1,hud3");
            for (String p : new String[]{"r1", "c1", "r3", "c3"})
                for (String c : new String[]{"turns", "kd", "td", "loss", "hp", "nearK", "k250", "cov", "qx", "qy", "over"}) h.append(',').append(p).append(c);
            w.println(h);
            StringBuilder ch = new StringBuilder("gid,t");
            for (String c : CHECK_FIELDS) ch.append(",mine_").append(c).append(",probe_").append(c);
            cw.println(ch);
            for (Path f : files) {
                if (games >= limit) break;
                CgReplay g = CgReplay.load(f);
                int seat = agents.contains(g.agentId[0]) ? 0 : agents.contains(g.agentId[1]) ? 1 : -1;
                if (seat < 0) continue;
                games++;
                TreeMap<Integer, Answer> ans = answers.get(g.gameId);
                if (ans == null) { noAnswers++; System.out.println("no answers for game " + g.gameId); continue; }
                String upload = f.getParent() != null && f.getParent().getParent() != null ? f.getParent().getParent().getFileName().toString() : "";
                List<List<String[]>> rec = recorded(g);
                int n = g.turns.size(), valid = validatedTurns(CgValidate.validate(g), n);
                int nT = Math.min(rec.get(0).size(), rec.get(1).size());
                int[][] hud = hudHp(g);
                if (regen != null) {
                    Logging bot = new Logging(BotFactory.create(regen));
                    Follow.follow(g.seed, seat, rec, bot, valid, TURN_MS);
                    if (bot.answers.size() != ans.size()) regenCountMismatch++;
                    for (int t = 0; t < bot.answers.size(); t++) {
                        Answer a = ans.get(t);
                        String[] x = bot.answers.get(t);
                        regenRows++;
                        if (a == null || !a.botQueen.equals(x[1]) || !a.botTrain.equals(x[2])) {
                            regenMismatch++;
                            if (examples.size() < 10) examples.add("regen differs: game " + g.gameId + " turn " + t + ": csv [" + (a == null ? "none" : a.botQueen + " | " + a.botTrain)
                                + "] regen [" + x[1] + " | " + x[2] + "]");
                        }
                    }
                }
                GameState s = MapGen.generate(g.seed, 4);
                Rules rules = new Rules();
                for (int t = 0; t < nT && !s.over; t++) {
                    Answer a = ans.get(t);
                    if (a != null && !a.same) {
                        decisions++;
                        if (a.seat != seat) throw new IllegalStateException("seat " + a.seat + " vs " + seat + " in game " + g.gameId);
                        String[] mine = rec.get(seat).get(t);
                        if (!a.recQueen.equals(mine[0]) || !a.recTrain.equals(mine[1])) {
                            lineMismatch++;
                            if (examples.size() < 10) examples.add("recorded line differs: game " + g.gameId + " turn " + t);
                        }
                        Command v16 = Command.parse(a.botQueen, a.botTrain, s.nSites);
                        if (v16.kill) throw new IllegalStateException("v16's answer does not parse: " + a.botQueen + " | " + a.botTrain);
                        Outcome r1 = play(s, seat, rec, t, 1, null), c1 = play(s, seat, rec, t, 1, v16);
                        Outcome r3 = play(s, seat, rec, t, 3, null), c3 = play(s, seat, rec, t, 3, v16);
                        String[] names = {"r1", "c1", "r3", "c3"};
                        Outcome[] plays = {r1, c1, r3, c3};
                        for (int k = 0; k < 4; k++)
                            for (String gp : plays[k].gaps) {
                                gaps++;
                                gapLines.add("split gap: game " + g.gameId + " turn " + t + " play " + names[k] + ", " + gp);
                            }
                        if (t + Math.max(r3.turns, c3.turns) > valid) beyondValid++;
                        int hud1 = hud[seat][t], hud3 = r3.turns > 0 ? hud[seat][t + r3.turns - 1] : -1;
                        if (r1.hp == hud1) hud1Eq++; else { hud1Ne++; if (examples.size() < 10) examples.add("hud1 differs: game " + g.gameId + " turn " + t + ": " + r1.hp + " vs " + hud1); }
                        if (r3.hp == hud3) hud3Eq++; else { hud3Ne++; if (examples.size() < 10) examples.add("hud3 differs: game " + g.gameId + " turn " + t + ": " + r3.hp + " vs " + hud3); }
                        StringBuilder row = new StringBuilder();
                        row.append(g.gameId).append(',').append(upload).append(',').append(seat).append(',').append(t).append(',').append(n).append(',').append(valid)
                            .append(',').append(a.touched).append(',').append(a.recQueen).append(',').append(a.recTrain).append(',').append(a.botQueen).append(',').append(a.botTrain)
                            .append(',').append(s.hp[seat]).append(',').append(fmt3(nearK(s, seat))).append(',').append(k250(s, seat)).append(',').append(towersCov(s, seat))
                            .append(',').append(hud1).append(',').append(hud3);
                        for (Outcome o : new Outcome[]{r1, c1, r3, c3})
                            row.append(',').append(o.turns).append(',').append(o.kd).append(',').append(o.td).append(',').append(o.loss).append(',').append(o.hp)
                                .append(',').append(fmt3(o.nearK)).append(',').append(o.k250).append(',').append(o.cov).append(',').append(fmt0(o.qx)).append(',').append(fmt0(o.qy))
                                .append(',').append(o.over ? 1 : 0);
                        w.println(row);
                        if (every > 0 && (decisions - 1) % every == 0) {
                            rechecked++;
                            String[] cmp = secondPath(g, rec, seat, t, a, c1, c3);
                            boolean all = true;
                            StringBuilder cr = new StringBuilder().append(g.gameId).append(',').append(t);
                            for (int k = 0; k < CHECK_FIELDS.length; k++) {
                                String m = cmp[2 * k], p = cmp[2 * k + 1];
                                cr.append(',').append(m).append(',').append(p);
                                if (m.equals("NA") && p.equals("NA")) continue;
                                int[] c = recheckField.computeIfAbsent(CHECK_FIELDS[k], x -> new int[2]);
                                c[0]++;
                                if (m.equals(p)) c[1]++;
                                else {
                                    all = false;
                                    if (examples.size() < 10) examples.add("second path differs: game " + g.gameId + " turn " + t + " " + CHECK_FIELDS[k] + ": " + m + " vs " + p);
                                }
                            }
                            if (all) recheckAllEq++;
                            cw.println(cr);
                        }
                    }
                    String[] l0 = rec.get(0).get(t), l1 = rec.get(1).get(t);
                    rules.resolve(s, Command.parse(l0[0], l0[1], s.nSites), Command.parse(l1[0], l1[1], s.nSites));
                }
                if (games % 30 == 0) System.err.printf(Locale.ROOT, "%d games, %d decisions, %.0f s%n", games, decisions, (System.nanoTime() - t0) / 1e9);
            }
        }
        System.out.println("games " + games + " (without answers " + noAnswers + "), decisions " + decisions + " of " + expected + " expected");
        System.out.println("recorded lines at the decision against answers-v16.csv's recQueen/recTrain: differ on " + lineMismatch);
        System.out.println("plays reaching past the validated turns: " + beyondValid);
        System.out.println("turns of the plays whose whole loss differs from ArenaProbe's kd + td: " + gaps);
        for (String gl : gapLines) System.out.println("  " + gl);
        System.out.println("hud check: r1's end HP equals the replay HUD after turn t on " + hud1Eq + ", differs on " + hud1Ne
            + "; r3's end HP equals the HUD after its last turn on " + hud3Eq + ", differs on " + hud3Ne);
        if (every > 0) {
            System.out.println("second path (ArenaProbe.game on the modified record, every " + every + ". decision): " + rechecked + " decisions, all fields equal on " + recheckAllEq);
            for (Map.Entry<String, int[]> e : recheckField.entrySet())
                System.out.println("  " + e.getKey() + ": compared " + e.getValue()[0] + ", equal " + e.getValue()[1]);
        }
        if (regen != null)
            System.out.println("regen check (" + regen + " through Follow): answers compared " + regenRows + ", differ " + regenMismatch + "; games whose answer count differs " + regenCountMismatch);
        for (String e : examples) System.out.println("  " + e);
        System.out.printf(Locale.ROOT, "-> %s, %s (%.0f s)%n", out, checkOut, (System.nanoTime() - t0) / 1e9);
    }

    static final String[] CHECK_FIELDS = {"c1kd", "c1td", "c1loss", "c1hp", "c1endHp", "c1nearK", "c1k250", "c1cov", "c1q",
        "c3turns", "c3kd", "c3td", "c3hp", "c3endHp", "c3nearK", "c3k250", "c3cov", "c3q"};

    /**
     * The second path: ArenaProbe.game on the record with our lines of turn t replaced by v16's answer and cut after turn t+3.
     * Returns mine / ArenaProbe's value for each of CHECK_FIELDS ("NA" where ArenaProbe has no row: the game over or the record
     * ended). c1hp / c3hp are ArenaProbe's hpAfter of the play's last turn; c1endHp / c3endHp its hp on the next row.
     */
    static String[] secondPath(CgReplay g, List<List<String[]>> rec, int seat, int t, Answer a, Outcome c1, Outcome c3) {
        int nT = Math.min(rec.get(0).size(), rec.get(1).size()), end = Math.min(nT, t + 4);
        List<String[]> lines = new ArrayList<>();
        for (int k = 0; k < end; k++) {
            String[] x = rec.get(0).get(k), y = rec.get(1).get(k);
            String[] row = {x[0], x[1], y[0], y[1]};
            if (k == t) { row[2 * seat] = a.botQueen; row[2 * seat + 1] = a.botTrain; }
            lines.add(row);
        }
        StringWriter sw = new StringWriter();
        try (PrintWriter turns = new PrintWriter(sw); PrintWriter ev = new PrintWriter(new StringWriter()); PrintWriter wv = new PrintWriter(new StringWriter())) {
            ArenaProbe.game(g.gameId, g.seed, lines, seat, turns, ev, wv);
        }
        Map<Integer, String[]> rows = new HashMap<>();
        for (String line : sw.toString().split("\n")) {
            line = line.trim();
            if (line.isEmpty()) continue;
            String[] c = line.split(",", -1);
            if (Integer.parseInt(c[P_SEAT]) != seat) continue;
            int tt = Integer.parseInt(c[P_T]);
            if (tt >= t) rows.put(tt, c);
        }
        List<String> r = new ArrayList<>();
        String[] p0 = rows.get(t), p1 = rows.get(t + 1);
        pair(r, Integer.toString(c1.kd), p0 == null ? "NA" : p0[P_KD]);
        pair(r, Integer.toString(c1.td), p0 == null ? "NA" : p0[P_TD]);
        pair(r, Integer.toString(c1.loss), p0 == null ? "NA" : Integer.toString(Integer.parseInt(p0[P_HP]) - Integer.parseInt(p0[P_HPA])));
        pair(r, Integer.toString(c1.hp), p0 == null ? "NA" : p0[P_HPA]);
        boolean e1 = p1 != null;
        pair(r, e1 ? Integer.toString(c1.hp) : "NA", e1 ? p1[P_HP] : "NA");
        pair(r, e1 ? fmt0(c1.nearK) : "NA", e1 ? p1[P_NEARK] : "NA");
        pair(r, e1 ? Integer.toString(c1.k250) : "NA", e1 ? p1[P_K250] : "NA");
        pair(r, e1 ? Integer.toString(c1.cov) : "NA", e1 ? p1[P_COV] : "NA");
        pair(r, e1 ? fmt0(c1.qx) + ":" + fmt0(c1.qy) : "NA", e1 ? p1[P_QX] + ":" + p1[P_QY] : "NA");
        int got = 0, kd = 0, td = 0;
        String last = null;
        for (int k = 0; k < 3; k++) {
            String[] p = rows.get(t + k);
            if (p == null) break;
            got++;
            kd += Integer.parseInt(p[P_KD]);
            td += Integer.parseInt(p[P_TD]);
            last = p[P_HPA];
        }
        pair(r, Integer.toString(c3.turns), Integer.toString(got));
        pair(r, Integer.toString(c3.kd), got > 0 ? Integer.toString(kd) : "NA");
        pair(r, Integer.toString(c3.td), got > 0 ? Integer.toString(td) : "NA");
        pair(r, Integer.toString(c3.hp), got > 0 ? last : "NA");
        String[] p3 = c3.turns == 3 ? rows.get(t + 3) : null;
        boolean e3 = p3 != null;
        pair(r, e3 ? Integer.toString(c3.hp) : "NA", e3 ? p3[P_HP] : "NA");
        pair(r, e3 ? fmt0(c3.nearK) : "NA", e3 ? p3[P_NEARK] : "NA");
        pair(r, e3 ? Integer.toString(c3.k250) : "NA", e3 ? p3[P_K250] : "NA");
        pair(r, e3 ? Integer.toString(c3.cov) : "NA", e3 ? p3[P_COV] : "NA");
        pair(r, e3 ? fmt0(c3.qx) + ":" + fmt0(c3.qy) : "NA", e3 ? p3[P_QX] + ":" + p3[P_QY] : "NA");
        return r.toArray(new String[0]);
    }

    static void pair(List<String> r, String mine, String probe) { r.add(mine); r.add(probe); }

    /**
     * One play from a copy of the state at the start of turn t: len turns (fewer when the game ends or the record does) with
     * both players' recorded lines, our lines of the first turn replaced by first when it is not null.
     */
    static Outcome play(GameState from, int seat, List<List<String[]>> rec, int t, int len, Command first) {
        GameState s = from.copy();
        Outcome o = new Outcome();
        int hp0 = s.hp[seat], nT = Math.min(rec.get(0).size(), rec.get(1).size());
        for (int k = 0; k < len && !s.over && t + k < nT; k++) {
            String[] a = rec.get(0).get(t + k), b = rec.get(1).get(t + k);
            Command[] c = {Command.parse(a[0], a[1], s.nSites), Command.parse(b[0], b[1], s.nSites)};
            if (k == 0 && first != null) c[seat] = first;
            int[] sp = split(s, c[0], c[1], seat);
            double tx = lastToX, ty = lastToY;
            o.kd += sp[0];
            o.td += sp[1];
            GameState pre = s.copy();
            new Rules().resolve(s, c[0], c[1]);
            if (sp[0] + sp[1] != pre.hp[seat] - s.hp[seat]) o.gaps.add(gap(pre, s, seat, k, sp, tx, ty));
            o.turns++;
        }
        o.loss = hp0 - s.hp[seat];
        o.hp = s.hp[seat];
        o.over = s.over;
        o.qx = s.qx[seat];
        o.qy = s.qy[seat];
        o.nearK = nearK(s, seat);
        o.k250 = k250(s, seat);
        o.cov = towersCov(s, seat);
        return o;
    }

    /** Her position at the end of the last split's knights-removed copy (the probe is single-threaded). */
    static double lastToX, lastToY;

    /** ArenaProbe's split of one turn's loss by source: {to knights, to towers}, from s (not changed). */
    static int[] split(GameState s, Command c0, Command c1, int me) {
        int foe = 1 - me;
        GameState knightsOnly = s.copy(), towersOnly = s.copy();
        for (int i = 0; i < s.nSites; i++)
            if (knightsOnly.stType[i] == Const.TOWER && knightsOnly.stOwner[i] == foe) knightsOnly.towerRange[i] = 0;
        for (int i = 0; i < towersOnly.nCreeps; i++)
            if (towersOnly.cOwner[i] == foe && towersOnly.cType[i] == Const.KNIGHT) towersOnly.cHp[i] = 0;
        towersOnly.removeDeadCreeps();
        new Rules().resolve(knightsOnly, c0, c1);
        new Rules().resolve(towersOnly, c0, c1);
        lastToX = towersOnly.qx[me];
        lastToY = towersOnly.qy[me];
        return new int[]{s.hp[me] - knightsOnly.hp[me], s.hp[me] - towersOnly.hp[me]};
    }

    /**
     * A turn whose whole loss differs from kd + td: her position after the turn and in the knights-removed copy (td's), and the
     * enemy towers whose range (the one they shoot with on the turn: the start state's) holds one of the two positions and not
     * the other (positions as the state keeps them, rounded at the turn's end).
     */
    static String gap(GameState pre, GameState post, int me, int k, int[] sp, double tx, double ty) {
        StringBuilder b = new StringBuilder(String.format(Locale.ROOT, "turn t+%d: loss %d, kd %d, td %d; her position after the turn %.0f,%.0f, "
            + "with the enemy knights removed %.0f,%.0f", k, pre.hp[me] - post.hp[me], sp[0], sp[1], post.qx[me], post.qy[me], tx, ty));
        int found = 0;
        for (int i = 0; i < pre.nSites; i++) {
            if (pre.stType[i] != Const.TOWER || pre.stOwner[i] != 1 - me) continue;
            double dFull = Physics.distSq(pre.sx[i], pre.sy[i], post.qx[me], post.qy[me]), dTo = Physics.distSq(pre.sx[i], pre.sy[i], tx, ty);
            if (Physics.lessInt(dFull, pre.towerRange[i]) == Physics.lessInt(dTo, pre.towerRange[i])) continue;
            found++;
            b.append(String.format(Locale.ROOT, "; enemy tower %d of range %d: %.2f away after the turn, %.2f with the knights removed", i, pre.towerRange[i],
                Math.sqrt(dFull), Math.sqrt(dTo)));
        }
        if (found == 0) b.append("; no enemy tower's range boundary lies between the two positions");
        return b.toString();
    }

    /** As ArenaProbe.turnRow: the distance to the nearest enemy knight, -1 when there is none. */
    static double nearK(GameState s, int me) {
        double near = -1;
        for (int i = 0; i < s.nCreeps; i++) {
            if (s.cOwner[i] == me || s.cType[i] != Const.KNIGHT) continue;
            double d = Math.sqrt(Physics.distSq(s.cx[i], s.cy[i], s.qx[me], s.qy[me]));
            if (near < 0 || d < near) near = d;
        }
        return near;
    }

    /** As ArenaProbe.turnRow: the enemy knights within 250. */
    static int k250(GameState s, int me) {
        int n = 0;
        for (int i = 0; i < s.nCreeps; i++)
            if (s.cOwner[i] != me && s.cType[i] == Const.KNIGHT && Math.sqrt(Physics.distSq(s.cx[i], s.cy[i], s.qx[me], s.qy[me])) < 250) n++;
        return n;
    }

    /** As ArenaProbe.turnRow: the own towers whose range covers her. */
    static int towersCov(GameState s, int me) {
        int n = 0;
        for (int i = 0; i < s.nSites; i++)
            if (s.stType[i] == Const.TOWER && s.stOwner[i] == me
                && Physics.distSq(s.sx[i], s.sy[i], s.qx[me], s.qy[me]) < (double) s.towerRange[i] * s.towerRange[i]) n++;
        return n;
    }

    /**
     * The queen HP the replay's HUD shows after each turn, [player][turn] (-1 unread), read as CgValidate.validate reads it:
     * the text entities at the fixed screen positions of the init frame, updated by each turn's view when it carries them.
     */
    static int[][] hudHp(CgReplay g) {
        int[] hpId = {-1, -1};
        for (String e : g.init.entities) {
            if (!e.startsWith("U ")) continue;
            int id = Integer.parseInt(e.split(" ")[1]);
            String props = CgReplay.entityProps(g.init, id);
            String x = CgReplay.xOf(props), y = CgReplay.yOf(props);
            if (x == null || y == null) continue;
            if (y.equals("1053") && x.equals("553")) hpId[0] = id;
            if (y.equals("1053") && x.equals("1771")) hpId[1] = id;
        }
        int n = g.turns.size();
        int[][] out = new int[2][n];
        String[] hud = new String[2];
        for (int p = 0; p < 2; p++) hud[p] = CgReplay.textOf(CgReplay.entityProps(g.init, hpId[p]));
        for (int t = 0; t < n; t++)
            for (int p = 0; p < 2; p++) {
                String hv = CgReplay.textOf(CgReplay.entityProps(g.turns.get(t).view, hpId[p]));
                if (hv != null) hud[p] = hv;
                int v = -1;
                try { if (hud[p] != null) v = Integer.parseInt(hud[p].trim()); } catch (NumberFormatException ignored) { }
                out[p][t] = v;
            }
        return out;
    }

    static Map<Long, TreeMap<Integer, Answer>> readAnswers(Path csv) throws java.io.IOException {
        Map<Long, TreeMap<Integer, Answer>> out = new HashMap<>();
        try (BufferedReader r = Files.newBufferedReader(csv, StandardCharsets.UTF_8)) {
            String header = r.readLine();
            if (!ANSWERS_HEADER.equals(header)) throw new IllegalStateException("answers header: " + header);
            for (String line; (line = r.readLine()) != null; ) {
                if (line.isEmpty()) continue;
                String[] c = line.split(",", -1);
                if (c.length != 10) throw new IllegalStateException("answers row: " + line);
                Answer a = new Answer();
                a.seat = Integer.parseInt(c[1]);
                a.t = Integer.parseInt(c[2]);
                a.touched = Integer.parseInt(c[3]);
                a.recQueen = c[4];
                a.botQueen = c[5];
                a.recTrain = c[6];
                a.botTrain = c[7];
                a.same = c[8].equals("1");
                if (out.computeIfAbsent(Long.parseLong(c[0]), k -> new TreeMap<>()).put(a.t, a) != null) throw new IllegalStateException("duplicate row: " + line);
            }
        }
        return out;
    }

    static String fmt0(double v) { return String.format(Locale.ROOT, "%.0f", v); }

    static String fmt3(double v) { return String.format(Locale.ROOT, "%.3f", v); }

    /** As CgAttribute.validatedTurns. */
    static int validatedTurns(CgValidate.Result v, int n) {
        if (v.error != null) return 0;
        return v.mismatches.isEmpty() ? n : Math.min(v.firstBadTurn, n);
    }

    /** As CgAttribute.recorded. */
    static List<List<String[]>> recorded(CgReplay g) {
        List<List<String[]>> rec = List.of(new ArrayList<>(), new ArrayList<>());
        for (CgReplay.Turn t : g.turns)
            for (int p = 0; p < 2; p++) rec.get(p).add(lines(t.stdout[p]));
        return rec;
    }

    /** As CgAttribute.lines: "A\nB\n" -> {A, B}; "A\n" has no second line. */
    static String[] lines(String stdout) {
        if (stdout == null) return new String[]{null, null};
        String[] ls = stdout.split("\n", -1);
        return new String[]{ls[0], ls.length > 2 || ls.length == 2 && !ls[1].isEmpty() ? ls[1] : null};
    }
}
