# Experiment 2026-11-17: towers in the gaps against an opponent that booms, on tighter sites (`PRESS_TOWER`, `SITE_NEAR`, `ARCHERS`; over v19)

## Why

- The study of the same day (`docs/data/study-2026-11-17-next-candidate/`) chose this candidate. Of v19's 101 Gold losses
  37 come from the 66 games with three own towers or fewer at turn 100 and 25 from the 37 games where giants take four
  towers or more; the 109 games where the opponent holds four mines or more before turn 120 hold 35 of the 42 deaths. A
  threat turn costs 0.40 HP under two towers and 0.15 under three. In those games a knight is within 500 of the queen
  on most turns, `LADDER_CLEAR` holds her at towers she has filled, and the ladder does not move.
- The local panel could not show it: `rival1` releases knights 11.5 times a game, the players who kill v19's queen 22.
  The study set a flood opponent by parameters, `rival1?GIANTS=0,TOWERS=2,INCOME=15` (21.5 releases a game), here
  "flood". It is not a P2 gate (the user's decision, a PV8, is open); the experiment reports it beside the gates.
- The study's pilot on 500 development maps a set (sets 1 and 2): `SITE_NEAR=100` with the towers in the gaps behind a
  gate of four enemy mines 0.5435 and 0.5165 against v19, `rival1` +2.75 and +0.85 pp, flood +5.30 and +5.35 pp; on the
  proxy's 1,945 development scripts 25 deaths against v19's 52 with the HP of turns 0-49 unchanged. The archers on top:
  `rival1` +1.05 and +0.95 pp more.
- The user's "Да, начинай" (2026-11-17).

## The flags (`cr.bot.current.Params`; `PRESS_TOWER=0` and `ARCHERS=0` are off, so `current` plays as v19)

- `PRESS_TOWER=D` with `PRESS_MODE` (5 by default) and `PRESS_MINES` (4 by default): after the first-wave window, with
  two or more own towers and fewer than `MAX_TOWERS`, while the opponent holds `PRESS_MINES` mines or more, the queen
  takes the free site nearest her within D of her (centre to centre) whose centre an own tower's range covers, outside
  the enemy towers' ranges. `PRESS_MODE & 1`: where `LADDER_CLEAR` would hold her (an enemy knight within 500, none
  within 250; the kiting, the touch rule's top-ups below 700 and the errand come before it). `PRESS_MODE & 4`: with no
  knight that near, in the ladder's tower phase (no barracks wanted, the income at its target), before the ladder's own
  site. The walk is ROUTE's. On the site the touch rule builds what the ladder wants there: a tower, or a mine while the
  income is below its target and the site has gold. In `LATE_HOLD`'s hold only the site she touches.
- `SITE_NEAR` (an existing parameter, 50 since v15): the weight of the distance to the second-nearest own tower in the
  choice of a tower site. The arm is 100.
- `ARCHERS=1`: while no own archer barracks stands and an enemy giant barracks stands or an enemy giant is out, an
  archer barracks on the free site nearest the queen under an own tower's cover (none: nearest the midpoint of the queen
  and home), before the hold and the ladder's next site (a knight barracks the ladder wants comes first; not in
  `LATE_HOLD`'s hold; on a free site she touches the touch rule builds it). Archers are trained before knights while
  enemy giants are out or an enemy giant barracks trains and fewer than two own archers a giant are alive or in
  training; while they are wanted and their gold is short, nothing else trains. `RoutePlanner.nextTarget` counts knight
  barracks only (the same for v19, which has no other).

The pilot's other flags (`PRESS_COVER`, `PRESS_BEST`, `PRESS_NOGOLD`, the part under threat, `LADDER_ETA`, `WAVE_TOWERS`,
`MINES_MIN`, `MINE_TOWERS`, the archers' variants) are not in the code: the study's `pilot.patch` holds them.

## Hypothesis

Against an opponent whose economy will flood her, the queen survives longer with more towers covering her, and she can
build them in the gaps between waves if the site is near and under cover; tower sites nearer the standing towers add
cover against every opponent. The pair raises the score against the flood opponent without lowering it against v19 or
`rival1`, at no cost in gold or computation.

Predictions for the fresh development maps (sets 3-6; the pilot on sets 1 and 2 is known), written before any run on
them: S+T 0.515-0.545 against v19, `rival1` 0..+3 pp, flood +4..+6 pp; S alone 0.52-0.54 and flood 0..+2 pp; T alone
0.495-0.505 and flood +3..+5 pp; the archers on top of S+T `rival1` +0.5..+1.5 pp and nothing elsewhere. The proxy on the
development scripts: turns 0-49 within ± 0.15 HP, 25-30 deaths against v19's 52. The arena (inferred): +0.3..+0.8
points. G6 will read about 0.

## Arms (`current?…`, control v19)

| arm | parameters | what it is |
| --- | --- | --- |
| S | `SITE_NEAR=100` | tighter tower sites alone |
| T | `PRESS_TOWER=220` | the towers in the gaps alone (both parts, four mines) |
| S+T | `SITE_NEAR=100,PRESS_TOWER=220` | the main arm |
| S+T+A | `SITE_NEAR=100,PRESS_TOWER=220,ARCHERS=1` | the archers on top |
| R300 | `SITE_NEAR=100,PRESS_TOWER=300` | a wider reach |
| M1, M4 | `SITE_NEAR=100,PRESS_TOWER=220,PRESS_MODE=1` and `=4` | the hold's part alone, the ladder's part alone |
| G3, G5 | `SITE_NEAR=100,PRESS_TOWER=220,PRESS_MINES=3` and `=5` | the gate at three and at five mines |

## Runs

