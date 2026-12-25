"""Pictures of their own (Dec 24, 2026). A picture of the pages is a row of data (forms5.py: a thing, a colour, a way it happens), and a hundred and sixty rows out of forty
things gave pictures that looked alike at the size of a cell: nine with a stone, a die or a heart in the same ring, five sandglasses, two wolves. The thirty worst (measured by
colour and shape at 64 px) are painted here, each from what it does: loose stones circle a shield, whoever goes last is a snail, a bad roll that is none is a clover.

    a row of pictures.json with "how": "own" is painted by the function here that has its key; its ramp still gives the ground
    python3 forms5.py sheet ... as before; python3 kit6.py export Art_<Key>, python3 kit3.py for the cells
"""
import inspect
import math

import numpy as np

import brush3 as B
import paint3 as P
import paint4 as Q
from brush3 import N
from paint3 import AMBER, BONE, FIRE, GOLD, ICE, LEATHER, PALE, RIP, STEEL, STONE, TEAL, WOOD
from paint4 import EARTH, FLETCH, LEAF, MARBLE, NAVY, VIOLET, d20, shaft, sword

DARK = np.array([0.05, 0.02, 0.08], np.float32)


def F():
    import forms5
    return forms5


def at(x, y, r, deg=0.0, seed=0):
    return F().At(x, y, r, deg, seed)


def halo(p, x, y, r, col, k=0.8, px=16):
    """Light on the ground behind."""
    p.behind(B.blur(B.mask(B.blob(x, y, r, 18, 0.02, 1), 0), px), col, k)


def rays(p, x, y, r0, r1, n, col, k=0.5, wide=0.10, rot=0.0):
    ps = []
    for i in range(n):
        a = rot + 2 * math.pi * i / n
        ps.append([(x + r0 * math.cos(a - wide), y + r0 * math.sin(a - wide)), (x + r1 * math.cos(a - wide * 0.7), y + r1 * math.sin(a - wide * 0.7)), (x + r1 * math.cos(a + wide * 0.7), y + r1 * math.sin(a + wide * 0.7)),
                   (x + r0 * math.cos(a + wide), y + r0 * math.sin(a + wide))])
    p.behind(B.masks(ps, 0.001, 3), col, k)


def hole(p, m):
    p.lay(m, np.zeros((N, N, 3), np.float32) + DARK)


def kept(p):
    return p.c.copy(), p.a.copy(), p.hot.copy()


def half(p, was, m):
    """What was painted before was lies where m is not: two pictures of one thing, cut along a line."""
    k = m[..., None]
    p.c, p.a, p.hot = p.c * k + was[0] * (1 - k), p.a * m + was[1] * (1 - m), p.hot * m + was[2] * (1 - m)


# ------------------------------------------------------------------------------------------------------------------ the Tank
def LooseStones(p, s):
    """Stones that circle him: one behind, two before."""
    f = F()
    p.glowing(B.mask(B.arc(0.5, 0.55, 0.385, 0.415, 186, 354, n=20, ry=0.50), 0.001, s), PALE, r=0.014, lo=0.30, hi=0.72, hot=0.4)
    f.m_rock(p, at(0.74, 0.37, 0.105, 40, s + 3), EARTH)
    f.m_shield(p, at(0.5, 0.52, 0.27, 0, s + 5), TEAL)
    p.glowing(B.mask(B.arc(0.5, 0.55, 0.385, 0.425, 6, 174, n=20, ry=0.50), 0.001, s + 1), PALE, r=0.016, lo=0.45, hi=0.95, hot=0.7)
    f.m_rock(p, at(0.17, 0.62, 0.150, 10, s + 7), EARTH)
    f.m_rock(p, at(0.72, 0.76, 0.185, 70, s + 9), EARTH)


def ScarredShield(p, s):
    """The numbers that cannot hurt him any more, cut into it like a tally."""
    S = [(-0.72, -0.86), (-0.34, -0.98), (0.0, -0.84), (0.34, -0.98), (0.72, -0.86), (0.78, 0.02), (0.54, 0.62), (0.0, 1.06), (-0.54, 0.62), (-0.78, 0.02)]
    q = at(0.5, 0.51, 0.43)
    p.form(B.mask(q.pts(*S), 0.003, s), GOLD, "chisel", r=0.045, lo=0.10, hi=0.98, edge=(0.012, 0.22, -0.16), seam=4.0)
    f = B.mask(q.pts(*B.grow(S, 0.0, 0.04, 0.82)), 0.002, s + 1)
    p.form(f, NAVY, "soft", r=0.12, lo=0.16, hi=0.74, seam=4.0, grad=(70, -0.18), edge=(0.014, 0.16, -0.10))
    for k in range(4):
        x = -0.40 + 0.235 * k
        m = B.mask(B.leaf(q(x + 0.03, -0.50), q(x - 0.03, 0.40), 0.030, 0.006 * (-1) ** k, fat=0.5, n=6), 0.003, s + 2 + k)
        p.glowing(m, AMBER, r=0.020, lo=0.55, hi=1.0, seam=3.0, hot=0.9)
    p.under(B.mask(B.leaf(q(-0.62, 0.34), q(0.52, -0.42), 0.034, 0.0, fat=0.5, n=6), 0, s + 8), 0.5)
    p.glowing(B.mask(B.leaf(q(-0.62, 0.34), q(0.52, -0.42), 0.034, 0.010, fat=0.5, n=6), 0.003, s + 8), AMBER, r=0.022, lo=0.60, hi=1.0, seam=3.5, hot=1.0)


