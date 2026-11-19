# Study 2026-11-19: the next candidate after v23

## Question

The user asked for the next candidate on top of v23 ("Да, выбирай", 2026-11-19), after v23's three Gold placements
(24.31, 23.14, 25.51; mean 24.32 against v22's 24.00; P1 kept it, no gain shown; v23 printed v21's commands in 266 of
its 270 games: `docs/data/exp-2026-11-19-retire-archers/`, On the arena). No P2 block was used. v23's own 268 Gold
scripts (G6's set for the next candidate) were read by no candidate arm. The bot's code in the commit is unchanged: the
pilot's flags live in `pilot.patch`.

## Method

- **Where the play loses** (the v23 round's `arena.txt`, section 3): the games with an enemy giant barracks are a third
  of the play's games and its weakest class (v23 won 49.5 % of 95 with 35.8 % deaths; without a giant barracks 68.6 %
  of 175 with 6.9 %); over the play's 637 games the giant class holds 53 of the 81 deaths.
- **What the giants take** (`bust.py` → `bust.txt`): every own tower lost to a giant in v20's, v21's and v23's Gold
  games (1,140; v22, with its archers, left out), with the study probe's rows of the 12 turns before the fall: the
  queen's distance to the tower, whether she topped it up, the enemy knights near her.
- **The pilot** (`sweep.sh`, run by `round2.sh` to `round6.sh` after the first round; `tables.py` → `sweep.txt`): flags
  and parameters of `cr.bot.current` (the new flags in `pilot.patch`,
  all off: `current` with no flag plays as v23; the no-op arm `GIANT_LEAD=150` changed 0 of 500 maps against v23 and
  no game against any opponent), each arm against v23 (direct, with v23's mirror as the check) and the opponents named,
  500 development maps a set (`1 + 397 k`, both seats), paired with v23's series by `tools/bench_pair.py`. Slow turns
  of the 8-thread runs are not judged (a pilot, not a gate). The opponents are the panel's `rival1` and the study
  opponents of the earlier rounds: the flood opponent and the giant users `gboom`, `gboom4` and `gboomR` (a mechanism's
  instruments: `gboom` and `gboomR` misread the arena on the archers, so they do not size a giant answer).
- **The local probe** (`docs/data/study-2026-11-18-after-v21/probe.sh` and `oppprofile.py` → `guard-profile.txt`): v23
  and an arm against `gboom4` on 200 development maps, both seats, traced as the arena games are.
- **The worst turn** (`legscan.sh`): `cr.tools.LegScan`'s longest `play()` after turn 0, 60 maps against the flood
  opponent at 2 threads.
- **The replay proxy** (`proxy.sh` → `proxy-table.txt`): the arms beside v23 on the 2,245 third-party scripts of
  v11-v19's Gold games; v20's, v21's and v23's own scripts are not read.

## Findings

1. **What the giants take, and where the queen is** (`bust.txt`; 1,140 own towers lost to giants in 318 games with an
   enemy giant barracks, 3.58 a game). In the 12 turns before a fall:
   - **pumped** (she topped the tower up on 3 or more turns) 240 (21 %): one giant on the board at the fall in 80 %;
     in the samples read she left it when knights came within 250 (the kiting); by the rules the touch rule's top-ups
     stop at `TOWER_HP` (700), and `DEAD_MINE` may send her to a mine from there;
   - **free** (on 4 or more turns within 300 of it with no enemy knight within 250 of her) 304 (27 %, 0.96 a game):
     one giant in 88 %; on those turns she was topping up another own tower she touched (42 %; that tower at 700 HP or
     more in 52 % of them), walking to a tower (19 %) or a mine (9 %), and on 43 % of the turns an enemy knight stood
     within 500 of her (`LADDER_CLEAR`'s hold);
   - **threat** (an enemy knight within 250 of her on 8 or more of the 12 turns) 311 (27 %);
   - the rest 285 (25 %).
   By the rules a top-up (+100) outpaces one giant (−80 and the melt's −4): a queen who stays tops the tower up for good.
   The games with more towers lost in the free class are lost more often (none 59.4 % won, one 55.9 %, two 53.3 %,
   three or more 37.0 %), which is what made the guard worth a pilot.
2. **The guard loses, and the more it acts the more it loses** (`sweep.txt`, set 1). `GIANT_GUARD=R`: with no
   enemy knight within 250 of her, the own tower an enemy giant walks to and touches or will touch within `GIANT_LEAD`
   (within R of her, outside every enemy tower's range, no knight within 250 of it) gets her: she walks to it and tops
   it up to 800, before the touch rule, the errands and `LADDER_CLEAR`'s hold. The difference from v23's score in pp:

   | arm | `gboomR` | `gboom` | `gboom4` | `rival1` | mirror, flood |
   | --- | --- | --- | --- | --- | --- |
   | within 300, the giant touching (`GIANT_GUARD=300,GIANT_LEAD=0`) | +0.10 (−1.68..+1.88) | −1.90 (−3.81..+0.01) | −4.85 (−7.28..−2.42) | −0.65 (−2.20..+0.90) | no game changed |
   | within 500, 100 ahead (`GIANT_GUARD=500`) | −1.25 (−3.37..+0.87) | −5.35 (−7.68..−3.02) | −11.05 (−13.90..−8.20) | −2.00 (−4.02..+0.02) | no game changed |
   | within 800, 100 ahead (`GIANT_GUARD=800`) | −1.75 (−3.98..+0.48) | −6.65 (−9.02..−4.28) | −11.85 (−14.66..−9.04) | −2.80 (−4.91..−0.69) | no game changed |
   | within 500, 300 ahead (`GIANT_GUARD=500,GIANT_LEAD=300`) | −7.00 (−9.42..−4.58) | −10.40 (−13.05..−7.75) | −18.40 (−21.51..−15.29) | −4.95 (−7.12..−2.78) | no game changed |

   v23 scores 0.668 against `gboomR`, 0.692 against `gboom`, 0.745 against `gboom4`, 0.805 against `rival1`. The tower a
   giant walks to is the one nearest it, the front one, and the knights come the same way.
3. **Why** (`guard-profile.txt`: v23 and `GIANT_GUARD=500` against `gboom4`, 400 probe games each). The guard does save
   towers: 6.47 → 5.22 own towers lost to giants a giant game, the first one 52 turns after the first giant's training
   instead of 37 (medians). It pays with the queen's time and her safety: our income at turn 150 3.8 → 2.6, our knight
   releases 9.7 → 8.7, the HP lost to knights on turns 150-249 18.4 → 24.6, deaths 23.2 % → 31.2 %, kills 43.0 % →
   36.2 %, won 0.736 → 0.639. Pinned at one tower for a giant's life (about 40 turns: a tower's 4-5 a turn against its
   200 HP), she buys back fewer towers than she would have rebuilt in that time, at the front where the waves arrive.
4. **The guard in place of dead top-ups only is nearly free and nearly empty** (`GIANT_GUARD=500,GIANT_DEAD=1,
   GIANT_CLEAR=500`: only when the turn's command is a top-up of an own tower at `TOWER_HP` or more, touched or the idle
   walk's, and no enemy knight within 500 of her): `gboomR` +0.60 pp (+0.12..+1.08), `gboom` +0.20, `gboom4` 0.00,
   `rival1` +0.10, no map of the mirror changed; on the proxy 41 of the 2,245 scripts change, the queen's HP at their
   end +0.27 ± 1.23, deaths 40 and 40. What the active forms lost was the queen's time and place, not the top-up.
5. **A wider kiting rollout on a shorter horizon** (`sweep.txt`; set 1, the difference from v23's score
   in pp; the kiting acts in almost every game, so 495-499 of the mirror's 500 maps change and its interval is wide):

   | arm | S against v23 | `rival1` | flood | `gboomR` | `field` |
   | --- | --- | --- | --- | --- | --- |
   | 16 headings (`KITE_SIM_TOP=16`) | 0.5095 (0.481..0.538) | +0.65 | +2.65 | +1.35 | +0.25 |
   | 16, at most 8 with more than 12 creeps in the plan (`…,KITE_SIM_UNITS=12`) | 0.5095 (0.481..0.538) | +0.65 | +2.65 | +1.25 | +0.25 |
   | 16, at most 8 with more than 8 (`…,KITE_SIM_UNITS=8`) | 0.5025 (0.474..0.531) | −0.15 | +2.50 | +1.55 | +0.25 |
   | 24, at most 8 with more than 8 (`KITE_SIM_TOP=24,KITE_SIM_UNITS=8`) | 0.4770 (0.448..0.506) | −0.75 | +2.15 | +0.65 | +0.10 |
   | the 2-turn rollout (`KITE_SIM=2`) | 0.5075 (0.478..0.537) | −1.05 | −0.50 | +1.25 | - |
   | 2 turns, 16 headings (`KITE_SIM=2,KITE_SIM_TOP=16`) | 0.5185 (0.489..0.548) | 0.00 | +1.40 | +2.10 | - |
   | **2 turns, all 24 headings (`KITE_SIM=2,KITE_SIM_TOP=24`)** | **0.5220 (0.492..0.552)** | **+2.05** | **+3.20 (+0.64..+5.76)** | **+1.60** | - |
   | 16 headings, the tower's pull halved (`KITE_SIM_TOP=16,KITE_PULL=50`) | 0.5145 (0.485..0.544) | +2.20 | +2.65 | −0.55 | - |
   | 2 turns, all 24, an HP lost weighed 200 (`KITE_SIM=2,KITE_SIM_TOP=24,KITE_SIM_W=200`) | 0.5400 (0.511..0.569) | +1.10 | +3.40 | +1.35 | - |
   | the 1-turn rollout over all 24 (`KITE_SIM=1,KITE_SIM_TOP=24`) | 0.5280 (0.499..0.557) | +2.20 | +3.10 | +1.90 | - |

   v23 scores 0.805 against `rival1`, 0.798 against the flood opponent, 0.668 against `gboomR` and 0.996 against `field`
   (which no longer tells kiting arms apart). The 500-map intervals of the other opponents are about ± 2.7 pp.
6. **The replay proxy tells the kiting arms apart** (`proxy-table.txt`, `proxy-table-3.txt`; 2,245 third-party scripts,
   each arm less v23 by script; HP to knights on turns 0-49 is G6's measure, the queen's HP at the script's end and
   the deaths are read on the changed scripts, about 90 % of them):

   | arm | HP to knights, turns 0-49 | the queen's HP at the script's end | deaths (v23: 40) |
   | --- | --- | --- | --- |
   | `KITE_SIM=2` | −0.30 ± 0.11 | +0.28 ± 0.42 | 44 |
   | `KITE_SIM_TOP=16` | −0.37 ± 0.10 | +0.51 ± 0.47 | 47 |
   | `KITE_SIM_TOP=16,KITE_SIM_UNITS=12` | −0.35 ± 0.10 | +0.53 ± 0.47 | 47 |
   | `KITE_SIM_TOP=16,KITE_SIM_UNITS=8` | −0.30 ± 0.09 | +0.58 ± 0.47 | 44 |
   | `KITE_SIM_TOP=16,KITE_PULL=50` | −0.52 ± 0.11 | +0.90 ± 0.43 | 38 |
   | `KITE_SIM=2,KITE_SIM_TOP=16` | −0.66 ± 0.11 | +1.15 ± 0.39 | 32 |
   | **`KITE_SIM=2,KITE_SIM_TOP=24`** | **−0.83 ± 0.11** | **+1.13 ± 0.41** | **28** |
   | `KITE_SIM=2,KITE_SIM_TOP=24,KITE_SIM_W=200` | −0.85 ± 0.12 | +1.21 ± 0.43 | 31 |
   | `KITE_SIM=1,KITE_SIM_TOP=24` | −0.55 ± 0.13 | +0.44 ± 0.46 | 46 |

   (`proxy-table-5.txt` holds the last two.) The two levers add: the shorter horizon alone saves 0.30 HP, the wider fan
   alone 0.37, both 0.66 with 16 headings and 0.83 with all 24; a one-turn rollout over the whole fan saves less and
   dies more, and doubling the weight of an HP lost in the plan changes nothing that the proxy resolves. The leader also loses less to knights on turns 50-99 (−0.10 ± 0.13) and from turn 100 on
   (−0.14 ± 0.35); its deaths are 16 scripts where only it dies against 28 where only v23 does. The proxy scan of
   2026-11-15 on v17's base had read `KITE_SIM=2` at −0.34 and `KITE_SIM_TOP=24` at −0.55
   (`docs/data/study-2026-11-15-next-candidate/scan/proxy-scan.txt`).
7. **The work of a kiting turn** (`legscan.txt`; the rollouts are `Rules` turns, which `queenStep` does not count). A
   kiting turn plays out the headings kept and standing still for `KITE_SIM` turns each: v23 9 × 3 = 27 `Rules` turns,
   `KITE_SIM=2,KITE_SIM_TOP=24` at most 25 × 2 = 50 (1.85 ×), `KITE_SIM_TOP=16` 17 × 3 = 51, `KITE_SIM=2,KITE_SIM_TOP=16`
   34. The longest `play()` of a game against the flood opponent (120 games, 2 threads): its median 1.9 ms for v23, 2.9
   for the leader, 3.8 for `KITE_SIM_TOP=16`; the maxima (v23 20.8, the leader 24.0, `KITE_SIM=2,KITE_SIM_TOP=16`
   37.5 ms with less work) are the scheduler's noise that `.ai/project.md` warns of for LegScan's maximum. `kiteSim`
   falls back to the static step with under 15 ms left of the turn, unchanged.
8. **Set 2 repeats set 1 for the leading kiting arms** (`sweep.txt`, both sets pooled by `tables.py`: the mean of the
   two sets' differences in pp, the mirror's as S less 0.5, with its 95 % interval):

   | arm | mirror | `rival1` | flood | `gboomR` |
   | --- | --- | --- | --- | --- |
   | **`KITE_SIM=2,KITE_SIM_TOP=24`** | **+3.73 (+1.66..+5.79); 0.5220, 0.5525** | **+1.73 (−0.22..+3.67); +2.05, +1.40** | **+3.12 (+1.30..+4.95); +3.20, +3.05** | **+0.25 (−1.89..+2.39); +1.60, −1.10** |
   | `KITE_SIM=2,KITE_SIM_TOP=16` | +3.80 (+1.74..+5.86); 0.5185, 0.5575 | −0.10 (−2.08..+1.88) | +2.45 (+0.57..+4.33) | +0.68 (−1.51..+2.86) |
   | `KITE_SIM_TOP=16,KITE_PULL=50` | +2.67 (+0.62..+4.73) | +1.68 (−0.17..+3.52) | +1.90 (+0.00..+3.80) | +0.08 (−2.05..+2.20) |
   | `KITE_SIM_TOP=16` | +1.37 (−0.63..+3.38) | +0.43 (−1.47..+2.32) | +2.62 (+0.77..+4.48) | +0.33 (−1.77..+2.42) |

   The local panel and the proxy rank the arms alike: the shorter horizon with the whole fan is first or level with the
   first in every column (against `rival1`, G5's opponent, +1.73 beside the halved pull's +1.68; against the flood
   opponent the largest), and on the proxy it saves the most (finding 6).
9. **The one-turn rollout over the whole fan is level with the leader locally, not on the proxy** (`round6.sh`;
   `KITE_SIM=1,KITE_SIM_TOP=24`, about v23's work a kiting turn): over both sets the mirror +4.28 (+2.25..+6.30; 0.5280
   and 0.5575), `rival1` +1.80 (−0.03..+3.63), the flood +3.10 (+1.32..+4.88), `gboomR` +0.65; on set 1 `gboom` +2.35,
   `gboom4` +0.65, `field` +0.25. The leader on set 1 against the same three: `gboom` +3.00 (+0.12..+5.88), `gboom4`
   +1.75 (−1.20..+4.70), `field` +0.15 (`dev-1/sweep-extra.txt` in the raw data). No kiting arm is below v23 against any
   giant user over the sets run. The 500-map sets cannot tell the two apart (each interval about ± 2 pp); the proxy can,
   on G6's measure (−0.55 ± 0.13 against −0.83 ± 0.11 HP on turns 0-49) and on the deaths (46 and 28 against v23's 40).

## The choice

**The next candidate: the kiting rollout on two turns over the whole fan (`KITE_SIM=2,KITE_SIM_TOP=24`).**

- **The rule.** v17's kiting step chosen by a rollout through `Rules`, with two of its parameters changed: every heading
  that passes v08's binding on the predicted first step (at most 24, against the 8 best by v08's static score) and
  standing still are played out for two turns (against three), the knights moving and the towers firing; the best
  end by v17's score (the distance to the nearest knight less the tower's pull, less 100 an HP lost) is the step. The
  trigger (an enemy knight within 250), the binding, the margin of 5 over standing and the fallback with under 15 ms
  left are v17's. No new code: both are parameters of `cr.bot.current.Params` since v17.
- **Why this one.** It is the kiting family that carried to the arena before (v17's rollout: −1.12 HP on turns 0-49 on
  the proxy, +1.0 ± 0.59 and +1.39 rating points on the arena, about the proxy's rate), and it reads better than v17's
  default on every instrument at once: −0.83 ± 0.11 HP on turns 0-49 on the third-party scripts (G6's measure; 7.5 SE),
  +1.13 HP at the scripts' end, deaths 28 against 40; locally +3.73 pp in the mirror over two sets, +1.73 against
  `rival1`, +3.12 against the flood opponent, level or above against the three giant boomers and `field`. The giant
  guard, the line the arena's losses point at, lost in every active form (findings 2 and 3).
- **Its price.** The work of a kiting turn: at most 50 `Rules` turns against v23's 27 (1.85 ×); the median of a game's
  worst turn 2.9 ms against 1.9 (finding 7). `KITE_SIM=1,KITE_SIM_TOP=24` is the fallback with v23's work if the
  experiment's time checks fail (finding 9).
- **The way.** An experiment through P2 as a strategy change (it changes almost every map): the screen on PV3 block 18
  (`docs/data/seed-ledger.json`), G0-G6; one arm on the block, so the screen is the evaluation; G6 on v23's own 268
  Gold scripts (G6's limit +0.5 HP; the pilot expects about −0.8); G0 with the quiet repeats at 2 threads, and the
  artifact's `procCheck` with its longest later turn read beside v23's 9.1 ms. Then the user's decisions on the freeze
  (v24) and the uploads.
- **Expected** (inferred). By the Gold steps' rate of PV7 (about 0.67 rating points an HP saved on turns 0-99), the
  proxy's −0.83 HP on turns 0-49 and about −0.10 more on turns 50-99 are about +0.6 points; v18's tempo lever carried at a third of its rate, v17's kiting
  step at the full rate, so +0.3..+0.6 points. Three placements cannot resolve that (M 2.46); the proxy's forward check
  on the candidate's own games can, as it did for v17.

## Not the next step, and why

- **The giant guard** (`GIANT_GUARD`, findings 1-3): the queen spends a giant's life at the tower it breaks, at the
  front where the waves come, and loses the income and the safety she would have had; −1.9 to −18.4 pp against the
  giant users in every active form, and the more it acts the more it loses. The arena's opportunity was real (0.96
  towers a game lost with her near and free), but the trade is not.
- **The guard in place of dead top-ups only** (finding 4): +0.60 pp against `gboomR`, nothing elsewhere, 41 of 2,245
  proxy scripts changed; too little to lead, a rider at most.
- **The crowd bound on the fan** (`KITE_SIM_UNITS`, findings 5 and 7): at 12 it seldom acts (the same scores in the mirror
  and against three of the four opponents, the proxy within 0.02 HP), at 8 it gives back a fifth of the 16-heading fan's saving (−0.30 against −0.37 HP; the mirror 0.5025
  against 0.5095), and the leader's shorter horizon pays for its wider fan anyway.
- **The 16-heading fan on three turns** (`KITE_SIM_TOP=16`, the candidate on record since 2026-11-17): the same
  direction, under half the saving (−0.37 HP against −0.83) for the same work as the leader; `KITE_SIM_TOP=24` on
  three turns with the crowd bound reads 0.4770 in the mirror (0.448..0.506).
- **The halved tower pull and the doubled HP weight**: the pull (`KITE_PULL=50`) saves less on the proxy (−0.52) and
  takes the contact turns' cover from 99.97 % to 99.82 %; the weight (`KITE_SIM_W=200`) is level with the leader on
  the proxy and locally, one parameter more for nothing resolved.

## Limits and open questions

- A pilot: 500 development maps an arm and set, two sets for the leading arms, no fresh block. The kiting arms change
  95-99 % of the maps and about 94 % of the proxy's scripts, so the mirror's interval on a set is about ± 3 pp.
- The proxy's deaths and end HP for a kiting change are a chaotic exchange (the leader's 28 deaths against 40 are 16
  scripts where only it dies against 28 where only v23 does, p about 0.1); its HP on turns 0-49 is the measure PV7
  validated. Like every proxy reading, it holds the recorded opponents' answers fixed.
- LegScan's longest turn is scheduler noise at this size; the work count is exact for the rollouts, not for the turn,
  and the CG machine's speed is unknown. The experiment reads the time again on the artifact.
- The giant users are mechanism instruments; the guard's refutation rests on them and the local probe, not on the
  arena. Every active form lost against all three and against `rival1` (finding 2), so the direction is unlikely to
  turn in Gold, but its size there is unmeasured.
- Nothing here acts on the economy's gap to the top of Legend (the opponents in the giant games mine about twice our
  gold: the v23 round's `arena.txt`, section 3) or on the lost races without giants.

## Files

`bust.py` → `bust.txt` (the towers lost to giants in the play's Gold games); `sweep.sh` (one set, one control,
`tools/bench_pair.py`), run directly for the first round and by `round2.sh` … `round6.sh` after it; `tables.py` →
`sweep.txt` (every arm on both sets, pooled where run twice); the probe (`docs/data/study-2026-11-18-after-v21/probe.sh`,
`oppprofile.py`) → `guard-profile.txt`; `legscan.sh`, `legscan_table.py` → `legscan.txt`; `proxy.sh` →
`proxy-table.txt` (round 2), `proxy-table-3.txt`, `proxy-table-5.txt`; `pilot.patch` (sha256 `6aa3b1b9…`: the pilot
flags `GIANT_GUARD`, `GIANT_LEAD`, `GIANT_CLEAR`, `GIANT_DEAD` and `KITE_SIM_UNITS`, all off by default; `git apply` on
a7dec08; the leader needs none of them).

Raw data (gitignored; copied to the main checkout): `replays/bench/study-2026-11-19-after-v23/` (`dev-1`, `dev-2`: the
bench reports, `runs.txt`, `sweep.txt`, `sweep-extra.txt`; `probe/`: the two local probes; `legscan/`: the LegScan
summaries and games csv; `logs/`: the rounds' console output) and `replays/study/after-v23-2026-11-19/` (the proxy's
csv files and logs: `proxy-dev.csv` round 2, sha256 `325c0a3f…`; `proxy-dev-3.csv` `66e9aaed…`; `proxy-dev-5.csv`
`04ca96ee…`).
