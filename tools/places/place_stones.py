"""The Singing Stones: five tall stones in a half ring, each with marks of its own colour in its face, one to five as on a die, and a
broad plate before it with the same colour in its middle. Before them, by the road, a round plate: whoever stands on it sees all five
at once, and they sing (world/Ring turns the marks from clay to crystal while a stone sings, and finds them by their colour). In
the middle the ground gives up what a tune was worth. The old dead lie about the rim. For any land, in the land's own stone."""
from kit import *

CX, CZ = 0, -18                               # the middle of the ring: the cell where a plinth comes up
# they are of a stone of their own, blue and older than the land about them
ROUGH, BRICK, SMOOTH, ORNATE, SIGN = "Rock_Shale_Cobble", "Rock_Shale_Brick", "Rock_Shale_Brick_Smooth", "Rock_Shale_Brick_Ornate", "Rock_Shale_Brick_Decorative"
TABLET, TURF, WORN = "Rock_Slate_Brick_Smooth", "@turf", "@worn"
COLOURS = ("Soil_Clay_Red", "Soil_Clay_Green", "Rock_Runic_Blue_Brick", "Soil_Clay_Pink", "Soil_Clay_White")       # as world/Ring has them
PLATES = ((-6, 2), (-5, -4), (0, -6), (5, -4), (6, 2))         # from the west round by the north to the east, from the middle
# the marks on a stone's face, as on a die: how far to the right and up from the middle of the face, seen from its plate
PIPS = ([(0, 0)], [(-1, 1), (1, -1)], [(-1, 1), (0, 0), (1, -1)], [(-1, 1), (1, 1), (-1, -1), (1, -1)], [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)])
FACE, MOUTH = 4, 7                            # the y of the middle of a face, and of the hole its voice comes out of
# each stone by its boxes, seen from its plate: from y to y, from a to a (to the right), from b to b (away from one); its face is b = 0
SHAPES = ([(0, 1, -1, 2, 0, 2), (2, 7, -1, 1, 0, 1), (8, 8, -1, 0, 0, 1), (9, 9, 0, 0, 0, 0)],
          [(0, 1, -2, 1, 0, 2), (2, 8, -1, 1, 0, 2), (9, 10, -1, 0, 0, 1), (11, 11, -1, -1, 1, 1)],
          [(0, 1, -2, 2, 0, 2), (2, 10, -1, 1, 0, 2), (11, 12, -1, 1, 1, 2), (13, 14, 0, 1, 1, 1)],
          [(0, 0, -1, 2, 0, 2), (1, 8, -1, 1, 0, 2), (9, 11, 0, 1, 0, 1), (12, 12, 1, 1, 1, 1)],
          [(0, 1, -2, 1, 0, 2), (2, 7, -1, 1, 0, 1), (8, 9, 0, 1, 0, 1)])
# where the middle of each face stands from the ring's middle, and which way is away from one
FACES = (((-10, 2), "W"), ((-8, -7), "N"), ((0, -9), "N"), ((8, -7), "N"), ((10, 2), "E"))


def stone(p, n, rng):
    """Stone n (0 to 4): its boxes, a dark tablet with its marks, a row of signs over it with a hole in the middle, turf on its head."""
    (fx, fz), way = FACES[n]

    def cell_of(a, y, b):
        return (CX + fx + (a if way == "N" else -b if way == "W" else b), y, CZ + fz + (-b if way == "N" else -a if way == "W" else a))
    full = {(a, y, b) for y0, y1, a0, a1, b0, b1 in SHAPES[n] for y in range(y0, y1 + 1) for a in range(a0, a1 + 1) for b in range(b0, b1 + 1)}
    for (a, y, b) in sorted(full):
        if a == 0 and y == MOUTH:
            continue                                        # one sees the sky through it
        head = (a, y + 1, b) not in full
        if b == 0 and abs(a) <= 1 and FACE - 2 <= y <= FACE + 2:
            name = TABLET
        elif b == 0 and abs(a) <= 1 and y in (FACE - 3, MOUTH):
            name = SIGN if y == MOUTH else ORNATE
        elif head and y > 6 and rng.random() < 0.75:
            name = TURF
        else:
            name = BRICK if rng.random() < 0.34 else ROUGH
        p.put(name, *cell_of(a, y, b))
        if head and name == TURF and rng.random() < 0.5:
            x, _, z = cell_of(a, y, b)
            p.put("@tuft", x, y + 1, z)
    for a, up in PIPS[n]:
        p.put(COLOURS[n], *cell_of(a, FACE + up, 0))
    x, _, z = cell_of(2 if n in (1, 2) else -2, 1, -1)      # somebody still brings it a candle
    p.on("@candle", x, z)