def Goad(p, s):
    """A bull that has seen red."""
    q = at(0.5, 0.54, 0.40)
    for sx in (-1, 1):
        h = B.mask(q.pts(*[(sx * x, y) for x, y in ((0.34, -0.50), (0.78, -0.46), (1.02, -0.66), (1.10, -1.08), (1.22, -0.62), (1.06, -0.24), (0.66, -0.12), (0.34, -0.20))]), 0.002, s + sx)
        p.form(h, BONE, "chisel", r=0.035, lo=0.10, hi=1.0, seam=4.0, under=0.4, edge=(0.012, 0.22, -0.16))
        p.form(B.mask(q.pts(*[(sx * x, y) for x, y in ((0.46, -0.14), (0.92, -0.10), (1.00, 0.06), (0.60, 0.16))]), 0.002, s + 3 + sx), LEATHER, "soft", r=0.05, lo=0.10, hi=0.80, seam=3.5, under=0.4)
    face = B.mask(q.pts((-0.46, -0.52), (-0.20, -0.72), (0.20, -0.72), (0.46, -0.52), (0.52, -0.02), (0.34, 0.46), (0.40, 0.78), (0.22, 1.02), (-0.22, 1.02), (-0.40, 0.78), (-0.34, 0.46), (-0.52, -0.02)), 0.003, s + 6)
    p.form(face, LEATHER, "chisel", r=0.09, lo=0.12, hi=0.96, seam=4.5, under=0.5, edge=(0.016, 0.28, -0.14))
    p.form(B.mask(q.pts((-0.26, -0.70), (0.0, -0.86), (0.26, -0.70), (0.16, -0.34), (0.0, -0.18), (-0.16, -0.34)), 0.006, s + 7), WOOD, "chisel", r=0.03, lo=0.10, hi=0.75, seam=3.0)
    muzzle = B.mask(q.pts((-0.36, 0.52), (0.36, 0.52), (0.42, 0.80), (0.24, 1.04), (-0.24, 1.04), (-0.42, 0.80)), 0.003, s + 8)
    p.form(muzzle, Q.ROSE, "soft", r=0.08, lo=0.18, hi=0.80, seam=3.5, edge=(0.012, 0.2, -0.12))
    for sx in (-1, 1):
        hole(p, B.mask(q.pts((sx * 0.10, 0.70), (sx * 0.26, 0.64), (sx * 0.24, 0.82)), 0.001, s + 9))
        p.shade(B.mask(q.pts((sx * 0.10, -0.12), (sx * 0.48, -0.26), (sx * 0.44, 0.02), (sx * 0.18, 0.10)), 0.001, s + 10), 0.6, clip=face)
        p.glowing(B.mask(q.pts((sx * 0.16, -0.02), (sx * 0.42, -0.16), (sx * 0.36, 0.04)), 0.001, s + 11), FIRE, r=0.016, lo=0.62, hi=1.0, hot=1.0)
        p.light(B.mask(B.leaf(q(sx * 0.42, 0.84), q(sx * 1.02, 0.66), 0.045, 0.02 * sx, fat=0.6, n=6), 0.003, s + 12), PALE[5], 0.0)
        p.behind(B.blur(B.mask(B.leaf(q(sx * 0.40, 0.82), q(sx * 1.14, 0.62), 0.060, 0.03 * sx, fat=0.62, n=7), 0.004, s + 13), 2.4), PALE[5], 0.75)
    p.form(B.mask(B.arc(*q(0.0, 0.90), 0.055, 0.088, -10, 190, n=14, taper=(0.0, 0.0)), 0.001, s + 14), GOLD, "pillow", r=0.02, lo=0.2, hi=1.0, seam=3.0, under=0.4)


def ComeOnThen(p, s):
    """The one that swung at him lies on its back and sees stars."""
    f = F()
    p.behind(B.blur(B.mask(B.blob(0.50, 0.93, 0.44, 14, 0.05, s, ry=0.060), 0.003, s), 3), AMBER[3], 0.55)
    for k, (a, b, w) in enumerate((((0.70, 0.74), (0.93, 0.40), 0.074), ((0.74, 0.82), (1.00, 0.62), 0.070))):          # its feet in the air
        p.form(B.mask(B.leaf(a, b, w, 0.02, fat=0.72, n=7), 0.004, s + 4 + k), f.SHADE, "soft", r=0.05, lo=0.24, hi=1.0, seam=4.0, edge=(0.014, 0.2, -0.1))
    f.pawn(p, 0.80, 0.735, 0.66, s + 2, tilt=-97)
    for k, (x, y, r) in enumerate(((0.10, 0.40, 0.095), (0.30, 0.19, 0.130), (0.55, 0.26, 0.090))):
        f.m_star(p, at(x, y, r, 12 + 20 * k, s + 8 + k), GOLD)
    p.glowing(B.mask(B.arc(0.33, 0.44, 0.265, 0.285, 190, 346, n=14, taper=(1.0, 1.0), ry=0.70), 0.001, s + 12), GOLD, r=0.01, lo=0.5, hi=0.9)


# --------------------------------------------------------------------------------------------------------------- the Warrior
def Aftershock(p, s):
    """The ground breaks, and the shock goes out in rings."""
    for k, r in enumerate((0.17, 0.30, 0.43)):
        p.glowing(B.mask(B.arc(0.5, 0.64, r, r + 0.052 - 0.006 * k, 204, 336, n=16, taper=(0.8, 0.8)), 0.002, s + k), AMBER, r=0.024, lo=0.62 - 0.14 * k, hi=1.0 - 0.12 * k, bands=2, seam=3.0, hot=0.9 - 0.2 * k)
    for sx, pts in ((-1, [(0.04, 0.70), (0.40, 0.62), (0.47, 0.70), (0.42, 0.78), (0.48, 0.86), (0.44, 0.98), (0.10, 0.96)]), (1, [(0.96, 0.70), (0.62, 0.61), (0.53, 0.66), (0.50, 0.76), (0.55, 0.85), (0.51, 0.98), (0.90, 0.96)])):
        p.form(B.mask(pts, 0.004, s + 5 + sx), EARTH, "chisel", r=0.05, lo=0.10, hi=0.95, seam=4.0, edge=(0.016, 0.30, -0.14))
    p.glowing(B.mask([(0.50, 0.63), (0.47, 0.71), (0.44, 0.78), (0.50, 0.86), (0.46, 0.98), (0.51, 0.98), (0.55, 0.85), (0.50, 0.76), (0.54, 0.67)], 0.002, s + 8), FIRE, r=0.016, lo=0.60, hi=1.0, hot=1.0)
    for k, (x, y, r) in enumerate(((0.26, 0.52, 0.050), (0.76, 0.50, 0.060), (0.14, 0.60, 0.032), (0.88, 0.60, 0.036))):
        p.form(B.mask(B.blob(x, y, r, 6, 0.14, s + 10 + k), 0.002, s + 10 + k), EARTH, "chisel", r=0.02, lo=0.2, hi=1.0, seam=3.0)


def NeverTwice(p, s):
    """A die whose dead half has turned to gold."""
    grey = [(16, 14, 22), (36, 32, 44), (62, 56, 74), (92, 86, 106), (128, 120, 138), (172, 164, 178), (226, 220, 228)]
    d20(p, (0.47, 0.52), 0.40, grey, s, face=grey, lit=0.9)
    was = kept(p)
    d20(p, (0.47, 0.52), 0.40, AMBER, s, face=GOLD)
    zig = [(0.62, -0.1), (0.52, 0.20), (0.60, 0.34), (0.42, 0.50), (0.53, 0.66), (0.36, 0.82), (0.40, 1.1), (1.1, 1.1), (1.1, -0.1)]
    m = B.mask(zig, 0.0, s + 1)
    half(p, was, m)
    ln = (1 - B.smooth(1.5, 4.5, np.abs(B.din(m) - B.dout(m)))) * np.clip(p.a, 0, 1)
    p.lay(ln, np.zeros((N, N, 3), np.float32) + np.asarray(GOLD[6], np.float32) / 255, hot=1.0)
    F().m_star(p, at(0.80, 0.22, 0.165, 10, s + 3), GOLD)


def Counterweight(p, s):
    """A weight of iron come down."""
    for k, (x, l, d) in enumerate(((0.07, 0.17, 196), (0.93, 0.17, -16), (0.14, 0.13, 226), (0.86, 0.13, -46))):
        a = math.radians(d)
        p.glowing(B.mask(B.leaf((x, 0.86), (x + l * math.cos(a), 0.86 + l * math.sin(a)), 0.028, 0.0, n=5), 0.002, s + k), AMBER, r=0.014, lo=0.45, hi=0.95)
    p.form(B.mask(B.arc(0.5, 0.245, 0.085, 0.150, 0, 360, n=30), 0.001, s + 5), STEEL, "pillow", r=0.035, lo=0.08, hi=0.92, seam=4.0)
    p.form(B.mask([(0.43, 0.33), (0.57, 0.33), (0.60, 0.44), (0.40, 0.44)], 0.002, s + 6), STEEL, "chisel", r=0.03, lo=0.10, hi=0.85, seam=4.0, under=0.4)
    body = B.mask([(0.30, 0.41), (0.70, 0.41), (0.88, 0.90), (0.12, 0.90)], 0.004, s + 7)
    p.form(body, STEEL, "chisel", r=0.10, lo=0.04, hi=0.80, seam=4.5, under=0.55, edge=(0.018, 0.30, -0.16), grad=(-30, 0.12))
    F().m_hammer(p, at(0.47, 0.68, 0.165, -45, s + 8), GOLD)
    p.light(B.mask([(0.335, 0.45), (0.37, 0.45), (0.25, 0.83), (0.20, 0.83)], 0.001, s + 9), STEEL[6], 0.55, clip=body)


