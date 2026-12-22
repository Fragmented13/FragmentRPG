"""Whole runs fight by fight, every roll printed (run_log_d20.py's lines, with the cards' notes), under the set the game
plays (or SET=play070, what it played before growth) and any keys given (KEY=value, KIND.key=value, TABLE.name=value, as setting() takes them): a coop and a solo run
on each seed given with seeds=a,b,... (default 1,2); parties=<written out, comma-separated> plays those in their place. The Java simulator's "runlog-set" prints the same, and TablesTest
holds it to the fixtures made with it:

    python3 rules/tools/run_log_set_d20.py SET=play070 ELEMENTS=1 REACT=1 seeds=1,2 > rules/traces/d20/run_log_elements.txt
    python3 rules/tools/run_log_set_d20.py SET=play070 SEATS=1 FRONT_STAND=1 BOSS1=0.88 GUARD_SIDE=1 STRIKE_FLOW_BY.Warrior=1.5 seeds=1 \\
        > rules/traces/d20/run_log_balance.txt"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M

real = M.fight


def logged(party, foes, rng, state=None, log=None, ambush=False):
    print("stage %d: %s | %s | potions %d food %d dice %d%s" % (
        foes[0].stage, " ".join("%s %d/%d" % (p.name, p.hp, p.max_hp) for p in party),
        ", ".join("%s%s %d" % (f.name, " (%s)" % f.affix if f.affix else "", f.max_hp) for f in foes),
        state["potions"], state["food"], state["dice"], " ambush" if ambush else ""))
    res = real(party, foes, rng, state, log=print, ambush=ambush)
    print("-> %s in %d rounds, flips %d, downs %d" % ("won" if res["win"] else "lost", res["rounds"], res["flips"], res["downs"]))
    return res


M.fight = logged
M.NOTE = print
SET = M.lay_set(sys.argv[1:])
keys, seeds, kinds = [], [1, 2], ["coop", "solo"]
for a in sys.argv[1:]:
    k, v = a.split("=", 1)
    if k == "SET":
        continue
    if k == "seeds":
        seeds = [int(x) for x in v.split(",")]
    elif k == "parties":
        kinds = v.split(",")
    else:
        M.setting(k, v)
        keys.append(a)
for kind in kinds:
    M.written_party(kind)
for seed in seeds:
    for kind in kinds:
        print("run %s, seed %d, SET=%s %s" % (kind, seed, SET, " ".join(keys)))
        r = M.run(kind, M.Rng(seed), 2)
        print("run %s: cleared %d lost %s bought %d mins %r" % (
            kind, r["cleared"], ",".join(str(s) for s in r["lost_at"]) or "-", r["bought"], r["mins"]))
