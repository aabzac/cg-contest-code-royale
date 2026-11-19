# Study 2026-11-19: the next candidate after v22

## Question

The user asked for the next candidate on top of v22 ("Да, выбирай", 2026-11-19), after v22's three Gold placements
(23.41, 25.65, 22.93; mean 24.00 against v21's 25.52; P1 kept it, no gain shown; the archer rule's own part about zero:
`docs/data/exp-2026-11-18-archers/`, On the arena). No P2 block was used. v22's own 267 Gold scripts (G6's set for the
next candidate) were read by no candidate arm on the proxy. The bot's code in the commit is unchanged: the pilot's flags
live in `pilot.patch`.

## Method

- **The play's games** (`play.py`): v22 prints v21's commands wherever the opponent builds no giant barracks (on v22's own
  games `cgAttribute -Pbot=v21` says SAME in 181 of 270), and v21 prints v20's except against an early knight barracks.
  The play's 696 games are v22's 270, v21's 243 and v20's 183 without an enemy giant barracks (v20's without the 29 the
  rule of the early barracks would change). Its games with a giant barracks are v22's 91 alone.
- **The loss inventory** (`inventory.py` → `inventory.txt`): the results by class, by opponent, by rating, the lost and won
  races by phase, the deaths.
- **Six analyses in parallel** (a workflow of seven agents, Python only, on the same data; their scripts and outputs in
  `agents/<topic>/`): the archers' form, the close races and the end of the game, the knights' damage, the economy, the
  queen under enemy towers' fire, the seat and the ties; then a critic that re-computed their key numbers
  (`agents/critic/`; where it did not reproduce a number, the critic's reading is the one used below).
- **A Gold-like giant opponent** (`calib.py` → `calib.txt`): two pilot knobs of `FieldBot` (in `pilot.patch`, off by
  default) and the giant users' fingerprint, Gold beside local probes of v21 and v22 (200 maps from seed 5, step 397,
  both seats), with the archers analyst's definitions.
