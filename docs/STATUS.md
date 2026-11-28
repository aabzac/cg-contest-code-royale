# Status

The current state only; replace lines here, do not append history. Where the rest lives: uploads and
artifacts `docs/BOTS.md`, P1 comparisons and the noise margin `docs/arena-uploads.md`, history and
evidence `docs/DEVLOG.md`, the backlog `docs/PLAN.md`, a short Russian summary for the user
`docs/SUMMARY.md`, the current bot's rules `docs/bot-architecture.html`, the steps from v01 to Legend
`docs/road-to-legend.html` (both Russian pages). The history this page held until 2026-10-30: `git show 60f0b59:docs/STATUS.md`.

- Date: 2026-11-21. Phase 3 (strength). Game: Code Royale, permanent multiplayer arena (`code-royale`),
  no deadline. League: **Legend** since 2026-11-20 05:55 (CG promoted v24 upload 2, agent 6911844, from Gold; CG's
  Legend agent 6912091 has the same submission; its placement 23.44, rank 76 of 129; `docs/arena-uploads.md`,
  Twenty-second candidate). v24's Legend baseline (2026-11-21): 23.44 and 22.19 (ranks 76 and 83 of 129), mean 22.82,
  performance 22.69 ± 0.43 (Legend's scale 2.96; `docs/arena-uploads.md`, v24 in Legend, upload 4). **PV1-PV7 lapse
  with this league change**: P2's candidates are developed and screened but not promoted until the proxy is revised
  for Legend (a PV8: the panel's coverage of Legend, the user's decision). Legend's verdicts use Bronze's M 2.46 (the
  user's decision of 2026-11-21); its own, 1.77 on 1 df from v24's pair, is context. Gold, 2026-11-07 to
  2026-11-20 (CG promoted v11 upload 2 after its Silver placement, 21.74, rank
  1/200; CG's Gold agent 6857463 was made at 03:48). PV3 and PV4 lapsed with that league change; **PV5**
  (2026-11-07, the user's decision on `docs/data/study-2026-11-07-gold/`) renews the proxy for Gold with the panel and
  gates unchanged, so P2 candidates can be promoted again. v11's Gold baseline:
  18.13 and 16.03 (ranks 119 and 256 of 351), mean 17.08, performance 16.92 ± 0.50 (Gold's scale 3.10). Gold's
  verdicts use Bronze's M 2.46 (the user's decision of 2026-11-07); its own, 2.97 on 1 df, is context. Before: Silver from 2026-11-03 23:46 (CG promoted v08 upload 2); the Bronze
  and Silver scores stay in their leagues. PV1/PV2 lapsed with the change to Silver; **PV3** (2026-11-05, the user's decision on the Silver
  study's proposal, `docs/data/study-2026-11-05-silver/`) renews the proxy for Silver. P2's blocks are now
  strided (`screen-pv3` and `evaluation-pv3` in `docs/data/seed-ledger.json`, which holds the next blocks), so every
  block plays all 16 starting HPs. Giants and the late game of strong economies are recorded as
  unrepresented, and candidates that depend on them are judged by the arena (`docs/local-screen.md`, PV3).
  **PV4** (2026-11-06, the user's decision) adds the rival R0 as gate G5 (spec `rival`). P2's gates are
  G0-G5, kept for Gold by PV5 (2026-11-07); **PV6** (2026-11-14, the user's decision) puts the rival R1 (`rival1`) in
  R0's place as G5. Since 2026-11-14 (the user's decision) the final evaluation runs only when several arms were screened on one block, a freeze is one command (`tools/freeze.py`), and BOTS' version row and the architecture page follow the selection by P1.
  **PV7** (2026-11-15, the user's decision) adds gate G6: the arena replay proxy on the selected version's Gold games,
  the candidate's HP to knights on turns 0-49 at most 0.5 above the control's (`docs/local-screen.md`, `tools/proxy_pair.py`,
  `docs/data/pv7-2026-11-15/`).
- Next step: **the proxy for Legend**, the user's call.
  - A revision of the proxy for Legend (PV8) before any P2 candidate is promoted. On the 204 Legend scripts of v24's
    two placements, the replay proxy's step for v24 repeats G6's: −0.83 HP to knights on turns 0-49 (−1.21..−0.45),
    against −0.985.
  - **v24's Legend baseline stands** (2026-11-21): 23.44 and 22.19, mean 22.82, performance 22.69 ± 0.43 over 220
    games. The second placement met a weaker field (opponents' median 21.07 against 23.91) and lost 9 of its 33 games
    against players below 20, 7 of them deaths (`docs/arena-uploads.md`, v24 in Legend, upload 4).
  - Legend's verdicts use Bronze's M 2.46 (the user's decision of 2026-11-21): the next Legend candidate rolls back
    early below 17.89 (`docs/arena-uploads.md`, Legend noise margin).
  - **v24 is the selected version by promotion** (2026-11-20; P1 item 8): its second Gold paste was promoted to
    Legend, and the Legend agent placed 23.44, rank 76 of 129 (`docs/arena-uploads.md`, Twenty-second candidate).
  - In Gold, on the 90 games
  recovered from the opponents' battle lists after the promotion had emptied ours, it won 69 (performance 27.89 ± 0.93
  against v23's 24.41 ± 0.48, which may lean high); the code SAME in all 310 games of Gold and Legend; **no timeout of
  ours** in them,
  though the artifact's longest later turn locally is 15.7-29.4 ms over five idle runs against v23's 11.1-11.2 (DEVLOG,
  "After the v24 freeze"). The proxy's forward check is not readable by its rule (88 Gold scripts, 100 needed); as
  context it agrees with G6 in Gold and in Legend. v24 = v23 with the kiting rollout on two turns over the whole fan
  (`KITE_SIM=2,KITE_SIM_TOP=24`; `docs/data/exp-2026-11-19-kite-fan/`, chosen by
  `docs/data/study-2026-11-19-after-v23/`). On PV3
  screen block 18 (2026-11-20): S **0.5363** (0.5218..0.5507) against v23, 1,990 of 2,000 maps changed; `boss` 1.0000
  against 1.0000, `field` −0.16 pp, `rival1` **+3.96 pp** (+2.65..+5.28); G6 on v23's 268 Gold scripts **−0.985 HP to
  knights on turns 0-49** (−1.315..−0.655; 0-99 −1.30); G0 by quiet repeats at 2 threads (the `field` series twice);
  beside the gates the flood opponent +1.92 pp, `gboomR` −0.60. The artifact's longest later turn in procCheck 17.3-20.0
  ms against v01, `boss` and `rival1` (the experiment's bar 25; v23's 9.1). One arm on the block, so the screen is the
  evaluation; below the 0.60 upload recommendation, so an upload is an exception. Expected (inferred) +0.3..+0.9 rating
  points. The study before it: in the pilot over two development sets the mirror +3.73 pp, `rival1` +1.73, the flood
  opponent +3.12; on the replay proxy's 2,245 third-party scripts −0.83 ± 0.11 HP on turns 0-49, 28 deaths against
  v23's 40; a kiting turn's work 1.85 × v23's. **The giant guard is refuted** there: the queen topping up the tower a giant breaks saves towers (6.47 → 5.22 a giant game against
  `gboom4`) and loses the game (−1.9 to −18.4 pp against the giant users, income and deaths worse). P1 requires
  nothing: v23 is the selected version. v23 = v22
  with the archers retired and the safe stand (`ARCHERS=0,SAFE_STAND=3`) placed three times in Gold on 2026-11-19, in the
  evening: 24.31, 23.14 and 25.51, mean 24.32 against v22's 24.00; P1 "not clearly worse" (+0.32 against −M −2.46;
  performance +0.22 ± 0.68 against −2 SE −1.35), so v23 is the selected version, with no gain shown
  (`docs/arena-uploads.md`, Twenty-first candidate; `docs/data/exp-2026-11-19-retire-archers/`, On the arena). v23
  printed v21's commands in 266 of the 270 games (the safe stand acted in 4): its placements are the play's of v20 and
  v21 on another day (the ten average 24.87, SD 0.99). **The retirement's local reason did not show**: in the 95 games
  with an enemy giant barracks v23 won 49.5 % with 35.8 % deaths, v22 the same morning 50.5 % with 33.0 %; the
  opponents trained fewer giants (2.16 a giant game for 2.74) and our knights came back (+1.86 releases a game there),
  as the study of 2026-11-19 and `gboomR` (+9.34 pp locally) had it, but the own towers lost to giants rose (4.08 a game
  for 3.30); the class split gives the retirement −1.14 ± 1.40 rating points in the giant games, unresolved. The
  proxy's forward check agrees (+0.000 HP on turns 0-49 on v23's 268 scripts against G6's +0.000). On record for the
  next candidate: neither giant answer shows a gain on the arena, and both calibrated local giant users (`gboom` for the
  archers, `gboomR` against them) read the question by more than the arena does; the safe stand is too rare to judge
  (4 games; +11 HP to enemy towers there by the proxy); the archer code is still in the artifact (97,304 of 100,000
  characters). v22 = v21 + archers against the enemy's giants placed three
  times in Gold on 2026-11-19: 23.41, 25.65 and 22.93, mean 24.00 against v21's 25.52; P1 "not clearly worse" by its
  rule (−1.52 against −M −2.46; performance −1.66 ± 0.64 against −2 SE −1.28, and P1 asks for both), so v22 was the
  selected version until v23's placements that evening, with no gain shown. The rule's own part on the arena is −0.08 ± 1.21 rating points in its 89
  games (`docs/data/exp-2026-11-18-archers/`, On the arena): the opponents trained 2.74 giants a giant game for 2.08,
  our knight releases fell by 2.8 a game with a giant barracks, the opponent's income at turn 100 rose from 6.0 to
  8.6, our queen's deaths there were 33.7 % against 25.1 %. From the study of 2026-11-18, still on
  record: the top of Legend trains no archers and has twice our income (6.9 at turn 50 against 4.2; its third mine
  on turn 31, ours on 91), and every existing knob toward that economy loses locally by 1-18 pp; eight races in 637
  games are lost by less than enemy towers took; the standoffs (29 losses, 22 by two points or fewer) have no lever
  and no local opponent. The candidate's local record (2026-11-18): once an enemy giant barracks stands or an enemy
  giant is out, an archer barracks on the covered free site nearest the queen, one release of archers a giant before
  the knights, the knights' 100 gold kept from the sighting for up to 40 turns; +6.28 pp against `gboom` and +2.74 pp
  against `rival1` on 2,000 fresh maps with no map of the mirror changed, own towers lost to giants 4.26 → 1.75 a
  giant game and our queen's deaths 28.2 % → 18.0 % against `gboom`; a targeted fix by P2 on PV3 screen block 15
  (the local champion, below). v21 = v20 + towers before the second mine against an early barracks was on the arena
  and selected from 2026-11-18 to 2026-11-19 (
  `docs/data/exp-2026-11-18-rush-towers/`, chosen by `docs/data/study-2026-11-17-after-v20/`): once an enemy knight
  barracks has been seen by turn 30, the second mine waits until two own towers stand (`RUSH_TOWERS=2`). Five Gold
  uploads on 2026-11-18; the first was cut short by a second paste after 82 seconds (11 games, no placement), the
  other four placed at 24.78, 26.09 (rank 1 of 347, the best so far), 25.16 and 26.03, mean 25.52 against v20's
  24.55; P1 "not clearly worse" (+0.97 against −M −2.46; performance +1.23 ± 0.62 against −2 SE −1.24), both measures
  the highest so far. **The difference to v20 is not the rule's**: v20 would print the same commands in 363 of the
  371 games, so the seven placements of v20 and v21 are one play's (mean 25.10, SD 0.89: v19's mean). The rule acted in
  8 games (the opening it answers came four times less often than on v20's day): 7 won where v20 won 9 of its 29 such
  games, no HP lost to knights before turn 25 (v20: 4.55), two own towers at the first contact in each; its price
  there was the second mine at turn 31.5 and about 40 gold less by turn 100. **The proxy's forward check agrees**
  (`forward.json` there): −0.12 HP to knights on turns 0-49 (−0.22..−0.01) on v21's own 367 scripts against G6's −0.44
  (−0.67..−0.21), the same sign, smaller with the opening's share. P2 had passed the version as a targeted fix (no
  map of the mirror changed; `rush6` +7.19 pp; about +0.3 points expected, inferred from v20's 26 such games). **What
  the games add to the candidates** (`arena.txt` there): the knight barracks of turns 2-5 that the rule does not
  answer because it stands after our second mine (43 games, 39 of them NitMpez's: 29 won, 12 of the 14 lost races
  within 5 HP, and nine of v21's thirteen equal scores; neither side loses HP there); the equal scores as player 1
  (seven ranked losses again; CG ranks player 0 first in all 75 known games); the second mine's wait after the two
  towers stand (to turn 31.5 in the rule's games); our queen's deaths (14.4 % of the games, 20 of the 52 against one
  opponent, Nagatsuka_Akiya, and 34 with enemy giants). The same play on another day also shows that the turn of the
  close races in v20's uploads was chance (51 won and 27 lost within 5 HP; v20 had 25 and 37). **The upload cut
  short** stays in the registry as the follow tool wrote it; P1 reads it as an upload without a placement score
  (`docs/arena-uploads.md`, Procedure, item 11; `tools/arena_compare.py`), by the user's decision of 2026-11-18
  ("Оставить как есть"; P1 in `.ai/project.md`). Also on record from the study of 2026-11-17: no rule moves the
  queen out of an enemy tower's range. v20 = v19 + towers in the gaps on tighter sites was on the arena and selected
  from 2026-11-17 to 2026-11-18 (`docs/data/exp-2026-11-17-press-towers/`, chosen by
  `docs/data/study-2026-11-17-next-candidate/`): while the opponent holds four mines or more, after the first-wave
  window and with two to five own towers, the queen takes the covered free site within 220 of her where `LADDER_CLEAR`
  would hold her or before the ladder's own tower site, and the tower sites' weight on the standing towers is 100
  instead of 50. Three Gold placements on 2026-11-17, 23.67, 25.59 (rank 1 of 348, the best so far) and 24.38, mean
  24.55 against v19's 25.09; P1 "not clearly worse" (−0.54 against −M −2.46; performance −1.02 ± 0.65 against −2 SE
  −1.30). **The arena shows no gain**: both measures are below v19's, inside the noise of three placements (−0.64 ± 0.68
  on the placement games alone; 0.4 of the −1.02 is the 55 games after the placements, all against one player's
  successive versions). P2 had passed the version without recommending the upload (S 0.5299, `rival1` +1.90 pp, the
  flood opponent +4.59 pp; +0.3..+0.8 points expected, inferred). **The proxy's forward check agrees by its rule,
  barely** (`docs/data/exp-2026-11-17-press-towers/forward.json`): on v20's own 293 scripts +0.28 HP to knights on turns
  0-49 (−0.02..+0.59) against G6's −0.23 (−0.50..+0.04); the intervals overlap by 0.07 and the signs differ. What the
  rules did on the arena (`arena.txt`, `arena-more.txt` there): v19 would command otherwise in 232 of the 295 games,
  the first time at turn 45 (median); with the gate open the hold's turns at a covered free site go to a tower (1.62
  turns a game against 0.11); own towers at turn 150 4.44 against 4.18 (+0.26, +0.03..+0.48); our queen's deaths fall
  from 14.8 % of the games to 10.5 % (−4.3 points, −9.6..+1.1; 27.3 % → 22.7 % against a booming opponent); the lost
  races rise from 23.0 % to 27.8 % (+4.8, −2.4..+11.6), and the close ones turn: 25 won and 37 lost within 5 HP against
  51 and 27. Against the nine opponents both met, at v20's mix, the wins are the same (51.6 % against 51.1 %) with
  deaths turned into lost races; against the rest of the field 72.9 % against 81.8 % (140 games against 95 players, 88
  against 58), 17 of the 29 lost races there by 5 HP or less. v20 met a field 0.94 rating points weaker than v19's
  (upload 1's median 20.95) and beat the Gold boss twelve times in 24 games (v19 three in fifteen). **What the games
  add to the candidates**: the queen under an enemy tower's fire (she stood at an own tower inside an enemy tower's
  range for 14 to 41 turns in four of v20's races, and four races were lost by less than the towers took; v19 commands
  the same there, and no rule moves her out); the equal scores (eleven in 295 games, seven of them losses as player 1;
  CG ranked player 0 first in all 55 games known then) and the close races. The proxy cannot count deaths on a version's own
  scripts (each version dies less on the other's: `proxy-home.txt` of the study). v19 = v18 + the nearest barracks
  training alone was on the arena and selected from 2026-11-16 to 2026-11-17 (`docs/data/exp-2026-11-16-train-near/`, chosen by
  `docs/data/study-2026-11-16-next-candidate/`): once two own knight barracks stand, only the one nearest the enemy
  queen trains, as soon as it is idle and has its 80 gold, and the defence rule's radius is 700 instead of 500. Three
  Gold placements on 2026-11-16, 24.86, 25.55 (the best so far) and 24.86, each rank 3 of 348, mean 25.09 against v18's
  23.67; P1 "not clearly worse" (+1.42 against −M −2.46; performance +1.39 ± 0.60, 2.3 SE). It was the first Gold
  candidate P2 recommended for upload (S 0.6000 against v18, `rival1` +8.92 pp), and the arena moved by about the local
  size: +1.4 points, inside the study's +0.5..+1.5. **The proxy's forward check agrees**
  (`docs/data/exp-2026-11-16-train-near/forward.json`): on v19's own 266 scripts −0.01 HP to knights on turns 0-49
  (−0.21..+0.20) against G6's +0.15 (−0.03..+0.32); the rule acts after the proxy's horizon. What the rule did on the
  arena (`docs/data/exp-2026-11-16-train-near/arena.txt`, `arena-more.txt`): v18 would command otherwise in 203 of the
  270 games, the first time at turn 102 (median); from turn 100 on a barracks-training takes 2.51 HP off the enemy queen
  against 1.83, from 826 away against 869; the lost races fall from 30.9 % of the games to 21.9 % (−9.1 points,
  −16.2..−1.6); our queen's deaths rise from 9.0 % to 15.6 % (+6.5, +1.1..+12.2), mostly the field's: 22 of the 42
  against two players met 44 times (v18 20 times), and at v19's mix of the opponents both met five times or more v18's
  rate is 14.8 % against v19's 17.7 %. v19 met a field 0.86 rating points stronger than v18's (76 % of its games against
  players rated 22 or more) and beat the Gold boss three times in fifteen games. Candidates on record after
  v20 (`docs/data/exp-2026-11-17-press-towers/`, `docs/data/study-2026-11-17-next-candidate/`): the gate at three
  enemy mines (`PRESS_MINES=3`, one parameter over v20, on fresh sets); the archer answer to giants (an
  archer barracks once an enemy giant barracks stands: on top of the candidate `rival1` +2.44 pp on 2,000 fresh maps and
  own towers lost to giants 0.98 a game against 2.48, but 11 deaths against 9 on the proxy's giant scripts, 9 of them
  scripts where v19's queen lives: the barracks' walk and site are the question); a wider kiting rollout (`KITE_SIM_TOP=16`: −0.37 HP on turns 0-49 on the proxy,
  +4.4 pp against the flood opponent, but a worst turn of 28.6 ms against 10.0); the backlog of
  `docs/data/study-2026-11-15-next-candidate/` (`TRAIN_END`, late mines off the knights' line, the defence rule's
  site). Closed: `MINES_FIRST=1` (−16.5 pp against the flood opponent; its 2.4 HP of the opening cost 16 % of the gold
  and 3 HP dealt against `rival1`). v18 = v17 + the second tower
  before the first wave was selected on 2026-11-16 until that evening: three Gold placements, 23.45, 24.05 and 23.50,
  mean 23.67 against v17's 23.06 (+0.61; performance +0.44 ± 0.61), its forward check agreeing with G6 (−1.95 HP on
  turns 0-49 against −2.34; `docs/data/exp-2026-11-15-wave-lead/`); its points came at a third of the proxy's expected
  +1.53: the Gold steps' 0.67 points per HP does not carry over to a lever that buys tempo with tower HP.
  The retro check of the rule passes all six Gold steps v12-v17, and the forward check agrees with each
  (`docs/data/pv7-2026-11-15/`). **The proxy's first forward check** (2026-11-15,
  `docs/data/study-2026-11-14-v17-kiting/`): on local games whose true step is known
  every estimate the proxy makes reproduces it to 0.02 HP on turns 0-49 (third-party scripts near and far, both half-real
  halves); on the arena v17's HP step agrees with the prediction (−0.99, −2.43..+0.42, against −1.12) without being
  resolved at the placement level; the proxy's step on v16's scripts matches the prediction (−1.35) and on v17's own is
  larger (−2.02: v17's opponents or a players' home-script bias, not told apart); the rating moved about as predicted
  (+1.00 ± 0.59 and +1.39 against +1.2). Untested: players' reactions, the deaths,
  candidates that change the opponents' early game. v17 = v16 + `KITE_SIM=3` was selected 2026-11-14 to 2026-11-16: three
  Gold placements on 2026-11-14, 22.49, 22.84 and 23.84 (rank 5/349, the best so far), mean 23.06 against v16's 21.66; P1
  "not clearly worse" (+1.39 against −M −2.46; performance +1.00 ± 0.59), about the size the proxy had put on it before the
  upload (+1.2, an inference). The next P2 candidates are screened against v23 (until a freeze); the next screen block
  is 19, the next evaluation block 6. The arena replay proxy `cgCounter` (2026-11-14, `docs/data/study-2026-11-14-replay-proxy/`): our bot
  live in its seat against the recorded commands of the real Gold opponents, 1,368 scripts of v11-v16, judged at H = 50;
  its five steps correlate −0.92 with the arena's (about 0.67 points per HP saved on turns 0-99); it cannot judge the
  deaths, the economy after turn 100, the giants or the offence. Candidates on record (`docs/PLAN.md`, phase 3; Waiting on
  the user, below): the first 50 turns (8.0 of the 19.5 HP a game v16's queen lost to knights) and the turns with two own
  towers or fewer standing (5.1); what the tower-sites experiment left untried; the hold's spot after an errand (the
  measurement of v16's games, `docs/data/study-2026-11-14-v16-mines/`). Refuted on 2026-11-14: the forward first barracks
  (`docs/data/study-2026-11-14-next-step/`: the arena association is the site's lateral offset, not its forwardness) and
  the hold at her tower against the first wave (`docs/data/exp-2026-11-14-first-wave-hold/`, on the development seeds;
  the one variant not run then, `WAVE_TOWER_HP` triggered by the wave's distance, is v18's rule). The off flags left `current` and the
  artifact on 2026-11-14 (`docs/data/exp-2026-11-14-retire-flags/`); v20's artifact has 91,500 of 100,000 characters.
- Local champion and `current` defaults: **v24** = v23 with the kiting rollout on two turns over the whole fan (every
  heading that passes v08's binding, at most 24 rather than the 8 best by v08's static score, and standing still
  played out for two turns rather than three) (KITE_SIM=2, KITE_SIM_TOP=24), frozen 2026-11-20 by the user's decision
  (`cr.bot.v24.GreedyBot`, `versions/v24.properties`; `MainBotTest.withDefaultsCurrentPlaysAsV24`). P2: S 0.5363
  against v23 on screen block 18, boss 0, field -0.16 pp, rival1 +3.96 pp, G6 -0.985 HP to knights on turns 0-49
  (docs/data/exp-2026-11-19-kite-fan). Artifact `f652c3f4…` (97305 chars of 100000, build `dbd44887`, config
  `4327692a`; the kept copy `artifacts/f652c3f4/Player.java`); procCheck against v01 on 30 maps: 60/60 identical to
  current, 60 wins, 0 timeouts, max first turn 246.7 ms, later 29.4 ms; playsAs v24: 6 of 6 games the same, told from
  24 other versions. Frozen by `tools/freeze.py`; BOTS' version row and the architecture page follow the selection by
  P1. The next P2 candidates are screened against v24.
- Previous local champion: v23 (2026-11-19 to 2026-11-20) = v22 with the archers retired and the safe stand (v22's archer rule
  off, v21's play against the giant users; with no enemy knight near, the queen tops up an own tower at 700 HP or more
  from the nearest point of its touch ring outside every enemy tower's range, and LADDER_CLEAR's hold keeps no spot
  inside one) (ARCHERS=0, SAFE_STAND=3), frozen 2026-11-19 by the user's decision (`cr.bot.v23.GreedyBot`,
  `versions/v23.properties`; `MainBotTest.withDefaultsCurrentPlaysAsV23`). P2: a targeted fix: S 0.5015 against v22 on
  screen block 17 with 1.1 % of the mirror's maps changed, boss 0, field 0.00 pp, rival1 -0.41 pp, gboomR +9.34 pp
  (docs/data/exp-2026-11-19-retire-archers). Artifact `db9904cb…` (97304 chars of 100000, build `9c243aa5`, config
  `6828023e`; the kept copy `artifacts/db9904cb/Player.java`); procCheck against v01 on 30 maps: 60/60 identical to
  current, 60 wins, 0 timeouts, max first turn 176.1 ms, later 9.1 ms; playsAs v23: 8 of 8 games the same, told from
  23 other versions. Frozen by `tools/freeze.py` (commit f845fc8, with `--no-merge`; master fast-forwarded to it and to
  b3fcfa9 on the user's word; the full suite in the main checkout 184 tests, 0 failures; `submit` there rebuilt the
  same bytes, so the main checkout's `build/submit/Player.java` is v23's artifact). Uploaded three times on 2026-11-19
  and selected by P1 (below), with no gain shown, so BOTS' version row and the architecture page are written. The next
  P2 candidates are screened against v23.
- Previous local champion: v22 (2026-11-19 to 2026-11-19) = v21 with the archers against the enemy's giants (once an enemy
  giant barracks stands or an enemy giant is out, an archer barracks on the covered free site nearest the queen and
  one release of archers a giant before the knights; the knights leave the archers' 100 gold unspent from the sighting
  until the first archers train, for 40 turns while no giant has been trained) (ARCHERS=40), frozen 2026-11-19 by the
  user's decision (`cr.bot.v22.GreedyBot`, `versions/v22.properties`; `MainBotTest.withDefaultsCurrentPlaysAsV22`).
  P2: S 0.5000 against v21 on PV3 screen block 15 as a targeted fix: no map of the mirror changed; boss 0.00 pp, field
  0.00 pp, rival1 +1.12 pp (-0.10..+2.35); G6 on v21's 367 Gold scripts +0.005 HP to knights on turns 0-49
  (-0.005..+0.016, limit +0.5); G0 by repeats at 2 threads; beside the gates the giant boomer gboom +6.26 pp
  (+4.65..+7.88); a targeted fix has no final evaluation (docs/data/exp-2026-11-18-archers). Artifact `46c7de78…`
  (95054 chars of 100000, build `6bceaef2`, config `01a6fa18`; the kept copy `artifacts/46c7de78/Player.java`);
  procCheck against v01 on 30 maps: 60/60 identical to current, 60 wins, 0 timeouts, max first turn 130.1 ms, later
  8.2 ms; playsAs v22: 6 of 6 games the same, told from 20 other versions (not from v20 and v21: no mirror game
  differs, and v21's own file plays as v22 there too). Frozen by `tools/freeze.py` (commit 37b866b, master
  fast-forwarded; the full suite in the main checkout 180 tests, 0 failures; `submit` there rebuilt the same bytes, so
  the main checkout's `build/submit/Player.java` was v22's artifact). Uploaded three times on 2026-11-19 and selected by
  P1 that day until v23's placements (below), with no gain shown. The candidate screened against it on 2026-11-19 is
  v23.
- Previous local champion: v21 (2026-11-18 to 2026-11-19) = v20 with the towers before the second mine against an early
  barracks (once an enemy knight barracks has been seen by turn 30, the second mine waits until two own towers stand:
  mine, barracks, tower, tower, mine) (RUSH_TOWERS=2), frozen 2026-11-18 by the user's decision
  (`cr.bot.v21.GreedyBot`, `versions/v21.properties`; `MainBotTest.withDefaultsCurrentPlaysAsV21`). P2: S 0.5000
  against v20 on PV3 screen block 14 as a targeted fix: no map of the mirror changed; boss +0.10 pp, field 0.00 pp,
  rival1 0.00 pp; G6 on v20's 293 Gold scripts -0.44 HP to knights on turns 0-49 (-0.67..-0.21, limit +0.5); G0 by
  repeats at 2 threads; beside the gates the barracks-first opponent rush6 +7.19 pp (+5.89..+8.49); a targeted fix has
  no final evaluation (docs/data/exp-2026-11-18-rush-towers). Artifact `51884f98…` (92003 chars of 100000, build
  `d8e9656f`, config `8ebe5650`; the kept copy `artifacts/51884f98/Player.java`); procCheck against v01 on 30 maps:
  60/60 identical to current, 60 wins, 0 timeouts, max first turn 179.1 ms, later 9.8 ms; playsAs v21: 6 of 6 games
  the same, told from 20 other versions (not from v20: no mirror game differs, and v20's own file plays as v21 there
  too). Frozen by `tools/freeze.py` (commit e17972b, master fast-forwarded; the full suite in the main checkout 177
  tests, 0 failures; `submit` there rebuilt the same bytes, so the main checkout's `build/submit/Player.java` is v21's
  artifact). Uploaded five times on 2026-11-18, the first upload cut short, and selected by P1 on the four whole
  placements (below), so BOTS' version row and the architecture page are written. The next P2 candidates are screened
  against v21.
- Previous local champion: v20 (2026-11-17 to 2026-11-18) = v19 with the towers in the gaps on tighter sites (against an
  opponent holding four mines or more the queen takes the free site within 220 of her under an own tower's cover,
  where LADDER_CLEAR would hold her at her towers and before the ladder's own tower site; the tower-site choice weighs
  the distance to the second-nearest own tower at 100 instead of 50) (SITE_NEAR=100, PRESS_TOWER=220), frozen
  2026-11-17 by the user's decision (`cr.bot.v20.GreedyBot`, `versions/v20.properties`;
  `MainBotTest.withDefaultsCurrentPlaysAsV20`). P2: S 0.5299 (CI 0.5168-0.5430) against v19 on PV3 screen block 13,
  one arm on the block, so the screen is the evaluation; boss 0, field 0.00 pp, rival1 +1.90 pp (+0.67..+3.13); G6 on
  v19's 266 Gold scripts -0.23 HP to knights on turns 0-49 (-0.50..+0.04, limit +0.5); G0 by repeats at 2 threads; the
  flood opponent, not a gate, +4.59 pp (+3.31..+5.86); below the 0.60 upload recommendation
  (docs/data/exp-2026-11-17-press-towers). Artifact `d5f381f5…` (91500 chars of 100000, build `727da56d`, config
  `243622dc`; the kept copy `artifacts/d5f381f5/Player.java`); procCheck against v01 on 30 maps: 60/60 identical to
  current, 60 wins, 0 timeouts, max first turn 168.2 ms, later 15.1 ms; playsAs v20: 6 of 6 games the same, told from
  20 other versions. Frozen by `tools/freeze.py` (commit 4c803b6, master fast-forwarded; the full suite in the main
  checkout 175 tests, 0 failures). Uploaded three times on 2026-11-17 and selected by P1 (below), so BOTS' version row
  and the architecture page are written. **The main checkout's `build/submit/Player.java` is still v19's artifact**
  (`1653f9f9…`): another program holds that folder, so `submit` could not replace it there; `tools/arena.py follow v20`
  said so before the first paste and named the kept copy `artifacts/d5f381f5/Player.java`, the file of all three
  uploads.
- Previous local champion: v19 (2026-11-16 to 2026-11-17) = v18 with the nearest barracks training alone (once two own knight
  barracks stand, only the one nearest the enemy queen trains, as soon as it is idle and has its 80 gold; the defence
  rule's radius is 700 instead of 500) (TRAIN_NEAR=1, THREAT_RADIUS=700), frozen 2026-11-16 by the user's decision
  (`cr.bot.v19.GreedyBot`, `versions/v19.properties`; `MainBotTest.withDefaultsCurrentPlaysAsV19`). P2: S 0.6000 (CI
  0.5877-0.6123) against v18 on PV3 screen block 12, one arm on the block, so the screen is the evaluation; field
  +0.05 pp, rival1 +8.92 pp (+7.69..+10.16), boss 0; G6 on v18's 284 Gold scripts +0.15 HP to knights on turns 0-49
  (-0.03..+0.32, limit +0.5); G0 by repeats at 2 threads; at the 0.60 upload recommendation
  (docs/data/exp-2026-11-16-train-near). Artifact `1653f9f9…` (90189 chars of 100000, build `08ba037d`, config
  `8dbd2b6f`; the kept copy `artifacts/1653f9f9/Player.java`); procCheck against v01 on 30 maps: 60/60 identical to
  current, 60 wins, 0 timeouts, max first turn 172.8 ms, later 10.2 ms; playsAs v19: 6 of 6 games the same, told from
  19 other versions. Frozen by `tools/freeze.py`. Uploaded three times on 2026-11-16 and selected by P1 (below), so
  BOTS' version row and the architecture page are written. The candidate screened against it on 2026-11-17 is v20.
- Previous local champion: v18 (2026-11-15 to 2026-11-16) = v17 with the second tower before the first wave (while one own
  tower stands, its top-ups end from 400 HP when the visible knight wave's straight-line ETA to the next tower site is
  below the walk and the build plus 2 turns; the ladder's third mine waits for turn 30 and two own towers)
  (WAVE_LEAD=2, WAVE_TOWER_HP=400, MINE_WAIT=30), frozen 2026-11-15 by the user's decision (`cr.bot.v18.GreedyBot`,
  `versions/v18.properties`; `MainBotTest.withDefaultsCurrentPlaysAsV18`). P2: S 0.5627 (CI 0.5487-0.5768) against v17
  on screen-pv3 block 11, boss 0.0000, field +0.0004, rival1 +0.0276, G0 by repeats at 2 threads, G6 -2.34 HP to
  knights on turns 0-49 on v17's 269 Gold scripts (docs/data/exp-2026-11-15-wave-lead). Artifact `fed75a5a…` (89680
  chars of 100000, build `5d5644b7`, config `51d6d491`; the kept copy `artifacts/fed75a5a/Player.java`); procCheck
  against v01 on 30 maps: 60/60 identical to current, 60 wins, 0 timeouts, max first turn 135.7 ms, later 9.4 ms;
  playsAs v18: 6 of 6 games the same, told from 18 other versions. Frozen by `tools/freeze.py` (commit 57dd76e, master
  fast-forwarded; the full suite in the main checkout 171 tests, 0 failures). **Uploaded three times on 2026-11-16, as an
  exception (agents 6885898, 6885932 and 6886131, placements 23.45, 24.05 and 23.50, every game with the marker `5d5644b7`
  and identical to the artifact; `docs/arena-uploads.md`), and the selected version since 2026-11-16 (below).** BOTS'
  version row and the architecture page are written for it. The next P2 candidates are screened against v18.
- Previous local champion: v17 (2026-11-14 to 2026-11-15) = v16 with the kiting step chosen by a 3-turn rollout
  through Rules (the 8 headings best by v08's static score and standing still played out with the knights moving and
  the towers firing; v08's binding kept) (KITE_SIM=3), frozen 2026-11-14 by the user's decision
  (`cr.bot.v17.GreedyBot`, `versions/v17.properties`; `MainBotTest.withDefaultsCurrentPlaysAsV17`). P2: S 0.5551 (CI
  0.5412-0.5691) against v16 on screen-pv3 block 10, boss +0.0020, field +0.0049, rival1 +0.0621, G0 by repeats at 2
  threads; the replay proxy -1.12 HP to knights on turns 0-49 (docs/data/exp-2026-11-14-kite-sim). Artifact
  `80e4081d…` (87385 chars of 100000, build `d2f5c0b0`, config `a55918b1`; the kept copy
  `artifacts/80e4081d/Player.java`); procCheck against v01 on 30 maps: 60/60 identical to current, 60 wins, 0
  timeouts, max first turn 363.7 ms, later 12.1 ms; playsAs v17: 6 of 6 games the same, told from 17 other versions.
  Frozen by `tools/freeze.py` (commit f415b14; master fast-forwarded to 57e1dd6, the follow-up's tests and records).
  **Uploaded three times on 2026-11-14, as an exception (agents 6882833, 6882862 and 6882887, placements 22.49, 22.84 and
  23.84, every game with the marker `d2f5c0b0` and identical to the artifact; `docs/arena-uploads.md`), and the selected
  version since 2026-11-14 (below).** The next P2 candidates are screened against v17.
- Previous local champion: v16 (2026-11-14 to 2026-11-14) = v15 with the queen's dead turns spent on mines (DEAD_MINE=400, DEAD_CLEAR_HP=11:
  when the rule in force tops up the own tower she touches at 700 HP or more, with no enemy knight within 250 and none above 11 HP
  within 500, she walks to the nearest free gold site or own mine below its maximum under an own tower's cover and outside the
  enemy towers' ranges within 400, builds or upgrades it and comes back; the errand holds at most 12 turns and ends on a threat, a
  knight above 11 HP within 500, an enemy tower over the site or a full mine), frozen 2026-11-14 by the user's decision ("Да, v16";
  `cr.bot.v16.GreedyBot`, `versions/v16.properties`; `MainBotTest.withDefaultsCurrentPlaysAsV16`). P2 strategy screen on PV3 screen
  block 9: S 0.5413 (CI 0.5295..0.5530) against v15, boss delta 0.0000, field +0.0009, rival1 +0.0051, G0 by a quiet repeat of the
  field series, G3 skipped (`docs/data/exp-2026-11-14-dead-turns/`). Final evaluation against v15 on PV3 evaluation block 5: S
  0.5376 (CI 0.5260..0.5493), boss 0.0000, field +0.0064 (+0.0031..+0.0097), rival1 +0.0182 (+0.0078..+0.0287), no failure of v16
  in any series; below the 0.60 recommendation, so an upload is an exception. Artifact `5fe1d7c2…` (99,945 chars, 55 left of the
  limit at the freeze; build `0e8c725c`, config `e3473d7f`; a second build the same bytes; kept copy `artifacts/5fe1d7c2/Player.java`), procCheck 200/200 against `boss` and, on the quiet repeat, against v01
  (the first run lost one game to the laptop's sleep at 01:53, Kernel-Power 42/506), later turns at most 8.7 ms; it plays as v16
  and is told from each of the other 16 versions (`docs/BOTS.md`, Artifacts). Since the retirement of 2026-11-14 (`docs/data/exp-2026-11-14-retire-flags/`; the
  user's decision) `current` holds v16's rules only: the 26 flags of the experiments that were not adopted left with their code and
  `cr.bot.current.Params` has the 25 parameters the rules use (v01-v16 keep the shared `cr.bot.Params`); `current` repeats v16 game for
  game on 2000 development maps, and the artifact of its sources has 82,190 characters (build `f549127b`, config `ddbfa5d3`; playsAs
  v16 6 of 6, procCheck 60/60 against v01 and `boss`), not uploaded: v16's `5fe1d7c2` is on the arena. Uploaded three times on 2026-11-14, as an exception
  (agents 6881398, 6881967 and 6882053, placements 20.94, 22.07 and 21.98, every game with the marker `0e8c725c` and
  identical to the artifact; `docs/arena-uploads.md`), and the selected version on 2026-11-14 (below). The code and records are
  committed (02365d5, 7701f6f) and merged into master on 2026-11-14 (a fast-forward; `./gradlew submit` there rebuilds the artifact byte for byte).
- Previous local champion: v15 (2026-11-11 to 2026-11-14) = v14 with the ladder's tower sites chosen beside the towers that
  stand (SITE_NEAR=50: from the second tower on, the free site with the smallest distance to the ladder's point plus
  half its distance to the second-nearest own tower, the nearest while one stands; the first tower, the mines, the
  barracks, the touch rule and the defence rule's towers as in v14), frozen 2026-11-11 by the user's decision of
  2026-11-10 ("Да, v15"; `cr.bot.v15.GreedyBot`, `versions/v15.properties`; `MainBotTest.withDefaultsCurrentPlaysAsV15`).
  P2 strategy screen on PV3 screen block 8: S 0.5425 (CI 0.5292..0.5558) against v14, boss delta 0.0000, field +0.0081,
  rival +0.0324, no candidate failure, G3 skipped (`docs/data/exp-2026-11-10-tower-sites/`). Final evaluation against
  v14 on PV3 evaluation block 4: S 0.5510 (CI 0.5377..0.5643), boss 0.0000, field +0.0039, rival +0.0251, G0 by quiet
  repeats of the direct and the field series (2 and 9 slow turns at 8 threads, none at 2 threads, the same games);
  below the 0.60 recommendation, so an upload is an exception. Artifact `7a5b28c4…` (97,864 chars, build `72a6959d`,
  config `ce9faaa7`; a second build and a clean export of the working tree through a temporary index rebuilt the same
  bytes; kept copy `artifacts/7a5b28c4/Player.java`), procCheck 200/200 against v01 and against `boss`, later turns at
  most 8.6 ms; it plays as v15 and is told from each of the other 15 versions (`docs/BOTS.md`, Artifacts). Commit
  03a16bc, merged into master on 2026-11-11 (a clean export of its staged tree rebuilt the bytes before the commit, and
  `./gradlew submit` in the main checkout rebuilds them from master). Uploaded three times, as an exception (2026-11-11:
  agents 6871160, 6871202 and 6873629, placements 21.87, 21.05 and 23.76; `docs/arena-uploads.md`). Also the selected version
  2026-11-11 to 2026-11-14 (below). The artifact holds the flags that are off; 2,136 characters of the 100,000 are left.
- Previous local champion: v14 (2026-11-10 to 2026-11-11) = v13 with the queen standing where her towers overlap
  (HOLD_OVERLAP=300: in v13's hold, an enemy knight within 500 and none within 250, and in the flight she takes the spot
  within five steps that the most own towers cover instead of her nearest own tower, a tower's touch point before open
  ground on a tie, v13's command when nothing is better covered; IDLE_OVERLAP=1: idle, she waits at the own tower with
  the most own towers over its centre), frozen 2026-11-10 by the user's decision ("Да, v14"; `cr.bot.v14.GreedyBot`,
  `versions/v14.properties`; `MainBotTest.withV14ParamsCurrentPlaysAsV14`). P2 strategy screen on PV3 screen block 7:
  S 0.5473 (CI 0.5347..0.5598) against v13, boss delta 0.0000, field +0.0161, rival +0.0275, G0 by a quiet repeat, G3
  skipped (`docs/data/exp-2026-11-10-overlap/`). Final evaluation against v13 on PV3 evaluation block 3: S 0.5533
  (CI 0.5404..0.5661), boss 0.0000 on 499 maps, field +0.0151, rival +0.0245, no failure of v14 in 13,000 games; below
  the 0.60 recommendation, so an upload is an exception. Artifact `e4c8eeec…` (95,590 chars, build `62ad918b`, config
  `337e3891`; a second build and a clean export of the working tree through a temporary index (tree d2e1a1b0) rebuilt the same bytes;
  kept copy `artifacts/e4c8eeec/Player.java`), procCheck 200/200 against `boss` and, on the repeat, against v01, later
  turns at most 8.1 ms; the first run against v01 lost one game to the laptop's Modern Standby (a 63.7 s turn;
  `docs/BOTS.md`, Artifacts). Commit 931975a, merged into master on 2026-11-10 (a clean export of its staged tree rebuilt
  the bytes before the commit). Uploaded twice as an exception (2026-11-10: agents 6868933 and 6869279, placements 23.11
  and 22.10; `docs/arena-uploads.md`). Also the selected version since 2026-11-10 (below).
- Previous local champion: v13 (2026-11-09 to 2026-11-10) = v12 with no ladder walk into a visible wave (LADDER_CLEAR=500: after
  the first-wave window and with two own towers, while an enemy knight is within 500 of the queen and none within 250,
  the walk to the ladder's next site becomes a walk to her nearest own tower outside the enemy towers' ranges, a top-up
  when touched), frozen 2026-11-09 by the user's decision ("Заморозим v13"; `cr.bot.v13.GreedyBot`,
  `versions/v13.properties`; `MainBotTest.withV13ParamsCurrentPlaysAsV13`). P2 strategy screen on PV3 screen block 6:
  S 0.5960 (CI 0.5817..0.6103) against v12, boss delta 0.0000, field +0.0510, rival +0.0747, G0 by a quiet repeat, G3
  skipped (`docs/data/exp-2026-11-09-meet-waves/`). Final evaluation against v12 on PV3 evaluation block 2: S 0.5958
  (CI 0.5819..0.6096), boss 0.0000, field +0.0434, rival +0.0661, G0 by a quiet repeat; below the 0.60 recommendation by
  0.004, so an upload is an exception. Artifact `85897d90…` (89,252 chars, build `a19a87ca`, config `0c433665`; a second
  build gave the same bytes; kept copy `artifacts/85897d90/Player.java`), procCheck 200/200 against v01 and against
  `boss`, later turns at most 8.0 ms (`docs/BOTS.md`, Artifacts). Commit 75f4bf9, merged into master on 2026-11-09. Uploaded twice as an exception
  (2026-11-09: agents 6868408 and 6868474, placements 21.95 and 21.65; `docs/arena-uploads.md`). Also the selected
  version 2026-11-09 to 2026-11-10 (below).
- Previous local champion: v12 (2026-11-07 to 2026-11-09) = v11 with the ladder's tower targets kept back in the first wave
  (WAVE_ANCHOR=50, WAVE_UNTIL=30: until turn 30, while an enemy knight barracks or knight is out, from the second tower
  on, the free site nearest the point at the queen's height halfway back to her edge), frozen 2026-11-07 by the user's
  decision ("Да, v12"; `cr.bot.v12.GreedyBot`, `versions/v12.properties`; `MainBotTest.withV12ParamsCurrentPlaysAsV12`).
  P2 strategy screen on PV3 screen block 5: S 0.5654 (CI 0.5523..0.5784) against v11, boss delta 0.0000, field −0.0149,
  rival +0.0135, no candidate failure, G3 skipped (`docs/data/exp-2026-11-07-meet-back/`). Final evaluation against
  v11 on PV3 evaluation block 1: S 0.5716 (CI 0.5587..0.5845), boss 0.0000, field −0.0123, rival +0.0163, no failure;
  below the 0.60 recommendation. Artifact `3208b011…` (88,517 chars, build `58d513ae`, config `7b8e0525`; kept copy
  `artifacts/3208b011/Player.java`), procCheck 200/200 against v01 and against `boss`, later turns at most 7.7 ms
  (`docs/BOTS.md`, Artifacts); commit 08fbc49, merged into master. Also the selected version 2026-11-07 to 2026-11-09 (below).
- Previous local champion: v11 (2026-11-07) = v10 with the ladder's sites on the enemy half only while the
  straight walk to them stays out of every enemy tower's range (SAFE_LADDER=1), frozen 2026-11-07 by the user's decision
  ("the default"; `cr.bot.v11.GreedyBot`, `versions/v11.properties`; `MainBotTest.withV11ParamsCurrentPlaysAsV11`). P2 as
  a targeted fix on PV3 screen block 4 (`docs/data/exp-2026-11-07-safe-ladder/`). Also the selected version since
  2026-11-07 (below).
- Previous local champion: v10 (2026-11-06 to 2026-11-07) = v09 with the second knight barracks at the centre of the board
  (BARRACKS_FORWARD=50), frozen 2026-11-06 by the user's decision ("the default"; `cr.bot.v10.GreedyBot`,
  `versions/v10.properties`; `MainBotTest.withV10ParamsCurrentPlaysAsV10`). P2 screen on PV3 block 3: S 0.5426 against
  v09, +3.09 pp against R0 (`docs/data/exp-2026-11-06-waves/`). The selected version on 2026-11-07, until v11.
- Previous local champion: v09 (2026-11-05 to 2026-11-06) = v08 with the late hold (LATE_HOLD=200: from turn 200, ahead on
  HP, no walk to the ladder's next site), frozen 2026-11-05 by the user's decision ("the default without an
  upload"; `cr.bot.v09.GreedyBot`, `versions/v09.properties`; `MainBotTest.withV09ParamsCurrentPlaysAsV09`). P2
  screen on PV3 block 0: S 0.5269 against v08, +1.46 pp against `field` (`docs/data/exp-2026-11-05-late-hold/`).
  Not uploaded, no final evaluation, no artifact checked.
- Selected version (the arena's): **v24** since 2026-11-20, **by promotion to Legend** (P1 item 8: a candidate CG
  promotes is kept; `tools/arena_compare.py`: "promoted: keep the candidate ... rebuild the baseline there"). Gold:
  upload 1 (6911840) cut short by the second paste, upload 2 (6911844) promoted at 05:55, neither with a placement
  score (the follow command stopped twice while CG's queue was stalled, and the promotion emptied the agents' battle
  lists; 10 and 80 games recovered from the Gold opponents' lists on 2026-11-21: 9 and 60 won, performance 27.89 ± 0.93
  over the 90 against v23's 24.41 ± 0.48, a number that may lean high, since the games against opponents who moved up or
  resubmitted are lost).
  - Legend, upload 3 (6912091, the promotion, the same submission 41763686): **23.44, rank 76 of 129**; 110 games, 58
    won, opponents' median 23.91, performance 23.55 ± 0.59; 16 deaths, 4 kills, 3 equal scores.
  - Legend, upload 4 (6916421, pasted 2026-11-21 11:50:12): **22.19, rank 83 of 129**; 110 games, 62 won, opponents'
    median 21.07, performance 21.77 ± 0.61; 19 deaths, 6 kills, 9 equal scores, 10 opponents removed.
  - The Legend baseline: mean 22.82 (SD 0.88), performance 22.69 ± 0.43 over 220 games (Legend's scale 2.96).
  - The code was SAME in all 310 games (`cgAttribute` against `artifacts/f652c3f4`), with no timeout of ours.
  - Artifact `f652c3f4…` (97,305 chars, build `dbd44887`, config `4327692a`; commit e7f6e33; kept copy
    `artifacts/f652c3f4/Player.java`): the rollback artifact.
  - The live agent is 6916421 (upload 4; the arena entry, below). P2 had passed it as a strategy candidate (S 0.5363 against v23, `rival1` +3.96 pp, G6 −0.985 HP), below the
  0.60 recommendation; the uploads were the user's exception.
- Previous selected version: **v23** 2026-11-19 (the evening) to 2026-11-20, by P1 on three Gold placements, 24.31, 23.14
  and 25.51 (mean 24.32, SD 1.19; ranks 5, 8 and 2 of 349), against v22's Gold 23.41, 25.65 and 22.93 (mean 24.00): "not
  clearly worse" (+0.32 against −M −2.46; performance 24.40 ± 0.48 against 24.18 ± 0.48 at Gold's scale refitted at
  3.61 on thirty-eight uploads, +0.22 against −2 SE −1.35; `docs/arena-uploads.md`). The second placement already gave
  the verdict (mean 23.73, −0.27; performance −0.36 against −1.52); the third kept it. **No gain is shown**: +0.32 is
  0.13 of M and +0.22 is 0.3 SE (by Gold's own pooled SD +0.32 ± 0.75, p 0.67). v23 won 167 of its 270 games (61.9 %;
  v22 59.6 %) against a field rated 22.16 (v22 22.33; thirteen opponents gave 173 of the 270 games): v22's rating
  expects 163.5 wins from it, the play's 184.0. 57 lost races (21.1 %, 32 within 10 HP), 46 deaths (17.0 %), 47 kills;
  nine equal scores at turn 250, three ranked wins as player 0 and six losses as player 1; two games the referee ended
  by removing the opponent on the first turn. A targeted fix by P2 (S 0.5015 with 1.1 % of the mirror's maps changed),
  uploaded by the user's decision. Artifact `db9904cb…` (97,304 chars, build `9c243aa5`, config `6828023e`; commit
  f845fc8; kept copy `artifacts/db9904cb/Player.java`). The rollback artifact. The live agent is 6911179 (upload 3; the
  arena entry, below). Its code was identical to the artifact in all 270 games (`cgAttribute` SAME 90/90 three times).
  Gold's own M is 1.84 on 24 df; the verdicts keep Bronze's 2.46. The next candidate's first placement rolls back early
  below 19.39 (24.32 − 2M). The proxy's forward check agrees (+0.000 HP on turns 0-49 against G6's +0.000); neither
  judges rules that act after turn 50. What the rules did on the arena
  (`docs/data/exp-2026-11-19-retire-archers/arena.txt`, 2026-11-19): v21 would print the same commands in 266 of the
  270 games, so v23's placements are the play's of v20 and v21 on another day (the ten average 24.87, SD 0.99; v23's
  266 such games rate 24.47 ± 0.48 against the play's 637 at 25.53 ± 0.32). The safe stand acted in 4 games (two won,
  two deaths; +11 HP to enemy towers there by the proxy). v22 would have commanded otherwise in 93 more, all with an
  enemy giant barracks: there v23 won 47 of 95 (49.5 %) with 34 deaths (35.8 %) where v22 won 46 of 91 (50.5 %) with 30
  (33.0 %) that morning; rated 23.00 ± 0.78 against 23.47 ± 0.77; with the games without a giant barracks as the day's
  control (25.29 ± 0.63 against 24.61 ± 0.61) the retirement's own part is −1.14 ± 1.40 rating points in the giant
  games (the same split against the play's other days gives −0.97 ± 1.20 to the same commands). The opponents trained
  2.16 giants a giant game (v22 2.74, the play 2.08), a giant lived 39.0 turns (27.7, 40.2), our knight releases in the
  games with a giant barracks were 8.88 a game against 7.02 and the opponent's income at turn 100 7.38 against 8.54; the
  own towers lost to giants 4.08 a game against 3.30. HP lost to enemy towers in 4 games (133 HP; v22 15 games, 114 HP).
- Previous selected version: v22 (2026-11-19, the morning to the evening), by P1 on three Gold placements, 23.41, 25.65 and 22.93
  (mean 24.00, SD 1.45; ranks 7, 2 and 9 of 347), against v21's Gold 24.78, 26.09, 25.16 and 26.03 (mean 25.52): "not
  clearly worse" by the rule (−1.52 against −M −2.46; performance 24.20 ± 0.48 against 25.86 ± 0.42 at Gold's scale
  refitted at 3.67 on thirty-five uploads, −1.66 against −2 SE −1.28: this rollback condition holds, the mean's does
  not, and P1 asks for both; `docs/arena-uploads.md`). The second placement already gave the verdict (mean 24.53,
  −0.98; performance −1.11 against −1.44); the third kept it by the mean alone. **No gain is shown, and both measures
  are below v21's**: the mean by 0.62 of M, the performance by 2.6 SE; by Gold's own pooled SD the means differ by
  −1.52 ± 0.68 (p 0.036), and against the play's seven placements (v20's and v21's, mean 25.10) by −1.10 ± 0.62
  (p 0.087). v22 won 161 of its 270 games (59.6 %; v21 65.0 % of 360) against a field 0.72 rating points weaker (the
  opponents' mean 22.33; thirteen opponents gave 194 of the 270 games): v21's rating expects 186.1 wins from it. 67
  lost races (24.8 %, 39 within 10 HP; v21 74 of 360, 20.6 %) and 42 deaths (15.6 %; v21 52, 14.4 %); 39 kills; seven
  equal scores at turn 250, two ranked wins as player 0 and five losses as player 1; three games the referee ended
  by removing the opponent on the first turn. A targeted fix by P2 (S 0.5000 with no map of the mirror changed),
  uploaded by the user's decision. Artifact `46c7de78…` (95,054 chars, build `6bceaef2`, config `01a6fa18`; commit
  37b866b; kept copy `artifacts/46c7de78/Player.java`). The rollback artifact until v23's selection; its last agent was
  6908887 (upload 3). Its code was identical to the artifact in all 270 games (`cgAttribute` SAME 90/90 three
  times). Gold's own M was 1.78 on 22 df; the verdicts keep Bronze's 2.46. v23's first placement would have rolled
  back early below 19.07 (24.00 − 2M). The proxy's forward check agrees (+0.000 HP on turns 0-49 against G6's
  +0.005, −0.005..+0.016); neither judges a rule that acts after turn 50. What the rule did on the arena
  (`docs/data/exp-2026-11-18-archers/arena.txt`, 2026-11-19): v21 would command otherwise in 89 of the 270 games
  (33.0 %), the first time at turn 69 (median): the archer barracks where v21 builds a tower, or the TRAIN line with
  the gold kept. In those games v22 won 44 (49.4 %; the play's games with a giant barracks 122 of 211, 57.8 %: −8.4
  points, −20.6..+4.1) with 30 deaths (33.7 % against 25.1 %: +8.6, −2.6..+19.8); its rating there is 23.30 ± 0.79
  against the play's 24.72 ± 0.53. In the other 181, with v21's commands, it won 117 (64.6 %; the play 296 of 426,
  69.5 %), rated 24.72 ± 0.61 against 26.06 ± 0.41: the same gap with no rule in it, so the rule's own part is −0.08
  ± 1.21 rating points in its games (−0.03 ± 0.40 overall). The archers come as locally (a barracks in all 88 giant
  games, the first training 1 / 7 / 13 turns after the first giant's; our gold then 88 against 42) and a giant does
  less (27.7 turns on the board for 40.2; 1.24 own towers lost for 1.90), but the opponents train more giants (2.74
  a giant game for 2.08; three or more in 50 % of them for 28 %; the second 43 turns after the first for 64), so the
  towers lost a giant game are 3.41 for 3.96; our knight releases fall to 6.85 a game with a giant barracks from
  9.65 (−2.80, −3.41..−2.20), the opponent's income at turn 100 rises to 8.6 from 6.0 and its gold over the game by
  233, and the HP it loses to our knights from turn 100 on falls to 8.0 from 11.4. With two own towers or fewer lost
  to giants v22 wins 68 % of 40 games where the play won 85 % of 60. Against the thirteen opponents both met five
  times or more, at v22's mix, the play's rates expect 46.3 wins of the 84 games with a giant barracks (v22: 42) and
  70.3 of the 110 without (v22: 58: TetraktysPhi 4 of 13 for the play's 10 of 13, 40R15T3 8 of 20 for 29 of 54);
  against the rest of the field 80.3 % of 76 games (the play 80.5 % of 210). HP lost to enemy towers in 15 games
  (114 HP; v21 11 games, 58 HP).
- Previous selected version: v21 (2026-11-18 to 2026-11-19), by P1 on four Gold placements, 24.78, 26.09, 25.16 and 26.03
  (mean 25.52, SD 0.65; ranks 2, 1, 2 and 2 of 347), against v20's Gold 23.67, 25.59 and 24.38 (mean 24.55): "not
  clearly worse" (+0.97 against −M −2.46; performance 25.80 ± 0.41 against 24.56 ± 0.47 at Gold's scale refitted at
  3.56 on thirty-two uploads, +1.23 against −2 SE −1.24; `docs/arena-uploads.md`). A fifth upload, the first, was cut
  short by the second paste after 82 seconds: 11 games, all won, no placement score; P1 reads it as an upload
  without a score, in no mean and no M, its games in the ratings (on the four whole placements alone the rating is
  25.74 ± 0.41, +1.18 ± 0.62). Both measures are the highest a version has had in Gold (v19: 25.09 and 25.58 ± 0.44).
  **The difference to v20 is not the rule's**: v20 would print the same commands in 363 of the 371 games, so v20's
  and v21's seven placements are one play's, mean 25.10 (SD 0.89). v21 won 234 of its 360 placement games (65.0 %; v20
  61.7 % of 295) against a field 0.70 rating points stronger (the opponents' mean 23.05; a thin day: seven opponents
  gave 239 of the 360 games); v20's rating expects 208.5 wins from it. 74 lost races (20.6 %, 43 within 10 HP; v20 82
  of 295, 27.8 %) and 52 deaths (14.4 %; v20 31, 10.5 %), 20 of them against one opponent; 37 kills; thirteen equal
  scores at turn 250, six ranked wins as player 0 and seven losses as player 1, nine of them against NitMpez; four
  games the referee ended by removing the opponent (two of them in the upload cut short). A targeted fix by P2 (S
  0.5000 with no map of the mirror changed), uploaded by the user's decision. Artifact `51884f98…` (92,003 chars, build
  `d8e9656f`, config `8ebe5650`; commit e17972b; kept copy `artifacts/51884f98/Player.java`). The rollback artifact
  until v22's selection; its last agent was 6903833 (upload 5). Its code was identical to the artifact in all 371 games
  (`cgAttribute` SAME 11/11 and 90/90 four times). Gold's own M is 1.63 on 20 df; the verdicts keep Bronze's 2.46. v22's
  first placement would have rolled back early below 20.59 (25.52 − 2M). The proxy's forward check agrees (−0.12
  HP on turns 0-49, −0.22..−0.01, against G6's −0.44, −0.67..−0.21: the same sign, an overlap of 0.01). What the rule
  did on the arena (`docs/data/exp-2026-11-18-rush-towers/arena.txt`, 2026-11-18): it acted in 8 games, each time by
  building the knight barracks where v20 builds the second mine, on a turn from 1 to 5; 7 of the 8 won (v20 won 9 of
  the 29 games the rule would have changed for it: +56 points, +23..+79), no HP lost to knights on turns 0-24 (v20:
  4.55), two own towers at the first contact in 8 of 8 (one or none in 25 of v20's 29), the second tower at turn 15.6
  (21.5), the first release at turn 4.2 (9.2); the second mine at turn 31.5 (3.9), gold by turn 100 326 against 369,
  the gold of the whole game level. The opening came four times less often than on v20's day (a knight barracks on
  turn 0 or 1 in 6 games against 26; no game against Yizhi1026). The barracks of turns 2-5, which stands after our
  second mine, is not answered: 43 games (39 against NitMpez), 29 won, 12 of the 14 lost races within 5 HP. With the
  same play in the other games the close races are 51 won and 27 lost (v20: 25 and 37); against the nine opponents
  both versions met five times or more, at v21's mix, v20's wins are 55.9 % against v21's 58.8 %; against the rest of
  the field v21 wins 81.6 % of 98 games (73 players) and v20 66.9 % of 160 (95 players); HP lost to enemy towers in
  11 games (58 HP; v20 9 games, 161 HP).
- Previous selected version: v20 (2026-11-17 to 2026-11-18), by P1 on three Gold placements, 23.67, 25.59 and 24.38 (mean
  24.55, SD 0.97; ranks 7, 1 and 4 of 347-348), against v19's Gold 24.86, 25.55 and 24.86 (mean 25.09): "not clearly
  worse" (−0.54 against −M −2.46; performance 24.57 ± 0.47 against 25.59 ± 0.45 at Gold's scale refitted at 3.59 on
  twenty-seven uploads, −1.02 against −2 SE −1.30; `docs/arena-uploads.md`). The second placement already gave the
  verdict (mean 24.63, −0.46; performance −0.89 against −1.47); the third kept it. **No gain is shown**: both measures
  are below v19's, the mean by 0.22 of M and the performance by 1.6 SE, which three placements cannot tell from noise;
  on the placement games alone the ratings are 24.62 ± 0.49 against 25.26 ± 0.48 (−0.64 ± 0.68). v20 won 182 of its 295
  games (61.7 %; v19 62.2 % of 304) against a field 0.94 rating points weaker than v19's (58 % of its games against
  players rated 22 or more and 37 % against 24 or more; v19 79 % and 43 %): v19's rating expects 198 wins from it. 82
  lost races (27.8 %, 52 within 10 HP; v19 70 of 304, 23.0 %) and 31 deaths (10.5 %; v19 45, 14.8 %); 48 kills (v19 42);
  eleven equal scores at turn 250, four ranked wins as player 0 and seven losses as player 1; two games the referee
  ended by removing the opponent. Uploaded as an exception (S 0.5299 against v19 on screen block 13, below 0.60).
  Artifact `d5f381f5…` (91,500 chars, build `727da56d`, config `243622dc`; commit 4c803b6; kept copy
  `artifacts/d5f381f5/Player.java`). The rollback artifact until v21's selection; its last agent was 6894506 (upload
  3). Its code was identical to the artifact in all 295 games (`cgAttribute` SAME 98/98, 107/107 and 90/90). Gold's
  own M was 1.68 on 17 df then; the verdicts keep Bronze's 2.46. v21's first placement would have rolled back early
  below 19.62 (24.55 − 2M). The proxy's forward check agrees by its rule (+0.28 HP on turns 0-49, −0.02..+0.59, against G6's
  −0.23, −0.50..+0.04: an overlap of 0.07 with opposite signs). What the rules did on the arena
  (`docs/data/exp-2026-11-17-press-towers/arena.txt` and `arena-more.txt`, 2026-11-17): v19 would command otherwise in
  232 of the 295 games, on 1,491 turns, the first time at turn 45 (median; a BUILD against a MOVE in 80 games, another
  MOVE in 79, a BUILD of another site in 72); the gate is open in 148 games (50 %), and in the hold at a covered free
  site within 220 the command is a tower on 1.62 turns a game against v19's 0.11 (towers built there 0.42 a game
  against 0.11); own towers 3.88 against 3.79 at turn 100 and 4.44 against 4.18 at turn 150 (+0.26, +0.03..+0.48); the
  second barracks in 74.9 % of the games against 65.1 % (+9.8 points, +2.2..+16.8); the deaths −4.3 points
  (−9.6..+1.1), 22.7 % against 27.3 % of the games with a booming opponent and 5.4 % against 11.2 % of the games without
  enemy giants; the lost races +4.8 points (−2.4..+11.6), the races that reach turn 250 won 132 of 214 against 144 of
  214 and the close ones 25 of 62 against 51 of 78; against the nine opponents both versions met five times or more,
  at v20's mix, v19's wins are 51.1 % against v20's 51.6 %, its lost races 31.2 % against 34.2 %, its deaths 17.7 %
  against 14.2 %; against the rest of the field v20 wins 72.9 % of 140 games (95 players) and v19 81.8 % of 88 (58
  players); HP lost to enemy towers in 9 games (161 HP; v19 12 games, 92 HP), four races lost by less than the towers
  took.
