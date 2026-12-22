#!/usr/bin/env python3
"""Home, the Near End of the Last Mile: an island in the void, in five stages from a gate and a fire to a village.

  python3 tools/home.py          writes src/main/resources/rpg/home.json and home_cells.json
  python3 tools/home.py check    says whether they are what this file writes

Only what we build ourselves is written. The ship, the lighthouse, the houses and the trees are the game's own prefabs,
named here and fetched by the plugin when the place is put up.
"""
import json
import math
import os
import sys

from homekit import (EAST, NORTH, SOUTH, WEST, Isle, Place, boulder, cell, grow, line, noise, pick, runs, trail)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'resources', 'rpg')

TINT = '#6b9c36'                               # the grass of the void world: a little to the gold of the tree
GRASS = 'Soil_Grass'
STONE = [('Rock_Stone', 6), ('Rock_Stone_Mossy', 2), ('Soil_Gravel_Mossy', 1), ('Rock_Shale', 2)]
DEEP = [('Rock_Shale', 3), ('Rock_Slate', 4), ('Rock_Stone', 1)]
TROD = [('Soil_Pathway', 9), ('Soil_Dirt', 2), ('Soil_Gravel_Mossy', 1)]
VERGE = [('Soil_Pathway', 3), ('Soil_Dirt', 2), ('Soil_Grass_Full', 1)]
LOW = [('Plant_Grass_Lush_Short', 8), ('Plant_Grass_Sharp_Short', 5), (None, 4), ('Plant_Flower_Common_White2', 1)]
MEADOW = [('Plant_Grass_Lush', 4), ('Plant_Flower_Common_Yellow2', 2), ('Plant_Grass_Lush_Short', 4), ('Plant_Flower_Common_White', 2), ('Plant_Grass_Sharp', 3), ('Plant_Flower_Common_Orange', 1),
          ('Plant_Grass_Lush_Short', 3), ('Plant_Flower_Common_Blue2', 1)]
RIM = [('Plant_Grass_Lush_Tall', 3), ('Plant_Grass_Lush', 5), ('Plant_Fern', 3), ('Plant_Bush_Green', 1), ('Plant_Grass_Sharp', 4), (None, 4)]
HANG = [(('Plant_Vine_Hanging', 3), 4), (('Plant_Roots_Leafy', 1), 2), (None, 5)]
FIRE = (0, -3)
TREE = (3, 12)
GATE = -18
SHELF = (7, 3)                                # the first place's column


def on(kind, state):
    """A block in one of its states, as the game names it."""
    return '*%s_State_Definitions_%s' % (kind, state)


class Home:
    """What stands at each stage: our own cells and the game's prefabs, first to last."""

    def __init__(self):
        self.own, self.theirs, self.people = Place(), [], []
        self.isles = {}

    def bring(self, key, prefab, x, y, z, turn=0, leave=(), only=None):
        """One of the game's prefabs, its anchor at a cell, turned by quarters; what it brings of `leave` stays out."""
        self.theirs = [t for t in self.theirs if t['key'] != key]
        self.theirs.append(dict(key=key, prefab=prefab, at=[x, y, z], turn=turn, leave=list(leave)))

    def who(self, name, x, y, z, looks, does, arms=False):
        """One of the people on a spot (feet at y), turned to a column, doing something."""
        self.people = [q for q in self.people if q['who'] != name] + [dict(who=name, at=[x, y, z], looks=list(looks), does=does, arms=arms)]

    def drop(self, key):
        self.theirs = [t for t in self.theirs if t['key'] != key]


# ---------------------------------------------------------------- stage 1: the gate and the fire

def main_isle(h):
    i = Isle(1, 2, 20.5, 22, 17, 243, wild=.13)
    i.level = [(0, -15, 5), (FIRE[0], FIRE[1], 7), (9, 1, 5), (-10, 1, 3), (-7, -13, 3)]
    i.hills = [(TREE[0], TREE[1] + 1, 7.0, 2.6), (-14, 12, 5, 1.9), (16, -9, 5, 1.6)]
    i.build(h.own, GRASS, 'Soil_Dirt', STONE, DEEP, HANG)
    h.isles['main'] = i
    return i


