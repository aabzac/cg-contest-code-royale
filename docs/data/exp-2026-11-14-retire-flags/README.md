# Retirement 2026-11-14: the flags v16 does not use leave `current` and the artifact

## Why and what

The user's decision ("убери все флаги которые не использует 16"), after v16's selection: the artifact `5fe1d7c2` had
99,945 of its 100,000 characters taken, and every experiment since v06 had left its flag in the code at 0 (26 of the 60
parameters), so no further rule could be added. No behaviour changes: `current` at its defaults must play v16's games
command for command.

- **Gone from `cr.bot.current`:** APPROACH with `ApproachPlanner.improve` (its helpers `nextTarget`, `quietStep`,
  `touchesOnly`, `safeSegment`, `underEnemyTower`, which the route planner uses, moved into `RoutePlanner`); UNSTICK with
  `MainBot.unstick`; INCOME_LATE with LATE_COVER, LATE_HALF, LATE_CLEAR and `lateSite`; UPGRADE; WAVE_TOWERS, TOPUP_FROM,
  WAVE_TOWER_HP and `knightWaveComing`; GIANTS, GIANT_TURN, GIANTS_MAX, GIANT_GUARD, ARCHERS, ARCHER_RANGE and their
  barracks and training; RELEASE_NEAR, RELEASE_HOLD; DEFENCE_FWD, DEFENCE_UNTIL; STAND_REACH; KITE's first rule with
  KITE_COVER, KITE_MAX and KITE_OVERLAP (the kiting bound to the towers, v08's rule, is the kiting); LADDER_CLEAR_MAX with
  `clearRun`; OVERLAP_FIRST, OVERLAP_TOUCH, PUMP_LOW, CLEAR_HP, CLEAR_TOUCH with `gateOpen`; SITE_COVER; SEED and DEBUG
  (read by nothing). Kept as parameters: the numbers the rules use and the switches that are on (TRAIN_SYNC, SAFE_LADDER,
  IDLE_OVERLAP) plus ROUTE (0 keeps the straight BUILD walk, which the planner's tests and the stall scans compare with).
- **The parameter classes:** `current` has its own `cr.bot.current.Params` (25 fields); the frozen versions v01-v16 keep
  `cr.bot.Params` (the 60 fields, with each retired flag's history in its javadoc) and their snapshots; a frozen copy made
  from now on (`tools/freeze.py`) takes `Params` with it into its package, `BotFactory` creates it on its own class and
  `versions/vNN.properties` holds that class's fields. `BotFactoryTest` checks v01-v16 against the shared class and the
  new versions (`OWN_PARAMS`) against their own; the live defaults are v16's on every remaining field (`restricted`).
- **The tests:** the version chain through `current?...` reaches back to v08 (v01-v07 needed the retired flags; their
  frozen classes stay as opponents); the tests of the retired flags left with them (`StrategyParamsTest`,
  `ApproachPlannerTest`, UNSTICK's fixtures in `MainBotTest`); the kept tests use ROUTE=0 for the straight walk and
  take the kiting as always on; `CgAttributeTest.anArtifactOfTodaysSourcesIsToldByItsMarker` runs again, on two of v16's
  Gold games with an explicit `ROUTE=1`; the local-games UI offers one flag for `current`, ROUTE.

## Checks (`verify.sh` → `replays/bench/exp-2026-11-14-retire-flags/`, the worktree and the main checkout; 14:55-14:58)

| check | result |
| --- | --- |
| `./gradlew test` in the worktree | 159 tests, 0 failed, 4 skipped (the replay-dependent ones run in the main checkout) |
| identity: `current` against v16 beside v16's mirror, 100 development maps 1 + 397 k | 200 games, 0 differ; no error, timeout, extra line or slow turn |
| identity on 2000 maps 1 + 397 k | 4000 games, 0 differ; the same |
| `./gradlew submit` | **82,190 chars of 100,000** (99,945 before: 17,810 free), 12 files, build `f549127b`, config `ddbfa5d3`, sha256 `f3dc1168170d4dc2faed0b8e4ef2bcc4103fad2934162d1c4ceff019387d1008` |
| `playsAs -Pas=v16` | 6 of 6 games the same, told from 16 other versions |
| `procCheck -Popp=v01 -Pgames=30 -PseedBase=5000` | 60/60 identical to current, 60 wins, 0 timeouts, max first turn 186.9 ms, later 3.2 ms |
| `procCheck -Popp=boss -Pgames=30 -PseedBase=6000` | 60/60 identical to current, 60 wins, 0 timeouts, max first turn 190.7 ms, later 3.5 ms |
| `tools/freeze.py` | 9 unit tests OK; a dry run for a hypothetical v17 (`DEAD_HP=790 --block 10`) finds every anchor and would add `cr.bot.v17.{GreedyBot,RoutePlanner,Params}` |

The sources of `current`: 1,003 lines (702 without comments and blank lines) against 1,252 (931) before. The artifact of
these sources is not uploaded: it plays as v16, whose artifact `5fe1d7c2` is on the arena; the next candidate's artifact
will be the first with the slim code.

Revision: the worktree at commit b2fc540 with the retirement uncommitted. Java 17.0.12, Gradle 8.11.1, Windows 11.
