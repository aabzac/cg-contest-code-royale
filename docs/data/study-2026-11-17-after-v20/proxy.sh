#!/usr/bin/env bash
# The replay proxy on the development scripts (the Gold games of v11-v19, 2,211 scripts): v20 and each arm of `current`
# (with the study's pilot.patch applied) play our seat against the recorded opponents (cgCounter); proxy_scan.py pairs
# each arm with v20 by script. v20's own Gold games are G6's set for the next candidate and are not read here. Run from
# the repository root of a worktree under .claude/worktrees (the replays live in the main checkout; relative paths,
# because MSYS rewrites absolute ones in Gradle's -P arguments), with nothing else running:
#   [OUT=<csv>] bash docs/data/study-2026-11-17-after-v20/proxy.sh ARM [ARM ...]
# where an ARM is a parameter list such as RUSH_TURN=2 (',' becomes ';' in the bot spec).
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/study/after-v20-2026-11-17/proxy-dev.csv}
DOC=docs/data/study-2026-11-17-after-v20
mkdir -p "$(dirname "$OUT")"
BOTS=v20
for arm in "$@"; do BOTS="$BOTS,current?$(echo "$arm" | tr ',' ';')"; done
REPLAYS=""
for v in 11 12 13 14 15 16 17 18 19; do REPLAYS="$REPLAYS $R/arena/v$v/gold"; done
./gradlew -q cgCounter "-Pout=$OUT" "-Pbots=$BOTS" -Pthreads=8 "-Preplays=${REPLAYS# }" > "${OUT%.csv}.log" 2>&1; echo "cgCounter exit $?"
sha256sum "$OUT"
python -B -I $DOC/proxy_scan.py "$OUT" "$DOC/proxy-dev.txt" --control v20