- **Development sets**: seeds BASE + 397 k, k < 500, both seats, BASE 1 and 2 (the study's pilot sets) and 3, 4, 5, 6
  (fresh: 2,000 maps no arm of the study has played; all seeds below 200,000). In process at 8 threads and 50 ms,
  nothing else running. Every arm against v19 (direct; v19's mirror for the maps changed), `rival1` and flood, with
  v19's own series as the controls; `tools/bench_pair.py` direct and common, pooled by the wave-lead experiment's
  `pool.py` (`sweep.sh`, `pooled.sh`, `sets_table.py`). S, T, S+T and S+T+A also on sets 1 and 2.
- **Guards for the arm that goes on**: `field` and `rival` (R0) on set 3, `boss` on set 1 (a process: 3 threads,
  200 ms), each paired with v19's series.
- **The proxy on the development scripts**: `cgCounter` with v19 and the arms on the 1,945 Gold scripts of v11-v18,
  paired with v19 by script (`proxy.sh`; the study's `scan.py`, with the script's end). v19's own 266 Gold scripts are
  not read before the screen.
- **The mechanism**: the study probe in local mode (200 maps 1 + 397 k, both seats) against flood and `rival1`, beside
  v19's own profile (`mech.sh`; the study's `local.py`); the worst turn by `legScan` (60 maps, 2 threads, against flood).

## The bar for the arm that goes to the screen (written before the runs)

1. **Identity and G0**: with the flags at their defaults `current` plays as v19 (`MainBotTest`); S, T and S+T on set 1
   repeat the study's pilot series game for game against v19, `rival1` and flood (the late-hold experiment's
   `same_games.py` on the study's reports); no error, timeout or extra line of the candidate in any series; the slow
   turns of the 8-thread runs are judged at the screen by a quiet repeat at 2 threads.
2. **The mirror on the fresh maps** (sets 3-6, 2,000 maps): S against v19 with its lower 95 % bound above 0.50.
3. **`rival1` on the fresh maps**: a delta at 0 or above with its lower 95 % bound above −2 pp.
4. **Flood on the fresh maps**: a delta of +3 pp or more with its lower 95 % bound above 0.
5. **Guards**: the deltas against `field`, `boss` and `rival` (R0) each at −1 pp or above, paired by map.
6. **The proxy** (1,945 development scripts, paired with v19): the HP to knights on turns 0-49 within ± 0.2 of v19's;
   the opponent's script diverged before turn 50 in fewer than 20 % of the scripts; over all scripts hpEnd not below
   v19's and the deaths not above v19's.
7. **The mechanism** (the probe against flood): the own towers standing at turn 100 above v19's; our queen's deaths not
   above v19's.
8. **Tripwires**, each failing an arm whatever its S: our queen's deaths more than 1 point of the games above v19's
   against `rival1` (the probe); the HP to knights over the game more than 0.5 above v19's against flood or `rival1`; the
   gold mined more than 3 % below against either; the artifact above 100,000 characters; the worst later turn more than
   2 ms above v19's.

**The parts' own bars** (for the pair to be the candidate): S alone on the fresh maps scores against v19 with its lower
bound above 0.50 and has `rival1` and flood deltas at −1 pp or above; T alone has a flood delta with its lower bound
above 0, a score against v19 at 0.495 or above and a `rival1` delta at −1 pp or above. If only one part passes its own
bar, that part alone is the arm (T alone would go on as a targeted fix: it changes fewer than 10 % of the mirror's maps).

**T's form**: the study's (220, both parts, four mines), unless one of R300, M1, M4, G3, G5 is better on the fresh maps,
paired with S+T on the same maps: 1.5 pp or more above against flood, or against v19, with that difference's lower bound
above 0 and neither of the other two instruments more than 1 pp below. Of several such forms, the one with the largest
flood gain.

**The archers' bar** (for S+T+A to be the candidate): on the fresh maps S+T+A less S+T against `rival1`, paired, is +1 pp
or more with its lower bound above 0; against v19 and flood it is within ± 0.5 pp of S+T; on the proxy's giant scripts
its deaths are not above S+T's. Otherwise the archers stay out of this candidate and their code leaves `current` before a
freeze (the study's `pilot.patch` and this README keep the rule).

**Selection** (one arm goes to the screen): S+T in the form chosen above, with A if the archers pass their bar; a part
alone if the other fails its own bar. If no arm passes every bar, nothing is screened and the line is recorded as it
stands.

## The screen (if an arm is selected)

P2 on PV3 screen block 13 (seeds 1013000000 + 397 i, i < 2000, both seats), one arm, so the screen is the evaluation:
G1 direct against v19 with the mirror, G2 `boss` (500 maps), G4 `field`, G5 `rival1`, G0 from every candidate series (by
quiet repeats at 2 threads where an 8-thread run has slow turns), G3 skipped (no `old`), G6 by `tools/proxy_pair.py gate`
on v19's 266 Gold scripts (control and measure v19). The flood opponent's series on the block is reported beside the
gates and is not one. `screen.sh`; the block goes into `docs/data/seed-ledger.json`.

## Results on the development seeds

Revision 85745ff with the flags (uncommitted during the runs: `Params`, `MainBot`, `RoutePlanner`, the tests); Java
17.0.12, Windows 11. Raw reports: `replays/bench/exp-2026-11-17-press-towers/` (gitignored; copied to the main
checkout). A 500-map series took 12-17 s, the six sets 37 min (`dev.sh`).

- **Identity** (bar 1): `MainBotTest.withDefaultsCurrentPlaysAsV19` passes with the flags off. On set 1 S, T and S+T
  repeat the study's pilot series game for game: 12 series of 1,000 games (v19's three controls and the three arms
  against v19, `rival1` and flood), 0 games differ (`same_games.py`). No series of any arm has an error, a timeout or
  an extra line of the candidate.
- **The sweep on the fresh maps** (sets 3-6, 2,000 maps, 4,000 games a series; `sweep.txt` by set, `pool.txt` pooled; S
  against v19, and the arm's score less v19's against `rival1` and flood on the same maps, 95 % intervals by maps; v19's
  queen dies in 7.72 % of its games against `rival1` and in 14.47 % against flood):

  | arm | S against v19 | maps changed | `rival1`, pp | flood, pp | our deaths, `rival1` / flood |
  | --- | --- | --- | --- | --- | --- |
  | S | 0.5250 (0.5123..0.5377) | 1,555 | +1.65 (+0.44..+2.86) | +1.92 (+0.85..+3.00) | 6.12 % / 13.10 % |
  | T | 0.5000 (0.4965..0.5035) | 158 | −0.04 (−0.65..+0.57) | +3.95 (+2.90..+5.00) | 7.50 % / 10.35 % |
  | **S+T** | **0.5272 (0.5145..0.5400)** | 1,596 | **+1.31 (+0.08..+2.55)** | **+5.09 (+3.80..+6.37)** | 6.38 % / 9.55 % |
  | S+T+A | 0.5272 (the same games) | 1,596 | +3.75 (+2.34..+5.16) | +5.09 (the same games) | 3.35 % / 9.55 % |
  | R300 | 0.5241 (0.5113..0.5369) | 1,605 | +0.99 (−0.28..+2.25) | +4.15 (+2.76..+5.54) | 6.38 % / 9.53 % |
  | M1 | 0.5272 (0.5145..0.5400) | 1,595 | +1.35 (+0.12..+2.58) | +5.15 (+3.91..+6.39) | 6.55 % / 9.70 % |
  | M4 | 0.5252 (0.5125..0.5380) | 1,560 | +1.50 (+0.29..+2.71) | +1.95 (+0.87..+3.03) | 6.15 % / 12.45 % |
  | G3 | 0.5298 (0.5159..0.5436) | 1,760 | +2.56 (+1.18..+3.95) | +6.53 (+5.22..+7.83) | 5.63 % / 8.62 % |
  | G5 | 0.5250 (0.5123..0.5377) | 1,557 | +1.69 (+0.47..+2.90) | +3.61 (+2.42..+4.80) | 6.17 % / 10.98 % |

  Every set agrees for S+T: 0.5200 to 0.5400 against v19, +0.35 to +2.80 pp against `rival1`, +3.30 to +7.20 pp against
  flood. On all six sets (3,000 maps, the pilot's two included) S+T has 0.5282 (0.5178..0.5386), +1.47 pp
  (+0.48..+2.47) and +5.17 pp (+4.11..+6.22).
- **The parts add up.** On the same fresh maps S+T less S is +0.22 pp (−0.12..+0.57) against v19, −0.34 pp
  (−0.94..+0.27) against `rival1` and +3.16 pp (+2.15..+4.17) against flood; S+T less T is +2.72 pp (+1.44..+4.01),
  +1.35 pp (+0.16..+2.54) and +1.14 pp (+0.08..+2.20). The tighter sites carry the mirror and `rival1`, the towers in
  the gaps carry the flood, and neither takes from the other.
- **Each other arm less S+T on the same fresh maps** (paired, pp):

  | arm | against v19 | against `rival1` | against flood |
  | --- | --- | --- | --- |
  | S+T+A | 0 (the same games) | +2.44 (+1.30..+3.57) | 0 (the same games) |
  | R300 | −0.31 (−0.65..+0.02) | −0.32 (−0.90..+0.25) | −0.94 (−1.93..+0.05) |
  | M1 | 0.00 (−0.17..+0.17) | +0.04 (−0.37..+0.44) | +0.06 (−0.33..+0.45) |
  | M4 | −0.20 (−0.54..+0.14) | +0.19 (−0.33..+0.70) | −3.14 (−4.11..−2.16) |
  | G3 | +0.25 (−0.73..+1.23) | +1.25 (+0.09..+2.41) | +1.44 (+0.55..+2.32) |
  | G5 | −0.22 (−0.57..+0.12) | +0.37 (−0.21..+0.96) | −1.47 (−2.32..−0.63) |

  The flood gain is the hold's part (M1 is S+T; M4, the ladder's part alone, is S); a reach of 300 is no better than
  220; the gate gains with every mine it gives up (five, four, three: +3.61, +5.09, +6.53 pp against flood).
- **The predictions** held: S+T 0.5272 (0.515-0.545), `rival1` +1.31 (0..+3), flood +5.09 (+4..+6); S 0.5250 (0.52-0.54)
  and flood +1.92 (0..+2); T 0.5000 (0.495-0.505) and flood +3.95 (+3..+5). The archers gave more than predicted against
  `rival1` (+2.44 pp for +0.5..+1.5) and nothing elsewhere, as predicted.
- **Guards for S+T** (bar 5; `guards.txt`): `field` on set 3 −0.50 pp (−0.94..−0.06); `rival` (R0) on set 3 +0.40 pp
  (−1.20..+2.00); `boss` on set 1 0.00 (no timeout). Each is at −1 pp or above; the small loss against `field` has an
  interval that excludes zero and is read again at the screen (G4).
- **The proxy** (bar 6; `proxy-dev.txt`, `proxy-giants.txt`, `proxy-killers.txt`; `proxy-dev.csv` sha256
  `259f97101ca77d18629bfcbeac88580d7310c215feab4bcd9649132f6d7bd70a`; 1,945 scripts, the arm less v19, paired by script):

  | arm | HP to knights, turns 0-49 | hpEnd | deaths (v19: 52) | giant scripts (492): deaths (v19: 25), hpEnd | the killers' scripts (158): deaths (v19: 17), hpEnd |
  | --- | --- | --- | --- | --- | --- |
  | S | −0.00 ± 0.14 | +0.68 ± 0.42 | 33 | 15, +1.29 ± 1.08 | 8, +3.57 ± 2.30 |
  | T | −0.00 ± 0.00 | +0.20 ± 0.29 | 42 | 18, +0.31 ± 0.92 | 13, +2.52 ± 2.39 |
  | **S+T** | −0.00 ± 0.14 | +0.88 ± 0.47 | **25** | 9, +1.98 ± 1.25 | 5, +6.23 ± 2.91 |
  | S+T+A | −0.00 ± 0.14 | +0.86 ± 0.52 | 27 | 11, +1.92 ± 1.56 | 7, +6.20 ± 3.74 |
  | G3 | +0.00 ± 0.14 | +0.92 ± 0.50 | 26 | 13, +2.37 ± 1.38 | 5, +7.40 ± 2.97 |

  For S+T the opponent's script leaves the record before turn 50 in 15.8 % of the scripts (v19's own 13.3 %); 9 of its
  25 deaths are scripts where v19's queen lives, and v19 dies in 36 scripts where S+T's queen lives; on the 292 scripts
  on the record to the end hpEnd is +0.38 ± 0.68 with 9 deaths against 15. These are the pilot's numbers: the code
  plays the same games.
- **The mechanism** (bar 7; `mech-flood.txt`, `mech-rival1.txt`; 400 probe games an arm, paired with v19's):

  | measure | v19 against flood | S+T against flood | v19 against `rival1` | S+T against `rival1` |
  | --- | --- | --- | --- | --- |
  | won | 0.762 | 0.823 (+0.060 ± 0.035) | 0.789 | 0.838 (+0.049 ± 0.035) |
  | our queen's deaths | 11.3 % | 7.7 % (−3.5 ± 3.2) | 5.0 % | 4.5 % (−0.5 ± 2.3) |
  | kills of the enemy queen | 20.0 % | 23.5 % (+3.5 ± 3.3) | 18.8 % | 20.7 % (+2.0 ± 3.2) |
  | own towers at turn 100 / 150 | 2.93 / 2.87 | 3.20 (+0.27 ± 0.08) / 3.16 (+0.29 ± 0.11) | 3.29 / 4.05 | 3.34 (+0.05 ± 0.08) / 4.02 (−0.04 ± 0.12) |
  | own towers built in the game | 3.57 | 4.01 (+0.45 ± 0.11) | 6.45 | 6.50 (+0.05 ± 0.18) |
  | HP to knights, the game | 17.26 | 15.48 (−1.78 ± 1.57) | 13.76 | 12.58 (−1.19 ± 1.40) |
  | HP to knights, turns 0-49 | 4.34 | 4.28 (−0.06 ± 0.35) | 4.34 | 4.29 (−0.06 ± 0.35) |
  | the second barracks built | 17.5 % | 38.8 % (+21.2 ± 4.9) | 72.8 % | 76.5 % (+3.7 ± 3.4) |
  | gold mined | 570.2 | 570.7 (+0.5 ± 15.5) | 769.8 | 773.0 (+3.2 ± 16.4) |

  Against the flood the queen has a quarter of a tower more from turn 100 on, loses 1.8 HP less (all of it from turn
  100: −0.53, −0.56 and −0.73 a 50-turn phase), dies a third less often, and the ladder goes on to its second barracks
  twice as often. Against `rival1` the towers' count barely moves: the gain there is the sites'.
- **Tripwires** (bar 8): our deaths against `rival1` 4.5 % against 5.0 %; the HP to knights below v19's against both;
  the gold mined +0.1 % and +0.4 %; `./gradlew submit -Pparams=SITE_NEAR=100,PRESS_TOWER=220` gives 91,526 characters of
  100,000. **The worst turn cannot be read as the tripwire was written**: the maximum of `play()` in `legScan`'s 120
  games against flood was 12.6, 17.5 and 12.9 ms for v19 in three runs and 19.2, 20.3 and 13.6 ms for S+T (`time.txt`
  and two repeats), and 12.3 ms in the run of S+T+A, which plays the same games against this opponent: the same games
  give 12.3 to 20.3 ms, a spread several times the tripwire's 2 ms. What does not vary is the planner's work: 90.0
  `queenStep` calls a turn on average and 1,178 at most for S+T, 92.8 and 1,178 for `current` at v19's defaults. The
  rule adds one pass over the sites and no rollout; every maximum is far below the 50 ms limit, and the screen's G0
  judges the turns.

**The bar.** S+T passes bars 1-7 and the tripwires that can be read (the slow turns of the 8-thread runs are left to
the screen's quiet repeats).

**The parts' bars.** Both pass: S alone 0.5250 with the lower bound 0.5123, `rival1` +1.65 pp, flood +1.92 pp; T alone
flood +3.95 pp with the lower bound +2.90, 0.5000 against v19 (158 of 2,000 maps changed), `rival1` −0.04 pp. The pair is
the candidate.

**T's form.** No other form reaches the margin written before the runs, so the study's form stays. G3 (the gate at
three enemy mines) is the nearest: +1.44 pp against flood (+0.55..+2.32), 0.06 pp short of the 1.5 pp margin, with
+1.25 pp (+0.09..+2.41) against `rival1` and +0.25 pp against v19; on the proxy it reads as S+T (26 deaths, hpEnd
+0.92 ± 0.50; 13 deaths on the giant scripts for 9). It is one of five forms compared on these maps, so its lead is
partly the choice's; it is the first follow-up, as one parameter over the next version on fresh sets.

**The archers' bar.** Two of three conditions hold: +2.44 pp against `rival1` with the lower bound +1.30, and the same
games against v19 and flood. The third does not: **on the proxy's giant scripts S+T+A has 11 deaths against S+T's 9**
(v19: 25); 9 of the 11 are scripts where v19's queen lives (S+T: 3 of 9), with the same hpEnd (+1.92 ± 1.56 for
+1.98 ± 1.25); over all scripts 27 deaths for 25, on the killers' scripts 7 for 5. On the recorded Gold games the
archers and the pair save the same queens, and the archers lose a few others. What they do in local games
(`mech-rival1.txt`): own towers lost to giants 0.98 a game against 2.48 (S+T 2.40), enemy giant-turns on the board 42.6
against 66.0, our deaths 1.8 % against 5.0 %, at the price of 1.17 knight releases a game (9.25 against 10.42) and of
kills (15.8 % against 18.8 %; S+T 20.7 %); `rival` (R0) on set 3 +2.50 pp (+1.02..+3.98) against S+T's +0.40. By the
rule written before the runs the archers stay out of this candidate. `rival1` and R0 release giants in 85 % of their
games and Gold's players in about a quarter of theirs, so the local gain overstates the arena's; the new deaths on the
giant scripts are the question for the experiment that takes the archers up.

A caveat on that condition: it was not a test. The experiment's code plays the pilot's games, so the proxy gives the
pilot's numbers again, and the study's `proxy-giants.txt` already held 11 deaths for the pair with the archers and 9
for the pair when the bar was written; the bar was decided by a number not looked up. The difference is two deaths in
492 scripts, inside the noise of a count, and the condition was a strict inequality with no margin. The rule was
followed as written, and what it shows is that the proxy sees no gain from the archers on top of the pair, not that
they hurt; the local evidence for them (+2.44 pp against `rival1` on fresh maps) stands.

**Selected for the screen: S+T, `SITE_NEAR=100,PRESS_TOWER=220`.**

Before the screen the archers' code left `current` with its test (`archers.patch`: `git apply` puts `ARCHERS` back on
top of the screened code, with `RoutePlanner.nextTarget` counting knight barracks only and
`StrategyParamsTest.archersAnswerTheEnemysGiants`). After the cut S+T repeats its three series on set 3 game for game
(3,000 games, 0 differ), and `StrategyParamsTest`, `MainBotTest` and `BotFactoryTest` pass (24, 12 and 7 tests).

## P2 strategy screen (`screen.sh`; `screen-13/screen.txt` and `quiet.txt` in `replays/bench/exp-2026-11-17-press-towers/`; `g1.json`-`g6.json`, `flood.json`)

PV3 screen block 13 (seeds 1013000000 + 397 i, i < 2000; its number read from `docs/data/seed-ledger.json` before the
run, the entry written after it), `current?SITE_NEAR=100,PRESS_TOWER=220` against v19, the local champion and the
selected version; one series at a time, then the quiet repeats.

| gate | series | result |
| --- | --- | --- |
| G1 direct | 2,000 maps against v19; the v19 mirror for the maps changed | **S 0.5299 (95 % CI 0.5168..0.5430)**, 1,666 of 2,000 maps changed (83 %); 1,900 wins, 439 draws and 1,661 losses; by seat 931/212/857 and 969/227/804; **pass** |
| G2 boss | 500 maps, 3 threads at 200 ms, paired with v19's series | 1.0000 against 1.0000, Δ 0.0000; **pass** |
| G3 old | skipped (no `old`) | recorded |
| G4 field | 2,000 maps, paired with v19's series | 0.9974 against 0.9974, Δ 0.0000 (−0.0022..+0.0022); **pass** |
| G5 rival1 | 2,000 maps, paired with v19's series | 0.8165 against 0.7975, **Δ +0.0190 (+0.0067..+0.0313)**; **pass** |
| G6 replay proxy | `cgCounter` with v19 and the arm on the 2,211 Gold games of v11-v19 (`screen-13/proxy.csv`, sha256 `152ed9efac1fd3f28797654a9113e5146f1d25e2a7d081ac11b48b66585e6d31`, 4,422 rows), `tools/proxy_pair.py gate`, measured on v19's 266 scripts | the HP to knights on turns 0-49 **−0.23 (−0.50..+0.04)** against the limit +0.5 (v19's level 5.04); turns 0-99 −0.17 (−0.56..+0.21), 50-99 +0.06 (−0.24..+0.35); the contact turns under an own tower 99.97 % against 99.97 %; the opponent's script off the record before turn 50 in 3.8 % of the scripts (8.3 % by turn 75), so the gate is read; on the 1,945 other scripts −0.00 (−0.14..+0.14) on turns 0-49; **pass** |
| G0 | every candidate series | no error, timeout or extra line in 17,000 games (the flood series included); the slow turns at 8 threads (direct 11, rival1 15, flood 10; v19's own 9 as the opponent of the direct series, 7 against `rival1`, 10 against flood) repeated at 2 threads (the wave-lead experiment's `quiet.sh`, `*-quiet.json`): the same 12,000 games (0 differ), no slow turn; **pass** |
| flood, beside the gates | 2,000 maps, paired with v19's series (`flood.json`) | 0.8160 against 0.7701, Δ +0.0459 (+0.0331..+0.0586) |

