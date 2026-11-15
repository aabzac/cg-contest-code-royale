import cr.bot.BotFactory;
import cr.core.Command;
import cr.referee.Counter;
import cr.referee.Referee;

import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

/**
 * Study probe (2026-11-14, docs/data/study-2026-11-14-v17-kiting, second round): the replay proxy's error where the true
 * answer is known. Not part of the build; compiled against build/classes/java/main.
 * <p>
 * For every local opponent X (default v16, rival1, rival, field), every map seed = seedBase + stride * k (k &lt; maps) and
 * every seat s of ours (0, 1), the REAL local games of v17, v16 and v15 against X with ours at seat s are played
 * ({@code cr.referee.Referee.play(seed, a, b, true, 10000)}, a and b ordered by seat, as ArenaProbe.local plays them but with
 * a turn limit of 10 s, so v17's rollout never takes its 15 ms fallback). Each real game becomes a script: the referee's
 * record "seat queen line | train line" split into the two players' lines per turn (CounterTest.recorded). On each script
 * {@code cr.referee.Counter.run(seed, s, script, bot, 250)} is run with
 * <ul>
 *   <li>the game's own bot (identity: no line may differ and the opponent may never diverge; its measures are the real
 *       game's), and</li>
 *   <li>the counterfactual bots: v17 and v16 on the v15 games (the third-party prediction), v16 on the v17 games and v17
 *       on the v16 games (the half-real steps).</li>
 * </ul>
 * Every run gets fresh {@code BotFactory.create(...)} instances (bots keep state between turns). Maps run in parallel
 * (one task per opponent and map, both seats inside); every run is independent and deterministic.
 * <p>
 * Output: one csv row per (opp, seed, seat, script, bot). Columns: opp, seed, seat (ours), gid = seed * 10 + seat (the game
 * id of ArenaProbe.local), script (the version whose real game the script is), bot, identity (1 if bot = script); the real
 * game: realTurns, realWinner (0 ours, 1 the opponent's, -1 a draw), realScore and realOppScore (the referee's scores),
 * realHash (the first 16 hex of the sha256 of our queen's commands in ArenaProbe's turns.csv form "cmd,site,what" joined
 * by ';', for the comparison with the earlier local traces), realMaxMs (our bot's longest turn after turn 0, ms), realSlow
 * (turns over the limit, both seats), realError (the referee's error strings, if any); then Counter.Result as cgCounter
 * writes it (cr.tools.CgCounter.HEADER from "turns" on): turns, end, lineDiffs, firstLineDiff, diverge, divergeWhat,
 * oppQueenMoved, kd/td/c/dealt/kdClean/cc by phase (starts 0, 25, 50, 75, 100, 150, 200), hp25..hp200, firstContact,
 * towersAtContact, firstRelease, releaseDist, hpEnd, oppHpEnd, winner.
 * <p>
 * Usage (from the repository root; GSON is the gson jar of the Gradle cache, see probe.sh):
 * <pre>
 *   javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/localproxy-classes docs/data/study-2026-11-14-v17-kiting/LocalProxyProbe.java
 *   MSYS_NO_PATHCONV=1 java -cp "build/localproxy-classes;build/classes/java/main;build/resources/main;$GSON" LocalProxyProbe \
 *       replays/study/gold-v17-2026-11-14/local-proxy.csv 200 1 397 8 [v16,rival1,rival,field] [v17,v16,v15]
 * </pre>
 * The runs of 2026-11-15 (about 3 min and 1 min, 8 threads): the main one with the defaults (local-proxy.csv), and the
 * third party v11, the version before the first-wave defence: {@code ... local-proxy-v11.csv 200 1 397 8 v16,rival1,rival,field v11}.
 */
public final class LocalProxyProbe {
    /**
     * The script versions (whose real games are played; default v17, v16, v15, the optional last argument replaces them)
     * and, for each, the bots run on its scripts, its own bot first: v16 on v17's, v17 on v16's, v17 and v16 on any other's.
     */
    static String[] SCRIPTS = {"v17", "v16", "v15"};
    static String[][] BOTS;
    static final long TURN_MS = 10000;

