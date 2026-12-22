"""The camp of the wood: the Hollow Oak. One of the game's greatest trees stands on its roots like a house on stilts:
the beds lie in the hollow under it, a stair goes up its front root to a deck over the door, and lamps hang in its
crown. The fire burns between the tree and the road; the keeper of the road sits across it."""
from kit import *

OAK = "Trees/Oak/Stage_7/Oak_Stage_7_001"
TX, TZ = -1, -17                              # the oak's own middle; its door is between x -1 and 2, at z -10
PLANK, STAIR, BEAM, FENCE, TRUNK = "Wood_Softwood_Planks", "Wood_Softwood_Stairs", "Wood_Softwood_Beam", "Wood_Softwood_Fence", "Wood_Oak_Trunk_Full"
LAMP = "Furniture_Kweebec_Lantern_Ceiling"


def draw():
    p = Place("camp.woods", "The camp of the wood: beds in the hollow under a great oak, a stair up its root to the lookout, lamps in its crown.",
              -17, -28, 17, 15, land="woods", seed=11, sky=40)
    # the ground: a low bank behind the training yard, a hump where the watch is kept, the tree on level earth
    p.raise_(1, 16, 9, 4.5, 2, flat=0.2, rough=1.0)
    p.raise_(-15, 10, 6, 6, 2, flat=0.2, rough=0.8)
    p.raise_(15, -12, 6, 7, 2, flat=0.2, rough=0.8)
    p.raise_(-16, -13, 6, 8, 3, flat=0.2, rough=0.8)
    # worn ground
    p.path([(-18, 0.5), (-9, 0.5), (0, 0.8), (9, 0.5), (18, 0.5)], 3.2, fray=1.4)
    p.path([(0.5, 0.5), (0.5, -3.5), (0.9, -9), (1, -14)], 2.6)
    p.path([(-1, -3.5), (-5, -4.2)], 1.8)
    p.path([(2, -3.5), (6, -3.2)], 1.8)
    p.path([(3.5, -4), (3.6, -7)], 1.6)
    p.path([(-6, 1), (-6.5, 4)], 1.8)
    p.path([(6, 1), (8, 6)], 2.0)
    p.path([(1, 2), (0.5, 11)], 1.0, core="Soil_Dirt", edge=("Soil_Dirt", None, None))
    p.patch(["Soil_Pathway", "Soil_Pathway", "Soil_Dirt"], 0.5, -3.5, 4.6, 4.0, full=0.75)
    p.patch(["Soil_Leaves", "Soil_Leaves", None], 1, -16, 11, 9, full=0.3)
    p.patch(["Soil_Dirt", "Soil_Dirt", "Soil_Leaves"], 1, -16, 5.5, 6.0, full=0.8)

    # ---- the oak. The crown keeps clear of the deck and of the eye
    p.prefab(OAK, TX, TZ, 0, cut=[(-19, 1, -11, 19, 11, 8)])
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
    for x in range(-2, 3):
        p.put(FENCE, x, 7, -9 - 1, S) if x != 2 else None
    p.put("*" + FENCE + "_State_Definitions_Corner", -2, 7, -10, E)
    p.put(FENCE, -2, 7, -11, E)
    p.put(FENCE, 2, 7, -10, S)
    p.put(BEAM, -2, 5, -10, 4)
    p.put(BEAM, -2, 5, -11, 4)
    p.put(BEAM, 2, 5, -10, 4)
    p.put("Furniture_Flag_Orange", -2, 7, -12, S)
    p.put("Furniture_Tavern_Barrel", 0, 7, -12)
    p.put("Deco_Map", 0, 8, -12)
    p.put(LAMP, -1, 5, -10)
    p.put(LAMP, 2, 5, -11)

    # ---- the hollow: four beds, a lamp, what one keeps by a bed
    BED = "Furniture_Crude_Bed"
    p.on(BED, -2, -16, E)
    p.on(BED, -1, -19, E)
    p.on(BED, 3, -18, W)
    p.on(BED, 3, -15, W)
    p.on("Furniture_Crude_Candle", 0, -21)
    p.on("Deco_Book_Pile_Small", 2, -20)
    p.on("Furniture_Royal_Magic_Carpet" if False else "Furniture_Crude_Stool", -3, -14)
    p.on("Deco_Mug", -3, -14, up=0)
    p.put("Furniture_Crude_Stool", -3, 1, -14)
    p.hang(LAMP, 0, 4, -16, 0)

    # ---- the fire and those round it
    p.on("Fragment_Rpg_Fire", 0, -4)
    for (x, z, n) in [(-1, -5, "Rubble_Stone_Medium"), (1, -5, "Rubble_Stone"), (1, -3, "Rubble_Stone_Medium"), (-1, -3, "Rubble_Stone")]:
        p.on(n, x, z, (x + z) % 4)
    for z in (-5, -4, -3):
        p.on("Wood_Oak_Trunk", -4, z, 4)
        p.on("Wood_Oak_Trunk", 4, z, 4)
    p.on("Furniture_Ancient_Chair", 0, -8, S)
    p.on("Furniture_Crude_Chest_Large", -3, -8, S)
    p.on("Furniture_Ancient_Sack", -4, -8)
    p.on("Furniture_Ancient_Crate", 2, -8)
    p.on("Furniture_Tavern_Candle", 2, -8, up=1)

    # ---- the kitchen, by the tree's west root
    p.on("Fragment_Rpg_Pot", -7, -5, E)
    p.on("Furniture_Crude_Table", -9, -8, S)
    p.on("Food_Bread", -9, -8, up=1)
    p.on("Food_Cheese", -8, -7, up=1)
    p.on("Deco_Plate", -8, -8, up=1)
    p.on("Furniture_Tavern_Barrel", -10, -6)
    p.on("Furniture_Ancient_Sack", -10, -5)
    p.on("Furniture_Ancient_Sack", -9, -4)
    p.on("Furniture_Village_Crate", -7, -8)
    p.on("Deco_Bucket", -6, -7)
    p.on("Furniture_Lumberjack_Lamp", -10, -3, S)

    # ---- the anvil, under a roof of hide
    p.on("Bench_Weapon", 7, -5, W)
    p.on("Bench_Furnace", 8, -8, S)
    p.on("Deco_Iron_Stack", 6, -8)
    p.on("Furniture_Tavern_Barrel", 10, -4)
    p.on("Wood_Oak_Trunk", 9, -3)

    # ---- the trader's stall, south of the road where one comes in
    for x in (-9, -5):
        for k in range(3):
            p.on(BEAM, x, 4, up=k)
            p.on(BEAM, x, 6, up=k)
    p.on("Furniture_Village_Counter", -8, 4, N)
    p.on("Furniture_Village_Counter", -6, 4, N)
    for x in range(-9, -4):
        p.on("Cloth_Modern_Red_Roof_Shallow", x, 4, N, up=3)
        p.on("Cloth_Modern_Red_Roof_Shallow", x, 6, S, up=3)
    p.on("Deco_Potion", -8, 4, up=1)
    p.on("Deco_Scroll", -7, 4, up=1)
    p.on("Food_Pie_Meat", -6, 4, up=1)
    p.on("Halloween_Wagon", -11, 6, W)
    p.on("Furniture_Village_Crate", -4, 5)
    p.on("Furniture_Village_Crate", -4, 6)
    p.on("Furniture_Village_Crate", -4, 5, up=1)
    p.on(LAMP, -7, 5, up=2)

    # ---- the training yard
    p.patch(["Soil_Sand", "Soil_Sand", "Soil_Dirt"], 8.5, 7, 4.4, 4.0, full=0.7)
    p.on("Deco_Target", 11, 6, W)
    p.on("Tinkering_Target_Dummy", 8, 10, N)
    for x in (6, 7, 9, 10):
        p.on(FENCE, x, 11, S)
    for z in (8, 9, 10):
        p.on(FENCE, 12, z, E)
    p.on("Furniture_Lumberjack_Lamp", 12, 4, W)

    # ---- the watch, at the edge of the light
    p.on("Furniture_Crude_Torch", -1, 12)
    p.on("Wood_Oak_Trunk", 1, 13, 5)
    p.on("Wood_Oak_Trunk", 2, 13, 5)

    # ---- the ways in and out
    for (x, z) in ((-15, -3), (-15, 3), (14, -3), (14, 3)):
        for k in range(4):
            p.on(TRUNK if k == 0 else BEAM, x, z, up=k)
    for z in range(-3, 4):
        p.put(BEAM, 14, 5, z, 4)
    p.put(LAMP, 14, 4, 0)
    p.on(LAMP, -15, -2, up=3)
    p.on("Furniture_Lumberjack_Sign", 13, 4, W)

    # ---- lamps in the crown
    for (x, z, top, rope) in [(-6, -3, 15, 6), (5, -1, 14, 5), (-2, 3, 16, 6), (9, -7, 13, 4), (-10, -9, 14, 5), (2, -6, 17, 5)]:
        p.hang(LAMP, x, top, z, rope)

    # ---- where one stands
    p.spot("in", -15.5, 0.5, E)
    p.spot("talk", 0.5, -1.0, (0.5, -3.5), reach=1.9)
    p.spot("cook", -5.2, -4.5, (-6.5, -4.5), block=(-7, 1, -5))
    p.spot("sleep", 1.0, -9.6, N, reach=2.6)
    p.spot("train", 8.3, 6.5, (11.5, 6.5), block=(11, 1, 6))
    p.spot("dummy", 8.5, 8.6, (8.5, 10.5), block=(8, 1, 10))
    p.spot("sharpen", 5.6, -4.5, (7.5, -4.5), block=(7, 1, -5))
    p.spot("scout", 0.5, -10.6, E, y=7, reach=2.2)
    p.spot("watch", 0.5, 11.2, S)
    p.spot("trader", -6.5, 2.7, (-6.5, 5.5), block=(-7, 2, 4))
    p.spot("trader:stands", -6.5, 5.6, N)
    p.spot("pack", -2.0, -6.6, (-2.5, -8), block=(-3, 1, -8))
    p.spot("road", 13.2, 0.5, E, reach=2.4)
    p.spot("fire", 0.5, -2.4, (0.5, -3.5), block=(0, 1, -4))
    p.spot("keeper", 0.5, -7.2, (0.5, -3.5))
    for k, (x, z) in enumerate([(-2.5, -5.1), (-2.5, -2.8), (3.5, -5.1), (3.5, -2.8)]):
        p.spot("seat:%d" % (k + 1), x, z, (0.5, -3.5))
    for k, (x, z, w) in enumerate([(-1.0, -15.5, W), (0.0, -18.5, W), (3.0, -17.5, E), (3.0, -14.5, E)]):
        p.spot("bed:%d" % (k + 1), x, z, w)
    p.shot("talk", (0.5, 3.7, 5.2), (0.5, 2.0, -6))
    p.shot("cook", (-2.6, 3.0, -1.4), (-7.4, 1.5, -6.0))
    p.shot("sleep", (1.3, 2.9, -7.0), (0.7, 1.3, -16.0))
    p.shot("train", (5.0, 3.1, 3.6), (10.5, 1.6, 7.6))
    p.shot("dummy", (5.0, 3.1, 5.6), (8.7, 1.5, 9.8))
    p.shot("sharpen", (3.2, 3.1, -1.6), (7.8, 1.6, -5.6))
    p.shot("scout", (6.8, 10.4, -4.0), (0.2, 7.6, -11.0))
    p.shot("watch", (-3.2, 3.0, 7.0), (0.8, 1.8, 13.0))
    p.shot("trader", (-3.6, 3.0, -1.0), (-6.9, 1.9, 5.0))
    p.shot("pack", (0.4, 2.9, -3.4), (-2.6, 1.3, -8.0))
    p.shot("road", (8.4, 3.3, 3.0), (15.5, 2.2, 0.0))

    # ---- green
    near = lambda x, z: 1.0 if abs(x) > 12 or z > 9 or z < -9 else 0.25
    p.scatter(["Plant_Fern_Forest", "Plant_Fern", "Plant_Fern_Tall"], 46, near)
    p.scatter(["Plant_Grass_Lush", "Plant_Grass_Sharp", "Plant_Grass_Lush_Short"], 120, lambda x, z: 0.8)
    p.scatter(["Plant_Flower_Common_Violet", "Plant_Flower_Common_White", "Plant_Flower_Common_Yellow", "Plant_Flower_Bushy_Purple"], 30, near)
    p.scatter(["Plant_Crop_Mushroom_Cap_Red", "Plant_Crop_Mushroom_Cap_Brown", "Plant_Crop_Mushroom_Common_Brown"], 14, lambda x, z: 1.0 if z < -9 else 0.1)
    p.scatter(["Plant_Bush_Green", "Plant_Bush"], 22, lambda x, z: 1.0 if abs(x) > 14 or z > 12 or z < -24 else 0, clear=0)
    return p


if __name__ == "__main__":
    print(draw().write(), "letters")
