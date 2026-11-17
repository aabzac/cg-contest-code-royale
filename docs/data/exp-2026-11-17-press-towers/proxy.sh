#!/usr/bin/env bash
# The replay proxy on the development scripts (the Gold games of v11-v18, 1,945 scripts): v19 and each arm of `current`
# play our seat against the recorded opponents (cgCounter); the study's scan.py pairs each arm with v19 by script and
# reads each phase and the script's end on all scripts (proxy-dev.txt), on the scripts of the games with a giant
# barracks (proxy-giants.txt; the study's giant-gids.txt) and on the scripts of the players who kill v19's queen most
# (proxy-killers.txt). v19's own Gold games are G6's and are not read here. Run from the repository root of a worktree
# under .claude/worktrees (the replays live in the main checkout; relative paths, because MSYS rewrites absolute ones
# in Gradle's -P arguments), with nothing else running:
#   [OUT=<csv>] bash docs/data/exp-2026-11-17-press-towers/proxy.sh ARM [ARM ...]
# where an ARM is a parameter list such as SITE_NEAR=100,PRESS_TOWER=220 (',' becomes ';' in the bot spec).
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/bench/exp-2026-11-17-press-towers/proxy-dev.csv}
DOC=docs/data/exp-2026-11-17-press-towers
STUDY=docs/data/study-2026-11-17-next-candidate
mkdir -p "$(dirname "$OUT")"
BOTS=v19
for arm in "$@"; do BOTS="$BOTS,current?$(echo "$arm" | tr ',' ';')"; done
REPLAYS=""
for v in 11 12 13 14 15 16 17 18; do REPLAYS="$REPLAYS $R/arena/v$v/gold"; done
./gradlew -q cgCounter "-Pout=$OUT" "-Pbots=$BOTS" -Pthreads=8 "-Preplays=${REPLAYS# }" > "${OUT%.csv}.log" 2>&1; echo "cgCounter exit $?"
sha256sum "$OUT"
python -B -I $STUDY/scan.py "$OUT" "$DOC/proxy-dev.txt" --control v19 --title "The experiment's arms on the replay proxy, the development scripts" > /dev/null
python -B -I $STUDY/scan.py "$OUT" "$DOC/proxy-giants.txt" --control v19 --gids $STUDY/giant-gids.txt --title "The same arms on the scripts of the games with a giant barracks" > /dev/null
python -B -I $STUDY/scan.py "$OUT" "$DOC/proxy-killers.txt" --control v19 --opps sayelr,Nagatsuka_Akiya,ChuOkupai,PACO_SponQy,Temba,yoyo_305,accorp --title "The same arms on the scripts of the players who kill v19's queen most" > /dev/null
