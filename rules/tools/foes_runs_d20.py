#!/usr/bin/env python3
"""The game as it is played, in whole runs and whole journeys, written down for the Java twin (rules.growth.FoesRunTest) as growth_runs_d20.py
writes growth's: a line a run with the party, its seed, how many lines its log has, the log's sha256 (its first 16 digits) and how it ended; the
lines of forms and trophies taken are put last (a journey's: those of the cards too). Twice: with the set the game plays (SET=play) and with the new enemies of the three lands in it
(SET=foes). The five bands are every four of the five classes.

  rules/results/d20/play_runs.txt, foes_runs.txt            whole runs, fight by fight, every roll (run_log_set_d20.py)
  rules/results/d20/play_journeys.txt, foes_journeys.txt    whole journeys, every roll (run_log_journey_d20.py rolls=1)
  rules/results/d20/play_hits.txt, foes_hits.txt            how hard they hit on six of them (hits_d20.py), for the table the numbers are set by

  python3 rules/tools/foes_runs_d20.py            writes all six (about six minutes)
  python3 rules/tools/foes_runs_d20.py --check    are they what the model plays?

A run whose hash differs is read line by line: run_log_set_d20.py SET=foes seeds=<n> parties=<party>, against "Sim runlog-set SET=foes seeds=<n>
<party>" (a journey: run_log_journey_d20.py SET=foes rolls=1 ..., against "Sim journey log SET=foes rolls=1 ...")."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import growth_runs_d20 as R             # noqa: E402

BANDS = ("coop", "Tank+Warrior+Ranger+Healer", "Tank+Ranger+Mage+Healer", "Warrior+Ranger+Mage+Healer", "Tank+Warrior+Mage+Ranger")
RUNS = tuple((b, 5) for b in BANDS) + (("solo", 8), ("Ranger/Bear+Wolf+Owl", 3))
JOURNEYS = tuple((b, 5) for b in BANDS) + (("solo", 8), ("Ranger/Bear+Wolf+Owl", 3))
HITS = ("3", "Tank+Warrior+Mage+Healer", "Ranger/Bear+Wolf+Owl", "moves")


def hits(name):
    return subprocess.run([sys.executable, os.path.join(HERE, "hits_d20.py"), *HITS, "SET=" + name], check=True, capture_output=True, text=True).stdout


FILES = {}
for S in ("play", "foes"):
    FILES[S + "_runs.txt"] = lambda S=S: R.runs("run_log_set_d20.py", RUNS, "SET=" + S, last=True)
    FILES[S + "_journeys.txt"] = lambda S=S: R.runs("run_log_journey_d20.py", JOURNEYS, "SET=" + S, "rolls=1", last="cards")
    FILES[S + "_hits.txt"] = lambda S=S: hits(S)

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
        print("%s: %d lines%s" % (name, text.count("\n"), "" if name.endswith("_hits.txt") else
                                  ", %d lines of logs" % sum(int(x.rsplit(" ", 1)[0].split(" ")[2]) for x in text.splitlines())))
    if stale:
        print("NOT what the model plays: %s (run rules/tools/foes_runs_d20.py)" % ", ".join(stale))
    sys.exit(bool(stale))
