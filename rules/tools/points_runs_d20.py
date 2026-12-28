#!/usr/bin/env python3
"""Attribute points in whole runs and journeys (POINTS=1 over the new enemies' set), written down for the Java twin (rules.growth.PointsRunTest) as
growth_runs_d20.py writes growth's: a line a run with what is laid over the set, the party, its seed, how many lines its log has, the log's sha256 (its
first 16 digits) and how it ended; the lines of everything picked are put last.

  rules/results/d20/points_runs.txt        whole runs, fight by fight (run_log_set_d20.py)
  rules/results/d20/points_journeys.txt    whole journeys, every roll (run_log_journey_d20.py rolls=1): each class's plan, each attribute alone, an even
                                           spread, the tile that stands ready, and with points brought along from before the run
  rules/results/d20/points_on_foot.txt     the same asked hero by hero (foot=1)

  python3 rules/tools/points_runs_d20.py            writes the three (about a minute)
  python3 rules/tools/points_runs_d20.py --check    are they what the model plays?"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import growth_runs_d20 as R             # noqa: E402
import foes_runs_d20 as F               # noqa: E402

SET = ("SET=foes", "POINTS=1")
ATTRS = ("might", "mind", "vitality", "spirit", "agility", "luck")
FIVE = "Tank+Ranger+Mage+Healer"
RUNS = [((), ((b, 2) for b in F.BANDS)), ((), (("solo", 3),))] + [(("PLACE=" + a,), ((FIVE, 1),)) for a in ATTRS]
JOURNEYS = [((), tuple((b, 3) for b in F.BANDS) + (("solo", 4), ("Ranger/Bear+Wolf+Owl", 2)))] + [
    (("PLACE=" + a,), (("coop", 2), (FIVE, 2))) for a in ATTRS + ("even", "first", "Tank:luck;Mage:spirit3,even;Healer:first")] + [(("PT.START=" + str(x),), (("coop", 2),)) for x in (5, 10)]
ON_FOOT = [((), (("coop", 4), (FIVE, 2), ("Ranger/Bear+Wolf+Owl", 1))), (("PLACE=even",), (("coop", 1),))]


def written(tool, table, *keys):
    out = []
    for over, of in table:
        for line in R.runs(tool, tuple(of), *SET, *over, *keys, last="cards").splitlines():
            out.append("%s %s" % (over[0] if over else "plan", line))
    return "\n".join(out) + "\n"


FILES = {
    "points_runs.txt": lambda: written("run_log_set_d20.py", RUNS),
    "points_journeys.txt": lambda: written("run_log_journey_d20.py", JOURNEYS, "rolls=1"),
    "points_on_foot.txt": lambda: written("run_log_journey_d20.py", ON_FOOT, "rolls=1", "foot=1"),
}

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
        print("%s: %d lines, %d lines of logs" % (name, text.count("\n"), sum(int(x.split(" ")[3]) for x in text.splitlines())))
    if stale:
        print("NOT what the model plays: %s (run rules/tools/points_runs_d20.py)" % ", ".join(stale))
    sys.exit(bool(stale))
