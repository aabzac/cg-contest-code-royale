# Study 2026-11-14: what the dead-turns rule did on the arena (v16's 270 Gold games beside v15's 270)

## Question

v16 = v15 with `DEAD_MINE=400` and `DEAD_CLEAR_HP=11` (when the rule in force would top up the own tower she touches at
700 HP or more, with no enemy knight within 250 and none above 11 HP within 500, the queen walks to a gold site or an
own mine below its maximum under an own tower's cover within 400, builds or upgrades it and comes back;
`docs/data/exp-2026-11-14-dead-turns/`) was selected under P1 on 2026-11-14: three placements 20.94, 22.07 and 21.98
against v15's 21.87, 21.05 and 23.76, "not clearly worse" (`docs/arena-uploads.md`). The records said that the arena did
not show the local gain (S 0.5376 against v15) and that what the rule did there was not measured. The user's "Да,
замерь": measure it, with the probe of the v14 and v15 measurements on v16's games beside v15's. No bot code was changed
and no P2 block was used.

## Data

- **Games:** v16's three Gold placements (agents 6881398, 6881967 and 6882053, artifact `5fe1d7c2`, cgAttribute SAME
  270/270) and v15's three (6871160, 6871202 and 6873629, artifact `7a5b28c4`). Replays in the main checkout's
  `replays/arena/v16/gold/upload-0{1,2,3}/games` and `replays/arena/v15/gold/upload-0{1,2,3}/games`; manifests
  `docs/data/arena-<agent>-games-<date>.json`. v15 upload 3's directory holds 124 games: the 90 of its placement and 34
  the agent played after it; `measure.py` keeps the 90 named by the placement snapshot
  (`docs/data/arena-6873629-placement-2026-11-11.json`), so both versions are measured on 270 placement games.