def HotBlood(p, s):
    """A heart that burns."""
    f = F()
    for k, (x, tip, w, b) in enumerate(((0.24, (0.12, 0.20), 0.12, -0.03), (0.76, (0.88, 0.18), 0.12, 0.03), (0.36, (0.30, 0.05), 0.13, -0.02), (0.64, (0.70, 0.06), 0.13, 0.02), (0.50, (0.51, -0.02), 0.15, 0.01))):
        f.tongue(p, (x, 0.62), tip, w, FIRE, s + 10 * k, b)
    f.m_heart(p, at(0.5, 0.61, 0.36, 0, s + 60), RIP)
    q = at(0.5, 0.61, 0.36)
    p.glowing(B.mask([q(0.10, -0.36), q(-0.18, 0.06), q(0.02, 0.10), q(-0.10, 0.52), q(0.26, 0.00), q(0.05, -0.04)], 0.002, s + 70), AMBER, r=0.03, lo=0.62, hi=1.0, seam=3.0, hot=1.0)


def PassItOn(p, s):
    """One torch lights the next."""
    f = F()
    halo(p, 0.5, 0.32, 0.30, AMBER[4], 0.45, 18)
    for sx in (-1, 1):
        a, b = (0.5 + sx * 0.36, 0.99), (0.5 + sx * 0.115, 0.50)
        p.form(B.mask([B.along(a, b, 0, 0.034), B.along(a, b, 1.0, 0.046), B.along(a, b, 1.0, -0.046), B.along(a, b, 0, -0.034)], 0.002, s + sx), WOOD, "pillow", r=0.035, lo=0.12, hi=0.95, seam=4.0, under=0.4)
        for t in (0.18, 0.44):
            p.form(B.mask([B.along(a, b, t, 0.046), B.along(a, b, t + 0.10, 0.048), B.along(a, b, t + 0.10, -0.048), B.along(a, b, t, -0.046)], 0.001, s + 3), LEATHER, "pillow", r=0.03, lo=0.1, hi=0.8, seam=3.0)
        p.form(B.mask([B.along(a, b, 0.90, 0.062), B.along(a, b, 1.08, 0.084), B.along(a, b, 1.08, -0.084), B.along(a, b, 0.90, -0.062)], 0.001, s + 5), GOLD, "chisel", r=0.03, lo=0.15, hi=1.0, seam=3.5, under=0.4)
    for k, (x, tip, w, bd) in enumerate(((0.36, (0.20, 0.10), 0.11, -0.03), (0.64, (0.80, 0.10), 0.11, 0.03), (0.43, (0.37, 0.00), 0.12, -0.02), (0.57, (0.63, 0.01), 0.12, 0.02), (0.50, (0.51, -0.03), 0.13, 0.01))):
        f.tongue(p, (x, 0.47), tip, w, FIRE, s + 20 + 10 * k, bd)


# ------------------------------------------------------------------------------------------------------------------ the Mage
def Quickstone(p, s):
    """The stone shield, quick as lightning."""
    for k, (y, x0, w) in enumerate(((0.28, 0.02, 0.020), (0.50, -0.02, 0.028), (0.72, 0.05, 0.020))):
        p.light(B.mask([(x0, y), (0.34, y - w), (0.34, y + w)], 0.0, s + k), PALE[5], 0.0)
        p.behind(B.mask([(x0, y), (0.40, y - w), (0.40, y + w)], 0.001, s + k), PALE[5], 0.75)
    F().m_shield(p, at(0.54, 0.51, 0.39, -7, s + 4), EARTH)
    bolt = [(0.72, 0.02), (0.36, 0.53), (0.55, 0.53), (0.40, 0.99), (0.84, 0.41), (0.62, 0.41)]
    m = B.mask(bolt, 0.002, s + 5)
    p.under(m, 0.6)
    p.glowing(m, AMBER, r=0.05, lo=0.52, hi=1.0, bands=3, seam=5.0, hot=1.0)
    p.light(B.mask([(0.69, 0.10), (0.44, 0.49), (0.60, 0.49), (0.50, 0.80), (0.74, 0.45), (0.56, 0.45)], 0.001, s + 6), GOLD[6], 0.9, clip=m, hot=1.0)


def StoneBlood(p, s):
    """A drop of blood, grown over with stone."""
    f = F()
    halo(p, 0.5, 0.52, 0.34, RIP[4], 0.5, 18)
    f.m_drop(p, at(0.5, 0.56, 0.46, 0, s), RIP)
    for k, (x, y, r, d) in enumerate(((0.26, 0.74, 0.19, 0), (0.72, 0.78, 0.21, 50), (0.49, 0.90, 0.17, 20), (0.20, 0.52, 0.12, 80), (0.80, 0.55, 0.13, 130))):
        f.m_rock(p, at(x, y, r, d, s + 4 + 6 * k), EARTH)
    for k, (a, b) in enumerate((((0.33, 0.66), (0.42, 0.52)), ((0.66, 0.68), (0.60, 0.56)), ((0.50, 0.80), (0.50, 0.66)))):
        p.glowing(B.mask(B.leaf(a, b, 0.020, 0.0, n=5), 0.003, s + 40 + k), RIP, r=0.012, lo=0.6, hi=1.0, hot=0.9)


# ---------------------------------------------------------------------------------------------------------------- the Healer
def NoBadRoll(p, s):
    """Four leaves."""
    c = (0.5, 0.44)
    p.form(B.mask(B.leaf((0.62, 1.0), (0.505, 0.50), 0.030, 0.05, fat=0.5, n=8), 0.002, s), LEAF, "pillow", r=0.025, lo=0.12, hi=0.80, seam=4.0)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        x, y = c[0] + 0.225 * math.cos(a), c[1] + 0.225 * math.sin(a)
        q = at(x, y, 0.232, 45 + 90 * k + 90)
        H = [(0.0, 0.98), (-0.62, 0.36), (-0.92, -0.14), (-0.86, -0.54), (-0.56, -0.78), (-0.22, -0.74), (0.0, -0.46), (0.22, -0.74), (0.56, -0.78), (0.86, -0.54), (0.92, -0.14), (0.62, 0.36)]
        m = B.mask(q.pts(*H), 0.003, s + 2 + k)
        p.form(m, LEAF, "soft", r=0.12, lo=0.16, hi=0.96, seam=4.0, under=0.45, edge=(0.014, 0.24, -0.14))
        p.light(B.mask(B.leaf(q(0.0, 0.80), q(0.0, -0.36), 0.014, 0.0, fat=0.4, n=5), 0, s + 8 + k), LEAF[6], 0.75, clip=m)
        p.light(B.mask(q.pts((-0.66, -0.30), (-0.48, -0.56), (-0.26, -0.50), (-0.44, -0.24)), 0.002, s + 12 + k), LEAF[6], 0.35, clip=m)
    F().m_star(p, at(0.82, 0.16, 0.120, 8, s + 20), GOLD)


