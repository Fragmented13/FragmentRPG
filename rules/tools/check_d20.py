"""Checks on the d20 model's own arithmetic: the odds its simulated player reads, against the design doc's table
and against rolls counted one by one; the ranks; what a roll lands; Angel's three calls of Dec 10 (a soft Stagger,
Guard that halves, a Speed no level changes); each class power and each creature's trick; the sidestep and each
class's first reaction; Angel's ladder of Dec 11 behind its keys; the bar's four skills (Dec 12); and that the
step-2 core, the slices and the rules before the bar's limit still play roll for roll under their named sets.
    python3 tools/check_d20.py   (from rules/)"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rules_d20 as M
from rules_d20 import D, chances, degree, MISS, GRAZE, HIT, CRIT
DEG_NAMES = ("crit", "hit", "graze", "miss")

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
# Angel's ladder of Dec 11, taken on Dec 12 as way B (a crit earned by Luck, a 20 a quarter more). First its keys
# off, as the rules stood before it
taken = D["LUCK_PER_FACE"], D["CRIT_TOP"]
check("taken: one face for every 3 Luck, a 20 a quarter more", taken, (3, 1.25))
D["LUCK_PER_FACE"], D["CRIT_TOP"] = 0, 1.0
check("off: a 17 is a hit", degree(17, 17, 9, False), HIT)
check("the ladder: a 17 that hits is a crit", degree(17, 17, 9, False, 17), CRIT)
check("... a 16 is not", degree(16, 16, 9, False, 17), HIT)
check("... nor a 17 that falls short", degree(17, 17, 19, False, 17), GRAZE)
check("... a 20 lands whatever it needed", degree(20, 20, 30, False, 17), CRIT)
lad = chances(9, None, 0, 0, False, 17)
for name, got, want in (("crit", lad[0], 20.0), ("hit", lad[1], 40.0), ("graze", lad[2], 20.0), ("miss", lad[3], 20.0), ("a 20", lad[7], 5.0)):
    check("the ladder against Armour 14: " + name, 100 * got, want)
check("off: the odds are as before", chances(9, None, 0, 0, False)[:4], chances(9, None, 0, 0, False, 20)[:4])
check("off: everyone crits from 20", (M.crit_from(mage), M.crit_from(zombie)), (20, 20))
check("off: a crit is the crit's size", M.crit_mult(mage, 20), mage.critpow)
check("off: the mean crit is the crit's size", M.crit_mean(mage, lad), mage.critpow)
D["LUCK_PER_FACE"], luck = 3, mage.a["luck"]
mage.a["luck"] = 7
check("earned: two faces for 7 Luck", M.crit_from(mage), 18)
mage.a["luck"] = 40
check("earned: three faces at the most", M.crit_from(mage), 17)
check("earned: an enemy stays at 20", M.crit_from(zombie), 20)
D["LUCK_PER_FACE"], mage.a["luck"] = 0, luck
D["CRIT_TOP"] = 1.25
check("a better 20", M.crit_mult(mage, 20), mage.critpow * 1.25)
check("... a crit under it is a crit", M.crit_mult(mage, 18), mage.critpow)
check("... the mean of both", M.crit_mean(mage, lad), mage.critpow * (15 + 5 * 1.25) / 20, 1e-12)
D["LUCK_PER_FACE"], D["CRIT_TOP"] = taken
# as taken: the faces the design doc names, by level
for name, lv, frm in (("Warrior", 1, 19), ("Warrior", 8, 18), ("Warrior", 15, 17), ("Tank", 3, 19), ("Tank", 15, 18),
                      ("Mage", 4, 19), ("Mage", 14, 18), ("Healer", 12, 20), ("Healer", 13, 19)):
    check("as taken: the %s crits from %d at level %d" % (name, frm, lv), M.crit_from(M.hero(name, lv)), frm)
check("as taken: an enemy crits on a 20 alone", M.crit_from(zombie), 20)
check("as taken: a natural 20 does a quarter more", M.crit_mult(mage, 20), mage.critpow * 1.25)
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

# ---- the sidestep: one for every AGI_PER_SIDE points of Agility, heroes only; a blow of a third of one's health grazes
for lv in (1, 5, 10, 15):
    for u in M.make_party("coop", lv):
        check("sidesteps of the %s at level %d" % (u.name, lv), u.sides_max, u.a["agility"] // 5)
check("sidesteps at level 5", [u.sides_max for u in M.make_party("coop", 5)], [0, 1, 1, 1])
check("sidesteps at level 15", [u.sides_max for u in M.make_party("coop", 15)], [1, 2, 1, 1])
check("an ally has them too", [M.ally(n, 10).sides_max for n in M.ALLIES], [M.ally(n, 10).a["agility"] // 5 for n in M.ALLIES])
D["ALLY_SIDES"] = 0
check("... unless its key says heroes alone", M.ally("Wolf", 10).sides_max, 0)
D["ALLY_SIDES"] = 1
check("an enemy has none", M.foe("Ghoul", st10, 4).sides_max, 0)
party = M.make_party("coop", 5)
tank, warrior, mage, healer = party
for u in party:
    u.team = party
check("a blow of a third of one's health is sidestepped", M.sidesteps(mage, 20), True)       # the Mage has 60
check("a lighter one is not", M.sidesteps(mage, 19), False)
mage.shield = 5.0
check("a shield is counted first", M.sidesteps(mage, 24), False)
mage.shield = 0.0
lone = M.foe("Wolf", st1, 4)            # alone, so one die
lone.team = [lone]
full = M.damage(lone, mage, M.SK["Bite"])
check("a stage-1 Wolf's Bite is heavy for the level-5 Mage", M.sidesteps(mage, full), True)
spell, c = M.odds(lone, mage, M.SK["Bite"])
check("the player reads a blow that will be sidestepped as a graze", M.expect(lone, mage, M.SK["Bite"]),
      full * 0.5 * (c[0] + c[1] + c[2]), 1e-9)
was = mage.max_hp
mage.max_hp = int(3 * 1.2 * full)       # a hero for whom that blow is light, and only its crit heavy
check("... a lighter blow as it lies, and only its crit as a graze", M.expect(lone, mage, M.SK["Bite"]),
      full * (c[0] * 0.5 + c[1] + c[2] * 0.5), 1e-9)
mage.max_hp = was
spell, c = M.odds(zombie, mage, M.SK["Bite"])
mage.sides = 0
check("... and every blow as it lies once the sidesteps are gone", M.expect(zombie, mage, M.SK["Bite"]),
      M.damage(zombie, mage, M.SK["Bite"]) * (c[0] * M.crit_mean(zombie, c) + c[1] + c[2] * 0.5), 1e-9)
check("... an enemy's only crit is a natural 20, which does a quarter more", M.crit_mean(zombie, c), zombie.critpow * 1.25, 1e-12)


def blank():
    return dict(deg=[[0] * 4, [0] * 4], at=[0, 0], hurt=[0.0, 0.0], flips=0, lost=[0, 0],
                tr=dict(stood=0, numb=0, cowed=0), re=dict(side=0, step=0, payback=0, afterglow=0, vigil=0))


def first_die(lines):
    """The die of the first roll a log shows (the kept die of a single roll)."""
    return int(lines[0].split("rolls ")[1].split(",")[0].split()[0].split("/")[0])


seen = [0, 0]
for seed in range(300):
    m = M.hero("Mage", 5)
    z = M.foe("Wolf", st1, 4)
    m.team, z.team = [m], [z]
    lines, res = [], blank()
    M.attack(z, [m], M.SK["Bite"], M.Rng(seed), lines.append, res)
    full = M.damage(z, m, M.SK["Bite"])
    if "sidestepped" in lines[0]:
        seen[0] += 1
        check("a sidestepped blow grazes (seed %d)" % seed, (60 - m.hp, m.sides), (max(1, int(full * 0.5 + 0.5)), 0))
    elif ": hit" in lines[0] or ": crit" in lines[0]:
        seen[1] += 1
check("every hit on a hero with a sidestep was sidestepped", (seen[0] > 100, seen[1]), (True, 0))

# ---- a first reaction for each class
check("the four reactions", [u.react for u in party], ["Step In", "Payback", "Afterglow", "Vigil"])
check("an ally has none", M.ally("Owl", 5).react, None)
for u in party:
    u.steppers, u.sides = [tank], 0
zombie.stag = False
check("Step In: the first attack on an ally in his rank", M.rolled(zombie, warrior, M.SK["Bite"])[3], -1)
check("... not on himself", M.rolled(zombie, tank, M.SK["Bite"])[3], 0)
check("... not on the other rank", M.rolled(archer, mage, M.SK["Shot"])[3], 0)
D["STEP_IN"] = 2
check("... unless its key gives it the Warden's width", (M.rolled(archer, mage, M.SK["Shot"])[3], M.rolled(zombie, warrior, M.SK["Bite"])[3]), (-1, -1))
D["STEP_IN"] = 1
res = blank()
M.attack(zombie, [warrior], M.SK["Bite"], M.Rng(3), None, res)
check("... and it is used by that attack", (tank.stepped, res["re"]["step"]), (True, 1))
check("... so the round's next one is rolled plainly", M.rolled(zombie, warrior, M.SK["Bite"])[3], 0)
read = 0
for seed in range(200):                 # the attack it stands by is read off the lower of its two dice
    t, w = M.hero("Tank", 5), M.hero("Warrior", 5)
    z = M.foe("Zombie", st1, 4)
    t.team = w.team = [t, w]
    z.team, t.steppers, w.steppers, w.sides, w.react = [z], [t], [t], 0, None
    lines = []
    M.attack(z, [w], M.SK["Bite"], M.Rng(seed), lines.append, blank())
    a, b = [int(x) for x in lines[0].split("rolls ")[1].split(",")[0].split("/")]
    need = w.armour - D["BONUS"]
    want = M.DEG[degree(min(a, b), min(a, b), need, False)]
    read += (want in lines[0]) and (a != b)
    check("Step In reads the lower die (seed %d)" % seed, want in lines[0], True)
check("... on rolls where the two dice differ", read > 150, True)
fired = quiet = 0
for seed in range(300):
    w = M.hero("Warrior", 5)
    z = M.foe("Zombie", st1, 4)
    w.team, z.team, w.sides = [w], [z], 0
    lines, res = [], blank()
    M.attack(z, [w], M.SK["Bite"], M.Rng(seed), lines.append, res)
    low = first_die(lines) <= 5
    check("Payback answers a die of 5 or less, and no other (seed %d)" % seed, res["re"]["payback"], 1 if low and w.hp > 0 else 0)
    fired += res["re"]["payback"]
    if res["re"]["payback"]:
        check("... with a Strike at the attacker (seed %d)" % seed, "Warrior Strike Zombie" in lines[2], True)
        check("... once a round (seed %d)" % seed, w.paid, True)
check("Payback fires on about a quarter of the blows at him", fired / 300.0, 0.25, 0.06)
glows = 0
for seed in range(300):
    m = M.hero("Mage", 5)
    z = M.foe("Trork Chieftain", st1, 4, D["BOSS"])            # enough health to take a spell and its echo
    m.team, z.team, m.mana, m.flips = [M.hero("Tank", 5), m], [z], 30.0, 0       # behind a front, so one die
    lines, res = [], blank()
    M.attack(m, [z], M.SK["Fireball"], M.Rng(seed), lines.append, res)
    high = first_die(lines) >= 15
    echo = [l for l in lines if "Afterglow" in l]
    check("Afterglow answers a die of 15 or more, and no other (seed %d)" % seed, (len(echo), res["re"]["afterglow"]), (int(high), int(high)))
    if high:
        dmg = int(lines[0].split(" for ")[1].split()[0])
        check("... with half of what the spell did (seed %d)" % seed, int(echo[0].split("Afterglow, ")[1].split()[0]), max(1, int(dmg * 0.5 + 0.5)))
    check("... and her mana is not touched (seed %d)" % seed, m.mana, 30.0)
    glows += res["re"]["afterglow"]
check("Afterglow fires on about three spells in ten", glows / 300.0, 0.30, 0.06)
D["ECHO"] = 0
m = M.hero("Mage", 5)
z = M.foe("Trork Chieftain", st1, 4, D["BOSS"])
m.team, z.team, m.mana, m.flips = [M.hero("Tank", 5), m], [z], 30.0, 0
lines = []
seed = next(sd for sd in range(300) if 1 + int(M.Rng(sd).unit() * 20) >= 15)
M.attack(m, [z], M.SK["Fireball"], M.Rng(seed), lines.append, blank())
check("with no echo, the first draft: the mana comes back", (first_die(lines) >= 15, m.mana), (True, 40.0))
D["ECHO"] = 0.5
m = M.hero("Mage", 5)
z = M.foe("Zombie", st1, 4)
m.team, z.team, m.mana = [m], [z], 30.0
lines = []
M.attack(m, [z], M.SK["Strike"], M.Rng(5), lines.append, blank())
check("a Strike costs nothing and has no echo", (m.mana, any("Afterglow" in l for l in lines)), (30.0, False))
mended = 0
for seed in range(300):                 # Vigil: a blow that leaves an ally under a third is answered with a mend
    t, w, h = M.hero("Tank", 5), M.hero("Warrior", 5), M.hero("Healer", 5)
    z = M.foe("Trork Warrior", st1, 4)
    t.team = w.team = h.team = [t, w, h]
    z.team, w.react, w.sides, w.hp, h.mana = [z], None, 0, 40, 20.0
    for u in (t, w, h):
        u.keepers = [h]
    lines, res = [], blank()
    M.attack(z, [w], M.SK["Bite"], M.Rng(seed), lines.append, res)
    took = int(lines[0].split(" for ")[1].split()[0]) if " for " in lines[0] else 0
    low = 0 < 40 - took < 78 / 3.0
    check("Vigil mends an ally a blow leaves under a third, and no other (seed %d)" % seed,
          (res["re"]["vigil"], w.hp, h.mana), (1, 40 - took + int(h.magic * 0.6 + 0.5), 15.0) if low else (0, max(0, 40 - took), 20.0))
    mended += res["re"]["vigil"]
check("... which these blows did often enough to count", mended > 60, True)
t, w, h = M.hero("Tank", 5), M.hero("Warrior", 5), M.hero("Healer", 5)
z = M.foe("Trork Warrior", st1, 4)
t.team = w.team = h.team = [t, w, h]
z.team, w.react, w.sides, w.hp, h.mana, h.vigiled = [z], None, 0, 30, 20.0, True
for u in (t, w, h):
    u.keepers = [h]
res = blank()
for seed in range(40):
    w.hp = 30
    M.attack(z, [w], M.SK["Bite"], M.Rng(seed), None, res)
check("... once a round", (res["re"]["vigil"], h.mana), (0, 20.0))
h.vigiled, h.mana = False, 4.0
for seed in range(40):
    w.hp = 30
    M.attack(z, [w], M.SK["Bite"], M.Rng(seed), None, res)
check("... and only while she has the mana", res["re"]["vigil"], 0)
party = M.make_party("coop", 5)
res = blank()
res["re"]["raise"] = 0
party[1].hp = 0
M.raise_up(party[1], party, None, res)
check("no ally is stood back up: that draft is off", party[1].hp, 0)
D["RAISE"] = 0.25
party = M.make_party("coop", 5)
tank, warrior, mage, healer = party
warrior.hp = 0
M.raise_up(warrior, party, None, res)
check("the first draft, behind its key: the first to fall stands at a quarter", (warrior.hp, healer.raised, healer.vigils, res["re"]["raise"]), (20, True, 0, 1))
mage.hp = 0
M.raise_up(mage, party, None, res)
check("... and the second stays down", (mage.hp, res["re"]["raise"]), (0, 1))
D["RAISE"] = 0.0
D["REACTIONS"] = D["AGI_PER_SIDE"] = 0
check("no reaction and no sidestep when they are off", [(u.react, u.sides_max) for u in M.make_party("coop", 9)], [(None, 0)] * 4)
D["REACTIONS"], D["AGI_PER_SIDE"] = 1, 3

# ---- the bar: four skills beside the Strike, a fifth lets one go (Angel, Dec 12)
def names(u):
    return [s["name"] for s in u.kit]


check("the Warrior at 9 lets Rally go, and Sunder takes its key", names(M.hero("Warrior", 9)), ["Strike", "Heavy Blow", "Cleave", "Shatter", "Sunder"])
check("the Mage at 10 has room for Earth Armor", names(M.hero("Mage", 10)), ["Strike", "Frost Bolt", "Explosion", "Lava Wave", "Earth Armor"])
check("the Mage at 11 lets Explosion go, and Black Hole takes its key", names(M.hero("Mage", 11)), ["Strike", "Frost Bolt", "Black Hole", "Lava Wave", "Earth Armor"])
check("the Healer at 9 lets Circle go", names(M.hero("Healer", 9)), ["Strike", "Mend", "Smite", "Sanctuary", "Ward"])
check("the Tank at 9 lets Taunt go", names(M.hero("Tank", 9)), ["Strike", "Shield Bash", "Hold the Line", "Bulwark", "Slam"])
check("no hero at any level carries more than CARRY beside its Strike",
      max(len(M.hero(n, lv).kit) for n in M.HEROES for lv in range(1, 16)), 1 + int(D["CARRY"]))
check("under CARRY every level's kit is v0.3's", all(names(M.hero(n, lv)) == M.known(M.HEROES[n], lv)
                                                    for n in M.HEROES for lv in range(1, 16) if len(M.known(M.HEROES[n], lv)) <= 1 + D["CARRY"]), True)
check("each class lets go a skill of its own kit, never the Strike", all(
    x != "Strike" and x in [s for lv, s in ({"Ranger": M.RANGER_T, "Skald": M.SKALD_T}.get(n) or M.HEROES[n])["kit"]]
    for n, picks in M.LETS_GO.items() for x in picks), True)
keep = dict(M.LETS_GO)
M.LETS_GO.clear()
check("with no pick a class lets the new skill go", names(M.hero("Warrior", 15)), ["Strike", "Heavy Blow", "Cleave", "Shatter", "Rally"])
M.LETS_GO["Warrior"] = ("Sunder",)
check("... and so with the new skill as its pick", names(M.hero("Warrior", 15)), ["Strike", "Heavy Blow", "Cleave", "Shatter", "Rally"])
M.LETS_GO.update(keep)
D["CARRY"] = 0
check("CARRY=0: every skill of the level", names(M.hero("Warrior", 9)), ["Strike", "Heavy Blow", "Cleave", "Shatter", "Rally", "Sunder"])
D["CARRY"] = 4

# ---- styles, the draft's step 5's first slice (proposed Dec 13): off, and each rule behind its style
check("no hero wears a style while START is all 0", [u.style for u in M.make_party("coop", 12)], [None] * 4)
check("every class has two styles", sorted(n for two in M.STYLE_OF.values() for n in two), sorted(M.STYLE_NAME))
party = M.make_party("coop", 9)
tank, warrior, mage, healer = party
foes = [M.foe("Trork Warrior", dict(stage=12, act=2, level=8), 4)]
for u in party + foes:
    u.reset()
    u.team, u.opp = (party, foes) if u.side == 0 else (foes, party)
wolfish = foes[0]
wolfish.wild = False
base = M.rolled(warrior, wolfish, M.SK["Strike"])
warrior.style = "berserker"
check("the Berserker rolls two dice, the higher", M.rolled(warrior, wolfish, M.SK["Strike"])[3], base[3] + 1)
one = M.rolled(wolfish, tank, M.SK["Bite"])[3]
full = M.rolled(wolfish, warrior, M.SK["Bite"])[3]
warrior.hp = int(warrior.max_hp * 0.4)
check("... and whoever strikes him rolls two dice too, only while he is under half his health (Angel, Dec 13)",
      (full, M.rolled(wolfish, warrior, M.SK["Bite"])[3]), (one, one + 1))
warrior.hp = warrior.max_hp
D["BERSERK_BOTH"] = 1.0
check("... the first draft: always", M.rolled(wolfish, warrior, M.SK["Bite"])[3], one + 1)
D["BERSERK_BOTH"] = 0.5
warrior.style = "crusader"
check("an ally beside the Crusader has CRUSADE_COVER more Armour against a blow",
      M.rolled(wolfish, tank, M.SK["Bite"])[1] - M.rolled(wolfish, warrior, M.SK["Bite"])[1], D["CRUSADE_COVER"] + tank.armour - warrior.armour)
warrior.style = None
wolfish.chill = 2
plain = M.rolled(wolfish, tank, M.SK["Bite"])
mage.style = "ice"
icy = M.rolled(wolfish, tank, M.SK["Bite"])
check("with an Ice Mage, a chilled enemy keeps the lower of two dice in place of a d4 off", (icy[3], icy[4]), (plain[3] - 1, 0))
mage.style = None
wolfish.chill = 0
healer.style = "dawn"
owed_none = M.rolled(healer, wolfish, M.SK["Smite"])[3]
healer.dawn = True
check("a mend owes the Dawn Priest two dice on her next Smite", M.rolled(healer, wolfish, M.SK["Smite"])[3], owed_none + 1)
healer.style, healer.dawn = None, False
tank.style = "warden"
for p in party:
    p.steppers = [tank]
check("the Warden steps in for an ally in either rank", (M.steps_in(wolfish, mage) is not None, M.steps_in(wolfish, warrior) is not None), (True, True))
tank.style = None
check("... and the Tank without it for his own rank alone", (M.steps_in(wolfish, mage) is not None, M.steps_in(wolfish, warrior) is not None), (False, True))
D["START"]["Mage"] = 1
check("START puts a hero in a style from the start", M.hero("Mage", 3).style, "fire")
D["START"]["Mage"] = 0
tank.style = "juggernaut"
bare = M.rolled(wolfish, tank, M.SK["Bite"])[1]
tank.jugh = 2
check("each blow that landed on the Juggernaut is an Armour for the fight (Angel, Dec 13)", M.rolled(wolfish, tank, M.SK["Bite"])[1], bare + 2)
D["JUG_ARMOUR"] = 0
check("... the first draft (a d4 on his next roll in place): blows taken harden him not at all", M.rolled(wolfish, tank, M.SK["Bite"])[1], bare)
D["JUG_ARMOUR"] = 1
tank.jugh = 0
plain_dmg = M.damage(tank, wolfish, M.SK["Strike"])
tank.jugd = 2
D["JUG_DMG"] = 0.25
check("JUG_DMG: two blows taken make his blow in hand half again as heavy", round(M.damage(tank, wolfish, M.SK["Strike"]) / plain_dmg, 6), 1.5)
D["JUG_DMG"] = 0
tank.jugd = 0
tank.style = None

# ---- the Ice Mage's faces (Angel, Dec 13): a spell of hers whose die shows 13 to 15 also chills
def iced(seed):
    """The Ice Mage's Fireball at a boss: the log's one die (None for two) and whether it chilled."""
    m = M.hero("Mage", 9)
    z = M.foe("Trork Chieftain", st1, 4, D["BOSS"])
    m.team, z.team, m.mana, m.flips, m.style = [M.hero("Tank", 9), m], [z], 60.0, 0, "ice"
    lines = []
    res = blank()
    res["st"] = dict(chill=0)
    M.attack(m, [z], M.SK["Fireball"], M.Rng(seed), lines.append, res)
    dice = lines[0].split("rolls ")[1].split(",")[0].split()[0]
    return (None if "/" in dice else int(dice)), z.chill > 0


for face_ok, want in ((lambda f: 13 <= f <= 15, True), (lambda f: f >= 16, False)):
    face, chilled = next(r for r in map(iced, range(500)) if r[0] is not None and face_ok(r[0]))
    check("the Ice Mage's Fireball on a die of %d chills: %s" % (face, want), chilled, want)

# styles that grow (RANKS, a draft): off, a rank changes nothing; on, a style's numbers follow its rank
fiery = M.hero("Mage", 9)
fiery.style, fiery.srank = "fire", 3
check("styles that grow, off: a rank changes nothing", M.widen(fiery), 0)
D["RANKS"] = 1
check("styles that grow, on: a rank III Fire Mage's set faces start two lower", M.widen(fiery), 2)
mad = M.hero("Warrior", 9)
mad.style, mad.hp = "berserker", 1
zed = M.foe("Zombie", st1, 1)
plain = M.damage(mad, zed, M.SK["Strike"])
mad.srank = 3
check("... and a rank III Berserker's blows under half his health do 1.45 times", M.damage(mad, zed, M.SK["Strike"]) / plain * D["BERSERK"], 1.45)
D["RANKS"] = 0

# subclasses (TRADES, a proposal): off, a style takes nothing away; on, each gives up its first draft's part
start0 = dict(D["START"])
D["START"] = {"Mage": 1, "Warrior": 2, "Tank": 2}
fire_mage, crusader, juggernaut = M.hero("Mage", 9), M.hero("Warrior", 9), M.hero("Tank", 9)
check("subclasses, off: a Fire Mage from stage 1 still carries Earth Armor", "Earth Armor" in [k["name"] for k in fire_mage.kit], True)
D["TRADES"] = 1
fire_mage, crusader, juggernaut = M.hero("Mage", 9), M.hero("Warrior", 9), M.hero("Tank", 9)
check("subclasses, on: the Fire Mage never learns Earth Armor, the Crusader has no reaction, the Juggernaut no power",
      ("Earth Armor" in [k["name"] for k in fire_mage.kit], crusader.react, juggernaut.cp), (False, None, None))
D["TRADES"] = 0
D["START"] = start0

# spell upgrades (UPGRADES, a proposal): a rank of each kind does what its entry in UPS says
D["UPGRADES"] = 1
burner, goal = M.hero("Mage", 9), M.foe("Zombie", st1, 1)
plain = M.damage(burner, goal, M.SK["Explosion"])
def upgraded(u, ups):
    """A hero with these upgrades, as a run's wear() gives them: its modifiers from its ranks."""
    u.ups = dict(ups)
    u.mods = M.up_mods(u)
    M.restat(u)


