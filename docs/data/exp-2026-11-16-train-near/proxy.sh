#!/usr/bin/env bash
# The replay proxy on the development scripts (the Gold games of v11-v17, 1,659 scripts): v18 and each arm of `current`
# play our seat against the recorded opponents (cgCounter); the study's scan.py pairs each arm with v18 by script and
# reads each phase on all scripts and on those still on the record. v18's own Gold games are G6's and are not read here.
# Run from the repository root of a worktree under .claude/worktrees (the replays live in the main checkout; relative
# paths, because MSYS rewrites absolute ones in Gradle's -P arguments), with nothing else running:
#   OUT=<csv> bash docs/data/exp-2026-11-16-train-near/proxy.sh ARM [ARM ...]
# where an ARM is a parameter list such as TRAIN_NEAR=1,THREAT_RADIUS=700 (',' becomes ';' in the bot spec).
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/bench/exp-2026-11-16-train-near/proxy-dev.csv}
mkdir -p "$(dirname "$OUT")"
BOTS=v18
for arm in "$@"; do BOTS="$BOTS,current?$(echo "$arm" | tr ',' ';')"; done
REPLAYS=""
for v in 11 12 13 14 15 16 17; do REPLAYS="$REPLAYS $R/arena/v$v/gold"; done
./gradlew -q cgCounter "-Pout=$OUT" "-Pbots=$BOTS" -Pthreads=8 "-Preplays=${REPLAYS# }" > "${OUT%.csv}.log" 2>&1; echo "cgCounter exit $?"
sha256sum "$OUT"
python -B -I docs/data/study-2026-11-16-next-candidate/scan.py "$OUT" "${OUT%.csv}.txt" --control v18
