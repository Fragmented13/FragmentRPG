"""Nell's yard: sand between fences, dummies and targets, a rack, benches to watch from, and beside it the ring (home.ring). It has no roof: one knows it by its flags.
It stands from the first day.

1  a fence, two dummies, a target, a rack
2  a gate of trunks with horns over it, a cage, three targets, a post in every corner with a pennant
"""
from homekit import EAST, NORTH, SOUTH, WEST, cell, pick

LONG, DEEPER = 5, 4
SAND = [('Soil_Sand', 8), ('Soil_Gravel_Sand', 3), ('Soil_Dirt', 1)]
DUMMY, TARGET, RAIL = 'Tinkering_Target_Dummy', 'Deco_Target', 'Wood_Softwood_Fence'
X0, X1, Z0, Z1 = -6, 4, -9, -1                    # its sand; the front is open where the way comes, the back where the ring begins


def yard(b, level):
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            b.put(x, 0, z, pick(SAND, cell(11, *b.to(x, 0, z))))
    b.apron(-3, 0, 3, 2, [('Soil_Pathway', 5), ('Soil_Sand', 3)], .6)
    b.put(1, 1, 1, DUMMY, SOUTH)                                              # the one that stands for the whole yard: F at him
    b.touches(1.5, 1.6, 1.5, 2.1, up=.5)
    b.keeps(-.2, 1, .8, 1.5, 1.5, 'drill')
    fences(b, 'Wood_Hardwood_Fence' if level > 1 else RAIL)
    [None, plain, gated, gated][max(1, level)](b)


def fences(b, name):
    """Along both sides, round the corners, and open for three blocks in front and behind."""
    b.fence([(-2, Z1)] + [(x, Z1) for x in range(-3, X0, -1)] + [(X0, z) for z in range(Z1, Z0 - 1, -1)] + [(x, Z0) for x in range(X0 + 1, -2)], name)
    b.fence([(2, Z1), (3, Z1)] + [(X1, z) for z in range(Z1, Z0 - 1, -1)] + [(x, Z0) for x in (3, 2)], name)


def plain(b):
    b.put(-4, 1, -7, DUMMY, SOUTH)
    b.put(-1, 1, -7, DUMMY, SOUTH)
    b.put(2, 1, -8, TARGET, SOUTH)
    b.put(3, 1, -4, 'Furniture_Tavern_Barrel')
    b.put(3, 1, -5, 'Deco_Iron_Stack')
    b.put(-5, 1, -3, 'Furniture_Tavern_Bench', EAST)
    b.put(-5, 1, -6, 'Plant_Hay_Bundle')
    b.pole(X0, 1, 0, 5, ('Orange', 'Orange', 'White'))
    b.pole(X1, 1, 0, 5, ('Orange', 'Orange', 'White'))
    b.uses('hit', -3.5, 1, -4.9, -3.5, -9)
    b.uses('hit', -.5, 1, -4.9, -.5, -9)
    b.uses('perch', -4.5, 1, -2.5, 2, -4)
    b.goal('yard', -.5, 1, -4.5)


def gated(b):
    # the gate: two trunks, a beam, the horns of something that did not get away, two shields
    for x in (-2, 2):
        b.post(x, 1, Z1, 5, 'Wood_Oak_Trunk')
        b.put(x, 6, Z1, 'Deco_Bone_Skulls_Feran')
    b.box(-3, 5, Z1, 3, 5, Z1, 'Wood_Oak_Trunk', LONG)
    b.put(0, 6, Z1, 'Furniture_Feran_Torch')
    b.put(0, 4, Z1, 'Fragment_Rpg_Sign_Train', SOUTH)
    for k, x in enumerate((-5, -3, -1)):
        b.put(x, 1, -8, DUMMY, SOUTH)
    for x in (1, 3):
        b.put(x, 1, -8, TARGET, SOUTH)
    b.put(3, 1, -4, 'Bench_Armory', WEST)
    b.put(-4, 1, -3, 'Deco_Trork_Cage')                                       # for whoever is met here again; it stands open
    b.put(3, 1, -6, 'Furniture_Tavern_Barrel')
    b.put(-5, 1, -5, 'Plant_Hay_Bundle')
    b.put(1, 1, -2, 'Furniture_Tavern_Bench', NORTH)
    for x, z in ((X0, Z1), (X1, Z1), (X0, Z0), (X1, Z0)):                     # a pennant at every corner
        b.cut(x, 1, z, x, 1, z)
        b.pole(x, 1, z, 7, ('Orange', 'Orange', 'White'))
    for x in (-3, 3):
        b.put(x, 1, 0, 'Rock_Stone_Cobble_Wall')
        b.put(x, 2, 0, 'Furniture_Village_Brazier')
    b.uses('hit', -4.5, 1, -5.9, -4.5, -9)
    b.uses('hit', -.5, 1, -5.9, -.5, -9)
    b.uses('shoot', 1.5, 1, -3.4, 1.5, -9)
    b.uses('perch', 1, 1, -1.5, 0, -8)
    b.goal('yard', -1.5, 1, -4.5)