def LongVigil(p, s):
    """Two candles that burn the night through."""
    f = F()
    for x, y0, r in ((0.35, 0.24, 0.24), (0.67, 0.42, 0.20)):
        halo(p, x, y0, r, AMBER[4], 0.50, 14)
    dish = B.mask([(0.10, 0.84), (0.90, 0.84), (0.80, 0.95), (0.20, 0.95)], 0.002, s)
    p.form(dish, GOLD, "chisel", r=0.03, lo=0.10, hi=0.98, seam=4.0, edge=(0.012, 0.24, -0.18))
    for k, (x, top, w) in enumerate(((0.35, 0.42, 0.115), (0.67, 0.58, 0.115))):
        wax = [(x - w, 0.86), (x - w, top + 0.03), (x - w * 0.55, top - 0.015), (x + w * 0.35, top + 0.012), (x + w, top - 0.01), (x + w, 0.86)]
        m = B.mask(wax, 0.003, s + 2 + k)
        p.form(m, BONE, "pillow", r=0.09, lo=0.20, hi=1.0, wrap=0.4, seam=4.0, under=0.4)
        for j, (dx, ln) in enumerate(((-0.75, 0.20), (0.30, 0.13), (0.82, 0.24))):
            p.form(B.mask(B.leaf((x + dx * w, top), (x + dx * w, top + ln), 0.026, 0.0, fat=0.75, n=5), 0.002, s + 5 + j + 4 * k), BONE, "pillow", r=0.02, lo=0.40, hi=1.0, seam=2.0)
        p.form(B.mask([(x - 0.012, top + 0.01), (x + 0.012, top + 0.01), (x + 0.016, top - 0.055), (x - 0.006, top - 0.055)], 0.0, s + 14), STONE, "pillow", r=0.01, lo=0.0, hi=0.4)
        f.tongue(p, (x + 0.004, top - 0.030), (x + 0.012, top - 0.36), 0.092, AMBER, s + 20 + 10 * k, 0.012)


def LongDawn(p, s):
    """The sun comes up behind the hills and stays."""
    rays(p, 0.5, 0.56, 0.30, 0.86, 14, AMBER[4], 0.55, 0.085, 0.11)
    ball = B.mask(B.blob(0.5, 0.52, 0.30, 26, 0.006, s), 0.001, s)
    p.glowing(ball, AMBER, r=0.26, lo=0.58, hi=1.0, bands=4, soft=0.5, seam=4.0, hot=1.0)
    for pts, lo, hi, k in (([(-0.02, 1.02), (-0.02, 0.72), (0.18, 0.52), (0.34, 0.68), (0.46, 0.80), (0.50, 1.02)], 0.18, 0.70, 1), ([(1.02, 1.02), (1.02, 0.66), (0.86, 0.48), (0.66, 0.70), (0.52, 0.82), (0.48, 1.02)], 0.10, 0.58, 2)):
        m = B.mask(pts, 0.005, s + k)
        p.form(m, VIOLET, "chisel", r=0.10, lo=lo, hi=hi, seam=4.5, under=0.2, edge=(0.018, 0.34, -0.10))
    hill = B.mask([(-0.02, 1.02), (-0.02, 0.90), (0.24, 0.80), (0.50, 0.88), (0.78, 0.79), (1.02, 0.88), (1.02, 1.02)], 0.004, s + 4)
    p.form(hill, NAVY, "soft", r=0.06, lo=0.06, hi=0.62, seam=4.0, edge=(0.016, 0.34, -0.10))


def Fortune(p, s):
    """The wheel."""
    c, R = (0.5, 0.54), 0.41
    p.form(B.mask(B.blob(c[0], c[1], R, 36, 0.0, s), 0.0, s), GOLD, "chisel", r=0.035, lo=0.08, hi=0.98, seam=4.0, edge=(0.012, 0.24, -0.18))
    for k in range(8):
        a0, a1 = math.radians(45 * k - 22.5), math.radians(45 * k + 22.5)
        r = R - 0.055
        w = B.mask([c] + [(c[0] + r * math.cos(a0 + (a1 - a0) * j / 5), c[1] + r * math.sin(a0 + (a1 - a0) * j / 5)) for j in range(6)], 0.0, s + k)
        st, lo, hi = ((VIOLET, 0.62, 0.36), (BONE, 0.92, 0.66), (TEAL, 0.66, 0.40), (RIP, 0.60, 0.36))[k % 4]
        p.seam(w, 2.0, (20, 10, 24))
        p.facet(w, st, lo, hi, 70, edge=(0.010, 0.10, -0.10))
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        x, y = c[0] + (R - 0.027) * math.cos(a), c[1] + (R - 0.027) * math.sin(a)
        p.glowing(B.mask(B.blob(x, y, 0.021, 8, 0.0, s + 20), 0, s), AMBER, r=0.016, lo=0.6, hi=1.0, seam=2.0)
    p.form(B.mask(B.blob(c[0], c[1], 0.092, 16, 0.0, s + 30), 0.0, s), GOLD, "pillow", r=0.08, lo=0.12, hi=1.0, seam=4.0, under=0.5, gloss=(0.975, GOLD[6]))
    m = B.mask([(0.405, 0.035), (0.595, 0.035), (0.5, 0.255)], 0.002, s + 31)
    p.form(m, RIP, "chisel", r=0.035, lo=0.20, hi=0.95, seam=5.0, under=0.55, edge=(0.012, 0.26, -0.16))


def KeeptheChange(p, s):
    """A purse with a hole in it."""
    bag = B.mask([(0.30, 0.34), (0.66, 0.34), (0.80, 0.52), (0.88, 0.74), (0.74, 0.92), (0.24, 0.92), (0.10, 0.74), (0.17, 0.50)], 0.005, s)
    p.form(bag, LEATHER, "soft", r=0.17, lo=0.12, hi=1.0, seam=4.5, edge=(0.016, 0.26, -0.14))
    for k, x in enumerate((0.36, 0.49, 0.61)):
        p.shade(B.mask(B.leaf((x, 0.36), (x + (x - 0.49) * 0.9, 0.62), 0.018, 0.0, n=5), 0.002, s + 2 + k), 0.55, clip=bag)
    p.form(B.mask([(0.33, 0.34), (0.22, 0.14), (0.36, 0.20), (0.44, 0.10), (0.52, 0.19), (0.64, 0.10), (0.67, 0.20), (0.77, 0.15), (0.65, 0.34)], 0.004, s + 6), LEATHER, "chisel", r=0.04, lo=0.18, hi=1.0, seam=4.0, under=0.3)
    p.form(B.mask([(0.27, 0.31), (0.70, 0.31), (0.70, 0.385), (0.27, 0.385)], 0.003, s + 7), GOLD, "pillow", r=0.03, lo=0.12, hi=1.0, seam=3.5, under=0.45)
    q = at(0.47, 0.66, 0.15)
    p.glowing(B.mask(q.pts((-0.36, -0.60), (0.06, -0.94), (0.24, -0.94), (0.24, 0.72), (0.56, 0.72), (0.56, 1.0), (-0.44, 1.0), (-0.44, 0.72), (-0.12, 0.72), (-0.12, -0.40)), 0.002, s + 8), AMBER, r=0.03, lo=0.50, hi=1.0, seam=3.5, hot=0.6)
    for k, (x, y, r, sq) in enumerate(((0.84, 0.90, 0.095, 0.70), (0.16, 0.93, 0.085, 0.62), (0.93, 0.70, 0.065, 0.9))):
        m = B.mask(B.blob(x, y, r, 18, 0.0, s + 10 + k, ry=r * sq), 0.0, s)
        p.form(m, GOLD, "chisel", r=0.02, lo=0.12, hi=1.0, seam=4.0, under=0.5, edge=(0.010, 0.24, -0.18))
        p.glowing(B.mask(B.blob(x, y, r * 0.55, 14, 0.0, s + 14 + k, ry=r * sq * 0.55), 0, s), AMBER, r=0.03, lo=0.45, hi=0.9, seam=2.0)


