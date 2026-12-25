"""Hester's forge: a red roof, a hearth that glows, an anvil in the open, and a chimney that is seen from everywhere.

1  an open hearth, and a red roof on posts before it
2  walls of stone under dark timber, the hearth inside, a chimney that smokes
3  an armoury over it with a gable to the green, a chimney as thick as a tower with fire in its mouth, red banners
"""
from homekit import EAST, NORTH, SOUTH, WEST, cell, pick, state

LONG, DEEPER, DOWN = 5, 4, 8
RED = 'Wood_Darkwood_Roof'
STONE = [('Rock_Stone_Brick', 6), ('Rock_Stone_Brick_Mossy', 1), ('Rock_Stone_Cobble', 2)]
FOOT = [('Rock_Stone_Cobble', 5), ('Rock_Stone_Cobble_Mossy', 2)]
YARD = [('Rock_Stone_Cobble', 5), ('Rock_Volcanic_Cobble', 2), ('Soil_Gravel', 3), ('Soil_Pathway', 3)]
SMITH = 'Bench_Weapon'                            # the anvil, its tools and its little fire: two cells wide, x and x - 1
FIRE = '*Bench_Furnace_State_Definitions_Processing'
SMOKE = 'Fragment_Rpg_Smoke'
COAL = 'Ingredient_Charcoal'


def forge(b, level):
    from home_base import drawing, plot
    if level == 0:
        plot(b, -5, -8, 4, -1, [(-4, -4)])
        b.box(2, 1, -6, 3, 1, -5, 'Rock_Stone_Cobble')                        # what stone there is, and her whetstone on it
        b.put(2, 2, -5, 'Rock_Stone_Cobble')
        b.put(3, 1, -3, 'Furniture_Tavern_Barrel')
        b.put(1, 1, -4, 'Deco_Iron_Stack')
        drawing(b, 0, 1)
        b.keeps(2.6, 1, .35, 0, 6, 'whet')
        return
    b.apron(-5, 0, 4, 3, YARD)
    b.put(1, 1, 1, SMITH)
    b.touches(1, 1.3, 1.5, 2.1)
    b.keeps(.55, 1, .1, .55, 6, 'hammer')
    b.put(-2, 1, 1, 'Furniture_Tavern_Barrel')                                # water to quench in, and what waits for its turn
    b.put(3, 1, 0, 'Deco_Iron_Stack')
    b.uses('look', 2.4, 1, -2.5 if level < 3 else -3.4, 4, -3.4)
    [None, open_hearth, house, tower][level](b)


def hearth(b, x, z, wide=2):
    """Embers in a trough of stone with a fire over them; its back to the north."""
    b.box(x - wide, 1, z, x + wide, 1, z + 1, FOOT)
    b.box(x - wide, 2, z, x + wide, 3, z, STONE)
    for s in (-wide, wide):
        b.put(x + s, 2, z + 1, 'Rock_Stone_Brick')
        b.put(x + s, 3, z + 1, 'Rock_Stone_Brick')
    for a in range(1 - wide, wide):
        b.put(x + a, 1, z + 1, 'Rock_Volcanic_Cracked_Lava')
    b.put(x, 2, z + 1, 'Fragment_Rpg_Fire')
    for a in (1 - wide, wide - 1):
        b.put(x + a, 2, z + 1, COAL)
    b.box(x - wide, 4, z, x + wide, 4, z + 1, 'Rock_Stone_Brick')


def chimney(b, x, z, y0, y1, wide=2):
    """A stack of stone with a collar near its top."""
    for y in range(y0, y1 + 1):
        n = 'Rock_Stone_Brick_Ornate' if y == y1 - 2 else 'Rock_Stone_Cobble' if (y - y0) % 5 == 4 else None
        b.box(x, y, z, x + wide - 1, y, z + wide - 1, n or STONE)


def open_hearth(b):
    b.apron(-5, -7, 4, -1, YARD, .5)
    hearth(b, 0, -8)
    b.box(-1, 5, -8, 1, 5, -7, STONE)                                         # the hood narrows to a flue
    b.box(0, 6, -8, 0, 9, -8, STONE)
    b.put(0, 10, -8, 'Rock_Stone_Brick_Half')
    b.put(0, 11, -8, SMOKE)
    for x in (-4, 4):                                                         # the roof on its four posts
        for z in (-5, -1):
            b.post(x, 1, z, 4, 'Wood_Darkwood_Beam')
        b.box(x, 5, -4, x, 5, -2, 'Wood_Darkwood_Beam', DEEPER)
    b.gable(-4, 4, -5, -1, 4, RED)
    for x in range(-3, 4):
        b.put(x, 4, -3, 'Wood_Darkwood_Beam', LONG)
    b.put(-4, 4, -3, 'Wood_Darkwood_Planks')
    b.put(4, 4, -3, 'Wood_Darkwood_Planks')
    b.lamp(-2, 3, -3)
    # her tools: a bench, a rack between the posts, coal in a corner
    b.box(4, 1, -4, 4, 2, -2, 'Wood_Darkwood_Planks')
    for k, z in enumerate((-4, -3, -2)):
        b.show('weapon:%d' % (k + 1), 3.75, 2.5, z + .5, 0, z + .5)
    b.put(-3, 1, -5, COAL)
    b.put(-4, 1, -4, COAL)
    b.put(-4, 1, -3, 'Furniture_Village_Crate')
    b.put(-4, 2, -3, 'Deco_Bucket')
    b.put(-4, 1, -2, 'Furniture_Village_Crate')
    b.put(3, 1, -5, 'Bench_Trough')
    b.goal('hearth', .5, 1, -4.5)


