"""Checks on the d20 model's own arithmetic: the odds its simulated player reads, against the design doc's table
and against rolls counted one by one; the ranks; what a roll lands.   python3 tools/check_d20.py   (from rules/)"""
import sys, os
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
    pc, ph, pg, pm, pr = chances(armour - D["BONUS"], None, 0, 0, False)
    for name, p, w in zip(("crit", "hit", "graze", "miss"), (pc, ph, pg, pm), want):
        check("Armour %d %s" % (armour, name), round(100 * p, 6), float(w), 1e-6)
pc, ph, pg, pm, pr = chances(9, None, 1, 0, False)
check("two dice, higher: crit", round(100 * pc, 2), 9.75, 1e-6)
check("two dice, higher: hit", round(100 * ph, 2), 74.25, 1e-6)
check("two dice, higher: graze", round(100 * pg, 2), 12.0, 1e-6)
check("two dice, higher: miss", round(100 * pm, 2), 4.0, 1e-6)
pc, ph, pg, pm, pr = chances(9, None, -1, 0, False)
check("two dice, lower: crit", round(100 * pc, 2), 0.25, 1e-6)
check("two dice, lower: hit", round(100 * ph, 2), 35.75, 1e-6)
check("two dice, lower: graze", round(100 * pg, 2), 28.0, 1e-6)
check("two dice, lower: miss", round(100 * pm, 2), 36.0, 1e-6)
pc, ph, pg, pm, pr = chances(9, None, 0, 0, True)
check("a spell: crit", round(100 * pc, 2), 5.0, 1e-6)
check("a spell: hit", round(100 * ph, 2), 55.0, 1e-6)
check("a spell: graze", round(100 * pg, 2), 40.0, 1e-6)
check("a spell: miss", pm, 0.0)

# every table adds up; a rider never lands more often than its blow; small dice move the odds the right way
for need in range(2, 16):
    for mode in (-1, 0, 1):
        for small in (0, 1, -1, 2):
            for spell in (False, True):
                c = chances(need, None if spell else need + 1, mode, small, spell)
                check("sum %s" % ((need, mode, small, spell),), round(sum(c[:4]), 9), 1.0, 1e-9)
                check("rider under hit", c[4] <= c[0] + c[1] + 1e-12, True)
    a, b, c = chances(need, None, 0, -1, False), chances(need, None, 0, 0, False), chances(need, None, 0, 1, False)
    check("a d4 off hits less", a[0] + a[1] <= b[0] + b[1] <= c[0] + c[1], True)
    lo, mid, hi = chances(need, None, -1, 0, False), chances(need, None, 0, 0, False), chances(need, None, 1, 0, False)
    check("the lower of two hits less", lo[0] + lo[1] <= mid[0] + mid[1] <= hi[0] + hi[1], True)

# the odds against rolls made with the model's own dice
rng = M.Rng(5)
n = 200000
for need, mode, small, spell, rneed in ((9, 0, 0, False, 9), (11, -1, 0, False, 8), (9, 0, -1, True, None), (6, 0, 1, False, 11),
                                        (10, -1, 2, False, 9)):
    got = [0, 0, 0, 0, 0]
    for _ in range(n):
        dice = [M.d20(rng)] + ([M.d20(rng)] if mode else [])
        kept = dice[0] if not mode else max(dice) if mode > 0 else min(dice)
        face = kept + {0: 0, 1: M.d4(rng), -1: -M.d4(rng)}.get(small, None) if small != 2 else kept - M.d4(rng) + M.d4(rng)
        deg = degree(kept, face, need, spell)
        got[deg] += 1
        if deg >= HIT and rneed is not None and (deg == CRIT or face >= rneed):
            got[4] += 1
    c = chances(need, rneed, mode, small, spell)
    for i, want in ((CRIT, c[0]), (HIT, c[1]), (GRAZE, c[2]), (MISS, c[3]), (4, c[4])):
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
print("%d checks pass, %d fail" % tuple(ok))
sys.exit(1 if ok[1] else 0)
