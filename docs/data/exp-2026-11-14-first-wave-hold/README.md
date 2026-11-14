# Experiment 2026-11-14: the hold at the first tower against the first wave (Gold, over v16; judged with R1)

## Why

- The first-wave study on the traced Gold games of v15 and v16 (`docs/data/study-2026-11-14-first-wave/`, 540 games):
  our queen loses 8.1 HP to knights by turn 50 (the opponents' queens 14.9), and the games with 0-4 HP by then are won
  in 76 %, those with 25 or more in 22 %. At the first contact she is walking in 162 games (0.99 towers standing) and
  loses 13.7 HP by turn 50, kiting at her towers in 312 (2.03 towers) and loses 5.6; with one tower standing at the
  contact 13.0 HP and 50 % won (197 games), with two 5.7 HP and 68 % (306). The second tower built three or more turns
  before the contact goes with 5.6 HP and 69 % won, three or more turns after it with 14.9 HP and 48 %. The contact comes
  at turn 26 (median); the enemy's release 1014 from her, under 900 in 205 games (12.0 HP).
- The first-wave window (`WAVE_ANCHOR`, `WAVE_UNTIL=30`, v12) already pulls the ladder's tower target toward the back
  edge, and `LADDER_CLEAR` (v13) holds her at a tower when a knight is within 500, but only after the window and with
  two towers up: the first wave meets a queen on her way to a site. The arms that lost or stayed level before:
  `WAVE_TOWERS`/`TOPUP_FROM` (the first tower melts), `WAVE_TOWER_HP`, `DEFENCE_FWD`/`STAND_REACH`
  (`docs/data/exp-2026-11-05-first-wave/`, `exp-2026-11-07-meet-back/`, `exp-2026-11-09-meet-waves/`); `KITE_RANGE=400`
  roughly level at v07's time (`exp-2026-11-06-waves/`). `LADDER_CLEAR`'s window variant was never run.
- The retirement of 2026-11-14 (`docs/data/exp-2026-11-14-retire-flags/`) left 17,810 characters in the artifact.
- The user's "И потом 1й кандидат" (2026-11-14).

## Hypothesis and success bar (written before the comparisons)

**The flags** (`cr.bot.current.Params`, off by default, so `current` plays as v16):

- `WAVE_HOLD=R` with `WAVE_HOLD_TOWERS` (1): `LADDER_CLEAR`'s hold where its own conditions fail, that is while the
  first-wave window is open or while fewer than two own towers stand: with at least `WAVE_HOLD_TOWERS` own towers, an
  enemy knight within R of the queen and none within `THREAT_RANGE`, no walk to a new site; her nearest own tower outside
  the enemy towers' ranges (a top-up when she touches it), or `HOLD_OVERLAP`'s best-covered spot. The defence rule
  (the second tower under a threat), the kiting, the flight and the touch rule are unchanged.
- `WAVE_KITE=D`: while the window is open the kiting starts at D instead of `KITE_RANGE` (250).

**The arms** over v16 (`current?…`): `WAVE_HOLD=500`, `=400`, `=700` (the reach; 500 is `LADDER_CLEAR`'s),
`WAVE_HOLD=500,WAVE_HOLD_TOWERS=2` (`LADDER_CLEAR`'s hold inside the window, from the second tower only), `WAVE_KITE=350`,
`=400`, and `WAVE_HOLD=500,WAVE_KITE=350`.

**The development sweep** (`sweep.sh`): seeds 1 + 397 k, k < 500, both seats, in process at 8 threads and 50 ms; each
arm against v16 (direct), `rival1`, `rival` and `field`, with v16's own series against the same opponents as the controls
and the v16 mirror for the maps changed; `tools/bench_pair.py` direct and common (`sweep.txt`). **The mechanism** for the
arm taken further: the study probe in its local mode on 200 maps of the same seeds against `rival1` (the dead-turns
experiment's `profile.sh` and `measures.py` adapted): the HP lost to knights by turn 50, the first contacts met walking,
the towers at the first contact, the deaths by turn 50, the mines and the income at turns 50 and 100.

**The bar for the arm taken further** (the dead-turns experiment's bar):
1. S against v16 with its lower 95 % bound above 0.50 on the 500 maps;
2. Δ against `rival1`, `rival` and `field` of at least −1 pp each, paired by map;
3. no failure of the candidate (G0);
4. the mechanism as predicted: the HP lost to knights by turn 50 falls and the first contacts met walking fall, while the
   deaths by turn 50 and the economy at turns 50 and 100 (mines, income) do not fall behind v16's (the tripwire: the
   hold must not cost the second tower or the mines);
5. the artifact's size stays within the 100,000-character limit.

If several arms pass, the one with the largest S against v16 whose Δ against `rival1` is not the smallest; a tie goes to
the simpler arm (`WAVE_HOLD` alone, the reach 500). The arm then goes to the P2 screen on screen-pv3 block 10
(`docs/data/seed-ledger.json`): G1 against v16 on the 2000 maps, G2 against `boss` on the first 500, G4 against `field`
and G5 against `rival1` on the 2000 (`docs/local-screen.md`); the evaluation block is not needed while one arm goes to the
screen block. The freeze and the upload are the user's decisions.

## Results (2026-11-14)

**The development sweep** (`sweep.sh`; seeds 1 + 397 k, k < 500, both seats, 1,000 games a cell, in process at 8 threads
and 50 ms; v16's controls: the mirror 0.500, `rival1` 0.598, `rival` 0.903, `field` 0.985; `sweep.txt`, `runs.txt`):

| arm (`current?…` over v16) | S against v16 (95 % CI) | maps changed | Δ `rival1` (pp) | Δ `rival` | Δ `field` | failures | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `WAVE_HOLD=500` | 0.3395 (0.3139..0.3651) | 365 (73 %) | −8.40 (−11.27..−5.53) | −5.50 (−7.97..−3.03) | −0.60 (−1.28..+0.08) | none | fail |
| `WAVE_HOLD=400` | 0.4020 (0.3777..0.4263) | 280 (56 %) | −4.75 (−7.16..−2.34) | −2.15 (−4.25..−0.05) | −0.30 (−0.89..+0.29) | none | fail |
| `WAVE_HOLD=700` | 0.2765 (0.2501..0.3029) | 434 (87 %) | −17.05 (−20.59..−13.51) | −9.85 (−12.69..−7.01) | −0.70 (−1.40..0.00) | 3 slow turns against `rival` | fail |
| `WAVE_HOLD=500,WAVE_HOLD_TOWERS=2` | 0.4975 (0.4880..0.5070) | 59 (12 %) | −0.05 (−0.86..+0.76) | 0.00 (−0.83..+0.83) | 0.00 | none | fail (level) |
| `WAVE_KITE=350` | 0.4080 (0.3789..0.4371) | 438 (88 %) | −5.90 (−9.21..−2.59) | −2.70 (−5.12..−0.28) | +0.65 (−0.09..+1.39) | none | fail |
| `WAVE_KITE=400` | 0.3640 (0.3339..0.3941) | 471 (94 %) | −7.95 (−11.35..−4.55) | −2.85 (−5.41..−0.29) | +0.45 (−0.22..+1.12) | 7 slow turns against `field` | fail |
| `WAVE_HOLD=500,WAVE_KITE=350` | 0.3685 (0.3382..0.3988) | 470 (94 %) | −9.15 (−12.66..−5.64) | −4.85 (−7.48..−2.22) | +0.75 (+0.01..+1.49) | none | fail |

No arm passes bar 1; every `WAVE_HOLD` arm from the first tower and every `WAVE_KITE` arm fails bar 2 against `rival1`
and `rival` as well. The slow turns (the only failures; 10 games of 28,000, the same code paths as v16's plus two
conditions) are the scheduler's on this machine (`docs/data/exp-2026-11-14-dead-turns/`: the efficiency cores at 8
threads) and were not repeated at 2 threads, since the arms fail on S.

**The mechanism** (`profile.sh` with `OPPS="v16 rival1"`, 200 maps 1 + 397 k, both seats; `measures.py` → `measures.txt`),
`WAVE_HOLD=500` beside v16:

| against | won | HP to knights by t50 | 1st contact met with one tower or none | met walking to a site | 2nd tower (median turn) | top-ups of the 1st tower before the contact | deaths by t50 | deaths | mines / income t50 and t100 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v16 (the mirror) | 50.0 → 32.6 % | 4.4 → 8.7 | 45 → 78 % | 32 → 78 % | 23 → 26 | 6.9 → 8.1 | 0.2 → 1.0 % | 1.8 → 3.2 % | unchanged (±0.08) |
| `rival1` | 63.1 → 55.6 % | 8.2 → 14.2 | 35 → 63 % | 22 → 63 % | 24 → 25 | 6.8 → 7.7 | 1.5 → 3.5 % | 11.8 → 15.2 % | unchanged (±0.08) |

The hold does the opposite of the hypothesis. The first wave meets the queen with one tower in 78 % of the mirror games
(v16 45 %) and walking in 78 % (32 %): with a knight within 500 she returns to her only tower and tops it up (8.1 top-ups
before the contact against 6.9), so the second tower comes later (turn 26 against 23) and is the defence rule's, built
under the knights, on the walk the study measured as the costly state. The HP by turn 50 doubles, the deaths rise, the
economy does not move. v16's own first wave is the one the arena shows: 8.2 HP by turn 50 against `rival1` (the arena
8.1; the mirror 4.4, its waves from farther away).

**What the study's section 9 adds** (`docs/data/study-2026-11-14-first-wave/walks.txt`): the 162 arena games met
"walking" are the defence rule's walk to the second tower *after* the contact, not a ladder walk away from a tower; with
one tower at the contact the queen spent 5.4 of the 7.3 turns since her first tower (turn 14) topping it up, and the
contact (turn 23) came before the pump to 700 and the walk were over. This is the finding of 2026-11-08 (six top-ups
before the walk, the tower at 25.2 against the contact at 24.5) that `WAVE_TOWER_HP` addressed on 2026-11-09
(`docs/data/exp-2026-11-09-meet-waves/`: the first tower's pump capped at 400/500/600 while a wave is coming; S 0.474 /
0.5025 / 0.499 against v12, `rival` −3.1 / −1.3 / −0.9 pp, the second tower two turns earlier against the contact without
a score). The variant not run is a cap triggered by the knights' distance (within 800-1,000) instead of the whole window;
it changes fewer maps than the whole-window cap and cannot be expected to pass G1 where that one was level.

**Verdict:** the hypothesis is refuted on the development seeds; no arm goes to the P2 screen; no screen block was used
(block 10 stays the next). The first-wave hold line is closed: the walk to the second tower inside the window is the right
move and must not be gated; the kiting from farther out (350-400) loses on its own, as `KITE_RANGE=400` did not gain at
v07's time. The flags left `current` the same day (the retirement's rule: `current` carries only what the champion uses);
their code and unit test are `flags.patch` (`git apply docs/data/exp-2026-11-14-first-wave-hold/flags.patch` over the
retirement's tree re-creates the swept bot). After the removal `current` plays as v16 again (`MainBotTest`,
`StrategyParamsTest` 17, `BotFactoryTest` 7 — 33 tests, 0 failed).

**Raw files** (gitignored, in the worktree and the main checkout): `replays/bench/exp-2026-11-14-first-wave-hold/dev-1/`
(the 32 bench reports, `runs.txt`, `sweep.txt`; 500 maps each, commit b2fc540 dirty = the retirement's tree plus the
flags) and `profiles/` (the probe's csv files of the four profiles). The sweep ran about 10 minutes, the profiles 4.
