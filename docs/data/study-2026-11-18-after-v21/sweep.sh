#!/usr/bin/env bash
# The pilot sweep of the study of 2026-11-18 after v21's uploads: arms of `current` (v21's defaults plus the arm, with
# the study's pilot.patch applied) against v21 (direct, with v21's mirror) and the named opponents on the development
# seeds BASE + 397 k, k < MAPS, both seats, beside v21's own series; tools/bench_pair.py judges each pair. A pilot, not
# a gate: the slow turns of a run beside other work are not judged. Run from the worktree root with no other games
# running:
#   OUT=<dir> [BASE=1] [MAPS=500] [ORDER="v21 gboom rival1 flood"] bash docs/data/study-2026-11-18-after-v21/sweep.sh ARM [ARM ...]
# The opponents (a name, because a spec's '?' cannot be in a file name):
#   gboom  rival1?TOWERS=2,INCOME=15,GIANT_TURN=50                  the giant boomer set in this study: R1's ladder with two
#          towers, an income target of 15 and its giant barracks from turn 50 (two giants a game, the first out at turn 77)
#   flood  rival1?GIANTS=0,TOWERS=2,INCOME=15                       the flood opponent of the study of 2026-11-17
#   rush6  field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6 the barracks-first opponent of the study after v20
#   turtle field?MINES_FIRST=1,KITE=1,TOWER_HP=700,MINES=2,TOWERS=6 a mine, the barracks, six towers on two mines
set -u
OUT=${OUT:?}
BASE=${BASE:-1}
MAPS=${MAPS:-500}
CTRL=${CTRL:-v21}
ORDER=${ORDER:-"v21 gboom rival1 flood"}
declare -A OPP=( [v21]="v21" [rival1]="rival1" [field]="field" [flood]="rival1?GIANTS=0,TOWERS=2,INCOME=15"
  [gboom]="rival1?TOWERS=2,INCOME=15,GIANT_TURN=50" [rush6]="field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6"
  [turtle]="field?MINES_FIRST=1,KITE=1,TOWER_HP=700,MINES=2,TOWERS=6" )
mkdir -p "$OUT"
S="-Pmaps=$MAPS -Pthreads=8 -PturnMs=50 -PseedBase=$BASE -PseedStride=397"
bench() { [ -f "$OUT/$3.json" ] || ./gradlew -q bench "-Pbot1=$1" "-Pbot2=$2" $S "-Pout=$OUT/$3.json" | head -1 | tee -a "$OUT/runs.txt"; }
for o in $ORDER; do bench "$CTRL" "${OPP[$o]}" "ctrl-$o-$BASE"; done
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  for o in $ORDER; do bench "current?$arm" "${OPP[$o]}" "$name-$o-$BASE"; done
  {
    echo "### current?$arm (control $CTRL, seeds $BASE + 397 k, $MAPS maps)"
    for o in $ORDER; do
      if [ "$o" = v21 ]; then
        python -B -I tools/bench_pair.py direct "$OUT/$name-v21-$BASE.json" --mirror "$OUT/ctrl-v21-$BASE.json" --min-lower 0.5 | grep -v "^   \|changed maps \[" | sed 's/^/direct: /'
      else
        python -B -I tools/bench_pair.py common "$OUT/$name-$o-$BASE.json" "$OUT/ctrl-$o-$BASE.json" --min-delta -0.01 | grep "delta\|failures\|gate G0\|invalid\|Invalid\|score\|S = " | sed "s/^/vs $o: /"
      fi
    done
  } | tee -a "$OUT/sweep.txt"
done
echo "sweep done: $# arms" | tee -a "$OUT/runs.txt"
