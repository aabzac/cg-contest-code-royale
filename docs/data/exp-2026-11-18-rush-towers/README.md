# Experiment 2026-11-18: towers before the second mine against an early barracks (`RUSH_TOWERS`; over v20)

## Why

- The study of 2026-11-17 (`docs/data/study-2026-11-17-after-v20/`) chose this candidate. v20 won 7 of its 26 Gold games
  against a knight barracks built on turn 0 or 1 (62-67 % against the other openings): that wave reaches the queen at
  turn 19.2 with 1.15 own towers standing (the second stands at turn 21.5) and takes 4.04 HP before turn 25, after which
  the opponent stands behind its towers and the race is lost by a few points. With one own tower at the first contact
  (22 games) the queen loses 5.68 HP on turns 0-49, with two (4 games) none. v20's rating without those 26 games is
  25.07 ± 0.49 (24.58 with them).
- The study's pilot (the rule as `RUSH_TURN=30,RUSH_MODE=2` of its `pilot.patch`): on the proxy's 2,245 development
  scripts 115 change and lose 3.08 ± 0.87 HP less on turns 0-49; against `rush6`, a local opponent with that opening,
  +9.55 and +9.30 pp on development sets 1 and 2; no game of the mirror, `rival1`, the flood opponent or `field`
  changes, and `boss` stays at 1.000 (200 maps).
- The user's "Да, начинай" (2026-11-18).

## The flag (`cr.bot.current.Params`)

The development runs played the arms' code (`arms.patch`: the working tree's diff of `src/` against 06db185 during those
runs, sha256 `1b6d5354…`), described here. After the selection the flag was reduced to one parameter (see "The flag
after the selection" below); with it off `current` plays as v20 in both forms.

- `RUSH_MODE` with `RUSH_TURN` (30), `RUSH_TOWERS` (2) and `RUSH_MINES` (1): an enemy knight barracks seen on a turn up
  to `RUSH_TURN` marks a rush (a latch). From then, until `RUSH_TOWERS` own towers stand and before turn 40, once
  `RUSH_MINES` own mines stand, the ladder takes its first mines (`MINES_FIRST`) as built and its income target as met,
  so that the mines not yet built wait for the towers. `RUSH_MODE=2`: the knight barracks keeps its place (mine,
  barracks, tower, tower, mine). `RUSH_MODE=1`: the barracks waits for the towers too (mine, tower, tower, mine,
  barracks).
- With `RUSH_MODE=2` the rule acts only where the enemy barracks is seen before our second mine stands, whatever
  `RUSH_TURN` is. The touch rule's upgrades of a standing mine, v18's early end of the first tower's top-ups, the
  kiting and the defence rule keep their places. `RoutePlanner`'s prediction of the next target still reads the plain
  ladder during the window (it shapes the landing point only).
- The pilot's rule is `RUSH_MODE=2,RUSH_MINES=0`: with no mine kept, a barracks seen before our first mine stands (the
  first mine is built on turn 1 in about a third of the games) made the order barracks, tower, tower, mine, mine.
  `RUSH_MINES=1` builds the first mine in any case. The pilot's third form (the barracks alone waits) lost to `field`
  and `rush` and is not in the code; its cap (turn 40) is a constant.

## Hypothesis

Against an opponent that opens with its knight barracks, two own towers at the first contact save the HP of the first
wave (about 3 HP a game on the scripts the rule changes), and delaying the second mine buys the two turns they need at
a price in gold and early releases that is smaller than the HP saved. The rule changes no game against an opponent
that builds its barracks after our second mine.

Predictions for the fresh development maps (sets 3-6; the pilot ran sets 1 and 2 with the form `RUSH_MINES=0`), written
before any run on them: the main arm changes no map of the mirror; against `rush6` +7..+11 pp for both `RUSH_MINES` 1
and 0, the two within 2 pp of each other; against `rush` 0..+1.5 pp; against `rushF` (a forward barracks first, not
run before) unknown, within ± 4 pp; one tower (`RUSH_TOWERS=1`) half of the gain or less against `rush6`; three towers
no more than two; the barracks waiting (`RUSH_MODE=1,RUSH_TURN=2`) as much as the main arm against `rush6` and less
against `rush`. The proxy on the development scripts: −2.5..−3.5 HP on turns 0-49 on the scripts changed. G6 on v20's
293 scripts will read −0.2..−0.6 HP (its 26 barracks-first scripts). The arena (inferred): about +0.3 points.

## Arms (`current?…`, control v20)

| arm | parameters | what it is |
| --- | --- | --- |
| M | `RUSH_MODE=2` | the main arm: the second mine waits for two towers; the first mine and the barracks keep their place |
| M0 | `RUSH_MODE=2,RUSH_MINES=0` | the pilot's rule: no mine is kept |
| B | `RUSH_MODE=1,RUSH_TURN=2` | the barracks waits too, against a barracks seen by turn 2 |
| T1, T3 | `RUSH_MODE=2,RUSH_TOWERS=1` and `=3` | one tower and three towers before the mines resume |

## Opponents beside the panel (specs of the field ladder, no new code)

