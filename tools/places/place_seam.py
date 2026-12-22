"""The Old Seam: a mine cut into a crag of the land's own rock. One goes in by a timbered mouth with the rails, and it opens
into a chamber whose roof has fallen in a little: daylight comes down on the first vein. Ore shines in three walls; every
swing may bring the roof an answer, and the dead who dug here lie at the end. The second way in is a crawl round by the
north, past the winch; the last vein lies where the two meet. For any land, in the land's own rock."""
from kit import *

ROCK, PROP, PLANK, BEAM = "@wild.0", "Wood_Hardwood_Beam", "@plank", "@beam"
CX, CZ = 0, -17                               # the crag's middle


def draw():
    p = Place("place.seam", "The Old Seam: a mine in a crag, a chamber under a hole in its roof, three veins; rails in by the mouth, a crawl round by the north.", seed=41, sky=26)
    crag = lambda x, z: ((x - CX) / 17.5) ** 2 + ((z - CZ) / 10.5) ** 2 + (hills(8, x, z, 5) - 0.5) * 0.34
    rng = random.Random(3)

    # ---- the inside, as columns that are open and how high: a passage, the chamber, a side room, the crawl
    room = {}

    def dig(cx, cz, rx, rz, high, low=1):
        for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
            for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                d = math.hypot((x + 0.5 - cx) / rx, (z + 0.5 - cz) / rz) + (hills(12, x, z, 3) - 0.5) * 0.22
                if d <= 1:
                    room[(x, z)] = max(room.get((x, z), 0), max(low + 2, round(high * (1 - d * d) ** 0.5 + 1.2)))

    def tunnel(line, wide, high):
        for x in range(-19, 20):
            for z in range(-30, -5):
                if off(x + 0.5, z + 0.5, line) <= wide / 2:
                    room[(x, z)] = max(room.get((x, z), 0), high)

    tunnel([(-5.5, -7), (-5.5, -12), (-3.5, -16)], 4.2, 3)            # the mouth and the rails
    dig(-0.5, -17.5, 6.6, 5.0, 6)                                     # the chamber
    tunnel([(5, -17), (10.5, -17.5)], 2.6, 3)                         # to the deep room
    dig(11.8, -17.8, 3.6, 3.4, 4)
    tunnel([(12.5, -8), (13.2, -11.5), (12.4, -15.5)], 2.2, 3)        # the second way, from the road's far side

    # ---- the crag round it, on ground that is filled up under it; only what one walks in is level
    inside = {(x + a, z + b) for (x, z) in room for a in (-1, 0, 1) for b in (-1, 0, 1)}
    p.piece("0", lambda x, z: (x, z) in inside)
    p.filled(lambda x, z: crag(x, z) <= 1.0 and z <= -7)
    p.free(lambda x, z: ((x - CX) / 21) ** 2 + ((z - CZ) / 13.5) ** 2 <= 1 and z < -6)
    top = {}
    for (x, z) in p.part:
        d = crag(x, z)
        if d > 1 or z > -7:
            continue
        h = 11.5 * max(0.0, 1 - d) ** 0.5 + 2.4 * (hills(15, x, z, 4) - 0.5) + (1.6 if x < -3 else 0) * (1 if d < 0.8 else 0)
        top[(x, z)] = max(0, round(h))
    for (x, z), h in list(top.items()):
        r = room.get((x, z), 0)
        if r and z < -8 and h < r + 2:
            top[(x, z)] = h = r + 2
        if r and z >= -8:
            top[(x, z)] = h = 0
        for y in range(1, h + 1):
            if y > r:
                p.put(ROCK, x, y, z)
        if h > max(1, r) and hills(17, x, z, 3) > 0.42:
            p.put("@turf", x, h, z)
            if rng.random() < 0.3:
                p.put("@tuft", x, h + 1, z)
    # the hole in the chamber's roof, with what fell under it
    for (x, z) in top:
        if ((x + 0.5 - 1.2) / 2.6) ** 2 + ((z + 0.5 + 18.2) / 2.1) ** 2 <= 1:
            for y in range(1, top[(x, z)] + 2):
                p.put("", x, y, z)
    for (x, z, n) in ((1, -19, 1), (2, -19, 1), (0, -18, 0), (2, -18, 0)):
        p.put(ROCK, x, 1, z) if n else p.put("@rubble", x, 1, z)
    p.put("@bush", 1, 2, -19)
    for (x, z) in ((3, -18), (0, -20)):
        p.put("@fern", x, 1, z)
    for (x, z), r in room.items():
        if (x, z) in p.part:
            p.top[(x, z)] = ("@dirt", "@dirt", "Soil_Gravel", ROCK)[int(cell(6, x, z) * 4)]

    # ---- timber: the mouth in trunks, frames along the passage, props in the chamber
    for x in (-9, -3):
        for y in range(1, 5):
            p.put("@bark", x, y, -8)
    for x in range(-10, -1):
        p.put("@bark", x, 5, -8, 5)
    for x in range(-8, -3):
        p.put(PLANK, x, 6, -8)
    p.put("@hang", -6, 4, -8)
    p.put("Deco_Bone_Skulls", -6, 7, -8, S)
    for z in (-10, -12):
        for x in (-8, -4):
            for y in (1, 2, 3):
                p.put(PROP, x, y, z)
        for x in range(-8, -3):
            p.put(PROP, x, 4, z, 5)
    for (x, z) in ((-5, -20), (3, -15), (-4, -15)):
        for y in range(1, room.get((x, z), 3) + 1):
            p.put(PROP, x, y, z)
    p.put("@hang", -2, room.get((-2, -16), 3), -16)
    p.put("@lantern", 10, 1, -16)
    for z in range(-15, -4):
        p.put("Rail", -6, 1, z)
    p.put("Rail_Kart", -6, 1, -10)

    # ---- the three veins, each with its glint and a place to swing from
    def vein(name, cells, stand, face, use):
        for (x, y, z) in cells:
            p.put("Ore_Gold_Stone", x, y, z)
        p.put("Fragment_Rpg_Glint", face[0], face[1], face[2])
        p.spot(name, stand[0], stand[1], use, reach=2.0, block=cells[0])
    wall = lambda x, z, dx, dz: next(((x + dx * k, z + dz * k) for k in range(1, 9) if (x + dx * k, z + dz * k) not in room), None)
    a = wall(-3, -18, -1, 0)
    vein("thin", [(a[0], 2, a[1]), (a[0], 3, a[1])], (a[0] + 2.0, a[1] + 0.5), (a[0] + 1, 2, a[1]), (a[0] + 0.5, a[1] + 0.5))
    b = wall(-1, -20, 0, -1)
    vein("thick", [(b[0], 2, b[1]), (b[0] + 1, 2, b[1]), (b[0], 3, b[1]), (b[0] - 1, 3, b[1])], (b[0] + 0.5, b[1] + 2.0), (b[0], 2, b[1] + 1), (b[0] + 0.5, b[1] + 0.5))
    c = wall(12, -18, 1, 0)
    vein("deep", [(c[0], 2, c[1]), (c[0], 1, c[1]), (c[0], 2, c[1] + 1), (c[0], 3, c[1]), (c[0], 2, c[1] - 1), (c[0], 3, c[1] + 1)], (c[0] - 1.2, c[1] + 0.5), (c[0] - 1, 2, c[1]), (c[0] + 0.5, c[1] + 0.5))
    # ---- those who dug here
    p.put("Deco_Bone_Pile", 9, 1, -19)
    p.put("Deco_Bone_Skulls", 11, 1, -20)
    for k, (x, z, w) in enumerate([(10.6, -19.4, S), (13.2, -19.2, W), (10.0, -16.6, E), (2.6, -16.0, W), (-2.6, -20.4, E)]):
        p.spot("foe:%d" % (k + 1), x, z, w)
    for k, (x, z) in enumerate([(-1, -17), (-4, -18), (2, -16), (10, -18)]):
        p.spot("roof:%d" % (k + 1), x + 0.5, z + 0.5, N)

    # ---- before the mouth: the yard, a winch, a heap of what was brought out
    p.on_piece("0")
    p.path([(-9, 0), (-5.5, -4), (-5.5, -8)], 2.0, core="@worn", edge=("@worn", "Soil_Gravel", None))
    p.path([(9, 0), (12, -5), (12.5, -9)], 1.4, core="@worn", edge=("@worn", None, None))
    p.patch(["Soil_Gravel", "@dirt", None], -4, -6, 6, 3.4, full=0.3)
    for (x, z, h) in ((-1, -8, 1), (0, -8, 2), (1, -8, 1), (0, -9, 2), (1, -9, 2), (0, -7, 1), (2, -9, 1)):
        for y in range(1, h + 1):
            p.put(ROCK, x, y, z)
    p.put("Ore_Gold_Stone", 0, 2, -8)
    for (x, z, n, up) in ((3, -8, "@crate", 0), (4, -8, "@crate", 0), (3, -8, "@barrel", 1), (-10, -7, "@barrel", 0), (-10, -8, "@crate", 0)):
        p.on(n, x, z, up=up)
    p.on("@lantern", -10, -9)
    p.spot("stand", -8.5, 0.5, E)
    p.spot("out", 12.2, 0.5, E)

    # ---- green
    p.hold(-9, -5, 10, 5)
    p.on_piece("0")
    p.scatter(["@bush", "@fern"], 26, lambda x, z: 1.0 if z > 5 or abs(x) > 10 else 0.2, clear=1)
    p.scatter(["@rubble"], 18, lambda x, z: 1.0 if z < -4 else 0.05)
    p.hold(-8, -16, -4, -7)
    p.scatter(["@tuft"], 60, lambda x, z: 0.8 if (x, z) not in room else 0.05)
    p.scatter(["@flower"], 14, lambda x, z: 1.0 if z > 7 or abs(x) > 12 else 0.0)
    return p


if __name__ == "__main__":
    print(draw().write(), "letters")