- **The pilot** (`sweep.sh` → `sweep.txt`): flags of `cr.bot.current` (in `pilot.patch`, all off: `current` with no
  flag plays as v22; the no-op arm `LATE_GAIN=200` changed 0 of 500 maps against v22 and none against `gboomR`), each
  arm against v22 (direct, with v22's mirror as the check) and the opponents named, 500 development maps a set
  (`1 + 397 k` and `2 + 397 k`, both seats), paired with v22's series by `tools/bench_pair.py`. Slow turns of the
  8-thread runs are not judged (a pilot, not a gate).
- **The replay proxy** (`proxy.sh` → `proxy-dev.txt`, `proxy-table.txt`): the leading arms beside v22 on the
  third-party scripts of v11-v19's Gold games; v20's, v21's and v22's own scripts are not read.

## Findings

1. **Where the play loses** (`inventory.txt`). 696 games, won 65.7 %; 239 losses = 70 deaths + 169 lost races.
   - By class: with an enemy giant barracks (v22's 91 games) won 50.5 %, deaths 33 %, the class's rating 23.47 ± 0.79,
     the lowest; a booming opponent (173) won 62.4 %, deaths 16 %, 25.10 ± 0.61; neither (432) won 70.1 %, deaths
     2.8 %, 117 lost races (53 within 5 HP, 37 within 2, 13 level as player 1), 25.87 ± 0.41.
   - The deaths come late (turns 100-149 15, 150-199 25, 200-249 26) and with few own towers left (48 of 70 with two or
     fewer). The opponents met most: 40R15T3 (74 games, won 50 %, 34 lost races), the boss (68, 47 %), NitMpez (72,
     61 %, 7 of its 28 lost races level as player 1).
2. **The archers' price in Gold** (`agents/archers/`, checked in `agents/critic/check_archers*.txt`). The Gold giant
   users train their next giant once the last one is gone and their gold is back at 140: a giant of theirs is alive at
   a later training in 29-32 % of trainings, and the interval is about 25 + 0.9 × the previous giant's life.
   - v22's archers shortened a giant's life from 43.6 to 28.5 turns, so the next came sooner: 2.08 → 2.74 giants a
     giant game (+0.66, +0.37..+0.95), from the same players.
   - They cost the knights of the 30 turns after the first giant's training (1.32 → 0.64 releases), and in those turns
     the unthreatened enemy queen built mines: her income rose 2.56 (1.62..3.48) more than against the play.
   - They saved towers only on the first giant, and only when on time (its towers −1.14, −1.67..−0.57). Starts 6-10
     turns after the giant's training still roughly halved that giant's towers in the typical game (the analyst's
     "within about 2 turns" rests on one giant that took 11 towers), so an on-time window must reach 10 turns.
   - Neither class of v22's giant games won more than the same opponents' games against the play: on time −0.01
     (−0.19..+0.17), late −0.11 (−0.28..+0.07).
3. **No local opponent re-trained like the Gold giant users** (`calib.txt`). `gboom` trains its next giant on the gold
   clock (a giant alive at a later training 94 %), so archers that shorten a giant's life do not bring the next one
   sooner; v22 was +9 pp above v21 against it, which Gold did not show. Two `FieldBot` knobs make the Gold behaviour:
   - `GIANT_WAIT=1`: a giant only while no own giant is out or in training. `gboomR` (`gboom` with no cap on giants
     and `GIANT_WAIT=1`) has a giant alive at a later training 0 % (Gold 29-32 %) and an interval of 30 + 0.92 × life
     (Gold 25 + 0.87). Against it v22's archers do what they did in Gold: giants 1.92 → 2.48 a giant game (Gold
     2.08 → 2.74), a giant's life 49 → 34 (43.7 → 28.8), deaths in the giant games 29.5 → 33.2 % (27.9 → 34.1 %),
     the opponent's income at turn 100 6.6 → 8.7 (6.2 → 8.6), our knight releases 9.0 → 6.6 (9.6 → 6.9). The score
     moves the same way: v21 0.642, v22 0.578 (−6.4 pp); in Gold the giant games went 0.553 → 0.489.
   - `GIANT_SAVE=1`: the giant barracks only with the giant's 140 gold in hand. It was meant to train the first giant
     on the barracks' next turn and does not: below 140 the knights wait, but on the turn the gold reaches 140 they may
     still spend it (found by the code review of `docs/data/exp-2026-11-19-retire-archers/`). So `gboomI` (`gboom4`
     with it) builds its barracks late (median turn 144, Gold 69), trains giants in 48 % of games, and its first giant
     comes within 5 turns of the barracks in 16 % (Gold 20-27 %); v21 0.784, v22 0.761. `gboomRI` (both knobs): v21
     0.744, v22 0.691. Neither is a calibrated instrument.
   - So `gboomR` is the instrument for an archer rule; `gboom` overstated the archers, and the archers study's
     "+4.7 pp against `gboom`" did not carry to Gold for that reason.
4. **The close races and the dead late game** (`agents/close-races/`, `agents/critic/check_close.txt`). In the class
   with neither giants nor a boom the close lost races fall behind on turns 25-149 and then stay flat. After turn 199
   the leader wins 226 of 229 races; a deficit of 1-2 is won back 5 times in 37, and the 32 races lost by 1-2 dealt
   0.00 HP on turns 200-249 with 1.75 releases. Half of them (16 of 32) are level scores as player 1, 15 against
   NitMpez: standoffs, not damage races. A double release does 2.4 times a single per knight against 5+ towers late
   (the analyst's 4.7 is per release). The v19 mirror reproduces the dead late game (behind by 1-2 after turn 199 in
   68 of 400 races, scoring 0.08, 0.05 HP a release), so the direct match can read a late rule.
5. **The knights' damage** (`agents/offense/`, `agents/critic/check_offense.txt`). Of a knight's 25 HP 0.59 reach the
   enemy queen; a release's damage falls with the towers covering her at the spawn (9.4 / 3.3 / 1.5 / 0.7 HP at
   0 / 1 / 2 / 3+). The Gold field's two-barracks pairs deal ×2.28 a knight against their singles as computed, ×1.84
   (0.95..2.41) with the game's phase controlled, and 40 of the 100 pairs are one player's.
