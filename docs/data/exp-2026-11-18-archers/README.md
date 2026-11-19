# Experiment 2026-11-18: archers against the enemy's giants, their gold kept from the sighting (`ARCHERS`; over v21)

## Why

- The study of 2026-11-18 (`docs/data/study-2026-11-18-after-v21/`) chose this candidate. In the 637 Gold games of the
  play (v21's 371 and the 266 of v20 its rule would not change) the opponent trains giants in 190: they hold 85 of the
  219 losses and 53 of the 81 deaths. The result there turns on the own towers the giants take (82.6 % won with one or
  two lost, 41.5 % with three or more; 3.96 a giant game), and the bot has no answer: at the start of the first giant's
  training it holds 42 gold, below an archer release's 100 in every one of the 190 games.
- The study's pilot (the flags of its `pilot.patch`): `ARCHERS=1,ARCHER_HOLD=1` against the giant boomer `gboom` +4.71 pp
  (+3.12..+6.30) on development sets 1-4 (2,000 maps; +7.05 on set 1, where the arm was picked, +2.90, +2.45 and +6.45
  on sets 2-4) and +2.19 pp (+1.04..+3.33) against `rival1`; no map of the mirror and no game against the flood opponent
  changes. In 200 probe games against `gboom` the own towers lost a giant game fall from 4.35 to 1.96 and our queen's
  deaths from 27.5 % to 17.0 %, for 2.0 knight releases fewer a game and the kills of its queen at 27.5 % for 33.0 %. On
  the proxy's 2,245 third-party scripts (v11-v19's Gold games) 429 change: +2.79 ± 1.49 HP at the script's end, 6 deaths
  for 14, nothing on turns 0-49.
- The user's "Да, начинай" (2026-11-18), for the archers alone (leaving an enemy tower's range is not in this candidate).

## A fact found before the arms were written (`gbarracks.py` → `gbarracks.txt`)

In the play's 637 Gold games an enemy giant barracks is built in 211. **In 21 of them (10.0 %) it never trains a giant**
(YALOKGAR 9, Yizhi1026 4, eight others once): it stands idle for 150 turns or more in seven games and for under 30 turns
in six. Where a giant is trained (190 games) its training starts 9 / 14 / 20 turns after the barracks (quartiles; 29 at
90 %, 35 at 95 %) and later than 40 turns in five games (45, 52, 57, 78, 79). The pilot's hold keeps the archers' 100
gold unspent from the sighting until the first archers are in training, which is for the rest of such a game. Hence the
hold's limit below (arm V). The giant barracks is built before turn 50 in 26 of the 211 games (the earliest on turn 36).

## The flags (`cr.bot.current.Params`; `arms.patch`: the working tree's diff of `src/` against a885694 during the development runs, sha256 `dba4c314…`)

The pilot's flags as they were (all off: `current` plays as v21), and two new ones:

- `ARCHERS=1`: while no own archer barracks stands and an enemy giant barracks stands or an enemy giant is out, an archer
  barracks on the free site nearest the queen under an own tower's cover (none: the free site nearest the midpoint of
  the queen and home), before the hold and the ladder's next site; on a free site she touches it comes after the first
  mines and a knight barracks the ladder wants and before the income's mines and the towers; not in `LATE_HOLD`'s hold.
  Archers are trained before knights while enemy giants are out or an enemy giant barracks trains and fewer than two own
  archers a giant are alive or in training; while they are wanted and their gold is short, nothing else trains.
  `RoutePlanner`'s prediction of the ladder counts knight barracks only.
