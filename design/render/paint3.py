"""Skill icons, painted (the seventh pass; the brush is brush3.py).

Angel, Nov 30: "try some more on the action/Spell icons". The first set (Nov 29, kept in git) was clean shapes in
flat tones with a thin line round them: an icon font's way of drawing, short of the game's own ability icons
(Common/Icons/Abilities, read in place). brush3.py's first lines say what those do that the first set did not. Here
every move is painted again with that brush: big cut shapes that leave the frame, a wash of light inside each one,
hard bands where an edge meets the light, a thick dark edge in the ground's hue, bloom off whatever burns, and a
hewn slab for a ground. They are our own pictures: none copies one of the game's.

python3 paint3.py [name ...]    (out/p3/painted.png: every icon at 256, at 128 and at the 72 px a cell shows it at)
"""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageChops, ImageFilter
import brush3 as B
from brush3 import N

OUT = "/home/claude/render/out/p3/"

# Ramps: seven stops from a deep shadow in a neighbouring, cooler hue to a warm or white light.
FIRE = [(52, 6, 24), (122, 14, 18), (200, 46, 12), (244, 112, 20), (255, 182, 46), (255, 232, 124), (255, 252, 228)]
ICE = [(16, 18, 78), (24, 50, 140), (34, 98, 198), (70, 160, 232), (140, 214, 250), (208, 242, 255), (255, 255, 255)]
STEEL = [(24, 22, 50), (50, 56, 90), (90, 102, 138), (138, 152, 184), (186, 198, 220), (226, 234, 246), (255, 255, 255)]
GOLD = [(60, 24, 30), (118, 58, 20), (176, 102, 22), (226, 156, 38), (250, 204, 82), (255, 236, 150), (255, 252, 224)]
TEAL = [(8, 26, 58), (10, 60, 84), (16, 104, 108), (38, 156, 138), (100, 210, 174), (182, 244, 212), (240, 255, 246)]
BLOOD = [(44, 6, 34), (96, 10, 36), (158, 20, 40), (212, 46, 52), (244, 102, 90), (255, 174, 154), (255, 236, 226)]
BONE = [(58, 38, 58), (110, 84, 82), (162, 136, 112), (206, 186, 150), (234, 220, 186), (250, 244, 222), (255, 255, 250)]
WOOD = [(32, 14, 28), (64, 32, 26), (102, 58, 30), (144, 90, 44), (186, 130, 70), (222, 174, 108), (246, 216, 160)]
GLASS = [(18, 24, 62), (34, 58, 104), (66, 108, 150), (120, 168, 198), (186, 222, 234), (232, 248, 252), (255, 255, 255)]
FUR = [(20, 10, 22), (46, 24, 24), (80, 44, 28), (118, 70, 38), (158, 102, 58), (202, 146, 92), (238, 198, 140)]
STONE = [(18, 8, 20), (44, 18, 26), (78, 32, 32), (124, 56, 40), (184, 96, 52), (236, 152, 78), (255, 214, 140)]
RIP = [(54, 4, 22), (140, 12, 26), (222, 44, 34), (255, 120, 60), (255, 196, 130), (255, 236, 204), (255, 252, 244)]
PALE = [(18, 26, 86), (36, 70, 160), (78, 136, 222), (140, 196, 248), (200, 232, 255), (240, 250, 255), (255, 255, 255)]
AMBER = [(60, 22, 10), (128, 58, 12), (196, 108, 20), (240, 162, 44), (255, 210, 96), (255, 238, 170), (255, 252, 230)]
LEATHER = [(22, 10, 20), (44, 22, 22), (70, 38, 28), (100, 58, 36), (134, 84, 50), (170, 116, 72), (206, 156, 108)]


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    return dx / ln, dy / ln


def toward_light(c, q):
    """How much the direction from c to q faces the light: -1..1."""
    ux, uy = unit(c, q)
    return ux * float(B.LXY[0]) + uy * float(B.LXY[1])


# ------------------------------------------------------------------------------------------------ the pictures
def frost():
    """Frost Bolt: a lance of ice, a second crystal grown from its side, the burst it leaves where it was called."""
    A, T = (0.12, 0.90), (0.91, 0.10)
    w = 0.128

    def pt(s, o):
        return B.along(A, T, s, o * w)

    g = B.slab((5, 7, 38), (20, 50, 126), seed=3, focus=(0.55, 0.46), cells=7, streak=(-45, 0.30), reach=0.72)
    p = B.Paint(g, seed=3)
    p.behind(B.blur(B.mask(B.blob(0.20, 0.80, 0.20, 8, 0.2, 5), 0), 24), (96, 170, 250), 0.42)
    for k, (o, s0, s1, ww) in enumerate([(2.7, -0.12, 0.30, 0.22), (-2.5, -0.12, 0.34, 0.24), (3.9, 0.02, 0.30, 0.14),
                                         (-3.6, 0.00, 0.30, 0.15)]):
        p.behind(B.mask([pt(s0, o - ww), pt(s1, o), pt(s0, o + ww)], 0.002, k), (84, 150, 232), 0.55)

    def shard(a, b, hw, seed, v=(0.66, 0.90, 0.34, 0.18)):
        q = lambda s, o: B.along(a, b, s, o * hw)
        back, tip, mid = q(0.0, 0.0), q(1.0, 0.0), q(0.60, 0.14)
        up = B.mask([back, q(0.12, 1.0), q(0.58, 1.0), tip, mid], 0.002, seed)
        dn = B.mask([back, mid, tip, q(0.58, -1.0), q(0.12, -1.0)], 0.002, seed + 1)
        both = np.maximum(up, dn)
        p.under(both, 0.4)
        p.seam(both, 3.0, (8, 10, 50))
        p.facet(up, ICE, v[0], v[1], -45, edge=(0.012, 0.10, 0.0))
        p.facet(dn, ICE, v[2], v[3], -45, edge=(0.012, 0.0, -0.10))
        p.light(B.mask([q(0.14, 0.26), q(0.60, 0.30), q(0.60, 0.04), q(0.14, 0.06)], 0.0015, seed + 2), ICE[6], 0.9, clip=both)

    shard((0.05, 0.50), (0.27, 0.20), 0.036, 11)
    shard((0.64, 0.93), (0.93, 0.62), 0.040, 13)
    # the burst at the tail: shards thrown back and out
    bx, by = unit(T, A)
    c0 = pt(0.09, 0.0)
    for k, (deg, ln, hw, v) in enumerate([(66, 0.13, 0.034, 0.84), (34, 0.20, 0.044, 0.70), (2, 0.15, 0.040, 0.44),
                                          (-30, 0.20, 0.044, 0.30), (-62, 0.12, 0.034, 0.20)]):
        a = math.radians(deg)
        dx, dy = bx * math.cos(a) - by * math.sin(a), bx * math.sin(a) + by * math.cos(a)
        base = (c0[0] + dx * 0.02, c0[1] + dy * 0.02)
        tip = (base[0] + dx * ln, base[1] + dy * ln)
        m = B.mask([(base[0] - dy * hw, base[1] + dx * hw), tip, (base[0] + dy * hw, base[1] - dx * hw)], 0.002, 30 + k)
        p.facet(m, ICE, v, max(0.04, v - 0.18), -45, edge=(0.010, 0.12, -0.08), seam=3.0)
    # the second crystal, grown from the lit side
    tl = B.mask([pt(0.22, 0.90), pt(0.27, 1.56), pt(0.66, 2.36), pt(0.40, 1.34), pt(0.33, 0.90)], 0.002, 40)
    td = B.mask([pt(0.33, 0.90), pt(0.40, 1.34), pt(0.66, 2.36), pt(0.53, 1.42), pt(0.47, 0.90)], 0.002, 41)
    twin = np.maximum(tl, td)
    p.seam(twin, 3.5, (8, 10, 50))
    p.facet(tl, ICE, 0.70, 0.94, -45, edge=(0.012, 0.08, 0.0))
    p.facet(td, ICE, 0.32, 0.16, -45, edge=(0.012, 0.0, -0.08))
    # the bolt: three long faces that widen to a shoulder, then the point
    SA, SB = pt(0.745, 0.40), pt(0.705, -0.46)
    f1 = B.mask([pt(0.07, 0.64), pt(0.42, 1.0), pt(0.70, 0.95), SA, pt(0.03, 0.24)], 0.003, 1)
    f2 = B.mask([pt(0.03, 0.24), SA, SB, pt(0.04, -0.50), pt(0.08, -0.12)], 0.003, 2)
    f3 = B.mask([pt(0.04, -0.50), SB, pt(0.64, -0.95), pt(0.40, -1.0), pt(0.09, -0.74)], 0.003, 3)
    t1 = B.mask([pt(0.70, 0.95), pt(1.0, 0.0), SA], 0.002, 4)
    t2 = B.mask([SA, pt(1.0, 0.0), SB], 0.002, 5)
    t3 = B.mask([SB, pt(1.0, 0.0), pt(0.64, -0.95)], 0.002, 6)
    body = np.maximum.reduce([f1, f2, f3, t1, t2, t3])
    p.under(body, 0.5)
    p.seam(body, 4.0, (8, 10, 50))
    p.facet(f1, ICE, 0.74, 0.90, -45, edge=(0.016, 0.10, 0.0))
    p.facet(f2, ICE, 0.30, 0.42, -45)
    p.facet(f3, ICE, 0.18, 0.06, -45, edge=(0.014, 0.0, -0.05))
    p.facet(t1, ICE, 0.86, 0.98, -45)
    p.facet(t2, ICE, 0.54, 0.40, -45)
    p.facet(t3, ICE, 0.20, 0.08, -45)
    # what ice does to light: a pale band inside the middle face, a deeper one in the lit face, a bounce along the keel
    p.light(B.mask([pt(0.16, 0.16), pt(0.66, 0.22), pt(0.70, 0.02), pt(0.22, 0.00)], 0.002, 7), ICE[4], 0.30, clip=f2)
    p.shade(B.mask([pt(0.30, -0.14), pt(0.60, -0.16), pt(0.64, -0.38), pt(0.26, -0.40)], 0.002, 8), 0.30, clip=f2, tint=(0.20, 0.36, 0.90))
    p.shade(B.mask([pt(0.12, 0.84), pt(0.36, 0.86), pt(0.40, 0.58), pt(0.10, 0.50)], 0.002, 9), 0.26, clip=f1, tint=(0.25, 0.48, 0.95))
    p.light(B.mask([pt(0.10, -0.80), pt(0.60, -0.84), pt(0.62, -0.99), pt(0.10, -0.99)], 0.002, 10), ICE[3], 0.62, clip=f3)
    p.light(B.mask([pt(0.24, -0.58), pt(0.52, -0.54), pt(0.54, -0.66), pt(0.26, -0.72)], 0.002, 11), ICE[3], 0.34, clip=f3)
    p.shade(B.mask([pt(0.04, -0.46), pt(0.705, -0.42), pt(0.705, -0.52), pt(0.04, -0.56)], 0.0015, 12), 0.40, clip=body, tint=(0.2, 0.3, 0.8))
    # ridges and glints: where two faces meet, the edge takes the light
    p.light(B.mask([pt(0.03, 0.29), SA, pt(0.745, 0.30), pt(0.03, 0.19)], 0.0015, 13), ICE[6], 0.95, clip=body)
    p.light(B.mask([pt(0.74, 0.42), pt(1.0, 0.0), pt(0.75, 0.30)], 0.0, 14), ICE[6], 0.9, clip=body)
    p.light(B.mask([pt(0.46, 0.93), pt(0.68, 0.90), pt(0.69, 0.74), pt(0.46, 0.78)], 0.002, 15), ICE[6], 0.9, clip=f1)
    p.light(B.mask([pt(0.20, 0.80), pt(0.40, 0.92), pt(0.40, 0.84), pt(0.22, 0.72)], 0.002, 16), ICE[6], 0.7, clip=f1)
    # chips knocked loose
    for k, (x, y, r, rot) in enumerate([(0.45, 0.92, 0.034, 0.4), (0.92, 0.42, 0.028, 0.2), (0.50, 0.09, 0.026, 0.9)]):
        m = B.mask(B.blob(x, y, r, 4, 0.25, 50 + k, rot=rot), 0)
        p.facet(m, ICE, 0.92, 0.46, 45, edge=(0.008, 0.08, -0.10))
    return p.finish(edge=0.024, edge_col=(5, 7, 36), glow=((60, 140, 255), 30, 0.42), bloom=0.36,
                    stars=[(0.83, 0.33, 0.085), (0.31, 0.47, 0.045)], star_col=(236, 250, 255))


