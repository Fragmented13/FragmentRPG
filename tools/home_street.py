"""The street (stage 4): three houses that nobody came back to, each still on the ground it stood on, sand, snow and ash, along a
street of boards south of the island; a well, and a yard to train in. Everything is drawn in the island's own places: y 0 is
the fire's ground."""
import math

from homekit import EAST, NORTH, SOUTH, WEST, Isle, Place, boulder, cell, grow, noise, pick

LONG, DEEPER, DOWN = 5, 4, 8
STREET = (28, 30)                                 # from z to z
SAND, SNOW, ASH, YARD = (-16, 37), (1, 39), (18, 37), (-31, 33)
HANG = [(('Plant_Vine_Hanging', 4), 6), (('Plant_Roots_Leafy', 1), 2), (None, 5)]


def ground(p, at, rx, rz, seed, turf, soil, rock, dark, hang=(), deep=10):
    """A house's own ground: level where the house stands, ragged at its edge."""
    i = Isle(at[0], at[1], rx, rz, deep, seed, flat=.35, wild=.16)
    i.level = [(at[0], at[1], min(rx, rz) - 1.4)]
    i.build(p, turf, soil, rock, dark, hang)
    return i


def gable(p, x0, x1, z0, z1, y, roof, flat, fill, over=1):
    """A roof whose ridge runs along x, its eaves so many blocks out; the two gable ends are filled."""
    n = (z1 - z0) // 2 + over
    for k in range(n + 1):
        a, b = z0 - over + k, z1 + over - k
        for x in range(x0 - over, x1 + over + 1):
            if a < b:
                p.put(x, y + k, a, roof, NORTH)
                p.put(x, y + k, b, roof, SOUTH)
            elif a == b:
                p.put(x, y + k, a, flat)
        for z in range(a + 1, b):
            for x in (x0, x1):
                if z0 <= z <= z1:
                    p.put(x, y + k, z, fill(x, y + k, z))
    return y + n


