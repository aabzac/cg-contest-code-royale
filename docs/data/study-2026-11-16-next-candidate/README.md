# Study 2026-11-16: the next candidate after v18 — where v18 loses in Gold, a pilot of its parameters, a proxy scan, a pilot of the training rule

## Question

The user asked for the next candidate ("Потом следующий канд[идат]") after v18's selection (P1, three Gold placements, mean
23.67) and the commit of its records (35985df). No P2 block was used. v18's own 284 Gold scripts (G6's) were read by no
candidate arm. The bot's code in the commit is unchanged: the pilot's flag lives in `pilot.patch`.

## Method

- **v18's 286 Gold games** (the probe of `docs/data/exp-2026-11-15-wave-lead/arena.sh` and the manifests):
  `losses.py` → `losses.txt` (outcomes, HP by phase, races, the lead, economy, production, releases, giants);
  `late.py` → `late.txt` (HP by the towers covering her, outings, the ladder's turns, late mines);
  `mid.py` → `mid.txt` (towers by class, the queen's turns by kind, releases by distance, the openings, dead top-ups);
  `episodes.py` → `episodes.txt` (contact episodes from turn 50 by cover and by what was within reach).
- **The pilot sweep** (`dev-sweep.sh`, `sweep_table.py` → `sweep.txt`, `runs.txt`): 53 arms of `current` on v18's base
  against v18 (direct, with v18's mirror) and against `rival1` beside v18's own series; development seeds 1 + 397 k,
  k < 500, both seats, 8 threads, 50 ms. Four runs: 28 one-at-a-time changes of v18's parameters, then the pilot flag
  and combinations. A pilot, not a gate: Python ran beside it, so the slow turns in the reports are not judged.
  `field` was left out: v17 scores 0.989 against it.
- **The proxy scan** (`bots.txt`, `scan.py` → `proxy-scan.txt`; `bots-combo.txt` → `proxy-combo.txt`): `cgCounter` on the
  1,659 Gold scripts of v11-v17 (the development scripts), 22 arms and 3 combined arms, paired by script with v18. Beside
  the usual reading (turns 0-49 on all scripts) each later phase is read twice: on all scripts (context: the opponent's
  recorded commands go on after its script diverges) and on the scripts still on the record through the phase's end for
  the arm and the control alike (a selected subset: a check of direction).
- **The pilot flag** (`pilot.patch`, applied to 35985df for the runs and removed after them; `git apply` restores it):
  `TRAIN_STAGGER` in `cr.bot.current.Params` and `MainBot.train`, off by default (`MainBotTest` passes with it, so the
  defaults play as v18). With two or more own knight barracks: 1, a ready release starts the barracks farthest from the
  enemy queen at once and each nearer one later by the difference of the straight walks at the knights' speed, so that
  the knights arrive together; 2, only the barracks nearest the enemy queen trains, as soon as it is idle and has its
  80 gold.
- **The mechanism in local games** (`local.sh`, `local.py` → `local-rival1.txt`, `local-v18.txt`, `probe-sha256.txt`):
  the study probe in local mode, 200 development maps, both seats, v18 and five arms against `rival1` and against v18.
- Revision 35985df (clean but for the pilot patch during the runs); Java 17.0.12, Windows 11. To repeat an arm:
  `git apply docs/data/study-2026-11-16-next-candidate/pilot.patch`, `./gradlew compileJava`, then
  `OUT=<dir> bash docs/data/study-2026-11-16-next-candidate/dev-sweep.sh ARM` with no other game running.

| raw file (main checkout, gitignored) | sha256 |
| --- | --- |
| `replays/study/next-candidate-2026-11-16/proxy-dev.csv` (38,157 rows) | `229c537566d679629d0667d59af619d6e16a26d1fe761ed9d52cf11db82411fb` |
| `replays/study/next-candidate-2026-11-16/proxy-combo.csv` | `8af1f27006e81084c09b0ec993ebea6f0691963156cd1f0d85f651453d32acf2` |
| `replays/bench/study-2026-11-16-next-candidate/dev-v18/` | bench reports, reproducible from the commit, the patch and the seeds |
| `replays/bench/study-2026-11-16-next-candidate/probe/` | `probe-sha256.txt` |

## Findings

1. **Where v18 loses** (`losses.txt`). 113 losses of 286: 87 races (30.4 % of the games) and 26 deaths (9.1 %); 46 kills
   and 127 won races. 78 of the lost races have no enemy giants; 17 of the 26 deaths have them.
   - HP to knights, ours / the enemy queen's, by 50 turns: 4.53 / 11.69, 2.10 / 3.68, 3.89 / 3.21, 4.00 / 2.43,
     3.22 / 2.06 (the game 17.76 / 23.08). The lead is built by turn 50 (+6.65, +7.83 at turn 100) and shrinks after
     (+5.55 at turn 200).
   - Won races are won in the opening (ours 3.22, theirs 11.35 on turns 0-49). Lost races have no opening lead (6.62 /
     5.34) and bleed late (5.17 / 1.44 and 6.26 / 1.40 on turns 150-199 and 200-249): 23.90 lost, 11.59 dealt.
   - 49 of the 87 lost races are behind at turn 50 already, 57 at turn 100, 72 at turn 200. Their margin: median 8 HP;
     28 turn on 5 HP or less either way, 49 on 10 or less. 34 won races were won by 3 HP or less.
2. **The field out-produces v18 after turn 50 and trains from nearer** (`losses.txt` 5-8, `mid.txt` 4-5).
   - Gold mined 711 against 1,110; income at turn 100 3.3 against 5.4; mines built 4.45 against 7.71.
   - Knight releases 9.4 against 13.7 a game: 3.18 / 2.90 on turns 0-49, then 1.92 / 2.69, 1.66 / 2.99, 1.45 / 2.83,
     1.16 / 2.26.
   - A release's damage falls with the distance to the enemy queen at the release. Ours from one barracks against 3 or
     more enemy towers: 6.67 from below 700, 4.66 from 700-900, 3.00 from 900-1,100, 1.57 from 1,100-1,300, 1.01 from
     farther; against fewer than 3 towers 27.4, 17.6, 13.5, 7.9, 3.6. 1,249 of our 1,779 one-barracks releases come from
     1,100 or more (the home barracks: 529 from home, the first training on turn 9); 71 % of the field's come from below
     1,100 (their first barracks 726 from home, on turn 12).
   - Our two-barracks releases (the home and the forward barracks together, 160 gold) do 3.35 against 3 or more towers
     with the nearer barracks below 700, little more than two home releases would (1.0-1.6 each). The home half of the
     wave walks 12 turns or more and arrives with half its life.
3. **After turn 50 the HP goes where few towers cover her** (`episodes.txt`, `late.txt`). 13.22 HP a game from turn 50
   on, 12.77 of them in 7.51 contact episodes a game.
   - By the cover on the episode's first turn: 0.24 episodes a game under one tower or none at about 10 HP each (2.60 HP
     a game), 1.54 under two at 3.52 (5.42), 2.59 under three at 1.16 (3.00), 3.13 under four or more at 0.56 (1.75).
   - By the towers standing: T = 2 2.89 HP a game, T = 3 3.48, T = 4 4.22, T = 5 1.15, T = 6 0.44. The towers' median
     turns are 13, 22, 46, 68, 114 and 139; the second barracks comes 21 turns after the fourth tower, and the gap
     between the fourth and the fifth tower is 45 turns (median 35), 5.6 of them the barracks' walk and build.
   - 636 of the 1,871 episodes with three or more towers standing begin under less cover than a 5-turn walk reached
     5 turns earlier (2.22 a game, 2.54 HP each against 0.84). The earlier variants of "stand where the towers
     overlap" (the hold's reach and radius, the overlap before the touch rule) are level locally and on the proxy.
   - Enemy giants: 67 games, 3.82 own towers lost to them a game, 23.85 HP in the episodes from turn 50 against 9.38 in
     the other games; the 42 games that lose three or more towers to giants hold 22 of the 113 losses. The class still
     wins 61.2 % (19 kills). No local opponent trains giants as Gold does.
4. **v18's parameters are near a local optimum** (`sweep.txt`, the first 28 arms and `THREAT_RADIUS` 700 / 900). The
   one-parameter changes that gain on the mirror with `rival1` not below are small: `THREAT_RADIUS` 600 / 700 / 900
   (0.5145 / 0.5190 / 0.5185, `rival1` +2.2 / +3.35 / +3.25 pp, each interval off zero, 122-125 of 500 maps changed),
   `BARRACKS_AFTER_TOWERS=6` (0.5200, +2.05 pp) and `INCOME_TARGET=4` (0.5110, +1.05 pp), both with zero inside their
   intervals, and `SITE_NEAR=100` (0.5480, +2.4 pp). `BARRACKS=3` wins the mirror (0.5355) and loses to `rival1`
   (−3.1 pp). The other economy, hold, kiting and late arms are level or below.
5. **The proxy scan on v18's base** (`proxy-scan.txt`; the arm less v18, HP to knights, ± 1.96 SE).
   - `BARRACKS_AFTER_TOWERS=6` and `BARRACKS=1` read the same: −0.25 ± 0.12 on turns 50-99 (on the record −0.23 ± 0.12),
     −0.89 ± 0.30 on 100-149 (−0.64 ± 0.37), −0.58 ± 0.28 on 150-199; the queen's HP at turn 200 +1.85 ± 0.44, growing with
     the era of the scripts (+1.3 on v11-v14's, +2.0 on v15-v16's, +2.95 ± 1.21 on v17's). The trip for the forward
     barracks costs about 2 HP a game after turn 50.
   - `MINES_FIRST=1` (with v18's `MINE_WAIT=30`: one mine, the barracks, two towers, and the second mine after turn 30):
     −2.53 ± 0.29 on turns 0-49, the size of v18's own step, with the opponent's script off the record before turn 50
     in 64 % of the scripts (G6 would not be read); on the 551 scripts still on the record −2.20 ± 0.41. Without
     `MINE_WAIT` (the barracks between the two mines) −0.06 ± 0.33: the saving is the towers 4-5 turns earlier, not the
     earlier wave. Its first training comes on turn 4.8 instead of 9.3.
   - `KITE_SIM_TOP=24` −0.35 ± 0.12 on turns 0-49 (the mirror level, 0.4975); `THREAT_RADIUS` 600 / 700 nothing before
     turn 100 and −0.25 / −0.24 ± 0.18 on 100-149 on the record; `LATE_HOLD=150` −0.39 ± 0.16 on 150-199;
     `INCOME_TARGET=4` +0.32 ± 0.15 on 50-99; `BARRACKS=3` +0.13 ± 0.09 on 50-99 on the record. The other arms hold zero
     on the record.
   - The pilot's training arms change nothing of the defence before turn 100 (0.00 ± 0.00 on turns 0-49 and 50-99); the
     HP they deal cannot be read here (the recorded queen does not dodge).
6. **The training rule** (`sweep.txt`, `local-rival1.txt`, `local-v18.txt`).

   | arm (`current?…` against v18, 500 development maps) | S against v18 | Δ `rival1`, pp |
   | --- | --- | --- |
   | `TRAIN_STAGGER=2`, the nearest barracks alone | **0.5955 (0.5723..0.6187)** | **+6.45 (+4.22..+8.68)** |
   | `TRAIN_STAGGER=1`, the knights arrive together | 0.5930 (0.5734..0.6126) | +2.10 (+0.55..+3.65) |
   | `TRAIN_SYNC=0`, every barracks on its own gold | 0.4745 (0.4523..0.4967) | +1.00 (−1.30..+3.30) |
   | `TRAIN_STAGGER=2,THREAT_RADIUS=700` | **0.6090 (0.5854..0.6326)** | **+7.65 (+5.05..+10.25)** |
   | `TRAIN_STAGGER=1,THREAT_RADIUS=700` | 0.6085 (0.5873..0.6297) | +5.50 (+3.29..+7.71) |
   | `TRAIN_STAGGER=2,BARRACKS_AFTER_TOWERS=3` / `5` / `6` | 0.5855 / 0.5655 / 0.5420 | +0.85 / +3.85 / +4.00 |
   | `TRAIN_STAGGER=2,BARRACKS_FORWARD=35` / `65` | 0.5365 / 0.5490 | +3.85 / +3.60 |
   | `MINES_FIRST=1` | 0.5870 (0.5545..0.6195) | +0.75 (−3.42..+4.92) |
   | `TRAIN_STAGGER=2,MINES_FIRST=1` | 0.6680 (0.6373..0.6987) | +7.20 (+3.19..+11.21) |
   | `TRAIN_STAGGER=2,MINES_FIRST=1,THREAT_RADIUS=700` | 0.6715 (0.6409..0.7021) | +7.95 (+3.99..+11.91) |

   - Against `rival1` (400 probe games; v18 0.730, 27.3 HP dealt and 16.6 taken, deaths 9.2 %, kills 18.2 %; in Gold 23.1
     and 17.8, 9.1 % and 16.1 %) the nearest barracks alone wins +4.8 ± 3.0 pp: +2.43 ± 1.23 HP dealt (all of it from turn
     100), −1.70 ± 0.94 HP taken, deaths −3.0 ± 1.9 pp, +0.5 barracks-trainings a game (no wait for 160 gold), the
     defence before turn 100 untouched. The arrival-synchronized release deals more (+3.41 ± 1.00) and saves nothing
     (−0.16 ± 0.57 HP, deaths +0.3 pp): +1.9 pp.
   - In the mirror (400 probe games) both win about 0.60-0.62 with +1.2 and +1.6 HP dealt of 5.4.
   - `MINES_FIRST=1` saves 2.11 ± 0.62 HP on turns 0-49 against `rival1` (the proxy's figure) and pays in economy and
     offence: gold mined −122 ± 25 (−16 %), one release fewer before turn 50, −5.87 ± 2.05 HP dealt over the game, kills
     9.8 % against 18.2 %, the score −2.5 ± 6.0 pp. In the mirror, where a game exchanges 5 HP, it costs little
     (0.537 in the probe, 0.587 in the bench). `INCOME_TARGET=4` or a shorter `MINE_WAIT` beside it do not bring the
     economy back (`sweep.txt`, the last run).

## The choice

**The next candidate: the nearest barracks trains alone.** Once two own knight barracks stand, only the one nearest the
enemy queen trains, as soon as it is idle and has its 80 gold; the home barracks trains again only while it is the one
left. Today both wait for 160 gold and release together, and the home half of every late wave is nearly spent on arrival.

- **Why this one.** It is the only arm that wins on both local instruments with intervals far from zero (0.5955 and
  +6.45 pp; 0.609 and +7.65 pp with `THREAT_RADIUS=700`), it costs no queen turn and no gold, and it acts on what the
  Gold games show: releases from 1,100 and more do a third of what near ones do, and our late offence is 7.7 HP a game
  against the 11.1 we lose. Against `rival1`, whose games carry Gold's HP flows, it is +2.4 HP dealt and −1.7 taken.
- **Beside it, as the experiment's arms.** `THREAT_RADIUS=700` (small, off zero on both instruments, never above zero
  on the proxy); the arrival-synchronized release as the alternative form; `BARRACKS_AFTER_TOWERS=5` (the proxy's 2 HP
  against the offence it gives up locally).
- **Not in it: `MINES_FIRST=1`.** Its 2.2-2.5 HP before turn 50 are real on the Gold scripts and on `rival1`, and so is
  its price where the opponent is Gold-like: a sixth of the gold, half the kills. It is the candidate after this one,
  with a rule that keeps the second mine (the mine after the second tower whatever the first mine's rate).
- **Expected** (inferred). The screen: S 0.57-0.61 against v18, at the 0.60 recommendation for the first time since
  v13; `rival1` +5..+8 pp. G6 reads 0 (0.00 ± 0.00 on the development scripts: the second barracks stands at turn 92
  on the arena, the median), and so will the forward check: the proxy says nothing of this candidate. The arena: +0.5..+1.5 points, from
  +2..+3 HP of margin a game at the game-wide price of an HP; its own measures are the enemy queen's HP to our knights
  from turn 100 (7.7 now), the lost races (30.4 %) and the damage of a release once two barracks stand.

## Not the next step, and why

- `MINES_FIRST=1`: above; an economy price no parameter repairs.
- `BARRACKS_AFTER_TOWERS=6` alone: −2 HP on the proxy after turn 50, 0.52 and +2 pp locally with both intervals holding
  zero; with the training rule it gives up the offence (0.542 against 0.5955). An arm, not a candidate.
- An answer to giants: the largest single class of losses (22 of 113), no instrument but the proxy on the giant scripts
  (the archers and the tower guard failed against R0 on 2026-11-06). The candidate after the opening.
- `KITE_SIM_TOP=24`: −0.35 HP on the proxy, level in the mirror, three times the rollout's work.
- `SITE_NEAR=100`: 0.548 in the mirror and nothing on the proxy, as v15's step was on the arena.
- The late economy, the holds and the overlap variants, `LATE_HOLD`, `MAX_TOWERS`: level or below on every instrument.

## Limits and open questions

- A pilot: 500 development maps an arm, 53 arms compared, no fresh block. The winners' lower bounds (0.572 and
  +4.2 pp) leave room for the selection.
- The mirror overstates HP races; `rival1`'s economy may be more fragile to frequent waves than Gold's (the −1.7 HP
  taken may come from its mines our knights walk over).
- The proxy cannot price offence; no instrument reads this candidate against the real field before the upload.
- The enemy queen destroyed 20 of our barracks in 286 games; with one barracks left the rule is v18's.
- Which of the two forms the experiment keeps (nearest alone, arrival together) is decided on 2,000 development maps.
