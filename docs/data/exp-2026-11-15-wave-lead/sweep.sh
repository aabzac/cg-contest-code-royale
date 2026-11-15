#!/usr/bin/env bash
# Development sweep of the wave flags over v17 (2026-11-15, Gold): each arm of `current` (v17's defaults plus the arm)
# against v17 (direct), rival1 (R1) and field on the development seeds BASE + 397 k, k < 500, both seats, with v17's own
# series against v17 (the mirror), rival1 and field as the controls; tools/bench_pair.py judges each pair (direct with
# the mirror for the maps changed; common for the deltas) into $OUT/sweep.txt. Run from the repository root with nothing
# else running:
#   BASE=1 OUT=<dir> OPPS="rival1 field" bash docs/data/exp-2026-11-15-wave-lead/sweep.sh ARM [ARM ...]
# where an ARM is a parameter list such as WAVE_LEAD=2,WAVE_TOWER_HP=400. OUT is gitignored, by default
# replays/bench/exp-2026-11-15-wave-lead/dev-<BASE>; a report is named after its arm (',' -> '_', '=' -> '-') and its
# opponent, and a report that exists is not replayed. With no ARM only the controls are written. OPPS are the opponents
# beside the mirror (default "rival1 field"; DIRECT=0 leaves the mirror series out, for the extra seed bases); THREADS and
# TURNMS default to 8 and 50 (the boss series: OPPS=boss THREADS=3 TURNMS=200 DIRECT=0).
set -u
BASE=${BASE:-1}
OUT=${OUT:-replays/bench/exp-2026-11-15-wave-lead/dev-$BASE}
OPPS=${OPPS:-rival1 field}
DIRECT=${DIRECT:-1}
mkdir -p "$OUT"
S="-Pmaps=${MAPS:-500} -Pthreads=${THREADS:-8} -PturnMs=${TURNMS:-50} -PseedBase=$BASE -PseedStride=397"
bench() { [ -f "$OUT/$3.json" ] || ./gradlew -q bench "-Pbot1=$1" "-Pbot2=$2" $S "-Pout=$OUT/$3.json" | head -1 | tee -a "$OUT/runs.txt"; }
[ "$DIRECT" = 1 ] && bench v17 v17 ctrl-v17
for opp in $OPPS; do bench v17 "$opp" "ctrl-$opp"; done
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  [ "$DIRECT" = 1 ] && bench "current?$arm" v17 "$name-v17"
  for opp in $OPPS; do bench "current?$arm" "$opp" "$name-$opp"; done
  {
    echo "### current?$arm (set $BASE)"
    [ "$DIRECT" = 1 ] && python -B -I tools/bench_pair.py direct "$OUT/$name-v17.json" --mirror "$OUT/ctrl-v17.json" --min-lower 0.5 | grep -v "^   \|changed maps \[\|plays \|input " | sed 's/^/direct vs v17: /'
    for opp in $OPPS; do
      python -B -I tools/bench_pair.py common "$OUT/$name-$opp.json" "$OUT/ctrl-$opp.json" --min-delta -0.01 | grep "delta\|failures\|gate G0\|invalid\|Invalid" | sed "s/^/vs $opp: /"
    done
  } | tee -a "$OUT/sweep.txt"
done