def fireball():
    """Fireball: a ball of fire falling, its tail thrown back in three tongues."""
    C = (0.615, 0.635)
    g = B.slab((24, 4, 10), (104, 26, 10), seed=2, focus=(0.56, 0.58), cells=7, streak=(47, 0.30), reach=0.70)
    p = B.Paint(g, seed=2)
    tails = [(C, (0.02, 0.03), 0.092, 0.050), ((0.665, 0.50), (0.37, -0.03), 0.074, -0.045), ((0.50, 0.705), (-0.03, 0.37), 0.074, 0.045),
             ((0.72, 0.47), (0.60, 0.17), 0.050, -0.020), ((0.45, 0.76), (0.17, 0.66), 0.050, 0.020)]
    ball = B.blob(C[0], C[1], 0.215, 9, 0.05, 3, rot=0.35)
    back = B.masks([B.leaf(b, t, wd, bend, fat=0.30, n=6) for b, t, wd, bend in tails] + [ball], 0.004, 20)
    p.fire(back, FIRE, C, 0.92, lo=0.02, hi=0.40, bands=3, soft=0.30, hot=0.15)
    mid = B.masks([B.leaf(b, B.along(b, t, 0.70), wd * 0.60, bend * 0.6, fat=0.30, n=6) for b, t, wd, bend in tails]
                  + [B.grow(ball, C[0], C[1], 0.95)], 0.004, 24)
    p.fire(mid, FIRE, C, 0.66, lo=0.30, hi=0.56, bands=2, soft=0.30, hot=0.35)
    body = B.masks([B.grow(ball, C[0] + 0.01, C[1] + 0.01, 0.86)] + [B.leaf(b, B.along(b, t, 0.36), wd * 0.42, bend * 0.4, fat=0.30, n=5)
                                                                       for b, t, wd, bend in tails[:3]], 0.004, 28)
    p.fire(body, FIRE, (0.66, 0.685), 0.36, lo=0.48, hi=0.72, bands=3, soft=0.45, hot=0.6)
    inner = B.masks([B.blob(0.650, 0.675, 0.128, 8, 0.07, 6, rot=0.2), B.leaf((0.60, 0.61), (0.455, 0.44), 0.045, 0.02, n=5)], 0.003, 32)
    p.fire(inner, FIRE, (0.68, 0.705), 0.22, lo=0.66, hi=0.82, bands=2, soft=0.5, hot=0.9)
    p.light(B.mask(B.arc(0.635, 0.660, 0.058, 0.128, -46, 132, n=8, taper=(1.0, 1.0), bulge=0.30), 0.003, 36), FIRE[6], 1.0, clip=inner, hot=1.0)
    p.light(B.mask(B.leaf((0.605, 0.625), (0.505, 0.50), 0.022, 0.010, n=5), 0.002, 37), FIRE[6], 0.95, clip=inner, hot=1.0)
    for k, (x, y, r) in enumerate([(0.13, 0.60, 0.024), (0.30, 0.30, 0.016), (0.52, 0.12, 0.020), (0.24, 0.84, 0.015), (0.88, 0.30, 0.018)]):
        p.glowing(B.mask(B.blob(x, y, r, 4, 0.3, 60 + k, rot=0.6), 0), FIRE, r=0.016, lo=0.45, hi=0.92, hot=0.8)
    return p.finish(edge=0.024, edge_col=(26, 3, 10), glow=((255, 92, 14), 28, 0.42), bloom=0.42, tex=0.04)


def inferno():
    """Inferno: fire out of a split in the ground, taller than the frame."""
    g = B.slab((22, 4, 14), (100, 20, 14), seed=6, focus=(0.5, 0.64), cells=8, kind="burst", reach=0.74)
    p = B.Paint(g, seed=6)
    hearth = (0.50, 1.04)
    tongues = [((0.22, 0.94), (0.10, 0.20), 0.150, -0.05, 0.04), ((0.50, 0.96), (0.575, -0.06), 0.215, 0.05, 0.0),
               ((0.78, 0.94), (0.91, 0.27), 0.150, 0.05, -0.03), ((0.36, 0.94), (0.31, 0.43), 0.080, -0.02, 0.0),
               ((0.65, 0.94), (0.725, 0.49), 0.080, 0.03, 0.0)]
    floor = [(0.00, 0.86), (1.00, 0.86), (1.04, 1.04), (-0.04, 1.04)]
    outer = B.masks([B.leaf(b, t, wd, bend, n=7, hook=hk) for b, t, wd, bend, hk in tongues] + [floor], 0.004, 10)
    p.fire(outer, FIRE, hearth, 1.20, lo=0.02, hi=0.42, bands=3, soft=0.30, hot=0.15)
    mid = B.masks([B.leaf(b, B.along(b, t, 0.76), wd * 0.68, bend * 0.8, n=7, hook=hk * 0.7) for b, t, wd, bend, hk in tongues] + [floor], 0.004, 14)
    p.fire(mid, FIRE, hearth, 0.98, lo=0.30, hi=0.58, bands=2, soft=0.30, hot=0.35)
    inn = B.masks([B.leaf(b, B.along(b, t, 0.54), wd * 0.44, bend * 0.6, n=6, hook=hk * 0.4) for b, t, wd, bend, hk in tongues] + [floor], 0.003, 18)
    p.fire(inn, FIRE, hearth, 0.78, lo=0.50, hi=0.76, bands=2, soft=0.40, hot=0.6)
    core = B.masks([B.leaf(b, B.along(b, t, 0.34), wd * 0.26, bend * 0.4, n=5) for b, t, wd, bend, hk in tongues[:3]]
                   + [[(0.16, 0.95), (0.84, 0.95), (0.94, 1.04), (0.06, 1.04)]], 0.003, 22)
    p.fire(core, FIRE, hearth, 0.56, lo=0.72, hi=0.98, bands=2, soft=0.5, hot=1.0)
    # the rock it broke through, dark against it and lit along its upper edges
    for k, rock in enumerate([[(-0.04, 1.04), (-0.04, 0.77), (0.07, 0.71), (0.17, 0.79), (0.21, 0.91), (0.33, 0.975), (0.35, 1.04)],
                              [(1.04, 1.04), (1.04, 0.75), (0.93, 0.69), (0.84, 0.79), (0.80, 0.92), (0.68, 0.965), (0.65, 1.04)],
                              [(0.40, 1.04), (0.43, 0.955), (0.50, 0.915), (0.58, 0.95), (0.60, 1.04)]]):
        m = B.mask(rock, 0.004, 30 + k)
        p.form(m, STONE, "chisel", r=0.05, lo=0.0, hi=0.66, edge=(0.016, 0.46, -0.10), seam=4.0, under=0.3)
    for k, (x, y, r) in enumerate([(0.36, 0.25, 0.020), (0.74, 0.19, 0.022), (0.26, 0.09, 0.014), (0.84, 0.07, 0.014), (0.06, 0.50, 0.016),
                                   (0.95, 0.55, 0.014)]):
        p.glowing(B.mask(B.blob(x, y, r, 4, 0.3, 70 + k, rot=0.5), 0), FIRE, r=0.016, lo=0.45, hi=0.92, hot=0.8)
    return p.finish(edge=0.022, edge_col=(24, 3, 12), glow=((255, 80, 14), 28, 0.42), bloom=0.42, tex=0.04)


