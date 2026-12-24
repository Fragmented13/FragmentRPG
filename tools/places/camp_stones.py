"""The camp of the snow: the Hollow in the Old Stones. Great stones stand in half a ring with lintels over them, and hides are
stretched from stone to stone, so that no wind comes to the fire in the middle; the beds lie on furs under the hides. All
round it is blue ice, and in it is gold light. A slab leant against the ring is the stair to the lintel, from which one
looks out; before it lies a frozen pool with a hole to fish through."""
from kit import *

ROCK, SMOOTH, BRICK, HALF, STAIR = "Rock_Basalt", "Rock_Basalt_Brick_Smooth", "Rock_Basalt_Brick", "Rock_Basalt_Brick_Half", "Rock_Basalt_Brick_Stairs"
HIDE, LEATHER, ICE, SNOW, SNOWTOP = "Cloth_Roof_Hide", "Cloth_Roof_Leather", "Rock_Ice", "Soil_Snow", "Soil_Snow_Half"
POST, FUR, LAMP, HANG = "Wood_Fir_Trunk", "Cloth_Block_Wool_White", "Deco_Lantern", "Deco_Lantern_Ceiling"
FX, FZ = 0.5, -4.5                            # the fire
R = 8.6                                       # the ring of stones round it


def draw():
    p = Place("camp.stones", "The camp of the snow: a hollow in a ring of old stones roofed with hides, a stair up a leaning slab to the lintel, a frozen pool.", seed=29, sky=24)
    p.piece("0", lambda x, z: math.hypot(x + 0.5 - FX, z + 0.5 - FZ) <= 12.5)
    p.free(lambda x, z: math.hypot(x + 0.5 - FX, z + 0.5 - FZ) <= 16.5 and z < -4)
    rng = random.Random(2)
    p.path([(-14, 0.5), (-8, 1.0), (-2, 1.6), (4, 1.6), (9, 0.6), (14, 0.5)], 3.0, core="Soil_Pebbles_Frozen", edge=("Soil_Pebbles_Frozen", "Soil_Gravel", None), fray=1.8)
    # within the ring the snow is melted down to old flags, and furs lie round the hearth
    for (x, z) in p.part:
        d = math.hypot(x + 0.5 - FX, z + 0.5 - FZ)
        if d <= 7.6 and z < 1:
            p.top[(x, z)] = SMOOTH if cell(3, x, z) < 0.35 else BRICK if cell(4, x, z) < 0.45 else "Soil_Gravel" if d > 2 else SMOOTH
        elif d <= 9.5 and z < 0:
            p.top[(x, z)] = "Soil_Gravel" if cell(5, x, z) < 0.4 else SNOW
    for x0, z0, x1, z1 in ((-3, -6, -2, -3), (3, -6, 4, -3), (-1, -9, 1, -7), (-5, -11, -3, -9), (1, -12, 4, -10)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                p.top[(x, z)] = FUR

    # ---- the stones: six of them from the north-west round by the north to the east, each two thick, capped with snow
    stones = []
    for k, (deg, high) in enumerate([(222, 8), (252, 8), (282, 9), (312, 8), (342, 7), (12, 4)]):
        a = math.radians(deg)
        x, z = FX + R * math.cos(a), FZ + R * math.sin(a)
        cx, cz = round(x - 0.5), round(z - 0.5)
        stones.append((cx, cz, high))
        for dx in (0, 1):
            for dz in (0, 1):
                h = high - (1 if dx + dz == 2 and high != 8 else 0)
                for y in range(0, h + 1):
                    p.put(BRICK if rng.random() < 0.25 else ROCK, cx + dx, y, cz + dz)
                if high not in (8, 9):
                    p.put(SNOWTOP, cx + dx, h + 1, cz + dz)
        # an old sign glows in it at the height of a face, towards the fire
        sx, sz = cx + (0 if x > FX else 1), cz + (0 if z > FZ else 1)
        for y in (3, 4) if high > 5 else (3,):
            p.put("Rock_Crystal_Cyan_Block", sx, y, sz)
    # lintels from stone to stone where they are eight high: one walks on them
    def lintel(a, b, y):
        (ax, az, _), (bx, bz, _) = a, b
        n = max(abs(bx - ax), abs(bz - az))
        for i in range(n + 1):
            x, z = ax + (bx - ax) * i / n, az + (bz - az) * i / n
            for dx in (0, 1):
                for dz in (0, 1):
                    c = (round(x) + dx, y, round(z) + dz)
                    p.put(SMOOTH if rng.random() < 0.8 else BRICK, *c)
                    if rng.random() < 0.0:
                        p.put(SNOWTOP, c[0], y + 1, c[2])
    lintel(stones[0], stones[1], 9)
    lintel(stones[1], stones[2], 9)
    lintel(stones[2], stones[3], 9)

    # ---- hides: from the lintel down towards the fire over the beds, and in from either side; the smoke has its way out
    for x in range(-5, 7):
        p.put(HIDE + "_Shallow" if x % 5 else LEATHER + "_Shallow", x, 8, -10, S)
        p.put(HIDE + "_Shallow" if (x + 2) % 5 else LEATHER + "_Shallow", x, 7, -8, S)
    for z in range(-9, -4):
        p.put(LEATHER + "_Shallow" if z == -6 else HIDE + "_Shallow", 8, 7, z, W) if z > -7 else None
    for (x, z, tall) in ((-5, -7, 6), (6, -7, 6), (-5, -10, 7), (6, -10, 7)):
        for y in range(1, tall + 1):
            p.put("Wood_Softwood_Beam", x, y, z) if ("0", x, y, z) not in p.cells else None
    for x in range(-5, 7):
        p.put("Wood_Softwood_Beam", x, 6, -7, 5)
    # ---- a slab leant against the ring beside the way in: the stair to the lintel
    ex, ez, _ = stones[0]
    for k in range(9):
        z = ez + 8 - k
        for x in (ex - 3, ex - 2):
            p.put(STAIR, x, k + 1, z, S)
            for y in range(max(1, k - 1), k + 1):
                p.put(ROCK, x, y, z)
    for z in (ez, ez + 1):
        p.put(SMOOTH, ex - 1, 9, z)
    sx, sz, _ = stones[2]
    p.put("Fragment_Rpg_Camp_Banner", sx, 10, sz, S)
    p.put(LAMP, sx + 1, 10, sz)

    # ---- under the hides a corner for each of the four: their bed on furs, its head to the stones, and their things beside it; a fire pan to either side, for it is cold
    for x in range(-4, 7):
        for z in (-11, -10, -9):
            p.top[(x, z)] = FUR if cell(9, x, z) < 0.8 else SMOOTH
    p.corner(1, (-4, -11, S), (-3, -11, S))
    p.corner(2, (-1, -11, S), (0, -11, S))
    p.corner(3, (2, -11, S), (3, -11, S))
    p.corner(4, (5, -11, S), (4, -11, S))
    p.hang(HANG, 0, 6, -7, 0)
    p.hang(HANG, -4, 6, -7, 0)
    p.hang(HANG, 5, 6, -7, 0) if False else None
    p.on("Furniture_Crude_Brazier", -5, -8)
    p.on("Furniture_Crude_Brazier", 6, -8)

    # ---- the hearth and those round it
    p.on("Fragment_Rpg_Fire>Deco_Campfire_Off", 0, -5)
    for (x, z) in ((-1, -6), (1, -6), (1, -4)):
        p.on("Rubble_Basalt", x, z, (x + z) % 4)
    for z in (-7, -6, -5):
        p.on(POST, -4, z + 1, 4)
        p.on(POST, 4, z + 1, 4)
    p.on("Furniture_Crude_Candle", -4, -6, up=1)             # a small light at either log, so that nobody's face is dark
    p.on("Furniture_Crude_Candle", 4, -4, up=1)
    p.on("Furniture_Lumberjack_Chair", 0, -9, S)
    p.on("Furniture_Crude_Chest_Large", -3, -8, S)

    # ---- the kitchen in the lee of the slab, the smith by the eastern stone
    p.on("Fragment_Rpg_Pot", -6, -4, E)
    p.on("Furniture_Crude_Table", -7, -7, W)                 # in the lee of the slab
    p.on("Food_Fish_Grilled", -7, -7, up=1)
    p.on("Furniture_Tavern_Barrel", -7, -9)
    p.on("Furniture_Ancient_Sack", -6, -9)
    p.on(LAMP, -7, -9, up=1)
    p.on("Bench_Weapon", 8, -5, W)
    p.on("Bench_Furnace", 11, -8, W)
    p.on("Deco_Iron_Stack", 10, -6)
    p.on("Furniture_Tavern_Barrel", 11, -6)
    for (x, z) in ((10, -9), (12, -9), (12, -6)):
        for y in range(3):
            p.on("Wood_Softwood_Beam", x, z, up=y) if p.mine(x, z) and ("0", x, 1, z) not in p.cells else None
    for x in range(10, 13):
        for z in range(-9, -4):
            p.put(HIDE + "_Flat", x, 4, z) if ("0", x, 4, z) not in p.cells else None

    # ---- the trader's sledge under a hide
    for x in (-9, -5):
        for y in range(3):
            p.on("Wood_Softwood_Beam", x, 5, up=y)
            p.on("Wood_Softwood_Beam", x, 7, up=y)
    p.on("Furniture_Village_Counter", -8, 5, N)
    p.on("Furniture_Village_Counter", -6, 5, N)
    for x in range(-9, -4):
        p.on(LEATHER + "_Shallow", x, 5, N, up=3)
        p.on(LEATHER + "_Shallow", x, 7, S, up=3)
    p.on("Deco_Potion", -8, 5, up=1)
    p.on("Deco_Scroll", -6, 5, up=1)
    p.on("Furniture_Village_Crate", -4, 6)
    p.on("Furniture_Village_Crate", -4, 7)
    p.on("Furniture_Village_Crate", -4, 6, up=1)
    p.on("Halloween_Wagon", -11, 7, W)
    p.on(HANG, -7, 6, up=2)

    # ---- the training ground, trodden
    p.patch(["Soil_Gravel", "Soil_Pebbles_Frozen", "Soil_Dirt"], 8.5, 7.0, 3.8, 3.2, full=0.75)
    p.on("Deco_Target", 11, 6, W)
    p.on("Tinkering_Target_Dummy", 8, 10, N)
    for (x, z) in ((6, 10), (10, 9)):
        p.on("Wood_Softwood_Fence", x, z, S)
    p.on("Furniture_Lumberjack_Lamp", 11, 8, W)

    # ---- the frozen pool, with a hole to fish through; there the watch sits
    for (x, z) in list(p.part):
        if ((x - 0.4) / 4.2) ** 2 + ((z - 8.6) / 2.9) ** 2 <= 1:
            p.top[(x, z)] = ICE
            p.held.add((x, z))
    p.put("water", 1, 0, 9)
    p.put(ICE, 1, -1, 9)
    p.on("Furniture_Crude_Stool", 0, 8)
    p.on("Food_Fish_Raw", -1, 9)
    p.on("Deco_Bucket", -1, 8)
    p.on("Furniture_Crude_Torch", -4, 11)
    p.on(POST, 2, 12, 5)
    p.on(POST, 3, 12, 5)

    # ---- a sign over each station, turned to where one comes from, and a small lamp on the way to it
    BEAM = "Wood_Softwood_Beam"
    p.sign("Sleep", 3, 5, -7, S)
    for k in range(1, 5):                                    # on the lintel, over the hides
        p.put(BEAM, sx + 1, 9 + k, sz + 1)
    p.put(BEAM, sx, 13, sz + 1, 5)
    p.put(BEAM, sx - 1, 13, sz + 1, 5)
    p.sign("Scout", sx, 12, sz + 1, S)
    p.gallows("Cook", -7, -5, E, S, high=7, lamp=LAMP)
    for k in (5, 6, 7):                                      # on the low stone by the smith
        p.put(BEAM, 8, k, -3)
    p.put(BEAM, 8, 7, -4, 4)
    p.put(BEAM, 8, 7, -5, 4)
    p.sign("Sharpen", 8, 6, -4, W)
    p.gallows("Train", 9, 5, N, W, high=5)
    p.gallows("Watch", 5, 12, W, N, high=5)
    for k in range(4):                                       # over the stall's roof
        p.put(BEAM, -9, 4 + k, 5)
        p.put(BEAM, -5, 4 + k, 5)
    for x in range(-9, -4):
        p.put(BEAM, x, 8, 5, 5)
    p.sign("Goods", -7, 7, 5, N)
    for (x, z) in ((-5, -2), (-4, 0), (5, 0), (6, -2), (-4, 3), (5, 3), (6, 5), (4, 6)):
        p.on("Furniture_Crude_Candle", x, z)

    # ---- what they have beaten: on the old stones to either side of the beds, and on the two at the way in
    p.trophies([(-6, 5, -9), (7, 5, -9)], S)
    p.trophies([(-13, 3, -6), (-13, 3, 6)], W)
    p.trophies([(-6, 3, -9), (7, 3, -9)], S)
    p.trophies([(8, 4, -1)], S)

    # ---- the ways in and out: a stone to either side with a lamp on it
    for x, tall in ((-12, 4), (11, 2)):
        for z in (-6, 6):
            for y in range(1, tall + 1):
                p.put(ROCK if y < tall else SMOOTH, x, y, z)
            p.put(LAMP, x, tall + 1, z)
    for y in (3, 4, 5):
        p.put(BEAM, 11, y, -6)
    for z in (-5, -4, -3):
        p.put(BEAM, 11, 5, z, 4)
    p.put(LAMP, 11, 6, -6)
    p.sign("Road", 11, 4, -4, W)
    p.on("WinterHoliday_Snowman", 6, 11, N)

    # ---- where one stands
    p.spot("stand", -9.5, 1.0, E)
    p.spot("fight", 0.5, -2.9, N)
    p.spot("talk", 0.5, -1.9, (0.5, -4.5), reach=1.9)
    p.spot("cook", -5.4, -2.4, (-5.5, -3.5), block=(-6, 1, -4))
    p.spot("sleep", 3.0, -8.2, N, reach=2.2)
    p.spot("train", 8.7, 6.5, (11.5, 6.5), block=(11, 1, 6))
    p.spot("dummy", 8.5, 8.6, (8.5, 10.5), block=(8, 1, 10), reach=1.4)
    p.spot("sharpen", 6.6, -3.9, (8.5, -4.5), block=(8, 1, -5))
    p.spot("scout", stones[2][0] + 0.5, stones[2][1] + 1.4, N, y=10, reach=2.4)
    p.spot("watch", 2.5, 10.8, N)
    p.spot("trader", -6.5, 3.6, (-6.5, 5.5), block=(-7, 1, 5) if False else (-6, 1, 5))
    p.spot("trader:stands", -6.5, 6.6, N)
    p.spot("pack", -1.6, -6.6, (-2.5, -7.6), block=(-3, 1, -8))
    p.spot("road", 11.2, 0.5, E, reach=2.4)
    p.spot("keeper", 0.5, -7.6, (0.5, -4.5))
    for k, (x, z) in enumerate([(-2.6, -5.6), (-2.6, -3.6), (3.6, -5.6), (3.6, -3.6)]):
        p.spot("seat:%d" % (k + 1), x, z, (0.5, -4.5))
    for k, x in enumerate((-4, -1, 2, 5)):
        p.spot("bed:%d" % (k + 1), x + 0.5, -11 + 2.45, N, y=1)

    # ---- the second night of a land there are flags under the hides; the third night it is a home
    p.nights(2)
    p.put("Fragment_Rpg_Bunting", -2, 6, -6, S)
    p.put("Fragment_Rpg_Bunting", 1, 6, -6, S)
    p.put("Fragment_Rpg_Bunting", 4, 6, -6, S)
    p.on("Furniture_Crude_Brazier", -5, 2)
    p.on("Furniture_Tavern_Barrel", 6, 3)
    p.on("Furniture_Tavern_Candle", 6, 3, up=1)
    p.on("Halloween_Basket_Straw", -2, -9)
    p.nights(3)
    p.on("Fragment_Rpg_Camp_Banner", -5, -6, S)
    p.on("Fragment_Rpg_Camp_Banner", 6, -6, S)
    p.on("Halloween_Basket_Pumpkin", 2, -8)
    p.on("Deco_Penguin_Plush", 1, -8, S)
    p.nights(1)

    # ---- drifts, winter bushes, broken ice
    p.hold(-6, -9, 6, 1)
    far = lambda x, z: 0.0 if x < -8 and abs(z) < 8 else 1.0 if math.hypot(x, z) > 10 else 0.08       # nothing tall where one comes in
    p.scatter([SNOWTOP], 26, lambda x, z: 1.0 if math.hypot(x, z) > 11 and abs(z) > 6 and (x, z) not in p.top else 0.0)
    p.scatter(["@bush", "@fern"], 26, far, clear=1)
    p.scatter(["@tuft"], 50, lambda x, z: 0.8 if (x, z) not in p.top else 0.0)
    p.scatter(["Rubble_Ice", "Rubble_Basalt"], 18, far)
    return p


if __name__ == "__main__":
    print(draw().write(), "letters")
