#!/usr/bin/env bash
# The P2 strategy screen of one DEAD_MINE arm over v15 on PV3 screen block K (2026-11-14; docs/local-screen.md): seeds
# 1000000000 + 1000000 K + 397 i, i < 2000, both seats. G1 direct against v15 with the v15 mirror for the maps changed; G2
# against boss (a process: 500 maps, 3 threads, 200 ms) paired with v15's series; G4 against field and G5 against rival1
# (in process, 2000 maps, 8 threads, 50 ms) paired with v15's series; G0 from every candidate series; G3 skipped (no old).
# Run from the repository root with nothing else running (refs/referee-csj/config/level4/Boss.java must be in place):
#   ARM=<parameter list> K=9 OUT=<dir> bash docs/data/exp-2026-11-14-dead-turns/screen.sh
# Output: the reports in OUT (gitignored, by default replays/bench/exp-2026-11-14-dead-turns/screen-K), the gates'
# summaries in docs/data/exp-2026-11-14-dead-turns/g1.json .. g5.json and the lines in OUT/screen.txt. A report that
# exists is not replayed.
set -u
ARM=${ARM:?the arm, e.g. DEAD_MINE=400,DEAD_CLEAR_HP=11}
K=${K:-9}
OUT=${OUT:-replays/bench/exp-2026-11-14-dead-turns/screen-$K}
DOC=docs/data/exp-2026-11-14-dead-turns
BASE=$((1000000000 + 1000000 * K))
mkdir -p "$OUT"
IN="-Pthreads=8 -PturnMs=50 -PseedBase=$BASE -PseedStride=397"
PR="-Pthreads=3 -PturnMs=200 -PseedBase=$BASE -PseedStride=397"
bench() { [ -f "$OUT/$3.json" ] || ./gradlew -q bench "-Pbot1=$1" "-Pbot2=$2" $4 "-Pout=$OUT/$3.json" | head -1 | tee -a "$OUT/runs.txt"; }
bench "current?$ARM" v15 direct "-Pmaps=2000 $IN"
bench v15 v15 mirror "-Pmaps=2000 $IN"
bench "current?$ARM" boss boss-cand "-Pmaps=500 $PR"
bench v15 boss boss-ctrl "-Pmaps=500 $PR"
bench "current?$ARM" field field-cand "-Pmaps=2000 $IN"
bench v15 field field-ctrl "-Pmaps=2000 $IN"
bench "current?$ARM" rival1 rival1-cand "-Pmaps=2000 $IN"
bench v15 rival1 rival1-ctrl "-Pmaps=2000 $IN"
{
  echo "### P2 screen of current?$ARM against v15 on screen-pv3 block $K (seeds $BASE + 397 i)"
  echo "## G1"; python -B -I tools/bench_pair.py direct "$OUT/direct.json" --mirror "$OUT/mirror.json" --min-lower 0.5 --out "$DOC/g1.json" | grep -v "^   \|changed maps \["
  echo "## G2"; python -B -I tools/bench_pair.py common "$OUT/boss-cand.json" "$OUT/boss-ctrl.json" --min-delta -0.02 --out "$DOC/g2.json" | grep -v "^   \|changed maps \["
  echo "## G4"; python -B -I tools/bench_pair.py common "$OUT/field-cand.json" "$OUT/field-ctrl.json" --min-delta -0.02 --out "$DOC/g4.json" | grep -v "^   \|changed maps \["
  echo "## G5"; python -B -I tools/bench_pair.py common "$OUT/rival1-cand.json" "$OUT/rival1-ctrl.json" --min-delta -0.02 --out "$DOC/g5.json" | grep -v "^   \|changed maps \["
} | tee -a "$OUT/screen.txt"
