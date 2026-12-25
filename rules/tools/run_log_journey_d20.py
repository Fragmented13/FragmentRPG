"""Whole journeys (ROAD=2) in words, a line a step, under the set the game plays (or SET=play070, what it played before growth) and any keys given; rolls=1 prints every roll
of every fight too. The Java's JourneySim "log" prints the same, and JourneyTest holds it to the fixtures made with it:

    python3 rules/tools/run_log_journey_d20.py SET=play070 seeds=1-50 > rules/traces/d20/run_log_journey.txt
    python3 rules/tools/run_log_journey_d20.py SET=play070 seeds=1,2 rolls=1 > rules/traces/d20/run_log_journey_rolls.txt

parties=<written out, comma-separated> (default coop); KEY=value and RD.KEY=value as setting() takes them; foot=1: the band on foot is asked hero by hero
(road_d20's _hero_by_hero, Java's Journey.first). base=all meals=soup burdens=haste+dice ...: it sets off with a pack from home (base.py, words()), and a
last line says what it brings back."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M
import road_d20 as R

real = M.fight
M.NOTE = print
M.lay_set(sys.argv[1:])
M.setting("ROAD", 2)
keys, seeds, kinds, foot = [], [1], ["coop"], False
of_pack = ("base", "meals", "turn", "burdens", "bottles", "first", "form", "weapons", "relics", "lands")
packed = [a for a in sys.argv[1:] if a.partition("=")[0] in of_pack]
for a in sys.argv[1:]:
    if a in packed:
        continue
    k, v = a.split("=", 1)
    if k == "SET":
        continue
    if k == "seeds":
        seeds = [i for x in v.split(",") for i in (range(int(x.split("-")[0]), int(x.split("-")[-1]) + 1))]
    elif k == "parties":
        kinds = v.split(",")
    elif k == "foot":
        foot = v == "1"
    elif k == "rolls":
        M.fight = lambda party, foes, rng, state, met, struck: real(party, foes, rng, state, log=print, met=met, struck=struck)
    else:
        M.setting(k, v)
        keys.append(a)
for seed in seeds:
    for kind in kinds:
        M.written_party(kind)
        print("run %s, seed %d%s" % (kind, seed, "".join(" " + x for x in keys + packed)))
        j = R.Journey(kind, M.Rng(seed), foot=foot, pack=R.B.words(packed, kind)[0])
        R.play(j)
        print("run %s: %s, %d stops, lost at %s, minutes %r" % (kind, "won" if j.won else "lost", j.at,
                                                              ",".join(str(x) for x in j.lost_at) or "-", j.mins))
        if packed:
            print("brings home timber %d stone %d crystal %d" % tuple(j.base.home()))
