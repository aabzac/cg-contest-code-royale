# Study 2026-11-17: the next candidate after v19 — where v19's queen dies in Gold, a flood opponent for the local panel, a pilot of the defence under pressure

## Question

The user asked for the next candidate ("Да, выбирай") after v19's selection (P1, three Gold placements, mean 25.09) and
the commit of its records (85745ff). No P2 block was used. v19's own 266 Gold scripts (G6's set for the next candidate)
were read by no candidate arm; the forward check's csv (v18 on them, 2026-11-16) was read again for the home-script
check. The bot's code in the commit is unchanged: the pilot's flags live in `pilot.patch`.

## Method

- **v19's 270 Gold games** beside v18's 288 (the probe of `docs/data/exp-2026-11-16-train-near/arena.sh` and the games
  manifests): `losses.py` → `losses.txt` (the measures of the study of 2026-11-16); `stall.py` → `stall.txt` (the result
  by the towers standing, HP by towers and cover, the deaths, the turns under pressure, dropped walks, the opponent's
  mines, the second tower's distance); `giants.py` → `giants.txt` (the giants and the losses by class).
- **The pilot sweep** (`dev-sweep.sh`, `flood-sweep.sh`, `sweep_table.py` → `sweep.txt`, `runs.txt`): 86 arms of
  `current` on v19's base against v19 (direct, with v19's mirror), `rival1`, the flood opponent and, for some, R0
  (`rival`), each beside v19's own series; development seeds 1 + 397 k, k < 500, both seats, 8 threads, 50 ms. The main
  arms again on seeds 2 + 397 k (`set2_table.py` → `set2.txt`). A pilot, not a gate: Python ran beside it, so the slow
  turns in the reports are not judged. `field` and `boss` were left out (v17 scores 0.989 against `field`, v19 1.000
  against `boss` on screen block 12).
- **The flood opponent**: `rival1?GIANTS=0,TOWERS=2,INCOME=15`, the field ladder of R1 with no giants, two towers and
  an income target of 15 (parameters only, no new code); `flood_profile.py` → `flood-profile.txt` sets it beside the
  Gold players it stands for.
- **The proxy scan** (`bots.txt`, `scan.py` → `proxy-scan.txt`, `proxy-giants.txt`, `proxy-killers.txt`,
  `proxy-v18-scripts.txt`; `giant-gids.txt`): `cgCounter` on the 1,945 Gold scripts of v11-v18 (the development
  scripts), 38 arms paired by script with v19. Beside the phases of the scan of 2026-11-16 (all scripts, and the
  scripts still on the record), the script's end is read: our queen's HP there (hpEnd) and her deaths. A script ends
  where the recorded game ended. `giant-gids.txt`: the 493 games where a player built a giant barracks;
  the "killers": sayelr, Nagatsuka_Akiya, ChuOkupai, PACO_SponQy, Temba, yoyo_305, accorp (158 scripts).
- **The home-script check** (`home.py` → `proxy-home.txt`): the recorded version beside the other one played by the
  proxy, on v19's own scripts and on v18's own.
