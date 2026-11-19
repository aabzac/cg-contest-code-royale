#!/usr/bin/env bash
# The study's fifth pilot round, after round4.sh, with nothing else running (run from the worktree root):
#   bash docs/data/study-2026-11-19-after-v23/round5.sh
# The one-turn rollout over the whole fan (KITE_SIM=1,KITE_SIM_TOP=24: about v23's work a kiting turn) and the leader's
# HP weight doubled, on set 1 against v23, rival1, the flood opponent and gboomR; their worst turn; the replay proxy (a csv
# of its own).
set -u
DOC=docs/data/study-2026-11-19-after-v23
D=replays/bench/study-2026-11-19-after-v23
OUT=$D/dev-1 BASE=1 ORDER="v23 rival1 flood gboomR" bash $DOC/sweep.sh KITE_SIM=1,KITE_SIM_TOP=24 KITE_SIM=2,KITE_SIM_TOP=24,KITE_SIM_W=200
OUT=$D/legscan bash $DOC/legscan.sh ks1t24=current?KITE_SIM=1,KITE_SIM_TOP=24
OUT=replays/study/after-v23-2026-11-19/proxy-dev-5.csv TABLE=$DOC/proxy-table-5.txt bash $DOC/proxy.sh \
  KITE_SIM=1,KITE_SIM_TOP=24 KITE_SIM=2,KITE_SIM_TOP=24,KITE_SIM_W=200
python -B -I $DOC/tables.py $DOC/sweep.txt "set 1 (seeds 1 + 397 k)=$D/dev-1/sweep.txt" "set 2 (seeds 2 + 397 k)=$D/dev-2/sweep.txt" > /dev/null
python -B -I $DOC/legscan_table.py $D/legscan $DOC/legscan.txt > /dev/null
echo "round 5 done"
