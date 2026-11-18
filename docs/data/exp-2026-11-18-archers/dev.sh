#!/usr/bin/env bash
# The development runs of the experiment in one go (sweep.sh for every set; about 35 min at 8 threads, nothing else
# running, src/ untouched meanwhile): the pilot's form H on set 1 (the identity with the study's series), the five arms
# on the fresh sets 5-8, and the guards of the two candidates for the main arm (H and V) on set 5 (field, R0, rush6) and
# on set 1 (boss, a process). A report that exists is not replayed. Run from the repository root:
#   bash docs/data/exp-2026-11-18-archers/dev.sh
set -u
E=docs/data/exp-2026-11-18-archers
H=ARCHERS=1,ARCHER_HOLD=1
V=ARCHERS=1,ARCHER_HOLD=1,ARCHER_HOLD_TURNS=40
ARMS="$V $H ARCHERS=1 ARCHERS=1,ARCHER_HOLD=1,ARCHER_PER_GIANT=2 ARCHERS=1,ARCHER_HOLD=1,ARCHER_SITE=1"
BASE=1 OPPS="gboom rival1" DIRECT=0 bash $E/sweep.sh $H; echo "set 1 done: $(date)"
for b in 5 6 7 8; do BASE=$b bash $E/sweep.sh $ARMS; echo "set $b done: $(date)"; done
BASE=5 OPPS="field rival rush6" DIRECT=0 TXT=guards.txt bash $E/sweep.sh $V $H; echo "guards on set 5 done: $(date)"
BASE=1 OPPS=boss THREADS=2 TURNMS=200 DIRECT=0 TXT=guards.txt bash $E/sweep.sh $V $H; echo "boss on set 1 done: $(date)"
