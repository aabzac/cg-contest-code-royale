# Local screen: policy P2 (2026-10-30)

Status: **adopted 2026-10-30** by the user, as proposed in that day's session, with the old bot added to
the opponent panel and the boss's exact rating left for later. P2 is the local part of the promotion
policy. The arena step stays P1 (`docs/arena-uploads.md`). A candidate first passes P2, then the artifact
checks (`submit`, both `procCheck` runs), then P1 on the arena. Proxy validation: PV1 (2026-10-30), PV2
(2026-11-03, `field`), **PV3 (2026-11-05, Silver; the user's decision)**: strided seed blocks and a record of
what the panel represents; **PV4 (2026-11-06; the user's decision)**: the rival R0 as gate G5; **PV5 (2026-11-07,
Gold; the user's decision)**: the panel and the gates kept for Gold (below); **PV6 (2026-11-14; the user's decision)**:
the rival R1 (`rival1`, the knight barracks forward) in R0's place as gate G5 (below); **PV7 (2026-11-15; the user's
decision)**: the arena replay proxy on the selected version's Gold games as gate G6 (below).

## Why

- Arena noise: M = 3.01 points (P1, 2 df, provisional). The arena catches only large regressions, so an
  improvement has to be shown locally.
- League target. On the public Bronze leaderboard (2026-10-30 08:21, 2291 players) the top rows stood at
  27.75 (still placing, 33 %), then 27.14, 27.01 and 27.00. No row was eligible for promotion, so the boss
  stands above about 27.1. v01's pooled rating is 17.92, a gap of about 9 points. The boss's exact score
  needs an IDE game against it (`gameResult.agents[].score`); that is left for later.
  Snapshot: `docs/data/leaderboard-bronze-2026-10-30.json`.
- Local games are cheap. 1,000 in-process games take about 9 s; against a process opponent (3 threads,
  200 ms) 120 games take about 14 s.
- Every bot is deterministic: our bots run with SEED=1, and `Boss.java` has no Random. A rerun on the
  same seeds repeats the same games and adds no evidence.

## Roles

- **Candidate**: `current` with its flag on. Unrelated flags are off.
- **Control**: the version the candidate would replace, which is the local champion (`docs/STATUS.md`).
- **Local champion**: the last version that passed P2. Its configuration becomes the `current` defaults,
  and the next candidates are screened against it.
- **Selected version**: the arena's (P1; `docs/STATUS.md`).

## Opponents and proxy validation PV1-PV7

