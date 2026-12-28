"""Linnet's stillroom: glass and copper, herbs that hang to dry, a green light, beds of flowers down to the pond.

1  a copper still under a green cloth, a line of herbs, two beds
2  a house of glass on a foot of stone with a roof gone green, the still in its middle, five beds
3  the dome has grown a tower of glass three rings high with green light in it, a gallery full of herbs goes round inside, and two small glasshouses stand at its sides
"""
from homekit import EAST, NORTH, SOUTH, WEST, cell, pick

LONG, DEEPER = 5, 4
GREEN, CLOTH = 'Metal_Zinc_Roof', 'Cloth_Roof_Green'
FOOT = [('Rock_Stone_Brick', 5), ('Rock_Stone_Brick_Mossy', 3)]
GRAVEL = [('Soil_Gravel_Mossy', 4), ('Soil_Pathway', 5), ('Rock_Stone_Cobble_Mossy', 1)]
HERBS = [('Plant_Crop_Health1', 'Plant_Crop_Health2'), ('Plant_Crop_Mana1', 'Plant_Crop_Mana2'), ('Plant_Crop_Stamina1', 'Plant_Crop_Stamina2'), ('Plant_Flower_Tall_Violet', 'Plant_Lavender_Stage_0'), ('Plant_Flower_Common_White2', 'Plant_Flower_Common_Yellow2')]
STILL, BOWL, GLOW = 'Bench_Alchemy', 'Alchemy_Cauldron', 'Furniture_Royal_Magic_Potion_Glow'
STEAM = 'Fragment_Rpg_Smoke'


def still(b, level):
    from home_base import drawing, plot
    if level == 0:
        plot(b, -4, -8, 4, -1, [(2, -4)])
        b.box(-2, 1, -6, -1, 1, -5, 'Rock_Stone_Brick')
        b.put(-3, 1, -3, BOWL)
        bed(b, -5, -7, 3, 1)
        drawing(b, -3, 1)
        b.keeps(-1, 1, .6, -3, 6, 'pick')
        return
    b.apron(-5, 0, -1, 2, GRAVEL, .7)
    b.put(-3, 1, 1, STILL)                                                    # two cells wide, x and x - 1; the pond lies before the other half of the front
    b.touches(-3, 1.3, 1.5, 2.1)
    b.keeps(-3, 1, .35, -3, 6, 'brew')
    [None, bench, glass, palm][level](b)


def bed(b, x, z, long, kind, along=DEEPER):
    """A raised bed one wide, its earth dark, one kind of herb in it, the larger in the middle."""
    for k in range(long):
        a, c = (x, z + k) if along == DEEPER else (x + k, z)
        b.put(a, 0, c, 'Soil_Dirt_Tilled')
        b.put(a, 1, c, HERBS[kind][1 if 0 < k < long - 1 else 0])


def copper(b, x, z, y1):
    """The great still: a belly of copper, a neck, a pipe that bends over into a bowl."""
    b.put(x, 1, z, 'Metal_Copper_Decorative')
    b.put(x, 2, z, 'Metal_Copper_Smooth')
    b.put(x, 3, z, 'Metal_Copper_Pipe_Large_Mouthpiece')
    for y in range(4, y1 + 1):
        b.put(x, y, z, 'Metal_Copper_Pipe_Large')
    b.put(x + 1, 2, z, 'Metal_Copper_Pipe_Large', LONG)
    b.put(x + 2, 1, z, BOWL)


def bench(b):
    for x in range(-4, 5):
        for z in range(-7, 0):
            if cell(31, x, z) < .8:
                b.put(x, 0, z, pick(GRAVEL, cell(32, x, z)))
    for x in (-4, 4):
        for z in (-5, -1):
            b.post(x, 1, z, 3, 'Wood_Greenwood_Beam')
    for z in (-5, -1):
        b.box(-4, 4, z, 4, 4, z, 'Wood_Greenwood_Beam', LONG)
    b.gable(-4, 4, -5, -1, 4, CLOTH)
    copper(b, -2, -4, 3)
    b.put(2, 1, -4, 'Furniture_Village_Counter')
    for k, n in enumerate(('Potion_Health_Large', 'Potion_Mana_Large')):
        b.put(1 + k, 2, -4, n)
    b.box(-3, 4, -3, 3, 4, -3, 'Deco_Rope', LONG)                             # the line, and what dries on it
    for k, x in enumerate((-3, -1, 1, 3)):
        b.put(x, 3, -3, 'Plant_Vine_Green_Hanging' if k % 2 else 'Plant_Vine_Red_Hanging')
    b.put(2, 3, -3, GLOW + '_Ceiling')
    b.put(3, 1, -2, 'Halloween_Basket_Straw')
    b.put(3, 1, -4, 'Furniture_Village_Pot')
    bed(b, 5, -6, 5, 0)
    bed(b, -5, -7, 5, 1)
    b.uses('pick', 5.5, 1, .5, 5.5, -3)
    b.goal('still', .5, 1, -2.5)


