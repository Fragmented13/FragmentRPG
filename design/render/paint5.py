"""The creatures' and the allies' moves that showed the Mage's staff or another idea's picture (Dec 17, night K4).

An enemy's shown move (its plate and its card) and an ally's cell on the bar read a move's picture by look.json kit.moves
and kit.unitMoves, and fell back to Skill_Strike, the Mage's staff, for any move with none. These are the moves a player
reads to decide: the two boss blows the party answers (the Aberrant Brute's Burst, the Trork Chieftain's Earthsplitter),
the witch's Hex and her told Chant, the Owl's Strike and Gust, the Ghoul's Rend (it showed the Bite beside its Bite) and
the Wolf's Pounce (it showed the claw: a Pounce lands in the back rank, and the claw said nothing of that).

The same brush and sizes as paint3.py and paint4.py (brush3: cut shapes, a relief lit from the upper left, rim bands,
seven-stop ramps, a hewn slab for a ground, an uneven dark edge, glow and bloom; painted at 512 px, cut to 72 for a
cell and 144 for its @2x). The set has no ground kept for an enemy's blow (Bite is blood, Roar amber, the claw dark
red, the axe earth, Shot green), so none is invented here: each picture takes its own idea's hue. Our own drawings.

python3 paint5.py [name ...]     (out/p3/painted5.png: each at 192, 128 and 72 px)
paint3.ICONS takes every name here (kit3.py reads them through hud3.icon).
"""
import math
import os
import sys
import numpy as np
import brush3 as B
from brush3 import N
import paint3 as P
import paint4 as Q
from paint3 import FIRE, ICE, STEEL, GOLD, BLOOD, BONE, WOOD, FUR, STONE, RIP, PALE, AMBER, LEATHER
from paint4 import ground, dots, chips, burst, tube, sound_arcs, EARTH, LILAC, SLATE

# ramps of this file's own
BILE = [(14, 18, 2), (44, 56, 6), (92, 112, 14), (150, 170, 28), (200, 216, 60), (232, 244, 132), (252, 255, 222)]
FLESH = [(36, 10, 26), (82, 30, 50), (132, 60, 72), (176, 98, 96), (210, 140, 124), (236, 186, 164), (252, 230, 214)]
MAGMA = [(40, 4, 6), (110, 14, 8), (190, 42, 8), (240, 104, 16), (255, 170, 40), (255, 226, 120), (255, 252, 226)]
HEXFIRE = [(4, 20, 14), (8, 58, 34), (20, 110, 58), (52, 176, 84), (120, 232, 124), (196, 255, 186), (244, 255, 240)]
BURLAP = [(30, 18, 12), (66, 42, 24), (110, 76, 44), (152, 114, 70), (190, 152, 100), (222, 192, 140), (246, 228, 190)]
TALON = [(24, 14, 4), (70, 44, 8), (130, 88, 14), (192, 142, 30), (232, 190, 64), (250, 226, 128), (255, 250, 214)]
HORN = [(4, 4, 8), (12, 12, 20), (26, 26, 38), (48, 48, 64), (84, 84, 104), (140, 140, 164), (210, 210, 230)]
OWL = [(26, 16, 18), (60, 40, 34), (104, 74, 54), (150, 116, 84), (194, 162, 124), (228, 206, 170), (250, 240, 220)]
GHOUL = [(16, 20, 18), (40, 50, 42), (74, 90, 72), (112, 130, 104), (152, 168, 138), (196, 208, 178), (238, 244, 226)]
WOLF = [(8, 8, 18), (22, 22, 38), (44, 44, 66), (72, 74, 100), (108, 112, 140), (156, 162, 190), (214, 220, 240)]

G_BILE = ((16, 18, 4), (92, 100, 18))           # Burst: a sick olive, nobody else's
G_RUST = ((26, 8, 4), (112, 44, 16))            # Earthsplitter: scorched earth under a red sky
G_SWAMP = ((4, 20, 16), (22, 88, 62))           # the witch's: Hex and Chant
G_TWILIGHT = ((18, 12, 30), (86, 62, 100))      # the Owl's Strike
G_SKY = ((4, 20, 36), (30, 108, 140))           # Gust
G_GRAVE = ((14, 10, 22), (66, 54, 78))          # the Ghoul's Rend
G_MOON = ((4, 6, 20), (34, 44, 96))             # the Wolf's Pounce


