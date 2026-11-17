#!/usr/bin/env bash
# The mechanism of the pilot's arms against the flood opponent (`rival1?GIANTS=0,TOWERS=2,INCOME=15`): the study probe in
# local mode (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java) on 200 development maps 1 + 397 k, both seats,
# for v19 and each arm, then local.py's table. local.sh names its probe directories after the opponent's spec, which
# this opponent's cannot be (the "?" and the commas), hence the labels. Run from the repository root after
# `git apply docs/data/study-2026-11-17-next-candidate/pilot.patch` and ./gradlew compileJava, with nothing else running:
#   OUT=<dir> bash docs/data/study-2026-11-17-next-candidate/flood-probe.sh
# OUT is gitignored. A probe directory that exists is not replayed.
set -u
OUT=${OUT:?}
FLOOD=${FLOOD:-rival1?GIANTS=0,TOWERS=2,INCOME=15}
mkdir -p "$OUT" build/probe-classes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
probe() { [ -f "$OUT/$2-vs-flood/games.csv" ] || MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe local "$1" "$FLOOD" 200 1 397 "$OUT/$2-vs-flood" > "$OUT/$2-vs-flood.log" 2>&1; }
probe v19 v19
probe "current?PRESS_TOWER=220,PRESS_MODE=5,PRESS_MINES=4" T
probe "current?SITE_NEAR=100" S
probe "current?SITE_NEAR=100,PRESS_TOWER=220,PRESS_MODE=5,PRESS_MINES=4" ST
probe "current?KITE_SIM_TOP=16" K16
python -B -I docs/data/study-2026-11-17-next-candidate/local.py "$OUT/local-flood.txt" "v19=$OUT/v19-vs-flood" "T=$OUT/T-vs-flood" "S=$OUT/S-vs-flood" "S+T=$OUT/ST-vs-flood" "KITE_SIM_TOP-16=$OUT/K16-vs-flood" > /dev/null
sha256sum "$OUT"/*-vs-flood/games.csv
