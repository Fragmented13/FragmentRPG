"""Whole runs with the cards that paint, under the set the game played before growth (SET=play070: CARDS=1 and its enemies), fight by fight, every roll printed: run_log_d20.py's lines, with the
cards' offers and evolutions (rules_d20.NOTE). A coop and a solo run on seeds 77 and 78, then a coop run of four
subclasses that start the run in their styles with their prices (the Fire Mage, the Crusader, the Dawn Priest and the
Warden), seed 77, and coop runs on seeds 4, 12, 14 and 51, where the rarer verbs fire. The Java simulator's "runlog-cards" prints the same (TablesTest holds it to
rules/traces/d20/run_log_cards.txt).

    python3 rules/tools/run_log_cards_d20.py > rules/traces/d20/run_log_cards.txt"""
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
M.setting("SET", M.BEFORE)
RUNS = [("coop", 77, {}), ("solo", 77, {}), ("coop", 78, {}), ("solo", 78, {}),
        ("coop", 77, {"Mage": "fire", "Warrior": "crusader", "Healer": "dawn", "Tank": "warden"}),
        ("coop", 4, {}), ("coop", 12, {}), ("coop", 14, {}), ("coop", 51, {})]   # under SET=play070: a lost action (4), a
#                                 painted crit (12), free Strikes (14) and a share more (51) fire, and each evolves
for kind, seed, styles in RUNS:
    M.D["START"] = {c: M.STYLE_OF[c].index(st) + 1 for c, st in styles.items()}
    print("run %s, seed %d, SET=play070%s" % (kind, seed, "".join(", %s %s" % (c, styles[c]) for c in ("Tank", "Warrior", "Mage", "Healer") if c in styles)))
    r = M.run(kind, M.Rng(seed), 2)
    print("run %s: cleared %d lost %s bought %d mins %r" % (
        kind, r["cleared"], ",".join(str(s) for s in r["lost_at"]) or "-", r["bought"], r["mins"]))
