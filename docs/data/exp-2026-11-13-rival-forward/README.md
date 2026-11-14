# Experiment 2026-11-13: a rival whose barracks stand forward (R1, a local opponent for the Gold midgame)

## Why

- The measurement of v15's Gold games (`docs/data/study-2026-11-11-v15-sites/`) closed the cover line: the class of turns
  the hold (v14) and the sites (v15) act on holds 1.0 HP a game, and two thirds of the knights' damage lie outside both
  rules, in the first wave and in the games where the ladder never reaches three towers. What is left is the economy
  under pressure (income 3 against 5, 3.8 mines against 6.6, 22 knights against 37 from turn 50) and the queen's dead
  turns (50 top-ups of a full tower a game).
- Every economy flag has lost or stayed level locally five times (`docs/data/study-2026-11-09-v13-gold/`, section 7), and
  that study's section 8 says why: the local opponents' midgame waves do not hurt. The Gold field releases its knights
  from 991 away on average (52 % from below 1,000) and a release costs our queen 5.86 HP; `rival` (R0) releases from
  1,228 (12 % below 1,000) for 2.90, `field` from 1,255 for 0.34, and the mirror's knights, from 975, do 1.14. Our queen
  loses 3.3 / 4.6 / 5.9 HP on turns 50-100 / 100-150 / 150-200 on the arena, 0.7 / 0.9 / 4.0 against R0, 0.9 / 1.1 / 1.7
  in the mirror. A late knight is worth little against our own line, so any walk for income costs more than it brings.
- R0 is saturating: v15 scores 0.873 against it on the development seeds (v09 scored 0.703 when R0 was adopted), 0.985
  against `field`. PV5 (`docs/local-screen.md`) lists the Gold field's midgame pressure as unrepresented, with the
  forward-barracks rival proposed on 2026-11-09 and not decided.
- The user's decision of 2026-11-13 ("Да, начинай R1"), on the proposal of the same day: build R1 first, then the economy
  candidate from the dead turns, judged against it.

## Hypothesis and success bar (written before the comparisons)

**The knobs** (`cr.bot.field.FieldParams`, both 0 by default, so `field` and `rival` play as before):
- `BARRACKS_FORWARD=F`: the knight barracks on the free site nearest the point F % of the way from the home corner to the
  enemy's (50: the board's centre) instead of the plan's site nearest the midpoint of the queen and home; while it is
  wanted, a touched free site that is not that site gets no barracks (the opening's mines are unchanged).
- `BARRACKS_SECOND=F`: once the tower line stands (TOWERS towers, one knight barracks), a second knight barracks on the
  free site nearest that point, before the giant barracks and the income mines; a touched free site that is not that
  site gets what the plan's later items want there (a mine for the income); with two knight barracks the knights train
  from the one nearer the enemy queen first. This is our own v10's second barracks at the centre.

**The arms**, each over R0 (`rival?…`): `BARRACKS_FORWARD=35`, `BARRACKS_FORWARD=50`, `BARRACKS_SECOND=35`,
`BARRACKS_SECOND=50`, `BARRACKS_FORWARD=35,BARRACKS_SECOND=50`. Development seeds 1 + 397 k, both seats: the bench S of
v15 on 500 maps, the arm's own `LocalProfile` on 500 maps, and the study probe of v15 against it on 200 maps
(`table.py`), with the mirror, `field` and R0 probed the same way and the arena row from v13's 180 Gold games.

**The bar for R1** (the arm adopted):
1. the mechanism: its knight releases from turn 50 come from 900-1,100 away on average with at least 40 % from below 1,000
   (Gold 991 and 52 %; R0 1,228 and 12 %), and a release costs our queen at least 4 HP (Gold 5.86; R0 2.90);
2. the pressure: our queen loses at least 8 HP to knights over turns 50-199 (Gold 13.8; R0 5.6) without the first wave's
   cost rising above Gold's (7.2 HP on turns 0-49; R0 4.6);
3. the strength: v15's S against it between 0.55 and 0.80 (R0 0.873 now; R0 gave v09 0.703 at its adoption);
4. the order: v11 < v12 < v13 <= v14 ~ v15 in S against it on 500 maps, v11 below v12 outside their intervals (the arena's
   Gold means 17.08, 20.36, 21.80, 22.61 and 22.23; only v11 to v12 exceeds the noise margin, v14 and v15 are a pair
   inside it);
5. legality: no error, timeout or extra line of the rival in any series (an in-process opponent at 50 ms; its slow turns
   are reported, not a failure).

If several arms pass, the one nearest Gold's release distance and damage per release; a tie goes to the simpler knob (one
barracks). If no arm passes 1 and 2, R1 is not adopted, the knobs stay in the code off, and the economy candidate has no
local judge yet. Then, as information and not a gate, the flags the mirror called level (`INCOME_LATE=4,LATE_COVER=1`,
`INCOME_LATE=6,LATE_COVER=1`, `PUMP_LOW=600`, `CLEAR_HP=8`) play R1 beside v15's control on the same maps.

