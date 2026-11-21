# Arena uploads: two placements per version (policy P1, 2026-10-29)

Status: **adopted 2026-10-29** at the user's suggestion, after they re-uploaded v01 to see the noise.
Taken from Back Track King's `docs/arena-uploads.md` (adopted there 2026-10-27, repository
`summer-challenge-2026-back-track-king` at `07a708c`), with this project's tools. It sets the arena
step of the promotion policy. The local screen a candidate passes before its first upload is policy P2
(`docs/local-screen.md`, adopted 2026-10-30).

## Why

- A placement here is 60 games against the Bronze field. The same artifact (`5bace689`) placed at
  **18.24** (rank 736/2296) and **16.08** (rank 1067/2294): 2.16 points apart. One upload cannot tell a
  candidate from noise. A third upload of the same configuration (`1e5d1a79`, with the build marker)
  placed at **18.98** (rank 654/2294).
- The score at the end of placement depends on which opponents the matchmaker serves and in which order.
  The three uploads met fields with median scores 17.82, 16.81 and 18.52 and won 60.0 %, 51.7 % and
  60.0 % of their games.

## Procedure

1. The candidate's artifact passes `submit` and both `procCheck` runs (`.ai/project.md`). Its sha256,
   build id and config id are recorded (`submit` prints them). The artifact prints the build id on turn
   0 (see "Build marker"). Preserve those exact bytes as `artifacts/<first 8 hex of its sha256>/Player.java`
   before another build replaces `build/submit`; see `docs/BOTS.md`, Artifacts.
Steps 2-4 are one command since 2026-11-04: `python -B -I tools/arena.py follow <label>`, started just
before the paste (Tools, below). The steps say what it does; the tools it runs stay usable alone.

2. **Before every Submit, save the live entry**: `tools/arena_snapshot.py` and `tools/arena_games.py`.
   CG lists the games of the live agent only: 6823071's list was empty after the re-upload.
3. The user submits. Register the new agent in `docs/data/arena-uploads.json` with its label, league,
   upload number, artifact, games-manifest path and pending placement (no invented score). Follow the placement with `arena_snapshot.py` (every 3 minutes, every minute from
   85 %) until `percentage` is 100 and `inProgress` is false. That first snapshot is the upload's
   **placement score**.
4. Download the games (`arena_games.py`). Check the code with `cgAttribute` against a kept copy of the
   uploaded artifact, `-Pbot=file:artifacts/<first 8 hex of its sha256>/Player.java` (gitignored;
   `build/submit` changes with every build), and check the markers in the manifest. Then complete the
   registry entry with placement and attribution evidence, and its row in `docs/BOTS.md` (Uploads).
   Where everything else goes: `.ai/project.md`, row "Записи после загрузки, эксперимента или решения".
   `tools/arena.py` fills the registry entry (placement and attribution); the rows and records for people
   stay to be written.
5. **Upload the same configuration again** (normally the same artifact) and repeat 3-4 (upload 2).
6. Decide within the current league with
   `python -I tools/arena_compare.py --candidate <label> --selected <label>`:
   - **Roll back** when the candidate's mean placement score is below the selected version's mean by more
     than **M** and its pooled performance rating is below by more than two standard errors of the
     difference. Rolling back means re-uploading the selected version's artifact, which adds an upload to
     its baseline and to the noise sample.
   - **Early rollback**: when upload 1 alone is below the selected mean by more than 2 M, skip upload 2.
   - **Otherwise** there is no clear sign that the candidate is worse, and it becomes the selected version
     (frozen copy, `docs/BOTS.md`, `docs/STATUS.md`, an entry in `docs/SUMMARY.md`). This does not show that it is not worse: with M ≈ 3,
     a candidate up to about 3 points worse passes.
7. **M = 2 × the SD of placement scores between uploads of one configuration**, pooled over the versions
   with two or more placement scores in the league. With two uploads per version the SD of a difference
   of means is about one SD, so M is about two standard errors. It is re-estimated with every upload.
   By the user's decision a league may use another league's M instead (`noiseMargins` in the registry):
   adopted 2026-11-04 for Silver, which uses Bronze's M (below, Silver noise margin).
8. **Promotion during a placement.** CG then replays the placement in the new league as a new agent. The
   old-league upload gets `promotedTo` and no placement score: its last partial score is context, and its
   games count for the ratings only. A promoted candidate is kept, since it passed the league's boss. The
   selected version's baseline is then rebuilt in the new league, from the promoted agent's placement and
   further uploads there.
9. **Leagues.** Scores compare within one league only. After a promotion the selected version needs two
   placement scores in the new league before the next candidate is judged there.
10. Win rate, opponents' median score, each upload's own performance rating and shared opponents are
    context. The pooled rating per version is the second condition of a rollback (item 6). The rating
    corrects for the field only in part (below).
11. **A placement cut short by another paste** (read so on 2026-11-18 for v21 upload 1, when a second paste
    followed the first after 82 seconds). The agent is replaced before its placement ends, so the upload has
    no placement score and never will: it counts for no mean and no M, its games count for the ratings, and
    the verdict does not wait for it, as with a promotion (item 8). `tools/arena_compare.py` lists such an
    upload as "cut short" (an entry with `replaced` and no placement score); before that it read it as still
    placing and answered "pending". The registry entry, the manifest and the games stay as the follow tool
    wrote them. The user had proposed deleting the upload and renumbering the rest, and on seeing this reading
    chose to keep the record ("Оставить как есть", 2026-11-18): it is P1's rule since (`.ai/project.md`).

The selected version needs two placement scores in the league before a candidate is judged against it.
v01 has three in Bronze.

**Configuration.** A label holds one configuration: the bot sources and the params. Its config id is the
first 8 hex digits of the sha256 of the merged code from `class Player {` to the runner section, plus the
PARAMS value as written (`cr.submit.Build.config`). The import header does not count, because the
runner's imports join it. Builds that differ only in the runner share the id. Params spelled differently
(`""` and the defaults written out) do not. A runner change
can still change play (the fallback, say), so such a build also passes `procCheck`, which compares its
play with in-process `current`. v01's artifacts `5bace689` and `1e5d1a79` (with the marker) share config
`4194117d`. `arena_compare.py` refuses a registry whose label mixes config ids, whose manifest belongs to
another agent or does not load, whose league is not a league name, or whose games carry a marker other
than the entry's build, or none of them carries that build. Games without a marker (no turn-0 answer)
are listed, not refused. A candidate with an upload still placing gets "pending".

## Replay storage

Our arena captures live under `replays/arena/<label>/<league>/upload-NN/`, and an upload directory
holds these three and nothing else:
- `games/<gameId>.json`: unchanged CodinGame responses;
- `snapshots/`: battle lists and leaderboard captures, raw;
- `checks/`: logs and reports, `arena.log` of `tools/arena.py` (with the output of the tools it ran),
  `cgAttribute.log`, `arena-compare.json`; uploads before 2026-11-04 also keep there the logs of their
  placements and, from v05 on, the one-off watch scripts (`*.sh`) that wrote them.

Upload numbers come from the registry; re-uploading a build does not create a new version. Keep the
number unique within a label, as required by `arena_compare.py`, including after promotion to another
league (v08's Silver uploads are 3 and 4).
External study/validation corpora remain in `replays/cg/legend-top` and `replays/cg2`.

`docs/data/arena-uploads.json` is the source for agent-to-version/league/upload identity. Its
`legacyUploads` array indexes pre-project captures and is excluded from P1 comparisons. Compact
games manifests stay in `docs/data/`; their `rawDirectory` and `snapshotDirectory` fields locate
the ignored files. Do not derive a version from the current source tree or from a folder name.

Run from the repository root:

```text
python -B -I tools/arena_games.py 6828013
python -B -I tools/arena_snapshot.py 6828013 aabzac bronze docs/data/arena-6828013-presubmit-2026-10-31.json
python -B -I tools/arena_games.py 6828013 --offline --manifest build/arena-6828013-check.json
```

Both downloaders select storage from the registry; the games manifest defaults to its `games`
field. Register a pending upload before downloading its games. The games downloader automatically
merges saved battle lists, existing games and previous manifest IDs, including after replacement
empties the live list. `--saved-list PATH` adds a list from elsewhere; `--registry PATH` selects an
alternate registry. `--offline` makes no requests and reports missing completed games as failures.

Snapshots follow the actual observed agent and league. An unregistered replacement/promotion goes
to `replays/arena/unknown/<league>/agent-<id>/snapshots`; register it before fetching games. Those
saved lists are automatically reused after registration. A known but conflicting turn-0 build marker
puts the replay in that agent's `unknown/.../games` directory and fails the fetch; missing markers
are retained as null (old builds and startup failures). Identity checks still require `cgAttribute`.
Failures produce a nonzero exit status; responses already saved are preserved.

The 2026-10-31 migration and original-to-current path mapping are recorded in
`docs/data/arena-layout-2026-10-31.json`. Historical raw captures, logs and derived CSV bytes are
unchanged; their embedded old paths can be resolved through that mapping.

The 2026-11-04 migration (`docs/data/arena-layout-2026-11-04/`: `migrate.py` and `record.json` with
every move and its sha256) restored that layout:
- the files written at the top of upload directories since v04 moved to `checks/`;
- the two snapshots left in `unknown/bronze/agent-6829912` joined v03 upload 3;
- the label `route` became **v04**: agents 6836411 and 6836589, uploaded as `current?ROUTE=1` and
  frozen later as v04 (they play as v04 command for command). The registry keeps the old name as
  `formerLabel`, and the two manifests point to `replays/arena/v04/`.

Older text here and in `docs/DEVLOG.md` keeps the name `route` and the old file locations; the record
maps them.

The 2026-11-10 relabel (`docs/data/arena-layout-2026-11-10/`: `relabel.py` and `record.json` with every move and its
sha256): the upload of agent 6868868, registered as v14 upload 1 after a paste of v12's artifact by mistake, is **v12
upload 3**. The registry keeps the old name as `formerLabel`, the two manifests point to
`replays/arena/v12/gold/upload-03`, and the upload's `checks/arena.log`, `cgAttribute.log` and `arena-compare.json`,
written under the label v14, keep their bytes.

## Tools

- `tools/arena.py`: one command for an upload, from the repository root.
  - `status` shows the leaderboard row of `aabzac` and the registered upload it belongs to; it writes
    nothing.
  - `follow <label> [--selected <label>]`, started just before the paste:
    1. finds the artifact and checks it before anything else. A label uploaded before: its kept copy. A label
       never uploaded (since 2026-11-10): the file that plays as the frozen version of that name, looked for in
       `build/submit/Player.java` and then among the kept copies no label registered, the newest first
       (`./gradlew playsAs -Pfile=... -Pas=<label>`: a few games as a process against the version, on maps that
       tell it from every other frozen version; about 6 s a file). A checkout without that version refuses and
       asks for the merge of its freeze. `--artifact` names the file instead; for a label never uploaded it must
       play as the version too. Bytes that another label registered are never taken, by default or by name
       (`./gradlew artifactInfo -Pfile=...` describes new bytes); another configuration under the label is
       refused. Before 2026-11-10 a new label took `build/submit/Player.java` unseen, with a warning when it was
       older than the newest kept copy (the fix of 2026-11-09 after v13 upload 1): on 2026-11-10 that file was
       v12's in the main checkout, `follow v14` named it for the paste and registered the paste as v14 upload 1;
    2. saves the live entry;
    3. names the file to paste, with its sha256 and build id, and warns when `build/submit/Player.java`
       holds other bytes. It then waits for the new agent. When the old agent's battle list is empty, the
       paste has reached CG and the leaderboard lags (7 minutes at upload 5): it says so instead of asking
       for another paste;
    4. reads the new agent's first finished game: the artifact's turn-0 marker confirms the paste. The marker
       of another kept copy in `artifacts/` that no other label owns registers that copy instead, with a warning
       (since 2026-11-09; since 2026-11-10, for a label never uploaded, only when that copy plays as the version
       too; new bytes among the kept copies are identified by `artifactInfo`, one Gradle call each). Any other
       build, including another label's artifact, stops the command before the registration, with the replay
       kept under `unknown/`; for another label's build the message names `follow <that label>`, which records
       the upload under its own label;
    5. registers the agent and keeps the artifact in `artifacts/`;
    6. follows the placement at P1's cadence while fetching the finished games a minute after the last
       fetch ended, stops on games with another build's marker, and records the placement score;
    7. runs `cgAttribute` and records its result, then prints the label's comparison (with
       `--selected`, the P1 verdict).

    A promotion during the placement becomes the next upload in the new league. Interrupted, the same
    command resumes. A complete entry without `attribution` (a follow stopped after the placement)
    resumes under its own label instead of starting a re-upload.
  - `fetch [--agent ID]` fetches the games again and reruns `cgAttribute`.

  Progress goes to the console and to the upload's `checks/arena.log`. Offline tests:
  `tools/tests/test_arena_follow.py`.
- `tools/arena_snapshot.py`: the leaderboard row (by pseudo) and the live battle list.
- `tools/arena_games.py`: the games of an agent and their manifest, including each game's build marker.
- `./gradlew cgAttribute`: which code played, from the validated replays.
- `tools/arena_compare.py`: checks `docs/data/arena-uploads.json` against the manifests and makes no
  requests. Offline tests: `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`.
  - Per upload: placement score, record and seats, the opponents' median score, and the performance
    rating. The rating is the opponent score at which the upload would score 50 %, from a logistic fit
    against the opponents' scores at download time. The scale is shared by the league's uploads (profile
    likelihood; 2.0 until 60 games, or when every group meets one opponent score). The standard error
    comes from the Fisher information and treats the scale as known.
  - Per upload, the games where the referee removed a player (game score -1: a timeout or invalid
    output), by side. CG counts them like any game, and so does every figure.
  - Per version: the mean and SD of its placement scores and the pooled rating.
  - Per league: M, and the stratified head-to-head on shared opponents.

## Build marker

Code Royale has no message channel. The referee kills a player for a token after WAIT or MOVE, and after
BUILD unless the build warns first. A token on the TRAIN line that is not a site id also kills. The
artifact instead prints its build id on turn 0 as its TRAIN line, one site id 0-15 per hex digit. For
build `e5417a83` the line is `TRAIN 14 5 4 1 7 10 8 3`. No barracks exist on turn 0, so the referee only
warns `Cannot spawn from 14: not a barracks` and trains nothing, while the replay keeps the line in the
agent's stdout. Bronze maps have 24 sites. The runner prints no marker below 16 sites, so every printed
site id exists.

Live evidence before the first marked upload (356 local games, 2026-10-29):
- The local replays held 352 `Cannot spawn from N: not a barracks` warnings in 21 games, all from
  single-site TRAIN lines and none fatal; 16 of them were on turn 0.
- In 906359074 and 906522694 a player sent `BUILD s BARRACKS-KNIGHT` and `TRAIN s` on turn 0. The TRAIN
  got this warning, and the same TRAIN trained on turn 1. So no barracks exist when the turn-0 TRAIN is
  processed.
- The per-site warnings on multi-site TRAIN lines were all `Barracks N is training`: 69, of which 65 name
  the first site and 4 a later one where the earlier sites could train. So the referee checks the sites one
  by one, in order. Those lines also drew 381 `Training too many creeps` warnings.
- An 8-site TRAIN line was seen live: 17 turns of `TRAIN 3 4 10 13 14 16 20 22` in 912219998 (Silver), all
  of them barracks, with gold and creep-cap warnings and no kill.
- No live TRAIN line had several sites without barracks, and none has repeated a site yet. A build id with
  a repeated hex digit repeats a site id. In the repo referee the per-site check warns on the first id
  before the duplicate check runs, so this should still be a warning.

The first marked upload was the live check of eight sites without barracks (agent 6824680, v01 upload 3,
2026-10-29). A repeated site is still unchecked (below).
- All 60 placement games carry `TRAIN 14 5 4 1 7 10 8 3` on turn 0 (`arena_games.py`: markers
  `e5417a83` 60 of 60).
- Each game drew exactly one warning for it, `Cannot spawn from 14: not a barracks`. The seven later
  sites drew none, so the referee stops at the first site without barracks. No game ended on turn 0; the
  shortest lasted 39 turns. In 2 games the queen's turn-0 BUILD targeted site 14 itself; the TRAIN still
  only warned.
- `cgValidate` matched every warning (2,121 of 2,121 turns with a warning, 6,222 turns). `cgAttribute`
  against the kept copy gave SAME in 60 of 60.
- Apart from the marker the agent drew no warning in these games. The opponents drew 226 single-site
  `not a barracks` warnings and one more `Barracks N is training` on a multi-site line (`TRAIN 5 16` in
  913236684, turn 50).

A repeated site is still not seen live: build `e5417a83` has eight distinct hex digits. In the repo
referee the duplicate check runs only after every site has passed the barracks check. On turn 0 no site
has barracks, and live the check stops at the first site, so a repeated site should never reach the
duplicate check.

- The build id is the first 8 hex digits of the sha256 of the artifact with an empty BUILD literal.
  `FileMerger` writes and prints it, after checking that the artifact has no second literal.
  `procCheck` and `cgAttribute` check it against the artifact's content.
- An artifact built before the marker (`5bace689`, say) has no BUILD literal and no build id.
- `arena_games.py` records each game's marker. `cgAttribute` prints the marker per game, also when turn
  0 is not compared, and in its summary.
- The marker is self-reported identity: it names the build the agent says it is. A bot without a marker
  (in-process `current`, or a build before the marker) is excused the recorded marker, so `cgAttribute`'s
  SAME shows that the play matches, and the markers name the build.

## First noise measurement (2026-10-29)

`python -I tools/arena_compare.py --candidate v01 --selected v01` on `docs/data/arena-uploads.json`:

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v01/upload-1 | 6823071 | 18.24, rank 736/2296 | 60 | 60.0 ± 6.3 | 21 of 33 | 15 of 27 | 17.82 | 18.16 ± 0.38 |
| v01/upload-2 | 6823455 | 16.08, rank 1067/2294 at 20:51 | 60 | 51.7 ± 6.5 | 20 of 30 | 11 of 30 | 16.81 | 16.78 ± 0.37 |

- Same bytes: `cgAttribute` finds every game of both uploads identical to `5bace689` (7,230 and 6,413
  turns).
- **SD 1.53, M ≈ 3.05 CG points** (one pair, one degree of freedom: provisional).
- The performance ratings differ by 1.38 ± 0.53 at the fitted logistic scale 1.32. That is 2.6 standard
  errors for identical code. The scale is weakly identified: its 95 % profile interval is about
  0.76-2.81, and at scale 2.0 the gap is 2.0 standard errors. A likelihood-ratio test with the scale
  profiled out gives z ≈ 2.3 (review, 2026-10-29). Either way, the rating's standard error understates the
  spread between placements. It is the weaker condition of a rollback: it can prevent one, never cause
  one.
- Shared opponents: 2 players with one game each. The tool's +100 ± 50 pp means nothing at this size, so
  this is context only.
- Upload 2's placement was not watched. Its first completed snapshot is from 20:51. The score is its
  placement-end score: the leaderboard last updated it at 15:51, and no game followed the 60. The rank
  is from 20:51.
- The old entry 3315948 (agent created 2020-11-23 22:01 UTC, last score update 2026-10-17 23:46 UTC)
  stood at 19.64, rank 559, on 2026-10-28. That is a long-run rating, not a placement score, so it is compared with neither upload.

Consequence: with M ≈ 3 points the arena step catches only large regressions. A candidate's improvement
has to be shown locally first (phase 3). More uploads per version lower the noise of a mean (SD/√k) and
refine M.

## Noise after three uploads (2026-10-30)

The user uploaded v01 a third time, as the marked artifact `1e5d1a79` (same config `4194117d`). The table,
the mean, SD and M, the pooled rating and the shared opponents come from
`python -I tools/arena_compare.py --candidate v01 --selected v01`. The other figures come from
`python -B -I docs/data/noise-2026-10-30/noise.py`, run from the repository root (output
`docs/data/noise-2026-10-30/noise.txt`). It uses the same logistic model:

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v01/upload-1 | 6823071 | 18.24, rank 736/2296 | 60 | 60.0 ± 6.3 | 21 of 33 | 15 of 27 | 17.82 | 18.16 ± 0.39 |
| v01/upload-2 | 6823455 | 16.08, rank 1067/2294 at 20:51 | 60 | 51.7 ± 6.5 | 20 of 30 | 11 of 30 | 16.81 | 16.78 ± 0.37 |
| v01/upload-3 | 6824680 | 18.98, rank 654/2294 | 60 | 60.0 ± 6.3 | 22 of 33 | 14 of 27 | 18.52 | 18.93 ± 0.41 |

- Same configuration: `cgAttribute` finds every game identical to the uploaded artifact (7,230, 6,413 and
  6,222 turns).
- Upload 2's 31 wins include 3 games where the referee removed the opponent for not answering turn 0
  (913110374, 913114190, 913119798; game score -1). CG counts them, and so do the figures here. No game of
  the three uploads removed v01. `arena_compare.py` now lists such games per upload and side.
- **Mean 17.77, SD 1.51 (2 df), M = 3.01.** The pair alone gave 1.53 and 3.05. Still provisional: with
  2 df the 95 % interval of the SD is 0.78-9.47, so that of M is 1.6-19.
- Pooled rating 17.92 ± 0.23 (180 games), at the logistic scale 1.33 fitted on all three. The scale's 95 %
  profile interval is 0.88-2.24.
- The three ratings of identical code spread more than their standard errors allow. Their SD is 1.09,
  2.8 times the mean standard error (0.37-0.41); that ratio is a 2-df figure too.
  - A likelihood-ratio test of one rating for all 180 games against one per upload, with the scale fitted
    in each model, gives 11.1 on 2 df (p ≈ 0.004).
  - Cochran's Q gives 15.9 on 2 df at the fitted scale and 8.7 at scale 2.0.
  - Upload 3, the new data, against the pooled rating of uploads 1-2 (17.46 ± 0.27): z ≈ 3.0.
  - Without the 3 forfeits: upload 2 won 28 of 57, its rating is 16.67, and the likelihood ratio is 12.2
    (p ≈ 0.002).
  - Matchups with individual opponents cannot produce this. Each upload met 56-59 different opponents,
    so such effects are independent from game to game and stay within the standard errors. The cause has
    to be shared by the games of one upload (the field or the conditions of its time window), or the
    spread is chance, which the tests make unlikely.
- Consequence for P1: the rating's standard error understates the spread between placements, so the
  second rollback condition (rating below by more than two standard errors) is easy to meet, and in
  practice a rollback rests on M. The policy is unchanged. Scaling the rating's standard error by the
  observed overdispersion would make the condition informative; adopting that is a policy decision.
- Seats over the 180 games: seat 0 won 63 of 96 (65.6 %), seat 1 40 of 84 (47.6 %); two-proportion
  z ≈ 2.5. The opponents' median scores were 17.46 and 17.42. A logistic fit with an intercept per upload
  and the opponent's score gives seat 1 -0.795 ± 0.344 (z ≈ -2.3): seat 1 lowers the rating by about 1.1
  points. Adding the game's order within its placement gives -0.815 ± 0.347. Without the 3 forfeits: 61
  of 94 and 39 of 83.
  Greedy self-play leans the same way (player 0 won 187, player 1 110 of 300). This is a phase 3 item in
  `docs/PLAN.md`.
- Shared opponents: 2-3 players per pair of uploads, context only.

## First candidate: v02, two uploads (2026-10-30)

v02 is v01 with the targeted fix UNSTICK (`docs/local-screen.md`). Its P2 final evaluation gave S 0.5032
against v01. The user chose to upload it anyway, although P2 recommends an upload from S ≥ 0.60 only.
The agent submitted both uploads in the desktop app's built-in browser, each with the user's explicit
permission, and checked CG's saved IDE code by sha256 against the artifact.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v02/upload-1 | 6826276 | 17.23, rank 891/2289 | 60 | 61.7 ± 6.3 | 19 of 30 | 18 of 30 | 16.02 | 16.74 ± 0.43 |
| v02/upload-2 | 6827094 | 18.40, rank 715/2289 | 60 | 60.0 ± 6.3 | 19 of 26 | 17 of 34 | 18.00 | 18.39 ± 0.39 |

- **Same code:** `cgAttribute` finds every game identical to `52724496` (5,983 and 7,084 turns), with the
  marker `a2c71dbb` in all 120.
  - In-process v01 differs in 2 and in 4 games, so UNSTICK changed the play in 6 of 120.
  - The marker repeats site 11, and live it only warned.
  - Opponents' turn-0 timeouts: 1 and 2 games. v02 was never removed.
- **Ties:** one tie game in each placement, 0:0 and 50:50. CG ranked player 0 first in both, as in the
  two earlier known ties.
- **Verdict** (`python -I tools/arena_compare.py --candidate v02 --selected v01`, logistic scale 1.35):
  **not clearly worse**.
  - The mean is 17.81 against 17.77, +0.05 against −M.
  - The pooled rating is 17.68 ± 0.29 against 17.92 ± 0.23, −0.24 against −2 SE = −0.75.
  - v02 becomes the selected version, with its Bronze baseline these two uploads.
- **Noise:** v01's three uploads and v02's two pool to SD 1.32 on 3 df, **M = 2.64**. That is still
  provisional: the 95 % interval of M is about 1.5-9.8. Since v02 played as v01 in 114 of 120 games, its
  pair is in effect more samples of v01's spread.
- **Matchmaking:** after upload 1's first 10 games, CG scheduled no battle for about 26 minutes (10:01 to
  10:27), then resumed. A re-submit would not have helped, so the user waited.

## Second candidate: v03, early towers (2026-10-30)

v03 is v02 with `INCOME_TARGET=3, MAX_TOWERS=8` (`docs/data/exp-2026-10-30-towers/`). Its P2 final
evaluation gave S 0.815 against v02, so P2 recommends the upload. The agent uploaded it with the user's
permission, the code swapped into the IDE's Play request and checked by sha256.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v03/upload-1 | 6827580 | 23.25, rank 240/2290 | 60 | 61.7 ± 6.3 | 25 of 36 | 12 of 24 | 23.07 | 23.25 ± 0.43 |
| v03/upload-2 | 6828013 | 20.67, rank 428/2290 | 60 | 65.0 ± 6.2 | 25 of 34 | 14 of 26 | 19.48 | 20.22 ± 0.40 |

- **Same code:** `cgAttribute` finds every game identical to `d6266d41` (10,194 and 8,286 turns), with
  the marker `cd1f3d33` in all 120.
- **After upload 1:** 23.25 was +5.44 above v02's mean (17.81), so P1 asked for upload 2.
- **Verdict after two uploads** (logistic scale 1.37): **not clearly worse**, so v03 is selected. Its Bronze
  baseline is 23.25 and 20.67.
  - The mean is 21.96, +4.15 against −M = −2.92.
  - The pooled rating is 21.75 ± 0.34 against v02's 17.68 ± 0.30, +4.06 against −2 SE = −0.90.
  - P1 claims no superiority. Even so, both measures are about 4 points above v02, and the local screen
    predicted that direction.
- **Noise:** v01's three, v02's two and v03's two uploads pool to SD 1.46 on 4 df, **M = 2.92**. That is
  still provisional: the 95 % interval of M is about 1.75-8.4. v03's two placements differ by 2.58.
- **Placement speed:** upload 2 placed in 38 minutes; upload 1 took two hours.

## The selected v03, a third upload (2026-10-31)

The user re-submitted v03 on 2026-10-31 at 01:07 (agent 6829912). Nobody watched the placement. The
first snapshot after it (02:13) shows it complete, and the leaderboard last updated the score at 02:06.
The live entry 6828013 was not saved before the re-submit. Its battle list was empty afterwards, and its
60 placement games were already stored.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v03/upload-1 | 6827580 | 23.25, rank 240/2290 | 60 | 61.7 ± 6.3 | 25 of 36 | 12 of 24 | 23.07 | 23.24 ± 0.41 |
| v03/upload-2 | 6828013 | 20.67, rank 428/2290 | 60 | 65.0 ± 6.2 | 25 of 34 | 14 of 26 | 19.48 | 20.19 ± 0.39 |
| v03/upload-3 | 6829912 | 23.37, rank 233/2289 at 02:13 | 60 | 63.3 ± 6.2 | 20 of 31 | 18 of 29 | 22.72 | 23.22 ± 0.39 |

From `python -I tools/arena_compare.py --candidate v03 --selected v02` (logistic scale 1.30, fitted on
all eight uploads; with it the earlier uploads' ratings move by up to 0.03).
- **Same code:** `cgAttribute` finds every game identical to `d6266d41` (10,047 turns), with the marker
  `cd1f3d33` in all 60. cgValidate: 60/60, no mismatch.
- Two wins are opponents' timeouts on turns 223 and 86. No tie.
- **v03's baseline in Bronze:** mean 22.43, SD 1.53 (3 uploads). Pooled rating 22.35 ± 0.26 (180 games).
  The decision of 2026-10-30 stands: against v02 the mean is +4.62 (−M = −2.81) and the rating +4.68
  (−2 SE = −0.77).
- **Noise:** v01's three, v02's two and v03's three uploads pool to SD 1.41 on 5 df, **M = 2.81**. Still
  provisional: the 95 % interval of M is about 1.75-6.9.
- **Ratings of identical code** are 23.24, 20.19 and 23.22. Their SD is 1.76, against standard errors of
  about 0.40, and Cochran's Q is 40.3 on 2 df at the fitted scale. Upload 2 met weaker opponents (median
  19.48 against 23.07 and 22.72) and won about as often as the other two. As with v01, the rating's
  standard error understates the spread between placements. The policy is unchanged.
- **Placement speed:** 59 minutes.
- **The gap to the boss** (above about 27.1): about 4.7 points from v03's mean, 3.7 from its best
  placement.

## Third candidate: `route` (ROUTE=1), first upload (2026-11-02)