# ------------------------------------------------------------------------------------------------- the two boss blows
def burst_():
    """Burst (the Aberrant Brute's): his bloated hide burst open: a cloud of bile thrown out on every side, the torn
    flaps of his skin flung with it, globs flying out over the whole party. Heavy, round, all ways at once."""
    p = ground(G_BILE, 101, focus=(0.5, 0.52), rays=12, lift=1.15)
    c = (0.50, 0.52)
    rng = np.random.default_rng(5)
    # globs flung out on every side, a tail behind each (behind the cloud, so they leave it)
    for k in range(10):
        a = math.radians(k * 36 + 10 + rng.uniform(-8, 8))
        r = 0.40 + 0.04 * (k % 2)
        x, y = c[0] + r * math.cos(a), c[1] + r * math.sin(a)
        if (x < 0.22 and y < 0.22) or (abs(x - 0.5) < 0.12 and y > 0.84):
            continue                                       # the key's corner and the cost's foot stay clear
        g = 0.045 + 0.012 * (k % 3)
        tail = [(c[0] + 0.20 * math.cos(a - 0.06), c[1] + 0.20 * math.sin(a - 0.06)),
                (x + g * math.cos(a + 1.57), y + g * math.sin(a + 1.57))] + \
               [(x + g * math.cos(a + t), y + g * math.sin(a + t)) for t in np.linspace(1.2, -1.2, 7)] + \
               [(x - g * math.cos(a + 1.57), y - g * math.sin(a + 1.57)), (c[0] + 0.20 * math.cos(a + 0.06), c[1] + 0.20 * math.sin(a + 0.06))]
        m = B.mask(tail, 0.002, 10 + k)
        p.form(m, BILE, "pillow", r=0.035, lo=0.30, hi=1.0, seam=3.0, under=0.45, gloss=(0.97, BILE[6]))
    # the torn flaps of his hide, flung out between the globs
    for k in range(6):
        a = math.radians(k * 60 + 40)
        r0, r1 = 0.20, 0.36
        w = 0.20
        poly = [(c[0] + r0 * math.cos(a - w), c[1] + r0 * math.sin(a - w)), (c[0] + r1 * math.cos(a - w * 0.5), c[1] + r1 * math.sin(a - w * 0.5)),
                (c[0] + (r1 + 0.03) * math.cos(a), c[1] + (r1 + 0.03) * math.sin(a)),
                (c[0] + r1 * math.cos(a + w * 0.6), c[1] + r1 * math.sin(a + w * 0.6)), (c[0] + r0 * math.cos(a + w), c[1] + r0 * math.sin(a + w))]
        m = B.mask(poly, 0.006, 30 + k)
        p.form(m, FLESH, "pillow", r=0.05, lo=0.10, hi=0.90, edge=(0.012, 0.22, -0.12), seam=4.0, under=0.55)
        p.shade(B.mask(B.blob(*B.along(poly[0], poly[2], 0.55), 0.022, 7, 0.2, 40 + k), 0.002), 0.35, clip=m)
    # the cloud of bile at the heart: lobes round a white-hot core
    lobes = [B.blob(c[0], c[1], 0.17, 14, 0.08, 50)]
    for k in range(7):
        a = math.radians(k * 51 + 20)
        lobes.append(B.blob(c[0] + 0.13 * math.cos(a), c[1] + 0.13 * math.sin(a), 0.10 + 0.02 * (k % 2), 11, 0.08, 51 + k))
    cm = B.masks(lobes, 0.004, 50)
    p.glowing(cm, BILE, r=0.10, lo=0.40, hi=1.0, bands=3, soft=0.5, hot=0.9, seam=4.0, under=0.4)
    p.light(B.mask(B.blob(c[0] - 0.02, c[1] - 0.02, 0.09, 12, 0.10, 60), 0.003), BILE[6], 0.85, clip=cm, hot=1.0)
    return p.finish(edge=0.024, edge_col=(14, 16, 2), glow=((210, 240, 80), 34, 0.50), bloom=0.55)


