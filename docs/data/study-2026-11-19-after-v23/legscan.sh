#!/usr/bin/env bash
# The worst turn of the kiting arms: cr.tools.LegScan's longest play() after turn 0 for `current` at v23's defaults and
# each arm, against the flood opponent (the most knights of the local panel, so the most crowded kiting turns), MAPS maps
# from seed BASE (seeds BASE + k, both seats), at 2 threads with nothing else running (the 8-thread maximum is noise:
# the same code read 1.9 and 39 ms). Run from the worktree root:
#   OUT=<dir> [MAPS=60] [BASE=1] bash docs/data/study-2026-11-19-after-v23/legscan.sh LABEL=SPEC [LABEL=SPEC ...]
# A label whose summary exists is not replayed.
set -u
OUT=${OUT:?}
MAPS=${MAPS:-60}
BASE=${BASE:-1}
OPP=${OPP:-"rival1?GIANTS=0,TOWERS=2,INCOME=15"}
mkdir -p "$OUT"
for arg in "$@"; do
  label=${arg%%=*}; spec=${arg#*=}
  [ -d "$OUT/$label" ] && ls "$OUT/$label"/*-summary.txt > /dev/null 2>&1 && continue
  start=$(date +%s)
  ./gradlew -q legScan "-Pbot=$spec" "-Popp=$OPP" "-Pmaps=$MAPS" "-PseedBase=$BASE" -Pthreads=2 "-Pout=$OUT/$label" > "$OUT/$label.log" 2>&1
  echo "$label: $spec vs $OPP, $MAPS maps from $BASE, exit $?, $(( $(date +%s) - start )) s; $(grep 'max play()' "$OUT/$label.log" | head -1)" | tee -a "$OUT/runs.txt"
done
