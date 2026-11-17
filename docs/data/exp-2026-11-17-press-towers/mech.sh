#!/usr/bin/env bash
# The mechanism of the experiment's arms in local games: the study probe (docs/data/study-2026-11-09-v13-gold/probes/
# ArenaProbe.java, local mode) on 200 development maps 1 + 397 k, both seats, of v19 and of each arm of `current` against
# each opponent of OPPS, one process at a time; then the study's local.py writes mech-<opponent>.txt beside this script.
# With TIME=1 also the worst turn: legScan of v19 and of each arm against the flood opponent on 60 maps at 2 threads
# (time.txt). An opponent is a bot spec, or the label "flood" for rival1?GIANTS=0,TOWERS=2,INCOME=15 (a spec with "?"
# cannot name a directory). Run from the repository root after ./gradlew compileJava, with nothing else running:
#   [OUT=<dir>] [OPPS="flood rival1"] [TIME=1] bash docs/data/exp-2026-11-17-press-towers/mech.sh ARM [ARM ...]
# OUT is gitignored (by default replays/bench/exp-2026-11-17-press-towers/probe). A probe directory that exists is not
# replayed.
set -u
OUT=${OUT:-replays/bench/exp-2026-11-17-press-towers/probe}
OPPS=${OPPS:-flood rival1}
TIME=${TIME:-0}
DOC=docs/data/exp-2026-11-17-press-towers
STUDY=docs/data/study-2026-11-17-next-candidate
FLOOD="rival1?GIANTS=0,TOWERS=2,INCOME=15"
mkdir -p "$OUT" build/probe-classes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
spec() { if [ "$1" = flood ]; then echo "$FLOOD"; else echo "$1"; fi; }
probe() { [ -f "$OUT/$3/games.csv" ] || MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe local "$1" "$(spec "$2")" 200 1 397 "$OUT/$3" > "$OUT/$3.log" 2>&1; }
for opp in $OPPS; do
  probe v19 "$opp" "v19-vs-$opp"
  SPECS="v19=$OUT/v19-vs-$opp"
  for arm in "$@"; do
    name=$(echo "$arm" | tr ',=' '_-')
    probe "current?$arm" "$opp" "$name-vs-$opp"
    SPECS="$SPECS $name=$OUT/$name-vs-$opp"
  done
  python -B -I $STUDY/local.py "$DOC/mech-$opp.txt" $SPECS > /dev/null
done
sha256sum "$OUT"/*/games.csv
if [ "$TIME" = 1 ]; then
  mkdir -p "$OUT/leg"
  {
    echo "The worst turn (legScan against the flood opponent, 60 maps 110000.., both seats, 2 threads; max play() after turn 0, ms):"
    for bot in v19 "$@"; do
      [ "$bot" = v19 ] && b=v19 || b="current?$bot"
      name=$(echo "$bot" | tr ',=' '_-')
      ./gradlew -q legScan "-Pbot=$b" "-Popp=$FLOOD" -Pmaps=60 -PseedBase=110000 -Pthreads=2 "-Pout=$OUT/leg/$name" > "$OUT/leg/$name.log" 2>&1
      echo "$b: $(grep -h "max play()" "$OUT/leg/$name"/*summary.txt | head -1 | sed 's/^ *//')"
    done
  } | tee "$DOC/time.txt"
fi