def earthsplitter():
    """Earthsplitter (the Trork Chieftain's): the ground opened under the front rank: a chasm torn from the foot of the
    picture to its far edge, its two lips heaved up, fire down in it, the rocks it threw hanging over it."""
    p = ground(G_RUST, 102, focus=(0.5, 0.34), rays=0, lift=1.05, reach=0.80)
    hz = 0.36                                                      # the far edge of the ground
    p.behind(B.blur(B.mask([(0.0, hz - 0.10), (1.0, hz - 0.10), (1.0, hz + 0.02), (0.0, hz + 0.02)], 0.0, 1), 14), (255, 120, 40), 0.40)
    # the chasm: wide at our feet, closing to a point at the far edge, lit from below
    gap = [(0.50, hz - 0.01), (0.47, 0.46), (0.52, 0.52), (0.40, 0.66), (0.47, 0.72), (0.30, 1.04), (0.72, 1.04), (0.60, 0.74),
           (0.66, 0.66), (0.55, 0.54), (0.60, 0.46)]
    gm = B.mask(gap, 0.002, 2)
    p.fire(gm, MAGMA, core=(0.51, 0.86), reach=0.60, rim=0.03, cool=0.55, lo=0.25, hi=1.0, sy=0.6)
    # the two lips, heaved up: each a slab of earth, its broken face toward the chasm
    left = [(-0.04, hz + 0.02), (0.50, hz - 0.01), (0.47, 0.46), (0.52, 0.52), (0.40, 0.66), (0.47, 0.72), (0.30, 1.04), (-0.04, 1.04)]
    right = [(0.50, hz - 0.01), (1.04, hz + 0.03), (1.04, 1.04), (0.72, 1.04), (0.60, 0.74), (0.66, 0.66), (0.55, 0.54), (0.60, 0.46)]
    for k, (poly, sh, g) in enumerate([(left, (-0.05, -0.02), 0.10), (right, (0.05, -0.02), -0.16)]):
        top = B.move(poly, sh[0], sh[1])
        face = B.mask(poly, 0.003, 10 + k)                         # the broken face shows where the lip rose
        p.form(face, STONE, "chisel", r=0.03, lo=0.02, hi=0.45, seam=3.0)
        tm = B.mask(top, 0.004, 12 + k)
        p.form(tm, EARTH, "chisel", r=0.06, lo=0.02, hi=0.50, edge=(0.016, 0.34, -0.16), seam=4.5, under=0.6, grad=(60, g))
        for j, (a, b) in enumerate([((0.10, 0.56), (0.30, 0.50)), ((0.08, 0.84), (0.22, 0.78)), ((0.80, 0.56), (0.94, 0.62)),
                                    ((0.80, 0.86), (0.96, 0.80))][2 * k:2 * k + 2]):
            p.shade(B.mask([a, b, (b[0], b[1] + 0.012), (a[0], a[1] + 0.012)], 0.002, 20 + 2 * k + j), 0.55, clip=tm)
    # fire licking up the chasm's walls, and the light of it on the lips' broken edges
    for k, (x, y) in enumerate([(0.50, 0.92), (0.47, 0.80), (0.53, 0.66), (0.51, 0.52)]):
        s = 1.0 - 0.18 * k
        p.glowing(B.mask(B.leaf((x, y + 0.04 * s), (x + 0.01, y - 0.10 * s), 0.035 * s, 0.01, n=6), 0.002, 30 + k), MAGMA, r=0.02, lo=0.55, hi=1.0)
    # the rocks it threw up, hanging over the chasm
    for k, (x, y, r) in enumerate([(0.38, 0.18, 0.055), (0.62, 0.12, 0.070), (0.80, 0.26, 0.040), (0.50, 0.27, 0.030), (0.24, 0.30, 0.032)]):
        m = B.mask(B.blob(x, y, r, 6, 0.22, 40 + k, rot=0.4 * k), 0.003)
        p.form(m, EARTH, "chisel", r=0.03, lo=0.08, hi=0.92, edge=(0.012, 0.30, -0.12), seam=3.5, under=0.5)
        p.light(B.mask(B.blob(x + 0.01, y + r * 0.55, r * 0.55, 6, 0.2, 50 + k, ry=r * 0.35), 0.002), MAGMA[4], 0.65, clip=m, hot=0.5)
    dots(p, [(0.44, 0.40, 0.012), (0.58, 0.30, 0.010), (0.70, 0.40, 0.010), (0.30, 0.44, 0.010)], MAGMA, 60)
    return p.finish(edge=0.024, edge_col=(24, 6, 2), glow=((255, 110, 40), 30, 0.44), bloom=0.52)


