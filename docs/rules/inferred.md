# Live rules inferred from replays

Base: `csj/code-royale@349924a` ported 1:1 into `cr.core` (Kotlin evaluation order, squared
distance comparisons, Kotlin `split`, `Vector2.Zero` assignment ignored), with the live
differences below.

Evidence: `./gradlew cgValidate` on 236 replays, 2026-10-28:

- `replays/cg`: 88 Legend top-10 games and 10 games of our Bronze entry
  (`docs/data/replays-legend-top-2026-10-28.json`);
- `replays/cg2`: 138 games fetched as a second corpus: Bronze 58, Silver 38, Gold 42; archers
  spawn in 12 of them, giants in 27; 2 games contain build conflicts
  (`docs/data/replays-cg2-2026-10-28.json`).

Result in strict mode (no corrections): **97/98 and 137/138 games match on every turn**
(15,374 and 20,438 turns). Units match on 100% of turns, and summary warnings on 113/113 and
3407/3407 turns. In the two remaining games only the winner of a tie differs (see below).

## Confirmed

| Item | Live | Repository | Evidence |
| --- | --- | --- | --- |
| Max turns | 250 | 200 | live statements; 24/88 Legend games end at exactly 250 |
| Knight HP at spawn | 25 | 30 | 8600/8600 knight spawns show "Health: 25"; live Bronze statement table |
| Tower damage distance | from the site centre: `MIN + int((attackRadius - dist(centre))/200)` | from the site edge (`dist - siteRadius`) | creep HP corrections under resync 447 → 1 (98 replays) |
| Collision entity order | each player's creeps (creation order), then that player's queen; sites last. This is the pre-918c375 `players.flatMap { it.allUnits() } + obstacles` | all creeps, then both queens, then sites | plain-turn unit match 89.69% → 100% (cg) and 91.65% → 100% (cg2). It is the only one of 8 natural orders that fits (next best: 98.96% and 97.69%) |
| Spawn position | creep `iter` starts at the site centre + `[(1,-1), (-1,1), (1,1), (-1,-1)][iter]` for both players, then moves 30 towards the enemy queen; one `fixCollisions(999)` per completed barracks | centre + `c*(iter, iter)`, c = -1 for player 1 | replay frames commit the pre-collision position at time 0. Fit: 8528/8636 creeps (cg); knights 8661/8752, archers 49/50, giants 39/40 (cg2). A 0.05 grid around each corner fits worse. Spawn-turn unit match 0.09% → 100% |
| Structure order | towers shoot, then barracks spawn, then mines collect; each group in site order (the statement's sequence) | plain site order, spawning inside the loop | in site order, 226 simulated tower shots hit creeps spawned that turn; none exists in the replays. Tower projectiles aim at positions from before the spawn collisions (814 vs 0) |
| Dead creeps | removed only at the end of the turn: until then they are still tower targets and take part in the spawn collisions | same | contradicts the statement's "dead creeps removed" right after the towers. Replay projectiles hit already-dead creeps; queen positions are exact only with 0-HP creeps in the spawn collisions (e.g. 910380279 t56, 895529937 t39) |
| TRAIN cap | refused (warning, no gold spent) when the player's living creeps plus the requested creeps exceed 30. Creeps in training do not count; the gold check comes first; with more than 30 creeps an empty TRAIN also warns | none | warning "Training too many creeps (N total units requested; 30 maximum)": 22/22 occurrences match N. Variants that count training creeps or check the cap before gold fit worse |
| Build conflict | when both queens build on one site, player 1 builds on even 0-based turns (the statement's "turn 0") and player 0 on odd ones | `removeAt(turn % 2)` with the SDK turn index (1 on the first turn) | 5 conflicts in 2 games, builder read from the colour of the structure image; strict 906051728 passes all 250 turns only with this parity |
| Map generation (Bronze+), queen start HP 25..100 | as repository | — | 236/236 |
| Economy, building, queen movement, creep movement and damage | as repository | — | 0 mismatches on 35,812 turns |
| Archers and giants | as repository: HP 45/200, speed 75/50, archer range 200, damage 2 (10 to giants), giant bust 80 | — | 536 archer and 990 giant plain turns are exact; 286 tower busts by giants |

## Not explained

1. **Tie-break.** A hundred and two games end with equal scores:
   - 911493205 (turn 250, 11:11);
   - 908057307 (both queens die on turn 72, 0:0);
   - 913398184 (v02 upload 1, 2026-10-30, both queens die on turn 38, 0:0);
   - 913453290 (v02 upload 2, 2026-10-30, turn 250, 50:50);
   - 913522461 (v03 upload 1, 2026-10-30, turn 250, 50:50; player 0 was the opponent);
   - 916297591 (v08 upload 4, Silver, 2026-11-04, turn 250, 28:28; player 0 was the opponent);
   - 916719390 (v08 upload 5, Silver, 2026-11-04, both queens die on turn 146, 0:0; player 0 was us);
   - 917804072 (v10 upload 1, Silver, 2026-11-07, turn 250, 7:7; player 0 was us);
   - 917810075 (v10 upload 2, Silver, 2026-11-07, turn 250, 7:7; player 0 was us);
   - 917833240 (v11 upload 1, Silver, 2026-11-07, turn 250, 77:77; player 0 was the opponent);
   - 917834882 (v11 upload 1, Silver, 2026-11-07, turn 250, 23:23, against the Silver boss; player 0 was us);
   - 917850788 (v11 upload 3, Gold, 2026-11-07, turn 250, 95:95; player 0 was us);
   - 917985146 (v11 upload 4, Gold, 2026-11-07, turn 250, 35:35; player 0 was the opponent);
   - 917987888 (v11 upload 4, Gold, 2026-11-07, turn 250, 68:68; player 0 was us);
   - 918143672 (v12 upload 1, Gold, 2026-11-07, turn 250, 75:75; player 0 was us);
   - 918166983 (v12 upload 2, Gold, 2026-11-07, turn 250, 51:51; player 0 was us);
   - 919175620 (v13 upload 1, Gold, 2026-11-09, turn 250, 70:70; player 0 was us);
   - 919249780 (v12 upload 3, Gold, 2026-11-10, turn 250, 31:31; player 0 was us);
   - 919263364 (v14 upload 1, Gold, 2026-11-10, turn 250, 38:38; player 0 was the opponent);
   - 919264164 (v14 upload 1, Gold, 2026-11-10, turn 250, 55:55; player 0 was the opponent);
   - 919316915 (v14 upload 2, Gold, 2026-11-10, turn 250, 79:79; player 0 was us);
   - 919623558 (v15 upload 1, Gold, 2026-11-11, turn 250, 17:17; player 0 was us);
   - 919633674 (v15 upload 2, Gold, 2026-11-11, turn 250, 55:55; player 0 was us);
   - 920032727 (v15 upload 3, Gold, 2026-11-11, turn 250, 55:55; player 0 was the opponent);
   - 921463673 (v16 upload 2, Gold, 2026-11-14, turn 250, 39:39; player 0 was us);
   - 921474921 (v16 upload 3, Gold, 2026-11-14, turn 250, 84:84; player 0 was us);
   - 921481455 (v16 upload 3, Gold, 2026-11-14, turn 250, 25:25; player 0 was us);
   - 921623688 (v17 upload 3, Gold, 2026-11-14, turn 250, 50:50; player 0 was the opponent);
   - 922191891 (v18 upload 1, Gold, 2026-11-16, turn 250, 50:50; player 0 was the opponent);
   - 922193079 (v18 upload 1, Gold, 2026-11-16, turn 250, 65:65; player 0 was us);
   - 922193886 (v18 upload 1, Gold, 2026-11-16, turn 250, 58:58; player 0 was us);
   - 922195780 (v18 upload 2, Gold, 2026-11-16, turn 250, 65:65; player 0 was us);
   - 922197140 (v18 upload 2, Gold, 2026-11-16, turn 250, 95:95; player 0 was us);
   - 922198129 (v18 upload 2, Gold, 2026-11-16, turn 250, 100:100, neither queen lost HP; player 0 was the opponent);
   - 922198588 (v18 upload 2, Gold, 2026-11-16, turn 250, 28:28; player 0 was us);
   - 922241870 (v18 upload 3, Gold, 2026-11-16, turn 250, 75:75; player 0 was us);
   - 922241927 (v18 upload 3, Gold, 2026-11-16, turn 250, 95:95; player 0 was the opponent);
   - 922650289 (v19 upload 1, Gold, 2026-11-16, turn 250, 74:74; player 0 was the opponent);
   - 922675135 (v19 upload 1, Gold, 2026-11-16, turn 250, 24:24; player 0 was us);
   - 922676671 (v19 upload 1, Gold, 2026-11-16, turn 250, 40:40; player 0 was the opponent, the Gold boss);
   - 922690751 (v19 upload 1, Gold, 2026-11-16, turn 250, 58:58; player 0 was us);
   - 922707506 (v19 upload 2, Gold, 2026-11-16, turn 250, 69:69; player 0 was us);
   - 922731591 (v19 upload 3, Gold, 2026-11-16, turn 250, 7:7; player 0 was the opponent, the Gold boss);
   - 922929846 (v19 upload 3 as the arena entry after its placement, Gold, the night before 2026-11-17, turn 250, 21:21;
     player 0 was us);
   - 923082651 (v20 upload 1, Gold, 2026-11-17, turn 250, 65:65; player 0 was the opponent);
   - 923095279 (v20 upload 1, Gold, 2026-11-17, turn 250, 48:48; player 0 was us);
   - 923189995 (v20 upload 2, Gold, 2026-11-17, turn 250, 90:90; player 0 was the opponent);
   - 923193823 (v20 upload 2, Gold, 2026-11-17, turn 250, 56:56; player 0 was us);
   - 923194757 (v20 upload 2, Gold, 2026-11-17, turn 250, 70:70; player 0 was the opponent);
   - 923207574 (v20 upload 2, Gold, 2026-11-17, turn 250, 70:70; player 0 was us);
   - 923278653 (v20 upload 2 as the arena entry after its placement, Gold, 2026-11-17, turn 250, 40:40; player 0 was the
     opponent);
   - 923304932 (v20 upload 2 as the arena entry after its placement, Gold, 2026-11-17, turn 250, 40:40; player 0 was us);
   - 923577515 (v20 upload 3, Gold, 2026-11-17, turn 250, 70:70; player 0 was the opponent);
   - 923584990 (v20 upload 3, Gold, 2026-11-17, turn 250, 31:31; player 0 was the opponent);
   - 923601994 (v20 upload 3, Gold, 2026-11-17, turn 250, 55:55; player 0 was the opponent);
   - 923895120 (v21 upload 2, Gold, 2026-11-18, turn 250, 60:60; player 0 was us);
   - 923895461 (v21 upload 2, Gold, 2026-11-18, turn 250, 61:61; player 0 was the opponent);
   - 923895685 (v21 upload 2, Gold, 2026-11-18, turn 250, 50:50; player 0 was the opponent);
   - 924297937 (v21 upload 3, Gold, 2026-11-18, turn 250, 55:55; player 0 was the opponent);
   - 924299872 (v21 upload 3, Gold, 2026-11-18, turn 250, 41:41; player 0 was the opponent);
   - 924429765 (v21 upload 3, Gold, 2026-11-18, turn 250, 65:65; player 0 was us);
   - 924512500 (v21 upload 4, Gold, 2026-11-18, turn 250, 94:94; player 0 was the opponent);
   - 924528047 (v21 upload 4, Gold, 2026-11-18, turn 250, 82:82; player 0 was the opponent);
   - 924529140 (v21 upload 4, Gold, 2026-11-18, turn 250, 92:92; player 0 was us);
   - 924567163 (v21 upload 4, Gold, 2026-11-18, turn 250, 42:42; player 0 was us);
   - 924584022 (v21 upload 5, Gold, 2026-11-18, turn 250, 60:60; player 0 was us);
   - 924591763 (v21 upload 5, Gold, 2026-11-18, turn 250, 70:70, against the Gold boss; player 0 was us);
   - 924605226 (v21 upload 5, Gold, 2026-11-18, turn 250, 29:29; player 0 was the opponent);
   - 925177973 (v22 upload 1, Gold, 2026-11-19, turn 250, 45:45; player 0 was us);
   - 925181260 (v22 upload 1, Gold, 2026-11-19, turn 250, 80:80; player 0 was the opponent);
   - 925184614 (v22 upload 2, Gold, 2026-11-19, turn 250, 25:25; player 0 was the opponent);
   - 925185719 (v22 upload 2, Gold, 2026-11-19, turn 250, 90:90; player 0 was the opponent);
   - 925187802 (v22 upload 2, Gold, 2026-11-19, turn 250, 90:90; player 0 was us);
   - 925416182 (v22 upload 3, Gold, 2026-11-19, turn 250, 65:65; player 0 was the opponent);
   - 925433145 (v22 upload 3, Gold, 2026-11-19, turn 250, 30:30; player 0 was the opponent);
   - 925925905 (v23 upload 1, Gold, 2026-11-19, turn 250, 89:89; player 0 was the opponent);
   - 925928491 (v23 upload 1, Gold, 2026-11-19, turn 250, 21:21; player 0 was us);
   - 925929690 (v23 upload 1, Gold, 2026-11-19, turn 250, 90:90; player 0 was the opponent);
   - 925930033 (v23 upload 1, Gold, 2026-11-19, turn 250, 50:50; player 0 was the opponent);
   - 925930971 (v23 upload 1, Gold, 2026-11-19, turn 250, 83:83, against the Gold boss; player 0 was us);
   - 925934279 (v23 upload 1, Gold, 2026-11-19, turn 250, 22:22; player 0 was the opponent, the Gold boss);
   - 925936936 (v23 upload 2, Gold, 2026-11-19, turn 250, 63:63; player 0 was the opponent);
   - 925939664 (v23 upload 2, Gold, 2026-11-19, turn 250, 97:97, against the Gold boss; player 0 was us);
   - 925959235 (v23 upload 3, Gold, 2026-11-19, turn 250, 30:30; player 0 was the opponent);
   - 926064639, 926092539 and 926093760 (v24 upload 2, Gold, 2026-11-20, turn 250, 89:89, 69:69, 93:93; player 0 was
     the opponent; recovered after the promotion);
   - 926069353, 926073110 and 926087694 (v24 upload 2, Gold, 2026-11-20, turn 250, 60:60, 66:66, 50:50; player 0 was us);
   - 926149454 (v24 upload 3, Legend, 2026-11-20, turn 250, 50:50; player 0 was us);
   - 926171603 and 926171778 (v24 upload 3, Legend, 2026-11-20, turn 250, 80:80 and 45:45; player 0 was the opponent);
   - 926815752, 926853762 and 926895796 (v24 upload 4, Legend, 2026-11-21, turn 250, 43:43, 25:25, 90:90; player 0 was
     us);
   - 926854594, 926860764, 926862534, 926864641, 926881440 and 926891885 (v24 upload 4, Legend, 2026-11-21, turn 250,
     30:30, 75:75, 45:45, 68:68, 100:100 with neither queen losing HP, and 20:20; player 0 was the opponent).

   The game result (`gameResult/findByGameId`) ranks player 0 first in all hundred and two, while the simulator
   calls a draw (`winner 0 vs -1`). A tie-break by seat would fit all hundred and two; it is not adopted on a hundred and
   two samples. No game of v01's 180 placement games had equal scores; v18's 286 Gold games have nine (v17's 270 one): six
   count as wins of ours as player 0 and three as losses as player 1; v19's 270 have six, three wins as player 0 and
   three losses as player 1, two of the losses against the Gold boss (a seventh, a win as player 0, came in the games its
   third upload played afterwards); v20's 295 have eleven, four wins as player 0 and seven losses as player 1; v21's 371 have thirteen, six wins as
   player 0 and seven losses as player 1, nine of the thirteen against one opponent, NitMpez, whose games deal and take
   a point or two of knight damage; v22's 270 have seven, two wins as player 0 and five losses as player 1; v23's 270
   have nine, three wins as player 0 (two of them against the Gold boss) and six losses as player 1 (one against it); v24's 310 (90 of them
   Gold games recovered after the promotion) have eighteen, seven wins as player 0 and eleven losses as player 1: three
   and three in Gold, one and two in its first Legend placement, three and six in its second (five of those nine against
   FrancoisB, whose eight games with us were all decided by 3 HP or less).

   The battle list (`findLastBattlesByAgentId`) says otherwise: it gives both players position 0, a draw,
   in each of our eighty-two such games with saved lists. That is every saved list that holds the finished game:
   80, 48, 24, 16, 27, 4, 15, 20, 9, 3, 19, 10, 33, 12, 12, 23, 15, 6, 10, 22, 9, 36, 28, 39, 9, 16, 20, 14, 12, 35, 27, 21, 18, 9, 9, 42, 18, 16, 8, 22, 11, 2, 61, 47, 37, 32, 31, 13, 2, 2, 51, 41, 25, 12, 10, 9, 179, 178, 44, 65, 47, 46, 5, 34, 26, 14, 34, 16, 29, 22, 11, 50, 31, 39, 28, 23, 21, 19, 4, 28, 16 and 16 lists for 913398184,
   913453290, 913522461, 916297591, 916719390, 917804072, 917810075, 917833240, 917834882, 917850788, 917985146,
   917987888, 918143672, 918166983, 919175620, 919249780, 919263364, 919264164, 919316915, 919623558, 919633674,
   920032727, 921463673, 921474921, 921481455, 921623688, 922191891, 922193079, 922193886, 922195780, 922197140, 922198129,
   922198588, 922241870, 922241927, 922650289, 922675135, 922676671, 922690751, 922707506, 922731591, 922929846,
   923082651, 923095279, 923189995, 923193823, 923194757, 923207574, 923278653, 923304932, 923577515, 923584990, 923601994,
   923895120, 923895461, 923895685, 924297937, 924299872, 924429765, 924512500, 924528047, 924529140, 924567163,
   924584022, 924591763, 924605226, 925177973, 925181260, 925184614, 925185719, 925187802, 925416182, 925433145,
   925925905, 925928491, 925929690, 925930033, 925930971, 925934279, 925936936, 925939664 and 925959235; v24's nine show the same in the rows recovered from the Gold opponents' lists (six) and in
   upload 3's own Legend list (three), and v24 upload 4's nine in every saved list of its own that holds the finished
   game: 285, 170, 169, 150, 144, 137, 84, 46 and 28 lists for 926815752, 926853762, 926854594, 926860764, 926862534,
   926864641, 926881440, 926891885 and 926895796. Which of the
   two CG's rating uses is not known. The manifests and `arena_compare.py` count by the game result's
   ranks, so such a game is a win for player 0. The battle-list summaries of `arena_snapshot.py` count it as
   neither: 47 wins against the manifest's 48 in v08 upload 5.
2. **Score after a mid-game timeout.** In 913520691 (v03 upload 1) the opponent timed out on turn
   115. Every turn matches, but CG scored the surviving queen 52 and the simulator 53. CG seems to
   finish the timeout's turn, so creeps still act, before it scores; the simulator ends the game when
   the kill happens (`Rules.finishKilled`). Turn-0 timeouts showed no difference, since no creeps exist
   then. The ranks agree. The rule is not changed on one sample. Two later mid-game timeouts of the
   opponent, 913807642 (turn 223) and 913829899 (turn 86, both v03 upload 3), score as the simulator
   does. Whether a finished turn could have changed the score there was not checked, so they neither
   confirm nor refute the explanation.

## Statement vs live code

The live Bronze statement differs from what runs live in these points:

- **Tower damage**: the statement measures from the edge of the firing range; live measures the
  distance from the site centre.
- **Dead creeps**: the statement's turn sequence removes them right after the towers shoot; live
  removes them at the end of the turn.
- **Collisions**: the statement says collisions are checked "at the end of every turn". Live there
  is one pass per creep substep and one `fixCollisions(999)` per spawning barracks. An extra
  end-of-turn pass drops plain-turn matches to 67-74%.
- **Site radius**: the statement says 60..110; the generator uses 60..90.
- **TRAIN cap**: the statement does not mention it.

## Method

Workflow `code-royale-live-rules` (run `wf_841110c2-70b`) used four investigators (spawn,
movement, turn order, second corpus). Each patch was then checked by a separate adversarial
verifier.

- The spawn, movement and turn-order rules were fitted on `replays/cg` only. Their verifiers
  confirmed them on `replays/cg2`.
- The build-conflict parity comes from `replays/cg2` itself, because `replays/cg` has no conflicts.

The patches were merged into one implementation without switches; the alternatives stay
reproducible from the archived patches. A mutation check reverts each rule alone: every revert
fails at least one unit test and the replay validation.

Patches, verdicts, scripts and outputs: `docs/data/inference-2026-10-28/`.
