"""The bell tower on its rock, the market before it, and the lamps on their ropes (stage 5)."""
import math

from home_light import RING
from homekit import EAST, NORTH, SOUTH, WEST, Land, Place, cell, grow, pick

LONG, DEEPER = 5, 4
FLOOR = 18                                        # where the bell hangs over
BRICK = [('Soil_Clay_Brick', 24), ('Soil_Clay_Cobble_Orange', 1)]
GOLD = 'Rock_Gold_Brick_Smooth'


def wind(p, top, start, foot):
    """A stair round the walls of a room five by five: three steps, a corner, three steps. Gives the last step and the cells over its last ones."""
    turn = {(1, 0): WEST, (0, -1): SOUTH, (-1, 0): EAST, (0, 1): NORTH}        # a stair's low side looks where one comes from
    k, y = start, 0
    while y < top:
        x, z = RING[k % 16]
        nx, nz = RING[(k + 1) % 16]
        if abs(x) == 2 and abs(z) == 2:
            p.put(x, y, z, foot)
        else:
            y += 1
            p.put(x, y, z, foot.replace('Planks', 'Stairs'), turn[(nx - x, nz - z)])
            p.put(x, y - 1, z, foot)
        k += 1
    return RING[(k - 1) % 16], {RING[(k - 1 - i) % 16] for i in range(5)}


def tower():
    """From the middle of its rock; y 0 is its door's ground, the door to the west."""
    p = Place()
    i = Land([(0, 0, 7.4, 7.0), (2, -3, 5.5, 5.0)], 13, 811, wild=.2)
    i.rolls = 1.2
    i.floors = [(lambda x, z: max(0.0, math.hypot(x, z) - 5.0), 0, 2.0), (lambda x, z: max(0.0, abs(z) - 1.6) if x < 0 else 9, 0, 2.0)]
    i.build(p, 'Soil_Grass', 'Soil_Dirt', [('Rock_Stone', 5), ('Rock_Stone_Mossy', 3)], [('Rock_Shale', 3), ('Rock_Slate', 4)], [(('Plant_Vine_Hanging', 4), 6), (('Plant_Roots_Leafy', 1), 2), (None, 5)])
    for c in [c for c in p if c[1] > 0 and max(abs(c[0]), abs(c[2])) <= 4]:
        del p[c]
    for y in range(0, FLOOR + 1):
        for x in range(-3, 4):
            for z in range(-3, 4):
                edge = max(abs(x), abs(z)) == 3
                if not edge:
                    if y == 0:
                        p.put(x, y, z, 'Rock_Stone_Brick_Smooth')
                    continue
                corner = abs(x) == 3 and abs(z) == 3
                n = 'Rock_Stone_Cobble_Mossy' if y < 2 else 'Rock_Marble_Brick' if corner else 'Rock_Marble_Brick_Decorative' if y in (8, 16) else pick(BRICK, cell(1, x, y, z))
                p.put(x, y, z, n)
    for s in (-4, 4):                                                          # buttresses at its foot
        for q in (-3, 3):
            for a, b in ((s, q), (q, s)):
                for y in range(0, 5):
                    p.put(a, y, b, 'Rock_Stone_Brick_Mossy' if cell(2, a, y, b) < .4 else 'Rock_Stone_Brick')
                p.put(a, 5, b, 'Rock_Stone_Brick_Half')
    end, over = wind(p, FLOOR, 1, 'Wood_Hardwood_Planks')
    for y in (5, 11):                                                          # slits of windows, and a lamp behind each
        for x, z, t in ((3, 0, EAST), (0, 3, SOUTH), (0, -3, NORTH), (-3, 0, WEST)):
            if (x, y) == (-3, 5):
                continue
            for h in (0, 1):
                p.put(x, y + h, z, 'Furniture_Village_Window', t)
    p.put(0, 13, 0, 'Deco_Lantern_Ceiling')
    p.box(0, 14, 0, 0, FLOOR, 0, 'Deco_Iron_Chain_Small')
    # the belfry: a floor, a rail, four corners, and the bell between them
    for x in range(-4, 5):
        for z in range(-4, 5):
            if max(abs(x), abs(z)) == 4:
                p.put(x, FLOOR, z, 'Rock_Marble_Brick_Smooth')
                p.put(x, FLOOR + 1, z, 'Rock_Marble_Brick_Wall', EAST if abs(x) == 4 else SOUTH)
            elif max(abs(x), abs(z)) < 3 and (x, z) not in over:
                p.put(x, FLOOR, z, 'Wood_Hardwood_Planks')
    for x in (-3, 3):
        for z in (-3, 3):
            p.box(x, FLOOR + 1, z, x, FLOOR + 6, z, 'Rock_Marble_Brick_Pillar_Middle')
            p.put(x, FLOOR + 1, z, 'Rock_Marble_Brick_Pillar_Base')
    for a in range(-3, 4):
        for b in range(-3, 4):
            p.put(a, FLOOR + 7, b, 'Wood_Hardwood_Planks')
            if max(abs(a), abs(b)) == 3 and min(abs(a), abs(b)) == 2:
                p.put(a, FLOOR + 6, b, 'Rock_Marble_Brick_Half', 8)
    y = FLOOR + 3
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if a or b:
                p.put(a, y, b, GOLD)
            p.put(a, y + 1, b, GOLD)
            if abs(a) + abs(b) < 2:
                p.put(a, y + 2, b, GOLD)
    p.put(0, y, 0, 'Deco_Iron_Chain_Small')
    p.put(0, y + 3, 0, 'Deco_Iron_Chain_Small')
    p.put(-2, FLOOR + 6, 2, 'Deco_Lantern_Ceiling')
    p.put(2, FLOOR + 6, -2, 'Deco_Lantern_Ceiling')
    # a steep blue roof, and a gold ball on it
    for k in range(5):
        r, h = 4 - k, FLOOR + 7 + 2 * k
        for a in range(-r, r + 1):
            p.put(a, h, r, 'Wood_Redwood_Roof_Steep', SOUTH)
            p.put(a, h, -r, 'Wood_Redwood_Roof_Steep', NORTH)
            p.put(r, h, a, 'Wood_Redwood_Roof_Steep', EAST)
            p.put(-r, h, a, 'Wood_Redwood_Roof_Steep', WEST)
        for a in range(-r + 1, r):
            for b in range(-r + 1, r):
                for q in (0, 1):
                    if k:
                        p.put(a, h + q, b, 'Wood_Redwood_Planks')
    p.box(0, FLOOR + 15, 0, 0, FLOOR + 17, 0, 'Wood_Redwood_Planks')
    p.put(0, FLOOR + 18, 0, GOLD)
    # its door
    for h in (1, 2, 3):
        p.pop((-3, h, 0), None)
    p.put(-3, 4, 0, 'Rock_Marble_Brick_Ornate')
    p.put(-4, 1, 1, 'Deco_Lantern')
    for x in range(-8, -3):
        for z in (-1, 0):
            if (x, z) in i.tops:
                p.put(x, i.tops[(x, z)], z, pick(['Rock_Stone_Cobble', 'Rock_Stone_Cobble_Mossy', 'Soil_Pathway'], cell(3, x, z)))
    grow(p, i, 812, [('Plant_Grass_Lush', 5), ('Plant_Fern', 3), ('Plant_Flower_Common_White2', 1), ('Plant_Bush_Green', 1), ('Plant_Flower_Common_Blue2', 1)], .9, lambda x, z: max(abs(x), abs(z)) > 4,
         {(x, z) for x in range(-9, 0) for z in (-1, 0, 1)})
    stand = next(c for c in RING if c not in over and abs(c[0]) == 2 and abs(c[1]) < 2 and (-c[0], c[1]) in over or c == RING[0])
    return p, i, stand


