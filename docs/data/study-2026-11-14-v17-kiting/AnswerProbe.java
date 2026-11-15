import cr.bot.Bot;
import cr.bot.BotFactory;
import cr.core.Command;
import cr.core.GameState;
import cr.referee.Follow;
import cr.tools.CgReplay;
import cr.tools.CgValidate;

import java.io.IOException;
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.stream.Stream;

/**
 * Study probe (2026-11-14, docs/data/study-2026-11-14-v17-kiting): a bot's answers on every turn of recorded CG games, where
 * cgAttribute reports only the count of differing turns and the first. Not part of the build; compiled against
 * build/classes/java/main like ArenaProbe.
 * <p>
 * Each recorded game of the named agents is followed exactly as {@code cgAttribute} follows it (cr.tools.CgAttribute.run):
 * the seat by agent id, the recorded lines split as CgAttribute.lines splits them, the turns compared limited to those
 * whose state CgValidate checked (all of them when the game matched; those before the first mismatching state otherwise;
 * none on an error), then {@link Follow#follow} with a reading deadline of 10 000 ms (CgAttribute.TURN_MS, so an in-process
 * bot never meets KITE_SIM's 15 ms fallback). The bot is a fresh BotFactory.create(spec) per game wrapped so that it logs its
 * two lines on every turn it is asked; the game goes on by the recorded commands of both players, so the bot's own memory
 * follows the recorded states, as in cgAttribute.
 * <p>
 * Output: one csv row per game and compared turn, columns gid, seat, t, touched (the touchedSite the bot was given),
 * recQueen, botQueen, recTrain, botTrain, same (1 when both lines equal the record, with Follow's excuse of the build marker:
 * on turn 0 an empty TRAIN of the bot against a recorded marker counts as equal), marker (1 on that excused turn).
 * Lines are written without commas (the protocol has none). On stdout one line per game in cgAttribute's format
 * (SAME/DIFF/PARTIAL gid seat vs opponent: compared, validated, diffs, the first difference) and a summary, so the counts
 * can be checked against cgAttribute's output line for line.
 * <p>
 * Usage (from the repository root, after ./gradlew compileJava; GSON is the gson jar of the Gradle cache):
 *   javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/answer-probe-classes docs/data/study-2026-11-14-v17-kiting/AnswerProbe.java
 *   java -cp "build/answer-probe-classes;build/classes/java/main;build/resources/main;$GSON" AnswerProbe &lt;spec&gt; &lt;agentId,agentId,...&gt; &lt;out.csv&gt; &lt;replay files or directories...&gt;
 * The study's run (R is the replays directory of the main checkout, ../../../replays from this worktree; MSYS_NO_PATHCONV=1
 * under Git Bash):
 *   AnswerProbe v16 6882833,6882862,6882887 replays/study/gold-v17-2026-11-14/answers-v16.csv $R/arena/v17/gold/upload-0{1,2,3}/games
 *   AnswerProbe v17 6882833,6882862,6882887 replays/study/gold-v17-2026-11-14/answers-v17.csv $R/arena/v17/gold/upload-0{1,2,3}/games
 * The answers do not depend on time (the deadline is 10 s), so this run needs no quiet machine; it was run after the local
 * games of probe.sh had finished, so as not to slow them.
 */
public final class AnswerProbe {
    static final long TURN_MS = 10_000;