The user pasted the artifact `da914c4c` (`current` with PARAMS `ROUTE=1`, commit eb5dd14; P2 final
evaluation S 0.5856 against v03, below the 0.60 recommendation, uploaded by the user's decision) on
2026-11-01 at 23:56 (agent 6836411), replacing v03 upload 3, which was saved before the paste
(`docs/data/arena-6829912-presubmit-2026-11-01.json`). The placement was watched as the procedure
says (every 3 minutes, every minute from 85 %): the first complete snapshot came at 01:30, 93 minutes
after the paste, with the score last updated at 01:29 (42 snapshots in
`replays/arena/route/bronze/upload-01/snapshots`).

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| route/upload-1 | 6836411 | 22.89, rank 263/2288 | 60 | 65.0 ± 6.2 | 20 of 30 | 19 of 30 | 21.33 | 22.39 ± 0.43 |
| v03, three uploads | 6827580, 6828013, 6829912 | mean 22.43, SD 1.53 | 180 | | | | | 22.37 ± 0.27 |

From `python -I tools/arena_compare.py --candidate route --selected v03` (logistic scale 1.40, fitted on
all nine uploads; with it the earlier ratings move by up to 0.04, v03's pooled rating from 22.35 to 22.37).
- **Same code:** `cgAttribute` finds every game identical to `da914c4c` (SAME 60/60, 9,770 turns, every
  compared turn validated by the simulator), with the marker `5c7e3bf0` in all 60.
- Three wins are opponents' timeouts ("failed to provide 2 lines of output in time"): on the first turn
  (915286015, a startup timeout), turn 94 (915286510) and turn 97 (915313197), counted as for v03's games.
  No tie.
- **Against v03's baseline:** the placement score is +0.46 over the mean (22.89 against 22.43); the early
  rollback line is −2M = −5.62, so there is no early rollback. The rating is +0.02 ± 0.51 (22.39 ± 0.43
  against 22.37 ± 0.27). The tool's verdict: upload the candidate again; the P1 decision needs the mean of
  two uploads.
- **Noise:** M stays 2.81 (5 df); one upload of `route` adds no degree of freedom.
- **Shared opponents** (context, tiny samples): against v03/upload-1, 6 players and 7 games, 57.1 % for
  route against 83.3 % for v03 (stratified −21.1 ± 28.1 pp); against v03/upload-3, 5 players and 6 games,
  33.3 % against 66.7 % (−33.3 ± 28.9 pp); against v03/upload-2 one game each, both won.
- **Local prediction:** P2 put the candidate about +0.46 rating points head-to-head against v03 (S 0.5856
  at scale 1.33). The first placement is +0.46 on the mean, which is well inside the placement noise
  (M 2.81) and says nothing yet about the arena effect.
- **Placement speed:** 93 minutes.
- **The gap to the boss** (above about 27.1): about 4.2 points from this placement.

## The `route` candidate, second upload and the P1 verdict (2026-11-02)

The user pasted the same artifact `da914c4c` again on 2026-11-02 at 01:42 (agent 6836589), 13 minutes
after upload 1's placement was complete and saved. The placement was watched as before: the first
complete snapshot came at 03:39, 117 minutes after the paste, with the score last updated at 03:39:27
(55 snapshots in `replays/arena/route/bronze/upload-02/snapshots`).

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| route/upload-1 | 6836411 | 22.89, rank 263/2288 | 60 | 65.0 ± 6.2 | 20 of 30 | 19 of 30 | 21.33 | 22.43 ± 0.46 |
| route/upload-2 | 6836589 | 22.10, rank 302/2288 | 60 | 66.7 ± 6.1 | 23 of 31 | 17 of 29 | 20.99 | 21.56 ± 0.46 |
| route, two uploads | | mean 22.50, SD 0.56 | 120 | | | | | 22.01 ± 0.33 |
| v03, three uploads | 6827580, 6828013, 6829912 | mean 22.43, SD 1.53 | 180 | | | | | 22.39 ± 0.28 |

From `python -I tools/arena_compare.py --candidate route --selected v03` (logistic scale 1.51, fitted on
all ten uploads; with it the earlier ratings move by up to 0.09, v03's pooled rating from 22.37 to 22.39).
- **Same code:** `cgAttribute` finds every game of upload 2 identical to `da914c4c` (SAME 60/60, 9,492
  turns, every compared turn validated by the simulator), with the marker `5c7e3bf0` in all 60.
- No opponent was removed by the referee in upload 2, and no tie.
- **Against v03's baseline:** the mean of two placements is +0.07 over v03's mean (22.50 against 22.43;
  the rollback line is −M = −2.61). The pooled rating is −0.38 ± 0.43 (22.01 ± 0.33 against
  22.39 ± 0.28; the rollback line is −2 SE = −0.87). Neither rollback condition holds. **Verdict: not
  clearly worse**, so under P1 `route` (`current?ROUTE=1`, artifact `da914c4c`) is the selected version
  from 2026-11-02, and the next candidate is judged against its two placements. This does not show that
  it is better: a difference up to about M is invisible here, and the rating difference is below zero by
  less than one standard error. Frozen as v04 on 2026-11-02 by the user's decision (ROUTE on by default
  in `current`); the live entry stays `route` upload 2.
- **Noise:** v01's three, v02's two, v03's three and `route`'s two uploads pool to SD 1.30 on 6 df,
  **M = 2.61** (before: 2.81 on 5 df). The 95 % interval of M is about 1.7-5.8. `route`'s two placements
  differ by 0.79.
- **Ratings of identical code** are 22.43 and 21.56 (SE 0.46 each), a difference of 0.87 ± 0.65: within
  the noise, unlike v01's and v03's spreads.
- **Shared opponents** (context, tiny samples): the two `route` uploads share 5 players (6 games), 40.0 %
  against 16.7 %; against v03/upload-1, 5 players and 5 games, 60.0 % for route against 80.0 % for v03
  (stratified −20.0 ± 31.6 pp).
- **Local prediction against the arena:** P2 put the candidate about +0.46 rating points head-to-head
  against v03 (S 0.5856 at scale 1.33); the arena shows +0.07 on the means and −0.38 ± 0.43 on the
  ratings. Both are inside the placement noise, so the arena neither confirms nor contradicts the local
  result; it only rules out a large loss.
- **Placement speed:** 117 minutes (upload 1: 93).
- **The gap to the boss** (above about 27.1): about 4.6 points from the mean of the two placements, 4.2
  from the better one.

## Fourth candidate: v05 (two mines before the barracks), first upload (2026-11-03)

The user pasted the artifact `13b3ec0c` (v05 = `current` with empty PARAMS, MINES_FIRST=2 by default,
commit 496bcc5; P2 screen S 0.7645 and final evaluation S 0.7556 against v04, the recommendation met) on
2026-11-03 at 14:40 (agent 6841317, submission 41622286), replacing `route` upload 2, whose placement
was complete and saved. The discovery snapshot at 14:42 (25 %, 13 wins of 16) went to the unknown
folder and was moved into `replays/arena/v05/bronze/upload-01/snapshots`; the watch (every 3 minutes)
found the placement complete at 14:51, 11 minutes after the paste, with the score last updated at
14:51:21 (5 snapshots, log `placement-watch.log` beside them).

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v05/upload-1 | 6841317 | 23.93, rank 144/2289 | 60 | 68.3 ± 6.0 | 22 of 31 | 19 of 29 | 22.70 | 23.60 ± 0.51 |
| route, two uploads | 6836411, 6836589 | mean 22.50, SD 0.56 | 120 | | | | | 22.06 ± 0.35 |

From `python -I tools/arena_compare.py --candidate v05 --selected route` (logistic scale 1.63, fitted on
all eleven uploads; with it the earlier ratings move by up to 0.05, `route`'s pooled rating from 22.01 to
22.06, v03's from 22.39 to 22.42).
- **Same code:** `cgAttribute` finds every game identical to `13b3ec0c` (SAME 60/60, 9,613 turns, every
  compared turn validated by the simulator), with the marker `cc541951` in all 60.
- One win is an opponent removed by the referee (916020840), counted as for the earlier uploads. No tie.
- **Against `route`'s baseline:** the placement score is +1.43 over the mean (23.93 against 22.50); the early
  rollback line is −2M = −5.21, so there is no early rollback. The rating is +1.54 ± 0.62 (23.60 ± 0.51
  against 22.06 ± 0.35). The tool's verdict: upload the candidate again; the P1 decision needs the mean of
  two uploads.
- **Noise:** M stays 2.61 (6 df); one upload of v05 adds no degree of freedom.
- **Shared opponents** (context, tiny samples): against route/upload-1, 4 players and 5 games, 60.0 % for
  v05 against 50.0 % for route (stratified +15.4 ± 34.0 pp); against v03/upload-1, 8 players and 9-10
  games, 55.6 % against 50.0 % (+7.4 ± 23.6 pp).
- **Local prediction:** P2 put the candidate about +1.7 rating points head-to-head against v04 (S 0.7556
  at scale 1.5). The first placement is +1.43 on the mean and +1.54 on the rating: in the direction and
  of the size the local result predicted, though one placement is inside the placement noise (M 2.61).
- **Placement speed:** 11 minutes (the earlier placements took 93-117 minutes).
- **The gap to the boss** (above about 27.1): about 3.2 points from this placement.

## The v05 candidate, second upload and the P1 verdict (2026-11-03)

The user pasted the same artifact `13b3ec0c` again at 14:58 (agent 6841407, submission 41622456),
replacing upload 1, whose placement was complete and saved. The discovery snapshot at 14:58 (15 %, 11 wins
of 12) was moved into `replays/arena/v05/bronze/upload-02/snapshots`; the watch found the placement
complete at 15:11, 13 minutes after the paste, with the score last updated at 15:10:25 (5 snapshots).

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v05/upload-1 | 6841317 | 23.93, rank 144/2289 | 60 | 68.3 ± 6.0 | 22 of 31 | 19 of 29 | 22.70 | 23.59 ± 0.51 |
| v05/upload-2 | 6841407 | 26.47, rank 27/2289 | 60 | 68.3 ± 6.0 | 25 of 37 | 16 of 23 | 25.17 | 26.02 ± 0.49 |
| v05, two uploads | | mean 25.20, SD 1.80 | 120 | | | | | 24.90 ± 0.37 |
| route, two uploads | 6836411, 6836589 | mean 22.50, SD 0.56 | 120 | | | | | 22.05 ± 0.35 |

From `python -I tools/arena_compare.py --candidate v05 --selected route` (logistic scale 1.61, fitted on
all twelve uploads).
- **Same code:** `cgAttribute` finds every game of upload 2 identical to `13b3ec0c` (SAME 60/60, 8,897
  turns, every compared turn validated), marker `cc541951` in all 60. No opponent removed, no tie.
- **Against `route`'s baseline:** the mean is +2.70 (25.20 against 22.50) with −M = −2.77; the pooled
  rating is +2.86 ± 0.51 (24.90 ± 0.37 against 22.05 ± 0.35) with −2 SE = −1.01. Neither rollback
  condition holds: **v05 is not clearly worse and becomes the selected version** (P1). The gain is of the
  size M, not above it, so it is the direction of the evidence, not a proof of superiority (the
  rating difference of 5.6 SE says more, with the SE caveat of the noise section).
- **Noise:** M = 2.77 (7 df): v05's two placements differ by 2.54 (SD 1.80), the largest spread after
  v01's and v03's.
- **Same opponents' field?** Upload 2 met stronger opponents (median 25.17 against 22.70 in upload 1) and
  won the same 41 of 60, hence the higher score; the win rate is identical. Shared opponents with the
  route uploads: 2 players and 2 games each, both won by v05 against 50 % for route (context, tiny).
- **Local prediction:** P2 put the candidate about +1.7 rating points head-to-head against v04; the arena
  shows +2.7 on the mean and +2.9 on the rating. The arena agrees with the local direction and exceeds the
  size; a head-to-head number and a field number differ by construction.
- **Placement speed:** 13 minutes.
- **The gap to the boss** (above about 27.1): about 1.9 points from the mean, 0.6 from upload 2 (rank 27;
  `eligibleForPromotion` false in the final snapshot).

## The selected v05, a third upload (2026-11-03)

The user pasted the same artifact `13b3ec0c` a third time at 15:30 (agent 6841579; "I ran one more
series"), replacing upload 2, whose placement was complete and saved. Nobody watched the placement: the
discovery snapshot by pseudo at 15:56 found it complete (score last updated 15:41, 11 minutes after the
paste); its raw responses were moved into `replays/arena/v05/bronze/upload-03/snapshots`.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v05/upload-1 | 6841317 | 23.93, rank 144/2289 | 60 | 68.3 ± 6.0 | 22 of 31 | 19 of 29 | 22.70 | 23.63 ± 0.54 |
| v05/upload-2 | 6841407 | 26.47, rank 27/2289 | 60 | 68.3 ± 6.0 | 25 of 37 | 16 of 23 | 25.17 | 26.07 ± 0.53 |
| v05/upload-3 | 6841579 | 25.77, rank 53/2289 | 60 | 71.7 ± 5.8 | 22 of 30 | 21 of 30 | 23.33 | 24.98 ± 0.55 |
| v05, three uploads | | mean 25.39, SD 1.31 | 180 | | | | | 24.96 ± 0.32 |
| route, two uploads | 6836411, 6836589 | mean 22.50, SD 0.56 | 120 | | | | | 22.09 ± 0.37 |

From `python -I tools/arena_compare.py --candidate v05 --selected route` (logistic scale 1.72, fitted on
all thirteen uploads; with it the earlier ratings move by up to 0.11; `arena-compare.json` beside the games).
- **Same code:** `cgAttribute` finds every game of upload 3 identical to `13b3ec0c` (SAME 60/60, 8,962
  turns, every compared turn validated), marker `cc541951` in all 60. One win is an opponent removed by
  the referee (916040203, counted like any game). No tie.
- **v05's baseline in Bronze:** mean 25.39, SD 1.31 (3 uploads); pooled rating 24.96 ± 0.32 (180 games).
  The decision of 2026-11-03 stands: against `route` the mean is +2.89 (−M = −2.61) and the rating +2.87
  (−2 SE = −0.97).
- **Noise:** v01's three, v02's two, v03's three, route's two and v05's three uploads pool to SD 1.31 on
  8 df, **M = 2.61** (2.77 before).
- **Ratings of identical code:** 23.63, 26.07 and 24.98, SD 1.22 against standard errors of about 0.54; as
  with v01 and v03, the spread between placements exceeds the rating's standard error.
- **Placement speed:** 11 minutes.
- **The gap to the boss** (above about 27.1): about 1.7 points from v05's mean, 0.6 from its best
  placement. The rollback artifact for the next candidate stays `13b3ec0c`.

## Fifth candidate: v06 (a second tower under threat, the army flags), first upload (2026-11-03)

The user pasted `1a9f3e81` at 17:39 (agent 6842260, submission 41624586; "I pasted it, watch"), replacing
v05's upload 3, whose placement was complete and saved. The discovery snapshot at 17:40 (18 %, 12 wins of
13) was moved into `replays/arena/v06/bronze/upload-01/snapshots`; the watch (`placement-watch.sh`, `.log`
there) found the placement complete at 17:55, 16 minutes after the paste, with the score last updated at
17:54 (7 snapshots).

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v06/upload-1 | 6842260 | 27.09, rank 1/2290 (local rank among the players) | 60 | 71.7 ± 5.8 | 22 of 31 | 21 of 29 | 25.55 | 26.79 ± 0.60 |
| v05, three uploads | 6841317, 6841407, 6841579 | mean 25.39, SD 1.31 | 180 | | | | | 25.02 ± 0.34 |

From `python -I tools/arena_compare.py --candidate v06 --selected v05` (logistic scale 1.86, fitted on all
fourteen uploads; `arena-compare.json` beside the games).
- **Same code:** `cgAttribute` finds every game identical to `1a9f3e81` (SAME 60/60), marker `0bf54983` in all
  60. Three wins are opponents removed by the referee (916100796, 916101800, 916108462; counted like any
  game). No tie.
- **The Bronze boss in the games:** three games against agent 1870318 (no pseudo; rating 27.63 at the fetch,
  above every player), all lost (916106598 0:20, 916113842 0:50, 916114160 0:11). That rating is the first
  measurement of the boss's score the project has (`docs/STATUS.md` had "above about 27.1"); v06's 27.09 is
  rank 1 among the players and 0.5 below the boss, `eligibleForPromotion` false.
- **Against v05's baseline:** +1.70 on the mean (27.09 against 25.39) with 2M = 5.22, so no early rollback;
  the verdict needs the second upload of the same artifact. The performance rating 26.79 ± 0.60 against
  25.02 ± 0.34 (+1.77 ± 0.69) is context until then.
- **Local prediction:** P2 put v06 about +1.1 rating points head-to-head against v05; the first placement
  shows +1.7 on the mean. One placement inside the arena's noise (M 2.61).
- **Placement speed:** 16 minutes.

## The v06 candidate, second upload and the P1 verdict (2026-11-03)

The user pasted the same artifact `1a9f3e81` again at 18:02 (agent 6842539), replacing upload 1, whose
placement was complete and saved. The watch snapshotted every minute from 18:03 (15 %), but read a stale
summary: `arena_snapshot.py` keeps a summary file that belongs to another agent and writes the new one
beside the raw responses, so the loop kept seeing 6842260 while the raw snapshots of 6842539 went to
`replays/arena/unknown/…` (moved into `upload-02/snapshots` afterwards). The first raw snapshot with the
placement complete is 18:16:46 (score last updated 18:16:00), 14 minutes after the paste.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v06/upload-1 | 6842260 | 27.09, rank 1/2290 | 60 | 71.7 ± 5.8 | 22 of 31 | 21 of 29 | 25.55 | 26.84 ± 0.62 |
| v06/upload-2 | 6842539 | 25.39, rank 77/2290 | 60 | 73.3 ± 5.7 | 23 of 32 | 21 of 28 | 22.25 | 24.48 ± 0.61 |
| v06, two uploads | | mean 26.24, SD 1.20 | 120 | | | | | 25.75 ± 0.46 |
| v05, three uploads | 6841317, 6841407, 6841579 | mean 25.39, SD 1.31 | 180 | | | | | 25.06 ± 0.35 |

From `python -I tools/arena_compare.py --candidate v06 --selected v05` (logistic scale 1.95, fitted on
all fifteen uploads; `arena-compare.json` beside the games).
- **Same code:** `cgAttribute` finds every game of upload 2 identical to `1a9f3e81` (SAME 60/60), marker
  `0bf54983` in all 60. One win is an opponent removed by the referee (916125229). No tie.
- **Against v05's baseline:** the mean is +0.85 (26.24 against 25.39) with −M = −2.59; the pooled rating is
  +0.69 ± 0.58 (25.75 ± 0.46 against 25.06 ± 0.35) with −2 SE = −1.16. Neither rollback condition holds:
  **v06 is not clearly worse and becomes the selected version** (P1). The gain is a third of M: the direction
  of the evidence, not a proof of superiority.
- **Noise:** M = 2.59 (9 df): v06's two placements differ by 1.70 (SD 1.20).
- **Same opponents' field?** Upload 2 met weaker opponents (median 22.25 against 25.55 in upload 1) and won
  one game more (44 of 60); its score is 1.70 lower. The win rates, 71.7 and 73.3 %, are the highest of the
  project's fifteen uploads.
- **Local prediction:** P2 put v06 about +1.1 rating points head-to-head against v05; the arena shows +0.85 on
  the mean and +0.7 on the rating. The arena agrees with the local direction and size.
- **Placement speed:** 14 minutes.
- **The gap to the boss** (27.63, measured in upload 1's games): 1.4 points from v06's mean, 0.5 from its
  best placement. The rollback artifact for the next candidate is now v06's `1a9f3e81`.

## Sixth candidate: v07 (kiting under knights), first upload (2026-11-03)

The user pasted `4c7b0d04` at 20:45 (agent 6843218; "I pasted it, watch"), replacing v06's upload 2, whose
placement was complete and saved. The discovery used a fresh summary file per attempt (the lesson of
v06's upload 2) and found the new row at 20:47 (18 %, 14 wins of 14); the watch found the placement
complete at 20:58, 13 minutes after the paste, with the score last updated at 20:57 (6 snapshots;
`placement-watch.log` in `replays/arena/v07/bronze/upload-01/`).

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v07/upload-1 | 6843218 | 26.42, rank 32/2290 | 60 | 68.3 ± 6.0 | 21 of 29 | 20 of 31 | 24.95 | 26.14 ± 0.56 |
| v06, two uploads | 6842260, 6842539 | mean 26.24, SD 1.20 | 120 | | | | | 25.71 ± 0.45 |

From `python -I tools/arena_compare.py --candidate v07 --selected v06` (logistic scale 1.89, fitted on
all sixteen uploads; `arena-compare.json` beside the games).
- **Same code:** `cgAttribute` finds every game identical to `4c7b0d04` (SAME 60/60, 9,301 turns, every
  compared turn validated), marker `b6b5f0f7` in all 60. Two wins are opponents removed by the referee
  (916208555, 916208563; counted like any game). No tie. No game against the boss this time.
- **Against v06's baseline:** +0.18 on the mean (26.42 against 26.24) with 2M = 5.18, so no early rollback;
  the verdict needs the second upload of the same artifact. The performance rating 26.14 ± 0.56 against
  25.71 ± 0.45 (+0.43 ± 0.72) is context until then.
- **Local prediction:** P2 put v07 about +1.5 rating points head-to-head against v06; the first placement
  shows +0.2 on the mean, inside the arena's noise (M 2.59). One placement says little either way.
- **Placement speed:** 13 minutes.
- **The gap to the boss** (27.63): 1.2 points from this placement.

## The v07 candidate, second upload and the P1 verdict (2026-11-03)

The user pasted the same artifact `4c7b0d04` again at 21:03 (agent 6843287) and said so at 21:30, when the
discovery snapshot found the placement already complete (score last updated 21:14; nobody watched it).
Upload 1's placement was complete and saved before the paste.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v07/upload-1 | 6843218 | 26.42, rank 32/2290 | 60 | 68.3 ± 6.0 | 21 of 29 | 20 of 31 | 24.95 | 26.18 ± 0.59 |
| v07/upload-2 | 6843287 | 24.64, rank 108/2290 | 60 | 70.0 ± 5.9 | 21 of 30 | 21 of 30 | 23.14 | 24.33 ± 0.61 |
| v07, two uploads | | mean 25.53, SD 1.26 | 120 | | | | | 25.34 ± 0.43 |
| v06, two uploads | 6842260, 6842539 | mean 26.24, SD 1.20 | 120 | | | | | 25.76 ± 0.46 |

From `python -I tools/arena_compare.py --candidate v07 --selected v06` (logistic scale 1.97, fitted on
all seventeen uploads; `arena-compare.json` beside the games).
- **Same code:** `cgAttribute` finds every game of upload 2 identical to `4c7b0d04` (SAME 60/60, 9,615
  turns, every compared turn validated), marker `b6b5f0f7` in all 60. Three wins are opponents removed by
  the referee (916214881, 916214882, 916217955). No tie, no boss game.
- **Against v06's baseline:** the mean is −0.71 (25.53 against 26.24) with −M = −2.58; the pooled rating is
  −0.41 ± 0.63 (25.34 ± 0.43 against 25.76 ± 0.46) with −2 SE = −1.26. Neither rollback condition holds:
  **by P1 v07 is not clearly worse and becomes the selected version.** The sign is negative on both
  measures, inside the noise: the arena shows no gain where the local proxy predicted +1.5 rating points
  (P2: S 0.68-0.69 against v06 and +3 pp against `field`). The policy's known weakness applies here in full:
  a candidate up to about M worse passes.
- **Proxy disagreement (PV2 note):** this is the first candidate whose local gain (the largest since v03)
  did not show on the arena at all. Possible reasons, none measured: the arena's winners kite better than
  our one-step rule and punish it; the arena field has archers and giants, against which the kiting queen
  leaves her towers; two placements of 60 games cannot see +1.5 at M 2.58 anyway. The local opponents
  (the mirror and `field`) are both knights-only ladders that stand still under knights.
- **Noise:** M = 2.58 (10 df); v07's two placements differ by 1.78.
- **Placement speed:** about 11 minutes (the score last updated 11 minutes after the creation time).
- **The gap to the boss** (27.63): 2.1 points from v07's mean, 1.4 from v06's. The rollback artifact for
  the next candidate is v07's `4c7b0d04` by the policy; v06's `1a9f3e81` stays kept.

## Seventh candidate: v08 (kiting bound to the towers), first upload (2026-11-03)

The user pasted `5c16d925` at 22:54 (agent 6843773; "I pasted it, watch"), replacing v07's upload 2, whose
placement was complete and saved. The discovery found the new row at 22:55 (16 %); the watch found the
placement complete at 23:08, 13 minutes after the paste (5 snapshots; `placement-watch.log` in
`replays/arena/v08/bronze/upload-01/`). The games were fetched during the placement (`fetch-loop.sh`, every
minute), all 60 before it completed, against the risk of a promotion moving the live list away (the user's
point: the score passed the boss's mid-placement).

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v08/upload-1 | 6843773 | 27.85, rank 1/2291 (local rank among the players) | 60 | 70.0 ± 5.9 | 21 of 28 | 21 of 32 | 26.75 | 27.64 ± 0.60 |
| v07, two uploads | 6843218, 6843287 | mean 25.53, SD 1.26 | 120 | | | | | 25.34 ± 0.43 |

From `python -I tools/arena_compare.py --candidate v08 --selected v07` (logistic scale 1.95, fitted on
all eighteen uploads; `arena-compare.json` beside the games).
- **Same code:** `cgAttribute` finds every game identical to `5c16d925` (SAME 60/60, 9,459 turns, every
  compared turn validated), marker `3f19aa6e` in all 60. No opponent removed, no tie.
- **The Bronze boss, seven games:** agent 1870318, rating 28.08 at the first of them and 27.90 at the last
  (it fell during our placement); v08 won 3 of the 7 (916267498 59:0, 916269344 36:21, 916269626 72:22) where
  v06 lost all 3 of its boss games. The placement ended at 27.85 against the boss's 27.90:
  `eligibleForPromotion` false by that margin.
- **Against v07's baseline:** +2.32 on the mean (27.85 against 25.53) with 2M = 5.16, so no early rollback;
  the verdict needs the second upload of the same artifact. The performance rating 27.64 ± 0.60 against
  25.34 ± 0.43 (+2.30 ± 0.74) is context until then. The opponents' median 26.75 is the highest of any
  upload: the field at the top of Bronze.
- **Local prediction:** P2 put v08 about +1.4 rating points head-to-head against v07 (with the caveat that
  the proxy had over-rewarded v07's kiting); the first placement shows +2.3 on the mean, one placement
  inside the arena's noise (M 2.58), in the direction the local measure predicted this time.
- **Placement speed:** 13 minutes.

## The v08 candidate, second upload and the P1 verdict (2026-11-03): v08 selected, promotion flagged

The user pasted the same artifact `5c16d925` again at 23:12 (agent 6843829; "I pasted it, watch"),
replacing upload 1, whose placement was complete and saved. The discovery found the row at 23:14 (31 %);
the games were fetched every minute during the placement (all 60 by 23:23); the watch found the placement
complete at 23:23, 11 minutes after the paste, with `eligibleForPromotion` **true**.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v08/upload-1 | 6843773 | 27.85, rank 1/2291 | 60 | 70.0 ± 5.9 | 21 of 28 | 21 of 32 | 26.75 | 27.73 ± 0.65 |
| v08/upload-2 | 6843829 | 28.13, rank 1/2291 | 60 | 80.0 ± 5.2 | 30 of 35 | 18 of 25 | 23.93 | 27.39 ± 0.76 |
| v08, two uploads | | mean 27.99, SD 0.20 | 120 | | | | | 27.59 ± 0.50 |
| v07, two uploads | 6843218, 6843287 | mean 25.53, SD 1.26 | 120 | | | | | 25.42 ± 0.46 |

From `python -I tools/arena_compare.py --candidate v08 --selected v07` (logistic scale 2.13, fitted on
all nineteen uploads; `arena-compare.json` beside the games).
- **Same code:** `cgAttribute` finds every game of upload 2 identical to `5c16d925` (SAME 60/60, 9,087
  turns, every compared turn validated), marker `3f19aa6e` in all 60. One win is an opponent removed by
  the referee (916274351). One game against the boss (916275323, rating 27.81), won 25:0.
- **Against v07's baseline:** the mean is +2.46 (27.99 against 25.53) with −M = −2.46; the pooled rating is
  +2.17 ± 0.68 (27.59 ± 0.50 against 25.42 ± 0.46) with −2 SE = −1.36. Neither rollback condition holds:
  **v08 is not clearly worse and becomes the selected version** (P1). This time the gain equals M on the
  mean and is three standard errors on the rating: the direction and the size of the local prediction
  (+1.4 against v07) are both confirmed, after v07's local gain had not shown.
- **Noise:** M = 2.46 (11 df); v08's two placements differ by 0.28, the tightest pair of the project.
- **The boss:** 3 of 7 in upload 1 and 1 of 1 in upload 2 against agent 1870318 (rating 27.81-28.08 over the
  evening); v08's mean 27.99 is at its level. 80 % wins in upload 2 is the highest of any upload.
- **Promotion:** `eligibleForPromotion` true at the first complete snapshot; the live row was still in
  Bronze at 23:24. By the policy a promotion creates a new agent in Silver whose placement is the next
  upload, recorded with its league; the Bronze scores above are complete placements and stay. In Silver
  the selected version's baseline is built anew by two uploads there before the next candidate is judged.
- **Placement speed:** 11 minutes.

## v08 promoted to Silver: upload 3, the first Silver placement (2026-11-04)

CG promoted v08 upload 2 after its completed Bronze placement: a new agent 6843976 in Silver, created
2026-11-03 23:46, with the same submission 41627919 as upload 2's battle list (no paste). Upload 2 keeps its
Bronze score (28.13); the promotion did not interrupt a placement, so no `promotedTo`. Nobody watched: on the
user's request ("we moved up to Silver, fetch the games") the discovery snapshot at 00:04 found the Silver
placement complete (score last updated 00:02, about 16 minutes after the agent was created).

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v08/upload-3 (Silver) | 6843976 | 20.70, rank 2/200 | 80 | 66.2 ± 5.3 | 27 of 40 | 26 of 40 | 18.73 | 20.88 ± 0.95 |

From `python -I tools/arena_compare.py` (Silver: logistic scale 3.81, fitted on this one upload only, so the
rating's SE is rough; `arena-compare.json` beside the games). The Bronze tables above are unchanged.
- **Same code:** `cgAttribute` finds every game identical to `5c16d925` (SAME 80/80, 15,934 turns, every
  compared turn validated: the simulator holds on Silver games too), marker `3f19aa6e` in all 80. One win is
  an opponent removed by the referee (916284417).
- **The Silver boss:** agent 1876720 (no pseudo), rating 21.87 at the fetch; 10 of the 80 games, 4 won
  (916287859, 916288639, 916290151, 916290814). v08 is 1.17 below it; local rank 2 leaves one player above.
- **The field:** 50 opponents, median 18.73 at the fetch; 40 of the 80 games went to turn 250 (v08's Bronze
  placements: 18 and 13 of 60), so half the Silver games are decided on the queens' HP.
- **Placement size:** 80 games in the battle list at completion, against 60 in every Bronze placement.
- **P1 in Silver:** v08 has one Silver placement; its baseline needs a second Silver upload of the same
  configuration before a candidate is judged here, and M has no Silver estimate yet. PV1/PV2 lapse with the
  league change (`docs/local-screen.md`): the local proxy is to be re-checked against Silver games.

## v08 in Silver, upload 4: the Silver baseline (2026-11-04)

The user pasted the same artifact `5c16d925` at 00:14 (agent 6844095, submission 41628436; "re-uploaded once
more"), replacing upload 3, whose placement was complete and saved. The discovery found the row at 00:16
(21 %); `watch.sh` took snapshots every 3 minutes, every minute from 85 %, and `fetch-loop.sh` fetched the
finished games every minute (all 80 by 00:32). The placement was complete at 00:31, 17 minutes after the
paste: 18.66 at 23 %, 19.69 (rank 4) at 55 %, 21.30 (rank 1) at 88 %, 20.74 (rank 3) at the end.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v08/upload-3 | 6843976 | 20.70, rank 2/200 | 80 | 66.2 ± 5.3 | 27 of 40 | 26 of 40 | 18.73 | 20.74 ± 0.89 |
| v08/upload-4 | 6844095 | 20.74, rank 3/200 | 80 | 62.5 ± 5.4 | 29 of 45 | 21 of 35 | 19.05 | 20.90 ± 0.85 |
| v08, two Silver uploads | | mean 20.72, SD 0.03 | 160 | | | | | 20.82 ± 0.62 |

From `python -I tools/arena_compare.py --candidate v08 --selected v08` (Silver: logistic scale 3.58, fitted
on these two uploads; `arena-compare.json` beside upload 4's games). The Bronze tables are unchanged.
- **Same code:** `cgAttribute` finds every game identical to `5c16d925` (SAME 80/80, 16,757 turns, every
  compared turn validated), marker `3f19aa6e` in all 80. Two wins are opponents removed by the referee
  (916295252, 916295352).
- **Equal scores:** 916297591 ended 28:28 on turn 250 and CG ranked player 0 (the opponent) first, the sixth
  such game (`docs/rules/inferred.md`); it counts as a loss.
- **The Silver boss:** 3 games against agent 1876720 (rating 21.87-21.97 during the fetches), 1 won
  (916299584); with upload 3, 5 of 13. v08's mean 20.72 is about 1.2 below it.
- **The baseline:** v08 now has the two Silver placements P1 needs; the next candidate is judged in Silver
  against the mean 20.72 and the pooled rating 20.82 ± 0.62.
- **Noise:** the two placements differ by 0.04, so the Silver M is 0.06 on 1 df. That is one pair, not a
  noise estimate: in Bronze the pooled M was 2.46 on 11 df and v08's own pair differed by 0.28. A rollback
  test against M = 0.06 would roll back almost any candidate that is not better. Leagues are not pooled
  (P1), so until Silver has more pairs, how to set M there is the user's decision.
- **Placement size:** 80 games again (Bronze 60); placement speed 17 minutes.

## Silver noise margin: Bronze's M (2026-11-04)

The user's answer to the open question above ("M from Bronze, 2.46"): until they decide otherwise, P1
verdicts in Silver use Bronze's pooled M, 2.46 (SD 1.23 on 11 df), instead of Silver's own 0.06 (1 df).
The registry records it as `noiseMargins.silver` (from bronze, M 2.46, decided 2026-11-04).
`tools/arena_compare.py` then uses Bronze's M for the Silver verdict and prints Silver's own M beside it as
context. It refuses (exit code 2) if Bronze's M moves more than 0.005 from 2.46, since the decision was taken
for that value. This account gets no more Bronze uploads, so in practice the value is fixed.
- **The next candidate in Silver** is judged against v08's mean 20.72 and pooled rating 20.82 ± 0.62:
  - rollback: the candidate's mean is below by more than 2.46 and its rating below by more than 2 SE of the
    difference;
  - early rollback: its first placement is below 15.79 (20.72 − 2M, 2M = 4.93).
  As in Bronze, a candidate up to about 2.5 points worse passes.
- **An assumption:** that Bronze's spread carries over to Silver. Silver placements have 80 games (Bronze 60)
  and a different field. v08's Silver pair differed by 0.04 and its Bronze pair by 0.28, both well inside
  2.46. Silver's own M is re-estimated with every Silver pair and printed; switching to it is the user's
  decision.
- **The report:** `python -I tools/arena_compare.py --candidate v08 --selected v08` now prints for Silver
  "M = 2 SD = 0.06; verdicts use M = 2.46 from bronze" and "not clearly worse" against −M = −2.46. The Bronze
  report is unchanged.

## v08 in Silver, upload 5: the first run of `tools/arena.py` (2026-11-04)

The user started `python -B -I tools/arena.py follow v08` in the main checkout at 22:50. When the command
said so, they pasted the kept copy `artifacts/5c16d925/Player.java`; `build/submit/Player.java` there held
v03's `d6266d41` at the time. The command then:
- saved upload 4: a snapshot and its 90 games, 10 of them played after its placement;
- waited, then registered agent 6847999 (created 22:59:16, submission 41637774) as v08 upload 5;
- followed the placement while fetching the games every minute;
- recorded the placement and `cgAttribute`.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v08/upload-3 | 6843976 | 20.70, rank 2/200 | 80 | 66.2 ± 5.3 | 27 of 40 | 26 of 40 | 18.73 | 20.46 ± 0.78 |
| v08/upload-4 | 6844095 | 20.74, rank 3/200 | 90 | 58.9 ± 5.2 | 31 of 54 | 22 of 36 | 19.19 | 20.47 ± 0.68 |
| v08/upload-5 | 6847999 | 20.21, rank 6/201 | 80 | 60.0 ± 5.5 | 28 of 43 | 20 of 37 | 18.97 | 20.27 ± 0.73 |
| v08, three Silver uploads | | mean 20.55, SD 0.30 | 250 | | | | | 20.40 ± 0.42 |

The figures are from `arena_compare.py` as `tools/arena.py` ran it, without a verdict (Silver: logistic
scale 3.08, fitted on the three uploads; upload 5's `checks/arena-compare.json`). Upload 4's row now
counts 90 games: the 10 played after its placement (3 won) were saved before the paste, as P1's step 2
asks, and its rating moved from 20.90 ± 0.85 to 20.47 ± 0.68. The Bronze tables are unchanged.
- **Same code:** `cgAttribute` finds every game identical to `5c16d925` (SAME 80/80, 15,296 turns), marker
  `3f19aa6e` in all 80; the referee removed no opponent.
- **Equal scores:** in 916719390 both queens die on turn 146 (0:0). CG's game result ranks player 0, us,
  first, which the manifest counts as a win; the battle list gives both players position 0
  (`docs/rules/inferred.md`, now seven games).
- **The Silver boss:** 3 games, 1 won (916722076); with uploads 3 and 4, 6 of 16. Its rating was
  21.87-21.99 at the fetches; v08's mean 20.55 is about 1.4 below it.
- **The baseline:** three Silver placements, mean 20.55 (20.72 on two), pooled rating 20.40 ± 0.42. The
  next candidate in Silver rolls back early below 15.62 (20.55 − 2 × 2.46).
- **Noise:** Silver's own M is 0.59 on 2 df (SD 0.30; upload 5 is 0.5 below the first two). By the user's
  decision the verdicts keep Bronze's 2.46 (Silver noise margin, above).
- **The tool's first run:**
  - CG created the agent at 22:59:16 but listed it on the leaderboard only at 23:06:49, already at 43 %,
    while its API timed out (`TimeoutError` lines with retries). The command kept polling every 20 s and
    went on. The old agent's battle list was already empty at 23:05, which shows the paste had reached CG.
  - The first fetch after the registration took five minutes (37 games, slow responses), so the next
    snapshot came at 23:11:53 rather than about 23:10.
  - Once two fetches ran six seconds apart: the next fetch time counts from the start of the previous
    one.
  - The percentage stayed at 86 % from 23:17:53 to 23:23:53 with all 80 games finished. The completion
    snapshot at 23:24:50 gave 20.21 (20.02 at 86 %).
  - The prompt "paste the code" also shows after a paste that CG has not listed yet, and it does not name
    the file to paste. These are left for later (`docs/PLAN.md`).

## Eighth candidate: v10 (the second knight barracks at the centre), first upload in Silver (2026-11-07)

v10 is v09 (the late hold, never uploaded) with BARRACKS_FORWARD=50. Its final evaluation against v08 gave S 0.5764
(`docs/data/exp-2026-11-06-waves/`), below P2's 0.60 upload recommendation, and the user chose to upload it as an
exception ("Да, готовь"). The user ran `python -B -I tools/arena.py follow v10 --selected v08` in the main checkout at
00:34 and pasted `21665009`, which is `build/submit/Player.java` there, rebuilt from master bac2788. The command:
- saved v08 upload 5 (80 games, none played after its placement);
- saw the new agent 6857063 at 00:37:47 (created 00:37:28, submission 41655689);
- registered it as v10 upload 1 at 00:37:52, once its first game showed build `8c3b0d9a`;
- followed the placement to its end at 00:56, 19 minutes after the paste, fetching the games;
- ran `cgAttribute` and the P1 comparison.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v10/upload-1 | 6857063 | 19.38, rank 6/201 | 80 | 67.5 ± 5.2 | 26 of 35 | 28 of 45 | 17.21 | 19.30 ± 0.81 |
| v08, three Silver uploads | | mean 20.55, SD 0.30 | 250 | | | | 18.73-19.19 | 20.46 ± 0.44 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it: Silver's logistic scale 3.22, fitted on the four
uploads; upload 1's `checks/arena-compare.json`.
- **Same code:** `cgAttribute` finds every game identical to `21665009` (SAME 80/80, 14,998 turns), marker `8c3b0d9a`
  in all 80.
- **The referee removed one opponent:** in 917798617 (nicolegrimpeur) the opponent's score is −1, a win for us. CG and
  these numbers count it as an ordinary win.
- **Equal scores:** 917804072 against Reynadan ends at turn 250 at 7:7.
  - CG's game result ranks player 0, us, first. The four saved battle lists that hold the finished game give both
    players position 0.
  - It is the eighth such game (`docs/rules/inferred.md`).
- **Weaker opponents:**
  - The opponents' median is 17.21, against 18.73-19.19 in v08's three uploads.
  - There was no game against the Silver boss; v08 met it 3-10 times.
  - Only 6 games came against players rated 20.5 or more (1 won); v08 had 13-24 (3-8 won).
  - So more wins came at a lower score: the placement drew from another part of the field.
  - The scale did not drift: the 28 opponents both versions met moved by a median of −0.08 between the fetches of
    2026-11-04 and 2026-11-07.
- **Against v08's baseline:**
  - −1.17 on the mean (19.38 against 20.55) with 2M = 4.93, so no early rollback (below 15.62).
  - The verdict needs the second upload of the same artifact.
  - The performance rating, 19.30 ± 0.81 against 20.46 ± 0.44 (−1.16 ± 0.92), is context until then.
- **Local prediction:** P2's final evaluation put v10 about +1.0 rating point head-to-head over v08, and +8.4 pp
  against R0. The first placement is −1.2: one placement, inside the arena's noise (M 2.46).
- **Placement speed:** 19 minutes.

## The v10 candidate, second upload and the P1 verdict (2026-11-07): v10 selected

The user pasted the same `21665009` again ("Запустил вторую"), with `python -B -I tools/arena.py follow v10 --selected
v08` running in the main checkout. The command:
- saw the new agent 6857144 at 01:05:22 (created 01:04:47, submission 41655831; 12 % of the placement played) and saved
  what was left of upload 1 (80 games, none after its placement);
- registered it as v10 upload 2 at 01:05:29, once its first game showed build `8c3b0d9a`;
- followed the placement to its end at 01:22:37, 18 minutes after the paste;
- fetched the games, ran `cgAttribute` and gave P1's verdict.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v10/upload-1 | 6857063 | 19.38, rank 6/201 | 80 | 67.5 ± 5.2 | 26 of 35 | 28 of 45 | 17.21 | 19.59 ± 0.92 |
| v10/upload-2 | 6857144 | 21.33, rank 2/201 | 80 | 67.5 ± 5.2 | 25 of 39 | 29 of 41 | 18.97 | 21.45 ± 0.91 |
| v10, both | | mean 20.35, SD 1.38 | 160 | | | | | 20.56 ± 0.65 |
| v08, three Silver uploads | | mean 20.55, SD 0.30 | 250 | | | | 18.73-19.19 | 20.64 ± 0.50 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 2's `checks/arena-compare.json`). Silver's
logistic scale is 3.68, fitted on the five uploads (3.22 on four), so the performance ratings of upload 1 and v08 differ
from the previous section's.
- **Same code:** `cgAttribute` finds every game identical to `21665009` (SAME 80/80, 13,445 turns), marker `8c3b0d9a`
  in all 80.
- **The referee removed one opponent:** in 917807402 (RAAAT) the opponent's score is −1, a win for us, counted as an
  ordinary win.
- **Equal scores:** 917810075 against godlikegod ends at turn 250 at 7:7.
  - CG's game result ranks player 0, us, first. All 15 saved battle lists that hold the finished game give both
    players position 0.
  - It is the ninth such game (`docs/rules/inferred.md`).
- **The boss:** 4 games against the Silver boss (agent 1876720), all won; its score at the fetches fell from 21.84 to
  21.54. v08 won 6 of its 16. The opponents' median, 18.97, is v08's (18.73-19.19); upload 1's was 17.21.
- **P1 verdict against v08:**
  - M is 2.46, borrowed from Bronze. Silver's own M is now 1.66 on 3 df (pooled SD 0.83, v08's three placements and
    v10's two), printed as context.
  - Mean: 20.35 against 20.55, −0.20 against −M = −2.46.
  - Performance: 20.56 ± 0.65 against 20.64 ± 0.50, −0.08 against −2 SE = −1.63.
  - Neither rollback condition holds, so v10 is not clearly worse and becomes the **selected version** (2026-11-07).
- **The next candidate in Silver** is judged against v10's mean 20.35 and rating 20.56 ± 0.65:
  - rollback: the candidate's mean is below by more than 2.46 and its rating below by more than 2 SE of the difference;
  - early rollback: its first placement is below 15.43 (2M = 4.93).
  The rollback artifact is `21665009` (`docs/BOTS.md`, Artifacts).
- **Local prediction:** P2's final evaluation put v10 about +1.0 rating point head-to-head over v08 (S 0.5764). The
  arena gives −0.20 on the mean and −0.08 on the rating, inside its noise: it neither confirms nor refutes the step.
- **Spread:** the two placements of the same code differ by 1.95. Upload 1 met weaker opponents and no boss.
- **Where v10 differs from v08** (`docs/data/study-2026-11-07-tower-fire/`):
  - against opponents at 21 and up and the boss, v10 won 10 of 15 where the logistic model expects 43 %; v08 won
    12 of 41 (expected 44 %);
  - against opponents below 19, v10 won 72 % (expected 75 %) and v08 77 % (expected 72 %).
  The rating is the same because most games come against the weaker part of the field.
- **Promotion:** `eligibleForPromotion` false after both placements. Upload 2 ranks 2 of 201, below the boss.
- **Placement speed:** 18 minutes.

## Ninth candidate: v11 (no ladder walks into the enemy base), first upload in Silver (2026-11-07)

v11 is v10 with SAFE_LADDER=1, a P2 targeted fix (`docs/data/exp-2026-11-07-safe-ladder/`). Its local effect is far
below the 0.60 upload recommendation (S 0.5030 against v10), and only the arena can show it; the user chose to upload it
as an exception ("Да, готовь"). The user ran `python -B -I tools/arena.py follow v11 --selected v10` in the main checkout
and pasted `cf71d566`, which is `build/submit/Player.java` there, rebuilt from master 1dd24ba. The command:
- saved v10 upload 2;
- saw the new agent 6857351 at 02:42:56 (created 02:42:05, submission 41656151; 12 % of the placement played);
- registered it as v11 upload 1 at 02:43:02, once its first game showed build `cf3b2e46`;
- followed the placement to its end at 02:59:08, 17 minutes after the paste;
- fetched the games, ran `cgAttribute` and the P1 comparison.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v11/upload-1 | 6857351 | 20.80, rank 2/200 | 80 | 65.0 ± 5.3 | 26 of 40 | 26 of 40 | 19.53 | 21.58 ± 1.04 |
| v10, two Silver uploads | | mean 20.35, SD 1.38 | 160 | | | | 17.21-18.97 | 20.94 ± 0.74 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 1's `checks/arena-compare.json`). Silver's
logistic scale is 4.25, fitted on the six uploads (3.68 on five), so the performance ratings differ from the previous
sections'.
- **Same code:** `cgAttribute` finds every game identical to `cf71d566` (SAME 80/80, 15,831 turns), marker `cf3b2e46`
  in all 80.
- **The referee removed one opponent:** in 917832868 (knacky) the opponent's score is −1, a win for us, counted as an
  ordinary win.
- **Equal scores:** two games end at turn 250 with equal scores.
  - 917833240 against MartinQc, 77:77; we were player 1, so CG's game result makes it a loss.
  - 917834882 against the Silver boss, 23:23; we were player 0, so it is a win.
  - All their saved battle lists (20 and 9) give both players position 0. They are the tenth and eleventh such games
    (`docs/rules/inferred.md`).
- **Opponents:** median 19.53, against v10's 17.21 and 18.97. Ten games came against the Silver boss, 5 won; its score
  was 21.38-21.74 at the fetches.
- **Enemy tower fire** (the study of 2026-11-07: `towers.txt` and `classes-v11.txt` in `docs/data/study-2026-11-07-tower-fire/`):
  - 41 HP in 3 of the 80 games, 0.5 ± 0.5 a game, against v10's 5.1 ± 1.2;
  - no walk to a site on the enemy half;
  - none of the 15 deaths took 10+ HP from towers (v10: 12 of 43);
  - 13 games lost on HP at turn 250 (v10: 9 of 160).
- **Against v10's baseline:** +0.45 on the mean (20.80 against 20.35) with 2M = 4.93, so no early rollback (below
  15.43). The second upload of the same artifact decides. The performance rating, 21.58 ± 1.04 against 20.94 ± 0.74,
  is context until then.
- **Placement speed:** 17 minutes.

## The v11 candidate, second upload and the P1 verdict (2026-11-07): v11 selected, promoted to Gold

The user pasted the kept copy `artifacts/cf71d566/Player.java` again ("закончилась вторая. Прошли серебро"), with
`python -B -I tools/arena.py follow v11 --selected v10` running in the main checkout. The command:
- saved v11 upload 1 (80 games, none after its placement) and named the file to paste at 03:03:07;
- saw the new agent 6857388 at 03:04:14 (created 03:03:39, submission 41656217; 12 % played);
- registered it as v11 upload 2 at 03:04:19, once its first game showed build `cf3b2e46`;
- followed the placement to its end at 03:20:26, 17 minutes after the paste;
- fetched the games, ran `cgAttribute` and gave P1's verdict.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v11/upload-1 | 6857351 | 20.80, rank 2/200 | 80 | 65.0 ± 5.3 | 26 of 40 | 26 of 40 | 19.53 | 21.67 ± 1.07 |
| v11/upload-2 | 6857388 | 21.74, rank 1/200 | 80 | 70.0 ± 5.1 | 33 of 46 | 23 of 34 | 18.64 | 22.38 ± 1.10 |
| v11, both | | mean 21.27, SD 0.66 | 160 | | | | | 22.02 ± 0.77 |
| v10, two Silver uploads | | mean 20.35, SD 1.38 | 160 | | | | 17.21-18.97 | 21.04 ± 0.77 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 2's `checks/arena-compare.json`). Silver's
logistic scale is 4.41, fitted on the seven uploads.
- **Same code:** `cgAttribute` finds every game identical to `cf71d566` (SAME 80/80, 14,820 turns), marker `cf3b2e46`
  in all 80.
- **The referee removed one opponent:** in 917836644 (Swedgy) the opponent's score is −1, an ordinary win.
- **No equal-score game.** Two games came against the Silver boss, 1 won.
- **P1 verdict against v10:**
  - M is 2.46, borrowed from Bronze. Silver's own M is 1.59 on 4 df (pooled SD 0.79), printed as context.
  - Mean: 21.27 against 20.35, +0.92 against −M = −2.46.
  - Performance: 22.02 ± 0.77 against 21.04 ± 0.77, +0.98 against −2 SE = −2.17.
  - Neither rollback condition holds: **v11 is the selected version** (2026-11-07). Its artifact `cf71d566` is the
    rollback artifact.
- **The arena's view of the fix** (the study's `towers.txt` over v11's 160 games):
  - the queen lost 0.6 ± 0.3 HP a game to enemy towers, against v10's 5.1 ± 1.2;
  - 32 deaths, none with 10+ HP from towers (v10: 43, 12 of them);
  - 20 games lost on HP at turn 250 (v10: 9).
  P2 measured the fix as a targeted fix with S 0.5030 against v10. On the arena v11's mean is +0.92 over v10's and its
  rating +0.98, both inside the arena's noise, so the size of its gain is not established.
- **Promotion:**
  - Upload 2 ranked 1 of 200, above the Silver boss, with `eligibleForPromotion` true; the user reports the promotion to
    Gold.
  - The leaderboard still listed the agent in Silver at 03:21. CG's promotion creates a new agent in Gold (the same
    submission), whose placement is v11's first Gold upload. `python -B -I tools/arena.py follow v11` registers it once
    it plays there.
  - Upload 2's Silver placement was complete, so it keeps its score; no `promotedTo` is needed for the verdict.
- **Gold:**
  - Scores compare within a league, so v11's Gold baseline needs two placements there: the promoted agent's and one more
    upload of `cf71d566`.
  - Gold has no noise margin yet. Whether it borrows Bronze's 2.46, as Silver does, is the user's decision.
  - P2's proxy validation (PV3, PV4) lapses with the league change. Local candidates are developed only, not promoted,
    until it is renewed for Gold.
- **Placement speed:** 17 minutes.

## v11 in Gold: upload 3, the first Gold placement (2026-11-07)

CG promoted v11 upload 2 to Gold. The promotion made agent 6857463 at 03:48:10, with the same submission 41656217 and
no paste, and it played its Gold placement unwatched. The user ran `python -B -I tools/arena.py follow v11` from the
main checkout at 11:27 ("сохранил"), which:
- saved what was left of v11 upload 2 in Silver (its live battle list was empty, the 80 games were already kept);
- registered the Gold agent as v11 upload 3 at 11:27:44 ("CG's promotion of v11 upload 2"), once its first game showed
  build `cf3b2e46`;
- took the first snapshot at 100 %. The leaderboard last updated the score at 04:08:53, after the 90 placement games and
  with no game since, so the recorded score is the placement's. The entry has `watched` false;
- fetched the 90 games and ran `cgAttribute`.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v11/upload-3 (Gold) | 6857463 | 18.13, rank 119/351 | 90 | 62.2 ± 5.1 | 30 of 48 | 26 of 42 | 16.78 | 18.28 ± 0.86 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 3's `checks/arena-compare.json`). Gold's
logistic scale is 3.83, fitted on this one upload; Gold scores do not compare with Silver's.
- **Same code:** SAME 90/90 (18,587 turns), marker `cf3b2e46` in all 90.
- **Equal scores:** 917850788 against Snef ends at turn 250 at 95:95.
  - We were player 0, and CG's game result ranks us first.
  - All three saved battle lists give both players position 0.
  - It is the twelfth such game (`docs/rules/inferred.md`).
- **No game against the Gold boss.** The opponents ranged from 11.88 to 24.99.
- **How the games are lost** (the study's `towers.txt`, Gold section):
  - 34 of the 90 games are losses: 20 on HP at turn 250 and 14 by the queen's death;
  - enemy towers cost the queen 0.2 HP a game, none in the deaths.
  - In Silver, v11 lost 20 of 160 on HP at the limit; in Gold the HP race is the larger loss mode.
- **P1 in Gold:**
  - This is the first of the two Gold placements v11's baseline needs; the second is a new upload of `cf71d566`.
  - Gold has no noise margin: with one placement, Gold's own M has no degrees of freedom. Borrowing Bronze's 2.46, as
    Silver does, is the user's decision.

## v11 in Gold, upload 4: the Gold baseline (2026-11-07)

The user pasted the kept copy `artifacts/cf71d566/Player.java` again ("загрузил ещё одну серию"), with
`python -B -I tools/arena.py follow v11` running in the main checkout. The command:
- saved v11 upload 3;
- named the file to paste at 11:56:03, and found the old agent's battle list empty at 11:58:16, which shows the paste
  had arrived;
- saw the new agent 6858567 at 11:58:38 (created 11:58:02, submission 41658370) and registered it as v11 upload 4 at
  11:58:43, once its first game showed build `cf3b2e46`;
- followed the placement from 1 % to its end at 12:18:43, and ran `cgAttribute`.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v11/upload-3 (Gold) | 6857463 | 18.13, rank 119/351 | 90 | 62.2 ± 5.1 | 30 of 48 | 26 of 42 | 16.78 | 17.94 ± 0.70 |
| v11/upload-4 (Gold) | 6858567 | 16.03, rank 256/351 | 90 | 61.1 ± 5.1 | 29 of 46 | 26 of 44 | 15.03 | 15.81 ± 0.71 |
| v11 in Gold, both | | mean 17.08, SD 1.49 | 180 | | | | | 16.92 ± 0.50 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 4's `checks/arena-compare.json`). Gold's
logistic scale is 3.10, fitted on the two Gold uploads.
- **Same code:** SAME 90/90 (17,378 turns), marker `cf3b2e46` in all 90.
- **The referee removed the opponent in five games**, all wins for us: 917982549 and 917984118 (BeeGee), 917982652
  (Zenoscave), 917985878 and 917986565 (jfaixo). CG and these numbers count them as ordinary wins.
- **Equal scores:** two games end at turn 250 with equal scores.
  - 917985146 against rush123321, 35:35. We were player 1, so it counts as a loss.
  - 917987888 against TheMonsterGBA, 68:68. We were player 0, so it counts as a win.
  - Their saved battle lists (19 and 10) give both players position 0. They are the thirteenth and fourteenth such
    games (`docs/rules/inferred.md`).
- **The spread:** the two placements of the same code differ by 2.10 points and their performance ratings by 2.13
  (about 2.1 SE of the difference). It is the same over-dispersion as v01's three Bronze uploads.
- **v11's Gold baseline:** mean 17.08, performance 16.92 ± 0.50 over 180 games.
- **Gold's noise margin:** Gold's own M is 2.97 on 1 df, from this pair; `arena_compare.py` uses it, as Gold has no
  borrowed margin. Silver borrowed Bronze's 2.46 by the user's decision. Which M Gold uses is the user's decision.
- **The study of these 180 games:** `docs/data/study-2026-11-07-gold/`. 44 of the 69 losses are HP races at turn 250,
  decided mostly at the first wave.
- **Placement speed:** 21 minutes from the paste.

## Gold noise margin: Bronze's M (2026-11-07)

The user's decision ("Bronze 2.46"): P1 verdicts in Gold use Bronze's pooled M, 2.46 (SD 1.23 on 11 df), as Silver's do,
until they decide otherwise.
- Gold's own M is 2.97 on 1 df, from v11's two Gold placements (18.13, 16.03). It is printed beside the verdict as
  context.
- The registry records it as `noiseMargins.gold` (from bronze, M 2.46, decided 2026-11-07). `tools/arena_compare.py`
  then prints "verdicts use M = 2.46 from bronze" for Gold. Like Silver's, the rule refuses (exit code 2) if Bronze's M
  moves more than 0.005 from 2.46.
- **The next candidate in Gold** is judged against v11's Gold mean 17.08 and rating 16.92 ± 0.50 (scale 3.10):
  - rollback: the candidate's mean is below by more than 2.46 and its rating below by more than 2 SE of the difference;
  - early rollback: its first placement is below 12.15 (17.08 − 2M, 2M = 4.93).

## Tenth candidate: v12 (meeting the first wave back), two Gold uploads and the P1 verdict (2026-11-07): v12 selected

The user pasted the kept copy `artifacts/3208b011/Player.java` twice ("Сделал 2 загрузки"), each time with
`python -B -I tools/arena.py follow v12 --selected v11` running in the main checkout.
- **Upload 1.**
  - The command saved v11 upload 4 at 19:03:05. Its battle list was already empty: the paste had arrived.
  - It saw the new agent 6860036 at 19:03:33 (created 19:02:47, submission 41661436, 10 % played) and registered it at
    19:03:38, once game 918143669 showed build `58d513ae`.
  - The placement completed at 19:25:46.
- **Upload 2.**
  - The command saved upload 1 at 19:37:46 and named the file to paste at 19:37:51.
  - It saw agent 6860166 at 19:38:35 (created 19:37:59, submission 41661731, 6 %) and registered it at 19:38:41.
  - The placement completed at 20:02:41.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v12/upload-1 (Gold) | 6860036 | 19.64, rank 88/348 | 90 | 54.4 ± 5.2 | 29 of 46 | 20 of 44 | 19.72 | 19.93 ± 0.66 |
| v12/upload-2 (Gold) | 6860166 | 21.07, rank 34/348 | 90 | 66.7 ± 5.0 | 25 of 35 | 35 of 55 | 19.51 | 20.90 ± 0.72 |
| v12 in Gold, both | | mean 20.36, SD 1.01 | 180 | | | | | 20.38 ± 0.48 |
| v11 in Gold, uploads 3 and 4 | | mean 17.08, SD 1.48 | 180 | | | | 15.03-16.78 | 16.89 ± 0.49 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 2's `checks/arena-compare.json`). Gold's
logistic scale is 3.04, refitted on the four Gold uploads; v11's rating moves from 16.92 to 16.89 with it.
- **Same code:** `cgAttribute` finds every game identical to `3208b011`: SAME 90/90 in each upload, 18,948 and 19,304
  turns. The marker `58d513ae` is in all 180.
- **The referee removed the opponent** in two games of upload 1, 918143680 and 918144045, ordinary wins.
- **Equal scores:** one game in each upload, both at turn 250 with us as player 0, so both rank as wins:
  - 918143672 against Snef, 75:75;
  - 918166983 against Dje54, 51:51.
  - Their saved battle lists (33 and 12) give both players position 0. They are the fifteenth and sixteenth such games
    (`docs/rules/inferred.md`).
- **P1 verdict against v11.** M is 2.46, borrowed from Bronze. Gold's own M is now 2.54 on 2 df (pooled SD 1.27),
  printed as context.
  - Mean: 20.36 against 17.08, +3.28 against −M = −2.46.
  - Performance: 20.38 ± 0.48 against 16.89 ± 0.49, +3.48 ± 0.69 against −2 SE = −1.38.
  - Neither rollback condition holds: **v12 is the selected version** (2026-11-07). Its artifact `3208b011` is the
    rollback artifact for the next candidate.
  - The difference is larger than M and about 5 SE of the rating difference. On the arena v12 is better than v11, not
    just "not clearly worse".
- **The arena's view of the rule.** WaveTrace over v12's 180 games against v11's, the games with a first contact
  (`gold_reference.py`, `wave_mechanisms.py`; traces in `replays/study/gold-v12-2026-11-07/waves/`, gitignored,
  `summary.csv` sha256 3842893b…):

  | | v11 (171 games) | v12 (176 games) |
  | --- | --- | --- |
  | distance from the back edge at the contact (median) | 411 | 287 |
  | contacts beyond 406 | 88 | 37 |
  | first-wave loss to knights (mean) | 11.4 HP | 6.9 HP |
  | merged waves | 69 | 45 |

  In the HP races the distance no longer separates lost from won (322 against 324; v11 444 against 380). Merged waves
  mark 12 of 42 lost races (v11 19 of 44). The first wave still costs more in lost races, 10.2 HP against 3.4, in the
  back half too.
- **Local against arena:** P2's final evaluation gave S 0.5716 against v11, below the 0.60 recommendation, and the
  arena moved +3.3 points. The local panel undervalued this change, like v08's.
- **Placement speed:** 22 and 24 minutes from the agent's creation.

## Eleventh candidate: v13 (no ladder walk into a visible wave), upload 1 (2026-11-09)

v13 = v12 with `LADDER_CLEAR=500` (`docs/data/exp-2026-11-09-meet-waves/`: P2 screen S 0.5960 on block 6, final
evaluation S 0.5958 on evaluation block 2, below the 0.60 recommendation by 0.004; uploaded as an exception by the user's
decision). The user pasted the kept copy `artifacts/85897d90/Player.java` after one IDE game against the boss.
- **The follow stopped once.** `python -B -I tools/arena.py follow v13 --selected v12` without `--artifact` saved v12
  upload 2 (21:03:38) and, for a new label, expected the main checkout's `build/submit/Player.java`, which still held
  v12's `3208b011` (v13 was built in a worktree). It saw agent 6868408 at 21:06:35 and stopped at 21:06:41 because the
  agent played build `a19a87ca`, not `58d513ae`. The paste was right; the default was wrong. The rerun with
  `--artifact artifacts/85897d90/Player.java` (21:09:40) found the agent, checked game 919171235 (build `a19a87ca`),
  registered it at 21:09:45 and followed the placement to its end at 21:29:49. Lesson in `.ai/project.md`'s arena row
  and the tool's own message: a label's first upload from a worktree needs `--artifact`.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v13/upload-1 (Gold) | 6868408 | 21.95, rank 18/348 | 90 | 57.8 ± 5.2 | 27 of 41 | 25 of 49 | 21.81 | 22.20 ± 0.67 |
| v12 in Gold, uploads 1 and 2 | | mean 20.36, SD 1.01 | 180 | | | | 19.51-19.72 | 20.38 ± 0.48 at scale 3.04 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 1's `checks/arena-compare.json`); Gold's
logistic scale is refitted at 2.99 on the five Gold uploads.
- **Same code:** `cgAttribute` finds every game identical to `85897d90`: SAME 90/90, 19,341 turns. The marker `a19a87ca`
  is in all 90.
- **The referee removed the opponent** in 919171244 (Aa123456, a timeout on turn 2), an ordinary win.
- **Equal scores:** 919175620 against the opponent at 70:70 on turn 250 with us as player 0, ranked a win: the
  seventeenth such game (`docs/rules/inferred.md`).
- **The field was strong:** the opponents' median 21.81 against 19.5-19.7 in v12's placements; 11 games against
  players rated 23 or more (5 of 11), 53 against 20-23 (0.53), 25 against players below 20 (0.72).
- **P1 against v12 after upload 1:** 21.95 against the mean 20.36 (+1.59; M 2.46): no early rollback (that would need a
  score below 20.36 − 4.93), the second upload decides.

### Upload 2 and the P1 verdict (2026-11-09): v13 selected

`tools/arena.py follow v13 --selected v12` (started 21:31:08; the kept copy is the default for a known label) saved upload
1, named the file, saw agent 6868474 at 21:35:15 (10 % played), checked game 919179259 (build `a19a87ca`) and registered
it at 21:35:20; the placement completed at 21:54:29.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v13/upload-1 (Gold) | 6868408 | 21.95, rank 18/348 | 90 | 57.8 ± 5.2 | 27 of 41 | 25 of 49 | 21.81 | 22.14 ± 0.61 |
| v13/upload-2 (Gold) | 6868474 | 21.65, rank 22/348 | 90 | 61.1 ± 5.1 | 25 of 39 | 30 of 51 | 20.44 | 21.36 ± 0.61 |
| v13 in Gold, both | | mean 21.80, SD 0.21 | 180 | | | | | 21.75 ± 0.43 |
| v12 in Gold, uploads 1 and 2 | | mean 20.36, SD 1.01 | 180 | | | | 19.51-19.72 | 20.27 ± 0.45 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 2's `checks/arena-compare.json`); Gold's
logistic scale is refitted at 2.71 on the six Gold uploads, which moves v12's rating from 20.38 to 20.27 and upload 1's
from 22.20 to 22.14.
- **Same code:** `cgAttribute` finds every game identical to `85897d90`: SAME 90/90 in upload 2 (18,930 turns), as in
  upload 1 (19,341). The marker `a19a87ca` is in all 180.
- **No referee removal and no equal score** in upload 2; 58 of 90 games reached turn 250.
- **The field:** upload 2's opponents' median 20.44 (upload 1: 21.81); 58 games against players rated 20-23 (30 points),
  24 against 17-20 (17), 8 below 17 (8).
- **P1 verdict against v12.** M is 2.46, borrowed from Bronze. Gold's own M is now 2.09 on 3 df (pooled SD from the
  pairs (19.64, 21.07), (18.13, 16.03) and (21.95, 21.65)), printed as context.
  - Mean: 21.80 against 20.36, +1.44 against −M = −2.46.
  - Performance: 21.75 ± 0.43 against 20.27 ± 0.45, +1.48 against −2 SE = −1.23.
  - Neither rollback condition holds: **v13 is the selected version** (2026-11-09). Its artifact `85897d90` is the
    rollback artifact for the next candidate.
  - The difference is inside M: "not clearly worse", not a proven gain; the two placements of v13 are 0.30 apart, the
    tightest pair so far.
- **Local against arena:** P2's final evaluation gave S 0.5958 against v12 and the arena moved +1.44 points (v12's
  0.5716 had moved +3.28). The local S of a change the arena rewards is not a predictor of its size.

## v12 in Gold, upload 3: a paste by mistake (2026-11-10)

Not a candidate's upload under P1. The user started `tools/arena.py follow v14 --selected v13` in the main checkout at
02:09:17 without `--artifact`, as the session had told them. For a label never uploaded the tool then took
`build/submit/Player.java`; in the main checkout that file was still v12's artifact `3208b011` (v14 was built in a
worktree and its copy waited in `artifacts/e4c8eeec/`). The tool warned that the file was older than the newest kept
copy, saved v13 upload 2 (90 games, 55 wins) and named v12's file for the paste. The paste came at 02:23:11; the new
agent 6868868 printed build `58d513ae` in game 919248394, "the artifact's", and was registered as v14 upload 1.
`tools/arena.py` has looked for a new label's file by its play since that day (Tools, step 1), and the upload has its
own label: **v12 upload 3** (`docs/data/arena-layout-2026-11-10/`; the registry keeps `formerLabel`).

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v12/upload-1 (Gold) | 6860036 | 19.64, rank 88/348 | 90 | 54.4 ± 5.2 | 29 of 46 | 20 of 44 | 19.72 | 19.87 ± 0.57 |
| v12/upload-2 (Gold) | 6860166 | 21.07, rank 34/348 | 90 | 66.7 ± 5.0 | 25 of 35 | 35 of 55 | 19.51 | 20.68 ± 0.64 |
| v12/upload-3 (Gold) | 6868868 | 20.88, rank 38/348 | 90 | 63.3 ± 5.1 | 34 of 48 | 23 of 42 | 19.49 | 20.59 ± 0.60 |
| v12 in Gold, three uploads | | mean 20.53, SD 0.78 | 270 | | | | | 20.36 ± 0.35 |
| v13 in Gold, both | | mean 21.80, SD 0.21 | 180 | | | | | 21.73 ± 0.42 |

The figures come from `python -B -I tools/arena_compare.py --candidate v13 --selected v12` on the relabelled registry;
Gold's logistic scale is refitted at 2.64 on the seven Gold uploads (2.71 on six).
- **The placement:** complete at 02:44:58, 20.88, local rank 38/348 (global 152), `eligibleForPromotion` false; followed
  from 8 %.
- **Same code:** `cgAttribute` against `artifacts/3208b011/Player.java`: SAME 90/90 (19,005 turns); the marker
  `58d513ae` is in all 90. The agent played v12's code in every game.
- **No referee removal; one equal score**, 919249780 (31:31 at turn 250, we were player 0): the game result ranks us
  first and the manifest counts a win (57), the battle lists a draw (56 wins in the placement snapshot;
  `docs/rules/inferred.md`).
- **The field:** opponents' median 19.49, as in v12's uploads 1 and 2 (19.72 and 19.51).
- **What it changes.** Nothing in a verdict:
  - v12's Gold baseline is three placements, mean 20.53 (20.36 on two). v13 against it: mean +1.27 against −M = −2.46,
    performance +1.37 against −2 SE = −1.09: "not clearly worse", v13 stays the selected version.
  - Gold's own M is 1.86 on 4 df (pooled SD 0.93 from v11's pair, v12's three and v13's pair; 2.09 on 3 df before);
    the verdicts keep Bronze's 2.46.
  - As a sample of the placement noise it is an honest one: the paste was a mistake, made without regard to a score.
- **Not a verdict on v14.** The tool printed "P1 verdict against v13: upload the candidate again (upload score 20.88 vs
  the selected mean 21.80, 2M = 4.93)" for the label v14: that line compares v12's code with v13. v14 has no upload; its
  first placement rolls back early below 16.87 (21.80 − 2M).
- **The arena entry** is agent 6868868 until the next paste; the selected version stays v13.

## Twelfth candidate: v14 (the queen stands where her towers overlap), two Gold uploads and the P1 verdict (2026-11-10): v14 selected

v14 = v13 with `HOLD_OVERLAP=300` and `IDLE_OVERLAP=1` (`docs/data/exp-2026-11-10-overlap/`: P2 screen S 0.5473 on block
7, final evaluation S 0.5533 on evaluation block 3, below the 0.60 recommendation; uploaded as an exception by the user's
decision). The user pasted the kept copy `artifacts/e4c8eeec/Player.java` twice, each time with
`python -B -I tools/arena.py follow v14 --selected v13` running in the main checkout, and reported once the second
placement was under way ("запущена вторая сейчас").
- **Upload 1**, the first real run of the play check (Tools, step 1).
  - At 03:28:50 the command passed over `build/submit/Player.java` ("is v12's artifact: not v14's file") and at 03:28:54
    took the kept copy ("plays as v14 in 6 of 6 games, on maps that tell v14 from each of the 14 other versions").
  - It saved v12 upload 3 (90 games, 57 wins) and named the kept copy for the paste at 03:29:00.
  - It saw the new agent 6868933 at 03:30:06 (created 03:29:51, submission 41680089, 0 % played) and registered it at
    03:30:11, once game 919260816 showed build `62ad918b`.
  - The placement completed at 03:54:19.
- **Upload 2.**
  - The command saved upload 1 at 08:26:45 and named the file to paste at 08:26:51.
  - It saw agent 6869279 at 08:27:35 (created 08:27:18, submission 41680872, 0 %) and registered it at 08:27:41, once
    game 919310701 showed the build.
  - The placement completed at 08:51:44.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v14/upload-1 (Gold) | 6868933 | 23.11, rank 9/348 | 90 | 63.3 ± 5.1 | 26 of 39 | 31 of 51 | 21.18 | 22.79 ± 0.69 |
| v14/upload-2 (Gold) | 6869279 | 22.10, rank 18/349 | 90 | 70.0 ± 4.8 | 29 of 43 | 34 of 47 | 19.79 | 21.81 ± 0.73 |
| v14 in Gold, both | | mean 22.61, SD 0.71 | 180 | | | | | 22.34 ± 0.51 |
| v13 in Gold, both | | mean 21.80, SD 0.21 | 180 | | | | 20.44-21.81 | 21.84 ± 0.48 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 2's `checks/arena-compare.json`);
`python -B -I tools/arena_compare.py --candidate v14 --selected v13` on the branch prints the same. Gold's logistic scale
is refitted at 3.00 on the nine Gold uploads (2.57 on eight, after upload 1), which moves v13's rating from 21.71 to
21.84 and upload 1's from 22.59 to 22.79.
- **Same code:** `cgAttribute` finds every game identical to `e4c8eeec`: SAME 90/90 in each upload, 19,231 and 19,334
  turns. The marker `62ad918b` is in all 180.
- **The referee removed the opponent** in one game of each upload, 919260825 (Maurhess) and 919311051 (jfaixo), both
  timeouts on turn 0, ordinary wins.
- **Equal scores:** three games, all at turn 250 (the nineteenth to twenty-first in `docs/rules/inferred.md`):
  - upload 1: 919263364 against 40R15T3, 38:38, and 919264164 against Aiwa, 55:55. The opponent was player 0 in both,
    so both rank as losses;
  - upload 2: 919316915 against Poviliukas, 79:79, with us as player 0, a win.
  - Their saved battle lists (15, 6 and 10) give both players position 0. The lists' summary of upload 2 counts 62
    wins where the manifest has 63.
- **The fields differ.** 64 and 63 of the 90 games reached turn 250.
  - Upload 1's opponents have the median 21.18, second only to v13 upload 1's 21.81: 15 games against players rated
    23 or more (3 won), 44 against 20-23 (28), 27 against 17-20 (22), 4 below 17 (4).
  - Upload 2's median is 19.79: 3 games against 23 or more (0 won), 41 against 20-23 (27), 18 against 17-20 (15) and
    28 below 17, of which 7 were lost.
- **P1 after upload 1:** 23.11 against v13's mean 21.80 (+1.31; M 2.46): no early rollback (that would need a score
  below 16.87). 23.11 and rank 9 are the best placement in Gold so far.
- **P1 verdict against v13.** M is 2.46, borrowed from Bronze. Gold's own M is now 1.78 on 5 df (pooled SD 0.89 from
  v11's pair, v12's three, v13's pair and v14's pair), printed as context.
  - Mean: 22.61 against 21.80, +0.81 against −M = −2.46.
  - Performance: 22.34 ± 0.51 against 21.84 ± 0.48, +0.50 ± 0.69 against −2 SE = −1.39.
  - Neither rollback condition holds: **v14 is the selected version** (2026-11-10). Its artifact `e4c8eeec` is the
    rollback artifact for the next candidate, whose first placement rolls back early below 17.68 (22.61 − 2M).
  - The difference is inside M and about 0.7 SE of the rating difference: "not clearly worse", not a proven gain.
- **Shared opponents (context):** against the players both versions met, v14 won more in each of the four pairs of
  uploads (v13 less v14, stratified: −10.0 ± 9.9, −7.9 ± 15.2, −13.9 ± 12.5 and −15.1 ± 13.3 pp). The pairs share
  uploads, so they are not four independent samples.
- **Local against arena:** P2's final evaluation gave S 0.5533 against v13 and the arena moved +0.81 points (v13's
  0.5958 had moved +1.44, v12's 0.5716 +3.28).
- **The arena's view of the rule** (`docs/data/study-2026-11-10-v14-cover/`: the v13 study's probe on both versions'
  180 games, measured the same day):

  | our queen, turns from 50 | v13 (180 games) | v14 (180 games) |
  | --- | --- | --- |
  | contact turns with three or more own towers covering her | 39 % | 54 % |
  | contact turns a game under one or two towers | 21.2 | 15.4 |
  | HP lost to knights on contact turns, a game | 15.8 | 12.6 |
  | deaths / lost races | 34 / 39 | 26 / 34 |

  - The shift in the cover is established: +14.4 points (95 % interval +6.5..+22.7, games resampled), both v14
    placements above both of v13's, and the size of the local profiles (53 % → 66 % in the mirror).
  - The HP saving is not: −3.2 a game, interval −8.1..+1.3.
  - v13 would have commanded otherwise in 158 of the 180 games, on 15 % of the turns.
  - The deaths are the games without a tower line (2.8 own towers on the contact turns), where the rule acts half as
    often. Against opponents rated 22 or more the deaths fell from 14 of 45 to 6 of 41 and the lost races rose from 13
    to 17.
  - Upload 2's seven losses to opponents rated below 17 are not tied to the rule: v13 would have played two of the
    three deaths turn for turn, and in six of the seven the opponent out-earned us at turn 100. Whether the rule cost
    anything in the other five is not known.
- **Placement speed:** 24 minutes each from the agent's creation.
- **The arena entry** is agent 6869279, v14 upload 2: the selected version.

## Thirteenth candidate: v15 (the towers stand beside the towers), two Gold uploads and the P1 verdict (2026-11-11): v15 selected

v15 = v14 with `SITE_NEAR=50` (`docs/data/exp-2026-11-10-tower-sites/`: P2 screen S 0.5425 on block 8, final evaluation
S 0.5510 on evaluation block 4, below the 0.60 recommendation; uploaded as an exception by the user's decision). The user
pasted the main checkout's `build/submit/Player.java`, byte for byte the kept copy `artifacts/7a5b28c4/Player.java`,
twice, with `python -B -I tools/arena.py follow v15 --selected v14` running in the main checkout, and reported when
both placements were over ("завершилось 2 загрузки").
- **Upload 1.**
  - At 00:50:37 the command took `build/submit/Player.java` ("plays as v15 in 6 of 6 games, on maps that tell v15 from
    each of the 15 other versions: the file of v15"). The main checkout's build had been rebuilt from master after the
    merge of the freeze, so the file a paste usually takes was v15's.
  - It saved v14 upload 2 (90 games, 63 wins) and named the file for the paste at 00:50:43.
  - It saw the new agent 6871160 at 00:55:06 (created 00:54:38, submission 41686724, 1 % played) and registered it at
    00:55:11, once game 919617513 showed build `72a6959d`.
  - The placement completed at 01:18:18.
- **Upload 2.**
  - The second paste went in at 01:18:46, half a minute after upload 1's placement completed and before its run had
    printed its report (01:19:02).
  - The command, started again, found agent 6871202 on the leaderboard at 01:19:23 (created 01:18:46, submission
    41686821, 11 % played), saved what was left of upload 1 and registered the agent at 01:19:30, once game 919630363
    showed the build.
  - The placement completed at 01:38:33.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v15/upload-1 (Gold) | 6871160 | 21.87, rank 19/351 | 90 | 64.4 ± 5.0 | 36 of 46 | 22 of 44 | 19.98 | 21.78 ± 0.74 |
| v15/upload-2 (Gold) | 6871202 | 21.05, rank 34/351 | 90 | 70.0 ± 4.8 | 30 of 45 | 33 of 45 | 17.74 | 20.77 ± 0.79 |
| v15 in Gold, both | | mean 21.46, SD 0.58 | 180 | | | | | 21.31 ± 0.54 |
| v14 in Gold, both | | mean 22.61, SD 0.71 | 180 | | | | 19.79-21.18 | 22.48 ± 0.54 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 2's `checks/arena-compare.json`);
`python -B -I tools/arena_compare.py --candidate v15 --selected v14` on the branch prints the same. Gold's logistic scale
is refitted at 3.25 on the eleven Gold uploads (3.03 on ten, after upload 1), which moves v14's rating from 22.34 to
22.48 and upload 1's from 21.67 to 21.78.
- **Same code:** `cgAttribute` finds every game identical to `7a5b28c4`: SAME 90/90 in each upload, 19,981 and 19,687
  turns. The marker `72a6959d` is in all 180.
- **The referee removed the opponent** in one game of upload 2, 919630854 (jfaixo), a timeout on turn 0, an ordinary
  win; in none of upload 1.
- **Equal scores:** two games, both at turn 250 with us as player 0, both ranked wins (the twenty-second and
  twenty-third in `docs/rules/inferred.md`): 919623558 of upload 1 against Sibwara, 17:17, and 919633674 of upload 2
  against ruu, 55:55. Their saved battle lists (22 and 9) give both players position 0; the lists' summaries count 57
  and 62 wins where the manifests have 58 and 63.
- **The fields are weaker than v14's.** 58 and 63 of the 90 games reached turn 250.
  - Upload 1's opponents have the median 19.98: 1 game against a player rated 23 or more (lost), 43 against 20-23 (24
    won), 35 against 17-20 (25), 11 below 17 (9).
  - Upload 2's median is 17.74, the lowest of the Gold uploads but v11's two: 1 game against 23 or more (lost), 20
    against 20-23 (13 won), 32 against 17-20 (22) and 36 below 17, of which 9 were lost.
- **By the opponents' rating** (the manifests of both versions, the rating at the fetch):

  | opponents rated | v14: games, won | v15: games, won |
  | --- | --- | --- |
  | below 17 | 32, 78 % | 48, 77 % |
  | 17-20 | 45, 82 % | 67, 70 % |
  | 20-22 | 62, 65 % | 53, 60 % |
  | 22 and up | 41, 44 % | 12, 42 % |
  | all | 180: 120 won, 26 deaths, 34 lost races | 180: 121 won, 25 deaths, 34 lost races |

  v15 won as many games as v14 and lost them the same way, against a weaker field: 12 of its games met players rated
  22 or more (v14: 41) and 48 players below 17 (32). In every band its share of wins is a little lower, the most at
  17-20 (−12 points on 45 and 67 games, about 1.5 SE).
- **P1 after upload 1:** 21.87 against v14's mean 22.61 (−0.74; M 2.46): no early rollback (that would need a score
  below 17.68).
- **P1 verdict against v14.** M is 2.46, borrowed from Bronze. Gold's own M is now 1.69 on 6 df (pooled SD 0.85 from
  v11's pair, v12's three and the pairs of v13, v14 and v15), printed as context.
  - Mean: 21.46 against 22.61, −1.14 against −M = −2.46.
  - Performance: 21.31 ± 0.54 against 22.48 ± 0.54, −1.17 ± 0.76 against −2 SE = −1.54.
  - Neither rollback condition holds: by P1 **v15 is the selected version** (2026-11-11). Its artifact `7a5b28c4` is
    the rollback artifact for the next candidate, whose first placement rolls back early below 16.53 (21.46 − 2M).
  - **The arena does not show the local gain.** Both differences are negative, inside M and about 1.5 SE of the rating
    difference: "not clearly worse" is all the verdict says. With Gold's own M the mean would not roll back either
    (−1.14 against −1.69).
- **Shared opponents (context):** against the players both versions met, v14 won more in each of the four pairs of
  uploads (v14 less v15, stratified: +2.2 ± 12.6, +6.0 ± 19.3, +16.9 ± 13.5 and +23.6 ± 15.5 pp). The pairs share
  uploads, so they are not four independent samples. Against v13's uploads v15 won more in three pairs of four (v13
  less v15: −7.0 ± 14.6, −2.5 ± 19.4, −15.9 ± 12.0 and +1.5 ± 15.1 pp).