def stall(put, x, z, y, looks, cloth, goods):
    """Four posts, a counter, a striped cloth; five wide along x, its front to the north or the south."""
    front = z - 1 if looks == NORTH else z + 1
    back = z + 1 if looks == NORTH else z - 1
    for a in (x - 2, x + 2):
        for h in (1, 2, 3):
            put(a, y + h, back, 'Wood_Softwood_Beam')
            put(a, y + h, front, 'Wood_Softwood_Beam')
    put(x - 1 if looks == NORTH else x, y + 1, front, 'Furniture_Village_Counter', looks)
    put(x + 1, y + 1, front, 'Furniture_Village_Crate')
    for a in range(x - 2, x + 3):
        c = cloth if (a - x) % 2 else 'White'
        put(a, y + 4, front, 'Cloth_Roof_%s_Shallow' % c, looks)
        put(a, y + 4, back, 'Cloth_Roof_%s_Shallow' % c, (looks + 2) % 4)
    for k, n in enumerate(goods):
        put(x - 1 + k, y + 2, front, n)


def festoon(p, a, b, lamps, drop=3, every=3):
    """A rope from one place to another along x or z, and what hangs from it, a lamp every so many blocks. It only takes cells that are free."""
    (x0, y0, z0), (x1, y1, z1) = a, b
    n = max(abs(x1 - x0), abs(z1 - z0))
    dx, dz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0)
    down, up = {(1, 0): (EAST, WEST), (-1, 0): (WEST, EAST), (0, 1): (SOUTH, NORTH), (0, -1): (NORTH, SOUTH)}[(dx, dz)]
    low = min(y0, y1) - drop
    y, cells = y0, []
    for k in range(n + 1):
        x, z = x0 + dx * k, z0 + dz * k
        if y > low and n - k > y1 - low:
            y -= 1
            cells.append((x, y, z, 'Deco_Rope_Diagonal', down))
        elif n - k < y1 - y:
            cells.append((x, y, z, 'Deco_Rope_Diagonal', up))
            y += 1
        else:
            cells.append((x, y, z, 'Deco_Rope', LONG if dx else DEEPER))
    for x, y, z, r, t in cells:
        if p.free(x, y, z):
            p.put(x, y, z, r, t)
    flat = [c for c in cells if c[3] == 'Deco_Rope']
    for k, c in enumerate(flat[1::every]):
        m = (k * 7 + 3) % 3
        for q in range(m):
            if p.free(c[0], c[1] - 1 - q, c[2]):
                p.put(c[0], c[1] - 1 - q, c[2], 'Deco_Rope')
        if p.free(c[0], c[1] - 1 - m, c[2]):
            p.put(c[0], c[1] - 1 - m, c[2], lamps[k % len(lamps)])
