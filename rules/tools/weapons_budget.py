#!/usr/bin/env python3
"""What a Strike is worth with each weapon, by the model's own odds (SET=play): expected damage, and beside it what is
mended or shielded. Rooms: two in front; four in two ranks; one boss. One turn's Strike; assumptions are named in the row."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import count_rolls as C
m = C.load()
for k, v in m.SETS["play"].items(): m.setting(k, str(v))
m.written_party("Tank+Warrior+Ranger+Healer")
ROOMS = {"two in front": ["Trork Warrior", "Zombie"], "four, two ranks": ["Trork Warrior", "Ghoul", "Skeleton Archer", "Trork Doctor Witch"], "a boss": ["Trork Chieftain"]}
def room(names, st):
    out = [m.foe(n, st, 4.0, m.D["BOSS"] if n == "Trork Chieftain" else None) for n in names]
    for i, f in enumerate(out): f.reset(); f.slot = 10 + i; f.team = out
    return out
def table(level_stage):
    st = m.plan()[level_stage - 1]; print("\nstage %d, level %d: a turn's Strike in damage (+ mended, shielded or kept)" % (st["stage"], st["level"]))
    print("%-9s %-16s %s" % ("", "", "  ".join("%-17s" % r for r in ROOMS)))
    for kind, cls in (("coop", "Warrior"), ("coop", "Tank"), ("coop", "Mage"), ("coop", "Healer"), ("Tank+Warrior+Ranger+Healer", "Ranger")):
        party = m.make_party(kind, st["level"]); u = next(p for p in party if p.name == cls)
        for i, p in enumerate(party): p.reset(); p.slot = i; p.team = party
        S = m.SK["Strike"]; rows = {}
        for rn, names in ROOMS.items():
            foes = room(names, st)
            for p in party: p.opp = foes
            for f in foes: f.opp = party
            ex = lambda f, x=1.0: m.expect(u, f, dict(S, mult=x)); reach = m.cands(u, S, foes); every = foes
            one = max(ex(f) for f in reach); fr = m.front(foes); bk = m.back(foes)
            two = sorted((ex(f) for f in fr), reverse=True); behind = max((ex(f) for f in bk), default=0.0)
            R = rows.setdefault; val = {
             "Warrior": {"Iron Sword": (one, 0), "Battleaxe": (two[0] + .5 * two[1] if len(two) > 1 else 1.25 * one, 0), "Twin Daggers": (1.2 * one, 0), "Long Spear": (max(ex(f) for f in every), 0)},
             "Tank": {"Club and Shield": (one, 0), "Great Mace": (2 * one * (1.0 if len(foes) == 1 else .75), 0), "Tower Shield": (.8 * one, .8 * one), "Trork Club": (.8 * sum(two), 0)},
             "Mage": {"Wooden Staff": (one, 0), "Quick Wand": (one, .5 * one), "Spellbook": (one, 0), "Crystal Staff": (4 * .45 * one, 0)},
             "Healer": {"Birch Staff": (one, 0), "Friend's Wand": (0, 0), "Hymn Book": (one, one), "Bell Mace": (one, one)},
             "Ranger": {"Short Bow": (one, 0), "Crossbow": (2.0 * (one if not bk else max(ex(f) for f in fr) + behind) / 2, 0), "Throwing Spear": (.8 * one, .8 * one), "Throwing Knives": (.8 * one, one / 3.7)}}[cls]
            for w, v in val.items(): R(w, []).append(v)
        for w, vs in rows.items(): print("%-9s %-16s %s" % (cls, w, "  ".join("%-17s" % ("%.0f" % a + (" + %.0f" % b if b else "")) for a, b in vs)))
for s in (9, 23): table(s)