def potion():
    """Potion: a round flask of red, corked, tilted as a hand holds it."""
    cx, cy, deg = 0.5, 0.58, 13.0
    R = lambda pts: B.grow(B.turn(pts, cx, cy, deg), cx, cy - 0.04, 1.14)
    g = B.slab((20, 5, 30), (98, 18, 64), seed=8, focus=(0.5, 0.60), cells=8, kind="burst", reach=0.72)
    p = B.Paint(g, seed=8)
    ball = B.blob(0.5, 0.645, 0.262, 12, 0.03, 9, ry=0.250)
    body = B.mask(R(ball), 0.003, 1)
    neck = B.mask(R([(0.425, 0.455), (0.575, 0.455), (0.562, 0.235), (0.438, 0.235)]), 0.002, 2)
    lip = B.mask(R([(0.395, 0.250), (0.605, 0.250), (0.615, 0.185), (0.385, 0.185)]), 0.002, 3)
    cork = B.mask(R([(0.432, 0.195), (0.568, 0.195), (0.590, 0.060), (0.410, 0.060)]), 0.003, 4)
    p.form(cork, WOOD, "pillow", r=0.06, lo=0.20, hi=0.95, edge=(0.012, 0.12, -0.10), soften=4.0)
    for k, (x0, x1, y) in enumerate([(0.45, 0.50, 0.10), (0.50, 0.57, 0.14), (0.43, 0.47, 0.16)]):
        p.shade(B.mask(R([(x0, y), (x1, y - 0.006), (x1, y + 0.010), (x0, y + 0.014)]), 0, 5 + k), 0.30, clip=cork)
    p.form(neck, GLASS, "pillow", r=0.07, lo=0.18, hi=0.80, edge=(0.012, 0.16, -0.08), under=0.3, soften=4.0)
    p.form(body, GLASS, "pillow", r=0.26, lo=0.02, hi=0.50, wrap=0.45, seam=4.0, soften=8.0)
    p.form(lip, GLASS, "pillow", r=0.03, lo=0.30, hi=1.0, seam=3.5, under=0.35, edge=(0.010, 0.14, -0.10))
    inside = B.mask(R(B.grow(ball, 0.5, 0.645, 0.845)), 0.003, 9)
    liquid = inside * B.mask(R([(-0.2, 0.555), (1.2, 0.555), (1.2, 1.3), (-0.2, 1.3)]), 0.0, 10)
    p.form(liquid, BLOOD, "pillow", r=0.26, lo=0.12, hi=0.70, wrap=0.50, grad=(55, -0.16), hot=0.30, soften=12.0)
    p.shade(B.mask(R(B.arc(0.5, 0.645, 0.120, 0.225, -8, 96, n=8, taper=(1.0, 1.0), bulge=0.2)), 0.003, 13), 0.45, clip=liquid, tint=(0.34, 0.02, 0.22))
    p.light(B.mask(R(B.blob(0.415, 0.665, 0.085, 8, 0.10, 14, ry=0.060)), 0.003, 14), BLOOD[4], 0.50, clip=liquid)
    p.light(B.mask(R([(0.285, 0.560), (0.40, 0.535), (0.60, 0.535), (0.715, 0.560), (0.60, 0.592), (0.40, 0.592)]), 0.002, 11), BLOOD[5], 0.9, clip=inside)
    p.light(B.mask(R([(0.33, 0.553), (0.45, 0.542), (0.52, 0.548), (0.42, 0.562)]), 0.002, 12), BLOOD[6], 0.9, clip=inside)
    for k, (x, y, r) in enumerate([(0.47, 0.745, 0.030), (0.585, 0.655, 0.020), (0.545, 0.80, 0.016)]):
        bub = B.mask(R(B.blob(x, y, r, 7, 0.08, 20 + k)), 0)
        p.shade(bub, 0.40, clip=liquid, tint=(0.5, 0.05, 0.15))
        p.light(B.mask(R(B.blob(x - r * 0.25, y - r * 0.30, r * 0.55, 6, 0.1, 30 + k)), 0), BLOOD[5], 0.9, clip=liquid)
    # the glass: a hard light along its upper left, a square of window, the bounce low on the right
    p.light(B.mask(R(B.arc(0.5, 0.645, 0.180, 0.240, 192, 264, n=8, taper=(1.0, 1.0), bulge=0.25)), 0.002, 40), GLASS[6], 0.95, clip=body)
    p.light(B.mask(R([(0.335, 0.525), (0.385, 0.498), (0.398, 0.540), (0.348, 0.565)]), 0.002, 41), GLASS[6], 0.90, clip=body)
    p.light(B.mask(R(B.arc(0.5, 0.645, 0.212, 0.244, 10, 78, n=6, taper=(1.0, 1.0))), 0.002, 42), BLOOD[5], 0.60, clip=body)
    p.light(B.mask(R([(0.448, 0.43), (0.472, 0.43), (0.470, 0.27), (0.452, 0.27)]), 0.0, 43), GLASS[6], 0.8, clip=neck)
    band = B.mask(R([(0.412, 0.470), (0.588, 0.470), (0.592, 0.405), (0.408, 0.405)]), 0.002, 44)
    p.form(band, GOLD, "chisel", r=0.018, lo=0.15, hi=0.95, seam=3.5, under=0.35, edge=(0.010, 0.25, -0.2), grad=(0, -0.18))
    return p.finish(edge=0.024, edge_col=(22, 4, 30), glow=((255, 50, 90), 30, 0.42), bloom=0.36,
                    stars=[(0.21, 0.30, 0.075), (0.84, 0.22, 0.040)], star_col=(255, 244, 240))


