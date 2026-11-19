# Experiment 2026-11-19: the archers retired, the safe stand riding (`ARCHERS=0,SAFE_STAND=3`; over v22)

## Why

- The study of 2026-11-19 (`docs/data/study-2026-11-19-after-v22/`) chose this candidate: the Gold giant users train
  their next giant once the last one is gone, so v22's archers, which shorten a giant's life, bring the next giant
  sooner and cost the knights. Against `gboomR`, a local giant user that re-trains that way, no archers (`ARCHERS=0`,
  v21's play) scored +10.55 pp (+8.15..+12.95) over v22 on development sets 1-2 (500 maps each, both seats); against
  `gboom`, which re-trains on the gold clock, −4.97 (−7.25..−2.70); `gboom4`, `rival1` and the mirror about level or
  unchanged. Every lighter archer form was level with v22 or below against `gboomR`.
- The safe stand (`SAFE_STAND=3`) rides: with no knight near, the queen does not top up the own tower she touches from
  inside an enemy tower's range but steps to the nearest point of its touch ring outside every enemy range. In the
  play's Gold games it would have saved 103 HP in 11 of 696 (the study's finding 7); locally it changed 15-16 of 500
  mirror maps (S 0.5005 and 0.5040); on the replay proxy's 2,245 third-party scripts it changed 66, +6.76 ± 2.96 HP at
  their end.
- The user's choice of 2026-11-19 ("v23 с уходом от башен"): a v23 = v22 with `ARCHERS=0` and the safe stand, through
  P2 as a targeted fix and then P1, rather than another upload of v21's artifact.

## The flags (`cr.bot.current.Params`; the code is the working tree's at the run, `candidate.patch`)

