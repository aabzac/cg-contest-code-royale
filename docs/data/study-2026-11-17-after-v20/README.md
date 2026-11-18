# Study 2026-11-17: the next candidate after v20 — the races lost by a point or two, and a barracks-first opening v20 does not answer

## Question

The user asked for the next candidate ("Да, выбирай") after v20's selection (P1, three Gold placements, mean 24.55
against v19's 25.09, no gain shown) and the merge of its records (06db185). No P2 block was used. v20's own 293 Gold
scripts (G6's set for the next candidate) were read by no candidate arm. The bot's code in the commit is unchanged: the
pilot's flags live in `pilot.patch`.

## Method

- **v20's 295 Gold games** beside v19's 304 (the probes of `docs/data/exp-2026-11-17-press-towers/arena.sh` and the
  games manifests; that experiment's `arena.py` is the loader): `losses.py` → `losses.txt` (the results and the races'
  margins, the HP by phase and class, the opponent's opening, the towers at the first contact, the barracks-first games
  one by one, the queen's command when she is hit, the enemy towers, the seats).
- **The pilot flags** (`pilot.patch`, applied to 06db185 for the runs and removed after them; `git apply` restores it;
  `MainBotTest` passes with it, so the defaults play as v20), all off by default:
  - `RUSH_TURN=T`: an enemy knight barracks seen on a turn up to T marks a rush (a latch). From then, until
    `RUSH_TOWERS` own towers stand (2) and before turn `RUSH_UNTIL` (40), the ladder counts some of its steps as done, so
    that towers come first. `RUSH_MODE=1`: the first mines, the knight barracks and the income (the order mine, tower,
    tower, mine, barracks). `RUSH_MODE=2`: the mines and the income only; the barracks keeps its place (mine, barracks,
    tower, tower, mine). `RUSH_MODE=3`: the barracks and the income only (mine, mine, tower, tower, barracks).
  - With `RUSH_MODE=2` the rule acts only where the enemy barracks is seen before our second mine stands, so `RUSH_TURN`
    6 and 30 play the same games: the form without a turn is "the second mine waits for two towers while an enemy
    knight barracks already stands".
- **Two local opponents that open with the barracks**, set by parameters of the field ladder (no new code):
  `rush6` = `field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6` (the barracks on turn 0, a tower, one mine, six
  towers; it kites: the opening K/T/T) and `rush` = `field?MINES_FIRST=0,KITE=1,TOWER_HP=700` (three mines, four
  towers).
- **The pilot sweep** (`sweep.sh`, `tables.py` → `sweep.txt`): seven arms of `current` against v20 (direct, with v20's
  mirror), `rush6`, `rush`, `rival1`, the flood opponent and `field`, each beside v20's own series; development seeds
  1 + 397 k, k < 500, both seats, 8 threads, 50 ms. The chosen arm again on seeds 2 + 397 k (`rush6`, `rush`, `field`
  and the mirror) and against `boss` (a process: 200 maps, 3 threads, 200 ms). A pilot, not a gate: the slow turns of
  the 8-thread runs are not judged.
- **The proxy** (`proxy.sh`, `proxy_scan.py` → `proxy-dev.txt`, `tables.py` → `proxy-table.txt`): `cgCounter` with v20
  and the arms on the 2,245 Gold scripts of v11-v19 (the development scripts), paired with v20 by script. The script's
  end and the damage dealt are read with the cautions of the study before this one.
- **The mechanism in local games** (`mech.sh`, the earlier study's `local.py` → `mech-rush6.txt`): the study probe in
  local mode, 200 development maps, both seats, v20 and the chosen arm against `rush6`.
- Revision 06db185 (clean but for the pilot patch during the runs); Java 17.0.12, Windows 11. A 500-map series took
  12-17 s. To repeat an arm: `git apply docs/data/study-2026-11-17-after-v20/pilot.patch`, `./gradlew compileJava`, then
  `OUT=<dir> bash docs/data/study-2026-11-17-after-v20/sweep.sh ARM` and `proxy.sh ARM` with no other game running.

| raw file (main checkout, gitignored) | sha256 |
| --- | --- |
| `replays/study/after-v20-2026-11-17/proxy-dev.csv` (6,735 rows: v20, `RUSH_TURN=2`, `RUSH_TURN=6`) | `52415d2bebff0751988eb45928ed8717c6f33c57880bb85be6ef79bddc6273a4` |
| `replays/study/after-v20-2026-11-17/proxy-dev2.csv` (8,980 rows: v20, `RUSH_TURN=2`, the two arms of `RUSH_MODE=2` at 2 and 6) | `06371e52ee2128800ee29d2343670523dd609c317f74998b948647313cfdc58e` |
| `replays/study/after-v20-2026-11-17/proxy-dev3.csv` (8,980 rows: v20, `RUSH_TURN=30,RUSH_MODE=2`, the two arms of `RUSH_MODE=3`) | `d1122fe9e6d5de1f713b94822080965a50f893b4c49c402c0bddd029f3ea827a` |
| `replays/bench/study-2026-11-17-after-v20/dev-1/`, `dev-2/`, `boss/` (58 reports), `probe/` (two local probes) | bench reports, reproducible from the commit, the patch and the seeds |

## Findings

1. **Where v20 loses** (`losses.txt` 1, 2). 113 losses of 295: 31 deaths and 82 races. The races are lost by little:
   37 within 5 HP and 23 within 2 (seven equal scores as player 1, nine by one point, seven by two); it won 25 races
   within 5 HP. v19 lost 27 within 5 HP and won 51. One point of HP more in every race would turn the seven equal
   scores and about half of the nine one-point losses: about 4 % of the games.
   - In the 37 races lost within 5 HP our queen loses 9.24 HP to knights (0.86 / 4.22 / 2.08 / 0.86 / 0.30 / 0.92 on
     turns 0-24, 25-49, 50-99, 100-149, 150-199, 200-249) and 0.73 to towers; the opponent's 7.46 (0.19 / 4.38 / 1.00 /
     0.24 / 0.78 / 0.86) and 0.41. The first wave is level (4.2 against 4.4); the deficit is before turn 25 and on
     turns 50-99.
   - She is hit while she kites: of the 4.19 HP of turns 25-49 over all games, 3.06 go on MOVE turns and 2.97 under two
     own towers (`losses.txt` 6).
2. **The opponent's opening decides the first 50 turns** (`losses.txt` 3). By the turn of its first knight barracks:

   | first knight barracks | games | won | our HP to knights, turns 0-24 / 25-49 | dealt, turns 0-49 | first contact: turn, own towers |
   | --- | --- | --- | --- | --- | --- |
   | turn 0 or 1 | 26 | 7 (26.9 %) | 4.04 / 0.77 | 2.92 | 19.2, 1.15 |
   | turns 2-5 | 24 | 15 (62.5 %) | 2.92 / 0.38 | 3.38 | 19.7, 1.39 |
   | turns 6-11 | 79 | 53 (67.1 %) | 0.41 / 2.57 | 7.04 | 23.5, 1.84 |
   | turns 12-24 | 157 | 98 (62.4 %) | 0.00 / 6.39 | 16.61 | 27.0, 2.00 |
   | turn 25 on | 6 | 6 | 0.00 / 0.00 | 17.50 | 51.7, 4.00 |

   Three more games have no enemy knight barracks, all won. Our first tower stands at turn 13.0-14.0 and the second
   at 20.9-23.8 whatever the opponent does. Against the common
   opening (two mines, then the barracks) our first wave takes far more than theirs; against a barracks on turn 0 or 1
   theirs comes two turns before our second tower.
3. **The barracks-first games** (`losses.txt` 4, 5). 26 games, 7 won: 17 races lost (10 within 5 HP) and 2 deaths;
   Yizhi1026 1 of 11, gpoussel_ 3 of 5, Neumann 0 of 3, Snef 0 of 2, Tabaxi3K 1 of 2. The openings are K/M/T (9), K/M/M
   (6), K/T/T (4), K/M/K (3) and K/T/M (3).
   - With one own tower at the first contact (22 games) the queen loses 5.68 HP on turns 0-49; with two (4 games) none.
   - Then nothing happens: the opponent stands behind its towers. In nine of Yizhi1026's eleven games our knights take
     nothing off its queen in the whole game; the game is the one early wave: nine races lost by 1, 5, 5, 5, 7, 7, 8,
     12 and 14 HP (in one of them the 5 HP went after turn 50) and two level at 40:40, a loss as player 1 and a win
     as player 0.
   - The four games with two towers at the contact were not won either: three equal scores as player 1 and a race lost
     by 5. With the wave answered the game is a standoff, and the seat decides an equal score.
4. **The field changed on the day of v20's uploads.** v19 met 10 barracks-first games, against opponents rated 18.38
   (7 won); v20 met 26, rated 23.38. Yizhi1026 opened with two mines against v19 (33 won of 53) and with the barracks
   against v20 in 11 of its 28 games (1 won; 9 of the other 17). v20's rating without the 26 games is 25.07 ± 0.49
   (24.58 with them), v19's without its 10 is 25.67 ± 0.45 (25.59): the opening is about 0.4 of the 1.0 between the two
   versions, and both versions play it alike (the opening's code is the same).
5. **Towers before the second mine answer it** (`sweep.txt`, `proxy-table.txt`, `mech-rush6.txt`).

   | arm (`current?…`) | mirror: maps changed | `rush6`, pp | `rush`, pp | `field`, pp | proxy: scripts changed | HP on turns 0-49 there | our first release | one tower or none at the contact |
   | --- | --- | --- | --- | --- | --- | --- | --- | --- |
   | `RUSH_TURN=2` (mine, tower, tower, mine, barracks) | 0 | +9.80 (+7.28..+12.32) | +0.05 | 0.00 | 89 | −3.39 ± 0.94 | 27.4 turns later | 264 → 199 |
   | `RUSH_TURN=6` | 0 | +9.90 | +0.20 | **−2.15 (−3.38..−0.92)** | 265 | −2.96 ± 0.52 | 27.7 later | 264 → 115 |
   | `RUSH_TURN=2,RUSH_MODE=2` (mine, barracks, tower, tower, mine) | 0 | +9.35 (+6.80..+11.90) | +0.20 | 0.00 | 89 | −3.11 ± 0.97 | 4.4 earlier | 264 → 201 |
   | **`RUSH_TURN=30,RUSH_MODE=2`** (the same, no turn) | 0 | **+9.55 (+6.96..+12.14)**; set 2 **+9.30 (+6.71..+11.89)** | +0.35; set 2 +1.00 (+0.14..+1.86) | 0.00; 0.00 | 115 | **−3.08 ± 0.87** | 4.3 earlier | 264 → 187 |
   | `RUSH_TURN=6,RUSH_MODE=3` (mine, mine, tower, tower, barracks) | 0 | +9.25 | −1.50 (−2.75..−0.25) | −2.15 | 265 | −2.93 ± 0.51 | 26.1 later | 264 → 117 |
   | `RUSH_TURN=30,RUSH_MODE=3` | 0 | +9.25 | −1.50 | −2.55 (−3.86..−1.24) | 373 | −3.04 ± 0.48 | 28.9 later | 264 → 85 |

   `rival1` and the flood opponent do not change (0.00 pp for every arm but the last, +0.20 and +0.10); v20 scores 0.859
   against `rush6` and 0.988 against `rush` on set 1 (0.86 and 0.98 on set 2), 0.805 against `rival1`, 0.798 against
   the flood opponent and 0.996 against `field`.
   - **The barracks keeps its place** (`RUSH_MODE=2`). Every form takes about 3 HP off the first 50 turns on the scripts
     it changes. The forms that make the barracks wait release our first knights 26-29 turns later and deal 3.8-5.7 HP
     less on turns 0-49 on the proxy (biased, but the first wave is the part of a script still on the record); once
     their gate is wide enough to meet `field`'s opening (a barracks on turns 2-5) they lose 2.2-2.6 pp to it, and
     the form that keeps the mines loses 1.5 pp to `rush` too. With the barracks in place the first release comes 4
     turns earlier than
     v20's and the dealt damage of turns 0-49 is level (+0.82 ± 1.41).
   - **On the proxy** (`RUSH_TURN=30,RUSH_MODE=2`): 115 of the 2,245 scripts change (5.1 %); on them the HP to knights
     on turns 0-49 falls from 3.40 to 0.32, the scripts whose first contact comes with one own tower or none from 79
     to 2, the queen's HP at turn 50 rises by 3.08 ± 0.87 (quartiles 0 / +1 / +6; 63 scripts gain, 48 are level, 4
     lose) and at the script's end by 3.26 ± 1.60. Over all scripts −0.16 ± 0.05 HP on turns 0-49. Two of the arm's
     queens die where v20's live (922225528 at turn 130, 922700774 at turn 226), both long after the opponent's
     script left the record (at turns 42 and 23): not read as the rule's.
   - **In local games against `rush6`** (400 probe games, paired with v20): the HP to knights on turns 0-49 3.39 → 0.22
     (−3.17 ± 0.39), over the game 3.67 → 0.44; won 0.899 → 0.955. **The price**: 0.72 fewer knight releases on turns
     0-49 (3.19 → 2.47) and 2.92 ± 1.40 HP less off the enemy queen over the game (15.77 → 12.85; 1.44 of it on turns
     0-49), 34.6 ± 26.9 gold less (−4 %), the second barracks 5 turns and the fifth tower 6 turns later. In HP the two
     nearly cancel on average (+3.2 kept, −2.9 dealt); the wins come from the spread: v20 loses 120 of 1,000 games to
     `rush6` and the arm 24.
   - `boss` (200 maps): 1.000 for both, no failure. The mirror: 0 of 1,000 maps changed over the two sets, so by P2's
     definition this is a targeted fix.
6. **Enemy towers** (`losses.txt` 7; the experiment's README, On the arena). The queen lost HP to enemy towers in 9 of
   v20's games (161 HP) and 12 of v19's (92 HP): she tops up or waits at an own tower inside the range of a tower the
   opponent built or grew beside it, for 14 to 41 turns in four of v20's races; four races were lost by no more than
   the towers took (v19: one). No rule moves her out, in either version.
7. **The seat** (`losses.txt` 8). As player 0 v20 wins 63 of 92 races (68.5 %), as player 1 69 of 122 (56.6 %); v19
   68.9 % and 65.8 %. Eleven equal scores, seven of them as player 1. CG ranks player 0 first in all 55 known games
   with an equal score; the simulator calls them draws.

## The choice

**The next candidate: towers before the second mine against an early barracks** (the pilot's
`RUSH_TURN=30,RUSH_MODE=2`).

- **The rule.** While an enemy knight barracks has been seen, fewer than two own towers stand and the turn is below
  40, the ladder takes its first mines and its income as met: a second mine that is not yet built waits, and the order
  becomes mine, barracks, tower, tower, mine. It acts only where the opponent's barracks is seen before our second mine
  stands, that is against a barracks on turn 0 or 1 and a part of those on turns 2-5. The barracks, the touch rule's
  upgrades of the first mine, v18's early end of the first tower's top-ups and everything after the second tower are
  v20's.
- **Why this one.** It is the one class of v20's games with a result far from the others (26.9 % won against 62-67 %),
  it holds 19 of the 113 losses, the cause is two turns of timing that the proxy and the local games both show closed
  (79 → 2 scripts with one tower at the contact; −3.1 HP on turns 0-49), the opponents who play it are near the top of
  Gold, and the rule changes no game of the mirror, `rival1`, the flood opponent or `field`. It is the largest effect
  on the proxy's validated phase among the candidates on record that the local games do not contradict.
- **As the experiment's arms.** The barracks' place (`RUSH_MODE` 2 against 1); the count of towers (1, 2, 3); the cap
  (turn 30, 40, none); the first mine's upgrades skipped or kept. Development sets other than 1 and 2 (the pilot's);
  `rush6` and `rush` named and reported beside the gates as the flood opponent is.
- **Under P2** it is a targeted fix (0 of 1,000 mirror maps changed): G0, S ≥ 0.500, `boss` −1 pp or above, a regression
  test and G6 on v20's 293 scripts, where it will change the barracks-first scripts and should read below zero.
- **Expected** (inferred). On v20's own 26 barracks-first games, giving the queen back the HP of turns 0-24 and
  counting nothing else, six losses turn into wins (two of them on an equal score as player 0) and five equal scores
  as player 1 stay lost: 7 of 26 → 13 of 26, +2.0 % of all games, about +0.3 rating points at v20's mix of opponents;
  less by whatever the later second mine costs, more if the opening spreads. v20's rating without those games is
  0.5 above its rating with them, the ceiling.

## Not the next step, and why

- **Leaving an enemy tower's range** (finding 6): a clear fault with four lost races in 295 games; small, targeted,
  and it needs changes in the idle tower's choice and in ROUTE's landing point (the queen is sent back to the same
  spot otherwise). The second candidate, or a rider on this one.
- **The equal scores and the one-point races** (findings 1, 7): the largest pool (23 races lost within 2 HP), with no
  lever yet. After the rule above more games against these openings will end level, so the question grows: what a
  queen who is level as player 1 at turn 200 can do. It also asks for a decision on the simulator's tie-break (55 of 55
  known games rank player 0 first).
- **The barracks' wait** (`RUSH_MODE` 1 and 3): the largest reading on the proxy over all scripts (−0.35..−0.50 HP on
  turns 0-49, 264 → 85 scripts with one tower at the contact) and a loss in local games against `field` and `rush`
  (−1.5..−2.6 pp): it trades our first wave for the towers. Open as a narrower form (the barracks after one tower).