6. **The economy** (`agents/economy/`, `agents/critic/check_econ.txt`). We hold about two mines all game by the
   ladder's design; the deaths against boomers do not follow a weaker economy of ours (our gold by turn 100 −6 ± 31
   against the other booming games) but the opponent's (+163 ± 58), its releases (+2.25 ± 0.77) and our towers at
   turn 100 (−1.01 ± 0.40). The levers left are small: replacing a mine before it runs dry (at most +37..+63 gold a
   game), a later income target, the second mine by its known rate (not implementable as stated: an unseen site reads
   rate 2).
7. **The queen under enemy towers' fire** (`agents/tower-fire/`, `agents/critic/check_fire_seat.txt`). 275 HP in 29
   of 696 games; 7 lost races were lost by less than the towers took. With no knight near, she stood inside an enemy
   tower's range at an own tower she touched on 101 turns (103 HP, 11 games), topping up a tower at 700+ HP on 91 of
   them; a point of the same tower's touch ring outside every range lay one or two steps away. Every site choice tests
   the site's centre, never where she stands.
8. **The seat and the ties** (`agents/seat-ties/`). As player 0 the play won 68.6 %, as player 1 62.6 % (+6.1,
   −1.1..+13.0; without the ties +2.2). 26 ties: 11 as player 0 (CG ranks them won), 15 as player 1 (lost), 13 of them
   against NitMpez. The local referee scores a tie as a draw, so no local run reads a tie rule.

