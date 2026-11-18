#!/usr/bin/env bash
# The development runs of the experiment in one go (sweep.sh for every set; about 35 min at 8 threads, nothing else
# running, src/ untouched meanwhile): the pilot's form M0 on set 1 (the identity with the study's series), the five arms
# on the fresh sets 3-6, and the guards of the main arm on set 3 (rival1, the flood opponent, field, R0) and on set 1
# (boss, a process). A report that exists is not replayed. Run from the repository root:
#   bash docs/data/exp-2026-11-18-rush-towers/dev.sh
set -u
E=docs/data/exp-2026-11-18-rush-towers
ARMS="RUSH_MODE=2 RUSH_MODE=2,RUSH_MINES=0 RUSH_MODE=1,RUSH_TURN=2 RUSH_MODE=2,RUSH_TOWERS=1 RUSH_MODE=2,RUSH_TOWERS=3"
BASE=1 OPPS="rush6 rush" bash $E/sweep.sh RUSH_MODE=2,RUSH_MINES=0 RUSH_MODE=2; echo "set 1 done: $(date)"
for b in 3 4 5 6; do BASE=$b bash $E/sweep.sh $ARMS; echo "set $b done: $(date)"; done
BASE=3 OPPS="rival1 flood field rival" DIRECT=0 TXT=guards.txt bash $E/sweep.sh RUSH_MODE=2 RUSH_MODE=2,RUSH_MINES=0; echo "guards on set 3 done: $(date)"
BASE=1 OPPS=boss THREADS=3 TURNMS=200 DIRECT=0 TXT=guards.txt bash $E/sweep.sh RUSH_MODE=2 RUSH_MODE=2,RUSH_MINES=0; echo "boss on set 1 done: $(date)"
