# Experiment 2026-11-16: the nearest barracks trains alone (`TRAIN_NEAR`, `TRAIN_STAGGER`, `THREAT_RADIUS`; over v18)

## Why

- The study of the same day (`docs/data/study-2026-11-16-next-candidate/`) chose this candidate. In v18's 286 Gold games
  87 of the 113 losses are HP races; the lead is built by turn 50 and shrinks after it. From turn 100 the field trains
  8.1 knight releases a game against our 4.3, and from nearer: a release of ours from 1,100 or more does a third of what
  one from 700-900 does against three or more enemy towers (1.57 and 1.01 against 4.66), and 1,249 of our 1,779
  one-barracks releases start there. Once the forward barracks stands (turn 92, the median), v18 waits for 160 gold and
  releases both barracks together; the home half walks 12 turns or more and arrives with half its life.
- The study's pilot flag on 500 development maps (set 1): the nearest barracks alone 0.5955 (0.5723..0.6187) against v18
  and +6.45 pp (+4.22..+8.68) against `rival1`; the arrival-synchronized release 0.5930 and +2.10 pp; `THREAT_RADIUS=700`
  alone 0.5190 (0.5065..0.5315) and +3.35 pp (+1.52..+5.18), with the nearest barracks 0.6090 and +7.65 pp. Against
  `rival1` (400 probe games) the nearest barracks alone is +2.43 ± 1.23 HP dealt, −1.70 ± 0.94 taken, deaths −3.0 pp.
- The user's "Да, начинай" (2026-11-16).

## The flags (`cr.bot.current.Params`, 0 = off, so `current` plays as v18)

- `TRAIN_NEAR=1`: once two or more own knight barracks stand, only the one nearest the enemy queen (the straight distance
  from the site to her position that turn) is trained, as soon as it is idle, its 80 gold are there and the creep cap
  holds; the others are not trained. With one own knight barracks the rule is v18's.
- `TRAIN_STAGGER=1` (the alternative form, with `TRAIN_SYNC`): when v18 would release two or more barracks together (all
  idle, the gold for all), the barracks farthest from the enemy queen starts at once and each nearer one later by the
  difference of the straight distances at the knights' speed (100 a turn, rounded), so that their knights reach her
  together. While a barracks waits for its turn no other training starts, so its gold stays; a waiting barracks that is
  lost or already trains is dropped. `TRAIN_NEAR` comes first when both are set.
- `THREAT_RADIUS` (an existing parameter, 500 since v06): the radius of the defence rule, within which the own towers are
  counted and a free site is taken for the defence tower. The arm is 700.

Left out before the runs: `BARRACKS_AFTER_TOWERS=5` (the study named it as an arm; with the nearest barracks its pilot
gave 0.5655 and +3.85 pp against 0.5955 and +6.45 pp, so it cannot pass the selection below), `MINES_FIRST=1` (the
candidate after this one).

## Hypothesis

Training only the barracks nearest the enemy queen turns the gold of the late game into knights that arrive fresh. Against
the local panel it raises the HP our knights take off the enemy queen from turn 100 on and wins more races, at no cost in
queen turns, gold or the defence before the second barracks.

Predictions for the fresh development maps (sets 2-4; the pilot on set 1 is known), written before any run on them: the
nearest barracks alone S 0.56-0.60 against v18, `rival1` +4..+7 pp, `field` and `boss` within ± 0.5 pp, the proxy's HP to
knights 0.00 on turns 0-49 and 50-99; `THREAT_RADIUS=700` alone S 0.51-0.52 and `rival1` +1.5..+3.5 pp. The arena
(inferred): +0.5..+1.5 points. G6 will read 0: the proxy says nothing of this candidate.

## Arms (`current?…`, control v18)

| arm | parameters | what it is |
| --- | --- | --- |
| N | `TRAIN_NEAR=1` | the main arm |
| S | `TRAIN_STAGGER=1` | the alternative form: both barracks, the knights arriving together |
| R | `THREAT_RADIUS=700` | the rider, alone |
| N+R | `TRAIN_NEAR=1,THREAT_RADIUS=700` | the candidate if R passes its own bar |

## Runs