- **The probe:** `docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java`, unchanged, run by `probe.sh` (beside this
  file; from the worktree's root after `./gradlew compileJava`, nothing else running; 2026-11-14 13:14-13:15). Its second
  run, on v15's games, is the control: both versions are traced by the same code.

  | file (gitignored; `replays/study/gold-v16-2026-11-14/`, copied to the main checkout) | sha256 |
  | --- | --- |
  | probe/turns.csv (112,842 rows, 270 games) | `fddc4bf65150c1b86d6ecce70a1ecdd2bf7042320138741cca61275de38f3beb` |
  | probe/events.csv | `67727f87319a18163a9be548741d20dcbc8c7764f6dc9dce9c9d10752155990a` |
  | probe/waves.csv | `e9cb7c017b85da6f146617f97c0d265d7d306931e9731fdfe3ba56b46f457616` |
  | probe-v15/turns.csv (133,780 rows, 304 games) | `b60685e19ee90c552e2a703fa1bdf42c2ffb35e9f42bb32ef2326bd0a25a1425` |
  | probe-v15/events.csv | `c0f624c937abe335dee91b16b5e50b80d00cf03c6963c641f151c548b40aa818` |
  | probe-v15/waves.csv | `be567bb15f342b52c31d7323e86b727a643d566c9ce7bd367be52bfe99cf135d` |
  | as-v15-upload-01.txt, -02, -03 | `b3b0fc31…c96d6d5`, `9610e99b…977fe03`, `32a30024…290f3ee8b6` (they hold Gradle's timing line, so a rerun differs in it) |
- **v15's answers on v16's positions:** `./gradlew -q cgAttribute -Preplays=<R>/arena/v16/gold/upload-0N/games
  -Pagent=<agent> -Pbot=v15` for the three uploads, in `probe.sh`. Exit code 1 is expected: the games are not v15's.
- **The local profiles** beside which the arena is read: the experiment's, 400 games each of v15 and of the frozen arm
  (`DEAD_MINE=400,DEAD_CLEAR_HP=11`) against v15 (the mirror), `rival1`, `rival` and `field` on the same 200 maps
  (`replays/bench/exp-2026-11-14-dead-turns/profiles`, in the worktree and the main checkout; `measures.py` of the
  experiment reads them too). `measure.py` reads them with its own definitions, so the local column of every table is
  the arm less v15 by the same measure as the arena's.
- **Scripts** (from the repository root, `python -B -I docs/data/study-2026-11-14-v16-mines/<script>`):
  `footprint.py <as-v15-upload-01.txt> <as-v15-upload-02.txt> <as-v15-upload-03.txt>` → `footprint.txt`; `measure.py` →
  `measure.txt` (the measures with a bootstrap over games, 2000 resamples, seed 1, 95 % intervals of v16 less v15; the
  bands; the rating model; the three placements one by one; the cover on the contact turns; the 20-22 band alone). The
  definitions are in each script's header; the turn classes are the experiment's (`measures.py`): a dead top-up is a
  BUILD TOWER on the own tower she touches at 700 HP or more, a contact turn has an enemy knight within 250 from turn 50,
  an episode begins on a contact turn after a turn without one.
- Revision: commit 51aa6d9 with this directory uncommitted (docs only; no source file differs). Java 17.0.12, Gradle
  8.11.1, Windows 11. The rating model is `tools/arena_compare.py`'s fit of 12:10 (upload 3's `checks/arena-compare.json`):
  scale 2.89, v15 21.88, v16 21.82.

## Findings

### 1. The rule acts in half the games, late and on few turns (`footprint.txt`)

On v16's recorded positions v15 would have given another command in **138 of the 270 games**, on 825 of 56,421 turns
(1.5 %): 5 turns in a game with a difference (median; quartiles 2 and 8, the most 19). The first difference comes at
turn 92 (median; quartiles 52 and 161), before turn 50 in 33 games, in turns 50-99 in 41, 100-149 in 25, later in 39.
It is always the queen's line: a `BUILD <site> MINE` where v15 tops up the tower (96 games) or a MOVE where v15 tops up
(42); the TRAIN line never differs first. The 132 games v15 would have played turn for turn were won in 60 (45 %); the
games with a difference in 101 of 138 (73 %): the rule acts where the game leaves the queen dead turns, and those are
the games she is not losing. For scale: v15's own rule differed from v14 in 161 of 180 games from turn 31, v14's from
v13 on 15 % of the turns.

### 2. The dead turns and what replaced them (`measure.txt`, section 2)

Differences are v16 less v15 with the 95 % interval of a bootstrap over games; the local column is the frozen arm less
v15 on the experiment's profiles against v15 / `rival1` / `rival` / `field`, by the same measure.

| | arena, v15 → v16 | difference | local |
| --- | --- | --- | --- |
| dead top-ups (a tower at 700 HP or more), a game | 37.4 → 27.9 | **−9.5 (−13.8..−4.9)** | −4.0 / −4.9 / −9.4 / −11.4 |
| ... per 100 turns (the games are shorter: 219 → 209 turns) | 17.1 → 13.3 | **−3.7 (−5.5..−1.9)** | −1.7 / −2.2 / −4.1 / −5.0 |
| ... with no enemy knight within 500 | 22.5 → 16.1 | −6.4 (−10.3..−2.2) | −1.5 / −3.0 / −5.0 / −4.9 |
| ... in the gate's state with every knight within 500 at 11 HP or less | 3.1 → 1.5 | −1.5 (−2.0..−1.0) | −2.2 / −1.1 / −3.7 / −4.7 |
| real top-ups (below 700), a game | 43.2 → 42.0 | −1.3 (−4.0..+1.3) | +0.0 / +0.7 / +0.3 / −0.6 |
| mine upgrades, a game | 4.9 → 5.5 | +0.6 (+0.0..+1.2) | +0.8 / +0.7 / +1.6 / +1.7 |
| mines built, a game | 3.81 → 4.11 | **+0.29 (+0.06..+0.53)** | +0.57 / +0.54 / +1.07 / +1.06 |
| ... from turn 50 (the errands' mines) | 1.69 → 1.95 | **+0.26 (+0.01..+0.50)** | +0.37 / +0.50 / +0.88 / +0.93 |
| ... on turns 50-99 | 0.31 → 0.46 | +0.15 (+0.05..+0.25) | +0.28 / +0.20 / +0.41 / +0.39 |
| mines lost, a game | 2.93 → 3.06 | +0.13 (−0.15..+0.40) | +0.46 / +0.29 / +0.67 / +0.73 |
| walk turns from turn 50, a game | 95.9 → 95.6 | −0.4 (−6.9..+6.1) | +2.4 / +3.1 / +5.0 / +3.7 |
| ... with three own towers or more and no knight within 500 | 48.5 → 46.9 | −1.5 (−6.1..+2.9) | −1.0 / +1.4 / +1.5 / −0.7 |
| walks to a mine by `BUILD MINE` from turn 50 with three towers or more, turns | 10.9 → 11.0 | +0.1 (−1.4..+1.7) | −0.3 / +1.0 / +2.5 / +2.7 |

- **The dead top-ups fall by a quarter**, more than the mirror and `rival1` predicted (−4.0 and −4.9 a game) and as
  much as `rival` and `field` did. Per 100 turns the fall is −22 %; the shorter games take about a tenth of the −9.5.
  The top-ups the rule can convert (a dying or absent wave) fall; those under a threat do not (1.7 → 1.6). 27.9 a game
  remain: in 16.1 of them no knight is within 500 and in 20.3 a covered free gold site exists on the board, but none
  within 400 of her under cover and outside the enemy towers' ranges, or the site is her own full mine.
- **The mines and the upgrades rise at `rival1`'s size, half the mirror's:** +0.26 mines from turn 50 (R1 +0.50, the
  mirror +0.37) and +0.6 upgrades. The late mines are built at turn 99 (median; v15's at 111), 93 % under an own
  tower's cover, 36 % of the way to the enemy corner, on sites with 2.8 gold a turn to give (max rate).
- **The errands add no walking.** The walk turns from turn 50 and the `BUILD MINE` walks with the ladder standing are
  v15's: v15 walks to mines after turn 50 as often, to rebuild the 2.2 a game that exhaust. The errands' mines lie
  within 400 of her.

### 3. The economy: the gain is real and small (`measure.txt`, section 3)

| | arena, v15 → v16 | difference | local |
| --- | --- | --- | --- |
| income at turn 50 | 4.18 → 4.38 | +0.19 (+0.01..+0.37) | +0.34 / +0.06 / +0.28 / +0.26 |
| income at turn 100 | 2.90 → 3.20 | **+0.30 (+0.04..+0.58)** | +0.76 / +0.36 / +0.74 / +0.80 |
| income at turn 150 | 2.97 → 3.19 | +0.22 (−0.17..+0.59) | +0.11 / +0.04 / +0.09 / +0.28 |
| income at turn 200 | 2.44 → 2.92 | **+0.48 (+0.12..+0.85)** | +0.09 / +0.21 / +0.42 / −0.04 |
| gold earned by turn 100 | 365 → 382 | +17 (+5..+29) | +40 / +13 / +37 / +32 |
| gold earned by turn 200 | 642 → 695 | **+53 (+21..+84)** | +70 / +34 / +67 / +56 |
| gold earned in the game | 659 → 688 | +29 (−15..+72) | +79 / +50 / +87 / +51 |
| the opponents' gold earned in the game | 1009 → 964 | −45 (−132..+42) | |
| the opponents' income at turn 100 | 4.69 → 5.07 | +0.38 (−0.18..+0.92) | |
| own mines at turn 100 | 1.74 → 1.85 | +0.10 (−0.02..+0.24) | +0.35 / +0.17 / +0.33 / +0.35 |
| knight releases, a game | 7.3 → 7.6 | +0.3 (−0.1..+0.7) | +0.8 / +0.5 / +0.8 / +0.6 |
| ... on turns 50-99 | 1.7 → 1.9 | +0.2 (+0.0..+0.3) | +0.5 / +0.2 / +0.5 / +0.4 |
| the opponents' HP lost to our knights from turn 50 | 13.4 → 13.8 | +0.4 (−2.0..+2.7) | +1.1 / +1.4 / +1.4 / +2.0 |
| own towers at turn 100 / 200 | 3.95 / 4.95 → 3.85 / 4.97 | −0.10 / +0.02, no interval off zero | −0.10 / −0.06 at 100 |
| games with the second barracks | 73.3 % → 70.7 % | −2.6 (−10.4..+4.8) | +0.5 / +2.0 / +2.8 / +2.2 |

- **The income at turn 100 rises by +0.30, what `rival1` predicted (+0.36) and half of what the mirror did (+0.76).**
  By turn 200 the queen has earned 53 gold more (+8 %), 70 and 34 locally. The whole game adds +29 (−15..+72): v16's
  games are shorter.
- **The gold buys 0.3 knight releases a game** (+0.2 on turns 50-99, the interval at zero), and the enemy queens lose no
  more HP to our knights than before (+0.4, −2.0..+2.7). The opponents earn 964 gold a game to our 688 and have the
  income 5.1 at turn 100 to our 3.2: the gap the v13 study measured (income 3 against 5) is narrower by a tenth.
- The ladder is not slower: the towers at 100 and 200, the second barracks and the towers' HP are v15's.

### 4. The HP, the cover and the deaths: the cost is where the mirror put it, not established (`measure.txt`, sections 4, 9)

| | arena, v15 → v16 | difference | local |
| --- | --- | --- | --- |
| HP lost to knights before turn 50 (the first wave; the rule has not acted) | 8.1 → 8.1 | −0.0 (−1.6..+1.5) | 0 |
| HP lost to knights on turns 50-199 (the experiment's tripwire) | 10.4 → 13.6 | **+3.2 (−0.2..+6.6)** | +0.5 / +0.1 / +0.1 / +0.2 |
| ... on turns 100-149 | 3.5 → 5.4 | +1.8 (−0.2..+3.8) | −0.1 / +0.3 / +0.1 / +0.1 |
| ... on turns 150-199 | 4.5 → 5.6 | +1.1 (−1.1..+3.4) | +0.5 / −0.3 / +0.0 / +0.1 |
| HP lost to knights on turns 200-249 | 3.0 → 2.6 | −0.4 (−2.0..+1.1) | −0.3 / −0.2 / −0.3 / +0.0 |
| contact turns from turn 50, a game | 34.6 → 35.9 | +1.3 (−3.0..+5.6) | +0.8 / −0.6 / −0.0 / +1.4 |
| HP lost to knights per contact turn | 0.39 → 0.45 | +0.07 (−0.02..+0.15) | +0.00 / +0.00 / −0.00 / +0.01 |
| contact turns under three own towers or more | 54.8 % → 50.3 % | −4.4 (−11.5..+2.8) | −5.5 / +0.3 / +0.8 / +1.0 |
| ... under four or more | 27.1 % → 21.7 % | **−5.4 (−10.4..−0.2)** | −5.2 / +0.0 / −1.4 / −3.5 |
| contact turns under two own towers, a game (HP) | 11.6 → 13.2 (5.7 → 6.8) | +1.6 (−1.4..+4.5); HP +1.1 | +1.2 / +0.2 / +0.4 / +0.1 |
| contact turns under four or more, a game (HP) | 9.4 → 7.8 (1.0 → 1.1) | −1.6 (−3.1..+0.1); HP +0.1 | −0.9 / −0.1 / −0.4 / −0.5 |
| HP a contact turn under one / two / three / four or more towers, v15 → v16 | 1.12 / 0.49 / 0.22 / 0.10 → 1.17 / 0.51 / 0.26 / 0.14 | no interval off zero | |
| episodes from turn 50 begun on a mine site, a game (HP) | 0.25 → 0.42 (2.0 → 1.9) | **+0.17 (+0.05..+0.29)**; HP −0.1 | +0.23 / +0.22 / +0.66 / +0.79 |
| episodes begun at an own tower, a game (HP) | 6.91 → 6.15 (8.5 → 10.7) | −0.77 (−1.60..+0.08); HP +2.3 (−0.9..+5.4) | −0.19 / −0.16 / −0.22 / −0.43 |
| episodes begun on a walk (the experiment's tripwire), a game (HP) | 2.47 → 2.31 (5.5 → 5.8) | −0.16 (−0.54..+0.22); HP +0.3 (−2.1..+2.4) | +0.27 / +0.07 / +0.42 / +0.60 |
| own towers covering her at turn 150 / 200 | 3.25 / 3.28 → 3.18 / 3.21 | −0.07 each, no interval off zero | −0.07 / +0.02 / +0.02 / −0.11 at 150 |
| queen deaths | 16.3 % → 19.3 % | +3.0 (−4.1..+8.9) | −0.5 / −1.8 / +0.2 / +0.0 |
| enemy queens killed | 17.0 % → 17.8 % | +0.7 (−5.9..+7.4) | +0.0 / +1.5 / +3.0 / +5.2 |

- **The errands are not caught on the walk**, the experiment's tripwire: the episodes begun on a walk did not rise
  (−0.16 a game) and cost no more (+0.3 HP). The exposure the errand adds is at the mine: the episodes begun on a mine
  site rise +0.17 a game (the local +0.22..+0.79), and cost nothing more there (2.0 → 1.9 HP a game).
- **The cover on the contact turns did move, as the mirror said it would and the other three opponents did not:** the
  share of the contact turns under four own towers or more fell 27.1 % → 21.7 % (−5.4, −10.4..−0.2; the mirror −5.2,
  `rival1` 0.0), 1.6 turns a game went from under four to under two or fewer, and the cost of a contact turn under a
  given cover is v15's (0.10-0.14 HP under four or more, 0.49-0.51 under two). The HP the queen loses from turn 50 rose
  +2.8 (−1.1..+6.7) across the weaker classes (+1.1 under two, +0.7 under one, +0.6 under three, +0.4 under none), with
  1.3 more contact turns a game and 0.07 HP more a turn. Locally the mirror lost the cover and 0.5 HP; against `rival1`
  neither moved. Whether the cover goes in the errand's own turns at the mine or after it (the hold rule picks its spot
  within five steps of where she stands, and from a mine site that spot is not the one she held before) the probe's
  columns cannot tell; the errand's episodes themselves cost nothing more.
- **The HP on turns 50-199 rises +3.2 (−0.2..+6.6) and the deaths +3.0 points (−4.1..+8.9), neither off zero and
  neither local** (+0.1..+0.5 and −1.8..+0.2). The placements disagree more than the versions do: v16's three lose
  17.5, 10.6 and 12.8 HP on turns 50-199, v15's 9.0, 8.7 and 13.4 (section 7); v16 upload 1, the placement that scored
  20.94, holds the rise, and in the 20-22 band it lost 20.9 HP a game with 9 deaths in 42 games where uploads 2 and 3
  lost 8.8 and 15.9 (section 10). The first wave, before the rule acts, costs the same (8.1 → 8.1).
- The opponents' waves are not heavier: they release 10.9 knight waves a game against 11.6 in v15's games and earn
  less gold (964 against 1,009).

### 5. The results, like for like (`measure.txt`, sections 1, 5, 6, 7)

| opponents rated | v15: games, won, deaths, lost races | v16: games, won, deaths, lost races | dead top-ups, v15 → v16 | mines from turn 50 | income at turn 100 | HP to knights 50-199 |
| --- | --- | --- | --- | --- | --- | --- |
| below 17 | 52, 79 %, 7, 4 | 27, 78 %, 4, 2 | 35.5 → 27.9 | 1.44 → 1.70 | 2.75 → 3.10 | 9.7 → 10.6 |
| 17-20 | 76, 74 %, 6, 14 | 48, 83 %, 3, 5 | 47.9 → 35.5 | 1.75 → 1.85 | 2.93 → 3.18 | 6.0 → 5.4 |
| 20-22 | 76, 64 %, 11, 16 | 136, 58 %, 25, 32 | 36.9 → 27.6 | 1.72 → 2.04 | 3.03 → 3.14 | 10.4 → 15.6 |
| 22 and up | 66, 44 %, 20, 17 | 59, 36 %, 20, 18 | 27.2 → 22.4 | 1.77 → 1.93 | 2.83 → 3.41 | 15.9 → 17.3 |

- v15: 175 won of 270 (65 %; 127 races, 46 kills), 95 lost (51 races, 44 deaths). v16: 161 won (60 %; 109 races, 48
  kills), 109 lost (57 races, 52 deaths), against a stronger field: opponents' median 21.07 against 20.16, half the
  games (136) against players rated 20-22 where v15 had 76, and 27 below 17 where v15 had 52.
- The dead top-ups fall in every band (−5 to −12 a game), the mines and the income rise in every band; the HP on turns
  50-199 rises at 20-22 and 22 and up (+5.2 and +1.4) and falls at 17-20 (−0.6).
- **Against the rating model** (the logistic curve at Gold's scale 2.89, each version at its own rating): over all
  bands v15 is at +0.4 SD of its expected count and v16 at −0.0; v16's field at v15's rating expects 162.3 wins and v16
  won 161 (−0.2 SD): v16 wins what v15 would be expected to win against the same field. Band for band: v16 above its
  expectation at 17-20 (+1.2 SD) and 20-22 (+0.7), below at 22 and up (−1.1); v15 was +1.1 and +1.2 at 20-22 and 22 and
  up. **Below 17 both are short** (v15 41 of 52 where 47.1 are expected, −2.9 SD; v16 21 of 27 where 24.3, −2.1): the
  finding of the v15 study stands on 79 more games.
- **The three placements agree on the mechanism and disagree on the HP** (section 7): dead top-ups 26.0, 28.2 and
  29.5 a game (v15 38.6, 43.4, 30.1), mines from turn 50 1.92, 1.97 and 1.96 (1.81, 1.69, 1.57), income at turn 100
  3.05, 3.12 and 3.43 (2.80, 2.90, 3.00); HP on turns 50-199 17.5, 10.6 and 12.8 (9.0, 8.7, 13.4), deaths 22 %, 20 % and
  16 % (17 %, 11 %, 21 %).

### 6. Where the economy goes (`measure.txt`, section 8)

- In 155 of v16's 270 games the queen built two mines or more from turn 50; those games have the income 3.31 at turn 200
  (the other 115: 1.84), lose 11.0 HP to knights on turns 50-199 (17.1) and are won in 89 (57 %). The 62 games with no
  late mine are the short ones (130 turns on average) with 16.5 dead top-ups a game: the rule finds no site or no calm.
- The errands' mines are where v15's late mines are (89 % and 93 % under cover) and die the same way: 608 of v16's
  mines exhaust and 212 fall to creeps (597 and 188 in v15's 270 games). The extra mines are a tenth more gold mined
  over the game and no more lost.

## What it says about the next step

No decision is taken here; these are the measured openings.
- **The rule does on the arena what `rival1` said it would do to the economy**, not what the mirror said: the dead
  top-ups fall by a quarter, the late mines rise +0.26 a game, the income at turn 100 +0.30 (R1 +0.36, the mirror
  +0.76), the gold by turn 200 +53. PV6's rival predicted the size of the mechanism to a tenth of a mine and a tenth
  of income; the mirror overstates it twofold, as it overstated the cover rules' effects.
- **The gain buys little:** +0.3 knight releases a game and no more damage to the enemy queen. Our income at turn 100 is
  3.2 against the opponents' 5.1: the errands close a tenth of the gap the v13 study measured. More would need more
  sites within reach (16.1 dead top-ups a game remain with no knight within 500, most with no covered gold site within
  400) or the ladder's own mines, which the experiment's history says cost HP on the walks.
- **The cover is the thing to watch.** The share of the contact turns under four towers or more fell as the mirror
  predicted (−5.4 points), the HP rose where the cover thinned, and the deaths rose 3 points; none of the HP or death
  intervals is off zero, and one placement of three carries most of the rise. The mirror was the only local opponent
  to show the cover loss; `rival1` showed none. A candidate that returns the queen to the spot she held before the
  errand (the hold rule evaluated from the tower, not from the mine), or ends the errand's upgrades sooner, would act on
  the measured class; the local panel's mirror, not `rival1`, is where it would show.
- **The result:** v16 won what v15 would be expected to win against its field (−0.2 SD); the P1 verdict's "neither the
  gain nor a loss" holds in the games as in the scores. Below 17 the shortfall is both versions' and every version's
  since v12.
- **Two thirds of the knights' damage is still outside the rules' reach:** the first 50 turns (8.1 HP a game, unchanged
  since v14) and the contact turns with two own towers or fewer standing (25 % of them, 6.2 HP a game).

## Limits

- The two versions met different fields (opponents' medians 20.16 and 21.07; v16 met 136 opponents at 20-22, v15 76;
  52 of v15's games were against players below 17, 27 of v16's). The band table is like for like on 27 to 136 games a
  cell; the rating model uses the ratings at the fetch, which rate an opponent in placement below its strength.
- The intervals resample games within a version. They do not hold the difference between placements that P1's noise
  margin measures: v16's three placements span 7 HP a game on turns 50-199 and v15's 5, and the deaths span 6 and 10
  points. A measure whose three placements disagree as much as the versions do is not established by 270 games a side.
- v16's games are shorter (209 against 219 turns; 166 against 178 reach turn 250): the counts a game of anything that
  happens late (the dead top-ups, the HP of turns 200-249, the gold of the whole game) carry that; the per-100-turn
  rates and the measures at fixed turns do not.
- The footprint counts v15's answers on v16's positions, not a game v15 would have played; after an errand every later
  position is another game's.
- The local profiles are 400 games against four opponents on 200 maps; the arena is 270 games against 117 players. The
  classes are read from the probe's columns (the touched structure and its HP, the knights within 250 and 500, the own
  towers covering her), not from a replay of the rule; the `BUILD MINE` walks of section 2 include v15's own late
  mining, so they do not count the errands (the footprint does).