# ------------------------------------------------------------------------------------------------------- the witch's
def hex_():
    """Hex (the Trork Doctor Witch's): a doll of sackcloth with button-stitch eyes, two pins driven into it, witchfire
    round it and rime on it: the curse, and the chill it brings."""
    p = ground(G_SWAMP, 103, focus=(0.52, 0.48), rays=10)
    p.behind(B.blur(B.mask(B.blob(0.52, 0.50, 0.34, 14, 0.08, 1), 0.0), 18), (90, 230, 120), 0.45)
    for k, (b, t, w) in enumerate([((0.30, 0.86), (0.22, 0.40), 0.06), ((0.74, 0.86), (0.84, 0.38), 0.06), ((0.52, 0.92), (0.54, 0.22), 0.08)]):
        p.glowing(B.mask(B.leaf(b, t, w, 0.03 * (k - 1), n=7), 0.003, 2 + k), HEXFIRE, r=0.03, lo=0.30, hi=0.85, soft=0.5, hot=0.6)
    body = [(0.40, 0.44), (0.64, 0.44), (0.68, 0.52), (0.86, 0.50), (0.88, 0.60), (0.68, 0.62), (0.66, 0.78), (0.70, 0.92), (0.60, 0.94),
            (0.54, 0.80), (0.50, 0.80), (0.44, 0.94), (0.34, 0.92), (0.38, 0.78), (0.36, 0.62), (0.16, 0.60), (0.18, 0.50), (0.36, 0.52)]
    bm = B.mask(body, 0.004, 10)
    p.form(bm, BURLAP, "pillow", r=0.07, lo=0.10, hi=0.90, edge=(0.014, 0.20, -0.12), seam=4.0, under=0.5)
    head = B.mask(B.blob(0.52, 0.30, 0.17, 14, 0.04, 11, ry=0.155), 0.003)
    p.form(head, BURLAP, "pillow", r=0.12, lo=0.12, hi=0.94, edge=(0.014, 0.20, -0.12), seam=4.0, under=0.5)
    for k, (y0, y1) in enumerate([(0.42, 0.47), (0.58, 0.63), (0.70, 0.74)]):                 # wraps of twine
        p.shade(B.mask([(0.36, y0), (0.68, y0 + 0.01), (0.68, y1 + 0.01), (0.36, y1)], 0.002, 20 + k), 0.40, clip=bm)
    for k, (x, y) in enumerate([(0.45, 0.28), (0.59, 0.28)]):                                # the cross-stitch eyes
        for j, sg in enumerate((1, -1)):
            p.lay(B.mask([(x - 0.035, y - 0.035 * sg), (x - 0.022, y - 0.045 * sg), (x + 0.035, y + 0.035 * sg), (x + 0.022, y + 0.045 * sg)],
                         0.0, 30 + 2 * k + j) * head, B.ramp(np.full((N, N), 0.05, np.float32), HORN))
    p.lay(B.mask([(0.44, 0.385), (0.60, 0.375), (0.60, 0.392), (0.44, 0.402)], 0.0, 34) * head, B.ramp(np.full((N, N), 0.05, np.float32), HORN))
    for k in range(5):                                                                        # the stitched mouth
        x = 0.455 + k * 0.035
        p.lay(B.mask([(x - 0.004, 0.360), (x + 0.004, 0.360), (x + 0.004, 0.420), (x - 0.004, 0.420)], 0.0, 35 + k) * head,
              B.ramp(np.full((N, N), 0.05, np.float32), HORN))
    rime = [(0.34, 0.78), (0.40, 0.72), (0.46, 0.78), (0.54, 0.70), (0.62, 0.78), (0.68, 0.76), (0.70, 0.94), (0.34, 0.94)]
    p.light(B.mask(rime, 0.006, 40), (200, 236, 255), 0.55, clip=bm, hot=0.2)
    for k, (x, y) in enumerate([(0.40, 0.84), (0.62, 0.86), (0.52, 0.76)]):
        p.light(B.mask(B.star(x, y, 0.030, 0.006, k=3, rot=0.3), 0.0), ICE[6], 0.9, clip=bm, hot=0.6)
    for k, (tip, head_, col) in enumerate([((0.50, 0.60), (0.74, 0.34), BLOOD), ((0.58, 0.66), (0.86, 0.72), HEXFIRE)]):
        a, b = head_, tip
        shaft = B.mask([B.along(a, b, 0.0, 0.008), B.along(a, b, 1.0, 0.002), B.along(a, b, 1.0, -0.002), B.along(a, b, 0.0, -0.008)], 0.0, 50 + k)
        p.form(shaft, STEEL, "pillow", r=0.01, lo=0.35, hi=1.0, seam=2.5, under=0.35)
        p.form(B.mask(B.blob(a[0], a[1], 0.040, 10, 0.03, 52 + k), 0.001), col, "pillow", r=0.04, lo=0.25, hi=1.0, seam=3.0, under=0.4,
               gloss=(0.97, col[6]))
    return p.finish(edge=0.024, edge_col=(2, 16, 10), glow=((110, 240, 140), 30, 0.42), bloom=0.48)


