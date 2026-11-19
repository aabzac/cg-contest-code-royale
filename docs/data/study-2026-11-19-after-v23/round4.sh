#!/usr/bin/env bash
# The study's fourth pilot round, after round3.sh, with nothing else running (run from the worktree root):
#   bash docs/data/study-2026-11-19-after-v23/round4.sh
# The leading kiting arms of set 1 again on set 2 (seeds 2 + 397 k, 500 maps), against v23, rival1, the flood opponent and
# gboomR, beside v23's own series there; then the tables of both sets (tables.py pools the arms run on both).
set -u
DOC=docs/data/study-2026-11-19-after-v23
D=replays/bench/study-2026-11-19-after-v23
OUT=$D/dev-2 BASE=2 ORDER="v23 rival1 flood gboomR" bash $DOC/sweep.sh \
  KITE_SIM=2,KITE_SIM_TOP=24 KITE_SIM=2,KITE_SIM_TOP=16 KITE_SIM_TOP=16 KITE_SIM_TOP=16,KITE_PULL=50
python -B -I $DOC/tables.py $DOC/sweep.txt "set 1 (seeds 1 + 397 k)=$D/dev-1/sweep.txt" "set 2 (seeds 2 + 397 k)=$D/dev-2/sweep.txt" > /dev/null
echo "round 4 done"
