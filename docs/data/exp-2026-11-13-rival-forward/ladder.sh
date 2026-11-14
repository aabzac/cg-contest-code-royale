#!/usr/bin/env bash
# The version ladder v11-v15 against R0 (`rival`) and against the chosen R1 (`rival?$R1`), 2026-11-13: does R1 order the
# versions as the arena did (Gold means 17.08, 20.36, 21.80, 22.61, 22.23)? 500 maps 1 + 397 k, both seats, in process.
# Run from the repository root, nothing else running:
#   R1=<parameter list over rival> OUT=<dir> bash docs/data/exp-2026-11-13-rival-forward/ladder.sh
# Output: $OUT/ladder-<version>-r0.json and -r1-<arm name>.json (',' -> '_', '=' -> '-'), the bench lines appended to
# $OUT/runs.txt; a report that exists is not replayed, so the R0 column is played once for every arm.
set -u
OUT=${OUT:-replays/bench/exp-2026-11-13-rival-forward}
R1=${R1:?the R1 arm, e.g. BARRACKS_SECOND=50}
mkdir -p "$OUT"
for v in v11 v12 v13 v14 v15; do
  for r in rival "rival?$R1"; do
    name="r1-$(echo "$R1" | tr ',=' '_-')"; [ "$r" = rival ] && name=r0
    [ -f "$OUT/ladder-$v-$name.json" ] || ./gradlew -q bench "-Pbot1=$v" "-Pbot2=$r" -Pmaps=500 -Pthreads=8 -PturnMs=50 -PseedBase=1 -PseedStride=397 "-Pout=$OUT/ladder-$v-$name.json" | head -1 | tee -a "$OUT/runs.txt"
  done
done
