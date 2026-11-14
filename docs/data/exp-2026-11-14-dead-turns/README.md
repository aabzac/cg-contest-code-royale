# Experiment 2026-11-14: the economy from the queen's dead turns (Gold, over v15; judged with R1)

## Why

- The v15 measurement (`docs/data/study-2026-11-11-v15-sites/`) closed the cover line: two thirds of the knights'
  damage lie in the first wave and in the games whose ladder never reaches three towers, and what is left is the
  economy under pressure: income 3 against 5 at turn 100, 3.8 mines against 6.6, 22 knights against 37 from turn 50
  (the v13 study, `docs/data/study-2026-11-09-v13-gold/`, sections 3-4).
- The queen's dead turns (the same study, section 5): 49.9 top-ups a game of a tower at 700 HP or more, 23.5 % of all
  her turns, 42.5 of them adding 10 HP or less (a tower at 790 or more); 28.3 with no knight within 500 (the ladder
  complete or held; median turn 209), 18.5 in the gate's state (median turn 137; 3.8 towers, income 2.5), 3.1 under a
  threat. At those top-ups a free site lies inside an own tower's range in 81-93 % (with gold in 63-84 %). The
  opponents' queens walk instead: MOVE with no knight within 500 on 25-31 % of their turns, 4.3-4.5 % of their turns
  are mine upgrades (ours 2.3 %), 2.4 % top up a full tower (ours 22 %).
- Every economy flag on the ladder has lost or stayed level locally (`INCOME_TARGET`, `INCOME_LATE` with and without
  `LATE_COVER`, `UPGRADE`, `MAX_TOWERS`: the v13 study's section 7, `docs/data/exp-2026-11-06-income/`,
  `docs/data/exp-2026-11-03-late-income/`), and the weakest-tower pump (`PUMP_LOW`) and the gate's HP filter
  (`CLEAR_HP`) are level (`docs/data/exp-2026-11-10-overlap/`). The reasons recorded: the ladder's income flags add walks
  across the midgame, where the waves catch her, and the local opponents' waves did not hurt. `CLEAR_TOUCH=1` showed the
  mirror values upgrades: 0.5-0.8 fewer a game cost it as much HP as it saved.
- Since 2026-11-14 the panel has the rival R1 (`rival1`, PV6, `docs/data/exp-2026-11-13-rival-forward/`): waves from
  954 away, Gold's median pressure on the queen, v15 at 0.587 against it, and the versions ordered.
- The proposal of 2026-11-13 and the user's "Да, начинай" (2026-11-14).

## Hypothesis and success bar (written before the comparisons)

**The flag** (`cr.bot.Params`, off by default, so `current` plays as v15): `DEAD_MINE=R` with `DEAD_HP` (700),
`DEAD_CLEAR` (500) and `DEAD_CLEAR_HP` (0). When the rule in force tops up the own tower she touches at `DEAD_HP` HP or
more, with no enemy knight within `THREAT_RANGE` and none within `DEAD_CLEAR` (knights with `DEAD_CLEAR_HP` HP or less
not counted), the queen walks to the nearest site within R of her that is a free gold site or an own mine below its
maximum, under an own tower's cover and outside the enemy towers' ranges; on arrival the mine is built before the touch
rule's other builds and the touch rule upgrades it to its maximum; the errand holds over the turns while those
conditions hold (at most 12 turns), and a threat, a knight within `DEAD_CLEAR`, an enemy tower over the site or a full
mine ends it, after which the rule in force (the hold, the idle rule) takes her back. The defence rule, the kiting, the
flight and the touch rule's real top-ups (below `DEAD_HP`) are unchanged. Test
`StrategyParamsTest.deadMineTurnsFullTowerTopUpsIntoMines`.

