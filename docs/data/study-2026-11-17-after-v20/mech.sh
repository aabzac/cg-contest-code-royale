#!/usr/bin/env bash
# The mechanism of the pilot's arm against the barracks-first opponent rush6
# (`field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6`): the study probe in local mode
# (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java) on 200 development maps 1 + 397 k, both seats, for v20
# and the arm, then the table of the study of 2026-11-17 before (local.py). Run from the repository root after
# `git apply docs/data/study-2026-11-17-after-v20/pilot.patch` and ./gradlew compileJava, with nothing else running:
#   OUT=<dir> [ARM=RUSH_TURN=30,RUSH_MODE=2] bash docs/data/study-2026-11-17-after-v20/mech.sh
# OUT is gitignored. A probe directory that exists is not replayed.
set -u
OUT=${OUT:?}
ARM=${ARM:-RUSH_TURN=30,RUSH_MODE=2}
OPP=${OPP:-field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6}
DOC=docs/data/study-2026-11-17-after-v20
mkdir -p "$OUT" build/probe-classes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
probe() { [ -f "$OUT/$2-vs-rush6/games.csv" ] || MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe local "$1" "$OPP" 200 1 397 "$OUT/$2-vs-rush6" > "$OUT/$2-vs-rush6.log" 2>&1; }
probe v20 v20
probe "current?$ARM" arm
# local.py splits LABEL=DIR at the first "=", so the arm is labelled "arm" (its parameters are in the header of this script's call)
python -B -I docs/data/study-2026-11-17-next-candidate/local.py "$DOC/mech-rush6.txt" "v20=$OUT/v20-vs-rush6" "arm=$OUT/arm-vs-rush6" > /dev/null
sha256sum "$OUT"/*-vs-rush6/games.csv
