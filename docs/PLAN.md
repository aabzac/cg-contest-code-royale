# Plan

## Phase 0 — orient
- [x] Statements (live Wood 3, referee levels 1-4), referee source, leaderboard snapshot
- [x] Legend replay corpus (88) + own arena games (10)

## Phase 1 — infrastructure
- [x] Gradle/Java 17 skeleton, `cr.core` port of the referee
- [x] Map generator 1:1 (validated on 98 replays)
- [x] `CgReplay`/`cgValidate` with HUD, site tooltip, unit and summary-warning checks, resync mode
- [x] Bot interface, Params, v00, greedy `current`, CGRunner, FileMerger (`submit`)
- [x] In-process Referee, LocalRunner (`run`), BenchmarkRunner (`bench`), ProcessCheck (`procCheck`)
- [x] Capture live Bronze statement; reconcile constants
- [x] Spawn position rule = replays
- [x] Tower damage formula = replays (distance from the site centre)
- [x] Second corpus `replays/cg2` (138 games, Bronze/Silver/Gold, archers, giants, build conflicts)
- [x] cgValidate strict on 236 replays: every turn matches; only the tie-break differs (2 games)
- [ ] Tie-break at equal scores: collect more tie games
- [x] Freeze v01 (greedy) with parameter snapshot; repo level-4 boss as a process opponent (`ProcessBot`)
- [x] Visualizer for local games (`run -Pout`, `serve`, `visualizer/index.html`)
- [x] Arena dashboard and recorded CG replay playback, with filters and navigation through a selection (`docs/visualizer.md`)
- [x] Launch local games with selectable bot versions; pair-based replay storage, history and player navigation (`docs/visualizer.md`)
- [ ] Replay fetch tool in the repository (the corpus scripts are archived in
  `docs/data/inference-2026-10-28/tools/corpus/`)

## Phase 2 — leagues
- [x] Pre-submission audit of the artifact (protocol, CG runtime, legality, identity):
  `docs/data/presubmit-audit-2026-10-29.json`
- [x] Fixes from the audit: turn-0 warm-up, fallback output, ASCII/LF artifact with checked params,
  procCheck compares the process with in-process `current` and times answers by arrival
- [x] Recheck of the fixed artifact `5bace689` (`docs/data/presubmit-recheck-2026-10-29.json`);
  its tooling findings fixed (procCheck strictness, submit atomicity, tests), artifact unchanged
- [x] Recheck of that tooling (`docs/data/tooling-recheck-2026-10-29.json`): opponent kills, leftover
  and late lines, wrapper children, JVM option variables, FileMerger edges fixed; artifact unchanged
- [x] Review of those fixes (same file, `fixes_review`): rerun command with params, timeout notes,
  env names in any case, swap-in build, tests 47 → 59; artifact unchanged
- [x] Submit v01: the user pasted `5bace689` (agent 6823071, 2026-10-29 08:17; `docs/BOTS.md`, Uploads)
- [x] Which code played: `tools/arena_games.py` and `cgAttribute`; all 60 placement games identical to
  the artifact; tools reviewed (wf_0f5ffee8-bfe) and fixed, tests 59 → 74
- [x] v01 upload 2 (the user re-submitted the same bytes, agent 6823455): every game identical to the
  artifact; the first noise measurement (`docs/arena-uploads.md`)
- [x] Build marker: the artifact prints its build id on turn 0 as a TRAIN of sites 0-15 (referee warning
  only); `arena_games.py` and `cgAttribute` read it; artifact `1e5d1a79…` (build `e5417a83`) checked
- [x] Upload the marked artifact (the user, agent 6824680, 2026-10-29 22:50): v01 upload 3; the marker in
  all 60 games, its turn-0 warning matched by cgValidate, every game identical to `1e5d1a79`
  (`docs/BOTS.md`, `docs/arena-uploads.md`)
- [ ] After each promotion: capture the statement, reconcile the rules, re-run `cgValidate`

## Phase 3 — strength (backlog from the audit)
- [x] Arena step of the promotion policy: P1, two uploads per version (`docs/arena-uploads.md`,
  `tools/arena_compare.py`)
- [x] Local part of the policy: P2, 2026-10-30 (`docs/local-screen.md`, `tools/bench_pair.py`, ledger
  `docs/data/seed-ledger.json`, proxy validation PV1 `docs/data/pv1-2026-10-30/`)
- [ ] `old` opponent: the user puts the code of 3315948 into `refs/old-3315948/Player.java`; then the PV1
  calibration (v01 should score about 0.22 against it) and G3 for later candidates
- [x] Bronze boss's score: 27.63 (agent 1870318's rating at the fetch of v06's placement games, 2026-11-03; three games, all lost); the IDE game is no longer needed for the bound
- [x] A local opponent with the field's balance (2026-11-03, `docs/data/exp-2026-11-03-field-opponent/`):
  `field`, income 8 with 3 mines, 4 towers at 600, giants optional (they cost it 20 pp against v06, so off);
  S 0.255 against v06. Our income flags lose against it too: the economy is not the next lever
- [x] `field` adopted into P2 as gate G4 (2026-11-03, PV2 in `docs/local-screen.md`); archers are still unplayed
  locally
- [x] What the arena's strong players do that v06 does not (2026-11-03, `docs/data/study-2026-11-03-arena-winners/`):
  they MOVE under knights (42 % of contact turns, 36 units a turn) and before contact; a third less HP per
  contact turn; income 8 and 12 waves follow from the free queen turns (33 top-ups against our 93)
- [x] Kiting (2026-11-03, `docs/data/exp-2026-11-03-kite/`): KITE / KITE_RANGE / KITE_COVER, swept against v06
  and `field`, screened under P2 with G4: `KITE=1` S 0.695 against v06, +3.1 pp against `field`, passed; final
  evaluation on block 6 S 0.680, +3.5 pp against `field`, the upload recommendation met; frozen as v07
  (2026-11-03), `submit` and `procCheck` passed (`docs/BOTS.md`, Artifacts)
- [x] v07 on the arena under P1 (agents 6843218 and 6843287): placements 26.42 and 24.64, mean 25.53 against
  v06's 26.24, not clearly worse, so v07 is selected 2026-11-03 by the policy; the local +1.5 did not show
  (`docs/arena-uploads.md`)
- [x] Why the kiting gain did not reach the arena (2026-11-03, `docs/data/study-2026-11-03-v07-arena/`): the
  kiting halves the HP lost per contact turn, but the queen runs out of her towers' cover, the knights chase
  her for 50-130 turns without dying, she tops up half as often (4 towers at 2,364 HP against 5 at 3,180)
  and kills 12 fewer queens; the local opponents stand still under knights and so rewarded it
- [x] Kiting bound to the tower cover (2026-11-03, `docs/data/exp-2026-11-03-kite2/`): KITE=2 with KITE_PULL
  and KITE_MAX; the queen near her towers 87 % of the contact turns; screened under P2 with G4 against v07:
  S 0.666, +13.7 pp against `field`, passed; final evaluation on block 7 S 0.667, +14.8 pp against `field`,
  the upload recommendation met; frozen as v08 (2026-11-03), `submit` and `procCheck` passed (`docs/BOTS.md`,
  Artifacts)
