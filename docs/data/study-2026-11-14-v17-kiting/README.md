# Study 2026-11-14: what the kiting rollout did on the arena (v17's 270 Gold games beside v16's 270)

## Question

v17 = v16 with `KITE_SIM=3` (the kiting step chosen by a 3-turn rollout through `Rules` of the 8 headings best by v08's
static score and standing still; `docs/data/exp-2026-11-14-kite-sim/`) was selected under P1 on 2026-11-14: three Gold
placements 22.49, 22.84 and 23.84 against v16's 20.94, 22.07 and 21.98, "not clearly worse", +1.39 (`docs/arena-uploads.md`).
The candidate was the first judged on the arena replay proxy (`cgCounter`, `docs/data/study-2026-11-14-replay-proxy/`),
whose prediction it carried to the arena. The user's "Да, замерь": measure what the rule did there, as the proxy's first
forward check (a prediction made before the games it is checked on). No bot code was changed and no P2 block was used.

## Predictions, written before the v17 games were traced

Seen before this section was written: the placement scores, the wins, the deaths and the lost races of both versions
(the manifests, for the upload records). Not seen: any per-turn trace of v17's games, the HP by phase, the cover, the
footprint, the proxy on v17's scripts.

The proxy's prediction for v17 less v16 (HP lost to knights, the `ArenaProbe` definition the proxy shares; paired by
script, mean ± 1.96 SE; `replays/study/replay-proxy-2026-11-14/kite-sim.csv`, the arm `current?KITE_SIM=3`, which plays as
v17):

| scripts | n | v16's level, turns 0-49 | turns 0-49 | turns 0-99 | turns 50-99 | contact turns 0-99 |
| --- | --- | --- | --- | --- | --- | --- |
| all Gold scripts of v11-v16 | 1,368 | 7.50 | −1.12 ± 0.22 | −1.79 ± 0.33 | −0.67 ± 0.24 | −0.76 ± 0.23 |
| v16's own placement games | 266 | 8.15 | −1.35 ± 0.58 | −2.15 ± 0.79 | −0.80 ± 0.50 | −1.28 ± 0.53 |

Nearly all of it falls on turns 25-49 (turns 0-24: −0.01). The local reference (`docs/data/exp-2026-11-14-kite-sim/`): the
queen's deaths against `rival1` 18.0 → 11.6 % on screen block 10; S 0.555 against v16.

How each check is read (fixed now):
1. **The raw arena step**, v17's 270 placement games less v16's 270 (different opponents), HP lost to knights on turns
   0-49 and 0-99 with a bootstrap over games (2000 resamples, seed 1): *consistent* with the proxy if the 95 % interval
   holds the prediction (−1.12 / −1.79); *direction shown* if the interval lies below zero; *refuted* if it lies wholly
   above the prediction. The v16 study's interval for the first-wave HP had a half-width of about 1.6 HP, so this check
   alone is not expected to resolve a 1.1-HP step.
2. **The adjusted step:** the same with the opponent's first wave held fixed (a regression on the first enemy knight
   release's turn and distance, the knights released before turn 50, the opponent's rating, the starting HP and the
   seat), the same three readings.
3. **The half-real step:** on v17's scripts, the recorded v17 less the proxy's v16 on the same scripts; on v16's scripts,
   the proxy's v17 less the recorded v16. Read against the proxy's prediction on the same scripts.
4. **The proxy's identity on new games (V1):** `cgCounter` with v17 on v17's own scripts repeats every recorded command
   up to the end of each validated game; with v16 on v16's, the same. A miss is a proxy defect.
5. **The cover tripwire** (the experiment's bar 5, now on the arena): the share of contact turns (an enemy knight within
   250) on turns 0-99 with the queen inside an own tower's range does not fall by more than 2 points.
6. **The mechanism:** v16's answers on v17's recorded positions (`cgAttribute -Pbot=v16`) differ mainly on turns with an
   enemy knight within 250, where the rollout acts; the HP a contact turn falls where the HP falls.
7. **The deaths and the results** are described with their intervals and the rating model, as in the v16 study; the
   proxy cannot judge the deaths.
8. **The local column:** the same probe on local games of v17 and v16 against v16 and `rival1` (200 development maps
   1 + 397 k, both seats), so every arena measure has its local counterpart by the same definition.

## Data

- **Games:** v17's three Gold placements (agents 6882833, 6882862, 6882887; artifact `80e4081d`, `cgAttribute` SAME
  270/270) and v16's three (6881398, 6881967, 6882053; `5fe1d7c2`, SAME 270/270); replays in the main checkout's
  `replays/arena/v1{6,7}/gold/upload-0{1,2,3}/games`, manifests and placement snapshots `docs/data/arena-<agent>-*-2026-11-14.json`.
  All 270 placement games of each version are measured, the referee's removals included (v16 4, v17 1; `cgCounter` skips
  them, so the proxy has 266 and 269 scripts).