**The arms** over v15 (`current?…`): `DEAD_MINE=200`, `=300`, `=400` (the reach; 300 is 3-4 turns of walking),
`DEAD_MINE=300,DEAD_HP=790` (only the top-ups that add 10 HP or less), `DEAD_MINE=300,DEAD_CLEAR=250` (also in the
gate's state: a knight within 500 but none within 250) and `DEAD_MINE=300,DEAD_CLEAR=250,DEAD_CLEAR_HP=11` (in the
gate's state only when every knight within 500 is dying).

**The development sweep** (`sweep.sh`): seeds 1 + 397 k, k < 500, both seats, in process at 8 threads and 50 ms; each
arm against v15 (direct), `rival1`, `rival` and `field`, with v15's own series against the same opponents as the
controls and the v15 mirror for the maps changed; `tools/bench_pair.py` direct and common (`sweep.txt`). **The
mechanism** (`profile.sh`, the study probe in its local mode on 200 maps of the same seeds; `measures.py` →
`measures.txt`): our top-ups of a full tower, mine upgrades, mines built, income at turns 100 and 150, the HP lost to
knights by 50 turns, the contact episodes begun on a walk and their HP, the deaths, towers at 100 and 200.

**The bar for the arm taken further** (the open-ground and gate-touch experiments' bar, with R1 in the panel):
1. S against v15 with its lower 95 % bound above 0.50 on the 500 maps;
2. Δ against `rival1`, `rival` and `field` of at least −1 pp each, paired by map;
3. no failure of the candidate (G0);
4. the mechanism as predicted: the top-ups of a full tower fall, the mine upgrades or the mines built rise, the income
   at turns 100 and 150 rises, and the HP lost to knights on turns 50-199 and the deaths do not rise beyond v15's
   against `rival1` (the tripwire: the errands must not become walks into waves);
5. the artifact's size stays within the 100,000-character limit (2,136 were left at v15).

If several arms pass, the one with the largest S against v15 whose Δ against `rival1` is not the smallest; a tie goes to
the simpler arm (`DEAD_CLEAR` 500). The arm then goes to the P2 screen on screen-pv3 block 9 (`docs/data/seed-ledger.json`)
with G5 against `rival1`, and, if the user decides, the final evaluation on evaluation-pv3 block 5. If no arm passes 1
and 2, the flag stays in the code off, and the record says what the errands cost.

**What the same series can show instead:** the errands cost the position at the tower (the hold's spot, the idle
tower's top-ups that do add HP), the walks are caught by waves (the walking-caught episodes rise against `rival1`), or
the gold sites within reach are too few for the income to move; then S against v15 stays at 0.50 and the income does not
rise.

## Tools

- Code: `Params.DEAD_MINE`, `DEAD_HP`, `DEAD_CLEAR`, `DEAD_CLEAR_HP`; `MainBot.play` (the errand's arrival before the
  touch rule, its continuation before the flight, its start after the rule in force), `MainBot.deadMineSite`,
  `MainBot.deadSite` / `deadSince` / `DEAD_WALK`. The frozen snapshots `versions/v01-v15.properties` list the four
  parameters at their off values. Tests: `StrategyParamsTest.deadMineTurnsFullTowerTopUpsIntoMines`;
  `MainBotTest.withDefaultsCurrentPlaysAsV15`; `BotFactoryTest.frozenSnapshotIsIndependentOfLiveDefaults`.
- `sweep.sh ARM …`: the controls and the arms (`replays/bench/exp-2026-11-14-dead-turns/`, gitignored), `bench_pair.py`
  on each pair into `sweep.txt`.
- `profile.sh ARM …`: the probe (`docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java`, local mode) of v15 and
  of each arm against v15, `rival1`, `rival` and `field` on 200 maps; `measures.py` → `measures.txt`.
- Revision: commit edb3fd9 with the R1 and PV6 changes and this experiment's code uncommitted (every report carries the
  status). Java 17.0.12, Gradle 8.11.1, Windows 11.

## Development sweep, first pass (`sweep.sh`; `replays/bench/exp-2026-11-14-dead-turns/dev-1/sweep.txt`)

Seeds 1 + 397 k, k < 500, both seats, 8 threads at 50 ms; the controls are v15's series against v15 (the mirror; S
0.500, 222 draws), `rival1` (0.587), `rival` (0.873) and `field` (0.985). The arm `DEAD_MINE=300,DEAD_CLEAR=250,
DEAD_CLEAR_HP=11` played the same 4,000 games as `DEAD_MINE=300,DEAD_CLEAR=250`: with `DEAD_CLEAR` at `THREAT_RANGE` the
HP filter has nothing to filter (a mistake in the arm; the filter's arm is `DEAD_CLEAR_HP=11` with `DEAD_CLEAR` at 500,
in the second pass below).

| arm over v15 | S against v15 (95 %) | maps changed | Δ against `rival1` (95 %) | Δ against `rival` | Δ against `field` | candidate failures |
| --- | --- | --- | --- | --- | --- | --- |
| `DEAD_MINE=200` | 0.5000 | 3 of 500 | 0.0000 | 0.0000 | 0.0000 | none |
| `DEAD_MINE=300` | 0.5010 (0.4966..0.5054) | 30 of 500 | +0.0030 (−0.0024..+0.0084) | −0.0020 (−0.0059..+0.0019) | 0.0000 | 4 and 1 slow turns at 8 threads |
| `DEAD_MINE=400` | 0.4905 (0.4805..0.5005) | 101 of 500 | +0.0040 (−0.0052..+0.0132) | −0.0005 | −0.0010 | 2 slow turns |
| `DEAD_MINE=300,DEAD_HP=790` | 0.5005 (0.4958..0.5052) | 24 of 500 | +0.0015 (−0.0048..+0.0078) | −0.0020 | 0.0000 | 2 slow turns |
| `DEAD_MINE=300,DEAD_CLEAR=250` | **0.4885 (0.4658..0.5112)** | 398 of 500 | **−0.0390 (−0.0672..−0.0108)** | +0.0145 (−0.0072..+0.0362) | +0.0015 | none |

- **With `DEAD_CLEAR` at 500 the rule hardly fires:** 3, 30 and 101 maps of 500 change at a reach of 200, 300 and 400,
  the direct S stays at 0.50 and the deltas at zero; at 400 the direct S dips (0.4905, the interval touching 0.50): the
  errands of six or seven turns each way cost more than the mine gives in the mirror.
- **In the gate's state (`DEAD_CLEAR=250`) it fires in four games of five and loses:** −3.9 pp against `rival1`
  (the interval off zero), −1.2 pp in the mirror (0.4885 ± 0.023), +1.5 pp against R0 (not resolved): the errands under a
  knight within 500 are the walks into waves the gate was built to stop (the v12 study: a contact episode begun on a
  walk cost 2.04 HP against 0.97 at a tower).
- **Why the idle dead turns give so little** (the probe of v15's games in `docs/data/exp-2026-11-13-rival-forward/`, the
  mirror, R0 and R1 rows; the share of her top-ups of a full tower with a covered free site within reach):

  | v15 against | full top-ups a game: with no knight within 500 / in the gate's state | a covered free site within 200 / 300 / 400 of her, idle | the same, the gate's state | median turn, towers: idle | the gate's state |
  | --- | --- | --- | --- | --- | --- |
  | v15 | 30.5 / 12.0 | 5 / 18 / 44 % | 15 / 43 / 74 % | 197, 5.8 | 92, 4.0 |
  | `rival` (R0) | 16.0 / 16.0 | 7 / 26 / 63 % | 17 / 50 / 86 % | 220, 4.6 | 102, 3.3 |
  | `rival1` (R1) | 8.7 / 12.7 | 9 / 30 / 64 % | 16 / 48 / 84 % | 222, 4.2 | 104, 3.1 |

  The idle dead turns come at turn 200 and later, when the line of five or six towers has taken the sites around the
  idle tower: a free covered site within 300 of her in a fifth to a third of them, and a mine built at turn 200 earns
  for fifty turns. The dead turns worth something are the gate's, at turn 90-105 with three or four towers and a site
  within 300 in half of them, and those are the ones where the walk costs.
- **The mechanism of the first pass** (`profile.sh`, `measures.py` → `measures.txt`; 200 maps, both seats, the arm
  minus v15 on the same maps): `DEAD_MINE=300` changes almost nothing (dead top-ups −0.1 to −1.6 a game, income
  unchanged); `DEAD_MINE=400` cuts the dead top-ups by 2.7-6.2 a game, adds 0.3-0.9 upgrades and 0.2-0.5 mines, and
  moves the income by at most +0.2; `DEAD_MINE=300,DEAD_CLEAR=250` cuts them by 5.3-11.7 and raises the income at turn
  100 by +0.4 to +0.6, but against `rival1` the contact episodes begun on a walk rise by 1.6 a game (+2.1 HP), the HP
  lost on turns 50-199 by 1.7, the deaths from 13.5 % to 16.5 %, and the share of games won falls by 3.7 points.

## Development sweep, second pass: the errands only when the knights within 500 are dying

The hold's state has 6-12 turns a game in which every enemy knight within 500 has 11 HP or less (the v13 study, section
2: after such a turn the queen loses 0.02-0.05 HP in the next 8 turns, against 0.72 with a knight of 16 HP or more); the
gate's HP filter `CLEAR_HP` let the ladder's long walks go then and was level. The errand is short and stays under the
towers' cover, so the filter is applied to it: `DEAD_CLEAR_HP=11` with `DEAD_CLEAR` at 500.

