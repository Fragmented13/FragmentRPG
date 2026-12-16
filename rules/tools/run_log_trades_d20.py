"""Whole runs of parties that start in subclasses with their prices (TRADES=1), fight by fight, every roll printed:
run_log_d20.py's lines, for two sets of styles worn from the run's start (D's START), a coop and a solo run each.
The Java simulator's "runlog-trades" prints the same (TablesTest holds it to rules/traces/d20/run_log_trades.txt).

    python3 rules/tools/run_log_trades_d20.py [n=1] > rules/traces/d20/run_log_trades.txt

Set A: the Fire Mage, the Crusader, the Dawn Priest and the Warden; set B: the Ice Mage, the Berserker, the Seer and the
Juggernaut (the solo run's Mage alone is the set's Mage)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M

SETS = (("A", {"Mage": "fire", "Warrior": "crusader", "Healer": "dawn", "Tank": "warden"}),
        ("B", {"Mage": "ice", "Warrior": "berserker", "Healer": "seer", "Tank": "juggernaut"}))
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
n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
M.D["TRADES"] = 1
for name, styles in SETS:
    M.D["START"] = {c: M.STYLE_OF[c].index(st) + 1 for c, st in styles.items()}
    print("set %s, TRADES=1: %s" % (name, ", ".join("%s %s" % (c, styles[c]) for c in ("Tank", "Warrior", "Mage", "Healer"))))
    for kind in ("coop", "solo"):
        rng = M.Rng(77)
        for i in range(1, n + 1):
            r = M.run(kind, rng, 2)
            print("run %s %d: cleared %d lost %s bought %d mins %r" % (
                kind, i, r["cleared"], ",".join(str(s) for s in r["lost_at"]) or "-", r["bought"], r["mins"]))
