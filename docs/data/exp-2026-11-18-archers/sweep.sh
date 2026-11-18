#!/usr/bin/env bash
# Development sweep of the experiment of 2026-11-18 (archers against the enemy's giants; over v21): each arm of `current`
# (v21's defaults plus the arm) against v21 (direct) and the opponents OPPS on the development seeds BASE + 397 k,
# k < 500, both seats, with v21's own series against v21 (the mirror) and OPPS as the controls; tools/bench_pair.py judges
# each pair (direct with the mirror for the maps changed; common for the deltas) into $OUT/sweep.txt. Run from the
# repository root with nothing else running:
#   BASE=5 [OUT=<dir>] [OPPS="gboom rival1 flood"] bash docs/data/exp-2026-11-18-archers/sweep.sh ARM [ARM ...]
# where an ARM is a parameter list such as ARCHERS=1,ARCHER_HOLD=1. OUT is gitignored, by default
# replays/bench/exp-2026-11-18-archers/dev-<BASE>; a report is named after its arm (',' -> '_', '=' -> '-') and its
# opponent, and a report that exists is not replayed. With no ARM only the controls are written. An opponent is a bot
# spec or one of the labels below (a spec with "?" cannot name a file):
#   gboom  rival1?TOWERS=2,INCOME=15,GIANT_TURN=50                   the giant boomer of the study of 2026-11-18
#   flood  rival1?GIANTS=0,TOWERS=2,INCOME=15                        the flood opponent of the study of 2026-11-17
#   rush6  field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6  the barracks-first opponent of the study after v20
#   gboom4 rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=4      gboom with four giants at most (gboom: two)
#   gboomN rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=0      gboom with no limit on its giants
# DIRECT=0 leaves the mirror series out; THREADS and TURNMS default to 8 and 50 (the boss series: OPPS=boss THREADS=2
# TURNMS=200 DIRECT=0). TXT names the file of the judged blocks in OUT (sweep.txt; the guard series go into guards.txt).
set -u
BASE=${BASE:-1}
OUT=${OUT:-replays/bench/exp-2026-11-18-archers/dev-$BASE}
OPPS=${OPPS:-gboom rival1 flood}
DIRECT=${DIRECT:-1}
CTRL=${CTRL:-v21}
TXT=${TXT:-sweep.txt}
mkdir -p "$OUT"
S="-Pmaps=${MAPS:-500} -Pthreads=${THREADS:-8} -PturnMs=${TURNMS:-50} -PseedBase=$BASE -PseedStride=397"
spec() {
  case "$1" in
    gboom) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50" ;;
    flood) echo "rival1?GIANTS=0,TOWERS=2,INCOME=15" ;;
    rush6) echo "field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6" ;;
    gboom4) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=4" ;;
    gboomN) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=0" ;;
    *) echo "$1" ;;
  esac
}
bench() { [ -f "$OUT/$3.json" ] || ./gradlew -q bench "-Pbot1=$1" "-Pbot2=$(spec "$2")" $S "-Pout=$OUT/$3.json" | head -1 | tee -a "$OUT/runs.txt"; }
[ "$DIRECT" = 1 ] && bench $CTRL $CTRL "ctrl-$CTRL"
for opp in $OPPS; do bench $CTRL "$opp" "ctrl-$opp"; done
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  [ "$DIRECT" = 1 ] && bench "current?$arm" $CTRL "$name-$CTRL"
  for opp in $OPPS; do bench "current?$arm" "$opp" "$name-$opp"; done
  grep -qF "### current?$arm (set $BASE)" "$OUT/$TXT" 2>/dev/null && continue   # judged already
  {
    echo "### current?$arm (set $BASE)"
    [ "$DIRECT" = 1 ] && python -B -I tools/bench_pair.py direct "$OUT/$name-$CTRL.json" --mirror "$OUT/ctrl-$CTRL.json" --min-lower 0.5 | grep -v "^   \|changed maps \[\|plays \|input " | sed "s/^/direct vs $CTRL: /"
    for opp in $OPPS; do
      python -B -I tools/bench_pair.py common "$OUT/$name-$opp.json" "$OUT/ctrl-$opp.json" --min-delta -0.01 | grep "delta\|failures\|gate G0\|invalid\|Invalid" | sed "s/^/vs $opp: /"
    done
  } | tee -a "$OUT/$TXT"
done
