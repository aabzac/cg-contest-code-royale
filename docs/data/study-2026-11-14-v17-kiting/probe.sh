#!/usr/bin/env bash
# The measurement of v17's Gold games (2026-11-14), the data for measure.py:
#   1. the v13 study's probe, unchanged (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java), on v17's three
#      placements and, as the control, on v16's three (the v16 study's run is repeated: its sha256 is in that README);
#   2. v16's answers on v17's recorded positions (cgAttribute -Pbot=v16; exit code 1 is expected, the games are not v16's);
#   3. the replay proxy (cgCounter) with v16 and v17 on the scripts of both versions' placements;
#   4. the same probe on local games of v17 and of v16 against v16, rival1, rival and field (200 development maps
#      1 + 397 k, both seats; one process at a time, so the rollout's 15 ms fallback never meets a busy processor).
# Run from the repository root of a checkout that can reach the arena replays, after ./gradlew compileJava, with
# nothing else running:
#   R=<the replays directory> bash docs/data/study-2026-11-14-v17-kiting/probe.sh
# R defaults to ../../../replays (a worktree under .claude/worktrees of the main checkout; relative, because MSYS
# rewrites absolute Windows paths in Gradle's -P arguments). OUT is gitignored, by default
# replays/study/gold-v17-2026-11-14. MSYS also rewrites a class path that holds a drive letter, hence MSYS_NO_PATHCONV.
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/study/gold-v17-2026-11-14}
mkdir -p "$OUT" build/probe-classes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
date
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
V17="$R/arena/v17/gold/upload-01/games $R/arena/v17/gold/upload-02/games $R/arena/v17/gold/upload-03/games"
V16="$R/arena/v16/gold/upload-01/games $R/arena/v16/gold/upload-02/games $R/arena/v16/gold/upload-03/games"
# 1. the probe
MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe 6882833,6882862,6882887 "$OUT/probe-v17" $V17
MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe 6881398,6881967,6882053 "$OUT/probe-v16" $V16
date
# 2. v16's answers on v17's positions
for u in 1 2 3; do
  agent=$(python -c "print({1: 6882833, 2: 6882862, 3: 6882887}[$u])")
  ./gradlew -q cgAttribute "-Preplays=$R/arena/v17/gold/upload-0$u/games" -Pagent=$agent -Pbot=v16 > "$OUT/as-v16-upload-0$u.txt" 2>&1; echo "cgAttribute upload $u exit $?"
done
date
# 3. the proxy on both versions' scripts
./gradlew -q cgCounter "-Pout=$OUT/proxy.csv" -Pbots=v16,v17 -Pwho=aabzac -Pthreads=8 "-Preplays=$V17 $V16" > "$OUT/proxy.log" 2>&1; echo "cgCounter exit $?"
date
# 4. the local games
for bot in v17 v16; do
  for opp in v16 rival1 rival field; do
    MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe local "$bot" "$opp" 200 1 397 "$OUT/local-$bot-vs-$opp"
  done
done
date
sha256sum "$OUT"/probe-v1[67]/*.csv "$OUT"/as-v16-upload-0*.txt "$OUT"/proxy.csv "$OUT"/local-*/*.csv
