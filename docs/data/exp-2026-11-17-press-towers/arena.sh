#!/usr/bin/env bash
# After v20's Gold uploads (2026-11-17): the data of the forward check and of the arena-side measures.
#   1. the replay proxy (cgCounter) with v19 and v20 on v20's own Gold games, for tools/proxy_pair.py forward (PV7);
#   2. the v13 study's probe, unchanged (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java), on v20's three
#      uploads and again on v19's three (its upload 3 has 34 games more than the probe of the train-near experiment);
#   3. v19's answers on v20's recorded positions (cgAttribute -Pbot=v19; exit code 1 is expected, the games are not v19's);
#   4. the code of the games played after a placement's end (the follow tool attributes the placement's games): v20's
#      uploads 1 and 2 and v19's upload 3, each whole, against the kept copy of its artifact (exit code 0 expected).
# Run from the repository root of a worktree under .claude/worktrees after ./gradlew compileJava, with nothing else
# running:
#   bash docs/data/exp-2026-11-17-press-towers/arena.sh
# R defaults to ../../../replays and A to ../../../artifacts (relative, because MSYS rewrites absolute Windows paths in
# Gradle's -P arguments). OUT is gitignored, by default replays/study/gold-v20-2026-11-17.
set -u
R=${R:-../../../replays}
A=${A:-../../../artifacts}
OUT=${OUT:-replays/study/gold-v20-2026-11-17}
DOC=docs/data/exp-2026-11-17-press-towers
mkdir -p "$OUT" build/probe-classes
date
# 1. the forward check
./gradlew -q cgCounter "-Pout=$OUT/forward.csv" -Pbots=v19,v20 -Pthreads=8 "-Preplays=$R/arena/v20/gold" > "$OUT/forward.log" 2>&1; echo "cgCounter exit $?"
python -B -I tools/proxy_pair.py forward "$OUT/forward.csv" --candidate v20 --control v19 --g6 "$DOC/g6.json" --out "$DOC/forward.json" | tee "$OUT/forward.txt"; echo "proxy_pair forward exit ${PIPESTATUS[0]}"
date
# 2. the probes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
V20="$R/arena/v20/gold/upload-01/games $R/arena/v20/gold/upload-02/games $R/arena/v20/gold/upload-03/games"
V19="$R/arena/v19/gold/upload-01/games $R/arena/v19/gold/upload-02/games $R/arena/v19/gold/upload-03/games"
MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe 6891034,6891820,6894506 "$OUT/probe-v20" $V20 > "$OUT/probe-v20.log" 2>&1; echo "probe v20 exit $?"
MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe 6888458,6888575,6888767 "$OUT/probe-v19" $V19 > "$OUT/probe-v19.log" 2>&1; echo "probe v19 exit $?"
date
# 3. v19's answers on v20's positions
for u in 1 2 3; do
  agent=$(python -c "print({1: 6891034, 2: 6891820, 3: 6894506}[$u])")
  ./gradlew -q cgAttribute "-Preplays=$R/arena/v20/gold/upload-0$u/games" -Pagent=$agent -Pbot=v19 > "$OUT/as-v19-upload-0$u.txt" 2>&1; echo "cgAttribute -Pbot=v19 upload $u exit $?"
done
date
# 4. the code of every game P1 counts where games came after the placement
./gradlew -q cgAttribute "-Preplays=$R/arena/v20/gold/upload-01/games" -Pagent=6891034 "-Pbot=file:$A/d5f381f5/Player.java" > "$OUT/code-v20-upload-01.txt" 2>&1; echo "code v20 upload 1 exit $?"
./gradlew -q cgAttribute "-Preplays=$R/arena/v20/gold/upload-02/games" -Pagent=6891820 "-Pbot=file:$A/d5f381f5/Player.java" > "$OUT/code-v20-upload-02.txt" 2>&1; echo "code v20 upload 2 exit $?"
./gradlew -q cgAttribute "-Preplays=$R/arena/v19/gold/upload-03/games" -Pagent=6888767 "-Pbot=file:$A/1653f9f9/Player.java" > "$OUT/code-v19-upload-03.txt" 2>&1; echo "code v19 upload 3 exit $?"
date
sha256sum "$OUT"/forward.csv "$OUT"/probe-v20/*.csv "$OUT"/probe-v19/*.csv "$OUT"/as-v19-upload-0*.txt "$OUT"/code-*.txt