def d4(p, c, s, seed, stops=BONE):
    """A d4, the four-sided die, seen from above one point: three faces round the point, the light on the left one."""
    top, l, r = (c[0], c[1] - s), (c[0] - 0.95 * s, c[1] + 0.62 * s), (c[0] + 0.95 * s, c[1] + 0.62 * s)
    mid = (c[0] + 0.04 * s, c[1] + 0.18 * s)
    whole = B.mask([top, r, l], 0.0015, seed)
    p.under(whole, 0.5)
    p.seam(whole, 4.0, tuple(int(v * 0.45) for v in stops[0]))
    for j, (f, v0, v1) in enumerate([([top, mid, l], 0.98, 0.78), ([top, r, mid], 0.52, 0.30), ([l, mid, r], 0.66, 0.46)]):
        p.facet(B.mask(f, 0.001, seed + 1 + j), stops, v0, v1, 60, edge=(0.008, 0.14, -0.08))
    for j, (x, y) in enumerate([(-0.30, 0.06), (0.32, 0.04), (0.02, 0.44)]):                  # one pip on each face
        p.lay(B.mask(B.blob(c[0] + x * s, c[1] + y * s, 0.09 * s, 8, 0.03, seed + 10 + j), 0.0), B.ramp(np.full((N, N), 0.15, np.float32), HEXFIRE))
    return whole


def chant():
    """Chant (the witch's, told a turn ahead): her side adds a d4: the four-sided die, bone, held up in witchfire, her
    chant going out from it on both sides."""
    p = ground(G_SWAMP, 104, focus=(0.5, 0.52), rays=12, lift=1.1)
    c = (0.50, 0.52)
    sound_arcs(p, c, 150, 210, (0.31, 0.38), 0.020, HEXFIRE, 1, hot=0.7)
    sound_arcs(p, c, -30, 30, (0.31, 0.38), 0.020, HEXFIRE, 5, hot=0.7)
    p.behind(B.blur(B.mask(B.blob(0.50, 0.50, 0.26, 14, 0.06, 9), 0.0), 20), (110, 240, 140), 0.70)
    d4(p, (0.50, 0.50), 0.25, 20)
    return p.finish(edge=0.024, edge_col=(2, 16, 10), glow=((110, 240, 140), 32, 0.46), bloom=0.50, stars=[(0.80, 0.20, 0.05)])


