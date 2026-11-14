# Study 2026-11-14: the next step after v16 — the loss anatomy, five readers, three designs, three refutations

## Question

The user asked for the next step for the bot's strategy ("А выбери следующий шаг для улучшения стратегии бота") after
v16's selection (P1, three Gold placements, mean 21.66) and the refutation of the first-wave hold the same day
(`docs/data/exp-2026-11-14-first-wave-hold/`). No bot code was changed, no game was played and no P2 block was used.

## Method

- A workflow of 12 agents (the session's standing ultracode setting; `workflow.js`, run `wf_99499d3c-342`, 2.8 M subagent
  tokens, 54 minutes): five readers (loss anatomy, economy and offence, experiment history, code, strong players), three
  designers with different lenses (the largest detectable arena gain; the cleanest transferable pass; structural or
  measurement first), one skeptic per primary proposal told to refute it with its own scripts, and a synthesizer. Every
  return value is in `workflow-result.json`; each agent's scripts and outputs are under `agents/<label>/` (the cached
  `.pkl` files were left out; the scripts were run from the session's scratchpad, so their paths point there and to the
  main checkout's `replays/`).
- Data: the ArenaProbe files of the v16 measurement (`docs/data/study-2026-11-14-v16-mines/`, its sha256 table; v16's 270
  and v15's 270 Gold placement games), the arena manifests, the Legend and Gold feature files of the 2026-11-08 study, the
  records. The code reader read commit d145ca7 (clean).
- An independent check of the price the synthesis rests on: `price.py` → `price.txt` (from the repository root,
  `python -B -I docs/data/study-2026-11-14-next-step/price.py`; 534 games after the referee removals).

## Findings

1. **What a flip is worth.** At Gold's scale (2.89) one flipped game moves v16's rating by 0.049 points, so P1's noise
   margin M = 2.46 needs about 50 flips in 270 games (46 % of v16's 109 losses; `agents/losses/cross.txt`).
2. **The losses** (`agents/losses/`): v16 lost 52 deaths and 57 races. The buckets, each worth at most the points shown
   if every game flipped: deaths after an economic blowout 37 (1.8; the income lead reaches 3 at turn 62, at turn 100 it
   is 8.0 against 2.7, and we were ahead on HP at turn 100 in 34 of the 52 deaths; enemy giants in 22); races lost in the
   first 50 turns 33 (1.6; pooled 65 of 108; their wave reaches us at turn 24.4 with 1.36 own towers, in won races at 29.0
   with 1.84); races lost to a late bleed 24 (1.2). Halving every phase's deficit flips about 41 games (2.0 points, the
   deaths optimistic); halving any one phase flips at most 10. Towers barely hurt either queen. Against 22+ we win as
   rated (50 of 125 against 50.0 expected); below 17 we are 9.6 wins short pooled, worth 0.3-0.6 points.
3. **The price of HP** (`agents/designer_struct/hp50.py`, `agents/refute-structural/nat.py`, confirmed by `price.txt`):
   at equal opponent rating, each HP our queen loses to knights before turn 50 costs −0.092 logit (−0.267 rating points
   per HP game-wide, SE 0.037), each HP our knights take off theirs +0.026 (+0.076): defence before turn 50 is worth about
   3.5 times offence. Correlational: early HP also carries opponent strength beyond the rating.
4. **The economy** (`agents/econ_army/`): income 3.05 against 4.87 at turn 100, mines after turn 50 1.82 against 4.50,
   gold 674 against 987; our income falls to 1 or less at some turn from 50 on in 88 % of the games while 2.8 free gold
   sites stand under our towers (`agents/losses/econ.txt`). At equal rating our income at turn 100 does not predict a win
   (z +1.4 over all games, −1.1 in races); the gap sits in the deaths. Races turn on the damage a release does (5.87 HP in
   won races, 3.01 in lost ones), not on the count (8.4 against 8.2).
5. **The history** (`agents/history/transfer.py`): converting each upload's local S into a predicted rating step, the
   transferred set (v03, v05, v08, v12, v13) beat its prediction (+2.81 against +1.37) and the other nine fell short
   (+0.08 against +0.63). v14-v16 predicted +1.65 together and gave +0.18 (z −1.3 by rating SE, −0.75 by placement SD):
   consistent with full transfer too small to resolve. Over the five Gold steps no local gate ranks the arena steps
   (Pearson with performance: field Δ −0.24, R0 Δ +0.04, R1 step +0.24, maps changed −0.49, scale × logit S +0.57); arena
   HP saved, known only after the upload, ranks best (+0.63). A visible step needs S ≈ 0.70 against v16 or about 4.5 HP a
   game saved on the arena (v12's size).
6. **The code** (`agents/code/`): v16 never calls `cr.core.Rules`, which ships in the artifact (16,257 characters);
   `play()` never reads the deadline (8.7 ms at most of 50). After turn 50 BUILD commands under threat cost 1.43 HP a turn
   (the defence rule 1.47), MOVE turns 0.30. Enemy giants (21 % of the games) cost −0.88 ± 0.23 logit at equal rating. The
   `idle = MIN_VALUE` guard still stands but never acted (0 of 395 releases); the 160-gold sync holds 80-159 gold on 51 % of
   the two-barracks turns, and unspent gold is not loss-specific.
7. **The strong players** (`agents/strong/`): the 22+ opponents and Legend place their first knight barracks at 0.336 and
   0.347 of the diagonal (ours 0.228; 61 % and 73 % of their games at 0.30 or more, ours never), build 5.26 mines from turn
   50 against our 1.82, and release twice as many batches after turn 50; per batch our knights hurt as much as theirs.

## The designs and the refutations

All three designers chose the same primary: **move the first knight barracks toward the enemy corner** (`FIRST_FORWARD`,
F = 25-40 % of the diagonal, R1's knob applied to our bot), on a natural experiment of the economy reader (the map decides
the site under our rule, reproduced in 530 of 535 games: +0.35 logit per 100 units nearer, z 3.1; +1.0 to +2.4 points
estimated for F30-F35). The three skeptics, each with their own scripts, refuted it twice and weakened it once:

- the association is carried by the barracks' **lateral offset** from the home-enemy diagonal (−0.459 ± 0.103 logit per
  100; replicated out of sample on v11-v14 games, `agents/refute-big/oos.txt`), a map property that goes with worse
  defence later (HP taken from turn 50 +4.2 per 100), not by how far forward it stands (−0.021 ± 0.148 per 100,
  `agents/refute-structural/nat.txt`; −0.03 ± 0.16, `agents/refute-sure/a4.txt`; +0.055 ± 0.203 per 0.1 of the diagonal,
  `agents/refute-big/mech.txt`); within fwd ≥ 0.19 the slope is +0.05 ± 0.21;
- forward sites raise the HP dealt (+5.5 per 100) and the HP taken over the game (+5.0 per 100) together; the opponents'
  own forward barracks (0.185-0.45) leave our rating-adjusted win rate flat (± 0.04);
- F30 and beyond lie outside every observed game (the nearest observed site 1503 from the enemy corner);
- corrected: about −0.1 to +0.4 points for F30, P(≥ M) under 5-10 %. The local panel would very likely pass it anyway
  (v16 inherits v15's measured weakness to a forward barracks, R1: 0.873 → 0.587), the v10 pattern (R0 +8.4 pp, arena
  −0.08 ± 0.82).

The alternates: `FIRST_WALK` (the same mechanism at a smaller dose), pursuit-aware kiting by a `Rules` rollout
(`KITE_SIM`, +0.65 points inferred, −0.5..+1.3), and the arena replay proxy (below). None of the bot rules on the table is
expected to clear M on its own: the giants' answer is worth 0.24-0.6 (archers did not replicate on 2026-11-06), the late
economy failed five times locally and v16's +0.30 income gave nothing on the arena, the TRAIN_SYNC release 2-4 games of
180.

## Recommendation (the synthesizer's, checked here)

**The next step: an arena replay proxy (`cgCounter`).** Our bot plays live in its seat against the recorded commands of
the real Gold opponents on the same maps: `cr.referee.Follow.follow` already replays both seats exactly through
`Rules.resolve` from `MapGen.generate(seed, 4)` (read here; `CgAttribute` uses it), and the change is to resolve the bot's
command for our seat instead of the record's. The opponents' knights chase our queen and their towers fire by the rules,
so the HP our changed queen loses to the real field's waves is reproduced until the opponent's script diverges; the
recorded HUD holds both players' gold every turn (`CgValidate`), so a divergence (an opponent TRAIN that fails, a BUILD on
a site we now hold, the opponent's gold off the record) is detected strictly. The HP we deal is biased (their queen does
not dodge our new waves) and is reported, never judged. About 1,350 Gold scripts exist for v11-v16 (main checkout).

