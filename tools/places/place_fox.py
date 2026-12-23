"""The Fox's Hollow: the ground a fox with a lantern on its tail leads one over (world/FoxRun). A giant's stump with a root that
arches over the way, a stair up another, the giant itself fallen from stump to boulder as a bridge with room to run under it,
a thicket with a way through its leaves, a small bridge over a dip, and a mound with a den in it that is somebody else's now. Its
way is drawn with it, leg by leg ("run:1:01" and on): the fox runs from place to place of it, so each of them is stood on and walked
to. It keeps to where most stops have room: 13 to the west, 18 to the east, 27 to the north. For any land, in its own wood and stone."""
from kit import *

BARK, TRUNK, STEP, LEAF, ROOTS, MOSS, CAP = "@bark", "@trunk", "@barkstair", "@leaf", "@roots", "@moss", "@glowcap"
PLANK, FENCE, WILD, TURF, DIRT, WORN = "@plank", "@fence", "@wild", "@turf", "@dirt", "@worn"
SX, SZ = -9, -21                              # the stump's middle
TOP = 6                                       # the y of the wood one walks on up there: the stump's floor, the fallen trunk's back
DX, DZ = 12, -15                              # the den's middle
ALONG_Z, ALONG_X = 4, 5                       # how a log is turned that lies that way
# the way of the fox. Up there it is said how high; on the ground it is the ground's
LEGS = [
    [(-2.4, -5.6), (-4.6, -5.5), (-7.0, -5.5), (-9.2, -5.8), (-10.4, -7.2), (-10.9, -9.4), (-10.9, -11.4), (-9.8, -12.8), (-8.0, -13.2), (-6.4, -14.0)],
    [(-3.4, -9.8), (-3.4, -11.6), *[(-3.4, -12.5 - k, 2 + k) for k in range(TOP)], (-3.0, -19.4, 7), (-1.6, -20.5, 7), (0.5, -20.5, 7), (2.5, -20.5, 7), (4.5, -20.5, 7), (6.5, -20.5, 7), (8.5, -20.5, 7),
     (10.6, -21.2, 7), (11.0, -23.4, 7), *[(9.5 - k, -23.9, 7 - k) for k in range(TOP)], (3.2, -24.8), (1.4, -25.4)],
    [(-2.8, -25.0), (-0.4, -24.8), (1.8, -24.2), (2.5, -22.6), (2.5, -20.6), (2.5, -18.4), (2.5, -16.6), (3.2, -15.5), (5.0, -15.5), (6.5, -14.8), (6.5, -13.0), (6.0, -11.6), (4.6, -11.5)],
    [(0.4, -11.5), (-1.2, -10.6), (-1.2, -8.6), (0.6, -7.4), (3.0, -7.0), (5.4, -7.5, 1), (7.5, -7.5, 1), (9.5, -7.5, 1), (11.4, -7.8), (12.5, -8.8), (12.5, -10.4)],
]
THICKET = [(2.5, -18.5), (2.5, -15.5), (6.5, -15.5), (6.5, -11.5), (3.5, -11.5), (0.0, -11.5)]