- **`probe.sh`** (beside this file; 2026-11-14 22:16-22:27, nothing else running): the v13 study's `ArenaProbe`, unchanged,
  on both versions' games (v16's run repeats the v16 study's files byte for byte); v16's answers on v17's positions
  (`cgAttribute -Pbot=v16`); the proxy (`cgCounter`, bots v16 and v17) on the 540 scripts of both placements; the probe on
  local games of v17 and v16 against v16, `rival1`, `rival` and `field` (200 maps 1 + 397 k, both seats, one process at a
  time).
- **Study probes** (compiled against `build/classes/java/main` like `ArenaProbe`, not part of the build):
  `AnswerProbe.java` (v16's and v17's lines on every turn of v17's records, as `cgAttribute` follows them; v17's own
  answers repeat the record on all 59,171 turns), `LocalProxyProbe.java` (the real local games of v17, v16, v15 and v11
  against the four opponents with a 10 s turn limit, and the proxy's runs of each bot on the other versions' games),
  `ReferenceProbe.java` (the pre-contact features of every script), `PriceProbe.java` (each differing decision resolved
  with v16's answer on v17's recorded state).
- **Scripts** (from the repository root, `python -B -I docs/data/study-2026-11-14-v17-kiting/<script>`, each writing the
  `.txt` beside it; definitions in each docstring): `hp.py` (checks 1-4), `cover.py` and `footprint.py` (5-6),
  `results.py` (7-8), `reference.py` (a reference for check 3 matched on pre-contact features), `bias.py` (the proxy on local
  games with the true step known), `robustness.py` (placement-level tests, two-level bootstrap, seed spread, common opponents,
  the opponents' reaction, the rating model), `price.py` (the price of each decision). Bootstrap: games resampled within each
  version, 2000 resamples, `random.Random(1)`, unless a script says otherwise; local games pair by map (both seats averaged,
  SE over 200 maps).
- **How it was made:** two rounds of agents on 2026-11-14/15. Round 1: three analysts (`hp`, `cover`/`footprint`,
  `results`), an independent verifier for each (all 33 headline claims recomputed and confirmed) and a completeness critic,
  whose five major points round 2 answered: four analysts (`reference`, `bias`, `robustness`, `price`) and verifiers for
  the first three (all 34 checks confirmed; their objections to the readings are taken into sections 2, 5 and the limits;
  `price` checked itself by five second-path checks). The laptop's Modern Standby (System log 506/507, 23:29-03:02 in spells and 03:02-10:34) stalled agents
  overnight; the runtime restarted them, and no result depends on time.
- Revision: master at 57e1dd6 (v17's code) with this directory and the records uncommitted; Java 17.0.12, Windows 11.

| file (gitignored; `replays/study/gold-v17-2026-11-14/`) | sha256 |
| --- | --- |
| probe-v17/turns.csv, events.csv, waves.csv | `cc47fd5d…60f8`, `caabe288…abfc`, `a260b107…81b8` |
| probe-v16/ (the v16 study's run, repeated) | `fddc4bf6…3beb`, `67727f87…090a`, `e9cb7c01…7616` |
| proxy.csv (1,070 rows) | `30966127540312588a6221c1774ffd5102e6e44bfbb7b6153fecf3a869d8f718` |
| answers-v16.csv, answers-v17.csv | `5c7314a1…4945`, `ce21272c…542c` |
| local-v1{6,7}-vs-{v16,rival1,rival,field}/ | in `probe-run.log` and `cover.txt` |
| local-proxy.csv (11,200 rows), local-proxy-v11.csv (4,800) | `d91afa16b0875ffdceb5c74e45620180bdf40f2b9a2631204ec0a951d80b6cd0`, `631303a25b4febd9ed1ca254367f64a384f50d62cb50660195d81cb20f02c260` |
| reference/contact.csv | `8bf180b6838e3dd01ed4cbaa90bf8bfb75e0eb9b92ee3a80387339dca0b233d7` |
| prices.csv (10,626 rows) | `3ecc08efb32ee8cf7b8e3c6aaee33cf162dd81a94adede0951b7144e0abb8659` |

## Findings

### 1. The eight checks (`robustness.txt` holds the full table)

| check | reading under the README's rule | at the placement level (three placements a side) |
| --- | --- | --- |
| 1. raw arena step, HP to knights | turns 0-49: −0.99 (−2.43..+0.42), **consistent**, direction not shown; turns 0-99: −1.85 (−3.67..−0.08), **consistent, direction shown** | not resolved: permutation p 0.20 and 0.15 (one-sided), two-level bootstrap −3.28..+1.13 and −4.34..+0.65; the 0-99 bound is off zero in 17 of 20 bootstrap seeds; v16's own placements spread as much as the step (8.22 / 9.86 / 6.18 HP on 0-49) |
| 2. adjusted step | −0.73 (−2.08..+0.57) and −1.49 (−3.14..+0.15): **consistent**, direction not shown | the same |
| 3. half-real step | v16's scripts: −1.35 ± 0.58, the prediction's own row (a repetition); v17's scripts: −2.02 ± 0.57, for which the README fixed no prediction (section 2) | negative in all six placements, no excess spread |
| 4. V1 identity | **holds** on all 535 new scripts; the probe and the proxy agree on all 3,745 game-phases | holds in each placement |
| 5. cover tripwire | −0.03 points (−0.21..+0.10): **passes** (both versions near 99.9 %, so it catches only a gross failure) | — |
| 6. mechanism | v16 differs on 10,626 turns, **all of them contact turns** (an implementation check); HP a contact turn on turns 0-99 −0.066 (−0.132..−0.003) | HP a contact turn: p 0.15, off zero in 15 of 20 seeds (borderline) |
| 7. deaths and results | deaths 19.3 → 13.3 % (−5.9, −12.2..+0.4), wins 59.6 → 65.9 % (+6.3, −1.9..+14.4) | **each of v17's placements beyond each of v16's** in deaths, wins, the game's HP to knights and the HP a contact episode (p 0.05, the floor) |
| 8. local column | v17 less v16, HP to knights 0-49: v16 −0.69 ± 0.34, `rival1` −1.50 ± 0.49, `rival` −0.62 ± 0.30, `field` −0.37 ± 0.12; S +0.061, +0.080, +0.041, +0.003 | — |

The placebo window, turns 0-24 (no contact yet, the bots alike), is null everywhere: the raw arena −0.01 (−0.43..+0.40),
the proxy's halves −0.01 ± 0.04 and −0.02 ± 0.03, the local games ± 0.03.

### 2. The proxy's forward check

**The mechanics are exact.** On the 535 new scripts every bot repeats its own recorded game (V1); the probe's and the
proxy's HP agree on every phase. On the local games, where the true step is known (the same opponent bot, map and seat;
`bias.txt`), every estimate the proxy makes reproduces it on turns 0-49:

| local, HP to knights on turns 0-49, pooled over the four opponents | value | error against the true step |
| --- | --- | --- |
| the true step T, real v17 less real v16 | −0.79 ± 0.21 | |
| the proxy's prediction from third-party scripts (v15's games; how the arena prediction was made) | −0.81 ± 0.21 | −0.02 ± 0.02 |
| the half-real step on v17's games (real v17 less the proxy's v16) | −0.78 ± 0.21 | +0.01 ± 0.03 |
| the half-real step on v16's games (the proxy's v17 less real v16) | −0.81 ± 0.21 | −0.02 ± 0.02 |
| their mean (the symmetric estimate) | −0.80 ± 0.21 | −0.00 ± 0.02 |
| the prediction from v11's games (lines leave the record before turn 25 in 64-79 % of the runs) | | +0.00 ± 0.04 |

