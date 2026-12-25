"""The class marks, every hero skill that showed the Mage's staff, and a mark for each card tag (Dec 16, night K1).

Until today a move with no picture of its own showed Skill_Strike, the Mage's staff: the class question's Tank, Warrior
and Healer, three bars of staffs, and every card and evolution. These are painted with the same brush as paint3.py's
(brush3.py: cut shapes, a relief lit from the upper left, rim bands, seven-stop ramps, a hewn slab for a ground, an
uneven dark edge, glow and bloom), at its size (512 px, cut to 72 for a cell and 144 for its @2x). Each has one clear
shape and one main colour by its element, and each differs from its neighbours on its class's bar. Our own drawings:
none copies a picture of the game's or of another game's.

python3 paint4.py [name ...]     (out/p3/painted4.png: each at 256, 128 and 72 px)
paint3.ICONS takes every name here (kit3.py reads them through hud3.icon).
"""
import math
import os
import sys
import numpy as np
import brush3 as B
from brush3 import N
import paint3 as P
from paint3 import FIRE, ICE, STEEL, GOLD, TEAL, BLOOD, BONE, WOOD, GLASS, FUR, STONE, RIP, PALE, AMBER, LEATHER, toward_light

# ramps of this file's own
LEAF = [(6, 26, 22), (14, 60, 30), (30, 104, 36), (70, 154, 46), (132, 204, 72), (202, 240, 130), (246, 255, 220)]
EARTH = [(26, 14, 18), (58, 34, 26), (96, 62, 38), (138, 98, 58), (178, 140, 88), (216, 184, 128), (244, 226, 180)]
MOSS = [(10, 24, 16), (24, 52, 24), (48, 86, 32), (84, 124, 44), (128, 162, 66), (178, 202, 104), (226, 238, 170)]
VIOLET = [(20, 6, 46), (48, 14, 96), (90, 30, 156), (140, 66, 214), (186, 124, 248), (226, 190, 255), (255, 250, 255)]
LILAC = [(30, 20, 70), (60, 48, 124), (104, 88, 176), (150, 136, 220), (196, 186, 244), (232, 226, 255), (255, 255, 255)]
MARBLE = [(34, 30, 56), (70, 66, 96), (116, 112, 140), (164, 160, 180), (206, 204, 214), (236, 236, 240), (255, 255, 255)]
LAVA = [(20, 6, 10), (44, 14, 16), (70, 24, 20), (100, 36, 26), (130, 52, 34), (160, 76, 48), (196, 110, 70)]
ROSE = [(52, 10, 40), (110, 26, 60), (176, 54, 84), (226, 102, 112), (250, 164, 150), (255, 220, 200), (255, 250, 244)]
CLOTH = [(40, 6, 20), (92, 12, 26), (150, 22, 32), (200, 44, 40), (236, 92, 70), (255, 156, 120), (255, 222, 196)]
NAVY = [(10, 12, 40), (18, 28, 78), (28, 50, 124), (44, 80, 168), (74, 120, 210), (130, 172, 240), (210, 228, 255)]

# grounds: (dark, mid) for brush3.slab, one a family of pictures
G_STEEL = ((10, 14, 34), (54, 66, 104))
G_BLOOD = ((30, 4, 12), (120, 22, 30))
G_EARTH = ((22, 14, 10), (98, 70, 40))
G_MOSS = ((10, 20, 12), (52, 86, 40))
G_STORM = ((18, 6, 40), (86, 36, 150))
G_GOLD = ((34, 16, 10), (140, 96, 30))
G_DUSK = ((18, 10, 44), (92, 50, 120))
G_TEAL = ((5, 24, 34), (18, 96, 100))
G_LEAF = ((6, 22, 16), (28, 100, 56))
G_FIRE = ((24, 4, 10), (110, 26, 12))
G_ICE = ((8, 14, 44), (34, 70, 140))
G_NAVY = ((8, 10, 36), (36, 54, 120))
G_ROSE = ((36, 8, 30), (130, 40, 80))


def ground(g, seed, focus=(0.5, 0.5), kind="burst", **o):
    return B.Paint(B.slab(g[0], g[1], seed=seed, focus=focus, cells=8, kind=kind, reach=o.pop("reach", 0.74), **o), seed=seed)


def dots(p, pts, stops, seed, lo=0.45, hi=0.95):
    """Small glowing motes: sparks, embers, dust in light."""
    for k, (x, y, r) in enumerate(pts):
        p.glowing(B.mask(B.blob(x, y, r, 4, 0.3, seed + k, rot=0.6), 0), stops, r=max(0.008, r * 0.7), lo=lo, hi=hi, hot=0.8)


def chips(p, pts, stops, seed, lo=0.10, hi=0.85):
    """Small hewn stones."""
    for k, (x, y, r) in enumerate(pts):
        p.form(B.mask(B.blob(x, y, r, 5, 0.3, seed + k, rot=0.3 * k), 0), stops, "chisel", r=0.012, lo=lo, hi=hi, edge=(0.008, 0.3, -0.1), seam=2.5)


def sword(p, a, b, w, seed, blade=STEEL, hilt=GOLD, grip=LEATHER, guard_k=2.7, cut=0.22):
    """A straight sword from its pommel a to its point b, its blade w wide (half), split along its spine so the light
    takes one half."""
    pt = lambda s, o: B.along(a, b, s, o)
    c = pt(0.6, 0.0)
    up = toward_light(c, pt(0.6, w)) > 0                     # does the half to the left of the line face the light
    left = B.mask([pt(cut, 0.0), pt(cut, w), pt(0.86, w * 0.92), pt(1.0, 0.0)], 0.0015, seed)
    right = B.mask([pt(cut, 0.0), pt(1.0, 0.0), pt(0.86, -w * 0.92), pt(cut, -w)], 0.0015, seed + 1)
    whole = np.maximum(left, right)
    p.under(whole, 0.45)
    p.seam(whole, 3.5, (8, 10, 30))
    p.facet(left, blade, 0.92 if up else 0.44, 0.66 if up else 0.20, 90, edge=(0.010, 0.10 if up else 0.0, -0.06))
    p.facet(right, blade, 0.44 if up else 0.92, 0.20 if up else 0.66, 90, edge=(0.010, 0.0 if up else 0.10, -0.06))
    p.shade(B.mask([pt(cut + 0.02, w * 0.16), pt(0.70, w * 0.10), pt(0.70, -w * 0.10), pt(cut + 0.02, -w * 0.16)], 0, seed + 2), 0.45, clip=whole)
    p.light(B.mask([pt(0.80, 0.004), pt(1.0, 0.0), pt(0.80, -0.004)], 0, seed + 3), blade[6], 0.8, clip=whole)
    gp = B.mask([pt(0.04, w * 0.42), pt(cut - 0.03, w * 0.42), pt(cut - 0.03, -w * 0.42), pt(0.04, -w * 0.42)], 0.001, seed + 4)
    p.form(gp, grip, "pillow", r=0.02, lo=0.05, hi=0.85, seam=3.0, under=0.35)
    for k in range(3):
        s0 = 0.06 + k * (cut - 0.10) / 3
        p.shade(B.mask([pt(s0, w * 0.44), pt(s0 + 0.012, w * 0.44), pt(s0 + 0.02, -w * 0.44), pt(s0 + 0.008, -w * 0.44)], 0, seed + 5 + k), 0.4, clip=gp)
    gd = B.mask([pt(cut - 0.035, w * guard_k), pt(cut + 0.005, w * guard_k * 1.05), pt(cut + 0.005, -w * guard_k * 1.05), pt(cut - 0.035, -w * guard_k)],
                0.0015, seed + 9)
    p.form(gd, hilt, "chisel", r=0.016, lo=0.12, hi=0.96, edge=(0.008, 0.24, -0.20), seam=3.5, under=0.45)
    pm = B.mask(B.blob(*pt(0.025, 0.0), w * 0.95, 7, 0.05, seed + 10), 0.0015, seed + 10)
    p.form(pm, hilt, "pillow", r=0.03, lo=0.2, hi=1.0, seam=3.0, under=0.3, gloss=(0.975, hilt[6]))
    return whole


def trail(p, C, R, th, a0, a1, stops, seed, hot=0.45):
    """The path a swung thing left: a band of an arc that thins to its start."""
    m = B.mask(B.arc(C[0], C[1], R - th, R + th, a0, a1, n=11, taper=(1.0, 0.25), bulge=0.25), 0.004, seed)
    p.glowing(m, stops, r=th * 0.9, lo=0.22, hi=0.92, soft=0.7, hot=hot)
    p.light(B.mask(B.arc(C[0], C[1], R - th * 0.30, R + th * 0.30, a0 + (a1 - a0) * 0.15, a1, n=9, taper=(1.0, 0.0)), 0.003, seed + 1),
            stops[6], 0.9, clip=m, hot=0.7)
    return m


def burst(p, c, r, stops, seed, k=10, inner=0.42, rot=0.0):
    """A flash with uneven rays."""
    rng = np.random.default_rng(seed)
    pts = []
    for i in range(k * 2):
        a = rot + math.pi * i / k
        rr = r * (rng.uniform(0.75, 1.1) if i % 2 == 0 else rng.uniform(0.24, 0.34))
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    m = B.mask(pts, 0.002, seed)
    p.glowing(m, stops, r=r * 0.22, lo=0.42, hi=1.0, bands=3, soft=0.5, seam=3.0)
    p.light(B.mask(B.grow(pts, c[0], c[1], inner), 0.002, seed + 1), stops[6], 0.95, clip=m, hot=1.0)
    return m


# ------------------------------------------------------------------------------------------------- the four classes
def class_tank():
    """The Tank: a tower shield stood square, steel round a blue field, a gold bar and boss and a chevron under them."""
    p = ground(G_NAVY, 31, focus=(0.5, 0.5), rays=9)
    S0 = [(0.22, 0.14), (0.50, 0.08), (0.78, 0.14), (0.80, 0.62), (0.70, 0.80), (0.50, 0.93), (0.30, 0.80), (0.20, 0.62)]
    p.behind(B.blur(B.mask(B.grow(S0, 0.5, 0.5, 1.16), 0), 10), (120, 170, 255), 0.30)
    sh = B.mask(S0, 0.003, 1)
    p.form(sh, STEEL, "chisel", r=0.036, lo=0.10, hi=0.98, edge=(0.012, 0.22, -0.16), grad=(60, -0.10))
    F = B.grow(S0, 0.5, 0.51, 0.80)
    field = B.mask(F, 0.002, 2)
    p.seam(field, 4.5, (6, 10, 40))
    p.form(field, NAVY, "soft", r=0.12, lo=0.10, hi=0.86, grad=(60, -0.22), edge=(0.014, 0.16, -0.08))
    bar_ = B.mask([(0.25, 0.40), (0.75, 0.40), (0.75, 0.49), (0.25, 0.49)], 0.002, 3) * field
    p.form(bar_, GOLD, "chisel", r=0.02, lo=0.12, hi=0.95, edge=(0.010, 0.22, -0.22), seam=3.5, under=0.45)
    chev = B.mask([(0.26, 0.60), (0.50, 0.70), (0.74, 0.60), (0.74, 0.69), (0.50, 0.80), (0.26, 0.69)], 0.002, 4) * field
    p.form(chev, GOLD, "chisel", r=0.02, lo=0.12, hi=0.95, edge=(0.010, 0.22, -0.22), seam=3.5, under=0.45)
    boss = B.mask(B.blob(0.50, 0.445, 0.085, 9, 0.03, 5), 0.002, 5)
    p.form(boss, GOLD, "pillow", r=0.085, lo=0.10, hi=1.0, seam=4.0, under=0.5, gloss=(0.975, GOLD[6]))
    for k, (x, y) in enumerate([(0.26, 0.20), (0.74, 0.20), (0.25, 0.60), (0.75, 0.60), (0.50, 0.83)]):
        p.form(B.mask(B.blob(x, y, 0.020, 6, 0.05, 20 + k), 0), STEEL, "pillow", r=0.02, lo=0.3, hi=1.0, seam=2.5, under=0.4)
    return p.finish(edge=0.024, edge_col=(4, 6, 26), glow=((110, 160, 255), 30, 0.38), bloom=0.36, stars=[(0.83, 0.22, 0.06)])


def class_warrior():
    """The Warrior: two swords crossed, points up, on a field of blood red."""
    p = ground(G_BLOOD, 32, focus=(0.5, 0.42), rays=10)
    for k, (a, b) in enumerate([((0.84, 0.90), (0.17, 0.08)), ((0.16, 0.90), (0.83, 0.08))]):
        sword(p, a, b, 0.050, 40 + 20 * k)
    dots(p, [(0.50, 0.14, 0.020), (0.30, 0.52, 0.014), (0.70, 0.52, 0.014)], AMBER, 90)
    return p.finish(edge=0.024, edge_col=(26, 3, 8), glow=((255, 120, 80), 30, 0.36), bloom=0.40, stars=[(0.50, 0.08, 0.07)])


def class_healer():
    """The Healer: an open hand held up, a small sun lit above its palm."""
    p = ground(G_GOLD, 33, focus=(0.5, 0.36), rays=12, lift=1.1)
    sun = (0.50, 0.30)
    for k in range(12):
        a = math.radians(k * 30 + 15)
        r0, r1 = 0.13, 0.25 if k % 2 == 0 else 0.20
        p.behind(B.mask([(sun[0] + r0 * math.cos(a - 0.10), sun[1] + r0 * math.sin(a - 0.10)), (sun[0] + r1 * math.cos(a), sun[1] + r1 * math.sin(a)),
                         (sun[0] + r0 * math.cos(a + 0.10), sun[1] + r0 * math.sin(a + 0.10))], 0.0, 60 + k), (255, 236, 160), 0.75)
    hand = [(0.30, 1.04), (0.32, 0.80), (0.25, 0.68), (0.15, 0.56), (0.17, 0.51), (0.23, 0.52), (0.32, 0.62), (0.31, 0.44),
            (0.335, 0.42), (0.36, 0.44), (0.38, 0.58), (0.39, 0.42), (0.42, 0.40), (0.45, 0.42), (0.46, 0.58), (0.48, 0.43),
            (0.51, 0.42), (0.535, 0.44), (0.535, 0.60), (0.56, 0.48), (0.59, 0.47), (0.61, 0.49), (0.61, 0.66), (0.59, 0.80), (0.63, 1.04)]
    hm = B.mask(hand, 0.003, 1)
    p.form(hm, BONE, "soft", r=0.06, lo=0.20, hi=0.92, edge=(0.014, 0.22, -0.12), seam=4.0, under=0.5, grad=(70, -0.16))
    for k, x in enumerate((0.375, 0.455, 0.53)):
        p.shade(B.mask([(x, 0.57), (x + 0.012, 0.57), (x + 0.008, 0.66), (x - 0.004, 0.66)], 0.001, 10 + k), 0.45, clip=hm)
    p.light(B.mask([(0.20, 0.50), (0.30, 0.56), (0.34, 0.66), (0.31, 0.68), (0.25, 0.60)], 0.002, 14), BONE[6], 0.5, clip=hm)
    cuff = B.mask([(0.31, 0.86), (0.63, 0.86), (0.645, 0.94), (0.30, 0.94)], 0.002, 15)
    p.form(cuff, GOLD, "chisel", r=0.018, lo=0.12, hi=0.95, edge=(0.010, 0.22, -0.2), seam=3.0, under=0.4)
    ball = B.mask(B.blob(sun[0], sun[1], 0.105, 12, 0.03, 16), 0.002, 16)
    p.glowing(ball, GOLD, r=0.10, lo=0.55, hi=1.0, bands=3, soft=0.5)
    p.light(B.mask(B.blob(sun[0] - 0.02, sun[1] - 0.02, 0.05, 9, 0.05, 17), 0.002, 17), GOLD[6], 0.95, clip=ball, hot=1.0)
    p.light(B.mask([(0.38, 0.47), (0.62, 0.47), (0.60, 0.53), (0.40, 0.53)], 0.004, 18), GOLD[5], 0.45, clip=hm, hot=0.4)
    return p.finish(edge=0.024, edge_col=(30, 12, 6), glow=((255, 210, 110), 34, 0.50), bloom=0.50)


# ---------------------------------------------------------------------------------------------------- the strikes
def blade():
    """Strike, as a Warrior or a Tank throws it: a plain sword brought round, the path its edge took behind it."""
    p = ground(G_STEEL, 34, focus=(0.62, 0.36))
    trail(p, (0.30, 1.00), 0.70, 0.10, 232, 308, PALE, 1)
    sword(p, (0.14, 0.92), (0.86, 0.16), 0.058, 10)
    return p.finish(edge=0.024, edge_col=(6, 8, 30), glow=((150, 180, 255), 28, 0.34), bloom=0.40, stars=[(0.88, 0.13, 0.07)])


