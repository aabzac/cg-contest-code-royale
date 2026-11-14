#!/usr/bin/env bash
# The measurement of v16's Gold games (2026-11-14): the v13 study's probe, unchanged
# (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java), on v16's three placements and, as the control, on v15's
# three (upload 3's directory holds 124 games, the 90 of its placement and 34 played after it; measure.py keeps the 90
# named by the placement snapshot); then v15's answers on v16's recorded positions (cgAttribute -Pbot=v15; its exit code
# 1 is expected, the games are not v15's). Run from the repository root of a checkout that can reach the arena replays,
# after ./gradlew compileJava, with nothing else running:
#   R=<the replays directory> bash docs/data/study-2026-11-14-v16-mines/probe.sh
# R defaults to ../../../replays (a worktree under .claude/worktrees of the main checkout; relative, because MSYS
# rewrites absolute Windows paths in Gradle's -P arguments). OUT is gitignored, by default
# replays/study/gold-v16-2026-11-14. MSYS also rewrites a class path that holds a drive letter, hence MSYS_NO_PATHCONV.
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/study/gold-v16-2026-11-14}
mkdir -p "$OUT" build/probe-classes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
date
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe 6881398,6881967,6882053 "$OUT/probe" "$R/arena/v16/gold/upload-01/games" "$R/arena/v16/gold/upload-02/games" "$R/arena/v16/gold/upload-03/games"
MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe 6871160,6871202,6873629 "$OUT/probe-v15" "$R/arena/v15/gold/upload-01/games" "$R/arena/v15/gold/upload-02/games" "$R/arena/v15/gold/upload-03/games"
date
for u in 1 2 3; do
  agent=$(python -c "print({1: 6881398, 2: 6881967, 3: 6882053}[$u])")
  ./gradlew -q cgAttribute "-Preplays=$R/arena/v16/gold/upload-0$u/games" -Pagent=$agent -Pbot=v15 > "$OUT/as-v15-upload-0$u.txt" 2>&1; echo "cgAttribute upload $u exit $?"
done
date
sha256sum "$OUT"/probe/*.csv "$OUT"/probe-v15/*.csv "$OUT"/as-v15-upload-0*.txt