| arm over v15 | S against v15 (95 %) | maps changed | Δ against `rival1` (95 %) | Δ against `rival` (95 %) | Δ against `field` | candidate failures |
| --- | --- | --- | --- | --- | --- | --- |
| `DEAD_MINE=300,DEAD_CLEAR_HP=11` | **0.5285 (0.5121..0.5449)** | 227 of 500 | +0.0070 (−0.0066..+0.0206) | +0.0120 (−0.0013..+0.0253) | +0.0010 | 2 and 1 slow turns at 8 threads |
| `DEAD_MINE=400,DEAD_CLEAR_HP=11` | **0.5330 (0.5095..0.5565)** | 380 of 500 | +0.0110 (−0.0090..+0.0310) | **+0.0300 (+0.0121..+0.0479)** | 0.0000 | 2 and 11 slow turns |
| `DEAD_MINE=300,DEAD_CLEAR=350` | 0.5120 (0.4931..0.5309) | 293 of 500 | +0.0210 (−0.0029..+0.0449) | +0.0180 (+0.0010..+0.0350) | +0.0055 | 7 slow turns |
| `DEAD_MINE=200,DEAD_CLEAR=250` | 0.5065 (0.4902..0.5228) | 213 of 500 | −0.0205 (−0.0417..+0.0007) | +0.0045 | −0.0010 | 5, 1 and 1 slow turns |

