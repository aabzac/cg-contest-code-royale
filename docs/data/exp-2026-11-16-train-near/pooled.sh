#!/usr/bin/env bash
# Pools the development sets of sweep.sh for each arm (the wave-lead experiment's pool.py does the reading): the direct
# match against v18 beside v18's mirror, whose map scores are all 0.5, so the pooled delta is S - 0.5; the series against
# rival1 beside v18's own; and, with VS=<arm>, the arm less that arm on the same maps against v18 and against rival1.
# Run from the repository root:
#   SETS="2 3 4" [VS=TRAIN_NEAR=1] bash docs/data/exp-2026-11-16-train-near/pooled.sh ARM [ARM ...]
set -u
SETS=${SETS:-2 3 4}
VS=${VS:-}
D=${D:-replays/bench/exp-2026-11-16-train-near}
POOL=docs/data/exp-2026-11-15-wave-lead/pool.py
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  echo "### current?$arm, sets $SETS"
  P=""; Q=""; PV=""; QV=""
  for b in $SETS; do
    P="$P $D/dev-$b/$name-v18.json:$D/dev-$b/ctrl-v18.json"
    Q="$Q $D/dev-$b/$name-rival1.json:$D/dev-$b/ctrl-rival1.json"
    if [ -n "$VS" ]; then
      vs=$(echo "$VS" | tr ',=' '_-')
      PV="$PV $D/dev-$b/$name-v18.json:$D/dev-$b/$vs-v18.json"
      QV="$QV $D/dev-$b/$name-rival1.json:$D/dev-$b/$vs-rival1.json"
    fi
  done
  echo "direct against v18 (delta = S - 0.5):"; python -B -I $POOL $P | grep "pooled\|deaths\|failures" | sed 's/^/  /'
  echo "against rival1, less v18's series:"; python -B -I $POOL $Q | grep "pooled\|deaths\|failures" | sed 's/^/  /'
  if [ -n "$VS" ]; then
    echo "less current?$VS on the same maps, against v18:"; python -B -I $POOL $PV | grep "pooled" | sed 's/^/  /'
    echo "less current?$VS on the same maps, against rival1:"; python -B -I $POOL $QV | grep "pooled" | sed 's/^/  /'
  fi
done
