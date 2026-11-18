#!/usr/bin/env bash
# The replay proxy on the development scripts (the Gold games of v11-v19, 2,245 scripts: the third-party scripts): v21
# and each arm of `current` play our seat against the recorded opponents (cgCounter); the scan of the study after v20
# pairs each arm with v21 by script in detail (proxy-dev.txt) and proxy_table.py gives the bar's measures an arm
# (proxy-table.txt), with V less H and each other pair named in VERSUS. v20's scripts are the control's own play (the
# home-script bias) and v21's own Gold games are G6's: neither is read here. Run from the repository root of a worktree
# under .claude/worktrees (the replays live in the main checkout; relative paths, because MSYS rewrites absolute ones in
# Gradle's -P arguments), with nothing else running:
#   [OUT=<csv>] [VERSUS="A:B ..."] bash docs/data/exp-2026-11-18-archers/proxy.sh ARM [ARM ...]
# where an ARM is a parameter list such as ARCHERS=1,ARCHER_HOLD=1 (',' becomes ';' in the bot spec).
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/bench/exp-2026-11-18-archers/proxy-dev.csv}
DOC=docs/data/exp-2026-11-18-archers
VERSUS=${VERSUS:-}
mkdir -p "$(dirname "$OUT")"
BOTS=v21
for arm in "$@"; do BOTS="$BOTS,current?$(echo "$arm" | tr ',' ';')"; done
REPLAYS=""
for v in 11 12 13 14 15 16 17 18 19; do REPLAYS="$REPLAYS $R/arena/v$v/gold"; done
start=$(date +%s)
[ -f "$OUT" ] || { ./gradlew -q cgCounter "-Pout=$OUT" "-Pbots=$BOTS" -Pthreads=8 "-Preplays=${REPLAYS# }" > "${OUT%.csv}.log" 2>&1; echo "cgCounter exit $?, $(( $(date +%s) - start )) s"; }
sha256sum "$OUT"
python -B -I docs/data/study-2026-11-17-after-v20/proxy_scan.py "$OUT" "$DOC/proxy-dev.txt" --control v21 --title "The experiment's arms on the replay proxy, the development scripts of v11-v19" > /dev/null
python -B -I $DOC/proxy_table.py "$OUT" "$DOC/proxy-table.txt" --control v21 ${VERSUS:+--versus $VERSUS}