- **The dying-knight filter is the mechanism that works:** both arms pass bars 1 and 2 (the direct lower bound above
  0.50, no delta below −1 pp), where the plain reach of 300 fired in 30 maps and the gate's state at any knight HP
  lost. The errands now come in the gate's state at the turns where the knights near her are being melted by the towers,
  at turn 90-105 with three or four towers and a free covered site within 300 in half of those turns.
- The slow turns are the laptop's efficiency cores at 8 threads (0 in the other series of the same arms; the quiet
  repeat at 2 threads for bar 3 is below).
- `DEAD_CLEAR=350` and the short errand in the gate's state at any knight HP (`DEAD_MINE=200,DEAD_CLEAR=250`) do not
  pass bar 1.

**The third pass**, around the filter (the same set and controls):

| arm over v15 | S against v15 (95 %) | maps changed | Δ against `rival1` (95 %) | Δ against `rival` (95 %) | Δ against `field` | candidate failures |
| --- | --- | --- | --- | --- | --- | --- |
| `DEAD_MINE=400,DEAD_CLEAR_HP=15` | 0.5165 (0.4913..0.5417) | 427 of 500 | +0.0095 (−0.0136..+0.0326) | +0.0190 (−0.0023..+0.0403) | +0.0045 | 3 slow turns |
| `DEAD_MINE=400,DEAD_CLEAR_HP=8` | 0.5250 (0.5028..0.5472) | 352 of 500 | +0.0075 (−0.0109..+0.0259) | +0.0205 (+0.0014..+0.0396) | −0.0020 | 9 slow turns |
| `DEAD_MINE=500,DEAD_CLEAR_HP=11` | 0.5335 (0.5090..0.5580) | 417 of 500 | +0.0070 (−0.0184..+0.0324) | +0.0295 (+0.0103..+0.0487) | −0.0005 | none |
| `DEAD_MINE=300,DEAD_CLEAR_HP=15` | 0.5110 (0.4904..0.5316) | 314 of 500 | +0.0085 (−0.0085..+0.0255) | +0.0110 (−0.0060..+0.0280) | +0.0030 | none |