- **The pilot flags** (`pilot.patch`, applied to 85745ff for the runs and removed after them; `git apply` restores
  it; `MainBotTest` passes with it, so the defaults play as v19), all off by default:
  - `PRESS_TOWER=D` with `PRESS_MODE`, `PRESS_COVER`, `PRESS_BEST`, `PRESS_NOGOLD`, `PRESS_MINES`: after the first-wave
    window, with two or more own towers and fewer than `MAX_TOWERS`, a tower on the free site nearest the queen within D
    of her whose centre an own tower covers (outside the enemy towers' ranges). `PRESS_MODE` is a sum: 1, in
    `LADDER_CLEAR`'s state (a knight within 500, none within 250) instead of the hold; 2, under threat before the kiting;
    4, with no knight within 500, in the ladder's tower phase before the ladder's own target. `PRESS_MINES=K`: only
    while the opponent holds K mines or more. When she touches the site, the touch rule builds what the ladder wants
    there (a mine while the income is below its target and the site has gold, else the tower);
  - `LADDER_ETA`: the hold gives way when the ladder's target can be built before the knights' straight-line ETA to it;
  - `WAVE_TOWERS=N`: v18's early end of the top-ups while fewer than N towers stand (2 is v18's rule);
  - `MINES_MIN`, `MINE_TOWERS`: the second or third mine's wait;
  - `ARCHERS` with `ARCHER_RANGE`, `ARCHER_SITE`, `ARCHER_SAVE`, `ARCHER_WALK`, `ARCHER_EARLY`, `ARCHER_PER_GIANT`: an
    archer barracks (1: once an enemy giant is on the board or within `ARCHER_RANGE` of an own tower; 2: as soon as an
    enemy giant barracks stands) on the covered free site nearest the queen, and archers before knights while enemy
    giants are out (`ARCHER_EARLY=1`: or a giant barracks is training), one release a giant.
- **The mechanism in local games** (`local.sh`, `flood-probe.sh`, `local.py` → `local-rival1.txt`, `local-v19.txt`,
  `local-flood.txt`, `probe-sha256.txt`): the study probe in local mode, 200 development maps, both seats, v19 and the arms against
  `rival1`, v19 and the flood opponent.
- **The time of a wider kiting rollout**: `./gradlew legScan -Pbot=<spec> -Popp="rival1?GIANTS=0,TOWERS=2,INCOME=15"
  -Pmaps=60 -PseedBase=110000 -Pthreads=2`.
- Revision 85745ff (clean but for the pilot patch during the runs); Java 17.0.12, Windows 11. A 500-map series took
  12-17 s. To repeat an arm: `git apply docs/data/study-2026-11-17-next-candidate/pilot.patch`, `./gradlew compileJava`,
  then `OUT=<dir> bash docs/data/study-2026-11-17-next-candidate/dev-sweep.sh ARM` and `flood-sweep.sh ARM` with no
  other game running.

| raw file (main checkout, gitignored) | sha256 |
| --- | --- |
| `replays/study/next-candidate-2026-11-17/proxy-all.csv` (75,855 rows, 39 bots) | `83f0c5c4e894aaa2199faf6716419106d2bfa7658947f852a246dc0c6e7a2ff0` |
| `replays/bench/study-2026-11-17-next-candidate/dev-v19/`, `dev-set2/`, `flood/` (244 reports) | bench reports, reproducible from the commit, the patch and the seeds |
| `replays/bench/study-2026-11-17-next-candidate/probe/` (19 probes) | `probe-sha256.txt` |

## Findings

1. **Where v19 loses** (`giants.txt` 4, `stall.txt`). 101 losses of 270: 59 races and 42 deaths.

   | class of game | games | won | deaths | lost races |
   | --- | --- | --- | --- | --- |
   | giants take four own towers or more | 37 | 12 (32 %) | 16 | 9 |
   | three own towers or fewer at turn 100, no such giants | 66 | 29 (44 %) | 18 | 19 |
   | four own towers or more at turn 100, no such giants | 145 | 109 (75 %) | 5 | 31 |
   | over before turn 100 | 22 | 19 | 3 | 0 |

   - 18.52 HP a game go to knights; 10.37 of them while two own towers stand (4.43 on turns 25-49, the first waves; 5.00
     from turn 100 on). A threat turn costs 0.80 HP under one of two towers, 0.40 under both, 0.15 under three of three
     and 0.13 under three or more of four.
   - From turn 100 on 12.01 HP a game; 7.12 of them with two own towers or fewer standing: 4.83 after giants took
     towers (41 games, 31.8 HP each) and 2.29 where never more than three stood (30 games, 20.6 each).
   - The deaths: turn 152 / 191 / 219 (quartiles). In a death's last 40 turns 41.1 HP go to knights, 21.6 under one
     tower's cover and 12.9 under two. The opponent's income is 8.1 at turn 100 and 12.5 at 150 against our 2.5 and
     1.1; it releases knights 9.7 times on turns 100-199 against our 1.2. sayelr kills her in 12 of 22 games,
     Nagatsuka_Akiya in 10 of 22, ChuOkupai in 7 of 28, PACO_SponQy in 6 of 14.
   - **A marker the bot can read**: the opponent holds four mines or more before turn 120 in 109 games (40 %); v19
     wins 47.7 % of them and dies in 35 (32.1 %), 35 of the 42 deaths; of the other 161 games it wins 72.7 % and dies
     in 7.