BRICK = [('Soil_Clay_Brick', 1)]


def shell(b, high, infill=None):
    """The smithy itself: stone to the shoulder, timber over it, open to the green in its middle; nine wide, seven deep."""
    for x in range(-4, 5):
        for z in range(-7, 0):
            edge = x in (-4, 4) or z in (-7, -1)
            b.put(x, 0, z, 'Rock_Stone_Brick_Smooth' if (x + z) % 2 else 'Rock_Volcanic_Brick_Smooth' if not edge else 'Rock_Stone_Cobble')
            if not edge:
                continue
            corner = x in (-4, 4) and z in (-7, -1)
            for y in range(1, high + 1):
                n = 'Wood_Darkwood_Ornate' if corner and y == high else 'Wood_Oak_Trunk' if corner else pick(FOOT, cell(51, x, y, z)) if y == 1 else pick(STONE, cell(52, x, y, z)) if y <= 2 else 'Wood_Darkwood_Planks' if y == high else infill or pick(BRICK, cell(53, x, y, z))
                b.put(x, y, z, n)
    for x in range(-2, 3):                                                    # the front stands open, under a heavy beam
        for y in range(1, 4):
            b.cut(x, y, -1, x, y, -1)
    for x in range(-2, 3):
        b.put(x, high, -1, 'Wood_Redwood_Trunk', LONG)
    for x in (-3, 3):
        for y in range(1, high):
            b.put(x, y, -1, 'Rock_Stone_Brick_Pillar_Base' if y == 1 else 'Rock_Stone_Brick_Pillar_Middle')


def inside(b):
    """What she works with: the great furnace, the bench with the helmets, water, coal, iron, chains."""
    b.put(-1, 1, -6, FIRE)
    b.put(2, 1, -6, 'Bench_Armory')
    b.put(-3, 1, -6, 'Deco_Iron_Stack')
    b.put(-3, 2, -6, 'Deco_Iron_Stack')
    b.put(-3, 1, -5, COAL)
    b.put(-3, 1, -4, 'Furniture_Tavern_Barrel')
    b.put(-3, 1, -3, 'Bench_Trough', EAST)
    b.put(3, 1, -6, 'Furniture_Village_Crate')
    b.put(3, 2, -6, 'Deco_Bucket')
    for k, z in enumerate((-5, -4, -3)):                                      # the wall of what was found: the right one, seen from the front
        b.show('weapon:%d' % (k + 1), 3.75, 2.6, z + .5, 0, z + .5)
        b.show('weapon:%d' % (k + 4), 3.75, 3.6, z + .5, 0, z + .5)
    b.goal('hearth', .5, 1, -3.5)


def sign(b, x, y, z):
    """Her sign on an arm out of the wall: an anvil."""
    b.put(x, y, z, 'Wood_Darkwood_Beam', DEEPER)
    b.put(x, y, z + 1, 'Wood_Darkwood_Beam', DEEPER)
    b.put(x, y - 1, z + 1, 'Fragment_Rpg_Sign_Sharpen', EAST)


def house(b):
    shell(b, 4)
    inside(b)
    ends = lambda x, y, z: 'Rock_Crystal_Yellow_Block' if y == 7 and z == -4 else 'Wood_Darkwood_Planks' if y == 5 else 'Wood_Oak_Trunk' if abs(z + 4) == 2 else pick(BRICK, cell(54, x, y, z))
    b.gable(-4, 4, -7, -1, 5, RED, ends=ends)
    for x in range(-3, 4):                                                    # tie beams under the roof, with a lamp and chains
        b.put(x, 5, -4, 'Wood_Darkwood_Beam', LONG)
    b.lamp(-2, 4, -4)
    b.put(1, 4, -4, 'Deco_Iron_Chain_Small')
    b.window(-4, 2, -4, WEST, high=2)
    b.window(-4, 2, -5, WEST, high=2)
    b.window(4, 2, -4, EAST, high=1)
    chimney(b, 5, -7, 1, 11)                                                  # the chimney stands outside, toward the gate
    b.box(5, 12, -7, 6, 12, -6, 'Rock_Stone_Brick_Half')
    b.put(5, 13, -7, SMOKE)
    b.put(6, 1, -5, COAL)
    b.put(5, 1, -5, 'Furniture_Village_Crate')
    b.put(5, 1, -4, 'Deco_Iron_Stack')
    sign(b, 4, 4, 0)
    b.put(4, 1, 0, 'Deco_Lantern')
    b.put(-4, 1, 0, 'Furniture_Village_Crate')
    b.put(-4, 2, 0, 'Deco_Lantern')


