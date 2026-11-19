#!/usr/bin/env bash
# After v22's Gold uploads (2026-11-19): the data of the forward check and of the arena-side measures.
#   1. the replay proxy (cgCounter) with v21 and v22 on v22's own Gold games, for tools/proxy_pair.py forward (PV7);
#   2. the v13 study's probe, unchanged (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java), on v22's three
#      uploads (270 games). v21's games have not grown since its probe of 2026-11-18 (371 games; the manifest of its last
#      upload was fetched again before v22's first paste and holds the same 90 games), which arena.py reads from
#      replays/study/gold-v21-2026-11-18/probe-v21, with v20's from replays/study/gold-v20-2026-11-17/probe-v20;
#   3. v21's answers on v22's recorded positions (cgAttribute -Pbot=v21; exit code 1 is expected, the games are not
#      v21's): the games where the rule acted are the ones that differ.
# Run from the repository root of a worktree under .claude/worktrees after ./gradlew classes, with nothing else
# running:
#   bash docs/data/exp-2026-11-18-archers/arena.sh
# R defaults to ../../../replays (relative, because MSYS rewrites absolute Windows paths in Gradle's -P arguments). OUT
# is gitignored, by default replays/study/gold-v22-2026-11-19.
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/study/gold-v22-2026-11-19}
DOC=docs/data/exp-2026-11-18-archers
mkdir -p "$OUT" build/probe-classes
date
# 1. the forward check
./gradlew -q cgCounter "-Pout=$OUT/forward.csv" -Pbots=v21,v22 -Pthreads=8 "-Preplays=$R/arena/v22/gold" > "$OUT/forward.log" 2>&1; echo "cgCounter exit $?"
python -B -I tools/proxy_pair.py forward "$OUT/forward.csv" --candidate v22 --control v21 --g6 "$DOC/g6.json" --out "$DOC/forward.json" | tee "$OUT/forward.txt"; echo "proxy_pair forward exit ${PIPESTATUS[0]}"
date
# 2. the probe
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
V22=""
for u in 1 2 3; do V22="$V22 $R/arena/v22/gold/upload-0$u/games"; done
MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe 6906593,6906628,6908887 "$OUT/probe-v22" $V22 > "$OUT/probe-v22.log" 2>&1; echo "probe v22 exit $?"
date
# 3. v21's answers on v22's positions
for u in 1 2 3; do
  agent=$(python -c "print({1: 6906593, 2: 6906628, 3: 6908887}[$u])")
  ./gradlew -q cgAttribute "-Preplays=$R/arena/v22/gold/upload-0$u/games" -Pagent=$agent -Pbot=v21 > "$OUT/as-v21-upload-0$u.txt" 2>&1; echo "cgAttribute -Pbot=v21 upload $u exit $?"
done
date
sha256sum "$OUT"/forward.csv "$OUT"/probe-v22/*.csv "$OUT"/as-v21-upload-0*.txt