Not a P2 screen: development seeds only, no fresh block. Whether R1 joins P2 (PV6: as gate G5 in R0's place, or beside it)
is the user's decision on the verdict below.

## Targets: the arena beside the local panel before this experiment

From `docs/data/study-2026-11-09-v13-gold/` (`local_vs_arena.txt`, `checks.txt` section 6; v13's 180 Gold games, and v13
against the panel on 100 maps 1 + 397 k, both seats):

| | arena (Gold) | mirror | `rival` (R0) | `field` |
| --- | --- | --- | --- | --- |
| their knight releases a game from turn 50 | 8.5-9.1 | 5.2 | 9.4-9.7 | 13.8-14.7 |
| the releasing barracks' distance to our queen (mean) | 991 | 975 | 1,228 | 1,255 |
| releases from below 1,000 / from 1,200 or more | 52 % / 23 % | 47 % / 25 % | 12 % / 54 % | 4 % / 62 % |
| HP our queen loses per release (35 turns, the releaser's knights within 250) | 5.86 | 1.14 | 2.90 | 0.34 |
| our HP lost to knights, turns 0-49 / 50-99 / 100-149 / 150-199 / 200-249 | 7.2 / 3.3 / 4.6 / 5.9 / 2.0 | 5.0 / 0.9 / 1.1 / 1.7 / 1.8 | 4.6 / 0.7 / 0.9 / 4.0 / 4.2 | 6.0 / 0.2 / 0.3 / 0.8 / 0.4 |
| their income at turn 100 / 150 | 5.0 / 5.6 | 3.0 / 3.5 | 5.1 / 6.2 | 6.8 / 7.3 |
| their mines built a game | 6.6 | 5.1 | 8.2 | 8.3 |
| our queen dead | 19 % | 2.5 % | 7 % | 1 % |
| v13 ahead on HP at the end | 58 % | 42 % | 81 % | 98 % |

## Tools

- Code: `FieldParams.BARRACKS_FORWARD`, `FieldParams.BARRACKS_SECOND`; `FieldBot.play` (the forward site, the plan's
  second barracks, the touch rule), `FieldBot.forwardSite`, `FieldBot.knightBarracksByEnemyDistance`, `FieldBot.train`
  (the order with `BARRACKS_SECOND`). Test `FieldBotTest.forwardBarracksAndSecondBarracks`; `BotFactoryTest` still checks
  that `rival` plays the spelled-out `field?…` games.
- `identity.sh`: v15 against `rival` and against `field` on 500 maps before the change (commit edb3fd9, before any edit)
  and after, compared game by game by `docs/data/exp-2026-11-05-late-hold/same_games.py`.
- `calib.sh ARM …`: the bench, `LocalProfile` and the probe of every arm (and of R0, the mirror and `field`);
  `table.py` → `calib.txt`. Raw output (gitignored): `replays/bench/exp-2026-11-13-rival-forward/` in the worktree,
  copied to the main checkout's `replays/bench/` at the end.
- `ladder.sh` (`R1=<arm>`): v11-v15 against R0 and against R1, 500 maps each.
- `flags.sh` (`R1=<arm>`): the level flags over `current` against R1, paired with the control by `tools/bench_pair.py`
  (`flags.txt`).
- Revision: commit edb3fd9 with this experiment's code and records uncommitted (every report carries the status). Java
  17.0.12, Gradle 8.11.1, Windows 11, 8 threads in process at 50 ms.

## Identity: `field` and `rival` unchanged (`identity.sh`, `identity-before.txt`, `identity-after.txt`)

`./gradlew test --tests cr.bot.field.FieldBotTest --tests cr.bot.BotFactoryTest` passed after the change. v15 against
`rival` and against `field` on the 500 maps 1 + 397 k, both seats, before the change (the reports of 22:58, at commit
edb3fd9 with nothing edited) and after it: **0 of 1,000 games differ in either pair** (the winner, the turns and the
score of every game); v15's S 0.873 ± 0.022 against R0 and 0.985 ± 0.009 against `field`, as before. The repeat of the
`rival` series had 5 slow turns of v15 at 8 threads (the laptop's efficiency cores; the games are the same), the other
three series none; no error, timeout or extra line on either side.

## Calibration (`calib.sh`; `table.py` → `calib.txt`; `releases.py` → `releases.txt`)

The five arms of the plan and, after them, `BARRACKS_FORWARD=40` and `=45` (the first results left a gap between 35 and
50). Every arm: v15's bench S on 500 maps, the arm's own profile on 500 maps (`profile-<arm>.txt`), the probe on 200 maps
(400 games). The arena rows are the probes of v13's 180 Gold games (the v13 study's) and of v15's own Gold games, its
uploads 1-2 (180 games; the opponents' median rating 19.21 and 20.36) and its upload 3 (90 games; median 22.61), from
`replays/study/gold-v15-2026-11-11/` in the main checkout. **A correction to the bar's references:** the bar quotes
v13's arena numbers (a release 5.86 HP, 13.8 HP over turns 50-199, 7.2 before turn 50); v15 is "us" in every local
row, and its own Gold games are the like-for-like reference: 4.20 HP a release, 8.9 HP over turns 50-199 and 8.0 before
turn 50 in uploads 1-2; 6.79, 13.4 and 8.3 in upload 3. Both are read below; the bar's numbers stand as written.

| opponent (v15 is "us") | v15's S | their releases from t50, a game | away (mean) | below 1,000 / 1,200 or more | HP a release | our HP to knights, turns 0-49 | turns 50-199 | our queen dead | theirs dead | their queen's HP to our knights, turns 0-49 | their income t100 / t150 | their mines built | at the limit (mean length) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| arena, v13's games (v13 is "us") | - | 8.5 | 991 | 52 % / 23 % | 5.86 | 7.2 | 13.8 | 19 % | 16 % | 14.3 | 5.0 / 5.6 | 6.6 | 59 % (213) |
| **arena, v15's uploads 1-2** | - | 8.6 | 984 | 51 % / 21 % | **4.20** | **8.0** | **8.9** | 14 % | 18 % | 14.6 | 4.5 / 5.5 | 6.8 | (220) |
| arena, v15's upload 3 | - | 9.3 | 900 | 67 % / 11 % | 6.79 | 8.3 | 13.4 | 21 % | 14 % | 13.3 | 5.1 / 6.2 | 7.7 | (215) |
| v15, the mirror | - | 5.1 | 936 | 53 % / 21 % | 0.64 | 4.4 | 2.2 | 2 % | 2 % | 4.4 | 3.2 / 3.7 | 5.0 | (247) |
| `field` | 0.985 | 13.4 | 1,242 | 4 % / 62 % | 0.16 | 5.9 | 0.7 | 0 % | 35 % | 17.9 | 6.9 / 7.2 | 8.3 | (212) |
| `rival`, R0 | 0.873 | 9.3 | 1,209 | 12 % / 52 % | 1.40 | 3.6 | 2.9 | 2 % | 18 % | 12.6 | 5.1 / 5.9 | 8.4 | 80 % (231) |
| **`BARRACKS_FORWARD=35`** | **0.587 ± 0.034** | 9.0 | **954** | **58 % / 9 %** | **3.77** | **8.2** | **7.4** | 14 % | 18 % | 11.0 | 5.1 / 6.0 | 7.8 | 69 % (226) |
| `BARRACKS_FORWARD=40` | 0.437 ± 0.035 | 8.9 | 836 | 82 % / 1 % | 6.03 | 11.2 | 11.7 | 27 % | 15 % | 15.8 | 5.3 / 6.4 | 7.5 | 56 % (214) |
| `BARRACKS_FORWARD=45` | 0.438 ± 0.036 | 8.9 | 814 | 85 % / 0 % | 6.46 | 11.1 | 12.0 | 29 % | 18 % | 19.5 | 5.3 / 6.6 | 7.3 | (209) |
| `BARRACKS_FORWARD=50` | 0.600 ± 0.032 | 8.0 | 805 | 84 % / 1 % | 7.07 | 7.0 | 12.0 | 26 % | 32 % | 28.1 | 5.3 / 6.9 | 6.4 | 42 % (183) |
| `BARRACKS_SECOND=35` | 0.813 ± 0.027 | 8.8 | 1,015 | 44 % / 24 % | 2.78 | 3.6 | 3.9 | 6 % | 19 % | 12.6 | 4.7 / 5.4 | 7.7 | (231) |
| `BARRACKS_SECOND=50` | 0.793 ± 0.028 | 8.7 | 995 | 47 % / 22 % | 3.06 | 3.6 | 4.3 | 6 % | 21 % | 12.6 | 4.7 / 5.4 | 7.6 | 73 % (229) |
| `BARRACKS_FORWARD=35,BARRACKS_SECOND=50` | 0.597 ± 0.034 | 8.7 | 860 | 75 % / 3 % | 3.82 | 8.2 | 7.5 | 14 % | 16 % | 11.0 | 4.8 / 5.4 | 7.1 | (227) |

No rival failed a game (no error, timeout or extra line; one slow turn of `BARRACKS_SECOND=35` and one of v15 against
`BARRACKS_FORWARD=50` at 8 threads). Full tables, with the line, the dead turns and the contact turns: `calib.txt`.

**The bar, arm by arm** (1 the geography and the damage, 2 the pressure, 3 the strength; 4 the ladder below; 5 passed by
all):

| arm | 1: 900-1,100 away, 40 %+ below 1,000, 4+ HP a release | 2: 8+ HP on turns 50-199, the first wave not above 7.2 | 3: S in 0.55-0.80 |
| --- | --- | --- | --- |
| `BARRACKS_FORWARD=35` | 954, 58 %, **3.77** | **7.4**, 8.2 | 0.587 |
| `BARRACKS_FORWARD=40` / `45` | **836 / 814**, 82-85 %, 6.0-6.5 | 11.7-12.0, **11.2 / 11.1** | **0.437 / 0.438** |
| `BARRACKS_FORWARD=50` | **805**, 84 %, 7.07 | 12.0, 7.0 | 0.600 |
| `BARRACKS_SECOND=35` / `50` | 1,015 / 995, 44-47 %, **2.78 / 3.06** | **3.9 / 4.3**, 3.6 | **0.813** / 0.793 |
| `BARRACKS_FORWARD=35,BARRACKS_SECOND=50` | **860**, 75 %, **3.82** | **7.5**, 8.2 | 0.597 |

- **No arm passes the bar as written.** The second barracks (the family of our own v10) reproduces Gold's release
  geography to the digit (995 away, 47 % below 1,000, 22 % from 1,200 or more against 984, 51 %, 21 %) and changes
  nothing else: the pressure stays R0's (4.3 HP over turns 50-199, 3.06 a release), because the second barracks comes
  after the tower line (turn 60-80) and the knights that then come from the centre meet v15's finished line.
- **The first barracks forward gives the pressure, and the point where it stands decides everything.** At 35 % of the
  diagonal (954 from our queen) the arm is nearest Gold on every measure the arena rows give: the geography (58 % of
  the releases from below 1,000; 9 % from 1,200 or more, fewer than Gold's 21 %), the first wave (8.2 HP; v15 loses
  8.0-8.3 on the arena), the midgame pressure (7.4 HP over turns 50-199 against 8.9 in v15's uploads 1-2 and 13.4 in
  its upload 3), the damage a release (3.77 against 4.20 and 6.79), our deaths (14 % against 14 % and 21 %), theirs
  (18 % against 18 % and 14 %), the share of games we end ahead (63 % against 66 % and 59 %), its economy and line
  (income 5.1 / 6.0, 7.8 mines, 3.6 towers at 596 HP at turn 100 and 4.1 at 507 at turn 200; Gold 4.5-5.1 / 5.5-6.2,
  6.8-7.7, 4.1 @ 499 and 5.2 @ 504), the games at the limit (69 % against 59-60 %), and v15's S 0.587: the first
  local opponent v15 does not dominate (R0 0.873, `field` 0.985). It misses the bar's damage by 0.23 HP a release and
  its pressure by 0.6 HP a game, both of which are v13's arena numbers; against v15's own uploads 1-2 the shortfalls
  are 0.43 HP a release and 1.5 HP a game (17 %).
- At 40-45 % (814-836 away) the releases hurt as in v15's upload 3 (6.0-6.5 a release, 11.7-12.0 HP over turns 50-199),
  but the first wave costs us 11 HP (Gold 8) and our queen dies in 27-29 % of the games: v15 loses the series (0.437).
  At 50 % the barracks stands at the centre, the rival's queen walks there in the opening and loses 28 HP to our first
  wave (Gold 14.6), 32 % of its queens die and the games end at turn 183 on average: a different game, not Gold's.
- **At the same distance the field's knights hurt as much as their player is strong** (`releases.txt`): from 800-1,000
  away a release costs v15 3.25 HP in its uploads 1-2 and 7.71 in upload 3; `BARRACKS_FORWARD=35`'s costs 3.14, R0's
  2.13, `BARRACKS_SECOND=50`'s 4.42. The contact turns a release are alike (10-12 in every row); what differs is the HP
  a contact turn (0.31 for the arm, 0.40 and 0.74 on the arena): the strong field's waves find the queen where the
  rival's do not, which no barracks site reproduces. The arm's first wave is Gold's in size too (5.9 HP a release
  before turn 50 against 7.6 and 7.2; R0 2.3).

## The version ladder (`ladder.sh`; `ladder.txt` from `tools/bench_pair.py common`)

v11-v15 against R0, against `BARRACKS_FORWARD=35` and against `BARRACKS_FORWARD=40`, 500 maps 1 + 397 k each, both
seats (`ladder-<version>-<rival>.json`); no failure on either side. The steps are paired by map (the later version as
the candidate, the earlier as the control, both against the same rival).

| version | Gold placement mean | S against R0 | against `BARRACKS_FORWARD=35` | against `BARRACKS_FORWARD=40` |
| --- | --- | --- | --- | --- |
| v11 | 17.08 | 0.757 | 0.362 | 0.240 |
| v12 | 20.36 | 0.761 | 0.403 | 0.283 |
| v13 | 21.80 | 0.828 | 0.502 | 0.377 |
| v14 | 22.61 | 0.849 | 0.539 | 0.386 |
| v15 | 22.23 | 0.873 | 0.587 | 0.437 |

| step | the arena (Gold means) | against R0 | against `BARRACKS_FORWARD=35` | against `BARRACKS_FORWARD=40` |
| --- | --- | --- | --- | --- |
| v12 over v11 (the first-wave anchor) | **+3.28** | +0.004 (−0.024..+0.032) | **+0.041 (+0.012..+0.070)** | +0.043 (+0.016..+0.069) |
| v13 over v12 (no walk into a wave) | +1.44 | +0.067 (+0.035..+0.098) | **+0.099 (+0.064..+0.134)** | +0.094 (+0.063..+0.125) |
| v14 over v13 (the hold where the towers overlap) | +0.81 | +0.021 (−0.005..+0.047) | **+0.037 (+0.008..+0.066)** | +0.010 (−0.014..+0.033) |
| v15 over v14 (the towers' sites) | −0.38 (inside the noise) | +0.025 (−0.001..+0.050) | **+0.048 (+0.016..+0.081)** | +0.051 (+0.020..+0.082) |

- **`BARRACKS_FORWARD=35` orders all five versions, every step's interval above zero.** R0 does not tell v11 from v12
  (the arena's largest step) nor v13 from v14 or v14 from v15; `BARRACKS_FORWARD=40` does not tell v13 from v14.
- The sizes are not the arena's, for any rival: the first-wave anchor's step is the arena's largest and the smallest
  locally (0.17 logits against `BARRACKS_FORWARD=35`; the arena's +3.28 points are about 1.1 logits at Gold's scale),
  the ladder gate's the largest locally (0.40). The arm meets the first wave as Gold does (8.2 HP), so this is not the
  wave's size; what v12's anchor gained on the arena (the first wave met 287 from the back edge instead of 411, 6.9 HP
  instead of 11.4) the local rivals' first waves punish less. v15's step over v14 shows locally (+0.048, as P2's mirror
  gave S 0.551) where three Gold placements showed none: the local panel's known over-weighting of the cover.
- Bar 4 is met by `BARRACKS_FORWARD=35`: v11 < v12 < v13 < v14 < v15, v11 below v12 by a paired interval off zero.

## The level flags against R1 (`flags.sh`; `flags.txt`), as information

`current` at its defaults (v15) and four flags the mirror called level, each against `rival?BARRACKS_FORWARD=35` on the
500 maps, paired by map with the control; no failure of any candidate. The mirror and R0 columns are the earlier
experiments' (`docs/data/study-2026-11-09-v13-gold/explore.txt` over v13; `docs/data/exp-2026-11-10-overlap/` over v13).

| flag over v15 | S against R1 | Δ against R1, paired (95 %) | S in the mirror, earlier | Δ against R0, earlier |
| --- | --- | --- | --- | --- |
| `INCOME_LATE=4,LATE_COVER=1` | 0.594 | +0.65 pp (−0.05..+1.35) | 0.505 | +0.60 pp |
| `INCOME_LATE=6,LATE_COVER=1` | 0.596 | +0.85 pp (−0.24..+1.94) | 0.487 | +0.55 pp |
| `PUMP_LOW=600` | 0.588 | +0.10 pp (−1.19..+1.39) | 0.505 | +0.50 pp |
| `CLEAR_HP=8` | 0.592 | +0.45 pp (−1.86..+2.76) | 0.505 | −0.20 pp |

R1 gives the late income the small plus R0 gave it, not resolved on 500 maps, and nothing to the other two. It is not
a louder judge of these flags; what it adds is the pressure under which an economy candidate's cost or gain in the
midgame can show at all, and a ladder that tells the versions apart. The economy candidate's sweep should read the
mechanism measures (income, mines, the walking-caught episodes, the deaths) beside S.

## Verdict and proposal (PV6: the user's decision)

**Decision (2026-11-14, the user's "Да, вместо R0"): adopted as proposed.** PV6 is recorded in `docs/local-screen.md`;
the spec `rival1` (`FieldParams.RIVAL1` = `RIVAL` + `BARRACKS_FORWARD=35`, `BotFactoryTest.rival1IsR0WithTheForwardBarracks`)
is gate G5, `rival` stays R0 for the earlier reports.

**R1 = `rival?BARRACKS_FORWARD=35`**: R0 with its knight barracks on the free site nearest the point 35 % of the way
from its corner to ours, so that its waves come from 954 away (R0 1,209; Gold 984-991).

- **Passed:** the strength (v15 0.587; R0 0.873), the ladder (all four steps off zero; R0 is blind to v11 → v12 and to
  v13 → v14 → v15), legality, and the geography (58 % of the releases from below 1,000; Gold 51-52 %).
- **Missed, narrowly, against v13's arena references:** 3.77 HP a release against the bar's 4, and 7.4 HP over turns
  50-199 against 8; the first wave 8.2 against 7.2. Against v15's own Gold games the arm is within 17 % of the
  uploads 1-2 (4.20, 8.9, 8.0) and at about half of upload 3's strong field (6.79, 13.4, 8.3). No other arm comes
  closer without leaving the bar elsewhere: nearer sites (40-50 %) give upload 3's pressure but a first wave of 11 HP,
  S 0.44 or a rival whose queen walks into our first wave; the second barracks reproduces the geography and none of
  the pressure.
- **Not represented** (to be recorded beside PV3-PV5's lists if adopted): the strong field's pressure (0.74 HP a
  contact turn in upload 3 against the arm's 0.31); the arena's step sizes (the first-wave anchor's gain shows at a
  fifth of its arena size, as in every local opponent); R0's giants in 85 % of the games (unchanged, Gold 17 %); far
  releases (9 % from 1,200 or more against Gold's 21 %).
- **Proposal:** R1 takes R0's place as gate G5 (Δ ≥ −2 pp on the 2000 maps of the block, in process), with a spec
  `rival1` (`FieldParams.RIVAL1` = `RIVAL` + `BARRACKS_FORWARD=35`) added on the decision and `rival` kept as R0 for
  the earlier reports; the alternative is R1 beside R0 as G6, at the cost of one more 2000-map series per candidate.
  R0's saturation (v15 0.873, and the two ladder steps it cannot see) is the case for replacing it.
- **Then:** the economy candidate from the queen's dead turns (the proposal of 2026-11-13), swept against the v15
  mirror, R1, R0 and `field` on the development seeds with the mechanism measures, and screened under P2 with R1 if
  PV6 adopts it.

## What is left open

- 500 maps a series: the ladder's steps carry ±0.03 intervals and the flags' deltas are unresolved; the probe's 200 maps
  (400 games) give the mechanism, with the arena rows at 180 and 90 games of two different fields.
- The bar's references were v13's arena numbers; v15's own were put into the table after the bar was written, and the
  bar's wording stands. The verdict reads both.
- The knights' damage at equal distance follows the opponent's strength (upload 3 against uploads 1-2), which a site
  cannot give; what the strong field's waves do differently (timing, size, the queen's state) is not studied here.
- The arm's giants and the second barracks' training order are R0's and v10's mechanisms; their shares in the arm's
  games (giant 2 trainings a game, median, as R0) were read from `LocalProfile` only.