upgraded(burner, {"Kindle": 3})
check("spell upgrades: Kindle III, the fire spells do 30% more", M.damage(burner, goal, M.SK["Explosion"]) / plain, 1.30)
wall = M.hero("Tank", 9)
hit = M.damage(goal, wall, M.SK["Bite"])
upgraded(wall, {"Thick Skin": 3})
check("... Thick Skin III, the blows on him do 15% less", M.damage(goal, wall, M.SK["Bite"]) / hit, 0.85)
priest = M.hero("Healer", 9)
upgraded(priest, {"Greater Mend": 2})
check("... Greater Mend II, her heals do 30% more", M.sparts(priest, M.SK["Mend"], "mult")[1], 1.30)
check("... Kindle III, a fire spell's Burn holds a turn more", M.sparam(burner, M.SK["Fireball"], "turns"), M.SK["Fireball"]["turns"] + 1)
D["UPGRADES"] = 0
check("... and off, a run gives no hero a modifier", [u.mods for u in M.make_party("coop", 9, None, dict(ups={0: {"Thick Skin": 3}}))],
      [[]] * 4)

# ---- state per seat (Dec 16): two of a class each keep their own reaction, upgrades and rank
t1, t2, w, m = M.hero("Tank", 5), M.hero("Tank", 5), M.hero("Warrior", 5), M.hero("Mage", 5)
z = M.foe("Zombie", st1, 4)
two = [t1, t2, w, m]
M.fight(two, [z], M.Rng(1))
check("two Tanks: a fight wires both Step Ins to every member, in seat order", [p.steppers for p in two], [[t1, t2]] * 4)
for u in two:
    u.reset()
    u.team, u.sides = two, 0
z.team = [z]
check("two Tanks: the round's first attack on an ally is his first Tank's", M.steps_in(z, w), t1)
M.attack(z, [w], M.SK["Bite"], M.Rng(3), None, blank())
check("... the second attack is the second Tank's", (t1.stepped, t2.stepped, M.steps_in(z, w)), (True, False, t2))
M.attack(z, [w], M.SK["Bite"], M.Rng(4), None, blank())
check("... and the third is rolled plainly", (t2.stepped, M.steps_in(z, w)), (True, None))
for u in two:
    u.reset()
t2.rank = "back"                        # each for his own rank: the second Tank stands behind
check("each Tank steps in for his own rank", (M.steps_in(z, w), M.steps_in(z, m)), (t1, t2))
h1, h2, w = M.hero("Healer", 5), M.hero("Healer", 5), M.hero("Warrior", 5)
z = M.foe("Trork Warrior", st1, 4)
three = [h1, h2, w]
for u in three:
    u.team, u.keepers = three, [h1, h2]
z.team, w.react, w.sides = [z], None, 0
seed = None
for sd in range(300):                   # a blow that leaves the Warrior under a third, so that a Vigil answers it
    h1.vigiled = h2.vigiled = False
    h1.mana = h2.mana = 20.0
    w.hp = 40
    res = blank()
    M.attack(z, [w], M.SK["Bite"], M.Rng(sd), None, res)
    if res["re"]["vigil"]:
        seed = sd
        break
check("two Healers: the first in seat order answers a low blow", (seed is not None, h1.vigiled, h2.vigiled, h2.mana), (True, True, False, 20.0))
w.hp = 40
res = blank()
M.attack(z, [w], M.SK["Bite"], M.Rng(seed), None, res)
check("... and the next one that round is the second's own Vigil", (res["re"]["vigil"], h2.vigiled, h2.mana), (1, True, 15.0))
w.hp = 40
res = blank()
M.attack(z, [w], M.SK["Bite"], M.Rng(seed), None, res)
check("... after which neither has one left this round", res["re"]["vigil"], 0)
D["UPGRADES"] = 1
mages = [M.hero("Mage", 8), M.hero("Mage", 8), M.hero("Tank", 8), M.hero("Healer", 8)]
state = dict(ups={})
M.pick_ups(mages, state, 1, 8, M.Rng(3))
check("two Mages each keep their own upgrades: four ranks each from levels 2 to 8",
      [sum(state["ups"][i].values()) for i in (0, 1)], [4, 4])
state["ups"][1] = {"Deep Well": 2}
M.wear(mages, state)
check("... worn by seat", (mages[0].ups == state["ups"][0], mages[1].ups), (True, {"Deep Well": 2}))
D["UPGRADES"] = 0
state = dict(styles=((0, "fire"), (1, "fire")), ranks={}, ups={})
M.wear(mages, state)
M.climb(mages, state, {"fire"}, {})
check("... and two Fire Mages each climb their own rank", (state["ranks"], mages[0].srank, mages[1].srank), ({0: 2, 1: 2}, 2, 2))

# ---- one parameter lookup per unit (Dec 16): param, ustat and sparam
mg, zz = M.hero("Mage", 9), M.foe("Zombie", st1, 1)
check("no modifiers: param gives D's own value", all(M.param(mg, k) is D[k] for k in M.PARAM_KEYS), True)
check("... and a skill's own fields", all(M.sparam(mg, sk, f) is sk[f] for sk in M.SK.values() for f in M.SKILL_FIELDS), True)
mg.mods = [{"key": "ECHO", "add": 0.1}, {"key": "ECHO", "mul": 2.0}, {"key": "ECHO", "add": 0.15}]
check("adds first, then each mul: (0.5 + 0.1 + 0.15) * 2", M.param(mg, "ECHO"), (D["ECHO"] + (0.1 + 0.15)) * 2.0, 0.0)
mg.mods.append({"key": "ECHO", "set": 0.3})
mg.mods.append({"key": "ECHO", "set": 0.2})
check("... and the last set wins over all of them", M.param(mg, "ECHO"), 0.2)
check("... another unit's numbers are its own", M.param(M.hero("Mage", 9), "ECHO"), D["ECHO"])
mg.mods = []
plain = M.damage(mg, zz, M.SK["Fireball"])
mg.mods = [{"key": "mult@element:fire", "mul": 1.10}]
check("mult@element:fire: 10% more on a fire spell", M.damage(mg, zz, M.SK["Fireball"]), plain * 1.10)
check("... none on the others", M.damage(mg, zz, M.SK["Frost Bolt"]), M.damage(M.hero("Mage", 9), zz, M.SK["Frost Bolt"]))
mg.mods = [{"key": "turns@Frost Bolt", "add": 1}, {"key": "cost@kind:attack", "add": -2}]
check("turns@<skill> and cost@kind:<kind>", (M.sparam(mg, M.SK["Frost Bolt"], "turns"), M.sparam(mg, M.SK["Fireball"], "cost")),
      (M.SK["Frost Bolt"]["turns"] + 1, M.SK["Fireball"]["cost"] - 2))
wall = M.hero("Tank", 9)
hit = M.damage(zz, wall, M.SK["Bite"])
wall.mods = [{"key": "taken", "add": 0.25}, {"key": "armour", "add": -2}, {"key": "flips", "set": 0}]
M.restat(wall)
check("taken, armour and flips on the unit itself", (round(M.damage(zz, wall, M.SK["Bite"]) / hit, 9), wall.armour, wall.flips_max),
      (0.75, wall.base_armour - 2, 0))

# ---- cards that paint (Dec 16, prompt C1): the file, the loader and its modifiers
import copy as _copy
check("the card file: 50 cards and 10 evolutions (C3: twelve and four more; C5: the Ranger's ten and two), every name known to the model",
      (len(M.CARDS), len(M.EVOS), M.card_errors(M.CARD_DATA)), (50, 10, []))
bad = _copy.deepcopy(M.CARD_DATA)
bad["cards"][0]["mods"][0]["key"] = "mult@colour:red"
bad["cards"][1]["paints"][0]["do"][0]["verb"] = "push"
bad["cards"][4]["paints"][0]["if"]["tgt_status"] = ["wet"]
bad["evolutions"][0]["base"] = "Ice Spear"
check("... and a file that names an unknown key, verb, status or skill is refused", len(M.card_errors(bad)), 4)
ok_ = _copy.deepcopy(M.CARD_DATA)
ok_["evolutions"][0]["deed"] = dict(count="kills:Frost Bolt", at=3, text="3 kills by Frost Bolt")
bad_ = _copy.deepcopy(M.CARD_DATA)
bad_["evolutions"][0]["deed"] = dict(count="kills:Ice Spear", at=3, text="")
check("a deed \"kills:<skill>\" is accepted for a skill the model knows, refused for one it does not",
      (M.card_errors(ok_), len(M.card_errors(bad_))), ([], 1))

mk = M.hero("Mage", 9)
mk.cards = {"Kindle": 3, "Frostbite": 2}
mk.mods = M.card_mods(mk)
check("a card's modifiers, one value a rank, in the order taken", mk.mods,
      [{"key": "mult@element:fire", "mul": 1.3}, {"key": "turns@element:fire", "add": 1},
       {"key": "graze_kw@kw:chill", "set": 1}, {"key": "turns@kw:chill", "add": 1}])
check("... @kw:chill reaches Frost Bolt's turns and graze_kw", (M.sparam(mk, M.SK["Frost Bolt"], "turns"),
      M.sparam(mk, M.SK["Frost Bolt"], "graze_kw"), M.sparam(mk, M.SK["Fireball"], "graze_kw")), (M.SK["Frost Bolt"]["turns"] + 1, 1, 0))
check("... a chill lands on a graze with graze_kw, not without", (M.kw_lands(M.SK["Frost Bolt"], True, GRAZE, 3, None, mk),
      M.kw_lands(M.SK["Frost Bolt"], True, GRAZE, 3, None)), (True, False))
wk = M.hero("Warrior", 9)
wk.mods = [{"key": "mult@target:one", "mul": 1.2}]
check("@target:one reaches a one-target blow and not a blow on several",
      (M.sparam(wk, M.SK["Heavy Blow"], "mult"), M.sparam(wk, M.SK["Cleave"], "mult")), (M.SK["Heavy Blow"]["mult"] * 1.2, M.SK["Cleave"]["mult"]))
plain_from = M.crit_from(wk)
wk.mods = [{"key": "crit_face", "add": -2}]
check("crit_face: the crit starts lower, never below 17", M.crit_from(wk), max(17, plain_from - 2))
bash_need = M.rolled(wk, zz, M.SK["Shield Bash"])[2]
wk.mods = [{"key": "rider_off@Shield Bash", "add": -3}]
check("rider_off: the rider is read against its number less 3", M.rolled(wk, zz, M.SK["Shield Bash"])[2], bash_need - 3)

# ---- paint on loaded dice: one check a verb and a condition, the stacking rule (a test card "T", not in the file)
import collections as _col


def tcard(rows, cls="Warrior"):
    M.CARDS["T"] = dict(id="T", cls=cls, kind="up", tag="x", cap=1, mods=[], paints=rows)


def row(do, faces=(1, 20), when="hit", on="own", **cond):
    return dict(on=on, faces=list(faces), when=when, **({"if": cond} if cond else {}), do=do)


def seed_for(face):
    return next(sd for sd in range(5000) if M.d20(M.Rng(sd)) == face)


def blow(cls, rows, skl, face, prep=None, holder=True, foe="Trork Chieftain"):
    """One blow of a hero (behind a Tank, so one die) at a big enemy, its die loaded to face."""
    tcard(rows, cls)
    t, a = M.hero("Tank", 9), (M.hero(cls, 9) if cls != "Tank" else M.hero("Tank", 9))
    z, z2 = M.foe(foe, st1, 4, D["BOSS"] if foe == "Trork Chieftain" else None), M.foe("Zombie", st1, 4)
    for u in (t, a, z, z2):
        u.reset()
    t.team = a.team = [t, a]
    z.team = z2.team = [z, z2]
    t.opp = a.opp = [z, z2]
    z.opp = z2.opp = [t, a]
    t.slot, a.slot, z.slot, z2.slot = 0, 1, 2, 3
    a.flips, a.mana, a.sides = 0, 30.0, 0
    a.cards = {"T": 1} if holder else {}
    if prep:
        prep(a, t, z, z2)
    lines, res = [], blank()
    res["st"], res["deeds"] = _col.defaultdict(int), set()
    M.attack(a, [z], M.SK[skl], M.Rng(seed_for(face)), lines.append, res)
    return a, t, z, z2, lines


def dealt(lines):
    return int(lines[0].split(" for ")[1].split()[0])


def fired(lines):
    return sum(1 for l in lines if "'s T:" in l)


D["CARDS"] = 1
plain = dealt(blow("Warrior", [], "Strike", 15)[4])
check("verb more: a hit does half again", dealt(blow("Warrior", [row([dict(verb="more", x=0.5)])], "Strike", 15)[4]),
      max(1, int(plain * 1.5 + 0.5)))
check("stacking: two more on one target keep the larger, never the sum",
      dealt(blow("Warrior", [row([dict(verb="more", x=0.3)]), row([dict(verb="more", x=0.5)])], "Strike", 15)[4]),
      max(1, int(plain * 1.5 + 0.5)))
a, t, z, z2, lines = blow("Warrior", [row([dict(verb="crit")])], "Strike", 15)
check("verb crit: a hit is read as a crit", ("crit (painted)" in lines[0], dealt(lines)),
      (True, max(1, int(M.damage(a, z, M.SK["Strike"]) * M.crit_mult(a, 15) + 0.5))))
check("verb status: the target is chilled two turns", blow("Warrior", [row([dict(verb="status", s="chill", turns=2)])], "Strike", 15)[2].chill, 2)
a, t, z, z2, lines = blow("Warrior", [row([dict(verb="status", s="burn", turns=2, who="beside")])], "Strike", 15)
check("... who beside: the enemy next to it in its rank", (z.burn_t, z2.burn_t), (0, 2))


def burning(a, t, z, z2):
    z.burn_t, z.burn_d = 2, 10.0


a, t, z, z2, lines = blow("Warrior", [row([dict(verb="tick")])], "Strike", 15, burning)
check("verb tick: a burning target takes one Burn now, a turn shorter", (z.burn_t, z.max_hp - z.hp), (1, plain + 10))
a, t, z, z2, lines = blow("Warrior", [row([dict(verb="end", s=["burn", "chill"])])], "Strike", 15,
                          lambda a, t, z, z2: (burning(a, t, z, z2), setattr(z, "chill", 2)))
check("verb end: those statuses leave it", (z.burn_t, z.chill), (0, 0))
a, t, z, z2, lines = blow("Tank", [row([dict(verb="goad", turns=1)])], "Strike", 15,
                          lambda a, t, z, z2: z.intents.append([M.SK["Crush"], a.team[1]]))
check("verb goad: its next attack goes at the holder, and its shown attack says so", (z.goad_by is a, z.goad_n, z.intents[0][1] is a),
      (True, 1, True))
check("verb skip: it loses its next action", blow("Warrior", [row([dict(verb="skip", turns=1)])], "Strike", 15)[2].skip, 1)
a, t, z, z2, lines = blow("Warrior", [row([dict(verb="mend", who="most_hurt", of="dmg", x=0.5)])], "Strike", 15,
                          lambda a, t, z, z2: setattr(t, "hp", 10))
check("verb mend: the most hurt ally by a share of the damage", t.hp, 10 + int(plain * 0.5 + 0.5))
a, t, z, z2, lines = blow("Warrior", [row([dict(verb="d4", who="most_hurt")])], "Strike", 15, lambda a, t, z, z2: setattr(t, "hp", 10))
check("verb d4: the most hurt ally is owed a d4", t.d4_owed, True)
r1, r2 = M.Rng(9), M.Rng(9)
t.team, t.opp, t.flips = [t], [z], 0
M.attack(t, [z], M.SK["Strike"], r1, None, dict(blank(), st=_col.defaultdict(int), deeds=set()))
check("... drawn with the roll it sits on, once", (t.d4_owed, r1.unit() == [r2.unit() for _ in range(3)][2]), (False, True))
a, t, z, z2, lines = blow("Mage", [row([dict(verb="mana", of="max", x=0.1)])], "Fireball", 15)
check("verb mana: a share of the holder's mana", a.mana, min(a.max_mana, 30.0 + 0.1 * a.max_mana))
a, t, z, z2, lines = blow("Warrior", [row([dict(verb="strike", at="another")], when="kill")], "Strike", 15,
                          lambda a, t, z, z2: setattr(z, "hp", 1))
check("verb strike: a kill gives a free Strike at another enemy", (any("a free Strike" in l for l in lines),
      any(l.startswith("  Warrior Strike Zombie") for l in lines)), (True, True))


def foe_roll(rows, chilled, face):
    tcard(rows, "Mage")
    m, t = M.hero("Mage", 9), M.hero("Tank", 9)
    z = M.foe("Trork Warrior", st1, 4)
    for u in (m, t, z):
        u.reset()
    m.team = t.team = [t, m]
    z.team, z.opp, m.opp, t.opp = [z], [t, m], [z], [z]
    z.wild, t.sides, m.cards, z.chill = False, 0, {"T": 1}, 2 if chilled else 0
    lines = []
    M.attack(z, [t], M.SK["Bite"], M.Rng(seed_for(face)), lines.append, dict(blank(), st=_col.defaultdict(int), deeds=set()))
    return lines


lose = [row([dict(verb="lose_action")], faces=(1, 2), when="any", on="foe_any", att_status="chill")]
check("verb lose_action (foe_any): a chilled enemy whose die shows 1 or 2 loses its action",
      (any("loses its action" in l for l in foe_roll(lose, True, 2)), any("loses its action" in l for l in foe_roll(lose, False, 2)),
       any("loses its action" in l for l in foe_roll(lose, True, 3))), (True, False, False))
check("condition faces: 16 to 20 fires on 16, not on 15", (fired(blow("Warrior", [row([dict(verb="skip")], faces=(16, 20))], "Strike", 16)[4]),
      fired(blow("Warrior", [row([dict(verb="skip")], faces=(16, 20))], "Strike", 15)[4])), (1, 0))
check("condition when: a crit row does not fire on a hit", fired(blow("Warrior", [row([dict(verb="skip")], when="crit")], "Strike", 15)[4]), 0)
check("condition skill", (fired(blow("Warrior", [row([dict(verb="skip")], skill=["Strike"])], "Strike", 15)[4]),
      fired(blow("Warrior", [row([dict(verb="skip")], skill=["Heavy Blow"])], "Strike", 15)[4])), (1, 0))
check("condition reach", (fired(blow("Mage", [row([dict(verb="skip")], reach="spell")], "Fireball", 15)[4]),
      fired(blow("Warrior", [row([dict(verb="skip")], reach="spell")], "Strike", 15)[4])), (1, 0))
check("condition element", (fired(blow("Mage", [row([dict(verb="skip")], element="fire")], "Fireball", 15)[4]),
      fired(blow("Mage", [row([dict(verb="skip")], element="fire")], "Frost Bolt", 15)[4])), (1, 0))
check("condition target", fired(blow("Warrior", [row([dict(verb="skip")], target="all")], "Strike", 15)[4]), 0)
check("condition tgt_status: burning before this blow's own rider, not burnt by it",
      (fired(blow("Mage", [row([dict(verb="skip")], tgt_status=["burn"])], "Fireball", 15, burning)[4]),
       fired(blow("Mage", [row([dict(verb="skip")], tgt_status=["burn"])], "Fireball", 15)[4])), (1, 0))
check("condition tgt_kind", (fired(blow("Warrior", [row([dict(verb="skip")], tgt_kind="undead")], "Strike", 15, foe="Zombie")[4]),
      fired(blow("Warrior", [row([dict(verb="skip")], tgt_kind="undead")], "Strike", 15)[4])), (1, 0))
check("condition afterglow: a kill row that asks for an Afterglow does not fire on the blow itself",
      fired(blow("Warrior", [row([dict(verb="mana", of="max", x=0.1)], when="kill", afterglow=True)], "Strike", 15,
                 lambda a, t, z, z2: setattr(z, "hp", 1))[4]), 0)
a, t, z, z2, lines = blow("Warrior", [row([dict(verb="skip")], once="fight")], "Strike", 15)
M.attack(a, [z], M.SK["Strike"], M.Rng(seed_for(15)), lines.append, dict(blank(), st=_col.defaultdict(int), deeds=set()))
check("condition once: a fight's row fires once in it", fired(lines), 1)
check("no card held: nothing fires and nothing changes", blow("Warrior", [row([dict(verb="skip")])], "Strike", 15, holder=False)[2].skip, 0)
del M.CARDS["T"]

# ---- the offer: 2,000 offers, no dead card, never one card twice, a knot shown by the third offer it could be
offers = dead = twice = 0
waits = []
for seed in range(40):
    rng = M.Rng(1000 + seed)
    for cls in ("Tank", "Warrior", "Mage", "Healer"):
        for style in (None,) + M.STYLE_OF[cls]:
            D["START"] = {cls: 0 if style is None else 1 + M.STYLE_OF[cls].index(style)}
            state = dict(cards={}, knotwait={}, potions=0)
            for lv in range(2, 16, 2):
                p = M.hero(cls, lv - 1)
                names = M.carried(cls, lv, p.style)
                got = state["cards"].get(0, {})
                could = any(c["cls"] == cls and c["kind"] == "knot" and c["id"] not in got and all(got.get(n, 0) for n in c["needs"])
                            and M.card_fits(p, c, names) for c in M.CARD_DATA["cards"])
                M.offer_cards(p, 0, lv, state, rng)
                ids = state["offers"][-1][3]
                offers += 1
                dead += sum(1 for i in ids if not M.card_fits(p, M.CARDS[i], names))
                twice += len(ids) != len(set(ids))
                if could:
                    waits.append(state["knotwait"].get(0, 0))
D["START"] = {"Tank": 0, "Warrior": 0, "Mage": 0, "Healer": 0}
check("2,000 offers or more, no dead card, never one card twice", (offers >= 2000, dead, twice), (True, 0, 0))
check("... a knot that may be taken is shown by the third offer it could be", (len(waits) > 100, max(waits)), (True, 2))
D["CARDS"] = 0

# ---- elements (Dec 16, E1): every skill's tag, and the seat that laid a status
check("E1: the review's first tags", {n: M.SK[n]["element"] for n in ("Fireball", "Frost Bolt", "Shield Bash", "Slam", "Shatter",
      "Maul", "Earth Armor", "Sunder", "Black Hole", "Gust", "Smite", "Daybreak", "Revival", "Strike")},
      dict(Fireball="fire", **{"Frost Bolt": "ice", "Shield Bash": "earth", "Slam": "earth", "Shatter": "earth", "Maul": "earth",
           "Earth Armor": "earth", "Sunder": "storm", "Black Hole": "storm", "Gust": "storm", "Smite": "light",
           "Daybreak": "light", "Revival": "light", "Strike": None}))