    static String[] botsFor(String script) {
        if (script.equals("v17")) return new String[]{"v17", "v16"};
        if (script.equals("v16")) return new String[]{"v16", "v17"};
        return new String[]{script, "v17", "v16"};
    }
    static final int MAX_TURNS = 250;

    static final String HEADER = "opp,seed,seat,gid,script,bot,identity,realTurns,realWinner,realScore,realOppScore,realHash,realMaxMs,realSlow,realError,"
        + "turns,end,lineDiffs,firstLineDiff,diverge,divergeWhat,oppQueenMoved,"
        + cols("kd") + "," + cols("td") + "," + cols("c") + "," + cols("dealt") + "," + cols("kdClean") + "," + cols("cc") + ","
        + "hp25,hp50,hp75,hp100,hp150,hp200,firstContact,towersAtContact,firstRelease,releaseDist,hpEnd,oppHpEnd,winner";

    static String cols(String prefix) {
        StringBuilder b = new StringBuilder();
        for (int k = 0; k < Counter.PHASES.length - 1; k++) b.append(k == 0 ? "" : ",").append(prefix).append(Counter.PHASES[k]);
        return b.toString();
    }

    public static void main(String[] args) throws Exception {
        if (args.length < 5) {
            System.err.println("usage: LocalProxyProbe <out.csv> <maps> <seedBase> <stride> <threads> [opp,opp,...] [script,script,...]");
            System.exit(2);
        }
        Path out = Paths.get(args[0]);
        int maps = Integer.parseInt(args[1]);
        long base = Long.parseLong(args[2]), stride = Long.parseLong(args[3]);
        int threads = Integer.parseInt(args[4]);
        String[] opps = args.length > 5 ? args[5].split(",") : new String[]{"v16", "rival1", "rival", "field"};
        if (args.length > 6) SCRIPTS = args[6].split(",");
        BOTS = new String[SCRIPTS.length][];
        for (int v = 0; v < SCRIPTS.length; v++) BOTS[v] = botsFor(SCRIPTS[v]);
        // Every spec once in this thread: an unknown spec fails before the pool starts.
        for (String s : SCRIPTS) System.out.println("bot " + BotFactory.describe(s));
        for (String o : opps) System.out.println("opponent " + BotFactory.describe(o));
        System.out.printf(Locale.ROOT, "maps %d, seeds %d + %d k, opponents %s, threads %d, turn limit %d ms -> %s%n",
            maps, base, stride, String.join(",", opps), threads, TURN_MS, out);
        long t0 = System.nanoTime();
        ExecutorService pool = Executors.newFixedThreadPool(Math.max(1, threads));
        List<Future<List<String>>> jobs = new ArrayList<>();
        for (String opp : opps)
            for (int m = 0; m < maps; m++) {
                final long seed = base + m * stride;
                jobs.add(pool.submit(() -> map(opp, seed)));
            }
        pool.shutdown();
        if (out.getParent() != null) Files.createDirectories(out.getParent());
        int done = 0, failed = 0, rows = 0;
        try (PrintWriter w = new PrintWriter(Files.newBufferedWriter(out, StandardCharsets.UTF_8))) {
            w.println(HEADER);
            for (Future<List<String>> j : jobs) {
                try {
                    List<String> r = j.get();
                    r.forEach(w::println);
                    rows += r.size();
                } catch (Exception e) {
                    failed++;
                    System.out.println("ERROR " + e.getCause());
                    if (e.getCause() != null) e.getCause().printStackTrace(System.out);
                }
                if (++done % 50 == 0) System.out.printf(Locale.ROOT, "%d of %d map tasks (%.0f s)%n", done, jobs.size(), (System.nanoTime() - t0) / 1e9);
            }
        }
        System.out.printf(Locale.ROOT, "local proxy: tasks %d, failed %d, rows %d -> %s (%.0f s)%n", jobs.size(), failed, rows, out, (System.nanoTime() - t0) / 1e9);
        System.exit(failed > 0 ? 1 : 0);
    }

