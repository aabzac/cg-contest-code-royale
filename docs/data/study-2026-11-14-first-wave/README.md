# Study 2026-11-14: the first wave in v15's and v16's Gold games

## Why and what

- After v16's selection (P1 verdict of 2026-11-14) the user asked for the next step ("Что следующее?") and then for the
  first candidate ("И потом 1й кандидат"); the proposal was a first-wave candidate from a study of the traced games.
- The question: where the 8 HP a game the queen loses to knights before turn 50 go, and what she is doing when the wave
  arrives, beside what the opponents' queens lose to our first wave in the same games.
- No bot code was changed. The inputs are the probe files of the v16 measurement
  (`docs/data/study-2026-11-14-v16-mines/`, its README's table with the sha256 of `replays/study/gold-v16-2026-11-14/probe`
  and `probe-v15`; the probe `docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java`) and the manifests of the six
  uploads: 540 games, v15 270 and v16 270. The opponents' queens are read from the same files (`us = 0` rows).

## Scripts and outputs

- `wave.py` → `wave.txt`: the HP by turn 50 and its shape (section 1), where it goes by the turn's class and the cover
  (2), the state at the first contact (3), the enemy's release and its distance (4), the HP by turn (5), the result (6), by
  the opponents' rating (7), the opponents' queens at our first wave (8). Run from the repository root:
  `python -B -I docs/data/study-2026-11-14-first-wave/wave.py > docs/data/study-2026-11-14-first-wave/wave.txt`.
- `walks.py` → `walks.txt` (section 9): what the queen's command is on the contact turn and on the turns between her first
  tower and the contact, with one tower standing and with two.
- Definitions (both scripts): the first release is the first turn a side's knight barracks trains; the first contact the
  first turn an enemy knight is within 250 of the queen, an episode the contact turns that follow; a turn is "standing" on a
  BUILD of the site she touches, "walking" on a BUILD of a site she does not touch (or a MOVE with no knight within 250),
  "kiting" on a MOVE with a knight within 250; "by turn 50" sums turns 0-49.

## Findings

1. **The size.** Our queen loses 8.1 HP to knights by turn 50 (28 % of the games none, 13 % twenty or more); the
   opponents' queens lose 14.9 in the same games (31 % twenty or more). The games with 0-4 HP by turn 50 are won in 76 %,
   those with 25 or more in 22 %; the lost races lost 13.0 by turn 50 (the won ones 5.2). v15 and v16 are alike (8.1 both).
2. **The timing.** Our first release comes at turn 9 from 1209 away, theirs at 13 from 1014; the first contact at turn 26
   (median), in 95 % of the games by turn 50. The HP by turn peaks at turn 35 (the second wave), 0.9 before turn 25, 3.3 on
   turns 25-34, 3.9 on 35-49; the opponents' peak is turn 27 (our first wave: 9.1 HP on turns 25-34).
3. **The state at the first contact decides the wave.** Kiting at her towers already (312 games, 2.03 towers): 5.6 HP by
   turn 50; walking (162 games, 0.99 towers): 13.7; one tower standing (197 games): 13.0 HP and 50 % won; two (306): 5.7
   and 68 %. The second tower built three or more turns before the contact: 5.6 HP and 69 % won (210 games); three or
   more turns after it: 14.9 and 48 % (75).
4. **What the walk is (section 9).** With one tower at the contact the command on the contact turn is the defence rule's
   walk to a free covered site for the second tower in 153 of 197 games (the site 215 away; 13.6 HP by turn 50), the
   build of that tower in 38 (10.0 HP). On the 7.3 turns between her first tower (turn 14) and the contact (turn 23) she
   tops up that tower on 5.4 turns (74 %) and walks to the second tower's site on 1.5 (21 %); the income is 3 or more in
   98 % of those games (the ladder's income phase is over), the gold 39 (structures cost nothing). With two towers the
   first tower stands at 12.5 and the contact comes at 27: 14 turns, enough for 8.8 top-ups and the second tower (turn
   23). The second tower built after the contact (201 games, 13.1 HP) followed a knight within 250 in 160: it is the
   defence rule's. This is the pattern the study of 2026-11-08 found in v12's races (`docs/data/study-2026-11-08-next-step/`,
   section 8: the contact at 24.5, the tower at 25.2, six top-ups before the walk).
5. **The cover while kiting.** 5.3 of the 8.1 HP are lost under exactly two covering towers at 0.60 HP a turn (8.9 turns
   a game); under one 0.89 a turn (3.1 turns); kiting costs 0.53 a turn, walking 1.20, standing 0.97.
6. **The enemy's release.** A release from under 900 away (205 games): 12.0 HP by turn 50; from 1300 or more (77): 4.5.
   Releases at turns 16-20 (126 games) come from 830 away and cost 11.8 HP with 1.84 towers standing at the contact.
7. **By the opponents' rating** the HP by turn 50 rises from 5.7 (below 17) to 9.7 (22 and up), mostly in the kiting HP
   (3.8 → 6.3); the walking and standing HP stay at 1.0-1.8.
8. **The opponents' queens** meet our first wave standing at a tower in 121 games (15.4 HP), walking in 105 (22.1) and
   kiting in 246 (12.1); they build their first tower at 15 (us 13), the second at 24 (us 24), the first barracks at 12
   (us 8). They do not kite as we do: 1.43 HP a turn standing, 0.89 kiting.

## What follows

- The experiment `docs/data/exp-2026-11-14-first-wave-hold/`: the hold at her tower while a knight is within reach inside
  the first-wave window or with one tower (`WAVE_HOLD`), and the kiting from farther out (`WAVE_KITE`); its README has
  the development sweep and the verdict.
- Finding 4 is the mechanism `WAVE_TOWER_HP` addressed on 2026-11-09 (`docs/data/exp-2026-11-09-meet-waves/`: the partial
  pump of the first tower while a wave is coming; level at 500 and 600, a loss at 400): the second tower moved two turns
  earlier against the contact without a score. A trigger by the knights' distance (the cap only once the wave is within
  800-1000) is the variant not run; its reach is a part of that arm's.
