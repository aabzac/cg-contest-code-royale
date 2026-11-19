#!/usr/bin/env bash
# The study's second pilot round, in order, with nothing else running (run from the worktree root):
#   bash docs/data/study-2026-11-19-after-v23/round2.sh
# 1. the kiting arms against v23 (with v23's mirror), rival1, the flood opponent, field and gboomR on set 1;
# 2. the giant guard in place of dead top-ups only, with no knight within 500, against the giant users and rival1;
# 3. the worst turn of the kiting arms against the flood opponent (legscan.sh, 60 maps, 2 threads);
# 4. the replay proxy on the third-party scripts (proxy.sh) with the kiting arms and the guard's form.
set -u
DOC=docs/data/study-2026-11-19-after-v23
D=replays/bench/study-2026-11-19-after-v23
./gradlew -q compileJava || exit 1
OUT=$D/dev-1 BASE=1 ORDER="v23 rival1 flood field gboomR" bash $DOC/sweep.sh \
  KITE_SIM_TOP=16 KITE_SIM_TOP=16,KITE_SIM_UNITS=8 KITE_SIM_TOP=16,KITE_SIM_UNITS=12 KITE_SIM_TOP=24,KITE_SIM_UNITS=8
OUT=$D/dev-1 BASE=1 ORDER="v23 gboomR gboom gboom4 rival1" bash $DOC/sweep.sh GIANT_GUARD=500,GIANT_DEAD=1,GIANT_CLEAR=500
OUT=$D/legscan bash $DOC/legscan.sh ctrl=current ks16=current?KITE_SIM_TOP=16 ks16u8=current?KITE_SIM_TOP=16,KITE_SIM_UNITS=8 \
  ks16u12=current?KITE_SIM_TOP=16,KITE_SIM_UNITS=12 ks24u8=current?KITE_SIM_TOP=24,KITE_SIM_UNITS=8
bash $DOC/proxy.sh KITE_SIM_TOP=16 KITE_SIM_TOP=16,KITE_SIM_UNITS=8 KITE_SIM_TOP=16,KITE_SIM_UNITS=12 GIANT_GUARD=500,GIANT_DEAD=1,GIANT_CLEAR=500
echo "round 2 done"