check("... and every tag is one of the six", all(sk["element"] in (None, "fire", "ice", "earth", "storm", "light", "void")
                                                   for sk in M.SK.values()), True)
_m, _t = M.hero("Mage", 9), M.hero("Tank", 9)
_z = M.foe("Trork Chieftain", st1, 4, D["BOSS"])
for _u in (_m, _t, _z):
    _u.reset()
_m.team = _t.team = [_t, _m]
_z.team, _z.opp, _m.opp, _t.opp = [_z], [_t, _m], [_z], [_z]
_t.slot, _m.slot, _z.slot, _m.flips, _m.mana = 0, 1, 2, 0, 60.0
for _sd in range(400):
    M.attack(_m, [_z], M.SK["Frost Bolt"], M.Rng(_sd), None, dict(blank(), st=_col.defaultdict(int), deeds=set()))
    if _z.chill:
        break
check("a status remembers the seat that laid it (the Mage, seat 1)", (_z.chill > 0, _z.chill_by), (True, 1))

# ---- weak and resist (Dec 16, E2), on loaded dice: the Chieftain is weak to ice and resists fire
_res = {}
for _n in M.ENEMIES:
    for _e in M.ENEMIES[_n]["resist"]:
        _res[_e] = _res.get(_e, 0) + 1
check("E2's second picks: ice, fire and earth each resisted by two creatures, storm and light by none",
      (_res, M.ENEMIES["Wolf"]["weak"], M.ENEMIES["Skeleton Archer"]["resist"]), ({"ice": 2, "fire": 2, "earth": 2}, ["fire"], ["fire"]))
plain_fire = dealt(blow("Mage", [], "Fireball", 15, holder=False)[4])
plain_ice = dealt(blow("Mage", [], "Frost Bolt", 15, holder=False)[4])
D["ELEMENTS"] = 1
D["RESIST_RIDER"] = 1
a, t, z, z2, lines = blow("Mage", [], "Fireball", 20, holder=False)
check("E2 resist, the first draft (RESIST_RIDER=1): a fire spell on the Chieftain does half, and its Burn never lands (a crit)",
      (dealt(blow("Mage", [], "Fireball", 15, holder=False)[4]), z.burn_t), (max(1, int(M.damage(M.hero("Mage", 9), z, M.SK["Fireball"]) + 0.5)), 0))
D["RESIST_RIDER"] = 0
a, t, z, z2, lines = blow("Mage", [], "Fireball", 20, holder=False)
check("E2 resist, the second draft: the same crit still does half, and its Burn lands as on any target", z.burn_t > 0, True)
check("... half of what it does without ELEMENTS", abs(dealt(blow("Mage", [], "Fireball", 15, holder=False)[4]) - plain_fire * 0.5) <= 1, True)
check("E2 weak, the second draft: an ice spell on the Chieftain does a quarter more (WEAK_DMG)",
      abs(dealt(blow("Mage", [], "Frost Bolt", 15, holder=False)[4]) - plain_ice * 1.25) <= 1, True)
D["WEAK_DMG"] = 1.0
check("... and with WEAK_DMG 1.0 what it does without ELEMENTS", dealt(blow("Mage", [], "Frost Bolt", 15, holder=False)[4]), plain_ice)
D["WEAK_DMG"] = 1.25
a, t, z, z2, lines = blow("Mage", [], "Frost Bolt", 5, holder=False)
check("E2 weak: an ice spell that only grazes still chills for sure, and gives half its cost back",
      ("graze" in lines[0], z.chill > 0, a.mana), (True, True, 30.0 + 0.5 * M.SK["Frost Bolt"]["cost"]))
mg = M.hero("Mage", 9)
mg.team, mg.opp = [M.hero("Tank", 9), mg], [z]
check("... the simulated player sees both: a resisted Fireball is worth less than an unresisted one",
      M.attack_value(mg, z, M.SK["Fireball"]) < M.attack_value(mg, M.foe("Zombie", st1, 4), M.SK["Fireball"]) * 10, True)
v_on = M.attack_value(mg, z, M.SK["Fireball"])
D["ELEMENTS"] = 0
check("... and with ELEMENTS off, the same spell is worth more on it", M.attack_value(mg, z, M.SK["Fireball"]) > v_on, True)
a, t, z, z2, lines = blow("Mage", [], "Frost Bolt", 5, holder=False)
check("... and off, a graze lays no Chill and gives no mana", (z.chill, a.mana), (0, 30.0))
M.CARDS.pop("T", None)

# ---- reactions (Dec 16, E3), on loaded dice: a primer laid by seat 0 (the Tank), struck by seat 1
D["REACT"] = 1


def primed(st, by=0, n=2):
    def prep(a, t, z, z2):
        if st == "chill":
            z.chill, z.chill_by = n, by
        elif st == "burn":
            z.burn_t, z.burn_d, z.burn_by = n, 10.0, by
        elif st == "stagger":
            z.stag, z.stag_by = True, by
    return prep


a, t, z, z2, lines = blow("Tank", [], "Shield Bash", 15, primed("chill"), holder=False)
check("Icebreak: an earth hit on another seat's Chill is a crit, and the Chill is spent",
      ("    Icebreak: Tank then Tank" in lines, z.chill, dealt(lines)),
      (True, 0, max(1, int(M.damage(a, z, M.SK["Shield Bash"]) * M.crit_mult(a, 15) + 0.5))))
a, t, z, z2, lines = blow("Tank", [], "Shield Bash", 15, primed("chill", by=1), holder=False)
check("... never by the seat that laid the primer", (any("Icebreak" in l for l in lines), z.chill), (False, 2))
a, t, z, z2, lines = blow("Tank", [], "Shield Bash", 7, primed("chill"), holder=False)
check("... and never on a graze", ("graze" in lines[0], any("Icebreak" in l for l in lines), z.chill), (True, False, 2))
a, t, z, z2, lines = blow("Healer", [], "Smite", 15, primed("burn"), holder=False)
check("Sunburst: a light hit on another seat's Burn lands all of it now, and the Burn is spent",
      (any("Sunburst" in l for l in lines), z.burn_t, z.max_hp - z.hp), (True, 0, dealt(lines) + 2 * 10))
a, t, z, z2, lines = blow("Warrior", [], "Sunder", 16, primed("stagger"), holder=False)
check("Topple: a storm hit on another seat's Stagger whose die meets the Ward: a boss does TOPPLE_BOSS of its next move",
      (any("Topple" in l for l in lines), z.stag, z.topcut), (True, False, D["TOPPLE_BOSS"]))
a, t, z, z2, lines = blow("Warrior", [], "Sunder", 16, primed("stagger"), holder=False, foe="Zombie")
check("... any other loses its next action", (z.stag, z.skip), (False, 1))
a, t, z, z2, lines = blow("Warrior", [], "Sunder", 8, primed("stagger"), holder=False, foe="Zombie")
check("... a die under the Ward topples nothing, and the Stagger stays", (any("Topple" in l for l in lines), z.stag), (False, True))
a, t, z, z2, lines = blow("Mage", [], "Black Hole", 15, primed("burn"), holder=False)
check("Wildfire: a storm hit on another seat's Burn gives it to every other enemy in the rank; the Burn stays",
      (any("Wildfire" in l for l in lines), z2.burn_t, z.burn_t > 0, z2.burn_by), (True, 2, True, 0))
draws = []
for on in (0, 1):
    D["REACT"] = on
    tcard([], "Tank")
    tt, aa = M.hero("Tank", 9), M.hero("Tank", 9)
    zz_ = M.foe("Trork Chieftain", st1, 4, D["BOSS"])
    for u in (tt, aa, zz_):
        u.reset()
    tt.team = aa.team = [tt, aa]
    zz_.team, zz_.opp, aa.opp, tt.opp = [zz_], [tt, aa], [zz_], [zz_]
    tt.slot, aa.slot, zz_.slot, aa.flips = 0, 1, 2, 0
    zz_.chill, zz_.chill_by = 2, 0
    r = M.Rng(seed_for(15))
    M.attack(aa, [zz_], M.SK["Shield Bash"], r, None, dict(blank(), st=_col.defaultdict(int), deeds=set()))
    draws.append(r.unit())
check("a reaction draws no die: the stream is where it is without it", draws[0], draws[1])
D["REACT"] = 1
solo = M.make_party("solo", 9)
mage_, bear, wolf, owl = solo
foe_ = M.foe("Trork Warrior", st1, 1)
for i, u in enumerate(solo + [foe_]):
    u.reset()
    u.slot = i
    u.team, u.opp = (solo, [foe_]) if u.side == 0 else ([foe_], solo)
foe_.wild, foe_.chill, foe_.chill_by = False, 2, 0
D["ALLY_ANSWER"] = 1
pick = M.choose_action(bear, solo, [foe_], {"potions": 0})
D["ALLY_ANSWER"] = 0
check("ALLY_ANSWER=1: the Bear answers the Mage's Chill with his earth Maul", (pick[3]["name"], pick[4] is foe_), ("Maul", True))
D["ELEMENTS"] = 1
a, t, z, z2, lines = blow("Healer", [], "Strike", 16, primed("burn"), holder=False)
check("REACT_STRIKE=0: the Healer's light Strike on another seat's Burn makes no Sunburst, and still dazzles",
      (any("Sunburst" in l for l in lines), z.burn_t, z.dazzle), (False, 2, 2))
D["REACT_STRIKE"] = 1
check("... REACT_STRIKE=1: it does", any("Sunburst" in l for l in blow("Healer", [], "Strike", 16, primed("burn"), holder=False)[4]), True)
D["REACT_STRIKE"], D["ELEMENTS"] = 0, 0
D["REACT"] = 0
M.CARDS.pop("T", None)

# ---- Dazzle (Dec 16, E4): the Healer's Strike is light and its rider dazzles
D["ELEMENTS"] = 1
a, t, z, z2, lines = blow("Healer", [], "Strike", 16, holder=False)
check("E4: the Healer's Strike whose die meets the Ward dazzles for DAZZLE_TURNS", (M.elem(a, M.SK["Strike"]), z.dazzle), ("light", 2))
check("... a hit under the Ward does not", blow("Healer", [], "Strike", 12, holder=False)[2].dazzle, 0)
check("... nor another's Strike", blow("Warrior", [], "Strike", 16, holder=False)[2].dazzle, 0)
own = M.crit_from(a)
check("... blows on a dazzled target crit a face lower, never below 16", (M.crit_from(a, z), M.crit_from(a, z2)), (max(16, own - 1), own))
zb = M.foe("Zombie", st1, 4)
check("... a dazzled Zombie cannot stand", (M.stays_down(zb, M.SK["Strike"], HIT, 3), (setattr(zb, "dazzle", 1), M.stays_down(zb, M.SK["Strike"], HIT, 3))[1]),
      (False, True))
D["ELEMENTS"] = 0
check("... and with ELEMENTS off, no Dazzle and no light Strike", (blow("Healer", [], "Strike", 16, holder=False)[2].dazzle,
      M.elem(a, M.SK["Strike"])), (0, None))
M.CARDS.pop("T", None)

# ---- the balance keys (Dec 16, the second section), each neutral by default
st3 = dict(stage=9, act=1, level=5)
check("SEATS=0: the enemies grow by the heroes, as today", [M.party_scale(k) for k in ("coop", "solo")], [4, 1])
base_boss = M.foe("Trork Chieftain", st3, 1, D["BOSS"]).power
D["SEATS"] = 1
check("SEATS=1: by the seats' weights (coop 0.7 + 1.0 + 1.3 + 1.0, solo 1.3 + three allies at 0.5)",
      [round(M.party_scale(k), 9) for k in ("coop", "solo")], [4.0, 2.8])
check("... the solo party's enemies hit 1 + SEAT_STEP x 1.8 times as hard",
      round(M.foe("Trork Chieftain", st3, M.party_scale("solo"), D["BOSS"]).power / base_boss, 6), round(1 + 0.223 * 1.8, 6), 1e-3)
D["SEAT_W"]["Wolf"] = 0.9
check("... an ally of a kind SEAT_W names weighs that (solo 1.3 + Bear 0.5 + Wolf 0.9 + Owl 0.5)", round(M.party_scale("solo"), 9), 3.2)
del D["SEAT_W"]["Wolf"]
D["SEAT_LONE"]["Mage/Bear+Owl+Wolf"] = 1.08
check("... and a hero alone with a company SEAT_LONE names takes that number (the allies in the alphabet's order); coop is untouched",
      [round(M.party_scale(k), 9) for k in ("coop", "solo", "solo-nh")], [4.0, 1.08, 1.0])
check("... a company the table does not name weighs a plain 1 while the table is in use (solo-nh above), and the weights' sum when it is empty",
      (D["SEAT_LONE"].pop("Mage/Bear+Owl+Wolf"), round(M.party_scale("solo-nh"), 9), D["SEAT_LONE"].update({"Mage/Bear+Owl+Wolf": 1.08}))[1], 2.8)
del D["SEAT_LONE"]["Mage/Bear+Owl+Wolf"]
_h1 = M.foe("Trork Chieftain", st3, 1, D["BOSS"]).max_hp
D["SEAT_HP_LOW"] = 0.5
check("SEAT_HP_LOW: under a weight of 1 the enemies lose health by it (0.4: 1 - 0.5 x 0.6 = 0.7 of it)",
      M.foe("Trork Chieftain", st3, 0.4, D["BOSS"]).max_hp / float(_h1), 0.7, 0.011)
check("... at a weight of 1 nothing changes", M.foe("Trork Chieftain", st3, 1, D["BOSS"]).max_hp, _h1)
check("... and above it the health grows by COOP_HP as before", M.foe("Trork Chieftain", st3, 4, D["BOSS"]).max_hp / float(_h1),
      1 + 3 * D["COOP_HP"], 0.011)
D["SEAT_HP_LOW"] = 0.06
D["SEATS"] = 0
D["BOSS1"] = 0.88
check("BOSS1: the first act's boss hits 0.88 as hard", round(M.foe("Trork Chieftain", st3, 1, D["BOSS"]).power / base_boss, 3), 0.88, 2e-3)
check("... and the second act's is untouched", M.foe("Trork Chieftain", dict(stage=18, act=2, level=10), 1, D["BOSS"]).power,
      (D.__setitem__("BOSS1", 1.0), M.foe("Trork Chieftain", dict(stage=18, act=2, level=10), 1, D["BOSS"]).power)[1])
M.PARTIES["backs"], M.HEROES_IN["backs"] = (("Mage", "Healer"), ()), 2
check("FRONT_STAND=0: a party with no front rank keeps it", [p.rank for p in M.make_party("backs", 5)], ["back", "back"])
D["FRONT_STAND"] = 1
bk = M.make_party("backs", 5)
sturdy = max(range(2), key=lambda i: (bk[i].max_hp, -i))
check("FRONT_STAND=1: the sturdiest stands in front with FRONT_ARMOUR more", (bk[sturdy].rank, bk[sturdy].armour),
      ("front", M.NUM[bk[sturdy].name][0] + 2))
D["FRONT_STAND"] = 0
del M.PARTIES["backs"], M.HEROES_IN["backs"]
w9, zt = M.hero("Warrior", 9), M.foe("Trork Chieftain", st1, 4, D["BOSS"])
for u in (w9, zt):
    u.reset()
w9.team, zt.team, w9.opp, zt.opp, w9.sides, w9.guard = [w9], [zt], [zt], [w9], 0, True
heavy = next(sd for sd in range(3000) if M.d20(M.Rng(sd)) == 20)
D["GUARD_SIDE"] = 1
lines = []
M.attack(zt, [w9], M.SK["Crush"], M.Rng(heavy), lines.append, dict(blank(), st=_col.defaultdict(int), deeds=set()))
check("GUARD_SIDE: a guarding member's heavy blow grazes, at no sidestep", ("guarded: a graze" in lines[0], w9.guard_sided, w9.sides),
      (True, True, 0))
D["GUARD_SIDE"] = 0
def struck_mana(by):
    """The Warrior's mana after one Strike played through act(), from none."""
    D["STRIKE_FLOW_BY"]["Warrior"] = by
    hl, zt2 = M.hero("Warrior", 9), M.foe("Trork Chieftain", st1, 4, D["BOSS"])
    for u in (hl, zt2):
        u.reset()
    hl.team, zt2.team, hl.opp, zt2.opp, hl.mana, hl.flips = [hl], [zt2], [zt2], [hl], 0.0, 0
    real = M.choose_action
    M.choose_action = lambda u, party, foes, state: (1.0, 0, "skill", M.SK["Strike"], zt2)
    M.act(hl, [hl], [zt2], M.Rng(4), {"potions": 0}, None, dict(blank(), st=_col.defaultdict(int), deeds=set(),
          power={"Grit": 0, "Onrush": 0, "Draw Deep": 0, "Daybreak": 0}))
    M.choose_action = real
    D["STRIKE_FLOW_BY"]["Warrior"] = 1.0
    return hl.mana, hl.flow


m1, fl = struck_mana(1.0)
m15, fl = struck_mana(1.5)
check("STRIKE_FLOW_BY: the Warrior's Strike brings half again with 1.5 (1.0 is today's)",
      (m1, round(m15, 9)), (min(M.hero("Warrior", 9).max_mana, M.K["STRIKE_FLOW"] * fl), round(min(M.hero("Warrior", 9).max_mana, M.K["STRIKE_FLOW"] * fl * 1.5), 9)))

# ---- a generic deed: "kills:<skill>", per hero per run (Dec 16)
D["CARDS"] = 1
_mg, _tk = M.hero("Mage", 9), M.hero("Tank", 9)
_zb = M.foe("Zombie", st1, 4)
for _u in (_mg, _tk, _zb):
    _u.reset()
_mg.team = _tk.team = [_tk, _mg]
_zb.team, _zb.opp, _mg.opp, _tk.opp = [_zb], [_tk, _mg], [_zb], [_zb]
_tk.slot, _mg.slot, _zb.slot, _mg.flips, _zb.hp = 0, 1, 2, 0, 1
_res = dict(blank(), st=_col.defaultdict(int), deeds=set())
M.attack(_mg, [_zb], M.SK["Frost Bolt"], M.Rng(seed_for(15)), None, _res)
check("kills:Frost Bolt counts the enemy that skill killed, for its hero's seat", (_zb.hp, _res["cdeeds"][1].get("kills:Frost Bolt")), (0, 1))
D["CARDS"] = 0

# ---- C3 (Dec 16): every new verb, condition, switch and field, on loaded dice
D["CARDS"] = 1
st_ = _col.defaultdict(int)


def tally():
    return dict(blank(), st=_col.defaultdict(int), deeds=set(), power={"Grit": 0, "Onrush": 0, "Draw Deep": 0, "Daybreak": 0})


def side(cls_list, foes_list):
    """A party (seats in order) and enemies, reset and wired, slots set."""
    for i, u in enumerate(cls_list + foes_list):
        u.reset()
        u.slot = i
    for u in cls_list:
        u.team, u.opp, u.sides, u.flips = cls_list, foes_list, 0, 0
    for f in foes_list:
        f.team, f.opp, f.wild = foes_list, cls_list, False
    return cls_list, foes_list


# step_count (Watchman's mod) and STEP_SHIELD (Shield Wall)
(tk, wr), (zt,) = side([M.hero("Tank", 9), M.hero("Warrior", 9)], [M.foe("Trork Warrior", st1, 4)])
tk.steppers = wr.steppers = [tk]
tk.mods = [{"key": "step_count", "add": 1}, {"key": "STEP_SHIELD", "set": 0.1}]
cov = [M.steps_in(zt, wr) is tk]
M.attack(zt, [wr], M.SK["Bite"], M.Rng(1), None, tally())
cov.append(M.steps_in(zt, wr) is tk)
M.attack(zt, [wr], M.SK["Bite"], M.Rng(2), None, tally())
cov.append(M.steps_in(zt, wr))
check("step_count: Step In covers the round's first two attacks, then none", cov, [True, True, None])
(tk, wr), (zt,) = side([M.hero("Tank", 9), M.hero("Warrior", 9)], [M.foe("Trork Warrior", st1, 4)])
tk.steppers = wr.steppers = [tk]
tk.mods = [{"key": "STEP_SHIELD", "set": 0.1}]
lines = []
wr.hp = wr.max_hp
M.attack(zt, [wr], M.SK["Bite"], M.Rng(seed_for(2)), lines.append, tally())
check("STEP_SHIELD: the ally his Step In first covers gets a shield of a tenth of his health",
      ("    Tank's Shield Wall: Warrior is shielded" in lines, wr.shield, wr.shield_t), (True, 0.1 * tk.max_hp, 1))
# covered + turn_on_holder (Watchman III)
tcard([row([dict(verb="turn_on_holder")], faces=(1, 10), when="any", on="foe_any", covered=True)], "Tank")
(tk, wr), (zt,) = side([M.hero("Tank", 9), M.hero("Warrior", 9)], [M.foe("Trork Warrior", st1, 4)])
tk.steppers = wr.steppers = [tk]
tk.cards = {"T": 1}
lines = []
M.attack(zt, [wr], M.SK["Bite"], M.Rng(seed_for(5)), lines.append, tally())     # covered: the lower of two, 5 or less
check("covered, turn_on_holder: a covered attack that shows 10 or less is read against the holder",
      (any("attack turns on Tank" in l for l in lines), any(l.startswith("  Trork Warrior Bite Tank") for l in lines)), (True, True))
tk.steppers = wr.steppers = []
for u in (tk, wr, zt):
    u.reset()
lines = []
M.attack(zt, [wr], M.SK["Bite"], M.Rng(seed_for(3)), lines.append, tally())
check("... an attack his Step In does not cover is not turned", any("turns on" in l for l in lines), False)
# ANCHOR
(tk, wr, mg_), (zt,) = side([M.hero("Tank", 9), M.hero("Warrior", 9), M.hero("Mage", 9)], [M.foe("Trork Warrior", st1, 4)])
plain_hit = M.damage(zt, wr, M.SK["Bite"])
tk.mods, tk.guard, wr.hp = [{"key": "ANCHOR", "add": 0.2}], True, wr.max_hp // 2
check("ANCHOR: while he guards, his weakest neighbour takes 20% less; not when he stops",
      (round(M.damage(zt, wr, M.SK["Bite"]) / plain_hit, 9), M.beside(tk) is wr,
       (setattr(tk, "guard", False), round(M.damage(zt, wr, M.SK["Bite"]) / plain_hit, 9))[1]), (0.8, True, 1.0))
# ONRUSH_SIDE (Unbroken): a sidestep back as Onrush is declared
party = M.make_party("coop", 9)
foes_ = M.encounter(M.plan()[8], M.Rng(4), 4)
wr = party[1]
wr.mods, wr.sides = [{"key": "ONRUSH_SIDE", "set": 1}], 0
seen_sides = []
M.fight(party, foes_, M.Rng(4), {"potions": 1}, log=lambda l: seen_sides.append(wr.sides) if l == "  Warrior: Onrush" else None)
check("ONRUSH_SIDE: declaring Onrush gives a sidestep back", (len(seen_sides) > 0, seen_sides[:1]), (True, [1]))
# ALLY_FLIPS and ALLY_FLIP_D4 (Second Sight)
found = None
for sd in range(3000):
    (hl, br), (zb,) = side([M.hero("Healer", 9), M.ally("Bear", 9)], [M.foe("Trork Warrior", st1, 4)])
    hl.flips, zb.hp = 2, 1
    hl.mods = [{"key": "ALLY_FLIPS", "add": 1}, {"key": "ALLY_FLIP_D4", "add": 1}]
    lines = []
    M.attack(br, [zb], M.SK["Strike"], M.Rng(sd), lines.append, tally())
    if any("Second Sight" in l for l in lines):
        found = (hl.flips, hl.allyflips_used, br.d4_owed, zb.hp, [l for l in lines if "Second Sight" in l][0])
        break
check("ALLY_FLIPS: her flip turns an ally's miss into a kill, a use and a flip spent; ALLY_FLIP_D4 gives it a d4",
      (found is not None, found and found[:4]), (True, (1, 1, True, 0)))
