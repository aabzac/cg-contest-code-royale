# Study 2026-11-14: the arena replay proxy (`cgCounter`) — our bot live against the recorded Gold opponents

## Why

The next-step study of the same day (`docs/data/study-2026-11-14-next-step/`) found the binding constraint in selection:
P1 cannot resolve steps under M = 2.46, no local gate ranks the five Gold steps, and the panel misjudged exactly the early
defence the arena prices highest (v12: R0 step +0.004, arena +3.48; an HP our queen loses to knights before turn 50 costs
−0.267 rating points at equal opponent rating). It proposed a proxy that measures that HP against the real Gold field
before an upload, validated first on the arena's own steps v11 → v16. The user's "Да, строй прокси" (2026-11-14).

## The proxy

For a recorded Gold game of one of our versions: the map from `MapGen.generate(seed, 4)`, the opponent's two lines every
turn from the record, our seat's two lines from a live bot (any `BotFactory` spec), the state advanced by `Rules.resolve`.
A second simulation in lockstep resolves the record for both seats (the baseline, equal to the replay where `CgValidate`
matched). The opponent's knights chase our queen and its towers fire by the rules, so the HP our queen loses to the field's
waves is reproduced while the opponent's script still does what it did in the record.

- **Divergence** (strict): the first turn on which the opponent's own state differs from the baseline's after the resolve —
  its gold, any of its structures (type, barracks type and training, mine rate, tower HP) — or its warnings differ (an
  unaffordable TRAIN, a BUILD on a site we hold, a barracks that is gone). The opponent's queen position is recorded apart
  (informational): it moves where its script says unless a collision with our units differs.
- **The script** is used up to the turns `CgValidate` matched (as `cgAttribute`); games the referee ended by removing a
  player are left out.
