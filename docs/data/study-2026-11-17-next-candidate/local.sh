#!/usr/bin/env bash
# The mechanism of the pilot's arms in local games (the script of the study of 2026-11-16 with v19 as the control): the study probe (docs/data/study-2026-11-09-v13-gold/probes/
# ArenaProbe.java, local mode) on 200 development maps 1 + 397 k, both seats, of the control and of each arm of `current`
# against each opponent, one process at a time; then local.py's table per opponent. Run from the repository root after
# ./gradlew compileJava, with nothing else running:
#   OUT=<dir> [OPPS="rival1 v19"] [CTRL=v19] bash docs/data/study-2026-11-17-next-candidate/local.sh ARM [ARM ...]
# OUT is gitignored. A probe directory that exists is not replayed.
set -u
OUT=${OUT:?}
OPPS=${OPPS:-rival1 v19}
CTRL=${CTRL:-v19}
mkdir -p "$OUT" build/probe-classes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
probe() { [ -f "$OUT/$3/games.csv" ] || MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe local "$1" "$2" 200 1 397 "$OUT/$3" > "$OUT/$3.log" 2>&1; }
for opp in $OPPS; do
  probe "$CTRL" "$opp" "$CTRL-vs-$opp"
  SPECS="$CTRL=$OUT/$CTRL-vs-$opp"
  for arm in "$@"; do
    name=$(echo "$arm" | tr ',=' '_-')
    probe "current?$arm" "$opp" "$name-vs-$opp"
    SPECS="$SPECS $name=$OUT/$name-vs-$opp"
  done
  python -B -I docs/data/study-2026-11-17-next-candidate/local.py "$OUT/local-$opp.txt" $SPECS > /dev/null
done
sha256sum "$OUT"/*/games.csv