def paths(p, i):
    """Trodden ground from the gate to the fire and on to every place. The stones of the runs are laid on the first of them."""
    keep = set()
    x, z = FIRE
    trail(p, i, [(0, GATE - 2), (0.8, -13), (-0.4, -9), (0, z - 3)], 1.35, 5, TROD, VERGE, keep)
    ring = [(x + 3.3 * math.cos(a / 8 * math.pi), z + 3.3 * math.sin(a / 8 * math.pi)) for a in range(17)]
    trail(p, i, ring, 1.0, 6, TROD, VERGE, keep)
    trail(p, i, [(x + 3, z + 1), (6, 0), (9, 0.5)], 0.8, 7, TROD, VERGE, keep)            # to the shelf
    trail(p, i, [(x - 3, z + 1), (-6, 0), (-10, 1)], 0.5, 8, TROD, VERGE, keep)           # to the wood yard
    trail(p, i, [(0, -13), (-3, -13.4), (-5, -13)], 0.7, 9, TROD, VERGE, keep)            # to Tally
    trail(p, i, [(x + 1, z + 3), (1, 5), (2, 9)], 0.3, 10, TROD, VERGE, keep)             # to the tree
    return keep


def gate(p):
    """Two posts that never belonged together, a ship's mast across them, a bit of a third house's roof, one door leaf of two."""
    z = GATE
    for x in range(-7, 8):
        for q in (z - 1, z, z + 1, z + 2):
            if abs(x) < 3 or cell(33, x, q) < 0.8 - 0.09 * (abs(x) - 3) ** 1.5:
                p.put(x, 0, q, pick(['Rock_Stone_Brick_Smooth', 'Rock_Stone_Cobble', 'Rock_Stone_Brick_Mossy', 'Rock_Marble_Brick_Smooth'] if abs(x) < 3 else ['Rock_Stone_Cobble', 'Soil_Gravel_Mossy'], cell(32, x, q)))
    # the west post: green stone, old, its top broken off
    p.box(-5, 1, z, -4, 7, z + 1, lambda x, y, q: 'Rock_Stone_Brick_Mossy' if cell(31, x, y, q) < 0.4 else 'Rock_Stone_Brick')
    p.box(-6, 1, z - 1, -3, 1, z + 2, 'Rock_Stone_Cobble')
    p.box(-5, 1, z, -4, 1, z + 1, 'Rock_Stone_Brick')
    p.put(-5, 8, z, 'Rock_Stone_Brick_Mossy')
    p.put(-5, 9, z, 'Furniture_Crude_Brazier')
    # the east post: marble, from somewhere better
    p.box(4, 1, z, 5, 7, z + 1, 'Rock_Marble_Brick')
    p.box(4, 1, z, 5, 1, z + 1, 'Rock_Marble_Brick_Ornate')
    p.box(4, 5, z, 5, 5, z + 1, 'Rock_Marble_Brick_Ornate')
    p.box(3, 1, z - 1, 6, 1, z - 1, 'Rock_Marble_Brick_Half')
    p.box(3, 1, z + 2, 6, 1, z + 2, 'Rock_Marble_Brick_Half')
    p.put(4, 8, z, 'Furniture_Human_Ruins_Lantern')
    # the mast, longer than the gate is wide, and what hangs from it
    for x in range(-9, 8):
        p.put(x, 6, z, 'Wood_Redwood_Trunk', 17)
    for x, n, lamp in ((-2, 1, 'Furniture_Kweebec_Lantern_Ceiling'), (0, 0, 'Deco_Lantern_Ceiling'), (2, 1, 'Furniture_Desert_Lantern_Ceiling'), (-8, 2, 'Deco_Lantern_Ceiling')):
        for k in range(n):
            p.put(x, 5 - k, z, 'Deco_Rope')
        p.put(x, 5 - n, z, lamp)
    # a roof for the middle only
    for x in range(-3, 4):
        p.put(x, 7, z + 1, 'Wood_Hardwood_Roof', SOUTH)
        p.put(x, 7, z - 1, 'Wood_Hardwood_Roof', NORTH)
        p.put(x, 7, z, 'Wood_Hardwood_Planks')
        p.put(x, 8, z, 'Wood_Hardwood_Roof_Flat')
    p.put(-3, 1, z + 1, 'Furniture_Human_Ruins_Door_Large', EAST)