- Previous selected version: v19 (2026-11-16, the evening, to 2026-11-17), by P1 on three Gold placements, 24.86, 25.55 and
  24.86 (mean 25.09, SD 0.40; each rank 3 of 348), against v18's Gold 23.45, 24.05 and 23.50 (mean 23.67): "not clearly
  worse" (+1.42 against −M −2.46; performance 25.12 ± 0.43 against 23.72 ± 0.42 at Gold's scale refitted at 3.22 on
  twenty-four uploads, +1.39 against −2 SE −1.20; `docs/arena-uploads.md`). The second placement already gave the verdict
  (mean 25.21, +1.54; performance +1.54 against −1.32); the third confirmed it. The gain is not established by P1's rules
  (0.6 of M), though the performance step is 2.3 SE and the three placements are the three highest in Gold so far. v19
  won 169 of its 270 games (62.6 %; v18 60.1 %) against a field 0.86 rating points stronger than v18's (76 % of its games
  against players rated 22 or more and 37 % against 24 or more; v18 60 % and 24 %): v18's rating expects 144 wins from
  it. 59 lost races (21.9 %, 34 within 10 HP; v18 89 of 288, 30.9 %) and 42 deaths (15.6 %; v18 26, 9.0 %); 41 kills (v18
  46); six equal scores at turn 250, three ranked wins as player 0 and three losses as player 1; four games the referee
  ended by removing the opponent. Uploaded on P2's recommendation (S 0.6000 against v18 on screen block 12). Artifact
  `1653f9f9…` (90,189 chars, build `08ba037d`, config `8dbd2b6f`; commit 77736c1; kept copy
  `artifacts/1653f9f9/Player.java`). The rollback artifact until v20's selection. Its last agent was 6888767 (upload 3,
  the arena entry until 2026-11-17 11:50: 124 games with the 34 played after its report, all against Yizhi1026, 20 won,
  so 189 wins in 304 games, 62.2 %). Its code was identical to the artifact in all 304 games (`cgAttribute` SAME 90/90,
  90/90 and 124/124). Gold's own M was 1.64 on 15 df then. The proxy's forward check agrees (−0.01 HP on turns 0-49,
  −0.21..+0.20, against G6's +0.15,
  −0.03..+0.32). What the rule did on the arena (`docs/data/exp-2026-11-16-train-near/arena.txt` and `arena-more.txt`,
  2026-11-16): v18 would command otherwise in 203 of the 270 games, on 1,426 turns, the first time at turn 102 (median;
  a TRAIN line in 157 of them); from turn 100 on our barracks train 4.44 times a game against 4.27, each training taking
  2.51 HP off the enemy queen against 1.83 (from 826 away against 869, 64 % from below 900 against 56 %), and the field
  trains 6.89 times against 8.12; the HP dealt from turn 100 on 7.66 → 8.17 (+0.51, −1.44..+2.44) against the stronger
  field; the HP taken on turns 50-99 2.10 → 1.52 (−0.58, −1.22..+0.07); the lost races −9.1 points (−16.2..−1.6); the
  deaths +6.5 points (+1.1..+12.2), 22 of the 42 against sayelr and Nagatsuka_Akiya, met 44 times against v18's 20
  (against the twelve opponents both versions met five times or more, at v19's mix, v18's deaths are 14.8 % against
  v19's 17.7 %, its lost races 36.8 % against 27.1 %, its wins 48.4 % against 55.2 %); without enemy giants 23 deaths in
  198 games (11.6 %) against v18's 9 in 221 (4.1 %).
- Previous selected version: v18 (2026-11-16, from the night to the evening), by P1 on three Gold placements, 23.45, 24.05 and 23.50 (mean
  23.67, SD 0.33; ranks 8, 6 and 9 of 349-350), against v17's Gold 22.49, 22.84 and 23.84 (mean 23.06): "not clearly
  worse" (+0.61 against −M −2.46; performance 23.77 ± 0.43 against 23.33 ± 0.44 at Gold's scale refitted at 3.31 on
  twenty-one uploads, +0.44 against −2 SE −1.22; `docs/arena-uploads.md`). The second placement already gave the verdict
  (mean 23.75, +0.69; performance +0.51 against −1.36); the third confirmed it. The gain is not established by P1's rules
  (a quarter of M, 0.7 SE). v18 won 173 of its 286 games (60.5 %) against a field 1.6 rating points stronger than v17's
  (171 games against players rated 22 or more, 49 % won; v17 90, 54 %): v17's rating expects 165 wins from it. 26 deaths
  (9.1 %; v17 36 of 270, 13.3 %) and 87 lost races (52 within 10 HP; v17 56); nine equal scores at turn 250, six ranked
  wins as player 0 and three losses as player 1. Uploaded as an exception (S 0.5627 against v17 on screen block 11).
  Artifact `fed75a5a…` (89,680 chars, build `5d5644b7`, config `51d6d491`; commit 57dd76e; kept copy
  `artifacts/fed75a5a/Player.java`). The rollback artifact until v19's selection. Its last agent was 6886131 (upload 3,
  the arena entry until 2026-11-16 21:09: 92 games with the two played after its report, both lost, so 173 wins in 288
  games, 60.1 %). Its code was identical to the artifact in all 288 games (`cgAttribute` SAME 90/90, 106/106 and 92/92).
  Gold's own M was 1.74 on 13 df then. The proxy's forward
  check agrees (−1.95 HP on turns 0-49, −2.56..−1.35, against G6's −2.34). What the rule
  did on the arena (`docs/data/exp-2026-11-15-wave-lead/arena.txt`, 2026-11-16): v17 would command otherwise in 163 of the
  286 games, on 527 turns between turns 5 and 23; first contacts with one own tower 38.9 % → 9.8 %; the second tower before
  the contact in 90 % of the games (60 %); the HP to knights on turns 0-49 7.09 → 4.54 (−2.56, −3.81..−1.35), on turns
  50-249 +0.85 (−2.51..+4.33); the summed tower HP at turn 100 −4 %; the enemy queen's HP to our knights 29.8 → 23.1 against
  the stronger field.
- Previous selected version: v17 (2026-11-14 to 2026-11-16), by P1 on three Gold placements, 22.49, 22.84 and 23.84 (mean
  23.06, SD 0.70; ranks 13, 11 and 5 of 349), against v16's Gold 20.94, 22.07 and 21.98 (mean 21.66): "not clearly
  worse" (+1.39 against −M −2.46; performance 22.89 ± 0.43 against 21.89 ± 0.41 at Gold's scale refitted at 3.14 on
  eighteen uploads, +1.00 against −2 SE −1.18; `docs/arena-uploads.md`). The second placement already gave the verdict
  (mean 22.66, +1.00; performance +0.65 against −1.29); the third confirmed it. The gain is not established by P1's rules
  (below M, 1.7 SE), but it is the largest step since v13's +1.44 and about the size the replay proxy put on it before
  the upload (+1.2, an inference). v17 won 178 of its 270 games (65.9 %; v16 161, 59.6 %), 54 % of 90 against players
  rated 22 or more (v16 36 % of 59), with 36 deaths (13 %; v16 52, 19 %) and 56 lost races (v16 57). Uploaded as an
  exception (S 0.5551 against v16 on screen block 10). Artifact `80e4081d…` (87,385 chars, build `d2f5c0b0`, config
  `a55918b1`; commit f415b14; kept copy `artifacts/80e4081d/Player.java`). The rollback artifact until v18's selection; kept. Agent
  6882887 (upload 3) was the arena entry until 2026-11-16 00:21 (112 games by then, 73 won). Its code was identical to the artifact in all 270 placement games (`cgAttribute` SAME
  90/90 three times). Gold's own M was 1.87 on 11 df then. What the rule did on the arena is measured
  (`docs/data/study-2026-11-14-v17-kiting/`, 2026-11-15): v16 would command otherwise on 10,626 turns of 265 games, all
  contact turns; the HP to knights −0.99 (−2.43..+0.42) on turns 0-49 and −1.85 (−3.67..−0.08) on 0-99, consistent with
  the proxy, not resolved at the placement level (p 0.20 and 0.15); deaths 52 → 36 and wins 161 → 178, each v17 placement
  beyond each v16 placement (p 0.05, the floor); more contact episodes, shorter and cheaper (2.60 → 1.87 HP each); the
  queen under three own towers or more on 29 % of the contact turns before turn 100 (25 %); no reaction of the opponents
  visible.