def sceptre():
    """Strike, as the Healer throws it: a gold rod brought round, a small sun at its head, light along its path."""
    A, T = (0.14, 0.94), (0.70, 0.30)
    pt = lambda s, o: B.along(A, T, s, o)
    p = ground(G_DUSK, 35, focus=(0.66, 0.32))
    trail(p, (0.34, 1.02), 0.70, 0.09, 236, 300, GOLD, 1)
    rod = B.mask([pt(-0.2, 0.026), pt(0.98, 0.026), pt(0.98, -0.026), pt(-0.2, -0.026)], 0.0015, 3)
    p.form(rod, GOLD, "pillow", r=0.03, lo=0.12, hi=0.92, seam=3.5, under=0.4)
    for k, s in enumerate((0.20, 0.55, 0.92)):
        p.form(B.mask([pt(s, 0.040), pt(s + 0.04, 0.040), pt(s + 0.04, -0.040), pt(s, -0.040)], 0.001, 5 + k), GOLD, "chisel", r=0.015,
               lo=0.2, hi=1.0, seam=2.5, under=0.3)
    head = pt(1.12, 0.0)
    for k in range(8):
        a = math.radians(k * 45 + 22)
        p.glowing(B.mask(B.leaf((head[0] + 0.07 * math.cos(a), head[1] + 0.07 * math.sin(a)),
                                (head[0] + 0.17 * math.cos(a), head[1] + 0.17 * math.sin(a)), 0.030, 0.0, n=4), 0.002, 20 + k),
                  GOLD, r=0.02, lo=0.55, hi=1.0, hot=0.8)
    ball = B.mask(B.blob(head[0], head[1], 0.085, 10, 0.03, 30), 0.002, 30)
    p.glowing(ball, GOLD, r=0.08, lo=0.60, hi=1.0, bands=2, soft=0.5, seam=3.0)
    p.light(B.mask(B.blob(head[0] - 0.02, head[1] - 0.02, 0.035, 8, 0.05, 31), 0, 31), GOLD[6], 0.95, clip=ball, hot=1.0)
    return p.finish(edge=0.024, edge_col=(14, 8, 30), glow=((255, 210, 120), 30, 0.44), bloom=0.48)


# ----------------------------------------------------------------------------------------------------- the Warrior
def heavy_blow():
    """Heavy Blow: a war hammer come down, the ground flashing under it."""
    P0, P1 = (0.86, 0.98), (0.40, 0.36)
    pt = lambda s, o: B.along(P0, P1, s, o)
    p = ground(G_EARTH, 36, focus=(0.38, 0.62), streak=(-60, 0.25))
    burst(p, (0.15, 0.58), 0.24, AMBER, 1, k=9, rot=0.3)
    haft = B.mask([pt(-0.1, 0.028), pt(1.04, 0.028), pt(1.04, -0.028), pt(-0.1, -0.028)], 0.0015, 3)
    p.form(haft, WOOD, "pillow", r=0.03, lo=0.10, hi=0.92, seam=3.5)
    for k, s_ in enumerate((0.10, 0.17, 0.24)):
        p.form(B.mask([pt(s_, 0.036), pt(s_ + 0.045, 0.036), pt(s_ + 0.045, -0.036), pt(s_, -0.036)], 0.001, 4 + k), LEATHER, "pillow",
               r=0.03, lo=0.0, hi=0.72, seam=2.5)
    hd = [pt(0.84, 0.25), pt(1.22, 0.25), pt(1.22, -0.25), pt(0.84, -0.25)]
    head = B.mask(hd, 0.002, 8)
    p.form(head, STEEL, "chisel", r=0.05, lo=0.06, hi=0.90, seam=4.0, under=0.55, edge=(0.014, 0.20, -0.16), grad=(-40, 0.12))
    for k, (s0, s1) in enumerate([(0.86, 0.90), (1.16, 1.20)]):
        p.form(B.mask([pt(s0, 0.27), pt(s1, 0.27), pt(s1, -0.27), pt(s0, -0.27)], 0.001, 10 + k), GOLD, "chisel", r=0.012, lo=0.15, hi=0.95, seam=3.0, under=0.3)
    p.light(B.mask([pt(0.92, 0.22), pt(1.12, 0.22), pt(1.12, 0.17), pt(0.92, 0.17)], 0.0, 12), STEEL[6], 0.5, clip=head)
    chips(p, [(0.30, 0.80, 0.030), (0.12, 0.86, 0.026), (0.42, 0.66, 0.020), (0.06, 0.34, 0.018)], STONE, 70)
    return p.finish(edge=0.024, edge_col=(18, 10, 6), glow=((255, 180, 90), 28, 0.34), bloom=0.42)


def cleave():
    """Cleave: one wide cut across the whole front, two lesser cuts beside it, no weapon: the swing itself."""
    p = ground(G_BLOOD, 37, focus=(0.5, 0.56), streak=(0, 0.22))
    C = (0.50, 1.25)
    for k, (R, th, a0, a1, lo) in enumerate([(0.86, 0.040, 214, 322, 0.20), (0.74, 0.115, 200, 340, 0.30), (0.56, 0.040, 220, 316, 0.20)]):
        m = B.mask(B.arc(C[0], C[1], R - th, R + th, a0, a1, n=14, taper=(1.0, 1.0), bulge=0.3), 0.003, k)
        p.glowing(m, PALE, r=th * 0.8, lo=lo, hi=0.96, bands=3, soft=0.5, hot=0.6)
        if k == 1:
            p.light(B.mask(B.arc(C[0], C[1], R - th * 0.3, R + th * 0.2, a0 + 10, a1 - 10, n=12, taper=(1.0, 1.0)), 0.002, 10), PALE[6], 0.95, clip=m, hot=0.9)
    dots(p, [(0.18, 0.58, 0.016), (0.84, 0.60, 0.016), (0.30, 0.80, 0.012), (0.70, 0.82, 0.012)], RIP, 80)
    return p.finish(edge=0.022, edge_col=(26, 3, 10), glow=((200, 220, 255), 26, 0.36), bloom=0.50)


def shatter():
    """Shatter: a boulder broken by the blow, its pieces flying, the break glowing."""
    p = ground(G_MOSS, 38, focus=(0.5, 0.5), reach=0.70)
    c = (0.50, 0.52)
    burst(p, c, 0.20, AMBER, 1, k=7)
    pieces = [[(0.48, 0.48), (0.30, 0.20), (0.46, 0.14), (0.56, 0.30)], [(0.53, 0.47), (0.62, 0.24), (0.84, 0.28), (0.78, 0.44)],
              [(0.55, 0.55), (0.86, 0.54), (0.80, 0.78), (0.62, 0.74)], [(0.50, 0.57), (0.56, 0.80), (0.40, 0.90), (0.30, 0.74)],
              [(0.46, 0.53), (0.24, 0.70), (0.14, 0.50), (0.28, 0.36)]]
    for k, poly in enumerate(pieces):
        m = B.mask(poly, 0.004, 10 + k)
        p.form(m, EARTH, "chisel", r=0.05, lo=0.08, hi=0.92, edge=(0.014, 0.26, -0.14), seam=4.0, under=0.5)
        p.light(B.mask(B.grow(poly, c[0], c[1], 1.0)[:2] + [B.along(poly[0], poly[1], 0.5, 0.02)], 0, 20 + k), AMBER[4], 0.5, clip=m, hot=0.5)
    p.lay(B.mask(B.grow(pieces[0], 0.4, 0.3, 0.5), 0.002, 30), B.ramp(np.full((N, N), 0.62, np.float32), MOSS))
    chips(p, [(0.16, 0.18, 0.026), (0.88, 0.14, 0.022), (0.90, 0.90, 0.026), (0.12, 0.88, 0.020)], EARTH, 60)
    return p.finish(edge=0.024, edge_col=(10, 14, 8), glow=((255, 170, 80), 26, 0.36), bloom=0.42)


def rally():
    """Rally: a banner raised high and streaming, gold on red."""
    p = ground(G_GOLD, 39, focus=(0.55, 0.40), rays=9)
    pole = B.mask([(0.26, 0.10), (0.30, 0.10), (0.33, 0.98), (0.29, 0.98)], 0.0015, 1)
    p.form(pole, WOOD, "pillow", r=0.025, lo=0.12, hi=0.92, seam=3.5, under=0.4)
    cloth = [(0.30, 0.16), (0.48, 0.12), (0.66, 0.18), (0.86, 0.13), (0.78, 0.33), (0.90, 0.52), (0.70, 0.50), (0.50, 0.58), (0.31, 0.54)]
    cm = B.mask(cloth, 0.003, 2)
    p.form(cm, CLOTH, "soft", r=0.10, lo=0.12, hi=0.90, edge=(0.014, 0.22, -0.12), seam=4.0, under=0.5, grad=(10, -0.20))
    for k, fold in enumerate([[(0.48, 0.12), (0.52, 0.56), (0.47, 0.57), (0.45, 0.13)], [(0.66, 0.18), (0.68, 0.51), (0.63, 0.52), (0.62, 0.18)]]):
        p.shade(B.mask(fold, 0.003, 3 + k), 0.40, clip=cm)
    star = B.mask(B.star(0.47, 0.34, 0.11, 0.045, k=5, rot=0.0), 0.002, 5) * cm
    p.form(star, GOLD, "chisel", r=0.02, lo=0.2, hi=1.0, edge=(0.008, 0.24, -0.2), seam=3.0, under=0.4)
    top = B.mask(B.leaf((0.28, 0.12), (0.28, 0.02), 0.03, 0.0, n=4), 0.0015, 6)
    p.form(top, GOLD, "chisel", r=0.015, lo=0.2, hi=1.0, seam=3.0)
    dots(p, [(0.60, 0.80, 0.016), (0.78, 0.70, 0.012), (0.48, 0.90, 0.012)], AMBER, 40)
    return p.finish(edge=0.024, edge_col=(30, 10, 6), glow=((255, 180, 100), 30, 0.38), bloom=0.40)


def sunder():
    """Sunder: a plate of armour split in two by a bolt of storm, its halves thrown apart."""
    p = ground(G_STORM, 40, focus=(0.5, 0.5), rays=8)
    for k, (dx, poly) in enumerate([(-0.06, [(0.18, 0.22), (0.46, 0.16), (0.42, 0.40), (0.48, 0.58), (0.40, 0.86), (0.22, 0.78), (0.16, 0.50)]),
                                    (0.06, [(0.54, 0.16), (0.82, 0.22), (0.84, 0.50), (0.78, 0.78), (0.60, 0.86), (0.54, 0.62), (0.48, 0.40)])]):
        m = B.mask(B.move(poly, dx, 0.0), 0.003, k)
        p.form(m, STEEL, "chisel", r=0.04, lo=0.08, hi=0.90, edge=(0.014, 0.22, -0.14), seam=4.0, under=0.5, grad=(60, -0.14))
    bolt = [(0.56, -0.04), (0.44, 0.30), (0.56, 0.34), (0.42, 0.66), (0.54, 0.68), (0.40, 1.04), (0.50, 1.04), (0.64, 0.62),
            (0.52, 0.60), (0.66, 0.30), (0.54, 0.26), (0.64, -0.04)]
    bm = B.mask(bolt, 0.002, 5)
    p.glowing(bm, VIOLET, r=0.035, lo=0.55, hi=1.0, bands=2, soft=0.5)
    p.light(B.mask(B.grow(bolt, 0.53, 0.5, 0.45, 1.0), 0.0, 6), VIOLET[6], 0.95, clip=bm, hot=1.0)
    dots(p, [(0.30, 0.10, 0.016), (0.78, 0.92, 0.016), (0.84, 0.10, 0.012)], VIOLET, 50)
    return p.finish(edge=0.024, edge_col=(14, 4, 30), glow=((190, 130, 255), 30, 0.46), bloom=0.50)


def execute():
    """Execute: a great sword driven point down, a crown of red light where it lands."""
    p = ground(((20, 2, 8), (96, 10, 24)), 41, focus=(0.5, 0.78), reach=0.80)
    burst(p, (0.50, 0.86), 0.30, RIP, 1, k=11, rot=0.1)
    sword(p, (0.50, 0.02), (0.50, 0.92), 0.075, 10, guard_k=2.4, cut=0.28)
    return p.finish(edge=0.024, edge_col=(26, 2, 8), glow=((255, 60, 50), 30, 0.46), bloom=0.48)


# --------------------------------------------------------------------------------------------------------- the Tank
def shield_bash():
    """Shield Bash: a round buckler driven forward, the blow flashing where it lands."""
    p = ground(G_EARTH, 42, focus=(0.66, 0.46), streak=(0, 0.30))
    for k, y in enumerate((0.30, 0.48, 0.66)):
        p.behind(B.mask(B.leaf((0.02, y + 0.02), (0.40, y), 0.016, 0.0, n=4), 0.0, 60 + k), (236, 196, 130), 0.45)
    burst(p, (0.80, 0.46), 0.22, AMBER, 1, k=8, rot=0.2)
    c = (0.48, 0.50)
    rim = B.mask(B.blob(c[0], c[1], 0.30, 14, 0.02, 2), 0.002, 2)
    p.form(rim, STEEL, "chisel", r=0.04, lo=0.10, hi=0.95, edge=(0.012, 0.22, -0.16), seam=4.0, under=0.55)
    face = B.mask(B.blob(c[0], c[1], 0.245, 14, 0.02, 3), 0.002, 3)
    p.form(face, WOOD, "soft", r=0.20, lo=0.14, hi=0.86, grad=(60, -0.14), edge=(0.012, 0.12, -0.10))
    for k, a in enumerate((20, 80, 140)):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.shade(B.mask([(c[0] - 0.24 * x - 0.006 * y, c[1] - 0.24 * y + 0.006 * x), (c[0] + 0.24 * x - 0.006 * y, c[1] + 0.24 * y + 0.006 * x),
                        (c[0] + 0.24 * x + 0.006 * y, c[1] + 0.24 * y - 0.006 * x), (c[0] - 0.24 * x + 0.006 * y, c[1] - 0.24 * y - 0.006 * x)], 0, 4 + k), 0.35, clip=face)
    boss = B.mask(B.blob(c[0], c[1], 0.095, 10, 0.03, 8), 0.002, 8)
    p.form(boss, STEEL, "pillow", r=0.095, lo=0.10, hi=1.0, seam=4.0, under=0.5, gloss=(0.975, STEEL[6]))
    for k in range(8):
        a = math.radians(k * 45 + 10)
        p.form(B.mask(B.blob(c[0] + 0.27 * math.cos(a), c[1] + 0.27 * math.sin(a), 0.016, 6, 0.05, 20 + k), 0), GOLD, "pillow", r=0.016,
               lo=0.3, hi=1.0, seam=2.0)
    return p.finish(edge=0.024, edge_col=(18, 10, 6), glow=((255, 190, 110), 28, 0.34), bloom=0.40)


def taunt():
    """Taunt: a target painted on the Tank, red rings round a gold eye: strike here."""
    p = ground(G_BLOOD, 43, focus=(0.5, 0.5), rays=10)
    c = (0.5, 0.52)
    for k, (r, st, lo, hi) in enumerate([(0.36, CLOTH, 0.18, 0.86), (0.28, BONE, 0.40, 0.98), (0.20, CLOTH, 0.22, 0.90), (0.12, BONE, 0.45, 1.0)]):
        m = B.mask(B.blob(c[0], c[1], r, 16, 0.015, k), 0.002, k)
        p.form(m, st, "chisel" if k == 0 else "soft", r=0.03, lo=lo, hi=hi, edge=(0.012, 0.20, -0.12), seam=3.5, under=0.45 if k == 0 else 0.25)
    eye = B.mask(B.blob(c[0], c[1], 0.055, 10, 0.03, 9), 0.002, 9)
    p.form(eye, GOLD, "pillow", r=0.055, lo=0.25, hi=1.0, seam=3.0, gloss=(0.975, GOLD[6]), hot=0.6)
    for k, a in enumerate((225, 315, 45, 135)):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        tip = (c[0] + 0.40 * x, c[1] + 0.40 * y)
        p.glowing(B.mask(B.leaf((c[0] + 0.49 * x, c[1] + 0.49 * y), tip, 0.04, 0.0, n=4), 0.002, 30 + k), AMBER, r=0.02, lo=0.5, hi=1.0)
    return p.finish(edge=0.024, edge_col=(26, 3, 8), glow=((255, 120, 80), 28, 0.38), bloom=0.40)