def strike():
    """Strike: the staff brought round, the path its head took, the flash where it lands. (Its head is to the upper
    right: a cell's key sits on its upper left corner and its cost on the middle of its foot.)"""
    H, K, E = (0.12, 0.94), (0.64, 0.36), (-0.04, 1.12)
    fx, fy = unit(E, K)
    Lc = lambda a, b: (K[0] + fx * a - fy * b, K[1] + fy * a + fx * b)       # a along the staff, b across it
    g = B.slab((8, 12, 40), (34, 60, 130), seed=4, focus=(0.66, 0.32), cells=7, kind="burst", reach=0.78)
    p = B.Paint(g, seed=4)
    ang = math.degrees(math.atan2(K[1] - H[1], K[0] - H[0])) % 360
    C, R = (0.34, 1.02), 0.725                                               # the middle and reach of the head's path
    ca = math.degrees(math.atan2(K[1] - C[1], K[0] - C[0])) % 360
    trail = B.mask(B.arc(C[0], C[1], R - 0.105, R + 0.105, 236, ca - 9, n=11, taper=(1.0, 0.30), bulge=0.25), 0.004, 1)
    p.glowing(trail, PALE, r=0.09, lo=0.22, hi=0.90, soft=0.7, hot=0.45)
    p.shade(trail * B.sweep(trail, 1.0, 0.0, 0) ** 1.4, 0.66, tint=(0.10, 0.16, 0.55))
    p.light(B.mask(B.arc(C[0], C[1], R - 0.030, R + 0.035, 252, ca - 9, n=9, taper=(1.0, 0.0)), 0.003, 3), PALE[6], 0.92, clip=trail, hot=0.7)
    for k, (r0, r1, a0, a1) in enumerate([(R + 0.150, R + 0.172, 250, ca - 16), (R - 0.175, R - 0.155, 246, ca - 14)]):
        p.glowing(B.mask(B.arc(C[0], C[1], r0, r1, a0, a1, n=9, taper=(1.0, 1.0)), 0.002, 4 + k), PALE, r=0.010, lo=0.40, hi=0.86, hot=0.3)
    # the flash where the head lands
    hit = Lc(0.25, 0.0)
    rays = [(326, 0.34), (304, 0.085), (278, 0.25), (252, 0.075), (218, 0.20), (188, 0.07), (152, 0.17), (116, 0.065), (76, 0.22),
            (42, 0.075), (12, 0.19), (348, 0.08)]
    flash = [(hit[0] + math.cos(math.radians(d)) * r, hit[1] + math.sin(math.radians(d)) * r) for d, r in rays]
    fm = B.mask(flash, 0.003, 6)
    p.glowing(fm, AMBER, r=0.05, lo=0.42, hi=1.0, bands=3, soft=0.5, seam=3.5)
    p.light(B.mask(B.grow(flash, hit[0], hit[1], 0.42), 0.002, 7), AMBER[6], 0.95, clip=fm, hot=1.0)
    # the staff
    shaft = B.mask([Lc(0.02, 0.030), Lc(-1.2, 0.032), Lc(-1.2, -0.032), Lc(0.02, -0.030)], 0.002, 8)
    p.form(shaft, WOOD, "pillow", r=0.032, lo=0.10, hi=0.92, seam=4.0, under=0.4)
    for k, a in enumerate((-0.50, -0.58, -0.66)):
        wrap = B.mask([Lc(a, 0.037), Lc(a - 0.048, 0.037), Lc(a - 0.048, -0.037), Lc(a, -0.037)], 0.001, 10 + k)
        p.form(wrap, LEATHER, "pillow", r=0.03, lo=0.0, hi=0.7, seam=2.5)
    collar = B.mask([Lc(-0.125, 0.050), Lc(-0.050, 0.066), Lc(-0.050, -0.066), Lc(-0.125, -0.050)], 0.002, 14)
    p.form(collar, GOLD, "chisel", r=0.02, lo=0.15, hi=0.95, seam=3.5, under=0.4, edge=(0.010, 0.2, -0.2))
    for k, sgn in enumerate((1, -1)):
        prong = B.mask([Lc(-0.065, 0.055 * sgn), Lc(0.03, 0.124 * sgn), Lc(0.14, 0.100 * sgn), Lc(0.115, 0.072 * sgn),
                        Lc(0.03, 0.082 * sgn), Lc(-0.045, 0.020 * sgn)], 0.002, 16 + k)
        p.form(prong, GOLD, "chisel", r=0.017, lo=0.10, hi=0.95, seam=3.5, under=0.4, edge=(0.008, 0.25, -0.2))
    gem_c = Lc(0.085, 0.0)
    rim = [Lc(0.24, 0.0), Lc(0.095, 0.086), Lc(-0.04, 0.0), Lc(0.095, -0.086)]
    gem = B.mask(rim, 0.002, 20)
    p.seam(gem, 4.0, (8, 10, 50))
    p.under(gem, 0.4)
    for k in range(4):
        a, b = rim[k], rim[(k + 1) % 4]
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        v = 0.56 + 0.40 * toward_light(gem_c, mid)
        p.facet(B.mask([gem_c, a, b], 0.0015, 22 + k), ICE, v, v - 0.14, 45, hot=0.5)
    p.light(B.mask([Lc(0.22, 0.0), Lc(0.10, -0.072), Lc(0.095, -0.044), Lc(0.185, 0.0)], 0.0, 27), ICE[6], 0.9, clip=gem)
    return p.finish(edge=0.024, edge_col=(6, 8, 36), glow=((90, 150, 255), 30, 0.40), bloom=0.45,
                    stars=[(0.86, 0.66, 0.05)], star_col=(255, 250, 230))


def guard():
    """Guard: a shield raised, its face split by a ridge so the light takes one half."""
    cx, cy, deg = 0.5, 0.52, -8.0
    R = lambda pts: B.grow(B.turn(pts, cx, cy, deg), cx, cy + 0.02, 1.10)
    g = B.slab((5, 24, 34), (18, 96, 100), seed=5, focus=(0.5, 0.5), cells=9, kind="burst", reach=0.74, rays=9)
    p = B.Paint(g, seed=5)
    S0 = [(0.19, 0.16), (0.35, 0.125), (0.50, 0.175), (0.65, 0.125), (0.81, 0.16), (0.83, 0.48), (0.73, 0.73), (0.50, 0.93),
          (0.27, 0.73), (0.17, 0.48)]
    p.behind(B.blur(B.mask(R(B.grow(S0, cx, cy, 1.16)), 0), 10), (120, 240, 210), 0.30)
    sh = B.mask(R(S0), 0.003, 1)
    p.form(sh, STEEL, "chisel", r=0.034, lo=0.10, hi=0.98, edge=(0.012, 0.22, -0.16), grad=(60, -0.10))
    F0 = B.grow(S0, 0.5, 0.53, 0.800)
    top, bot = F0[2], F0[7]
    left = B.mask(R([F0[0], F0[1], top, bot, F0[8], F0[9]]), 0.002, 2)
    right = B.mask(R([top, F0[3], F0[4], F0[5], F0[6], bot]), 0.002, 3)
    field = np.maximum(left, right)
    p.seam(field, 4.5, (6, 16, 40))
    p.facet(left, TEAL, 0.78, 0.50, 70, edge=(0.016, 0.14, -0.06))
    p.facet(right, TEAL, 0.46, 0.20, 70, edge=(0.016, 0.0, -0.10))
    p.light(B.mask(R([(0.20, 0.36), (0.58, 0.12), (0.72, 0.12), (0.20, 0.50)]), 0.002, 4), TEAL[6], 0.20, clip=field)
    p.light(B.mask(R([(top[0] - 0.012, top[1]), (top[0] + 0.004, top[1]), (bot[0] + 0.004, bot[1]), (bot[0] - 0.012, bot[1])]), 0.001, 5),
            TEAL[6], 0.75, clip=field)
    chev = B.mask(R([(0.255, 0.335), (0.50, 0.435), (0.745, 0.335), (0.745, 0.425), (0.50, 0.535), (0.255, 0.425)]), 0.002, 6)
    p.form(chev * field, GOLD, "chisel", r=0.022, lo=0.12, hi=0.95, edge=(0.010, 0.22, -0.22), seam=3.5, under=0.45, grad=(0, -0.22))
    boss = B.mask(R(B.blob(0.50, 0.475, 0.082, 8, 0.03, 7)), 0.002, 8)
    p.form(boss, GOLD, "pillow", r=0.085, lo=0.10, hi=1.0, seam=4.0, under=0.5, gloss=(0.975, GOLD[6]))
    for k, (x, y) in enumerate([(0.262, 0.215), (0.738, 0.215), (0.232, 0.50), (0.768, 0.50), (0.335, 0.745), (0.665, 0.745)]):
        p.form(B.mask(R(B.blob(x, y, 0.020, 6, 0.05, 20 + k)), 0), GOLD, "pillow", r=0.02, lo=0.2, hi=1.0, seam=2.5, under=0.4)
    for k, nick in enumerate([[(0.80, 0.30), (0.835, 0.315), (0.80, 0.34)], [(0.20, 0.60), (0.165, 0.615), (0.21, 0.64)]]):
        p.shade(B.mask(R(nick), 0, 30 + k), 0.7, clip=sh)
    return p.finish(edge=0.024, edge_col=(4, 14, 30), glow=((60, 230, 190), 30, 0.38), bloom=0.36,
                    stars=[(0.22, 0.20, 0.07)], star_col=(240, 255, 250))


def lock():
    """A move not learnt yet: a padlock in iron."""
    g = B.slab((10, 10, 18), (50, 52, 72), seed=12, focus=(0.5, 0.56), cells=8, kind="burst", reach=0.72)
    p = B.Paint(g, seed=12)
    bow = B.masks([B.arc(0.5, 0.40, 0.135, 0.230, 180, 360, n=9, taper=(0.0, 0.0)), [(0.27, 0.39), (0.365, 0.39), (0.365, 0.54), (0.27, 0.54)],
                   [(0.635, 0.39), (0.73, 0.39), (0.73, 0.54), (0.635, 0.54)]], 0.002, 1)
    p.form(bow, STEEL, "pillow", r=0.05, lo=0.12, hi=0.95, gloss=(0.985, STEEL[6]))
    case = [(0.225, 0.47), (0.775, 0.47), (0.825, 0.53), (0.825, 0.87), (0.765, 0.93), (0.235, 0.93), (0.175, 0.87), (0.175, 0.53)]
    cm = B.mask(case, 0.003, 4)
    p.form(cm, STEEL, "chisel", r=0.036, lo=0.08, hi=0.84, seam=4.0, under=0.5, edge=(0.012, 0.20, -0.18), grad=(70, -0.12))
    plate = B.mask(B.grow(case, 0.5, 0.70, 0.74), 0.002, 5)
    p.facet(plate, STEEL, 0.44, 0.26, 70, edge=(0.012, -0.14, 0.12), seam=3.0)
    hole = B.masks([B.blob(0.5, 0.655, 0.040, 8, 0.04, 6), [(0.484, 0.67), (0.516, 0.67), (0.532, 0.775), (0.468, 0.775)]], 0.002, 7)
    p.lay(hole, B.ramp(np.full((N, N), 0.02, np.float32), STEEL))
    p.light(B.mask([(0.468, 0.775), (0.532, 0.775), (0.538, 0.788), (0.462, 0.788)], 0, 9), STEEL[5], 0.6)
    for k, (x, y) in enumerate([(0.235, 0.53), (0.765, 0.53), (0.235, 0.87), (0.765, 0.87)]):
        p.form(B.mask(B.blob(x, y, 0.020, 6, 0.05, 20 + k), 0), STEEL, "pillow", r=0.02, lo=0.3, hi=1.0, seam=2.5, under=0.4)
    return p.finish(edge=0.024, edge_col=(5, 5, 12), glow=((120, 130, 170), 30, 0.25), bloom=0.25)


