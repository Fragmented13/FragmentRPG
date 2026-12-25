"""Quince's library: tall and narrow, a blue roof, a round window, and on top of it all a brass spyglass. The shelf with the eleven lost things (home.shelf) is its
porch at every level and never moves; the house grows behind it.

1  a blue roof on six posts over the bookcases behind the shelf
2  a narrow house of white walls with a round window over the shelf, its walls full of books
3  the house has become a tower with a dome that is open to one side, and the spyglass looks out of it
"""
from homekit import EAST, NORTH, SOUTH, WEST, cell, pick, state

LONG, DEEPER, DOWN = 5, 4, 8
BLUE, SHINGLE = 'Rock_Chalk_Cobble_Roof', 'Wood_Redwood_Roof'
WHITE = 'Soil_Clay_Smooth_White'
FOOT = [('Rock_Stone_Cobble', 5), ('Rock_Stone_Cobble_Mossy', 2), ('Rock_Stone_Brick', 2)]
BOOKS = ['Furniture_Village_Bookcase', 'Furniture_Bookshelf_Single', 'Furniture_Village_Bookcase', 'Furniture_Bookshelf_Middle']
DESK = 'Furniture_Human_Ruins_Desk'
# the shelf's own cells, seen from here: x from -3 to 6 (its posts), z from 0 (the cloth's edge) back to -5 (its wall)
X0, X1 = -3, 6


def library(b, level):
    from home_base import drawing, plot
    b.apron(-4, 1, 6, 1, [('Soil_Pathway', 5), ('Wood_Hardwood_Planks', 2), ('Rock_Stone_Cobble', 2)], .6)
    if level < 2:
        sail(b)
    if level == 0:
        plot(b, -4, -13, 4, -7, [(-3, -9)], gate=False)
        for x in range(1, 4):
            b.put(x, 1, -9, 'Rock_Stone_Cobble')
        b.put(1, 1, -11, 'Deco_Book_Pile_Large')
        b.put(2, 1, -11, 'Furniture_Village_Bookcase')
        drawing(b, 2, 1)
        desk(b, 5, -1, EAST)
        b.keeps(4.2, 1, -.5, 8, -.5, 'read')
        return
    b.put(3, 1, 1, DESK)                                                      # the desk before the porch, and what lies on it
    b.put(3, 2, 1, 'Furniture_Ancient_Candle')
    b.put(2, 2, 1, 'Deco_Book_Pile_Small', SOUTH)
    b.touches(3, 1.3, 1.5, 2.1)
    b.keeps(3, 1, .2, 3, 6, 'read')
    b.put(5, 1, -1, 'Deco_Book_Pile_Large', EAST)
    b.put(5, 1, -2, 'Furniture_Village_Bookcase', WEST)
    [None, loft, house, tower][level](b)


def desk(b, x, z, rot):
    b.put(x, 1, z, DESK, rot)
    b.put(x, 2, z, 'Deco_Book_Pile_Small')
    b.put(x, 1, z - 1 if rot % 2 else z, 'Deco_Book_Pile_Large') if b.free(x, 1, z - 1) else None


def sail(b):
    """The cloth over the shelf: from its back wall down to the two posts in front."""
    for x in range(X0, X1 + 1):
        c = 'White' if (x - X0) % 4 in (1, 2) else 'Blue'
        b.put(x, 7, -5, 'Cloth_Roof_%s_Flat' % c)
        b.put(x, 6, -4, 'Cloth_Roof_%s_Shallow' % c)
        b.put(x, 5, -2, 'Cloth_Roof_%s_Shallow' % c)
        b.put(x, 4, 0, 'Cloth_Roof_%s_Flap' % c)
    b.lamp(-1, 4, -2)
    b.lamp(4, 4, -2)


