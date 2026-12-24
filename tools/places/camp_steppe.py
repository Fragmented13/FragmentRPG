"""The camp of the steppe: the Great Wagon. A travelling house on wheels has come to rest beside the road, its canvas rolled
up where the beds are; from the box where its driver sat one sees over the grass to the edge of the sky. A woven rug lies
round the fire, a cloth on poles keeps the wind off the pot, and there is a well."""
from kit import *

WHITE, RED, ORANGE = "Cloth_Block_Wool_White", "Cloth_Block_Wool_Red", "Cloth_Block_Wool_Orange"
WOOD, DARK, POST, STEP = "Wood_Drywood_Planks", "Wood_Hardwood_Planks", "Wood_Hardwood_Beam", "Wood_Hardwood_Stairs"
LAMP, HANG, TORCH = "Furniture_Desert_Lantern", "Furniture_Desert_Lantern_Ceiling", "Furniture_Desert_Torch"
STONE = "Rock_Sandstone_Brick"


def draw():
    p = Place("camp.steppe", "The camp of the steppe: a great wagon with its canvas rolled up over the beds, a rug round the fire, a windbreak, a well.", seed=17, sky=24)
    p.piece("0", lambda x, z: -14 <= x <= 14 and -17 <= z <= -5 and math.hypot(x / 16, (z + 11) / 7) <= 1)
    p.free(lambda x, z: (x / 18) ** 2 + ((z + 9) / 12) ** 2 <= 1 and z < -5)
    # worn ground
    for (x, z) in list(p.part):
        if p.part[(x, z)] == "0" and abs(x) <= 10 and abs(z) <= 5:
            p.top[(x, z)] = "@turf"
    p.path([(-14, 0.5), (-8, 1.2), (-2, 2.4), (4, 2.0), (9, 0.4), (14, 0.5)], 3.0, core="Soil_Pathway", edge=("Soil_Pathway", "Soil_Dirt_Dry", None), fray=1.8)
    p.path([(-5, -2.5), (-9, -1)], 1.6, edge=("Soil_Dirt_Dry", None))
    p.path([(4, -4), (10, -8.5), (11.5, -10)], 1.6, edge=("Soil_Dirt_Dry", None))
    p.path([(2, 3), (3, 7)], 1.4, edge=("Soil_Dirt_Dry", None))
    # the rug: rings of colour round the hearth
    FX, FZ = 0.5, -2.5
    for (x, z) in p.part:
        d = math.hypot(x + 0.5 - FX, (z + 0.5 - FZ) * 1.08)
        if d <= 1.5:
            p.top[(x, z)] = STONE
        elif d <= 2.3:
            p.top[(x, z)] = RED
        elif d <= 3.1:
            p.top[(x, z)] = ORANGE if (x + z) % 2 else WHITE
        elif d <= 4.1:
            p.top[(x, z)] = RED

    # ---- the wagon: its bed at 2, x -8 to 8, z -13 to -9
    A, B, N0, S0, F = -8, 8, -13, -9, 2
    for x in range(A, B + 1):
        for z in range(N0, S0 + 1):
            p.put(WOOD, x, F, z)
            if z in (N0, S0):
                p.put(POST, x, F - 1, z, 5)
        for z in (N0 - 1, S0 + 1):                          # its sides, painted, and open where the canvas is up
            if z == N0 - 1 or not -4 <= x <= 2:
                p.put(DARK, x, F, z)
                p.put(RED if x % 4 else ORANGE, x, F + 1, z)
            else:
                p.put(DARK, x, F, z)
    for x in range(A, B + 1):                               # the canvas on its bows
        cloth = ORANGE if x in (A, A + 4, B - 4, B) else WHITE
        arc = [(N0 - 1, F + 2), (N0 - 1, F + 3), (N0 - 1, F + 4), (N0, F + 5), (N0 + 1, F + 6), (N0 + 2, F + 6), (N0 + 3, F + 6), (N0 + 4, F + 5), (S0 + 1, F + 4), (S0 + 1, F + 3), (S0 + 1, F + 2)]
        for z, y in arc:
            if -4 <= x <= 2 and z == S0 + 1 and y < F + 4:
                continue
            p.put(cloth, x, y, z)
        if abs(x) == 4:
            for y in range(F + 1, F + 5):
                p.put(POST, x, y, S0)
    for x in range(-4, 3):                                  # the roll of it, tied up
        p.put(WHITE, x, F + 4, S0 + 1)
    def wheel(cx, z):
        for dx in range(-3, 4):
            for y in range(0, 7):
                d = math.hypot(dx, y - 3)
                if 2.3 < d <= 3.35:
                    p.put(DARK, cx + dx, y, z)
                elif d < 0.5:
                    p.put("Wood_Hardwood_Decorative", cx, 3, z)
                elif d <= 2.3 and (dx == 0 or y == 3):
                    p.put(POST, cx + dx, y, z, 0 if dx == 0 else 5)
    for z in (S0 + 2, N0 - 2):
        wheel(-7, z)
        wheel(6, z)
    for k, x in enumerate((11, 10, 9)):                     # steps up its tail
        for z in (-12, -11, -10):
            if k < 2:
                p.put(STEP, x, k + 1, z, E)
                if k:
                    p.put(DARK, x, k, z)
            else:
                p.put(WOOD, x, F, z)
                p.put(DARK, x, 1, z)
    # the driver's box over the shafts, one step higher; the lookout
    for x in (-11, -10, -9):
        for z in range(N0 + 1, S0):
            p.put(WOOD, x, F + (1 if x < -9 else 0), z)
            if x < -9:
                for y in range(1, F + 1):
                    p.put(DARK if x == -11 else "", x, y, z) if x == -11 else None
    for z in range(N0 + 1, S0):
        p.put("Wood_Hardwood_Fence", -11, F + 2, z, E) if z != -11 else None
    p.put(POST, -11, F + 2, S0)
    for y in range(1, F + 5):
        p.put(POST, -11, y, S0)
    p.put(POST, -11, F + 5, S0)
    for z in (N0, S0 - 1):
        for x in range(-15, -11):
            p.put(POST, x, max(1, F - (-12 - x) // 2), z, 5)
    p.put(HANG, -9, F + 5, -11)
    # within: a corner for each of the four along the back, their things before their bed; lamps between them
    for n, x in enumerate((-7, -3, 1, 5)):
        p.corner(n + 1, (x, F + 1, -13, E), (x, F + 1, -12, S))
    p.put("Furniture_Desert_Chest_Small", -5, F + 1, -13, S)
    p.put("Furniture_Desert_Chest_Small", 3, F + 1, -13, S)
    for x in (-5, -1, 3, 7):
        p.put(HANG, x, F + 5, -11)
    p.put(LAMP, -1, F + 1, -13)
    p.put("Furniture_Desert_Shelf", -7, F + 1, -9, N)

    # ---- the hearth and those round it, on cushions
    p.on("Fragment_Rpg_Fire>Deco_Campfire_Off", 0, -3)
    for (x, z, c) in [(-4, -4, ORANGE), (-4, -2, RED), (4, -4, RED), (4, -2, ORANGE)]:
        p.on(c + "_Half", x, z)
    p.on(LAMP, -5, -3)                                       # a small light behind either pair, so that nobody's face is dark
    p.on(LAMP, 5, -3)
    p.on("Furniture_Desert_Chair", 0, -7, S)
    p.on("Furniture_Desert_Table", 2, -7, S)
    p.on("Deco_Mug", 2, -7, up=1)
    p.on("Furniture_Desert_Chest_Large", -3, -7, S)

    # ---- the kitchen in the lee of a cloth
    for z in range(-10, -5):
        for y in range(1, 5):
            p.put(ORANGE if (z + y) % 4 == 0 else WHITE if y < 4 else RED, -12, y, z) if z not in (-10, -6) else p.put(POST, -12, y, z)
    p.put(POST, -12, 5, -10)
    p.on("Fragment_Rpg_Pot", -9, -5, E)
    p.on("Furniture_Desert_Table", -10, -7, S)
    p.on("Food_Bread", -10, -7, up=1)
    p.on("Furniture_Tavern_Barrel", -8, -7)
    p.on("Furniture_Ancient_Sack", -11, -6)
    p.on("Furniture_Ancient_Sack", -11, -5)
    p.on(LAMP, -9, -7, up=0) if False else p.on(LAMP, -11, -7)

    # ---- the smith's corner behind the wagon's steps, under yellow cloth
    p.patch([STONE, "Rock_Sandstone_Cobble", "Soil_Gravel"], 11.4, -6.4, 2.4, 2.4, full=0.85)
    p.on("Bench_Weapon", 10, -6, W)
    p.on("Bench_Furnace", 12, -8, W)
    p.on("Deco_Iron_Stack", 11, -8)
    for (x, z, tall) in ((10, -9, 5), (13, -8, 5), (10, -5, 3), (13, -6, 3)):
        for y in range(tall):
            p.on(POST, x, z, up=y) if p.mine(x, z) else None
    for x in range(10, 14):
        p.put("Cloth_Roof_Yellow_Shallow", x, 5, -8, S)
        p.put("Cloth_Roof_Yellow_Shallow", x, 4, -6, S)
    p.put(HANG, 11, 4, -7)

    # ---- the trader's cloth on the ground side, with a counter and a cart
    for x in (-9, -5):
        for y in range(3):
            p.on(POST, x, 5, up=y)
            p.on(POST, x, 7, up=y)
    p.on("Furniture_Desert_Table", -8, 5, N)
    p.on("Furniture_Desert_Table", -6, 5, N)
    for x in range(-9, -4):
        p.on("Cloth_Roof_Orange_Shallow" if x % 2 else "Cloth_Roof_White_Shallow", x, 5, N, up=3)
        p.on("Cloth_Roof_Orange_Shallow" if x % 2 else "Cloth_Roof_White_Shallow", x, 7, S, up=3)
    p.on("Deco_Potion", -8, 5, up=1)
    p.on("Deco_Scroll", -6, 5, up=1)
    p.on("Halloween_Wagon", -11, 7, W)
    p.on("Furniture_Village_Crate", -4, 6)
    p.on("Furniture_Village_Crate", -4, 7)
    p.on(HANG, -7, 6, up=2)

    # ---- the training ground
    p.patch(["Soil_Sand", "Soil_Sand", "Soil_Dirt_Dry"], 8.5, 7.0, 3.8, 3.4, full=0.75)
    p.on("Deco_Target", 11, 6, W)
    p.on("Tinkering_Target_Dummy", 8, 10, N)
    for (x, z) in ((6, 10), (10, 9), (10, 5)):
        p.on(POST, x, z)
        p.on(POST, x, z, up=1)
    p.on(LAMP, 10, 5, up=2)

    # ---- the well
    for (x, z) in [(x, z) for x in (0, 1, 2) for z in (8, 9, 10)]:
        if (x, z) == (1, 9):
            p.put("water", 1, 0, 9)
            p.put("water", 1, -1, 9)
            p.put(STONE, 1, -2, 9)
        else:
            p.on("Rock_Sandstone_Brick_Wall" if False else STONE + "_Half", x, z)
    for z in (8, 10):
        for y in (2, 3):
            p.put(POST, 1, y, z)
        p.put(POST, 1, 1, z)
    p.put(POST, 1, 4, 8, 4)
    p.put(POST, 1, 4, 9, 4)
    p.put(POST, 1, 4, 10, 4)
    p.put("Deco_Rope", 1, 3, 9)
    p.put("Deco_Bucket", 1, 2, 9)
    p.on(TORCH, -3, 11)
    p.on("Wood_Dry_Trunk", -2, 12, 5)
    p.on("Wood_Dry_Trunk", -1, 12, 5)

    # ---- a sign over each station, turned to where one comes from, and a small lamp on the way to it
    p.put(POST, -5, 7, S0 + 2, 4)
    p.put(POST, -5, 7, S0 + 3, 4)
    p.sign("Sleep", -5, 6, S0 + 3, S)
    p.put(POST, -11, F + 6, S0)
    for z in (S0 + 1, S0 + 2, S0 + 3):
        p.put(POST, -11, F + 6, z, 4)
    p.sign("Scout", -11, F + 5, S0 + 2, W)
    p.gallows("Cook", -10, -6, S, W, high=6, post=POST, lamp=LAMP)
    p.gallows("Sharpen", 8, -3, N, W, high=6, post=POST, lamp=LAMP)
    p.gallows("Train", 9, 5, N, W, high=5, post=POST)
    p.gallows("Watch", 0, 12, W, N, high=5, post=POST)
    for k in range(4):                                       # over the stall's roof
        p.put(POST, -9, 4 + k, 5)
        p.put(POST, -5, 4 + k, 5)
    for x in range(-9, -4):
        p.put(POST, x, 8, 5, 5)
    p.sign("Goods", -7, 7, 5, N)
    for (x, z) in ((-6, -2), (-7, -3), (7, -2), (-4, 3), (5, 3), (6, 5), (4, 6), (3, 7)):
        p.on("Furniture_Tavern_Candle", x, z)

    # ---- what they have beaten: on a wall of boards before the wheel, and one on either pole of the way in
    for x in range(3, 9):
        for y in range(1, 6):
            p.put(DARK if y < 5 else POST, x, y, -7, 0 if y < 5 else 5)
    for x in (3, 8):
        p.put(POST, x, 6, -7)
        p.put(POST, x, 6, -6, 4)
        p.put(POST, x, 6, -5, 4)
        p.put(HANG, x, 5, -5)
    p.trophies([(5, 4, -6), (7, 4, -6), (3, 4, -6)], S)
    p.trophies([(-13, 3, -6), (-13, 3, 6)], W)
    p.trophies([(6, 2, -6), (4, 2, -6)], S)

    # ---- the way in: two poles with cloths and a line of lamps; the way out: a pole with a lamp to either side
    for z in (-6, 6):
        for y in range(1, 9):
            p.put(POST, -12, y, z) if (("0", -12, y, z) not in p.cells or z == 6) else None
        p.put("Fragment_Rpg_Camp_Banner", -12, 9, z, W)
        for y in range(1, 6):
            p.put(POST, 11, y, z)
        p.put(LAMP, 11, 6, z)
    for z in (-5, -4, -3):
        p.put(POST, 11, 5, z, 4)
    p.sign("Road", 11, 4, -4, W)
    for z, y in {-5: 7, -4: 7, -3: 6, -2: 6, -1: 6, 0: 6, 1: 6, 2: 6, 3: 6, 4: 7, 5: 7}.items():
        p.put("Deco_Rope", -12, y, z, 4)
    for z, y in ((-3, 5), (0, 5), (3, 5)):
        p.put(HANG, -12, y, z)

    # ---- where one stands
    p.spot("stand", -9.5, 1.0, E)
    p.spot("fight", 0.5, -0.9, N)
    p.spot("talk", 0.5, 0.4, (0.5, -2.5), reach=1.9)
    p.spot("cook", -7.3, -4.4, (-8.5, -4.5), block=(-9, 1, -5))
    p.spot("sleep", 1.5, -6.6, N, reach=2.4)
    p.spot("train", 8.7, 6.5, (11.5, 6.5), block=(11, 1, 6))
    p.spot("dummy", 8.5, 8.6, (8.5, 10.5), block=(8, 1, 10), reach=1.4)
    p.spot("sharpen", 9.4, -4.3, (10.5, -5.5), block=(10, 1, -6))
    p.spot("scout", -9.5, -10.5, W, y=F + 2, reach=2.2)
    p.spot("watch", -1.5, 10.6, S)
    p.spot("trader", -6.5, 3.6, (-6.5, 5.5), block=(-6, 1, 5))
    p.spot("trader:stands", -6.5, 6.6, N)
    p.spot("pack", -2.0, -5.5, (-2.5, -6.7), block=(-3, 1, -7))
    p.spot("road", 11.2, 0.5, E, reach=2.4)
    p.spot("keeper", 0.5, -5.4, (0.5, -2.5))
    for k, (x, z) in enumerate([(-2.6, -3.6), (-2.6, -1.6), (3.6, -3.6), (3.6, -1.6)]):
        p.spot("seat:%d" % (k + 1), x, z, (0.5, -2.5))
    for k, x in enumerate((-7, -3, 1, 5)):
        p.spot("bed:%d" % (k + 1), x + 2.45, -12.5, W, y=F + 1)

    # ---- the second night of a land there are flags and more to eat; the third night it is a home
    p.nights(2)
    for x in range(4, 8):
        p.put(POST, x, 6, -5, 5)
    p.put("Fragment_Rpg_Bunting", 5, 5, -5, S)
    p.put("Fragment_Rpg_Bunting", -1, 6, S0 + 2, S)
    p.put("Fragment_Rpg_Bunting", -12, 5, -5, E)
    p.put("Fragment_Rpg_Bunting", -12, 5, 5, E)
    p.on("Halloween_Basket_Straw", -5, -6)
    p.on("Plant_Hay_Bundle", 5, 10)
    p.on("Furniture_Tavern_Barrel", 6, 3)
    p.on("Furniture_Tavern_Candle", 6, 3, up=1)
    p.nights(3)
    p.on("Fragment_Rpg_Camp_Banner", -7, -5, S)
    p.on("Fragment_Rpg_Camp_Banner", 8, -5, S)
    p.on("Halloween_Basket_Pumpkin", 6, -5)
    p.on("Deco_Kweebec_Plush", 0, -6, S) if False else None
    p.nights(1)

    # ---- dry grass, tall at the edges, and stones
    p.hold(-5, -8, 5, 1)
    p.hold(6, -8, 12, -1)
    far = lambda x, z: 0.0 if x < -8 and abs(z) < 8 else 1.0 if math.hypot(x, z) > 10.5 else 0.12     # nothing tall where one comes in
    p.scatter(["Plant_Grass_Dry_Tall", "@tuft"], 60, far)
    p.scatter(["@tuft", "@tuft"], 70, lambda x, z: 0.7)
    p.scatter(["@bush", "@fern"], 22, far, clear=1)
    p.scatter(["@flower"], 16, far)
    p.scatter(["@rubble"], 10, far)
    return p


if __name__ == "__main__":
    print(draw().write(), "letters")
