"""Otto's hall: long, with a plum-coloured roof bound in gold, the trophies of the eight great ones on plinths down both its sides, and before it the book of everything
that was beaten.

1  the roof on twelve posts, two plinths, the book in the open
2  walls of stone and dark timber, a door as high as two men, eight plinths, banners
3  two towers stand before it with fire on them and long banners down their fronts, a ring of lamps hangs in the hall, and at its far end stands a stage with three steps
"""
from homekit import EAST, NORTH, SOUTH, WEST, cell, pick, state

LONG, DEEPER, DOWN = 5, 4, 8
PLUM, GOLD = 'Wood_Greenwood_Roof', 'Rock_Gold_Brick'
STONE = [('Rock_Stone_Brick', 6), ('Rock_Stone_Brick_Smooth', 2), ('Rock_Stone_Brick_Mossy', 1)]
FOOT = [('Rock_Stone_Cobble', 5), ('Rock_Stone_Cobble_Mossy', 2)]
FLAGS = [('Rock_Stone_Brick_Smooth', 5), ('Rock_Stone_Cobble', 3), ('Soil_Pathway', 2)]
BOOK = 'Bench_Arcane'
GREAT = ('horn', 'heart', 'fist', 'rose', 'bell', 'claw', 'crown', 'eye')     # the eight bosses' own, in the order of the lands


def hall(b, level):
    from home_base import drawing, plot
    if level == 0:
        plot(b, -5, -14, 5, -1, [(-4, -5), (2, -9)])
        b.box(1, 1, -4, 3, 1, -3, 'Rock_Stone_Brick')
        b.put(2, 2, -4, 'Rock_Stone_Brick')
        drawing(b, 0, 1, low=1)
        b.keeps(2.4, 1, .4, 2.4, 6, 'guard')
        return
    b.apron(-4, 0, 4, 1, FLAGS, .7)
    for x in range(-4, 5):                                                    # it stands a step higher than the green
        b.put(x, 0, 2, 'Rock_Stone_Brick_Stairs' if cell(26, x) < .7 else 'Rock_Stone_Cobble_Stairs', SOUTH)
    b.put(1, 1, 1, BOOK)                                                      # two cells wide, x and x - 1
    b.touches(1, 1.4, 1.5, 2.3, low=1)
    b.keeps(2.7, 1, 1.4, .8, 1.6, 'page')
    [None, posts, house, great][level](b)


def plinth(b, x, z, who, turn):
    """A block of stone a man's belt high, a lip of gold on it: the trophy stands on top."""
    b.put(x, 1, z, 'Rock_Marble_Brick_Pillar_Base')
    b.show('boss:' + who, x + .5, 2, z + .5, 0 if turn in (EAST, WEST) else x + .5, z + .5)


def posts(b):
    for x in range(-5, 6):
        for z in range(-13, 0):
            if cell(21, x, z) < (.95 if abs(x) < 5 else .6):
                b.put(x, 0, z, 'Wood_Hardwood_Planks' if abs(x) < 2 else pick(FLAGS, cell(22, x, z)))
    for x in (-4, 4):
        for z in (-13, -9, -5, -1):
            b.post(x, 1, z, 4, 'Wood_Darkwood_Beam')
        b.box(x, 5, -13, x, 5, -1, 'Wood_Darkwood_Beam', DEEPER)
    ends = lambda x, y, z: ('Wood_Darkwood_Ornate' if x == 0 else 'Wood_Hardwood_Decorative') if y > 5 else 'Wood_Darkwood_Planks'
    top = b.gable(-4, 4, -13, -1, 5, PLUM, ends=ends, along='z')
    for z in (-13, -9, -5, -1):                                               # beams across, a lamp under every other one
        b.box(-3, 5, z, 3, 5, z, 'Wood_Darkwood_Beam', LONG)
    b.lamp(0, 4, -5)
    b.lamp(0, 4, -13)
    b.put(0, top, 0, GOLD + '_Decorative')                                    # gold at the ridge's two ends
    b.put(0, top, -14, GOLD + '_Decorative')
    for k, x in enumerate((-3, 3)):
        plinth(b, x, -4, GREAT[k], EAST if x < 0 else WEST)
        plinth(b, x, -8, GREAT[2 + k], EAST if x < 0 else WEST)
    for x in (-3, 3):                                                         # his colours either side of the way in
        b.banner(x, 4, 0, 'Orange', 3)
    b.put(-1, 1, -11, 'Furniture_Human_Ruins_Table')
    b.put(-2, 1, -11, 'Furniture_Human_Ruins_Chair', EAST)
    b.put(1, 1, -11, 'Furniture_Human_Ruins_Chair', WEST)
    b.put(-1, 2, -11, 'Deco_Tankard')
    b.put(0, 2, -10, 'Furniture_Tavern_Candle')
    b.uses('perch', -1.5, 1, -10.5, 4, -10.5)
    b.uses('look', 0, 1, -6.5, -3, -7.5)
    b.goal('hall', .5, 1, -6.5)


