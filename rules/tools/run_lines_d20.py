"""One line for each of the first n runs of a party, as the d20 model plays them from Rng(77) with two fails
allowed: the party, the run's number, stages cleared, the stages lost at, potions bought and the minutes in full
precision. The Java rules must give the same lines (d20's TablesTest).

    python3 rules/tools/run_lines_d20.py [n=300] > rules/traces/d20/run_lines.txt"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M

n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
for kind in M.PARTIES:
    rng = M.Rng(77)
    for i in range(1, n + 1):
        r = M.run(kind, rng, 2)
        print("%s %d %d %s %d %r" % (kind, i, r["cleared"], ",".join(str(s) for s in r["lost_at"]) or "-", r["bought"], r["mins"]))
