#!/usr/bin/env bash
# The pilot sweep of the study of 2026-11-17 after v20's uploads: arms of `current` (v20's defaults plus the arm, with
# the study's pilot.patch applied) against v20 (direct, with v20's mirror) and the named opponents on the development
# seeds BASE + 397 k, k < MAPS, both seats, beside v20's own series; tools/bench_pair.py judges each pair. A pilot, not
# a gate: the slow turns of a run beside other work are not judged. Run from the worktree root with no other games
# running:
#   OUT=<dir> [BASE=1] [MAPS=500] [ORDER="v20 rush rush6 rival1 flood field"] bash docs/data/study-2026-11-17-after-v20/sweep.sh ARM [ARM ...]
# The opponents (a name, because a spec's '?' cannot be in a file name):
#   rush   field?MINES_FIRST=0,KITE=1,TOWER_HP=700                  the field ladder with its knight barracks first: the
#          barracks on turn 0, a tower, three mines, four towers; it kites (the openings K/T/M and K/M/T of the Gold
#          players who open with the barracks)
#   rush6  field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6 the same with one mine and six towers (K/T/T)
#   flood  rival1?GIANTS=0,TOWERS=2,INCOME=15                       the flood opponent of the study before
set -u
OUT=${OUT:?}
BASE=${BASE:-1}
MAPS=${MAPS:-500}
CTRL=${CTRL:-v20}
ORDER=${ORDER:-"v20 rush rush6 rival1 flood field"}
declare -A OPP=( [v20]="v20" [rival1]="rival1" [field]="field" [flood]="rival1?GIANTS=0,TOWERS=2,INCOME=15"
  [rush]="field?MINES_FIRST=0,KITE=1,TOWER_HP=700" [rush6]="field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6" )
mkdir -p "$OUT"
S="-Pmaps=$MAPS -Pthreads=8 -PturnMs=50 -PseedBase=$BASE -PseedStride=397"
bench() { [ -f "$OUT/$3.json" ] || ./gradlew -q bench "-Pbot1=$1" "-Pbot2=$2" $S "-Pout=$OUT/$3.json" | head -1 | tee -a "$OUT/runs.txt"; }
for o in $ORDER; do bench "$CTRL" "${OPP[$o]}" "ctrl-$o-$BASE"; done
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  for o in $ORDER; do bench "current?$arm" "${OPP[$o]}" "$name-$o-$BASE"; done
  {
    echo "### current?$arm (control $CTRL, seeds $BASE + 397 k, $MAPS maps)"
    python -B -I tools/bench_pair.py direct "$OUT/$name-v20-$BASE.json" --mirror "$OUT/ctrl-v20-$BASE.json" --min-lower 0.5 | grep -v "^   \|changed maps \[" | sed 's/^/direct: /'
    for o in $ORDER; do
      [ "$o" = v20 ] && continue
      python -B -I tools/bench_pair.py common "$OUT/$name-$o-$BASE.json" "$OUT/ctrl-$o-$BASE.json" --min-delta -0.01 | grep "delta\|failures\|gate G0\|invalid\|Invalid\|score\|S = " | sed "s/^/vs $o: /"
    done
  } | tee -a "$OUT/sweep.txt"
done
echo "sweep done: $# arms" | tee -a "$OUT/runs.txt"
