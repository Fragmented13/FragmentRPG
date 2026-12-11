"""Checks on the d20 model's own arithmetic: the odds its simulated player reads, against the design doc's table
and against rolls counted one by one; the ranks; what a roll lands; Angel's three calls of Dec 10 (a soft Stagger,
Guard that halves, a Speed no level changes); each class power and each creature's trick; and that the step-2 core
still plays roll for roll under its named set.   python3 tools/check_d20.py   (from rules/)"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rules_d20 as M
from rules_d20 import D, chances, degree, MISS, GRAZE, HIT, CRIT

ok = [0, 0]


def check(what, got, want, tol=1e-9):
    good = abs(got - want) <= tol if isinstance(want, float) else got == want
    ok[0 if good else 1] += 1
    if not good:
        print("FAIL %s: got %r, want %r" % (what, got, want))


# the draft's table: a roll of +5
for armour, want in ((11, (5, 70, 20, 5)), (14, (5, 55, 20, 20)), (16, (5, 45, 20, 30))):
    pc, ph, pg, pm, pr = chances(armour - D["BONUS"], None, 0, 0, False)[:5]
    for name, p, w in zip(("crit", "hit", "graze", "miss"), (pc, ph, pg, pm), want):
        check("Armour %d %s" % (armour, name), round(100 * p, 6), float(w), 1e-6)
pc, ph, pg, pm, pr = chances(9, None, 1, 0, False)[:5]
check("two dice, higher: crit", round(100 * pc, 2), 9.75, 1e-6)
check("two dice, higher: hit", round(100 * ph, 2), 74.25, 1e-6)
check("two dice, higher: graze", round(100 * pg, 2), 12.0, 1e-6)
check("two dice, higher: miss", round(100 * pm, 2), 4.0, 1e-6)
pc, ph, pg, pm, pr = chances(9, None, -1, 0, False)[:5]
check("two dice, lower: crit", round(100 * pc, 2), 0.25, 1e-6)
check("two dice, lower: hit", round(100 * ph, 2), 35.75, 1e-6)
check("two dice, lower: graze", round(100 * pg, 2), 28.0, 1e-6)
check("two dice, lower: miss", round(100 * pm, 2), 36.0, 1e-6)
pc, ph, pg, pm, pr = chances(9, None, 0, 0, True)[:5]
check("a spell: crit", round(100 * pc, 2), 5.0, 1e-6)
check("a spell: hit", round(100 * ph, 2), 55.0, 1e-6)
check("a spell: graze", round(100 * pg, 2), 40.0, 1e-6)
check("a spell: miss", pm, 0.0)

# every table adds up; a rider never lands more often than its blow; small dice move the odds the right way
for need in range(2, 16):
    for mode in (-1, 0, 1):
        for small in (0, 1, -1, 2, 3, 4):
            for spell in (False, True):
                c = chances(need, None if spell else need + 1, mode, small, spell)
                check("sum %s" % ((need, mode, small, spell),), round(sum(c[:4]), 9), 1.0, 1e-9)
                check("rider under hit", c[4] <= c[0] + c[1] + 1e-12, True)
                check("a high die under its hit and its graze", c[5] <= c[1] + 1e-12 and c[6] <= c[2] + 1e-12, True)
    a, b, c = chances(need, None, 0, -1, False), chances(need, None, 0, 0, False), chances(need, None, 0, 1, False)
    check("a d4 off hits less", a[0] + a[1] <= b[0] + b[1] <= c[0] + c[1], True)
    lo, mid, hi = chances(need, None, -1, 0, False), chances(need, None, 0, 0, False), chances(need, None, 1, 0, False)
    check("the lower of two hits less", lo[0] + lo[1] <= mid[0] + mid[1] <= hi[0] + hi[1], True)

# the odds against rolls made with the model's own dice
rng = M.Rng(5)
n = 200000
for need, mode, small, spell, rneed in ((9, 0, 0, False, 9), (11, -1, 0, False, 8), (9, 0, -1, True, None), (6, 0, 1, False, 11),
                                        (10, -1, 2, False, 9), (12, 1, 3, False, 13), (14, -1, 4, False, None), (4, 0, 0, False, None)):
    got = [0, 0, 0, 0, 0, 0, 0]
    for _ in range(n):
        dice = [M.d20(rng)] + ([M.d20(rng)] if mode else [])
        kept = dice[0] if not mode else max(dice) if mode > 0 else min(dice)
        on, off = {0: (0, 0), 1: (1, 0), -1: (0, 1), 2: (1, 1), 3: (2, 0), 4: (2, 1)}[small]
        face = kept - sum(M.d4(rng) for _ in range(off)) + sum(M.d4(rng) for _ in range(on))
        deg = degree(kept, face, need, spell)
        got[deg] += 1
        if deg >= HIT and rneed is not None and (deg == CRIT or face >= rneed):
            got[4] += 1
        if kept >= D["STAND"] and deg in (HIT, GRAZE):
            got[5 if deg == HIT else 6] += 1
    c = chances(need, rneed, mode, small, spell)
    for i, want in ((CRIT, c[0]), (HIT, c[1]), (GRAZE, c[2]), (MISS, c[3]), (4, c[4]), (5, c[5]), (6, c[6])):
        check("rolled %s part %d" % ((need, mode, small, spell), i), got[i] / float(n), want, 0.004)

# ranks
party = M.make_party("coop", 5)
foes = [M.foe("Zombie", M.plan()[0], 4), M.foe("Skeleton Archer", M.plan()[0], 4)]
for u in party:
    u.team = party
for f in foes:
    f.team = foes
tank, warrior, mage, healer = party
zombie, archer = foes
check("front", [u.name for u in M.front(party)], ["Tank", "Warrior"])
check("back", [u.name for u in M.back(party)], ["Mage", "Healer"])
check("melee reaches the front only", M.cands(tank, M.SK["Strike"], foes), [zombie])
check("a bolt reaches anyone", M.cands(mage, M.SK["Strike"], foes), [zombie, archer])
check("an archer aims at the back rank", M.pick_target(archer, M.SK["Shot"], party, rng).rank, "back")
check("cover", M.rolled(archer, mage, M.SK["Shot"])[1], mage.armour + D["COVER"] - D["BONUS"])
check("no cover from a spell", M.rolled(mage, archer, M.SK["Fireball"])[1], archer.wardn - D["BONUS"])
check("a bolt from behind rolls one die", M.rolled(mage, zombie, M.SK["Fireball"])[3], 0)
tank.hp = warrior.hp = 0
check("the line breaks", [u.name for u in M.front(party)], ["Mage", "Healer"])
check("no back rank then", M.back(party), [])
check("no cover then", M.rolled(archer, mage, M.SK["Shot"])[1], mage.armour - D["BONUS"])
check("a bolt from the front keeps the lower die", M.rolled(mage, zombie, M.SK["Fireball"])[3], -1)
mage.guard = True
check("Guard: the lower die", M.rolled(zombie, mage, M.SK["Bite"])[3], -1)
check("a rider needs the Ward", M.rolled(tank, zombie, M.SK["Shield Bash"])[2], zombie.wardn + D["RIDER"] - D["BONUS"])
zombie.buffet, archer.chill = 2, 2
check("Buffet: a d4 on", M.rolled(mage, zombie, M.SK["Fireball"])[4], 1)
check("Chill: a d4 off", M.rolled(archer, mage, M.SK["Shot"])[4], -1)

# what a roll lands
check("a natural 20", degree(20, 20, 30, False), CRIT)
check("a natural 1 misses", degree(1, 1, 1, False), MISS)
check("a spell's 1 grazes", degree(1, 1, 9, True), GRAZE)
check("the number is a hit", degree(9, 9, 9, False), HIT)
check("short by 4 grazes", degree(5, 5, 9, False), GRAZE)
check("short by 5 misses", degree(4, 4, 9, False), MISS)
check("a sure keyword lands on a graze", M.kw_lands(M.SK["Lava Wave"], True, GRAZE, 3, None), True)
check("a spell's keyword needs a hit", M.kw_lands(M.SK["Fireball"], True, GRAZE, 3, None), False)
check("a blade's rider needs the Ward", M.kw_lands(M.SK["Shield Bash"], False, HIT, 8, 9), False)
check("... and lands when it meets it", M.kw_lands(M.SK["Shield Bash"], False, HIT, 9, 9), True)

# ---- Angel's three calls of Dec 10
st1, st10 = M.plan()[0], M.plan()[9]
party = M.make_party("coop", 5)
tank, warrior, mage, healer = party
trork, wolf, zombie, archer, ghoul = [M.foe(n, st1, 4) for n in ("Trork Warrior", "Wolf", "Zombie", "Skeleton Archer", "Ghoul")]
foes = [trork, wolf, zombie, archer, ghoul]
for u in party:
    u.team = party
for f in foes:
    f.team = foes
# a soft Stagger: the lower of two dice, and 5 off the roll
zombie.stag = True
r = M.rolled(zombie, warrior, M.SK["Bite"])
check("a Stagger: the lower die", r[3], -1)
check("a Stagger: 5 off", r[5], 5)
spell, c = M.odds(zombie, warrior, M.SK["Bite"])        # Armour 14: 9 to meet, 14 with the 5 off, on the lower of two
for name, got, want in (("crit", c[0], 0.25), ("hit", c[1], 12.0), ("graze", c[2], 18.0), ("miss", c[3], 69.75)):
    check("a Staggered blow at Armour 14: %s" % name, round(100 * got, 6), want, 1e-6)
res = dict(lost=[0, 0])
M.spent(zombie, res)
check("a Stagger is spent by its roll", (zombie.stag, zombie.steady, res["lost"]), (False, M.K["STEADY_TURNS"], [0, 1]))
# Guard: the lower die and half the damage
full = M.damage(zombie, warrior, M.SK["Bite"])
warrior.guard = True
check("Guard halves", M.damage(zombie, warrior, M.SK["Bite"]), 0.5 * full)
check("Guard: the lower die", M.rolled(zombie, warrior, M.SK["Bite"])[3], -1)
warrior.guard = False
check("what Guard would save is read as half and the lower die",
      M.expect(zombie, warrior, M.SK["Bite"], True) < 0.5 * M.expect(zombie, warrior, M.SK["Bite"]), True)
# Speed: the class's or the creature's number, which is 2 + Agility at level 1, at every level
for name in M.HEROES:
    check("Speed of %s" % name, M.hero(name, 1).speed, M.NUM[name][3])
    check("Speed of %s at level 15" % name, M.hero(name, 15).speedn, M.NUM[name][3])
for name in M.ALLIES:
    check("Speed of the party's %s" % name, M.ally(name, 1).speed, M.NUM[name][3])
for name in M.ENEMIES:
    f = M.foe(name, st1, 1)
    check("Speed of the enemies' %s" % name, f.speed, f.speedn)
    check("Speed of the enemies' %s in act 3" % name, M.foe(name, M.plan()[26], 1).speedn, f.speedn)

# ---- a trick for each creature
check("a Trork's wild swings: its own roll", M.rolled(trork, tank, M.SK["Bite"])[3], 1)
check("a Trork's wild swings: rolls on it", M.rolled(warrior, trork, M.SK["Strike"])[3], 1)
tank.guard = True
check("Guard cancels its edge", M.rolled(trork, tank, M.SK["Bite"])[3], 0)
tank.guard = False
check("the Chieftain does not swing wild", M.foe("Trork Chieftain", st1, 4, D["BOSS"]).wild, False)
D["CHIEF_WILD"] = 1
check("... unless its key says so", M.foe("Trork Chieftain", st1, 4, D["BOSS"]).wild, True)
D["CHIEF_WILD"] = 0
check("a Wolf in a pack", M.rolled(wolf, tank, M.SK["Bite"])[3], 1)
trork.hp = zombie.hp = ghoul.hp = 0
check("a Wolf alone in its rank", M.rolled(wolf, tank, M.SK["Bite"])[3], 0)
trork.hp = zombie.hp = ghoul.hp = 1
check("a Pounce reaches the back rank", M.cands(wolf, M.SK["Pounce"], party), [mage, healer])
check("a Pounce is aimed there", M.pick_target(wolf, M.SK["Pounce"], party, rng).rank, "back")
check("a Bite is not", M.cands(wolf, M.SK["Bite"], party), [tank, warrior])
check("the party's Wolf has the pack too", M.ally("Wolf", 1).pack, True)
check("a Zombie stands back up from a low die", M.stays_down(zombie, M.SK["Strike"], HIT, 10), False)
check("... and stays down from 11", M.stays_down(zombie, M.SK["Strike"], HIT, 11), True)
check("... from a crit", M.stays_down(zombie, M.SK["Strike"], CRIT, 20), True)
check("... from fire", M.stays_down(zombie, M.SK["Fireball"], GRAZE, 2), True)
check("... from light", M.stays_down(zombie, M.SK["Smite"], GRAZE, 2), True)
check("anyone else falls", M.stays_down(wolf, M.SK["Strike"], GRAZE, 2), True)
check("a blunt blow on an Archer counts double", M.damage(tank, archer, M.SK["Shield Bash"]), 2.0 * tank.power * tank.out * archer.inn)
check("a blade does not", M.damage(warrior, archer, M.SK["Strike"]), warrior.power * warrior.out * archer.inn)
check("a Ghoul's Rend has a rider", M.rolled(ghoul, tank, M.SK["Rend"])[2], tank.wardn + D["RIDER"] - D["BONUS"])
check("its Bite has none", M.rolled(ghoul, tank, M.SK["Bite"])[2], None)
check("the party's Wolf does not numb", M.ally("Wolf", 1).numbs, False)
check("no chant while its key is off", M.foe("Trork Doctor Witch", st10, 4).aura, False)
D["AURA"] = 1
witch1, witch10, zombie10 = M.foe("Trork Doctor Witch", st1, 4), M.foe("Trork Doctor Witch", st10, 4), M.foe("Zombie", st10, 4)
D["AURA"] = 0
check("no chant in act 1", witch1.aura, False)
check("a chant from act 2", witch10.aura, True)
late = [witch10, zombie10]
for f in late:
    f.team = late
check("the others add a d4", M.rolled(zombie10, tank, M.SK["Bite"])[4], 1)
check("the witch herself does not", M.rolled(witch10, tank, M.SK["Hex"])[4], 0)
witch10.hp = 0
check("no witch, no d4", M.rolled(zombie10, tank, M.SK["Bite"])[4], 0)
D["TRICKS"] = 0
plain = [M.foe(n, st10, 4) for n in M.ENEMIES]
check("no tricks when they are off", any(f.wild or f.pack or f.pounces or f.stands or f.brittle or f.numbs or f.aura for f in plain), False)
D["TRICKS"] = 1

# ---- a class power for each hero
check("the four powers", [u.cp for u in party], ["Grit", "Onrush", "Draw Deep", "Daybreak"])
check("their uses", [u.cp_uses for u in party], [int(D["POWER_USES"])] * 4)
check("an ally has none", M.ally("Bear", 5).cp, None)
check("the undead", [f.name for f in foes if f.undead], ["Zombie", "Skeleton Archer", "Ghoul"])
zombie.cower = 2
M.deal(zombie, 0)
check("a blow that does nothing frees nobody", zombie.cower, 2)
M.deal(zombie, 1)
check("a creature that cowers is freed when hurt", zombie.cower, 0)
res = dict(deg=[[0] * 4, [0] * 4], flips=0, tr=dict(cowed=0), lost=[0, 0])
held = 0
for seed in range(400):                 # the Healer has no flips at level 5: each roll is read as it lies
    und = [M.foe("Zombie", st1, 4)]
    und[0].team = und
    M.daybreak(healer, und, M.Rng(seed), None, res)
    held += und[0].cower == int(D["DAYBREAK"])
check("Daybreak holds a Zombie on 5 or more", held / 400.0, 0.8, 0.05)
check("... and every roll is a hold or nothing", res["tr"]["cowed"], held)

# ---- the step-2 core still plays the same under its named set
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = subprocess.run([sys.executable, "rules_d20.py", "trace", "1", "SET=core"], cwd=here, capture_output=True, text=True).stdout
check("SET=core plays step 2's trace", out, open(os.path.join(here, "results", "d20", "core", "trace_001.txt")).read())
print("%d checks pass, %d fail" % tuple(ok))
sys.exit(1 if ok[1] else 0)