- The filter at 11 HP is the best of 8, 11 and 15 (15 lets knights with a few turns of life left count as clear and
  the direct S falls back to 0.51-0.52); the reach of 400 and 500 score alike (0.5330 and 0.5335), 300 a little less
  (0.5285) with a tighter interval.
- **The arm taken further: `DEAD_MINE=400,DEAD_CLEAR_HP=11`** — by the bar's rule the largest S whose Δ against `rival1`
  is not the smallest (500's +0.70 pp ties 300's for the smallest; 400 has +1.10 pp), with +3.0 pp against R0 off zero.

**The mechanism of the dying-knight arms** (`measures.txt`; 200 maps, the arm minus v15 on the same maps):

| `DEAD_MINE=400,DEAD_CLEAR_HP=11` against | dead top-ups a game | mine upgrades | mines built | income t50 / t100 / t150 / t200 | HP to knights, turns 50-199 | deaths | episodes begun on a walk: a game (HP) | games won |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v15 (the mirror) | 43.2 → 39.1 (−4.0) | 7.4 → 8.2 | 5.0 → 5.6 | +0.3 / +0.8 / +0.1 / +0.1 | 2.2 → 2.7 | 1.5 → 1.0 % | 2.3 → 2.6 (1.4 → 1.4) | 50.0 → 53.1 % |
| `rival1` | 22.8 → 17.9 (−4.9) | 5.8 → 6.4 | 4.3 → 4.8 | +0.1 / +0.4 / +0.0 / +0.2 | 7.4 → 7.5 | 13.5 → 11.8 % | 2.6 → 2.7 (4.3 → 3.8) | 63.7 → 63.1 % |
| `rival` | 32.8 → 23.4 (−9.4) | 5.9 → 7.5 | 4.3 → 5.3 | +0.3 / +0.7 / +0.1 / +0.4 | 2.9 → 3.0 | 2.2 → 2.5 % | 2.6 → 3.0 (1.6 → 1.6) | 88.2 → 90.4 % |
| `field` | 42.5 → 31.1 (−11.4) | 4.0 → 5.8 | 3.3 → 4.4 | +0.3 / +0.8 / +0.3 / −0.0 | 0.7 → 1.0 | 0.0 → 0.0 % | 3.4 → 4.0 (0.4 → 0.4) | 98.8 → 98.0 % |

- **Bar 4 holds:** the dead top-ups fall by 4 to 11 a game, the upgrades rise by 0.6-1.8 and the mines built by 0.5-1.1,
  the income at turn 100 by +0.4 to +0.8 (at turn 150 by +0.0 to +0.3: the mines taken at turn 90-105 are the gold sites
  the ladder had left, and they run out); against `rival1` the HP lost to knights on turns 50-199 is 7.5 against 7.4, the
  deaths 11.8 % against 13.5 %, the contact episodes begun on a walk 2.7 against 2.6 a game with less HP (3.8 against
  4.3): the errands in the dying-knight state are not walks into waves. `DEAD_MINE=300,DEAD_CLEAR_HP=11` moves the same
  measures by about half as much.
- **Bar 3 (G0):** the development series of the arm with slow turns at 8 threads (direct: 2, `rival1`: 11) repeated at 2
  threads: the same 1,000 games each, no slow turn (`quiet.txt`).
- **Bar 5:** `./gradlew submit` with the flags off builds 99,942 characters of the 100,000 (97,864 at v15): 58 are left,
  and the next change to `current` has to retire flags from the artifact first.

## P2 strategy screen (`screen.sh`; `screen-9/screen.txt`, `g1.json`-`g5.json`)

PV3 screen block 9 (seeds 1009000000 + 397 i, i < 2000; reserved in `docs/data/seed-ledger.json` before the run),
`current?DEAD_MINE=400,DEAD_CLEAR_HP=11` against v15, the local champion and the selected version.