- [x] v08 on the arena under P1 (agents 6843773 and 6843829): placements 27.85 and 28.13, mean 27.99 against
  v07's 25.53, not clearly worse, so v08 is selected 2026-11-03; 4 of 8 against the boss;
  `eligibleForPromotion` true (`docs/arena-uploads.md`)
- [x] Silver: the promotion landed 2026-11-03; the new agent registered as v08's first Silver upload, its
  games fetched and attributed (`docs/arena-uploads.md`, v08 promoted to Silver)
- [x] Silver: a second upload of v08 completes its Silver baseline (P1; `docs/arena-uploads.md`, the Silver baseline)
- [x] Silver: the noise margin M in Silver is borrowed from Bronze by the user's decision (`docs/arena-uploads.md`,
  Silver noise margin)
- [x] Silver: study of v08's 250 Silver games and the local opponents' fingerprints (2026-11-05,
  `docs/data/study-2026-11-05-silver/`)
- [x] Silver: the local proxy renewed as PV3 (2026-11-05, the user's decision): strided seed blocks and the
  panel's coverage recorded (`docs/local-screen.md`, PV3; `docs/data/seed-ledger.json`)
- [x] Candidate from the Silver study: a second tower before the enemy's first wave arrives; loses on the
  development seeds, not screened, flags off (`docs/data/exp-2026-11-05-first-wave/`)
- [x] Candidate from the Silver study: hold an HP lead after turn 200; `LATE_HOLD=200` passed the P2 screen on
  PV3 block 0, the local champion, off by default (`docs/data/exp-2026-11-05-late-hold/`)
- [x] `LATE_HOLD=200` frozen as v09 and made the `current` default by the user's decision, not uploaded
  (`docs/BOTS.md`, v09)
- [x] Arena uploads: one command, `tools/arena.py` (status, follow, fetch), and one layout of `replays/arena`;
  `route` renamed v04 (`docs/arena-uploads.md`, Tools and Replay storage)
- [x] Silver: a third upload of v08 through `tools/arena.py follow`, its first live run (`docs/arena-uploads.md`,
  v08 in Silver, upload 5)
- [x] `tools/arena.py`: name the file to paste; notice a paste the leaderboard does not show yet (the old battle
  list empty); stop when the games carry another build's marker; count the next fetch from the end of the last
  one (`docs/arena-uploads.md`, Tools)
- [x] Late economy (2026-11-03, `docs/data/exp-2026-11-03-late-income/`): INCOME_LATE (the income target after
  the ladder) neutral against v06 (0.505-0.513), with thinner top-ups a loss; off by default, not screened
- [x] Study 2026-10-30 (`docs/data/study-2026-10-30/`): we build towers late and few, stronger players
  early and many; early towers win locally. Next: the P2 strategy screen of one arm
- [x] Early towers, P2 strategy track (`docs/data/exp-2026-10-30-towers/`): `INCOME_TARGET=3,MAX_TOWERS=8`
  passed the screen and the final evaluation; frozen as v03, the local champion
- [x] v03 on the arena under P1 (agents 6827580 and 6828013): not clearly worse, so v03 is selected
  (`docs/arena-uploads.md`); a third upload by the user (6829912) joined its baseline
- [ ] Next strength step towards the boss (the gap: `docs/STATUS.md`): candidates from the study
  (a second knight barracks or more knights; queen safety when no tower is near; giants or archers
  against towers)
- [x] Army direction (2026-11-03, `docs/data/exp-2026-11-03-army/`): flags for a second knight barracks
  gated by the tower count, synchronous waves, the forward placement and the creep cap; swept against v05
  and screened under P2: the second barracks after 4 towers with synchronous waves and 6 towers passed
  (G0-G2); final evaluation S 0.5480 against v05, below the 0.60 recommendation; deferred by the user
  (2026-11-03), the flags stay off, to be combined with a later candidate
- [x] Queen safety (2026-11-03): study `docs/data/study-2026-11-03-queen-safety/` (the queen dies topping up
  one tower; a second tower doubles the kill rate), flags THREAT_TOWERS_NEAR / THREAT_RADIUS / THREAT_RANGE,
  swept against v05 and screened under P2 with the army flags (`docs/data/exp-2026-11-03-safety/`): S 0.642,
  passed; final evaluation on block 5 S 0.652, the upload recommendation met; frozen as v06 (2026-11-03),
  `submit` and `procCheck` passed (`docs/BOTS.md`, Artifacts)
- [x] v06 on the arena under P1 (agents 6842260 and 6842539): placements 27.09 and 25.39, mean 26.24 against
  v05's 25.39, not clearly worse, so v06 is selected 2026-11-03 (`docs/arena-uploads.md`); 1.4 below the boss
- [ ] Queen safety, not tried: kiting between sites under knights; the flight avoiding enemy tower range (262
  HP of 2,335 lost in v05's arena deaths); a tower before the barracks when the enemy barracks trains
- [x] Study 2026-11-03 (`docs/data/study-2026-11-03-losses/`): how v04 loses its 120 placement games,
  and the opening, economy and towers of stronger groups. Gaps: barracks-first opening (everyone
  stronger opens with a mine), income stuck at 3 (they hold 4-7), 6-7 towers at 700 HP (they hold 4 at
  about 450), 57 of 100 queen turns on top-ups (Legend 23), fewer waves
- [x] Strategy parameters as flags of `current` (MINES_FIRST, TOWER_HP, UPGRADE, with INCOME_TARGET and
  MAX_TOWERS), swept against v04 and the opening screened under P2 (`docs/data/exp-2026-11-03-mines-first/`):
  two mines before the barracks passed; the income target, the tower cap, the threshold and the
  upgrade walk lose or do nothing locally
- [x] `current?MINES_FIRST=2`: the final evaluation against v04 on evaluation block 3 passed with the
  upload recommendation met (`docs/data/exp-2026-11-03-mines-first/`)
- [x] `current?MINES_FIRST=2` frozen as v05 (2026-11-03), `submit` and both `procCheck` passed (`docs/BOTS.md`, Artifacts)
- [x] v05 on the arena under P1: placements 23.93 and 26.47, not clearly worse than `route`, selected
  2026-11-03 (`docs/arena-uploads.md`)
- [x] Improve the final approach to the same site for the next target; compare with v03
  (`docs/data/exp-2026-10-31-approach/`)
- [ ] Decide adoption/freeze of the APPROACH candidate (`docs/data/exp-2026-10-31-approach/`)
- [ ] Plan queen routes to the selected site's contact zone: avoid obstacles before getting stuck,
  minimize walking turns while accounting for threats and the next site's approach, and replan
  as the board changes. Use MOVE along the route and BUILD once in contact. First experiment keeps
  site selection unchanged; evaluate movement separately under P2 (`docs/local-screen.md`).
  - [x] Step 0: `cr.tools.LegScan` with the v03 baselines and the APPROACH calibration point
    (`docs/data/exp-2026-11-01-route/`)
  - [x] Step 1: `ROUTE=1`, movement only (heading fan + landing point, replaces UNSTICK and APPROACH):
    P2 screen and final evaluation against v03 passed, below the upload recommendation
    (`docs/data/exp-2026-11-01-route/`); uploaded by the user's decision, two placements under P1
    (22.89 and 22.10), selected 2026-11-02 (`docs/arena-uploads.md`) and frozen as v04 (ROUTE on by default)
  - [ ] Step 2: unit-aware final step
  - [ ] Step 3: `ORDER=k`, target choice by turns, against v04 (the `current` defaults)
  - [ ] Step 4: own towers on the route (ROUTE walks past them, so fewer top-ups; same README), flee
    routing, teardown bonus
- [x] A local opponent with giants, like the strongest Silver players: the rival R0, `field` with kiting, two mines
  first and capped giants (`docs/data/exp-2026-11-06-rival/`)
- [x] PV4: R0 as P2's gate G5, spec `rival` (2026-11-06, the user's decision; `docs/local-screen.md`, PV4)
- [x] The late income against R0 (2026-11-06): even with v09, failed G1; the flags stay off (`docs/data/exp-2026-11-06-income/`)
- [x] An answer to the enemy's giants against R0 (2026-11-06): the tower guard loses, archers gained on the
  development seeds only; not adopted (`docs/data/exp-2026-11-06-giants/`)
- [x] When to release the knight waves (2026-11-06): holding loses; the second knight barracks at the centre passed the P2 screen and is v10, the
  default (the user's decision; `docs/data/exp-2026-11-06-waves/`)
- [x] The final evaluation of v10 against v08 (2026-11-06): S 0.5764, below the 0.60 upload recommendation
  (`docs/data/exp-2026-11-06-waves/`)
- [x] v10 on the arena under P1 (2026-11-07, two Silver uploads): not clearly worse, selected (`docs/arena-uploads.md`)
- [x] Why v10 loses to weaker players and beats stronger ones (2026-11-07, `docs/data/study-2026-11-07-tower-fire/`)
- [x] The ladder's walks into the enemy base through enemy tower ranges (2026-11-07): `SAFE_LADDER=1` passed P2 as a
  targeted fix (`docs/data/exp-2026-11-07-safe-ladder/`)
- [x] Adopt SAFE_LADDER into the local champion: default 1, v11 frozen (2026-11-07, the user's call)
- [x] v11 on the arena under P1: selected, promoted to Gold (2026-11-07, `docs/arena-uploads.md`)
- [x] v11's second Gold placement: the Gold baseline (2026-11-07, `docs/arena-uploads.md`)
- [x] Study of v11's Gold games: the HP races, the first wave, the local panel (`docs/data/study-2026-11-07-gold/`)
- [x] PV5 for Gold: the panel and the gates kept (2026-11-07, the user's decision; `docs/local-screen.md`)
- [x] Gold's noise margin for P1: Bronze's 2.46 (2026-11-07, the user's decision; `docs/arena-uploads.md`)
- [x] The second tower before the first wave, retried from v11: rejected on the development seeds
  (`docs/data/exp-2026-11-07-first-wave-gold/`)
- [x] What decides the first wave in the Gold races we lose: the replays, `cr.tools.WaveTrace` and an agent study
  (`docs/data/study-2026-11-07-gold/`, section 6)
- [x] Meet the first wave back: no forward defence sites, ladder targets or kite steps while an enemy wave is coming
  (`docs/data/exp-2026-11-07-meet-back/`: the ladder's anchor to turn 30 passed P2 and is v12; the defence limit rejected)
- [ ] v12 on the arena, if the user decides: two Gold placements and P1 against v11 (the final evaluation, the artifact
  and both procCheck are done, `docs/data/exp-2026-11-07-meet-back/`)
- [x] Never stand at a tower with a knight within 155 (same study; `STAND_REACH`, rejected in
  `docs/data/exp-2026-11-07-meet-back/`)
- [ ] The last 50 turns of a race we trail (same study)
- [ ] The queen's top-ups and flights to own towers under enemy tower fire (same study)
- [ ] Deaths around turn 140 against opponents with twice our income and a standing knight army (same study)
- [x] Study of v12's 180 Gold games and the next step (2026-11-08, `docs/data/study-2026-11-08-next-step/`): the races
  are a steady bleed (their waves reach our queen twice as often), the first wave is lost when the second tower stands
  after the contact, the midgame HP goes on walks into visible waves, the deaths are economic collapses; the seat
  asymmetry is the engine's; the Legend corpus and the Gold ladder (top 26.54, boss above) recorded
- [x] Next step from that study (2026-11-09, `docs/data/exp-2026-11-09-meet-waves/`): `WAVE_TOWER_HP` moves its mechanism
  (the second tower 2 turns earlier relative to the contact) without a score, off; `LADDER_CLEAR=500` (no ladder walk
  while an enemy knight is within 500 after the first-wave window; the nearest covered own tower instead) passes the P2
  screen on screen-pv3 block 6: S 0.5960 against v12, field +5.1 pp, rival +7.5 pp; the local champion by P2
- [x] `LADDER_CLEAR=500` the `current` default and frozen as v13 (2026-11-09, the user's decision), the architecture page
  rewritten; the final evaluation against v12 on evaluation-pv3 block 2 passed (S 0.5958, field +4.3 pp, rival +6.6 pp,
  G0 by a quiet repeat); artifact `85897d90` checked by both `procCheck` (`docs/data/exp-2026-11-09-meet-waves/`)
- [x] v13 upload 1 in Gold (2026-11-09, an exception, S 0.596 below 0.60): agent 6868408, placement 21.95, rank 18/348,
  SAME 90/90; +1.59 against v12's mean, inside M (`docs/arena-uploads.md`)
- [x] v13 upload 2 in Gold (2026-11-09): agent 6868474, placement 21.65, rank 22/348, SAME 90/90; P1 against v12: mean 21.80
  against 20.36, not clearly worse, **v13 selected** (`docs/arena-uploads.md`)
- [x] Commit the v13 freeze and the records (75f4bf9, the user's request)
- [x] Merge the branch `claude/bot-analysis-next-step-203390` into master (2026-11-09, fast-forward to a4baa17)
- [x] Study of v13's 180 Gold games and the next step (2026-11-09, `docs/data/study-2026-11-09-v13-gold/`): the gate
  moved the midgame damage from the walks to the towers and slowed the ladder; the deaths outnumber the lost races
  against 20+; the HP a contact turn costs falls with the own towers covering the queen, and a better-covered spot is
  within three steps about half the time; a fifth of our turns top up a full tower; the economy's existing flags give
  nothing over v13; the local opponents' midgame waves are weaker than the field's (their barracks stand farther)
- [x] Stand where the towers overlap (2026-11-10, the user's "Да, начинай"; `docs/data/exp-2026-11-10-overlap/`): the
  hold and the flight on the best-covered spot within five steps and the idle queen at the best-covered tower
  (`HOLD_OVERLAP=300,IDLE_OVERLAP=1`) pass the P2 screen on screen-pv3 block 7: S 0.5473 against v13, field +1.6 pp,
  rival +2.75 pp; the local champion by P2. The cover in the kiting's score loses; the search before the touch rule,
  the weakest-tower pump and the gate's HP filter add nothing; off
- [x] `HOLD_OVERLAP=300,IDLE_OVERLAP=1` the `current` default and frozen as v14 (2026-11-10, the user's decision), the
  architecture page rewritten; the final evaluation against v13 on evaluation-pv3 block 3 passed (S 0.5533, field +1.5 pp,
  rival +2.45 pp, no failure of v14); artifact `e4c8eeec` checked by both `procCheck`, the v01 series on its repeat (the
  first run lost one game to the laptop's standby; `docs/data/exp-2026-11-10-overlap/`)
- [x] Commit the v14 freeze and the records (2026-11-10, the user's request; the freeze commit, `git log`)
- [x] `tools/arena.py follow` finds a new label's file by its play (`./gradlew playsAs`) and never takes bytes another
  label registered (2026-11-10, the user's "Да, сделай"; `docs/arena-uploads.md`, the tool's steps)
- [x] The mistaken paste of 2026-11-10 02:23 recorded as v12 upload 3 in Gold (agent 6868868, 20.88; v12's mean of three
  20.53, v13 stays selected; `docs/arena-uploads.md`, `docs/data/arena-layout-2026-11-10/`)
- [x] v14 in Gold, two uploads (2026-11-10, an exception, S 0.553 below 0.60): agents 6868933 and 6869279, placements
  23.11 (rank 9/348) and 22.10 (rank 18/349), SAME 180/180; `follow v14 --selected v13` named
  `artifacts/e4c8eeec/Player.java` itself both times. P1 against v13: mean 22.61 against 21.80, not clearly worse,
  **v14 selected** (`docs/arena-uploads.md`)
- [x] What v14's rule did on the arena, on its 180 Gold games (2026-11-10, the user's "Закоммить и измерь";
  `docs/data/study-2026-11-10-v14-cover/`): the cover on contact turns rose as locally, the HP saving is not
  established, the deaths are the games without a tower line; upload 2's losses to players rated below 17 are not tied
  to the rule
- [x] A narrow follow-up inside the rule: the hold on open ground (2026-11-10, the user's "Да, проверь";
  `docs/data/exp-2026-11-10-open-ground/`): `OVERLAP_TOUCH` keeps the hold to the towers' touch points (9) or takes a
  spot off the towers only for two more towers (1). Neither gains on 2000 development maps (S 0.491 and 0.499 against
  v14): not adopted, the flag stays off. The measurement's "three times" was a mixture; the hold's own spots off the
  towers are its cheap part
- [x] From it: the touch rule in the gate's state, where a mine upgrade or a build on a touched free site comes before
  the hold (2026-11-10, the user's "Да, проверь"; `docs/data/exp-2026-11-10-gate-touch/`). `CLEAR_TOUCH` puts the hold
  first for the mine upgrade (1), a new mine or barracks (2), a new tower (4). On 2000 development maps: 1 scores
  0.5034 against v14 (the queen keeps 0.4-0.7 HP a game, 0.5-0.8 upgrades a game are lost and our knights do as much
  less damage), 2 is level, 4 loses (0.4904). Not adopted, the flag stays off
- [x] Merge the branch `claude/bot-analysis-next-step-17e972` into master (2026-11-10, the user's "Да, подготовь"; fast-forward) and move the upload's directory (`relabel.py move`)
- [x] The towers' sites chosen for overlap (2026-11-10, the overlap experiment's first untried direction;
  `docs/data/exp-2026-11-10-tower-sites/`): from the second tower on the ladder's target counts the towers that stand
  (`SITE_NEAR`: the distance to the second-nearest own tower; `SITE_COVER`: the own towers covering the site). All ten
  arms beat v14 on 2000 development maps; `SITE_NEAR=50` passes the P2 screen on screen-pv3 block 8: S 0.5425 against
  v14, field +0.8 pp, rival +3.2 pp, the cover on contact turns up 8-13 points and the ladder no slower; the local
  champion by P2
- [x] `SITE_NEAR=50` the `current` default and frozen as v15 (2026-11-11, the user's "Да, v15" of 2026-11-10), the
  architecture page rewritten; the final evaluation against v14 on evaluation-pv3 block 4 passed (S 0.5510, field
  +0.4 pp, rival +2.5 pp, G0 by quiet repeats of two series); artifact `7a5b28c4` checked by both `procCheck` series
  (`docs/data/exp-2026-11-10-tower-sites/`)
- [x] Commit the v15 freeze, the tower-sites experiment and the records (2026-11-11, the user's request; the freeze
  commit, `git log`)
- [x] A rival whose knight barracks stands forward, for the Gold midgame (2026-11-13, the user's "Да, начинай R1" on the
  proposal of that day; `docs/data/exp-2026-11-13-rival-forward/`): `FieldParams.BARRACKS_FORWARD` and
  `BARRACKS_SECOND`, `field` and `rival` unchanged (0 of 2,000 games differ); of seven arms `rival?BARRACKS_FORWARD=35`
  is nearest Gold (releases from 954 away, 58 % from below 1,000; v15 scores 0.587; v11-v15 ordered with every step
  off zero, where R0 cannot tell v11 from v12); its pressure is Gold's median field (3.77 HP a release, 7.4 HP on turns
  50-199 against v15's own 4.20 and 8.9), half the strong field's. **PV6 adopted 2026-11-14 (the user's "Да, вместо R0"):
  R1 is gate G5 in R0's place, spec `rival1`** (`docs/local-screen.md`, PV6)
- [x] The economy from the queen's dead turns (2026-11-14, the user's "Да, начинай"; `docs/data/exp-2026-11-14-dead-turns/`):
  `DEAD_MINE` with `DEAD_HP`, `DEAD_CLEAR` and `DEAD_CLEAR_HP` (a top-up of the touched tower at 700+ HP becomes a walk to
  a gold site or an own mine below its maximum under cover within reach). The plain reach hardly fires (3-101 maps of
  500), the gate's state at any knight HP loses (−3.9 pp against `rival1`); with the dying-knight filter
  `DEAD_MINE=400,DEAD_CLEAR_HP=11` scores 0.5330 against v15 on the development set (+1.1 pp against `rival1`, +3.0 pp
  against R0) and **passes the P2 screen on screen-pv3 block 9** (S 0.5413, boss 0.0000, field +0.09 pp, rival1 +0.51 pp,
  G0 by a quiet repeat, G3 skipped): the local champion by P2; the mechanism as predicted (4-11 dead top-ups a game
  become 0.5-1.1 mines, +0.4..+0.8 income at turn 100, no more HP lost against `rival1`). The default and the freeze
  (v16) followed the same day (the next item); the artifact had 58 characters left before the freeze
- [x] `DEAD_MINE=400,DEAD_CLEAR_HP=11` the `current` default and frozen as v16 (2026-11-14, the user's "Да, v16"), the
  architecture page rewritten; the final evaluation against v15 on evaluation-pv3 block 5 passed (S 0.5376, CI 0.5260-0.5493,
  boss 0.0000, field +0.64 pp, rival1 +1.82 pp, no failure of v16); artifact `5fe1d7c2` (99,945 chars, 55 left) checked by both
  `procCheck` series (v01 on the quiet repeat: the first run lost one game to the laptop's sleep) and `playsAs`
  (`docs/data/exp-2026-11-14-dead-turns/`); committed on the branch 2026-11-14 (02365d5), not merged
- [x] v16 on the arena: merged into master 2026-11-14; three placements the same day (agents 6881398, 6881967 and 6882053:
  20.94, 22.07 and 21.98, mean 21.66, SAME 90/90 each) against v15's 22.23: not clearly worse, **v16 selected by P1**
  (2026-11-14; `docs/arena-uploads.md`); the arena shows neither the local gain nor a loss
- [x] What the rule of v16 did on the arena (2026-11-14, the user's "Да, замерь"; `docs/data/study-2026-11-14-v16-mines/`): the dead
  top-ups fall by a quarter, the late mines and the income rise at `rival1`'s local size (half the mirror's), the errands
  are not caught on the walk; the contact turns under four towers or more fall 5.4 points as the mirror alone predicted,
  the HP on turns 50-199 and the deaths rise inside their intervals; v16 wins what v15 would be expected to against its field
- [ ] A candidate from that measurement, if the user decides: the hold's spot after an errand evaluated from the tower she
  left, not from the mine (or the errand's upgrades ended sooner); judged on the mirror, which alone showed the cover loss
- [x] The off flags retired from `current` and the artifact (2026-11-14, the user's "убери все флаги которые не использует 16";
  `docs/data/exp-2026-11-14-retire-flags/`): 26 flags and their code gone, `cr.bot.current.Params` with the 25 parameters v16's rules use
  (v01-v16 keep `cr.bot.Params`), identity with v16 on 2000 maps, the artifact 82,190 of 100,000 characters, `tools/freeze.py`
  copies `Params` with a frozen version; `CgAttributeTest.anArtifactOfTodaysSourcesIsToldByItsMarker` runs again on v16's games
- [x] The first candidate after v16 — the hold at her tower against the first wave (2026-11-14, the user's "И потом 1й кандидат";
  the study `docs/data/study-2026-11-14-first-wave/`, the experiment `docs/data/exp-2026-11-14-first-wave-hold/`): in 540 Gold games
  the wave meets the queen with one tower in 197 (13 HP by turn 50, 50 % won) and with two in 306 (5.7 HP, 68 %), because the
  contact (turn 23) comes before the first tower's pump to 700 and the walk to the second are over, and the "walking" contacts
  are the defence rule's walk to the second tower; `WAVE_HOLD` 400-700 from the first tower loses 0.28-0.40 against v16 and up to
  17 pp against `rival1` (the second tower at 26 instead of 23, the HP by turn 50 doubled), from the second tower inside the window
  level (12 % of the maps), `WAVE_KITE` 350-400 loses 0.36-0.41; refuted, no screen; the flags left `current` (`flags.patch`).
  Left of the line: the first tower's pump capped by the knights' distance (`WAVE_TOWER_HP` was level on 2026-11-09 with the
  whole-window trigger), expected level rather than a gain
- [x] The next step after v16 (2026-11-14, the user's "А выбери следующий шаг"; `docs/data/study-2026-11-14-next-step/`): five
  readers, three designs, three refutations; the forward first barracks refuted (the lateral-offset confound); proposed: the arena
  replay proxy with `KITE_SIM` as its first candidate
- [x] The arena replay proxy `cgCounter` (2026-11-14, the user's "Да, строй прокси"; `docs/data/study-2026-11-14-replay-proxy/`):
  built and validated on the v11-v16 Gold steps (V1, V3, V4 pass; H = 75, judged strictly at 50)
- [x] PV7 (2026-11-15, the user's "Да, оформи PV7"): the replay proxy as gate G6 of P2, with the forward check after each
  upload (`docs/local-screen.md`, `tools/proxy_pair.py`, `docs/data/pv7-2026-11-15/`)
- [x] The next candidate after v17 (2026-11-15, the user's "Выбери следующего кандидата"; `docs/data/study-2026-11-15-next-candidate/`):
  a proxy scan of v17's parameters and of the retired first-wave flags, a local pilot, five readers, three designs, three
  refutations; chosen: the second tower before the first wave
- [x] The experiment on it (2026-11-15, the user's "Да, начинай"; `docs/data/exp-2026-11-15-wave-lead/`): `WAVE_TOWER_HP`,
  `WAVE_LEAD` and `MINE_WAIT`, off by default. Every wave arm beats v17 on the development seeds and saves 1.2-1.5 HP on
  the proxy; the ETA arm `WAVE_LEAD=2,WAVE_TOWER_HP=400` 0.5855 and −1.46, `MINE_WAIT=30` alone 0.5200 and −0.88, together
  0.5930 and −2.19, `rival1` +2.89 pp on 2,000 maps. `current?WAVE_LEAD=2,WAVE_TOWER_HP=400,MINE_WAIT=30` **passes the P2
  screen on screen-pv3 block 11** (S 0.5627, boss 0.0000, field +0.04 pp, rival1 +2.76 pp, G0 by quiet repeats, G3
  skipped, G6 −2.34 HP on v17's Gold games): the local champion by P2
- [x] `WAVE_LEAD=2,WAVE_TOWER_HP=400,MINE_WAIT=30` the `current` default and frozen as v18 (2026-11-15, the user's "Да, v18";
  `tools/freeze.py`, which now resynchronizes `AGENTS.md`; the tests that assumed v17's ladder and pump pin them)
- [x] v18 in Gold, three uploads (2026-11-16, an exception; the user's "Я прогнал 3 загрузки"): placements 23.45, 24.05 and
  23.50, mean 23.67 against v17's 23.06, P1 not clearly worse, **v18 selected**; the proxy's forward check agrees (−1.95 HP on
  turns 0-49 against G6's −2.34); first contacts with one own tower 38.9 % → 9.8 % of the games, the HP to knights on turns
  0-49 7.09 → 4.54; the points at a third of the proxy's slope (`docs/arena-uploads.md`, `docs/data/exp-2026-11-15-wave-lead/`);
  BOTS' version row and the architecture page written for v18
- [x] The next candidate after v18 (2026-11-16, the user's "Потом следующий канд"; `docs/data/study-2026-11-16-next-candidate/`):
  v18's 286 Gold games read, 53 pilot arms on v18's base, a proxy scan of 25 arms; chosen: the nearest barracks trains alone
  (pilot 0.5955 against v18, `rival1` +6.45 pp; with `THREAT_RADIUS=700` 0.609 and +7.65 pp)
- [x] The experiment on it (2026-11-16, the user's "Да, начинай"; `docs/data/exp-2026-11-16-train-near/`): `TRAIN_NEAR` and
  `TRAIN_STAGGER` with tests; on 2,000 development maps the nearest barracks alone 0.5984 and `rival1` +6.30 pp, with
  `THREAT_RADIUS=700` 0.6100 and +7.71 pp (the arrival together 0.6015 and +2.72 pp, not selected); PV3 screen block 12:
  **S 0.6000 (0.5877..0.6123) against v18**, `rival1` +8.92 pp, `field` +0.05 pp, `boss` 0, G6 +0.15 HP (limit +0.5), G0 by
  quiet repeats: the local champion by P2, at the 0.60 upload recommendation
- [x] `TRAIN_NEAR=1,THREAT_RADIUS=700` the `current` default and frozen as v19 (2026-11-16, the user's "Да, v19";
  `tools/freeze.py`; `TRAIN_STAGGER` left the code first, the candidate after the cut played the experiment's games; two
  tests that assumed v18's training rule pin it)
- [x] v19 in Gold, three uploads (2026-11-16, on P2's recommendation; the user's "загрузил 19 и прогнал 3 раза"): placements
  24.86, 25.55 and 24.86, each rank 3 of 348, mean 25.09 against v18's 23.67, P1 not clearly worse, **v19 selected**; the
  proxy's forward check agrees (−0.01 HP on turns 0-49 against G6's +0.15); the lost races 30.9 % → 21.9 % of the games, a
  barracks-training from turn 100 on 1.83 → 2.51 HP off the enemy queen, our queen's deaths 9.0 % → 15.6 %; three wins in
  fifteen games against the Gold boss (`docs/arena-uploads.md`, `docs/data/exp-2026-11-16-train-near/`); BOTS' version row
  and the architecture page written for v19
- [x] The next candidate after v19 (2026-11-17, the user's "Да, выбирай"; `docs/data/study-2026-11-17-next-candidate/`):
  v19's 270 Gold games read (the 37 games where giants take four towers or more hold 25 of the 101 losses, the 66 with
  three towers or fewer at turn 100 hold 37; the opponent at four mines before turn 120 marks 35 of the 42 deaths), a
  flood opponent set by parameters (`rival1?GIANTS=0,TOWERS=2,INCOME=15`), 86 pilot arms, a proxy scan of 38 arms read
  to the script's end; chosen: towers in the gaps against a booming opponent on tighter sites (0.530 against v19,
  `rival1` +1.8 pp, the flood opponent +5.3 pp over two development sets; 25 deaths against 52 on the proxy);
  `MINES_FIRST=1` closed (−16.5 pp against the flood opponent)
- [x] The experiment on it (2026-11-17, the user's "Да, начинай"; `docs/data/exp-2026-11-17-press-towers/`): the flags
  `PRESS_TOWER`, `PRESS_MODE`, `PRESS_MINES` with a test; nine arms on six development sets, the predictions held on the
  fresh maps; `SITE_NEAR=100,PRESS_TOWER=220` passes the P2 screen on PV3 block 13 (G0-G6), with the flood opponent
  reported beside the gates; the archers and the gate at three enemy mines left out by the bars written before the runs
- [x] `SITE_NEAR=100,PRESS_TOWER=220` the `current` default and frozen as v20 (2026-11-17, the user's "Да, v20";
  `tools/freeze.py`, which now keeps an older version's own value of a field that changes again; three tests that
  assumed v19's defaults pin them; the bot's code is the screened one)
- [x] v20 in Gold, three uploads (2026-11-17, an exception: S 0.5299 below 0.60; the user's "загрузил 3 загрузки новой
  версии"): placements 23.67, 25.59 (rank 1 of 348) and 24.38, mean 24.55 against v19's 25.09, P1 not clearly worse,
  **v20 selected**, with no gain shown (performance −1.02 ± 0.65); the proxy's forward check agrees by its rule (+0.28 HP
  on turns 0-49 against G6's −0.23, the intervals overlapping by 0.07); our queen's deaths 14.8 % → 10.5 % of the games,
  the own towers at turn 150 4.18 → 4.44, the lost races 23.0 % → 27.8 % with the close ones turning; twelve wins in 24
  games against the Gold boss (`docs/arena-uploads.md`, `docs/data/exp-2026-11-17-press-towers/`); BOTS' version row and
  the architecture page written for v20
- [x] The next candidate after v20 (2026-11-17, the user's "Да, выбирай"; `docs/data/study-2026-11-17-after-v20/`):
  v20's 295 Gold games read (82 of the 113 losses are races, 23 of them lost within 2 HP; 7 of 26 games won against a
  knight barracks built on turn 0 or 1, 62-67 % against the other openings), two local opponents with that opening set
  by parameters (`rush6`, `rush`), seven pilot arms in local games and on the proxy's 2,245 development scripts;
  chosen: towers before the second mine against an early barracks (−3.1 HP on turns 0-49 on the 115 scripts it
  changes, `rush6` +9.6 and +9.3 pp on two sets, no game of the mirror, `rival1`, the flood opponent or `field` changed)
- [x] The experiment on it (2026-11-18, the user's "Да, начинай"; `docs/data/exp-2026-11-18-rush-towers/`): the flag
  `RUSH_TOWERS` with a test; five arms on four fresh development sets, the bars and the form rule written before the
  runs; `RUSH_TOWERS=2` passes P2 as a targeted fix on PV3 block 14 (no map of the mirror changed; G0, `boss`, G4-G6),
  with `rush6`, `rushF` and the flood opponent reported beside the gates; the barracks' wait, one tower and three
  towers left out
- [x] `RUSH_TOWERS=2` the `current` default and frozen as v21 (2026-11-18, the user's "Да, v21"; `tools/freeze.py`;
  four tests that assumed v20's opening pin it; the bot's code is the screened one)
- [x] v21 in Gold, five uploads (2026-11-18, the user's "сделал несколько загрузок"; the first cut short by a second
  paste and kept in the registry without a placement score): the four whole placements select v21 by P1 (not clearly
  worse, both measures the highest so far); the rule acted in 8 of the 371 games and did there what the local games
  showed, so the difference to v20 is the day's, not the rule's; the proxy's forward check agrees; `arena_compare.py`
  reads an upload replaced before its placement ended as cut short (`docs/arena-uploads.md`,
  `docs/data/exp-2026-11-18-rush-towers/`); BOTS' version row and the architecture page written for v21
- [x] The upload cut short stays in the registry as P1 reads it (2026-11-18, the user's "Оставить как есть"; the rule
  is in `.ai/project.md` and `docs/arena-uploads.md`, Procedure, item 11)
- [x] The next candidate after v21 (2026-11-18, the user's "Выбери следующего кандидата";
  `docs/data/study-2026-11-18-after-v21/`): the play's 637 Gold games read (the giant games hold 85 of the 219 losses
  and 53 of the 81 deaths), the Legend corpus through the probe (no archers there; twice our income), a giant boomer
  set by parameters (`rival1?TOWERS=2,INCOME=15,GIANT_TURN=50`), 26 pilot arms on set 1 and the main two on four
  sets, the proxy on the 2,538 development scripts; chosen: archers against the enemy's giants with their gold kept
  from the sighting (+4.71 pp against the giant boomer, +2.19 pp against `rival1`, the mirror unchanged)
- [x] The experiment on it (2026-11-18, the user's "Да, начинай"; `docs/data/exp-2026-11-18-archers/`): five arms on
  four fresh development sets, the bars and the form rule written before the runs; the hold gets a limit of 40 turns
  (an enemy giant barracks trains no giant in 21 of the play's 211 Gold games with one); the flag reduced to `ARCHERS`
  with two tests; `ARCHERS=40` passes P2 as a targeted fix on PV3 block 15 (no map of the mirror changed; G0, `boss`,
  G4-G6), `gboom` +6.26 pp and `rival1` +1.12 pp on the block
- [x] `ARCHERS=40` the `current` default and frozen as v22 (2026-11-19, the user's "Да, v22"; `tools/freeze.py`;
  two tests that assumed a bot without the rule pin it; the bot's code is the screened one)
- [x] v22 in Gold, three uploads (2026-11-19, the user's "Есть 3 загрузки"): 23.41, 25.65 and 22.93, mean 24.00
  against v21's 25.52; P1 not clearly worse by its rule (the mean inside M, the performance 2.6 SE below): **v22
  selected, no gain shown**; the rule acted in 89 of the 270 games, and the 181 games with v21's commands fell as far
  below the play's as the rule's games did, so the rule's own part is about zero (−0.08 ± 1.21 rating points in its
  games); on the arena the opponents answer the archers with more giants and our knights pay 2.8 releases a game;
  the proxy's forward check agrees (`docs/arena-uploads.md`, `docs/data/exp-2026-11-18-archers/`); BOTS' version row
  and the architecture page written for v22
- [x] The next candidate after v22 (2026-11-19, the user's "Да, выбирай"; `docs/data/study-2026-11-19-after-v22/`):
  the play's 696 Gold games read by six analyses and a critic; a giant user that re-trains when its giant dies, as
  Gold's do (`gboomR`, a pilot knob of `FieldBot`); 15 pilot arms on set 1, the leading ones on set 2; chosen: the
  archers retired (`ARCHERS=0`, v21's play; +10.55 pp against `gboomR`, −4.97 against `gboom`, the mirror unchanged);
  a lighter archer rule, a late press and a safe stand do not pay
- [x] The way to the retired archers: a v23 = v22 with `ARCHERS=0` and the safe stand (2026-11-19, the user's "v23 с
  уходом от башен"; `docs/data/exp-2026-11-19-retire-archers/`): a code review of three reviewers corrected the stand
  (at `TOWER_HP` or more, no threat, the reach along the ring, the overlap clause in the hold only); P2 as a targeted fix
  on PV3 block 17 (block 16 held the first form): S 0.5015 with 1.1 % of the mirror's maps changed, `boss`, `field`
  and the flood opponent level, `rival1` −0.41 pp, G6 +0.000; `gboomR` +9.34 pp, `gboom` −5.35 pp
- [x] `ARCHERS=0,SAFE_STAND=3` the `current` defaults and frozen as v23 (2026-11-19, the user's "Да, v23";
  `tools/freeze.py`; `CgAttributeTest`'s v16 artifact spells out `SAFE_STAND=0`)
- [x] v23 in Gold, three uploads (2026-11-19, the user's "Есть 3 загрузки"): P1 not clearly worse over v22, **v23
  selected, no gain shown**; v23 printed v21's commands in all but the safe stand's few games, and in the giant games
  the retirement did no better than v22's archers that morning, though the opponents trained fewer giants; the proxy's
  forward check agrees (`docs/arena-uploads.md`, `docs/data/exp-2026-11-19-retire-archers/`, On the arena); BOTS'
  version row and the architecture page written for v23
- [x] The next candidate after v23 (2026-11-19, the user's "Да, выбирай"; `docs/data/study-2026-11-19-after-v23/`):
  the towers the giants take in the play's Gold games; the giant guard (the queen tops up the tower a giant breaks)
  refuted in every active form against the giant users, its gentle form nearly empty; the kiting rollout's fan and
  horizon swept on two development sets and the proxy; chosen: `KITE_SIM=2,KITE_SIM_TOP=24` (all headings on two turns)
- [x] The kiting rollout on two turns over the whole fan through P2 (2026-11-19/20, the user's "Да, запускай";
  `docs/data/exp-2026-11-19-kite-fan/`): PV3 screen block 18, S 0.5363 against v23, `rival1` +3.96 pp, `field` and
  `boss` level, G6 −0.985 HP on turns 0-49, G0 by quiet repeats; the artifact's longest later turn 17-20 ms: the local
  champion by P2, below the 0.60 upload recommendation
- [x] `KITE_SIM=2,KITE_SIM_TOP=24` the `current` defaults and frozen as v24 (2026-11-20, the user's "Да, v24";
  `tools/freeze.py`; `StrategyParamsTest.kiteSimPlaysThePlansOutOnBothSeats` spells out v17's rollout)
- [x] v24 in Gold (2026-11-20, the user's exception): two pastes while CG's queue stalled, the second promoted to
  **Legend**; P1 keeps the promoted candidate, **v24 selected**; the Gold games recovered from the opponents' battle
  lists after the promotion had emptied ours (`docs/arena-uploads.md`, Twenty-second candidate)
- [x] v24's Legend baseline: the second placement in Legend (2026-11-21, the user's paste; `docs/arena-uploads.md`,
  v24 in Legend, upload 4)
- [x] The noise margin Legend's verdicts use: Bronze's, as in Silver and Gold (2026-11-21, the user's decision;
  `docs/arena-uploads.md`, Legend noise margin)
- [ ] The archer code is still in the artifact
- [ ] The proxy for Legend (PV8, the user's decision): PV1-PV7 lapsed with the promotion; until a revision P2's
  candidates are developed and screened but not promoted
- [ ] From v21's Gold games, still open: the knight barracks of turns 2-5 that stands after our second mine (the
  rule does not answer it; one opponent's games, decided by a point or by the seat; the standoffs of the study of
  2026-11-18 have no lever and no local opponent), the second mine's wait after the two towers stand
- [ ] The economy against the top of Legend's (the same study, finding 3): the third mine on turn 91 against 31, the
  towers at 600 HP against 480, the income 4.2 against 6.9 at turn 50; `INCOME_TARGET`, `MINES_FIRST`, `DEAD_HP` and
  `TOWER_HP` all lose locally: a design, not a parameter
- [ ] From v20's Gold games (`docs/data/exp-2026-11-17-press-towers/`, On the arena): the queen under an enemy tower's
  fire (four races lost by less than the towers took, and v19 commands the same there; since v23 the safe stand moves
  her off a full tower's top-up with no knight near, which acted in few of its Gold games); the equal scores as player
  1 (ranked losses: seven of v20's eleven; CG ranks player 0 first in all 84 known games; v21 has seven more such
  losses, v22 five and v23 six) and the close races (25 won and 37
  lost within 5 HP for v20; 51 and 27 for v21 with the same play, so that turn was chance)
- [ ] The user's decision on the flood opponent in P2's panel (a PV8): a named spec; a gate, or the benefit's evidence;
  the giant boomer of 2026-11-18 beside it
- [ ] Also on record: the gate at three enemy mines (`PRESS_MINES=3`: level over v21 on the set 1 of the study of
  2026-11-18); the wider kiting rollout (`KITE_SIM_TOP=16`: −0.37 HP on turns 0-49 on the proxy,
  +4.4 pp against the flood opponent) once its worst turn is cut from 28.6 ms; the 31 races lost with four towers or
  more (the boss's games) have no lever yet; the proxy's points per HP need a lever-specific reading
- [ ] Riders and the backlog from the same study: `TRAIN_END` (the end-of-game single release, about +0.15 points),
  `KITE_SIM` over more headings on a work budget, late mines off the knights' line, the defence rule's site, a giants'
  answer with an opponent calibrated on v17's giant games (`synth.ranked_backlog`)
- [x] `KITE_SIM` (2026-11-14, the user's "Да, KITE_SIM"; `docs/data/exp-2026-11-14-kite-sim/`): the kiting step by a 3-turn
  `Rules` rollout; `KITE_SIM=3` passes the development bar and the proxy and the P2 screen on screen-pv3 block 10: the local
  champion by P2
- [x] `KITE_SIM=3` the default and frozen as v17 (2026-11-14, the user's "Да, v17"; `tools/freeze.py`, commit f415b14, master
  fast-forwarded; artifact `80e4081d`)
- [x] v17 in Gold, three uploads (2026-11-14, an exception; the user's "Прогнал 3 загрузки"): P1 against v16 not clearly
  worse, **v17 selected** (`docs/arena-uploads.md`)
- [x] What `KITE_SIM` did on the arena, the proxy's first forward check (2026-11-15, the user's "Да, замерь";
  `docs/data/study-2026-11-14-v17-kiting/`)
- [x] P2 amended (2026-11-14, the user's decision): the final evaluation on a fresh block only when several arms were
  screened on one block; otherwise the screen is the evaluation (`.ai/project.md`, `docs/local-screen.md`)
- [x] The freeze in one command, `tools/freeze.py` (2026-11-14, the user's decision): the copy, the snapshot, the factory
  and lists, the version-chain tests, the targeted tests, the identity, `submit` with a 30-map `procCheck` and `playsAs`,
  the DEVLOG and STATUS lines, the commit after a clean-export rebuild, the fast-forward of master; 9 unit tests, a dry run
  on the repository; the next freeze uses it
- [x] The records at a freeze (2026-11-14, the user's decision): DEVLOG and STATUS only; BOTS' version row and the
  architecture page when the version is selected by P1 (`.ai/project.md`, the records row)
- [x] Merge the branch `claude/happy-northcutt-76f8b5` into master (2026-11-11, the user's "Да, влей"; fast-forward
  to 03a16bc) and check the main checkout for v15's upload (the tests, the artifact rebuilt from master, the tool's
  steps before the paste)
- [x] v15 in Gold, two uploads (2026-11-11, an exception, S 0.551 below 0.60): agents 6871160 and 6871202, placements
  21.87 (rank 19/351) and 21.05 (rank 34/351), SAME 180/180. P1 against v14: mean 21.46 against 22.61, not clearly
  worse, **v15 selected**; the arena does not show the local gain (`docs/arena-uploads.md`)
- [x] v15 in Gold, a third upload (2026-11-11 20:03): agent 6873629, placement 23.76 (rank 8/350, our best in Gold),
  SAME 90/90, against the strongest field met (54 games against 22 and up); the first game against the Gold boss
  (27.37), lost 29:55. v15's baseline: mean 22.23 on three placements, −0.38 against v14, not clearly worse
- [x] What v15's rule did on the arena, on its 180 Gold games beside v14's (2026-11-11, the user's "Да, измерь";
  `docs/data/study-2026-11-11-v15-sites/`): the sites and the ladder are the local ones, the cover on contact turns
  and the HP did not move beyond noise; most of the knights' damage falls before turn 50 or where no tower line
  stands
- [ ] After it: the economy with the queen's dead
  turns (mines and upgrades under cover, a staged income target), and a rival whose barracks stand forward as the local
  model of the Gold midgame (the study's sections 7 and 8; the first-wave cap stays parked,
  `docs/data/exp-2026-11-09-meet-waves/`). The v15 measurement sizes the openings: of the 19.5 HP a game the queen
  loses to knights in Gold, 8.0 fall before turn 50 and 5.1 where two own towers or fewer stand. From the tower-sites
  experiment (the class these act on holds 1.0 HP a game on the arena): a heavier weight or both measures on a
  fresh block, the same measure for the defence rule's and the touch rule's towers
- [ ] Housekeeping before the artifact runs out of room (v15's has 97,864 of 100,000 characters with every flag that is off):
  retire the rejected flags with their tests, by a decision (the common rules, "Retire rejected/parked code")
- [ ] Companion flags for the same artifact: the TRAIN_SYNC release at the end of the game and at a kill shot; the
  enemy-range guard on the flight and the idle pump (a targeted fix); per-seat scores in `tools/bench_pair.py` (same study)
- [ ] After the walks are safe: the economy step (mines far from the home corner, no idle pumping after the ladder; the
  opponents reader of the same study)
- [x] Organize our arena replays by version, league and upload; downloaders use the registry (`docs/arena-uploads.md`, Replay storage)
- [ ] Find the gap (older item): the 77 lost placement games of v01's three uploads (`replays/arena/v01/bronze/upload-<NN>/games`,
  manifests `docs/data/arena-<agent>-games-2026-10-29.json` for 6823071, 6823455 and 6824680)
- [x] Queen stalls when a site blocks the straight path to a far BUILD target (worst 43 turns): flag
  `UNSTICK` (off by default), tests on two captured positions, `stallScan`; passed P2 as a targeted fix
  on screen block 0 (`docs/data/exp-2026-10-30-unstick/`)
- [x] Adopt UNSTICK into the local champion: default 1, v02 frozen (2026-10-30, the user's call)
- [x] v02 on the arena under P1 (agents 6826276 and 6827094; the user's choice, below P2's S ≥ 0.60
  recommendation): not clearly worse, so v02 is selected, with no gain either: it played as v01 in most
  games (`docs/arena-uploads.md`)
- [ ] Slow slides along a site: UNSTICK with steps under 5 counted as standing changed 13.6 % of the
  development maps (S 0.507 there), a strategy candidate
- [ ] Remaining 1-2 turn stalls on BUILDs towards towers (fleeing, or idling at home)
- [ ] Stalls UNSTICK misses because a unit blocks the queen: the sites-only prediction sees a step, while
  her own knight stops it (v02, 3 games of 4000 on block 400000). Idea: also treat a BUILD that left her
  in place on the previous turn as stuck
- [ ] TRAIN choice respecting the 30-creep cap (only matters with more than one barracks)
- [ ] Seat asymmetry in greedy self-play (player 0 won 187, player 1 110 of 300 games): bot
  tie-breaks or rules? On the arena too: v01 won 63 of 96 games on seat 0 and 40 of 84 on seat 1 over
  its three placements, against fields of similar strength (opponents' median 17.46 and 17.42); adjusted
  for the opponent's score and the upload, seat 1 costs about 1.1 rating points (z ≈ -2.3,
  `docs/data/noise-2026-10-30/noise.txt`)
- [ ] Runner, before the next upload (each changes the artifact): the fallback answers before it
  prints the stack trace; the warm-up bot gets its own Params and `init`; a testable game loop so the
  fallback and the turn deadline get unit tests; optionally count the warm-up cap from JVM start
- [ ] Before any bot simulates with `Rules`: keep the global seat in `InputReader` (the build-conflict
  parity depends on it)
- [x] The architecture page checked against v08's code and rewritten (2026-11-05, `docs/DEVLOG.md`)
- [ ] Code quirks found by that check (`docs/bot-architecture.html`, «Особенности кода»): P2 candidates,
  except the −180° duplicate and the warm-up, which do not change the play (the warm-up can join the runner
  item above)
- [ ] Stale comments and records found by that check (`docs/DEVLOG.md`, 2026-11-05): the javadoc of
  `MainBot` and `kite`, `Params` ranges, `CGRunner.warmUp`, test comments and `CGRunnerTest`'s second
  configuration; the flags table and test names in `docs/BOTS.md`; the marker row of `.ai/project.md`
- [ ] Optional: warm `nextInt` and the println path past their JIT thresholds (bursts up to 20 ms on
  one slow core at turns 24-26, 127, 191)