# --------------------------------------------------------------------------------------------------------- the Owl's
def talon():
    """The Owl's Strike: its foot come down out of the dark, three gold toes spread and black talons hooked to grip."""
    p = ground(G_TWILIGHT, 105, focus=(0.46, 0.60), rays=8, streak=(-60, 0.22))
    for k, (o, ww) in enumerate([(-0.10, 0.020), (0.0, 0.026), (0.10, 0.020)]):                 # the air it came down through
        a, b = (0.96 + o, -0.02 + o * 0.4), (0.60 + o, 0.50 + o * 0.4)
        p.behind(B.mask([B.along(a, b, 0.0, ww), B.along(a, b, 1.0, 0.0), B.along(a, b, 0.0, -ww)], 0.002, 1 + k), (220, 200, 240), 0.35)
    ankle = (0.60, 0.40)
    leg = [(0.98, -0.04), (0.78, -0.04), (0.55, 0.36), (0.66, 0.46)]
    lm = B.mask(leg, 0.003, 5)
    p.form(lm, OWL, "soft", r=0.08, lo=0.18, hi=0.94, edge=(0.014, 0.22, -0.14), seam=4.0, under=0.5)
    for k in range(4):                                                                         # feathers down the leg
        y = 0.02 + 0.09 * k
        x = 0.86 - 0.17 * (y + 0.04) / 0.42
        p.shade(B.mask([(x - 0.08, y), (x + 0.02, y + 0.06), (x - 0.06, y + 0.07)], 0.002, 6 + k), 0.40, clip=lm)
    toes = [((0.58, 0.44), (0.24, 0.62), -0.04), ((0.60, 0.46), (0.42, 0.84), 0.0), ((0.64, 0.46), (0.74, 0.82), 0.03)]
    for k, (b, t, bend) in enumerate(toes):
        tm = B.mask(B.leaf(b, t, 0.050, bend, fat=0.20, n=7), 0.002, 10 + k)
        p.form(tm, TALON, "pillow", r=0.04, lo=0.20, hi=0.96, edge=(0.010, 0.18, -0.12), seam=3.5, under=0.5)
        for j in (0.35, 0.60):                                                                 # the scales' rings
            q = B.along(b, t, j)
            p.shade(B.mask(B.blob(q[0], q[1], 0.040, 6, 0.05, 20 + 2 * k + int(j * 10), ry=0.012,
                                  rot=math.atan2(t[1] - b[1], t[0] - b[0]) + 1.57), 0.0), 0.35, clip=tm)
        d = (t[0] - b[0], t[1] - b[1])
        ln = math.hypot(*d)
        tip = (t[0] + d[0] / ln * 0.15, t[1] + d[1] / ln * 0.15)
        cm = B.mask(B.leaf(B.along(b, t, 0.86), tip, 0.034, 0.0, fat=0.15, n=7, hook=0.07 if k != 2 else -0.07), 0.002, 30 + k)
        p.facet(cm, HORN, 0.80, 0.20, 45, edge=(0.008, 0.25, -0.1), seam=3.0, under=0.45)
    p.form(B.mask(B.blob(*ankle, 0.075, 10, 0.06, 40), 0.003), TALON, "pillow", r=0.05, lo=0.25, hi=0.95, seam=3.5, under=0.4)
    return p.finish(edge=0.024, edge_col=(14, 8, 20), glow=((230, 200, 140), 28, 0.34), bloom=0.40)


def feather(p, base, tip, w, seed, stops=OWL):
    m = B.mask(B.leaf(base, tip, w, 0.02, fat=0.45, n=7), 0.002, seed)
    p.form(m, stops, "soft", r=0.03, lo=0.30, hi=1.0, edge=(0.008, 0.2, -0.1), seam=3.0, under=0.4)
    p.shade(B.mask([B.along(base, tip, 0.0, 0.004), B.along(base, tip, 0.95, 0.002), B.along(base, tip, 0.95, -0.002),
                    B.along(base, tip, 0.0, -0.004)], 0.0, seed + 1), 0.6, clip=m)
    for j, s in enumerate((0.35, 0.60)):
        p.shade(B.mask([B.along(base, tip, s, 0.0), B.along(base, tip, s - 0.06, w), B.along(base, tip, s - 0.04, w)], 0.0, seed + 2 + j), 0.5,
                clip=m)
    return m


def gust():
    """Gust (the Owl's): a blast of wind wound into three hard curls, two of its feathers torn loose in it."""
    p = ground(G_SKY, 106, focus=(0.40, 0.50), rays=0, streak=(0, 0.30))
    for k, (cy, R, a0, a1, th) in enumerate([(0.30, 0.13, 90, 400, 0.032), (0.56, 0.17, 80, 420, 0.040), (0.80, 0.11, 90, 380, 0.028)]):
        cx = 0.62 + 0.04 * (k == 1)
        spiral = []
        for i in range(19):
            t = i / 18
            a = math.radians(a0 + (a1 - a0) * t)
            r = R * (1.0 - 0.62 * t)
            spiral.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        line = [(-0.04, spiral[0][1] + 0.00)] + spiral
        wd = [th * (1.0 - 0.75 * (i / (len(line) - 1)) ** 1.3) for i in range(len(line))]
        left, right = [], []
        for i, (x, y) in enumerate(line):
            a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dy) or 1.0
            left.append((x - dy / ln * wd[i], y + dx / ln * wd[i]))
            right.append((x + dy / ln * wd[i], y - dx / ln * wd[i]))
        m = B.mask(left + right[::-1], 0.002, 10 + k)
        p.glowing(m, PALE, r=th * 0.8, lo=0.40, hi=1.0, bands=2, soft=0.5, hot=0.6, seam=3.0, under=0.4)
    feather(p, (0.20, 0.46), (0.40, 0.36), 0.045, 40)
    feather(p, (0.24, 0.72), (0.44, 0.80), 0.036, 50)
    return p.finish(edge=0.022, edge_col=(2, 12, 26), glow=((170, 230, 255), 30, 0.42), bloom=0.46)