check("... in the spec's words", bool(found) and found[4].startswith("    Healer's Second Sight: Bear's "), True)
(hl, br), (zb,) = side([M.hero("Healer", 9), M.ally("Bear", 9)], [M.foe("Trork Warrior", st1, 4)])
hl.flips, zb.hp = 2, 1
lines = []
M.attack(br, [zb], M.SK["Strike"], M.Rng(sd), lines.append, tally())
check("... a Healer without the card turns nothing", (any("Second Sight" in l for l in lines), hl.flips), (False, 2))
# FOE_FLIP (Thread Turner)
found = None
for sd in range(3000):
    (hl, wr), (zt,) = side([M.hero("Healer", 9), M.hero("Warrior", 9)], [M.foe("Trork Chieftain", st1, 4, D["BOSS"])])
    hl.flips, hl.mods, wr.hp = 1, [{"key": "FOE_FLIP", "set": 1}], 30
    lines = []
    M.attack(zt, [wr], M.SK["Crush"], M.Rng(sd), lines.append, tally())
    if any("Thread Turner" in l for l in lines):
        found = (hl.flips, wr.hp, [l for l in lines if "Thread Turner" in l][0], [l for l in lines if "Crush Warrior" in l][0])
        break
check("FOE_FLIP: her flip turns an enemy's heavy hit on an ally into a miss", (found is not None, found and found[:2]), (True, (0, 30)))
check("... in the spec's words, and the roll then misses", bool(found) and found[2].startswith("    Healer's Thread Turner: Trork Chieftain's ")
      and found[3].endswith("a miss"), True)
# the verb afterglow (Spark Tap III)
a, t, z, z2, lines = blow("Mage", [row([dict(verb="afterglow")], faces=(15, 20), skill=["Strike"])], "Strike", 15)
check("verb afterglow: a Strike on 15 or more fires an Afterglow at her share", any("Afterglow," in l and "more on" in l for l in lines), True)
a, t, z, z2, lines = blow("Mage", [row([dict(verb="afterglow")], faces=(15, 20), skill=["Strike"])], "Strike", 14)
check("... and not below its faces", any("Afterglow" in l for l in lines), False)
# the verb spread and the condition afterglow on an Afterglow's own rows (Cinder Trail)
a, t, z, z2, lines = blow("Mage", [row([dict(verb="afterglow")], skill=["Strike"]),
                                   row([dict(verb="spread", s=["burn"])], afterglow=True, tgt_status=["burn"])], "Strike", 15, burning)
check("verb spread on an Afterglow: a burning target passes its Burn to one more enemy", (z2.burn_t, z2.burn_d, z.burn_t), (2, 10.0, 2))
a, t, z, z2, lines = blow("Mage", [row([dict(verb="spread", s=["burn"])], afterglow=True, tgt_status=["burn"])], "Strike", 15, burning)
check("... and not on a blow that is no Afterglow", z2.burn_t, 0)
# mark, at self (foe_any, when hit), tgt_marked, unmark (Grudge)
tcard([row([dict(verb="mark")], faces=(15, 20), when="hit", on="foe_any", at="self"),
       row([dict(verb="more", x=0.3), dict(verb="unmark")], tgt_marked=True)], "Warrior")
(wr,), (zt,) = side([M.hero("Warrior", 9)], [M.foe("Trork Warrior", st1, 4)])
wr.cards = {"T": 1}
M.attack(zt, [wr], M.SK["Bite"], M.Rng(seed_for(16)), None, tally())
marked = 0 in zt.marks
lines = []
M.attack(wr, [zt], M.SK["Strike"], M.Rng(seed_for(15)), lines.append, tally())
wr2, zt2_ = M.hero("Warrior", 9), M.foe("Trork Warrior", st1, 4)
side([wr2], [zt2_])
lines2 = []
M.attack(wr2, [zt2_], M.SK["Strike"], M.Rng(seed_for(15)), lines2.append, tally())
check("mark, at self: an enemy that hits the holder on 15+ is marked; tgt_marked, unmark: his next hit does 30% more and spends it",
      (marked, dealt(lines), 0 in zt.marks), (True, max(1, int(dealt(lines2) * 1.3 + 0.5)), False))
(wr,), (zt,) = side([M.hero("Warrior", 9)], [M.foe("Trork Warrior", st1, 4)])
wr.cards = {"T": 1}
M.attack(zt, [wr], M.SK["Bite"], M.Rng(seed_for(14)), None, tally())
check("... a hit on 14 marks nothing", 0 in zt.marks, False)
M.CARDS.pop("T", None)
# rest_best_side (Whirling Edge)
(wr,), (za, zb) = side([M.hero("Warrior", 9)], [M.foe("Zombie", st1, 4), M.foe("Zombie", st1, 4)])
cleave = dict(M.SK["Cleave"], rest_best_side=1)
o = M.outcome(wr, [za, zb], cleave, [3], 0, 0, [0, 0])
check("rest_best_side: the first target reads the die, every other its better side", (o[0][6], o[1][6]), (3, 18))
lines = []
M.attack(wr, [za, zb], cleave, M.Rng(seed_for(3)), lines.append, tally())
check("... and the roll's line marks the turned die", any("reads a 18" in l for l in lines), True)
# cleanse and overheal (Green Mend), share_shield (Keepwall)
(hl, wr), _f = side([M.hero("Healer", 9), M.hero("Warrior", 9)], [M.foe("Zombie", st1, 4)])
wr.hp, wr.burn_t, wr.chill = wr.max_hp - 1, 2, 2
green = dict(M.SK["Mend"], cleanse=["burn", "chill"], overheal=0.1)
real = M.choose_action
M.choose_action = lambda u, party, foes, state: (1.0, 0, "skill", green, wr)
M.act(hl, [hl, wr], _f, M.Rng(1), {"potions": 0}, None, tally())
M.choose_action = real
check("cleanse, overheal: Green Mend ends Burn and Chill, and what heals past full is a shield up to a tenth",
      (wr.burn_t, wr.chill, wr.hp == wr.max_hp, round(wr.shield, 6)), (0, 0, True, round(0.1 * wr.max_hp, 6)))
(tk, wr, mg_), _f = side([M.hero("Tank", 9), M.hero("Warrior", 9), M.hero("Mage", 9)], [M.foe("Zombie", st1, 4)])
wr.hp = wr.max_hp // 2
keep = dict(M.SK["Bulwark"], share_shield=0.5)
M.choose_action = lambda u, party, foes, state: (1.0, 0, "skill", keep, None)
M.act(tk, [tk, wr, mg_], _f, M.Rng(1), {"potions": 0}, None, tally())
M.choose_action = real
check("share_shield: Keepwall's shield also covers the weakest neighbour, at half", round(wr.shield, 6), round(tk.shield * 0.5, 6))
D["CARDS"] = 0

# ---- Thread Turner on a covered attack (Dec 17): the turned roll is read with the terms it was made with
D["CARDS"] = 1


def turned(covered, dice_want):
    """The Chieftain's Crush on the Warrior, loaded to dice_want, with the Healer's Thread Turner (and the Tank's cover)."""
    sd = next(sd for sd in range(200000) if (lambda r: [M.d20(r) for _ in dice_want])(M.Rng(sd)) == dice_want)
    (tk, wr, hl), (zt,) = side([M.hero("Tank", 9), M.hero("Warrior", 9), M.hero("Healer", 9)],
                               [M.foe("Trork Chieftain", st1, 4, D["BOSS"])])
    tk.steppers = wr.steppers = hl.steppers = [tk] if covered else []
    hl.flips, hl.mods, wr.hp = 1, [{"key": "FOE_FLIP", "set": 1}], 10
    lines = []
    M.attack(zt, [wr], M.SK["Crush"], M.Rng(sd), lines.append, tally())
    return [l for l in lines if "Thread Turner" in l], [l for l in lines if "Crush Warrior" in l]


tt, crush = turned(True, [20, 17])
check("Thread Turner on a covered 20/17: the kept 17 turns to 4, and the roll still reads the lower die: a miss",
      (tt, crush[0].split(": rolls ")[1].split(",")[0], crush[0].endswith("a miss")),
      (["    Healer's Thread Turner: Trork Chieftain's 17 becomes a 4"], "20/4", True))
tt, crush = turned(False, [17])
check("... and an uncovered 17 turned reads 4: a miss", (tt, crush[0].split(": rolls ")[1].split(",")[0], crush[0].endswith("a miss")),
      (["    Healer's Thread Turner: Trork Chieftain's 17 becomes a 4"], "4", True))
D["CARDS"] = 0

# ---- the Ranger (RANGER=1, Dec 17), on loaded dice
try:
    M.hero("Ranger", 5)
    refused = False
except ValueError:
    refused = True
check("RANGER=0: there is no Ranger", refused, True)
D["RANGER"] = 1
st9 = dict(stage=9, act=1, level=5)


def ranger_side(foe_names, front=None):
    party = [M.hero(front, 9)] if front else []
    rg = M.hero("Ranger", 9)
    foes_ = [M.foe(n, st9, 2) for n in foe_names]
    side(party + [rg], foes_)
    rg.flips, rg.mana = 0, 40.0
    return rg, party, foes_


rg, pt, (zf, zb) = ranger_side(["Zombie", "Skeleton Archer"], front="Tank")
check("her Strike is an arrow, and reaches the back rank", (M.reach(rg, M.SK["Strike"]), zb in M.cands(rg, M.SK["Strike"], [zf, zb])),
      ("arrow", True))
need_rg = M.rolled(rg, zb, M.SK["Aimed Shot"])[1]
check("her arrows ignore COVER: the archer behind its front is read against its Armour alone", need_rg, zb.armour - D["BONUS"])
check("... and an enemy's arrow at our back rank still meets it", M.rolled(zb, rg, M.SK["Shot"])[1], rg.armour + D["COVER"] - D["BONUS"])
# Kill Draw: the refund, and the higher of two on her next shot
rg, pt, (z1, z2) = ranger_side(["Zombie", "Zombie"], front="Tank")
z1.hp, rg.mana = 1, 20.0
lines = []
M.attack(rg, [z1], M.SK["Aimed Shot"], M.Rng(seed_for(18)), lines.append, tally())
check("Kill Draw: a shot that kills gives its cost back, and her next shot keeps the higher of two",
      (z1.hp, rg.mana, rg.killdraw, M.rolled(rg, z2, M.SK["Aimed Shot"])[3]), (0, 20.0 + 6, True, 1))
lines = []
M.attack(rg, [z2], M.SK["Strike"], M.Rng(seed_for(3)), lines.append, tally())
check("... spent by that shot, which drew two dice", (rg.killdraw, "/" in lines[0].split("rolls ")[1].split(",")[0]), (False, True))
rg.killdraw = True
rg.rank = "front"
check("... and cancelled by one reason for the lower: shooting from the front rank reads one die",
      M.rolled(rg, z2, M.SK["Aimed Shot"])[3], 0)
rg.rank, rg.killdraw = "back", False
# Steady
rg, pt, (zc,) = ranger_side(["Trork Chieftain"], front="Tank")
check("Steady: the simulated player takes it on a paid shot where it changes the roll, not on a plain Strike",
      (M.steady_pays(rg, M.SK["Aimed Shot"], zc), M.steady_pays(rg, M.SK["Strike"], zc)), (True, False))
rg.steadied = True
check("... and this turn's shot keeps the higher of two", M.rolled(rg, zc, M.SK["Aimed Shot"])[3], 1)
rg.killdraw = True
check("... which does not stack with Kill Draw's", M.rolled(rg, zc, M.SK["Aimed Shot"])[3], 1)
rg.steadied = rg.killdraw = False
# Follow Shot
rg, (tk,), (z1, z2) = ranger_side(["Trork Warrior", "Trork Warrior"], front="Tank")
z1.hp = int(z1.max_hp * 0.25)
lines = []
M.attack(tk, [z1], M.SK["Strike"], M.Rng(seed_for(15)), lines.append, tally())
fired_ = [l for l in lines if l == "  Ranger: Follow Shot"]
check("Follow Shot: a blow that leaves a foe under a fifth of its health is answered with her Strike at it",
      (z1.hp < 0.2 * z1.max_hp or z1.hp == 0, len(fired_), any(l.startswith("  Ranger Strike Trork Warrior") for l in lines), rg.followed),
      (True, 1, True, True))
z2.hp = int(z2.max_hp * 0.25)
lines = []
M.attack(tk, [z2], M.SK["Strike"], M.Rng(seed_for(15)), lines.append, tally())
check("... once a round", any("Follow Shot" in l for l in lines), False)
# Quarry
rg, pt, (zc,) = ranger_side(["Trork Chieftain"], front="Tank")
own_face = M.crit_from(rg, zc)
zc.quarry = 3
check("Quarry: the party's crit face is two lower against it, never below 16", M.crit_from(rg, zc), max(16, own_face - 2))
# the line
rg, pt, (zf, zb, zf2) = ranger_side(["Zombie", "Skeleton Archer", "Ghoul"], front="Tank")
check("area line: a front-rank target and the first living one behind it; nothing behind a back-rank target",
      (M.behind(zf), M.behind(zb)), ([zb], []))
# Skyfall: one roll, read by each foe
rg, pt, foes3 = ranger_side(["Zombie", "Ghoul", "Skeleton Archer"], front="Tank")
lines = []
M.attack(rg, foes3, M.SK["Skyfall"], M.Rng(seed_for(12)), lines.append, tally())
rolls_ = [l.split("rolls ")[1].split(",")[0] for l in lines if l.startswith("  Ranger Skyfall ")]
check("Skyfall: one roll, read by each foe", (len(rolls_), len(set(rolls_))), (3, 1))
# ---- the Ranger's pool (C5, Dec 17): each card and each new piece on loaded dice, with RANGER=1 and CARDS=1
D["CARDS"] = 1


def rcards(rg, cards):
    rg.cards = dict(cards)
    rg.mods = M.card_mods(rg)
    M.restat(rg)


rg, (tk,), (zc,) = ranger_side(["Trork Chieftain"], front="Tank")
cf_rg = M.crit_from(rg, zc)
check("(her own crit face is 18 or more at level 9, so a 16 or a 17 is a hit, not a crit, in what follows)", cf_rg >= 18, True)
# Warning Shot: the condition tgt_aims back, the verb status stagger
zc.intents = [[M.SK["Bite"], rg]]
check("tgt_aims back: a one-target move shown at a back-rank member matches, one at the front does not",
      (M.aims_back(zc), (zc.intents.__setitem__(0, [M.SK["Bite"], tk]), M.aims_back(zc))[1]), (True, False))
zc.intents = [[M.SK["Bite"], rg]]
zc.cower = 1
check("... a creature that cowers shows nothing", M.aims_back(zc), False)
zc.cower = 0


def ws(rank, face, aim_back=True, holder=True):
    rg, (tk,), (zc,) = ranger_side(["Trork Chieftain"], front="Tank")
    zc.intents = [[M.SK["Bite"], rg if aim_back else tk]]
    rcards(rg, {"Warning Shot": rank} if holder else {})
    lines = []
    M.attack(rg, [zc], M.SK["Aimed Shot"], M.Rng(seed_for(face)), lines.append, tally())
    return zc.stag, lines


check("Warning Shot I: a 16 that hits an enemy aiming at the back rank Staggers it; a 15 does not",
      (ws(1, 16)[0], "    Ranger's Warning Shot: Trork Chieftain: stagger" in ws(1, 16)[1], ws(1, 15)[0]), (True, True, False))
check("... at II a 15 does, at III a 14 does; at the front rank's member, or without the card, nothing",
      (ws(2, 15)[0], ws(3, 14)[0], ws(3, 16, aim_back=False)[0], ws(1, 16, holder=False)[0]), (True, True, False, False))
# the simulated player reads Warning Shot's Stagger
rg, (tk,), (zc,) = ranger_side(["Trork Chieftain"], front="Tank")
zc.intents = [[M.SK["Bite"], rg]]
plain_v = M.attack_value(rg, zc, M.SK["Aimed Shot"])
rcards(rg, {"Warning Shot": 1})
ws_p = M.warning_stagger(rg, zc, M.SK["Aimed Shot"])
check("the simulated player counts Warning Shot's Stagger: the chance of a hit on 16 to 20 (one die, 5 faces) ...",
      round(ws_p, 6), round(sum(1 for k in range(16, 21) if M.degree(k, k, M.rolled(rg, zc, M.SK["Aimed Shot"])[1], False,
                                                                       M.crit_from(rg, zc)) >= HIT) / 20.0, 6))
check("... and the shot at an enemy aiming at the back rank is worth more for it",
      M.attack_value(rg, zc, M.SK["Aimed Shot"]) > plain_v, True)
zc.intents = [[M.SK["Bite"], tk]]
check("... nothing when the enemy aims at the front", M.warning_stagger(rg, zc, M.SK["Aimed Shot"]), 0.0)


# Second Shaft: the verb edge, and at II half the shot's cost back, once a turn
def shaft(rank, face, skl="Aimed Shot", n=1):
    rg, (tk,), foes_ = ranger_side(["Trork Chieftain"] * n, front="Tank")
    for f in foes_:                     # too much health to die of it (a kill would be Kill Draw's)
        f.hp = f.max_hp = 10000
    rcards(rg, {"Second Shaft": rank})
    rg.mana = 20.0
    lines = []
    M.attack(rg, foes_, M.SK[skl], M.Rng(seed_for(face)), lines.append, tally())
    return rg, lines


rg, lines = shaft(1, 20)
check("verb edge (Second Shaft I): a crit of her shot gives her next shot the higher of two, Kill Draw's own state",
      (rg.killdraw, rg.killfree, "    Ranger's Second Shaft: the next shot keeps the higher of two" in lines, rg.mana),
      (True, False, True, 20.0))
check("... the next shot reads two dice, and spends it", (M.rolled(rg, zc, M.SK["Aimed Shot"])[3],
      (M.attack(rg, [zc], M.SK["Strike"], M.Rng(seed_for(3)), None, tally()), rg.killdraw)[1]), (1, False))
check("... a hit that is no crit gives nothing", shaft(1, 16)[0].killdraw, False)
check("Second Shaft II: a crit also gives half the shot's cost back", shaft(2, 20)[0].mana, 20.0 + 0.5 * M.SK["Aimed Shot"]["cost"])
check("... once a turn: Arrow Rain's crit on three gives it once", shaft(2, 20, "Arrow Rain", 3)[0].mana,
      20.0 + 0.5 * M.SK["Arrow Rain"]["cost"])
rg, (tk,), (zc,) = ranger_side(["Trork Chieftain"], front="Tank")
zc.hp = zc.max_hp = 10000
M.attack(rg, [zc], M.SK["Aimed Shot"], M.Rng(seed_for(20)), None, tally())
check("... without the card a crit gives nothing", rg.killdraw, False)
# Chain of Kills: the switch KILL_FREE
rg, (tk,), (z1, z2) = ranger_side(["Ghoul", "Ghoul"], front="Tank")
rcards(rg, {"Chain of Kills": 1})
rg.killdraw = rg.killfree = True
free_ = M.cost_of(rg, M.SK["Aimed Shot"])
rg.killfree = False
edge_ = M.cost_of(rg, M.SK["Aimed Shot"])
check("KILL_FREE (Chain of Kills): while a Kill Draw's die waits her shot costs nothing; a die an edge set does not",
      (M.param(rg, "KILL_FREE"), free_, edge_), (1, 0, M.SK["Aimed Shot"]["cost"]))
rcards(rg, {})
rg.killfree = True
check("... without the card it costs what it costs", M.cost_of(rg, M.SK["Aimed Shot"]), M.SK["Aimed Shot"]["cost"])
rcards(rg, {"Chain of Kills": 1})
rg.killdraw = rg.killfree = True
z1.hp, rg.mana = 1, 0.0
check("... the simulated player knows: with no mana she may still loose Aimed Shot",
      any(s["name"] != "Strike" and M.cost_of(rg, s) <= rg.mana for s in rg.kit if s["kind"] == "attack"), True)
M.attack(rg, [z1], M.SK["Aimed Shot"], M.Rng(seed_for(18)), None, tally())
check("... a free shot that kills gives back what it cost (nothing), and the next waits free again",
      (z1.hp, rg.mana, rg.killdraw, rg.killfree), (0, 0.0, True, True))


# Marked Prey: the conditions follow and tgt_quarry
def prey(follow, by_her=True, holder=True, stag=False, quarry=True):
    rg, (tk,), (zc,) = ranger_side(["Trork Chieftain"], front="Tank")
    rcards(rg, {"Marked Prey": 1} if holder else {})
    zc.quarry, zc.quarry_by = (3, rg.slot if by_her else tk.slot) if quarry else (0, None)
    zc.stag = stag
    lines = []
    M.attack(rg, [zc], M.SK["Strike"], M.Rng(seed_for(12)), lines.append, tally(), follow=follow)
    return "crit (painted)" in lines[0]


check("follow and tgt_quarry (Marked Prey): her Follow Shot that hits her Quarry is a crit",
      (prey(True), prey(False), prey(True, by_her=False), prey(True, holder=False)), (True, False, False, False))
check("C5b, Marked Prey's second row: her Follow Shot that hits a staggered enemy is a crit, no Quarry needed; "
      "not a plain shot, not without the card, not on an enemy neither staggered nor her Quarry",
      (prey(True, stag=True, quarry=False), prey(False, stag=True, quarry=False), prey(True, holder=False, stag=True, quarry=False),
       prey(True, quarry=False)), (True, False, False, False))
# Heartseeker: an evolution's rows, tgt_status stagger and tgt_quarry
hs_skill = dict(M.SK["Aimed Shot"], evo="Heartseeker")


def heart(face, stag=False, aim=None):
    rg, (tk,), (zc,) = ranger_side(["Trork Chieftain"], front="Tank")
    zc.stag = stag
    zc.intents = [[M.SK["Bite"], rg if aim == "back" else tk]] if aim else []
    lines = []
    M.attack(rg, [zc], hs_skill, M.Rng(seed_for(face)), lines.append, tally())
    return "crit (painted)" in lines[0]


check("Heartseeker: a 17 that hits a staggered enemy is a crit; a 16 is not, nor a 17 on an enemy that is neither",
      (heart(17, stag=True), heart(16, stag=True), heart(17)), (True, False, False))
check("C5b, Heartseeker's second row: a 17 that hits an enemy whose shown move aims at her back rank is a crit; "
      "a 16 is not, nor a 17 on one aiming at the front",
      (heart(17, aim="back"), heart(16, aim="back"), heart(17, aim="front")), (True, False, False))
check("Hailstorm: Arrow Rain reads the better side of the die after the first target", M.EVOS["Hailstorm"]["fields"],
      {"rest_best_side": 1})
# Pinning Rain
rg, (tk,), gh = ranger_side(["Ghoul", "Ghoul"], front="Tank")
rcards(rg, {"Pinning Rain": 1})
M.attack(rg, gh, M.SK["Arrow Rain"], M.Rng(seed_for(15)), None, tally())
s15 = [g.stag for g in gh]
rg, (tk,), gh = ranger_side(["Ghoul", "Ghoul"], front="Tank")
rcards(rg, {"Pinning Rain": 1})
M.attack(rg, gh, M.SK["Arrow Rain"], M.Rng(seed_for(14)), None, tally())
check("Pinning Rain: Arrow Rain Staggers each enemy it hits on 15 or more, not on 14", (s15, [g.stag for g in gh]),
      ([True, True], [False, False]))
# the ups that are numbers
rg, (tk,), (zc,) = ranger_side(["Trork Chieftain"], front="Tank")
pin_need = M.rolled(rg, zc, M.SK["Pinning Shot"])[2]
base_mana, base_uses = rg.max_mana, M.param(rg, "POWER_USES")
rcards(rg, {"Keen Fletching": 3, "Barbed Heads": 2, "Deep Quiver": 2, "Swift Nock": 2, "Steadier": 2})
check("Keen Fletching III, Barbed Heads II, Deep Quiver II, Swift Nock II, Steadier II move their numbers",
      (round(M.sparam(rg, M.SK["Aimed Shot"], "mult"), 6), M.rolled(rg, zc, M.SK["Pinning Shot"])[2], M.sparam(rg, M.SK["Pinning Shot"], "graze_kw"),
       round(rg.max_mana, 6), round(M.param(rg, "FOLLOW_AT"), 6), M.param(rg, "POWER_USES")),
      (round(M.SK["Aimed Shot"]["mult"] * 1.3, 6), pin_need - 3, 0, round(base_mana * 1.2, 6), 0.3, base_uses + 2))