def claw():
    """Maul: three gashes torn across the slab, white-hot down their middles."""
    g = B.slab((26, 5, 10), (112, 30, 14), seed=7, focus=(0.52, 0.50), cells=8, reach=0.72)
    p = B.Paint(g, seed=7)
    rips = [((0.76, 0.02), (0.07, 0.62), 0.062, -0.08), ((0.95, 0.10), (0.20, 0.93), 0.076, -0.09), ((1.02, 0.40), (0.50, 1.02), 0.060, -0.07)]
    for k, (b, t, wd, bend) in enumerate(rips):
        p.behind(B.blur(B.mask(B.leaf(b, t, wd * 1.9, bend, fat=0.45, n=7), 0.004, 40 + k), 6), (60, 6, 10), 0.75)
    for k, (b, t, wd, bend) in enumerate(rips):
        m = B.mask(B.leaf(b, t, wd, bend, fat=0.45, n=7), 0.004, k)
        p.glowing(m, RIP, r=wd * 0.9, lo=0.05, hi=0.80, bands=3, soft=0.5)
        core = B.mask(B.leaf(B.along(b, t, 0.10), B.along(b, t, 0.88), wd * 0.40, bend * 0.80, fat=0.45, n=7), 0.003, 10 + k)
        p.light(core, RIP[6], 0.95, clip=m)
    for k, (x, y, r, rot) in enumerate([(0.16, 0.86, 0.034, 0.3), (0.40, 0.60, 0.022, 1.0), (0.84, 0.74, 0.030, 0.7), (0.10, 0.30, 0.024, 0.2),
                                        (0.62, 0.36, 0.018, 0.5)]):
        m = B.mask(B.blob(x, y, r, 5, 0.3, 60 + k, rot=rot), 0)
        p.form(m, STONE, "chisel", r=0.012, lo=0.10, hi=0.80, edge=(0.008, 0.3, -0.1))
    for k, (x, y, r) in enumerate([(0.30, 0.94, 0.014), (0.05, 0.76, 0.012), (0.66, 0.92, 0.012)]):
        p.glowing(B.mask(B.blob(x, y, r, 4, 0.3, 80 + k, rot=0.5), 0), RIP, r=0.012, lo=0.4, hi=0.9)
    return p.finish(edge=0.022, edge_col=(26, 3, 8), glow=((255, 70, 30), 26, 0.42), bloom=0.60)


def roar():
    """Roar: a beast's head thrown up, jaws wide, the sound leaving it in three cuts."""
    g = B.slab((30, 14, 6), (136, 76, 16), seed=9, focus=(0.56, 0.50), cells=8, kind="burst", reach=0.76)
    p = B.Paint(g, seed=9)
    M = (0.43, 0.545)
    for k, (r0, r1, a0, a1) in enumerate([(0.360, 0.412, -34, 34), (0.468, 0.530, -34, 30), (0.590, 0.662, -34, 26)]):
        m = B.mask(B.arc(M[0], M[1], r0, r1, a0, a1, n=10, taper=(1.0, 1.0)), 0.003, k)
        p.glowing(m, AMBER, r=0.022, lo=0.46 - k * 0.06, hi=1.0 - k * 0.08, bands=2, soft=0.5, hot=0.8 - k * 0.2)
    inside = B.mask([(0.22, 0.50), (0.30, 0.46), (0.40, 0.40), (0.52, 0.33), (0.63, 0.27), (0.60, 0.50), (0.56, 0.76), (0.46, 0.72),
                     (0.34, 0.62)], 0.002, 5)
    p.facet(inside, BLOOD, 0.02, 0.40, 0)
    tongue = B.mask(B.leaf((0.27, 0.545), (0.52, 0.60), 0.048, -0.035, n=6), 0.002, 6)
    p.form(tongue, BLOOD, "pillow", r=0.05, lo=0.35, hi=0.95, seam=3.0)
    teeth = [[(0.585, 0.290), (0.640, 0.268), (0.622, 0.440)], [(0.495, 0.342), (0.548, 0.316), (0.532, 0.425)],
             [(0.415, 0.388), (0.462, 0.364), (0.448, 0.445)], [(0.345, 0.432), (0.388, 0.410), (0.374, 0.470)],
             [(0.495, 0.742), (0.558, 0.766), (0.548, 0.600)], [(0.405, 0.672), (0.458, 0.712), (0.452, 0.606)],
             [(0.325, 0.606), (0.368, 0.642), (0.366, 0.570)]]
    for k, tri in enumerate(teeth):
        m = B.mask(tri, 0.0015, 10 + k)
        p.facet(m, BONE, 0.96, 0.62, 0, edge=(0.008, 0.0, -0.18), seam=3.0)
    head = B.mask([(-0.04, 0.34), (0.02, 0.20), (0.10, 0.04), (0.19, 0.20), (0.26, 0.215), (0.33, 0.205), (0.40, 0.235), (0.52, 0.165),
                   (0.64, 0.125), (0.705, 0.160), (0.695, 0.232), (0.63, 0.270), (0.52, 0.330), (0.40, 0.400), (0.30, 0.460),
                   (0.22, 0.500), (0.165, 0.600), (0.11, 0.555), (0.07, 0.635), (0.02, 0.585), (-0.04, 0.63)], 0.004, 20)
    jaw = B.mask([(0.22, 0.50), (0.34, 0.62), (0.46, 0.72), (0.56, 0.76), (0.605, 0.812), (0.545, 0.885), (0.42, 0.870), (0.36, 0.915),
                  (0.30, 0.835), (0.23, 0.885), (0.17, 0.800), (0.08, 0.870), (-0.04, 0.84), (-0.04, 0.58), (0.02, 0.59),
                  (0.12, 0.575)], 0.004, 21)
    p.form(jaw, FUR, "soft", r=0.10, lo=0.02, hi=0.56, edge=(0.016, 0.20, -0.10), seam=4.0, under=0.45)
    p.form(head, FUR, "soft", r=0.11, lo=0.06, hi=0.74, edge=(0.018, 0.26, -0.12), seam=4.0, under=0.45)
    # planes of fur: the light on the top of the muzzle and the brow, the cheek's ruff, the shadow under the lip
    p.light(B.mask([(0.41, 0.245), (0.52, 0.180), (0.635, 0.140), (0.640, 0.185), (0.52, 0.238), (0.43, 0.292)], 0.003, 22), FUR[5], 0.55, clip=head)
    p.light(B.mask([(0.21, 0.225), (0.33, 0.215), (0.385, 0.245), (0.30, 0.262), (0.22, 0.262)], 0.003, 23), FUR[5], 0.45, clip=head)
    p.light(B.mask([(0.06, 0.40), (0.20, 0.345), (0.165, 0.42), (0.25, 0.415), (0.15, 0.50), (0.19, 0.52), (0.07, 0.575), (0.02, 0.52)],
                   0.003, 24), FUR[4], 0.45, clip=head)
    p.light(B.mask([(0.03, 0.22), (0.10, 0.07), (0.115, 0.20), (0.06, 0.30)], 0.003, 32), FUR[5], 0.40, clip=head)
    p.shade(B.mask([(0.30, 0.46), (0.40, 0.40), (0.52, 0.33), (0.63, 0.27), (0.62, 0.235), (0.50, 0.290), (0.38, 0.360), (0.28, 0.425)],
                   0.002, 25), 0.50, clip=head)
    p.shade(B.mask([(0.115, 0.20), (0.11, 0.09), (0.18, 0.205)], 0.002, 26), 0.55, clip=head)
    p.lay(B.mask([(0.640, 0.126), (0.705, 0.160), (0.695, 0.215), (0.648, 0.190)], 0.002, 27), B.ramp(np.full((N, N), 0.03, np.float32), FUR))
    p.light(B.mask([(0.655, 0.140), (0.690, 0.158), (0.680, 0.170), (0.655, 0.158)], 0, 28), FUR[5], 0.6)
    p.shade(B.mask([(0.265, 0.268), (0.385, 0.240), (0.392, 0.262), (0.275, 0.292)], 0.002, 29), 0.75, clip=head)
    eye = B.mask([(0.292, 0.292), (0.372, 0.268), (0.360, 0.305), (0.305, 0.318)], 0.0015, 30)
    p.light(eye, AMBER[5], 1.0, clip=head, hot=1.0)
    p.light(B.mask([(0.25, 0.60), (0.36, 0.69), (0.50, 0.775), (0.50, 0.80), (0.34, 0.735), (0.22, 0.65)], 0.003, 31), FUR[4], 0.40, clip=jaw)
    p.shade(B.mask([(0.10, 0.70), (0.30, 0.80), (0.52, 0.86), (0.50, 0.90), (0.30, 0.92), (0.05, 0.90)], 0.003, 33), 0.35, clip=jaw)
    return p.finish(edge=0.024, edge_col=(24, 8, 6), glow=((255, 150, 30), 28, 0.36), bloom=0.45)


