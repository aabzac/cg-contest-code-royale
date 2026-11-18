#!/usr/bin/env bash
# The mechanism of the experiment's arms in local games: the study probe (docs/data/study-2026-11-09-v13-gold/probes/
# ArenaProbe.java, local mode) on 200 development maps BASE + 397 k, both seats, of v21 and of each arm of `current`
# against each opponent of OPPS, one process at a time; then the study's oppprofile.py writes mech-<opponent>.txt beside
# this script. An opponent is a bot spec or one of sweep.sh's labels (gboom, gboom4, gboomN, flood, rush6: a spec with "?" cannot name a
# directory). Run from the repository root after ./gradlew classes, with nothing else running:
#   [OUT=<dir>] [BASE=5] [OPPS="gboom"] bash docs/data/exp-2026-11-18-archers/mech.sh ARM [ARM ...]
# OUT is gitignored (by default replays/bench/exp-2026-11-18-archers/probe). A probe directory that exists is not
# replayed. An arm's column is named after its parameters with ',' -> '_' and '=' -> '-' (oppprofile.py splits LABEL=DIR
# at the last "=").
set -u
OUT=${OUT:-replays/bench/exp-2026-11-18-archers/probe}
OPPS=${OPPS:-gboom}
BASE=${BASE:-5}
DOC=docs/data/exp-2026-11-18-archers
mkdir -p "$OUT" build/probe-classes
GSON=$(cygpath -m "$(ls "$HOME"/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/*/*/gson-*.jar | grep -v sources | head -1)")
MSYS_NO_PATHCONV=1 javac -encoding UTF-8 -cp "build/classes/java/main;$GSON" -d build/probe-classes docs/data/study-2026-11-09-v13-gold/probes/ArenaProbe.java || exit 1
CP="build/probe-classes;build/classes/java/main;build/resources/main;$GSON"
spec() {
  case "$1" in
    gboom) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50" ;;
    flood) echo "rival1?GIANTS=0,TOWERS=2,INCOME=15" ;;
    rush6) echo "field?MINES_FIRST=0,KITE=1,TOWER_HP=700,MINES=1,TOWERS=6" ;;
    gboom4) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=4" ;;
    gboomN) echo "rival1?TOWERS=2,INCOME=15,GIANT_TURN=50,GIANTS_MAX=0" ;;
    *) echo "$1" ;;
  esac
}
probe() { [ -f "$OUT/$3/games.csv" ] || MSYS_NO_PATHCONV=1 java -cp "$CP" ArenaProbe local "$1" "$(spec "$2")" 200 "$BASE" 397 "$OUT/$3" > "$OUT/$3.log" 2>&1; }
for opp in $OPPS; do
  probe v21 "$opp" "v21-vs-$opp-$BASE"
  SPECS="v21=$OUT/v21-vs-$opp-$BASE"
  for arm in "$@"; do
    name=$(echo "$arm" | tr ',=' '_-')
    probe "current?$arm" "$opp" "$name-vs-$opp-$BASE"
    SPECS="$SPECS current?$arm=$OUT/$name-vs-$opp-$BASE"
  done
  python -B -I docs/data/study-2026-11-18-after-v21/oppprofile.py "$DOC/mech-$opp.txt" $SPECS > /dev/null
done
sha256sum "$OUT"/*/games.csv