9. **Every archer form tested is level with v22 or below against `gboomR`; only no archers is above** (`sweep.txt`,
   set 1, the difference from v22's score in pp, paired by map, with its 95 % interval):

   | arm | `gboomR` | `gboomI` | `gboom` | `gboom4` | `rival1` |
   | --- | --- | --- | --- | --- | --- |
   | no archers (`ARCHERS=0`, v21's play) | **+9.25** (+5.77..+12.73) | +1.20 (−0.68..+3.08) | −7.05 (−10.23..−3.87) | −0.30 (−3.36..+2.76) | −1.50 (−4.07..+1.07) |
   | archers once, on time within 5 turns (`ARCHER_ONTIME=5`) | −0.40 (−3.24..+2.44) | +0.30 | −9.90 | −7.25 | −4.20 |
   | archers once, on time within 10 turns (`ARCHER_ONTIME=10`) | −0.40 (−2.97..+2.17) | +0.35 | −9.30 | −6.80 | −2.85 |
   | one release a game (`ARCHER_MAX=1`) | −0.80 (−2.74..+1.14) | −0.70 | −2.10 | −5.35 | +0.00 |
   | no hold from the sighting (`ARCHER_HOLD_MODE=1`) | −1.40 (−4.30..+1.50) | +1.35 | −1.90 | −0.90 | −0.50 |
   | no hold at all, archers from spare gold (`ARCHER_HOLD_MODE=2`) | −0.15 (−3.34..+3.04) | −0.50 | −16.70 | −7.15 | −8.05 |

   v22 scores 0.575 against `gboomR`, 0.788 against `gboomI`, 0.762 against `gboom`, 0.748 against `gboom4`, 0.820
   against `rival1`. No form changes a map of the mirror (no giants there). `ARCHERS=0` is v21's play exactly: v21
   against `gboomR` on set 1 repeats it game for game (0 of 1,000 differ). The on-time forms do what the analyst
   proposed and buy nothing against `gboomR` (the hold and the archer barracks come before the window closes either
   way), while against the gold-clock opponents they lose the later giants' archers. Archers from spare gold come late
   and still take the knights' gold.

10. **The late press does not pay** (`sweep.txt`, `late.txt`, set 1). From turn T, while the score does not win as CG
    ranks it (behind, or level as player 1):

    | arm | S against v22 (maps changed) | as CG ranks a level score | `rival1`, pp | flood, pp | `gboomR`, pp | `field`, pp |
    | --- | --- | --- | --- | --- | --- | --- |
    | the two nearest barracks together (`LATE_PRESS=175,LATE_SYNC=1`) | 0.4760 (0.462..0.490; 213) | −2.50 pp | −2.60 | −0.45 | −1.10 | 0.00 |
    | a knight barracks near the enemy queen (`LATE_PRESS=175,LATE_FWD=1`) | 0.4945 (0.485..0.504; 209) | +0.20 pp | −1.00 | −0.75 | −1.20 | −0.25 |
    | both (`LATE_PRESS=175,LATE_SYNC=1,LATE_FWD=1`) | 0.4670 (0.453..0.481; 336) | −2.60 pp | −3.75 | −1.30 | −2.25 | −0.35 |
    | both from turn 150 (`LATE_PRESS=150,LATE_SYNC=1,LATE_FWD=1`) | 0.4715 (0.454..0.489; 387) | −1.90 pp | −3.30 | −2.40 | −2.65 | −0.35 |

    The local referee scores a level score as a draw; `late.py` re-scores the direct games as CG ranks them (player 0
    first), which is what a press as player 1 is for. The paired release waits for two idle barracks and 160 gold,
    and the waves it skips are the ones that won back the races the mirror won late (28 of its wins became losses, 11
    losses became wins). The forward barracks turns as many races as it loses; as player 1 at a level score it loses
    the HP the walk costs (16 draws of the mirror became losses, 4 became wins). The dead late game the analysts
    measured is real, but how the knights are released does not open it.
11. **The safe stand acts almost nowhere locally** (`SAFE_STAND=3`): 15 and 16 of 500 mirror maps changed on sets 1
    and 2, S 0.5005 (0.497..0.504) and 0.5040 (0.5001..0.5079); `gboomR` +0.10 and −0.30, `rival1` 0.00 and +0.10, the
    flood and `field` not a game changed. The local opponents' towers seldom reach the spots our queen holds; in Gold
    it was 11 games of 696 (finding 7).

12. **Archers only against stacked giants are no better than none** (`ARCHER_STACK=1`: the archer rule acts only once
    an enemy giant has been on the board while the next one trains, or two at once; `stack.py` → `stack.txt`). Set 1:
    `gboomR` +9.25 (it never stacks: the arm repeats `ARCHERS=0` there game for game), `gboomI` +1.10, `gboom` −9.90
    (−13.29..−6.51; `ARCHERS=0` −7.05), `gboom4` +1.25 (`ARCHERS=0` −0.30), `rival1` −0.30 (`ARCHERS=0` −1.50). The
    local giant users stack early (`gboom` in 90 % of its giant games, the first stack on turn 93 / 102 / 121); the
    Gold ones seldom and late: 45 of the play's 190 giant games (24 %), the first stack on turn 111 / 143 / 181, after
    one giant. Against `gboom` the archers that start at the stack come after the first giant's damage and still take
    the knights' gold.

13. **Set 2 repeats set 1 for the archers** (`sweep.txt`, both sets pooled by `tables.py`): no archers against v22,
    `gboomR` +11.85 (+8.53..+15.17) on set 2 and **+10.55 (+8.15..+12.95) over both**; `gboomI` +2.10 and +1.65
    over both; `gboom` −2.90 and −4.97 (−7.25..−2.70) over both; `gboom4` +1.45 and +0.57; `rival1` −0.15 and −0.83;
    the mirror, again, not a map changed. The archers against stacked giants on set 2: `gboomR` +11.85 (no archers'
    games again), `gboomI` +1.55, `gboom` −9.35, `gboom4` +1.20, `rival1` −2.95 (−5.27..−0.63); below no archers
    wherever the two differ, except `gboom4` (+1.2 against +0.6 over both sets).

14. **The replay proxy** (`proxy-table.txt`, `proxy-dev.txt`; 2,245 third-party scripts of v11-v19's Gold games, paired
    with v22 by script; `replays/study/after-v22-2026-11-19/proxy-dev.csv`, sha256 `2a2b073e…`):
    - No archers changes 428 scripts (19.1 %), none before turn 50 (HP to knights on turns 0-49 −0.00 ± 0.00): the
      queen's HP at the script's end −2.85 ± 1.49 there, 14 deaths against v22's 6 (against the giant users, 208
      scripts: −5.48 ± 2.59). This is the archers experiment's reading reversed (+2.79 ± 1.49, 6 deaths against 14),
      and it carries the bias that experiment could not see: the recorded opponents train their next giant on their
      recorded turn, not sooner when ours dies sooner. The proxy measures what the archers save against an opponent
      that does not answer them, which is the part the arena did not confirm.
    - The safe stand changes 66 scripts (2.9 %), none before turn 50: the queen's HP at the script's end **+6.76 ±
      2.96** there, HP to knights on turns 50-99 −1.41 ± 0.93, deaths 1 and 1. The recorded towers are the Gold
      players' own, so this is the rule's own effect where it acts, about +0.2 HP a script over all of them (the
      analyst's replay of the recorded stands: 103 HP in 11 games of 696).

## The choice

**The next candidate: the archers retired (`ARCHERS=0`), which is v21's play wherever the opponent builds a giant
barracks.**

- **The rule.** None: v22's archer rule is switched off. No archer barracks, no hold of the knights' gold, no archer
  release; the bot prints v21's commands in every game (v21 against `gboomR` repeats the arm game for game, and no
  game without an enemy giant barracks changes).
- **Why this one.** v22's archers were chosen against `gboom`, which trains its next giant on the gold clock; the Gold
  giant users train it once the last one is gone (finding 2), so a giant killed sooner brings the next one sooner.
  Against the opponent that does this (`gboomR`, finding 3) the archers cost 10.55 points over two sets
  (+8.15..+12.95), through the mechanism the arena showed: more giants, fewer knights, a richer opponent. Every
  lighter form of the rule is level with v22 or below there (findings 9 and 12), and none of the study's other arms
  pays (findings 10 and 11). It is the only arm of the pilot above v22 on the instrument calibrated to Gold, and it
  removes a rule the arena did not credit.
- **Two ways to the same play.**
  - **Return to v21**: another upload of its kept artifact `51884f98` (`docs/STATUS.md`, Waiting on the user, has
    offered this since v22's placements). No code, no freeze; the play is the arm's game for game.
  - **A v23 = v22 with `ARCHERS=0`**, through P2 as a targeted fix (0 of 1,000 mirror maps changed): G0, S ≥ 0.500,
    `boss` −1 pp or above (it trains no giants), a regression test (an enemy giant barracks, and no archer barracks,
    no hold, no archers) and G6 on v22's 267 scripts, where it reads zero on turns 0-49 (the rule's first command
    differs at turn 69, the median). Then two uploads under P1 against v22's three placements. It plays as v21, so
    `playsAs` will not tell the two apart.
  The first is the cheaper. The second keeps P1's bookkeeping (a candidate judged against the selected version) and
  puts `current`'s defaults where the arena's version is, so the next candidates are built and screened on the play
  that is uploaded; and the safe stand can ride with it (`SAFE_STAND=3`, findings 7, 11 and 14: 3 % of the
  third-party scripts changed, +6.76 ± 2.96 HP at their end, no local cost; with it v23 is v21's play except where an
  enemy tower's range reaches the queen's stand). The study recommends the second, with the rider; which one is the
  user's call.
- **Expected** (inferred). The giant games are 30-34 % of the Gold games. The local instrument: `gboomR`'s +10.55
  points in the 76 % of them in which the opponent never has two giants at once, at worst `gboom`'s −4.97 in the 24 %
  in which it does (late, finding 12): about +7 points in the giant games. The arena's own split
  (`docs/data/exp-2026-11-18-archers/`, On the arena): the games won fell 8.4 points in the 89 games where the rule
  acted and 4.9 in v22's other games, against the play's, and by rating the rule's part is −0.08 ± 1.21 points in its
  games, about 0 ± 7 points of wins. Between the two, 0 to +2.5 % of all games, about 0..+0.4 rating points. Three
  placements cannot resolve that (M 2.46); the giant games can: the giants a giant game (2.74 with the archers, 2.08
  without), our knight releases there (6.9 and 9.6), the deaths there (34.1 % and 27.9 %).

## Not the next step, and why

- **A lighter archer rule** (on time, once, without the hold, from spare gold, only against stacked giants): level
  with v22 or below against `gboomR`, below it against the gold-clock opponents (findings 9 and 12). Against a giant
  user that re-trains when its giant dies, any archers that shorten a giant's life buy the next giant.
- **The late press** (finding 10): the dead late game is real, but neither paired releases nor a late forward
  barracks open it; −2.5 to +0.2 points against the mirror as CG ranks a level score, below v22 against `rival1`.
- **The safe stand on its own** (findings 7, 11 and 14): a right rule with little to act on (11 Gold games of 696,
  103 HP, one race; 15-16 local maps of 500; 66 proxy scripts of 2,245, +6.76 ± 2.96 HP there). About +0.02 rating
  points; it rides with a candidate (above), it does not lead one.
- **Paired forward barracks** (finding 5): the pair multiplier halves under a phase control, and the paired release
  just failed late (finding 10); the 2026-11-16 analogue lost 3.3 pp against `rival1`.
- **The economy's small levers** (finding 6): at most +0.15 rating points each, the second mine by its rate not
  implementable as stated; the large economic gap to the top of Legend is still a design question.
- **The seat and the ties** (finding 8): no local run can read a tie rule.

## Limits and open questions

- A pilot: 500 development maps an arm and set, two sets for the leading arms, the arms on set 1 alone otherwise; no
  fresh block. `gboomR` is new and was set in this study.
- **`gboomR` was set knowing the arena's answer.** The knob copies a behaviour measured in the Gold games (the next
  giant once the last one is gone), not v22's result; but v22's placements were known when the knob was written, so
  its agreement with the arena's direction is a postdiction, not a prediction.