Our queen's deaths on the block: against flood 9.20 % against v19's 13.65 % (−4.45 points, −5.44..−3.46), against
`rival1` 6.10 % against 7.57 % (−1.47, −2.30..−0.65), in the direct match 0.53 % against the mirror's 0.50 %, against
`field` 0.10 % against 0.05 %.

**The candidate passes the P2 strategy screen and is the local champion by P2.** One arm went to the block, so the
screen is the evaluation (P2 as amended on 2026-11-14). **S 0.5299 is below the 0.60 upload recommendation** (v12-v18
screened at 0.538-0.596, v19 at 0.600). G6's expected points, recorded as context (PV7): +0.12.

## What it means and what is open

- **No shrink from the development maps to the block**: 0.5272 on the fresh sets and 0.5282 on all six → 0.5299;
  `rival1` +1.31 pp → +1.90 pp; flood +5.09 pp → +4.59 pp; our deaths against flood −4.9 points → −4.5.
- **The gates measure the smaller half of the candidate.** The mirror and `rival1` move by the sites' part (T alone
  changes 8 % of the mirror's maps and scores 0.5000). The part the study chose it for, the towers in the gaps, shows
  against the flood opponent, which is not a gate, and in the proxy's deaths on the development scripts (25 for 52),
  which G6 does not read. The flood opponent is weaker than the players it stands for: v19 beats it in 77 % of the
  games on the block, and those players kill v19's queen.
