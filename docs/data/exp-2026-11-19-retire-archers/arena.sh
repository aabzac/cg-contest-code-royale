#!/usr/bin/env bash
# After v23's Gold uploads (2026-11-19): the data of the forward check and of the arena-side measures.
#   1. the replay proxy (cgCounter) with v21, v22 and v23 on v23's own Gold games: v22 against v23 for
#      tools/proxy_pair.py forward (PV7; G6's control was v22), v21 beside them (v23 is v21 with the safe stand);
#   2. the v13 study's probe, unchanged (docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java), on v23's three
#      uploads (270 games). v22's games have not grown since its probe of 2026-11-19 (the manifest of its last upload was
#      fetched again before v23's first paste and holds the same 90 games), which arena.py reads from
#      replays/study/gold-v22-2026-11-19/probe-v22, with v21's from replays/study/gold-v21-2026-11-18/probe-v21 and v20's
#      from replays/study/gold-v20-2026-11-17/probe-v20;
#   3. v21's and v22's answers on v23's recorded positions (cgAttribute -Pbot=v21 and -Pbot=v22; exit code 1 is
#      expected, the games are not theirs): v21's differ where the safe stand acted, v22's where the stand acted or
#      v22's archer rule would have.
# Run from the repository root of a worktree under .claude/worktrees after ./gradlew classes, with nothing else
# running:
#   bash docs/data/exp-2026-11-19-retire-archers/arena.sh
# R defaults to ../../../replays (relative, because MSYS rewrites absolute Windows paths in Gradle's -P arguments). OUT
# is gitignored, by default replays/study/gold-v23-2026-11-19.
set -u
R=${R:-../../../replays}
OUT=${OUT:-replays/study/gold-v23-2026-11-19}
DOC=docs/data/exp-2026-11-19-retire-archers
mkdir -p "$OUT" build/probe-classes
date
# 1. the forward check
./gradlew -q cgCounter "-Pout=$OUT/forward.csv" -Pbots=v21,v22,v23 -Pthreads=8 "-Preplays=$R/arena/v23/gold" > "$OUT/forward.log" 2>&1; echo "cgCounter exit $?"
python -B -I tools/proxy_pair.py forward "$OUT/forward.csv" --candidate v23 --control v22 --g6 "$DOC/block-17/g6.json" --out "$DOC/forward.json" | tee "$OUT/forward.txt"; echo "proxy_pair forward exit ${PIPESTATUS[0]}"
date
# 2. the probe
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
V23=""
for u in 1 2 3; do V23="$V23 $R/arena/v23/gold/upload-0$u/games"; done
MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe 6911039,6911088,6911179 "$OUT/probe-v23" $V23 > "$OUT/probe-v23.log" 2>&1; echo "probe v23 exit $?"
date
# 3. v21's and v22's answers on v23's positions
for b in v21 v22; do
  for u in 1 2 3; do
    agent=$(python -c "print({1: 6911039, 2: 6911088, 3: 6911179}[$u])")
    ./gradlew -q cgAttribute "-Preplays=$R/arena/v23/gold/upload-0$u/games" -Pagent=$agent -Pbot=$b > "$OUT/as-$b-upload-0$u.txt" 2>&1; echo "cgAttribute -Pbot=$b upload $u exit $?"
  done
done
date
sha256sum "$OUT"/forward.csv "$OUT"/probe-v23/*.csv "$OUT"/as-v2*-upload-0*.txt
