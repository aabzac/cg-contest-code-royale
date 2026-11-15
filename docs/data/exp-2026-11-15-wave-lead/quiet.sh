#!/usr/bin/env bash
# Quiet repeats for G0: each given bench report is played again at 2 threads (the same bots, maps, seeds and turn limit,
# read from the report) into <report>-quiet.json; then the late-hold experiment's same_games.py says whether the repeat
# holds the same games and lists both runs' slow turns, timeouts and errors. Run from the repository root with nothing
# else running:
#   bash docs/data/exp-2026-11-15-wave-lead/quiet.sh REPORT.json [REPORT.json ...]
# A repeat that exists is not replayed.
set -u
PAIRS=""
for rep in "$@"; do
  q="${rep%.json}-quiet.json"
  if [ ! -f "$q" ]; then
    # one argument a line; Python on Windows ends its lines with CR LF, and the CR would join the argument
    mapfile -t A < <(python -B -I docs/data/exp-2026-11-15-wave-lead/quiet_args.py "$rep" | tr -d '\r')
    ./gradlew -q bench "${A[@]}" -Pthreads=2 "-Pout=$q" | head -1
  fi
  PAIRS="$PAIRS $rep $q"
done
python -B -I docs/data/exp-2026-11-05-late-hold/same_games.py $PAIRS
