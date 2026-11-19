#!/usr/bin/env bash
# The study's sixth pilot round, after round5.sh, with nothing else running (run from the worktree root):
#   bash docs/data/study-2026-11-19-after-v23/round6.sh
# The one-turn rollout over the whole fan on set 2 (seeds 2 + 397 k) against v23, rival1, the flood opponent and gboomR;
# on set 1 it and the two-turn leader against the other giant users and field (sweep.sh does not judge an arm twice on
# a set, so these pairs are judged here into dev-1/sweep-extra.txt); then the tables of both sets.
set -u
DOC=docs/data/study-2026-11-19-after-v23
D=replays/bench/study-2026-11-19-after-v23
OUT=$D/dev-2 BASE=2 ORDER="v23 rival1 flood gboomR" bash $DOC/sweep.sh KITE_SIM=1,KITE_SIM_TOP=24
OUT=$D/dev-1 BASE=1 ORDER="gboom gboom4 field" bash $DOC/sweep.sh KITE_SIM=1,KITE_SIM_TOP=24 KITE_SIM=2,KITE_SIM_TOP=24
for arm in KITE_SIM=1,KITE_SIM_TOP=24 KITE_SIM=2,KITE_SIM_TOP=24; do
  name=$(echo "$arm" | tr ',=' '_-')
  echo "### current?$arm (control v23, seeds 1 + 397 k, 500 maps): the other giant users and field"
  for o in gboom gboom4 field; do
    python -B -I tools/bench_pair.py common "$D/dev-1/$name-$o-1.json" "$D/dev-1/ctrl-$o-1.json" --min-delta -0.01 | grep "delta\|failures\|invalid\|Invalid" | sed "s/^/vs $o: /"
  done
done | tee -a $D/dev-1/sweep-extra.txt
python -B -I $DOC/tables.py $DOC/sweep.txt "set 1 (seeds 1 + 397 k)=$D/dev-1/sweep.txt" "set 2 (seeds 2 + 397 k)=$D/dev-2/sweep.txt" > /dev/null
echo "round 6 done"