def bite():
    """Bite: the jaws from inside, closing; the frame is the mouth."""
    g = B.slab((30, 3, 14), (150, 16, 26), seed=10, focus=(0.5, 0.53), cells=8, kind="burst", reach=0.62, lift=1.15)
    p = B.Paint(g, seed=10)
    flash = B.mask(B.grow(B.star(0.5, 0.535, 0.20, 0.035, k=4, rot=math.pi / 2), 0.5, 0.535, 2.1, 0.62), 0.002, 1)
    p.behind(B.blur(flash, 2.0), (255, 226, 170), 0.95)
    p.behind(B.blur(flash, 14.0), (255, 150, 90), 0.55)

    def tooth(a, b, tip, seed, big=False):
        mid = ((a[0] + b[0]) / 2 + (0.012 if big else 0.006), (a[1] + b[1]) / 2)
        lit_, dark = B.mask([a, mid, tip], 0.0015, seed), B.mask([mid, b, tip], 0.0015, seed + 1)
        both = np.maximum(lit_, dark)
        p.under(both, 0.35)
        p.seam(both, 3.5, (40, 8, 30))
        down = tip[1] > a[1]
        p.facet(lit_, BONE, 0.98 if down else 0.72, 0.74 if down else 0.94, 90, edge=(0.010, 0.06, 0.0))
        p.facet(dark, BONE, 0.60 if down else 0.36, 0.34 if down else 0.56, 90, edge=(0.010, 0.0, -0.10))
        ridge = B.mask([(mid[0] - 0.006, mid[1]), (mid[0] + 0.004, mid[1]), tip], 0.0, seed + 2)
        p.light(ridge, BONE[6], 0.8, clip=both)

    tooth((0.03, 0.20), (0.185, 0.21), (0.10, 0.40), 10)
    tooth((0.815, 0.21), (0.97, 0.20), (0.90, 0.40), 14)
    tooth((0.405, 0.245), (0.50, 0.255), (0.455, 0.415), 18)
    tooth((0.50, 0.255), (0.595, 0.245), (0.545, 0.415), 22)
    tooth((0.355, 0.805), (0.47, 0.785), (0.418, 0.645), 26)
    tooth((0.53, 0.785), (0.645, 0.805), (0.582, 0.645), 30)
    tooth((0.035, 0.825), (0.225, 0.805), (0.142, 0.455), 34, True)
    tooth((0.775, 0.805), (0.965, 0.825), (0.858, 0.455), 38, True)
    tooth((0.195, 0.205), (0.405, 0.205), (0.312, 0.635), 42, True)
    tooth((0.595, 0.205), (0.805, 0.205), (0.688, 0.635), 46, True)
    upper = B.mask([(-0.04, -0.04), (1.04, -0.04), (1.04, 0.195), (0.90, 0.250), (0.80, 0.215), (0.70, 0.262), (0.60, 0.232),
                    (0.50, 0.290), (0.40, 0.232), (0.30, 0.262), (0.20, 0.215), (0.10, 0.250), (-0.04, 0.195)], 0.003, 50)
    lower = B.mask([(-0.04, 1.04), (1.04, 1.04), (1.04, 0.83), (0.87, 0.775), (0.76, 0.815), (0.59, 0.760), (0.50, 0.800),
                    (0.41, 0.760), (0.24, 0.815), (0.13, 0.775), (-0.04, 0.83)], 0.003, 51)
    p.form(upper, BLOOD, "soft", r=0.07, lo=0.04, hi=0.50, edge=(0.016, 0.18, -0.20), seam=4.0, under=0.55, grad=(90, 0.14))
    p.form(lower, BLOOD, "soft", r=0.07, lo=0.03, hi=0.40, edge=(0.016, 0.24, -0.10), seam=4.0, under=0.3, grad=(90, -0.22))
    for k, (x0, x1, y) in enumerate([(0.24, 0.36, 0.238), (0.64, 0.76, 0.238), (0.44, 0.56, 0.262)]):
        p.light(B.mask([(x0, y - 0.050), (x1, y - 0.046), (x1 - 0.02, y - 0.030), (x0 + 0.02, y - 0.032)], 0.002, 60 + k), BLOOD[5], 0.55, clip=upper)
    return p.finish(edge=0.020, edge_col=(26, 2, 12), glow=((255, 60, 50), 22, 0.30), bloom=0.55, shadow=None)


def arrow():
    """Shot: an arrow loosed, through two rings of the air it parts."""
    A, T = (0.90, 0.10), (0.11, 0.89)

    def pt(s, o):
        return B.along(A, T, s, o)

    g = B.slab((6, 24, 12), (34, 100, 38), seed=11, focus=(0.42, 0.58), cells=7, streak=(-45, 0.32), reach=0.74)
    p = B.Paint(g, seed=11)
    for k, (o, s0, s1, ww) in enumerate([(0.22, -0.10, 0.55, 0.030), (-0.20, -0.10, 0.48, 0.028), (0.38, 0.05, 0.50, 0.018),
                                         (-0.36, 0.02, 0.44, 0.018)]):
        p.behind(B.mask([pt(s0, o - ww), pt(s1, o), pt(s0, o + ww)], 0.002, k), (120, 200, 110), 0.50)
    ax = math.degrees(math.atan2(T[1] - A[1], T[0] - A[0]))
    for k, (s, r, th) in enumerate([(0.40, 0.25, 0.034), (0.60, 0.17, 0.028)]):
        c = pt(s, 0.0)
        ring = B.arc(c[0], c[1], r - th, r, 0, 360, n=14, taper=(0.0, 0.0))
        ring = B.turn(B.grow(B.turn(ring, c[0], c[1], -ax), c[0], c[1], 0.34, 1.0), c[0], c[1], ax)
        hole = B.arc(c[0], c[1], 0.0, r - th, 0, 360, n=14, taper=(0.0, 0.0))
        hole = B.turn(B.grow(B.turn(hole, c[0], c[1], -ax), c[0], c[1], 0.34, 1.0), c[0], c[1], ax)
        m = np.clip(B.mask(ring[:15], 0.002, 10 + k) - B.mask(hole[:15], 0.002, 12 + k), 0, 1)
        p.glowing(m, PALE, r=0.014, lo=0.35, hi=0.95, hot=0.5)
    shaft = B.mask([pt(0.06, 0.017), pt(0.80, 0.017), pt(0.80, -0.017), pt(0.06, -0.017)], 0.0015, 20)
    p.form(shaft, WOOD, "pillow", r=0.02, lo=0.15, hi=0.95, seam=3.5, under=0.4)
    for k, sg in enumerate((1, -1)):
        vane = B.mask([pt(0.040, 0.012 * sg), pt(-0.005, 0.090 * sg), pt(0.105, 0.098 * sg), pt(0.125, 0.072 * sg), pt(0.200, 0.094 * sg),
                       pt(0.270, 0.012 * sg)], 0.002, 22 + k)
        lit_side = sg < 0
        p.facet(vane, BLOOD, 0.84 if lit_side else 0.46, 0.60 if lit_side else 0.24, -45, edge=(0.010, 0.12, -0.10), seam=3.5, under=0.3)
        for j, s_ in enumerate((0.07, 0.15, 0.21)):
            p.shade(B.mask([pt(s_, 0.016 * sg), pt(s_ - 0.035, 0.085 * sg), pt(s_ - 0.027, 0.088 * sg), pt(s_ + 0.010, 0.016 * sg)], 0, 40 + j), 0.30, clip=vane)
    p.form(B.mask([pt(0.00, 0.018), pt(0.045, 0.018), pt(0.045, -0.018), pt(0.00, -0.018)], 0.001, 26), GOLD, "pillow", r=0.02, lo=0.2, hi=0.9, seam=3.0)
    tipp, neck, bl, br = pt(1.0, 0.0), pt(0.80, 0.0), pt(0.74, -0.092), pt(0.74, 0.092)
    hl, hd = B.mask([neck, bl, tipp], 0.002, 28), B.mask([neck, tipp, br], 0.002, 29)
    head = np.maximum(hl, hd)
    p.under(head, 0.4)
    p.seam(head, 4.0, (10, 14, 30))
    p.facet(hl, STEEL, 0.70, 0.96, 135, edge=(0.012, 0.10, 0.0))
    p.facet(hd, STEEL, 0.40, 0.18, 135, edge=(0.012, 0.0, -0.10))
    p.light(B.mask([pt(0.80, -0.006), pt(0.80, 0.006), tipp], 0, 30), STEEL[6], 0.9, clip=head)
    p.form(B.mask([pt(0.775, 0.026), pt(0.82, 0.026), pt(0.82, -0.026), pt(0.775, -0.026)], 0.001, 31), LEATHER, "pillow", r=0.02, lo=0.1, hi=0.8, seam=3.0)
    return p.finish(edge=0.024, edge_col=(4, 16, 10), glow=((120, 230, 110), 28, 0.34), bloom=0.40,
                    stars=[(0.15, 0.70, 0.05)], star_col=(244, 255, 240))


