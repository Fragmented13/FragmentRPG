"""Kit's harbour on the quay: a crane, crates, a boat to row out in, and from the second level on a shed under a grey-blue roof. The ship herself lies behind it: her masts
are its sign from the gate, since the houses stand before the quay.

1  the crane, one boat, whatever came in last
2  the shed with a table of maps, a mast for signals
"""
from homekit import EAST, NORTH, SOUTH, WEST

LONG, DEEPER, DOWN = 5, 4, 8
ROOF = 'Wood_Lightwood_Roof'
WHEEL = 'Fragment_Rpg_Wheel'


BOARDS = [('Wood_Softwood_Planks', 7), ('Wood_Hardwood_Planks', 3)]


def ship(b, level):
    from home_base import drawing
    b.apron(-2, 0, 6, 2, BOARDS, .8)
    if level == 0:                                                            # boards need no spade: a rope on four posts, and timber
        for x, z in ((0, -6), (5, -6), (0, -1), (5, -1)):
            b.post(x, 1, z, 2, 'Wood_Softwood_Beam')
            b.put(x, 3, z, 'Furniture_Flag_Small_Red', EAST)
        for x in range(1, 5):
            b.put(x, 1, -6, 'Deco_Rope', LONG)
        for z in range(-5, -1):
            b.put(5, 1, z, 'Deco_Rope', DEEPER)
        for a in range(3):
            for x in (2, 3):
                b.put(x, 1, -2 - a, 'Wood_Oak_Trunk', LONG)
        for x in (2, 3):
            b.put(x, 2, -3, 'Wood_Birch_Trunk', LONG)
        drawing(b, 1, 1)
        b.keeps(3, 1, .6, 1.4, 1.6, 'point')
        return
    b.put(1, 1, 1, WHEEL)                                                     # the wheel on its post: F there
    b.touches(1.5, 1.5, 1.5, 2.1)
    b.keeps(1.5, 1, .3, 1.5, 8, 'steer')
    boat(b, 8, -4)
    [None, crane, shed, shed][level](b)


def boat(b, x, z, sail=None):
    """A boat for two, tied up beside the quay: three wide, six long, its bow away from the island."""
    for k in range(6):
        wide = 0 if k in (0, 5) else 1
        for a in range(-wide, wide + 1):
            b.put(x + a, -1, z - 3 + k, 'Wood_Hardwood_Planks')
            if abs(a) == wide:
                b.put(x + a, 0, z - 3 + k, 'Wood_Redwood_Planks_Half')
    for k in (-1, 1):
        b.put(x, 0, z + k, 'Wood_Softwood_Planks_Half')
    b.put(x - 2, 0, z, 'Deco_Rope', LONG)
    if sail:
        b.post(x, 0, z, 7, 'Wood_Hardwood_Beam')
        for a in (-1, 0, 1):
            for y in (3, 4, 5):
                b.put(x + a, y, z - 1, 'Cloth_Roof_%s_Vertical' % (sail if (a + y) % 3 == 0 else 'White'), SOUTH)


def goods(b, cells):
    """Crates and barrels, two high here and there."""
    for k, (x, z) in enumerate(cells):
        b.put(x, 1, z, 'Furniture_Tavern_Barrel' if k % 3 == 1 else 'Furniture_Village_Crate')
        if k % 3 == 0:
            b.put(x, 2, z, ('Halloween_Basket_Straw', 'Food_Fish_Raw_Rare', 'Deco_Bucket')[k // 3 % 3])


def hoist(b, x, z, high, reach):
    """A crane: a mast, an arm out over the edge with a strut under it, a rope, and what hangs from it."""
    b.post(x, 1, z, high, 'Wood_Redwood_Trunk')
    for a, c in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        b.put(x + a, 1, z + c, 'Wood_Hardwood_Planks')
    for k in range(-2, reach + 1):
        b.put(x, high + 1, z - k, 'Wood_Redwood_Trunk', DEEPER)
    for k in (1, 2):
        b.put(x, high - 2 + k, z - k, 'Wood_Darkwood_Stairs', SOUTH + DOWN)
    b.box(x, high - 4, z - reach, x, high, z - reach, 'Deco_Rope')
    b.put(x, high - 5, z - reach, 'Furniture_Village_Crate')
    b.box(x, 2, z + 2, x, high, z + 2, 'Deco_Rope')
    b.put(x, high + 2, z, 'Deco_Lantern')


def crane(b):
    hoist(b, 2, -3, 9, 5)
    goods(b, [(4, -5), (5, -5), (5, -4), (4, -1), (0, -6), (5, -2)])
    b.put(4, 1, 0, 'Deco_Lantern')
    b.uses('fish', .5, 1, -4.4, .5, -12)
    b.goal('harbour', 3.5, 1, -1.5)


def shed(b):
    hoist(b, 6, -2, 11, 6)
    x0, x1, z0, z1 = 0, 4, -6, -2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            corner = x in (x0, x1) and z in (z0, z1)
            if not (x in (x0, x1) or z in (z0, z1)):
                continue
            for y in range(1, 5):
                if corner:
                    b.put(x, y, z, 'Wood_Oak_Trunk')
                elif y == 4 or y == 1 and z != z1 or x == x0 and z < -3 or x == x1:
                    b.put(x, y, z, 'Wood_Darkwood_Planks' if y == 4 else 'Wood_Lightwood_Planks')
    b.window(x1, 2, -4, EAST, high=2)
    b.window(x0, 2, -4, WEST, high=2)
    y, top = b.hip(x0, x1, z0, z1, 5, ROOF)
    b.close(y, top, ROOF)
    b.post(2, y, -4, 5, 'Wood_Hardwood_Beam')                                 # the mast for signals over it
    for k, c in enumerate(('Blue', 'White', 'Red')):
        b.put(3, y + 4 - k, -4, 'Cloth_Roof_%s_Vertical' % c, SOUTH)
    b.put(2, 1, -4, 'Furniture_Human_Ruins_Desk', SOUTH)                      # the maps: what they are to look for
    b.put(2, 2, -4, 'Deco_Map')
    b.put(1, 2, -4, 'Furniture_Tavern_Candle')
    b.put(3, 1, -5, 'Furniture_Tavern_Stool')
    b.put(1, 1, -5, 'Furniture_Village_Chest_Small', SOUTH)
    b.box(1, 5, -3, 3, 5, -3, 'Wood_Darkwood_Beam', LONG)
    b.lamp(3, 4, -3)
    for z in (-1, 0):
        b.put(0, 4, z, 'Wood_Darkwood_Beam', DEEPER)
    b.put(0, 3, 0, 'Fragment_Rpg_Sign_Sail', EAST)
    goods(b, [(5, -6), (5, 0), (4, 1), (5, -5), (3, 0)])
    b.uses('fish', 5.5, 1, -3.4, 5.5, -12)
    b.goal('harbour', 1.5, 1, -2.5)