2. **The low-tower games are held, not built** (`stall.txt` 1, 6, 7). By the own towers at turn 100: two, 29 games,
   27.6 % won, 12 deaths; three, 49 games, 51.0 %, 13 deaths; four, 117 games, 65.0 %; five, 77.1 %; six, 77.8 %. In the
   games with two a knight is within 500 on 71 % of turns 30-99 (47 % with four, 20 % with six), so `LADDER_CLEAR`
   holds her; 543 walks to a free site are dropped when a knight comes within 500 (2.0 a game; the target is then 258 /
   331 / 430 away: not one step short); she tops up a tower at 700 HP or more on 25.7 turns a game there, and a covered
   free site lies within 220 of her on 12.1 threat turns and 9.4 hold turns.
3. **Giants** (`giants.txt` 1-3). 72 giant games (26.7 %; 8 % against opponents rated below 22, 35 % from 24 up): won
   55.6 % against 65.2 % of the others. 146 giants, 2.03 a giant game; a giant is on the board 42.5 turns and takes
   2.03 own towers. By the towers lost to giants: none or one, 13 games, all won; two or three, 22 games, 68 %; four or
   five, 18 games, 44 %; six or more, 19 games, 21 %, 11 deaths. The enemy's giant barracks is first built on turn 52 /
   67 / 80, its first giant released on 67 / 79 / 107, our first tower falls on 99 / 110 / 140; at the first release we
   hold 3.7 towers, 1.19 knight barracks and 44 gold.
