#!/usr/bin/env bash
# The reduced flag against the arm it came from: `current?ARCHERS=40` (candidate.patch) replays six series of arm V
# (`current?ARCHERS=1,ARCHER_HOLD=1,ARCHER_HOLD_TURNS=40` of arms.patch) and the late-hold experiment's same_games.py
# compares them game for game: set 5 against gboom, rival1, v21 and the flood opponent, set 6 against gboom and set 7
# against rival1 (6,000 games). Run from the repository root with candidate.patch applied and nothing else running:
#   bash docs/data/exp-2026-11-18-archers/final.sh
# The reports go to replays/bench/exp-2026-11-18-archers/final/ (gitignored); a report that exists is not replayed.
set -u
D=replays/bench/exp-2026-11-18-archers
OUT=$D/final
ARM=ARCHERS-1_ARCHER_HOLD-1_ARCHER_HOLD_TURNS-40
mkdir -p "$OUT"
spec() {
  case "$1" in
    gboom) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50" ;;
    flood) echo "rival1?GIANTS=0,TOWERS=2,INCOME=15" ;;
    *) echo "$1" ;;
  esac
}
PAIRS=""
for so in "5 gboom" "5 rival1" "5 v21" "5 flood" "6 gboom" "7 rival1"; do
  set -- $so
  rep="$OUT/ARCHERS-40-$2-$1.json"
  [ -f "$rep" ] || ./gradlew -q bench "-Pbot1=current?ARCHERS=40" "-Pbot2=$(spec "$2")" -Pmaps=500 -Pthreads=8 -PturnMs=50 "-PseedBase=$1" -PseedStride=397 "-Pout=$rep" | head -1
  PAIRS="$PAIRS $rep $D/dev-$1/$ARM-$2.json"
done
python -B -I docs/data/exp-2026-11-05-late-hold/same_games.py $PAIRS