The v15 row is a weak third-party test on these turns (v16 repeats v15's record until turn 50 or never leaves it in 77 % of
the runs, so it is nearly the half-real step on v16's games); the v11 row is the far one. No single opponent's error
exceeds 0.06 HP (their intervals reach ±0.09); on turns 0-99 the largest pooled error is +0.08 ± 0.06 (the half-real step
on v17's games). The contact turns carry home-script biases of opposite sign on the two halves (+0.27 ± 0.11 and
−0.34 ± 0.13), which their mean removes (−0.03 ± 0.09); on the arena the halves differ the same way (+0.77, −0.01..+1.57,
against +0.61 ± 0.16 locally), an interval at zero that also holds the two placements' fields. The opponent left its
script by turn 50 in 11 % of the local runs (32-33 % against `field`, 3-7 % against the others; 4-8 % on the arena);
dropping those runs moves no error on turns 0-49 and shrinks the contact-turn biases by about a quarter.

**On the arena, the proxy's step on v17's own scripts is larger than its prediction; on v16's it is not.** The symmetric
mean over both placements' scripts is −1.69 (−2.12..−1.28) HP on turns 0-49 and −2.42 (−3.01..−1.87) on 0-99, against
the prediction's −1.12 ± 0.22 and −1.79 ± 0.33; on turns 0-49 the gap is −0.57 (−0.98..−0.19 with the 266 shared v16
games resampled together; `bias.txt`'s −1.04..−0.09 resamples them apart), where the local test expects +0.01 ± 0.02.
The gap comes from v17's half: against the older third-party scripts, v17's scripts give a step larger by −0.96
(−1.57..−0.38) with bot v16 losing 1.80 HP more (+0.46..+3.17), v16's scripts −0.29 (−0.90..+0.36) and +0.80
(−0.44..+2.12). The opponents' first waves are alike in both placements (section 5), and on v17's scripts the record
meets scripts its own play shaped while v16 is the counterfactual (on v16's the roles flip; bots show no such bias,
players might). So the excess, about the size of the halves' difference (−0.67, −1.46..+0.17), is either a difference of
v17's opponents that the probe's first-wave measures do not see or a home-script bias of a kind the local test cannot
exercise; this study cannot tell which. Features fixed before the first contact (the era, the first contact's turn, the
towers then, our first release, the starting HP) explain little of a script's step (R² 0.03-0.11, `reference.txt`): the
reference they give for v17's scripts is −1.17 ± 0.32 by the lead model (chosen by a rule fixed before any prediction for
v17; the half-real −2.02 lies off it at z −2.56) and −1.43..−1.65 with the era trend extrapolated (z −0.96..−1.48); the
half-real step lies off the reference in 4 of 12 model variants on turns 0-49 and 2 of 12 on 0-99, only in the era-free
ones, and the reference's SE is somewhat understated (it holds the model choice fixed).