def road(p):
    """The Last Mile beyond the gate: paving that hangs in the air, of four lands' stone, and comes apart in the haze."""
    lands = [(['Rock_Stone_Cobble', 'Rock_Stone_Cobble_Mossy', 'Rock_Stone_Brick_Mossy', 'Soil_Pathway'], 'Rock_Stone', 'Wood_Softwood_Fence', 'Deco_Lantern'),
             (['Rock_Sandstone_Brick', 'Rock_Sandstone_Cobble', 'Rock_Sandstone_Brick_Smooth', 'Soil_Sand'], 'Rock_Sandstone', 'Rock_Sandstone_Brick_Wall', 'Furniture_Desert_Lantern'),
             (['Rock_Shale_Brick', 'Soil_Snow_Brick', 'Rock_Shale_Cobble', 'Soil_Snow'], 'Rock_Shale', 'Rock_Shale_Brick_Wall', 'Furniture_Frozen_Castle_Lamp'),
             (['Rock_Volcanic_Cobble', 'Rock_Basalt_Brick', 'Rock_Volcanic_Brick', 'Soil_Ash'], 'Rock_Volcanic', 'Rock_Volcanic_Brick_Wall', 'Furniture_Village_Brazier')]
    way = []
    for k in range(0, 66):
        z = GATE - 2 - k
        x = 7 * math.sin(k / 12.0) * min(1, k / 10)
        y = round(2.2 * math.sin(k / 10.0) * min(1, k / 12))
        top, under, post, lamp = lands[min(3, k // 15)]
        half = 2.3 if k < 26 else 1.7
        for a in range(-3, 4):
            q = round(x) + a
            if abs(q - x) > half:
                continue
            torn = 0.02 + max(0, k - 8) / 110 + (0.18 if abs(q - x) > 1.5 else 0)
            if cell(41, q, z) < torn:
                continue
            p.put(q, y, z, pick(top, cell(42, q, z)))
            for d in range(1, 1 + round(3.2 * noise(43, q, z, 3) * (1 if abs(q - x) < 1.6 else .5))):
                p.put(q, y - d, z, under)
        if k % 11 == 6 and k < 56:
            q = round(x) + (3 if k // 11 % 2 else -3)
            p.box(q, y - 1 - k % 2, z, q, y, z, under)
            p.put(q, y + 1, z, post)
            p.put(q, y + 2, z, lamp)
        way.append((round(x), y, z))
    return way


def fire(p):
    x, z = FIRE
    p.box(x - 1, 0, z - 1, x + 1, 0, z + 1, lambda a, b, c: pick(['Rock_Stone_Cobble', 'Soil_Gravel_Mossy'], cell(8, a, c)))
    p.put(x, 1, z, on('Bench_Campfire', 'Processing'))
    for dx, dz, n in ((-1, -1, 'Rubble_Stone_Medium'), (1, -1, 'Rubble_Stone'), (-1, 1, 'Rubble_Stone'), (1, 1, 'Rubble_Stone_Medium'), (0, -1, 'Rubble_Stone'), (0, 1, 'Rubble_Stone')):
        p.put(x + dx, 1, z + dz, n)
    # seats, no two of a kind: a throne, a pew, a log, a stool, a kitchen chair
    p.put(x - 4, 1, z, 'Furniture_Royal_Magic_Chair', EAST)
    p.put(x, 1, z + 4, 'Furniture_Castle_Bench', NORTH)
    for k in (-1, 0, 1):
        p.put(x + 4, 1, z + k, 'Wood_Birch_Trunk_Half', 0)
    p.put(x + 3, 1, z - 3, 'Furniture_Crude_Stool', SOUTH)
    p.put(x - 3, 1, z - 3, 'Furniture_Lumberjack_Chair', SOUTH)
    p.put(x - 4, 1, z + 2, 'Furniture_Tavern_Barrel')
    p.put(x - 4, 2, z + 2, 'Deco_Tankard')


def shelf(p, i):
    """Eleven places in two rows, and a lamp in the twelfth, under a sail. Its back is to the tree; it looks at whoever comes in."""
    x0, z = SHELF
    p.clear(x0 - 3, 1, z - 4, x0 + 8, 7, z + 2)
    p.box(x0 - 2, 0, z - 2, x0 + 7, 0, z + 1, lambda a, b, c: 'Wood_Hardwood_Planks' if x0 - 2 < a < x0 + 7 or cell(12, a, c) < .5 else 'Soil_Pathway')
    p.box(x0 - 1, 1, z + 1, x0 + 6, 5, z + 1, 'Wood_Darkwood_Planks')
    for y in (1, 3, 5):
        p.box(x0, y, z, x0 + 5, y, z, 'Wood_Goldenwood_Planks')
    for x in (x0 - 1, x0 + 6):
        p.box(x, 1, z, x, 5, z, 'Wood_Goldenwood_Beam')
    p.put(x0 + 3, 2, z, 'Deco_Lantern')
    # the sail: two posts in front, the cloth from the back wall down to them
    for x in (x0 - 2, x0 + 7):
        p.post(x, 1, z - 3, 4, 'Wood_Darkwood_Beam')
        p.post(x, 1, z + 1, 5, 'Wood_Darkwood_Beam')
    for x in range(x0 - 2, x0 + 8):
        c = 'White' if (x - x0) % 4 in (0, 1) else 'Red'
        p.put(x, 6, z + 1, 'Cloth_Roof_%s_Flat' % c, NORTH)
        p.put(x, 6, z, 'Cloth_Roof_%s_Flat' % c, NORTH)
        p.put(x, 5, z - 1, 'Cloth_Roof_%s_Shallow' % c, NORTH)
        p.put(x, 5, z - 2, 'Cloth_Roof_%s_Shallow' % c, NORTH)
        p.put(x, 4, z - 3, 'Cloth_Roof_%s_Flap' % c, NORTH) if x not in (x0 - 2, x0 + 7) else None


def tally(p):
    """Tally's folding table, a lamp, and the lost property nobody has sorted."""
    x, z = -7, -13
    p.box(x - 2, 0, z - 2, x + 2, 0, z + 2, lambda a, b, c: 'Soil_Pathway' if cell(14, a, c) < 0.8 else 'Soil_Dirt')
    p.clear(x - 3, 1, z - 3, x + 3, 5, z + 3)
    p.put(x + 1, 1, z, 'Furniture_Crude_Table', EAST)
    p.put(x + 1, 2, z, 'Furniture_Crude_Candle')
    p.put(x - 1, 1, z, 'Furniture_Tavern_Chair', EAST)
    for a, b, c, n, r in ((-3, 1, -2, 'Furniture_Ancient_Wardrobe', EAST), (-3, 1, 1, 'Deco_Moving_Box', 0), (-3, 2, 1, 'Deco_Bat_Plush', EAST), (-2, 1, 2, 'Deco_Moving_Box', 0),
                          (-3, 1, 2, 'Furniture_Tavern_Barrel', 0), (-2, 1, -3, 'Furniture_Ancient_Crate', 0), (-1, 1, -3, 'Deco_Book_Pile_Large', 0), (-2, 2, -3, 'Deco_Kweebec_Plush', SOUTH),
                          (0, 1, 3, 'Deco_Bucket', 0), (-1, 1, 3, 'Deco_Treasure_Pile_Small', 0)):
        p.put(x + a, b, z + c, n, r)
    p.put(x + 2, 1, z - 3, 'Furniture_Lumberjack_Lamp', EAST)


def woodyard(p, i):
    """Barnaby's chopping block and more split wood than one fire needs."""
    x, z = -11, 1
    p.clear(x - 3, 1, z - 3, x + 3, 5, z + 3)
    p.box(x - 1, 0, z - 1, x + 2, 0, z + 1, lambda a, b, c: 'Soil_Dirt' if cell(15, a, c) < .7 else 'Soil_Pathway')
    p.put(x, 1, z, 'Bench_Lumbermill', EAST)
    for k in range(5):
        p.put(x - 3, 1, z - 2 + k, 'Wood_Oak_Trunk', 17)
        if 0 < k < 4:
            p.put(x - 3, 2, z - 2 + k, 'Wood_Birch_Trunk', 17)
    p.put(x - 1, 1, z + 3, 'Wood_Oak_Trunk')


def far_things(h):
    """Bits of other places that hang off the edge and never come nearer: a door, a stair, a boat, a bed."""
    p = h.own
    def bit(x, y, z, r, seed, turf=GRASS, rock=STONE, deep=7):
        i = Isle(x, z, r, r, deep, seed, flat=1, wild=.25)
        i.base = y
        i.build(p, turf, 'Soil_Dirt' if turf == GRASS else rock[0][0], rock, DEEP, HANG)
        return i
    sand = [('Rock_Sandstone', 3), ('Rock_Sandstone_Red', 1)]
    cold = [('Rock_Shale', 3), ('Rock_Slate', 1)]
    bit(-44, 9, -30, 3.2, 71)                                                  # a door, and nothing behind it
    for a in (-46, -42):
        p.box(a, 10, -30, a, 13, -30, 'Wood_Darkwood_Beam')
    p.box(-46, 13, -30, -42, 13, -30, 'Wood_Darkwood_Beam', 17)
    p.box(-45, 10, -30, -43, 12, -30, 'Wood_Village_Wall_White_Full')
    p.box(-44, 10, -30, -44, 11, -30, 'Empty')
    p.put(-44, 10, -30, 'Furniture_Village_Door', SOUTH)
    bit(47, -9, -34, 4, 72, 'Soil_Snow', cold)                                 # a snowed-in fir
    h.bring('far fir', 'Orbis/Trees/Fir_Snow/Stage_1/Fir_Snow_Stage1_001', 47, -8, -34)
    bit(40, 6, 44, 3, 73, 'Soil_Sand', sand)                                   # a stair to nowhere
    for k in range(6):
        p.box(38 + k, 7 + k, 43, 38 + k, 7 + k, 45, 'Rock_Sandstone_Brick_Stairs', EAST)
        if k:
            p.box(38 + k, 6 + k, 43, 38 + k, 6 + k, 45, 'Rock_Sandstone_Brick')
    bit(-6, -14, 52, 3.6, 74)                                                  # a bed, made
    p.put(-6, -13, 52, 'Furniture_Village_Bed', NORTH)
    p.put(-4, -13, 51, 'Deco_Lantern')
    bit(-52, -6, 26, 2.6, 75)
    p.put(-52, -5, 26, 'Furniture_Lumberjack_Sign', WEST)
    bit(58, 14, 6, 2.4, 76, 'Soil_Ash', [('Rock_Volcanic', 3), ('Rock_Basalt', 1)])
    p.put(58, 15, 6, 'Furniture_Village_Brazier')


def dress(h, i, keep):
    p = h.own
    for x, z, r, high, s in ((-16, -8, 2.4, 2.4, 81), (18, -4, 2.2, 2.0, 82), (15, 9, 2.8, 3.0, 83), (-15, 8, 1.8, 1.6, 84), (-6, 18, 2.2, 1.8, 85), (11, -14, 2.0, 1.6, 86)):
        t = i.tops.get((x, z))
        if t is not None:
            boulder(p, x, t, z, r, high, s, [('Rock_Stone', 4), ('Rock_Stone_Mossy', 3)], 'Plant_Moss_Rug_Green')
    for (x, z), t in i.tops.items():                                          # gold leaves under the tree
        d = math.hypot(x - TREE[0], z - TREE[1])
        if d < 6.5 and p.free(x, t + 1, z) and cell(62, x, z) < 0.5 - d / 15:
            p.put(x, t + 1, z, 'Plant_Petals_Yellow' if cell(63, x, z) < .7 else 'Plant_Petals_Orange')
    near = lambda x, z: math.hypot(x - FIRE[0], z - FIRE[1]) < 10 or abs(x) < 6 and z < -8
    rim = lambda x, z: i.edge(x, z) > 0.80
    grow(p, i, 60, RIM, 0.75, rim, keep)
    grow(p, i, 61, LOW, 0.42, lambda x, z: near(x, z) and not rim(x, z), keep)
    grow(p, i, 64, MEADOW, 0.80, lambda x, z: not near(x, z) and not rim(x, z), keep)


def stage1():
    h = Home()
    i = main_isle(h)
    p = h.own
    keep = paths(p, i)
    gate(p)
    h.road = road(p)
    fire(p)
    shelf(p, i)
    tally(p)
    woodyard(p, i)
    h.bring('tree', 'Orbis/Trees/Amber/Stage_1/Amber_Stage1_001', TREE[0], i.tops[TREE] + 1, TREE[1])
    dress(h, i, keep)
    far_things(h)
    x, z = FIRE
    h.who('Tally', -8, 1, -13, (0, -13), 'dice')
    h.who('Otto', 3, 1, -15, (3, -30), 'guard', True)
    h.who('Cobb', x + 1.6, 1, z + 1.4, (x, z), 'cook')
    h.who('Barnaby', -10, 1, 1.9, (-11, 1), 'chop', True)
    h.who('Quince', 11.5, 1, 0.5, (8, -1), 'read')
    return h


STAGES = [stage1]


def homes():
    return [s() for s in STAGES]


# what a stage is called, what a player is told of it, and how many steps lead to it (a lost run is one, a won run two)
NAMES = [('gate', 'The gate and the fire', 'A gate, a fire, and a shelf with nothing on it yet.', 0)]

# where one comes in and looks; the gate's middle; both as x, y, z, and the column looked at
SPOTS = {'arrive': [0.5, 1, -14.5, 1.5, 0], 'gate': [0.5, 1, GATE + 0.5, 0.5, GATE - 20]}

SAYS = {
    'Tally': ['There you are. Somebody has to be at the gate when you get back.', 'I played both sides while you were out. I lost.', 'The road goes out through there. It comes back too. Mostly.'],
    'Otto': ['Nothing came through while you were gone.', 'I like this gate. It has only the one door, but I brought mine.', 'Go on. I will have an eye on it.'],
    'Cobb': ['It has been about to boil since noon.', 'Sit down. No, not on that one, that one is mine.', 'You are bleeding on my clean floor. It is grass, but it was clean.'],
    'Barnaby': ['I do beg its pardon, but we need the wood.', 'Would you mind standing back a little? Thank you so much.', 'I have split enough for a year. I keep saying sorry and starting again.'],
    'Quince': ['Ah! I was just about to say. It was about... no.', 'This page starts very well. It is the same page as yesterday.', 'Eleven places on that shelf. One of them is for the end of this sentence.'],
}


def stones(home):
    """Where the stones of the runs go: the middle of the path from the fire to the gate, then beside it, then round the fire."""
    i = home.isles['main']
    x, z = FIRE
    out = []
    for q in range(z - 4, GATE - 1, -1):
        out.append((0, q))
    for q in range(z - 4, GATE + 1, -1):
        out += [(-1, q), (1, q)] if q % 2 else [(1, q), (-1, q)]
    ring = [(x + round(3.3 * math.cos(a / 16 * math.pi)), z + round(3.3 * math.sin(a / 16 * math.pi))) for a in range(-8, 24)]
    for c in ring:
        if c not in out:
            out.append(c)
    return [[a, i.tops.get((a, b), 0), b] for a, b in out]


def shelf_places():
    """The eleven places: the upper row, then the lower one round its lamp."""
    x0, z = SHELF
    return [[x0 + k, 4, z] for k in range(6)] + [[x0 + k, 2, z] for k in range(6) if k != 3]


def data():
    """home.json and home_cells.json."""
    hs = homes()
    palette_of = lambda p: dict(zip(('palette', 'runs'), (lambda n, r: (n, [v for run in r for v in run]))(*runs(p))))
    cells, before = [], {}
    for h in hs:
        change = Place({c: b for c, b in h.own.items() if before.get(c) != b})
        change.update({c: ('', 0) for c in before if c not in h.own})
        cells.append(palette_of(change))
        before = dict(h.own)
    pieces, moving = [], {}
    for n, h in enumerate(hs, 1):
        for t in h.theirs:
            same = [q for q in pieces if q['to'] == n - 1 and all(q.get(k) == t.get(k) for k in ('key', 'prefab', 'at', 'turn', 'leave'))]
            if same:
                same[0]['to'] = n
            else:
                pieces.append(dict(t, **{'from': n, 'to': n}))
    people = []
    for n, h in enumerate(hs, 1):
        for q in h.people:
            same = [o for o in people if o['to'] == n - 1 and all(o[k] == q[k] for k in ('who', 'at', 'looks', 'does', 'arms'))]
            if same:
                same[0]['to'] = n
            else:
                people.append(dict(q, **{'from': n, 'to': n, 'lines': SAYS.get(q['who'], [])}))
    plan = {'about': 'Home, the Near End, as tools/home.py writes it: change that and run it again. y 0 is the ground, x grows east, z south.',
            'stages': [dict(key=k, name=a, line=b, steps=s) for k, a, b, s in NAMES[:len(hs)]],
            'spots': SPOTS, 'path': stones(hs[-1]), 'shelf': shelf_places(), 'pieces': pieces, 'people': people}
    return plan, {'about': 'Written by tools/home.py. A stage holds only what differs from the one before; runs are x, y, z, how many along x, which of the palette.', 'stages': cells, 'pieces': moving}


def text(d):
    """JSON that a person can still find their way in: one line an entry."""
    def one(v):
        return json.dumps(v, ensure_ascii=False, separators=(', ', ': '))
    out = []
    for k, v in d.items():
        if isinstance(v, list) and v and isinstance(v[0], dict):
            out.append('%s: [\n    %s\n  ]' % (one(k), ',\n    '.join(json.dumps(q, ensure_ascii=False, separators=(',', ':') if k == 'stages' and 'runs' in q else (', ', ': ')) for q in v)))
        else:
            out.append('%s: %s' % (one(k), one(v)))
    return '{\n  ' + ',\n  '.join(out) + '\n}\n'


FILES = ('home.json', 'home_cells.json')

if __name__ == '__main__':
    want = [text(d) for d in data()]
    if sys.argv[1:] == ['check']:
        bad = [f for f, t in zip(FILES, want) if not os.path.exists(os.path.join(ROOT, f)) or open(os.path.join(ROOT, f), encoding='utf-8').read() != t]
        print('home: ' + (', '.join(bad) + ' differ from what tools/home.py writes' if bad else 'as written'))
        sys.exit(1 if bad else 0)
    for f, t in zip(FILES, want):
        with open(os.path.join(ROOT, f), 'w', encoding='utf-8', newline='\n') as o:
            o.write(t)
        print(f, len(t), 'bytes')
    for n, h in enumerate(homes(), 1):
        print('stage', n, len(h.own), 'cells of ours,', len(h.theirs), 'pieces of the game,', len(h.people), 'people')