def tier(b, x0, x1, z0, z1, y, high, cut=1, post='Metal_Copper_Pipe_Large'):
    """Walls of glass between thin posts of copper, their corners cut off, a rail of green metal over them."""
    ring = []
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c = min(x - x0, x1 - x) + min(z - z0, z1 - z)
            if c == cut or c > cut and (x in (x0, x1) or z in (z0, z1)):
                ring.append((x, z, c == cut))
    for x, z, corner in ring:
        for k in range(high):
            b.put(x, y + k, z, post if corner else 'Prototype_Window_Middle', 0 if corner else SOUTH if z == z1 else NORTH if z == z0 else EAST if x == x1 else WEST)
        b.put(x, y + high, z, 'Metal_Zinc_Smooth')
    return ring


def glass(b):
    """A house of glass with a dome in three rings: each a wall of panes under a skirt of green metal, the last a lantern that glows."""
    x0, x1, z0, z1 = -4, 4, -9, -1
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c = min(x - x0, x1 - x) + min(z - z0, z1 - z)
            if c < 1:
                continue
            edge = c == 1 or x in (x0, x1) or z in (z0, z1)
            b.put(x, 0, z, pick(FOOT, cell(33, x, z)) if edge else 'Rock_Stone_Brick_Smooth' if (x + z) % 3 else 'Rock_Aqua_Brick_Smooth')
            if edge:
                b.put(x, 1, z, pick(FOOT, cell(34, x, z)))
    tier(b, x0, x1, z0, z1, 2, 3)
    b.hip(x0, x1, z0, z1, 6, GREEN, stop=2)
    tier(b, -2, 2, -7, -3, 8, 1)
    b.hip(-2, 2, -7, -3, 10, GREEN, stop=2)
    b.box(-1, 11, -6, 1, 11, -4, 'Metal_Zinc_Smooth')
    b.put(0, 12, -5, 'Rock_Crystal_Green_Block')
    b.put(0, 13, -5, GREEN + '_Flat')
    b.put(0, 14, -5, 'Metal_Copper_Pipe_Chimney')
    # the door, where the way comes: at the left of the front
    b.cut(-2, 1, z1, -1, 3, z1)
    for y in (1, 2, 3):
        for x in (-3, 0):
            b.put(x, y, z1, 'Metal_Copper_Pipe_Large')
    b.box(-3, 4, z1, 0, 4, z1, 'Metal_Zinc_Decorative')
    # inside: the still under the dome, its neck up into the light, shelves of bottles, herbs from the beams, green lamps
    copper(b, 0, -5, 6)
    for z in (-7, -3):
        b.box(-3, 5, z, 3, 5, z, 'Wood_Greenwood_Beam', LONG)
        for k, x in enumerate((-3, -1, 1, 3)):
            b.put(x, 4, z, 'Plant_Vine_Green_Hanging' if (k + z) % 2 else 'Plant_Vine_Red_Hanging')
    b.put(2, 4, -3, GLOW + '_Ceiling')
    b.put(-2, 4, -7, GLOW + '_Ceiling')
    for k in range(3):                                                        # what was found stands on the shelves: three to the right, three at the back
        b.put(3, 1, -7 + 2 * k, 'Furniture_Village_Shelf_Full')
        b.show('bottle:%d' % (k + 1), 3.5, 2.3, -6.5 + 2 * k, 0, -6.5 + 2 * k)
        b.put(-1 + k, 1, -8, 'Furniture_Village_Shelf_Full')
        b.show('bottle:%d' % (k + 4), -.5 + k, 2.3, -7.5, -.5 + k, 0)
    b.put(-3, 1, -6, 'Furniture_Village_Pot')
    b.put(-3, 1, -4, 'Halloween_Basket_Straw')
    # the pipe that leaves it for the pond, a chimney of copper behind, and steam
    b.post(3, 1, -10, 8, 'Metal_Copper_Pipe_Large')
    b.put(3, 9, -10, 'Metal_Copper_Pipe_Large_Mouthpiece')
    b.put(3, 10, -10, STEAM)
    b.put(2, 1, 0, 'Metal_Copper_Pipe_Large_Corner')
    # beds along both its sides, and pots by the door
    bed(b, 5, -8, 4, 0)
    bed(b, 6, -8, 4, 2)
    bed(b, 5, -3, 3, 1)
    bed(b, -5, -8, 4, 3)
    bed(b, -5, -3, 2, 4)
    b.put(1, 1, 0, 'Furniture_Feran_Planter')
    b.put(1, 2, 0, 'Plant_Flower_Bushy_White')
    b.put(-4, 4, 0, 'Wood_Greenwood_Beam', DEEPER)
    b.put(-4, 4, -1, 'Wood_Greenwood_Beam', DEEPER)
    b.put(-4, 3, 0, 'Fragment_Rpg_Sign_Brew', EAST)
    b.uses('pick', 4.5, 1, .4, 5.5, -2)
    b.goal('still', -1.5, 1, -3.5)


