package cr.referee;

import cr.bot.Bot;
import cr.bot.BotFactory;
import cr.core.Command;
import cr.core.Const;
import cr.core.GameState;
import cr.core.InputReader;
import cr.core.MapGen;
import cr.core.Physics;
import cr.core.Protocol;
import cr.core.Rules;
import cr.tools.CgReplay;
import cr.tools.CgValidate;

import java.io.IOException;
import java.io.PrintWriter;
import java.io.UncheckedIOException;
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
 * The state at the first contact, for reference.py (study 2026-11-14 v17 kiting, the second round): every recorded Gold game
 * is played again as the replay proxy plays it (cr.referee.Counter: the map from MapGen.generate(seed, 4), our seat's lines
 * from a live in-process bot, the opponent's recorded lines, Rules.resolve, the turns CgValidate matched, the games the
 * referee ended by removing a player left out), but only up to the first contact: the first turn on which an enemy knight
 * stands within 250 of our queen before the turn (Counter's firstContact, the same exact-coordinate test). The state then,
 * before that turn resolves, is recorded. The bots v16 and v17 are both run: v17's rollout acts only with an enemy knight
 * within KITE_RANGE = 250 of the queen as the bot sees her (rounded coordinates), so the two are expected to give the same
 * lines on every turn before the first contact and the same state at it; preLines (a hash of our lines on those turns) and
 * every feature are compared in reference.py.
 * <p>
 * Columns (one row per game and bot; -1 throughout the state columns when the script has no contact):
 * startHp our queen's HP at turn 0 (MapGen's first draw); preLines the hash of our two lines on every turn before the first
 * contact; firstContact, towersAtContact as Counter; firstRelease, releaseDist as Counter (our first barracks that starts
 * training, its distance to the enemy queen), here only when it falls before the first contact (-1 otherwise);
 * at the first contact, before the turn resolves: hp our queen's HP, gold, income (our mines' rates), mines, barracks (ours,
 * any type), ownCreeps, towerHpSum (our towers), covered (1 if an own tower's range holds her), nCover (own towers whose range
 * holds her), dTower (to the nearest own tower's centre, 2000 if none), dHome (to our own corner), kAlive (enemy knights),
 * k250 / k500 / k800 (enemy knights within that distance of her), kHp500 (their HP within 500), dKnight (the nearest enemy
 * knight), eBarracksK (enemy knight barracks), eTrainingK (of those, training), eBarracksAG (enemy archer and giant
 * barracks), eTowers, eIncome (enemy mines' rates), dQueens (between the queens); before the first contact: eKnightReleases
 * (enemy knight barracks that started training), eFirstKnightRelease (the turn of the first) and eFirstKnightDist (its
 * barracks' distance to our queen before that turn), eOtherReleases (enemy archer and giant barracks that started training).
 * <p>
 * Usage (from the repository root, after the main classes are compiled; see reference.py's docstring for the full run):
 *   javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/reference-classes docs/data/study-2026-11-14-v17-kiting/ReferenceProbe.java
 *   MSYS_NO_PATHCONV=1 java -cp "build/reference-classes;build/classes/java/main;build/resources/main;$GSON" cr.referee.ReferenceProbe
 *     &lt;out.csv&gt; &lt;who&gt; &lt;threads&gt; &lt;replay files or directories...&gt;
 * The class is in Counter's package for Referee.Feed; the four small helpers of CgAttribute (package-private) are copied.
 */
public final class ReferenceProbe {
    private static final Pattern CORPUS = Pattern.compile("arena[/\\\\](v\\d+)[/\\\\](\\w+)[/\\\\]upload-(\\d+)");
    private static final String[] BOTS = {"v16", "v17"};
    static final String HEADER = "gid,version,upload,seat,seed,validated,recordTurns,bot,startHp,preLines,firstContact,towersAtContact,firstRelease,releaseDist,"
        + "hp,gold,income,mines,barracks,ownCreeps,towerHpSum,covered,nCover,dTower,dHome,kAlive,k250,k500,k800,kHp500,dKnight,"
        + "eBarracksK,eTrainingK,eBarracksAG,eTowers,eIncome,dQueens,eKnightReleases,eFirstKnightRelease,eFirstKnightDist,eOtherReleases";
    private static final int N_STATE = 23;

    private ReferenceProbe() {}

    public static void main(String[] args) throws Exception {
        if (args.length < 4) {
            System.err.println("usage: ReferenceProbe <out.csv> <who> <threads> <replay files or directories...>");
            System.exit(2);
        }
        Path out = Paths.get(args[0]);
        String who = args[1];
        int threads = Integer.parseInt(args[2]);
        List<Path> files = new ArrayList<>();
        for (int i = 3; i < args.length; i++) {
            Path root = Paths.get(args[i]);
            try (Stream<Path> st = Files.isDirectory(root) ? Files.walk(root) : Stream.of(root)) {
                files.addAll(st.filter(p -> p.getFileName().toString().matches("\\d+\\.json")).sorted().collect(Collectors.toList()));
            }
        }
        long t0 = System.nanoTime();
        ExecutorService pool = Executors.newFixedThreadPool(Math.max(1, threads));
        List<Future<List<String>>> jobs = new ArrayList<>();
        for (Path f : files) jobs.add(pool.submit(() -> game(f, who)));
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
                    System.out.println("ERROR " + files.get(k) + ": " + e.getCause());
                    continue;
                }
                if (rows.size() == 1 && rows.get(0).startsWith("skip")) {
                    skipped++;
                    System.out.println(rows.get(0) + " " + files.get(k).getFileName());
                    continue;
                }
                rows.forEach(w::println);
                done++;
            }
        }
        System.out.printf(Locale.ROOT, "ReferenceProbe: files=%d games=%d skipped=%d error=%d bots=%s -> %s (%.0f s)%n", files.size(), done, skipped,
            failed, String.join(",", BOTS), out, (System.nanoTime() - t0) / 1e9);
        System.exit(failed > 0 || done == 0 ? 1 : 0);
    }

    static List<String> game(Path f, String who) throws Exception {
        CgReplay g = CgReplay.load(f);
        int seat = seatOf(g, who);
        if (seat < 0) return List.of("skip: " + who + " did not play");
        if (Math.min(g.scores[0], g.scores[1]) < 0) return List.of("skip: the referee removed a player");
        int n = g.turns.size(), valid = validatedTurns(CgValidate.validate(g), n);
        if (valid == 0) return List.of("skip: no validated turn");
        List<List<String[]>> rec = recorded(g);
        Matcher m = CORPUS.matcher(f.toString());
        String version = m.find() ? m.group(1) : "", upload = version.isEmpty() ? "" : m.group(3);
        List<String> rows = new ArrayList<>();
        for (String spec : BOTS)
            rows.add(g.gameId + "," + version + "," + upload + "," + seat + "," + g.seed + "," + valid + "," + n + "," + spec + ","
                + run(g.seed, seat, rec, BotFactory.create(spec), valid));
        return rows;
    }

    /** Counter.run's counterfactual up to the first contact: the columns from startHp on. */
    static String run(long seed, int seat, List<List<String[]>> recorded, Bot bot, int maxTurns) {
        int opp = 1 - seat;
        GameState cf = MapGen.generate(seed, 4);
        Rules rules = new Rules();
        Referee.Feed feed = new Referee.Feed();
        InputReader reader = new InputReader(feed);
        feed.push(Protocol.initInput(cf));
        read(reader, true);
        bot.init(reader.state);
        int startHp = cf.hp[seat];
        int n = Math.min(Math.min(recorded.get(0).size(), recorded.get(1).size()), maxTurns);
        long hash = 1125899906842597L;
        int firstContact = -1, towersAtContact = -1, firstRelease = -1, releaseDist = -1;
        int eKnight = 0, eFirstKnight = -1, eFirstKnightDist = -1, eOther = 0;
        String state = null;
        boolean[] ours = new boolean[cf.nSites], theirs = new boolean[cf.nSites];
        for (int t = 0; t < n && !cf.over; t++) {
            String[] mine = recorded.get(seat).get(t), them = recorded.get(opp).get(t);
            if (mine[0] == null || mine[1] == null || them[0] == null || them[1] == null) break;
            feed.push(Protocol.turnInput(cf, seat));
            read(reader, false);
            Command c = bot.play(reader.state, reader.touchedSite, Long.MAX_VALUE);
            String l0 = c.queenLine(), l1 = c.trainLine();
            boolean near = false;
            for (int i = 0; i < cf.nCreeps; i++)
                if (cf.cOwner[i] == opp && cf.cType[i] == Const.KNIGHT
                    && Physics.distSq(cf.cx[i], cf.cy[i], cf.qx[seat], cf.qy[seat]) < 250.0 * 250.0) near = true;
            if (near) {
                firstContact = t;
                towersAtContact = 0;
                for (int i = 0; i < cf.nSites; i++) if (cf.stType[i] == Const.TOWER && cf.stOwner[i] == seat) towersAtContact++;
                state = state(cf, seat);
                break;
            }
            hash = 31 * hash + l0.hashCode();
            hash = 31 * hash + l1.hashCode();
            for (int i = 0; i < cf.nSites; i++) {
                ours[i] = cf.stType[i] == Const.BARRACKS && cf.stOwner[i] == seat && cf.barrTraining[i];
                theirs[i] = cf.stType[i] == Const.BARRACKS && cf.stOwner[i] == opp && cf.barrTraining[i];
            }
            double eqx = cf.qx[opp], eqy = cf.qy[opp], qx = cf.qx[seat], qy = cf.qy[seat];
            Command co = Command.parse(l0, l1, cf.nSites), ct = Command.parse(them[0], them[1], cf.nSites);
            rules.resolve(cf, seat == 0 ? co : ct, seat == 0 ? ct : co);
            if (firstRelease < 0)
                for (int i = 0; i < cf.nSites; i++)
                    if (!ours[i] && cf.stType[i] == Const.BARRACKS && cf.stOwner[i] == seat && cf.barrTraining[i]) {
                        firstRelease = t;
                        releaseDist = (int) Math.round(Math.sqrt(Physics.distSq(cf.sx[i], cf.sy[i], eqx, eqy)));
                        break;
                    }
            for (int i = 0; i < cf.nSites; i++)
                if (!theirs[i] && cf.stType[i] == Const.BARRACKS && cf.stOwner[i] == opp && cf.barrTraining[i]) {
                    if (cf.barrType[i] == Const.KNIGHT) {
                        if (eKnight++ == 0) {
                            eFirstKnight = t;
                            eFirstKnightDist = (int) Math.round(Math.sqrt(Physics.distSq(cf.sx[i], cf.sy[i], qx, qy)));
                        }
                    } else eOther++;
                }
        }
        if (state == null) {
            StringBuilder b = new StringBuilder();
            for (int k = 0; k < N_STATE; k++) b.append(k == 0 ? "" : ",").append(-1);
            state = b.toString();
        }
        return startHp + "," + Long.toHexString(hash) + "," + firstContact + "," + towersAtContact + "," + firstRelease + "," + releaseDist + ","
            + state + "," + eKnight + "," + eFirstKnight + "," + eFirstKnightDist + "," + eOther;
    }

    /** The state before the first-contact turn resolves (exact coordinates), from our seat's side. */
    static String state(GameState s, int me) {
        int opp = 1 - me;
        double qx = s.qx[me], qy = s.qy[me];
        int mines = 0, income = 0, barracks = 0, towerHp = 0, nCover = 0, eBarK = 0, eTrainK = 0, eBarAG = 0, eTowers = 0, eIncome = 0;
        double dTower = 2000;
        for (int i = 0; i < s.nSites; i++) {
            if (s.stType[i] == Const.NONE) continue;
            boolean own = s.stOwner[i] == me;
            if (s.stType[i] == Const.TOWER) {
                if (own) {
                    towerHp += s.towerHp[i];
                    double d2 = Physics.distSq(s.sx[i], s.sy[i], qx, qy);
                    dTower = Math.min(dTower, Math.sqrt(d2));
                    if (d2 < (double) s.towerRange[i] * s.towerRange[i]) nCover++;
                } else if (s.stOwner[i] == opp) eTowers++;
            } else if (s.stType[i] == Const.MINE) {
                if (own) { mines++; income += s.mineRate[i]; }
                else if (s.stOwner[i] == opp) eIncome += s.mineRate[i];
            } else if (s.stType[i] == Const.BARRACKS) {
                if (own) barracks++;
                else if (s.stOwner[i] == opp) {
                    if (s.barrType[i] == Const.KNIGHT) { eBarK++; if (s.barrTraining[i]) eTrainK++; }
                    else eBarAG++;
                }
            }
        }
        int ownCreeps = 0, kAlive = 0, k250 = 0, k500 = 0, k800 = 0, kHp500 = 0;
        double dKnight = 2000;
        for (int i = 0; i < s.nCreeps; i++) {
            if (s.cOwner[i] == me) { ownCreeps++; continue; }
            if (s.cOwner[i] != opp || s.cType[i] != Const.KNIGHT) continue;
            kAlive++;
            double d2 = Physics.distSq(s.cx[i], s.cy[i], qx, qy);
            dKnight = Math.min(dKnight, Math.sqrt(d2));
            if (d2 < 250.0 * 250.0) k250++;
            if (d2 < 500.0 * 500.0) { k500++; kHp500 += s.cHp[i]; }
            if (d2 < 800.0 * 800.0) k800++;
        }
        double hx = me == 0 ? 0 : Const.WIDTH, hy = me == 0 ? 0 : Const.HEIGHT;
        double dHome = Math.sqrt(Physics.distSq(hx, hy, qx, qy)), dQueens = Math.sqrt(Physics.distSq(s.qx[opp], s.qy[opp], qx, qy));
        return String.format(Locale.ROOT, "%d,%d,%d,%d,%d,%d,%d,%d,%d,%.1f,%.1f,%d,%d,%d,%d,%d,%.1f,%d,%d,%d,%d,%d,%.1f",
            s.hp[me], s.gold[me], income, mines, barracks, ownCreeps, towerHp, nCover > 0 ? 1 : 0, nCover, dTower, dHome,
            kAlive, k250, k500, k800, kHp500, dKnight, eBarK, eTrainK, eBarAG, eTowers, eIncome, dQueens);
    }

    private static void read(InputReader reader, boolean init) {
        try {
            if (init) reader.readInit(); else reader.readTurn();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    // ---- copied from cr.tools.CgAttribute (package-private there)
    static int seatOf(CgReplay g, String who) {
        for (int p = 0; p < 2; p++)
            if (who.matches("\\d+") ? g.agentId[p] == Long.parseLong(who) : who.equals(g.pseudo[p])) return p;
        return -1;
    }

    static int validatedTurns(CgValidate.Result v, int n) {
        if (v.error != null) return 0;
        return v.mismatches.isEmpty() ? n : Math.min(v.firstBadTurn, n);
    }

    static List<List<String[]>> recorded(CgReplay g) {
        List<List<String[]>> rec = List.of(new ArrayList<>(), new ArrayList<>());
        for (CgReplay.Turn t : g.turns)
            for (int p = 0; p < 2; p++) rec.get(p).add(lines(t.stdout[p]));
        return rec;
    }

    static String[] lines(String stdout) {
        if (stdout == null) return new String[]{null, null};
        String[] ls = stdout.split("\n", -1);
        return new String[]{ls[0], ls.length > 2 || ls.length == 2 && !ls[1].isEmpty() ? ls[1] : null};
    }
}