rcards(rg, {"Barbed Heads": 3})
check("... Barbed Heads III: read 4 lower, and its Stagger lands on a graze too",
      (M.rolled(rg, zc, M.SK["Pinning Shot"])[2], M.sparam(rg, M.SK["Pinning Shot"], "graze_kw")), (pin_need - 4, 1))
check("the new names are known, and a tgt_aims other than back is refused",
      (M.card_errors(M.CARD_DATA), len(M.card_errors(dict(M.CARD_DATA, cards=[dict(M.CARDS["Warning Shot"], paints=[
          dict(M.CARDS["Warning Shot"]["paints"][0], **{"if": {"tgt_aims": "front"}})])], evolutions=[])))), ([], 1))
rg9 = M.hero("Ranger", 9)
check("C5b: Marked Prey is of use at every level from 3 (Pinning Shot carried), with or without Quarry on her bar",
      [lv for lv in range(3, 16) if not M.card_fits(M.hero("Ranger", lv), M.CARDS["Marked Prey"], M.carried("Ranger", lv))], [])
# the offer for a Ranger: 2,000 offers or more, no dead card, never one card twice, a knot by the third offer it could be
r_offers = r_dead = r_twice = 0
r_waits = []
for seed in range(300):
    rng = M.Rng(5000 + seed)
    state = dict(cards={}, knotwait={}, potions=0)
    for lv in range(2, 16, 2):
        p = M.hero("Ranger", lv - 1)
        names = M.carried("Ranger", lv)
        got = state["cards"].get(0, {})
        could = any(c["cls"] == "Ranger" and c["kind"] == "knot" and c["id"] not in got and all(got.get(n, 0) for n in c["needs"])
                    and M.card_fits(p, c, names) for c in M.CARD_DATA["cards"])
        M.offer_cards(p, 0, lv, state, rng)
        ids = state["offers"][-1][3]
        r_offers += 1
        r_dead += sum(1 for i in ids if not M.card_fits(p, M.CARDS[i], names))
        r_twice += len(ids) != len(set(ids))
        r_waits += [state["knotwait"].get(0, 0)] if could else []
        assert all(M.CARDS[i]["cls"] == "Ranger" for i in ids)
check("a Ranger's offers: 2,000 or more, her cards alone, no dead card, never one card twice",
      (r_offers >= 2000, r_dead, r_twice), (True, 0, 0))
check("... a knot that may be taken is shown by the third offer it could be", (len(r_waits) > 100, max(r_waits)), (True, 2))
D["CARDS"] = 0
D["RANGER"] = 0
# ---- enemies that ask for an answer (B1, Dec 17), on loaded dice
def etally():
    r = tally()
    r.update(erank=0, eone=0)
    return r


def chief(party_cls, pips=3):
    """A Chieftain winding up Earthsplitter (pips), against a party of these classes at level 9."""
    party = [M.hero(c, 9) for c in party_cls]
    z = M.foe("Trork Chieftain", st1, 4, D["BOSS"])
    side(party, [z])
    it = [M.SK["Earthsplitter"], None]
    z.intents = [it]
    z.omen_state[id(it)] = dict(pips=pips, brace=3, wind=1, broken=False)
    return party, z, it


D["EARTHSPLIT"] = 1
for face, want in ((15, 2), (20, 1), (7, 3)):
    party, z, it = chief(["Warrior"])
    lines = []
    M.attack(party[0], [z], M.SK["Strike"], M.Rng(seed_for(face)), lines.append, etally())
    check("an Omen's pips: a %s takes %d" % ({15: "hit", 20: "crit", 7: "graze"}[face], 3 - want), z.omen_state[id(it)]["pips"], want)
party, z, it = chief(["Warrior"], pips=1)
M.attack(party[0], [z], M.SK["Strike"], M.Rng(seed_for(15)), None, etally())
check("... all pips gone: it breaks, and the creature is Buffeted for its next turn", (z.omen_state[id(it)]["broken"], z.buffet), (True, 2))
lines = []
hp0 = party[0].hp
M.enemy_act(z, party, [z], M.Rng(1), lines.append, etally())
check("... and on its turn it does nothing", (lines[0], party[0].hp), ("  Trork Chieftain's Earthsplitter breaks: nothing", hp0))
party, z, it = chief(["Tank"])
M.attack(party[0], [z], M.SK["Shield Bash"], M.Rng(seed_for(18)), None, etally())
check("... a Stagger landing on it breaks it, pips left or not", (z.stag, z.omen_state[id(it)]["broken"], z.omen_state[id(it)]["pips"]), (True, True, 2))
party, z, it = chief(["Tank", "Warrior", "Mage"])
lines = []
M.enemy_act(z, party, [z], M.Rng(7), lines.append, etally())
landed = [l.split(": rolls ")[1].split(",")[0] for l in lines if l.startswith("  Trork Chieftain Earthsplitter ")]
check("Earthsplitter lands on the front rank, one roll read by each target, never a miss",
      (sorted(l.split()[3].rstrip(":") for l in lines if l.startswith("  Trork Chieftain Earthsplitter ")), len(set(landed)),
       any("a miss" in l for l in lines)), (["Tank", "Warrior"], 1, False))
# (B4) an Omen only grazes a member who guards (OMEN_GUARD, on by default)
for seed_, deg_ in ((29, "hit"), (45, "crit")):      # seeds whose two first d20s are 15 and 15, and 20 and 20
    for og in (1, 0):
        D["OMEN_GUARD"] = og
        party, z, it = chief(["Warrior"])
        wr = party[0]
        wr.guard, wr.max_hp, wr.hp = True, 400, 400
        lines = []
        M.enemy_act(z, party, [z], M.Rng(seed_), lines.append, etally())
        got = [l for l in lines if l.startswith("  Trork Chieftain Earthsplitter Warrior")][0]
        graze_dmg = max(1, int(M.damage(z, wr, M.SK["Earthsplitter"]) * D["GRAZE_DMG"] + 0.5))
        if og:
            check("B4: an Omen's %s on a guarding member is a graze (%d), and his Guard's sidestep is unspent" % (deg_, graze_dmg),
                  (got.endswith("guarded: a graze for %d (%d left)" % (graze_dmg, wr.hp)), wr.guard_sided), (True, False))
        else:
            check("... and with OMEN_GUARD=0 the %s lands as any blow on a Guard (B3)" % deg_, (": %s for" % deg_) in got, True)
D["OMEN_GUARD"] = 1
party, z, it = chief(["Warrior"])
wr = party[0]
wr.guard = True
sk_ = M.SK["Earthsplitter"]
sp_, need_, rn_, mode_, small_, off_ = M.rolled(z, wr, sk_)
tot_ = n_ = 0.0
for a in range(1, 21):                  # the sum over the faces: every die is at least a graze, and grazes the Guard
    for b in (range(1, 21) if mode_ else (a,)):
        kept_ = a if mode_ == 0 else max(a, b) if mode_ > 0 else min(a, b)
        dg = M.degree(kept_, kept_, need_ + off_, sp_, M.crit_from(z, wr))
        tot_ += M.damage(z, wr, sk_) * D["GRAZE_DMG"] * (dg > M.MISS)
        n_ += 1
check("B4: expect() for an Omen on a Guard is its graze summed over the faces", M.expect(z, wr, sk_), tot_ / n_, 1e-9)
D["EARTHSPLIT"] = 1
party, z, it = chief(["Warrior"])
wr = party[0]
wr.mana, wr.hp = 0.0, 25
inc_ = M.incoming(party, [z], wr)
check("B4: the ordinary choice Guards against an Omen that would put him down, and that the graze leaves him standing",
      (inc_[0][id(wr)] >= wr.hp, inc_[2] < wr.hp, M.choose_action(wr, party, [z], None)[2]), (True, True, "guard"))
D["GUARD_SIDE"] = 1
party, z, it = chief(["Warrior"])
wr = party[0]
wr.guard, wr.max_hp, wr.hp = True, 30, 30
lines = []
M.enemy_act(z, party, [z], M.Rng(seed_for(15)), lines.append, etally())
check("GUARD_SIDE reads an Omen's blow as any blow: a guarding member's heavy one grazes", any("guarded: a graze" in l for l in lines), True)
D["GUARD_SIDE"] = 0
D["EARTHSPLIT"] = 0
# Bloat
D["BLOAT"] = 3
bru = M.foe("Aberrant Brute", st1, 4, D["MINIBOSS"])
wr, mg = M.hero("Warrior", 9), M.hero("Mage", 9)
side([wr, mg], [bru])
bru.intents = [[M.SK["Heavy Swing"], wr]]
for i in range(2):
    M.attack(mg, [bru], M.SK["Fireball"], M.Rng(seed_for(15)), None, etally())
check("Bloat: spells add no pip", bru.bloat, 0)
M.attack(wr, [bru], M.SK["Strike"], M.Rng(seed_for(15)), None, etally())
M.attack(wr, [bru], M.SK["Strike"], M.Rng(seed_for(15)), None, etally())
check("... blade hits add one each", (bru.bloat, bru.intents[0][0]["name"]), (2, "Heavy Swing"))
M.attack(wr, [bru], M.SK["Strike"], M.Rng(seed_for(15)), None, etally())
check("B4: at three the move he shows stays, the pips clear, and Burst is due",
      (bru.intents[0][0]["name"], bru.bloat, bru.burst_due, M.omen_of(bru)), ("Heavy Swing", 0, True, None))
M.attack(wr, [bru], M.SK["Strike"], M.Rng(seed_for(15)), None, etally())
check("... no pip while Burst is due", bru.bloat, 0)
rng_ = M.Rng(5)
it_ = M.choose_intent(bru, [wr, mg], [bru], rng_)
check("... his next showing is Burst, an Omen of wind 1 and brace 2 (B3), with no draw from the dice",
      (it_[0]["name"], M.omen_state_of(bru, it_)["pips"], M.omen_state_of(bru, it_)["wind"], bru.burst_due, rng_.s), ("Burst", 2, 1, False, M.Rng(5).s))
bru.intents = [it_]
M.attack(wr, [bru], M.SK["Strike"], M.Rng(seed_for(15)), None, etally())
check("... no pip while Burst is shown", bru.bloat, 0)
M.omen_state_of(bru, it_)["pips"] = 2               # that hit took one of its own: as shown again, for the landing
lines = []
M.enemy_act(bru, [wr, mg], [bru], M.Rng(3), lines.append, etally())
check("... Burst lands on the whole party", sorted(l.split()[3].rstrip(":") for l in lines if l.startswith("  Aberrant Brute Burst ")),
      ["Mage", "Warrior"])
bru.hp = bru.max_hp
M.attack(wr, [bru], M.SK["Strike"], M.Rng(seed_for(15)), None, etally())
check("... and once it has landed the pips count again", bru.bloat, 1)
# (B3) Burst can be answered by any party: two hits on him while he winds break it
bru.burst_due, bru.bloat = True, 0
burst_it = M.choose_intent(bru, [wr, mg], [bru], M.Rng(5))
bru.intents = [burst_it]
M.attack(wr, [bru], M.SK["Strike"], M.Rng(seed_for(15)), None, etally())
one_hit = M.omen_state_of(bru, burst_it)["pips"]
M.attack(wr, [bru], M.SK["Strike"], M.Rng(seed_for(15)), None, etally())
check("B3: Burst's brace is 2: a hit takes one, two break it", (burst_it[0]["name"], one_hit, M.omen_state_of(bru, burst_it)["broken"]),
      ("Burst", 1, True))
D["BLOAT"] = 0
# (B3) an Omen is no shot from the front rank: Burst and Earthsplitter roll one die
D["BLOAT"], D["EARTHSPLIT"] = 3, 1
bru, zc, wr = M.foe("Aberrant Brute", st1, 4, D["MINIBOSS"]), M.foe("Trork Chieftain", st1, 4, D["BOSS"]), M.hero("Warrior", 9)
side([wr], [bru, zc])
check("B3: an Omen from the front rank rolls one die (Burst, Earthsplitter), a Shot from there the lower of two",
      (M.in_front(bru), M.rolled(bru, wr, M.SK["Burst"])[3], M.rolled(zc, wr, M.SK["Earthsplitter"])[3], M.rolled(bru, wr, M.SK["Shot"])[3]),
      (True, 0, 0, -1))
D["BLOAT"], D["EARTHSPLIT"] = 0, 0
# Bloodrage
D["CHIEF_WILD"] = 2
wr = M.hero("Warrior", 9)
zc = M.foe("Trork Chieftain", st1, 4, D["BOSS"])
side([wr], [zc])
calm = (M.rolled(zc, wr, M.SK["Crush"])[3], M.rolled(wr, zc, M.SK["Strike"])[3])
zc.hp = int(zc.max_hp * zc.enrage)
raged = (M.rolled(zc, wr, M.SK["Crush"])[3], M.rolled(wr, zc, M.SK["Strike"])[3])
wr.guard = True
check("Bloodrage (CHIEF_WILD=2): wild only under his enrage share, both ways; Guard cancels his edge",
      (calm, raged, M.rolled(zc, wr, M.SK["Crush"])[3]), ((0, 0), (1, 1), 0))
D["CHIEF_WILD"] = 0
check("... and CHIEF_WILD=0 keeps him calm", M.rolled(zc, wr, M.SK["Crush"])[3], -1)
# STAND 16
zb = M.foe("Zombie", st1, 4)
D["STAND"] = 16
check("STAND=16: a Zombie stands unless the die showed 16 or more", (M.stays_down(zb, M.SK["Strike"], HIT, 15),
      M.stays_down(zb, M.SK["Strike"], HIT, 16)), (False, True))
D["STAND"] = 11
# NUMB_ANY
gh, wr = M.foe("Ghoul", st1, 4), M.hero("Warrior", 9)
side([wr], [gh])
M.attack(gh, [wr], M.SK["Rend"], M.Rng(seed_for(10)), None, etally())
plain_numb = wr.numb
side([wr], [gh])
wr.numb = 0
D["NUMB_ANY"] = 1
M.attack(gh, [wr], M.SK["Rend"], M.Rng(seed_for(10)), None, etally())
check("NUMB_ANY: Rend numbs on any hit (a 10, under the Ward), not only when the die meets the Ward", (plain_numb, wr.numb), (0, 1))
def rend_share():
    g = M.foe("Ghoul", st1, 4)
    side([M.hero("Warrior", 9)], [g])
    return sum(M.choose_intent(g, g.opp, [g], M.Rng(sd))[0]["name"] == "Rend" for sd in range(2000)) / 2000.0


check("... and Rend weighs 2 of 4 in the Ghoul's moves", rend_share(), 0.5, 0.04)
D["NUMB_ANY"] = 0
check("... against 1 of 3 without it", rend_share(), 1.0 / 3, 0.04)
# the Chant
D["AURA"] = 2
wi, zo = M.foe("Trork Doctor Witch", dict(stage=12, act=2, level=8), 4), M.foe("Zombie", st1, 4)
wr = M.hero("Warrior", 9)
side([wr], [wi, zo])
wi.intents = [[M.SK["Chant"], None]]
M.enemy_act(wi, [wr], [wi, zo], M.Rng(1), None, etally())
check("AURA=2: her told Chant gives her side a d4 until her next turn", (wi.chant_left, M.chanted(zo), M.chanted(wi), wi.aura),
      (1, True, False, False))
M.upkeep(wi, None)
check("... for one round", M.chanted(zo), False)
wi.intents, wi.stag = [[M.SK["Chant"], None]], True
lines = []
M.enemy_act(wi, [wr], [wi, zo], M.Rng(1), lines.append, etally())
check("... a Stagger before it lands cancels it", (lines[0], wi.chant_left, wi.stag), ("  Trork Doctor Witch's Chant is cancelled", 0, False))
wi.chant_left, wi.hp = 1, 0
check("... and a kill: a fallen witch chants for nobody", M.chanted(zo), False)
D["AURA"] = 0
# the simulated player's answer
D["EARTHSPLIT"] = 1
party, z, it = chief(["Warrior"], pips=3)
wr = party[0]
wr.mana = 40.0
pick = M.omen_answer(wr, party, [z], [])
check("the player's answer, first: a Stagger it can pay for and land on the winding creature", (pick[3]["name"], pick[4] is z), ("Shatter", True))
party, z, it = chief(["Warrior", "Warrior", "Warrior"], pips=1)
for p, o in zip(party, (10, 9, 8)):
    p.mana, p.order = 0.0, o
z.order = 1
pick = M.omen_answer(party[0], party, [z], [])
check("... second: a blow on it when the pips left can be taken before it lands", (pick[2], pick[4] is z), ("skill", True))
party, z, it = chief(["Warrior"], pips=3)
wr = party[0]
wr.mana, wr.hp = 0.0, 40
z.intents[0][1] = None
opts = [(1.0, 0, "guard", None, None)]
check("B4: no third step: with no Stagger and the pips out of reach there is no answer, even a Guard",
      M.omen_answer(wr, party, [z], opts), None)
# (B3) the answer never outranks saving a member: a Healer beside a Warrior about to fall mends him
party, z, it = chief(["Warrior", "Healer"], pips=1)
wr, hl = party
for p, o in zip(party, (9, 10)):
    p.order = o
z.order = 1
hl.mana, wr.mana = 40.0, 0.0
wr.hp = 5
z.intents[0][1] = None
inc_ = M.incoming(party, [z], hl)[0]
ans_ = M.omen_answer(hl, party, [z], [])
pick = M.choose_action(hl, party, [z], None)
check("B3: with a winding Chieftain and a Warrior about to fall, the Healer would answer the Omen, and shields him instead",
      (inc_[id(wr)] >= wr.hp, ans_ is not None and ans_[4] is z, pick[2], pick[3]["kind"], pick[4] is wr), (True, True, "skill", "shield", True))
wr.shield = 1.0                         # a shield on him already: her shield is worth nothing, and she mends
pick = M.choose_action(hl, party, [z], None)
check("... and with a shield on him already, she mends him", (M.incoming(party, [z], hl)[0][id(wr)] >= wr.hp + wr.shield,
      pick[2], pick[3]["kind"], pick[4] is wr), (True, "skill", "heal", True))
D["EARTHSPLIT"] = 0

# ---- the Skald (SKALD=1, S1), on loaded dice: Verses, Refrain, War Chant, Anthem, Encore, Tempo
try:
    M.hero("Skald", 5)
    refused = False
except ValueError:
    refused = True
check("SKALD=0: there is no Skald", refused, True)
D["SKALD"] = 1
# S1's checks play S1's rules (SET=skald1: REFRAIN 1, the d4; no Verse for her hits; War Chant's 2; the Mage's rule
# for her Strike; S4: S1's kit, Jeer 1.1 and Dirge 0.8, as skill fields "SK.<skill>.<field>"); S3's follow, then S4's,
# under the defaults
S1_D = {key: v for key, v in M.SETS["skald1"].items() if not key.startswith("SK.")}
S1_SK = {key: v for key, v in M.SETS["skald1"].items() if key.startswith("SK.")}
S3_KEYS = {key: D[key] for key in S1_D}
S3_SK = {key: M.SK[key.split(".")[1]][key.split(".")[2]] for key in S1_SK}
D.update(S1_D)
for key, v in S1_SK.items():
    M.setting(key, v)


def seed_seq(seq):
    """A seed whose first draws are these: ("d20", face) or ("d4", face)."""
    for sd in range(200000):
        r = M.Rng(sd)
        if all((M.d20(r) if k == "d20" else M.d4(r)) == f for k, f in seq):
            return sd
    raise AssertionError(seq)


sk9 = M.hero("Skald", 9)
check("her numbers: Armour 12, Ward 15, back, Speed 5; resolve 4, threat 1.0; Encore, Refrain; Anthem; at 9 Jeer is let go",
      ((sk9.armour, sk9.wardn, sk9.rank, sk9.speedn), M.SKALD_T["resolve"], M.SKALD_T["threat"], sk9.cp, sk9.react, sk9.sig["name"],
       [s["name"] for s in sk9.kit]),
      ((12, 15, "back", 5), 4, 1.0, "Encore", "Refrain", "Anthem", ["Strike", "War Chant", "Dirge", "Rousing Air", "Tempo"]))
check("... her Strike is the Mage's: a spell once 0.6 of her Magic passes her Power (level 9), a blow before (level 1)",
      (M.reach(sk9, M.SK["Strike"]), M.reach(M.hero("Skald", 1), M.SK["Strike"])), ("spell", "melee"))


def skald_side(foe_names, front="Tank", verses=1):
    party = [M.hero(front, 9), M.hero("Skald", 9)]
    foes_ = [M.foe(n, st9, 2) for n in foe_names]
    side(party, foes_)
    tk_, sg = party
    sg.verses = verses
    for f in foes_:
        f.hp = f.max_hp = 10000
    return tk_, sg, foes_


def tank_roll(seq, armour=15, foe_n=1, skl="Strike", verses=1, prep=None):
    tk_, sg, foes_ = skald_side(["Trork Chieftain"] * foe_n, verses=verses)
    for f in foes_:
        f.armour = armour
    if prep:
        prep(tk_, sg, foes_)
    lines = []
    M.attack(tk_, foes_, M.SK[skl], M.Rng(seed_seq(seq)), lines.append, tally())
    return tk_, sg, foes_, lines


def degs(lines):
    return [l.split(": ")[-1].split(" for ")[0] for l in lines if l.startswith("  Tank ")]


tk_, sg, fz, lines = tank_roll([("d20", 9), ("d4", 1)])
check("Refrain: a blow 1 short (need 10, a 9) and a d4 of 1: a hit, one Verse spent, said",
      (degs(lines), sg.verses, "    Skald's Refrain: a d4 of 1, a hit (0 Verses left)" in lines), (["hit"], 0, True))
check("... 4 short (a 6) and a d4 of 4: a hit", (degs(tank_roll([("d20", 6), ("d4", 4)])[3]), ), (["hit"],))
tk_, sg, fz, lines = tank_roll([("d20", 6), ("d4", 3)])
check("... 4 short and a d4 of 3: still a graze, and the Verse is spent", (degs(lines), sg.verses), (["graze"], 0))
tk_, sg, fz, lines = tank_roll([("d20", 5)])
check("... 5 short: a miss, no Verse spent, no d4 drawn", (degs(lines), sg.verses, any("Refrain" in l for l in lines)), (["a miss"], 1, False))
tk_, sg, fz, lines = tank_roll([("d20", 12)])
check("... a hit: no Verse spent", (degs(lines), sg.verses), (["hit"], 1))
tk_, sg, fz, lines = tank_roll([("d20", 9), ("d4", 4)], verses=0)
check("... with no Verse left: a graze", (degs(lines), any("Refrain" in l for l in lines)), (["graze"], False))
cf_tk = M.crit_from(M.hero("Tank", 9), None)
tk_, sg, fz, lines = tank_roll([("d20", cf_tk), ("d4", 4)], armour=cf_tk + 2 + D["BONUS"])
check("never a crit: the Tank's crit face %d, 2 short, a d4 of 4 reads a hit, not a crit" % cf_tk, degs(lines), ["hit"])
tk_, sg, fz, lines = tank_roll([("d20", 9), ("d4", 2)], foe_n=2)
check("once a roll: one roll read by two targets, each 1 short, spends one Verse and the d4 counts for both",
      (degs(lines), sg.verses, sum(1 for l in lines if "Refrain" in l)), (["hit", "hit"], 0, 1))


def wardn(tk_, sg, foes_, w):
    for f in foes_:
        f.wardn = w


tk_, sg, fz, lines = tank_roll([("d20", 18), ("d4", 2)], armour=25, skl="Shield Bash", prep=lambda a, b, c: wardn(a, b, c, 5))
check("its keyword lands with the hit when the die alone meets the Ward (Shield Bash's Stagger: a 18, Ward 5)",
      (degs(lines), fz[0].stag), (["hit"], True))
tk_, sg, fz, lines = tank_roll([("d20", 9), ("d4", 1)], skl="Shield Bash", prep=lambda a, b, c: wardn(a, b, c, 15))
check("... and not when the die alone does not (a 9, Ward 15): a rider still reads the die alone",
      (degs(lines), fz[0].stag), (["hit"], False))


def buffeted(tk_, sg, foes_):
    foes_[0].buffet = 2