# ----------------------------------------------------------------------------------------------------------- the rest
def rend():
    """Rend (the Ghoul's): its grey hand raking down, long black nails hooked, the cloth and flesh it tore hanging behind."""
    p = ground(G_GRAVE, 107, focus=(0.50, 0.56), rays=8)
    for k, (x0, x1) in enumerate([(0.30, 0.38), (0.46, 0.54), (0.62, 0.70)]):                 # what it tore, hanging
        strip = [(x0, 0.56), (x1, 0.58), (x1 - 0.01, 0.74), (x1 + 0.02, 0.82), (x1 - 0.02, 0.96), ((x0 + x1) / 2, 0.88), (x0 + 0.01, 0.98),
                 (x0 - 0.01, 0.80), (x0 + 0.01, 0.70)]
        m = B.mask(strip, 0.004, 1 + k)
        p.form(m, BLOOD, "soft", r=0.04, lo=0.06, hi=0.60, edge=(0.010, 0.18, -0.1), seam=3.5, under=0.45)
        p.light(B.mask([(x0, 0.56), (x1, 0.58), (x1, 0.60), (x0, 0.58)], 0.0, 5 + k), BLOOD[5], 0.6, clip=m)
    hand = [(0.36, -0.04), (0.62, -0.04), (0.66, 0.10), (0.78, 0.30), (0.78, 0.38), (0.70, 0.44), (0.56, 0.46), (0.40, 0.46),
            (0.24, 0.44), (0.18, 0.36), (0.24, 0.22), (0.32, 0.10)]
    hm = B.mask(hand, 0.004, 10)
    p.form(hm, GHOUL, "soft", r=0.10, lo=0.10, hi=0.88, edge=(0.014, 0.20, -0.12), seam=4.0, under=0.55, grad=(60, -0.10))
    for k, (x, y) in enumerate([(0.36, 0.18), (0.54, 0.22)]):                                  # its bones under the skin
        p.shade(B.mask([(x, y), (x + 0.02, y), (x - 0.02, y + 0.20), (x - 0.04, y + 0.20)], 0.002, 12 + k), 0.40, clip=hm)
    fingers = [((0.26, 0.40), (0.20, 0.60), 0.040), ((0.40, 0.42), (0.38, 0.66), 0.044), ((0.54, 0.42), (0.56, 0.66), 0.044),
               ((0.68, 0.38), (0.74, 0.58), 0.038)]
    for k, (b, t, w) in enumerate(fingers):
        fm = B.mask(B.leaf(b, t, w, 0.01, fat=0.30, n=7), 0.002, 20 + k)
        p.form(fm, GHOUL, "pillow", r=0.03, lo=0.16, hi=0.92, edge=(0.010, 0.18, -0.12), seam=3.5, under=0.5)
        q = B.along(b, t, 0.50)
        p.shade(B.mask(B.blob(q[0], q[1], w * 0.9, 6, 0.05, 30 + k, ry=0.010), 0.0), 0.45, clip=fm)
        d = (t[0] - b[0], t[1] - b[1])
        ln = math.hypot(*d)
        tip = (t[0] + d[0] / ln * 0.17, t[1] + d[1] / ln * 0.17)
        nm = B.mask(B.leaf(B.along(b, t, 0.84), tip, w * 0.75, 0.0, fat=0.15, n=7, hook=-0.06), 0.002, 40 + k)
        p.facet(nm, HORN, 0.85, 0.20, 45, edge=(0.008, 0.25, -0.1), seam=3.0, under=0.45)
    return p.finish(edge=0.024, edge_col=(10, 6, 16), glow=((200, 220, 190), 26, 0.28), bloom=0.36)


