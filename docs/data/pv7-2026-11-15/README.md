# PV7 2026-11-15: the arena replay proxy as gate G6 of P2

## Decision

The user's "Да, оформи PV7" (2026-11-15) on the proposal of `docs/data/study-2026-11-14-v17-kiting/`, section 6: the
replay proxy (`cgCounter`, `docs/data/study-2026-11-14-replay-proxy/`) reads each candidate against the control on the
selected version's Gold games, with the older scripts as context, and the candidate's own later games serve as a check, not
as the measure. The rule is PV7 and gate G6 in `docs/local-screen.md`; the tool is `tools/proxy_pair.py` (`gate` and
`forward`; tests `tools/tests/test_proxy_pair.py`).

## The limits, fixed before the retro check

- **0.5 HP**: the margin on the mean step (candidate less control) of the HP our queen loses to knights on turns 0-49,
  the proxy's strict horizon. It mirrors the `KITE_SIM` bar's smallest gain (`docs/data/exp-2026-11-14-kite-sim/`). At the
  Gold steps' 0.67 rating points an HP it is about a third of a point, a seventh of M 2.46.
- **2 points**: the cover tripwire, the `KITE_SIM` experiment's bar 5 against kiting away from the towers (the v07
  failure): the share of contact turns on turns 0-99 with the queen inside an own tower's range.
- **20 %**: V2's bar. G6 is read only when the opponent's script diverges before turn 50 in fewer than 20 % of the
  candidate's scripts.
- **The forward check** agrees when the two 95 % intervals of the step on turns 0-49 overlap.
- **100 scripts** at least, from one league.

## Data

- `replays/study/pv7-2026-11-15/retro.csv` (main checkout, gitignored; sha256
  `dea60afd2fa930c9a46aad1945c825f236cae65e06350ee453fc4cf821e3f93b`, 11,459 rows): the proxy with v11-v17 on every Gold game
  of v11-v17. 1,654 files: 1,637 scripts, 17 skipped as referee removals. 127 s at 8 threads; the command is at the head
  of `retro.sh`.
- The run repeats every earlier proxy row on their common columns:
  - `matrix.csv` of the proxy study: 8,208 rows, 64 columns;
  - the v17 study's `proxy.csv`: 1,070 rows, 71 columns;
  - `kite-sim.csv`: the v16 rows and the `current?KITE_SIM=3` rows, 2 × 1,368, 71 columns. The `KITE_SIM=3` rows equal v17's,
    so each frozen version plays as its candidate arm did.
- `matrix.csv` predates the cover columns (`cc*`), which `KITE_SIM`'s tripwire added, so the tool refuses it.
- `retro.sh` (from the worktree with `D=../../../replays`, so the inputs' paths in the summaries are the worktree's) writes
  `g6-<step>.json` and `forward-<step>.json`, and its output goes to `retro.txt`. `table.py` writes `table.txt`.
- Revision: 61a1db8, with `tools/proxy_pair.py`, its tests and these records uncommitted; Java 17.0.12, Windows 11.

## The retro check (`table.txt`)

For each Gold step: G6 as it would have read the candidate on the then selected version's games (the control repeats its
record there; V1 checked), the expected points at 0.67 an HP saved on turns 0-99, and the forward check on the
candidate's own games. The arena column is the performance-rating step on all placements.

| step | G6: scripts, HP to knights 0-49 (95 % CI) | 0-99 | expected points | G6 | forward: scripts, 0-49 | forward | arena |
| --- | --- | --- | --- | --- | --- | --- | --- |
| v12 − v11 | 175, −4.83 (−6.41..−3.26) | −4.11 | +2.75 | pass | 268, −4.49 (−5.67..−3.31) | agrees | +3.48 |
| v13 − v12 | 268, −0.22 (−0.42..−0.03) | −2.49 | +1.67 | pass | 179, −0.39 (−0.70..−0.07) | agrees | +1.48 |
| v14 − v13 | 179, −0.09 (−0.23..+0.04) | −0.74 | +0.50 | pass | 178, −0.02 (−0.09..+0.05) | agrees | +0.50 |
| v15 − v14 | 178, +0.15 (−0.51..+0.81) | −0.47 | +0.32 | pass | 302, +0.27 (−0.31..+0.85) | agrees | −0.26 |
| v16 − v15 | 302, +0.00 (−0.00..+0.01) | +0.08 | −0.06 | pass | 266, +0.00 (+0.00..+0.00) | agrees | −0.06 |
| v17 − v16 | 266, −1.35 (−1.94..−0.77) | −2.15 | +1.44 | pass | 269, −2.02 (−2.59..−1.46) | agrees | +1.00 |

- **G6 passes every step the arena accepted**, including the two whose arena step was slightly negative (v15, v16). The
  highest reading is +0.15 (v15 − v14), well inside the margin. The cover never moved by more than 0.15 points. The opponent
  diverged before turn 50 in at most 10.3 % of the scripts (v12 on v11's games).
- **The forward check agrees in all six.** v17's own games give a larger step than G6's reading (−2.02 against −1.35), and
  the intervals overlap.
- **The expected points follow the arena's steps:** Pearson 0.96, RMS 0.43 points. G6's HP step on turns 0-49 alone
  correlates at −0.92. But the 0.67 points an HP was fitted on these steps (on all scripts; in-sample for v12-v16), so only
  v17 is a forward point: +1.44 against +1.00 ± 0.59.
- On about 270 scripts the step's standard error was at most 0.3 HP for v13-v17 (0.65 for v12's large step). With an SE
  of 0.3, a candidate with no effect before turn 50 passes about 19 times in 20, and one that loses a whole HP fails about
  as often.

## The documented command, end to end (`demo.txt`)

The G6 commands of `docs/local-screen.md` were run as written (worktree-relative paths) with `current?KITE_SIM=0` as the
candidate against v17: v17 with its kiting rollout off, which plays as v16 on these scripts (every reading equals v16's to
three decimals). The csv is `replays/study/pv7-2026-11-15/demo-kite-sim-0.csv` (sha256
`70ecfa83055b5da6eb00ad243b1e478b9f6c92994c3e53150f5d946f1d1205fc`, 3,274 rows), 38 s for both bots on the 1,654 Gold
games of v11-v17.
- **G6 fails it**, exit 1: +2.02 (+1.46..+2.59) HP on turns 0-49 on v17's 269 games; +0.69..+1.35 on each older version's
  games; the cover unchanged.
- This is a known-worse configuration: on the arena, v16's performance stood 1.00 ± 0.59 below v17's. So G6 refuses a step
  back of the size of one Gold step. A summary is in `g6-demo-kite-sim-0.json`.

## What this check does not show

- **A failure of a real candidate.** No step the arena accepted fails G6, and P1 has rolled back no candidate in Gold. The
  only failure seen is the step back above. The refuted first-wave hold (`docs/data/exp-2026-11-14-first-wave-hold/`) was
  never run on the proxy.
- **Readings as they were at the time.** Each reading's context includes later versions' scripts, which a reading at the
  time would not have had. The frozen versions stand in for their candidate arms. Each freeze checked that the arm and the
  version play alike on local maps; on the proxy this check shows it only for v17 (above).
- What PV7 itself lists as unrepresented: the deaths, the economy after turn ~75, the giants, the offence, players'
  reactions and the proxy's scale.