- Previous selected version: v16 (2026-11-14), by P1 on three Gold placements, 20.94, 22.07 and 21.98 (mean 21.66, SD
  0.63), against v15's Gold 21.87, 21.05 and 23.76 (mean 22.23): "not clearly worse" (−0.56 against −M −2.46;
  performance −0.06 ± 0.54 at Gold's scale of that day, 2.89). **The arena showed neither the local gain nor a loss**
  (161 of 270 won, 52 deaths). Uploaded as an exception (S 0.5376 against v15 on evaluation block 5). Artifact
  `5fe1d7c2…` (99,945 chars, build `0e8c725c`, config `e3473d7f`; commit 02365d5; kept copy
  `artifacts/5fe1d7c2/Player.java`), the rollback artifact until v17's selection. Agents 6881398, 6881967 and 6882053
  (upload 3 was the arena entry until 2026-11-14 20:18); its code was identical to the artifact in all 270 games. What
  the rule did on the arena (`docs/data/study-2026-11-14-v16-mines/`): the dead top-ups fall 37.4 → 27.9 a game, the
  income at turn 100 +0.30 (R1's local size, half the mirror's); the contact turns under four towers or more fell
  27.1 % → 21.7 % as the mirror alone predicted, the HP on turns 50-199 and the deaths rose with intervals at zero.
