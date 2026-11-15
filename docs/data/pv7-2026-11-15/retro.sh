#!/bin/sh
# PV7's retro check (2026-11-15): gate G6 and the forward check read on the Gold steps v12-v17, with the limits fixed
# before this run (tools/proxy_pair.py defaults: 0.5 HP, 2 points, 20 %, 100 scripts).
#
# The csv: the proxy with v11-v17 on every Gold game of v11-v17 (127 s at 8 threads), from the main checkout's root:
#   R=replays/arena
#   ./gradlew -q cgCounter -Pout=replays/study/pv7-2026-11-15/retro.csv -Pbots=v11,v12,v13,v14,v15,v16,v17 -Pthreads=8 \
#     "-Preplays=$R/v11/gold $R/v12/gold $R/v13/gold $R/v14/gold $R/v15/gold $R/v16/gold $R/v17/gold"
# (from a worktree, R=../../../replays/arena and -Pout=../../../replays/study/...).
#
# The readings, from the main checkout's root:  sh docs/data/pv7-2026-11-15/retro.sh > docs/data/pv7-2026-11-15/retro.txt
# From a worktree:  D=../../../replays sh docs/data/pv7-2026-11-15/retro.sh > docs/data/pv7-2026-11-15/retro.txt
D=${D:-replays}
O=docs/data/pv7-2026-11-15
C=$D/study/pv7-2026-11-15/retro.csv
run() {
  echo "== $*"
  python -B -I tools/proxy_pair.py "$@"
  echo "exit $?"
  echo
}
# Each step: G6 as it would have read the candidate on the then selected version's Gold games (the frozen candidate
# plays as its current?FLAG arm did), then the forward check on the candidate's own Gold games.
for s in "v12 v11" "v13 v12" "v14 v13" "v15 v14" "v16 v15" "v17 v16"; do
  set -- $s
  run gate "$C" --candidate "$1" --control "$2" --measure "$2" --out "$O/g6-$1.json"
  run forward "$C" --candidate "$1" --control "$2" --g6 "$O/g6-$1.json" --out "$O/forward-$1.json"
done
