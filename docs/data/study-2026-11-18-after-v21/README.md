# Study 2026-11-18: the next candidate after v21 — the giants take the towers; archers whose gold is kept ready answer them

## Question

The user asked for the next candidate ("Выбери следующего кандидата для улучшения бота") after v21's selection (P1, four
whole Gold placements, mean 25.52) and the commit of its records (a885694). No P2 block was used. v21's own 367 Gold
scripts (G6's set for the next candidate) were read by no candidate arm. The bot's code in the commit is unchanged: the
pilot's flags live in `pilot.patch`.

## Method

- **The play's Gold games.** v21 is v20 with the rule of the early barracks, which acted in 8 of v21's 371 games and
  would have changed 29 of v20's 295 (`docs/data/exp-2026-11-18-rush-towers/arena.txt`, section 4). v21's 371 games and
  the 266 of v20 the rule would not change are 637 games of one play against the Gold field of two days. From the probes
  of the experiments' `arena.sh` and the games manifests (the loader of the rush-towers experiment's `arena.py`):
  `losses.py` → `losses.txt` (the results by class and by opponent, the deaths one by one, the standoffs, the lost
  races' margins, the enemy towers' fire), `giants.py` → `giants.txt` (who trains giants, when, what a giant takes, the
  result by the towers lost), `standoff.py` → `standoff.txt` (the standoffs by phase, a knight release by the enemy
  towers standing).
