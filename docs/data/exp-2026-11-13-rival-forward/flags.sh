#!/usr/bin/env bash
# The level flags over v15 against the chosen R1 (2026-11-13): does the new rival tell apart what the mirror called level?
# `current` at its defaults (= v15, MainBotTest.withDefaultsCurrentPlaysAsV15) is the control; each arm and the control
# play `rival?$R1` on 500 maps 1 + 397 k, both seats; bench_pair.py common pairs each arm with the control by map.
# Run from the repository root, nothing else running:
#   R1=<parameter list over rival> OUT=<dir> bash docs/data/exp-2026-11-13-rival-forward/flags.sh
# Output: $OUT/flags-control.json, $OUT/flags-<arm>.json, the bench lines in $OUT/runs.txt, the pairs in $OUT/flags.txt.
set -u
OUT=${OUT:-replays/bench/exp-2026-11-13-rival-forward}
R1=${R1:?the R1 arm, e.g. BARRACKS_SECOND=50}
mkdir -p "$OUT"
b() { [ -f "$OUT/$1.json" ] || ./gradlew -q bench "-Pbot1=$2" "-Pbot2=rival?$R1" -Pmaps=500 -Pthreads=8 -PturnMs=50 -PseedBase=1 -PseedStride=397 "-Pout=$OUT/$1.json" | head -1 | tee -a "$OUT/runs.txt"; }
b flags-control current
for arm in "INCOME_LATE=4,LATE_COVER=1" "INCOME_LATE=6,LATE_COVER=1" "PUMP_LOW=600" "CLEAR_HP=8"; do
  name=$(echo "$arm" | tr ',=' '_-')
  b "flags-$name" "current?$arm"
  { echo "### current?$arm against rival?$R1, paired with the control"; python -B -I tools/bench_pair.py common "$OUT/flags-$name.json" "$OUT/flags-control.json"; } | tee -a "$OUT/flags.txt"
done