def axe():
    """Cleave: a war axe at the top of its swing, the edge to the light."""
    P0, P1 = (0.20, 0.99), (0.75, 0.19)

    def pt(s, o):
        return B.along(P0, P1, s, o)

    g = B.slab((22, 14, 10), (104, 70, 36), seed=13, focus=(0.40, 0.38), cells=8, kind="burst", reach=0.76)
    p = B.Paint(g, seed=13)
    for k, (r0, r1, a0, a1) in enumerate([(0.74, 0.80, 200, 262), (0.86, 0.90, 206, 250)]):
        p.behind(B.mask(B.arc(0.70, 1.00, r0, r1, a0, a1, n=9, taper=(1.0, 1.0)), 0.003, k), (236, 196, 130), 0.40)
    haft = B.mask([pt(-0.08, 0.030), pt(1.09, 0.027), pt(1.09, -0.027), pt(-0.08, -0.030)], 0.002, 2)
    p.form(haft, WOOD, "pillow", r=0.03, lo=0.10, hi=0.92)
    for k, s_ in enumerate((0.08, 0.15, 0.22, 0.29)):
        p.form(B.mask([pt(s_, 0.036), pt(s_ + 0.045, 0.036), pt(s_ + 0.045, -0.036), pt(s_, -0.036)], 0.001, 4 + k), LEATHER, "pillow",
               r=0.03, lo=0.0, hi=0.72, seam=2.5)
    spike = B.mask([pt(0.70, -0.02), pt(0.80, -0.170), pt(0.90, -0.02)], 0.002, 10)
    p.facet(spike, STEEL, 0.50, 0.24, 45, edge=(0.010, 0.14, -0.10), seam=3.5)
    edge_pts = [pt(0.455, 0.405), pt(0.53, 0.478), pt(0.63, 0.530), pt(0.75, 0.552), pt(0.87, 0.538), pt(0.975, 0.492), pt(1.06, 0.415)]
    inner_pts = [pt(0.540, 0.372), pt(0.575, 0.418), pt(0.650, 0.460), pt(0.750, 0.480), pt(0.855, 0.468), pt(0.940, 0.432), pt(0.995, 0.380)]
    cheek = [pt(0.66, 0.02), pt(0.635, 0.14), pt(0.575, 0.27)] + edge_pts + [pt(0.985, 0.30), pt(0.952, 0.16), pt(0.94, 0.02)]
    blade = B.mask(cheek, 0.003, 12)
    p.form(blade, STEEL, "chisel", r=0.026, lo=0.06, hi=0.62, seam=4.0, under=0.5, edge=(0.012, 0.10, -0.14), grad=(-50, 0.16))
    bevel = B.mask(edge_pts + inner_pts[::-1], 0.002, 13) * blade
    p.facet(bevel, STEEL, 0.74, 1.0, -30, hot=0.25)
    p.shade(B.mask(inner_pts + [pt(0.985, 0.362), pt(0.935, 0.412), pt(0.853, 0.447), pt(0.750, 0.458), pt(0.655, 0.439), pt(0.585, 0.400),
                                pt(0.552, 0.358)], 0.0015, 14), 0.60, clip=blade)
    groove = [pt(0.645, 0.255), pt(0.72, 0.300), pt(0.80, 0.310), pt(0.88, 0.292), pt(0.935, 0.250), pt(0.928, 0.232), pt(0.875, 0.268),
              pt(0.80, 0.285), pt(0.725, 0.276), pt(0.655, 0.235)]
    p.shade(B.mask(groove, 0.0015, 15), 0.62, clip=blade)
    p.light(B.mask(B.move(groove, 0.005, 0.008), 0.0015, 16), STEEL[5], 0.40, clip=blade * (1 - B.mask(groove, 0.0015, 15)))
    p.light(B.mask([pt(0.70, 0.07), pt(0.90, 0.07), pt(0.925, 0.20), pt(0.69, 0.20)], 0.003, 17), STEEL[4], 0.30, clip=blade)
    for k, nick in enumerate([[pt(0.665, 0.542), pt(0.680, 0.505), pt(0.700, 0.548)], [pt(0.905, 0.522), pt(0.910, 0.488), pt(0.930, 0.508)]]):
        p.lay(B.mask(nick, 0, 18 + k) * blade, B.ramp(np.full((N, N), 0.05, np.float32), STEEL))
    socket = B.mask([pt(0.64, 0.040), pt(0.96, 0.036), pt(0.96, -0.036), pt(0.64, -0.040)], 0.002, 20)
    p.form(socket, STEEL, "chisel", r=0.018, lo=0.16, hi=0.86, seam=3.5, under=0.4, edge=(0.008, 0.2, -0.2))
    for k, s_ in enumerate((0.71, 0.89)):
        p.form(B.mask(B.blob(*pt(s_, 0.0), 0.016, 6, 0.05, 30 + k), 0), GOLD, "pillow", r=0.016, lo=0.2, hi=1.0, seam=2.0)
    return p.finish(edge=0.024, edge_col=(16, 8, 8), glow=((255, 190, 110), 28, 0.30), bloom=0.36,
                    stars=[(0.20, 0.30, 0.065)], star_col=(255, 250, 236))


MAGE_GROUND = ((20, 7, 40), (98, 40, 132), (200, 130, 255))       # dark, mid, the light behind the hat: plum, which sets
                                                                    # the blue felt and the gold band off (amber and navy were tried)


ROYAL = [(14, 10, 52), (24, 26, 100), (36, 50, 160), (52, 80, 208), (84, 124, 236), (140, 176, 250), (214, 230, 255)]
PLUM = [(24, 8, 40), (52, 18, 78), (88, 36, 120), (126, 62, 160), (168, 100, 196), (210, 150, 226), (240, 208, 248)]


