#!/usr/bin/env python3
"""Every room of the lands' enemies (FOES=2; rules/foes.py) played whole by the simulated player from full health at the level it is met,
every roll printed: the lines of the fight, then how it went, what is left of each side, and what the tricks did, counted. The Java
simulator's "foes" prints the same, and TablesTest holds it to the fixture made with this:

    python3 rules/tools/run_log_foes_d20.py > rules/traces/d20/run_log_foes.txt

  seeds=1,2        a fight on each (default 1)
  parties=a,b      who plays (default coop,solo)
  rooms=1-1-1,...  these rooms alone
  KEY=value        over the set the game plays, as setting() takes them"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import rules_d20 as M                   # noqa: E402
import foes_d20 as T                    # noqa: E402


def main(argv):
    M.setting("SET", M.BEFORE)
    M.setting("FOES", 2)
    keys, seeds, kinds, rooms = [], [1], ["coop", "solo"], None
    for a in argv:
        k, v = a.split("=", 1)
        if k == "seeds":
            seeds = [x for y in v.split(",") for x in (range(int(y.split("-")[0]), int(y.split("-")[-1]) + 1))]
        elif k == "parties":
            kinds = v.split(",")
        elif k == "rooms":
            rooms = v.split(",")
        else:
            M.setting(k, v)
            keys.append(a)
    for kind in kinds:
        M.written_party(kind)
    for r in M.F.ROOMS:
        for seed in seeds:
            for kind in kinds if rooms is None or r["id"] in rooms else ():
                print("room %s, %s, seed %d%s" % (r["id"], kind, seed, "".join(" " + k for k in keys)))
                party, res, state = T.play(r["foes"], T.stage_of(r), kind, seed, log=print)
                print("-> %s in %d rounds, flips %d, downs %d, potions %d, health %s; %s" % (
                    "won" if res["win"] else "lost", res["rounds"], res["flips"], res["downs"], state["potions"], "/".join(str(p.hp) for p in party),
                    ", ".join("%s %d" % x for x in sorted(res.get("fo", {}).items())) or "no trick"))


if __name__ == "__main__":
    main(sys.argv[1:])
