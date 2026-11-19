#!/usr/bin/env bash
# The replay proxy on the third-party development scripts (the Gold games of v11-v19, 2,245 scripts): v22 and each arm of
# `current` (with the study's pilot.patch applied) play our seat against the recorded opponents (cgCounter); the
# archers experiment's proxy_table.py pairs each arm with v22 by script (proxy-table.txt), and the scan of the study after
# v20 gives the detail (proxy-dev.txt). v20's and v21's scripts are the control's own play outside the giant games and
# v22's own 267 are G6's set for the next candidate: none of them is read here. Run from the repository root of a
# worktree under .claude/worktrees (the replays live in the main checkout; relative paths, because MSYS rewrites absolute
# ones in Gradle's -P arguments), with nothing else running:
#   [OUT=<csv>] [VERSUS="A:B ..."] bash docs/data/study-2026-11-19-after-v22/proxy.sh ARM [ARM ...]
# where an ARM is a parameter list such as ARCHERS=0 (',' becomes ';' in the bot spec).
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/study/after-v22-2026-11-19/proxy-dev.csv}
DOC=docs/data/study-2026-11-19-after-v22
VERSUS=${VERSUS:-}
mkdir -p "$(dirname "$OUT")"
BOTS=v22
for arm in "$@"; do BOTS="$BOTS,current?$(echo "$arm" | tr ',' ';')"; done
REPLAYS=""
for v in 11 12 13 14 15 16 17 18 19; do REPLAYS="$REPLAYS $R/arena/v$v/gold"; done
start=$(date +%s)
[ -f "$OUT" ] || { ./gradlew -q cgCounter "-Pout=$OUT" "-Pbots=$BOTS" -Pthreads=8 "-Preplays=${REPLAYS# }" > "${OUT%.csv}.log" 2>&1; echo "cgCounter exit $?, $(( $(date +%s) - start )) s"; }
sha256sum "$OUT"
python -B -I docs/data/study-2026-11-17-after-v20/proxy_scan.py "$OUT" "$DOC/proxy-dev.txt" --control v22 --title "The pilot arms on the replay proxy, the third-party scripts of v11-v19" > /dev/null
python -B -I docs/data/exp-2026-11-18-archers/proxy_table.py "$OUT" "$DOC/proxy-table.txt" --control v22 ${VERSUS:+--versus $VERSUS}
