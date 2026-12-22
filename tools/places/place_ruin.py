"""The Watch Ruin: a watchtower with one corner fallen in. From the road one sees right into it: the gallery round three of
its walls, the loft, and the stair to the top, where a watchman of stone still looks over the road ahead. The long way is
that stair. The short one goes up the heap where the corner came down and along the broken edge of the wall, with gaps to
jump; a fall is heard by the patrol that sleeps at its foot. For any land, in the land's own stone."""
from kit import *

X0, X1, Z0, Z1 = -7, 5, -22, -10              # the walls' own columns; the road is to the south
WALL, SMOOTH, HALF, STAIR, PLANK, BEAM, FENCE = "@brick", "@smooth", "@half", "@stair", "@plank", "@beam", "@fence"
TREAD = "Wood_Softwood_Stairs"
TO_N, TO_E, TO_S, TO_W = S, W, N, E           # how a stair is turned that climbs this way
GALLERY, LOFT, TOP = 6, 11, 16                # the y of the boards one stands on


def draw():
    p = Place("place.ruin", "The Watch Ruin: a watchtower with a fallen corner; a stair inside, or the broken edge of its wall; the road ahead from its top.", seed=31, sky=34)
    p.piece("0", (X0 - 5, Z0 - 2, X1 + 3, Z1 + 3))
    p.free(lambda x, z: ((x + 1) / 17) ** 2 + ((z + 14) / 14) ** 2 <= 1 and z < -4)
    rng = random.Random(9)

    # ---- the ground: flags where the yard was, a path to the door and one to the heap
    p.path([(-9, 0), (-2, -3), (1.9, -8), (1.9, -13)], 1.8, core="@worn", edge=("@worn", None, None))
    p.path([(-9, 0), (-11, -4), (-10.4, -7)], 1.2, core="@worn", edge=("@worn", None, None))
    p.patch([SMOOTH, "@worn", None], 0, -8, 7.5, 3.2, full=0.2)
    for x in range(X0 + 1, X1):
        for z in range(Z0 + 1, Z1):
            p.soil(SMOOTH if cell(4, x, z) < 0.55 else WALL if cell(5, x, z) < 0.7 else "@worn", x, z)

    # ---- the walls: how high each column still stands. The corner to the south and west lies in the yard
    south = {-7: 3, -6: 2, -5: 1, -4: 0, -3: 0, -2: 1, -1: 3, 0: 6, 1: 9, 2: 13, 3: 18, 4: 17, 5: 19}
    west = {-10: 3, -11: 4, -12: 2, -13: 5, -14: 6, -15: 7, -16: 8, -17: 5, -18: 4, -19: 8, -20: 9, -21: 10, -22: 12}
    north = {-7: 12, -6: 12, -5: 12, -4: 9, -3: 9, -2: 12, -1: 12, 0: 12, 1: 13, 2: 14, 3: 14, 4: 15, 5: 17}
    east = {-22: 17, -21: 16, -20: 15, -19: 15, -18: 16, -17: 16, -16: 18, -15: 17, -14: 16, -13: 17, -12: 16, -11: 16, -10: 19}
    high = {**{(X0, z): h for z, h in west.items()}, **{(X1, z): h for z, h in east.items()}, **{(x, Z0): h for x, h in north.items()}, **{(x, Z1): h for x, h in south.items()}}
    for (x, z), h in high.items():
        corner = x in (X0, X1) and z in (Z0, Z1)
        for y in range(0, h + 1):
            p.put("@pillar" if corner and 0 < y < h else SMOOTH if y in (0, GALLERY, LOFT) else WALL, x, y, z)
        if h and rng.random() < 0.35 and z > Z0 and (x, z) not in {(X0, z) for z in west}:
            p.put(HALF, x, h + 1, z)
    for x in (1, 2):                                          # the door
        for y in (1, 2, 3):
            p.put("", x, y, Z1)
        p.put(SMOOTH, x, 4, Z1)
        p.put(HALF, x, 0, Z1 + 1)
    slit = lambda x, y, z: [p.put("", x, y + k, z) for k in (0, 1)]
    for z in (-20, -14):
        slit(X1, LOFT + 1, z)
    slit(X1, GALLERY + 1, -20)
    for x in (-5, 1):
        slit(x, GALLERY + 1, Z0)
    slit(3, LOFT + 1, Z0)
    slit(X0, 2, -20)
    slit(X0, 2, -15)

    # ivy on the side one comes to, and moss where the rain runs
    for x, top, low in ((3, 13, 7), (4, 15, 5), (-6, 3, 1)):
        for y in range(low, top + 1):
            p.put("@vine", x, y, Z1 + 1, S)
    for z, top, low in ((-21, 9, 4), (-20, 9, 2), (-19, 7, 5), (-16, 7, 4)):
        for y in range(low, top + 1):
            p.put("@vine", X0 - 1, y, z, W)

    # ---- the heap: what came down, a climb of a block a step to the broken edge
    for (x, z), h in {(-11, -7): 1, (-10, -7): 1, (-9, -7): 1, (-11, -8): 1, (-10, -8): 2, (-9, -8): 2, (-8, -8): 1, (-10, -9): 2, (-9, -9): 3, (-8, -9): 3, (-7, -9): 2, (-6, -9): 1, (-9, -10): 2, (-8, -10): 3,
                      (-8, -11): 2, (-9, -11): 1, (-5, -9): 1, (-6, -11): 1, (-5, -11): 1, (-6, -12): 1}.items():
        for y in range(1, h + 1):
            p.put(WALL if y < h or (x + z) % 3 else SMOOTH, x, y, z)
    for (x, z) in ((-12, -9), (-4, -8), (-3, -11), (-7, -7), (-4, -12), (-12, -6)):
        p.on("@rubble", x, z, rng.randrange(4))

    # ---- the gallery along the east, north and west walls; its end at the broken corner is the ledge
    for x in range(X0 + 1, X1):
        for z in range(Z0 + 1, Z1):
            if z <= Z0 + 2 or x >= X1 - 2 and z <= -18 or x <= X0 + 2 and z <= -13:
                p.put(PLANK, x, GALLERY, z)
    p.put(PLANK, -4, GALLERY, -15)
    p.put(PLANK, -6, GALLERY, -12)
    for x in (-3, 1):
        for y in range(1, GALLERY):
            p.put(BEAM, x, y, Z0 + 2)
    for z in (-14, -18):
        for y in range(1, GALLERY):
            p.put(BEAM, X0 + 2, y, z)

    # ---- the stair. First up the east wall to the gallery
    for k, z in enumerate(range(-12, -18, -1)):
        for x in (X1 - 2, X1 - 1):
            for y in range(1, k + 1):
                p.put(WALL, x, y, z)
            p.put(STAIR, x, k + 1, z, TO_N)
    # then from the gallery's west side along the north to the loft
    for k, x in enumerate(range(-4, 1)):
        for z in (Z0 + 3, Z0 + 4):
            p.put(TREAD, x, GALLERY + 1 + k, z, TO_E)
            if k:
                p.put(PLANK, x, GALLERY + k, z)
    for x in range(1, X1):
        for z in range(Z0 + 1, -15):
            p.put(PLANK, x, LOFT, z)
    p.put(PLANK, 0, LOFT, Z0 + 1)
    for x in (1, 2):
        p.put(FENCE, x, LOFT + 1, -16, S)
        for y in range(1, LOFT):
            p.put(BEAM, 1, y, -16)
    # and up the east wall again to the top, which is over the door
    for k, z in enumerate(range(-15, -10)):
        for x in (X1 - 2, X1 - 1):
            p.put(STAIR, x, LOFT + 1 + k, z, TO_S)
            if k:
                p.put(SMOOTH, x, LOFT + k, z)
    for x in range(-2, 3):
        for z in range(-16, Z1 + 1):
            if (x, z) not in ((-2, -16), (-2, -10), (-2, -15), (-1, -16)):
                p.put(SMOOTH if (x + z) % 3 else WALL, x, TOP, z)
    for z in (-15, -11):
        for x in range(-1, 3):
            p.put(BEAM, x, TOP - 1, z, 5)
    for y in range(LOFT + 1, TOP):
        p.put(BEAM, 2, y, -16) if y > LOFT + 1 else None
    for x in (-1, 0, 1, 2):
        p.put(WALL if x % 2 else HALF, x, TOP + 1, Z1)
    p.put(HALF, -2, TOP + 1, -13)
    for x in (3, 4):
        p.put(WALL, x, TOP + 1, Z1)

    # ---- what is to be found: on the ledge, in the loft, at the top
    CHEST = "Furniture_Human_Ruins_Chest_Large"
    p.put("Furniture_Human_Ruins_Chest_Small", -5, GALLERY + 1, -13, N)
    p.put("Fragment_Rpg_Glint", -5, GALLERY + 2, -13)
    p.spot("ledge", -5.5, -14.6, (-4.5, -12.5), reach=2.0, block=(-5, GALLERY + 1, -13), y=GALLERY + 1)
    p.put("Furniture_Human_Ruins_Bookshelf", 1, LOFT + 1, Z0 + 1, S)
    p.put("Furniture_Human_Ruins_Table", 3, LOFT + 1, -20, W)
    p.put("Deco_Book_Pile_Small", 3, LOFT + 2, -20)
    p.put(CHEST, 3, LOFT + 1, -18, W)
    p.put("Fragment_Rpg_Glint", 3, LOFT + 2, -18)
    p.spot("loft", 1.7, -17.6, (3.5, -17.5), reach=2.0, block=(3, LOFT + 1, -18), y=LOFT + 1)
    p.put(CHEST, -1, TOP + 1, -14, E)
    p.put("Fragment_Rpg_Glint", -1, TOP + 2, -14)
    p.spot("top", 0.9, -12.6, E, reach=2.4, block=(-1, TOP + 1, -14), y=TOP + 1)
    p.put("Furniture_Human_Ruins_Statue", 2, TOP + 1, -14, E)
    p.put("Furniture_Human_Ruins_Brazier", 0, TOP + 1, -11)
    p.put("Furniture_Human_Ruins_Lantern_Ceiling", 2, TOP - 2, -11)
    p.put("Furniture_Human_Ruins_Banner", 0, 5, Z1 + 1, S)
    p.put("Furniture_Human_Ruins_Torch", 2, GALLERY + 1, Z0 + 1)
    p.put("Furniture_Human_Ruins_Torch", -6, 1, -19)
    for (x, y, z) in ((-2, GALLERY + 1, Z0 + 1), (4, GALLERY + 1, -21)):
        p.put("@barrel", x, y, z)

    # ---- the two ways up, and those who sleep at its foot
    p.spot("short", -10.5, -5.4, (-9.5, -8.5), reach=2.0)
    p.spot("long", 2.0, -7.6, N, reach=2.0)
    p.on("Fragment_Rpg_Fire>Deco_Campfire_Off", 8, -7)
    p.on("@log.0" if False else "Wood_Beech_Trunk", 10, -8, 4)
    p.on("Wood_Beech_Trunk", 10, -9, 4)
    p.on("Furniture_Crude_Bed", 7, -10, W)
    p.on("Deco_Mug", 6, -6)
    for k, (x, z, w) in enumerate([(6.4, -7.6, W), (9.4, -5.4, S), (-3.6, -6.6, W), (4.4, -8.4, N), (-6.0, -5.8, E)]):
        p.spot("foe:%d" % (k + 1), x, z, w)
    p.spot("stand", -8.5, 0.5, E)
    p.spot("out", 12.2, 0.5, E)

    # ---- green: it has had this place to itself for long
    p.hold(-9, -5, 10, 5)
    for x in range(X0, X1 + 1):                               # on the walls' tops and in their joints
        for z in (Z0, Z1):
            if rng.random() < 0.3 and high[(x, z)] > 3 and x > -2:
                p.put("@tuft", x, high[(x, z)] + 1, z) if ("0", x, high[(x, z)] + 1, z) not in p.cells else None
    p.scatter(["@bush", "@fern", "@fern"], 40, lambda x, z: 1.0 if z > 5 or z < -9 or abs(x) > 9 else 0.4, clear=1)
    p.scatter(["@rubble"], 14, lambda x, z: 1.0 if z < -5 and x < 9 else 0.05)
    p.scatter(["@tuft"], 60, lambda x, z: 0.15 if abs(x) < 10 and -11 < z < 0 else 0.8)
    p.scatter(["@flower"], 16, lambda x, z: 1.0 if z > 7 or abs(x) > 11 else 0.0)
    return p


if __name__ == "__main__":
    print(draw().write(), "letters")
