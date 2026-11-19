#!/usr/bin/env bash
# The P2 screen of v23's rules over v22 as a targeted fix on PV3 screen block K (2026-11-19; docs/local-screen.md,
# Targeted fix): seeds 1000000000 + 1000000 K + 397 i, i < 2000, both seats. The direct match against v22 with v22's
# mirror (S >= 0.500 and fewer than 10 % of the maps changed); G2 against boss (a process: 500 maps, 3 threads, 200 ms;
# delta >= -1 pp) paired with v22's series; G4 against field and G5 against rival1 as for a strategy candidate (in
# process, 2000 maps, 8 threads, 50 ms; delta >= -2 pp) paired with v22's series; G0 from every candidate series; G3
# skipped (no old); G6 by the replay proxy: cgCounter with v22 and the arm on the Gold games of v22 (the measured
# scripts) and of v11-v21 (context), then tools/proxy_pair.py gate. Beside the gates and not among them: the giant user
# that re-trains when its giant dies (gboomR, the reason for the candidate), the giant boomer gboom and the flood
# opponent (the study's sweep.sh labels), 2000 maps each, paired with v22's series. Run from the repository root of a
# worktree under .claude/worktrees with nothing else running (refs/referee-csj/config/level4/Boss.java must be in place;
# the replays live in the main checkout, relative paths because MSYS rewrites absolute ones in Gradle's -P arguments):
#   [ARM=<parameter list>] [K=16] [OUT=<dir>] bash docs/data/exp-2026-11-19-retire-archers/screen.sh
# Output: the reports in OUT (gitignored, by default replays/bench/exp-2026-11-19-retire-archers/screen-K), the gates'
# summaries in docs/data/exp-2026-11-19-retire-archers/block-K/ (g1.json .. g6.json, gboomR.json, gboom.json, flood.json),
# and the lines in OUT/screen.txt. A report that exists is not replayed. The gboomR bar is read on the lower bound of
# its 95 % interval (above +3 pp), printed after its pairing.
set -u
ARM=${ARM:-ARCHERS=0,SAFE_STAND=3}
K=${K:-16}
R=${R:-../../../replays}
OUT=${OUT:-replays/bench/exp-2026-11-19-retire-archers/screen-$K}
DOC=docs/data/exp-2026-11-19-retire-archers/block-$K
GBOOMR="rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=0,GIANT_WAIT=1"
GBOOM="rival1?TOWERS=2,INCOME=15,GIANT_TURN=50"
FLOOD="rival1?GIANTS=0,TOWERS=2,INCOME=15"
BASE=$((1000000000 + 1000000 * K))
mkdir -p "$OUT" "$DOC"
IN="-Pthreads=8 -PturnMs=50 -PseedBase=$BASE -PseedStride=397"
PR="-Pthreads=3 -PturnMs=200 -PseedBase=$BASE -PseedStride=397"
bench() { [ -f "$OUT/$3.json" ] || ./gradlew -q bench "-Pbot1=$1" "-Pbot2=$2" $4 "-Pout=$OUT/$3.json" | head -1 | tee -a "$OUT/runs.txt"; }
bench "current?$ARM" v22 direct "-Pmaps=2000 $IN"
bench v22 v22 mirror "-Pmaps=2000 $IN"
bench "current?$ARM" boss boss-cand "-Pmaps=500 $PR"
bench v22 boss boss-ctrl "-Pmaps=500 $PR"
bench "current?$ARM" field field-cand "-Pmaps=2000 $IN"
bench v22 field field-ctrl "-Pmaps=2000 $IN"
bench "current?$ARM" rival1 rival1-cand "-Pmaps=2000 $IN"
bench v22 rival1 rival1-ctrl "-Pmaps=2000 $IN"
bench "current?$ARM" "$GBOOMR" gboomR-cand "-Pmaps=2000 $IN"
bench v22 "$GBOOMR" gboomR-ctrl "-Pmaps=2000 $IN"
bench "current?$ARM" "$GBOOM" gboom-cand "-Pmaps=2000 $IN"
bench v22 "$GBOOM" gboom-ctrl "-Pmaps=2000 $IN"
bench "current?$ARM" "$FLOOD" flood-cand "-Pmaps=2000 $IN"
bench v22 "$FLOOD" flood-ctrl "-Pmaps=2000 $IN"
SPEC="current?$(echo "$ARM" | tr ',' ';')"
REPLAYS="$R/arena/v22/gold"
for v in 11 12 13 14 15 16 17 18 19 20 21; do REPLAYS="$REPLAYS $R/arena/v$v/gold"; done
[ -f "$OUT/proxy.csv" ] || { ./gradlew -q cgCounter "-Pout=$OUT/proxy.csv" "-Pbots=v22,$SPEC" -Pthreads=8 "-Preplays=$REPLAYS" > "$OUT/proxy.log" 2>&1; echo "cgCounter exit $?" | tee -a "$OUT/runs.txt"; }
{
  echo "### P2 screen of current?$ARM against v22 as a targeted fix on screen-pv3 block $K (seeds $BASE + 397 i)"
  echo "## direct (S >= 0.500, fewer than 10 % of the maps changed)"; python -B -I tools/bench_pair.py direct "$OUT/direct.json" --mirror "$OUT/mirror.json" --min-score 0.5 --max-changed 0.1 --out "$DOC/g1.json" | grep -v "^   \|changed maps \["
  echo "## G2"; python -B -I tools/bench_pair.py common "$OUT/boss-cand.json" "$OUT/boss-ctrl.json" --min-delta -0.01 --out "$DOC/g2.json" | grep -v "^   \|changed maps \["
  echo "## G4"; python -B -I tools/bench_pair.py common "$OUT/field-cand.json" "$OUT/field-ctrl.json" --min-delta -0.02 --out "$DOC/g4.json" | grep -v "^   \|changed maps \["
  echo "## G5"; python -B -I tools/bench_pair.py common "$OUT/rival1-cand.json" "$OUT/rival1-ctrl.json" --min-delta -0.02 --out "$DOC/g5.json" | grep -v "^   \|changed maps \["
  echo "## gboomR (beside the gates)"; python -B -I tools/bench_pair.py common "$OUT/gboomR-cand.json" "$OUT/gboomR-ctrl.json" --min-delta 0.03 --out "$DOC/gboomR.json" | grep -v "^   \|changed maps \["
  python -B -I -c "import json,sys; d=json.load(open(sys.argv[1],encoding='utf-8'))['delta']; print('gboomR bar (the lower bound above +3 pp): %s, lower %+.2f pp' % ('holds' if d['lower'] > 0.03 else 'FAILS', 100*d['lower']))" "$DOC/gboomR.json"
  echo "## gboom (beside the gates)"; python -B -I tools/bench_pair.py common "$OUT/gboom-cand.json" "$OUT/gboom-ctrl.json" --min-delta -0.08 --out "$DOC/gboom.json" | grep -v "^   \|changed maps \["
  echo "## flood (beside the gates)"; python -B -I tools/bench_pair.py common "$OUT/flood-cand.json" "$OUT/flood-ctrl.json" --min-delta -0.01 --out "$DOC/flood.json" | grep -v "^   \|changed maps \["
  echo "## G6"; python -B -I tools/proxy_pair.py gate "$OUT/proxy.csv" "--candidate=$SPEC" --control v22 --measure v22 --out "$DOC/g6.json"; echo "proxy_pair exit $?"
} | tee -a "$OUT/screen.txt"
