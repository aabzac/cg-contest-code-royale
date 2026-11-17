#!/usr/bin/env bash
# Pools the development sets of sweep.sh for each arm (the wave-lead experiment's pool.py does the reading): the direct
# match against v19 beside v19's mirror, whose map scores are all 0.5, so the pooled delta is S - 0.5; the series against
# each opponent of OPPS beside v19's own; and, with VS=<arm>, the arm less that arm on the same maps against v19 and
# against each opponent. Run from the repository root:
#   SETS="3 4 5 6" [OPPS="rival1 flood"] [VS=SITE_NEAR=100,PRESS_TOWER=220] bash docs/data/exp-2026-11-17-press-towers/pooled.sh ARM [ARM ...]
set -u
SETS=${SETS:-3 4 5 6}
OPPS=${OPPS:-rival1 flood}
VS=${VS:-}
D=${D:-replays/bench/exp-2026-11-17-press-towers}
POOL=docs/data/exp-2026-11-15-wave-lead/pool.py
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  echo "### current?$arm, sets $SETS"
  P=""
  for b in $SETS; do P="$P $D/dev-$b/$name-v19.json:$D/dev-$b/ctrl-v19.json"; done
  echo "direct against v19 (delta = S - 0.5):"; python -B -I $POOL $P | grep "pooled\|deaths\|failures" | sed 's/^/  /'
  for opp in $OPPS; do
    Q=""
    for b in $SETS; do Q="$Q $D/dev-$b/$name-$opp.json:$D/dev-$b/ctrl-$opp.json"; done
    echo "against $opp, less v19's series:"; python -B -I $POOL $Q | grep "pooled\|deaths\|failures" | sed 's/^/  /'
  done
  if [ -n "$VS" ]; then
    vs=$(echo "$VS" | tr ',=' '_-')
    for opp in v19 $OPPS; do
      PV=""
      for b in $SETS; do PV="$PV $D/dev-$b/$name-$opp.json:$D/dev-$b/$vs-$opp.json"; done
      echo "less current?$VS on the same maps, against $opp:"; python -B -I $POOL $PV | grep "pooled" | sed 's/^/  /'
    done
  fi
done
