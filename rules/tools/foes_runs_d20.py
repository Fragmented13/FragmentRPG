#!/usr/bin/env python3
"""The enemies of three lands in whole runs and whole journeys, with growth and the numbers both were set with (SET=lands over the set the game plays), written down for the
Java twin (rules.growth.FoesRunTest) as growth_runs_d20.py writes growth's: a line a run with the party, its seed, how many lines its log has,
the log's sha256 (its first 16 digits) and how it ended; the lines of forms and trophies taken are put last. The five bands are every four of the
five classes.

  rules/results/d20/foes_runs.txt       whole runs, fight by fight, every roll (run_log_set_d20.py)
  rules/results/d20/foes_journeys.txt   whole journeys, every roll (run_log_journey_d20.py rolls=1)
  rules/results/d20/foes_hits.txt       how hard they hit on three of them (hits_d20.py), for the table the numbers are set by (Sim journey tune)

  python3 rules/tools/foes_runs_d20.py            writes all three (about four minutes)
  python3 rules/tools/foes_runs_d20.py --check    are they what the model plays?

A run whose hash differs is read line by line: run_log_set_d20.py GROWTH=2 SET=lands seeds=<n> parties=<party>, against "Sim runlog-set play GROWTH=2
SET=lands seeds=<n> <party>" (a journey: run_log_journey_d20.py GROWTH=2 SET=lands rolls=1 ..., against "Sim journey log GROWTH=2 SET=lands rolls=1")."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import growth_runs_d20 as R             # noqa: E402

BANDS = ("coop", "Tank+Warrior+Ranger+Healer", "Tank+Ranger+Mage+Healer", "Warrior+Ranger+Mage+Healer", "Tank+Warrior+Mage+Ranger")
RUNS = tuple((b, 5) for b in BANDS) + (("solo", 8), ("Ranger/Bear+Wolf+Owl", 3))
JOURNEYS = tuple((b, 5) for b in BANDS) + (("solo", 8), ("Ranger/Bear+Wolf+Owl", 3))
HITS = ("3", "Tank+Warrior+Mage+Healer", "Ranger/Bear+Wolf+Owl", "moves", "SET=lands")


def hits():
    return subprocess.run([sys.executable, os.path.join(HERE, "hits_d20.py"), *HITS], check=True, capture_output=True, text=True).stdout


FILES = {"foes_runs.txt": lambda: R.runs("run_log_set_d20.py", RUNS, "SET=lands"),
         "foes_journeys.txt": lambda: R.runs("run_log_journey_d20.py", JOURNEYS, "rolls=1", "SET=lands"),
         "foes_hits.txt": hits}

if __name__ == "__main__":
    stale = []
    for name, make in FILES.items():
        path, text = os.path.join(HERE, "..", "results", "d20", name), make()
        if "--check" in sys.argv:
            if not os.path.exists(path) or open(path, encoding="utf-8").read() != text:
                stale.append(name)
            continue
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("%s: %d lines%s" % (name, text.count("\n"), "" if make is hits else
                                  ", %d lines of logs" % sum(int(x.rsplit(" ", 1)[0].split(" ")[2]) for x in text.splitlines())))
    if stale:
        print("NOT what the model plays: %s (run rules/tools/foes_runs_d20.py)" % ", ".join(stale))
    sys.exit(bool(stale))