def Spillover(p, s):
    """A cup that runs over."""
    halo(p, 0.5, 0.28, 0.30, LEAF[4], 0.55, 18)
    for k, (pts, r) in enumerate(((((0.44, 0.66), (0.56, 0.66), (0.545, 0.86), (0.455, 0.86)), 0.03), (((0.28, 0.95), (0.33, 0.85), (0.67, 0.85), (0.72, 0.95)), 0.03))):
        p.form(B.mask(pts, 0.002, s + k), GOLD, "chisel", r=r, lo=0.10, hi=0.98, seam=4.0, edge=(0.012, 0.24, -0.18))
    bowl = B.mask([(0.17, 0.30), (0.83, 0.30), (0.79, 0.50), (0.66, 0.66), (0.50, 0.71), (0.34, 0.66), (0.21, 0.50)], 0.003, s + 3)
    p.form(bowl, GOLD, "pillow", r=0.24, lo=0.10, hi=0.98, wrap=0.4, seam=4.5, under=0.3, edge=(0.014, 0.18, -0.12))
    p.form(B.mask([(0.40, 0.44), (0.50, 0.34), (0.60, 0.44), (0.50, 0.58)], 0.002, s + 4), LEAF, "chisel", r=0.05, lo=0.24, hi=1.0, seam=3.5)
    top = B.mask(B.blob(0.5, 0.285, 0.335, 24, 0.0, s + 5, ry=0.085), 0.002, s + 5)
    p.glowing(top, LEAF, r=0.07, lo=0.50, hi=1.0, bands=3, seam=4.0, hot=0.7)
    for k, (x, y, w, d) in enumerate(((0.21, 0.60, 0.070, -0.02), (0.40, 0.44, 0.046, 0.0), (0.77, 0.50, 0.062, 0.02), (0.60, 0.40, 0.036, 0.0))):
        x0 = 0.5 + (x - 0.5) * 0.96
        m = B.mask([(x0 - w * 0.55, 0.28), (x0 + w * 0.55, 0.28), (x + w * 0.62, y - w * 0.9), (x + w, y), (x + w * 0.6, y + w), (x - w * 0.6, y + w), (x - w, y), (x - w * 0.62, y - w * 0.9)], 0.003, s + 8 + k)
        p.under(m, 0.4)
        p.glowing(m, LEAF, r=0.035, lo=0.44, hi=0.96, bands=3, seam=3.5, hot=0.6)
        p.light(B.mask(B.leaf((x - w * 0.4, y - w), (x - w * 0.42, y + w * 0.3), 0.010, 0.0, n=4), 0, s + 14 + k), LEAF[6], 0.9, clip=m)
    for k, (x, y, r) in enumerate(((0.20, 0.84, 0.085), (0.80, 0.72, 0.062))):
        F().m_drop(p, at(x, y, r, 0, s + 20 + k), LEAF)


# ---------------------------------------------------------------------------------------------------------------- the Ranger
def OddandEven(p, s):
    """The arrow gives the mana back: a drop with a shaft through it."""
    F().m_drop(p, at(0.48, 0.57, 0.43, 0, s), F().MANA)
    a, b = (0.02, 0.76), (0.99, 0.36)
    shaft(p, a, b, s + 4, w=0.022, head=0.20, hw=0.090, vane=0.22, vw=0.090, fletch=FLETCH)
    c = (0.30, 0.645)
    p.light(B.mask(B.star(*c, 0.13, 0.03, 4, rot=0.4), 0.0, s + 6), (255, 255, 255), 0.9, hot=1.0)


def MarkedPrey(p, s):
    """A stag in the sights."""
    for k in range(4):
        p.glowing(B.mask(B.arc(0.5, 0.52, 0.425, 0.470, 90 * k + 14, 90 * k + 76, n=14, taper=(0.3, 0.3)), 0.001, s + k), RIP, r=0.022, lo=0.42, hi=0.95, hot=0.8)
        a = math.radians(90 * k)
        p.glowing(B.mask(B.leaf((0.5 + 0.49 * math.cos(a), 0.52 + 0.49 * math.sin(a)), (0.5 + 0.35 * math.cos(a), 0.52 + 0.35 * math.sin(a)), 0.026, 0.0, n=4), 0.001, s + 5 + k), RIP, r=0.02, lo=0.5, hi=1.0)
    q = at(0.5, 0.60, 0.30)
    for sx in (-1, 1):
        L = lambda *ps: [(sx * x, y) for x, y in ps]
        ant = B.masks([B.leaf(q(*L((0.16, -0.62))[0]), q(*L((0.74, -1.36))[0]), 0.034, 0.05 * sx, fat=0.45, n=7), B.leaf(q(*L((0.62, -1.10))[0]), q(*L((0.50, -1.72))[0]), 0.026, -0.02 * sx, n=6),
                       B.leaf(q(*L((0.36, -0.90))[0]), q(*L((0.16, -1.44))[0]), 0.024, 0.0, n=6), B.leaf(q(*L((0.70, -1.24))[0]), q(*L((1.12, -1.52))[0]), 0.024, 0.02 * sx, n=6),
                       B.leaf(q(*L((0.56, -1.04))[0]), q(*L((1.02, -1.00))[0]), 0.022, 0.0, n=6)], 0.002, s + 10 + sx)
        p.form(ant, BONE, "pillow", r=0.022, lo=0.14, hi=1.0, seam=4.0)
        p.form(B.mask(q.pts(*L((0.30, -0.48), (0.98, -0.66), (0.80, -0.28), (0.36, -0.18))), 0.003, s + 13 + sx), LEATHER, "soft", r=0.05, lo=0.14, hi=0.96, seam=4.0, under=0.3)
    face = B.mask(q.pts((-0.40, -0.60), (0.0, -0.74), (0.40, -0.60), (0.44, -0.14), (0.26, 0.44), (0.24, 0.84), (0.0, 1.02), (-0.24, 0.84), (-0.26, 0.44), (-0.44, -0.14)), 0.003, s + 16)
    p.form(face, LEATHER, "chisel", r=0.08, lo=0.18, hi=1.0, seam=4.5, under=0.45, edge=(0.016, 0.28, -0.12))
    p.light(B.mask(q.pts((-0.12, -0.60), (0.12, -0.60), (0.14, 0.50), (-0.14, 0.50)), 0.003, s + 17), BONE[5], 0.35, clip=face)
    p.form(B.mask(q.pts((-0.17, 0.72), (0.17, 0.72), (0.10, 0.98), (-0.10, 0.98)), 0.003, s + 18), STONE, "pillow", r=0.03, lo=0.0, hi=0.6, seam=2.5)
    for sx in (-1, 1):
        p.glowing(B.mask(q.pts((sx * 0.20, -0.14), (sx * 0.38, -0.22), (sx * 0.36, -0.02), (sx * 0.24, 0.02)), 0.001, s + 19), AMBER, r=0.014, lo=0.6, hi=1.0, seam=3.0, hot=0.9)


