#!/usr/bin/env bash
# The rival R1's calibration (2026-11-13): v15 against R0 (`rival`) and against each arm (`rival?ARM`) on the development
# seeds 1 + 397 k, both seats: the bench S on 500 maps, the arm's own LocalProfile against v15 on 500 maps, and the study
# probe (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java, local mode) of v15 against it on MAPS maps, with the
# v15 mirror and `field` probed as context. Run from the repository root after ./gradlew compileJava, nothing else running:
#   OUT=<dir> MAPS=200 bash docs/data/exp-2026-11-13-rival-forward/calib.sh ARM [ARM ...]
# Output (OUT is gitignored, by default replays/bench/exp-2026-11-13-rival-forward): calib-<name>.json (the bench report),
# profile-<name>.txt (LocalProfile), probe/<name>/ (turns.csv, events.csv, waves.csv, games.csv), and every bench line
# appended to runs.txt; a name is the arm with ',' -> '_' and '=' -> '-', "r0" for the bare rival. A series whose output
# exists is not replayed. MSYS rewrites a class path with a drive letter, hence MSYS_NO_PATHCONV.
set -u
export MSYS_NO_PATHCONV=1
OUT=${OUT:-replays/bench/exp-2026-11-13-rival-forward}
MAPS=${MAPS:-200}
mkdir -p "$OUT/probe" build/probe-classes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
run() {  # name, spec
  [ -f "$OUT/calib-$1.json" ] || ./gradlew -q bench -Pbot1=v15 "-Pbot2=$2" -Pmaps=500 -Pthreads=8 -PturnMs=50 -PseedBase=1 -PseedStride=397 "-Pout=$OUT/calib-$1.json" | head -1 | tee -a "$OUT/runs.txt"
  [ -f "$OUT/profile-$1.txt" ] || ./gradlew -q localProfile "-PbotA=$2" -PbotB=v15 -Pmaps=500 -PseedBase=1 -PseedStride=397 > "$OUT/profile-$1.txt"
  [ -f "$OUT/probe/$1/games.csv" ] || java -cp "$CP" ArenaProbe local v15 "$2" "$MAPS" 1 397 "$OUT/probe/$1"
}
[ -f "$OUT/probe/mirror/games.csv" ] || java -cp "$CP" ArenaProbe local v15 v15 "$MAPS" 1 397 "$OUT/probe/mirror"
[ -f "$OUT/probe/field/games.csv" ] || java -cp "$CP" ArenaProbe local v15 field "$MAPS" 1 397 "$OUT/probe/field"
run r0 rival
for arm in "$@"; do run "$(echo "$arm" | tr ',=' '_-')" "rival?$arm"; done