4. **The local panel has no opponent that floods; one setting of the field opponent gives one** (`flood-profile.txt`).
   `rival1` releases knights 11.5 times a game (19 at most) on an income of 5; sayelr 22.0 times on an income of 7.5 at
   turn 100 and 12-13 later. `rival1?GIANTS=0,TOWERS=2,INCOME=15` releases 21.5 times (3.2 / 4.4 / 4.8 / 5.1 / 4.0 by
   50 turns; sayelr 3.0 / 4.1 / 5.7 / 6.2 / 3.0) on an income of 5.8 / 7.8 / 9.5 / 9.9 with 2.1-2.8 towers; our income
   against it falls as against sayelr (4.1 / 2.8 / 1.9 / 1.7 and 4.2 / 2.5 / 1.9 / 2.0), a knight is within 500 on 64 %
   of turns 30-99 (60 %), and 62 % of the games have three own towers or fewer at turn 100 (52 % against sayelr, 32 %
   in all v19's Gold games). It is weaker than the players it stands for: v19 wins 76 % of its games and dies in 11 %
   (against sayelr 41 % and 55 %; against `rival1` 79 % and 5 %); its late income stops at 9-10 and it keeps 2.6-2.8
   towers.
5. **The proxy cannot count deaths on a version's own scripts** (`proxy-home.txt`). On v19's 266 scripts the recorded
   v19 dies in 42 and the proxy's v18 in 28; on v18's 286 scripts the recorded v18 dies in 26 and the proxy's v19 in
   16. Each version looks better on the other's recorded games (a recorded death ends the script). On the third-party
   scripts of v11-v17 `THREAT_RADIUS=500` on v19's base is level with v19 (33 deaths against 36, hpEnd −0.25 ± 0.28):
   the radius of 700 is not what raised v19's deaths.
6. **What does not help** (`sweep.txt`, `proxy-scan.txt`).
   - A tower under threat: `THREAT_TOWERS_NEAR=3` 0.29 against v19, −5.5 pp against `rival1`, +4.77 HP lost on turns
     0-49 on the proxy; `PRESS_MODE=3` 0.28. Kiting beats building.
   - Thinner towers sooner (`WAVE_TOWERS` 3 / 4 / 6): 0.45 / 0.44 / 0.44, nothing against the flood.
   - **The second mine later** (`MINES_FIRST=1`, the candidate left by the study of 2026-11-16): 0.5275 against v19,
     +0.3 pp against `rival1`, −2.63 ± 0.27 HP on turns 0-49 on the proxy (63.5 % of the scripts off the record before
     turn 50), and **−16.5 pp against the flood opponent** (−8.45 with `MINE_TOWERS=3`). Against `rival1` it saves
     2.39 ± 0.62 HP on turns 0-49 and costs 123 ± 25 gold (−16 %), a release before turn 50 and 2.95 ± 2.06 HP dealt.
     Closed.
   - The income, the barracks, the errand and the hold parameters (`INCOME_TARGET=4`, `BARRACKS_AFTER_TOWERS` 3 / 5,
     `DEAD_CLEAR` 0 / 300, `LADDER_CLEAR=400`, `MAX_TOWERS=8`): level or below against v19 and `rival1`, and none gains
     against the flood (`LADDER_CLEAR=400` +2.05 pp with zero inside its interval; `LADDER_CLEAR=700` −5.35 pp,
     `LATE_HOLD=150` and `TOWER_HP=600` level there); `LADDER_ETA=1` 0.489, −1.0 pp, +1.5 pp against the flood.
7. **What helps under pressure** (`sweep.txt`, `set2.txt`, `proxy-scan.txt`, `proxy-killers.txt`). S against v19 and
   the difference from v19 against each opponent in pp, development set 1 then set 2; the proxy on the 1,945
   development scripts (v19 dies in 52 of them, in 17 of the killers' 158).

   | arm (`current?…`) | S against v19 | `rival1` | flood | proxy: hpEnd | proxy: deaths (killers') |
   | --- | --- | --- | --- | --- | --- |
   | S: `SITE_NEAR=100` | 0.5405; 0.5240 | +2.30; +0.90 | +0.85; +2.10 | +0.68 ± 0.42 | 33 (8) |
   | T: `PRESS_TOWER=220,PRESS_MODE=5,PRESS_MINES=4` | 0.5015; 0.4990 | +0.60; −1.05 | +3.40; +4.15 | +0.20 ± 0.29 | 42 (13) |
   | **S+T** | **0.5435; 0.5165** | **+2.75; +0.85** | **+5.30; +5.35** | **+0.88 ± 0.47** | **25 (5)** |
   | S+T+A (A: `ARCHERS=2,ARCHER_EARLY=1`) | 0.5435; 0.5165 | +3.80; +1.80 | +5.30; +5.35 | +0.88 ± 0.52 | 27 (7) |
   | A alone | 0.5000; - | +2.80; +1.55 | 0.00; - | +0.53 ± 0.37 | 37 (8) |
   | T without the mines' gate (`PRESS_TOWER=220,PRESS_MODE=5`) | 0.4620 | +1.00 | +6.00 | - | - |
   | the hold's part alone, no gate (`PRESS_TOWER=220`) | 0.4490 | +0.00 | +4.70 | −0.15 ± 0.37 | 50 (14) |
   | the clear part alone, no gate (`PRESS_TOWER=300,PRESS_MODE=4`) | 0.4775 | +1.80 | +3.50 | +0.70 ± 0.38 | 38 (9) |
   | K: `KITE_SIM_TOP=16` | 0.4995 | +2.40 | +4.40 | +0.80 ± 0.46 | 39 (10) |
   | `KITE_SIM_TOP=24` | 0.4945 | +1.20 | +3.55 | +1.05 ± 0.45 | 34 (11) |
   | S+T+A+K | 0.5410 | +4.25 | +7.95 | +1.25 ± 0.54 | 26 (4) |

   - **Towers in the gaps** gain against the flood opponent in every form (+1.1..+6.0 pp, +3.3..+6.0 within 220) and
     cost the mirror when they act against every opponent (0.449 and 0.462 within 220, 0.40 and below from 300 in the
     hold); behind the gate of four enemy mines they change 34 of the mirror's 500 maps (0.5015) and keep +3.4 and
     +4.15 pp against the flood. Against it (`local-flood.txt`, 400 probe games) T cuts
     our queen's deaths from 11.3 % to 7.5 % (−3.7 ± 2.6 points) and her HP lost by 1.88 ± 1.24, all from turn 100 on;
     0.21 more own towers stand at turn 100 and 0.31 at 150, and the second barracks is built in 40.5 % of the games
     against 17.5 %.
   - **Tighter tower sites** (`SITE_NEAR=100`, the weight v15 set at 50) are above 0.5 in the mirror on both sets
     (0.5405 and 0.5240, the second with 0.5 inside its interval) and are not below against any opponent; on the proxy
     the HP of turns 0-49 is unchanged (−0.00 ± 0.14) and the deaths fall from 52 to
     33. The two add: S+T is 0.530 against v19, +1.8 pp against `rival1` and +5.3 pp against the flood over the two
     sets, with 25 deaths on the proxy against 52 and 5 against 17 on the killers' scripts (hpEnd +6.2 ± 2.9 there). On
     the scripts still on the record to the end the proxy shows +0.38 ± 0.68 HP and 9 deaths against 15 (292 scripts).
   - **Archers answer the giants** and nothing else: no map of the mirror changes; against `rival1` (giants in 85 % of
     its games) +2.8 and +1.55 pp on the two sets; with `ARCHERS=2` (`local-rival1.txt`) own towers lost to giants fall
     from 2.48 to 1.21 a game, a giant's time on the board by 12 turns, our deaths from 5.0 % to 2.5 %, at the price of
     a knight release (−1.02) and of kills (18.8 % → 13.3 %). On the 492 giant scripts the proxy counts 10 deaths
     against 25 (hpEnd +2.10 ± 1.46). On top of S+T they add 1.0 pp against `rival1` and nothing on the proxy (11
     against 9 deaths on the giant scripts). The barracks built only once a giant is out (`ARCHERS=1`) keeps 19 of the
     25 deaths, and the form of the experiment of 2026-11-06 gains nothing against `rival1` (−0.25 pp).
   - **A wider kiting rollout** (`KITE_SIM_TOP` 16 or 24 headings played out instead of 8) saves 0.37 ± 0.10 and
     0.48 ± 0.11 HP on turns 0-49 on the proxy and gains 4.4 and 3.55 pp against the flood with the mirror level. Its worst turn
     is 28.6 and 32.5 ms against v19's 10.0 ms (60 maps, 2 threads).

## The choice

**The next candidate: towers in the gaps against an opponent that booms, on tighter sites**
(`SITE_NEAR=100,PRESS_TOWER=220,PRESS_MODE=5,PRESS_MINES=4`).

- **The rule.** While the opponent holds four mines or more, after the first-wave window, with two to five own towers
  standing: whenever `LADDER_CLEAR` would hold her, or the ladder's tower phase would send her to its own site, she
  takes the free site within 220 of her that an own tower covers (the nearest), and builds there what the ladder wants
  (a tower, or a mine while the income is below its target and the site has gold). The kiting, the top-ups below 700 and
  the defence rule keep their places before it. Beside it, the tower sites' weight on the standing towers is 100
  instead of 50 against every opponent.
- **Why this one.** The largest class of v19's losses is games it does not build in: the 66 games with three towers or
  fewer at turn 100 (heavy giant losses aside) hold 37 of the 101 losses, the 109 games where the opponent reaches four
  mines before turn 120 hold 35 of the 42 deaths, and a threat turn under three towers costs a third of one under two.
  The pair is above v19 on all four instruments on both development sets (0.530, +1.8 pp, +5.3 pp over the two sets,
  25 deaths against 52), it is the form of S that gains most against the flood, it costs no gold and no computation,
  and its gate leaves the games against opponents that do not boom to `SITE_NEAR` alone.
- **Beside it, as the experiment's arms.** S and T alone (what each carries); T's radius (220 / 300), parts
  (`PRESS_MODE` 1 / 4 / 5) and gate (3 / 4 / 5 mines); S+T+A, the archers on top.
- **The flood opponent as an instrument.** The candidate's main local evidence comes from an opponent that is not in
  P2's panel. Naming it as a spec and adding it to the panel (a gate, or the benefit's evidence) is the user's decision
  (a PV8); until then the experiment reports it beside the gates.
- **Expected** (inferred). The screen: S 0.52-0.54 against v19 (G1 passes narrowly, far from the 0.60 recommendation),
  `rival1` +1..+3 pp, the flood opponent +4..+6 pp; G6 reads 0 (−0.00 ± 0.14 on the development scripts). The arena:
  +0.3..+0.8 points, from the deaths of the booming opponents' games; its own measures are the deaths where the opponent
  reaches four mines before turn 120 (32.1 % now), the own towers at turn 100 and 150 there (3.6 at 100), and the share
  of games with three towers or fewer at turn 100 (29 %).

## Not the next step, and why

- **The archers** (A): a real answer to the second class of losses (25 of 101), targeted (the mirror does not move, so
  G1 cannot pass alone), with +2.2 pp against `rival1` over two sets and 10 deaths against 25 on the giant scripts; on
  top of S+T it adds little. The fourth arm of the experiment, or the candidate after it.
- **The wider kiting** (K): the strongest single arm on the proxy's validated phase (−0.37 HP on turns 0-49) and
  against the flood, but three times v19's worst turn. First the rollout made cheaper or bounded without a clock in
  the decision (`cgAttribute` replays commands); the candidate after that.
- `MINES_FIRST=1`: closed by the flood opponent (−16.5 pp) and by its ledger against `rival1`.
- A tower under threat, thinner towers sooner, the ETA-based hold, the economy and barracks parameters: above.
- `THREAT_RADIUS` back to 500: level on third-party scripts; the difference on v19's own scripts is the home-script
  bias.

## Limits and open questions

- A pilot: 500 development maps an arm and set, 86 arms compared, no fresh block. The pair's lower bounds on one set
  (0.4906 on set 2, −1.54 pp against `rival1`) leave room for the selection; only the flood opponent's interval is far
  from zero on both sets.
- The flood opponent was set in this study, on v19's games, and the gate of four mines was chosen on it and on the same
  Gold games; the mirror, `rival1` and the proxy's third-party scripts are independent of both. It is weaker than
  sayelr and floods less late.
- The proxy's end of the script is read on scripts that have left the record in 78.6 % (the opponent's recorded
  commands go on); on the record to the end the pair's gain holds zero (+0.38 ± 0.68 HP, 9 deaths against 15).
- T builds a mine where the touch rule wants one; which of the two carries the gain was not split.
- The gate reads the opponent's mines standing; an opponent that floods on few mines (v19 dies in 7 games without the
  marker) is not answered.
- Nothing found for the third class, the 31 races lost with four towers or more (the boss's games): the opening trades
  HP for gold evenly on every instrument.