- **The proxy's gate is nearly silent**, as written before the runs: −0.23 HP on turns 0-49 on v19's scripts with zero
  inside the interval (−0.00 ± 0.14 on the other 1,945). The forward check after an upload will read about 0.
- **The arena-side measures of this candidate** (the study's, on v19's 270 Gold games): our queen's deaths (15.6 % of
  the games; 32.1 % of the games where the opponent reaches four mines before turn 120, which hold 35 of the 42), the
  own towers at turn 100 in those games (3.6), the share of games with three towers or fewer at turn 100 (29 %).
- **Expected on the arena** (inferred): +0.3..+0.8 points. That is below what three placements resolve (M 2.46), so P1
  can say "not clearly worse" and no more; the measures above would be read on the candidate's own games.
- **Not shown locally**: opponents that flood on few mines (the gate does not open: v19 dies in 7 Gold games without
  the marker); how Gold's players answer a queen who walks to a site between their waves; the 31 races lost with four
  towers or more.
- **Follow-ups on record**: the gate at three mines (G3 above: +1.4 pp against flood and +1.3 pp against `rival1` over
  the screened form on the fresh maps, short of the margin; one parameter, on fresh sets, over the next version); the
  archers (`archers.patch`; the question is their new deaths on the giant scripts); the wider kiting rollout once its
  worst turn is cut (the study).