- **The top of Legend.** The Legend corpus of 2026-10-28 (`replays/cg/legend-top`, 88 games of twelve agents; manifest
  `docs/data/replays-legend-top-2026-10-28.json`) through the study probe, both seats: `legend.py` → `legend.txt` (the
  barracks and the releases by kind, the answer to giants), `budget.py` → `budget.txt` (the queen's turns by what the
  command does, the state at turns 25-150 and the build order, beside v21 in Gold and v21's opponents there).
- **A giant boomer for the local panel**, set by parameters of the field ladder (no new code): `gboom` =
  `rival1?TOWERS=2,INCOME=15,GIANT_TURN=50`, the flood opponent of 2026-11-17 with R1's two giants, from turn 50.
  `probe.sh` (the study probe in local mode, 100 development maps 1 + 397 k, both seats) and `oppprofile.py` →
  `gboom-profile.txt`: v21 against R1, five giant settings, the flood opponent and two tower-heavy settings, each
  beside the Gold rows of `giants.txt`.
- **The pilot flags** (`pilot.patch`, applied to a885694 for the runs and removed after them; `git apply` restores it;
  with it `current` repeats v21's 200 probe games against `gboom` turn for turn, and no archer arm changes a map of
  v21's mirror; the tests are not adjusted: `BotFactoryTest` pins the parameter list), all off by default:
  - `ARCHERS=1`: while no own archer barracks stands and an enemy giant barracks stands or an enemy giant is out, an
    archer barracks on the free site nearest the queen under an own tower's cover (none: the free site nearest the
    midpoint of the queen and home), before the hold and the ladder's next site (a knight barracks the ladder wants
    comes first; not in `LATE_HOLD`'s hold). Archers are trained before knights while enemy giants are out or an enemy
    giant barracks trains and fewer than two own archers a giant are alive or in training; while they are wanted and
    their gold is short, nothing else trains. The rule of `docs/data/exp-2026-11-17-press-towers/archers.patch`, ported
    to v21's code.
  - `ARCHER_HOLD`: the knights leave the archers' 100 gold unspent from the sighting of an enemy giant barracks or
    giant, whether an own archer barracks stands or not, until the first archers are in training (1), or whenever no
    own archer is alive or in training (2).
  - `ARCHER_PER_GIANT=2` (two releases a giant), `ARCHER_OUT=1` (archers only for giants that are out, not for one in
    training), `ARCHER_PRIO=1` (with no threat the walk to the archer barracks' site comes before the touch rule: she
    leaves the tower she tops up), `ARCHER_SAVE=G` (while an own archer barracks and an enemy giant barracks stand the
    knights leave G gold unspent).
- **The pilot sweep** (`sweep.sh`, `tables.py` → `sweep.txt`): arms of `current` against v21 (direct, with v21's
  mirror), `gboom`, `rival1` and the flood opponent, each beside v21's own series; development seeds 1 + 397 k, k <
  500, both seats, 8 threads, 50 ms: eight archer arms, eight arms of existing parameters and ten economy arms on set
  1; the two main archer arms again on seeds 2, 3 and 4 + 397 k. A pilot, not a gate: the slow turns of the 8-thread
  runs beside other work are not judged. `field` and `boss` were not run: neither trains giants, so the archer arms
  play v21's games against them.
- **The mechanism in local games** (`probe.sh`, `oppprofile.py` → `mech-gboom.txt`): v21 and five archer arms against
  `gboom`, 200 probe games each.
- **The proxy** (`proxy.sh`, the scan of the study after v20 → `proxy-dev.txt`, `proxy_split.py` →
  `proxy-split.txt`): `cgCounter` with v21 and the two main arms on the 2,538 Gold scripts of v11-v20 (the development
  scripts), paired with v21 by script. v20's scripts are the control's own play (v21 commands as v20 there), so the
  split reads the third-party scripts (v11-v19's, 2,245) apart from them.
- Revision a885694 (clean but for the pilot patch during the runs); Java 17.0.12, Windows 11. A 500-map series took
  15-17 s, a 100-map probe 17-32 s, the proxy with three bots 110 s. To repeat an arm: `git apply
  docs/data/study-2026-11-18-after-v21/pilot.patch`, `./gradlew classes`, then `OUT=<dir> bash
  docs/data/study-2026-11-18-after-v21/sweep.sh ARM` and `proxy.sh ARM` with no other game running.

| raw file (main checkout, gitignored) | sha256 |
| --- | --- |
| `replays/study/after-v21-2026-11-18/proxy-dev.csv` (7,614 rows: v21, `ARCHERS=1`, `ARCHERS=1;ARCHER_HOLD=1`) | `68ab49db66c6eac4299e8a98682f08a5dfa5acdc678f4e6706ce640254e91050` |
| `replays/study/after-v21-2026-11-18/probe-legend/` (the probe of the 88 Legend games) | events `ebeca746…`, turns `8bbf9262…`, waves `b245810b…` |
| `replays/bench/study-2026-11-18-after-v21/dev-1/` … `dev-4/` (124 reports), `probe/` (16 local probes) | bench reports and probes, reproducible from the commit, the patch and the seeds |

## Findings

1. **Where the play loses** (`losses.txt` 1-4). 637 games, 418 won (65.6 %); 219 losses: 81 deaths and 138 lost races
   (53 within 5 HP, 36 within 2, eleven equal scores as player 1).

   | class of game (exclusive) | games | won | deaths | lost races |
   | --- | --- | --- | --- | --- |
   | the opponent trains giants | 190 | 105 (55.3 %) | 53 | 32 |
   | no giants, the opponent booms (four mines before turn 120) | 132 | 84 (63.6 %) | 22 | 26 |
   | neither | 315 | 229 (72.7 %) | 6 | 80 (40 within 5 HP) |

   - The giant games hold 85 of the 219 losses and 53 of the 81 deaths. By the own towers lost to giants: none, 14
     games, 13 won; one or two, 46 games, 82.6 %; three or four, 65 games, 52.3 %; five or six, 35 games, 45.7 %; seven
     or more, 30 games, 13.3 % (20 deaths).
   - The deaths come late (turn 100-149 in 18, 150-199 in 31, 200-249 in 30; median 186) and where the towers are
     gone: 68 of the 81 with two own towers or fewer standing, though four or more had stood in 57 of the games. In the
     53 deaths with giants the giants took 5.96 towers a game and the opponent's income at turn 100 is 8.6 against our
     3.0.
   - By opponent: Nagatsuka_Akiya 31 losses in 59 games (26 deaths; giants in 51 of the games), the boss 26 in 51
     (23 lost races), 40R15T3 25 in 54 (23 lost races), NitMpez 22 in 55 (all races, 16 within 5 HP), ChuOkupai 19 in
     55, YALOKGAR 16 in 42, sayelr 13 in 38 (10 deaths, no giants: 21.8 knight releases a game). The 211 games against
     everyone met fewer than eight times: 80.6 % won.
2. **The giants** (`giants.txt`). 395 giants in the 190 games (2.08 a giant game); a giant is on the board 40.2 turns
   and takes 1.90 own towers (3.96 a giant game). Giants are trained against us in 13-15 % of the games against
   opponents rated below 22, in 38 % against 22-24 and in 46 % against 24-26 (the boss trains none): the class has
   grown with our rating (26.7 % of v19's games, 32.5 % of v21's).
   - The turns (quartiles): the giant barracks is built on 54 / 69 / 94, the first giant's training starts 9 / 14 / 20
     turns later (68 / 84 / 113), our first tower falls 26 / 32 / 38 turns after that; the second giant's training
     starts on 128 / 149 / 170.
   - At the start of the first giant's training we hold 3.82 towers and 42 gold (below 100 in every one of the 190
     games) on an income of 3.6; the opponent's income is 6.8 with 2.98 towers.
   - Nothing in the bot answers a giant. While one is out the queen tops up towers on 40 % of the turns and moves on
     38 %; a knight is within 500 of her on 54 % of them. After a tower falls to a giant the next own tower is built
     2 / 10 / 26 turns later, and never in 160 of the 752 cases.
3. **The top of Legend does not answer giants with archers; it has twice our economy** (`legend.txt`, `budget.txt`).
   - 176 sides: every side trains knights (12.0 releases a side from 2.22 barracks, 960 gold), no side trains archers,
     18 sides train giants (2.06 a side). The sides that face giants lose 1.68 towers a giant, as we do, and win 11 of
     18. (A text search of the replays for `BARRACKS-ARCHER` finds it in 80 of the 88 files: the players walk with
     `BUILD <site> BARRACKS-ARCHER` and change the kind before the touch. Three archer barracks were built, none
     trained.)
   - The economy:

     | at turn 50 / 100 | towers | mines | income | a tower's HP | the queen's HP |
     | --- | --- | --- | --- | --- | --- |
     | Legend top | 2.95 / 3.89 | 3.14 / 3.27 | 6.93 / 6.81 | 477 / 487 | 42.1 / 30.6 |
     | v21's opponents in Gold | 2.73 / 3.41 | 2.38 / 2.72 | 4.60 / 4.80 | 447 / 533 | 52.9 / 49.8 |
     | v21 in Gold | 2.68 / 3.96 | 2.13 / 1.94 | 4.18 / 3.42 | 604 / 596 | 59.2 / 57.9 |

     The third mine is built on turn 13 / 31 / 41 by the top of Legend, 36 / 47 / 86 by our opponents and 70 / 91 / 124
     by us (the ladder's income target of 3 is met by two mines; the third is `DEAD_MINE`'s errand); our third tower on
     43 / 47 / 56 against 30 / 37 / 49 and 29 / 36 / 66. On turns 25-49 our queen tops up towers on 9.2 turns and
     builds 0.2 mines; the top of Legend 7.2 and 1.1. Our first two mines run dry around turn 100-125 and the income
     falls from 4.2 to 3.2.
   - **Every existing knob toward that economy loses in local games** (`sweep.txt`, set 1): `INCOME_TARGET` 4 / 5 / 6
     scores 0.4885 / 0.4660 / 0.4235 against v21 and −1.4 / −8.4 / −11.1 pp against the flood opponent (+2.8 / +2.5 /
     +1.3 pp against `gboom`); `INCOME_TARGET=5,MINE_WAIT=50` 0.4725; `MINES_FIRST=3` 0.3350; thinner towers with the
     errand from a lower HP (`DEAD_HP` 600 / 500 / 400) 0.4570 / 0.3915 / 0.3445 and −9.3 / −14.6 / −18.4 pp against
     `rival1`; `TOWER_HP` 600 or 500 with `DEAD_HP` at the same 0.4435 / 0.4000. The bot's defence rests on full
     towers; the economy needs a design of its own, not a parameter.
4. **A giant boomer for the local panel** (`gboom-profile.txt`). R1 builds its giant barracks on turn 92 / 104 / 128
   on an income of 5.1, and v21 wins 84 % of its games against it. `gboom` (`rival1?TOWERS=2,INCOME=15,GIANT_TURN=50`),
   the first setting tried, matches the Gold giant users:

   | | Gold, the play's giant games (Nagatsuka_Akiya's) | `gboom` (200 probe games) | R1 |
   | --- | --- | --- | --- |
   | giants a giant game | 2.08 (1.86) | 1.98 | 1.92 |
   | the giant barracks; the first giant's training | 54 / 69 / 94; 68 / 84 / 113 (50 / 54 / 69; 65 / 71 / 89) | 54 / 62 / 73; 70 / 77 / 92 | 92 / 104 / 128; 109 / 128 / 154 |
   | a giant on the board, turns | 40.2 | 45.6 | 36.3 |
   | own towers lost to giants a giant game (a giant) | 3.96 (1.90) | 4.35 (2.20) | 2.76 (1.44) |
   | its income at turn 100; towers; knight releases | 6.2; 2.95; 12.2 (6.9; 2.27; 13.7) | 6.4; 2.61; 13.1 | 5.1; 3.59; 11.3 |
   | our queen's deaths in the giant games | 27.9 % (41 %) | 29.3 % | 4.8 % |
   | won by the towers lost: 1-2 / 3-4 / 5-6 / 7 or more | 83 / 52 / 46 / 13 % | 90 / 72 / 31 / 12 % | 93 / 89 / 83 / 4 % |
   | our wins in the giant games; kills | 55.3 %; 16 % (49 %; 14 %) | 63.3 %; 33 % | 82.4 %; 20 % |

   It is weaker than the players it stands for where it defends (we kill its queen twice as often), and its second
   giant comes 25 turns after the first (Gold: 65). v21 scores 0.691-0.714 against it on the four development sets
   (0.804-0.824 against `rival1`).
