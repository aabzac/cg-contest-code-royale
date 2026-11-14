# Experiment 2026-11-14: the kiting step chosen by a rollout through `Rules` (`KITE_SIM`, over v16; judged on the proxy and the panel)

## Why

- The next-step study (`docs/data/study-2026-11-14-next-step/`) left `KITE_SIM` as the first candidate for the replay proxy:
  the queen's kiting turns carry most of the HP she loses to knights (in the first 50 turns 5.3 of 8.1 HP fall under two
  covering towers while kiting, `docs/data/study-2026-11-14-first-wave/`), defence before turn 50 is worth about 3.5 times
  offence on the arena, and v08's kiting step is scored with the knights standing still: their move, the towers' fire on
  them and the collisions with sites and units are not predicted (`docs/bot-architecture.html`, «Чего бот не делает»).
  `cr.core.Rules` ships in the artifact and is never called; `play()` uses 8.7 ms at most of 50.
- The proxy (`docs/data/study-2026-11-14-replay-proxy/`) is validated on the v11-v16 steps and judged strictly on turns 0-49.
  Its adoption into P2 (PV7) is not decided: here it is the experiment's own bar beside the panel's.
- The user's "Да, KITE_SIM" (2026-11-14).

## Hypothesis and success bar (written before the comparisons)

**The flags** (`cr.bot.current.Params`, off by default, so `current` plays as v16):

- `KITE_SIM=H` (0 off): when v08's kiting would act (an enemy knight within `KITE_RANGE`), each of its 24 headings and
  standing still are played out for H turns by `Rules.resolve` on a copy of the state, the players relabelled to their
  global seats (the collision order follows the seat): our queen on the heading, the enemy queen waiting, no new training
  (barracks already training spawn). The score of a plan is the distance to the nearest enemy knight at its end (600 when
  none is left) less `KITE_PULL` % of the distance to the nearest own tower, less `KITE_SIM_W` per HP our queen lost in it.
  A heading must beat standing by 5, and its first step must move her, end within an own tower's range and outside the
  enemy towers' ranges (v08's binding); none: the rules after the kiting act, as in v16. With less than 15 ms left of the
  turn the static v08 step is used.
- `KITE_SIM_W` (100): the weight of one HP in the score, in units of distance.
- `KITE_SIM_PLAN` (0): 0, the plan keeps its heading for H turns; 1, the plan takes its first step and then stands.