- **The flood opponent in P2's panel** (a PV8) is the user's decision. This experiment adds to its case: its series
  repeated on four fresh development sets and on the block (+3.3 to +7.2 pp a set, +4.6 pp on the block), and it told
  the parts apart where the mirror and `rival1` did not (T alone: +3.95 pp against flood, −0.04 pp against `rival1`).
- The defaults, the freeze (v20) and the upload are the user's decisions (the freeze: "After the screen", below).

## Checks and files

- **The artifact as a process** (informational; a freeze repeats it): `./gradlew procCheck
  -Pparams=SITE_NEAR=100,PRESS_TOWER=220` against v01 (`-PseedBase=5000`) and against `boss` (`-PseedBase=6000`), 30 maps
  each: 60/60 and 60/60 wins, `sameAsCurrent` 120/120, no timeout, no SLOW line, later turns at most 14.5 and 12.0 ms
  (artifact `e0aa7b50…37e5`, 91,526 characters of 100,000, build `ba3b1c41`, config `d363ec96`; not kept: `build/submit`
  is rebuilt by the next `submit`).
- **Tests**: `./gradlew test` in the worktree, 174 tests, 0 failures, 1 skipped; the new one is
  `StrategyParamsTest.pressTowerTakesTheCoveredSiteNearHerAgainstABoomingOpponent` (both seats; the hold and the
  ladder's part, the reach, the gate, the cover, the enemy towers, the first-wave window, `LATE_HOLD`, the touch rule's
  mine); `BotFactoryTest` reads the live defaults as v19's with `PRESS_TOWER=0,PRESS_MODE=5,PRESS_MINES=4`. `python -B
  -I -m unittest discover -s tools/tests`, 91 OK; the visualizer's tests, 18 pass.
- **Raw files** (gitignored, 243 MB, 247 files; copied to the main checkout's
  `replays/bench/exp-2026-11-17-press-towers/`): `dev-1` .. `dev-6` (the sweep's reports, `sweep.txt`, `runs.txt`; the
  guards' reports and `guards.txt` in `dev-1` and `dev-3`), `proxy-dev.csv`, `probe/` (the six local probes; `leg`,
  `leg2` and `leg3` are `legScan`'s outputs), `screen-13/` (the screen's reports, their quiet repeats, `proxy.csv`,
  `screen.txt`, `quiet.txt`). Everything is reproducible from the revision (85745ff with this experiment's uncommitted
  changes; the reports record the status and the sha256 of the changes), the seeds and the replays.
- The flags stayed in `current` off by default through the experiment (`current` played as v19); `flags.patch` is the
  code that was screened, and `archers.patch` on top of it restores the archers' arm.
- To repeat: `bash docs/data/exp-2026-11-17-press-towers/dev.sh` (the development sets; S+T+A after `git apply
  docs/data/exp-2026-11-17-press-towers/archers.patch`), `pooled.sh` and `sets_table.py` for the tables, `sweep.sh` with
  `TXT=guards.txt` for the guards, `proxy.sh` and `mech.sh` with the arms, then `ARM=SITE_NEAR=100,PRESS_TOWER=220 K=13
  bash docs/data/exp-2026-11-17-press-towers/screen.sh` and the wave-lead experiment's `quiet.sh` on the three reports.

## After the screen

The user's "Да, v20" (2026-11-17). Before the freeze:
- **No code left `current` after the screen** (the archers' arm had left before it): `git diff -- src` was
  `flags.patch` byte for byte when the preparation began, and the bot's sources were not touched after it.
  `PRESS_MODE` and `PRESS_MINES` stay parameters at their defaults, 5 and 4 (the gate at three mines is the first
  follow-up).
- **A trial run of the whole suite with v20's defaults** (`SITE_NEAR=100`, `PRESS_TOWER=220` set by hand in
  `cr.bot.current.Params`, then restored from a copy, byte for byte): beside the version-chain tests the freeze
  rewrites, three tests assumed v19's defaults and now spell them out: `StrategyParamsTest.siteNearChoosesTheTowersSites`
  (the default of v15-v19 as `SITE_NEAR=50`, with v20's choice, the site Y, asserted beside it), the v19 bot of
  `pressTowerTakesTheCoveredSiteNearHerAgainstABoomingOpponent` (`PRESS_TOWER=0`) and `CgAttributeTest`'s artifact of
  v16's rules (`SITE_NEAR=50,PRESS_TOWER=0` added). With v19's defaults all 174 tests pass (1 skipped).
- **`tools/freeze.py` and a field that changes a second time.** The tool appended the previous version's values to
  every older version's parameter string of `MainBotTest`. `SITE_NEAR` was 0 until v14, 50 in v15-v19 and is 100 in
  v20, and `Params.apply` takes the last value of a repeated key, so the strings of v08-v14 would have played with 50
  and their tests would have stopped the freeze after its files were written. The tool now leaves out a field the
  string carries already (a case in `tools/tests/test_freeze.py`; 91 tools tests pass).
- **A rehearsal of the freeze** with `--no-commit --no-merge` on a snapshot of the working tree: every step passed in
  72 s (the targeted tests, the identity on 100 maps, `submit`, `procCheck`, `playsAs`), then the whole suite in the
  frozen state (175 tests, 0 failures, 1 skipped); the tree was returned to the snapshot (the same tree id) before
  the freeze itself.
- The arm is the `current` default and frozen as v20 by `tools/freeze.py` (the freeze's entry in `docs/DEVLOG.md`;
  `docs/STATUS.md`, the local champion). The upload is the user's decision; P2 passes the version and does not
  recommend the upload (S 0.5299 against the 0.60 line).

## On the arena (2026-11-17)

The user uploaded v20 three times in Gold (agents 6891034, 6891820, 6894506): **23.67, 25.59 and 24.38** (ranks 7, 1 and
4 of 347-348), mean 24.55 against v19's 25.09; performance 24.57 ± 0.47 against 25.59 ± 0.45 (−1.02 ± 0.65; −0.64 ± 0.68
on the placement games alone). P1: not clearly worse, v20 selected (`docs/arena-uploads.md`, Eighteenth candidate). The
expectation written above was +0.3..+0.8 points: **the arena does not show it**, and both of its measures are below
v19's, inside the noise of three placements.

`arena.sh` (cgCounter for the forward check, the v13 study's probe on v20's 295 games and v19's 304, `cgAttribute
-Pbot=v19` on v20's games, the code of the games played after the placements), `arena.py` → `arena.txt`,
`arena_more.py` → `arena-more.txt`, `forward.json`.

- **The forward check (PV7) agrees by its rule**: on v20's own 293 scripts the recorded v20 less the proxy's v19 is
  +0.283 HP to knights on turns 0-49 (−0.022..+0.588) against G6's −0.229 (−0.502..+0.044). The intervals overlap by
  0.07 HP; the readings have opposite signs and are 0.51 apart, about 2.4 standard errors of their difference. In both
  the version whose own games the scripts are reads the worse one, which is what a home script would do to a reading
  of zero. On the same scripts the first contact comes with one own tower or none in 17.1 % for v20 and 17.4 % for
  v19, at turn 25.3 and 25.5: the first wave is met alike.
- **The measures named before the upload**, v19 → v20 (v19's 304 games hold the 34 its third upload played after the
  placement; the study's figures were on its 270):

  | measure | v19 (304 games) | v20 (295 games) | difference (95 %, bootstrap over the games) |
  | --- | --- | --- | --- |
  | our queen's deaths, share of the games | 14.8 % | 10.5 % | −4.3 points (−9.6..+1.1) |
  | the same where the opponent reaches four mines before turn 120 | 27.3 % of 128 | 22.7 % of 119 | −4.7 points (−15.8..+6.3) |
  | own towers at turn 100 in those games | 3.57 | 3.69 | +0.12 (−0.11..+0.38) |
  | own towers at turn 150 in those games | 3.43 | 3.75 | +0.32 (−0.02..+0.67) |
  | three towers or fewer at turn 100, share of the games that reach it | 33.9 % | 31.4 % | −2.6 points (−10.1..+5.2) |
  | own towers at turn 100, all games | 3.79 | 3.88 | +0.09 (−0.09..+0.25) |
  | own towers at turn 150, all games | 4.18 | 4.44 | +0.26 (+0.03..+0.48) |
  | lost races, share of the games | 23.0 % | 27.8 % | +4.8 points (−2.4..+11.6) |
  | won, share of the games | 62.2 % | 61.7 % | −0.5 points (−8.2..+7.9) |
  | the opponent's rating | 23.28 | 22.35 | −0.94 (−1.61..−0.30) |

- **What the rules change**: v19 would command otherwise in 232 of the 295 games, on 1,491 turns (median 6 a game), the
  first time at turn 45 (median; quartiles 21 and 66): a BUILD against a MOVE in 80 games, another MOVE in 79, a BUILD
  of another site in 72; 69 first differences before turn 30, 64 on turns 30-49, 68 on turns 50-99, 31 later.
- **The towers in the gaps are built.** The gate (from turn 30, the opponent at four mines or more, fewer than six own
  towers) is open in 148 games (50 %; v19 155), 68.6 turns a game there (v19 75.6: threat 27.1 against 32.4, hold 17.4
  against 19.9, clear 24.1 against 23.2). In the hold with a covered free site within 220 (2.9 turns a game; v19 4.5)
  v20 commands a tower on a free site on 1.62 of them and a top-up on 0.55; v19 0.11 and 3.34. Towers built in the hold
  on a covered site with the gate open: 0.42 a game in those games against 0.11 (over all games 0.21 against 0.06,
  +0.15, +0.09..+0.22). The second barracks stands in 74.9 % of the games against 65.1 % (+9.8 points, +2.2..+16.8),
  as against the flood opponent locally (38.8 % against 17.5 % there).
- **The deaths fell as the local games said.** 31 against 45; in the booming games 27 of 119 against 35 of 128;
  without enemy giants 12 of 222 (5.4 %) against 26 of 232 (11.2 %); with them 19 of 73 against 19 of 72: the deaths
  with enemy giants do not move. The HP to knights over the game 16.9 against 18.4 (−1.4, −4.9..+2.0), on turns
  150-199 3.8 against 5.0.
- **The races went the other way, which no local opponent showed.** 214 games reach turn 250 in each set: v20 wins 132
  (61.7 %), v19 144 (67.3 %). Within 5 HP v20 wins 25 and loses 37, v19 wins 51 and loses 27 (as player 0 14 of 28
  against 23 of 33, as player 1 11 of 34 against 28 of 45). Against the nine opponents both versions met five times
  or more (155 games of v20, 216 of v19), at v20's mix, v19's rates are 51.1 % won, 31.2 % lost races and 17.7 % deaths
  and v20's 51.6 %, 34.2 % and 14.2 %: the same wins, deaths turned into lost races. Against the rest of the field v20
  wins 72.9 % of 140 games (95 players rated 19.13 on average; 29 lost races, 9 deaths) and v19 81.8 % of 88 (58
  players, 19.16; 10 lost races, 6 deaths); 18 of the 29 are upload 1's, 17 were lost by 5 HP or less (v19: 4 of its
  10) and three are equal scores as player 1. These are mostly games where neither queen loses HP after the first
  wave: the mirror's and `rival1`'s gain (the sites') was expected there and is not seen, and nothing measured ties
  the losses to the rules either (the first wave reads the same on the same scripts). Open: whether the tighter sites
  cost something in such games that the probe does not record, or the field of upload 1 and chance did it. The
  sites' weight is also v15's lever (`SITE_NEAR=50`: 0.5425 against v14 on its screen, Gold mean 22.23 against
  22.61): twice now its local gain has not shown on the arena, and the towers in the gaps alone (arm T: 0.5000
  in the mirror, the flood opponent +3.95 pp) were never on the arena without it.
- **By the opponents' rating** v20 is above v19 against the players rated 24 or more (49.1 % of 108 games against
  44.7 % of 132) and below it from 17 to 24 (76 %, 65 % and 59 % of 42, 54 and 63 games against 83 %, 91 % and 69 % of
  23, 22 and 108). The Gold boss: 12 wins in 24 games against 3 in 15 (a two-sided Fisher test gives 0.09).
- **Enemy towers** (not named before the upload): our queen lost HP to enemy towers in 9 games (161 HP) against v19's
  12 (92 HP). In four of v20's races she stood at an own tower inside an enemy tower's range for 14 to 41 turns (53 HP
  in 923206262 against NitMpez, 34 in 923085672 against Vingte, 27 in 923098345 against Magus, 23 in 923580059 against
  Inferno_dragon), and four races were lost by less than the towers took (v19: one; its 922700771 cost 41 HP in 25
  turns and the queen). v19 answers the same there: in 923085672 and 923098345 its only other command is the tower's
  site at turn 18 or 17, in the other two it differs on 7 and 5 turns of 250. No rule of either version moves the
  queen out of an enemy tower's range while she tops up or waits: a candidate of its own.
- **Equal scores**: eleven of v20's games, four ranked wins as player 0 and seven losses as player 1 (v19: seven, four
  and three); CG ranks player 0 first in all 55 known games (`docs/rules/inferred.md`).
- **The 55 games after the placements** are all against one player, Yizhi1026, who placed new versions through the
  day: v19 won 20 of 34 from the earlier ones and v20 6 of 21 from the later ones (rated up to 29.5 at the fetch). They
  are 0.4 of the −1.02 between the pooled ratings.
- **The predictions**: the forward check "about 0" held (inside its interval, on the other side of zero); the deaths
  and the towers moved as predicted, the towers at turn 150 with an interval that excludes zero; the points did not
  come. What was listed as not shown locally stays open (opponents that flood on few mines; the players' answer to a
  queen who walks between waves; the races lost with four towers or more), and the races are where the result went.
- sha256 with CR removed: `arena.txt` `aa258c79…399e`, `arena-more.txt` `ea8ccdf6…eae1`, `forward.json`
  `c126f23d…564a`, `arena.sh` `1ffc4a1e…60cd`, `arena.py` `dfe35044…7837`, `arena_more.py` `f3190ee7…79ba`. Raw outputs
  (gitignored, `replays/study/gold-v20-2026-11-17/`, 43 MB, copied to the main checkout): `forward.csv` `1463fc35…fbe0`
  (586 rows), the probes' csv of both versions (`probe-v20/turns.csv` `e084bd3a…1b68`, `probe-v19/turns.csv`
  `85cc9f9b…22da`), the three `as-v19-upload-0N.txt` and the three code checks `code-*.txt`.
