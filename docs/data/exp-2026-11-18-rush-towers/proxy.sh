#!/usr/bin/env bash
# The replay proxy on the development scripts (the Gold games of v11-v19, 2,245 scripts): v20 and each arm of `current`
# play our seat against the recorded opponents (cgCounter); the study's proxy_scan.py pairs each arm with v20 by script
# in detail (proxy-dev.txt) and proxy_table.py gives one line an arm (proxy-table.txt). v20's own Gold games are G6's and
# are not read here. Run from the repository root of a worktree under .claude/worktrees (the replays live in the main
# checkout; relative paths, because MSYS rewrites absolute ones in Gradle's -P arguments), with nothing else running:
#   [OUT=<csv>] bash docs/data/exp-2026-11-18-rush-towers/proxy.sh ARM [ARM ...]
# where an ARM is a parameter list such as RUSH_MODE=2 (',' becomes ';' in the bot spec).
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/bench/exp-2026-11-18-rush-towers/proxy-dev.csv}
DOC=docs/data/exp-2026-11-18-rush-towers
STUDY=docs/data/study-2026-11-17-after-v20
mkdir -p "$(dirname "$OUT")"
BOTS=v20
for arm in "$@"; do BOTS="$BOTS,current?$(echo "$arm" | tr ',' ';')"; done
REPLAYS=""
for v in 11 12 13 14 15 16 17 18 19; do REPLAYS="$REPLAYS $R/arena/v$v/gold"; done
./gradlew -q cgCounter "-Pout=$OUT" "-Pbots=$BOTS" -Pthreads=8 "-Preplays=${REPLAYS# }" > "${OUT%.csv}.log" 2>&1; echo "cgCounter exit $?"
sha256sum "$OUT"
python -B -I $STUDY/proxy_scan.py "$OUT" "$DOC/proxy-dev.txt" --control v20 --title "The experiment's arms on the replay proxy" > /dev/null
python -B -I $DOC/proxy_table.py "$DOC/proxy-table.txt" "$OUT"