- **Development sets**: seeds BASE + 397 k, k < 500, both seats, BASE 1 (the pilot's set), 2, 3 and 4 (fresh: 1,500 maps no
  arm has played; all seeds below 200,000). In process at 8 threads and 50 ms, nothing else running. Every arm against
  v18 (direct; v18's mirror for the maps changed) and `rival1`, with v18's own series as the controls;
  `tools/bench_pair.py` direct and common, pooled by `pool.py` (`sweep.sh`).
- **Guards for the arm that goes on**: `field` on set 2, `boss` on set 1 (a process: 3 threads, 200 ms) and `rival` (R0)
  on set 1, each paired with v18's series.
- **The proxy on the development scripts**: `cgCounter` with v18 and the arms on the 1,659 Gold scripts of v11-v17, paired
  with v18 by script (`proxy.sh`; the study's `scan.py`). v18's own 284 Gold scripts are not read before the screen.
- **The mechanism**: the study probe in local mode (200 maps 1 + 397 k, both seats) against `rival1` and against v18, beside
  v18's own profile (`local.sh` and `local.py` of the study).

## The bar for the arm that goes to the screen (written before the runs)

1. **Identity and G0**: with both flags 0 `current` plays as v18 (the tests); N on set 1 repeats the pilot's series game
   for game (the same wins, draws and losses against v18 and `rival1` as `TRAIN_STAGGER=2` in the study's `runs.txt`); no
   error, timeout or extra line of the candidate in any series; the slow turns of the 8-thread runs are judged at the
   screen by a quiet repeat at 2 threads.
2. **The mirror on the fresh maps** (sets 2-4, 1,500 maps): S against v18 with its lower 95 % bound above 0.52.
3. **`rival1` on the fresh maps**: a delta of +2 pp or more with its lower 95 % bound above 0.
4. **Guards**: the deltas against `field`, `boss` and `rival` (R0) each at −1 pp or above, paired by map.
5. **The proxy** (1,659 development scripts, paired with v18): the HP to knights on turns 0-49 within ± 0.1 of v18's, on
   turns 50-99 not above +0.2; the opponent's script diverged before turn 50 in fewer than 20 % of the scripts.
6. **The mechanism** (the probe against `rival1`): the enemy queen's HP to our knights from turn 100 on up by 1.0 or more
   from v18's; our knight releases from turn 100 on not below v18's.
7. **Tripwires**, each failing an arm whatever its S (the probe against `rival1`): our queen's deaths more than 1 point of
   the games above v18's; the HP to knights over the game more than 0.5 above v18's; the gold mined more than 3 % below;
   the artifact above 100,000 characters.

**R's own bar** (for N+R to be the candidate): `THREAT_RADIUS=700` alone on the fresh maps scores against v18 with its
lower bound above 0.50 and has a `rival1` delta at 0 or above; on the proxy no phase on the record is above +0.2; and N+R
is not more than 1 pp below N on the fresh maps, on the mirror and on `rival1` alike.

**Selection** (one arm goes to the screen): N, unless S scores 2 pp or more above N on the fresh maps with a `rival1`
delta not more than 1 pp lower; the arm taken goes with R when R passes its own bar. If no arm passes every bar, nothing
is screened and the line is recorded as it stands.

## The screen (if an arm is selected)

P2 on PV3 screen block 12 (seeds 1012000000 + 397 i, i < 2000, both seats), one arm, so the screen is the evaluation:
G1 direct against v18 with the mirror, G2 `boss` (500 maps), G4 `field`, G5 `rival1`, G0 from every candidate series (by
quiet repeats at 2 threads where an 8-thread run has slow turns), G3 skipped (no `old`), G6 by `tools/proxy_pair.py gate`
on v18's 284 Gold scripts (control and measure v18; expected 0). `screen.sh`; the block goes into
`docs/data/seed-ledger.json`.

## Results on the development seeds

Revision 35985df with the flags (uncommitted during the runs: `Params`, `MainBot.train`, the tests); Java 17.0.12,
Windows 11. Raw reports: `replays/bench/exp-2026-11-16-train-near/` (gitignored; copied to the main checkout).

- **Identity** (bar 1): the tests pass with both flags 0 (Java 173, 0 failures; `MainBotTest.withDefaultsCurrentPlaysAsV18`).
  Set 1 repeats the pilot game for game: every series of the four arms and both controls has the pilot's wins, draws and
  losses (`sweep.txt` against the study's `runs.txt`), and the probe's `games.csv` of N has the sha256 of the pilot's
  `TRAIN_STAGGER=2`. No series has an error, a timeout or an extra line of the candidate.
- **The sweep** (`sweep.txt` by set, `pool.txt` pooled; S against v18 and the delta against `rival1` beside v18's own
  series, 95 % intervals by maps):

  | arm | S, fresh sets 2-4 (1,500 maps) | Δ `rival1`, pp | our deaths against `rival1`, pp | S, all 2,000 maps | Δ `rival1`, all, pp |
  | --- | --- | --- | --- | --- | --- |
  | N | 0.5993 (0.5861..0.6126) | +6.25 (+5.02..+7.48) | −2.40 (−3.20..−1.60) | 0.5984 (0.5869..0.6099) | +6.30 (+5.22..+7.38) |
  | S | 0.6043 (0.5921..0.6166) | +2.93 (+1.94..+3.93) | +0.10 (−0.54..+0.74) | 0.6015 (0.5911..0.6119) | +2.72 (+1.89..+3.56) |
  | R | 0.5155 (0.5084..0.5226) | +1.25 (+0.22..+2.28) | −1.53 (−2.41..−0.65) | 0.5164 (0.5102..0.5225) | +1.77 (+0.88..+2.67) |
  | N+R | **0.6103 (0.5963..0.6244)** | **+7.73 (+6.32..+9.15)** | −3.30 (−4.28..−2.32) | 0.6100 (0.5979..0.6221) | +7.71 (+6.47..+8.96) |

  The fresh maps repeat the pilot without shrinkage (N: 0.5955 and +6.45 pp on set 1), and every set agrees (N 0.5950 to
  0.6045, N+R 0.6055 to 0.6150; `rival1` +5.9..+6.5 and +7.4..+8.0 pp). On the same fresh maps N+R less N is +1.10 pp
  (+0.26..+1.94) against v18 and +1.48 pp (+0.54..+2.43) against `rival1`; S less N is +0.50 pp (−1.18..+2.18) against
  v18 and −3.32 pp (−4.53..−2.10) against `rival1`.
- **Guards for N+R** (bar 4): `field` on set 2 −0.20 pp (−0.48..+0.08; 0.996 against 0.998); `boss` on set 1 0.0000 (1,000
  wins each, no timeout); `rival` (R0) on set 1 +3.65 pp (+2.06..+5.24; 0.965 against 0.929).
- **The proxy** (bar 5; `proxy-dev.txt`, `proxy-dev.csv` sha256 `c1620e5b09296632f3d4e275c2fa6c6d068f33369eeb438a3b54f40fb2768197`;
  1,659 scripts, the arm less v18): N 0.00 ± 0.00 on turns 0-49 and −0.01 ± 0.02 on 50-99; N+R +0.03 ± 0.10 and
  +0.01 ± 0.09 (−0.03 ± 0.11 on the record), −0.28 ± 0.24 on turns 100-149 on the record; the opponent's script off
  the record before turn 50 in 15.6 % of the scripts, as with v18 itself. The defence before the second barracks is v18's.
- **The mechanism against `rival1`** (bars 6 and 7; `mech-rival1.txt`, 400 probe games an arm, paired with v18's):

  | measure | v18 | N | N+R |
  | --- | --- | --- | --- |
  | won | 0.730 | 0.777 (+0.048 ± 0.030) | 0.789 (+0.059 ± 0.036) |
  | our queen's deaths | 9.2 % | 6.2 % (−3.0 ± 1.9) | 5.0 % (−4.3 ± 2.5) |
  | kills of the enemy queen | 18.2 % | 18.2 % | 18.8 % (+0.5 ± 3.4) |
  | the enemy queen's HP to our knights, the game | 27.33 | 29.76 (+2.43 ± 1.23) | 29.84 (+2.51 ± 1.34) |
  | the same from turn 100 on | 13.87 | +2.42 | +2.60 |
  | HP to knights, the game | 16.61 | 14.92 (−1.70 ± 0.94) | 13.76 (−2.85 ± 1.30) |
  | HP to knights, turns 0-49 / 50-99 | 4.28 / 1.11 | 0.00 / +0.01 | +0.07 ± 0.16 / +0.23 ± 0.20 |
  | our knight releases from turn 100 on | 4.65 | +0.45 | +0.50 |
  | gold mined | 752.8 | +12.9 ± 9.0 | +17.0 ± 10.9 |

  In the mirror (`mech-v18.txt`) N+R wins 0.618 (+0.117 ± 0.046) with +1.19 ± 0.79 HP dealt and −0.88 ± 0.58 taken.
- **The artifact**: `./gradlew submit -Pparams=TRAIN_NEAR=1,THREAT_RADIUS=700` gives 91,530 characters of 100,000.

**The bars.** N and N+R pass all seven (the slow turns of the 8-thread runs are left to the screen's quiet repeats). R
passes its own bar: 0.5155 with the lower bound 0.5084, `rival1` +1.25 pp, no phase above +0.2 on the proxy, and N+R above
N on both instruments. S does not displace N: +0.50 pp on the mirror, 3.3 pp lower against `rival1`.

**Selected for the screen: N+R, `TRAIN_NEAR=1,THREAT_RADIUS=700`.**

## P2 strategy screen (`screen.sh`; `screen-12/screen.txt` and `quiet.txt` in `replays/bench/exp-2026-11-16-train-near/`; `g1.json`-`g6.json`)

PV3 screen block 12 (seeds 1012000000 + 397 i, i < 2000; its number read from `docs/data/seed-ledger.json` before the
run, the entry written after it), `current?TRAIN_NEAR=1,THREAT_RADIUS=700` against v18, the local champion and the
selected version; one series at a time, then the quiet repeats.

| gate | series | result |
| --- | --- | --- |
| G1 direct | 2,000 maps against v18; the v18 mirror for the maps changed | **S 0.6000 (95 % CI 0.5877..0.6123)**, 1,876 of 2,000 maps changed (94 %); by seat 1071/256/673 and 1090/222/688; **pass** |
| G2 boss | 500 maps, 3 threads at 200 ms, paired with v18's series | 1.0000 against 1.0000, Δ 0.0000; **pass** |
| G3 old | skipped (no `old`) | recorded |
| G4 field | 2,000 maps, paired with v18's series | 0.9960 against 0.9955, Δ +0.0005 (−0.0016..+0.0026); **pass** |
| G5 rival1 | 2,000 maps, paired with v18's series | 0.7867 against 0.6975, **Δ +0.0892 (+0.0769..+0.1016)**; **pass** |
| G6 replay proxy | `cgCounter` with v18 and the arm on the 1,943 Gold games of v11-v18 (`screen-12/proxy.csv`, sha256 `62d22df2c7450aaa7a1d027650577deabd5c9315c9822683437b325a66f0cfa5`, 3,886 rows), `tools/proxy_pair.py gate`, measured on v18's 284 scripts | the HP to knights on turns 0-49 **+0.15 (−0.03..+0.32)** against the limit +0.5 (v18's level 4.57); turns 0-99 −0.04 (−0.37..+0.29), 50-99 −0.19 (−0.43..+0.06); the covered share of contact turns 99.97 % against 99.94 %; the opponent diverges by turn 50 in no script, by turn 75 in 2.5 %; the context, the 1,659 older scripts, +0.03 (−0.07..+0.13); **pass** |
| G0 | every candidate series | no error, timeout or extra line in 13,000 games; the slow turns at 8 threads (direct 4, field 7, rival1 16; v18's own 3 in the direct series; the first run's lines are in `screen.txt`) repeated at 2 threads (the wave-lead experiment's `quiet.sh`, `*-quiet.json`): the same 12,000 games (0 differ), no slow turn; `g1.json`, `g4.json` and `g5.json` are `tools/bench_pair.py`'s summaries of the repeats, with the same S and deltas; **pass** |

Our queen's deaths on the block: against `rival1` 7.70 % against v18's 11.10 % (−3.40 points, −4.26..−2.54), in the direct
match 0.45 % against the mirror's 1.07 % (−0.63, −0.91..−0.34), against `field` 0.13 % against 0.15 %.

**The candidate passes the P2 strategy screen and is the local champion by P2.** One arm went to the block, so the screen
is the evaluation (P2 as amended on 2026-11-14). **S 0.6000 is at the 0.60 upload recommendation** (2,161 wins and 478
draws of 4,000 games), the first Gold candidate there (v12-v18 screened at 0.538-0.596), with G0-G6 passed. G6's
expected points, recorded as context (PV7): +0.03, that is nothing: the proxy does not see this candidate.

## What it means and what is open

- **No shrink from the development maps to the block**: 0.6100 on the 2,000 development maps, 0.6000 on the block;
  `rival1` +7.71 → +8.92 pp; the deaths against `rival1` −3.4 points on both.
- **The proxy is silent, as written before the runs.** G6's +0.15 HP on turns 0-49 is `THREAT_RADIUS`'s (the training rule
  acts once the second barracks stands), inside its limit and taken back on turns 50-99 (−0.19). The forward check after
  an upload will read about 0 too. The arena-side measures of this candidate are the enemy queen's HP to our knights from
  turn 100 on (7.7 a game in v18's Gold games), our knight releases from turn 100 on (4.3), the damage of a release once
  two barracks stand (3.35 against three or more towers), the lost races (30.4 %) and our queen's deaths (9.1 %).
- **Not shown locally**: how Gold's lines take groups of four from the centre every 25 turns (their queens stand under
  2.5-3 towers; `rival1`'s line is four towers at 700); the enemy queen's raids on the forward barracks (20 barracks lost
  in v18's 286 games: with one barracks left the rule is v18's until the ladder builds the second again); whether the
  HP `rival1` stops dealing (its mines under our knights) is Gold's too.
- **Expected on the arena** (inferred): +0.5..+1.5 points, from +2..+3 HP of margin a game.
- `TRAIN_STAGGER` (the arm S) lost the selection: as good in the mirror, 3.3 pp behind against `rival1`. It leaves the
  code before a freeze (the project retires the arms it does not adopt; the rule is in this README and in the study's
  `pilot.patch`).
- The defaults, the freeze (v19) and the upload are the user's decisions.

## Checks and files

- **The artifact as a process** (informational; the freeze repeats it): `./gradlew procCheck
  -Pparams=TRAIN_NEAR=1,THREAT_RADIUS=700` against v01 (`-PseedBase=5000`) and against `boss` (`-PseedBase=6000`), 30 maps
  each: 60/60 and 60/60 wins, `sameAsCurrent` 120/120, no timeout, no SLOW line, later turns at most 12.1 and 14.9 ms
  (artifact `167dab19…cb4c`, 91,530 characters of 100,000, build `ddc38a65`, config `029a87b8`; not kept: `build/submit`
  is rebuilt by the next `submit`).
- **Tests**: `./gradlew test` in the worktree, 173 tests, 0 failures, 1 skipped; the two new ones are
  `StrategyParamsTest.trainNearTrainsOnlyTheBarracksNearestTheEnemyQueen` and `trainStaggerStartsTheNearerBarracksLater`;
  `BotFactoryTest` reads the live defaults as v18's with the two flags at 0. `python -B -I -m unittest discover -s
  tools/tests`, 91 OK; the visualizer's tests, 18 pass.
- **Raw files** (gitignored; copied to the main checkout's `replays/bench/exp-2026-11-16-train-near/`): `dev-1` ..
  `dev-4` (the sweep's reports, `sweep.txt`, `runs.txt`; the guards' reports in `dev-1` and `dev-2`), `proxy-dev.csv`,
  `probe/` (the six local probes; `v18-vs-rival1` and `v18-vs-v18` are the study's), `screen-12/` (the screen's reports,
  their quiet repeats, `proxy.csv`, `screen.txt`, `quiet.txt`). Everything is reproducible from the revision (35985df
  with this experiment's uncommitted changes; the reports record the status and the sha256 of the changes), the seeds
  and the replays.
- The flags stayed in `current` off by default through the experiment (`current` played as v18); `flags.patch` is the
  code that was screened.

## After the screen

The user's "Да, v19" (2026-11-16). Before the freeze:
- `TRAIN_STAGGER` left `current` with its test (the arm that lost the selection; `flags.patch` keeps it). The candidate
  after the cut plays the experiment's games: `current?TRAIN_NEAR=1,THREAT_RADIUS=700` on development set 1 against v18
  and against `rival1`, the same 2,000 games (0 differ; the late-hold experiment's `same_games.py`).
- A trial run of the whole suite with v19's defaults: beside the version-chain tests the freeze rewrites, two tests
  assumed v18's training rule and now spell it out (`StrategyParamsTest.trainSyncReleasesBothBarracksTogether` and the
  v18 bot of `trainNearTrainsOnlyTheBarracksNearestTheEnemyQueen`: `TRAIN_NEAR=0`); `CgAttributeTest`'s artifact of v16's
  rules adds `TRAIN_NEAR=0,THREAT_RADIUS=500` to keep its meaning. With v18's defaults all 172 tests pass (1 skipped).
- The arm is the `current` default and frozen as v19 by `tools/freeze.py` (the freeze's entry in `docs/DEVLOG.md`;
  `docs/STATUS.md`, the local champion). The upload is the user's decision; P2 recommends it (S 0.6000, G0-G6).

## On the arena (2026-11-16)

The user uploaded v19 three times in Gold (agents 6888458, 6888575, 6888767): **24.86, 25.55 and 24.86**, each rank 3 of
348, mean 25.09 against v18's 23.67; performance 25.12 ± 0.43 against 23.72 ± 0.42 (+1.39 ± 0.60). P1: not clearly
worse, v19 selected (`docs/arena-uploads.md`, Seventeenth candidate). The expectation written above was +0.5..+1.5
points.

`arena.sh` (cgCounter for the forward check, the v13 study's probe on v19's 270 games and v18's 288, `cgAttribute
-Pbot=v18` on v19's games), `arena.py` → `arena.txt`, `arena_more.py` → `arena-more.txt`, `forward.json`.

- **The forward check (PV7) agrees**: on v19's own 266 scripts the recorded v19 less the proxy's v18 is −0.008 HP to
  knights on turns 0-49 (−0.213..+0.198) against G6's +0.148 (−0.027..+0.323). As written before the upload, the proxy
  reads about 0: the rule acts after its horizon.
- **The measures named before the upload**, v18 → v19:

  | measure | v18 (288 games) | v19 (270 games) | difference (95 %, bootstrap over the games) |
  | --- | --- | --- | --- |
  | the enemy queen's HP to our knights from turn 100 on, a game | 7.66 | 8.17 | +0.51 (−1.44..+2.44) |
  | our barracks-trainings from turn 100 on, a game | 4.27 | 4.44 | +0.17 (−0.28..+0.63) |
  | the HP one of them takes off the enemy queen | 1.83 | 2.51 | pooled over the releases |
  | a release's distance to the enemy queen | 869 | 826 | pooled |
  | lost races, share of the games | 30.9 % | 21.9 % | −9.1 points (−16.2..−1.6) |
  | our queen's deaths, share of the games | 9.0 % | 15.6 % | +6.5 points (+1.1..+12.2) |
  | won, share of the games | 60.1 % | 62.6 % | +2.5 points (−5.7..+10.5) |
  | the opponent's rating | 22.01 | 22.87 | +0.86 (+0.20..+1.46) |

  v18's figures differ a little from those quoted above (7.7, 4.3, 30.4 %, 9.1 %): its upload 3 has two more games.
  v19's releases all come from one barracks, 2.51 HP from 826; v18's from one barracks took 2.31 from 1,130 and its
  double releases 3.27 from 659.
- **What the rule changes**: v18 would command otherwise in 203 of the 270 games, on 1,426 turns, the first time at turn
  102 (median); the first difference is a TRAIN line in 157 games.
- **The damage came and the HP races followed**: a barracks-training from turn 100 on takes 2.51 HP against 1.83; a game's
  HP dealt from turn 100 on is +0.51 against a field 0.86 rating points stronger, and the lost races fall by 9.1 points.
  At v18's performance v19's field expects 144.1 wins; v19 won 169.
- **The deaths rose**, which no local opponent showed (against `rival1` they fell from 9.2 % to 5.0 %): 42 against 26;
  19 with enemy giants (26.4 % of the 72 giant games; v18 25.4 % of 67) and 23 without (11.6 % of 198; v18 4.1 % of 221).
  22 of the 42 are against two players (sayelr, Nagatsuka_Akiya) met 44 times against v18's 20; against the twelve
  opponents both versions met five times or more, at v19's mix, v18's deaths are 14.8 % against v19's 17.7 %. Open:
  whether the rule itself costs HP late (the nearest barracks spends each 80 gold where v18 saved 160; the HP taken
  from turn 100 on 11.04 → 12.01, +0.97, −2.28..+4.44) or the field does.
- **What the screen could not show, now measured**: the enemy queen's raids on the forward barracks, 0.085 barracks lost
  a game against 0.069 (+0.016, −0.035..+0.069); Gold's lines against the groups of four: v19's release from below 700
  against three or more towers takes 3.70 HP and one from 700-900 1.61 (v18's releases there, a part of them from both
  barracks, 3.22 and 2.37).
- sha256 with CR removed: `arena.txt` `7af2736a…afe00`, `arena-more.txt` `cca47d4e…5438`, `forward.json`
  `1c11468c…1e71`, `arena.sh` `c717f106…f243`, `arena.py` `602b217f…2ef3`, `arena_more.py` `49caa5d4…e26d`. Raw outputs
  (gitignored, `replays/study/gold-v19-2026-11-16/`, copied to the main checkout): `forward.csv` `b21a9788…acafa` (532
  rows), the probes' csv of both versions and the three `as-v18-upload-0N.txt`.
