"""The ship that moors at the Near End (stage 2): two masts, a cabin at the stern, a hold full of bunks, and her anchor still out.

She is drawn along z, her bow to the north, from her own middle; y 0 is the quay's boards, so that one walks over to her on the
level. A hull is a stack of outlines: how far it is from her middle line to her side, by how far along she is and how high."""
import math

from homekit import EAST, NORTH, SOUTH, WEST, Place, cell, pick

BOW, STERN, KEEL, DECK, HALF = -19, 17, -7, 1, 4.6
LOW, SIDE, TOP = [('Wood_Darkwood_Planks', 7), ('Wood_Blackwood_Planks', 2)], [('Wood_Redwood_Planks', 8), ('Wood_Hardwood_Planks', 3)], 'Wood_Goldenwood_Planks'
SPAR = 'Wood_Redwood_Trunk'
X, Z = 5, 4                                       # a trunk laid along x, along z


def half(z, y):
    """How far her side is from her middle line, there."""
    t = (z - BOW) / 13.0
    along = min(1.0, max(0.0, t)) ** 0.62 if t < 1 else 1.0
    if z > 8:
        along *= 1 - 0.30 * ((z - 8) / (STERN - 8)) ** 1.6
    v = max(0.0, min(1.0, (y - KEEL + 0.4) / (DECK - KEEL)))
    sharp = 0.40 + 0.55 * max(0.0, (BOW + 11 - z) / 11.0) + 0.30 * max(0.0, (z - 11) / 6.0)       # fuller in the middle, sharp at both ends
    return HALF * along * v ** sharp


def inside(x, y, z):
    return KEEL <= y <= DECK and BOW + max(0, (DECK - y)) * 0.55 <= z <= STERN - max(0, (DECK - 2 - y)) * 0.35 and abs(x) <= half(z, y) - 0.05


