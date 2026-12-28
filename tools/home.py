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

import home_base
from home_base import PLACES, built
from home_bell import FLOOR, festoon, stall, tower
from home_light import DARK, LIT, bridge, lighthouse
from home_ship import ship
from home_street import ASH, SAND, SNOW, STREET, houses
from homekit import (EAST, NORTH, SOUTH, WEST, Isle, Land, Place, boulder, cell, grow, hump, line, noise, oval, pick, runs, spun, trail)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'resources', 'rpg')

TINT = '#6b9c36'                               # the grass of the void world: a little to the gold of the tree
GRASS, PATH, DIRT = 'Soil_Grass', 'Soil_Pathway', 'Soil_Dirt'
STONE = [('Rock_Stone', 6), ('Rock_Stone_Mossy', 3), ('Rock_Shale', 1)]
DEEP = [('Rock_Shale', 3), ('Rock_Slate', 4), ('Rock_Stone', 1)]
TROD = [(PATH, 9), (DIRT, 2), ('Soil_Gravel_Mossy', 1)]
VERGE = [(PATH, 3), (DIRT, 2), ('Soil_Grass_Full', 1)]
LOW = [('Plant_Grass_Lush_Short', 8), ('Plant_Grass_Sharp_Short', 5), (None, 4), ('Plant_Flower_Common_White2', 1), ('Plant_Flower_Common_Yellow2', 1)]
MEADOW = [('Plant_Grass_Lush', 5), ('Plant_Flower_Common_Yellow2', 2), ('Plant_Grass_Lush_Short', 5), ('Plant_Flower_Common_Violet', 1), ('Plant_Grass_Sharp', 4), ('Plant_Flower_Common_Blue2', 1), ('Plant_Fern', 3),
          ('Plant_Lavender_Stage_0', 1), ('Plant_Grass_Lush_Short', 4), ('Plant_Flower_Common_Orange', 1), ('Plant_Grass_Lush_Tall', 2), ('Plant_Flower_Common_White2', 1)]
RIM = [('Plant_Grass_Lush_Tall', 4), ('Plant_Grass_Lush', 5), ('Plant_Fern_Tall', 3), ('Plant_Bush_Green', 2), ('Plant_Fern', 4), ('Plant_Grass_Sharp', 4), (None, 3), ('Plant_Bush_Lush', 1), ('Plant_Flower_Bushy_White', 1)]
HANG = [(('Plant_Vine_Hanging', 4), 6), (('Plant_Roots_Leafy', 1), 2), (None, 5)]
LAMP, KWEEBEC, DESERT, RUIN, TEMPLE = 'Deco_Lantern_Ceiling', 'Furniture_Kweebec_Lantern_Ceiling', 'Furniture_Desert_Lantern_Ceiling', 'Furniture_Human_Ruins_Lantern_Ceiling', 'Furniture_Temple_Light_Lantern_Ceiling'
CROOK = 'Furniture_Lumberjack_Lamp'             # a post with two lamps, 2.5 high
LONG, DEEPER, DOWN = 5, 4, 8                    # a trunk or a rope laid along x, along z; a crystal or a stone upside down
FIRE = (0, -3)
TREE = (0, 15)
GATE = -28                                      # the gate's middle; the road goes out to the north
HIGH = 4                                        # the ground at the gate lies so much above the fire's: one looks down on all of it
STEPS = {-19: 4, -18: 3, -15: 2, -14: 1}        # the steps from the gate's ground down to the green: the row of each, and how high it lies
CLIMB = {6: 1, 7: 2, 8: 3, 9: 4, 10: 5}         # and those up to the golden tree
RING = (28, -13)                                # the middle of the ring for practice fights
POND = (10.5, 2.5)


# the columns a large thing takes beside its own, at rotation 0: read off the game's boxes (Dec 21)
WIDE = {**{n: ((-1, 0),) for n in ('Bench_Lumbermill', 'Furniture_Ancient_Chest_Large', 'Furniture_Crude_Chest_Large', 'Furniture_Village_Chest_Large', 'Furniture_Ancient_Wardrobe', 'Furniture_Castle_Bench', 'Furniture_Human_Ruins_Desk',
                                   'Furniture_Village_Bench', 'Furniture_Tavern_Bench', 'Furniture_Village_Counter', 'Furniture_Royal_Magic_Couch', 'Furniture_Village_Wardrobe', 'Furniture_Crude_Wardrobe')},
        **{n: ((1, 0), (0, 1), (1, 1)) for n in ('Furniture_Crude_Table', 'Furniture_Village_Table', 'Furniture_Tavern_Table', 'Furniture_Human_Ruins_Table')},
        'Furniture_Human_Ruins_Door_Large': ((1, 0),), 'Furniture_Village_Bed': ((0, 1), (1, 0), (1, 1), (0, 2), (1, 2))}


def turned(dx, dz, q):
    return [(dx, dz), (dz, -dx), (-dx, -dz), (-dz, dx)][q % 4]


def reach(name, x, z, turn):
    """Every column a thing stands on."""
    return [(x, z)] + [(x + a, z + b) for a, b in (turned(*d, turn) for d in WIDE.get(name, ()))]


class Home:
    """What stands at each stage: our own cells and the game's prefabs, first to last."""

    def __init__(self):
        self.own, self.theirs, self.people = Place(), [], []
        self.isles = {}
        self.keep = set()                       # columns nothing grows on
        self.wet = set()                        # columns of still water
        self.goals = {}                         # places one must be able to walk to

    def bring(self, key, prefab, x, y, z, turn=0, leave=(), drift=None):
        """One of the game's prefabs, its anchor at a cell, turned by quarters; what it brings of `leave` stays out."""
        self.drop(key)
        self.theirs.append(dict(key=key, prefab=prefab, at=[x, y, z], turn=turn, leave=list(leave), **({'drift': list(drift)} if drift else {})))

    def moor(self, key, cells, x, y, z, drift):
        """Something of our own that comes in from outside: seen before its time, so many blocks off for every step still to go."""
        self.drop(key)
        self.theirs.append(dict(key=key, cells=cells, at=[x, y, z], drift=list(drift)))

    def drop(self, key):
        self.theirs = [t for t in self.theirs if t['key'] != key]

    def bare(self, x0, z0, x1, z1, y0, y1):
        """Takes away what stands in a box."""
        for c in [c for c in self.own if x0 <= c[0] <= x1 and y0 <= c[1] <= y1 and z0 <= c[2] <= z1]:
            del self.own[c]

    def who(self, name, x, y, z, looks, does, arms=False):
        """One of the people on a spot (feet at y), turned to a place, doing something."""
        self.people = [q for q in self.people if q['who'] != name] + [dict(who=name, at=[x, y, z], looks=list(looks), does=does, arms=arms)]

    def top(self, x, z):
        return self.isles['main'].tops[(x, z)]

    def on(self, name, x, z, turn=0, up=0):
        """Something on the ground of its column, or so many blocks above that."""
        y = self.top(x, z)
        for c in reach(name, x, z, turn):
            if up == 0 and self.isles['main'].tops.get(c) != y:
                raise ValueError('%s at %d %d: the ground under it is not level (%s, %s)' % (name, x, z, y, self.isles['main'].tops.get(c)))
            self.keep.add(c)
        self.own.put(x, y + 1 + up, z, name, turn)

    def post(self, name, x, z, high, turn=0, up=0):
        for k in range(high):
            self.on(name, x, z, turn, up + k)

    def hang(self, name, x, top, z, rope, by='Deco_Rope'):
        """A lamp on a rope: top is the cell the rope is tied under, rope how many cells it is long."""
        for k in range(rope):
            self.own.put(x, top - 1 - k, z, by)
        self.own.put(x, top - 1 - rope, z, name)

    def soil(self, x, z, name):
        i = self.isles['main']
        if (x, z) in i.tops:
            self.own.put(x, i.tops[(x, z)], z, name)
            self.keep.add((x, z))


# ---------------------------------------------------------------- stage 1: the gate and the fire