def bulwark():
    """Bulwark: a breastplate of steel stood like a wall, its gold edges taking the light."""
    p = ground(G_TEAL, 44, focus=(0.5, 0.48), rays=9)
    body = [(0.20, 0.16), (0.38, 0.12), (0.50, 0.20), (0.62, 0.12), (0.80, 0.16), (0.84, 0.38), (0.78, 0.66), (0.70, 0.90), (0.50, 0.94),
            (0.30, 0.90), (0.22, 0.66), (0.16, 0.38)]
    m = B.mask(body, 0.003, 1)
    p.form(m, STEEL, "soft", r=0.16, lo=0.08, hi=0.95, wrap=0.40, edge=(0.016, 0.22, -0.12), seam=4.0, under=0.55, grad=(50, -0.16))
    p.shade(B.mask([(0.50, 0.20), (0.62, 0.12), (0.80, 0.16), (0.84, 0.38), (0.78, 0.66), (0.70, 0.90), (0.50, 0.94)], 0.003, 2), 0.32, clip=m)
    p.light(B.mask([(0.49, 0.22), (0.52, 0.22), (0.52, 0.92), (0.49, 0.92)], 0, 3), STEEL[6], 0.55, clip=m)
    for k, y in enumerate((0.62, 0.74)):
        p.shade(B.mask([(0.24, y), (0.76, y), (0.75, y + 0.016), (0.25, y + 0.016)], 0.001, 4 + k), 0.55, clip=m)
    neck = B.mask([(0.36, 0.14), (0.50, 0.24), (0.64, 0.14), (0.62, 0.20), (0.50, 0.29), (0.38, 0.20)], 0.002, 6)
    p.form(neck, GOLD, "chisel", r=0.015, lo=0.15, hi=0.98, seam=3.0, under=0.35, edge=(0.008, 0.24, -0.2))
    for k, (x, y) in enumerate([(0.24, 0.24), (0.76, 0.24), (0.30, 0.84), (0.70, 0.84)]):
        p.form(B.mask(B.blob(x, y, 0.020, 6, 0.05, 20 + k), 0), GOLD, "pillow", r=0.02, lo=0.2, hi=1.0, seam=2.5, under=0.4)
    return p.finish(edge=0.024, edge_col=(4, 14, 30), glow=((60, 230, 190), 30, 0.34), bloom=0.34)


def slam():
    """Slam: the ground struck so hard it rings: a wave along it and stones thrown up."""
    p = ground(G_EARTH, 45, focus=(0.5, 0.70), reach=0.78)
    c = (0.5, 0.74)
    for k, (r0, r1, lo) in enumerate([(0.40, 0.46, 0.35), (0.26, 0.32, 0.50)]):
        m = B.mask(B.arc(c[0], c[1], r0, r1, 180, 360, n=16, taper=(1.0, 1.0), ry=0.38), 0.003, k)
        p.glowing(m, AMBER, r=0.03, lo=lo, hi=1.0, bands=2, soft=0.5)
    floor = [(-0.04, 0.74), (0.20, 0.76), (0.42, 0.72), (0.58, 0.74), (0.80, 0.72), (1.04, 0.75), (1.04, 1.04), (-0.04, 1.04)]
    fm = B.mask(floor, 0.004, 3)
    p.form(fm, EARTH, "chisel", r=0.05, lo=0.06, hi=0.70, edge=(0.016, 0.30, -0.10), seam=4.0)
    for k, crack in enumerate([[(0.50, 0.74), (0.44, 0.86), (0.48, 0.88), (0.40, 1.02), (0.46, 1.02), (0.54, 0.86), (0.52, 0.84)],
                               [(0.52, 0.76), (0.70, 0.86), (0.84, 0.98), (0.80, 0.86)], [(0.48, 0.76), (0.30, 0.84), (0.14, 0.94), (0.22, 0.84)]]):
        p.glowing(B.mask(crack, 0.002, 4 + k) * fm, AMBER, r=0.01, lo=0.6, hi=1.0)
    for k, (poly) in enumerate([B.blob(0.30, 0.44, 0.07, 6, 0.2, 10), B.blob(0.66, 0.36, 0.085, 6, 0.2, 11), B.blob(0.50, 0.18, 0.06, 5, 0.2, 12),
                                B.blob(0.16, 0.24, 0.04, 5, 0.2, 13), B.blob(0.84, 0.14, 0.04, 5, 0.2, 14)]):
        m = B.mask(poly, 0.003, 20 + k)
        p.form(m, EARTH, "chisel", r=0.03, lo=0.10, hi=0.95, edge=(0.012, 0.3, -0.12), seam=3.5, under=0.5)
    return p.finish(edge=0.024, edge_col=(18, 10, 6), glow=((255, 180, 90), 28, 0.34), bloom=0.42)


def hold_the_line():
    """Hold the Line: three spears planted in a row and a line of light drawn through them."""
    p = ground(G_TEAL, 46, focus=(0.5, 0.52), streak=(0, 0.20))
    for k, x in enumerate((0.25, 0.50, 0.75)):
        shaft = B.mask([(x - 0.018, 0.30), (x + 0.018, 0.30), (x + 0.018, 1.04), (x - 0.018, 1.04)], 0.0015, 10 + k)
        p.form(shaft, WOOD, "pillow", r=0.02, lo=0.12, hi=0.92, seam=3.5, under=0.4)
        hl, hr = B.mask([(x, 0.08), (x - 0.055, 0.26), (x, 0.31)], 0.0015, 20 + k), B.mask([(x, 0.08), (x, 0.31), (x + 0.055, 0.26)], 0.0015, 30 + k)
        both = np.maximum(hl, hr)
        p.under(both, 0.4)
        p.seam(both, 3.5, (6, 16, 30))
        p.facet(hl, STEEL, 0.96, 0.70, 90)
        p.facet(hr, STEEL, 0.46, 0.22, 90)
        p.form(B.mask([(x - 0.03, 0.30), (x + 0.03, 0.30), (x + 0.03, 0.345), (x - 0.03, 0.345)], 0.001, 40 + k), GOLD, "chisel", r=0.012, lo=0.2, hi=1.0, seam=2.5)
    line = B.mask([(0.04, 0.56), (0.96, 0.54), (0.96, 0.62), (0.04, 0.64)], 0.002, 50)
    p.glowing(line, TEAL, r=0.035, lo=0.55, hi=1.0, bands=2, soft=0.5)
    p.light(B.mask([(0.08, 0.585), (0.92, 0.570), (0.92, 0.590), (0.08, 0.605)], 0, 51), TEAL[6], 0.95, clip=line, hot=1.0)
    return p.finish(edge=0.024, edge_col=(4, 14, 30), glow=((60, 230, 190), 30, 0.42), bloom=0.48)


def bastion():
    """Bastion: a tower of stone raised round the party, gold light at its windows."""
    p = ground(G_TEAL, 47, focus=(0.5, 0.40), rays=10, lift=1.1)
    tower = [(0.26, 0.96), (0.30, 0.30), (0.24, 0.30), (0.24, 0.12), (0.33, 0.12), (0.33, 0.19), (0.42, 0.19), (0.42, 0.12), (0.58, 0.12),
             (0.58, 0.19), (0.67, 0.19), (0.67, 0.12), (0.76, 0.12), (0.76, 0.30), (0.70, 0.30), (0.74, 0.96)]
    m = B.mask(tower, 0.003, 1)
    p.form(m, MARBLE, "chisel", r=0.05, lo=0.10, hi=0.90, edge=(0.016, 0.22, -0.14), seam=4.0, under=0.55, grad=(0, -0.24))
    for k, y in enumerate((0.42, 0.56, 0.70, 0.84)):
        p.shade(B.mask([(0.25, y), (0.75, y), (0.75, y + 0.012), (0.25, y + 0.012)], 0, 2 + k), 0.45, clip=m)
        for j, x in enumerate((0.38, 0.52, 0.64) if k % 2 == 0 else (0.45, 0.58)):
            p.shade(B.mask([(x, y + 0.012), (x + 0.010, y + 0.012), (x + 0.010, y + 0.14), (x, y + 0.14)], 0, 10 + k * 4 + j), 0.40, clip=m)
    door = B.mask([(0.42, 0.96), (0.42, 0.76), (0.50, 0.68), (0.58, 0.76), (0.58, 0.96)], 0.002, 30)
    p.glowing(door, GOLD, r=0.05, lo=0.55, hi=1.0, seam=3.0)
    for k, (x, y) in enumerate([(0.42, 0.40), (0.58, 0.40)]):
        p.glowing(B.mask([(x - 0.025, y + 0.08), (x - 0.025, y), (x, y - 0.03), (x + 0.025, y), (x + 0.025, y + 0.08)], 0.001, 40 + k), GOLD, r=0.02,
                  lo=0.5, hi=1.0, seam=2.5)
    return p.finish(edge=0.024, edge_col=(4, 14, 30), glow=((255, 220, 140), 32, 0.40), bloom=0.44)


# ------------------------------------------------------------------------------------------------------- the Healer
def mend():
    """Mend: a sprig of two green leaves rising from a bud of light."""
    p = ground(G_LEAF, 48, focus=(0.5, 0.52), rays=9)
    stem = B.mask(B.leaf((0.50, 0.94), (0.50, 0.40), 0.022, 0.03, fat=0.5, n=5), 0.002, 1)
    p.form(stem, LEAF, "pillow", r=0.02, lo=0.15, hi=0.80, seam=3.0, under=0.4)
    for k, (base, tip, bend) in enumerate([((0.49, 0.58), (0.16, 0.30), -0.06), ((0.51, 0.50), (0.84, 0.18), 0.06)]):
        m = B.mask(B.leaf(base, tip, 0.13, bend, fat=0.45, n=7), 0.003, 2 + k)
        p.form(m, LEAF, "soft", r=0.10, lo=0.12, hi=0.95, edge=(0.014, 0.24, -0.12), seam=3.5, under=0.5, grad=(-40, 0.10))
        p.light(B.mask(B.leaf(B.along(base, tip, 0.05), B.along(base, tip, 0.92), 0.010, bend * 0.9, fat=0.4, n=6), 0, 4 + k), LEAF[6], 0.7, clip=m)
    bud = B.mask(B.blob(0.50, 0.36, 0.07, 9, 0.05, 6), 0.002, 6)
    p.glowing(bud, LEAF, r=0.06, lo=0.60, hi=1.0, bands=2, seam=3.0)
    dots(p, [(0.24, 0.64, 0.016), (0.78, 0.60, 0.018), (0.66, 0.82, 0.012), (0.32, 0.84, 0.012), (0.50, 0.16, 0.014)], LEAF, 40)
    return p.finish(edge=0.024, edge_col=(4, 18, 10), glow=((150, 255, 140), 30, 0.40), bloom=0.44)


def smite():
    """Smite: a shaft of light driven down from above, bursting where it strikes."""
    p = ground(G_NAVY, 49, focus=(0.5, 0.78), reach=0.84)
    burst(p, (0.50, 0.80), 0.30, GOLD, 1, k=10, rot=0.2)
    beam = B.mask([(0.40, -0.04), (0.60, -0.04), (0.56, 0.80), (0.44, 0.80)], 0.002, 3)
    p.glowing(beam, GOLD, r=0.08, lo=0.50, hi=1.0, bands=3, soft=0.5)
    p.light(B.mask([(0.475, -0.04), (0.525, -0.04), (0.51, 0.80), (0.49, 0.80)], 0, 4), GOLD[6], 0.95, clip=beam, hot=1.0)
    for k, sg in enumerate((-1, 1)):
        p.glowing(B.mask(B.leaf((0.5 + sg * 0.03, 0.80), (0.5 + sg * 0.36, 0.66), 0.03, 0.0, n=4), 0.002, 6 + k), GOLD, r=0.02, lo=0.5, hi=1.0)
    dots(p, [(0.24, 0.30, 0.016), (0.78, 0.26, 0.014), (0.30, 0.56, 0.012), (0.72, 0.52, 0.012)], GOLD, 40)
    return p.finish(edge=0.022, edge_col=(6, 8, 30), glow=((255, 220, 120), 30, 0.48), bloom=0.55)


def circle():
    """Circle: a ring of green light laid round the party on the ground, motes rising from it."""
    p = ground(((4, 20, 24), (20, 84, 72)), 50, focus=(0.5, 0.62))
    c = (0.5, 0.64)
    back = B.mask(B.arc(c[0], c[1], 0.30, 0.38, 180, 360, n=16, taper=(0.0, 0.0), ry=0.42), 0.002, 1)
    p.glowing(back, LEAF, r=0.03, lo=0.40, hi=0.90, bands=2)
    for k, (x, y0, y1) in enumerate([(0.26, 0.54, 0.36), (0.50, 0.60, 0.30), (0.74, 0.54, 0.36), (0.38, 0.70, 0.50), (0.62, 0.70, 0.50)]):
        p.glowing(B.mask(B.leaf((x, y0), (x, y1), 0.022, 0.0, n=4), 0.0, 10 + k), LEAF, r=0.015, lo=0.5, hi=1.0, hot=0.9)
    front = B.mask(B.arc(c[0], c[1], 0.30, 0.40, 0, 180, n=16, taper=(0.0, 0.0), ry=0.42), 0.002, 2)
    p.glowing(front, LEAF, r=0.04, lo=0.55, hi=1.0, bands=2, seam=3.0)
    p.light(B.mask(B.arc(c[0], c[1], 0.34, 0.36, 20, 160, n=12, taper=(1.0, 1.0), ry=0.42), 0, 3), LEAF[6], 0.95, clip=front, hot=1.0)
    dots(p, [(0.30, 0.14, 0.016), (0.68, 0.10, 0.014), (0.50, 0.30, 0.012)], LEAF, 40)
    return p.finish(edge=0.022, edge_col=(2, 16, 14), glow=((140, 255, 170), 30, 0.44), bloom=0.55)


def ward():
    """Ward: a bubble of pale glass set round an ally, a ring of light at its middle."""
    p = ground(G_DUSK, 51, focus=(0.5, 0.5), rays=8)
    c = (0.5, 0.52)
    ball = B.mask(B.blob(c[0], c[1], 0.36, 18, 0.01, 1), 0.002, 1)
    p.form(ball, LILAC, "pillow", r=0.36, lo=0.06, hi=0.80, wrap=0.5, seam=4.0, under=0.5, soften=8.0)
    inner = B.mask(B.blob(c[0], c[1], 0.30, 18, 0.01, 2), 0.002, 2)
    p.shade(inner, 0.30, clip=ball, tint=(0.4, 0.3, 0.8))
    band_ = B.mask(B.arc(c[0], c[1], 0.30, 0.355, 0, 180, n=14, taper=(0.0, 0.0), ry=0.30), 0.002, 3)
    p.glowing(band_ * ball, LILAC, r=0.02, lo=0.6, hi=1.0)
    p.light(B.mask(B.arc(c[0], c[1], 0.20, 0.29, 196, 262, n=8, taper=(1.0, 1.0), bulge=0.2), 0.002, 4), LILAC[6], 0.95, clip=ball, hot=0.6)
    p.light(B.mask(B.blob(0.62, 0.36, 0.03, 6, 0.1, 5), 0, 5), LILAC[6], 0.8, clip=ball)
    return p.finish(edge=0.024, edge_col=(12, 6, 30), glow=((200, 180, 255), 30, 0.42), bloom=0.44, stars=[(0.80, 0.20, 0.06)])


def sanctuary():
    """Sanctuary: an arch of white stone with light standing in it, steps up to it."""
    p = ground(G_DUSK, 52, focus=(0.5, 0.50), rays=11, lift=1.05)
    outer = [(0.20, 0.90), (0.20, 0.44), (0.26, 0.26), (0.38, 0.14), (0.50, 0.10), (0.62, 0.14), (0.74, 0.26), (0.80, 0.44), (0.80, 0.90)]
    hole = [(0.33, 0.90), (0.33, 0.48), (0.37, 0.34), (0.44, 0.26), (0.50, 0.24), (0.56, 0.26), (0.63, 0.34), (0.67, 0.48), (0.67, 0.90)]
    om, hm = B.mask(outer, 0.003, 1), B.mask(hole, 0.002, 2)
    light = B.mask(B.grow(hole, 0.5, 0.6, 1.0), 0.002, 3)
    p.glowing(light, GOLD, r=0.12, lo=0.55, hi=1.0, bands=3, soft=0.5)
    arch = np.clip(om - hm, 0, 1)
    p.form(arch, MARBLE, "chisel", r=0.04, lo=0.20, hi=0.98, edge=(0.014, 0.24, -0.14), seam=4.0, under=0.5)
    for k, y in enumerate((0.50, 0.66)):
        p.shade(B.mask([(0.20, y), (0.33, y), (0.33, y + 0.012), (0.20, y + 0.012)], 0, 4 + k), 0.45, clip=arch)
        p.shade(B.mask([(0.67, y), (0.80, y), (0.80, y + 0.012), (0.67, y + 0.012)], 0, 6 + k), 0.45, clip=arch)
    key = B.mask([(0.46, 0.09), (0.54, 0.09), (0.53, 0.20), (0.47, 0.20)], 0.002, 8)
    p.form(key, GOLD, "chisel", r=0.014, lo=0.2, hi=1.0, seam=3.0, under=0.4)
    for k, (y, w) in enumerate([(0.90, 0.36), (0.95, 0.42)]):
        p.form(B.mask([(0.5 - w, y), (0.5 + w, y), (0.5 + w, y + 0.05), (0.5 - w, y + 0.05)], 0.002, 10 + k), MARBLE, "chisel", r=0.015,
               lo=0.15, hi=0.9, seam=3.0, under=0.4, edge=(0.008, 0.3, -0.1))
    return p.finish(edge=0.024, edge_col=(10, 6, 28), glow=((255, 226, 150), 34, 0.46), bloom=0.48)


