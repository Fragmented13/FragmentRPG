"""The lighthouse on its own rock (stage 3), with a room under its lamp, a gallery round it, a jetty, and the bridge to it.

Drawn from the middle of its rock; y 0 is where its door's ground lies. A stair winds up inside: three steps, a corner, three steps."""
import math

from homekit import EAST, NORTH, SOUTH, WEST, Land, Place, boulder, cell, grow, noise, pick

TOP = 22                                          # the floor of the room under the lamp
WHITE = [('Soil_Clay_Smooth_White', 9), ('Rock_Marble_Brick_Smooth', 2)]
RED = [('Soil_Clay_Smooth_Red', 8), ('Soil_Clay_Smooth_Red2', 3)]
FOOT = [('Rock_Stone_Cobble', 4), ('Rock_Stone_Cobble_Mossy', 4), ('Rock_Stone_Brick_Mossy', 2)]
LONG, DEEPER = 5, 4
LIT, DARK = 'Rock_Crystal_Yellow_Block', 'Metal_Bronze_Decorative'
RING = [(-2, 2), (-1, 2), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (2, -1), (2, -2), (1, -2), (0, -2), (-1, -2), (-2, -2), (-2, -1), (-2, 0), (-2, 1)]


def radius(y):
    return 4.75 - 0.95 * min(1, y / 16.0) if y > 2 else 5.2