seq_b = [("d20", 5), ("d4", 1), ("d4", 3)]      # the die, the Buffet d4 (+1: 6, 4 short), then Refrain's d4
tk_, sg, fz, lines = tank_roll(seq_b, prep=buffeted)
check("the draw's place: after the roll's Buffet d4 (a 5 and a Buffet 1 lie 4 short; the third draw, a 3, leaves it short)",
      (degs(lines), "    Skald's Refrain: a d4 of 3, still short (0 Verses left)" in lines), (["graze"], True))
r1, r2 = M.Rng(seed_seq(seq_b)), M.Rng(seed_seq(seq_b))
tk_, sg, fz = skald_side(["Trork Chieftain"])
fz[0].buffet = 2
M.attack(tk_, fz, M.SK["Strike"], r1, None, tally())
check("... and nothing more: the stream stands three draws on", r1.unit() == [r2.unit() for _ in range(4)][3], True)
# the pool: VERSE_START at a fight's start, War Chant, Anthem, Encore
fresh = M.hero("Skald", 9)
fresh.reset()
check("the pool: VERSE_START (1) at a fight's start; nobody else has one", (fresh.verses, (M.hero("Tank", 9).reset() or 0)), (1, 0))


def skald_acts(skill, verses, prep=None, big=True):
    tk_, sg, fz = skald_side(["Trork Chieftain"], verses=verses)
    fz[0].big = big
    if prep:
        prep(tk_, sg, fz)
    keep, slip = M.choose_action, M.K["SLIP"]
    M.choose_action = lambda u, party, foes, state: (1.0, 0, "skill", M.SK[skill], {"ally": tk_, "one": fz[0]}.get(M.SK[skill]["target"]))
    M.K["SLIP"] = 0.0
    lines = []
    try:
        M.act(sg, [tk_, sg], fz, M.Rng(1), {"potions": 0}, lines.append, tally())
    finally:
        M.choose_action, M.K["SLIP"] = keep, slip
    return tk_, sg, fz, lines


check("War Chant: the pool grows by CHANT_VERSES (2), never past VERSE_MAX (3)",
      (skald_acts("War Chant", 0, big=False)[1].verses, skald_acts("War Chant", 2, big=False)[1].verses), (2, 3))
tk_, sg, fz, lines = skald_acts("Anthem", 0, lambda a, b, c: setattr(b, "sigc", 100))
check("Anthem: each ally's next roll keeps the higher of two, and the pool fills",
      (tk_.anthem, sg.anthem, sg.verses, M.rolled(tk_, fz[0], M.SK["Strike"])[3]), (True, True, 3, 1))
M.attack(tk_, fz, M.SK["Strike"], M.Rng(seed_seq([("d20", 12), ("d20", 3)])), lines.append, tally())
check("... spent by one roll, which drew two dice", (tk_.anthem, any(l.startswith("  Tank Strike") and "12/3" in l for l in lines)), (False, True))
tk_, sg, fz, lines = skald_acts("Jeer", 0)
check("Encore: quick, with her pool empty and a big foe standing: the pool fills and a use is spent",
      ("  Skald: Encore (3 Verses)" in lines, sg.verses, sg.cp_uses), (True, 3, sg.cp_max - 1))
tk_, sg, fz, lines = skald_acts("Jeer", 1)
check("... not while a Verse is left", any("Encore" in l for l in lines), False)
# Tempo
mg = M.hero("Mage", 9)
mg.reset()
mg.tempo = True
fb = M.SK["Fireball"]
check("Tempo: the ally's next skill of TEMPO_MAX (20) or less costs nothing, wherever a cost is read; a Strike does not use it",
      (M.cost_of(mg, fb), M.tempo_frees(mg, M.SK["Strike"])), (0, False))
mg.mods = [{"key": "cost@Fireball", "set": 22}]
check("... a costlier one is not free", M.cost_of(mg, fb), 22)
mg.mods = []
tk_, sg, fz, lines = skald_acts("Tempo", 1)
check("... Tempo laid on the ally", (tk_.tempo, "  Skald Tempo on Tank" in lines), (True, True))


def mage_casts(cost):
    m = M.hero("Mage", 9)
    zc = M.foe("Trork Chieftain", st9, 2)
    side([m], [zc])
    zc.hp = zc.max_hp = 10000
    m.tempo, m.mana = True, 50.0
    m.mods = [{"key": "cost@Fireball", "set": cost}]
    keep, slip = M.choose_action, M.K["SLIP"]
    M.choose_action = lambda u, party, foes, state: (1.0, 0, "skill", fb, zc)
    M.K["SLIP"] = 0.0
    try:
        M.act(m, [m], [zc], M.Rng(3), {"potions": 0}, None, tally())
    finally:
        M.choose_action, M.K["SLIP"] = keep, slip
    return m


m10, m22 = mage_casts(10), mage_casts(22)
check("... the Mage's Fireball (10) is free and spends the Tempo; one of 22 is paid and the Tempo waits",
      (m10.mana, m10.tempo, m22.mana, m22.tempo), (50.0, False, 28.0, True))
# the simulated player's reading of a Verse
tk_, sg, fz = skald_side(["Trork Chieftain"])
spell_, need_, rneed_, mode_, small_, off_ = M.rolled(tk_, fz[0], M.SK["Strike"])
want = sum((5 - (need_ - f)) / 4.0 for f in range(2, 20) if 1 <= need_ - f <= 4) / 20.0
check("the simulated player's Verse: the chance a roll lies 1 to 4 short times the chance the d4 meets it",
      round(M.refrain_chance(tk_, fz[0], M.SK["Strike"]), 9), round(want, 9))
sg.verses = 0
check("... War Chant's worth grows with the Verses it adds, and is nothing at a full pool",
      (M.verse_value(sg, [tk_, sg], fz, 1) > 0.0, M.verse_value(sg, [tk_, sg], fz, 2) >= M.verse_value(sg, [tk_, sg], fz, 1),
       M.verse_value(sg, [tk_, sg], fz, 0)), (True, True, 0.0))
check("SET=skald1 is S1's rules", S3_KEYS != S1_D and all(D[key] == v for key, v in S1_D.items())
      and (M.SK["Jeer"]["mult"], M.SK["Dirge"]["mult"]) == (1.1, 0.8), True)
D.update(S3_KEYS)
for key, v in S3_SK.items():
    M.setting(key, v)
M._CH.clear()

# ---- the Skald's second rule (S3, REFRAIN=2): a Verse rolls a failed party roll again, on loaded dice
check("S3's defaults: REFRAIN 2, VERSE_ON_HIT 1, CHANT_VERSES 3, SKALD_SPELL 1",
      (D["REFRAIN"], D["VERSE_ON_HIT"], D["CHANT_VERSES"], D["SKALD_SPELL"]), (2, 1, 3, 1))
D["REFRAIN_GRAZE"] = 2                  # S3's checks play S3's firing rule (any miss or graze); S4's follow


def tank_lines(lines):
    return [l for l in lines if l.startswith("  Tank ")]


tk_, sg, fz, lines = tank_roll([("d20", 3), ("d20", 14)])
check("a miss (need 10, a 3) rolled again into a hit: one Verse, one more d20, the better (14) stands, said",
      (degs(lines), sg.verses, "    Skald's Refrain: a second die, 14, it stands (0 Verses left)" in lines,
       "rolls 3, a Verse rolls a 14, needs 10: hit" in tank_lines(lines)[0]), (["hit"], 0, True, True))
st_ = tally()
tk_, sg, fz = skald_side(["Trork Chieftain"])
fz[0].armour = 15
M.attack(tk_, fz, M.SK["Strike"], M.Rng(seed_seq([("d20", 3), ("d20", 14)])), None, st_)
check("... counted: a Verse spent, a miss made a hit", (st_["st"]["verse"], st_["st"]["verse_miss_hit"], st_["st"]["verse_hit"]), (1, 1, 1))
tk_, sg, fz, lines = tank_roll([("d20", 8), ("d20", 20)])
check("a graze (an 8) rolled again into a crit (a 20): the crit reads the die that stands", degs(lines), ["crit"])
tk_, sg, fz, lines = tank_roll([("d20", 8), ("d20", 5)])
check("a worse second die (a 5) leaves the first (an 8): still a graze, the Verse spent",
      (degs(lines), sg.verses, "    Skald's Refrain: a second die, 5, the first stands (0 Verses left)" in lines), (["graze"], 0, True))
tk_, sg, fz, lines = tank_roll([("d20", 12)])
check("a hit: no Verse spent, no die drawn", (degs(lines), sg.verses, any("Refrain" in l for l in lines)), (["hit"], 1, False))
tk_, sg, fz, lines = tank_roll([("d20", 3)], verses=0)
check("no Verse left: the miss stands", (degs(lines), any("Refrain" in l for l in lines)), (["a miss"], False))
tk_, sg, fz, lines = tank_roll([("d20", 3), ("d20", 4)], verses=2)
check("once a roll: a second die that fails again is not rolled again (2 Verses, one spent)",
      (degs(lines), sg.verses, sum(1 for l in lines if "Refrain" in l)), (["a miss"], 1, 1))
tk_, sg, fz, lines = tank_roll([("d20", 3), ("d20", 15)], foe_n=2)
check("one roll read by two targets, both missing: one Verse, one die, read by both",
      (degs(lines), sg.verses, sum(1 for l in lines if "Refrain" in l)), (["hit", "hit"], 0, 1))


def one_low(tk_, sg, foes_):
    foes_[0].armour = 10                # need 5: the 8 hits it; the second (need 20) is missed


tk_, sg, fz, lines = tank_roll([("d20", 8), ("d20", 20)], armour=25, foe_n=2, prep=one_low)
check("a roll that hits one target and misses another fires; the new die (a 20) counts for both: a crit on each",
      (degs(lines), sg.verses), (["crit", "crit"], 0))
tk_, sg, fz, lines = tank_roll([("d20", 8), ("d20", 2)], armour=25, foe_n=2, prep=one_low)
check("... and a worse one leaves each target its own reading", degs(lines), ["hit", "a miss"])
tk_, sg, fz, lines = tank_roll([("d20", cf_tk), ("d20", 20)], armour=cf_tk + 2 + D["BONUS"])
check("a graze on the crit face %d rolled again into a 20: a crit (S1's d4 never made one)" % cf_tk, degs(lines), ["crit"])
tk_, sg, fz, lines = tank_roll([("d20", 9), ("d20", 16)], armour=20, skl="Shield Bash", prep=lambda a, b, c: wardn(a, b, c, 15))
check("a rider reads the die that stands (Shield Bash: a 9 misses Armour 20; the 16 hits, and alone meets Ward 15)",
      (degs(lines), fz[0].stag), (["hit"], True))
tk_, sg, fz, lines = tank_roll(seq_b[:2] + [("d20", 15)], prep=buffeted)
check("the draw's place: after the roll's Buffet d4 (a 5 and a Buffet 1 graze; the third draw, a d20 of 15, +1, hits)",
      (degs(lines), "    Skald's Refrain: a second die, 15, it stands (0 Verses left)" in lines), (["hit"], True))
seq_c = seq_b[:2] + [("d20", 15)]
r1, r2 = M.Rng(seed_seq(seq_c)), M.Rng(seed_seq(seq_c))
tk_, sg, fz = skald_side(["Trork Chieftain"])
fz[0].armour = 15
fz[0].buffet = 2
M.attack(tk_, fz, M.SK["Strike"], r1, None, tally())
check("... and nothing more: the stream stands three draws on", r1.unit() == [r2.unit() for _ in range(4)][3], True)
# never on a heal, a shield or an enemy's roll
tk_, sg, fz, lines = skald_acts("Rousing Air", 1, big=False)
check("a heal (her Rousing Air) spends no Verse and draws nothing", (sg.verses, any("Refrain" in l for l in lines)), (1, False))
hl_ = M.hero("Healer", 9)
zc_ = M.foe("Trork Chieftain", st9, 2)
side([hl_, sg9 := M.hero("Skald", 9)], [zc_])
sg9.verses, hl_.mana = 1, 100.0
keep, slip = M.choose_action, M.K["SLIP"]
M.choose_action = lambda u, party, foes, state: (1.0, 0, "skill", M.SK["Ward"], sg9)
M.K["SLIP"] = 0.0
lines = []
try:
    M.act(hl_, [hl_, sg9], [zc_], M.Rng(1), {"potions": 0}, lines.append, tally())
finally:
    M.choose_action, M.K["SLIP"] = keep, slip
check("a shield (the Healer's Ward) spends no Verse", (sg9.shield > 0, sg9.verses, any("Refrain" in l for l in lines)), (True, 1, False))
tk_, sg, fz = skald_side(["Trork Chieftain"])
tk_.armour = 30
lines = []
M.attack(fz[0], [tk_], M.SK["Strike"], M.Rng(seed_seq([("d20", 3)])), lines.append, tally())
check("an enemy's roll that misses spends no Verse", (sg.verses, any("Refrain" in l for l in lines)), (1, False))
tk_, sg, fz = skald_side(["Trork Chieftain"])
tk_.wardn = 40
lines = []
M.attack(fz[0], [tk_, sg], M.SK["Earthsplitter"], M.Rng(seed_seq([("d20", 3)])), lines.append, tally())
check("... nor an Omen's (Earthsplitter, a spell that grazes)", (sg.verses, any("Refrain" in l for l in lines),
                                                                any("graze" in l for l in lines)), (1, False, True))
# her Strike, and the pool's feed
sk1 = M.hero("Skald", 1)
side([sk1], [zc_])
d_spell = M.damage(sk1, zc_, M.SK["Strike"])
D["SKALD_SPELL"] = 0
d_blow, r_blow = M.damage(sk1, zc_, M.SK["Strike"]), M.reach(sk1, M.SK["Strike"])
D["SKALD_SPELL"] = 1
check("her Strike is always a spell (SKALD_SPELL), at 0.6 of her Magic, from level 1 (a blow there with SKALD_SPELL 0)",
      (M.reach(sk1, M.SK["Strike"]), M.reach(sk9, M.SK["Strike"]), r_blow, round(d_spell / d_blow, 9)),
      ("spell", "spell", "melee", round(M.K["STRIKE_MAGIC"] * sk1.magic / sk1.power, 9)))


def her_roll(seq, verses, ward=15, skl="Strike", foe_n=1):
    tk_, sg, foes_ = skald_side(["Trork Chieftain"] * foe_n, verses=verses)
    for f in foes_:
        f.wardn = ward
    lines = []
    M.attack(sg, foes_, M.SK[skl], M.Rng(seed_seq(seq)), lines.append, tally())
    return sg, lines


sg, lines = her_roll([("d20", 14)], 1)
check("her hit adds a Verse (VERSE_ON_HIT 1), said", (sg.verses, "    Skald: a Verse for the hit (2 Verses)" in lines), (2, True))
sg, lines = her_roll([("d20", 20)], 2)
check("... a crit too", sg.verses, 3)
sg, lines = her_roll([("d20", 14)], 3)
check("... never past VERSE_MAX (3), and nothing said", (sg.verses, any("for the hit" in l for l in lines)), (3, False))
sg, lines = her_roll([("d20", 3), ("d20", 2)], 1)
check("... a graze adds none (her bolt short, rolled again, short again)", (sg.verses, any("for the hit" in l for l in lines)), (0, False))
sg, lines = her_roll([("d20", 3), ("d20", 16)], 1)
check("... a hit her own Refrain made adds one: spent, then fed", sg.verses, 1)
sg, lines = her_roll([("d20", 14)], 1, foe_n=2, skl="Dirge")
check("... once a move, whatever it hits (Dirge on two)", sg.verses, 2)
D["VERSE_ON_HIT"] = 0
sg, lines = her_roll([("d20", 14)], 1)
check("... VERSE_ON_HIT 0: none", sg.verses, 1)
D["VERSE_ON_HIT"] = 1
check("War Chant: CHANT_VERSES 3, the pool's size (from 0 and from 2)",
      (skald_acts("War Chant", 0, big=False)[1].verses, skald_acts("War Chant", 2, big=False)[1].verses), (3, 3))
D["REFRAIN"] = 1
tk_, sg, fz, lines = tank_roll([("d20", 9), ("d4", 1)])
check("REFRAIN 1 is still S1's d4 (a 9, 1 short, a d4 of 1: a hit)",
      (degs(lines), "    Skald's Refrain: a d4 of 1, a hit (0 Verses left)" in lines), (["hit"], True))
D["REFRAIN"] = 2
# the simulated player's prices (REFRAIN=2)
c1, c2 = M.chances(10, None, 0, 0, False, 20), M.again_chances(10, None, 0, 0, False, 20)
check("again_chances: one die needing 10, a blade: a hit or a crit 11/20 + 9/20 x 11/20; a miss rolled again stays one if"
      " the new die misses too",
      (round(c2[0] + c2[1], 12), round(c2[0], 12), round(c2[3], 12)),
      (round(11 / 20 + 9 / 20 * 11 / 20, 12), round(1 / 20 + 9 / 20 * 1 / 20, 12), round(5 / 20 * 5 / 20, 12)))
tk_, sg, fz = skald_side(["Trork Chieftain"], verses=0)
fz[0].hp = 10000
g_, q_ = M.verse_gain(tk_, fz[0], M.SK["Strike"])
co, ca = M.odds(tk_, fz[0], M.SK["Strike"])[1], M.odds_again(tk_, fz[0], M.SK["Strike"])[1]
full_ = M.damage(tk_, fz[0], M.SK["Strike"])
want_g = full_ * ((ca[0] * M.crit_mean(tk_, ca) + ca[1] + ca[2] * D["GRAZE_DMG"]) - (co[0] * M.crit_mean(tk_, co) + co[1] + co[2] * D["GRAZE_DMG"]))
check("verse_gain: the Strike's worth with a second die on a failure less without; the chance to fail is a miss's and a graze's",
      (round(g_, 9), round(q_, 12)), (round(want_g, 9), round(co[2] + co[3], 12)))
check("verse_value, one roll before her turn, no Verse held: one Verse is worth g, and kept past the round at g/q "
      "with the chance the roll does not fail", round(M.verse_value(sg, [tk_, sg], fz, 1), 9), round(g_ + (1 - q_) * g_ / q_, 9))
sg.verses = 1
check("... with one held, a new Verse answers no roll this round and is kept at the same price",
      round(M.verse_value(sg, [tk_, sg], fz, 1), 9), round(1.0 * g_ / q_, 9))
sg.verses = 0
check("... two new Verses: the first answers the roll, the second is kept",
      round(M.verse_value(sg, [tk_, sg], fz, 2), 9), round(g_ + ((1 - q_) + 1.0) * g_ / q_, 9))
sg.verses, fz[0].big = 0, True
turn_ = max(M.attack_value(sg, f, M.SK["Strike"]) for f in fz)
check("Encore: a big foe standing and her pool not full, when the Verses it fills are worth her best Strike or more",
      M.encore_pays(sg, fz, [tk_, sg]), M.verse_value(sg, [tk_, sg], fz, 3) >= turn_)
sg.verses = 3
check("... never at a full pool", M.encore_pays(sg, fz, [tk_, sg]), False)
mg9 = M.hero("Mage", 9)
zt = M.foe("Trork Chieftain", st9, 2)
sgt = M.hero("Skald", 9)
side([mg9, sgt], [zt])
zt.hp = zt.max_hp = 10000
mg9.mana = 0.0
v_, who_ = M.tempo_value(sgt, [mg9, sgt], [zt], None)
plain_ = M.choose_action(mg9, [mg9, sgt], [zt], None, True)[0]
mg9.tempo = True
freed_ = M.choose_action(mg9, [mg9, sgt], [zt], None, True)[0]
mg9.tempo = False
check("Tempo: on a Mage with no mana, the turn it saves her: her best option with the Tempo less without",
      (who_ is mg9, round(v_, 9), v_ > 0), (True, round(freed_ - plain_, 9), True))
mg9.mana = mg9.max_mana
check("... and nothing on one who can pay for her best skill", M.tempo_value(sgt, [mg9, sgt], [zt], None), (0.0, None))
D["REFRAIN_GRAZE"] = 1
M._CH.clear()

# ---- the Skald's numbers and how a Verse is spent (S4): her kit, Jeer 1.4, Dirge 1.0, REFRAIN_GRAZE
check("S4's defaults: REFRAIN_GRAZE 1, JEER_FIRST 1, Jeer 1.4, Dirge 1.0",
      (D["REFRAIN_GRAZE"], D["JEER_FIRST"], M.SK["Jeer"]["mult"], M.SK["Dirge"]["mult"]), (1, 1, 1.4, 1.0))
check("her kit: Jeer at level 1, War Chant at 3; at 9 War Chant is let go",
      (M.carried("Skald", 1), M.carried("Skald", 3), M.carried("Skald", 9), [x["name"] for x in M.hero("Skald", 9).kit]),
      (["Strike", "Jeer"], ["Strike", "Jeer", "War Chant"], ["Strike", "Jeer", "Dirge", "Rousing Air", "Tempo"],
       ["Strike", "Jeer", "Dirge", "Rousing Air", "Tempo"]))
D["JEER_FIRST"] = 0
check("... JEER_FIRST 0: S1's (War Chant at 1, Jeer at 3, Jeer let go at 9)",
      (M.carried("Skald", 1), M.carried("Skald", 3), M.carried("Skald", 9), M.lets_go("Skald")),
      (["Strike", "War Chant"], ["Strike", "War Chant", "Jeer"], ["Strike", "War Chant", "Dirge", "Rousing Air", "Tempo"],
       ("Jeer",)))
D["JEER_FIRST"] = 1
sk1 = M.hero("Skald", 1)
zj = M.foe("Trork Chieftain", st9, 2)
side([sk1], [zj])
check("Jeer's blow is 1.4 of her Magic; Dirge's 1.0", (round(M.damage(sk1, zj, M.SK["Jeer"]) / sk1.magic, 9),
                                                     round(M.damage(sk1, zj, M.SK["Dirge"]) / sk1.magic, 9)), (1.4, 1.0))
tk_, sg, fz, lines = tank_roll([("d20", 3), ("d20", 14)], verses=1)
check("REFRAIN_GRAZE 1: a miss (a 3) with one Verse of three is rolled again (a 14: a hit)",
      (degs(lines), sg.verses, "    Skald's Refrain: a second die, 14, it stands (0 Verses left)" in lines), (["hit"], 0, True))
tk_, sg, fz, lines = tank_roll([("d20", 8), ("d20", 20)], verses=2)
check("... a graze (an 8) with two of three is not: no Verse spent, no die drawn",
      (degs(lines), sg.verses, any("Refrain" in l for l in lines)), (["graze"], 2, False))
tk_, sg, fz, lines = tank_roll([("d20", 8), ("d20", 20)], verses=3)
check("... a graze with three of three (her pool full) is: a 20, a crit, one Verse spent",
      (degs(lines), sg.verses, "    Skald's Refrain: a second die, 20, it stands (2 Verses left)" in lines), (["crit"], 2, True))
tk_, sg, fz, lines = tank_roll([("d20", 8), ("d20", 20)], armour=25, foe_n=2, prep=one_low, verses=1)
check("... a roll that misses one target fires below a full pool, and the new die counts for every target",
      (degs(lines), sg.verses), (["crit", "crit"], 0))


def two_grazes(tk_, sg, foes_):
    foes_[0].armour = 13                # need 8: the 7 grazes it; the second (Armour 15, need 10) is grazed too


tk_, sg, fz, lines = tank_roll([("d20", 7), ("d20", 20)], foe_n=2, prep=two_grazes, verses=2)
check("... a roll that only grazes (two targets) with two of three: not answered", (degs(lines), sg.verses), (["graze", "graze"], 2))
D["REFRAIN_GRAZE"] = 2
tk_, sg, fz, lines = tank_roll([("d20", 8), ("d20", 20)], verses=1)
check("REFRAIN_GRAZE 2 (S3): a graze with one Verse of three is rolled again", (degs(lines), sg.verses), (["crit"], 0))
D["REFRAIN_GRAZE"] = 0
tk_, sg, fz, lines = tank_roll([("d20", 8), ("d20", 20)], verses=3)
check("REFRAIN_GRAZE 0: a graze is never answered, even with the pool full",
      (degs(lines), sg.verses, any("Refrain" in l for l in lines)), (["graze"], 3, False))