- Previous selected version: v15 (2026-11-11 to 2026-11-14), by P1 on two Gold placements, 21.87 and 21.05, against
  v14's Gold 23.11 and 22.10 (mean 22.61): "not clearly worse". A third placement that evening scored **23.76** (rank
  8/350, our best in Gold, against the strongest field met: opponents' median 22.61). v15's Gold baseline is now three
  placements, mean 22.23 (SD 1.39): −0.38 against −M −2.46; performance 22.15 ± 0.43 against 22.41 ± 0.52 at Gold's
  refitted scale 3.12, −0.26 against −2 SE −1.36 (`docs/arena-uploads.md`).
  **The arena shows neither the local gain nor a loss**: the first two placements alone gave −1.14 and −1.17, and the
  three placements of the one artifact span 2.71 points. v15 won 175 of its 270 games (64.8 %; v14 120 of 180, 66.7 %),
  level with v14 in three bands of opponents and lower at 17-20 (74 % against 82 %).
  Uploaded as an exception (S 0.5510 against v14 on the evaluation block). Artifact `7a5b28c4…` (97,864 chars, build
  `72a6959d`, config `ce9faaa7`; commit 03a16bc; kept copy `artifacts/7a5b28c4/Player.java`). The rollback artifact until v16's selection.
  Agents 6871160, 6871202 and 6873629 (upload 3 was the arena entry until 2026-11-14 02:16). Its code was identical to the artifact in all 270
  games. On the arena the rule does to the board what it does locally (the third tower is built with 1.55 own towers
  within 400, v14 1.13; she stands under three by turn 60 in 72 % of the games, v14 62 %; the ladder is no slower), but
  the share of her contact turns under three or more did not move (53.5 % against 53.7 %; locally +8 to +13 points)
  and the HP it saves, 1.1 a game, is not established; two thirds of the knights' damage falls before turn 50 or
  where two towers or fewer stand, outside the rule's reach (v15 in Gold, below).
