#!/usr/bin/env bash
# The P2 strategy screen of the kiting rollout on two turns over the whole fan over v23 on PV3 screen block K
# (2026-11-19; docs/local-screen.md): seeds 1000000000 + 1000000 K + 397 i, i < 2000, both seats. G1 direct against v23
# with v23's mirror for the maps changed; G2 against boss (a process: 500 maps, 3 threads, 200 ms) paired with v23's
# series; G4 against field and G5 against rival1 (in process, 2000 maps, 8 threads, 50 ms) paired with v23's series; G0
# from every candidate series; G3 skipped (no old); G6 by the replay proxy: cgCounter with v23 and the arm on the Gold
# games of v23 (the measured scripts) and of v11-v22 (context), then tools/proxy_pair.py gate. Beside the gates and not
# among them: the flood opponent and the giant user that re-trains when its giant dies (gboomR; the study's labels), 2000
# maps each, paired with v23's series. Run from the repository root of a worktree under .claude/worktrees with nothing
# else running (refs/referee-csj/config/level4/Boss.java must be in place; the replays live in the main checkout,
# relative paths because MSYS rewrites absolute ones in Gradle's -P arguments):
#   [ARM=<parameter list>] [K=18] [OUT=<dir>] bash docs/data/exp-2026-11-19-kite-fan/screen.sh
# Output: the reports in OUT (gitignored, by default replays/bench/exp-2026-11-19-kite-fan/screen-K), the gates'
# summaries in docs/data/exp-2026-11-19-kite-fan/block-K/ (g1.json .. g6.json, flood.json, gboomR.json) and the lines in
# OUT/screen.txt. A report that exists is not replayed.
set -u
ARM=${ARM:-KITE_SIM=2,KITE_SIM_TOP=24}
K=${K:-18}
R=${R:-../../../replays}
OUT=${OUT:-replays/bench/exp-2026-11-19-kite-fan/screen-$K}
DOC=docs/data/exp-2026-11-19-kite-fan/block-$K
GBOOMR="rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=0,GIANT_WAIT=1"
FLOOD="rival1?GIANTS=0,TOWERS=2,INCOME=15"
BASE=$((1000000000 + 1000000 * K))
mkdir -p "$OUT" "$DOC"
IN="-Pthreads=8 -PturnMs=50 -PseedBase=$BASE -PseedStride=397"
PR="-Pthreads=3 -PturnMs=200 -PseedBase=$BASE -PseedStride=397"
bench() { [ -f "$OUT/$3.json" ] || ./gradlew -q bench "-Pbot1=$1" "-Pbot2=$2" $4 "-Pout=$OUT/$3.json" | head -1 | tee -a "$OUT/runs.txt"; }
bench "current?$ARM" v23 direct "-Pmaps=2000 $IN"
bench v23 v23 mirror "-Pmaps=2000 $IN"
bench "current?$ARM" rival1 rival1-cand "-Pmaps=2000 $IN"
bench v23 rival1 rival1-ctrl "-Pmaps=2000 $IN"
bench "current?$ARM" field field-cand "-Pmaps=2000 $IN"
bench v23 field field-ctrl "-Pmaps=2000 $IN"
bench "current?$ARM" boss boss-cand "-Pmaps=500 $PR"
bench v23 boss boss-ctrl "-Pmaps=500 $PR"
bench "current?$ARM" "$FLOOD" flood-cand "-Pmaps=2000 $IN"
bench v23 "$FLOOD" flood-ctrl "-Pmaps=2000 $IN"
bench "current?$ARM" "$GBOOMR" gboomR-cand "-Pmaps=2000 $IN"
bench v23 "$GBOOMR" gboomR-ctrl "-Pmaps=2000 $IN"
SPEC="current?$(echo "$ARM" | tr ',' ';')"
REPLAYS="$R/arena/v23/gold"
for v in 11 12 13 14 15 16 17 18 19 20 21 22; do REPLAYS="$REPLAYS $R/arena/v$v/gold"; done
[ -f "$OUT/proxy.csv" ] || { ./gradlew -q cgCounter "-Pout=$OUT/proxy.csv" "-Pbots=v23,$SPEC" -Pthreads=8 "-Preplays=$REPLAYS" > "$OUT/proxy.log" 2>&1; echo "cgCounter exit $?" | tee -a "$OUT/runs.txt"; }
{
  echo "### P2 screen of current?$ARM against v23 on screen-pv3 block $K (seeds $BASE + 397 i)"
  echo "## G1"; python -B -I tools/bench_pair.py direct "$OUT/direct.json" --mirror "$OUT/mirror.json" --min-lower 0.5 --out "$DOC/g1.json" | grep -v "^   \|changed maps \["
  echo "## G2"; python -B -I tools/bench_pair.py common "$OUT/boss-cand.json" "$OUT/boss-ctrl.json" --min-delta -0.02 --out "$DOC/g2.json" | grep -v "^   \|changed maps \["
  echo "## G4"; python -B -I tools/bench_pair.py common "$OUT/field-cand.json" "$OUT/field-ctrl.json" --min-delta -0.02 --out "$DOC/g4.json" | grep -v "^   \|changed maps \["
  echo "## G5"; python -B -I tools/bench_pair.py common "$OUT/rival1-cand.json" "$OUT/rival1-ctrl.json" --min-delta -0.02 --out "$DOC/g5.json" | grep -v "^   \|changed maps \["
  echo "## flood (beside the gates)"; python -B -I tools/bench_pair.py common "$OUT/flood-cand.json" "$OUT/flood-ctrl.json" --min-delta -0.02 --out "$DOC/flood.json" | grep -v "^   \|changed maps \["
  echo "## gboomR (beside the gates)"; python -B -I tools/bench_pair.py common "$OUT/gboomR-cand.json" "$OUT/gboomR-ctrl.json" --min-delta -0.02 --out "$DOC/gboomR.json" | grep -v "^   \|changed maps \["
  echo "## G6"; python -B -I tools/proxy_pair.py gate "$OUT/proxy.csv" "--candidate=$SPEC" --control v23 --measure v23 --out "$DOC/g6.json"; echo "proxy_pair exit $?"
} | tee -a "$OUT/screen.txt"