def draw():
    p = Place("place.fox", "The Fox's Hollow: a giant's stump with an arching root, its trunk fallen as a bridge one can run over and under, a thicket, a small bridge, a den in a mound; and the way the fox runs.", seed=53, sky=24)
    p.piece("0", lambda x, z: ((x - 1.5) / 16.5) ** 2 + ((z + 14.5) / 13) ** 2 <= 1)
    p.free(lambda x, z: ((x - 1.5) / 20) ** 2 + ((z + 14.5) / 16) ** 2 <= 1 and z < -4)
    rng = random.Random(17)
    put = p.put

    # ---- the ground: a dip under the small bridge; the worn way comes last, along the fox's places
    p.raise_(8.0, -7.4, 2.5, 2.5, -2, flat=0.42)

    # ---- the stump: a ring of bark, its floor rotten and mossy, splinters of the trunk still standing at its back
    for x in range(SX - 5, SX + 6):
        for z in range(SZ - 5, SZ + 6):
            d = math.hypot(x - SX, z - SZ) + (cell(2, x, z) - 0.5) * 0.7
            if d > 4.1:
                continue
            h = TOP - 1 if d < 2.2 else TOP
            if d > 3.0 and z < SZ + 1 and x < SX + 3:
                h = TOP + 1 + int(cell(3, x, z) ** 0.8 * 4.5)
            for y in range(0, h + 1):
                put(BARK if d > 2.2 or y < h else DIRT, x, y, z)
            if h == TOP - 1 and cell(4, x, z) < 0.5:
                put(CAP if cell(5, x, z) < 0.22 else MOSS, x, h + 1, z)

    def root(line, thick=1, wide=0):
        """A line of places with a height, laid as it runs, so many thick (down) and wide (east or south)."""
        for (ax, ay, az), (bx, by, bz) in zip(line, line[1:]):
            n = max(abs(bx - ax), abs(by - ay), abs(bz - az), 1)
            lies = ALONG_X if abs(bx - ax) > abs(bz - az) else ALONG_Z
            for i in range(n + 1):
                x, y, z = (round(a + (b - a) * i / n) for a, b in ((ax, bx), (ay, by), (az, bz)))
                for t in range(thick):
                    for w in range(wide + 1):
                        put(BARK, x + (w if lies == ALONG_Z else 0), y - t, z + (w if lies == ALONG_X else 0), lies)
    root([(SX, 5, SZ + 4), (SX, 6, SZ + 6), (SX, 6, SZ + 9), (SX, 5, SZ + 10)], 2, 1)              # the great arch over the first leg
    root([(SX, 5, SZ + 10), (SX + 1, 4, SZ + 11), (SX + 2, 3, SZ + 12)], 2, 1)
    root([(SX + 2, 3, SZ + 12), (SX + 3, 2, SZ + 13), (SX + 4, 1, SZ + 13)], 2)
    root([(SX + 4, 1, SZ + 13), (SX + 6, 0, SZ + 13)], 1)
    root([(SX - 3, 4, SZ + 1), (SX - 4, 2, SZ + 4), (SX - 4, 0, SZ + 7)], 2)
    root([(SX - 4, 2, SZ - 1), (SX - 5, 1, SZ - 2), (SX - 6, 0, SZ - 2)], 1)
    root([(SX, 3, SZ - 4), (SX + 1, 1, SZ - 6)], 1)
    root([(SX + 3, 4, SZ + 3), (SX + 3, 2, SZ + 5), (SX + 3, 0, SZ + 8)], 2)
    for x, z in ((SX - 2, SZ + 4), (SX + 2, SZ + 4), (SX + 1, SZ + 5), (SX + 4, SZ - 3), (SX - 5, SZ + 1)):
        if ("0", x, 1, z) not in p.cells:
            p.on(ROOTS, x, z, rng.randrange(4))
    # the root one climbs: a stair two wide up to the fallen trunk
    for k in range(TOP):
        z = -13 - k
        for x in (-4, -3):
            for y in range(1, k + 1):
                put(BARK, x, y, z, ALONG_Z)
            put(STEP, x, k + 1, z, S)
        if k in (1, 2, 4):
            put(BARK, -5 if k != 2 else -2, max(1, k - 1), z, ALONG_Z)
    for x in range(-5, -1):                                       # where stair, stump and trunk meet
        for z in range(-22, -18):
            for y in range(TOP - 2, TOP + 1):
                put(BARK, x, y, z, ALONG_X)
    for x, z in ((-5, -19), (-5, -22), (-2, -22)):
        for y in range(1, TOP - 2):
            put(BARK, x, y, z)

    # ---- the giant, fallen from its stump to the boulder in the east: five wide in its middle, three high under it
    for x in range(-2, 9):
        for y, z0, z1 in ((TOP, -22, -20), (TOP - 1, -23, -19), (TOP - 2, -22, -20)):
            for z in range(z0, z1 + 1):
                if y == TOP - 1 and z in (-23, -19) and cell(6, x, z) < 0.12:
                    continue
                put(BARK, x, y, z, ALONG_X)
        for z in (-22, -20, -23, -19):
            if cell(8, x, z) < 0.3:
                put(MOSS, x, TOP + 1 if z in (-22, -20) else TOP, z)
    for x, z, h in ((1, -23, 1), (4, -19, 0), (6, -23, 2)):       # stubs of branches
        for y in range(TOP, TOP + h + 1):
            put(TRUNK, x, y, z)
        put("@beam", x, TOP + h + 1, z)
    for x, z in ((0, -19), (4, -19), (7, -23), (-1, -23), (6, -19)):       # vines hang from it over the way under it
        for y in range(TOP - 2, TOP - 3 - (x % 2), -1):
            put("Plant_Vine_Hanging", x, y, z)
    # the boulder it lies on, with a way down to the north
    for x in range(8, 13):
        for z in range(-24, -18):
            edge = (x == 12) + (z in (-24, -19))
            h = TOP - 1 - (int(cell(9, x, z) * 1.6) if edge == 1 else 2 + int(cell(10, x, z) * 2) if edge == 2 else 0)
            for y in range(0, h + 1):
                put(TURF if y == h and h < TOP - 1 and cell(11, x, z) < 0.6 else WILD, x, y, z)
    for x in range(9, 12):
        for z in range(-23, -19):
            log = x == 9 and z > -23
            put(BARK if log else TURF if cell(12, x, z) < 0.55 else WILD, x, TOP, z, ALONG_X if log else 0)
    for k in range(TOP):                                         # steps down its north side to the west, hewn by whoever hauled here
        x = 9 - k
        for z in (-25, -24):
            for y in range(0, TOP - k):
                put(WILD, x, y, z)
            put("@stair", x, TOP - k, z, W)
    for x in (10, 11):
        for z in (-25, -24, -23):
            for y in range(0, TOP + 1):
                put(WILD if y < TOP or cell(12, x, z) < 0.5 else TURF, x, y, z)

    # ---- the thicket: young trees over a heap of leaves, and a way through it that turns twice; mushrooms glow along it
    for x in range(-3, 11):
        for z in range(-18, -7):
            d = off(x + 0.5, z + 0.5, THICKET)
            edge = math.hypot((x - 3.7) / 6.3, (z + 12.9) / 4.9) + (hills(12, x, z, 2.7) - 0.5) * 0.5
            if edge > 1 or p.h.get((x, z), 0) < 0:
                continue
            tall = round((1 - edge) ** 0.6 * 4.2 + hills(5, x, z, 2.6) * 2.0)
            for y in range(1, tall + 1):
                if d < 1.45 and y <= 2 or d < 0.8 and y == 3 or cell(13, x * 7 + y, z) < (0.30 if y == tall else 0.07):
                    continue
                put(LEAF, x, y, z)
            if d < 1.45:
                p.soil(DIRT if cell(15, x, z) < 0.6 else WORN, x, z)
    for x, z, h in ((0, -15, 5), (4, -13, 6), (9, -13, 4), (4, -9, 5), (0, -9, 4), (8, -17, 5)):
        for y in range(0, h):
            put(TRUNK, x, y, z)
        for a in range(-2, 3):
            for b in range(-2, 3):
                for c in range(0, 3):
                    if a * a + b * b + (c - 0.6) ** 2 * 1.7 < 5.2 - cell(14, x + a, z * 5 + b + c) * 2.6 and ("0", x + a, h + c, z + b) not in p.cells:
                        put(LEAF, x + a, h + c, z + b)
    # a leaf that no other holds would hang in the air
    near = lambda c: [(c[0] + a, c[1] + b, c[2] + d) for a, b, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    leaves = {c[1:] for c, (name, _) in p.cells.items() if name == LEAF}
    held = [c for c in leaves if c[1] == 1 or any(p.cells.get(("0", *q), ("", 0))[0] in (TRUNK, BARK) for q in near(c))]
    seen = set(held)
    while held:
        for q in near(held.pop()):
            if q in leaves and q not in seen:
                seen.add(q)
                held.append(q)
    for c in sorted(leaves - seen):
        del p.cells[("0", *c)]
    for x, z in ((4, -17), (5, -14), (8, -11), (1, -13), (2, -10), (4, -10), (1, -17), (8, -15)):
        if ("0", x, 1, z) not in p.cells or p.cells[("0", x, 1, z)][0] == LEAF:
            p.on(CAP, x, z, rng.randrange(4))

    # ---- the small bridge over the dip
    for x in range(5, 11):
        for z in (-8, -7):
            put(PLANK, x, 0, z)
    for x in (5, 10):
        for z in (-9, -6):
            put("@beam", x, 0, z)
            put("@beam", x, 1, z)
    for x in range(6, 10):
        put(FENCE, x, 1, -9, S)

    # ---- the den: a mound, hollow, its mouth to the south; bones before it
    R = 6.4
    for x in range(DX - 7, DX + 8):
        for z in range(DZ - 7, DZ + 8):
            d = math.hypot((x - DX) / R, (z - DZ) / R)
            if d >= 1 or not p.mine(x, z) or p.part[(x, z)] != "0" or p.h.get((x, z), 0) < 0:
                continue
            h = round(6.4 * (1 - d ** 2.2) + (hills(8, x, z, 3) - 0.5) * 1.6)
            if h < 1 or off(x + 0.5, z + 0.5, THICKET) < 1.7 or any(("0", x, y, z) in p.cells for y in (TOP - 1, TOP)):
                continue
            for y in range(0, h + 1):
                put(TURF if y == h else DIRT if y == h - 1 and h < 5 else WILD, x, y, z)
            if cell(16, x, z) < 0.2:
                put("@tuft", x, h + 1, z)
    for x in range(DX - 4, DX + 5):                               # the hollow in it, and the way in
        for z in range(DZ - 4, DZ + 8):
            room = math.hypot((x - DX) / 3.7, (z - DZ) / 3.5) <= 1
            mouth = abs(x - DX) <= 1 and z > DZ
            if room or mouth:
                for y in range(1, 4 if room and math.hypot(x - DX, z - DZ) < 2.6 or mouth and z < DZ + 6 else 3):
                    put("", x, y, z)
                p.soil(DIRT if cell(17, x, z) < 0.55 else "@bed", x, z)
    for x, z, h in ((DX - 2, DZ + 5, 3), (DX + 2, DZ + 5, 4), (DX - 3, DZ + 5, 1), (DX - 2, DZ + 6, 1), (DX + 3, DZ + 5, 2), (DX + 2, DZ + 6, 2)):
        for y in range(0, h + 1):                                 # two stones either side of its mouth, and a log across them
            put(WILD if y < h or h > 2 else TURF, x, y, z)
    for x in range(DX - 3, DX + 4):
        put(BARK, x, 4, DZ + 5, ALONG_X)
        put(TURF if cell(19, x, 1) < 0.7 else MOSS, x, 5, DZ + 5) if abs(x - DX) < 3 else None
    for x, n in ((DX - 2, 2), (DX + 2, 1), (DX + 1, 1)):           # vines at its sides: what is in there is to be seen
        for y in range(3, 3 - n, -1):
            put("Plant_Vine_Hanging", x, y, DZ + 6)
    for name, x, z, t in (("Deco_Bone_Pile", DX - 3, DZ + 1, 0), ("Deco_Bone_Skulls", DX + 3, DZ - 1, 3), ("Deco_Bone_Pile", DX + 3, DZ + 7, 2), ("Deco_Bone_Skulls", DX + 4, DZ + 6, 1), ("Deco_Bone_Ribs", DX + 4, DZ + 8, 1)):
        p.on(name, x, z, t)
    p.on("@candle", DX + 1, DZ - 3)                                # (somebody's, once)
    p.on("Fragment_Rpg_Glint", DX - 1, DZ - 3)
    p.on("Deco_Treasure_Pile_Small", DX, DZ - 3, S)
    p.on(CAP, DX + 2, DZ - 2)
    p.on(CAP, DX - 3, DZ - 1)

    # ---- its places, the way worn along them, and fresh earth where it digs
    for n, leg in enumerate(LEGS):
        for k, q in enumerate(leg):
            to = leg[k + 1] if k + 1 < len(leg) else (2 * q[0] - leg[k - 1][0], 2 * q[1] - leg[k - 1][1])
            p.spot("run:%d:%02d" % (n + 1, k + 1), q[0], q[1], (to[0], to[1]), reach=1.0, y=q[2] if len(q) > 2 else None)
        for a, b in zip(leg, leg[1:]):
            if len(a) + len(b) == 4:
                p.path([a, b], 1.5, core=WORN, edge=(WORN, DIRT, None, None), fray=1.6)
    p.path([(-9, 0), (-5, -3), (-2.4, -5.6)], 1.6, core=WORN, edge=(WORN, DIRT, None))
    for x, z in ((-6.4, -14.0), (1.4, -25.4), (4.6, -11.5)):
        for a in (-1, 0):
            for b in (-1, 0):
                p.soil(DIRT, math.floor(x + 0.5) + a, math.floor(z + 0.5) + b)

    # ---- where one stands
    p.spot("den", DX + 0.5, DZ + 7.4, N, reach=2.4)
    for k, (x, z) in enumerate([(-1.0, -1.0), (1.8, 0.8), (0.4, -2.2), (2.4, -1.2), (-1.6, 1.2)]):
        p.spot("foe:%d" % (k + 1), DX + x + 0.5, DZ + z + 0.5, S)
    for k, (x, z) in enumerate([(1.0, -4.4), (3.0, -4.8), (4.8, -4.2)]):
        p.spot("wait:%d" % (k + 1), x, z, N)
    p.spot("stand", -8.5, 0.5, E)
    p.spot("out", 12.2, 0.5, E)

    # ---- what grows here
    ok = lambda x, z: min(off(x + 0.5, z + 0.5, [(q[0], q[1]) for q in leg]) for leg in LEGS) > 1.3
    p.scatter(["@fern", "@bush", "@fern"], 46, lambda x, z: 0.9 if ok(x, z) and z < -6 else 0.35 if z > 6 else 0.0)
    p.scatter([CAP, "@mushroom"], 14, lambda x, z: 0.9 if ok(x, z) and z < -6 and math.hypot(x - SX, z - SZ) < 9 else 0.0)
    p.scatter(["@tuft"], 90, lambda x, z: 0.8 if ok(x, z) else 0.05)
    p.scatter(["@flower"], 18, lambda x, z: 0.8 if ok(x, z) and x > -4 else 0.0)
    p.scatter(["@rubble"], 10, lambda x, z: 0.9 if ok(x, z) and x > 8 and z < -8 else 0.0)
    return p


if __name__ == "__main__":
    print(draw().write(), "letters")
