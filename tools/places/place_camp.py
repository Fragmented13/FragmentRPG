"""The Sleeping Camp: raiders asleep in the bones of a beast. Its ribs stand like the posts of a hall with hides hung over the
far side; embers burn on the floor of it, and the sleepers lie round them. One goes to the last chest, between the jaws, right
through the hall and past every sleeper; or up the tail and along the spine over their heads, where a gap must be jumped and
whoever falls lands among them. For any land: bones, hides and what raiders carry off are the same everywhere."""
from kit import *

BONE, HIDE = "Deco_Bone_Full", "Cloth_Roof_Leather"
CZ = -21                                      # the spine's line: north of it is CZ - 1 and on, south of it CZ + 1 and on
RIBS = [(-11, 5, 7), (-8, 6, 8), (-5, 6, 9), (-2, 6, 9), (1, 6, 9), (4, 6, 9), (7, 5, 8)]      # x, how far out it stands, how high the spine lies over it


def draw():
    p = Place("place.camp", "The Sleeping Camp: raiders asleep round embers in the bones of a beast; three chests, the last between its jaws; through the hall, or over it along the spine.",
              seed=23, sky=26)
    p.piece("A", lambda x, z: -19 <= x <= 23 and abs(z - CZ) <= (6 if x < 9 else 7) - (3 if x < -15 or x > 21 else 1 if x < -12 or x > 19 else 0))
    p.free(lambda x, z: ((x - 1.5) / 24) ** 2 + ((z + 13) / 17.5) ** 2 <= 1 and z < -5)
    rng = random.Random(5)

    # ---- the ground: trodden where they come and go, burnt round the embers
    p.path([(-9, -1), (-10, -8), (-15.5, -15), (-14.5, CZ + 0.5), (-6, CZ + 1.5), (2, CZ + 0.5), (9, CZ + 0.5)], 1.9, core="@worn", edge=("@worn", None, None))
    p.path([(-3, -1), (-3, -9), (-3.5, -16)], 1.5, core="@worn", edge=("@worn", None, None))
    p.path([(23, CZ + 0.5), (21, -14), (13, -6), (9, 0)], 1.3, core="@worn", edge=("@worn", None, None))
    p.patch(["Soil_Dirt_Burnt", "Soil_Dirt_Burnt", "Soil_Ash"], -1.5, CZ + 0.5, 3.6, 3.0, full=0.75)

    # ---- the beast
    p.on_piece("A")
    bone = lambda x, y, z: p.put(BONE, x, y, z)
    for n, (x, wide, high) in enumerate(RIBS):
        for side in (-1, 1):
            top = 1.0
            if (n, side) in ((2, 1), (5, 1)):               # two on the near side are broken: one looks in there
                top = 0.36 if n == 2 else 0.5
            last = None
            for k in range(0, 41):
                a = k / 40 * top * math.pi / 2
                z = CZ + side * round(wide * math.cos(a) ** 0.72 + 0.1)
                y = max(1, round(high * math.sin(a) ** 0.9))
                if last and (abs(y - last[0]) > 1 or abs(z - last[1]) > 1):
                    bone(x, last[0] + (1 if y > last[0] else 0), last[1] if y - last[0] > 1 else z)
                bone(x, y, z)
                last = (y, z)
            bone(x, 0, CZ + side * wide)
            for dx in (-1, 1):
                if rng.random() < 0.6:
                    p.put("Deco_Bone_Ribs", x + dx, 1, CZ + side * (wide + (0 if dx > 0 else 1)), E if dx > 0 else W)
    # the spine: two broad, a gap of two where it broke, its pieces on the floor under it
    ridge = lambda x: 7 if x <= -10 else 8 if x <= -7 else 9 if x <= 5 else 8
    for x in range(-12, 10):
        if x in (2, 3):
            continue
        y = ridge(x)
        bone(x, y, CZ)
        bone(x, y, CZ - 1)
        if x % 3 == 1:
            p.put("Deco_Bone_Spike", x, y + 1, CZ - 1)
        if x % 3 != 1:
            p.put("Deco_Bone_Spine", x, y - 1, CZ, 1)
    # the tail: down to the ground in steps
    for k, y in enumerate(range(6, 0, -1)):
        x = -13 - k
        for z in (CZ, CZ - 1) if y > 2 else (CZ,):
            bone(x, y, z)
            if y > 1:
                bone(x, y - 1, z)
    # the neck, and the skull: its jaws stand open to the east; its south horn comes down to the ground like a stair
    for x in (10, 11):
        for z in (CZ, CZ - 1):
            bone(x, 8 if x == 10 else 7, z)
    HALF = {11: 2, 12: 3, 13: 4, 14: 4, 15: 4, 16: 3, 17: 3, 18: 3, 19: 2, 20: 2, 21: 2, 22: 1}
    TOP = {11: 7, 12: 8, 13: 8, 14: 8, 15: 8, 16: 7, 17: 6, 18: 6, 19: 5, 20: 5, 21: 5, 22: 5}
    skull = set()
    for x, half in HALF.items():
        for dz in range(-half, half + 1):
            y = TOP[x] - (0 if abs(dz) < half - (half > 3) else 1 if abs(dz) < half else 2 if half > 3 else 1)
            skull.add((x, y, dz))                            # brow and snout
            if abs(dz) >= half - 1 and x < 19:
                skull.add((x, y - 1, dz))
            if x >= 16:
                skull.add((x, 4, dz))                        # the roof of its mouth
        for y in range(4, TOP[x]):
            skull.update({(x, y, -half), (x, y, half)} if y < TOP[x] - (1 if half > 3 else 0) else ())
        if x <= 13:                                          # the hinge of the jaw, and the back of the head with a hole a body fits through
            for y in range(1, 5):
                skull.update({(x, y, -half), (x, y, half)})
            if x == 12:
                skull.update((x, y, dz) for y in range(4, 7) for dz in range(-2, 3))
    skull -= {(x, y, dz) for x in (14, 15) for y in (5, 6) for dz in (-4, 4)}               # the eyes are holes
    skull -= {(x, 5, dz) for x in (21,) for dz in (-1, 1)}                                   # and so is the nose
    for (x, y, dz) in skull:
        bone(x, y, CZ + dz)
    for x in range(15, 22):                                  # the lower jaw lies on the ground
        for dz in (-HALF[x], HALF[x]):
            bone(x, 1, CZ + dz)
    for x, dz in ((17, 3), (17, -3), (19, 2), (19, -2), (21, 2), (21, -2), (22, 1), (22, -1)):
        p.put("Deco_Bone_Spike", x, 3, CZ + dz, 8)           # teeth: these hang
        if x in (17, 19):
            p.put("Deco_Bone_Spike", x, 2, CZ + dz)
    for x, y, dz in ((13, 6, 5), (13, 6, 6), (14, 5, 6), (15, 4, 6), (16, 3, 6), (17, 2, 6), (18, 1, 6)):
        bone(x, y, CZ + dz)
        if y > 1:
            bone(x, y - 1, CZ + dz)
        if y > 3 or x == 13:                                 # the north horn broke off
            bone(x, y, CZ - dz)
    p.put("Furniture_Feran_Candle", 13, 1, CZ - 3)
    p.put("Furniture_Feran_Candle", 13, 1, CZ + 2)
    p.put("Furniture_Feran_Candle", 14, 1, CZ - 3)

    # ---- hides over the far side of three bays, from the spine down
    for a, b in ((-10, -9), (-7, -6), (-4, -3), (5, 6)):
        for x in range(a, b + 1):
            top = min(ridge(a), ridge(b))
            for k in range(5):
                p.put(HIDE, x, top - k, CZ - 2 - k, N)

    # ---- the embers and those who sleep round them
    p.put("Fragment_Rpg_Fire>Deco_Campfire_Off", -2, 1, CZ + 1)
    for (x, z) in ((-3, CZ + 1), (-1, CZ + 1), (-2, CZ), (-2, CZ + 2), (-1, CZ)):
        p.put("Rock_Magma_Cooled", x, 0, z)
    for (x, z, n) in ((-4, CZ, "Rubble_Stone_Medium"), (0, CZ + 2, "Rubble_Stone"), (0, CZ, "Rubble_Stone_Medium"), (-3, CZ + 3, "Rubble_Stone")):
        p.put(n, x, 1, z, (x + z) % 4)
    p.put("Fragment_Rpg_Smoke>", -2, 5, CZ + 1)
    BED = "Furniture_Crude_Bed"
    p.put(BED, -6, 1, CZ - 2, N)
    p.put(BED, 0, 1, CZ - 3, N)
    p.put(BED, 5, 1, CZ + 2, S)
    p.put("Plant_Hay_Bundle", -6, 1, CZ + 4)
    p.put("Plant_Hay_Bundle", -7, 1, CZ + 3)
    p.spot("foe:1", -1.5, CZ - 1.6, N)
    p.spot("foe:2", 3.4, CZ + 2.5, W)
    p.spot("foe:3", -5.4, CZ + 3.6, S)
    p.spot("foe:4", -8.4, CZ - 1.4, W)
    p.spot("foe:5", 4.6, CZ - 2.6, E)

    # ---- what they carried off, in the hall
    p.put("Furniture_Crude_Chest_Large", 2, 1, CZ - 3, S)
    p.spot("middle", 2.8, CZ - 1.2, (3.0, CZ - 2.6), reach=1.9, block=(2, 1, CZ - 3))
    p.put("Fragment_Rpg_Glint", 2, 2, CZ - 3)
    p.put("Furniture_Ancient_Barrel", -10, 1, CZ - 4)
    p.put("Furniture_Ancient_Barrel", -9, 1, CZ - 4)
    p.put("Furniture_Village_Crate", 6, 1, CZ - 4)
    p.put("Furniture_Ancient_Sack", 7, 1, CZ - 3)
    p.put("Deco_Trork_Cage", 9, 4, CZ + 1)
    p.put("Deco_Iron_Chain_Small", 9, 5, CZ + 1)
    p.put("Deco_Iron_Chain_Small", 9, 6, CZ + 1)
    p.put(BONE, 9, 7, CZ + 1)
    p.put("Deco_Mug", -4, 1, CZ + 3)
    for (x, z) in ((-5, CZ - 4), (4, CZ + 4), (-8, CZ + 4)):
        p.put("Deco_Bone_Pile", x, 1, z)
    # ---- and between the jaws
    p.put("Furniture_Crude_Chest_Large", 14, 1, CZ + 1, E)
    p.put("Fragment_Rpg_Glint", 14, 2, CZ + 1)
    p.put("Deco_Treasure_Pile_Small", 14, 1, CZ + 3)
    p.spot("far", 16.5, CZ + 0.8, W, reach=2.0, block=(14, 1, CZ + 1))

    # ---- dry sticks and old bones underfoot, where a foot goes that does not look
    for n, (x, z, what) in enumerate([(-9, CZ + 2, "Wood_Sticks"), (-4, CZ - 3, "Wood_Sticks"), (2, CZ, "Wood_Sticks"), (7, CZ, "Wood_Sticks"), (10, CZ, "Wood_Sticks")]):
        p.put(what, x, 1, z, n % 4)
        p.spot("noise:%d" % (n + 1), x + 0.5, z + 0.5, N)

    # ---- before the hall: the heap by the road, with the first chest and a cold spit
    p.on_piece("0")
    p.on("Furniture_Crude_Chest_Large", 4, -8, S)
    p.on("Fragment_Rpg_Glint", 4, -8, up=1)
    p.spot("near", 4.9, -6.3, (4.9, -7.6), reach=2.0, block=(4, 1, -8))
    for (x, z, n, up) in [(6, -9, "Furniture_Village_Crate", 0), (7, -9, "Furniture_Village_Crate", 0), (6, -9, "Furniture_Village_Crate", 1), (7, -8, "Furniture_Ancient_Barrel", 0), (3, -10, "Furniture_Ancient_Barrel", 0),
                          (2, -9, "Furniture_Ancient_Sack", 0), (8, -7, "Furniture_Ancient_Sack", 0), (6, -10, "Furniture_Ancient_Crate", 0)]:
        p.on(n, x, z, (x + z) % 4, up=up)
    for x in (3, 8):
        for k in range(4):
            p.on("Wood_Beech_Trunk", x, -11, up=k)
        for k in range(2):
            p.on("Wood_Beech_Trunk", x, -7 if x == 3 else -6, up=k) if x == 8 else None
    for x in range(3, 9):
        p.put(HIDE + "_Shallow", x, 4, -10, S)
    p.on("Bench_Campfire", -7, -9)
    p.on("Wood_Beech_Trunk", -9, -9, 5)
    p.on("Wood_Beech_Trunk", -7, -11, 4)
    p.on("Deco_Bone_Pile", -6, -8)
    p.on("Deco_Bone_Skulls", -9, -10, E)
    p.on("Furniture_Crude_Torch>*Furniture_Crude_Torch_State_Definitions_Off", 9, -8)
    p.on("Furniture_Crude_Torch>*Furniture_Crude_Torch_State_Definitions_Off", 2, -7)
    for k, z in enumerate((-7, -8)):
        p.on("Deco_Bone_Spike_Large", 11, z)
    p.on("Deco_Bone_Skulls", 11, -7, W, up=1)
    p.on("Deco_Bone_Spike_Large", -12, -6)
    p.on("Deco_Bone_Skulls", -12, -6, E, up=1)
    for n, (x, z) in enumerate([(-3, -8), (0, -10), (-10, -8)]):
        p.on("Wood_Sticks", x, z, n)
        p.spot("noise:%d" % (n + 6), x + 0.5, z + 0.5, N)

    # ---- where one stands
    p.spot("stand", -8.5, 0.5, E)
    p.spot("out", 12.2, 0.5, E)
    p.on_piece(".")

    # ---- green, and old bones in it
    edge = lambda x, z: 1.0 if z > 4 or z < -13 or abs(x) > 9 else 0.35
    p.hold(-13, CZ - 5, 12, CZ + 5)
    p.hold(-9, -5, 10, 5)
    p.scatter(["@bush", "@fern", "@fern"], 34, edge, clear=1)
    p.scatter(["@tuft"], 60, lambda x, z: 0.12 if abs(x) < 13 and -16 < z < 0 else 0.8)
    p.scatter(["@flower"], 14, lambda x, z: 1.0 if z > 7 or abs(x) > 13 else 0.0)
    p.scatter(["Deco_Bone_Pile", "@rubble"], 12, lambda x, z: 1.0 if z < -6 else 0.0, clear=1)
    return p


if __name__ == "__main__":
    print(draw().write(), "letters")