# ------------------------------------------------------------------------------------------------------------- the evolutions
def ThereandBack(p, s):
    """There, and back."""
    turn_ = B.mask(B.arc(0.77, 0.50, 0.150, 0.198, -82, 82, n=16, taper=(0.5, 0.5)), 0.001, s)
    p.glowing(turn_, GOLD, r=0.02, lo=0.45, hi=0.95, hot=0.7)
    shaft(p, (0.02, 0.36), (0.90, 0.28), s + 2, w=0.026, head=0.22, hw=0.105, vane=0.24, vw=0.100, fletch=FLETCH)
    shaft(p, (0.96, 0.66), (0.05, 0.76), s + 6, w=0.026, head=0.22, hw=0.105, vane=0.24, vw=0.100, fletch=AMBER)


def LongRain(p, s):
    """A cloud that rains arrows."""
    for k, (x, y, l) in enumerate(((0.22, 0.42, 0.44), (0.46, 0.46, 0.52), (0.70, 0.42, 0.46), (0.88, 0.40, 0.34))):
        shaft(p, (x + 0.05, y), (x - 0.06, y + l), s + 5 * k, w=0.017, head=0.15, hw=0.066, vane=0.13, vw=0.060, fletch=FLETCH)
    cloud = B.masks([B.blob(0.27, 0.30, 0.18, 14, 0.03, s + 30), B.blob(0.50, 0.23, 0.21, 14, 0.03, s + 31), B.blob(0.74, 0.29, 0.18, 14, 0.03, s + 32), [(0.12, 0.30), (0.90, 0.30), (0.86, 0.46), (0.16, 0.46)]], 0.004, s + 33)
    p.form(cloud, STEEL, "soft", r=0.15, lo=0.20, hi=0.96, wrap=0.4, seam=4.5, under=0.5, edge=(0.016, 0.20, -0.14))
    p.light(B.mask(B.arc(0.48, 0.25, 0.10, 0.165, 200, 300, n=10, taper=(1.0, 1.0), bulge=0.2), 0.003, s + 35), STEEL[6], 0.7, clip=cloud)


def DeadLast(p, s):
    """Whoever goes last from now on."""
    sh = F().SHADE
    body = B.mask([(0.04, 0.90), (0.12, 0.79), (0.42, 0.74), (0.63, 0.76), (0.70, 0.56), (0.80, 0.49), (0.92, 0.55), (0.93, 0.70), (0.85, 0.84), (0.76, 0.92)], 0.004, s)
    p.form(body, VIOLET, "soft", r=0.07, lo=0.16, hi=0.86, seam=4.5, edge=(0.016, 0.26, -0.12))
    for k, (x, y) in enumerate(((0.76, 0.30), (0.93, 0.33))):
        p.form(B.mask(B.leaf((0.80 + 0.05 * k, 0.54), (x, y + 0.02), 0.022, 0.0, fat=0.6, n=5), 0.002, s + 2 + k), VIOLET, "pillow", r=0.02, lo=0.2, hi=0.9, seam=3.5)
        p.glowing(B.mask(B.blob(x, y, 0.046, 10, 0.02, s + 4 + k), 0.0, s), RIP, r=0.03, lo=0.45, hi=1.0, seam=3.5, hot=0.9)
    p.shade(B.mask([(0.80, 0.70), (0.92, 0.66), (0.90, 0.72)], 0.001, s + 6), 0.8, clip=body)
    c, R = (0.39, 0.52), 0.305
    m = B.mask(B.blob(c[0], c[1], R, 22, 0.01, s + 8), 0.002, s + 8)
    p.form(m, LEAF, "pillow", r=0.22, lo=0.10, hi=0.92, wrap=0.4, seam=5.0, under=0.55, edge=(0.014, 0.20, -0.12))
    pts0, pts1 = [], []
    for i in range(46):                                                      # the turn of the shell
        t = i / 45
        a, r = math.radians(-30 + 860 * t), R * 0.98 * (1 - t) ** 0.85 + 0.012
        w = 0.030 * (1 - t) + 0.008
        pts0.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
        pts1.append((c[0] + max(0.0, r - w) * math.cos(a), c[1] + max(0.0, r - w) * math.sin(a)))
    for i in range(45):
        q = B.mask([pts0[i], pts0[i + 1], pts1[i + 1], pts1[i]], 0.0, s + 9)
        p.shade(q, 0.75, clip=m)
    shaft(p, (0.05, 0.02), (0.33, 0.42), s + 20, w=0.020, head=0.12, hw=0.06, vane=0.17, vw=0.080, fletch=AMBER)


def Firefly(p, s):
    """A little light that stays."""
    c = (0.40, 0.64)
    halo(p, c[0], c[1] + 0.03, 0.34, LEAF[4], 0.75, 22)
    rays(p, c[0], c[1] + 0.02, 0.24, 0.52, 9, LEAF[5], 0.38, 0.07, 0.2)
    for k, (tip, w, b) in enumerate((((0.10, 0.10), 0.115, -0.06), ((0.46, -0.02), 0.120, 0.05))):          # its wings
        m = B.mask(B.leaf((0.58, 0.44), tip, w, b, fat=0.60, n=9), 0.003, s + k)
        p.form(m, PALE, "soft", r=0.06, lo=0.44, hi=0.98, seam=4.0, under=0.3, edge=(0.012, 0.18, -0.16))
        p.shade(B.mask(B.leaf((0.56, 0.43), B.along((0.58, 0.44), tip, 0.88), 0.007, b, n=6), 0.0, s + 3 + k), 0.45, clip=m)
    tail = B.mask(B.leaf((0.62, 0.46), (0.13, 0.90), 0.185, 0.03, fat=0.62, n=10), 0.003, s + 6)
    p.glowing(tail, LEAF, r=0.13, lo=0.50, hi=1.0, bands=4, soft=0.5, seam=4.5, hot=1.0)
    for t in (0.26, 0.46, 0.66):
        a, b = B.along((0.62, 0.46), (0.13, 0.90), t, 0.22), B.along((0.62, 0.46), (0.13, 0.90), t + 0.03, -0.22)
        p.shade(B.mask(B.leaf(a, b, 0.012, 0.03, n=6), 0.0, s + 7), 0.45, clip=tail)
    p.form(B.mask(B.blob(0.655, 0.42, 0.120, 12, 0.03, s + 9), 0.003, s + 9), VIOLET, "pillow", r=0.10, lo=0.06, hi=0.74, seam=4.5, under=0.5)
    p.form(B.mask(B.blob(0.785, 0.31, 0.098, 12, 0.03, s + 10), 0.003, s + 10), VIOLET, "pillow", r=0.08, lo=0.10, hi=0.84, seam=4.5, under=0.45)
    for k, (tip, b) in enumerate((((0.83, 0.06), 0.03), ((0.98, 0.14), 0.03))):
        p.form(B.mask(B.leaf((0.80, 0.25), tip, 0.015, b, fat=0.5, n=7), 0.001, s + 12 + k), VIOLET, "pillow", r=0.012, lo=0.1, hi=0.7, seam=3.0)
    p.glowing(B.mask(B.blob(0.822, 0.295, 0.030, 9, 0.0, s + 15), 0.0, s), LEAF, r=0.02, lo=0.6, hi=1.0, seam=2.0, hot=1.0)