- **`gboomR` defends worse than the Gold players**: our knights kill its queen in 38.8 % of v21's games (Gold's giant
  games 17.5 %). Against it most of the archers' cost is kills lost (38.8 % → 23.0 %); in Gold it was deaths (25.1 %
  → 33.0 % over all games, 27.9 % → 34.1 % in the giant games) with the kills almost level (17.5 % → 15.4 %). The sign
  agrees; the size may not carry over (the expectation above runs from the arena's split to the local number).
- The mixture of `gboomR` and `gboom` in the expectation weighs each Gold giant game by whether its opponent ever had
  two giants at once; Gold's stacks come 40 turns later than `gboom`'s, so its −4.97 is a bound, not an estimate.
- The replay proxy cannot read the archers' value: its recorded opponents do not train their next giant any sooner
  when ours dies sooner (finding 14: no archers −2.85 ± 1.49 HP at the script's end, the reverse of the archers
  experiment's reading; that is the mechanism the arena did not confirm).
- Nothing here acts on the 117 races lost with neither giants nor a boom, half of them within 5 HP (finding 4), or on
  the deaths against the booming opponents (finding 6).

## Files

`play.py` (the play's games), `inventory.py` → `inventory.txt`; `agents/<topic>/` (the six analyses and the critic,
each script beside its output; three of the critic's scripts read caches in the session's scratchpad, which is not
kept);
`calib.py` → `calib.txt`; `stack.py` → `stack.txt`; `sweep.sh`, `tables.py` → `sweep.txt`, `late.py` → `late.txt`;
`proxy.sh` → `proxy-dev.txt`, `proxy-table.txt`; `pilot.patch` (the flags of `cr.bot.current` and the two knobs of
`FieldBot`, all off by default; `git apply` on the commit the study names in `docs/DEVLOG.md`).

Raw data (gitignored; copied to the main checkout): `replays/bench/study-2026-11-19-after-v22/` (`dev-1`, `dev-2`:
the bench reports, `runs.txt`, `sweep.txt`; `pre-knobs/`: the reports made before the knobs, whose opponents'
description lacks `GIANT_WAIT` and `GIANT_SAVE`, so `tools/bench_pair.py` will not pair them with the later ones; the
controls run again repeat them game for game; `probe/`: the local probes of `calib.txt`) and
`replays/study/after-v22-2026-11-19/` (the proxy's csv and log). The probes of v21 and v22 against `gboom` and `gboom4`
that `calib.txt` reads are the archers experiment's (`replays/bench/exp-2026-11-18-archers/probe/`).
