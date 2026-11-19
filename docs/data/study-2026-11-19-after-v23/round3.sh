#!/usr/bin/env bash
# The study's third pilot round, after round2.sh, with nothing else running (run from the worktree root):
#   bash docs/data/study-2026-11-19-after-v23/round3.sh
# The kiting rollout's horizon (KITE_SIM=2, which the proxy scan of 2026-11-15 read at -0.34 HP on turns 0-49 over v17)
# alone and with the wider fan, against v23, rival1, the flood opponent and gboomR on set 1; their worst turn against the
# flood opponent; and the replay proxy on the third-party scripts (a csv of its own).
set -u
DOC=docs/data/study-2026-11-19-after-v23
D=replays/bench/study-2026-11-19-after-v23
OUT=$D/dev-1 BASE=1 ORDER="v23 rival1 flood gboomR" bash $DOC/sweep.sh \
  KITE_SIM=2 KITE_SIM=2,KITE_SIM_TOP=16 KITE_SIM=2,KITE_SIM_TOP=24 KITE_SIM_TOP=16,KITE_PULL=50
OUT=$D/legscan bash $DOC/legscan.sh ks2=current?KITE_SIM=2 ks2t16=current?KITE_SIM=2,KITE_SIM_TOP=16 ks2t24=current?KITE_SIM=2,KITE_SIM_TOP=24
OUT=replays/study/after-v23-2026-11-19/proxy-dev-3.csv TABLE=$DOC/proxy-table-3.txt bash $DOC/proxy.sh \
  KITE_SIM=2 KITE_SIM=2,KITE_SIM_TOP=16 KITE_SIM=2,KITE_SIM_TOP=24 KITE_SIM_TOP=16,KITE_PULL=50
echo "round 3 done"