- Previous selected version: v14 (2026-11-10 to 2026-11-11), by P1 on two Gold placements, 23.11 and 22.10 (mean 22.61,
  SD 0.71), against v13's Gold 21.95 and 21.65 (mean 21.80): "not clearly worse" (+0.81 against −M −2.46; performance
  22.34 ± 0.51 against 21.84 ± 0.48 at Gold's scale of that day, 3.00, +0.50 against −2 SE −1.39;
  `docs/arena-uploads.md`). Uploaded as an exception (S 0.5533 against v13 on the evaluation block). Artifact
  `e4c8eeec…` (95,590 chars, build `62ad918b`, config `337e3891`; commit 931975a; kept copy
  `artifacts/e4c8eeec/Player.java`), the rollback artifact until v15's selection. Agents 6868933 and 6869279; its code
  was identical to the artifact in all 180 games. On the arena the rule put the queen under three or more own towers on 54 % of her contact turns (v13 39 %);
  the HP it saves, 3.2 a game, is not established (v14 in Gold, below).
- Previous selected version: v13 (2026-11-09 to 2026-11-10), by P1 on two Gold placements, 21.95 and 21.65 (mean 21.80,
  SD 0.21), against v12's Gold 19.64 and 21.07 (mean 20.36): "not clearly worse" (+1.44 against −M −2.46; performance
  21.75 ± 0.43 against 20.27 ± 0.45 at Gold's refitted scale 2.71, +1.48 against −2 SE −1.23; `docs/arena-uploads.md`).
  Uploaded as an exception (S 0.5958 against v12 on the evaluation block). Artifact `85897d90…` (89,252 chars, build
  `a19a87ca`, config `0c433665`; commit 75f4bf9; kept copy `artifacts/85897d90/Player.java`); kept.
- Previous selected version: v12 (2026-11-07 to 2026-11-09), by P1 on two Gold placements, 19.64 and 21.07 (mean 20.36,
  SD 1.01), against v11's Gold 18.13 and 16.03 (mean 17.08): "not clearly worse" (+3.28 against −M −2.46; performance
  20.38 ± 0.48 against 16.89 ± 0.49 at Gold's scale 3.04, +3.48 against −2 SE −1.38; `docs/arena-uploads.md`). Uploaded
  as an exception (S 0.5716 against v11 on the evaluation block). Artifact `3208b011…` (88,517 chars, build `58d513ae`,
  config `7b8e0525`; commit 08fbc49; kept copy `artifacts/3208b011/Player.java`). On the arena the
  first wave is met 287 from the back edge (v11 411) and costs 6.9 HP (v11 11.4). A third Gold placement, the paste by
  mistake of 2026-11-10 02:23 in place of v14's file: agent 6868868, 20.88 (the mean of three 20.53;
  `docs/arena-uploads.md`; `tools/arena.py follow` has found a new label's file by its play since that day).
- Previous selected version: v11 (2026-11-07), by P1 on two Silver placements, 20.80 and 21.74 (mean
  21.27, SD 0.66), against v10's 19.38 and 21.33 (mean 20.35): "not clearly worse" (+0.92 against −M −2.46;
  performance 22.02 ± 0.77 against 21.04 ± 0.77 at Silver's scale 4.41, +0.98 against −2 SE −2.17;
  `docs/arena-uploads.md`). Uploaded as an exception (a targeted fix, S 0.5030 against v10). Artifact `cf71d566…`
  (86,973 chars, build `cf3b2e46`, config `bc23e79d`; commit 1dd24ba; kept copy `artifacts/cf71d566/Player.java`),
  procCheck 200/200 against v01 and against `boss` (`docs/BOTS.md`, Artifacts); kept. Upload 2 was promoted to Gold;
  v11's Gold baseline: 18.13 and 16.03, mean 17.08.
- Previous selected version: v10 (2026-11-07), by P1 on two Silver placements, 19.38 and 21.33 (mean
  20.35, SD 1.38), against v08's 20.70, 20.74 and 20.21 (mean 20.55): "not clearly worse" (−0.20 against −M −2.46;
  performance 20.56 ± 0.65 against 20.64 ± 0.50, −0.08 against −2 SE −1.63; `docs/arena-uploads.md`). Uploaded as an
  exception (S 0.5764 against v08 on the evaluation block, below 0.60). Artifact `21665009…` (86,080 chars, build
  `8c3b0d9a`, config `ca7e6562`; commit bac2788; kept copy `artifacts/21665009/Player.java`), procCheck 200/200
  against v01 and against `boss` (`docs/BOTS.md`, Artifacts); kept.