def front(b, z, top):
    """The front wall goes on above the roof in steps of two, bound in gold, with a round window over the way in and a banner down each side of it."""
    for x in range(-6, 7):
        high = {0: top + 2, 1: top + 2, 2: top, 3: top - 1, 4: top - 3, 5: top - 4, 6: top - 6}[abs(x)]
        for y in range(1 if abs(x) == 6 else 7, high + 1):
            b.put(x, y, z, 'Rock_Stone_Brick_Ornate' if y == high - 1 and abs(x) in (2, 4) else 'Rock_Stone_Brick_Smooth' if abs(x) == 6 else pick(STONE, cell(25, *b.to(x, y, z))))
        b.put(x, high + 1, z, GOLD + '_Half')
        for q in (z + 1, z - 1):                                              # the roof stops at it, before and behind
            for y in range(7, top + 3):
                if q == z + 1:
                    b.cut(x, y, q, x, y, q)
    b.panes(-1, 8, z, 3, 3, 0, True)
    b.put(0, top + 3, z, GOLD + '_Wall')


def house(b):
    x0, x1, z0, z1, high = -5, 5, -14, -1, 6
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            b.put(x, 0, z, 'Wood_Hardwood_Planks' if edge or abs(x) > 1 else 'Cloth_Block_Wool_Red' if abs(x) == 0 else 'Rock_Stone_Brick_Smooth')
            if not edge:
                continue
            corner = x in (x0, x1) and z in (z0, z1)
            post = corner or x in (x0, x1) and (z - z0) % 4 == 1 or z in (z0, z1) and abs(x) == 2
            for y in range(1, high + 1):
                b.put(x, y, z, 'Wood_Darkwood_Ornate' if post and y == high else 'Wood_Oak_Trunk' if post and y > 1 else pick(FOOT, cell(23, *b.to(x, y, z))) if y == 1 else 'Wood_Darkwood_Planks' if y == high else pick(STONE, cell(24, *b.to(x, y, z))) if y < 4 else 'Wood_Hardwood_Decorative')
    for x in range(-1, 2):                                                    # the way in: three wide, four high, always open
        b.cut(x, 1, z1, x, 4, z1)
        b.put(x, 5, z1, 'Wood_Redwood_Trunk', LONG)
    ends = lambda x, y, z: 'Wood_Oak_Trunk' if x == 0 or abs(x) == 2 and y < 10 else 'Rock_Crystal_Yellow_Block' if abs(x) == 1 and y in (8, 9) else 'Wood_Hardwood_Decorative'
    top = b.gable(x0, x1, z0, z1, 7, PLUM, ends=ends, along='z')
    front(b, z1, top)
    b.put(0, top, z0 - 1, GOLD + '_Decorative')
    for z in (-11, -7, -3):                                                   # tie beams with a lamp under each
        b.box(-4, 6, z, 4, 6, z, 'Wood_Darkwood_Beam', LONG)
    for z in (-11, -7, -3):
        b.lamp(0, 5, z)
    for k, z in enumerate((-3, -6, -9, -12)):                                 # the eight, four a side, a banner behind every one
        plinth(b, -4, z, GREAT[2 * k], EAST)
        plinth(b, 4, z, GREAT[2 * k + 1], WEST)
    for z in (-4, -8, -12):
        for x, r in ((x0, WEST), (x1, EAST)):
            b.window(x, 4, z, r, high=2)
    b.put(1, 1, -12, 'Furniture_Royal_Magic_Couch', SOUTH)                    # at its far end: a seat for whoever comes to look, a fire each side
    b.put(-2, 1, -13, 'Furniture_Human_Ruins_Brazier')
    b.put(2, 1, -13, 'Furniture_Human_Ruins_Brazier')
    b.banner(-1, 5, -13, 'Orange', 3)
    b.banner(1, 5, -13, 'Orange', 3)
    for k in range(3):                                                        # and frames along the walls for whatever else was laid down in the book
        b.show('foe:%d' % (k + 1), -3.9, 3.2, -4.5 - 3 * k, 0, -4.5 - 3 * k)
        b.show('foe:%d' % (k + 4), 4.9, 3.2, -4.5 - 3 * k, 0, -4.5 - 3 * k)
    for x in (-4, 4):
        b.banner(x, 8, 0, 'Orange', 6)
    for x in (-3, 3):
        b.put(x, 1, 0, 'Furniture_Village_Brazier')
    for z in (0, 1):
        b.put(-5, 5, z, 'Wood_Darkwood_Beam', DEEPER)
    b.put(-5, 4, 1, 'Fragment_Rpg_Sign_Hall', SOUTH)
    b.uses('perch', 1, 1, -11.4, 1, 0)
    b.uses('look', -1.5, 1, -6, -4, -6)
    b.uses('look', 1.5, 1, -9, 4, -9)
    b.goal('hall', .5, 1, -7.5)