def tower(b):
    shell(b, 4, 'Rock_Stone_Brick')
    inside(b)
    # the armoury: it stands out over the smithy by one to every side
    for x in range(-5, 6):
        for z in range(-8, 1):
            edge = x in (-5, 5) or z in (-8, 0)
            b.put(x, 5, z, 'Wood_Darkwood_Planks' if edge else 'Wood_Hardwood_Planks')
            if edge:
                post = x in (-5, 5) and z in (-8, -4, 0) or z in (-8, 0) and abs(x) == 2
                for y in (6, 7, 8):
                    b.put(x, y, z, 'Wood_Oak_Trunk' if post else 'Wood_Darkwood_Planks' if y == 8 else pick(BRICK, cell(55, x, y, z)))
    for x in (-4, 4):                                                         # brackets under it
        b.put(x, 4, 0, 'Wood_Darkwood_Stairs', NORTH + DOWN)
    b.box(-1, 6, 0, 1, 7, 0, 'Empty')
    b.panes(-1, 6, 0, 3, 2)
    for z in (-6, -2):
        b.window(-5, 6, z, WEST, high=2)
        b.window(5, 6, z, EAST, high=2)
    ends = lambda x, y, z: 'Rock_Crystal_Yellow_Block' if y in (10, 11) and z == -4 else 'Wood_Oak_Trunk' if abs(z + 4) == 2 else pick(BRICK, cell(56, x, y, z))
    b.gable(-5, 5, -8, 0, 9, RED, ends=ends)
    # a gable of its own in the front of the roof, with a light in it
    for x in range(-2, 3):
        b.box(x, 9, -2, x, 13, 0, 'Empty')
        for y in (9, 10):
            b.put(x, y, 0, 'Wood_Oak_Trunk' if abs(x) == 2 else 'Rock_Crystal_Yellow_Block' if x == 0 else pick(BRICK, cell(57, x, y, 0)))
    b.gable(-2, 2, -3, 0, 11, RED, ends=lambda x, y, z: ('Wood_Oak_Trunk' if x == 0 else pick(BRICK, cell(58, x, y, z))) if z == 0 else None, along='z')
    for x in range(-4, 5):
        b.put(x, 9, -4, 'Wood_Darkwood_Beam', LONG)
    # the way up: an open stair along the south wall; the furnace stays where one sees it glow from the green
    b.cut(-3, 1, -6, -3, 2, -3)
    for k in range(5):
        z = -2 - k
        b.cut(-3, 5, z, -3, 5, z) if k else None
        b.put(-3, 1 + k, z, 'Wood_Hardwood_Stairs', SOUTH)
    b.put(-3, 1, -5, 'Deco_Iron_Stack')
    b.put(-3, 1, -6, COAL)
    b.put(3, 1, -2, 'Furniture_Tavern_Barrel')
    # up there: stands for armour, chests, a table with a plan of a blade
    for k, z in enumerate((-7, -6, -5, -3, -2, -1)):
        b.show('weapon:%d' % (k + 7), 4.7, 7.4, z + .5, 0, z + .5)
        b.show('weapon:%d' % (k + 13), -3.7, 7.4, z + .5, 0, z + .5)
    b.put(4, 6, -6, 'Furniture_Village_Chest_Large', WEST)
    b.put(1, 6, -7, 'Bench_Armour', SOUTH)
    b.put(-4, 6, -2, 'Bench_WorkBench', EAST)
    b.put(4, 6, -4, 'Furniture_Village_Crate')
    b.put(4, 7, -4, 'Furniture_Crude_Candle')
    b.fence([(-2, -2), (-2, -3), (-2, -4), (-2, -5)], 'Wood_Darkwood_Fence', 6)
    b.put(4, 6, -1, 'Furniture_Tavern_Stool')
    b.lamp(0, 8, -4)
    b.lamp(1, 4, -4)
    # the great chimney, toward the gate, with fire in its mouth
    chimney(b, 6, -8, 1, 16, 3)
    b.ring(6, -8, 8, -6, 17, 17, 'Rock_Stone_Brick_Smooth')
    b.box(7, 13, -7, 7, 15, -7, 'Empty')
    b.put(7, 17, -7, 'Furniture_Village_Brazier')
    b.put(7, 19, -7, SMOKE)
    for x, z in ((6, -8), (8, -8), (6, -6), (8, -6)):
        b.put(x, 18, z, 'Rock_Stone_Brick_Half')
    b.box(6, 1, -5, 8, 1, -5, FOOT)
    b.put(6, 2, -5, COAL)
    b.put(8, 2, -5, 'Deco_Iron_Stack')
    b.put(7, 2, -5, COAL)
    # banners either side of the open front, lamps at its foot, her sign
    for x in (-3, 3):
        b.banner(x, 8, 1, 'Red', 4)
    for x in (-4, 4):
        b.put(x, 1, 1, 'Rock_Stone_Cobble_Wall')
        b.put(x, 2, 1, 'Furniture_Village_Brazier')
    sign(b, 4, 5, 1)
    b.goal('armoury', .5, 6, -3.5)