def porch(b):
    """The same in blue shingles, once there is a house to lean on: a beam in front, boards under it, two lamps."""
    for x in range(X0 - 1, X1 + 2):
        b.put(x, 6, -5, 'Wood_Darkwood_Planks')
        b.put(x, 7, -5, BLUE + '_Flat')
        b.put(x, 6, -4, BLUE + '_Shallow')
        b.put(x, 5, -2, BLUE + '_Shallow')
    for x in range(X0, X1 + 1):
        b.put(x, 5, -3, 'Wood_Darkwood_Beam', LONG)
    b.lamp(-1, 4, -3)
    b.lamp(4, 4, -3)


def books(b, cells, rot, high, y=1, seed=0):
    """Cases side by side and one over the other along a wall, every so often something else among them."""
    for x, z in cells:
        for k in range(high):
            r = cell(91 + seed, *b.to(x, y + k, z))
            b.put(x, y + k, z, pick(BOOKS, r), rot)


def loft(b):
    for x in range(-4, 5):
        for z in range(-13, -5):
            b.put(x, 0, z, 'Wood_Hardwood_Planks' if cell(61, x, z) < .8 else 'Wood_Softwood_Planks')
    for x in (-4, 0, 4):
        for z in (-13, -6):
            b.post(x, 1, z, 6, 'Wood_Darkwood_Beam')
    y, top = b.hip(-4, 4, -13, -6, 7, BLUE, 1)
    b.box(top[0], y, top[2], top[1], y, top[3], BLUE + '_Flat') if top[0] <= top[1] and top[2] <= top[3] else None
    for z in (-13, -6):                                                       # beams from post to post, and one along the middle with the lamps
        b.box(-3, 6, z, 3, 6, z, 'Wood_Darkwood_Beam', LONG)
    b.box(-3, 7, -10, 3, 7, -10, 'Wood_Darkwood_Beam', LONG)
    b.lamp(-2, 6, -10)
    b.lamp(2, 6, -10)
    books(b, [(x, -10) for x in range(-2, 3)], SOUTH, 2)                       # two rows back to back, one can walk round them
    books(b, [(x, -11) for x in range(-2, 3)], NORTH, 2, seed=1)
    b.put(-4, 1, -10, 'Furniture_Village_Ladder', EAST)
    b.put(3, 1, -8, 'Furniture_Royal_Magic_Chair', WEST)
    b.put(1, 1, -8, 'Furniture_Village_Stool')
    b.put(1, 2, -8, 'Furniture_Crude_Candle')
    b.put(-3, 1, -7, 'Deco_Book_Pile_Large')
    b.put(-2, 1, -7, 'Deco_Book_Pile_Large', EAST)
    b.put(4, 1, -12, 'Furniture_Village_Chest_Small', WEST)
    b.show('book:1', -1.5, 3.2, -9.5, -1.5, 0)
    b.goal('books', .5, 1, -8.5)


