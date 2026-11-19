#!/usr/bin/env bash
# The pilot sweep of the study of 2026-11-19 after v22's uploads: arms of `current` (v22's defaults plus the arm, with the
# study's pilot.patch applied) against v22 (direct, with v22's mirror) and the named opponents on the development seeds
# BASE + 397 k, k < MAPS, both seats, beside v22's own series; tools/bench_pair.py judges each pair. A pilot, not a gate:
# the slow turns of the 8-thread runs are not judged. Run from the worktree root with nothing else running:
#   OUT=<dir> [BASE=1] [MAPS=500] [ORDER="v22 gboom gboom4 rival1 flood"] bash docs/data/study-2026-11-19-after-v22/sweep.sh ARM [ARM ...]
# An ARM is a parameter list such as ARCHERS=0 (',' becomes '_' and '=' becomes '-' in the report's name). A report that
# exists is not replayed; with no ARM only the controls are written. The opponents (a label, because a spec's '?' cannot
# be in a file name):
#   gboom   rival1?TOWERS=2,INCOME=15,GIANT_TURN=50                    the giant boomer of the study of 2026-11-18 (two giants)
#   gboom4  rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=4       the same with four giants at most
#   gboomN  rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=0       the same with no limit on its giants
#   flood   rival1?GIANTS=0,TOWERS=2,INCOME=15                         the flood opponent of the study of 2026-11-17
#   rush6   field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6   the barracks-first opponent of the study after v20
#   gboomR  gboomN with GIANT_WAIT=1   the Gold giant user: a giant again once the last is gone (calib.txt)
#   gboomI  gboom4 with GIANT_SAVE=1   the giant barracks with its giant's gold in hand
#   gboomRI gboomR with GIANT_SAVE=1
#   rival1, field, boss and any other spec are passed as they are (boss is a process: THREADS=2 TURNMS=200).
set -u
OUT=${OUT:?}
BASE=${BASE:-1}
MAPS=${MAPS:-500}
CTRL=${CTRL:-v22}
ORDER=${ORDER:-"v22 gboom gboom4 rival1 flood"}
mkdir -p "$OUT"
S="-Pmaps=$MAPS -Pthreads=${THREADS:-8} -PturnMs=${TURNMS:-50} -PseedBase=$BASE -PseedStride=397"
spec() {
  case "$1" in
    gboom) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50" ;;
    gboom4) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=4" ;;
    gboomN) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=0" ;;
    flood) echo "rival1?GIANTS=0,TOWERS=2,INCOME=15" ;;
    rush6) echo "field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6" ;;
    gboomR) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=0,GIANT_WAIT=1" ;;
    gboomI) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=4,GIANT_SAVE=1" ;;
    gboomRI) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=0,GIANT_WAIT=1,GIANT_SAVE=1" ;;
    *) echo "$1" ;;
  esac
}
bench() { [ -f "$OUT/$3.json" ] || ./gradlew -q bench "-Pbot1=$1" "-Pbot2=$(spec "$2")" $S "-Pout=$OUT/$3.json" | head -1 | tee -a "$OUT/runs.txt"; }
for o in $ORDER; do bench "$CTRL" "$o" "ctrl-$o-$BASE"; done
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  for o in $ORDER; do bench "current?$arm" "$o" "$name-$o-$BASE"; done
  grep -qF "### current?$arm (control $CTRL, seeds $BASE + 397 k" "$OUT/sweep.txt" 2>/dev/null && continue   # judged already
  {
    echo "### current?$arm (control $CTRL, seeds $BASE + 397 k, $MAPS maps)"
    for o in $ORDER; do
      if [ "$o" = "$CTRL" ]; then
        python -B -I tools/bench_pair.py direct "$OUT/$name-$o-$BASE.json" --mirror "$OUT/ctrl-$o-$BASE.json" --min-lower 0.5 | grep -v "^   \|changed maps \[\|plays \|input " | sed "s/^/direct: /"
      else
        python -B -I tools/bench_pair.py common "$OUT/$name-$o-$BASE.json" "$OUT/ctrl-$o-$BASE.json" --min-delta -0.01 | grep "delta\|failures\|invalid\|Invalid" | sed "s/^/vs $o: /"
      fi
    done
  } | tee -a "$OUT/sweep.txt"
done
echo "sweep done: $# arms" | tee -a "$OUT/runs.txt"