5. **Archers answer the giants in local games, and the gold kept from the sighting doubles the answer**
   (`sweep.txt`, `mech-gboom.txt`). The differences from v21 in pp, 500 maps a set; no arm changes a map of the mirror
   or a game against the flood opponent.

   | arm (`current?…`) | `gboom`, set 1 | sets 2, 3, 4 | pooled, 2,000 maps | `rival1`, pooled |
   | --- | --- | --- | --- | --- |
   | `ARCHERS=1` | +5.15 | +0.60, +1.45, +4.60 | +2.95 (+1.42..+4.48) | +2.29 (+1.16..+3.41) |
   | **`ARCHERS=1,ARCHER_HOLD=1`** | +7.05 | +2.90, +2.45, +6.45 | **+4.71 (+3.12..+6.30)** | **+2.19 (+1.04..+3.33)** |
   | `ARCHERS=1,ARCHER_HOLD=1,ARCHER_PER_GIANT=2` | +6.85 | - | - | +1.45 (set 1) |
   | `ARCHERS=1,ARCHER_PER_GIANT=2` | +4.40 | - | - | +0.50 |
   | `ARCHERS=1,ARCHER_HOLD=1,ARCHER_PRIO=1` | +4.10 | - | - | +0.90 |
   | `ARCHERS=1,ARCHER_PRIO=1` | +2.40 | - | - | +0.20 |
   | `ARCHERS=1,ARCHER_OUT=1` | +2.35 | - | - | +0.20 |
   | `ARCHERS=1,ARCHER_HOLD=2` | +1.50 | - | - | −1.40 |

   - **The timing decides.** With `ARCHERS=1` the archer barracks stands 7 / 14 / 23 turns after the giant barracks,
     but the first archers' training starts 12 / 20 / 30 turns after the first giant's: the gold is not there (finding
     2). With the gold kept from the sighting it starts 1 / 6 / 13 turns after. Archers only for giants that are out
     start 23 / 29 / 38 turns after and gain half as much.
   - **What it buys** (200 probe games against `gboom`; v21 → `ARCHERS=1` → with the hold): own towers lost a giant
     game 4.35 → 2.38 → 1.96, a giant on the board 45.6 → 34.1 → 30.6 turns, the giant games with no tower lost 15 →
     41 → 54, our queen's deaths 27.5 % → 18.0 % → 17.0 %.
   - **What it costs**: 1.25-1.53 archer releases a game and 1.5-2.0 knight releases (8.7 → 7.2 → 6.7), kills of the
     enemy queen 33.0 % → 25.0 % → 27.5 %, and a richer opponent: its income at turn 100 rises from 6.4 to 7.5 and 8.9,
     because fewer of our knights reach its side (creeps tear down the mines they touch) and the games last longer.
   - A reserve that is always kept (`ARCHER_HOLD=2`, `ARCHER_SAVE=100`) gives the gain back: one knight wave fewer for
     the whole game. Leaving the tower she tops up for the barracks' site (`ARCHER_PRIO=1`) loses half of it.
   - **On the proxy** (`proxy-split.txt`; the third-party scripts of v11-v19, 2,245): with the hold 429 scripts change
     (19 %); on them the queen's HP at the script's end rises by 2.79 ± 1.49, the HP to knights from turn 100 on falls
     by 3.06 ± 1.40, and the deaths are 6 against 14 (5 only the arm's, 13 only v21's); against the giant users of
     v21's day (208 scripts) +5.47 ± 2.59 HP and 4 deaths against 12. Without the hold +0.84 ± 1.69 HP and 11 deaths
     against 14. The HP of turns 0-49 does not move (0.00): G6 will read zero. The damage dealt from turn 50 on falls
     by 4.6 ± 1.5 on those scripts (biased: the recorded enemy queen does not dodge). On v20's own scripts the same arm
     reads +12.9 HP and 1 death against 19: the home-script bias, not evidence.