def revival():
    """Revival: two wings of rose and gold raised round a rising flame."""
    p = ground(G_ROSE, 53, focus=(0.5, 0.50), rays=10, lift=1.05)
    for k, sg in enumerate((-1, 1)):
        for j, (ang, ln, wd) in enumerate([(-58, 0.42, 0.070), (-38, 0.44, 0.072), (-18, 0.40, 0.068), (2, 0.34, 0.060)]):
            a = math.radians(ang)
            base = (0.5 + sg * 0.07, 0.58)
            tip = (base[0] + sg * ln * math.cos(a), base[1] + ln * math.sin(a))
            m = B.mask(B.leaf(base, tip, wd, sg * 0.03, fat=0.55, n=6), 0.002, 10 * k + j)
            p.form(m, ROSE, "soft", r=0.05, lo=0.30 + 0.08 * (3 - j), hi=1.0, edge=(0.010, 0.2, -0.12), seam=3.0, under=0.35)
    flame = B.mask(B.leaf((0.50, 0.86), (0.50, 0.22), 0.11, 0.0, fat=0.35, n=7), 0.003, 40)
    p.fire(flame, GOLD, (0.50, 0.66), 0.55, lo=0.35, hi=1.0, bands=3)
    p.light(B.mask(B.leaf((0.50, 0.80), (0.50, 0.46), 0.04, 0.0, fat=0.35, n=6), 0.002, 41), GOLD[6], 0.95, clip=flame, hot=1.0)
    dots(p, [(0.22, 0.84, 0.016), (0.78, 0.84, 0.016), (0.50, 0.10, 0.014)], GOLD, 50)
    return p.finish(edge=0.024, edge_col=(30, 6, 24), glow=((255, 190, 170), 32, 0.46), bloom=0.48)


def daybreak():
    """Daybreak: the sun breaking over a dark horizon, its rays thrown up across the sky."""
    p = ground(((40, 10, 30), (200, 90, 40)), 54, focus=(0.5, 0.66), kind="slab", reach=0.80)
    c = (0.5, 0.68)
    for k in range(9):
        a = math.radians(180 + 10 + k * 20)
        r1 = 0.52 if k % 2 == 0 else 0.42
        p.glowing(B.mask([(c[0] + 0.24 * math.cos(a - 0.07), c[1] + 0.24 * math.sin(a - 0.07)), (c[0] + r1 * math.cos(a), c[1] + r1 * math.sin(a)),
                          (c[0] + 0.24 * math.cos(a + 0.07), c[1] + 0.24 * math.sin(a + 0.07))], 0.0, 10 + k), AMBER, r=0.02, lo=0.55, hi=1.0, hot=0.8)
    sun = B.mask(B.arc(c[0], c[1], 0.0, 0.21, 180, 360, n=16, taper=(0.0, 0.0)), 0.002, 1)
    p.glowing(sun, AMBER, r=0.14, lo=0.55, hi=1.0, bands=3, soft=0.5)
    land = B.mask([(-0.04, 0.68), (0.18, 0.66), (0.36, 0.69), (0.62, 0.67), (0.84, 0.70), (1.04, 0.67), (1.04, 1.04), (-0.04, 1.04)], 0.004, 2)
    p.form(land, LAVA, "soft", r=0.08, lo=0.0, hi=0.50, edge=(0.014, 0.6, 0.0), seam=4.0)
    p.light(B.mask([(0.20, 0.672), (0.80, 0.676), (0.70, 0.70), (0.30, 0.70)], 0.002, 3), AMBER[5], 0.6, clip=land, hot=0.6)
    return p.finish(edge=0.022, edge_col=(30, 8, 20), glow=((255, 180, 90), 30, 0.46), bloom=0.50)


# --------------------------------------------------------------------------------------------------------- the Mage
def explosion():
    """Explosion: a blast with a white heart, its ring of fire thrown out and its debris with it."""
    p = ground(G_FIRE, 55, focus=(0.5, 0.52), rays=12)
    c = (0.5, 0.54)
    ring = B.mask(B.arc(c[0], c[1], 0.36, 0.44, 0, 360, n=24, taper=(0.0, 0.0), ry=0.9), 0.003, 1)
    p.fire(ring, FIRE, c, 0.6, lo=0.25, hi=0.70, bands=2)
    burst(p, c, 0.33, FIRE, 2, k=12, inner=0.5)
    core = B.mask(B.blob(c[0], c[1], 0.09, 10, 0.08, 3), 0.002, 3)
    p.glowing(core, FIRE, r=0.08, lo=0.80, hi=1.0)
    chips(p, [(0.14, 0.16, 0.026), (0.86, 0.18, 0.024), (0.88, 0.86, 0.026), (0.14, 0.86, 0.022)], STONE, 60, lo=0.3, hi=1.0)
    return p.finish(edge=0.022, edge_col=(26, 3, 10), glow=((255, 120, 30), 30, 0.46), bloom=0.55)


def lava_wave():
    """Lava Wave: a wave of molten rock curling over, its crust cracked and burning through."""
    p = ground(G_FIRE, 56, focus=(0.5, 0.60), streak=(0, 0.2))
    wave = [(-0.04, 1.04), (-0.04, 0.70), (0.12, 0.60), (0.28, 0.46), (0.42, 0.28), (0.58, 0.16), (0.76, 0.14), (0.90, 0.22), (0.94, 0.36),
            (0.84, 0.44), (0.74, 0.36), (0.64, 0.38), (0.62, 0.54), (0.72, 0.70), (0.90, 0.80), (1.04, 0.84), (1.04, 1.04)]
    wm = B.mask(wave, 0.004, 1)
    p.fire(wm, FIRE, (0.62, 0.66), 0.7, lo=0.15, hi=0.95, bands=3)
    for k, plate in enumerate([[(0.08, 0.66), (0.22, 0.56), (0.30, 0.66), (0.16, 0.76)], [(0.30, 0.46), (0.42, 0.32), (0.50, 0.40), (0.40, 0.54)],
                               [(0.50, 0.24), (0.66, 0.18), (0.70, 0.26), (0.56, 0.32)], [(0.76, 0.18), (0.90, 0.24), (0.86, 0.34), (0.76, 0.28)],
                               [(0.20, 0.84), (0.40, 0.78), (0.44, 0.92), (0.24, 0.98)], [(0.70, 0.82), (0.88, 0.86), (0.86, 0.96), (0.68, 0.94)]]):
        p.form(B.mask(plate, 0.003, 10 + k) * wm, LAVA, "chisel", r=0.02, lo=0.1, hi=0.9, edge=(0.008, 0.3, -0.1), seam=2.5)
    dots(p, [(0.86, 0.56, 0.016), (0.96, 0.46, 0.012), (0.30, 0.20, 0.014), (0.16, 0.36, 0.012)], FIRE, 50)
    return p.finish(edge=0.022, edge_col=(26, 3, 10), glow=((255, 90, 20), 28, 0.44), bloom=0.50)


def earth_armor():
    """Earth Armor: a shield of hewn stone grown over an ally, moss at its rim, a green stone at its heart."""
    p = ground(G_MOSS, 57, focus=(0.5, 0.5), rays=8)
    S0 = [(0.20, 0.18), (0.50, 0.10), (0.80, 0.18), (0.82, 0.52), (0.70, 0.78), (0.50, 0.92), (0.30, 0.78), (0.18, 0.52)]
    for k, poly in enumerate([[(0.20, 0.18), (0.50, 0.10), (0.48, 0.48), (0.18, 0.50)], [(0.52, 0.10), (0.80, 0.18), (0.82, 0.50), (0.52, 0.46)],
                              [(0.18, 0.54), (0.48, 0.52), (0.48, 0.90), (0.30, 0.78)], [(0.52, 0.50), (0.82, 0.54), (0.70, 0.78), (0.52, 0.92)]]):
        m = B.mask(poly, 0.005, k) * B.mask(S0, 0.003, 9)
        p.form(m, EARTH, "chisel", r=0.05, lo=0.08 if k % 2 else 0.20, hi=0.86 if k % 2 else 0.98, edge=(0.014, 0.24, -0.14), seam=4.0, under=0.45)
    for k, (x, y, r) in enumerate([(0.24, 0.20, 0.05), (0.76, 0.22, 0.045), (0.24, 0.62, 0.04), (0.50, 0.88, 0.045)]):
        p.form(B.mask(B.blob(x, y, r, 7, 0.2, 20 + k), 0.002, 20 + k), MOSS, "soft", r=0.03, lo=0.3, hi=1.0, seam=2.5)
    gem = B.mask(B.blob(0.50, 0.50, 0.075, 6, 0.04, 30, rot=0.5), 0.002, 30)
    p.form(gem, LEAF, "chisel", r=0.03, lo=0.3, hi=1.0, seam=3.5, under=0.4, gloss=(0.97, LEAF[6]), hot=0.6)
    return p.finish(edge=0.024, edge_col=(6, 14, 6), glow=((160, 230, 110), 28, 0.34), bloom=0.40)


def black_hole():
    """Black Hole: a heart of nothing, and round it a disc of storm light that it winds in; blocks of the ground hang in the air and fall towards it. (Dec 24: the middle
    was grey and the arms white; now the middle is black, the arms violet, and only the edge of the heart is bright.)"""
    p = ground(G_STORM, 58, focus=(0.5, 0.5), rays=7)
    c = (0.5, 0.5)
    def arm(a0, sweep, r0, r1, w0, w1, n=22):                # it winds in from r0 to r1, and widens as it does
        out, inn = [], []
        for i in range(n + 1):
            t = i / n
            a, r, w = math.radians(a0 + sweep * t), r0 + (r1 - r0) * t, w0 + (w1 - w0) * t ** 0.8
            out.append((c[0] + (r + w / 2) * math.cos(a), c[1] + (r + w / 2) * math.sin(a)))
            inn.append((c[0] + (r - w / 2) * math.cos(a), c[1] + (r - w / 2) * math.sin(a)))
        return out + inn[::-1]

    p.lay(B.mask(B.blob(c[0], c[1], 0.375, 26, 0.02, 9), 0.0, 9), np.zeros((N, N, 3), np.float32) + np.array([0.075, 0.018, 0.17], np.float32))       # the dark the arms wind through
    for k in range(5):
        m = B.mask(arm(72 * k, 172, 0.455, 0.232, 0.014, 0.100), 0.002, 10 + k)
        p.glowing(m, VIOLET, r=0.042, lo=0.16, hi=0.60 + 0.05 * (k % 2), bands=3, hot=0.14, seam=3.0)
    for k in range(5):                                       # the light that runs down each of them
        m = B.mask(arm(72 * k + 60, 118, 0.375, 0.232, 0.006, 0.034), 0.0, 30 + k)
        p.glowing(m, VIOLET, r=0.020, lo=0.55, hi=0.94, hot=0.30)
    ring = B.mask(B.arc(c[0], c[1], 0.160, 0.196, 0, 360, n=28, taper=(0.0, 0.0)), 0.0, 20)
    p.glowing(ring, VIOLET, r=0.014, lo=0.70, hi=1.0, hot=0.45)
    hole = B.mask(B.blob(c[0], c[1], 0.166, 22, 0.006, 21), 0.0, 21)
    p.lay(hole, np.zeros((N, N, 3), np.float32) + np.array([0.012, 0.0, 0.028], np.float32))
    p.hot = p.hot * (1 - hole)
    for k, (x, y, r, t) in enumerate([(0.17, 0.24, 0.062, 20), (0.85, 0.30, 0.050, 50), (0.80, 0.80, 0.066, 12), (0.20, 0.78, 0.044, 35)]):       # blocks on their way in
        a = math.radians(t)
        sq = [(x + r * (sx * math.cos(a) - sy * math.sin(a)), y + r * (sx * math.sin(a) + sy * math.cos(a))) for sx, sy in ((-1, -0.9), (0.9, -1), (1, 0.9), (-0.9, 1))]
        p.form(B.mask(sq, 0.002, 40 + k), STONE, "chisel", r=0.030, lo=0.16, hi=0.92, seam=3.0, under=0.4, edge=(0.010, 0.22, -0.14))
    return p.finish(edge=0.022, edge_col=(14, 4, 30), glow=((150, 84, 255), 30, 0.42), bloom=0.16)


def grit():
    """Grit (the Tank's power): a heart of iron, cracked once and mended in gold, that holds."""
    p = ground(G_EARTH, 59, focus=(0.5, 0.5), rays=9)
    heart = [(0.50, 0.30), (0.40, 0.18), (0.26, 0.18), (0.16, 0.30), (0.16, 0.46), (0.26, 0.62), (0.50, 0.88), (0.74, 0.62), (0.84, 0.46),
             (0.84, 0.30), (0.74, 0.18), (0.60, 0.18)]
    m = B.mask(heart, 0.003, 1)
    p.form(m, STEEL, "soft", r=0.16, lo=0.06, hi=0.92, wrap=0.4, edge=(0.016, 0.22, -0.12), seam=4.0, under=0.55, grad=(50, -0.16))
    crack = [(0.50, 0.30), (0.46, 0.42), (0.55, 0.50), (0.46, 0.62), (0.52, 0.74), (0.50, 0.88), (0.555, 0.74), (0.50, 0.62), (0.59, 0.50),
             (0.50, 0.42), (0.54, 0.30)]
    p.form(B.mask(crack, 0.0, 2) * m, GOLD, "chisel", r=0.012, lo=0.3, hi=1.0, seam=2.5, hot=0.5)
    for k, (x, y) in enumerate([(0.27, 0.30), (0.73, 0.30), (0.26, 0.48), (0.74, 0.48), (0.38, 0.68), (0.62, 0.68)]):
        p.form(B.mask(B.blob(x, y, 0.020, 6, 0.05, 20 + k), 0), STEEL, "pillow", r=0.02, lo=0.3, hi=1.0, seam=2.5, under=0.4)
    p.light(B.mask([(0.24, 0.24), (0.38, 0.22), (0.30, 0.34), (0.22, 0.40)], 0.003, 30), STEEL[6], 0.45, clip=m)
    return p.finish(edge=0.024, edge_col=(18, 10, 6), glow=((255, 200, 120), 28, 0.36), bloom=0.40)


# ------------------------------------------------------------------------------------------- a card's mark by its tag
def _mark(g, seed, glow, edge_col):
    """A card's ground: the tag's hue, a ring of light behind the mark so a card reads as a card, not as a move."""
    p = ground(g, seed, focus=(0.5, 0.5), rays=12, lift=0.9)
    ring = B.mask(B.arc(0.5, 0.5, 0.36, 0.40, 0, 360, n=28, taper=(0.0, 0.0)), 0.0, seed)
    p.behind(ring, tuple(min(1.0, c / 255 * 1.2) * 255 for c in glow), 0.35)
    return p, dict(edge=0.024, edge_col=edge_col, glow=(glow, 26, 0.40), bloom=0.45)


def card_fire():
    p, f = _mark(G_FIRE, 60, (255, 110, 30), (26, 3, 10))
    m = B.masks([B.leaf((0.50, 0.84), (0.46, 0.14), 0.20, -0.04, fat=0.30, n=7, hook=0.04), B.leaf((0.40, 0.82), (0.26, 0.42), 0.08, 0.0, n=5),
                 B.leaf((0.60, 0.82), (0.74, 0.40), 0.08, 0.0, n=5)], 0.003, 1)
    p.fire(m, FIRE, (0.50, 0.74), 0.62, lo=0.15, hi=1.0, bands=3, sy=0.8)
    return p.finish(**f)


def card_ice():
    p, f = _mark(G_ICE, 61, (90, 170, 255), (5, 7, 36))
    for k in range(3):
        a = math.radians(90 + k * 60)
        dx, dy = 0.34 * math.cos(a), 0.34 * math.sin(a)
        m = B.mask(B.leaf((0.5 - dx, 0.5 - dy), (0.5 + dx, 0.5 + dy), 0.045, 0.0, fat=0.5, n=4), 0.002, k)
        p.facet(m, ICE, 0.95, 0.45, 45 + k * 30, edge=(0.008, 0.1, -0.1), seam=3.0, under=0.3)
    p.facet(B.mask(B.blob(0.5, 0.5, 0.07, 6, 0.0, 9, rot=0.52), 0.0, 9), ICE, 1.0, 0.6, 45, seam=3.0)
    return p.finish(**f)


