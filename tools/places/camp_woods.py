"""The camp of the wood: the Hollow Oak. One of the game's greatest trees stands on its roots like a house on stilts:
the beds lie in the hollow under it, a stair goes up its front root to a deck over the door, and lamps hang in its
crown. The fire burns between the tree and the road; the keeper of the road sits across it."""
from kit import *

OAK = "Trees/Oak/Stage_7/Oak_Stage_7_001"
TX, TZ = -1, -17                              # the oak's own middle; its door is between x -1 and 2, at z -10
PLANK, STAIR, BEAM, FENCE, TRUNK = "Wood_Softwood_Planks", "Wood_Softwood_Stairs", "Wood_Softwood_Beam", "Wood_Softwood_Fence", "Wood_Oak_Trunk_Full"
LAMP = "Furniture_Kweebec_Lantern_Ceiling"


def draw():
    p = Place("camp.woods", "The camp of the wood: beds in the hollow under a great oak, a stair up its root to the lookout, lamps in its crown.", seed=11, sky=40)
    p.piece("0", p.oval(-0.5, -17.5, 11.5, 11.5))            # the tree stands level with its door
    p.free(p.oval(0, -16, 17, 14.5))
    # worn ground: the land's broad road is a footpath here, round the fire
    for (x, z) in list(p.part):
        if p.part[(x, z)] == "0" and abs(x) <= 10 and abs(z) <= 5:
            p.top[(x, z)] = "Soil_Grass"
    p.path([(-14, 0.5), (-9, 0.6), (-4, 1.4), (1, 1.2), (5, 0.9), (9, 0.2), (14, 0.5)], 3.0, fray=1.8)
    p.path([(0.5, 0.5), (0.5, -3.5), (0.9, -9), (1, -14)], 2.4)
    p.path([(-1, -3.5), (-5, -4.2)], 1.6)
    p.path([(2, -3.5), (6, -3.2)], 1.6)
    p.path([(3.5, -4), (3.6, -7)], 1.4)
    p.path([(-6, 1), (-6.5, 4)], 1.8)
    p.path([(5, 1), (6.5, 5)], 1.8)
    p.path([(4, 2), (5, 5), (4.6, 9), (2, 11.6)], 0.9, core="Soil_Dirt", edge=("Soil_Dirt", None, None))
    p.patch(["Soil_Pathway", "Soil_Pathway", "Soil_Dirt"], 0.5, -3.5, 4.0, 3.6, full=0.72)
    p.patch(["Soil_Leaves", "Soil_Leaves", None], 1, -16, 11, 9, full=0.3)
    p.patch(["Soil_Dirt", "Soil_Dirt", "Soil_Leaves"], 1, -16, 5.5, 6.0, full=0.8)

    # ---- the oak. The crown keeps clear of the deck and of the eye
    p.prefab(OAK, TX, TZ, 0)
    p.cut(-20, 1, -11, 19, 11, 8)
    p.hold(-10, -26, 9, -8)

    # the stair up the front root, to the deck over the door
    o = lambda dx, dz: (TX + dx, TZ + dz)
    for (dx, dz, y) in [(4, 10, 1), (4, 9, 2), (4, 8, 3), (4, 7, 4), (4, 6, 5), (4, 5, 6)]:
        x, z = o(dx, dz)
        for k in range(1, y):
            p.put(TRUNK, x, k, z)
        p.put(STAIR, x, y, z, S)
        for k in range(y + 1, y + 5):
            p.put("", x, k, z)
    x, z = o(4, 6)
    for k in (1, 2, 3):
        p.put("", x, k, z)
    # the deck: x -2 to 2, z -12 to -10, its boards at 6
    for x in range(-2, 3):
        for z in range(-12, -9):
            p.put(PLANK, x, 6, z)
            for k in (7, 8, 9):
                p.put("", x, k, z)
    for x in range(-2, 2):
        p.put(FENCE, x, 7, -10, S)
    p.put("*" + FENCE + "_State_Definitions_Corner", -2, 7, -10, E)
    p.put(FENCE, -2, 7, -11, E)
    p.put(FENCE, 2, 7, -10, S)
    p.put(BEAM, -2, 5, -10, 4)
    p.put(BEAM, -2, 5, -11, 4)
    p.put(BEAM, 2, 5, -10, 4)
    p.put("Fragment_Rpg_Camp_Banner", -2, 7, -12, S)
    p.put("Furniture_Tavern_Barrel", 0, 7, -12)
    p.put("Deco_Book_Pile_Small", 0, 8, -12)
    p.put(LAMP, -1, 5, -10)
    p.put(LAMP, 2, 5, -11)

    # ---- the hollow: a corner for each of the four, their bed's head to the wall and their things beside it; a rug and a lamp between them
    p.patch(["Soil_Dirt", "Soil_Leaves"], 0.5, -16.5, 6.5, 5.5, full=0.9)
    p.corner(1, (-2, -16, E), (-2, -15, E))
    p.corner(2, (-2, -20, E), (-2, -19, E))
    p.corner(3, (5, -15, W), (5, -14, W))
    p.corner(4, (5, -19, W), (5, -18, W))
    for x in range(0, 3):
        for z in range(-21, -12):
            edge = x in (0, 2) or z in (-21, -13)
            p.put("Cloth_Block_Wool_Red" if edge else "Cloth_Block_Wool_Orange" if z % 2 else "Cloth_Block_Wool_White", x, 0, z)
    p.on("Furniture_Kweebec_Lantern", -2, -18)
    p.on("Furniture_Kweebec_Lantern", 5, -17)
    p.on("Furniture_Crude_Candle", 1, -22)
    p.on("Deco_Book_Pile_Small", 3, -22)
    p.hang(LAMP, 1, 4, -16, 0)
    p.hang(LAMP, 1, 4, -20, 0)

    # ---- the fire and those round it
    p.on("Fragment_Rpg_Fire>Deco_Campfire_Off", 0, -4)
    for (x, z, n) in [(-1, -5, "Rubble_Stone_Medium"), (1, -5, "Rubble_Stone"), (1, -3, "Rubble_Stone_Medium"), (-1, -3, "Rubble_Stone")][:3]:
        p.on(n, x, z, (x + z) % 4)
    for z in (-6, -5, -4):                                  # whoever comes in from the west sees the flames past this one's end
        p.on("Wood_Oak_Trunk", -4, z - 1, 4)
        p.on("Wood_Oak_Trunk", 4, z + 1, 4)
    p.on("Furniture_Crude_Candle", -4, -7, up=1)             # a small light at either log, so that nobody's face is dark
    p.on("Furniture_Crude_Candle", 4, -3, up=1)
    p.on("Furniture_Ancient_Chair", 0, -8, S)
    p.on("Furniture_Crude_Chest_Large", -2, -8, S)
    p.on("Furniture_Ancient_Crate", 2, -8)
    p.on("Furniture_Tavern_Candle", 2, -8, up=1)

    # ---- the kitchen, by the tree's west root
    p.on("Fragment_Rpg_Pot", -7, -5, E)
    p.on("Furniture_Crude_Table", -9, -8, S)
    p.on("Food_Bread", -9, -8, up=1)
    p.on("Food_Cheese", -8, -7, up=1)
    p.on("Deco_Plate", -8, -8, up=1)
    p.on("Furniture_Tavern_Barrel", -10, -7)
    p.on("Furniture_Ancient_Sack", -10, -5)
    p.on("Furniture_Ancient_Sack", -9, -4)
    p.on("Furniture_Village_Crate", -7, -8)
    p.on("Deco_Bucket", -6, -7)
    p.on("Furniture_Lumberjack_Lamp", -11, -6, S)

    # ---- the smithy: a floor of cobble under a roof of leather
    p.patch(["Rock_Stone_Cobble", "Rock_Stone_Cobble_Mossy", "Soil_Gravel"], 8.4, -6.4, 3.4, 3.0, full=0.75)
    p.on("Bench_Weapon", 7, -5, W)
    p.on("Bench_Furnace", 9, -8, S)
    p.on("Deco_Iron_Stack", 7, -8)
    p.on("Furniture_Tavern_Barrel", 10, -5)
    p.on("Furniture_Village_Crate", 11, -6)
    for (x, z, tall) in [(6, -9, 5), (11, -8, 5), (6, -6, 3), (11, -5, 3)]:
        for k in range(tall):
            p.on(BEAM, x, z, up=k)
    for x in range(6, 12):
        p.put("Cloth_Roof_Leather_Shallow", x, 5, -7, S)
        p.put("Cloth_Roof_Leather_Shallow", x, 4, -5, S)
    p.put(LAMP, 8, 4, -7)

    # ---- the trader's stall, south of the road where one comes in
    for x in (-9, -5):
        for k in range(3):
            p.on(BEAM, x, 5, up=k)
            p.on(BEAM, x, 7, up=k)
    p.on("Furniture_Village_Counter", -8, 5, N)
    p.on("Furniture_Village_Counter", -6, 5, N)
    for x in range(-9, -4):
        p.on("Cloth_Modern_Red_Roof_Shallow", x, 5, N, up=3)
        p.on("Cloth_Modern_Red_Roof_Shallow", x, 7, S, up=3)
    p.on("Deco_Potion", -8, 5, up=1)
    p.on("Deco_Scroll", -7, 5, up=1)
    p.on("Food_Pie_Meat", -6, 5, up=1)
    p.on("Halloween_Wagon", -11, 7, W)
    p.on("Furniture_Village_Crate", -4, 6)
    p.on("Furniture_Village_Crate", -4, 7)
    p.on("Furniture_Village_Crate", -4, 6, up=1)
    p.on(LAMP, -7, 6, up=2)

    # ---- the training yard
    p.patch(["Soil_Sand", "Soil_Sand", "Soil_Dirt"], 7.5, 7.5, 4.0, 3.6, full=0.7)
    p.on("Deco_Target", 10, 6, W)
    p.on("Tinkering_Target_Dummy", 7, 10, N)
    for x in (5, 6, 8):
        p.on(FENCE, x, 11, S)
    for z in (8, 9):
        p.on(FENCE, 10, z, E)
    p.on("Furniture_Lumberjack_Lamp", 10, 5, W)

    # ---- the pond, with the lamps of the crown in it
    pond = [(x, z) for x in range(-3, 4) for z in range(6, 11) if ((x - 0.2) / 3.2) ** 2 + ((z - 8.2) / 2.1) ** 2 <= 1]
    for (x, z) in pond:
        p.put("water", x, 0, z)
        p.put("Soil_Gravel", x, -1, z)
        p.held.add((x, z))
    for (x, z, n) in [(-3, 7, "Rubble_Stone_Medium"), (-3, 10, "Plant_Reeds_Marsh"), (-2, 10, "Plant_Reeds_Marsh"), (-4, 9, "Plant_Reeds_Marsh"), (3, 10, "Plant_Reeds_Marsh"), (4, 7, "Rubble_Stone"), (4, 9, "Plant_Fern_Forest"), (-1, 5, "Rubble_Stone")]:
        p.on(n, x, z, (x + z) % 4)

    # ---- the watch, at the edge of the light
    p.on("Furniture_Crude_Torch", -1, 12)
    p.on("Wood_Oak_Trunk", 1, 13, 5)
    p.on("Wood_Oak_Trunk", 2, 13, 5)

    # ---- a sign over each station, turned to where one comes from, and a small lamp on the way to it
    p.gallows("Cook", -8, -6, S, W, high=6, lamp=LAMP.replace("_Ceiling", ""))
    p.sign("Sleep", 0, 5, -9, S)
    p.put(PLANK, 0, 6, -9)
    p.gallows("Sharpen", 6, -2, N, W, high=6, lamp=LAMP.replace("_Ceiling", ""))
    p.gallows("Train", 9, 5, N, W, high=5)
    for k in range(4):                                       # over the stall's roof
        p.put(BEAM, -9, 4 + k, 5)
        p.put(BEAM, -5, 4 + k, 5)
    for x in range(-9, -4):
        p.put(BEAM, x, 8, 5, 5)
    p.sign("Goods", -7, 7, 5, N)
    p.gallows("Watch", 3, 12, W, N, high=5)
    for k in range(1, 5):                                    # on the deck, high over the door
        p.put(BEAM, 2, 6 + k, -12)
    p.put(BEAM, 1, 10, -12, 5)
    p.put(BEAM, 0, 10, -12, 5)
    p.sign("Scout", 0, 9, -12, S)
    p.put(BEAM, 11, 5, -4, 4)
    p.put(BEAM, 11, 5, -3, 4)
    p.put(BEAM, 11, 5, -2, 4)
    p.sign("Road", 11, 4, -3, W)
    for (x, z) in ((-3, -2), (-6, -3), (3, -2), (2, -9), (-2, -9), (-4, 3), (4, 3), (6, 4), (6, 8), (4, 11)):
        p.on("Furniture_Kweebec_Lantern" if (x, z) in ((2, -9), (-2, -9)) else "Furniture_Crude_Candle", x, z)

    # ---- what they have beaten: on a wall of boards to the left of the door, and one on either post of the way in
    for x in range(-8, -2):
        for y in range(1, 6):
            p.put("Wood_Hardwood_Planks" if y < 5 else BEAM, x, y, -10, 0 if y < 5 else 5)
    for x in (-8, -3):
        p.put(BEAM, x, 6, -10)
        p.put(BEAM, x, 6, -9, 4)
        p.put(BEAM, x, 6, -8, 4)
        p.put(LAMP, x, 5, -8)
    p.trophies([(-5, 4, -9), (-7, 4, -9), (-3, 4, -9)], S)
    p.trophies([(-13, 3, -6), (-13, 3, 6)], W)
    p.trophies([(-4, 2, -9), (-6, 2, -9)], S)

    # ---- the way in: an arch of oak with lamps at three heights; the way out: two posts with a lamp each
    for z in (-6, 6):
        for k in range(6):
            p.on(TRUNK, -12, z, up=k)
        inner = z - (1 if z > 0 else -1)
        for k in range(4):
            p.on(TRUNK if k < 1 else BEAM, 11, z, up=k)
        p.put(BEAM, 11, 5, inner, 4)
        p.put(BEAM, 11, 5, z, 4)
        p.put(LAMP, 11, 4, inner)
    for z in range(-7, 8):
        p.put("Wood_Oak_Trunk", -12, 7, z, 4)
    for z in range(-4, 5):
        p.put(BEAM, -12, 8, z, 4)
    p.hang(LAMP, -12, 7, -3, 1)
    p.hang(LAMP, -12, 7, 1, 0)
    p.hang(LAMP, -12, 7, 3, 2)

    # ---- lamps in the crown: two the first night, the others come as they settle in
    for k, (x, z, top, rope) in enumerate([(-6, -3, 15, 6), (2, -6, 17, 5), (5, -1, 14, 5), (-2, 3, 16, 6), (9, -7, 13, 4), (-10, -9, 14, 5)]):
        p.nights(1 if k < 2 else 2)
        p.hang(LAMP, x, top, z, rope)

    # ---- the second night of a land there are flags over the way and a table laid; the third night it is a home
    p.nights(2)
    p.put("Fragment_Rpg_Bunting", -5, 5, -8, S)               # over the wall of what they have beaten, under the smithy's eaves, across the way in
    p.put("Fragment_Rpg_Bunting", 7, 3, -4, S)
    p.put("Fragment_Rpg_Bunting", 10, 3, -4, S)
    p.put("Fragment_Rpg_Bunting", -12, 6, -5, E)
    p.put("Fragment_Rpg_Bunting", -12, 6, -1, E)
    p.put("Fragment_Rpg_Bunting", -12, 6, 5, E)
    p.on("Halloween_Basket_Straw", -5, -8)
    p.on("Plant_Hay_Bundle", 9, 9)
    p.on("Furniture_Tavern_Barrel", 6, 3)
    p.on("Furniture_Tavern_Candle", 6, 3, up=1)
    p.nights(3)
    p.on("Fragment_Rpg_Camp_Banner", -2, -9, S)
    p.on("Fragment_Rpg_Camp_Banner", -10, 5, E)
    p.on("Halloween_Basket_Pumpkin", 4, -6)
    p.on("Deco_Kweebec_Plush", 3, -14, S)
    p.on("Furniture_Tavern_Table", 5, -10) if False else None
    p.nights(1)

    # ---- where one stands
    p.spot("stand", -9.5, 0.5, E)
    p.spot("fight", 0.5, -2.4, N)                             # what one is led to: the fire
    p.spot("talk", 0.5, -1.0, (0.5, -3.5), reach=1.9)
    p.spot("cook", -5.2, -4.5, (-6.5, -4.5), block=(-7, 1, -5))
    p.spot("sleep", 1.0, -9.6, N, reach=2.6)
    p.spot("train", 7.7, 6.5, (10.5, 6.5), block=(10, 1, 6))
    p.spot("dummy", 7.5, 8.6, (7.5, 10.5), block=(7, 1, 10), reach=1.4)
    p.spot("sharpen", 5.6, -4.5, (7.5, -4.5), block=(7, 1, -5))
    p.spot("scout", 0.5, -10.6, E, y=7, reach=2.2)
    p.spot("watch", 0.5, 11.2, S)
    p.spot("trader", -6.5, 3.6, (-6.5, 5.5), block=(-7, 2, 5))
    p.spot("trader:stands", -6.5, 6.6, N)
    p.spot("pack", -1.3, -6.8, (-1.6, -7.6), block=(-2, 1, -8))
    p.spot("road", 11.2, 0.5, E, reach=2.4)
    p.spot("keeper", 0.5, -6.6, (0.5, -3.5))
    for k, (x, z) in enumerate([(-2.6, -6.3), (-2.6, -4.9), (3.5, -4.9), (3.5, -2.7)]):
        p.spot("seat:%d" % (k + 1), x, z, (0.5, -3.5))
    for k, (x, z, w) in enumerate([(0.45, -15.5, W), (0.45, -19.5, W), (3.6, -14.5, E), (3.6, -18.5, E)]):
        p.spot("bed:%d" % (k + 1), x, z, w)

    # ---- small lights that drift, and green where nobody walks
    for (x, z, up) in [(-5, -9, 3), (6, -10, 2), (-2, 8, 1), (2, 10, 2), (-9, 9, 2)]:
        p.on("Fragment_Rpg_Glow", x, z, up=up)
    p.hold(-5, -8, 5, 1)
    p.hold(5, -9, 11, -2)
    p.hold(-8, 2, -4, 4)
    near = lambda x, z: 0.0 if x < -8 and abs(z) < 8 else 1.0 if math.hypot(x, z) > 10.5 or z < -9 else 0.2       # nothing tall where one comes in
    p.scatter(["Plant_Fern_Forest", "Plant_Fern", "Plant_Fern_Tall"], 40, near)
    p.scatter(["Plant_Grass_Lush", "Plant_Grass_Sharp", "Plant_Grass_Lush_Short"], 90, lambda x, z: 0.8)
    p.scatter(["Plant_Flower_Common_Violet", "Plant_Flower_Common_White", "Plant_Flower_Common_Yellow", "Plant_Flower_Bushy_Purple"], 26, near)
    p.scatter(["Plant_Crop_Mushroom_Cap_Red", "Plant_Crop_Mushroom_Cap_Brown", "Plant_Crop_Mushroom_Common_Brown"], 14, lambda x, z: 1.0 if z < -9 else 0.1)
    return p


if __name__ == "__main__":
    print(draw().write(), "letters")
