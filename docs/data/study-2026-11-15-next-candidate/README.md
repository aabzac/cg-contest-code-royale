# Study 2026-11-15: the next candidate after v17 — a proxy scan, a local pilot, five readers, three designs, three refutations

## Question

The user asked for the next candidate for the bot's strategy ("Выбери следующего кандидата для улучшения стратегии бота")
after v17's selection (P1, three Gold placements, mean 23.06) and PV7 (the replay proxy as gate G6). No bot code was
changed, no P2 block was used, and v17's own 269 Gold games (G6's scripts) were not read by any candidate arm.

## Method

- **The proxy scan** (the orchestrator's; `scan/`): `cgCounter` on the 1,368 Gold scripts of v11-v16 (the development
  scripts), paired by script with the control.
  - 45 one-at-a-time changes of v17's parameters (`current?K=v`, control v17; the arms are in `scan/bots.txt`), 633 s;
  - 13 arms of the retired first-wave flags on the frozen v16, which still carries them (`v16?K=v`, control v16), 141 s.
  - `scan/scan.py` → `scan/proxy-scan.txt` (definitions as `tools/proxy_pair.py`; on `retro.csv` it repeats the record:
    v16 less v17 on v16's scripts +1.35 ± 0.58 on turns 0-49, +2.15 on 0-99); `scan/breakdown.py` →
    `scan/breakdown-v16.txt`, `scan/breakdown-v17.txt` (by era, by the control's towers at the first contact, by the
    contact turn, on undiverged scripts).
- **The local pilot** (`scan/dev-sweep.sh`; development seeds 1 + 397 k, k < 500, both seats, 8 threads, 50 ms; the
  mirror, `rival1` and `field` with the control's own series): four arms on v16 (`scan/sweep-v16.txt`) and five on v17
  (`scan/sweep-v17.txt`), `scan/runs.txt`. The workflow's agents ran Python beside it, so the slow turns the reports show
  are not judged (a pilot, not a gate).
- **The baseline** of v17's and v16's 270 placement games from the probe and the manifests (`scan/base.py` →
  `scan/base.txt`; `scan/cls.py` → `scan/cls.txt`): the orchestrator's own check of the numbers the choice rests on.
- **A workflow of 12 agents** (`workflow.js`, run `wf_f7b2c3bc-fc0`; 5.6 M subagent tokens, 733 tool calls; it paused
  twice at the usage limit and resumed): five readers (loss anatomy, the first 50 turns, the deaths and the late game,
  offence and economy, code and history), three designers, one per domain (the proxy's horizon; beyond it; structure),
  a skeptic per primary proposal with its own scripts, a synthesizer. Every return value: `workflow-result.json`; the
  agents' scripts and outputs: `agents/<label>/` (files under 300 kB; their paths point to the session's scratchpad and
  to the main checkout's `replays/`). The designers and the synthesizer read `scan/proxy-scan.txt` and the pilot's logs.
- Data: `ArenaProbe` of v17's and v16's games and the proxy's matrix `retro.csv` (the v17 study and PV7, their sha256
  tables), the manifests `docs/data/arena-68828{33,62,87}-games-2026-11-14.json`.
- Revision 206ae15, clean; Java 17.0.12, Windows 11.

| raw file (main checkout, gitignored) | sha256 |
| --- | --- |
| `replays/study/next-candidate-2026-11-15/proxy-dev.csv` (62,928 rows) | `cde87cc76c890307e26e5f8ac81a2807e577c429418ab60216f93bcc82a8881e` |
| `replays/study/next-candidate-2026-11-15/proxy-dev-v16.csv` | `cf07125c374ebb99b70d33116b47a4dd1ccecb212ccd197d2d0dff78658c789a` |
| `replays/bench/study-2026-11-15-next-candidate/dev-v16/`, `dev-v17/` | bench reports, reproducible from the commit and the seeds |

## Findings

1. **Where v17 loses** (`scan/base.txt`, `agents/losses/`): 92 losses of 270, 56 races and 36 deaths. The queen loses
   19.46 HP a game to knights: 7.09 on turns 0-49, 1.78 on 50-99, 10.59 from turn 100. 38 of the 56 lost races open
   before turn 50; 21 are lost by 3 HP or less and 28 by 5 or less (20 and 28 won by as little). 23 of the 36 deaths have
   enemy giants (income at turn 100 3.2 against 8.6 in the deaths); the rollout halved the deaths without giants (27 →
   13) and left those with giants (25 → 23). 22 of the 36 deaths are against players rated 22 or more.
2. **The largest block inside the proxy's horizon is the first wave met with one own tower** (`scan/cls.txt`): 105 of
   v17's 270 games; 11.48 ± 0.82 HP to knights by turn 50 and 53.3 % won, against 4.44 ± 0.50 and 73.1 % with two towers
   (160 games); the contact comes at turn 23.0 against 30.9. v16: 13.10 and 48.6 % against 5.01 and 65.8 %. The readers
   hold the gap at equal contact turn, release distance and rating (+6.9 ± 1.4 HP, −0.85 ± 0.35 logit); most of the HP is
   lost after the defence rule's fresh 200-HP tower stands. The kiting rollout left the class nearly as it was.
3. **The proxy scan on v17's parameters** (`scan/proxy-scan.txt`, table 1; HP to knights, the arm less v17, ± 1.96 SE):
   the early HP answers to the opening's tempo and to little else.
   - saves: `INCOME_TARGET=2` −0.89 ± 0.19 on turns 0-49 (19 % of the scripts change); `TOWER_HP=500` −0.94 ± 0.24 on
     0-49 with +0.44 ± 0.21 back on 50-99; `KITE_SIM_TOP=24` −0.55 ± 0.15; `MINES_FIRST=1` −1.26 but the opponent
     leaves its record before turn 50 in 64 % of the scripts (not readable);
   - costs: `MINES_FIRST=3` +8.5, `TOWER_HP=800` +6.7, `THREAT_TOWERS_NEAR=3` +4.4, `INCOME_TARGET=4` +2.35,
     `WAVE_ANCHOR=0` +1.05 (v12's rule), `WAVE_UNTIL=20` +0.91, `THREAT_RADIUS=400` +0.58, `KITE_RANGE=200` +0.40;
   - the other 30 arms are within ± 0.3 HP on turns 0-49.
4. **The retired first-wave flags, read on the proxy for the first time** (table 2, on v16; `scan/breakdown-v16.txt`):

   | arm (`v16?…`) | turns 0-49 | turns 0-99 | turns 50-99 | diverged by t50 | control met the wave with ≤ 1 tower (536 scripts) | with ≥ 2 (832) |
   | --- | --- | --- | --- | --- | --- | --- |
   | `WAVE_TOWER_HP=500` | −1.20 ± 0.26 | −1.34 ± 0.32 | −0.14 ± 0.19 | 14.8 % | −3.13 ± 0.52 | +0.04 ± 0.22 |
   | `WAVE_TOWER_HP=400` | −1.46 ± 0.29 | −1.64 ± 0.35 | −0.18 ± 0.18 | 16.0 % | −4.01 ± 0.58 | +0.18 ± 0.24 |
   | `INCOME_TARGET=2` | −1.15 ± 0.24 | −1.32 ± 0.29 | −0.17 ± 0.11 | 8.6 % | −2.80 ± 0.58 | −0.08 ± 0.08 |
   | both (`500`) | −2.21 ± 0.34 | −2.54 ± 0.41 | −0.33 ± 0.22 | 18.7 % | −5.60 ± 0.69 | −0.03 ± 0.24 |
   | `WAVE_TOWERS=2` | −1.56 ± 0.37 | −1.56 ± 0.43 | 0.00 | 23.0 % (not read) | | |
   | `TOWER_HP=500` (every tower) | −0.99 ± 0.32 | −0.73 ± 0.43 | +0.26 ± 0.29 | 16.6 % | | |

   The cap's saving is negative in every era of scripts (v11-v16: −0.94..−1.42 at 500), the same on the undiverged
   scripts (−1.18), and absent where the first contact comes after turn 27 (−0.11 ± 0.36). `KITE_SIM`'s step on the same
   scripts was −1.12 / −1.79 (arena +1.0..+1.4).
5. **The local pilot** (500 development maps; S against the control with its 95 % interval, deltas paired by map):

   | arm | S against the control | Δ `rival1` (pp) | Δ `field` (pp) |
   | --- | --- | --- | --- |
   | `v16?WAVE_TOWER_HP=500` | **0.5665 (0.5373..0.5957)** | +1.6 (−1.7..+4.9) | −0.4 |
   | `v16?WAVE_TOWER_HP=400` | 0.5585 (0.5289..0.5881) | +1.3 | +0.45 |
   | `v16?INCOME_TARGET=2` | 0.5210 (0.5072..0.5348), 19 % of the maps change | +0.85 | +0.2 |
   | `v16?INCOME_TARGET=2,WAVE_TOWER_HP=500` | 0.5835 (0.5531..0.6139) | +2.35 | −0.1 |
   | `current?INCOME_TARGET=2` (v17) | 0.5325 (0.5191..0.5459) | +0.75 | +0.2 |
   | `current?TOWER_HP=600` | 0.5230 (0.4944..0.5516) | −2.3 | +0.3 |
   | `current?TOWER_HP=500` | **0.4525** (0.4222..0.4828) | **−9.6** | 0.0 |
   | `current?KITE_SIM_TOP=24` | 0.5020 (0.4766..0.5274) | +1.55 | 0.0 |
   | `current?KITE_SIM=2` | 0.5170 (0.4897..0.5443) | +0.85 | +0.45 |

   The cap inside the first-wave window was level over v12 on 2026-11-09 (S 0.5025, R0 −1.3 pp, `field` −1.75 pp;
   `docs/data/exp-2026-11-09-meet-waves/`); over v16 it wins the mirror. A lower threshold for every tower loses: the
   saving is the second tower's timing, and the cost is tower HP later.
6. **Beyond the proxy** (`agents/late/`, `agents/offence_econ/`): no opening under the bot's control is sized above about
   0.4 points outside the closed lines. The giants' class plays at its rating against the regular giant players (31 of
   58 won, 30.5 expected); the economy gap (736 gold a game against 1003) sits in mines taken by creeps and in income 1
   or less on 39 turns a game; a single release when the synchronous 160 gold cannot arrive is worth 1.2-3.7 flips of
   270. `rival1` reproduces the giants' mechanics at a quarter of the arena's lethality.

## The designs and the refutations (`workflow-result.json`)

| domain | primary | the skeptic's verdict | corrected arena size |
| --- | --- | --- | --- |
| the proxy's horizon | `WAVE_TOWER_HP=500` with no third mine before the second tower (`MINE_WAIT=30`) | weakened: the cap is the closed line with one new mirror number; the proxy also reads its locally refuted relatives as gains (`WAVE_TOWERS=2` −1.56 HP against S 0.45; `TOWER_HP=500`), so its 0.67 points an HP is an upper bound for a lever that trades tower HP; nothing measured on v17 | cap +0.3 (0..+0.6), with the mine rule +0.4 |
| beyond the proxy | `TRAIN_WAIT`: one barracks trains alone when the 160 gold for both cannot arrive | weakened: only the end-of-game clause holds | +0.15 (+0.07..+0.22); a rider, not a step |
| structure | `WAVE_SIM`: the first tower's top-ups end when a played-out wave would beat the second tower | weakened: the mechanism is causal on the proxy (−5.5 ± 0.9 HP a converted script) but the rollout trigger reads as the static cap does (−1.44 against −1.46) | +0.45 (+0.25..+0.8) |

Two of the three designers reached the same class independently, and both skeptics left it standing at a smaller size.

## The choice

**The next candidate: the second tower before the first wave — the first tower's top-ups end early when the visible
knight wave would otherwise arrive before the second tower** (the synthesizer's `WAVE_LEAD`; the static cap
`WAVE_TOWER_HP=400/500`, the retired flag, runs beside it as the reference arm).

- **The rule.** Only while exactly one own tower stands, no enemy knight is within `THREAT_RANGE` and the ladder's next
  target is a tower site: the wave's ETA (knights on the board, or a training enemy barracks and its distance) against
  the walk to that site plus the build plus `WAVE_LEAD` turns; when the wave would win and the touched tower has at least
  `WAVE_TOWER_HP`, the queen leaves for the second tower instead of topping up. With two towers everything is v17. With
  no wave in sight, or a late one, the first tower gets its full pump (about a third of the games stay v17's).
- **Why this one.** It is the largest block still inside the proxy's horizon (39 % of the games, 7 HP between the
  classes), the only line with a causal reading against the real field (finding 4), no longer level locally (finding 5),
  cheap (about 1.3k of the 12.6k characters left, no turn time) and fully visible to G6. STATUS left exactly this variant
  on record as untried ("the first tower's pump capped by the knights' distance").
- **Why the ETA form over the plain cap.** Gated to the scripts whose contact comes by turn 27 the cap keeps its whole
  saving (−1.17 at 500, −1.49 at 400; `agents/synth/s3.txt`) while acting in 66 % of the scripts, and tower HP is dear on
  v17 (finding 5: the every-tower thresholds). The proxy cannot tell the two forms apart; the panel decides.
- **Expected** (inferred): on v17 about 0.8 of the v16 reading (the rollout saves HP in the same scripts): −0.8..−1.2 HP
  on turns 0-49 on the development scripts; mirror S 0.53-0.56 on the development seeds; the arena about +0.45 points
  (+0.25..+0.8), a fifth of M and a third to a half of v17's step. Three placements cannot show it; the forward check
  and the class share (first contacts with one tower 38.9 % → below 32 %) can.
- **Arms, bars, selection rule, mechanism measures and tripwires**: `workflow-result.json`, `synth` (`flags_and_arms`,
  `success_bar`, `mechanism_measures`, `plan_steps`); they go into the experiment's README before any run. The kill
  criterion is the first sweep on v17: the proxy saving at least 0.7 HP on turns 0-49 with the upper bound below −0.4,
  the turns 50-99 not above +0.2, the mirror's lower bound above 0.50. `MINE_WAIT` (the third mine after the second
  tower; stand-in `INCOME_TARGET=2`) is its own arm, not part of the candidate.

## Not the next step, and why

- `TRAIN_END` (the end-of-game single release): +0.15 points; a rider for the same artifact by the user's decision, the
  panel overstates it 2-3 times.
- `KITE_SIM` over more headings: the proxy −0.55 HP, the mirror level (0.502): G1 would fail alone.
- A giants' answer: +0.12..+0.24 for about ten hours, no instrument until an opponent is calibrated on v17's giant games.
- Late mines off the knights' line, the defence rule's site, the second tower's site: 0.1-0.5 points each, re-sized
  after the wave rule (the ranked backlog is in `synth.ranked_backlog`).
- A lower `TOWER_HP` for every tower, `WAVE_TOWERS` / `TOPUP_FROM`, the holds: closed, and the pilot repeats why.

## Limits and open questions

- Nothing of the family is measured on v17's base; the 0.8 factor is a composition.
- The proxy's points per HP were fitted on steps that traded nothing. For a lever that buys tempo with tower HP the slope
  is unknown, and the cost after turn ~75 (giants in 24 % of the games, a field twice `rival1`'s pressure) is priced by
  no local instrument. This candidate's forward check would be the first calibration point.
- The pilot's cells against `rival1` and `field` hold zero in their intervals; only the mirror is off zero.
- The expected screen S (0.52-0.55) is below the 0.60 upload recommendation, as v12-v17 were.
- The scan compared 58 arms on the development scripts; the arms named here were not selected on v17's own games, which
  stay unread for G6.