**The raw step and the rating agree with both sizes.** The raw step, −0.99 (−2.43..+0.42) on turns 0-49, holds −1.12 and
−1.69; paired by the 64 opponents both versions met it is −0.88 (−3.27..+1.42). On the rating, the experiment's
expected +1.2 points (−1.79 HP at the five Gold steps' 0.67 points per HP) meets the arena's performance step +1.00 ± 0.59
(z −0.34) and placement-mean step +1.39 (z +0.19); the half-real −2.61 on turns 0-99 would expect +1.75 (z −1.26). The
rating step itself: z +1.69 (one-sided p 0.045), the placement scores' t-test one-sided p 0.031 (two-sided 0.062), the
permutation at its floor 0.05.

### 3. The mechanism: where and how the rollout acts (`footprint.txt`, `price.txt`, `cover.txt`)

- **On v17's positions v16 would command otherwise in 265 of 270 games, on 10,626 turns (18 %), every one a contact turn**
  (83.9 % of the contact turns), from turn 27 (median; on the first contact turn in 149 games). In 79.6 % both bots move,
  to different points; in 14.3 % v17 stands and builds on the site it touches where v16 would step away (778 top-ups of a
  tower at 700 HP or more, 735 below 700, 8 new towers); in 3.2 % it walks to a tower; in 2.9 % it steps where v16 would
  have stayed. Over all contact turns v17 stands on 15.6 % (v16's answers 5.3 %).
- **The price of each decision** (`PriceProbe`: v16's answer on v17's recorded state, the opponent's lines fixed): on the
  turn itself +0.018 HP a decision (+0.010..+0.026; 92.6 % change nothing that turn); over three turns, with v17's
  recorded commands after the decision, +0.197 (+0.174..+0.224), most of it on the two turns after. After one turn v17
  stands 5.1 nearer the nearest knight, after three 8.6 farther: the trade the rollout's 3-turn score makes. By phase
  +0.32 on turns 0-49, +0.12 on 50-99; by choice, over three turns (on the turn): another move +0.18 (+0.02), the stand
  +0.17 (−0.01), a step where v16 would top up the tower it touches +1.19 (+0.47; 209 decisions), a walk to a tower where
  v16 would step +0.01 (−0.23; 345). 5.4 % of the decisions cost HP over three turns, 16.7 % save. Summed over
  a game's turns 0-49 the prices give +0.47 (one turn) and +3.16 (three turns), around the half-real −2.02; they are
  marginal effects along v17's own path, not a game difference.
- **The contacts become more, shorter and cheaper:** 9.35 → 10.40 contact episodes a game, 5.2 → 4.5 turns and
  2.60 → 1.87 HP an episode (−0.73, −1.21..−0.26; placement p 0.05, two-level −1.32..−0.20). The HP a contact turn falls
  under two, three and four or more covering towers (−0.09, −0.11, −0.06 over the game) and not under one.

### 4. The cover

The tripwire passes. The contact turns under three own towers or more rise on turns 0-99 (24.9 → 29.1 %, +4.2,
+0.2..+8.3; off zero in 19 of 20 seeds, placement p 0.10) and under four or more (8.3 → 11.6 %, +3.3, +0.5..+6.0); the
local games show +4.3..+5.9 points under three or more against all four opponents. The rollout keeps the queen under the
towers, as v08's binding requires, and more often where they overlap; the nearest tower's HP is unchanged.

### 5. The deaths and the results (`results.txt`, `robustness.txt`)

- **The deaths fall in every placement: 52 → 36 in 270 games**, every v17 placement (13.3, 14.4, 12.2 %) below every v16
  placement (22.2, 20.0, 15.6 %): permutation p 0.05 (the floor with three a side), placement t-test p 0.045; paired by the
  64 common opponents −10.5 (−19.6..−2.0); but the game-level interval −12.2..+0.4 points holds zero in all 20 bootstrap
  seeds, the two-level one −12.6..+1.1 too, and v16's own placements span 6.7 points, more than the step. Not
  established; the strongest of the arena's signs. The deaths fall where
  the rollout acts: all but one of the 88 come in contact; by phase 3 → 0 on turns 25-49, 10 → 5 on 100-149, 21 → 15 on
  150-199, 14 → 13 on 200-249 (median death turn 166 → 185). Locally: `rival1` 11.8 → 8.5 %, the mirror 1.8 → 0.8 %.
- **The games last longer and end in races:** 209 → 219 turns; won races 109 → 132, lost races 57 → 56 and closer (37 of
  56 within 10 HP, the margin 13.8 → 9.3 HP); kills 48 → 45. Wins +6.3 points (placement p 0.05, t-test p 0.034).
- **The fields are equally hard** by the rating model (v16's rating expects 161.0 wins against v16's field, 160.5 against
  v17's), with the same mean rating (20.33), first waves (the first enemy knight release at turn 14.9 → 15.3, 997 → 1018
  from our queen, 2.84 → 2.85 releases before turn 50) and starting HP (61.0 → 60.3); v17 met more players rated 22 or more
  (59 → 90 games) and won 54 % of them against 36 %. **No reaction of the opponents is visible** after the first wave:
  their knight releases per 100 turns, giants, release distances and income hold zero, with wide intervals (giants
  −0.05..+0.27 a game; the release distance is measured to our queen, so v17's own positioning moves it): an absence of
  evidence between two different sets of opponents, not a demonstration.

### 6. What it means for PV7 (evidence for the user's decision; no policy changes here)

- The proxy's mechanics are exact on new games and, against bot opponents, every estimate it makes of this step is exact
  to 0.02 HP on turns 0-49 pooled (single opponents within ±0.09), from the near and the far third-party scripts alike.
- Its forward prediction had the right sign and about the right size on the rating (+1.2 predicted; +1.00 ± 0.59 and +1.39
  on the arena). On the scripts available before an upload (the control's own placements, v16's here) its step, −1.35,
  matched the prediction from the older scripts (−1.12); the larger step on v17's own scripts (−2.02) is either v17's
  opponents or a home-script bias of players' kind, and this study cannot tell which. A P2 check on the proxy would read
  the candidate on the selected version's latest placements (the estimate that was exact locally, −0.02 ± 0.02) with the
  older scripts as context, and treat the candidate's own later placements as a check, not as the measure.
- What one step cannot show: the proxy's scale (at the placement level the arena's HP step is not resolved), human
  opponents' reactions (the local bots do not time their waves by our queen), the deaths and the economy after turn ~75,
  and candidates that change the opponent's early game, where the scripts have more to get wrong.

## Limits

- Three placements a side: the placement-level tests have a floor of p 0.05 one-sided, and the arena HP measures do not
  reach it. The game-level readings the README fixed stand as written; where the placement level or the bootstrap seed
  disagrees, the table above says so.
- The prices hold v17's later commands fixed and count only the queen's HP within one or three turns (not the towers' HP,
  the knights killed or the gold); the counterfactual is crude by construction.
- The reference for v17's scripts rests on features that explain a tenth of a script's step; it cannot separate a field
  effect from a home-script bias that bots do not show and players might.
- The local opponents are four bots of this project; their reaction to the new kiting is not a player's.
- Thirteen arena measures were tested at the placement level with no correction for multiplicity, the one-sided p taken
  in each measure's own direction (for the measures without a stated direction the two-sided p, twice it, is the valid
  one), and the measures at the floor are not independent (the HP an episode is the game's HP over the episodes; the
  deaths and the wins come from the same games). The between-placement spread can only disqualify a measure, never
  establish one.