def great(b):
    house(b)
    # the towers: three wide, at both corners of the front, a storey higher than its gable's shoulders
    for s in (-1, 1):
        x0, x1 = (5, 7) if s > 0 else (-7, -5)
        for x in range(x0, x1 + 1):
            for z in (-3, -2, -1):
                corner = x in (x0, x1) and z in (-3, -1)
                for y in range(1, 15):
                    b.put(x, y, z, 'Rock_Stone_Brick_Smooth' if corner else 'Rock_Stone_Brick_Ornate' if y in (6, 12) else pick(FOOT, cell(27, *b.to(x, y, z))) if y == 1 else pick(STONE, cell(28, *b.to(x, y, z))))
        for x in range(x0 - 1, x1 + 2):                                       # its head stands out by one, with teeth
            for z in range(-4, 1):
                edge = x in (x0 - 1, x1 + 1) or z in (-4, 0)
                b.put(x, 15, z, GOLD + '_Smooth' if edge and (x + z) % 2 else 'Rock_Stone_Brick_Smooth')
                if edge:
                    b.put(x, 16, z, 'Rock_Stone_Brick_Wall', EAST if x in (x0 - 1, x1 + 1) and z not in (-4, 0) else SOUTH) if (x + z) % 2 else b.put(x, 16, z, 'Rock_Stone_Brick_Half')
        m = (x0 + x1) // 2
        b.put(m, 16, -2, 'Rock_Stone_Brick_Pillar_Base')
        b.put(m, 17, -2, 'Furniture_Village_Brazier')
        b.window(m, 8, -1, SOUTH, high=2)
        b.window(x1 if s > 0 else x0, 8, -2, EAST if s > 0 else WEST, high=2)
        b.banner(m, 14, 0, 'Orange', 5)
        b.banner(m, 6, 0, 'Red', 4)
    b.cut(-4, 3, 0, -4, 8, 0)                                                 # (the front's own banners make room for theirs)
    b.cut(4, 3, 0, 4, 8, 0)
    # inside: a ring of lamps over the red cloth, and the stage at the end
    for x, z in ((-1, -8), (0, -9), (1, -8), (0, -7)):
        b.put(x, 6, z, 'Metal_Bronze_Decorative')
        b.lamp(x, 5, z)
    for x in range(-3, 4):
        for z in (-13, -12):
            b.put(x, 1, z, 'Rock_Stone_Brick_Smooth' if abs(x) > 1 else 'Cloth_Block_Wool_Red')
        b.put(x, 1, -11, 'Rock_Stone_Brick_Stairs', SOUTH)
    b.put(1, 2, -12, 'Furniture_Royal_Magic_Couch', SOUTH)
    for x in (-2, 2):
        b.put(x, 2, -13, 'Furniture_Human_Ruins_Brazier')
    b.used = [u for u in b.used if u[0] != 'perch']
    b.uses('perch', 1, 2, -11.4, 1, 0)
