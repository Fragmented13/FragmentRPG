#!/usr/bin/env python3
"""Does the model still play as an earlier one did? Plays the same commands with this folder's model and with a commit's, and holds
the two outputs to each other, byte for byte. For a new part behind a key: with the key off nothing may differ.

  python3 rules/tools/same_d20.py main                    every command below, this folder against main's model
  python3 rules/tools/same_d20.py lane/b-cards GROWTH      only the commands with this word in them

A command the older model does not know (a key or a tool it has not got) is said and not counted. Exit 1 if one differs."""
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOSSES = "OMEN=1 BLOAT=3 EARTHSPLIT=1 CHIEF_WILD=2 NUMB_ANY=1 AURA=2"
COMMANDS = """rules_d20.py trace 1
rules_d20.py trace 7 SET=play
rules_d20.py runs 25
rules_d20.py runs 8 SET=slice1
rules_d20.py fights 40
tools/run_lines_d20.py 25 SET=play
tools/run_lines_d20.py 12 SET=play RANGER=1 parties=Ranger/Bear+Wolf+Owl,Tank+Warrior+Ranger+Healer
tools/run_log_set_d20.py %s seeds=1
tools/run_log_set_d20.py SKALD=1 seeds=1 parties=Skald/Bear+Wolf+Owl
tools/run_log_set_d20.py GOLD=1 DOORS=2 EVENTS=1 seeds=1
rules_d20.py runs 10 coop solo SET=play ROAD=2
tools/run_log_set_d20.py ROAD=2 seeds=1
rules_d20.py runs 12 coop solo SET=play GROWTH=2
rules_d20.py trace 4 SET=play GROWTH=2
tools/run_log_set_d20.py GROWTH=2 seeds=1""" % BOSSES


def play(home, command):
    r = subprocess.run(["nice", "-n", "10", sys.executable] + command.split(), cwd=home, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    word = sys.argv[2] if len(sys.argv) > 2 else ""
    commands = [c for c in COMMANDS.splitlines() if word in c]
    bad = same = 0
    with tempfile.TemporaryDirectory(prefix="same_d20_") as tmp:
        tar = subprocess.run(["git", "archive", sys.argv[1], "rules"], cwd=os.path.dirname(HERE), capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", tmp], input=tar, check=True)
        old = os.path.join(tmp, "rules")
        with ThreadPoolExecutor(2) as pool:
            for c in commands:
                (code, out, err), (code0, out0, _) = pool.map(lambda home: play(home, c), (HERE, old))
                if code0:
                    print("not in %s: %s" % (sys.argv[1], c))
                elif code:
                    bad += 1
                    print("FAILS: %s\n    %s" % (c, err.strip().splitlines()[-1] if err.strip() else "exit %d" % code))
                elif out != out0:
                    bad += 1
                    a, b = out.splitlines(), out0.splitlines()
                    i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
                    print("DIFFERS at line %d: %s\n    now  %s\n    then %s" % (i + 1, c, (a + ["(ends)"])[i], (b + ["(ends)"])[i]))
                else:
                    same += 1
                    print("same, %5d lines: %s" % (out.count("\n"), c))
    print("%d same, %d differ" % (same, bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