def draw():
    p = Place("place.stones", "The Singing Stones: five tall stones in a half ring with marks of one to five, a plate before each, a round plate by the road from which they sing.", seed=47, sky=26)
    p.piece("0", lambda x, z: math.hypot(x - CX, z - CZ) <= 13.2)
    p.free(lambda x, z: math.hypot((x - CX) / 1.08, z - CZ + 0.5) <= 17.5 and z < -4)
    rng = random.Random(12)

    # ---- the ground: from the road to the round plate, and from the middle a ray of old flags to every plate
    p.path([(-9, 0), (-3, -3), (0.5, -6.5)], 2.0, core=WORN, edge=(WORN, None, None))
    p.path([(9, 0), (4, -3), (0.5, -6.5)], 1.4, core=WORN, edge=(WORN, None, None))
    for (x, z) in list(p.part):
        d = math.hypot(x - CX, z - CZ)
        if 8.4 < d <= 9.4 and z - CZ < 7 and cell(3, x, z) < 0.86:
            p.top[(x, z)] = ROUGH if cell(4, x, z) < 0.7 else BRICK
    for (px, pz) in PLATES + ((0, 9),):
        n = 2 * max(abs(px), abs(pz))
        for i in range(2, n):
            x, z = CX + round(px * i / n), CZ + round(pz * i / n)
            p.soil(BRICK if cell(6, x, z) < 0.5 else ROUGH, x, z)
    for x in range(-1, 2):                                     # the middle: what a tune was worth stands on this one
        for z in range(-1, 2):
            p.soil(ORNATE if x == z == 0 else SMOOTH, CX + x, CZ + z)
    # the five plates: three by three of dressed stone, the stone's colour in the middle
    for n, (px, pz) in enumerate(PLATES):
        for x in range(-1, 2):
            for z in range(-1, 2):
                p.soil(COLOURS[n] if x == z == 0 else SMOOTH, CX + px + x, CZ + pz + z)
                p.held.add((CX + px + x, CZ + pz + z))
    # the round plate, five across: a rim of dressed stone, signs within it, a carved middle
    for x in range(-2, 3):
        for z in range(-2, 3):
            if abs(x) + abs(z) < 4:
                p.soil(SMOOTH if abs(x) == 2 or abs(z) == 2 else ORNATE if x == z == 0 else SIGN, CX + x, CZ + 9 + z)
                p.held.add((CX + x, CZ + 9 + z))

    # ---- the stones. The one in the north is the tallest; the two at the ends look over the ring at each other
    for n in range(5):
        stone(p, n, rng)

    # ---- a sixth, long fallen, broken in three beside the way in; stumps set round the rim between the tall
    for x in (-10, -9, -8, -6, -5):
        for z in (10, 11):
            p.put(ROUGH if (x + z) % 3 else BRICK, CX + x, 1, CZ + z)
    p.put(TURF, CX - 9, 2, CZ + 11)
    p.put("Rock_Shale_Brick_Half", CX - 8, 2, CZ + 10)
    p.put("Rock_Shale_Brick_Half", CX - 5, 2, CZ + 10)
    for x, z, h in ((-11, -4, 2), (-4, -10, 1), (5, -10, 2), (11, -4, 1), (11, 7, 2), (-12, 7, 1)):
        for y in range(0, h + 1):
            p.put(ROUGH if y < h else BRICK, CX + x, y, CZ + z)
        p.put(TURF, CX + x, h + 1, CZ + z) if h > 1 else None

    # ---- the dead: bones at the rim, half sunk, and a hand's breadth of a rib cage by the fallen stone
    for name, x, z, t in (("Deco_Bone_Skulls", -4, -8, 0), ("Deco_Bone_Pile", 4, -9, 1), ("Deco_Bone_Pile", -10, -3, 2), ("Deco_Bone_Skulls", 10, -2, 3),
                          ("Deco_Bone_Ribs", -9, 6, 1), ("Deco_Bone_Pile", 9, 5, 0), ("Deco_Bone_Skulls", -4, 10, 2)):
        p.on(name, CX + x, CZ + z, t)
    # ---- somebody still comes here: candles round the round plate, two lamps on posts beside it
    for x, z in ((-2, 7), (3, 7), (-3, 10)):
        p.on("@candle", CX + x, CZ + z)
    for x in (-4, 4):
        p.put(BRICK, CX + x, 1, CZ + 9)
        p.put(ORNATE, CX + x, 2, CZ + 9)
        p.put("@lantern", CX + x, 3, CZ + 9)

    # ---- where one stands
    p.spot("round", CX + 0.5, CZ + 9.5, N, reach=2.0)
    for n, (px, pz) in enumerate(PLATES):
        looks = ((-10, 2), (-8, -7), (0, -9), (8, -7), (10, 2))[n]
        p.spot("plate:%d" % (n + 1), CX + px + 0.5, CZ + pz + 0.5, (CX + looks[0] + 0.5, CZ + looks[1] + 0.5), reach=1.6)
    p.spot("gift", CX + 0.5, CZ + 0.5, S, reach=1.6)
    for k, (x, z) in enumerate([(-2.6, 11.4), (3.4, 11.6), (5.6, 10.4)]):
        p.spot("wait:%d" % (k + 1), CX + x + 0.5, CZ + z, N)
    for k, (x, z) in enumerate([(-2.6, 1.6), (3.2, 1.2), (0.6, -2.8), (-3.4, -1.6), (3.0, 4.2)]):
        p.spot("foe:%d" % (k + 1), CX + x + 0.5, CZ + z + 0.5, S)
    p.spot("stand", -8.5, 0.5, E)
    p.spot("out", 12.2, 0.5, E)

    # ---- what grows here
    p.hold(CX - 1, CZ + 2, CX + 1, CZ + 12)
    ring = lambda x, z: math.hypot(x - CX, z - CZ)
    p.scatter(["@tuft"], 70, lambda x, z: 0.10 if ring(x, z) < 8 else 0.9 if (x, z) not in p.top else 0.1)
    p.scatter(["@rubble"], 16, lambda x, z: 0.9 if 8.5 < ring(x, z) < 13 else 0.0)
    p.scatter(["@bush", "@fern"], 30, lambda x, z: 1.0 if ring(x, z) > 13 and z < -6 or z > 6 else 0.0, clear=1)
    p.scatter(["@flower"], 14, lambda x, z: 0.8 if 9 < ring(x, z) < 14 or z > 8 else 0.0)
    return p


if __name__ == "__main__":
    print(draw().write(), "letters")