def palm(b):
    glass(b)
    b.cut(-4, 8, -9, 4, 14, -1)                                               # the roof over the first ring comes off, and higher ones go on
    tier(b, -3, 3, -8, -2, 7, 3)
    b.hip(-3, 3, -8, -2, 11, GREEN, stop=2)
    tier(b, -2, 2, -7, -3, 12, 3)
    b.hip(-2, 2, -7, -3, 16, GREEN, stop=2)
    b.box(-1, 17, -6, 1, 17, -4, 'Metal_Zinc_Smooth')
    for x, z in ((-1, -6), (1, -6), (-1, -4), (1, -4)):
        b.post(x, 18, z, 2, 'Metal_Copper_Pipe_Large')
    b.box(0, 18, -5, 0, 19, -5, 'Rock_Crystal_Green_Block')
    b.hip(-1, 1, -6, -4, 20, GREEN, 1, stop=2)
    b.put(0, 22, -5, GREEN + '_Flat')
    b.put(0, 23, -5, 'Metal_Copper_Pipe_Chimney')
    # inside: a gallery at the height of the second ring, open in the middle for the still's neck and the light, a ladder up to it
    for x in range(-2, 3):
        for z in range(-7, -2):
            if max(abs(x), abs(z + 5)) == 2 and (abs(x), abs(z + 5)) != (2, 2):
                b.put(x, 6, z, 'Wood_Greenwood_Planks')
    for y in range(1, 7):
        b.put(-3, y, -5, 'Furniture_Village_Ladder', EAST)
    for x, z, n in ((2, -5, 'Plant_Flower_Tall_Violet'), (0, -7, 'Plant_Fern'), (0, -3, 'Plant_Flower_Bushy_White')):
        b.put(x, 7, z, 'Furniture_Feran_Planter')
        b.put(x, 8, z, n)
    for x, z in ((-1, -7), (1, -3)):
        b.put(x, 5, z, GLOW + '_Ceiling')
    # two small glasshouses at the back corners, one bed in each
    for s in (-1, 1):
        x = s * 6
        for a in (-1, 0, 1):
            for c in (-1, 0, 1):
                b.put(x + a, 0, -9 + c, 'Soil_Dirt_Tilled' if a == 0 else pick(FOOT, cell(35, x + a, c)))
                if abs(a) + abs(c) == 2:
                    b.post(x + a, 1, -9 + c, 3, 'Metal_Copper_Pipe_Large')
                elif abs(a) + abs(c) == 1:
                    b.put(x + a, 1, -9 + c, pick(FOOT, cell(36, x + a, c)))
                    for y in (2, 3):
                        b.put(x + a, y, -9 + c, 'Prototype_Window_Middle', EAST if a == 1 else WEST if a == -1 else SOUTH if c == 1 else NORTH)
        b.put(x, 1, -9, HERBS[0 if s < 0 else 1][1])
        b.close(*b.hip(x - 1, x + 1, -10, -8, 4, GREEN, 1), GREEN)