def cap():
    """The Mage's mark, painted: the pointed hat alone (Angel, Nov 30: "I liked just the mage cap better, no face,
    although it could use some work"). The cap he liked, with the brush's work in it: felt that turns from the
    light, folds where the point crooks over, a brim with a thickness, a band and a star clasp in gold, a patch and
    stars sewn on, a charm at the tip."""
    dark, mid, light = MAGE_GROUND
    g = B.slab(dark, mid, seed=14, focus=(0.5, 0.56), cells=8, kind="burst", reach=0.74, rays=8)
    p = B.Paint(g, seed=14)
    bx, by, rx, ry = 0.50, 0.745, 0.455, 0.125
    rim = [(bx + rx * math.cos(math.radians(a)), by + ry * math.sin(math.radians(a)) + (0.012 if 20 < a < 160 else 0.0)) for a in range(0, 360, 24)]
    under = B.mask(B.move(rim, 0.004, 0.034), 0.003, 1)
    p.form(under, ROYAL, "soft", r=0.05, lo=0.0, hi=0.34, edge=(0.012, 0.10, -0.06))
    brim = B.mask(rim, 0.003, 2)
    p.form(brim, ROYAL, "soft", r=0.07, lo=0.18, hi=0.78, edge=(0.014, 0.22, -0.10), grad=(20, -0.20), seam=3.5, soften=4.0)
    p.light(B.mask(B.arc(bx, by, 0.345, 0.375, 150, 262, n=9, taper=(1.0, 1.0), ry=ry / rx), 0.002, 3), ROYAL[6], 0.55, clip=brim)
    for a in list(range(22, 162, 10)) + list(range(200, 232, 10)) + list(range(318, 344, 10)):    # stitches round the brim
        x, y = bx + (rx - 0.045) * math.cos(math.radians(a)), by + (ry - 0.016) * math.sin(math.radians(a))
        p.light(B.mask(B.blob(x, y, 0.009, 4, 0.1, 40 + a, ry=0.005), 0), ROYAL[6], 0.75, clip=brim)
    cone_pts = [(0.232, 0.668), (0.292, 0.475), (0.360, 0.305), (0.440, 0.165), (0.535, 0.075), (0.655, 0.045), (0.765, 0.085),
                (0.825, 0.175), (0.800, 0.225), (0.715, 0.165), (0.635, 0.165), (0.590, 0.225), (0.648, 0.385), (0.715, 0.530),
                (0.768, 0.668), (0.665, 0.722), (0.500, 0.742), (0.335, 0.722)]
    cone = B.mask(cone_pts, 0.004, 5)
    p.form(cone, ROYAL, "soft", r=0.17, lo=0.06, hi=0.86, wrap=0.40, edge=(0.016, 0.20, -0.10), grad=(8, -0.26), seam=4.0, under=0.55, soften=6.0)
    # felt turns from the light in planes, and folds where the point crooks over
    p.light(B.mask([(0.262, 0.640), (0.318, 0.470), (0.385, 0.310), (0.455, 0.185), (0.490, 0.215), (0.425, 0.345), (0.372, 0.490), (0.340, 0.650)],
                   0.004, 6), ROYAL[5], 0.40, clip=cone)
    p.shade(B.mask([(0.590, 0.225), (0.648, 0.385), (0.715, 0.530), (0.768, 0.668), (0.690, 0.700), (0.640, 0.540), (0.580, 0.390), (0.545, 0.270)],
                   0.004, 7), 0.42, clip=cone)
    p.shade(B.mask([(0.455, 0.185), (0.555, 0.215), (0.600, 0.215), (0.640, 0.165), (0.590, 0.170), (0.520, 0.160)], 0.003, 8), 0.50, clip=cone)
    for k, (y0, x0, x1, th) in enumerate([(0.300, 0.415, 0.625, 0.040), (0.395, 0.385, 0.662, 0.036), (0.500, 0.372, 0.705, 0.034)]):
        crease = [(x1, y0 - th * 0.2), (x1 + 0.004, y0 + th * 0.9), ((x0 + x1) / 2, y0 + th * 1.35), (x0, y0 + th * 0.55), ((x0 + x1) / 2, y0 + th * 0.55)]
        p.shade(B.mask(crease, 0.003, 9 + k), 0.36 - 0.04 * k, clip=cone)
        p.light(B.mask(B.move(crease[1:4] + [((x0 + x1) / 2, y0 + th * 1.62), (x1 + 0.004, y0 + th * 1.25)], 0.0, 0.004), 0.002, 14 + k), ROYAL[5], 0.26, clip=cone)
    p.light(B.mask([(0.545, 0.082), (0.655, 0.056), (0.760, 0.094), (0.812, 0.170), (0.790, 0.170), (0.745, 0.118), (0.655, 0.090), (0.560, 0.108)],
                   0.003, 12), ROYAL[6], 0.50, clip=cone)
    # sewn on: a patch, three stars
    patch = B.mask(B.turn([(0.545, 0.420), (0.640, 0.420), (0.640, 0.505), (0.545, 0.505)], 0.59, 0.46, 14), 0.003, 13) * cone
    p.form(patch, PLUM, "chisel", r=0.012, lo=0.10, hi=0.70, edge=(0.008, 0.16, -0.12), seam=2.5, grad=(8, -0.18))
    for k, (x, y) in enumerate([(0.540, 0.428), (0.540, 0.462), (0.545, 0.498), (0.652, 0.452), (0.650, 0.486), (0.648, 0.520), (0.575, 0.412),
                                (0.612, 0.418), (0.585, 0.518), (0.622, 0.526)]):
        p.light(B.mask(B.blob(x, y, 0.0065, 4, 0.1, 60 + k), 0), ROYAL[6], 0.8, clip=cone)
    for k, (x, y, r) in enumerate([(0.360, 0.560, 0.036), (0.470, 0.270, 0.026), (0.520, 0.610, 0.022)]):
        p.light(B.mask(B.star(x, y, r, r * 0.34, k=4, rot=0.3), 0.0, 70 + k), GOLD[5], 0.95, clip=cone, hot=0.4)
    # the band and its clasp
    band_pts = [(0.250, 0.610), (0.335, 0.648), (0.500, 0.668), (0.665, 0.648), (0.750, 0.610), (0.768, 0.668), (0.665, 0.722), (0.500, 0.742),
                (0.335, 0.722), (0.232, 0.668)]
    band = B.mask(band_pts, 0.003, 20)
    p.form(band, GOLD, "chisel", r=0.020, lo=0.10, hi=0.96, edge=(0.010, 0.24, -0.22), grad=(8, -0.30), seam=3.5, under=0.45)
    for k, x in enumerate((0.300, 0.380, 0.620, 0.700)):
        y = 0.688 + 0.022 * (1 - abs(x - 0.5) / 0.27) ** 0.5
        p.form(B.mask(B.blob(x, y, 0.012, 6, 0.05, 30 + k), 0), GOLD, "pillow", r=0.012, lo=0.3, hi=1.0, seam=2.0)
    plate = B.mask(B.blob(0.485, 0.703, 0.052, 6, 0.04, 22, ry=0.048, rot=0.52), 0.002, 22)
    p.form(plate, GOLD, "chisel", r=0.014, lo=0.0, hi=0.62, edge=(0.008, 0.20, -0.20), seam=3.0, under=0.4)
    p.light(B.mask(B.star(0.485, 0.703, 0.040, 0.014, k=4), 0.0, 23), GOLD[6], 1.0, clip=plate, hot=0.8)
    charm = B.mask(B.blob(0.822, 0.238, 0.036, 4, 0.06, 24, rot=0.2), 0.002, 24)
    p.form(charm, GOLD, "pillow", r=0.036, lo=0.35, hi=1.0, seam=3.0, under=0.3, hot=0.7, gloss=(0.97, GOLD[6]))
    return p.finish(edge=0.024, edge_col=tuple(int(c * 0.55) for c in dark), glow=(light, 32, 0.50), bloom=0.40,
                    stars=[(0.165, 0.250, 0.075), (0.880, 0.480, 0.045), (0.130, 0.560, 0.035)], star_col=(255, 246, 220))


def hat3d():
    """The same mark made the way the game makes a creature's picture: a model in its own format, rendered
    (bust3.py), on the cap's ground."""
    import bust3
    dark, mid, light = MAGE_GROUND
    g = B.slab(dark, mid, seed=14, focus=(0.5, 0.56), cells=8, kind="burst", reach=0.74, rays=8)
    im = Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")
    k = int(N * 0.94)
    layer = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    layer.alpha_composite(bust3.emblem(k), ((N - k) // 2, (N - k) // 2 + int(0.02 * N)))
    im = glow(im, layer, light, 34, 0.75)
    im = cast(im, layer, dark=0.5)
    im.alpha_composite(layer)
    return im


mage = cap                                  # the Mage's mark in use


# ------------------------------------------------------------------------ what other scripts still ask this file for
def backdrop(dark, mid, cx=0.5, cy=0.5, rays=13, seed=1, lit=None):
    """A cell's ground alone, in a hue: the hewn slab one of the game's own pictures is laid on."""
    g = B.slab(dark, mid, seed=seed, focus=(cx, cy), cells=8, kind="burst", reach=0.74)
    return Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")


CAST = True                                 # a subject throws a shadow on what is behind it (the fourth pass)


def cast(base, layer, dx=0.032, dy=0.046, soft=4.0, dark=0.60):
    """A layer's shadow on the picture under it: down and to the right, flat, its edge firm."""
    if not CAST:
        return base
    ox, oy = int(dx * N), int(dy * N)
    a = ImageChops.offset(layer.split()[3].filter(ImageFilter.GaussianBlur(soft)), ox, oy)
    a.paste(0, (0, 0, ox, N))
    a.paste(0, (0, 0, N, oy))
    k = np.asarray(a, np.float32) / 255.0 * dark
    b = np.asarray(base).astype(np.float32)
    b[..., :3] *= (1 - k[..., None])
    return Image.fromarray(b.astype(np.uint8), "RGBA")


def glow(base, layer, colour, radius=30, strength=0.9):
    """Light from a layer laid on the picture under it: never past white."""
    a = np.asarray(layer.split()[3].filter(ImageFilter.GaussianBlur(radius)), np.float32) / 255.0 * strength
    b = np.asarray(base).astype(np.float32)
    c = np.array(colour, np.float32) / 255.0
    b[..., :3] = 255 - (255 - b[..., :3]) * (1 - np.clip(a, 0, 1)[..., None] * c[None, None, :])
    return Image.fromarray(b.astype(np.uint8), "RGBA")


ICONS = {"strike": strike, "fireball": fireball, "frost": frost, "guard": guard, "inferno": inferno, "potion": potion,
         "claw": claw, "roar": roar, "bite": bite, "arrow": arrow, "axe": axe, "lock": lock, "mage": mage, "hat3d": hat3d}
_DONE = {}


def painted(name, size=128):
    """An icon by name, size px across (painted once, then kept)."""
    if name not in _DONE:
        _DONE[name] = ICONS[name]().convert("RGBA")
    return _DONE[name].resize((size, size), Image.LANCZOS)


def sheet(names, cols=4, big=256):
    """Every icon at twice its size, at its size, and at the 72 px a cell shows it at."""
    cw, ch = big + 12, big + 12 + 128 + 12
    rows = (len(names) + cols - 1) // cols
    out = Image.new("RGB", (cols * cw + 12, rows * ch + 12), (26, 28, 38))
    for i, n in enumerate(names):
        x, y = 12 + (i % cols) * cw, 12 + (i // cols) * ch
        out.paste(painted(n, big).convert("RGB"), (x, y))
        out.paste(painted(n, 128).convert("RGB"), (x, y + big + 12))
        out.paste(painted(n, 72).convert("RGB"), (x + 140, y + big + 12 + 56))
    return out


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    names = [a for a in sys.argv[1:] if a in ICONS] or list(ICONS)
    sheet(names).save(OUT + ("painted.png" if len(names) == len(ICONS) else "painted_part.png"))
    if "mage" in names:
        painted("mage", N).save(OUT + "emblem_mage.png")              # the hero's picture, for a proof (real3.BUST)
    print("painted", len(names))
