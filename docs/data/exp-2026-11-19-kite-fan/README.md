# Experiment 2026-11-19: the kiting rollout on two turns over the whole fan (`KITE_SIM=2,KITE_SIM_TOP=24`; over v23)

## Why

- The study of the same day (`docs/data/study-2026-11-19-after-v23/`) chose this candidate. Over two development sets
  (500 maps each) it was +3.73 pp (+1.66..+5.79) in the mirror against v23, +1.73 against `rival1`, +3.12 (+1.30..+4.95)
  against the flood opponent and level or above against the giant users and `field`; on the replay proxy's 2,245
  third-party scripts it saved 0.83 ± 0.11 HP to knights on turns 0-49 (G6's measure), the most of nine kiting arms,
  with 28 deaths against v23's 40.
- The user's "Да, запускай" (2026-11-19).

## The candidate

`current?KITE_SIM=2,KITE_SIM_TOP=24`: v17's kiting rollout (`MainBot.kiteSim`) with two of its parameters changed and no
new code. While an enemy knight is within `KITE_RANGE` (250) of her, every heading that passes v08's binding on the
predicted first step (at most 24, against the 8 best by v08's static score) and standing still are played out by `Rules`
for two turns (against three), the knights moving and the towers firing; the end with the best score (the distance to the
nearest knight less `KITE_PULL` % of the distance to the nearest own tower, less `KITE_SIM_W` an HP lost) is the step,
with v08's margin of 5 over standing. Under 15 ms left of the turn the static step, as in v17. The work of a kiting turn
is at most 25 × 2 = 50 `Rules` turns against v23's 9 × 3 = 27.

`current` at its defaults is v23 (`MainBotTest.withDefaultsCurrentPlaysAsV23`; the code in the tree is commit a7dec08's).

## Hypothesis

A shorter rollout over every heading finds a step that keeps the queen farther from the knights and closer to her towers
than v17's three-turn rollout over the eight statically best headings, so she loses less HP to knights, mostly in the
first waves, at no cost elsewhere.

Predictions for screen block 18, written before the run (the pilot's numbers on the development sets are known):

- the direct match against v23: S 0.52-0.55 (the pilot 0.522 and 0.5525), almost every map changed;
- `rival1` +0.5..+3 pp, `field` within ± 0.5 pp, `boss` within ± 0.5 pp (both are won in almost every game);
- beside the gates: the flood opponent +2..+4 pp, `gboomR` within ± 2 pp;
- G6 on v23's own 268 Gold scripts: the HP to knights on turns 0-49 −0.6..−1.0 against v23 (the pilot's −0.83 was on
  third-party scripts);
- the time: the artifact's longest later turn in `procCheck` about twice v23's 9.1 ms.

The arena (inferred, not a gate): +0.3..+0.6 rating points, by the rate at which v17's kiting step carried (PV7).

## Bars (P2, a strategy candidate: it changes almost every map; `docs/local-screen.md`)

- G0: no error, timeout or extra line of the candidate in any series; slow turns of the 8-thread series are repeated at
  2 threads (the wave-lead experiment's `quiet.sh`), and the repeat must show none.
- G1: the direct match against v23 on the 2,000 maps, the lower bound of the 95 % interval for S above 0.50.
- G2: Δ against `boss` (a process, the first 500 maps, 3 threads, 200 ms) at least −2 pp.
- G3: skipped (no `old`).
- G4: Δ against `field` at least −2 pp; G5: Δ against `rival1` at least −2 pp (2,000 maps each).
- G6: `tools/proxy_pair.py gate` on v23's own Gold scripts: the HP to knights on turns 0-49 at most +0.5 over v23's, the
  share of contact turns of turns 0-99 under an own tower at most 2 points lower, readable only while the opponents'
  scripts leave their record before turn 50 in fewer than 20 % of them.
- One arm on the block, so the screen is the evaluation (P2 since 2026-11-14); the upload recommendation is S ≥ 0.60.
- The time, not a P2 gate but this experiment's own bar, set before the run: the artifact of the candidate's parameters
  (`./gradlew procCheck -Pparams=KITE_SIM=2,KITE_SIM_TOP=24`, 30 maps, against v01, `boss` and `rival1`) with no timeout
  and its longest later turn under 25 ms against each, half the 50 ms limit for a CG machine up to twice slower. If it
  fails, the study's fallback `KITE_SIM=1,KITE_SIM_TOP=24` (v23's work) goes through the same screen on block 19.

Beside the gates and not among them: the flood opponent and `gboomR` (the study's labels), 2,000 maps each, paired with
v23's series.

## Runs

`K=18 bash docs/data/exp-2026-11-19-kite-fan/screen.sh` from the worktree root with nothing else running: the series in
`replays/bench/exp-2026-11-19-kite-fan/screen-18/` (gitignored), the gates' summaries in `block-18/`. The block's
number was read from `docs/data/seed-ledger.json` before the run (the next screen block was 18) and the entry written
after it. Revision a7dec08 with the study's and this experiment's uncommitted records; the bot's sources are a7dec08's
(the reports say "dirty" for the records). 2026-11-19 23:43 to 2026-11-20 00:04, 21 minutes (a 2,000-map series 1-2
minutes, a `boss` series about 3, `cgCounter` with two bots on 3,440 scripts 2.4).

## Screen block 18 (seeds 1018000000 + 397 i, i < 2000)

| gate | reading | bar | |
| --- | --- | --- | --- |
| G1 direct against v23 | S **0.5363** (0.5218..0.5507), 1,990 of 2,000 maps changed; as player 0 1005-189-806, as player 1 932-227-841 | lower bound > 0.50 | pass |
| G2 `boss` (500 maps, a process) | 1.0000 against 1.0000, Δ 0.0000; 407 maps changed | Δ ≥ −2 pp | pass |
| G4 `field` | 0.9976 against 0.9992, Δ −0.16 pp (−0.35..+0.02) | Δ ≥ −2 pp | pass |
| G5 `rival1` | 0.8390 against 0.7994, **Δ +3.96 pp (+2.65..+5.28)** | Δ ≥ −2 pp | pass |
| G6 replay proxy, v23's 268 Gold scripts | HP to knights on turns 0-49 **−0.985 (−1.315..−0.655)** against v23's 5.34; 0-99 −1.30 (−1.83..−0.78); the cover of contact turns 99.97 % against 100.00 %; the opponents' scripts off the record by turn 50 in 3.0 % | ≤ +0.5; cover drop ≤ 2 points; readable below 20 % | pass |
| G3 | skipped (no `old`) | | |

Beside the gates: the flood opponent 0.8250 against 0.8057, Δ +1.92 pp (+0.64..+3.21); `gboomR` 0.6614 against 0.6674,
Δ −0.60 pp (−2.16..+0.96). On the proxy's context scripts (every Gold script of v11-v22, 3,172) the HP to knights on
turns 0-49 is −0.88 (−0.97..−0.78) and on 0-99 −1.09; `proxy_pair.py` puts the expected rating step at +0.87 (context, at
PV7's 0.67 points an HP on turns 0-99; an inference).

The predictions written before the run: S 0.52-0.55 (0.5363, inside), `rival1` +0.5..+3 pp (+3.96, above), `field`
and `boss` within ± 0.5 pp (inside), the flood opponent +2..+4 pp (+1.92, just below), `gboomR` within ± 2 pp (inside),
G6 −0.6..−1.0 (−0.985, inside).

**The time bar holds** (`time.sh`: `./gradlew procCheck -Pparams=KITE_SIM=2,KITE_SIM_TOP=24`, 30 maps, both seats):

| against (seeds from) | wins | the same as `current` | timeouts, late or SLOW lines | first turn | the longest later turn |
| --- | --- | --- | --- | --- | --- |
| v01 (5000) | 60 of 60 | 60 of 60 | none | 300.0 ms | **18.5 ms** |
| `boss` (6000) | 60 of 60 | 60 of 60 | none | 303.2 ms | **17.3 ms** |
| `rival1` (7000) | 50 of 60 | 60 of 60 | none | 272.8 ms | **20.0 ms** |

Under 25 ms against each, about twice v23's 9.1 ms against v01 as predicted. The artifact checked (a check only; a freeze
builds its own with the defaults): sha256 `4c9e2cdd86810a22280c4ddcd78738223833a346b44ed19a78e3b09360588ff7`, 97,330
characters of 100,000, build `af1eab2e`, config `56b1d590`.

G0: no error, timeout or extra line of the candidate in any series (21,000 games: the gates' 13,000 and the 8,000 beside
them); slow turns at 8 threads in the direct
match 10, against `field` 3, `rival1` 36, the flood opponent 13 and `gboomR` 11 (`boss` none, at 3 threads and 200 ms),
most of them in the first games of a series. The quiet repeats at 2 threads (the wave-lead experiment's `quiet.sh`,
then the late-hold experiment's `same_games.py`; `screen-18/quiet.txt`, `quiet2.txt`): each of the five series played the
same 4,000 games again (none differs) with no slow turn, except the first repeat against `field`, which had one in a
third game (seed 1018076224, not slow at 8 threads; the first run's three were in 1018001191, 1018002382 and
1018057565); a second repeat of that series at 2 threads, the same games again, had none. **G0 passes.**

## Verdict

**Pass: the local champion by P2** (a strategy candidate; one arm on block 18, so the screen is the evaluation). S
0.5363 is below the 0.60 upload recommendation, so an upload is an exception, the user's call as for v12-v18 and v20.
The freeze (v24, `KITE_SIM=2,KITE_SIM_TOP=24` as `current`'s defaults) is the user's decision; until then `current`'s
defaults are v23's.

Expected on the arena (inferred, not a gate): G6 reads −0.99 HP to knights on turns 0-49 and −1.30 on turns 0-99 on
v23's own scripts; at PV7's rate (about 0.67 rating points an HP on turns 0-99, the rate at which v17's kiting step
carried) that is +0.6..+0.9 points; v18's tempo lever carried at a third of the rate, so +0.3..+0.9. The proxy's forward
check on the candidate's own games after an upload can tell the HP step; three placements cannot resolve the points
(M 2.46).

## After the screen

Frozen as v24 on 2026-11-20 by the user's "Да, v24" (`tools/freeze.py v24 "KITE_SIM=2,KITE_SIM_TOP=24" ... --block 18`;
the identity, the artifact and the commit in `docs/DEVLOG.md`, "Freeze v24"). Before it the whole suite ran with the new
defaults by hand: besides the version chain the tool rewrites, one test assumed v17's rollout,
`StrategyParamsTest.kiteSimPlaysThePlansOutOnBothSeats`, which now spells it out (`KITE_SIM=3,KITE_SIM_TOP=8`); with v23's
defaults and the pin the suite is 184 tests, 0 failures, 0 skipped. The uploads are the user's decision (an exception).

**The time again, after the freeze** (`./gradlew procCheck -Popp=v01 -Pgames=30 -PseedBase=5000`, the same 60 games each
time; logs in the raw `time/`). The longest later turn of v24's artifact (`f652c3f4`) on an idle machine: 29.4 ms in
the freeze tool's run, then 25.3, 20.4 and 15.7 ms (the experiment's own check before the freeze, with the artifact of
the same play built by parameters: 18.5); v23's play built from the same sources (`-Pparams=KITE_SIM=3,KITE_SIM_TOP=8`)
11.2 and 11.1 ms. So v24's worst turn is about twice v23's and varies more; two of its five idle readings are above the
experiment's bar of 25 ms, which the check it was set for passed. Two runs right after the freeze commit, while the IDE
was busy with the new sources (the first turn 825 and 678 ms against the usual 216-303), timed out 4 and 1 times in 60
games (the longest later turn 93.9 and 68.6 ms); the runs on the idle machine had none. v23 was not run under that
load. `kiteSim` checks the time once, at its start (the static step under 15 ms left of the runner's 40 ms budget), not
between the plans it plays out.

## On the arena (2026-11-20/21)

v24 was uploaded twice in Gold while CG's queue stalled; CG promoted the second upload to Legend, where it placed 23.44,
rank 76 of 129, and P1 keeps it as the selected version (`docs/arena-uploads.md`, Twenty-second candidate). On the 90 Gold
games recovered after the promotion its performance is 27.89 ± 0.93 against v23's 24.41 ± 0.48 (it may lean high), beyond
the +0.3..+0.9 inferred above; the referee never removed it in 200 games. The proxy's forward check is not readable by its
rule (88 Gold scripts of v24, 100 needed); as context it agrees with G6 (Gold −0.26 HP on turns 0-49, Legend −0.49), the
numbers in `docs/arena-uploads.md`.

The second Legend placement (2026-11-21, the user's paste of the same artifact) scored 22.19, rank 83 of 129, against a
weaker field (opponents' median 21.07 against 23.91): v24's Legend baseline is 22.82 on two placements, performance
22.69 ± 0.43 over 220 games (`docs/arena-uploads.md`, v24 in Legend, upload 4). On the 204 Legend scripts of both
placements the replay proxy reads v24 less v23 at −0.83 HP to knights on turns 0-49 (−1.21..−0.45), overlapping G6's
−0.985 (−1.315..−0.655): the step this experiment measured on v23's Gold scripts repeats on Legend's.

## Files

`screen.sh` (the screen), `time.sh` (the time bar), `block-18/` (`tools/bench_pair.py`'s and `tools/proxy_pair.py`'s
summaries: `g1.json`, `g2.json`, `g4.json`, `g5.json`, `g6.json`, `flood.json`, `gboomR.json`). Raw (gitignored; copied
to the main checkout): `replays/bench/exp-2026-11-19-kite-fan/screen-18/` (the reports, `runs.txt`, `screen.txt`,
`proxy.csv` sha256 `9a08d6bd…` and its log, the quiet repeats `*-quiet.json`, `field-cand-quiet2.json`, `quiet.txt`,
`quiet2.txt`) and `time/` (the three procCheck logs, `runs.txt`, `time.log`); 29 files.