| Spec | Role | What it is |
| --- | --- | --- |
| the control | G1, direct | the version the candidate would replace |
| `boss` | G2, floor | the referee repository's Default AI (`refs/referee-csj/config/level4/Boss.java`, csj/code-royale@349924a): one knight barracks, mines to income 10, then towers, no evasion. v01 wins 95 % of games against it. It is not a model of the live boss "Princess Boss", which stands above about 27.1 |
| `old` | G3, stronger reference | the code of the replaced entry 3315948 (long-run 19.64 in Bronze), which the user keeps from the IDE at `refs/old-3315948/Player.java` (gitignored). It is compiled into `build/opponents/old` and runs as a process. It is not part of our bot. Pending: the code is not in place yet |
| `field` | G4, the field's balance (since 2026-11-03, PV2) | `cr.bot.field.FieldBot` (in-process, `field?K=v`): a greedy ladder with the arena field's balance — a mine first, 3 mines upgraded to income 8, 4 towers at 600, v06's defence, 17 knight waves; giants optional and off. Its play is not our ladder (income 7 against 3, 4 towers at 600 against 6 at 700). S 0.255 against v06, 0.735 against v03, 60/60 against `boss` (`docs/data/exp-2026-11-03-field-opponent/`). Not the arena's strong players, who beat v06 |
| `rival` | G5 from 2026-11-06 (PV4) to 2026-11-14 (PV6), the strongest Silver players' build; kept as a spec for the earlier reports | the rival R0: `FieldBot` with `FieldParams.RIVAL` = `KITE=1,MINES_FIRST=2,TOWER_HP=700,GIANTS=1,GIANT_TURN=80,GIANTS_MAX=2` (in-process, `rival?K=v`): two mines first, income 5, 13 knight and 2 giant trainings, v08's kiting. v09 scores 0.703 against it (`field` 0.93); the versions v05-v09 score 0.27, 0.37, 0.41, 0.65, 0.70 (`docs/data/exp-2026-11-06-rival/`). Far weaker than the strongest Silver players, who score 70 % against v08 |
| `rival1` | G5, the Gold field's midgame pressure (since 2026-11-14, PV6) | the rival R1: `FieldBot` with `FieldParams.RIVAL1` = R0's parameters + `BARRACKS_FORWARD=35` (in-process, `rival1?K=v`): the knight barracks on the free site nearest the point 35 % of the way from its corner to the enemy's, so its waves come from 954 away (R0 1,209; the Gold field 984). v15 scores 0.587 against it (0.873 against R0); v11-v15 score 0.362, 0.403, 0.502, 0.539, 0.587, every paired step off zero. Its pressure is Gold's median field (3.77 HP a release, 7.4 HP on turns 50-199; v15's own Gold games 4.20 and 8.9 in uploads 1-2, 6.79 and 13.4 in upload 3), its first wave, economy and line the Gold field's (`docs/data/exp-2026-11-13-rival-forward/`) |
| the recorded Gold field (`cgCounter`) | G6, the real field's early waves (since 2026-11-15, PV7) | the arena replay proxy (`cr.referee.Counter`, `docs/data/study-2026-11-14-replay-proxy/`). The candidate and the control play our seat of the selected version's recorded Gold games against the opponents' recorded lines, on the turns `cgValidate` matched. The opponents' knights chase our queen and their towers fire by the rules. Judged on turns 0-49 (H = 50). It cannot judge the deaths, the economy after turn ~75, the giants, the offence or players' reactions |

Process opponents run with `-Pthreads=3 -PturnMs=200`, which avoids timeouts from CPU contention.

**PV1** (2026-10-30). Script and output: `docs/data/pv1-2026-10-30/pv1.py` and `pv1.txt`.
- Arena, v01's 180 placement games:
  - Opponents built knight barracks in 96 % of games, archer barracks in 17 %, giant barracks in 12 %
    (archer or giant: 24 %), towers in 92 % and mines in 94 %.
  - v01 won 54 % of the 129 games against knight-only opponents.
  - Games lasted 110.4 turns on average (median 86.5), and 13 % reached the 250-turn limit.
- Local:
  - v01 against `boss`: 81.8 turns, none at the limit (60 maps).
  - The near-mirror `current?MAX_TOWERS=3` against v01: 151.7 turns, 11 % at the limit (500 maps). In 439
    of its 500 maps each bot won one game, so the seat decides most maps there.
- Both local opponents play knights only, so the arena's archer and giant players are not represented.
- Calibration with `old`: from the arena ratings v01 should score about 0.22 against it (17.92 against
  19.64 at the logistic scale 1.33). If the local score differs by more than 0.10, local play and the arena
  order this pair differently, and P2 is reviewed before the next decision.
- PV1 lapses on a league change, when a proxy changes, or when P1 rolls back a candidate that passed P2.
  Until it is renewed, candidates are developed but not promoted.

**PV2** (2026-11-03, the user's decision): PV1's opponents plus `field` as a fourth gate. The proxy set
changed, so PV1's fingerprints are kept and `field`'s added (`docs/data/exp-2026-11-03-field-opponent/`):
- `field` holds the field's economy and tower balance (income 7 with 3 mines at turn 100 against the
  opponents who beat v06 at 8 with 3; 4 towers at 2,344 HP against their 1,676; 17 waves against 12) and
  plays knights only, like 33 of the 37 arena opponents who killed v05's queen.
- Our flags against `field` on 200 maps (seeds 11000-11199): the defaults 0.726; INCOME_LATE 6/8
  0.635/0.608; TOWER_HP=500 0.654; MAX_TOWERS=4 0.666; THREAT_TOWERS_NEAR=0 0.632; MINES_FIRST=3 0.759.
  The gate's purpose: a candidate must not lose against the field's balance what it wins against the mirror.
- The arena's strong players (kiting, the timing of waves) are still not represented; v06 beats `field`
  three games in four while they beat v06.
- PV2 lapses as PV1 does.

**PV3** (2026-11-05, Silver, the user's decision on the proposal of `docs/data/study-2026-11-05-silver/`).
PV1/PV2 lapsed with the promotion to Silver on 2026-11-03. The study compared v08's 250 Silver placement
games with local series of v08 against each opponent; PV3 renews the validation for Silver.
- **The maps.** The queens' starting HP is `MapGen`'s first draw (`Random(seed).nextInt(16) * 5 + 25`).
  - Consecutive seeds barely move that draw: every block of the old pools played 4-6 of the 16 values,
    and some development blocks one or two. CG plays all 16 evenly (median 65).
  - The starting HP changes the games: v08 against `field` reaches turn 250 in 21 % of the games at 35 HP
    and in 58 % at CG's spread.
  - Since PV3 a block's maps are strided, seedBase + 397 k. Stride 397 covers all 16 values in every block,
    and the other map features (sites, gold, mine sizes, radii) do not depend on it.
  - The consecutive pools are closed; their verdicts stand.
- **What the panel represents in Silver** (v08's local series at CG's HP spread against the Silver games;
  the table is in the study's `silver.txt`, section 6):
  - The first contact with enemy knights: turn 19-24 locally with one own tower, 23-28 in Silver. Every
    opponent represents it.
  - The mirror: close HP races, which it over-weights. It reaches the limit in 90 % of the games (Silver
    48 %), and 70 % of those are decided by 10 HP or less (Silver 33 %).
  - `field`: the field's economy and its knight waves. It out-expands even the strongest Silver players
    (income 8 against 6) but never kites, and v08 beats it in 93 % of the games.
  - `boss`: a floor. Its games end by turn 50.
- **What the panel does not represent:**
  - giants: 25 % of the Silver games and 65 % of the strongest four players' games; v08's rating against
    giant players is about 2 points lower, p 0.03; `field?GIANTS=1` loses 94 % against v08;
  - the late pressure of strong economies (waves 10-13 against our 6-7).

  A candidate whose effect depends on these is judged by the arena (P1), and its record says so.
- **Calibration** with `old` (PV1) is still pending, and G3 is skipped until its code is in place.
- PV3 lapses as PV1 does.

**PV4** (2026-11-06, the user's decision on the proposal of `docs/data/exp-2026-11-06-rival/`): the rival R0
joins the panel as gate G5.
- **Built for** the play PV3 left unrepresented: the strongest four Silver players of v08's placements. They
  open with two mines, hold income 6, train 11 knight waves and a giant or two (giants in 36 of 55 games), and
  score 70 % against v08.
- **R0** is the `field` ladder with v08's kiting, two mines first, top-ups to 700 and at most two giants from
  turn 80. Other balances of the same ladder plateau near v09 0.70 against them, so R0 is the closest the
  ladder gets.
- **The check:** against R0 the versions v05-v09 score 0.269, 0.372, 0.412, 0.651, 0.703. The steps (in logits
  +0.48, +0.17, +0.98) come in the Bronze arena's order: v06 +0.85, v07 −0.71, v08 +2.46 on the placement means.
  P2's direct matches had put v07's step first. Three steps are a small sample.
- **Not represented**, beside PV3's list:
  - the strongest players' strength: R0 scores 29 % against v09, they score 70 % against v08;
  - their low kiting: 14 % MOVE under knights against R0's 66 %;
  - the share of games decided before the limit: R0 goes to the limit in 74 % of the games, they in 44 %.
- PV4 lapses as PV1 does.

**PV5** (2026-11-07, Gold, the user's decision on the proposal of `docs/data/study-2026-11-07-gold/`).
- **Why it was needed.** CG promoted v11 to Gold on 2026-11-07, and PV3 and PV4 lapsed with the league change.
- **The evidence.** The study compares v11's 180 Gold placement games with local profiles of v11 against each opponent
  (seeds 1 + 397 k):
  - 44 of the 69 losses are HP races at turn 250, decided mostly at the enemy's first wave (turn 24-25);
  - 59 % of the games reach the limit, giants come in 17 %, and v11 scores its logistic expectation in every opponent
    group.
- **The panel and the gates stay as they are** (G0-G5, the seed pools of PV3). What each opponent stands for in Gold:
  - the mirror: the first wave as Gold meets it (turn 24, one own tower) and the HP races, Gold's main loss mode, which
    it over-weights (91 % of games at the limit against 59 %);
  - `field`: Gold's game length (60 % at the limit) with a stronger economy than Gold's and no kiting;
  - `rival`: giants, in 85 % of its games against Gold's 17 %; the late pressure of the strongest players;
  - `boss`: a floor; its games end early.
- **Not represented:**
  - the share of HP races decided by a few HP: half the lost Gold races end within 10 HP, while the mirror's are closer
    still;
  - Gold's mix of opponents of very different strength, from 11.88 to 24.99;
  - the Gold field's midgame pressure (found 2026-11-09 on v13's games: the field's barracks stand nearer our queen than
    the local opponents', and its waves hurt two to seven times more; `docs/data/study-2026-11-09-v13-gold/`, section 8,
    with the proposal of a rival whose barracks stand forward; represented since 2026-11-14 by PV6's R1, below).
- **Not decided by PV5:** Gold's noise margin for P1. The user chose Bronze's 2.46 on 2026-11-07 (Gold's own M is
  2.97 on 1 df; `docs/arena-uploads.md`, Gold noise margin).
- PV5 lapses as PV1 does.

**PV6** (2026-11-14, the user's decision "Да, вместо R0" on the proposal of 2026-11-13,
`docs/data/exp-2026-11-13-rival-forward/`): the rival R1 = `rival1` (`FieldParams.RIVAL1`: R0 with its knight barracks
on the free site nearest the point 35 % of the way to the enemy's corner) in R0's place as gate G5; `rival` stays a spec
for the earlier reports. The alternative, R1 beside R0 as G6 at one more 2000-map series per candidate, was not taken.
- **Built for** what PV5 lists as unrepresented: the Gold field's midgame pressure. Its releases come from 954 away (R0
  1,209; Gold 984-991), 58 % from below 1,000 (Gold 51-52 %); a release costs v15 3.77 HP and turns 50-199 cost her 7.4
  HP (v15's own Gold games: 4.20 and 8.9 in uploads 1-2, 6.79 and 13.4 in upload 3; R0: 1.40 and 2.9); the first wave
  8.2 HP (the arena 8.0-8.3); its economy and line are the Gold field's (income 5.1 / 6.0 at turns 100 / 150, 7.8 mines,
  3.6 towers at 596 HP at turn 100).
- **The check:** v11-v15 score 0.362, 0.403, 0.502, 0.539, 0.587 against it, every paired step off zero (+0.041, +0.099,
  +0.037, +0.048); against R0 they score 0.757, 0.761, 0.828, 0.849, 0.873, and R0 cannot tell v11 from v12 (the
  arena's largest step), nor v13 from v14 or v14 from v15. v15 scores 0.587 against R1 (0.873 against R0, 0.985
  against `field`).
- **Not represented:** the strong field's pressure (upload 3's 0.74 HP a contact turn against 0.31); the arena's step
  sizes (the first-wave anchor's gain at a fifth of its arena size, as with every local opponent); giants in 85 % of its
  games (R0's; Gold 17 %); far releases (9 % from 1,200 or more; Gold 21 %).
- The experiment's bar, written before the runs with v13's arena numbers (4 HP a release, 8 HP on turns 50-199), was
  missed by 0.2 and 0.6 HP; against v15's own games the arm is within 17 %.
- PV6 lapses as PV1 does.

**PV7** (2026-11-15, the user's decision "Да, оформи PV7" on the proposal of `docs/data/study-2026-11-14-v17-kiting/`,
section 6): the arena replay proxy joins P2 as gate G6. The record and the retro check: `docs/data/pv7-2026-11-15/`.
- **Built for** what no opponent of the panel ranks: the HP our queen loses to the real Gold field's knights in the first
  50 turns. The arena prices it highest (−0.27 rating points an HP at equal opponent rating), and the panel misjudged it:
  v12's step was +0.004 against R0 and +3.48 on the arena (`docs/data/study-2026-11-14-next-step/`).
- **The checks:**
  - backward, on the Gold steps v11 → v16 (1,368 scripts; `docs/data/study-2026-11-14-replay-proxy/`):
    - every version repeats its own record (V1);
    - the opponent's script diverges before turn 50 in 5-11 % of the runs (V2);
    - v12 − v11 is −5.03 HP on turns 0-49, where the arena's first wave went 11.4 → 6.9 (V3);
    - the null steps lie within ±0.15 (V4);
    - the five steps correlate −0.92 with the arena's;
  - forward, on v17 (predicted before its upload, measured after; `docs/data/study-2026-11-14-v17-kiting/`):
    - on local games whose true step is known, every estimate the proxy makes reproduces it to 0.02 HP on turns 0-49;
    - v17's raw arena step, −0.99 (−2.43..+0.42), holds the prediction, though the placement level does not resolve it;
    - the rating moved about as predicted (+1.2 against +1.00 ± 0.59 and +1.39);
  - the retro check of the rule, with its limits fixed before the run: G6 passes all six Gold steps v12-v17 and the
    forward check agrees with each. The expected points follow the arena's steps (Pearson 0.96, RMS 0.43 points), but the
    points an HP were fitted on these same steps. G6 fails v17 with its kiting rollout off, which plays as v16 (+2.02 HP;
    the arena put v16 1.00 below v17).
- **The measure:** all the selected version's Gold games in the current league (v18 since 2026-11-16: 284 scripts, the
  referee's removals left out; v17 before it: 269).
  - When the control is the selected version, its runs repeat the record (V1, checked by the tool), so the step is the
    half-real one that was exact locally.
  - The older Gold scripts are context.
  - Arms are compared and chosen on the older scripts. The selected version's games are read once a candidate is chosen,
    for G6.
  - Every candidate reads the same games until the next selection: they are a guard's data, not a holdout.
- **The margin**, 0.5 HP on the mean step on turns 0-49, mirrors the `KITE_SIM` bar's smallest gain. At the Gold steps'
  0.67 points an HP it is about a third of a rating point, a seventh of M.
  - On about 270 scripts the step's standard error was at most 0.3 HP for v13-v17 (0.65 for v12's large step). At 0.3, a
    candidate with no effect before turn 50 passes about 19 times in 20, and one that loses a whole HP fails about as often.
  - The cover tripwire (2 points) is the `KITE_SIM` experiment's bar 5 against kiting away from the towers (the v07
    failure).
- **The forward check** follows each upload of a candidate that passed G6: the same comparison on the candidate's own Gold
  games, the recorded candidate less the proxy's control.
  - It agrees when its 95 % interval on turns 0-49 overlaps G6's. Otherwise PV7 is reviewed before the next decision.
  - v17 agrees: −2.02 (−2.59..−1.46) on its own games against G6's −1.35 (−1.94..−0.77).
- **Not represented:** the deaths; the economy after turn ~75; the giants (first at turn 80-99); the offence (the
  opponent's queen follows her record); players' reactions to a new play; the proxy's scale (one forward step, v17).
- **Candidates that change the opponent's early game.** If the opponent's script diverges before turn 50 in 20 % of the
  scripts or more (V2's bar), G6 is not read. The panel and the arena then judge the candidate, as with PV3's
  unrepresented play, and its record says so.
- **G6 is a guard,** not an estimate of the arena step to act on alone. Its expected points are recorded beside the
  upload recommendation as context; the recommendation stays S ≥ 0.60.
- PV7 lapses as PV1 does. When P1 selects a new version, G6 moves to that version's Gold games.

**The freeze and the final evaluation since 2026-11-14 (the user's decision, after v16's freeze took 43 minutes):**
- the final evaluation runs only when several arms were screened on one block (the screen's S is otherwise the
  evaluation and gives the upload recommendation); the replication rule above stays;
- a freeze is one command, `tools/freeze.py` (the copy, the snapshot, the factory and lists, the version-chain tests,
  the targeted tests, the identity on 100 maps, `submit`, a 30-map `procCheck` against one opponent, `playsAs`, the
  kept copy, a DEVLOG entry and STATUS lines, the commit after a clean export rebuilt the artifact, the fast-forward
  of master); the full test suite runs once, in the main checkout after the merge, without holding the paste;
- at a freeze the records are the DEVLOG entry and STATUS; BOTS' version row and the architecture page follow when
  the version is selected by P1 (`.ai/project.md`, the records row).

## Seeds

The map is `MapGen.generate(seed)`: `java.util.Random(seed)`, validated against CG maps. Each map is
played twice with the seats swapped, by fresh bots. The ledger `docs/data/seed-ledger.json` records each
block's use; a used block becomes development data. Since PV3 (2026-11-05) a block's maps are seedBase +
397 k (`./gradlew bench -PseedStride=397`), so that every block plays all 16 starting HPs as CG does.

| Pool | Seeds | Use |
| --- | --- | --- |
| development | every seed below 200000, the blocks used so far, the fixtures; strided series 1 + 397 k (k < 500) cover all starting HPs | free reuse, exploratory evidence |
| screen (PV3) | block k: 1000000000 + 1000000 k + 397 i, i < 2000 | one fresh block per candidate: in-process series play all 2000 maps, process opponents the first 500 (the same base and stride) |
| final evaluation (PV3) | block k: 2000000000 + 1000000 k + 397 i, i < 2000 | once per upload candidate whose screen block judged several arms (since 2026-11-14; otherwise the screen is the evaluation) |
| screen, evaluation (closed by PV3) | 200000 + 2000 k .. + 1999 and 400000 + 2000 k .. + 1999 | none: consecutive seeds; the verdicts on them stand |

## Metric

- **Map score**: botA's mean over the map's two games (win 1, draw 1/2, loss 0).
- **S** (direct): the candidate's mean map score against the control. The 95 % interval is
  S ± 1.96 SD / √maps, with maps as the samples, as the bench prints it.
- **Δ** (common opponent): the mean over maps of the candidate's map score minus the control's, both
  against the same opponent on the same maps, with the interval over maps.
- Context only: at the arena's logistic scale, S corresponds to about 1.33 · ln(S / (1 − S)) rating points
  against the control (S = 0.55: +0.27, S = 0.60: +0.54). A head-to-head score is not the field.

## Gates for a strategy candidate

| Gate | Rule |
| --- | --- |
| G0 | The candidate has no error, timeout, slow turn or extra line in any series |
| G1 | Direct, the 2000 maps of a fresh screen block: the lower 95 % bound of S is above 0.50 |
| G2 | `boss`, 500 maps of the block: Δ ≥ −2 pp |
| G3 | `old` (once present), 500 maps of the block: Δ ≥ −2 pp. Until then G3 is skipped, and the record says so |
| G4 | `field` (in-process), the 2000 maps of the block: Δ ≥ −2 pp (since 2026-11-03, PV2) |
| G5 | `rival1` (in-process), the 2000 maps of the block: Δ ≥ −2 pp (since 2026-11-14, PV6; `rival`, R0, from 2026-11-06 to 2026-11-14, PV4) |
| G6 | The replay proxy (`cgCounter`, then `tools/proxy_pair.py gate`) on the selected version's Gold games, paired by script (since 2026-11-15, PV7). Two conditions: the candidate's HP lost to knights on turns 0-49 is at most 0.5 above the control's (the mean over scripts); its share of contact turns on turns 0-99 inside an own tower's range is at most 2 points below the control's. G6 is not read when the opponent's script diverges before turn 50 in 20 % of the scripts or more; the record then says so |

- **Replication** is needed only when several arms were screened on one block: the chosen arm repeats
  G0-G4 on a new screen block. G6 reads the arena's games, not a block, and is not repeated.
- A candidate that passes becomes the local champion.
- **Upload recommendation**: when the local champion passes G0-G6 against the selected version with S ≥ 0.60: on
  a fresh final-evaluation block when several arms were screened on one block, otherwise on the screen itself
  (2026-11-14, the user's decision: v12-v16's evaluations repeated their screens within 0.01, and a single arm on
  the screen block carries no selection bias). G6's expected points stand beside it as context (PV7). The user decides
  whether to upload. The upload then follows the artifact checks and P1, and after the placements the forward check
  (PV7).

## Targeted fix

A targeted fix is a change whose games differ from the control's mirror (the control against itself on
the same maps) on fewer than 10 % of the block's maps. It needs:
- a regression test of its mechanism;
- G0;
- S ≥ 0.500 as a point estimate, with no interval requirement;
- Δ ≥ −1 pp against `boss`;
- G6, as for a strategy candidate (since 2026-11-15, PV7).

It joins the local champion and needs no upload of its own.

On 2026-11-06 the user did not adopt a change that passed these gates by the letter. The archers against giants
(`docs/data/exp-2026-11-06-giants/`) changed no map against the mirror, but 1,740 of 2,000 against R0, with no gain
there.

## Draws, failures, sample size

- A draw counts 1/2 and is reported. The simulator scores a tie as a draw; CG's tie-break is unresolved
  (it ranked player 0 first in the 2 known games).
- Any failure of the candidate fails G0, whatever the score.
- If the opponent or the control fails in a game (an error, a timeout or extra lines), the map is dropped
  from both arms. More than 1 % of the maps dropped makes the series invalid; it is then rerun with fewer
  threads or a larger turnMs.
- Series sizes are fixed: no early stop, no extension. In-process series run with `-Pthreads=8
  -PturnMs=50`.

## Records

- Raw reports go to `replays/bench/<experiment>/` (gitignored, reproducible from the commit and the seeds).
  A report holds every game, the specs with their full effective configuration (`BotFactory.describe`:
  parameters, or a program's source sha256), the commit with its status, the sha256 of the tracked diff
  and of each untracked file, the threads, turnMs and the Java version.
- Summaries go to `docs/data/exp-<date>-<name>/`: the `bench_pair.py` outputs (`--out`), with the
  experiment's commands.
- G6's csv goes to `replays/bench/<experiment>/` (gitignored, reproducible from the commit and the replays), its summary
  to the experiment's folder as `g6.json`. The forward check after the upload writes `forward.json` beside it, and the
  upload's records cite it.
- Each experiment gets a DEVLOG entry with the hypothesis, the arms, the gates and the verdict, and its
  blocks are entered in the ledger.

## Commands

For a candidate `current?FLAG=1` against the control v10 on PV3 screen block 0 (seedBase 1000000000,
stride 397; block k starts at 1000000000 + 1000000 k):

```
./gradlew bench "-Pbot1=current?FLAG=1" -Pbot2=v10 -Pmaps=2000 -Pthreads=8 -PseedBase=1000000000 -PseedStride=397 -Pout=replays/bench/<exp>/direct.json
./gradlew bench -Pbot1=v10 -Pbot2=v10 -Pmaps=2000 -Pthreads=8 -PseedBase=1000000000 -PseedStride=397 -Pout=replays/bench/<exp>/mirror.json
python -I tools/bench_pair.py direct replays/bench/<exp>/direct.json --mirror replays/bench/<exp>/mirror.json --min-lower 0.5 --out docs/data/<exp>/g1.json
./gradlew bench "-Pbot1=current?FLAG=1" -Pbot2=boss -Pmaps=500 -Pthreads=3 -PturnMs=200 -PseedBase=1000000000 -PseedStride=397 -Pout=replays/bench/<exp>/boss-cand.json
./gradlew bench -Pbot1=v10 -Pbot2=boss -Pmaps=500 -Pthreads=3 -PturnMs=200 -PseedBase=1000000000 -PseedStride=397 -Pout=replays/bench/<exp>/boss-ctrl.json
python -I tools/bench_pair.py common replays/bench/<exp>/boss-cand.json replays/bench/<exp>/boss-ctrl.json --min-delta -0.02 --out docs/data/<exp>/g2.json
./gradlew bench "-Pbot1=current?FLAG=1" -Pbot2=field -Pmaps=2000 -Pthreads=8 -PseedBase=1000000000 -PseedStride=397 -Pout=replays/bench/<exp>/field-cand.json
./gradlew bench -Pbot1=v10 -Pbot2=field -Pmaps=2000 -Pthreads=8 -PseedBase=1000000000 -PseedStride=397 -Pout=replays/bench/<exp>/field-ctrl.json
python -I tools/bench_pair.py common replays/bench/<exp>/field-cand.json replays/bench/<exp>/field-ctrl.json --min-delta -0.02 --out docs/data/<exp>/g4.json
./gradlew bench "-Pbot1=current?FLAG=1" -Pbot2=rival1 -Pmaps=2000 -Pthreads=8 -PseedBase=1000000000 -PseedStride=397 -Pout=replays/bench/<exp>/rival1-cand.json
./gradlew bench -Pbot1=v10 -Pbot2=rival1 -Pmaps=2000 -Pthreads=8 -PseedBase=1000000000 -PseedStride=397 -Pout=replays/bench/<exp>/rival1-ctrl.json
python -I tools/bench_pair.py common replays/bench/<exp>/rival1-cand.json replays/bench/<exp>/rival1-ctrl.json --min-delta -0.02 --out docs/data/<exp>/g5.json
```

`bench_pair.py` refuses to pair reports whose seeds differ in base, stride or count; a report written
before PV3 has no `seedStride` and reads as stride 1. G3 is run the same way with `-Pbot2=old`. For a targeted fix, use `direct ... --min-score 0.5
--max-changed 0.1` and `common ... --min-delta -0.01` against `boss`. `bench_pair.py` exits with 0 when
every gate passes, 1 when one fails, and 2 when the input or the series is invalid. Its tests run with the
other tools' tests: `python -B -I -m unittest discover -s tools/tests -p "test_*.py"`.

G6 for the same candidate, with v18 as the control and the selected version (since 2026-11-16; v17 from 2026-11-14).
Run it from the main checkout's root, since the replays are gitignored; from a worktree use `../../../replays/arena`.
Both bots on every Gold game of v11-v18 (1,943 scripts, the other versions' games as context) take about 60 s at 8
threads. With `current` as the candidate before any change the gate reads exactly 0 on v18's 284 scripts and no line
differs from the record (checked 2026-11-16):

```
./gradlew cgCounter -Pout=replays/bench/<exp>/proxy.csv "-Pbots=v18,current?FLAG=1" -Pthreads=8 "-Preplays=replays/arena/v18/gold replays/arena/v11/gold replays/arena/v12/gold replays/arena/v13/gold replays/arena/v14/gold replays/arena/v15/gold replays/arena/v16/gold replays/arena/v17/gold"
python -I tools/proxy_pair.py gate replays/bench/<exp>/proxy.csv "--candidate=current?FLAG=1" --control v18 --measure v18 --out docs/data/<exp>/g6.json
```

The forward check, after the candidate's upload as v19 and its placements (v18's own: `docs/data/exp-2026-11-15-wave-lead/arena.sh`):

```
./gradlew cgCounter -Pout=replays/bench/<exp>/forward.csv -Pbots=v18,v19 -Pthreads=8 "-Preplays=replays/arena/v19/gold"
python -I tools/proxy_pair.py forward replays/bench/<exp>/forward.csv --candidate v19 --control v18 --g6 docs/data/<exp>/g6.json --out docs/data/<exp>/forward.json
```

- A spec with several parameters joins them with `;` in `-Pbots` (`current?K=v;K2=v`); `proxy_pair.py` reads a `,` in
  `--candidate` or `--control` as `;`.
- `proxy_pair.py` exits with:
  - 0 when G6 passes (forward: agrees);
  - 1 when it fails (forward: contradicts);
  - 2 when the input is invalid; a bot named as the measured version that does not repeat its record is a proxy defect;
  - 3 when G6 is not read.
- Its tests are `tools/tests/test_proxy_pair.py`.

## Local results against the arena

Each uploaded candidate is listed here: its local S against the selected version and its P1 outcome. Since PV7
(2026-11-15) a row also gives G6's reading and the forward check.

| Candidate | Local S vs selected (block) | P1 outcome |
| --- | --- | --- |
| v05 (MINES_FIRST=2, two mines before the barracks) | 0.7556 (CI 0.7401-0.7712) against v04, evaluation block 3 (406000-407999); the 0.60 recommendation met | uploads 1 and 2 (2026-11-03): 23.93 and 26.47, mean 25.20 against `route`'s 22.50 (+2.70, M 2.77); pooled rating 24.90 ± 0.37 against 22.05 ± 0.35 (+2.86 ± 0.51). P1: not clearly worse, selected 2026-11-03. Upload 3 (25.77) joined the baseline: mean 25.39 (3), M 2.61. The arena agrees with the local direction (+1.7 head-to-head predicted) and exceeds its size |
| `route` (ROUTE=1, the queen's walk planner) | 0.5856 (CI 0.5701-0.6011) against v03, evaluation block 2 (404000-405999); below the 0.60 recommendation, uploaded by the user's decision | uploads 1 and 2 (2026-11-01/02): 22.89 and 22.10, mean 22.50 against v03's 22.43 (+0.07, M 2.61); pooled rating 22.01 ± 0.33 against 22.39 ± 0.28 (−0.38 ± 0.43). P1: not clearly worse, selected 2026-11-02 and frozen as v04 (`docs/arena-uploads.md`). The local +0.46 rating points head-to-head are inside the arena noise, so the arena neither confirms nor contradicts the local result |
| v03 (early towers) | 0.8146 (CI 0.8015-0.8278) against v02, evaluation block 1 (402000-403999) | +4.15 over v02 (P1 means of two uploads, `docs/arena-uploads.md`): not clearly worse, v03 selected (2026-10-30). The arena agrees with the local direction |
| v02 (UNSTICK) | 0.5032 (CI 0.5005-0.5060) against v01, evaluation block 0 (400000-401999) | +0.05 over v01 (P1 means, `docs/arena-uploads.md`): not clearly worse, v02 selected (2026-10-30). v02 played as v01 in 58 and 56 of 60 games, so the arena saw no effect either way |
| army candidate (`BARRACKS=2,BARRACKS_AFTER_TOWERS=4,TRAIN_SYNC=1,MAX_TOWERS=6`) | 0.5480 (CI 0.5327-0.5633) against v05, evaluation block 4 (408000-409999); the 0.60 recommendation not met (`docs/data/exp-2026-11-03-army/`) | deferred by the user, no upload; folded into the safety candidate |
| v06 (`THREAT_TOWERS_NEAR=2,THREAT_RADIUS=500` with the army flags) | 0.6519 (CI 0.6356-0.6682) against v05, evaluation block 5 (410000-411999); the 0.60 recommendation met (`docs/data/exp-2026-11-03-safety/`) | uploads 1 and 2 (2026-11-03): 27.09 and 25.39, mean 26.24 against v05's 25.39 (+0.85, M 2.59); pooled rating 25.75 ± 0.46 against 25.06 ± 0.35 (+0.69 ± 0.58). P1: not clearly worse, selected 2026-11-03. The arena agrees with the local direction (+1.1 head-to-head predicted) |
| v07 (`KITE=1`, kiting under knights) | 0.6803 (CI 0.6641-0.6964) against v06, evaluation block 6 (412000-413999), +3.5 pp against `field` (G4); the 0.60 recommendation met (`docs/data/exp-2026-11-03-kite/`) | uploads 1 and 2 (2026-11-03): 26.42 and 24.64, mean 25.53 against v06's 26.24 (−0.71, M 2.58); pooled rating 25.34 ± 0.43 against 25.76 ± 0.46 (−0.41 ± 0.63). P1: not clearly worse, selected 2026-11-03. **The arena does not show the local gain**: the first disagreement of this size between P2 and P1 |
| v08 (`KITE=2,KITE_PULL=100`, kiting bound to the towers) | 0.6670 (CI 0.6522-0.6818) against v07, evaluation block 7 (414000-415999), +14.8 pp against `field` (G4); the 0.60 recommendation met (`docs/data/exp-2026-11-03-kite2/`) | uploads 1 and 2 (2026-11-03): 27.85 and 28.13, mean 27.99 against v07's 25.53 (+2.46, M 2.46); pooled rating 27.59 ± 0.50 against 25.42 ± 0.46 (+2.17 ± 0.68). P1: not clearly worse, selected 2026-11-03; 4 of 8 against the boss, `eligibleForPromotion` true. The arena confirms the local direction and size |
| v10 (`BARRACKS_FORWARD=50`, the second knight barracks at the centre, over v09's late hold) | 0.5764 (CI 0.5626-0.5902) against v08, PV3 evaluation block 0 (2000000000 + 397 i), +8.43 pp against `rival`, +1.49 pp against `field`; below the 0.60 recommendation, uploaded as an exception by the user's decision | uploads 1 and 2 (2026-11-07): 19.38 and 21.33, mean 20.35 against v08's Silver mean 20.55 (−0.20, M 2.46); performance 20.56 ± 0.65 against 20.64 ± 0.50 (−0.08 ± 0.82). P1: not clearly worse, selected 2026-11-07; 4 of 4 against the boss, `eligibleForPromotion` false. The arena neither confirms nor refutes the local +1.0, which is inside its noise |
| v11 (`SAFE_LADDER=1`, no ladder walks into the enemy base; a targeted fix over v10) | 0.5030 (CI 0.5000-0.5060) against v10, PV3 screen block 4 (1004000000 + 397 i), 148 of 2000 maps changed against the mirror; a targeted fix has no final evaluation; uploaded as an exception by the user's decision | uploads 1 and 2 (2026-11-07): 20.80 and 21.74, mean 21.27 against v10's Silver mean 20.35 (+0.92, M 2.46); performance 22.02 ± 0.77 against 21.04 ± 0.77 (+0.98 ± 1.09). P1: not clearly worse, selected 2026-11-07; upload 2 ranked 1/200 and was promoted to Gold. Its queen lost 0.6 HP a game to enemy towers, against v10's 5.1: the fix acts on the arena, where the local panel barely shows it. In Gold: uploads 3 (CG's promotion) and 4, 18.13 and 16.03 (ranks 119 and 256 of 351), mean 17.08, v11's Gold baseline |
| v12 (`WAVE_ANCHOR=50,WAVE_UNTIL=30`, the ladder's tower targets kept back in the first wave) | 0.5716 (CI 0.5587-0.5845) against v11, PV3 evaluation block 1 (2001000000 + 397 i); the screen on block 5: 0.5654; field −1.23 pp, rival +1.63 pp; below the 0.60 recommendation, uploaded as an exception by the user's decision | uploads 1 and 2 (2026-11-07, Gold): 19.64 and 21.07, mean 20.36 against v11's Gold mean 17.08 (+3.28, M 2.46); performance 20.38 ± 0.48 against 16.89 ± 0.49 (+3.48 ± 0.69). P1: not clearly worse, selected 2026-11-07. On the arena the first wave is met 287 from the back edge (v11 411) and costs 6.9 HP (v11 11.4): the rule acts as locally. The panel undervalued it: S 0.57 for +3.3 points. A third Gold upload, the paste by mistake of 2026-11-10, scored 20.88 (the mean of three 20.53) |
| v13 (`LADDER_CLEAR=500`, no ladder walk while an enemy knight is within 500 after the first-wave window) | 0.5958 (CI 0.5819-0.6096) against v12, PV3 evaluation block 2 (2002000000 + 397 i); the screen on block 6: 0.5960; field +4.34 pp, rival +6.61 pp, boss 0; G0 by a quiet repeat of the field series (5 slow turns at 8 threads, none at 2 threads, the same games); below the 0.60 recommendation by 0.004 (`docs/data/exp-2026-11-09-meet-waves/`) | uploads 1 and 2 (2026-11-09, Gold, an exception): 21.95 and 21.65, mean 21.80 against v12's Gold mean 20.36 (+1.44, M 2.46); performance 21.75 ± 0.43 against 20.27 ± 0.45 (+1.48 ± 0.62). P1: not clearly worse, selected 2026-11-09. The panel's S 0.596 turned into +1.4 points (v12's 0.572 into +3.3) |
| v14 (`HOLD_OVERLAP=300,IDLE_OVERLAP=1`, the hold and the flight on the spot the most own towers cover within five steps, the idle queen at the best-covered tower) | 0.5533 (CI 0.5404-0.5661) against v13, PV3 evaluation block 3 (2003000000 + 397 i); the screen on block 7: 0.5473; field +1.51 pp, rival +2.45 pp, boss 0 on 499 maps; no failure of v14; below the 0.60 recommendation (`docs/data/exp-2026-11-10-overlap/`) | uploads 1 and 2 (2026-11-10, Gold, an exception): 23.11 and 22.10, mean 22.61 against v13's Gold mean 21.80 (+0.81, M 2.46); performance 22.34 ± 0.51 against 21.84 ± 0.48 (+0.50 ± 0.69). P1: not clearly worse, selected 2026-11-10. The panel's S 0.553 turned into +0.8 points (v13's 0.596 into +1.4, v12's 0.572 into +3.3): the direction agrees, the size is inside the arena's noise. On the arena the rule acts as locally: three or more own towers over the queen on 54 % of her contact turns against v13's 39 % (the mirror's profile 53 % → 66 %; `docs/data/study-2026-11-10-v14-cover/`). The paste of 02:23 that day was v12's file by mistake, v12 upload 3 |
| v15 (`SITE_NEAR=50`, the ladder's tower sites from the second tower on by the distance to the ladder's point plus half the distance to the second-nearest own tower) | 0.5510 (CI 0.5377-0.5643) against v14, PV3 evaluation block 4 (2004000000 + 397 i); the screen on block 8: 0.5425; field +0.39 pp, rival +2.51 pp, boss 0; G0 by quiet repeats of the direct and the field series (2 and 9 slow turns at 8 threads, none at 2 threads, the same games); below the 0.60 recommendation (`docs/data/exp-2026-11-10-tower-sites/`) | uploads 1 and 2 (2026-11-11, Gold, an exception): 21.87 and 21.05, mean 21.46 against v14's Gold mean 22.61 (−1.14, M 2.46); performance 21.31 ± 0.54 against 22.48 ± 0.54 (−1.17 ± 0.76). P1: not clearly worse, selected 2026-11-11. **The arena does not show the local gain**: the panel's S 0.551 turned into −1.1 points, inside the arena's noise and about 1.5 SE of the rating difference (v14's 0.553 into +0.8, v13's 0.596 into +1.4, v12's 0.572 into +3.3). v15 won 121 of its 180 games (v14 120) against a weaker field (opponents' medians 19.98 and 17.74 against 21.18 and 19.79). The second candidate, after v07 (−0.71), whose placement mean fell more than half a point below the version it replaced. **Upload 3 the same evening: 23.76**, the best of our Gold placements, against the strongest field met (opponents' median 22.61); on three placements the mean is 22.23, −0.38 against v14, and the performance 22.15 ± 0.43 against 22.41 ± 0.52 (−0.26 ± 0.68): the arena shows neither the gain nor a loss, and the one artifact's placements span 2.71 points. What the rule did on the arena is measured (`docs/data/study-2026-11-11-v15-sites/`): the sites and the ladder's pace are the local ones, the cover on contact turns and the HP did not move beyond noise |
| v16 (`DEAD_MINE=400,DEAD_CLEAR_HP=11`, the queen's dead turns spent on mines under cover while every knight within 500 is dying) | 0.5376 (CI 0.5260-0.5493) against v15, PV3 evaluation block 5 (2005000000 + 397 i); the screen on block 9: 0.5413; field +0.64 pp, rival1 +1.82 pp, boss 0; no failure of v16 in any series; below the 0.60 recommendation (`docs/data/exp-2026-11-14-dead-turns/`) | uploads 1, 2 and 3 (2026-11-14, Gold, an exception): 20.94, 22.07 and 21.98, mean 21.66 against v15's Gold mean 22.23 (−0.56, M 2.46); performance 21.82 ± 0.38 against 21.88 ± 0.38 (-0.06 ± 0.54). P1: not clearly worse, selected 2026-11-14 (on the first two placements: 21.51, −0.72; −0.20 ± 0.61). The panel's S 0.538 turned into −0.6 points, inside the arena's noise and a tenth of the rating difference's SE (v15's 0.551 into −0.4 on three placements, v14's 0.553 into +0.8, v13's 0.596 into +1.4, v12's 0.572 into +3.3): the arena shows neither the gain nor a loss. v16 won 161 of its 270 games (v15 175) against a field with half as many players below 17; no band of opponents differs by more than about one SE. The one artifact's placements span 1.13 points (v15's 2.71). What the rule did on the arena is measured (`docs/data/study-2026-11-14-v16-mines/`): the dead top-ups fall by a quarter, the late mines +0.26 a game and the income at turn 100 +0.30 (R1's local size, half the mirror's); the contact turns under four towers or more fall 5.4 points as the mirror alone predicted, the HP and the deaths rise inside their intervals |
| v17 (`KITE_SIM=3`, the kiting step chosen by a 3-turn rollout through `Rules` of the 8 headings best by v08's static score and standing still) | 0.5551 (CI 0.5412-0.5691) against v16, PV3 screen block 10 (1010000000 + 397 i), one arm on the block, so the screen is the evaluation; field +0.49 pp, rival1 +6.21 pp, boss +0.20 pp; G0 by repeats at 2 threads; the arena replay proxy −1.12 HP to knights on turns 0-49 and −1.79 on 0-99 against v16, read before the upload as about +1.2 rating points (an inference on the five Gold steps); below the 0.60 recommendation (`docs/data/exp-2026-11-14-kite-sim/`) | uploads 1, 2 and 3 (2026-11-14, Gold, an exception): 22.49, 22.84 and 23.84, mean 23.06 against v16's Gold mean 21.66 (+1.39, M 2.46); performance 22.89 ± 0.43 against 21.89 ± 0.41 (+1.00 ± 0.59). P1: not clearly worse, selected 2026-11-14 (on the first two placements: 22.66, +1.00; +0.65). The panel's S 0.555 turned into +1.4 points, the largest step since v13's +1.44 and the size the proxy had put on it, though one step does not validate the proxy's scale; the queen died in 13 % of the games (v16 19 %) and won 54 % against players rated 22 or more (v16 36 %). What the rule did on the arena (`docs/data/study-2026-11-14-v17-kiting/`): all of it on contact turns; the HP to knights on turns 0-49 −0.99 (−2.43..+0.42), consistent with the proxy's −1.12, the mirror's −0.69 and R1's −1.50 by the same probe, not resolved at the placement level; the deaths fall in every placement (p 0.05); on local games the proxy reproduces the true step to 0.02 HP; on the arena its step on v16's scripts matches its prediction, on v17's own it is larger, for a reason the study cannot tell |
| v18 (`WAVE_LEAD=2,WAVE_TOWER_HP=400,MINE_WAIT=30`, the second tower before the first wave: the only own tower's top-ups end from 400 HP when the visible knight wave's ETA to the next tower site is below the walk and the build plus 2 turns; the third mine waits for turn 30 and two towers) | 0.5627 (CI 0.5487-0.5768) against v17, PV3 screen block 11 (1011000000 + 397 i), one arm on the block, so the screen is the evaluation; field +0.04 pp, rival1 +2.76 pp (+1.39..+4.13), boss 0; G0 by repeats at 2 threads; **G6** on v17's 269 Gold scripts: −2.34 HP to knights on turns 0-49 (−2.97..−1.71) and −2.28 on 0-99, the cover unchanged, divergence 13.4 %, expected points +1.53 as context (+0.6..+0.8 at the game-wide price of an HP); below the 0.60 recommendation (`docs/data/exp-2026-11-15-wave-lead/`) | uploads 1, 2 and 3 (2026-11-16, Gold, an exception): 23.45, 24.05 and 23.50, mean 23.67 against v17's Gold mean 23.06 (+0.61, M 2.46); performance 23.77 ± 0.43 against 23.33 ± 0.44 (+0.44 ± 0.61, Gold's scale refitted at 3.31). P1: not clearly worse, selected 2026-11-16 (on the first two placements: 23.75, +0.69; +0.51). **The forward check agrees**: on v18's own 284 scripts the recorded v18 less the proxy's v17 is −1.95 HP (−2.56..−1.35) on turns 0-49, against G6's −2.34 (−2.97..−1.71); −1.68 on 0-99, +0.28 (−0.06..+0.61) on 50-99. The panel's S 0.563 and the proxy's −2.3 HP turned into +0.6 points on the placement means and +0.4 on performance: a third of the proxy's expected points and the size of the lower route, so the 0.67 points per HP of the Gold steps does not carry over to a lever that buys tempo with tower HP (one point; the interval reaches +1.7). What the rule did on the arena (`docs/data/exp-2026-11-15-wave-lead/arena.txt`): first contacts with one own tower 38.9 % → 9.8 % of the games, the second tower before the contact in 90 % against 60 %, the HP to knights on turns 0-49 7.09 → 4.54 (−2.56, −3.81..−1.35; every v18 placement below every v17 placement), turns 50-249 +0.85 (−2.51..+4.33), the summed tower HP at turn 100 −4 %, the deaths 13.3 → 9.1 %; v18 met a field 1.6 rating points stronger (60 % of its games against players rated 22 or more, v17 33 %) and won 173 where v17's rating expects 165 |
| v19 (`TRAIN_NEAR=1,THREAT_RADIUS=700`, the nearest barracks trains alone: once two own knight barracks stand, only the one nearest the enemy queen trains, on its own 80 gold; the defence rule's radius 700) | 0.6000 (CI 0.5877-0.6123) against v18, PV3 screen block 12 (1012000000 + 397 i), one arm on the block, so the screen is the evaluation; field +0.05 pp, rival1 +8.92 pp (+7.69..+10.16), boss 0; G0 by repeats at 2 threads; **G6** on v18's 284 Gold scripts: +0.15 HP to knights on turns 0-49 (−0.03..+0.32) against the limit +0.5, the cover unchanged, no divergence by turn 50, expected points +0.03: the rule acts after the proxy's horizon; the first Gold candidate at the 0.60 recommendation; on 2,000 development maps 0.6100 and rival1 +7.71 pp with no shrink on the 1,500 fresh ones (`docs/data/exp-2026-11-16-train-near/`) | uploads 1, 2 and 3 (2026-11-16, Gold, on P2's recommendation): 24.86, 25.55 and 24.86, each rank 3 of 348, mean 25.09 against v18's Gold mean 23.67 (+1.42, M 2.46); performance 25.12 ± 0.43 against 23.72 ± 0.42 (+1.39 ± 0.60, 2.3 SE; Gold's scale refitted at 3.22). P1: not clearly worse, selected 2026-11-16 (on the first two placements: 25.21, +1.54; +1.54). **The forward check agrees**: on v19's own 266 scripts the recorded v19 less the proxy's v18 is −0.01 HP (−0.21..+0.20) on turns 0-49, against G6's +0.15 (−0.03..+0.32). The panel's S 0.600 and rival1 +8.9 pp turned into +1.4 points, inside the study's +0.5..+1.5 from the HP flows against `rival1` and near its top: the first step whose local size and arena size agree without the proxy. What the rule did on the arena (`docs/data/exp-2026-11-16-train-near/arena.txt`, `arena-more.txt`): v18 would command otherwise in 203 of the 270 games, the first time at turn 102 (median); from turn 100 on a barracks-training takes 2.51 HP off the enemy queen against 1.83, from 826 away against 869; the lost races 30.9 % → 21.9 % of the games (−9.1 points, −16.2..−1.6); our queen's deaths 9.0 % → 15.6 % (+6.5, +1.1..+12.2), mostly the field's (22 of the 42 against two players it met 44 times; at equal mix of the common opponents 14.8 % → 17.7 %); the HP dealt from turn 100 on 7.66 → 8.17 (+0.51, −1.44..+2.44) against a field 0.86 rating points stronger (76 % of its games against players rated 22 or more, v18 60 %); v19 won 169 where v18's rating expects 144 |
| v20 (`SITE_NEAR=100,PRESS_TOWER=220`, towers in the gaps on tighter sites: against an opponent holding four mines or more the queen takes the covered free site within 220 of her where the hold would keep her at her towers; the tower-site choice weighs the distance to the second-nearest own tower at 100) | 0.5299 (CI 0.5168-0.5430) against v19, PV3 screen block 13 (1013000000 + 397 i), one arm on the block, so the screen is the evaluation; field 0.00 pp, rival1 +1.90 pp (+0.67..+3.13), boss 0; G0 by repeats at 2 threads; **G6** on v19's 266 Gold scripts: −0.23 HP to knights on turns 0-49 (−0.50..+0.04) against the limit +0.5, the cover unchanged, the opponent's script off the record before turn 50 in 3.8 % of the scripts, expected points +0.12; the flood opponent, not a gate, +4.59 pp (+3.31..+5.86); below the 0.60 recommendation; on 2,000 fresh development maps 0.5272, rival1 +1.31 pp and flood +5.09 pp, the experiment's reading +0.3..+0.8 points (`docs/data/exp-2026-11-17-press-towers/`) | uploads 1, 2 and 3 (2026-11-17, Gold, an exception: S below 0.60): 23.67, 25.59 (rank 1 of 348, the best Gold placement) and 24.38, mean 24.55 against v19's Gold mean 25.09 (−0.54, M 2.46); performance 24.57 ± 0.47 against 25.59 ± 0.45 (−1.02 ± 0.65, 1.6 SE; −0.64 ± 0.68 on the placement games alone; Gold's scale refitted at 3.59). P1: not clearly worse, selected 2026-11-17 (on the first two placements: 24.63, −0.46; −0.89). **The forward check agrees by its rule, barely**: on v20's own 293 scripts the recorded v20 less the proxy's v19 is +0.28 HP (−0.02..+0.59) on turns 0-49, against G6's −0.23 (−0.50..+0.04): the intervals overlap by 0.07 HP and the signs differ. The panel's S 0.530, rival1 +1.9 pp and flood +4.6 pp, read as +0.3..+0.8 points, turned into −0.5 on the means: **as with v15 and v16, a local gain of this size did not show on the arena**, and both arena measures are below the replaced version's. What the rules did on the arena (`docs/data/exp-2026-11-17-press-towers/arena.txt`, `arena-more.txt`): v19 would command otherwise in 232 of the 295 games, the first time at turn 45 (median); with the gate open the hold's turns at a covered free site go to a tower on 1.62 turns a game against 0.11; own towers at turn 150 4.44 against 4.18 (+0.26, +0.03..+0.48); our queen's deaths 14.8 % → 10.5 % (−4.3 points, −9.6..+1.1; 27.3 % → 22.7 % of the games with a booming opponent); the lost races 23.0 % → 27.8 % (+4.8, −2.4..+11.6), the close ones (within 5 HP) won 25 and lost 37 against 51 and 27; against the nine opponents both met, at v20's mix, the same wins (51.6 % against 51.1 %) with deaths turned into lost races; against the rest of the field 72.9 % against 81.8 % (140 games against 95 players, 88 against 58), the games the panel's opponents say least about; twelve wins in 24 games against the Gold boss (v19: three in fifteen); four races lost under an enemy tower's fire, which neither version walks out of |
| v21 (`RUSH_TOWERS=2`, towers before the second mine against an early barracks: once an enemy knight barracks has been seen by turn 30, the second mine waits until two own towers stand) | a targeted fix: S 0.5000 against v20 with 0 of 2,000 maps changed, PV3 screen block 14 (1014000000 + 397 i), one arm on the block; boss +0.10 pp (it opens with its barracks: 1,000 wins of 1,000), field 0.00 pp, rival1 0.00 pp; G0 by repeats at 2 threads; **G6** on v20's 293 Gold scripts: −0.44 HP to knights on turns 0-49 (−0.67..−0.21) against the limit +0.5, the cover unchanged, the opponent's script off the record before turn 50 in 5.8 % of the scripts, expected points +0.35; 29 scripts change (5.28 → 0.79 HP there); beside the gates the barracks-first opponent `rush6` +7.19 pp (+5.89..+8.49), `rushF` +0.29 pp and flood 0.00 pp; on 2,000 fresh development maps `rush6` +8.72 pp; the experiment's reading about +0.3 points (`docs/data/exp-2026-11-18-rush-towers/`) | uploads 2 to 5 (2026-11-18, Gold; the user's decision, a targeted fix needs no upload; upload 1 was cut short by the second paste and has no placement): 24.78, 26.09 (rank 1 of 347, the best Gold placement), 25.16 and 26.03, mean 25.52 against v20's Gold mean 24.55 (+0.97, M 2.46); performance 25.80 ± 0.41 against 24.56 ± 0.47 (+1.23 ± 0.62; Gold's scale refitted at 3.56). P1: not clearly worse, selected 2026-11-18. **The forward check agrees**: on v21's own 367 scripts the recorded v21 less the proxy's v20 is −0.12 HP (−0.22..−0.01) on turns 0-49, against G6's −0.44 (−0.67..−0.21): the same sign, the intervals overlapping by 0.01 HP; the size follows the share of the games the rule acts in, 8 of 367 scripts against 29 of 293. **The arena difference is not the rule's**: v20 would print the same commands in 363 of the 371 games, so v20's and v21's seven placements are one play's (mean 25.10, SD 0.89: v19's mean) and the +0.97 is their spread. Where the rule acted (`docs/data/exp-2026-11-18-rush-towers/arena.txt`): 8 games, 7 won (v20 won 9 of its 29 such games), no HP lost to knights before turn 25 (v20: 4.55), two own towers at the first contact in each; the price there was the second mine at turn 31.5 and about 40 gold less by turn 100. The local reading (+0.3 points, from v20's 26 games against a barracks on turn 0 or 1) met a day with 6 such games: about +0.2 points at most. The same play on another day also shows what was chance in v20's uploads: the close races are 51 won and 27 lost (v20: 25 and 37); thirteen wins in 27 games against the Gold boss |
| v22 (`ARCHERS=40`, archers against the enemy's giants: once an enemy giant barracks stands or a giant is out, an archer barracks on the covered free site nearest the queen and one release of archers a giant before the knights, their 100 gold kept from the sighting for up to 40 turns) | a targeted fix: S 0.5000 against v21 with 0 of 2,000 maps changed, PV3 screen block 15 (1015000000 + 397 i), one arm on the block; boss 0.00 pp, field 0.00 pp, rival1 +1.12 pp (−0.10..+2.35); G0 by repeats at 2 threads; **G6** on v21's 367 Gold scripts: +0.005 HP to knights on turns 0-49 (−0.005..+0.016) against the limit +0.5, the cover unchanged, no script off the record before turn 50, expected points +0.01 (the proxy judges turns 0-49 and the rule acts after them); beside the gates the giant boomer `gboom` (`rival1?TOWERS=2,INCOME=15,GIANT_TURN=50`) +6.26 pp (+4.65..+7.88), flood and `rush6` 0.00 pp; on 2,000 fresh development maps `gboom` +6.28 pp and `rival1` +2.74 pp, own towers lost to giants 4.26 → 1.75 a giant game, deaths 28 % → 18 %, for 1.6 knight releases; with four giants at most +1.0 pp (−1.4..+3.4); on 428 third-party Gold scripts +2.85 ± 1.49 HP at the script's end, 6 deaths for 14; the experiment's reading +0.1..+0.3 points (`docs/data/exp-2026-11-18-archers/`) | uploads 1 to 3 (2026-11-19, Gold; the user's decision, a targeted fix needs no upload): 23.41, 25.65 and 22.93, mean 24.00 against v21's Gold mean 25.52 (−1.52, M 2.46); performance 24.20 ± 0.48 against 25.86 ± 0.42 (−1.66 ± 0.64, beyond −2 SE; Gold's scale refitted at 3.67). P1: not clearly worse (the mean is inside M), selected 2026-11-19, **no gain shown and both measures below v21's**. **The forward check agrees**: on v22's own 267 scripts the recorded v22 less the proxy's v21 is +0.000 HP on turns 0-49 against G6's +0.005; neither judges a rule that acts after turn 50. **The arena difference is not shown to be the rule's**: v21 would print the same commands in 181 of the 270 games, and there v22 is 1.33 ± 0.74 rating points below the play's games without a giant barracks; in the 89 games where the rule acted it is 1.41 ± 0.95 below the play's games with one; the rule's own part is −0.08 ± 1.21 in its games, −0.03 ± 0.40 overall. What the rule did (`docs/data/exp-2026-11-18-archers/arena.txt`): the archers start 1 / 7 / 13 turns after the first giant's training, as locally, and a giant takes 1.24 own towers for 1.90; but the opponents train 2.74 giants a giant game for 2.08 (three or more in 50 % of them for 28 %), our knight releases fall by 2.8 a game (locally 1.6), the opponent's income at turn 100 rises from 6.0 to 8.6, and our queen's deaths there are 33.7 % against 25.1 %. **The local opponent that predicted this is the one with more giants** (`gboom4` +1.0 pp), not the calibrated two-giant `gboom` (+6 pp): an answer the opponent can out-produce needs an opponent that does. Seven wins in 17 games against the Gold boss |
| v23 (`ARCHERS=0,SAFE_STAND=3`, the archers retired and the safe stand: v22's archer rule off, so v21's commands against the giant users; with no enemy knight near, a top-up of an own tower at 700 HP or more from inside an enemy tower's range becomes a step to the nearest point of its touch ring outside every enemy range, and LADDER_CLEAR's hold keeps no spot inside one) | a targeted fix: S 0.5015 (0.5003..0.5027) against v22 with 23 of 2,000 maps changed (1.1 %), PV3 screen block 17 (1017000000 + 397 i), one arm on the block; boss 0.00 pp, field 0.00 pp, rival1 −0.41 pp (−1.57..+0.75); G0 by repeats at 2 threads; **G6** on v22's 267 Gold scripts: +0.000 HP to knights on turns 0-49 against the limit +0.5, no script off the record before turn 50, expected points −0.02; beside the gates the giant user that re-trains when its giant dies, `gboomR`, +9.34 pp (+7.68..+11.00), `gboom` −5.35 pp (−7.01..−3.69), flood 0.00 pp; the first form of the stand on block 16, corrected after a code review; the experiment's reading 0..+0.4 points (`docs/data/exp-2026-11-19-retire-archers/`) | uploads 1 to 3 (2026-11-19, Gold; the user's decision, a targeted fix needs no upload): 24.31, 23.14 and 25.51, mean 24.32 against v22's Gold mean 24.00 (+0.32, M 2.46); performance 24.40 ± 0.48 against 24.18 ± 0.48 (+0.22 ± 0.68; Gold's scale refitted at 3.61). P1: not clearly worse, selected 2026-11-19, **no gain shown**. **The forward check agrees**: on v23's own 268 scripts the recorded v23 less the proxy's v22 is +0.000 HP on turns 0-49 against G6's +0.000. v23 printed v21's commands in 266 of the 270 games (the stand acted in 4), so its placements are the play's of v20 and v21 on another day: the ten average 24.87 (SD 0.99). **The local reason did not show**: in the 95 games with an enemy giant barracks v23 won 49.5 % with 35.8 % deaths where v22 won 50.5 % with 33.0 % the same day; the opponents trained 2.16 giants a giant game for 2.74 and our knight releases there rose by 1.86 a game, as `gboomR` and the study had it, but the own towers lost to giants rose to 4.08 a game from 3.30; the class split gives the retirement −1.14 ± 1.40 rating points in the giant games. Both local giant users, `gboom` for the archers (+6.3 pp) and `gboomR` against them (+9.3 pp), read a question the arena reads level. Seven wins in 16 games against the Gold boss |
| v24 (`KITE_SIM=2,KITE_SIM_TOP=24`, the kiting rollout on two turns over the whole fan: every heading that passes v08's binding, at most 24 rather than the 8 best, and standing still played out for two turns rather than three) | a strategy candidate: S 0.5363 (0.5218..0.5507) against v23 on PV3 screen block 18 (1018000000 + 397 i), 1,990 of 2,000 maps changed; `rival1` +3.96 pp, `field` −0.16, `boss` 0; G6 −0.985 HP to knights on turns 0-49 on v23's 268 Gold scripts; below the 0.60 recommendation (`docs/data/exp-2026-11-19-kite-fan/`) | uploads 1 and 2 (2026-11-20, Gold, an exception): the first cut short by the second paste while CG's queue stalled, the second **promoted to Legend** at 05:55 with no placement observed; upload 3, the promotion: Legend 23.44, rank 76 of 129; upload 4 (2026-11-21): Legend 22.19, rank 83 of 129, so the Legend baseline is 22.82 on two placements (performance 22.69 ± 0.43). P1: promoted, **v24 selected** (item 8). On the 90 Gold games recovered from the opponents' battle lists after the promotion emptied ours, it won 69 (performance 27.89 ± 0.93 against v23's 24.41 ± 0.48, which may lean high), beyond the +0.3..+0.9 inferred before the upload; the proxy's forward check is not readable by its rule (88 scripts), and as context it agrees with G6 (on the 204 Legend scripts of both Legend placements −0.83 HP to knights on turns 0-49, −1.21..−0.45, against G6's −0.985). The local signals of the kiting family carried again (v17 before it); no timeout of ours in 310 games |
