#!/usr/bin/env bash
# The study probe in local mode (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java): BOT on both seats against
# OPP on the development maps BASE + 397 k, k < MAPS, traced as the arena games are. Run from the repository root after
# ./gradlew compileJava, with nothing else running:
#   OUT=<dir> [MAPS=200] [BASE=1] bash docs/data/study-2026-11-18-after-v21/probe.sh LABEL BOT OPP [LABEL BOT OPP ...]
# A probe directory that exists is not replayed. OUT is gitignored (replays/bench/study-2026-11-18-after-v21/probe).
set -u
OUT=${OUT:?}
MAPS=${MAPS:-200}
BASE=${BASE:-1}
mkdir -p "$OUT" build/probe-classes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
if [ ! -f build/probe-classes/ArenaProbe.class ] || [ docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java -nt build/probe-classes/ArenaProbe.class ]; then
  MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
fi
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
while [ $# -ge 3 ]; do
  label=$1; bot=$2; opp=$3; shift 3
  if [ ! -f "$OUT/$label/games.csv" ]; then
    start=$(date +%s)
    MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe local "$bot" "$opp" "$MAPS" "$BASE" 397 "$OUT/$label" > "$OUT/$label.log" 2>&1
    echo "$label: $bot vs $opp, $MAPS maps from $BASE, exit $?, $(( $(date +%s) - start )) s" | tee -a "$OUT/runs.txt"
  fi
done
