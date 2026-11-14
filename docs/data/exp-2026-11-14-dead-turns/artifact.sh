#!/usr/bin/env bash
# The v16 artifact (2026-11-14): `./gradlew submit` twice (the bytes must agree), both procCheck series (the artifact as a
# process against v01 and against boss, compared command for command with the in-process `current`), and playsAs for v16.
# Run from the repository root with nothing else running:
#   bash docs/data/exp-2026-11-14-dead-turns/artifact.sh
# Output (gitignored): <R>/artifact/{submit-1.txt,submit-2.txt,Player-1.java,Player-2.java,procCheck-v01.txt,procCheck-boss.txt,playsAs.txt}.
set -u
R=replays/bench/exp-2026-11-14-dead-turns
OUT=$R/artifact
mkdir -p "$OUT"
date
./gradlew -q submit > "$OUT/submit-1.txt" 2>&1; echo "submit exit $?" >> "$OUT/submit-1.txt"
cp build/submit/Player.java "$OUT/Player-1.java"
./gradlew -q submit > "$OUT/submit-2.txt" 2>&1; echo "submit exit $?" >> "$OUT/submit-2.txt"
cp build/submit/Player.java "$OUT/Player-2.java"
sha256sum "$OUT/Player-1.java" "$OUT/Player-2.java"
cmp "$OUT/Player-1.java" "$OUT/Player-2.java" && echo "the two builds agree byte for byte"
grep -i "chars\|build=\|sha256" "$OUT/submit-2.txt" | cut -c1-400
date
./gradlew -q procCheck -Popp=v01 -Pgames=100 -PseedBase=5000 > "$OUT/procCheck-v01.txt" 2>&1; echo "procCheck v01 exit $?" >> "$OUT/procCheck-v01.txt"
date
./gradlew -q procCheck -Popp=boss -Pgames=100 -PseedBase=6000 > "$OUT/procCheck-boss.txt" 2>&1; echo "procCheck boss exit $?" >> "$OUT/procCheck-boss.txt"
date
./gradlew -q playsAs -Pfile=build/submit/Player.java -Pas=v16 > "$OUT/playsAs.txt" 2>&1; echo "playsAs exit $?" >> "$OUT/playsAs.txt"
tail -3 "$OUT/procCheck-v01.txt" "$OUT/procCheck-boss.txt" "$OUT/playsAs.txt" | cut -c1-600
date