def StandingStones(p, s):
    """Three great stones that have stood there for ever."""
    p.glowing(B.mask([(0.33, 0.34), (0.67, 0.34), (0.70, 0.90), (0.30, 0.90)], 0.002, s), F().MANA, r=0.16, lo=0.40, hi=1.0, bands=4, soft=0.5, hot=0.8)
    F().m_star(p, at(0.5, 0.60, 0.150, 0, s + 2), PALE)
    for k, pts in enumerate(([(0.10, 0.95), (0.12, 0.34), (0.20, 0.28), (0.33, 0.30), (0.36, 0.95)], [(0.90, 0.95), (0.87, 0.32), (0.76, 0.28), (0.66, 0.31), (0.63, 0.95)])):
        p.form(B.mask(pts, 0.006, s + 3 + k), MARBLE, "chisel", r=0.07, lo=0.10, hi=0.90, seam=4.5, edge=(0.018, 0.28, -0.16), under=0.4)
    p.form(B.mask([(0.03, 0.31), (0.05, 0.12), (0.34, 0.08), (0.70, 0.10), (0.96, 0.13), (0.97, 0.30), (0.60, 0.34), (0.30, 0.33)], 0.006, s + 6), MARBLE, "chisel", r=0.07, lo=0.18, hi=1.0, seam=4.5, edge=(0.018, 0.28, -0.16), under=0.6)
    for k, (x, h) in enumerate(((0.04, 0.10), (0.16, 0.13), (0.38, 0.09), (0.60, 0.09), (0.84, 0.13), (0.95, 0.10))):
        p.form(B.mask([(x - 0.05, 0.97), (x - 0.02, 0.97 - h), (x + 0.005, 0.93 - h * 0.3), (x + 0.03, 0.97 - h * 0.9), (x + 0.06, 0.97)], 0.002, s + 9 + k), LEAF, "chisel", r=0.015, lo=0.18, hi=0.85, seam=3.0)


def EvenHands(p, s):
    """The scales stand level."""
    f = F()
    halo(p, 0.5, 0.42, 0.36, LEAF[3], 0.40, 26)
    for pts in ([(0.462, 0.16), (0.538, 0.16), (0.545, 0.88), (0.455, 0.88)], [(0.28, 0.96), (0.35, 0.86), (0.65, 0.86), (0.72, 0.96)]):
        p.form(B.mask(pts, 0.002, s), GOLD, "chisel", r=0.03, lo=0.10, hi=0.98, seam=4.0, under=0.35, edge=(0.012, 0.24, -0.18))
    for sx in (-1, 1):
        x = 0.5 + sx * 0.32
        for dx in (-0.135, 0.135):
            p.form(B.mask(B.leaf((x, 0.24), (x + dx, 0.63), 0.009, 0.0, fat=0.5, n=4), 0.0, s + 2), BONE, "pillow", r=0.01, lo=0.4, hi=0.95, seam=2.5)
        f.m_heart(p, at(x, 0.50, 0.130, 0, s + 4 + sx), LEAF)
        pan = B.mask([(x - 0.185, 0.62), (x + 0.185, 0.62), (x + 0.135, 0.72), (x + 0.05, 0.755), (x - 0.05, 0.755), (x - 0.135, 0.72)], 0.002, s + 7)
        p.form(pan, GOLD, "pillow", r=0.07, lo=0.12, hi=1.0, seam=4.0, under=0.4, edge=(0.012, 0.22, -0.16))
    p.form(B.mask([(0.10, 0.19), (0.44, 0.155), (0.56, 0.155), (0.90, 0.19), (0.90, 0.255), (0.56, 0.24), (0.44, 0.24), (0.10, 0.255)], 0.002, s + 9), GOLD, "chisel", r=0.03, lo=0.14, hi=1.0, seam=4.0, under=0.45, edge=(0.012, 0.26, -0.18))
    p.form(B.mask(B.blob(0.5, 0.135, 0.070, 14, 0.0, s + 10), 0.0, s), LEAF, "pillow", r=0.06, lo=0.24, hi=1.0, seam=4.0, gloss=(0.975, LEAF[6]))


def OneDie(p, s):
    """The better die lies there for whoever wants it."""
    rays(p, 0.5, 0.36, 0.20, 0.72, 12, AMBER[4], 0.50, 0.10, 0.13)
    for k, (pts, lo, hi) in enumerate(((((0.26, 0.98), (0.30, 0.89), (0.70, 0.89), (0.74, 0.98)), 0.10, 0.80), (((0.33, 0.72), (0.67, 0.72), (0.64, 0.91), (0.36, 0.91)), 0.06, 0.72), (((0.20, 0.64), (0.80, 0.64), (0.74, 0.75), (0.26, 0.75)), 0.16, 0.96))):
        p.form(B.mask(pts, 0.003, s + k), MARBLE, "chisel", r=0.04, lo=lo, hi=hi, seam=4.0, under=0.45, edge=(0.014, 0.26, -0.16))
    for k, x in enumerate((0.42, 0.50, 0.58)):
        p.shade(B.mask([(x - 0.012, 0.76), (x + 0.012, 0.76), (x + 0.010, 0.88), (x - 0.010, 0.88)], 0.0, s + 5 + k), 0.55)
    d20(p, (0.5, 0.36), 0.305, AMBER, s + 9)
    F().m_star(p, at(0.80, 0.14, 0.105, 10, s + 12), GOLD)


def ThroughMe(p, s):
    """Everything that was thrown sticks in his shield."""
    F().m_shield(p, at(0.48, 0.56, 0.395, 0, s), TEAL)
    for k, (a, b, fl) in enumerate((((0.02, 0.10), (0.33, 0.45), RIP), ((0.80, 0.00), (0.58, 0.40), RIP), ((1.02, 0.42), (0.66, 0.62), RIP), ((0.10, 0.90), (0.34, 0.74), RIP))):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        shaft(p, a, b, s + 5 + 5 * k, w=0.021, head=0.06, hw=0.036, vane=min(0.17, 0.42 * L), vw=0.082, fletch=fl)
        p.light(B.mask(B.star(b[0], b[1], 0.085, 0.022, 4, rot=0.3 + k), 0.0, s + 30 + k), PALE[6], 0.9, hot=0.9)


