#!/usr/bin/env python3
"""Whole journeys with what won fights leave (SET=foes THINGS=1), written down for the Java twin (rules.growth.ThingsRunTest) as foes_runs_d20.py writes
the game's own: a line a journey with the party, its seed, how many lines its log has, the log's sha256 (its first 16 digits) and how it ended.

  rules/results/d20/things_journeys.txt     every roll of every fight, every chest, stall and bottle

  python3 rules/tools/things_runs_d20.py            writes it (two minutes)
  python3 rules/tools/things_runs_d20.py --check    is it what the model plays?

A journey whose hash differs is read line by line: run_log_journey_d20.py SET=foes THINGS=1 rolls=1 seeds=<n> parties=<party>, against "Sim journey log
SET=foes THINGS=1 rolls=1 seeds=<n> <party>"."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import foes_runs_d20 as F               # noqa: E402

OUT = os.path.join(HERE, "..", "results", "d20", "things_journeys.txt")

if __name__ == "__main__":
    text = F.R.runs("run_log_journey_d20.py", F.JOURNEYS, "SET=foes", "THINGS=1", "rolls=1", last="cards")
    if "--check" in sys.argv:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text
        print("things_journeys.txt: %s" % ("what the model plays" if same else "NOT what the model plays: run this without --check"))
        sys.exit(not same)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("things_journeys.txt: %d journeys" % text.count("\n"))