- **Local against arena:** P2's final evaluation gave S 0.5510 against v14 and the arena moved −1.14 points (v14's
  0.5533 had moved +0.81, v13's 0.5958 +1.44, v12's 0.5716 +3.28). It is the largest shortfall of a candidate against
  the version it replaced so far (v07: −0.71, v10: −0.20), and inside the margin like those.
- **What the rule did on the arena** (measured the same day, `docs/data/study-2026-11-11-v15-sites/`): the towers'
  sites and the ladder's pace are the local ones, the share of the contact turns under three or more own towers and
  the HP lost to knights did not move beyond noise, and no band of opponents shows a difference. The games give no
  mechanism for a loss of the size of −1.14 and none for a gain.
- **Placement speed:** 24 and 20 minutes from the agent's creation.
- **The arena entry** is agent 6871202, v15 upload 2: the selected version.

## The selected v15, a third upload (2026-11-11)

The user pasted the same artifact `7a5b28c4` a third time at 20:03:43 ("Прогнал ещё одну загрузку"), replacing upload
2. `python -B -I tools/arena.py follow v15 --selected v14`, started in the main checkout after the paste, found agent
6873629 (submission 41692001) on the leaderboard at 20:04:02, saved what was left of upload 2 (its 90 games, nothing
new), registered the agent at 20:04:09 at 1 %, once game 920028845 showed build `72a6959d`, and followed the placement
to its end at 20:32:17.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v15/upload-1 (Gold) | 6871160 | 21.87, rank 19/351 | 90 | 64.4 ± 5.0 | 36 of 46 | 22 of 44 | 19.98 | 21.71 ± 0.72 |
| v15/upload-2 (Gold) | 6871202 | 21.05, rank 34/351 | 90 | 70.0 ± 4.8 | 30 of 45 | 33 of 45 | 17.74 | 20.68 ± 0.76 |
| v15/upload-3 (Gold) | 6873629 | 23.76, rank 8/350 | 90 | 60.0 ± 5.2 | 27 of 46 | 27 of 44 | 22.61 | 23.71 ± 0.71 |
| v15 in Gold, three uploads | | mean 22.23, SD 1.39 | 270 | | | | | 22.15 ± 0.43 |
| v14 in Gold, both | | mean 22.61, SD 0.71 | 180 | | | | 19.79-21.18 | 22.41 ± 0.52 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 3's `checks/arena-compare.json`);
`python -B -I tools/arena_compare.py --candidate v15 --selected v14` on the branch prints the same. Gold's logistic scale
is refitted at 3.12 on the twelve Gold uploads (3.25 on eleven), which moves v14's rating from 22.48 to 22.41 and v15's
first two placements from 21.78 and 20.77 to 21.71 and 20.68.
- **The placement:** 23.76, local rank 8/350 (global 123), `eligibleForPromotion` false; followed from 1 %. It is the
  best of our Gold placements (v14 upload 1's 23.11, rank 9/348, before).
- **Same code:** `cgAttribute` against the kept copy: SAME 90/90 (19,383 turns); the marker `72a6959d` is in all 90.
- **The field is the strongest any of our Gold uploads met:** opponents' median 22.61 (v13 upload 1's 21.81 before).
  54 of the 90 games met players rated 22 or more (24 won), 23 players at 20-22 (17 won), 9 at 17-20 and 4 below 17
  (all 13 won). 57 games reached turn 250. The 36 losses are 19 deaths and 17 lost races.