- Previous selected version: v08 = v07 with the kiting bound to the towers
  (KITE=2, KITE_PULL=100), frozen 2026-11-03 (`cr.bot.v08.GreedyBot`, `versions/v08.properties`; P2
  `docs/data/exp-2026-11-03-kite2/`: S 0.6670 against v07 and +14.8 pp against `field` on the evaluation
  block). Selected under P1 on 2026-11-03 by two placements (mean 27.99 against v07's 25.53, "not clearly
  worse", +2.46 against −M −2.46; `docs/arena-uploads.md`); promoted to Silver after upload 2. Silver
  baseline (2026-11-04): placements 20.70, 20.74 and 20.21, mean 20.55, pooled rating 20.40 ± 0.42 (250 games). Artifact `5c16d925…` (79,348 chars, build `3f19aa6e`, config `c9dad766`; the freeze commit; kept copy
  `artifacts/5c16d925/Player.java`), procCheck 200/200 against v01 and against `boss`, no timeouts
  (`docs/BOTS.md`, Artifacts); kept, like v07's `4c7b0d04`.
- Previous selected version: v07 = v06 with kiting under knights (KITE=1 at
  the contact range 250, under own tower cover), frozen 2026-11-03 (`cr.bot.v07.GreedyBot`,
  `versions/v07.properties`; P2 `docs/data/exp-2026-11-03-kite/`: S 0.6803 against v06 and +3.5 pp against
  `field` on the evaluation block). Selected under P1 on 2026-11-03 by two placements (mean 25.53 against
  v06's 26.24, "not clearly worse": −0.71 against −M −2.58; the local +1.5 did not show on the arena,
  `docs/arena-uploads.md`). Artifact `4c7b0d04…` (78,622 chars without comments, build `b6b5f0f7`, config
  `c1fcf458`; commit 8c1e43d; kept copy `artifacts/4c7b0d04/Player.java`), procCheck 200/200 against v01 and
  against `boss`, no timeouts (`docs/BOTS.md`, Artifacts). The rollback artifact for the next candidate is
  `4c7b0d04`; v06's `1a9f3e81` stays kept.
- Previous selected version: v06 = v05 with a second tower near the queen
  under threat (THREAT_TOWERS_NEAR=2 within 500) and the army flags (a second knight barracks after 4 towers,
  synchronous waves, 6 towers), frozen 2026-11-03 (`cr.bot.v06.GreedyBot`, `versions/v06.properties`; P2
  `docs/data/exp-2026-11-03-safety/`: S 0.6519 against v05 on the evaluation block). Selected under P1 on
  2026-11-03 by two placements (mean 26.24 against v05's 25.39, "not clearly worse"; `docs/arena-uploads.md`).
  Artifact `1a9f3e81…` (97,797 chars, build `0bf54983`, config `0ff55c62`; commit 5034ca7; kept copy
  `artifacts/1a9f3e81/Player.java`), procCheck 200/200 against v01 and against `boss`, no timeouts
  (`docs/BOTS.md`, Artifacts). The rollback artifact for the next candidate is `1a9f3e81`.
- Previous selected version: v05 = v04 with two mines before the knight barracks (MINES_FIRST=2),
  frozen 2026-11-03 (`cr.bot.v05.GreedyBot`, `versions/v05.properties`). Selected
  under P1 on 2026-11-03 by two placements (mean 25.20 against `route`'s 22.50, "not clearly worse";
  `docs/arena-uploads.md`); artifact `13b3ec0c…` (commit 496bcc5, kept in `artifacts/13b3ec0c/`;
  `docs/BOTS.md`, Artifacts). The rollback artifact for the next candidate is `13b3ec0c`. Previous: v04 (the
  `route` configuration, artifact `da914c4c…`), selected 2026-11-02 to 2026-11-03; v03, 2026-10-30 to 2026-11-02.
- Arena entry: `aabzac`, agent 6916421 = **v24 upload 4**, **Legend**, pasted 2026-11-21 11:50:12 (submission 41775401).
  - The file was the kept copy `artifacts/f652c3f4/Player.java`, named by `tools/arena.py follow v24` before the paste.
  - **Complete 15:14:15: score 22.19, local rank 83/129 (global 83)**, `eligibleForPromotion` false.
  - 110 games, 62 wins (seat 0 34 of 52, seat 1 28 of 58); opponents' median 21.07; 19 deaths, 6 kills, 9 equal
    scores (three ranked wins), 10 opponents removed by the referee.
  - Every game was identical to the artifact (`cgAttribute` SAME 110/110, marker `dbd44887` in all); performance
    21.77 ± 0.61.
  - The selected version's agent (above).
- Previous arena entries: agent 6912091 = **v24 upload 3** (Legend, CG's promotion of upload 2 on 2026-11-20 at 05:55;
  **23.44**, rank 76/129; 110 games, 58 wins, SAME 110/110; the arena entry until 2026-11-21 11:50, no games after its
  placement). Before it agent 6911844 = **v24 upload 2** (Gold, pasted 2026-11-20 at about 01:14; promoted at 05:55; its
  placement never observed; 80 games recovered, 60 won, SAME 80/80) and agent 6911840 = **v24 upload 1** (Gold, pasted at
  01:02, replaced by the second paste at 01:14; 10 games recovered, 9 won, SAME 10/10). Before them agent 6911179 =
  **v23 upload 3** (Gold, pasted 2026-11-19 19:04:02; complete 19:27:46: **25.51**, rank 2/349; 90 games, 58 wins, SAME
  90/90; the arena entry until 2026-11-20 01:02), agent 6911088 = **v23 upload 2** (pasted 17:57:32; complete 18:20:41: **23.14**, rank 8/349; 90
  games, 54 wins, opponents' median 21.90, two wins in five games against the Gold boss, SAME 90/90; the arena entry
  17:57-19:04) and agent 6911039 = **v23 upload 1** (pasted 17:25:06; complete 17:52:04: **24.31**, rank 5/349; 90 games,
  55 wins, opponents' median 22.59, one win in four games against the Gold boss, SAME 90/90; the arena entry
  17:25-17:57). Before them agent 6908887 = **v22 upload 3** (pasted 08:38:41; **22.93**, rank 9/347; the arena entry
  until 17:25, 90 games), 6906628 = v22 upload 2 (25.65, rank 2/347) and 6906593 = v22 upload 1 (23.41). Before them
  agent 6903833 = v21 upload 5 (26.03), 6903075 = v21 upload 4 (25.16), 6900444 = v21 upload 3 (26.09, rank 1/347, the
  best Gold placement so far), 6895677 = v21 upload 2 (24.78) and 6895675 = v21 upload 1 (cut short at 11 % by the next
  paste: 11 games, no placement score). Before them agent 6894506 = v20 upload 3 (24.38), 6891820 = v20 upload 2 (25.59)
  and 6891034 = v20 upload 1 (23.67).
- v11 in Gold (the study of 2026-11-07, `docs/data/study-2026-11-07-gold/`; its README has the numbers):
  - 44 of the 69 losses in 180 games are HP races at turn 250, 25 are deaths (towers 0.4 HP of a death's last 30
    turns);
  - the races are decided at the first wave, turn 24-25: in those we lose it costs 12.5 HP against the enemy's 5.1,
    in those we win 5.9 against 8.7, with the same towers (1.6 and 1.7 on average), wave and queen behaviour;
  - giants come in 17 % of the games and do not mark our losses; v11 scores its expectation by opponent group;
  - the local panel against the field: the mirror meets the first wave as in Gold (turn 24, one tower) and goes to the
    limit in 91 % (Gold 59 %); `field` 60 %; `rival`'s giants 85 % of its games.
- Noise margins: **M = 2.46, borrowed from Bronze** (11 df) in Silver (the user's decision of 2026-11-04), in
  **Gold** (2026-11-07) and in **Legend** (2026-11-21), until they decide otherwise. The leagues' own M are printed as context: Silver 1.59 on 4 df
  (v08's, v10's and v11's Silver placements), Gold 1.84 on 24 df (v11's pair, the threes of v12, v15 to v20, v22 and v23, the pairs of v13 and v14, v21's four). See `noiseMargins` in the registry and
  `docs/arena-uploads.md` (Silver, Gold and Legend noise margins).
  - **Legend** borrows Bronze's 2.46 too (the user's decision of 2026-11-21). Its own M, 1.77 on 1 df from v24's pair
    (23.44, 22.19), is printed as context.
  - A Legend candidate rolls back early below 17.89 (v24's Legend mean 22.82 less 2M = 4.93).
- Gold boss: agent 1886843, "Empress Boss" in the replay's `arenaboss` record (the manifests carry it without a
  pseudo), score **27.37** on 2026-11-11 20:31, rated 26.96 at the fetch of 2026-11-14 21:37, 26.87 to 27.95 at those
  of the night of 2026-11-16, 27.43 to 27.91 at those of its evening, 27.34 to 28.84 at those of 2026-11-17, 27.28 to 27.73 at those of
  2026-11-18, 27.38 to 27.87 at those of 2026-11-19's morning and 27.16 to 27.54 at those of its evening. Met 106 times, won 43. In v15 upload 3 (920054964), lost 29:55 at turn 250 as player 1 (24 of our 26 HP went in the first
  wave before turn 50, the boss's queen lost none); in v17 upload 3 (921624976), lost 83:86 as player 0; in v18's
  uploads five times, **won 84:69** as player 0 (922194146, the first win against it), then lost 73:80 and 41:49 as
  player 0 (922198037, 922199854) and 86:91 and 84:89 as player 1 (922240214, 922242654); in v19's uploads fifteen
  times (2026-11-16, the evening), **won three**: 74:58 as player 1 (922705819), 84:72 and 70:31 as player 0
  (922710212, 922726197); lost eleven races at turn 250, eight of them by 5 HP or less (among them 40:40 and 7:7 as
  player 1, which CG ranks for player 0: 922676671, 922731591), and died once, at turn 52 (922710367); in v20's
  uploads 24 times (2026-11-17), **won twelve**: one of two in upload 1 (80:59 as player 0), seven of nine in upload 2
  (five races as player 1, 61:54 and a kill at turn 34 as player 0: 923199219) and four of thirteen in upload 3; lost
  eleven races at turn 250, three of them by 5 HP or less, and died once, at turn 147 (923207296); in v21's uploads 27
  times (2026-11-18), **won thirteen**: two of four in upload 2, three of six in upload 3, four of eleven in upload 4
  and four of six in upload 5 (one of them the equal score 70:70 as player 0); lost twelve races at turn 250, three
  of them by 2 HP or less, and died twice, at turns 188 and 191 (924300716, 924611815); in v22's uploads 17
  times (2026-11-19), **won seven**: two of eight in upload 1, three of five in upload 2 and two of four in upload 3;
  lost nine races at turn 250, three of them by 5 HP or less, and died once, at turn 121 (925181736); in v23's uploads
  16 times (2026-11-19, the evening), **won seven**: one of four in upload 1, two of five in upload 2 and four of seven
  in upload 3 (two of the seven the equal scores 83:83 and 97:97 as player 0); lost nine races at turn 250 (one of them
  the 22:22 as player 1) and never died. v23's mean is 3.05 below the score of 2026-11-11 and 2.8 to 3.2 below the
  ratings of its evening, its best placement 1.9 and 1.65 to 2.03 (v22: 3.4 and 3.4 to 3.9 below the ratings of its
  morning, its best placement 1.7 and 1.7 to 2.2).
- Silver boss: agent 1876720 (no pseudo), rating **21.87-21.99** during the fetches of 2026-11-04 00:05-23:24
  (the games manifests of v08 uploads 3-5), 21.84 falling to 21.54 during v10's second placement (2026-11-07
  01:05-01:22), 21.96 when the user looked on 2026-11-07. v08 won 6 of its 16 games against it, v10 all 4 (and
  about 9 of 10 IDE games, the user's count), v11 5 of 10 (its score 21.38-21.74 at those fetches); v10's mean 20.35 is about 1.2-1.6 below it. The strongest other
  player met: mesavitae, 21.12-21.35. About half of v08's Silver placement games (40, 40 and 38 of 80) went to
  turn 250.
- How v08 plays in Silver (the study of 2026-11-05, `docs/data/study-2026-11-05-silver/`; its README has the
  numbers):
  - most HP races are decided at the enemy's first wave (turn 23-28), which our second tower (turn 25) often
    misses, and the boss games above all;
  - 10 of 34 lost races were led after turn 200;
  - giant players beat us about 2 rating points more than their ratings predict (p 0.03 with Silver's own
    logistic scale, 3.16);
  - the strongest four out-produce us (income 6 against 3, waves 10-13.5 against 6-7).
  Candidates from it (2026-11-05):
  - a second tower before the first wave lost on the development seeds (`WAVE_TOWERS`, `TOPUP_FROM`, off;
    `docs/data/exp-2026-11-05-first-wave/`);
  - holding an HP lead late passed the P2 screen on PV3 block 0 (`docs/data/exp-2026-11-05-late-hold/`).
- v09's screen (P2, 2026-11-05, `current?LATE_HOLD=200` before the freeze): S 0.5269 (CI 0.5208-0.5329)
  against v08, Δ 0.0000 against `boss`, Δ +0.0146 against `field`, G0 by quiet repeats (`-Pthreads=2` for the
  in-process repeats on this laptop's hybrid cores), G3 skipped. S < 0.60, so no upload recommendation.
- Candidate judged under P1 (2026-11-19, the evening): v23. Placements 24.31, 23.14 and 25.51 (mean 24.32, SD 1.19)
  against v22's 24.00 (three placements); performance 24.40 ± 0.48 against 24.18 ± 0.48 (scale 3.61, thirty-eight Gold
  uploads); M 2.46 (borrowed). Neither rollback condition holds (+0.32 against −2.46; +0.22 against −1.35), so v23 is
  the selected version, with no gain shown. The arena moved +0.3 points where the experiment had put 0..+0.4 on the
  change; v23 printed v21's commands in 266 of the 270 games, and in the giant games, where the retirement acts, it did
  as v22 had done that morning (the class split −1.14 ± 1.40 rating points there). The proxy's forward check agrees with
  G6 (`docs/arena-uploads.md`).
- Candidate judged under P1 (2026-11-19, the morning): v22. Placements 23.41, 25.65 and 22.93 (mean 24.00, SD 1.45) against v21's
  25.52 (four placements); performance 24.20 ± 0.48 against 25.86 ± 0.42 (scale 3.67, thirty-five Gold uploads); M
  2.46 (borrowed). One rollback condition holds (the performance: −1.66 against −1.28) and one does not (the mean:
  −1.52 against −2.46); P1 rolls back on both, so v22 is the selected version, with no gain shown. The arena moved
  −1.5 points where the experiment had put +0.1..+0.3 on the rule. The rule acted in 89 of the 270 games, and the
  181 games with v21's commands fell as far below the play's as the rule's games did, so the rule's own part is
  −0.08 ± 1.21 rating points in its games: the movement is the fields' and chance's as far as the games can tell.
  The proxy's forward check agrees with G6 (`docs/arena-uploads.md`).
- Candidate judged under P1 (2026-11-18): v21. Placements 24.78, 26.09, 25.16 and 26.03 (mean 25.52, SD 0.65) against
  v20's 24.55 (three placements); performance 25.80 ± 0.41 against 24.56 ± 0.47 (scale 3.56, thirty-two Gold uploads);
  M 2.46 (borrowed). Neither rollback condition holds (+0.97 against −2.46; +1.23 against −1.24), so v21 is the
  selected version. Its first upload was cut short by the next paste and has no placement score; the tool answered
  "pending" after each placement until it read such an upload as cut short (`docs/arena-uploads.md`, Procedure, item
  11). The arena moved +1.0 points where the experiment had put about +0.3 on the rule; the rule acted in 8 games of
  371, so the movement is the fields' and chance's. The proxy's forward check agrees with G6 (`docs/arena-uploads.md`).
- Candidate judged under P1 (2026-11-17): v20. Placements 23.67, 25.59 and 24.38 (mean 24.55, SD 0.97) against v19's
  25.09 (three placements); performance 24.57 ± 0.47 against 25.59 ± 0.45 (scale 3.59, twenty-seven Gold uploads); M
  2.46 (borrowed). Neither rollback condition holds (−0.54 against −2.46; −1.02 against −1.30), so v20 is the selected
  version. The first placement alone was −1.42 against the mean, above the early-rollback line 20.16; the second
  already gave the verdict (−0.46; −0.89 against −1.47). The arena moved −0.5 points where the experiment had put
  +0.3..+0.8: no gain shown. Of the two rollback conditions the mean is far from its line and the performance 0.28
  from its own; the proxy's forward check agrees with G6 by its rule (`docs/arena-uploads.md`).
- Candidate judged under P1 (2026-11-16, the evening): v19. Placements 24.86, 25.55 and 24.86 (mean 25.09, SD 0.40) against
  v18's 23.67 (three placements); performance 25.12 ± 0.43 against 23.72 ± 0.42 (scale 3.22, twenty-four Gold uploads); M
  2.46 (borrowed). Neither rollback condition holds (+1.42 against −2.46; +1.39 against −1.20), so v19 is the selected
  version. The first placement alone was +1.19 against the mean, far above the early-rollback line 18.74; the second
  already gave the verdict (+1.54; +1.54 against −1.32). The arena moved +1.4 points where the study had put +0.5..+1.5
  from the HP flows against `rival1`; the proxy's forward check agrees with G6 (`docs/arena-uploads.md`).
- Candidate judged under P1 (2026-11-16, the night): v18. Placements 23.45, 24.05 and 23.50 (mean 23.67, SD 0.33) against v17's 23.06
  (three placements); performance 23.77 ± 0.43 against 23.33 ± 0.44 (scale 3.31, twenty-one Gold uploads); M 2.46
  (borrowed). Neither rollback condition holds (+0.61 against −2.46; +0.44 against −1.22), so v18 became the selected version.
  The first placement alone was +0.39 against the mean, far above the early-rollback line 18.13; the second already gave
  the verdict (+0.69; +0.51 against −1.36). The arena moved +0.6 points where the proxy's slope had put +1.5 and its lower
  route +0.6..+0.8; the proxy's forward check agrees with G6 (`docs/arena-uploads.md`).
- Candidate judged under P1 (2026-11-14, the evening): v17. Placements 22.49, 22.84 and 23.84 (mean 23.06, SD 0.70) against
  v16's 21.66 (three placements); performance 22.89 ± 0.43 against 21.89 ± 0.41 (scale 3.14, eighteen Gold uploads); M 2.46
  (borrowed). Neither rollback condition holds (+1.39 against −2.46; +1.00 against −1.18), so v17 is the selected version.
  The first placement alone was +0.83 against the mean, far above the early-rollback line 16.74; the second already gave
  the verdict (+1.00; +0.65 against −1.29). The arena moved +1.4 points, about what the replay proxy put on the step
  before the upload (`docs/arena-uploads.md`).
- Candidate judged under P1 (2026-11-14, the morning): v16. Placements 20.94, 22.07 and 21.98 (mean 21.66, SD 0.63) against v15's 22.23
  (three placements); performance 21.82 ± 0.38 against 21.88 ± 0.38 (scale 2.89, fifteen Gold uploads); M 2.46 (borrowed).
  Neither rollback condition holds (−0.56 against −2.46; -0.06 against -1.07), so v16 is the selected version. The
  first placement alone was −1.29 against the mean, far above the early-rollback line 17.30; the second already gave the
  verdict (−0.72; −0.20 against −1.21). The arena shows neither the local gain (S 0.5376) nor a loss (`docs/arena-uploads.md`).
- Candidate judged under P1 (2026-11-07): v11. Placements 20.80 and 21.74 (mean 21.27, SD 0.66) against v10's 20.35;
  performance 22.02 ± 0.77 against 21.04 ± 0.77 (scale 4.41, seven uploads); M 2.46 (borrowed). Neither rollback
  condition holds (+0.92 against −2.46; +0.98 against −2.17), so v11 is the selected version. Over its 160 games its
  queen lost 0.6 ± 0.3 HP a game to enemy towers (v10: 5.1 ± 1.2), and none of its 32 deaths took 10+ HP from them.
  Upload 2 was promoted to Gold. No pending candidate.
- Candidate judged under P1 (2026-11-07): v10. Placements 19.38 and 21.33 (mean 20.35, SD 1.38) against v08's
  20.55; performance 20.56 ± 0.65 against 20.64 ± 0.50 (Silver scale 3.68, fitted on the five uploads); M 2.46
  (borrowed). Neither rollback condition holds (−0.20 against −2.46; −0.08 against −1.63), so v10 is the selected
  version. P2's +1.0 head-to-head is inside the arena's noise: neither confirmed nor refuted. No pending candidate.
- Candidate judged under P1 (2026-11-03): v08. Placements 27.85 and 28.13 (mean 27.99, SD 0.20) against
  v07's 25.53; pooled rating 27.59 ± 0.50 against 25.42 ± 0.46 (scale 2.13); M 2.46 (11 df). Neither
  rollback condition holds (+2.46 against −2.46; +2.17 against −1.36), so v08 is the selected version. The
  arena confirms the local direction and size (P2 +1.4 head-to-head). No pending candidate.
- Candidate judged under P1 (2026-11-03): v07. Placements 26.42 and 24.64 (mean 25.53, SD 1.26) against
  v06's 26.24; pooled rating 25.34 ± 0.43 against 25.76 ± 0.46 (scale 1.97); M 2.58 (10 df). Neither
  rollback condition holds (−0.71 against −2.58; −0.41 against −1.26), so v07 is the selected version by
  the policy. The arena does not confirm the local gain (P2 +1.5 head-to-head): the first such disagreement,
  noted under PV2 in `docs/arena-uploads.md`. No pending candidate.
- Why (2026-11-03, `docs/data/study-2026-11-03-v07-arena/`): on the arena the kiting halves the HP lost per
  contact turn (0.9 and 0.3 against v06's 1.2 and 0.9) but the queen leaves her towers' cover (34 % of the
  contact turns near a tower against 90 %), the knights chase her for 50-130 turns without dying, the
  top-ups halve (36 against 73 per game; 4 towers at 2,364 HP against 5 at 3,180) and the kills of the enemy
  queen fall from 68 to 56.
- Candidate frozen as v08 (2026-11-03, kiting bound to the towers, the user's choice after the v07 study):
  `current?KITE=2,KITE_PULL=100` — every kiting step within an own tower's range, the pull to the nearest
  tower weighed like the distance from the knights (`MainBot.kite`, `docs/data/exp-2026-11-03-kite2/`). The
  queen stays near her towers 87 % of the contact turns locally (v07's rule 39 %). P2 screen on block 9
  (218000-219999) passed: S 0.6663 (CI 0.6516-0.6809) against v07, Δ +0.0010 against `boss`, Δ +0.1369
  against `field`, G0 on the quiet repeat; the local champion. Final evaluation on evaluation block 7
  (414000-415999), the user's decision: G0 on the repeats, S 0.6670 (CI 0.6522-0.6818) against v07, Δ 0.0000
  against `boss`, Δ +0.1484 against `field`; the upload recommendation S ≥ 0.60 is met. The local proxy
  over-rewarded v07's kiting, so the arena decides this one. Frozen as v08 on the user's decision; `submit`
  and both `procCheck` series: `docs/BOTS.md` (Artifacts).
- Candidate judged under P1 (2026-11-03): v06. Placements 27.09 and 25.39 (mean 26.24, SD 1.20) against
  v05's 25.39; pooled rating 25.75 ± 0.46 against 25.06 ± 0.35 (scale 1.95); M 2.59 (9 df). Neither
  rollback condition holds, so v06 is the selected version. The arena agrees with the local direction and
  size (P2: S 0.65 against v05, about +1.1 head-to-head; the arena +0.85 on the mean). No pending candidate.
- Late economy (2026-11-03, after v06's selection; `docs/data/exp-2026-11-03-late-income/`): the profile of
  v06's 120 arena games (87 wins; 24 deaths, 3 before turn 80; the opponents who beat it hold income 8 and 12
  waves against our 3 and 6, while our queen spends 74 turns on top-ups) led to `INCOME_LATE` (the income
  target after the ladder, upgrades and new mines out of the top-up turns). Development sweep against v06:
  4-6 → 0.505-0.513, 8 → 0.485, with TOWER_HP 500-600 → 0.36-0.43. Neutral locally, not screened, off by
  default. The economy's value against the arena field needs a local opponent with the field's balance.
- Field-balance opponent (2026-11-03, the user's choice; `docs/data/exp-2026-11-03-field-opponent/`): `field`
  (`cr.bot.field.FieldBot`, income 7-8 with 3 mines, 4 towers at 600, 17 knight waves; giants optional, off:
  they cost 20 pp). S 0.255 against v06, 0.735 against v03, 60/60 against `boss`. Against it our parked flags
  lose more than against v06 (INCOME_LATE −9..−12 pp, TOWER_HP=500 −7, MAX_TOWERS=4 −6, the defence off −9).
  Adopted into P2 as gate G4 (Δ against `field` on the block's 2000 maps ≥ −2 pp; PV2, `docs/local-screen.md`),
  the user's decision 2026-11-03.
  `cr.tools.LocalProfile` prints a bot's local profile in cgStudy's terms.
- v07's local record (2026-11-03, kiting; the user's choice after the field opponent): `current?KITE=1` — under
  knights within 250 the queen MOVEs away from them under her towers' cover instead of standing at a tower
  topping it up. Study `docs/data/study-2026-11-03-arena-winners/` (the arena winners over v06 MOVE on 42 % of
  their turns under knights and lose a third less HP per contact turn; v06 never moves). P2 screen on block 8
  (216000-217999) passed with G4: S 0.6946 (CI 0.6784-0.7109) against v06, Δ +0.0015 against `boss`, Δ +0.0309
  against `field`, G0 clean (`docs/data/exp-2026-11-03-kite/`); the local champion, about +1.6 rating points
  head-to-head. Final evaluation on evaluation block 6 (412000-413999), the user's decision: G0 on the quiet
  repeat (4 slow turns on consecutive maps in the first run were host noise), G1 S 0.6803 (CI 0.6641-0.6964)
  against v06, Δ +0.0010 against `boss`, Δ +0.0352 against `field`; the upload recommendation S ≥ 0.60 is met.
  Frozen as v07 on the user's decision; `submit` and both `procCheck` series: `docs/BOTS.md` (Artifacts).
  Dropped in the sweep: KITE_RANGE 500
  (−12 pp against `field`). The artifact merger strips comments since 2026-11-03 (the code had grown past
  100,000 characters with them; about 79,000 without).
- Candidate judged under P1 (2026-11-03): v05. Placements 23.93 and 26.47 (mean 25.20, SD 1.80) against
  `route`'s 22.50; pooled rating 24.90 ± 0.37 against 22.05 ± 0.35 (scale 1.61); M 2.77 (7 df). Neither
  rollback condition holds, so v05 is the selected version. With the third upload (25.77) the verdict
  stands: mean +2.89 against −M −2.61, rating +2.87 against −2 SE −0.97. The arena agrees with the local direction
  (P2: S 0.76 against v04, about +1.7 head-to-head) and exceeds its size. The earlier
  judgements (`route` 2026-11-02, v03 2026-10-30) are in `docs/arena-uploads.md`.
- Deferred candidate (2026-11-03, the army direction; `docs/road-to-legend.html`, v06):
  `current?BARRACKS=2,BARRACKS_AFTER_TOWERS=4,TRAIN_SYNC=1,MAX_TOWERS=6` (a second knight barracks once 4
  towers stand, both released together, 6 towers). P2 screen on block 6 (212000-213999) passed: S 0.5473
  (CI 0.5331-0.5614) against v05, Δ 0.0000 against `boss` (its games end before the flags act), G0 on the
  quiet repeat, G3 skipped (`docs/data/exp-2026-11-03-army/`); the local champion by the policy. About +0.3
  rating points head-to-head, below the upload recommendation (S ≥ 0.60). Final evaluation on evaluation
  block 4 (408000-409999), the user's decision: G0-G2 pass, S 0.5480 (CI 0.5327-0.5633) against v05, Δ
  −0.0010 against `boss`, no failure; S < 0.60, so the upload recommendation is not met and an upload would
  be the user's exception. The user's decision (2026-11-03, evening): deferred, no upload, the flags stay in
  the code off by default (the recommendation: +0.3 is inside the arena's noise, M 2.61, and the arena cannot
  measure it; later it may join a safety candidate to reach 0.60). The local champion stays v05. Flags
  tried and dropped in the sweep: an early or late second barracks, a third barracks, the forward placement.
- v06's local record (2026-11-03, the queen's safety, the user's choice after the army):
  `current?THREAT_TOWERS_NEAR=2,THREAT_RADIUS=500,BARRACKS=2,BARRACKS_AFTER_TOWERS=4,TRAIN_SYNC=1,MAX_TOWERS=6`
  (under threat a second tower within 500 of the queen, plus the deferred army flags). Study
  `docs/data/study-2026-11-03-queen-safety/` (1029 of 1103 hit turns in v05's arena deaths spent at one tower
  topping it up; `cr.tools.DeathTrace`). P2 screen on block 7 (214000-215999) passed: S 0.6420 (CI
  0.6261-0.6579) against v05, Δ +0.0030 against `boss`, G0 clean, G3 skipped
  (`docs/data/exp-2026-11-03-safety/`); the local champion. Final evaluation on evaluation block 5
  (410000-411999), the user's decision: G0-G2 pass, S 0.6519 (CI 0.6356-0.6682) against v05, Δ 0.0000 against
  `boss`, no failure; the upload recommendation S ≥ 0.60 is met (about +1.1 rating points head-to-head).
  Frozen as v06 on the user's decision; `submit` and both `procCheck` series: `docs/BOTS.md` (Artifacts). The safety flag alone: 0.635 and 0.605 on the two development blocks (not screened).
- v05's local record (procCheck 400/400 of the artifact; P2
  (`docs/data/exp-2026-11-03-mines-first/`): screen block 5 (210000-211999) S 0.7645
  (CI 0.7492-0.7798) against v04, Δ +0.0100 against `boss`, G3 skipped; G0 by the quiet repeat (the first
  run's 5 slow turns on 4 consecutive maps were host noise). From the study 2026-11-03
  (`docs/data/study-2026-11-03-losses/`: every stronger group opens with a mine). The other study
  parameters lose or do nothing locally against v04: income target 5 (0.29), top-up threshold 400
  (0.29), 4-6 towers (0.40-0.52), walking to upgrade mines (no change); the local opponents are
  knights-only and tower-heavy, so the tower parameters stay for the arena to judge. Final evaluation
  on evaluation block 3 (406000-407999), the user's decision: G0-G2 pass, S 0.7556 (CI 0.7401-0.7712)
  against v04, Δ +0.0150 against `boss`, no failure; the upload recommendation S ≥ 0.60 is met. The route
  steps 2-4 are parked (1-2 walking turns per game left).
- Walking diagnostics: `./gradlew legScan` (`cr.tools.LegScan`), baselines in the same README.
- Bronze boss: "Princess Boss" (arenabossId 175, agentInitialId 1870317, division 219), from the IDE
  session 2026-10-28; its battles are not listed by `findLastBattlesByAgentId`. First measured 2026-11-03:
  v06's placement games include three against agent 1870318 (no pseudo), rating **27.63** at the fetch
  (`docs/data/arena-6842260-games-2026-11-03.json`), all lost; on 2026-11-03 23:00 its rating was 28.08 falling
  to 27.90 during v08's placement (`docs/data/arena-6843773-games-2026-11-03.json`), and v08 won 3 of its 7
  games against it; v08's first placement 27.85 is 0.05 below it, v07's mean 25.53 about 2.4 below. Earlier bound: above about 27.1 (the Bronze leaderboard of
  2026-10-30, `docs/data/leaderboard-bronze-2026-10-30.json`). The local `boss` spec is the repository's Default AI: a floor, not this boss.
- Rival opponent (2026-11-06, `docs/data/exp-2026-11-06-rival/`):
  R0 = `field?KITE=1,MINES_FIRST=2,TOWER_HP=700,GIANTS=1,GIANT_TURN=80,GIANTS_MAX=2`, the closest the ladder
  gets to the strongest four Silver players.
  - v09 scores 0.703 against it (`field` 0.93). Against R0 the versions v05-v09 score 0.27, 0.37, 0.41, 0.65 and
    0.70, the Bronze arena's order of steps.
  - Gate G5 of P2 since PV4 (2026-11-06; spec `rival`, `docs/local-screen.md`).
- Income candidate (2026-11-06, `docs/data/exp-2026-11-06-income/`): the late income gains 1-2 pp against R0 and
  loses the v09 mirror (our half's sites are towers when the ladder ends, and the walks to far mines kill the
  queen). Five towers with the late income and no walk while enemy knights are within 1000
  (`current?MAX_TOWERS=5,INCOME_LATE=6,LATE_CLEAR=1000`) failed the P2 screen on PV3 screen block 1: S 0.5016
  (CI 0.4898-0.5135) against v09, G1 fails; +1.79 pp against R0, +0.31 pp against `field`, G2 not established (boss timeouts on 48 of the 500 maps of the candidate's series, none in v09's). Our own
  giants lose 21 pp against R0. All new flags stay off; v09 stays the local champion.
- Giants answer (2026-11-06, `docs/data/exp-2026-11-06-giants/`): R0's giants knock down 3.8 of v09's towers a game
  and double its queen's deaths. Topping up the attacked tower (`GIANT_GUARD`) loses 1.8-3.3 pp against R0.
  Archers (`ARCHERS=1,ARCHER_RANGE=1000`) gained +3.05 pp on the development seeds. On PV3 screen block 2 they are
  +0.36 pp (CI -0.88..+1.60) against R0 and -0.99 pp against `field?GIANTS=1`, with v09's games against v09 and
  `field` (a targeted fix by P2's letter), boss delta 0.0000 with v09's games (passes the targeted fix's -1 pp). Not adopted by the user's decision, against P2's letter (a passing targeted fix joins
  the local champion): no gain on fresh seeds; the flags stay off.
- Knight waves (2026-11-06, `docs/data/exp-2026-11-06-waves/`): holding a ready wave until the enemy queen comes
  near our barracks loses 6.9-19.8 pp against R0 (the queen almost never leaves her towers' ranges, and a held wave
  takes half the HP). The second knight barracks at the centre (`current?BARRACKS_FORWARD=50`) on PV3 screen
  block 3: S 0.5426 (CI 0.5293-0.5560) against v09, +3.09 pp against R0, +0.81 pp against `field`, G2 boss delta 0.0000 (1.000 against 1.000),
  G0 by repeats (the 2-thread repeats held the same 12000 games, and the 8 maps still slow there, repeated one at a time in 1 thread, were identical and clean); passes the P2 screen; frozen as v10, the default (the user's decision).
- v10's final evaluation (2026-11-06, PV3 evaluation block 0): S 0.5764 (CI 0.5626-0.5902) against v08; G2 passes: boss delta 0.0000 (1.000 against 1.000); G4 passes: field delta +0.0149 (CI +0.0063..+0.0234); G5 passes: rival delta +0.0843 (CI +0.0683..+0.1002); G0 by quiet repeats: v10's three series repeated with 2 threads held the same 12000 games without a slow turn. G0-G2, G4 and G5 pass (G3 skipped): v10 passes the final evaluation against v08; S < 0.60, so no upload recommendation (an upload would be the user's
  exception).
- v10's artifact (2026-11-07): `21665009…`, 86,080 characters, build `8c3b0d9a`, config `ca7e6562`; procCheck vs v01 100 maps @5000: 200/200 identical to current, 199 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 333.3 ms, later 3.5 ms; vs boss 100 maps @6000: 200/200 identical to current, 200 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 341.1 ms, later 7.1 ms (logs `replays/bench/exp-2026-11-06-waves-eval/proccheck-v10-*.log`).
  The kept copy is `artifacts/21665009/Player.java`. Committed and merged into master (bac2788; a clean export
  rebuilds the bytes); uploaded 2026-11-07 as v10 uploads 1 and 2 (upload 2 is the arena entry above).
- v10's Silver games (the study of 2026-11-07, `docs/data/study-2026-11-07-tower-fire/`; its README has the numbers):
  - against opponents below 19 it wins about what its rating predicts (72 % against 75 %; v08 77 % against 72 %),
    against those at 21 and up and the boss 10 of 15 where the model expects 43 % (v08 12 of 41);
  - 24 of its 31 losses to opponents below 19 are deaths (median turn 142) against opponents with income 6 at turn
    100 to our 3 and knights on the board, as in v08's losses;
  - its queen loses 5.1 ± 1.2 HP a game to enemy towers (v08 3.2 ± 0.7), mostly on walks to BUILD TOWER and BUILD
    MINE targets with no enemy knight within 250; 12 of its 43 deaths took 10+ HP from towers in their last 30 turns.
- SAFE_LADDER (2026-11-07, the user's "Да, начинай"; `docs/data/exp-2026-11-07-safe-ladder/`): a site on the enemy
  half is a ladder target only while the straight walk to it stays out of every enemy tower's range.
  - P2 on PV3 screen block 4 as a targeted fix: 148 of 2000 maps changed against v10's mirror, S 0.5030 (CI
    0.5000-0.5060), boss delta 0.0000, field 0.0000, rival +0.0013, G0 by the quiet repeat. It passes; the default
    since v11 (the user's decision).
  - Locally the defect is rare (0.3-0.9 HP a game to enemy towers, 5.1 on the arena). On v10's 160 arena games the
    flag changes a decision in 31: 20 losses with 17 queen deaths and 667 tower HP after the change, 11 wins.
- v11's artifact (2026-11-07): `cf71d566…`, 86,973 characters, build `cf3b2e46`, config `bc23e79d`; procCheck vs v01 100 maps @5000: 200/200 identical to current, 200 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 372.0 ms, later 7.6 ms; vs boss 100 maps @6000: 200/200 identical to current, 200 wins, 0 timeouts, 0 kills, no extra, late or stderr lines, max first turn 370.6 ms, later 4.8 ms.
  A second build and a clean export of the working tree rebuilt the same bytes. Committed and merged into master on
  2026-11-07; the kept copy is `artifacts/cf71d566/Player.java` in the main checkout. Uploaded 2026-11-07 as v11
  uploads 1 and 2 (upload 2 is the arena entry above).
- The second tower before the first wave, retried over v11 (2026-11-07, `docs/data/exp-2026-11-07-first-wave-gold/`):
  `WAVE_TOWERS=2` and `TOPUP_FROM=2` score 0.45 against v11 on the development seeds and lose 2.5-7 pp against
  `field` and `rival`. Rejected before a screen; the flags stay off.
- v13 in Gold (the study of 2026-11-09, `docs/data/study-2026-11-09-v13-gold/`; its README has the numbers):
  - 73 losses in 180 games: 39 HP races and 34 deaths; against opponents rated 20 or more, 31 deaths and 28 lost races;
  - the gate moved the midgame contact damage from the walks to the towers (15.5 → 15.7 HP a game against a stronger
    field) and slowed the ladder (3.8 towers at turn 100, v12 4.2); v13 wins turns 0-50 by 7 HP and loses turns 100-200
    by 5;
  - the HP a contact turn costs our queen falls with the own towers covering her (1.11 under one, 0.46 under two, 0.17
    under three); 27 of the 31.6 HP a lost game costs in midgame contacts go under one or two, and a better-covered spot
    is within three steps on about half of those turns; the local panel shows the same gradient;
  - 42.5 of our turns a game top up a tower that is already full; the opponents train 1.7 times our knights from turn
    50 (income 5 against 3) at the same HP a knight; five economy arms of existing flags give nothing over v13;
  - the local opponents release their midgame waves from 1,230-1,260 away, the Gold field from 990, and the field's
    waves hurt two to seven times more.
- v14 in Gold (the measurement of 2026-11-10, `docs/data/study-2026-11-10-v14-cover/`; its README has the numbers):
  - v13 would have commanded otherwise in 158 of the 180 games, on 15 % of the turns, and half as often in the games
    we lose;
  - three or more own towers cover the queen on 54 % of her contact turns from turn 50 (v13 39 %; +14.4 points, 95 %
    interval +6.5..+22.7) and 15.4 contact turns a game pass under one or two towers (21.2); the HP lost on contact
    turns falls from 15.8 to 12.6 a game, which is not established (−8.1..+1.3);
  - against opponents rated 22 or more: 57 % under three or more (27 %), deaths 6 of 41 (14 of 45), lost races 17
    (13);
  - the 26 deaths (v13 34) are the games without a tower line: 2.8 own towers on the contact turns, an opponent with
    twice the income; the ladder, the income and the knights trained are v13's;
  - an episode begun on open ground costs 3.40 HP against 1.13 at a tower, but the class is a mixture (corrected with
    the open-ground experiment): the hold's own spots off the towers cost 1.86 HP an episode (0.86 HP a game), the
    queen caught at a mine upgrade or at a build on a free site she touches 3.7 and 10.9 (1.4 HP a game; v13 0.71);
  - upload 2's seven losses to opponents rated below 17 are not tied to the rule (v13 would have played two of the
    three deaths turn for turn; in six the opponent out-earned us at turn 100); v12's and v11's uploads had such runs
    too.
- v15 in Gold (the measurement of 2026-11-11, `docs/data/study-2026-11-11-v15-sites/`; its README has the numbers):
  - v14 would have commanded otherwise in 161 of the 180 games, on 2.6 % of the turns, first at turn 31 (median): a
    tower on another site or the walk to a tower's site aimed elsewhere;
  - the sites are the local ones: the third tower is built with 1.55 own towers within 400 (v14 1.13; +0.43, 95 %
    interval +0.29..+0.55; locally 1.50-1.59), and the ladder is no slower (the third tower on turn 51 as before, the
    fourth on 70 against 75, the second barracks in 72 % of the games against 67 %);
  - she stands under three or more by turn 60 in 72 % of the games (62 %; +10.0, +0.6..+19.4), but the share of her
    contact turns from turn 50 under three or more is 53.5 % against 53.7 % (−0.3, −9.2..+8.5; locally +8 to +13
    points): the turns with three towers standing and no covered spot within 300 halve (2.1 → 1.1 a game) and the
    turns under four or more rise (7.2 → 8.8), as locally, while the turns under exactly three fall (10.9 → 8.8) and
    those with two towers or fewer standing do not (6.9 → 8.1);
  - the HP lost to knights from turn 50 is 11.5 a game against 12.6 (−1.1, −5.4..+3.3), not established; deaths 25
    against 26, lost races 34 and 34; no band of opponents and not the 53 shared opponents show a difference;
  - of the 19.5 HP a game the queen loses to knights, 8.0 fall before turn 50 and 5.1 where two own towers or fewer
    stand: two thirds are outside the reach of the hold and of the sites; 22 of the 34 lost races are behind at turn
    50, in both versions;
  - upload 2 again lost to opponents rated below 17 (9 of 37; 11 of 48 over both uploads, −1.9 SD of the rating
    model): seven deaths, six of them to an opponent with more income at turn 100, and four races;
  - the addendum with the third placement (90 games, 54 of them against players rated 22 or more): the findings
    stand on 270 games (the third tower's links +0.41, +0.29..+0.52; the contact turns under three or more +1.1
    points, −6.8..+9.2; under four or more +5.8 points, +0.6..+11.1; HP from turn 50 +0.8, −3.4..+4.8). Against 22
    and up v15 wins 44 % like v14 (29 of 66, 18 of 41). Below 17 both versions win 78-79 % where their ratings expect
    about 90 % (66 of 84 over five placements; v12 and v13 had 52 of 61).
- The open-ground experiment (2026-11-10, the user's "Да, проверь"; `docs/data/exp-2026-11-10-open-ground/`): not
  adopted.
  - `OVERLAP_TOUCH=9` (the hold and the flight at the towers' touch points only) scores 0.4909 (0.4802..0.5016)
    against v14 on 2000 development maps, −0.7 pp against `rival`, −0.4 pp against `field`; `OVERLAP_TOUCH=1` (a spot
    off the towers only for two more towers) 0.4994 (0.4889..0.5098), −0.0 and −0.3 pp;
  - without the spots off the towers the contact turns under three or more own towers fall by 3-5 points and the HP
    lost to knights from turn 50 does not fall; a spot that adds two towers is worth taking (+0.85 pp against v14,
    the interval above zero), one that adds a single tower changes nothing measurable;
  - the flag is in `current`, off; no screen was run.
- The gate-touch experiment (2026-11-10, the user's "Да, проверь"; `docs/data/exp-2026-11-10-gate-touch/`): not
  adopted.
  - `CLEAR_TOUCH` puts the gate's hold before the touch rule's upgrade of a touched mine (1), new mine or barracks
    on a touched free site (2) and new tower there (4). On 2000 development maps against v14: 1 scores 0.5034
    (0.4977..0.5090), 3 scores 0.5066 (0.4991..0.5142), 2 is level (0.5000), 4 loses (0.4904, −1.6 pp against
    `rival`), 7 scores 0.4960;
  - with 1 the episodes begun at a mine upgrade vanish and the queen loses 0.66 HP a game less from turn 50 in the
    mirror, but 0.5-0.8 upgrades a game are never made, the income at turn 150 is 0.1-0.25 lower and the enemy queen
    loses 0.35-0.8 HP a game less to our knights;
  - a new tower on the touched site is worth building with the knights within 500: set aside, 0.1-0.2 fewer own
    towers stand at turn 150;
  - the flag is in `current`, off; no screen was run.
- The tower-sites experiment (2026-11-10, the task of the session that keeps the plan;
  `docs/data/exp-2026-11-10-tower-sites/`): the bar is met and the P2 screen passed; **by the user's decision
  `SITE_NEAR=50` is the default, frozen as v15** (the champion's block at the top of this page).
  - v14's ladder already clusters the towers (the second stands within 400 of the first in five games of six), which
    left the third and the fourth tower to the choice of the site;
  - two flags on the ladder's tower-phase target, from the second tower on: `SITE_NEAR=P` adds P % of the distance to
    the second-nearest own tower, `SITE_COVER=W` takes W off for each own tower covering the site, up to two. On 2000
    development maps all ten arms score 0.537-0.556 against v14 and +1.5 to +5.6 pp against `rival`; the heavier the
    weight, the lower against v14 and the higher against `rival`; the two measures act alike;
  - `SITE_NEAR=50`, the highest against v14 (0.5561), in the profiles: three or more own towers over the queen on
    78 / 55 / 77 % of her contact turns from turn 50 against v14 / `rival` / `field` (v14 65 / 48 / 65 %), 2.3 / 1.7 /
    0.7 HP a game less to knights from turn 50, fewer deaths (5 / 9 / 0 per 400 games against 10 / 20 / 2), and the
    ladder no slower (0.1-0.2 more towers at turns 100 and 150, the second barracks four to five turns earlier);
  - the screen on screen-pv3 block 8: S 0.5425 (0.5292..0.5558) against v14, rival +3.2 pp, field +0.8 pp, boss
    unchanged, no failure. `SITE_COVER` and the heavier arms were not screened (`SITE_NEAR=100` and both flags
    together score 0.544 and 0.550 against v14 and +4.7 and +4.9 pp against `rival` on the development maps);
  - the final evaluation of v15 against v14 on evaluation-pv3 block 4: S 0.5510 (0.5377..0.5643), rival +2.5 pp,
    field +0.4 pp, boss unchanged;
  - on the arena (three Gold uploads, 2026-11-11): 21.87, 21.05 and 23.76, mean 22.23 against v14's 22.61; selected
    by P1 on the first two, with no sign of the local gain and none of a loss, and replaced by v16 on 2026-11-14 (the
    previous selected version's block above);
  - `SITE_COVER` left `current` with the retirement of 2026-11-14 (its record stays in `cr.bot.Params`). The next screen block is 10, the
    next evaluation block 6 (`docs/data/seed-ledger.json`).
- Waiting on the user:
  - a revision of the proxy for Legend (PV8): PV1-PV7 lapsed with the promotion, so no P2 candidate is promoted before;
    whether `gboomR` joins the panel beside the gates (its `FieldBot` knob is in the code; it read the retirement at
    +9.34 pp, which the arena did not show); and
    whether the flood opponent joins
    P2's panel as a named spec (a PV8: a gate, or the benefit's evidence beside the gates), the barracks-first
    opponents `rush6` and `rushF` and the giant boomer of 2026-11-18 now beside it. On record: the queen under
    an enemy tower's fire and the equal scores as player 1 (v20's Gold games), the economy (the third mine and the
    towers' HP against the top of Legend's: no form that does not lose locally), the gate at three enemy mines
    (level over v21 on 2026-11-18), the wider kiting rollout once its worst turn is cut, the
    backlog of 2026-11-15 (`TRAIN_END`, late mines off the knights' line, the defence rule's site). Done since 2026-11-13: the rival with the
    forward barracks (R1, gate G5), the economy with the dead turns (v16), the kiting rollout (v17), the replay proxy as
    gate G6 (PV7) and the second tower before the first wave (v18). Older candidates on record: what the tower-sites experiment left untried (a heavier weight on a fresh
    block, the same measure for the defence rule's and the touch rule's towers); the first 50 turns, which hold 8.0 of
    the 19.5 HP a game the queen loses to knights, and the turns with two own towers or fewer standing (5.1), while the
    class the sites act on holds 1.0 (the measurement of v15's games) — explored on 2026-11-14 (`docs/data/study-2026-11-14-first-wave/`,
    `docs/data/exp-2026-11-14-first-wave-hold/`): the hold at her tower inside the first-wave window or with one tower loses 0.28-0.40
    against v16, the kiting from 350-400 0.36-0.41, the hold from the second tower is level; what remained of the line, the first
    tower's pump capped by the wave's distance, is v18's rule (the `WAVE_TOWER_HP` family was level on 2026-11-09 over v12 with the whole-window trigger); the cover after an errand (the measurement of
    v16's games, `docs/data/study-2026-11-14-v16-mines/`: the contact turns under four towers or more fell 5.4 points as the
    mirror alone predicted, the HP and the deaths rose inside their intervals; a candidate would return the queen to
    the spot she held, judged on the mirror). The two narrow follow-ups of the measurement of v14's games are tested and not adopted (the
    open-ground and gate-touch experiments above). The off flags left the artifact on 2026-11-14 (82,190 characters of 100,000;
    `docs/data/exp-2026-11-14-retire-flags/`). The Gold ladder on 2026-11-08: 347 agents, none
    eligible, top 26.54 (`docs/data/leaderboard-gold-2026-11-08.json`); the boss's own score was 27.37 on 2026-11-11
    (Gold boss, above): v20's mean is 2.8 below it, v19's 2.3, v18's 3.7, v17's 4.3, v16's 5.7, v15's 5.1, v14's 4.8;
  - the code of 3315948 in `refs/old-3315948/Player.java` (opponent `old`, gate G3 of P2).
- Policies: P2 locally with gates G0-G6 (`docs/local-screen.md`; PV7 since 2026-11-15, G6 by `tools/proxy_pair.py`), then `submit` and both `procCheck`, then P1 on the arena
  (`docs/arena-uploads.md`, `tools/arena_compare.py`, registry `docs/data/arena-uploads.json`), then the proxy's forward
  check on the candidate's own games (PV7).
- Simulator: live rules in `cr.core`, listed in `docs/rules/inferred.md`; original validation corpora
  `replays/cg/legend-top` (88), `replays/arena/legacy/bronze/upload-01/games` (10) and
  `replays/cg2` (138, Bronze/Silver/Gold). Arena storage: `docs/arena-uploads.md`, Replay storage. Open questions:
  - the tie-break at equal scores: CG ranks player 0 first in every known game (`docs/rules/inferred.md`),
    while the simulator scores a draw;
  - the survivor's score after an opponent's mid-game timeout, one game off by 1 HP.
- Benches: numbers measured before the live rules (2026-10-28) used the old engine; current numbers
  are in `docs/BOTS.md`.
- Live Bronze statement captured: `docs/rules/bronze.live.html` (differs from the repo text only in
  knight HP 25 and 250 turns).