| gate | series | result |
| --- | --- | --- |
| G1 direct | 2000 maps against v15; the v15 mirror for the maps changed | **S 0.5413 (95 % CI 0.5295..0.5530)**, 1,554 of 2,000 maps changed; by seat 992/304/704 and 870/302/828; **pass** |
| G2 boss | 500 maps, 3 threads at 200 ms, paired with v15's series | 1.0000 against 1.0000, Δ 0.0000; **pass** |
| G3 old | skipped (no `old`) | recorded |
| G4 field | 2000 maps, paired with v15's series | 0.9905 against 0.9896, Δ +0.0009 (−0.0027..+0.0044); **pass** on the delta; 2 slow turns of the candidate at 8 threads (seeds 1009083370 and 1009087340): the quiet repeat at 2 threads below |
| G5 rival1 | 2000 maps, paired with v15's series | 0.6109 against 0.6058, Δ +0.0051 (−0.0050..+0.0153); **pass** |
| G0 | every candidate series | no error, timeout or extra line in 13,000 games; the field series repeated at 2 threads (`field-cand-quiet.json`, `screen-9/quiet.txt`): the same 4,000 games, no slow turn; **pass** |

**The candidate passes the P2 strategy screen and is the local champion by P2.** The ledger entry for block 9 holds the
verdict; the arm's own 500-map series and the probe profiles are the development evidence above.

## Verdict

- `DEAD_MINE=400,DEAD_CLEAR_HP=11` over v15: when the rule in force would pump the tower she touches at 700 HP or more
  and every enemy knight within 500 has 11 HP or less (and none is within 250), the queen takes a gold site or upgrades
  an own mine under her towers' cover within 400 and comes back. On the development set S 0.5330 against v15, +1.1 pp
  against `rival1`, +3.0 pp against R0 (off zero), 0.0 against `field`; on the screen block S 0.5413 (0.5295..0.5530),
  boss 0.0000, field +0.09 pp, rival1 +0.51 pp, G0 clean. The mechanism is the one predicted: 4-11 dead top-ups a game
  become 0.5-1.1 mines and 0.6-1.8 upgrades, +0.4 to +0.8 income at turn 100, with no more HP lost to knights and no
  more deaths against `rival1`.
- **What did not work, recorded:** the errand at any knight HP in the gate's state (the walks into waves: −3.9 pp
  against `rival1`), the errand with no knight within 500 (too few sites within reach at turn 200, 6 % of the maps
  changed), the dying-knight filter at 15 HP (the direct S back at 0.51-0.52).
- **The size of the gain:** S 0.54 in the mirror is about +0.5 of rating at Gold's scale; the arena has shown neither
  gain nor loss for v14's and v15's steps of the same local size. The economy it buys is about one mine a game; the
  structural gap (income 3 against 5, 3.8 mines against 6.6) stays.
- **The next decisions are the user's:** the default and the freeze (v16); then the final evaluation against v15 on
  evaluation-pv3 block 5, `submit` (99,942 characters with the flags off; the retired flags must leave the artifact
  before the next change) and both `procCheck` series; the upload is the user's.

## v16: the freeze (2026-11-14, the user's "Да, v16")

The freeze follows v15's (commit 03a16bc) step for step.
- **The default and the copy:** `Params.DEAD_MINE = 400`, `DEAD_CLEAR_HP = 11` (`DEAD_HP` 700 and `DEAD_CLEAR` 500 as
  before). `cr.bot.v16.GreedyBot`, `RoutePlanner` and `ApproachPlanner` are copies of `current` (the package, the class
  name, the frozen header, `name()`; `queenSteps()` left out), written by a script that asserts every replacement; their
  diff against `current` is the diff v15's copies had. `versions/v16.properties` is v15's snapshot with `DEAD_MINE=400`
  and `DEAD_CLEAR_HP=11`. `BotFactory` (create, describe), `LocalGames` (the choice, the default opponent, the snapshot
  list), `visualizer/local.js` (the fallback opponent), `docs/visualizer.md` and `.ai/project.md` (the three version
  ranges) know v16; `python -I .ai/sync.py sync .` regenerated `AGENTS.md` and the lock.
