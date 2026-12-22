#!/usr/bin/env python3
"""Whole journeys (ROAD=2) by the simulated player, one line a party: how many are won, their fights, nights and minutes, and where the
others end. The set the game plays, and any keys given, which are only passed on (GROWTH=2, FOES=2, RD.FOE1=0.9 ...):

    python3 rules/tools/runs_journey_d20.py [n=400] [coop solo Tank+Warrior+Ranger+Healer ...] [KEY=value ...]

Two lost fights end a run (fails=3: three). An end is land.day.stop and what stood there, a share of the runs that were lost; "lost fights" counts
the first one too, which only costs a day. Minutes are the model's estimate of a screen's time (rules_v0.minutes and RD.T_...). One stream of draws from seed
77, as rules_d20's runs. A key this model does not have is named under the line: it changes nothing. SET=<name> comes before keys on top of it."""
import os
import sys
import time
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M
import road_d20 as R


class Counted(R.Journey):
    """A journey that counts its nights, and keeps where each lost fight was."""

    def __init__(self, *a, **k):
        self.nights, self.falls = 0, []
        super().__init__(*a, **k)

    def _camp(self):
        self.nights += 1
        super()._camp()

    def _lost(self, st):
        s = R.LAND[self.at % len(R.LAND)]
        no = 1 + sum(x["day"] == s["day"] for x in R.LAND[:self.at % len(R.LAND)])
        self.falls.append("%d.%d.%d %s" % (self.land(), s["day"], no, s["stop"]))
        super()._lost(st)


def known(key):
    """Has this model such a number?"""
    if key == "SET" or key.startswith(("SK.", "NUM.")):
        return True
    a, _, b = key.partition(".")
    return a in M.D and (not b or b in M.D[a]) or a in M.K and (not b or b in M.K[a])


def top(count, whole, most=5):
    rows = sorted(count.items(), key=lambda x: (-x[1], x[0]))
    out = ["%s %.0f%%" % (k, 100.0 * v / whole) for k, v in rows[:most]]
    rest = sum(v for _, v in rows[most:])
    return ", ".join(out + (["elsewhere %.0f%%" % (100.0 * rest / whole)] if rest else [])) or "none"


def measure(kind, runs, fails=2):
    """One party's journeys: the line's numbers, by name."""
    rng = M.Rng(77)
    won = 0
    fights, nights, full, every, ends, falls, lands = [], [], [], [], Counter(), Counter(), Counter()
    for _ in range(runs):
        seen = []
        j = R.play(Counted(kind, rng, fails, seen=seen))
        fights.append(len(seen))
        nights.append(j.nights)
        every.append(j.mins)
        falls.update(j.falls)
        if j.won:
            won += 1
            full.append((len(seen), j.nights, j.mins))
        else:
            ends[j.falls[-1]] += 1
            lands[int(j.falls[-1][0])] += 1
    mean = lambda v: sum(v) / max(1, len(v))
    p = won / runs
    return dict(kind=kind, runs=runs, won=p, noise=(p * (1 - p) / runs) ** .5, fights=mean([x[0] for x in full]), nights=mean([x[1] for x in full]),
                minutes=mean([x[2] for x in full]), any_fights=mean(fights), any_nights=mean(nights), any_minutes=mean(every), ends=ends, falls=falls, lands=lands)


def line(m):
    return "%-8s %5.1f%% of %d won (noise %.1f); a won run %.1f fights, %.1f nights, %.0f min (any run %.1f, %.1f, %.0f); ends in land 1/2/3: %s; ends at %s; lost fights at %s" % (
        m["kind"], 100 * m["won"], m["runs"], 100 * m["noise"], m["fights"], m["nights"], m["minutes"], m["any_fights"], m["any_nights"], m["any_minutes"],
        "/".join("%.0f%%" % (100.0 * m["lands"][a] / m["runs"]) for a in (1, 2, 3)), top(m["ends"], max(1, sum(m["ends"].values()))),
        top(m["falls"], max(1, sum(m["falls"].values())), 3))


def main(argv):
    M.lay_set(argv)
    M.setting("ROAD", 2)
    kinds, runs, fails, strange = [], 400, 2, []
    for a in argv:
        k, eq, v = a.partition("=")
        if k == "SET":
            continue
        if k == "fails":
            fails = int(v)
        elif eq:
            if not known(k):
                strange.append(k)
            M.setting(k, v)
    for a in argv:                      # parties last: a class behind a key needs its key first
        if a.isdigit():
            runs = int(a)
        elif "=" not in a:
            kinds.append(M.written_party(a))
    for kind in kinds or ["coop", "solo"]:
        t = time.time()
        print(line(measure(kind, runs, fails)) + "  [%.0f s]" % (time.time() - t), flush=True)
    if strange:
        print("not a key of this model, so it changes nothing: " + ", ".join(strange))


if __name__ == "__main__":
    main(sys.argv[1:])
