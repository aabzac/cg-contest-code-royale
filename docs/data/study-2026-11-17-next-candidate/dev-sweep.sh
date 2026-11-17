#!/usr/bin/env bash
# The pilot sweep of the study of 2026-11-17 (choosing the next candidate after v19; the script of the study of
# 2026-11-16 with v19 as the control): arms of `current` (v19's defaults
# plus the arm) against the control (direct) and the common opponents on the development seeds 1 + 397 k, k < 500, both
# seats, with the control's own series as the controls; tools/bench_pair.py judges each pair. A pilot, not a gate: the
# slow turns of a run beside other work are not judged. Run from the worktree root with no other games running:
#   OUT=<dir> [OPPS="rival1 field"] [CTRL=v19] [BOT=current] [BASE=1] bash dev-sweep.sh ARM [ARM ...]
# BASE: the development seed set (seeds BASE + 397 k; one OUT a set).
set -u
OUT=${OUT:?}
BOT=${BOT:-current}
CTRL=${CTRL:-v19}
OPPS=${OPPS:-rival1}
MAPS=${MAPS:-500}
BASE=${BASE:-1}
mkdir -p "$OUT"
S="-Pmaps=$MAPS -Pthreads=8 -PturnMs=50 -PseedBase=$BASE -PseedStride=397"
bench() { [ -f "$OUT/$3.json" ] || ./gradlew -q bench "-Pbot1=$1" "-Pbot2=$2" $S "-Pout=$OUT/$3.json" | head -1 | tee -a "$OUT/runs.txt"; }
for opp in $CTRL $OPPS; do bench $CTRL "$opp" "ctrl-$opp"; done
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  for opp in $CTRL $OPPS; do bench "$BOT?$arm" "$opp" "$name-$opp"; done
  {
    echo "### $BOT?$arm (control $CTRL)"
    python -B -I tools/bench_pair.py direct "$OUT/$name-$CTRL.json" --mirror "$OUT/ctrl-$CTRL.json" --min-lower 0.5 | grep -v "^   \|changed maps \[" | sed 's/^/direct: /'
    for opp in $OPPS; do
      python -B -I tools/bench_pair.py common "$OUT/$name-$opp.json" "$OUT/ctrl-$opp.json" --min-delta -0.01 | grep "delta\|failures\|gate G0\|invalid\|Invalid" | sed "s/^/vs $opp: /"
    done
  } | tee -a "$OUT/sweep.txt"
done
echo "sweep done: $# arms" | tee -a "$OUT/runs.txt"
