package cr.tools;

import cr.bot.BotFactory;
import cr.referee.Counter;

import java.io.PrintStream;
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/**
 * The arena replay proxy over recorded CG games (docs/data/study-2026-11-14-replay-proxy/): every bot plays our seat of
 * every game against the opponent's recorded lines ({@link Counter}), on the turns CgValidate matched. Games the referee
 * ended by removing a player are left out (printed as skipped). One csv row per game and bot.
 * Usage: CgCounter &lt;out.csv&gt; &lt;bot,bot,...&gt; (a spec with several parameters joins them with ';': current?K=v;K2=v) &lt;agentId|pseudo&gt; &lt;threads&gt; &lt;replay files or directories...&gt;
 * The corpus label of a game (version, league, upload) is read from a path of the form arena/&lt;v&gt;/&lt;league&gt;/upload-NN.
 */
public final class CgCounter {
    private static final Pattern CORPUS = Pattern.compile("arena[/\\\\](v\\d+)[/\\\\](\\w+)[/\\\\]upload-(\\d+)");

    static final String HEADER = "gid,version,league,upload,seat,opp,seed,validated,recordTurns,bot,turns,end,lineDiffs,firstLineDiff,"
        + "diverge,divergeWhat,oppQueenMoved,kd0,kd25,kd50,kd75,kd100,kd150,kd200,td0,td25,td50,td75,td100,td150,td200,"
        + "c0,c25,c50,c75,c100,c150,c200,dealt0,dealt25,dealt50,dealt75,dealt100,dealt150,dealt200,kdClean0,kdClean25,kdClean50,kdClean75,kdClean100,"
        + "kdClean150,kdClean200,cc0,cc25,cc50,cc75,cc100,cc150,cc200,hp25,hp50,hp75,hp100,hp150,hp200,firstContact,towersAtContact,firstRelease,releaseDist,hpEnd,oppHpEnd,winner";

    public static void main(String[] args) throws Exception {
        if (args.length < 5) {
            System.err.println("usage: CgCounter <out.csv> <bot,bot,...> <agentId|pseudo> <threads> <replay files or directories...>");
            System.exit(2);
        }
        List<Path> roots = new ArrayList<>();
        for (int i = 4; i < args.length; i++) if (!args[i].isBlank()) roots.add(Paths.get(args[i]));
        System.exit(run(Paths.get(args[0]), List.of(args[1].split(",")), args[2], Integer.parseInt(args[3]), roots, System.out));
    }

    static int run(Path out, List<String> bots, String who, int threads, List<Path> roots, PrintStream log) throws Exception {
        for (String b : bots) BotFactory.create(b.replace(';', ',')).name();
        List<Path> files = new ArrayList<>();
        for (Path root : roots)
            try (Stream<Path> st = Files.isDirectory(root) ? Files.walk(root) : Stream.of(root)) {
                files.addAll(st.filter(p -> p.getFileName().toString().matches("\\d+\\.json")).sorted().collect(Collectors.toList()));
            }
        long t0 = System.nanoTime();
        ExecutorService pool = Executors.newFixedThreadPool(Math.max(1, threads));
        List<Future<List<String>>> jobs = new ArrayList<>();
        for (Path f : files) jobs.add(pool.submit(() -> game(f, bots, who)));
        pool.shutdown();
        int done = 0, skipped = 0, failed = 0;
        if (out.getParent() != null) Files.createDirectories(out.getParent());
        try (PrintWriter w = new PrintWriter(Files.newBufferedWriter(out, StandardCharsets.UTF_8))) {
            w.println(HEADER);
            for (int k = 0; k < jobs.size(); k++) {
                List<String> rows;
                try {
                    rows = jobs.get(k).get();
                } catch (Exception e) {
                    failed++;
                    log.println("ERROR " + files.get(k) + ": " + e.getCause());
                    continue;
                }
                if (rows.size() == 1 && rows.get(0).startsWith("skip")) { skipped++; log.println(rows.get(0) + " " + files.get(k).getFileName()); continue; }
                rows.forEach(w::println);
                done++;
            }
        }
        log.printf(Locale.ROOT, "cgCounter: files=%d games=%d skipped=%d error=%d bots=%s -> %s (%.0f s)%n", files.size(), done, skipped, failed,
            bots, out, (System.nanoTime() - t0) / 1e9);
        return failed > 0 || done == 0 ? 1 : 0;
    }

    static List<String> game(Path f, List<String> bots, String who) throws Exception {
        CgReplay g = CgReplay.load(f);
        int seat = CgAttribute.seatOf(g, who);
        if (seat < 0) return List.of("skip: " + who + " did not play");
        if (Math.min(g.scores[0], g.scores[1]) < 0) return List.of("skip: the referee removed a player");
        int n = g.turns.size(), valid = CgAttribute.validatedTurns(CgValidate.validate(g), n);
        if (valid == 0) return List.of("skip: no validated turn");
        List<List<String[]>> rec = CgAttribute.recorded(g);
        Matcher m = CORPUS.matcher(f.toString());
        String version = m.find() ? m.group(1) : "", league = version.isEmpty() ? "" : m.group(2), upload = version.isEmpty() ? "" : m.group(3);
        List<String> rows = new ArrayList<>();
        for (String spec : bots) {
            Counter.Result r = Counter.run(g.seed, seat, rec, BotFactory.create(spec.replace(';', ',')), valid);
            StringBuilder b = new StringBuilder();
            b.append(g.gameId).append(',').append(version).append(',').append(league).append(',').append(upload).append(',').append(seat).append(',')
                .append(g.pseudo[1 - seat] == null ? "agent" + g.agentId[1 - seat] : g.pseudo[1 - seat].replace(',', '_')).append(',').append(g.seed).append(',').append(valid).append(',').append(n).append(',')
                .append(spec.replace(',', ';')).append(',').append(r.turns).append(',').append(r.end).append(',').append(r.lineDiffs).append(',')
                .append(r.firstLineDiff).append(',').append(r.diverge).append(',')
                .append(r.divergeWhat == null ? "" : r.divergeWhat.replaceAll("[,\\n]", ";")).append(',').append(r.oppQueenMoved);
            for (int[] a : new int[][]{r.kd, r.td, r.contact, r.dealt, r.kdClean, r.covered}) for (int v : a) b.append(',').append(v);
            for (int v : r.hpAt) b.append(',').append(v);
            b.append(',').append(r.firstContact).append(',').append(r.towersAtContact).append(',').append(r.firstRelease).append(',').append(r.releaseDist)
                .append(',').append(r.hpEnd[0]).append(',').append(r.hpEnd[1]).append(',').append(r.winner);
            rows.add(b.toString());
        }
        return rows;
    }
}