    /** The wrapped bot: forwards to the inner one and keeps its two lines and the touched site of every turn. */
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
        if (args.length < 4) {
            System.err.println("usage: AnswerProbe <spec> <agentId,agentId,...> <out.csv> <replay files or directories...>");
            System.exit(2);
        }
        String spec = args[0];
        Set<Long> agents = new HashSet<>();
        for (String a : args[1].split(",")) agents.add(Long.parseLong(a.trim()));
        Path out = Paths.get(args[2]);
        if (out.getParent() != null) Files.createDirectories(out.getParent());
        List<Path> files = new ArrayList<>();
        for (int i = 3; i < args.length; i++) {
            Path p = Paths.get(args[i]);
            if (Files.isDirectory(p)) try (Stream<Path> s = Files.walk(p)) {
                s.filter(f -> f.getFileName().toString().matches("\\d+\\.json")).sorted().forEach(files::add);
            }
            else files.add(p);
        }
        BotFactory.create(spec).name();
        System.out.println("bot " + spec + ": " + BotFactory.describe(spec));
        int games = 0, same = 0, differ = 0, partial = 0, failed = 0;
        long turns = 0, diffTurns = 0, markerTurns = 0;
        try (PrintWriter w = new PrintWriter(Files.newBufferedWriter(out, StandardCharsets.UTF_8))) {
            w.println("gid,seat,t,touched,recQueen,botQueen,recTrain,botTrain,same,marker");
            for (Path f : files) {
                String id = f.getFileName().toString().replace(".json", "");
                try {
                    CgReplay g = CgReplay.load(f);
                    int seat = agents.contains(g.agentId[0]) ? 0 : agents.contains(g.agentId[1]) ? 1 : -1;
                    if (seat < 0) continue;
                    games++;
                    List<List<String[]>> rec = recorded(g);
                    int n = g.turns.size(), valid = validatedTurns(CgValidate.validate(g), n);
                    Logging bot = new Logging(BotFactory.create(spec));
                    Follow.Result r = Follow.follow(g.seed, seat, rec, bot, valid, TURN_MS);
                    String marker = r.marker;
                    int diffs = 0, first = -1;
                    String firstRec = null, firstBot = null;
                    for (int t = 0; t < bot.answers.size(); t++) {
                        String[] mine = rec.get(seat).get(t), a = bot.answers.get(t);
                        boolean excused = t == 0 && marker != null && "TRAIN".equals(a[2]);
                        boolean eq = a[1].equals(mine[0]) && (excused || a[2].equals(mine[1]));
                        if (!eq) {
                            if (diffs++ == 0) { first = t; firstRec = mine[0] + " | " + mine[1]; firstBot = a[1] + " | " + a[2]; }
                        }
                        if (excused && !a[2].equals(mine[1])) markerTurns++;
                        w.println(g.gameId + "," + seat + "," + t + "," + a[0] + "," + mine[0] + "," + a[1] + "," + mine[1] + "," + a[2] + ","
                            + (eq ? 1 : 0) + "," + (excused && !a[2].equals(mine[1]) ? 1 : 0));
                    }
                    if (diffs != r.diffs || first != r.firstDiff || bot.answers.size() != r.turns)
                        throw new IllegalStateException("the log disagrees with Follow: diffs " + diffs + "/" + r.diffs + ", first " + first + "/" + r.firstDiff
                            + ", turns " + bot.answers.size() + "/" + r.turns);
                    turns += r.turns;
                    diffTurns += diffs;
                    String v = r.diffs > 0 || r.stop == Follow.Stop.NO_ANSWER ? "DIFF" : n > 0 && r.turns == n && r.stop == Follow.Stop.NONE ? "SAME" : "PARTIAL";
                    if (v.equals("SAME")) same++;
                    else if (v.equals("DIFF")) differ++;
                    else partial++;
                    System.out.println(v + " " + id + " seat " + seat + " vs " + g.pseudo[1 - seat] + ": compared " + r.turns + " of " + n
                        + " turns (validated " + valid + "), diffs " + r.diffs
                        + (r.firstDiff >= 0 ? ", first at turn " + r.firstDiff + ": recorded [" + firstRec + "] bot [" + firstBot + "]" : "")
                        + (r.stopped != null ? "; stopped at " + r.stopped : "")
                        + (marker != null ? "; marker " + marker : ""));
                } catch (Exception e) {
                    failed++;
                    System.out.println("ERROR " + id + ": " + e);
                }
            }
        }
        System.out.printf("answers of %s: games=%d same=%d differ=%d partial=%d error=%d comparedTurns=%d differingTurns=%d excusedMarkerTurns=%d -> %s%n",
            spec, games, same, differ, partial, failed, turns, diffTurns, markerTurns, out);
    }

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