- **Measures per script and bot** (definitions of the ArenaProbe of `docs/data/study-2026-11-09-v13-gold/probes/`, so the
  numbers on our own scripts are the probe's): our queen's HP lost to knights (`kd`: the turn resolved without the enemy
  towers' fire) and to towers (`td`) by phase; the contact turns (an enemy knight within 250 before the turn); the first
  enemy contact and our own towers standing then; our first release; the HP our knights take off the opponent's queen
  (biased: her script does not dodge our new waves; reported, never judged); the divergence turns.

## Corpus

Every game in the main checkout's `replays/arena/v1{1..6}/gold/upload-*/games` (1,384 files; the 34 games v15's upload 3
played after its placement are v15's code too, `cgAttribute` SAME). Folder hashes (sha256 over the sorted file names and
the sha256 of each file):

| folder | games | sha256 |
| --- | --- | --- |
| v11/gold/upload-03 | 90 | `9f3152650bb9e49b1bfd3d5e1ddc69bf104860fb8c463e0de3ae5a7ab2ff450f` |
| v11/gold/upload-04 | 90 | `075967e63af08f1a87bc57bcd73ae70a5d3e52a9f1971024ecc869dd90987c85` |
| v12/gold/upload-01 | 90 | `308bb48b92b4fe24e4845bcfe98c34b2a0438caa64a2f7035ceb21e670d14483` |
| v12/gold/upload-02 | 90 | `519ca58be8d7872dd5127678229591be51fa3004eaa4f4cafb841600cd1f6c32` |
| v12/gold/upload-03 | 90 | `2d5522adf225eeea93f15eb3feb4b82d8812f06639b5c112f50a440c95443ec9` |
| v13/gold/upload-01 | 90 | `d8f353501125d8395a3bea883a3965d5a9c1f23daac610f0be8d79ddfc130fc8` |
| v13/gold/upload-02 | 90 | `f885531aac67078a71dff2a20c7f14d5ce967aae629dfca99f727b9c91922475` |
| v14/gold/upload-01 | 90 | `ae6959690a5cbc401680f1837566226e5f5b05508da0228342b883a9fe40f988` |
| v14/gold/upload-02 | 90 | `f6c9ce1db5b31897a125777c30a6ea477774e2e11e47c018e4ce4b0cdb17e5a1` |
| v15/gold/upload-01 | 90 | `9de4cf15c9291ccdd094f92de293e59cc1242007496f1f57531431573573cb26` |
| v15/gold/upload-02 | 90 | `8fe05f0a1c2ca808110604c3595a50f3f242a9291691fd13675bd69ccc96c4cb` |
| v15/gold/upload-03 | 124 | `6ad3be5529d8b1eca03fab7a6cb3a71ae1eb2a5127d1436d551710d63ef1c477` |
| v16/gold/upload-01 | 90 | `7dc01a121c2239580873fc01d434ab77d99e05460d12b83ee4bb62c627faaaf9` |
| v16/gold/upload-02 | 90 | `f7d8fe52a702b3888c263665aa8e13de74c285bba6e1e849628780f7a6a916f8` |
| v16/gold/upload-03 | 90 | `3b1dc5f02b2c1c490b7f025a86c041bdfd5ed6ff6ca30691b77c918194dc7084` |

The bots: v11, v12, v13, v14, v15 and v16, each on every script. Revision at the start: d145ca7 with the next-step study's
records uncommitted (docs only).

## The bar (written 2026-11-14 before any counterfactual run)

The primary measure is our queen's HP lost to knights on turns 0-49. Paired differences are by script, with a 95 %
interval over scripts (normal, games as the unit).

- **V1 identity.** Every version on its own scripts gives no line that differs from the record on any validated turn (the
  turn-0 build marker excused, as in `Follow`) and never diverges; the HP by turn 50 on v15's and v16's own scripts equals
  the probe's game for game (`replays/study/gold-v16-2026-11-14/probe*/turns.csv`). A failure is a bug and is fixed first.
- **V2 decay.** v11 and v12 on the v15 and v16 scripts: the opponent diverges before turn 50 in under 20 % of the scripts.
  The horizon H is the largest of 50, 75 and 100 for which that share stays under 20 %. The v12 − v11 difference on the
  scripts not diverged by H lies within 1.0 HP of the difference on all scripts.
- **V3 discrimination.** v12 − v11 on turns 0-49 at −2.5 HP or less with the interval below zero, on the v11 and v12 scripts
  and on the v15 and v16 scripts (the arena: the first wave cost 11.4 → 6.9 HP).
- **V4 nulls.** v15 − v14 and v16 − v15 on turns 0-49 within ± 1.0 HP on all scripts (the arena: 8.0-8.3 HP by turn 50 since
  v14).
- **Information only:** the correlation of the five proxy steps (turns 0 to H−1) with the arena performance steps +3.48,
  +1.48, +0.50, −0.26, −0.06; v13 − v12 on turns 50-99 if H ≥ 100 (v13's rule acts after the first-wave window).

**Decision table.** V1-V4 pass: the proxy is valid for turns below H; its use as a P2 check (PV7) is proposed to the user,
and the first candidate judged on it is `KITE_SIM`. V3 or V4 fails, or H < 50: the tool stays as information and
`KITE_SIM` goes to the panel alone. V1 fails: a bug, fixed before anything else.

## Code

- `cr.referee.Counter` (the two lockstep simulations, the divergence check, the probe's measures) and `cr.tools.CgCounter`
  with the Gradle task `cgCounter` (`.ai/project.md`, the commands table); unit tests `cr.referee.CounterTest` (5: the
  recorded bot reproduces its local game on both seats with no divergence and the referee's scores; a waiting bot loses
  more against the same script and the divergence is caught; the turn limit and a missing record; the marker excused;
  the phases).
- The run (2026-11-14, from the worktree root, the main checkout's replays relative; 80 s at 8 threads):
  ```
  R=../../../replays/arena
  ./gradlew -q cgCounter -Pout=../../../replays/study/replay-proxy-2026-11-14/matrix.csv -Pbots=v11,v12,v13,v14,v15,v16 -Pthreads=8 "-Preplays=$R/v11/gold $R/v12/gold $R/v13/gold $R/v14/gold $R/v15/gold $R/v16/gold"
  python -B -I docs/data/study-2026-11-14-replay-proxy/analyze.py > docs/data/study-2026-11-14-replay-proxy/analyze.txt
  ```
  `matrix.csv` (gitignored, `replays/study/replay-proxy-2026-11-14/`, 8,208 rows): sha256 in the table below. 1,384 files:
  1,368 scripts, 16 skipped (the referee removed a player); every script validated to its last turn; 57 scripts end
  before turn 50 (a queen died in the record). The first run stopped on one game whose opponent has no pseudo (the Gold
  boss, 920054964); `CgCounter` names such an opponent by its agent id since, and the matrix is the second run's.

## Results (`analyze.txt`)

**V1 identity: pass.** Each of v11-v16 on its own scripts (175, 268, 179, 178, 302, 266) gives no differing line, no
divergence and no moved opponent queen; the HP by turn 50 equals the probe's in 266 of 266 v16 scripts and 302 of 302 v15
scripts. On their own scripts the versions lose 11.06, 6.92, 7.23, 7.25, 8.15 and 8.15 HP to knights by turn 50 (the
arena's own numbers).

**V2 decay: H = 75, with one sub-bar missed by 0.12 HP.** The opponent diverges before turn 30 / 50 / 75 / 100 in 3.3 /
11.3 / 19.5 / 32.4 % of the v15+v16 scripts for v11 and 0.5 / 8.5 / 16.0 / 29.0 % for v12 (v15 and v16 on the v11+v12
scripts: 9.0 % by 50, 17.6-18.3 % by 75). The versions closer to the record diverge less: v13-v16 on all other scripts
5.4-5.6 % by 50, 10.5-12.5 % by 75, 19.5-25.1 % by 100. The opponent's queen stands elsewhere by turn 50 in 22-45 % (not a
divergence of its script). v12 − v11 on turns 0-49 is −5.53 on all v15+v16 scripts and −4.41 on the 429 not diverged by
75: a gap of +1.12 against the bar's 1.0 (at 50: −4.55 on 480, +0.99; at 30: +0.23). The gap is a selection on the
outcome, not a bias the divergence adds: v11 diverges before 75 where it suffers most (17.2 HP by turn 50 there against
13.2 elsewhere, while v16's record on the same scripts lost 7.5 and 8.3), and the HP summed only over the turns before
each run's own divergence gives −4.50. Read strictly, the bar holds at H = 50; turns 50-74 are context.

**V3 discrimination: pass.** v12 − v11, HP to knights on turns 0-49: −4.63 (−5.57..−3.68) on the v11+v12 scripts, −5.53
(−6.54..−4.52) on the v15+v16 scripts, −5.03 (−5.63..−4.43) on all 1,368 (the arena: 11.4 → 6.9). In every era of scripts
the step lies between −3.9 and −7.4. The step is in turns 25-49 (−4.81; turns 0-24 −0.22); it puts 0.10 more towers up at
the first contact and the contact 1.1 turns later, and gives back +0.64 HP on turns 50-99 (the anchor delays the ladder).

**V4 nulls: pass.** v15 − v14 +0.15 (−0.12..+0.42), v16 − v15 0.00 (−0.00..+0.00) on turns 0-49 (the arena: 8.0-8.3 since
v14). v16's rule acts after turn 50: +0.13 (+0.05..+0.22) on turns 50-99.

**Information.** The five steps on turns 0-49 — −5.03, −0.24, −0.02, +0.15, 0.00 HP — against the arena performance steps
+3.48, +1.48, +0.50, −0.26, −0.06: Pearson −0.92. v13's rule shows where it acts: −2.03 (−2.35..−1.71) on turns 50-99 and
−1.95 contact turns (the arena: the walk-begun HP 9.5 → 3.9). On turns 0-99 (past H; the closer versions diverge in 20-25 %
by 100) the steps are −4.38, −2.27, −0.44, −0.03, +0.14 HP, Pearson −0.99, about −0.67 rating points per HP saved (v12
3.48 / 5.03 on turns 0-49 gives 0.69, v13 1.48 / 2.27 on 0-99 gives 0.65). The paired interval of a step between close
versions is ± 0.1-0.3 HP, against an SE of 1.0 HP per 90-game upload for the arena's own first-wave measure.

**Verdict by the decision table:** V1, V3 and V4 pass and H ≥ 50: the proxy is valid for the turns before H, judged
strictly at H = 50 (all of V2 holds there; 50-74 as context, the robustness gap 0.12 HP over its bar). Its use as a P2
check (PV7) is the user's decision; the first candidate judged on it is `KITE_SIM`. On the five steps it ranks what the
arena ranked, which no local gate did (field Δ −0.24, R0 +0.04, R1 +0.24; `docs/data/study-2026-11-14-next-step/`). What it
cannot judge: the deaths and the economy after turn 100, the giants (first at turn 80-99), the offence (the opponent's
queen follows her record).

| file | sha256 |
| --- | --- |
| `replays/study/replay-proxy-2026-11-14/matrix.csv` (the main checkout) | `76aaa8cc704527ffdda08f7db2692549a96f3dc84e2eb9414afda06bbfb279ef` |
| `replays/study/replay-proxy-2026-11-14/smoke-v16u1.csv` (v16 and v11 on v16 upload 1, the first check) | `bf4052f4e36aa28a08da971362c34508f8dde1e6513ebb30091f8146e9bd6435` |

The whole Java suite after the change: see the DEVLOG entry of 2026-11-14 (the proxy).