tk_, sg, fz, lines = tank_roll([("d20", 3), ("d20", 14)], verses=3)
check("... and a miss is", (degs(lines), sg.verses), (["hit"], 2))
D["REFRAIN_GRAZE"] = 1
# the odds of a roll a Verse answers if it misses, and the simulated player's price under REFRAIN_GRAZE 1
c3 = M.again_chances(10, None, 0, 0, False, 20, M.MISS)
check("again_chances upto MISS: one die needing 10, a blade (a 1 to 5 misses, a 6 to 9 grazes): a miss rolled again; a graze"
      " stands", (round(c3[0] + c3[1], 12), round(c3[2], 12), round(c3[3], 12)),
      (round(11 / 20 + 5 / 20 * 11 / 20, 12), round(4 / 20 + 5 / 20 * 4 / 20, 12), round(5 / 20 * 5 / 20, 12)))
tk_, sg, fz = skald_side(["Trork Chieftain"], verses=0)
fz[0].hp = 10000
co = M.odds(tk_, fz[0], M.SK["Strike"])[1]
plain_ = M.struck(tk_, fz[0], M.SK["Strike"], co)
gm_ = M.struck(tk_, fz[0], M.SK["Strike"], M.odds_again(tk_, fz[0], M.SK["Strike"], M.MISS)[1]) - plain_
g_ = M.struck(tk_, fz[0], M.SK["Strike"], M.odds_again(tk_, fz[0], M.SK["Strike"])[1]) - plain_
m_, q_ = co[3], co[2] + co[3]
check("verse_value (REFRAIN_GRAZE 1), one roll, none held: one Verse answers the miss (gm, chance m) and is kept at gm/m"
      " when it does not", round(M.verse_value(sg, [tk_, sg], fz, 1), 9), round(m_ * gm_ + (1 - m_) * gm_ / m_, 9))
sg.verses = 2
check("... two held, a third fills the pool: it answers a miss or a graze (g, chance q); kept, the difference in Verses"
      " left at gm/m", round(M.verse_value(sg, [tk_, sg], fz, 1), 9),
      round((q_ * g_ - m_ * gm_) + ((3 - q_) - (2 - m_)) * gm_ / m_, 9))
sg.verses = 3
check("... nothing at a full pool", M.verse_value(sg, [tk_, sg], fz, 0), 0.0)
sg.verses = 0
D["REFRAIN_GRAZE"] = 0
check("... REFRAIN_GRAZE 0: three new Verses on one roll, a miss answered; two kept for sure, the third if it does not miss",
      round(M.verse_value(sg, [tk_, sg], fz, 3), 9), round(m_ * gm_ + (3 - m_) * gm_ / m_, 9))
D["REFRAIN_GRAZE"] = 2
check("... REFRAIN_GRAZE 2 is S3's price (g, and kept at g/q)", round(M.verse_value(sg, [tk_, sg], fz, 1), 9),
      round(g_ + (1 - q_) * g_ / q_, 9))
D["REFRAIN_GRAZE"] = 1
D["SKALD"] = 0
M._CH.clear()

# ---- the run's economy (E1, Dec 17): gold, the trader, doors that promise; each key off leaves the old rule
check("the economy's keys are off: GOLD 0, DOORS 1 (today's doors), EVENTS 0, ACT_DIE 0, ACT_DMG 0",
      (D["GOLD"], D["DOORS"], D["EVENTS"], D["ACT_DIE"], D["ACT_DMG"]), (0, 1, 0, 0, 0.0))
check("the prices and pays as written (E2: the party's, split): fight 12, elite 24, mini 36, boss 48, trap 12; potion 25, "
      "food 40, reroll 30", (D["PAY_SPLIT"], D["PAY_FIGHT"], D["PAY_ELITE"], D["PAY_MINI"], D["PAY_BOSS"], D["PAY_TRAP"],
                             D["P_POTION"], D["P_FOOD"], D["P_REROLL"]), (1, 12, 24, 36, 48, 12, 25, 40, 30))


class Loaded:
    """Loaded dice for the economy: unit() gives the next of units (0.0 when none is left) and pick() records its
    weights and gives the next of picks."""
    def __init__(self, units=(), picks=()):
        self.units, self.picks, self.seen = list(units), list(picks), []

    def unit(self):
        return self.units.pop(0) if self.units else 0.0

    def pick(self, weights):
        self.seen.append(list(weights))
        return self.picks.pop(0)


def econ(kind="coop"):
    party = M.make_party(kind, 1)
    st = dict(potions=0, food=1, bought=0, cards={}, dice=0)
    st.update(M.econ_state(party))
    return party, st


party, st = econ()
check("a purse for each hero, none for an ally", sorted(st["gold"]), [0, 1, 2, 3])
check("... and the solo party's one hero", sorted(econ("solo")[1]["gold"]), [0])
D["PAY_SPLIT"] = 0
M.earn(st, 12)
check("PAY_SPLIT=0 (E1): a won room pays each hero the whole; the ledger counts the party's", (st["gold"], st["ledger"]["earned"]),
      ({0: 12, 1: 12, 2: 12, 3: 12}, 48))
D["PAY_SPLIT"] = 1
party, st = econ()
M.earn(st, 12)
check("PAY_SPLIT=1 (E2): the party's 12 split among four heroes, 3 each", (st["gold"], st["ledger"]["earned"]),
      ({0: 3, 1: 3, 2: 3, 3: 3}, 12))
M.earn(st, 14)
check("... a remainder goes one each to the first heroes in seat order (14: 4 4 3 3)", st["gold"], {0: 7, 1: 7, 2: 6, 3: 6})
_p1, _s1 = econ("solo")
M.earn(_s1, 12)
check("... a hero alone earns what four earn together", (_s1["gold"], _s1["ledger"]["earned"]), ({0: 12}, 12))
M.written_party("Tank+Warrior+Mage/Wolf")
_p3, _s3 = econ("Tank+Warrior+Mage/Wolf")
M.give(_s3, 12)
check("... three heroes and an ally: 4 each, the ally none", _s3["gold"], {0: 4, 1: 4, 2: 4})
_s3["gold"] = {0: 10, 1: 30, 2: 5}
check("take(): lost gold comes from the richest purse first, and never more than the purses hold",
      (M.take(_s3, 35), dict(_s3["gold"]), M.take(_s3, 99), dict(_s3["gold"]), _s3["ledger"]["lost"]),
      (35, {0: 5, 1: 0, 2: 5}, 10, {0: 0, 1: 0, 2: 0}, 45))
st["gold"] = {0: 10, 1: 30, 2: 30, 3: 5}
check("a ware is paid by the richest purse first (the lower seat on a tie), then the next",
      (M.spend(st, 40, "food"), st["gold"]), (True, {0: 10, 1: 0, 2: 20, 3: 5}))
check("... and not at all when the purses together hold less", (M.spend(st, 99, "food"), st["gold"]),
      (False, {0: 10, 1: 0, 2: 20, 3: 5}))
# the trader: the three wares, their prices, the one food a visit, the order
party, st = econ("solo")
st["gold"][0], st["food"] = 1000, 0
got = M.trader(party, st, "camp")
check("the trader with gold enough and no food: a food first, potions up to three, no second food, no reroll without CARDS",
      (got, st["potions"], st["food"], st["gold"][0], st["bought"]), (["food", "potion", "potion", "potion"], 3, 1, 1000 - 40 - 75, 3))
check("... the ledger by ware", (st["ledger"]["food"], st["ledger"]["potion"], st["ledger"]["reroll"], st["ledger"]["foods"]),
      (40, 75, 0, 1))
party, st = econ("solo")
st["gold"][0], st["food"], st["potions"] = 1000, 1, 3
check("a food while the stock is under two, one a visit", (M.trader(party, st, "camp"), st["food"]), (["food"], 2))
check("... and none at two", (M.trader(party, st, "camp"), st["food"]), ([], 2))
party, st = econ("solo")
st["gold"][0], st["food"], st["potions"] = 60, 0, 0
check("short of gold: the food first (40), then a potion it cannot pay (20 left)",
      (M.trader(party, st, "camp"), st["gold"][0]), (["food"], 20))
D["CARDS"] = 1
party, st = econ("coop")
st["gold"] = {0: 100, 1: 0, 2: 0, 3: 0}
st["food"], st["potions"] = 2, 3
st["cards"] = {0: {"x": 1}, 2: {"y": 1}}
check("with CARDS: a reroll (30) for each hero who holds a card and none, while the purses pay",
      (M.trader(party, st, "camp"), st["rerolls"], st["gold"][0]), (["reroll for Tank", "reroll for Mage"], {0: 1, 2: 1}, 40))
check("... and no second for a hero who holds one", M.trader(party, st, "camp"), [])
D["CARDS"] = 0
# a card offer that builds on nothing is dealt again with a reroll
check("an offer builds on nothing: the hero holds a card, no slot is a rank more, a knot or of a held tag",
      [M.builds_on_nothing(sl, gt, tg) for sl, gt, tg in (
          ([{"id": "a", "kind": "up", "tag": "t1"}], {"b": 1}, {"t2"}),
          ([{"id": "a", "kind": "up", "tag": "t1"}], {}, set()),
          ([{"id": "b", "kind": "up", "tag": "t1"}], {"b": 1}, {"t2"}),
          ([{"id": "a", "kind": "knot", "tag": "t1"}], {"b": 1}, {"t2"}),
          ([{"id": "a", "kind": "up", "tag": "t2"}], {"b": 1}, {"t2"}))], [True, False, False, False, False])
D["CARDS"] = D["GOLD"] = 1
keep_bon = M.builds_on_nothing
M.builds_on_nothing = lambda slots, got, tags: True
_tk = M.hero("Tank", 4)
_mine = [c for c in M.CARD_DATA["cards"] if c["cls"] == "Tank" and c["kind"] == "up"]
_st = dict(cards={0: {_mine[0]["id"]: 1}}, knotwait={0: 0}, rerolls={0: 1}, ledger=dict(used=0), potions=0)
_r1 = M.Rng(11)
M.offer_cards(_tk, 0, 4, _st, _r1)
_st2 = dict(cards={0: {_mine[0]["id"]: 1}}, knotwait={0: 0}, rerolls={0: 0}, ledger=dict(used=0), potions=0)
_r2 = M.Rng(11)
M.offer_cards(_tk, 0, 4, _st2, _r2)
check("a reroll is spent once, the offer recorded once, and its deal draws again (the dice run on further)",
      (_st["rerolls"][0], _st["ledger"]["used"], len(_st["offers"]), len(_st2["offers"]), _r1.s != _r2.s), (0, 1, 1, 1, True))
M.builds_on_nothing = keep_bon
D["CARDS"] = D["GOLD"] = 0
# the doors that promise: kinds, pays, never twice, a third at stages 3 and 7, the pity, the road behind EVENTS
_party, _st = econ("solo")
_rng = M.Rng(3)
pairs = [M.deal_doors(dict(stage=s), _st, _rng) for s in range(1, 2001)]
check("a deal never shows one kind twice", all(len({d[0] for d in sh}) == len(sh) for sh in pairs), True)
check("three doors at an act's stages 3 and 7, two elsewhere",
      sorted({((s - 1) % 9 + 1, len(sh)) for s, sh in zip(range(1, 2001), pairs)}),
      [(1, 2), (2, 2), (3, 3), (4, 2), (5, 2), (6, 2), (7, 3), (8, 2), (9, 2)])
check("EVENTS=0: the road is never dealt", any(d[0] == "road" for sh in pairs for d in sh), False)
check("... the five kinds each show", sorted({d[0] for sh in pairs for d in sh}), ["elite", "fight", "shrine", "trader", "trap"])
check("each kind shows its pay: a fight gold, food or a potion, an elite food and gold, a trap gold, the rest none",
      sorted({(d[0], d[1]) for sh in pairs for d in sh}, key=str),
      sorted({("fight", "gold"), ("fight", "food"), ("fight", "potion"), ("elite", "food+gold"), ("trap", "gold"),
              ("trader", None), ("shrine", None)}, key=str))
D["EVENTS"] = 1
_party, _st = econ("solo")
check("EVENTS=1: the road is dealt", any(d[0] == "road" for s in range(1, 300) for d in M.deal_doors(dict(stage=s), _st, _rng)), True)
D["EVENTS"] = 0
_party, _st = econ("solo")
lr = Loaded(picks=[0, 0, 0])            # a fight (whose pay is the next pick: gold) and then an elite
shown = M.deal_doors(dict(stage=1), _st, lr)
check("draws, door by door: a kind among five (40 15 7 9 9), a fight's pay (70 15 15), the next kind among the four left",
      (shown, lr.seen), ([("fight", "gold"), ("elite", "food+gold")], [[40, 15, 7, 9, 9], [70, 15, 15], [15, 7, 9, 9]]))
check("the pity: a kind not shown counts a deal, a kind shown is seen for the run",
      _st["pity"], dict(fight=None, elite=None, road=0, trader=1, shrine=1, trap=1))
lr = Loaded(picks=[1, 1])
check("... and weighs DOOR_PITY (5) more for each: trader 7+5, shrine 9+5, trap 9+5 (an elite, then a trader)",
      (M.deal_doors(dict(stage=2), _st, lr), lr.seen),
      ([("elite", "food+gold"), ("trader", None)], [[40, 15, 12, 14, 14], [40, 12, 14, 14]]))
check("... the trader shown at last stops counting; the others go on",
      _st["pity"], dict(fight=None, elite=None, road=0, trader=None, shrine=2, trap=2))
# a trap: today's check, and gold only when passed
D["GOLD"] = 1
for face, want in ((7, True), (6, False)):        # d20 + 5 against 12: a 7 passes, a 6 fails
    _party, _st = econ("solo")
    lr = Loaded(units=[(face - 1) / 20.0 + 0.001])
    hp0 = [p.hp for p in _party]
    tl = {}
    M.room("trap", _party, _st, lr, tl)
    check("a trap on a %d: %s" % (face, "passed, PAY_TRAP to each hero, nobody hurt" if want else "failed, no gold, each member hurt"),
          (tl["trap_pass"], _st["gold"][0], [p.hp for p in _party] == hp0),
          (1, 12, True) if want else (0, 0, False))
check("a trap's pass chance read by the simulated player: d20 + 5 against 12 is 70%", M.trap_pass(), 0.7)
_party, _st = econ("solo")
for p in _party:
    p.hp = p.max_hp // 2
