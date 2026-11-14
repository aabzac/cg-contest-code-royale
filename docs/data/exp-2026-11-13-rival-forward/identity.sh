#!/usr/bin/env bash
# The rival R1 (2026-11-13): do `field` and `rival` play the same games after the new knobs (BARRACKS_FORWARD,
# BARRACKS_SECOND, both 0 by default)? v15 against each on the development seeds 1 + 397 k, k < 500, both seats, before
# the change (identity-*-before.json, played at commit edb3fd9 before any edit) and after; same_games.py compares the
# winner, the turns and the score of every game. Run from the repository root:
#   bash docs/data/exp-2026-11-13-rival-forward/identity.sh
set -u
OUT=${OUT:-replays/bench/exp-2026-11-13-rival-forward}
mkdir -p "$OUT"
for opp in rival field; do
  ./gradlew -q bench -Pbot1=v15 "-Pbot2=$opp" -Pmaps=500 -Pthreads=8 -PturnMs=50 -PseedBase=1 -PseedStride=397 "-Pout=$OUT/identity-$opp-after.json" | head -1
done
python -B -I docs/data/exp-2026-11-05-late-hold/same_games.py "$OUT/identity-rival-before.json" "$OUT/identity-rival-after.json" "$OUT/identity-field-before.json" "$OUT/identity-field-after.json"
