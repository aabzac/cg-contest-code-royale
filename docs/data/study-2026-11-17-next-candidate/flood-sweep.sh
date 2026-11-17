#!/usr/bin/env bash
# The pilot arms against the flood opponent of the study of 2026-11-17: `rival1` with no giants, two towers and an income
# target of 15 (FLOOD below), which releases knights about 22 times a game as the Gold players who kill v19's queen do.
# Each arm of `current` and the control play it on the development seeds BASE + 397 k, k < 500, both seats;
# tools/bench_pair.py compares each arm with the control on the same maps. A pilot, not a gate. Run from the worktree
# root with no other games running:
#   OUT=<dir> [BASE=1] [CTRL=v19] bash docs/data/study-2026-11-17-next-candidate/flood-sweep.sh ARM [ARM ...]
set -u
OUT=${OUT:?}
CTRL=${CTRL:-v19}
BASE=${BASE:-1}
FLOOD=${FLOOD:-rival1?GIANTS=0,TOWERS=2,INCOME=15}
mkdir -p "$OUT"
S="-Pmaps=500 -Pthreads=8 -PturnMs=50 -PseedBase=$BASE -PseedStride=397"
bench() { [ -f "$OUT/$2.json" ] || ./gradlew -q bench "-Pbot1=$1" "-Pbot2=$FLOOD" $S "-Pout=$OUT/$2.json" | head -1 | tee -a "$OUT/runs.txt"; }
bench "$CTRL" "ctrl-flood-$BASE"
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  bench "current?$arm" "$name-flood-$BASE"
  {
    echo "### current?$arm (control $CTRL, seeds $BASE + 397 k)"
    python -B -I tools/bench_pair.py common "$OUT/$name-flood-$BASE.json" "$OUT/ctrl-flood-$BASE.json" --min-delta -0.01 | grep "delta  \|failures" | sed "s/^/vs flood: /"
  } | tee -a "$OUT/flood.txt"
done
echo "flood sweep done: $# arms" | tee -a "$OUT/runs.txt"
