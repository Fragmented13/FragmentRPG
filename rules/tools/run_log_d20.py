"""Whole runs of the d20 model fight by fight, every roll printed: a line for who goes into a fight and what they
carry, the fight's own log, a line for how it ended; then the run's line. The Java simulator's "runlog" prints the
same, so the first line that differs shows where a port and the model part ways.

    python3 rules/tools/run_log_d20.py [n=1] [party ...] > rules/traces/d20/run_log.txt     (no party: all four)"""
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
M.NOTE = print                      # the cards' offers and evolutions (CARDS=1), in the run's log
args = sys.argv[1:]
n = int(args[0]) if args and args[0].isdigit() else 1
kinds = [a for a in args if a in M.PARTIES] or list(M.PARTIES)
for kind in kinds:
    rng = M.Rng(77)
    for i in range(1, n + 1):
        r = M.run(kind, rng, 2)
        print("run %s %d: cleared %d lost %s bought %d mins %r" % (
            kind, i, r["cleared"], ",".join(str(s) for s in r["lost_at"]) or "-", r["bought"], r["mins"]))