def card_arcane():
    p, f = _mark(G_STORM, 62, (180, 120, 255), (14, 4, 30))
    m = B.mask(B.star(0.5, 0.5, 0.36, 0.09, k=4, rot=0.0), 0.0, 1)
    p.glowing(m, VIOLET, r=0.05, lo=0.45, hi=1.0, bands=3, seam=3.0)
    p.glowing(B.mask(B.star(0.5, 0.5, 0.20, 0.06, k=4, rot=math.pi / 4), 0.0, 2), VIOLET, r=0.03, lo=0.55, hi=1.0)
    return p.finish(**f)


def card_blade():
    p, f = _mark(G_STEEL, 63, (150, 180, 255), (6, 8, 30))
    sword(p, (0.22, 0.80), (0.80, 0.20), 0.055, 1, guard_k=2.2, cut=0.28)
    return p.finish(**f)


def card_guard():
    p, f = _mark(G_TEAL, 64, (60, 230, 190), (4, 14, 30))
    S0 = [(0.26, 0.22), (0.50, 0.15), (0.74, 0.22), (0.74, 0.54), (0.50, 0.86), (0.26, 0.54)]
    p.form(B.mask(S0, 0.002, 1), STEEL, "chisel", r=0.03, lo=0.1, hi=0.98, edge=(0.012, 0.22, -0.16), seam=3.5, under=0.45)
    F = B.grow(S0, 0.5, 0.5, 0.74)
    p.facet(B.mask(F[:2] + [(0.5, 0.79), F[5]], 0.002, 2), TEAL, 0.80, 0.5, 70, seam=3.5)
    p.facet(B.mask(F[1:5], 0.002, 3), TEAL, 0.44, 0.2, 70, seam=3.5)
    return p.finish(**f)


def card_mend():
    p, f = _mark(G_LEAF, 65, (150, 255, 140), (4, 18, 10))
    drop = B.mask(B.leaf((0.50, 0.82), (0.50, 0.14), 0.22, 0.0, fat=0.30, n=8), 0.002, 1)
    p.form(drop, LEAF, "pillow", r=0.2, lo=0.15, hi=0.95, wrap=0.45, seam=3.5, under=0.45, gloss=(0.975, LEAF[6]))
    m = B.mask(B.leaf((0.50, 0.70), (0.58, 0.40), 0.07, 0.03, n=5), 0.002, 2)
    p.light(m, LEAF[6], 0.6, clip=drop)
    return p.finish(**f)


def card_light():
    p, f = _mark(G_GOLD, 66, (255, 220, 120), (30, 12, 6))
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        p.glowing(B.mask([(0.5 + 0.17 * math.cos(a - 0.2), 0.5 + 0.17 * math.sin(a - 0.2)), (0.5 + 0.36 * math.cos(a), 0.5 + 0.36 * math.sin(a)),
                          (0.5 + 0.17 * math.cos(a + 0.2), 0.5 + 0.17 * math.sin(a + 0.2))], 0.0, 10 + k), GOLD, r=0.02, lo=0.55, hi=1.0)
    sun = B.mask(B.blob(0.5, 0.5, 0.16, 14, 0.02, 1), 0.002, 1)
    p.glowing(sun, GOLD, r=0.14, lo=0.6, hi=1.0, bands=3, seam=3.0)
    return p.finish(**f)