- **The referee removed the opponent** in 920028861 (Zenoscave), a timeout on turn 0, an ordinary win.
- **One equal score, the first with us as player 1:** 920032727 against 40R15T3, 55:55 at turn 250. The game result
  ranks player 0 first, so it is a loss in the manifest (the twenty-fourth such game of `docs/rules/inferred.md`). The 36
  saved battle lists that hold the finished game give both players position 0; the lists and the manifest both count 54
  wins.
- **The first game against the Gold boss:** 920054964. The replay's `arenaboss` record names agent 1886843 "Empress
  Boss" with the score **27.37**; the manifest carries it without a pseudo. We were player 1 and lost the race 29:55
  (start HP 55): 24 HP went in the first wave before turn 50, 2 HP in the 200 turns after, and the boss's queen lost
  none (`docs/data/study-2026-11-11-v15-sites/`, the addendum).
- **v15's baseline in Gold** is three placements: mean 22.23, SD 1.39; pooled performance 22.15 ± 0.43 (270 games).
  - P1 against v14: mean −0.38 against −M = −2.46; performance −0.26 ± 0.68 against −2 SE = −1.36. "Not clearly
    worse": the verdict of that morning stands and v15 stays the selected version.
  - The next candidate's first placement rolls back early below 17.30 (22.23 − 2M; 16.53 before).
- **Noise:** v11's pair, v12's three, the pairs of v13 and v14 and v15's three pool to SD 1.06 on 7 df: Gold's own M is
  **2.12** (1.69 on 6 df before). The verdicts keep Bronze's 2.46.
- **Ratings of identical code:** 21.71, 20.68 and 23.71, SD 1.54 against standard errors of about 0.73. As with v01,
  v03 and v05, the spread between placements of one artifact exceeds the rating's standard error; the placement scores
  of this one span 2.71 points.
- **By the opponents' rating**, with the third upload (the manifests, the rating at the fetch):

  | opponents rated | v14: games, won | v15, three uploads: games, won |
  | --- | --- | --- |
  | below 17 | 32, 78 % | 52, 79 % |
  | 17-20 | 45, 82 % | 76, 74 % |
  | 20-22 | 62, 65 % | 76, 64 % |
  | 22 and up | 41, 44 % | 66, 44 % |
  | all | 180: 120 won, 26 deaths, 34 lost races | 270: 175 won, 44 deaths, 51 lost races |

  Three bands of four are now level; 17-20 is lower (−8.5 points on 45 and 76 games).
- **Shared opponents (context):** against the players it shared with v14's uploads, upload 3 won more (v14 less v15:
  −7.4 ± 11.2 and −24.3 ± 16.2 pp). Over all uploads the two versions met 65 players in common: v14 won 75 of 117
  games against them, v15 93 of 142; stratified by player, v15 less v14 is +2.3 pp over 94 weighted games (−9.4 pp on
  the first two uploads).
- **Local against arena:** S 0.5510 against v14 and −0.38 points on three placements (−1.14 on two). The arena still
  shows no gain; it shows no loss either. The morning's "largest shortfall of a candidate so far" was two placements
  of an artifact whose placements span 2.71 points.
- **The measurement** of the rule on the arena has an addendum with this placement
  (`docs/data/study-2026-11-11-v15-sites/`): its findings stand on 270 games.
- **Placement speed:** 29 minutes from the agent's creation.
- **The gap to the boss:** 27.37 is 5.1 above v15's mean and 3.6 above this placement.
- **The arena entry** is agent 6873629, v15 upload 3: the selected version.

## Fourteenth candidate: v16 (the queen's dead turns spent on mines), upload 1 (2026-11-14)