def AnswerinKind(p, s):
    """Whoever strikes it is struck: a blade out of each side of it."""
    for sx in (-1, 1):
        sword(p, (0.5 - sx * 0.16, 0.86), (0.5 + sx * 0.47, 0.03), 0.052, s + 3 + sx, blade=STEEL, hilt=GOLD)
    F().m_shield(p, at(0.5, 0.60, 0.315, 0, s + 8), TEAL)


def HungryDark(p, s):
    """It opens its mouth."""
    n, c = 22, (0.5, 0.52)
    rng = np.random.default_rng(s)
    out = [(c[0] + (0.47 if i % 2 else 0.385) * rng.uniform(0.94, 1.05) * math.cos(2 * math.pi * i / n), c[1] + (0.47 if i % 2 else 0.385) * rng.uniform(0.94, 1.05) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    p.glowing(B.mask(out, 0.004, s), VIOLET, r=0.11, lo=0.20, hi=0.80, bands=4, soft=0.4, hot=0.5)
    mouth = B.mask([(0.13, 0.46), (0.30, 0.38), (0.50, 0.42), (0.70, 0.38), (0.87, 0.46), (0.80, 0.68), (0.62, 0.84), (0.38, 0.84), (0.20, 0.68)], 0.004, s + 2)
    p.seam(mouth, 5.0, (8, 2, 16))
    hole(p, mouth)
    p.glowing(B.mask(B.blob(0.5, 0.63, 0.085, 10, 0.05, s + 3), 0.002, s) * mouth, VIOLET, r=0.08, lo=0.45, hi=1.0, bands=3, hot=0.9)
    for k, (x, y, w, h) in enumerate(((0.21, 0.435, 0.050, 0.13), (0.335, 0.385, 0.058, 0.19), (0.50, 0.415, 0.050, 0.13), (0.665, 0.385, 0.058, 0.19), (0.79, 0.435, 0.050, 0.13))):
        p.form(B.mask([(x - w, y), (x + w, y), (x + 0.004, y + h)], 0.002, s + 6 + k), BONE, "chisel", r=0.025, lo=0.24, hi=1.0, seam=3.0, edge=(0.008, 0.2, -0.16))
    for k, (x, y, w, h) in enumerate(((0.30, 0.790, 0.044, 0.12), (0.43, 0.842, 0.050, 0.15), (0.57, 0.842, 0.050, 0.15), (0.70, 0.790, 0.044, 0.12))):
        p.form(B.mask([(x - w, y), (x + w, y), (x, y - h)], 0.002, s + 12 + k), BONE, "chisel", r=0.025, lo=0.10, hi=0.82, seam=3.0, edge=(0.008, 0.2, -0.16))
    for sx in (-1, 1):
        p.glowing(B.mask([(0.5 + sx * 0.07, 0.315), (0.5 + sx * 0.27, 0.20), (0.5 + sx * 0.25, 0.325)], 0.002, s + 18), AMBER, r=0.03, lo=0.55, hi=1.0, seam=4.0, hot=1.0)


def StoneFists(p, s):
    """A fist of stone, from before it."""
    rays(p, 0.5, 0.52, 0.30, 0.74, 11, AMBER[4], 0.42, 0.10, 0.2)
    p.form(B.mask([(0.26, 0.70), (0.74, 0.70), (0.70, 0.99), (0.30, 0.99)], 0.004, s), STONE, "chisel", r=0.05, lo=0.08, hi=0.72, seam=4.5, edge=(0.016, 0.24, -0.16))
    palm = B.mask([(0.14, 0.38), (0.86, 0.38), (0.88, 0.70), (0.76, 0.84), (0.24, 0.84), (0.12, 0.70)], 0.005, s + 1)
    p.form(palm, EARTH, "chisel", r=0.07, lo=0.10, hi=0.86, seam=4.5, under=0.45, edge=(0.018, 0.28, -0.16))
    for k in range(4):
        x = 0.115 + 0.194 * k
        h = (0.175, 0.125, 0.130, 0.185)[k]
        m = B.mask([(x, h + 0.03), (x + 0.03, h), (x + 0.155, h), (x + 0.187, h + 0.03), (x + 0.187, 0.50), (x + 0.150, 0.535), (x + 0.035, 0.535), (x, 0.50)], 0.004, s + 4 + k)
        p.form(m, EARTH, "chisel", r=0.05, lo=0.18, hi=1.0, seam=4.5, under=0.5, edge=(0.016, 0.30, -0.16))
    th = B.mask([(0.10, 0.56), (0.20, 0.50), (0.52, 0.545), (0.60, 0.61), (0.54, 0.70), (0.22, 0.70), (0.11, 0.66)], 0.004, s + 9)
    p.form(th, EARTH, "chisel", r=0.05, lo=0.20, hi=1.0, seam=4.5, under=0.55, edge=(0.016, 0.30, -0.16))
    for k, pts in enumerate(([(0.70, 0.58), (0.76, 0.66), (0.70, 0.72), (0.78, 0.80), (0.74, 0.72), (0.79, 0.66)], [(0.38, 0.18), (0.42, 0.27), (0.38, 0.36), (0.45, 0.27)], [(0.80, 0.24), (0.76, 0.34), (0.82, 0.44), (0.80, 0.33)])):
        p.glowing(B.mask(pts, 0.002, s + 11 + k), AMBER, r=0.010, lo=0.6, hi=1.0, seam=2.5, hot=1.0)


def EveryArrow(p, s):
    """Every arrow that was ever shot comes out again."""
    halo(p, 0.5, 0.5, 0.26, AMBER[4], 0.6, 20)
    for k in range(8):
        a = math.radians(45 * k + 12)
        r0, r1 = 0.06, 0.49 if k % 2 == 0 else 0.42
        shaft(p, (0.5 + r0 * math.cos(a), 0.5 + r0 * math.sin(a)), (0.5 + r1 * math.cos(a), 0.5 + r1 * math.sin(a)), s + 4 * k, w=0.017, head=0.145, hw=0.068, vane=0.12, vw=0.058, fletch=FLETCH if k % 2 else RIP)
    F().m_star(p, at(0.5, 0.5, 0.20, 24, s + 40), GOLD)


OWN = {n: f for n, f in list(globals().items()) if inspect.isfunction(f) and n[0].isupper() and n != "F"}


def code(key):
    """The text a picture's paint depends on."""
    return inspect.getsource(OWN[key]) + "".join(inspect.getsource(g) for g in (halo, rays, half, hole))


if __name__ == "__main__":
    import sys
    from PIL import Image, ImageDraw
    import forms5
    rows = {d["key"]: d for d in forms5.rows()}
    ks = sys.argv[2:] or list(OWN)
    cols = 6
    im = Image.new("RGB", (cols * 270, ((len(ks) + cols - 1) // cols) * 350), (38, 44, 58))
    for i, k in enumerate(ks):
        d = dict(rows[k], how="own")
        big = forms5.picture(d)
        x, y = (i % cols) * 270 + 6, (i // cols) * 350 + 6
        im.paste(big.convert("RGB").resize((256, 256), Image.LANCZOS), (x, y))
        im.paste(big.convert("RGB").resize((64, 64), Image.LANCZOS), (x, y + 262))
        im.paste(big.convert("RGB").resize((40, 40), Image.LANCZOS), (x + 76, y + 262))
        ImageDraw.Draw(im).text((x + 126, y + 270), k, fill=(240, 220, 170))
    im.save(sys.argv[1])