- `ARCHERS` stays as v22 has it (40 is v22's default); the candidate sets it to 0: no archer barracks, no hold of the
  knights' gold, no archer release, so the bot prints v21's commands in every game.
- `SAFE_STAND = N` (new, 0 = off = v22), in its corrected form (the one screened on block 17; the first form, the
  study's pilot rule as it was, went to block 16 and was changed after the code review below): with no enemy knight
  within `THREAT_RANGE` of her, a BUILD on the own tower the queen touches, **at `TOWER_HP` or more**, while she stands
  inside an enemy tower's range becomes a MOVE to the nearest of 72 points of that tower's touch ring (RoutePlanner's
  landing ring) **within N steps along the ring** (the engine pushes her out of the site on the way, so she slides
  along the ring) that lies on the board, touches no other site and lies 30 or more outside every enemy tower's range;
  of two as near, the one farther outside the nearest range (none: the top-up as before). A top-up below `TOWER_HP`
  stays where she stands. **In `LADDER_CLEAR`'s hold** with `HOLD_OVERLAP` (not in the flight under a threat), the
  spot where she stands and the end of the walk to the base tower count for nothing when they lie inside an enemy
  tower's range.
- The field ladder gains the study's two knobs, off by default (`FieldParams.GIANT_WAIT`, `GIANT_SAVE`), so that
  `gboomR` = `rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=0,GIANT_WAIT=1` exists in the code. `GIANT_SAVE`'s
  description now says what it does (the knights may spend the giant's 140 on the turn it is reached; it is in no
  series here).
- Tests: `StrategyParamsTest.safeStandStepsAlongTheRingOffAnEnemyTowersRange` (a position with every site 160 or more
  from the edges, both seats: the step's point on the ring, 30 outside the range, within three steps along it; the
  walk played turn by turn, touching the tower at every stop and ending outside the range, the top-up from there; no
  change below `TOWER_HP`, outside the range, under a threat with the touched tower's BUILD as the command, beyond the
  reach; a site beside the nearest point moves the target on) and
  `safeStandTakesTheHoldOutOfAnEnemyRange` (the hold with `HOLD_OVERLAP`: over four turns v22 stays inside an enemy
  tower's range that covers her spot but neither own tower's centre, the candidate leaves it; under a threat the
  flight is v22's); seven mutants of the rule (no threat gate, no `TOWER_HP` gate, no reach, no other-site check, no
  margin, no hold clause, the hold clause in the flight too) each fail one of them. The archers' two tests (`ARCHERS=0`
  against `ARCHERS=40`); `FieldBotTest.giantSaveAndGiantWait` (the knights' side of `GIANT_WAIT` at 100 gold too); the
  live-defaults assertion of `BotFactoryTest` reads v22's snapshot with `SAFE_STAND=0`. The whole suite: 183 tests, 0
  failures with v22's defaults; with the candidate's defaults (a trial on the first form, reverted) only the
  live-defaults assertion failed, which the freeze rewrites.

## Hypothesis

The candidate plays v21's game against every giant user and v22's elsewhere, except where the safe stand acts. So:
the mirror changes on a few per cent of the maps (the stand's), `boss`, `field` and the flood opponent change on few
games or none (no giants); against `gboomR` the candidate is well above v22, against `gboom` below it, against `rival1`
about level.

## The bar (written before the runs)

The gates of a targeted fix (`docs/local-screen.md`, Targeted fix):

- **G0**: no error, timeout or extra line in any candidate series; slow turns at 8 threads are repeated at 2 threads
  (`docs/data/exp-2026-11-15-wave-lead/quiet.sh`) and must hold the same games with none.
- **The direct match**: S ≥ 0.500 against v22 as a point estimate, with fewer than 10 % of the 2,000 maps changed
  against v22's mirror. Expected: 0.500-0.505, 2-4 % of the maps changed.
- **G2**: Δ against `boss` ≥ −1 pp (500 maps). Expected 0.0 (`boss` trains no giants; the stand may touch a game).
- **The regression tests** above.
- **G6** on v22's 267 Gold scripts: the HP to knights on turns 0-49 at most 0.5 above v22's, the contact turns under
  an own tower at most 2 points below, the opponent's script off the record by turn 50 in under 20 % of the scripts.
  Expected: 0.00 on turns 0-49 (the archer rule's first command differs at turn 69, the median, and the stand needs an
  enemy tower in range).

Beside the gates, written as the candidate's own bars (it is chosen for them):

- **`gboomR`**: Δ > 0 with the lower bound of its 95 % interval above +3 pp. The pilot: +10.55 (+8.15..+12.95).
  Below that the candidate's reason does not hold on fresh maps, and the record says so.
- **`gboom`**: Δ ≥ −8 pp (the pilot −4.97). **`rival1`** (G5, reported): Δ ≥ −2 pp (the pilot −0.83). **`field`**
  (G4, reported): Δ ≥ −2 pp (expected 0.00). **The flood opponent**: Δ ≥ −1 pp (the pilot: no game changed).

A candidate that passes is the local champion by P2; the default and the freeze (`tools/freeze.py v23
"ARCHERS=0,SAFE_STAND=3" ...`) await the user's word; P2's upload recommendation (S ≥ 0.60) does not apply to a fix
that leaves the mirror almost alone, and the upload is the user's.

What a missed bar means (added before block 17's run, after the code review): the gates decide P2. Of the candidate's
own bars, `gboomR`'s is its reason: if its lower bound falls to +3 pp or below, the record says the reason did not
hold on fresh maps and the study does not recommend the freeze. The others are recorded. `rival1`'s expected value,
from every earlier series of the same comparison (v22's archers over v21's play: +2.19, +2.74 and +1.12 pp in the
archers experiment), is about −2 pp, so its bar is close; it is reported, not a gate of a targeted fix.

## The screen (the plan)

`screen.sh` (`K=16` for the first form, `K=17` for the corrected one): PV3 screen block K (its number read from
`docs/data/seed-ledger.json` before the run; the entries are written after them), `current?ARCHERS=0,SAFE_STAND=3`
against v22, one series at a time with nothing else running: the direct match and v22's mirror (2,000 maps), `boss`
(500 maps, 3 threads, 200 ms), `field`, `rival1`, `gboomR`, `gboom`, the flood opponent (2,000 maps each, 8 threads,
50 ms), each paired with v22's series by `tools/bench_pair.py`; G6 by `cgCounter` with v22 and the candidate on the Gold
games of v22 (measured) and v11-v21 (context), then `tools/proxy_pair.py gate --measure v22`. One arm on a block, so
the screen is the evaluation. The summaries go to `block-K/`.

## The first form on block 16 (`screen-16/screen.txt` in `replays/bench/exp-2026-11-19-retire-archers/`; `block-16/`; `candidate-block-16.patch`, sha256 `32e3d83f…`)

PV3 screen block 16, the first form of `current?ARCHERS=0,SAFE_STAND=3` (the study's pilot rule: the redirect at any
tower HP, the reach as a straight line, the overlap clause in the flight too) against v22, the local champion and the
selected version; one series at a time (`K=16 bash docs/data/exp-2026-11-19-retire-archers/screen.sh`, 993 s). The
code review that ran beside it changed the rule (below), so this form is superseded; its numbers stand as a record.

| gate | series | result |
| --- | --- | --- |
| direct (targeted fix) | 2,000 maps against v22; v22's mirror for the maps changed | **S 0.5010 (0.4992..0.5028), 53 of 2,000 maps changed (2.6 %)**: 56 games of 4,000 differ from the mirror's, net +4 games (6 losses and 3 draws became wins, 4 wins and 3 draws became losses, 7 losses became draws, 3 wins became draws), our queen's final HP +2.45 a changed game; as CG ranks a level score 0.5018; **pass** (S ≥ 0.500, fewer than 10 % changed) |
| G2 boss | 500 maps, 3 threads at 200 ms, paired with v22's series | 1.0000 against 1.0000, Δ 0.0000, no game differs; **pass** (Δ ≥ −1 pp) |
| G3 old | skipped (no `old`) | recorded |
| G4 field | 2,000 maps, paired with v22's series | 0.9980 against 0.9978, Δ +0.03 pp (−0.02..+0.07), 41 maps changed (the stand); **pass** |
| G5 rival1 | 2,000 maps, paired with v22's series | 0.8211 against 0.8240, **Δ −0.29 pp (−1.48..+0.90)**, 1,871 maps changed (`rival1` trains giants); our queen's deaths 5.7 % for 2.7 %, its queen's 20.0 % for 14.2 %; **pass** (Δ ≥ −2 pp) |
| G6 replay proxy | `cgCounter` with v22 and the candidate on the 3,172 Gold scripts of v11-v22 (`screen-16/proxy.csv`, sha256 `643c6f21462c40e76bd2f2fde317874b3598ad2999c18addedf23ce629457a89`, 6,344 rows), `tools/proxy_pair.py gate`, measured on v22's 267 scripts | the HP to knights on turns 0-49 **+0.000 (+0.000..+0.000)** against the limit +0.5 (v22's level 5.02); turns 0-99 +0.030 (−0.137..+0.197); the contact turns under an own tower 100.00 % against 99.98 %; the opponent's script off the record by turn 50 in 0.0 % of the scripts (4.1 % by turn 75), so the gate is read; the candidate's lines differ from the record in 93 scripts; on the 2,905 other scripts −0.003 (−0.006..+0.001) on turns 0-49; the expected rating step, as context, −0.02; **pass** |
| regression tests | `StrategyParamsTest.safeStandStepsOffAnEnemyTowersRangeBeforeTheTopUp`, `archersBuildTheirBarracksOnceAGiantBarracksIsSeen`, `archersTrainBeforeTheKnightsAndTheirGoldIsKeptFromTheSighting`; `FieldBotTest.giantSaveAndGiantWait` | pass, both seats; the suite 182 tests, 0 failures |
| G0 | every candidate series | no error, timeout or extra line; slow turns at 8 threads in the direct match (8 games), against `rival1` (17), `gboomR` (22), `gboom` (14) and the flood opponent (12); their quiet repeats were stopped when the review changed the rule: **not judged** |
| `gboomR`, beside the gates | 2,000 maps, paired with v22's series (`gboomR.json`) | 0.6791 against 0.5945, **Δ +8.46 pp (+6.78..+10.15)**, 1,938 maps changed; our queen's deaths 25.6 % for 30.7 %, its queen's 38.3 % for 26.0 %; **the bar holds** (the lower bound above +3 pp) |
| `gboom`, beside the gates | 2,000 maps, paired with v22's series (`gboom.json`) | 0.7106 against 0.7558, **Δ −4.51 pp (−6.11..−2.91)**; our deaths 23.4 % for 15.8 %, its queen's 39.0 % for 29.9 %; **the bar holds** (Δ ≥ −8 pp) |
| flood, beside the gates | 2,000 maps, paired with v22's series (`flood.json`) | 0.8075 against 0.8073, Δ +0.03 pp (−0.02..+0.07), 11 maps changed (the stand); **the bar holds** (Δ ≥ −1 pp) |

The first form passed every gate it was judged on (G0's repeats not run) and every bar held. It is not the candidate.

## The code review (a workflow of three read-only reviewers, run beside block 16's screen)

Lenses: the stand's geometry and physics against `cr.core` and the referee; its interplay with the other rules of
`MainBot`; the tests, the opponent knobs and the bars. Each reviewer verdict was "issues". What was found and done:

- **The overlap clause acted under a threat** (two reviewers): in the flight with `HOLD_OVERLAP`, giving her own spot
  no value could trade a better-covered spot for her nearest tower's walk, still under fire, with knights within 250;
  the rule was meant for stands with no knight near. **Changed**: the clause acts only in `LADDER_CLEAR`'s hold.
- **The redirect acted on top-ups needed now**: the touch rule's top-up below `TOWER_HP` with a giant at the tower
  (`threat` counts knights only) could lose the tower while she walks; the study's 103 HP held 91 at 700 HP or more.
  **Changed**: the redirect acts only at `TOWER_HP` or more.
- **The reach was a straight line**: the engine pushes her out of the site on the way, so she slides along the ring
  (she keeps touching the tower and the rule does not oscillate), and the study's replay, which walked the chord,
  overstates the HP saved (an upper bound). **Changed**: the reach and the nearest point are measured along the ring;
  ties go to the point farther outside the nearest range; the ring and the touch distances use `LANDING_RING`,
  `QUEEN_RADIUS` and `TOUCHING_DELTA`.
- **A cycle in the hold** (P → H → B → P, a narrow window): the base walk's end inside an enemy range still counted.
  **Changed**: in the hold it counts for nothing too.
- **The tests**: half of the rule untested, the threat case passing whatever the gate, positions too near the board's
  edge for the engine's physics, no walk played, an orphaned javadoc. **Changed**: the two tests above, on a realistic
  position, with the walk played; seven mutants caught.
- **`GIANT_SAVE` does not keep the giant's gold** (the knights may spend it on the turn 140 is reached): not used in
  these series; its description now says so, and the study's finding 3 no longer reads `gboomI` as calibrated.
- **The bars**: `screen.sh` read the `gboomR` bar on the mean, the README on the lower bound (now printed from the
  summary); the `rival1` bar ignored the earlier series (about −2 pp expected); the bars' consequences were unsaid
  (both now in the bar's section).
- Not changed, low: the trigger treats any stand inside a range as shot (a tower shoots our nearest creep first); a
  pushed stop between two close sites could touch both on maps where MapGen left a gap under 66; one enemy top-up can
  grow its range past the 30 margin (a further step follows).

The corrected form on the development seeds (set 3, `3 + 397 k`, 500 maps, `replays/bench/exp-2026-11-19-retire-archers/dev-3/`):
S 0.4990 (0.4970..0.5010) against v22 with 6 maps changed; `gboomR` +9.80 pp (+6.32..+13.28), `rival1` −3.85 pp
(−5.99..−1.71), `field` +0.10. On the proxy's 2,245 third-party scripts of v11-v19 (`proxy-dev-v2.txt` there; csv
sha256 `62c80896…`): the stand alone changes 39 scripts (1.7 %; the first form 66), +9.51 ± 3.13 HP at their end
(+6.76 ± 2.96), no death either way; with the archers retired, 450 scripts, −1.89 ± 1.45 (the study's finding 14 for
no archers alone: −2.85 ± 1.49).

## The corrected form on block 17 (`screen-17/screen.txt` and `quiet.txt` in `replays/bench/exp-2026-11-19-retire-archers/`; `block-17/`; `candidate.patch`, sha256 `ebb5a0c7…`)

PV3 screen block 17, `current?ARCHERS=0,SAFE_STAND=3` with the corrected stand, against v22; one series at a time
(`K=17 bash docs/data/exp-2026-11-19-retire-archers/screen.sh`, 970 s, then the quiet repeats).

| gate | series | result |
| --- | --- | --- |
| direct (targeted fix) | 2,000 maps against v22; v22's mirror for the maps changed | **S 0.5015 (0.5003..0.5027), 23 of 2,000 maps changed (1.1 %)**: 24 games of 4,000 differ from the mirror's, net +6 games (5 losses became wins, 3 losses draws, 1 draw a loss), our queen's final HP +3.04 a changed game; as CG ranks a level score 0.5010; no slow turn; **pass** (S ≥ 0.500, fewer than 10 % changed) |
| G2 boss | 500 maps, 3 threads at 200 ms, paired with v22's series | 1.0000 against 1.0000, Δ 0.0000, no game differs; **pass** (Δ ≥ −1 pp) |
| G3 old | skipped (no `old`) | recorded |
| G4 field | 2,000 maps, paired with v22's series | 0.9968 against 0.9968, Δ 0.0000, 26 maps changed (the stand; the same score); **pass** |
| G5 rival1 | 2,000 maps, paired with v22's series | 0.8099 against 0.8140, **Δ −0.41 pp (−1.57..+0.75)**, 1,845 maps changed; our queen's deaths 6.0 % for 3.5 %, its queen's 20.6 % for 15.2 %; **pass** (Δ ≥ −2 pp) |
| G6 replay proxy | `cgCounter` with v22 and the candidate on the 3,172 Gold scripts of v11-v22 (`screen-17/proxy.csv`, sha256 `75c7d56a92b1a40ce41272dd326d9b05c1cb7ad822647fac8f810d86d7eb5e9b`, 6,344 rows), `tools/proxy_pair.py gate`, measured on v22's 267 scripts | the HP to knights on turns 0-49 **+0.000 (+0.000..+0.000)** against the limit +0.5 (v22's level 5.02); turns 0-99 +0.030 (−0.137..+0.197); the contact turns under an own tower 100.00 % against 99.98 %; the opponent's script off the record by turn 50 in 0.0 % of the scripts (4.1 % by turn 75), so the gate is read; the candidate's lines differ from the record in 92 scripts; on the 2,905 other scripts −0.002 (−0.005..+0.001) on turns 0-49; the expected rating step, as context, −0.02; **pass** |
| regression tests | `StrategyParamsTest.safeStandStepsAlongTheRingOffAnEnemyTowersRange`, `safeStandTakesTheHoldOutOfAnEnemyRange`, `archersBuildTheirBarracksOnceAGiantBarracksIsSeen`, `archersTrainBeforeTheKnightsAndTheirGoldIsKeptFromTheSighting`; `FieldBotTest.giantSaveAndGiantWait` | pass, both seats; seven mutants of the stand caught; the suite 183 tests, 0 failures |
| G0 | every candidate series | no error, timeout or extra line in 25,000 games; the slow turns at 8 threads (`field` 4, `rival1` 6, `gboomR` 15, `gboom` 17, flood 9 games; none in the direct match or against `boss`) repeated at 2 threads (the wave-lead experiment's `quiet.sh`, `*-quiet.json`): the same 20,000 games (0 differ), no slow turn; **pass** |
| `gboomR`, beside the gates | 2,000 maps, paired with v22's series (`block-17/gboomR.json`) | 0.6910 against 0.5976, **Δ +9.34 pp (+7.68..+11.00)**, 1,927 maps changed; our queen's deaths 24.9 % for 29.9 %, its queen's 39.2 % for 25.4 %; **the bar holds** (the lower bound +7.68 above +3 pp) |
| `gboom`, beside the gates | 2,000 maps, paired with v22's series (`block-17/gboom.json`) | 0.7085 against 0.7620, **Δ −5.35 pp (−7.01..−3.69)**; our deaths 24.1 % for 15.4 %, its queen's 38.6 % for 28.8 %; **the bar holds** (Δ ≥ −8 pp) |
| flood, beside the gates | 2,000 maps, paired with v22's series (`block-17/flood.json`) | 0.8027 against 0.8027, Δ 0.0000, 10 maps changed (the stand); **the bar holds** (Δ ≥ −1 pp) |

**The candidate passes P2 as a targeted fix** (G0, S ≥ 0.500 with 1.1 % of the mirror's maps changed, `boss`, the regression tests,
G6; G4 and G5 beside them) **and is the local champion by P2**; every bar of its own holds. One arm went to the block, so
there is no final evaluation. P2's upload recommendation (S ≥ 0.60) does not apply to a fix that leaves the mirror
almost alone; G6's expected points, as context (PV7), −0.02: the proxy judges turns 0-49, and neither rule acts there.
The default and the freeze (`tools/freeze.py v23 "ARCHERS=0,SAFE_STAND=3" ...`) await the user's word.

## After the screen

The user's "Да, v23" (2026-11-19). Before the freeze:
- **The code is the screened one**: `git diff -- src` was `candidate.patch` byte for byte after the screen; since then
  only a test changed (`CgAttributeTest`'s artifact of v16's rules now spells out `SAFE_STAND=0`, so that it keeps v16's
  meaning under v23's defaults).
- **A trial run of the whole suite with v23's defaults** (`ARCHERS = 0`, `SAFE_STAND = 3` set by hand in
  `cr.bot.current.Params`, then restored from a copy, byte for byte): 1 failure of 183, the chain the freeze rewrites
  (`BotFactoryTest.frozenSnapshotIsIndependentOfLiveDefaults`). No other test assumed the old rules: the archers' and
  the stand's tests spell their values out, and `MainBotTest`'s chain passes as it is (the stand acts in none of its
  fixture games). With v22's defaults all 183 pass, none skipped (the five recorded games are in the worktree).
- **A dry run of the freeze** (`tools/freeze.py ... --dry-run`). No rehearsal on a snapshot: `ARCHERS` changes its
  default a second time (40 back to 0), which the tool handles since 2026-11-17 (`SITE_NEAR` at v20: the older
  versions' strings keep their own values), and `SAFE_STAND` is new, as `ARCHERS` was at v22.
- **Expected at the upload**: v23 plays v21's games against every giant user and v22's elsewhere except where the stand
  acts (1.1 % of the mirror's maps), so `playsAs` may not tell v23 from v22 or v21 on the maps it tries, and
  `tools/arena.py follow v23` may print its warning about that. The artifact's bytes, the build marker of the first
  finished game and `cgAttribute` tell the builds apart.
- The arm becomes the `current` default and is frozen as v23 by `tools/freeze.py` (the freeze's entry in
  `docs/DEVLOG.md`; `docs/STATUS.md`, the local champion). The uploads are the user's: two under P1 against v22's three
  placements; the expected 0..+0.4 points are an inference.

## Checks and files

- `./gradlew test`: 183 tests, 0 failures; the safe stand's seven mutants each caught (`mutate.py` in the session's
  scratchpad: no threat gate, no `TOWER_HP` gate, no reach, no other-site check, no margin, no hold clause, the hold
  clause in the flight too); `python -B -I -m unittest discover -s tools/tests` 92 OK; the visualizer's tests 18 pass.
- `./gradlew procCheck -Pparams=ARCHERS=0,SAFE_STAND=3` on 30 maps against v01 (seeds from 5000), `boss` (6000) and
  `rival1` (7000): 60/60, 60/60 and 50/60 wins, `sameAsCurrent` 180/180, no timeout, late line or SLOW line; the
  artifact `c8a70a03…`, 97,327 characters of 100,000 (2,673 left: the retired archers' code is still in it), build
  `534436f9`, config `51bd9887` (a check only; the freeze builds its own with the defaults).
- Files: `screen.sh`, `candidate.patch` (block 17's code) and `candidate-block-16.patch`, `block-16/` and `block-17/`
  (the pairings' summaries). Raw reports (gitignored; copied to the main checkout): `replays/bench/exp-2026-11-19-retire-archers/`
  (`screen-16/`, `screen-17/` with `quiet.txt` and the repeats, `dev-3/`, `proxy-dev-v2.csv` and `.txt`).