**Amended before the sweep (2026-11-14), after timing probes** (40 development maps against `rival1`, `KITE_SIM=5` and
`=3`; their scores, 0.65-0.71 against v16's 0.600 on the same maps, were seen): playing out all 24 headings cost up to
17 ms a turn on one thread and gave 18-59 turns over 50 ms at 8 threads (up to 310 ms), and a time check inside the loop
made the play differ between 8 and 2 threads. So, before any comparison run:
- `KITE_SIM_TOP` (8): only the headings that pass v08's binding on the predicted first step (`queenStep`, as in v08) are
  candidates, ranked by v08's static score (ties: nearer an own tower); the best `KITE_SIM_TOP` are played out, with
  standing still;
- units farther from our queen than 100·H + 200 are left out of the plans, and barracks beyond that reach do not spawn in
  them (a spawn resolves its collisions to the end);
- the only time check is at the start (under 15 ms left of the turn, v08's static step); the play is then the same at 8 and
  at 2 threads (80 games of 80 alike), with no turn over 50 ms at 2 threads (33 ms at most) and 23 at 8 threads (the
  efficiency cores; G0 is judged by repeats at 2 threads, as for v13-v16).

**The arms** over v16 (`current?…`): `KITE_SIM=3`, `KITE_SIM=5`, `KITE_SIM=3,KITE_SIM_PLAN=1`, `KITE_SIM=5,KITE_SIM_PLAN=1`.

**The development sweep**: seeds 1 + 397 k, k < 500, both seats, in process at 8 threads and 50 ms; each arm against v16
(direct), `rival1`, `rival` and `field`, with v16's series against the same three as the controls; `tools/bench_pair.py`
direct and common. **The proxy**: each arm on the 1,368 Gold scripts of v11-v16 (`cgCounter`), paired with v16 by script.
**Timing**: `legScan` of the arm taken further against `rival1` (300 maps, `-PseedBase=110000`).

**The bar for the arm taken further:**
1. S against v16 with its lower 95 % bound above 0.50 on the 500 maps;
2. Δ against `rival1`, `rival` and `field` of at least −1 pp each, paired by map;
3. no failure of the candidate (G0; slow turns repeated at 2 threads);
4. the proxy: the HP lost to knights on turns 0-49 at least 0.5 lower than v16's with the paired 95 % interval below zero,
   and on turns 0-99 not higher;
5. the tripwires, each failing an arm whatever its S: the share of the proxy's contact turns on turns 0-99 with the queen
   inside an own tower's range below v16's by more than 2 points (the v07 failure: kiting away from the towers); the queen's
   deaths against `rival1` up by more than 2 points; `legScan`'s largest `play()` after turn 0 above 25 ms;
6. the artifact within the 100,000-character limit.

If several arms pass: the one with the largest proxy saving on turns 0-49; within 0.3 HP, the smaller H, then plan 0. The
arm then goes to the P2 screen on screen-pv3 block 10 (`docs/data/seed-ledger.json`): G1 against v16 on 2000 maps, G2
against `boss` on the first 500, G4 against `field` and G5 against `rival1` on the 2000, G3 skipped; with one arm on the
block the screen is the evaluation. The freeze and the upload are the user's decisions.

## Results (2026-11-14)

**The development sweep** (`sweep.sh`; seeds 1 + 397 k, k < 500, both seats, 1,000 games a cell, in process at 8 threads
and 50 ms; v16's controls: the mirror 0.500, `rival1` 0.598, `rival` 0.903, `field` 0.985; `sweep.txt`, `runs.txt` in
`replays/bench/exp-2026-11-14-kite-sim/dev-1/`):

| arm (`current?…` over v16) | S against v16 (95 % CI) | maps changed | Δ `rival1` (pp) | Δ `rival` | Δ `field` | slow turns at 8 threads (cand.) | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `KITE_SIM=3` | **0.5765 (0.5487..0.6043)** | 492 (98 %) | **+7.55 (+4.28..+10.82)** | +3.45 (+1.32..+5.58) | +0.40 (−0.43..+1.23) | 0 / 18 / 5 / 2 | pass (G0 by the repeat) |
| `KITE_SIM=5` | 0.5340 (0.5049..0.5631) | 491 | +5.85 (+2.35..+9.35) | +3.75 (+1.59..+5.91) | +0.85 (+0.02..+1.68) | 0 / 22 / 6 / 3 | pass (G0 by the repeat) |
| `KITE_SIM=3,KITE_SIM_PLAN=1` | 0.4740 (0.4435..0.5045) | 498 | +6.05 | +1.90 | −0.15 | 6 / 1 / 8 / 4 | fail (bar 1) |
| `KITE_SIM=5,KITE_SIM_PLAN=1` | 0.4310 (0.4001..0.4619) | 497 | +5.20 | +0.70 | +0.55 | 16 / 6 / 0 / 12 | fail (bar 1) |

The queen's deaths (1,000 games a cell): against `rival1` 17.1 % → 10.4 % (`KITE_SIM=3`) and 11.8 % (`=5`), against `rival`
2.9 → 1.4 %, in the mirror 1.5 → 0.4 %; the opponents' queens die more (`rival1` 15.3 → 18.1 %).

**The proxy** (`proxy.py` → `proxy.txt`; the 1,368 Gold scripts of v11-v16, `cgCounter` with v16 and the four arms,
`replays/study/replay-proxy-2026-11-14/kite-sim.csv`, 100 s), paired with v16 by script:

| arm | HP to knights, turns 0-49 | turns 0-99 | turns 50-99 | contact turns 0-99 | covered share of contact turns 0-99 | diverged by t50 / t75 |
| --- | --- | --- | --- | --- | --- | --- |
| v16 (level) | 7.50 | 9.76 | | 21.9 | 99.9 % | |
| `KITE_SIM=3` | **−1.12 (−1.34..−0.90)** | **−1.79 (−2.12..−1.45)** | −0.67 | −0.76 | 99.9 % | 7.9 / 18.6 % |
| `KITE_SIM=5` | −0.95 (−1.16..−0.73) | −1.55 (−1.88..−1.22) | −0.61 | −0.85 | 99.9 % | 8.0 / 17.8 % |
| `KITE_SIM=3,KITE_SIM_PLAN=1` | −0.97 (−1.20..−0.75) | −0.90 | +0.08 | −0.71 | 99.9 % | 8.0 / 18.9 % |
| `KITE_SIM=5,KITE_SIM_PLAN=1` | −1.02 (−1.24..−0.79) | −0.91 | +0.10 | −0.74 | 99.9 % | 8.7 / 18.9 % |

In every era of scripts `KITE_SIM=3` saves 0.69-1.35 HP on turns 0-49 (each interval below zero). On the proxy's
calibration of the five Gold steps (about 0.67 rating points per HP saved on turns 0-99, an inference on five points) its
−1.79 HP is about +1.2 points; at the game-wide price of HP before turn 50 (−0.267 per HP) its −1.12 is about +0.3.

**G0** (`dev-1-quiet/`): `KITE_SIM=3`'s three series with slow turns at 8 threads repeated at 2 threads: the same 3,000
games (0 differ), no slow turn, `play()` at most 27.5 ms; no error, timeout or extra line in any series. **Timing**
(`legScan -Pbot=current?KITE_SIM=3 -Popp=rival1 -Pmaps=300 -PseedBase=110000 -Pthreads=1`, `legscan/`): the largest
`play()` after turn 0 is 17.5 ms (bar: 25), `queenStep` calls 82 a turn on average. **The artifact** of the sources with
the flags (off by default): 87,385 characters of 100,000 (build `af5afb11`, config `1841b6e1`; with v16's rules only it was
82,190).

**Selection:** `KITE_SIM=3` passes bars 1-6 (S lower bound 0.5487; rival1 +7.55, rival +3.45, field +0.40; G0 by the
repeat; the proxy −1.12 HP on turns 0-49 with the interval below zero and −1.79 on 0-99; the cover share unchanged, the
deaths against `rival1` down 6.7 points, 17.5 ms); `KITE_SIM=5` passes too with less (−0.95 HP); the plan-1 arms fail bar 1.
`KITE_SIM=3` goes to the P2 screen on screen-pv3 block 10 (reserved in `docs/data/seed-ledger.json` before the run).

**Why it works (the test position, `StrategyParamsTest.kiteSimPlaysThePlansOutOnBothSeats`):** knights walk 100 a turn and
the queen 60, so on any covered step the wave catches her within a turn or two; played out, standing at her tower while
both towers fire on the knights often loses least, and the touch rule then tops the tower up. v08's static score always
prefers the step away. How often the rollout stands rather than steps in games was not counted; the proxy's fewer contact
turns (−0.76 on turns 0-99) and the lower HP say the choices it makes cost less, not which ones they are.

## P2 strategy screen (`screen.sh`; `screen-10/screen.txt`, `g1.json`-`g5.json`)

PV3 screen block 10 (seeds 1010000000 + 397 i, i < 2000; reserved in `docs/data/seed-ledger.json` before the run),
`current?KITE_SIM=3` against v16, the local champion and the selected version.

| gate | series | result |
| --- | --- | --- |
| G1 direct | 2000 maps against v16; the v16 mirror for the maps changed | **S 0.5551 (95 % CI 0.5412..0.5691)**, 1,974 of 2,000 maps changed; by seat 1002/266/732 and 954/263/783; **pass** |
| G2 boss | 500 maps, 3 threads at 200 ms, paired with v16's series | 0.9990 against 0.9970, Δ +0.0020 (−0.0008..+0.0048); **pass** |
| G3 old | skipped (no `old`) | recorded |
| G4 field | 2000 maps, paired with v16's series | 0.9940 against 0.9891, Δ +0.0049 (+0.0013..+0.0085); **pass** |
| G5 rival1 | 2000 maps, paired with v16's series | 0.6621 against 0.6000, **Δ +0.0621 (+0.0459..+0.0784)**; **pass** |
| G0 | every candidate series | no error, timeout or extra line in 13,000 games; the slow turns at 8 threads (direct 7, field 1, rival1 10 by the reports) repeated at 2 threads (`*-quiet.json`, `screen-10/quiet.txt`): the same 12,000 games, no slow turn, `play()` at most 23.9 ms; **pass** |

The queen's deaths on the block: against `rival1` 18.0 % → 11.6 % (the opponent's 16.7 → 18.4 %), in the direct match
0.8 % against v16's 3.0 % (the mirror 2.4 %), against `field` 0.4 → 0.1 %.

**The candidate passes the P2 strategy screen and is the local champion by P2.** One arm went to the block, so the
screen is the evaluation (P2 as amended on 2026-11-14). S 0.555 is below the 0.60 upload recommendation, as v12-v16 were.
The ledger entry for block 10 holds the verdict.

**The artifact as a process** (informational; the freeze repeats it): `./gradlew procCheck -Pparams=KITE_SIM=3` against
v01 (`-PseedBase=5000`) and against `boss` (`-PseedBase=6000`), 30 maps each: 60/60 and 60/60, `sameAsCurrent` 120/120, no
timeout, no SLOW line, later turns at most 10.5 and 10.4 ms in a fresh JVM per game (artifact `7c8646a2…`, 87,395 characters,
build `b4e7476c`, config `5a5aca24`; not kept: `build/submit` is rebuilt by the next `submit`).

## Verdict

- `KITE_SIM=3` over v16: when v08's kiting would act, the 8 headings best by v08's static score and standing still are
  played out for 3 turns by `Rules` at the global seats (the knights move, the towers fire, the enemy queen waits, no new
  training, units and spawns beyond 500 left out); the plan losing least HP (100 per HP), then the nearest knight farthest and
  an own tower nearest, wins, a step only when it beats standing by 5 and passes v08's binding. On the development set S
  0.5765 against v16, +7.55 pp against `rival1`, +3.45 against R0, +0.40 against `field`; on the replay proxy −1.12 HP to
  knights on turns 0-49 (−1.34..−0.90) and −1.79 on turns 0-99 against the real Gold field, the cover share unchanged; on the
  screen block S 0.5551 (0.5412..0.5691), boss +0.20 pp, field +0.49 pp, rival1 +6.21 pp, G0 clean by the repeats. The
  queen dies a third less often against `rival1` (18.0 → 11.6 % on the block).
- **What did not work, recorded:** the plans that take one step and stand (`KITE_SIM_PLAN=1`: S 0.474 and 0.431 against
  v16 on the development set although they save as much HP on turns 0-49 on the proxy; on turns 50-99 they save nothing);
  the longer plan (`KITE_SIM=5`: S 0.534, −0.95 HP); playing out all 24 headings (too slow: up to 17 ms a turn on one thread).
- **The expected size on the arena** (an inference): the proxy's −1.79 HP on turns 0-99 at the five Gold steps' 0.67 points
  per HP is about +1.2 points, below M = 2.46; the mirror's S 0.555 is about +0.6 at Gold's scale. On the proxy the saving is
  four times v14's (−0.44 HP on turns 0-99), where v15 and v16 saved nothing, and the largest step since v13's (−2.27).
- The default, the freeze (v17, `tools/freeze.py`) and the upload are the user's decisions.
