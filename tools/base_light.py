"""Yarrow's chart room at the lighthouse's foot: white and sea green, a table of maps, and later a spyglass of its own.

1  the table of maps under a small green roof
2  a room of white stone under a steep roof, a round window to the road, maps on its walls
3  its roof has become a terrace with a rail, and a spyglass of brass as long as a boat stands on it under a small green dome
"""
from homekit import EAST, NORTH, SOUTH, WEST, cell, pick

OPEN = '*Furniture_Village_Door_State_Definitions_OpenDoorIn'       # it stands open: people go in and out
LONG, DEEPER = 5, 4
SEA = 'Wood_Drywood_Roof'
WHITE = [('Soil_Clay_Smooth_White', 9), ('Rock_Marble_Brick_Smooth', 1)]
FOOT = [('Rock_Stone_Cobble', 4), ('Rock_Stone_Cobble_Mossy', 4)]
FLAGS = [('Rock_Stone_Cobble', 4), ('Rock_Stone_Cobble_Mossy', 2), ('Rock_Stone_Brick_Smooth', 3)]
TABLE = 'Bench_Builders'                          # a table with plans laid out on it: two cells wide, x and x - 1


def light(b, level):
    from home_base import drawing, plot
    if level == 0:
        plot(b, -4, -5, 2, -1, [(-3, -2)])
        b.box(0, 1, -4, 1, 1, -4, 'Rock_Marble_Brick_Smooth')
        drawing(b, -1, 1)
        b.keeps(1.4, 1, .4, -30, 3, 'gaze')
        return
    b.apron(-4, 0, 2, 2, FLAGS, .7)
    b.put(0, 1, 1, TABLE)
    b.put(2, 1, 1, 'Deco_Lantern')
    b.touches(0, 1.4, 1.5, 2.0)
    b.keeps(0, 1, .35, 0, 6, 'chart')
    [None, roof, room, terrace][level](b)


def maps(b):
    b.put(0, 1, -4, 'Furniture_Human_Ruins_Desk', SOUTH)
    b.put(0, 2, -4, 'Deco_Map')
    b.put(-1, 2, -4, 'Furniture_Tavern_Candle')
    b.put(1, 1, -3, 'Furniture_Village_Stool')
    b.put(-3, 1, -4, 'Furniture_Village_Chest_Small', SOUTH)
    b.uses('gaze', -3, 1, .8, -30, 4)
    b.goal('charts', -1.5, 1, -1.9)


def roof(b):
    for x in range(-4, 3):
        for z in range(-5, 0):
            b.put(x, 0, z, pick(FLAGS, cell(1, x, z)))
    for x in (-4, 2):
        for z in (-5, -1):
            b.post(x, 1, z, 3, 'Wood_Lightwood_Beam')
    b.close(*b.hip(-4, 2, -5, -1, 4, SEA), SEA)
    b.box(-3, 4, -3, 1, 4, -3, 'Wood_Lightwood_Beam', LONG)
    b.lamp(-1, 3, -3)
    maps(b)


def room(b):
    x0, x1, z0, z1, high = -4, 2, -5, -1, 4
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            b.put(x, 0, z, 'Rock_Aqua_Brick_Smooth' if not edge and (x + z) % 2 else 'Rock_Marble_Brick_Smooth')
            if edge:
                corner = x in (x0, x1) and z in (z0, z1)
                for y in range(1, high + 1):
                    b.put(x, y, z, 'Rock_Marble_Brick_Pillar_Middle' if corner else pick(FOOT, cell(2, x, y, z)) if y == 1 else 'Wood_Drywood_Ornate' if y == high else pick(WHITE, cell(3, x, y, z)))
    b.cut(-3, 1, z1, -3, 2, z1)
    b.put(-3, 1, z1, OPEN, SOUTH)
    b.panes(-1, 2, z1, 2, 2, 0, True)                                         # the round window over the table, to the road
    b.window(x0, 2, -3, WEST, high=2)
    b.window(x1, 2, -3, EAST, high=2)
    y, top = b.hip(x0, x1, z0, z1, 5, SEA, steep=True)
    b.close(y, top, SEA)
    b.put(-1, y + 1, -3, 'Rock_Gold_Brick_Wall')
    b.box(-3, 5, -3, 1, 5, -3, 'Wood_Lightwood_Beam', LONG)
    b.lamp(-1, 4, -3)
    maps(b)
    for y in (1, 2):
        b.put(1, y, -4, 'Furniture_Village_Bookcase', SOUTH)
    for z in (0, 1):
        b.put(2, 4, z, 'Wood_Lightwood_Beam', DEEPER)
    b.put(2, 3, 1, 'Fragment_Rpg_Sign_Chart', EAST)


def terrace(b):
    room(b)
    b.cut(-6, 5, -7, 4, 16, 1)                                                # the roof goes, a floor comes, and one goes up to it by a stair along the side
    x0, x1, z0, z1 = -4, 2, -5, -1
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            out = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
            b.put(x, 5, z, 'Wood_Drywood_Ornate' if out else 'Rock_Aqua_Brick_Smooth' if (x + z) % 2 else 'Rock_Marble_Brick_Smooth')
    ring = [(x, z0 - 1) for x in range(x0 - 1, x1 + 2)] + [(x1 + 1, z) for z in range(z0, z1 + 2)] + [(x, z1 + 1) for x in range(x1, x0 - 2, -1)] + [(x0 - 1, z) for z in range(z1, z0 - 1, -1)]
    b.fence(ring, 'Wood_Goldenwood_Fence', 6, shut=True)
    for k in range(5):                                                        # the stair inside, along the back wall, up through a gap in the floor
        x = -3 + k
        b.cut(x, 1, z0 + 1, x, 5, z0 + 1)
        if k:
            b.box(x, 1, z0 + 1, x, k, z0 + 1, 'Rock_Marble_Brick_Smooth')
        b.put(x, 1 + k, z0 + 1, 'Rock_Marble_Brick_Stairs', WEST)
    b.put(0, 1, -2, 'Furniture_Human_Ruins_Desk', NORTH)
    b.put(0, 2, -2, 'Deco_Map')
    b.put(1, 2, -2, 'Furniture_Tavern_Candle')
    b.lamp(-2, 4, -3)
    # the dome on four posts over the glass, and the glass itself out over the rail toward the road
    for x in (-3, 1):
        for z in (-4, -2):
            b.post(x, 6, z, 3, 'Rock_Marble_Brick_Pillar_Middle')
    b.box(-3, 9, -4, 1, 9, -2, 'Wood_Drywood_Ornate')
    b.box(-2, 9, -3, 0, 9, -3, 'Empty')
    y, top = b.hip(-3, 1, -4, -2, 10, SEA)
    b.close(y, top, SEA)
    b.put(-1, y + 1, -3, 'Rock_Gold_Brick_Wall')
    b.put(-1, y + 2, -3, 'Rock_Gold_Brick_Beam')
    b.put(-1, 6, -3, 'Metal_Bronze_Decorative')
    for z in range(-5, 2):
        b.put(-1, 7, z, 'Metal_Bronze_Pipe_Large', DEEPER)
    b.put(-1, 7, 2, 'Metal_Bronze_Pipe_Large_Mouthpiece', DEEPER)
    b.uses('gaze', 1.4, 6, -.3, 1.4, 60)