6. **The standoffs** (`losses.txt` 5, `standoff.txt`). 67 races where each queen loses 5 HP or less to knights (38 of
   them against NitMpez, 13 against the boss): 38 won, 29 lost, 22 of those by two points or fewer (nine equal scores
   as player 1); 58 of the 67 are games with neither giants nor a boom. In the lost ones our knights take 0.65 HP in
   250 turns from 10.2 releases; a release against five or six towers takes 1.54 HP over all games and 0.30 here. In
   thirteen of the 22 the queen lost HP to knights on turns 0-49, and two own towers stood at the first contact in
   twenty of them. No rule on record acts here, and the local tower-heavy settings do not reproduce it (v21 deals
   12-24 HP a game to them and wins 94-95 %): no instrument.
7. **Enemy towers' fire** (`losses.txt` 7). 20 games, 219 HP: the queen tops up or waits at an own tower inside an
   enemy tower's range (53 HP over 41 turns in one game). Eight races were lost by less than the towers took (1.3 %
   of the games; v20's four and v21's four).
8. **The other arms on record** (`sweep.txt`, set 1): the gate at three enemy mines (`PRESS_MINES=3`) 0.5040 against
   v21, +1.5 pp against `gboom`, +0.65 pp against the flood opponent, −0.6 pp against `rival1`, every interval with
   zero inside; the wider kiting rollout (`KITE_SIM_TOP=16`) 0.5130, +1.65 / +0.65 / +2.65 pp, as before, with its
   worst turn not cut; `MAX_TOWERS=8` 0.4585; `BARRACKS_AFTER_TOWERS=3` 0.5195 (0.491..0.548) and −1.3 / −1.4 pp
   against `rival1` and the flood; both barracks training together (`TRAIN_NEAR=0`) 0.4100 and −7.5 pp against `gboom`.