- `ARCHER_HOLD=1`: the knights leave the archers' 100 gold unspent from the sighting of an enemy giant barracks or giant,
  whether an own archer barracks stands or not, until the first archers are in training. (`=2`: whenever no own archer is
  alive or in training; the pilot's set 1 read it as giving the gain back.)
- `ARCHER_PER_GIANT=2`: two releases of archers a giant. `ARCHER_OUT`, `ARCHER_PRIO`, `ARCHER_SAVE`: the pilot's other
  forms, not arms here (set 1: half the gain or less).
- **New, `ARCHER_HOLD_TURNS=N`** (0: no limit): the hold of `ARCHER_HOLD=1` ends N turns after the first sighting of an
  enemy giant barracks while no enemy giant has been seen in training or out, and is back once one is.
- **New, `ARCHER_SITE=1`**: the archer barracks' site is the covered free site nearest the own tower the giant will reach
  first (the own tower nearest an enemy giant that is out, else nearest the enemy giant barracks) instead of the one
  nearest the queen; a free site she touches gets the archer barracks only if it is that site. The reason to try it: an
  archer walks to the nearest enemy creep, whatever its kind, and to its own queen while there is none
  (`cr.core.Rules.moveCreep`), so archers that come out beside the queen may stay with the knights around her.

## Hypothesis

Against an opponent that trains giants, two archers that start training with the giant kill it at about the time it
reaches the first own tower, so the towers and with them the queen survive the late waves; the 100 gold kept from the
sighting is what makes the archers start on time, and it costs about one knight release and a half. The rule changes no
game against an opponent that builds no giant barracks.

Predictions for the fresh development maps (sets 5-8; the pilot ran sets 1-4), written before any run on them:

- no arm changes a map of the mirror or a game against the flood opponent;
- H against `gboom` +2.5..+6 pp, against `rival1` +1..+3.5 pp;
- V (the hold's limit of 40 turns) within 1 pp of H against both: `gboom`'s first giant starts training 16 turns after
  its barracks at the median, so the limit acts in few local games;
- A (no hold) 1 to 3 pp below H against `gboom` and level with it against `rival1`;
- H2 (two releases a giant) within 2 pp of H against both;
- S (the site beside the giant's first tower) unknown, within 3 pp of H against both;
- the mechanism against `gboom` on fresh maps: the own towers lost a giant game 4.3 → 1.5..2.5, our queen's deaths
  27 % → 15..21 %, our knight releases about 2 fewer a game, the kills about 5 points fewer;
- the proxy on the development scripts: H repeats the pilot (429 changed, +2.79 ± 1.49 HP at the end, 6 deaths for 14);
  V differs from H on fewer than 80 scripts, with the HP at the end within 2 of H's on them;
- G6 on v21's 367 scripts will read 0.00..+0.05 HP on turns 0-49 and the contact turns under an own tower within half a
  point of v21's;
- the arena (inferred, the study's): +0.1..+0.3 rating points.

## Arms (`current?…`, control v21)

| arm | parameters | what it is |
| --- | --- | --- |
| H | `ARCHERS=1,ARCHER_HOLD=1` | the pilot's form: the gold kept from the sighting until the first archers train |
| V | `ARCHERS=1,ARCHER_HOLD=1,ARCHER_HOLD_TURNS=40` | H with the hold ending 40 turns after the sighting while no giant has been trained |
| A | `ARCHERS=1` | no hold |
| H2 | `ARCHERS=1,ARCHER_HOLD=1,ARCHER_PER_GIANT=2` | two releases of archers a giant |
| S | `ARCHERS=1,ARCHER_HOLD=1,ARCHER_SITE=1` | the archer barracks beside the tower the giant will reach first |

The limit's 40 turns are read off `gbarracks.txt` (97.4 % of the first giants start within it) and not tuned.

## Opponents beside the panel (specs of the field ladder, no new code)

| name | spec | what it is |
| --- | --- | --- |
| `gboom` | `rival1?TOWERS=2,INCOME=15,GIANT_TURN=50` | the giant boomer of the study, with the Gold giant users' fingerprint: the giant barracks on 54 / 62 / 73, 1.98 giants a giant game; v21 scores 0.691-0.714 |
| `flood` | `rival1?GIANTS=0,TOWERS=2,INCOME=15` | the flood opponent of the study of 2026-11-17: no giants |
| `rush6` | `field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6` | the barracks-first opponent of the study after v20: no giants |

`rival1` (G5's opponent) trains giants in 85 % of its games, late (its barracks on turn 104). They are not P2 gates; the
experiment reports them beside the gates.

## Runs

- **Development sets**: seeds BASE + 397 k, k < 500, both seats, BASE 5, 6, 7, 8 (2,000 maps no archer arm has played;
  all seeds below 200,000) and BASE 1 for the identity with the pilot. In process at 8 threads and 50 ms, nothing else
  running. Every arm against v21 (direct; v21's mirror for the maps changed), `gboom`, `rival1` and `flood`, with v21's
  own series as the controls; `tools/bench_pair.py` direct and common, pooled by the wave-lead experiment's `pool.py`
  (`sweep.sh`, `dev.sh`, `pooled.sh`, `sets_table.py`).
- **Guards for H and V**: `field`, `rival` (R0) and `rush6` on set 5, `boss` on set 1 (a process: 2 threads, 200 ms),
  each paired with v21's series.
- **The proxy on the development scripts**: `cgCounter` with v21 and the arms on the 2,245 Gold scripts of v11-v19, paired
  with v21 by script (`proxy.sh`; the scan of the study after v20 and the study's `proxy_split.py`). v20's scripts are
  the control's own play (the home-script bias) and v21's own 367 are G6's: neither is read before the screen. For H
  the proxy's numbers are a repeat of the pilot's games, for the other arms a test.
- **The mechanism**: the study probe in local mode against `gboom` on 200 fresh maps (5 + 397 k, both seats), beside
  v21's profile (`mech.sh`; the study's `oppprofile.py`).

## The bar for the arm that goes to the screen (written before the runs on the fresh maps)

1. **Identity and G0**: with the flags off `current` plays as v21 (`MainBotTest`); H on set 1 repeats the pilot's series
   game for game against `gboom` and `rival1` (the late-hold experiment's `same_games.py` on the study's reports); no
   error, timeout or extra line of the candidate in any series; the slow turns of the 8-thread runs are judged at the
   screen by a quiet repeat at 2 threads.
2. **The mirror on the fresh maps** (sets 5-8, 2,000 maps): fewer than 10 % of the maps changed (a targeted fix by P2)
   and S at 0.500 or above.
3. **`gboom` on the fresh maps**: a delta of +2.5 pp or more with its lower 95 % bound above 0.
4. **`rival1` on the fresh maps**: a delta of +1 pp or more.
5. **Guards**: the deltas against the flood opponent (sets 5-8), `field`, `rival` (R0), `rush6` and `boss` each at −1 pp
   or above, paired by map.
6. **The proxy** (2,245 development scripts, paired with v21): on the scripts changed the queen's HP at the script's
   end not below v21's; the deaths not above v21's 14; the HP to knights on turns 0-49 over all scripts not more than
   0.1 above v21's and on turns 50-99 on the scripts changed not more than 0.5 above; the opponent's script off the
   record before turn 50 in fewer than 20 % of the scripts.
7. **The mechanism** (the probe against `gboom`): the own towers lost to giants a giant game at least 1.5 below v21's;
   our queen's deaths not above v21's.
8. **Tripwires**, each failing an arm whatever its score: against `gboom` our knight releases a game more than 3 below
   v21's or the kills of its queen more than 10 points below (the pilot: −2.0 and −5.5 points); the artifact above
   100,000 characters.

**The form** (one arm goes to the screen). The main arm is V if it is level with H in local games: V less H on the same
fresh maps at −0.5 pp or above against `gboom` and against `rival1`; otherwise H. Another arm (A, H2, S) replaces the
main arm only if it is better on the fresh maps, paired with it on the same maps: 1.5 pp or more above against `gboom`
with that difference's lower bound above 0, and not more than 1 pp below against `rival1`. Of several such arms, the one
with the largest gain against `gboom`. If the main arm fails a bar that another arm passes, that arm goes on; if no arm
passes every bar, nothing is screened and the line is recorded as it stands.

## The screen (the plan, written before the development runs)

P2 as a **targeted fix** on PV3 screen block 15 (seeds 1015000000 + 397 i, i < 2000, both seats), one arm: the direct
match against v21 with the mirror (fewer than 10 % of the maps changed; S ≥ 0.500), G2 `boss` (500 maps; Δ ≥ −1 pp), G0
from every candidate series (by quiet repeats at 2 threads where an 8-thread run has slow turns), the regression test
and G6 by `tools/proxy_pair.py gate` on v21's 367 Gold scripts (control and measure v21). G4 `field` and G5 `rival1` are
run as for a strategy candidate (Δ ≥ −2 pp), as for the targeted fixes of 2026-11-07 and 2026-11-18. Beside the gates and
not among them: `gboom`, the flood opponent and `rush6` on the block. `screen.sh`; the block goes into
`docs/data/seed-ledger.json`.

A targeted fix that passes by the letter is not adopted for that alone (`docs/local-screen.md`: the archers of
2026-11-06 changed no map of the mirror and gained nothing against R0): what stands for this one is its gain against
the opponents that train giants and on the proxy's third-party scripts, which the bar above asks for before the screen.

## Results on the development seeds

Raw reports: `replays/bench/exp-2026-11-18-archers/` (gitignored; reproduced by `dev.sh`, `proxy.sh` and `mech.sh` with
`arms.patch` applied to a885694). Tables: `sweep.txt` (by set), `pool.txt` (sets 5-8 pooled), `pool-many.txt`,
`proxy-table.txt` and `proxy-dev.txt`, `mech-gboom.txt`, `mech-gboom4.txt`.

### The arms on the fresh maps (sets 5-8 pooled: 2,000 maps, both seats)

v21's own scores there: 0.6835 against `gboom`, 0.7997 against `rival1`, 0.8011 against the flood opponent. The
opponents' columns are the arm's score less v21's on the same maps, in percentage points with the 95 % interval by maps.

| arm | S against v21 (maps changed) | `gboom` | `rival1` | flood | our queen's deaths against `gboom` (v21: 25.5 %) |
| --- | --- | --- | --- | --- | --- |
| V `…,ARCHER_HOLD_TURNS=40` | 0.5000 (0) | **+6.28** (+4.60..+7.95) | **+2.74** (+1.52..+3.96) | 0.00 (no game changes) | 17.2 % |
| H `ARCHERS=1,ARCHER_HOLD=1` | 0.5000 (0) | +6.28 (+4.60..+7.95) | +2.67 (+1.45..+3.90) | 0.00 | 17.2 % |
| A `ARCHERS=1` | 0.5000 (0) | +4.61 (+3.02..+6.21) | +1.43 (+0.30..+2.55) | 0.00 | 18.9 % |
| H2 `…,ARCHER_PER_GIANT=2` | 0.5000 (0) | +6.91 (+5.19..+8.63) | +1.82 (+0.60..+3.05) | 0.00 | 15.2 % |
| S `…,ARCHER_SITE=1` | 0.5000 (0) | +6.00 (+4.38..+7.62) | +1.12 (−0.11..+2.36) | 0.00 | 17.4 % |

- By set V gains +6.25, +7.20, +6.10 and +5.55 pp against `gboom` (every set's lower bound is above +2.2) and +4.10,
  +3.70, +3.00 and +0.15 pp against `rival1`. Against `rival1` our queen's deaths fall from 6.4 % to 3.1 %.
- An arm less H on the same maps: V +0.00 (−0.07..+0.07) against `gboom` and +0.06 (−0.01..+0.14) against `rival1`;
  A −1.66 (−2.93..−0.39) and −1.25 (−2.13..−0.37); H2 +0.64 (−0.36..+1.64) and −0.85 (−1.51..−0.19); S −0.27
  (−1.41..+0.86) and −1.55 (−2.37..−0.73).
- The hold's limit acts in few local games: both giant opponents train their first giant soon after the barracks.
  The hold itself is worth 1.7 pp against `gboom` and 1.3 pp against `rival1`. Two releases a giant are no better than
  one (level against `gboom`, below against `rival1`). The site beside the giant's first tower is no better than the
  site nearest the queen against `gboom` and worse against `rival1`.
- No error, timeout or extra line on either side in the 130,000 games of the development reports. The slow turns of
  the 8-thread runs (up to 25 games in an arm's series, up to 20 in v21's own) are left to the screen's quiet repeats.

### Identity

- With the flag off `current` plays as v21 (`MainBotTest.withDefaultsCurrentPlaysAsV21`).
- H on set 1 repeats the study's pilot game for game against `gboom` and `rival1` (0 of 1,000 games differ in each; the
  late-hold experiment's `same_games.py`), as does v21's own series against `gboom`.

### Guards (arms V and H beside v21's series, paired by map; the two arms give the same numbers)

| opponent | maps | v21 | the arm | delta |
| --- | --- | --- | --- | --- |
| the flood opponent | sets 5-8, 2,000 | 0.8011 | the same games | 0.0000 |
| `field` (G4's) | set 5, 500 | 0.995 | the same games | 0.0000 |
| `rival` (R0; giants in 85 % of its games) | set 5, 500 | 0.9660 | 0.9795 | +0.0135 (+0.0022..+0.0248) |
| `rush6` | set 5, 500 | 0.957 | the same games | 0.0000 |
| `boss` (G2's; a process, 2 threads) | set 1, 500 | 1.000 | the same games | 0.0000 |

### The proxy on the development scripts (2,245 Gold scripts of v11-v19, paired with v21)

`proxy-dev.csv` (sha256 `ffa7ddcd…`, 13,470 rows: v21 and the five arms). "Changed" are the scripts where the arm's row
differs from v21's (the scripts where the opponent builds a giant barracks); the columns after it are the arm less v21 on
the changed scripts.

| arm | changed | the queen's HP at the script's end | HP to knights, turns 50-99 | HP to knights from turn 100 | dealt from turn 50 (biased) | deaths on the changed scripts (v21: 14) | HP to knights on turns 0-49, all scripts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V | 428 | **+2.85 ± 1.49** | +0.09 ± 0.25 | −3.08 ± 1.40 | −3.46 ± 1.50 | 6 | +0.00 |
| H | 429 | +2.79 ± 1.49 | +0.09 ± 0.25 | −3.06 ± 1.40 | −4.56 ± 1.50 | 6 | +0.00 |
| A | 397 | +0.84 ± 1.69 | +0.11 ± 0.26 | −1.13 ± 1.60 | −4.19 ± 1.55 | 11 | +0.00 |
| H2 | 429 | +2.93 ± 1.43 | +0.06 ± 0.25 | −3.28 ± 1.32 | −6.56 ± 1.51 | 4 | +0.00 |
| S | 427 | +1.67 ± 1.57 | +0.05 ± 0.22 | −2.01 ± 1.48 | −4.01 ± 1.47 | 10 | +0.00 |

- H's rows repeat the pilot's (the same games). V against the giant users of v21's day (208 scripts): +5.48 ± 2.59 HP
  at the end, 4 deaths for 12.
- **V less H: 73 scripts differ** (3.3 %; 22 of them against the giant users): the HP at the script's end +0.33 ± 0.66,
  no death on either side, and the damage dealt from turn 50 on +6.56 ± 3.31 (biased, but the sign is the knights the
  limit gives back where the giant barracks trains late or never).
- A less H: −2.78 ± 1.46 HP at the end on 310 scripts, 8 deaths for 3. S less H: −2.03 ± 1.54 on 238 scripts, 6 deaths
  for 2. H2 less H: +0.38 ± 1.28 on 164 scripts, with 5.2 HP less dealt.
- Over all 2,245 scripts with V: 32 deaths for v21's 40; the contact turns of turns 0-99 under an own tower 99.95 % for
  99.97 %; the opponent's script off the record before turn 50 in 363 scripts (16.2 %), as with v21.

### The mechanism against `gboom` (the probe: 200 fresh maps 5 + 397 k, both seats, 400 games; `mech-gboom.txt`)

| measure | v21 | V | H | A |
| --- | --- | --- | --- | --- |
| won (a draw a half) | 0.641 | 0.730 | 0.730 | 0.743 |
| our queen's deaths | 28.2 % | 18.0 % | 18.0 % | 18.2 % |
| the kills of its queen | 35.8 % | 27.5 % | 27.3 % | 27.0 % |
| games that reach turn 250 | 36 % | 55 % | 55 % | 55 % |
| own towers lost to giants a giant game | 4.26 | 1.75 | 1.75 | 2.25 |
| giant games with no tower lost (of about 370) | 26 | 141 | 140 | 87 |
| a giant on the board, turns | 45.0 | 27.9 | 28.0 | 31.7 |
| the first archers' training after the first giant's (quartiles) | – | 1 / 5 / 12 | 1 / 5 / 12 | 14 / 21 / 29 |
| archer releases a game with an archer barracks | – | 1.45 | 1.46 | 1.23 |
| our knight releases a game | 8.6 | 7.0 | 7.0 | 7.2 |
| HP to knights over the game; HP dealt | 29.4; 41.5 | 22.0; 34.4 | 22.0; 34.4 | 22.1; 35.0 |
| the opponent's income at turn 100; its knight releases | 6.5; 12.4 | 8.6; 16.1 | 8.6; 16.2 | 7.3; 15.8 |

The archer barracks stands 8 / 14 / 21 turns after the giant barracks (turn 65 / 76 / 95), in 367 of the 400 games.
With the gold kept the archers start with the giant; without it 14 / 21 / 29 turns later, when the gold is there. The
price is the study's: 1.6 knight releases a game, 8 points of kills, and a richer opponent (fewer of our knights reach
its mines, and the games last longer).

### More giants (added after the bar was written; `pool-many.txt`, `mech-gboom4.txt`)

`gboom` trains two giants at most. The same ladder with four at most (`gboom4`: `…,GIANTS_MAX=4`) and with no limit
(`gboomN`: `…,GIANTS_MAX=0`), sets 5 and 6 (1,000 maps), paired with v21 (0.7385 and 0.8515 there):

| arm | `gboom4` | `gboomN` |
| --- | --- | --- |
| V | +1.00 (−1.36..+3.36); deaths 22.5 % → 17.6 % | +0.55 (−1.35..+2.45); deaths 11.8 % → 6.6 % |
| H2 | +1.95 (−0.49..+4.39); deaths 22.5 % → 14.4 % | −1.45 (−3.40..+0.50); deaths 11.8 % → 5.1 % |

Against `gboom4` in 400 probe games (3.6-3.8 giants a giant game): own towers lost a giant game 6.11 → 2.59, deaths
25.0 % → 17.5 %, 2.21 archer releases a game, our knight releases 9.4 → 6.8, and the kills 43.0 % → 27.3 %. The answer
holds the towers against every giant; what it gains in deaths it pays back in kills, because every further giant costs
another 100 gold of knights. No loss, and no gain shown, where the opponent trains four giants or more.

### The predictions

Held: no map of the mirror and no game against the flood opponent changes; `rival1` +2.67 pp for H (predicted
+1..+3.5); V within 1 pp of H (+0.00 and +0.06); A 1 to 3 pp below H against `gboom` (−1.66); H2 within 2 pp of H
(+0.64, −0.85); S within 3 pp of H (−0.27, −1.55); the towers lost a giant game 4.26 → 1.75 (predicted 1.5..2.5), the
deaths 28.2 % → 18.0 % (15..21 %), the knight releases −1.6 (about 2); the proxy for H a repeat, V differing from H on
73 scripts (fewer than 80) with +0.33 HP at the end (within 2). Missed: H against `gboom` +6.28 pp for the predicted
+2.5..+6 (0.28 above its top); A against `rival1` 1.25 pp below H (predicted level); the kills 8.3 points fewer for
the predicted 5.

### The bar and the form

| # | bar | arm V | |
| --- | --- | --- | --- |
| 1 | identity; no error, timeout or extra line | as above | pass |
| 2 | the mirror: fewer than 10 % of the maps changed, S ≥ 0.500 | 0 of 2,000 maps, S 0.5000 | pass |
| 3 | `gboom`: +2.5 pp or more, lower bound above 0 | +6.28 (+4.60..+7.95) | pass |
| 4 | `rival1`: +1 pp or more | +2.74 (+1.52..+3.96) | pass |
| 5 | guards: −1 pp or above | flood, `field`, `rush6` and `boss` 0.0000; R0 +1.35 | pass |
| 6 | the proxy: the HP at the script's end not below v21's; deaths not above 14; turns 0-49 over all scripts not more than 0.1 above; turns 50-99 on the changed scripts not more than 0.5 above; off the record before turn 50 in under 20 % | +2.85 ± 1.49; 6; +0.00; +0.09 ± 0.25; 16.2 % | pass |
| 7 | the mechanism: towers lost a giant game at least 1.5 below v21's, deaths not above | 1.75 for 4.26; 18.0 % for 28.2 % | pass |
| 8 | tripwires: knight releases not more than 3 below, kills not more than 10 points below, the artifact within 100,000 characters | −1.6; −8.3 points; 95,063 characters | pass |

**The form: V.** It is level with H in local games (V less H +0.00 pp against `gboom`, +0.06 pp against `rival1`; the
rule asked for −0.5 pp or above), so the hold carries its limit. No other arm replaces it: H2 is 0.64 pp above against
`gboom` (under 1.5, the difference's lower bound below 0) and 0.85 pp below against `rival1`; A and S are below it
against both.

### The flag after the selection

With V selected, the flag was reduced to one parameter before the screen (`candidate.patch`: the working tree's diff of
`src/` against a885694 as the screen ran it, sha256 `c7352014…`):

- **`ARCHERS`** (0: off, `current` plays as v21; N > 0: the rule, with the hold ending N turns after the first sighting
  while no enemy giant has been seen in training or out; **40 is arm V**). `ARCHERS=250` is arm H in effect.
- Gone from the code: `ARCHER_HOLD` (no hold: arm A; the reserve always kept), `ARCHER_HOLD_TURNS` (now `ARCHERS`
  itself), `ARCHER_PER_GIANT` (H2), `ARCHER_SITE` (S), `ARCHER_OUT`, `ARCHER_PRIO` and `ARCHER_SAVE` (the pilot's).
  `RoutePlanner`'s prediction of the ladder counts knight barracks only, flag or no flag (v21 builds no other kind).
- `current?ARCHERS=40` repeats arm V game for game in the six series replayed (`final.sh`: set 5 against `gboom`,
  `rival1`, v21 and the flood opponent, set 6 against `gboom`, set 7 against `rival1`: 6,000 games, none differs) and
  row for row on the proxy's 2,245 development scripts (`proxy_same.py` on the screen's `proxy.csv`).
- The regression tests (`StrategyParamsTest`, both seats):
  - `archersBuildTheirBarracksOnceAGiantBarracksIsSeen`: with an enemy giant barracks or a giant out, the archer
    barracks on the covered free site nearest the queen where v21 builds a tower, before `LADDER_CLEAR`'s hold and the
    ladder's own site; not for an enemy knight barracks, not once an own archer barracks stands, not on a site under
    an enemy tower, not in `LATE_HOLD`'s hold, after a knight barracks the ladder wants; the touch rule builds it on a
    free site she touches; with no free site under cover, the one nearest the midpoint of her and home.
  - `archersTrainBeforeTheKnightsAndTheirGoldIsKeptFromTheSighting`: the knights leave 100 gold from the sighting; the
    hold ends 40 turns after it while no giant has been trained; a giant in training asks for the archers, and nothing
    else trains on 99 gold; the archers first and the knights on the rest; one release a giant; no hold once the first
    archers are in training; a second giant gets its own release; with a giant seen in training the limit does not end
    the hold.
  - `BotFactoryTest` reads the live defaults as v21's with `ARCHERS=0`.

## The screen: results (`screen-15/screen.txt` and `quiet.txt` in `replays/bench/exp-2026-11-18-archers/`; `g1.json`, `g2.json`, `g4.json`-`g6.json`, `gboom.json`, `flood.json`, `rush6.json`)

PV3 screen block 15 (its number read from `docs/data/seed-ledger.json` before the run, the entry written after it),
`current?ARCHERS=40` against v21, the local champion and the selected version; one series at a time, then the quiet
repeats.

| gate | series | result |
| --- | --- | --- |
| direct (targeted fix) | 2,000 maps against v21; the v21 mirror for the maps changed | **S 0.5000, 0 of 2,000 maps changed**: 1,764 wins, 472 draws and 1,764 losses, the mirror's games; **pass** (S ≥ 0.500, fewer than 10 % changed) |
| G2 boss | 500 maps, 3 threads at 200 ms, paired with v21's series | 1.0000 against 1.0000, Δ 0.0000, no game differs (`boss` trains no giants); **pass** (Δ ≥ −1 pp) |
| G3 old | skipped (no `old`) | recorded |
| G4 field | 2,000 maps, paired with v21's series | 0.9956 against 0.9956, Δ 0.0000, no game differs; **pass** |
| G5 rival1 | 2,000 maps, paired with v21's series | 0.8217 against 0.8105, **Δ +0.0112 (−0.0010..+0.0235)**; 3,265 wins, 44 draws and 691 losses against 3,226, 32 and 742; our queen's deaths 2.97 % for 6.17 %; **pass** (Δ ≥ −2 pp) |
| G6 replay proxy | `cgCounter` with v21 and the arm on the 2,905 Gold scripts of v11-v21 (`screen-15/proxy.csv`, sha256 `ca298c2cc68d362928e6e649777a9c6ff8acf731610b4b32574202aea71f3d9c`, 5,810 rows), `tools/proxy_pair.py gate`, measured on v21's 367 scripts | the HP to knights on turns 0-49 **+0.005 (−0.005..+0.016)** against the limit +0.5 (v21's level 4.37); turns 0-99 −0.016 (−0.152..+0.120), 50-99 −0.022 (−0.157..+0.113); the contact turns under an own tower 99.99 % against 99.99 %; the opponent's script off the record before turn 50 in 0.0 % of the scripts (1.1 % by turn 75), so the gate is read; on the 2,538 other scripts +0.002 (−0.002..+0.005) on turns 0-49; **pass** |
| regression tests | `StrategyParamsTest.archersBuildTheirBarracksOnceAGiantBarracksIsSeen`, `archersTrainBeforeTheKnightsAndTheirGoldIsKeptFromTheSighting` | pass, both seats |
| G0 | every candidate series | no error, timeout or extra line in 25,000 games (the series beside the gates included); the slow turns at 8 threads (`field` 1, `rival1` 18, `gboom` 15, flood 16; none in the direct match or against `boss` and `rush6`) repeated at 2 threads (the wave-lead experiment's `quiet.sh`, `*-quiet.json`): the same 16,000 games (0 differ), no slow turn; **pass** |
| `gboom`, beside the gates | 2,000 maps, paired with v21's series (`gboom.json`) | 0.7664 against 0.7037, **Δ +0.0626 (+0.0465..+0.0788)**; 3,060 wins, 11 draws and 929 losses against 2,808, 14 and 1,178; our queen's deaths 15.5 % for 23.9 % |
| flood, beside the gates | 2,000 maps, paired with v21's series (`flood.json`) | 0.7993 against 0.7993, Δ 0.0000, no game differs |
| `rush6`, beside the gates | 2,000 maps, paired with v21's series (`rush6.json`) | 0.9460 against 0.9460, Δ 0.0000, no game differs |

**The candidate passes P2 as a targeted fix** (G0, S ≥ 0.500 with no map of the mirror changed, `boss`, the regression
tests, G6; G4 and G5 beside them) **and is the local champion by P2.** One arm went to the block, so there is no final
evaluation (P2 as amended on 2026-11-14). P2's upload recommendation (S ≥ 0.60) does not apply to a fix that leaves the
mirror alone; G6's expected points, recorded as context (PV7): +0.01, which is the proxy saying that it does not see
this rule: it judges turns 0-49, and the rule acts after them. The predictions for the screen held: G6 +0.005 HP on
turns 0-49 (predicted 0.00..+0.05) with the cover unchanged (within half a point).

### G6 in detail: v21's own Gold games (`proxy-v21.txt`: `proxy_table.py --only v21` on the screen's `proxy.csv`)

- The candidate's lines differ from the record in 127 of the 367 scripts (the games with an enemy giant barracks), and
  123 of them change a measured column. On turns 0-49 nothing moves (+0.01 ± 0.01 HP over all scripts): the giant
  barracks is built before turn 50 in 26 of the play's 211 games with one, and the walk to the archer barracks' site
  costs no HP there. On turns 50-99 of the changed scripts −0.07 ± 0.40 HP.
- **Not read from these scripts**: the script's end (+14.2 HP, 6 deaths for 34 on the changed scripts). v21's scripts
  are the control's own play: v21 stays on the record and dies where the recorded queen died, while the candidate
  leaves the record (the home-script bias; the study of 2026-11-17). The third-party scripts above are the reading:
  +2.85 ± 1.49 HP and 6 deaths for 14.
- The arm on the development scripts repeats arm V row for row (0 of 2,245 scripts differ from `proxy-dev.csv`), so the
  reduction of the flag changed no proxy game either.

## What it means and what is open

- **The block repeats the development maps.** `gboom` +6.28 pp on the fresh sets → +6.26 pp on the block (v21's own
  score there 0.7037 for 0.6835); no game of the mirror, `field`, `boss`, `rush6` or the flood opponent changes.
  `rival1` came out lower on the block: +1.12 pp (−0.10..+2.35) for +2.74 on the fresh sets and +2.19 in the pilot;
  the deaths there halve on the block as on the sets (6.2 % → 3.0 %). Over the pilot's four sets (arm H), the four
  fresh sets and the block (6,000 maps) the form is +5.8 pp against `gboom` and +2.0 pp against `rival1`.
- **What the fix is worth is read off the opponents that train giants**, not off the gates: by P2's letter a change
  that leaves the mirror alone passes with S 0.500, and G6 cannot see a rule that acts after turn 50. Three
  instruments agree on the direction and roughly on the size: against the calibrated giant boomer the towers lost to
  giants fall from 4.3 to 1.8 a giant game and our queen's deaths by a third, for +6 pp; against R1 and R0, whose
  giants come late, +1 to +3 pp; on 428 third-party Gold scripts +2.85 ± 1.49 HP at the script's end and 6 deaths for
  14.
- **The price is real and larger where the opponent defends badly**: 1.6 knight releases a game against `gboom` and 8
  points of kills (35.8 % → 27.5 %); with four giants 2.6 releases and 16 points of kills, and the gain is gone
  (+1.0 pp, −1.4..+3.4). In Gold we kill the queen in 16 % of the giant games, so there is less to give up there than
  against `gboom` (33-36 %); 54 of the play's 190 giant games had three giants or more.
- **Expected on the arena** (inferred, the study's count): the giant games are 30 % of the games and are won 55 %;
  two to six points more there are 0.6-1.8 % of all games, about +0.1..+0.3 rating points. Three placements cannot
  show that (M 2.46): P1 can say "not clearly worse" and no more. What the candidate's own games would show is sharper:
  the own towers lost a giant game (3.96 now), the deaths in the giant games (27.9 %), the kills there (16 %), and the
  archers' start against the giant's (the proxy and the probe say 1 / 5 / 12 turns after).
- **What no instrument here shows**: how the Gold players answer archers (the proxy's opponent does not react;
  locally `gboom` trains its giants whatever stands); archers drawn away by a flood of knights (an archer walks to the
  nearest enemy creep; 3.4 enemy knights are out while a giant is, and Gold's floods are heavier than `gboom`'s); the
  second giant, which comes 65 turns after the first in Gold (25 against `gboom`) and finds no gold kept for it; the
  21 games in 211 where the giant barracks never trains, in which the archer barracks is built for nothing and the
  hold costs 40 turns of knights.
- **Left out by the form rule**: no hold (A: 1.7 pp less against `gboom`, 1.3 pp less against `rival1`, 2.8 HP less on
  the proxy); two releases a giant (H2: level, and worse against a stream of giants); the site beside the giant's
  first tower (S: no better locally, 2.0 HP worse on the proxy); the hold without its limit (H: the same games
  locally; the limit is for the 10 % of the giant barracks that train nothing).
- The defaults, the freeze (v22) and the upload are the user's decisions.

## Checks and files

- **The artifact as a process** (informational; a freeze repeats it): `./gradlew procCheck -Pparams=ARCHERS=40` against
  v01 (`-PseedBase=5000`), `boss` (`-PseedBase=6000`) and `rival1` (`-PseedBase=7000`: a giant user, so the rule acts),
  30 maps each: 60/60, 60/60 and 52/60 wins, `sameAsCurrent` 180/180, no timeout, no SLOW line, later turns at most 8.5
  ms (artifact `26a4dbc5…44dd`, 95,063 characters of 100,000, build `b81228c2`, config `82e74f3a`; not kept:
  `build/submit` is rebuilt by the next `submit`).
- **Tests**: `./gradlew test --rerun` in the worktree, 179 tests, 0 failures; the four that need recorded games were
  skipped there and pass once their five games are copied from the main checkout (`replays/arena/v01/bronze/upload-01`
  913027383 and 913027389, `v04/bronze/upload-02` 915331914, `v16/gold/upload-01` 921353520 and 921353522). The new
  ones are `StrategyParamsTest`'s two; `BotFactoryTest` reads the live defaults as v21's with `ARCHERS=0`.
  `python -B -I -m unittest discover -s tools/tests`, 92 OK; the visualizer's tests, 18 pass.
- **Raw files** (gitignored, 225 MB, 201 files; copied to the main checkout's `replays/bench/exp-2026-11-18-archers/`): `dev-1` and
  `dev-5` .. `dev-8` (the sweep's reports, `sweep.txt`, `runs.txt`; the guards' reports and `guards.txt` in `dev-1` and
  `dev-5`; the many-giants reports and `many.txt` in `dev-5` and `dev-6`), `final/` (the six series of the reduced
  flag), `proxy-dev.csv`, `probe/` (the six local probes), `screen-15/` (the screen's reports, their quiet repeats,
  `proxy.csv`, `screen.txt`, `quiet.txt`). Everything is reproducible from the revision (a885694 with `arms.patch` for
  the development runs and `candidate.patch` for the screen; the reports record the status and the sha256 of the
  changes), the seeds and the replays.
- Through the experiment the flag was in `current`, off by default (`current` played as v21), and `git diff -- src`
  was `candidate.patch` byte for byte after the checks.
- **A trial run of the whole suite with the candidate as the default** (`ARCHERS = 40` set by hand in
  `cr.bot.current.Params`, then restored from a copy, byte for byte): 3 failures of 179. One is the chain the freeze
  rewrites (`BotFactoryTest.frozenSnapshotIsIndependentOfLiveDefaults`). The other two assume a bot without the rule
  and would spell it out as `ARCHERS=0` before a freeze: `StrategyParamsTest`'s `ANCHOR_PLAIN`, whose position closes
  the first-wave window with an enemy giant barracks (`waveAnchorKeepsTheTowerTargetsBack` expects a tower where the
  rule builds the archer barracks), and `CgAttributeTest`'s artifact of v16's rules on two recorded games.
  `MainBotTest`'s chain passes as it is: v01 and v02 build no giant barracks.
- To repeat: with `arms.patch` applied to a885694, `bash docs/data/exp-2026-11-18-archers/dev.sh`, then `pooled.sh`
  and `sets_table.py` for the tables and `proxy.sh` and `mech.sh` with the arms; with `candidate.patch` instead,
  `final.sh`, `ARM=ARCHERS=40 K=15 bash docs/data/exp-2026-11-18-archers/screen.sh` and the wave-lead experiment's
  `quiet.sh` on the four reports with slow turns. `gbarracks.py` needs the probes of the study of 2026-11-18.

## After the screen

The user's "Да, v22" (2026-11-19). Before the freeze:
- **The code is the screened one**: `git diff -- src/main` is `candidate.patch`'s part for the bot's sources, byte for
  byte. Nothing left `current` after the screen (the arms' other branches had left before it).
- **A trial run of the whole suite with v22's default** (`ARCHERS = 40` set by hand in `cr.bot.current.Params`, then
  restored from a copy, byte for byte): 3 failures of 179, one of them the chain the freeze rewrites
  (`BotFactoryTest.frozenSnapshotIsIndependentOfLiveDefaults`). The other two assumed a bot without the rule and now
  spell it out as `ARCHERS=0`:
  - `StrategyParamsTest`'s `ANCHOR_PLAIN`: one of its positions closes the first-wave window by turning the enemy
    barracks into a giant barracks (`waveAnchorKeepsTheTowerTargetsBack` expects a tower where the rule builds the
    archer barracks);
  - `CgAttributeTest`'s artifact of v16's rules: with the rule on it differs from one of its two recorded games on
    nine turns instead of on turn 0 alone.
  With the pins the trial run fails only the chain, and with v21's defaults all 179 tests pass, none skipped (the five
  recorded games copied into the worktree). `MainBotTest`'s chain needs nothing: v01 and v02 build no giant barracks.
- **A dry run of the freeze** (`tools/freeze.py ... --dry-run`): the transformations as for v18-v21. No rehearsal on a
  snapshot: the field changes its default for the first time, and the tool's one change since v21's freeze (the date
  of a wrapped champion bullet) has its own test.
- **Expected at the upload**: `playsAs` cannot tell v22 from v21 (nor from v20), because no mirror game differs, so
  `tools/arena.py follow v22` will print its warning about that. The artifact's bytes, the build marker of the first
  finished game and `cgAttribute` on the games against a giant barracks tell the builds apart.
- The arm is the `current` default and frozen as v22 by `tools/freeze.py` (the freeze's entry in `docs/DEVLOG.md`;
  `docs/STATUS.md`, the local champion). The upload is the user's decision: P2 passes the version as a targeted fix,
  which needs no upload of its own, and the expected +0.1..+0.3 points are an inference.

## On the arena (2026-11-19)

The user uploaded v22 three times in Gold (agents 6906593, 6906628 and 6908887), three whole placements: **23.41, 25.65
and 22.93** (ranks 7, 2 and 9 of 347), mean 24.00 against v21's 25.52; performance 24.20 ± 0.48 against 25.86 ± 0.42
(−1.66 ± 0.64). P1: not clearly worse by its rule (the mean is inside M; the performance is 2.6 SE below), v22
selected, no gain shown (`docs/arena-uploads.md`, Twentieth candidate). The expectation written above was +0.1..+0.3
points. **The arena moved −1.5, and as far as the games can tell the rule is not what moved it**: it acted in 89 of the
270 games, and the 181 games where v21 would print the same commands fell as far below the play's as those 89 did.

`arena.sh` (cgCounter for the forward check, the v13 study's probe on v22's 270 games, `cgAttribute -Pbot=v21` on them),
`arena.py` → `arena.txt`, `forward.json`.

- **The forward check (PV7) agrees**: on v22's own 267 scripts the recorded v22 less the proxy's v21 is +0.000 HP to
  knights on turns 0-49 (+0.000..+0.000) against G6's +0.005 (−0.005..+0.016). Neither judges this rule: its first
  command differs at turn 69 (the median; before turn 50 in 10 games, with the same HP).
- **The split by the rule** (a class's rating is fitted on its games; the play: v21's 371 games and the 266 of v20 the
  rule of the early barracks would not change):

  | games | v22 | the play | v22 less the play |
  | --- | --- | --- | --- |
  | the rule acted (v22) / a giant barracks in the game (the play) | 89: 44 won (49.4 %), 30 deaths, rated 23.30 ± 0.79 | 211: 122 won (57.8 %), 53 deaths, rated 24.72 ± 0.53 | −1.41 ± 0.95 |
  | the rule did not act: v21's commands / no giant barracks | 181: 117 won (64.6 %), 12 deaths, rated 24.72 ± 0.61 | 426: 296 won (69.5 %), 28 deaths, rated 26.06 ± 0.41 | −1.33 ± 0.74 |
  | the rule's own part: the difference of the two | | | −0.08 ± 1.21 in its games, −0.03 ± 0.40 over all games |

  The opponents rated the same in both sets of the first row (23.39 and 23.38). The second row is the day: the same
  commands against that day's field. Against the thirteen opponents both met five times or more, at v22's mix, the
  play's rates expect 70.3 wins of the 110 games without a giant barracks (v22: 58; TetraktysPhi 4 of 13 for the
  play's 10 of 13, 40R15T3 8 of 20 for 29 of 54) and 46.3 of the 84 with one (v22: 42).
- **The measures named before the upload** (the games with a giant in them: the play's 190, v22's 88):

  | measure | the play | v22 | the local probe against `gboom` (v21 → the arm) |
  | --- | --- | --- | --- |
  | the first archers' training after the first giant's (quartiles) | – | 1 / 7 / 13 | 1 / 5 / 12 |
  | our gold at the first giant's training | 42 | 88 (100 or more in 38 games) | – |
  | a giant on the board, turns | 40.2 | 27.7 | 45.0 → 27.9 |
  | own towers lost a giant | 1.90 | 1.24 | 2.18 → 0.89 |
  | giants a giant game | 2.08 | 2.74 | 1.96 → 1.97 (two at most) |
  | three giants or more, share of the giant games | 28 % | 50 % | none |
  | own towers lost to giants a giant game | 3.96 | 3.41 | 4.26 → 1.75 |
  | our knight releases a game | 9.6 | 6.9 | 8.6 → 7.0 |
  | the opponent's income at turn 100 | 6.2 | 8.6 | 6.5 → 8.6 |
  | our queen's deaths in the giant games | 27.9 % | 34.1 % | 29.3 % → 18.1 % |
  | the kills there | 16.3 % | 14.8 % | 35.8 % → 27.5 % over all games |
  | won | 55.3 % | 48.9 % | 62.5 % → 72.2 % |

- **What carried over**: the archers' timing (a barracks in all 88 giant games, 6 / 12 / 22 turns after the giant
  barracks; trained in 85) and what they do to a giant (it lives 28 turns for 40 and takes 1.24 own towers for 1.90).
- **What did not**: the number of giants. Every giant user trained more of them against the archers (Nagatsuka_Akiya
  2.53 a game with a giant barracks against 1.83, ChuOkupai 3.00 against 2.28, yoyo_305 2.67 against 2.26, YALOKGAR
  2.60 against 1.54, PACO_SponQy 2.16 against 1.94, Temba 3.40 against 2.50, IFleeXyZz 3.33 against 1.83), the second
  43 turns after the first (the median) for 64. Each one costs another 100 gold of archers: 1.87 releases a game, and
  our knight releases a game with a giant barracks fall by 2.80 (−3.41..−2.20), where the probe against `gboom` read
  1.6. The opponent's income at turn 100 is 8.6 for 6.0 and its gold over the game 233 more; it loses 3.4 HP less to
  our knights from turn 100 on and releases 1.6 more waves of its own. The deaths do not fall (30 of 89 games with
  the rule against the play's 53 of 211: +8.6 points, −2.6..+19.8).
- **Fewer towers lost no longer means a game won.** The study read the play's games as "83 % won with one or two
  towers lost to giants, 41.5 % with three or more". With the archers more giant games lose two towers or fewer (45 %
  against 32 %), and they are won less: 68 % of 40 against 85 % of 60 (three or four lost: 48 % of 27 against 52 % of
  65; five or more: 14 % of 21 against 31 % of 65). The towers lost were a marker of who was winning as much as its
  cause; the knights that paid for the archers were part of what won those games.
- **The local opponent that had it right is the one with more giants.** On the development sets the same ladder with
  four giants at most gave +1.0 pp (−1.4..+3.4) and with no limit +0.6 pp (section "More giants" above), where the
  two-giant `gboom`, the one calibrated on the Gold players' games against a bot without archers, gave +6.3 pp on the
  sets and +6.26 pp on the block. An answer the opponent can out-produce needs an opponent that does: the fingerprint
  of a player's games against the old play does not hold its reaction to the new one.
- **The hold**: the archers start within 5 turns of the first giant's training in 37 of the 85 games with archers
  (54.1 % won, 2.73 towers lost), 6 to 15 turns after it in 30 (46.7 %, 3.97) and later in 18 (38.9 %, 4.06). The gold
  is 100 or more at that training in 38 of the 88 games: the giant barracks is seen 14 turns before it at the median,
  which an income of 3.6 does not fill.
- **The limit's case** came three times: a giant barracks that trained no giant in 3 of the 91 games with one (the
  play: 21 of 211).
- **What follows for the rule is the next experiment's question**, not decided here: one release of archers a game
  instead of one a giant, or the rule retired (the artifact has 4,946 characters left of 100,000, the rule takes about
  3,000), judged against a giant boomer that trains its next giant when the last one dies.
- **Files** (gitignored, `replays/study/gold-v22-2026-11-19/`, copied to the main checkout; sha256): `forward.csv`
  `fc6c2be2…1698`, `probe-v22/events.csv` `5f737eea…c01e`, `turns.csv` `7fcd6057…35fe`, `waves.csv` `6b5d3b99…bd33`,
  `as-v21-upload-01.txt` to `-03.txt` `9d9c332a…`, `940f8107…` and `b2d659af…`. v21's probe is the one of 2026-11-18
  (`replays/study/gold-v21-2026-11-18/`) and v20's the one of 2026-11-17.
