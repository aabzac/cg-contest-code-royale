#!/usr/bin/env bash
# The replay proxy on the development scripts (the Gold games of v11-v16, 1,368 scripts): v17 and each arm of `current`
# play our seat against the recorded opponents (cgCounter); the study's scan.py pairs each arm with v17 by script. v17's
# own Gold games are G6's and are not read here. Run from the repository root of a worktree under .claude/worktrees
# (the replays live in the main checkout; relative paths, because MSYS rewrites absolute ones in Gradle's -P arguments):
#   OUT=<csv> bash docs/data/exp-2026-11-15-wave-lead/proxy.sh ARM [ARM ...]
# where an ARM is a parameter list such as WAVE_LEAD=2,WAVE_TOWER_HP=400 (',' becomes ';' in the bot spec).
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/bench/exp-2026-11-15-wave-lead/proxy-dev.csv}
mkdir -p "$(dirname "$OUT")"
BOTS=v17
for arm in "$@"; do BOTS="$BOTS,current?$(echo "$arm" | tr ',' ';')"; done
REPLAYS=""
for v in 11 12 13 14 15 16; do REPLAYS="$REPLAYS $R/arena/v$v/gold"; done
./gradlew -q cgCounter "-Pout=$OUT" "-Pbots=$BOTS" -Pthreads=8 "-Preplays=${REPLAYS# }" > "${OUT%.csv}.log" 2>&1; echo "cgCounter exit $?"
sha256sum "$OUT"
python -B -I docs/data/study-2026-11-15-next-candidate/scan/scan.py "$OUT" "${OUT%.csv}.txt" --control v17