def walls(b, x0, x1, z0, z1, high, floor_at=5, y0=1):
    """White walls between dark posts on a foot of stone; a beam at every floor, a post in the middle of a long wall."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            if y0 == 1:
                b.put(x, 0, z, 'Wood_Hardwood_Planks')
            if not edge:
                continue
            post = x in (x0, x1) and z in (z0, z1) or z in (z0, z1) and abs(x - (x0 + x1) / 2) == 2 or x in (x0, x1) and z == (z0 + z1) // 2
            for y in range(y0, high + 1):
                b.put(x, y, z, 'Wood_Darkwood_Planks' if y % floor_at == 0 or y == high else 'Wood_Oak_Trunk' if post and (y > 1 or x in (x0, x1) and z in (z0, z1)) else pick(FOOT, cell(62, *b.to(x, y, z))) if y == 1 else WHITE)


def ground_floor(b, x0, x1, z0, z1):
    """The room behind the shelf: books to the ceiling on three sides, a round table with an open one, two chairs, a carpet; its door is beside the porch, toward the tree."""
    books(b, [(x, z0 + 1) for x in range(x0 + 1, x1)], SOUTH, 4)
    books(b, [(x0 + 1, z) for z in range(z0 + 2, z1 - 1)], EAST, 4, seed=1)
    books(b, [(x, z1 - 1) for x in range(x0 + 2, x1 - 1)], NORTH, 4, seed=2)
    b.put(-1, 1, z0 + 3, 'Furniture_Royal_Magic_Carpet')
    b.put(1, 1, z0 + 4, 'Furniture_Human_Ruins_Table')
    b.put(1, 2, z0 + 4, 'Deco_Book_Pile_Small')
    b.put(2, 2, z0 + 5, 'Furniture_Tavern_Candle')
    b.put(-1, 1, z0 + 5, 'Furniture_Royal_Magic_Chair', EAST)
    b.lamp(0, 4, z0 + 3)
    for y in (1, 2):                                                          # the door: to the way past the hill
        b.cut(x1, y, z1 - 2, x1, y, z1 - 2)
    b.put(x1, 1, z1 - 2, 'Furniture_Village_Door', EAST)
    b.put(x1 + 1, 0, z1 - 2, 'Rock_Stone_Cobble')
    b.goal('books', -.5, 1, z0 + 3.5)


def round_window(b, z, y, size=3):
    b.box(-1, y, z, size - 2, y + size - 1, z, 'Empty')
    b.panes(-1, y, z, size, size, 0, True)


def house(b):
    porch(b)
    walls(b, -4, 4, -13, -6, 9)
    ground_floor(b, -4, 4, -13, -6)
    ends = lambda x, y, z: 'Wood_Oak_Trunk' if x == 0 and y > 12 or abs(x) == 2 else WHITE
    top = b.gable(-4, 4, -13, -6, 10, BLUE, ends=ends, along='z')
    round_window(b, -6, 10, 3)
    b.put(0, top + 1, -5, 'Rock_Gold_Brick_Wall')
    b.put(0, 9, -5, 'Fragment_Rpg_Sign_Read', SOUTH)
    upstairs(b, -4, 4, -13, -6)
    for z in (-11, -8):
        b.window(-4, 7, z, WEST, high=2)
        b.window(4, 7, z, EAST, high=2)
    b.window(-4, 2, -8, WEST, high=2)
    b.window(4, 2, -11, EAST, high=2)
    b.window(-2, 7, -13, NORTH, high=2)
    b.window(2, 7, -13, NORTH, high=2)
    b.put(X0, 1, 0, 'Deco_Lantern')


def upstairs(b, x0, x1, z0, z1):
    """The floor over it, reached by a stair along the east wall: maps, a globe of the road, a bed among books, the seat in the round window."""
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            b.put(x, 5, z, 'Wood_Softwood_Planks')
    for k in range(5):                                                        # the stair, up toward the back
        z = z1 - 2 - k
        b.cut(x1 - 1, 1, z, x1 - 1, 5, z)
        if k:
            b.box(x1 - 1, 1, z, x1 - 1, k, z, 'Wood_Hardwood_Planks')
        b.put(x1 - 1, 1 + k, z, 'Wood_Hardwood_Stairs', SOUTH)
    b.box(x1 - 1, 6, z1 - 1, x1 - 1, 6, z1 - 1, 'Wood_Goldenwood_Fence', SOUTH)
    books(b, [(x, z0 + 1) for x in range(x0 + 1, 1)], SOUTH, 3, y=6, seed=3)
    books(b, [(x, z1 - 1) for x in (x0 + 1, x0 + 2, 2)], NORTH, 3, y=6, seed=5)
    b.put(0, 6, z0 + 3, 'Furniture_Royal_Magic_Carpet')
    b.put(x0 + 1, 6, z0 + 3, 'Bench_Arcane', EAST)
    b.put(1, 6, z1 - 1, 'Furniture_Village_Bench', NORTH)
    b.put(1, 6, z0 + 1, 'Furniture_Village_Chest_Small', SOUTH)
    b.lamp(0, 9, z0 + 3)
    b.box(x0 + 1, 10, z0 + 3, x1 - 1, 10, z0 + 3, 'Wood_Darkwood_Beam', LONG)
    b.goal('round window', .5, 6, z1 - 2.5)


def tower(b):
    porch(b)
    walls(b, -4, 4, -13, -6, 10)
    ground_floor(b, -4, 4, -13, -6)
    upstairs(b, -4, 4, -13, -6)
    # the house keeps a skirt of blue round it, and the tower goes on out of its middle
    b.hip(-4, 4, -13, -6, 11, BLUE, 1, stop=2)
    x0, x1, z0, z1 = -3, 3, -13, -7
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            post = x in (x0, x1) and z in (z0, z1)
            for y in range(11, 19):
                if edge:
                    b.put(x, y, z, 'Wood_Oak_Trunk' if post or z in (z0, z1) and abs(x) == 2 and y < 18 else 'Wood_Darkwood_Planks' if y in (11, 18) else WHITE)
                else:
                    b.cut(x, y, z, x, y, z)
    b.box(-1, 13, z1, 1, 15, z1, 'Empty')
    b.panes(-1, 13, z1, 3, 3, 0, True)
    b.window(x0, 14, -10, WEST, high=2)
    b.window(x1, 14, -10, EAST, high=2)
    b.window(0, 14, z0, NORTH, high=2)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            b.put(x, 11, z, 'Wood_Softwood_Planks')
    b.lamp(0, 17, -10)
    books(b, [(x, z0 + 1) for x in range(x0 + 1, x1 - 1)], SOUTH, 4, y=12, seed=4)
    b.put(x0 + 1, 12, z1 - 1, 'Furniture_Royal_Magic_Chair', EAST)
    b.box(-1, 7, -6, 1, 8, -6, 'Empty')
    b.panes(-1, 7, -6, 3, 2)
    b.put(0, 12, -5, 'Fragment_Rpg_Sign_Read', SOUTH)
    # the platform, a rail round it, and the dome with its slit to the north
    for x in range(-5, 6):
        for z in range(-15, -4):
            if max(abs(x), abs(z + 10)) == 5:
                b.put(x, 18, z, 'Wood_Hardwood_Planks')
            elif max(abs(x), abs(z + 10)) == 4:
                b.put(x, 18, z, 'Wood_Darkwood_Planks')
            elif max(abs(x), abs(z + 10)) < 3:
                b.put(x, 18, z, 'Wood_Softwood_Planks')
    ring = [(x, -15) for x in range(-5, 6)] + [(5, z) for z in range(-14, -4)] + [(x, -5) for x in range(4, -6, -1)] + [(-5, z) for z in range(-6, -15, -1)]
    b.fence(ring, 'Wood_Goldenwood_Fence', 19, shut=True)
    for x, z in ((-5, -15), (5, -15), (5, -5), (-5, -5)):
        b.put(x, 17, z, 'Wood_Darkwood_Stairs', DOWN)
    for x in range(-3, 4):
        for z in range(-13, -6):
            if x in (-3, 3) or z in (-13, -7):
                post = x in (-3, 3) and z in (-13, -7)
                for y in (19, 20, 21):
                    if post or y == 19 or (z == -13):
                        b.put(x, y, z, 'Wood_Oak_Trunk' if post else WHITE if y < 21 else 'Wood_Darkwood_Planks')
                b.put(x, 21, z, 'Wood_Darkwood_Planks')
    y, top = b.hip(-3, 3, -13, -7, 22, BLUE, 1, stop=3)
    b.box(top[0], y, top[2], top[1], y, top[3], BLUE + '_Flat')
    b.put(0, y + 1, -10, 'Rock_Gold_Brick_Wall')
    b.put(0, y + 2, -10, 'Rock_Gold_Brick_Beam')
    # the spyglass: a tube of brass on a stand, out through the open front
    b.post(0, 19, -9, 1, 'Metal_Bronze_Decorative')
    for z in range(-11, -3):
        b.put(0, 20, z, 'Metal_Bronze_Pipe_Large', 4)
    b.put(0, 20, -3, 'Metal_Bronze_Pipe_Large_Mouthpiece', 4)
    b.put(0, 20, -12, 'Metal_Bronze_Pipe_Short', 4)
    b.lamp(2, 20, -11)
    for x in (-3, 3):
        b.banner(x, 9, -5, 'Blue', 3)