- **The wider kiting rollout**, **the gate at three enemy mines** and **the archers**: as left by the study before
  (−0.37 HP on turns 0-49 with a worst turn three times v19's; +1.4 pp against the flood opponent, short of its
  margin; +2.4 pp against `rival1` with no gain on the proxy's giant scripts).
- **`SITE_NEAR` back to 50**: the towers' sites have twice not shown their local gain on the arena (v15, v20); the
  arm without them loses the mirror by P2's own measure (the towers in the gaps alone scored 0.5000 against v19), so
  only the arena could judge it.

## Limits and open questions

- A pilot: 500 development maps an arm on set 1, the chosen arm again on set 2, seven arms compared, no fresh block.
  The gain against `rush6` is far from zero on both sets; `rush6` and `rush` were set in this study from the openings
  of v20's own games, and v20 already beats `rush` in 98.8 % of the games.
- The local opponents do not model what follows the opening: a standoff decided by a point or by the seat. The proxy
  reads the first 50 turns; neither instrument says how many of the 19 losses turn.
- The price is real in local games (0.7 fewer early releases, 2.9 HP less dealt against `rush6`). Against an opponent
  that opens with the barracks and no towers our first waves are our weapon (v20 dealt 12-18 HP on turns 0-49 in four
  such games); the rule keeps the barracks but has less gold for the second and third release.
- The gate reads the enemy barracks; an opponent that builds it on turns 2-5 after our second mine is not answered
  (24 games, 2.92 HP on turns 0-24, 14 of them with one tower at the contact).
- v20's 26 barracks-first games are 11 games against one player and 15 against seven others; its share in the field
  of the next upload is unknown.

## Files

`losses.py`, `losses.txt`; `sweep.sh`, `tables.py`, `sweep.txt`; `proxy.sh`, `proxy_scan.py`, `proxy-dev.txt` (the
three arms of the last csv in detail), `proxy-table.txt` (every arm); `mech.sh`, `mech-rush6.txt`; `pilot.patch`.
