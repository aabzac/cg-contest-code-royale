#!/usr/bin/env bash
# After v21's Gold uploads (2026-11-18): the data of the forward check and of the arena-side measures.
#   1. the replay proxy (cgCounter) with v20 and v21 on v21's own Gold games, for tools/proxy_pair.py forward (PV7);
#   2. the v13 study's probe, unchanged (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java), on v21's five
#      uploads (the first was cut short by the second paste after 82 s and has 11 games). v20's games have not grown
#      since its probe of 2026-11-17 (295 games), which arena.py reads from replays/study/gold-v20-2026-11-17/probe-v20;
#   3. v20's answers on v21's recorded positions (cgAttribute -Pbot=v20; exit code 1 is expected, the games are not
#      v20's): the games where the rule acted are the ones that differ;
#   4. the code of the 11 games of the upload cut short (the follow tool attributes a placement when it ends), against
#      the kept copy of the artifact (exit code 0 expected).
# Run from the repository root of a worktree under .claude/worktrees after ./gradlew compileJava, with nothing else
# running:
#   bash docs/data/exp-2026-11-18-rush-towers/arena.sh
# R defaults to ../../../replays and A to ../../../artifacts (relative, because MSYS rewrites absolute Windows paths in
# Gradle's -P arguments). OUT is gitignored, by default replays/study/gold-v21-2026-11-18.
set -u
R=${R:-../../../replays}
A=${A:-../../../artifacts}
OUT=${OUT:-replays/study/gold-v21-2026-11-18}
DOC=docs/data/exp-2026-11-18-rush-towers
mkdir -p "$OUT" build/probe-classes
date
# 1. the forward check
./gradlew -q cgCounter "-Pout=$OUT/forward.csv" -Pbots=v20,v21 -Pthreads=8 "-Preplays=$R/arena/v21/gold" > "$OUT/forward.log" 2>&1; echo "cgCounter exit $?"
python -B -I tools/proxy_pair.py forward "$OUT/forward.csv" --candidate v21 --control v20 --g6 "$DOC/g6.json" --out "$DOC/forward.json" | tee "$OUT/forward.txt"; echo "proxy_pair forward exit ${PIPESTATUS[0]}"
date
# 2. the probe
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
V21=""
for u in 1 2 3 4 5; do V21="$V21 $R/arena/v21/gold/upload-0$u/games"; done
MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe 6895675,6895677,6900444,6903075,6903833 "$OUT/probe-v21" $V21 > "$OUT/probe-v21.log" 2>&1; echo "probe v21 exit $?"
date
# 3. v20's answers on v21's positions
for u in 1 2 3 4 5; do
  agent=$(python -c "print({1: 6895675, 2: 6895677, 3: 6900444, 4: 6903075, 5: 6903833}[$u])")
  ./gradlew -q cgAttribute "-Preplays=$R/arena/v21/gold/upload-0$u/games" -Pagent=$agent -Pbot=v20 > "$OUT/as-v20-upload-0$u.txt" 2>&1; echo "cgAttribute -Pbot=v20 upload $u exit $?"
done
date
# 4. the code of the upload cut short
./gradlew -q cgAttribute "-Preplays=$R/arena/v21/gold/upload-01/games" -Pagent=6895675 "-Pbot=file:$A/51884f98/Player.java" > "$OUT/code-v21-upload-01.txt" 2>&1; echo "code v21 upload 1 exit $?"
date
sha256sum "$OUT"/forward.csv "$OUT"/probe-v21/*.csv "$OUT"/as-v20-upload-0*.txt "$OUT"/code-*.txt