| name | spec | what it is |
| --- | --- | --- |
| `rush6` | `field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6` | the barracks on turn 0, a tower, one mine, six towers; it kites (the study's) |
| `rush` | `field?MINES_FIRST=0,KITE=1,TOWER_HP=700` | the same with three mines and four towers (the study's; v20 scores 0.988) |
| `rushF` | `rival1?MINES_FIRST=0,GIANTS=0` | R1's ladder with its forward barracks first and no giants: the wave comes from 35 % of the way to us |

They are not P2 gates; the experiment reports them beside the gates, as the flood opponent was.

## Runs

- **Development sets**: seeds BASE + 397 k, k < 500, both seats, BASE 3, 4, 5, 6 (2,000 maps no arm of this rule has
  played; all seeds below 200,000) and BASE 1 for the identity with the pilot. In process at 8 threads and 50 ms,
  nothing else running. Every arm against v20 (direct; v20's mirror for the maps changed), `rush6`, `rush` and `rushF`,
  with v20's own series as the controls; `tools/bench_pair.py` direct and common, pooled by the wave-lead experiment's
  `pool.py` (`sweep.sh`, `dev.sh`, `pooled.sh`, `sets_table.py`).
- **Guards for the arm that goes on**: `rival1`, the flood opponent, `field` and `rival` (R0) on set 3, `boss` on set 1
  (a process: 3 threads, 200 ms), each paired with v20's series.
- **The proxy on the development scripts**: `cgCounter` with v20 and the arms on the 2,245 Gold scripts of v11-v19,
  paired with v20 by script (`proxy.sh`; the study's `proxy_scan.py` and `tables.py`). v20's own 293 Gold scripts are not
  read before the screen. The pilot's form M0 is known there (115 scripts changed, −3.08 ± 0.87 HP on turns 0-49, one
  tower or none at the first contact in 2 scripts for 79): for it the bar below is a repeat, for the other arms a test.
- **The mechanism**: the study probe in local mode (200 maps 1 + 397 k, both seats) against `rush6`, beside v20's
  profile (`mech.sh`; the study's `local.py`).

## The bar for the arm that goes to the screen (written before the runs)

1. **Identity and G0**: with the flag off `current` plays as v20 (`MainBotTest`); M0 on set 1 repeats the pilot's series
   game for game against v20, `rush6` and `rush` (the late-hold experiment's `same_games.py` on the study's reports); no
   error, timeout or extra line of the candidate in any series; the slow turns of the 8-thread runs are judged at the
   screen by a quiet repeat at 2 threads.
2. **The mirror on the fresh maps** (sets 3-6, 2,000 maps): fewer than 10 % of the maps changed (a targeted fix by P2)
   and S at 0.500 or above.
3. **`rush6` on the fresh maps**: a delta of +5 pp or more with its lower 95 % bound above 0.
4. **`rush` and `rushF` on the fresh maps**: each delta at −1 pp or above.
5. **Guards**: the deltas against `rival1`, the flood opponent, `field`, `rival` (R0) and `boss` each at −1 pp or above,
   paired by map.
6. **The proxy** (2,245 development scripts, paired with v20): on the scripts changed the HP to knights on turns 0-49
   at least 2 below v20's with the upper 95 % bound below 0; over all scripts not above v20's; fewer scripts with one own
   tower or none at the first contact than v20's 264; the opponent's script off the record before turn 50 in fewer
   than 20 % of the scripts.
7. **The mechanism** (the probe against `rush6`): the HP to knights on turns 0-49 below v20's; our queen's deaths not
   above v20's.
8. **Tripwires**, each failing an arm whatever its score: against `rush6` the gold mined more than 8 % below v20's or
   the HP dealt over the game more than 4 below (the pilot: −4 % and −2.9); the artifact above 100,000 characters.

**The form** (one arm goes to the screen): M, unless another arm is better on the fresh maps, paired with M on the same
maps: 1.5 pp or more above against `rush6` with that difference's lower bound above 0, and not more than 1 pp below
against `rush` or `rushF`. Of several such arms, the one with the largest gain against `rush6`. If M fails a bar that
another arm passes, that arm goes on; if no arm passes every bar, nothing is screened and the line is recorded as it
stands.

## Results on the development seeds

Raw reports: `replays/bench/exp-2026-11-18-rush-towers/` (gitignored; reproduced by `dev.sh`, `proxy.sh` and `mech.sh`
with `arms.patch` applied to 06db185). Tables: `sweep.txt` (by set), `pool.txt` (sets 3-6 pooled), `proxy-table.txt`
and `proxy-dev.txt`, `mech-rush6.txt`.

### The arms on the fresh maps (sets 3-6 pooled: 2,000 maps, both seats)

v20's own scores there: 0.8646 against `rush6`, 0.9908 against `rush`, 0.8086 against `rushF`. The opponents' columns
are the arm's score less v20's on the same maps, in percentage points with the 95 % interval by maps.

| arm | S against v20 (maps changed) | `rush6` | `rush` | `rushF` |
| --- | --- | --- | --- | --- |
| M `RUSH_MODE=2` | 0.5000 (0) | **+8.72** (+7.44..+10.01) | −0.06 (−0.49..+0.37) | +0.45 (+0.16..+0.74) |
| M0 `RUSH_MODE=2,RUSH_MINES=0` | M's games in every series (0 of 2,000 maps differ) | | | |
| B `RUSH_MODE=1,RUSH_TURN=2` | 0.5000 (0) | +9.44 (+8.19..+10.69) | −1.07 (−1.60..−0.55) | 0.00 (no game changes) |
| T1 `RUSH_MODE=2,RUSH_TOWERS=1` | 0.5000 (0) | −3.11 (−4.69..−1.54) | −2.36 (−3.02..−1.70) | +0.44 (+0.12..+0.76) |
| T3 `RUSH_MODE=2,RUSH_TOWERS=3` | 0.4956 (220) | +7.40 (+6.08..+8.72) | −0.45 (−0.91..+0.01) | −0.11 (−0.69..+0.47) |

- By set M gains +8.85, +7.40, +12.50 and +6.15 pp against `rush6` (set 1, the pilot's: +9.55); every set's lower bound
  is above +3.6.
- An arm less M on the same maps: B +0.71 (−0.16..+1.58) against `rush6`, −1.01 (−1.54..−0.49) against `rush`, −0.45
  against `rushF`; T1 −11.84 against `rush6`; T3 −1.32 (−2.16..−0.49) against `rush6`.
- One tower is worse than v20's order against `rush6` and `rush`. Three towers add nothing to two and change 220 maps
  of the mirror: with the latch set by v20's own barracks, the rule takes the income as met until three towers stand,
  where v20's `MINE_WAIT` asks for two.
- No error, timeout or extra line in any series. The slow turns of the 8-thread runs (up to 14 games in an arm's
  series, up to 20 in v20's own) are left to the screen's quiet repeats.

### Identity

- With the flag off `current` plays as v20 (`MainBotTest`).
- M0 on set 1 repeats the study's pilot game for game against v20, `rush6` and `rush` (0 of 1,000 games differ in
  each; the late-hold experiment's `same_games.py`).
- M and M0 play the same games in every series and on every proxy script. The two differ only where an enemy knight
  barracks is seen before our first mine stands, which happens in none of these games (the opponent's first site is as
  far from its queen as ours is from us), so `RUSH_MINES=1` never decides anything.

### Guards (arm M beside v20's series, paired by map)

| opponent | maps | v20 | M | delta |
| --- | --- | --- | --- | --- |
| `rival1` (R1, G5's) | set 3, 500 | 0.804 | the same games | 0.0000 |
| the flood opponent | set 3, 500 | 0.808 | the same games | 0.0000 |
| `field` (G4's) | set 3, 500 | 0.993 | the same games | 0.0000 |
| `rival` (R0) | set 3, 500 | 0.957 | the same games | 0.0000 |
| `boss` (G2's; a process) | set 1, 500 | 1.000 | 1.000 | 0.0000 |

The `boss` pair at 3 threads was invalid: in v20's own series the `boss` process timed out on turn 1 in 10 of the 500
maps (more than 1 % dropped; M's series had no failure). The pair above is the rerun of both series at 2 threads, with
no failure on either side.

### The proxy on the development scripts (2,245 Gold scripts of v11-v19, paired with v20)

`proxy-dev.csv` (sha256 `1426e171…`). "Changed" are the scripts where the arm's game differs from v20's; the columns
after it are the arm less v20 on the changed scripts.

| arm | changed | HP to knights, turns 0-49 | our first release's turn | queen's HP at the script's end | first contact with one own tower or none (all scripts) | HP 0-49, all scripts |
| --- | --- | --- | --- | --- | --- | --- |
| M (and M0) | 115 | **−3.08 ± 0.87** | −4.25 ± 0.26 | +3.26 ± 1.60 | 264 → 187 | −0.16 ± 0.05 |
| B | 89 | −3.39 ± 0.94 | +27.43 ± 1.77 | +3.87 ± 1.68 | 264 → 199 | −0.13 ± 0.05 |
| T1 | 115 | +0.35 ± 0.89 | −4.25 ± 0.26 | +0.17 ± 1.18 | 264 → 291 | +0.02 ± 0.05 |
| T3 | 271 | −1.55 ± 0.44 | −1.80 ± 0.27 | +2.04 ± 0.87 | 264 → 187 | −0.19 ± 0.06 |

- M on its 115 changed scripts: the HP to knights on turns 0-24 falls from 2.98 to 0.14; own towers at the first
  contact 2.07 (+0.77 ± 0.12); one tower or none at the first contact in 2 scripts for v20's 79. Where v20's first
  contact comes by turn 21 (94 scripts) the saving is 3.66 ± 1.02 HP, where it comes later (20 scripts) 0.50 ± 0.64.
- The barracks is the second building instead of the third, so our first knights are ordered 4.25 turns earlier.
- The changed scripts are spread over the versions (5 to 18 of each of v11-v19) and the opponents (Neumann 11,
  daaskare 10, _proton 9, gpoussel_ 7, then 6 or fewer each).
- The opponent's script is off the record before turn 50 in 363 of the 2,245 scripts with M (16.2 %; v20 320).
- The queen dies in 2 of M's changed scripts and in none of v20's (40 for 38 over all scripts). Both deaths come long
  after the opponent's script left the record (922225528: off at turn 42, dead in turns 100-149; 922700774: off at
  turn 23, dead after turn 200), where the proxy is not read (the study of 2026-11-17); on turns 0-49 both scripts lose
  no HP to knights.

### The mechanism against `rush6` (the probe: 200 maps, both seats; `mech-rush6.txt`)

| measure | v20 | M | M less v20 |
| --- | --- | --- | --- |
| won (a draw a half) | 0.899 | 0.955 | +0.056 ± 0.033 |
| HP to knights, turns 0-49 | 3.39 | 0.22 | −3.17 ± 0.39 |
| our queen's deaths, share | 0.003 | 0.000 | −0.003 ± 0.005 |
| the enemy queen's HP to our knights, the game | 15.77 | 12.85 | −2.92 ± 1.40 |
| our knight releases, turns 0-49 | 3.19 | 2.47 | −0.72 ± 0.06 |
| our knight releases, turns 50-99 | 2.24 | 2.90 | +0.66 ± 0.12 |
| gold mined in the game | 872.2 | 837.6 | −34.6 ± 26.9 (−4.0 %) |
| the second barracks' turn | 65.5 | 70.5 | +5.0 ± 1.6 |
| the fifth tower's turn | 74.5 | 80.7 | +6.3 ± 2.1 |
| own towers lost (not to giants) | 1.04 | 0.64 | −0.41 ± 0.11 |

The price of the two towers is the second mine's delay: 0.7 fewer releases before turn 50, the second barracks and the
fifth tower five to six turns later, 2.9 HP less dealt over the game. It buys the 3.2 HP of the first wave.

### The predictions

Held: no map of the mirror changes; `rush6` +8.72 pp (predicted +7..+11) for both `RUSH_MINES`; `rushF` +0.45 pp
(within ± 4); one tower gains less than half (it loses 3.11 pp); three towers no more than two (+7.40); the barracks
waiting as much against `rush6` (+0.71, −0.16..+1.58) and less against `rush` (−1.01); the proxy −3.08 HP on the scripts
changed (predicted −2.5..−3.5; a repeat of the pilot's games). Missed by 0.06 pp: `rush` −0.06 pp (−0.49..+0.37) for
the predicted 0..+1.5 (set 1's +0.35 did not repeat on the fresh maps).

### The bar and the form

| # | bar | arm M | |
| --- | --- | --- | --- |
| 1 | identity; no error, timeout or extra line | as above | pass |
| 2 | the mirror: fewer than 10 % of the maps changed, S ≥ 0.500 | 0 of 2,000 maps, S 0.5000 | pass |
| 3 | `rush6`: +5 pp or more, lower bound above 0 | +8.72 (+7.44..+10.01) | pass |
| 4 | `rush` and `rushF`: −1 pp or above | −0.06 and +0.45 | pass |
| 5 | guards: −1 pp or above | 0.0000 against each of the five | pass |
| 6 | the proxy: −2 HP or lower on the scripts changed with the upper bound below 0; all scripts not above v20's; fewer first contacts with one tower or none than 264; off the record before turn 50 in under 20 % | −3.08 (upper bound −2.21); −0.16; 187; 16.2 % | pass |
| 7 | the mechanism: HP to knights on turns 0-49 below v20's, deaths not above | 0.22 for 3.39; 0.000 for 0.003 | pass |
| 8 | tripwires: gold not more than 8 % below, HP dealt not more than 4 below, the artifact within 100,000 characters | −4.0 %; −2.92; 92,156 characters (92,016 after the flag's reduction) | pass |

**The form: M.** B is not better by the rule: +0.71 pp above M against `rush6` (under 1.5, and the difference's lower
bound is below 0) and 1.01 pp below M against `rush`. T1 fails bars 3, 4 and 6; T3 passes them but is 1.32 pp below M
against `rush6` and changes the mirror for nothing.

### The flag after the selection

With M selected, the flag was reduced to one parameter before the screen (`candidate.patch`: the working tree's diff of
`src/` against 06db185 as the screen ran it, sha256 `4bce6795…`):

- `RUSH_TOWERS` (0: off, `current` plays as v20; 2: arm M). An enemy knight barracks seen on a turn up to 30 marks a rush
  (a latch). From then, until `RUSH_TOWERS` own towers stand, with an own mine up and before turn 40, the ladder takes
  its first mines (`MINES_FIRST`) as built and its income target as met. The knight barracks keeps its place.
- Gone from the code: `RUSH_MODE` (arm B's branch), `RUSH_MINES` (it never decided anything) and `RUSH_TURN` (now the
  constant 30). `RUSH_TOWERS=1` and `=3` are arms T1 and T3.
- `current?RUSH_TOWERS=2` repeats arm M game for game in the six series replayed (sets 3, 4 and 1 against `rush6`; set 3
  against v20, `rush` and `rushF`: 6,000 games, none differs; reports in `…/final/`).
- The regression test is `StrategyParamsTest.rushTowersPutTheTowersBeforeTheSecondMine` (both seats): v20's order
  mine, mine, barracks, tower, tower; with `RUSH_TOWERS=2` mine, barracks, tower, tower, mine; with 1 the mine after one
  tower; an enemy giant barracks or none changes nothing; a barracks first seen on turn 30 still marks a rush, on turn
  31 it does not; from turn 40 the second mine no longer waits.

## The screen

The plan, written before the development runs (the arm and the test under their names after the reduction):

P2 as a **targeted fix** on PV3 screen block 14 (seeds 1014000000 + 397 i, i < 2000, both seats), one arm
(`current?RUSH_TOWERS=2`): the direct match against v20 with the mirror (fewer than 10 % of the maps changed; S ≥ 0.500),
G2 `boss` (500 maps; Δ ≥ −1 pp), G0 from every candidate series (by quiet repeats at 2 threads where an 8-thread run has
slow turns), the regression test (`StrategyParamsTest.rushTowersPutTheTowersBeforeTheSecondMine`) and G6 by
`tools/proxy_pair.py gate` on v20's 293 Gold scripts (control and measure v20). G4 `field` and G5 `rival1` are run as for
a strategy candidate (Δ ≥ −2 pp), as the targeted fix of 2026-11-07 was. Beside the gates and not among them: the flood
opponent, `rush6` and `rushF` on the block. `screen.sh`; the block goes into `docs/data/seed-ledger.json`.

A targeted fix that passes by the letter is not adopted for that alone (`docs/local-screen.md`: the archers of
2026-11-06 changed no map of the mirror and gained nothing against R0): what stands for this one is its gain against
the opponents that play the opening and on the proxy's scripts, which the bar above asks for before the screen.

### Results (`screen-14/screen.txt` and `quiet.txt` in `replays/bench/exp-2026-11-18-rush-towers/`; `g1.json`, `g2.json`, `g4.json`-`g6.json`, `flood.json`, `rush6.json`, `rushF.json`)

PV3 screen block 14 (its number read from `docs/data/seed-ledger.json` before the run, the entry written after it),
`current?RUSH_TOWERS=2` against v20, the local champion and the selected version; one series at a time, then the quiet
repeats.

| gate | series | result |
| --- | --- | --- |
| direct (targeted fix) | 2,000 maps against v20; the v20 mirror for the maps changed | **S 0.5000, 0 of 2,000 maps changed**: 1,758 wins, 484 draws and 1,758 losses, the mirror's games; **pass** (S ≥ 0.500, fewer than 10 % changed) |
| G2 boss | 500 maps, 3 threads at 200 ms, paired with v20's series | 1.0000 against 0.9990, Δ +0.0010 (−0.0010..+0.0030); `boss` opens with its knight barracks, so the rule acts in all 1,000 games: 1,000 wins against v20's 999 (v20's queen dies at turn 49 on seed 1014007940 as player 1); **pass** (Δ ≥ −1 pp) |
| G3 old | skipped (no `old`) | recorded |
| G4 field | 2,000 maps, paired with v20's series | 0.9970 against 0.9970, Δ 0.0000; one game of 4,000 differs (a win either way); **pass** |
| G5 rival1 | 2,000 maps, paired with v20's series | 0.8025 against 0.8025, Δ 0.0000, no game differs; **pass** |
| G6 replay proxy | `cgCounter` with v20 and the arm on the 2,538 Gold scripts of v11-v20 (`screen-14/proxy.csv`, sha256 `43f81315388ac8ea58f6469c5abf4b30f40b7dec2da7f04c4014c30a6ee0b409`, 5,076 rows), `tools/proxy_pair.py gate`, measured on v20's 293 scripts | the HP to knights on turns 0-49 **−0.44 (−0.67..−0.21)** against the limit +0.5 (v20's level 4.92); turns 0-99 −0.53 (−0.83..−0.22), 50-99 −0.08 (−0.21..+0.04); the contact turns under an own tower 100.00 % against 100.00 %; the opponent's script off the record before turn 50 in 5.8 % of the scripts (6.8 % by turn 75), so the gate is read; on the 2,245 other scripts −0.16 (−0.21..−0.11) on turns 0-49; **pass** |
| regression test | `StrategyParamsTest.rushTowersPutTheTowersBeforeTheSecondMine` | passes, both seats |
| G0 | every candidate series | no error, timeout or extra line in 25,000 games (the series beside the gates included); the slow turns at 8 threads (`field` 6, `rival1` 12, flood 19, `rushF` 15; none in the direct match or against `boss` and `rush6`; v20's own 9 against `rival1`, 8 against flood, 2 against `rush6`, 12 against `rushF`) repeated at 2 threads (the wave-lead experiment's `quiet.sh`, `*-quiet.json`): the same 16,000 games (0 differ), no slow turn; **pass** |
| flood, beside the gates | 2,000 maps, paired with v20's series (`flood.json`) | 0.7983 against 0.7983, Δ 0.0000, no game differs |
| `rush6`, beside the gates | 2,000 maps, paired with v20's series (`rush6.json`) | 0.9437 against 0.8719, **Δ +0.0719 (+0.0589..+0.0849)**; 3,676 wins, 198 draws and 126 losses against 3,414, 147 and 439 |
| `rushF`, beside the gates | 2,000 maps, paired with v20's series (`rushF.json`) | 0.8087 against 0.8059, Δ +0.0029 (+0.0008..+0.0049); 45 maps changed |

**The candidate passes P2 as a targeted fix** (G0, S ≥ 0.500 with no map of the mirror changed, `boss`, the regression
test, G6; G4 and G5 beside them) **and is the local champion by P2.** One arm went to the block, so there is no final
evaluation (P2 as amended on 2026-11-14). P2's upload recommendation (S ≥ 0.60) does not apply to a fix that leaves the
mirror alone; G6's expected points, recorded as context (PV7): +0.35.

### G6 in detail: v20's own Gold games (`proxy-v20.txt`: the study's `proxy_scan.py` on the rows of v20's scripts)

- 29 of the 293 scripts change (9.9 %): Yizhi1026 11, gpoussel_ 5, Neumann 3, Snef 2, Tabaxi3K 2 and six opponents
  with one each. On them the HP to knights on turns 0-24 falls from 4.55 to 0.28 and on turns 0-49 from 5.28 to 0.79
  (−4.48 ± 1.77); own towers at the first contact +0.75 ± 0.16; one own tower or none at the first contact in 3 scripts
  for v20's 25 (28 for 50 over all 293); our first knights are ordered 4.3 turns earlier.
- Yizhi1026's eleven scripts (the opening that took ten of eleven games from v20): 60 HP lost to knights on turns 0-49
  in v20's games, 2 with the candidate.
- The arm on the development scripts repeats arm M row for row (0 of 2,245 scripts differ from `proxy-dev.csv`), so
  the reduction of the flag changed no proxy game either.
- Not read from these scripts: the end of the game (in 17 of the 29 changed scripts the opponent's recorded commands
  leave the record before turn 50, and the damage dealt to a recorded queen is biased: the study of 2026-11-17).

## What it means and what is open

- **The block repeats the development maps.** `rush6` +8.72 pp on the fresh sets → +7.19 pp on the block (v20's own
  score there 0.8719 for 0.8646); `rushF` +0.45 → +0.29 pp; no game of the mirror, `rival1` or the flood opponent
  changes, one of `field`'s 4,000. `boss` turned out to be an opponent of this kind: it opens with its barracks, the
  rule acts in every game against it, and nothing is lost there (1,000 wins of 1,000).
- **What the fix is worth is read off the opponents that open with the barracks**, not off the gates: by P2's letter a
  change that leaves the mirror alone passes with S 0.500. Three instruments agree on the size: about 3 HP of the first
  wave on the development scripts it changes (−3.08 ± 0.87), 4.5 HP on v20's own (−4.48 ± 1.77), 3.2 HP in local games
  against `rush6`, where it is worth 7 to 9 pp.
- **Expected on the arena** (inferred): +0.35 points by G6's context figure (0.67 points per HP saved on turns 0-99),
  about +0.3 by the study's count (7 of 26 such games won → 13 of 26). Either is far below what three placements
  resolve (M 2.46): P1 can say "not clearly worse" and no more. What the candidate's own games would show is narrower
  and sharper: the HP lost on turns 0-49 and the own towers at the first contact in the games where the opponent's
  knight barracks stands before our second mine (v20: 5.3 HP, one tower in 25 of 29), and the share of those games won.
- **What no instrument here shows**: whether the saved HP turns those races (the proxy's opponent does not react, and
  its recorded queen does not dodge; locally `rush6` is far weaker than the players who open so: v20 scores 0.87
  against it and won 27 % of such games on the arena); how those players answer two early towers; the price against
  an opponent that opens with the barracks and then booms (locally `rush`, three mines: −0.06 pp, −0.49..+0.37).
- **The price is known and small locally**: the second mine waits for two towers, so against `rush6` 4 % less gold, 0.7
  fewer releases before turn 50, the second barracks and the fifth tower five to six turns later, 2.9 HP less dealt.
- **Left out by the form rule**: the barracks waiting too (B: +0.7 pp more against `rush6`, −1.0 pp against `rush`,
  our first knights 27 turns later on the proxy); one tower (worse than v20's order); three towers (no more than two,
  and it changes the mirror).
- The defaults, the freeze (v21) and the upload are the user's decisions.

## Checks and files

- **The artifact as a process** (informational; a freeze repeats it): `./gradlew procCheck -Pparams=RUSH_TOWERS=2`
  against v01 (`-PseedBase=5000`) and against `boss` (`-PseedBase=6000`), 30 maps each: 60/60 and 60/60 wins,
  `sameAsCurrent` 120/120, no timeout, no SLOW line, later turns at most 12.5 and 18.8 ms (artifact `a6882295…c1de`,
  92,016 characters of 100,000, build `dd977425`, config `ffac7701`; not kept: `build/submit` is rebuilt by the next
  `submit`).
- **Tests**: `./gradlew test --rerun` in the worktree, 176 tests, 0 failures, 1 skipped; the new one is
  `StrategyParamsTest.rushTowersPutTheTowersBeforeTheSecondMine`; `BotFactoryTest` reads the live defaults as v20's
  with `RUSH_TOWERS=0`. `python -B -I -m unittest discover -s tools/tests`, 91 OK; the visualizer's tests, 18 pass.
- **Raw files** (gitignored, 130 MB, 178 files; copied to the main checkout's
  `replays/bench/exp-2026-11-18-rush-towers/`): `dev-1` and `dev-3` .. `dev-6` (the sweep's reports, `sweep.txt`,
  `runs.txt`; the guards' reports and `guards.txt` in `dev-1`, `dev-1-boss2` and `dev-3`), `final/` (the six series of
  the reduced flag), `proxy-dev.csv`, `probe/` (the two local probes), `screen-14/` (the screen's reports, their quiet
  repeats, `proxy.csv` and its rows of v20's scripts `proxy-v20.csv`, `screen.txt`, `quiet.txt`). Everything is
  reproducible from the revision (06db185 with `arms.patch` for the development runs and `candidate.patch` for the
  screen; the reports record the status and the sha256 of the changes), the seeds and the replays.
- Through the experiment the flag was in `current`, off by default (`current` played as v20), and `git diff -- src`
  was `candidate.patch` byte for byte after the checks.
- To repeat: with `arms.patch` applied to 06db185, `bash docs/data/exp-2026-11-18-rush-towers/dev.sh`, then
  `pooled.sh` and `sets_table.py` for the tables and `proxy.sh` and `mech.sh` with the arms; with `candidate.patch`
  instead, `ARM=RUSH_TOWERS=2 K=14 bash docs/data/exp-2026-11-18-rush-towers/screen.sh` and the wave-lead experiment's
  `quiet.sh` on the four reports with slow turns.

## After the screen

The user's "Да, v21" (2026-11-18). Before the freeze:
- **The code is the screened one**: `git diff -- src/main` is `candidate.patch`'s part for the bot's sources, byte for
  byte. Nothing left `current` after the screen (the arms' other branches had left before it).
- **A trial run of the whole suite with v21's default** (`RUSH_TOWERS=2` set by hand in `cr.bot.current.Params`, then
  restored from a copy, byte for byte): 18 failures, 14 of them the version-chain tests the freeze rewrites
  (`MainBotTest`'s thirteen, `BotFactoryTest.frozenSnapshotIsIndependentOfLiveDefaults`). The other four assumed v20's
  opening and now spell it out as `RUSH_TOWERS=0`:
  - `StrategyParamsTest`'s `ANCHOR_PLAIN`, whose positions show an enemy knight barracks
    (`waveAnchorKeepsTheTowerTargetsBack` expects a mine on a gold site in the mine phase,
    `waveLeadLeavesTheFirstTowerOnlyWhenTheWaveWouldBeatTheSecond` the top-up while the ladder's next is a mine);
  - `RoutePlannerTest`'s `V02`: a captured position carries no turn number, so the rule reads its enemy barracks as an
    early one (`theStallFixturesAreWalkedAround`);
  - `StallScanTest`'s two audit games with the straight walk (v01 builds its barracks early);
  - `CgAttributeTest`'s artifact of v16's rules, which passed and gets the pin to keep its meaning.
  With the pins the trial run fails only the fourteen, and with v20's defaults all 176 tests pass (1 skipped).
- **What those failures show about the rule**: inside its window the ladder builds a tower where v20 would build a
  mine, on a gold site too; and with one tower up and a wave in sight v18's rule (`WAVE_LEAD`) leaves the first tower
  for the second, because the ladder's next is now a tower. Both are the rule as screened.
- **A dry run of the freeze** (`tools/freeze.py ... --dry-run`): the transformations as for v18-v20. No rehearsal on a
  snapshot: nothing in the tool is new, and the field changes its default for the first time.
- **Expected at the upload**: `playsAs` cannot tell v21 from v20, because no mirror game differs, so `tools/arena.py
  follow v21` will print its warning about that. The artifact's bytes, the build marker of the first finished game and
  `cgAttribute` on the games against an early barracks tell the two apart.
- The arm is the `current` default and frozen as v21 by `tools/freeze.py` (the freeze's entry in `docs/DEVLOG.md`;
  `docs/STATUS.md`, the local champion). The upload is the user's decision: P2 passes the version as a targeted fix,
  which needs no upload of its own, and the expected +0.3 points are an inference.

## On the arena (2026-11-18)

The user uploaded v21 five times in Gold (agents 6895675, 6895677, 6900444, 6903075 and 6903833). The second paste
followed the first by mistake after 82 seconds, so upload 1 has 11 games and no placement; the other four are whole
placements: **24.78, 26.09, 25.16 and 26.03** (ranks 2, 1, 2 and 2 of 347), mean 25.52 against v20's 24.55; performance
25.80 ± 0.41 against 24.56 ± 0.47 (+1.23 ± 0.62; +1.18 ± 0.62 on the whole placements alone). P1: not clearly worse, v21
selected (`docs/arena-uploads.md`, Nineteenth candidate). The expectation written above was about +0.3 points. **The
arena moved +1.0, and the rule is not what moved it**: it acted in 8 of the 371 games, and in the other 363 v20 would
print the same commands. The seven placements of v20 and v21 are one play's: mean 25.10, SD 0.89, v19's mean.

`arena.sh` (cgCounter for the forward check, the v13 study's probe on v21's 371 games, `cgAttribute -Pbot=v20` on them,
the code of upload 1's 11 games), `arena.py` → `arena.txt`, `forward.json`.

- **The forward check (PV7) agrees**: on v21's own 367 scripts the recorded v21 less the proxy's v20 is −0.117 HP to
  knights on turns 0-49 (−0.224..−0.011) against G6's −0.444 (−0.675..−0.213). The intervals overlap by 0.011 HP, with
  the same sign; the size follows the share of the games the rule acts in, 8 of 367 scripts (2.2 %) against 29 of 293
  (9.9 %) on v20's. In such a game the proxy and the arena agree: 5.28 → 0.79 HP on turns 0-49 on v20's 29 scripts by
  the proxy, 0.25 HP in v21's 8 games.
- **The measures named before the upload** (the games where the opponent's knight barracks stands before our second
  mine): v20's are its 29 games the screened arm changes on the proxy, v21's the 8 games where v20 would command
  otherwise; the difference with a bootstrap over the games:

  | measure | v20 (29 games) | v21 (8 games) | v21 less v20 (95 %) |
  | --- | --- | --- | --- |
  | won | 9 (31.0 %) | 7 (87.5 %) | +56 points (+23..+79) |
  | lost races | 18 | 1 | −50 points (−76..−16) |
  | HP to knights, turns 0-24 | 4.55 | 0.00 | −4.55 (−6.00..−3.17) |
  | HP to knights, turns 25-49 | 0.72 | 0.25 | −0.47 (−1.24..+0.17) |
  | first contact with one own tower or none | 25 | 0 | −86 points (−97..−72) |
  | our second tower's turn | 21.5 | 15.6 | −5.9 (−6.7..−5.0) |
  | our first release's turn | 9.2 | 4.2 | −4.9 (−6.0..−3.8) |
  | our second mine's turn | 3.9 | 31.5 | +27.6 (+24.7..+31.6) |
  | our knight releases, turns 0-49 | 3.17 | 2.25 | −0.92 (−1.29..−0.47) |
  | gold mined by turn 50 | 179 | 118 | −61 (−90..−32) |
  | gold mined by turn 100 | 369 | 326 | −42 (−81..−9) |
  | gold mined in the game | 773 | 775 | +2 (−123..+124) |
  | the enemy queen's HP to our knights, the game | 9.55 | 8.25 | −1.30 (−8.80..+6.00) |

- **The eight games**: in each v21 builds its knight barracks on a turn from 1 to 5 where v20 builds the second mine,
  and the order is mine, barracks, tower, tower, mine. Won: Dje54 65:61, Neumann 24:21 and 25:20, gpoussel_ 74:67,
  _proton 85:62, NitMpez 29:27, Redstrike 25:9; lost: daaskare 84:90. All eight reach turn 250. Six of the opponents
  built their barracks on turn 0 or 1 and two on turns 2-5.
- **How often**: 8 of 360 placement games (2.2 %). A knight barracks on turn 0 or 1 came in 6 games against 26 on
  v20's day, when one player (Yizhi1026) used it eleven times; v21 did not meet that player. The rule's part of the
  result is about 4.5 wins of 360, some +0.2 rating points.
- **The price is larger than the local one**: the second mine stands at turn 31.5 (26 to 42 in the eight games), not
  right after the second tower (turn 15.6): the queen holds at her towers while the first waves pass. Gold by turn
  100 is 12 % below v20's in such games (the probe against `rush6` read −4 % over the game); over the whole game it is
  level. A follow-up on record: the second mine between the towers and the first wave.
- **What the rule does not answer**: a knight barracks built on turns 2-5 stands after our second mine (turn 3.6 on
  average). 43 games, 39 of them one player's (NitMpez): 29 won, 14 lost races, 12 of them within 5 HP, and nine of
  v21's thirteen equal scores. Those games lose 0.8 HP to knights before turn 50 and deal 0.5; the first wave is not
  what decides them.
- **The other 352 placement games are v20's play on another day.** The close races (within 5 HP) are 51 won and 27
  lost; v20 had 25 and 37 and v19 51 and 27: the turn of the close races in v20's uploads was chance. Our queen's
  deaths are 52 (14.4 %) against 31 (10.5 %), 20 of them against one opponent (Nagatsuka_Akiya, 40 games). Against
  the nine opponents both versions met five times or more, at v21's mix, v20's rates give 55.9 % won and v21 has
  58.8 %; against the rest of the field 81.6 % of 98 games against 66.9 % of 160. The field was 0.70 rating points
  stronger and thin: seven opponents gave 239 of the 360 games.
- **The upload cut short** (v21 upload 1) stays in the registry as the follow tool wrote it. P1 reads it as an upload
  without a placement score: in no mean and no M, its games in the ratings (25.80 ± 0.41 with them, 25.74 ± 0.41
  without). `tools/arena_compare.py` answered "pending: wait for the placement" for it after every upload; it now
  lists an upload replaced before its placement ended as cut short (a case in `tools/tests/test_arena_tools.py`). The
  user had proposed deleting the upload and renumbering the rest and chose to keep it ("Оставить как есть",
  2026-11-18).
- **Files** (gitignored, `replays/study/gold-v21-2026-11-18/`, copied to the main checkout; sha256): `forward.csv`
  `7b8df32c…5af83`, `probe-v21/events.csv` `4f6fce36…b127`, `turns.csv` `d365ca7e…ddf8`, `waves.csv` `f74881a3…b1be`,
  `as-v20-upload-01.txt` to `-05.txt` `99ebd8bc…`, `e7acfaf7…`, `bb75c16c…`, `5d9144f6…`, `99ae75b0…`,
  `code-v21-upload-01.txt` `a1531dbf…`. v20's probe is the one of 2026-11-17 (`replays/study/gold-v20-2026-11-17/`).
