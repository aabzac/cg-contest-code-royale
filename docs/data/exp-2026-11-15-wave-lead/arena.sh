#!/usr/bin/env bash
# After v18's Gold uploads (2026-11-16): the data of the forward check and of the arena-side measures.
#   1. the replay proxy (cgCounter) with v17 and v18 on v18's own Gold games, for tools/proxy_pair.py forward (PV7);
#   2. the v13 study's probe, unchanged (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java), on v18's three
#      uploads (v17's probe is the v17 study's, replays/study/gold-v17-2026-11-14/probe-v17 in the main checkout);
#   3. v17's answers on v18's recorded positions (cgAttribute -Pbot=v17; exit code 1 is expected, the games are not v17's).
# Run from the repository root of a worktree under .claude/worktrees after ./gradlew compileJava, with nothing else
# running:
#   bash docs/data/exp-2026-11-15-wave-lead/arena.sh
# R defaults to ../../../replays (relative, because MSYS rewrites absolute Windows paths in Gradle's -P arguments). OUT
# is gitignored, by default replays/study/gold-v18-2026-11-16.
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/study/gold-v18-2026-11-16}
DOC=docs/data/exp-2026-11-15-wave-lead
mkdir -p "$OUT" build/probe-classes
date
# 1. the forward check
./gradlew -q cgCounter "-Pout=$OUT/forward.csv" -Pbots=v17,v18 -Pthreads=8 "-Preplays=$R/arena/v18/gold" > "$OUT/forward.log" 2>&1; echo "cgCounter exit $?"
python -B -I tools/proxy_pair.py forward "$OUT/forward.csv" --candidate v18 --control v17 --g6 "$DOC/g6.json" --out "$DOC/forward.json" | tee "$OUT/forward.txt"; echo "proxy_pair forward exit ${PIPESTATUS[0]}"
date
# 2. the probe
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
V18="$R/arena/v18/gold/upload-01/games $R/arena/v18/gold/upload-02/games $R/arena/v18/gold/upload-03/games"
MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe 6885898,6885932,6886131 "$OUT/probe-v18" $V18 > "$OUT/probe-v18.log" 2>&1; echo "probe exit $?"
date
# 3. v17's answers on v18's positions
for u in 1 2 3; do
  agent=$(python -c "print({1: 6885898, 2: 6885932, 3: 6886131}[$u])")
  ./gradlew -q cgAttribute "-Preplays=$R/arena/v18/gold/upload-0$u/games" -Pagent=$agent -Pbot=v17 > "$OUT/as-v17-upload-0$u.txt" 2>&1; echo "cgAttribute upload $u exit $?"
done
date
sha256sum "$OUT"/forward.csv "$OUT"/probe-v18/*.csv "$OUT"/as-v17-upload-0*.txt
