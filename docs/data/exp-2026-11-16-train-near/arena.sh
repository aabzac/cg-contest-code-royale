#!/usr/bin/env bash
# After v19's Gold uploads (2026-11-16): the data of the forward check and of the arena-side measures.
#   1. the replay proxy (cgCounter) with v18 and v19 on v19's own Gold games, for tools/proxy_pair.py forward (PV7);
#   2. the v13 study's probe, unchanged (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java), on v19's three
#      uploads and again on v18's three (its upload 3 has two games more than the probe of the wave-lead experiment);
#   3. v18's answers on v19's recorded positions (cgAttribute -Pbot=v18; exit code 1 is expected, the games are not v18's).
# Run from the repository root of a worktree under .claude/worktrees after ./gradlew compileJava, with nothing else
# running:
#   bash docs/data/exp-2026-11-16-train-near/arena.sh
# R defaults to ../../../replays (relative, because MSYS rewrites absolute Windows paths in Gradle's -P arguments). OUT
# is gitignored, by default replays/study/gold-v19-2026-11-16.
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/study/gold-v19-2026-11-16}
DOC=docs/data/exp-2026-11-16-train-near
mkdir -p "$OUT" build/probe-classes
date
# 1. the forward check
./gradlew -q cgCounter "-Pout=$OUT/forward.csv" -Pbots=v18,v19 -Pthreads=8 "-Preplays=$R/arena/v19/gold" > "$OUT/forward.log" 2>&1; echo "cgCounter exit $?"
python -B -I tools/proxy_pair.py forward "$OUT/forward.csv" --candidate v19 --control v18 --g6 "$DOC/g6.json" --out "$DOC/forward.json" | tee "$OUT/forward.txt"; echo "proxy_pair forward exit ${PIPESTATUS[0]}"
date
# 2. the probes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
V19="$R/arena/v19/gold/upload-01/games $R/arena/v19/gold/upload-02/games $R/arena/v19/gold/upload-03/games"
V18="$R/arena/v18/gold/upload-01/games $R/arena/v18/gold/upload-02/games $R/arena/v18/gold/upload-03/games"
MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe 6888458,6888575,6888767 "$OUT/probe-v19" $V19 > "$OUT/probe-v19.log" 2>&1; echo "probe v19 exit $?"
MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe 6885898,6885932,6886131 "$OUT/probe-v18" $V18 > "$OUT/probe-v18.log" 2>&1; echo "probe v18 exit $?"
date
# 3. v18's answers on v19's positions
for u in 1 2 3; do
  agent=$(python -c "print({1: 6888458, 2: 6888575, 3: 6888767}[$u])")
  ./gradlew -q cgAttribute "-Preplays=$R/arena/v19/gold/upload-0$u/games" -Pagent=$agent -Pbot=v18 > "$OUT/as-v18-upload-0$u.txt" 2>&1; echo "cgAttribute upload $u exit $?"
done
date
sha256sum "$OUT"/forward.csv "$OUT"/probe-v19/*.csv "$OUT"/probe-v18/*.csv "$OUT"/as-v18-upload-0*.txt