def room(p, x0, x1, z0, z1, high, wall, post, floor, door=None):
    """Four walls with posts at the corners, a floor, and a way in from the street (north)."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            p.put(x, 0, z, floor(x, z))
            edge = x in (x0, x1) or z in (z0, z1)
            for y in range(1, high + 1):
                if x in (x0, x1) and z in (z0, z1):
                    p.put(x, y, z, post)
                elif edge:
                    p.put(x, y, z, wall(x, y, z))
                else:
                    p.pop((x, y, z), None)
    for x in door or ():
        for y in (1, 2):
            p.pop((x, y, z0), None)


def window(p, x, y, z, turn, name, high=2):
    for k in range(high):
        p.put(x, y + k, z, name, turn)


def sand_house(p):
    """A house of sandstone with a roof to sit on, and a stair up to it outside."""
    cx, cz = SAND
    i = ground(p, SAND, 8.8, 7.6, 701, 'Soil_Sand', 'Rock_Sandstone', [('Rock_Sandstone', 5), ('Rock_Sandstone_Red', 2)], [('Rock_Sandstone_Red', 3), ('Rock_Shale', 2)], [(('Plant_Vine_Hanging', 3), 1), (None, 6)])
    x0, x1, z0, z1 = cx - 4, cx + 3, cz - 4, cz + 2
    wall = lambda x, y, z: 'Rock_Sandstone_Brick_Decorative' if y == 4 else pick([('Rock_Sandstone_Brick_Smooth', 5), ('Rock_Sandstone_Brick', 3), ('Rock_Sandstone_Cobble', 1)], cell(1, x, y, z))
    room(p, x0, x1, z0, z1, 4, wall, 'Rock_Sandstone_Brick_Pillar_Middle', lambda x, z: 'Rock_Sandstone_Brick_Smooth' if (x + z) % 2 else 'Rock_Sandstone_Red_Brick_Smooth', (cx - 1, cx))
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        p.put(x, 1, z, 'Rock_Sandstone_Brick_Pillar_Base')
        p.put(x, 5, z, 'Rock_Sandstone_Brick_Ornate')
        p.put(x, 6, z, 'Furniture_Desert_Lantern')
    for x in range(x0, x1 + 1):                                               # its roof, with a low wall round it
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                if (x, z) not in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
                    p.put(x, 5, z, 'Rock_Sandstone_Brick_Smooth_Half')
            else:
                p.put(x, 4, z, 'Rock_Sandstone_Brick_Smooth')
    window(p, cx - 3, 2, z0, NORTH, 'Furniture_Desert_Window')
    window(p, cx + 2, 2, z0, NORTH, 'Furniture_Desert_Window')
    window(p, x1, 2, cz - 1, EAST, 'Furniture_Desert_Window')
    for x in range(cx - 3, cx + 3):                                           # an awning over the door
        p.put(x, 3, z0 - 2, 'Cloth_Roof_%s_Shallow' % ('Red' if x % 2 else 'White'), NORTH)
    for x in (cx - 3, cx + 2):
        p.box(x, 1, z0 - 2, x, 2, z0 - 2, 'Wood_Tropicalwood_Beam')
    for k in range(4):                                                        # the stair, on the west side
        if k:
            p.box(x0 - 1, 1, z1 - 1 - k, x0 - 1, k, z1 - 1 - k, 'Rock_Sandstone_Brick')
        p.put(x0 - 1, 1 + k, z1 - 1 - k, 'Rock_Sandstone_Brick_Stairs', SOUTH)
    p.box(x0 - 1, 1, z0, x0 - 1, 4, z0, 'Rock_Sandstone_Brick')
    p.pop((x0, 5, z0 + 1), None)
    for z in range(z0, z0 + 2):
        p.put(x0 - 1, 4, z, 'Rock_Sandstone_Brick_Smooth')
        p.box(x0 - 1, 1, z, x0 - 1, 3, z, 'Rock_Sandstone_Brick')
    # inside, and up on the roof under a cloth
    p.put(x1 - 2, 1, z1 - 1, 'Furniture_Desert_Chest_Large', NORTH)
    p.put(x0 + 1, 1, z1 - 1, 'Furniture_Feran_Pot_Secondary')
    p.put(cx, 1, cz - 1, 'Furniture_Desert_Chair', NORTH)
    p.put(cx - 1, 3, cz - 1, 'Furniture_Desert_Lantern_Ceiling')
    p.put(cx + 1, 5, cz, 'Furniture_Desert_Chair', NORTH)
    p.put(cx - 1, 5, cz, 'Furniture_Feran_Stool')
    for x in range(cx - 2, cx + 2):
        p.put(x, 8, cz, 'Cloth_Roof_Blue_Shallow' if x % 2 else 'Cloth_Roof_White_Shallow', NORTH)
    for x in (cx - 2, cx + 1):
        p.box(x, 5, cz - 1, x, 7, cz - 1, 'Wood_Tropicalwood_Beam')
        p.box(x, 5, cz + 1, x, 7, cz + 1, 'Wood_Tropicalwood_Beam')
    # what grows there
    for x, z, n in ((cx + 5, cz - 3, 'Plant_Cactus_2'), (cx - 7, cz + 1, 'Plant_Cactus_1'), (cx + 6, cz + 1, 'Plant_Bush_Arid_Palm'), (cx + 5, cz + 3, 'Plant_Cactus_Ball_1'), (cx - 6, cz + 3, 'Plant_Grass_Arid'), (cx - 3, cz + 4, 'Plant_Grass_Arid_Tall'),
                    (cx + 1, cz + 4, 'Plant_Bush_Arid_Sharp'), (cx + 5, cz - 1, 'Furniture_Feran_Pot'), (cx + 5, cz, 'Furniture_Feran_Pot_Secondary'), (cx - 6, cz - 4, 'Plant_Grass_Arid')):
        if (x, z) in i.tops and p.free(x, i.tops[(x, z)] + 1, z):
            p.put(x, i.tops[(x, z)] + 1, z, n)
    return i


def snow_house(p):
    """A cabin of logs under a white roof, with a fire inside and a snowman who has waited longest of all."""
    cx, cz = SNOW
    i = ground(p, SNOW, 9.2, 8.0, 711, 'Soil_Snow', 'Soil_Dirt_Cold', [('Rock_Shale', 5), ('Rock_Slate', 1)], [('Rock_Slate', 4), ('Rock_Shale', 2)], (), 11)
    x0, x1, z0, z1 = cx - 4, cx + 4, cz - 4, cz + 2
    wall = lambda x, y, z: 'Rock_Shale_Cobble' if y == 1 else 'Wood_Darkwood_Planks'
    room(p, x0, x1, z0, z1, 4, wall, 'Wood_Fir_Trunk', lambda x, z: 'Wood_Hardwood_Planks', (cx - 1, cx))
    for x in range(x0 + 1, x1):                                               # its logs lie along it
        for z in (z0, z1):
            for y in (2, 3, 4):
                if p.get((x, y, z), ('',))[0] == 'Wood_Darkwood_Planks':
                    p.put(x, y, z, 'Wood_Fir_Trunk', LONG)
    for z in range(z0 + 1, z1):
        for x in (x0, x1):
            for y in (2, 3, 4):
                p.put(x, y, z, 'Wood_Fir_Trunk', DEEPER)
    top = gable(p, x0, x1, z0, z1, 5, 'Rock_Marble_Brick_Roof', 'Rock_Marble_Brick_Smooth_Half', lambda x, y, z: 'Wood_Darkwood_Planks')
    for x, z, t in ((cx - 3, z0, NORTH), (cx + 2, z0, NORTH), (cx + 3, z0, NORTH), (cx, z1, SOUTH), (cx + 1, z1, SOUTH)):
        window(p, x, 2, z, t, 'Furniture_Village_Window')
    window(p, x0, 2, cz - 1, WEST, 'Furniture_Village_Window')
    p.box(x1 - 1, 5, cz, x1 - 1, top + 2, cz, 'Rock_Shale_Cobble')            # the chimney
    p.box(x1 - 1, 1, cz, x1 - 1, 4, cz, 'Rock_Shale_Cobble')
    p.put(x1 - 1, top + 3, cz, 'Rock_Shale_Cobble_Half')
    p.put(x1 - 1, top + 4, cz, 'Fragment_Rpg_Smoke')
    p.put(x1 - 1, 1, cz, 'Rock_Shale_Brick_Ornate')
    p.put(x1 - 2, 1, cz, 'Fragment_Rpg_Fire')
    p.put(x1 - 1, 1, cz - 1, 'Rock_Shale_Cobble')
    p.put(x1 - 1, 1, cz + 1, 'Rock_Shale_Cobble')
    p.put(x0 + 1, 1, cz - 1, 'Furniture_Village_Bed', SOUTH)
    p.put(cx, 1, cz, 'Furniture_Lumberjack_Chair', EAST)
    p.put(cx - 1, 1, z1 - 1, 'Furniture_Lumberjack_Chest_Large', NORTH)
    p.put(cx + 1, 4, cz - 1, 'Furniture_Kweebec_Lantern_Ceiling')
    p.put(cx + 1, 5, cz - 1, 'Wood_Fir_Trunk', DEEPER)
    for z in range(z0 + 1, z1):
        p.put(cx + 1, 5, z, 'Wood_Fir_Trunk', DEEPER)
    p.put(cx - 2, 1, z0 - 1, 'Deco_Lantern')
    p.put(cx + 1, 1, z0 - 1, 'Furniture_Christmas_Chest_Small_Red')
    # the snowman
    sx, sz = cx + 7, cz - 3
    g = i.tops.get((sx, sz), 0)
    p.put(sx, g + 1, sz, 'Soil_Snow_Brick')
    p.put(sx, g + 2, sz, 'Soil_Snow')
    p.put(sx, g + 3, sz, 'Deco_Bucket')
    for x, z, n in ((cx - 7, cz - 2, 'Plant_Bush_Winter_Snow'), (cx - 6, cz + 3, 'Plant_Bush_Winter_Red'), (cx + 6, cz + 2, 'Plant_Bush_Winter_Snow'), (cx + 3, cz + 5, 'Plant_Grass_Snowy'), (cx - 3, cz + 5, 'Plant_Grass_Snowy_Tall'), (cx - 6, cz - 4, 'Plant_Grass_Snowy'),
                    (cx + 6, cz - 1, 'Plant_Grass_Snowy_Short'), (cx - 7, cz, 'Plant_Grass_Snowy')):
        if (x, z) in i.tops and p.free(x, i.tops[(x, z)] + 1, z):
            p.put(x, i.tops[(x, z)] + 1, z, n)
    return i


def ash_house(p):
    """A dark house with a steep roof, on ground that is still warm."""
    cx, cz = ASH
    i = ground(p, ASH, 8.6, 7.8, 721, 'Soil_Ash', 'Rock_Volcanic', [('Rock_Volcanic', 5), ('Rock_Basalt', 2)], [('Rock_Basalt', 4), ('Rock_Volcanic', 2)], (), 11)
    x0, x1, z0, z1 = cx - 3, cx + 4, cz - 4, cz + 2
    wall = lambda x, y, z: pick([('Rock_Basalt_Cobble', 3), ('Rock_Volcanic_Cobble', 2)], cell(4, x, y, z)) if y == 1 else 'Wood_Village_Wall_RedDark_Full' if (x + z) % 3 == 0 and y in (3, 4) else 'Wood_Blackwood_Planks'
    room(p, x0, x1, z0, z1, 4, wall, 'Wood_Blackwood_Ornate', lambda x, z: 'Rock_Basalt_Brick_Smooth' if (x + z) % 2 else 'Rock_Volcanic_Brick_Smooth', (cx, cx + 1))
    # a steep roof: two up for every one in
    n = (z1 - z0) // 2 + 1
    for k in range(n + 1):
        a, b = z0 - 1 + k, z1 + 1 - k
        for x in range(x0 - 1, x1 + 2):
            if a < b:
                p.put(x, 5 + 2 * k - 1, a, 'Rock_Slate_Brick_Roof_Steep', NORTH)
                p.put(x, 5 + 2 * k - 1, b, 'Rock_Slate_Brick_Roof_Steep', SOUTH)
            elif a == b:
                p.put(x, 5 + 2 * k - 1, a, 'Rock_Slate_Brick_Smooth_Half')
        for z in range(a + 1, b):
            for x in (x0, x1):
                if z0 <= z <= z1:
                    for y in (5 + 2 * k - 1, 5 + 2 * k):
                        p.put(x, y, z, 'Wood_Blackwood_Planks' if z != (z0 + z1) // 2 or y not in (7, 8) else 'Rock_Crystal_Yellow_Block')
    for x, z, t in ((cx - 2, z0, NORTH), (cx + 3, z0, NORTH), (cx + 1, z1, SOUTH)):
        window(p, x, 2, z, t, 'Furniture_Village_Window')
    window(p, x1, 2, cz - 1, EAST, 'Furniture_Village_Window')
    p.box(x0 + 1, 5, cz, x0 + 1, 13, cz, 'Rock_Basalt_Brick')
    p.put(x0 + 1, 14, cz, 'Furniture_Village_Brazier')
    for x in (cx - 1, cx + 2):                                                # braziers either side of the door
        p.put(x, 1, z0 - 2, 'Rock_Basalt_Brick_Wall')
        p.put(x, 2, z0 - 2, 'Furniture_Village_Brazier')
    p.put(x1 - 2, 1, z1 - 1, 'Bench_Alchemy', NORTH)
    p.put(x0 + 1, 1, z1 - 1, 'Furniture_Royal_Magic_Chest_Small', NORTH)
    p.put(x0 + 1, 1, z0 + 2, 'Furniture_Royal_Magic_Pot')
    p.put(cx, 1, cz, 'Furniture_Royal_Magic_Chair', NORTH)
    p.put(cx + 1, 4, cz - 1, 'Furniture_Royal_Magic_Potion_Glow_Ceiling')
    p.put(cx + 1, 5, cz - 1, 'Wood_Blackwood_Planks')
    for (x, z), t in i.tops.items():                                          # embers in the ground
        e = i.edge(x, z)
        if .55 < e < .92 and cell(5, x, z) < .10 and p.free(x, t + 1, z):
            p.put(x, t, z, 'Rock_Volcanic_Cracked_Lava')
        elif e > .5 and cell(6, x, z) < .10 and p.free(x, t + 1, z) and not (z0 - 4 <= z <= z1 and x0 - 1 <= x <= x1 + 1):
            p.put(x, t + 1, z, pick(['Plant_Bush_Dead_Twisted', 'Rubble_Volcanic_Medium', 'Rubble_Volcanic', 'Plant_Bush_Dead'], cell(7, x, z)))
    return i


def yard(p):
    """Sand, two targets, two men of straw, and whatever one hits them with."""
    cx, cz = YARD
    i = ground(p, YARD, 7.4, 6.6, 731, 'Soil_Grass', 'Soil_Dirt', [('Rock_Stone', 5), ('Rock_Stone_Mossy', 2)], [('Rock_Shale', 3), ('Rock_Slate', 2)], HANG, 9)
    for (x, z), t in i.tops.items():
        d = math.hypot((x - cx) / 5.2, (z - cz) / 4.4) + (noise(8, x, z, 3) - .5) * .3
        if d < 1:
            p.put(x, t, z, 'Soil_Gravel_Sand' if cell(9, x, z) < .25 else 'Soil_Dirt' if cell(9, x, z) > .9 else 'Soil_Sand')
    p.put(cx - 4, 1, cz - 2, 'Deco_Target', EAST)
    p.put(cx - 4, 1, cz + 1, 'Deco_Target', EAST)
    p.put(cx, 1, cz + 3, 'Tinkering_Target_Dummy', NORTH)
    p.put(cx + 3, 1, cz + 2, 'Tinkering_Target_Dummy', NORTH)
    p.put(cx + 3, 1, cz - 3, 'Deco_Iron_Stack')
    p.put(cx + 4, 1, cz - 2, 'Furniture_Tavern_Barrel')
    p.put(cx - 2, 1, cz - 4, 'Furniture_Lumberjack_Lamp', NORTH)
    for y in range(1, 7):                                                     # and the sign for it, for whoever comes along the boards
        p.put(cx + 5, y, cz - 1, 'Wood_Softwood_Beam')
    for z in (cz - 5, cz - 4, cz - 3, cz - 2):
        p.put(cx + 5, 7, z, 'Wood_Softwood_Beam', 4)
    p.put(cx + 5, 7, cz - 1, 'Wood_Softwood_Beam')
    p.put(cx + 5, 6, cz - 4, 'Fragment_Rpg_Sign_Train', EAST)
    for (x, z), t in sorted(i.tops.items()):
        e = i.edge(x, z)
        if .74 < e < .84 and not (z < cz - 1 and x > cx) and x < cx + 5 and p.free(x, t + 1, z) and (x + z) % 2 == 0:
            p.put(x, t + 1, z, 'Wood_Softwood_Fence', EAST if abs(x - cx) > abs(z - cz) else NORTH)
    grow(p, i, 732, [('Plant_Grass_Lush', 5), ('Plant_Fern', 2), ('Plant_Grass_Lush_Tall', 3), ('Plant_Flower_Common_Yellow2', 1)], .8, lambda x, z: i.edge(x, z) > .8)
    return i


def street(p, isles):
    """Boards from ground to ground, a well in the middle, a lamp every few steps."""
    z0, z1 = STREET
    land = {}
    for i in isles:
        for c, t in i.tops.items():
            land[c] = t
    for x in range(-28, 25):
        for z in range(z0, z1 + 1):
            if (x, z) in land:
                for y in range(1, 6):
                    p.pop((x, y, z), None)
                p.put(x, 0, z, pick(['Soil_Pathway', 'Rock_Stone_Cobble', 'Wood_Softwood_Planks'], cell(11, x, z)))
                continue
            if cell(12, x, z) < .03 and z != z0 + 1:
                continue
            p.put(x, 0, z, 'Wood_Softwood_Planks' if cell(13, x // 2, z) < .7 else 'Wood_Hardwood_Planks')
        if x % 6 == 0 and (x, z0) not in land:
            for z in (z0, z1):
                p.box(x, -3, z, x, -1, z, 'Wood_Oak_Trunk')
            p.put(x, -1, z0 + 1, 'Wood_Oak_Trunk', DEEPER)
    # from the street to each door: whatever ground is short is boards
    for (cx, cz), xs in ((SAND, (-17, -16)), (SNOW, (0, 1)), (ASH, (18, 19))):
        for z in range(z1 + 1, cz - 4):
            for x in xs:
                t = land.get((x, z))
                for y in range(1, 4):
                    if p.get((x, y, z), ('',))[0].startswith(('Plant_', 'Rubble_', 'Soil_')):
                        p.pop((x, y, z))
                p.put(x, 0, z, 'Wood_Softwood_Planks' if t is None else pick(['Soil_Pathway', 'Rock_Stone_Cobble'], cell(14, x, z)))
    for x, z, t in ((-24, 28, SOUTH), (-9, 28, SOUTH), (9, 28, SOUTH), (24, 28, SOUTH)):
        p.put(x, 1, z, 'Furniture_Lumberjack_Lamp', t)
    # the well
    x, z = 9, 32
    for a in range(-1, 2):
        for b in range(-1, 2):
            for y in range(-5, 1):
                p.put(x + a, y, z + b, pick(['Rock_Stone_Cobble', 'Rock_Stone_Cobble_Mossy'], cell(15, a, y, b)))
            if a or b:
                p.put(x + a, 1, z + b, 'Rock_Stone_Cobble_Mossy' if cell(16, a, b) < .5 else 'Rock_Stone_Brick')
    p.put(x, 0, z, 'water')
    for a in (-1, 1):
        p.box(x + a, 2, z, x + a, 4, z, 'Wood_Hardwood_Beam')
    for a in range(-1, 2):
        p.put(x + a, 5, z, 'Wood_Hardwood_Planks')
        p.put(x + a, 5, z - 1, 'Wood_Hardwood_Roof', NORTH)
        p.put(x + a, 5, z + 1, 'Wood_Hardwood_Roof', SOUTH)
        p.put(x + a, 6, z, 'Wood_Hardwood_Roof_Flat')
    p.put(x, 4, z, 'Deco_Rope')
    p.put(x, 3, z, 'Deco_Rope')
    for a in range(-1, 2):
        for b in (-2,):
            p.put(x + a, 0, z + b + 1 - 1, 'Wood_Softwood_Planks')


def houses():
    """Everything of the street in one piece; the grounds its people stand on."""
    p = Place()
    isles = [sand_house(p), snow_house(p), ash_house(p), yard(p)]
    street(p, isles)
    return p, isles