- **Tests:** `MainBotTest.withDefaultsCurrentPlaysAsV16` (new: the fixture seeds and screen block 9's first maps),
  `withV15ParamsCurrentPlaysAsV15` (renamed, `DEAD_MINE=0,DEAD_CLEAR_HP=0`), the two fields appended to the eleven older
  parameter strings; the chain v15 → v16, the snapshot list and the live defaults in `BotFactoryTest`;
  `LocalGamesTest` (19 bots, v16 the default opponent). With the new default one test failed, this experiment's own
  `deadMineTurnsFullTowerTopUpsIntoMines` (its "v15" assertion read `BUILD 3 MINE`): its base string now pins
  `DEAD_MINE=0`, as the earlier freezes pinned the older flags. The targeted tests pass (68).
- **Identity** (`eval.sh identity`, 01:44): `current` at its defaults against v16 repeats v16's mirror game for game (0 of
  500 maps changed; the 5 slow turns of `current` at 8 threads are timing only), and v16 against v15 repeats the 1000
  games of the screened arm (`dev-1/DEAD_MINE-400_DEAD_CLEAR_HP-11-v15.json`; `same_games.py`: 0 differ).

## Final evaluation (`eval.sh eval`, 01:45-01:52; `eval-g1.json` .. `eval-g5.json`)

PV3 evaluation block 5 (seeds 2005000000 + 397 i, i < 2000, reserved in the ledger before the run), v16 against the
selected version v15, 8 threads at 50 ms in process, the boss as a process at 3 threads and 200 ms.

| gate | result |
| --- | --- |
| G1 direct, 2000 maps | **S 0.5376 (95 % CI 0.5260..0.5493)**, W/D/L 1816/669/1515, 1,518 of 2,000 maps changed against v15's mirror; **pass** |
| G2 boss, 500 maps | 1.0000 against 1.0000, Δ 0.0000; **pass** |
| G3 old | skipped (no `old`) |
| G4 field, 2000 maps | 0.9895 against 0.9831, Δ +0.0064 (+0.0031..+0.0097); **pass** |
| G5 rival1, 2000 maps | 0.6082 against 0.5900, Δ +0.0182 (+0.0078..+0.0287); **pass** |
| G0 | no error, timeout, slow turn or extra line of v16 in any of its series (13,000 games) |

S is below the 0.60 upload recommendation, as v12-v15's were (0.5716, 0.5958, 0.5533, 0.5510); the upload is the
user's decision. The direct S on the screen block was 0.5413 and on the development set 0.5330: three blocks agree.

## Artifact (`artifact.sh`, 01:52-01:57)

- `./gradlew submit` → **99,945 characters** of the 100,000 (55 left: the retired flags must leave the artifact before
  the next change), 13 files, empty PARAMS (the defaults are v16's), build `0e8c725c` (turn 0: `TRAIN 0 14 8 12 7 2 5
  12`), config `e3473d7f`, sha256 `5fe1d7c220e79afb140e0cba090f3f5e204f4a6bf81f406c403b14c1b363efeb`; a second build
  rebuilt the same bytes. The kept copy: `artifacts/5fe1d7c2/Player.java` in the main checkout.
- `procCheck -Popp=boss -Pgames=100 -PseedBase=6000`: 200/200 identical to `current`, 200 wins, no timeout, kill, extra,
  late or stderr line, max first turn 199.3 ms, later 8.7 ms.
- `procCheck -Popp=v01 -Pgames=100 -PseedBase=5000`, the first run (01:52:38-01:54:42): 199/200 identical, one game not
  compared: seed 5076 seat 0, the artifact killed on turn 0 by a timeout, 72.6 s by the referee's clock with no SLOW
  report of its own (its turn-0 clock starts at the first input token). The System log has the laptop entering sleep at
  01:53:18 (Kernel-Power 42; resumed 01:53:20) and Modern Standby at 01:54:19 (506, 507), inside that run: the machine,
  not the artifact (the keep-awake hold of this session prevents idle sleep only). The quiet repeat of the whole series
  (02:01, `procCheck-v01-repeat.txt`): 200/200 identical to `current`, 200 wins, no timeout, kill, extra, late or stderr
  line, max first turn 283.2 ms, later 8.2 ms. Both results are kept.
- `playsAs -Pfile=build/submit/Player.java -Pas=v16`: 6 of 6 games the same, told from each of the 16 other versions.
- The artifact is ready for the user's paste; the upload is the user's decision (`tools/arena.py follow v16 --selected
  v15` needs v16 in the main checkout, so the upload waits for the merge).