The user pasted the artifact `5fe1d7c2` (v16, frozen that night) at about 02:16, right after the branch was merged into
master. `python -B -I tools/arena.py follow v16 --selected v15` in the main checkout took its first leaderboard and
battle snapshots at 02:14:51, saved what was left of v15 upload 3 (its manifest grew from 90 to 124 games: the agent
kept playing after its placement, 61 of 124 won), registered agent 6881398 (submission 41711041) at 02:17:21 at 0 % once
the first finished games showed build `0e8c725c`, and followed the placement to its end at 03:11:21 (the first complete
snapshot; the leaderboard's update time 03:10:08).

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v16/upload-1 (Gold) | 6881398 | 20.94, rank 33/349 | 90 | 60.0 ± 5.2 | 31 of 48 | 23 of 42 | 20.95 | 21.16 ± 0.69 |
| v15 in Gold, three uploads | | mean 22.23, SD 1.39 | 304 (90, 90, 124) | | | | | 21.90 ± 0.39 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (`checks/arena-compare.json`). Gold's logistic scale
is refitted at 2.97 on the thirteen Gold uploads (3.12 on twelve: v15 upload 3's 34 later games and this upload
move the fit), which moves every Gold rating a little (v15's pooled 22.15 → 21.90 ± 0.39).
- **The placement:** 20.94, local rank 33/349 (global 155), `eligibleForPromotion` false; followed from 0 %.
- **Same code:** `cgAttribute` against the kept copy `artifacts/5fe1d7c2/Player.java`: SAME 90/90 (18,113 turns); the
  marker `0e8c725c` is in all 90 games.
- **The field:** opponents' median 20.95 (59 distinct players; v15's placements met 19.98, 17.74 and 22.61). By the
  rating at the fetch: below 17, 17 games, 13 won; 17-20, 20 games, 17 won; 20-22, 42 games, 21 won; 22 and up, 11
  games, 3 won. 51 games reached turn 250 (35 won, 16 lost races; 8 of the 16 lost within 10 HP, margins 2-49); 39
  ended before it (19 kills, 20 deaths: 22 % of the games, against 14, 14 and 21 % in v15's placements). Corrected the
  same afternoon: the morning's record said 16 games below 17 with 12 won (the 3-frame win against Snowbart, rated
  −4.77, was not counted) and 9 lost races within 10 HP (the ninth was by 11).
- **The referee removed the opponent** in two games, both ordinary wins: 921353537 (Snowbart, a 3-frame game: a turn-0
  timeout) and 921356452 (Bep, rated 17.01, on turn 106 with us as player 1; the morning's record named only the
  first). No equal score, no game against the Gold boss.
- **P1 against v15, one placement:** 20.94 against v15's mean 22.23 is −1.29, inside −M = −2.46 and far above the
  early-rollback line 17.30 (22.23 − 2M); performance 21.16 ± 0.69 against 21.90 ± 0.39, -0.74 ± 0.79. The
  tool's verdict: **upload the candidate again** (P1 judges on two placements of the same configuration). v15 stays the
  selected version until then.
- **Noise:** a single placement adds no pair; Gold's own M stays 2.12 on 7 df, the verdicts keep Bronze's 2.46.
- **Files:** `replays/arena/v16/gold/upload-01/{games,snapshots,checks}` (the main checkout),
  `docs/data/arena-6881398-placement-2026-11-14.json`, `docs/data/arena-6881398-games-2026-11-14.json`, the registry's
  entry; v15 upload 3's manifest `docs/data/arena-6873629-games-2026-11-11.json` re-fetched with its 124 games.

## The v16 candidate, uploads 2 and 3 and the P1 verdict (2026-11-14): v16 selected

The user pasted the artifact `5fe1d7c2` twice more the same morning and reported "я сделал 3 загрузки для v16".
- **Upload 2.** The paste at 09:54:48 (agent 6881967's creation time, submission 41712497) came before the tool was
  started: `python -B -I tools/arena.py follow v16 --selected v15`, run at 10:22, saved what was left of upload 1 (the
  same 90 games, 54 wins; its manifest re-fetched with 76 saved lists), found the new agent at 33 % with 30 games
  finished and registered it at 10:22:55, once game 921456721 showed build `0e8c725c`. CG's services timed out
  repeatedly between 11:05 and 11:27 (retries at 5, 20 and 60 s; the snapshots of 11:11 and 11:14 are the only ones in
  that span, and one game's fetch failed in the cycle of 11:27:12 and succeeded on the next); the laptop logged no
  sleep in that span. The placement completed at 11:27:13 (the leaderboard's update time 11:24:02); the report at
  11:28:19.
- **Upload 3.** The command, started again, saved upload 2 and named the kept copy for the paste at 11:30:20; the paste
  at 11:30:46 (agent 6882053, submission 41712753); the agent on the leaderboard at 11:31:26 (10 % played) and
  registered at 11:31:32 once game 921472335 showed the build. The laptop's standby (Kernel-Power 506/507 between 11:39
  and 11:51) stalled the follow for two minutes at 11:46 and lost nothing. The placement completed at 12:09:43 (the
  leaderboard's update time 12:08:38); the report at 12:10:24.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v16/upload-1 (Gold) | 6881398 | 20.94, rank 33/349 | 90 | 60.0 ± 5.2 | 31 of 48 | 23 of 42 | 20.95 | 21.14 ± 0.67 |
| v16/upload-2 (Gold) | 6881967 | 22.07, rank 16/348 | 90 | 58.9 ± 5.2 | 25 of 46 | 28 of 44 | 21.36 | 22.19 ± 0.65 |
| v16/upload-3 (Gold) | 6882053 | 21.98, rank 16/348 | 90 | 60.0 ± 5.2 | 31 of 49 | 23 of 41 | 21.07 | 22.07 ± 0.64 |
| v16 in Gold, three uploads | | mean 21.66, SD 0.63 | 270 | | | | | 21.82 ± 0.38 |
| v15 in Gold, three uploads | | mean 22.23, SD 1.39 | 304 (90, 90, 124) | | | | 17.74-22.61 | 21.88 ± 0.38 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 3's `checks/arena-compare.json`);
`python -B -I tools/arena_compare.py --candidate v16 --selected v15` prints the same. Gold's logistic scale is refitted
at 2.89 on the fifteen Gold uploads (2.97 on thirteen, 3.12 on twelve), which moves every Gold rating a little
(v15's pooled 21.90 → 21.88 ± 0.38, upload 1's 21.16 → 21.14 ± 0.67). v15's pooled figures count its upload 3's 124 games, as the
tool does; its placement games are 270.
- **Same code:** `cgAttribute` against the kept copy `artifacts/5fe1d7c2/Player.java`: SAME 90/90 in each upload
  (18,113, 18,852 and 19,456 turns); the marker `0e8c725c` is in all 270 games.
- **The referee removed the opponent** in one game of each upload, ordinary wins: 921456733 (amurushkin, turn 0, we were
  player 1) and 921472346 (BeeGee, turn 1, we were player 1); upload 1 had two (its section above, corrected).
- **Equal scores:** three games, all at turn 250 with us as player 0, all ranked wins (the twenty-fifth to
  twenty-seventh in `docs/rules/inferred.md`): 921463673 of upload 2 against TODO_Slytherin, 39:39; 921474921
  (SherlockTD, 84:84) and 921481455 (_proton, 25:25) of upload 3. Their saved battle lists (28, 39 and 9) give both
  players position 0; the lists' summaries count 52 wins in each upload where the manifests have 53 and 54.
- **The fields:** opponents' medians 21.36 and 21.07 (57 and 52 distinct players; upload 1's 20.95). Upload 2 met 32
  games against players rated 22 or more (10 won), 36 at 20-22 (25), 16 at 17-20 (13) and 6 below 17 (5); upload 3 16
  (8), 58 (33), 12 (10) and 4 (3). 55 and 60 games reached turn 250 (19 and 22 lost races, 11 and 9 of them within 10
  HP); 35 and 30 ended before it (17 and 16 kills, 18 and 14 deaths: 20 % and 16 % of the games; upload 1 22 %, v15's
  placements 14, 14 and 21 %). No game against the Gold boss in any of the three.
- **By the opponents' rating** (the 270 placement games of each version, the rating at the fetch):

  | opponents rated | v15, three uploads: games, won | v16, three uploads: games, won |
  | --- | --- | --- |
  | below 17 | 52, 79 % | 27, 78 % |
  | 17-20 | 76, 74 % | 48, 83 % |
  | 20-22 | 76, 64 % | 136, 58 % |
  | 22 and up | 66, 44 % | 59, 36 % |
  | all | 270: 175 won, 44 deaths, 51 lost races | 270: 161 won, 52 deaths, 57 lost races |

  v16 won 14 games fewer of 270 (59.6 % against 64.8 %, 1.2 SE of the difference) against a field with half as many
  players below 17 (27 against 52) and as many rated 22 or more. No band differs by more than about one SE (17-20 +9
  points on 48 and 76 games, 20-22 −6 on 136 and 76, 22 and up −8 on 59 and 66). v16's queen died in 52 games (19 %)
  against v15's 44 (16 %), about one SE apart.
- **P1 after upload 2** (the tool's report of 11:28:19): mean 21.51 against v15's 22.23, −0.72 against −M = −2.46;
  performance 21.69 ± 0.47 over 180 games, −0.20 against −2 SE = −1.21. "Not clearly worse": by P1 **v16 is the
  selected version** (2026-11-14, two placements of the one configuration). Gold's own M was 2.06 on 8 df.
- **P1 verdict with three placements** (the report of 12:10:24; the table's figures). M is 2.46, borrowed from Bronze.
  Gold's own M is now **1.96 on 9 df** (pooled SD 0.98 from v11's pair, v12's three, the pairs of v13 and v14, v15's
  three and v16's three; 2.12 on 7 df before), printed as context.
  - Mean: 21.66 against 22.23, −0.56 against −M = −2.46.
  - Performance: 21.82 ± 0.38 against 21.88 ± 0.38, -0.06 ± 0.54 against −2 SE = -1.07.
  - Neither rollback condition holds: v16 stays the selected version. Its artifact `5fe1d7c2` is the rollback artifact
    for the next candidate, whose first placement rolls back early below 16.74 (21.66 − 2M; 17.30 before).
  - **The arena shows neither the local gain nor a loss.** Both differences are negative and small: −0.56 is a quarter
    of M and -0.06 a tenth of its SE. With Gold's own M the mean would not roll back either (−0.56 against −1.96).
- **Ratings of identical code:** 21.14, 22.19 and 22.07, SD 0.58 against standard errors of about 0.65: unlike v15's
  (SD 1.54), the three placements of this artifact agree within their standard errors; the placement scores span 1.13
  points (v15's 2.71).
- **Shared opponents (context):** against the players both versions met, v15's uploads 1 and 2 won less than v16's in
  five of their six pairs (v15 less v16, stratified by player: +0 ± 14, −15 ± 12, −1 ± 12, −27 ± 21, −7 ± 21 and −32 ± 20
  pp) and v15's upload 3, the placement with the strongest field met, more in all three (+17 ± 14, +18 ± 11 and +20 ± 12
  pp). The pairs share uploads, so they are not nine independent samples.
- **Local against arena:** P2's final evaluation gave S 0.5376 against v15 and the arena moved −0.56 points on three
  placements (v15's 0.5510 had moved −0.38 on three, v14's 0.5533 +0.81, v13's 0.5958 +1.44, v12's 0.5716 +3.28). The
  fourth candidate whose placement mean fell below the version it replaced (v07 −0.71, v10 −0.20, v15 −0.38), each
  inside the margin.
- **What the rule did on the arena** (measured the same afternoon, `docs/data/study-2026-11-14-v16-mines/`: the v13 study's probe on the 270
  placement games of each version, v15's answers on v16's positions, the experiment's local profiles beside them):
  v15 would command otherwise in 138 of the 270 games, on 1.5 % of the turns, from turn 92 (median). The dead
  top-ups fall 37.4 → 27.9 a game (−9.5, −13.8..−4.9), the mines from turn 50 rise +0.26 (+0.01..+0.50), the
  upgrades +0.6, the income at turn 100 +0.30 (+0.04..+0.58; `rival1` predicted +0.36, the mirror +0.76) and the
  gold by turn 200 +53 (+21..+84): the economy moves at R1's local size. The errands are not caught on the walk
  (the walk-begun episodes −0.16 a game, their HP +0.3), but the share of the contact turns under four own towers or
  more fell 27.1 % → 21.7 % (−5.4, −10.4..−0.2) as the mirror alone predicted (−5.2), and the HP on turns 50-199
  (+3.2, −0.2..+6.6) and the deaths (+3.0 points, −4.1..+8.9) rose with intervals at zero, upload 1 carrying most
  of the rise (17.5 HP against 10.6 and 12.8). Against the rating model v16 won what v15 would be expected to win
  against its field (161 against 162.3, −0.2 SD); below 17 both versions are short (−2.9 and −2.1 SD).
- **Placement speed:** 54, 92 and 39 minutes from the agents' creation.
- **The gap to the boss:** the boss's score 27.37 of 2026-11-11 is 5.7 above v16's mean and 5.3 above its best placement
  (v15: 5.1 and 3.6).
- **The arena entry** is agent 6882053, v16 upload 3: the selected version.
- **Files:** `replays/arena/v16/gold/upload-02/{games,snapshots,checks}` and `upload-03/{games,snapshots,checks}` (the
  main checkout), `docs/data/arena-6881967-placement-2026-11-14.json`, `docs/data/arena-6881967-games-2026-11-14.json`,
  `docs/data/arena-6882053-placement-2026-11-14.json`, `docs/data/arena-6882053-games-2026-11-14.json`, the registry's
  entries; upload 1's manifest re-fetched at 10:22 (the same 90 games, 76 saved lists).

## Fifteenth candidate: v17 (the kiting step chosen by a `Rules` rollout), three Gold uploads and the P1 verdict (2026-11-14): v17 selected

The user pasted the artifact `80e4081d` (v17, frozen that afternoon and merged into master) three times that evening
and reported "Прогнал 3 загрузки". `python -B -I tools/arena.py follow v17 --selected v16` ran in the main checkout
before each paste (logs `replays/arena/v17/gold/upload-0{1,2,3}/checks/arena.log`; the first run's lines before the
registration are in v16 upload 3's log).
- **Upload 1.** The tool found the file by its play at 20:16:21 (`artifacts/80e4081d/Player.java` plays as v17 in 6 of 6
  games, on maps that tell v17 from each of the 17 other versions; the main checkout's `build/submit/Player.java` held
  v16's `5fe1d7c2`), saved v16 upload 3 (the same 90 games, 54 won) and named the kept copy at 20:16:28. The paste at
  20:18:08 (agent 6882833's creation time, submission 41715144); the agent on the leaderboard at 20:18:39 (11 % played),
  registered at 20:18:45 once game 921605829 showed build `d2f5c0b0`. Complete at 20:42:45 (the leaderboard's update
  20:42:23); the report at 20:43:35.
- **Upload 2.** The tool saved upload 1 and named the kept copy at 20:45:26; the paste at 20:45:57 (agent 6882862,
  submission 41715301); on the leaderboard at 20:46:10 (0 %), registered at 20:46:15 on game 921613914's marker.
  Complete at 21:09:15 (update 21:08:57); the report at 21:10:12.
- **Upload 3.** Saved upload 2 and named the copy at 21:11:05; the paste at 21:11:11 (agent 6882887, submission
  41715414); on the leaderboard at 21:11:28 (0 %), registered at 21:11:33 on game 921619649's marker. Complete at
  21:37:40 (update 21:37:07); the report at 21:38:37.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v17/upload-1 (Gold) | 6882833 | 22.49, rank 13/349 | 90 | 68.9 ± 4.9 | 36 of 49 | 26 of 41 | 20.45 | 22.27 ± 0.75 |
| v17/upload-2 (Gold) | 6882862 | 22.84, rank 11/349 | 90 | 62.2 ± 5.1 | 32 of 47 | 24 of 43 | 22.00 | 22.83 ± 0.72 |
| v17/upload-3 (Gold) | 6882887 | 23.84, rank 5/349 | 90 | 66.7 ± 5.0 | 36 of 52 | 24 of 38 | 21.31 | 23.55 ± 0.75 |
| v17 in Gold, three uploads | | mean 23.06, SD 0.70 | 270 | | | | | 22.89 ± 0.43 |
| v16 in Gold, three uploads | | mean 21.66, SD 0.63 | 270 | | | | 20.95-21.36 | 21.89 ± 0.41 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 3's `checks/arena-compare.json`). Gold's
logistic scale is refitted at 3.14 on the eighteen Gold uploads (2.89 on fifteen), which moves every Gold rating a
little (v16's pooled 21.82 ± 0.38 → 21.89 ± 0.41).
- **Same code:** `cgAttribute` against the kept copy `artifacts/80e4081d/Player.java`: SAME 90/90 in each upload
  (19,212, 19,541 and 20,418 turns); the marker `d2f5c0b0` (`TRAIN 13 2 15 5 12 0 11 0`) is in all 270 games.
- **The placements:** ranks 13, 11 and 5 of 349 (global 136, 134 and 128), `eligibleForPromotion` false in each. 23.84
  is the best Gold placement so far (v15 upload 3's 23.76, rank 8/350, before).
- **The fields:** opponents' medians 20.45, 22.00 and 21.31 (73, 50 and 64 distinct players). Upload 1 met 8 games against
  players rated 22 or more (4 won), 42 at 20-22 (27), 24 at 17-20 (17) and 16 below 17 (14); upload 2 45 (24), 20 (11),
  17 (13) and 8 (8), the strongest field of the three; upload 3 37 (21), 24 (16), 19 (14) and 10 (9). 60, 60 and 68 games
  reached turn 250 (16, 21 and 19 lost races, 10, 12 and 15 of them within 10 HP); 30, 30 and 22 ended before it (18, 17
  and 11 kills, 12, 13 and 11 deaths: 13, 14 and 12 % of the games).
- **The referee removed the opponent** in one game, an ordinary win: 921618018 of upload 2 (cdurbin, rated −1.12, turn 0,
  we were player 0).
- **Equal score:** one game, 921623688 of upload 3 against Aiwa, 50:50 at turn 250 with us as player 1, ranked a loss
  (the twenty-eighth in `docs/rules/inferred.md`; player 0 ranked first again). Its 16 saved battle lists give both
  players position 0; the lists' summary and the manifest both count 60 wins.
- **The Gold boss** (agent 1886843, rated 26.96 at the fetch): met once, 921624976 of upload 3, lost 83:86 at turn 250 as
  player 0 (v15's one game against it, 920054964, was lost 29:55).
- **By the opponents' rating** (the 270 placement games of each version, the rating at the fetch):

  | opponents rated | v16, three uploads: games, won | v17, three uploads: games, won |
  | --- | --- | --- |
  | below 17 | 27, 78 % | 34, 91 % |
  | 17-20 | 48, 83 % | 60, 73 % |
  | 20-22 | 136, 58 % | 86, 63 % |
  | 22 and up | 59, 36 % | 90, 54 % |
  | all | 270: 161 won, 52 deaths, 57 lost races | 270: 178 won, 36 deaths, 56 lost races |

  v17 won 17 games more of 270 (65.9 % against 59.6 %, 1.5 SE of the difference) against a field with half again as
  many games against players rated 22 or more (90 against 59), of which it won 54 % against 36 % (2.3 SE, nominal: the
  games of one placement share its window). Its queen died in 36 games (13 %) against v16's 52 (19 %), 1.9 SE; the lost races
  stayed (56 against 57), more of them within 10 HP (37 against 28).
- **P1 after upload 2** (the report of 21:10:12): mean 22.66 against v16's 21.66, +1.00 against −M = −2.46; performance
  +0.65 against −2 SE = −1.29. "Not clearly worse": by P1 **v17 is the selected version** (2026-11-14, two placements
  of the one configuration). Gold's own M was 1.86 on 10 df.
- **P1 verdict with three placements** (the report of 21:38:37; the table's figures). M is 2.46, borrowed from Bronze.
  Gold's own M is now **1.87 on 11 df** (pooled SD 0.93 from v11's pair, the threes of v12, v15, v16 and v17 and the
  pairs of v13 and v14; 1.96 on 9 df before), printed as context.
  - Mean: 23.06 against 21.66, +1.39 against −M = −2.46.
  - Performance: 22.89 ± 0.43 against 21.89 ± 0.41, +1.00 ± 0.59 against −2 SE = −1.18.
  - Neither rollback condition holds: v17 is the selected version. Its artifact `80e4081d` is the rollback artifact for
    the next candidate, whose first placement rolls back early below 18.13 (23.06 − 2M; 16.74 before).
  - The gain itself is not established by P1's rules: +1.39 is below M, and +1.00 is 1.7 SE of the difference.
- **Ratings of identical code:** 22.27, 22.83 and 23.55, SD 0.64 against standard errors of about 0.74: the three
  placements agree within their standard errors; the placement scores span 1.35 points.
- **Local and proxy against arena:** P2's screen (the evaluation, one arm on block 10) gave S 0.5551 against v16, and the
  arena moved +1.39 on three placements (v16's 0.5376 had moved −0.56, v15's 0.5510 −0.38, v14's 0.5533 +0.81, v13's
  0.5958 +1.44, v12's 0.5716 +3.28). The replay proxy's −1.79 HP to knights on turns 0-99 had been read before the
  upload as about +1.2 points at the five Gold steps' 0.67 points per HP (`docs/data/exp-2026-11-14-kite-sim/`; an
  inference, the mirror's S read as about +0.6). The first candidate judged on the proxy is the first since v13 whose
  placement mean rose by more than a point; one step does not validate the proxy's scale.
- **What the rule did on the arena** (measured on 2026-11-15, `docs/data/study-2026-11-14-v17-kiting/`: the probe on the
  270 placement games of each version, v16's answers on v17's positions, the proxy on both placements' scripts and on local
  games whose true step is known): v16 would command otherwise on 10,626 turns in 265 games, every one a contact turn; the
  HP to knights falls −0.99 (−2.43..+0.42) on turns 0-49 and −1.85 (−3.67..−0.08) on 0-99, consistent with the proxy's
  −1.12 and −1.79 but not resolved at the placement level (permutation p 0.20 and 0.15); the deaths fall 52 → 36 and the
  wins rise 161 → 178 with each v17 placement beyond each v16 placement (p 0.05, the floor); the queen stands under three
  own towers or more on 29 % of the contact turns before turn 100 (25 %); no reaction of the opponents is visible. On
  local games the proxy reproduces the true step to 0.02 HP; on the arena its step on v16's scripts (−1.35) matches its
  prediction, and on v17's own (−2.02) it is larger, a difference of v17's opponents or a home-script bias of players'
  kind that the study cannot tell apart.
- **Placement speed:** 24, 23 and 26 minutes from the agents' creation to the leaderboard's last update (v16's 54, 92
  and 39).
- **The gap to the boss:** the boss's score 27.37 of 2026-11-11 is 4.3 above v17's mean and 3.5 above its best placement
  (v16: 5.7 and 5.3); its rating at today's fetch, 26.96, is 3.9 and 3.1 above them.
- **The arena entry** is agent 6882887, v17 upload 3: the selected version.
- **Files:** `replays/arena/v17/gold/upload-0{1,2,3}/{games,snapshots,checks}` (the main checkout),
  `docs/data/arena-6882833-placement-2026-11-14.json`, `docs/data/arena-6882833-games-2026-11-14.json` and the same two
  files for 6882862 and 6882887, the registry's entries; v16 upload 3's manifest re-fetched at 20:16 (the same 90 games,
  52 saved lists).

## Sixteenth candidate: v18 (the second tower before the first wave), three Gold uploads and the P1 verdict (2026-11-16): v18 selected

The user pasted the artifact `fed75a5a` (v18, frozen on 2026-11-15 and merged into master) three times in the night of
2026-11-16 and reported "Я прогнал 3 загрузки". `python -B -I tools/arena.py follow v18 --selected v17` ran in the main
checkout before each paste (logs `replays/arena/v18/gold/upload-0{1,2,3}/checks/arena.log`; the first run's lines before
the registration are in v17 upload 3's log).
- **Upload 1.** The tool found the file by its play at 00:16:06 (the main checkout's `build/submit/Player.java`, rebuilt
  from master after the freeze, plays as v18 in 6 of 6 games, on maps that tell v18 from each of the 18 other versions;
  the same bytes as the kept copy `artifacts/fed75a5a/Player.java`), saved v17 upload 3 (112 games by then, 73 won) and
  named the file at 00:16:41. The paste at 00:21:11 (agent 6885898's creation time, submission 41722090); the agent on
  the leaderboard at 00:21:49 (10 % played), registered at 00:21:54 once game 922188386 showed build `5d5644b7`. Complete
  at 00:47:04 (the leaderboard's update 00:45:38); the report at 00:48:01.
- **Upload 2.** The tool saved upload 1 and named the kept copy at 00:48:12; the paste at 00:48:58 (agent 6885932,
  submission 41722255); on the leaderboard at 00:49:18 (4 %), registered at 00:49:23 on game 922195297's marker. Complete
  at 01:14:32 (update 01:13:43) with 98 games fetched; the report at 01:15:07. It stayed the arena entry for 52 minutes
  more, and the tool's save before the next paste holds 106 games (61 won).
- **Upload 3.** Saved upload 2 and named the copy at 02:06:40; the paste at 02:06:58 (agent 6886131, submission
  41722608); on the leaderboard at 02:07:27 (10 %), registered at 02:07:32 on game 922225513's marker. Complete at
  02:31:35 (update 02:31:07); the report at 02:32:26.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v18/upload-1 (Gold) | 6885898 | 23.45, rank 8/349 | 90 | 64.4 ± 5.0 | 35 of 53 | 23 of 37 | 21.82 | 23.58 ± 0.77 |
| v18/upload-2 (Gold) | 6885932 | 24.05, rank 6/350 | 106 | 57.5 ± 4.8 | 32 of 62 | 29 of 44 | 23.23 | 24.00 ± 0.70 |
| v18/upload-3 (Gold) | 6886131 | 23.50, rank 9/350 | 90 | 60.0 ± 5.2 | 28 of 41 | 26 of 49 | 22.25 | 23.67 ± 0.76 |
| v18 in Gold, three uploads | | mean 23.67, SD 0.33 | 286 | | | | | 23.77 ± 0.43 |
| v17 in Gold, three uploads | | mean 23.06, SD 0.70 | 292 | | | | 20.45-22.08 | 23.33 ± 0.44 |

The figures come from `arena_compare.py` on the registry after the three uploads (it repeats upload 3's
`checks/arena-compare.json`). Gold's logistic scale is refitted at 3.31 on the twenty-one Gold uploads (3.14 on eighteen),
and v17's upload 3 has 112 games (73 won) with the 22 it played as the arena entry until 2026-11-16 00:21; together they
move v17's pooled rating from 22.89 ± 0.43 to 23.33 ± 0.44.
- **Same code:** `cgAttribute` against the kept copy `artifacts/fed75a5a/Player.java`: SAME 90/90, 98/98 and 90/90 at the
  tool's reports (19,454, 22,713 and 19,454 turns: uploads 1 and 3 total the same number, recounted from their per-game
  lines, 63 and 60 games at 250 turns); upload 2's 106 games, with the 8 played after its report, SAME 106/106 (24,713
  turns; this session's run). The marker `5d5644b7` (`TRAIN 5 13 5 6 4 4 11 7`) is in all 286 games.
- **The placements:** ranks 8, 6 and 9 of 349-350 (global 132, 130 and 133), `eligibleForPromotion` false in each. 24.05
  is the best Gold placement so far (v17 upload 3's 23.84 before, then rank 5: the ladder's top has moved up). The three
  scores span 0.60 points, the tightest three of one artifact in Gold (1.13 to 2.71 before; v08's three in Silver
  spanned 0.53).
- **The fields** are the strongest a version has met so far (the opponents' mean rating 21.96 over the 286 games,
  59.8 % of them at 22 or more; v17 20.73 and 38.4 % over its 292, no earlier Gold version above 20.4 and 33 %; one
  earlier placement was as strong, v15 upload 3's): opponents' medians 21.82, 23.23 and 22.25 (57, 39 and 46 distinct
  players). Upload 1 met 42 games against players rated 22 or more (22 won), 21 at 20-22 (16), 22 at 17-20 (16) and 5
  below 17 (4); upload 2 78 (38), 8 (7), 13 (10) and 7 (6); upload 3 51 (23), 20 (17), 15 (11) and 4 (3). 63, 89 and 60
  games reached turn 250 (24, 39 and 24 lost races, 16, 22 and 14 of them within 10 HP); 27, 17 and 30 ended before it
  (19, 11 and 18 kills, 8, 6 and 12 deaths: 9, 6 and 13 % of the games).
- **The referee removed the opponent** in two games, ordinary wins: 922188395 of upload 1 (Zenoscave, we were player 0)
  and 922195308 of upload 2 (R4N4R4M4, we were player 1).
- **Equal scores:** nine games (v17's 270 had one), all at turn 250 and all ranked for player 0: six wins as player 0
  (922193079 and 922193886 against 40R15T3, 65:65 and 58:58; 922195780 against kiwijam, 65:65; 922197140 and 922241870
  against NitMpez, 95:95 and 75:75; 922198588 against YALOKGAR, 28:28) and three losses as player 1 (922191891 against
  TetraktysPhi, 50:50; 922198129 against 40R15T3, 100:100, neither queen lost HP; 922241927 against Aiwa, 95:95). They
  are the twenty-ninth to thirty-seventh in `docs/rules/inferred.md`; every saved battle list that holds one of them
  gives both players position 0 (20, 14, 12, 35, 27, 21, 18, 9 and 9 lists).
- **The Gold boss** (agent 1886843, rated 26.87 to 27.95 at the fetches): met five times, one win, the first against it:
  922194146 of upload 1, won 84:69 at turn 250 as player 0; 922198037 and 922199854 of upload 2, lost 73:80 and 41:49 as
  player 0; 922240214 and 922242654 of upload 3, lost 86:91 and 84:89 as player 1 (v17's one game was lost 83:86, v15's
  29:55).
- **By the opponents' rating** (v17's 270 placement games, as its section counts them; v18's 286 games; the rating at the
  fetch):

  | opponents rated | v17, three uploads: games, won | v18, three uploads: games, won |
  | --- | --- | --- |
  | below 17 | 34, 91 % | 16, 81 % |
  | 17-20 | 60, 73 % | 50, 74 % |
  | 20-22 | 86, 63 % | 49, 82 % |
  | 22 and up | 90, 54 % | 171, 49 % |
  | all | 270: 178 won, 36 deaths, 56 lost races | 286: 173 won, 26 deaths, 87 lost races |

  v18 won 60.5 % against v17's 65.9 %, but against another field: 60 % of its games were against players rated 22 or
  more (v17 33 %), the mean opponent 21.96 against 20.33 (+1.63, +1.07..+2.14). At v17's rating (23.33, on its 292
  games) the model expects 165.0 wins from v18's field; v18 won 173. Its queen died in 26 games (9.1 %) against 36
  (13.3 %); the lost races rose to 87 (30.4 %; 52 within 10 HP) from 56 (20.7 %).
- **P1 after upload 2** (the report of 01:15:07): mean 23.75 against v17's 23.06, +0.69 against −M = −2.46; performance
  +0.51 against −2 SE = −1.36. "Not clearly worse": by P1 **v18 is the selected version** (2026-11-16, two placements
  of the one configuration). Gold's own M was 1.81 on 12 df.
- **P1 verdict with three placements** (the report of 02:32:26; the table's figures). M is 2.46, borrowed from Bronze.
  Gold's own M is now **1.74 on 13 df** (pooled SD 0.87 from v11's pair, the threes of v12, v15, v16, v17 and v18 and the
  pairs of v13 and v14; 1.87 on 11 df before), printed as context.
  - Mean: 23.67 against 23.06, +0.61 against −M = −2.46.
  - Performance: 23.77 ± 0.43 against 23.33 ± 0.44, +0.44 ± 0.61 against −2 SE = −1.22.
  - Neither rollback condition holds: v18 is the selected version. Its artifact `fed75a5a` is the rollback artifact for
    the next candidate, whose first placement rolls back early below 18.74 (23.67 − 2M; 18.13 before).
  - The gain itself is not established by P1's rules: +0.61 is a quarter of M, and +0.44 is 0.7 SE of the difference.
- **Ratings of identical code:** 23.58, 24.00 and 23.67, SD 0.22 against standard errors of about 0.74.
- **The proxy's forward check (PV7)**, the first on a candidate judged by G6 before its upload
  (`docs/data/exp-2026-11-15-wave-lead/forward.json`; `cgCounter` with v17 and v18 on v18's own Gold games, 284 scripts
  after the two referee removals): the recorded v18 less the proxy's v17 loses **−1.95 HP (−2.56..−1.35)** to knights on
  turns 0-49, against G6's reading −2.34 (−2.97..−1.71): the intervals overlap, **the check agrees**. On turns 0-99 −1.68
  (−2.36..−1.00), on 50-99 +0.28 (−0.06..+0.61); the covered share of contact turns 99.94 % in both; with v17 in the seat
  the opponent's script diverges by turn 50 in 15.8 % of these scripts.
- **Local and proxy against arena:** P2's screen (the evaluation, one arm on block 11) gave S 0.5627 against v17, the
  proxy −2.34 HP on turns 0-49 and −2.28 on 0-99, read before the upload as +1.53 points at the Gold steps' 0.67 points
  per HP and as +0.6..+0.8 at the game-wide price of an HP before turn 50; the study's skeptics had put +0.3..+0.45 on
  the lever. The arena moved +0.61 on the placement means and +0.44 ± 0.61 on performance: the HP came as predicted, the
  points at the lower route's size. The 0.67 points per HP were fitted on steps that traded nothing for their saving; a
  lever that buys tempo with tower HP and postpones a mine returned about a third of it here (one point, and the
  performance interval reaches +1.7).
- **What the rule did on the arena** (`docs/data/exp-2026-11-15-wave-lead/arena.txt`: the probe on v18's 286 games beside
  v17's 270 placement games, v17's answers on v18's positions; differences with a bootstrap over games):
  - v17 would command otherwise in 163 of the 286 games, on 527 turns (0.8 %), the first between turns 5 and 23 (median
    17): the rule acts in the opening only;
  - the first contact comes with one own tower or none in 9.8 % of the games against 38.9 % (−29.1 points,
    −36.1..−22.2); the second tower stands at turn 22.5 against 23.9 and before the contact in 90 % against 60 %; the
    first tower gets 4.73 top-ups before the second against 5.74; no third mine before the first tower (8.2 % before);
  - the HP to knights on turns 0-49 falls from 7.09 to 4.54 (−2.56, −3.81..−1.35), and each v18 placement (5.10, 4.38,
    4.16) is below each v17 placement (7.24, 7.04, 6.99); on turns 50-249 +0.85 (−2.51..+4.33), over the game −1.71
    (−5.38..+2.15);
  - the price: the summed own tower HP −3 % at turn 50 and −4 % at turn 100 (−98, −202..+10), the gold mined by turn
    100 −2.6 %, both inside their intervals;
  - the enemy queen loses 23.1 HP to our knights against 29.8 (−6.7, −10.0..−3.3) with trainings unchanged: the top
    players this field is made of defend better (on the same scripts the proxy read no change of our offence).
- **Placement speed:** 24, 25 and 24 minutes from the agents' creation to the leaderboard's last update.
- **The gap to the boss:** its rating at the fetches, 26.87 to 27.95, is 3.2 to 4.3 above v18's mean and 2.8 to 3.9
  above its best placement (27.37, its score of 2026-11-11: 3.7 and 3.3); the five games ended +15, −7, −8, −5 and −5 HP.
- **The arena entry** is agent 6886131, v18 upload 3: the selected version.
- **Files:** `replays/arena/v18/gold/upload-0{1,2,3}/{games,snapshots,checks}` (the main checkout),
  `docs/data/arena-6885898-placement-2026-11-16.json`, `docs/data/arena-6885898-games-2026-11-16.json` and the same two
  files for 6885932 and 6886131, the registry's entries; v17 upload 3's manifest re-fetched at 00:16 (112 games);
  the probe, the proxy's csv and v17's answers in `replays/study/gold-v18-2026-11-16/` (`arena.sh`, sha256 in the
  experiment's README).

## Seventeenth candidate: v19 (the nearest barracks trains alone), three Gold uploads and the P1 verdict (2026-11-16): v19 selected

The user pasted the artifact `1653f9f9` (v19, frozen on 2026-11-16 and merged into master) three times in the evening of
2026-11-16 and reported "загрузил 19 и прогнал 3 раза". P2 had recommended the upload (S 0.6000 with G0-G6 passed), the
first such candidate in Gold. `python -B -I tools/arena.py follow v19 --selected v18` ran in the main checkout before
each paste (logs `replays/arena/v19/gold/upload-0{1,2,3}/checks/arena.log`; the first run's lines before the
registration are in v18 upload 3's log).
- **Upload 1.** The tool found the file by its play at 21:04:19 (the main checkout's `build/submit/Player.java`, rebuilt
  from master after the freeze, plays as v19 in 6 of 6 games, on maps that tell v19 from each of the 19 other versions;
  the same bytes as the kept copy `artifacts/1653f9f9/Player.java`), saved v18 upload 3 (92 games by then, 54 won) and
  named the file at 21:04:28. The paste at 21:09:14 (agent 6888458's creation time, submission 41728716); the agent on
  the leaderboard at 21:09:59 (7 % played), registered at 21:10:04 once game 922648941 showed build `08ba037d`. Complete
  at 21:46:02 (the leaderboard's update 21:45:19); the report at 21:46:44.
- **Upload 2.** The tool saved upload 1 and named the kept copy at 21:55:13; the paste in the same second (agent 6888575,
  submission 41729037); on the leaderboard at 21:55:57 (11 %), registered at 21:56:03 on game 922700763's marker.
  Complete at 22:22:09 (update 22:21:16); the report at 22:22:47.
- **Upload 3.** Saved upload 2 and named the copy at 22:27:14; the paste at 22:27:31 (agent 6888767, submission
  41729264); on the leaderboard at 22:27:37 (0 %), registered at 22:27:43 on game 922719258's marker. Complete at
  22:52:48 (update 22:52:14); the report at 22:53:25.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v19/upload-1 (Gold) | 6888458 | 24.86, rank 3/348 | 90 | 58.9 ± 5.2 | 23 of 40 | 30 of 50 | 23.87 | 25.00 ± 0.73 |
| v19/upload-2 (Gold) | 6888575 | 25.55, rank 3/348 | 90 | 63.3 ± 5.1 | 30 of 47 | 27 of 43 | 23.77 | 25.54 ± 0.74 |
| v19/upload-3 (Gold) | 6888767 | 24.86, rank 3/348 | 90 | 65.6 ± 5.0 | 33 of 45 | 26 of 45 | 23.54 | 24.78 ± 0.76 |
| v19 in Gold, three uploads | | mean 25.09, SD 0.40 | 270 | | | | | 25.12 ± 0.43 |
| v18 in Gold, three uploads | | mean 23.67, SD 0.33 | 288 | | | | 21.82-23.23 | 23.72 ± 0.42 |

The figures come from `arena_compare.py` on the registry after the three uploads (it repeats upload 3's
`checks/arena-compare.json`). Gold's logistic scale is refitted at 3.22 on the twenty-four Gold uploads (3.31 on
twenty-one), and v18's upload 3 has 92 games (54 won) with the two it played as the arena entry until 21:09; together
they move v18's pooled rating from 23.77 ± 0.43 to 23.72 ± 0.42.
- **Same code:** `cgAttribute` against the kept copy `artifacts/1653f9f9/Player.java`: SAME 90/90, 90/90 and 90/90
  (20,388, 19,015 and 19,521 turns). The marker `08ba037d` (`TRAIN 0 8 11 10 0 3 7 13`) is in all 270 games.
- **The placements:** rank 3 of 348 three times (global 129), `eligibleForPromotion` false in each. Every v19 placement
  is above every earlier Gold placement of ours (v18's 24.05 was the best); 25.55 is the new best.
- **The fields** are the strongest a version has met (the opponents' mean rating 22.87 over the 270 games, 76 % of them
  at 22 or more and 37 % at 24 or more; v18 22.01, 60 % and 24 % over its 288): opponents' medians 23.87, 23.77 and 23.54
  (28, 30 and 40 distinct players). Upload 1 met 74 games against players rated 22 or more (39 won), 41 of them at 24 or
  more (14 won), and 12 below 20 (10 won); upload 2 72 (41), 37 (17) and 9 (8); upload 3 60 (33), 21 (9) and 21 (18).
  64, 60 and 60 games reached turn 250 (21, 19 and 19 lost races, 11, 12 and 11 of them within 10 HP); 26, 30 and 30
  ended before it (8, 16 and 16 kills, a seventeenth of upload 3 at turn 250; 16, 14 and 12 deaths: 18, 16 and 13 % of
  the games).
- **The referee removed the opponent** in four games, ordinary wins: 922648959 (Maurhess, on turn 0, we were player 1)
  and 922651457 (Neumann, at turn 240, we were player 0) of upload 1; 922719249 (Neumann, at turn 70) and 922719258
  (R4N4R4M4, on turn 0) of upload 3, we player 0 in both.
- **Equal scores:** six games, all at turn 250 and all ranked for player 0: three wins as player 0 (922675135 against
  TetraktysPhi, 24:24; 922690751 against Yizhi1026, 58:58; 922707506 against NitMpez, 69:69) and three losses as player 1
  (922650289 against gpoussel_, 74:74; 922676671 and 922731591 against the Gold boss, 40:40 and 7:7). They are the
  thirty-eighth to forty-third in `docs/rules/inferred.md`; every saved battle list that holds one of them gives both
  players position 0 (42, 18, 16, 8, 22 and 11 lists).
- **The Gold boss** (agent 1886843, rated 27.43 to 27.91 at the fetches): met fifteen times, three wins (one in v18's
  five games): 922705819 and 922710212 of upload 2, won 74:58 as player 1 and 84:72 as player 0; 922726197 of upload 3,
  won 70:31 as player 0. Eleven games were lost at turn 250, two of them with equal scores as player 1 (above), the
  others by 2, 3, 4, 4, 4, 5, 12, 20 and 22 HP; in 922710367 of upload 2 our queen died at turn 52.
- **By the opponents' rating** (every game P1 counts; the rating at the fetch):

  | opponents rated | v18, three uploads: games, won | v19, three uploads: games, won |
  | --- | --- | --- |
  | below 17 | 15, 80 % | 17, 88 % |
  | 17-20 | 50, 74 % | 23, 83 % |
  | 20-22 | 49, 82 % | 22, 91 % |
  | 22-24 | 105, 54 % | 107, 68 % |
  | 24 and up | 68, 38 % | 99, 40 % |
  | all | 288: 173 won, 26 deaths, 89 lost races | 270: 169 won, 42 deaths, 59 lost races |

  v19 won 62.6 % against v18's 60.1 % against a field 0.86 rating points stronger (+0.20..+1.46). At v18's rating (23.72)
  the model expects 144.1 wins from v19's field; v19 won 169. The band it gained in is 22-24 (68 % against 54 %); every
  band is above v18's.
- **P1 after upload 1** (the report of 21:46:44): 24.86 against v18's mean 23.67, far above the early-rollback line 18.74:
  upload the candidate again.
- **P1 after upload 2** (the report of 22:22:47): mean 25.21 against 23.67, +1.54 against −M = −2.46; performance +1.54
  against −2 SE = −1.32. "Not clearly worse": by P1 **v19 is the selected version** (2026-11-16, two placements of the
  one configuration). Gold's own M was 1.70 on 14 df.
- **P1 verdict with three placements** (the report of 22:53:25; the table's figures). M is 2.46, borrowed from Bronze.
  Gold's own M is now **1.64 on 15 df** (pooled SD 0.82 from v11's pair, the threes of v12, v15, v16, v17, v18 and v19 and
  the pairs of v13 and v14; 1.74 on 13 df before), printed as context.
  - Mean: 25.09 against 23.67, +1.42 against −M = −2.46.
  - Performance: 25.12 ± 0.43 against 23.72 ± 0.42, +1.39 ± 0.60 against −2 SE = −1.20.
  - Neither rollback condition holds: v19 is the selected version. Its artifact `1653f9f9` is the rollback artifact for
    the next candidate, whose first placement rolls back early below 20.16 (25.09 − 2M; 18.74 before).
  - The gain is still below M (+1.42 is 0.58 of it), so P1's rules do not establish it; the performance difference is
    2.3 SE, the first Gold step above 2 SE since v12's, and the three placements do not overlap v18's three.
- **Ratings of identical code:** 25.00, 25.54 and 24.78, SD 0.39 against standard errors of about 0.74.
- **The proxy's forward check (PV7)** (`docs/data/exp-2026-11-16-train-near/forward.json`; `cgCounter` with v18 and v19 on
  v19's own Gold games, 266 scripts after the four referee removals): the recorded v19 less the proxy's v18 loses
  **−0.01 HP (−0.21..+0.20)** to knights on turns 0-49, against G6's reading +0.15 (−0.03..+0.32): the intervals overlap,
  **the check agrees**. On turns 0-99 +0.02 (−0.31..+0.34); the covered share of contact turns 99.97 % against 99.93 %;
  no divergence by turn 50. The proxy said nothing of this candidate before the upload and says nothing after it: the
  rule acts after its horizon.
- **Local against arena:** P2's screen (the evaluation, one arm on block 12) gave S 0.6000 against v18 and `rival1`
  +8.92 pp; the study put +0.5..+1.5 points on the candidate from the HP flows against `rival1`. The arena moved +1.42 on
  the placement means and +1.39 ± 0.60 on performance: inside the expectation, near its top.
- **What the rule did on the arena** (`docs/data/exp-2026-11-16-train-near/arena.txt` and `arena-more.txt`: the probe on
  v19's 270 games beside v18's 288, v18's answers on v19's positions; differences with a bootstrap over games):
  - v18 would command otherwise in 203 of the 270 games, on 1,426 turns (2.4 %), the first at turn 102 (the median;
    quartiles 78 and 131); in 157 games the first difference is the TRAIN line alone, in 46 the queen's command (the
    defence radius; 23 of them before turn 50). The second barracks stands in 67.8 % of the games (76.0 % of v18's);
  - from turn 100 on every release is one barracks' (4.44 a game; v18 2.75 releases of 4.27 barracks-trainings); a
    barracks-training takes 2.51 HP off the enemy queen against 1.83 (pooled over the releases), from 826 away against
    869, 64 % of the releases from below 900 (v18 56 %, with the home half of each pair behind them);
  - the enemy queen's HP to our knights from turn 100 on is 8.17 a game against 7.66 (+0.51, −1.44..+2.44), over the
    game 23.26 against 22.92: no measurable rise against a field 0.86 points stronger;
  - the lost races fall to 59 (21.9 %; 34 within 10 HP) from 89 (30.9 %; 54): −9.1 points (−16.2..−1.6); the races are
    won 128 to 59 against 127 to 89;
  - our queen's deaths rise to 42 (15.6 %) from 26 (9.0 %): +6.5 points (+1.1..+12.2). 19 of them have enemy giants (26 %
    of the games with giants, as with v18); 23 have none (11.6 % of those games against 4.1 %), and 22 of the 42 are
    against sayelr (12 of 22 games) and Nagatsuka_Akiya (10 of 22), whom v19 met 44 times against v18's 20. Against the
    twelve opponents both versions met five times or more, at v19's mix of them, v18's rates give 14.8 % deaths, 36.8 %
    lost races and 48.4 % won; v19 has 17.7 %, 27.1 % and 55.2 %: the deaths are mostly the field's, with 3 points left;
  - the defence rule builds a tower on a free site under a knight 1.00 times a game against 1.35 (the radius 700 counts
    more towers as near); the HP to knights on turns 50-99 is 1.52 against 2.10 (−0.58, −1.22..+0.07).
- **Placement speed:** 36, 26 and 25 minutes from the agents' creation to the leaderboard's last update.
- **The gap to the boss:** its rating at the fetches, 27.43 to 27.91, is 2.3 to 2.8 above v19's mean and 1.9 to 2.4
  above its best placement (v18: 3.2 to 4.3 and 2.8 to 3.9).
- **The arena entry** is agent 6888767, v19 upload 3: the selected version.
- **Files:** `replays/arena/v19/gold/upload-0{1,2,3}/{games,snapshots,checks}` (the main checkout),
  `docs/data/arena-6888458-placement-2026-11-16.json`, `docs/data/arena-6888458-games-2026-11-16.json` and the same two
  files for 6888575 and 6888767, the registry's entries; v18 upload 3's manifest re-fetched at 21:04 (92 games); the
  probes, the proxy's csv and v18's answers in `replays/study/gold-v19-2026-11-16/` (`arena.sh`, sha256 in the
  experiment's README).

## Eighteenth candidate: v20 (towers in the gaps on tighter sites), three Gold uploads and the P1 verdict (2026-11-17): v20 selected, no gain shown

The user pasted the artifact `d5f381f5` (v20, frozen on 2026-11-17 and merged into master) three times on 2026-11-17 and
reported "загрузил 3 загрузки новой версии". P2 had passed the version without recommending the upload (S 0.5299, below
0.60): an exception, as v10 to v18 were. `python -B -I tools/arena.py follow v20 --selected v19` ran in the main checkout
before each paste (logs `replays/arena/v20/gold/upload-0{1,2,3}/checks/arena.log`; the first run's lines before the
registration are in v19 upload 3's log).
- **Upload 1.** The main checkout's `build/submit/Player.java` still held v19's artifact (the folder could not be
  replaced after the freeze); the tool said so at 11:46:43 ("is v19's artifact: not v20's file"), found the kept copy
  `artifacts/d5f381f5/Player.java` by its play at 11:46:52 (it plays as v20 in 6 of 6 games, on maps that tell v20 from
  each of the 20 other versions), saved v19 upload 3 (124 games by then, 79 won) and named the copy at 11:47:42. The
  paste at 11:50:03 (agent 6891034's creation time, submission 41733741); the agent on the leaderboard at 11:50:39 (6 %
  played), registered at 11:50:44 once game 923082642 showed build `727da56d`. Complete at 12:30:54 (the leaderboard's
  update 12:29:35); the report at 12:31:29.
- **Upload 2.** The tool saved upload 1 (98 games by then, 64 won) and named the kept copy at 12:50:35; the paste at
  13:14:01, after 23 minutes of waiting (agent 6891820, submission 41734545); on the leaderboard at 13:14:43 (6 %),
  registered at 13:14:48 on game 923172622's marker. Complete at 13:56:04 (update 13:55:47); the report at 13:56:35.
- **Upload 3.** Saved upload 2 (107 games by then, 63 won; its score 25.08, still local rank 1) and named the copy at
  20:59:18; the paste at 21:00:04 (agent 6894506, submission 41738830); the old agent's battle list empty at 21:00:25;
  on the leaderboard at 21:00:47 (10 %), registered at 21:00:52 on game 923577515's marker. Complete at 21:36:07 (update
  21:34:35); the report at 21:37:06.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v20/upload-1 (Gold) | 6891034 | 23.67, rank 7/348 | 98 | 65.3 ± 4.8 | 29 of 46 | 35 of 52 | 20.95 | 23.67 ± 0.82 |
| v20/upload-2 (Gold) | 6891820 | 25.59, rank 1/348 | 107 | 58.9 ± 4.8 | 30 of 42 | 33 of 65 | 24.17 | 25.45 ± 0.77 |
| v20/upload-3 (Gold) | 6894506 | 24.38, rank 4/347 | 90 | 61.1 ± 5.1 | 34 of 49 | 21 of 41 | 23.41 | 24.44 ± 0.85 |
| v20 in Gold, three uploads | | mean 24.55, SD 0.97 | 295 | | | | | 24.57 ± 0.47 |
| v19 in Gold, three uploads | | mean 25.09, SD 0.40 | 304 | | | | 23.77-23.87 | 25.59 ± 0.45 |

The figures come from `arena_compare.py` on the registry after the three uploads (it repeats upload 3's
`checks/arena-compare.json`). The games counted are every game of each manifest: the placements' own (91, 93 and 90; 61,
60 and 55 won) and the 7 and 14 that uploads 1 and 2 played afterwards as the arena entry. Gold's logistic scale is
refitted at 3.59 on the twenty-seven Gold uploads (3.22 on twenty-four). v19's upload 3 has 124 games (79 won) with
the 34 it played as the arena entry until 11:50 on 2026-11-17; with them and the new scale v19's pooled rating is
25.59 ± 0.45 (25.12 ± 0.43 on its 270 placement games at the old scale).
- **Same code:** `cgAttribute` against the kept copy `artifacts/d5f381f5/Player.java`: SAME 91/91, 93/93 and 90/90 at the
  placements' ends (the tool; 20,300, 20,450 and 19,512 turns) and SAME 98/98 and 107/107 on the whole manifests of
  uploads 1 and 2 (21,902 and 23,882 turns); v19 upload 3's 124 games against `artifacts/1653f9f9/Player.java`: SAME
  124/124 (27,523 turns). The marker `727da56d` (`TRAIN 7 2 7 13 10 5 6 13`) is in all 295 games of v20.
- **The placements:** rank 7 of 348, **rank 1 of 348** and rank 4 of 347 (global 133, 127 and 131),
  `eligibleForPromotion` false in each. 25.59 is the best Gold placement so far (v19's 25.55 before it), and upload 2 is
  the first entry of ours to finish a placement first among the league's players; the boss was rated 27.7 to 28.4 at
  that upload's fetches. 23.67 is below each of v19's three placements and 24.38 below them too.
- **The fields** differ more than before: the opponents' mean rating is 22.35 over the 295 games (58 % of them at 22 or
  more and 37 % at 24 or more) against v19's 23.28 over its 304 (79 % and 43 %): −0.94 (−1.61..−0.30). The medians are
  20.95, 24.17 and 23.41 (64, 34 and 42 distinct players): upload 1 climbed through the weakest field since v17's first
  upload (a median of 20.45 there) and upload 2 through the strongest a Gold upload has met. Upload 1 met 33 games against players rated 22 or more (20
  won), 20 of them at 24 or more (12 won), and 33 below 20 (26 won); upload 2 80 (40), 56 (27) and 15 (13); upload 3 58
  (30), 32 (14) and 22 (18). 72, 80 and 62 games reached turn 250 (23, 33 and 26 lost races, 13, 23 and 16 of them
  within 10 HP); 26, 27 and 28 ended before it (14, 16 and 18 kills; 11, 11 and 9 deaths: 11, 10 and 10 % of the
  games; two referee removals).
- **The referee removed the opponent** in two games, on turn 0, ordinary wins: 923082661 (tomreddle; we were player 1) of
  upload 1 and 923577532 (Darkris; we were player 0) of upload 3.
- **Equal scores:** eleven games of v20, all at turn 250 and all ranked for player 0: four wins as player 0 (923095279
  against Apofils, 48:48; 923193823 and 923304932 against Yizhi1026, 56:56 and 40:40; 923207574 against 40R15T3, 70:70)
  and seven losses as player 1 (923082651 against Galrauch, 65:65; 923189995 and 923194757 against NitMpez, 90:90 and
  70:70; 923278653 against Yizhi1026, 40:40; 923577515 against Neumann, 70:70; 923584990 against yanonymous, 31:31;
  923601994 against 40R15T3, 55:55). With 922929846 of v19 upload 3's later games (Yizhi1026, 21:21, a win as player 0)
  they are the forty-fourth to fifty-fifth in `docs/rules/inferred.md`; every saved battle list that holds one of them
  finished gives both players position 0 (2, 61, 47, 37, 32, 31, 13, 2, 2, 51, 41 and 25 lists).
- **The Gold boss** (agent 1886843, rated 27.34 to 28.84 at the fetches): met 24 times, **twelve wins** (v19: three in
  fifteen). Upload 1: lost 62:85 as player 1, won 80:59 as player 0. Upload 2, seven of nine: won 62:50, 65:64, 23:14,
  88:77 and 71:63 as player 1 and 61:54 as player 0, killed its queen at turn 34 as player 0 (923199219, 40:0), lost
  56:63, and our queen died at turn 147 (923207296). Upload 3, four of thirteen: won 57:56 and 80:25 as player 1 and
  74:73 and 63:54 as player 0; nine lost at turn 250 by 1, 4, 4, 10, 15, 18, 19, 31 and 38 HP. In all 46 games against
  it, 16 won.
- **By the opponents' rating** (every game P1 counts; the rating at the fetch):

  | opponents rated | v19, three uploads: games, won | v20, three uploads: games, won |
  | --- | --- | --- |
  | below 17 | 19, 89 % | 28, 89 % |
  | 17-20 | 23, 83 % | 42, 76 % |
  | 20-22 | 22, 91 % | 54, 65 % |
  | 22-24 | 108, 69 % | 63, 59 % |
  | 24 and up | 132, 45 % | 108, 49 % |
  | all | 304: 189 won, 45 deaths, 70 lost races | 295: 182 won, 31 deaths, 82 lost races |

  v20 won 61.7 % against v19's 62.2 % against a field 0.94 rating points weaker. At v19's rating (25.59) the model
  expects 198.0 wins from v20's field; v20 won 182. It is above v19 against the players rated 24 or more and below it
  in every band from 17 to 24.
- **P1 after upload 1** (the report of 12:31:29): 23.67 against v19's mean 25.09, above the early-rollback line 20.16:
  upload the candidate again.
- **P1 after upload 2** (the report of 13:56:35): mean 24.63 against 25.09, −0.46 against −M = −2.46; performance −0.89
  against −2 SE = −1.47. "Not clearly worse": by P1 **v20 is the selected version** (2026-11-17, two placements of the
  one configuration). Gold's own M was 1.73 on 16 df.
- **P1 verdict with three placements** (the report of 21:37:06; the table's figures). M is 2.46, borrowed from Bronze.
  Gold's own M is now **1.68 on 17 df** (pooled SD 0.84 from v11's pair, the threes of v12, v15, v16, v17, v18, v19 and
  v20 and the pairs of v13 and v14; 1.64 on 15 df before), printed as context.
  - Mean: 24.55 against 25.09, −0.54 against −M = −2.46.
  - Performance: 24.57 ± 0.47 against 25.59 ± 0.45, −1.02 ± 0.65 against −2 SE = −1.30.
  - Neither rollback condition holds: v20 is the selected version. Its artifact `d5f381f5` is the rollback artifact for
    the next candidate, whose first placement rolls back early below 19.62 (24.55 − 2M; 20.16 before).
  - **The arena shows no gain and leans the other way.** Both measures are below v19's: the mean by 0.22 of M, the
    performance by 1.6 SE, the first candidate since v16 below the version it replaces on both. P1 cannot tell this
    from noise, and "not clearly worse" is all it says: at M 2.46 a candidate half a point worse passes.
  - Of the −1.02, about 0.4 is the games played after the placements, all 55 of them against one player, Yizhi1026,
    who placed new versions through the day: v19 won 20 of 34 from the earlier ones, v20 6 of 21 from the later ones,
    rated up to 29.5 at the fetch. On the placement games alone (270 and 274) the ratings are 25.26 ± 0.48 and
    24.62 ± 0.49, −0.64 ± 0.68; without any game against that player 25.16 ± 0.49 and 24.58 ± 0.50, −0.58 ± 0.70 (the
    model of `arena_compare.py` at the scale 3.59, computed apart; it gives the tool's 25.59 and 24.58 on all games).
- **Ratings of identical code:** 23.67, 25.45 and 24.44, SD 0.90 against standard errors of about 0.8; v19's three were
  25.10, 25.70 and 25.88 at this scale.
- **The proxy's forward check (PV7)** (`docs/data/exp-2026-11-17-press-towers/forward.json`; `cgCounter` with v19 and v20
  on v20's own Gold games, 293 scripts after the two referee removals): the recorded v20 less the proxy's v19 loses
  **+0.28 HP (−0.02..+0.59)** to knights on turns 0-49, against G6's reading −0.23 (−0.50..+0.04): the intervals overlap,
  so by PV7's rule **the check agrees**. They overlap by 0.07 HP and the two readings have opposite signs, 0.51 apart
  (about 2.4 standard errors of the difference); each time the version whose own games the scripts are reads the
  worse of the two. On turns 0-99 +0.37 (−0.24..+0.97); the contact turns +0.50 (+0.07..+0.93); the covered share of
  contact turns 100.00 % against 99.96 %; the opponent's script off the record by turn 50 in 4.1 % of the scripts with
  v19. On the same scripts the first contact comes with one own tower or none in 17.1 % for v20 and 17.4 % for v19.
- **Local against arena:** P2's screen (the evaluation, one arm on block 13) gave S 0.5299 against v19, `rival1`
  +1.90 pp and the flood opponent +4.59 pp; the experiment put +0.3..+0.8 points on the candidate, inferred. The arena
  moved −0.54 on the placement means and −1.02 ± 0.65 on performance (−0.64 ± 0.68 on the placement games): below the
  expectation and inside the noise of three placements. The local gain did not show. The mirror's and `rival1`'s part
  of it was the tower sites' weight, v15's lever, whose local gain did not show on the arena either (22.23 against
  v14's 22.61); the towers in the gaps alone were 0.5000 in the mirror and have not been on the arena without it.
- **What the rules did on the arena** (`docs/data/exp-2026-11-17-press-towers/arena.txt` and `arena-more.txt`: the probe
  on v20's 295 games beside v19's 304, v19's answers on v20's positions; differences with a bootstrap over games):
  - v19 would command otherwise in 232 of the 295 games, on 1,491 turns (median 6 a game), the first at turn 45 (the
    median; quartiles 21 and 66): a BUILD against a MOVE in 80 games, another MOVE in 79, a BUILD of another site in 72;
  - the gate (the opponent at four mines or more from turn 30, fewer than six own towers) is open in 148 games (50 %;
    v19 155), on 68.6 turns of each (v19 75.6). In the hold with a covered free site within 220 of her (2.9 turns a
    game; v19 4.5) v20's command is a tower on a free site on 1.62 of them and a top-up on 0.55; v19's 0.11 and 3.34.
    Towers built in the hold on a covered site with the gate open: 0.42 a game in those games against 0.11 (0.21
    against 0.06 over all games, +0.15, +0.09..+0.22);
  - own towers: 3.88 against 3.79 at turn 100 (+0.09, −0.09..+0.25) and **4.44 against 4.18 at turn 150** (+0.26,
    +0.03..+0.48); in the games with a booming opponent (four mines before turn 120: 119 games; v19 128) 3.69 against
    3.57 and 3.75 against 3.43 (+0.32, −0.02..+0.67); three towers or fewer at turn 100 in 31.4 % of the games that
    reach it against 33.9 %; the second barracks stands in 74.9 % of the games against 65.1 % (+9.8 points,
    +2.2..+16.8), as against the flood opponent locally;
  - **our queen's deaths fall to 31 (10.5 %) from 45 (14.8 %)**: −4.3 points (−9.6..+1.1). In the booming games 27 of
    119 (22.7 %) against 35 of 128 (27.3 %); without enemy giants 12 of 222 (5.4 %) against 26 of 232 (11.2 %); with
    them 19 of 73 against 19 of 72. The HP to knights over the game is 16.9 against 18.4 (−1.4, −4.9..+2.0);
  - **the races turn the other way.** 214 games reach turn 250 in each set; v20 wins 132 of them (61.7 %), v19 144
    (67.3 %). Of the close ones (the final HP within 5) v20 wins 25 and loses 37, v19 wins 51 and loses 27; the lost
    races are 82 (27.8 %; 52 within 10 HP) against 70 (23.0 %; 37): +4.8 points (−2.4..+11.6);
  - against the nine opponents both versions met five times or more (155 games of v20, 216 of v19), at v20's mix of
    them, v19's rates give 51.1 % won, 31.2 % lost races and 17.7 % deaths; v20 has 51.6 %, 34.2 % and 14.2 %: the same
    wins, with deaths turned into lost races;
  - against the rest of the field v20 has 140 games against 95 players (rated 19.13 on average) and wins 72.9 % (29
    lost races, 9 deaths); v19 88 games against 58 players (19.16) and 81.8 % (10 lost races, 6 deaths). 18 of the 29
    lost races are upload 1's and 17 were lost by 5 HP or less (v19: 4 of its 10), three of them equal scores as
    player 1: mostly games where neither queen loses HP after the first wave. Nothing in the probe or the proxy ties them to the rules (the
    first wave reads the same on the same scripts); they are where the gain was expected least and where the result
    was lost;
  - **enemy towers.** Our queen lost HP to enemy towers in 9 games (161 HP) against v19's 12 (92 HP). In four of v20's
    races she stood at an own tower inside an enemy tower's range for 14 to 41 turns (53, 34, 27 and 23 HP: 923206262
    against NitMpez, 923085672 against Vingte, 923098345 against Magus, 923580059 against Inferno_dragon), and four
    races were lost by less than the towers took (v19: one; its own case is 922700771, 41 HP in 25 turns and a death).
    v19 answers the same there: in 923085672 and 923098345 its only other command is the tower's site at turn 18 or
    17, in the other two it differs on 7 and 5 turns of 250. No rule of either version moves the queen out of an
    enemy tower's range while she tops up or waits.
- **Placement speed:** 40, 42 and 35 minutes from the agents' creation to the leaderboard's last update.
- **The gap to the boss:** its rating at the fetches, 27.34 to 28.84, is 2.8 to 4.3 above v20's mean and 1.8 to 3.3
  above its best placement (v19: 2.3 to 2.8 and 1.9 to 2.4, against a boss rated 27.43 to 27.91).
- **The arena entry** is agent 6894506, v20 upload 3: the selected version.
- **Files:** `replays/arena/v20/gold/upload-0{1,2,3}/{games,snapshots,checks}` (the main checkout),
  `docs/data/arena-6891034-placement-2026-11-17.json`, `docs/data/arena-6891034-games-2026-11-17.json` and the same two
  files for 6891820 and 6894506, the registry's entries; v19 upload 3's manifest re-fetched at 11:46 (124 games); the
  probes, the proxy's csv, v19's answers and the code checks in `replays/study/gold-v20-2026-11-17/` (`arena.sh`, sha256
  in the experiment's README).

## Nineteenth candidate: v21 (towers before the second mine against an early barracks), five Gold uploads, the first cut short, and the P1 verdict (2026-11-18): v21 selected

The user pasted the artifact `51884f98` (v21, frozen on 2026-11-18 and merged into master) five times on 2026-11-18 and
reported "сделал несколько загрузок": the second paste followed the first by mistake after 82 seconds, so the first
upload has 11 games and no placement, and the other four are whole placements. P2 had passed the version as a targeted
fix, which needs no upload of its own; the upload was the user's decision. `python -B -I tools/arena.py follow v21
--selected v20` ran in the main checkout (logs `replays/arena/v21/gold/upload-0{1,2,3,4,5}/checks/arena.log`; the first
run's lines before the registration are in v20 upload 3's log).
- **Upload 1, cut short.** At 02:58:05 the tool found the main checkout's `build/submit/Player.java` playing as v21 in
  6 of 6 games and warned that those games do not tell v21 from v20 (expected: no mirror game differs); it saved v20
  upload 3 (90 games) and named the file at 02:58:11. The paste at 02:59:22 (agent 6895675's creation time, submission
  41741068), registered at 03:00:06 once game 923891095 showed build `d8e9656f`. At 03:00:09 the placement stood at
  11 %, score 21.6, rank 16 of 347, with 11 of its 12 battles finished and won. The second paste at 03:00:44 replaced
  the agent; the twelfth battle never finished.
- **Upload 2.** The paste at 03:00:44 (agent 6895677, submission 41741073). The command was interrupted at 03:02:32 and
  resumed, saw the new agent at 03:02:37, saved what was left of upload 1 and registered upload 2 at 03:02:43 on game
  923891385's marker (13 % played). Complete at 03:25:51 (the leaderboard's update 03:24:51); the report at 03:26:22.
- **Upload 3.** The tool saved upload 2 and named the kept copy `artifacts/51884f98/Player.java` at 10:17:41; the paste
  at 10:17:49 (agent 6900444, submission 41744961); registered at 10:18:31 on game 924270448's marker (2 %). Complete
  at 12:45:00 (update 12:44:14), 2 h 26 min after the paste; the report at 12:46:01.
- **Upload 4.** Saved upload 3 and named the copy at 13:26:49; the paste at 13:26:59 (agent 6903075, submission
  41748231); registered at 13:27:18 on game 924502925's marker (0 %). Complete at 14:21:42 (update 14:20:51); the
  report at 14:22:26.
- **Upload 5.** Saved upload 4 and named the copy at 14:22:54; the paste at 14:23:04 (agent 6903833, submission
  41748988); registered at 14:23:44 on game 924570294's marker (10 %). Complete at 14:57:51 (update 14:57:13); the
  report at 14:58:39.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v21/upload-1 (Gold) | 6895675 | cut short at 11 % | 11 | 100 | 4 of 4 | 7 of 7 | 17.34 | (11 wins) |
| v21/upload-2 (Gold) | 6895677 | 24.78, rank 2/347 | 90 | 64.4 ± 5.0 | 28 of 44 | 30 of 46 | 22.93 | 24.75 ± 0.82 |
| v21/upload-3 (Gold) | 6900444 | 26.09, rank 1/347 | 90 | 65.6 ± 5.0 | 30 of 46 | 29 of 44 | 24.48 | 26.36 ± 0.82 |
| v21/upload-4 (Gold) | 6903075 | 25.16, rank 2/347 | 90 | 60.0 ± 5.2 | 28 of 48 | 26 of 42 | 24.62 | 25.69 ± 0.80 |
| v21/upload-5 (Gold) | 6903833 | 26.03, rank 2/347 | 90 | 70.0 ± 4.8 | 27 of 43 | 36 of 47 | 23.03 | 26.13 ± 0.86 |
| v21 in Gold, four placements | | mean 25.52, SD 0.65 | 371 | | | | | 25.80 ± 0.41 |
| v20 in Gold, three uploads | | mean 24.55, SD 0.97 | 295 | | | | 20.95-24.17 | 24.56 ± 0.47 |
| v19 in Gold, three uploads | | mean 25.09, SD 0.40 | 304 | | | | 23.77-23.87 | 25.58 ± 0.44 |

The figures come from `arena_compare.py` on the registry after the five uploads. The tool's own reports said "pending:
wait for the placement (v21/upload-1 has no placement score yet)" after every placement: an upload replaced before its
placement ended was read as one still placing. It is read as cut short now (Procedure, item 11): no score, not waited
for, its games in the ratings; with that the same registry gives this table and the verdict below. The games counted
are every game of each manifest: the four placements' 90 each (58, 59, 54 and 63 won) and upload 1's 11; no manifest
holds a game played after a placement. Gold's logistic scale is refitted at 3.56 on the thirty-two Gold uploads (3.59
on twenty-seven); at it v20's pooled rating is 24.56 ± 0.47 and v19's 25.58 ± 0.44.
- **Same code:** `cgAttribute` against the kept copy `artifacts/51884f98/Player.java`: SAME 90/90 at each placement's
  end (the tool; 20,607, 20,880, 20,578 and 20,376 turns) and SAME 11/11 on upload 1's games (2,167 turns; run apart,
  the tool attributes a placement when it ends). The marker `d8e9656f` (`TRAIN 13 8 14 9 6 5 6 15`) is in all 371 games.
- **The placements:** rank 2 of 347, **rank 1 of 347**, rank 2 and rank 2 (global 129, 128, 129 and 129),
  `eligibleForPromotion` false in each. **26.09 is the best Gold placement so far** (v20's 25.59 before it) and 26.03
  the second best; all four are above v20's mean, and three of the four above v19's.
- **The fields:** the opponents' mean rating is 23.05 over the 360 placement games against v20's 22.35 over its 295
  (+0.70, +0.13..+1.28); the medians are 22.93, 24.48, 24.62 and 23.03. The arena was thin that day: uploads 3 and 4
  met 21 and 20 distinct players (uploads 2 and 5: 40 and 38), and seven opponents gave 239 of the 360 games
  (ChuOkupai 42, Nagatsuka_Akiya 40, NitMpez 39, 40R15T3 38, YALOKGAR 29, the Gold boss 27, sayelr 24). Upload 2 met 54
  games against players rated 22 or more (30 won), 22 of them at 24 or more (12 won), and 14 below 20 (13 won); upload
  3 77 (47), 59 (35) and 11 (11); upload 4 78 (42), 61 (30) and 8 (8); upload 5 60 (38), 33 (20) and 14 (13). 67, 73,
  68 and 62 games reached turn 250 (17, 20, 23 and 14 lost races, 9, 12, 13 and 9 of them within 10 HP); 23, 17, 22
  and 28 ended before it (8, 5, 9 and 14 kills; 15, 11, 13 and 13 deaths: 17, 12, 14 and 14 % of the games; two
  referee removals).
- **The referee removed the opponent** in four games, ordinary wins: 923891097 (dbdr, after 165 turns) and 923891104
  (_Azke, on the first turn) of upload 1, 924270457 (Rexou, on the first turn; we were player 1) of upload 3 and
  924570306 (tobakudan, after 46 turns) of upload 5; we were player 0 in the other three.
- **Equal scores:** thirteen games of v21, all at turn 250 and all ranked for player 0: six wins as player 0
  (923895120, 924429765, 924529140 and 924584022 against NitMpez, 60:60, 65:65, 92:92 and 60:60; 924567163 against
  YALOKGAR, 42:42; 924591763 against the Gold boss, 70:70) and seven losses as player 1 (923895685, 924297937,
  924512500, 924528047 and 924605226 against NitMpez, 50:50, 55:55, 94:94, 82:82 and 29:29; 923895461 against 40R15T3,
  61:61; 924299872 against ChuOkupai, 41:41). They are the fifty-sixth to sixty-eighth in `docs/rules/inferred.md`;
  every saved battle list that holds one of them finished gives both players position 0 (12, 10, 9, 179, 178, 44, 65,
  47, 46, 5, 34, 26 and 14 lists, in the order of the game ids). Nine of the thirteen are against NitMpez.
- **The Gold boss** (agent 1886843, rated 27.28 to 27.73 at the fetches): met 27 times, **thirteen wins** (v20: twelve
  in 24). Upload 2, two of four: won 88:17 as player 0 and 30:28 as player 1, lost 14:38 and 19:48. Upload 3, three of
  six: won 50:43 and 35:9 as player 0 and 52:51 as player 1; lost 54:55 and 1:27, and our queen died at turn 188
  (924300716). Upload 4, four of eleven: won 95:88 as player 1 and 28:23, 85:53 and 84:82 as player 0; seven lost at
  turn 250 by 2, 2, 6, 15, 20, 20 and 26 HP. Upload 5, four of six: won the equal score 70:70 and 34:23 as player 0
  and 49:45 and 76:65 as player 1; lost 38:46, and our queen died at turn 191 (924611815). In all 73 games against it,
  29 won.
- **By the opponents' rating** (the rating at the fetch; v21's four whole placements):

  | opponents rated | v20, three uploads: games, won | v21, four placements: games, won |
  | --- | --- | --- |
  | below 17 | 28, 89 % | 19, 100 % |
  | 17-20 | 42, 76 % | 28, 93 % |
  | 20-22 | 54, 65 % | 44, 73 % |
  | 22-24 | 63, 59 % | 94, 64 % |
  | 24 and up | 108, 49 % | 175, 55 % |
  | all | 295: 182 won, 31 deaths, 82 lost races | 360: 234 won, 52 deaths, 74 lost races |

  v21 won 65.0 % against v20's 61.7 % against a field 0.70 rating points stronger. At v20's rating (24.56) the model
  expects 208.5 wins from v21's field; v21 won 234. It is above v20 in every band.
- **P1 verdict with four placements.** M is 2.46, borrowed from Bronze. Gold's own M is now **1.63 on 20 df** (pooled
  SD 0.82 from v11's pair, the threes of v12 and v15 to v20, the pairs of v13 and v14 and v21's four; 1.68 on 17 df
  before), printed as context.
  - Mean: 25.52 against 24.55, +0.97 against −M = −2.46.
  - Performance: 25.80 ± 0.41 against 24.56 ± 0.47, +1.23 ± 0.62 against −2 SE = −1.24; on the four whole placements
    alone 25.74 ± 0.41, +1.18 ± 0.62 (the same model, computed apart in `arena.py`).
  - Neither rollback condition holds: **v21 is the selected version** (2026-11-18). Its artifact `51884f98` is the
    rollback artifact for the next candidate, whose first placement rolls back early below 20.59 (25.52 − 2M; 19.62
    before).
  - Both measures are the highest a version has had in Gold (v19: 25.09 and 25.58 ± 0.44).
  - **The difference to v20 is not the rule's.** v20 would print the same commands in 363 of the 371 games (below), so
    the two versions' seven placements are seven placements of nearly one play: 23.67, 25.59, 24.38, 24.78, 26.09,
    25.16 and 26.03, mean 25.10, SD 0.89 — v19's mean. The +0.97 between v20's three and v21's four is that sample's
    spread: the fields (v20 lost 18 of its 28 games to Yizhi1026, whom v21 did not meet) and chance. The rule's own
    part comes from its 8 games, 7 won where v20 won 9 of its 29 such games: about 4.5 wins of 360, some +0.2 rating
    points.
- **Ratings of identical code:** 24.75, 26.36, 25.69 and 26.13, SD 0.71 against standard errors of about 0.8; v20's
  three are 23.65, 25.44 and 24.43 at this scale.
- **The proxy's forward check (PV7)** (`docs/data/exp-2026-11-18-rush-towers/forward.json`; `cgCounter` with v20 and v21
  on v21's own Gold games, 367 scripts after the four referee removals): the recorded v21 less the proxy's v20 loses
  **−0.12 HP (−0.22..−0.01)** to knights on turns 0-49, against G6's reading −0.44 (−0.67..−0.21): the intervals overlap,
  so by PV7's rule **the check agrees**. They overlap by 0.01 HP. The sign is the same and the size follows the share
  of the games the rule acts in: 8 of 367 scripts here (2.2 %) against 29 of 293 on v20's (9.9 %). In such a game the
  two agree: the proxy read 5.28 → 0.79 HP on turns 0-49 on v20's 29 scripts, and v21's 8 games lost 0.25. On turns
  0-99 −0.13 (−0.24..−0.02); the contact turns +0.07 (−0.02..+0.17); the covered share of contact turns 99.99 % in
  both; the opponent's script off the record by turn 50 in 1.1 % of the scripts with v20.
- **Local against arena:** P2 passed the candidate as a targeted fix (no map of the mirror changed, `rush6` +7.19 pp
  on the block, G6 −0.44 HP on v20's scripts), and the experiment put about +0.3 points on it, inferred from v20's 26
  games against a barracks built on turn 0 or 1. On v21's day that opening came in 6 games, so the rule's part is
  about +0.2 points at most; where it acted it did what the local games and the proxy had shown.
- **What the rule did on the arena** (`docs/data/exp-2026-11-18-rush-towers/arena.txt`: the probe on v21's games beside
  v20's 295, v20's answers on v21's positions; differences with a bootstrap over games):
  - v20 would command otherwise in 8 of the 371 games, each time the same way: on a turn from 1 to 5 v21 builds its
    knight barracks where v20 builds the second mine. Six of the eight opponents built their barracks on turn 0 or 1
    and two on turns 2-5 (the 29 scripts the arm changes on v20's games: 26 and 3);
  - **in the 8 games: 7 won** (v20 won 9 of its 29, 31 %: +56 points, +23..+79); no HP lost to knights on turns 0-24
    (v20: 4.55) and 0.25 on turns 25-49; two own towers at the first contact in 8 of 8 (one or none in 25 of v20's 29); the
    second tower at turn 15.6 (21.5); our first release at turn 4.2 (9.2). The opponents: Neumann 2 of 2, gpoussel_,
    _proton, Dje54, Redstrike and NitMpez 1 of 1, daaskare 0 of 1 (a race lost by 6-10 HP); v20's 29: Yizhi1026 1 of
    11, gpoussel_ 3 of 5, Neumann 0 of 3;
  - **the price**: the second mine at turn 31.5 (v20: 3.9). It waits for the two towers, which stand at turn 15.6, and
    then for the first waves to pass while the queen holds at her towers. Gold by turn 50 118 against 179 and by turn
    100 326 against 369; 2.25 releases before turn 50 against 3.17. Over the game the gold is level (775 against
    773);
  - the knight barracks of turns 2-5 the rule does not answer, because it stands after our second mine: 43 games,
    39 of them NitMpez's; 29 won and 14 lost races, 12 of them within 5 HP. Those games lose 0.8 HP to knights before
    turn 50 and deal 0.5: a point or the seat decides them (nine of v21's thirteen equal scores);
  - over all games the first contact comes with one own tower or none in 7.5 % of the games against v20's 16.9 % (−9.4
    points, −14.5..−4.6) and 0.12 HP is lost on turns 0-24 against 0.70: the opening was rarer (a barracks on turn 0
    or 1 in 6 games against 26), and where it came the rule answered it;
  - **the same play on another day**: of the close races (the final HP within 5) v21 wins 51 and loses 27; v20 had 25
    and 37 and v19 51 and 27. The turn of the close races in v20's uploads did not repeat with the same commands in
    352 of the 360 games;
  - our queen's deaths: 52 (14.4 %) against 31 (10.5 %), +3.9 points (−1.0..+9.1). 20 of them are one opponent's,
    Nagatsuka_Akiya (40 games, 17 won; v20: 19 games, 11 won, 6 deaths); 34 came with enemy giants (117 such games;
    v20: 19 of 73) and 48 against a booming opponent;
  - against the nine opponents both versions met five times or more (262 games of v21, 135 of v20), at v21's mix of
    them, v20's rates give 55.9 % won, 30.1 % lost races and 14.0 % deaths; v21 has 58.8 %, 24.4 % and 16.8 %. Against
    the rest of the field v21 has 98 games against 73 players (rated 18.97) and wins 81.6 %; v20 160 games against 95
    players (20.31) and 66.9 %;
  - enemy towers: our queen lost HP to them in 11 games (58 HP in all; v20: 9 games, 161 HP); four lost races among
    them, each lost by less than the towers took.
- **Placement speed:** 24, 146, 54 and 34 minutes from the agents' creation to the leaderboard's last update.
- **The gap to the boss:** its rating at the fetches, 27.28 to 27.73, is 1.8 to 2.2 above v21's mean and 1.2 to 1.6
  above its best placement (v20: 2.8 to 4.3 and 1.8 to 3.3, against a boss rated 27.34 to 28.84).
- **The arena entry** is agent 6903833, v21 upload 5: the selected version.
- **Files:** `replays/arena/v21/gold/upload-0{1,2,3,4,5}/{games,snapshots,checks}` (the main checkout),
  `docs/data/arena-6895675-placement-2026-11-18.json`, `docs/data/arena-6895675-games-2026-11-18.json` and the same two
  files for 6895677, 6900444, 6903075 and 6903833, the registry's entries; v20 upload 3's manifest re-fetched at 02:58
  (90 games, unchanged); the probe, the proxy's csv, v20's answers and the code check of upload 1 in
  `replays/study/gold-v21-2026-11-18/` (`arena.sh`, sha256 in the experiment's README).

## Twentieth candidate: v22 (archers against the enemy's giants), three Gold uploads and the P1 verdict (2026-11-19): v22 selected, no gain shown

The user pasted the artifact `46c7de78` (v22, frozen on 2026-11-19 and merged into master) three times on 2026-11-19 and
reported "Есть 3 загрузки". P2 had passed the version as a targeted fix, which needs no upload of its own; the upload
was the user's decision. `python -B -I tools/arena.py follow v22 --selected v21` ran in the main checkout before each
paste (logs `replays/arena/v22/gold/upload-0{1,2,3}/checks/arena.log`; the first run's lines before the registration are
in v21 upload 5's log).
- **Upload 1.** At 02:29:24 the tool found the main checkout's `build/submit/Player.java` playing as v22 in 6 of 6 games
  and warned that those games do not tell v22 from v20 and v21 (expected: no mirror game differs); it saved v21 upload
  5 (90 games, 63 won: none played after its placement) and named the file at 02:29:32. The paste at 02:30:36 (agent
  6906593's creation time, submission 41754001); the old agent's battle list empty at 02:30:40; on the leaderboard at
  02:31:02 (1 % played), registered at 02:31:08 once game 925177647 showed build `6bceaef2`. Complete at 02:55:14 (the
  leaderboard's update 02:54:40); the report at 02:56:02.
- **Upload 2.** The tool saved upload 1 (90 games, 50 won) and named the kept copy `artifacts/46c7de78/Player.java` at
  03:00:34; the paste at 03:00:37 (agent 6906628, submission 41754098); on the leaderboard at 03:00:56 (0 %),
  registered at 03:01:02 on game 925183849's marker. Complete at 03:25:08 (update 03:23:48); the report at 03:25:54.
- **Upload 3.** Saved upload 2 (90 games, 62 won) and named the copy at 08:38:37; the paste at 08:38:41 (agent 6908887,
  submission 41757311); on the leaderboard at 08:39:00 (0 %), registered at 08:39:05 on game 925416176's marker.
  Complete at 09:14:11 (update 09:13:14); the report at 09:15:10.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v22/upload-1 (Gold) | 6906593 | 23.41, rank 7/347 | 90 | 55.6 ± 5.2 | 26 of 41 | 24 of 49 | 22.88 | 23.95 ± 0.82 |
| v22/upload-2 (Gold) | 6906628 | 25.65, rank 2/347 | 90 | 68.9 ± 4.9 | 38 of 49 | 24 of 41 | 23.04 | 25.62 ± 0.88 |
| v22/upload-3 (Gold) | 6908887 | 22.93, rank 9/347 | 90 | 54.4 ± 5.2 | 27 of 46 | 22 of 44 | 22.84 | 23.13 ± 0.82 |
| v22 in Gold, three uploads | | mean 24.00, SD 1.45 | 270 | | | | | 24.20 ± 0.48 |
| v21 in Gold, four placements | | mean 25.52, SD 0.65 | 371 | | | | 22.93-24.62 | 25.86 ± 0.42 |
| v20 in Gold, three uploads | | mean 24.55, SD 0.97 | 295 | | | | 20.95-24.17 | 24.61 ± 0.48 |

The figures come from `arena_compare.py` on the registry after the three uploads (it repeats upload 3's
`checks/arena-compare.json`). The games counted are every game of each manifest: the three placements' 90 each (50, 62
and 49 won); no manifest holds a game played after a placement (v21 upload 5's was fetched again before the first
paste: the same 90 games). Gold's logistic scale is refitted at 3.67 on the thirty-five Gold uploads (3.56 on
thirty-two); at it v21's pooled rating is 25.86 ± 0.42, v20's 24.61 ± 0.48 and v19's 25.62 ± 0.46.
- **Same code:** `cgAttribute` against the kept copy `artifacts/46c7de78/Player.java`: SAME 90/90 at each placement's
  end (the tool; 19,434, 20,364 and 19,022 turns). The marker `6bceaef2` (`TRAIN 6 11 12 14 10 14 15 2`) is in all 270
  games.
- **The placements:** rank 7 of 347, rank 2 of 347 and rank 9 of 347 (global 134, 129 and 136), `eligibleForPromotion`
  false in each. 25.65 is the third best Gold placement so far (v21's 26.09 and 26.03 before it); 23.41 and 22.93 are
  below each of v21's four placements and each of v20's three, and 22.93 is the lowest since v17's 22.84.
- **The fields:** the opponents' mean rating is 22.33 over the 270 games against v21's 23.05 over its 360 placement
  games (−0.72, −1.30..−0.17); the medians are 22.88, 23.04 and 22.84 (30, 40 and 40 distinct players, 78 in all).
  Thirteen opponents gave 194 of the 270 games (PACO_SponQy 24, 40R15T3 20, Nagatsuka_Akiya 18, sayelr 18, the Gold
  boss 17, NitMpez 17, ChuOkupai 16, YALOKGAR 16, TetraktysPhi 13, Petras 10, Temba 10, yoyo_305 9, IFleeXyZz 6).
  Upload 1 met 66 games against players rated 22 or more (30 won), 30 of them at 24 or more (13 won), and 8 below 20
  (8 won); upload 2 57 (37), 27 (18) and 21 (17); upload 3 62 (28), 24 (11) and 18 (14). 59, 66 and 61 games reached
  turn 250 (20, 20 and 27 lost races, 14, 12 and 13 of them within 10 HP); 31, 24 and 29 ended before it (10, 16 and
  13 kills; 20, 8 and 14 deaths: 22, 9 and 16 % of the games; three referee removals).
- **The referee removed the opponent** in three games, each on the first turn, ordinary wins: 925177656 (Maurhess; we
  were player 1) of upload 1 and 925416185 (jfaixo) and 925416186 (amurushkin) of upload 3, where we were player 0.
- **Equal scores:** seven games of v22, all at turn 250 and all ranked for player 0: two wins as player 0 (925177973
  and 925187802 against NitMpez, 45:45 and 90:90) and five losses as player 1 (925181260 against 40R15T3, 80:80;
  925184614 against Donrico79, 25:25; 925185719 against Neumann, 90:90; 925416182 against jft63, 65:65; 925433145
  against sayelr, 30:30). They are the sixty-ninth to seventy-fifth in `docs/rules/inferred.md`; every saved battle list
  that holds one of them finished gives both players position 0 (34, 16, 29, 22, 11, 50 and 31 lists, in the order of
  the game ids).
- **The Gold boss** (agent 1886843, rated 27.38 to 27.87 at the fetches): met 17 times, **seven wins** (v21: thirteen
  in 27). Upload 1, two of eight: won 43:30 and 28:20 as player 0; lost 50:55, 25:30 and 59:65 as player 1 and 72:85
  and 95:99 as player 0, and our queen died at turn 121 (925181736). Upload 2, three of five: won 85:81 and 19:2 as
  player 1 and 64:51 as player 0; lost 88:95 and 48:66 as player 1. Upload 3, two of four: won 15:2 as player 1 and
  25:4 as player 0; lost 42:61 and 71:85 as player 0. In all 90 games against it, 36 won.
- **By the opponents' rating** (the rating at the fetch; v21's four whole placements):

  | opponents rated | v21, four placements: games, won | v22, three uploads: games, won |
  | --- | --- | --- |
  | below 17 | 19, 100 % | 14, 93 % |
  | 17-20 | 28, 93 % | 33, 79 % |
  | 20-22 | 44, 73 % | 38, 71 % |
  | 22-24 | 94, 64 % | 104, 51 % |
  | 24 and up | 175, 55 % | 81, 52 % |
  | all | 360: 234 won, 52 deaths, 74 lost races | 270: 161 won, 42 deaths, 67 lost races |

  v22 won 59.6 % against v21's 65.0 % against a field 0.72 rating points weaker. At v21's rating (25.86) the model
  expects 186.1 wins from v22's field; v22 won 161. It is below v21 in every band, most at 22-24 (29 deaths in 104
  games there against 17 in 94).
- **P1 after upload 1** (the report of 02:56:02): 23.41 against v21's mean 25.52, above the early-rollback line 20.59:
  upload the candidate again.
- **P1 after upload 2** (the report of 03:25:54): mean 24.53 against 25.52, −0.98 against −M = −2.46; performance −1.11
  against −2 SE = −1.44. "Not clearly worse": by P1 **v22 is the selected version** (2026-11-19, two placements of the
  one configuration). Gold's own M was 1.73 on 21 df.
- **P1 verdict with three placements** (the report of 09:15:10; the table's figures). M is 2.46, borrowed from Bronze.
  Gold's own M is now **1.78 on 22 df** (pooled SD 0.89 from v11's pair, the threes of v12, v15 to v20 and v22, the
  pairs of v13 and v14 and v21's four; 1.63 on 20 df before), printed as context.
  - Mean: 24.00 against 25.52, −1.52 against −M = −2.46.
  - Performance: 24.20 ± 0.48 against 25.86 ± 0.42, −1.66 ± 0.64 against −2 SE = −1.28: this one of the two rollback
    conditions holds.
  - P1 rolls back when both hold, and the mean is inside M: v22 stays the selected version. Its artifact `46c7de78`
    is the rollback artifact for the next candidate, whose first placement rolls back early below 19.07 (24.00 − 2M;
    20.59 before).
  - **The arena shows no gain and leans the other way, further than for any candidate before.** Both measures are
    below v21's: the mean by 0.62 of M, the performance by 2.6 SE. By Gold's own pooled SD the placement means differ
    by −1.52 ± 0.68 (t −2.23 on 22 df, two-sided p 0.036); against the seven placements of the play v22 was added to
    (v20's and v21's, mean 25.10) by −1.10 ± 0.62 (p 0.087). As one rating the play's 637 games give 25.56 ± 0.32 and
    v22's 270 give 24.20 ± 0.48: −1.36 ± 0.58.
  - **As far as the games can tell, the difference is not the rule's.** v21 would print the same commands in 181 of
    the 270 games, and there v22's rating is 24.72 ± 0.61 against 26.06 ± 0.41 for the play's games without a giant
    barracks: −1.33 ± 0.74 with the same commands, the day's field and chance. In the 89 games where the rule acted
    it is 23.30 ± 0.79 against 24.72 ± 0.53 for the play's games with a giant barracks: −1.41 ± 0.95. The rule's own
    part is the difference of the two, **−0.08 ± 1.21 rating points in its games, −0.03 ± 0.40 over all games**. The
    day is in the opponents met five times or more by both: the games without a giant barracks against them were
    won 58 times of 110 where the play's rates at v22's mix expect 70.3 (TetraktysPhi 4 of 13 for the play's 10 of
    13, 40R15T3 8 of 20 for 29 of 54), and those with one 42 times of 84 for an expected 46.3.
  - What P1 leaves open is the user's: returning to v21 is another upload of `51884f98`, which P1 does not ask for.
- **Ratings of identical code:** 23.95, 25.62 and 23.13, SD 1.27 against standard errors of about 0.84; v21's four are
  24.81, 26.42, 25.73 and 26.22 at this scale.
- **The proxy's forward check (PV7)** (`docs/data/exp-2026-11-18-archers/forward.json`; `cgCounter` with v21 and v22 on
  v22's own Gold games, 267 scripts after the three referee removals): the recorded v22 less the proxy's v21 loses
  **+0.000 HP (+0.000..+0.000)** to knights on turns 0-49, against G6's reading +0.005 (−0.005..+0.016): the intervals
  overlap, so by PV7's rule **the check agrees**. Nothing differs before turn 50 in any script: the rule's first
  command differs at turn 69 (the median), and in the ten games where it differs before turn 50 the HP is the same. On
  turns 0-99 −0.03 (−0.20..+0.14); the contact turns +0.17 (−0.04..+0.37); the covered share of contact turns 99.98 %
  against 100.00 %; v21's lines differ from the record in 89 scripts, and the opponent's script is off the record by
  turn 50 in none of them (by turn 75 in 4.1 %). The check says what G6 said, that the opening is untouched; neither
  judges this rule.
- **Local against arena:** P2 passed the candidate as a targeted fix (no map of the mirror changed; beside the gates
  the giant boomer `gboom` +6.26 pp and `rival1` +1.12 pp on the block), and the experiment put +0.1..+0.3 points on
  it, inferred. The arena moved −1.52 on the placement means and −1.66 ± 0.64 on performance, and the rule's own part
  of that, by the split above, is −0.03 ± 0.40: neither the expected gain nor a loss is resolved. What the local games
  did show beforehand is the regime the arena turned out to be: against the giant boomer with four giants at most the
  gain was +1.0 pp (−1.4..+3.4) and with no limit +0.6 pp, and the Gold players train more giants against the archers
  (below). `gboom`, capped at two giants, flattered the answer.
- **What the rule did on the arena** (`docs/data/exp-2026-11-18-archers/arena.txt`: the probe on v22's games beside the
  play's 637, v21's answers on v22's positions; differences with a bootstrap over games):
  - v21 would command otherwise in 89 of the 270 games (33.0 %), the first time at turn 69 (the median; quartiles 58
    and 79): the archer barracks where v21 builds a tower (38 games), walks on (13) or builds a mine (5), or the TRAIN
    line alone (24 games: the gold kept for the archers). An enemy giant barracks stood in 91 games; in two of them no
    command differs, and in three it trained no giant;
  - **the archers come as in the local games**: an archer barracks in every one of the 88 giant games, 6 / 12 / 22
    turns after the giant barracks (at turn 66 / 78 / 96); archers trained in 85 of them, 1.87 releases a game; the
    first archers' training starts 1 / 7 / 13 turns after the first giant's (the probe against `gboom`: 1 / 5 / 12);
    our gold at that moment is 88 against the play's 42 (100 or more in 38 of the 88 games, in none of the play's
    190);
  - **a giant does less**: 27.7 turns on the board for the play's 40.2, and 1.24 own towers lost a giant for 1.90;
  - **and the opponents train more of them**: 2.74 giants a giant game against 2.08; three giants or more in 50 % of
    the giant games against 28 %; the second giant's training 43 turns after the first (the median) against 64.
    Every giant user did so: Nagatsuka_Akiya 2.53 a game against 1.83, ChuOkupai 3.00 against 2.28, yoyo_305 2.67
    against 2.26, YALOKGAR 2.60 against 1.54, PACO_SponQy 2.16 against 1.94, Temba 3.40 against 2.50, IFleeXyZz 3.33
    against 1.83. So the own towers lost a giant game are 3.41 against 3.96, and in a game with a giant barracks
    3.37 against 3.56 (−0.19, −0.90..+0.59);
  - **the price is larger than the local one**: our knight releases are 6.85 a game with a giant barracks against
    9.65 (−2.80, −3.41..−2.20; the probe against `gboom`: −1.6), 2.44 against 4.25 from turn 100 on; the enemy queen's
    HP to our knights from turn 100 on 8.0 against 11.4 (−3.4, −6.0..−0.6); the opponent's income at turn 100 8.6
    against 6.0 (+2.6, +1.7..+3.5) and its gold over the game 1,415 against 1,181 (+233, +111..+362); its knight
    releases from turn 100 on 8.3 against 6.7 (+1.6, +0.4..+2.9);
  - **our queen's deaths do not fall**: 30 in the 89 games (33.7 %) against 53 in 211 (25.1 %), +8.6 points
    (−2.6..+19.8); the HP to knights on turns 150-199 11.1 against 7.4 (+3.7, −0.9..+8.8). Won 44 of 89 (49.4 %)
    against 122 of 211 (57.8 %): −8.4 points (−20.6..+4.1) against opponents rated the same (23.39 and 23.38); kills
    14 (15.7 %) against 37 (17.5 %);
  - **fewer towers lost no longer means a game won**: with no tower lost to giants v22 wins 77 % of 13 games (the
    play 93 % of 14), with one or two 63 % of 27 (83 % of 46), with three or four 48 % of 27 (52 % of 65), with five
    or more 14 % of 21 (31 % of 65). The archers move games up that table (45 % of the giant games lose two towers
    or fewer against 32 %) and each row wins less: the towers lost were a marker of who was winning as much as its
    cause, and the knights that paid for the archers were part of what won those games;
  - by the archers' start: within 5 turns of the first giant's training 37 games, 54.1 % won, 2.73 towers lost; 6 to
    15 turns after it 30 games, 46.7 %, 3.97; later 18 games, 38.9 %, 4.06;
  - against the giant users, the games with a giant barracks (the play | v22): Nagatsuka_Akiya 26 of 52 | 8 of 17,
    ChuOkupai 29 of 46 | 9 of 13, yoyo_305 15 of 23 | 2 of 9, YALOKGAR 13 of 26 | 6 of 10, PACO_SponQy 9 of 16 | 8 of
    19, Temba 3 of 6 | 6 of 10, IFleeXyZz 3 of 6 | 3 of 6;
  - **the games the rule does not touch** (181, v21's commands): won 117 (64.6 %) against the play's 296 of 426
    (69.5 %); lost races 28.7 % against 23.9 %, deaths 6.6 % in both; the close races (within 5 HP) 23 won and 17
    lost; all seven equal scores are here, five of them ranked losses as player 1;
  - our queen's deaths over all games: 42 (15.6 %) against v21's 52 (14.4 %): 30 with enemy giants (88 such games;
    v21 34 of 117) and 12 without (182; v21 18 of 243); by opponent PACO_SponQy 10, yoyo_305 6, Nagatsuka_Akiya 6,
    sayelr 6, Temba 4;
  - enemy towers: our queen lost HP to them in 15 games (114 HP in all; v21: 11 games, 58 HP); three lost races among
    them, none lost by less than the towers took.
- **Placement speed:** 24, 23 and 35 minutes from the agents' creation to the leaderboard's last update.
- **The gap to the boss:** its rating at the fetches, 27.38 to 27.87, is 3.4 to 3.9 above v22's mean and 1.7 to 2.2
  above its best placement (v21: 1.8 to 2.2 and 1.2 to 1.6, against a boss rated 27.28 to 27.73).
- **The arena entry** is agent 6908887, v22 upload 3: the selected version.
- **Files:** `replays/arena/v22/gold/upload-0{1,2,3}/{games,snapshots,checks}` (the main checkout),
  `docs/data/arena-6906593-placement-2026-11-19.json`, `docs/data/arena-6906593-games-2026-11-19.json` and the same two
  files for 6906628 and 6908887, the registry's entries; v21 upload 5's manifest re-fetched at 02:29 (90 games,
  unchanged); the probe, the proxy's csv and v21's answers in `replays/study/gold-v22-2026-11-19/` (`arena.sh`, sha256
  in the experiment's README).

## Twenty-first candidate: v23 (the archers retired and the safe stand), three Gold uploads and the P1 verdict (2026-11-19): v23 selected, no gain shown

The user pasted the artifact `db9904cb` (v23, frozen on 2026-11-19 and merged into master) three times on 2026-11-19 and
reported "Есть 3 загрузки". P2 had passed the version as a targeted fix, which needs no upload of its own; the upload
was the user's decision. `python -B -I tools/arena.py follow v23 --selected v22` ran in the main checkout before each
paste (logs `replays/arena/v23/gold/upload-0{1,2,3}/checks/arena.log`; the first run's lines before the registration are
in v22 upload 3's log).
- **Upload 1.** At 17:23:04 the tool found the main checkout's `build/submit/Player.java` playing as v23 in 8 of 8
  games, on maps that tell v23 from each of the 23 other versions (a fourth map told it from those the first three did
  not; the warning the experiment had expected did not come); it saved v22 upload 3 (90 games, 49 won: none played
  after its placement) and named the file at 17:23:11. The paste at 17:25:06 (agent 6911039's creation time,
  submission 41760587); the old agent's battle list empty at 17:25:23; on the leaderboard at 17:25:45 (5 % played),
  registered at 17:25:50 once game 925925900 showed build `9c243aa5`. Complete at 17:52:04 (the leaderboard's update
  17:51:24); the report at 17:52:45.
- **Upload 2.** The tool saved upload 1 (90 games, 55 won) and named the kept copy `artifacts/db9904cb/Player.java` at
  17:57:18; the paste at 17:57:32 (agent 6911088, submission 41760802); on the leaderboard at 17:58:02 (10 %),
  registered at 17:58:08 on game 925935666's marker. Complete at 18:20:41 (update 18:19:36); the report at 18:21:32.
- **Upload 3.** Saved upload 2 (90 games, 54 won) and named the copy at 19:02:03; the paste at 19:04:02 (agent 6911179,
  submission 41761283); the old agent's battle list empty at 19:04:17; on the leaderboard at 19:04:38 (11 %),
  registered at 19:04:43 on game 925955689's marker. Complete at 19:27:46 (update 19:26:28); the report at 19:28:35.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v23/upload-1 (Gold) | 6911039 | 24.31, rank 5/349 | 90 | 61.1 ± 5.1 | 26 of 38 | 29 of 52 | 22.59 | 24.21 ± 0.82 |
| v23/upload-2 (Gold) | 6911088 | 23.14, rank 8/349 | 90 | 60.0 ± 5.2 | 29 of 51 | 25 of 39 | 21.90 | 23.42 ± 0.84 |
| v23/upload-3 (Gold) | 6911179 | 25.51, rank 2/349 | 90 | 64.4 ± 5.0 | 32 of 43 | 26 of 47 | 23.43 | 25.53 ± 0.84 |
| v23 in Gold, three uploads | | mean 24.32, SD 1.19 | 270 | | | | | 24.40 ± 0.48 |
| v22 in Gold, three uploads | | mean 24.00, SD 1.45 | 270 | | | | 22.84-23.04 | 24.18 ± 0.48 |
| v21 in Gold, four placements | | mean 25.52, SD 0.65 | 371 | | | | 22.93-24.62 | 25.83 ± 0.42 |

The figures come from `arena_compare.py` on the registry after the three uploads (it repeats upload 3's
`checks/arena-compare.json`). The games counted are every game of each manifest: the three placements' 90 each (55, 54
and 58 won); no manifest holds a game played after a placement (v22 upload 3's was fetched again before the first
paste: the same 90 games). Gold's logistic scale is refitted at 3.61 on the thirty-eight Gold uploads (3.67 on
thirty-five); at it v22's pooled rating is 24.18 ± 0.48, v21's 25.83 ± 0.42 and v20's 24.58 ± 0.47.
- **Same code:** `cgAttribute` against the kept copy `artifacts/db9904cb/Player.java`: SAME 90/90 at each placement's
  end (the tool; 19,218, 18,854 and 19,326 turns). The marker `9c243aa5` (`TRAIN 9 12 2 4 3 10 10 5`) is in all 270
  games.
- **The placements:** rank 5 of 349, rank 8 of 349 and rank 2 of 349 (global 133, 136 and 130), `eligibleForPromotion`
  false in each. 25.51 is below v21's 26.09 and 26.03, v22's 25.65, v20's 25.59 and v19's 25.55; 23.14 is above v22's
  22.93 and below every other placement since v18.
- **The fields:** the opponents' mean rating is 22.16 over the 270 games against v22's 22.33 (−0.17, −0.79..+0.48) and
  v21's 23.05 over its 360 placement games; the medians are 22.59, 21.90 and 23.43 (42, 47 and 33 distinct players, 82
  in all). Thirteen opponents gave 173 of the 270 games (ChuOkupai 22, TetraktysPhi 21, Nagatsuka_Akiya 16, the Gold
  boss 16, PACO_SponQy 15, 40R15T3 15, YALOKGAR 13, yoyo_305 12, NitMpez 12, Petras 10, Temba 8, sayelr 7, IFleeXyZz 6).
  Upload 1 met 50 games against players rated 22 or more (24 won), 24 of them at 24 or more (7 won), and 12 below 20
  (11 won); upload 2 44 (17), 20 (7) and 23 (19); upload 3 69 (39), 37 (18) and 13 (13). 58, 57 and 60 games reached
  turn 250 (16, 22 and 19 lost races, 11, 11 and 10 of them within 10 HP); 32, 33 and 30 ended before it (12, 18 and
  17 kills; 19, 14 and 13 deaths: 21, 16 and 14 % of the games; two referee removals).
- **The referee removed the opponent** in two games, each on the first turn, ordinary wins: 925925910 (R4N4R4M4) of
  upload 1 and 925935676 (_Azke) of upload 2; we were player 0 in both.
- **Equal scores:** nine games of v23, all at turn 250 and all ranked for player 0: three wins as player 0 (925928491
  against Donrico79, 21:21; 925930971 and 925939664 against the Gold boss, 83:83 and 97:97) and six losses as player 1
  (925925905 against schwarzahl, 89:89; 925929690 against Neumann, 90:90; 925930033 against cdurbin, 50:50; 925934279
  against the Gold boss, 22:22; 925936936 against Nagatwin, 63:63; 925959235 against NitMpez, 30:30). They are the
  seventy-sixth to eighty-fourth in `docs/rules/inferred.md`; every saved battle list that holds one of them finished
  gives both players position 0 (39, 28, 23, 21, 19, 4, 28, 16 and 16 lists, in the order of the game ids).
- **The Gold boss** (agent 1886843, rated 27.16 to 27.54 at the fetches): met 16 times, **seven wins** (v22: seven in
  17), all 16 games at turn 250 and no death. Upload 1, one of four: won the 83:83 as player 0; lost 64:78 as player 0
  and 1:12 and the 22:22 as player 1. Upload 2, two of five: won the 97:97 and 76:59 as player 0; lost 37:71 as player 1
  and 70:80 and 28:32 as player 0. Upload 3, four of seven: won 90:74 and 96:83 as player 0 and 75:74 and 27:4 as player
  1; lost 28:40, 2:58 and 50:60 as player 1. In all 106 games against it, 43 won.
- **By the opponents' rating** (the rating at the fetch):

  | opponents rated | v22, three uploads: games, won | v23, three uploads: games, won |
  | --- | --- | --- |
  | below 17 | 14, 93 % | 18, 89 % |
  | 17-20 | 33, 79 % | 30, 90 % |
  | 20-22 | 38, 71 % | 59, 75 % |
  | 22-24 | 104, 51 % | 82, 59 % |
  | 24 and up | 81, 52 % | 81, 40 % |
  | all | 270: 161 won, 42 deaths, 67 lost races | 270: 167 won, 46 deaths, 57 lost races |

  v23 won 61.9 % against v22's 59.6 % against a field 0.17 rating points weaker. At v22's rating (24.18) the model
  expects 163.5 wins from v23's field; v23 won 167. At the rating of the play it returns to (25.53, below) 184.0.
- **P1 after upload 1** (the report of 17:52:45): 24.31 against v22's mean 24.00, above the early-rollback line 19.07:
  upload the candidate again.
- **P1 after upload 2** (the report of 18:21:32): mean 23.73 against 24.00, −0.27 against −M = −2.46; performance −0.36
  against −2 SE = −1.52. "Not clearly worse": by P1 **v23 is the selected version** (2026-11-19, two placements of the
  one configuration). Gold's own M was 1.78 on 23 df.
- **P1 verdict with three placements** (the report of 19:28:35; the table's figures). M is 2.46, borrowed from Bronze.
  Gold's own M is now **1.84 on 24 df** (pooled SD 0.92 from v11's pair, the threes of v12, v15 to v20, v22 and v23, the
  pairs of v13 and v14 and v21's four; 1.78 on 22 df before), printed as context.
  - Mean: 24.32 against 24.00, +0.32 against −M = −2.46.
  - Performance: 24.40 ± 0.48 against 24.18 ± 0.48, +0.22 ± 0.68 against −2 SE = −1.35.
  - Neither rollback condition holds: v23 is the selected version. Its artifact `db9904cb` is the rollback artifact
    for the next candidate, whose first placement rolls back early below 19.39 (24.32 − 2M; 19.07 before).
  - **No gain is shown**: +0.32 on the means is 0.13 of M and +0.22 on performance 0.3 SE; by Gold's own pooled SD the
    means differ by +0.32 ± 0.75 (t 0.43 on 24 df, p 0.67). The experiment's 0..+0.4 is inside both.
  - **v23 is the play again.** v21 would print the same commands in 266 of the 270 games (the safe stand acted in 4),
    so v20's, v21's and v23's ten placements are one play's: mean 24.87, SD 0.99, from 23.14 to 26.09. v23's mean is
    −1.20 ± 0.70 below v21's (p 0.10) and −0.78 ± 0.63 below the seven placements of v20 and v21 (p 0.23); as one
    rating the play's 637 games give 25.53 ± 0.32 and v23's 266 with the play's commands 24.47 ± 0.48. That gap is the
    day's, with the same commands.
  - **The giant games show no gain from the retirement.** In the 95 games with an enemy giant barracks v23 won 47
    (49.5 %) with 34 deaths (35.8 %); v22 the same day won 46 of 91 (50.5 %) with 30 deaths (33.0 %); rated 23.00 ± 0.78
    against 23.47 ± 0.77, against opponents rated 23.03 and 23.39. In the games without one, where both print v21's
    commands but for the stand, 25.29 ± 0.63 against 24.61 ± 0.61. The giant class's own part is the difference of the
    two gaps, **−1.14 ± 1.40 rating points in the giant games for v23 against v22** (−0.40 ± 0.49 over all games); for
    the same commands against the play's other days the same split gives −0.97 ± 1.20, how far a day moves one class
    against the other. Neither the local reason (`gboomR` +9.34 pp) nor a loss is resolved.
  - What P1 leaves open is the user's: another upload of v22's `46c7de78` or v21's `51884f98`, which P1 does not ask
    for.
- **Ratings of identical code:** 24.21, 23.42 and 25.53, SD 1.07 against standard errors of about 0.83; v22's three are
  23.94, 25.58 and 23.13 and v21's four 24.78, 26.39, 25.71 and 26.17 at this scale.
- **The proxy's forward check (PV7)** (`docs/data/exp-2026-11-19-retire-archers/forward.json`; `cgCounter` with v21,
  v22 and v23 on v23's own Gold games, 268 scripts after the two referee removals): the recorded v23 less the proxy's
  v22 loses **+0.000 HP (+0.000..+0.000)** to knights on turns 0-49, against G6's reading +0.000 (+0.000..+0.000): the
  intervals overlap, so by PV7's rule **the check agrees**. On turns 0-99 −0.17 (−0.39..+0.05); the contact turns +0.02
  (−0.20..+0.24); the covered share of contact turns 100.00 % for both; v22's lines differ from the record in 97
  scripts, and the opponent's script is off the record by turn 50 in one of them (by turn 75 in 1.9 %). Neither rule
  acts in the opening: the archer rule's first command would have differed at turn 74 (the median), the stand's
  differs at turns 79 to 238. The check says what G6 said, that the opening is untouched; neither judges these rules.
- **Local against arena:** P2 passed the candidate as a targeted fix (S 0.5015 with 1.1 % of the mirror's maps changed;
  beside the gates `gboomR` +9.34 pp, `gboom` −5.35 pp and `rival1` −0.41 pp on the block), and the experiment put
  0..+0.4 points on it, inferred. The arena moved +0.32 on the placement means and +0.22 ± 0.68 on performance against
  v22, inside the expectation; but the part `gboomR` judged, the giant games, did no better than v22's the same day
  (above). `gboomR` read the retirement at +9.3 pp as `gboom` had read the archers at +6.3 pp; on the arena each read
  level: the Gold giant users' answer to either form is not in the local opponents.
- **What the rules did on the arena** (`docs/data/exp-2026-11-19-retire-archers/arena.txt`: the probe on v23's games
  beside v22's 270 and the play's 637, v21's and v22's answers on v23's positions; differences with a bootstrap over
  games):
  - **the safe stand** acted in 4 games (1.5 %; the study's estimate 11 of 696 of the play's games), first at turns 79,
    97, 185 and 238, on one or two turns each: two wins (925925900, Kirbiby, 50:35; 925935949, cleanrock, 100:60) and
    two deaths (925926433, daaskare, at turn 228; 925929359, Temba, a giant user, at turn 185, where the stand stepped
    off an enemy range at turn 97 instead of a top-up). The proxy (v21 in v23's seat on those scripts) puts v21's HP to
    enemy towers at 7, 81, 11 and 0 against v23's recorded 0, 87, 23 and 0, and v21's queen alive at the end of
    925929359 with 18 HP (the opponent's script off the record from turn 179): +11 HP to towers for the stand, against
    the study's expected saving. Four games cannot judge the rule;
  - **the archers' games**: v22 would command otherwise in 97 of the 270 (93 not the stand's, all with an enemy giant
    barracks; 95 had one, and 4 trained no giant), first at turn 74 (the median; quartiles 57 and 100): the archer
    barracks where v23 builds a tower (32 games) or walks on (19), or the TRAIN line alone, the knights' gold kept (29);
  - **the opponents trained fewer giants, as the study said they would**: 2.16 a giant game against v22's 2.74 and the
    play's 2.08; three or more in 30 % of the giant games (50 %, 28 %); the second giant 58 turns after the first (43,
    64); a giant on the board 39.0 turns (27.7, 40.2) and 1.97 own towers lost a giant (1.24, 1.90);
  - **and our knights came back**: in the games with a giant barracks 8.88 knight releases a game against 7.02 (+1.86,
    +1.04..+2.68), the opponent's income at turn 100 7.38 against 8.54 (−1.16, −2.15..−0.10), its gold over the game
    155 less (−303..−9), the enemy queen's HP to our knights from turn 100 on +3.2 (−0.3..+6.5);
  - **but the outcome did not follow**: won −1.1 points (−15.2..+13.9), deaths +2.8 (−11.1..+16.7), own towers lost
    to giants 4.08 a game against 3.30 (+0.79, −0.19..+1.70), HP to knights over the game 33.2 against 29.9, the final
    margin 0.2 against 2.6. Against the same day's giant users at v23's mix, v22's rates expect 37.1 wins of the 74
    games with a giant barracks against the thirteen opponents both met five times or more (v23: 32) and 47.4 of the
    95 without (v23: 53);
  - against the giant users, the games with a giant barracks (the play | v22 | v23, won of games): Nagatsuka_Akiya 26 of
    52 | 8 of 17 | 4 of 15 (9 deaths; rated 26.31 at v23's fetches, 25.96 at v22's), ChuOkupai 29 of 46 | 9 of 13 | 8 of
    17, yoyo_305 15 of 23 | 2 of 9 | 8 of 11, YALOKGAR 13 of 26 | 6 of 10 | 3 of 6, PACO_SponQy 9 of 16 | 8 of 19 | 6 of
    14, Temba 3 of 6 | 6 of 10 | 3 of 8, IFleeXyZz 3 of 6 | 3 of 6 | 0 of 3, the others 24 of 36 | 4 of 7 | 15 of 21;
  - our queen's deaths over all games: 46 (17.0 %) against v22's 42 (15.6 %) and v21's 52 (14.4 %): 34 in games with a
    giant barracks, 12 without; by opponent Nagatsuka_Akiya 9, PACO_SponQy 8, Temba 5, TetraktysPhi 5;
  - enemy towers: our queen lost HP to them in 4 games (133 HP; v22 15 games, 114 HP; v21 11 of 360, 58 HP), two of
    them the stand's games; one race was lost by less than the towers took (925958620, NitMpez, 13:16, 4 HP);
  - the races: 175 reached turn 250, 118 won (67.4 %); the close ones (within 5 HP) 25 won and 21 lost; 47 kills (17.4 %
    of the games; v22 14.4 %, v21 10.3 %).
- **Placement speed:** 26, 22 and 22 minutes from the agents' creation to the leaderboard's last update.
- **The gap to the boss:** its rating at the fetches, 27.16 to 27.54, is 2.8 to 3.2 above v23's mean and 1.65 to 2.03
  above its best placement (v22: 3.4 to 3.9 and 1.7 to 2.2, against a boss rated 27.38 to 27.87).
- **The arena entry** is agent 6911179, v23 upload 3: the selected version.
- **Files:** `replays/arena/v23/gold/upload-0{1,2,3}/{games,snapshots,checks}` (the main checkout),
  `docs/data/arena-6911039-placement-2026-11-19.json`, `docs/data/arena-6911039-games-2026-11-19.json` and the same two
  files for 6911088 and 6911179, the registry's entries; v22 upload 3's manifest re-fetched at 17:23 (90 games,
  unchanged); the probe, the proxy's csv and v21's and v22's answers in `replays/study/gold-v23-2026-11-19/` (`arena.sh`,
  sha256 in the experiment's README).

## Twenty-second candidate: v24 (the kiting rollout on two turns over the whole fan), promoted to Legend (2026-11-20): v24 kept; the first Legend placement 23.44

v24 = v23 with `KITE_SIM=2,KITE_SIM_TOP=24` (`docs/data/exp-2026-11-19-kite-fan/`), the artifact `f652c3f4`, build
`dbd44887`, config `4327692a`. P2 passed it as a strategy candidate (S 0.5363 against v23 on screen block 18), below the
0.60 upload recommendation; the uploads were the user's exception.

- **The pastes** (2026-11-20, `tools/arena.py follow v24 --selected v23` in the main checkout; its log is in v23
  upload 3's `checks/arena.log`): at 01:00 the tool found `build/submit/Player.java` playing as v24 in 6 of 6 games,
  saved v23 upload 3 (90 games) and named the file. The paste made agent 6911840 (01:02, submission 41763628). CG's
  queue was slow: no game finished in 10 minutes, and the command stopped at 01:12 ("the same command goes on"). A
  second paste made agent 6911844 (01:14:53, submission 41763686); the command, started again at 01:15, stopped at 01:25
  for the same reason. Nobody watched after that. CG promoted 6911844 at 05:55: agent 6912091 in **Legend** with the
  same submission 41763686, whose placement completed by 07:46 (the leaderboard's last update): **23.44, rank 76 of
  129**.
- **The Gold games, recovered** (2026-11-21): after the promotion the battle lists of 6911840 and 6911844 were empty.
  Their game ids were collected from the battle lists of the 351 Gold agents on the leaderboard (one call a second, the
  rows holding our agents kept; the script, its inputs and its coverage in
  `replays/arena/v24/gold/upload-02/checks/recovery-2026-11-21/`): 31 lists held our games, and the lists hold 11 / 14 /
  21 battles (quartiles), so the games against opponents who played on, resubmitted or moved up are lost. Found: 10 games
  of 6911840 and 80 of 6911844 (the Gold placements had 90 games each lately), saved as battle lists in the uploads'
  snapshots. The three agents were registered with `tools/arena.py`'s own `register()` (upload 1 replaced by upload 2,
  upload 2 `promotedTo` Legend, upload 3 CG's promotion of upload 2 with the same submission; whether upload 2's
  placement had ended before the promotion is not known), then `tools/arena.py fetch --agent` for the two Gold uploads
  and `tools/arena.py follow v24`, which resumed upload 3, recorded its placement and fetched its 110 games.
- **The code**: `cgAttribute` against the kept copy `artifacts/f652c3f4/Player.java` SAME in 10 of 10, 80 of 80 and 110 of
  110 games; the marker `dbd44887` in all 200. **The referee never removed our bot**: no timeout in the 200 games,
  although the artifact's worst turn locally is about twice v23's (the experiment's README, After the screen).

| upload | league | agent | placement | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v24/upload-1 | Gold | 6911840 | cut short by the second paste | 10 | 90.0 ± 9.5 | 5 of 5 | 4 of 5 | 16.99 | 26.04 ± 3.97 |
| v24/upload-2 | Gold | 6911844 | promoted to Legend (never observed) | 80 (recovered) | 75.0 ± 4.8 | 30 of 40 | 30 of 40 | 24.44 | 27.98 ± 0.96 |
| v24/upload-3 | Legend | 6912091 | **23.44**, rank 76 of 129 | 110 | 52.7 ± 4.8 | 33 of 53 | 25 of 57 | 23.91 | 23.53 ± 0.53 |

From `python -B -I tools/arena_compare.py --candidate v24 --selected v23` (Gold's logistic scale 3.62 on the Gold
uploads; Legend's 2.62, fitted on this one upload).
- **P1**: in Gold "promoted: keep the candidate (v24/upload-2 was promoted to legend during its placement; rebuild the
  baseline there)"; in Legend "no data" (one placement of v24, none of v23). **v24 is the selected version**: it passed
  Gold's boss (item 8). Its Gold performance over the 90 games is 27.89 ± 0.93 against v23's 24.41 ± 0.48 (+3.48 ±
  1.05), but the recovered games leave out the opponents who moved up, resubmitted or played many games since, so that
  number may lean high. In Legend the selected version's baseline needs a second placement before the next candidate is
  judged there (item 9). Legend has no noise margin of its own yet (0 df); which M its verdicts use is the user's
  decision, as it was for Silver and Gold.
- **The proxy's forward check (PV7)** is not readable by its rule: 88 scripts of v24 in Gold (two games end in a removal),
  and `tools/proxy_pair.py forward` needs 100. As context, on the 88: −0.26 HP to knights on turns 0-49 (−0.83..+0.30),
  −0.94 on turns 0-99 (−1.88..−0.01); on the 104 Legend scripts −0.49 (−0.99..+0.01) and −0.89 (−1.69..−0.10); both
  intervals overlap G6's −0.985 (−1.315..−0.655). The proxy's validation (PV1-PV7) lapses with the change of league (P2,
  `.ai/project.md`): until it is revised for Legend, candidates are developed and screened but not promoted.
- **Other facts**: Gold upload 2: 6 deaths, 10 kills, 6 equal scores (3 ranked wins, 3 ranked losses), one opponent
  removed by the referee; upload 1: 1 death, 2 kills, one opponent removed. Legend: 16 deaths (14.5 %), 4
  kills, 3 equal scores (1 ranked win), 6 opponents removed by the referee (counted like any game).
- **Placement speed**: in Gold not observed (no game finished in the first 10 minutes after either paste; the promotion
  came 4 h 40 min after the second paste); in Legend 1 h 51 min from the agent's creation to the leaderboard's last
  update.
- **The arena entry** is agent 6912091, v24 upload 3 (Legend): the selected version.
- **Files**: `replays/arena/v24/gold/upload-01`, `upload-02` and `replays/arena/v24/legend/upload-03`
  (`games`, `snapshots`, `checks`; the main checkout), `docs/data/arena-6911840-games-2026-11-21.json`,
  `arena-6911844-games-2026-11-21.json`, `arena-6912091-games-2026-11-21.json`, `arena-6912091-placement-2026-11-21.json`,
  the registry's entries; v23 upload 3's manifest re-fetched at 01:00 and 01:15 (90 games, unchanged); the proxy's csv
  files in `replays/study/gold-v24-2026-11-21/` (`forward.csv` sha256 `2055cd61…`, `forward-legend.csv` `309a1f20…`).

## v24 in Legend, upload 4: the Legend baseline (2026-11-21)

The user pasted the kept copy `artifacts/f652c3f4/Player.java` a second time in Legend. `python -B -I tools/arena.py
follow v24` ran twice in the main checkout (upload 3's `checks/arena.log`):
- the first run, from 11:15:31, saved upload 3 (110 games, none since its placement) and named the file; no agent came
  in 30 minutes, and it stopped at 11:45:38 with nothing written;
- the second run, from 11:49:20, saved upload 3 again (the same 110 games) and named the file at 11:49:25. The paste
  came at 11:50:12 (the agent's creation time), and the old agent's battle list was empty at 11:50:32. The new agent
  6916421 (submission 41775401) was on the leaderboard at 11:50:53 (0 %) and was registered as v24 upload 4 at 11:51:41,
  once game 926815752 showed build `dbd44887`. The command followed the placement from 1 % to its end at 15:14:15 and
  ran `cgAttribute`.

| upload | agent | placement score | games | win % | seat 0 | seat 1 | opp. median | performance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v24/upload-3 (Legend) | 6912091 | 23.44, rank 76/129 | 110 | 52.7 ± 4.8 | 33 of 53 | 25 of 57 | 23.91 | 23.55 ± 0.59 |
| v24/upload-4 (Legend) | 6916421 | 22.19, rank 83/129 | 110 | 56.4 ± 4.7 | 34 of 52 | 28 of 58 | 21.07 | 21.77 ± 0.61 |
| v24 in Legend, both | | mean 22.82, SD 0.88 | 220 | | | | | 22.69 ± 0.43 |

The figures come from `arena_compare.py` as `tools/arena.py` ran it (upload 4's `checks/arena-compare.json`).
`python -B -I tools/arena_compare.py --candidate v24 --selected v23` on the branch prints the same, with the verdicts
of 2026-11-21 unchanged: Gold "promoted: keep the candidate", Legend "no data" (v23 has no Legend placement). Legend's
logistic scale is refitted at 2.96 on the two uploads (2.62 on one). That moves upload 3's rating from 23.53 ± 0.53 to
23.55 ± 0.59.
- **The placement:** 22.19, rank 83 of 129 (global 83), `eligibleForPromotion` false; followed from 1 %.
- **Same code:** SAME 110/110 (23,910 turns), marker `dbd44887` in all 110. **The referee never removed our bot** in
  Legend's 220 games.
- **The referee removed the opponent in ten games**, all of them wins for us, which CG and these numbers count like any
  game.
  - One came on turn 0: 926818050 (Toster256).
  - Nine came in mid-game, between turns 27 and 201: 926818743, 926821258, 926834817, 926839874, 926843517, 926861578,
    926885352, 926892522 and 926897332. wlesavo and EricSMSO were removed twice each.
  - Upload 3's six all came in mid-game, at turns 12 to 192.
  - In Gold, 27 of the 36 opponent removals in our uploads came on turn 0. In Legend, 15 of 16 came in mid-game: the
    bots there run out of time later in the game.
- **Equal scores:** nine games end at turn 250 with equal scores, more than any earlier placement of ours.
  - As player 0, ranked wins: 926815752 (DaNinja, 43:43), 926853762 (FrancoisB, 25:25), 926895796 (FrancoisB, 90:90).
  - As player 1, ranked losses: 926854594 (FrancoisB, 30:30), 926860764 (wlesavo, 75:75), 926862534 (FrancoisB, 45:45),
    926864641 (wlesavo, 68:68), 926881440 (FrancoisB, 100:100, neither queen lost HP), 926891885 (Oussama_Siharde,
    20:20).
  - Five of the nine are against FrancoisB. All eight of FrancoisB's games with us were decided by 3 HP or less, and we
    won four. NitMpez's games in v21's Gold uploads looked the same.
  - Each finished game sits in 285, 170, 169, 150, 144, 137, 84, 46 and 28 saved battle lists, and every one of those
    lists gives both players position 0. This brings the known such games to a hundred and two
    (`docs/rules/inferred.md`).
- **The field was weaker than upload 3's.** The opponents' median was 21.07 (44 players), against 23.91 (42 players).
  - Ratings: 33 games against players rated 22 or more (14 won), 5 of them at 24 or more (none won); 33 games against
    players below 20 (24 won). Upload 3 had 13 games below 20 (12 won).
  - Game ends: 75 games reached turn 250, with 29 lost races, 22 of them within 10 HP. 35 ended before it: 6 kills, 19
    deaths and 10 removals.
  - Upload 3 for comparison: 85 games reached turn 250, with 36 lost races. 25 ended before it: 4 kills, 16 deaths and
    6 removals.
  - Against players below 20 we lost 9 games: 7 deaths (_SERGE_ and morph twice each, BlueGhost31, ValGrowth, Gabbek)
    and two races lost by 1 and 3 HP. These nine losses weigh most in the lower rating.
- **By the opponents' rating** (the rating at the fetch):

  | opponents rated | upload 3: games, won | upload 4: games, won | both |
  | --- | --- | --- | --- |
  | below 20 | 13, 92 % | 33, 73 % | 46, 78 % |
  | 20-22 | 13, 54 % | 44, 55 % | 57, 54 % |
  | 22-24 | 39, 51 % | 28, 50 % | 67, 51 % |
  | 24 and up | 45, 42 % | 5, 0 % | 50, 38 % |

- **The spread:** the two placements of the same code differ by 1.25 points, and their performance ratings by 1.78
  (2.1 SE of the difference, 0.85). v11's Gold pair spread the same way: 2.10 and 2.13. Against the 22 players both
  uploads met, upload 3 won 61.5 % of 52 games and upload 4 57.8 % of 64: stratified +6.1 ± 10.1 pp (context).
- **v24's Legend baseline:** mean 22.82 (SD 0.88), performance 22.69 ± 0.43 over 220 games. P1's item 9 is met, so the
  next candidate can be judged in Legend.
- **Legend's noise margin:**
  - Legend's own M is 1.77 on 1 df, from this pair. `arena_compare.py` used it until the decision below, since the
    registry had no borrowed margin for Legend.
  - Silver and Gold borrowed Bronze's M by the user's decision. Bronze's M is still 2.46 on 11 df; Gold's own is 1.84
    on 24 df.
  - Which M Legend uses was the user's decision. With Bronze's M, the next candidate's first placement rolls back early
    below 17.89 (22.82 − 4.93); with Legend's own M, it would roll back early below 19.28 (− 3.54). The user chose
    Bronze's the same day (Legend noise margin, below).
- **The proxy on Legend's games** (context: PV1-PV7 lapsed with the league change). `cgCounter` ran with v23 and v24 on
  the 220 Legend games: 204 scripts, with the 16 removal games skipped. The output is
  `replays/study/gold-v24-2026-11-21/forward-legend-2.csv` (sha256 `616a35c8…`). `tools/proxy_pair.py forward` then
  compared it with v24's G6 summary.
  - v24 less v23 on all 204 scripts: HP to knights on turns 0-49 **−0.83** (−1.21..−0.45), on 0-99 −1.25
    (−1.90..−0.61). The contact turns on 0-99 differ by −0.13 (−0.77..+0.52), and our towers covered 99.98 % of them
    against 99.83 %.
  - Upload 4's 100 scripts alone: −1.18 (−1.76..−0.60), with the control losing 4.23 HP on turns 0-49. Upload 3's 104:
    −0.49 (−0.99..+0.01), with the control losing 2.59. Upload 4's opponents pressed harder in the first wave.
  - G6 on v23's 268 Gold scripts read −0.985 (−1.315..−0.655). The intervals overlap ("agrees"): the step G6 measured
    on Gold's scripts repeats on Legend's.
  - This is evidence for the proxy's revision (PV8), not a gate. The opponent's script diverged by turn 50 in 2.0 % of
    the control's games.
- **Placement speed:** 3 h 24 min from the agent's creation to the leaderboard's last update (15:14:03), the slowest of
  ours (upload 3: 1 h 51 min).
- **The arena entry** is agent 6916421, v24 upload 4 (Legend): the selected version.
- **Files**:
  - `replays/arena/v24/legend/upload-04` (`games`, `snapshots`, `checks`; the main checkout);
  - `docs/data/arena-6916421-games-2026-11-21.json` and `arena-6916421-placement-2026-11-21.json`;
  - the registry's entry, and upload 3's `replaced`;
  - upload 3's manifest, re-fetched at 11:15 and 11:49 (110 games, unchanged).

## Legend noise margin: Bronze's M (2026-11-21)

The user's decision ("Порог Bronze 2.46"): P1 verdicts in Legend use Bronze's pooled M, 2.46 (SD 1.23 on 11 df), as
Silver's and Gold's do, until they decide otherwise.
- Legend's own M is 1.77 on 1 df, from v24's two Legend placements (23.44, 22.19). It is printed beside the verdict as
  context.
- The registry records it as `noiseMargins.legend` (from bronze, M 2.46, decided 2026-11-21), written with
  `tools/arena.py`'s `write_registry`. `tools/arena_compare.py` then prints "verdicts use M = 2.46 from bronze (the
  user's decision of 2026-11-21; this league's own M is context)" for Legend. Like Silver's and Gold's, the rule refuses
  (exit code 2) if Bronze's M moves more than 0.005 from 2.46.
- **The next candidate in Legend** is judged against v24's Legend mean 22.82 and rating 22.69 ± 0.43 (scale 2.96):
  - rollback: the candidate's mean is below by more than 2.46 and its rating below by more than 2 SE of the difference;
  - early rollback: its first placement is below 17.89 (22.82 − 2M, 2M = 4.93).
- P2 promotes no candidate before the proxy is revised for Legend (PV8, the user's decision), so no candidate reaches
  this verdict yet.