def sail(p, z, y0, y1, wide, seed, colours):
    """A sail across her under the yard at z, of the game's cloth: out before the wind by two, straight down, and back in; patched with whatever there was."""
    for x in range(-wide, wide + 1):
        for y in range(y0, y1 + 1):
            n = 'Cloth_Roof_' + pick(colours, cell(seed, (x + 41) // 3, (y + 40) // 3))
            if y == y1:
                p.put(x, y, z - 1, n, NORTH)
            elif y == y1 - 1:
                p.put(x, y, z - 2, n, NORTH)
            elif y == y0:
                p.put(x, y, z - 1, n, SOUTH)
            elif y == y0 + 1:
                p.put(x, y, z - 2, n, SOUTH)
            else:
                p.put(x, y, z - 3, n + '_Vertical', NORTH)


def stay(p, x, y, z, n, turn=NORTH):
    """A rope along her middle that climbs aft at a slant, from a place on, so many blocks; it goes behind whatever is there already."""
    for k in range(n):
        if p.free(x, y + k, z + k):
            p.put(x, y + k, z + k, 'Deco_Rope_Diagonal', turn)


def ship():
    p = Place()
    # ---- the hull
    for z in range(BOW, STERN + 1):
        for y in range(KEEL, DECK + 1):
            for x in range(-6, 7):
                if not inside(x, y, z):
                    continue
                shell = any(not inside(x + a, y + b, z + c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
                if y == DECK:
                    p.put(x, y, z, 'Wood_Softwood_Planks' if cell(1, x, z // 3) < .72 else 'Wood_Hardwood_Planks')
                elif shell:
                    p.put(x, y, z, TOP if y == DECK - 1 else pick(LOW, cell(2, x, y, z // 3)) if y < -2 else 'Wood_Village_Wall_Blue_Full' if y == -1 and z % 4 == 0 and -8 < z < 12 else pick(SIDE, cell(3, x, y, z // 4)))
    # her keel and the stem that rises before her
    for z in range(BOW + 5, STERN + 1):
        p.put(0, KEEL, z, 'Wood_Oak_Trunk', Z)
        if z > STERN - 1:
            p.box(0, KEEL, z, 0, DECK, z, 'Wood_Oak_Trunk')
    for y, z in ((-6, BOW + 4), (-5, BOW + 3), (-4, BOW + 3), (-3, BOW + 2), (-2, BOW + 1), (-1, BOW + 1), (0, BOW), (1, BOW), (2, BOW - 1), (3, BOW - 1)):
        p.put(0, y, z, 'Wood_Oak_Trunk')
    for k in range(7):                                                          # the spar before her bow
        p.put(0, 3 + (k + 1) // 2, BOW - 1 - k, SPAR, Z)
    p.put(0, -2, BOW - 1, 'Wood_Oak_Trunk', 0)
    p.put(0, -1, BOW - 1, 'Furniture_Temple_Wind_Statue_Gaia', NORTH)           # who has looked ahead for her all this time
    # the rudder
    p.box(0, KEEL, STERN + 1, 0, 0, STERN + 1, 'Wood_Darkwood_Planks')
    p.box(0, KEEL, STERN + 2, 0, -3, STERN + 2, 'Wood_Darkwood_Planks')
    # ---- the rail: open where the gangway comes over her east side
    rim = [(x, z) for z in range(BOW, STERN + 1) for x in range(-6, 7) if inside(x, DECK, z) and any(not inside(x + a, DECK, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for x, z in rim:
        if x > 0 and -1 <= z <= 2:
            continue
        p.put(x, 2, z, 'Wood_Hardwood_Planks' if z <= -11 or z >= 9 else pick(SIDE, cell(5, x, z)))
        if -11 < z < 9 and z % 4 == 0:
            p.put(x, 3, z, 'Wood_Redwood_Beam')
        elif -11 < z < 9:
            p.put(x, 3, z, 'Wood_Goldenwood_Planks_Half' if z % 4 == 2 else 'Wood_Redwood_Planks_Half')
    # ---- the forecastle: three steps up, where one looks out ahead
    for z in range(BOW, -11):
        for x in range(-6, 7):
            if inside(x, DECK, z):
                p.put(x, 2, z, 'Wood_Hardwood_Planks')
                p.put(x, 3, z, 'Wood_Softwood_Planks')
    for x, z in rim:
        if z < -11:
            p.put(x, 4, z, 'Wood_Goldenwood_Fence', EAST if abs(x) > 1 else NORTH)
    for x in (-1, 0, 1):
        p.put(x, 2, -10, 'Wood_Hardwood_Stairs', SOUTH)
        p.put(x, 2, -11, 'Wood_Hardwood_Planks')
        p.put(x, 3, -11, 'Wood_Hardwood_Stairs', SOUTH)
    for x in (-3, -2, 2, 3):
        p.put(x, 2, -11, 'Wood_Hardwood_Planks')
    p.put(0, 4, -17, 'Deco_Lantern')
    p.put(-1, 4, -13, 'Furniture_Tavern_Barrel')
    p.put(1, 4, -14, 'Deco_Rope', X)
    # ---- the cabin at the stern, and the deck over it
    for z in range(9, STERN + 1):
        for x in range(-6, 7):
            if not inside(x, DECK, z):
                continue
            edge = (x, z) in rim
            for y in (2, 3, 4):
                if edge:
                    p.put(x, y, z, 'Wood_Village_Wall_Blue_Full' if (x + z) % 3 else 'Wood_Hardwood_Planks')
                elif z == 9:
                    p.put(x, y, z, 'Wood_Village_Wall_White_Full' if abs(x) > 1 and y < 4 else 'Wood_Hardwood_Planks')
            p.put(x, 5, z, 'Wood_Hardwood_Planks')
            if edge and z > 9:
                p.put(x, 6, z, 'Wood_Goldenwood_Fence', EAST if abs(x) > 2 and z < STERN else SOUTH)
    for y in (2, 3):                                                            # its door stands open
        p.pop((0, y, 9), None)
    for x in (-2, 0, 2):                                                        # windows aft, with light in them
        p.put(x, 3, STERN, 'Rock_Crystal_Yellow_Block')
        p.put(x, 3, STERN + 1, 'Furniture_Village_Window', SOUTH) if x else None
    for z in (11, 14):
        for s in (-1, 1):
            w = max(x for x in range(0, 7) if inside(x, DECK, z))
            p.put(s * w, 3, z, 'Rock_Crystal_Yellow_Block')
    p.put(-1, 2, 14, 'Furniture_Village_Bed', NORTH)
    p.put(1, 2, 14, 'Furniture_Human_Ruins_Desk', WEST)
    p.put(1, 3, 14, 'Deco_Map')
    p.put(1, 3, 13, 'Furniture_Tavern_Candle')
    p.put(-2, 2, 11, 'Furniture_Village_Chest_Large', EAST)
    p.put(0, 4, 12, 'Deco_Lantern_Ceiling')
    # the stairs up to it, along her west side
    for k, z in enumerate((5, 6, 7, 8)):
        for x in (-3, -2):
            p.box(x, 2, z, x, 1 + k, z, 'Wood_Hardwood_Planks') if k else None
            p.put(x, 2 + k, z, 'Wood_Hardwood_Stairs', NORTH)
    for x in (-3, -2):
        p.pop((x, 6, 9), None)
    # the tiller, for whoever steers a ship that is tied up; and her lantern
    p.box(0, 6, STERN - 4, 0, 6, STERN - 1, 'Wood_Oak_Branch_Long', Z)
    p.put(0, 6, STERN, 'Wood_Oak_Trunk')
    for a in (-1, 0, 1):
        for y in (7, 8, 9):
            p.put(a, y, STERN + 1, 'Rock_Crystal_Yellow_Block' if a == 0 and y == 8 else 'Wood_Darkwood_Planks' if y != 8 else 'Wood_Darkwood_Beam')
    p.put(0, 7, STERN, 'Wood_Darkwood_Beam')
    p.put(0, 10, STERN + 1, 'Wood_Darkwood_Roof_Flat')
    # ---- the hold: down a ladder of steps, bunks on both sides, a chest for each of the band
    for z in range(-10, 12):
        for x in range(-4, 5):
            if inside(x, -4, z) and p.free(x, -4, z):
                p.put(x, -4, z, 'Wood_Softwood_Planks')
    for z in (-1, 0, 1, 2, 3):                                                  # the hatch
        for x in (-1, 0):
            p.pop((x, DECK, z), None)
    for k, z in enumerate((3, 2, 1, 0, -1)):
        for x in (-1, 0):
            p.put(x, 1 - k, z, 'Wood_Hardwood_Stairs', NORTH)
            if k < 4:
                p.put(x, -k, z, 'Wood_Hardwood_Planks')
    p.put(-1, -3, 2, 'Furniture_Tavern_Barrel')
    p.put(0, -3, 2, 'Furniture_Ancient_Sack')
    for z in range(-2, 5):
        for x in (-2, 1):
            p.put(x, 2, z, 'Wood_Goldenwood_Fence', EAST)
    for x in (-1, 0):
        p.put(x, 2, -2, 'Wood_Goldenwood_Fence', SOUTH)
    for z in (-8, -5):
        for x, t in ((-3, SOUTH), (1, SOUTH)):
            if p.free(x, -3, z):
                p.put(x, -3, z, 'Furniture_Village_Bed', t)
    for z, x, t, n in ((4, 3, WEST, 'Furniture_Village_Chest_Small'), (5, 3, WEST, 'Furniture_Crude_Chest_Small'), (6, 3, WEST, 'Furniture_Kweebec_Chest_Small'), (7, 3, WEST, 'Furniture_Human_Ruins_Chest_Small'),
                       (4, -3, EAST, 'Furniture_Desert_Chest_Small'), (5, -3, EAST, 'Furniture_Lumberjack_Chest_Small'), (6, -3, EAST, 'Furniture_Royal_Magic_Chest_Small'), (7, -3, EAST, 'Furniture_Ancient_Chest_Small')):
        if p.free(x, -3, z):
            p.put(x, -3, z, n, t)
    for z in (-6, 3, 8):
        p.put(1 if z == 3 else 0, 0, z, 'Deco_Lantern_Ceiling')
    # ---- on deck: a table laid for two, and only ever one of them comes
    p.put(2, 2, 5, 'Furniture_Tavern_Table', SOUTH)
    p.put(2, 3, 6, 'Furniture_Tavern_Candle')
    p.put(3, 3, 5, 'Deco_Scroll')
    p.put(2, 2, 4, 'Furniture_Tavern_Chair', SOUTH)
    p.put(2, 2, 7, 'Furniture_Tavern_Chair', NORTH)
    p.put(-3, 2, -6, 'Furniture_Village_Crate')
    p.put(-3, 2, -5, 'Furniture_Tavern_Barrel')
    p.put(-3, 3, -6, 'Halloween_Basket_Straw')
    p.put(3, 2, -7, 'Furniture_Tavern_Barrel')
    # ---- the masts, the yards, the sails
    cloth = [('White', 12), ('Blue', 3), ('Red', 1), ('Green', 1)]
    for z, top, yards in ((-7, 21, ((7, 13, 5), (15, 19, 3))), (6, 27, ((9, 17, 6), (19, 24, 4)))):
        p.box(0, 2, z, 0, top, z, SPAR)
        for y0, y1, w in yards:
            for x in range(-w, w + 1):
                p.put(x, y1 + 1, z, SPAR if abs(x) < w else 'Wood_Redwood_Branch_Long', X)
            sail(p, z, y0, y1, w - 1, 11 + z + y0, cloth)
        for x in (-3, 3):                                                       # the ropes from the lower yard down to her rail
            for y in range(4, yards[0][1] + 1):
                if p.free(x, y, z):
                    p.put(x, y, z, 'Deco_Rope')
        for a in (-1, 0, 1):                                                    # the crow's nest
            for b in (-1, 0, 1):
                if a or b:
                    p.put(a, top - 1, z + b, 'Wood_Hardwood_Planks_Half')
        p.put(0, top + 1, z, 'Deco_Lantern')
    for k in range(3):                                                          # her flag
        p.put(0, 26, 7 + k, 'Cloth_Block_Wool_Red' if k < 2 else 'Cloth_Block_Wool_Blue')
    stay(p, 0, 6, -23, 15)                                                      # from the spar before her bow to the fore mast, and on to the main one
    stay(p, 0, 14, -6, 12)
    # ---- barnacles and coral: she has been a long time in the water
    for (x, y, z), (n, _) in list(p.items()):
        if y < -3 and n in ('Wood_Darkwood_Planks', 'Wood_Blackwood_Planks') and p.free(x, y - 1, z) and cell(21, x, z) < 0.10 and z % 2:
            p.put(x, y - 1, z, 'Plant_Roots_Leafy')
    # ---- her anchor is still out: a chain, and the piece of sea floor it holds on to
    for y in range(-13, 1):
        p.put(3, y, -14, 'Deco_Iron_Chain_Small')
    p.put(3, 1, -14, 'Wood_Oak_Trunk')
    for x in range(-1, 8):
        for z in range(-18, -9):
            d = math.hypot((x - 3) / 3.6, (z + 14) / 3.4) + (cell(22, x, z) - .5) * .3
            if d < 1:
                for y in range(-16 - round(3 * (1 - d)), -14):
                    p.put(x, y, z, 'Soil_Sand' if y == -15 and False else 'Rock_Aqua' if y > -17 else 'Rock_Shale')
                r = cell(23, x, z)
                if d > .35 and r < .55:
                    p.put(x, -14, z, pick(['Plant_Coral_Bush_Red', 'Plant_Coral_Bush_Orange', 'Plant_Coral_Bush_Pink', 'Plant_Coral_Model_Blue', 'Plant_Coral_Bush_Blue', 'Rubble_Aqua'], r / .55))
    p.box(2, -14, -14, 4, -14, -14, 'Metal_Iron')
    p.put(3, -13, -14, 'Metal_Iron')
    return p
