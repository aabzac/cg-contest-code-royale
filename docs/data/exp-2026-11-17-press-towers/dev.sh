#!/usr/bin/env bash
# The development runs of the experiment in one go (sweep.sh for every set; about 45 min at 8 threads, nothing else
# running, src/ untouched meanwhile): the main arms S, T, S+T and S+T+A on the study's pilot sets 1 and 2, and those
# with T's five other forms on the fresh sets 3-6. A report that exists is not replayed. Run from the repository root:
#   bash docs/data/exp-2026-11-17-press-towers/dev.sh
set -u
E=docs/data/exp-2026-11-17-press-towers
MAIN="SITE_NEAR=100 PRESS_TOWER=220 SITE_NEAR=100,PRESS_TOWER=220 SITE_NEAR=100,PRESS_TOWER=220,ARCHERS=1"
FORMS="SITE_NEAR=100,PRESS_TOWER=300 SITE_NEAR=100,PRESS_TOWER=220,PRESS_MODE=1 SITE_NEAR=100,PRESS_TOWER=220,PRESS_MODE=4 SITE_NEAR=100,PRESS_TOWER=220,PRESS_MINES=3 SITE_NEAR=100,PRESS_TOWER=220,PRESS_MINES=5"
for b in 1 2; do BASE=$b bash $E/sweep.sh $MAIN; echo "set $b done: $(date)"; done
for b in 3 4 5 6; do BASE=$b bash $E/sweep.sh $MAIN $FORMS; echo "set $b done: $(date)"; done