## The choice

**The next candidate: archers against the enemy's giants, their gold kept from the sighting**
(the pilot's `ARCHERS=1,ARCHER_HOLD=1`).

- **The rule.** Once an enemy giant barracks stands or an enemy giant is out: an archer barracks on the covered free
  site nearest the queen, before the hold and the ladder's next site; the knights leave 100 gold unspent until the
  first archers are in training; one release of archers a giant (out, or in training), before the knights. Nothing
  changes while the opponent has no giant barracks and no giant.
- **Why this one.** The giant games are the largest class of the play's losses (85 of 219, 53 of the 81 deaths) and
  the one that grows with our rating; the result there turns on the towers the giants take (83 % won with one or two
  lost, 41.5 % with three or more), and the bot has no answer at all. The rule is above v21 against both local giant
  opponents on all four development sets, on a calibrated opponent that did not exist when the archers were left out
  (2026-11-06, 2026-11-17), and it is the first form with a reading on real opponents' scripts (+2.8 ± 1.5 HP at the
  script's end, 6 deaths against 14). It changes no game against an opponent without giants, so by P2 it is a targeted
  fix, and its effect on the arena can be read directly: the towers lost to giants, the deaths in the giant games.
- **As the experiment's arms.** The hold (none, the first giant, every giant; released if no giant is trained within
  some turns of the sighting); the releases a giant (1, 2); the training's trigger (a giant in training, a giant out);
  the barracks' site (the covered site nearest the queen, nearest the tower the giant will reach first). Development
  sets other than 1-4 (the pilot's); `gboom` and `rival1` beside the gates; the price read in the same games (knight
  releases, kills, the opponent's income).
- **Under P2** it is a targeted fix (0 of 2,000 mirror maps changed): G0, S ≥ 0.500, `boss` −1 pp or above (it trains
  no giants), a regression test and G6 on v21's 367 scripts, where it will read zero on turns 0-49.
- **Expected** (inferred). Local: +4.7 pp against `gboom` (+3.1..+6.3), +2.2 pp against `rival1` (+1.0..+3.3); set 1
  was the set the arm was picked on, sets 2-4 alone give +3.9 and +2.4. In Gold the giant games are 30 % of the games
  and are won 55 %: two to six points more there are 0.6-1.8 % of all games, about +0.1..+0.3 rating points at v21's
  mix; more if the deaths fall as on the third-party scripts, less where the knights it costs were the win. Three
  placements cannot show that (M 2.46); the games can: own towers lost a giant game (3.96 now), deaths in the giant
  games (27.9 %), kills there (16 %).

## Not the next step, and why

- **The economy** (finding 3): the largest gap to the top of Legend and to our own opponents, and no form that does
  not lose locally by 1-18 pp. A design question (the third mine under cover before the third tower, mines replaced
  before they run dry, what the full towers are traded for), not a candidate yet.
- **Leaving an enemy tower's range** (finding 7): eight races in 637 games, about +0.2 rating points at most, no
  price; it needs the idle tower's choice and ROUTE's landing point changed, and it is a targeted fix too. The second
  candidate, or a rider on this one (the user's call).
- **The standoffs and the equal scores** (finding 6): 29 losses, 22 by two points or fewer, with no lever on record
  and no local opponent that reproduces them.
- **The wider kiting rollout** (`KITE_SIM_TOP=16`): above v21 on every instrument by a little, with a worst turn three
  times v21's; first the rollout bounded without a clock in the decision.
- **The gate at three enemy mines**, **more towers**, **the second barracks sooner**, **both barracks together**:
  level or below (finding 8).
- **The archers twice a giant, the reserve always kept, the barracks before the top-ups**: no better or worse than
  the chosen form on set 1; arms of the experiment at most.

## Limits and open questions

- A pilot: 500 development maps an arm and set, 26 arms on set 1, the chosen arm picked on set 1 and repeated on
  three more; no fresh block. `gboom` was set in this study from the Gold giant users' fingerprint, on the first try;
  it defends worse than they do, so the knights the archers cost are worth more against it than in Gold, and its
  second giant comes sooner than theirs.
- The gain is small beside the class: the towers lost halve, the wins rise by 3-6 points. The archers are paid for
  with knights, and the knights also hold the opponent's economy down; the top of Legend beats giants with an economy
  we do not have.
- The hold covers the first giant; for the later ones the archers start when their gold is there. An opponent that
  builds a giant barracks and trains no giant would keep 100 of our gold idle (not seen in the 190 games: the first
  giant's training starts 9 / 14 / 20 turns after the barracks).
- The proxy reads the script's end beyond its validated horizon, on scripts that have mostly left the record, and it
  cannot read v20's or v21's own scripts for this (the control's own play). The recorded opponents do not react to
  archers.
- Enemy knights draw the archers (an archer walks to the nearest enemy creep): 3.4 enemy knights are out while a
  giant is; `gboom` has them too, but Gold's floods are heavier.
- Nothing here acts on the 80 races lost with neither giants nor a boom, half of them within 5 HP.

## Files

`losses.py`, `losses.txt`; `giants.py`, `giants.txt`; `standoff.py`, `standoff.txt`; `legend.py`, `legend.txt`;
`budget.py`, `budget.txt`; `probe.sh`, `oppprofile.py`, `gboom-profile.txt`, `mech-gboom.txt`; `sweep.sh`,
`tables.py`, `sweep.txt`; `proxy.sh`, `proxy-dev.txt` (the scan of the study after v20), `proxy_split.py`,
`proxy-split.txt`; `pilot.patch`.