def tower(p):
    for y in range(0, TOP + 1):
        r = radius(y)
        for x in range(-6, 7):
            for z in range(-6, 7):
                d = math.hypot(x, z)
                if d > r:
                    continue
                if d > r - 1.15 and max(abs(x), abs(z)) > 2 or max(abs(x), abs(z)) > 2:
                    band = (y - 3) // 5
                    n = pick(FOOT, cell(1, x, y, z)) if y < 3 else pick(RED if band % 2 else WHITE, cell(2, x, y, z))
                    p.put(x, y, z, n)
                elif y == 0:
                    p.put(x, y, z, 'Wood_Hardwood_Planks')
    # the stair: a step at a time round a mast of dark wood
    for y in range(1, TOP):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if abs(a) + abs(b) == 2 and y % 4 == 0 or a == b == 0:
                    p.put(a, y, b, 'Wood_Darkwood_Planks' if a == b == 0 else 'Wood_Darkwood_Beam')
    k, y = 1, 0                                                                # the first step is beside the door, on the south
    turn = {(1, 0): EAST, (0, -1): NORTH, (-1, 0): WEST, (0, 1): SOUTH}
    while y < TOP:
        x, z = RING[k % 16]
        nx, nz = RING[(k + 1) % 16]
        if abs(x) == 2 and abs(z) == 2:
            p.put(x, y, z, 'Wood_Hardwood_Planks')
        else:
            y += 1
            # a stair's low side looks where one comes from
            t = {EAST: WEST, WEST: EAST, NORTH: SOUTH, SOUTH: NORTH}[turn[(nx - x, nz - z)]]
            p.put(x, y, z, 'Wood_Hardwood_Stairs', t)
            p.put(x, y - 1, z, 'Wood_Hardwood_Planks')
        k += 1
    end = RING[(k - 1) % 16]
    # windows on the way up, a lamp by each
    for y, x, z, t in ((6, 4, 0, EAST), (10, 0, -4, NORTH), (14, -4, 0, WEST), (18, 0, 4, SOUTH)):
        for a in (3, 4, 5):
            c = (x // 4 * a if x else 0, z // 4 * a if z else 0)
            for h in (0, 1):
                p.pop((c[0], y + h, c[1]), None)
        s = max(3, math.floor(radius(y)))
        p.put(x // 4 * s, y, z // 4 * s, 'Furniture_Village_Window', t)
        p.put(x // 4 * s, y + 1, z // 4 * s, 'Furniture_Village_Window', t)
    for y in (4, 12, 20):
        p.put(1, y, 0, 'Deco_Lantern_Ceiling')
        p.put(1, y + 1, 0, 'Wood_Darkwood_Planks')
    # the door, to the west, where the bridge comes in
    for y in (1, 2, 3):
        for x in (-5, -4, -3):
            p.pop((x, y, 0), None)
    p.put(-5, 0, 0, 'Rock_Stone_Brick_Smooth')
    p.put(-6, 0, 0, 'Rock_Stone_Brick_Smooth')
    for z in (-1, 1):
        for y in (1, 2, 3):
            p.put(-5, y, z, 'Wood_Darkwood_Planks')
    for z in (-1, 0, 1):
        p.put(-5, 4, z, 'Wood_Darkwood_Planks')
        p.put(-6, 4, z, 'Wood_Darkwood_Roof', WEST)
    p.put(-6, 1, 2, 'Deco_Lantern')
    return end


def head(p, end):
    """The gallery, the keeper's room, the lamp and its roof. Gives the lamp's panes, in the order the light goes round them."""
    y = TOP
    for x in range(-6, 7):
        for z in range(-6, 7):
            d = math.hypot(x, z)
            if d < 6.2 and not (max(abs(x), abs(z)) <= 2):
                p.put(x, y, z, 'Wood_Hardwood_Planks')
                p.put(x, y - 1, z, 'Wood_Darkwood_Planks') if 4.0 < d < 5.3 else None
            if 5.3 <= d < 6.2:
                p.put(x, y + 1, z, 'Wood_Goldenwood_Fence', (EAST if x > 0 else WEST) if abs(x) > abs(z) else (SOUTH if z > 0 else NORTH))
    # the room's floor, but for where the stair comes up
    opened = {end}
    k = RING.index(end)
    for i in range(0, 5):                                                       # room for a head over the last steps
        opened.add(RING[(k - i) % 16])
    for x in range(-2, 3):
        for z in range(-2, 3):
            if (x, z) not in opened or (x, z) == (0, 0):
                p.put(x, y, z, 'Wood_Hardwood_Planks')
    # the lamp: a light in a drum of bronze that is open on one side, and turns (the panes, in the order the opening goes round them)
    panes = [(1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1)]
    for x in range(-1, 2):
        for z in range(-1, 2):
            p.put(x, y + 5, z, 'Wood_Darkwood_Planks')
            p.put(x, y + 9, z, 'Wood_Darkwood_Planks')
            for h in (6, 7, 8):
                p.put(x, y + h, z, LIT if x == z == 0 else DARK)
    # posts from the gallery's inner ring up to the roof
    for x, z in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        p.box(x, y + 1, z, x, y + 9, z, 'Wood_Darkwood_Planks')
    for a in range(-3, 4):
        for x, z in ((a, -3), (a, 3), (-3, a), (3, a)):
            p.put(x, y + 5, z, 'Wood_Darkwood_Planks')
            p.put(x, y + 9, z, 'Wood_Darkwood_Planks')
    # low walls of the room, open to the gallery on the west
    for a in range(-2, 3):
        for x, z, t in ((a, -3, NORTH), (a, 3, SOUTH), (3, a, EAST), (-3, a, WEST)):
            if x == -3 and abs(a) < 2:
                continue
            p.put(x, y + 1, z, 'Soil_Clay_Smooth_White')
            for h in (2, 3, 4):
                if h == 4:
                    p.put(x, y + h, z, 'Soil_Clay_Smooth_Red')
                elif abs(a) == 2:
                    p.put(x, y + h, z, 'Soil_Clay_Smooth_White')
                else:
                    p.put(x, y + h, z, 'Furniture_Village_Window', t)
    # the roof
    for r in range(4, 0, -1):
        h = y + 10 + (4 - r)
        for a in range(-r, r + 1):
            p.put(a, h, r, 'Wood_Darkwood_Roof', SOUTH)
            p.put(a, h, -r, 'Wood_Darkwood_Roof', NORTH)
            p.put(r, h, a, 'Wood_Darkwood_Roof', EAST)
            p.put(-r, h, a, 'Wood_Darkwood_Roof', WEST)
        for a in range(-r + 1, r):
            for b in range(-r + 1, r):
                if r < 4:
                    p.put(a, h, b, 'Wood_Darkwood_Planks')
    for a in range(-3, 4):
        for b in range(-3, 4):
            p.put(a, y + 9, b, 'Wood_Darkwood_Planks')
    p.put(0, y + 14, 0, 'Wood_Darkwood_Planks')
    p.put(0, y + 15, 0, 'Wood_Darkwood_Beam')
    p.put(0, y + 16, 0, 'Wood_Darkwood_Beam')
    p.put(1, y + 16, 0, 'Cloth_Block_Wool_Red')
    p.put(2, y + 16, 0, 'Cloth_Block_Wool_Red')
    # what she has up there: a bed nobody slept in, a chair by the window, books for the nights
    free = [c for c in ((x, z) for x in range(-2, 3) for z in range(-2, 3)) if c not in opened and c != (0, 0)]
    for n, (x, z), t in (('Furniture_Ancient_Chair', (1, 0), WEST), ('Deco_Book_Pile_Large', (0, 1), 0), ('Furniture_Tavern_Barrel', (-1, -1), 0)):
        if (x, z) in free:
            p.put(x, y + 1, z, n, t)
    return [[(x, y + h, z) for h in (6, 7, 8)] for x, z in panes]


def rock(p):
    i = Land([(0, 0, 8.4, 7.8), (4, 3, 6.5, 6.0), (-7.4, -6, 6.4, 5.6)], 13, 611, wild=.2)
    i.rolls = 1.6
    i.lifts = [lambda x, z: 2.4 * max(0, 1 - math.hypot(x - 5, z - 6) / 4)]
    i.floors = [(lambda x, z: max(0.0, math.hypot(x, z) - 5.6), 0, 2.2), (lambda x, z: max(0.0, abs(z) - 1.6) if x < 0 else 9, 0, 2.0),
                (lambda x, z: math.hypot(max(-13 - x, 0, x + 3), max(-11 - z, 0, z + 2)), 0, 1.5)]       # where the chart room stands (base_light)
    i.build(p, 'Soil_Grass', 'Rock_Stone', [('Rock_Stone', 5), ('Rock_Stone_Mossy', 3), ('Rock_Shale', 2)], [('Rock_Shale', 3), ('Rock_Slate', 4)], [(('Plant_Vine_Hanging', 4), 6), (('Plant_Roots_Leafy', 1), 2), (None, 5)])
    for (x, z), t in i.tops.items():
        r = cell(31, x, z)
        if math.hypot(x, z) > 5.4 and r < 0.5 or i.edge(x, z) > .82 and r < .75:
            p.put(x, t, z, pick(['Rock_Stone', 'Rock_Stone_Mossy', 'Soil_Gravel_Mossy'], cell(32, x, z)))
    return i


def lighthouse():
    """The rock and what stands on it; the lamp's panes in their order; its land."""
    p = Place()
    i = rock(p)
    for (x, y, z) in [c for c in p if c[1] > 0 and math.hypot(c[0], c[2]) < 6.2]:
        del p[(x, y, z)]
    end = tower(p)
    panes = head(p, end)
    keep = {(x, z) for x in range(-9, 0) for z in (-1, 0, 1)} | {(x, z) for x in range(-13, -3) for z in range(-11, -1)}
    for x, z in ((-7, 0), (-8, 0), (-7, 1), (-6, 1), (-6, -1), (-7, -1)):
        if (x, z) in i.tops:
            p.put(x, i.tops[(x, z)], z, pick(['Rock_Stone_Cobble', 'Rock_Stone_Cobble_Mossy', 'Soil_Pathway'], cell(33, x, z)))
    # the jetty, south, out over nothing, and a boat that has nowhere to float
    for z in range(6, 17):
        for x in (-1, 0, 1):
            if (x, z) in i.tops and z < 8 and i.tops[(x, z)] > 0:
                for y in range(1, i.tops[(x, z)] + 3):
                    p.pop((x, y, z), None)
            p.put(x, 0, z, 'Wood_Softwood_Planks' if cell(34, x, z) < .8 else 'Wood_Hardwood_Planks')
            for y in (1, 2, 3):
                if p.get((x, y, z), ('',))[0].startswith(('Soil', 'Rock')):
                    p.pop((x, y, z))
            keep.add((x, z))
    for z in (10, 15):
        for x in (-2, 2):
            p.box(x, -4, z, x, 1, z, 'Wood_Oak_Trunk')
        for x in (-1, 0, 1):
            p.put(x, -1, z, 'Wood_Oak_Trunk', LONG)
    p.put(-2, 2, 15, 'Deco_Lantern')
    p.put(1, 1, 9, 'Furniture_Tavern_Barrel')
    p.put(-1, 1, 11, 'Halloween_Basket_Straw')
    p.put(1, 1, 12, 'Food_Fish_Raw')
    boulder(p, 6, i.tops.get((6, 6), 1), 6, 2.2, 2.4, 612, [('Rock_Stone', 4), ('Rock_Stone_Mossy', 3)], 'Plant_Moss_Rug_Green')
    grow(p, i, 613, [('Plant_Grass_Lush', 5), ('Plant_Grass_Rocky', 4), ('Plant_Fern', 2), ('Plant_Flower_Common_White2', 1), ('Plant_Bush_Green', 1), ('Plant_Grass_Lush_Short', 4)], .9, lambda x, z: math.hypot(x, z) > 5.6, keep)
    return p, panes, i


def bridge(p, x0, x1, z, y, sag=0.8):
    """A bridge of rope and boards along x, hanging a little; one walks it without a jump."""
    n = x1 - x0
    for x in range(x0, x1 + 1):
        t = (x - x0) / n
        v = y - sag * math.sin(math.pi * t)
        low = math.floor(v + 0.25)
        part = v - low
        for q in (z, z + 1):
            if part >= 0.25:
                p.put(x, low + 1, q, 'Wood_Softwood_Planks_Half')
                h = low + 1
            else:
                p.put(x, low, q, 'Wood_Softwood_Planks' if cell(41, x, q) < .8 else 'Wood_Hardwood_Planks')
                h = low
        for q in (z - 1, z + 2):
            if 0 < x - x0 < n:
                p.put(x, h + 1, q, 'Deco_Rope', LONG)
    for x in (x0, x1):
        for q in (z - 1, z + 2):
            p.box(x, y - 1, q, x, y + 2, q, 'Wood_Oak_Trunk')
            p.put(x, y + 3, q, 'Deco_Lantern')
