#!/usr/bin/env bash
# Development sweep of the DEAD_MINE flag over v15 (2026-11-14, Gold): each arm of `current` (v15's defaults plus the
# arm) against v15 (direct), rival1 (R1), rival (R0) and field on the development seeds BASE + 397 k, k < 500, both
# seats, with v15's own series against v15 (the mirror), rival1, rival and field as the controls; tools/bench_pair.py
# judges each pair (direct with the mirror for the maps changed; common for the deltas) into $OUT/sweep.txt. Run from the
# repository root with nothing else running:
#   BASE=1 OUT=<dir> bash docs/data/exp-2026-11-14-dead-turns/sweep.sh ARM [ARM ...]
# where an ARM is a parameter list such as DEAD_MINE=300. OUT is gitignored, by default
# replays/bench/exp-2026-11-14-dead-turns/dev-<BASE>; a report is named after its arm (',' -> '_', '=' -> '-') and its
# opponent, and a report that exists is not replayed. With no ARM only the controls are written.
set -u
BASE=${BASE:-1}
OUT=${OUT:-replays/bench/exp-2026-11-14-dead-turns/dev-$BASE}
mkdir -p "$OUT"
S="-Pmaps=500 -Pthreads=8 -PturnMs=50 -PseedBase=$BASE -PseedStride=397"
bench() { [ -f "$OUT/$3.json" ] || ./gradlew -q bench "-Pbot1=$1" "-Pbot2=$2" $S "-Pout=$OUT/$3.json" | head -1 | tee -a "$OUT/runs.txt"; }
for opp in v15 rival1 rival field; do bench v15 "$opp" "ctrl-$opp"; done
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  for opp in v15 rival1 rival field; do bench "current?$arm" "$opp" "$name-$opp"; done
  {
    echo "### current?$arm (set $BASE)"
    python -B -I tools/bench_pair.py direct "$OUT/$name-v15.json" --mirror "$OUT/ctrl-v15.json" --min-lower 0.5 | grep -v "^   \|changed maps \[" | sed 's/^/direct vs v15: /'
    for opp in rival1 rival field; do
      python -B -I tools/bench_pair.py common "$OUT/$name-$opp.json" "$OUT/ctrl-$opp.json" --min-delta -0.01 | grep "delta\|failures\|gate G0\|invalid\|Invalid" | sed "s/^/vs $opp: /"
    done
  } | tee -a "$OUT/sweep.txt"
done
