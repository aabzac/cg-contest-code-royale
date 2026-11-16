# Experiment 2026-11-15: the second tower before the first wave (`WAVE_LEAD`, `WAVE_TOWER_HP`, `MINE_WAIT`; over v17)

## Why

- The study of the same day (`docs/data/study-2026-11-15-next-candidate/`) chose this candidate. In 105 of v17's 270 Gold
  games the enemy's first wave meets the queen with one own tower: 11.48 ± 0.82 HP to knights by turn 50 and 53.3 % won,
  against 4.44 ± 0.50 and 73.1 % with two towers. v17 builds the first tower at about turn 13, gives it six top-ups (it
  reads 196, 292, 388, 484, 580, 676, 772) and only then walks to the second site; in 39 % of the games the knights come
  first, and the defence rule then builds a fresh 200-HP tower under contact.
- The retired static cap of 2026-11-09 (`WAVE_TOWER_HP`: the first tower's top-ups end at H while a wave is coming), read
  on the replay proxy for the first time on the frozen v16: −1.20 ± 0.26 HP to knights on turns 0-49 at 500 and −1.46 ± 0.29
  at 400 (1,368 Gold scripts of v11-v16), all of it in the scripts the control meets with one tower, none where the first
  contact comes after turn 27. On 500 development maps it scores 0.5665 (0.5373..0.5957) against v16, `rival1` +1.6 pp,
  `field` −0.4 pp; over v12 it was level (0.5025; `docs/data/exp-2026-11-09-meet-waves/`).
- A lower threshold for every tower loses (`current?TOWER_HP=500`: 0.4525 against v17, `rival1` −9.6 pp): the saving is the
  second tower's timing, the cost is tower HP. So the rule should cut the pump only where the wave would otherwise win the
  race, which is the variant the records left untried ("the first tower's pump capped by the knights' distance").
- The user's "Да, начинай" (2026-11-15). The rider `TRAIN_END` was not asked for and is not in this experiment.

## The flags (`cr.bot.current.Params`, all 0 = off, so `current` plays as v17)

- `WAVE_TOWER_HP=H`: the HP from which the first tower's top-ups may end. While fewer than two own towers stand and the
  wave condition holds, the touched own tower is topped up only while its HP is below H; otherwise up to `TOWER_HP` (700) as
  in v17. Under a threat (an enemy knight within `THREAT_RANGE`) nothing changes: the defence rule and the kiting come
  first. When the top-up is not given, the rules after the touch rule act as in v17 (the ladder's walk to its next site).
  With two towers everything is v17: the second tower is pumped to 700.
- `WAVE_LEAD=L`: the wave condition.
  - 0, the static reference (v16's retired rule): a knight wave is coming, that is an enemy knight barracks trains or an
    enemy knight is on the board.
  - L > 0, the candidate: the ladder's next target X is a free site that would get a tower, and the wave's ETA to X is
    below the turns the second tower needs plus L. The ETA is the fewest turns until an enemy knight can be within
    `THREAT_RANGE` of X in a straight line: over the enemy knights on the board, (distance to X − 250) / 100; over the
    enemy knight barracks in training, the turns left of the training plus (distance to X − 250) / 100; unlimited when
    there is neither. The tower needs the straight walk to X (`floor((d − (r + 35)) / 60) + 1` turns) and one turn for the
    build. With no wave in sight, or a late one, the first tower gets its full pump.
  - With H = 400 she keeps three top-ups before she may leave (the tower reads 484), with 300 two (388), with 500 four
    (580). Towers lose 4 HP a turn, so a tower left at 484 stays above 400 for 21 turns: the rule needs no memory.
- `MINE_WAIT=T`: once `MINES_FIRST` mines stand, the ladder's income phase (a further mine while the income is below
  `INCOME_TARGET`) waits while the turn is below T or fewer than two own towers stand: the ladder and the touch rule see the
  income target as met. On the maps whose first two mines give income 2 the order becomes mine, mine, barracks, tower,
  tower, then the third mine. Its own arm, not part of the candidate; the reference without code is `INCOME_TARGET=2`.

## Hypothesis

Against the real Gold field (the proxy) and the local panel, ending the first tower's top-ups when the visible wave would
beat the second tower puts the second tower up before the first contact in more games, lowers the HP lost to the first
wave, and costs less tower HP than the static cap because about a third of the games (a late wave or none) keep v17's pump.

Predictions on v17's base, written before any run on it (inferred from the v16 readings at about 0.8, the overlap with the
kiting rollout): the proxy on the development scripts −0.8..−1.2 HP on turns 0-49 and −0.8..−1.3 on 0-99, turns 50-99 within
± 0.2; S against v17 0.53-0.56 on the development seeds; `rival1` 0..+2 pp; `field` within ± 0.5 pp; the arena about +0.45
points (+0.25..+0.8), which three placements cannot show.

## Arms (`current?…`, control v17)

| arm | parameters | what it is |
| --- | --- | --- |
| R500 | `WAVE_TOWER_HP=500` | the static cap, reference |
| R400 | `WAVE_TOWER_HP=400` | the static cap, reference |
| E1 | `WAVE_LEAD=2,WAVE_TOWER_HP=400` | the intended main arm |
| E2 | `WAVE_LEAD=2,WAVE_TOWER_HP=300` | a deeper cut under a rush (the risky arm) |
| E3 | `WAVE_LEAD=1,WAVE_TOWER_HP=400` | a shorter lead |
| E4 | `WAVE_LEAD=3,WAVE_TOWER_HP=400` | a longer lead |
| M | `MINE_WAIT=30` | the third mine after the second tower, alone |
| X+M | the wave arm chosen below with `MINE_WAIT=30` | only if M passes its own bar |

## Runs

- **Development sweep**: seeds 1 + 397 k, k < 500, both seats, in process at 8 threads and 50 ms, nothing else running;
  every arm against v17 (direct; v17's mirror for the maps changed), `rival1` and `field`, with v17's own series as the
  controls; `tools/bench_pair.py` direct and common (`sweep.sh`).
- **The proxy on the development scripts**: `cgCounter` with v17 and every arm on the 1,368 Gold scripts of v11-v16, paired
  with v17 by script (`proxy.sh`; the study's `scan.py` and `breakdown.py`). v17's own 269 Gold games are not read before
  the screen: they are G6's.
- **For the two best wave arms** (and X+M if it runs): `rival` (R0) on the 500 maps, `boss` on the 500 maps (3 threads,
  200 ms), `rival1` on 2,000 development maps (seed bases 1, 2, 3 and 4 with stride 397, all below 200,000), and the
  mechanism by the study probe in local mode (`ArenaProbe local`, 200 maps 1 + 397 k, both seats) against `rival1` and
  against v17, beside v17's own profile.

## The bar for the arm that goes to the screen (written before the runs)

1. **Identity and G0**: with all three flags 0 `current` plays as v17 (the tests and 100 maps); no error, timeout or extra
   line of the candidate in any series; slow turns at 8 threads are judged by a quiet repeat at 2 threads.
2. **The proxy** (1,368 development scripts, paired with v17): the HP to knights on turns 0-49 at least 0.7 below v17's
   with the 95 % upper bound below −0.4; on turns 0-99 at least 0.6 below; on turns 50-99 not above +0.2; the share of
   contact turns on turns 0-99 inside an own tower's range not more than 1 point lower; the opponent's script diverged
   before turn 50 in fewer than 20 % of the scripts.
3. **The mirror**: S against v17 on the 500 development maps with its lower 95 % bound above 0.50.
4. **`rival1`**: on the 2,000 development maps a delta of +0.5 pp or more with its lower 95 % bound at −1.5 pp or above
   (a deciding reading: the non-mirror cells of the family average about −0.5 pp so far).
5. **Guards**: the deltas against `field`, `boss` and `rival` (R0) each at −1 pp or above, paired by map.
6. **The mechanism** (the probe against `rival1`): the share of games whose first contact comes with one own tower or
   none falls by 6 points or more from v17's; on the proxy the towers at the first contact rise by 0.08 or more from 1.67.
7. **Tripwires**, each failing an arm whatever its S (the probe against `rival1`, and against v17 where it applies):
   - the summed own tower HP at turn 50 more than 5 % below v17's;
   - the HP to knights on turns 50-99 more than 0.3 above v17's;
   - our queen's deaths more than 1 point of the games above v17's against `rival1` or against R0;
   - the gold mined by turn 100 more than 3 % below v17's, or the knight trainings by turn 100 more than 0.2 a game below
     (the wave rule changes no mine and no TRAIN line; `MINE_WAIT` is allowed the mine it postpones: for M and X+M the
     limit applies at turn 150);
   - the artifact above 100,000 characters.

**M's own bar** (for X+M to run): S against v17 with the lower bound above 0.50, `rival1` delta at 0 or above on the 500
maps, `field` at −1 pp or above, and the proxy's saving on the scripts undiverged before turn 50 at 0.4 HP or more.

**Selection** (one arm goes to the screen):
- among the wave arms passing every bar, an ETA arm (L > 0) is taken over a static arm when its proxy reading on turns 0-49
  is not more than 0.2 HP worse than the best static arm's and its `rival1` delta not more than 1 pp lower: it leaves the
  games with a late wave untouched;
- among the ETA arms the largest proxy saving on turns 0-99; within 0.3 HP the higher H, then L = 2;
- if no ETA arm passes and a static arm does, the static arm goes;
- X+M goes instead of X when M passes its own bar, X+M passes bars 1-7, its proxy reading on turns 0-49 is below X's and
  neither its S against v17 nor its `rival1` delta is more than 1 pp below X's;
- if only M passes, M goes alone; if nothing passes, the line is closed with this record and the flags are retired.

**The screen**: PV3 screen block 11 (seeds 1011000000 + 397 i, i < 2000; reserved in `docs/data/seed-ledger.json` before
the run): G0; G1 against v17 on the 2,000 maps (lower bound above 0.50); G2 `boss` on the first 500 (−2 pp); G3 skipped (no
`old`); G4 `field` and G5 `rival1` on the 2,000 (−2 pp each); G6 by `cgCounter` and `tools/proxy_pair.py gate` on v17's 269
Gold games (the HP to knights on turns 0-49 at most 0.5 above v17's, the cover at most 2 points lower, read only below
20 % divergence). One arm on the block, so the screen is the evaluation. The freeze and the upload are the user's decisions.

## Priors on record before the runs

- The study's scan and pilot: `docs/data/study-2026-11-15-next-candidate/scan/` (`proxy-scan.txt`, `breakdown-v16.txt`,
  `sweep-v16.txt`, `sweep-v17.txt`). Seen before this bar was written: every number in that study, including
  `current?INCOME_TARGET=2` against v17 (S 0.5325, `rival1` +0.75 pp; the proxy −0.89 ± 0.19, −0.63 on undiverged scripts).
  Not seen: any arm of this experiment on v17's base.
- Revision: 206ae15 with the study's records uncommitted; Java 17.0.12, Windows 11.

## Results (2026-11-15)

**Code** (flags off by default): `cr.bot.current.Params` (`WAVE_TOWER_HP`, `WAVE_LEAD`, `MINE_WAIT`), `MainBot`
(`waveLeave`, `knightWaveComing`, `waveEta`, the touch rule's tower line, the ladder's income). The ETA is taken to the
next tower site X (where she stands when the tower must be up), not to her present spot. Tests:
`StrategyParamsTest.waveTowerHpEndsTheFirstTowersTopUpsWhileAWaveComes`,
`waveLeadLeavesTheFirstTowerOnlyWhenTheWaveWouldBeatTheSecond` (both sides of the board),
`mineWaitPutsTheThirdMineAfterTheSecondTower`. `BotFactoryTest`'s chain v16 → v17 now takes its keys from v17's own
snapshot (it took the live class's, which broke with the first parameter added after a freeze with its own `Params`), and
`tools/freeze.py` writes the chain that way (`tools/tests/test_freeze.py`, 9 tests). **Identity**: with the flags 0
`current` repeats v17 on 100 development maps (0 maps changed; `MainBotTest.withDefaultsCurrentPlaysAsV17`).

**The development sweep** (`sweep.sh`; seeds 1 + 397 k, k < 500, both seats, 1,000 games a cell, in process at 8 threads
and 50 ms, 22:24-22:31 with nothing else running; v17's controls: the mirror 0.500, `rival1` 0.674, `field` 0.989;
`dev-1/sweep.txt`, `runs.txt` in `replays/bench/exp-2026-11-15-wave-lead/`):

| arm (`current?…` over v17) | S against v17 (95 % CI) | maps changed | Δ `rival1` (pp) | Δ `field` (pp) | slow turns at 8 threads (cand.; direct / rival1 / field) |
| --- | --- | --- | --- | --- | --- |
| R500 `WAVE_TOWER_HP=500` | 0.5395 (0.5120..0.5670) | 462 (92 %) | +2.35 (−0.97..+5.67) | +0.40 | 0 / 17 / 0 |
| R400 `WAVE_TOWER_HP=400` | 0.5555 (0.5253..0.5857) | 470 (94 %) | +2.15 (−1.17..+5.47) | +0.60 | 3 / 12 / 6 |
| **E1 `WAVE_LEAD=2,WAVE_TOWER_HP=400`** | **0.5855 (0.5599..0.6111)** | 380 (76 %) | +1.90 (−0.92..+4.72) | +0.60 | 1 / 8 / 2 |
| E2 `WAVE_LEAD=2,WAVE_TOWER_HP=300` | 0.5735 (0.5477..0.5993) | 384 (77 %) | +1.75 (−1.11..+4.61) | +0.20 | 6 / 13 / 7 |
| E3 `WAVE_LEAD=1,WAVE_TOWER_HP=400` | 0.5820 (0.5573..0.6067) | 319 (64 %) | +1.35 (−0.99..+3.69) | +0.60 | 5 / 16 / 2 |
| E4 `WAVE_LEAD=3,WAVE_TOWER_HP=400` | 0.5640 (0.5353..0.5927) | 425 (85 %) | +2.70 (−0.23..+5.63) | +0.60 | 2 / 21 / 3 |
| M `MINE_WAIT=30` | 0.5200 (0.5084..0.5316) | 51 (10 %) | +0.70 (−0.66..+2.06) | +0.40 | 0 / 10 / 0 |

No error, timeout or extra line of a candidate in any series; the slow turns at 8 threads are the hybrid processor's (the
controls show them too) and are judged by the quiet repeat of the arm taken further.

**The proxy on the development scripts** (`proxy.sh` → `proxy-dev.csv`, sha256 `fa855cf3…fe99`, `proxy-dev.txt`,
`proxy-dev-breakdown.txt`; 1,368 Gold scripts of v11-v16, the arm less v17 paired by script, ± 1.96 SE; v17's level 6.38 HP
on turns 0-49 and 7.97 on 0-99, the cover 99.9 %):

| arm | turns 0-49 | turns 0-99 | turns 50-99 | cover (points) | diverged by t50 | scripts changed |
| --- | --- | --- | --- | --- | --- | --- |
| R500 | −1.17 ± 0.20 | −1.14 ± 0.26 | +0.03 ± 0.15 | −0.01 | 15.9 % | 74 % |
| R400 | −1.48 ± 0.24 | −1.41 ± 0.28 | +0.06 ± 0.14 | −0.05 | 16.9 % | 78 % |
| **E1** | **−1.46 ± 0.20** | **−1.36 ± 0.24** | +0.11 ± 0.13 | −0.05 | 12.4 % | 54 % |
| E2 | −1.53 ± 0.22 | −1.38 ± 0.25 | +0.15 ± 0.13 | −0.07 | 12.4 % | 56 % |
| E3 | −1.32 ± 0.19 | −1.29 ± 0.21 | +0.03 ± 0.11 | −0.05 | 11.4 % | 44 % |
| E4 | −1.44 ± 0.21 | −1.37 ± 0.26 | +0.07 ± 0.14 | −0.06 | 13.8 % | 62 % |
| M | −0.88 ± 0.19 | −0.88 ± 0.22 | 0.00 ± 0.10 | +0.07 | 11.5 % | 12 % |

- **The saving on v17's base is as large as on v16's** (the 0.8 overlap with the kiting rollout that the prediction
  assumed is not there): the static cap reads −1.17 and −1.48 (v16: −1.20 and −1.46).
- **E1 by class** (`proxy-dev-breakdown.txt`): where v17 meets the wave with one tower or none (536 scripts, 10.0 HP)
  −3.36 ± 0.43, with two or more (832) −0.24 ± 0.13; by v17's first contact: before turn 22 −2.59, turns 22-27 −1.99, after
  turn 27 −0.18 ± 0.14; negative in every era of scripts (−1.10..−1.71); on the scripts undiverged before turn 50 −1.32 ±
  0.21. The towers at the first contact rise from 1.67 to 1.86. The arm loses more than v17 in 9 % of the scripts (the
  static cap 400 in 17 %) and less in 33 % (40 %).
- **M**: −0.88 ± 0.19, in 12 % of the scripts (−0.62 ± 0.18 on the undiverged ones), all of it where v17 meets the wave
  with one tower (−2.20 ± 0.46).

**The bars after the sweep.** Every wave arm passes bar 2 (the proxy) and bar 3 (the mirror). M passes its own bar (the
mirror's lower bound 0.5084, `rival1` +0.70 pp, `field` +0.40 pp, 0.62 HP on undiverged scripts), so X+M runs. By the
selection rule the ETA arms stand before the static ones (each within 0.2 HP of R400's −1.48 on turns 0-49 and within 1 pp
of its `rival1` delta); among them the savings on turns 0-99 lie within 0.3 HP (−1.29..−1.38), so the higher H and then
L = 2 decide: **X = E1**, `WAVE_LEAD=2,WAVE_TOWER_HP=400`; the second arm taken further is E4.

**The second batch** (22:34-22:54, one series at a time): X+M's sweep and proxy; for E1, E4 and X+M the guards against
`rival` (R0) and `boss`, `rival1` on the seed bases 2, 3 and 4, and the probe (`mech.sh`, `pool.py`; `sweep.txt` and
`pool.txt` beside this file, `mech-rival1.txt`, `mech-v17.txt`).

| X+M `WAVE_LEAD=2,WAVE_TOWER_HP=400,MINE_WAIT=30` | value |
| --- | --- |
| S against v17 (500 maps) | **0.5930 (0.5662..0.6198)**, 403 maps changed (81 %) |
| Δ `rival1`, Δ `field` (500 maps) | +2.70 pp (−0.37..+5.77), +0.90 pp (+0.20..+1.60) |
| the proxy, turns 0-49 / 0-99 / 50-99 | **−2.19 ± 0.27** / −2.09 ± 0.31 / +0.10 ± 0.15 (`proxy-dev-xm.csv`, sha256 `7b051757…af5b`) |
| cover, divergence by turn 50, scripts changed | +0.01 points, 16.3 % (by era of scripts 14.6-21.7 %; v17 itself 4.0-14.3 %), 60 % |
| by v17's class | one tower or none −5.19 ± 0.55, two or more −0.26 ± 0.15; contact before turn 22 −5.42, turns 22-27 −2.59, after 27 −0.25 ± 0.19; every era −1.87..−2.55; undiverged scripts −1.85 ± 0.27; towers at the first contact 1.67 → 1.93 |

The two rules add up on the proxy (−1.46 and −0.88 alone, −2.19 together).

| the arms taken further | E1 | E4 | X+M |
| --- | --- | --- | --- |
| Δ `rival1`, 2,000 development maps (pp, 95 % CI) | +2.08 (+0.74..+3.41) | +2.67 (+1.22..+4.13) | **+2.89 (+1.45..+4.33)** |
| by seed base 1 / 2 / 3 / 4 | +1.90 / +3.00 / +2.20 / +1.20 | +2.70 / +3.05 / +3.15 / +1.80 | +2.70 / +4.30 / +2.20 / +2.35 |
| Δ `rival` (R0), 500 maps | −0.40 (−2.18..+1.38) | −0.45 (−2.30..+1.40) | −0.90 (−2.88..+1.08) |
| Δ `boss`, 500 maps | 0.00 | 0.00 | 0.00 |
| our queen's deaths against `rival1` (v17 10.35 % of 4,000 games), points | +0.03 | +0.35 | +0.18 |
| against R0 (v17 1.4 % of 1,000 games), points | +0.3 | +0.7 | +0.9 (−0.3..+2.1) |

**The mechanism** (the probe, 400 games a cell; against `rival1`, the mirror in brackets; a difference is paired by game):

| measure | v17 | E1 | E4 | X+M |
| --- | --- | --- | --- | --- |
| first contact with one own tower or none, share of games | 34.7 % (45.3 %) | 13.3 % (17.7 %) | 11.3 % (17.5 %) | **5.0 % (9.0 %)** |
| the second tower, turn | 23.9 (23.7) | 22.7 (22.1) | 22.3 (21.6) | 22.3 (21.6) |
| its lead over the first contact, turns | 1.66 (1.28) | 2.86 (2.83) | 3.25 (3.21) | 3.40 (3.69) |
| the second tower stands before the contact, share | 65 % (55 %) | 87 % (82 %) | 89 % (83 %) | 95 % (91 %) |
| top-ups of the first tower before the second | 5.70 (5.69) | 4.36 (3.89) | 3.99 (3.46) | 4.65 (4.11) |
| games with fewer than six of them | 10.5 % (11.3 %) | 69 % (82 %) | 78 % (92 %) | 62 % (78 %) |
| HP to knights, turns 0-49 | 6.68 (3.69) | −1.35 ± 0.42 (−1.47 ± 0.38) | −1.47 ± 0.45 (−1.44 ± 0.38) | **−2.40 ± 0.57 (−2.21 ± 0.45)** |
| turns 50-99 | 1.17 (0.57) | −0.12 (−0.16) | −0.13 (−0.04) | −0.06 (−0.02) |
| turns 100-249 | 9.91 (3.12) | +0.81 ± 1.44 (+0.37 ± 0.72) | −0.54 ± 1.34 (+0.17 ± 0.72) | +1.33 ± 1.50 (+0.78 ± 0.83) |
| summed own tower HP at turn 50 | 1,490 (1,671) | +0.2 % (−3.2 %) | −0.5 % (−4.1 %) | −0.2 % (−3.4 %) |
| at turn 100 | 2,113 (2,521) | −0.8 % (−3.3 %) | −0.3 % (−3.7 %) | −1.9 % (−3.4 %) |
| gold mined by turn 100 | 372.7 (404.5) | 0.0 % (−0.3 %) | −0.1 % (−0.5 %) | −2.8 % (−3.1 %) |
| by turn 150 | 511.5 (576.5) | +0.4 % (0.0 %) | +0.4 % (+0.3 %) | −1.2 % (−2.2 %) |
| knight trainings by turn 100 | 5.34 (5.50) | −0.04 (+0.03) | −0.04 (+0.03) | −0.15 (−0.10) |
| by turn 150 | 6.56 (6.95) | +0.06 (+0.04) | +0.07 (+0.07) | −0.02 (−0.12) |

- **The rule does what it was built for.** The share of first contacts with one tower falls by 21-30 points against
  `rival1` and by 28-36 in the mirror; the second tower stands 1.2-2.1 turns sooner and before the contact in 87-95 % of
  the games instead of 65 %; the first tower gives up 1.1-2.2 top-ups in 62-92 % of the games. The first tower is never lost
  before turn 50 and as rarely as v17's before turn 100 (0.3-0.5 % of the games).
- **By v17's class** (the same map and seat): where v17 met the wave with one tower, E1 saves 2.96 ± 1.00 HP by turn 50
  against `rival1` (139 games) and 2.95 ± 0.75 in the mirror (181), X+M 6.04 ± 1.32 and 4.57 ± 0.86; where v17 had two, 0.25-0.50.
  In the mirror the score of that class rises by +0.155 ± 0.083 (E1) and +0.171 ± 0.090 (X+M); against `rival1` 400 games
  do not resolve a class score (± 0.07), the 2,000 maps above do.
- **What it costs.** In the mirror the summed tower HP is 3.2-4.1 % lower at turns 50 and 100 (inside the 5 % tripwire);
  against `rival1` it is level. The HP to knights on turns 100-249 is up by 0.4-1.3 in E1 and X+M against both opponents,
  inside its intervals (E4: −0.5 and +0.2), and the deaths are level: the thinner first tower may give back a part of the
  first wave's saving late, and no local instrument resolves it. `MINE_WAIT` postpones 2.8-3.1 % of the gold by turn 100
  and 1.2-2.2 % by turn 150, and 0.10-0.15 trainings by turn 100.

**The bars** (as written before the runs):

| bar | E1 | E4 | X+M |
| --- | --- | --- | --- |
| 1 identity; G0 | 0 of 100 maps changed with the flags 0; no error, timeout or extra line | the same | the same; quiet repeats below |
| 2 the proxy: 0-49 ≤ −0.7 with the upper bound below −0.4; 0-99 ≤ −0.6; 50-99 ≤ +0.2; cover ≥ −1 point; divergence < 20 % | −1.46 (upper −1.26); −1.36; +0.11; −0.05; 12.4 %: **pass** | −1.44 (−1.23); −1.37; +0.07; −0.06; 13.8 %: **pass** | −2.19 (−1.92); −2.09; +0.10; +0.01; 16.3 %: **pass** |
| 3 the mirror: lower bound above 0.50 | 0.5855 (0.5599): **pass** | 0.5640 (0.5353): **pass** | 0.5930 (0.5662): **pass** |
| 4 `rival1`, 2,000 maps: ≥ +0.5 pp, lower bound ≥ −1.5 pp | +2.08 (+0.74): **pass** | +2.67 (+1.22): **pass** | +2.89 (+1.45): **pass** |
| 5 guards: `field`, `boss`, R0 each ≥ −1 pp | +0.60, 0.00, −0.40: **pass** | +0.60, 0.00, −0.45: **pass** | +0.90, 0.00, −0.90: **pass** |
| 6 the mechanism: one-tower first contacts −6 points or more against `rival1`; the proxy's towers at the contact +0.08 | −21.5 points; +0.19: **pass** | −23.5; +0.19: **pass** | −29.7; +0.26: **pass** |
| 7 tripwires: tower HP at turn 50 (−5 %), HP on turns 50-99 (+0.3), deaths (+1 point), gold (−3 %) and trainings (−0.2) by turn 100 (M: 150), the artifact | −3.2 % at worst; −0.12 / −0.16; +0.03 and +0.3; 0.0 % / −0.3 %, −0.04: **pass** | −4.1 %; −0.13 / −0.04; +0.35 and +0.7; −0.1 % / −0.5 %, −0.04: **pass** | −3.4 %; −0.06 / −0.02; +0.18 and +0.9; −1.2 % / −2.2 % and −0.02 / −0.12 at turn 150; 89,719 characters: **pass** |

**G0 by the quiet repeat** (`quiet.sh`; `dev-1/quiet.txt`): X+M's direct, `rival1` and R0 series (7, 7 and 17 slow turns of the
candidate at 8 threads, v17's own 7 in the direct series) repeated at 2 threads: no slow turn, timeout or error; the
`rival1` and R0 repeats hold the same 1,000 games, the direct repeat differs in one game of 1,000 (seed 158801 on seat 1,
where a slow turn at 8 threads met the rollout's 15 ms fallback of one of the two bots) and scores 0.5940 for 0.5930.

**Selection.** X = E1 (above). M passes its own bar; X+M passes bars 1-7; its proxy reading on turns 0-49 is below X's
(−2.19 against −1.46) and neither its S against v17 (0.5930 against 0.5855) nor its `rival1` delta (+2.89 against +2.08
on the 2,000 maps) is below X's. **X+M, `WAVE_LEAD=2,WAVE_TOWER_HP=400,MINE_WAIT=30`, goes to the P2 screen** on
screen-pv3 block 11 (reserved in `docs/data/seed-ledger.json` before the run). Of the three it has the weakest guard
readings, both inside their limits: R0 −0.90 pp (−2.88..+1.08) and the deaths against R0 +0.9 points (−0.3..+2.1).

## P2 strategy screen (`screen.sh`; `screen-11/screen.txt` and `quiet.txt` in `replays/bench/exp-2026-11-15-wave-lead/`; `g1.json`-`g6.json`)

PV3 screen block 11 (seeds 1011000000 + 397 i, i < 2000; reserved in `docs/data/seed-ledger.json` before the run),
`current?WAVE_LEAD=2,WAVE_TOWER_HP=400,MINE_WAIT=30` against v17, the local champion and the selected version; 22:59-23:08,
one series at a time, then the quiet repeats 23:08-23:13.

| gate | series | result |
| --- | --- | --- |
| G1 direct | 2,000 maps against v17; the v17 mirror for the maps changed | **S 0.5627 (95 % CI 0.5487..0.5768)**, 1,581 of 2,000 maps changed (79 %); by seat 988/274/738 and 992/268/740; **pass** |
| G2 boss | 500 maps, 3 threads at 200 ms, paired with v17's series | 0.9990 against 0.9990, Δ 0.0000; **pass** |
| G3 old | skipped (no `old`) | recorded |
| G4 field | 2,000 maps, paired with v17's series | 0.9935 against 0.9931, Δ +0.0004 (−0.0025..+0.0033); **pass** |
| G5 rival1 | 2,000 maps, paired with v17's series | 0.7144 against 0.6867, **Δ +0.0276 (+0.0139..+0.0413)**; **pass** |
| G6 replay proxy | `cgCounter` with v17 and the arm on the 1,654 Gold games of v11-v17 (`screen-11/proxy.csv`, sha256 `193dc056…42b2`, 3,274 rows), `tools/proxy_pair.py gate`, measured on v17's 269 scripts | the HP to knights on turns 0-49 **−2.34 (−2.97..−1.71)** against the limit +0.5 (v17's level 7.12); turns 0-99 −2.28 (−2.93..−1.63), 50-99 +0.06 (−0.19..+0.32); the covered share of contact turns 99.93 % against 99.92 %; the opponent diverges by turn 50 in 13.4 % of the scripts (read below 20 %), by turn 75 in 18.2 %; the context, the 1,368 older scripts, −2.19 (−2.45..−1.92), each era −1.87..−2.55; **pass** |
| G0 | every candidate series | no error, timeout or extra line in 13,000 games; the slow turns at 8 threads (direct 2, field 10, rival1 23; v17's own 2 in the direct series; the first run's lines are in `screen.txt`) repeated at 2 threads (`quiet.sh`, `*-quiet.json`): the same 12,000 games (0 differ), no slow turn; `g1.json`, `g4.json` and `g5.json` are `tools/bench_pair.py`'s summaries of the repeats, with the same S and deltas; **pass** |

Our queen's deaths on the block: against `rival1` 10.80 % against v17's 10.65 % (+0.15 points, −0.81..+1.11), in the direct
match 1.27 % against the mirror's 1.15 %, against `field` 0.15 % against 0.20 %. The gain is in the races, not in the deaths.

**The candidate passes the P2 strategy screen and is the local champion by P2.** One arm went to the block, so the screen
is the evaluation (P2 as amended on 2026-11-14). S 0.5627 is below the 0.60 upload recommendation, as v12-v17 were. G6's
expected points, recorded as context (PV7): +1.53 at 0.67 points per HP saved on turns 0-99, an inference on the Gold steps
that traded nothing for their saving; at the game-wide price of an HP before turn 50 (−0.27..−0.33 points) the 2.34 HP are
+0.6..+0.8. The study's skeptics put the proxy's slope as an upper bound for a lever that buys tempo with tower HP; locally
that price is small (the tower HP 3-4 % lower in the mirror, level against `rival1`, the late HP inside its intervals).

## What it means and what is open

- **On turns 0-49 the largest proxy reading since v12** (G6 as it read each Gold step, `docs/data/pv7-2026-11-15/`: v12
  −4.83, v13 −0.22, v17 −1.35; this candidate −2.34); on turns 0-99 the size of v13's and v17's (−2.49 and −2.15; here
  −2.28). It comes from a class the earlier steps left alone: the first wave met with one tower (39 % of v17's Gold games).
- **The dev-to-fresh shrink is the mirror's usual** (0.5930 → 0.5627, v17's was 0.5765 → 0.5551); `rival1` holds (+2.89 →
  +2.76 pp) and the proxy holds on v17's own games (−2.19 on the development scripts, −2.34 there).
- **Not shown locally**: the price of the thinner first tower and of the postponed mine against the strong field after
  turn ~75 (giants in 24 % of v17's Gold games; `rival1` has half that field's pressure, R0 read −0.9 pp inside its
  interval). The forward check after an upload reads turns 0-49 on the candidate's own games; the class share (first
  contacts with one own tower: v17 38.9 % of its Gold games) and the HP by phase are the arena-side measures of the rest.
- **The proxy's slope for this lever** gets its first calibration point with the upload: expected between +0.6 and +1.5
  points by the two routes, below M 2.46 either way.
- The defaults, the freeze (v18) and the upload are the user's decisions.

## Checks and files

- **The artifact as a process** (informational; the freeze repeats it): `./gradlew procCheck
  -Pparams=WAVE_LEAD=2,WAVE_TOWER_HP=400,MINE_WAIT=30` against v01 (`-PseedBase=5000`) and against `boss` (`-PseedBase=6000`),
  30 maps each: 60/60 and 60/60 wins, `sameAsCurrent` 120/120, no timeout, no SLOW line, later turns at most 11.1 and
  11.3 ms (artifact `0e8f9465…78fc`, 89,719 characters of 100,000, build `172946dd`, config `3d91179b`; not kept:
  `build/submit` is rebuilt by the next `submit`).
- **Tests**: `./gradlew test` in the worktree, 170 tests, 0 failures, 4 skipped (they need the arena replays of the main
  checkout), 34 s; `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`, 91 OK.
- **Raw files** (gitignored; copied to the main checkout's `replays/bench/exp-2026-11-15-wave-lead/`, 273 MB): `dev-1` ..
  `dev-4` (the sweep's reports, `sweep.txt`, `runs.txt`, `quiet.txt`), `proxy-dev.csv`, `proxy-dev-xm.csv`, `probe/` (the
  eight local probes), `screen-11/` (the screen's reports, their quiet repeats, `proxy.csv`, `screen.txt`, `quiet.txt`).
  Everything is reproducible from the revision (206ae15 with this experiment's uncommitted changes; the reports record
  the status and the sha256 of the changes), the seeds and the replays.
- The flags stayed in `current` off by default through the experiment (`current` played as v17).

## After the screen

The user's "Да, v18" (2026-11-15): the arm is the `current` default and frozen as v18 by `tools/freeze.py` (the freeze's
entry in `docs/DEVLOG.md`; `docs/STATUS.md`, the local champion). The tests that assumed v17's ladder and pump pin
`MINE_WAIT=0` and `WAVE_TOWER_HP=0` (the DEVLOG entry before the freeze). The upload is the user's decision.

## On the arena (2026-11-16): v18's three Gold uploads, the forward check and what the rule did

The user pasted v18's artifact `fed75a5a` three times in the night of 2026-11-16 ("Я прогнал 3 загрузки"); the uploads,
the P1 verdict and the per-upload facts are in `docs/arena-uploads.md` (the sixteenth candidate) and `docs/BOTS.md`.
Placements 23.45, 24.05 and 23.50, mean 23.67 against v17's 23.06: P1 "not clearly worse" (+0.61 against −M −2.46;
performance 23.77 ± 0.43 against 23.33 ± 0.44, +0.44 ± 0.61), **v18 selected**; every one of the 286 games is the
artifact's code.

**Data** (`arena.sh`, 08:52-08:53, nothing else running; `replays/study/gold-v18-2026-11-16/` in the worktree, copied to
the main checkout):

| file | sha256 |
| --- | --- |
| `forward.csv` (568 rows: v17 and v18 on v18's 284 scripts, the two referee removals skipped) | `461dc417697c0b7550a45922736708bc2f8d3798cf91db85f1cf0afc741e5279` |
| `probe-v18/turns.csv`, `events.csv`, `waves.csv` (the v13 study's `ArenaProbe`, unchanged, on the 286 games) | `3d04edc2…92ca`, `0cb76b8f…011d`, `e3fef1e3…4a6c` |
| `as-v17-upload-0{1,2,3}.txt` (`cgAttribute -Pbot=v17`: v17's answers on v18's recorded positions) | `8156d6e6…b728`, `7f87c198…108a`, `667ab998…70ad` |
| `attribute-upload-02-all.txt` (upload 2's 106 games against the kept copy: SAME 106/106, 24,713 turns) | not hashed |

v17's side is the v17 study's probe of its 270 placement games (`docs/data/study-2026-11-14-v17-kiting/`, its sha256
table). `arena.py` → `arena.txt` (definitions in its docstring; differences v18 less v17 between two sets of games, a
bootstrap over games within each version, 2000 resamples, seed 1).

**The forward check (PV7)**: `tools/proxy_pair.py forward` → `forward.json`. On v18's own scripts the recorded v18 less
the proxy's v17 loses **−1.95 HP (−2.56..−1.35)** to knights on turns 0-49; G6 had read −2.34 (−2.97..−1.71). The
intervals overlap: **the check agrees**. Turns 0-99 −1.68 (−2.36..−1.00), turns 50-99 +0.28 (−0.06..+0.61), contact turns
+0.59 (+0.02..+1.15), the covered share 99.94 % in both; v17 in the seat sees the opponent diverge by turn 50 in 15.8 %
of the scripts.

**What the rule did** (`arena.txt`; all 286 games of v18, the first 90 of each upload give the same picture):

| measure | v17 (270) | v18 (286) | v18 − v17 (95 %) |
| --- | --- | --- | --- |
| games where v17 would command otherwise on v18's positions | | 163 (57 %), 527 turns, first at turns 5-23 (median 17) | |
| first contact with one own tower or none | 38.9 % | 9.8 % | −29.1 points (−36.1..−22.2) |
| the second tower, turn | 23.9 | 22.5 | −1.42 (−1.84..−0.98) |
| the second tower before the first contact | 60 % | 90 % | +30 points (+23..+37) |
| top-ups of the first tower before the second | 5.74 | 4.73 | −1.01 (−1.20..−0.82) |
| third mine before the first tower | 8.2 % | 0 % | −8.2 points |
| HP to knights, turns 0-49 | 7.09 | 4.54 | **−2.56 (−3.81..−1.35)** |
| by placement | 7.24, 7.04, 6.99 | 5.10, 4.38, 4.16 | each of v18's below each of v17's |
| HP to knights, turns 50-99 | 1.78 | 2.11 | +0.32 (−0.28..+0.91) |
| turns 50-249 | 12.37 | 13.22 | +0.85 (−2.51..+4.33) |
| the game | 19.46 | 17.76 | −1.71 (−5.38..+2.15) |
| summed own tower HP at turn 50 / 100 | 1,693 / 2,436 | 1,640 / 2,338 | −53 (−123..+22) / −98 (−202..+10) |
| gold mined by turn 100 | 377.5 | 367.8 | −9.6 (−23.7..+4.2) |
| our queen's deaths | 13.3 % | 9.1 % | −4.2 points (−9.7..+1.1) |
| lost races | 20.7 % | 30.4 % | +9.7 points (+2.4..+17.1) |
| won | 65.9 % | 60.5 % | −5.4 points (−13.7..+2.7) |
| the opponent's rating | 20.33 | 21.96 | +1.63 (+1.07..+2.14) |
| the enemy queen's HP to our knights, the game | 29.8 | 23.1 | −6.7 (−10.0..−3.3) |

- **The mechanism and the HP are as predicted.** The class the rule was built for shrank from 39 % of the games to 10 %
  (against `rival1` 35 % → 5 %), and what is left of it is the rush (contact at turn 21.9). The raw HP step, −2.56, holds
  G6's −2.34 and the forward check's −1.95 in its interval and lies below zero, which v17's step did not reach on its own
  uploads.
- **The results are of another field.** v18's opponents are 1.63 rating points stronger (171 of its 286 games against
  players rated 22 or more, v17's 90 of 270), because its own score puts it among the top ten and the three placements
  ran in two hours of one night against the same few players (Miek93 18 games, NitMpez 17, 40R15T3 16, Aiwa 15). The
  rating model takes that out: at v17's rating v18's field gives 165.0 expected wins, v18 won 173; the performance step is
  +0.44 ± 0.61. Against that field our knights take 6.7 HP less off the enemy queen with the same trainings (5.04 against
  5.17 by turn 100); on the same scripts the proxy had read no change of our offence (+0.19 ± 0.31 on turns 0-99).
- **The price is visible and small**: the tower HP 3-4 % lower, the gold 2.6 % lower by turn 100, the HP after turn 50
  up 0.9 inside a wide interval. The deaths fell with it (13.3 → 9.1 %), as they did not locally.
- **The proxy's scale for this lever.** The expected +1.53 points (0.67 a HP saved on turns 0-99) met +0.44 ± 0.61 on
  performance and +0.61 on the placement means: about a third, and the size of the lower route (+0.6..+0.8) and of the
  study's skeptics (+0.3..+0.45). One point with an interval that reaches +1.7; the HP reading itself was right, the
  points per HP were not, for a lever that buys its tempo with tower HP and a postponed mine.
