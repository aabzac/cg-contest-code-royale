#!/usr/bin/env bash
# The retirement of the flags v16 does not use (2026-11-14): current at its defaults must repeat v16 game for game.
# From the repository root, nothing else running:
#   OUT=<directory> bash docs/data/exp-2026-11-14-retire-flags/verify.sh
# 1. the identity on the 100 development maps 1 + 397 k (tools/freeze.py's series) and on 2000 of them: the bench of
#    v16 against v16 (the mirror) and of current against v16, compared game for game by identity.py beside this file;
# 2. ./gradlew submit (the artifact's size, sha256, build and config ids), playsAs -Pas=v16 on the artifact,
#    procCheck against v01 and boss on 30 maps each (the short series of tools/freeze.py).
set -u
OUT=${OUT:-replays/bench/exp-2026-11-14-retire-flags}
mkdir -p "$OUT"
HERE=$(dirname "$0")
date
for maps in 100 2000; do
  ./gradlew -q bench -Pbot1=v16 -Pbot2=v16 -Pmaps=$maps -Pthreads=8 -PturnMs=50 -PseedBase=1 -PseedStride=397 "-Pout=$OUT/mirror-$maps.json" > "$OUT/mirror-$maps.log" 2>&1; echo "mirror $maps exit $?"
  ./gradlew -q bench -Pbot1=current -Pbot2=v16 -Pmaps=$maps -Pthreads=8 -PturnMs=50 -PseedBase=1 -PseedStride=397 "-Pout=$OUT/identity-$maps.json" > "$OUT/identity-$maps.log" 2>&1; echo "identity $maps exit $?"
  python -I "$HERE/identity.py" "$OUT/mirror-$maps.json" "$OUT/identity-$maps.json"; echo "compare $maps exit $?"
done
date
./gradlew -q submit > "$OUT/submit.log" 2>&1; echo "submit exit $?"; grep -E "chars|sha256|build|config" "$OUT/submit.log" | head -n 8
./gradlew -q playsAs -Pfile=build/submit/Player.java -Pas=v16 > "$OUT/playsas.log" 2>&1; echo "playsAs exit $?"; tail -n 1 "$OUT/playsas.log"
date
./gradlew -q procCheck -Popp=v01 -Pgames=30 -PseedBase=5000 > "$OUT/proccheck-v01.log" 2>&1; echo "procCheck v01 exit $?"; tail -n 3 "$OUT/proccheck-v01.log"
./gradlew -q procCheck -Popp=boss -Pgames=30 -PseedBase=6000 > "$OUT/proccheck-boss.log" 2>&1; echo "procCheck boss exit $?"; tail -n 3 "$OUT/proccheck-boss.log"
date
sha256sum build/submit/Player.java
