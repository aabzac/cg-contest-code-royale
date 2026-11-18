#!/usr/bin/env bash
# Pools the development sets of sweep.sh for each arm (the wave-lead experiment's pool.py does the reading): the direct
# match against v21 beside v21's mirror, whose map scores are all 0.5, so the pooled delta is S - 0.5; the series against
# each opponent of OPPS beside v21's own; and, with VS=<arm>, the arm less that arm on the same maps against v21 and
# against each opponent. Run from the repository root:
#   SETS="5 6 7 8" [OPPS="gboom rival1 flood"] [VS=ARCHERS=1,ARCHER_HOLD=1] bash docs/data/exp-2026-11-18-archers/pooled.sh ARM [ARM ...]
set -u
SETS=${SETS:-5 6 7 8}
OPPS=${OPPS:-gboom rival1 flood}
VS=${VS:-}
D=${D:-replays/bench/exp-2026-11-18-archers}
POOL=docs/data/exp-2026-11-15-wave-lead/pool.py
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  echo "### current?$arm, sets $SETS"
  P=""
  for b in $SETS; do P="$P $D/dev-$b/$name-v21.json:$D/dev-$b/ctrl-v21.json"; done
  echo "direct against v21 (delta = S - 0.5):"; python -B -I $POOL $P | grep "pooled\|deaths\|failures" | sed 's/^/  /'
  for opp in $OPPS; do
    Q=""
    for b in $SETS; do Q="$Q $D/dev-$b/$name-$opp.json:$D/dev-$b/ctrl-$opp.json"; done
    echo "against $opp, less v21's series:"; python -B -I $POOL $Q | grep "pooled\|deaths\|failures" | sed 's/^/  /'
  done
  if [ -n "$VS" ] && [ "$VS" != "$arm" ]; then
    vs=$(echo "$VS" | tr ',=' '_-')
    for opp in v21 $OPPS; do
      PV=""
      for b in $SETS; do PV="$PV $D/dev-$b/$name-$opp.json:$D/dev-$b/$vs-$opp.json"; done
      echo "less current?$VS on the same maps, against $opp:"; python -B -I $POOL $PV | grep "pooled" | sed 's/^/  /'
    done
  fi
done
