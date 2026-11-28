# Dev log

## 2026-10-28 — phase 0
Statements, referee `csj/code-royale@349924a`, leaderboard and 88 Legend replays. Live max
turns 250 vs repo 200 (confirmed by replays).

## 2026-10-28 — phase 1: referee port and replay validation
Hypothesis: the public referee equals the live game except the turn limit.
Result: rejected. `cgValidate` (98 replays): map/economy/building/queen moves match up to the
first creep spawn (1275 turns, 0 mismatches before it); knights spawn with 25 HP (8600/8600,
repo 30) → adopted. Spawn positions and tower-vs-creep damage still differ; legacy variants
of two 2018 community fixes (entity order, spawn offset) and several spawn variants rejected
(same first mismatch in 98/98). Resync mode (copy replay units/HUD and continue): 4/98 games
fully consistent; corrections: queenHp 232, units hp 447, pos 161, poshp 278, count 78,
spawn 410. Tower damage samples (722): live = sim - 1 for range-shot in [200,289] and
[400,487]. Decision: keep repo formula until the live Bronze statement is available; do not
trust combat benches. Commands: `./gradlew cgValidate -Pquiet=true [-Presync=true]`.

Greedy `current` vs v00: 100/100 wins (50 maps × 2 seats, seeds 1000-1049); procCheck of the
merged artifact (54,375 chars): 0 timeouts, first turn ≤165 ms, later ≤10.5 ms.

## 2026-10-28 — tower damage, opponents, visualizer
Hypothesis: the live tower damage counts distance from the site centre (repo: from the edge).
Evidence: 722 isolated samples were 1 lower exactly where `int((range - dist + r)/200)` and
`int((range - dist)/200)` differ. Resync over 98 replays: creep HP corrections 447 -> 1, fully
consistent games 4 -> 33, plain-turn unit match 89.69%; queen HP corrections 382 -> 319 with the
same rule for queen shots. Decision: adopted as default (`Rules.TOWER_FROM_CENTER`,
`TOWER_QUEEN_FROM_CENTER`). Rejected: global TOUCHING_DELTA 8/10/12/15 (site checks diverge
earlier, matched turns 9472 -> 5375..3736).
Built `ProcessBot` (external programs in run/bench/procCheck), `boss`/`bossN` specs, frozen
`v01`, local replay export and a canvas visualizer served by `./gradlew serve`.
Workflow `code-royale-live-rules` (run wf_841110c2-70b) started for spawn placement,
movement/collisions, turn order/HP and a second corpus `replays/cg2`.

## 2026-10-28 — live rules from replays: simulator validated
Hypothesis: the remaining mismatches come from a few structural differences in the live
referee, not from constants. The workflow (4 investigators, 3 adversarial verifiers, run
wf_841110c2-70b) tested this on `replays/cg` and then on a new corpus `replays/cg2`.

Result: confirmed. Adopted, each with a test:
- collision entity order: each player's creeps, then that player's queen, sites last;
- spawn corner offsets `(1,-1), (-1,1), (1,1), (-1,-1)`;
- structures act by type: towers, then barracks, then mines;
- TRAIN capped at 30 creeps;
- build-conflict parity counted from turn 0.

A retained Kotlin behaviour that contradicts the statement now has tests: dead creeps are
removed only at the end of the turn. The tower-damage rule from the previous entry got its
first unit test. The four patches were merged into one implementation. Removed: the inference switches, the trace
log and the `-P` flags `legacyOrder`, `legacySpawn`, `turnBase`, `knightHp`, `spawnOffset`,
`spawnFixEach`, `spawnNoTowards`, `towerFromCenter`, `towerQueenFromCenter`, `traceGame`,
`traceTurn`. `cgValidate` now also compares summary warnings (multiple per player per turn) and
counts the turns of games that differ only at the end.

Strict validation, no corrections:
- `replays/cg` (98): 97 games consistent, 15,374/15,374 turns; units plain 13424/13424, spawn
  1950/1950; warnings 113/113. Before: 0 games, first mismatch at the first spawn in 98/98;
  resync plain 89.69%, spawn 0.09%.
- `replays/cg2` (138; Bronze 58, Silver 38, Gold 42): 137 games, 20,438/20,438 turns; plain
  18330/18330, spawn 2104/2104; warnings 3407/3407. Before: 3 games, the 1-turn ones.
- Remaining: 911493205 (11:11) and 908057307 (0:0) are ranked [0,1] by CG; the simulator scores
  a draw. The tie-break rule is open.

Mutation check of the merged code: each rule was reverted alone. Every revert fails its unit
test and at least one corpus (`docs/data/inference-2026-10-28/mutation-check.txt`).

Rejected; details in `docs/data/inference-2026-10-28/workflow-result.json`:
- spawn offsets `c*iter` and `(iter,iter)`, no `towards`, a collision fix per creep, one
  collision pass after all barracks;
- spawning inside the structure loop or after dead-creep removal;
- an extra global `fixCollisions` after the creep phase or at the end of the turn (plain 67-74%);
- 2, 3 or 999 collision passes per substep; mass, speed, radius and gap variants;
- dead creeps: towers skipping 0-HP creeps, removal after each shot or after the towers;
- aging: knights aging before attacking, newborn creeps aging;
- queens tearing down structures right after builds;
- the cap counting creeps in training or checked before gold.

Engine change, so benches before this entry are not comparable. Re-run on this code:
- current vs v00: 100/100 (50 maps, seeds 1000-1049).
- current vs v01: 0.500, 20/0/20 (20 maps; before 17/6/17). In this mirror player 0 won 12 maps
  and player 1 won 8, too few to claim a seat advantage.
- current vs boss: 0.950 ± 0.047, 76/0/4 (40 maps, seeds 1000-1039, threads 3, turnMs 200, 0
  errors, boss max 106 ms). All four losses were as player 1: seeds 1008, 1023, 1028, 1038.
  Before: 80/80.
- `procCheck` (`Player.java` 54,064 chars, sha256 `b267ba0d…`): 10/10 vs boss, 0 timeouts,
  first turn ≤ 177 ms, later turns ≤ 15.4 ms.

Commands: `./gradlew cgValidate -Preplays=replays/cg2 [-Presync=true]`; `./gradlew test` (22 tests).

## 2026-10-29 — phase 2: pre-upload audit of the v01 artifact
Hypothesis: the merged artifact of `current` (= v01, `Player.java` sha256 `b267ba0d…`) is safe
to upload: protocol, CG runtime, legality and identity. Workflow `cr-presubmit-audit` (4
auditors, 2 adversarial verifiers, run wf_77cc6540-949); evidence
`docs/data/presubmit-audit-2026-10-29.json`.

Result: no blocker. The bot read the live input of 236 replays exactly; 71,624 answers gave 0
kills and 0 referee warnings. CG runs Java 21; the artifact compiles from Java 11, uses only
java.base and about 1.5 MB of heap per game. One confirmed medium finding, RT-1: the first use of
three lambdas, of `Physics` and `Const` and of two string-concatenation shapes fell on turn 1 and
on the first MOVE. Cost: 6-8 ms p50 on all cores; 12-33 ms p50 (max 39.5 ms) on one slow core;
with JBR 25 the first MOVE took 28.9 ms p50 and over 50 ms in 2 of 45 games. 85% of maps touch a
site on turn 0.

Corrections to the previous entry:
- Identity: `b267ba0d` came from the CRLF working tree. `git archive` of 9e78ac4 gives
  `a5a721f3…` with core.autocrlf=true and `c61dc8ac…` with false.
- Seats: greedy self-play is not balanced. Player 0 won 187, player 1 110, 3 draws on seeds
  1-300 (z ≈ 4.5); player 0 won 686 of 988 decided games on seeds 10000-10499.

Fixes, giving artifact `5bace689…` (56,780 chars):
- turn-0 warm-up: a throw-away `MainBot` plays four altered copies of the first state (touched
  site, nearest site, flight from a knight, own-tower fallback with TRAIN) within 300 ms of the
  turn start;
- WAIT/TRAIN if `play` throws; `InputReader` sets `turn` and the turn start; the SLOW message is
  built with StringBuilder;
- `submit` writes ASCII with LF whatever the checkout, validates params and checks before writing;
- `procCheck` times answers by arrival, refuses late lines and replays every game with in-process
  `current`, whose command lines must match; the v01 snapshot test checks every field.
`procCheck`: 140/140 games identical to `current`, 0 timeouts, 0 kills; first turn ≤ 464 ms,
later turns ≤ 3.1 ms vs v01 (25 games) and ≤ 8.5 ms vs boss (25 games).

Recheck of `5bace689` (workflow `cr-presubmit-recheck`, run wf_3d6c6c04-483; evidence and the
decision per finding in `docs/data/presubmit-recheck-2026-10-29.json`): no blocker, play unchanged.
- Latency, old vs new artifact, paired: on the slowest core turn 1 went from 33.9 to 0.75 ms p50
  (max 48.9 to 1.13, 120 games); with JBR 25 the first MOVE from 46.3 to 0.47 ms p50. The new
  artifact had 0 answers over 25 ms after turn 0; later turns did not change. Turn 0 grew by 5-46
  ms p50: the warm-up took 25, 67 and 140 ms p50 on all cores, an E-core and the LP E-core, at most
  177 ms. All 890 paired games gave the same lines, length and winner.
- Scale: `procCheck` 400/400 identical (v01 100 games, boss 50, current 50), 0 timeouts; 760
  games through the audit's legality harness with 0 warnings and 0 kills; 20,000 fuzz answers
  byte-identical to the old artifact. The old artifact's two timeouts from the audit (3078/0,
  4020/0) are gone.
- The low findings were in the tooling. `procCheck` passed with 0 of 0 games compared and could
  not see a bot exception behind the fallback. A non-ASCII digit in params deleted the classes and
  kept the old `Player.java`. Six changed behaviours had no test, and leftover output lines were
  accepted. Fixed without changing the artifact (the rebuild is byte-identical):
  - `procCheck` fails on a game it cannot compare, on extra output lines and on stderr other than
    SLOW;
  - `submit` checks params against the literal, turns only CRLF into LF, sorts files by name and
    leaves no artifact after a failure;
  - 7 new tests, 35 in all.
- Left for before the next upload, because each changes the artifact and none affects v01: the
  fallback answering before its stack trace, the warm-up bot's own Params and init, and unit tests
  for the fallback and the turn start.

Recheck of that tooling (workflow `cr-tooling-recheck`, run wf_e9950365-a63; evidence and the
decision per finding in `docs/data/tooling-recheck-2026-10-29.json`): no blocker, artifact unchanged
(rebuilt byte-identical in fresh copies).
- Strict `procCheck` on `5bace689`: v01 200/200 (seeds 5000-5099), boss 200/200 (6000-6099), current
  100/100, v00 50/50, each with 0 extra and 0 stderr lines. Over 11 runs 1,560 of 1,562 artifact
  games were identical. The other 2 were in one extra run on fresh seeds (boss, 20000-20149): the boss
  timed out in one game, and in the next the artifact missed the 1000 ms first turn (1001.2 ms, with
  no SLOW report of its own). Those seeds passed 3 reruns and the whole set 2 more runs (SCALE-1, read
  as a machine stall). `bench current boss` gave identical per-game rows with the old and the new
  ProcessBot (56/0/4).
- Findings, all in the tooling:
  - medium R2-M1: `procCheck` passed when the opponent was killed for invalid output on turn 0;
  - run and bench dropped extra output lines, while CG reads a leftover line as the next answer;
  - a late answer was reported as extra output;
  - close() left a `cmd /c` wrapper's child running;
  - `JDK_JAVA_OPTIONS` failed `procCheck` through the launcher's stderr note;
  - `submit` did not handle a locked class file, a non-ASCII file name or a quote in `-Pparams`
    (Windows splits the argument);
  - the verdict logic had no tests.
- Fixed, artifact unchanged:
  - a game where the opponent was killed is not compared;
  - leftover lines stay queued and are counted (`extraLines` in run, bench and `procCheck`), and late
    lines are counted apart from them;
  - close() kills the program's descendants;
  - programs start without the JVM option variables;
  - `submit` checks the merged text and the PARAMS marker, renames the old artifact aside in one step
    and takes one argument;
  - `procCheck` prints a rerun command on timeouts, and its verdict is unit-tested.
  Tests: 35 → 47.
- After the fixes: `submit` gives `5bace689`; `procCheck` v01 100@5000 200/200 (99 wins, shortest game
  30 turns), boss 100@6000 200/200 (178 wins, shortest 53), 0 timeouts. Negative controls fail as
  intended: garbage opponent (notCompared=4), extra line (desync, killed on turn 6 in run 3/3),
  80 ms answer (lateLines=4 with the SLOW report), locked class file (old artifact whole), split
  params. `JDK_JAVA_OPTIONS` now passes, and a wrapper closes in about 530 ms with no child left.

Review of those fixes (workflow `cr-tooling-fixes-review`, run wf_4b31fcad-e21; `fixes_review` in the
same evidence file): no blocker.
- Well-behaved process bots are unchanged: `bench current boss` gave the same 60 per-game rows as the
  pre-fix tree, and `run submit v01 -Pseed=5` the same 472 move lines. Fresh seeds passed: boss
  50@9000 and v01 50@8000, 100/100 each.
- Findings:
  - medium F1: the printed rerun command left out `-Pparams`, so it rebuilt a different artifact;
  - after a long stall the note said "no SLOW report", although close() had killed the artifact
    before it could report;
  - the JVM option variables were removed in upper case only;
  - 20 of 45 mutations survived;
  - a test ran `FileMerger.main` in the project;
  - a failed build removed the rollback artifact.
- Fixed, artifact unchanged:
  - the rerun line carries the artifact's params, and `procCheck` prints the artifact's sha256 first;
  - after a missed deadline close() waits 2 s, so a late artifact still answers and reports, and a
    kill at close gives "no conclusion";
  - the variables are removed in any case;
  - `submit` builds in `build/submit.new` and swaps it in only after the compile, so a failure keeps
    the old artifact (this replaces the previous round's "no artifact after a failure"), and the
    build is tested in a temporary directory;
  - the rollback source is the commit plus `./gradlew submit`, not `build/submit`.
  Tests: 47 → 59. The review's mutation list, moved to the new code with 9 new mutants, is now
  caught 51 of 54 (the full run caught 49, then two tests were strengthened). The 3 survivors cannot
  be caught:
  - `passed()` ignoring timeouts is equivalent, since every timeout is also a kill;
  - a plain move instead of ATOMIC_MOVE is the same rename on one volume;
  - the restore after a failed second rename would need fault injection.
- After the fixes: `submit` gives `5bace689`; `procCheck` v01 100@5000 and boss 100@6000 200/200 each
  (99 and 178 wins), 0 timeouts. Controls: the rerun line of a `-Pparams=MAX_TOWERS=3` check rebuilds
  the same artifact; answers late by 80 ms and by 2 s show the SLOW report, and one late by 5 s gives
  "no conclusion".

Decision: policy P0, upload `5bace689` as the first agent from this project.

## 2026-10-29 — v01 on the arena as agent 6823071

- Upload: the user pasted `build/submit/Player.java` sha256 `5bace689…` (commit 80e404c, default
  params). CG created agent 6823071 (submission 41591829) in Bronze at 08:17 (leaderboard
  `creationTime`), replacing the old entry 3315948 under policy P0.
- Placement, followed with `tools/arena_snapshot.py` every 3 minutes and every minute from 85 %
  (36 snapshots, `docs/data/arena-6823071-placement-2026-10-29.json`):
  - 20 % at 08:21: rank 1175/2296, score 15.12;
  - complete at 09:36 (`percentage` 100, `inProgress` false): rank 736/2296, score 18.24, 60 games,
    36 wins (seat 0: 21 of 33, seat 1: 15 of 27); no promotion.
  - In the same league the old entry stood at 559/2295 with 19.64 on 2026-10-28. That is one placement
    against an older rating in a changing pool: an observation, not a verdict, and no policy decides
    on it (P0 replaced the entry by the user's decision).
- Which code played. Two new tools:
  - `tools/arena_games.py` downloads an agent's finished games unchanged and writes a manifest
    (`docs/data/arena-6823071-games-2026-10-29.json`);
  - `cgAttribute` (`cr.tools.CgAttribute` with `cr.referee.Follow`) replays each game through
    CgValidate, then on the validated turns compares the bot's two lines with the agent's recorded
    stdout, while the game advances with the recorded commands of both players.

  Results on all 60 placement games:
  - cgValidate strict 60/60, 7,230 turns;
  - the artifact `5bace689`, compiled from its hashed bytes: SAME in 60 of 60, 7,230 turns;
  - current and v01: SAME in 60 of 60;
  - controls: v00 is DIFF in 60 of 60; every opponent seat is DIFF in 60 of 60 (48 from turn 0);
    the old agent's 10 games are DIFF in 10 of 10.

  So agent 6823071 behaved as `5bace689` on every decision of its placement. This is behaviour on the
  positions reached: the identity of the pasted file rests on the user's upload.
- Review of the tools (wf_0f5ffee8-bfe: 2 reviewers, 6 skeptics). The claim held. The tools had gaps,
  none affecting it:
  - high: a game counted as SAME when the comparison stopped early; a bot going silent at turn 30
    passed with exit code 0;
  - medium: `submit?K=v` ran the unchanged artifact;
  - medium: a stale unfinished row in a saved battle list could hide a downloaded game;
  - medium: test gaps (14 of 34 one-edit mutants survived);
  - low: the printed hash was not tied to the classes that ran; partly validated games passed;
    `arena_games.py` aborted on a malformed game and did not pause after errors; no reason was given
    when the record outlasts the simulated game.
- Fixed:
  - per-game verdicts SAME, DIFF, PARTIAL and ERROR, with exit code 0 only when every game is SAME;
    a missing answer is a difference;
  - BotFactory refuses parameters for submit, boss and v00;
  - a Java bot (`submit`, `file:<path>`) is compiled from the bytes whose sha256 is printed;
  - battle lists merge by "finished wins", a stored file counts as finished, and the live list is
    saved;
  - `-Preplays` and `-Pagent` are required, and a pseudo of several agents is an error.

  Tests 59 → 74, including a real-game test on two placement games, skipped without the replays.
  21 one-edit mutants of the new code: 20 caught, and the 21st after an added test.

Decision: none under P0; v01 stays live. The next step is the user's: keep it and start phase 3, or
roll back to the old code they kept.

Decision (the user, after the placement): keep v01; no rollback.

## 2026-10-29 — v01 uploaded again; policy P1; build marker

**Upload 2.** The user kept v01 and re-submitted the same `build/submit/Player.java` (`5bace689…`) at
14:03: agent 6823455, submission 41593274, Bronze. The placement was not watched. The first snapshot, at
20:51, found it complete: score 16.08 (leaderboard update 15:51; 60 games, none after the placement),
rank 1067/2294 at 20:51, 31 wins (seat 0: 20 of 30, seat 1: 11 of 30).
- 6823071's battle list is empty now, as Back Track King saw after a replacement. Its 60 placement games
  were saved at 09:36; games it played after its placement, if any, are lost.
- `tools/arena_games.py`: 60 games, `docs/data/arena-6823455-games-2026-10-29.json`. cgValidate: 60/60
  games, 6,413 turns, warnings exact 1,335/1,335. `cgAttribute -Pbot=submit` (then `5bace689`): SAME in
  60/60 (6,413 turns); v00: DIFF in 60/60.

**Noise.** The same bytes placed at 18.24 and 16.08 (ranks 736 and about 1067): SD 1.53, M = 2 SD ≈ 3.05
CG points (one pair). `tools/arena_compare.py` gives performance ratings of 18.16 ± 0.38 and 16.78 ± 0.37
(logistic scale 1.32, fitted on 120 games): 1.38 ± 0.53 apart for identical code, 2.6 standard errors at
that scale (about 2.3 with the weakly identified scale profiled out, see the review below). The rating
follows the placement score, and its standard error understates the spread between placements. The
opponents' median scores were 17.82 and 16.81, the win rates 60.0 and 51.7 %. Only 2 opponents were shared.

**Policy P1.** The user pointed to Back Track King's two-series rule (its `docs/arena-uploads.md`, adopted
there 2026-10-27). Adopted for the arena step in `docs/arena-uploads.md`: two uploads per version; roll
back when the mean placement score is below the selected version's by more than M and the pooled rating
below by more than 2 SE; roll back early when upload 1 is below by more than 2 M; otherwise there is no
clear sign that the candidate is worse (not a proof that it is not). Registry
`docs/data/arena-uploads.json`, tool `tools/arena_compare.py`. The local part (proxy, screen) remains for
phase 3. With M ≈ 3 the arena step only catches large regressions.

**Build marker.** The user asked for the bot's version in a first-turn message. Code Royale has no
message: the referee kills on a token after WAIT or MOVE (after BUILD unless the build warns first), and a
TRAIN token must be an existing site id. A TRAIN of a site without barracks only warns: the local replays
hold 352 such warnings in 21 games, all from single-site TRAINs, none fatal (corrected from "80 in 12",
which left out the 6823455 games). In 906359074 and 906522694 a turn-0 TRAIN of the site being built on
got that warning, so no barracks exist when the turn-0 TRAIN is processed. The first-offending-site order
is seen live only in the 69 per-site warnings on multi-site TRAINs (all `Barracks N is training`); it
matches the repo referee and our `Rules`. So the artifact prints its build id on turn 0 as
`TRAIN d1 … d8`, each hex digit a site id 0-15. Bronze maps have 24 sites; under 16 there is no marker.
An 8-site TRAIN of barracks was seen live (912219998, 17 turns, warnings only). Eight sites without
barracks, or a repeated site, have not been: the first marked upload is their check.
- `FileMerger` writes the build id into `CGRunner.BUILD`: the first 8 hex digits of the sha256 of the
  artifact text with an empty literal (`cr.submit.Build`). `submit` prints it; `procCheck` and
  `cgAttribute` check it against the content. After the reviews, a config id too: the merged code from
  `class Player {` to the runner section plus PARAMS as written, shared by builds that differ only in the
  runner (`5bace689` and `1e5d1a79`: `4194117d`).
- `CGRunner` replaces an exactly empty turn-0 TRAIN line with the marker, also after the fallback.
- `procCheck` requires exactly the marker where in-process `current` printed an empty turn-0 TRAIN.
  `Follow` and `cgAttribute` excuse a recorded marker for a bot with an empty TRAIN there and require it
  exactly from a bot that prints one; they print the markers per game and in the summary.
  `arena_games.py` records each game's marker.
- Tests 74 → 84, then 89 after the review: marker encoding and decoding, build and config id checks, a
  real process game with the marker on turn 0 only, the referee warning in `Rules`, the procCheck and
  Follow rules, a real placement game with and without the marker. Python: `tools/tests/test_arena_tools.py`,
  12 offline tests.
- New artifact: sha256 `1e5d1a79…`, 57,884 chars, build `e5417a83` (turn 0: `TRAIN 14 5 4 1 7 10 8 3`),
  default params. procCheck vs v01, 100 maps @5000: 200/200 identical to current, 99 wins, 0 timeouts,
  max first turn 124 ms, later 2.8 ms. vs boss, 100 maps @6000: 200/200, 178 wins, 0 timeouts, max first
  turn 219 ms, later 9.6 ms.

**Review** (workflow wf_ea643ec7-3d7). Four reviewers covered marker safety, the build id, comparison
semantics and the statistics and policy. A refuting verifier then checked every finding. Of 26 findings,
22 were confirmed, all low or medium; none could cost games on CG. The 4 refuted ones: a CRLF copy
failing the byte-exact build id (by design), the recorded attribution string (it pins the artifact by
sha256), and two wording points. Fixes:
- `arena_compare.py` checks the registry, with exit code 2 on any problem:
  - one config id per label (new `Build.config`);
  - each manifest's agentId and its games' markers against the entry;
  - unique uploads and agents; leagues in lower case.
- A placement ended by a promotion (`promotedTo`) has no placement score. A promoted candidate is kept and
  the baseline is rebuilt in the new league. A missing score or rating no longer crashes the tool.
- `FileMerger` runs `Build.of` and `Build.config` before writing, so a second BUILD literal no longer
  replaces the old artifact.
- `Follow` and `cgAttribute` read the recorded marker from the record itself: it is reported also when
  turn 0 is not compared or the game fails later.
- `Build.of` returns "" for an artifact without a literal (built before the marker), and `describe`
  prints "invalid (…)" for a bad one.
- Tests now pin both conditions of the marker excuse (both one-term mutants caught), a game whose turn 0
  is not validated still reports its marker, and the config id is tested. Javadocs corrected.
- Docs corrected:
  - the live evidence (352 in 21, single-site; the 8-site form not seen live);
  - the rating's role (pooled: second rollback condition; per upload: context);
  - "no clear sign that it is worse" instead of "clearly not worse";
  - the 2.6 SE caveat (scale 95 % interval about 0.76-2.81, profiled z about 2.3);
  - the old entry's dates (created 2020-11-23, last score update 2026-10-17, UTC);
  - P1 as "the same configuration", and the promotion rule.

**Second check** (workflow wf_0774530d-666). Two checkers covered the code and the docs, and another agent
tried to refute each finding. Of 13 findings, 10 were confirmed (8 distinct, low or medium) and 3
refuted. Fixes:
- The config id no longer hashes the import header, which the runner's imports join, so a runner-only
  import keeps it. It hashes PARAMS as written (documented). For both v01 artifacts it is now `4194117d`;
  the first definition gave `9471ad53`.
- `arena_compare.py`:
  - a game without a marker (an agent that missed turn 0) is listed, not refused; with a build, at least
    one game must carry it;
  - a candidate with an upload still placing gets "pending";
  - the league must be a league name (null and typos refused), and agent and upload must be numbers;
  - a manifest that does not load is a registry problem (exit 2), not a traceback.
- `FollowTest` forces the bot's empty turn-5 TRAIN, so the turn guard stays pinned whatever `current`
  does.
- Docs: the live evidence (the per-site warnings on multi-site lines are all "is training", and those
  lines also drew 381 creep warnings; an 8-site barracks TRAIN was seen live), and the old entry's dates
  in UTC, in BOTS too.

After the fixes the artifact is unchanged: `1e5d1a79`, build `e5417a83`, config `4194117d`. A short
procCheck vs v01 (5 maps) gave 10/10. `cgAttribute` of upload 2 against the kept copy
`replays/artifacts/5bace689/Player.java` (gitignored) gave SAME in 60/60, build none, config `4194117d`,
markers none in all 60. Tests: Java 89, Python 12.

Decision: v01 stays selected, with its Bronze baseline of two uploads (mean 17.16). The marked artifact
plays as v01 and is ready as its upload 3; uploading it is the user's call.

## 2026-10-30 — v01 upload 3: the build marker live; noise over three placements

**Upload 3.** The user submitted the marked artifact `1e5d1a79…` (build `e5417a83`, config `4194117d`,
commit 2641aa9) on 2026-10-29 at 22:50: agent 6824680, submission 41596829, Bronze.
- Before the Submit, 6823455's leaderboard row and its 60 games were saved at 22:48
  (`docs/data/arena-6823455-presubmit-2026-10-29.json`, `docs/data/arena-6823455-games-2026-10-29.json`).
  Its battle list was empty at 00:52, as after the first replacement.
- The placement was followed: a snapshot every 3 minutes, every minute from 85 %. One interval was 7.7
  minutes and no snapshot failed. It completed at 00:47:44: score **18.98**, rank 654/2294, 60 games,
  36 wins (seat 0: 22 of 33, seat 1: 14 of 27). During the placement the score ranged from 13.36 (18 %)
  to 20.15 (81 %).
- Placement record `docs/data/arena-6824680-placement-2026-10-29.json`: every snapshot, the first
  completed one, and the attribution with its controls. Games manifest
  `docs/data/arena-6824680-games-2026-10-29.json`. Snapshots and raw responses are in
  `replays/arena/v01/bronze/upload-03/snapshots` (gitignored). Registry entry: v01 upload 3.

**The marker live.** This was the first live check of eight sites without barracks:
- All 60 games carry `TRAIN 14 5 4 1 7 10 8 3` on turn 0.
- Each drew exactly one warning, `Cannot spawn from 14: not a barracks`, and none for the seven later
  sites: the referee stops at the first site without barracks.
- No game ended on turn 0; the shortest lasted 39 turns. In 2 games the queen's turn-0 BUILD targeted
  site 14 itself, and the TRAIN still only warned. Three games had a second turn-0 warning, from the
  opponent's own TRAIN.
- Apart from the marker, v01 drew no line in the referee's summaries in any of the 180 games of the three
  uploads.
- cgValidate: 60/60 games, 6,222 turns, units 100 %, warnings exact 2,121/2,121.
- `cgAttribute` against the kept copy `replays/artifacts/1e5d1a79/Player.java`: SAME in 60/60, 6,222 turns,
  markers `{e5417a83=60}`.
- Controls on the same games:
  - the unmarked v01 artifact `5bace689` and in-process `current`: SAME in 60/60 (a bot without a marker
    is excused the recorded one);
  - `MAX_TOWERS=3`: DIFF in 18 of 60, `INCOME_TARGET=11`: DIFF in 21 of 60. A changed parameter shows in
    part of the games, not in every game.

A repeated site is still not seen live, since `e5417a83` has distinct digits. In the repo referee the
duplicate check only runs after every site has passed the barracks check, which no site passes on turn 0.

**Noise over three placements.** Sources: `tools/arena_compare.py --candidate v01 --selected v01` (table,
mean, SD, M, pooled rating) and `python -B -I docs/data/noise-2026-10-30/noise.py` for the rest (output
`noise.txt` beside it). Details are in `docs/arena-uploads.md`.
- Placement scores of one configuration: 18.24, 16.08, 18.98. Mean 17.77, SD 1.51 (2 df), **M = 3.01**
  (3.05 from the pair). M is still provisional: its 95 % interval is 1.6-19. The opponents' medians were
  17.82, 16.81 and 18.52, the win rates 60.0, 51.7 and 60.0 %.
- Upload 2's 31 wins include 3 opponent timeouts on turn 0 (913110374, 913114190, 913119798; game
  score -1), counted by CG and by every figure here. v01 itself was never removed.
- Performance ratings: 18.16 ± 0.39, 16.78 ± 0.37 and 18.93 ± 0.41; pooled 17.92 ± 0.23 (180 games).
  The logistic scale is 1.33, with a profile interval of 0.88-2.24.
- The ratings of identical code are overdispersed: their SD is 1.09, 2.8 times their mean standard error.
  - A likelihood-ratio test of one rating against one per upload, with the scale fitted in each model,
    gives 11.1 on 2 df (p ≈ 0.004); 12.2 without the 3 forfeits.
  - Cochran's Q gives 15.9 on 2 df at the fitted scale and 8.7 at scale 2.0.
  - Upload 3 against the pooled rating of uploads 1-2: z ≈ 3.0.
  - The cause has to be shared by the games of one upload (the field or the conditions of its time
    window), or the spread is chance, which the tests make unlikely. Matchups with individual opponents
    cannot produce it, since each upload met 56-59 different opponents.
  - So the second rollback condition of P1 (rating below by more than 2 SE) is easy to meet, and a
    rollback rests on M in practice. P1 is unchanged: scaling the rating's SE by the observed
    overdispersion is a policy decision for the user.
- Seats over the 180 games: seat 0 won 63 of 96 (65.6 %), seat 1 40 of 84 (47.6 %), against opponents'
  medians of 17.46 and 17.42.
  - Adjusted for the opponent's score and the upload, seat 1 costs about 1.1 rating points (logit
    -0.795 ± 0.344, z ≈ -2.3).
  - Greedy self-play leans the same way (187 to 110 of 300). This is added to the PLAN item on seat
    asymmetry.

**Review** (workflow wf_44073cb6-368). Three checkers covered the numbers and references, the
statistics, and the marker evidence with cross-document consistency. A refuting verifier then checked
each list. Of 13 findings, 9 were confirmed (5 distinct, all low) and 4 refuted:
- twice, that 6823455's empty battle list has no evidence: it was checked live at 00:52, only not saved;
- that M must stay labelled provisional: its main statements give its df (adopted anyway, with its
  interval);
- that the docs miss the TRAIN kill rule: it is documented.

Fixes:
- The seat medians were upper-middle values (17.49 and 17.43); they are now medians (17.46 and 17.42).
- The pre-upload marker evidence is dated (356 local games, 2026-10-29) in `docs/arena-uploads.md` and
  `.ai/project.md`, and the upload is called the check of eight sites without barracks only.
- Upload 2's 3 forfeits are reported. `arena_compare.py` now lists the games where the referee removed a
  player, by side (test added: Python 12 → 13).
- "Matchups as a candidate cause" was wrong and is replaced.
- The figures that `arena_compare.py` does not compute are archived with their script in
  `docs/data/noise-2026-10-30/`.
- M's 95 % interval is stated, and "provisional" is back.

**Second check** (workflow wf_c02ef4ed-7ae). Two checkers covered the code and the archived script, and
the docs after the fixes, each followed by a refuting verifier.
- They confirmed `removed()` on both seats and on manifests without scores, and found the JSON report
  backward compatible. The new test catches swapped sides, a missing agent side and a dropped print line
  (mutants run on copies). `noise.txt` reproduced byte for byte.
- Of 9 findings, 2 were confirmed, both low:
  - the test's "both queens alive" game had a score of 0, which is a dead queen;
  - the "56-59 different opponents" behind the matchup argument came from no archived output.
- Fixed:
  - the fixture now has live queens, removed players ranked last and a second removal of the agent; the
    test also checks the printed ids, the points and the rated games;
  - `noise.py` prints the distinct opponents per upload (58, 56 and 59 of 60) and the frame count of each
    removed game (3: turn 0).
- Taken from the refuted ones as cheap improvements:
  - `noise.py` picks the three uploads by agent id, so a later v01 upload does not break the documented
    command;
  - it prints the seat effect as a signed rating shift (-1.07 points);
  - the seat coefficients are quoted with three decimals (the source's precision);
  - the shared-cause sentence keeps "or chance" in DEVLOG and project.md;
  - M gets "(2 df, provisional)" in BOTS, PLAN and project.md's state;
  - STATUS names upload 2's forfeits.
- Not taken: repeating the forfeits next to every count that includes upload 2's wins (they are CG's
  counts, and the convention is stated where the figures are reported).

Decision: v01 stays selected. Its Bronze baseline is three uploads, mean 17.77, and the live entry is
upload 3 (`1e5d1a79`, which plays as v01). The policy is unchanged.

## 2026-10-30 — phase 3: local screen P2 adopted

The user chose to start phase 3 with the local part of the promotion policy, then the queen-stall
candidate. They approved the proposal as made: policy P2, `docs/local-screen.md`. The old bot joins the
opponent panel as `old`, and the Bronze boss's exact rating is left for later.

**Pilot** on development seeds, before the proposal:
- `./gradlew bench "-Pbot1=current?MAX_TOWERS=3" -Pbot2=v01 -Pmaps=500 -Pthreads=8 -PseedBase=1000 -PturnMs=50`:
  - score 0.486 ± 0.015, W/D/L 485/2/513; the candidate won 316 games on seat 0 and 169 on seat 1;
  - 1,000 games took 8.8 s, Gradle included;
  - in 439 of the 500 maps each bot won one game; the map score's SD is 0.172.
- `./gradlew bench -Pbot1=v01 -Pbot2=boss -Pmaps=60 -Pthreads=3 -PseedBase=1000 -PturnMs=200`: score 0.950 ±
  0.038, W/D/L 114/0/6, 0 timeouts; 120 games took 13.9 s.
- The raw reports are in `replays/bench/pilot-2026-10-30/` (sha256 `f18df820…` and `6351f301…`).
- Every bot is deterministic: ours run with SEED=1, and `Boss.java` has no Random. A rerun repeats the games.

**Target.**
- Source: the public Bronze leaderboard at 08:21 (`Leaderboards/getFilteredPuzzleLeaderboard`, LEAGUE
  bronze, active), 2291 players.
- The top rows stood at 27.75 (an agent created at 08:01, 33 % placed), then 27.14, 27.01 and 27.00. No
  row was eligible for promotion. aabzac 6824680 was at local rank 651 with 18.98.
- So the boss stands above about 27.1, about 9 points over v01's pooled rating of 17.92.
- Snapshot: `docs/data/leaderboard-bronze-2026-10-30.json`; the raw response is in `replays/cg/leaderboard/`
  (sha256 `d96b4b87…`).

**The local `boss` is not the live boss.** `refs/referee-csj/config/level4/Boss.java` is the "Default AI":
- one knight barracks on the site nearest the queen, mines to income 10, then towers;
- TRAIN whenever it has 80 gold, and no evasion.

v01 beats it in 95 % of games. If the live boss played like this, it would rate far below v01, while it
stands above 27.1. So `boss` is a floor in P2.

**Proxy validation PV1** (`docs/data/pv1-2026-10-30/pv1.py`, output `pv1.txt`):
- Arena, v01's 180 placement games:
  - opponents built knight barracks in 96 % of games, archers in 17 %, giants in 12 % (either: 24 %),
    towers in 92 % and mines in 94 %;
  - v01 won 70 of 129 games against knight-only opponents (54 %), 16 of 22 against archer and knight
    players, 6 of 12 against giant and knight players, and 3 of 9 against players with all three;
  - games lasted 110.4 turns on average (median 86.5), and 13 % reached the limit.
- Local:
  - v01 against `boss`: 81.8 turns, none at the limit;
  - the near-mirror above: 151.7 turns, 11 % at the limit.
- Both local opponents play knights only. A local opponent with archers or giants is a PLAN item.

**P2 in short:**
- Fresh blocks of 2000 maps: screen `200000 + 2000·k`, final evaluation `400000 + 2000·k`
  (`docs/data/seed-ledger.json`).
- Gates:
  - G0: no failure of the candidate.
  - G1: S against the control, lower 95 % bound > 0.50.
  - G2: Δ against `boss` ≥ −2 pp on 500 maps.
  - G3: Δ against `old` ≥ −2 pp on 500 maps, once its code is in place.
  - A targeted fix (fewer than 10 % of the maps changed) needs G0, S ≥ 0.500, Δ ≥ −1 pp against `boss` and
    a regression test.
- Replication only when several arms shared a block. Upload recommendation at S ≥ 0.60 against the
  selected version on a final-evaluation block.
- Calibration with `old`: from the arena ratings, v01 should score about 0.22 against it.

**Tools:**
- `BenchmarkRunner`:
  - counts slow turns and timeouts per game;
  - the report records both specs' `BotFactory.describe` (full parameters, or a program source's sha256),
    the commit with its status, the sha256 of the tracked diff and of each untracked file, the threads and
    the Java version;
  - `-Pout=<path>` sets the report path.
- `BotFactory`: the spec `old` compiles `refs/old-3315948/Player.java` into `build/opponents/old`.
- `tools/bench_pair.py`: direct and common modes, the gates as options, dropped maps, and maps changed
  from the control's mirror. It has 10 offline tests; Python tests went from 13 to 23, Java tests to 90.
- Smoke run on 20 development maps: `current?MAX_TOWERS=3` against v01, with the v01 mirror. S 0.500;
  12 of 20 maps changed, so it is a broad change; G0 passed.

## 2026-10-30 — first candidate: UNSTICK (queen stalls), passed P2 as a targeted fix

**The bug.** A BUILD towards a site the queen does not touch walks her straight at the site's centre
(`Rules`: `moveQueen` to the site). A site on that line pushes her straight back, and the rounding of
positions keeps the equilibrium. The audit's scanner was not committed, so `cr.tools.StallScan`
(`./gradlew stallScan`) rebuilds it:
- A stall turn is a BUILD to a site the queen does not touch that leaves her where she was.
- On seeds 10000-10499 (current against v01, 1000 games) it reproduces the audit exactly: 240 stall
  turns, 44 streaks [1:18, 2-4:10, 5-9:9, 10-19:5, 20-39:1, 40+:1], and 5 games with 10+ turns, 3 of them
  not won.

Two shapes:
- **Head-on**: the blocking site's centre lies exactly on the line, as in seeds 10477, 10206, 10035 and
  10062. The worst case is 10477, seat 1, turns 51-93: 43 turns pressed against her own barracks on site
  20, on `BUILD 12 MINE`.
- **Wedge**: in seed 10394 the queen at 1551,710 touches sites 13 and 8. Her line to site 3 runs between
  them through a 27-unit gap; she is 60 wide.

**The flag.** `Params.UNSTICK` is 0 by default; the v01 snapshot gains `UNSTICK=0`, which `GreedyBot`
does not read. With 1, `MainBot.unstick` handles the BUILD towards the next site to take:
- If the straight step, predicted with the sites only, moves the queen less than 2 and does not make her
  touch the site, she detours.
- The prediction is `Physics.queenStep`: the step, 5 collision passes and the rounding, with only the
  sites she can reach loaded.
- The detour plan: a heading turned from the straight line in 15-degree steps, 1-6 MOVEs on it, then the
  straight walk. The plan that touches the site in the fewest turns (within 25) wins, and its MOVEs go on
  over the next turns.
- Fleeing to a tower is left alone.

**Development** on seeds 10000-10499 only, each variant against v01 with the v01 mirror (500 maps):

| Variant | Changed maps | S | Note |
| --- | --- | --- | --- |
| trigger: the step gains < 1 towards the site; one detour step | 142 (28.4 %) | 0.498 | sliding along a site gains little too |
| trigger: the predicted position does not change | 11 (2.2 %) | 0.500 | the wedge still 4 turns: creeps make the queen wobble by a unit, and one detour step led back into the wedge |
| planner, steps < 5 count as standing, every BUILD | 324 (64.8 %) | 0.501 | fleeing to a tower moves little on purpose |
| planner only on the next site to take; plan kept on consecutive turns | 157 (31.4 %) | 0.506 | longest turn 29 ms |
| a step that ends touching the site counts as progress | 68 (13.6 %) | 0.507 | the queen at exactly r + 35 counted as stuck |
| `queenStep` loads only reachable sites | 68 (13.6 %) | 0.507 | same games, longest turn 3.7 ms |
| steps < 2 count as standing (**screened**) | 22 (4.4 %) | 0.500 | stall turns 9, all on BUILDs towards towers |

The step-5 variant also speeds up slow slides. It is a broad change, kept as a later idea.

**Tests** (Java 90 → 96):
- `RulesTest.queenStepPredictsTheRules`: `queenStep` lands where `Rules.resolve` puts a lone queen, over
  more than 1000 random walks on three maps.
- `MainBotTest`:
  - the two captured positions, as the exact input text seat 1 read
    (`src/test/resources/cr/bot/current/`): with UNSTICK=0 the bot sends the stalling BUILD and never
    arrives; with 1 it MOVEs and touches the site within 10 and 15 turns;
  - a free walk keeps the BUILD;
  - with no flag on, current plays v01's commands on 10 seeds, on both seats.
- `StallScanTest`: the whole games of seeds 10477 and 10394. Streaks of 43 and 17 turns without the flag,
  at most 2 with it.

**Screen** (P2, targeted-fix track, fresh block 0 = seeds 200000-201999;
`docs/data/exp-2026-10-30-unstick/`, hypothesis and commands written before the run):
- Direct, against v01, 2000 maps: S = 0.5046 (95 % CI 0.5018-0.5075), W/D/L 2002/33/1965. 146 of 2000 maps
  changed (7.3 %).
- Against `boss`, 500 maps: Δ = 0.0000 (CI −0.0028..0.0028).
- G0: no failure; longest turn 5.4 ms.
- Every gate passes. The lower bound would clear G1 of a strategy candidate too (context only).
- Mechanism on the block, 4000 games:
  - stall turns 739 → 53; streaks 144 → 49, the longest 25 → 2;
  - games with a 10+ streak 14 → 0 (5 of the 14 not won).
- After the screen only a comment of `MainBot` changed. 400 of 400 rerun games were identical.

Decision: UNSTICK passes P2 as a targeted fix. Under P2 it joins the local champion. Whether it becomes
the `current` default and v02 is frozen is the user's call, so the default stays 0 for now.

## 2026-10-30 — v02 frozen; the user sends it to the arena

The user asked for a commit and for v02 on the arena. Commit 0606c2c holds P2 and UNSTICK, still off.

- v02 = `cr.bot.v02.GreedyBot`, a copy of `MainBot` at 0606c2c (only the class name and the header differ).
  Its snapshot `versions/v02.properties` is v01's with UNSTICK=1.
- `Params.UNSTICK` now defaults to 1, so `current` plays as v02. `current?UNSTICK=0` plays as v01.
- Tests (Java 96 → 97):
  - `MainBotTest.withDefaultsCurrentPlaysAsV02`: current and v02 give identical replays on 8 seeds with
    detours, on both seats, against v01 and v02;
  - the v01 equivalence test now uses `current?UNSTICK=0`;
  - `BotFactoryTest` checks the v02 snapshot.
- P2 recommends an upload only when the local champion scores S ≥ 0.60 against the selected version on a
  final-evaluation block. v02 is at about 0.505, so the arena cannot show its gain (M ≈ 3). The user
  chose to test it there anyway; under P1 a decision needs two uploads.

**Final evaluation** (P2, final-evaluation block 0 = seeds 400000-401999, commit a3e48fc;
`docs/data/exp-2026-10-30-v02-eval/`):
- G0 passed; G1 v02 against v01 S = 0.5032 (CI 0.5005-0.5060, 110 of 2000 maps changed); G2 Δ = +0.0010
  against `boss`.
- G3 skipped (no `old`). The upload recommendation (S ≥ 0.60) is not met.
- Stall scan on the block:
  - v01: 464 stall turns, 15 games with 10+;
  - v02: 74 stall turns, 3 games with 10+.
- v02's three long stalls are early BUILDs to a mine where her own knight stands against the queen. The
  sites-only prediction sees a step, so UNSTICK does not fire. A later idea (PLAN): judge being stuck
  from the previous turn too.

**Artifact**: `./gradlew submit` from a3e48fc gives `527244968dbe…`.
- 64,230 chars, build `a2c71dbb`, config `173dd43b`; kept copy `replays/artifacts/52724496/Player.java`.
- procCheck against v01 (100 maps from 5000) and against `boss` (100 maps from 6000): 200/200 identical to
  current each, 0 timeouts, 0 kills, 0 extra/late/stderr lines. The longest first turn was 158.5/184.2 ms,
  the longest later turn 3.4/3.5 ms.
- The marker `TRAIN 10 2 12 7 1 13 11 11` repeats site 11, which has not been seen live. In the repo
  referee (`Referee.kt:178-189`) the per-site check comes first and warns at site 10 on turn 0. The
  duplicate check after it is a warning too. Upload 1 is the live check.

**Before the Submit**: the live entry 6824680 was saved at 09:32 (18.98, rank 651/2291, 60 battles,
`docs/data/arena-6824680-presubmit-2026-10-30.json`). It played no game after its placement, and all 60
games are stored (`replays/arena/v01/bronze/upload-03/games`, manifest `docs/data/arena-6824680-games-2026-10-29.json`).
The watcher still saw 60 battles at 09:55.

**The upload, by the agent with the user's explicit permission.** The user was on a phone and asked for
the upload without their help. In the desktop app's built-in browser they were signed in to CodinGame.
The user allowed, in words, swapping the code in the IDE's Play request for v02, checking it by sha256
and pressing Submit. This was a one-time permission; the standing rule stays that the user uploads.
- **Getting the text in:**
  - CG's page blocks requests to http addresses (CSP `connect-src data: https: wss:`), and the built-in
    browser opens no tab from page script. So the text came through `window.name`: a relay page on
    127.0.0.1 set it, the same tab then navigated to the IDE, and the page read it there.
  - On the IDE page its sha256 was `527244968dbe…`. `window.name` was cleared right after.
- **The editor:** Monaco ignores synthetic input: neither Ctrl+V nor a synthetic paste event changed it.
- **Play:** a page hook replaced the code in the IDE's own `TestSession/play` request (one field) with
  v02, and the IDE played against Princess Boss.
  - On turn 0 the bot printed `TRAIN 10 2 12 7 1 13 11 11`. The referee only warned `Cannot spawn from
    10: not a barracks` and the game went on: the first live repeated marker site, as `Referee.kt`
    predicted.
  - The play response was cut off in the tool output, so the boss's score was not read.
- **Checks:**
  - CG's saved IDE code (`TestSession/startTestSession`, `answer.code`) then had sha256 `527244968dbe…`.
  - After a reload the editor held it (1486 lines).
- **Submit:** the IDE's button is now labelled "Test in arena" (class `submit`); CG asked "You did not
  test your answer" and the agent confirmed. Submission 41598763 (`TestSession/submit`) at 09:58:49;
  the saved code is still `527244968dbe…`. Agent 6826276, Bronze, placement started: 10 battles queued.
- **Before the upload, the IDE's code was not the v01 artifact byte for byte:** 57,884 chars with the
  final newline replaced by a space (`}\n\n} `). That is upload 3's IDE text; the play matched
  `1e5d1a79` (`cgAttribute` SAME 60/60) and the difference is whitespace.

## 2026-10-30 — v02 upload 1 placed 17.23; P1 asks for upload 2

**Placement** (agent 6826276, Bronze; `docs/data/arena-6826276-placement-2026-10-30.json`):
- Followed by snapshots every 3 minutes, every minute from 85 %. The first 10 games were done by
  10:00:46 (4 wins, 9.02).
- Then CG scheduled no battle until about 10:27. The user thought of re-submitting; the 10 games showed
  nothing wrong (marker in all, no referee removal of v02), so they waited, and the games resumed.
- Complete at 12:50:07: score **17.23**, rank 891/2289, 60 games, 37 wins (seat 0: 19 of 30, seat 1: 18
  of 30).
- One win is an opponent's turn-0 timeout (913406622, score −1). v02 was never removed.

**Which code played** (manifest `docs/data/arena-6826276-games-2026-10-30.json`):
- cgValidate: 59/60 games, every one of 5,983 turns matches, warnings exact 1164/1164.
  - The repeated-site marker's turn-0 warning (`Cannot spawn from 10`) is matched.
  - The one mismatch is the winner of game 913398184: both queens died on turn 38 (0:0), and CG ranked
    player 0 first while the simulator calls a draw. That is the third known tie game, and CG put
    player 0 first in all three (`docs/rules/inferred.md`).
- `cgAttribute` against the kept copy `replays/artifacts/52724496/Player.java`: SAME in 60/60, 5,983
  turns, marker `a2c71dbb` in 60/60.
- Control, in-process v01: DIFF in 2 of 60 (913407360 from turn 20, 913424791 from turn 167). UNSTICK
  changed the play in only those two games.
- The first manifest run also merged the battle lists saved before the Submit. Those hold 6824680's
  games, so it listed 60 failures ("agent 6826276 not among the players"). It was rerun with the new
  agent's lists only (10:01 on): 60 games, 0 failures.

**P1** (`python -I tools/arena_compare.py --candidate v02 --selected v01`, registry entry v02 upload 1):
- v02 upload 1: 17.23, win rate 61.7 %, opponents' median 16.02, performance 16.75 ± 0.43 (logistic scale
  refitted to 1.36).
- v01: mean 17.77, pooled performance 17.92 ± 0.24. M = 3.01 (pooled over v01 only).
- Verdict: **upload the candidate again**. Upload 1 is 0.54 below the selected mean, far from early
  rollback (2M = 6.03). A decision needs upload 2.
- Context: v02 played as v01 in 58 of 60 games, so the gap in score and rating against v01's uploads is
  placement noise. It is one more sample of the spread between placements of near-identical code.

Local against arena (`docs/local-screen.md`): v02 locally S 0.5032 against v01 (evaluation block 0);
arena upload 1 17.23 against v01's mean 17.77, P1 pending.

## 2026-10-30 — v02 upload 2 placed 18.40; P1: not clearly worse, v02 selected

The user allowed the re-upload ("Да" to re-uploading the same artifact in the IDE).
- Before the Submit, 6826276 was saved at 13:11:22 (17.23, rank 891, 60 battles, all already in its
  manifest; `docs/data/arena-6826276-presubmit-2026-10-30.json`).
- The IDE still held v02: its saved code had sha256 `527244968dbe…`, and after a reload the editor showed
  1486 lines. No code swap was needed.
- "Test in arena", then Yes: submission 41599649 at 13:12:18, agent 6827094.

**Placement** (`docs/data/arena-6827094-placement-2026-10-30.json`, followed as before):
- Complete at 15:16:06: score **18.40**, rank 715/2289, 60 games.
- 36 wins by CG ranks (seat 0: 19 of 26, seat 1: 17 of 34). One of them is game 913453290, 50:50 HP at
  turn 250, where CG ranked player 0 (v02) first; the battle list counts 35.
- Two wins are opponents' turn-0 timeouts (913449112, 913469680). v02 was never removed.

**Which code played** (manifest `docs/data/arena-6827094-games-2026-10-30.json`, 0 failures):
- cgValidate: 59/60, all 7,084 turns, warnings exact 1101/1101. The one mismatch is the winner of the
  tie game 913453290: the fourth known tie, and the fourth ranked player 0 first (`docs/rules/inferred.md`).
- `cgAttribute` against `replays/artifacts/52724496/Player.java`: SAME 60/60, 7,084 turns, marker
  `a2c71dbb` 60/60.
- Control, in-process v01: DIFF in 4 of 60. UNSTICK changed the play in games 913452154 (turn 61),
  913453290 (turn 167), 913457400 (turn 64) and 913463667 (turn 88).

**P1** (`python -I tools/arena_compare.py --candidate v02 --selected v01`, logistic scale 1.35):

| label | uploads | placement | mean | SD | pooled performance |
| --- | --- | --- | --- | --- | --- |
| v01 | 3 | 18.24, 16.08, 18.98 | 17.77 | 1.51 | 17.92 ± 0.23 (180 games) |
| v02 | 2 | 17.23, 18.40 | 17.81 | 0.83 | 17.68 ± 0.29 (120 games) |

- Noise: pooled SD 1.32 on 3 df, **M = 2.64** (95 % interval about 1.5-9.8; provisional).
- Verdict: **not clearly worse**. The mean is +0.05 against −M = −2.64, and the pooled rating −0.24
  against −2 SE = −0.75.
- Under P1, v02 becomes the selected version. Its Bronze baseline is these two uploads (mean 17.81).
- This shows no gain. v02 played as v01 in 58 and 56 of its 60 games, and the arena cannot see a fix of
  this size: its two placements are in effect two more samples of v01's noise.
- Rollback artifact: a clean export of a3e48fc rebuilds `527244968dbe…` byte for byte (`./gradlew
  submit`, 2026-10-30). The kept copy is `replays/artifacts/52724496/Player.java`.

## 2026-10-30 — study: we lose for lack of early towers

The user chose to study the stronger players' play and our losses (`docs/data/study-2026-10-30/`).
- **Tool:** `cr.tools.CgStudy` (`./gradlew cgStudy`) replays recorded games through `Rules` and samples
  per-player features.
- **Data:** our 300 placement games, 138 games of `replays/cg2` and 88 Legend games.

Findings:
- **Towers.** We build one knight barracks on turn 1 and towers only after income 10: first tower at a
  median turn of 31, most towers 2. Our opponents, top-Bronze, Silver, Gold and Legend players build
  their first tower around turn 15-19 and hold 3-5.
- **Our towers and our results.** By our towers at turn 50 we win 32 % (0 towers, 72 games), 59 % (1)
  and 83 % (2). By the opponent's towers at turn 50 our win rate falls from 89 % (0) to 48 % (3+).
- **Losses.** 105 of 124 are a killed queen, at a median turn of 80. In losses our queen has 22 HP by
  turn 100, in wins 41.

**Development test** (pool 100000-100499, existing parameters):
- **Against v02:** `INCOME_TARGET=2,MAX_TOWERS=6` 0.797 ± 0.028, `INCOME_TARGET=3,MAX_TOWERS=8` 0.782.
  Lowering only the income target gives 0.670 (target 4) and 0.525 (target 8); raising only the tower
  cap gives 0.506.
- **The same arms, Δ against v02 on the same maps:**
  - v01 with 2 barracks: +13 to +14 pp;
  - a tower-heavy v01: +35 to +44 pp;
  - 2 barracks with income target 4: +24 pp.
- **`boss`:** 0.98-0.99 against 0.92.
- **Caveats:**
  - no local opponent uses giants, which break towers (12 % of v01's arena opponents build them);
  - `old` is still missing;
  - twelve arms shared the development block (a winner's curse).

The candidates are proposed to the user (early towers first).

## 2026-10-30 — early towers pass P2 (S 0.80-0.81 against v02); v03 frozen

The user chose to screen `INCOME_TARGET=3,MAX_TOWERS=8` alone (one arm, so no replication). The
hypothesis and gates were written before the run (`docs/data/exp-2026-10-30-towers/README.md`).
- **Screen** on block 1 (seeds 202000-203999), control v02:
  - G0 passed;
  - G1: S = 0.7969 (CI 0.7834-0.8103), W/D/L 3170/35/795;
  - G2: `boss` 0.993 against v02's 0.916, Δ +7.7 pp;
  - G3 skipped (no `old`).
  - The development estimate on 500 maps was 0.782, so no winner's curse shows. Games against v02 last
    226 turns on average.
- **Final evaluation** on evaluation block 1 (402000-403999):
  - S = 0.8146 (CI 0.8015-0.8278), W/D/L 3243/31/726, both seats won (1692 and 1551 of 2000);
  - `boss` 0.991 against 0.943;
  - G0 passed.
  - The upload recommendation S ≥ 0.60 is met: about +2 rating points against v02 head-to-head at the
    arena's logistic scale, which is not the field.
- **v03 frozen** as the local champion:
  - `cr.bot.v03.GreedyBot` is a copy of `MainBot`; `versions/v03.properties` has INCOME_TARGET=3 and
    MAX_TOWERS=8, and these are the `Params` defaults now.
  - Tests pin v01's and v02's parameters where they test those versions: `MainBotTest`, `StallScanTest`,
    and `CgAttributeTest`, which builds its artifact with v01's parameters.
  - `MainBotTest.withDefaultsCurrentPlaysAsV03` checks that current plays as v03. Java tests 97 → 98.
- **Not covered locally:** giants against towers. No local opponent uses them; 12 % of the arena
  opponents build them.

## 2026-10-30 — v03 upload 1 placed 23.25 (+5.4 over v02)

The user chose to commit and upload v03 (option "а": commit, save the live entry, swap the code in the
IDE's Play request, check sha256, submit, follow).
- **Before the upload:**
  - commit 095d1eb; a clean export rebuilds `d6266d41…` byte for byte;
  - 6827094 saved at 16:41:06 (18.40, rank 715, all 60 games in its manifest,
    `docs/data/arena-6827094-presubmit-2026-10-30.json`).
- **In the built-in browser:**
  - the v03 text reached the IDE page through `window.name` from the relay page, sha256 `d6266d41…`, and
    `window.name` was cleared;
  - the hook swapped it into `TestSession/play`. The IDE game against Princess Boss printed `TRAIN 12 13
    1 15 3 13 3 3` on turn 0 and drew only `Cannot spawn from 12: not a barracks`;
  - CG's saved code was `d6266d41…`, and after a reload the editor held `INCOME_TARGET = 3`;
  - "Test in arena", then Yes: submission 41600876, agent 6827580, created 16:43:22.
- **Placement** (`docs/data/arena-6827580-placement-2026-10-30.json`): complete at 18:46:52, score
  **23.25**, rank 240/2290.
  - 60 games, 37 wins (seat 0: 25 of 36, seat 1: 12 of 24). One win is an opponent's timeout on turn 115.
  - The opponents were much stronger as v03 climbed: their median score was 23.07, against 16-18.5 for
    the earlier uploads. Games lasted 160.5 turns at the median.
- **Which code played** (manifest `docs/data/arena-6827580-games-2026-10-30.json`, 0 failures):
  - cgValidate: 58/60, all 10,194 turns, warnings exact 1641/1641. Two mismatches:
    - the tie 913522461 (50:50 at turn 250, player 0, the opponent, ranked first);
    - the opponent's mid-game timeout in 913520691, where CG scored our queen 52 and the simulator 53
      (`docs/rules/inferred.md`, items 1-2).
  - `cgAttribute` against `replays/artifacts/d6266d41/Player.java`: SAME 60/60, marker `cd1f3d33` 60/60.
  - In-process v02 differs in all 60.
- **P1** (`python -I tools/arena_compare.py --candidate v03 --selected v02`):
  - v03 upload 1: 23.25, performance rating 23.25 ± 0.43;
  - v02: mean 17.81, rating 17.68 ± 0.30.
  - Verdict: **upload the candidate again**; a decision needs upload 2. Upload 1 is +5.44 above v02's
    mean, twice M (2.64).
- **Local against arena:** S 0.815 against v02 locally (about +2 rating points head-to-head) and +5.4
  placement points on the arena. The field gained more than the head-to-head suggested.
- **The gap to the boss** (above about 27.1) shrinks from about 9.3 to about 3.9 points.

## 2026-10-30 — v03 upload 2 placed 20.67; P1: v03 selected (+4.15 over v02)

The user allowed the re-upload ("Да").
- 6827580 was saved at 18:52:57 (23.25, rank 240, all 60 games in its manifest;
  `docs/data/arena-6827580-presubmit-2026-10-30.json`).
- The IDE held v03: saved code `d6266d41…`, and after a reload the editor had `INCOME_TARGET = 3`.
- "Test in arena", then Yes: submission 41601594, agent 6828013, created 18:53:45.

**Placement** (`docs/data/arena-6828013-placement-2026-10-30.json`):
- Complete at 19:31:43, after only 38 minutes: score **20.67**, rank 428/2290.
- 60 games, 39 wins (seat 0: 25 of 34, seat 1: 14 of 26). The opponents' median was 19.48 (23.07 for
  upload 1).
- No removed player and no tie.

**Which code played** (manifest `docs/data/arena-6828013-games-2026-10-30.json`, 0 failures):
- cgValidate: 60/60 games, all 8,286 turns, warnings exact 1509/1509, no mismatch.
- `cgAttribute` against `replays/artifacts/d6266d41/Player.java`: SAME 60/60, marker `cd1f3d33` 60/60.
- In-process v02 differs in all 60.

**P1** (`python -I tools/arena_compare.py --candidate v03 --selected v02`, logistic scale 1.37):

| label | uploads | placement | mean | SD | pooled performance |
| --- | --- | --- | --- | --- | --- |
| v02 | 2 | 17.23, 18.40 | 17.81 | 0.83 | 17.68 ± 0.30 |
| v03 | 2 | 23.25, 20.67 | 21.96 | 1.82 | 21.75 ± 0.34 |

- Verdict: **not clearly worse**: the mean is +4.15 against −M, and the rating +4.06 against −2 SE.
  v03 becomes the selected version, with its Bronze baseline these two uploads (mean 21.96).
- P1 makes no claim of superiority. Still, both measures put v03 far above v02: the ratings differ by
  4.06 with an SE of the difference of about 0.45. The local screen predicted this direction.
- Noise over v01 (3), v02 (2) and v03 (2): pooled SD 1.46 on 4 df, **M = 2.92** (95 % interval about
  1.75-8.4; provisional). v03's two placements differ by 2.58 points.
- Rollback artifact: commit 095d1eb rebuilds `d6266d41…` byte for byte (clean export, 2026-10-30). The
  kept copy is `replays/artifacts/d6266d41/Player.java`.
- The gap to the boss (above about 27.1): about 5.1 points from v03's mean, about 3.9 from its better
  placement.

## 2026-10-30 — records: a summary for the user, one place per fact

The user found the commits after an upload or an experiment too long and chose to keep a short summary
for themselves apart from the agents' records. An upload commit had 3,400-3,800 lines: about 97 %
pretty-printed JSON evidence, plus 100-130 lines of text over 8-9 files that repeated the same numbers.
- `docs/SUMMARY.md`, in Russian: the state now, then 3-5 lines per decision, without hashes or ids.
- One place per fact (`.ai/project.md`, row "Записи после загрузки, эксперимента или решения"): uploads
  in `docs/BOTS.md` and `docs/data/arena-uploads.json`, P1 and M in `docs/arena-uploads.md`, the work and
  its evidence in this log, `docs/STATUS.md` the current state only, `docs/PLAN.md` ticks with pointers.
- Removed duplicates: the history of replaced agents in STATUS; the current-state section of
  `.ai/project.md` (10.6 KB that every session loaded through `AGENTS.md`) and its rows that changed with
  each upload (upload lists, M history, rollback artifacts, tie games); numbers in PLAN items and in
  `docs/local-screen.md`. The old texts: `git show 60f0b59:docs/STATUS.md`, `git show 60f0b59:.ai/project.md`.
- Check: of the 194 numbers, ids, hashes, times and paths in the removed lines, 192 appear in the
  remaining docs. The snapshot of 3315948 went into its BOTS row; `presubmit-*` is a pattern whose files
  PLAN names. The JSON evidence keeps its format (one value per line).

## 2026-10-30 — the bot architecture: the HTML page only

The user kept `docs/bot-architecture.html` (Russian, with diagrams) as the only description of the bot
and dropped its English twin `docs/bot-architecture.md` (`git show 148fa07:docs/bot-architecture.md`).
What only the Markdown had moved into the page: the UNSTICK and version-reproduction test names, the
`Params` snapshot path, the SLOW threshold (limit minus 10 ms), the last seen site values being kept,
and two UNSTICK cases (already touching the site; builds on a touched site left alone). Turn times stay
where they were: the 2026-10-28 process run in this log, the procCheck maxima per artifact in
`docs/BOTS.md`. Pointers changed in `.ai/project.md` and `docs/BOTS.md`.

## 2026-10-31 — arena replay directories and automatic download destinations

The user chose version → league → upload and authorized moving existing captures and updating the
downloaders. Before changes: `d44a016257ce0c3a2629e299a77fb9c5a9e6d7da`, clean working tree.
The layout and commands now live in `docs/arena-uploads.md`, Replay storage; the registry remains
the source of upload identity. No bot, simulator or artifact changed, and no platform request was made.

- Moved every file in the old `replays/cg/arena-*` directories, with SHA-256 checks before and after;
  removed only the emptied directories. Compact inventory hashes, mapping and exceptions:
  `docs/data/arena-layout-2026-10-31.json`. The one-off local preflight/move script and detailed plan
  are `build/migrate_arena.py` and `build/arena-migration-before.json` (ignored).
- Some historical pre-submit captures were filed under the next upload even though the responses
  still named its predecessor. Reassigned these by the actual agent in the raw response, preserving
  the bytes; the mapping records every exception. Also corrected the v03 upload-2 placement report's
  existing snapshots-directory typo, which had pointed at v02 upload 2.
- Added a manifest and `legacyUploads` entry for the pre-project bot. It stays outside P1 comparisons.
  Updated manifest paths and active callers, including the real-replay test fixture and PV1 reader.
  Archived inference scripts and feature CSV bytes retain their historical paths; their READMEs point
  to the mapping. Project commands were regenerated from `.ai/project.md` using the locked local kit.
- Downloaders resolve directories through the registry, merge saved lists/cache/manifest IDs and
  keep failed completed-game IDs for retry. They preserve conflicting markers under `unknown`,
  preserve rejected list responses outside automatic discovery, and route snapshots by the observed
  agent. A replacement agent cannot overwrite an existing predecessor's compact snapshot.

Validation:
- `python -B -I tools/arena_games.py <agent> --offline --manifest build/arena-layout-check-<agent>.json`
  for every registered and legacy upload: all saved games recovered, zero failures, original
  per-game records unchanged (the oldest manifest's absent marker fields compare as null).
- All files checked against the pre-move SHA-256 inventory; all recorded saved-list paths resolve.
- `python -B -I tools/arena_compare.py --candidate v03 --selected v02 --out build/arena-compare-after-layout.json`:
  complete JSON report identical to `build/arena-compare-before-layout.json`.
- `python -B -I docs/data/pv1-2026-10-30/pv1.py`: all output lines identical to the pre-move run and
  the preserved `pv1.txt`.
- `./gradlew.bat test --tests cr.tools.CgAttributeTest`: all eight tests passed, none skipped;
  the relocated real replay is still exercised. Full simulator/strength runs were unnecessary:
  executable game behavior and replay bytes did not change.
- Python downloader regressions: `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`: all 44 passed;
  cover empty live lists, recovery after failed download, absent markers, conflicting markers,
  rejected responses followed by a successful retry, unknown/promoted agents and snapshot preservation.
- `python -B -I .ai/sync.py sync . --source ../cg-agent-kit`, its `check` command and `git diff --check` passed.

Follow-up at the user's request: moved the three `tools/test_*.py` files into `tools/tests`,
adjusted their imports for `python -I` and updated discovery commands. All 44 tests passed with
`python -B -I -m unittest discover -s tools/tests -p "test_*.py"`. The first sandboxed run could not
access its default temporary directories; the successful run set TEMP and TMP to `build/test-tmp`
for that process only. No test behavior changed.

## 2026-10-31 — arena dashboard and recorded replay viewer

Implemented the user's first stage: overview, opponents, filtered games and replay navigation
within the same selection. Before changes: `902a3d029d415b2c30711b534286f2d449da78a3`, clean tree.
Usage, data semantics and limitations are maintained in `docs/visualizer.md`.

The catalog reads the upload registry and manifests; an individual raw replay is loaded on demand
through `/api/replay`. `CgViewReplay` decodes recorded SDK entities and tooltips without running a bot
or simulator. Local replay links remain supported. URL state preserves filters, ordering, page,
game and turn; returning from a game restores the list's scroll position. The server stays on
loopback and rejects paths outside the repository. Updated the launcher to use the Gradle runtime
classpath and regenerated project instructions from the locked local kit.

Validation:
- `node --test visualizer/tests/catalog.test.mjs`: 6 passed. Includes real manifests, rank-based
  outcomes, equal scores, disqualifications, league/legacy separation, opponent filters and partial data.
- `./gradlew.bat test --tests cr.tools.CgViewReplayTest --tests cr.tools.ServeTest`: 4 passed,
  none skipped. All 430 saved arena games decoded with no ownership warnings; commands and outcomes
  matched their sources, including 7 disqualifications and 3 equal-score games. Synthetic fixtures
  exercise building ownership changes, deaths, training, missing commands and local JSON handling;
  HTTP checks cover MIME types, missing files and path containment.
- Browser checks at 1440 px and 390 px: overview, opponent drilldown, empty search, combined
  loss/side filters, next/previous replay, list pagination, direct local playback, seeking and reload.
  Returning from game 31 of a 420-game selection restored page 2 and its scroll position.
  Simulated missing manifest, missing registry and missing raw replay retained usable navigation
  and explicit error/partial-data messages. A persisted pagehide/pageshow event check confirmed
  playback controls remain active after the lifecycle cleanup fix.
- Syntax and whitespace checks passed. Local QA captures are ignored under `build/`; browser
  automation output is ignored under `.playwright-mcp/`.

No platform requests, replay-byte changes, bot changes or simulator changes. Strength benchmarks
and full simulator validation were not run because this change only reads existing recorded games.

## 2026-10-31 — v03 upload 3 (the user's re-submit) placed 23.37

The user re-submitted v03 at 01:07 and asked for its games. Before changes: 2cb1007, clean tree.

- **The replaced entry 6828013 was not saved before the re-submit.** Afterwards,
  `python -B -I tools/arena_games.py 6828013 --manifest build/arena-6828013-recheck-2026-10-31.json`
  found its live list empty and all 60 placement games stored (marker `cd1f3d33` in 60).
- **The new agent.** `python -B -I tools/arena_snapshot.py 6828013 aabzac bronze build/arena-probe-2026-10-31.json`
  followed the pseudo to agent 6829912 (submission 41603803, created 01:07:26).
  - At 02:13:37 the placement was complete: score **23.37**, rank 233/2289, 60 battles, 38 wins.
  - The leaderboard last updated the score at 02:06:47.
  - The raw responses stay in `replays/arena/unknown/bronze/agent-6829912/snapshots`, where the
    downloader finds them. The summary is `docs/data/arena-6829912-placement-2026-10-31.json`.
- **Registered** as v03 upload 3, then `python -B -I tools/arena_games.py 6829912`: 60 games, 0 failures,
  marker `cd1f3d33` in all 60, no tie. Manifest `docs/data/arena-6829912-games-2026-10-31.json`. Games
  lasted 154.5 turns at the median, and 18 of 60 reached the limit.
- **Which code played** (logs in `replays/arena/v03/bronze/upload-03/checks/`):
  - `./gradlew cgValidate -Preplays=replays/arena/v03/bronze/upload-03/games`: 60/60, 10,047 turns,
    warnings exact 2907/2907, no mismatch;
  - `./gradlew cgAttribute -Preplays=replays/arena/v03/bronze/upload-03/games -Pagent=6829912
    -Pbot=file:replays/artifacts/d6266d41/Player.java`: SAME 60/60.
- **Opponent timeouts.** Two wins are opponents' timeouts on turns 223 (913807642) and 86 (913829899).
  The simulator's final scores match CG's in both (`docs/rules/inferred.md`, item 2).
- **P1.** `python -B -I tools/arena_compare.py --candidate v03 --selected v02 --out build/arena-compare-2026-10-31.json`
  (scale 1.30):
  - v03: mean 22.43 (SD 1.53), pooled rating 22.35 ± 0.26; the decision of 2026-10-30 stands;
  - M = 2.81 on 5 df;
  - v03's three ratings spread far beyond their standard errors (Cochran's Q 40.3 on 2 df);
  - details in `docs/arena-uploads.md`.
- The gap to the boss is about 4.7 points.
- **A test pinned the corpus size.** `visualizer/tests/catalog.test.mjs` expected 430 games, so every new
  upload broke it. It now takes the expected counts from the registry's manifests and pins only v03's
  first two uploads (60 games each, 37 and 39 wins).
- **Checks:**
  - `node --test visualizer/tests/catalog.test.mjs`: 6 passed;
  - `./gradlew test --tests cr.tools.CgViewReplayTest --tests cr.tools.ServeTest`: 4 passed, none
    skipped; the decoder read all 490 saved games;
  - `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`: 44 passed.

## 2026-10-31 — compact dashboard and replay layout

The user requested less empty space, smaller player cards with prominent nicknames, and desktop
views that fit the window with scrolling inside long blocks. Starting revision: `5f524ba`, clean tree.

Replay controls and the board now share the main column; the sidebar combines player cards,
commands, object details and recorded messages. Removed nickname repetition from the heading.
The canvas fits its available rectangle while preserving its actual aspect ratio for hit-testing;
its ResizeObserver is disconnected on disposal. Long commands/messages and the sidebar scroll
independently, including by keyboard without triggering replay shortcuts.

The desktop dashboard uses denser filters and three overview panels; tables scroll internally with
sticky headers. History now preserves each named panel's scroll position. Narrow screens retain
the document flow. Usage remains in `docs/visualizer.md`.

Validation:
- Browser: replay fits without document overflow at 1512×742, 1366×768, 1100×650 and 900×600.
  All three dashboard tabs fit at 1366×768 and 1100×650; 390×844 mobile has no horizontal page overflow.
- Seeking, keyboard steps, playback of a local replay and canvas object selection work after resizing.
  From page 2, game 39 of the project selection, next-game then back restored the table at scrollTop 400.
- Injected long nickname, TRAIN, summary and expanded warnings stayed in scrollable sidebar blocks.
  Missing-manifest and empty-filter views remained usable within the desktop window.
- `node --test visualizer/tests/catalog.test.mjs`: 6 passed; syntax checks for changed JavaScript and
  `git diff --check` passed. No backend, simulator or strength checks: executable game behavior and
  replay decoding are unchanged. Reused the already running local server; no server process started.

Follow-up: replaced playback/pause and previous/next-turn text with inline SVG icons and hover
shortcuts; accessible button names remain. Browser checks confirmed icon/state toggling, stepping,
the disabled start boundary and mobile width. JavaScript syntax and diff whitespace checks passed.


## 2026-10-31 — same-site final approach, compared with v03

Hypothesis: change only the final landing point at the already selected empty site, keeping its
construction turn and favoring the same predicted next site by integer walking turns. Candidate
`current?APPROACH=1`, control frozen v03; default remains 0. No referee or harness change.

One implementation was frozen before development, then tested under the P2 strategy gates on a
reserved fresh screen block. G0–G2 pass; G3 is skipped because the old source is absent. The task's
predeclared scope defers adoption/freeze of a new champion; selected/default v03 is unchanged.
No final-evaluation block or arena upload was run. Numerical results, exact commands, seeds,
source patch/inventory, timing, packaging check and caveats have one home:
`docs/data/exp-2026-10-31-approach/README.md` and its JSON evidence. Raw records, logs and source
archive are in `replays/bench/exp-2026-10-31-approach/`. The initial selected build directory was
restored after checking the candidate; retained artifact identities are in `docs/BOTS.md`.

Validation covers contact/build timing, the complete fixture mine-upgrade phase, safety fallbacks,
unchanged training and observations, default-v03 equivalence, snapshots and single-file merging.
Two local replays illustrate the approach. No simulation revalidation: the engine is unchanged.


## 2026-10-31 — preserved submissions moved out of replays

The user requested a clearer location for saved bot builds. Canonical retained submission sources
now live under the root `artifacts/`; their purpose and identity catalog remain in `docs/BOTS.md`.
The old-to-new mapping and exact per-file SHA-256/size inventory are recorded in
`docs/data/artifacts-layout-2026-10-31.json`. All five files moved byte-for-byte; no duplicate old
canonical directory remains. `.gitignore` continues to exclude these local source copies.

Updated active paths in the upload registry, procedure, project rules and experiment kept-copy
locators. The project instructions were regenerated with
`python -B -I .ai/sync.py sync . --source ../cg-agent-kit` at the same locked kit revision.
No executable code has a hardcoded dependency on the old directory: `cgAttribute` accepts a
`file:<path>` argument. Historical commands in this log, captured placement command/stdout records
and hashed experiment archives retain their original text; apply the mapping when replaying an old
command. Experiment-local build backups stay with their evidence.

Checks: all saved source hashes/sizes and current literal file references verified; edited JSON is
unchanged except for path replacements (allowing Git checkout line endings); historical placement
records unchanged; all five files ignored by Git; synchronizer `check` and `git diff --check` passed.
No build or games rerun: executable sources, artifact bytes and bot behavior are unchanged.


## 2026-10-31 — local games in the visualizer

Starting revision: `a6b3df70ce304bc5d4df9febd24072884fbcb2e4`; the preceding artifact-directory
move was uncommitted and retained. The user chose ordered bot-pair folders for local replay storage.
Usage, supported choices, seed range, persistence and runtime limitations have one home in
`docs/visualizer.md`, section «Локальные игры».

Added a local page with version selection, side swap, seed input, launch status, filtered history
and replay navigation. `Serve` delegates the allowlisted local APIs to `LocalGames`, using the
existing in-process `Referee`. Replays are written atomically and include effective parameters,
outcome/errors, frames and a server-runtime snapshot. History is read from saved files, skipping
frame payloads; malformed entries produce warnings. Changed compiled classes require restarting
the server. The snapshot describes the running build; it is not a source-code attestation.
POST validation bounds input and checks loopback authority/origin; one game runs at a time.

Validation (JDK 17, Windows):
- `node --test visualizer/tests/catalog.test.mjs visualizer/tests/local.test.mjs`: 10 passed.
- `./gradlew.bat test --tests cr.tools.CgViewReplayTest --tests cr.tools.ServeTest --tests cr.tools.LocalGamesTest`:
  replay decoding and existing server checks passed. Initial failures exposed JSON null metadata
  lost by response serialization (fixed) and Windows junction cleanup in the new test (fixed).
  Final `./gradlew.bat test --tests cr.tools.LocalGamesTest`: all 5 passed, none skipped. Across
  the final runs all 9 relevant Java checks passed, including real launch/save/reload and junction
  containment; no production changes followed those checks.
- Browser on a preview server: three actual launches on development seeds 110002/110003, including
  swapped sides. Saved replay playback, turn stepping, next-game/back, filtering and browser reload
  work. A completed launch does not redirect after leaving for the arena; launching outside the
  history filter makes the new game accessible. Arena loss-filter selection survives playback/back.
- Desktop 1366×768 and 1100×650 fit without document overflow; long history scrolls inside its
  panel. Mobile 390×844 has no horizontal overflow. Injected bot-error metadata is visible in the
  player; no browser console errors. JavaScript syntax and diff whitespace checks passed.
- Stopped the preview server and restarted the identified project server on port 8765; the local
  page lists all three saved matches after restart. Regenerated project instructions with the
  pinned kit; synchronizer `check` passed. The selected `build/submit/Player.java` hash is unchanged.

No bot, simulator, referee, version-parameter or submission-artifact changes. These were interface
and persistence checks, not strength measurements; no comparison series or arena upload was run.

Follow-up at the user's request: removed the UUID from new local replay filenames. UTC timestamp
with milliseconds and seed form the usual name; a short counter is added only on collision.
Temporary writes own a separate unique `.part` file, and publication never replaces an earlier
replay. Existing replay names remain usable. `./gradlew.bat test --tests cr.tools.LocalGamesTest`:
6 passed, including forced same-timestamp/same-seed preservation. Project sync/check passed.

Visualizer follow-up: investigated command-target lines for APPROACH. MOVE endpoints already used
recorded coordinates and the previous queen position; BUILD correctly used the site's centre.
The reached MOVE marker was hidden under the current queen. Added an outer dashed MOVE ring and
label drawn after units, plus a checkbox tooltip explaining frame timing and command targets.
Browser check on saved seed 24203, frame 37: line (1672,578) → (1681,545), exactly the recorded
command; the new ring remains visible around the queen at the endpoint. Previous frame is BUILD 5;
turn stepping and hiding all target marks work. Screenshot inspected; JavaScript syntax and diff
checks passed. No gameplay/backend changes or new matches.

The user queued broader queen-route planning as future work before committing the current tooling
changes. Scope and evaluation pointer are in `docs/PLAN.md`, phase 3; no route-planner code or
strategy changes were made for this decision.


## 2026-10-31 — show the next recorded command in the player

Starting from clean `6ef9309`, changed command targets to use the next frame's recorded commands,
originating from the current queen positions. This matches both local and CG frame semantics.
Cards retain the current frame's commands as primary text, with the upcoming commands below in
gray. At the initial state, current commands say «Начальное состояние»; at the last frame, the
upcoming row says «Конец записи» and targets disappear. Frame summaries stay with their recorded
state and explicitly name the completed turn. Targets default to enabled; the field background
is muted green with a subdued grid.

Browser validation compared actual canvas line endpoints and sidebar text with recorded data:
local seed 110002 at frames 0, 52, 53 and 250; CG game 913838775 at frames 0, 5 and 104. Checked
default visibility, checkbox hiding, stepping and playback/pause. Inspected the screenshot at
1512×820. JavaScript syntax and diff checks passed. No backend/build, simulation or new match run;
this changes only the presentation of existing recordings.

Follow-up checks cover both command rows on local seed 1000 at frames 0, 46, 47 and 250 and CG
game 913838775 frame 5. Inspected the lighter field at 1512×820; desktop 1100×650 still has no
document overflow and mobile 390×844 has no horizontal overflow.

Investigated the apparently distant MOVE in seed 1000 at frame 46: (613,361) targets (666,534),
about 181 units away, but the next recorded queen position is (629,418), about 59 units travelled,
and frame 48 builds tower #20. The target is APPROACH's 120-degree sample around site #20, not an
UNSTICK detour. Static geometry predicts 2 walking turns to the next site #4 instead of 3 from
the ordinary approach. MOVE coordinates specify direction/target, not the next frame's position.
`ApproachPlanner` explicitly simulates each candidate with `queenStep` and rejects it unless the
predicted landing touches only the original site; the sample coordinate itself need not be
reachable in one turn. Prediction includes speed, static-site collisions and rounding; nearby
unit/spawn guards limit, but do not remove, uncertainty from dynamic interactions.

Final palette: muted green field `#48634f`, subtle grid and light side-colored targets/labels.
Tower zones have translucent fills and thicker, higher-opacity outlines. All zone fills precede
all outlines, keeping overlapping zones from washing out another tower's boundary. Inspected
seed-1000 frame 46 with multiple intersecting ranges at 1512×820 and 1100×650; range toggling
works and the compact view has no page overflow. Syntax/diff checks passed.

Playback speeds now read 0.5x, 1x, 2x, 5x, 10x and 20x, retaining the old normal interval of
250 ms as 1x. The visible speed label is removed; its accessible name and tooltip remain.
During playback, onTurn/history updates are coalesced to 250 ms; pause, manual seeks and the final
frame report the exact turn immediately. Disposal suppresses notifications to preserve navigation.
Browser validation checked all six configured intervals, changes during playback, default 1x,
pause/seek/end URL accuracy and leaving an active player. A 250-turn replay at 20x made 13 history
updates and ended at the correct turn. No new games or backend changes; syntax/diff checks passed.

## 2026-10-31 — session visualizer changes isolated from strategy

Created `codex/visualizer-session` from master `2864cb8`. Extracted only the UI, local-game
API/persistence, tests and documentation from session commits `5dcd0fe` and `d162359`.
This includes independent current flags, canonical saved configurations and history filters,
enabled-only labels, and the predicted/recorded queen circles for MOVE. Bot, simulator,
referee and version parameter files are identical to master; strategy experiment records
were not transferred. The source queen-routing branch and its running server were preserved.

The sole adaptation is the server flag catalog: intersect the explicit UI allowlist with
parameters present in this build. Master provides UNSTICK and APPROACH; ROUTE is optional
and is not offered or accepted without the implementation. Historical recorded ROUTE flags
remain readable. UI tests cover stale URL/settings cleanup without rewriting saved history.

Validation in the isolated checkout:
- `node --test visualizer/tests/catalog.test.mjs visualizer/tests/local.test.mjs visualizer/tests/player.test.mjs`:
  18 passed.
- `./gradlew.bat test --tests cr.tools.CgViewReplayTest --tests cr.tools.ServeTest --tests cr.tools.LocalGamesTest`:
  12 passed, one optional corpus test skipped because this checkout has no ignored arena corpus.
- Offline pinned-kit sync/check and `git diff --check` passed. No bot strength comparison.


## 2026-11-01 — queen routes, steps 0 and 1: LegScan and the ROUTE=1 planner (P2 screen passed)

The task from the study session (`docs/data/study-2026-11-01-queen-routes/README.md`, plan steps 0
and 1): a tool that measures where the queen's walking turns go, its baselines and a second
calibration point of saved turns against S; then the `ROUTE=1` walk planner, screened under P2 on
a fresh block. Record with every number, the iteration sources' hashes and the commands:
`docs/data/exp-2026-11-01-route/README.md`. Worktree `claude/sweet-bartik-d9ce19` from `8fbe079`.

Step 0. `cr.tools.LegScan` (`./gradlew legScan`, `LegScanTest` on seeds 110135 and 110098): per
queen-game the walking turns, route legs with their excess over the straight bound, mid-leg slides,
failed final steps, abandoned legs by reason, builds on free sites touched on the way, the landing
potential, the ladder turn, the longest play() and the queenStep calls per turn (`Physics.calls`,
`Bot.queenSteps()`; frozen versions do not count). Baselines on 110000-110299: the v03 mirror walks
92.2 turns per game (excess 3.8, slides 4.9, abandoned 9.6 of which 4.7 own-tower top-ups, ladder
complete in 74 % at turn 156), v03 against v01 79.2. Calibration on block 2 (204000-205999):
`current?APPROACH=1` walks 90.9 against the mirror's 92.9 for its S 0.5245, about 0.012 S per saved
walking turn, as the study's 0.01 from seeds 10000-10199.

Step 1. `cr.bot.current.RoutePlanner` (`Params.ROUTE`, default 0; every version snapshot records
`ROUTE=0`; `MainBotTest.withDefaultsCurrentPlaysAsV03` stays green): the straight BUILD walk is
predicted with the sites only; when it slides (more turns than the bound), stalls, ends a turn on a
free wanted site, lands touching two sites, or when the next target is two or more turns from its
landing, a fan of 24 headings with 1-3 MOVEs plus the analytic landing point (the ring point at
r+33 nearest the next target, clamped to the reachable arc, verified by a simulated walk) is
searched; plans are ordered by turns to A, turns from the landing to B, the previous heading, the
search order; at most 3000 step predictions per turn, no clock, no Random; APPROACH's unit guards
and a contested-site guard switch the landing part off. With the flag on it replaces UNSTICK and
APPROACH. `CGRunner.warmUp` plays a blocked walk and a landing case on turn 0. Tests: the two stall
fixtures (7 and 9 turns against UNSTICK's 7 and 10 in the sites-only replay), a captured slide
fixture (seed 110135 turn 144: v03 10 turns, ROUTE at most 7), the APPROACH landing case under the
real rules (B built a turn earlier), the flee rule, determinism, clock independence.

Development (seeds 10000-10499, 500 maps, two of three allowed iterations): iteration 1 treated
own towers below 700 HP and unfinished mines as sites to route around and lacked the slide trigger:
S 0.5315 (CI 0.4994-0.5636), top-ups 4.4 → 1.1 per game. Iteration 2 (the screened code) walks past
own towers and mines as v03 does and searches whenever the straight walk loses a turn to a
collision: S 0.5825 (CI 0.5502-0.6148), walking 91.6 → 86.0, excess 3.55 → 1.40, slides 4.5 → 1.9,
ladder complete at turn 149.5 instead of 161.3, no failure.

Screen (block k=4, seeds 208000-209999; block 3 had been played by the unmerged branch
`codex/queen-routing` for its own ROUTE candidate, S 0.5179, so it is recorded as used in the ledger):
direct S = 0.5813 (CI 0.5657-0.5968), 2203/244/1553, 1990 of 2000 maps changed, no candidate failure
(max 26.0 ms at 8 threads); `boss` on the first 500 maps: Δ = -0.0010 (CI -0.0100..+0.0080), candidate
982/0/18 against v03's 983/0/17. G0, G1 and G2 pass; G3 skipped (`old` absent). LegScan on
the block: walking 92.75 → 86.86, excess 3.63 → 1.47, slides 4.65 → 1.97, abandoned legs
9.58 → 7.17 (top-ups 4.58 → 2.96), free-site builds on the way 0.24 → 0.03, ladder complete
69.9 % at 162.8 → 73.3 % at 151.6; mean 41.7, max 1703 queenStep calls per turn (cap 3000). The
LegScan replay of the same games measured one play() of 53.15 ms at 8 threads where the bench
series, which is the G0 evidence, had at most 26.0 ms: host scheduling, not the planner's work
(the v03 arm shows the same spread, 1.9 against 39 ms for identical code on the baselines).
Exchange rate on this block: 0.0138 S per saved walking turn.

Decision: none here. The flag stays off by default; the user decides adoption (freeze as the local
champion), the final-evaluation block and an upload. Nothing was uploaded or committed. Checks run
at the end (README, "Final checks"): `./gradlew test` 127 tests, 0 failures, 2 skipped (arena
replays absent in the worktree), 35 s; `./gradlew submit -Pparams=ROUTE=1` 90 050 chars, build id
5c7e3bf0, config id 347b908d; `procCheck -Pparams=ROUTE=1 -Popp=v03 -Pgames=20 -PseedBase=150000`
sameAsCurrent 40/40, no timeouts, maxLater 3.0 ms (a packaging smoke check, not the pre-upload
100-game pair); the kit synchronizer after the `.ai/project.md` rows for `legScan` and the
local-match flags. The first test run hung for two hours: `LocalGamesTest` expected a 400 on a
`ROUTE` launch request, the server (which advertises every flag whose parameter exists) accepted
it and ran the test's throwing stub, and the unanswered request had no client timeout. The test
now expects the three-flag catalog and times requests out after 60 s; `docs/visualizer.md` lists
the flag. `Bot.java`'s javadoc link `{@link cr.core.Physics#queenStep}` broke the merger's ban on
qualified project names (`FileMergerTest`, `submit`) and is plain text now. Neither fix touches
the planner or the screened games.
Raw reports of this experiment were copied from the worktree to the main checkout's
`replays/bench/exp-2026-11-01-route/`; the worktree's `refs/` holds a byte-identical copy of
`Boss.java` for the `boss` spec. Hygiene learned: two single games played beside a bench series
gave 157-214 ms "slow" turns at 8 threads (both arms); the screen ran alone and had none.


## 2026-11-01 — final evaluation of `current?ROUTE=1` against v03 on block 404000-405999 (P2)

The user asked for the P2 final evaluation after the screen and the final checks. Block k=2 of the
evaluation pool (seeds 404000-405999) was reserved in the ledger and the plan written in the README
before the runs; the bot sources were byte-identical to the screened snapshot (`source-it2/`,
`replays/bench/exp-2026-11-01-route/revision-eval.txt`). Series as in the screen with
`-PseedBase=404000`: direct and the v03 mirror on 2000 maps (8 threads, 50 ms), both arms against
`boss` on the first 500 maps (3 threads, 200 ms), LegScan on both arms; `eval-run.log` and the
reports `eval-*.json` in the raw directory (copied to the main checkout), summaries `eval-g1.json`,
`eval-g2.json` and the LegScan summaries beside the README (section "Final evaluation").

Result: S = 0.5856 (95 % CI 0.5701-0.6011), 2216/253/1531, 1987 of 2000 maps changed, no candidate
failure (max 35.4 ms per move at 8 threads); against `boss` candidate 0.9900, control 0.9875,
Δ = +0.0025 (CI -0.0065..+0.0115). G0, G1 and G2 pass; G3 skipped (`old` absent). The upload
recommendation S ≥ 0.60 is not met by the point estimate (the interval reaches 0.6011). The
screen's 0.5813 is replicated. LegScan repeats the screen's walking numbers: walking 92.85 → 86.71
turns per game, excess 3.72 → 1.50, slides 4.76 → 2.07, top-ups 4.67 → 3.01, ladder 69.1 % at
160.9 → 73.8 % at 150.8; 42.2 queenStep calls per turn, max 1614. Both `boss` arms show one move
near 58 ms (the external process's host noise, v03 included). Rating terms: about +0.46 points
head-to-head against v03.

Decision: none here. The candidate passes the P2 gates against the selected version and stays
below the recommendation line, as v02 did; adoption and an upload (then `submit`, both 100-game
`procCheck` runs and P1) are the user's call. Nothing uploaded or committed. The ledger marks
block 2 of the evaluation pool used; the next evaluation block is k=3.

Upload preparation (the user's decision to upload despite S < 0.60, 2026-11-01): `./gradlew submit
-Pparams=ROUTE=1` → `build/submit/Player.java` sha256
da914c4c6e0ddae56bdb3f6daba9becff066b5cae69aaa97e441c01656cfb368, 90,050 chars, build id 5c7e3bf0,
config id 347b908d, kept as `artifacts/da914c4c/Player.java` in the worktree and the main checkout.
`procCheck -Popp=v01 -Pgames=100 -PseedBase=5000`: 200 games, 180 wins, sameAsCurrent 200/200,
0 timeouts, max first turn 262.6 ms, later 4.0 ms. `-Popp=boss -Pgames=100 -PseedBase=6000`: 200 games,
199 wins, sameAsCurrent 198/200, 0 artifact timeouts, max first turn 522.4 ms, later 8.1 ms; seed 6045
was not compared on either seat because the `boss` process was killed by a timeout (turn 4 in the
in-process run, turn 0 in the artifact run); the quiet rerun of that seed (`-Pgames=1 -PseedBase=6045`)
gave 2/2 identical, no timeouts, max first turn 184.0 ms. Both results are kept
(`replays/bench/exp-2026-11-01-route/upload-prep.log`). The live entry was saved before the paste:
`tools/arena_snapshot.py 6829912` → `docs/data/arena-6829912-presubmit-2026-11-01.json` (score 23.37,
rank 232 of 2288, placement complete) and `tools/arena_games.py 6829912` (60 games, all marker
cd1f3d33, the list merged into the manifest). Next: the user pastes the artifact; the new agent is
registered as pending in `docs/data/arena-uploads.json` and its placement followed under P1.

Committed on the user's request: eb5dd14 (code, tests and records of this entry). A clean export
of that commit (`git archive`) rebuilt the artifact byte for byte with `submit -Pparams=ROUTE=1`;
the artifact's row in `docs/BOTS.md` (Artifacts) follows in the next commit.

The user pasted the artifact on 2026-11-01 23:56 local: agent 6836411 (submission 41613612) replaced
6829912. Registered as `route` upload 1 (pending) in `docs/data/arena-uploads.json`; the discovery
snapshot of 23:59 (18 %, 11 games, 9 wins) had gone to the unknown folder and was moved into
`replays/arena/route/bronze/upload-01/snapshots`. The placement is followed by `arena_snapshot.py`
every 3 minutes (every minute from 85 %) into `docs/data/arena-6836411-placement-2026-11-01.json`
until the first snapshot with percentage 100 and inProgress false (the placement score under P1).

Placement complete on 2026-11-02 at 01:30 local (the first snapshot with percentage 100 and inProgress
false; the leaderboard's updateTime 01:29:48; 93 minutes after the paste; 42 snapshots in
`replays/arena/route/bronze/upload-01/snapshots`, log `placement-watch.log` beside them): score 22.89,
rank 263 of 2288, 60 games, 39 wins (seat 0: 20 of 30, seat 1: 19 of 30). `arena_games.py 6836411`:
60 games fetched, marker 5c7e3bf0 in all 60, no failures (`docs/data/arena-6836411-games-2026-11-01.json`,
raw `replays/arena/route/bronze/upload-01/games`). Three wins are opponents' removals ("failed to
provide 2 lines of output in time"): 915286015 on the first turn, 915286510 on turn 94, 915313197 on
turn 97 (counted like v03's games: (frames − 1) / 2). `cgAttribute
-Preplays=replays/arena/route/bronze/upload-01/games -Pagent=6836411
-Pbot=file:artifacts/da914c4c/Player.java`: SAME 60/60, 9,770 turns compared and validated, markers
{5c7e3bf0: 60} (`cgAttribute.log` beside the games). `arena_compare.py --candidate route --selected v03
--out replays/arena/route/bronze/upload-01/arena-compare.json`: scale 1.40 on nine uploads; route
22.39 ± 0.43 (opponents' median 21.33), v03 pooled 22.37 ± 0.27, mean 22.43, M 2.81 unchanged; verdict
"upload the candidate again" (22.89 against the mean, 2M = 5.62). Recorded: the registry (placement,
attribution), `docs/BOTS.md` (Uploads, Artifacts), STATUS, SUMMARY, `docs/local-screen.md` (the P1 row),
PLAN and a section in `docs/arena-uploads.md`. The raw upload folder and the experiment's bench
folder are copied to the main checkout. Open: the second upload of the same artifact (the user),
then the P1 verdict; adoption.

The user pasted the same artifact again on 2026-11-02 at 01:42 local (the second upload under P1):
agent 6836589 (submission 41613945) replaced 6836411, whose placement was complete and saved.
Registered as `route` upload 2 (pending) in `docs/data/arena-uploads.json`; the discovery snapshot of
01:43 (10 %, 10 games, 7 wins) had gone to the unknown folder and was moved into
`replays/arena/route/bronze/upload-02/snapshots`. The placement is followed as before into
`docs/data/arena-6836589-placement-2026-11-02.json` (log `placement-watch.log` beside the snapshots).

Placement of upload 2 complete on 2026-11-02 at 03:39 local (the first snapshot with percentage 100 and
inProgress false; the leaderboard's updateTime 03:39:27; 117 minutes after the paste; 55 snapshots in
`replays/arena/route/bronze/upload-02/snapshots`, log `placement-watch.log` beside them): score 22.10,
rank 302 of 2288, 60 games, 40 wins (seat 0: 23 of 31, seat 1: 17 of 29), no opponent removed, no tie.
`arena_games.py 6836589`: 60 games fetched, marker 5c7e3bf0 in all 60, no failures
(`docs/data/arena-6836589-games-2026-11-02.json`, raw `replays/arena/route/bronze/upload-02/games`).
`cgAttribute -Preplays=replays/arena/route/bronze/upload-02/games -Pagent=6836589
-Pbot=file:artifacts/da914c4c/Player.java`: SAME 60/60, 9,492 turns compared and validated, markers
{5c7e3bf0: 60} (`cgAttribute.log` beside the games). `arena_compare.py --candidate route --selected v03
--out replays/arena/route/bronze/upload-02/arena-compare.json`: scale 1.51 on ten uploads; route mean
22.50, SD 0.56, pooled rating 22.01 ± 0.33 (opponents' median 20.99 in upload 2); v03 mean 22.43, pooled
22.39 ± 0.28; M 2.61 (pooled SD 1.30, 6 df); verdict "not clearly worse" (mean +0.07 against −M = −2.61;
performance −0.38 against −2 SE = −0.87). Under P1 `route` is the selected version from 2026-11-02; a
frozen version with ROUTE on by default is the user's decision, and `current` keeps ROUTE=0. Recorded:
the registry (placement, attribution), `docs/BOTS.md` (Uploads, Artifacts, the flag row, the v03 row),
STATUS, SUMMARY, `docs/local-screen.md` (the P1 row), PLAN and a section in `docs/arena-uploads.md`.
The raw upload folder is copied to the main checkout.

v04 frozen on 2026-11-02 by the user's decision ("Да, заморозить v04"): `cr.bot.v04.GreedyBot` is a copy of
`cr.bot.current.MainBot` at b740cf0 (bot sources unchanged since eb5dd14) with its own copies of
`RoutePlanner` and `ApproachPlanner`, the package and class renamed, `name()` "v04" and, as in the other
frozen copies, no step-prediction counter (LegScan reports frozen versions as not counted);
`versions/v04.properties` = v03's snapshot with ROUTE=1. `Params.ROUTE` defaults to 1, so `current` plays
as v04; v01-v03 keep ROUTE=0 in their snapshots. `BotFactory` and the local-games catalog (`LocalGames`,
default opponent v04, `visualizer/local.js` fallback) know v04. Tests: `MainBotTest.withDefaultsCurrentPlaysAsV04`
(seeds 100000, 110135, 110098, 10394, 208000-208002, 404000, both seats against v01 and v02),
`withV03ParamsCurrentPlaysAsV03` now runs `current?ROUTE=0`; `BotFactoryTest` pins the live defaults to v04's
snapshot; the UNSTICK, APPROACH, stall-scan, attribution and seed-110098 LegScan tests pin ROUTE=0, since the
planner replaces UNSTICK and APPROACH; `LocalGamesTest` expects six bots and `route1` in the default
configuration ids. `./gradlew test`: 128 tests, 0 failures, 1 skipped (the arena-replay attribution test, replays absent in the worktree), 27 s; node tests 18/18. `cgAttribute -Preplays=replays/arena/route/bronze/upload-02/games
-Pagent=6836589 -Pbot=v04`: SAME 60/60, 9,492 turns (`cgAttribute-v04.log` beside the games). `./gradlew submit`
with empty PARAMS: sha256 ba2f8c2af1e924fca206cee2f346454cece899da11062b7dd2011e6cd482f362, 90,239 chars, build 30ba51a6, config 4f4efb38; `procCheck -Popp=v03 -Pgames=20
-PseedBase=7000`: 40/40 identical to current, 20 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 215.4 ms, later 2.5 ms. The artifact is a packaging check only: not kept and not uploaded, the live
arena entry stays `route` upload 2 (`da914c4c`, the same play). Records: `docs/BOTS.md` (versions, flags,
artifacts), STATUS, SUMMARY, PLAN, `docs/local-screen.md` (roles), `docs/arena-uploads.md`, `docs/visualizer.md`,
`docs/bot-architecture.html` (ROUTE section, versions table, file map), `.ai/project.md` (local-match row) with
the kit sync.

Study 2026-11-03 (`docs/data/study-2026-11-03-losses/`), on the user's choice to start with "how we
lose" before changing the build strategy. `CgStudy` extended (new trailing columns: deathTurn,
firstTowerLost, towerTopUps, mineUpgrades, opening, thp_<t>; `CgStudyTest` pins them on game 915331914,
skipped without the replay). `cgStudy` over v04's 120 placement games, v03's 180, cg2 and legend-top
(526 games, `replays/study/features-2026-11-03.csv`, sha256 dd108fba…, copied to the main checkout; the
first run failed because MSYS rewrote the absolute Windows paths in `-Preplays`, relative paths work).
`losses.py` → `losses.txt`. Findings: 41 losses = 26 killed queens (median turn 114, 7 before 80) + 15
HP races at the limit; giants in 12 games (58 % won) are not the bulk; we open with the barracks on turn 1
while every stronger group and 80 % of the opponents who beat us open with a mine and build the barracks
on turn 7-13; our income stays 3 (they hold 4-7), we hold 6-7 towers at 700 HP (they hold 4 at about
450) and spend 57 of 100 queen turns on top-ups (Legend 23, the opponents who beat us 39); 7 waves per
game against 9-10. Top-ups show no benefit (more in losses than in wins). Candidates: opening order,
income target 5-6, tower cap 4-5 with a 400-500 top-up threshold, as flags screened against v04. The
route steps 2-4 are parked. Records: PLAN, STATUS, SUMMARY, `.ai/project.md` (cgStudy row, kit sync).

## 2026-11-03 — strategy parameters: two mines before the barracks pass the P2 screen (S 0.7645 against v04)

On the user's go-ahead after the loss study. `Params` gained `MINES_FIRST` (own mines before the knight
barracks), `TOWER_HP` (the top-up threshold, the former literal 700) and `UPGRADE` (own mines below their
maximum as targets while the income is below its target); the ladder's target choice is one function,
`MainBot.nextSite`, shared with the planner's next-target prediction (`ApproachPlanner.nextTarget`), so
ROUTE's landing follows the new order. Every version snapshot records the new fields at the frozen values;
`current` at its defaults plays as v04 (`MainBotTest`, `BotFactoryTest`); `StrategyParamsTest` pins the
opening order, the no-gold fallback, the threshold and the upgrade target.

Development sweep on seeds 10000-10499 against v04 (68 arms, `BenchmarkRunner` directly, one JVM per arm;
`docs/data/exp-2026-11-03-mines-first/dev-sweep.txt`, raw `replays/bench/dev-strategy-2026-11-03/`):
MINES_FIRST 1 → 0.684, 2 → 0.760, 3 → 0.673; INCOME_TARGET 5 → 0.290 (with mines first 0.54); TOWER_HP 400
→ 0.293, 600 → 0.616, 800 → 0.474; MAX_TOWERS 4/6 → 0.40/0.52 (with mines first 0.65); UPGRADE no effect;
INCOME_TARGET 2-4 and MAX_TOWERS 8/12 indistinguishable once the opening is fixed. The candidate is one
parameter, `current?MINES_FIRST=2`.

P2 screen, block 5 (210000-211999, reserved before the first game; hypothesis and commands in the README
before the run): G1 S 0.7645 (CI 0.7492-0.7798), W/D/L 3018/80/902, both seats won, 2000 of 2000 maps
changed; G2 Δ +0.0100 against `boss` (1.000 against 0.990; games 80 turns against 126); G3 skipped. G0:
the first direct run had 5 slow turns of the candidate in 4 games on consecutive maps 210258-210265 (one
moment of wall-clock time, mean turn 0.04 ms); the 8 maps on one thread gave a 5.6 ms maximum and the
quiet repeat of the whole series (identical outcomes in all 4000 games) 0 slow turns of the candidate and
4 of v04 (unchanged code, max 70.6 ms), the mirror one 51.9 ms turn of v04: host scheduling at 8 threads,
recorded as such (`g1.json`, `g1-rerun.json`). Verdict: pass; the local champion is
`current?MINES_FIRST=2`. The final evaluation on evaluation block 3, the freeze as v05 and the upload are
the user's decisions. Raw reports copied to the main checkout's `replays/bench/`. Records: README, ledger,
STATUS, PLAN, SUMMARY, BOTS (flags, current).

## 2026-11-03 — final evaluation of MINES_FIRST=2 against v04: S 0.7556, upload recommended

On the user's "yes, evaluate". Evaluation block 3 (406000-407999) reserved in the ledger and the plan
written in the README before the run; the screen's commands with `-PseedBase=406000`
(`replays/bench/exp-2026-11-03-mines-first-eval/eval.sh`, copied to the main checkout). G0: no failure in
any series (longest candidate turn 27.4 ms; neither the mirror nor the control had a slow turn this time).
G1: S 0.7556 (CI 0.7401-0.7712), W/D/L 2974/97/929, by seat 1532/51/417 and 1442/46/512, 2000 of 2000 maps
changed. G2: 0.999 against 0.984, Δ +0.0150 (CI +0.0057..+0.0243); games against `boss` 64 turns against
v04's 93. G3 skipped. The recommendation S ≥ 0.60 is met. Summaries `eval-g1.json`, `eval-g2.json`.
Verdict: pass; the freeze as v05 and the upload are the user's decisions. Records: README, ledger, STATUS,
PLAN, SUMMARY, BOTS (flags).

v05 frozen on 2026-11-03 by the user's decision ("Да, заморозить v05"): `cr.bot.v05.GreedyBot` is a copy of
`cr.bot.current.MainBot` at 3413374 (bot sources as at e4938ea) with its own `RoutePlanner` and
`ApproachPlanner` (the `MainBot.nextSite` reference renamed), the package and class renamed, `name()` "v05"
and no step-prediction counter; `versions/v05.properties` = v04's snapshot with MINES_FIRST=2.
`Params.MINES_FIRST` defaults to 2, so `current` plays as v05; v01-v04 keep MINES_FIRST=0 in their snapshots.
`BotFactory` and the local-games catalog (`LocalGames`, default opponent v05, `visualizer/local.js` fallback)
know v05. Tests: `MainBotTest.withDefaultsCurrentPlaysAsV05` (seeds 100000, 110135, 10394, 10477,
210000-210002, 406000, both seats against v01 and v02), `withV04ParamsCurrentPlaysAsV04` now runs
`current?MINES_FIRST=0`; `BotFactoryTest` pins the live defaults to v05's snapshot and v05 = v04 with
MINES_FIRST=2; the route, approach, stall-scan, attribution, LegScan-110098 and strategy tests pin
MINES_FIRST=0 where their fixtures assume the barracks first (the landing case of `RoutePlannerTest`
changes with two mines first: B is built on turn 9, not 7); `LocalGamesTest` expects seven bots and v05 as
the default opponent. Full suite: 134 tests, 0 failures, 1 skipped (the arena replay of CgStudyTest is absent in the worktree). `./gradlew submit` with empty PARAMS: sha256 13b3ec0c6cd324befd0e166c2c39a890bff1c7b2516a47654d59d01a7a129dc1, 92,522 chars, build
cc541951 (turn 0: `TRAIN 12 12 5 4 1 9 5 1`), config 8ec996a5; kept as `artifacts/13b3ec0c/Player.java` in the main
checkout. `procCheck -Popp=v01 -Pgames=100 -PseedBase=5000`: 200/200 identical to current, 198 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 235.1 ms, later 2.2 ms; `-Popp=boss -Pgames=100
-PseedBase=6000`: 200/200 identical to current, 200 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 376.2 ms, later 3.8 ms (logs `replays/bench/exp-2026-11-03-mines-first-eval/proccheck-v05-*.log`).
Not uploaded: the paste into the IDE and the two P1 placements are the user's. Records: `docs/BOTS.md`
(versions, flags, artifacts), STATUS, SUMMARY, PLAN, `docs/local-screen.md` (control v05),
`docs/visualizer.md`, `docs/bot-architecture.html` (ladder, pseudo-code, versions table, file map),
`.ai/project.md` (local-match row) with the kit sync.

## 2026-11-03 — v05 upload 1: 23.93, the project's best placement; P1 needs the second upload

The user pasted `13b3ec0c` at 14:40 local ("Вставил, следи"): agent 6841317 (submission 41622286) replaced
6836589 (`route` upload 2, complete and saved). The discovery snapshot by nickname (14:42: 25 %, 13 wins
of 16) landed in the unknown folder and was moved into `replays/arena/v05/bronze/upload-01/snapshots`;
registered as v05 upload 1 (pending) in `docs/data/arena-uploads.json`; watched every 3 minutes
(`placement-watch.sh` and `.log` beside the snapshots). Complete at 14:51 (leaderboard updateTime
14:51:21, 11 minutes after the paste; 5 snapshots): score 23.93, local rank 144 of 2289 (global 801),
60 games, 41 wins (seat 0: 22 of 31, seat 1: 19 of 29), one opponent removed by the referee (916020840),
no tie; `docs/data/arena-6841317-placement-2026-11-03.json`. `arena_games.py 6841317`: 60 games, marker
cc541951 in all 60, no failures (`docs/data/arena-6841317-games-2026-11-03.json`, raw
`replays/arena/v05/bronze/upload-01/games`). `cgAttribute -Pbot=file:artifacts/13b3ec0c/Player.java`:
SAME 60/60, 9,613 turns compared and validated (`cgAttribute.log` beside the games). `arena_compare.py
--candidate v05 --selected route` (`arena-compare.json` beside the games): scale 1.63 on eleven uploads;
v05 23.93, rating 23.60 ± 0.51, opponents' median 22.70; `route` mean 22.50, rating 22.06 ± 0.35; M 2.61
(6 df); verdict "upload the candidate again" (+1.43 on the mean, −2M = −5.21). Raw arena files copied to
the main checkout. Records: `docs/arena-uploads.md` (new section), BOTS (Uploads, Artifacts), STATUS,
SUMMARY, PLAN, `docs/local-screen.md` (v05 row).

## 2026-11-03 — v05 upload 2: 26.47, rank 27; P1 verdict: v05 selected

The user pasted `13b3ec0c` again at 14:58 ("Вставил, следи"): agent 6841407 (submission 41622456)
replaced 6841317 (complete and saved). Discovery snapshot by nickname at 14:58 (15 %, 11 of 12) moved
into `replays/arena/v05/bronze/upload-02/snapshots`; registered as v05 upload 2 (pending); watched every
3 minutes (`placement-watch.sh`, `.log`). Complete at 15:11 (leaderboard updateTime 15:10:25, 13 minutes
after the paste; 5 snapshots): score 26.47, local rank 27 of 2289 (global 684), 60 games, 41 wins (seat 0:
25 of 37, seat 1: 16 of 23), no opponent removed, no tie, `eligibleForPromotion` false;
`docs/data/arena-6841407-placement-2026-11-03.json`. `arena_games.py 6841407`: 60 games, marker cc541951 in
all 60, no failures (`docs/data/arena-6841407-games-2026-11-03.json`). `cgAttribute
-Pbot=file:artifacts/13b3ec0c/Player.java`: SAME 60/60, 8,897 turns (`cgAttribute.log` beside the games).
`arena_compare.py --candidate v05 --selected route` (`arena-compare.json` beside the games): scale 1.61 on
twelve uploads; v05 placements 23.93 and 26.47, mean 25.20, SD 1.80, rating 24.90 ± 0.37 (opponents'
median 25.17 in upload 2); `route` mean 22.50, rating 22.05 ± 0.35; M 2.77 (7 df); verdict "not clearly
worse" (mean +2.70 against −M −2.77; rating +2.86 against −2 SE −1.01): v05 is the selected version. Raw
arena files copied to the main checkout. Records: `docs/arena-uploads.md` (new section), the registry
(attributions), BOTS (versions, uploads, artifacts), STATUS, SUMMARY, PLAN, `docs/local-screen.md`
(roles, v05 row), `docs/bot-architecture.html` (versions table).

Architecture page brought to v05 (the user's request, 2026-11-03): `docs/bot-architecture.html` now
states the two-mines opening in the lead, the flow and the "easy to miss" list (the barracks on turn 9,
the first tower on turn 14: medians of v05's 120 arena games, `./gradlew cgStudy` over
`replays/arena/v05/bronze/upload-0*/games` into `replays/study/features-v05-2026-11-03.csv`, gitignored,
copied to the main checkout), the pseudo-code at v05's values, the ROUTE test name, two new gaps
(economy at income 3, 55 of 100 queen turns on top-ups) and a new section "Направления": seven
directions with the data behind each and how to test it (army, economy for the arena field, thinner
towers, queen safety, the HP race, archers/giants, route steps 2-4), plus v05's arena profile against its
opponents. Checked in the built-in browser (renders, no console errors).

## 2026-11-03 — Army direction: a second knight barracks with synchronous waves; P2 screen passed, S 0.547 against v05

The user chose the first direction of `docs/bot-architecture.html` (Направления): the army. Reasoning
recorded in `docs/data/exp-2026-11-03-army/README.md`: at income 3 the gold bounds the waves (one of 4
knights every 27 turns), so a second barracks adds concentration, not waves. Code (worktree
`claude/bot-improvement-direction-4fe687`, from 2fda634): `Params.BARRACKS_AFTER_TOWERS` (own towers
before the second and later barracks), `TRAIN_SYNC` (TRAIN only when every own barracks is idle and
affordable), `BARRACKS_FORWARD` (the second barracks' site nearest to a point along home → the enemy's
corner); `MainBot.wantsBarracks` shared by the touch rule, `nextSite` (now takes the home corner),
`ApproachPlanner.nextTarget` and `RoutePlanner.diverts`; `MainBot.train` keeps every wave within
`Const.CREEP_LIMIT` (always on; v05's fixture games unchanged). The five version snapshots record the
new fields at the frozen behaviour (`BotFactoryTest.frozenSnapshotIsIndependentOfLiveDefaults` demands
every field). Tests: `StrategyParamsTest` (the gate, the forward site, the sync, the cap); the suite
green, including the identity tests of v01-v05.

Development sweep against v05 (`replays/bench/dev-army-2026-11-03/`, 500 maps per arm, both seats, one JVM
per arm, 8 threads, 50 ms; `sweep-a/b/c.sh` and `dev-sweep.txt` beside the README): stage A on seeds
10000-10499, 12 arms: the defaults and TRAIN_SYNC alone 0.500 with 0 maps changed; BARRACKS=2 with the
gate at 0 / 2 / 4 / 6 / 8 towers, sync off → 0.315 / 0.401 / 0.458 / 0.469 / 0.488, sync on → 0.357 /
0.492 / 0.548 / 0.468 / 0.477. Stage B around gate 4 with sync: MAX_TOWERS=6 0.574, 10 0.546,
INCOME_TARGET=4 0.539, forward 30 / 50 / 70 → 0.531 / 0.541 / 0.517, gate 3 0.511, gate 5 0.489,
BARRACKS=3 0.455. Stage C, the arms above 0.53 on seeds 11000-11499: gate 4 + sync 0.508 (the stage A
winner did not replicate), with MAX_TOWERS=6 0.542, INCOME_TARGET=4 0.510, forward 50 0.486, gate 3
0.508; the v05 mirror there 0.500. Chosen on the two blocks: `BARRACKS=2,BARRACKS_AFTER_TOWERS=4,
TRAIN_SYNC=1,MAX_TOWERS=6`. Slow turns in the sweep (1-2 per arm in three arms, with v05's own) are
host scheduling at 8 threads, as in the sweep of the opening.

P2 screen on block 6 (212000-213999, reserved in the ledger before the run; `screen.sh`): G1 S 0.5473
(CI 0.5331-0.5614), W/D/L 2113/152/1735, seats 1281/72/647 and 832/80/1088, 1599 of 2000 maps changed
against the mirror; G2 both arms 0.9985 against `boss` with 0 maps changed (the boss games end on turn 39,
before the fourth tower), Δ 0.0000; G3 skipped. G0: 4 slow candidate turns in the first direct run (maps
213203-213282, max 86 ms) and 1 of v05; `recheck.sh`: the 90 maps 213200-213289 on one thread with no
slow turn (max 8.8 ms) and a quiet repeat of the direct series with identical outcomes in all 4000 games
(0 candidate slow turns, 2 of v05) → pass. Summaries `g1.json`, `g1-rerun.json`, `g2.json`. Mean game
195 turns (the mirror 201). About +0.3 rating points head-to-head at scale 1.61: below the upload
recommendation (S ≥ 0.60). Records: README, ledger, BOTS (flags), STATUS, SUMMARY, PLAN. Not done: the
final evaluation (block 4, 408000-409999), the freeze, `submit`, `procCheck`, the architecture page (the
selected version is unchanged). Raw reports copied to the main checkout's `replays/bench/`. The worktree
has `refs/referee-csj/config/level4/Boss.java` (sha256 a1a3f043…) and `build/gson.jar` copied in for the
bench. After the screen two comment-only edits: the class comment of `MainBot` and the `Params` comment of
`BARRACKS_AFTER_TOWERS` made ASCII (`FileMergerTest` rejects a non-ASCII character in the bot sources); the
reports' diff sha256 names the code before them, the compiled behaviour is the same. Full `./gradlew test` green.

## 2026-11-03 — v05 upload 3 (25.77) and the army candidate's final evaluation (S 0.548, below the 0.60 recommendation)

The user ("let's continue; I ran one more series"): the discovery snapshot by pseudo
(`arena_snapshot.py 6841407 aabzac bronze`) found the live row at agent 6841579 (creationTime 15:30:55,
score last updated 15:41:22), placement complete at the first snapshot (15:56: percentage 100, inProgress
false, score 25.77, local rank 53/2289, 60 games, 43 wins). Registered as v05 upload 3 (pending, then
completed) in `docs/data/arena-uploads.json`; the raw responses moved from `replays/arena/unknown/bronze/
agent-6841579/snapshots` into `replays/arena/v05/bronze/upload-03/snapshots`, the summary renamed to
`docs/data/arena-6841579-placement-2026-11-03.json` and refreshed by a second snapshot. `arena_games.py
6841579`: 60 games, marker cc541951 in all 60, 0 failures, 0 ties (`docs/data/arena-6841579-games-2026-11-03.json`).
`cgAttribute -Preplays=replays/arena/v05/bronze/upload-03/games -Pagent=6841579
-Pbot=file:artifacts/13b3ec0c/Player.java`: SAME 60/60, 8,962 turns compared and validated (`cgAttribute.log`
beside the games; the kept copy was copied into the worktree from the main checkout). `arena_compare.py
--candidate v05 --selected route` (`arena-compare.json` beside the games): scale 1.72 on thirteen uploads;
v05 placements 23.93, 26.47, 25.77, mean 25.39, SD 1.31, rating 24.96 ± 0.32 (opponents' median 23.33 in
upload 3, 71.7 % wins, seats 22 of 30 and 21 of 30, one opponent removed: 916040203); route 22.50 / 22.09 ±
0.37; M 2.61 (8 df); verdict unchanged, "not clearly worse" (mean +2.89 against −2.61; rating +2.87 against
−0.97). Records: `docs/arena-uploads.md` (new section), the registry, BOTS (Uploads, Artifacts), STATUS,
SUMMARY, `docs/local-screen.md` (v05 row), the architecture page (the two v05 numbers). Raw arena files
copied to the main checkout.

Final evaluation of the army candidate (the user's "let's continue"), evaluation block 4 (408000-409999)
reserved in the ledger before the run, `eval.sh` (the screen's commands with `-PseedBase=408000`, reports
in `replays/bench/exp-2026-11-03-army-eval/`, run while the arena download ran in Python, before
`cgAttribute`): G0 clean in every series (max candidate turn 30.6 ms); G1 S 0.5480 (CI 0.5327-0.5633),
W/D/L 2144/96/1760, seats 1243/47/710 and 901/49/1050, 1948 of 2000 maps changed; G2 0.9970 against 0.9980,
Δ −0.0010 (CI −0.0030..+0.0010), 243 of 500 maps changed (the boss games last 77 turns on this block, so the
second barracks acts); G3 skipped. Summaries `eval-g1.json`, `eval-g2.json`. S < 0.60: the upload
recommendation is not met; the candidate stays the local champion, the freeze and any upload are the
user's decisions. Records: README (evaluation section), ledger (verdict), STATUS, SUMMARY, PLAN unchanged
(the item already says the decisions are the user's), `docs/local-screen.md` (a candidate row). Raw
reports copied to the main checkout's `replays/bench/`.

Decision (the user, 2026-11-03, on the recommendation): the army candidate is deferred, no freeze and no
upload; the flags stay in `current` off by default, to be combined with a later candidate. Next: the
queen's safety. Committed with these records.

## 2026-11-03 — The queen's safety: a second tower under threat; study, flags, P2 screen passed (S 0.642 with the army flags)

The user's "next" after deferring the army candidate. Study `docs/data/study-2026-11-03-queen-safety/`
(README, `deaths.py`, `deaths.txt`): `cgStudy` over v05's 180 arena games (uploads 1-3) into
`replays/study/features-v05-3up-2026-11-03.csv`, and a new tool `cr.tools.DeathTrace` (one line per turn
of a recorded game replayed through `Rules`: HP and loss, command, touched site, own towers, enemy knights
within 250/500, enemy towers covering her) over all 180 games into `replays/study/traces/all-v05.txt` (both
gitignored, sha256 in the README, copied to the main checkout). Findings: 37 of 55 losses by the queen's
death (12 before turn 80), 18 on HP; knights took 2,062 of 2,335 HP in the deaths, enemy towers 262; on 1,029
of the 1,103 hit turns she stood at one own tower, topping it up on 858; a tower deals 3 HP a turn at 200 HP
and 4 at 700 (`Rules.actStructure`), so a second tower doubles the kill rate; the opponents' queens in the
same games (traced by their agent ids) build the next towers under fire and survive. The queen's starting HP
in Bronze is random 25-100 (`MapGen`, both queens equal); v05 wins 76 % at 25-40 and 61 % at 85-100, so the
start is not the lever.

Code (from 78d2c4d): `Params.THREAT_RANGE` (the former literal 250), `THREAT_TOWERS_NEAR` and
`THREAT_RADIUS`; in `MainBot.play`, before the touch rule: under threat with fewer than N own towers within R,
`BUILD` a tower on the nearest free site within R not under an enemy tower. The snapshots record the fields;
`StrategyParamsTest.threatBuildsASecondTowerNearby`; `cr.bot.*` green.

Development sweep against v05 (`replays/bench/dev-safety-2026-11-03/`, 500 maps per arm, both seats, one JVM
per arm, 8 threads, 50 ms; `sweep-a.sh`, `sweep-b.sh`, `dev-sweep.txt` beside the README; the v05 mirrors
copied from the army sweep): seeds 10000-10499: N=2 at radius 300/400/500 → 0.631/0.621/0.635, N=3 →
0.585/0.576/0.587, THREAT_RANGE 350/450 alone → 0.471/0.409, with N=2 → 0.616/0.611; radius 600 0.634,
THREAT_RANGE 200 0.652, MAX_TOWERS=6 0.641, N=1 0.499 (6 maps changed), N=2 radius 500 with the army flags
0.680. Seeds 11000-11499: N=2 at 300/400/500 → 0.599/0.587/0.605, N=3 at 500 0.573, N=2 at 500 with the army
flags 0.629. Chosen: the combination (the same sign on both blocks, +3.5 pp over safety alone pooled).

P2 screen on block 7 (214000-215999, reserved in the ledger before the run; `screen.sh`): G0 clean in every
series (max candidate turn 21.6 ms; v05 one slow turn of 60 ms in the direct series); G1 S 0.6420 (CI
0.6261-0.6579), W/D/L 2525/86/1389, seats 1395/40/565 and 1130/46/824, 1960 of 2000 maps changed; G2 1.000
against 0.997 on `boss`, Δ +0.0030, 497 of 500 maps changed; G3 skipped. Summaries `g1.json`, `g2.json`.
About +1.0 rating point head-to-head at scale 1.72. Records: README, ledger, BOTS (flags), STATUS, SUMMARY,
PLAN. Not done: the final evaluation (block 5, 410000-411999), the freeze, `submit`, `procCheck`, the
architecture page. Raw reports copied to the main checkout's `replays/bench/`.

Final evaluation of the safety+army candidate (the user's "yes"), evaluation block 5 (410000-411999)
reserved in the ledger before the run, `eval.sh` (the screen's commands with `-PseedBase=410000`, reports
in `replays/bench/exp-2026-11-03-safety-eval/`): G0 clean in every series (max candidate turn 41.2 ms);
G1 S 0.6519 (CI 0.6356-0.6682), W/D/L 2566/83/1351, seats 1395/36/569 and 1171/47/782, 1997 of 2000 maps
changed; G2 1.000 against 1.000 on `boss`, Δ 0.0000, 488 of 500 maps changed; G3 skipped. Summaries
`eval-g1.json`, `eval-g2.json`. S ≥ 0.60: the upload recommendation is met. Records: README (results),
ledger, STATUS, SUMMARY, PLAN, `docs/local-screen.md` (the candidate row). Not done: the freeze (v06),
`submit`, `procCheck`, the architecture page, the commit. Raw reports copied to the main checkout.

## 2026-11-03 — Freeze v06: a second tower under threat and the army flags as the defaults; artifact 1a9f3e81

The user's decision after the final evaluation. `cr.bot.v06.GreedyBot` with its own `RoutePlanner` and
`ApproachPlanner` is a copy of `current` (the `queenSteps` diagnostic dropped, as in the earlier copies);
`versions/v06.properties` is v05's snapshot with MAX_TOWERS=6, BARRACKS=2, BARRACKS_AFTER_TOWERS=4,
TRAIN_SYNC=1, THREAT_TOWERS_NEAR=2, THREAT_RADIUS=500; `Params` defaults to those values, so `current` plays
as v06 (`MainBotTest.withDefaultsCurrentPlaysAsV06` on the fixture seeds, 214000-214002 and 410000;
`withV05ParamsCurrentPlaysAsV05` with the V05 pins). `BotFactory` and the local-games catalog know v06 (the
default opponent; v05 relabelled as the arena's selected version), `visualizer/local.js` falls back to v06.
The route, approach, stall-scan, LegScan and strategy tests pin v05's values where their fixtures assume one
barracks, 8 towers or the flight to the nearest tower. Full `./gradlew test`: 20 classes, 0 failures; the
visualizer's node tests 18/18.

Artifact with empty PARAMS: sha256 `1a9f3e81151548881d9ad3b2d5f03a5fbb2de25513517657ab8fd4d55e3f517f`,
97,797 chars (limit 100,000), build `0bf54983`, config `0ff55c62`. procCheck vs v01 100 maps @5000: 200/200
identical to current, 194 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 169.0 ms,
later 2.1 ms; vs boss 100 maps @6000: 200/200 identical, 200 wins, 0 timeouts, max first turn 246.5 ms, later
3.2 ms (`replays/bench/exp-2026-11-03-safety-eval/proccheck-v06-*.log`, copied to the main checkout). Kept
copy `artifacts/1a9f3e81/Player.java` (worktree and main checkout). Records: BOTS (versions, flags, artifacts),
STATUS, SUMMARY, PLAN, visualizer.md, bot-architecture.html (v06: the defence section, the flow, the
pseudo-code, TRAIN, the versions table, the gaps and the directions), `.ai/project.md` (v00–v06) with the kit
sync. Not uploaded: the paste and the P1 placements are the user's; register the new agent as v06 upload 1
(pending) before downloading its games.

## 2026-11-03 — v06 upload 1: 27.09, rank 1 among the players; the Bronze boss measured at 27.63

The user pasted `1a9f3e81` ("I pasted it, watch"). Discovery snapshot by pseudo at 17:40
(`arena_snapshot.py 6841579 aabzac bronze`): agent 6842260 (creationTime 17:39:25), 18 %, 12 wins of 13;
raw responses moved into `replays/arena/v06/bronze/upload-01/snapshots`, the summary renamed to
`docs/data/arena-6842260-placement-2026-11-03.json`; registered as v06 upload 1 (pending) in the registry,
v05 upload 3 marked replaced. Watch (`placement-watch.sh`, `.log` beside the snapshots): 7 snapshots, 21 % at
17:41 → 45 % 24.67 → 63 % 26.48 → 76 % 26.14 → 93 % 27.43 (local rank 1) → 98 % 26.91 → 100 % at 17:55
(score last updated 17:54:06): score 27.09, local rank 1 of 2290, global rank 658, 60 games, 43 wins (seat 0:
22 of 31, seat 1: 21 of 29), `eligibleForPromotion` false. `arena_games.py 6842260`: 60 games, marker
0bf54983 in all 60, 0 failures, 0 ties (`docs/data/arena-6842260-games-2026-11-03.json`). `cgAttribute
-Pbot=file:artifacts/1a9f3e81/Player.java`: SAME 60/60 (`cgAttribute.log` beside the games). Three games
against agent 1870318 (no pseudo, rating 27.63 at the fetch: the Bronze boss), all lost (916106598 0:20,
916113842 0:50, 916114160 0:11): the first measurement of the boss's score; three wins by opponents removed
by the referee (916100796, 916101800, 916108462). `arena_compare.py --candidate v06 --selected v05`
(`arena-compare.json` beside the games): scale 1.86 on fourteen uploads; v06 27.09, performance 26.79 ± 0.60
(opponents' median 25.55, 71.7 % wins); v05 mean 25.39, 25.02 ± 0.34; M 2.61; verdict "upload the candidate
again" (+1.70 against 2M 5.22). Records: `docs/arena-uploads.md` (new section), the registry, BOTS (Uploads,
Artifacts), STATUS (entry, candidate, the boss), SUMMARY, PLAN (the boss item), `docs/local-screen.md`
(v06 row). Raw arena files copied to the main checkout. Not committed (the user's call); upload 2 of the same
artifact is the user's paste.

## 2026-11-03 — v06 upload 2: 25.39, rank 77; P1 verdict: v06 selected

The user pasted `1a9f3e81` again ("I pasted it, watch"). The discovery snapshot at 18:02 still showed
6842260 with an empty battle list (the row lags the paste by a minute); `discover-and-watch.sh`
(`upload-02/`) snapshotted every minute, but read a stale summary: `arena_snapshot.py` keeps a summary file
that belongs to another agent and writes the new one beside the raw responses, so the loop printed 6842260
for 20 minutes while the raw snapshots of the new agent 6842539 (creationTime 18:02:10) accumulated under
`replays/arena/unknown/bronze/agent-6842539/snapshots` (66 files, moved into `upload-02/snapshots`); the
loop was stopped by hand at 18:25. From the raw leaderboard snapshots: 15 % at 18:03, 43 % at 18:07, 70 % at
18:11, 95 % at 18:15, complete at 18:16:46 (score last updated 18:16:00): score 25.39, local rank 77 of
2290, 60 games, 44 wins (seat 0: 23 of 32, seat 1: 21 of 28). Lesson for the watch: start the discovery
with a fresh summary path per snapshot, or pass the new agent id once the row changes. Registered as v06
upload 2 (the registry; 6842260 marked replaced), a fresh snapshot by the new id written to
`docs/data/arena-6842539-placement-2026-11-03.json`. `arena_games.py 6842539`: 60 games, marker 0bf54983 in
all 60, 0 failures, 0 ties (`docs/data/arena-6842539-games-2026-11-03.json`). `cgAttribute
-Pbot=file:artifacts/1a9f3e81/Player.java`: SAME 60/60. `arena_compare.py --candidate v06 --selected v05`
(`arena-compare.json` beside the games): scale 1.95 on fifteen uploads; v06 placements 27.09 and 25.39,
mean 26.24, SD 1.20, rating 25.75 ± 0.46 (opponents' median 22.25 in upload 2, 73.3 % wins, one opponent
removed: 916125229); v05 mean 25.39, 25.06 ± 0.35; M 2.59 (9 df); verdict "not clearly worse" (mean +0.85
against −2.59; rating +0.69 against −1.16): v06 is the selected version. Records: `docs/arena-uploads.md`
(new section), the registry, BOTS (versions, uploads, artifacts), STATUS, SUMMARY, PLAN, `docs/local-screen.md`
(v06 row), the architecture page (the v06 numbers and pills), the local-games labels. Raw arena files copied
to the main checkout. Not committed (the user's call).

## 2026-11-03 — Merge to master; the late-economy flag: neutral against v06, off

Master fast-forwarded to 3eef83c (the three commits of the day) from the main checkout; the worktree stays.
The user's "next": the profile of v06's 120 arena games (`docs/data/exp-2026-11-03-late-income/profile.py`,
`profile.txt`; `cgStudy` into `replays/study/features-v06-2026-11-03.csv`, `DeathTrace` into
`replays/study/traces/all-v06.txt`, both copied to the main checkout): 87 wins, 33 losses (24 deaths, median
turn 136, 3 before turn 80; 9 on HP); the opponents who beat v06: income 8 at turn 100, 12 knight waves, 4
towers at 1,676 HP, 3 mines; ours: income 3, 6 waves, 5 towers at 3,180 HP, 74 top-ups; giants in 7 of the
33 losses. Code: `Params.INCOME_LATE` (the income target after the ladder; `MainBot.lateSite`: the nearest
free gold site or own mine below its maximum; the touch rule builds a mine on a free gold site in that
phase); the snapshots record it; `StrategyParamsTest.lateIncomeRaisesTheIncomeAfterTheLadder`; `cr.bot.*`
green with the v06 identity. Development sweep against v06 (`replays/bench/dev-late-income-2026-11-03/`,
seeds 10000-10499, 500 maps, both seats, the v06 mirrors on 10000 and 11000): INCOME_LATE 4/5/6/8 →
0.505/0.513/0.508/0.485; 6 with TOWER_HP 600/500 → 0.428/0.368; 8 with 500 → 0.360; 1-2 slow turns in
three arms with v06's own (host). A traced game (seed 10001) shows the late phase starved by the threat
rules after turn 120. Verdict: neutral, not screened, the flag off by default; the economy's value against
the field needs a local opponent with the field's balance (PLAN). Records: README, STATUS, SUMMARY, PLAN.
Raw reports copied to the main checkout.

## 2026-11-03 — A local opponent with the field's balance: `field`, calibrated; the income flags lose against it too

The user's choice after the late-income result. Code: `cr.bot.field.FieldBot` and `FieldParams` (spec
`field?K=v`; the package is outside the artifact's), `BotFactory` create/describe, the local-games catalog
(9 bots), `cr.tools.LocalProfile` (a bot's local profile in cgStudy's terms from the referee's frames).
Tests: `FieldBotTest` (legal play on 10 maps and both seats against v06 with and without giants; the ladder,
the giant barracks, the touch rule, the training order with the knights waiting for the giants' gold),
`LocalGamesTest` (9 bots). Full `./gradlew test`: 21 classes, 0 failures.

Calibration against v06 (`replays/bench/dev-field-2026-11-03/`, 100 maps each, both seats, seeds 10000-10099;
`LocalProfile` on 50 maps): the first cut (giants, TOWER_HP 450) 0.060 with 6 knight and 5 giant waves and 38
queen deaths of 100; GIANTS=0 0.193; GIANTS=0 with TOWER_HP=600 **0.255** (income 7 with 3 mines at turn 100,
4 towers at 2,344 HP, 17 knight waves, 20 deaths) — the defaults; TOWERS 3/5, MINES 2/4, THREAT_TOWERS_NEAR 3,
THREAT_RADIUS 700, INCOME 12 within ±0.03 of it; TOWER_HP=800 0.025; every giants-on arm 0.03-0.07. Against
`boss` 60/60 (30 maps), against v03 0.735 (100 maps). Our flags against `field` (200 maps, seeds
11000-11199): defaults 0.726; INCOME_LATE 6/8 0.635/0.608; INCOME_TARGET=5 0.699; TOWER_HP=500 0.654;
MAX_TOWERS=4 0.666; MINES_FIRST=3 0.759; THREAT_TOWERS_NEAR=0 0.632; the army flags off 0.714. Records:
`docs/data/exp-2026-11-03-field-opponent/README.md`, BOTS (opponents), STATUS, SUMMARY, PLAN (the backlog
item closed, two new), `.ai/project.md` (specs) with the kit sync. Raw reports copied to the main checkout.
Not adopted into P2 (the user's decision); not committed.
Adopted (the user, 2026-11-03): `field` is a P2 opponent, gate G4 (Δ against `field` on the block's 2000
maps ≥ −2 pp); proxy validation PV2 recorded in `docs/local-screen.md` with `field`'s fingerprints;
`.ai/project.md` (opponents, gates, the proxy and reserve rows) with the kit sync. Committed.

## 2026-11-03 — Study of the arena winners (they move under knights); kiting flag KITE; P2 screen with G4 passed, S 0.695

The user's "trace study". `DeathTrace <agent> all` for every turn of both queens in v06's 120 placement games
(`replays/study/traces/all-v06-ours.txt`, `all-v06-opp.txt`, the agent ids per game in `v06-games.txt`;
copied to the main checkout); `docs/data/study-2026-11-03-arena-winners/winners.py` (`winners.txt`):
under knights the opponents who beat v06 MOVE on 42 % of their turns and cover 36 units a turn, MOVE on 44 %
of the turns while knights are 250-500 away, lose 1.0 HP per contact turn against the losers' 1.4 and ours
1.2, with 2.2 knights on them against 2.7; v06 never MOVEs under knights (90 % of its contact turns at a
tower, 77 % topping up; 50 contact turns in its losses, 20 in its wins). Winners: income 8 with 3 mines and
11 upgrades, 12 waves, 33 top-ups (ours 93 in losses); the losers among the opponents hold 4 thin towers
too, so the thin line alone is not it.

Code (from 64e61fe): `Params.KITE`, `KITE_RANGE`, `KITE_COVER`; `MainBot.kite` (24 headings, the predicted
step farthest from the nearest knight, out of enemy tower range, under own cover when covered now) before
the touch rule; the snapshots record the fields; `StrategyParamsTest.kiteMovesAwayFromKnightsUnderTowerCover`;
`cr.bot.*` green with the v06 identity. Development sweep (`replays/bench/dev-kite-2026-11-03/`, 500 maps per
arm, both seats, seeds 10000-10499 and 11000-11499, against v06 and against `field` with the v06-vs-`field`
control 0.718 on both blocks): range 250 → 0.681/0.709 vs v06, 0.762/0.809 vs `field`; range 400 →
0.682/0.745, 0.717/0.762; range 500 → 0.720/0.739, 0.598 vs `field` on block 10000; cover 0 within noise.
Chosen: `KITE=1` (range 250, cover 1).

P2 screen on block 8 (216000-217999, reserved before the run; `screen.sh` with the G4 series: candidate and
v06 against `field` on the 2000 maps): G0 clean in every series (no slow turn at all; max candidate turn
36.9 ms); G1 S 0.6946 (CI 0.6784-0.7109), W/D/L 2752/53/1195, seats 1444/27/529 and 1308/26/666, 2000 of
2000 maps changed; G2 0.998 against 0.997 on `boss`, Δ +0.0015; G4 0.7466 against 0.7157 on `field`, Δ +0.0309
(CI +0.0120..+0.0497); G3 skipped. Summaries `g1.json`, `g2.json`, `g4.json`. About +1.6 rating points
head-to-head at scale 1.95. Records: the study README, the experiment README, ledger, BOTS (flags KITE and
INCOME_LATE), STATUS, SUMMARY, PLAN. Not done: the final evaluation (block 6, 412000-413999), the freeze
(v07), `submit`, `procCheck`, the architecture page, the commit. Raw reports copied to the main checkout.
The full suite then failed in `FileMergerTest`: the merged artifact had grown to 103,518 characters (limit
100,000) with the javadocs of the new flags. `FileMerger.merge` now leaves out whole-line comments (line,
javadoc and block-comment lines; the comment prefix of a "/* live-tunable */ code" line is dropped and the
code kept) and blank lines: 78,622 characters for the same code. `FileMergerTest.theConfigIdFollowsTheBotNotTheRunner`
changes code instead of a comment to move the config id. The artifacts of v01-v06 are unchanged (they are
rebuilt from their commits with the merger of the time); from the next build on, build and config ids are
computed on the stripped text. Full suite 21 classes, 0 failures; `.ai/project.md` (the submit row) with
the kit sync.

Final evaluation of the kiting candidate (the user's "yes"), evaluation block 6 (412000-413999) reserved
in the ledger before the run, `eval.sh` (the screen's series with `-PseedBase=412000`, reports in
`replays/bench/exp-2026-11-03-kite-eval/`): G1 S 0.6803 (CI 0.6641-0.6964), W/D/L 2692/58/1250, seats
1399/30/571 and 1293/28/679, 2000 of 2000 maps changed; G2 1.000 against 0.999 on `boss`, Δ +0.0010; G4
0.7675 against 0.7322 on `field`, Δ +0.0352 (CI +0.0163..+0.0542), 2000 of 2000 changed; G3 skipped. G0: 4
slow candidate turns in the first direct run (maps 412270-412280, max 73.8 ms), with 1 of v06 there and 4
of v06 in the mirror (max 106 ms, unchanged code); `recheck.sh`: the 30 maps 412260-412289 on one thread
with no slow turn (max 8.8 ms) and a quiet repeat of the direct series with identical outcomes in all 4000
games (0 candidate slow turns, 1 of v06) → pass. Summaries `eval-g1.json`, `eval-g1-rerun.json`,
`eval-g2.json`, `eval-g4.json`. S ≥ 0.60: the upload recommendation is met (about +1.5 rating points at
scale 1.95). Records: README (results), ledger, STATUS, SUMMARY, PLAN, `docs/local-screen.md` (the candidate
row). Not done: the freeze (v07), `submit`, `procCheck`, the architecture page, the commit. Raw reports
copied to the main checkout.

## 2026-11-03 — Freeze v07: kiting under knights as the default; artifact 4c7b0d04

The user's decision after the final evaluation. `cr.bot.v07.GreedyBot` with its own `RoutePlanner` and
`ApproachPlanner` is a copy of `current` (the `queenSteps` diagnostic dropped, as in the earlier copies);
`versions/v07.properties` is v06's snapshot with KITE=1; `Params.KITE` defaults to 1, so `current` plays as
v07 (`MainBotTest.withDefaultsCurrentPlaysAsV07` on the fixture seeds, 216000-216002 and 412000;
`withV06ParamsCurrentPlaysAsV06` with KITE=0). `BotFactory` and the local-games catalog know v07 (the default
opponent; v06 relabelled as the arena's selected version; 10 bots), `visualizer/local.js` falls back to v07.
The tests whose fixtures assume no kiting pin KITE=0 (the route, approach, stall-scan, LegScan and strategy
tests, the defence test). Full `./gradlew test`: 21 classes, 0 failures.

Artifact with empty PARAMS, the first built without comment and blank lines: sha256
`4c7b0d04aebdd27f6a9a6f07049f250e3035ba30311f98bde126173078a7a8e8`, 78,622 chars (limit 100,000), build
`b6b5f0f7`, config `c1fcf458`. procCheck vs v01 100 maps @5000: 200/200 identical to current, 198 wins, 0
timeouts, 0 kills, no extra, late or stderr lines, max first turn 372.0 ms, later 7.8 ms; vs boss 100 maps
@6000: 200/200 identical, 200 wins, 0 timeouts, max first turn 302.4 ms, later 10.5 ms
(`replays/bench/exp-2026-11-03-kite-eval/proccheck-v07-*.log`, copied to the main checkout). Kept copy
`artifacts/4c7b0d04/Player.java` (worktree and main checkout). Records: BOTS (versions, flags, artifacts),
STATUS, SUMMARY, PLAN, visualizer.md, bot-architecture.html (v07: the kiting section, the flow, the
pseudo-code, the versions table, the gaps and the directions), `.ai/project.md` (v00–v07) with the kit sync.
Not uploaded: the paste and the P1 placements are the user's; register the new agent as v07 upload 1
(pending) before downloading its games.

## 2026-11-03 — v07 upload 1: 26.42, rank 32; P1 needs the second upload

The user pasted `4c7b0d04` ("I pasted it, watch"). `discover-and-watch.sh` (`replays/arena/v07/bronze/upload-01/`)
with a fresh discovery file per attempt (the lesson of v06's upload 2): the new row at 20:47 (agent 6843218,
creationTime 20:45:49, 18 %, 14 wins of 14); registered as v07 upload 1 (pending), the discovery snapshots
moved into `upload-01/snapshots`; the watch by the new id: 45 % 25.25 at 20:50, 66 % 24.79, 88 % 26.13, 96 %
26.03, complete at 20:58:24 (score last updated 20:57:28): score 26.42, local rank 32 of 2290, 60 games,
41 wins (seat 0: 21 of 29, seat 1: 20 of 31), `eligibleForPromotion` false. `arena_games.py 6843218`: 60
games, marker b6b5f0f7 in all 60, 0 failures, 0 ties; `cgAttribute -Pbot=file:artifacts/4c7b0d04/Player.java`:
SAME 60/60, 9,301 turns. Two wins by opponents removed by the referee (916208555, 916208563); no boss game.
`arena_compare.py --candidate v07 --selected v06` (`arena-compare.json` beside the games): scale 1.89 on
sixteen uploads; v07 26.42, performance 26.14 ± 0.56 (opponents' median 24.95, 68.3 % wins); v06 mean 26.24,
25.71 ± 0.45; M 2.59; verdict "upload the candidate again" (+0.18 against 2M 5.18). Records:
`docs/arena-uploads.md` (new section), the registry, BOTS (Uploads, Artifacts), STATUS, SUMMARY,
`docs/local-screen.md` (v07 row). Raw arena files copied to the main checkout. Not committed (the user's call);
upload 2 of the same artifact is the user's paste.

## 2026-11-03 — v07 upload 2: 24.64, rank 108; P1 verdict: v07 selected by the policy, the local gain absent on the arena

The user pasted `4c7b0d04` again at 21:03 and said so at 21:30 ("ran it"); `discover-and-watch.sh`
(`upload-02/`) found the new row at once (agent 6843287, creationTime 21:03:58) with the placement
complete (score last updated 21:14:54; not watched): score 24.64, local rank 108 of 2290, 60 games, 42 wins
(seat 0: 21 of 30, seat 1: 21 of 30). Registered as v07 upload 2, 6843218 marked replaced. `arena_games.py
6843287`: 60 games, marker b6b5f0f7 in all 60, 0 failures, 0 ties; `cgAttribute` against the kept copy:
SAME 60/60, 9,615 turns; three opponents removed by the referee (916214881, 916214882, 916217955); no boss
game. `arena_compare.py --candidate v07 --selected v06` (`arena-compare.json` beside the games): scale 1.97
on seventeen uploads; v07 placements 26.42 and 24.64, mean 25.53, SD 1.26, rating 25.34 ± 0.43 (opponents'
median 23.14 in upload 2, 70.0 % wins); v06 mean 26.24, 25.76 ± 0.46; M 2.58 (10 df); verdict "not clearly
worse" (mean −0.71 against −2.58; rating −0.41 against −1.26): v07 is the selected version by the policy.
The arena does not show the local gain (P2 +1.5 head-to-head): recorded as a PV2 note in
`docs/arena-uploads.md` and a PLAN item (study v07's 120 games). Records: `docs/arena-uploads.md` (new
section), the registry, BOTS (versions, uploads, artifacts), STATUS, SUMMARY, PLAN, `docs/local-screen.md`
(v07 row), the architecture page (the v07 numbers and pills), the local-games labels. Raw arena files
copied to the main checkout. Not committed (the user's call).

## 2026-11-03 — Study of v07's arena games: the kiting leaves the towers' cover

The user's "study v07's games". `cgStudy` into `replays/study/features-v07-2026-11-03.csv`, `DeathTrace
<agent> all` for both queens (`replays/study/traces/all-v07-ours.txt`, `all-v07-opp.txt`, `v07-games.txt`;
copied to the main checkout); `docs/data/study-2026-11-03-v07-arena/v07.py` (`v07.txt`), which imports the
winners study's loader. Against v06's 120 games: wins 83 (87), deaths 26 (24), HP losses 11 (9), kills of
the enemy queen 56 (68); under knights v07 MOVEs on 75-89 % of the turns, loses 0.9 / 0.3 HP per contact
turn in losses / wins (v06 1.2 / 0.9), HP 58 at turn 100 (47); but 59 contact turns in its losses (50), 34 %
of them near a tower (90 %), top-ups 36 per game (73), 4 towers at 2,364 HP (5 at 3,180); chases of
50-130 turns in the loss list. Diagnosis: the cover condition binds only while covered, so the queen runs
out of range and the towers, which shoot the creep nearest to themselves, kill nothing; the local opponents
stand still under knights, which is why P2 rewarded it. Records: the study README, PLAN (the item closed,
the next one), STATUS, SUMMARY. Not committed.

## 2026-11-03 — Kiting bound to the towers (KITE=2): sweep, profiles, P2 screen against v07 passed (S 0.666)

The user's "kiting near the towers". Code (from 8c1e43d): `Params.KITE` 2 (bound), `KITE_PULL`, `KITE_MAX`;
`MainBot.kite`: with KITE=2 every step must be covered by an own tower, the score is the knight distance
minus pull × the tower distance (the standing position scored the same way, +5 to move), no covered step
means null (v06's flight); `kiteRun` counts consecutive kiting turns for the cap. `cr.tools.LocalProfile`
prints the behaviour under knights (contact turns, % near an own tower within 130, HP lost per contact turn,
% MOVE) from the referee's frames. Snapshots record the fields; `StrategyParamsTest.boundKitingStaysUnderTheTowersAndFleesOutOfReach`;
`cr.bot.*` green with the v07 identity.

Development sweep (`replays/bench/dev-kite2-2026-11-03/`, 500 maps per arm, both seats; `sweep-a.sh`,
`sweep-b.sh`, `dev-sweep.txt`): block 10000 against v06 / `field` (control 0.718): pull 30 → 0.739 / 0.854,
50 → 0.737 / 0.871, 100 → 0.785 / 0.915, 200 → 0.790 / 0.912, the cap 8 within ±0.005; block 11000: pull
100 → 0.808 / 0.907, 200 → 0.801 / 0.921; against v07 (the v07 mirror 0.500): pull 100 → 0.689 / 0.658 on
the two blocks, 200 → 0.681. `LocalProfile` (50 maps against v06): KITE=0 contact 35 turns, near a tower
91 %, 0.8 HP per contact turn, MOVE 0 %; KITE=1 45 / 39 % / 0.4 / 70 %; KITE=2 pull 50 43 / 67 % / 0.5 /
71 %; pull 100 40 / 87 % / 0.4 / 65 %; pull 200 41 / 89 % / 0.4 / 66 %. Chosen: `KITE=2,KITE_PULL=100`.

P2 screen on block 9 (218000-219999, reserved before the run; `screen.sh` against v07 with the `field`
series): G1 S 0.6663 (CI 0.6516-0.6809), W/D/L 2571/188/1241, seats 1308/94/598 and 1263/94/643, 2000 of
2000 maps changed; G2 1.000 against 0.999 on `boss`, Δ +0.0010; G4 0.9204 against 0.7835 on `field`, Δ
+0.1369 (CI +0.1225..+0.1513); G3 skipped. G0: 7 slow candidate turns in the first direct run (maps 218042,
218081-218092, max 132 ms) with 7 of v07 in the same run (max 94 ms); `recheck.sh`: the 60 maps 218040-218099
on one thread with no slow turn (max 17 ms) and a quiet repeat with identical outcomes in all 4000 games
and no slow turn on either side → pass. Summaries `g1.json`, `g1-rerun.json`, `g2.json`, `g4.json`. About
+1.4 rating points head-to-head against v07 at scale 1.97, with the caveat written before the screen that
the arena decides. Records: README, ledger, BOTS (the KITE=2 row), STATUS, SUMMARY, PLAN. Not done: the
final evaluation (block 7, 414000-415999), the freeze (v08), `submit`, `procCheck`, the commit. Raw reports
copied to the main checkout.

Final evaluation of the bound-kiting candidate (the user's "yes"), evaluation block 7 (414000-415999)
reserved in the ledger before the run, `eval.sh` (the screen's series with `-PseedBase=414000`, reports in
`replays/bench/exp-2026-11-03-kite2-eval/`): G1 S 0.6670 (CI 0.6522-0.6818), W/D/L 2562/212/1226, seats
1313/107/580 and 1249/105/646, 2000 of 2000 maps changed; G2 1.000 against 1.000 on `boss` with maps 414135
and 414136 dropped (4 timeouts of the `boss` process in the control series, 0.4 %), Δ 0.0000; G4 0.9153
against 0.7669 on `field`, Δ +0.1484 (CI +0.1331..+0.1637); G3 skipped. G0: one 50.1 ms candidate turn on
map 414083 against v07 (v07 had 4 slow turns there, max 91.6 ms) and one 50.6 ms turn on map 414137 against
`field`; `recheck-eval.sh`: both regions on one thread with no slow turn (max 5.4 and 13.6 ms), quiet repeats
of both series with identical outcomes in all 4000 games each and no slow turn on either side → pass.
Summaries `eval-g1.json`, `eval-g1-rerun.json`, `eval-g2.json`, `eval-g4.json`, `eval-g4-rerun.json`. S ≥ 0.60:
the upload recommendation is met (about +1.4 rating points head-to-head against v07 at scale 1.97). Records:
README (results), ledger, STATUS, SUMMARY, PLAN, `docs/local-screen.md` (the candidate row). Not done: the
freeze (v08), `submit`, `procCheck`, the architecture page, the commit. Raw reports copied to the main checkout.

## 2026-11-03 — Freeze v08: the kiting bound to the towers as the default; artifact 5c16d925

The user's decision after the final evaluation. `cr.bot.v08.GreedyBot` with its own `RoutePlanner` and
`ApproachPlanner` is a copy of `current` (the `queenSteps` diagnostic dropped, as in the earlier copies);
`versions/v08.properties` is v07's snapshot with KITE=2, KITE_PULL=100; `Params` defaults to those values, so
`current` plays as v08 (`MainBotTest.withDefaultsCurrentPlaysAsV08` on the fixture seeds, 218000-218002 and
414000; `withV07ParamsCurrentPlaysAsV07` with KITE=1, KITE_PULL=50). `BotFactory` and the local-games
catalog know v08 (the default opponent; v07 relabelled as the arena's selected version; 11 bots),
`visualizer/local.js` falls back to v08. Full `./gradlew test`: 21 classes, 0 failures.

Artifact with empty PARAMS: sha256 `5c16d925b0c4e20746484cbdfb7826e82b4bc1ed8dd9e1e3e1a5b8954b917df6`, 79,348 chars (limit
100,000), build `3f19aa6e`, config `c9dad766`. procCheck vs v01 100 maps @5000: 200/200 identical to current, 198
wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 545.1 ms, later 5.2 ms; vs boss 100
maps @6000: 200/200 identical, 200 wins, 0 timeouts, max first turn 475.7 ms, later 5.5 ms
(`replays/bench/exp-2026-11-03-kite2-eval/proccheck-v08-*.log`, copied to the main checkout). Kept copy
`artifacts/5c16d925/Player.java` (worktree and main checkout). Records: BOTS (versions, flags, artifacts),
STATUS, SUMMARY, PLAN, visualizer.md, bot-architecture.html (v08: the kiting section, the flow, the
pseudo-code, the versions table, the gaps and the directions), `.ai/project.md` (v00–v08) with the kit sync.
Not uploaded: the paste and the P1 placements are the user's; register the new agent as v08 upload 1
(pending) before downloading its games.

## 2026-11-03 — v08 upload 1: 27.85, rank 1 among the players, 3 of 7 against the boss; P1 needs the second upload

The user pasted `5c16d925` ("I pasted it, watch"). `discover-and-watch.sh` (`replays/arena/v08/bronze/upload-01/`):
the new row at 22:55 (agent 6843773, creationTime 22:54:56, 16 %); registered as v08 upload 1 (pending), the
discovery snapshots moved into `upload-01/snapshots`; the watch: 38 % 26.75 at 22:58, 61 % 28.04 (local rank 1)
at 23:02, 83 % 27.54, complete at 23:08:06 (score last updated 23:06:26): score 27.85, local rank 1 of 2291,
60 games, 42 wins (seat 0: 21 of 28, seat 1: 21 of 32), `eligibleForPromotion` false. The user asked whether
the games were being fetched, since a promotion mid-placement would move the live list: `fetch-loop.sh`
fetched the finished games every minute from 23:03 (42 of 43 at once), all 60 by 23:07, before the placement
completed; the game ids stay in the saved battle lists and `gameResult/findByGameId` serves them by id in
any case. `arena_games.py 6843773`: 60 games, marker 3f19aa6e in all 60, 0 failures, 0 ties
(`docs/data/arena-6843773-games-2026-11-03.json`). `cgAttribute -Pbot=file:artifacts/5c16d925/Player.java`:
SAME 60/60, 9,459 turns. Seven games against the boss (agent 1870318, rating 28.08 at the first and 27.90 at
the last), 3 won (916267498 59:0, 916269344 36:21, 916269626 72:22). `arena_compare.py --candidate v08
--selected v07` (`arena-compare.json` beside the games): scale 1.95 on eighteen uploads; v08 27.85,
performance 27.64 ± 0.60 (opponents' median 26.75, 70.0 % wins); v07 mean 25.53, 25.34 ± 0.43; M 2.58;
verdict "upload the candidate again" (+2.32 against 2M 5.16). Records: `docs/arena-uploads.md` (new
section), the registry, BOTS (Uploads, Artifacts), STATUS (entry, candidate, the boss), SUMMARY,
`docs/local-screen.md` (v08 row). Raw arena files copied to the main checkout. Not committed (the user's
call); upload 2 of the same artifact is the user's paste.

## 2026-11-03 — v08 upload 2: 28.13, rank 1, eligibleForPromotion true; P1 verdict: v08 selected

The user pasted `5c16d925` again ("I pasted it, watch"). `discover-and-watch.sh` (`upload-02/`): the new row at
23:14 (agent 6843829, creationTime 23:12:37, 31 %); registered as v08 upload 2 (pending), 6843773 marked
replaced; `fetch-loop.sh` fetched the finished games every minute (all 60 by 23:23); the watch: 58 % 24.46 at
23:17, 83 % 26.96 (rank 3) at 23:20, complete at 23:23:49 (score last updated 23:22:46): score 28.13, local
rank 1 of 2291, 60 games, 48 wins (seat 0: 30 of 35, seat 1: 18 of 25), `eligibleForPromotion` true.
`arena_games.py 6843829`: 60 games, marker 3f19aa6e in all 60, 0 failures, 0 ties; `cgAttribute` against the
kept copy: SAME 60/60, 9,087 turns; one opponent removed by the referee (916274351); one boss game
(916275323, rating 27.81), won 25:0. `arena_compare.py --candidate v08 --selected v07` (`arena-compare.json`
beside the games): scale 2.13 on nineteen uploads; v08 placements 27.85 and 28.13, mean 27.99, SD 0.20,
rating 27.59 ± 0.50 (opponents' median 23.93 in upload 2, 80.0 % wins); v07 mean 25.53, 25.42 ± 0.46; M
2.46 (11 df); verdict "not clearly worse" (mean +2.46 against −2.46; rating +2.17 against −1.36): v08 is the
selected version. A discovery snapshot at 23:24 still showed the row in Bronze with the flag true: the
promotion to Silver is CG's next step; by the policy the Silver agent is the next upload with its own
league and v08's baseline is rebuilt there. Records: `docs/arena-uploads.md` (new section), the registry,
BOTS (versions, uploads, artifacts), STATUS (selected version, entry, candidate, the boss), SUMMARY (the
"now" block rewritten), PLAN (the Silver item), `docs/local-screen.md` (v08 row), the architecture page (the
v08 numbers and pills), the local-games labels. Raw arena files copied to the main checkout. Not committed
(the user's call).

## 2026-11-04 — v08 in Silver: upload 3 (CG's promotion), placement 20.70, rank 2/200; 80 games fetched

The user: "we moved up to Silver, fetch the games for the current bot". Discovery
`arena_snapshot.py 6843829 aabzac silver <scratch path>` at 00:04: the row of aabzac in Silver (division 4) with
agent 6843976 (creationTime 2026-11-03 23:46:20, score last updated 00:02:36), percentage 100, inProgress
false, score 20.70, local rank 2 of 200, global 461, `eligibleForPromotion` false; 80 battles, all done, all
with our submission 41627919 — the same id as in upload 2's saved Bronze battle list, so the promotion kept
the submission. Registered as v08 upload 3 (league silver), upload 2 marked replaced; the discovery files
moved from `replays/arena/unknown/silver/agent-6843976/snapshots` into `replays/arena/v08/silver/upload-03/snapshots`;
`arena_snapshot.py 6843976 aabzac silver docs/data/arena-6843976-placement-2026-11-04.json` at 00:05 (the
same values). `arena_games.py 6843976`: 80 games, 53 wins, marker 3f19aa6e in all 80, 0 failures, 0 score
ties (`docs/data/arena-6843976-games-2026-11-04.json`). `cgAttribute -Preplays=replays/arena/v08/silver/upload-03/games
-Pagent=6843976 -Pbot=file:<main checkout>/artifacts/5c16d925/Player.java`: SAME 80/80, 15,934 turns, every
compared turn validated (`cgAttribute.log` beside the games). Seats 27 of 40 and 26 of 40; one opponent
removed by the referee (916284417); 50 opponents, median rating 18.73 at the fetch; the Silver boss is agent
1876720 (no pseudo, rating 21.87), 10 games, 4 won; 40 of the 80 games went to turn 250 (v08's Bronze
placements: 18 and 13 of 60). `arena_compare.py` (`arena-compare.json` beside the games): Silver scale 3.81
on this one upload, performance 20.88 ± 0.95; the Bronze report unchanged. P1: v08's first Silver
placement; the Silver baseline needs a second upload of `5c16d925` (the user's paste), and PV1/PV2 lapse with
the league change. Records: the registry, `docs/arena-uploads.md` (new section), BOTS (versions, uploads,
artifacts), STATUS (date and league, selected version, entry, the Silver boss), SUMMARY, PLAN (the Silver
item). The worktree's raw files `replays/arena/v08/silver/` copied to the main checkout. Committed with upload 4's
records in one commit (the user's request).

## 2026-11-04 — v08 upload 4 (Silver): 20.74, rank 3/200; the Silver baseline 20.72; the Silver M of one pair

The user re-pasted `5c16d925` ("re-uploaded once more; when it ends fetch another series, then commit in one
commit"). Discovery `arena_snapshot.py 6843976 aabzac silver <scratch path>` at 00:16: agent 6844095
(creationTime 00:14:42, submission 41628436), 21 %; registered as v08 upload 4 (league silver, pending),
upload 3 marked replaced; the discovery files moved into `replays/arena/v08/silver/upload-04/snapshots`.
`watch.sh` (beside the games; `placement-watch.log`): 23 % 18.66 (rank 29) at 00:17, 38 % 19.10, 55 % 19.69,
72 % 20.52, 88 % 21.30 (rank 1) at 00:29, 95 % 21.05, complete at 00:31:47 (score last updated 00:31:24):
score 20.74, local rank 3 of 200, global 462, `eligibleForPromotion` false. `inProgress` was false in every
snapshot of this placement; completion was read from percentage 100. `fetch-loop.sh` (`fetch-loop.log`):
`arena_games.py 6844095` every minute from 00:17, all 80 by 00:32: 80 games, 50 wins, marker 3f19aa6e in all
80, 0 failures, one score tie (`docs/data/arena-6844095-games-2026-11-04.json`). `cgAttribute` against the
kept copy: SAME 80/80, 16,757 turns, every compared turn validated (`cgAttribute.log`). Seats 29 of 45 and 21
of 35; two opponents removed by the referee (916295252, 916295352); 916297591 ended 28:28 on turn 250 and CG
ranked player 0 (the opponent) first, the sixth such game (`docs/rules/inferred.md`, now six); Silver boss
1876720 (21.87-21.97) 3 games, 1 won (916299584); 39 opponents, median 19.05; 40 of 80 games to turn 250.
`arena_compare.py --candidate v08 --selected v08` (`arena-compare.json` beside the games): Silver scale 3.58;
upload 3 20.74 ± 0.89, upload 4 20.90 ± 0.85; v08 mean 20.72, SD 0.03, pooled rating 20.82 ± 0.62; M 0.06
(1 df); the Bronze report unchanged. The baseline is complete; the Silver M from one pair is not a usable
margin (Bronze 2.46 on 11 df), so how to set it is left to the user (`docs/arena-uploads.md`, STATUS, PLAN).
Records: the registry, `docs/arena-uploads.md` (new section), BOTS (versions, uploads, artifacts), STATUS,
SUMMARY, PLAN, `docs/rules/inferred.md`. Raw files `replays/arena/v08/silver/upload-04/` copied to the main
checkout. Committed with the upload 3 records in one commit on the user's request.

## 2026-11-04 — Silver noise margin: Bronze's M 2.46 (the user's decision); `noiseMargins` in the registry

The user answered the open question of upload 4 ("M from Bronze, 2.46"). Until then `arena_compare.py` took M
from the league's own pairs only, so a Silver verdict would have used 0.06.

What changed:
- The registry's `noiseMargins` maps a league to a source league, the M recorded at the decision and the
  date. Entry: `noiseMargins.silver` = from bronze, M 2.46, decided 2026-11-04.
- The tool:
  - sets `noise.usedM` (the verdict's M) and `noise.borrowed`, and keeps the league's own `noise.M`;
  - prints both;
  - refuses (exit 2) when the source M is more than 0.005 from the recorded value, the source is not another
    known league, the source has no M, or the rule lacks M or decided.
- Test `test_a_league_can_borrow_the_noise_margin_of_another`: the own M rolls back early, the borrowed M asks
  for another upload; plus the refusals.

Checks:
- `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`: 45 OK.
- `node --test visualizer/tests/catalog.test.mjs`: 6 pass (the visualizer reads the uploads lists only).
- `python -B -I tools/arena_compare.py --candidate v08 --selected v08`:
  - Bronze unchanged (M 2.4644, 11 df, from 19 uploads of 8 versions);
  - Silver "M = 2 SD = 0.06; verdicts use M = 2.46 from bronze", not clearly worse against −2.46;
  - the report is in the scratchpad only; the `arena-compare.json` files beside the games stay as written.

Records:
- policy: `.ai/project.md` (the noise row, then sync to AGENTS.md); `docs/arena-uploads.md` (item 7 and a new
  section, Silver noise margin);
- STATUS (the Silver noise margin line), PLAN, SUMMARY.

## 2026-11-04 — `tools/arena.py`: one command for an upload; one layout of `replays/arena`; `route` → v04

The user asked for one tool they can run themselves ("structured and understandable") and pointed at the
mixed upload folders: `checks/` in v01-v03 only, no v04 but `route`, `*.sh` scripts in some. Asked about the
rename, they chose v04.

The tool:
- `tools/arena.py` has three commands:
  - `status`: the leaderboard row of `aabzac` and the registered upload it is; writes nothing;
  - `follow <label> [--artifact] [--selected] [--wait]`: save the live entry, wait for the new agent,
    register it, follow the placement and fetch games every minute, record the placement, fetch the rest,
    cgAttribute, comparison;
  - `fetch [--agent] [--no-attribute]`.
- Registration:
  - the label's next upload number in the league of the leaderboard row;
  - the submission from the agent's battle list;
  - `replaced` on the previous entry;
  - "CG's promotion" when the submission equals the previous entry's;
  - the artifact identity reused for known bytes, else from the new Gradle task `artifactInfo`
    (`cr.submit.ArtifactInfo`, a JSON line from `Build.of/config/params`; not shipped);
  - the kept copy written to `artifacts/<8 hex>/`;
  - a label's other configuration refused.
- A league change of the row during the placement:
  - becomes the label's next upload in the new league;
  - the old one gets `promotedTo` and `placement.lastPartial`.

  An agent change in the same league stops the command (exit 3). The same command resumes after an
  interruption.
- The registry is re-read and checked (`arena_paths.check_registry`, split out of `registry_entries`)
  before each write, which keeps its format and line endings.
- `arena_snapshot.snapshot` is split into `take` (the requests and raw files) and `write_summary`, so the
  watch writes a summary only for the agent it follows.
- Progress goes to the console and to the upload's `checks/arena.log`, with the captured output of the
  tools it ran.

Checks:
- Tests `tools/tests/test_arena_follow.py` (a simulated arena on a fake clock, a fake Gradle):
  - a paste during the follow;
  - a promotion during the placement;
  - another paste;
  - resume after an interruption;
  - another configuration under a label;
  - `status`.
- `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`: 51 OK.
- `./gradlew test --tests cr.submit.ArtifactInfoTest --tests cr.submit.BuildTest`: passed.
- `arena.gradle(["-q", "artifactInfo", "-Pfile=<main>/artifacts/5c16d925/Player.java"])` from Python on
  Windows printed sha256 `5c16d925…`, build `3f19aa6e`, config `c9dad766`, as in the registry.
- `python -B -I tools/arena.py status` live: agent 6844095 in Silver, 100 %, score 20.53, rank 5 of 201;
  registered as v08 upload 4, 80 games saved.

The layout (`docs/data/arena-layout-2026-11-04/`, `migrate.py` and `record.json`):
- Dry run, then `--apply` on the main checkout's `replays/arena` (main at 6722a27, clean). It moved 374
  files:
  - 47 top-level files of upload directories (logs, reports, `*.sh`) into `checks/`;
  - the 2 snapshots of `unknown/bronze/agent-6829912` into v03 upload 3;
  - 325 files from `route/` to `v04/`.
- The 2,738 file hashes are the same set before and after; every upload's digest is unchanged except
  v03 upload 3 (66 → 68 files).
- Checked afterwards: every upload directory holds `games`, `snapshots` and `checks` only, and all 1,310
  games of every manifest are at the manifest's `rawDirectory` with their sha256.

The rename in the tracked files:
- the registry's label v04 with `formerLabel` for agents 6836411 and 6836589;
- `replays/arena/route/` → `replays/arena/v04/` in their two games manifests and two placement summaries;
- the path in `CgStudyTest`;
- the two rows in `docs/BOTS.md` (Uploads);
- `arena_compare.py` now prints `label v04 (config 347b908d): placement 22.89 22.10, mean 22.50`.

Older DEVLOG entries, `docs/arena-uploads.md` sections and `docs/data/study-2026-11-03-losses/README.md`
keep `route` and the old file locations (the record maps them). Committed and fast-forwarded into master
on the user's request; until then the main checkout's registry still said `route` while its folder was
already `v04`.

Records: `.ai/project.md` (the row "Загрузка на арену одной командой" and the placement watch row),
`docs/arena-uploads.md` (procedure, Replay storage, Tools), PLAN, SUMMARY.

## 2026-11-04 — CgAttributeTest: v01's parameters from its snapshot (the test had failed since v06)

After the merge, the full suite in the main checkout, which has the replays, gave 147 of 148.
`CgAttributeTest.realPlacementGamesAreAttributedToTheBotThatPlayedThem` failed. It checks that
`current?<v01's params>` replays v01's placement games. Its hand-written subset
(`INCOME_TARGET=10,MAX_TOWERS=4,UNSTICK=0,ROUTE=0,MINES_FIRST=0`) was last updated at the v05 freeze.
v06-v08 then changed current's defaults: BARRACKS=2, BARRACKS_AFTER_TOWERS=4, TRAIN_SYNC=1,
THREAT_TOWERS_NEAR=2, THREAT_RADIUS=500, KITE=2 and KITE_PULL=100. The worktrees, without replays, skip
the test, so nobody saw it fail.

Evidence (main checkout):
- `cgAttribute` of v01 upload 1, all 60 games: SAME 4 of 60 with the old subset;
- SAME 60 of 60 with those flags at v01's values.

Fix:
- The test reads `PARAMS` from `src/main/resources/cr/bot/versions/v01.properties`, the snapshot that every
  new flag already records at v01's behaviour, so it cannot go stale again.
- With the two games copied into the worktree (and removed afterwards):
  `./gradlew test --tests cr.tools.CgAttributeTest` gave 8 of 8, the real-games case passed, not skipped.
- After the merge (master at 9a04817), the full suite in the main checkout passed 148 of 148, none
  skipped; the tools' tests passed too.

## 2026-11-04 — v08 upload 5 (Silver): 20.21, rank 6/201; the first run of `tools/arena.py follow`

The user re-uploaded v08 ("what if I run the current version again"). Asked about the order, they started
`python -B -I tools/arena.py follow v08` in the main checkout before the paste. Main's
`build/submit/Player.java` was v03's `d6266d41`, so the file to paste was the kept copy
`artifacts/5c16d925/Player.java`.

The run (`replays/arena/v08/silver/upload-04/checks/arena.log` until the registration, then
`upload-05/checks/arena.log`):
- 22:50, with `TimeoutError` retries from the leaderboard service: the live entry v08 upload 4 saved, a
  snapshot and 90 games. 10 of them were played after its placement (3 won). Then "paste the code".
- The user pasted after 22:56. `status` and a read of the old agent's battle list (both read-only, from
  this session): at 23:04 the leaderboard still showed 6844095 at 100 %; at 23:05 its battle list was
  empty, so the paste had reached CG.
- 23:06:49: the leaderboard showed agent 6847999 (created 22:59:16, already 43 %). The command fetched upload 4
  once more (nothing new), saved a snapshot of the new agent and registered it as v08 upload 5:
  submission 41637774, the kept copy's identity reused (same bytes), upload 4 `replaced`.
- Snapshots: 43 % 18.96 (rank 13) at 23:06; 65 % 19.18 at 23:11; 76 % 19.29 at 23:14; 86 % 20.02 (rank 6)
  from 23:17:53 to 23:23:53, with all 80 games finished from 23:18:53; 100 % at 23:24:50, score 20.21, local
  rank 6 of 201, global 465, `eligibleForPromotion` false.
- Fetches every minute (the first one, of 37 games, took five minutes under the timeouts). All 80 games had
  marker `3f19aa6e`, no failures; the manifest is `docs/data/arena-6847999-games-2026-11-04.json`.
- `cgAttribute` against the kept copy: SAME 80/80, 15,296 turns.
- `arena_compare.py`, without a verdict:
  - upload 5 at 60.0 % won and performance 20.27 ± 0.73;
  - v08 in Silver: placements 20.70, 20.74 and 20.21, mean 20.55, pooled 20.40 ± 0.42 over 250 games
    (scale 3.08);
  - noise: Silver's own M 0.59 (2 df); the verdicts use Bronze's 2.46.
- No failure and SAME 80/80, which is exit 0 by the tool's rule. The run took 35 minutes (22:50-23:25).

Details:
- Seats 28 of 43 and 20 of 37; 39 opponents, median 18.97; no opponent removed; 38 of 80 games to turn 250.
- The Silver boss (1876720, 21.87-21.99): 3 games, 1 won (916722076).
- 916719390: both queens die on turn 146, 0:0. The game result's ranks are [0, 1] with us as player 0,
  counted as a win.
- That game is why the snapshots' battle-list count says 47 wins and the manifest 48. The battle list gives
  both players position 0 there, and a check of every saved list shows the same for all five of our
  equal-score games (`docs/rules/inferred.md`).

Records:
- the registry: notes added to upload 5's placement and upload 4's `replaced`, by hand;
- BOTS (the v08 row, uploads 4 and 5, the artifact row), STATUS, SUMMARY, PLAN, `docs/arena-uploads.md` (new
  section), `docs/rules/inferred.md`.

The tool-written files of the main checkout were copied into this branch to commit. Seen in the run and left
for later (PLAN):
- the paste prompt does not name the file;
- it does not notice a paste the leaderboard has not listed yet;
- the next fetch counts from the start of the previous one.

## 2026-11-04 — `tools/arena.py follow`: the file to paste, a paste CG has not listed, the build checked before the registration

The user asked for the improvements left open after upload 5 right away.

Changes to `follow`:
- **The artifact first.** It is chosen, identified and checked against the label's configuration before
  the live entry is saved, so a wrong file or label stops before the paste.
- **The prompt** names the file to paste with its sha256 and build id. When `build/submit/Player.java`
  holds other bytes, it adds "not build/submit/Player.java, which holds other bytes (<sha>, <label>'s
  artifact)". At upload 5 main's `build/submit` was v03's.
- **A paste CG has not listed.**
  - If the save finds the live agent's battle list empty, the command says "CG has a paste already" and
    asks for no paste.
  - While waiting, it reads the old agent's battle list every minute. An empty list means "CG has the
    paste; waiting for it to list the new agent (do not paste again)" and gives the wait its full length
    again.
- **The build before the registration** (`check_build`). The new agent's first finished games are read,
  at most three, and the first one with a marker decides; a first finished game is waited for up to 10
  minutes. Another build stops the command: nothing is registered, and the message names the build's
  upload when the registry knows it. The replays stay under `unknown/`, where `arena_games` takes them
  after a registration. Empty `unknown/` directories are pruned after each fetch.
- **The watch** stops on games with another build's marker (`arena_games` failures "differs from
  registered build"). It counts the next fetch from the end of the last one, so a slow fetch is no longer
  followed at once by another.
- **Resume.** A complete entry without `attribution` (a follow stopped after the placement) resumes under
  its own label, as before; the docs now say so.

Tests in `tools/tests/test_arena_follow.py`, six new:
- a re-upload names the kept copy and warns about `build/submit`;
- a paste the leaderboard does not show yet is noticed;
- started after such a paste, nothing asks to paste;
- another build stops before the registration, the registry unchanged and the replay kept;
- the next fetch counts from the end: checked to fail with the old schedule on a copy;
- another build's games stop the watch.

`python -B -I -m unittest discover -s tools/tests -p "test_*.py"`: 57 OK.

Records: `.ai/project.md` (the row, then sync), `docs/arena-uploads.md` (Tools), PLAN, SUMMARY.

## 2026-11-05 — The architecture page checked against v08's code and rewritten

The user asked for an analysis of the current bot and for `docs/bot-architecture.html` to be brought in
line with it in every part (the pseudo-code, the target choice, the queen's movement), with what the bot no
longer uses removed or moved to the background. The bot's code has not changed since the v08 freeze
(da6384a); the page last changed in 20e2b8b, before the promotion to Silver. No code changed now.

Method: two read-only workflows over the page, the code (v08 defaults) and the records.
- **Audit:** 9 auditors by section group, each group's findings checked by a skeptic. 165 findings: 129
  confirmed, 35 partly (the correction adjusted), 1 refuted. By kind: 8 wrong, 57 imprecise, 33 stale,
  24 missing, 43 code quirks.
- **Review of the rewritten page:** 6 reviewers (651 claims checked) and 6 skeptics. 24 errors reported, 23
  kept and fixed (the refuted one was reworded for clarity anyway).
- Raw outputs, main checkout, gitignored: `replays/study/audit-2026-11-05-architecture/audit-findings.json`
  (sha256 41433eb9f907391f452b6f62c8e3b04684b64fec00c8a837ccaa7c1a1495fef8) and `review-errors.json`
  (c287f8fdf52740b8b88c51f1e6cbaeac637bb28f420cccd83672705e3a7af0ca).

What changed on the page:
- **State:** league Silver; v08's three Silver placements in a fact tile and in a Silver column of the
  versions table.
- **Rule order:** the lead and the flow give the order of `MainBot.play`: defence, kiting, touch rules,
  flight, the ladder via ROUTE, the idle home tower. The defence edge now covers "no eligible site", and
  TRAIN is drawn apart from the queen's command.
- **"Easy to miss":**
  - under threat the kiting now pre-empts the touch builds (stale since v07);
  - the ladder is recomputed every turn, so lost mines reopen their step;
  - a far BUILD is only a walk;
  - a double touch gives `touched` = −1.
- **Runner:** the six warm-up copies (with v08 the knight copy hits the defence rule) and v08's marker
  `TRAIN 3 15 1 9 10 10 6 14`, plus the SLOW timing.
- **Pseudo-code at v08's values:** the kiting threshold is ≥ 5 and the heading origin is stated. The target
  search follows the code: the two-mines step comes before the ladder check. Site gold and the player's gold
  are told apart, and the TRAIN cap is shown.
- **Target choice:** the filter of each ladder step. Unseen sites count as gold sites (225). The target is not
  stored, and the BUILD type has two uses.
- **"Движение королевы" (new):** which commands move the queen. Only the ladder BUILD goes through ROUTE; the
  defence, flight and idle walks go straight.
- **Defence:** the tower damage is 3 + ⌊(range − d)/200⌋, so a top-up raises it by a third, not a quarter.
  Creeps also lose 1 HP a turn. Towers are counted by centre distance, and the cap is not checked.
- **Kiting:** rewritten for KITE=2 first; v07's rule and study moved to the history.
- **ROUTE:**
  - the clean-walk test: each step's segment against range + 2, and the straight bound;
  - B and the thresholds of its quiet-step check;
  - 23 headings, 180° searched twice;
  - the landing ring r+33 and the same-B filter;
  - the plain BUILD fallback, which always applies when the queen stands in an enemy range.
- **Versions:** the table gains defence, kiting and walk columns. UNSTICK and KITE_COVER are marked inert in
  v08. The top-up sentence now says "worse than 700", not "loses to v04".
- **File map:** the planners' roles; `queenStep` serves ROUTE and kiting; rows for `cr/runner`,
  `cr/referee`, `cr/tools` and `FileMerger`.
- **Gaps:** the enemy-tower claim is corrected (ROUTE does avoid the range on the ladder walk). The turn-250
  HP race and the enemy queen are added. The top-up numbers carry their version.
- **"Особенности кода" (new):** nine behaviours that look unintended (below).
- **Directions:**
  - open ones first: the PV re-check in Silver, the HP race, untried queen safety, archers and giants, route
    steps 2-4;
  - the closed ones in their own table;
  - the base is v08, and PV lapsed in Silver.
- **History (collapsed):** UNSTICK, APPROACH, v07's kiting, v05's arena profile.

Code quirks put on the page, none fixed:
- the flight and the idle tower can choose an own tower whose centre is in an enemy tower's range, which the
  touch rule skips (`MainBot.java:106-108, 137`);
- the straight walk's unreachable B (`nextTurns` −1) ranks as "B within a turn" (`RoutePlanner.java:82-93,
  172-177`);
- a 2-3 MOVE plan sends its last prefix target, not the first (`RoutePlanner.java:105, 120-129`);
- the hysteresis compares headings exactly against a fan rebuilt from the new bearing
  (`RoutePlanner.java:97-101, 180`);
- +180° and −180° are searched twice (`RoutePlanner.java:99-101`; UNSTICK `MainBot.java:307-309`);
- `diverts()` lacks the MINES_FIRST branch (`RoutePlanner.java:240-243`);
- an exhausted mine out of sight keeps its last gold (`InputReader.java:73`);
- the mine phase with no known gold site returns −1 (`MainBot.java:275-278`);
- the warm-up reaches neither the kiting loop nor the flight (`CGRunner.java:102-104`).

Two fixes would not change the play: dropping the −180° duplicate (the last heading, never chosen) and
the warm-up (the runner only; a new artifact needs `submit` and both `procCheck`). The others change the
play and would be P2 candidates.

Stale comments and records found and not changed (comments do not reach the artifact):
- **Bot comments:**
  - `MainBot`'s class javadoc (no defence or kiting; "Trains whenever affordable"; ROUTE as the option) and
    `kite`'s javadoc (KITE=1 only);
  - `Params` comments: short version ranges (THREAT_RANGE, INCOME_LATE, APPROACH, TOWER_HP, UPGRADE) and
    "a quarter" at THREAT_TOWERS_NEAR;
  - `CGRunner.warmUp`'s "the flight from a knight (MOVE)";
  - `ApproachPlanner.nextTarget`'s "an unknown mine gives no next target" (InputReader never stores −1, and
    `InputReader.goldKnown` is never read).
- **Tests:**
  - `CGRunnerTest` runs "" and "ROUTE=1", the same configuration since v04 (its comment still says
    "UNSTICK with the defaults");
  - `StrategyParamsTest`'s javadoc links the absent `withDefaultsCurrentPlaysAsV05`;
  - `RoutePlannerTest.V02` sets MAX_TOWERS twice (8 wins);
  - the `HORIZON_SLACK` comment of `theSearchIgnoresTheClock` is out of date.
- **Records:**
  - `docs/BOTS.md`'s flags table gives the defaults the flags had when introduced (BARRACKS 1 and 0,
    THREAT_TOWERS_NEAR 0 and 400, TRAIN_SYNC 0, KITE 0) and cites absent `withDefaultsCurrentPlaysAsV02…V07`;
  - its `current` row ends "(= v05)";
  - `.ai/project.md` (the marker row) says a repeated site was never seen live, but v08's marker repeats
    site 10 in all its games.

Checks: the page opened in the built-in browser (a static snapshot). Both mermaid diagrams render as
flowcharts, there are no console messages, and all 33 internal links resolve. At 375 px there is no
horizontal scroll. Dark mode was not checked: the static snapshot always renders light, and the colour
tokens are unchanged. Docs only: no code changed and no tests run.

Records: SUMMARY, PLAN.

## 2026-11-05 — Study of v08's Silver games and of the local proxy against the Silver field

The user's "start the study", after the session's recommendation: a study of v08's 250 Silver games that
also re-checks the local proxy, whose validation (PV1/PV2) lapsed with the promotion. The quick pass the
same day (`cgStudy` only, scratch scripts) had suggested two things. The HP races are decided on turns
25-50. Giants are no special weakness once the opponents' ratings are accounted for (logistic scale 1.33).
The first held up only in part, the second not at all (below). Record: `docs/data/study-2026-11-05-silver/`
(README, `silver.py` → `silver.txt`, `start_hp.py` → `start_hp.txt`, `local-profiles.txt`).

**Inputs** (gitignored, main checkout; the commands are in the README):
- `replays/study/features-v08-silver-2026-11-05.csv` (sha256 8a2d927c827316e2f85b17ab037bcb10cfe8086739c649e4f3f02c5a49c6f421)
  and `features-v08-bronze-2026-11-05.csv` (ff28ef5d591050a456639074a3f6cbab704d0749d48156241638a021f7130ec0);
- `replays/study/traces/all-v08s-ours.txt` (a5f645fa7dfe868ccb85bf677eebd3495efbe7f2e9757d98921da24b61c3c0cd)
  and `all-v08s-opp.txt` (ffc38dbe3499452d29218d320d0142edd1efab8bfcb9323a68125cd15230cf9a), with the per-upload
  pieces beside them;
- `replays/bench/study-2026-11-05-silver/`: the bench reports `v08-vs-v08.json` (5ad0a9ee…), `v08-vs-field.json`
  (e85d7a8a…), `v08-vs-field-giants.json` (7db705c3…), `v08-vs-boss.json` (29e96e5d…), and the run logs
  `runs.log` (2e179b86…) and `runs-strided.log` (701902d9…). Development seeds 150000-150499 and 1 + 397k, k < 500.
  The ledger is not touched.
- The study ran in a worktree; `refs/referee-csj/config/level4/Boss.java` was copied there (sha256 a1a3f043…,
  identical).

**Tool changes** (the bot, `current` and the artifact unchanged; `cr/tools` is not shipped):
- `cr.tools.DeathTrace`: appended columns `kd` and `td` split each turn's HP loss by source, from two probe
  copies of the turn: enemy tower ranges set to 0, or enemy knights removed. The split misses the loss on 20
  of 4,944 turns with a loss. A `foe` flag traces the other seat, and the header ends with the traced agent.
  The parsers of the 2026-11-03 studies match without an end anchor, so they still read the new lines.
- `cr.tools.LocalProfile`:
  - **bug fixed.** `median()` filtered on "the last column" as the game length. That stopped being true in
    da6384a (2026-11-03), when the four under-knights columns were appended: from then on the turn-50/100/150
    medians, the waves and the game length were filtered on the MOVE share. Named column indices now.
  - The contact-turns median keeps its meaning (games with contact), and the records after da6384a quote only
    the under-knights line (`docs/data/exp-2026-11-03-kite2/`), which never used the filter. So no recorded
    number changes.
  - With stride 1 the fixed tool printed this study's first profile again, line for line.
  - New output: the first contact, the HP lost on turns 25-50, the games at the limit, the close ones, and the
    maps' starting HP. An optional seed stride.
- `build.gradle`: tasks `deathTrace` (`-Pagent -Pall -Pfoe -Preplays`, stdout) and `localProfile`
  (`-PbotA -PbotB -Pmaps -PseedBase -PseedStride`).
- `.ai/project.md` is not updated with the two tasks: its edit needs the kit's synchronizer, not run here.

**Results** (the README has the tables):
- **Outcomes.** 250 games: 153 won, 95 lost (61 deaths, median turn 166; 34 on HP at the limit), 2 draws.
  48 % reach the limit (Bronze 26 %). The starting HP sets how a game ends (28 % at the limit at 25-40 HP,
  68 % at 85-100), not the score (60-64 % in every band).
- **Damage.** Knights 7,083 of the 7,897 HP our queen lost, enemy towers 805.
- **The first wave.** First contact at turn 23-28; our second tower stands at turn 25 in every group.
  - One own tower then (86 games): 12 HP in 20 turns, score 48 %.
  - Two (132 games): 5 HP, 65 %. Three or more (28): 0 HP, 82 %.
  - The races we win build their lead there (+10.3 HP on turns 25-50; 70 of 85 ahead after turn 50).
  - The Silver boss: one tower at its first wave in 12 of 16 games; 6 of the 10 losses decided on turns 25-50.
- **The late game.** Races lost: the lead falls most on turns 200-250 (−6.8 mean).
  - 10 of the 34 were led after turn 200; there the queen lost 278 HP to knights, walking to build, topping
    up or kiting.
  - 21 of the 34 were lost by 10 HP or less.
- **Giants.** 62 of 250 games; score 40 % against 69 %.
  - The logistic scale fitted on these games is 3.16; Bronze's 1.33 fits far worse (log-likelihood −167.6
    against −154.6).
  - With 3.16 the performance rating is 19.02 ± 0.84 against giant players and 20.96 ± 0.52 against the rest;
    LR 4.66, 1 df, p 0.03, the scale re-fitted under each model.
  - With 1.33 the two are equal: that was the quick pass's claim, now withdrawn.
  - Against giants our first tower falls around turn 138, and the queen dies late (turn 196).
- **The strongest four** (the boss and three players at 20.9-21.7): 16.5 of 55.
  - Per contact turn our queen loses less (0.5 HP against their 0.8-1.1).
  - After turn 100 their knights reach her on 32 turns against 9 for ours near theirs. Income 6 against
    3, waves 10-13.5 against 6-7 (the boss: 10 against 11).
- **The proxy.** `MapGen`'s first draw is the starting HP, `Random(seed).nextInt(16)`.
  - Consecutive seeds barely move it, so local blocks play 1-6 of the 16 HP values. The study's block: 484 of
    500 at 35; the `field` calibration: all 200 at 35; P2's screen and evaluation blocks: 4-6 values each.
  - CG: all 16, median 65. The formula matches the start of all 250 replayed games.
  - With spread seeds (stride 397) the mirror reaches the limit in 90 % of the games, 70 % of those close
    (Silver 48 %, 33 %); `field` 58 % (21 % on the 35-HP block); `boss` 0 %.
  - The first contact is local-like everywhere (turn 19-24, one tower, 5-7 HP).
  - No local opponent plays giants as the field does (`field?GIANTS=1` loses 94 %). `field` out-expands the
    strongest four (income 8, 18 waves) but never kites.

**What follows** (the README; the user's decisions):
- PV3 proposed:
  - P2's series spread over the starting HP, with a seed stride in `bench`, `bench_pair.py` and the ledger
    (new blocks in their own seed range);
  - the panel kept, with what each opponent stands for recorded;
  - giants and the late game of strong economies recorded as unrepresented, judged by the arena.
- Candidates in order:
  1. a second tower before the enemy's first wave;
  2. holding an HP lead after turn 200;
  3. a giants response, once a local giant opponent exists;
  4. the economy against the strongest.

Checks: `./gradlew compileJava` and `./gradlew test` (148 tests, 0 failures, 3 skipped for want of the arena
replays in the worktree: CgAttributeTest, CgStudyTest and CgViewReplayTest's corpus tests). The page's tags
balance, and in the built-in browser (a static snapshot) the directions table renders with no console
messages. No commit (not asked).

Records: STATUS, SUMMARY, PLAN, the architecture page's directions.

## 2026-11-05 — PV3 adopted: P2's blocks move to strided seeds; the panel's coverage recorded

The user's decision on the Silver study's proposal ("Да, принять PV3"). PV3 renews P2's proxy validation
for Silver (PV1/PV2 lapsed with the promotion). It has two parts:
- the screen and evaluation blocks move to strided seeds, so every block plays all 16 starting HPs;
- the record of what each opponent represents in Silver, and what none of them does (giants, the late game
  of strong economies), whose candidates the arena judges.

Policy text: `docs/local-screen.md` (status, PV3 section, seeds table, commands) and `.ai/project.md`
(P2 section and the promotion table). `AGENTS.md` and `.ai/kit.lock.json` were regenerated by
`python -B -I .ai/sync.py sync . --source C:/Disk_D/Programming/CG/cg-agent-kit`. `sync` keeps the locked kit
commit f4a5bd63, which is also the local kit's HEAD. Only the `AGENTS.md` digest changed in the lock, and
`check` reports OK.

**Tooling:**
- `cr.runner.BenchmarkRunner`: an optional eighth argument `seedStride` (`./gradlew bench -PseedStride=397`).
  - The maps are seedBase + stride k; a stride below 1 is refused.
  - The report records `seedStride`, and the summary line prints the seeds when the stride is not 1.
  - Without it nothing changes.
- `tools/bench_pair.py`:
  - a report's seeds are seedBase + seedStride k; a report written before PV3 has no `seedStride` and reads
    as stride 1;
  - a non-positive or non-integer stride is invalid;
  - paired reports must agree in base, stride, count and turnMs;
  - the summary's inputs carry the stride.
- Tests:
  - `tools/tests/test_bench_pair.py`: strided pairing in both modes, a stride that does not match the games,
    a stride mismatch between paired reports, the default stride of an old report;
  - `cr.runner.BenchmarkRunnerTest` (new): the strided seeds and the recorded stride, consecutive seeds
    without a stride, a stride of 0 refused.

**The pools** (`docs/data/seed-ledger.json`; the 18 used blocks unchanged):
- `screen-pv3`, block k = 1000000000 + 1000000 k + 397 i, i < 2000; `evaluation-pv3`, block k =
  2000000000 + 1000000 k + 397 i. Both next at k = 0; every seed stays below 2^31 for k < 140.
- The consecutive pools `screen` and `evaluation` are closed; their verdicts stand.
- Checked with `docs/data/study-2026-11-05-silver/start_hp.py`'s formula: every block k < 20 of both pools
  plays all 16 starting HPs, 110-143 maps each of 2000 and 23-41 each of the first 500, which the process
  opponents play.
- The other map features do not depend on the stride. A throwaway MapGen check (scratchpad, not kept)
  compared four seed sets: the 1,400 CG seeds of the manifests, the old screen block 0, 1 + 397 k and PV3
  screen block 0.
  - The same in all four: 24 sites, gold 253 per site, max mine size 2.56-2.57, radius 74.9-75.1, queen 0
    at x 221-223.
  - Only the mean starting HP differs: 62.9 on CG, 69.6 on the old block, 62.4 strided.

Checks:
- `./gradlew test`: 151 tests, 0 failures, 3 skipped (the corpus tests that need the arena replays, absent
  from the worktree).
- `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`: 59 OK.
- The visualizer's node tests: 18 of 18.
- End to end on development seeds 1 + 397 k, k < 20 (`replays/bench/pv3-check-2026-11-05/`, main checkout):
  `current` against v08 and the v08 mirror through `bench -PseedStride=397`, then `bench_pair.py direct
  --mirror`. It reads "seeds 1 + 397 k, k < 20", S 0.5000, 0 changed maps, pass: `current` still plays as v08.

No candidate was screened, so no PV3 block is used yet.

## 2026-11-05 — The first-wave tower (WAVE_TOWERS, TOPUP_FROM): loses on the development seeds, not screened

The user's "Да, начинай": the Silver study's first candidate (`docs/data/study-2026-11-05-silver/`). Hypothesis:
a second own tower before the enemy's first knight wave cuts the first-contact HP loss and wins more HP races.
In Silver one tower meets the wave in 86 of 250 games, with 12 HP lost in 20 turns and a score of 48 %; two
towers lose 5 HP and score 65 %. v08's second tower comes at turn 25, after about six top-ups of the first.
Record: `docs/data/exp-2026-11-05-first-wave/` (README, `sweep.sh`, `sweep_table.py` → `sweep.txt`,
`profiles.txt`).

**Code** (`current`, off by default, so `current` still plays as v08):
- `Params.WAVE_TOWERS=N`. While an enemy knight wave is coming (`MainBot.knightWaveComing`: an enemy knight
  barracks trains or enemy knights are on the board) and fewer than N own towers stand, the ladder sees
  the income target as met, so towers come before the income phase. The queen neither upgrades a touched
  mine nor tops up a touched tower.
- `Params.TOPUP_FROM=N`: the touch top-up waits until N own towers stand.
- Both are written as 0 into the snapshots v01-v08 (`BotFactoryTest` requires every field there).
- Tests: `StrategyParamsTest.waveTowersBuildTheSecondTowerBeforeTopUpsAndMines` and
  `topUpFromWaitsForTheTowerCount`. `StrategyParamsTest`, `MainBotTest` (the identity of `current` with
  v08 and the older snapshots) and `BotFactoryTest` pass.

**Development sweep**: seeds 1 + 397 k, k < 500, 8 threads, 50 ms. Raw reports in
`replays/bench/dev-first-wave-2026-11-05/` (main checkout, gitignored):
- ctrl-field 0b6a9e1a…, wave_towers-2-v08 93874d66…, wave_towers-2-field 1d569e5f…, wave_towers-3-v08 6b00cd7c…,
  wave_towers-3-field c72c4293…, topup_from-2-v08 a3282731…, topup_from-2-field 068c8d6d…;
- the combined arm: …-v08 a086c980…, …-field 013773bd….

| Arm | S against v08 | Δ against `field` |
| --- | --- | --- |
| `WAVE_TOWERS=2` | 0.4675 (0.4344-0.5006) | −0.0370 |
| `WAVE_TOWERS=3` | 0.3135 (0.2817-0.3453) | −0.0940 |
| `TOPUP_FROM=2` | 0.4620 (0.4292-0.4948) | −0.0335 |
| both (2, 2) | the same games as `WAVE_TOWERS=2` | |

`v08` against `field` scores 0.9315 here. The arms had 1-8 slow turns in these series, but no gate is judged
on development seeds.

**Profiles** (`LocalProfile`, 200 maps 1 + 397 k against v08):
- The arms meet the first wave with two towers (v08: one), at turn 23.
- The 20-turn loss: median 3 against 5 HP, but mean 7.3 and 8.2 against 7.8.
- At turn 50 the arms' towers hold 1,464 and 1,436 HP against v08's 1,648.
- The queen dies in 36 games of 400 against 18.

**Verdict:** every arm fails the development bar (S < 0.50, Δ < −2 pp against `field`); no screen, no PV3
block used, the flags stay off.
- The arena correlation probably stands in for the opponent's timing: the one-tower games met the wave
  earlier (turn 23 against 28).
- In Silver a single tower loses more at the first contact (12 HP) than in any local series (5-7 HP); the
  Silver races lost at the limit faced 7 enemy knights at turn 25, those won 4.
- No local opponent sends such a wave. This is a limit of the panel beside giants (the README says so; PV3's
  record is left as it is until the user decides).

Records: BOTS (flags table), STATUS, SUMMARY, PLAN, the architecture page (directions, parameters), the
Silver study's README (the candidate's outcome).

## 2026-11-05 — Holding an HP lead late (LATE_HOLD=200): passes the P2 screen on PV3 block 0, S 0.527 against v08

The user's "Да, начинай": the Silver study's second candidate. Evidence from the traces of the 10 races lost
at the limit from a lead after turn 200:
- In the last 50 turns the queen lost 292 HP: kiting 111, topping up under knights 94, walking to a tower
  under knights 73, the rest building in place or walking to a mine.
- In seven of the ten the ladder reopened after turn 200 (mines ran dry) and walked her out to a mine with
  no knight near. The others walked to tower sites.

Record: `docs/data/exp-2026-11-05-late-hold/`: README, `sweep.sh`, `sweep_table.py` → `sweep.txt`, `screen.sh`,
`rerun.sh`, `same_games.py`, and the `bench_pair.py` summaries `g1*.json`, `g2-rerun.json`, `g4*.json`.

**Code** (`current`, off by default):
- `Params.LATE_HOLD=T`: from turn T, while `s.hp[0] > s.hp[1]` (the limit's score), the ladder has no target,
  so the idle rule builds the own tower nearest home. The defence builds only on a touched site.
- `LATE_HOLD=0` is written into the snapshots v01-v08.
- Test: `StrategyParamsTest.lateHoldKeepsTheQueenHomeWhenAheadLate`; the identity tests pass.

**Development sweep** (1 + 397 k, k < 500; raw reports in `replays/bench/dev-late-hold-2026-11-05/`):
- T = 100: 0.4830 against v08, +2.15 pp against `field`;
- T = 150: 0.5310, +2.25 pp;
- T = 200: 0.5310 (0.5190-0.5430), +1.25 pp;
- T = 225: 0.5110, +0.40 pp.

200 went to the screen alone: it ties 150 against v08 with the narrower interval, changes the least, and aims
at the arena's leads lost after turn 200.

**Screen** on PV3 screen block 0 (1000000000 + 397 k; the ledger's first `screen-pv3` entry). Raw reports in
`replays/bench/exp-2026-11-05-late-hold/` (main checkout, gitignored), sha256:

| report | sha256 |
| --- | --- |
| `direct.json` | cb204b67… |
| `direct-rerun.json` | 0db2dfd9… |
| `mirror.json` | e2c7e82d… |
| `boss-cand.json` | 749661d8… |
| `boss-cand-rerun.json` | 2d843be5… |
| `boss-ctrl.json` | f58ffd74… |
| `field-cand.json` | 1eb4e035… |
| `field-cand-rerun.json` | 3e6abc76… |
| `field-cand-rerun2.json` | 174b8244… |
| `field-cand-rerun3.json` | d681bdb1… |
| `field-ctrl.json` | e669e20b… |

Results:
- **G1:** S 0.5269 (CI 0.5208-0.5329), 665 of 2000 maps changed against the mirror (a strategy candidate).
- **G2:** Δ 0.0000 against `boss` (1000 of 1000 each).
- **G4:** Δ +0.0146 (CI +0.0105..+0.0187) against `field`: 0.9275 against 0.9129.
- **G3:** skipped (no `old`).
- **G0** by quiet repeats; every repeat played the same games (`same_games.py`: 0 of 4000 differ, apart from
  the six boss timeouts).
  - First runs: the candidate had 3 slow turns in the direct series and 1 against `field`. v08 had 5 in the
    direct series and 7 in its mirror. They fell on runs of neighbouring maps.
  - Boss: 6 boss timeouts made the first series invalid (more than 1 % of the maps).
  - Repeats: direct at 8 threads was clean. Field had 2 slow turns at 8 threads and 18 at 4, none at 2
    (max 9.6 ms). Boss at 2 threads was clean.
  - The host is an Intel Core Ultra 7 155U laptop (two performance and ten efficiency cores, an IDE and a
    browser open). Threads on the efficiency cores stall; 2 threads do not.

**Verdict:** passes the screen; the local champion by the policy.
- S < 0.60, so no upload recommendation: about +0.14 rating points at the Bronze scale, +0.34 at Silver's,
  inside M = 2.46.
- PV3: the mirror over-weights close HP races, so `field`'s +1.5 pp is the more representative gain.
- `current`'s defaults are unchanged (LATE_HOLD=0). Whether it becomes the default, the final evaluation, a
  freeze and any upload are the user's decisions.

Checks:
- `./gradlew test`: 154 tests, 0 failures, 3 skipped (the corpus tests, no arena replays in the worktree).
- The tool tests: OK.
- `./gradlew submit` with all three new flags off: 80,245 characters of 100,000.

Records: BOTS (flags table), STATUS, SUMMARY, PLAN, the architecture page, the ledger, the Silver study's README.

## 2026-11-05 — Freeze v09: the late hold (LATE_HOLD=200) as the local champion and the current default, not uploaded

The user's answer to "make LATE_HOLD=200 the default of current without an upload": "Да, по умолчанию". The
defaults of `current` always equal a frozen snapshot (`BotFactoryTest`), so the default comes as a freeze. P2
screen: `docs/data/exp-2026-11-05-late-hold/`.

- **Code:**
  - `cr.bot.v09.GreedyBot` with its own `RoutePlanner` and `ApproachPlanner` is a copy of current: the package,
    the class name, `name()` "v09", and no queen-step counter, as in the earlier frozen copies.
  - `versions/v09.properties` is v08's snapshot with LATE_HOLD=200, and `Params.LATE_HOLD` defaults to 200.
  - `BotFactory` creates and describes v09.
  - The local-games catalog lists v09 as the frozen local champion, v08 as the arena's selected version, and
    v09 as the default second side (`LocalGames`, `visualizer/local.js`).
- **Tests:**
  - `MainBotTest.withDefaultsCurrentPlaysAsV09` checks the fixture seeds and PV3 screen block 0's first maps.
  - `withV08ParamsCurrentPlaysAsV08` runs `current?LATE_HOLD=0`.
  - The older identity constants (V02, V05, V06, V07) gained LATE_HOLD=0.
  - `BotFactoryTest` checks the chain v08 → v09 and that the live defaults are v09's.
  - `LocalGamesTest`: 12 choices, default v09.
  - `StrategyParamsTest.lateHoldKeepsTheQueenHomeWhenAheadLate` sets v08's rule explicitly and checks the new
    default.
- **Results:** 155 Java tests, 0 failures, 3 skipped (the corpus tests); the visualizer's node tests 18 of 18;
  the tool tests OK.
- **Artifact:** `./gradlew submit` with empty PARAMS: 80,247 characters, now v09's play. It is not kept and not
  checked by `procCheck`, since there is no upload.
- **Not done:** no final evaluation (the `evaluation-pv3` pool is untouched), no upload. v08 stays the selected
  version and the rollback artifact stays `5c16d925`. The next P2 candidates are screened against v09.
- **Records:**
  - BOTS: the v09 row, the flags text (defaults play as v09), and the stale "(= v05)" of the `current` row
    corrected;
  - STATUS, SUMMARY and PLAN;
  - the architecture page: the versions table and the parameters;
  - `docs/visualizer.md` and `.ai/project.md` (v00-v09; `AGENTS.md` resynced at the locked kit commit);
  - the experiment's README.

## 2026-11-06 — A rival like the strongest Silver players: `field` with kiting, two mines first and capped giants (R0)

The user's "Да, начинай" to the proposed next step: a local opponent that plays like the strongest Silver
players, so that economy and giant candidates can be measured. Record: `docs/data/exp-2026-11-06-rival/`:
- `README.md`;
- `target.py` → `target.txt`;
- the scripts `calib1.sh`, `grid1.sh`, `grid2.sh`, `grid3.sh`, `ladder.sh`;
- their outputs, in `runs.txt`.

**Target:** the four agents rated 20.5+ in v08's Silver games against v08:
- their score 70 %;
- turn 100: income 6, 3 mines, 3 towers at 1,916 HP;
- 11 knight trainings, 1 giant (giants in 36 of 55 games, the giant barracks ordered at turn 84);
- the opening M M BK;
- under our knights, only 14 % MOVE and 1.07 HP per contact turn.

**Code** (not shipped; `cr.bot.field`). New `FieldParams` knobs, all off by default:
- `KITE=1` with `KITE_RANGE`, `KITE_PULL`: v08's kiting (`FieldBot.kite`, a copy of `MainBot.kite` with KITE=2);
- `MINES_FIRST`;
- `GIANT_TURN`;
- `GIANTS_MAX`, a counter of the giant trainings the bot ordered.

v08 against the default `field` on 1 + 397 k, k < 500, plays the same 1000 games as the first-wave sweep's
control, after the kiting and after the other knobs (`same_games.py`: 0 differ). Tests:
`FieldBotTest.kitingStaysUnderTheTowers` and `openingGiantTurnAndGiantCap` (`FieldBotTest` 4 of 4).

**Calibration** (v09 against the variant on 1 + 397 k; raw reports in `replays/bench/dev-rival-2026-11-06/`, main
checkout, gitignored):
- kiting alone lifts the ladder from 0.93 to 0.83;
- two mines first and giants from turn 80, at most 2: 0.80;
- with TOWER_HP=700 (R0): **0.706**, 0.703 on 500 maps.

Around R0 every knob was the same or worse (0.70-0.88): 3/5/6 towers, income 6 or 10, the giant turn 60/100, the
cap 1/3/4, no giants (0.76), no kiting (0.84), TOWER_HP=800 (0.88), the kiting pull and range. The ladder
plateaus near 0.70, far from the strongest four's 70 % against v08.

**R0's profile** against v09 (500 maps) next to the target:
- turn 100: income 5, 3 mines, 4 towers at 2,276 HP;
- 13 knight and 2 giant trainings;
- 74 % of the games at the limit (target 44 %);
- under knights 66 % MOVE (target 14 %) and 0.5 HP per contact turn (target 1.07).

**Validation, the version ladder against R0** (500 maps each; `ladder-v05.json` … `ladder-v09.json`, sha256 cacb45c8,
5df9fdf3, 898da981, 7bc41fd4, a1d37802): v05 0.269, v06 0.372, v07 0.412, v08 0.651, v09 0.703.
- The logit steps: v06 +0.48, v07 +0.17, v08 +0.98, v09 +0.24.
- They give the Bronze arena's order of steps (v06 +0.85, v07 −0.71, v08 +2.46 on the means). P2's direct S at
  the time put v07's step first (0.680 against v06).
- Three steps are a small sample, and R0 still gives v07 a gain where the arena showed none.

**Proposal (PV4, the user's decision):** R0 as P2's gate G5, Δ ≥ −2 pp on the block's 2000 maps, in-process. What
it does not represent is recorded in the README: the strongest players' strength, their low kiting, the
games decided before the limit. Policy text unchanged until the user decides.

Records: BOTS (the opponents), STATUS, SUMMARY, PLAN, the architecture page (giants), the README.

## 2026-11-06 — PV4 adopted: the rival R0 as P2's gate G5 (spec `rival`)

The user's decision on the proposal of `docs/data/exp-2026-11-06-rival/` ("Да, принять PV4").

**Gate G5:** Δ against R0 ≥ −2 pp on the 2000 maps of the block, in-process (8 threads, 50 ms), as G4.
- P2 now has gates G0-G5, and the upload recommendation asks for G0-G5 on the evaluation block.
- PV4 lapses as PV1 does.
- What R0 does not represent is recorded with it: the strongest players' strength (R0 29 % against v09, they 70 %
  against v08), their low kiting (14 % MOVE against R0's 66 %), and the games decided before the limit (R0 at the
  limit in 74 % of the games, they 44 %).

**The spec `rival`:**
- `BotFactory.create`/`describe` build `FieldBot` with `FieldParams.RIVAL`
  (`KITE=1,MINES_FIRST=2,TOWER_HP=700,GIANTS=1,GIANT_TURN=80,GIANTS_MAX=2`) before any overrides, so a report records the
  full configuration as "rival …".
- `BotFactoryTest.rivalIsTheFieldBotWithTheRivalParameters` checks the description and that three games equal those of
  the spelled-out `field?…` spec.

**Policy text:**
- `docs/local-screen.md`: the status, the opponents table, the PV4 section, the gates table, the upload
  recommendation, and the commands (the example's control is now v09, the local champion);
- `.ai/project.md`: the P2 section and the promotion table, with `AGENTS.md` resynced at the locked kit commit
  f4a5bd63 (`check` OK). The bench row's list of specs that take parameters is corrected: it named only `current`
  and `v01`, while v01-v09, `field` and now `rival` take them (`submit`, `boss`, `old` and `v00` refuse them).

The verdicts before PV4 stand; v09 against R0 on the development seeds was +5.2 pp over v08's (the rival experiment).

Records: BOTS (the opponents), STATUS, SUMMARY, PLAN, the rival README, the architecture page.

Checks: `./gradlew test` 158 tests, 0 failures, 3 skipped; `tools/tests` OK; the visualizer's node tests 18 passed;
the architecture page's tags balance; `.ai/sync.py check` OK. Nothing committed.

## 2026-11-06 — The late income against the rival R0: four development sweeps, five towers with the safe late income screened

The user's choice after PV4 ("Да, начинай": the income first, the giants next). Everything is in
`docs/data/exp-2026-11-06-income/` (README, `sweep.sh`, `sweep_table.py`, `sweep.txt`, `profile.sh`, `profile1.txt`,
`screen.sh`). Raw reports are in the main checkout: `replays/bench/dev-income-2026-11-06/` (68 development series)
and `replays/bench/exp-2026-11-06-income/` (the screen).

**Starting point:** commit 7e5e346 with the uncommitted rival and PV4 changes; each report records the status and the
sha256 of the changes.

**The profile tool.** `cr.tools.LocalProfile` gains the turn-200 line and an economy line: own mines built, upgrades,
mines torn down (gold left on the site) or depleted, the gold mined. v09 against R0 mines 723 gold a game with 4.6
mines built; R0 mines 1,204 with 8.1, and still loses 70 % of the games.

**The hypothesis and criteria** were written into the README before the first sweep. An arm is a candidate if, on the
development seeds 1 + 397 k (500 maps), it gains ≥ +2 pp against R0, scores S ≥ 0.50 against v09 and loses at most
2 pp against `field`. The best such arm goes to the P2 screen on `screen-pv3` k = 1.

**The sweeps** (22 arms, each against v09, R0 and `field`; the tables are in the README):
1. `INCOME_LATE` 4-8: +1.3..+1.9 pp against R0, S 0.478-0.485 against v09, ≈ 0 against `field`. `UPGRADE=1` changes
   19 of 500 maps (the touch rule already fills a new mine).
   - The profile: the income rises 5-8 %, about one wave. In the mirror our queen dies 63 times per 1000 games
     instead of 47.
   - The late phase starts when the ladder is complete, and the ladder has made our half's sites towers.
2. Safety conditions on the late walks, new flags off by default: `LATE_COVER`, `LATE_HALF`, `LATE_CLEAR`.
   `LATE_CLEAR=1000` brings the mirror to 0.498 and keeps +1.95 pp against R0.
3. The tower-mine balance and our own giants. New flags `GIANTS`, `GIANT_TURN` and `GIANTS_MAX`, off by default, play
   as R0's giants.
   - `MAX_TOWERS=5,INCOME_LATE=6,LATE_CLEAR=1000`: S 0.5090 against v09, +3.35 pp against R0, −0.20 pp against
     `field`, the first arm to meet the criteria.
   - Four towers lose the mirror (0.467), and mines before the towers lose (target 4: 0.481; target 5: 0.402).
   - Our giants lose heavily: 0.379 against v09, −21.6 pp against R0, −9.5 pp against `field`.
4. The neighbourhood of five towers.
   - Five towers alone lose (0.471, −4.0 pp against R0).
   - Without `LATE_CLEAR` the income loses the mirror (0.462).
   - Targets 4 and 8 with `LATE_CLEAR=1000` score 0.463 and 0.495; `LATE_CLEAR=600` scores 0.5035 and +3.65 pp.
   - So the mirror stays near even across the family, and the best arm's 0.509 is in part the pick's luck.
   - The pick rule, stated before sweep 4: the highest S against v09 among the arms meeting the criteria.

**Code** (all new flags off, `current` plays as v09):
- `Params`: `LATE_COVER`, `LATE_HALF`, `LATE_CLEAR`, `GIANTS`, `GIANT_TURN`, `GIANTS_MAX`;
- `MainBot`:
  - `lateSite` takes the conditions;
  - new `clearOfKnights`;
  - the giant barracks before the ladder's next site and on a touched free site;
  - `train` trains the giant barracks first and saves for it; the knights' sync counts only knight barracks, which
    changes nothing without a giant barracks;
- the snapshots v01-v09 record the six fields at 0;
- tests `StrategyParamsTest.lateIncomeSafetyConditions` and `giantsBarracksAndTraining`.

**The P2 screen** (`screen.sh`), PV3 screen block 1 (1001000000 + 397 i, i < 2000), candidate
`current?MAX_TOWERS=5,INCOME_LATE=6,LATE_CLEAR=1000` against v09:
- G1 **fails**: S 0.5016 (CI 0.4898-0.5135), 1,769 of 2,000 maps changed against the mirror.
- G4 passes: +0.31 pp against `field`.
- G5 passes: +1.79 pp (CI +0.48..+3.10) against R0, half the development estimate.
- G2 not established. The candidate scored 999 of 1,000 against `boss`, but `boss` timed out on 48 of 500 maps, a run
  of consecutive seeds (host load), so the series is invalid.
- G0 not established: 5 slow candidate turns at 8 threads, on neighbouring maps and on both sides; v09's mirror and
  R0 control had them too.
- Neither is repeated, because G1 decides.
- The verdict: not the local champion, v09 stays, the flags stay off. Recorded in `docs/data/seed-ledger.json`
  (`screen-pv3` next at k = 2).

About 0.3 rating points against R0-like opponents with Silver's scale: the economy as this ladder can express it is not
the lever. The next direction (README): an answer to the enemy's giants, measured against R0.

## 2026-11-06 — An answer to the enemy's giants against R0: archers screened as a targeted fix

The user's choice after the income experiment ("Да, начинай"). Everything is in `docs/data/exp-2026-11-06-giants/`:
README, `sweep.sh`, `sweep_table.py`, `sweep.txt`, `profile-archers-rival.txt`, `screen.sh`. Raw reports are in the
main checkout: `replays/bench/dev-giants-2026-11-06/` (31 development series) and
`replays/bench/exp-2026-11-06-giants/` (the screen).

**The problem.** `LocalProfile` gains a giants line (giants out, own towers lost while a giant touched them, the other
towers lost, the first giant at an own tower) and an archer count. Against R0, v09 meets 1.7 giants a game in 884 of
1000 games. They knock down 3.8 of its towers a game (other causes, 1.0) from turn 151. Our queen dies 135 times per
1000 games, against 62 when R0 trains no giants, and v09's wins fall from 74.8 % to 69.9 %.

**The answers**, new flags off by default (`Params`, `MainBot`; snapshots v01-v09 record them at 0):
- `GIANT_GUARD=D`: the queen tops up the tower a giant attacks.
- `ARCHERS=1` with `ARCHER_RANGE=R`: an archer barracks and archers before knights while a giant is out.
- `MainBot` also gains `walkTo` (the walk to a BUILD target, shared by the late income, giant and archer barracks
  rules), `guardTower` and `giantNearTowers`. `train` trains the special barracks first and syncs the knights over
  knight barracks only.
- Tests: `StrategyParamsTest.giantGuardTopsUpTheAttackedTower` and `archersAgainstGiants`.

**Hypothesis and criteria** were written into the README before the sweep: Δ against R0 ≥ +2 pp, S against v09
≥ 0.50, Δ against `field` ≥ −2 pp, on 1 + 397 k (500 maps); `field?GIANTS=1` as a check of generality.

The answers act only on enemy giants. Every arm scores exactly 0.5000 against v09 and plays v09's games against
`field`. By P2's letter the screen is therefore a targeted fix (fewer than 10 % of the maps changed against the
control's mirror): G0, S ≥ 0.500, Δ against `boss` ≥ −1 pp, a regression test. G5 against R0 is reported as the
evidence of benefit.

**The sweep** (7 arms):
- the guard loses at every radius: D 150/300/500 → −1.8/−3.3/−2.5 pp against R0;
- archers answering any giant, or one within 1000 of our towers, gain +3.05 pp against R0 and cost 1.3-1.45 pp against
  `field?GIANTS=1`, inside their intervals; within 600 they gain +1.75;
- archers with the guard: +0.9 pp against R0.

The tie between `ARCHER_RANGE=0` and `1000` was broken by the smaller loss against `field?GIANTS=1`, a rule set after
the tie appeared. The pick is `current?ARCHERS=1,ARCHER_RANGE=1000`. Its profile against R0:
- own towers lost to giants: 2.0 a game (v09 3.8);
- our queen's deaths: 80 of 1000 games (v09 135);
- enemy queens killed: 97 (v09 131);
- knight waves 8, and 1.2 archer pairs a game.

**The P2 screen** (`screen.sh`), PV3 screen block 2 (1002000000 + 397 i, i < 2000), candidate
`current?ARCHERS=1,ARCHER_RANGE=1000` against v09:
- the direct match: S 0.5000, 0 of 2,000 maps changed against the mirror, G0 clean;
- `field`: the same games as v09's;
- R0: +0.36 pp (CI -0.88..+1.60), 1,740 maps changed;
- `field?GIANTS=1`: -0.99 pp (CI -1.79..-0.19);
- boss delta 0.0000 with v09's games (passes the targeted fix's -1 pp);
- no slow turn, timeout or error in any series.

The development gain of +3.05 pp did not replicate. By P2's letter this is a targeted fix: it changes no map
against the control's mirror. In substance it changes 87 % of the games against R0 and gains nothing there.
Not adopted, by the user's decision against P2's letter ("Да, не принимать"); the flags stay off. The README records the policy gap: the changed maps are counted
against the mirror only. Recorded in `docs/data/seed-ledger.json` (`screen-pv3` next at k = 3).

## 2026-11-06 — When to release the knight waves: holding loses, the forward second barracks screened

The user's choice after the giants experiment ("Да, начинай": hold a wave until the enemy queen leaves her towers).
Everything is in `docs/data/exp-2026-11-06-waves/`: README, `wavescan.txt`, `sweep.sh`, `sweep_table.py`, `sweep.txt`,
`screen.sh`. Raw reports are in the main checkout: `replays/bench/dev-waves-2026-11-06/` (23 development series) and
`replays/bench/exp-2026-11-06-waves/` (the screen).

**The idea as proposed does not work.** `LocalProfile` gains a waves line. From turn 30 on, the enemy queen stands
outside all her towers' ranges on 0.9 % of the turns against R0 and 0.2 % in the mirror, and the shares at our
releases are the same. Tower ranges of 360-510 cover almost every move she makes.

**What a wave depends on.** `cr.tools.WaveScan` is new (`./gradlew waveScan`). It measures, for each of our waves from
turn 30, the HP the enemy queen loses in the next 35 turns on turns with our knights within 250. That damage falls
with her distance from the releasing barracks at release: against R0 8.2 HP below 600, 2.8 at 1000-1200, 1.8 at
1200-1500; against v09 3.8 and 1.6. That is a correlation, so the sweep tests it.

**Code** (off by default, `current` plays as v09):
- `RELEASE_NEAR=R` with `RELEASE_HOLD=T` in `MainBot.train`: a ready knight release waits until the enemy queen is
  within R of a knight barracks, at most T turns (`enemyQueenNearKnightBarracks`, `readySince`);
- the snapshots v01-v09 record both at 0;
- test `StrategyParamsTest.releaseWaitsForTheEnemyQueen`.

**Hypothesis and criteria** were written into the README before the sweep: S ≥ 0.52 against v09, Δ ≥ −2 pp against
R0 and against `field`, on 1 + 397 k (500 maps).

**The sweep** (7 arms):
- every hold loses heavily: R/T 800/15, 800/30, 1000/15, 1000/30, 600/30 → 0.332, 0.296, 0.377, 0.346, 0.254 against
  v09, from −6.9 to −19.8 pp against R0;
- the existing `BARRACKS_FORWARD`, the second knight barracks toward the enemy: 35 → 0.503 and +4.5 pp against R0;
  50 → 0.5425 (CI 0.515-0.570), +5.35 pp against R0, −0.75 pp against `field`;
- the pick, the only arm that meets the criteria: `current?BARRACKS_FORWARD=50`.

**The P2 screen** (`screen.sh`), PV3 screen block 3 (1003000000 + 397 i, i < 2000), candidate
`current?BARRACKS_FORWARD=50` against v09:
- G1 passes: S 0.5426 (CI 0.5293-0.5560), 1,837 of 2,000 maps changed against the mirror;
- G2 passes: Δ 0.0000 against `boss` (1.000 both);
- G4 passes: +0.81 pp against `field`;
- G5 passes: +3.09 pp (CI +1.56..+4.61) against R0;
- G0 by repeats:
  - the first run had slow candidate turns in 6, 6 and 11 games, and v09's own mirror in 22 and 21;
  - `rerun.sh` with 2 threads held the same 12,000 games, with 3, 4 and 3 slow games left on other maps (stalls up to
    330 ms, v09 one of 560 ms);
  - `maprepeat.sh` replayed those 8 maps one at a time in 1 thread: the same 16 games, clean (`map_check.py`, new,
    with `slow_seeds.py`).
- G3 skipped.

The candidate passes: the local champion by P2, about +0.5 rating points head-to-head (logit 0.171 times Silver's
scale 3.16). The freeze, the default, the
final evaluation against v08 and any upload are the user's decisions. A profile corrects the README's first account of
the holds: a hold costs about one wave of ten, and it halves what a knight training takes from the enemy queen (0.8
against 1.5 HP). Recorded in `docs/data/seed-ledger.json` (`screen-pv3` next at k = 4).

## 2026-11-06 — Freeze v10: the second knight barracks at the centre as the local champion and the current default

The user's decision on the waves screen ("Да, по умолчанию"), as for v09: the default without an upload.
- `cr.bot.v10` is a frozen copy of `current` (`GreedyBot`, `RoutePlanner`, `ApproachPlanner`). It carries the off flags of
  the income, giants and waves experiments.
- `versions/v10.properties` is v09's snapshot with BARRACKS_FORWARD=50, and `Params` defaults to it.
- `BotFactory`, the local-games catalog (`LocalGames`, `visualizer/local.js`: v10 is the default second side) and
  `.ai/project.md` and `docs/visualizer.md` (v00-v10) know v10. `AGENTS.md` is resynced (`check` OK).
- Tests:
  - `MainBotTest.withDefaultsCurrentPlaysAsV10` (fixture seeds and PV3 screen block 3's maps) and
    `withV09ParamsCurrentPlaysAsV09` (the former defaults test);
  - the older identity constants carry BARRACKS_FORWARD=0;
  - `BotFactoryTest` chains v09 to v10, and the live defaults equal v10;
  - `LocalGamesTest` counts 13 choices.
- The architecture page:
  - its rules describe v08, the selected version, and stay;
  - the versions section, the table (a v10 row) and the identity-test list are updated;
  - the stale "the values are the defaults, v08" now says the values are v08's snapshot.
- Records: BOTS (the v10 row, the v09 row, `current`, the BARRACKS_FORWARD flag), STATUS, SUMMARY, PLAN (the final
  evaluation of v10 against v08 is open), the waves README.

v08 stays the selected version on the arena. There is no final evaluation and no artifact check yet. The trial
`submit` of the screen built 86,098 characters.

## 2026-11-06 — v10's final evaluation against v08: S 0.5764, below the 0.60 upload recommendation

The user's request ("Да, запускай"), under P2: the local champion against the selected version on a fresh final
evaluation block. PV3 evaluation block 0 (2000000000 + 397 i, i < 2000), the first of that pool. The scripts are
`eval.sh` and `eval-rerun.sh` in `docs/data/exp-2026-11-06-waves/`. The raw reports are in the main checkout's
`replays/bench/exp-2026-11-06-waves-eval/`.
- G1: S 0.5764 (CI 0.5626-0.5902) against v08, 1,866 of 2,000 maps changed against v08's mirror;
- G2: G2 passes: boss delta 0.0000 (1.000 against 1.000);
- G4: G4 passes: field delta +0.0149 (CI +0.0063..+0.0234);
- G5: G5 passes: rival delta +0.0843 (CI +0.0683..+0.1002);
- G0: G0 by quiet repeats: v10's three series repeated with 2 threads held the same 12000 games without a slow turn;
- G3 skipped.

G0-G2, G4 and G5 pass (G3 skipped): v10 passes the final evaluation against v08. The upload recommendation (S ≥ 0.60) is not met: even the upper bound, 0.5902, is below it.
- With Silver's scale 3.16 the gain is about +1.0 rating point head-to-head; with Bronze's 1.33, +0.4.
- Against R0 the gain over v08 is large, +8.4 pp: the late hold (+5.2 pp in the rival experiment) and the forward
  barracks (+3.1 on the screen) add up.
- The bench's slow turns are host stalls of up to 560 ms on both sides, the frozen controls included; the average
  turn takes 0.05-0.08 ms. The CG time limits of an artifact are `procCheck`'s to check, before any upload.
- An upload of v10 would be the user's exception, as `route`'s was at 0.5856. Recorded in the seed ledger
  (`evaluation-pv3` next at k = 1).

## 2026-11-07 — v10's artifact for an upload as an exception

The user's decision after the final evaluation ("Да, готовь"): prepare v10 for the arena, although S 0.5764
against v08 is below the 0.60 upload recommendation.
- `./gradlew submit` with empty PARAMS (v10's defaults): `21665009d7b3db69ccd12fe808d203286c6a2f8a3b0ef0da1da683c7267d7543`, 86,080 characters, build `8c3b0d9a`,
  config `ca7e6562`. A second build gave the same bytes.
- `procCheck`: procCheck vs v01 100 maps @5000: 200/200 identical to current, 199 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 333.3 ms, later 3.5 ms; vs boss 100 maps @6000: 200/200 identical to current, 200 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 341.1 ms, later 7.1 ms (logs `replays/bench/exp-2026-11-06-waves-eval/proccheck-v10-*.log`).
- The kept copy: `artifacts/21665009/Player.java` in the main checkout.
- The commit and the fast-forward merge into master: the user's request ("Да, влей в master").
  - A clean export of the staged tree (`git write-tree`, `git archive`) ran `./gradlew submit` and rebuilt the same
    bytes before the commit; the commit carries the same sources.
  - After the merge `./gradlew submit` in the main checkout builds them too, so its `build/submit` holds the file
    to paste.
- Next: from the main checkout, `python -B -I tools/arena.py follow v10 --selected v08` before the paste.
- The selected version stays v08 until P1 judges two placements of v10.

## 2026-11-07 — v10 upload 1 in Silver: 19.38, rank 6/201; P1 asks for the second upload

The user ran `python -B -I tools/arena.py follow v10 --selected v08` in the main checkout and pasted `21665009` ("Прогнал").
The tool:
- saved v08 upload 5 (80 games, none after its placement);
- registered agent 6857063 (submission 41655689) as v10 upload 1 when its first game showed build `8c3b0d9a`;
- followed the placement to its end at 00:56, 19 minutes after the paste;
- fetched the 80 games and ran `cgAttribute`: SAME 80/80, 14,998 turns, marker `8c3b0d9a` in all 80;
- gave P1's verdict: "upload the candidate again".

Its files: `replays/arena/v10/silver/upload-01/` (games, snapshots, `checks/arena.log`, `checks/cgAttribute.log`,
`checks/arena-compare.json`), `docs/data/arena-6857063-games-2026-11-07.json`,
`docs/data/arena-6857063-placement-2026-11-07.json` and the registry entry.

**The placement:**
- score 19.38, local rank 6/201 (global 465), `eligibleForPromotion` false;
- 54 wins in 80 (seat 0: 26 of 35, seat 1: 28 of 45);
- performance rating 19.30 ± 0.81, with Silver's logistic scale 3.22 fitted on the four uploads.

Two notes:
- in 917798617 the referee removed the opponent;
- 917804072 ends at turn 250 at 7:7. CG's game result ranks us (player 0) first, while the four saved battle lists
  give both players position 0. It is the eighth equal-score game, added to `docs/rules/inferred.md`.

**Against v08:**
- v08's three Silver placements have a mean of 20.55 and a performance of 20.46 ± 0.44; v10's placement is −1.17
  below that mean.
- 2M = 4.93 with the borrowed M 2.46, so there is no early rollback (the threshold is 15.62).
- The second upload of the same artifact decides.

Why the score sits below v08's while the wins rise (54 of 80 against 48-53):
- v10 met weaker opponents: median 17.21 against 18.73-19.19.
- It played no game against the Silver boss (v08 met it 3-10 times).
- It had 6 games against players rated 20.5 or more (1 won); v08 had 13-24 (3-8 won).
- The scale did not drift: the 28 opponents both versions met moved by a median of −0.08 between the fetches of
  2026-11-04 and 2026-11-07.

P2 predicted about +1.0 rating point head-to-head. The first placement is −1.2, inside the arena's noise.

Records: BOTS (Uploads, the artifact's uploads), STATUS (the arena entry, the pending P1 candidate),
`docs/arena-uploads.md` (the eighth candidate), `docs/local-screen.md` (local against arena), `docs/rules/inferred.md`
(the eighth tie), SUMMARY. Not committed.

## 2026-11-07 — v10 upload 2 in Silver: 21.33, rank 2/201; P1 selects v10

The user pasted the same `21665009` again ("Запустил вторую. …") with `python -B -I tools/arena.py follow v10 --selected
v08` running in the main checkout. The tool:
- saw the new agent 6857144 at 01:05:22 (created 01:04:47, submission 41655831, 12 % played) and saved what was left of
  v10 upload 1 (80 games, none after its placement);
- registered it as v10 upload 2 at 01:05:29, when its first game showed build `8c3b0d9a`;
- followed the placement to its end at 01:22:37, 18 minutes after the paste;
- fetched the 80 games and ran `cgAttribute`: SAME 80/80, 13,445 turns, marker `8c3b0d9a` in all 80;
- gave P1's verdict: "not clearly worse".

Its files: `replays/arena/v10/silver/upload-02/` (games, snapshots, `checks/arena.log`, `checks/cgAttribute.log`,
`checks/arena-compare.json`), `docs/data/arena-6857144-games-2026-11-07.json`,
`docs/data/arena-6857144-placement-2026-11-07.json` and the registry entry.

**The placement:**
- score 21.33, local rank 2/201 (global 461), `eligibleForPromotion` false;
- 54 wins in 80 (seat 0: 25 of 39, seat 1: 29 of 41), 4 of them against the Silver boss (all its games);
- opponents' median 18.97; performance 21.45 ± 0.91 with Silver's scale 3.68, now fitted on five uploads.

Two notes:
- in 917807402 the referee removed the opponent (score −1);
- 917810075 ends at turn 250 at 7:7. CG's game result ranks us (player 0) first; all 15 saved battle lists give both
  players position 0. It is the ninth equal-score game (`docs/rules/inferred.md`).

**P1 (`docs/arena-uploads.md`):**
- v10's placements 19.38 and 21.33 (mean 20.35) against v08's 20.55: −0.20 against −M = −2.46. M is borrowed from
  Bronze; Silver's own M is 1.66 on 3 df.
- Performance 20.56 ± 0.65 against 20.64 ± 0.50: −0.08 against −2 SE = −1.63.
- Neither rollback condition holds: **v10 is the selected version**. Its artifact `21665009` is the rollback artifact for
  the next candidate, whose early rollback is below 15.43.
- P2's +1.0 head-to-head is inside the arena's noise.

**Where the records live:**
- This session runs in the worktree `claude/bot-improvement-next-steps-4b8f4e`. Its script first wrote the upload 1
  records into the main checkout, next to the files the follow tool writes there. A harness rule then stopped this
  session's edits of the main checkout.
- All the records are now in this worktree's branch: upload 1's, upload 2's, and the follow tool's data files (the
  registry, the four new manifests, the re-fetched manifest of v08 upload 5).
- The main checkout keeps its uncommitted copies until the branch is merged, a subset of the branch's changes. They have
  to be dropped there before the merge.

Records:
- BOTS: Uploads, the versions table, the artifact's uploads, the line "defaults play as v10".
- STATUS, `docs/arena-uploads.md`, `docs/local-screen.md`, `docs/rules/inferred.md`, PLAN, SUMMARY.
- `docs/bot-architecture.html` describes v10, the selected version: header, flowchart, pseudocode, target choice,
  versions, limits and directions, with the late hold and the second barracks at the centre read from
  `cr.bot.v10.GreedyBot`. The flowchart renders without a Mermaid error.

Not committed.

## 2026-11-07 — Study: v10 against weaker and stronger opponents, its losses, the queen under enemy tower fire

The user's observation after upload 1: the bot loses to some weaker players and wins near the top. In about ten IDE
games against the Silver boss (21.96), the boss won once. The study is `docs/data/study-2026-11-07-tower-fire/`
(README, `towers.py`, `opponents.py` and their outputs). The traces and cgStudy tables it reads are in
`replays/study/tower-fire-2026-11-07/` (gitignored).

**By the opponent's score.** The logistic model of `arena_compare.py`, scale 3.68:
- Against opponents below 19, v10 scores 72 % where its rating predicts 75 %; v08 scored 77 % against 72 %.
- Against those at 21 and up and the boss, v10 wins 10 of 15 against 43 %; v08 won 12 of 41 against 44 %.
- So v10 gives up a little against the weaker players and gains a lot against the stronger ones. Most games come against
  the weaker, so the rating stays.

**Losses to weaker opponents** (cgStudy):
- 24 of v10's 31 losses to opponents below 19 are deaths, median turn 142.
- The winners hold income 6 at turn 100 to our 3 and knights on the board (3 against 0). They build fewer towers and
  top up less.
- v08's 28 such losses look the same: 16 deaths, income 5 against our 2 at turn 150.
- On HP at turn 250, v08 lost 35 games of 250 and v10 9 of 160.

**Enemy tower fire** (`cr.tools.DeathTrace`, the `td` column):
- v10's queen loses 5.1 ± 1.2 HP a game to enemy towers, v08's 3.2 ± 0.7. The difference is within the per-game spread.
- Of v10's 467 such turns, 313 had no enemy knight within 250.
- The commands on those turns were BUILD TOWER (257), BUILD MINE (188) and BUILD BARRACKS-KNIGHT (22).
- In 12 of v10's 43 deaths, towers took 10+ HP in the last 30 turns: 31 % of those turns' HP, against v08's 18 %.
- In 1 of the 9 losses on HP at turn 250, the HP lost to towers covers the margin.

**From the code** (`cr.bot.v10.GreedyBot`, `RoutePlanner`):
- A site is no target when an enemy tower's range covers its centre; the touch point and the walk are not checked.
- When no clean plan avoids the ranges, `RoutePlanner.plan` returns the straight BUILD. Example: 917802377, from turn 145
  under two enemy towers, targets alternating between sites 20 and 3, dead at turn 166.

Proposed candidates:
- Keep the queen's walks out of enemy tower ranges: check the touch point and the path, and add target hysteresis. A
  targeted fix, measurable locally by the HP lost to towers.
- The late economy gap against opponents with twice our income, which the income candidates of 2026-11-06 did not close
  locally (`docs/data/exp-2026-11-06-income/`).

## 2026-11-07 — SAFE_LADDER: no ladder walks into the enemy base; passes P2 as a targeted fix

The user's "Да, начинай" for the candidate the study of the same day proposed: keep the queen's walks out of enemy tower
ranges. Experiment `docs/data/exp-2026-11-07-safe-ladder/` (README, scripts, summaries).

**Diagnosis** (`cr.tools.TowerFire`, gradle task `towerFire`; outputs `classes-v10.txt` and `classes-v08.txt` in the
study folder):
- The tool replays the arena games and classes every turn on which the probe without enemy knights loses HP. A class is
  the command and its target, touching or walking, the target's centre and sides against the ranges, the queen's start,
  knights near, the target's half and the straight walk.
- 436 of v10's 810 tower HP (v08: 426 of 805) came on walks to free sites on the enemy half through enemy ranges.
- The rest: 75 on walks to our half; 282 at or walking to own towers (205 with knights near).
- Example 917798608: our half's free sites lie in enemy ranges, so the ladder's sixth tower targets site 9 by the
  enemy's corner. The queen alternates between walking there and topping up her own tower 15, which stands in an enemy
  range, until she dies.
- `-Pagents=dump` prints a game's board and the queen's path over a turn window.

**Local measure.** `cr.tools.LocalProfile` gets a line from the same probe: the HP our queen loses to enemy towers a game,
and the turns she walks to a free site on the enemy half through an enemy range. v10 on seeds 1 + 397 k, k < 200, loses
0.3, 0.5 and 0.9 HP a game against rival, field and v10, against 5.1 on the arena.

**The flag `SAFE_LADDER`:**
- `Params`, default 0. `MainBot.nextSite` now takes the walker's position (the queen, or ROUTE's landing point via
  `ApproachPlanner.nextTarget`) and computes the midpoint itself; the same doubles, so the defaults play as before.
- `safeLadder`: a site on the enemy half (nearer the enemy's corner) needs, with 1, a straight walk outside every enemy
  tower range (`walkUnderEnemyTower`, every 20 units until touching); with 2 it never qualifies.
- With no target left, the existing branch pumps the tower nearest home.
- The snapshots v01-v10 gained `SAFE_LADDER=0`. The test is `StrategyParamsTest.safeLadderKeepsTheQueenOutOfTheEnemyBase`.
- `StrategyParamsTest`, `MainBotTest` (v10 equivalence) and `BotFactoryTest` pass.

**Development sweep** (`sweep.sh`, seeds 1 + 397 k, k < 500):
- SAFE_LADDER=1: S 0.5025 against v10, 37 maps changed against the mirror, rival +0.0010, field +0.0055.
- SAFE_LADDER=2: S 0.5075, 219 maps changed, rival +0.0095, field +0.0085.
- Only 1 went to the screen: a targeted fix. Arm 2 changes 44 % of the maps for no clear gain.

**P2 screen on PV3 screen block 4** (`screen.sh`, `rerun.sh`; seeds 1004000000 + 397 i, i < 2000):
- 148 of 2000 maps changed against the mirror (7.4 %, a targeted fix); S 0.5030 (CI 0.5000-0.5060).
- G2 boss delta 0.0000; field delta 0.0000 (CI -0.0021..+0.0021); rival delta +0.0013 (CI -0.0018..+0.0043).
- G0:
  - In the first run the candidate had one slow turn (map 1004717379), and v10 one on a neighbouring map of the same
    series.
  - The quiet repeat at 2 threads held the same 4000 games with no slow turn on either side. The candidate's longest
    move was 13.1 ms.
- G3 skipped. The flag passes P2 as a targeted fix.

**On v10's arena games** (`cgAttribute -Pbot=current?SAFE_LADDER=1`, `arena_diff.py`):
- The flag changes a decision in 31 of 160 games: 20 losses (17 queen deaths, 667 tower HP after the changed turn) and
  11 wins (32 tower HP).
- The changed decision is mostly a BUILD MINE on the enemy half, 14 of the 20 losses: the income below its target again.
- The counterfactual outcomes are unknown.

**Records:** BOTS (the flag's row), STATUS, SUMMARY, PLAN, the seed ledger (screen-pv3 block 4, next 5), the architecture
page (an off flag). The raw reports are in this worktree's `replays/bench/exp-2026-11-07-safe-ladder/` (gitignored; to
copy to the main checkout's `replays/bench/` before the worktree goes).

The flag stays off: adopting a targeted fix into the local champion (and freezing v11) is the user's decision. Not
committed.

## 2026-11-07 — v11: SAFE_LADDER=1 by default (the user's decision)

The user adopted the targeted fix ("Да, по умолчанию"):
- `Params.SAFE_LADDER = 1`, documented as the default since v11.
- `cr.bot.v11` (`GreedyBot`, `RoutePlanner`, `ApproachPlanner`) is a frozen copy of current: the package, the class and
  name "v11", no `queenSteps`, a header javadoc.
- `versions/v11.properties` is v10's snapshot with SAFE_LADDER=1.
- `BotFactory`, `LocalGames` (choice v11, default bot1 v11, its resource list) and `visualizer/local.js` know v11.
- `.ai/project.md` and `docs/visualizer.md` name v00-v11. `AGENTS.md` and `.ai/kit.lock.json` were regenerated with
  `python -B -I .ai/sync.py sync . --source C:/Disk_D/Programming/CG/cg-agent-kit` at the locked kit f4a5bd63; `check` OK.

Tests:
- `MainBotTest`: the constants V02 and V05-V09 gained SAFE_LADDER=0, and V10 = "SAFE_LADDER=0,".
  `withV10ParamsCurrentPlaysAsV10` replaces the defaults' v10 test. `withDefaultsCurrentPlaysAsV11` plays the fixture
  seeds and PV3 screen block 4's first maps.
- `BotFactoryTest`: the chain v10 → v11 and the defaults equal v11.
- `LocalGamesTest`: 14 choices, default v11.
- `StrategyParamsTest.safeLadderKeepsTheQueenOutOfTheEnemyBase`: its v10 case now names SAFE_LADDER=0.
- Results: 166 Java tests, 3 corpus tests skipped for want of the arena replays in the worktree; visualizer 18 of 18.

Records:
- BOTS: the v11 row, the v10 row, current, the flag's default.
- STATUS (local champion v11; v10 stays the selected version), SUMMARY, PLAN, the experiment's verdict.
- The architecture page: it still describes v10, the selected version. Its header names current = v11, the target
  choice and the pseudocode note v11's rule, and the versions table gains v11.

The selected version stays v10. A targeted fix needs no upload of its own. An upload of v11 would be the user's
exception: S 0.5030 against v10, far below 0.60, and only the arena can show the effect. Not committed.

## 2026-11-07 — v11's artifact for an upload as an exception

The user's decision after the freeze ("Да, готовь"): prepare v11 for the arena, although a targeted fix needs no
upload of its own and S 0.5030 against v10 is far below the 0.60 recommendation. Only the arena can show its effect.
- `./gradlew submit` with empty PARAMS (v11's defaults): `cf71d566d41f77394502c11174496c39e2f94d4b2c4a0c27071f3283b450dff9`, 86,973 characters, build `cf3b2e46`
  (turn 0: `TRAIN 12 15 3 11 2 14 4 6`), config `bc23e79d`. A second build gave the same bytes.
- Reproducibility before any commit:
  - a temporary index (`GIT_INDEX_FILE`, `git read-tree HEAD`, `git add -A`, `git write-tree`: tree d87439fa) took
    the working tree as it stands, leaving the real index alone;
  - `git archive` of that tree, built with `./gradlew -p <export> submit`, gave the same bytes.
- `procCheck`: procCheck vs v01 100 maps @5000: 200/200 identical to current, 200 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 372.0 ms, later 7.6 ms; vs boss 100 maps @6000: 200/200 identical to current, 200 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 370.6 ms, later 4.8 ms (logs `replays/bench/exp-2026-11-07-safe-ladder/proccheck-v11-*.log`).
- The kept copy: `artifacts/cf71d566/Player.java` in this worktree, gitignored. It goes to the main checkout's
  `artifacts/` with the merge, where `tools/arena.py` looks for it.
- The commit and the fast-forward merge into master: the user's request ("Да, влей в master").
  - The commit's sources equal the exported tree's, so the clean export stands for the commit.
  - The main checkout's uncommitted copies of the upload records were dropped before the merge. Its data files were
    byte-identical to the branch's, and the document lines the branch lacked were the ones it had superseded.
  - The artifact copy, the raw bench reports (`replays/bench/exp-2026-11-07-safe-ladder/`) and the study's traces
    (`replays/study/tower-fire-2026-11-07/`), all gitignored, were copied to the main checkout.
  - `./gradlew submit` in the main checkout builds the same bytes into `build/submit/Player.java`.
- Next: from the main checkout, `python -B -I tools/arena.py follow v11 --selected v10` before the paste.
- The selected version stays v10 until P1 judges two placements of v11.

## 2026-11-07 — v11 upload 1 in Silver: 20.80, rank 2/200; the tower fire nearly gone; P1 asks for the second upload

The user ran `python -B -I tools/arena.py follow v11 --selected v10` in the main checkout and pasted `cf71d566`
("закончилась серия"). The tool:
- saved v10 upload 2;
- saw the new agent 6857351 at 02:42:56 (created 02:42:05, submission 41656151, 12 % played);
- registered it as v11 upload 1 at 02:43:02, when its first game showed build `cf3b2e46`;
- followed the placement to its end at 02:59:08, 17 minutes after the paste;
- fetched the 80 games and ran `cgAttribute`: SAME 80/80, 15,831 turns, marker `cf3b2e46` in all 80;
- gave P1's verdict: "upload the candidate again".

Its files are in the main checkout: `replays/arena/v11/silver/upload-01/` (games, snapshots, `checks/`), the manifests
`docs/data/arena-6857351-games-2026-11-07.json` and `docs/data/arena-6857351-placement-2026-11-07.json`, the registry
entry, and a re-fetched `docs/data/arena-6857144-games-2026-11-07.json`. The four tracked files were copied into this
worktree, where the records are written (the main checkout keeps the same changes uncommitted until the next merge).

**The placement:**
- score 20.80, local rank 2/200 (global 462), `eligibleForPromotion` false;
- 52 wins in 80 (seat 0: 26 of 40, seat 1: 26 of 40); opponents' median 19.53; 10 games against the Silver boss,
  5 won;
- performance 21.58 ± 1.04 with Silver's scale 4.25, now fitted on six uploads.

Notes:
- the referee removed the opponent in 917832868 (score −1);
- 917833240 (77:77, we were player 1, a loss) and 917834882 (23:23 against the boss, we were player 0, a win) end at
  turn 250. All their saved battle lists (20 and 9) give both players position 0. They are the tenth and eleventh
  equal-score games (`docs/rules/inferred.md`).

**The fix on the arena** (`cr.tools.DeathTrace` and `cr.tools.TowerFire` on the 80 games; the study's `towers.py`
now includes v11):
- the queen lost 41 HP to enemy towers in 3 games, 0.5 ± 0.5 a game, against v10's 5.1 ± 1.2 and v08's 3.2 ± 0.7;
- she made no walk to a free site on the enemy half;
- 15 deaths (v10: 43 in 160), none with 10+ HP from towers (v10: 12);
- 13 games lost on HP at turn 250 (v10: 9 in 160).
- By the opponent's score, v11 scores about its expectation in every group: below 19, 81 % against 80 %; 19-21, 56 %
  against 58 %; 21 and up with the boss, 7 of 13 against 51 %.

**Against v10 (P1):**
- +0.45 on the mean (20.80 against 20.35), with 2M = 4.93, so no early rollback (below 15.43).
- The second upload of the same artifact decides.
- The performance rating, 21.58 ± 1.04 against 20.94 ± 0.74, is context until then.

Records:
- BOTS (Uploads; the artifact's uploads), STATUS, `docs/arena-uploads.md` (the ninth candidate), `docs/local-screen.md`
  (the v11 row) and `docs/rules/inferred.md` (eleven ties);
- SUMMARY, the study's section 5 (its results table now at the scale 4.25) and the experiment's arena section.

Not committed.

## 2026-11-07 — v11 upload 2 in Silver: 21.74, rank 1/200; P1 selects v11; promoted to Gold

The user pasted the kept copy again ("закончилась вторая. Прошли серебро") with
`python -B -I tools/arena.py follow v11 --selected v10` running in the main checkout. The tool:
- saved v11 upload 1 (80 games);
- named `artifacts/cf71d566/Player.java` to paste at 03:03:07;
- saw the new agent 6857388 at 03:04:14 (created 03:03:39, submission 41656217, 12 % played);
- registered it at 03:04:19 when its first game showed build `cf3b2e46`;
- followed the placement to 03:20:26;
- fetched the 80 games and ran `cgAttribute`: SAME 80/80, 14,820 turns;
- gave P1's verdict: "not clearly worse".

The four tracked files it wrote into the main checkout (the registry and the manifests) were copied into this worktree.

**The placement:**
- score 21.74, local rank 1/200 (global 461), `eligibleForPromotion` true;
- 56 wins in 80 (seat 0: 33 of 46, seat 1: 23 of 34); opponents' median 18.64; 2 games against the Silver boss, 1 won;
- no equal-score game; the referee removed one opponent (917836644).

**P1:** v11's placements are 20.80 and 21.74 (mean 21.27) against v10's 19.38 and 21.33 (mean 20.35).
- Mean: +0.92 against −M = −2.46 (M borrowed from Bronze; Silver's own M is 1.59 on 4 df).
- Performance: 22.02 ± 0.77 against 21.04 ± 0.77 at Silver's scale 4.41, now fitted on seven uploads; +0.98 against
  −2 SE = −2.17.
- **v11 is the selected version**; `cf71d566` is the rollback artifact.

**The fix over both uploads** (the study's `towers.py` with v11's 160 games; `cr.tools.TowerFire`):
- the queen lost 98 HP to enemy towers in 9 games, 0.6 ± 0.3 a game (v10: 5.1 ± 1.2; about 3.6 SE apart);
- she made no walk to the enemy half;
- 32 deaths, none with 10+ HP from towers (v10: 43, 12 of them); 20 games lost on HP at turn 250 (v10: 9).
- By the opponent's score, v11 plays to its expectation in every group: below 19, 75 % against 77 %; 19-21, 63 % against
  60 %; 21 and up with the boss, 9 of 18 against 53 %.

**The promotion:**
- Upload 2 ranked first, above the Silver boss. The user reports the promotion to Gold, while the leaderboard still
  listed the agent in Silver at 03:21.
- CG's promotion makes a new agent in Gold, with the same submission, as with v08 in Silver. Its placement is v11's first
  Gold upload; `python -B -I tools/arena.py follow v11` registers it once it plays.
- Per P1, scores compare within a league and v11's Gold baseline needs two placements there.
- PV3 and PV4 lapse with the league change, so local candidates are developed only, not promoted, until a validation for
  Gold.
- Gold has no noise margin; borrowing Bronze's, as Silver did, is the user's call.

**Records:**
- BOTS: Uploads, the versions table, the artifact's uploads.
- STATUS (league, selected version, arena entry), SUMMARY, `docs/arena-uploads.md`, `docs/local-screen.md`.
- The study and the experiment READMEs.
- `.ai/project.md`: the current league, with `AGENTS.md` resynced.
- The architecture page now describes v11, the selected version.

Committed with the records of v11's first upload and merged into master by fast-forward on the user's request
("Да, влей в master"). The main checkout's uncommitted copies of the follow tool's files, byte-identical to the
branch's, were dropped first. The study's new traces were copied to its `replays/study/` (gitignored).

## 2026-11-07 — v11 in Gold: the promoted agent's placement, 18.13, rank 119/351

CG promoted v11 upload 2 to Gold. The promotion made agent 6857463 at 03:48:10 (the same submission 41656217), whose
Gold placement played unwatched. The user ran `python -B -I tools/arena.py follow v11` in the main checkout at 11:27
("сохранил"). The tool:
- saved what was left of upload 2;
- registered the Gold agent as v11 upload 3 ("CG's promotion of v11 upload 2"), when its first game showed build
  `cf3b2e46`;
- took its first snapshot at 100 %, and fetched the 90 games: `cgAttribute` SAME 90/90, 18,587 turns.

The leaderboard last updated the score at 04:08:53, after the placement's 90 games, so 18.13 is the placement's own
score; the entry is marked unwatched. The four tracked files it wrote into the main checkout (the registry, the
re-fetched upload 2 manifest, the new manifests) were copied into this worktree.

**The placement:**
- score 18.13, local rank 119/351 (global 230), `eligibleForPromotion` false;
- 56 wins in 90 (seat 0: 30 of 48, seat 1: 26 of 42); opponents' median 16.78 (from 11.88 to 24.99); no game against
  the Gold boss;
- Gold's scale 3.83 from this one upload; performance 18.28 ± 0.86.
- 917850788 (95:95, turn 250, we were player 0) is the twelfth equal-score game: CG's result ranks us first, and its
  three saved battle lists give both players position 0.

**How v11 loses in Gold** (`DeathTrace`, `TowerFire`; the study's `towers.py` now prints a Gold section):
- 20 of the 34 losses are HP races at turn 250 and 14 are deaths;
- enemy towers cost the queen 20 HP in 4 games (0.2 a game), all at own towers, none in a death;
- in Silver v11 lost 20 of 160 games at the limit; in Gold the HP race is its main loss mode.

**P1 in Gold:**
- the first of the two placements v11's Gold baseline needs;
- the second is a new upload of the kept copy `artifacts/cf71d566/Player.java`;
- Gold has no noise margin (0 df). Whether Gold borrows Bronze's M, as Silver does, is the user's decision.

**Records:**
- BOTS (Uploads, the artifact's uploads), STATUS (arena entry, waiting list), SUMMARY;
- `docs/arena-uploads.md`, `docs/rules/inferred.md` (twelve ties), `docs/local-screen.md`, the study (Gold section,
  `classes-v11-gold.txt`), PLAN.

Not committed.

## 2026-11-07 — v11 upload 4 in Gold: 16.03, rank 256/351; the Gold baseline; the study of the Gold games

The user pasted the kept copy again with `python -B -I tools/arena.py follow v11` running ("загрузил ещё одну серию.
можно разобрать игры с учётом двух"). The tool:
- saved upload 3 and named the file at 11:56:03, then saw the old agent's battle list empty at 11:58:16;
- registered agent 6858567 (created 11:58:02, submission 41658370) as v11 upload 4 at 11:58:43;
- followed the placement from 1 % to 12:18:43;
- ran `cgAttribute`: SAME 90/90, 17,378 turns.

The tracked files it wrote into the main checkout were copied into this worktree.

**The placement:**
- score 16.03, local rank 256/351 (global 367), `eligibleForPromotion` false;
- 55 wins in 90 (seat 0: 29 of 46, seat 1: 26 of 44), 5 of them by the referee's removal of the opponent;
- opponents' median 15.03; no game against the Gold boss;
- 917985146 (35:35, we were player 1, a loss) and 917987888 (68:68, player 0, a win) are the thirteenth and fourteenth
  equal-score games; their saved battle lists (19 and 10) give both players position 0.

**v11's Gold baseline:**
- placements 18.13 and 16.03, mean 17.08; performance 16.92 ± 0.50 over 180 games at Gold's scale 3.10;
- the two differ by 2.10 with the same code;
- Gold's own M is 2.97 on 1 df. Which M Gold uses (its own, or Bronze's 2.46 as Silver borrows) is the user's decision.

**The study of the 180 Gold games** (`docs/data/study-2026-11-07-gold/`: README, `gold.py`, `gold.txt`, the local
profiles):
- **Losses:** 44 of the 69 are HP races at turn 250 and 25 are deaths. In the deaths, towers take 0.4 HP of the last 30
  turns.
- **The first wave decides the races:**
  - in the races we lose, the first enemy knight comes within 250 at turn 24 against one tower, and the next 20 turns
    cost us 12.5 HP and the enemy 5.1;
  - in those we win, the first wave meets two towers (5.9 against 8.7);
  - after turn 50 the gap barely moves, and the last 50 turns widen a lost race (6.5 against 2.8, while behind at turn
    200 in 41 of 44).
- **The opponents:** giants in 17 % of the games, not more often in our losses. v11 scores its logistic expectation in
  every opponent group.
- **The local panel** (seeds 1 + 397 k, k < 200):
  - the mirror meets the first wave as in Gold (turn 24, one tower) and goes to the limit in 91 % of games (Gold 59 %);
  - `field` 60 %; `rival` builds giants in 85 % of its games; `boss` ends early.
- **The proposal (PV5, the user's decision):** keep the panel and the gates and record what each opponent stands for in
  Gold. The main candidate is the second tower before the first wave, retried from v11.

Records:
- BOTS (Uploads, the artifact's uploads), STATUS (the Gold baseline, the arena entry, the study, the waiting list);
- SUMMARY, `docs/arena-uploads.md`, `docs/rules/inferred.md` (fourteen ties), `docs/local-screen.md`, PLAN;
- the architecture page.

Not committed.

## 2026-11-07 — PV5: the local panel for Gold

The user adopted the Gold study's proposal ("Да, принять PV5"):
- `docs/local-screen.md` gains the PV5 section: the panel and the gates G0-G5 and PV3's seed pools are kept, with the
  record of what each opponent stands for in Gold and what none of them does;
- `.ai/project.md` names PV5 in the P2 section and the proxy row; `AGENTS.md` is resynced;
- STATUS, SUMMARY, PLAN, the study's README and the architecture page follow.

P2 candidates can be promoted again. Gold's noise margin for P1 stays the user's decision: its own M 2.97 on 1 df, or
Bronze's 2.46 as Silver borrows.

Not committed.

## 2026-11-07 — Gold's noise margin: Bronze's 2.46

The user's decision ("Bronze 2.46"): Gold's P1 verdicts borrow Bronze's M, as Silver's do.
- The registry gains `noiseMargins.gold` (from bronze, M 2.46, decided 2026-11-07).
- `python -B -I tools/arena_compare.py` prints for Gold: "verdicts use M = 2.46 from bronze (the user's decision of
  2026-11-07; this league's own M is context)". Gold's own M is 2.97 on 1 df; the run exits 0.
- The next Gold candidate rolls back if its mean is below v11's 17.08 by more than 2.46 and its rating below 16.92 by
  more than 2 SE; early below 12.15.

Records: `docs/arena-uploads.md` (Gold noise margin), STATUS, SUMMARY, PLAN, `docs/local-screen.md` (PV5's open
point), the Gold study's README, `.ai/project.md` (the noise row; `AGENTS.md` resynced), the architecture page.

Committed together with the records of v11's two Gold placements, the Gold study and PV5, and merged into master
by fast-forward on the user's request ("Сначала влей в master"). The main checkout's uncommitted copies of the
follow tool's files, byte-identical to the branch's, were dropped first; the Gold study's inputs and the new traces
were copied to its `replays/study/` (gitignored).

## 2026-11-07 — The second tower before the first wave, retried over v11: rejected; a correction to the Gold study

The user's "Да, начинай" for the Gold study's first candidate. The first wave was looked at again before any code
(`docs/data/study-2026-11-07-gold/first_wave.py`, `first_wave.txt`), and the study's premise did not hold.
- **The medians had misled.** The study had our towers at the first contact as one in lost races and two in won ones.
  The means are 1.6 and 1.7.
- **The rest is the same too:**
  - the contact turn (24 and 25), the enemy knights within 500 (3.7 and 3.5) and alive at turn 25 (4.2 and 4.2);
  - the queen's 20 turns (about 10 top-ups and 9.5 kiting moves, about 120 from her tower);
  - our tower HP at turn 25 (849 and 890), our income and barracks timing.
- **What differs:**
  - the enemy knights stay within 250 of her on 13.0 of the 20 turns against 10.7, and the loss is 12.5 against 5.9;
  - the opponents score 15.8 against 15.1, and the starting HP is 66 against 72.
- At the same contact timing (turns 22-27), two towers cut the first-contact loss from 16.8 to 10.0 HP. The share of
  games won only moves from 57 % to 61 %.

**The local test** of the 2026-11-05 flags over v11 (`docs/data/exp-2026-11-07-first-wave-gold/`, seeds 1 + 397 k,
k < 500):
- `WAVE_TOWERS=2`: S 0.4515 (CI 0.4185..0.4845) against v11, rival −5.9 pp, field −3.0 pp;
- `TOPUP_FROM=2`: S 0.4470, rival −7.3 pp, field −2.5 pp.
- Both fail the development bar. The candidate is rejected before a screen, and no PV3 block is used.

**Corrections** in the Gold study's README (finding 2, candidate 1), STATUS, SUMMARY and the architecture page. The
earlier DEVLOG entry and the commit message of ecac692 keep the median reading, and this entry corrects them.

Not committed.

## 2026-11-07 — The first wave in the Gold replays: forward contacts and merged waves

The user's "Да, разбирай": look at the replays for what decides the first wave in the Gold HP races v11 loses. Study
section 6 of `docs/data/study-2026-11-07-gold/README.md`.

**Tool:** `cr.tools.WaveTrace`, the gradle task `waveTrace`.
- It replays each game with the recorded commands and writes the first wave turn by turn, from 3 turns before the first
  contact to 29 after.
- Per turn: our queen's position, HP, loss by source, command and step; the own towers covering her, each with HP,
  range and distance; the enemy knights within 250 and 500, with their HP and how many stand inside our tower ranges;
  our towers' damage and kills (from a probe without our towers); the enemy queen's distance and the spawns.
- It also writes a summary of window metrics per game.
- 171 Gold games have a contact. The output is gitignored in `replays/study/gold-2026-11-07/waves/`, with sha256 of
  `summary.csv` 65f5c722…

**Method:** a workflow of 18 agents (the session runs under the user's standing ultracode setting).
- Six readers took about 18 races each and wrote a narrative per game with patterns and hypotheses.
- A consolidator kept nine measurable hypotheses.
- Nine verifiers computed them over all 106 races, with bootstrap CIs, rank tests, strata of contact turn and towers,
  and refutation attempts.
- A synthesizer ranked the survivors, and a skeptic recomputed the claims and challenged them.
- The whole result is `wave_workflow.json` in the study folder. `wave_mechanisms.py` recomputes the headline numbers
  independently (`wave_mechanisms.txt`).

**Findings** (lost against won races; the first-wave loss to knights is 12.5 against 5.9 HP):
- **Where the queen meets the wave.** She is 444 from our back edge in lost races against 380 (CI +15..+121). In the
  forward half the loss is 15.8 against 5.6; in the back half 6.2 against 6.0.
- **Merged waves.** 19 of 44 lost races against 7 of 62 won (odds ratio about 7 in every stratum), 20 of the 26 in the
  forward half.
  - The loss from the merge on is 7.5 against 0.6, the whole gap. Unmerged races lose 6.7 against 5.7.
  - On the merge turn the queen moved toward the enemy in 10 of 19 lost merges (skeptic, p 0.016).
- **Standing at an own tower with a knight in reach**, when `kite()` finds no step: 3.6 against 0.8 HP. At the same
  crowd it costs 2.6 HP a turn against 1.25 for a kite step. It is fragile: three races hold 45 %.
- **Refuted or weak:** the defence walk as such, the kite step re-firing the defence rule, pinned BUILDs, kiting bound
  to one tower, site shields, the board edge.

**Candidates:**
- A. Meet the first wave back: while an enemy wave is coming or on her, no forward defence sites, ladder targets or kite
  steps.
- B. Never stand with a knight within 155.
- C. Hysteresis on the defence radius.

Before any of them, local games must be checked for forward contacts and merges, since the panel may not produce them.

Records: the study README (section 6), STATUS, SUMMARY, PLAN. Not committed.

## 2026-11-07 — Meet the first wave back: the ladder's anchor to turn 30 passes P2

The user's "Да, начинай" to candidate A of the first-wave study. The record is
`docs/data/exp-2026-11-07-meet-back/README.md`, which has the hypothesis and bar written before the comparisons, the
probes, the design, both sweeps, the screen and the verdict.

**Local check first.** `LocalProfile` measures the first wave as the Gold study did: the contact, the queen's distance
from her back edge, the 20-turn loss to knights and merged waves.
- The mirror and the rival reproduce Gold's pattern.
  - The contact is at 409 and 423 (median), against 411 in Gold.
  - Merged waves come in 24 % of the games.
  - The loss is 10.7 against 5.0 beyond and within 406.
- `gold_reference.py` applies the same measures to the study's WaveTrace files.

**Probes.** `THREAT_RADIUS=350` loses badly (S 0.39) and `KITE_PULL=200` changes nothing. Neither moves the contact.

**Design.** A workflow of four agents: three designers (the ladder, the defence rule and kiting, the build order) and a
judge. It is saved as `design_workflow.json`.
- The place of the contact is set by the ladder's pull toward the home corner before any threat rule acts.
- Three flags, all off by default:
  - `WAVE_ANCHOR` with `WAVE_UNTIL`: the tower target nearest the point at the walker's height, A % of the way back to
    her edge, in the first-wave window, from the second tower on.
  - `DEFENCE_FWD`, with `DEFENCE_UNTIL` added after sweep 1: the defence tower not ahead of the queen.
  - `STAND_REACH`: a forced kite step instead of standing with a knight in reach.

**Implementation.**
- `MainBot.nextSite` and `firstWaveWindow`, the defence rule and `kite()`.
- Three tests in `StrategyParamsTest`, mirrored to the right-side home.
- The four new keys entered every version snapshot with their off values.
- A review workflow (four lenses, refuters per finding) found no defect in the bot. Its findings were acted on:
  - test cases that did not discriminate (the scope, A=50 against A=100, the window's owner and type checks, the exact
    forced step, the mirrored side);
  - the profile's held-target measure, which counted the contact turn.
- `LocalProfile` also gained the HP flow by phase (both queens, knights and towers) and the mechanism measures.
- A new tool, `cr.tools.LocalTrace` (`./gradlew localTrace`), prints local games turn by turn in DeathTrace's columns.
- Full suite: 169 tests pass, 3 skipped.

**Sweeps** on the development seeds 1 + 397 k, k < 500, with `sweep.sh` and `profile.sh`.
- Sweep 1: the anchor halves the first-wave loss.
  - Every arm except `STAND_REACH` still loses 2-6 pp to field. `DEFENCE_FWD=150` loses exactly 2.0 pp, on the bar's
    edge, with a small first-wave effect.
  - In the mirror the anchor at 50 meets the wave at 305 instead of 409, with 48 merged waves instead of 95 and a
    first-wave loss of 4.2 instead of 7.8.
  - With the defence limit the loss falls to 3.2 and the merged waves to 31.
  - The anchor at 50 also loses 3 pp to the rival.
  - The HP flow shows the cost after turn 50. Against field our queen loses 7.3-9.7 HP to knights over turns 50-249,
    against v11's 5.3.
- Sweep 2: the anchor's window decides it.
  - Windows to 25-35 score 0.552-0.559 against v11 and −1.35 to +0.3 pp against field. The window to 40 loses 2.3 pp
    and the window for the whole game scores 0.489.
  - The defence limit costs field 3-3.5 pp even when it ends at turn 60.
  - The window to 30 is chosen, the middle of the plateau.

**P2 screen** of `current?WAVE_ANCHOR=50,WAVE_UNTIL=30` against v11 on PV3 screen block 5, seeds 1005000000 + 397 i:
`C="current?WAVE_ANCHOR=50,WAVE_UNTIL=30" bash docs/data/exp-2026-11-07-meet-back/screen.sh`.
- S 0.5654 (CI 0.5523..0.5784), 1320 of 2000 maps changed.
- boss delta 0.0000, field −0.0149 (CI −0.0227..−0.0071), rival +0.0135 (CI −0.0013..+0.0283).
- The candidate had no failure in its 13000 games. G3 is skipped.
- G0-G2, G4 and G5 pass.

The block is recorded in `docs/data/seed-ledger.json`; the next screen block is 6. The candidate is the new local
champion by P2. Whether it becomes the default (v12) and whether it is uploaded are the user's decisions. S is below
0.60, and a final evaluation against v11 would come first.

Records: the experiment README, STATUS, SUMMARY, PLAN, the seed ledger. Not committed.

## 2026-11-07 — v12: the first-wave anchor becomes the default

The user's "Да, v12" after the meet-back screen.
- `Params`: WAVE_ANCHOR=50 and WAVE_UNTIL=30 are the defaults.
- `cr.bot.v12` is a frozen copy of current (GreedyBot, RoutePlanner, ApproachPlanner, made as v11 was).
- `versions/v12.properties` is v11's snapshot with the anchor.
- BotFactory, LocalGames (v12 the default opponent; v11 relabelled the selected version) and `visualizer/local.js` know
  v12.
- `.ai/project.md` and `docs/visualizer.md` name v00-v12; AGENTS.md is resynced.

Tests:
- `MainBotTest.withDefaultsCurrentPlaysAsV12` covers the fixture seeds and block 5's maps, and
  `withV11ParamsCurrentPlaysAsV11` covers block 4's. The V02/V05-V10 strings name WAVE_ANCHOR=0.
- `BotFactoryTest` checks the v11 → v12 chain and the live defaults equal to v12.
- `LocalGamesTest` checks 15 choices with v12 the default.
- `StrategyParamsTest` has a default case in `waveAnchorKeepsTheTowerTargetsBack`. `waveTowersBuildTheSecondTowerBeforeTopUpsAndMines`
  names WAVE_ANCHOR=0, since it tests the old WAVE_TOWERS rule on v11's ladder.

Checks:
- Java: 170 tests, 3 corpus tests skipped.
- Tools: 59 OK. Visualizer: 18 of 18.
- `./gradlew bench -Pbot1=v12 -Pbot2=v11 -Pmaps=500 -PseedBase=1 -PseedStride=397`: 0.559, as the candidate in the sweep
  (0.5590).

v11 stays the selected version and the arena's; v12 is not uploaded. Not committed.

## 2026-11-07 — v12 prepared for the arena: the final evaluation and the artifact

The user's "Да, готовь".

**Final evaluation** of v12 against the selected version v11 on PV3 evaluation block 1, seeds 2001000000 + 397 i.
Command: `bash docs/data/exp-2026-11-07-meet-back/eval.sh`. Raw reports: `replays/bench/exp-2026-11-07-meet-back/eval/`.
- S 0.5716 (CI 0.5587..0.5845); 1299 of 2000 maps changed.
- boss delta 0.0000; field −0.0123 (CI −0.0196..−0.0049); rival +0.0163 (CI +0.0022..+0.0303).
- v12 had no failure. G0-G2, G4 and G5 pass; G3 is skipped.
- S is below the 0.60 recommendation, so an upload would be an exception.
- The block is recorded in the seed ledger; the next evaluation block is 2.

**Artifact**, `./gradlew submit` with empty PARAMS:
- `3208b011415504ac2776a72159e9d79fc92d7d3101bd7070b8eb282ec4b30271`, 88,517 characters;
- build `58d513ae` (turn 0: `TRAIN 5 8 13 5 1 3 10 14`), config `7b8e0525`.

**Reproducibility, before any commit.**
- A second build gave the same bytes.
- A temporary index took the working tree as it stands (`GIT_INDEX_FILE`, `git read-tree HEAD`, `git add -A`,
  `git write-tree`: tree 355b8617). `git archive` of that tree, built with `./gradlew -p <export> submit`, gave the same
  bytes.

**procCheck:** procCheck vs v01 100 maps @5000: 200/200 identical to current, 200 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 264.8 ms, later 6.7 ms; vs boss 100 maps @6000: 200/200 identical to current, 200 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 298.1 ms, later 7.7 ms.
- v12's 121 ms turn in the boss bench (3 threads, 200 ms budget) did not recur: at CG's 50 ms its later turns stay at
  most 7.7 ms.

**Kept copy:** `artifacts/3208b011/Player.java` in this worktree, gitignored. It goes to the main checkout with the merge.

**Next.** On the user's decision: the commit and the merge into master, then from the main checkout
`python -B -I tools/arena.py follow v12 --selected v11` before the paste. v11 stays the selected version until P1 judges
two Gold placements of v12. Not committed.

## 2026-11-07 — v12's two Gold uploads: v12 selected under P1

The user's "Сделал 2 загрузки". Both ran with `python -B -I tools/arena.py follow v12 --selected v11` in the main checkout.
- Upload 1 is agent 6860036: placement 19.64, rank 88 of 348.
- Upload 2 is agent 6860166: placement 21.07, rank 34 of 348.
- `cgAttribute`: SAME 90/90 in each, against `artifacts/3208b011/Player.java`. The marker `58d513ae` is in all 180 games.
- The follow tool's data files were copied from the main checkout: the registry, the four new manifests and the
  re-fetched manifest of v11 upload 4.

**P1** (upload 2's `checks/arena-compare.json`):
- Mean: 20.36 against v11's Gold 17.08, +3.28 against −M = −2.46.
- Performance: 20.38 ± 0.48 against 16.89 ± 0.49 at Gold's refitted scale 3.04, +3.48 ± 0.69.
- v12 is not clearly worse, and in fact clearly better: **v12 is the selected version**. Its artifact `3208b011` is the
  rollback artifact.
- Gold's own M is now 2.54 on 2 df. The verdicts keep Bronze's 2.46, by the user's decision.

**The rule on the arena.**
- `./gradlew waveTrace -Pagents=6860036,6860166 -Pout=replays/study/gold-v12-2026-11-07/waves
  -Preplays="../../../replays/arena/v12/gold/upload-01/games ../../../replays/arena/v12/gold/upload-02/games"`: 176 games
  with a contact.
- `gold_reference.py` gives the first wave met at 287 from the back edge (median; v11 411), 37 contacts beyond 406
  (v11 88), a loss of 6.9 HP (v11 11.4) and 45 merged waves (v11 69).
- `wave_mechanisms.py` gives the HP races:
  - the distance no longer separates lost from won (322 against 324);
  - lost races still lose 10.2 HP to the first wave against 3.4, in the back half too;
  - merged waves mark 12 of 42 lost races.

**Equal scores.** 918143672 (75:75) and 918166983 (51:51) are the fifteenth and sixteenth equal-score games. Both rank
player 0, which was us, first, and the battle lists give a draw.

**Local against arena.** P2's S 0.5716 turned into +3.3 points. The panel undervalues this kind of change, as it
undervalued v08's.

Records: `docs/arena-uploads.md` (the section and the table), BOTS (Uploads, Artifacts, versions), STATUS, SUMMARY,
`docs/local-screen.md` (v12's row), `docs/rules/inferred.md` and the architecture page (now v12's). Not committed.

## 2026-11-08 — Study of v12's 180 Gold games: the loss anatomy and the next step

The user's "Можешь сделать анализ и предложить следующий наиболее перспективный шаг по улучшению бота?". Study
`docs/data/study-2026-11-08-next-step/` (README, `next_step.py` → `next_step.txt`, `readers/`, `designs/`,
`workflow-result.json`); the Gold ladder `docs/data/leaderboard-gold-2026-11-08.json`.

**Data.** cgStudy over v12's two Gold uploads, v11's two, the Legend corpus (88 games) and cg2's Gold games; DeathTrace of
both queens in v12's 180 games and of ten Legend players; the meet-back WaveTrace summaries; all manifests and bench
reports for the seat. Inputs in the main checkout's `replays/study/gold-v12-2026-11-08/` (sha256 in the README). The
public Gold leaderboard (347 agents, none eligible, top 26.54; aabzac 34th with 21.07) fetched with the corpus tools'
`explore_lb.py`; raw `replays/cg/leaderboard/gold-20261108-1849.json`.

**Method.** A workflow (`wf_7ae430be-6dc`, 29 agents planned): seven readers (losses, midgame, seat, first wave,
opponents, code, history) and four designers returned; the two refuters per proposal, the synthesizer and the critic
failed on the user's 5-hour usage limit, twice. Section 8 of `next_step.py` recomputes the two main proposals' claims on
the 42 lost races instead; the readers' other numbers are theirs and marked so.

**Findings.** 42 lost races and 29 deaths of 71 losses; 39 % against the 58 opponents rated 20+. The races: a steady
bleed (their knights on our queen 52 turns a game against 24; ours take 1 HP a phase off their queen after turn 50).
First wave: lost races meet it before the second tower stands (contact 24.5, tower 25.2); second tower 3+ turns before
the contact: 25 % lost and 1.4 HP, 3+ after: 63 % and 11.6 HP. Midgame: 200 of 360 contact episodes on turns 50-249
begin while the queen walks to a site (2.04 HP each against 0.97 at a tower; 197 of 199 with a knight already within
500). Deaths: economic collapses (opponent income 8 at turn 150 against our 1.5). Our queen pumps towers 36 % of her
turns (Legend 16 %) but loses the least per contact turn (0.47 against 0.70-1.06). Seat: the engine's collision order
(player 0's creeps, queen 0, player 1's creeps, queen 1) costs seat 1 about 1 Gold point for everyone; our bot is
point-symmetric.

**Recommendation.** "Meet every wave at a standing tower": `WAVE_TOWER_HP` (the first tower pumped to 400-500 while the
first wave comes) and `LADDER_CLEAR` (no ladder walk while an enemy knight is within ~500 after the first-wave window);
each flips 8-9 of the 42 lost races at full effect, both 19. One development sweep with the deaths tripwire, then the P2
screen on screen-pv3 block 6. Not the step: economy flags, a trailing-side hold, a rollout controller, the seat.

Records: the study README, SUMMARY (Сейчас and a decision entry), PLAN (phase 3), STATUS (the next step). Not committed.

## 2026-11-09 — Meet every wave at a tower: LADDER_CLEAR=500 passes P2; the first-wave cap does not

The user's "Да, делай" on the study's recommendation. Experiment `docs/data/exp-2026-11-09-meet-waves/` (README with the
hypothesis and the bar written first, `sweep.sh`/`sweep_table.py` → `sweep.txt`, `profile.sh`/`profile_table.py` →
`profiles.txt`, `screen.sh` → `g1.json`, `g2.json`, `g4.json`, `g4-rerun.json`, `g5.json`, `eval.sh` prepared). Raw reports
in the main checkout's `replays/bench/exp-2026-11-09-meet-waves/` (`dev/`, `profiles/`, `screen/`, the logs).

**Code** (`current`, off by default; `current` plays as v12, `MainBotTest.withDefaultsCurrentPlaysAsV12`):
- `WAVE_TOWER_HP=H`: with fewer than 2 own towers and an enemy knight wave coming, the touched tower is topped up only
  while its HP is below H (the touch rule's threshold, `MainBot.play`).
- `LADDER_CLEAR=R`, `LADDER_CLEAR_MAX=N`: after the first-wave window and with 2 own towers, while an enemy knight is within
  R and none within THREAT_RANGE, the ladder's walk to a new site (and INCOME_LATE's, and the idle walk home) becomes a
  walk to the nearest own tower outside the enemy towers' ranges (a top-up when touched); a spell lasts while a knight
  stays within R and ends after N holds (0: no cap). A gate before the ladder branch; `clearRun` like `kiteRun`.
- `cr.tools.LocalProfile`: two new lines, the second tower's turn minus the first contact, and the midgame contact
  episodes (turns 50-249) begun on a walk / at an own tower / otherwise with their HP to knights (`midgame`).
- Tests: `StrategyParamsTest.waveTowerHpCapsTheFirstTowersPumpWhileAWaveComes`,
  `ladderClearHoldsTheQueenAtHerTowerWhileAKnightIsNear`; the snapshots `versions/v01-v12.properties` list the three new
  parameters at 0 (`BotFactoryTest.frozenSnapshotIsIndependentOfLiveDefaults`). Full suite green in the worktree (27 s).
  The worktree got a copy of `refs/referee-csj/config/level4/Boss.java` for the boss series.

**Development sweeps** (seeds 1 + 397 k, k < 500, both seats; v12 controls 0.7610 against rival, 0.9390 against field):
- `WAVE_TOWER_HP` 400 / 500 / 600: S 0.474 / 0.5025 / 0.499 against v12, rival −3.1 / −1.3 / −0.9 pp, field −2.6 / −1.8 /
  −0.1 pp. The profile at 500: the second tower stands 2 turns earlier relative to the contact, the first-wave loss falls
  4.4 → 3.3 HP, the mirror's deaths halve (21 → 9), the summed tower HP at turn 50 is 4-7 % lower; no score. Off.
- `LADDER_CLEAR` 400 / 500 / 600 / 700: S 0.580 / 0.6025 / 0.605 / 0.572; rival +5.7 / +6.65 / +4.95 / +4.55 pp; field +2.4 /
  +3.3 / +3.6 / +2.6 pp; `LADDER_CLEAR_MAX=15` changes nothing. The candidate: 500, the middle of the plateau.
- Profiles (200 maps): the episodes begun on a walk fall 3.3 → 0.6 (mirror), 4.5 → 0.8 (rival), 8.0 → 1.0 (field) a game;
  our queen's knight damage on turns 50-249 8.7 → 5.7, 12.8 → 9.3, 6.8 → 1.8; deaths 21 → 18, 39 → 30, 13 → 3 per 400
  games; towers, income and gold mined unchanged; the enemy queen loses 0.5-2.7 HP less to our knights.

**P2 screen** of `current?LADDER_CLEAR=500` against v12 on PV3 screen block 6 (seeds 1006000000 + 397 i; the ledger's
next block is 7): G1 S 0.5960 (CI 0.5817..0.6103), W/D/L 2202/364/1434, 1931 of 2000 maps changed; G2 boss 0.9990 against
0.9990; G4 field 0.9690 against 0.9180, +0.0510 (CI +0.0414..+0.0606); G5 rival 0.8140 against 0.7392, +0.0747
(CI +0.0588..+0.0907); G3 skipped. G0: one slow turn in the first field run at 8 threads (52.7 ms; v12's own mirror had a
64.1 ms turn); the series repeated at 2 threads held the same 4000 games (`same_games.py`) with no slow turn, so G0 passes
by the quiet repeat as in the waves experiment. **Verdict: pass; the local champion by P2.** The default, a freeze as v13,
the final evaluation on evaluation block 2 and an upload are the user's decisions.

Records: the experiment README, the seed ledger (block 6 used, next 7), BOTS (flags), STATUS, SUMMARY, PLAN. Not
committed.

## 2026-11-09 — Freeze v13: no ladder walk into a visible wave (LADDER_CLEAR=500); the final evaluation and the artifact

The user's "Заморозим v13".
- `Params.LADDER_CLEAR` defaults to 500. `cr.bot.v13.GreedyBot`, `RoutePlanner` and `ApproachPlanner` are copies of
  `current` at the freeze (package, class names, the frozen header, `name()`; no `queenSteps()`); `versions/v13.properties`
  is v12's snapshot with LADDER_CLEAR=500. `BotFactory`, `LocalGames` (v13 the default opponent, 16 bots),
  `visualizer/local.js`, `docs/visualizer.md` and `.ai/project.md` (v00-v13; AGENTS.md resynced) know v13.
- Tests: `MainBotTest.withDefaultsCurrentPlaysAsV13` (fixture seeds and PV3 screen block 6's first maps) and
  `withV12ParamsCurrentPlaysAsV12`; the V02-V11 constants add `LADDER_CLEAR=0`; `BotFactoryTest`'s chain v12 → v13 and the
  live defaults = v13; `LocalGamesTest`'s bot count 16; `StrategyParamsTest.ladderClearHolds…` sets `LADDER_CLEAR=0` for its
  v12 baseline. Full suite green: 173 tests, 3 corpus tests skipped (no arena replays in the worktree).
- `docs/bot-architecture.html` rewritten for v13: the header, the decision flow (a step 2b node), the pseudocode, the
  target-choice list, the versions table and paragraph, the files map, the gaps and the directions row.

**Final evaluation** (`eval.sh`, PV3 evaluation block 2, seeds 2002000000 + 397 i; the ledger's next evaluation block is 3):
G1 S 0.5958 (CI 0.5819..0.6096) against v12, W/D/L 2190/386/1424, 1942 of 2000 maps changed; G2 boss 1.0000 against
1.0000; G4 field 0.9673 against 0.9239, +0.0434 (CI +0.0342..+0.0526); G5 rival 0.8170 against 0.7509, +0.0661
(CI +0.0505..+0.0817); G3 skipped. G0: 5 slow turns in the first field run at 8 threads (93.3 ms; v12's own field control
had 2 with 100.1 ms, its mirror 1); the series repeated at 2 threads held the same 4000 games (`same_games.py`) without a
slow turn (5.7 ms), so G0 passes by the quiet repeat (`eval-g4-rerun.json`). The screen replicates (0.5960 → 0.5958,
field +5.1 → +4.3 pp, rival +7.5 → +6.6 pp). S is 0.004 below the 0.60 upload recommendation: an upload is an exception.

**Artifact.** `./gradlew submit` with empty PARAMS: `85897d90c377ada9354eb5238081aa16c3bfb6c6de3bca4a88ae089d6bc9cddd`,
89,252 chars, build `a19a87ca` (turn 0: `TRAIN 10 1 9 10 8 7 12 10`), config `0c433665`; a second build gave the same
bytes; the kept copy `artifacts/85897d90/Player.java` in the main checkout. procCheck vs v01 100 maps @5000: 200/200
identical to current, 200 wins, 0 timeouts, no extra, late or stderr lines, max first turn 199.7 ms, later 8.0 ms; vs boss
100 maps @6000: 200/200, 200 wins, 0 timeouts, max first 148.0 ms, later 6.1 ms. Raw reports and logs in the main
checkout's `replays/bench/exp-2026-11-09-meet-waves/` (`eval/`, `submit.log`, `proccheck-*.log`).

Records: the experiment README (v13, Final evaluation, Artifact), BOTS (versions, Artifacts, flags), STATUS, SUMMARY,
PLAN, the seed ledger (evaluation block 2 used, next 3), `docs/local-screen.md` (v13's row), the architecture page. Not
committed; not uploaded (the user's decision: `tools/arena.py follow v13 --selected v12`, then the paste, twice).

## 2026-11-09 — v13 upload 1 in Gold: 21.95, rank 18/348; the follow's stop and its fix

The user's "Можешь запустить загрузку?" while away from the computer: neither browser had a CodinGame session (the
built-in pane showed the guest IDE, Claude in Chrome was not connected), so the paste stayed the user's. Back at the
computer the user played one IDE game against the boss, pasted the kept copy `artifacts/85897d90/Player.java` and ran
`python -B -I tools/arena.py follow v13 --selected v12` from the main checkout.
- **The stop.** For a new label the command defaults to the main checkout's `build/submit/Player.java`; v13 had been
  built in the worktree, so that file still held v12's `3208b011`. The command saved v12 upload 2 (21:03:38, 90 games,
  marker `58d513ae`), saw agent 6868408 at 21:06:35 and stopped at 21:06:41: "plays build a19a87ca, not build 58d513ae
  of the artifact 3208b011". The agent's build was v13's: the paste was right, the default wrong.
- **The fix.** `follow v13 --selected v12 --artifact artifacts/85897d90/Player.java` at 21:09:40 resumed from step 4:
  game 919171235 carried build `a19a87ca`, the agent was registered as v13 upload 1 at 21:09:45 and followed (snapshots
  at 21, 33, 44, 57, 68, 81, 92, 95 and 100 %; the games fetched every minute).
- **Placement** complete at 21:29:49: local rank 18/348 (global 132), score 21.95, `eligibleForPromotion` false;
  90 games, 52 wins (seat 0: 27 of 41, seat 1: 25 of 49); the referee removed the opponent in 919171244 (Aa123456, a
  turn-2 timeout); 919175620 ended 70:70 at turn 250 with us as player 0, ranked a win (the seventeenth equal-score
  game); 59 of 90 games reached turn 250. Opponents' median 21.81 (v12's placements 19.5-19.7): 11 games against players
  rated 23 or more (5 won), 53 against 20-23 (28), 21 against 17-20 (14), 4 below 17 (4).
- **Code:** `cgAttribute` against the kept copy: SAME 90/90, 19,341 turns; marker `a19a87ca` in all 90.
- **P1:** performance 22.20 ± 0.67 (Gold scale 2.99 on five uploads); 21.95 against v12's mean 20.36 is +1.59, inside
  M 2.46: no early rollback (that needs a score below 15.43); the second upload decides. The follow for it was started
  at 21:31:08 and names the kept copy to paste.
- Files: `replays/arena/v13/gold/upload-01/{games,snapshots,checks}` in the main checkout;
  `docs/data/arena-6868408-placement-2026-11-09.json`, `docs/data/arena-6868408-games-2026-11-09.json`, the registry entry
  and the re-fetched manifest of v12 upload 2, copied into the worktree.

Records: BOTS (Uploads), `docs/arena-uploads.md` (the v13 section), STATUS, SUMMARY, PLAN, `docs/local-screen.md`. The
memory note on `tools/arena.py` gained the `--artifact` lesson. Not committed.

## 2026-11-09 — v13 upload 2 in Gold: 21.65, rank 22/348; P1 verdict: v13 selected

The user's "Вставил" (the second paste of the kept copy). `python -B -I tools/arena.py follow v13 --selected v12`, started
at 21:31:08 (the kept copy is the default for a known label), saved upload 1 at 21:31:13, saw agent 6868474 at 21:35:15
(10 % played), checked game 919179259 (build `a19a87ca`) and registered it as v13 upload 2 at 21:35:20.
- **Placement** (snapshots at 10, 22, 34, 50, 64, 81, 92 and 100 %): complete at 21:54:29, local rank 22/348 (global
  136), score 21.65, `eligibleForPromotion` false; 90 games, 55 wins (seat 0: 25 of 39, seat 1: 30 of 51); no referee
  removal, no equal score; 58 of 90 games reached turn 250; opponents' median 20.44 (58 games against 20-23, 30 points;
  24 against 17-20, 17; 8 below 17, 8).
- **Code:** `cgAttribute` against the kept copy: SAME 90/90, 18,930 turns; marker `a19a87ca` in all 90.
- **P1 against v12** (upload 2's `checks/arena-compare.json`; Gold's scale refitted at 2.71 on six uploads):
  - mean 21.80 (21.95, 21.65; SD 0.21) against 20.36, +1.44 against −M = −2.46;
  - performance 21.75 ± 0.43 against 20.27 ± 0.45, +1.48 against −2 SE = −1.23;
  - neither rollback condition holds: **v13 is the selected version**; `85897d90` is the rollback artifact for the next
    candidate. Gold's own M is 2.09 on 3 df; the verdicts keep Bronze's 2.46 (the user's decision of 2026-11-07).
- **Local against arena:** S 0.5958 → +1.44 points (v12: 0.5716 → +3.28).
- Files: `replays/arena/v13/gold/upload-02/{games,snapshots,checks}` in the main checkout;
  `docs/data/arena-6868474-placement-2026-11-09.json`, `docs/data/arena-6868474-games-2026-11-09.json`, the registry and
  the re-fetched manifest of upload 1, copied into the worktree. The equal-score game 919175620 of upload 1 is the
  seventeenth in `docs/rules/inferred.md`.

Records: BOTS (versions, Uploads, Artifacts), `docs/arena-uploads.md` (upload 2 and the verdict), STATUS (the selected
version), SUMMARY, PLAN, `docs/local-screen.md`, `docs/rules/inferred.md`, the architecture page (v13 selected), the
experiment README (On the arena). Committed as 75f4bf9 on the user's request (the freeze, the study, the experiment,
both placements and the records, 81 files), then merged into master by fast-forward on the user's request (2026-11-09); the
main checkout's working copies of the registry and manifests were identical to the committed ones and were replaced by them.

## 2026-11-09 — tools/arena.py: a stale default file no longer stops a correct paste

The user asked why `follow v13` stopped and what is better than remembering `--artifact` ("сделай"). The cause: for a new
label the command expects `build/submit/Player.java` of the checkout it runs in; v13 was built in a worktree, so the main
checkout's file still held v12's artifact, and the marker check stopped a correct paste.
- `check_build` now returns the artifact to register. The expected file's marker confirms the paste as before. When the
  agent prints another build, the kept copies `artifacts/*/Player.java` are searched for that build (known bytes by the
  registry, new bytes by one `artifactInfo` call each): a copy that no other label owns is registered instead, with a
  warning naming both files. Another label's artifact, or a build no kept copy prints, still stops the command with
  nothing registered. `same_configuration` is checked again on the adopted record.
- `stale_default`: for a new label with the default file, a warning before the paste when `build/submit/Player.java` is
  older than the newest kept copy ("if the file to paste is another build, stop now and pass --artifact").
- Tests (`tools/tests/test_arena_follow.py`): the fake Gradle identifies files by their bytes; three cases added — the
  stale default with the kept copy the agent plays (both warnings, the copy registered, two `artifactInfo` calls), another
  label's build with its kept copy present (stopped), a build no copy prints (stopped). `python -B -I -m unittest discover
  -s tools/tests -p "test_*.py"`: 62 OK. The first run of the new test failed on Windows only because the fixture's
  epoch-1000 clock gave a file time before 1970; `file_time` now falls back to the raw seconds and the test uses 2023 times.
- Records: the module docstring, `docs/arena-uploads.md` (Tools, steps 1 and 4), `.ai/project.md` (the arena row,
  AGENTS.md resynced), the memory note on the tool.

## 2026-11-09 — Study of v13's 180 Gold games: the cover, the dead turns and the next step

The user's request, the same as on 2026-11-08: an analysis and the single most promising next step. Worktree
`claude/bot-analysis-next-step-17e972` at 639c33e, clean; no bot code changed. The whole record is
`docs/data/study-2026-11-09-v13-gold/` (README, eight scripts with their outputs, the probe).
- **Inputs:** `cgStudy` and `deathTrace` (our queen and the opponents') over v13's two Gold uploads into
  `replays/study/gold-v13-2026-11-09/`; v12's inputs are those of the study of 2026-11-08. A new probe outside the build,
  `probes/ArenaProbe.java`, replays the recorded games through `Rules` for both seats: the queen's turn with her
  command's target, the tower HPs, the knights near her with their HP, the own towers covering her and the best cover
  within reach; the structures built and lost with the cause; every barracks release with WaveScan's damage. Its `local`
  mode traces in-process games (v13 against v13, `rival`, `field`, 100 maps each on 1 + 397 k).
- **What v13 is on the arena:** 107 won, 73 lost (39 races, 34 deaths) against a stronger field (median 20.90, v12's
  19.69); against 20+: 31 deaths, 28 lost races. The gate cut the contacts begun on a walk from 3.9 to 0.7 a game, but the
  midgame contact damage stayed (15.5 → 15.7 HP a game; 27.2 → 28.8 against the 20-22 band) and the ladder slowed (3.80
  towers at turn 100 against 4.22; 46 stalled games at 48 %).
- **Where the HP goes:** +7 HP in turns 0-50, level to 100, −5.4 in turns 100-200. The opponents train 36.7 knights from
  turn 50 to our 21.7 at the same HP a knight (0.43 and 0.49); but the same 41 enemy knights cost our queen 15.3 HP in
  the lost races and 3.8 in the won ones: the races are decided by the defence.
- **The cover:** the HP a contact turn costs our queen is 1.11 under one covering own tower, 0.46 under two, 0.17 under
  three, 0.16 under four or more; the gradient holds within the tower count, the knight count, the result, v12's games
  and every local series. In lost games 27.0 of 31.6 HP go under one or two towers. A better-covered spot is within 180
  on 46 % of the contact turns and 52 % of the gate's turns; of the episodes begun under one tower (10.3 HP each) 77 %
  had one. The gate, the flight and the idle rule pick the nearest tower, the kiting any step inside one tower's range.
- **The dead turns:** 49.9 top-ups a game land on a tower at 700 HP or more and 42.5 add 10 HP or less; the opponents
  rated 22+ add more tower HP with half the top-ups. A check against confounding: among releases that start with no
  knight on the board, our towers' mean HP shows no gradient, the covering count does; so "thicker towers" is not the
  claim.
- **The economy:** thirteen exploratory arms of existing flags over v13 on the development seeds (`explore.sh`,
  `explore.txt`; raw reports `replays/bench/study-2026-11-09-v13-gold/dev/`): the late income under cover 0.4675-0.5050
  against v13, the income target 0.4655 and 0.3875, `TRAIN_SYNC=0` 0.5075, the spell cap 5 maps changed, more towers
  0.4480. Nothing gains; no fresh block was used.
- **The proxy:** from turn 50 the Gold opponents release from 991 away (damage 5.86 a release), `rival` from 1,228 (2.90),
  `field` from 1,255 (0.34); the local midgame is two to seven times softer than the arena's.
- **The proposal:** stand where the towers overlap — the hold, the flight and the kiting choose the spot by the number
  of own towers covering it — with two companion flags (no top-up of a full tower; the gate ignores dying knights); a
  development sweep, then P2 on screen-pv3 block 7. After it the economy with the dead turns and a rival with a forward
  barracks. The user decides.
- Files: the study directory; raw inputs and reports in the worktree's `replays/study/gold-v13-2026-11-09/` and
  `replays/bench/study-2026-11-09-v13-gold/`, copied to the main checkout's `replays/` (gitignored). `Boss.java` was
  copied into the worktree's `refs/` for the bench task (gitignored).

Records: STATUS (v13 in Gold, waiting on the user), SUMMARY, PLAN, `docs/local-screen.md` (PV5, not represented). Not
committed.

## 2026-11-10 — Stand where the towers overlap: HOLD_OVERLAP=300 with IDLE_OVERLAP=1 passes P2

The user's "Да, начинай" on the study's proposal. Worktree `claude/bot-analysis-next-step-17e972` at 639c33e with the
study's and this experiment's uncommitted changes. The record is `docs/data/exp-2026-11-10-overlap/` (README with the
hypothesis written first, the sweep, profile and screen scripts, their outputs).
- **Code:** six parameters in `cr.bot.Params`, all 0 by default, and `MainBot`: `overlapSpot` (the spot with the most own
  towers covering it among her place, 24 headings and the touch points of own towers, within ceil(R / 60) predicted
  steps; none inside an enemy tower's range, in the hold none within THREAT_RANGE of an enemy knight; a tower's touch
  point before open ground on a tie; null when nothing beats the end of v13's walk) for `HOLD_OVERLAP` in the gate's hold
  and the flight, `OVERLAP_FIRST` (that search before the touch rule's top-up and mine upgrade), the bonus of
  `KITE_OVERLAP` in the kiting's score, `idleTower` for `IDLE_OVERLAP` and `PUMP_LOW` (a planned walk), `clearOfKnights`
  with a minimum HP for `CLEAR_HP`. The snapshots `versions/v01-v13.properties` list the six at 0.
- **Tests:** four in `StrategyParamsTest` (the hold and the flight on a two-tower position with the reach, the touch
  point, the knight's 250 and `OVERLAP_FIRST`; the kiting's bonus; the idle tower; the HP filter);
  `MainBotTest.withDefaultsCurrentPlaysAsV13` and the snapshot test hold. `./gradlew test`: 177 tests, 3 corpus tests
  skipped (no arena replays in the worktree), 29 s.
- **Development sweeps** (`sweep.sh`, seeds 1 + 397 k, 500 maps, both seats; 27 arms): `HOLD_OVERLAP` 120 / 180 / 300
  scores 0.5255 / 0.5350 / 0.5490 against v13 with the lower bounds above 0.50 (420 and 600: 0.5400, 0.5505);
  `KITE_OVERLAP` 30 to 150 loses 0.4745 to 0.3335; `IDLE_OVERLAP=1` 0.5155; `PUMP_LOW` 0.501 and 0.505; `CLEAR_HP` 8 / 11 /
  15: 0.5045 / 0.5000 / 0.4995; the bundle `HOLD_OVERLAP=300,IDLE_OVERLAP=1` 0.5545 (rival +2.1 pp, field +0.85 pp);
  `OVERLAP_FIRST` 1 / 2 / 3 over it 0.5495 (without the idle flag) / 0.5485 / 0.5575; `CLEAR_HP=8` over it 0.5730.
- **A second development set** (seeds 3 + 397 k, `sweep-b.txt`) for the four leading arms: the bundle 0.5505, the hold
  alone 0.5390, with `CLEAR_HP=8` 0.5420 and 0.5340: the direct gain repeats, the HP filter's does not. The candidate:
  `current?HOLD_OVERLAP=300,IDLE_OVERLAP=1`.
- **Profiles** (`profile.sh`: the study's `ArenaProbe local`, 200 maps, both seats; `profiles.txt`, `episodes.txt`): own
  towers covering the queen on contact turns 2.65 → 3.04 in the mirror, 2.15 → 2.47 against `rival`, 2.44 → 2.86 against
  `field`; under three or more 53 → 66 %, 35 → 48 %, 44 → 65 %; her HP to knights on turns 50-249: 5.4 → 4.6, 9.3 → 6.5,
  1.8 → 1.5; deaths per 400 games 11 → 9, 30 → 20, 3 → 2; towers, income, releases and the damage to the enemy queen
  unchanged; episodes begun on a move 0.6-1.0 → 2.4-3.5 a game at the same total cost in the mirror and against `rival`.
- **P2 screen** on screen-pv3 block 7 (1007000000 + 397 i, reserved in the ledger before the run; `screen.sh`):
  G1 S 0.5473 (CI 0.5347..0.5598), W/D/L 1882/614/1504, 1802 of 2000 maps changed; G2 boss 1.0000 against 1.0000; G4
  field +0.0161 (CI +0.0107..+0.0216); G5 rival +0.0275 (CI +0.0149..+0.0401); G3 skipped. G0: one slow turn of the
  candidate in the field series at 8 threads (51.7 ms; v13's own field series had two); `rerun.sh` at 2 threads: the
  same 4000 games (`same_games.py`: 0 differ), no slow turn (longest 42.5 ms). **The candidate passes and is the local
  champion by P2**; the flags stay off (`current` plays as v13) until the user decides the default and the freeze of v14.
- Files: `replays/bench/exp-2026-11-10-overlap/{dev,dev-b,screen}` and `screen.log`, copied to the main checkout
  (gitignored); the profiles' csv files (426 MB) are not kept, `profile.sh` rebuilds them.

Records: the experiment README, `docs/data/seed-ledger.json` (screen-pv3 block 7 used, next 8), BOTS (the flags table;
its stale "defaults play as v12" corrected to v13), STATUS (waiting on the user), SUMMARY, PLAN. Not committed.

## 2026-11-10 — Freeze v14: the queen stands where her towers overlap (HOLD_OVERLAP=300, IDLE_OVERLAP=1); the final evaluation and the artifact

The user's "Да, v14" on the screen's result, then "Да, допиши" for these records (the session stopped at its usage limit
after the checks).
- `Params.HOLD_OVERLAP` defaults to 300 and `IDLE_OVERLAP` to 1 (`OVERLAP_FIRST`, `KITE_OVERLAP`, `PUMP_LOW` and `CLEAR_HP`
  stay 0). `cr.bot.v14.GreedyBot`, `RoutePlanner` and `ApproachPlanner` are copies of `current` at the freeze (package,
  class names, the frozen header, `name()`; no `queenSteps()`); `versions/v14.properties` is v13's snapshot with the two
  values. `BotFactory`, `LocalGames` (v14 the default opponent, 17 bots), `visualizer/local.js`, `docs/visualizer.md` and
  `.ai/project.md` (v00-v14; AGENTS.md resynced) know v14.
- Tests: `MainBotTest.withDefaultsCurrentPlaysAsV14` (fixture seeds and PV3 screen block 7's first maps) and
  `withV13ParamsCurrentPlaysAsV13` (`HOLD_OVERLAP=0,IDLE_OVERLAP=0`; the V02-V12 constants carry the same two zeros);
  `BotFactoryTest`'s chain v13 → v14 and the live defaults = v14; `LocalGamesTest`'s bot count 17; the overlap tests of
  `StrategyParamsTest` pin v13's flags where they assert v13's commands. Full suite green: 178 tests, 3 corpus tests
  skipped (no arena replays in the worktree); the visualizer's node tests pass (18).
- Identity on the 500 development maps (`replays/bench/exp-2026-11-10-overlap/freeze/`): `current` against v14 repeats
  v14's mirror (0 maps changed); v14 against v13 repeats the screened arm's 1000 games (0 differ).
- `docs/bot-architecture.html` rewritten for v14: the header, the decision flow, the pseudocode with `overlapSpot`, the
  target choice, the versions table and paragraph, the files map, the gaps and the directions.

**Final evaluation** (`eval.sh`, PV3 evaluation block 3, seeds 2003000000 + 397 i; the ledger's next evaluation block is
4): G1 S 0.5533 (CI 0.5404..0.5661) against v13, W/D/L 1921/584/1495, 1800 of 2000 maps changed; G2 boss 1.0000 against
1.0000 on 499 maps (map 2003145302 dropped from both arms: the boss process timed out in v14's series); G4 field 0.9816
against 0.9665, +0.0151 (CI +0.0092..+0.0210); G5 rival 0.8414 against 0.8169, +0.0245 (CI +0.0122..+0.0368); G3 skipped.
G0: v14 had no error, timeout, slow turn or extra line in its 13,000 games (longest turn 37.2 ms at 8 threads). The screen
replicates (0.5473 → 0.5533, field +1.61 → +1.51 pp, rival +2.75 → +2.45 pp). S is below the 0.60 upload recommendation:
an upload is an exception.

**Artifact.** `./gradlew submit` with empty PARAMS: `e4c8eeec7fb4cfc010999efe18e1d630711f942bcb6b718031c872e5ccd27914`,
95,590 chars (limit 100,000), 13 files, build `62ad918b` (turn 0: `TRAIN 6 2 10 13 9 1 8 11`), config `337e3891`;
a second build and a clean export of the working tree through a temporary index (tree d2e1a1b0) rebuilt the same bytes; the kept copy
`artifacts/e4c8eeec/Player.java` in the main checkout. procCheck vs boss 100 maps @6000: 200/200 identical to current, 200
wins, 0 timeouts, no extra, late or stderr lines, max first turn 353.8 ms, later 7.9 ms. procCheck vs v01 100 maps @5000,
the first run: 199/200, seed 5079 seat 1 killed on turn 11 by the timeout with the artifact's own `SLOW turn 11 63709ms`;
the repeat: 200/200 identical to current, 200 wins, 0 timeouts, max first turn 217.6 ms, later 8.1 ms.

**The 63.7 s turn was the laptop's standby.** Windows' System log, Kernel-Power: 01:35:12 event 506, "entering Modern
Standby, Reason: Idle Timeout" (the user was away, the session ran in the background); 01:40:22 event 172, "Connectivity
state in standby: Disconnected"; 01:41:17 "Connected" and event 507, "exiting Modern Standby, Reason: Input Mouse". The
first v01 series ran 01:39:28-01:41:29 and `ProcessCheck` plays one game at a time: the turn that ended at the wake began
about 01:40:14, when the standby froze the processes. The boss series (01:41:29-01:43:57) and the repeat (ended 01:45:49)
ran with the machine awake. The same standby touches only the process series of the final evaluation: the in-process
series ended by 01:33:25; v14's boss series ran 01:33:25-01:35:43, and the boss's one timeout (the 367th map of 500)
falls about the standby's entry; v13's boss series ran 01:35:43-01:37:50 inside the standby's first minutes, with the
processes still running, and has no failure. The first note of the previous turn called the cause "not established";
the event log settles it. Lesson (memory `modern-standby-stalls`): request keep-awake before a background run, and read
the Kernel-Power events when a turn stalls.

**The upload's start.** The closing message of the previous turn gave the follow command without `--artifact`. The user
ran it in the main checkout at 02:09:17: `follow v14 --selected v13` warned that `build/submit/Player.java` (2026-11-07)
is older than the newest kept copy `artifacts/e4c8eeec/Player.java`, saved v13 upload 2 again (90 games, 55 wins, marker
`a19a87ca` in all 90) and asked for the paste of `build/submit/Player.java`, sha256 `3208b011…`, build `58d513ae`: v12's
file. Seen at 02:15 while these records were written (the main checkout's games manifest of 6868474 had a new fetch
time); the user was told in the session at 02:16 not to paste that file and to rerun with
`--artifact artifacts/e4c8eeec/Player.java`. No paste by 02:20.

Records: the experiment README (v14, Final evaluation, Artifact), BOTS (versions, flags, Artifacts), STATUS (v14 the local
champion; stale lines replaced: the arena entry, still v12 upload 2, Gold's own M and the early-rollback line), SUMMARY
(a stale phrase about Gold's noise margin too), PLAN, the seed ledger (evaluation block 3 used, next 4),
`docs/local-screen.md` (v14's row), the architecture page, `.ai/project.md` (the bot specs' range, v00-v14).

**The paste was v12's file (02:23).** The follow's log: 02:23:49 "new agent 6868868 on the leaderboard: gold, placement
8 %", 02:23:54 "the new agent plays build 58d513ae (game 919248394), the artifact's", then "registered agent 6868868 as
v14 upload 1 in gold: artifact 3208b011, build 58d513ae, config 7b8e0525" (created 02:23:11, submission 41679871; the
registry's source line reads "the same bytes as v12 upload 1"). For a new label the expected artifact is the default
file itself, so a paste of that file matches: `identify` knew the bytes as v12's and `follow` took them under the label
v14 all the same. The first version of these records, and the session's message to the user at 02:24, said that such a
paste stops the command with nothing written: wrong, that guard covers a paste that differs from the expected file. The
arena now plays v12's code in place of v13 upload 2 (v12's Gold placements: 19.64 and 21.07); at 02:26 the placement had
18 games, 14 won. The main checkout holds the tool's uncommitted writes (the registry entry, the manifests of 6868868,
`replays/arena/v14/gold/upload-01/`); none of it is in this branch. Until the label is fixed, `follow v14 --artifact
artifacts/e4c8eeec/Player.java` refuses (`same_configuration`: the label v14 holds config `7b8e0525`). Open, the user's
decisions: the relabel to v12's third Gold upload once the placement ends, a refusal in `follow` when a new label's
default file holds another label's bytes, then v14's upload.

**Commit.** The user's request ("Сделай коммит изменений рабочего дерева с осмысленным сообщением"): one commit on
`claude/bot-analysis-next-step-17e972` with the study of v13's Gold games, the overlap experiment, the v14 freeze and
these records; a clean export of its staged tree rebuilt the artifact's bytes (`e4c8eeec…`) before the commit. Not
merged, not pushed.

## 2026-11-10 — tools/arena.py follow finds a version's file by its play; another label's bytes are never taken

The user's question after the mistaken paste (the fix of 2026-11-09 was to spare `--artifact`; cannot the tool tell by
the versions v14 and v13 which artifact is whose?) and their "Да, сделай" on the proposal.

**Why the fix of 2026-11-09 did not cover it.** It handled a right paste against a wrong expectation. On 2026-11-10 the
tool's own choice was wrong: for a label never uploaded it took `build/submit/Player.java`; `identify` read its bytes as
"the same bytes as v12 upload 1", and nothing compared that label with v14 (`same_configuration` looks only at the
label's own uploads).

**`./gradlew playsAs -Pfile=<Player.java> -Pas=<version>`** (`cr.runner.PlaysAs`; `Referee.play` gained an overload
with the first turn's budget). The file is compiled from its bytes and plays as a process on both seats against the
in-process frozen version; each game is compared with the version's mirror game on that map, line for line, the build
marker in place of the empty turn-0 TRAIN. The maps (seeds 1 + 397 k) are the first three plus, for every other frozen
version of the checkout, a map on which that version in the file's place plays another game: searched among the first
150 when the three do not tell it apart, reported in `notToldFrom` when none does. Budgets of 20 s and 5 s a turn: a
game cut by a timeout is inconclusive, not different. The first different command ends the check. One JSON line; exit
0 only when every game is the same; `known: false` when the checkout has no such version (v + two digits that
`BotFactory` builds in-process).

On the kept copies of the main checkout (read only):

| file | as | verdict | time |
| --- | --- | --- | --- |
| `e4c8eeec` (v14's) | v14 | 6 of 6 games the same, told from 14 other versions | 6.3 s |
| `85897d90` (v13's) | v14 | different in the first game (seed 398 seat 0, line 182) | 4.6 s |
| `3208b011` (v12's) | v14 | different in the first game (line 72) | 4.8 s |
| `85897d90` | v13 | 6 of 6 | 6.2 s |
| `3208b011` | v12 | 6 of 6 | 6.2 s |
| `cf71d566` (v11's) | v11 | 8 of 8: a fourth map added | 7.4 s |
| `21665009` (v10's) | v10 | 8 of 8 | 7.6 s |
| `21665009` (v10's) | v11 | 7 the same, different on the added map (seed 2780 seat 1, line 425) | 8.0 s |
| `cf71d566` (v11's) | v10 | 7 the same, different on the added map | 7.6 s |
| `e4c8eeec` | v15 | `known: false` | 2.2 s |

The search for a telling map is what makes the answer hold for a targeted fix: v11 changed 148 of v10's 2000 mirror
maps, the first three maps play the same for both, and without the fourth a file of v10 passes as v11.

**`tools/arena.py`.** `find_artifact` for a label never uploaded: `build/submit/Player.java`, then the kept copies, the
newest first; bytes a label registered are passed over, the first file that plays as the version is named; a checkout
without the version refuses and asks for the merge. `check_named`: a file named with `--artifact` for such a label must
play as it too (unchecked, with a warning, where the checkout has no such version). `one_label`: bytes that another
label registered first are refused before the paste, for `--artifact` and in `register`. The adoption of a pasted kept
copy needs its play for a new label; the stop on another label's build names `follow <that label>`. `stale_default`
and its mtime warning are gone: the search replaces the guess.

**Checks.** `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`: 71 tests (nine new in
`test_arena_follow.py`: the incident, no file, no version, a named file of another label, a named file that plays
differently, a named file unchecked, the mislabelled registry, the adoption with and without the play; the
stale-default test rewritten). `./gradlew test`: 184 tests, 3 corpus tests skipped (`PlaysAsTest`, six). The night
replayed with the real files and Gradle (a temporary copy of the main checkout's `build/submit` and `artifacts/`, the
registries read only): with the branch's registry the search passes over `build/submit/Player.java` ("is v12's
artifact: not v14's file") and names `artifacts/e4c8eeec/Player.java` ("plays as v14 in 6 of 6 games, on maps that
tell v14 from each of the 14 other versions", 6.8 s); a version the checkout lacks is refused with the merge;
`--artifact build/submit/Player.java` is refused as v12's; with the main checkout's registry as it is, `follow v14` is
refused until the label of v14 upload 1 is corrected, and `follow v12` passes.

**The mistaken upload ended.** Agent 6868868 (v12's bytes under the label v14 in the main checkout's registry):
placement complete at 02:44:58, 20.88, rank 38 of 348 (global 152), 90 games, 57 won; cgAttribute SAME 90 of 90 against
`artifacts/3208b011/Player.java`: v12's code in every game. The "P1 verdict against v13" the tool printed for the
label v14 is about v12's code, not a verdict on v14. Open, on the user's word: the relabel to v12 upload 3 (v12's Gold
placements become 19.64, 21.07 and 20.88), the merge of the branch into master (the main checkout needs v14 and this
tool), then `follow v14 --selected v13`.

Records: `.ai/project.md` (the follow row and a row for `playsAs`; AGENTS.md resynced), `docs/arena-uploads.md` (the
tool's steps 1 and 4), STATUS, SUMMARY, PLAN. Committed on the branch at the user's "Да, подготовь" (`git log`).

## 2026-11-10 — v12 upload 3 in Gold: the paste by mistake gets its own label; 20.88, rank 38/348

The user's "Да, подготовь" after their question whether a third upload of v12 is needed. As a measurement it is not: no
verdict depends on it. As a record it is: agent 6868868 is the arena entry, `follow` looks the leaderboard's agent up in
the registry before a paste (an unregistered one is taken for the paste itself), and under the label v14 it blocks
v14's own upload (one artifact, one label).

- **The records come into the branch.** `docs/data/arena-layout-2026-11-10/relabel.py records --source <main checkout>`:
  the main checkout's registry is the branch's plus what the tool wrote (the entry of 6868868 and "replaced" on v13
  upload 2); the entry becomes v12 upload 3 with `formerLabel`, "replaced" names it, the two manifests of 6868868 point
  to `replays/arena/v12/gold/upload-03` (33 and 1 paths), and the last save of v13 upload 2 comes as the tool wrote it.
  The step was first run from a scratch copy; the committed script, run again on the restored files, gave the same
  bytes (the `formerLabel` text aside, which now names the record).
- **The record.** `relabel.py plan`: `record.json` with the 135 files of `replays/arena/v14/gold/upload-01` (46,034,153
  bytes; the 90 games each with the manifest's sha256), their sha256 and the moves; `relabel.py move` applies it in
  the checkout that holds the replays, after the merge.
- **The numbers** (`tools/arena_compare.py --candidate v13 --selected v12` on the relabelled registry): v12/upload-3
  20.88, rank 38/348, 90 games, 63.3 % won (seat 0: 34 of 48, seat 1: 23 of 42), opponents' median 19.49, performance
  20.59 ± 0.60; v12 in Gold 19.64, 21.07 and 20.88, mean 20.53, SD 0.78, performance 20.36 ± 0.35 over 270 games; v13
  against it +1.27 (−M −2.46) and +1.37 (−2 SE −1.09): not clearly worse, v13 stays selected; Gold's scale 2.64; Gold's
  own M 1.86 on 4 df (2.09 on 3), the verdicts keep 2.46.
- **One equal score**, 919249780 (31:31 at turn 250, player 0 was us): ranked a win by the game result, a draw in each
  of the 21 saved battle lists that hold it; the eighteenth such game (`docs/rules/inferred.md`, whose count said
  sixteen for seventeen).
- `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`: 71 tests.

Records: the registry, the three manifests, `docs/data/arena-layout-2026-11-10/`, BOTS (Uploads, Artifacts),
`docs/arena-uploads.md` (the upload's section, Replay storage), `docs/rules/inferred.md`, `docs/local-screen.md` (v12's
row), STATUS, SUMMARY, PLAN. Still to do in the main checkout: drop the tool's uncommitted copies of these files, merge
the branch, move the directory (`relabel.py move`).

## 2026-11-10 — The branch merged into master; the main checkout ready for v14's upload

The rest of the user's "Да, подготовь".
- **The tool's uncommitted copies left the main checkout.** Its registry, the last save of v13 upload 2 and the two
  manifests of 6868868 there were what the branch was made from (compared once more: the same bytes, the 34 path strings
  and the line endings aside); `git checkout --` for the two tracked files, the two untracked ones removed.
- **Merge.** `git merge --ff-only claude/bot-analysis-next-step-17e972` in the main checkout: master 639c33e → c65a3a4
  (the v14 freeze 931975a, the tool change 3a0a44e, v12 upload 3 c65a3a4). Not pushed.
- **The directory.** `relabel.py move --record docs/data/arena-layout-2026-11-10/record.json` from the main checkout:
  `replays/arena/v14/gold/upload-01` → `replays/arena/v12/gold/upload-03`, 135 files, the digest `b2f5b6d4…` the same
  before and after; `replays/arena/v14` is gone.
- **Checks in the main checkout.**
  - The 90 games stand at the manifest's `rawDirectory` with its sha256; the 30 saved lists and the placement's raw
    directory exist.
  - `tools/arena_compare.py --candidate v13 --selected v12` prints the branch's numbers.
  - `./gradlew cgAttribute -Preplays=replays/arena/v12/gold/upload-03/games -Pagent=6868868
    -Pbot=file:artifacts/3208b011/Player.java`: SAME 90 of 90, 19,005 turns, markers {58d513ae=90}.
  - `./gradlew test`: 184 tests, none skipped (the corpus tests run there), 1 m 54 s.
  - What `follow v14 --selected v13` does before the paste, run without the network (the registry's checks,
    `find_artifact`, `identify`, `one_label`, `same_configuration`): the live entry is v12 upload 3;
    `build/submit/Player.java` "is v12's artifact: not v14's file"; `artifacts/e4c8eeec/Player.java` "plays as v14 in 6
    of 6 games, on maps that tell v14 from each of the 14 other versions" (7.2 s); the line names it: "paste
    artifacts/e4c8eeec/Player.java in the IDE now (sha256 e4c8eeec..., build 62ad918b); not build/submit/Player.java,
    which holds other bytes (3208b011, v12's artifact)". The leaderboard and the wait for the agent were not run.

Open: v14's two uploads, the user's: `python -B -I tools/arena.py follow v14 --selected v13` from the main checkout,
then the paste of the file it names. Records: STATUS, SUMMARY, PLAN, BOTS (the commit of v14's artifact).

## 2026-11-10 — v14's two Gold uploads: 23.11 and 22.10; P1 verdict: v14 selected

The user's "запущена вторая сейчас": upload 1 had finished in the night and the second paste had just gone in. Both
pastes were the kept copy `artifacts/e4c8eeec/Player.java`, each with `python -B -I tools/arena.py follow v14 --selected
v13` running in the main checkout.
- **Upload 1, the first real run of the play check.**
  - 03:28:50 "build/submit/Player.java is v12's artifact: not v14's file"; 03:28:54 "artifacts/e4c8eeec/Player.java
    plays as v14 in 6 of 6 games, on maps that tell v14 from each of the 14 other versions: the file of v14".
  - v12 upload 3 saved (90 games, 57 wins); the paste line at 03:29:00.
  - Agent 6868933 (created 03:29:51, submission 41680089) seen at 03:30:06 at 0 %, build `62ad918b` in game 919260816,
    registered at 03:30:11. Snapshots at 0, 18, 32, 41, 54, 66, 80, 92, 94, 98 and 100 %.
- **Placement 1** complete at 03:54:19: local rank 9/348 (global 123), score 23.11, `eligibleForPromotion` false.
  - 90 games, 57 wins (seat 0: 26 of 39, seat 1: 31 of 51); 64 of 90 games reached turn 250.
  - The referee removed the opponent in 919260825 (Maurhess, a turn-0 timeout).
  - Two equal scores at turn 250 with the opponent as player 0, both ranked losses: 919263364 against 40R15T3, 38:38,
    and 919264164 against Aiwa, 55:55.
  - Opponents' median 21.18: 15 games against players rated 23 or more (3 won), 44 against 20-23 (28), 27 against 17-20
    (22), 4 below 17 (4).
  - `cgAttribute`: SAME 90/90, 19,231 turns; marker `62ad918b` in all 90.
  - After it: performance 22.59 ± 0.60 (Gold scale 2.57 on eight uploads), +1.31 over v13's mean, no early rollback
    (below 16.87): "upload the candidate again".
- **Upload 2.** 08:26:45 upload 1 saved (90 games, 57 wins); the paste line at 08:26:51; agent 6869279 (created
  08:27:18, submission 41680872) seen at 08:27:35 at 0 %, build `62ad918b` in game 919310701, registered at 08:27:41.
  Snapshots at 0, 21, 35, 46, 60, 68, 77, 90, 95, 98 and 100 %. The session waited for the log's "done" line with one
  background loop.
- **Placement 2** complete at 08:51:44: local rank 18/349 (global 132), score 22.10, `eligibleForPromotion` false.
  - 90 games, 63 wins by the game results (seat 0: 29 of 43, seat 1: 34 of 47), 62 in the battle lists; 63 of 90 games
    reached turn 250.
  - The referee removed the opponent in 919311051 (jfaixo, a turn-0 timeout).
  - One equal score: 919316915 against Poviliukas, 79:79 at turn 250 with us as player 0, ranked a win.
  - Opponents' median 19.79: 3 games against 23 or more (0 won), 41 against 20-23 (27), 18 against 17-20 (15), 28 below
    17 (21).
  - `cgAttribute`: SAME 90/90, 19,334 turns; marker `62ad918b` in all 90.
- **P1 against v13** (upload 2's `checks/arena-compare.json`; `python -B -I tools/arena_compare.py --candidate v14
  --selected v13` on the branch prints the same; Gold's scale refitted at 3.00 on nine uploads):
  - mean 22.61 (23.11, 22.10; SD 0.71) against 21.80, +0.81 against −M = −2.46;
  - performance 22.34 ± 0.51 against 21.84 ± 0.48, +0.50 ± 0.69 against −2 SE = −1.39;
  - neither rollback condition holds: **v14 is the selected version**; `e4c8eeec` is the rollback artifact for the next
    candidate, whose first placement rolls back early below 17.68. Gold's own M is 1.78 on 5 df; the verdicts keep
    Bronze's 2.46 (the user's decision of 2026-11-07).
- **Local against arena:** S 0.5533 → +0.81 points (v13: 0.5958 → +1.44; v12: 0.5716 → +3.28). What the rule did on the
  arena is not measured.
- **Equal scores:** the nineteenth to twenty-first games of `docs/rules/inferred.md`. Player 0 is ranked first in all
  twenty-one; the battle lists give a draw in every saved list that holds the game (15, 6 and 10 lists for the new
  three; 919249780 of v12 upload 3 is now in 23, with the two lists saved before v14's paste).
- Files: `replays/arena/v14/gold/upload-01` and `upload-02` (`games`, `snapshots`, `checks`) in the main checkout. The
  registry, the two placements, the two manifests and the re-fetched manifest of v12 upload 3 are copied into the
  worktree, byte for byte.

Records: BOTS (versions, Uploads, Artifacts), `docs/arena-uploads.md` (the v14 section), STATUS (the selected version,
the arena entry, the margins, the waiting list), SUMMARY, PLAN, `docs/local-screen.md`, `docs/rules/inferred.md`, the
architecture page (v14 selected; v12's Gold mean of three, 20.53, which the table had as 20.36 of two), the experiment
README (On the arena). Committed on the user's request ("Закоммить и измерь"; the commit of v14's uploads, `git log`);
until the merge the main checkout holds the tool's uncommitted copies of the six data files, the same bytes.

## 2026-11-10 — What the overlap rule did on the arena: v14's 180 Gold games beside v13's

The user's "Закоммить и измерь". The records of v14's uploads were committed first (63c2c7e); then the measurement the
records had left open. No bot code changed, no P2 block used. Study: `docs/data/study-2026-11-10-v14-cover/` (README,
`cover.py` → `cover.txt`, `footprint.py` → `footprint.txt`).
- **The probe** of the v13 study (`ArenaProbe.java`, unchanged) on v14's games:
  `java -cp ... ArenaProbe 6868933,6869279 replays/study/gold-v14-2026-11-10/probe <R>/arena/v14/gold/upload-0{1,2}/games`
  (180 games, 77,130 turn rows). The control, the same run on v13's games, gave the v13 study's three files byte for
  byte. In Git Bash the class path needed `MSYS_NO_PATHCONV=1`: without it the gson jar's `C:` was rewritten and the run
  failed with NoClassDefFoundError.
- **v13's answers on v14's positions:** `./gradlew -q cgAttribute -Preplays=<R>/arena/v14/gold/upload-01/games
  -Pagent=6868933 -Pbot=v13` and the same for upload 2: SAME 11 and 11, DIFF 79 and 79. v13 would have commanded
  otherwise in 158 of 180 games, on 5,917 of 38,565 turns (15 %); the first difference at turn 81 (median); 18.8
  different turns a game in the lost games, 39.9 in the won ones.
- **The cover** (our queen, turns from 50; v13 → v14):
  - contact turns with three or more own towers covering her 39 % → 54 % (+14.4 points, 95 % interval +6.5..+22.7,
    games resampled; the placements 36 % and 42 % → 57 % and 51 %);
  - contact turns under one or two towers 21.2 → 15.4 a game (−5.9, −10.5..−1.5);
  - the gate's state 53 % → 71 % under three or more, the first turn of an episode 49 % → 71 %, idle 58 % → 69 %.
- **The HP:** on contact turns 15.8 → 12.6 a game, −3.2 (−8.1..+1.3): the size the study had predicted (3.4), not
  established. A contact turn costs the same under a given cover (1.11 / 0.46 / 0.17 / 0.16 and 1.23 / 0.44 / 0.15 /
  0.11 HP under 1 / 2 / 3 / 4+).
- **By band:** from 17 up v14 scores more in every band (82 %, 65 %, 44 % against 69 %, 58 %, 40 %). Against 22 and up:
  57 % under three or more (27 %), 10.9 HP from turn 50 (17.5), deaths 6 of 41 (14 of 45), lost races 17 (13).
- **What the rule does not reach:** the 26 deaths (v13 34) have 2.8 own towers on the contact turns and 1.83 covering
  her, as v13's (3.3 and 1.86); towers at turn 100 3.94 (3.80), income at turn 100 2.75 against 4.75 (3.07 against
  5.00), knights trained from turn 50 20.8 against 36.6.
- **Open ground:** an episode begun on open ground costs 3.40 HP against 1.13 at a tower, at the same cover (3.02 and
  3.11), with fresher knights on its first turn (HP sum 22.3 against 13.0): 0.7 a game, 2.4 HP a game. Walks into a
  wave towards a new site did not come back (0.03 a game).
- **Upload 2's seven losses to opponents rated below 17:** three deaths, four lost races; the opponent out-earned us at
  turn 100 in six. v13 would have played two of the three deaths turn for turn. Against the rating model v14 won 25 of
  32 such games where 29.1 are expected (−2.6 SD); v12 upload 2 had 21 of 29 (−1.9 SD).
- Files: `replays/study/gold-v14-2026-11-10/` (`probe`, `probe-v13`, `as-v13-upload-0{1,2}.txt`; gitignored) in the
  worktree and copied to the main checkout; sha256 in the study's README.

Records: the study directory, `docs/arena-uploads.md` (the arena's view of the rule in v14's section), STATUS (v14 in
Gold, the waiting list), SUMMARY, PLAN, `docs/local-screen.md` (v14's row), the experiment README (On the arena), the
architecture page (the rule's paragraph). Committed with the two experiments that followed (the last entry of this
day).

## 2026-11-10 — The hold at the towers only: not adopted; the measurement's open-ground class was a mixture

The user's decision ("Да, проверь", to the question whether to test locally the rule's variant in which the queen waits
only at her own towers, without open ground). Experiment `docs/data/exp-2026-11-10-open-ground/`; its README has the
hypothesis and the bar, written before the series, and the tables.

- **The flag:** `Params.OVERLAP_TOUCH=N`, 0 by default. `HOLD_OVERLAP` takes a spot off the towers (where she stands, or
  a heading) only when it has more than N covering own towers above the best touch point within reach and the end of
  v13's walk: 0 is v14, 1 asks for two more, 9 never takes one. `MainBot.overlapSpot` now keeps the best touch point and
  the best spot off the towers apart and compares them at the end. The frozen snapshots v01-v14 list the parameter
  at 0.
- **Tests:** `StrategyParamsTest.overlapTouchKeepsTheHoldAtTheTowers` (new). `./gradlew test`: 185 tests, 3 skipped (the
  corpus tests, for want of the arena replays in the worktree), no failure; `MainBotTest.withDefaultsCurrentPlaysAsV14`
  among them.
- **Identity:** `./gradlew -q bench -Pbot1=current -Pbot2=v14 -Pmaps=500 -Pthreads=8 -PturnMs=50 -PseedBase=1
  -PseedStride=397 -Pout=<R>/identity-current-v14.json`, then `python -B -I tools/bench_pair.py direct
  <R>/identity-current-v14.json --mirror <R>/dev-1/ctrl-v14.json`: 0 of 500 maps changed (`<R>` is
  `replays/bench/exp-2026-11-10-open-ground`).
- **The sweep** (20:33-20:40, commit 63c2c7e with the uncommitted flag): `BASE=<1|3|5|7> bash
  docs/data/exp-2026-11-10-open-ground/sweep.sh OVERLAP_TOUCH=9 OVERLAP_TOUCH=1`, then `sweep_table.py` → `sweep.txt`.
  Four development sets, BASE + 397 k, k < 500, 2000 maps, both seats:
  - `OVERLAP_TOUCH=9`: S 0.4909 (0.4802..0.5016) against v14 (0.4935, 0.4830, 0.5030, 0.4840 by set), 1602 maps
    changed against v14's mirror; −0.0070 (−0.0178..+0.0038) against `rival`, −0.0040 (−0.0080..−0.0000) against `field`;
  - `OVERLAP_TOUCH=1`: S 0.4994 (0.4889..0.5098) (0.4990, 0.4995, 0.5030, 0.4960), 1557 maps changed; −0.0004 against
    `rival`, −0.0026 against `field`;
  - 1 minus 9 on the same maps: +0.0085 (+0.0022..+0.0148) against v14, +0.0066 (+0.0012..+0.0120) against `rival`,
    +0.0014 against `field`;
  - slow turns at 8 threads: 0-30 a series for the arms, 0-3 for v14's control series; 18 and 30 of them in two series
    written 15 seconds apart. Host noise; nothing depends on the clock in a development sweep.
- **The profiles** (20:40-20:46): `bash docs/data/exp-2026-11-10-open-ground/profile.sh OVERLAP_TOUCH=9 OVERLAP_TOUCH=1`
  (200 maps 1 + 397 k, both seats, against v14, `rival` and `field`), then `begun.py` → `begun.txt`, `paired.py` →
  `paired.txt`, and the overlap experiment's `profile_table.py <R>/profiles` → `profiles.txt`. For `OVERLAP_TOUCH=9`
  against v14 / `rival` / `field`, the arm minus v14 on the same maps:
  - episodes begun on open ground −0.49 / −0.48 / −0.57 a game, their HP −0.73 (−1.29..−0.19) / −0.60 (−1.32..+0.08) /
    −0.23 (−0.44..−0.05);
  - the HP of the episodes begun at or on a walk to an own tower +0.23 / +0.81 / +0.14, the HP to knights from turn 50
    −0.42 (−1.37..+0.54) / +0.30 (−0.99..+1.55) / −0.10 (−0.57..+0.39);
  - the share of contact turns under three or more own towers −2.8 (−5.5..−0.2) / −2.7 (−5.1..−0.5) / −4.6 (−7.5..−1.7)
    points; deaths per 400 games −2 / +3 / 0.
- **The class "begun on open ground" is a mixture.** By the turn before the episode (v14 in the mirror, a game / HP a
  game / HP each): a MOVE with a knight within 500, the hold's spot off the towers, 0.44 / 0.49 / 1.11; the upgrade of
  an own mine she touches 0.19 / 0.59 / 3.09; a new structure on the free site she touches 0.06 / 0.45 / 7.46; an
  episode begun at an own tower costs 0.44. The flag removes the first kind only.
- **The correction to the measurement** (`docs/data/study-2026-11-10-v14-cover/`): `cover.py` got `open_kind` and
  prints the class by the turn before; `cover.txt` gained seven lines in section 5 and is otherwise byte for byte the
  same (`diff` against the copy made before the rerun). On the arena v14's 125 open-ground episodes are 83 at the
  hold's spots off the towers (0.46 a game, 1.86 HP each, 0.86 HP a game, under 3.35 towers), 27 at a mine upgrade
  (3.74 HP each, 0.56 a game), 14 at a new structure (10.86 each, 0.84 a game) and 1 other; v13's 30 are 23 at a mine
  upgrade, 6 at a new structure and 1 other (0.71 HP a game). So "an episode begun on open ground costs three times one
  begun at a tower" was true of the class and not of the rule's spots, which cost 1.6 times one (1.86 against 1.13).
  The study's README, section 7, carries the correction; STATUS and SUMMARY are reworded.
- **Verdict:** not adopted. Neither arm meets the bar (a lower bound of S above 0.50; the HP to knights from turn 50
  falling): without the spots off the towers the cover falls and no HP is saved, and a spot that adds two towers is
  worth taking. No screen, screen-pv3 block 8 unused, `OVERLAP_TOUCH` stays in the code at 0.
- **What it left:** the touch rule in the gate's state. A mine upgrade or a build on a touched free site comes before
  the hold; the episodes begun there cost 1.0-1.2 HP a game in the mirror and against `rival` and 1.4 on the arena. A
  flag that puts the hold first is the user's decision (PLAN).
- **The artifact of `current`:** `./gradlew submit` gives 95,555 characters, build `0f66bcd4`, config `1fe785e2`, sha256
  `aef954a7d124ba6be2877651ea4dc1082fd43fb99518a501a38a619bf618a1f9`. It plays as v14 and is not a candidate. The
  worktree's `build/submit/Player.java` now holds this build; v14's bytes are the kept copy
  `artifacts/e4c8eeec/Player.java` in the main checkout.
- Files: the raw reports in `replays/bench/exp-2026-11-10-open-ground/` (gitignored) in the worktree, copied to the
  main checkout without the profiles' csv files (256 MB; `profile.sh` rebuilds them).

Records: the experiment directory, the study's README and `cover.py` / `cover.txt`, PLAN, STATUS (the champion's block,
v14 in Gold, the experiment's block, the waiting list), SUMMARY, BOTS (the flag's row; the `current` row said v13), the
overlap experiment's README (On the arena), the architecture page (the two lists of the flags that are off), `Params`'
comment. Committed with the next entry's experiment.

## 2026-11-10 — The hold before the touch rule's upgrades and builds: not adopted

The user's decision ("Да, проверь", to the question whether to test locally leaving for the towers before the mine
upgrade while a knight is within 500). Experiment `docs/data/exp-2026-11-10-gate-touch/`; its README has the
hypothesis and the bar, written before the series, and the tables.

- **The flag:** `Params.CLEAR_TOUCH=B`, 0 by default, a sum of 1 (the upgrade of an own mine she touches), 2 (a new mine
  or barracks on a free site she touches) and 4 (a new tower there). In `MainBot.play` the touch rule's build is set
  aside in the gate's state (`gateOpen`: LADDER_CLEAR's condition) and the hold decides as if she touched nothing; the
  build stands when the hold leaves her standing where she is or finds no own tower. The top-up of a touched tower is
  not changed. The frozen snapshots v01-v14 list the parameter at 0.
- **Tests:** `StrategyParamsTest.clearTouchPutsTheHoldBeforeUpgradesAndBuilds` (new). `./gradlew test`: 186 tests, 3
  skipped (the corpus tests), no failure.
- **Identity:** `current` against v14 on 500 maps (1 + 397 k) repeats v14's mirror game for game (`bench_pair.py
  direct <R>/identity-current-v14.json --mirror <R>/dev-1/ctrl-v14.json`: 0 maps changed, no failure; `<R>` is
  `replays/bench/exp-2026-11-10-gate-touch`). A first run right after 85 MB of profiles were copied had 5 and 8 slow
  turns (longest 173 ms) with the same games; the repeat is clean (longest 34.5 ms).
- **The controls had to be run again:** the open-ground experiment's control reports name one parameter fewer in v14's
  effective configuration, and `bench_pair.py` refuses such a pair ("the control plays differently"). The games are the
  same.
- **The sweep** (21:26-21:41, commit 63c2c7e with the uncommitted flags): `OUT=<R>/dev-<base> BASE=<1|3|5|7> bash
  docs/data/exp-2026-11-10-open-ground/sweep.sh CLEAR_TOUCH=1 CLEAR_TOUCH=2 CLEAR_TOUCH=4 CLEAR_TOUCH=3 CLEAR_TOUCH=7`,
  then `python -B -I docs/data/exp-2026-11-10-open-ground/sweep_table.py <R>` → `sweep.txt`. 2000 maps pooled, S
  against v14, deltas against `rival` and `field`:
  - 1: 0.5034 (0.4977..0.5090), +0.0045 (−0.0019..+0.0109), +0.0005; 511 maps changed against the mirror;
  - 2: 0.5000 (0.4934..0.5066), −0.0009, −0.0010;
  - 4: 0.4904 (0.4824..0.4983), −0.0164 (−0.0244..−0.0084), −0.0035 (−0.0061..−0.0009);
  - 3: 0.5066 (0.4991..0.5142), +0.0009, −0.0009; 3 minus 2 on the same maps +0.0066 (+0.0016..+0.0116) against v14;
  - 7: 0.4960 (0.4862..0.5058), −0.0158 (−0.0261..−0.0054), −0.0054 (−0.0093..−0.0015).
- **The profiles** (21:42-21:50): `OUT=<R>/profiles bash docs/data/exp-2026-11-10-open-ground/profile.sh CLEAR_TOUCH=1
  CLEAR_TOUCH=3` and `CLEAR_TOUCH=4` (v14's three profiles copied from the open-ground experiment), then `touch.py` →
  `touch.txt`. For 1 against v14 / `rival` / `field`, the arm minus v14 on the same maps:
  - episodes begun at a mine upgrade 0.19 → 0.01, 0.26 → 0.00, 0.25 → 0.00 a game; their HP −0.55 (−0.82..−0.30) /
    −0.49 (−0.84..−0.22) / −0.19 (−0.29..−0.11); the HP to knights from turn 50 −0.66 (−1.39..−0.12) / −0.39
    (−1.15..+0.33) / −0.14 (−0.40..+0.11);
  - mine upgrades −0.53 / −0.76 / −0.84 a game, the income at turn 150 −0.08 / −0.13 / −0.25, the enemy queen's HP to
    our knights from turn 50 −0.35 (−0.84..+0.03) / −0.75 (−1.48..−0.08) / −0.82 (−1.52..−0.18).
  For 4: own towers at turn 150 −0.15 / −0.09 / −0.20, every interval below zero.
- **Verdict:** not adopted. No arm meets the bar (a lower bound of S above 0.50 on the pooled maps). Leaving the mine
  saves the queen's HP as predicted and loses the upgrades; a new tower on the touched site is worth building under
  an approaching wave. No screen, screen-pv3 block 8 unused, `CLEAR_TOUCH` stays in the code at 0.
- **The artifact of `current`:** `./gradlew submit` gives 96,486 characters of the 100,000, build `4a7b89cd`, config
  `1c638437`, sha256 `2f983ba2e5dd9246dd152b14610b5a2ee72beb5a04a6c1c0d6c528bca4c56a68`; `CLEAR_TOUCH` takes 931 of
  them. It plays as v14 and is not a candidate.
- Files: the raw reports in `replays/bench/exp-2026-11-10-gate-touch/` (gitignored) in the worktree, copied to the main
  checkout without the profiles' csv files (`profile.sh` rebuilds them).

Records: the experiment directory, PLAN, STATUS (the champion's block, the experiment's block, the waiting list),
SUMMARY, BOTS (the flag's row), the open-ground experiment's README and the measurement's README (pointers), the
architecture page (the two lists of the flags that are off), `Params`' comment.

Committed on the user's request ("Сделай коммит изменений рабочего дерева с осмысленным сообщением."), in one commit with the
measurement of v14's Gold games and the open-ground experiment (`git log`). The branch is not merged into master and
nothing is pushed; the main checkout still holds the tool's uncommitted copies of the six data files of v14's uploads.

## 2026-11-10 — The towers' sites chosen for overlap: SITE_NEAR=50 passes P2

The task of the session that keeps the plan (2026-11-10, after the merge of 3d4d4d3): test locally, over v14, the
first direction the overlap experiment left untried. Worktree `happy-northcutt-76f8b5`, branch
`claude/happy-northcutt-76f8b5`. Experiment `docs/data/exp-2026-11-10-tower-sites/`; its README has the hypothesis and
the bar, written before the series, and the tables.

- **Before the flags were designed:** v14's own profiles (`OUT=<R>/profiles bash
  docs/data/exp-2026-11-10-open-ground/profile.sh`, 22:37-22:38; `<R>` is `replays/bench/exp-2026-11-10-tower-sites`)
  read by the new `sites.py`. The midpoint rule already clusters the towers: the second stands within 400 of the first
  in 84 / 81 / 89 % of the games against v14 / `rival` / `field`, the third has 1.15 / 1.13 / 1.11 own towers within
  400 when it is built, and a spot under three or more own towers lies within 300 of the queen on 83-94 % of the turns
  from 50. The README's alternative was written from this.
- **The flags:** `Params.SITE_COVER=W` and `SITE_NEAR=P`, 0 by default. `MainBot.nextSite` takes one more argument,
  the site of a tower being built (`ApproachPlanner.nextTarget` passes it), and in the tower phase, once an own tower
  stands or is planned, takes the free site with the smallest distance to the ladder's point less W for each own
  tower covering the site's centre (up to two; the planned tower with its range at `TOWER_HP`) plus P % of the
  distance to the second-nearest own tower (the nearest while one stands). The frozen snapshots v01-v14 list both
  parameters at 0.
- **Tests:** `StrategyParamsTest.siteCoverAndSiteNearChooseTheTowersSites` (new). `./gradlew test`: 187 tests, 3
  skipped (the corpus tests), no failure, before the screen and again after the last comment change.
- **Identity:** `current` against v14 on 500 maps (1 + 397 k) repeats v14's mirror game for game (`bench_pair.py
  direct <R>/identity-current-v14.json --mirror <R>/dev-1/ctrl-v14.json`: 0 maps changed, no failure; 22:46-22:48,
  with v14's control series of the four sets).
- **The sweeps** (commit 3d4d4d3 with the uncommitted flags): `bash docs/data/exp-2026-11-10-tower-sites/sweep.sh
  SITE_COVER=100 SITE_COVER=200 SITE_COVER=400 SITE_COVER=1000 SITE_NEAR=50 SITE_NEAR=100 SITE_NEAR=200` (22:48-23:02),
  then `... sweep.sh SITE_COVER=100,SITE_NEAR=50 SITE_COVER=50 SITE_NEAR=25` (23:03-23:09: the two best together, as
  the README planned, and half the weight of each family, added because the best mirror scores stood at the grid's
  lower edge), then `python -B -I docs/data/exp-2026-11-10-open-ground/sweep_table.py <R>` → `sweep.txt`. 2000 maps
  pooled, S against v14, deltas against `rival` and `field`:
  - SITE_COVER 50 / 100 / 200 / 400 / 1000: 0.5371 / 0.5484 / 0.5433 / 0.5410 / 0.5460; +0.0149 / +0.0344 / +0.0369 /
    +0.0418 / +0.0441; +0.0010 / +0.0024 / +0.0022 / +0.0025 / +0.0037;
  - SITE_NEAR 25 / 50 / 100 / 200: 0.5427 / **0.5561 (0.5426..0.5697)** / 0.5441 / 0.5387; +0.0205 / +0.0345 / +0.0466 /
    +0.0560; +0.0003 / +0.0011 / +0.0010 / +0.0015;
  - SITE_COVER=100,SITE_NEAR=50: 0.5504 (0.5363..0.5645), +0.0488, +0.0008;
  - every lower bound against v14 is above 0.52; 1200-1888 of the 2000 maps change against the mirror.
- **The profiles** (23:09-23:28, all ten arms; `OUT=<R>/profiles bash docs/data/exp-2026-11-10-open-ground/profile.sh
  <arms>`, then `sites.py` → `sites.txt`; the script takes several minutes to read the 33 profiles). For
  SITE_NEAR=50 against v14 / `rival` / `field`, the arm minus v14 on the same maps:
  - the share of the contact turns from turn 50 under three or more own towers +13.2 (+9.1..+17.3) / +7.8
    (+3.5..+12.1) / +12.1 (+7.7..+16.3) points; the HP to knights from turn 50 −2.33 (−3.37..−1.29) / −1.65
    (−3.22..−0.13) / −0.69 (−1.31..−0.20); queen deaths per 400 games 10 → 5, 20 → 9, 2 → 0;
  - own towers at turn 100 +0.10 / +0.18 / +0.19 and at 150 +0.14 / +0.16 / +0.19 (every interval above zero), the
    second barracks 4.8 / 4.3 / 3.9 turns earlier and in more games, the income at turn 150 +0.05 / +0.14 / +0.10 (not
    established), the HP before turn 50 unchanged.
  The bar is met by SITE_NEAR=50, the arm with the highest pooled S against v14.
- **The screen** (23:36-23:44; block 8 reserved in the ledger at 23:37 before the run): `C="current?SITE_NEAR=50" bash
  docs/data/exp-2026-11-10-tower-sites/screen.sh`, PV3 screen block 8 (1008000000 + 397 i), control v14:
  - G1: S 0.5425 (0.5292..0.5558), W/D/L 1828/684/1488, 1731 of 2000 maps changed;
  - G2: boss 0.9985 against 0.9985, delta 0.0000 on 500 maps (3 threads, 200 ms; no boss timeout);
  - G4: field +0.0081 (+0.0040..+0.0122); G5: rival +0.0324 (+0.0195..+0.0453);
  - G0: no error, timeout, slow turn or extra line of the candidate in 13,000 games (longest turn 28.2 ms); G3 skipped.
- **Verdict:** the bar is met and the screen passed: `current?SITE_NEAR=50` is the local champion by P2. The default
  and a freeze await the user's decision; both flags stay 0 and `current` plays as v14. `SITE_COVER` meets the
  development bar too and was not screened.
- **The artifact of `current`:** `./gradlew submit` gives 97,863 characters of the 100,000, build `ea82a82e`, config
  `f0b039e0`, sha256 `d5a5b911f865dca8d1e340c806ebc99031deabe9da521aeab767ff8e4983b09b`; the two flags take 1,377 of
  them. It plays as v14 and is not a candidate. With `-Pparams=SITE_NEAR=50`: 97,875 characters, build `da542ebb`,
  config `7b16e76c` (not checked by `procCheck`, not a release artifact).
- Files: `refs/referee-csj/config/level4/Boss.java` copied into the worktree from the main checkout (sha256
  `a1a3f043…`, gitignored). The raw reports in `<R>` (gitignored) in the worktree, copied to the main checkout
  without the profiles' csv files (140 reports and the logs, 53 MB; `profile.sh` rebuilds the 935 MB of profiles).

Records: the experiment directory, the seed ledger (screen-pv3 block 8; the next is 9), PLAN, STATUS (the candidate's
block, the experiment's block, the waiting list), SUMMARY, BOTS (the flags' row), the overlap experiment's README and
the measurement's README (pointers), the architecture page (the lists of the flags that are off, the directions),
`Params`' comment.

Nothing is committed: the working tree of the branch holds the flags, the test, the snapshots and the records.

## 2026-11-11 — Freeze v15: the towers stand beside the towers (SITE_NEAR=50); the final evaluation and the artifact

The user's decision ("Да, v15", 2026-11-10 23:57, to the question whether to make `SITE_NEAR=50` the default and
freeze it as v15). The freeze follows v14's (commit 931975a) step for step; the experiment's README has the sections
v15, Final evaluation and Artifact.

- **The default and the copy:** `Params.SITE_NEAR = 50`. `cr.bot.v15.GreedyBot`, `RoutePlanner` and `ApproachPlanner`
  are copies of `current` (package, class name, the frozen header, `name()`; `queenSteps()` left out), written by a
  script that asserts every replacement; their diff against `current` is the diff v14's copies had.
  `versions/v15.properties` is v14's snapshot with `SITE_NEAR=50`. `BotFactory` (create, describe), `LocalGames` (the
  choice, the default opponent, the snapshot list), `visualizer/local.js` (the fallback opponent), `docs/visualizer.md`
  and `.ai/project.md` (the three version ranges) know v15; `python -B -I .ai/sync.py sync . --source <cg-agent-kit>`
  regenerated `AGENTS.md` and the lock, `check` passes (kit f4a5bd6, unchanged).
- **Tests:** `MainBotTest.withDefaultsCurrentPlaysAsV15` (new: fixture seeds and screen block 8's first maps),
  `withV14ParamsCurrentPlaysAsV14` (renamed, `SITE_NEAR=0`), `SITE_NEAR=0` appended to the ten older parameter strings;
  the chain v14 → v15, the snapshot list and `describe` in `BotFactoryTest`; `LocalGamesTest` (18 bots, v15 the default
  opponent). With the new default one older test failed, `StrategyParamsTest.waveAnchorKeepsTheTowerTargetsBack` (the
  anchor at 100 % expects the site on the back edge; with `SITE_NEAR=50` the site beside the tower wins): its base
  string now pins v14's ladder, as v14's freeze pinned v13's flags in the overlap tests. The tower-sites test pins
  `SITE_NEAR=0` where it asserts v14's choice and asserts the default on a position where v15 differs. `./gradlew
  test`: 188 tests, 3 skipped (the corpus tests), no failure; the visualizer's node tests 18 of 18; the tools' tests
  71, OK.
- **In the browser:** `preview_start` with the committed `visualizer` configuration fails in this session (`cmd /c
  gradlew.bat serve`: "'gradlew.bat' is not recognized"; the current directory is not searched). A temporary
  configuration with the absolute path of the worktree's `gradlew.bat` started the server (the file was restored with
  `git checkout` afterwards). `?view=local`: 18 bots in the three lists, v15 with its description, side 2 defaults to
  v15, `/api/local/bots` says the same, no console error. The server was stopped before the series.
- **Identity** (`eval.sh identity`, 00:05-00:06): `current` against v15 on 500 maps (1 + 397 k) repeats v15's mirror
  game for game (0 maps changed, no failure), and v15 against v14 repeats the 1000 games of the screened arm
  (`dev-1/SITE_NEAR-50-v14.json`; `same_games.py`: 0 differ).
- **The final evaluation** (`eval.sh eval`, 00:06-00:15; evaluation-pv3 block 4, 2004000000 + 397 i, reserved in the
  ledger before the run), v15 against the selected version v14:
  - G1: S 0.5510 (0.5377..0.5643), W/D/L 1872/664/1464, 1723 of 2000 maps changed;
  - G2: boss 1.0000 against 1.0000 on 500 maps; G4: field +0.0039 (−0.0004..+0.0081); G5: rival +0.0251
    (+0.0119..+0.0383); G3 skipped;
  - G0 failed in the first run: 2 slow turns of v15 in the direct series (173.8 ms the longest; v14 9 as the
    opponent) and 9 in its field series (222.1 ms); v14 had 13 in its own rival series and 1 in the mirror. The series
    of 00:06-00:09 ran while this session read files of the repository (two Python commands over the architecture
    page), against the practice of running nothing beside a series. `rerun.sh` (00:16-00:18) repeated the two series
    at 2 threads with nothing beside them: the same 4000 games each (0 differ), no slow turn (19.7 and 16.5 ms the
    longest), G1 and G4 pass with the same numbers (`eval-g1-rerun.json`, `eval-g4-rerun.json`).
  S is below the 0.60 upload recommendation.
- **The artifact** (00:18-00:23): `./gradlew submit` → 97,864 characters, build `72a6959d` (turn 0: `TRAIN 7 2 10 6 9 5
  9 13`), config `ce9faaa7`, sha256 `7a5b28c45a5cf13074219cd33ea55858251f5d2925588a7ec5375a1044fc7a8b`; a second build
  and a clean export of the working tree through a temporary index (`git read-tree HEAD`, `git add -A`, `git
  write-tree`, `git archive`) rebuilt the same bytes. `procCheck -Popp=v01 -Pgames=100 -PseedBase=5000`: 200/200
  identical to `current`, 200 wins, no timeout, max first turn 241.9 ms, later 8.6 ms; `-Popp=boss -Pgames=100
  -PseedBase=6000`: 200/200, 200 wins, no timeout, 203.7 ms and 5.3 ms. `playsAs -Pas=v15`: 6 of 6 games the same,
  told from each of the 15 other versions. The kept copy: `artifacts/7a5b28c4/Player.java` in the main checkout.
- **The architecture page** is v15's: the overview and the facts (1210 lines in the three files, 904 without comments
  and blanks; 54 strategy parameters, 23 acting), the ladder node of the decision flow, a new item of "what is easy
  to miss", the pseudocode of the target, the v15 item of the target choice, the versions table and the two flags
  lists, the files map, the directions. Its markup still balances (`html.parser`), and the page was opened in the
  browser after the edits.
- Files: the raw reports of the freeze, of the final evaluation with its repeats and the logs in
  `replays/bench/exp-2026-11-10-tower-sites/` (gitignored), copied to the main checkout.

Records: the experiment's README (the decision, v15, Final evaluation, Artifact), the seed ledger (evaluation-pv3 block
4; the next is 5), BOTS (v15's row, the artifact's row, the flags' row, v14's row), STATUS (the champion's block, the
experiment's block, the waiting list), SUMMARY, PLAN, `docs/local-screen.md` (v15's row), the architecture page,
`docs/visualizer.md`, `.ai/project.md` with `AGENTS.md` and the lock, `Params`' comment.

Committed on the user's request ("Сделай коммит изменений рабочего дерева с осмысленным сообщением."), in one commit
with the tower-sites experiment of the entry above (`git log`); before the commit a clean export of the staged tree
rebuilt the artifact's bytes. The branch `claude/happy-northcutt-76f8b5` is not merged into master, and nothing is
pushed or uploaded: `tools/arena.py follow v15 --selected v14` needs v15 in the main checkout, so the upload waits for
the merge, on the user's request.

## 2026-11-11 — The v15 freeze merged into master; the main checkout ready for v15's upload

The user's "Да, влей" (to the question whether to merge the branch into master so that v15 can be uploaded).

- **Before:** the main checkout on master at 3d4d4d3, clean, no stash entry; the branch one commit ahead (03a16bc, the
  v15 freeze with the tower-sites experiment) and master with nothing the branch lacks.
- **Merge.** `git merge --ff-only claude/happy-northcutt-76f8b5` in the main checkout (run as `git -C <main checkout>`
  from the worktree): master 3d4d4d3 → 03a16bc, tree 7e85898a, the tree whose clean export rebuilt the artifact before
  the commit. Not pushed (master is 21 commits ahead of origin).
- **Checks in the main checkout** (00:44-00:48):
  - `./gradlew test`: 188 tests, none skipped (the corpus tests run there), no failure, 2 m 41 s.
  - What `follow v15 --selected v14` does before the paste, run without the network (the registry's checks,
    `live_entry`, `find_artifact`, `identify`, `one_label`, `same_configuration`, `other_bytes`; the log never attached
    to an upload, so nothing is written): 35 uploads in the registry, the live entry is v14 upload 2 (agent 6869279,
    22.10); `build/submit/Player.java` "is v12's artifact: not v15's file"; `artifacts/7a5b28c4/Player.java` "plays
    as v15 in 6 of 6 games, on maps that tell v15 from each of the 15 other versions" (8 s); the line names it:
    "paste artifacts/7a5b28c4/Player.java in the IDE now (sha256 7a5b28c4..., build 72a6959d); not
    build/submit/Player.java, which holds other bytes (3208b011, v12's artifact)". The leaderboard and the wait for
    the agent were not run.
  - `./gradlew submit` there: 97,864 characters, build `72a6959d`, config `ce9faaa7`, sha256 `7a5b28c4…`, byte for byte
    the kept copy: master rebuilds the artifact. The main checkout's `build/submit/Player.java`, v12's stale build
    until then, now holds v15's artifact, and the same steps name it: "paste build/submit/Player.java in the IDE now
    (sha256 7a5b28c4..., build 72a6959d)".
  - `git status` there is clean after the checks (build outputs and the kept copy are gitignored).

Open: v15's two uploads, the user's: `python -B -I tools/arena.py follow v15 --selected v14` from the main checkout,
then the paste of the file it names. Records: STATUS, SUMMARY, PLAN, BOTS (the commit of v15's artifact), the
experiment's README. Committed on the user's request ("Да, доведи") in a records commit of its own, and master
fast-forwarded to it (`git log`); not pushed.

## 2026-11-11 — v15's two Gold uploads: 21.87 and 21.05; P1 verdict: v15 selected, the local gain not shown

The user's "завершилось 2 загрузки": both placements were over. Both pastes were the main checkout's
`build/submit/Player.java`, byte for byte the kept copy `artifacts/7a5b28c4/Player.java`, each with `python -B -I
tools/arena.py follow v15 --selected v14` running in the main checkout.
- **Upload 1.**
  - 00:50:37 "build/submit/Player.java plays as v15 in 6 of 6 games, on maps that tell v15 from each of the 15 other
    versions: the file of v15" (the file had been rebuilt from master after the merge).
  - v14 upload 2 saved (90 games, 63 wins); the paste line at 00:50:43.
  - Agent 6871160 (created 00:54:38, submission 41686724) seen at 00:55:06 at 1 %, build `72a6959d` in game 919617513,
    registered at 00:55:11. Snapshots at 1, 17, 28, 41, 52, 64, 76, 90, 94 and 100 %.
- **Placement 1** complete at 01:18:18: local rank 19/351 (global 133), score 21.87, `eligibleForPromotion` false.
  - 90 games, 58 wins by the game results (seat 0: 36 of 46, seat 1: 22 of 44), 57 in the battle lists; 58 of 90 games
    reached turn 250. 32 losses: 15 deaths and 17 lost races.
  - No game with a removed player.
  - One equal score: 919623558 against Sibwara, 17:17 at turn 250 with us as player 0, ranked a win.
  - Opponents' median 19.98: 1 game against a player rated 23 or more (lost), 43 against 20-23 (24 won), 35 against
    17-20 (25), 11 below 17 (9).
  - `cgAttribute`: SAME 90/90, 19,981 turns; marker `72a6959d` in all 90.
  - After it: performance 21.67 ± 0.70 (Gold scale 3.03 on ten uploads), −0.74 against v14's mean, no early rollback
    (below 17.68): "upload the candidate again".
- **Upload 2.** The paste at 01:18:46, half a minute after placement 1 completed and before its run printed its report
  (01:19:02). The command, started again, found agent 6871202 (created 01:18:46, submission 41686821) on the
  leaderboard at 01:19:23 at 11 %, saved what was left of upload 1, read build `72a6959d` in game 919630363 and
  registered the agent at 01:19:30. Snapshots at 11, 27, 42, 55, 67, 78, 95 and 100 %.
- **Placement 2** complete at 01:38:33: local rank 34/351 (global 148), score 21.05, `eligibleForPromotion` false.
  - 90 games, 63 wins by the game results (seat 0: 30 of 45, seat 1: 33 of 45), 62 in the battle lists; 63 of 90 games
    reached turn 250. 27 losses: 10 deaths and 17 lost races.
  - The referee removed the opponent in 919630854 (jfaixo, a turn-0 timeout).
  - One equal score: 919633674 against ruu, 55:55 at turn 250 with us as player 0, ranked a win.
  - Opponents' median 17.74: 1 game against 23 or more (lost), 20 against 20-23 (13 won), 32 against 17-20 (22), 36
    below 17 (27). The nine losses below 17: FLPMLN three times, NF_Elvis, BUG, tashman01, Bob, Dominik123 and
    Counterbalance (ratings 15.25-16.09); six deaths and three lost races.
  - `cgAttribute`: SAME 90/90, 19,687 turns; marker `72a6959d` in all 90.
- **P1 against v14** (upload 2's `checks/arena-compare.json`; `python -B -I tools/arena_compare.py --candidate v15
  --selected v14` on the branch prints the same; Gold's scale refitted at 3.25 on eleven uploads):
  - mean 21.46 (21.87, 21.05; SD 0.58) against 22.61, −1.14 against −M = −2.46;
  - performance 21.31 ± 0.54 against 22.48 ± 0.54, −1.17 ± 0.76 against −2 SE = −1.54;
  - neither rollback condition holds: by P1 **v15 is the selected version**; `7a5b28c4` is the rollback artifact for
    the next candidate, whose first placement rolls back early below 16.53. Gold's own M is 1.69 on 6 df; the verdicts
    keep Bronze's 2.46 (the user's decision of 2026-11-07), and Gold's own would not roll back either.
- **The arena does not show the local gain.** Both differences are negative, about 1.5 SE of the rating difference.
  - v15 won 121 of its 180 games, v14 120; deaths and lost races 25 and 34 against 26 and 34.
  - The field was weaker: 12 games against players rated 22 or more (v14: 41), 48 below 17 (32).
  - By the opponents' rating (v14 → v15, share of wins): below 17 78 % → 77 % (32 and 48 games), 17-20 82 % → 70 % (45
    and 67), 20-22 65 % → 60 % (62 and 53), 22 and up 44 % → 42 % (41 and 12). Every band a little lower; the largest
    gap, at 17-20, is about 1.5 SE.
  - The 53 players both versions met: v14 won 66 of 95 games against them, v15 57 of 89; stratified by player, v15
    less v14 is −9.4 pp over 64 weighted games. `arena_compare.py`'s four pairs of uploads (v14 less v15): +2.2 ±
    12.6, +6.0 ± 19.3, +16.9 ± 13.5 and +23.6 ± 15.5 pp, not independent samples.
  - These are views of the same 360 games, none of them conclusive. What the rule did on the arena (the towers'
    links, the cover on contact turns, the HP) is not measured.
- **Local against arena:** S 0.5510 → −1.14 points (v14: 0.5533 → +0.81; v13: 0.5958 → +1.44; v12: 0.5716 → +3.28). The
  largest shortfall of a candidate so far (v07 −0.71, v10 −0.20), inside the margin like those. PV5 stands: P1 did not
  roll the candidate back.
- **Equal scores:** the twenty-second and twenty-third games of `docs/rules/inferred.md`. Player 0 is ranked first in
  all twenty-three; the battle lists give a draw in every saved list that holds the game (22 and 9 lists for the new
  two).
- Files: `replays/arena/v15/gold/upload-01` and `upload-02` (`games`, `snapshots`, `checks`) in the main checkout. The
  registry, the two placements, the two manifests and the re-fetched manifest of v14 upload 2 are copied into the
  worktree, byte for byte. The band and shared-opponent counts above come from the manifests (`ratingAtFetch`, `ranks`,
  `scores`), computed by a throwaway script of this session; `arena_compare.py` prints the rest.

Records: BOTS (versions, Uploads, Artifacts), `docs/arena-uploads.md` (the v15 section), STATUS (the selected version,
the arena entry, the margins, the waiting list), SUMMARY, PLAN, `docs/local-screen.md`, `docs/rules/inferred.md`, the
architecture page (v15 selected), the experiment README (On the arena). Not committed: the main checkout holds the
tool's uncommitted copies of the same six data files.

## 2026-11-11 — What v15's rule did on the arena: the sites as locally, the cover on contact turns and the HP unmoved

The user's "Да, измерь" (to "Измерить, что правило v15 сделало на арене?"). No bot code changed, no P2 block used.
Everything is in `docs/data/study-2026-11-11-v15-sites/` (README, `probe.sh`, `footprint.py`, `measure.py`,
`decompose.py` and their outputs).
- **Runs** (worktree at a55fa1e with the upload records uncommitted; nothing else running):
  - 01:58 `bash docs/data/study-2026-11-11-v15-sites/probe.sh`: the v13 study's `ArenaProbe`, unchanged, on v15's
    two placements (agents 6871160, 6871202 → `replays/study/gold-v15-2026-11-11/probe`) and on v14's two as the
    control (`probe-v14`: byte for byte the v14 study's three files), then `./gradlew -q cgAttribute ... -Pbot=v14` on
    each of v15's uploads (`as-v14-upload-0{1,2}.txt`; exit code 1 as expected). sha256 of the outputs in the README.
  - `python -B -I docs/data/study-2026-11-11-v15-sites/footprint.py <as-v14-upload-01.txt> <as-v14-upload-02.txt>`,
    `.../measure.py`, `.../decompose.py` (the last also reads the experiment's local profiles of v14 and
    `SITE_NEAR=50`, which are in the worktree only).
- **Footprint:** v14 would command otherwise in 161 of 180 games, on 1,015 of 39,668 turns (2.6 %; v14's rule against
  v13: 15 %), first at turn 31 (median), before turn 50 in 131 games; the earliest at turns 7-11, on the walk to the
  first tower's site (the approach planner aims the touch point at the site that comes next).
- **The sites, as locally** (v15 less v14, bootstrap over games within a version, 95 %):
  - the third tower's own towers within 400 at its birth 1.13 → 1.55, +0.43 (+0.29..+0.55); the profiles had
    1.50-1.59;
  - the third tower on turn 50.7 (50.8), the fourth on 69.5 (75.2), the second barracks in 72.2 % of the games
    (66.7 %), own towers at turn 100 3.98 (3.94), income at 100 2.85 (2.75): no interval points to a cost.
- **The queen:**
  - under three or more by turn 60 in 71.7 % of the games (61.7 %), +10.0 (+0.6..+19.4);
  - contact turns from turn 50 under three or more 53.5 % (53.7 %), −0.3 (−9.2..+8.5); the profiles had +13.2, +7.8,
    +12.1 points;
  - by class, a game (v14 → v15; the profiles' change): two towers or fewer standing 6.9 → 8.1 (−1.1, −1.7, −2.2);
    three standing, a covered spot within 300 but not under her 6.6 → 6.0 (−1.8, −0.7, −1.1); three standing, no such
    spot 2.1 → 1.1 (−1.0, −1.4, −1.1); under exactly three 10.9 → 8.8 (−0.5, −0.6, −1.7); under four or more 7.2 →
    8.8 (+1.8, +1.7, +2.9);
  - HP lost to knights from turn 50: 11.5 a game (12.6), −1.1 (−5.4..+3.3); with three standing and no spot 1.0
    (2.6), −1.6 (−3.2..−0.0), the only HP interval off zero; before turn 50 8.0 (7.2), +0.9 (−1.2..+2.8);
  - deaths 25 (26), lost races 34 (34); the opponents' queens lose 12.9 from turn 50 in both.
- **Like for like:** no band of opponents and not the 53 shared opponents (95 and 89 games; 69 % and 64 % won,
  −5.4, −19.3..+7.7) show a difference except in the towers' links.
- **Where the HP goes** (v15, 19.5 a game to knights): 8.0 before turn 50, 5.1 from turn 50 with two own towers or
  fewer standing, 6.4 with three or more standing. 22 of the 34 lost races are behind at turn 50 in the knights' HP
  count, in v14's games too; 19 of v15's were lost by 7 HP or less.
- **Below 17:** 37 of 48 won where the rating model at v15's rating expects 41.4 (−1.9 SD); 9 of the 11 losses are
  upload 2's. Seven deaths (in six the opponent has more income at turn 100; three to one player) and four races.
  v14 would have played two of the eleven turn for turn.
- **Reading:** the rule does to the board what the profiles showed; its effect on the result is below what 180 games
  and two placements resolve (the mirror's S 0.5510 is at most +0.67 of rating at Gold's scale 3.25; the arena moved
  −1.14 and −1.17 ± 0.77). The games give no mechanism for a loss of that size. Two thirds of the knights' damage is
  outside the reach of both cover rules: the first wave, and the games where the line does not stand.
- **Limits:** different fields (opponents' medians 19.21 and 20.45; 12 games against 22 and up for v15, 41 for v14);
  the intervals do not hold the spread between placements; ratings at the fetch; the footprint is v14's answers on
  v15's positions.
- Checks: the control probe is identical to the v14 study's; the scripts' totals agree with the manifests (180 games
  a version, 121 and 120 wins, 25 and 26 deaths, 34 lost races each); a second run of the three scripts gives the
  saved outputs byte for byte; `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`: 71 tests;
  `./gradlew test`: up to date, no source file changed since the run of 188 tests (3 corpus tests skipped in the
  worktree).

Records: STATUS (the selected version's line, "v15 in Gold", the waiting list), SUMMARY (Сейчас and an entry), PLAN,
`docs/arena-uploads.md` (the v15 section), the experiment README (On the arena), a pointer in the v14 study's README.
The probe's outputs are copied to the main checkout's gitignored `replays/study/gold-v15-2026-11-11`. Not committed.

## 2026-11-11 — v15's third Gold upload: 23.76, the best placement; the first game against the Gold boss

The user's "Прогнал ещё одну загрузку. Можешь добавить?". The morning's records and the measurement had been
committed (3460911) and merged into master by then (the user's "Да, влей": master fast-forwarded from a55fa1e after
the tool's six uncommitted data files in the main checkout, byte for byte the branch's, were backed up and dropped;
there: 71 tools tests, a fresh `./gradlew test` of 188 tests with none skipped, the same P1 verdict from
`arena_compare.py`).
- **The upload.** The paste at 20:03:43 (agent 6873629, submission 41692001). `tools/arena.py follow v15 --selected
  v14`, started in the main checkout after it, found the agent at 20:04:02, saved what was left of upload 2 (90
  games, 63 wins), registered the agent at 20:04:09 at 1 % once game 920028845 showed build `72a6959d`, and took
  snapshots at 1, 17, 27, 35, 44, 55, 66, 77, 87, 91, 94, 98 and 100 %.
- **The placement** complete at 20:32:17: local rank 8/350 (global 123), score 23.76, `eligibleForPromotion` false.
  - 90 games, 54 wins by the game results and by the battle lists (seat 0: 27 of 46, seat 1: 27 of 44); 57 games
    reached turn 250; 36 losses: 19 deaths and 17 lost races.
  - Opponents: median 22.61; 54 games against 22 and up (24 won), 23 against 20-22 (17), 9 against 17-20 (9), 4
    below 17 (4); 49 distinct.
  - The referee removed the opponent in 920028861 (Zenoscave, a timeout on turn 0).
  - One equal score, 920032727 against 40R15T3: 55:55 at turn 250 with us as player 1, ranked a loss by the game
    result; both players at position 0 in the 36 saved battle lists that hold it. The twenty-fourth such game, the
    first of ours as player 1.
  - `cgAttribute` against `artifacts/7a5b28c4/Player.java`: SAME 90/90, 19,383 turns; markers {72a6959d=90}.
- **P1** (`arena_compare.py --candidate v15 --selected v14`, the tool's run and the branch's, the same output):
  - Gold's scale refitted at 3.12 on twelve uploads; performances 21.71 ± 0.72, 20.68 ± 0.76 and 23.71 ± 0.71;
  - v15: mean 22.23, SD 1.39, performance 22.15 ± 0.43 (270 games); v14: 22.61, 22.41 ± 0.52;
  - mean −0.38 against −M = −2.46; performance −0.26 ± 0.68 against −2 SE = −1.36: not clearly worse, v15 stays
    selected;
  - Gold's own M 2.12 on 7 df (pooled SD 1.06; 1.69 before); the next candidate's early rollback below 17.30.
- **The Gold boss.** 920054964 is the first game against it: the replay's `arenaboss` record gives agent 1886843 the
  nickname "Empress Boss" and the score 27.37 (the manifest's opponent has `pseudo: null`). Lost 29:55 at turn 250 as
  player 1 (seed 754588407, start HP 55): 24 HP in 17 contact turns before turn 50, the first at turn 25 with one own
  tower standing; 2 HP after; the boss's queen lost none; 15 knight releases against our 9.
- **By band and by shared opponents, three uploads against v14's two** (the manifests; a throwaway script of the
  session, the bands also in `upload3.txt`): below 17 79 % (52 games) against 78 % (32); 17-20 74 % (76) against
  82 % (45); 20-22 64 % (76) against 65 % (62); 22 and up 44 % (66) against 44 % (41). 65 shared players: v15 93 of
  142, v14 75 of 117, stratified +2.3 pp over 94 weighted games.
- **The measurement's addendum** (`docs/data/study-2026-11-11-v15-sites/`: `upload3.py` → `upload3.txt`, the README's
  last section; `probe.sh`'s last block ran the probe on upload 3 at 20:45 into `probe-u3`):
  - the measures of `measure.py`, unchanged, on the third placement and on all three against v14: the third tower's
    links 1.50 (three uploads +0.41, +0.29..+0.52); contact turns under three or more 57.1 % (+1.1 points,
    −6.8..+9.2); under four or more 27.5 % (+5.8, +0.6..+11.1); HP from turn 50 17.3 a game (+0.8, −3.4..+4.8);
    deaths 21.1 % (+1.9, −5.0..+8.3);
  - against 22 and up, upload 3: 24 of 54 with 16 deaths and 7 kills (v14: 18 of 41, 6 and 2), 20.9 HP lost from
    turn 50 (10.9) and 14.1 taken (7.5);
  - against the rating model at the refit: the field of v15's three uploads expects 179.4 wins at v14's rating, v15
    won 175 (−0.6 SD; −2.2 on two uploads); below 17 v14 has 25 of 32 (−2.4 SD) and v15 41 of 52 (−2.7 SD);
  - `measure.py` now reads only the eleven Gold uploads of the measurement (`GOLD_AGENTS`): its section 8 read every
    Gold upload of the registry, so the third upload changed its output; with the list `measure.txt` is reproduced
    byte for byte.
- **Reading.** The third placement moves v15's mean from 1.14 below v14 to 0.38 below: the morning's shortfall was
  inside the spread of one artifact's placements, which this one widens to 2.71 points (SD 1.39). The arena shows
  neither the local gain nor a loss. The shortfall against players rated below 17 is not an upload's run: it is in
  v14's and v15's placements alike (66 of 84 where about 76 are expected), and the share of wins there has not risen
  since v12.
- Files: `replays/arena/v15/gold/upload-03` (`games`, `snapshots`, `checks`) in the main checkout; the registry, the
  placement, the manifest and the re-fetched manifest of upload 2 copied into the worktree, byte for byte.
- Checks: `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`: 71 tests; `footprint.py`, `measure.py`
  and `decompose.py` give the committed outputs byte for byte, and a second run of `upload3.py` its saved one; no
  source file changed, so `./gradlew test` was not run. The probe's files of upload 3 are copied to the main
  checkout's gitignored `replays/study/gold-v15-2026-11-11/probe-u3`.

Records: BOTS (versions, Uploads, Artifacts), `docs/arena-uploads.md` (a new section), STATUS (the selected version,
the arena entry, the margins, the Gold boss, "v15 in Gold", the waiting list), SUMMARY, PLAN, `docs/local-screen.md`,
`docs/rules/inferred.md`, the architecture page (three placements; two passages that still said "not measured"), the
experiment README, the study's README (the addendum). Not committed: the main checkout holds the tool's uncommitted
copies of the same four data files.

## 2026-11-13 — The rival R1: the knight barracks forward; the calibration, the version ladder and the PV6 proposal

The user asked for the next step ("Предложи следующий шаг по улучшению бота"). The proposal of this session, from the
v15 measurement (the cover line closed: its class holds 1.0 HP a game, two thirds of the knights' damage lie outside
it) and the v13 study's sections 7-8 (every economy flag level or losing locally because the local opponents' waves do
not hurt: Gold releases from 991 away for 5.86 HP, R0 from 1,228 for 2.90): the economy from the queen's dead turns
(50 top-ups of a full tower a game), judged by a rival whose barracks stand forward, built first. The user's "Да,
начинай R1". Everything below is on the development seeds 1 + 397 k, both seats; no P2 block was used.
- **Code** (`cr.bot.field`, both knobs 0 by default): `FieldParams.BARRACKS_FORWARD=F` (the knight barracks on the free
  site nearest the point F % of the way from the home corner to the enemy's; a touched free site that is not that site
  gets no barracks while one is wanted), `FieldParams.BARRACKS_SECOND=F` (once TOWERS towers stand, a second knight
  barracks there, before the giant barracks and the income mines; the knights train from the barracks nearer the enemy
  queen first). `FieldBot.play` (the forward sites, the plan, the touch rule's `wantFree`), `forwardSite`,
  `knightBarracksByEnemyDistance`, `train`. Test `FieldBotTest.forwardBarracksAndSecondBarracks`.
- **Identity** (`identity.sh`): v15 against `rival` and against `field` on 500 maps before the change (22:58, commit
  edb3fd9 with nothing edited) and after: 0 of 1,000 games differ in either pair; S 0.873 ± 0.022 and 0.985 ± 0.009.
- **Calibration** (`calib.sh`, `table.py` → `calib.txt`, `releases.py` → `releases.txt`): seven arms over R0, each with
  v15's bench S on 500 maps, its own `LocalProfile` on 500 maps and the study probe on 200 maps, beside the probes of
  the mirror, `field`, R0 and the arena (v13's 180 Gold games; v15's uploads 1-2 and upload 3 from the main checkout's
  `replays/study/gold-v15-2026-11-11/`). A correction to the bar: it quoted v13's arena numbers (5.86 HP a release,
  13.8 HP over turns 50-199, 7.2 before turn 50); v15's own Gold games, the like-for-like reference, give 4.20, 8.9 and
  8.0 (uploads 1-2) and 6.79, 13.4 and 8.3 (upload 3).
  - `BARRACKS_FORWARD=35`: releases from 954 away (58 % below 1,000, 9 % from 1,200 or more), 3.77 HP a release, 7.4 HP
    over turns 50-199, the first wave 8.2 HP; our deaths 14 %, theirs 18 %, v15 ahead on HP in 63 % and S 0.587 ±
    0.034; income 5.1 / 6.0, 7.8 mines, 3.6 towers at 596 HP at turn 100. The arm nearest Gold on every measure; the
    bar's 4 HP and 8 HP (v13's) missed by 0.23 and 0.6.
  - `BARRACKS_FORWARD=40` / `45`: 836 / 814 away, 6.0-6.5 HP a release, 11.7-12.0 HP over turns 50-199 (upload 3's
    pressure), but the first wave 11 HP, our deaths 27-29 % and v15 loses the series (0.437 / 0.438).
  - `BARRACKS_FORWARD=50`: the barracks at the centre; the rival's queen walks there in the opening and loses 28 HP to
    our first wave, 32 % of its queens die, games end at turn 183: S 0.600, not Gold's game.
  - `BARRACKS_SECOND=35` / `50`: Gold's geography to the digit (1,015 / 995 away, 44-47 % below 1,000) and R0's
    pressure (2.78 / 3.06 HP a release, 3.9 / 4.3 HP over turns 50-199; S 0.813 / 0.793): the second barracks comes
    after the tower line and its waves meet v15's finished line. `BARRACKS_FORWARD=35,BARRACKS_SECOND=50`: as the
    first alone (860 away, 3.82, 7.5, S 0.597).
  - At the same distance the field's knights hurt as much as their player is strong: from 800-1,000 away a release
    costs v15 3.25 HP in its uploads 1-2 and 7.71 in upload 3, the arm's 3.14 (contact turns alike, 10-12 a release;
    the HP a contact turn 0.31 against 0.40 and 0.74).
  - No rival failed a game; one slow turn of `BARRACKS_SECOND=35` and one of v15 against `BARRACKS_FORWARD=50` at 8
    threads.
- **The ladder** (`ladder.sh`, `ladder.txt`: `bench_pair.py common` on each step, paired by map): v11-v15 score 0.362,
  0.403, 0.502, 0.539, 0.587 against `BARRACKS_FORWARD=35` with every step off zero (+0.041 (+0.012..+0.070), +0.099,
  +0.037 (+0.008..+0.066), +0.048); against R0 0.757, 0.761, 0.828, 0.849, 0.873, where v12 over v11 is +0.004
  (−0.024..+0.032), the arena's largest step, and v14 over v13 and v15 over v14 cross zero; against
  `BARRACKS_FORWARD=40` 0.240-0.437, v14 over v13 crossing zero. The sizes are not the arena's for any rival: the
  first-wave anchor's step is the smallest locally (0.17 logits; the arena's +3.28 points, about 1.1 logits), the
  ladder gate's the largest (0.40).
- **The level flags against R1** (`flags.sh`, `flags.txt`; information, not a gate): over v15, paired with its control
  on the same maps, `INCOME_LATE=4,LATE_COVER=1` +0.65 pp (−0.05..+1.35), `INCOME_LATE=6,LATE_COVER=1` +0.85 (−0.24..
  +1.94), `PUMP_LOW=600` +0.10, `CLEAR_HP=8` +0.45; no candidate failure. The small plus R0 gave the late income, not
  resolved on 500 maps.
- **Verdict and proposal (PV6, not decided):** R1 = `rival?BARRACKS_FORWARD=35` passes the strength, the order and the
  legality bars and the geography, misses the v13-based damage and pressure bars narrowly, and is within 17 % of
  v15's own Gold games on them (half of the strong field's). Proposed: R1 in R0's place as gate G5 (R0 is saturated at
  0.873 and blind to two of the four steps), spec `rival1` (`FieldParams.RIVAL1` = `RIVAL` + `BARRACKS_FORWARD=35`) on
  the decision, `rival` kept as R0 for the earlier reports; the alternative, R1 beside R0 as G6. Not represented:
  the strong field's pressure, the arena's step sizes, R0's giants (85 %), the far releases (9 % against 21 %). Then
  the economy candidate from the dead turns, swept against the v15 mirror, R1, R0 and `field`.
- Files: `docs/data/exp-2026-11-13-rival-forward/` (README with the bar written before the runs, `identity.sh`,
  `calib.sh`, `ladder.sh`, `flags.sh`, `table.py`, `releases.py`, `calib.txt`, `releases.txt`, `ladder.txt`). Raw
  (gitignored): `replays/bench/exp-2026-11-13-rival-forward/` (32 bench reports, 10 probes, 7 profiles, the logs; 285
  MB), copied to the main checkout's `replays/bench/` by robocopy.
- Checks: `./gradlew test` in the worktree: 189 tests, 0 failures, 3 skipped (`CgAttributeTest`, `CgStudyTest`,
  `CgViewReplayTest`: they need the recorded arena games of the main checkout's gitignored `replays/`);
  `FieldBotTest` and `BotFactoryTest` before the identity benches; `table.py` and `releases.py` reproduce their saved
  outputs. Nothing committed (the user's call).

Records: PLAN (the R1 item and the economy candidate), STATUS (the date, the next-step line), SUMMARY (Сейчас, a
decision entry), `docs/local-screen.md` (PV6, proposed and not decided), the experiment README; `.ai/project.md`
unchanged (`rival?K=v` already reaches the knobs).

## 2026-11-14 — PV6: the rival R1 (`rival1`) in R0's place as gate G5

The user's decision on the proposal of 2026-11-13 ("Да, вместо R0"): R1 replaces R0 as P2's gate G5.
- **Code:** `FieldParams.RIVAL1` = `RIVAL` + `BARRACKS_FORWARD=35` (R0's javadoc now dates its gate 2026-11-06 to
  2026-11-14); `BotFactory` creates and describes the spec `rival1` (R0 stays `rival`); the test
  `BotFactoryTest.rival1IsR0WithTheForwardBarracks` (the description equals `rival?BARRACKS_FORWARD=35`'s but for the
  name; the same games on three seeds against v15).
- **Checks:** `rival1` against v15 on the 500 development maps 1 + 397 k, both seats: S 0.587 ± 0.034 and 0 of 1,000
  games differ from the calibration's `rival?BARRACKS_FORWARD=35` series (`identity-rival1.json`, `same_games.py`; no
  slow turn on either side); `./gradlew test` in the worktree: 190 tests, 0 failures, 3 skipped (the arena-replay tests
  that need the main checkout's gitignored `replays/`). `python .ai/sync.py sync . --source ../cg-agent-kit` rebuilt
  AGENTS.md from `.ai/project.md` (only the edited rows differ; the lock's AGENTS.md hash changed).
- **Policy:** `docs/local-screen.md` (the PV summary, the opponents table: `rival` dated, `rival1` added; PV5's
  "not represented" points to PV6; PV6 adopted; the gates table G5 = `rival1` since 2026-11-14; the command examples
  use `rival1`); `.ai/project.md` (the spec lists of `run` and `bench`, the opponents' panel with PV6, G5, the proxy
  row's PV6 paragraph with what it does and does not represent, the reserve protocol PV1-PV6).
- Records: STATUS (PV6 in the gates line and the next-step line), SUMMARY (Сейчас, a decision entry), PLAN (the R1
  item closed), the experiment README (the decision line), the memory note. Raw: `identity-rival1.json` and the test
  logs beside the experiment's reports, copied to the main checkout. Nothing committed (the user's call).
- Next: the economy candidate from the queen's dead turns, swept against the v15 mirror, `rival1`, `rival` and `field`
  on the development seeds with the mechanism measures, then the P2 screen with G5 against `rival1`.

## 2026-11-14 — The economy from the queen's dead turns: DEAD_MINE with the dying-knight filter passes the P2 screen

The user's "Да, начинай" on the proposal of 2026-11-13, after PV6 put R1 into the panel. Everything is in
`docs/data/exp-2026-11-14-dead-turns/` (the README has the bar written before the runs).
- **Code:** `Params.DEAD_MINE` (the reach, 0 off), `DEAD_HP` (700), `DEAD_CLEAR` (500), `DEAD_CLEAR_HP` (0); `MainBot`:
  the errand's arrival before the touch rule (the mine before the touch rule's other builds), its continuation before
  the flight (while no threat, no knight above `DEAD_CLEAR_HP` within `DEAD_CLEAR`, the site still worth it, at most 12
  turns), its start after the rule in force (a top-up of the touched tower at `DEAD_HP` or more becomes the walk to the
  nearest free gold site or own mine below its maximum under an own tower's cover and outside the enemy towers' ranges
  within `DEAD_MINE`); `deadMineSite`, `deadSite` / `deadSince` / `DEAD_WALK`. The snapshots `versions/v01-v15.properties`
  list the four parameters at their off values. Test `StrategyParamsTest.deadMineTurnsFullTowerTopUpsIntoMines` (two
  scenarios were corrected while writing it: an enemy tower of range 400 covered the target too, and under a threat the
  queen kites rather than stands). `current` at its defaults repeats v15's mirror on the 500 development maps (0 of 1,000
  games differ).
- **The sweep** (`sweep.sh`, development set 1 + 397 k, k < 500, both seats; v15's series as the controls; 14 arms in
  three passes, `dev-1/sweep.txt`):
  - the plain reach (`DEAD_CLEAR` 500) hardly fires: 3, 30 and 101 maps of 500 change at 200, 300 and 400, S 0.50;
  - the gate's state at any knight HP (`DEAD_CLEAR=250`) fires in 398 maps and loses: S 0.4885 against v15, −3.9 pp
    (−6.7..−1.1) against `rival1`; `DEAD_CLEAR=350` and the short errand (200 at 250) do not pass either;
  - the dying-knight filter works: `DEAD_MINE=300,DEAD_CLEAR_HP=11` 0.5285 (0.5121..0.5449), `400` 0.5330
    (0.5095..0.5565), `500` 0.5335 (0.5090..0.5580), `400` at 8 HP 0.5250; at 15 HP 0.5110-0.5165 (fails bar 1).
    `DEAD_MINE=400,DEAD_CLEAR_HP=11`: +1.1 pp (−0.9..+3.1) against `rival1`, +3.0 pp (+1.2..+4.8) against R0, 0.0
    against `field`; the arm taken further by the bar's rule.
  - why (the probe of v15's games): the dead top-ups with no knight within 500 come at turn 197-222 with 4-6 towers and
    a covered free site within 300 of her in 18-30 % of them; the gate's at turn 92-104 with a site in 43-50 %; the
    dying-knight state (the v13 study, section 2) is where the errand is safe.
- **The mechanism** (`profile.sh`, `measures.py` → `measures.txt`; 200 maps): the chosen arm minus v15: dead top-ups
  −4.0 / −4.9 / −9.4 / −11.4 a game against the mirror / `rival1` / `rival` / `field`, upgrades +0.8 / +0.7 / +1.6 /
  +1.7, mines built +0.6 / +0.5 / +1.1 / +1.1, income at turn 100 +0.8 / +0.4 / +0.7 / +0.8, at turn 150 +0.1 / +0.0 /
  +0.1 / +0.3; against `rival1` the HP lost to knights on turns 50-199 7.4 → 7.5, the deaths 13.5 → 11.8 %, the contact
  episodes begun on a walk 2.6 → 2.7 a game (HP 4.3 → 3.8). The gate-state arm at any HP had +1.6 walking-caught
  episodes (+2.1 HP), +1.7 HP on turns 50-199 and the deaths 13.5 → 16.5 % against `rival1`.
- **G0 of the development series:** the arm's direct and `rival1` series had 2 and 11 slow turns at 8 threads; at 2
  threads the same 1,000 games each and none (`quiet/`).
- **The P2 screen** on screen-pv3 block 9 (seeds 1009000000 + 397 i, reserved in `docs/data/seed-ledger.json` before the
  run; `screen.sh`, `screen-9/screen.txt`, `g1.json`-`g5.json`): G1 S 0.5413 (CI 0.5295..0.5530) against v15, 1,554 of
  2,000 maps changed (by seat 992/304/704 and 870/302/828); G2 boss 1.0000 against 1.0000, Δ 0.0000; G4 field 0.9905
  against 0.9896, Δ +0.0009 (−0.0027..+0.0044); G5 rival1 0.6109 against 0.6058, Δ +0.0051 (−0.0050..+0.0153); G0: no
  error, timeout or extra line in 13,000 games, the field series' 2 slow turns at 8 threads repeated at 2 threads with
  the same 4,000 games and none; G3 skipped. **Pass: the local champion by P2**, off by default until the user decides.
- **The artifact:** `./gradlew submit` with the flags off builds 99,942 of 100,000 characters (v15: 97,864; build
  e244d439, config 5baeca1e): 58 left, so the retired flags must leave the artifact before the next change.
- Files: `docs/data/exp-2026-11-14-dead-turns/` (README, `sweep.sh`, `profile.sh`, `screen.sh`, `measures.py`,
  `measures.txt`, `g1.json`-`g5.json`); raw (gitignored): `replays/bench/exp-2026-11-14-dead-turns/` (`dev-1/` with
  `sweep.txt` and `runs.txt`, `quiet/`, `profiles/` (24 probes), `screen-9/`, the logs), copied to the main checkout.
- Checks: `./gradlew test` in the worktree: 191 tests, 0 failures, 3 skipped (the arena-replay tests that need the main
  checkout's gitignored `replays/`); the targeted tests before
  the identity bench; `measures.py` reproduces `measures.txt`. Nothing committed (the user's call).
- Next: the user's decision on the default and the freeze (v16); then the final evaluation against v15 on
  evaluation-pv3 block 5, `submit` and both `procCheck` series; the upload is the user's.

Records: PLAN (the candidate item closed, the final evaluation item), STATUS (the next-step line), SUMMARY (Сейчас, a
decision entry), `docs/data/seed-ledger.json` (block 9's verdict), the experiment README.

## 2026-11-14 — Freeze v16: the queen's dead turns spent on mines (DEAD_MINE=400, DEAD_CLEAR_HP=11); the final evaluation and the artifact

The user's decision ("Да, v16") on the verdict of the entry above. The freeze follows v15's (commit 03a16bc) step for
step; the experiment's README has the sections v16, Final evaluation and Artifact.
- **The default and the copy:** `Params.DEAD_MINE = 400`, `DEAD_CLEAR_HP = 11`. `cr.bot.v16.GreedyBot`, `RoutePlanner`
  and `ApproachPlanner` are copies of `current` (the package, the class name, the frozen header, `name()`;
  `queenSteps()` left out), written by a script that asserts every replacement; their diff against `current` is the
  diff v15's copies had. `versions/v16.properties` is v15's snapshot with `DEAD_MINE=400` and `DEAD_CLEAR_HP=11`.
  `BotFactory` (create, describe), `LocalGames` (the choice, the default opponent, the snapshot list),
  `visualizer/local.js`, `docs/visualizer.md` and `.ai/project.md` (the three version ranges) know v16;
  `python -I .ai/sync.py sync .` regenerated `AGENTS.md` and the lock.
- **Tests:** `MainBotTest.withDefaultsCurrentPlaysAsV16` (new: the fixture seeds and screen block 9's first maps),
  `withV15ParamsCurrentPlaysAsV15` (renamed, `DEAD_MINE=0,DEAD_CLEAR_HP=0`), the two fields appended to the eleven older
  parameter strings; the chain v15 → v16, the snapshot list and the live defaults in `BotFactoryTest`; `LocalGamesTest`
  (19 bots, v16 the default opponent). With the new default one test failed, the experiment's own
  `deadMineTurnsFullTowerTopUpsIntoMines`: its base string now pins `DEAD_MINE=0`, as the earlier freezes pinned the
  older flags. The full suite: see Checks.
- **Identity** (`eval.sh identity`, 01:44): `current` at its defaults against v16 repeats v16's mirror game for game
  (0 of 500 maps changed), and v16 against v15 repeats the 1000 games of the screened arm (`same_games.py`: 0 differ).
- **The final evaluation** (`eval.sh eval`, 01:45-01:52; evaluation-pv3 block 5, 2005000000 + 397 i, reserved in the
  ledger before the run), v16 against the selected version v15:
  - G1: S 0.5376 (0.5260..0.5493), W/D/L 1816/669/1515, 1518 of 2000 maps changed;
  - G2: boss 1.0000 against 1.0000 on 500 maps; G4: field 0.9895 against 0.9831, +0.0064 (+0.0031..+0.0097); G5:
    rival1 0.6082 against 0.5900, +0.0182 (+0.0078..+0.0287); G3 skipped;
  - G0: no error, timeout, slow turn or extra line of v16 in any series (13,000 games).
  S is below the 0.60 upload recommendation, as v12-v15's were; three blocks agree (0.5330 development, 0.5413 screen,
  0.5376 evaluation).
- **The artifact** (`artifact.sh`, 01:52-01:57, the v01 repeat 02:01): `./gradlew submit` → 99,945 characters (55 left
  of the 100,000: the retired flags must leave the artifact before the next change), build `0e8c725c` (turn 0: `TRAIN 0
  14 8 12 7 2 5 12`), config `e3473d7f`, sha256 `5fe1d7c220e79afb140e0cba090f3f5e204f4a6bf81f406c403b14c1b363efeb`; a
  second build rebuilt the same bytes; the kept copy `artifacts/5fe1d7c2/Player.java` in the main checkout. `procCheck
  -Popp=boss -Pgames=100 -PseedBase=6000`: 200/200 identical to `current`, 200 wins, no timeout, max first turn 199.3
  ms, later 8.7 ms. `procCheck -Popp=v01 -Pgames=100 -PseedBase=5000`: the first run 199/200 with seed 5076 seat 0 killed
  on turn 0 by a timeout (72.6 s by the referee's clock, no SLOW report of the artifact's own); the System log has the
  laptop entering sleep at 01:53:18 (Kernel-Power 42, resumed 01:53:20) and Modern Standby at 01:54:19 (506, 507)
  inside that run, so the machine, not the artifact (this session's keep-awake hold prevents idle sleep only); the quiet
  repeat of the whole series: 200/200, 200 wins, no timeout, 283.2 ms and 8.2 ms. Both results are kept. `playsAs
  -Pas=v16`: 6 of 6 games the same, told from each of the 16 other versions.
- **The architecture page** is v16's: the eyebrow, the lead and the state, the facts (1252 lines, 931 without comments
  and blanks; 58 strategy parameters, 27 acting), the decision flow (the errand's node and the touch rule's first line),
  a new item of "what is easy to miss", the pseudocode's last step, the v16 item of the target choice, the versions
  paragraph and table, the tests named, the files map, the gaps' lead. Its markup balances as before (`html.parser`:
  the only end-tag notes are the `<br/>` of the Mermaid text, four more than before from the two new lines).
- Files: `docs/data/exp-2026-11-14-dead-turns/` (README, `eval.sh`, `artifact.sh`, `eval-g1.json`-`eval-g5.json`); raw
  (gitignored) `replays/bench/exp-2026-11-14-dead-turns/freeze/`, `eval/`, `artifact/` (the two builds, the procCheck
  and playsAs logs), copied to the main checkout.
- Checks: `./gradlew test` in the worktree after the freeze: 192 tests, 0 failures, 3 skipped (the arena-replay tests
  that need the main checkout's gitignored `replays/`); the freeze's targeted tests (68) before the series. Nothing committed (the user's call); nothing uploaded.

Records: the experiment's README (v16, Final evaluation, Artifact), the seed ledger (evaluation-pv3 block 5; the next is
6), BOTS (v16's row, the artifact's row, the flags' row, v15's lead), STATUS (the champion's bullet, v15 demoted, the
candidate's bullet), SUMMARY (Сейчас, a decision entry), PLAN (the freeze item, the upload and the flag-retirement items),
`docs/local-screen.md` (v16's row), the architecture page, `docs/visualizer.md`, `.ai/project.md` with `AGENTS.md` and
the lock, `Params`' comment, the memory note.

Committed on the user's request ("Сделай коммит изменений рабочего дерева с осмысленным сообщением.") as 02365d5, in one
commit with the rival R1 experiment, PV6 and the dead-turns experiment of the entries above; before the commit a clean export
of the staged tree (a0a15433) rebuilt the artifact's bytes (`5fe1d7c2…`), and two stray `__pycache__` files of the study
scripts were dropped from the index. The branch `claude/bot-improvement-next-step-016678` is not merged into master, and
nothing is pushed or uploaded: `tools/arena.py follow v16 --selected v15` needs v16 in the main checkout, so the upload
waits for the merge, on the user's request. The commit lines of STATUS, PLAN, SUMMARY and this entry follow in a second
commit of records (the script that adds them stopped on this file's mixed line endings before the first commit).

## 2026-11-14 — The v16 freeze merged into master; the main checkout rebuilds the artifact; the user's first upload under way

The user's "Да, влей" (to the question whether to merge the branch into master to prepare v16's upload).
- **Before:** the main checkout on master at edb3fd9, clean; the branch two commits ahead (02365d5, the freeze with both
  experiments; 7701f6f, the records' commit lines) and master with nothing the branch lacks.
- **Merge.** `git -C <main checkout> merge --ff-only claude/bot-improvement-next-step-016678`: master edb3fd9 → 7701f6f
  (tree 1d4edd5). Not pushed.
- **Checks in the main checkout** (02:11-02:15):
  - `./gradlew test`: 192 tests, none skipped (the corpus tests run there), **1 failure**:
    `CgAttributeTest.realPlacementGamesAreAttributedToTheBotThatPlayedThem` builds an artifact of today's sources with
    v01's full snapshot parameters (some 820 characters of PARAMS) and `FileMerger` refuses it, "source too large:
    100761". The attribution itself, in process with `current?<v01's PARAMS>`, passed; what fails is any artifact with
    explicit parameters: since the v16 freeze the artifact has 99,945 characters with empty PARAMS, so no parameter
    string over 55 characters can be built until the off flags are retired (PLAN). The test is split: the in-process
    checks stay in `realPlacementGamesAreAttributedToTheBotThatPlayedThem`; the artifact's marker checks move to
    `anArtifactOfTodaysSourcesIsToldByItsMarker`, which `FileMerger`'s refusal turns into a skip with that message. In
    the worktree both are skipped without the replays, the class compiles and its other seven tests pass; the run in the
    main checkout waits for the user's upload (a gradle run there would sit beside the tool's `cgAttribute`).
  - The tools' tests: 71, OK; the visualizer's: 18 of 18.
  - `./gradlew submit` there: 99,945 characters, build `0e8c725c`, config `e3473d7f`, sha256 `5fe1d7c2…`, byte for byte
    the kept copy: master rebuilds the artifact. `playsAs -Pfile=artifacts/5fe1d7c2/Player.java -Pas=v16`: 6 of 6 games
    the same, told from each of the 16 other versions.
  - A `tools/__pycache__` left in the main checkout by a Python run (the arena tool's, most likely) was removed.
- **The user's upload**, seen while reading the main checkout's state: `tools/arena.py follow v16 --selected v15`
  registered **v16 upload 1** at 02:16:53 (agent 6881398, submission 41711041, Gold; the artifact's sha256, build and
  config in the registry; the leaderboard and the battle lists fetched from 02:14:51; the rest of v15 upload 3's games
  saved first, its manifest now 124 games). At 02:20:47 the tool had 14 games, 11 won, every marker `0e8c725c`, the
  placement at 14 %. The tool writes the registry, the manifests and the snapshots in the main checkout while it runs;
  nothing of this session touches them, and master's next fast-forward waits for the placement's end. Its result goes
  into BOTS (Uploads), `docs/arena-uploads.md`, STATUS and SUMMARY when complete.

Records: STATUS (merged; the live entry and the upload under way), SUMMARY, PLAN (the flag retirement now also unblocks
`submit -Pparams` and the attribution test's artifact part). Committed on the branch (`git log`); master's fast-forward to
it after the placement.

## 2026-11-14 — P2 amended: the final evaluation only after a multi-arm screen; the freeze in one command; the records at a freeze

The user asked why v16's freeze took 43 minutes and accepted the three proposals ("Принимаю все три пункта, делай").
- **What the 43 minutes were** (from the file and log times): the code of the freeze with its tests 4 min, the identity
  40 s, the final evaluation 7.5 min, the artifact with both procCheck series 6.5 min, the records with the architecture
  page about 8 min, the commit with the clean-export check 4.5 min, the merge seconds and its checks 4 min, and about
  12 min of incidents (the laptop's sleep inside procCheck, a test of mine assuming the old default, the records'
  script stopping on the DEVLOG's mixed line endings, the attribution test failing in master).
- **P2 amendment** (`.ai/project.md`: the evaluation pool's bullet, the "Проверка против выбранной версии" row;
  `docs/local-screen.md`: the pools table, the upload recommendation, a dated paragraph after PV6): the final
  evaluation on a fresh block is needed only when several arms were screened on one block; with one arm the screen is
  the evaluation and gives the upload recommendation. The reason recorded: v12-v16's evaluations repeated their screens
  within 0.01 (0.565/0.572, 0.596/0.596, 0.547/0.553, 0.543/0.551, 0.541/0.538), and a single arm on the screen block
  carries no selection bias. The replication rule for multi-arm blocks stays.
- **The records at a freeze** (`.ai/project.md`, the records row): the DEVLOG entry and STATUS's lines, written by the
  tool; BOTS' version row and the architecture page follow the selection by P1, so a rolled-back version costs no page.
- **`tools/freeze.py`** (new; its row in `.ai/project.md`): one command `python -B -I tools/freeze.py vNN "K=v,..."
  "<description>" --block K [--ru ...] [--experiment ...] [--screen ...] [--opp v01 --games 30] [--no-commit]
  [--no-merge] [--dry-run]`. Steps, each timed: the defaults in `Params`; the copy `cr.bot.vNN` (the package, the class
  name, a generated frozen header, `name()`, `queenSteps()` left out) with the planners; `versions/vNN.properties` from
  the previous snapshot; `BotFactory`; `LocalGames` with the visualizer's fallback and docs and the version ranges of
  `.ai/project.md`; the version-chain tests (the old values appended to every older parameter string, a constant for the
  previous version, its defaults test renamed, a new `withDefaultsCurrentPlaysAsVNN` on the fixture seeds and the screen
  block's first maps, the chain and the live defaults in `BotFactoryTest`, `LocalGamesTest`); the targeted tests (a test
  that pins an older default stops the run and is named: the human pins the new field, as every freeze did); the
  identity of `current` against the copy on 100 maps; `submit`, a 30-map `procCheck` against one opponent, `playsAs`,
  the kept copy in the main checkout's `artifacts/`; the DEVLOG entry and STATUS's champion lines; `git add -A` with
  stray `__pycache__` dropped, the clean export of the staged tree rebuilt into the same artifact bytes, the commit; the
  fast-forward of master when the main checkout's tracked files are clean. The full test suite is left to one run in
  the main checkout after the merge. Expected: 5-7 minutes to a pasteable file instead of 43.
  - Tests `tools/tests/test_freeze.py` (9): the text transformations on fixtures shaped like the real files, in LF and
    CRLF, and the anchors' refusals; the tools' suite is 80 tests, OK.
  - A dry run on this repository for a hypothetical v17 (`DEAD_HP=790`, block 10) found every anchor and listed the ten
    files it would change and the four it would add (GreedyBot 825 lines, RoutePlanner 272, ApproachPlanner 151, the
    snapshot), writing nothing.
  - Not automated: the pins in `StrategyParamsTest` (named by the run), the experiment's README, SUMMARY and PLAN (the
    human's), the arena records (the tool `arena.py`).
- Records: PLAN (the three items), SUMMARY (a decision entry), STATUS (the Date line's policy pointer),
  `.ai/project.md` with `AGENTS.md` and the lock (`sync`).

## 2026-11-14 — v16 upload 1 in Gold: 20.94, rank 33/349; P1 needs the second upload

The user pasted v16's artifact (`5fe1d7c2`) about 02:16, right after the merge; `tools/arena.py follow v16 --selected
v15` ran in the main checkout (its log: `replays/arena/v16/gold/upload-01/checks/arena.log`).
- **The follow:** the first leaderboard and battle snapshots at 02:14:51; the rest of v15 upload 3's games saved first
  (its manifest 90 → 124 games, 61 won); agent 6881398 (submission 41711041) registered at 02:17:21 at 0 % once the
  first finished games showed build `0e8c725c`; snapshots to the first complete one at 03:11:21 (the leaderboard's
  update time 03:10:08); the games fetched (90, every marker `0e8c725c`), `cgAttribute` against the kept copy SAME 90/90
  (18,113 turns), the registry's entry written with the placement and the attribution, done 03:11:49.
- **The placement:** 20.94, local rank 33/349 (global 155), `eligibleForPromotion` false. 90 games, 54 won (60.0 %;
  seat 0 31 of 48, seat 1 23 of 42); opponents' median 20.95 over 59 players (below 17: 12 of 16; 17-20: 17 of 20; 20-22:
  21 of 42; 22 and up: 3 of 11). 51 games at turn 250 (35 won; the 16 lost races by 2-49 HP, 9 within 10); 39 before it
  (19 kills, 20 deaths: 22 % of the games, v15's placements 14, 14 and 21 %). The referee removed the opponent in
  921353537 (Snowbart, turn 0). No equal score, no boss game.
- **P1 against v15, one placement:** 20.94 against v15's mean 22.23, −1.29 against −M −2.46; the early-rollback line
  17.30 is far. Performance 21.16 ± 0.69 against v15's 21.90 ± 0.39 at Gold's scale refitted at 2.97 on thirteen uploads (3.12 on
  twelve; v15 upload 3's later games and this upload move the fit). The tool's verdict: upload the candidate again; v15
  stays the selected version. Gold's own M stays 2.12 on 7 df; the verdicts keep Bronze's 2.46.
- **Not touched by this session while the tool ran:** the main checkout's working tree; its data files (the registry,
  the two manifests, the placement snapshot) were copied byte for byte into the worktree for the records, as before.
- Records: `docs/arena-uploads.md` (the fourteenth candidate's section), BOTS (the Uploads row, the artifact's row),
  STATUS (the arena entry, the candidate under P1, the champion's line), SUMMARY (Сейчас, an entry), PLAN. The main
  checkout's copies of the data files are dropped once the branch is committed and master fast-forwarded.

## 2026-11-14 — v16 uploads 2 and 3 in Gold: 22.07 and 21.98; P1 against v15: not clearly worse, v16 selected

The user pasted `5fe1d7c2` twice more ("можешь закоммитить. И я сделал 3 загрузки для v16"); `tools/arena.py follow v16
--selected v15` ran in the main checkout for each (logs `replays/arena/v16/gold/upload-0{2,3}/checks/arena.log`).
- **Upload 2 (agent 6881967, submission 41712497):** the paste at 09:54:48, the tool started at 10:22: it saved what was
  left of upload 1 (its manifest re-fetched: the same 90 games, 76 saved lists), found the agent at 33 % and registered
  it at 10:22:55 on game 921456721's marker. CG's services timed out repeatedly between 11:05 and 11:27 (retries at 5, 20
  and 60 s; one game's fetch failed in the cycle of 11:27:12 and succeeded on the next); the System log has no sleep
  event in that span (only a power-source change at 11:28:57). Complete 11:27:13: 22.07, rank 16/348 (global 139); 90
  games, 53 won (seat 0 25 of 46, seat 1 28 of 44); opponents' median 21.36 (57 players; 22 and up 10 of 32, 20-22 25
  of 36, 17-20 13 of 16, below 17 5 of 6); 55 games at turn 250 (19 lost races, 11 within 10 HP), 35 before it (17
  kills, 18 deaths); the opponent removed in 921456733 (amurushkin, turn 0); one equal score, 921463673 (39:39, we
  player 0, ranked a win); SAME 90/90 (18,852 turns). The tool's P1 verdict on two placements: mean 21.51 against 22.23
  (−0.72 against −2.46), performance 21.69 ± 0.47 (−0.20 against −1.21), Gold's own M 2.06 on 8 df: not clearly worse,
  v16 selected.
- **Upload 3 (agent 6882053, submission 41712753):** the tool named the kept copy at 11:30:20, the paste at 11:30:46, the
  agent registered at 11:31:32 at 10 % on game 921472335's marker; the laptop's standby (Kernel-Power 506/507 between
  11:39 and 11:51) stalled the follow for two minutes at 11:46 and lost nothing. Complete 12:09:43: 21.98, rank 16/348
  (global 139); 90 games, 54 won (seat 0 31 of 49, seat 1 23 of 41); opponents' median 21.07 (52 players; 22 and up 8
  of 16, 20-22 33 of 58, 17-20 10 of 12, below 17 3 of 4); 60 games at turn 250 (22 lost races, 9 within 10 HP), 30
  before it (16 kills, 14 deaths); the opponent removed in 921472346 (BeeGee, turn 1); two equal scores, 921474921
  (84:84) and 921481455 (25:25), both with us as player 0 and ranked wins; SAME 90/90 (19,456 turns).
- **P1 with three placements:** mean 21.66 (SD 0.63) against v15's 22.23, −0.56 against −M −2.46; performance 21.82 ± 0.38
  against 21.88 ± 0.38 at Gold's scale refitted at 2.89 on fifteen uploads, -0.06 ± 0.54 against −2 SE -1.07:
  neither rollback condition holds, **v16 is the selected version**; `5fe1d7c2` is the rollback artifact, the next
  candidate's early-rollback line 16.74. Gold's own M 1.96 on 9 df (pooled SD 0.98); the verdicts keep Bronze's
  2.46. The arena shows neither the local gain (S 0.5376) nor a loss: 161 wins of 270 against v15's 175 of its 270
  placement games, a field with half as many players below 17, no band of opponents differing by more than about one
  SE, 52 deaths against 44. The three ratings of the one artifact (21.14, 22.19, 22.07) agree within their SE,
  unlike v15's. Placement speed 54, 92 and 39 minutes.
- **Corrections to upload 1's record** (the morning's): the referee removed the opponent in two of its games, 921353537
  (Snowbart, turn 0) and 921356452 (Bep, turn 106, we player 1), not one; below 17 it met 17 games and won 13 (not 16
  and 12: the 3-frame win against Snowbart was not counted); 8 of its 16 lost races were within 10 HP (not 9: the
  ninth was by 11). `docs/arena-uploads.md` and BOTS corrected.
- **Equal scores:** the twenty-fifth to twenty-seventh of `docs/rules/inferred.md`, all with us as player 0 and ranked
  wins; their saved battle lists (28, 39 and 9) give both players position 0; the lists' summaries count 52 wins in
  each upload where the manifests have 53 and 54.
- Records: `docs/arena-uploads.md` (uploads 2 and 3 and the verdict; upload 1's section corrected), BOTS (two Uploads
  rows, upload 1's row corrected, the version rows of v15 and v16, both artifact rows), STATUS (the selected version,
  the arena entries, the noise line, the candidate judged, the next step, the Date), SUMMARY (Сейчас, an entry), PLAN
  (the arena item closed; the measurement of the rule on the arena opened), `docs/local-screen.md` (v16's P1 outcome),
  `docs/rules/inferred.md`, `docs/bot-architecture.html` (the status sentences: v16 selected). The data files (the
  registry, the manifests and placement snapshots of uploads 1-3) copied byte for byte from the main checkout. Not done:
  the measurement of what the rule did on the arena (PLAN).

## 2026-11-14 — What v16's rule did on the arena: the economy at R1's size, the cover as the mirror said (`docs/data/study-2026-11-14-v16-mines/`)

The user's "Да, замерь" after the P1 verdict. The v13 study's probe, unchanged, on the 270 placement games of v16 and of
v15 (v15 upload 3's directory holds 34 games played after its placement; the placement snapshot's list keeps the 90),
`cgAttribute -Pbot=v15` on v16's games for the footprint, and the experiment's local profiles read with the same
definitions for the local column. Raw files `replays/study/gold-v16-2026-11-14/` (the worktree and the main checkout;
sha256 in the README). The probe took a minute, the measures three.
- **Footprint:** v15 would command otherwise in 138 of 270 games, 825 of 56,421 turns (1.5 %), the first difference at
  turn 92 (median; quartiles 52 and 161); a `BUILD MINE` where v15 tops up (96 games) or a MOVE (42); never the TRAIN
  line. The 132 games played turn for turn as v15 were won in 45 %, the 138 with a difference in 73 %: the rule acts
  where the game leaves dead turns.
- **The economy:** dead top-ups 37.4 → 27.9 a game (−9.5, −13.8..−4.9; per 100 turns −3.7, the games being shorter),
  the mines from turn 50 +0.26 (+0.01..+0.50), the upgrades +0.6 (+0.0..+1.2), the income at turn 100 +0.30
  (+0.04..+0.58), at turn 200 +0.48, the gold earned by turn 200 +53 (+21..+84). `rival1`'s local profile predicted
  +0.36 of income and +0.50 mines, the mirror +0.76 and +0.37: the arena is R1's. The gold buys +0.3 knight releases a
  game and no more damage to the enemy queen (+0.4, −2.0..+2.7); our income at turn 100 is 3.2 against the opponents'
  5.1. The errands add no walking turns (their mines lie within 400; v15 walks to rebuild its exhausted mines as much).
- **The cover and the HP:** the episodes begun on a walk did not rise (−0.16 a game, HP +0.3): the errands are not
  caught on the way. Those begun on a mine site rose +0.17 (+0.05..+0.29) and cost no more. The share of the contact
  turns under four own towers or more fell 27.1 % → 21.7 % (−5.4, −10.4..−0.2), as the mirror predicted (−5.2) and
  `rival1`, `rival` and `field` did not (0.0, −1.4, −3.5); 1.6 turns a game moved from under four to under two or fewer,
  the cost of a turn under a given cover unchanged. HP to knights on turns 50-199 10.4 → 13.6 (+3.2, −0.2..+6.6; local
  +0.1..+0.5), the deaths 16.3 % → 19.3 % (+3.0, −4.1..+8.9); v16's placements lose 17.5, 10.6 and 12.8, v15's 9.0, 8.7
  and 13.4: upload 1 carries the rise. The first wave costs the same (8.1); the opponents released fewer waves (10.9
  against 11.6) and earned less gold.
- **The results:** 161 won of 270 against 175, against a stronger field (medians 21.07 and 20.16; 136 games at 20-22
  against 76). At the rating model (scale 2.89) both versions are at expectation (+0.4 and −0.0 SD); v16's field at
  v15's rating expects 162.3 wins, v16 won 161. Below 17 both are short (−2.9 and −2.1 SD), as every version since v12.
- **Openings recorded, no decision:** the hold's spot after an errand (evaluated from the mine, not the tower she
  left) or the errand's upgrades ended sooner, judged on the mirror; more sites within reach for the 16.1 dead top-ups
  a game that remain with no knight within 500; the first wave and the no-line turns still hold two thirds of the
  knights' damage.
- Records: `docs/arena-uploads.md` (the v16 verdict's section), STATUS (the selected version, the next step, Waiting
  on the user), PLAN (the item closed; the candidate opened), `docs/local-screen.md` (v16's row), SUMMARY (Сейчас, an
  entry), the study's README, `probe.sh`, `measure.py`, `measure.txt`, `footprint.py`, `footprint.txt`.

## 2026-11-14 — The flags v16 does not use retired from `current` and the artifact (99,945 → 82,190 characters)

The user's decision ("Влей. Потом убери все флаги которые не использует 16. И потом 1й кандидат"), after v16's selection.
- **The code** (`docs/data/exp-2026-11-14-retire-flags/README.md` lists what left): 26 of the 60 parameters and their
  branches, APPROACH with `ApproachPlanner` (its helpers for the route planner moved into `RoutePlanner`), UNSTICK,
  INCOME_LATE with its safety conditions, UPGRADE, WAVE_TOWERS, TOPUP_FROM, WAVE_TOWER_HP, the giants and archers,
  GIANT_GUARD, RELEASE_NEAR, DEFENCE_FWD, STAND_REACH, KITE's first rule with KITE_COVER, KITE_MAX, KITE_OVERLAP,
  LADDER_CLEAR_MAX, OVERLAP_FIRST, OVERLAP_TOUCH, PUMP_LOW, CLEAR_HP, CLEAR_TOUCH, SITE_COVER, SEED and DEBUG. ROUTE stays
  (0 is the straight BUILD walk the planner's tests compare with); the on-switches TRAIN_SYNC, SAFE_LADDER and
  IDLE_OVERLAP stay. `current` has its own `cr.bot.current.Params` (25 fields, shipped with `cr/bot/current`); v01-v16 keep
  the shared `cr.bot.Params` with every flag's history; a frozen copy from v17 on carries `Params` into its package
  (`tools/freeze.py`: `frozen_params`, the snapshot from the fields of `Params.java`, `BotFactory` cases on the version's
  own class with `BotFactory.params(version)`, the chain test through `BotFactoryTest.restricted` and `OWN_PARAMS`; 9 unit
  tests, a dry run for a hypothetical v17). `LocalGames` offers one UI flag, ROUTE.
- **The tests:** the version chain `current?...` reaches back to v08 (`MainBotTest`; v01-v07 are their frozen classes);
  the tests of the retired flags, `ApproachPlannerTest` and UNSTICK's fixtures left; the kept `StrategyParamsTest` cases
  use ROUTE=0 for the straight walk and the kiting as always on (a flight expectation becomes "the kiting step or the
  flight"); `StallScanTest` compares ROUTE=0 with ROUTE=1 (the wedge stall is 15 turns with the kiting on, 17 in the
  audit); `CGRunnerTest` expects no detour with ROUTE=0; `CgAttributeTest.anArtifactOfTodaysSourcesIsToldByItsMarker`
  runs again, on two of v16's Gold games with `ROUTE=1` spelled out (the main checkout has the replays). 159 tests, 0
  failed, 4 skipped in the worktree.
- **Identity:** `current` at its defaults repeats v16's mirror game for game on 100 and on 2000 development maps
  (1 + 397 k; 4000 games, 0 differ, no error, timeout, extra line or slow turn).
- **The artifact:** `./gradlew submit` 82,190 characters of 100,000 (build `f549127b`, config `ddbfa5d3`, sha256
  `f3dc1168…`), 12 files; `playsAs -Pas=v16` 6 of 6; `procCheck` 30 maps each against v01 and `boss`: 60/60 identical to
  current, 60 wins, 0 timeouts, max first turn 190.7 ms, later 3.5 ms. Not uploaded: v16's `5fe1d7c2` is on the arena and
  this build plays its games; the next candidate's artifact is the first with the slim code. Raw files
  `replays/bench/exp-2026-11-14-retire-flags/` (the worktree and the main checkout).
- Records: STATUS (the next step, the champion's bullet, Waiting on the user), PLAN (the item closed), SUMMARY (Сейчас, an
  entry), BOTS (the `current` row, the flags table with the retired rows marked †), `.ai/project.md` (the sources row, the
  `serve` row's flags, the `submit` row's sizes; synced), `docs/visualizer.md` (one flag), `docs/bot-architecture.html`
  (the state, the pseudocode, the files table, the retired rules' section).

## 2026-11-14 — The first candidate after v16: the hold at her tower against the first wave, refuted on the development seeds (`docs/data/exp-2026-11-14-first-wave-hold/`)
The user's "И потом 1й кандидат" after the retirement; the proposal was a first-wave candidate from a study of the traced games.
- **The study** (`docs/data/study-2026-11-14-first-wave/`: `wave.py` → `wave.txt`, `walks.py` → `walks.txt`, on the probe files of
  the v16 measurement; 540 Gold games of v15 and v16, no bot code changed): our queen loses 8.1 HP to knights by turn 50 (the
  opponents' queens 14.9); the games with 0-4 HP by then are won in 76 %, with 25 or more in 22 %. The first contact comes at
  turn 26 (median); with one own tower standing (197 games) it costs 13.0 HP and the game is won in 50 %, with two (306) 5.7
  and 68 %; the second tower three or more turns before the contact 5.6 HP and 69 % won, three or more after 14.9 and 48 %.
  Section 9: the 162 contacts met "walking" are the defence rule's walk to the second tower after the contact (153 of the 197
  one-tower games, the site 215 away); on the 7.3 turns between her first tower (turn 14) and the contact (turn 23) she tops
  that tower up on 5.4 (the pump to 700) and walks to the second tower's site on 1.5; income 3 or more in 98 %, gold 39. With two
  towers the first stands at 12.5 and the contact comes at 27: 14 turns, enough for 8.8 top-ups and the second tower (23). The
  enemy's release from under 900 away (205 games) costs 12.0 HP, from 1300 or more 4.5. The opponents' queens do not kite as
  we do (1.43 HP a turn standing, 0.89 kiting; ours 0.97 and 0.53). This is the pattern of the study of 2026-11-08 that
  `WAVE_TOWER_HP` addressed on 2026-11-09 (level at 500 and 600).
- **The flags** (`cr.bot.current.Params`, off by default, `current` as v16): `WAVE_HOLD=R` with `WAVE_HOLD_TOWERS` (1) —
  `LADDER_CLEAR`'s hold also while the first-wave window is open or with fewer than two own towers (at least `WAVE_HOLD_TOWERS`
  standing, an enemy knight within R, none within `THREAT_RANGE`); `WAVE_KITE=D` — the kiting from D instead of 250 inside the
  window. The unit test `StrategyParamsTest.waveHoldKeepsTheQueenAtHerFirstTowerInTheWindow`; `BotFactoryTest` pinned the live
  defaults as v16's with the new flags at their off values. The hypothesis and the bar were written before the comparisons
  (the README).
- **The development sweep** (`sweep.sh`; seeds 1 + 397 k, k < 500, both seats, 1,000 games a cell; v16's controls: the mirror
  0.500, `rival1` 0.598, `rival` 0.903, `field` 0.985): `WAVE_HOLD=500` S 0.3395 (0.3139..0.3651) against v16, `rival1` −8.4 pp,
  `rival` −5.5, `field` −0.6; `WAVE_HOLD=400` 0.4020, −4.75 / −2.15 / −0.3; `WAVE_HOLD=700` 0.2765, −17.05 / −9.85 / −0.7;
  `WAVE_HOLD=500,WAVE_HOLD_TOWERS=2` 0.4975 (0.4880..0.5070), 59 maps changed (12 %), −0.05 / 0.0 / 0.0; `WAVE_KITE=350` 0.4080,
  −5.9 / −2.7 / +0.65; `WAVE_KITE=400` 0.3640, −7.95 / −2.85 / +0.45; `WAVE_HOLD=500,WAVE_KITE=350` 0.3685, −9.15 / −4.85 / +0.75.
  No arm passes bar 1 (the lower bound above 0.50) and every arm but the two-tower hold fails bar 2 against `rival1` and `rival`.
  The only failures are 10 slow turns in 28,000 games (3 against `rival` for `WAVE_HOLD=700`, 7 against `field` for
  `WAVE_KITE=400`; the scheduler's at 8 threads), not repeated since the arms fail on S.
- **The mechanism** (`profile.sh` with `OPPS="v16 rival1"`, 200 maps, both seats; `measures.py` → `measures.txt`), `WAVE_HOLD=500`
  beside v16: in the mirror the HP by turn 50 4.4 → 8.7, the first contact met with one tower 45 → 78 % and walking 32 → 78 %, the
  second tower at 26 instead of 23, 8.1 top-ups of the first tower before the contact instead of 6.9, deaths by turn 50 0.2 → 1.0 %,
  deaths 1.8 → 3.2 %, the mines, the income and the towers at 50 and 100 unchanged; against `rival1` 8.2 → 14.2 HP, one tower
  35 → 63 %, walking 22 → 63 %, deaths 11.8 → 15.2 %. The hold removes the walk that put the second tower up before the contact
  and leaves it to the defence rule under the knights: the very state the study measured as the costly one. v16's first wave
  against `rival1` is the arena's (8.2 HP by turn 50 against 8.1); the mirror's is half (4.4, waves from farther away).
- **Verdict and decision:** the hypothesis is refuted on the development seeds; no arm goes to the P2 screen; no screen block was
  used (10 stays the next). The walk to the second tower inside the window is the right move and must not be gated; the kiting
  from farther out loses on its own. The flags left `current` the same day (the retirement's rule); their code and test are
  `docs/data/exp-2026-11-14-first-wave-hold/flags.patch` (`git apply` over the retirement's tree re-creates the swept bot);
  `current` plays as v16 again (`MainBotTest` 9, `StrategyParamsTest` 17, `BotFactoryTest` 7: 33 tests, 0 failed). Left of the
  line: the first tower's pump capped by the knights' distance (within 800-1,000) instead of the whole window — a part of
  `WAVE_TOWER_HP`'s reach, so level is the expectation. Raw files `replays/bench/exp-2026-11-14-first-wave-hold/` (`dev-1/`,
  `profiles/`; 127 MB, the worktree and the main checkout).
- Records: STATUS (the next step, the stale `SITE_COVER` line and the next blocks, Waiting on the user), PLAN (an item), SUMMARY
  (Сейчас, an entry), the study's and the experiment's READMEs.

## 2026-11-14 — The next step after v16: five readers, three designs, three refutations; the arena replay proxy proposed (`docs/data/study-2026-11-14-next-step/`)
The user's "А выбери следующий шаг для улучшения стратегии бота" after the first-wave hold was refuted. No bot code changed, no
game played, no P2 block used; revision d145ca7, clean.
- **Method:** a 12-agent workflow (`workflow.js`, run `wf_99499d3c-342`; 2.8 M subagent tokens, 54 min): readers of the loss
  anatomy, the economy and offence, the experiment history, the code and the strong players on the ArenaProbe files of v16's and
  v15's 270 Gold placement games each; three designers (the largest detectable gain, the cleanest transferable pass, structural or
  measurement first); one skeptic per primary with its own scripts; a synthesizer. Return values `workflow-result.json`, scripts
  and outputs `agents/<label>/`. Checked here: `price.py` → `price.txt` (534 games): an HP our queen loses to knights before turn
  50 costs −0.0925 logit (SE 0.0128; −0.267 rating points at Gold's 2.89), an HP our knights take off theirs +0.0262 (+0.076), at
  equal opponent rating — the agents' −0.262 / +0.075.
- **Findings:** a flip is worth 0.049 points, so M = 2.46 needs about 50 flips in 270 games; v16's losses are 37 deaths after an
  economic blowout (at most 1.8 points), 33 races lost in the first 50 turns (1.6), 24 late-bleed races (1.2); halving every
  phase's deficit flips about 41 games (2.0). At equal rating our income does not predict a win (z +1.4; −1.1 in races). The
  history: the transferred uploads beat their predictions (+2.81 against +1.37), the rest fell short (+0.08 against +0.63); v14-v16
  predicted +1.65 together and gave +0.18 (z −1.3, too small to resolve); no local gate ranks the five Gold steps (field Δ −0.24,
  R0 +0.04, R1 +0.24), arena HP saved does (+0.63). `Rules` ships unused in the artifact; `play()` uses 8.7 of 50 ms.
- **Designs and refutations:** all three designers chose `FIRST_FORWARD` (our first knight barracks at 25-40 % of the diagonal; the
  natural experiment +0.35 logit per 100 units nearer the enemy corner). All three skeptics found the association carried by the
  site's lateral offset from the diagonal (−0.459 ± 0.103 per 100, replicated on v11-v14), not by forwardness (−0.021 ± 0.148,
  −0.03 ± 0.16, +0.055 ± 0.203 per 0.1 of the diagonal); forward sites raise HP dealt and HP taken together; F30 lies outside every
  observed game; corrected −0.1..+0.4 points, while the panel would likely pass it (the v10 pattern). Refuted twice, weakened once.
- **Recommendation (the synthesizer's, checked against the code):** an arena replay proxy, `cgCounter` — `Follow.follow` with the
  bot's command resolved for our seat against the recorded opponent, on about 1,350 Gold scripts of v11-v16, judged on the HP our
  queen loses before turn 50-75; validated first on the arena's own steps (V1 identity, V2 divergence under 20 % by turn 50 with an
  exposure bound of 17-18 %, V3 v12 − v11 ≤ −2.5 HP on turns 0-49, V4 v15 − v14 and v16 − v15 within ± 1 HP), then the judge of the
  first candidate, `KITE_SIM` (the kiting step by a short `Rules` rollout). If V3/V4 fail, `KITE_SIM` goes to the panel alone. No
  candidate on the table is expected to clear M on its own.
- Records: the study's README, STATUS (the next step, Waiting on the user), PLAN (an item), SUMMARY (Сейчас, an entry).

## 2026-11-14 — The arena replay proxy (`cgCounter`) built and validated on the v11-v16 Gold steps (`docs/data/study-2026-11-14-replay-proxy/`)
The user's "Да, строй прокси" on the proposal of the next-step study. The bar (V1-V4 and the decision table) was written into
the study's README before any counterfactual run; revision d145ca7 with the next-step records uncommitted.
- **Code:** `cr.referee.Counter` — a recorded game played again with an in-process bot in our seat against the opponent's
  recorded lines, in lockstep with a baseline that resolves the record for both seats; the divergence is the first turn the
  opponent's gold, structures (type, barracks type, training, progress, mine rate, tower HP) or warnings differ from the
  baseline's; our queen's HP to knights and towers by phase with ArenaProbe's definitions, contact turns, the first contact and
  the towers then, the first release, the opponent's HP loss (biased). `cr.tools.CgCounter` with the Gradle task `cgCounter`
  (the commands table of `.ai/project.md`; synchronized, kit f4a5bd6 unchanged). `cr.referee.CounterTest` (5). The whole suite:
  164 tests, 0 failures, 4 skipped (they need the main checkout's replays).
- **The run:** six versions on every Gold game of v11-v16 (1,384 files; 1,368 scripts, 16 removals skipped, every script
  validated to its end), 80 s at 8 threads; `matrix.csv` sha256 `76aaa8cc…` (`replays/study/replay-proxy-2026-11-14/`).
  The first run stopped on the Gold boss's game (no pseudo); the opponent is named by its agent id since.
- **V1 identity, pass:** each version on its own scripts: no differing line, no divergence; the HP by turn 50 equals the probe's
  in 266/266 v16 and 302/302 v15 scripts. **V2, H = 75:** v11 / v12 on the v15+v16 scripts diverge by turn 50 in 11.3 / 8.5 %, by
  75 in 19.5 / 16.0 %, by 100 in 32.4 / 29.0 %; v13-v16 on other scripts 5.5 % by 50; the robustness sub-bar misses by 0.12 HP at 75
  (v12 − v11 −5.53 on all, −4.41 undiverged, gap 1.12 against 1.0) and holds at 50 (0.99), a selection on the outcome (v11
  diverges where it suffers most; the pre-divergence sums give −4.50). **V3, pass:** v12 − v11 on turns 0-49 −4.63
  (−5.57..−3.68) on the v11+v12 scripts, −5.53 (−6.54..−4.52) on the v15+v16 scripts (arena 11.4 → 6.9). **V4, pass:** v15 − v14
  +0.15 (−0.12..+0.42), v16 − v15 0.00.
- **Information:** the five steps on turns 0-49 (−5.03, −0.24, −0.02, +0.15, 0.00 HP) against the arena performance steps:
  Pearson −0.92; on turns 0-99 (past H) −4.38, −2.27, −0.44, −0.03, +0.14, Pearson −0.99, about 0.67 rating points per HP saved.
  v13's rule shows on turns 50-99 (−2.03 HP, −1.95 contact turns). A step between close versions is resolved to ± 0.1-0.3 HP.
- **Verdict:** valid for the turns before H, judged strictly at H = 50 with 50-74 as context. PV7 (the proxy as a P2 check) is the
  user's decision; the first candidate judged on it is `KITE_SIM`. Records: the study's README, `.ai/project.md` (a command row),
  STATUS, PLAN, SUMMARY.

## 2026-11-14 — `KITE_SIM=3`, the kiting step chosen by a rollout through `Rules`, passes the P2 screen on screen-pv3 block 10 (`docs/data/exp-2026-11-14-kite-sim/`)
The user's "Да, KITE_SIM", the first candidate judged on the replay proxy. The hypothesis and the bar were written into the
README before any comparison run; the design was amended before the sweep after timing probes (recorded there).
- **Code:** `cr.bot.current.Params` `KITE_SIM` (0 off), `KITE_SIM_W` (100), `KITE_SIM_PLAN` (0), `KITE_SIM_TOP` (8);
  `MainBot.kiteSim` (the headings passing v08's binding, ranked by v08's static score, the best `KITE_SIM_TOP` and standing
  played out for H turns by `Rules` with the players at their global seats, units and spawns beyond 100·H + 200 left out;
  under 15 ms left at the start, v08's step) and `MainBot.toGlobal`. Tests: `StrategyParamsTest`
  `kiteSimPlaysThePlansOutOnBothSeats` and `toGlobalTurnsASeatOneViewBackIntoTheRefereesState` (120 turns of a local game, both
  seats: the relabelled view equals the referee's state); `BotFactoryTest` pins the new flags off. `cgCounter` takes
  multi-parameter specs joined by ';' and writes the covered contact turns (`cc*`). The whole suite: 166 tests, 0 failures, 4
  skipped (the main checkout's replays).
- **Timing probes:** all 24 headings played out cost up to 17 ms a turn on one thread and 18-59 slow turns at 8 threads; a
  time check inside the loop made 8 and 2 threads play differently. With the top 8, the reach cut and the entry check only,
  the play is the same at 8 and 2 threads, 0 slow turns at 2 threads.
- **Development sweep** (seeds 1 + 397 k, k < 500, both seats): `KITE_SIM=3` S 0.5765 (0.5487..0.6043) against v16, rival1
  +7.55 pp, rival +3.45, field +0.40; `=5` 0.5340, +5.85 / +3.75 / +0.85; the plan-1 arms 0.4740 and 0.4310 (fail). Deaths
  against `rival1` 17.1 → 10.4 %. **Proxy** (1,368 Gold scripts): `KITE_SIM=3` −1.12 HP to knights on turns 0-49 (−1.34..−0.90),
  −1.79 on 0-99, the covered share of contact turns unchanged (99.9 %), divergence 7.9 % by turn 50. G0 by repeats at 2 threads
  (3,000 games alike, no slow turn); `legScan` max `play()` 17.5 ms; the artifact 87,385 characters with the flags.
- **P2 screen, block 10** (reserved first): G1 S 0.5551 (0.5412..0.5691), 1,974 of 2,000 maps changed; G2 boss +0.0020; G4
  field +0.0049 (+0.0013..+0.0085); G5 rival1 +0.0621 (+0.0459..+0.0784); G0 by repeats at 2 threads (12,000 games alike, no
  slow turn, 23.9 ms at most); G3 skipped. One arm on the block: the screen is the evaluation. **The local champion by P2**;
  S < 0.60. `procCheck -Pparams=KITE_SIM=3` against v01 and `boss` (30 maps each, informational): 120/120, sameAsCurrent
  120/120, later turns at most 10.5 ms in a fresh JVM.
- Raw files `replays/bench/exp-2026-11-14-kite-sim/` (21 MB; the worktree and the main checkout) and
  `replays/study/replay-proxy-2026-11-14/kite-sim.csv`. Records: the README, the seed ledger (block 10), STATUS, PLAN, SUMMARY.
  The default and the freeze (v17) are the user's decisions.

## 2026-11-14 — Freeze v17: v16 with the kiting step chosen by a 3-turn rollout through Rules (the 8 headings best by v08's static score and standing still played out with the knights moving and the towers firing; v08's binding kept) (KITE_SIM=3); frozen by `tools/freeze.py`

The user's decision. `tools/freeze.py v17 "KITE_SIM=3" --block 10` (experiment docs/data/exp-2026-11-14-kite-sim): the
  defaults in `cr.bot.current.Params`, the copy `cr.bot.v17` (GreedyBot, RoutePlanner, Params, the diff against
  `current` that every frozen copy has), `versions/v17.properties` (the fields of the new Params with their defaults;
  v16's chain through restricted()), `BotFactory`, `LocalGames` with the visualizer's fallback and docs, the version
  ranges of `.ai/project.md`, the version-chain tests (`withDefaultsCurrentPlaysAsV17`, v16's test renamed, the old
  values appended to the older parameter strings, the chain in `BotFactoryTest`, `LocalGamesTest`). the targeted tests
  pass. current at its defaults repeats v17's mirror game for game on the 100 development maps 1 + 397 k (0 of 200
  games differ). `./gradlew submit`: 87385 characters of 100000, build `d2f5c0b0`, config `a55918b1`, sha256
  `80e4081dd126702e98041de73c1860301136519c581170f9c20813f46cfd7807`; procCheck against v01 on 30 maps: 60/60
  identical to current, 60 wins, 0 timeouts, max first turn 363.7 ms, later 12.1 ms; playsAs v17: 6 of 6 games the
  same, told from 17 other versions. The kept copy
  `C:/Disk_D/Programming/CG/cg-contest-code-royale/artifacts/80e4081d/Player.java`.
- **After the freeze (the same day, uncommitted):** the freeze's first run stopped at the targeted tests in 0.1 s: from Python,
  `cmd /c gradlew.bat` did not find the wrapper (the agent shell sets `NoDefaultCurrentDirectoryInExePath`); `tools/freeze.py`
  now calls the wrapper by its absolute path. Its dry run also showed the chain test would fail on parameters added since
  v16 and left at their defaults (`KITE_SIM_W`, `KITE_SIM_PLAN`, `KITE_SIM_TOP`): `factory_test` now gives every live key the
  previous snapshot lacks its value from before the freeze (a unit test added; 9 tests pass). The written files were restored
  to the state before the freeze and the second run went through (91 s). Before it, `StrategyParamsTest`'s two kiting tests
  were pinned to v08's step (`KITE_SIM=0`). The whole suite in the main checkout after the fast-forward: 167 tests, 2
  failures, both in tests the worktree skips: `StallScanTest.routeEndsTheAuditsStalls` (the ROUTE=0 audit game at today's
  defaults: v17's rollout changes it, 26 stall turns where v08's kiting gave 15; now pinned to `KITE_SIM=0`) and
  `CgAttributeTest.anArtifactOfTodaysSourcesIsToldByItsMarker` (today's sources no longer play as v16: the artifact now spells
  out `KITE_SIM=0`; and its pattern expected a line break where `cgAttribute` prints `; marker 0e8c725c`, a defect since
  d145ca7 hidden by the skip in worktrees). With two of v16's games copied into the worktree's `replays/`: 167 tests, 0
  failures, 2 skipped; the tools' tests 80 of 80. The freeze commit's attribution line is the tool's fixed text.


## 2026-11-14 — v17's three Gold uploads: 22.49, 22.84 and 23.84; P1 against v16: not clearly worse, v17 selected

The user pasted `80e4081d` three times that evening ("Прогнал 3 загрузки"); `python -B -I tools/arena.py follow v17
--selected v16` ran in the main checkout before each paste (logs `replays/arena/v17/gold/upload-0{1,2,3}/checks/arena.log`;
the first run's lines before the registration are in v16 upload 3's log). Master was at 57e1dd6 (the freeze f415b14 and
its follow-up, merged that afternoon).
- **Upload 1 (agent 6882833, submission 41715144):** at 20:16:21 the tool found the file by its play
  (`artifacts/80e4081d/Player.java` plays as v17 in 6 of 6 games, told from each of the 17 other versions; the main
  checkout's `build/submit/Player.java` was v16's `5fe1d7c2`, rejected), saved v16 upload 3 (the same 90 games, 54 won)
  and named the kept copy at 20:16:28. The paste at 20:18:08; the agent on the leaderboard at 20:18:39 at 11 %,
  registered at 20:18:45 on game 921605829's marker `d2f5c0b0`. Complete at 20:42:45: 22.49, rank 13/349 (global 136);
  90 games, 62 won (seat 0 36 of 49, seat 1 26 of 41); opponents' median 20.45 (73 players; 22 and up 4 of 8, 20-22 27
  of 42, 17-20 17 of 24, below 17 14 of 16); 60 games at turn 250 (16 lost races, 10 within 10 HP), 30 before it (18
  kills, 12 deaths); no removal, no equal score; SAME 90/90 (19,212 turns). The tool's verdict on one placement: upload
  again (22.49 against v16's 21.66; the early-rollback line 16.74).
- **Upload 2 (agent 6882862, submission 41715301):** the tool saved upload 1 and named the copy at 20:45:26; the paste at
  20:45:57; registered at 20:46:15 at 0 % on game 921613914. Complete at 21:09:15: 22.84, rank 11/349 (global 134); 90
  games, 56 won (seat 0 32 of 47, seat 1 24 of 43); opponents' median 22.00 (50 players; 22 and up 24 of 45, 20-22 11
  of 20, 17-20 13 of 17, below 17 8 of 8), the strongest field of the three; 60 at turn 250 (21 lost races, 12 within 10
  HP), 30 before it (17 kills, 13 deaths); the opponent removed in 921618018 (cdurbin, turn 0, we player 0); SAME 90/90
  (19,541 turns). P1 on two placements: mean 22.66 against 21.66 (+1.00 against −2.46), performance +0.65 against −1.29:
  not clearly worse, **v17 selected**; Gold's own M 1.86 on 10 df.
- **Upload 3 (agent 6882887, submission 41715414):** saved upload 2 and named the copy at 21:11:05; the paste at 21:11:11;
  registered at 21:11:33 at 0 % on game 921619649. Complete at 21:37:40: **23.84, rank 5/349** (global 128), the best
  Gold placement so far; 90 games, 60 won (seat 0 36 of 52, seat 1 24 of 38); opponents' median 21.31 (64 players; 22
  and up 21 of 37, 20-22 16 of 24, 17-20 14 of 19, below 17 9 of 10); 68 at turn 250 (19 lost races, 15 within 10 HP),
  22 before it (11 kills, 11 deaths); one equal score, 921623688 (Aiwa, 50:50, we player 1, ranked a loss); the Gold
  boss met once, 921624976 (rated 26.96), lost 83:86 at turn 250 as player 0; SAME 90/90 (20,418 turns).
- **P1 with three placements:** mean 23.06 (SD 0.70) against v16's 21.66, +1.39 against −M −2.46; performance 22.89 ±
  0.43 against 21.89 ± 0.41 at Gold's scale refitted at 3.14 on eighteen uploads, +1.00 ± 0.59 against −2 SE −1.18:
  neither rollback condition holds, **v17 is the selected version**; `80e4081d` is the rollback artifact, the next
  candidate's early-rollback line 18.13. Gold's own M 1.87 on 11 df (pooled SD 0.93); the verdicts keep Bronze's 2.46.
  The gain is not established by P1 (below M; 1.7 SE), but it is the largest step since v13's +1.44, and the replay
  proxy's −1.79 HP on turns 0-99 had been read before the upload as about +1.2 points (an inference on the five Gold
  steps; the mirror's S 0.555 read as about +0.6). One step does not validate the proxy's scale.
- **Against v16's 270 placement games:** 178 won (65.9 %) against 161 (59.6 %), 1.5 SE; against players rated 22 or more
  54 % of 90 against 36 % of 59 (2.3 SE, nominal); 36 deaths (13 %) against 52 (19 %), 1.9 SE; lost races 56 against 57,
  more of them within 10 HP (37 against 28). The ratings of the one artifact (22.27, 22.83, 23.55) agree within their SE.
  Placement speed 24, 23 and 26 minutes.
- **Equal scores:** the twenty-eighth in `docs/rules/inferred.md`, the first since v15's 920032727 with player 0 the
  opponent; player 0 ranked first again, and its 16 saved battle lists give both players position 0.
- **Not done:** what `KITE_SIM` did on the arena (the HP to knights by phase against the proxy's −1.12 / −1.79, the
  covered contact turns, the deaths) is not measured; `docs/PLAN.md` holds it as the proxy's first forward check.
- Records: `docs/arena-uploads.md` (the section), BOTS (three Uploads rows, the v17 version row, the `KITE_SIM` flag row,
  the `current` row, v16's version and artifact rows, the v17 artifact row), STATUS (the next step, the champion, the
  selected version, the candidate judged, the arena entries, the noise and boss lines, the waiting items), SUMMARY
  (Сейчас, an entry), PLAN (the arena item closed, the measurement opened), `docs/local-screen.md` (v17's row),
  `docs/rules/inferred.md` (twenty-eight equal scores), `docs/bot-architecture.html` (now v17's page: the kiting
  rollout in the lead, the flow, the pseudocode, the kiting section and the gaps; the status sentences and the version
  table); the registry, manifests and placement snapshots as `tools/arena.py follow` wrote them in the main checkout,
  copied into the worktree.

## 2026-11-15 — What the kiting rollout did on the arena: the replay proxy's first forward check (`docs/data/study-2026-11-14-v17-kiting/`)

The user's "Да, замерь" after v17's selection. The predictions and their reading rules were written into the study's
README before any trace of v17's games was opened (the placement scores, wins and deaths had been seen for the upload
records): the proxy's −1.12 ± 0.22 HP to knights on turns 0-49 (all 1,368 Gold scripts of v11-v16) and −1.35 ± 0.58 on v16's
own 266 scripts, −1.79 and −2.15 on 0-99.
- **Data** (`probe.sh`, 2026-11-14 22:16-22:27): the v13 study's `ArenaProbe` on the 270 placement games of each version
  (v16's run repeats the v16 study's files byte for byte); `cgAttribute -Pbot=v16` on v17's games; `cgCounter` with v16
  and v17 on the 540 scripts (535 run, 5 referee removals skipped); the probe on local games of v17 and v16 against v16,
  `rival1`, `rival` and `field` (200 maps 1 + 397 k). Study probes: `AnswerProbe`, `LocalProxyProbe`, `ReferenceProbe`,
  `PriceProbe`. No bot code changed, no P2 block used.
- **Round 1** (a workflow: three analysts, a verifier each, a critic; all 33 headline claims recomputed and confirmed).
  Check 1, the raw step: −0.99 (−2.43..+0.42) on turns 0-49, consistent with the proxy, direction not shown; −1.85
  (−3.67..−0.08) on 0-99, consistent and direction shown by the README's game-level rule. Check 2, adjusted for the first
  wave, the rating, the starting HP and the seat: −0.73 and −1.49, consistent, direction not shown. Check 3, the half-real
  step: −2.02 ± 0.57 on v17's 269 scripts, −1.35 ± 0.58 on v16's (the prediction's own row repeated). Check 4: V1 holds on
  all 535 new scripts; the probe's and the proxy's kd agree on all 3,745 game-phases. Check 5, the cover tripwire: −0.03
  points, passes. Check 6: v16 would command otherwise on 10,626 turns (18 %) in 265 games, all contact turns; the HP a
  contact turn on 0-99 −0.066 (−0.132..−0.003). Check 7: deaths 19.3 → 13.3 %, wins 59.6 → 65.9 %, both intervals at zero.
  Check 8, local, kd 0-49: v16 −0.69, `rival1` −1.50, `rival` −0.62, `field` −0.37. The critic's five major points: no
  reference for v17's scripts, the field split not unique, the placement level unexamined, the home-script bias untested,
  the rating model's SD wording.
- **Round 2** (four analysts, verifiers for three; all 34 checks confirmed, and their objections tightened the readings
  below). The local truth (`bias.txt`): the true local step on turns 0-49 is
  −0.79 ± 0.21 (pooled); the proxy's third-party prediction from v15's games errs −0.02 ± 0.02, the two half-real halves
  +0.01 ± 0.03 and −0.02 ± 0.02, their mean −0.00 ± 0.02, from v11's games +0.00 ± 0.04; no error exceeds 0.06 against one
  opponent (intervals to ±0.09); on contact turns the halves carry opposite home biases (+0.27, −0.34) that the mean removes,
  and the arena's halves differ the same way, with an interval at zero. The 50 ms local traces are the true games (3,200 of 3,200; 6,400 identity runs exact). On the arena the
  symmetric mean −1.69 (−2.12..−1.28) exceeds the prediction by −0.57 (−0.98..−0.19 with the shared v16 games resampled
  together) where the local test expects +0.01; the excess comes from v17's own scripts (−0.96 against the older third
  party, bot v16 losing 1.80 HP more there), not from v16's (−0.29, −0.90..+0.36), while both placements' opponents released
  their first waves alike: a difference of v17's opponents or a players' home-script bias, not told apart. The matched reference from pre-contact features (`reference.txt`; R² 0.03-0.11): −1.17 ± 0.32 by
  the lead rule (z −2.56), −1.43..−1.65 with the era trend (z −0.96..−1.48). Robustness (`robustness.txt`): permutation
  over the six placements p 0.20 (kd 0-49), 0.15 (kd 0-99), 0.05 (the floor) for the deaths, the wins, the game's HP and
  the HP an episode; the two-level bootstrap loses check 1's direction on 0-99; the 0-99 bound is off zero in 17 of 20
  seeds; common opponents: kd 0-49 −0.88 (−3.27..+1.42), deaths −10.5 (−19.6..−2.0); no reaction of the opponents visible
  after the first wave (wide intervals, two different fields); 13 measures, no multiplicity correction; the performance step +1.00 ± 0.59 against the expected +1.2 (z −0.34). Prices (`price.txt`, no verifier,
  five self-checks with 0 mismatches): +0.018 HP a decision on the turn, +0.197 over three turns; v17 ends 5 nearer the
  knights after one turn and 9 farther after three.
- **Reading** (the README's section 6, for the user's PV7 decision): the proxy's mechanics are exact and, against bots,
  so is every estimate it makes of this step; its forward prediction had the right sign and rating size; on v16's scripts,
  the ones available before an upload, its step matched the prediction, and on v17's own it is larger for a reason this
  study cannot tell. Not shown by one step: the scale at the placement level, players'
  reactions, the deaths, candidates that change the opponents' early game.
- **The overnight stall:** I requested keep-awake with `until: "session_idle"` and ended the turn at 23:24 with round 2
  running; Modern Standby began at 23:29 (System log 506/507/172), the agents' API requests hung while the network was off
  in standby, and on each wake the runtime restarted the stalled agents from scratch (the reference analyst three times,
  local truth and robustness twice; the three verifiers hung 03:02-10:34 until the user woke the laptop and asked why the
  verifiers looked stuck). Nothing depends on time; the reference probe's and the price probe's reruns were byte-identical to
  their first runs. The lesson is in the memory note on Modern Standby: a background workflow does not hold the session.
- Records: the study's README (predictions, data, findings, limits), `docs/arena-uploads.md` (v17's section), STATUS (the
  next step, the selected version, PV7's evidence), SUMMARY (Сейчас, an entry), PLAN (the item closed),
  `docs/local-screen.md` (v17's row), `docs/bot-architecture.html` (the kiting section's caption).

## 2026-11-15 — PV7: the arena replay proxy joins P2 as gate G6 (`docs/data/pv7-2026-11-15/`)

The user's "Да, оформи PV7" on the proposal of the v17 study's section 6: read the candidate on the selected version's
Gold games, take the older scripts as context, and use the candidate's own later games as a check, not as the measure.
- **The rule** (`docs/local-screen.md`: PV7, the gate G6, the targeted fix, the upload recommendation, records, commands;
  `.ai/project.md`, synchronized with kit f4a5bd6 unchanged):
  - G6 runs the proxy on the selected version's Gold games, paired by script: the candidate's HP lost to knights on turns
    0-49 at most 0.5 above the control's (the mean), and the covered share of contact turns on 0-99 at most 2 points below;
  - G6 is not read when the opponent's script diverges before turn 50 in 20 % of the scripts or more (V2's bar); the panel
    and the arena then judge, and the record says so;
  - after each upload, the forward check runs the same comparison on the candidate's own games; it agrees when the two
    95 % intervals overlap, otherwise PV7 is reviewed before the next decision;
  - arms are chosen on the older scripts, and G6 reads the selected version's once per candidate (a guard's data, not a
    holdout);
  - targeted fixes pass G6 too; the upload recommendation stays S ≥ 0.60, with G6's expected points beside it as context.
- **The tool:** `tools/proxy_pair.py`, with `gate` and `forward` (exit 0 pass or agrees, 1 fail or contradicts, 2 invalid,
  3 not read). A bot named as the measured version must repeat its record on every script (V1), otherwise the input is
  invalid. Tests: `tools/tests/test_proxy_pair.py`, 10.
- **The limits** (0.5 HP, 2 points, 20 %, the overlap, 100 scripts) were fixed in the tool's defaults before the retro run.
- **The retro check** (`retro.sh`, `table.py`):
  - The proxy study's `matrix.csv` predates the cover columns, so the tool refused it. The proxy was rerun: v11-v17 on every
    Gold game of v11-v17, 1,654 files, 1,637 scripts, 17 removals skipped, 127 s at 8 threads (`retro.csv`, `dea60afd…`).
  - The rerun repeats every earlier row on their common columns: `matrix.csv` 8,208 rows × 64, the v17 study's `proxy.csv`
    1,070 × 71, and `kite-sim.csv`'s v16 and `KITE_SIM=3` rows 2,736 × 71. The `KITE_SIM=3` rows equal v17's.
  - G6 passes all six Gold steps on the then selected version's games: v12 −4.83, v13 −0.22, v14 −0.09, v15 +0.15,
    v16 +0.00, v17 −1.35 HP on turns 0-49.
  - The forward check agrees with each; v17's own games give −2.02 against −1.35, with overlapping intervals.
  - G6's expected points follow the arena's steps: Pearson 0.96, RMS 0.43 points, but the 0.67 points an HP was fitted on
    these steps. Its HP step alone correlates at −0.92.
  - The documented G6 commands, run end to end with `current?KITE_SIM=0` (v17 with the rollout off, which plays as v16)
    against v17: 38 s for both bots on the 1,654 games. G6 fails it, exit 1, at +2.02 (+1.46..+2.59) HP on v17's games;
    on the arena v16 stood 1.00 ± 0.59 below v17 (`demo.txt`).
  - Not shown: a real candidate's failure. No Gold step was rolled back, and the refuted first-wave hold was never run on
    the proxy.
- **The sync** also brought into `AGENTS.md` the version ranges that v17's freeze had written into `.ai/project.md` (the
  run and visualizer rows): `tools/freeze.py` edits that file without resynchronizing.
- **Checks:** the tools' tests, `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`: 90 tests, OK. No Java code
  changed; the Java suite was not run.
- Records: `docs/local-screen.md`, `.ai/project.md` with `AGENTS.md` and the lock, STATUS (the date, PV7, the next step,
  waiting, policies), SUMMARY (Сейчас, an entry), PLAN (the item checked), `docs/bot-architecture.html` (one sentence on
  the policy).
- **After the merge** (commit 4f6f80c; master fast-forwarded):
  - The main checkout reproduced the evidence: 90 tool tests, the kit check, both csv hashes, the seven G6 summaries apart
    from paths, and `table.txt` byte for byte.
  - The six forward summaries differed in one field, the G6 summary's sha256. Git checks the committed JSON out with CRLF
    there (core.autocrlf), while the worktree's files are LF.
  - `tools/proxy_pair.py` now hashes the G6 summary with CRLF read as LF, and a test pins it (the tools' suite: 91 tests,
    OK). The csvs stay out of Git, so their hashes are still of the bytes on disk.
  - The committed forward summaries were written from LF files and keep their hashes. A rerun in the worktree repeats all
    six byte for byte, and a rerun on the main checkout's CRLF summaries differs only in the path.

## 2026-11-15 — The next candidate after v17: the second tower before the first wave (`docs/data/study-2026-11-15-next-candidate/`)

The user's "Выбери следующего кандидата для улучшения стратегии бота". No bot code changed, no P2 block used; v17's own
269 Gold games (G6's scripts) were read by no candidate arm.
- **The proxy scan** (`scan/proxy-scan.txt`; `cgCounter` on the 1,368 Gold scripts of v11-v16): 45 one-at-a-time changes of
  v17's parameters (633 s) and 13 arms of the retired first-wave flags on the frozen v16, which still accepts them (141 s).
  The HP before turn 50 answers to the opening's tempo: `INCOME_TARGET=2` −0.89 ± 0.19, `TOWER_HP=500` −0.94 on 0-49 with
  +0.44 back on 50-99, `KITE_SIM_TOP=24` −0.55; 30 arms within ± 0.3. On v16: `WAVE_TOWER_HP=500` −1.20 ± 0.26 on 0-49 and
  −1.34 on 0-99 (400: −1.46 and −1.64), `INCOME_TARGET=2` −1.15, both −2.21 and −2.54; all of the cap's saving in the 536
  scripts the control meets with one tower (−3.13 ± 0.52; +0.04 with two), in every era, the same on undiverged scripts.
- **The local pilot** (`scan/sweep-v16.txt`, `scan/sweep-v17.txt`; 500 development maps, the mirror, `rival1`, `field`):
  `v16?WAVE_TOWER_HP=500` S 0.5665 (0.5373..0.5957) against v16, `rival1` +1.6 pp, `field` −0.4 pp (over v12 on 2026-11-09:
  0.5025); 400: 0.5585; with `INCOME_TARGET=2` 0.5835; `current?INCOME_TARGET=2` 0.5325 (0.5191..0.5459) against v17. A
  lower threshold for every tower loses (`current?TOWER_HP=500` 0.4525, `rival1` −9.6 pp); `KITE_SIM_TOP=24` is level
  (0.5020). Slow turns in the reports are not judged: the workflow's agents ran beside the series.
- **The workflow** (`workflow.js`, run `wf_f7b2c3bc-fc0`, 12 agents, 5.6 M subagent tokens; two pauses at the usage limit):
  five readers, three designers by domain, a skeptic each, a synthesizer. v17's 92 losses: 56 races (38 open before turn
  50; 28 lost by 5 HP or less) and 36 deaths (23 with enemy giants). The first contact comes with one own tower in 105 of
  270 games: 11.48 ± 0.82 HP by turn 50 and 53.3 % won, against 4.44 and 73.1 % with two (`scan/cls.txt`, the
  orchestrator's check). Two designers reached this class independently; the skeptics weakened the size (+0.3..+0.45
  points: the proxy reads the locally refuted relatives of the cap as gains too, so its slope is an upper bound for a
  lever that trades tower HP) and left the mechanism standing. Beyond the proxy no opening is sized above about 0.4 points.
- **The choice**: the first tower's top-ups end early when the visible wave would arrive before the second tower (the
  wave's ETA against the walk and the build, with an HP floor; `WAVE_LEAD` with `WAVE_TOWER_HP`), the static cap 400/500
  as the reference arm, `MINE_WAIT` (the third mine after the second tower) as its own arm. Expected on v17 (inferred):
  −0.8..−1.2 HP on turns 0-49 on the development scripts, mirror S 0.53-0.56, the arena about +0.45 points (+0.25..+0.8).
  The arms, bars, selection rule and tripwires are the synthesizer's (`workflow-result.json`, `synth`). Runner-up as a
  rider: `TRAIN_END` (+0.15 points). The experiment waits for the user's go-ahead.
- Raw files: `replays/study/next-candidate-2026-11-15/` and `replays/bench/study-2026-11-15-next-candidate/` in the main
  checkout (sha256 in the README). Records: this entry, `docs/STATUS.md` (Next step, Waiting on the user), `docs/PLAN.md`,
  `docs/SUMMARY.md`.

## 2026-11-15 — The second tower before the first wave passes the P2 screen with G6 (`docs/data/exp-2026-11-15-wave-lead/`)

The user's "Да, начинай" on the candidate chosen the same day. The hypothesis, the arms, the bars, the selection rule and
the tripwires were written into the experiment's README before any run on v17's base; v17's own 269 Gold games were read
once, by G6.
- **The flags** (`cr.bot.current.Params`, 0 = off; `current` plays as v17: 0 of 100 development maps changed):
  `WAVE_TOWER_HP=H` (while fewer than two own towers stand and the wave condition holds, the touched tower is topped up
  only below H), `WAVE_LEAD=L` (the wave condition: 0, v16's retired static one; L > 0, the ladder's next target is a
  tower site and the knights' straight-line ETA to it, from the board or from a training barracks, is below the walk plus
  the build plus L turns), `MINE_WAIT=T` (the ladder's third mine waits for turn T and two own towers). Tests:
  `StrategyParamsTest.waveTowerHpEndsTheFirstTowersTopUpsWhileAWaveComes`,
  `waveLeadLeavesTheFirstTowerOnlyWhenTheWaveWouldBeatTheSecond`, `mineWaitPutsTheThirdMineAfterTheSecondTower`.
  `BotFactoryTest`'s chain v16 → v17 took its keys from the live parameter class and broke with the first parameter added
  after a freeze with its own `Params`; it now takes v17's own snapshot's, and `tools/freeze.py` writes the chain that way
  (`tools/tests/test_freeze.py`).
- **The development sweep** (seeds 1 + 397 k, k < 500; against v17, `rival1`, `field`; the proxy on the 1,368 Gold scripts
  of v11-v16): every wave arm beats v17 in the mirror (the static caps 0.5395 and 0.5555, the ETA arms 0.5640-0.5855) and
  saves 1.17-1.53 HP to knights on turns 0-49 on the proxy, as much as on v16's base (the predicted 0.8 overlap with the
  kiting rollout is not there). The ETA form changes fewer maps and scripts than the static cap (76 % against 94 %, 54 %
  against 78 %) and loses more than v17 in 9 % of the scripts against 17 %. `MINE_WAIT=30` alone: 0.5200 (0.5084..0.5316)
  with 10 % of the maps changed, the proxy −0.88 ± 0.19. By the written rule X = `WAVE_LEAD=2,WAVE_TOWER_HP=400`
  (0.5855, the proxy −1.46 ± 0.20), and M passed its own bar, so X+M ran: **0.5930 (0.5662..0.6198)**, the proxy
  **−2.19 ± 0.27** on turns 0-49 and −2.09 on 0-99 (the two rules add up), all of it where v17 meets the wave with one
  tower (−5.19 ± 0.55; two towers −0.26).
- **The arms taken further** (E1, E4 = lead 3, X+M): `rival1` on 2,000 development maps +2.08, +2.67 and +2.89 pp, each
  interval above zero; R0 −0.40, −0.45 and −0.90 pp; `boss` 0; the deaths level (`pool.txt`). The probe (400 games a cell,
  `mech-rival1.txt`, `mech-v17.txt`): first contacts with one own tower 34.7 % → 13.3 %, 11.3 % and 5.0 % against `rival1`
  (45.3 % → 17.7 %, 17.5 %, 9.0 % in the mirror), the second tower 1.2-2.1 turns sooner and before the contact in 87-95 %
  of the games (65 %), the HP by turn 50 −1.35, −1.47 and −2.40; the summed tower HP 3-4 % lower in the mirror and level
  against `rival1`, the HP on turns 100-249 up 0.4-1.3 for E1 and X+M inside its intervals, the gold 2.8 % lower at turn 100
  and 1.2-2.2 % at turn 150 with `MINE_WAIT`. Every bar and tripwire holds for the three; by the selection rule X+M goes.
- **The P2 screen** on screen-pv3 block 11 (reserved in the ledger before the run), `current?WAVE_LEAD=2,WAVE_TOWER_HP=400,MINE_WAIT=30`
  against v17: G1 **S 0.5627 (0.5487..0.5768)**, 1,581 of 2,000 maps changed; G2 `boss` 0.0000; G4 `field` +0.0004
  (−0.0025..+0.0033); G5 `rival1` **+0.0276 (+0.0139..+0.0413)**; G6 on v17's 269 Gold scripts **−2.34 HP (−2.97..−1.71)**
  on turns 0-49 (limit +0.5), the cover 99.93 % against 99.92 %, the opponent diverged by turn 50 in 13.4 % of the
  scripts, the expected points +1.53 as context; G0 by quiet repeats at 2 threads (the same 12,000 games, no slow turn;
  35 slow turns at 8 threads); G3 skipped. **The candidate passes and is the local champion by P2**; S is below the 0.60
  upload recommendation, as v12-v17 were.
- **Checks**: the artifact with the arm's parameters as a process, 30 maps against v01 and against `boss`: 120/120
  identical to `current`, no timeout, later turns at most 11.3 ms (89,719 characters of 100,000; informational, the freeze
  repeats it); `./gradlew test` 170 tests, 0 failures, 4 skipped (the arena replays live in the main checkout); the tools'
  tests 91 OK. The raw reports are copied to the main checkout's `replays/bench/exp-2026-11-15-wave-lead/` (273 MB).
- **Open**: the price of the thinner first tower and of the postponed mine against the strong field after turn ~75 is
  shown by no local instrument; the proxy's points per HP were fitted on steps that traded nothing (expected arena size
  between +0.6 and +1.5 points by the two routes, below M). The defaults, the freeze (v18) and the upload are the user's
  decisions; the flags stay off, `current` plays as v17. `TRAIN_END` was not asked for and is not in the candidate.

## 2026-11-15 — Before the v18 freeze: the tests that assumed v17's ladder and pump, and two fixes of `tools/freeze.py`

The user's "Да, v18" on the candidate that passed P2 (the entry above). Before the freeze command, with nothing running:
- **A trial run of the whole suite with v18's defaults** (`WAVE_LEAD=2`, `WAVE_TOWER_HP=400`, `MINE_WAIT=30` set by hand in
  `cr.bot.current.Params`, then restored), with the four replays `CgAttributeTest` reads copied into the worktree's
  gitignored `replays/` (v17's freeze met two such failures only in the main checkout afterwards). Beside the version-chain
  tests the freeze rewrites (`MainBotTest`, `BotFactoryTest`), nine tests pinned v17's rules without saying so and now
  spell them out:
  - `MINE_WAIT=0` where the ladder's mine phase is the subject or the fixture: with `MINES_FIRST=0` the wait holds from
    turn 0, so the old openings would take towers first. `RoutePlannerTest` (every spec of the v02/v03 ladders, 16),
    `LegScanTest` and `StallScanTest` (the ROUTE=0 audit games; also `WAVE_TOWER_HP=0`), `StrategyParamsTest`
    (`minesFirstOpensWithAMineThenTheBarracks`' v04 line, `siteNearChoosesTheTowersSites`' ladder, `ANCHOR_PLAIN` with
    `WAVE_TOWER_HP=0,WAVE_LEAD=0` for the anchor's and the wave rule's tests, the v17 line of the mine-wait test);
  - `CgAttributeTest.anArtifactOfTodaysSourcesIsToldByItsMarker`: the artifact of today's sources that plays as v16 now
    spells out `KITE_SIM=0,WAVE_TOWER_HP=0,MINE_WAIT=0` (it passed without them on its two games; the pin keeps its meaning).
  With v18's defaults only the version-chain tests fail; with v17's all 170 pass (1 skipped: `CgStudyTest` wants a
  replay the worktree lacks).
- **`tools/freeze.py`**: after writing its files it runs the kit's synchronizer (`.ai/sync.py sync . --source <kit>`, the
  kit beside the main checkout or `--kit`), so that `AGENTS.md` follows the version ranges it edits in `.ai/project.md`
  inside the freeze commit (v17's freeze left that to the next commit); the commit's Co-Authored-By line is an argument
  (`--co-author`, the session's model by default) instead of a fixed model name. The chain fix of the experiment's entry
  (the keys of a frozen version's own snapshot) is in the same tool. `tools/tests/test_freeze.py`: 9 OK; the dry run of
  the v18 freeze shows the expected edits.
- Line endings: the Python replacements had left three lone LF in `StrategyParamsTest` and one in `StallScanTest` (CRLF
  files); normalized.

## 2026-11-15 — Freeze v18: the second tower before the first wave (while one own tower stands, its top-ups end from 400 HP when the visible knight wave's straight-line ETA to the next tower site is below the walk and the build plus 2 turns; the ladder's third mine waits for turn 30 and two own towers) (WAVE_LEAD=2, WAVE_TOWER_HP=400, MINE_WAIT=30); frozen by `tools/freeze.py`

The user's decision. `tools/freeze.py v18 "WAVE_LEAD=2,WAVE_TOWER_HP=400,MINE_WAIT=30" --block 11` (experiment
  docs/data/exp-2026-11-15-wave-lead): the defaults in `cr.bot.current.Params`, the copy `cr.bot.v18` (GreedyBot,
  RoutePlanner, Params, the diff against `current` that every frozen copy has), `versions/v18.properties` (the fields
  of the new Params with their defaults; v17's chain through restricted()), `BotFactory`, `LocalGames` with the
  visualizer's fallback and docs, the version ranges of `.ai/project.md` (`AGENTS.md` regenerated from
  `.ai/project.md` by the kit's synchronizer), the version-chain tests (`withDefaultsCurrentPlaysAsV18`, v17's test
  renamed, the old values appended to the older parameter strings, the chain in `BotFactoryTest`, `LocalGamesTest`).
  the targeted tests pass. current at its defaults repeats v18's mirror game for game on the 100 development maps 1 +
  397 k (0 of 200 games differ). `./gradlew submit`: 89680 characters of 100000, build `5d5644b7`, config `51d6d491`,
  sha256 `fed75a5a47d9b1480c742be0c653d3e5b180ad5036a7e8beb085fb3e6652f111`; procCheck against v01 on 30 maps: 60/60
  identical to current, 60 wins, 0 timeouts, max first turn 135.7 ms, later 9.4 ms; playsAs v18: 6 of 6 games the
  same, told from 18 other versions. The kept copy
  `C:/Disk_D/Programming/CG/cg-contest-code-royale/artifacts/fed75a5a/Player.java`.

## 2026-11-15 — After the v18 freeze: the checks in the main checkout

- `tools/freeze.py` ran in 80 s: the synchronizer 0.9 s, the targeted tests 22.0 s, the identity 14.5 s, the artifact with
  `procCheck` and `playsAs` 26.0 s, the commit with the clean export 14.6 s, the fast-forward 2.2 s. Commit 57dd76e; master
  in the main checkout fast-forwarded to it; `AGENTS.md` and the kit's lock are in the commit.
- The full suite in the main checkout after the merge (`./gradlew -p <main checkout> test`): 171 tests, 0 failures, 0
  skipped, 3 min 36 s. The two tests that failed there after v17's freeze were pinned before this one. `./gradlew submit`
  in the main checkout rebuilds the artifact byte for byte (`fed75a5a…f111`, 89,680 characters, build `5d5644b7`), so its
  `build/submit/Player.java` is v18's. The visualizer's tests: 18 pass; the tools' tests: 91 OK.
- The worktree holds gitignored copies made for this work: `refs/referee-csj/config/level4/Boss.java`, four arena replays
  for `CgAttributeTest` (`replays/arena/v01/bronze/upload-01/games`, `replays/arena/v16/gold/upload-01/games`) and the
  experiment's raw results, whose copy in the main checkout's `replays/bench/exp-2026-11-15-wave-lead/` is complete (the
  same file list).
- Next: the user's upload of v18, `python -B -I tools/arena.py follow v18 --selected v17` from the main checkout before
  the paste of `artifacts/fed75a5a/Player.java`.

## 2026-11-16 — v18's three Gold uploads: 23.45, 24.05 and 23.50; P1 against v17: not clearly worse, v18 selected; the forward check agrees

The user's "Я прогнал 3 загрузки". `tools/arena.py follow v18 --selected v17` had run in the main checkout before each
paste (00:21, 00:49 and 02:07 local); this session read its logs and files, copied the registry, the three manifests and
placement files and v17 upload 3's re-fetched manifest into the worktree, and wrote the records there.
- **The uploads** (`docs/arena-uploads.md`, the sixteenth candidate; `docs/BOTS.md`): agents 6885898, 6885932 and 6886131,
  placements 23.45 (rank 8/349), 24.05 (rank 6/350, the best Gold placement so far) and 23.50 (rank 9/350), about 25
  minutes each from the paste to the first complete snapshot; 90, 106 and 90 games (upload 2 stayed the arena entry for
  52 minutes after its placement), 58, 61 and 54 won; the marker `5d5644b7` in all 286; `cgAttribute` SAME 90/90, 98/98
  and 90/90 at the tool's reports and SAME 106/106 on upload 2's full set (24,713 turns;
  `./gradlew cgAttribute ... -Pbot=file:../../../artifacts/fed75a5a/Player.java`, this session): 63,621 turns in all.
  Uploads 1 and 3 both total 19,454 compared turns: recounted from the per-game lines, a coincidence. The three
  placements span 0.60, the tightest three-upload set in Gold (1.13 to 2.71 before); v18's field is the strongest any
  Gold version met (the opponents' mean rating 21.96, 59.8 % of the games at 22 or more; v17 20.73 and 38.4 % on its 292
  games).
- **P1** (`python -B -I tools/arena_compare.py --candidate v18 --selected v17`, exit 0; the same figures as upload 3's
  `checks/arena-compare.json`): Gold's scale refitted at 3.31 on twenty-one uploads; v18 mean 23.67 (SD 0.33), performance
  23.77 ± 0.43 on 286 games; v17 mean 23.06, performance 23.33 ± 0.44 on 292 games (its upload 3 has 112 now); mean +0.61
  against −M −2.46, performance +0.44 ± 0.61 against −2 SE −1.22: not clearly worse, **v18 selected**. Gold's own M 1.74 on
  13 df. The early-rollback line for the next candidate: 18.74.
- **The forward check** (`docs/data/exp-2026-11-15-wave-lead/arena.sh`, `forward.json`): `cgCounter` with v17 and v18 on
  v18's 284 scripts, `tools/proxy_pair.py forward`, exit 0: −1.95 HP (−2.56..−1.35) on turns 0-49 against G6's −2.34
  (−2.97..−1.71): agrees. PV7 stands.
- **What the rule did on the arena** (`arena.py` → `arena.txt`; the probe on v18's 286 games beside the v17 study's probe
  of v17's 270; `cgAttribute -Pbot=v17` on v18's games): v17 would command otherwise in 163 games, on 527 turns between
  turns 5 and 23; first contacts with one own tower 38.9 % → 9.8 %; the second tower before the contact in 90 % of the
  games (60 %); the HP to knights on turns 0-49 7.09 → 4.54 (−2.56, −3.81..−1.35), every v18 placement below every v17
  placement; turns 50-249 +0.85 (−2.51..+4.33); the tower HP at turn 100 −4 %, the gold by turn 100 −2.6 %; deaths
  13.3 → 9.1 %; lost races 20.7 → 30.4 % and wins 65.9 → 60.5 % against a field 1.63 rating points stronger (171 of 286
  games against players rated 22 or more; v17's rating expects 165.0 wins from it, v18 won 173).
- **The proxy's scale**: +1.53 expected at 0.67 points per HP saved on turns 0-99, +0.44 ± 0.61 and +0.61 observed: the HP
  reading held; the points per HP came out at about a third for a lever that buys tempo with tower HP and a postponed mine
  (the lower route, +0.6..+0.8, and the study's skeptics, +0.3..+0.45, were nearer). One point: the interval of the
  performance difference reaches +1.7. Recorded in `docs/local-screen.md` (v18's row).
- **Other facts**: nine equal scores at turn 250, all ranked for player 0 (six wins of ours, three losses;
  `docs/rules/inferred.md`, now thirty-seven; both players at position 0 in every saved battle list); the referee removed
  the opponent in 922188395 and 922195308; the Gold boss met five times, won once (922194146, 84:69, the first win),
  lost four by 5 to 8 HP.
- **Records**: `docs/BOTS.md` (v18's version row, the `current` row, three upload rows, the artifact row),
  `docs/arena-uploads.md`, `docs/local-screen.md`, `docs/rules/inferred.md`, `docs/STATUS.md`, `docs/SUMMARY.md`,
  `docs/PLAN.md`, the experiment's README (the section "On the arena"), and `docs/bot-architecture.html` rewritten for
  v18, the selected version (37 replacements, the tags balance). Raw files: `replays/study/gold-v18-2026-11-16/`, copied
  to the main checkout. The main checkout holds the tool's uncommitted files (the registry, six new manifests and
  placement files, v17 upload 3's manifest): the same content as the copies here (sha256 of the text with CR removed,
  eight files).
- **G6 on v18's games**, the next candidate's gate (`docs/local-screen.md`, Commands, rewritten for v18 as the control):
  `./gradlew cgCounter -Pbots=v18,current` on every Gold corpus v11-v18, 1,962 files, 1,943 games, 19 skipped for the
  referee's removals, 60 s at 8 threads; `tools/proxy_pair.py gate --candidate current --control v18 --measure v18`: 284
  scripts, v18 repeats its record on each, `current` differs on no line, the step exactly 0, pass. With v17 as the
  candidate on the forward csv the gate fails as it should (+1.95 HP on turns 0-49, 163 scripts with other lines).
- **Checks**: the tools' tests 91 OK; the visualizer's 18 pass; `cr.tools.ServeTest`, `CgViewReplayTest` and
  `LocalGamesTest` 13 tests, 0 failures. The full Java suite was not run: no source file changed since the freeze.

## 2026-11-16 — The next candidate after v18: the nearest barracks trains alone (`docs/data/study-2026-11-16-next-candidate/`)

The user's "Довай коммит и мерж в мастер. Потом следующий канд". First the commit of v18's upload records (35985df) and
the fast-forward of master in the main checkout: the tool's eight files there were compared with the commit's blobs
(`git hash-object`, identical), backed up to the scratchpad and dropped, with `tools/__pycache__`; the merge left the
main checkout clean at 35985df. Then the study, with no workflow (ultracode off): the README has the method, the
findings and the choice.
- **v18's 286 Gold games** (`losses.py`, `late.py`, `mid.py`, `episodes.py` and their `.txt`): 87 lost races and 26
  deaths; the lead built by turn 50 (+6.65) shrinks after; the field releases 13.7 knight trainings a game against 9.4
  and from nearer; a release's damage falls three to four times from 700-900 to 1,100 and more, where 1,249 of our
  1,779 one-barracks releases start; from turn 50 the HP goes to the contact episodes begun under two towers or fewer
  (8.0 of 12.8 HP a game) and to the games with enemy giants (23.85 HP against 9.38).
- **The pilot sweep** (`dev-sweep.sh`, four runs, 53 arms, 500 development maps each against v18 and `rival1`;
  `sweep.txt`, `runs.txt`): of 28 one-parameter changes only `THREAT_RADIUS` 600-900 gains off zero on both
  (0.519 and +3.35 pp at 700). The pilot flag `TRAIN_STAGGER` (`pilot.patch`, applied for the runs and removed; the
  defaults play as v18, `MainBotTest` 11 of 11): 2, the nearest barracks alone, 0.5955 (0.5723..0.6187) and +6.45 pp
  (+4.22..+8.68); 1, the arrival together, 0.5930 and +2.10 pp; with `THREAT_RADIUS=700` 0.6090 and +7.65 pp; with
  `MINES_FIRST=1` 0.6680 and +7.20 pp.
- **The proxy scan** (`cgCounter`, 22 arms and 3 combined on the 1,659 Gold scripts of v11-v17, 5 min 51 s and 1 min
  9 s; `scan.py`, `proxy-scan.txt`, `proxy-combo.txt`): `BARRACKS_AFTER_TOWERS=6` −0.25 ± 0.12 on turns 50-99 and the
  queen's HP at turn 200 +1.85 ± 0.44; `MINES_FIRST=1` −2.53 ± 0.29 on turns 0-49 with 64 % of the scripts off the record
  by turn 50 (−2.20 ± 0.41 on the 551 still on it); the training arms 0.00 before turn 100.
- **The mechanism** (`local.sh`, `local.py`; 400 probe games an arm and opponent): against `rival1` the nearest barracks
  alone is +2.43 ± 1.23 HP dealt, −1.70 ± 0.94 taken, deaths −3.0 pp; `MINES_FIRST=1` is −2.11 HP on turns 0-49, −5.87
  dealt, gold −122, kills 9.8 % against 18.2 %.
- **The choice**: the nearest barracks trains alone, with `THREAT_RADIUS=700`, the arrival-synchronized release and
  `BARRACKS_AFTER_TOWERS=5` as the experiment's arms; `MINES_FIRST=1` left for the candidate after it. Expected
  (inferred): screen S 0.57-0.61, `rival1` +5..+8 pp, G6 0, the arena +0.5..+1.5 points.
- Raw files: `replays/bench/study-2026-11-16-next-candidate/` (395 MB, 172 files) and
  `replays/study/next-candidate-2026-11-16/`, copied to the main checkout. The sources are v18's again
  (`git checkout` of the two files; `./gradlew compileJava`). Records: `docs/STATUS.md`, `docs/SUMMARY.md`,
  `docs/PLAN.md`. Nothing of the study is committed.

## 2026-11-16 — The nearest barracks trains alone passes the P2 screen with S 0.6000 (`docs/data/exp-2026-11-16-train-near/`)

The user's "Да, начинай". The README was written before any run (the flags, the hypothesis, four arms, seven bars, R's
own bar, the selection rule); `BARRACKS_AFTER_TOWERS=5` was left out there on the pilot's numbers.
- **The flags** (`cr.bot.current.Params`, `MainBot.train`, off: `current` plays as v18): `TRAIN_NEAR=1`, once two own
  knight barracks stand only the one nearest the enemy queen trains, on its own 80 gold; `TRAIN_STAGGER=1`, a release of
  two starts the farthest at once and the nearer one later by the difference of the walks. Tests:
  `StrategyParamsTest.trainNearTrainsOnlyTheBarracksNearestTheEnemyQueen`, `trainStaggerStartsTheNearerBarracksLater`;
  `BotFactoryTest.frozenSnapshotIsIndependentOfLiveDefaults` failed on the two new live parameters and now reads the live
  defaults as v18's snapshot with both at 0 (the freeze tool's pattern still matches the line). `./gradlew test` 173
  tests, 0 failures, 1 skipped; the tools' tests 91 OK; the visualizer's 18 pass.
- **The development sweep** (`sweep.sh`, sets 1-4 of 500 maps, `sweep.txt`, `pool.txt` by `pooled.sh` and the wave-lead
  experiment's `pool.py`): set 1 repeats the pilot's wins, draws and losses in every series. On the 1,500 fresh maps N
  0.5993 (0.5861..0.6126) and `rival1` +6.25 pp, S 0.6043 and +2.93 pp, R 0.5155 and +1.25 pp, N+R 0.6103 (0.5963..0.6244)
  and +7.73 pp (+6.32..+9.15); N+R less N +1.10 pp and +1.48 pp; S less N +0.50 pp and −3.32 pp.
- **Guards, proxy, mechanism for N+R**: `field` −0.20 pp, `boss` 0.0000, R0 +3.65 pp; the proxy on the 1,659 development
  scripts +0.03 ± 0.10 on turns 0-49 (N alone 0.00 ± 0.00); against `rival1` (400 probe games) +2.51 ± 1.34 HP dealt,
  −2.85 ± 1.30 taken, deaths 5.0 % against 9.2 %; the artifact 91,530 characters. Every bar passed; the selection rule
  took N+R.
- **The screen** (`screen.sh`, PV3 block 12, 1012000000 + 397 i, `current?TRAIN_NEAR=1,THREAT_RADIUS=700` against v18):
  G1 S 0.6000 (0.5877..0.6123), 1,876 of 2,000 maps changed; G2 `boss` 1.0000 against 1.0000; G4 `field` +0.0005
  (−0.0016..+0.0026); G5 `rival1` +0.0892 (+0.0769..+0.1016), 0.7867 against 0.6975; G6 on v18's 284 scripts +0.15 HP on
  turns 0-49 (−0.03..+0.32) against the limit +0.5, the cover 99.97 % against 99.94 %, no divergence by turn 50; G0: the
  slow turns at 8 threads (4, 7 and 16) repeated at 2 threads by the wave-lead experiment's `quiet.sh`, the same 12,000
  games, none. `g1.json`-`g6.json`; the block's entry in `docs/data/seed-ledger.json` (written after the run; next 13).
- **Informational**: `procCheck -Pparams=TRAIN_NEAR=1,THREAT_RADIUS=700` against v01 and `boss`, 30 maps each: 60/60 and
  60/60, `sameAsCurrent` 120/120, later turns at most 12.1 and 14.9 ms.
- Raw files: `replays/bench/exp-2026-11-16-train-near/` (209 MB, 103 files), copied to the main checkout. Records:
  `docs/STATUS.md`, `docs/SUMMARY.md`, `docs/PLAN.md`, the experiment's README. Nothing is committed; the defaults, the
  freeze and the upload are the user's decisions.

## 2026-11-16 — Before the v19 freeze: `TRAIN_STAGGER` leaves the code, the tests that assumed v18's training rule

The user's "Да, v19" on the candidate that passed P2 (the entry above). Before the freeze command, with nothing running:
- **`TRAIN_STAGGER` retired** (the arm S, as good in the mirror and 3.3 pp behind against `rival1`): its field, its part
  of `MainBot.train` and its test left `current`; `docs/data/exp-2026-11-16-train-near/flags.patch` is the screened code
  with it. `train` now compares squared distances to find the nearest barracks. `./gradlew test`: 172 tests, 0 failures,
  1 skipped. The candidate after the cut plays the experiment's games: `current?TRAIN_NEAR=1,THREAT_RADIUS=700` on
  development set 1 against v18 and against `rival1`, 2,000 games, 0 differ (`same_games.py`).
- **A trial run of the whole suite with v19's defaults** (`TRAIN_NEAR=1`, `THREAT_RADIUS=700` set by hand in
  `cr.bot.current.Params`, then restored from a copy): beside the version-chain tests the freeze rewrites (`MainBotTest`,
  `BotFactoryTest`), two tests assumed v18's training rule and now spell it out with `TRAIN_NEAR=0`:
  `StrategyParamsTest.trainSyncReleasesBothBarracksTogether` and the v18 bot of
  `trainNearTrainsOnlyTheBarracksNearestTheEnemyQueen`. `CgAttributeTest.anArtifactOfTodaysSourcesIsToldByItsMarker` passed
  on its two games and adds `TRAIN_NEAR=0,THREAT_RADIUS=500` to its v16 parameters to keep its meaning. The audit specs
  of `RoutePlannerTest`, `LegScanTest` and `StallScanTest` have one barracks and no defence rule, so neither default
  reaches them. With v19's defaults only the twelve version-chain tests fail; with v18's all 172 pass.
- The records of the frozen state (`docs/STATUS.md`'s next step, `docs/SUMMARY.md`, `docs/PLAN.md`, the experiment's
  README) were written before the command, so that they are in the freeze commit with the study and the experiment.

## 2026-11-16 — Freeze v19: the nearest barracks training alone (once two own knight barracks stand, only the one nearest the enemy queen trains, as soon as it is idle and has its 80 gold; the defence rule's radius is 700 instead of 500) (TRAIN_NEAR=1, THREAT_RADIUS=700); frozen by `tools/freeze.py`

The user's decision. `tools/freeze.py v19 "TRAIN_NEAR=1,THREAT_RADIUS=700" --block 12` (experiment
  docs/data/exp-2026-11-16-train-near): the defaults in `cr.bot.current.Params`, the copy `cr.bot.v19` (GreedyBot,
  RoutePlanner, Params, the diff against `current` that every frozen copy has), `versions/v19.properties` (the fields
  of the new Params with their defaults; v18's chain through restricted()), `BotFactory`, `LocalGames` with the
  visualizer's fallback and docs, the version ranges of `.ai/project.md` (`AGENTS.md` regenerated from
  `.ai/project.md` by the kit's synchronizer), the version-chain tests (`withDefaultsCurrentPlaysAsV19`, v18's test
  renamed, the old values appended to the older parameter strings, the chain in `BotFactoryTest`, `LocalGamesTest`).
  the targeted tests pass. current at its defaults repeats v19's mirror game for game on the 100 development maps 1 +
  397 k (0 of 200 games differ). `./gradlew submit`: 90189 characters of 100000, build `08ba037d`, config `8dbd2b6f`,
  sha256 `1653f9f96482a14e6302cf0bd0c575535be27a13c482e27483032634494ba1ef`; procCheck against v01 on 30 maps: 60/60
  identical to current, 60 wins, 0 timeouts, max first turn 172.8 ms, later 10.2 ms; playsAs v19: 6 of 6 games the
  same, told from 19 other versions. The kept copy
  `C:/Disk_D/Programming/CG/cg-contest-code-royale/artifacts/1653f9f9/Player.java`.

## 2026-11-16 — After the v19 freeze: the checks in the main checkout

- `tools/freeze.py` ran in 78 s: the synchronizer 1.1 s, the targeted tests 21.8 s, the identity 13.9 s, the artifact with
  `procCheck` and `playsAs` 28.9 s, the commit with the clean export 10.8 s, the fast-forward 1.6 s. Commit 77736c1 (the
  study, the experiment, the freeze and their records in one commit, 64 files); master in the main checkout
  fast-forwarded to it and clean.
- The full suite in the main checkout after the merge (`./gradlew -p <main checkout> test`): 173 tests, 0 failures, 0
  skipped, 2 min 21 s. `./gradlew submit` there rebuilds the artifact byte for byte (`1653f9f9…a1ef`, 90,189 characters,
  build `08ba037d`, config `8dbd2b6f`), so its `build/submit/Player.java` is v19's. The tools' tests: 91 OK; the
  visualizer's: 18 pass.
- `docs/STATUS.md`: the next candidates are screened against v19; G6 goes on reading the selected version's Gold games
  (v18's 284 scripts) until v19 is selected.
- The worktree holds the gitignored raw results of the study and of the experiment; their copies in the main checkout's
  `replays/bench/study-2026-11-16-next-candidate/`, `replays/bench/exp-2026-11-16-train-near/` and
  `replays/study/next-candidate-2026-11-16/` are complete (the same file counts).
- Next: the user's upload of v19, `python -B -I tools/arena.py follow v19 --selected v18` from the main checkout before
  the paste of `artifacts/1653f9f9/Player.java`.

## 2026-11-16 — v19's three Gold uploads (24.86, 25.55, 24.86; P1: v19 selected), the forward check and what the nearest barracks did on the arena

The user's "загрузил 19 и прогнал 3 раза" (they ran `python -B -I tools/arena.py follow v19 --selected v18` in the main
checkout before each paste). What the tool recorded, what was measured afterwards and where it is written.

- **Uploads** (`docs/BOTS.md`, Uploads; `docs/data/arena-uploads.json`; `checks/arena.log` of each upload). The artifact
  `1653f9f9…a1ef` (build `08ba037d`, config `8dbd2b6f`) three times:
  - upload 1, agent 6888458 (submission 41728716): the file found by its play at 21:04:19, v18 upload 3 saved first (92
    games), pasted 21:09:14, registered 21:10:04 on game 922648941; complete 21:46:02: **24.86**, rank 3/348; 90 games,
    53 won; `cgAttribute` SAME 90/90 (20,388 turns);
  - upload 2, agent 6888575 (submission 41729037): pasted 21:55:13, registered 21:56:03 on game 922700763; complete
    22:22:09: **25.55**, rank 3/348; 57 won; SAME 90/90 (19,015 turns);
  - upload 3, agent 6888767 (submission 41729264; the live entry): pasted 22:27:31, registered 22:27:43 on game
    922719258; complete 22:52:48: **24.86**, rank 3/348; 59 won; SAME 90/90 (19,521 turns).

  The placements took 36, 26 and 25 minutes. v18 upload 3's two later games came with the save (92 games; `cgAttribute`
  against `artifacts/fed75a5a/Player.java` SAME 92/92, 19,954 turns).
- **P1** (`python -B -I tools/arena_compare.py --candidate v19 --selected v18`, exit 0; `docs/arena-uploads.md`,
  Seventeenth candidate): Gold's scale refitted at 3.22 on 24 uploads; v19 mean 25.09 (SD 0.40), performance 25.12 ± 0.43
  (270 games); v18 23.67, 23.72 ± 0.42 (288 games); +1.42 against −M −2.46, +1.39 against −2 SE −1.20: not clearly worse,
  **v19 selected**. After the first placement: upload again (+1.19); after the second: the verdict already (25.21, +1.54;
  +1.54 against −1.32). Gold's own M 1.64 on 15 df (pooled SD 0.82); the next candidate's early rollback below 20.16.
- **The proxy's forward check** (PV7; `docs/data/exp-2026-11-16-train-near/arena.sh`, step 1; `forward.json`):
  `cgCounter` with v18 and v19 on v19's own games, 266 scripts: the recorded v19 less the proxy's v18 on turns 0-49 is
  −0.008 HP (−0.213..+0.198) against G6's +0.148 (−0.027..+0.323): the intervals overlap, the check agrees; turns 0-99
  +0.015 (−0.312..+0.343); the cover 99.97 % against 99.93 %.
- **The arena-side measures** (`arena.sh` steps 2 and 3, `arena.py` → `arena.txt`, `arena_more.py` → `arena-more.txt`;
  the v13 study's probe unchanged on v19's 270 games and v18's 288; `cgAttribute -Pbot=v18` on v19's games):
  - v18 would command otherwise in 203 of the 270 games, on 1,426 turns; the first difference at turn 102 (median;
    quartiles 78 and 131), a TRAIN line in 157 games and the queen's command in 46; 23 first differences before turn 50,
    68 on turns 50-99, 112 from turn 100 on;
  - from turn 100 on our barracks train 4.44 times a game against 4.27; a training takes 2.51 HP off the enemy queen
    against 1.83, from 826 against 869 (17 % of the releases from 1,100 or more against 29 %); the enemy queen's HP to
    our knights from turn 100 on 7.66 → 8.17 (+0.51, −1.44..+2.44), the game 22.92 → 23.26;
  - won 62.6 % against 60.1 %; the opponent's rating 22.87 against 22.01 (+0.86, +0.20..+1.46); at v18's performance
    the field expects 144.1 wins, v19 won 169;
  - lost races 30.9 % → 21.9 % of the games (−9.1 points, −16.2..−1.6), 59 (34 within 10 HP) against 89 (54); won races
    128 against 127;
  - our queen's deaths 9.0 % → 15.6 % (+6.5 points, +1.1..+12.2), 42 against 26: 19 with enemy giants (26.4 % of the 72
    giant games; v18 17 of 67) and 23 without (11.6 % of 198; v18 9 of 221, 4.1 %); 22 of the 42 against sayelr (12 of
    22 games) and Nagatsuka_Akiya (10 of 22), met 44 times against v18's 20; against the twelve opponents both versions
    met five times or more, at v19's mix, v18's rates are 14.8 % deaths, 36.8 % lost races and 48.4 % won against v19's
    17.7 %, 27.1 % and 55.2 %;
  - the field trains 6.89 times from turn 100 on against 8.12 (−1.24, −2.18..−0.26) and mines 1,007 gold against 1,113;
    the second barracks is built in 67.8 % of the games against 76.0 % (−8.3 points, −15.9..−0.9); the defence rule
    builds 1.00 towers a game against 1.35.
- **The Gold boss** (agent 1886843, rated 27.43-27.91 at the evening's fetches): 15 games, three won (74:58 as player 1,
  84:72 and 70:31 as player 0), eleven races lost at turn 250, eight of them by 5 HP or less (40:40 and 7:7 as player 1
  among them), one death at turn 52. In all 22 games against it, four won.
- **Equal scores** (`docs/rules/inferred.md`): six more games, three ranked wins as player 0 and three losses as player
  1; player 0 is ranked first in all 43 known games.
- **Records**: `docs/BOTS.md` (v19's version row, the upload rows, the artifact row), `docs/arena-uploads.md`,
  `docs/local-screen.md` (v19's row), `docs/STATUS.md`, `docs/SUMMARY.md`, `docs/PLAN.md`, the experiment's README (On
  the arena), `docs/bot-architecture.html` (v19 is the selected version). The follow tool wrote its `docs/data` files in
  the main checkout; their copies are in this worktree, and the main checkout's are left for the user's go-ahead before
  a merge. The raw probe outputs are in `replays/study/gold-v19-2026-11-16/` (gitignored; copied to the main checkout).
- **Checks**: `python -B -I -m unittest discover -s tools/tests`, 91 OK; the visualizer's tests, 18 pass. The
  architecture page served by `./gradlew serve -Pport=8767` (8765 was held by another visualizer server): both diagrams
  render, no console error, the tags balance. No Java source changed.
- Next: the choice of the next candidate, screened against v19; G6 reads v19's 266 Gold scripts.

## 2026-11-17 — The next candidate after v19: towers in the gaps against a booming opponent, on tighter sites (`docs/data/study-2026-11-17-next-candidate/`)

The user's "Да, выбирай". A study, no P2 block; the bot's code in the commit is unchanged (the pilot's flags are in the
study's `pilot.patch`). Its README has the method, the tables and the limits; here the course of the work.

- **v19's 270 Gold games** (`losses.py`, `stall.py`, `giants.py` on the probe of the train-near experiment's `arena.sh`):
  101 losses, 59 races and 42 deaths. By class: giants take four towers or more, 37 games, 12 won; three towers or
  fewer at turn 100 without such giants, 66 games, 29 won; four or more, 145 games, 109 won. 10.37 of the 18.52 HP a
  game to knights go while two own towers stand; a threat turn costs 0.40 HP under two towers and 0.15 under three.
  The opponent at four mines or more before turn 120: 109 games, 35 of the 42 deaths.
- **The first hypothesis failed locally**: a tower on a covered free site while knights are near (`PRESS_TOWER` in the
  hold or under threat), thinner towers sooner (`WAVE_TOWERS`), a third tower by the defence rule
  (`THREAT_TOWERS_NEAR=3`) all lose to v19 and to `rival1`; `MINES_FIRST=1` trades 2.4 HP of the opening for 16 % of
  the gold. The existing parameters are level or below.
- **Why the panel could not show it**: `rival1` releases knights 11.5 times a game, the players who kill v19's queen
  22. `rival1?GIANTS=0,TOWERS=2,INCOME=15` releases 21.5 times (`flood_profile.py`); against it the same arms turn:
  the towers in the gaps +3.3..+6.0 pp, a wider kiting rollout +4.4 pp, `MINES_FIRST=1` −16.5 pp. The towers in the
  gaps cost the mirror when they act against every opponent; behind a gate of four enemy mines (`PRESS_MINES=4`) they
  change 34 of the mirror's 500 maps.
- **The sweep** (`dev-sweep.sh`, `flood-sweep.sh` → `sweep.txt`): 86 arms on development set 1, the main ones on set 2
  (`set2.txt`); 244 bench reports, a 500-map series in 12-17 s. `SITE_NEAR=100,PRESS_TOWER=220,PRESS_MODE=5,
  PRESS_MINES=4`: 0.5435 and 0.5165 against v19, `rival1` +2.75 and +0.85 pp, the flood opponent +5.30 and +5.35 pp.
- **The proxy** (`scan.py`; `cgCounter` seven times, merged into `proxy-all.csv`, 39 bots on the 1,945 scripts of
  v11-v18): the script's end added to the scan (hpEnd, deaths). The pair: 25 deaths against v19's 52, hpEnd
  +0.88 ± 0.47, turns 0-49 unchanged; on the scripts on the record to the end +0.38 ± 0.68 and 9 deaths against 15.
- **The home-script check** (`home.py`): on v19's own scripts the proxy's v18 dies in 28 against the recorded 42, on
  v18's own the proxy's v19 in 16 against the recorded 26: deaths cannot be read on own scripts. `THREAT_RADIUS=500` on
  v19's base is level on the third-party scripts, so the radius did not raise v19's deaths.
- **Riders measured**: the archers (`ARCHERS=2,ARCHER_EARLY=1`: `rival1` +2.8 and +1.55 pp, own towers lost to giants
  2.48 → 1.21 a game, 10 deaths against 25 on the 492 giant scripts, the mirror untouched); `KITE_SIM_TOP` 16 / 24
  (−0.37 / −0.48 HP on turns 0-49 on the proxy; worst turn 28.6 / 32.5 ms against 10.0, `legScan` on 60 maps at 2
  threads).
- **Checks**: `MainBotTest` with the patch applied (the defaults play as v19); after the runs the patch was removed
  (`git apply --check` passes on the clean tree) and `compileJava` rebuilt v19's classes. The raw reports, probes and
  the proxy csv are copied to the main checkout's `replays/bench/study-2026-11-17-next-candidate/` and
  `replays/study/next-candidate-2026-11-17/` (345 files, the csv identical).
- **Records**: `docs/STATUS.md` (Next step, Waiting on the user), `docs/SUMMARY.md`, `docs/PLAN.md`.
- Next, the user's decisions: the experiment on the candidate; the flood opponent in P2's panel (a PV8).

## 2026-11-17 — Towers in the gaps on tighter sites pass the P2 screen with S 0.5299; the archers stay out (`docs/data/exp-2026-11-17-press-towers/`)

The user's "Да, начинай". The README was written before any run on the fresh maps (the flags, the hypothesis and the
predictions, nine arms, eight bars, the parts' bars, the rule for T's form, the archers' bar, the selection).
- **The flags** (`cr.bot.current.Params`, `MainBot`, off: `current` plays as v19): `PRESS_TOWER=D` with `PRESS_MODE` (5)
  and `PRESS_MINES` (4): after the first-wave window, with two or more own towers and fewer than `MAX_TOWERS`, while the
  opponent holds four mines or more, the covered free site nearest the queen within D of her, where `LADDER_CLEAR` would
  hold her (mode & 1) and before the ladder's own tower site (mode & 4); `ARCHERS=1`, an archer barracks once an enemy
  giant barracks stands or a giant is out, archers before knights, one release a giant. Tests:
  `StrategyParamsTest.pressTowerTakesTheCoveredSiteNearHerAgainstABoomingOpponent` and `archersAnswerTheEnemysGiants`;
  `BotFactoryTest` reads the live defaults as v19's with the new flags at their off values.
- **Identity**: S, T and S+T on development set 1 repeat the study's pilot series game for game (12 series of 1,000
  games, 0 differ; the late-hold experiment's `same_games.py`).
- **The development sweep** (`dev.sh`, `sweep.sh`; sets 1-2 the pilot's, sets 3-6 fresh: 2,000 maps; `sweep.txt`,
  `pool.txt`): on the fresh maps S (`SITE_NEAR=100`) 0.5250 (0.5123..0.5377) against v19, `rival1` +1.65 pp, flood
  +1.92 pp; T (`PRESS_TOWER=220`) 0.5000, −0.04 pp, +3.95 pp (+2.90..+5.00); S+T 0.5272 (0.5145..0.5400), +1.31 pp
  (+0.08..+2.55), +5.09 pp (+3.80..+6.37); every prediction inside its range. T's other forms less S+T against flood:
  reach 300 −0.94 pp, the hold's part alone +0.06 pp, the ladder's part alone −3.14 pp, the gate at five mines −1.47 pp,
  at three +1.44 pp (+0.55..+2.32; `rival1` +1.25 pp), 0.06 pp short of the 1.5 pp margin written before the runs, so
  the study's form stays. The archers on top: `rival1` +2.44 pp (+1.30..+3.57), the same games against v19 and flood.
- **Guards, proxy, mechanism for S+T**: `field` −0.50 pp (−0.94..−0.06), R0 +0.40 pp, `boss` 0.00; the proxy on the 1,945
  development scripts −0.00 ± 0.14 HP on turns 0-49, hpEnd +0.88 ± 0.47, 25 deaths against v19's 52 (the pilot's numbers:
  the same games); against flood (400 probe games) own towers at turn 100 3.20 against 2.93, deaths 7.7 % against 11.3 %,
  HP to knights −1.78 ± 1.57, the second barracks built in 38.8 % of the games against 17.5 %; the artifact 91,526
  characters. The worst-turn tripwire could not be read as written: `legScan`'s maximum of `play()` on the same games
  gave 12.3 to 20.3 ms (v19 12.6 to 17.5 ms), while the planner's steps a turn are level (90.0 on average and 1,178 at
  most against 92.8 and 1,178 at v19's defaults).
- **The archers fail their bar**: on the proxy's 492 giant scripts S+T+A has 11 deaths against S+T's 9 (v19 25), 9 of
  them where v19's queen lives (S+T 3); over all scripts 27 for 25. That condition was not a test: the code plays the
  pilot's games, and the study's `proxy-giants.txt` already held 11 and 9 when the bar was written, a difference of two
  deaths with no margin stated; it says the proxy sees no gain from the archers on top of the pair, not that they hurt.
  By the rule written before the runs they stay out:
  their code left `current` with its test before the screen (`archers.patch` restores it on top of the screened code),
  and S+T repeated its three series on set 3 game for game after the cut (3,000 games, 0 differ).
- **The screen** (`screen.sh`, PV3 block 13, 1013000000 + 397 i, `current?SITE_NEAR=100,PRESS_TOWER=220` against v19):
  G1 S 0.5299 (0.5168..0.5430), 1,666 of 2,000 maps changed; G2 `boss` 1.0000 against 1.0000; G4 `field` 0.0000
  (−0.0022..+0.0022); G5 `rival1` +0.0190 (+0.0067..+0.0313), 0.8165 against 0.7975; G6 on v19's 266 scripts −0.23 HP on
  turns 0-49 (−0.50..+0.04) against the limit +0.5, the cover 99.97 % against 99.97 %, the opponent off the record by
  turn 50 in 3.8 % of the scripts; G0: the slow turns at 8 threads (11, 15 and 10) repeated at 2 threads by the
  wave-lead experiment's `quiet.sh`, the same 12,000 games, none. Beside the gates the flood opponent: +0.0459
  (+0.0331..+0.0586), 0.8160 against 0.7701, our deaths 9.20 % against 13.65 %. `g1.json`-`g6.json`, `flood.json`; the
  block's entry in `docs/data/seed-ledger.json` (written after the run; next 14).
- **Informational**: `procCheck -Pparams=SITE_NEAR=100,PRESS_TOWER=220` against v01 and `boss`, 30 maps each: 60/60 and
  60/60, `sameAsCurrent` 120/120, later turns at most 14.5 and 12.0 ms. `./gradlew test` 174 tests, 0 failures, 1
  skipped; the tools' tests 91 OK; the visualizer's 18 pass.
- Raw files: `replays/bench/exp-2026-11-17-press-towers/` (243 MB, 247 files), copied to the main checkout. Records:
  `docs/STATUS.md`, `docs/SUMMARY.md`, `docs/PLAN.md`, the experiment's README. Nothing is committed; the defaults, the
  freeze (v20), the upload and the flood opponent's place in P2's panel (a PV8) are the user's decisions.

## 2026-11-17 — Before the v20 freeze: the tests that assumed v19's defaults; `tools/freeze.py` and a field that changes a second time

The user's "Да, v20" on the candidate that passed P2 (the entry above). Before the freeze command, with nothing running:
- **The code is the screened one.** `git diff -- src` was `docs/data/exp-2026-11-17-press-towers/flags.patch` byte for
  byte when the preparation began (the archers' arm had left `current` before the screen), and the bot's sources were
  not touched after it. `PRESS_MODE` and `PRESS_MINES` stay parameters at 5 and 4.
- **A trial run of the whole suite with v20's defaults** (`SITE_NEAR=100`, `PRESS_TOWER=220` set by hand in
  `cr.bot.current.Params`, then restored from a copy, byte for byte): 14 failures, 11 of them the version-chain tests the
  freeze rewrites (`MainBotTest`'s ten, `BotFactoryTest.frozenSnapshotIsIndependentOfLiveDefaults`). The other three
  assumed v19's defaults and now spell them out: `StrategyParamsTest.siteNearChoosesTheTowersSites` (its "default since
  v15" assertion is `SITE_NEAR=50`, and v20's choice on that position, the site Y at 427 + 255 before Z at 292 + 500, is
  asserted beside it), the v19 bot of `pressTowerTakesTheCoveredSiteNearHerAgainstABoomingOpponent` (`PRESS_TOWER=0`) and
  `CgAttributeTest.anArtifactOfTodaysSourcesIsToldByItsMarker` (`SITE_NEAR=50,PRESS_TOWER=0` added to its v16
  parameters). `BotFactoryTest`'s live-defaults assertion took the form the tool's pattern reads (the note about the
  experiment's flags moved from its message into a comment). With v19's defaults all 174 tests pass (1 skipped).
- **`tools/freeze.py`: a field that changes a second time.** `main_bot_test` appended the previous version's values to
  every older version's parameter string. `SITE_NEAR` is the first field to change twice (0 until v14, 50 in v15-v19,
  100 in v20), and `Params.apply` takes the last value of a repeated key: the strings of v08-v14, which carry
  `SITE_NEAR=0`, would have ended in `SITE_NEAR=50`, and `withV10ParamsCurrentPlaysAsV10` to `withV14ParamsCurrentPlaysAsV14`
  would have stopped the freeze after its files were written. The tool now leaves out a field the string carries already
  (`tools/tests/test_freeze.py`, a case in `test_main_bot_test_chain`; the tools' 91 tests pass).
- **A rehearsal of the freeze** with `--no-commit --no-merge`, after a snapshot of the working tree (an archive of its
  1,497 files and the tree id of a temporary index): every step passed in 72 s (the targeted tests, the identity on 100
  maps, `submit`, `procCheck` against v01 on 30 maps with 60/60 identical, `playsAs v20` 6 of 6), the artifact
  `d5f381f5…` (91,500 characters, build `727da56d`, config `243622dc`); then `./gradlew test` in the frozen state: 175
  tests, 0 failures, 1 skipped; the constants of v08-v14 keep `SITE_NEAR=0`, those of v15-v19 get `SITE_NEAR=50`, all
  get `PRESS_TOWER=0`. The tree was then returned to the snapshot (the four new files removed, the thirteen changed ones
  taken from the archive; the same tree id, status and file list), and the freeze run for the record.
- The records of the frozen state (`docs/STATUS.md`'s next step, `docs/SUMMARY.md`, `docs/PLAN.md`, the experiment's
  README) were written before the command, so that they are in the freeze commit with the study and the experiment.

## 2026-11-17 — Freeze v20: the towers in the gaps on tighter sites (against an opponent holding four mines or more the queen takes the free site within 220 of her under an own tower's cover, where LADDER_CLEAR would hold her at her towers and before the ladder's own tower site; the tower-site choice weighs the distance to the second-nearest own tower at 100 instead of 50) (SITE_NEAR=100, PRESS_TOWER=220); frozen by `tools/freeze.py`

The user's decision. `tools/freeze.py v20 "SITE_NEAR=100,PRESS_TOWER=220" --block 13` (experiment
  docs/data/exp-2026-11-17-press-towers): the defaults in `cr.bot.current.Params`, the copy `cr.bot.v20` (GreedyBot,
  RoutePlanner, Params, the diff against `current` that every frozen copy has), `versions/v20.properties` (the fields
  of the new Params with their defaults; v19's chain through restricted()), `BotFactory`, `LocalGames` with the
  visualizer's fallback and docs, the version ranges of `.ai/project.md` (`AGENTS.md` regenerated from
  `.ai/project.md` by the kit's synchronizer), the version-chain tests (`withDefaultsCurrentPlaysAsV20`, v19's test
  renamed, the old values appended to the older parameter strings, the chain in `BotFactoryTest`, `LocalGamesTest`).
  the targeted tests pass. current at its defaults repeats v20's mirror game for game on the 100 development maps 1 +
  397 k (0 of 200 games differ). `./gradlew submit`: 91500 characters of 100000, build `727da56d`, config `243622dc`,
  sha256 `d5f381f5cc715e2d42d7b7e7f707d542d2dfe02fa3138ec362daf3c6c9227ac2`; procCheck against v01 on 30 maps: 60/60
  identical to current, 60 wins, 0 timeouts, max first turn 168.2 ms, later 15.1 ms; playsAs v20: 6 of 6 games the
  same, told from 20 other versions. The kept copy
  `C:/Disk_D/Programming/CG/cg-contest-code-royale/artifacts/d5f381f5/Player.java`.

## 2026-11-17 — After the v20 freeze: the checks in the main checkout; its `build/submit` still holds v19's artifact

The freeze is commit 4c803b6 (83 files: the study, the experiment, the version, the tool's fix), and the tool
fast-forwarded master in the main checkout to it (its tracked files were clean). From the worktree, with nothing else
running:
- `./gradlew -p <main checkout> test`: 175 tests, 0 failures, 0 skipped. `python -B -I -m unittest discover -s
  tools/tests`: 91 OK. The visualizer's tests: 18 pass.
- `./gradlew -p <main checkout> submit` **did not rebuild the artifact there**: `FileMerger` could not rename
  `build\submit` to `build\submit.old` (a sharing violation, twice, minutes apart), so the old folder stayed whole, as
  the build is written to leave it, and the main checkout's `build/submit/Player.java` is still v19's artifact
  (`1653f9f9…`, 90,189 characters). No file of that folder is open in any process (Windows' Restart Manager lists none)
  and no process has its working directory under the main checkout's `build`, which leaves a handle on the folder
  itself: a program that watches it, such as an editor or an app with `Player.java` open. Nothing was closed or killed,
  and the holder is not identified.
- The artifact does not rest on that build: the freeze's clean export of the committed tree rebuilt `d5f381f5…`; the
  worktree's `build/submit/Player.java` and the kept copy `artifacts/d5f381f5/Player.java` are those bytes (sha256
  checked, 91,500 characters, build `727da56d`, `PARAMS = ""`); the main checkout is at the same commit with a clean
  status.
- For the upload the file to paste is the kept copy, `artifacts/d5f381f5/Player.java`. By the rule of 2026-11-10
  `tools/arena.py follow v20` does not take a `build/submit/Player.java` that holds another label's bytes and looks
  among the kept copies for the file that plays as v20; that was not run here (no network tool was).
- The freeze itself: the real run took 84 s and repeated the rehearsal step for step (procCheck's later turns at most
  15.1 ms this time, 10.0 in the rehearsal).

## 2026-11-17 — v20's three Gold uploads (23.67, 25.59, 24.38; P1: v20 selected, no gain shown), the forward check and what the towers in the gaps did on the arena

The user's "загрузил 3 загрузки новой версии" (they ran `python -B -I tools/arena.py follow v20 --selected v19` in the
main checkout before each paste). What the tool recorded, what was measured afterwards and where it is written.

- **Uploads** (`docs/BOTS.md`, Uploads; `docs/data/arena-uploads.json`; `checks/arena.log` of each upload). The artifact
  `d5f381f5…7ac2` (build `727da56d`, config `243622dc`) three times:
  - upload 1, agent 6891034 (submission 41733741): at 11:46:43 the tool found that the main checkout's
    `build/submit/Player.java` was v19's artifact and did not take it; it found the kept copy by its play at 11:46:52,
    saved v19 upload 3 (124 games), named the copy at 11:47:42; pasted 11:50:03, registered 11:50:44 on game
    923082642; complete 12:30:54: **23.67**, rank 7/348; 91 games, 61 won (98 and 64 with the seven it played until
    13:14); `cgAttribute` SAME 91/91 (20,300 turns);
  - upload 2, agent 6891820 (submission 41734545): the copy named 12:50:35, pasted 13:14:01, registered 13:14:48 on
    game 923172622; complete 13:56:04: **25.59**, **rank 1/348**; 93 games, 60 won (107 and 63 with the 14 it played
    until 21:00); SAME 93/93 (20,450 turns);
  - upload 3, agent 6894506 (submission 41738830; the live entry): pasted 21:00:04, registered 21:00:52 on game
    923577515; complete 21:36:07: **24.38**, rank 4/347; 90 games, 55 won; SAME 90/90 (19,512 turns).

  The placements took 40, 42 and 35 minutes. The rule of 2026-11-10 worked as written: a `build/submit` holding
  another label's bytes was named and left alone, and the kept copy was the file of all three pastes.
- **The code of the later games** (`arena.sh`, step 4): `cgAttribute` against the kept copies on the whole manifests:
  v20 upload 1 SAME 98/98 (21,902 turns), upload 2 SAME 107/107 (23,882), v19 upload 3 SAME 124/124 (27,523).
- **P1** (`python -B -I tools/arena_compare.py --candidate v20 --selected v19`, exit 0; `docs/arena-uploads.md`,
  Eighteenth candidate): Gold's scale refitted at 3.59 on 27 uploads; v20 mean 24.55 (SD 0.97), performance
  24.57 ± 0.47 (295 games); v19 25.09, 25.59 ± 0.45 (304 games, with the 34 its upload 3 played afterwards); −0.54
  against −M −2.46, −1.02 against −2 SE −1.30: not clearly worse, **v20 selected**. After the first placement: upload
  again (−1.42); after the second: the verdict already (24.63, −0.46; −0.89 against −1.47). Gold's own M 1.68 on 17 df
  (pooled SD 0.84); the next candidate's early rollback below 19.62. **No gain is shown**: both measures are below
  v19's. On the placement games alone (the same model, computed apart) 24.62 ± 0.49 against 25.26 ± 0.48,
  −0.64 ± 0.68; the 55 games after the placements are all against Yizhi1026's successive versions (v19 20 of 34, v20 6
  of 21).
- **The proxy's forward check** (PV7; `docs/data/exp-2026-11-17-press-towers/arena.sh`, step 1; `forward.json`):
  `cgCounter` with v19 and v20 on v20's own games, 293 scripts: the recorded v20 less the proxy's v19 on turns 0-49 is
  +0.283 HP (−0.022..+0.588) against G6's −0.229 (−0.502..+0.044): the intervals overlap by 0.07, the check agrees by
  its rule, the signs differ; turns 0-99 +0.369 (−0.236..+0.973); the cover 100.00 % against 99.96 %.
- **The arena-side measures** (`arena.sh` steps 2 and 3, `arena.py` → `arena.txt`, `arena_more.py` → `arena-more.txt`;
  the v13 study's probe unchanged on v20's 295 games and v19's 304; `cgAttribute -Pbot=v19` on v20's games):
  - v19 would command otherwise in 232 of the 295 games, on 1,491 turns; the first difference at turn 45 (median;
    quartiles 21 and 66): a BUILD against a MOVE in 80 games, another MOVE in 79, a BUILD of another site in 72;
  - the gate is open in 148 games; in the hold at a covered free site within 220 a tower on a free site on 1.62 turns
    a game against 0.11, towers built there 0.42 against 0.11; own towers at turn 150 4.44 against 4.18 (+0.26,
    +0.03..+0.48); the second barracks 74.9 % against 65.1 % of the games (+9.8, +2.2..+16.8);
  - our queen's deaths 14.8 % → 10.5 % (−4.3 points, −9.6..+1.1), 31 against 45; with a booming opponent 27 of 119
    against 35 of 128; without enemy giants 12 of 222 against 26 of 232;
  - lost races 23.0 % → 27.8 % (+4.8, −2.4..+11.6), 82 against 70; of 214 races each v20 wins 132 and v19 144; within
    5 HP 25 won and 37 lost against 51 and 27;
  - won 61.7 % against 62.2 %; the opponent's rating 22.35 against 23.28 (−0.94, −1.61..−0.30); at v19's performance
    the field expects 198.0 wins, v20 won 182; against the nine opponents both met five times or more, at v20's mix,
    51.6 % against 51.1 % won; against the rest of the field 72.9 % of 140 games against 81.8 % of 88;
  - HP to enemy towers in 9 games (161 HP) against 12 (92 HP): four races where the queen stood at an own tower in an
    enemy tower's range for 14 to 41 turns, four races lost by less than the towers took; v19 commands the same there.
- **The Gold boss** (agent 1886843, rated 27.34-28.84 at the day's fetches): 24 games, twelve won (one of two, seven
  of nine with a kill at turn 34, four of thirteen); eleven races lost at turn 250, three of them by 5 HP or less; one
  death at turn 147. In all 46 games against it, 16 won.
- **Equal scores** (`docs/rules/inferred.md`): twelve more games (eleven of v20's and one of v19 upload 3's later
  games), five ranked wins as player 0 and seven losses as player 1; player 0 is ranked first in all 55 known games.
- **Found on the way**: `arena.py`'s rating bands began at 0 and dropped the games against players the referee removes
  on turn 0, who are rated below 0 at the fetch (two of v19's games, one of v20's); the lowest band now starts below.
- **Records**: `docs/BOTS.md` (v20's version row, the upload rows, the artifact row), `docs/arena-uploads.md`,
  `docs/local-screen.md` (v20's row), `docs/rules/inferred.md`, `docs/STATUS.md`, `docs/SUMMARY.md`, `docs/PLAN.md`,
  the experiment's README (On the arena), `docs/bot-architecture.html` (v20 is the selected version). The follow tool
  wrote its `docs/data` files in the main checkout; their copies are in this worktree, and the main checkout's are
  left for the user's go-ahead before a merge. The raw probe outputs are in `replays/study/gold-v20-2026-11-17/`
  (gitignored; copied to the main checkout).
- Next: the choice of the next candidate, screened against v20; G6 reads v20's 293 Gold scripts. From these games:
  the queen under an enemy tower's fire, the equal scores as player 1 and the close races.

## 2026-11-17 — The next candidate after v20: towers before the second mine against an early barracks (`docs/data/study-2026-11-17-after-v20/`)

The user's "Да, выбирай" after the merge of v20's upload records (master at 06db185; the forced run of the whole suite
in the main checkout, `./gradlew -p <main> test --rerun`: 175 tests, 0 failures, 4 min 51 s; a plain `test` had answered
UP-TO-DATE with the morning's results). No P2 block was used and v20's own 293 scripts were not read by a pilot arm.

- **Where v20 loses** (`losses.py` → `losses.txt`, on the probes of the experiment's `arena.sh`): 113 losses of 295, 31
  deaths and 82 races; 37 races lost within 5 HP and 23 within 2 (seven equal scores as player 1, nine by one point);
  v19 lost 27 within 5 and won 51, v20 won 25.
- **The opponent's opening**: against a knight barracks built on turn 0 or 1 v20 won 7 of 26 games (26.9 %); 15 of
  24 against one on turns 2-5, 53 of 79 on turns 6-11, 98 of 157 on turns 12-24. The barracks-first wave reaches the
  queen at turn 19.2 with 1.15 own towers (the second stands at 21.5) and takes 4.04 HP before turn 25; with one tower
  at the contact (22 games) 5.68 HP on turns 0-49, with two (4 games) none. Yizhi1026 took 10 of its 11 such games; it
  had opened with two mines against v19 (33 won of 53). v20's rating without the 26 games: 25.07 ± 0.49 (24.58 with
  them); v19's without its 10: 25.67 (25.59).
- **The pilot** (`pilot.patch` on 06db185: `RUSH_TURN`, `RUSH_TOWERS`, `RUSH_UNTIL`, `RUSH_MODE`; removed after the
  runs; `MainBotTest` passes with it). Local opponents by parameters: `rush6` =
  `field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6`, `rush` = `field?MINES_FIRST=0,KITE=1,TOWER_HP=700`.
  `OUT=replays/bench/study-2026-11-17-after-v20/dev-1 bash docs/data/study-2026-11-17-after-v20/sweep.sh ARM...` for
  seven arms (set 1), `BASE=2` for the chosen one, `boss` on 200 maps, `proxy.sh` three times (2,245 development
  scripts), `mech.sh` (400 probe games against `rush6`), `tables.py` for `sweep.txt` and `proxy-table.txt`.
  - `RUSH_TURN=30,RUSH_MODE=2` (the second mine waits for two towers once an enemy knight barracks is seen; the
    barracks keeps its place): the mirror 0 of 1,000 maps changed; `rush6` +9.55 pp (+6.96..+12.14) and +9.30 pp
    (+6.71..+11.89) on sets 1 and 2; `rush` +0.35 and +1.00 pp; `rival1`, the flood opponent, `field` and `boss`
    unchanged. The proxy: 115 scripts changed, −3.08 ± 0.87 HP on turns 0-49 there, one tower or none at the first
    contact 79 → 2, our first release 4.25 turns earlier, the dealt damage of turns 0-49 level; −0.16 ± 0.05 over all
    scripts. The probe against `rush6`: 3.39 → 0.22 HP on turns 0-49, 0.72 fewer early releases, 2.92 HP less dealt,
    −4 % gold.
  - The forms that make the barracks wait (`RUSH_MODE` 1 and 3): the same HP saved, the first release 26-29 turns
    later, −2.2..−2.6 pp against `field` once the gate meets its opening and −1.5 pp against `rush`.
- **The choice**: towers before the second mine against an early barracks; a targeted fix under P2; expected
  (inferred) 7 of 26 → 13 of 26 on such games, about +0.3 rating points at v20's mix. Not chosen: leaving an enemy
  tower's range (the second candidate), the equal scores, the barracks' wait, the wider kiting, the gate at three
  mines, the archers, `SITE_NEAR` back to 50.
- **Records**: the study's README, `docs/STATUS.md` (Next step, Waiting on the user), `docs/SUMMARY.md`,
  `docs/PLAN.md`. The bot's sources are v20's (`git status` clean for `src`); the raw reports and csv files are in
  `replays/bench/study-2026-11-17-after-v20/` and `replays/study/after-v20-2026-11-17/` (gitignored; copied to the main
  checkout).
- Next: the experiment, on the user's go-ahead.

## 2026-11-18 — Towers before the second mine against an early barracks pass P2 as a targeted fix (`docs/data/exp-2026-11-18-rush-towers/`)

The user's "Да, начинай" (2026-11-18) on the candidate chosen by the study of 2026-11-17. Revision 06db185 with
uncommitted changes: `arms.patch` is the code the development runs played, `candidate.patch` the code the screen
played. The hypothesis, the predictions, the eight bars and the form rule were in the README before any run on the
fresh maps.

- **The flag as the arms ran** (`RUSH_MODE`, `RUSH_TURN`, `RUSH_TOWERS`, `RUSH_MINES`): an enemy knight barracks seen
  by turn `RUSH_TURN` latches a rush; until `RUSH_TOWERS` own towers stand and before turn 40, with `RUSH_MINES` own
  mines up, the ladder takes `MINES_FIRST` as built and its income target as met. Arms: M `RUSH_MODE=2` (mine,
  barracks, tower, tower, mine), M0 with `RUSH_MINES=0` (the pilot's), B `RUSH_MODE=1,RUSH_TURN=2` (the barracks waits
  too), T1 and T3 (`RUSH_TOWERS` 1 and 3). Opponents by parameters beside the panel: `rush6` and `rush` (the study's)
  and `rushF` = `rival1?MINES_FIRST=0,GIANTS=0` (R1's forward barracks first, no giants).
- **Development** (`bash docs/data/exp-2026-11-18-rush-towers/dev.sh`: sets 1 and 3-6, seeds BASE + 397 k, k < 500,
  both seats, 8 threads; `pooled.sh`, `sets_table.py`). On the four fresh sets pooled (2,000 maps), the arm less v20:
  - M: 0 maps of the mirror changed; `rush6` +8.72 pp (+7.44..+10.01; by set +8.85, +7.40, +12.50, +6.15); `rush`
    −0.06 pp (−0.49..+0.37); `rushF` +0.45 pp (+0.16..+0.74). M0 plays M's games everywhere and on set 1 repeats the
    pilot's three series game for game.
  - B: `rush6` +9.44 pp, `rush` −1.07 pp (−1.60..−0.55), no game against `rushF` changed; less M +0.71 pp
    (−0.16..+1.58) against `rush6`. T1: `rush6` −3.11 pp, `rush` −2.36 pp. T3: `rush6` +7.40 pp, and 220 maps of the
    mirror changed (S 0.4956).
  - Guards for M on set 3: `rival1`, the flood opponent, `field` and R0 play v20's games; `boss` on set 1 1.000 against
    1.000 (at 3 threads the pair was invalid: the `boss` process timed out on turn 1 in 10 maps of v20's series; both
    series rerun at 2 threads without a failure).
- **The proxy on the 2,245 development scripts** (`proxy.sh`; `proxy-dev.csv` sha256 `1426e171…`): M changes 115
  scripts and takes 3.08 ± 0.87 HP to knights off turns 0-49 there; one own tower or none at the first contact in 187
  scripts for v20's 264; our first release 4.25 turns earlier; −0.16 ± 0.05 HP over all scripts; the opponent's
  script off the record before turn 50 in 16.2 %. Two deaths on M's changed scripts against none, both long after the
  script left the record. B: 89 changed, −3.39 ± 0.94, the first release 27 turns later. T1: +0.35 ± 0.89. T3: −1.55 ±
  0.44 on 271.
- **The mechanism against `rush6`** (`mech.sh`: the study probe, 400 games): won 0.899 → 0.955; HP to knights on turns
  0-49 3.39 → 0.22; releases before turn 50 3.19 → 2.47; HP dealt over the game 15.77 → 12.85; gold 872 → 838 (−4.0 %).
- **Predictions**: eight of nine held (no map of the mirror, `rush6` +7..+11 pp, `rushF` within ± 4 pp, one tower
  under half, three no more than two, the barracks' wait level against `rush6` and lower against `rush`, the proxy
  −2.5..−3.5 HP, G6 −0.2..−0.6 HP); `rush` came out at −0.06 pp for the predicted 0..+1.5. **The bars**: M passes all
  eight. By the form rule M goes to the screen: B is under the 1.5 pp margin against `rush6` and 1.01 pp below M
  against `rush`.
- **The flag reduced to one parameter** before the screen: `RUSH_TOWERS` (0 off; 2 is arm M), with the latch's last
  turn (30) and the cap (40) as constants and the first mine always kept; arm B's branch, `RUSH_MINES` and `RUSH_TURN`
  left the code. `current?RUSH_TOWERS=2` repeats arm M in six replayed series (6,000 games) and on all 2,245
  development scripts of the proxy. `StrategyParamsTest.rushTowersPutTheTowersBeforeTheSecondMine` (both seats) pins
  the order, the latch's last turn and the cap.
- **The screen** (`ARM=RUSH_TOWERS=2 K=14 bash docs/data/exp-2026-11-18-rush-towers/screen.sh`, then the wave-lead
  experiment's `quiet.sh` on four reports; PV3 screen block 14, control v20), as a targeted fix:
  - direct: S 0.5000, 0 of 2,000 maps changed;
  - G2 `boss`: 1.0000 against 0.9990 (+0.10 pp). `boss` opens with its barracks, so the rule acts in all 1,000 games;
    v20's queen dies at turn 49 on one map;
  - G4 `field` and G5 `rival1` (run as for a strategy candidate): Δ 0.0000 each (one `field` game of 4,000 differs);
  - G6 on v20's 293 Gold scripts: −0.44 HP to knights on turns 0-49 (−0.67..−0.21) against the limit +0.5; the cover
    100 % against 100 %; the opponent's script off the record before turn 50 in 5.8 %; 29 scripts change (Yizhi1026
    11, gpoussel_ 5, Neumann 3), 5.28 → 0.79 HP on turns 0-49 there, one tower or none at the first contact 25 → 3;
    expected points +0.35 as context;
  - G0: no error, timeout or extra line in 25,000 games; the slow turns at 8 threads (`field` 6, `rival1` 12, flood 19,
    `rushF` 15) repeated at 2 threads: the same 16,000 games, no slow turn;
  - beside the gates: `rush6` 0.9437 against 0.8719, +7.19 pp (+5.89..+8.49); `rushF` +0.29 pp (+0.08..+0.49); the
    flood opponent plays v20's games.
  **Pass; the local champion by P2.** One arm on the block, so no final evaluation; the 0.60 recommendation does not
  apply to a fix that leaves the mirror alone.
- **Found on the way**: `boss` is a barracks-first opponent, so G2 is not neutral for this rule; the screen's
  `cgCounter` run covers the development scripts too, which gave the reduced flag's identity with arm M for free.
- **Checks**: `./gradlew test --rerun` in the worktree, 176 tests, 0 failures, 1 skipped; `python -B -I -m unittest
  discover -s tools/tests`, 91 OK; the visualizer's tests, 18 pass; `./gradlew procCheck -Pparams=RUSH_TOWERS=2` on 30
  maps against v01 and against `boss`: 60/60 wins each, `sameAsCurrent` 120/120, no timeout or SLOW line (the artifact
  has 92,016 characters of 100,000, build `dd977425`); `git diff -- src` is `candidate.patch` byte for byte after the
  checks.
- **Records**: the experiment's README, `docs/data/seed-ledger.json` (block 14; the next is 15), `docs/STATUS.md`,
  `docs/SUMMARY.md`, `docs/PLAN.md`. The raw reports are in `replays/bench/exp-2026-11-18-rush-towers/` (gitignored;
  copied to the main checkout). Nothing is committed; `RUSH_TOWERS` is 0 by default, so `current` plays as v20.
- Next: the user's decision on the freeze (v21) and the upload.

## 2026-11-18 — Before the v21 freeze: the tests that assumed v20's opening

The user's "Да, v21" on the candidate that passed P2 as a targeted fix (the entry above). Before the freeze command,
with nothing running:
- **The code is the screened one.** `git diff -- src/main` is the bot's part of
  `docs/data/exp-2026-11-18-rush-towers/candidate.patch` byte for byte; nothing left `current` after the screen.
- **A trial run of the whole suite with v21's default** (`RUSH_TOWERS=2` set by hand in `cr.bot.current.Params`, then
  restored from a copy, byte for byte): 18 failures, 14 of them the version-chain tests the freeze rewrites
  (`MainBotTest`'s thirteen, `BotFactoryTest.frozenSnapshotIsIndependentOfLiveDefaults`). The other four assumed v20's
  opening and now spell it out as `RUSH_TOWERS=0`: `StrategyParamsTest`'s `ANCHOR_PLAIN` (its positions show an enemy
  knight barracks: `waveAnchorKeepsTheTowerTargetsBack` expects a mine on a gold site in the mine phase and
  `waveLeadLeavesTheFirstTowerOnlyWhenTheWaveWouldBeatTheSecond` the top-up while the ladder's next is a mine, where
  the rule puts a tower); `RoutePlannerTest`'s `V02` (a captured position carries no turn number, so the rule reads its
  enemy barracks as an early one); `StallScanTest`'s two audit games with the straight walk (v01 builds its barracks
  early); and `CgAttributeTest.anArtifactOfTodaysSourcesIsToldByItsMarker` (`RUSH_TOWERS=0` added to its v16
  parameters; it passed without). With the pins the trial run fails only the fourteen; with v20's defaults all 176
  tests pass (1 skipped).
- **What the failures show about the rule**: inside its window the ladder builds a tower where v20 would build a
  mine, on a gold site too, and with one tower up and a wave in sight v18's `WAVE_LEAD` leaves the first tower for the
  second, because the ladder's next is now a tower. Both are the rule as screened; the route planner's two stall
  fixtures stay walked around with the rule on (`StallScanTest`'s games at today's defaults).
- **A dry run of the freeze** showed the transformations as for v18-v20; no rehearsal on a snapshot (nothing in the
  tool is new, and the field changes its default for the first time).
- **Expected at the upload**: `playsAs` cannot tell v21 from v20, since no mirror game differs; `tools/arena.py follow
  v21` warns about that and goes on, and the artifact's bytes and the build marker tell the builds apart.
- The records of the frozen state (`docs/STATUS.md`'s next step, `docs/SUMMARY.md`, `docs/PLAN.md`, the experiment's
  README) were written before the command, so that they are in the freeze commit with the study and the experiment.

## 2026-11-18 — Freeze v21: the towers before the second mine against an early barracks (once an enemy knight barracks has been seen by turn 30, the second mine waits until two own towers stand: mine, barracks, tower, tower, mine) (RUSH_TOWERS=2); frozen by `tools/freeze.py`

The user's decision. `tools/freeze.py v21 "RUSH_TOWERS=2" --block 14` (experiment
  docs/data/exp-2026-11-18-rush-towers): the defaults in `cr.bot.current.Params`, the copy `cr.bot.v21` (GreedyBot,
  RoutePlanner, Params, the diff against `current` that every frozen copy has), `versions/v21.properties` (the fields
  of the new Params with their defaults; v20's chain through restricted()), `BotFactory`, `LocalGames` with the
  visualizer's fallback and docs, the version ranges of `.ai/project.md` (`AGENTS.md` regenerated from
  `.ai/project.md` by the kit's synchronizer), the version-chain tests (`withDefaultsCurrentPlaysAsV21`, v20's test
  renamed, the old values appended to the older parameter strings, the chain in `BotFactoryTest`, `LocalGamesTest`).
  the targeted tests pass. current at its defaults repeats v21's mirror game for game on the 100 development maps 1 +
  397 k (0 of 200 games differ). `./gradlew submit`: 92003 characters of 100000, build `d8e9656f`, config `8ebe5650`,
  sha256 `51884f989e8670675daf9a0012c7616331faeda169bf69b8729d7df1cf675ce2`; procCheck against v01 on 30 maps: 60/60
  identical to current, 60 wins, 0 timeouts, max first turn 179.1 ms, later 9.8 ms; playsAs v21: 6 of 6 games the
  same, told from 20 other versions. The kept copy
  `C:/Disk_D/Programming/CG/cg-contest-code-royale/artifacts/51884f98/Player.java`.

## 2026-11-18 — After the v21 freeze: the checks in the main checkout; `playsAs` and a version the mirror does not tell from its predecessor

The freeze is commit e17972b (63 files: the study of 2026-11-17, the experiment, the version, the four tests' pins), and
the tool fast-forwarded master in the main checkout to it (its tracked files were clean). The run took 137 s (the
targeted tests 28 s, the identity 15 s, the artifact with `procCheck` and `playsAs` 79 s, the export and the commit
11 s) and needed no second attempt. From the worktree, with nothing else running:
- `./gradlew -p <main checkout> test --rerun`: 177 tests, 0 failures, 0 skipped (4 min 17 s). `python -B -I -m unittest
  discover -s tools/tests`: 91 OK. The visualizer's tests: 18 pass.
- `./gradlew -p <main checkout> submit` rebuilt the artifact there: the main checkout's `build/submit/Player.java`, the
  worktree's and the kept copy `artifacts/51884f98/Player.java` are the same bytes (sha256 `51884f98…5ce2`, 92,003
  characters, build `d8e9656f`, config `8ebe5650`, `PARAMS = ""`).
- **`playsAs` does not tell v21 from v20.** `./gradlew playsAs -Pfile=artifacts/51884f98/Player.java -Pas=v21`: 6 of 6
  games the same, told from 20 other versions, `notToldFrom: ["v20"]`; v20's kept copy (`d5f381f5`) plays as v21 in 6 of
  6 games as well. No map among the 150 it scans tells the two apart: the rule acts only against a knight barracks
  seen before our second mine, which neither version builds. `tools/arena.py follow v21` prints a warning for that and
  goes on; it passes over v20's file because those bytes are registered to v20, and the build marker of the first
  finished game (`d8e9656f` for v21, `727da56d` for v20) tells the builds apart. No network tool was run here.
- **Found on the way**: the tool wrote "Previous local champion: v20 (? to 2026-11-18)" into `docs/STATUS.md`. Its
  pattern asked for the date on the same line as "frozen", and v20's bullet was wrapped between the two. The line is
  corrected and the pattern takes any whitespace (`tools/freeze.py`, a case in `tools/tests/test_freeze.py`; the tools'
  91 tests pass). The tool's DEVLOG entry came with LF into the CRLF file; the working copy is normalized (the same
  blob for Git).
- These follow-ups (this entry, two lines of `docs/STATUS.md`, the tool's pattern with its test) are a commit of
  their own after the freeze, made on the user's request.
- For the upload the file to paste is the kept copy, `artifacts/51884f98/Player.java` (the main checkout's
  `build/submit/Player.java` holds the same bytes), after `python -B -I tools/arena.py follow v21 --selected v20` from
  the main checkout.

## 2026-11-18 — v21's Gold uploads (24.78, 26.09, 25.16, 26.03; the first of five cut short; P1: v21 selected), the forward check and what the rule did on the arena

The user's "сделал несколько загрузок. Но после первой случайно перезапустил следующую, поэтому в первой около 10+ игр,
может её удалить, а оставить 3 последние (может переименовать их)". `tools/arena.py follow v21 --selected v20` had run
in the main checkout for every paste; nothing was fetched or run on the network here.

- **What the registry held**: five uploads of v21, not four. Upload 1 (agent 6895675, pasted 02:59:22) was replaced
  after 82 seconds by upload 2 (6895677, 03:00:44): 11 games, all won, `"placement": {"score": null}`. Uploads 2 to 5
  are whole placements of 90 games: 24.78 (rank 2 of 347), 26.09 (rank 1), 25.16 (rank 2) and 26.03 (rank 2), each
  SAME 90/90 against the kept copy `artifacts/51884f98/Player.java`. The four stand; "the last three" would have left
  out the lowest of them.
- **The upload cut short is kept, not deleted.** The tool's report after each placement was "pending: wait for the
  placement (v21/upload-1 has no placement score yet)": `tools/arena_compare.py` read an upload with no score as one
  still placing, and a replaced agent never finishes. It now reads an entry with `replaced` and no placement score as
  cut short: no score, in no mean and no M, not waited for, its games in the ratings, as an upload ended by a
  promotion (`cut_short`, the labels' `cutShort`, "cut short" in the printed table; a case in
  `tools/tests/test_arena_tools.py`, 92 tools tests). `docs/arena-uploads.md`, Procedure, item 11 records the reading.
  The registry and the follow tool's files are untouched; deleting the upload and renumbering the other four would
  mean editing five registry entries, five folders, their manifests and logs by hand and losing 11 replays. The
  choice is left to the user.
- **P1** (`python -B -I tools/arena_compare.py --candidate v21 --selected v20` from the worktree, on the main
  checkout's registry and manifests copied byte for byte): mean 25.52 (SD 0.65) against v20's 24.55, +0.97 against
  −M = −2.46; performance 25.80 ± 0.41 on 371 games against 24.56 ± 0.47, +1.23 against −2 SE = −1.24 (25.74 ± 0.41 on
  the 360 placement games). Not clearly worse: **v21 is the selected version.** Gold's scale 3.56 on thirty-two
  uploads; Gold's own M 1.63 on 20 df; the next candidate's early rollback line 20.59.
- **The data** (`bash docs/data/exp-2026-11-18-rush-towers/arena.sh`, 2 minutes: `cgCounter` with v20 and v21 on
  v21's games, the v13 study's probe on them, `cgAttribute -Pbot=v20` on the five uploads, `cgAttribute` against the
  kept copy on upload 1's games: SAME 11/11, 2,167 turns) and `arena.py` → `arena.txt` (the press-towers experiment's
  loader, the study's opening classes, the ratings by `arena_compare`'s functions).
- **The forward check (PV7)**: −0.117 HP to knights on turns 0-49 (−0.224..−0.011) on v21's 367 scripts against G6's
  −0.444 (−0.675..−0.213): agrees, the same sign, an overlap of 0.011.
- **The rule on the arena**: v20 would print the same commands in 363 of the 371 games. In the 8 where it would
  not, v21 builds the knight barracks on a turn from 1 to 5 where v20 builds the second mine. 7 of the 8 won (v20
  won 9 of the 29 games the arm changes for it); no HP lost to knights on turns 0-24 (4.55); two own towers at the
  first contact in 8 of 8 (one or none in 25 of 29); the second tower at turn 15.6 (21.5), the first release at 4.2
  (9.2). The price: the second mine at turn 31.5 (3.9), gold by turn 100 326 against 369, 2.25 releases before turn
  50 against 3.17; the game's gold level. The opening came in 6 games on turn 0 or 1 (26 on v20's day; no game
  against Yizhi1026), so the rule's part is about +0.2 rating points and the +0.97 is the day's: the seven placements
  of v20 and v21 average 25.10 (SD 0.89), v19's mean.
- **Also in the games**: the knight barracks of turns 2-5 the rule does not answer (43 games, 39 against NitMpez: 29
  won, 12 of the 14 lost races within 5 HP); thirteen equal scores, six ranked wins as player 0 and seven losses as
  player 1, nine against NitMpez (`docs/rules/inferred.md`: sixty-eight games now, all ranked for player 0; every
  saved battle list gives both players position 0); the close races 51 won and 27 lost with v20's play (v20: 25 and
  37); 52 deaths (14.4 %), 20 against Nagatsuka_Akiya; the Gold boss met 27 times, 13 won (73 and 29 in all); the
  referee removed the opponent in four games.
- **Found on the way**: `import arena` in the experiment's `arena.py` took `tools/arena.py` once the tools' folder
  was first on the path; the press-towers loader is loaded by its file path now.
- **Records**: `docs/arena-uploads.md` (item 11, the nineteenth candidate), `docs/BOTS.md` (v20's and v21's rows,
  `current`, five upload rows, the artifact rows), `docs/rules/inferred.md`, `docs/local-screen.md` (v21's row),
  `docs/STATUS.md`, `docs/SUMMARY.md`, `docs/PLAN.md`, the experiment's README (On the arena),
  `docs/bot-architecture.html` (v21 is the selected version). The follow tool's `docs/data` files are copied from the
  main checkout, whose copies are left for the user's go-ahead before a merge. The raw probe outputs are in
  `replays/study/gold-v21-2026-11-18/` (gitignored; copied to the main checkout).
- Next: the user's word on the upload cut short; then the choice of the next candidate, screened against v21 (G6 reads
  v21's 367 Gold scripts).

## 2026-11-18 — The upload cut short stays: the user's "Оставить как есть"

Asked whether to delete v21 upload 1 and renumber the other four, the user chose to keep the record as it is.
- **P1** (`.ai/project.md`, the row on following a placement; `AGENTS.md` regenerated by the kit's synchronizer): an
  upload whose agent the next paste in the same league replaced before its placement ended has no placement score,
  counts for no mean and no M, its games count for the ratings, and its registry entry stays. This is the reading
  `tools/arena_compare.py` has had since the entry above; `docs/arena-uploads.md`, Procedure, item 11 names the
  decision.
- **Records**: `docs/STATUS.md` (the question left Waiting on the user), `docs/SUMMARY.md`, `docs/PLAN.md`, the
  experiment's README. The registry, the manifests and the 11 replays are untouched.
- Next: the choice of the next candidate, screened against v21, on the user's go-ahead.

## 2026-11-18 — The next candidate after v21: archers against the enemy's giants, their gold kept from the sighting (`docs/data/study-2026-11-18-after-v21/`)

The user's "Выбери следующего кандидата для улучшения бота" after the commit of v21's upload records (a885694, the
worktree `next-bot-improvement-candidate-47c3d5`). A study, no P2 block; v21's own 367 scripts were read by no pilot
arm; the bot's code in the tree is v21's (the pilot's flags are in the study's `pilot.patch`). Its README has the
method, the tables and the limits; here the course of the work.

- **The data in the worktree**: the probes of v20's and v21's Gold games and the screen's `proxy-v20.csv` copied from
  the main checkout (`replays/study/gold-v20-2026-11-17`, `gold-v21-2026-11-18`,
  `replays/bench/exp-2026-11-18-rush-towers/screen-14/`); `./gradlew classes` before the probe (`compileJava` alone
  leaves the versions' parameter snapshots out of `build/resources`: "no parameter snapshot for v21").
- **Where the play loses** (`losses.py`, `giants.py`, `standoff.py`): v21's 371 games and the 266 of v20 its rule would
  not change, 637 games, 219 losses (81 deaths, 138 lost races). The opponent trains giants in 190 games: 85 losses, 53
  deaths; 2.08 giants a giant game, 1.90 own towers a giant; won 82.6 % with one or two towers lost to giants and
  41.5 % with three or more; the giant barracks on turn 54 / 69 / 94, the first giant's training 9 / 14 / 20 turns
  later, our first tower lost 26 / 32 / 38 turns after that; we hold 42 gold then (below 100 in every game). No giants
  but four enemy mines before turn 120: 132 games, 48 losses; neither: 315 games, 86 losses, 80 of them races. The
  standoffs: 67 games, 29 lost, 22 by two points or fewer. Enemy towers' fire: 20 games, eight races lost by less than
  the towers took.
- **The top of Legend** (`legend.py`, `budget.py` on the probe of `replays/cg/legend-top`, 88 games): a text search
  for `BARRACKS-ARCHER` found it in 80 of the 88 files, which I first read as archers being the standard answer; the
  probe shows no archer training at all (the players walk with `BUILD <site> BARRACKS-ARCHER` and change the kind before
  the touch), giants on 18 of 176 sides, and the sides facing them winning 11 of 18. What differs is the economy:
  income 6.93 at turn 50 with 3.14 mines and towers at 477 HP, against our 4.18, 2.13 and 604; the third mine on turn
  31 against our 91 (our opponents' 47).
- **A giant boomer** (`probe.sh`, `oppprofile.py` → `gboom-profile.txt`): R1's giant barracks stands on turn 104 and
  v21 wins 84 % against it. Five settings of the field ladder were profiled with v21 on 100 development maps; the
  first, `rival1?TOWERS=2,INCOME=15,GIANT_TURN=50` (the flood opponent with R1's two giants from turn 50), has the Gold
  giant users' fingerprint: the barracks on 54 / 62 / 73, 1.98 giants, 4.35 own towers lost a giant game, our deaths
  29.3 %, its income 6.4 at turn 100; v21 scores 0.691-0.714 against it.
- **The pilot** (`pilot.patch` on a885694: `ARCHERS`, `ARCHER_HOLD`, `ARCHER_PER_GIANT`, `ARCHER_OUT`, `ARCHER_PRIO`,
  `ARCHER_SAVE`; the archers of `docs/data/exp-2026-11-17-press-towers/archers.patch` ported by hand, the old patch does
  not apply; removed after the runs). `OUT=replays/bench/study-2026-11-18-after-v21/dev-1 bash
  docs/data/study-2026-11-18-after-v21/sweep.sh ARM...` for 26 arms on set 1 (the opponents `v21 gboom rival1 flood`),
  `BASE=2`, `3`, `4` for `ARCHERS=1` and `ARCHERS=1,ARCHER_HOLD=1`; `tables.py` → `sweep.txt`.
  - `ARCHERS=1`: +2.95 pp against the giant boomer over the four sets (+1.42..+4.48; +5.15, +0.60, +1.45, +4.60),
    +2.29 pp against `rival1`; no map of the mirror and no game against the flood opponent changes.
  - The probe showed why it is late: the archer barracks stands 7 / 14 / 23 turns after the giant barracks, the first
    archers' training starts 12 / 20 / 30 turns after the first giant's, waiting for its 100 gold. `ARCHER_HOLD=1` (the
    knights leave 100 gold from the sighting until the first archers are in training): 1 / 6 / 13 turns, and +4.71 pp
    over the four sets (+3.12..+6.30; +7.05, +2.90, +2.45, +6.45), +2.19 pp against `rival1` (+1.04..+3.33); own
    towers lost a giant game 4.35 → 1.96, deaths 27.5 % → 17.0 %, kills 33.0 % → 27.5 %, knight releases 8.7 → 6.7,
    the opponent's income at turn 100 6.4 → 8.9.
  - A reserve always kept (`ARCHER_HOLD=2` +1.50 pp, `ARCHER_SAVE=100` level in the probe), the barracks before the
    top-ups (`ARCHER_PRIO=1` +2.40), archers only for giants out (`ARCHER_OUT=1` +2.35), two releases a giant (+4.40;
    +6.85 with the hold): no better than the hold alone on set 1.
  - The parameters: `INCOME_TARGET` 4 / 5 / 6 0.4885 / 0.4660 / 0.4235 against v21, `MINES_FIRST=3` 0.3350, `DEAD_HP`
    600 / 500 / 400 0.4570 / 0.3915 / 0.3445, `TOWER_HP` 600 0.4515, `PRESS_MINES=3` 0.5040, `KITE_SIM_TOP=16` 0.5130
    (+2.65 pp against the flood), `MAX_TOWERS=8` 0.4585, `BARRACKS_AFTER_TOWERS=3` 0.5195, `TRAIN_NEAR=0` 0.4100.
  - The slow turns of the reports are not judged (8 threads beside Python; a pilot).
- **The proxy** (`proxy.sh`: `cgCounter` with v21 and the two arms on the 2,538 scripts of v11-v20, 110 s;
  `proxy_split.py`): over all scripts the hold read 7 deaths against 33, which is the home-script bias again (v20's
  scripts are v21's own play: 1 death against 19 there). On the third-party scripts of v11-v19 (429 changed of 2,245):
  +2.79 ± 1.49 HP at the script's end, −3.06 ± 1.40 HP to knights from turn 100 on, 6 deaths against 14; without the
  hold +0.84 ± 1.69 and 11 against 14. Turns 0-49: no change.
- **The choice**: archers against the enemy's giants with their gold kept from the sighting; a targeted fix under P2
  (0 of 2,000 mirror maps changed); expected (inferred) +0.1..+0.3 rating points, from 2-6 points more in the giant
  games (30 % of the games). Not chosen: the economy (no form that does not lose locally), leaving an enemy tower's
  range (the second candidate or a rider), the standoffs (no lever, no instrument), the wider kiting (its worst turn),
  the gate at three mines and the other parameters (level or below).
- **Records**: the study's README, `docs/STATUS.md` (Next step, Waiting on the user), `docs/SUMMARY.md`,
  `docs/PLAN.md`. The bot's sources are v21's (`git status` clean for `src`; `git apply --check` passes for
  `pilot.patch`); the raw reports, probes and the csv are in `replays/bench/study-2026-11-18-after-v21/` and
  `replays/study/after-v21-2026-11-18/` (gitignored; copied to the main checkout). Nothing is committed.
- Next: the experiment, on the user's go-ahead.

## 2026-11-18 — Archers against the enemy's giants pass P2 as a targeted fix (`docs/data/exp-2026-11-18-archers/`)

The user's "Да, начинай" (2026-11-18) on the candidate chosen by the study of 2026-11-18, for the archers alone.
Revision a885694 with uncommitted changes: `arms.patch` is the code the development runs played, `candidate.patch`
the code the screen played. The hypothesis, the predictions, the eight bars and the form rule were in the README
before any run on the fresh maps.

- **A fact found before the arms were written** (`gbarracks.py` on the probes of the play's 637 Gold games): an enemy
  giant barracks is built in 211 games and trains no giant in 21 of them (YALOKGAR 9, Yizhi1026 4; idle for 150 turns
  or more in seven); where it trains, the first giant starts 9 / 14 / 20 turns after it (29 at 90 %, 35 at 95 %), later
  than 40 turns in five games. The pilot's hold would keep 100 gold idle for the rest of such a game: hence a limit.
- **The flags as the arms ran**: the pilot's (`ARCHERS`, `ARCHER_HOLD`, `ARCHER_PER_GIANT` and the three not used as
  arms) and two new ones, `ARCHER_HOLD_TURNS` (the hold ends N turns after the first sighting while no giant has
  been seen in training or out) and `ARCHER_SITE` (the barracks on the covered free site nearest the own tower the
  giant will reach first). Arms: H `ARCHERS=1,ARCHER_HOLD=1` (the pilot's), V = H with `ARCHER_HOLD_TURNS=40`, A (no
  hold), H2 (two releases a giant), S (the site). Opponents by parameters beside the panel: the study's `gboom`, the
  flood opponent, `rush6`.
- **Development** (`bash docs/data/exp-2026-11-18-archers/dev.sh`: sets 1 and 5-8, seeds BASE + 397 k, k < 500, both
  seats, 8 threads; `pooled.sh`, `sets_table.py`). On the four fresh sets pooled (2,000 maps), the arm less v21:
  - V: 0 maps of the mirror changed; `gboom` +6.28 pp (+4.60..+7.95; by set +6.25, +7.20, +6.10, +5.55); `rival1`
    +2.74 pp (+1.52..+3.96; by set +4.10, +3.70, +3.00, +0.15); no game against the flood opponent changed; our
    queen's deaths against `gboom` 25.5 % → 17.2 %. H plays almost the same games (V less H +0.00 and +0.06 pp) and on
    set 1 repeats the pilot's series game for game.
  - A: `gboom` +4.61 pp, `rival1` +1.43 pp; less H −1.66 (−2.93..−0.39) and −1.25 (−2.13..−0.37). H2: +6.91 and +1.82;
    less H +0.64 (−0.36..+1.64) and −0.85 (−1.51..−0.19). S: +6.00 and +1.12; less H −0.27 and −1.55 (−2.37..−0.73).
  - Guards for V and H: `field`, `rush6` (set 5) and `boss` (set 1, 2 threads) play v21's games; R0 +1.35 pp
    (+0.22..+2.48).
- **The proxy on the 2,245 development scripts** (`proxy.sh`, `proxy_table.py`; `proxy-dev.csv` sha256 `ffa7ddcd…`):
  V changes 428 scripts; on them the queen's HP at the script's end +2.85 ± 1.49, the HP to knights from turn 100
  −3.08 ± 1.40 and on turns 50-99 +0.09 ± 0.25, 6 deaths for v21's 14; nothing on turns 0-49; the opponent's script
  off the record before turn 50 in 16.2 %, as with v21. H repeats the pilot (+2.79 ± 1.49). V differs from H on 73
  scripts: +0.33 ± 0.66 HP at the end, +6.56 ± 3.31 dealt from turn 50 (biased). A +0.84 ± 1.69 with 11 deaths; H2
  +2.93 ± 1.43 with 4; S +1.67 ± 1.57 with 10.
- **The mechanism against `gboom`** (`mech.sh`: the study probe on 200 fresh maps, 400 games): won 0.641 → 0.730; own
  towers lost to giants a giant game 4.26 → 1.75 (giant games with no tower lost 26 → 141); our queen's deaths 28.2 %
  → 18.0 %; the first archers' training 1 / 5 / 12 turns after the first giant's (A: 14 / 21 / 29); our knight
  releases 8.6 → 7.0; the kills 35.8 % → 27.5 %; the opponent's income at turn 100 6.5 → 8.6.
- **More giants** (added after the bar; `pool-many.txt`, `mech-gboom4.txt`): against the same ladder with four giants
  at most V is +1.00 pp (−1.36..+3.36) and with no limit +0.55 pp (−1.35..+2.45) on 1,000 maps; in 400 probe games
  against the four-giant boomer the towers lost fall from 6.11 to 2.59 and the deaths from 25.0 % to 17.5 %, while the
  kills fall from 43.0 % to 27.3 % and our knight releases from 9.4 to 6.8. H2 there: +1.95 and −1.45 pp.
- **Predictions**: held for the mirror and the flood opponent, `rival1` (+2.67 for the predicted +1..+3.5), V within
  1 pp of H, A below H against `gboom`, H2 and S within their ranges, the towers lost, the deaths, the knight
  releases and the proxy; missed for H against `gboom` (+6.28 for +2.5..+6), A against `rival1` (1.25 pp below H for
  "level") and the kills (8.3 points fewer for about 5). **The bars**: V passes all eight (the tripwire on the kills
  by 1.7 points). By the form rule V goes to the screen: it is level with H, and no other arm is 1.5 pp above it
  against `gboom`.
- **The flag reduced to one parameter** before the screen: `ARCHERS` (0 off; N the hold's limit in turns; 40 is arm
  V). The other arms' branches and the pilot's unused flags left the code; `RoutePlanner`'s prediction of the ladder
  counts knight barracks only. `current?ARCHERS=40` repeats arm V in six replayed series (`final.sh`, 6,000 games)
  and on all 2,245 development scripts of the proxy (`proxy_same.py`). Two tests in `StrategyParamsTest`, both seats:
  `archersBuildTheirBarracksOnceAGiantBarracksIsSeen` and
  `archersTrainBeforeTheKnightsAndTheirGoldIsKeptFromTheSighting`.
- **The screen** (`ARM=ARCHERS=40 K=15 bash docs/data/exp-2026-11-18-archers/screen.sh`, then the wave-lead
  experiment's `quiet.sh` on four reports; PV3 screen block 15, control v21), as a targeted fix:
  - direct: S 0.5000, 0 of 2,000 maps changed;
  - G2 `boss`: 1.0000 against 1.0000, no game differs;
  - G4 `field`: Δ 0.0000, no game differs; G5 `rival1`: 0.8217 against 0.8105, +1.12 pp (−0.10..+2.35), our deaths
    3.0 % for 6.2 %;
  - G6 on v21's 367 Gold scripts: +0.005 HP to knights on turns 0-49 (−0.005..+0.016) against the limit +0.5; the
    cover 99.99 % against 99.99 %; no script off the record before turn 50; the candidate's lines differ from the
    record in 127 scripts; expected points +0.01 as context (the proxy judges turns 0-49, the rule acts after them).
    The script's end on v21's own scripts (+14.2 HP, 6 deaths for 34) is the home-script bias and is not read;
  - G0: no error, timeout or extra line in 25,000 games; the slow turns at 8 threads (`field` 1, `rival1` 18, `gboom`
    15, flood 16) repeated at 2 threads: the same 16,000 games, no slow turn;
  - beside the gates: `gboom` 0.7664 against 0.7037, +6.26 pp (+4.65..+7.88), our deaths 15.5 % for 23.9 %; the flood
    opponent and `rush6` play v21's games.
  **Pass; the local champion by P2.** One arm on the block, so no final evaluation; the 0.60 recommendation does not
  apply to a fix that leaves the mirror alone.
- **Found on the way**: G6 cannot see a rule that acts after turn 50, so for such a candidate the gate only says that
  the opening is untouched; the giant boomer's cap of two giants flatters the answer (with four the gain is gone);
  a quick `./gradlew test` in a worktree skips four tests for lack of recorded games, and five copied games run them.
- **Checks**: `./gradlew test --rerun` in the worktree, 179 tests, 0 failures (4 skipped for the recorded games, all
  passing once the five games are copied); `python -B -I -m unittest discover -s tools/tests`, 92 OK; the
  visualizer's tests, 18 pass; `./gradlew procCheck -Pparams=ARCHERS=40` on 30 maps against v01, `boss` and `rival1`:
  60/60, 60/60 and 52/60 wins, `sameAsCurrent` 180/180, no timeout or SLOW line (the artifact has 95,063 characters
  of 100,000, build `b81228c2`); `git diff -- src` is `candidate.patch` byte for byte after the checks.
- **Before a freeze** (a trial run of the suite with `ARCHERS = 40` as the default, restored after it): 3 failures of
  179, the chain in `BotFactoryTest` that the freeze rewrites and two tests that would spell out `ARCHERS=0`
  (`StrategyParamsTest`'s `ANCHOR_PLAIN`, whose position shows an enemy giant barracks, and `CgAttributeTest`'s artifact
  of v16's rules); `MainBotTest`'s chain passes as it is.
- **Records**: the experiment's README, `docs/data/seed-ledger.json` (block 15; the next is 16), `docs/STATUS.md`,
  `docs/SUMMARY.md`, `docs/PLAN.md`. The raw reports are in `replays/bench/exp-2026-11-18-archers/` (gitignored, 225
  MB; copied to the main checkout). Nothing is committed; `ARCHERS` is 0 by default, so `current` plays as v21.
- Next: the user's decision on the freeze (v22) and the upload.

## 2026-11-19 — Before the v22 freeze: the tests that assumed a bot without the archers

The user's "Да, v22" on the candidate that passed P2 as a targeted fix (the entry above). Before the freeze command,
with nothing running:
- **The code is the screened one.** `git diff -- src/main` is the bot's part of
  `docs/data/exp-2026-11-18-archers/candidate.patch` byte for byte; nothing left `current` after the screen.
- **A trial run of the whole suite with v22's default** (`ARCHERS = 40` set by hand in `cr.bot.current.Params`, then
  restored from a copy, byte for byte): 3 failures of 179, one of them the chain the freeze rewrites
  (`BotFactoryTest.frozenSnapshotIsIndependentOfLiveDefaults`). The other two assumed a bot without the rule and now
  spell it out as `ARCHERS=0`: `StrategyParamsTest`'s `ANCHOR_PLAIN` (one of its positions closes the first-wave window
  by turning the enemy barracks into a giant barracks: `waveAnchorKeepsTheTowerTargetsBack` expects a tower where the
  rule builds the archer barracks) and `CgAttributeTest.anArtifactOfTodaysSourcesIsToldByItsMarker` (with the rule on,
  the artifact of v16's rules differs from one of its two recorded games on nine turns instead of on turn 0 alone).
  With the pins the trial run fails only the chain; with v21's defaults all 179 tests pass, none skipped (the five
  recorded games those tests read copied into the worktree). `MainBotTest`'s chain needs nothing: v01 and v02 build
  no giant barracks.
- **A dry run of the freeze** showed the transformations as for v18-v21; no rehearsal on a snapshot (the field
  changes its default for the first time, and the tool's one change since v21's freeze, the date of a wrapped
  champion bullet, has its own test). The main checkout is on master at this branch's base, a885694, with no modified
  tracked file.
- **Expected at the upload**: `playsAs` cannot tell v22 from v21 or v20, since no mirror game differs; `tools/arena.py
  follow v22` warns about that and goes on, and the artifact's bytes and the build marker tell the builds apart.
- The records of the frozen state (`docs/STATUS.md`'s next step, `docs/SUMMARY.md`, `docs/PLAN.md`, the experiment's
  README) were written before the command, so that they are in the freeze commit with the study and the experiment.

## 2026-11-19 — Freeze v22: the archers against the enemy's giants (once an enemy giant barracks stands or an enemy giant is out, an archer barracks on the covered free site nearest the queen and one release of archers a giant before the knights; the knights leave the archers' 100 gold unspent from the sighting until the first archers train, for 40 turns while no giant has been trained) (ARCHERS=40); frozen by `tools/freeze.py`

The user's decision. `tools/freeze.py v22 "ARCHERS=40" --block 15` (experiment docs/data/exp-2026-11-18-archers): the
  defaults in `cr.bot.current.Params`, the copy `cr.bot.v22` (GreedyBot, RoutePlanner, Params, the diff against
  `current` that every frozen copy has), `versions/v22.properties` (the fields of the new Params with their defaults;
  v21's chain through restricted()), `BotFactory`, `LocalGames` with the visualizer's fallback and docs, the version
  ranges of `.ai/project.md` (`AGENTS.md` regenerated from `.ai/project.md` by the kit's synchronizer), the
  version-chain tests (`withDefaultsCurrentPlaysAsV22`, v21's test renamed, the old values appended to the older
  parameter strings, the chain in `BotFactoryTest`, `LocalGamesTest`). the targeted tests pass. current at its
  defaults repeats v22's mirror game for game on the 100 development maps 1 + 397 k (0 of 200 games differ).
  `./gradlew submit`: 95054 characters of 100000, build `6bceaef2`, config `01a6fa18`, sha256
  `46c7de78b1ae4a2d1784d86f4a23f62806b2217cd37550507ff5f31193be729a`; procCheck against v01 on 30 maps: 60/60
  identical to current, 60 wins, 0 timeouts, max first turn 130.1 ms, later 8.2 ms; playsAs v22: 6 of 6 games the
  same, told from 20 other versions. The kept copy
  `C:/Disk_D/Programming/CG/cg-contest-code-royale/artifacts/46c7de78/Player.java`.

## 2026-11-19 — After the v22 freeze: the checks in the main checkout

The freeze is commit 37b866b (78 files: the study of 2026-11-18, the experiment, the version, the two tests' pins), and
the tool fast-forwarded master in the main checkout to it (its tracked files were clean). The run took 161 s (the
targeted tests 27 s, the identity 10 s, the artifact with `procCheck` and `playsAs` 114 s, the export and the commit
8 s) and needed no second attempt. From the worktree, with nothing else running:
- `./gradlew -p <main checkout> test --rerun`: 180 tests, 0 failures, 0 skipped (5 min 40 s). `python -B -I -m unittest
  discover -s tools/tests`: 92 OK. The visualizer's tests: 18 pass.
- `./gradlew -p <main checkout> submit` rebuilt the artifact there: the main checkout's `build/submit/Player.java`, the
  worktree's and the kept copy `artifacts/46c7de78/Player.java` are the same bytes (sha256 `46c7de78…729a`, 95,054
  characters, build `6bceaef2`, config `01a6fa18`, `PARAMS = ""`).
- **`playsAs` does not tell v22 from v21 or v20.** `./gradlew playsAs -Pfile=artifacts/46c7de78/Player.java -Pas=v22`:
  6 of 6 games the same, told from 20 other versions, `notToldFrom: ["v20", "v21"]`; v21's kept copy (`51884f98`) plays
  as v22 in 6 of 6 games as well. No map among the 150 it scans tells them apart: the rule acts only against an enemy
  giant barracks or giant, which none of the versions builds. `tools/arena.py follow v22` prints a warning for that and
  goes on; it passes over v21's and v20's files because those bytes are registered to them, and the build marker of
  the first finished game (`6bceaef2` for v22, `d8e9656f` for v21) tells the builds apart. No network tool was run
  here.
- The tool's line "Previous local champion: v21 (2026-11-18 to 2026-11-19)" in `docs/STATUS.md` carries the date (the
  pattern corrected after v21's freeze). Its DEVLOG entry came with LF into the CRLF file; the working copy is
  normalized (the same blob for Git).
- These follow-ups (this entry and the lines of `docs/STATUS.md` about the checks) are not in the freeze commit: a
  commit of their own waits for the user's request.
- For the upload the file to paste is the kept copy, `artifacts/46c7de78/Player.java` (the main checkout's
  `build/submit/Player.java` holds the same bytes), after `python -B -I tools/arena.py follow v22 --selected v21` from
  the main checkout.

## 2026-11-19 — v22's Gold uploads (23.41, 25.65, 22.93; P1: v22 selected, no gain shown), the forward check and what the archers did on the arena

The user pasted v22's artifact `46c7de78` three times on 2026-11-19 ("Есть 3 загрузки"), each after `python -B -I
tools/arena.py follow v22 --selected v21` in the main checkout: agents 6906593 (02:30), 6906628 (03:00) and 6908887
(08:38), three whole placements of 90 games, the code SAME 90/90 in each. The tool's data files were copied into the
worktree byte for byte (the registry, the three manifests and placements, v21 upload 5's manifest fetched again with
the same 90 games); nothing in the main checkout was edited.

- **P1** (`python -B -I tools/arena_compare.py --candidate v22 --selected v21` in the worktree repeats the tool's last
  report): placements 23.41, 25.65 and 22.93 (ranks 7, 2 and 9 of 347), mean 24.00 (SD 1.45) against v21's 25.52;
  performance 24.20 ± 0.48 against 25.86 ± 0.42, −1.66 ± 0.64 (Gold's scale refitted at 3.67 on thirty-five uploads).
  −1.52 against −M −2.46 and −1.66 against −2 SE −1.28: the performance condition of a rollback holds and the mean's
  does not, and P1 rolls back on both. **Not clearly worse: v22 is the selected version, with no gain shown.** Gold's
  own M is 1.78 on 22 df (1.63 on 20); by it the placement means differ by −1.52 ± 0.68 (t −2.23, p 0.036), and
  against the play's seven placements (v20's and v21's, mean 25.10) by −1.10 ± 0.62 (p 0.087). The next candidate's
  first placement rolls back early below 19.07.
- **The data of the round** (`bash docs/data/exp-2026-11-18-archers/arena.sh`, 1 min: `cgCounter` with v21 and v22 on
  v22's games, the v13 study's probe on the 270 games, `cgAttribute -Pbot=v21` on them) and its analysis
  (`arena.py` → `arena.txt`, on the loaders of the earlier rounds; the play is v21's 371 games and the 266 of v20 the
  rule of the early barracks would not change).
- **The forward check (PV7) agrees**: +0.000 HP to knights on turns 0-49 on v22's 267 scripts against G6's +0.005
  (−0.005..+0.016); `forward.json`. The rule's first command differs at turn 69 (the median), so the check, like G6,
  says only that the opening is untouched.
- **The rule acted in 89 of the 270 games** (v21 would print another line: the archer barracks where it builds a
  tower, or the TRAIN line with the gold kept); an enemy giant barracks stood in 91.
  - In those 89: 44 won (49.4 %) and 30 deaths (33.7 %); the play's 211 games with a giant barracks: 122 won (57.8 %)
    and 53 deaths (25.1 %). Ratings fitted on the classes: 23.30 ± 0.79 against 24.72 ± 0.53, −1.41 ± 0.95.
  - In the other 181, where v22's commands are v21's: 117 won (64.6 %) against the play's 296 of 426 (69.5 %); 24.72 ±
    0.61 against 26.06 ± 0.41, −1.33 ± 0.74. The same gap with no rule in it: the day's field and chance (against
    the thirteen opponents both met five times or more, at v22's mix, 58 won of 110 where the play's rates expect
    70.3).
  - The rule's own part is the difference: **−0.08 ± 1.21 rating points in its games, −0.03 ± 0.40 over all games.**
    Neither the expected +0.1..+0.3 nor a loss is resolved.
- **What the archers did**: an archer barracks in all 88 giant games, the first training 1 / 7 / 13 turns after the
  first giant's (the local probe: 1 / 5 / 12); a giant lives 27.7 turns for 40.2 and takes 1.24 own towers for 1.90.
  **What the opponents did**: 2.74 giants a giant game for 2.08, three or more in 50 % of the giant games for 28 %,
  every giant user more than against the play. So the towers lost a giant game are 3.41 for 3.96; our knight releases
  a game with a giant barracks fall by 2.80 (the local probe: 1.6); the opponent's income at turn 100 is 8.6 for 6.0;
  our queen's deaths do not fall. With two towers or fewer lost to giants v22 wins 68 % of 40 games where the play
  won 85 % of 60: the study's "83 % won with one or two towers lost" was a marker as much as a cause.
- **Local against arena**: the two-giant `gboom` (+6.3 pp on the sets, +6.26 pp on the block) was calibrated on the
  Gold players' games against a bot without archers and did not hold their answer; the same ladder with four giants
  at most (+1.0 pp, −1.4..+3.4) and with no limit (+0.6 pp), run after the bar as a check, is what the arena looks
  like.
- **Other facts of the round**: seven equal scores (two ranked wins as player 0, five losses as player 1; the
  sixty-ninth to seventy-fifth known, both positions 0 in every saved battle list); three opponents removed by the
  referee on the first turn; the Gold boss met 17 times, seven won (90 games in all, 36 won); 25.65 is the third best
  Gold placement so far and 22.93 the lowest since v17's 22.84; the marker `6bceaef2` in all 270 games; the tool's
  warning before the first paste that `playsAs` does not tell v22 from v20 and v21, as expected.
- **Records**: `docs/arena-uploads.md` (Twentieth candidate), `docs/BOTS.md` (v22's version row, v21's and `current`'s
  rows, three upload rows, the artifact row), `docs/rules/inferred.md` (seventy-five equal scores), `docs/local-screen.md`
  (v22's row), `docs/STATUS.md`, `docs/SUMMARY.md`, `docs/PLAN.md`, the experiment's README (On the arena),
  `docs/bot-architecture.html` (v22's rules; the page's diagrams checked in the browser). The registry and the
  manifests are the tool's, copied; `replays/study/gold-v22-2026-11-19/` is copied to the main checkout.
- **Not committed**: this round's records and data files, and the two follow-ups after the freeze (the entry above
  and its lines of `docs/STATUS.md`). The main checkout holds the tool's own uncommitted data files (the registry,
  the manifests, the placements), the same bytes as the worktree's copies.
- Next: the user's word on the archers (keep v22 and decide their form in the next experiment, or return to v21) and
  the go-ahead for the next candidate.

## 2026-11-19 — The next candidate after v22: the archers retired, v21's play against the giant users (`docs/data/study-2026-11-19-after-v22/`)

The user's "Да, выбирай" after v22's upload records (uncommitted; the worktree `next-bot-improvement-candidate-47c3d5`
on 37b866b). A study, no P2 block; v22's own 267 scripts were read by no pilot arm; the bot's code in the tree is v22's
(the pilot's flags and two `FieldBot` knobs are in the study's `pilot.patch`). Its README has the method, the tables
and the limits; here the course of the work.

- **The play** (`play.py`): v22's 270 Gold games, v21's 243 and v20's 183 that the later rules would not change (696);
  `inventory.py` → `inventory.txt`: 239 losses, 70 deaths and 169 lost races; the giant class (v22's 91 games) the
  weakest, rated 23.47 ± 0.79 against 25.10 (booming) and 25.87 (neither).
- **Six analyses and a critic** (a workflow of seven agents, Python only; journal `wf_eef6b398-78d` in the session's
  subagents folder; scripts and outputs in `agents/<topic>/`): the archers' form, the close races and the end, the
  knights' damage, the economy, the queen under enemy towers' fire, the seat and the ties. The critic re-computed the
  key numbers; six claims did not reproduce or overclaimed (the archers "only within 2 turns" rests on one giant; the
  ledger's forms are counterfactuals; half of the 1-2 HP late deficits are level scores as player 1, mostly against
  NitMpez; a double release ×2.4 a knight, not ×4.7; the pair multiplier ×1.84 under a phase control; `SITE_RATE`
  not implementable as written). Its ranking: pilot the archers' form against a calibrated giant user, a late press,
  a safe stand.
- **The instrument**: `gboom` re-trains on the gold clock (a giant alive at a later training 94 %), the Gold giant
  users once the last giant is gone (29-32 %). Two knobs of `FieldBot` (`GIANT_WAIT`: a giant only while no own
  giant is out or in training; `GIANT_SAVE`: the giant barracks only with 140 gold in hand), probes of v21 and v22
  (`docs/data/study-2026-11-18-after-v21/probe.sh`, 200 maps from seed 5, step 397) and `calib.py` → `calib.txt`:
  `gboomR` (`gboom` without a cap and with `GIANT_WAIT=1`) re-trains as Gold does and v22's archers do against it
  what they did on the arena (giants 1.92 → 2.48, a giant's life 49 → 34, knights 9.0 → 6.6, the opponent's income
  at turn 100 6.6 → 8.7, deaths in the giant games 29.5 → 33.2 %; won 0.642 → 0.578).
- **The pilot** (`sweep.sh`, `tables.py` → `sweep.txt`, `late.py` → `late.txt`; 500 maps a set, sets 1 and 2):
  - `current` with no flag is v22 (`LATE_GAIN=200`: 0 of 500 mirror maps, 0 games against `gboomR`); `ARCHERS=0` is
    v21's play (v21 against `gboomR` on set 1: 0 of 1,000 games differ).
  - No archers against v22: `gboomR` +9.25 and +11.85 (+10.55, +8.15..+12.95 over both sets), `gboomI` +1.65, `gboom`
    −4.97, `gboom4` +0.57, `rival1` −0.83; the mirror unchanged.
  - The lighter forms (`ARCHER_ONTIME` 5 and 10, `ARCHER_MAX=1`, `ARCHER_HOLD_MODE` 1 and 2, `ARCHER_STACK=1`): level
    with v22 or below against `gboomR`, most of them below against `gboom`, `gboom4` and `rival1` (the spare-gold form
    −16.7 against `gboom`); the stack trigger repeats no archers against `gboomR` and is below it elsewhere (sets 1-2).
  - The late press: `LATE_PRESS=175,LATE_SYNC=1` 0.4760 against v22, `LATE_FWD=1` 0.4945 (+0.20 pp as CG ranks a
    level score), both 0.4670, from turn 150 0.4715; below v22 against `rival1`, the flood and `gboomR`.
  - `SAFE_STAND=3`: 15 of 500 mirror maps, S 0.5005; no game changed against `rival1`, the flood or `field`.
  - Mid-sweep the knobs changed the opponents' description in the reports, and `tools/bench_pair.py` refused to pair
    the new arms with the older controls ("the opponent plays differently"). The older reports went to `pre-knobs/`
    (with their judged `sweep.txt`), the controls and `ARCHERS=0` were run again (the same games: `ctrl-gboom` 0 of
    1,000 differ) and every arm was judged afresh.
  - The commands, with `S=docs/data/study-2026-11-19-after-v22/sweep.sh` and `D=replays/bench/study-2026-11-19-after-v22`:
    set 1 `OUT=$D/dev-1 BASE=1 ORDER="v22 gboomR" bash $S LATE_GAIN=200`, `ORDER="v22 gboomR gboomI gboom gboom4
    rival1"` with `ARCHERS=0 ARCHER_ONTIME=5 ARCHER_ONTIME=10 ARCHER_MAX=1 ARCHER_HOLD_MODE=1 ARCHER_HOLD_MODE=2
    ARCHER_STACK=1`, `ORDER="v22 rival1 flood gboomR field"` with `LATE_PRESS=175,LATE_SYNC=1 LATE_PRESS=175,LATE_FWD=1
    LATE_PRESS=175,LATE_SYNC=1,LATE_FWD=1 LATE_PRESS=150,LATE_SYNC=1,LATE_FWD=1 SAFE_STAND=3`; set 2 the same with
    `OUT=$D/dev-2 BASE=2` for `ARCHERS=0 ARCHER_STACK=1` and `SAFE_STAND=3`; v21's identity `./gradlew bench -Pbot1=v21
    "-Pbot2=rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=0,GIANT_WAIT=1" -Pmaps=500 -Pthreads=8 -PturnMs=50
    -PseedBase=1 -PseedStride=397 -Pout=$D/dev-1/v21-gboomR-1.json`; then `python -B -I
    docs/data/study-2026-11-19-after-v22/tables.py docs/data/study-2026-11-19-after-v22/sweep.txt "set 1 (seeds 1 +
    397 k)=$D/dev-1/sweep.txt" "set 2 (seeds 2 + 397 k)=$D/dev-2/sweep.txt"` and `late.py` for `late.txt`. About 18 s
    a 500-map series at 8 threads; no other Java ran meanwhile (short Python reads did).
- **The Gold stacks** (`stack.py` → `stack.txt`): a giant alive at the next training in 45 of the play's 190 giant
  games (24 %), first on turn 111 / 143 / 181; `gboom` in 90 %, first on turn 93 / 102 / 121; `gboomR` never.
- **The proxy** (`OUT=replays/study/after-v22-2026-11-19/proxy-dev.csv bash docs/data/study-2026-11-19-after-v22/proxy.sh
  ARCHERS=0 SAFE_STAND=3`: `cgCounter` with v22 and the two arms on the 2,245 third-party scripts of v11-v19, 105 s;
  sha256 `2a2b073e…`): no archers changes 428 scripts, none before turn 50, −2.85 ± 1.49 HP at the script's end and 14
  deaths against 6 (the archers experiment's reading reversed; the recorded opponents do not re-train sooner); the safe
  stand changes 66 scripts, +6.76 ± 2.96 HP at their end, deaths 1 and 1.
- **Three reviewers** (a workflow: the instrument, the numbers and the code, the decision) were stopped unfinished when the session's usage limit was reached; the choice is not independently reviewed yet.
- **The choice**: the archers retired (`ARCHERS=0`), which is v21's play; either another upload of v21's `51884f98`
  or (recommended) a v23 = v22 with `ARCHERS=0`, the safe stand riding (`SAFE_STAND=3`), through P2 as a targeted fix
  and P1 (the user's call). Expected (inferred) 0..+0.4 rating points, between the arena's split of the rule's part
  (−0.08 ± 1.21 in its games) and `gboomR`. Not chosen: a lighter archer rule, the late press, the safe stand on its
  own, paired barracks, the economy's small levers, a tie rule.
- **Records**: the study's README, `docs/STATUS.md` (Next step, Waiting on the user), `docs/SUMMARY.md`,
  `docs/PLAN.md`. The bot's sources are v22's (`git status` clean for `src`; `git apply --check` passes for
  `pilot.patch`); the raw reports, probes and the csv are in `replays/bench/study-2026-11-19-after-v22/` and
  `replays/study/after-v22-2026-11-19/` (gitignored; copied to the main checkout). Nothing is committed.
- Next: the user's choice between the two ways to the retired archers (and of the rider).

## 2026-11-19 — The archers retired with the safe stand riding: P2 as a targeted fix, the stand corrected by a code review (`docs/data/exp-2026-11-19-retire-archers/`)

The user's "v23 с уходом от башен" (2026-11-19) on the study after v22: v22 with `ARCHERS=0` and the safe stand,
through P2 as a targeted fix and then P1. Revision 37b866b with uncommitted changes (the records of v22's uploads, the
study, this experiment); `candidate.patch` is the code block 17 played (sha256 `ebb5a0c7…`), `candidate-block-16.patch`
the first form's (`32e3d83f…`). The bars were in the README before block 16's run; what a missed bar means was added
before block 17's.

- **The code**: `SAFE_STAND` (new, 0 = off) in `cr.bot.current.Params` and `MainBot`; `ARCHERS` unchanged (40 by
  default; the candidate sets 0). The field ladder's `GIANT_WAIT` and `GIANT_SAVE` from the study's `pilot.patch` (0
  by default), so that `gboomR` is in the code. `BotFactoryTest`'s live defaults read v22's snapshot with `SAFE_STAND=0`.
- **The first form on block 16** (the study's pilot rule as it ran; `K=16 bash docs/data/exp-2026-11-19-retire-archers/screen.sh`,
  993 s): direct S 0.5010 with 53 of 2,000 maps changed (56 games, net +4, our queen's final HP +2.45 a changed game);
  `boss` no game differs; `field` +0.03 pp; `rival1` −0.29 pp (−1.48..+0.90); G6 on v22's 267 scripts +0.000 HP on
  turns 0-49; beside the gates `gboomR` +8.46 pp (+6.78..+10.15), `gboom` −4.51 (−6.11..−2.91), the flood opponent
  +0.03. The Python tools' tests ran beside the candidate's `boss` series for 25 s (it repeats the control's games
  exactly). G0's quiet repeats were started and stopped when the review changed the rule; TaskStop left the repeats'
  Gradle client, bench JVM and loop shell running, stopped by hand.
- **The code review** (a workflow of three read-only reviewers beside block 16: the stand's geometry and physics, its
  interplay with the other rules, the tests and the bars; journal `wf_4586f120-632`): the overlap clause acted in the
  flight under a threat; the redirect acted on top-ups below `TOWER_HP` (a giant at the tower); the reach was a straight
  chord while the engine slides her along the ring (so the study's 103 HP is an upper bound); a narrow cycle in the
  hold; half the rule untested and the threat case passing whatever the gate; `GIANT_SAVE` does not keep the giant's
  gold (described as it is now; not in these series); the `gboomR` bar read on the mean in `screen.sh`.
- **The corrected stand**: the redirect at `TOWER_HP` or more; the reach and the nearest point along the ring, ties to
  the point farther outside the nearest range, the landing ring and the touch distance from the constants; the
  overlap clause (her spot and the base walk's end) in `LADDER_CLEAR`'s hold only. Tests:
  `safeStandStepsAlongTheRingOffAnEnemyTowersRange` (a realistic position, the walk played: she touches the tower at
  every stop and tops up from the first stop outside the range) and `safeStandTakesTheHoldOutOfAnEnemyRange`; seven
  mutants of the rule each fail one of them (`mutate.py` in the session's scratchpad). The first test's earlier
  position put the tower 100 from the board's edges, where the engine's clamp moves the site itself.
- **Development checks of the corrected form**: set 3 (500 maps): S 0.4990 with 6 maps changed, `gboomR` +9.80 pp,
  `rival1` −3.85 (−5.99..−1.71), `field` +0.10; the proxy's 2,245 third-party scripts: the stand alone changes 39
  (+9.51 ± 3.13 HP at their end; the first form 66, +6.76 ± 2.96), with the archers retired 450 (−1.89 ± 1.45).
- **The corrected form on block 17** (`K=17 bash docs/data/exp-2026-11-19-retire-archers/screen.sh`, 970 s; then the
  wave-lead experiment's `quiet.sh` on five reports), as a targeted fix:
  - direct: S 0.5015 (0.5003..0.5027), 23 of 2,000 maps changed (1.1 %); 24 games of 4,000 differ from v22's mirror,
    net +6 games, our queen's final HP +3.04 a changed game;
  - G2 `boss`: no game differs; G4 `field`: Δ 0.0000 (26 maps changed); G5 `rival1`: −0.41 pp (−1.57..+0.75), our
    deaths 6.0 % for 3.5 %, the kills 20.6 % for 15.2 %;
  - G6 on v22's 267 Gold scripts: +0.000 HP to knights on turns 0-49 against the limit +0.5; 0-99 +0.030; the cover
    100.00 % against 99.98 %; no script off the record before turn 50; expected rating step −0.02 as context;
  - G0: no error, timeout or extra line in 25,000 games; the slow turns at 8 threads (`field` 4, `rival1` 6,
    `gboomR` 15, `gboom` 17, flood 9) repeated at 2 threads: the same 20,000 games, no slow turn;
  - beside the gates: `gboomR` 0.6910 against 0.5976, **+9.34 pp (+7.68..+11.00)**, the bar on the lower bound holds;
    deaths 24.9 % for 29.9 %, kills 39.2 % for 25.4 %; `gboom` −5.35 pp (−7.01..−3.69), deaths 24.1 % for 15.4 %; the
    flood opponent 0.0000 (10 maps changed).
  **Pass; the local champion by P2.** One arm on the block, so no final evaluation; the 0.60 recommendation does not
  apply to a fix that leaves the mirror almost alone.
- **Checks**: `./gradlew test` 183 tests, 0 failures; `python -B -I -m unittest discover -s tools/tests` 92 OK; the
  visualizer's tests 18 pass; `./gradlew procCheck -Pparams=ARCHERS=0,SAFE_STAND=3` on 30 maps against v01, `boss`
  and `rival1`: 60/60, 60/60 and 50/60 wins, `sameAsCurrent` 180/180, no timeout or SLOW line (the artifact
  `c8a70a03…`, 97,327 characters of 100,000, build `534436f9`; the retired archers' code is still in it).
- **Records**: the experiment's README, `docs/data/seed-ledger.json` (blocks 16 and 17; the next is 18), the study's
  README (finding 3 on `GIANT_SAVE`), `docs/STATUS.md`, `docs/SUMMARY.md`, `docs/PLAN.md`. The raw reports are in
  `replays/bench/exp-2026-11-19-retire-archers/` (gitignored; copied to the main checkout). Nothing is committed;
  `current`'s defaults are v22's (`ARCHERS=40`, `SAFE_STAND=0`).
- Next: the user's word on the freeze (v23) and the uploads.

## 2026-11-19 — Freeze v23: the archers retired and the safe stand (v22's archer rule off, v21's play against the giant users; with no enemy knight near, the queen tops up an own tower at 700 HP or more from the nearest point of its touch ring outside every enemy tower's range, and LADDER_CLEAR's hold keeps no spot inside one) (ARCHERS=0, SAFE_STAND=3); frozen by `tools/freeze.py`

The user's decision. `tools/freeze.py v23 "ARCHERS=0,SAFE_STAND=3" --block 17` (experiment
  docs/data/exp-2026-11-19-retire-archers): the defaults in `cr.bot.current.Params`, the copy `cr.bot.v23` (GreedyBot,
  RoutePlanner, Params, the diff against `current` that every frozen copy has), `versions/v23.properties` (the fields
  of the new Params with their defaults; v22's chain through restricted()), `BotFactory`, `LocalGames` with the
  visualizer's fallback and docs, the version ranges of `.ai/project.md` (`AGENTS.md` regenerated from
  `.ai/project.md` by the kit's synchronizer), the version-chain tests (`withDefaultsCurrentPlaysAsV23`, v22's test
  renamed, the old values appended to the older parameter strings, the chain in `BotFactoryTest`, `LocalGamesTest`).
  the targeted tests pass. current at its defaults repeats v23's mirror game for game on the 100 development maps 1 +
  397 k (0 of 200 games differ). `./gradlew submit`: 97304 characters of 100000, build `9c243aa5`, config `6828023e`,
  sha256 `db9904cbd3b9b0c986b4a211618a6c85a8a6d65f1338f4ff168b93af447dc9e0`; procCheck against v01 on 30 maps: 60/60
  identical to current, 60 wins, 0 timeouts, max first turn 176.1 ms, later 9.1 ms; playsAs v23: 8 of 8 games the
  same, told from 23 other versions. The kept copy
  `C:/Disk_D/Programming/CG/cg-contest-code-royale/artifacts/db9904cb/Player.java`.


## 2026-11-19 — After the v23 freeze: the rehearsal, the merge and the checks in the main checkout

The freeze is commit f845fc8 (tree `806a3bd8`). The tool committed it as b541202 with its default co-author line ("Claude
Fable 5.2", hardcoded in `tools/freeze.py`); the message was amended to this session's model, the tree unchanged.
- **Before it**: a trial run of the whole suite with v23's defaults (1 failure of 183, the chain the tool rewrites;
  `CgAttributeTest`'s artifact of v16's rules now spells out `SAFE_STAND=0`); a rehearsal on a snapshot of the tree
  (`git ls-files -co --exclude-standard` into a tar and a tree id from a temporary index; the tool with `--no-commit
  --no-merge`, 90 s; `./gradlew test` 184 tests, 0 failures; the tree restored to its id `59b1d7f8`), because
  `ARCHERS` changes its default a second time and `SAFE_STAND` is new.
- **The run** with `--no-merge`, 104 s: the targeted tests 27 s, the identity 16 s (current at its defaults repeats
  v23's mirror on the 100 maps 1 + 397 k), the artifact with `procCheck` and `playsAs` 44 s (`playsAs v23`: 8 of 8
  games the same, told from 23 other versions), the export and the commit 15 s.
- **The merge** (the user's "Да, влить"): the main checkout held the follow tool's uncommitted records of v22's round
  (the registry, v21 upload 5's games manifest, three placements and three games manifests), the same content as the
  commit (the registry's working copy is CRLF under `core.autocrlf=true`; `git hash-object` gives the commit's blob).
  Backed up to the session's scratchpad, the two tracked files checked out, the six untracked removed, `git merge
  --ff-only` to f845fc8. The eight files are back with the same content (seven of them now CRLF, as Git checks them
  out; all parse as JSON).
- `./gradlew -p <main checkout> test`: 184 tests, 0 failures, 0 skipped (290 s).
- `./gradlew -p <main checkout> submit`: the main checkout's `build/submit/Player.java` and the kept copy
  `artifacts/db9904cb/Player.java` are the same bytes (sha256 `db9904cb…c9e0`, 97,304 characters, build `9c243aa5`,
  config `6828023e`, `PARAMS = ""`).
- This entry is not in the freeze commit: a commit of its own waits for the user's request.
- For the upload the file to paste is `artifacts/db9904cb/Player.java`, after `python -B -I tools/arena.py follow v23
  --selected v22` from the main checkout.

## 2026-11-19 — v23's Gold uploads (24.31, 23.14, 25.51; P1: v23 selected, no gain shown), the forward check and what the retirement did on the arena

The user pasted v23's artifact `db9904cb` three times on 2026-11-19 ("Есть 3 загрузки"), each after `python -B -I
tools/arena.py follow v23 --selected v22` in the main checkout: agents 6911039 (17:25), 6911088 (17:57) and 6911179
(19:04), three whole placements of 90 games, the code SAME 90/90 in each. The tool's data files were copied into the
worktree byte for byte (the registry, the three manifests and placements, v22 upload 3's manifest fetched again with
the same 90 games); nothing in the main checkout was edited. Before the first paste the tool found the main checkout's
`build/submit/Player.java` playing as v23 in 8 of 8 games, told from each of the 23 other versions (the warning the
experiment had expected did not come).

- **P1** (`python -B -I tools/arena_compare.py --candidate v23 --selected v22` in the worktree repeats the tool's last
  report): placements 24.31, 23.14 and 25.51 (ranks 5, 8 and 2 of 349), mean 24.32 (SD 1.19) against v22's 24.00;
  performance 24.40 ± 0.48 against 24.18 ± 0.48, +0.22 ± 0.68 (Gold's scale refitted at 3.61 on thirty-eight
  uploads). +0.32 against −M −2.46 and +0.22 against −2 SE −1.35: neither rollback condition holds. **Not clearly
  worse: v23 is the selected version, with no gain shown** (0.13 of M; 0.3 SE). Gold's own M is 1.84 on 24 df (1.78 on
  22); by it the placement means differ by +0.32 ± 0.75 (p 0.67) from v22's and by −1.20 ± 0.70 (p 0.10) from v21's.
  The next candidate's first placement rolls back early below 19.39.
- **The data of the round** (`bash docs/data/exp-2026-11-19-retire-archers/arena.sh`, 100 s: `cgCounter` with v21, v22
  and v23 on v23's games, the v13 study's probe on the 270 games, `cgAttribute -Pbot=v21` and `-Pbot=v22` on them) and
  its analysis (`arena.py` → `arena.txt`, on v22's round's loaders, which it loads by path).
- **The forward check (PV7) agrees**: +0.000 HP to knights on turns 0-49 on v23's 268 scripts against G6's +0.000;
  `forward.json`. Neither rule acts in the opening (the archers' first command would have differed at turn 74, the
  median; the stand's differs at turns 79 to 238).
- **v23 printed v21's commands in 266 of the 270 games**: the safe stand acted in 4 (two won, two deaths). The ten
  placements of the play (v20's, v21's and v23's) average 24.87 (SD 0.99); v23's distance to v21 is the day's.
- **The retirement, the same day** (v22 would have commanded otherwise in 93 more games, all with an enemy giant
  barracks; 95 of v23's games had one):
  - in the 95: 47 won (49.5 %) and 34 deaths (35.8 %); v22's 91 that morning: 46 won (50.5 %) and 30 deaths (33.0 %).
    Ratings fitted on the classes: 23.00 ± 0.78 against 23.47 ± 0.77; in the games without a giant barracks (the same
    commands but for the stand) 25.29 ± 0.63 against 24.61 ± 0.61. **The retirement's own part, the difference of the
    two gaps: −1.14 ± 1.40 rating points in the giant games** (−0.40 ± 0.49 over all games). The same split of v23
    against the play's other days, with the same commands, gives −0.97 ± 1.20: a day's swing between the classes is
    that large.
  - **The mechanism moved as the study said**: 2.16 giants a giant game against 2.74 (the play 2.08), a giant on the
    board 39.0 turns against 27.7, our knight releases in the giant-barracks games 8.88 against 7.02 (+1.86,
    +1.04..+2.68), the opponent's income at turn 100 7.38 against 8.54 and its gold 155 less. **The outcome did not
    follow**: own towers lost to giants 4.08 a game against 3.30 (+0.79, −0.19..+1.70), won −1.1 points, deaths +2.8.
  - **Local against arena**: `gboomR` (+9.34 pp on block 17) did not carry over, as `gboom` (+6.26 pp for the archers)
    had not: two calibrated giant users read the same question by 6-9 pp in opposite directions, and the arena reads
    level both times.
- **The safe stand**: 4 games (the study's estimate 1.6 % of the games, here 1.5 %); the proxy puts v21's HP to enemy
  towers on those scripts 11 below v23's record (one game, 925929359: the step at turn 97, a death at turn 185 where the
  proxy's v21 ends with 18 HP). Too few to judge.
- **Other facts of the round**: nine equal scores (three ranked wins as player 0, two of them against the Gold boss;
  six losses as player 1; the seventy-sixth to eighty-fourth known, both positions 0 in every saved battle list); two
  opponents removed by the referee on the first turn; the Gold boss met 16 times, seven won, no death (106 games in
  all, 43 won); 47 kills (17.4 % of the games; v22 14.4 %, v21 10.3 %), 46 deaths (17.0 %); the marker
  `9c243aa5` in all 270 games.
- **Records**: `docs/arena-uploads.md` (Twenty-first candidate), `docs/BOTS.md` (v23's version row, v22's and
  `current`'s rows, v22 upload 3's row, three upload rows, both artifact rows), `docs/rules/inferred.md` (eighty-four
  equal scores), `docs/local-screen.md` (v23's row), `docs/STATUS.md`, `docs/SUMMARY.md`, `docs/PLAN.md`, the
  experiment's README (On the arena), `docs/bot-architecture.html` (v23's rules). The registry and the manifests are
  the tool's, copied; `replays/study/gold-v23-2026-11-19/` is copied to the main checkout.
- **Not committed**: this round's records and data files. The main checkout holds the tool's own uncommitted data
  files (the registry, the manifests, the placements), the same bytes as the worktree's copies.
- Next: the user's go-ahead for the next candidate.

## 2026-11-19 — The next candidate after v23: the kiting rollout on two turns over the whole fan; the giant guard refuted (`docs/data/study-2026-11-19-after-v23/`)

The user's "Да, выбирай" after v23's upload records (committed as a7dec08 and merged). A study, no P2 block; v23's own
268 Gold scripts were read by no pilot arm; the bot's code in the tree is v23's (the pilot's flags are in the study's
`pilot.patch`, sha256 `6aa3b1b9…`, which applies to a7dec08; the sources were checked out again and recompiled after
the runs). Its README has the method, the tables and the limits; here the course of the work.

- **The giants' towers** (`bust.py` → `bust.txt`): 1,140 own towers lost to giants in v20's, v21's and v23's Gold
  games, 3.58 a game with an enemy giant barracks. In the 12 turns before the fall 27 % (0.96 a game) had the queen
  within 300 of the tower with no knight within 250, topping up another tower (52 % of them at 700 HP or more) or
  walking elsewhere; 21 % she had topped up and left (the kiting, or the touch rule's stop at 700 and the errands); 27 %
  were under a threat. A top-up outpaces one giant by the rules.
- **The giant guard** (`GIANT_GUARD`, `GIANT_LEAD`; the first sweep, set 1, 500 maps): with no threat, she walks to the
  own tower a giant walks to and tops it up to 800. Every active form lost against `gboomR`, `gboom`, `gboom4` and
  `rival1`, the more so the more it acts (−4.85 to −18.40 pp against `gboom4`); no map of the mirror or the flood
  opponent changed; the no-op arm `GIANT_LEAD=150` changed nothing (current at its defaults is v23). The probe against
  `gboom4` (`guard-profile.txt`): towers lost to giants 6.47 → 5.22 a giant game, but our income at turn 150 3.8 → 2.6,
  deaths 23.2 → 31.2 %, won 0.736 → 0.639. The form in place of dead top-ups with no knight within 500
  (`GIANT_DEAD=1,GIANT_CLEAR=500`) is nearly empty: `gboomR` +0.60 pp, 41 proxy scripts changed.
- **The kiting rollout** (rounds 2-6, `round2.sh` … `round6.sh`; sets 1 and 2, 500 maps each): the fan of headings played
  out (`KITE_SIM_TOP` 16 or 24 against 8), the horizon (`KITE_SIM` 1 or 2 against 3), a crowd bound on the fan
  (`KITE_SIM_UNITS`, a pilot flag), the pull and the HP weight. `KITE_SIM=2,KITE_SIM_TOP=24` over both sets: the
  mirror +3.73 pp (+1.66..+5.79; 0.5220 and 0.5525), `rival1` +1.73, the flood opponent +3.12 (+1.30..+4.95),
  `gboomR` +0.25; on set 1 `gboom` +3.00, `gboom4` +1.75, `field` +0.15. The replay proxy (`proxy.sh`; 2,245
  third-party scripts of v11-v19, three csv files): −0.83 ± 0.11 HP to knights on turns 0-49 (the 16-heading fan on
  three turns −0.37, the 2-turn horizon alone −0.30, both with 16 headings −0.66), +1.13 HP at the scripts' end, 28
  deaths against v23's 40. `KITE_SIM=1,KITE_SIM_TOP=24` is level with it locally (the mirror +4.28) at v23's work, but
  reads −0.55 with 46 deaths on the proxy. The work of a kiting turn: 50 `Rules` turns at most against v23's 27;
  LegScan's longest turn against the flood opponent (`legscan.txt`, 60 maps, 2 threads) has a median of 2.9 ms a game
  against 1.9, its maxima noise (20.8 ms for v23, 37.5 for an arm with less work).
- **The commands**, with `S=docs/data/study-2026-11-19-after-v23` and `D=replays/bench/study-2026-11-19-after-v23`: the
  first sweep `OUT=$D/dev-1 BASE=1 bash $S/sweep.sh GIANT_LEAD=150 GIANT_GUARD=500 GIANT_GUARD=800
  GIANT_GUARD=500,GIANT_LEAD=300 GIANT_GUARD=300,GIANT_LEAD=0`; the probe `OUT=$D/probe MAPS=200 BASE=1 bash
  docs/data/study-2026-11-18-after-v21/probe.sh v23-gboom4 v23 "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=4"
  guard500-gboom4 "current?GIANT_GUARD=500" "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=4"` and `python -B -I
  docs/data/study-2026-11-18-after-v21/oppprofile.py $S/guard-profile.txt "v23 vs gboom4=$D/probe/v23-gboom4"
  "GIANT_GUARD=500 vs gboom4=$D/probe/guard500-gboom4"`; then `bash $S/round2.sh` … `bash $S/round6.sh` in turn (each
  names its arms; the second compiles the pilot code). About 20-60 s a 500-map series at 8 threads (the guard's longer
  giant fights the slower), 75 s a probe, 10-20 s a LegScan run, 2-3 min a proxy csv; nothing else Java ran meanwhile.
- **The choice**: `KITE_SIM=2,KITE_SIM_TOP=24`, no new code, through P2 as a strategy change on PV3 screen block 18
  (one arm, so the screen is the evaluation; G6 on v23's 268 scripts; the time read again on the artifact), then the
  user's decisions on the freeze (v24) and the uploads. Expected (inferred) +0.3..+0.6 rating points, by the PV7 rate at
  which v17's kiting step carried. Not chosen: the giant guard in any form, the crowd bound, the 16-heading fan on
  three turns (the candidate on record since 2026-11-17), the halved pull, the doubled HP weight; the one-turn rollout
  stays the fallback if the experiment's time checks fail.
- **Records**: the study's README, `docs/STATUS.md` (Next step, Waiting on the user), `docs/SUMMARY.md`, `docs/PLAN.md`.
  The raw reports, probes, LegScan runs, logs and the proxy's csv files are in
  `replays/bench/study-2026-11-19-after-v23/` and `replays/study/after-v23-2026-11-19/` (gitignored; copied to the main
  checkout, 176 files, identical). Nothing is committed.
- Next: the user's word on the experiment.

## 2026-11-20 — The kiting rollout on two turns over the whole fan passes the P2 screen on block 18 (`docs/data/exp-2026-11-19-kite-fan/`)

The user's "Да, запускай" (2026-11-19) on the study after v23: `current?KITE_SIM=2,KITE_SIM_TOP=24` (two of v17's
parameters, no new code) through P2 as a strategy candidate. Revision a7dec08 with the study's and this experiment's
uncommitted records; the bot's sources are a7dec08's. The bars, the predictions and an experiment-own time bar were in
the README before the run; the block's number was read from the seed ledger before it.

- **The screen** (`K=18 bash docs/data/exp-2026-11-19-kite-fan/screen.sh`, 2026-11-19 23:43 to 2026-11-20 00:04):
  - G1 direct against v23: S 0.5363 (0.5218..0.5507), 1,990 of 2,000 maps changed;
  - G2 `boss`: 1.0000 against 1.0000; G4 `field`: Δ −0.16 pp (−0.35..+0.02); G5 `rival1`: Δ +3.96 pp (+2.65..+5.28);
  - G6 on v23's 268 Gold scripts: −0.985 HP to knights on turns 0-49 (−1.315..−0.655) against the limit +0.5, 0-99
    −1.30, the cover 99.97 % against 100.00 %, the opponents off the record by turn 50 in 3.0 %; on the 3,172 context
    scripts of v11-v22 −0.88 on turns 0-49; the tool's expected rating step +0.87 (context);
  - beside the gates: the flood opponent +1.92 pp (+0.64..+3.21), `gboomR` −0.60 (−2.16..+0.96);
  - G0: no error, timeout or extra line in 21,000 games; the slow turns at 8 threads (direct 10, `field` 3, `rival1` 36,
    flood 13, `gboomR` 11) repeated at 2 threads (`bash docs/data/exp-2026-11-15-wave-lead/quiet.sh` on the five
    reports, 18 minutes): the same games and none, but for one slow turn in a third game of the `field` repeat; a second
    repeat of that series at 2 threads (`./gradlew bench` with the report's arguments into `field-cand-quiet2.json`, 5
    minutes) had the same games and none;
  - G3 skipped (no old). One arm on the block: the screen is the evaluation; S below the 0.60 upload recommendation.
- **The time bar** (`bash docs/data/exp-2026-11-19-kite-fan/time.sh`: procCheck of the artifact with the candidate's
  parameters, 30 maps, 2 minutes): the longest later turn 18.5 ms against v01, 17.3 against `boss`, 20.0 against
  `rival1` (bar 25; v23 9.1 against v01), the first turn at most 303 ms, no timeout, late or SLOW line,
  `sameAsCurrent` 180/180; the artifact `4c9e2cdd…`, 97,330 characters, build `af1eab2e`, config `56b1d590` (a check
  only).
- The predictions held but for `rival1` (+3.96, above the predicted +0.5..+3) and the flood opponent (+1.92, just below
  +2..+4).
- **Pass: the local champion by P2.** Expected on the arena (inferred) +0.3..+0.9 rating points.
- **Records**: the experiment's README, `docs/data/seed-ledger.json` (block 18; the next is 19), `docs/STATUS.md`,
  `docs/SUMMARY.md`, `docs/PLAN.md`. The raw reports, the quiet repeats, the proxy's csv and the procCheck logs are in
  `replays/bench/exp-2026-11-19-kite-fan/` (gitignored; copied to the main checkout). Nothing is committed; `current`'s
  defaults are v23's.
- Next: the user's word on the freeze (v24) and on the uploads (an exception: S 0.5363 is below 0.60).

## 2026-11-20 — Freeze v24: the kiting rollout on two turns over the whole fan (every heading that passes v08's binding, at most 24 rather than the 8 best by v08's static score, and standing still played out for two turns rather than three) (KITE_SIM=2, KITE_SIM_TOP=24); frozen by `tools/freeze.py`

The user's decision. `tools/freeze.py v24 "KITE_SIM=2,KITE_SIM_TOP=24" --block 18` (experiment
  docs/data/exp-2026-11-19-kite-fan): the defaults in `cr.bot.current.Params`, the copy `cr.bot.v24` (GreedyBot,
  RoutePlanner, Params, the diff against `current` that every frozen copy has), `versions/v24.properties` (the fields
  of the new Params with their defaults; v23's chain through restricted()), `BotFactory`, `LocalGames` with the
  visualizer's fallback and docs, the version ranges of `.ai/project.md` (`AGENTS.md` regenerated from
  `.ai/project.md` by the kit's synchronizer), the version-chain tests (`withDefaultsCurrentPlaysAsV24`, v23's test
  renamed, the old values appended to the older parameter strings, the chain in `BotFactoryTest`, `LocalGamesTest`).
  the targeted tests pass. current at its defaults repeats v24's mirror game for game on the 100 development maps 1 +
  397 k (0 of 200 games differ). `./gradlew submit`: 97305 characters of 100000, build `dbd44887`, config `4327692a`,
  sha256 `f652c3f46a00ff6124f9ffbf7568dcf0701b383af8820e72e90bdfb0aebd4840`; procCheck against v01 on 30 maps: 60/60
  identical to current, 60 wins, 0 timeouts, max first turn 246.7 ms, later 29.4 ms; playsAs v24: 6 of 6 games the
  same, told from 24 other versions. The kept copy
  `C:/Disk_D/Programming/CG/cg-contest-code-royale/artifacts/f652c3f4/Player.java`.

## 2026-11-20 — After the v24 freeze: the rehearsal and the artifact's time again

The freeze is commit e7f6e33 (tree `408536b0`, 51 files: the study after v23, the experiment, the freeze), with
`--co-author` this session's model and `--no-merge`: master in the main checkout is still a7dec08.
- **Before it**: the whole suite with the new defaults set by hand (9 failures: the version chain the tool rewrites and
  `StrategyParamsTest.kiteSimPlaysThePlansOutOnBothSeats`, which applied `KITE_SIM=3` and meant v17's eight headings:
  it now spells out `KITE_SIM=3,KITE_SIM_TOP=8`; with v23's defaults restored, 184 tests, 0 failures, 0 skipped); a
  rehearsal on a snapshot of the tree (`KITE_SIM` changes its default a second time: the tool with `--no-commit
  --no-merge`, 100 s; `./gradlew test` 185 tests, 0 failures; the tree restored to its id `0800b8db`). STATUS's
  champion anchor ("- Local champion and `current` defaults: **v23**") had been reworded by the experiment's records and
  was put back before the run: the tool finds that bullet by its exact start.
- **The run**: 121 s (the targeted tests 40 s, the identity 22 s, the artifact with `procCheck` and `playsAs` 42 s, the
  export and the commit 16 s).
- **The artifact's time again** (`./gradlew procCheck -Popp=v01 -Pgames=30 -PseedBase=5000`, the same 60 games each
  time; logs in `replays/bench/exp-2026-11-19-kite-fan/time/`): the longest later turn of `f652c3f4` on an idle machine
  29.4 ms (the tool's run), 25.3, 20.4 and 15.7 ms; v23's play from the same sources (`-Pparams=KITE_SIM=3,KITE_SIM_TOP=8`)
  11.2 and 11.1 ms. Two runs right after the commit, while the IDE was busy with the new sources (first turns 825 and
  678 ms against the usual 216-303), had 4 and 1 timeouts in 60 games (the longest later turn 93.9 and 68.6 ms); every
  idle run had none. v23 was not run under that load. The experiment's bar (under 25 ms) held on the check it was set
  for (18.5 ms against v01, 17.3 against `boss`, 20.0 against `rival1`); two of five later idle readings against v01
  are above it. `kiteSim` checks the time once, at its start, not between the plans it plays out.
- **The merge** (the user's "Да, влить"): the main checkout was clean at a7dec08, an ancestor of e7f6e33; `git merge
  --ff-only` fast-forwarded master to e7f6e33. `./gradlew -p <main checkout> test`: 185 tests, 0 failures, 0 skipped
  (382 s). `./gradlew -p <main checkout> submit`: the main checkout's `build/submit/Player.java` and the kept copy
  `artifacts/f652c3f4/Player.java` are the same bytes (sha256 `f652c3f4…`, 97,305 characters, build `dbd44887`, config
  `4327692a`, `PARAMS = ""`).
- Not committed: this entry, the experiment README's paragraph on the time, the STATUS note. For the upload the file to
  paste is `artifacts/f652c3f4/Player.java`, after `python -B -I tools/arena.py follow v24 --selected v23` from the main
  checkout. Next: the user's word on the uploads (an exception).

## 2026-11-21 — v24 promoted to Legend: two Gold pastes while CG's queue stalled, the Gold games recovered from the opponents' battle lists, P1 keeps v24

The user's report ("апнулись в легенду"; the games had hung during the upload and could not be fetched, and after the
promotion they seemed gone). The worktree on 3e04289; the follow tool's files in the main checkout.

- **What happened** (v23 upload 3's `checks/arena.log` in the main checkout and the agents' creation times):
  `tools/arena.py follow v24 --selected v23` at 2026-11-20 01:00 found the main checkout's `build/submit/Player.java`
  playing as v24, saved v23 upload 3 (90 games) and named the file; the paste made agent 6911840 (01:02, submission
  41763628). No game finished in 10 minutes and the command stopped at 01:12. A second paste made agent 6911844 (01:14:53,
  submission 41763686); the command, started again, stopped at 01:25 for the same reason, with nothing registered (the
  tool registers an agent by the build marker of its first finished game). CG promoted 6911844 at 05:55: agent 6912091
  in Legend with the same submission, whose placement completed by 07:46 at 23.44, rank 76 of 129.
- **The state on 2026-11-21**: `tools/arena.py status` showed 6912091 in Legend, unregistered; CG's battle lists
  (`findLastBattlesByAgentId`) gave 0 battles for 6911840 and 6911844 and 110 finished for 6912091.
- **The recovery**: the global leaderboard's first 1,000 rows hold all 351 Gold agents; their battle lists, one call a
  second (6 minutes), held our Gold games in 31 lists (the lists hold 11 / 14 / 21 battles as quartiles, at most 234):
  10 games of 6911840 and 80 of 6911844, our submission ids 41763628 and 41763686. The rows went into the agents'
  snapshots as battle lists (`battles-recovered-from-opponents-20261121-004255.json`), and the script, its inputs
  (the leaderboard, the coverage, the agents' empty lists) and the registration script are kept in
  `replays/arena/v24/gold/upload-02/checks/recovery-2026-11-21/` (the main checkout; gitignored).
- **The registration** (a driver calling `tools/arena.py`'s own `register()` and `update_entry()`, after a dry run and a
  backup of the registry): v24 upload 1 (gold, 6911840, replaced by upload 2), upload 2 (gold, 6911844, `promotedTo`
  legend, no placement score, a note that it was never observed), upload 3 (legend, 6912091, CG's promotion of upload 2
  with the same submission); v23 upload 3 replaced by upload 1. Then `tools/arena.py fetch --agent 6911840` and
  `--agent 6911844` (10 and 80 games, `cgAttribute` SAME 10/10 and 80/80) and `tools/arena.py follow v24`, which
  resumed upload 3: the placement recorded (23.44, rank 76 of 129, 110 battles), 110 games fetched, SAME 110/110,
  marker `dbd44887` in all 200 games. The referee never removed our bot.
- **P1** (`python -B -I tools/arena_compare.py --candidate v24 --selected v23`): Gold "promoted: keep the candidate (v24/upload-2
  was promoted to legend during its placement; rebuild the baseline there)": **v24 is the selected version**; its Gold
  performance on the 90 games 27.89 ± 0.93 against v23's 24.41 ± 0.48 (the recovered games leave out the opponents who
  moved up or resubmitted, so it may lean high); Legend "no data": v24's first Legend placement 23.44, performance
  23.53 ± 0.53 at Legend's scale 2.62 fitted on that one upload; no noise margin of Legend's own (0 df).
- **The proxy's forward check (PV7)**: `cgCounter` with v23 and v24 on v24's Gold games (88 scripts) and Legend games
  (104 scripts), `replays/study/gold-v24-2026-11-21/` (`forward.csv` sha256 `2055cd61…`, `forward-legend.csv`
  `309a1f20…`); `tools/proxy_pair.py forward` refuses the Gold csv by its rule (88 scripts of v24, fewer than 100). As
  context with `--min-scripts 80`: −0.26 HP to knights on turns 0-49 (−0.83..+0.30) and −0.94 on 0-99 in Gold; −0.49
  (−0.99..+0.01) and −0.89 in Legend; both intervals overlap G6's −0.985 (−1.315..−0.655).
- **The league change**: PV1-PV7 lapse (`.ai/project.md`, P2), so P2's candidates are developed and screened but not
  promoted until the proxy is revised for Legend; `.ai/project.md`'s current league is Legend (the synchronizer rewrote
  `AGENTS.md` and `.ai/kit.lock.json`).
- **Other facts**: nine equal scores (six in Gold, three in Legend), each ranked with player 0 first while the battle
  list gives both players position 0 (ninety-three such games known); Legend: 16 deaths, 4 kills, 6 opponents removed.
- **Records**: `docs/arena-uploads.md` (Twenty-second candidate), `docs/BOTS.md` (v24's version row, `current`'s row,
  three upload rows, the artifact row), `docs/rules/inferred.md`, `docs/local-screen.md` (v24's row), `docs/STATUS.md`,
  `docs/SUMMARY.md`, `docs/PLAN.md`, `.ai/project.md`, `docs/bot-architecture.html` (v24's rules); the registry and the
  manifests are the tool's, copied from the main checkout byte for byte. Nothing is committed.
- Next, the user's calls: a second v24 placement in Legend (P1's baseline there), the noise margin of Legend's
  verdicts, a revision of the proxy for Legend (PV8).

## 2026-11-21 — v24's second Legend upload: the Legend baseline (22.19; mean 22.82)

The user asked for the second v24 placement in Legend ("Вторая загрузка v24"), then reported it finished ("2я загрузка
завершилась").
- **The runs** (upload 3's and upload 4's `checks/arena.log` in the main checkout): `python -B -I tools/arena.py follow
  v24`, started from this session at 11:15:31, saved upload 3 (110 games, none since its placement), named
  `artifacts/f652c3f4/Player.java` and waited 30 minutes; no agent came, and it stopped at 11:45:38 with nothing written.
  The same command ran again from 11:49:20 (not from this session). It saved upload 3 again, named the file at 11:49:25,
  saw the old agent's battle list empty at 11:50:32 and the new agent 6916421 (created 11:50:12, submission 41775401) at
  11:50:53. It registered the agent as v24 upload 4 in Legend at 11:51:41, once game 926815752 showed build `dbd44887`.
  It followed the placement from 1 % to its end at 15:14:15: **22.19, rank 83 of 129**. Then it fetched the 110 games
  and ran `cgAttribute` against the kept copy: SAME 110/110, 23,910 turns, marker `dbd44887` in all.
- **P1** (`python -B -I tools/arena_compare.py --candidate v24 --selected v23` from the branch, after copying the
  tool's four `docs/data` files byte for byte; it prints what upload 4's `checks/arena-compare.json` holds):
  - Gold still reads "promoted: keep the candidate"; Legend reads "no data", since v23 has no Legend placement.
  - v24 in Legend: 23.44 and 22.19, mean 22.82 (SD 0.88), performance 22.69 ± 0.43 over 220 games, at the scale 2.96
    refitted on the two uploads (upload 3 moves from 23.53 ± 0.53 to 23.55 ± 0.59; upload 4 21.77 ± 0.61).
  - P1's item 9 is met. Legend's own M is 1.77 on 1 df; the registry has no borrowed margin for Legend, so the tool
    uses it until the user decides (Silver and Gold borrowed Bronze's 2.46, 11 df).
- **The facts** (from the two manifests, `cgAttribute`'s turn counts for the removals, and the saved battle lists for
  the equal scores):
  - The field: opponents' median 21.07 against upload 3's 23.91; 62 won, 75 games at turn 250 (29 lost races), 6
    kills, 19 deaths.
  - Losses to weak players: 9 of the 33 games against players below 20 were lost, 7 of them deaths.
  - The spread: the performance gap to upload 3 is 1.78 ± 0.85 (2.1 SE), with the same code; v11's Gold pair was
    2.13.
  - Ten opponents were removed by the referee, one on turn 0 and nine in mid-game. In Legend 15 of 16 such removals
    came in mid-game, against 9 of 36 in Gold.
  - Nine equal scores (three ranked wins as player 0, six ranked losses as player 1; five against FrancoisB, whose
    eight games with us were all decided by 3 HP or less). In every saved list that holds the finished game, both
    players have position 0 (285 down to 28 lists).
- **The proxy on Legend's games** (context; PV1-PV7 lapsed with the league change):
  - `./gradlew cgCounter -Pbots=v23,v24` on both Legend uploads' games (relative paths into the main checkout's
    replays): 220 files, 204 games, 16 removals skipped, 8 s. The output is
    `replays/study/gold-v24-2026-11-21/forward-legend-2.csv` (sha256 `616a35c8…`, with its log).
  - `tools/proxy_pair.py forward --candidate v24 --control v23 --g6 docs/data/exp-2026-11-19-kite-fan/block-18/g6.json`
    reads −0.83 HP to knights on turns 0-49 (−1.21..−0.45) and −1.25 on 0-99: "agrees" with G6's −0.985
    (−1.315..−0.655).
  - The csv split by upload: upload 4 reads −1.18 (−1.76..−0.60) at the control's 4.23 HP; upload 3 reads −0.49 at
    2.59.
- **Records**: `docs/arena-uploads.md` (v24 in Legend, upload 4), `docs/BOTS.md` (v24's version row, upload 3's row,
  upload 4's row, the artifact row), `docs/rules/inferred.md` (a hundred and two equal scores), `docs/local-screen.md`
  (v24's row), `docs/STATUS.md`, `docs/SUMMARY.md`, `docs/PLAN.md`, the experiment README (On the arena),
  `docs/bot-architecture.html` (the Legend figures). The registry and the manifests are the tool's, copied from the main
  checkout byte for byte; the main checkout keeps the same uncommitted files until the merge. Nothing is committed.
- Next, the user's calls: the noise margin of Legend's verdicts (its own 1.77 or Bronze's 2.46), and a revision of the
  proxy for Legend (PV8).

## 2026-11-21 — Legend's noise margin: Bronze's 2.46

The user's decision ("Порог Bronze 2.46"): Legend's P1 verdicts borrow Bronze's M, as Silver's and Gold's do.
- The registry gains `noiseMargins.legend` (from bronze, M 2.46, decided 2026-11-21), written by `tools/arena.py`'s
  `write_registry`: six lines added, nothing else changed.
- `python -B -I tools/arena_compare.py --candidate v24 --selected v23` prints for Legend: "verdicts use M = 2.46 from
  bronze (the user's decision of 2026-11-21; this league's own M is context)". Legend's own M is 1.77 on 1 df. The run
  exits 0, and the verdicts stay "promoted: keep the candidate" in Gold and "no data" in Legend.
- The next Legend candidate rolls back if its mean is below v24's 22.82 by more than 2.46 and its rating below 22.69 by
  more than 2 SE of the difference; it rolls back early if its first placement is below 17.89. P2 promotes no candidate
  before the proxy's revision for Legend (PV8).
- Records: `docs/arena-uploads.md` (Legend noise margin; upload 4's noise bullet says the decision came the same day),
  `docs/STATUS.md`, `docs/SUMMARY.md`, `docs/PLAN.md`, `docs/BOTS.md` (upload 4's row), `.ai/project.md` (the noise row;
  `AGENTS.md` and `.ai/kit.lock.json` resynced by `python -B -I .ai/sync.py sync . --source
  C:/Disk_D/Programming/CG/cg-agent-kit`), `docs/bot-architecture.html` (the directions paragraph, whose P2 control was
  still v23 and selected version v22). Nothing is committed.

## 2026-11-28 — The road to Legend page; the architecture page compacted to v24's rules

The user's request: a digest of how the strategies moved to Legend, version by version, with charts and schemes, and a
more compact, current `docs/bot-architecture.html`. No bot code changed.
- **`docs/road-to-legend.html`** (new; Russian, standalone, 75 thousand characters): the placements by league (one panel
  a league: a dot a placement, a tick the version's mean, the league boss's rating as a reference line), the loop of one
  step, a card a version v01-v24 (where the idea came from, the rule, local S, the arena change), a matrix of levers and
  methods by version, the rule layers by version, local S against the arena change with the noise margin's band, what
  judged a candidate by date, the ideas that did not work, the conclusions. The charts are drawn by an inline script
  from the registry's 68 uploads embedded in the page (`docs/data/arena-uploads.json` as of 2026-11-21) and 24 version
  rows; hovering gives the values and a table view repeats them. The series colours are the first three slots of the
  dataviz skill's categorical palette, validated on the page's surfaces in both themes (`validate_palette.js` with
  `--pairs all`: all checks pass; aqua's 2.82 contrast on white is relieved by the direct labels and the table view).
- The arena change of a version on that page is the difference of the means of all its placements, in the league of
  its first placement, against its control's: v03 +4.62, v05 +2.89, v12 +3.45, v13 +1.27, where P1's verdicts, on the
  uploads of their day, had +4.15, +2.70, +3.28 and +1.44; the page says so under its sources. Local S per version is
  `docs/local-screen.md`'s (Local results against the arena); v10's is the evaluation against v08, v09's the screen.
- **`docs/bot-architecture.html`** rewritten from the code of `cr.bot.current` (MainBot, RoutePlanner, Params and
  CGRunner read whole): 50 thousand characters for 178 thousand. It holds v24's rules only: the per-version layers, the
  24-row version table, the closed directions and the history section left for the new page; the decision flowchart and
  the two priority lists became one cascade of question and command; the pseudo-code is v24's alone, folded; the 40
  parameters stand in one table by group. Two statements of the old page corrected on the way: `cr/bot/Params.java` is
  not in the artifact (`FileMerger`'s SHIP list), and `current` reproduces the snapshots from v08 on (`MainBotTest`),
  not from v01.
- Both pages are self-contained: the mermaid script from the CDN is gone (the app's file preview has no network and
  showed the diagram sources as text). The fonts still come from Google Fonts and fall back to the system's.
- Checked in the app's browser pane: no console message; the three charts, the matrix (16 rows) and the table view (25
  rows) built; the tooltips answer on every hit area; the dark theme by `data-theme`; the desktop layout at 1280 and
  the single column at 668 with no overflowing box.
- A slip while writing this entry: its first form went through `python -c` inside a double-quoted bash string, so bash
  took the backticks of the Markdown as command substitutions and ran the named paths as scripts (`docs/STATUS.md` and
  `docs/SUMMARY.md` name each other, hence an endless recursion of shells). Stopped after two minutes; 364 leftover
  `bash.exe` processes ended by their command line. What ran: "command not found" lines, Windows' `replace.exe` with
  the words of STATUS' header ("Invalid switch"), and once `python -B -I .ai/sync.py sync .` without `--source`, the
  kit's tracked sync (its output was not kept; the lock still names commit f4a5bd63 and differs from HEAD only in
  `AGENTS.md`'s hash, as after the intended sync). `git status` shows the intended files only, and the entry was then
  written with the Edit tool.
- Records: `.ai/project.md` (the records row names the new page and says the architecture page holds the rules in force
  only; the current-state pointer; `AGENTS.md` and `.ai/kit.lock.json` resynced by `python -B -I .ai/sync.py sync .
  --source C:/Disk_D/Programming/CG/cg-agent-kit`), `docs/BOTS.md` (the pointer under the title; the `current` row's
  stale "v23's" note), `docs/STATUS.md` (the header's list; the deferred army candidate's pointer), `docs/SUMMARY.md`.
  Not touched: the javadoc of `cr/bot/Params.java`, which still names the architecture page's directions section for the
  army direction of 2026-11-03 (now `docs/road-to-legend.html`, v06, and `docs/data/exp-2026-11-03-army/`).
- Checks before the commit: `python -B -I .ai/sync.py check .` with the local kit as source says the generated files
  match kit f4a5bd63; the tools tests (92) pass. No Gradle test was run: no code changed.
- Committed on the user's "Закомить и запуш" of the same day, and the branch
  `claude/legend-strategies-evolution-f8f2c7` goes to `origin` with this commit. `.ai/project.md` keeps "push — не
  делать" as the standing rule: this push is the user's explicit request and covers this branch only. master is not
  moved: it stays at b144fb5, 18 commits ahead of `origin/master` by the last fetch.
- The push (15:54): commit 8ff29dc, the same hash on `origin` by `git ls-remote`. The branch grows from master, so the
  push also put master's 18 commits since 206ae15 (v18 to v24) on GitHub under this branch's name; their file names and
  added lines were scanned for secrets before it, with no hit.
- Merged on the user's "Влей" of the same day: master in the main checkout (clean, at b144fb5, no Java process
  running) fast-forwards to this branch's head, the records commit that follows 8ff29dc. Nothing else is pushed:
  `origin/master` stays at 206ae15 and the branch on `origin` at 8ff29dc; pushing master is the user's call.
- master pushed on the user's "Да, отправить" of the same day (the answer to "Отправить master на GitHub?"): by a
  fetch just before, `origin/master` was still at 206ae15, with master 20 commits ahead and none behind, so the push is
  a fast-forward. master and this session's branch go to `origin` with the records commit that holds this line, one
  hash for both. In content GitHub gains two records commits only (ae74259 and this one): the other 19 were there under
  the branch's name since 15:54. `.ai/project.md` keeps "push — не делать" as the standing rule; this push is one
  explicit answer and covers these two refs.
