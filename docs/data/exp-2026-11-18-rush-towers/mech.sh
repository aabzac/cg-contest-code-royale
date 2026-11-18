#!/usr/bin/env bash
# The mechanism of the experiment's arms in local games: the study probe (docs/data/study-2026-11-09-v13-gold/probes/
# ArenaProbe.java, local mode) on 200 development maps 1 + 397 k, both seats, of v20 and of each arm of `current` against
# each opponent of OPPS, one process at a time; then the earlier study's local.py writes mech-<opponent>.txt beside this
# script. An opponent is a bot spec or one of sweep.sh's labels (rush6, rush, rushF, flood: a spec with "?" cannot name
# a directory). Run from the repository root after ./gradlew compileJava, with nothing else running:
#   [OUT=<dir>] [OPPS="rush6"] bash docs/data/exp-2026-11-18-rush-towers/mech.sh ARM [ARM ...]
# OUT is gitignored (by default replays/bench/exp-2026-11-18-rush-towers/probe). A probe directory that exists is not
# replayed. An arm's column is named after its parameters with ',' -> '_' and '=' -> '-' (local.py splits LABEL=DIR at
# the first "=").
set -u
OUT=${OUT:-replays/bench/exp-2026-11-18-rush-towers/probe}
OPPS=${OPPS:-rush6}
DOC=docs/data/exp-2026-11-18-rush-towers
mkdir -p "$OUT" build/probe-classes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
spec() {
  case "$1" in
    rush6) echo "field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6" ;;
    rush) echo "field?MINES_FIRST=0,KITE=1,TOWER_HP=700" ;;
    rushF) echo "rival1?MINES_FIRST=0,GIANTS=0" ;;
    flood) echo "rival1?GIANTS=0,TOWERS=2,INCOME=15" ;;
    *) echo "$1" ;;
  esac
}
probe() { [ -f "$OUT/$3/games.csv" ] || MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe local "$1" "$(spec "$2")" 200 1 397 "$OUT/$3" > "$OUT/$3.log" 2>&1; }
for opp in $OPPS; do
  probe v20 "$opp" "v20-vs-$opp"
  SPECS="v20=$OUT/v20-vs-$opp"
  for arm in "$@"; do
    name=$(echo "$arm" | tr ',=' '_-')
    probe "current?$arm" "$opp" "$name-vs-$opp"
    SPECS="$SPECS $name=$OUT/$name-vs-$opp"
  done
  python -B -I docs/data/study-2026-11-17-next-candidate/local.py "$DOC/mech-$opp.txt" $SPECS > /dev/null
done
sha256sum "$OUT"/*/games.csv