def card_fate():
    """Fate: the die itself, a d20 seen face on, a gold face to the light."""
    p, f = _mark(G_DUSK, 67, (200, 160, 255), (12, 6, 30))
    c, R = (0.5, 0.5), 0.34
    hexa = [(c[0] + R * math.cos(math.radians(a)), c[1] + R * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    tri = [(c[0] + R * 0.56 * math.cos(math.radians(a)), c[1] + R * 0.56 * math.sin(math.radians(a))) for a in (-90, 30, 150)]
    whole = B.mask(hexa, 0.002, 1)
    p.seam(whole, 4.0, (12, 6, 30))
    p.under(whole, 0.45)
    for k in range(6):
        a, b = hexa[k], hexa[(k + 1) % 6]
        t = tri[((k + 1) // 2) % 3]
        mid = ((a[0] + b[0] + t[0]) / 3, (a[1] + b[1] + t[1]) / 3)
        v = 0.50 + 0.38 * toward_light(c, mid)
        p.facet(B.mask([a, b, t], 0.0015, 10 + k), LILAC, v, v - 0.18, 45)
    for k in range(3):
        a, t, b = hexa[(2 * k) % 6], tri[k], tri[(k + 1) % 3]
        v = 0.50 + 0.36 * toward_light(c, ((a[0] + t[0] + b[0]) / 3, (a[1] + t[1] + b[1]) / 3))
        p.facet(B.mask([t, a if False else hexa[(2 * k + 1) % 6], b], 0.0015, 20 + k), LILAC, v, v - 0.14, 45)
    p.form(B.mask(tri, 0.0015, 30), GOLD, "chisel", r=0.03, lo=0.25, hi=1.0, edge=(0.008, 0.24, -0.2), seam=3.0)
    return p.finish(**f)


def card_shield():
    p, f = _mark(G_EARTH, 68, (255, 190, 110), (18, 10, 6))
    c = (0.5, 0.5)
    p.form(B.mask(B.blob(c[0], c[1], 0.30, 14, 0.02, 1), 0.002, 1), STEEL, "chisel", r=0.035, lo=0.1, hi=0.95, edge=(0.012, 0.22, -0.16), seam=4.0, under=0.5)
    p.form(B.mask(B.blob(c[0], c[1], 0.24, 14, 0.02, 2), 0.002, 2), WOOD, "soft", r=0.2, lo=0.14, hi=0.86, grad=(60, -0.14))
    p.form(B.mask(B.blob(c[0], c[1], 0.09, 10, 0.03, 3), 0.002, 3), STEEL, "pillow", r=0.09, lo=0.1, hi=1.0, seam=3.5, gloss=(0.975, STEEL[6]))
    return p.finish(**f)


def card_taunt():
    p, f = _mark(G_BLOOD, 69, (255, 120, 80), (26, 3, 8))
    for k, (r, st, lo, hi) in enumerate([(0.30, CLOTH, 0.18, 0.86), (0.21, BONE, 0.40, 0.98), (0.12, CLOTH, 0.22, 0.90)]):
        p.form(B.mask(B.blob(0.5, 0.5, r, 16, 0.015, k), 0.002, k), st, "soft", r=0.03, lo=lo, hi=hi, edge=(0.012, 0.2, -0.12), seam=3.5, under=0.3)
    p.form(B.mask(B.blob(0.5, 0.5, 0.05, 10, 0.03, 9), 0.002, 9), GOLD, "pillow", r=0.05, lo=0.25, hi=1.0, seam=3.0)
    return p.finish(**f)


def card_bow():
    p, f = _mark(((6, 24, 12), (34, 100, 38)), 70, (120, 230, 110), (4, 16, 10))
    bow = B.mask(B.arc(0.62, 0.5, 0.34, 0.38, 120, 240, n=12, taper=(0.6, 0.6)), 0.002, 1)
    p.form(bow, WOOD, "pillow", r=0.02, lo=0.12, hi=0.95, seam=3.5, under=0.45)
    top, bot = (0.62 + 0.36 * math.cos(math.radians(240)), 0.5 + 0.36 * math.sin(math.radians(240))), (0.62 + 0.36 * math.cos(math.radians(120)), 0.5 + 0.36 * math.sin(math.radians(120)))
    p.lay(B.mask([(top[0] - 0.004, top[1]), (top[0] + 0.004, top[1]), (bot[0] + 0.004, bot[1]), (bot[0] - 0.004, bot[1])], 0, 2), np.ones((N, N, 3), np.float32) * 0.92)
    p.form(B.mask([(0.18, 0.49), (0.82, 0.49), (0.82, 0.51), (0.18, 0.51)], 0.0, 3), WOOD, "pillow", r=0.01, lo=0.3, hi=0.95, seam=2.5)
    p.facet(B.mask([(0.82, 0.45), (0.90, 0.50), (0.82, 0.55)], 0.0, 4), STEEL, 0.9, 0.4, 90, seam=2.5)
    p.facet(B.mask([(0.16, 0.44), (0.24, 0.49), (0.24, 0.51), (0.16, 0.56), (0.20, 0.50)], 0.0, 5), BLOOD, 0.8, 0.4, 90, seam=2.5)
    return p.finish(**f)


def card_hunt():
    """Hunt: a track in the earth, a paw's four toes and its pad."""
    p, f = _mark(G_EARTH, 71, (255, 200, 120), (18, 10, 6))
    p.form(B.mask(B.blob(0.5, 0.62, 0.15, 9, 0.06, 1, ry=0.12), 0.002, 1), FUR, "soft", r=0.1, lo=0.2, hi=0.95, seam=3.5, under=0.45)
    for k, (x, y) in enumerate([(0.30, 0.42), (0.42, 0.30), (0.58, 0.30), (0.70, 0.42)]):
        p.form(B.mask(B.blob(x, y, 0.06, 8, 0.05, 2 + k, ry=0.075), 0.002, 2 + k), FUR, "soft", r=0.06, lo=0.2, hi=0.95, seam=3.5, under=0.45)
    return p.finish(**f)


def card_mark():
    """Mark: a quarry's mark, a ring cut by four ticks with a point at its middle."""
    p, f = _mark(G_BLOOD, 72, (255, 150, 90), (26, 3, 8))
    ring = B.mask(B.arc(0.5, 0.5, 0.22, 0.29, 0, 360, n=24, taper=(0.0, 0.0)), 0.0, 1)
    p.glowing(ring, AMBER, r=0.03, lo=0.45, hi=1.0, bands=2, seam=3.0)
    for k, a in enumerate((0, 90, 180, 270)):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.glowing(B.mask(B.leaf((0.5 + 0.40 * x, 0.5 + 0.40 * y), (0.5 + 0.16 * x, 0.5 + 0.16 * y), 0.035, 0.0, n=4), 0.0, 10 + k), AMBER, r=0.02, lo=0.5, hi=1.0)
    p.glowing(B.mask(B.blob(0.5, 0.5, 0.04, 8, 0.03, 20), 0.0, 20), RIP, r=0.03, lo=0.6, hi=1.0)
    return p.finish(**f)


# ------------------------------------------------------------------------------------------------- the Ranger (night K2)
# Her class cell, her six skills and her power (Dec 16, night K2): wood browns, fletching greens, steel heads; Skyfall
# dark blue and white. Her Strike keeps paint3.arrow (Skill_Shot), so none of these is one arrow on green through rings.
FLETCH = [(6, 26, 14), (16, 62, 24), (34, 104, 30), (72, 150, 40), (126, 196, 66), (190, 232, 120), (240, 255, 210)]
NIGHT = [(4, 6, 22), (10, 16, 46), (20, 32, 82), (40, 60, 128), (80, 108, 180), (150, 180, 232), (228, 238, 255)]
G_FOREST = ((6, 20, 12), (30, 84, 40))
G_NIGHT = ((3, 4, 16), (18, 28, 76))


def shaft(p, tail, tip, seed, w=0.017, head=0.19, hw=0.085, vane=0.24, vw=0.085, fletch=FLETCH, headc=STEEL, nock=True,
          glow_head=None, vanes=True):
    """An arrow from its nock (tail) to its point (tip), in the manner of paint3.arrow: a wooden shaft, two cut vanes,
    a steel head split along its spine so the light takes one half. Sizes are in the picture's units."""
    L = math.hypot(tip[0] - tail[0], tip[1] - tail[1])
    pt = lambda s, o: B.along(tail, tip, s, o)
    hs = 1 - head / L                                       # where the head starts
    sh = B.mask([pt(0.0, w), pt(hs + 0.01, w), pt(hs + 0.01, -w), pt(0.0, -w)], 0.0015, seed)
    p.form(sh, WOOD, "pillow", r=0.02, lo=0.15, hi=0.95, seam=3.5, under=0.4)
    if vanes:
        v = vane / L
        for k, sg in enumerate((1, -1)):
            m = B.mask([pt(0.02, w * 0.7 * sg), pt(0.0, vw * sg), pt(v * 0.45, vw * 1.08 * sg), pt(v * 0.55, vw * 0.80 * sg),
                        pt(v * 0.80, vw * 1.02 * sg), pt(v, w * 0.7 * sg)], 0.002, seed + 2 + k)
            lit_side = toward_light(pt(v / 2, 0), pt(v / 2, vw * sg)) > 0
            p.facet(m, fletch, 0.86 if lit_side else 0.46, 0.60 if lit_side else 0.22, 90, edge=(0.008, 0.12, -0.10), seam=3.0, under=0.3)
            for j, s_ in enumerate((0.30, 0.62, 0.86)):
                s_ *= v
                p.shade(B.mask([pt(s_, w * sg), pt(s_ - 0.12 * v, vw * 0.95 * sg), pt(s_ - 0.09 * v, vw * sg), pt(s_ + 0.03 * v, w * sg)], 0,
                               seed + 6 + j + 3 * k), 0.30, clip=m)
    if nock:
        p.form(B.mask([pt(-0.01, w * 1.05), pt(0.035, w * 1.05), pt(0.035, -w * 1.05), pt(-0.01, -w * 1.05)], 0.001, seed + 12), GOLD,
               "pillow", r=0.02, lo=0.2, hi=0.9, seam=2.5)
    tipp, neck, bl, br = pt(1.0, 0.0), pt(hs, 0.0), pt(hs - 0.05 * head / L, -hw), pt(hs - 0.05 * head / L, hw)
    if glow_head:
        p.behind(B.blur(B.mask(B.blob(*pt(1 - 0.45 * head / L, 0.0), head * 0.95, 10, 0.1, seed + 13), 0), 14), glow_head, 0.75)
    hl, hd = B.mask([neck, bl, tipp], 0.002, seed + 14), B.mask([neck, tipp, br], 0.002, seed + 15)
    hm = np.maximum(hl, hd)
    p.under(hm, 0.4)
    p.seam(hm, 3.5, (10, 14, 30))
    up = toward_light(pt(hs, 0.0), pt(hs, -hw)) > 0
    p.facet(hl, headc, 0.94 if up else 0.42, 0.70 if up else 0.18, 90, edge=(0.010, 0.10 if up else 0.0, -0.06))
    p.facet(hd, headc, 0.42 if up else 0.94, 0.18 if up else 0.70, 90, edge=(0.010, 0.0 if up else 0.10, -0.06))
    p.light(B.mask([pt(hs + 0.01, -0.005), pt(hs + 0.01, 0.005), tipp], 0, seed + 16), headc[6], 0.9, clip=hm)
    p.form(B.mask([pt(hs - 0.03, w * 1.6), pt(hs + 0.012, w * 1.6), pt(hs + 0.012, -w * 1.6), pt(hs - 0.03, -w * 1.6)], 0.001, seed + 17),
           LEATHER, "pillow", r=0.02, lo=0.1, hi=0.8, seam=2.5)
    return hm


def ranger_class():
    """The Ranger: a recurve bow drawn to full, an arrow on the string aimed to the upper right, on forest green."""
    p = ground(G_FOREST, 81, focus=(0.56, 0.44), rays=9, streak=(-45, 0.16))
    d = (math.cos(math.radians(-45)), math.sin(math.radians(-45)))
    G, R = (0.54, 0.46), 0.50
    O = (G[0] - R * d[0], G[1] - R * d[1])
    a0, a1 = -45 - 58, -45 + 58
    tip = lambda a, r=R: (O[0] + r * math.cos(math.radians(a)), O[1] + r * math.sin(math.radians(a)))
    t1, t2 = tip(a0), tip(a1)
    N_ = (G[0] - 0.42 * d[0], G[1] - 0.42 * d[1])                       # the nock point, drawn back
    for k, (a, b) in enumerate([(t1, N_), (N_, t2)]):                    # the string, behind the bow's limbs
        m = B.mask([B.along(a, b, 0, 0.010), B.along(a, b, 1, 0.010), B.along(a, b, 1, -0.010), B.along(a, b, 0, -0.010)], 0, 5 + k)
        p.form(m, BONE, "pillow", r=0.01, lo=0.55, hi=1.0, seam=2.5)
    limb = B.mask(B.arc(O[0], O[1], R - 0.052, R + 0.052, a0, a1, n=16, taper=(0.70, 0.70), bulge=0.12), 0.002, 1)
    p.behind(B.blur(limb, 9), (150, 240, 130), 0.35)
    p.form(limb, WOOD, "pillow", r=0.03, lo=0.12, hi=0.98, seam=4.0, under=0.5, gloss=(0.975, WOOD[6]))
    for k, a in enumerate((a0, a1)):                                     # the tips, capped in gold
        p.form(B.mask(B.blob(*tip(a), 0.030, 7, 0.05, 20 + k), 0.001, 20 + k), GOLD, "pillow", r=0.03, lo=0.2, hi=1.0, seam=3.0, under=0.4)
    grip = B.mask(B.arc(O[0], O[1], R - 0.066, R + 0.066, -45 - 9, -45 + 9, n=4, taper=(0, 0)), 0.001, 30)
    p.form(grip, LEATHER, "pillow", r=0.02, lo=0.1, hi=0.85, seam=3.0, under=0.4)
    for k, aa in enumerate((-51, -45, -39)):
        p.shade(B.mask(B.arc(O[0], O[1], R - 0.066, R + 0.066, aa - 0.6, aa + 0.6, n=2, taper=(0, 0)), 0, 31 + k), 0.45, clip=grip)
    shaft(p, N_, (N_[0] + 0.80 * d[0], N_[1] + 0.80 * d[1]), 40, w=0.020, head=0.17, hw=0.080, vane=0.19, vw=0.075)
    return p.finish(edge=0.024, edge_col=(4, 16, 8), glow=((140, 240, 120), 30, 0.38), bloom=0.40, stars=[(0.86, 0.15, 0.06)])


def aimed_shot():
    """Aimed Shot: one arrow flying level to the right, its head lit white-gold, the air drawn in long lines behind."""
    p = ground(G_GOLD, 82, focus=(0.80, 0.48), rays=10, streak=(0, 0.30))
    for k, (y, x0, ww) in enumerate([(0.32, 0.06, 0.010), (0.66, 0.10, 0.010), (0.40, 0.02, 0.006), (0.58, 0.04, 0.006)]):
        p.behind(B.mask([(x0, y - ww), (0.62, y), (x0, y + ww)], 0.001, 60 + k), (255, 224, 150), 0.55)
    shaft(p, (0.06, 0.52), (0.88, 0.46), 10, w=0.020, head=0.24, hw=0.105, vane=0.26, vw=0.095, headc=PALE, glow_head=(255, 240, 190))
    return p.finish(edge=0.024, edge_col=(30, 12, 6), glow=((255, 214, 120), 30, 0.42), bloom=0.55, stars=[(0.86, 0.465, 0.13)],
                    star_col=(255, 248, 220))


def pinning_shot():
    """Pinning Shot: an arrow driven steeply into the ground through a foe's shadow, which is held there, dazed."""
    p = ground(G_DUSK, 83, focus=(0.46, 0.60), rays=8)
    floor = B.mask([(0.0, 0.60), (1.0, 0.56), (1.0, 0.90), (0.0, 0.90)], 0.004, 1)
    p.behind(floor, (40, 22, 52), 0.65)
    shadow = [(0.10, 0.70), (0.20, 0.62), (0.36, 0.60), (0.44, 0.54), (0.52, 0.56), (0.56, 0.62), (0.74, 0.62), (0.90, 0.68), (0.82, 0.76),
              (0.62, 0.80), (0.40, 0.81), (0.20, 0.78)]
    sm = B.mask(shadow, 0.004, 2)
    p.form(sm, [(4, 2, 12), (10, 6, 24), (20, 12, 40), (34, 20, 60), (54, 34, 86), (80, 56, 116), (120, 96, 160)], "soft", r=0.08, lo=0.0,
           hi=0.45, seam=3.0, edge=(0.010, 0.25, 0.0))
    for k, (x, y) in enumerate([(0.30, 0.68), (0.40, 0.67)]):            # its eyes, wide
        p.glowing(B.mask(B.blob(x, y, 0.022, 6, 0.05, 10 + k, ry=0.014), 0), AMBER, r=0.014, lo=0.55, hi=1.0)
    for k, a in enumerate(range(0, 360, 60)):                              # the dazed ring round the pin
        c = (0.52 + 0.20 * math.cos(math.radians(a)), 0.70 + 0.06 * math.sin(math.radians(a)))
        p.glowing(B.mask(B.star(c[0], c[1], 0.030, 0.008, 4, rot=0.2 * k), 0), LILAC, r=0.012, lo=0.55, hi=1.0)
    crack = B.mask(B.blob(0.52, 0.70, 0.05, 7, 0.2, 30, ry=0.022), 0.002, 30)
    p.form(crack, [(4, 2, 10)] * 3 + [(16, 10, 24)] * 4, "soft", r=0.02, lo=0.0, hi=0.4)
    shaft(p, (0.86, 0.04), (0.52, 0.72), 40, w=0.026, head=0.17, hw=0.095, vane=0.26, vw=0.11)
    return p.finish(edge=0.024, edge_col=(10, 4, 24), glow=((200, 170, 255), 28, 0.34), bloom=0.42)


def arrow_rain():
    """Arrow Rain: five arrows coming down together on the back rank, points down, a little dust where the first land."""
    p = ground(G_EARTH, 84, focus=(0.5, 0.82), rays=0, streak=(80, 0.22))
    rows = [(0.18, 0.06, 0.52), (0.40, -0.02, 0.62), (0.62, 0.10, 0.70), (0.84, 0.00, 0.56), (0.50, 0.30, 0.86)]
    for k, (x, y0, y1) in enumerate(rows):
        tilt = 0.06
        p.behind(B.mask([(x + tilt * 1.6 - 0.006, y0 - 0.12), (x + tilt * (y1 - y0) / 0.6 + 0.0, y1 - 0.20), (x + tilt * 1.6 + 0.006, y0 - 0.12)],
                        0.001, 70 + k), (255, 220, 160), 0.35)
        shaft(p, (x + tilt, y0), (x, y1), 10 + 20 * k, w=0.015, head=0.13, hw=0.058, vane=0.15, vw=0.058)
    dots(p, [(0.44, 0.86, 0.020), (0.57, 0.85, 0.016), (0.38, 0.82, 0.012)], AMBER, 90)
    return p.finish(edge=0.024, edge_col=(20, 10, 6), glow=((255, 200, 120), 28, 0.34), bloom=0.40)


def quarry():
    """Quarry: the hunter's eye opened on her mark, gold with a slit, held in the four corners of a sight."""
    p = ground(G_MOSS, 85, focus=(0.5, 0.5), rays=10)
    eye = [(0.12, 0.50), (0.26, 0.36), (0.42, 0.29), (0.58, 0.29), (0.74, 0.36), (0.88, 0.50), (0.74, 0.64), (0.58, 0.71), (0.42, 0.71),
           (0.26, 0.64)]
    em = B.mask(eye, 0.003, 1)
    p.behind(B.blur(B.mask(B.grow(eye, 0.5, 0.5, 1.18), 0), 10), (220, 240, 150), 0.40)
    p.form(em, BONE, "soft", r=0.10, lo=0.25, hi=0.95, seam=4.0, under=0.5, edge=(0.012, 0.18, -0.10))
    iris = B.mask(B.blob(0.50, 0.50, 0.185, 14, 0.02, 2), 0.002, 2) * em
    p.glowing(iris, AMBER, r=0.13, lo=0.30, hi=1.0, bands=3, soft=0.5, seam=3.0)
    for k in range(12):                                                    # the iris's spokes
        a = math.radians(k * 30 + 8)
        p.shade(B.mask([(0.5 + 0.09 * math.cos(a - 0.05), 0.5 + 0.09 * math.sin(a - 0.05)), (0.5 + 0.17 * math.cos(a), 0.5 + 0.17 * math.sin(a)),
                        (0.5 + 0.09 * math.cos(a + 0.05), 0.5 + 0.09 * math.sin(a + 0.05))], 0, 20 + k), 0.30, clip=iris)
    pupil = B.mask(B.leaf((0.50, 0.335), (0.50, 0.665), 0.05, 0.0, fat=0.5, n=6), 0.001, 3)
    p.lay(pupil, np.ones((N, N, 3), np.float32) * np.array([0.03, 0.02, 0.05], np.float32))
    p.light(B.mask(B.blob(0.44, 0.43, 0.035, 7, 0.05, 4), 0.001, 4), (255, 255, 240), 0.95, clip=em, hot=0.9)
    for k, (cx, cy, sx, sy) in enumerate([(0.10, 0.10, 1, 1), (0.90, 0.10, -1, 1), (0.10, 0.90, 1, -1), (0.90, 0.90, -1, -1)]):
        L = [(cx, cy), (cx + 0.20 * sx, cy), (cx + 0.20 * sx, cy + 0.05 * sy), (cx + 0.05 * sx, cy + 0.05 * sy), (cx + 0.05 * sx, cy + 0.20 * sy),
             (cx, cy + 0.20 * sy)]
        p.glowing(B.mask(L, 0.001, 30 + k), AMBER, r=0.02, lo=0.55, hi=1.0, seam=2.5)
    return p.finish(edge=0.024, edge_col=(6, 16, 8), glow=((230, 220, 120), 30, 0.40), bloom=0.48)


def foe(p, cx, base, h, seed, k=1.0):
    """A foe as a shape against the light: a round head over broad shoulders, cut in dark stone, rimmed on the lit side,
    two red eyes."""
    w = h * 0.58
    body = [(cx - w, base), (cx - w * 0.96, base - h * 0.34), (cx - w * 0.70, base - h * 0.52), (cx - w * 0.22, base - h * 0.58),
            (cx + w * 0.22, base - h * 0.58), (cx + w * 0.70, base - h * 0.52), (cx + w * 0.96, base - h * 0.34), (cx + w, base)]
    shade_ = [(6, 8, 20), (14, 18, 38), (26, 32, 60), (40, 50, 86), (62, 76, 118), (96, 112, 156), (150, 166, 206)]
    m = B.mask(body, 0.003, seed)
    p.form(m, shade_, "soft", r=0.08, lo=0.05, hi=0.70 * k, seam=3.5, under=0.4, edge=(0.012, 0.40, -0.05))
    hd = B.mask(B.blob(cx, base - h * 0.80, h * 0.21, 11, 0.04, seed + 1), 0.002, seed + 1)
    p.form(hd, shade_, "soft", r=0.08, lo=0.05, hi=0.75 * k, seam=3.5, under=0.45, edge=(0.012, 0.40, -0.05))
    for j, sx in enumerate((-1, 1)):
        p.glowing(B.mask(B.blob(cx + sx * h * 0.08, base - h * 0.80, h * 0.035, 6, 0.05, seed + 3 + j, ry=h * 0.022), 0), RIP, r=0.012, lo=0.6, hi=1.0)
    return np.maximum(m, hd)


def piercing_shot():
    """Piercing Shot: one arrow through two foes standing in a line, a white wake where it passed through each."""
    p = ground(G_STEEL, 86, focus=(0.80, 0.50), streak=(0, 0.26))
    foe(p, 0.70, 0.98, 0.56, 1, 0.8)                                       # the one behind
    foe(p, 0.34, 1.04, 0.74, 2, 1.0)                                       # the one in front
    shaft(p, (0.02, 0.62), (0.97, 0.56), 10, w=0.018, head=0.17, hw=0.075, vane=0.20, vw=0.08)
    for k, (x, y) in enumerate([(0.34, 0.605), (0.70, 0.583)]):           # where it went through: a white tear
        b = B.mask(B.star(x, y, 0.085, 0.020, 4, rot=0.785), 0.0, 20 + k)
        p.glowing(b, PALE, r=0.02, lo=0.6, hi=1.0, hot=1.0)
    return p.finish(edge=0.024, edge_col=(6, 8, 26), glow=((150, 200, 255), 28, 0.38), bloom=0.50)


def skyfall():
    """Skyfall, her Signature: a storm of white arrows falling out of a dark sky, a cloud bank over them, light where
    they strike."""
    p = ground(G_NIGHT, 87, focus=(0.5, 0.92), rays=12, lift=1.1)
    rng = np.random.default_rng(87)
    cloud = [(0.0, 0.0), (1.0, 0.0), (1.0, 0.20), (0.88, 0.26), (0.76, 0.22), (0.64, 0.28), (0.50, 0.24), (0.36, 0.29), (0.24, 0.23), (0.12, 0.27),
             (0.0, 0.22)]
    p.behind(B.blur(B.mask(B.grow(cloud, 0.5, 0.0, 1.0, 1.25), 0), 8), (120, 150, 230), 0.35)
    cm = B.mask(cloud, 0.004, 1)
    for k, x in enumerate(np.linspace(0.02, 0.98, 8)):                     # the cloud's knobs
        cm = np.maximum(cm, B.mask(B.blob(x, 0.15 + 0.06 * (k % 2), 0.11, 9, 0.15, 10 + k), 0.003, 10 + k))
    p.form(cm, NIGHT, "soft", r=0.10, lo=0.10, hi=0.85, seam=3.0, edge=(0.014, 0.30, -0.05))
    p.glowing(B.mask(B.blob(0.40, 0.97, 0.26, 12, 0.1, 5, ry=0.07), 0.003, 5), PALE, r=0.05, lo=0.4, hi=1.0, hot=0.8)
    arrows = [(0.12, 0.34, 0.18), (0.30, 0.30, 0.20), (0.70, 0.30, 0.20), (0.88, 0.34, 0.18), (0.18, 0.58, 0.18), (0.80, 0.58, 0.20),
              (0.30, 0.80, 0.14), (0.66, 0.80, 0.14), (0.50, 0.52, 0.56)]      # the last: the great one down the middle
    d = (-0.22, 1.0)
    dn = math.hypot(*d)
    d = (d[0] / dn, d[1] / dn)
    for k, (x, y, L) in enumerate(arrows):
        tail, tip = (x - d[0] * L * 0.5, y - d[1] * L * 0.5), (x + d[0] * L * 0.5, y + d[1] * L * 0.5)
        p.behind(B.mask([B.along(tail, tip, -0.9, 0.004), B.along(tail, tip, 0.2, 0.0), B.along(tail, tip, -0.9, -0.004)], 0.0, 40 + k), (210, 228, 255), 0.55)
        q = 1.8 if L > 0.4 else 1.0
        hs = 1 - 0.10 * q / L
        m = B.mask([B.along(tail, tip, 0.0, 0.016 * q), B.along(tail, tip, hs, 0.016 * q), B.along(tail, tip, hs, 0.042 * q), B.along(tail, tip, 1.0, 0.0),
                    B.along(tail, tip, hs, -0.042 * q), B.along(tail, tip, hs, -0.016 * q), B.along(tail, tip, 0.0, -0.016 * q)], 0.001, 60 + k)
        p.glowing(m, PALE, r=0.016, lo=0.55, hi=1.0, hot=0.9, seam=2.5)
    return p.finish(edge=0.024, edge_col=(2, 4, 18), glow=((160, 200, 255), 30, 0.44), bloom=0.58,
                    stars=[(0.86, 0.40, 0.05), (0.10, 0.66, 0.04)])


def steady():
    """Steady, her power: a held breath. An arrow laid dead level, and under it a level's glass with its bubble set
    in the middle, between two marks."""
    p = ground(G_LEAF, 88, focus=(0.5, 0.62), rays=0, streak=(0, 0.18))     # not teal: Guard, beside it on the bar, is teal
    shaft(p, (0.18, 0.32), (0.94, 0.32), 10, w=0.020, head=0.17, hw=0.078, vane=0.21, vw=0.085)
    tube = [(0.12, 0.60), (0.16, 0.54), (0.84, 0.54), (0.88, 0.60), (0.88, 0.70), (0.84, 0.76), (0.16, 0.76), (0.12, 0.70)]
    frame_ = [(0.06, 0.58), (0.12, 0.48), (0.88, 0.48), (0.94, 0.58), (0.94, 0.72), (0.88, 0.82), (0.12, 0.82), (0.06, 0.72)]
    fm = B.mask(frame_, 0.002, 1)
    p.form(fm, WOOD, "chisel", r=0.03, lo=0.10, hi=0.92, edge=(0.012, 0.22, -0.18), seam=4.0, under=0.5)
    tm = B.mask(tube, 0.002, 2)
    p.glowing(tm, AMBER, r=0.10, lo=0.35, hi=0.95, seam=3.0)
    bub = B.mask(B.blob(0.50, 0.65, 0.085, 12, 0.02, 3, ry=0.060), 0.001, 3)
    p.form(bub, GLASS, "pillow", r=0.06, lo=0.40, hi=1.0, gloss=(0.97, (255, 255, 255)), hot=0.6)
    for k, x in enumerate((0.385, 0.615)):
        p.form(B.mask([(x - 0.012, 0.54), (x + 0.012, 0.54), (x + 0.012, 0.76), (x - 0.012, 0.76)], 0.0, 4 + k), WOOD, "chisel", r=0.01, lo=0.05, hi=0.5)
    return p.finish(edge=0.024, edge_col=(4, 16, 8), glow=((255, 220, 120), 30, 0.38), bloom=0.44)


# ------------------------------------------------------------------------------------------------- the Skald (night K3)
# Her class cell (a lyre), her six skills, her Signature and her power (Dec 17, night K3), with the same brush, cells and
# grounds' recipe as K1's and K2's. Each ground is a hue no piece of the same kind uses: the class cell teal (the five
# others are navy, blood, plum, gold, forest); on her bar at level 11 (Sceptre's dusk, then copper, spring, azure,
# slate, wine, Guard's teal, gold, the potion) no two neighbours share one. Her Strike keeps Skill_Sceptre (the Healer's,
# the kit's other spell Strike): the staff is the Mage's alone. Her Verses are drawn as small gold dice, cut as cubes.
COPPER = [(28, 8, 4), (70, 24, 10), (122, 50, 18), (176, 86, 32), (220, 132, 60), (248, 186, 112), (255, 236, 200)]
SPRING = [(10, 26, 6), (30, 64, 12), (64, 112, 22), (110, 164, 34), (164, 210, 66), (214, 240, 130), (250, 255, 222)]
SLATE = [(4, 6, 14), (12, 18, 32), (26, 36, 56), (46, 60, 86), (76, 94, 124), (122, 142, 172), (196, 210, 232)]
G_SEA = ((3, 22, 28), (16, 112, 112))
G_COPPER = ((28, 8, 4), (138, 58, 18))
G_MAGENTA = ((30, 4, 28), (138, 26, 104))
G_SPRING = ((12, 24, 6), (88, 122, 26))
G_AZURE = ((4, 14, 38), (20, 92, 164))
G_SLATE = ((3, 5, 12), (36, 50, 74))
G_WINE = ((22, 4, 16), (96, 18, 52))


def tube(p, line, widths, stops, seed, kind="pillow", lo=0.12, hi=0.96, **o):
    """A band along a polyline whose half-width changes point by point (a horn, a ribbon)."""
    left, right = [], []
    for i, (x, y) in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        left.append((x + nx * widths[i], y + ny * widths[i]))
        right.append((x - nx * widths[i], y - ny * widths[i]))
    m = B.mask(left + right[::-1], 0.002, seed)
    p.form(m, stops, kind, lo=lo, hi=hi, **o)
    return m


def die(p, c, s, seed, stops=GOLD, rot=0.0, pip=(40, 14, 6)):
    """A small die cut as a cube seen from above a corner: the top face takes the light, the left half of the sides the
    middle, the right the dark; one pip on each face. s: from its middle to a corner."""
    def q(x, y):                                                           # a point of the unturned cube, turned by rot
        ca, sa = math.cos(rot), math.sin(rot)
        return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)
    k = 0.866 * s
    top = [q(0, -s), q(k, -s / 2), q(0, 0), q(-k, -s / 2)]
    lft = [q(-k, -s / 2), q(0, 0), q(0, s), q(-k, s / 2)]
    rgt = [q(0, 0), q(k, -s / 2), q(k, s / 2), q(0, s)]
    whole = B.mask(top[:2] + rgt[2:] + lft[3:], 0.0015, seed)
    p.under(whole, 0.45)
    p.seam(whole, 3.0, tuple(int(v * 0.45) for v in stops[0]))
    for j, (f, v0, v1) in enumerate([(top, 0.95, 0.78), (lft, 0.62, 0.46), (rgt, 0.34, 0.18)]):
        p.facet(B.mask(f, 0.001, seed + 1 + j), stops, v0, v1, 60, edge=(0.006, 0.12, -0.06))
    col = np.ones((N, N, 3), np.float32) * (np.asarray(pip, np.float32) / 255.0)
    for j, (x, y, sx, sy) in enumerate([(0, -s / 2, 0.20, 0.11), (-k / 2, s / 4, 0.11, 0.17), (k / 2, s / 4, 0.11, 0.17)]):
        cx, cy = q(x, y)
        p.lay(B.mask(B.blob(cx, cy, s * sx, 8, 0.02, seed + 10 + j, ry=s * sy, rot=rot), 0.0), col)
    return whole


def d20(p, c, R, stops, seed, face=GOLD, lit=1.0):
    """The d20 as Card_Fate draws it, seen face on: a hexagon of facets round a triangle face. lit < 1 dims it."""
    hexa = [(c[0] + R * math.cos(math.radians(a)), c[1] + R * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    tri = [(c[0] + R * 0.56 * math.cos(math.radians(a)), c[1] + R * 0.56 * math.sin(math.radians(a))) for a in (-90, 30, 150)]
    whole = B.mask(hexa, 0.002, seed)
    p.under(whole, 0.5)
    p.seam(whole, 4.0, tuple(int(v * 0.45) for v in stops[0]))
    for k in range(6):
        a, b = hexa[k], hexa[(k + 1) % 6]
        t = tri[((k + 1) // 2) % 3]
        mid = ((a[0] + b[0] + t[0]) / 3, (a[1] + b[1] + t[1]) / 3)
        v = (0.46 + 0.36 * toward_light(c, mid)) * lit
        p.facet(B.mask([a, b, t], 0.0015, seed + 10 + k), stops, v, v - 0.18, 45)
    for k in range(3):
        a, t, b = hexa[(2 * k + 1) % 6], tri[k], tri[(k + 1) % 3]
        v = (0.46 + 0.34 * toward_light(c, ((a[0] + t[0] + b[0]) / 3, (a[1] + t[1] + b[1]) / 3))) * lit
        p.facet(B.mask([t, a, b], 0.0015, seed + 20 + k), stops, v, v - 0.14, 45)
    p.form(B.mask(tri, 0.0015, seed + 30), face, "chisel", r=0.03, lo=0.25 * lit, hi=1.0 * lit, edge=(0.008, 0.24, -0.2), seam=3.0)
    return whole


def lyre(p, seed, s=1.0, cx=0.5, cy=0.5):
    """A lyre stood upright: a round sound box, two gold arms rising from it and curling out at their tips, a yoke across
    them, four strings. s scales it about (cx, cy)."""
    T = lambda x, y: (cx + (x - 0.5) * s, cy + (y - 0.5) * s)
    TL = lambda pts: [T(*q) for q in pts]
    box = TL([(0.28, 0.66), (0.34, 0.60), (0.66, 0.60), (0.72, 0.66), (0.72, 0.78), (0.64, 0.88), (0.36, 0.88), (0.28, 0.78)])
    for k, sg in enumerate((-1, 1)):                                       # the arms, horns of gold
        line = [T(0.5 + sg * x, y) for x, y in [(0.17, 0.70), (0.24, 0.56), (0.28, 0.42), (0.27, 0.30), (0.22, 0.20), (0.20, 0.13),
                                                 (0.24, 0.07), (0.30, 0.06)]]
        wd = [0.052 * s, 0.054 * s, 0.050 * s, 0.044 * s, 0.038 * s, 0.032 * s, 0.024 * s, 0.012 * s]
        tube(p, line, wd, GOLD, seed + k, "pillow", lo=0.14, hi=1.0, r=0.03 * s, seam=3.5, under=0.45, gloss=(0.975, GOLD[6]))
    yoke = B.mask(TL([(0.20, 0.22), (0.80, 0.22), (0.80, 0.285), (0.20, 0.285)]), 0.002, seed + 3)
    p.form(yoke, WOOD, "chisel", r=0.02, lo=0.14, hi=0.95, edge=(0.010, 0.22, -0.16), seam=3.5, under=0.45)
    for k, x in enumerate((0.40, 0.467, 0.533, 0.60)):                    # the strings: yoke to bridge
        p.form(B.mask(TL([(x - 0.007, 0.27), (x + 0.007, 0.27), (x + 0.007, 0.73), (x - 0.007, 0.73)]), 0.0, seed + 5 + k), BONE, "pillow",
               r=0.01, lo=0.55, hi=1.0, seam=2.0)
    bm = B.mask(box, 0.002, seed + 10)
    p.form(bm, WOOD, "soft", r=0.10 * s, lo=0.10, hi=0.92, edge=(0.012, 0.22, -0.14), seam=4.0, under=0.5, grad=(60, -0.14))
    p.form(B.mask(B.blob(*T(0.5, 0.80), 0.050 * s, 12, 0.03, seed + 11, ry=0.035 * s), 0.001, seed + 11), [(6, 3, 2)] * 3 + [(30, 18, 10)] * 4,
           "soft", r=0.03, lo=0.0, hi=0.5)
    bridge = B.mask(TL([(0.36, 0.70), (0.64, 0.70), (0.64, 0.745), (0.36, 0.745)]), 0.001, seed + 12)
    p.form(bridge, GOLD, "chisel", r=0.012, lo=0.2, hi=1.0, seam=3.0, under=0.4)
    for k, x in enumerate((0.40, 0.467, 0.533, 0.60)):                    # pegs on the yoke
        p.form(B.mask(B.blob(*T(x, 0.25), 0.016 * s, 6, 0.05, seed + 20 + k), 0.0, seed + 20 + k), GOLD, "pillow", r=0.016, lo=0.3, hi=1.0)
    return bm


def skald_class():
    """The Skald: a lyre stood upright, gold arms curling out, on sea teal."""
    p = ground(G_SEA, 91, focus=(0.5, 0.42), rays=10)
    p.behind(B.blur(B.mask(B.blob(0.5, 0.46, 0.34, 14, 0.05, 2), 0), 16), (120, 255, 220), 0.30)
    lyre(p, 10, s=1.02, cx=0.5, cy=0.49)
    return p.finish(edge=0.024, edge_col=(2, 18, 20), glow=((255, 226, 130), 30, 0.40), bloom=0.46, stars=[(0.86, 0.16, 0.06)])


def sound_arcs(p, c, a0, a1, radii, th, stops, seed, hot=0.8):
    """Sound leaving a point: bold arcs, thicker in the middle, each a little fainter outward."""
    for k, r in enumerate(radii):
        m = B.mask(B.arc(c[0], c[1], r - th, r + th, a0, a1, n=10, taper=(0.9, 0.9), bulge=0.25), 0.002, seed + k)
        p.glowing(m, stops, r=th * 0.9, lo=0.45 - 0.08 * k, hi=1.0 - 0.06 * k, hot=hot, seam=2.5)


def war_chant():
    """War Chant: a war horn of ivory banded in gold, its mouth turned to the right and blown hard, its call going out in
    three bold rings."""
    p = ground(G_COPPER, 92, focus=(0.74, 0.48), rays=9)
    C, R = (0.60, 1.06), 0.58
    line = [(C[0] + R * math.cos(math.radians(a)), C[1] + R * math.sin(math.radians(a))) for a in np.linspace(204, 272, 11)]
    end = line[-1]
    mo = (end[0] + 0.03, end[1])
    sound_arcs(p, mo, -58, 58, (0.15, 0.22, 0.29), 0.028, AMBER, 1)
    wd = [0.024 + 0.090 * (i / (len(line) - 1)) ** 1.7 for i in range(len(line))]
    tube(p, line + [mo], wd + [wd[-1] * 1.25], BONE, 10, "pillow", lo=0.18, hi=0.98, r=0.07, seam=4.0, under=0.5, grad=(60, -0.12))
    for k, i in enumerate((2, 5, 8)):                                      # gold bands
        a, b = line[i], line[i + 1]
        w_ = wd[i] * 1.16 + 0.006
        p.form(B.mask([B.along(a, b, -0.10, w_), B.along(a, b, 0.30, w_), B.along(a, b, 0.30, -w_), B.along(a, b, -0.10, -w_)], 0.001, 20 + k),
               GOLD, "chisel", r=0.012, lo=0.2, hi=1.0, seam=2.5, under=0.3)
    ry = wd[-1] * 1.30
    p.form(B.mask(B.blob(mo[0], mo[1], 0.055, 14, 0.02, 30, ry=ry), 0.001, 30), GOLD, "chisel", r=0.03, lo=0.2, hi=1.0, edge=(0.010, 0.22, -0.16),
           seam=3.0, under=0.4)
    p.form(B.mask(B.blob(mo[0] + 0.008, mo[1], 0.034, 12, 0.02, 31, ry=ry * 0.74), 0.001, 31),
           [(16, 4, 2), (34, 12, 4), (60, 24, 8)] + [(96, 44, 14)] * 4, "soft", r=0.04, lo=0.0, hi=0.55)
    p.form(B.mask(B.blob(line[0][0] - 0.006, line[0][1] + 0.004, 0.034, 7, 0.05, 32), 0.001, 32), GOLD, "pillow", r=0.03, lo=0.2, hi=1.0, seam=2.5)
    return p.finish(edge=0.024, edge_col=(26, 8, 4), glow=((255, 180, 90), 30, 0.38), bloom=0.48)


def jeer_mask(p, c, s, seed):
    """A mocking face: a pale mask, eyes squeezed shut in a laugh, mouth wide with its tongue out."""
    T = lambda x, y: (c[0] + x * s, c[1] + y * s)
    face = B.mask(B.blob(*T(0, 0), 0.40 * s, 16, 0.03, seed, ry=0.42 * s), 0.002, seed)
    p.form(face, BONE, "soft", r=0.16 * s, lo=0.18, hi=0.96, wrap=0.4, edge=(0.014, 0.22, -0.12), seam=4.0, under=0.55, grad=(60, -0.16))
    for k, sg in enumerate((-1, 1)):                                       # eyes: upturned arcs, squeezed by laughing
        m = B.mask(B.arc(*T(sg * 0.15, -0.06), 0.085 * s, 0.125 * s, 200, 340, n=8, taper=(0.7, 0.7)), 0.001, seed + 1 + k)
        p.form(m, [(20, 4, 16)] * 3 + [(60, 14, 40)] * 4, "pillow", r=0.02, lo=0.0, hi=0.5)
        p.form(B.mask(B.leaf(T(sg * 0.10, -0.24), T(sg * 0.26, -0.29), 0.020 * s / 0.4 * 0.4, 0.0, n=4), 0.001, seed + 3 + k),
               [(20, 4, 16)] * 3 + [(60, 14, 40)] * 4, "pillow", r=0.01, lo=0.0, hi=0.5)
    mouth = [T(-0.24, 0.10), T(0.24, 0.10), T(0.18, 0.24), T(0.06, 0.30), T(-0.06, 0.30), T(-0.18, 0.24)]
    mm = B.mask(mouth, 0.002, seed + 5)
    p.form(mm, [(14, 2, 10), (40, 6, 22), (70, 12, 34)] + [(90, 20, 44)] * 4, "soft", r=0.05, lo=0.0, hi=0.6, seam=3.0)
    p.form(B.mask([T(-0.21, 0.10), T(0.21, 0.10), T(0.19, 0.15), T(-0.19, 0.15)], 0.001, seed + 6) * mm, BONE, "pillow", r=0.01, lo=0.5, hi=1.0)
    tongue = B.mask([T(-0.11, 0.20), T(0.11, 0.20), T(0.12, 0.36), T(0.06, 0.45), T(-0.06, 0.45), T(-0.12, 0.36)], 0.002, seed + 7)
    p.form(tongue, ROSE, "pillow", r=0.06 * s, lo=0.20, hi=0.92, seam=3.0, under=0.4, gloss=(0.975, ROSE[6]))
    p.shade(B.mask([T(-0.008, 0.24), T(0.008, 0.24), T(0.006, 0.38), T(-0.006, 0.38)], 0.0, seed + 8), 0.5, clip=tongue)
    for k, sg in enumerate((-1, 1)):                                       # cheeks
        p.light(B.mask(B.blob(*T(sg * 0.25, 0.08), 0.06 * s, 8, 0.05, seed + 9 + k, ry=0.04 * s), 0.0), (255, 150, 170), 0.55, clip=face, hot=0.0)
    return face


def jeer():
    """Jeer: a mocking face, eyes squeezed in a laugh and tongue out, its shout hitting hard to the right."""
    p = ground(G_MAGENTA, 93, focus=(0.42, 0.52), rays=8, streak=(0, 0.18))
    for k, (y, L) in enumerate([(0.30, 0.20), (0.50, 0.24), (0.70, 0.20)]):    # the shout's bars, flung to the right
        m = B.mask([(0.70, y - 0.030 + 0.01 * (k - 1)), (0.70 + L, y - 0.05 * (k - 1) - 0.012), (0.70 + L + 0.02, y - 0.05 * (k - 1)),
                    (0.70 + L, y - 0.05 * (k - 1) + 0.012), (0.70, y + 0.030 + 0.01 * (k - 1))], 0.002, 40 + k)
        p.glowing(m, ROSE, r=0.020, lo=0.55, hi=1.0, hot=0.9, seam=2.5)
    jeer_mask(p, (0.42, 0.52), 0.98, 10)
    return p.finish(edge=0.024, edge_col=(26, 2, 22), glow=((255, 140, 210), 30, 0.40), bloom=0.46)


def plus(p, c, r, stops, seed, w=0.36):
    m = B.masks([[(c[0] - r, c[1] - r * w), (c[0] + r, c[1] - r * w), (c[0] + r, c[1] + r * w), (c[0] - r, c[1] + r * w)],
                 [(c[0] - r * w, c[1] - r), (c[0] + r * w, c[1] - r), (c[0] + r * w, c[1] + r), (c[0] - r * w, c[1] + r)]], 0.001, seed)
    p.glowing(m, stops, r=r * 0.30, lo=0.50, hi=1.0, hot=0.9, seam=3.0, under=0.35)
    return m


def rousing_air():
    """Rousing Air: a tune on the wind, one broad bright ribbon sweeping up across the picture, three green crosses of
    mending lifted on it."""
    p = ground(G_SPRING, 94, focus=(0.5, 0.56), rays=10, lift=1.05)
    line = [(0.04 + 0.92 * t, 0.80 - 0.46 * t + 0.13 * math.sin(t * 2 * math.pi)) for t in np.linspace(0, 1, 15)]
    wd = [0.012 + 0.065 * math.sin(math.pi * t) ** 0.8 for t in np.linspace(0, 1, 15)]
    m = None
    for k, (dy, kk) in enumerate([(0.10, 0.55), (0.0, 1.0)]):
        l2 = [(x, y + dy) for x, y in line]
        w2 = [w * (0.55 if k == 0 else 1.0) for w in wd]
        left, right = [], []
        for i, (x, y) in enumerate(l2):
            a, b = l2[max(0, i - 1)], l2[min(len(l2) - 1, i + 1)]
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            nx, ny = -(b[1] - a[1]) / ln, (b[0] - a[0]) / ln
            left.append((x + nx * w2[i], y + ny * w2[i]))
            right.append((x - nx * w2[i], y - ny * w2[i]))
        m = B.mask(left + right[::-1], 0.002, 5 + k)
        p.glowing(m, SPRING, r=0.05 * kk, lo=0.35 + 0.15 * k, hi=1.0, bands=2, soft=0.6, hot=0.7 * kk, seam=2.5)
    for k, (x, y, r) in enumerate([(0.30, 0.38, 0.085), (0.56, 0.22, 0.10), (0.78, 0.52, 0.075)]):
        plus(p, (x, y), r, LEAF, 20 + k)
    dots(p, [(0.16, 0.60, 0.014), (0.44, 0.60, 0.012), (0.88, 0.22, 0.014)], SPRING, 60)
    return p.finish(edge=0.024, edge_col=(8, 20, 4), glow=((200, 255, 150), 30, 0.40), bloom=0.50)


def metronome(p, seed, s=1.0, cx=0.5, cy=0.5, swing=18, ghost=True):
    """A metronome: a tall wooden pyramid, a steel arm on a pivot low in its face, a gold weight up the arm; swing:
    the arm's lean in degrees (to the right), and a faint arm leaning the other way."""
    T = lambda x, y: (cx + (x - 0.5) * s, cy + (y - 0.5) * s)
    body = [T(0.27, 0.86), T(0.42, 0.18), T(0.58, 0.18), T(0.73, 0.86)]
    bm = B.mask(body, 0.002, seed)
    p.form(bm, WOOD, "chisel", r=0.04 * s, lo=0.10, hi=0.94, edge=(0.012, 0.22, -0.16), seam=4.0, under=0.5, grad=(60, -0.12))
    face = B.mask([T(0.36, 0.80), T(0.45, 0.26), T(0.55, 0.26), T(0.64, 0.80)], 0.002, seed + 1)
    p.form(face, [(10, 6, 4), (26, 16, 10), (46, 30, 18), (70, 48, 28), (100, 72, 44), (140, 104, 66), (190, 150, 100)], "soft", r=0.04,
           lo=0.0, hi=0.55)
    for k in range(7):                                                     # the scale's marks
        y = 0.34 + k * 0.06
        w_ = 0.022 + 0.004 * k
        p.form(B.mask([T(0.5 - w_, y), T(0.5 + w_, y), T(0.5 + w_, y + 0.010), T(0.5 - w_, y + 0.010)], 0.0, seed + 2 + k), GOLD, "pillow",
               r=0.01, lo=0.3, hi=0.9)
    base = B.mask([T(0.22, 0.84), T(0.78, 0.84), T(0.80, 0.92), T(0.20, 0.92)], 0.002, seed + 9)
    p.form(base, WOOD, "chisel", r=0.02, lo=0.05, hi=0.75, edge=(0.010, 0.2, -0.16), seam=3.5, under=0.4)
    piv = T(0.5, 0.74)

    def arm(deg, faint):
        a = math.radians(-90 + deg)
        top = (piv[0] + 0.64 * s * math.cos(a), piv[1] + 0.64 * s * math.sin(a))
        w_ = 0.017 * s
        m = B.mask([B.along(piv, top, 0, w_), B.along(piv, top, 1, w_ * 0.7), B.along(piv, top, 1, -w_ * 0.7), B.along(piv, top, 0, -w_)], 0.001,
                   seed + 20 + faint)
        wt = B.along(piv, top, 0.62, 0.0)
        wm = B.mask([B.along(piv, top, 0.55, 0.06 * s), B.along(piv, top, 0.70, 0.045 * s), B.along(piv, top, 0.70, -0.045 * s),
                     B.along(piv, top, 0.55, -0.06 * s)], 0.001, seed + 22 + faint)
        if faint:
            p.behind(np.maximum(m, wm), (170, 220, 255), 0.30)
            return
        p.form(m, STEEL, "pillow", r=0.02, lo=0.2, hi=1.0, seam=3.0, under=0.45)
        p.form(wm, GOLD, "chisel", r=0.02, lo=0.2, hi=1.0, edge=(0.008, 0.24, -0.16), seam=3.0, under=0.45)
        return wt
    if ghost:
        arm(-swing, 1)
        p.behind(B.mask(B.arc(piv[0], piv[1], 0.60 * s, 0.63 * s, -90 - swing, -90 + swing, n=10, taper=(0.6, 0.6)), 0.0), (190, 230, 255), 0.55)
    arm(swing, 0)
    p.form(B.mask(B.blob(*piv, 0.030 * s, 8, 0.05, seed + 30), 0.0), GOLD, "pillow", r=0.03, lo=0.3, hi=1.0, seam=2.5)
    return bm


def tempo():
    """Tempo: a metronome swung over to one side, the beat she sets for one ally, a faint arm where it swings back."""
    p = ground(G_AZURE, 95, focus=(0.5, 0.40), rays=10)
    metronome(p, 10, s=1.0, cx=0.5, cy=0.44, swing=22)
    return p.finish(edge=0.024, edge_col=(2, 10, 30), glow=((150, 210, 255), 30, 0.40), bloom=0.44, stars=[(0.80, 0.16, 0.05)])


def dirge():
    """Dirge: an iron bell tolling low, rimmed with ice, its cold ringing out to both sides."""
    p = ground(G_SLATE, 96, focus=(0.5, 0.48), rays=8)
    for k, sg in enumerate((-1, 1)):
        a0, a1 = (130, 230) if sg < 0 else (-50, 50)
        sound_arcs(p, (0.5, 0.50), a0, a1, (0.38, 0.46), 0.022, ICE, 10 + 5 * k, hot=0.6)
    bell = [(0.20, 0.70), (0.26, 0.64), (0.31, 0.48), (0.33, 0.30), (0.40, 0.20), (0.50, 0.17), (0.60, 0.20), (0.67, 0.30), (0.69, 0.48),
            (0.74, 0.64), (0.80, 0.70)]
    bm = B.mask(bell, 0.002, 1)
    p.form(bm, SLATE, "soft", r=0.14, lo=0.14, hi=0.98, wrap=0.4, edge=(0.014, 0.26, -0.10), seam=4.0, under=0.55, grad=(50, -0.12))
    rim = B.mask([(0.17, 0.66), (0.83, 0.66), (0.85, 0.74), (0.15, 0.74)], 0.002, 2)
    p.form(rim, SLATE, "chisel", r=0.03, lo=0.20, hi=1.0, edge=(0.012, 0.26, -0.18), seam=3.5, under=0.4)
    p.form(B.mask(B.arc(0.5, 0.18, 0.035, 0.065, 180, 360, n=8, taper=(0, 0)), 0.001, 3), SLATE, "pillow", r=0.02, lo=0.2, hi=1.0, seam=3.0)
    for k, x in enumerate((0.22, 0.34, 0.48, 0.62, 0.76)):                # icicles off the rim
        L = (0.10, 0.07, 0.12, 0.08, 0.10)[k]
        p.facet(B.mask([(x - 0.025, 0.735), (x + 0.025, 0.735), (x + 0.004, 0.735 + L), (x - 0.004, 0.735 + L)], 0.001, 10 + k), ICE, 0.95, 0.45,
                0, seam=2.5)
    frost = B.mask([(0.30, 0.50), (0.36, 0.44), (0.44, 0.47), (0.56, 0.43), (0.64, 0.46), (0.70, 0.52), (0.71, 0.66), (0.29, 0.66)], 0.006, 20)
    p.light(frost, (190, 226, 255), 0.45, clip=bm, hot=0.2)
    p.light(B.mask([(0.37, 0.26), (0.44, 0.22), (0.40, 0.44), (0.35, 0.48)], 0.003, 21), (220, 236, 255), 0.55, clip=bm)
    return p.finish(edge=0.024, edge_col=(2, 4, 12), glow=((140, 200, 255), 30, 0.42), bloom=0.48)


def anthem():
    """Anthem, her Signature: two dice cast together, the higher kept: one great die lit gold and raised, the other dim
    behind it, and the song's light pouring round the kept one. The kept die is pearl and the lost one slate, so it is
    not Card_Fate's lilac die."""
    p = ground(G_GOLD, 97, focus=(0.60, 0.42), rays=14, lift=1.15)
    d20(p, (0.30, 0.66), 0.20, SLATE, 1, face=SLATE, lit=0.62)
    sound_arcs(p, (0.60, 0.42), 200, 340, (0.36, 0.44), 0.022, GOLD, 30, hot=0.7)
    p.behind(B.blur(B.mask(B.blob(0.60, 0.42, 0.30, 14, 0.04, 8), 0), 16), (255, 240, 190), 0.55)
    d20(p, (0.60, 0.42), 0.29, MARBLE, 40, face=GOLD, lit=1.12)              # pearl, not Card_Fate's lilac
    return p.finish(edge=0.024, edge_col=(30, 12, 6), glow=((255, 230, 150), 34, 0.50), bloom=0.55, stars=[(0.86, 0.14, 0.07), (0.80, 0.80, 0.04)])


def encore():
    """Encore, her power: the curtain drawn back for one more song, a spotlight on the stage, her pool of Verses (three
    gold dice) full again in it."""
    p = ground(G_WINE, 98, focus=(0.5, 0.66), rays=0, lift=1.0)
    p.behind(B.mask([(0.40, 0.10), (0.60, 0.10), (0.84, 0.86), (0.16, 0.86)], 0.004, 1), (255, 232, 170), 0.28)
    p.behind(B.mask(B.blob(0.5, 0.80, 0.30, 16, 0.03, 2, ry=0.08), 0.003), (255, 226, 160), 0.45)
    for k, sg in enumerate((-1, 1)):                                       # the curtains, drawn back
        x0, sg = (0.0, 1) if sg < 0 else (1.0, -1)                          # sg now points into the picture
        pts = [(x0, 0.10), (x0 + sg * 0.30, 0.10), (x0 + sg * 0.20, 0.36), (x0 + sg * 0.13, 0.60), (x0 + sg * 0.16, 0.94), (x0, 0.94)]
        cm = B.mask(pts, 0.002, 10 + k)
        p.form(cm, CLOTH, "soft", r=0.06, lo=0.10, hi=0.90, edge=(0.012, 0.2, -0.12), seam=3.5, under=0.45, grad=(0 if sg > 0 else 180, 0.14))
        for j, f in enumerate((0.30, 0.62)):
            p.shade(B.mask([(x0 + sg * 0.30 * f, 0.10), (x0 + sg * (0.30 * f + 0.02), 0.10), (x0 + sg * (0.12 * f + 0.02), 0.94),
                            (x0 + sg * 0.12 * f, 0.94)], 0.002, 20 + 2 * k + j), 0.45, clip=cm)
        p.form(B.mask(B.blob(x0 + sg * 0.15, 0.58, 0.030, 8, 0.05, 30 + k, ry=0.045), 0.001), GOLD, "pillow", r=0.03, lo=0.2, hi=1.0, seam=2.5)
    val = [(0.0, 0.0), (1.0, 0.0), (1.0, 0.14)]
    for k in range(5):
        x = 1.0 - (k + 0.5) / 5
        val += [(x + 0.08, 0.14), (x, 0.20), (x - 0.08, 0.14)]
    val += [(0.0, 0.14)]
    vm = B.mask(val, 0.002, 40)
    p.form(vm, CLOTH, "soft", r=0.05, lo=0.15, hi=0.95, seam=3.5, under=0.5, edge=(0.010, 0.22, -0.14))
    p.form(B.mask([(0.0, 0.0), (1.0, 0.0), (1.0, 0.045), (0.0, 0.045)], 0.0, 41), GOLD, "chisel", r=0.012, lo=0.2, hi=0.95, seam=2.5)
    for k, (x, y, s, r) in enumerate([(0.38, 0.66, 0.095, 0.2), (0.62, 0.66, 0.095, -0.25), (0.50, 0.44, 0.10, 0.05)]):
        die(p, (x, y), s, 50 + 20 * k, rot=r)
    return p.finish(edge=0.024, edge_col=(20, 2, 12), glow=((255, 220, 140), 30, 0.42), bloom=0.48, stars=[(0.70, 0.36, 0.05)])


def card_verse():
    """Verse: one of her small dice, gold, cut as a cube."""
    p, f = _mark(G_COPPER, 73, (255, 180, 90), (26, 8, 4))
    die(p, (0.5, 0.52), 0.24, 1, rot=0.0)
    return p.finish(**f)


def card_jeer():
    """Jeer: the mocking face, tongue out."""
    p, f = _mark(G_MAGENTA, 74, (255, 140, 210), (26, 2, 22))
    jeer_mask(p, (0.5, 0.50), 0.74, 1)
    return p.finish(**f)


def card_tempo():
    """Tempo: the metronome, smaller, in the ring."""
    p, f = _mark(G_AZURE, 75, (150, 210, 255), (2, 10, 30))
    metronome(p, 1, s=0.70, cx=0.5, cy=0.52, swing=18, ghost=False)
    return p.finish(**f)


NAMES = {"class_tank": class_tank, "class_warrior": class_warrior, "class_healer": class_healer, "blade": blade, "sceptre": sceptre,
         "heavy_blow": heavy_blow, "cleave": cleave, "shatter": shatter, "rally": rally, "sunder": sunder, "execute": execute,
         "shield_bash": shield_bash, "taunt": taunt, "bulwark": bulwark, "slam": slam, "hold_the_line": hold_the_line, "bastion": bastion,
         "mend": mend, "smite": smite, "circle": circle, "ward": ward, "sanctuary": sanctuary, "revival": revival, "daybreak": daybreak,
         "explosion": explosion, "lava_wave": lava_wave, "earth_armor": earth_armor, "black_hole": black_hole, "grit": grit,
         "card_fire": card_fire, "card_ice": card_ice, "card_arcane": card_arcane, "card_blade": card_blade, "card_guard": card_guard,
         "card_mend": card_mend, "card_light": card_light, "card_fate": card_fate, "card_shield": card_shield, "card_taunt": card_taunt,
         "card_bow": card_bow, "card_hunt": card_hunt, "card_mark": card_mark,
         "class_ranger": ranger_class, "aimed_shot": aimed_shot, "pinning_shot": pinning_shot, "arrow_rain": arrow_rain, "quarry": quarry,
         "piercing_shot": piercing_shot, "skyfall": skyfall, "steady": steady,
         "class_skald": skald_class, "war_chant": war_chant, "jeer": jeer, "rousing_air": rousing_air, "tempo": tempo, "dirge": dirge,
         "anthem": anthem, "encore": encore, "card_verse": card_verse, "card_jeer": card_jeer, "card_tempo": card_tempo}
P.ICONS.update(NAMES)


if __name__ == "__main__":
    os.makedirs(P.OUT, exist_ok=True)
    names = [a for a in sys.argv[1:] if a in NAMES] or list(NAMES)
    P.sheet(names, cols=6, big=192).save(P.OUT + "painted4.png")
    print("painted", len(names), P.OUT + "painted4.png")
