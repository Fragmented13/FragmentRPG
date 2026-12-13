"""Which skill a hero lets go when a level brings one past the bar's four (Angel, Dec 12), measured on whole runs.

    python3 tools/lets_go_d20.py [n=1000]       (from rules/; about 25 minutes at 1,000 on two cores)

Every row plays n runs of a party with two fails allowed from one Rng(77), as tools/grid_d20.py does, and prints the
share cleared. The rows:
  every skill       CARRY=0: a hero carries every skill of its level, as the rules did before Dec 12
  the newest        every class lets the new skill go, which is what the game's bar showed until then (it had
                    room for four skills, so the fifth never showed)
  LETS_GO           the model's picks (rules_d20.LETS_GO)
  <class> <skill>   that class lets that skill go, every other class keeps LETS_GO's pick
Four heroes (coop) play every row; one hero with three allies (solo) plays the first three and the Mage's rows,
since the Mage is its one hero. Rows that differ in one class's pick share their runs' draws until that hero's
skills first differ (level 9, the Mage's 11), so they part ways less than two separate samples would.
"""
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rules_d20 as M

BASE = dict(M.LETS_GO)


def one(job):
    name, kind, carry, picks, n = job
    M.D["CARRY"] = carry
    M.LETS_GO.clear()
    M.LETS_GO.update(picks)
    rng, won = M.Rng(77), 0
    for _ in range(n):
        won += M.run(kind, rng, 2)["cleared"] == 27
    return name, kind, 100.0 * won / n


def rows():
    out = [("every skill", 0, BASE, ("coop", "solo")),
           ("the newest", 4, {}, ("coop", "solo")),
           ("LETS_GO", 4, BASE, ("coop", "solo"))]
    for cls in ("Tank", "Warrior", "Healer", "Mage"):
        five = [x for x in M.known(M.HEROES[cls], 15) if x != "Strike"]
        for x in five:
            if (x,) == BASE[cls]:
                continue
            out.append(("%s %s" % (cls, x), 4, dict(BASE, **{cls: (x,)}), ("coop", "solo") if cls == "Mage" else ("coop",)))
    return out


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    jobs = [(name, kind, carry, picks, n) for name, carry, picks, kinds in rows() for kind in kinds]
    got = {}
    with mp.Pool(min(len(jobs), os.cpu_count() or 1)) as pool:
        for name, kind, share in pool.imap_unordered(one, jobs):
            got[(name, kind)] = share
    print("%d runs a row, two fails allowed; the share of runs cleared" % n)
    print("%-22s %6s %6s" % ("lets go", "coop", "solo"))
    for name, carry, picks, kinds in rows():
        print("%-22s %6.1f %6s" % (name, got[(name, "coop")], "%.1f" % got[(name, "solo")] if (name, "solo") in got else ""))
