"""The bench arguments that repeat a report's series (quiet.sh): its bots, maps, seeds and turn limit, one a line."""
import json
import sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
for a in ("-Pbot1=%s" % d["botA"], "-Pbot2=%s" % d["botB"], "-Pmaps=%d" % d["maps"], "-PseedBase=%d" % d["seedBase"],
          "-PseedStride=%d" % d["seedStride"], "-PturnMs=%d" % d["turnMs"]):
    print(a)
