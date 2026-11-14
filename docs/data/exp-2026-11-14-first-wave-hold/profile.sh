#!/usr/bin/env bash
# Mechanism profiles of v16 and of the first-wave arms of `current` (2026-11-14, Gold; the dead-turns experiment's script with v16 as the baseline): the study's probe in its local mode
# (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java), each bot on both seats against v16 (the mirror), rival1,
# rival and field on the development seeds 1 + 397 k, k < MAPS. Run from the repository root after ./gradlew compileJava,
# with nothing else running:
#   OUT=<directory> MAPS=200 OPPS="v16 rival1" bash docs/data/exp-2026-11-14-first-wave-hold/profile.sh ARM [ARM ...]
# where an ARM is a parameter list such as WAVE_HOLD=500. OUT is gitignored, by default
# replays/bench/exp-2026-11-14-first-wave-hold/profiles; a profile is a directory named after its arm (',' -> '_', '=' -> '-')
# and opponent, with the probe's turns.csv, events.csv, waves.csv and games.csv; v16's own profiles are written once
# (v16-<opponent>). MSYS rewrites a class path that holds a drive letter, hence MSYS_NO_PATHCONV.
set -u
export MSYS_NO_PATHCONV=1
OUT=${OUT:-replays/bench/exp-2026-11-14-first-wave-hold/profiles}
MAPS=${MAPS:-200}
mkdir -p "$OUT" build/probe-classes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
prof() { [ -f "$OUT/$3/games.csv" ] || java -cp "$CP" ArenaProbe local "$1" "$2" "$MAPS" 1 397 "$OUT/$3"; }
OPPS=${OPPS:-"v16 rival1 rival field"}
for opp in $OPPS; do prof v16 "$opp" "v16-$opp"; done
for arm in "$@"; do
  name=$(echo "$arm" | tr ',=' '_-')
  for opp in $OPPS; do prof "current?$arm" "$opp" "$name-$opp"; done
done