def pounce():
    """Pounce (the Wolf's): the wolf in the air, stretched out over the front, forelegs reaching for the back rank: the
    path of its leap a bright arc behind it."""
    p = ground(G_MOON, 108, focus=(0.66, 0.26), rays=0, lift=1.05)
    p.behind(B.blur(B.mask(B.blob(0.74, 0.22, 0.13, 16, 0.02, 1), 0.0), 6), (220, 230, 255), 0.55)          # the moon
    p.behind(B.mask(B.blob(0.74, 0.22, 0.10, 16, 0.02, 2), 0.002), (236, 240, 255), 0.70)
    for k in range(4):                                                                         # the leap's path, in dashes
        a0 = 196 + k * 12
        p.glowing(B.mask(B.arc(0.40, 1.10, 0.37, 0.42, a0, a0 + 8, n=4, taper=(0.3, 0.3)), 0.002, 3 + k), AMBER, r=0.015, lo=0.45 - 0.05 * (3 - k),
                  hi=1.0, hot=0.7)
    for k, x in enumerate((0.40, 0.62)):                                                       # the front it leaps over
        m = B.mask([(x - 0.07, 0.80), (x + 0.07, 0.80), (x + 0.07, 0.92), (x, 1.04), (x - 0.07, 0.92)], 0.003, 5 + k)
        p.form(m, SLATE, "chisel", r=0.03, lo=0.10, hi=0.60, edge=(0.010, 0.2, -0.1), seam=3.0)
    p.form(B.mask([(0.74, 0.46), (0.82, 0.50), (0.90, 0.58), (0.88, 0.61), (0.78, 0.56), (0.70, 0.52)], 0.003, 9), WOLF, "soft", r=0.03,
           lo=0.04, hi=0.45, seam=3.0)                                                        # the far foreleg, in shadow
    wolf = [(0.04, 0.58), (0.16, 0.48), (0.26, 0.42), (0.36, 0.38), (0.50, 0.35), (0.64, 0.33), (0.72, 0.28), (0.74, 0.18),
            (0.78, 0.12), (0.80, 0.20), (0.84, 0.22), (0.95, 0.28), (0.97, 0.32), (0.90, 0.35), (0.84, 0.37), (0.78, 0.42),
            (0.78, 0.48), (0.88, 0.54), (0.97, 0.60), (0.95, 0.64), (0.82, 0.60), (0.70, 0.55), (0.56, 0.53), (0.44, 0.53),
            (0.38, 0.58), (0.28, 0.67), (0.14, 0.75), (0.11, 0.71), (0.22, 0.61), (0.26, 0.52), (0.18, 0.53), (0.06, 0.62)]
    wm = B.mask(wolf, 0.003, 10)
    p.form(wm, WOLF, "soft", r=0.08, lo=0.08, hi=0.86, edge=(0.016, 0.30, -0.12), seam=4.0, under=0.55, grad=(60, -0.12))
    p.light(B.mask([(0.28, 0.42), (0.50, 0.35), (0.64, 0.33), (0.72, 0.28), (0.74, 0.31), (0.64, 0.37), (0.50, 0.39), (0.30, 0.45)],
                   0.003, 11), WOLF[6], 0.55, clip=wm)                                               # moonlight on its back
    p.lay(B.mask([(0.82, 0.25), (0.87, 0.265), (0.83, 0.28)], 0.0, 12), B.ramp(np.full((N, N), 0.95, np.float32), AMBER), hot=1.0)   # the eye
    for k, (x, y) in enumerate([(0.95, 0.61), (0.12, 0.74)]):                                   # claws out
        for j in range(3):
            p.facet(B.mask(B.leaf((x - 0.01 * j, y - 0.012 + 0.012 * j), (x + 0.05 - 0.01 * j, y + 0.01 + 0.015 * j), 0.008, 0.0, n=4), 0.0,
                           20 + 3 * k + j), BONE, 0.95, 0.6, 0)
    return p.finish(edge=0.022, edge_col=(2, 4, 14), glow=((150, 170, 255), 30, 0.36), bloom=0.42)


NAMES = {"burst": burst_, "earthsplitter": earthsplitter, "hex": hex_, "chant": chant, "talon": talon, "gust": gust, "rend": rend,
         "pounce": pounce}
P.ICONS.update(NAMES)


if __name__ == "__main__":
    os.makedirs(P.OUT, exist_ok=True)
    names = [a for a in sys.argv[1:] if a in NAMES] or list(NAMES)
    P.sheet(names, cols=4, big=192).save(P.OUT + "painted5.png")
    print("painted", len(names), P.OUT + "painted5.png")