def main_isle(h):
    """The green: the fire in its middle, six plots in a horseshoe round it, the gate's terrace to the north, the golden tree on its hill to the south, a round of sand for practice to the east."""
    i = Land([(0, -27, 15.5, 8.4), (-9, -24, 7, 5.4), (9.5, -24, 7, 5.4), (0, -4, 21, 17), (-15, 11, 12.5, 14.5), (12, 13, 11.5, 12.5), (0, 16, 11, 10.5), (17.5, 0, 7.8, 8.6), (15, -13, 8, 8), (RING[0], RING[1], 9.4, 13.2), (-20, -5, 8, 12)], 9, 243, wild=.10)
    i.rolls = 0.9
    i.lifts = [hump(TREE[0], TREE[1], 3.2, 7.4, 5.2)]
    i.floors = [(lambda x, z: max(0.0, z + 20 + (noise(7, x, z, 4) - 0.5) * (0 if abs(x) < 5 else 2.6)), HIGH, 2.6), (oval(0, -3, 18, 9.5), 0, 2.0),
                (block(-26, -17, -11, 12), 0, 2.0), (block(-15, 10, -5, 26), 1, .6), (block(7, 8, 19, 21), 1, 1.6), (block(13, -5, 23, 6), 0, 2.0), (block(9, -19, 21, -7), 0, 2.0), (oval(RING[0], RING[1], 8.6, 12.4), 0, 2.0),
                (block(-3, -20, 3, 9), 0, .6), (lambda x, z: 0.0 if abs(x) < 6 and z <= -20 else 9, HIGH, 1)]
    i.build(h.own, GRASS, DIRT, STONE, DEEP, HANG)
    h.isles['main'] = i
    # where the ground drops by two or more it is rock, not earth
    for (x, z), t in i.tops.items():
        low = min(i.tops.get((x + a, z + b), t) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        for y in range(low + 1, t):
            h.own.put(x, y, z, pick(STONE, cell(301, x, y, z)))
        if t - low >= 2 and cell(302, x, z) < 0.35:
            h.own.put(x, t, z, pick(STONE, cell(303, x, z)))
    # the steps: from the gate's ground to the green, and up to the tree; each of what lay about
    old = [('Rock_Stone_Cobble_Stairs', 6), ('Rock_Stone_Brick_Stairs', 5), ('Rock_Lime_Cobble_Stairs', 1), ('Rock_Sandstone_Brick_Stairs', 1)]
    h.steps = set()
    for rows, half, down in ((STEPS, 3, SOUTH), (CLIMB, 2, NORTH)):
        for z in range(min(rows), max(rows) + 1):
            y = rows.get(z, None)
            for x in range(-half, half + 1):
                level = y - 1 if y else 2
                carve(h, x, z, level, pick(['Rock_Stone_Cobble', 'Rock_Stone_Cobble_Mossy', 'Rock_Stone_Brick_Smooth'], cell(35, x, z)))
                if y:
                    h.own.put(x, y, z, pick(old, cell(34, x, z)), down)
                    h.steps.add((x, z))
                h.keep.add((x, z))
    return i


def block(x0, z0, x1, z1):
    """How far a column lies outside a rectangle, in blocks (0 inside)."""
    return lambda x, z: math.hypot(max(x0 - x, 0, x - x1), max(z0 - z, 0, z - z1))


def carve(h, x, z, level, name):
    """A column brought to a height: what stands over it goes, what is missing under it is filled."""
    i = h.isles['main']
    t = i.tops.get((x, z))
    if t is None:
        return
    for y in range(level + 1, max(t, level) + 4):
        h.own.pop((x, y, z), None)
    for y in range(t, level):
        h.own.put(x, y, z, 'Rock_Stone')
    h.own.put(x, level, z, name)
    i.tops[(x, z)] = level


def paths(h):
    """Trodden ground, three blocks wide, from the gate to the fire and on to every place. The stones of the runs are laid on the first of them."""
    p, i, keep = h.own, h.isles['main'], h.keep
    x, z = FIRE
    ways = [[(0, GATE - 3), (0.3, -24), (0, -20)], [(0, -13.5), (0.2, -10), (0, z - 3)],
            [(x + 3.4 * math.cos(a / 8 * math.pi), z + 3.4 * math.sin(a / 8 * math.pi)) for a in range(17)],
            [(3, -4), (6.5, -8), (9.5, -11), (13, -12.5)],                     # to the yard, and through it to the ring
            [(4, -3), (8, -2.6), (13, -1)],                                    # to the stillroom, north of the pond
            [(3, 0), (5.6, 3), (7.4, 6.4), (12.5, 7.4)],                        # round the pond to the library
            [(0, 0), (0, 5.5)],                                                # to the steps of the tree
            [(-3, 0), (-6.4, 3.6), (-9.6, 7.4), (-11, 9.4)],                   # to the hall
            [(-4, -1.6), (-9, 1.2), (-14, 4.4)],                               # to the kitchen
            [(-4, -2.6), (-11, -1.9), (-19, -1.9), (-27, -1.9)],               # to the quay
            [(-3, -4.6), (-8, -6.4), (-14, -7.6)],                             # to the forge
            [(0, -22.5), (4, -23), (7.6, -24)], [(0, -22.5), (-4, -22.6), (-7, -22)],  # to the board, and to the table and the list
            [(5.8, 4.6), (7, 9), (6.9, 15), (7, 23)],                          # past the hill to the south shore
            [(-4, -23), (-9, -21.6), (-14.4, -26.4)]]                          # over the gate's ground to where the bell will tie up
    for k, w in enumerate(ways):
        trail(p, i, w, 1.5 if k < 2 else .9 if k == 2 else .75, 5 + k, TROD, VERGE, keep)


def ease(h):
    """Where a way goes up by one there is half a step, so that it is walked and not jumped."""
    i = h.isles['main']
    for (x, z) in sorted(h.keep):
        t = i.tops.get((x, z))
        if t is None or (x, z) in h.steps or not h.own.get((x, t, z), ('',))[0].startswith(('Soil_Path', 'Soil_Dirt', 'Rock_Stone_Cobble', 'Soil_Gravel')) or not h.own.free(x, t + 1, z):
            continue
        if any(i.tops.get((x + a, z + b)) == t + 1 and (x + a, z + b) in h.keep and h.own.free(x + a, t + 2, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            h.own.put(x, t + 1, z, 'Soil_Pathway_Half')


def great_lantern(p, x, y, z):
    """The light that is left on for whoever is out: three across, four high, in a frame of dark wood; (x, y, z) its lowest middle."""
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            edge = abs(a) + abs(b)
            p.put(x + a, y, z + b, 'Wood_Darkwood_Planks')
            p.put(x + a, y + 4, z + b, 'Wood_Darkwood_Planks')
            for k in (1, 2, 3):
                p.put(x + a, y + k, z + b, 'Wood_Darkwood_Beam' if edge == 2 else 'Rock_Crystal_Yellow_Block')
    for a, b, t in ((0, 1, SOUTH), (0, -1, NORTH), (1, 0, EAST), (-1, 0, WEST)):
        for k in (-1, 0, 1):
            p.put(x + (k if a == 0 else 2 * a), y + 4, z + (k if b == 0 else 2 * b), 'Wood_Darkwood_Roof', t)
    p.box(x - 1, y + 5, z - 1, x + 1, y + 5, z + 1, 'Wood_Darkwood_Planks_Half')
    p.put(x, y + 5, z, 'Wood_Darkwood_Planks')
    p.put(x, y - 1, z, 'Deco_Iron_Chain_Small')


def gate(h):
    """Two posts that never belonged together and a ship's mast across them, with a lantern as large as a room at its long end."""
    p, z, g = h.own, GATE, HIGH
    for x in range(-8, 9):                                                    # its floor
        for q in range(z - 2, z + 3):
            if abs(x) <= 3 or cell(33, x, q) < 0.9 - 0.10 * (abs(x) - 3) ** 1.4:
                h.soil(x, q, pick(['Rock_Stone_Brick_Smooth', 'Rock_Stone_Cobble', 'Rock_Stone_Brick_Mossy', 'Rock_Marble_Brick_Smooth'] if abs(x) <= 3 else ['Rock_Stone_Cobble', 'Rock_Stone_Cobble_Mossy', 'Soil_Gravel_Mossy'], cell(32, x, q)))
    old = lambda x, y, q: pick([('Rock_Stone_Brick_Mossy', 4), ('Rock_Stone_Brick', 5), ('Rock_Stone_Cobble_Mossy', 1)], cell(31, x, y, q))
    # the west post: green stone, old, its top broken off
    p.box(-8, g + 1, z - 1, -4, g + 1, z + 3 - 2, lambda x, y, q: 'Rock_Stone_Cobble_Mossy')
    p.box(-7, g + 1, z - 1, -5, g + 9, z + 1, old)
    for x, q in ((-7, z - 1), (-5, z - 1), (-7, z + 1), (-5, z + 1)):
        p.box(x, g + 2, q, x, g + 8, q, 'Rock_Stone_Brick_Pillar_Middle')
        p.put(x, g + 2, q, 'Rock_Stone_Brick_Pillar_Base')
    p.box(-7, g + 6, z - 1, -5, g + 6, z + 1, 'Rock_Stone_Brick_Ornate')
    p.put(-6, g + 10, z - 1, 'Rock_Stone_Brick_Mossy')
    p.put(-7, g + 10, z - 1, 'Rock_Stone_Brick_Mossy')
    p.put(-7, g + 11, z - 1, 'Rock_Stone_Brick')
    p.put(-7, g + 10, z + 1, 'Rock_Stone_Cobble_Mossy_Half')
    for x, y in ((-7, 5), (-7, 4), (-6, 4), (-7, 3), (-6, 7), (-5, 3)):
        p.put(x, g + y, z + 2, 'Plant_Vine_Wall', SOUTH)
    # the east post: marble, from somewhere better
    p.box(4, g + 1, z - 2, 8, g + 1, z + 2, 'Rock_Marble_Brick_Half')
    p.box(5, g + 1, z - 1, 7, g + 1, z + 1, 'Rock_Marble_Brick_Pillar_Base')
    p.box(5, g + 2, z - 1, 7, g + 8, z + 1, 'Rock_Marble_Brick_Pillar_Middle')
    p.box(5, g + 5, z - 1, 7, g + 5, z + 1, 'Rock_Marble_Brick_Ornate')
    p.box(5, g + 9, z - 1, 7, g + 9, z + 1, 'Rock_Marble_Brick_Ornate')
    p.box(4, g + 10, z - 2, 8, g + 10, z + 2, 'Rock_Marble_Brick_Smooth_Half')
    p.put(6, g + 11, z - 1, 'Furniture_Temple_Light_Brazier')
    # the mast: thick over the way, thin at its long end, tied down with rope
    for x in range(-14, 10):
        p.put(x, g + 10, z, 'Wood_Redwood_Trunk', 5)
    for x in range(-8, 4):
        if x > -5:
            p.put(x, g + 9, z, 'Wood_Redwood_Trunk', 5)
    for x in (-3, 3):
        for q in (z - 1, z + 1):
            p.put(x, g + 10, q, 'Deco_Rope')
            p.put(x, g + 9, q, 'Deco_Rope')
    # a roof for the middle only, from a third house
    for x in range(-4, 5):
        p.put(x, g + 11, z + 1, 'Wood_Hardwood_Roof', SOUTH)
        p.put(x, g + 11, z - 1, 'Wood_Hardwood_Roof', NORTH)
        p.put(x, g + 11, z, 'Wood_Hardwood_Planks')
        p.put(x, g + 12, z, 'Wood_Hardwood_Roof_Flat')
        if x < 4:
            p.put(x, g + 10, z + 2, 'Wood_Hardwood_Roof', SOUTH)
            p.put(x, g + 10, z - 2, 'Wood_Hardwood_Roof', NORTH)
    # what hangs from it: a lamp from every land there is
    for x, n, lamp in ((-3, 2, KWEEBEC), (-2, 0, LAMP), (0, 1, DESERT), (1, 3, LAMP), (3, 1, TEMPLE)):
        h.hang(lamp, x, g + 9, z, n)
    p.put(9, g + 9, z, 'Fragment_Rpg_Sign_Road', SOUTH)                      # and at its thin end the sign of the road, for whoever looks up from the fire
    # the great lantern
    great_lantern(p, -12, g + 2, z)
    for a, b in ((-1, 0), (1, 0)):
        p.put(-12 + a, g + 8, z + b, 'Deco_Rope')
        p.put(-12 + a, g + 9, z + b, 'Deco_Rope')
    p.put(-12, g + 8, z, 'Deco_Rope')
    p.put(-12, g + 9, z, 'Deco_Rope')
    # one leaf of a door that has lost its other
    h.on('Furniture_Human_Ruins_Door_Large', -4, z + 3, EAST)
    # what is left of three walls
    for x, q, n, t in ((-9, z + 1, 'Rock_Stone_Cobble_Wall', 0), (9, z, 'Rock_Marble_Brick_Wall', 0), (10, z, 'Rock_Marble_Brick_Wall', 0)):
        if (x, q) in h.isles['main'].tops:
            h.on(n, x, q, t)


def road(p):
    """The Last Mile beyond the gate: paving that hangs in the air, of four lands' stone, and comes apart in the haze."""
    lands = [(['Rock_Stone_Cobble', 'Rock_Stone_Cobble_Mossy', 'Rock_Stone_Brick_Mossy', 'Rock_Stone_Brick_Smooth'], 'Rock_Stone', 'Rock_Stone_Cobble_Wall', 'Deco_Lantern', 'Plant_Grass_Lush_Short'),
             (['Rock_Sandstone_Brick', 'Rock_Sandstone_Cobble', 'Rock_Sandstone_Brick_Smooth', 'Rock_Sandstone'], 'Rock_Sandstone', 'Rock_Sandstone_Brick_Wall', 'Furniture_Desert_Lantern', 'Plant_Grass_Arid_Short'),
             (['Rock_Shale_Brick', 'Soil_Snow_Brick', 'Rock_Shale_Cobble', 'Soil_Snow'], 'Rock_Shale', 'Rock_Shale_Brick_Wall', 'Furniture_Frozen_Castle_Lamp', 'Plant_Grass_Snowy_Short'),
             (['Rock_Volcanic_Cobble', 'Rock_Basalt_Brick', 'Rock_Volcanic_Brick', 'Soil_Ash'], 'Rock_Volcanic', 'Rock_Volcanic_Brick_Wall', 'Furniture_Village_Brazier', None)]
    way = []
    for k in range(0, 70):
        z = GATE - 4 - k
        x = 8 * math.sin(k / 13.0) * min(1, k / 12)
        y = HIGH + round(2.4 * math.sin(k / 10.0 + 3.4) * min(1, k / 14))
        top, under, post, lamp, tuft = lands[min(3, k // 16)]
        half = 2.4 if k < 26 else 1.8
        for a in range(-3, 4):
            q = round(x) + a
            if abs(q - x) > half:
                continue
            torn = 0.02 + max(0, k - 8) / 120 + (0.16 if abs(q - x) > 1.5 else 0)
            if cell(41, q, z) < torn and abs(q - x) > 0.9:
                continue
            p.put(q, y, z, pick(top, cell(42, q, z)))
            for d in range(1, 1 + round(3.6 * noise(43, q, z, 3) * (1 if abs(q - x) < 1.6 else .5))):
                p.put(q, y - d, z, under)
            if tuft and abs(q - x) > 1.4 and cell(44, q, z) < 0.22:
                p.put(q, y + 1, z, tuft)
        if k % 11 == 5 and k < 60:
            q = round(x) + (3 if k // 11 % 2 else -3)
            p.box(q, y - 1 - k % 2, z, q, y, z, under)
            p.put(q, y + 1, z, post)
            p.put(q, y + 2, z, lamp)
        way.append((round(x), y, z))
    return way


def fire(h):
    p, (x, z) = h.own, FIRE
    for a in range(-2, 3):
        for b in range(-2, 3):
            if a * a + b * b <= 5:
                h.soil(x + a, z + b, pick(['Rock_Stone_Cobble', 'Rock_Stone_Cobble_Mossy', 'Soil_Gravel_Mossy', 'Rock_Stone_Brick_Smooth'], cell(8, a, b)))
    h.on('Fragment_Rpg_Fire', x, z)
    for dx, dz, n in ((-1, -1, 'Rubble_Stone_Medium'), (1, -1, 'Rubble_Stone'), (-1, 1, 'Rubble_Stone'), (1, 1, 'Rubble_Stone_Medium')):
        h.on(n, x + dx, z + dz, (dx + dz) % 4)
    # everybody's own blanket, then what they lean on, no two of a kind
    for bx, bz, c in ((-4, -6, 'Red'), (-4, -3, 'Blue'), (3, -6, 'Green'), (3, -3, 'Yellow')):
        for a in (0, 1):
            for b in (0, 1):
                h.soil(bx + a, bz + b, 'Cloth_Block_Wool_%s' % c)
    h.on('Wood_Oak_Trunk', -5, -6, 4)
    h.on('Wood_Oak_Trunk', -5, -5, 4)
    h.on('Furniture_Castle_Bench', -5, -2, EAST)
    h.on('Furniture_Ancient_Chest_Large', 5, -5, WEST)
    h.on('Furniture_Tavern_Barrel', 5, -3)
    h.on('Furniture_Village_Crate', 5, -2)
    h.on('Furniture_Crude_Candle', 5, -2, up=1)
    h.on('Furniture_Lumberjack_Lantern', -5, -6, up=1)
    # and a throne nobody has asked about, with its back to the tree
    h.on('Furniture_Royal_Magic_Chair', 0, 1, NORTH)


def shelf(h):
    """Eleven places in two rows, and a lamp in the twelfth, under a sail: the front of the library, whatever stands behind it. It looks at whoever comes in."""
    p, (x0, z), g = h.own, SHELF, 1
    p.clear(x0 - 3, g + 1, z - 5, x0 + 8, g + 8, z + 2)
    for a in range(x0 - 2, x0 + 8):
        for b in range(z - 3, z + 2):
            if x0 - 2 < a < x0 + 7 or cell(12, a, b) < .5:
                h.soil(a, b, 'Wood_Hardwood_Planks')
    p.box(x0 - 1, g + 1, z + 1, x0 + 6, g + 5, z + 1, 'Wood_Darkwood_Planks')
    for y in (1, 3, 5):
        p.box(x0, g + y, z, x0 + 5, g + y, z, 'Wood_Goldenwood_Planks' if y != 5 else 'Wood_Goldenwood_Ornate')
    for x in (x0 - 1, x0 + 6):
        p.box(x, g + 1, z, x, g + 5, z, 'Wood_Goldenwood_Decorative')
    p.put(x0 + 3, g + 2, z, 'Deco_Lantern')
    for x, y, q in shelf_places():
        p.put(x, y, q, EMPTY, NORTH)
    # two posts in front, two behind, and the sail from the back wall down to them (home_base.library roofs it anew once it is built)
    for x in (x0 - 2, x0 + 7):
        p.post(x, g + 1, z - 3, 4, 'Wood_Darkwood_Beam')
        p.post(x, g + 1, z + 1, 5, 'Wood_Darkwood_Beam')


def corner(h):
    """By the fire: the mirror, a chest with cloaks and a hat somebody has left on a post; and on the throne's other side a drum."""
    x, z = MIRROR
    for a in range(x - 1, x + 3):
        for b in range(z - 2, z + 1):
            if (a, b) != (x + 2, z - 2):
                h.soil(a, b, 'Cloth_Block_Wool_Red' if a in (x, x + 1) and b == z - 1 else 'Wood_Hardwood_Planks')
    h.on('Fragment_Rpg_Mirror', x, z, NORTH)
    h.on('Furniture_Christmas_Chest_Small_Red', x + 1, z, NORTH)
    h.on('Deco_Kweebec_Plush', x + 1, z, NORTH, up=1)
    h.on('Fragment_Rpg_Drum', *DRUM)


def table(h):
    """Tally's table by the gate, where the pack for the next journey lies: four packs in a row, the map, an empty chair across from him, and behind him the lost property nobody has sorted."""
    x, z = TABLE
    for a in range(x - 3, x + 4):                                              # boards under it, so that one sees where to stop
        for b in range(z - 2, z + 3):
            if abs(a - x) < 3 or cell(36, a, b) < .5:
                h.soil(a, b, 'Wood_Hardwood_Planks' if cell(37, a, b) < .7 else 'Wood_Softwood_Planks')
    h.on('Furniture_Human_Ruins_Desk', x, z, NORTH)                            # two desks side by side: one long table along x
    h.on('Furniture_Human_Ruins_Desk', x + 2, z, NORTH)
    h.on('Deco_Map', x, z, NORTH, up=1)
    h.on('Furniture_Crude_Candle', x - 1 + 4, z, up=1)
    h.on('Deco_Scroll', x + 1, z, up=1)
    h.on('Deco_Mug', x + 2, z, up=1)
    h.on('Furniture_Tavern_Chair', x - 2, z, EAST)
    for a, b, n, r, up in ((-4, -1, 'Furniture_Ancient_Wardrobe', SOUTH, 0), (-3, 2, 'Deco_Moving_Box', 0, 0), (-3, 2, 'Deco_Bat_Plush', SOUTH, 1), (-2, -3, 'Deco_Moving_Box', 0, 0), (-1, -3, 'Furniture_Christmas_Chest_Small', SOUTH, 0),
                          (0, -3, 'Furniture_Tavern_Barrel', 0, 0), (-2, -3, 'Deco_Kweebec_Plush', SOUTH, 1), (1, -3, 'Deco_Book_Pile_Large', 0, 0), (-4, 1, 'Deco_Trash_Pile_Large', 0, 0), (-1, -3, 'Deco_Goblin_Plush', SOUTH, 1)):
        h.on(n, x + a, z + b, r, up)
    h.on('Deco_Bucket', x + 4, z + 2)


def board(h):
    """Barnaby's board on the gate's ground: what one can build next, chosen where one looks down on all of it. It faces the way; behind it his chopping block, round it
    what has been brought home: timber, stone, crystal (the heaps are home_base.heap)."""
    x, z = BOARD
    p, y = h.own, HIGH
    for a in range(x - 3, x + 4):
        for b in range(z - 4, z + 4):
            if (a, b) in h.isles['main'].tops and h.top(a, b) == HIGH and cell(38, a, b) < .9 - .3 * (abs(b - z) > 3):
                h.soil(a, b, pick(TROD + [('Soil_Gravel', 3)], cell(39, a, b)))
    # the board: three wide and two high, in a frame of trunks with a little roof of thatch
    for b in (z - 2, z + 2):
        p.post(x, y + 1, b, 4, 'Wood_Oak_Trunk')
        h.keep.add((x, b))
    p.box(x, y + 1, z - 1, x, y + 1, z + 1, 'Wood_Hardwood_Planks')
    p.box(x, y + 2, z - 1, x, y + 3, z + 1, 'Wood_Goldenwood_Planks')
    p.box(x, y + 4, z - 1, x, y + 4, z + 1, 'Wood_Hardwood_Planks')
    p.put(x - 1, y + 2, z, 'Fragment_Rpg_Board', WEST)
    for b in range(z - 3, z + 4):
        p.put(x - 1, y + 5, b, 'Wood_Softwood_Roof', WEST)
        p.put(x, y + 5, b, 'Wood_Hardwood_Planks')
        p.put(x + 1, y + 5, b, 'Wood_Softwood_Roof', EAST)
        p.put(x, y + 6, b, 'Wood_Softwood_Roof_Flat', EAST)
    for b in (z - 2, z + 2):
        h.hang(LAMP, x - 1, y + 5, b, 0)
    h.on('Bench_Builders', x + 2, z - 2, EAST)
    h.on('Bench_Lumbermill', x + 2, z + 1, EAST)
    for a in range(STORES[0] - 1, STORES[1] + 2):                              # where the stores lie, beside it: a floor of rough boards, seen from the steps
        for b in (z + 4, z + 5):
            if (a, b) in h.isles['main'].tops and h.top(a, b) == HIGH:
                h.soil(a, b, 'Wood_Softwood_Planks' if cell(46, a, b) < .7 else 'Wood_Hardwood_Planks')


def notice(h):
    """Amos's list: three things to do on the next journey, on a board beside the steps that looks at whoever comes in, with his stool under it."""
    x, z = LIST
    p, y = h.own, HIGH
    p.post(x, y + 1, z - 1, 3, 'Wood_Softwood_Beam')
    h.keep.add((x, z - 1))
    for b in range(z, z + 2):
        p.box(x, y + 1, b, x, y + 3, b, 'Wood_Softwood_Planks')
        h.keep |= {(x, b), (x + 1, b)}
    for b, up in ((z, 3), (z + 1, 3), (z, 2)):
        p.put(x + 1, y + up, b, 'Furniture_Village_Painting_1x1', EAST)
    for b in range(z - 1, z + 2):
        p.put(x, y + 4, b, 'Wood_Hardwood_Roof_Flat')
    h.on('Furniture_Tavern_Stool', x + 1, z + 1)
    h.on('Furniture_Tavern_Barrel', x, z - 2)
    h.on('Deco_Inkwell', x, z - 2, up=1)


TREES = ['Trees/Amber/Stage_00/Amber_Stage00_001', 'Trees/Amber/Stage_0/Amber_Stage0_001', 'Trees/Amber/Stage_1/Amber_Stage1_001', 'Trees/Amber/Stage_2/Amber_Stage2_001', 'Trees/Amber/Stage_3/Jungle1_Stage3_001']


def tree(h):
    x, z = TREE
    h.keep |= {(x + a, z + b) for a in range(-3, 4) for b in range(-3, 4)}
    h.bring('tree', TREES[0], x, h.top(x, z), z)
    for a, b, t in ((-2, 0, WEST), (2, 0, EAST), (0, 2, SOUTH), (-2, -1, WEST), (2, 1, EAST), (1, 2, SOUTH), (-2, 1, WEST), (2, -1, EAST), (-1, 2, SOUTH)):
        h.on('Wood_Softwood_Fence', x + a, z + b, t)
    h.on('Container_Bucket', x + 2, z - 2)
    h.on(CROOK, x - 3, z - 1, NORTH)


def quay(h):
    """Planks out over nothing, posts and a rope: something will be tied up here. And a bench to look at it coming from."""
    p, i = h.own, h.isles['main']
    x0, x1, z0, z1 = QUAY
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, z) in i.tops and i.edge(x, z) < 0.86 and x > x0 + 5:
                continue
            if (x, z) not in i.tops and cell(91, x, z) < 0.05 and x < x0 + 2 and z not in (-4, -3, -2):
                continue                                                       # a board is missing here and there
            p.put(x, 0, z, 'Wood_Softwood_Planks' if cell(92, x, z) < 0.8 else 'Wood_Hardwood_Planks')
            i.tops[(x, z)] = 0
            for y in (1, 2):
                if not p.free(x, y, z):
                    p.pop((x, y, z))
            h.keep.add((x, z))
    for z in (z0, -6, 0, z1):                                                  # what holds it up, and what one ties to
        p.box(x0, -5, z, x0, 2, z, 'Wood_Oak_Trunk')
        h.keep.add((x0, z))
    for z in (z0, z1):
        p.box(x0 + 3, -4, z, x0 + 3, -1, z, 'Wood_Oak_Trunk')
    for z in range(z0, z1 + 1):                                                # beams under its edge
        p.put(x0, -1, z, 'Wood_Oak_Trunk', 4)
    for k in range(2):
        p.put(x0 - 1 - k, 2, 0, 'Deco_Rope', 5)
    h.on('Furniture_Village_Bench', x1 - 1, z1 - 1, WEST)
    h.on('Deco_Lantern', x0, z0, up=2)
    h.on('Deco_Lantern', x0, z1, up=2)


def pond(h):
    """Still water between the fire and the stillroom, with lilies on it."""
    p, i = h.own, h.isles['main']
    cx, cz = POND
    low = 0
    for (x, z), t in list(i.tops.items()):
        d = math.hypot((x + .5 - cx) / 3.3, (z + .5 - cz) / 2.7) + (noise(95, x, z, 3) - 0.5) * 0.22
        if d < 1:
            for y in range(low + 1, t + 3):
                p.pop((x, y, z), None)
            p.put(x, low, z, 'water')
            p.put(x, low - 1, z, 'Soil_Gravel')
            p.put(x, low - 2, z, DIRT)
            i.tops[(x, z)] = low
            h.keep.add((x, z))
            h.wet.add((x, z))
            if d < 0.8 and cell(96, x, z) < 0.24:
                p.put(x, low + 1, z, 'Plant_Flower_Water_White' if cell(97, x, z) < .5 else 'Plant_Flower_Water_Duckweed')
        elif d < 1.38 and (x, z) not in h.keep:
            r = cell(98, x, z)
            if t == low and r < 0.62:
                h.on('Plant_Reeds_Marsh' if r < .2 else 'Plant_Flower_Orchid_Cyan' if r < .32 else 'Rubble_Stone_Mossy_Medium' if r < .44 else 'Plant_Fern' if r < .54 else 'Plant_Flower_Tall_Cyan', x, z)


def signs(h):
    """Kit's signposts, which point at each other, the road's first stone, and luggage somebody means to come back for."""
    h.on('Furniture_Lumberjack_Sign', 5, -32, EAST)
    h.on('Furniture_Lumberjack_Sign', 7, -32, WEST)
    h.on('Rock_Stone_Mossy', 4, -25)
    h.on('Rock_Stone_Brick_Pillar_Base', 4, -25, up=1)
    h.on('Furniture_Crude_Candle', 4, -25, up=2)
    h.on('Furniture_Kweebec_Chest_Small', 9, -31, SOUTH)
    h.on('Furniture_Desert_Chest_Small', 10, -31, SOUTH)
    h.on('Deco_Penguin_Plush', 10, -31, SOUTH, up=1)
    h.on('Halloween_Basket_Straw', 8, -32)
    balustrade(h)


def balustrade(h):
    """What one looks over, coming in: flags before the steps, a low wall along the edge of the gate's ground with a lantern on every other post, and down both sides of the
    steps boxes of flowers, each a step lower than the one before."""
    p, i = h.own, h.isles['main']
    for x in range(-5, 6):                                                     # flags where one stands to look: pale in the middle, mossy at the sides
        for z in range(-22, -19):
            r = cell(45, x, z)
            h.soil(x, z, 'Rock_Lime_Brick_Smooth' if (abs(x), z) in ((0, -21), (1, -20), (1, -22), (2, -21)) else 'Rock_Stone_Brick_Smooth' if r < .62 - .06 * abs(x) else 'Rock_Stone_Brick' if r < .8 else 'Rock_Stone_Cobble_Mossy')
    flowers = ['Plant_Flower_Bushy_White', 'Plant_Flower_Common_Orange', 'Plant_Flower_Bushy_Yellow', 'Plant_Flower_Common_Red2', 'Plant_Flower_Bushy_Blue']
    for s in (-1, 1):
        for x in range(4, 14):                                                 # the wall
            c = (s * x, -19)
            if c not in i.tops:
                break
            carve(h, *c, HIGH, 'Rock_Stone_Brick')
            h.keep.add(c)
            for q in (-20, -21):                                               # the gate's ground reaches up to it
                if i.tops.get((s * x, q), HIGH) != HIGH:
                    carve(h, s * x, q, HIGH, 'Soil_Grass_Full')
            if x % 3 == 1:
                p.put(c[0], HIGH + 1, c[1], 'Rock_Stone_Brick_Pillar_Base')
                p.put(c[0], HIGH + 2, c[1], 'Deco_Lantern' if x % 2 else 'Rock_Stone_Brick_Half')
            else:
                p.put(c[0], HIGH + 1, c[1], 'Rock_Stone_Brick_Wall', SOUTH)
        for k, (z, y) in enumerate(((-18, 3), (-17, 3), (-16, 2), (-15, 2), (-14, 1), (-13, 0))):       # the boxes beside the steps
            c = (s * 4, z)
            carve(h, *c, y, 'Rock_Stone_Cobble_Mossy' if k % 2 else 'Rock_Stone_Cobble')
            h.keep.add(c)
            if k % 2 == 0:
                p.put(c[0], y + 1, z, 'Furniture_Village_Planter')
                p.put(c[0], y + 2, z, flowers[(k // 2 + (s > 0) * 2) % 5])
            elif k == 5:
                p.put(c[0], y + 1, z, 'Rock_Stone_Cobble_Wall')
                p.put(c[0], y + 2, z, 'Deco_Lantern')
            else:
                p.put(c[0], y + 1, z, 'Plant_Fern')
        h.on('Fragment_Rpg_Camp_Banner', s * 6, -22, NORTH)


def lights(h):
    """Fireflies where it is quiet, and what glitters in the rock below."""
    p, i = h.own, h.isles['main']
    for x, z, up in ((-5, 14, 1), (6, 22, 2), (3, 20, 3), (-3, 23, 2), (9, 6, 1), (-21, 11, 1), (12, 0, 2), (-11, -21, 2)):
        if (x, z) in i.tops and p.free(x, i.tops[(x, z)] + 1 + up, z):
            p.put(x, i.tops[(x, z)] + 1 + up, z, 'Fragment_Rpg_Glow')
    for (x, y, z), (n, _) in list(p.items()):
        if n in ('Rock_Slate', 'Rock_Shale') and y < -5 and abs(x) < 24 and abs(z) < 26 and p.free(x, y - 1, z) and cell(99, x, y, z) < 0.006:
            p.put(x, y - 1, z, pick(['Rock_Crystal_Yellow_Large', 'Rock_Crystal_Yellow_Medium', 'Rock_Crystal_Cyan_Medium', 'Rock_Crystal_Blue_Large'], cell(100, x, z)), DOWN)


def crumbs(h):
    """Stones that broke off and stayed: they keep the island company."""
    p = h.own
    for x, y, z, r, s in ((20, -3, -31, 1.6, 111), (40, 2, -22, 1.2, 112), (39, -5, -3, 1.8, 113), (26, 3, 23, 1.2, 114), (-18, -6, 30, 1.7, 115), (-37, 9, -25, 1.1, 116), (-20, 6, -31, 1.2, 117), (4, -8, 33, 1.9, 118), (-31, -9, -16, 1.8, 119)):
        i = Isle(x, z, r, r, 3, s, flat=1, wild=.3)
        i.base = y
        i.build(p, GRASS, DIRT, STONE, DEEP, HANG)
        for (a, b), t in i.tops.items():
            if cell(s, a, b) < 0.5:
                p.put(a, t + 1, b, pick(['Plant_Grass_Lush_Short', 'Plant_Fern', 'Plant_Flower_Common_White2', 'Plant_Grass_Lush'], cell(s + 1, a, b)))


def far_things(h):
    """Bits of other places that hang off the edge and never come nearer: a door, a stair, a bed, a fir in the snow."""
    p = h.own
    def bit(x, y, z, r, seed, turf=GRASS, rock=STONE, deep=7):
        i = Isle(x, z, r, r, deep, seed, flat=1, wild=.25)
        i.base = y
        i.build(p, turf, DIRT if turf == GRASS else rock[0][0], rock, DEEP, HANG)
        return i
    sand = [('Rock_Sandstone', 3), ('Rock_Sandstone_Red', 1)]
    cold = [('Rock_Shale', 3), ('Rock_Slate', 1)]
    bit(-44, 9, -30, 3.2, 71)                                                  # a door, and nothing behind it
    for a in (-46, -42):
        p.box(a, 10, -30, a, 13, -30, 'Wood_Darkwood_Planks')
    p.box(-46, 13, -30, -42, 13, -30, 'Wood_Darkwood_Planks')
    p.box(-45, 10, -30, -43, 12, -30, 'Wood_Village_Wall_White_Full')
    p.box(-44, 10, -30, -44, 11, -30, 'Empty')
    p.put(-44, 10, -30, 'Furniture_Village_Door', SOUTH)
    p.put(-42, 10, -29, 'Deco_Lantern')
    bit(47, -9, -34, 4, 72, 'Soil_Snow', cold)                                 # a snowed-in fir
    h.bring('far fir', 'Trees/Fir_Snow/Stage_0/Trees_Fir_Stage_0_New_001', 47, -9, -34)
    bit(40, 6, 44, 3, 73, 'Soil_Sand', sand)                                   # a stair to nowhere
    for k in range(6):
        p.box(38 + k, 7 + k, 43, 38 + k, 7 + k, 45, 'Rock_Sandstone_Brick_Stairs', WEST)
        if k:
            p.box(38 + k, 6 + k, 43, 38 + k, 6 + k, 45, 'Rock_Sandstone_Brick')
    bit(-6, -14, 52, 3.6, 74)                                                  # a bed, made
    p.put(-6, -13, 52, 'Furniture_Village_Bed', NORTH)
    p.put(-4, -13, 51, 'Deco_Lantern')
    bit(58, 14, 6, 2.4, 76, 'Soil_Ash', [('Rock_Volcanic', 3), ('Rock_Basalt', 1)])
    p.put(58, 15, 6, 'Furniture_Village_Brazier')


def dress(h):
    p, i, keep = h.own, h.isles['main'], h.keep
    for x, z, r, high, s in ((-13, -21, 2.4, 2.6, 81), (12, -21, 2.0, 2.2, 82), (-6, 14, 1.6, 2.4, 83), (5, 19, 2.2, 2.6, 84), (-20, 11, 1.8, 1.8, 85), (20, 9, 2.0, 1.9, 86), (-3, 24, 1.8, 1.6, 87), (21, -21, 2.2, 2.0, 88), (4, 9, 1.4, 2.2, 89)):
        t = i.tops.get((x, z))
        if t is not None and (x, z) not in keep:
            boulder(p, x, t, z, r, high, s, [('Rock_Stone', 4), ('Rock_Stone_Mossy', 3)], 'Plant_Moss_Rug_Green', keep)
    for (x, z), t in i.tops.items():                                          # gold leaves under the tree
        d = math.hypot(x - TREE[0], z - TREE[1])
        if d < 6.5 and p.free(x, t + 1, z) and (x, z) not in h.steps and cell(62, x, z) < 0.5 - d / 15:
            p.put(x, t + 1, z, 'Plant_Petals_Yellow' if cell(63, x, z) < .7 else 'Plant_Petals_Orange')
    # low turf where one walks and looks; tall grass and flowers only along the rim, on the banks and behind the houses
    flat = lambda x, z: i.tops[(x, z)] in (0, 1) and -16 < z < 9 and abs(x) < 24 or x > 9 and z < -4 or abs(x) < 8 and -26 < z < -19
    rim = lambda x, z: i.edge(x, z) > 0.90 and not (x > 18 and z < 0)
    grow(p, i, 60, RIM, 0.85, rim, keep)
    grow(p, i, 61, LOW, 0.42, lambda x, z: flat(x, z) and not rim(x, z), keep)
    grow(p, i, 64, MEADOW, 0.95, lambda x, z: not flat(x, z) and not rim(x, z), keep)


SHELF = (10, 12)                              # the first place's column
TABLE, BOARD, LIST = (-9, -25), (10, -25), (-9, -21)     # Tally's table by the gate, Barnaby's board, Amos's list: all on the gate's ground
EDGE = (13, 24)                               # where Nell has sat on the edge
STORES = (8, 13)                              # from, to: what has been brought home lies beside the board, in two rows on this side of it
MIRROR = (4, 2)                               # by the fire, its face to the gate
DRUM = (-4, 1)
QUAY = (-34, -27, -12, 6)                     # x from, to, z from, to
EMPTY = 'Furniture_Village_Painting_1x1'      # what hangs in a place nothing has come home to yet


def stage1():
    h = Home()
    main_isle(h)
    paths(h)
    gate(h)
    h.road = road(h.own)
    fire(h)
    shelf(h)
    corner(h)
    table(h)
    board(h)
    notice(h)
    tree(h)
    quay(h)
    signs(h)
    pond(h)
    ring(h)
    for k in PLACES:                                                          # nothing grows where a place may stand
        for n in range(4):
            h.keep |= {(x, z) for x, y, z in built(k, n).p}
    ease(h)
    dress(h)
    crumbs(h)
    far_things(h)
    lights(h)
    y = HIGH + 1
    h.goals.update({'shelf': [12.5, 2, 9.5], 'tree': [-1.5, 6, 11.5], 'quay': [-29.5, 1, -2.5], 'pond': [6.5, 1, 1.5], 'bench': [-26.5, 1, 4.5], 'ring': [RING[0] + .5, 1, RING[1] + .5], 'south shore': [7.5, h.top(7, 22) + 1, 22.5]})
    h.who('Tally', TABLE[0] + 1.5, y, TABLE[1] - .6, (TABLE[0] + 1.5, 0), 'dice')
    h.who('Otto', 3.5, y, GATE + 1.6, (3.5, GATE - 13), 'guard', True)
    h.who('Barnaby', BOARD[0] + 3.5, y, BOARD[1] + 1.4, (BOARD[0] + 2, BOARD[1] + 1.4), 'chop', True)
    h.who('Amos', LIST[0] + 1.5, y, LIST[1] + 1.5, (LIST[0] + 9, LIST[1] + 1), 'perch')
    return h


def ring(h):
    """The round of sand for practice fights: level, with a low kerb of stone round it, a lamp at its four corners and nothing in it. The camera of a fight stands over
    its east side and looks at the band from there, with the whole green behind them (Battle.practice)."""
    p, i, (cx, cz) = h.own, h.isles['main'], RING
    for (x, z), t in list(i.tops.items()):
        d = math.hypot((x - cx) / 7.2, (z - cz) / 11.2)
        if d < 1.16:
            carve(h, x, z, 0, 'Rock_Stone_Cobble' if d > 1 else 'Soil_Sand' if cell(8, x, z) < .72 else 'Soil_Gravel_Sand')
            h.keep.add((x, z))
            if d > 1:
                p.put(x, 0, z, pick(['Rock_Stone_Cobble', 'Rock_Stone_Cobble_Mossy', 'Rock_Stone_Brick_Smooth'], cell(10, x, z)))


# ---------------------------------------------------------------- stage 2: the ship

SHIP = (-40, 0, -2)


def stage2():
    h = stage1()
    p, (x, y, z), x0 = h.own, SHIP, QUAY[0]
    h.moor('ship', ship(), x, y, z, (-27, -5, 7))
    for q in (z + 1, z + 2):                                                  # the gangway
        p.put(x0 - 1, 0, q, 'Wood_Softwood_Planks')
        p.put(x0 - 1, 1, q, 'Wood_Softwood_Stairs', EAST)
        p.put(x0, 0, q, 'Wood_Softwood_Planks')
    for b in (QUAY[2], QUAY[3]):                                              # she is tied up fore and aft
        p.put(x0 - 1, 2, b, 'Deco_Rope', LONG)
    grown(h, 1)
    h.goals.update({'cabin': [x + .5, y + 2, z + 11.5], 'hold': [x + .5, y - 3, z - 4.5], 'bow': [x + .5, y + 4, z - 14.5]})
    return h


def grown(h, n):
    """The tree, so many sizes on; the little fence it has outgrown is gone."""
    x, z = TREE
    h.bring('tree', TREES[n], x, h.top(x, z), z)
    g = h.top(x, z)
    for a in range(-2, 3):
        for b in range(-2, 3):
            if h.own.get((x + a, g + 1, z + b), ('',))[0] == 'Wood_Softwood_Fence' or abs(a) < 2 and abs(b) < 2:
                h.own.pop((x + a, g + 1, z + b), None)


def tread(h, pts, half, seed, of=TROD, edge=VERGE):
    """A way worn later on: what grew on it is gone."""
    was = set(h.keep)
    trail(h.own, h.isles['main'], pts, half, seed, of, edge, h.keep)
    for x, z in h.keep - was:
        y = h.top(x, z) + 1
        if h.own.get((x, y, z), ('',))[0].startswith(('Plant_', 'Rubble_')):
            h.own.pop((x, y, z))


# ---------------------------------------------------------------- stage 3: the lighthouse

LIGHT = (42, 1, 10)
CROSS = 3                                       # the rope bridge there lies along this row


def stage3():
    h = stage2()
    p, (x, y, z), i = h.own, LIGHT, h.isles['main']
    cells, h.panes, land = lighthouse()
    h.panes = [[(a + x, b + y, c + z) for a, b, c in column] for column in h.panes]
    h.moor('light', cells, x, y, z, (13, -3, 7))
    q0 = CROSS
    x0 = min(max(a for a, b in i.tops if b == q) for q in (q0, q0 + 1))        # from shore to shore
    x1 = max(min(a for a, b in land.tops if b == q - z) for q in (q0, q0 + 1)) + x
    tread(h, [(9.6, -7), (14, -6.2), (20, -5.6), (23.4, -1), (x0, q0 + .5)], .8, 21)
    for a in range(x0 - 1, x0 + 1):
        for q in (q0, q0 + 1):
            for b in (1, 2, 3):
                p.pop((a, i.tops[(a, q)] + b, q), None)
            carve(h, a, q, 1 if a == x0 else i.tops[(a, q)], PATH)
    bridge(p, x0 + 1, x1 - 1, q0, y)
    grown(h, 2)
    h.goals['lamp room'] = [x + .5, y + 23, z - 1.5]
    return h


# ---------------------------------------------------------------- stage 4: the street

def stage4():
    h = stage3()
    p, i = h.own, h.isles['main']
    cells, grounds = houses()
    h.moor('street', cells, 0, 0, 0, (-3, -4, 14))
    for x in ((-4, -3), (7, 8)):                                              # boards from the shore to the street, down as gently as they can
        z0 = min(max(b for a, b in i.tops if a == q) for q in x)
        high = max(i.tops[(q, z0)] for q in x)
        for q in x:
            for z in range(z0 - 1, z0 + 1):
                for b in range(1, 4):
                    p.pop((q, i.tops[(q, z)] + b, z), None)
            i.tops[(q, z0)] = high
            p.put(q, high, z0, PATH)
            for z in range(z0 + 1, STREET[0]):
                v = high * (1 - (z - z0) / (STREET[0] - z0))
                low = math.floor(v + .25)
                p.put(q, low + (1 if v - low >= .25 else 0), z, 'Wood_Softwood_Planks_Half' if v - low >= .25 else 'Wood_Softwood_Planks')
        for z in range(z0 + 2, STREET[0], 3):
            for q in (x[0] - 1, x[1] + 1):
                p.box(q, -2, z, q, high, z, 'Wood_Oak_Trunk')
    grown(h, 3)
    for name, (a, b) in (('house of sand', SAND), ('house of snow', SNOW), ('house of ash', ASH)):
        h.goals[name] = [a + (.5 if name != 'house of ash' else 1.5), 1, b - 2 + .5]
    h.goals['roof of the house of sand'] = [SAND[0] - 1.5, 5, SAND[1] - 1.5]
    return h


# ---------------------------------------------------------------- stage 5: the village

BELL = (-26, HIGH, -27)                         # beside the gate, on a level with it; its door looks to the east: it is the tower of home_bell turned round
STALL = (-9, -15)                               # Pockets' stall, on the lawn at the foot of the steps


def about(cells):
    """Cells turned half round their middle."""
    return Place({(-x, y, -z): (n, spun(r, 2)) for (x, y, z), (n, r) in cells.items()})


def stage5():
    h = stage4()
    p, (x, y, z), i = h.own, BELL, h.isles['main']
    cells, land, stand = tower()
    h.moor('bell', about(cells), x, y, z, (-12, -4, -6))
    # over to its rock
    x0 = max(min(a for a, b in i.tops if b == q) for q in (z, z + 1))
    x1 = x - min(a for a, b in land.tops if b in (-1, 0))
    for a in range(x1, x0 + 1):
        for q in (z, z + 1):
            p.put(a, y, q, 'Rock_Stone_Brick_Smooth' if cell(52, a, q) < .6 else 'Rock_Marble_Brick_Smooth')
            for b in (1, 2, 3):
                p.pop((a, y + b, q), None)
        for q in (z - 1, z + 2):
            p.put(a, y, q, 'Rock_Stone_Brick')
            p.put(a, y + 1, q, 'Rock_Stone_Brick_Wall', 0)
    # Pockets' stall and what she has not sold yet
    sx, sz = STALL
    h.bare(sx - 4, sz - 2, sx + 5, sz + 2, 1, 6)
    put = lambda a, b, c, n, t=0: p.put(a, b, c, n, t)
    stall(put, sx, sz, 0, SOUTH, 'Red', ['Food_Pie_Apple', 'Deco_Potion', 'Deco_Scroll'])
    for a, b, n, up in ((sx + 4, sz, 'Furniture_Tavern_Barrel', 0), (sx + 4, sz - 1, 'Halloween_Basket_Pumpkin', 0), (sx - 3, sz - 1, 'Furniture_Village_Crate', 0), (sx - 3, sz - 1, 'Deco_Halloween_Pumpkin_Lamp_Orange', 1), (sx - 3, sz, 'Furniture_Village_Crate', 0)):
        h.on(n, a, b, 0, up)
    p.pop((TREE[0] - 3, h.top(TREE[0] - 3, TREE[1] - 1) + 1, TREE[1] - 1), None)      # the old lamp stood where the hollow is now
    # the tree over all of it: its roots have taken the hill, the way up goes through them, and there is room in it
    tx, tz = TREE
    h.bare(tx - 5, tz - 4, tx + 6, tz + 4, 6, 12)
    h.bring('tree', TREES[4], tx - 3, 2, tz, 2)
    for a, b in h.steps:
        if b > 0:
            for q in range(i.tops[(a, b)] + 2, i.tops[(a, b)] + 6):
                if p.free(a, q, b):
                    p.put(a, q, b, 'Empty')
    for a in range(tx - 3, tx + 3):
        for b in range(tz - 5, tz + 2):
            for q in range(6, 10):
                if b < tz - 3 and abs(a) > 2:
                    continue
                if (a in (tx - 3, tx + 2)) + (b == tz + 1) + (q == 9) < 2:
                    p.put(a, q, b, 'Empty')
            p.put(a, 5, b, 'Wood_Hardwood_Planks' if b >= tz - 3 else 'Rock_Stone_Cobble')
    p.put(tx + 1, 6, tz, 'Furniture_Kweebec_Lantern')
    p.put(tx, 6, tz + 1, 'Furniture_Village_Bench', NORTH)
    p.put(tx - 3, 6, tz, 'Deco_Book_Pile_Small')
    # lamps from the gate to the tree, from the mast to the tree
    festoon(p, (1, HIGH + 9, GATE + 3), (1, 14, 10), [LAMP, KWEEBEC, DESERT], 4, 5)
    h.goals['hollow in the tree'] = [.5, 6, 13.5]
    h.goals['market'] = [sx + .5, 1, sz + 3.5]
    h.goals['bell'] = [x + 5.5, y + 1, z + .5]
    return h


STAGES = [stage1, stage2, stage3, stage4, stage5]


def homes():
    return [s() for s in STAGES]


# what a stage is called, what a player is told of it, and how many steps lead to it (a lost run is one, a won run two)
NAMES = [('gate', 'The gate and the fire', 'A gate, a fire, and a shelf with nothing on it yet.', 0),
         ('ship', 'The ship', 'A lost ship has tied up at the quay. There are bunks for everybody.', 2),
         ('light', 'The lighthouse', 'A lighthouse has come in on its own rock. Somebody has lit it.', 5),
         ('street', 'The street', 'Three houses have come in, each on the ground it stood on.', 10),
         ('village', 'The village', 'A bell tower has come in. Now there is a bell to come home to.', 16)]

# where one comes in and looks; the gate's middle; both as x, y, z, and the column looked at
SPOTS = {'arrive': [0.5, HIGH + 1, -21.4, 0.5, 4], 'gate': [0.5, HIGH + 1, GATE + 0.5, 0.5, GATE - 20], 'fire': [FIRE[0] + 0.5, 1, FIRE[1] + 0.5, 0.5, 0],
         # who stands at the shelf when something has just come home: whose it is, and Tally
         'shelf:owner': [SHELF[0] + 1.4, 2, SHELF[1] - 1.7, SHELF[0] + 1.4, SHELF[1] + 1], 'shelf:keeper': [SHELF[0] + 3.1, 2, SHELF[1] - 2.0, SHELF[0] + 1.4, SHELF[1] - 1.7],
         # where one looks coming in while something new is put up
         'arrive:2': [-1.5, HIGH + 1, -21.4, SHIP[0], 0], 'arrive:3': [1.5, HIGH + 1, -21.4, LIGHT[0], LIGHT[2]], 'arrive:4': [0.5, HIGH + 1, -21.4, 3, 36], 'arrive:5': [-1.5, HIGH + 1, -21.4, BELL[0], BELL[2]],
         # where a word hangs for whoever comes near
         'sign:gate': [0.5, HIGH + 3.4, GATE + 0.5, 0.5, 0], 'sign:shelf': [SHELF[0] + 3.0, 7.2, SHELF[1] - 1.0, SHELF[0] + 3, -4], 'sign:quay': [QUAY[0] + .5, 2.8, -2.5, -40, -2.5],
         # the ring: its middle, and which way the band looks in a fight (north: the fight's camera then stands over the edge in the east, with the green behind them)
         'ring': [RING[0] + .5, 1, RING[1] + .5, RING[0] + .5, RING[1] - 20]}

# What has a page beside the eight places (home/Base.java's STATIONS): its name, the thing one touches (its middle), where one stands for it and what one looks at from
# there, from which stage on it is there, and how much higher than over a place's thing the gold arrow hangs.
STATIONS = {
    'board': dict(name="Barnaby's board", touch=[BOARD[0] - .4, HIGH + 3.0, BOARD[1] + .5], stand=[BOARD[0] - 2.4, HIGH + 1, BOARD[1] + .5], since=1, up=.4),
    'table': dict(name='Your pack', touch=[TABLE[0] + 1.0, HIGH + 2.0, TABLE[1] + .5], stand=[TABLE[0] + 1.0, HIGH + 1, TABLE[1] + 2.6], since=1, up=0),
    'list': dict(name="Amos's list", touch=[LIST[0] + 1.1, HIGH + 3.2, LIST[1] + 1.0], stand=[LIST[0] + 3.3, HIGH + 1, LIST[1] + .6], since=1, up=.1),
    'mirror': dict(name='The mirror', touch=[MIRROR[0] + .5, 2.0, MIRROR[1] + .4], stand=[MIRROR[0] + .5, 1, MIRROR[1] - 1.6], since=1, up=.4),
    'stall': dict(name="Pockets' stall", touch=[STALL[0] + .5, 2.0, STALL[1] + .5], stand=[STALL[0] + .5, 1, STALL[1] + 2.6], since=5, up=.9)}

# What somebody does, by name: the clips, one after another (a hero's own by its role in heroes.json, or Set:Clip of an item's set: Rpg_Base is tools/base_clips.py's), what is
# in their hand meanwhile ('own': what they always carry; '': nothing), and what is heard of it: a sound, how long after the clip's start, and every how many ms again.
OWN = 'own'
DOES = {
    'hammer': (['Rpg_Base:Hammer'], 'Rpg_Folk_Hammer', ['SFX_Rpg_Anvil', 470, 1500]), 'whet': (['Rpg_Base:Whet'], OWN), 'read': (['Rpg_Base:Read'], 'Rpg_Base_Book'), 'page': (['Rpg_Base:Read'], 'Rpg_Base_Book'),
    'stir': (['Rpg_Base:Stir'], 'Rpg_Base_Ladle'), 'brew': (['Rpg_Base:Brew'], 'Rpg_Base_Flask'), 'pick': (['Rpg_Base:Kneel', 'watch'], ''), 'drill': (['Rpg_Base:Drill', 'watch'], OWN), 'hit': (['Rpg_Base:Drill'], OWN, ['SFX_Rpg_Hit_Chop_Light', 1880, 4600]),
    'shoot': (['Rpg_Base:Throw', 'watch'], ''), 'guard': (['watch', 'idle'], OWN), 'steer': (['Rpg_Base:Steer'], ''), 'point': (['Rpg_Base:Point', 'watch'], ''), 'chart': (['Rpg_Base:Chart'], ''), 'gaze': (['Rpg_Base:Point', 'watch', 'watch'], ''),
    'eat': (['Rpg_Base:Eat'], 'Rpg_Base_Bread'), 'perch': (['Rpg_Base:Perch'], ''), 'sit': (['sit'], ''), 'sleep': (['Rpg_Base:Doze'], ''), 'lean': (['Rpg_Base:Wall'], ''), 'fish': (['Rpg_Base:Fish'], 'Rpg_Base_Rod'),
    'drum': (['Rpg_Base:Drum', 'Rpg_Base:Drum', 'watch'], ''), 'look': (['watch', 'Rpg_Folk:Nod', 'watch'], ''), 'dice': (['talk', 'watch'], ''), 'chop': (['Rpg_Folk:Pick', 'Rpg_Folk:Pick', 'watch'], OWN, ['SFX_Rpg_Hit_Chop_Heavy', 470, 1900]),
    'watch': (['watch'], OWN), 'shout': (['victory', 'talk', 'watch'], OWN), 'talk': (['talk', 'watch'], '')}

# Where one is at something of the island's own when there is nothing else to do: feet, what one looks at, what one does there, from which stage on.
ABOUT = [[-27.5, 1, 5.5, -60, 5.5, 'perch', 1], [.5, 1, 1.5, .5, -20, 'perch', 1], [4.5, 1, 22.5, 4.5, 40, 'sleep', 1], [-6.5, HIGH + 1, -19.5, -5, 0, 'lean', 1], [6.5, 1, 2.2, 10.5, 2.6, 'fish', 1],
         [-32.4, 1, -9.5, -60, -9.5, 'gaze', 1], [-3.5, 1, .2, -3.5, 1.5, 'drum', 1], [.5, 6, 11.3, .5, -20, 'gaze', 1]]

# What somebody says to whoever walks up to them, in turn; "won|", "lost|", "grown|", "first|" before a line: once, when that has just happened
# (a run was won or lost, something large has moored, nobody has walked yet); "asked|", "stays|": when one asks them along on the next
# journey, and when they are not to come after all or have no seat in a band of four with the player for its mage. 60 letters at most, as a talk's line (docs/design/voice.md).
SAYS = {
    'Tally': ["stays|I can't. I'm the one you're playing against.",
             "first|There you are. Go through the gate when you're ready.", 'won|A white stone. I keep a box of those. Small box.', 'lost|A dark stone. Most of any road is dark stones.', 'grown|Somebody lost that once. It found its own way here.',
              'There you are. Somebody has to be here when you get back.', 'I played both sides while you were out. I lost.', 'The road goes out through there. It comes back, too.'],
    'Otto': ["asked|I'll bring the door.", 'stays|Somebody has to mind the gate. Good.',
             'first|You came in by the gate. Good. People should.', 'won|You walked in standing up. I noticed.', "lost|You went out by the gate and came back by it. That'll do.", 'grown|It came in from the dark. It had an honest look.',
             'Nothing came through while you were gone.', 'I like this gate. I brought my own door.', "Go on. I'll keep an eye on it."],
    'Cobb': ['asked|Somebody has to carry the bandages.', 'stays|Come back with all your fingers.',
             "won|Not a scratch? Show me. ...That's a scratch.", "lost|Sit. Where does it hurt? 'Everywhere' isn't an answer.", 'grown|Bigger. Good. More floor to keep clean.',
             "It's been about to boil since noon.", "Sit. Not on that one, that one's mine.", "You're bleeding on my floor. It's grass. It was clean."],
    'Barnaby': ['asked|With the greatest pleasure.', 'stays|Not at all. Do have a lovely time.',
             "won|Very well done! I'd have cheered. I said 'how nice'.", 'lost|It was a splendid try. I told the log all about it.', "grown|Do wipe your feet when you go in. It was somebody's.",
                'I do beg its pardon, but we need the wood.', 'Would you stand back a little? Thank you so much.', "That's enough for a year. I say sorry and start again."],
    'Quince': ["stays|You be the mage this time. I've got a page to finish.",
             "won|A win! I'll write it all down. It starts... it starts well.", 'lost|Good story, up to there. The best ones stop too soon.', "grown|I looked up and there it was! I'd been after a word.",
               'Ah! I was just about to say. It was about... no.', 'This page starts very well. Same page as yesterday.', "Eleven places. One's for the end of this sentence."],
    'Kit': ["stays|No room for a scout? I'll get there first, then!",
             "won|Straight there, straight back! Don't look at the map!", "lost|That wasn't the end! That was a wrong turn! I know them!", 'grown|I waved it in! It came from the other side! But it CAME!',
            'One sign says left! One says right! Both feel good!', "She steers fine! She's tied up, that's all!", "Next stop's over there! Or there! Give me a minute!"],
    'Hester': ['asked|I was going anyway.', 'stays|I disagree. But fine.',
             'won|I said it could be done. Nobody argued. It was awful.', "lost|That doesn't count as losing. I've got four reasons.",
               "Sit there if you like. My sister isn't using it.", "I had the better argument. I've got it written down.", "She'll come. She never could leave a thing unsaid."],
    'Yarrow': ["stays|You be the mage. I'll keep the light on.",
             'won|I saw your lights from far off. In a straight line. New.', 'lost|I saw you go down. Then I saw you get up. Go to bed.',
               'I was up anyway.', "It went out once. I'd shut my eyes. Never again.", 'You can see everything from here. Mostly the dark.'],
    'Amos': ["stays|I'll count you out. And I'll count you in.",
             "won|One more white stone. I've got the number, if you want it.", "lost|Four went out. Four came back. That's the count.",
             "My brother's ship's late. Not very late.", "I count the days on a stick. I'm on the second stick.", "Sit. It's a good place for it."],
    'Nell': ['asked|Me? In front? ...All right.', 'stays|Oh. Good. I mean: are you sure?',
             "won|You won? Was it awful? I'd have had my eyes shut.", "lost|I ran from one, once. You didn't. I saw that.",
             'This is the middle. I measured it.', "I can see all the edges from here. That's close enough.", "If something comes, I'm in front. Just not near the drop."],
    'Linnet': ['asked|Yes. [underlines it twice]', 'stays|[draws a very small ship, leaving]',
             'won|[rings it three times]', 'lost|I rang. You came.', 'I ring it for you.', '[draws a bell with ears]', 'It hums. Not me. Yet.'],
}



def stones(home):
    """Where the stones of the runs go: from the fire up the steps to the gate, side by side, then out along the road. x, y, z, and 1 where it is a step."""
    i, (x, z) = home.isles['main'], FIRE
    out, seen = [], set()
    def lay(a, y, b, step=0):
        if (a, b) not in seen:
            seen.add((a, b))
            out.append([a, y, b, step])
    for lane in (0, 1, -1):
        for q in range(z - 3, GATE - 3, -1):
            step = q in STEPS
            lay(lane, STEPS[q] if step else i.tops[(lane, q)], q, int(step))
    for a, y, b in home.road[:40]:
        lay(a, y, b)
    return out


# the fire's seats, for whoever walked last: the front two to the west, the back two to the east; and who sits there before anybody has walked
SEATS = [[-2.7, 1, -5.0, 0.5, -2.5], [-2.7, 1, -2.0, 0.5, -2.5], [3.7, 1, -5.0, 0.5, -2.5], [3.7, 1, -2.0, 0.5, -2.5]]
BAND = ['Otto', 'Barnaby', 'Quince', 'Cobb']

# what stands on the shelf once somebody's thing has come home, in the order of its places: blocks of ours, each as the story has it (design/render/lost3.py)
THINGS = {who: ('Fragment_Rpg_Lost_' + who, NORTH) for who in ('Otto', 'Cobb', 'Barnaby', 'Quince', 'Kit', 'Hester', 'Yarrow', 'Amos', 'Nell', 'Linnet', 'Tally')}


def found(hs):
    """What is different at somebody's place once their lost thing stands on the shelf: from which stage on, blocks, where they are and what
    they do then (left out: as before), what they say from then on, and the name over them. The scene in which they get it back is the story's
    own (design/story/scenes.txt, found_<name>); it is played at the shelf."""
    out = {}

    def of(who, stage, says, put=(), on=(), **more):
        h = hs[stage - 1]
        cells = [[x, y, z, n, r] for x, y, z, n, r in put] + [[x, h.top(x, z) + 1 + up, z, n, r] for n, x, z, r, up in on]
        out[who] = dict({'from': stage, 'cells': cells, 'lines': says}, **more)
    sx, sy, sz = SHIP
    lx, ly, lz = LIGHT
    # Otto: the flagstone he stood on for fifteen years, under his feet
    of('Otto', 1, ["Here. Feet and all.", "I know where I am now. Saves a lot of time.", "I'm right here. You'll find me."],
       put=[(3, HIGH, GATE + 1, 'Rock_Stone_Brick_Ornate', 0)])
    # Cobb: he has patience now
    of('Cobb', 1, ["It boils when it boils. Sit with me.", "No hurry. Where does it hurt? Start anywhere.", "Somebody asked if I'm ill. I'm only being nice."],      # a seat for whoever has time
       on=[('Furniture_Village_Crate', -10, -11, 0, 0), ('Deco_Mug', -10, -11, 0, 1), ('Furniture_Tavern_Stool', -11, -11, 0, 0), ('Furniture_Tavern_Stool', -9, -11, 0, 0)])
    # Barnaby: twice the wood, and not one apology
    x, z = BOARD
    wood = [('Wood_Oak_Trunk', x + a, z - 3 + k, 5, 0) for a in (-5, -4) for k in range(3)] + [('Wood_Birch_Trunk', x + a, z - 3 + k, 5, 1) for a in (-5, -4) for k in range(2)]
    of('Barnaby', 1, ["BLAST this log! ...Oh, that's lovely.", "I shouted at a bucket today. It was wonderful.", "I keep the lid on it. Listen to it rattle, though."],
       on=wood, does='shout')
    # Quince: page two, and what comes after it
    x, z = SHELF
    of('Quince', 1, ["Page two! Nobody's ever seen page two!", "Marta said she'd wait till I finished. I've finished.", "I know how it ends now. I'm just enjoying the middle."],
       put=[(x - 1, 2, z - 2, 'Deco_Scroll', 0), (x, 2, z - 3, 'Deco_Scroll', 1), (x + 4, 2, z - 3, 'Deco_Scroll', 3)])
    # Kit: the signs agree
    of('Kit', 1, ["Both signs say the same now! I checked by ARRIVING!", "It points here! Wherever I go, it points here!", "Best wrong way I ever went! It went HOME!"],
       on=[('Furniture_Lumberjack_Sign', 7, -32, EAST, 0)])
    # Hester: something lies on the other side of the table
    of('Hester', 2, ["I sent it. One word. Nine years late.", "Keep that chair free. She might come.", "You were about to say something. ...No? Good."],
       put=[(sx + 3, sy + 3, sz + 6, 'Deco_Scroll', 2)])
    # Yarrow: she has slept, in a bed, and the lamp turns without her
    of('Yarrow', 3, ["I slept. All night. I dreamt of a river.", "The lamp turns by itself. It always did.", "Good morning. I get to say that now."],
       put=[(lx + 2, ly + 23, lz + 2, 'Furniture_Crude_Bed', NORTH), (lx + 1, ly + 23, lz + 2, 'Furniture_Crude_Candle', 0)])
    # Amos: a second seat at the end of the jetty, and a light for a ship to find
    of('Amos', 3, ["He's due tomorrow. One thousand and ninety-five.", "Two stools. One's his.", "It's always been tomorrow. That's all right."],
       put=[(lx + 2, ly + 2, lz + 15, 'Deco_Lantern', 0), (lx - 1, ly + 1, lz + 16, 'Furniture_Tavern_Stool', 0), (lx + 1, ly + 1, lz + 16, 'Furniture_Tavern_Stool', 0)])
    # Nell: she has sat on the edge
    of('Nell', 1, ["You've got the tin? Good. Keep it.", "I'm sitting on the edge. I'm scared. It's nice.", "It goes all the way down. I LOOKED."],                  # a cushion and a lantern at the very edge
       on=[('Deco_Lantern', *EDGE, 0, 0), ('Furniture_Village_Stool', EDGE[0] - 1, EDGE[1], 0, 0)])
    # Linnet: the slate lies on the floor
    bx, bz = BELL[0], BELL[2]
    of('Linnet', 5, ["Hello.", "I can't stop saying it. Hello.", "There's a second verse. Stay till it's dark."],
       put=[(bx + 1, BELL[1] + FLOOR + 1, bz - 2, 'Rock_Slate_Brick_Half', 0)])
    # Tally: his plate says so
    of('Tally', 1, ["Ned. You'd think there'd be more of it.", "You can still say Tally. I answer to both.", "The shelf's full. I never thought I'd run out of shelf."], plate='Ned')
    return out


def shelf_places():
    """The eleven places: the upper row, then the lower one round its lamp."""
    x0, z = SHELF
    return [[x0 + k, 5, z] for k in range(6)] + [[x0 + k, 3, z] for k in range(6) if k != 3]


def whole(hs, n):
    """Stage n with everything found that can be by then, for whoever looks at it or checks it."""
    h = hs[n - 1]
    for who, f in found(hs).items():
        if n < f['from']:
            continue
        for x, y, z, name, r in f['cells']:
            h.own[(x, y, z)] = (name, r)
        for q in h.people:
            if q['who'] == who:
                q.update({k: f[k] for k in ('at', 'looks', 'does') if k in f})
    return h


def places(palette_of):
    """The base for whoever reads it: every place with its levels, what else has a page, and the heaps of what was brought home; and their cells, by a key."""
    out, cells, seen = {}, {}, {}
    near = lambda v: [round(k, 2) + 0.0 for k in v]
    for key, q in PLACES.items():
        levels = []
        for n in range(4):
            b = built(key, n)
            mine = palette_of(b.p)
            word = '%s:%d' % (key, n)
            same = next((w for w, c in seen.get(key, {}).items() if c == mine), None)       # (a level not drawn yet stands as the one below it)
            if same is None:
                cells[word] = mine
                seen.setdefault(key, {})[word] = mine
            levels.append({'cells': same or word, 'touch': near(b.touch), 'arrow': near([b.touch[0], b.touch[1] + 1.75 + b.up, b.touch[2]]), 'stand': near(b.stand),
                           'works': [near(w[:5]) + [w[5]] for w in b.works], 'used': [near(w[1:6]) + [w[0]] for w in b.used],
                           'shows': {k: near(v) for k, v in b.shows.items()}, 'goals': {k: near(v) for k, v in b.goals.items()}})
        out[key] = {'name': q['name'], 'keeper': q['keeper'], 'since': q['since'], 'least': q['least'], 'levels': levels}
    stations = {k: {'name': s['name'], 'since': s['since'], 'touch': near(s['touch']), 'arrow': near([s['touch'][0], s['touch'][1] + 1.55 + s['up'], s['touch'][2]]),
                    'stand': near(s['stand'] + [s['touch'][0], s['touch'][2]])} for k, s in STATIONS.items()}
    stores = {}
    for kind in home_base.STORES:
        for n in range(1, len(home_base.HEAPS) + 1):
            cells['%s:%d' % (kind, n)] = palette_of(home_base.heap(kind, n))
        stores[kind] = list(home_base.HEAPS)
    return {'places': out, 'stations': stations, 'stores': stores}, cells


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
            t = dict(t)
            if 'cells' in t:
                moving[t['key']] = palette_of(t['cells'])
                t['cells'] = t['key']
            same = [q for q in pieces if q['to'] == n - 1 and all(q.get(k) == t.get(k) for k in ('key', 'prefab', 'cells', 'at', 'turn', 'leave'))]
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
    for key, q in PLACES.items():                                             # whoever keeps a place is there from the day its plot is (HomePlan.people puts them where its level has them)
        if all(o['who'] != q['keeper'] for o in people):
            x, y, z, lx, lz, does = built(key, q['least']).works[0]
            people.append({'who': q['keeper'], 'at': [round(v, 2) for v in (x, y, z)], 'looks': [round(lx, 2), round(lz, 2)], 'does': does, 'arms': False, 'from': q['since'], 'to': len(hs), 'lines': SAYS.get(q['keeper'], [])})
    plan = {'about': 'Home, the Near End, as tools/home.py writes it: change that and run it again. y 0 is the ground, x grows east, z south.',
            'stages': [dict(key=k, name=a, line=b, steps=s) for k, a, b, s in NAMES[:len(hs)]],
            'spots': SPOTS, 'seats': SEATS, 'band': BAND, 'things': {k: list(v) for k, v in THINGS.items()}, 'path': stones(hs[-1]), 'shelf': shelf_places(), 'pieces': pieces, 'people': people}
    plan['goals'] = {k: v + [min(n for n, h in enumerate(hs, 1) if k in h.goals)] for k, v in hs[-1].goals.items()}
    plan['found'] = found(hs)
    more, theirs = places(palette_of)
    plan.update(more)
    plan['about_the_place'] = ABOUT
    plan['does'] = {k: dict({'clips': v[0], 'holds': v[1]}, **({'heard': v[2]} if len(v) > 2 else {})) for k, v in DOES.items()}
    lamp = next((h for h in hs if hasattr(h, 'panes')), None)
    if lamp:                                                              # the light that turns: its columns in their order, two of them open at a time
        plan['lamp'] = {'from': hs.index(lamp) + 1, 'lit': LIT, 'dark': DARK, 'round': [[list(c) for c in column] for column in lamp.panes]}
    return plan, {'about': 'Written by tools/home.py. A stage holds only what differs from the one before; runs are x, y, z, how many along x, which of the palette.', 'stages': cells, 'pieces': moving, 'places': theirs}


def text(d):
    """JSON that a person can still find their way in: one line an entry."""
    def one(v):
        return json.dumps(v, ensure_ascii=False, separators=(', ', ': '))
    out = []
    for k, v in d.items():
        if k in ('places', 'found', 'stations', 'does') and isinstance(v, dict):               # a line for each of them
            out.append('%s: {\n    %s\n  }' % (one(k), ',\n    '.join('%s: %s' % (one(a), json.dumps(b, ensure_ascii=False, separators=(',', ':') if 'runs' in b else (', ', ': '))) for a, b in v.items())))
        elif isinstance(v, list) and v and isinstance(v[0], dict):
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