**Why this before a bot rule.** The binding constraint is selection, not ideas: P1 cannot resolve steps under 2.46, no
local gate ranks the Gold steps, every candidate on the table is expected below M, and the panel has misjudged exactly the
early defence that the arena prices highest (v12: R0 step +0.004, arena +3.48). The proxy measures that quantity — the HP
our queen loses before turn 50-75 to the real field, paired by game — before an upload, at no artifact cost (about 9
hours of work by the designer's estimate).

**Validation bar, written before any run** (the synthesizer's V1-V4):
- V1 identity: each of v11-v16 on its own games reproduces every recorded line, both queens' HP and the opponent's gold
  in every game `cgAttribute` calls SAME; v16 on v16's scripts gives Δ = 0 exactly (otherwise a bug).
- V2 decay: the strict divergence by turn 50 under 20 % of the games for v11 and v12 on v15+v16 scripts (the exposure
  upper bound is 17-18 % by turn 50, 28-34 % by turn 75, 41-45 % by turn 100: `agents/synth/decay.txt`); the horizon H is
  the last of 50/75/100 still under 20 %; the Δ on undiverged games within 1.0 HP of the Δ on all.
- V3 discrimination: v12 − v11, HP lost to knights on turns 0-49, at −2.5 HP or less with the 95 % interval below zero,
  on the v11/v12-era scripts and on the v15/v16 scripts (the arena: 11.4 → 6.9).
- V4 nulls: v15 − v14 and v16 − v15 within ± 1.0 HP on turns 0-49 (the arena: 8.0-8.3 since v14).
- Information only: the correlation of the proxy's steps with the five Gold performance steps.

**Decision table.** V1-V4 pass: the proxy is valid for turns below H; its adoption as a P2 check (PV7) is proposed to the
user, and the first candidate judged on it is `KITE_SIM` (the kiting step chosen by a 3-6-turn `Rules` rollout of the
knights, v08's tower binding kept, the static score as the fallback below 15 ms left; 2.5-4k characters). V3 or V4 fails
or H < 50: the tool stays as information only and the next step is `KITE_SIM` on the panel alone. V1 fails: a bug, fixed
first.

**Limits.** The horizon is the early game (probably turns 0-50 to 0-75): the deaths (the largest bucket, mostly after turn
100), the late economy and the giants (first at turn 80-99) are beyond it. The script is open-loop: an opponent with more
gold than recorded never spends it, which flatters a candidate whose knights kill fewer mines (caught by the gold check).
P(V1-V4 pass) about 55-65 % (inferred; V2 the main risk). No candidate on the table, `KITE_SIM` included, is expected to
clear M alone; the proxy raises the hit rate and the measurability of the next steps, not the rating directly.

## Not the next step, and why (details in `workflow-result.json`, `synth.not_next`)

`FIRST_FORWARD` and `FIRST_WALK` (above); a lateral-only barracks filter (no mechanism; at most 0.4-0.9 points); the late
economy (five local failures, no rating-controlled link to winning); archers or the giant guard (did not replicate,
0.24-0.6 points, beyond the proxy's horizon); the first-wave holds and kites (refuted 2026-11-14); the TRAIN_SYNC release
(2-4 games of 180).

## Open

- Whether the user wants the proxy at all, and later whether it joins P2 as PV7 (policy decisions).
- v16's late bleed in lost races is larger than v15's (17.4 against 12.4 HP from turn 50; against 20-22 the gap opens at
  turn 89 against 27; `agents/losses/latebleed.txt`) — the measurement of 2026-11-14 found the same rise inside its
  intervals; beyond the proxy's horizon.
- The economy collapse after turn 100 in 88 % of the games with covered free gold sites standing: no rating-controlled
  link found; not a candidate here.
