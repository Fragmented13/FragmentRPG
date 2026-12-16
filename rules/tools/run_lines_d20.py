"""One line for each of the first n runs of a party, as the d20 model plays them from Rng(77) with two fails
allowed: the party, the run's number, stages cleared, the stages lost at, potions bought and the minutes in full
precision. The Java rules must give the same lines (d20's TablesTest).

    python3 rules/tools/run_lines_d20.py [n=300] > rules/traces/d20/run_lines.txt
    python3 rules/tools/run_lines_d20.py 300 SET=play > rules/traces/d20/run_lines_cards.txt   (the set the game plays)
    python3 rules/tools/run_lines_d20.py 100 SET=play parties=Tank/Bear+Wolf+Owl,Healer/Bear+Bear+Owl   (parties written out)

parties=: a comma-separated list of parties written out, heroes then a slash then allies, a plus between names (the
Java simulator's own way of writing a party): these are played, in that order, in place of the model's four."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M

args = [a for a in sys.argv[1:] if "=" not in a]
kinds = list(M.PARTIES)
for a in sys.argv[1:]:
    if a.startswith("parties="):
        kinds = a.split("=", 1)[1].split(",")
        for kind in kinds:                  # a party written out: heroes/allies, a plus between names
            if kind not in M.PARTIES:
                h, _, al = kind.partition("/")
                M.PARTIES[kind] = (tuple(x for x in h.split("+") if x), tuple(x for x in al.split("+") if x))
                M.HEROES_IN[kind] = len(M.PARTIES[kind][0])
    elif "=" in a:
        M.setting(*a.split("=", 1))
n = int(args[0]) if args else 300
for kind in kinds:
    rng = M.Rng(77)
    for i in range(1, n + 1):
        r = M.run(kind, rng, 2)
        print("%s %d %d %s %d %r" % (kind, i, r["cleared"], ",".join(str(s) for s in r["lost_at"]) or "-", r["bought"], r["mins"]))
