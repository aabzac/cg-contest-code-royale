#!/usr/bin/env bash
# The experiment's time bar: the artifact of the candidate's parameters (./gradlew procCheck builds it with -Pparams and
# plays it as a process, the CG limits 1000/50 ms by the line's arrival) on 30 maps, both seats, against v01 (seeds from
# 5000), boss (6000) and rival1 (7000), as the retire-archers experiment checked its artifact. The bar, set before the
# run: no timeout and the longest later turn under 25 ms against each. Run from the worktree root with nothing else
# running:
#   [PARAMS=KITE_SIM=2,KITE_SIM_TOP=24] [OUT=<dir>] bash docs/data/exp-2026-11-19-kite-fan/time.sh
set -u
PARAMS=${PARAMS:-KITE_SIM=2,KITE_SIM_TOP=24}
OUT=${OUT:-replays/bench/exp-2026-11-19-kite-fan/time}
mkdir -p "$OUT"
tag=$(echo "$PARAMS" | tr ',=' '_-')
for pair in v01:5000 boss:6000 rival1:7000; do
  opp=${pair%%:*}; base=${pair#*:}
  log="$OUT/$tag-$opp.txt"
  [ -f "$log" ] && continue
  start=$(date +%s)
  ./gradlew -q procCheck "-Pparams=$PARAMS" "-Popp=$opp" -Pgames=30 "-PseedBase=$base" > "$log" 2>&1
  echo "$PARAMS against $opp from $base: exit $?, $(( $(date +%s) - start )) s" | tee -a "$OUT/runs.txt"
done