    /** One opponent and map: both seats, the three versions' real games and the Counter runs on each. */
    static List<String> map(String opp, long seed) {
        List<String> rows = new ArrayList<>();
        for (int seat = 0; seat < 2; seat++)
            for (int v = 0; v < SCRIPTS.length; v++) {
                String ver = SCRIPTS[v];
                Referee.Result r = seat == 0
                    ? Referee.play(seed, BotFactory.create(ver), BotFactory.create(opp), true, TURN_MS)
                    : Referee.play(seed, BotFactory.create(opp), BotFactory.create(ver), true, TURN_MS);
                List<List<String[]>> rec = recorded(r);
                int winner = r.winner < 0 ? -1 : r.winner == seat ? 0 : 1;
                String err = (r.error[seat] == null ? "" : "ours " + r.error[seat]) + (r.error[1 - seat] == null ? "" : " theirs " + r.error[1 - seat]);
                String real = String.format(Locale.ROOT, "%d,%d,%d,%d,%s,%.1f,%d,%s", r.turns, winner, r.score[seat], r.score[1 - seat],
                    hash(r, seat), r.maxNanos[seat] / 1e6, r.slow[0] + r.slow[1], clean(err));
                for (String bot : BOTS[v]) {
                    Counter.Result c = Counter.run(seed, seat, rec, BotFactory.create(bot), MAX_TURNS);
                    StringBuilder b = new StringBuilder();
                    b.append(opp).append(',').append(seed).append(',').append(seat).append(',').append(seed * 10 + seat).append(',').append(ver).append(',')
                        .append(bot).append(',').append(bot.equals(ver) ? 1 : 0).append(',').append(real).append(',')
                        .append(c.turns).append(',').append(c.end).append(',').append(c.lineDiffs).append(',').append(c.firstLineDiff).append(',')
                        .append(c.diverge).append(',').append(c.divergeWhat == null ? "" : clean(c.divergeWhat)).append(',').append(c.oppQueenMoved);
                    for (int[] a : new int[][]{c.kd, c.td, c.contact, c.dealt, c.kdClean, c.covered}) for (int x : a) b.append(',').append(x);
                    for (int x : c.hpAt) b.append(',').append(x);
                    b.append(',').append(c.firstContact).append(',').append(c.towersAtContact).append(',').append(c.firstRelease).append(',').append(c.releaseDist)
                        .append(',').append(c.hpEnd[0]).append(',').append(c.hpEnd[1]).append(',').append(c.winner);
                    rows.add(b.toString());
                }
            }
        return rows;
    }

    static String clean(String s) { return s.replaceAll("[,\\r\\n]", ";"); }

    /** Recorded lines per player from a local game's replay ("p l0 | l1" per player and turn), as CounterTest.recorded. */
    static List<List<String[]>> recorded(Referee.Result r) {
        List<List<String[]>> rec = List.of(new ArrayList<>(), new ArrayList<>());
        for (String line : r.replay) {
            String rest = line.substring(2);
            rec.get(line.charAt(0) - '0').add(rest.equals("<none>") ? new String[]{null, null} : rest.split(" \\| ", 2));
        }
        return rec;
    }

    /** Our queen's commands in ArenaProbe's turns.csv form (cmd B/M/W, site or -1, structure or x:y or empty), hashed. */
    static String hash(Referee.Result r, int seat) {
        int nSites = r.sites.size();
        StringBuilder b = new StringBuilder();
        int t = 0;
        for (String line : r.replay) {
            if (line.charAt(0) - '0' != seat) continue;
            String rest = line.substring(2);
            String token;
            if (rest.equals("<none>")) token = "none";
            else {
                String[] l = rest.split(" \\| ", 2);
                Command c = Command.parse(l[0], l[1], nSites);
                String cmd = c.queen == Command.BUILD ? "B" : c.queen == Command.MOVE ? "M" : "W";
                int site = c.queen == Command.BUILD ? c.site : -1;
                String what = c.queen == Command.BUILD ? c.structure : c.queen == Command.MOVE ? c.x + ":" + c.y : "";
                token = cmd + "," + site + "," + what;
            }
            if (t++ > 0) b.append(';');
            b.append(token);
        }
        try {
            byte[] d = MessageDigest.getInstance("SHA-256").digest(b.toString().getBytes(StandardCharsets.UTF_8));
            StringBuilder h = new StringBuilder();
            for (int i = 0; i < 8; i++) h.append(String.format("%02x", d[i] & 0xff));
            return h.toString();
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }
}
