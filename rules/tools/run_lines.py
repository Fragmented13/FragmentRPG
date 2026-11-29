"""One line for each of the first n runs of a party, as the model plays them from Rng(77) with two fails allowed:
the party, the run's number, stages cleared, the stages lost at, potions bought and the minutes in full precision.
The Java port must give the same lines (RunLinesTest).

    python3 rules/tools/run_lines.py [n=300] > rules/traces/run_lines.txt"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_v0 as R

n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
for kind in R.PARTIES:
    rng = R.Rng(77)
    for i in range(1, n + 1):
        r = R.run(kind, rng, 2)
        print("%s %d %d %s %d %r" % (kind, i, r["cleared"], ",".join(str(s) for s in r["lost_at"]) or "-", r["bought"], r["mins"]))