M.room("shrine", _party, _st, Loaded(), {})
check("a shrine: a third of each member's health back, no draw",
      [p.hp for p in _party], [p.max_hp // 2 + int(p.max_hp / 3.0 + 0.5) for p in _party])
_party, _st = econ("solo")
_st["gold"][0] = 50
M.room("trader", _party, _st, Loaded(), {})
check("a trader on the road sells as at camp", (_st["potions"], _st["food"], _st["gold"][0]), (2, 1, 0))
D["GOLD"] = 0
# the simulated player's door
_party, _st = econ("solo")
check("door worth: a shrine by missing health; at full health 1", M.door_worth(("shrine", None), _party, _st), 1.0)
for p in _party:
    p.hp = p.max_hp // 2
check("... at half health about 3", round(M.door_worth(("shrine", None), _party, _st), 1), 3.0, 0.1)
check("... a trap by its pass chance and the party's health (hurt: 1 - 0.3 x 1.5)", M.door_worth(("trap", "gold"), _party, _st),
      1.0 - 0.3 * 1.5, 1e-9)
check("... an elite only when the party is at 75% or more", M.door_worth(("elite", "food+gold"), _party, _st), -1.0)
check("... the first door on a tie", M.pick_door2([("fight", "gold"), ("fight", "gold")], _party, _st), 0)
D["GOLD"] = 1
_st["gold"][0] = 0
check("... gold short of the wants is worth 0.6 on a fight, a trader with an empty purse 0.5",
      (M.door_worth(("fight", "gold"), _party, _st), M.door_worth(("trader", None), _party, _st)), (1.6, 0.5))
_st["gold"][0] = 1000
check("... gold beyond them 0.1, a trader that can sell a want 1.8",
      (M.door_worth(("fight", "gold"), _party, _st), M.door_worth(("trader", None), _party, _st)), (1.1, 1.8))
D["GOLD"] = 0


# whole runs with every fight won at once (a real fight's result, kept): what each room pays, what a camp gives
def stub_run(kind, keys, seed=1):
    keep = {k: D[k] for k in keys}
    keepK = dict(M.K)
    D.update(keys)
    real = M.fight
    proto = real(M.make_party("solo", 1), M.encounter(M.plan()[0], M.Rng(1), 1), M.Rng(1), {"potions": 0})
    seen_st = []

    def won(party, foes, rng, state=None, log=None, ambush=False):
        seen_st.append((foes[0].stage, state["food"], state["dice"], state["potions"]))
        return dict(proto, win=True, deeds=set(), cdeeds={})
    M.fight = won
    notes = []
    M.NOTE = notes.append
    try:
        r = M.run(kind, M.Rng(seed), 2)
    finally:
        M.fight, M.NOTE = real, None
        D.update(keep)
        M.K.clear()
        M.K.update(keepK)
    return r, seen_st, notes


r0, s0, n0 = stub_run("coop", {})
check("GOLD=0: no purse in the run's state, no new note, a camp gives POTION_BUY", ("gold" in r0["state"], n0,
      r0["state"]["bought"] > 0), (False, [], True))
r1, s1, n1 = stub_run("coop", {"GOLD": 1, "FOOD_MAX": 99, "PAY_SPLIT": 0, "PAY_ELITE": 25, "PAY_MINI": 30, "PAY_BOSS": 50})
el = r1["tally"]["elite"]
want = 4 * (12 * (r1["tally"]["plain"] - 6 + r1["tally"]["treasure"] + r1["tally"]["trap"] + r1["tally"]["shrine"]) + 25 * el + 30 * 3 + 50 * 3)
check("GOLD=1 PAY_SPLIT=0 with E1's pays: a normal fight pays 12 each, an elite 25, a mini-boss 30, a boss 50 (four heroes; the six big stages count as plain doors)", r1["state"]["ledger"]["earned"], want)
check("... the pays' notes say so by kind", sorted({x for x in n1 if x.startswith("  pays")}),
      ["  pays 12 gold each", "  pays 25 gold each", "  pays 30 gold each", "  pays 50 gold each"])
r1b, s1b, n1b = stub_run("coop", {"GOLD": 1, "FOOD_MAX": 99})
el = r1b["tally"]["elite"]
check("GOLD=1 (E2): the party is paid 12 a fight, 24 an elite, 36 a mini-boss, 48 a boss, split",
      r1b["state"]["ledger"]["earned"], 12 * (r1b["tally"]["plain"] - 6 + r1b["tally"]["treasure"] + r1b["tally"]["trap"]
                                              + r1b["tally"]["shrine"]) + 24 * el + 36 * 3 + 48 * 3)
check("... the notes name the party's pay", sorted({x for x in n1b if x.startswith("  pays")}),
      ["  pays 12 gold", "  pays 24 gold", "  pays 36 gold", "  pays 48 gold"])
check("... earned - spent = left", r1["state"]["ledger"]["earned"] - sum(r1["state"]["ledger"][w] for w in ("potion", "food", "reroll")),
      M.purse(r1["state"]))
check("... the run starts with GOLD_FOOD_START (1) food", s1[0][1], 1)
check("... a camp gives no free potion: every potion bought was paid for", r1["state"]["bought"], r1["state"]["ledger"]["pots"])
check("... a mini-boss leaves no food, a boss FOOD_BIG, an elite FOOD_ELITE", r1["tally"]["food"], el + 3)
r2, s2, n2 = stub_run("coop", {"GOLD": 1, "GOLD_FOOD_MINI": 1, "FOOD_MAX": 99})
check("GOLD_FOOD_MINI=1: the mini-bosses' food is back", r2["tally"]["food"], r2["tally"]["elite"] + 6)
r3, s3, n3 = stub_run("solo", {"ACT_DIE": 1})
check("ACT_DIE=1: the Dungeon holds a die at the first fight of acts 2 and 3; ACT_DIE=0 none",
      ([x[2] for x in s3 if x[0] in (10, 19)], [x[2] for x in stub_run("solo", {})[1] if x[0] in (10, 19)]), ([1, 1], [0, 0]))
r4, s4, n4 = stub_run("solo", {"GOLD": 1, "DOORS": 2})
deals = [x for x in n4 if " doors: " in x]
check("DOORS=2: a deal before each of the 21 normal stages, the pick named", (len(deals), r4["tally"]["deals"],
      all(" -> " in x for x in deals)), (21, 21, True))
check("... three doors at stages 3, 7, 12, 16, 21, 25", [int(x.split()[1]) for x in deals if x.count(" | ") == 2], [3, 7, 12, 16, 21, 25])
check("... a room with no fight is not fought: fights = 27 - rooms",
      len(s4), 27 - sum(r4["tally"][k] for k in M.ROOMS))
check("... the picks not the first door are counted", 0 <= r4["tally"]["notfirst"] <= 21, True)

# ---- events on the road (E2, Dec 17): the engine on loaded dice, then each event's four outcomes
check("the events' keys: EVENTS 0, EV_RECENT 0.25, HELP_DIE 4, EV_STATUS_TURNS 2",
      (D["EVENTS"], D["EV_RECENT"], D["HELP_DIE"], D["EV_STATUS_TURNS"]), (0, 0.25, 4, 2))
check("events.json holds fifteen events, and the model can play every word of it", (len(M.EVENT_DATA["events"]),
      M.event_errors(M.EVENT_DATA)), (15, []))
import copy as _copy


def bad_events(change):
    data = _copy.deepcopy(M.EVENT_DATA)
    change(data)
    return M.event_errors(data)


_ev = lambda data, i: data["events"][i]
check("the checker: an unknown word", any("word 'treasure'" in x for x in bad_events(
    lambda d: _ev(d, 0)["answers"][0]["crit"].append({"do": "treasure"}))), True)
check("... a miss that costs nothing", any("a miss must cost" in x for x in bad_events(
    lambda d: _ev(d, 0)["answers"][0].update(miss=[]))), True)
check("... an event with no answer that has no roll", any("no answer without a roll" in x for x in bad_events(
    lambda d: _ev(d, 0)["answers"].pop(1))), True)
check("... a line too long for a phone", any("text is one or two lines" in x for x in bad_events(
    lambda d: _ev(d, 0).update(text=["x" * 49]))), True)
check("... a fit that does not exist (Crusader as a class)", any("fits 'Crusader'" in x for x in bad_events(
    lambda d: _ev(d, 0)["answers"][0]["check"]["fits"].append("Crusader"))), True)
check("... a creature that does not exist", any("creature" in x for x in bad_events(
    lambda d: _ev(d, 6)["answers"][0]["miss"].append({"do": "join", "name": "Dragon"}))), True)
check("... a class or ally kind that fits under three events (the Bear out of the cart)", bad_events(
    lambda d: _ev(d, 0)["answers"][0]["check"]["fits"].remove("Bear")), ["Bear fits 2 events (three at least)"])
_fits = {}
for _e in M.EVENT_DATA["events"]:
    for _f in {f for a in _e["answers"] for f in a.get("check", {}).get("fits", [])} - {"any"}:
        _fits[_f] = _fits.get(_f, 0) + 1
check("each of the six classes and the three ally kinds fits three events or more (the Climber's 'any' not counted)",
      {n: _fits.get(n, 0) >= 3 for n in ("Tank", "Warrior", "Mage", "Healer", "Ranger", "Skald", "Bear", "Wolf", "Owl")},
      {n: True for n in ("Tank", "Warrior", "Mage", "Healer", "Ranger", "Skald", "Bear", "Wolf", "Owl")})
# the check's reading: the spec's own odds (a check passes on a hit or a crit)
for dc, one, two in ((12, 70.0, 91.0), (15, 55.0, 79.75), (18, 40.0, 64.0)):
    c1, c2 = M.check_chances(dc - 5, False, False), M.check_chances(dc - 5, True, False)
    check("DC %d passes %.2f%% on one die and %.2f%% on two (the spec's table)" % (dc, one, two),
          (round(100 * (c1[0] + c1[1]), 6), round(100 * (c2[0] + c2[1]), 6)), (one, two))
_c = M.check_chances(10, False, True)
check("the help die: need 10 on one die with a d4 passes when the die shows 9, 8, 7 or 6 or more: 13.5 in 20",
      round(_c[0] + _c[1], 9), 0.675)
_c = M.check_chances(7, False, False)
check("one die, DC 12: crit 5% (a 20), hit 65% (7 to 19), graze 20% (short by 4 or less: 3 to 6), miss 10% (1, 2)",
      tuple(round(100 * x, 6) for x in _c), (5.0, 65.0, 20.0, 10.0))
_c = M.check_chances(7, False, False, 18)
check("... a crit face of 18: crit 15%", round(100 * _c[0], 6), 15.0)
_o = M.opposed_chances(False, False)
check("an opposed roll: our face meets theirs (a natural 1 always misses): 209 of 400 pass",
      round(400 * (_o[0] + _o[1]), 6), 209.0)
check("each degree read off the die: a 20 crits, the need hits, short by 4 grazes, short by 5 misses, a 1 misses",
      [M.check_degree((f,), 0, 7, 20, False)[0] for f in (20, 7, 3, 2, 1)], [CRIT, HIT, GRAZE, MISS, MISS])
check("... two dice keep the higher; the help die is added to the face, not to the die (a 19 with a d4 is no crit)",
      (M.check_degree((2, 9), 0, 7, 20, False)[0], M.check_degree((19,), 4, 7, 20, False)[0],
       M.check_degree((1,), 4, 2, 20, False)[0]), (HIT, HIT, MISS))
check("a flip lifts a graze or a miss: a 5 short by 2 turns to a 16 (a hit); a hit is not flipped for a crit",
      (M.check_degree((5,), 0, 7, 20, True), M.check_degree((7,), 0, 7, 20, True), M.check_degree((5,), 0, 7, 20, False)),
      ((HIT, 0), (HIT, None), (GRAZE, None)))
check("... of two dice, the one whose flip lifts most (a 3 and a 2: the 2's flip is a 19, the 3's an 18; crit face 19)",
      M.check_degree((3, 2), 0, 14, 19, True), (CRIT, 1))


def ev_party(kind="coop", food=1, pots=0, dice=3, gold=100):
    D.update(GOLD=1, DOORS=2, EVENTS=1, CARDS=1)
    party = M.make_party(kind, 1)
    st = dict(potions=pots, food=food, bought=0, cards={}, dice=dice, breathed=False)
    st.update(M.econ_state(party))
    st.update(M.ev_state())
    M.give(st, gold)
    for p in party:
        p.hp = p.max_hp // 2
        p.flips = 0
    return party, st


def ev_off():
    D.update(GOLD=0, DOORS=1, EVENTS=0, CARDS=0)


def u20(face):
    return (face - 1) / 20.0 + 0.001


def faces_for(e, a, deg, r, party):
    """Loaded units that give the degree: a 20, the need, one short, a 1 (an opposed roll's other side shows 10)."""
    c = a["check"]
    need = 10 if c.get("opposed") else c["dc"] - 5
    f = {"crit": 20, "hit": need, "graze": need - 1, "miss": 1}[deg]
    units = ([u20(10)] if c.get("opposed") else []) + [u20(f)]
    if M.ev_fits(party[r], c.get("fits", [])):
        units.append(u20(f))
    return units


def observe(party, st, before):
    nx = st["evnext"] or dict(ambush=0, elite=0, join=[], start=[])
    return dict(gold=M.purse(st) - before["gold"], food=st["food"] - before["food"], pots=st["potions"] - before["pots"],
                dice=st["dice"] - before["dice"], hp=[p.hp - h for p, h in zip(party, before["hp"])],
                flips=[p.flips for p in party], ambush=nx["ambush"], elite=nx["elite"], join=nx["join"],
                start=sorted(nx["start"]), doors=st["evdoors"], price=st["evprice"], more=dict(st["evmore"]),
                rerolls=dict(st["rerolls"]), breathed=st["breathed"])


def play(eid, aid, deg=None, r=1, h=None, **kw):
    party, st = ev_party(**kw)
    e = M.EVENT[eid]
    a = [x for x in e["answers"] if x["id"] == aid][0]
    before = dict(gold=M.purse(st), food=st["food"], pots=st["potions"], dice=st["dice"], hp=[p.hp for p in party])
    lr = Loaded(units=faces_for(e, a, deg, r, party) + ([0.0] if h is not None else [])) if deg else Loaded()
    rec = M.ev_play(e, a, r, h, party, st, lr, dict(food=0))
    out = observe(party, st, before)
    out["deg"] = rec["deg"]
    ev_off()
    return out


# the expected changes, written out by hand from the event table (the roller is seat 1, the Warrior, unless named:
# for a check he fits, a check whose fits name the Warrior is rolled by seat 2, the Mage). Coop, every member at half
# health, 100 gold (25 a hero), 1 food, no potion, the Dungeon holding 3 dice, no flips.
NONE = dict(gold=0, food=0, pots=0, dice=0, hp=[0] * 4, flips=[0] * 4, ambush=0, elite=0, join=[], start=[], doors=0,
            price=0.0, more={}, rerolls={}, breathed=False)


def want(**kw):
    out = dict(NONE)
    out.update(kw)
    return out


MAXHP = [p.max_hp for p in M.make_party("coop", 1)]


def pts(share, mx):
    """A share of health as the points the model moves: int(share x most + 0.5), healed or hurt."""
    return 0 if not share else (1 if share > 0 else -1) * int(abs(share) * mx + 0.5)


def hp_of(roller=0.0, each=0.0, seat=1):
    return [pts(each, mx) + (pts(roller, mx) if i == seat else 0) for i, mx in enumerate(MAXHP)]


ROLLER = dict(cart=2, toll=2, forge=2, bones=1, hermit=1, tunnel=1, den=1, spring=1, runaway=1, pot=1, keeper=1,
              climber=1, shrine=1, owl=1, dicers=1)
TABLE = {
    ("cart", "heave"): dict(crit=want(gold=30, pots=1), hit=want(gold=30), graze=want(gold=30, hp=hp_of(-0.1, seat=2)),
                            miss=want(hp=hp_of(-0.15, seat=2))),
    ("toll", "bluff"): dict(crit=want(gold=10), hit=want(), graze=want(dice=1), miss=want(gold=-25)),
    ("shrine", "kneel"): dict(crit=want(hp=hp_of(each=0.3), flips=[1, 1, 1, 1]), hit=want(hp=hp_of(each=0.2)),
                              graze=want(hp=hp_of(each=0.2), start=[("mana", 1, -0.5)]), miss=want(start=[("mana", 1, -0.5)])),
    ("dicers", "stake"): dict(crit=want(gold=60), hit=want(gold=40), graze=want(), miss=want(gold=-20)),
    ("owl", "free"): dict(crit=want(doors=3), hit=want(doors=2), graze=want(doors=1, hp=hp_of(-0.1)), miss=want(ambush=1)),
    ("forge", "whet"): dict(crit=want(start=sorted(("edge", s, None) for s in range(4)), hp=hp_of(each=0.1)),
                            hit=want(start=sorted(("edge", s, None) for s in range(4))), graze=want(start=[("edge", 2, None)]),
                            miss=want(start=[("status", 2, "stagger")])),
    ("bones", "search"): dict(crit=want(food=2), hit=want(food=1), graze=want(food=1, join=["Zombie"]),
                              miss=want(join=["Zombie", "Ghoul"])),
    ("hermit", "listen"): dict(crit=want(more={0: 1, 1: 1, 2: 1, 3: 1}), hit=want(rerolls={0: 1, 1: 1, 2: 1, 3: 1}),
                               graze=want(rerolls={0: 1, 1: 1, 2: 1, 3: 1}, start=sorted(("mana", s, -0.15) for s in range(4))),
                               miss=want(start=sorted(("mana", s, -0.25) for s in range(4)))),
    ("tunnel", "dig"): dict(crit=want(food=1), hit=want(), graze=want(hp=hp_of(each=-0.1)), miss=want(breathed=True, dice=1)),
    ("den", "slip"): dict(crit=want(food=1), hit=want(), graze=want(join=["Wolf"]), miss=want(elite=1, join=["Wolf", "Wolf"])),
    ("spring", "bottle"): dict(crit=want(pots=2), hit=want(pots=1), graze=want(pots=1, hp=hp_of(-0.1)),
                               miss=want(start=[("status", 1, "chill")])),
    ("runaway", "bargain"): dict(crit=want(price=0.5, food=1), hit=want(price=0.5), graze=want(price=0.25, dice=1),
                                 miss=want(ambush=1)),
    ("pot", "taste"): dict(crit=want(flips=[2, 2, 2, 2]), hit=want(flips=[1, 1, 1, 1]),
                           graze=want(flips=[0, 1, 0, 0], start=[("status", 1, "chill")]),
                           miss=want(start=sorted(("status", s, "chill") for s in range(4)))),
    ("keeper", "dice"): dict(crit=want(dice=-3), hit=want(dice=-2), graze=want(dice=-1, food=-1), miss=want(dice=1)),
    ("climber", "search"): dict(crit=want(gold=40), hit=want(gold=25), graze=want(gold=25, join=["Ghoul"]),
                                miss=want(join=["Ghoul"], ambush=1)),
}
for (eid, aid), outs in TABLE.items():
    for deg in DEG_NAMES:
        got = play(eid, aid, deg, r=ROLLER[eid])
        check("event %s, %s on a %s: what the table says" % (M.EVENT[eid]["name"], aid, deg),
              (got.pop("deg"), got), (deg, outs[deg]))
SURE = {("cart", "leave"): want(), ("toll", "pay"): want(gold=-15), ("shrine", "pass"): want(), ("dicers", "walk"): want(),
        ("owl", "leave"): want(), ("forge", "rest"): want(hp=hp_of(each=0.1)), ("bones", "burn"): want(),
        ("hermit", "go"): want(), ("tunnel", "round"): want(breathed=True),
        ("den", "wake"): want(join=["Wolf", "Wolf"], food=1), ("spring", "drink"): want(hp=hp_of(each=0.3)),
        ("runaway", "drive"): want(), ("pot", "tip"): want(), ("keeper", "feed"): want(food=-1, dice=-1),
        ("keeper", "walk"): want(), ("climber", "bury"): want(flips=[1, 1, 1, 1])}
for (eid, aid), w in SURE.items():
    got = play(eid, aid)
    check("event %s, the answer with no roll (%s): what the table says" % (M.EVENT[eid]["name"], aid),
          (got.pop("deg"), got), (None, w))
check("every answer of every event is checked", sorted(set(TABLE) | set(SURE)),
      sorted((e["id"], a["id"]) for e in M.EVENT_DATA["events"] for a in e["answers"]))
# the rope toll's miss with an empty purse: the ambush
got = play("toll", "bluff", "miss", r=2, gold=20)
check("the Rope Toll's miss with under 25 gold: no gold taken, an ambush next", (got["gold"], got["ambush"]), (0, 1))
# the helper: its die is added (it lifts a graze to a hit), and it shares a roller's cost on a graze or a miss
got = play("cart", "heave", "graze", r=2, h=3)
check("a helper's d4 is added to the face: the cart's graze (one short) is a hit with a 1 on the help die",
      got["deg"], "hit")
party, st = ev_party()
lr = Loaded(units=[u20(1), 0.0])
M.ev_play(M.EVENT["cart"], M.EVENT["cart"]["answers"][0], 2, 3, party, st, lr, dict(food=0))
check("... a miss's cost on the roller lands on the helper too (each -15%)",
      [p.hp - p.max_hp // 2 for p in party], [0, 0, pts(-0.15, MAXHP[2]), pts(-0.15, MAXHP[3])])
ev_off()
party, st = ev_party()
M.ev_play(M.EVENT["shrine"], M.EVENT["shrine"]["answers"][0], 1, 3, party, st, Loaded(units=[u20(1), 0.0]), dict(food=0))
check("... a mana cost too, and the roller's gains are not shared", sorted(st["evnext"]["start"]),
      [("mana", 1, -0.5), ("mana", 3, -0.5)])
ev_off()
party, st = ev_party()
M.ev_play(M.EVENT["pot"], M.EVENT["pot"]["answers"][0], 1, 3, party, st, Loaded(units=[u20(8), 0.0]), dict(food=0))
check("... the Witch's Pot's graze: the roller's flip is his alone, the Chill is shared",
      ([p.flips for p in party], sorted(st["evnext"]["start"])), ([0, 1, 0, 0], [("status", 1, "chill"), ("status", 3, "chill")]))
ev_off()
# the draws in order: an opposed roll draws theirs first; a fit draws two; the help die last
party, st = ev_party()
lr = Loaded(units=[u20(12), u20(11), 0.5])
rec = M.ev_play(M.EVENT["dicers"], M.EVENT["dicers"]["answers"][0], 1, 3, party, st, lr, dict(food=0))
check("an opposed roll: their d20 (12), the roller's (11), the help die (a 3): 14 meets 12, a hit", (rec["deg"], lr.units), ("hit", []))
ev_off()
party, st = ev_party()
notes = []
M.NOTE = notes.append
lr = Loaded(units=[u20(4), u20(12), 0.99])
rec = M.ev_play(M.EVENT["cart"], M.EVENT["cart"]["answers"][0], 0, 1, party, st, lr, dict(food=0))
M.NOTE = None
check("a roller who fits rolls two d20 and keeps the higher, then the helper's die: the note says so",
      (rec["deg"], notes), ("hit", ["  the road: The Sunken Cart; Heave: Tank rolls 4/12 +4 (Warrior helps) against DC 12: hit -> +30 gold"]))
ev_off()
# a flip on the event's die
party, st = ev_party()
party[1].flips = 2
rec = M.ev_play(M.EVENT["spring"], M.EVENT["spring"]["answers"][1], 1, None, party, st, Loaded(units=[u20(6)]), dict(food=0))
check("a flip: the Warrior's 6 (short of DC 13 by 2, a graze) turned to a 15, a hit; one flip spent",
      (rec["deg"], rec["flipped"], party[1].flips, st["potions"]), ("hit", True, 1, 1))
ev_off()
# the road: the event's draw, no repeat in a run, the recent weight
party, st = ev_party()
tl = dict(food=0)
lr = Loaded(picks=[0])
M.road(party, st, lr, tl, recent={"toll", "owl"})
check("the road's draw: one pick among the fifteen, 0.25 for each met in the run before, 1 for the rest",
      lr.seen[0], [M.D["EV_RECENT"] if e["id"] in ("toll", "owl") else 1.0 for e in M.EVENT_DATA["events"]])
lr = Loaded(picks=[0] * 20, units=[0.5] * 60)
for _ in range(16):
    M.road(party, st, lr, tl)
check("no event twice in a run: the next draws leave out those met, and a sixteenth road is empty",
      ([len(w) for w in lr.seen], len(tl["events"]), len({x["id"] for x in tl["events"]})), (list(range(14, 0, -1)), 15, 15))
ev_off()
# the simulated player's answer: the roll's worth against the sure answer's
party, st = ev_party()
for p in party:
    p.hp = p.max_hp
w = [M.ev_plan(a, party, st)[0] for a in M.EVENT["spring"]["answers"]]
check("at full health the Rock Spring's drink is worth nothing and the bottle more", (w[0], w[1] > 0), (0.0, True))
for p in party:
    p.hp = p.max_hp // 3
w = [M.ev_plan(a, party, st)[0] for a in M.EVENT["spring"]["answers"]]
check("... at a third of its health the drink is worth more than the bottle", w[0] > w[1], True)
r_, h_ = M.ev_plan(M.EVENT["bones"]["answers"][0], party, st)[1:]
check("the roller: a member who fits (the Healer, for the Bone Heap)", party[r_].name, "Healer")
check("... with nobody who fits, the best crit face, then the lower seat",
      M.ev_roller(party, ["Owl"]), min(range(4), key=lambda s: (M.crit_from(party[s]), s)))
party[0].hp = party[0].max_hp
check("the helper: the healthiest other standing member", M.ev_helper(party, 3), 0)
party[0].hp = 0
check("... a fallen member neither rolls nor helps", (M.ev_helper(party, 3) != 0, M.ev_roller(party, ["Tank"]) != 0), (True, True))
ev_off()
# a fight after an event: what it left is played there, then gone
party, st = ev_party()
lr = Loaded()
M.ev_word({"do": "join", "name": "Wolf"}, party, st, 1, None, dict(food=0))
M.ev_word({"do": "status", "s": "chill", "who": "each"}, party, st, 1, None, dict(food=0))
M.ev_word({"do": "edge", "who": "roller"}, party, st, 1, None, dict(food=0))
M.ev_word({"do": "mana", "share": 0.5, "who": "roller"}, party, st, 1, None, dict(food=0))
_start = st["evnext"]["start"]
for p in party:
    p.reset()
M.ev_start(party, _start)
check("the next fight's start: each member Chilled for EV_STATUS_TURNS, the roller's two dice (Anthem's flag), his mana",
      ([p.chill for p in party], [p.anthem for p in party], round(party[1].mana / party[1].max_mana, 6)),
      ([2, 2, 2, 2], [False, True, False, False], round(M.K["START_MANA"] + 0.5, 6)))
ev_off()
# a deal with a door more; the trader's cut; the fourth card
party, st = ev_party()
st["evdoors"] = 1
_d = M.deal_doors(dict(stage=1), st, M.Rng(5))
check("a door more: the deal after shows three at a stage that shows two, and the word is spent", (len(_d), st["evdoors"]), (3, 0))
st["evprice"] = 0.5
_g0 = M.purse(st)
st["food"] = 0
M.trader(party, st, "camp")
check("the trader's cut: half price (a food 20, potions 13 each, rounded) for one visit",
      (_g0 - M.purse(st), st["evprice"]), (20 + 13 * 3, 0.0))
ev_off()
D["CARDS"] = 1
_tk = M.hero("Tank", 4)
_s4 = dict(cards={0: {}}, knotwait={0: 0}, rerolls={}, ledger=dict(used=0), potions=0, evmore={0: 1})
M.offer_cards(_tk, 0, 4, _s4, M.Rng(11))
_s5 = dict(cards={0: {}}, knotwait={0: 0}, rerolls={}, ledger=dict(used=0), potions=0)
M.offer_cards(_tk, 0, 4, _s5, M.Rng(11))
check("a fourth card: the offer shows one more than UP_OFFER, once", (len(_s4["offers"][0][3]), len(_s5["offers"][0][3]),
      _s4["evmore"][0]), (4, 3, 0))
D["CARDS"] = 0
# whole runs: EVENTS=0 deals no road; EVENTS=1 meets events, never one twice, and a road passes its stage
r5, s5, n5 = stub_run("coop", {"GOLD": 1, "DOORS": 2})
check("EVENTS=0: no road, no event", (r5["tally"]["road"], "events" in r5["tally"], "evnext" in r5["state"]), (0, False, False))
_met, _n = [], 0
for seed in range(1, 9):
    r6, s6, n6 = stub_run("coop", {"GOLD": 1, "DOORS": 2, "EVENTS": 1, "CARDS": 1}, seed)
    ids = [x["id"] for x in r6["tally"].get("events", [])]
    _n += len(ids)
    _met.append((len(ids) == len(set(ids)), len(ids) == r6["tally"]["road"], len(s6) == 27 - sum(r6["tally"][k] for k in M.ROOMS)))
check("EVENTS=1, eight whole runs: no event twice, one event a road taken, a road is no fight", _met, [(True, True, True)] * 8)
check("... and the runs met events (%d in eight)" % _n, _n > 8, True)

# ---- the big ones are over sooner (Dec 23): the two of them on day 2 of land 1 (level 3), as play082 made them and as play does. By hand: the Brute
# has 18 + 2 x 3 points, 11 of them Vitality: 30 + 6 x 11 = 96 health, the Chieftain 8: 78; and the most health at which it acts twice a round (0: never)
_BIG = """
import sys
sys.path.insert(0, ".")
import rules_d20 as M
M.setting("SET", sys.argv[1])
st, out = dict(kind="mini", act=1, stage=5, level=3), []
for name, kind in (("Aberrant Brute", "MINIBOSS"), ("Trork Chieftain", "BOSS")):
    u = M.foe(name, st, 1, M.D[kind])
    most = 0
    for hp in range(1, u.max_hp + 1):
        u.hp = hp
        most = hp if u.acts() == 2 else most
    out.append((u.max_hp, most, bool(M.D["OMEN"]), int(M.D["BLOAT"])))
print(out)
"""
_big = lambda name: eval(subprocess.run([sys.executable, "-c", _BIG, name], cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                        capture_output=True, text=True, check=True).stdout)
check("play082: the Brute 96 x 2.25, never twice, bursts at three; the Chieftain 78 x 3.6, twice from half", _big("play082"),
      [(216, 0, True, 3), (281, 140, True, 3)])
check("play: the Brute 96 x 1.1, twice from two thirds, bursts at two; the Chieftain 78 x 2.65, twice from two thirds", _big("play"),
      [(106, 70, True, 2), (207, 138, True, 2)])
check("the lands' big ones take play's numbers (SET=foes), but their Chieftain turns at half, as his text says; and the last one standing counts double",
      ([M.SETS["foes"][k] for k in ("MINIBOSS.hp", "MINIBOSS.enrage", "BOSS.hp", "BOSS.enrage", "BLOAT")], M.F.T["Trork Chieftain"]["enrage"],
       M.SETS["foes"]["LAST"], M.D["LAST"]), ([1.1, 0.667, 2.65, 0.667, 2], 0.5, 2.0, 1.0))

# ---- the earlier states still play the same under their named sets
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for name in ("core", "slice1", "slice2", "slice3", "slice4"):
    out = subprocess.run([sys.executable, "rules_d20.py", "trace", "1", "SET=" + name], cwd=here, capture_output=True, text=True).stdout
    check("SET=%s plays its trace" % name, out, open(os.path.join(here, "results", "d20", name, "trace_001.txt")).read())

# ---- the Warrior's Onrush is declared before his first action (Angel, Dec 11; in the model since Dec 12)
lines = subprocess.run([sys.executable, "rules_d20.py", "trace", "1"], cwd=here, capture_output=True, text=True).stdout.splitlines()
at = [i for i, line in enumerate(lines) if line == "  Warrior: Onrush"]
check("the first boss fight has Onrushes", len(at) > 0, True)
check("each is declared before his first action, and two of his actions follow",
      all(lines[i + 1].startswith("  Warrior ") for i in at) and all(
          sum(1 for x in lines[i + 1:i + 6] if x.startswith("  Warrior ") and ": " in x and "Payback" not in x) >= 2 for i in at[:-1]), True)
# ---- growth's second version (GROWTH=2): its own hand-worked checks on loaded dice, every form and card of its content
out = subprocess.run([sys.executable, os.path.join("tools", "check_growth_d20.py")], cwd=here, capture_output=True, text=True)
print(out.stdout.rstrip() or out.stderr[-2000:])
check("growth's own checks (tools/check_growth_d20.py)", out.returncode, 0)
# ---- the journey (ROAD=2): its content, its run logs on file, growth on it, whole journeys
out = subprocess.run([sys.executable, os.path.join("tools", "check_road_d20.py")], cwd=here, capture_output=True, text=True)
print(out.stdout.rstrip()[-2000:] or out.stderr[-2000:])
check("the journey's own checks (tools/check_road_d20.py)", out.returncode, 0)
# ---- what a player reads (words.json, by hand) says the numbers of the content
out = subprocess.run([sys.executable, os.path.join("tools", "check_words.py")], cwd=here, capture_output=True, text=True)
print(out.stdout.rstrip()[-2000:] or out.stderr[-2000:])
check("the texts hold the rules' numbers (tools/check_words.py)", out.returncode, 0)
# ---- the enemies of three lands (FOES=2): every trick and its answer on laid-out dice, every room played whole
out = subprocess.run([sys.executable, os.path.join("tools", "check_foes_d20.py")], cwd=here, capture_output=True, text=True)
print("enemies: " + (out.stdout.rstrip() or out.stderr[-2000:]))
check("the enemies' own checks (tools/check_foes_d20.py)", out.returncode, 0)
out = subprocess.run([sys.executable, os.path.join("tools", "foes_scenes_d20.py"), "--check"], cwd=here, capture_output=True, text=True)
check("the enemies' scenes on file, which the Java twin plays, are the model's (tools/foes_scenes_d20.py)", out.returncode, 0)
out = subprocess.run([sys.executable, os.path.join("tools", "foes_runs_d20.py"), "--check"], cwd=here, capture_output=True, text=True)
check("so are the whole runs and journeys through the lands (tools/foes_runs_d20.py)", out.returncode, 0)
print("%d checks pass, %d fail" % tuple(ok))
sys.exit(1 if ok[1] else 0)
