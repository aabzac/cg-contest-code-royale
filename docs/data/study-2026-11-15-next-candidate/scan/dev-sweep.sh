#!/usr/bin/env bash
# The orchestrator's pilot sweep (2026-11-15, choosing the next candidate): arms of `current` (v17's defaults plus the
# arm) against v17 (direct), rival1 and field on the development seeds 1 + 397 k, k < 500, both seats, with v17's own
# series as the controls; tools/bench_pair.py judges each pair. Run from the worktree root with nothing else running:
#   OUT=<dir> bash dev-sweep.sh ARM [ARM ...]
set -u
OUT=${OUT:?}
BOT=${BOT:-current}
CTRL=${CTRL:-v17}
mkdir -p "$OUT"
S="-Pmaps=500 -Pthreads=8 -PturnMs=50 -PseedBase=1 -PseedStride=397"
bench() { [ -f "$OUT/$3.json" ] || ./gradlew -q bench "-Pbot1=$1" "-Pbot2=$2" $S "-Pout=$OUT/$3.json" | head -1 | tee -a "$OUT/runs.txt"; }
for opp in $CTRL rival1 field; do bench $CTRL "$opp" "ctrl-$opp"; done
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  for opp in $CTRL rival1 field; do bench "$BOT?$arm" "$opp" "$name-$opp"; done
  {
    echo "### $BOT?$arm (control $CTRL)"
    python -B -I tools/bench_pair.py direct "$OUT/$name-$CTRL.json" --mirror "$OUT/ctrl-$CTRL.json" --min-lower 0.5 | grep -v "^   \|changed maps \[" | sed 's/^/direct: /'
    for opp in rival1 field; do
      python -B -I tools/bench_pair.py common "$OUT/$name-$opp.json" "$OUT/ctrl-$opp.json" --min-delta -0.01 | grep "delta\|failures\|gate G0\|invalid\|Invalid" | sed "s/^/vs $opp: /"
    done
  } | tee -a "$OUT/sweep.txt"
done
