"""Pictures in quantity: a card's or an evolved spell's painting from ONE ROW of data (Dec 21, 2026).

paint3.py to paint5.py paint every picture by hand, a function each: right for the fifty moves a hero starts with, too
slow for some 75 evolutions and 60 cards. Here a picture is put together from shared parts, all painted with the same
brush (brush3.py: cut shapes, a relief lit from the upper left, rim bands, seven-stop ramps, a hewn slab, an uneven dark
edge, glow and bloom), so it hangs beside the hand-painted ones. A row says three things:

    motif   what it is          ball, lance, orb, arrow, sword, hammer, sprig, sun, shield, flame, drop ...   (MOTIFS)
    how     what the rule does  one, two, three, rank, line, jump, ground, waits, shield, pull, push, party ...  (HOW)
    ramp    its element         fire, ice, storm, arcane, light, earth, steel, nature, blood, mana ...          (RAMPS)

and the picture says the rule before a word is read: two of a thing are two bolts, a whole rank is three foes in a row,
a line is one shot through two, a jump is an arrow from one foe to the next, burning ground is a pool of it. Foes are
dark blocks with red eyes, friends pale blue ones with a light in them.

The rows are pictures.json, beside this file. To add a picture, add a row; nothing else is written:

    {"key": "TwinFlame", "name": "Twin Flame", "kind": "card", "cls": "Mage", "of": "Fireball",
     "motif": "ball", "ramp": "fire", "how": "two"}

    key     letters and digits; the kit's pieces are Big_<key>, Mini_<key> and, for a form, Skill_<key>
    name    as the player reads it (baked in the title face as Name_<key>)
    kind    card, form (an evolution of the spell named in "of") or power (a class power)
    cls     whose it is; of: the spell it changes, or null
    motif, ramp, how   as above; and, if wanted:
    ground  the slab's hue where it is not the ramp's; side: "friend" where the row of three is the party
    mark    a small status flying with it: burn, chill, stagger, buffet, shield, mana, crit, heal
    with    other things over it, each [motif, ramp, x, y, size, degrees]: a target with an arrow in it
    turn    degrees the motif is turned; size: 1.0 as painted; seed: another cut of the same picture

python3 forms5.py [key ...]        a sheet of them (each at 256, 72 and 40 px) into out/p3/forms.png, or --out <file>
python3 forms5.py motifs | hows    every motif, or every way, once: what there is to choose from
"""
import hashlib
import json
import math
import os
import re
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import brush3 as B
from brush3 import N
import paint3 as P
import paint4 as Q
from paint3 import FIRE, ICE, STEEL, GOLD, TEAL, BLOOD, BONE, WOOD, GLASS, STONE, RIP, PALE, AMBER, LEATHER, toward_light
from paint4 import LEAF, EARTH, MOSS, VIOLET, LILAC, MARBLE, ROSE, CLOTH, NAVY, FLETCH, shaft, sword, dots, chips, burst, d20

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = os.path.join(HERE, "pictures.json")
CACHE = os.environ.get("RPG_PAINT_CACHE", "/home/claude/.cache/fragment-rpg/paint")

# ramp name: (the ramp, its ground (dark, mid), the edge's dark, the glow)
MANA = [(8, 16, 70), (16, 44, 130), (24, 84, 196), (52, 136, 240), (120, 192, 255), (200, 232, 255), (255, 255, 255)]
SHADE = [(8, 6, 20), (20, 14, 38), (36, 26, 62), (58, 42, 92), (86, 66, 126), (124, 102, 164), (180, 160, 210)]
FRIEND = [(8, 22, 48), (16, 48, 86), (28, 82, 128), (52, 124, 172), (96, 170, 208), (164, 214, 234), (232, 248, 255)]
VENOM = [(16, 6, 34), (46, 14, 74), (92, 26, 112), (148, 44, 138), (206, 82, 158), (244, 150, 186), (255, 226, 236)]
RAMPS = {
    "fire": (FIRE, Q.G_FIRE, (26, 3, 10), (255, 92, 14)),
    "ice": (ICE, Q.G_ICE, (5, 7, 36), (60, 140, 255)),
    "arcane": (VIOLET, Q.G_STORM, (14, 4, 30), (190, 120, 255)),
    "storm": (PALE, Q.G_NAVY, (6, 8, 34), (110, 170, 255)),
    "light": (GOLD, Q.G_DUSK, (22, 10, 26), (255, 214, 120)),
    "earth": (EARTH, Q.G_EARTH, (18, 10, 6), (255, 180, 90)),
    "steel": (STEEL, Q.G_STEEL, (6, 8, 28), (150, 180, 255)),
    "nature": (LEAF, Q.G_LEAF, (4, 18, 10), (150, 255, 140)),
    "blood": (RIP, Q.G_BLOOD, (26, 3, 8), (255, 70, 40)),
    "mana": (MANA, Q.G_AZURE, (4, 10, 34), (90, 170, 255)),
    "gold": (AMBER, Q.G_GOLD, (28, 12, 6), (255, 200, 100)),
    "teal": (TEAL, Q.G_TEAL, (4, 14, 28), (60, 230, 190)),
    "venom": (VENOM, Q.G_WINE, (18, 4, 24), (236, 90, 200)),
    "green": (FLETCH, Q.G_FOREST, (6, 18, 8), (190, 255, 140)),
}


class At:
    """A place on the picture to draw at: its middle, its size (the reach of a motif from its middle), and the way it
    faces (degrees: 0 right, 90 down). at(x, y) is a point of the motif's own square, x forward and y to its right."""

    def __init__(self, x, y, r, deg=0.0, seed=0):
        self.x, self.y, self.r, self.deg, self.seed = x, y, r, deg, seed
        a = math.radians(deg)
        self.c, self.s = math.cos(a), math.sin(a)

    def __call__(self, fx, fy=0.0):
        return (self.x + self.r * (fx * self.c - fy * self.s), self.y + self.r * (fx * self.s + fy * self.c))

    def pts(self, *ps):
        return [self(a, b) for a, b in ps]

    def but(self, **o):
        k = dict(x=self.x, y=self.y, r=self.r, deg=self.deg, seed=self.seed)
        k.update(o)
        return At(**k)


# ---------------------------------------------------------------------------------------------- the motifs: what it is
def tongue(p, base, tip, w, ramp, seed, bend=0.0, hot=1.0):
    """One tongue of flame in three skins, deep outside and white at its foot."""
    reach = math.hypot(tip[0] - base[0], tip[1] - base[1])
    outer = B.mask(B.leaf(base, tip, w, bend, fat=0.34, n=6), 0.004, seed)
    p.fire(outer, ramp, base, reach * 1.10, lo=0.05, hi=0.46, bands=3, soft=0.3, hot=0.2 * hot)
    mid = B.mask(B.leaf(base, B.along(base, tip, 0.74), w * 0.66, bend * 0.8, fat=0.34, n=6), 0.004, seed + 1)
    p.fire(mid, ramp, base, reach * 0.92, lo=0.34, hi=0.66, bands=2, soft=0.3, hot=0.5 * hot)
    core = B.mask(B.leaf(base, B.along(base, tip, 0.46), w * 0.38, bend * 0.5, fat=0.36, n=5), 0.003, seed + 2)
    p.fire(core, ramp, base, reach * 0.70, lo=0.62, hi=0.98, bands=2, soft=0.45, hot=hot)


def m_flame(p, at, ramp):
    """A fire standing by itself: a tall tongue, two beside it, their feet in one glow."""
    up = at.but(deg=-90 + at.deg)
    for k, (x, tip, w, bend) in enumerate([(-0.42, (0.36, -0.52), 0.34, -0.10), (0.42, (0.50, 0.56), 0.34, 0.10), (0.0, (1.02, 0.02), 0.50, 0.07)]):
        tongue(p, up(-0.72, x), up(*tip), w * at.r, ramp, at.seed + 10 * k, bend * at.r)
    foot = B.mask(B.blob(*up(-0.66, 0.0), at.r * 0.62, 12, 0.05, at.seed + 40, ry=at.r * 0.26), 0.003, at.seed + 40)
    p.fire(foot, ramp, up(-0.66, 0.0), at.r * 0.8, lo=0.55, hi=1.0, bands=2, soft=0.4)


def m_ball(p, at, ramp):
    """A burning ball in flight, its tail thrown back in tongues."""
    C = at(0.0, 0.0)
    r = at.r * 0.52
    tails = [((0.0, 0.0), (-1.95, 0.02), 0.40, 0.10), ((0.10, -0.30), (-1.35, -0.62), 0.33, -0.08), ((0.10, 0.30), (-1.35, 0.62), 0.33, 0.08),
             ((0.24, -0.40), (-0.62, -0.86), 0.22, -0.04), ((0.24, 0.40), (-0.62, 0.86), 0.22, 0.04)]
    k = at.r * 0.92
    leafs = lambda s, w: [B.leaf(at(*b), B.along(at(*b), at(*t), s), wd * k * w, bend * k, fat=0.30, n=6) for b, t, wd, bend in tails]
    ball = B.blob(C[0], C[1], r, 10, 0.05, at.seed + 3, rot=0.35)
    p.fire(B.masks(leafs(1.0, 1.0) + [ball], 0.004, at.seed + 20), ramp, C, at.r * 2.1, lo=0.02, hi=0.42, bands=3, soft=0.30, hot=0.15)
    p.fire(B.masks(leafs(0.70, 0.62) + [B.grow(ball, C[0], C[1], 0.95)], 0.004, at.seed + 24), ramp, C, at.r * 1.55, lo=0.30, hi=0.58, bands=2, soft=0.30, hot=0.35)
    p.fire(B.masks([B.grow(ball, C[0], C[1], 0.86)] + leafs(0.36, 0.44)[:3], 0.004, at.seed + 28), ramp, at(0.20, 0.06), at.r * 0.86, lo=0.48, hi=0.74, bands=3, soft=0.45, hot=0.6)
    ic = at(0.12, 0.04)
    inner = B.masks([B.blob(ic[0], ic[1], r * 0.60, 9, 0.07, at.seed + 6, rot=0.2), B.leaf(at(0.0, 0.0), at(-0.62, -0.02), r * 0.21, 0.02 * k, n=5)], 0.003, at.seed + 32)
    p.fire(inner, ramp, at(0.20, 0.06), at.r * 0.55, lo=0.66, hi=0.84, bands=2, soft=0.5, hot=0.9)
    p.light(B.mask(B.arc(ic[0], ic[1], r * 0.26, r * 0.60, at.deg - 90, at.deg + 88, n=8, taper=(1.0, 1.0), bulge=0.30), 0.003, at.seed + 36), ramp[6], 1.0, clip=inner, hot=1.0)


def m_lance(p, at, ramp):
    """A lance of crystal: long faces split along a ridge, a second crystal grown from its side."""
    def shard(a, b, hw, seed, v):
        q = lambda s, o: B.along(a, b, s, o * hw)
        up = B.mask([q(0.0, 0.0), q(0.10, 1.0), q(0.64, 1.0), q(1.0, 0.0), q(0.62, 0.12)], 0.002, seed)
        dn = B.mask([q(0.0, 0.0), q(0.62, 0.12), q(1.0, 0.0), q(0.64, -1.0), q(0.10, -1.0)], 0.002, seed + 1)
        both = np.maximum(up, dn)
        lit = toward_light(q(0.5, 0.0), q(0.5, 1.0)) > 0
        p.under(both, 0.45)
        p.seam(both, 3.5, tuple(int(c * 0.45) for c in ramp[0]))
        p.facet(up, ramp, *((0.70, 0.92) if lit else (0.34, 0.16)), -45, edge=(0.012, 0.10, -0.06))
        p.facet(dn, ramp, *((0.34, 0.16) if lit else (0.70, 0.92)), -45, edge=(0.012, 0.10, -0.06))
        p.light(B.mask([q(0.06, 0.16), q(0.62, 0.20), q(0.98, 0.0), q(0.62, 0.02), q(0.06, -0.02)], 0.0015, seed + 2), ramp[6], 0.92, clip=both)
        p.light(B.mask([q(0.20, 0.86), q(0.52, 0.86), q(0.52, 0.62), q(0.22, 0.60)], 0.0015, seed + 3), ramp[6], 0.55, clip=up if lit else dn)
        p.light(B.mask([q(0.16, -0.62), q(0.58, -0.66), q(0.58, -0.86), q(0.18, -0.84)], 0.0015, seed + 4), ramp[3], 0.45, clip=both)
    shard(at(-0.62, 0.62), at(0.34, 0.92), 0.13 * at.r, at.seed + 20, 0)
    shard(at(-0.70, -0.34), at(0.10, -0.92), 0.15 * at.r, at.seed + 30, 0)
    shard(at(-1.02, 0.02), at(1.10, 0.0), 0.30 * at.r, at.seed + 40, 0)
    chips_ = [(at(-1.10, 0.52), 0.05), (at(0.72, 0.62), 0.045), (at(0.60, -0.64), 0.04)]
    for k, (c, r) in enumerate(chips_):
        p.facet(B.mask(B.blob(c[0], c[1], r * at.r * 1.6, 4, 0.25, at.seed + 50 + k, rot=0.4 * k), 0), ramp, 0.92, 0.46, 45, edge=(0.008, 0.08, -0.10))


def m_orb(p, at, ramp):
    """A ball of held light: a glassy sphere, a star in it, a ring round its middle."""
    c, r = at(0, 0), at.r * 0.66
    ring = lambda a0, a1: B.mask(B.arc(c[0], c[1], r * 1.34, r * 1.52, a0, a1, n=16, taper=(0.5, 0.5), ry=0.34), 0.002, at.seed + int(a0))
    p.glowing(ring(180, 360), ramp, r=0.02, lo=0.40, hi=0.90)
    ball = B.mask(B.blob(c[0], c[1], r, 18, 0.012, at.seed + 1), 0.002, at.seed + 1)
    p.form(ball, ramp, "pillow", r=r, lo=0.10, hi=0.78, wrap=0.5, seam=3.5, under=0.4, soften=7.0)
    st = B.mask(B.star(c[0], c[1], r * 0.86, r * 0.17, 4), 0.001, at.seed + 2) * ball
    p.glowing(st, ramp, r=0.03, lo=0.72, hi=1.0)
    p.light(B.mask(B.arc(c[0], c[1], r * 0.62, r * 0.88, 198, 262, n=8, taper=(1.0, 1.0), bulge=0.2), 0.002, at.seed + 3), ramp[6], 0.9, clip=ball, hot=0.6)
    p.glowing(ring(0, 180), ramp, r=0.02, lo=0.60, hi=1.0)


def m_bolt(p, at, ramp):
    """A stroke of lightning: three jags drawn as one cut shape, white inside, a fork off two of them."""
    body = [(-1.12, 0.02), (-0.30, -0.36), (-0.36, -0.06), (0.26, -0.34), (0.18, -0.06), (1.14, -0.16), (0.10, 0.30), (0.16, 0.04), (-0.46, 0.32), (-0.42, 0.04)]
    for k, fk in enumerate([[(-0.44, 0.10), (-0.30, 0.16), (0.02, 0.76), (-0.20, 0.50), (-0.22, 0.62)], [(0.24, -0.16), (0.36, -0.12), (0.84, -0.72), (0.56, -0.54), (0.58, -0.66)]]):
        p.glowing(B.mask(at.pts(*fk), 0.001, at.seed + 10 + k), ramp, r=0.014, lo=0.45, hi=0.95, hot=0.7, seam=2.5)
    m = B.mask(at.pts(*body), 0.0015, at.seed)
    p.under(m, 0.4)
    p.glowing(m, ramp, r=0.040, lo=0.44, hi=1.0, bands=3, soft=0.4, seam=3.5)
    c = [(x * 0.93, y * 0.42 - 0.02 + 0.02 * x) for x, y in body]
    p.light(B.mask(at.pts(*c), 0.001, at.seed + 1), ramp[6], 0.98, clip=m, hot=1.0)


def m_arrow(p, at, ramp):
    """An arrow, its vanes and the light on its head in the ramp's colours."""
    r = at.r
    fl = ramp if ramp not in (STEEL,) else FLETCH
    shaft(p, at(-1.15, 0.0), at(1.15, 0.0), at.seed + 1, w=0.060 * r, head=0.52 * r, hw=0.25 * r, vane=0.62 * r, vw=0.25 * r, fletch=fl,
          glow_head=ramp[4] if ramp is not STEEL else None)


def m_sword(p, at, ramp):
    sword(p, at(-1.10, 0.0), at(1.15, 0.0), 0.150 * at.r, at.seed + 1, blade=ramp if ramp is not GOLD else STEEL)


def m_hammer(p, at, ramp):
    """A war hammer, its head forward: a block of the ramp's metal bound in gold."""
    q = at
    p.form(B.mask(q.pts((-1.25, -0.085), (0.62, -0.085), (0.62, 0.085), (-1.25, 0.085)), 0.0015, q.seed + 1), WOOD, "pillow", r=0.03, lo=0.10, hi=0.92, seam=3.5, under=0.4)
    for k, s in enumerate((-1.10, -0.94, -0.78)):
        p.form(B.mask(q.pts((s, -0.11), (s + 0.11, -0.11), (s + 0.11, 0.11), (s, 0.11)), 0.001, q.seed + 2 + k), LEATHER, "pillow", r=0.03, lo=0.0, hi=0.72, seam=2.5)
    head = B.mask(q.pts((0.30, -0.70), (0.98, -0.74), (0.98, 0.74), (0.30, 0.70)), 0.002, q.seed + 6)
    p.form(head, ramp, "chisel", r=0.16 * q.r, lo=0.06, hi=0.92, seam=4.0, under=0.55, edge=(0.014, 0.20, -0.16), grad=(-40, 0.12))
    for k, y in enumerate((-0.52, 0.40)):
        p.form(B.mask(q.pts((0.25, y), (1.03, y), (1.03, y + 0.12), (0.25, y + 0.12)), 0.001, q.seed + 7 + k), GOLD, "chisel", r=0.012, lo=0.15, hi=0.95, seam=3.0, under=0.3)
    p.light(B.mask(q.pts((0.40, -0.30), (0.52, -0.30), (0.52, 0.28), (0.40, 0.28)), 0.0, q.seed + 9), ramp[6], 0.5, clip=head)


def m_axe(p, at, ramp):
    """A broad axe: the haft along the way it faces, the blade a half moon at its end."""
    q = at
    p.form(B.mask(q.pts((-1.25, -0.075), (1.0, -0.075), (1.0, 0.075), (-1.25, 0.075)), 0.0015, q.seed + 1), WOOD, "pillow", r=0.03, lo=0.10, hi=0.92, seam=3.5, under=0.4)
    blade = q.pts((0.30, -0.05), (0.16, -0.42), (0.02, -0.92), (0.46, -1.06), (0.92, -0.92), (1.18, -0.62), (0.92, -0.36), (0.80, -0.05))
    m = B.mask(blade, 0.003, q.seed + 2)
    p.form(m, ramp, "chisel", r=0.10 * q.r, lo=0.08, hi=0.94, seam=4.0, under=0.5, edge=(0.014, 0.24, -0.14))
    p.light(B.mask(q.pts((0.06, -0.90), (0.46, -1.04), (0.90, -0.90), (1.14, -0.64), (0.90, -0.78), (0.46, -0.90)), 0.002, q.seed + 3), ramp[6], 0.8, clip=m)
    p.form(B.mask(q.pts((0.24, -0.13), (0.86, -0.13), (0.86, 0.13), (0.24, 0.13)), 0.001, q.seed + 4), GOLD, "chisel", r=0.014, lo=0.15, hi=0.95, seam=3.0, under=0.35)


def m_shield(p, at, ramp, spikes=False):
    """A shield face on: a steel rim, a field in the ramp split by a ridge, a gold bar and boss."""
    up = at.but(deg=at.deg)
    S = [(-0.72, -0.86), (-0.34, -0.98), (0.0, -0.84), (0.34, -0.98), (0.72, -0.86), (0.78, 0.02), (0.54, 0.62), (0.0, 1.06), (-0.54, 0.62), (-0.78, 0.02)]
    if spikes:
        for k, (x, y, a) in enumerate([(-0.74, -0.52, 200), (-0.76, 0.10, 180), (-0.56, 0.62, 146), (0.74, -0.52, -20), (0.76, 0.10, 0), (0.56, 0.62, 34), (0.0, 1.02, 90),
                                       (-0.36, -0.96, 256), (0.36, -0.96, 284)]):
            a = math.radians(a)
            ux, uy = math.cos(a), math.sin(a)
            tri = up.pts((x - uy * 0.15, y + ux * 0.15), (x + ux * 0.52, y + uy * 0.52), (x + uy * 0.15, y - ux * 0.15))
            p.form(B.mask(tri, 0.0015, at.seed + 60 + k), STEEL, "chisel", r=0.02, lo=0.16, hi=1.0, seam=3.5, under=0.35, edge=(0.008, 0.2, -0.16))
    sh = B.mask(up.pts(*S), 0.003, at.seed + 1)
    p.form(sh, STEEL, "chisel", r=0.10 * at.r, lo=0.10, hi=0.98, edge=(0.012, 0.22, -0.16), grad=(60, -0.10), seam=4.0, under=0.55)
    F = B.grow(S, 0.0, 0.04, 0.78)
    left = B.mask(up.pts(F[0], F[1], F[2], F[7], F[8], F[9]), 0.002, at.seed + 2)
    right = B.mask(up.pts(F[2], F[3], F[4], F[5], F[6], F[7]), 0.002, at.seed + 3)
    field = np.maximum(left, right)
    p.seam(field, 4.0, tuple(int(c * 0.45) for c in ramp[0]))
    p.facet(left, ramp, 0.76, 0.46, 70, edge=(0.016, 0.14, -0.06))
    p.facet(right, ramp, 0.44, 0.18, 70, edge=(0.016, 0.0, -0.10))
    chev = B.mask(up.pts((-0.62, -0.38), (0.0, -0.10), (0.62, -0.38), (0.62, -0.14), (0.0, 0.18), (-0.62, -0.14)), 0.002, at.seed + 5) * field
    p.form(chev, GOLD, "chisel", r=0.05 * at.r, lo=0.12, hi=0.95, edge=(0.010, 0.22, -0.22), seam=3.5, under=0.45)
    boss = B.mask(B.blob(*up(0.0, 0.02), at.r * 0.23, 9, 0.03, at.seed + 7), 0.002, at.seed + 8)
    p.form(boss, GOLD, "pillow", r=0.23 * at.r, lo=0.10, hi=1.0, seam=4.0, under=0.5, gloss=(0.975, GOLD[6]))


def m_sprig(p, at, ramp):
    """A sprig of two leaves rising from a bud of light: a mend."""
    q = at.but(deg=-90 + at.deg)
    p.form(B.mask(B.leaf(q(-1.05, 0.0), q(0.34, 0.0), 0.07 * q.r, 0.08 * q.r, fat=0.5, n=5), 0.002, q.seed + 1), ramp, "pillow", r=0.02, lo=0.15, hi=0.80, seam=3.0, under=0.4)
    for k, (base, tip, bend) in enumerate([((-0.18, -0.02), (0.62, -1.02), -0.18), ((0.04, 0.02), (0.96, 0.98), 0.18)]):
        a, b = q(*base), q(*tip)
        m = B.mask(B.leaf(a, b, 0.38 * q.r, bend * q.r, fat=0.45, n=7), 0.003, q.seed + 2 + k)
        p.form(m, ramp, "soft", r=0.28 * q.r, lo=0.12, hi=0.95, edge=(0.014, 0.24, -0.12), seam=3.5, under=0.5, grad=(-40, 0.10))
        p.light(B.mask(B.leaf(B.along(a, b, 0.05), B.along(a, b, 0.92), 0.030 * q.r, bend * 0.9 * q.r, fat=0.4, n=6), 0, q.seed + 4 + k), ramp[6], 0.7, clip=m)
    c = q(0.46, 0.0)
    p.glowing(B.mask(B.blob(c[0], c[1], 0.21 * q.r, 9, 0.05, q.seed + 6), 0.002, q.seed + 6), ramp, r=0.17 * q.r, lo=0.60, hi=1.0, bands=2, seam=3.0)


def m_sun(p, at, ramp):
    """A small sun: a white-gold ball and eight cut rays."""
    c, r = at(0, 0), at.r
    for k in range(8):
        a = math.radians(k * 45 + 22 + at.deg)
        ln = 1.10 if k % 2 == 0 else 0.86
        p.glowing(B.mask(B.leaf((c[0] + 0.42 * r * math.cos(a), c[1] + 0.42 * r * math.sin(a)), (c[0] + ln * r * math.cos(a), c[1] + ln * r * math.sin(a)),
                                0.13 * r, 0.0, n=4), 0.002, at.seed + 10 + k), ramp, r=0.05 * r, lo=0.50, hi=1.0, hot=0.8)
    ball = B.mask(B.blob(c[0], c[1], 0.50 * r, 13, 0.025, at.seed + 1), 0.002, at.seed + 1)
    p.glowing(ball, ramp, r=0.44 * r, lo=0.58, hi=1.0, bands=3, soft=0.5, seam=3.0)
    p.light(B.mask(B.blob(c[0] - 0.12 * r, c[1] - 0.12 * r, 0.22 * r, 9, 0.05, at.seed + 2), 0, at.seed + 2), ramp[6], 0.95, clip=ball, hot=1.0)


def m_drop(p, at, ramp):
    """A drop of mana: a round foot, a drawn point, a window of light on it."""
    q = at.but(deg=-90 + at.deg)
    m = B.mask([q(1.05, 0.0), q(0.48, 0.30), q(0.02, 0.60), q(-0.42, 0.62), q(-0.76, 0.36), q(-0.88, 0.0), q(-0.76, -0.36), q(-0.42, -0.62), q(0.02, -0.60), q(0.48, -0.30)], 0.003, q.seed + 1)
    p.form(m, ramp, "pillow", r=0.62 * q.r, lo=0.12, hi=0.82, wrap=0.45, seam=4.0, under=0.45, soften=6.0, hot=0.2)
    p.light(B.mask(B.arc(*q(-0.26, 0.0), 0.30 * q.r, 0.50 * q.r, 186, 252, n=7, taper=(1.0, 1.0), bulge=0.25), 0.002, q.seed + 2), ramp[6], 0.92, clip=m, hot=0.5)
    p.light(B.mask(B.arc(*q(-0.26, 0.0), 0.40 * q.r, 0.52 * q.r, 20, 80, n=6, taper=(1.0, 1.0)), 0.002, q.seed + 3), ramp[5], 0.55, clip=m)


def m_rock(p, at, ramp):
    """A hewn boulder, its cracks lit where the ramp burns."""
    c = at(0, 0)
    pts = B.blob(c[0], c[1], at.r * 0.92, 8, 0.12, at.seed + 1, rot=0.3)
    m = B.mask(pts, 0.004, at.seed + 1)
    p.form(m, EARTH if ramp is not EARTH else EARTH, "chisel", r=0.30 * at.r, lo=0.06, hi=0.92, edge=(0.016, 0.26, -0.14), seam=4.0, under=0.5)
    top = B.mask([at(-0.52, -0.46), at(0.06, -0.72), at(0.46, -0.40), at(0.08, -0.12), at(-0.40, -0.16)], 0.003, at.seed + 2)
    p.light(top, EARTH[5], 0.40, clip=m)
    for k, cr in enumerate([[(-0.10, -0.14), (0.02, 0.10), (-0.12, 0.34), (0.02, 0.36), (0.14, 0.10), (0.02, -0.14)], [(0.10, 0.08), (0.52, 0.18), (0.50, 0.26), (0.10, 0.18)]]):
        mk = B.mask(at.pts(*cr), 0.002, at.seed + 4 + k)
        if ramp is EARTH:
            p.shade(mk, 0.6, clip=m)
        else:
            p.glowing(mk * m, ramp, r=0.014, lo=0.55, hi=1.0)


def m_spikes(p, at, ramp):
    """Three spikes thrust up out of the ground."""
    for k, (x, h, w, lean) in enumerate([(-0.62, 0.92, 0.24, -0.22), (0.62, 1.02, 0.26, 0.24), (0.0, 1.62, 0.34, 0.02)]):
        base, tip = (at.x + x * at.r, at.y + 0.86 * at.r), (at.x + (x + lean) * at.r, at.y + (0.86 - h) * at.r)
        w *= at.r
        l = B.mask([(base[0] - w, base[1]), tip, (base[0] + w * 0.16, base[1])], 0.002, at.seed + 4 * k)
        rr = B.mask([(base[0] + w * 0.16, base[1]), tip, (base[0] + w, base[1])], 0.002, at.seed + 4 * k + 1)
        both = np.maximum(l, rr)
        p.under(both, 0.45)
        p.seam(both, 3.5, tuple(int(c * 0.45) for c in ramp[0]))
        p.facet(l, ramp, 0.94, 0.56, 80, edge=(0.012, 0.10, -0.06))
        p.facet(rr, ramp, 0.46, 0.18, 80, edge=(0.012, 0.0, -0.10))
        p.light(B.mask([(tip[0], tip[1]), (base[0] - w * 0.30, base[1] - h * at.r * 0.30), (base[0] - w * 0.12, base[1] - h * at.r * 0.30)], 0.0, at.seed + 4 * k + 2), ramp[6], 0.8, clip=l)


def m_star(p, at, ramp):
    """A cut star of the ramp's light: a critical, a rider, luck."""
    c, r = at(0, 0), at.r
    st = B.star(c[0], c[1], r, r * 0.26, 4, rot=math.radians(at.deg))
    m = B.mask(st, 0.002, at.seed)
    p.glowing(m, ramp, r=0.10 * r, lo=0.42, hi=1.0, bands=3, soft=0.4, seam=3.5)
    p.glowing(B.mask(B.star(c[0], c[1], r * 0.52, r * 0.16, 4, rot=math.radians(at.deg + 45)), 0.001, at.seed + 1), ramp, r=0.06 * r, lo=0.55, hi=1.0)
    p.light(B.mask(B.grow(st, c[0], c[1], 0.42), 0.001, at.seed + 2), ramp[6], 0.95, clip=m, hot=1.0)


def m_heart(p, at, ramp):
    """A heart, cut from stone and lit: health, or grit where it is steel."""
    H = [(0.0, 0.92), (-0.62, 0.36), (-0.92, -0.14), (-0.86, -0.54), (-0.56, -0.78), (-0.22, -0.74), (0.0, -0.46), (0.22, -0.74), (0.56, -0.78), (0.86, -0.54), (0.92, -0.14), (0.62, 0.36)]
    m = B.mask(at.pts(*H), 0.003, at.seed + 1)
    p.form(m, ramp, "pillow", r=0.34 * at.r, lo=0.10, hi=0.92, wrap=0.40, seam=4.0, under=0.5, edge=(0.014, 0.20, -0.12), soften=5.0)
    p.light(B.mask(at.pts((-0.74, -0.42), (-0.54, -0.64), (-0.30, -0.62), (-0.50, -0.46), (-0.62, -0.18)), 0.002, at.seed + 2), ramp[6], 0.85, clip=m)


def m_wound(p, at, ramp):
    """A heart split down its middle and stitched up again: health that does not come back in this fight."""
    m_heart(p, at, ramp)
    zig = [(0.06, -0.62), (-0.14, -0.26), (0.12, 0.04), (-0.10, 0.36), (0.02, 0.86)]
    split = B.mask(at.pts(*([(x - 0.13, y) for x, y in zig[:-1]] + [zig[-1]] + [(x + 0.13, y) for x, y in zig[:-1][::-1]])), 0.001, at.seed + 5)
    p.lay(split, np.array((14, 6, 14), np.float32) / 255)
    for y, k in ((-0.30, 1), (0.04, -1), (0.38, 1)):
        p.under(B.mask(at.pts((-0.46, y - 0.10 * k - 0.07), (0.46, y + 0.10 * k - 0.07), (0.46, y + 0.10 * k + 0.09), (-0.46, y - 0.10 * k + 0.09)), 0.001, at.seed + 7), 0.4)
        p.lay(B.mask(at.pts((-0.44, y - 0.10 * k - 0.06), (0.44, y + 0.10 * k - 0.06), (0.44, y + 0.10 * k + 0.06), (-0.44, y - 0.10 * k + 0.06)), 0.001, at.seed + 8), np.array((226, 214, 190), np.float32) / 255)


def m_glass(p, at, ramp):
    """A sandglass in a gold frame, its sand the ramp's own light: a thing that waits, or lasts."""
    q = at
    for y in (-0.98, 0.84):
        p.form(B.mask(q.pts((-0.66, y), (0.66, y), (0.66, y + 0.16), (-0.66, y + 0.16)), 0.002, q.seed + int(10 + y)), GOLD, "chisel", r=0.05 * q.r, lo=0.12, hi=0.96, seam=3.5, under=0.4, edge=(0.010, 0.22, -0.2))
    for x in (-0.60, 0.48):
        p.form(B.mask(q.pts((x, -0.84), (x + 0.12, -0.84), (x + 0.12, 0.86), (x, 0.86)), 0.001, q.seed + int(20 + 10 * x)), GOLD, "pillow", r=0.05 * q.r, lo=0.12, hi=0.92, seam=3.0)
    bulbs = [(-0.44, -0.82), (0.44, -0.82), (0.42, -0.44), (0.09, -0.02), (0.42, 0.42), (0.44, 0.84), (-0.44, 0.84), (-0.42, 0.42), (-0.09, -0.02), (-0.42, -0.44)]
    g = B.mask(q.pts(*bulbs), 0.002, q.seed + 30)
    p.form(g, GLASS, "pillow", r=0.26 * q.r, lo=0.05, hi=0.52, wrap=0.4, seam=3.5, soften=5.0)
    up = B.mask(q.pts((-0.32, -0.50), (0.32, -0.50), (0.05, -0.06), (-0.05, -0.06)), 0.002, q.seed + 31) * g
    dn = B.mask(q.pts((-0.38, 0.80), (0.38, 0.80), (0.30, 0.52), (0.0, 0.26), (-0.30, 0.52)), 0.003, q.seed + 32) * g
    for m in (up, dn):
        p.glowing(m, ramp, r=0.12 * q.r, lo=0.50, hi=1.0, bands=2, soft=0.5)
    p.light(B.mask(q.pts((-0.022, -0.06), (0.022, -0.06), (0.022, 0.42), (-0.022, 0.42)), 0, q.seed + 33), ramp[6], 0.95, clip=g, hot=1.0)
    p.light(B.mask(q.pts((-0.36, -0.74), (-0.26, -0.74), (-0.24, -0.46), (-0.32, -0.48)), 0.001, q.seed + 34), GLASS[6], 0.85, clip=g)
    p.light(B.mask(q.pts((-0.34, 0.46), (-0.26, 0.40), (-0.30, 0.72), (-0.36, 0.72)), 0.001, q.seed + 35), GLASS[6], 0.6, clip=g)


def m_bell(p, at, ramp):
    """A bell swung hard, the ring leaving it both ways."""
    body = [(-0.20, -0.86), (0.20, -0.86), (0.42, -0.56), (0.50, 0.04), (0.74, 0.46), (0.74, 0.62), (-0.74, 0.62), (-0.74, 0.46), (-0.50, 0.04), (-0.42, -0.56)]
    c = at(0, 0.62)
    p.form(B.mask(B.blob(c[0], c[1], 0.16 * at.r, 8, 0.04, at.seed + 5), 0.001, at.seed + 5), STEEL, "pillow", r=0.05, lo=0.1, hi=0.9, seam=3.0)
    m = B.mask(at.pts(*body), 0.002, at.seed + 1)
    p.form(m, ramp, "pillow", r=0.44 * at.r, lo=0.08, hi=0.96, wrap=0.35, seam=4.0, under=0.5, soften=5.0, edge=(0.012, 0.16, -0.12))
    p.shade(B.mask(at.pts((-0.62, 0.32), (0.62, 0.32), (0.68, 0.42), (-0.68, 0.42)), 0.001, at.seed + 2), 0.45, clip=m)
    p.light(B.mask(at.pts((-0.28, -0.50), (-0.16, -0.60), (-0.22, 0.20), (-0.36, 0.24)), 0.002, at.seed + 3), ramp[6], 0.7, clip=m)
    mid = at(0, 0)
    for k, (r0, r1) in enumerate([(1.02, 1.12), (1.26, 1.34)]):
        for a in (0, 180):
            p.glowing(B.mask(B.arc(mid[0], mid[1], r0 * at.r, r1 * at.r, at.deg + a - 34, at.deg + a + 34, n=9, taper=(1.0, 1.0)), 0.002, at.seed + 10 + k), PALE, r=0.012, lo=0.5, hi=0.95 - 0.2 * k, hot=0.6)


def m_eye(p, at, ramp):
    """An open eye with a slit of light: a mark, a foresight, a quarry."""
    c = at(0, 0)
    lid = at.pts((-1.05, 0.02), (-0.56, -0.40), (0.0, -0.56), (0.56, -0.40), (1.05, 0.02), (0.56, 0.36), (0.0, 0.50), (-0.56, 0.36))
    m = B.mask(lid, 0.003, at.seed + 1)
    p.form(m, BONE, "soft", r=0.20 * at.r, lo=0.24, hi=0.96, seam=4.5, under=0.5, edge=(0.014, 0.16, -0.12))
    iris = B.mask(B.blob(c[0], c[1], 0.42 * at.r, 14, 0.015, at.seed + 2), 0.002, at.seed + 2) * m
    p.glowing(iris, ramp, r=0.30 * at.r, lo=0.24, hi=0.92, bands=3, soft=0.4, seam=3.0)
    p.lay(B.mask(at.pts((0.0, -0.38), (0.10, 0.0), (0.0, 0.38), (-0.10, 0.0)), 0.001, at.seed + 3) * iris, np.zeros((N, N, 3), np.float32) + np.array([0.05, 0.02, 0.08], np.float32))
    p.light(B.mask(B.blob(c[0] - 0.15 * at.r, c[1] - 0.16 * at.r, 0.09 * at.r, 7, 0.05, at.seed + 4), 0, at.seed + 4), (255, 255, 255), 0.95, clip=m, hot=0.6)


def m_die(p, at, ramp):
    d20(p, at(0, 0), at.r, ramp, at.seed + 1)


def m_claw(p, at, ramp):
    """Three gashes, white down their middles."""
    for k, (o, ln) in enumerate([(-0.46, 0.92), (0.0, 1.10), (0.46, 0.92)]):
        b, t = at(-ln, o - 0.10), at(ln, o + 0.10)
        m = B.mask(B.leaf(b, t, 0.17 * at.r, -0.12 * at.r, fat=0.45, n=7), 0.004, at.seed + k)
        p.glowing(m, ramp, r=0.13 * at.r, lo=0.08, hi=0.82, bands=3, soft=0.5, seam=3.0)
        p.light(B.mask(B.leaf(B.along(b, t, 0.10), B.along(b, t, 0.88), 0.065 * at.r, -0.10 * at.r, fat=0.45, n=7), 0.003, at.seed + 10 + k), ramp[6], 0.95, clip=m, hot=0.9)


def m_banner(p, at, ramp):
    """A banner on its pole, streaming."""
    q = at
    p.form(B.mask(q.pts((-0.66, -1.05), (-0.54, -1.05), (-0.48, 1.10), (-0.60, 1.10)), 0.0015, q.seed + 1), WOOD, "pillow", r=0.025, lo=0.12, hi=0.92, seam=3.5, under=0.4)
    cl = B.mask(q.pts((-0.54, -0.86), (-0.02, -0.98), (0.44, -0.78), (1.02, -0.92), (0.78, -0.36), (1.06, 0.16), (0.50, 0.10), (0.0, 0.32), (-0.50, 0.20)), 0.003, q.seed + 2)
    p.form(cl, ramp, "soft", r=0.30 * q.r, lo=0.12, hi=0.90, edge=(0.014, 0.22, -0.12), seam=4.0, under=0.5, grad=(10, -0.20))
    for k, f in enumerate([[(-0.04, -0.98), (0.08, 0.28), (-0.06, 0.32), (-0.14, -0.94)], [(0.44, -0.78), (0.52, 0.10), (0.38, 0.14), (0.32, -0.82)]]):
        p.shade(B.mask(q.pts(*f), 0.003, q.seed + 3 + k), 0.40, clip=cl)
    p.form(B.mask(B.leaf(q(-0.60, -1.0), q(-0.60, -1.34), 0.09 * q.r, 0.0, n=4), 0.0015, q.seed + 6), GOLD, "chisel", r=0.015, lo=0.2, hi=1.0, seam=3.0)


def m_wall(p, at, ramp):
    """A length of wall with teeth: a cover that stands."""
    q = at
    W = [(-1.0, 0.92), (-1.0, -0.62), (-0.62, -0.62), (-0.62, -0.32), (-0.22, -0.32), (-0.22, -0.62), (0.22, -0.62), (0.22, -0.32), (0.62, -0.32), (0.62, -0.62), (1.0, -0.62), (1.0, 0.92)]
    m = B.mask(q.pts(*W), 0.003, q.seed + 1)
    p.form(m, ramp if ramp is not TEAL else MARBLE, "chisel", r=0.12 * q.r, lo=0.10, hi=0.90, edge=(0.016, 0.22, -0.14), seam=4.0, under=0.55, grad=(0, -0.16))
    for k, y in enumerate((-0.02, 0.32, 0.62)):
        p.shade(B.mask(q.pts((-0.98, y), (0.98, y), (0.98, y + 0.035), (-0.98, y + 0.035)), 0, q.seed + 2 + k), 0.45, clip=m)
        for j, x in enumerate((-0.52, 0.02, 0.56) if k % 2 == 0 else (-0.24, 0.30)):
            p.shade(B.mask(q.pts((x, y - 0.32), (x + 0.03, y - 0.32), (x + 0.03, y), (x, y)), 0, q.seed + 10 + k * 4 + j), 0.40, clip=m)


def m_skull(p, at, ramp):
    """A skull, its sockets lit in the ramp's colour."""
    S = [(-0.62, -0.62), (-0.26, -0.92), (0.26, -0.92), (0.62, -0.62), (0.72, -0.10), (0.54, 0.26), (0.40, 0.34), (0.38, 0.78), (-0.38, 0.78), (-0.40, 0.34), (-0.54, 0.26), (-0.72, -0.10)]
    m = B.mask(at.pts(*S), 0.004, at.seed + 1)
    p.form(m, BONE, "soft", r=0.34 * at.r, lo=0.10, hi=0.94, seam=4.0, under=0.5, edge=(0.016, 0.22, -0.14))
    for k, sx in enumerate((-1, 1)):
        soc = B.mask(at.pts((sx * 0.10, -0.12), (sx * 0.24, -0.34), (sx * 0.50, -0.26), (sx * 0.50, 0.04), (sx * 0.28, 0.14)), 0.002, at.seed + 2 + k)
        p.lay(soc, np.zeros((N, N, 3), np.float32) + np.array([0.06, 0.02, 0.08], np.float32))
        e = at(sx * 0.31, -0.08)
        p.glowing(B.mask(B.blob(e[0], e[1], 0.105 * at.r, 7, 0.05, at.seed + 5 + k), 0, at.seed + 5 + k), ramp, r=0.05, lo=0.55, hi=1.0)
    p.shade(B.mask(at.pts((0.0, 0.10), (0.09, 0.30), (-0.09, 0.30)), 0, at.seed + 7), 0.85, clip=m)
    for k, x in enumerate((-0.20, 0.0, 0.20)):
        p.shade(B.mask(at.pts((x - 0.022, 0.48), (x + 0.022, 0.48), (x + 0.022, 0.80), (x - 0.022, 0.80)), 0, at.seed + 8 + k), 0.75, clip=m)


def m_cut(p, at, ramp):
    """The swing itself: one wide crescent, white along its leading edge."""
    c = at(-0.55, 0.0)
    m = B.mask(B.arc(c[0], c[1], at.r * 0.86, at.r * 1.36, at.deg - 74, at.deg + 74, n=14, taper=(1.0, 1.0), bulge=0.45), 0.003, at.seed)
    p.glowing(m, ramp, r=0.18 * at.r, lo=0.26, hi=0.96, bands=3, soft=0.5, hot=0.6)
    p.light(B.mask(B.arc(c[0], c[1], at.r * 1.16, at.r * 1.36, at.deg - 58, at.deg + 58, n=12, taper=(1.0, 1.0), bulge=0.3), 0.002, at.seed + 1), ramp[6], 0.95, clip=m, hot=0.9)


def m_fist(p, at, ramp):
    """A mailed fist thrown forward."""
    q = at
    cuff = B.mask(q.pts((-1.10, -0.50), (-0.46, -0.44), (-0.46, 0.44), (-1.10, 0.50)), 0.002, q.seed + 1)
    p.form(cuff, STEEL, "chisel", r=0.10 * q.r, lo=0.08, hi=0.90, seam=4.0, under=0.4, edge=(0.012, 0.2, -0.14))
    hand = B.mask(q.pts((-0.50, -0.52), (0.30, -0.62), (0.52, -0.52), (0.60, 0.50), (0.30, 0.62), (-0.50, 0.50)), 0.003, q.seed + 2)
    p.form(hand, STEEL, "soft", r=0.22 * q.r, lo=0.12, hi=0.92, seam=4.0, under=0.5, edge=(0.014, 0.22, -0.14))
    for k, y in enumerate((-0.56, -0.28, 0.0, 0.28)):
        fk = B.mask(q.pts((0.34, y), (0.80, y + 0.02), (0.84, y + 0.24), (0.36, y + 0.26)), 0.002, q.seed + 3 + k)
        p.form(fk, STEEL, "pillow", r=0.11 * q.r, lo=0.14, hi=1.0, seam=3.5, under=0.4)
    p.form(B.mask(q.pts((-0.54, -0.56), (-0.36, -0.58), (-0.36, 0.56), (-0.54, 0.54)), 0.001, q.seed + 8), ramp if ramp is not STEEL else GOLD, "chisel", r=0.02, lo=0.15, hi=0.95, seam=3.0, under=0.3)


def m_snow(p, at, ramp):
    """A flake of six arms, each with two barbs."""
    c = at(0, 0)
    for k in range(6):
        a = math.radians(60 * k + 30 + at.deg)
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        q = lambda f, o: (c[0] + at.r * (u[0] * f + v[0] * o), c[1] + at.r * (u[1] * f + v[1] * o))
        arm = B.masks([[q(0.0, 0.10), q(0.86, 0.085), q(1.04, 0.0), q(0.86, -0.085), q(0.0, -0.10)], [q(0.44, 0.0), q(0.76, 0.32), q(0.84, 0.22), q(0.58, 0.0)],
                       [q(0.44, 0.0), q(0.76, -0.32), q(0.84, -0.22), q(0.58, 0.0)]], 0.001, at.seed + k)
        p.under(arm, 0.35)
        p.seam(arm, 3.0, tuple(int(x * 0.45) for x in ramp[0]))
        lit = 0.78 + 0.16 * toward_light(c, q(1.0, 0.0))
        p.facet(arm, ramp, lit, lit - 0.16, 45, edge=(0.008, 0.12, -0.10), hot=0.4)
    p.glowing(B.mask(B.blob(c[0], c[1], 0.22 * at.r, 6, 0.02, at.seed + 9), 0, at.seed + 9), ramp, r=0.14 * at.r, lo=0.62, hi=1.0, seam=2.5)


def m_gust(p, at, ramp):
    """Wind: three bands that curl over at their ends."""
    for k, (y, ln, rr) in enumerate([(-0.52, 1.05, 0.34), (0.02, 1.30, 0.40), (0.56, 0.85, 0.28)]):
        x1 = -1.05 + ln * 1.35
        c = at(x1, y - rr * 0.86)
        band = B.masks([at.pts((-1.10, y - 0.045), (x1, y - 0.10), (x1, y + 0.10), (-1.10, y + 0.045))], 0.001, at.seed + k)
        hook = B.mask(B.arc(c[0], c[1], (rr - 0.09) * at.r, (rr + 0.11) * at.r, at.deg + 92, at.deg - 190, n=16, taper=(0.0, 0.8)), 0.001, at.seed + 5 + k)
        m = np.maximum(band, hook)
        p.under(m, 0.35)
        p.glowing(m, ramp, r=0.09 * at.r, lo=0.48, hi=1.0, bands=2, soft=0.5, seam=3.0, hot=0.6)


def m_stars(p, at, ramp):
    """Three stars going round a head."""
    c = at(0, 0.0)
    p.glowing(B.mask(B.arc(c[0], c[1], 0.80 * at.r, 0.90 * at.r, 0, 360, n=26, taper=(0.0, 0.0), ry=0.42), 0.001, at.seed), ramp, r=0.03, lo=0.36, hi=0.76, hot=0.4)
    for k, (a, r) in enumerate([(205, 0.36), (335, 0.42), (86, 0.54)]):
        a = math.radians(a)
        m_star(p, At(c[0] + 0.85 * at.r * math.cos(a), c[1] + 0.36 * at.r * math.sin(a), r * at.r, 16 * k, at.seed + 7 * k + 1), ramp)


def m_target(p, at, ramp):
    """Rings to aim at."""
    c = at(0, 0)
    for k, (r, st, lo, hi) in enumerate([(1.0, ramp, 0.22, 0.66), (0.74, BONE, 0.45, 1.0), (0.48, ramp, 0.26, 0.70), (0.22, BONE, 0.50, 1.0)]):
        m = B.mask(B.blob(c[0], c[1], r * at.r, 16, 0.012, at.seed + k), 0.002, at.seed + k)
        p.form(m, st, "chisel" if k == 0 else "soft", r=0.03, lo=lo, hi=hi, edge=(0.012, 0.20, -0.12), seam=3.5, under=0.45 if k == 0 else 0.25)


def m_daze(p, at, ramp):
    """A spiral: a head that swims."""
    n, L, R = 60, [], []
    c = at(0, 0)
    for i in range(n + 1):
        t = i / n
        a, r = math.radians(at.deg + 860 * t), at.r * (0.06 + 0.92 * t)
        w = at.r * (0.05 + 0.10 * t) * min(1.0, (1 - t) * 7)
        L.append((c[0] + (r + w) * math.cos(a), c[1] + (r + w) * math.sin(a)))
        R.append((c[0] + (r - w) * math.cos(a), c[1] + (r - w) * math.sin(a)))
    m = np.zeros((N, N), np.float32)
    for i in range(n):                                          # (piece by piece: a spiral crosses itself as one polygon)
        m = np.maximum(m, B.mask([L[i], L[i + 1], R[i + 1], R[i]], 0))
    p.under(m, 0.35)
    p.glowing(m, ramp, r=0.09 * at.r, lo=0.46, hi=1.0, bands=2, soft=0.5, seam=3.0, hot=0.7)


def m_crack(p, at, ramp):
    """A thing broken across: two halves of a round shield sprung apart, light in the break."""
    c = at(0, 0)
    disc = B.blob(c[0], c[1], 0.95 * at.r, 14, 0.02, at.seed)
    zig = [(-0.10, -1.2), (0.14, -0.52), (-0.14, -0.10), (0.16, 0.30), (-0.08, 1.2)]
    left = B.mask(at.pts(*([(-1.6, -1.2)] + zig + [(-1.6, 1.2)])), 0.001, at.seed + 1)
    whole = B.mask(disc, 0.002, at.seed + 2)
    p.glowing(B.mask(at.pts(*([(x - 0.16, y) for x, y in zig] + [(x + 0.16, y) for x, y in zig[::-1]])), 0.001, at.seed + 3) * B.mask(B.grow(disc, c[0], c[1], 1.08), 0.0), AMBER, r=0.05, lo=0.5, hi=1.0)
    for k, (half, dx) in enumerate(((left, -0.13), (1 - left, 0.13))):
        m = B.shift(whole * half, dx * at.r, 0.03 * (1 if k else -1))
        p.form(m, ramp, "chisel", r=0.12 * at.r, lo=0.10, hi=0.92, seam=3.5, under=0.45, edge=(0.014, 0.22, -0.14))


def m_chevrons(p, at, ramp):
    """Two chevrons going the way it faces: quickness."""
    for k, x in enumerate((-0.62, 0.16)):
        m = B.mask(at.pts((x, -0.86), (x + 0.40, -0.86), (x + 1.02, 0.0), (x + 0.40, 0.86), (x, 0.86), (x + 0.58, 0.0)), 0.002, at.seed + k)
        p.under(m, 0.4)
        p.glowing(m, ramp, r=0.16 * at.r, lo=0.42 + 0.14 * k, hi=0.90 + 0.10 * k, bands=3, soft=0.4, seam=3.5, hot=0.6)


def m_plus(p, at, ramp):
    Q.plus(p, at(0, 0), at.r * 0.95, ramp, at.seed + 1, w=0.40)


def m_moon(p, at, ramp):
    """A moon a third full, two stars in its arms: sleep."""
    c, r = at(0, 0), at.r
    full = B.mask(B.blob(c[0], c[1], 0.98 * r, 18, 0.008, at.seed), 0.002, at.seed)
    bite = B.mask(B.blob(*at(0.46, -0.20), 0.80 * r, 18, 0.008, at.seed + 1), 0.002, at.seed + 1)
    m = full * (1 - bite)
    p.form(m, GOLD, "pillow", r=0.30 * r, lo=0.34, hi=1.0, wrap=0.4, seam=4.0, under=0.4, edge=(0.014, 0.18, -0.10), soften=5.0)
    for x, y, q in ((0.48, -0.36, 0.34), (0.86, 0.30, 0.20)):
        m_star(p, at.but(x=at(x, y)[0], y=at(x, y)[1], r=q * r, seed=at.seed + 4), PALE)


def m_pot(p, at, ramp):
    """A black pot over its fire, steam off it."""
    for k, (x, tip, w, bend) in enumerate([(-0.52, (-0.46, 0.20), 0.26, -0.06), (0.0, (0.05, 0.06), 0.34, 0.05), (0.52, (0.50, 0.22), 0.26, 0.06)]):
        tongue(p, at(x, 1.10), at(tip[0], tip[1]), w * at.r, ramp, at.seed + 10 * k, bend * at.r)
    body = [(-0.86, -0.42), (0.86, -0.42), (0.92, 0.02), (0.72, 0.46), (0.36, 0.70), (-0.36, 0.70), (-0.72, 0.46), (-0.92, 0.02)]
    m = B.mask(at.pts(*body), 0.003, at.seed + 40)
    p.form(m, STEEL, "pillow", r=0.44 * at.r, lo=0.02, hi=0.52, wrap=0.4, seam=4.0, under=0.45, soften=5.0, edge=(0.012, 0.18, -0.10))
    p.form(B.mask(at.pts((-1.0, -0.58), (1.0, -0.58), (1.0, -0.38), (-1.0, -0.38)), 0.002, at.seed + 41), STEEL, "chisel", r=0.05 * at.r, lo=0.08, hi=0.74, seam=3.5, under=0.4, edge=(0.010, 0.2, -0.14))
    p.glowing(B.mask(at.pts((-0.80, -0.70), (-0.30, -0.80), (0.34, -0.76), (0.80, -0.70), (0.74, -0.56), (-0.74, -0.56)), 0.004, at.seed + 42), AMBER, r=0.05, lo=0.50, hi=0.98, seam=3.0)
    for k, x in enumerate((-0.34, 0.26)):
        p.light(B.mask(B.leaf(at(x, -0.84), at(x + 0.12, -1.36), 0.10 * at.r, (0.10 if k else -0.10) * at.r, fat=0.5, n=7), 0.002, at.seed + 43 + k), PALE[5], 0.65, hot=0.3)


def m_anvil(p, at, ramp):
    """An anvil with a blow's sparks on it."""
    A = [(-1.10, -0.40), (-0.62, -0.54), (0.92, -0.54), (0.92, -0.16), (0.40, 0.00), (0.30, 0.34), (0.66, 0.66), (0.66, 0.90), (-0.60, 0.90), (-0.60, 0.66), (-0.24, 0.34), (-0.34, 0.00), (-0.72, -0.12)]
    m = B.mask(at.pts(*A), 0.003, at.seed + 1)
    p.form(m, STEEL, "chisel", r=0.12 * at.r, lo=0.08, hi=0.84, seam=4.0, under=0.55, edge=(0.014, 0.24, -0.14))
    p.light(B.mask(at.pts((-0.90, -0.44), (-0.60, -0.51), (0.88, -0.51), (0.88, -0.42), (-0.60, -0.40)), 0.001, at.seed + 2), STEEL[6], 0.8, clip=m)
    c = at(0.18, -0.56)
    p.glowing(B.mask(B.star(c[0], c[1], 0.62 * at.r, 0.15 * at.r, 4, rot=math.radians(20)), 0.001, at.seed + 3), ramp, r=0.06, lo=0.55, hi=1.0, hot=0.9)
    for k, (x, y) in enumerate([(-0.44, -0.92), (0.72, -1.00), (0.98, -0.70), (-0.12, -1.10)]):
        e = at(x, y)
        p.glowing(B.mask(B.leaf(B.along(c, e, 0.62), e, 0.05 * at.r, 0.0, n=4), 0, at.seed + 4 + k), ramp, r=0.02, lo=0.6, hi=1.0)


def m_lantern(p, at, ramp):
    """A lantern held up, its flame behind glass."""
    p.form(B.mask(B.arc(*at(0, -0.78), 0.26 * at.r, 0.36 * at.r, 180, 360, n=12, taper=(0.0, 0.0)), 0.001, at.seed + 1), STEEL, "pillow", r=0.03, lo=0.15, hi=0.92, seam=3.0)
    glass = B.mask(at.pts((-0.44, -0.46), (0.44, -0.46), (0.52, 0.58), (-0.52, 0.58)), 0.002, at.seed + 2)
    p.glowing(glass, ramp, r=0.40 * at.r, lo=0.22, hi=0.72, bands=3, soft=0.5, seam=3.0)
    tongue(p, at(0.0, 0.46), at(0.0, -0.34), 0.30 * at.r, ramp if ramp is not GOLD else FIRE, at.seed + 3)
    for x in (-0.48, 0.40):
        p.form(B.mask(at.pts((x, -0.48), (x + 0.08, -0.48), (x + 0.10, 0.60), (x - 0.02, 0.60)), 0.001, at.seed + 7), STEEL, "pillow", r=0.03, lo=0.06, hi=0.80, seam=3.0)
    for k, (y0, y1, w0, w1) in enumerate([(-0.78, -0.44, 0.26, 0.62), (0.54, 0.80, 0.66, 0.60)]):
        p.form(B.mask(at.pts((-w0, y0), (w0, y0), (w1, y1), (-w1, y1)), 0.002, at.seed + 8 + k), STEEL, "chisel", r=0.07 * at.r, lo=0.08, hi=0.86, seam=3.5, under=0.4, edge=(0.010, 0.22, -0.14))


def m_loaf(p, at, ramp):
    """A loaf, three cuts across its crust."""
    L = [(-1.02, 0.30), (-0.98, -0.10), (-0.66, -0.48), (-0.10, -0.62), (0.52, -0.52), (0.96, -0.16), (1.02, 0.28), (0.78, 0.56), (-0.80, 0.58)]
    m = B.mask(at.pts(*L), 0.003, at.seed + 1)
    p.form(m, AMBER, "pillow", r=0.42 * at.r, lo=0.14, hi=0.84, wrap=0.4, seam=4.0, under=0.55, soften=5.0, edge=(0.014, 0.16, -0.12))
    for k, x in enumerate((-0.56, -0.04, 0.48)):
        cut = B.mask(B.leaf(at(x - 0.16, -0.42), at(x + 0.20, 0.10), 0.12 * at.r, 0.03 * at.r, fat=0.5, n=6), 0.002, at.seed + 2 + k)
        p.form(cut * m, BONE, "soft", r=0.05, lo=0.55, hi=1.0, seam=2.5, under=0.2)


def m_cards(p, at, ramp):
    """Three cards fanned, a star on the one in front."""
    for k, (x, a) in enumerate([(-0.46, -20), (0.46, 20), (0.0, 0)]):
        q = at.but(x=at(x, 0.10 if k < 2 else 0.0)[0], y=at(x, 0.10 if k < 2 else 0.0)[1], deg=at.deg + a, seed=at.seed + 20 * k)
        m = B.mask(q.pts((-0.48, -0.78), (0.48, -0.78), (0.48, 0.78), (-0.48, 0.78)), 0.002, q.seed + 1)
        p.form(m, BONE, "chisel", r=0.05 * q.r, lo=0.30, hi=0.96, seam=4.0, under=0.55, edge=(0.012, 0.2, -0.12))
        inner = B.mask(q.pts((-0.36, -0.66), (0.36, -0.66), (0.36, 0.66), (-0.36, 0.66)), 0.001, q.seed + 2)
        p.facet(inner, ramp, 0.42 if k < 2 else 0.52, 0.20 if k < 2 else 0.26, 70, seam=2.5)
        m_star(p, q.but(r=0.36 * q.r), GOLD)


def m_boot(p, at, ramp):
    """A walker's boot, mid step."""
    b = [(-0.46, -0.96), (0.26, -0.96), (0.28, 0.06), (0.62, 0.26), (1.02, 0.40), (1.06, 0.72), (-0.52, 0.72), (-0.54, 0.10)]
    m = B.mask(at.pts(*b), 0.003, at.seed + 1)
    p.form(m, LEATHER, "soft", r=0.26 * at.r, lo=0.16, hi=1.0, seam=4.0, under=0.5, edge=(0.014, 0.26, -0.12))
    p.form(B.mask(at.pts((-0.60, 0.66), (1.12, 0.66), (1.12, 0.86), (-0.60, 0.86)), 0.002, at.seed + 2), WOOD, "chisel", r=0.04 * at.r, lo=0.04, hi=0.62, seam=3.5, under=0.4)
    p.form(B.mask(at.pts((-0.58, -1.06), (0.36, -1.06), (0.36, -0.74), (-0.58, -0.74)), 0.002, at.seed + 3), BONE, "soft", r=0.08 * at.r, lo=0.30, hi=0.96, seam=3.5, under=0.35)
    for k, y in enumerate((-0.44, -0.16, 0.12)):
        p.form(B.mask(at.pts((-0.02, y), (0.34 + 0.05 * k, y + 0.05), (0.34 + 0.05 * k, y + 0.15), (-0.02, y + 0.10)), 0.001, at.seed + 4 + k), GOLD, "chisel", r=0.012, lo=0.2, hi=0.96, seam=2.5)
    for k, (y, ln) in enumerate([(-0.30, 0.46), (0.12, 0.62), (0.52, 0.42)]):
        p.light(B.mask(at.pts((-0.70 - ln, y), (-0.70, y - 0.04), (-0.70, y + 0.04)), 0, at.seed + 8 + k), PALE[5], 0.65)


def m_chest(p, at, ramp):
    """A chest just open, light coming out of it."""
    p.glowing(B.mask(at.pts((-0.84, -0.22), (0.84, -0.22), (0.96, -0.02), (-0.96, -0.02)), 0.002, at.seed), ramp, r=0.05, lo=0.6, hi=1.0, hot=0.9)
    lid = B.mask(at.pts((-1.0, -0.30), (-0.94, -0.72), (-0.60, -0.98), (0.60, -0.98), (0.94, -0.72), (1.0, -0.30)), 0.003, at.seed + 1)
    box = B.mask(at.pts((-1.0, -0.04), (1.0, -0.04), (0.94, 0.86), (-0.94, 0.86)), 0.003, at.seed + 2)
    for m in (lid, box):
        p.form(m, WOOD, "chisel", r=0.10 * at.r, lo=0.12, hi=0.90, seam=4.0, under=0.55, edge=(0.014, 0.22, -0.14))
    for k, x in enumerate((-0.74, 0.54)):
        for m, y0, y1 in ((lid, -1.0, -0.28), (box, -0.06, 0.88)):
            p.form(B.mask(at.pts((x, y0), (x + 0.20, y0), (x + 0.20, y1), (x, y1)), 0.001, at.seed + 3 + k) * m, GOLD, "chisel", r=0.03, lo=0.12, hi=0.95, seam=3.0)
    p.form(B.mask(at.pts((-0.18, -0.36), (0.18, -0.36), (0.18, 0.22), (0.0, 0.34), (-0.18, 0.22)), 0.001, at.seed + 9), GOLD, "chisel", r=0.05 * at.r, lo=0.15, hi=1.0, seam=3.0, under=0.4)


def m_tower(p, at, ramp):
    """A watchtower with a light at its top."""
    body = B.mask(at.pts((-0.44, -0.34), (0.44, -0.34), (0.60, 1.06), (-0.60, 1.06)), 0.003, at.seed + 1)
    p.form(body, MARBLE, "chisel", r=0.14 * at.r, lo=0.04, hi=0.72, seam=4.0, under=0.5, edge=(0.014, 0.2, -0.14))
    for k, y in enumerate((0.0, 0.32, 0.66)):
        p.shade(B.mask(at.pts((-0.70, y), (0.70, y), (0.70, y + 0.035), (-0.70, y + 0.035)), 0, at.seed + 2 + k), 0.45, clip=body)
    p.glowing(B.mask(at.pts((-0.36, -0.86), (0.36, -0.86), (0.36, -0.36), (-0.36, -0.36)), 0.001, at.seed + 6), ramp, r=0.22 * at.r, lo=0.50, hi=1.0, bands=2, hot=0.9)
    for x in (-0.46, 0.34):
        p.form(B.mask(at.pts((x, -0.88), (x + 0.12, -0.88), (x + 0.12, -0.34), (x, -0.34)), 0.001, at.seed + 7), WOOD, "pillow", r=0.03, lo=0.1, hi=0.8, seam=3.0)
    p.form(B.mask(at.pts((-0.66, -0.46), (0.66, -0.46), (0.66, -0.26), (-0.66, -0.26)), 0.002, at.seed + 8), WOOD, "chisel", r=0.04 * at.r, lo=0.12, hi=0.88, seam=3.5, under=0.45)
    p.form(B.mask(at.pts((0.0, -1.34), (0.72, -0.84), (-0.72, -0.84)), 0.002, at.seed + 9), RIP, "chisel", r=0.10 * at.r, lo=0.10, hi=0.72, seam=3.5, under=0.45, edge=(0.012, 0.2, -0.12))


def m_sign(p, at, ramp):
    """A signpost with two arms."""
    p.form(B.mask(at.pts((-0.10, -1.05), (0.10, -1.05), (0.12, 1.10), (-0.12, 1.10)), 0.002, at.seed + 1), WOOD, "pillow", r=0.05, lo=0.08, hi=0.80, seam=3.5, under=0.45)
    for k, (d, y) in enumerate(((1, -0.64), (-1, -0.02))):
        m = B.mask(at.pts((-0.52 * d, y - 0.25), (0.66 * d, y - 0.25), (1.06 * d, y), (0.66 * d, y + 0.25), (-0.52 * d, y + 0.25)), 0.003, at.seed + 2 + k)
        p.form(m, WOOD, "chisel", r=0.05 * at.r, lo=0.30, hi=1.0, seam=4.0, under=0.5, edge=(0.012, 0.22, -0.12))
        for j, x in enumerate((-0.28, 0.06, 0.40)):
            p.shade(B.mask(at.pts((x * d - 0.10, y - 0.05), (x * d + 0.12, y - 0.05), (x * d + 0.12, y + 0.05), (x * d - 0.10, y + 0.05)), 0, at.seed + 6 + j), 0.55, clip=m)


def m_hawk(p, at, ramp):
    """A bird stooping, seen from before it: two broad wings in torn fingers, its head between them."""
    q = at
    for k, sx in enumerate((-1, 1)):
        far = [(0.06, -0.20), (0.46, -0.72), (1.10, -1.00), (0.98, -0.66), (1.22, -0.52), (0.96, -0.30), (1.12, -0.06), (0.76, 0.02), (0.84, 0.30), (0.46, 0.22), (0.16, 0.36)]
        m = B.mask(q.pts(*[(sx * x, y) for x, y in far]), 0.003, q.seed + k)
        p.fire(m, ramp, q(0.0, 0.10), q.r * 1.75, lo=0.06, hi=0.62, bands=3, soft=0.3, hot=0.3)
        near = [(0.08, -0.14), (0.42, -0.50), (0.84, -0.66), (0.70, -0.36), (0.80, -0.20), (0.54, -0.04), (0.16, 0.22)]
        p.fire(B.mask(q.pts(*[(sx * x, y) for x, y in near]), 0.003, q.seed + 4 + k), ramp, q(0.0, 0.10), q.r * 1.2, lo=0.44, hi=0.86, bands=2, soft=0.35, hot=0.6)
    tail = B.mask(q.pts((-0.14, 0.30), (0.14, 0.30), (0.36, 0.98), (0.12, 0.84), (0.0, 1.10), (-0.12, 0.84), (-0.36, 0.98)), 0.003, q.seed + 8)
    p.fire(tail, ramp, q(0.0, 0.20), q.r * 1.2, lo=0.12, hi=0.70, bands=3, soft=0.3, hot=0.4)
    body = B.mask(q.pts((-0.17, -0.30), (-0.10, -0.56), (0.10, -0.56), (0.17, -0.30), (0.24, 0.12), (0.10, 0.50), (-0.10, 0.50), (-0.24, 0.12)), 0.003, q.seed + 9)
    p.under(body, 0.4)
    p.fire(body, ramp, q(0.0, 0.0), q.r * 0.8, lo=0.60, hi=1.0, bands=2, soft=0.4, hot=0.8)
    for k, sx in enumerate((-1, 1)):
        p.shade(B.mask(q.pts((sx * 0.03, -0.42), (sx * 0.13, -0.50), (sx * 0.12, -0.38)), 0, q.seed + 12 + k), 0.95)
    p.form(B.mask(q.pts((-0.075, -0.36), (0.075, -0.36), (0.0, -0.10)), 0.001, q.seed + 14), GOLD, "chisel", r=0.012, lo=0.3, hi=1.0, seam=3.0)


def m_wolf(p, at, ramp):
    """A wolf's head from before it, its ruff standing."""
    q = at
    ruff = [(-0.60, -0.40), (-1.02, -0.34), (-0.86, -0.04), (-1.10, 0.18), (-0.78, 0.30), (-0.82, 0.62), (-0.46, 0.58), (-0.30, 0.92), (0.0, 0.74), (0.30, 0.92), (0.46, 0.58), (0.82, 0.62), (0.78, 0.30), (1.10, 0.18), (0.86, -0.04), (1.02, -0.34), (0.60, -0.40)]
    m = B.mask(q.pts(*ruff), 0.004, q.seed + 1)
    if ramp in (FIRE, RIP):
        p.fire(m, ramp, q(0.0, 0.20), q.r * 1.35, lo=0.10, hi=0.72, bands=3, soft=0.3, hot=0.4)
    else:
        p.form(m, ramp, "chisel", r=0.14 * q.r, lo=0.04, hi=0.62, seam=4.0, under=0.5, edge=(0.014, 0.26, -0.10))
    face = [(-0.66, -1.00), (-0.24, -0.58), (0.24, -0.58), (0.66, -1.00), (0.72, -0.18), (0.54, 0.16), (0.27, 0.36), (0.22, 0.78), (0.0, 0.94), (-0.22, 0.78), (-0.27, 0.36), (-0.54, 0.16), (-0.72, -0.18)]
    f = B.mask(q.pts(*face), 0.003, q.seed + 2)
    st = STONE if ramp in (FIRE, RIP) else ramp
    p.form(f, st, "chisel", r=0.16 * q.r, lo=0.14 if st is STONE else 0.24, hi=0.86 if st is STONE else 0.98, seam=4.5, under=0.55, edge=(0.016, 0.28, -0.12))
    for k, sx in enumerate((-1, 1)):
        p.shade(B.mask(q.pts((sx * 0.58, -0.84), (sx * 0.34, -0.54), (sx * 0.60, -0.38)), 0.001, q.seed + 3 + k), 0.75, clip=f)
        p.shade(B.mask(q.pts((sx * 0.08, -0.30), (sx * 0.60, -0.34), (sx * 0.56, -0.16), (sx * 0.20, -0.02)), 0.001, q.seed + 5 + k), 0.55, clip=f)
        e = B.mask(q.pts((sx * 0.16, -0.04), (sx * 0.50, -0.24), (sx * 0.42, 0.00), (sx * 0.24, 0.08)), 0.001, q.seed + 7 + k)
        p.glowing(e, FIRE if ramp in (FIRE, RIP) else GOLD, r=0.02, lo=0.66, hi=1.0, hot=1.0)
    p.light(B.mask(q.pts((-0.10, -0.40), (0.10, -0.40), (0.16, 0.46), (0.0, 0.56), (-0.16, 0.46)), 0.002, q.seed + 9), st[5], 0.40, clip=f)
    p.shade(B.mask(q.pts((-0.15, 0.50), (0.15, 0.50), (0.09, 0.66), (0.0, 0.72), (-0.09, 0.66)), 0.001, q.seed + 10), 0.96, clip=f)
    for k, sx in enumerate((-1, 1)):
        p.form(B.mask(q.pts((sx * 0.20, 0.74), (sx * 0.07, 0.82), (sx * 0.13, 1.06)), 0, q.seed + 11 + k), BONE, "chisel", r=0.010, lo=0.5, hi=1.0, seam=2.5)


def m_bomb(p, at, ramp):
    """A round bomb, its fuse nearly down."""
    c, r = at(-0.10, 0.18), at.r * 0.74
    ball = B.mask(B.blob(c[0], c[1], r, 14, 0.014, at.seed + 1), 0.002, at.seed + 1)
    p.form(ball, STEEL, "pillow", r=r, lo=0.02, hi=0.62, wrap=0.5, seam=4.5, under=0.55, edge=(0.014, 0.26, -0.10), soften=6.0)
    p.light(B.mask(B.arc(c[0], c[1], r * 0.60, r * 0.80, 196, 262, n=8, taper=(1.0, 1.0), bulge=0.25), 0.002, at.seed + 2), PALE[5], 0.85, clip=ball)
    for k, (a, ln) in enumerate(((52, 0.80), (18, 0.62), (96, 0.66))):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        p.glowing(B.mask(B.leaf((c[0] + d[0] * r * 0.12, c[1] + d[1] * r * 0.12), (c[0] + d[0] * r * ln * 1.15, c[1] + d[1] * r * ln * 1.15), 0.035, 0.03 * (k - 1), n=4), 0.004, at.seed + 3 + k) * ball, ramp, r=0.02, lo=0.50, hi=1.0)
    p.form(B.mask(at.pts((0.22, -0.60), (0.48, -0.42), (0.34, -0.20), (0.06, -0.40)), 0.002, at.seed + 8), STEEL, "chisel", r=0.02, lo=0.12, hi=0.86, seam=3.5, under=0.4)
    a, b, d = at(0.34, -0.48), at(0.56, -0.92), at(0.78, -0.78)
    p.form(B.mask([a, (b[0] - 0.012, b[1] - 0.008), d, (b[0] + 0.014, b[1] + 0.030), (a[0] + 0.035, a[1] + 0.012)], 0.001, at.seed + 9), WOOD, "chisel", r=0.012, lo=0.3, hi=1.0, seam=3.0)
    m_star(p, At(d[0], d[1], at.r * 0.40, 12, at.seed + 10), AMBER)


def m_foe(p, at, ramp):
    """One of them, whole: horned, its eyes red."""
    pawn(p, at.x, at.y + at.r * 1.02, at.r * 2.05, at.seed, tilt=at.deg)


def m_friend(p, at, ramp):
    """One of us, whole: blue, a light in the chest."""
    pawn(p, at.x, at.y + at.r * 1.02, at.r * 2.05, at.seed, friend=True, tilt=at.deg)


def m_ride(p, at, ramp):
    """One of us on the shoulders of one of them."""
    pawn(p, at.x - 0.40 * at.r, at.y + 0.30 * at.r, 1.16 * at.r, at.seed + 40, friend=True, tilt=-15)
    pawn(p, at.x + 0.16 * at.r, at.y + 1.14 * at.r, 1.72 * at.r, at.seed, tilt=9)
    for k, (x, y, d) in enumerate([(-0.96, -0.10, 200), (0.98, -0.26, -24), (-0.90, 0.34, 172)]):
        p.glowing(B.mask(at.pts((x, y - 0.03), (x + 0.30 * math.cos(math.radians(d)), y + 0.30 * math.sin(math.radians(d))), (x, y + 0.05)), 0.001, at.seed + 80 + k), AMBER, r=0.012, lo=0.55, hi=1.0)


def m_frozen(p, at, ramp):
    """One of them shut in a block of ice."""
    block = [(-0.66, -1.02), (0.34, -1.12), (0.76, -0.84), (0.82, 0.72), (0.52, 1.02), (-0.58, 1.00), (-0.86, 0.74), (-0.84, -0.74)]
    m = B.mask(at.pts(*block), 0.003, at.seed + 1)
    p.form(m, ramp, "chisel", r=0.13 * at.r, lo=0.40, hi=0.92, seam=4.5, under=0.55, edge=(0.016, 0.20, -0.16))
    pawn(p, at.x, at.y + 0.88 * at.r, 1.62 * at.r, at.seed, k=1.0)
    p.lay(m * 0.44, np.zeros((N, N, 3), np.float32) + np.asarray(ramp[4], np.float32) / 255.0)
    for k, sx in enumerate((-1, 1)):                            # its eyes still burn in there
        p.glowing(B.mask(B.blob(at.x + sx * 0.145 * at.r, at.y - 0.34 * at.r, 0.085 * at.r, 5, 0.04, at.seed + 5 + k, ry=0.055 * at.r), 0), RIP, r=0.016, lo=0.40, hi=0.72)
    for k, (f, a) in enumerate([([(-0.62, -0.92), (-0.20, -0.98), (-0.62, 0.26), (-0.76, 0.40)], 0.85), ([(0.34, -1.04), (0.52, -0.98), (-0.04, 0.94), (-0.26, 0.94)], 0.50), ([(0.66, -0.72), (0.74, -0.62), (0.74, 0.64), (0.58, 0.80)], 0.70)]):
        p.light(B.mask(at.pts(*f), 0.002, at.seed + 7 + k), ramp[6], a, clip=m, hot=0.3)
    for k, (x, y, h) in enumerate([(-0.92, 1.08, 0.56), (0.90, 1.08, 0.70), (-0.60, 1.10, 0.32)]):
        p.facet(B.mask(at.pts((x - 0.13, y), (x + 0.02, y - h), (x + 0.15, y)), 0.002, at.seed + 11 + k), ramp, 0.98, 0.46, 25, edge=(0.010, 0.1, -0.1), seam=3.0, under=0.4)


def m_brokendie(p, at, ramp):
    """A die with a crack right through it."""
    d20(p, at(0, 0), at.r, ramp, at.seed + 1)
    zig = [(-0.16, -1.10), (0.12, -0.58), (-0.20, -0.16), (0.18, 0.26), (-0.10, 0.62), (0.06, 1.10)]
    wide = lambda w: at.pts(*([(x - w, y) for x, y in zig] + [(x + w, y) for x, y in zig[::-1]]))
    inside = np.clip(p.a, 0, 1) * B.mask(B.blob(at.x, at.y, at.r * 1.02, 6, 0.0, at.seed, rot=0.52), 0)
    p.lay(B.mask(wide(0.115), 0.002, at.seed + 2) * inside, np.zeros((N, N, 3), np.float32) + np.array([0.05, 0.02, 0.07], np.float32))
    p.glowing(B.mask(wide(0.050), 0.002, at.seed + 3) * inside, FIRE, r=0.02, lo=0.55, hi=1.0, hot=1.0)
    for k, (a, b) in enumerate([((0.12, -0.58), (0.52, -0.66)), ((-0.20, -0.16), (-0.62, -0.02)), ((0.18, 0.26), (0.58, 0.42))]):
        p.shade(B.mask(B.leaf(at(*a), at(*b), 0.05 * at.r, 0.0, n=4), 0.002, at.seed + 4 + k), 0.95, clip=inside)


def m_mask(p, at, ramp):
    """A player's mask, laughing."""
    q = at
    m = B.mask(q.pts((-0.80, -0.70), (-0.40, -0.84), (0.0, -0.78), (0.40, -0.84), (0.80, -0.70), (0.84, 0.08), (0.52, 0.68), (0.0, 0.98), (-0.52, 0.68), (-0.84, 0.08)), 0.003, q.seed + 1)
    p.form(m, BONE, "soft", r=0.36 * q.r, lo=0.14, hi=1.0, seam=4.5, under=0.55, edge=(0.016, 0.22, -0.14))
    p.form(B.mask(q.pts((-0.80, -0.70), (-0.40, -0.84), (0.0, -0.78), (0.0, -0.44), (-0.50, -0.40), (-0.82, -0.30)), 0.002, q.seed + 2) * m, ramp, "chisel", r=0.03, lo=0.20, hi=0.86, seam=3.0)
    for k, sx in enumerate((-1, 1)):
        c = q(sx * 0.40, 0.02)
        p.shade(B.mask(B.arc(c[0], c[1], 0.17 * q.r, 0.33 * q.r, 186, 354, n=9, taper=(0.6, 0.6)), 0.001, q.seed + 3 + k), 0.98, clip=m)
        p.light(B.mask(B.blob(*q(sx * 0.58, 0.28), 0.12 * q.r, 8, 0.05, q.seed + 5 + k), 0), ramp[4], 0.55, clip=m)
    grin = B.mask(q.pts((-0.52, 0.22), (-0.24, 0.32), (0.0, 0.34), (0.24, 0.32), (0.52, 0.22), (0.34, 0.60), (0.0, 0.76), (-0.34, 0.60)), 0.002, q.seed + 7)
    p.shade(grin, 0.98, clip=m)
    p.light(B.mask(q.pts((-0.44, 0.27), (-0.22, 0.345), (0.0, 0.365), (0.22, 0.345), (0.44, 0.27), (0.38, 0.40), (0.0, 0.48), (-0.38, 0.40)), 0.001, q.seed + 8), (255, 250, 236), 0.95, clip=grin)
    p.light(B.mask(q.pts((-0.05, -0.34), (0.05, -0.34), (0.10, 0.12), (0.0, 0.18), (-0.10, 0.12)), 0.002, q.seed + 9), (255, 250, 236), 0.55, clip=m)


def m_hook(p, at, ramp):
    """A harpoon's barbed head on its shaft, the rope behind it."""
    q = at
    n, L, R = 30, [], []
    for i in range(n + 1):                                      # the rope swings away under the shaft
        t = i / n
        x, y = -0.80 - 0.10 * math.sin(6.0 * t) - 0.30 * t, 0.06 + 0.95 * t
        w = 0.050
        L.append(q(x - w, y - w)), R.append(q(x + w, y + w))
    p.form(B.mask(L + R[::-1], 0.002, q.seed + 1), BONE, "chisel", r=0.012, lo=0.16, hi=0.86, seam=3.0, under=0.35)
    p.form(B.mask(q.pts((-1.16, -0.085), (0.40, -0.075), (0.40, 0.075), (-1.16, 0.085)), 0.0015, q.seed + 2), WOOD, "pillow", r=0.03, lo=0.10, hi=0.94, seam=3.5, under=0.45)
    for k, x in enumerate((-0.86, 0.12)):
        p.form(B.mask(q.pts((x, -0.12), (x + 0.16, -0.12), (x + 0.16, 0.12), (x, 0.12)), 0.001, q.seed + 3 + k), GOLD, "chisel", r=0.015, lo=0.15, hi=0.95, seam=3.0)
    head = [(1.22, 0.0), (0.66, -0.26), (0.20, -0.62), (0.40, -0.18), (0.30, 0.0), (0.40, 0.18), (0.20, 0.62), (0.66, 0.26)]
    m = B.mask(q.pts(*head), 0.002, q.seed + 6)
    p.form(m, STEEL, "chisel", r=0.10 * q.r, lo=0.16, hi=1.0, seam=4.0, under=0.55, edge=(0.013, 0.24, -0.14))
    p.light(B.mask(q.pts((1.10, -0.02), (0.62, -0.18), (0.44, -0.08), (0.44, 0.0)), 0.001, q.seed + 7), PALE[6], 0.75, clip=m)


def m_chain(p, at, ramp):
    """Three links of a chain, a light running along it."""
    for k, x in enumerate((-0.82, 0.82, 0.0)):
        c = at(x, 0)
        flat = x == 0.0
        rx, ry, w = (0.60, 0.16, 0.0) if flat else (0.60, 0.40, 0.18)
        out = [at(x + rx * math.cos(a), ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 26, endpoint=False)]
        m = B.mask(out, 0.001, at.seed + k)
        if w:
            m = np.clip(m - B.mask([at(x + (rx - w) * math.cos(a), (ry - w) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 22, endpoint=False)], 0.001, at.seed + 5 + k), 0, 1)
        p.form(m, ramp if ramp not in (GOLD, FIRE) else AMBER, "pillow", r=0.07 * at.r, lo=0.10, hi=1.0, seam=4.0, under=0.5, edge=(0.012, 0.24, -0.14))


def m_coin(p, at, ramp):
    """A gold piece with a star struck in it."""
    c, r = at(0, 0), at.r * 0.88
    rim = B.mask(B.blob(c[0], c[1], r, 18, 0.008, at.seed), 0.001, at.seed)
    p.form(rim, AMBER, "chisel", r=0.07 * at.r, lo=0.10, hi=1.0, seam=4.5, under=0.55, edge=(0.016, 0.26, -0.14))
    face = B.mask(B.blob(c[0], c[1], r * 0.76, 18, 0.008, at.seed + 1), 0.001, at.seed + 1)
    p.form(face, AMBER, "soft", r=0.30 * at.r, lo=0.26, hi=0.74, seam=3.5, grad=(35, -0.24))
    p.form(B.mask(B.star(c[0], c[1], r * 0.60, r * 0.19, 4), 0.001, at.seed + 2), AMBER, "chisel", r=0.05, lo=0.40, hi=1.0, seam=3.5, under=0.45, edge=(0.010, 0.2, -0.16))
    p.light(B.mask(B.arc(c[0], c[1], r * 0.80, r * 0.94, 200, 268, n=8, taper=(1.0, 1.0), bulge=0.2), 0.001, at.seed + 3), (255, 252, 226), 0.95, clip=rim)


def m_rainbow(p, at, ramp):
    """A bow of colours, its feet in light."""
    c = at(0.0, 0.62)
    for k, st in enumerate((RIP, AMBER, GOLD, LEAF, ICE, VIOLET)):
        r = at.r * (1.12 - 0.105 * k)
        p.glowing(B.mask(B.arc(c[0], c[1], r - at.r * 0.105, r, 183, 357, n=26, taper=(1.0, 1.0), ry=0.98), 0.002, at.seed + k), st, r=0.03, lo=0.52, hi=0.92, bands=2, soft=0.4, seam=2.5 if k == 0 else 0.0)
    for k, sx in enumerate((-1, 1)):
        q = at(sx * 0.80, 0.62)
        p.glowing(B.mask(B.star(q[0], q[1], 0.42 * at.r, 0.09 * at.r, 4), 0.001, at.seed + 10 + k), PALE, r=0.03, lo=0.62, hi=1.0, hot=0.8)


def m_anchor(p, at, ramp):
    """An anchor."""
    q = at
    c = q(0.0, -0.80)
    ring = np.clip(B.mask(B.blob(c[0], c[1], 0.25 * q.r, 14, 0.0, q.seed), 0) - B.mask(B.blob(c[0], c[1], 0.13 * q.r, 12, 0.0, q.seed + 1), 0), 0, 1)
    p.form(ring, STEEL, "pillow", r=0.05, lo=0.14, hi=0.96, seam=4.0, under=0.45)
    o = q(0.0, 0.18)
    arms = B.mask(B.arc(o[0], o[1], 0.56 * q.r, 0.80 * q.r, 6, 174, n=20, taper=(1.0, 1.0), bulge=0.12), 0.002, q.seed + 2)
    p.form(arms, STEEL, "chisel", r=0.09 * q.r, lo=0.08, hi=0.92, seam=4.0, under=0.55, edge=(0.013, 0.24, -0.14))
    p.form(B.mask(q.pts((-0.10, -0.60), (0.10, -0.60), (0.14, 0.86), (0.0, 1.06), (-0.14, 0.86)), 0.002, q.seed + 3), STEEL, "chisel", r=0.07 * q.r, lo=0.16, hi=1.0, seam=4.0, under=0.45, edge=(0.012, 0.22, -0.14))
    p.form(B.mask(q.pts((-0.52, -0.46), (0.52, -0.46), (0.52, -0.28), (-0.52, -0.28)), 0.002, q.seed + 4), ramp if ramp is not STEEL else GOLD, "chisel", r=0.03, lo=0.16, hi=0.94, seam=4.0, under=0.45)
    for k, sx in enumerate((-1, 1)):
        p.form(B.mask(q.pts((sx * 0.92, 0.00), (sx * 0.40, 0.18), (sx * 0.74, 0.46)), 0.002, q.seed + 5 + k), STEEL, "chisel", r=0.05 * q.r, lo=0.20, hi=1.0, seam=4.0, under=0.45, edge=(0.012, 0.22, -0.14))


MOTIFS = {"flame": m_flame, "wound": m_wound, "ball": m_ball, "lance": m_lance, "orb": m_orb, "bolt": m_bolt, "arrow": m_arrow, "sword": m_sword, "hammer": m_hammer,
          "axe": m_axe, "shield": m_shield, "sprig": m_sprig, "sun": m_sun, "drop": m_drop, "rock": m_rock, "spikes": m_spikes, "star": m_star,
          "heart": m_heart, "glass": m_glass, "bell": m_bell, "eye": m_eye, "die": m_die, "claw": m_claw, "banner": m_banner, "wall": m_wall,
          "skull": m_skull, "cut": m_cut, "fist": m_fist, "snow": m_snow, "gust": m_gust, "stars": m_stars, "target": m_target, "daze": m_daze,
          "crack": m_crack, "chevrons": m_chevrons, "plus": m_plus, "moon": m_moon, "pot": m_pot, "anvil": m_anvil, "lantern": m_lantern, "loaf": m_loaf,
          "cards": m_cards, "boot": m_boot, "chest": m_chest, "tower": m_tower, "sign": m_sign, "hawk": m_hawk, "wolf": m_wolf, "bomb": m_bomb, "foe": m_foe, "friend": m_friend,
          "ride": m_ride, "frozen": m_frozen, "brokendie": m_brokendie, "mask": m_mask, "hook": m_hook, "chain": m_chain, "coin": m_coin, "anchor": m_anchor, "rainbow": m_rainbow}
UPRIGHT = {"flame", "shield", "sprig", "sun", "drop", "rock", "spikes", "star", "heart", "glass", "bell", "eye", "die", "banner", "wall", "skull", "orb", "snow", "gust", "stars",
           "target", "daze", "crack", "chevrons", "plus", "moon", "pot", "anvil", "lantern", "loaf", "cards", "boot", "chest", "tower", "sign", "hawk", "wolf", "bomb", "foe", "friend", "ride",
           "frozen", "brokendie", "mask", "coin", "anchor", "rainbow"}


# --------------------------------------------------------------------------------- the ones it is done to, or done for
def pawn(p, cx, base, h, seed, friend=False, tilt=0.0, lit=None, k=1.0):
    """One of a side as a block figure cut in half dark: shoulders, a square head, two eyes. A foe is plum with red
    eyes and stub horns; a friend is blue with a warm light in the chest."""
    st = FRIEND if friend else SHADE
    R = lambda pts: B.turn(pts, cx, base, tilt)
    w = h * 0.50
    body = [(cx - w, base + 0.02), (cx - w * 0.98, base - h * 0.30), (cx - w * 0.78, base - h * 0.46), (cx - w * 0.30, base - h * 0.52),
            (cx + w * 0.30, base - h * 0.52), (cx + w * 0.78, base - h * 0.46), (cx + w * 0.98, base - h * 0.30), (cx + w, base + 0.02)]
    m = B.mask(R(body), 0.003, seed)
    p.form(m, st, "chisel", r=0.10 * h + 0.012, lo=0.06, hi=0.74 * k, seam=3.5, under=0.45, edge=(0.012, 0.36, -0.06))
    s = h * 0.21
    hy = base - h * 0.76
    if not friend:
        for j, sx in enumerate((-1, 1)):
            p.form(B.mask(R([(cx + sx * s * 0.55, hy - s * 0.80), (cx + sx * s * 1.30, hy - s * 1.72), (cx + sx * s * 1.02, hy - s * 0.60)]), 0.001, seed + 20 + j), BONE, "chisel", r=0.012,
                   lo=0.10, hi=0.72 * k, seam=2.5)
    head = [(cx - s, hy - s * 0.88), (cx - s * 0.80, hy - s), (cx + s * 0.80, hy - s), (cx + s, hy - s * 0.88), (cx + s, hy + s * 0.84), (cx + s * 0.80, hy + s), (cx - s * 0.80, hy + s), (cx - s, hy + s * 0.84)]
    hm = B.mask(R(head), 0.002, seed + 1)
    p.form(hm, st, "chisel", r=0.06 * h + 0.010, lo=0.08, hi=0.80 * k, seam=3.5, under=0.45, edge=(0.012, 0.36, -0.06))
    for j, sx in enumerate((-1, 1)):
        e = B.turn([(cx + sx * s * 0.42, hy + s * 0.04)], cx, base, tilt)[0]
        p.glowing(B.mask(B.blob(e[0], e[1], h * 0.056, 5, 0.04, seed + 3 + j, ry=h * 0.038, rot=0.0), 0), PALE if friend else RIP, r=0.016, lo=0.66 if friend else 0.34, hi=1.0 if friend else 0.62)
        if not friend:
            p.light(B.mask(B.blob(e[0], e[1], h * 0.020, 5, 0.04, seed + 8 + j), 0), (255, 214, 150), 0.95, hot=0.8)
    if friend:
        e = B.turn([(cx, base - h * 0.24)], cx, base, tilt)[0]
        p.glowing(B.mask(B.star(e[0], e[1], h * 0.12, h * 0.05, 4), 0, seed + 6), GOLD, r=0.012, lo=0.55, hi=1.0, hot=0.7)
    return np.maximum(m, hm)


def swoop(p, a, b, lift, w, ramp, seed, head=2.4, hot=0.9):
    """An arrow that leaps from a to b, lift high: a band that swells, and a cut head."""
    n = 18
    mid, L, R = [], [], []
    for i in range(n + 1):
        t = i / n
        mid.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - lift * 4 * t * (1 - t)))
    for i in range(n + 1):
        q0, q1 = mid[max(0, i - 1)], mid[min(n, i + 1)]
        dx, dy = q1[0] - q0[0], q1[1] - q0[1]
        ln = math.hypot(dx, dy) or 1
        t = i / n
        ww = w * (0.20 + 0.80 * min(1.0, t * 1.5))
        if t > 0.86:
            break
        L.append((mid[i][0] + dy / ln * ww, mid[i][1] - dx / ln * ww))
        R.append((mid[i][0] - dy / ln * ww, mid[i][1] + dx / ln * ww))
    e, f = mid[-1], mid[-5]
    dx, dy = e[0] - f[0], e[1] - f[1]
    ln = math.hypot(dx, dy) or 1
    ux, uy = dx / ln, dy / ln
    hb = (e[0] - ux * w * 3.4, e[1] - uy * w * 3.4)
    tri = [(hb[0] - uy * w * head, hb[1] + ux * w * head), e, (hb[0] + uy * w * head, hb[1] - ux * w * head)]
    m = np.maximum(B.mask(L + R[::-1], 0.0, seed), B.mask(tri, 0.001, seed + 1))
    p.under(m, 0.4)
    p.seam(m, 3.5, tuple(int(c * 0.45) for c in ramp[0]))
    p.glowing(m, ramp, r=w * 0.9, lo=0.52, hi=1.0, bands=2, soft=0.5, hot=hot)
    return m


def pool(p, cx, cy, rx, ry, ramp, seed, tongues=5):
    """Ground that burns, freezes or glows: a cracked pool with the ramp's light in it, and tongues along its rim."""
    rim = B.mask(B.blob(cx, cy, rx * 1.10, 16, 0.06, seed, ry=ry * 1.22), 0.004, seed)
    p.form(rim, STONE if ramp in (FIRE, RIP) else EARTH, "chisel", r=0.03, lo=0.02, hi=0.52, edge=(0.014, 0.36, -0.08), seam=3.5)
    m = B.mask(B.blob(cx, cy, rx, 16, 0.08, seed + 1, ry=ry), 0.004, seed + 1)
    p.glowing(m, ramp, r=ry * 0.9, lo=0.42, hi=0.96, bands=3, soft=0.4)
    rng = np.random.default_rng(seed)
    for k in range(3):
        x0, x1 = cx + rng.uniform(-0.7, 0.1) * rx, cx + rng.uniform(0.0, 0.8) * rx
        y0 = cy + rng.uniform(-0.4, 0.4) * ry
        p.shade(B.mask([(x0, y0), (x0 + 0.03, y0 - 0.012), (x1, y0 + 0.012), (x1 - 0.03, y0 + 0.022)], 0.003, seed + 5 + k), 0.45, clip=m)
    if tongues and ramp not in (EARTH, ICE):
        for k in range(tongues):
            t = (k + 0.5) / tongues
            x = cx - rx * 0.92 + 2 * rx * 0.92 * t
            h = ry * (1.2 + 0.7 * math.sin(math.pi * t)) * (1.55, 0.85, 1.25, 0.70, 1.45)[(k + seed) % 5]
            tongue(p, (x, cy + ry * 0.30 * math.sin(math.pi * t)), (x + rng.uniform(-0.03, 0.03), cy - h), rx * 0.17, ramp, seed + 30 + 5 * k, rng.uniform(-0.02, 0.02))
    elif ramp is ICE:
        for k in range(4):
            t = (k + 0.5) / 4
            x, h = cx - rx * 0.8 + 1.6 * rx * t, ry * (1.3 + 0.8 * math.sin(math.pi * t))
            l = [(x - rx * 0.09, cy + ry * 0.3), (x, cy - h), (x + rx * 0.09, cy + ry * 0.3)]
            p.facet(B.mask(l, 0.002, seed + 30 + k), ramp, 0.95, 0.45, 20, edge=(0.010, 0.1, -0.1), seam=3.0)


def mark(p, kind, x, y, r, seed):
    """A small status flying with the thing: told by its shape as well as its colour."""
    if kind == "burn":
        tongue(p, (x, y + r), (x + r * 0.15, y - r * 1.1), r * 0.62, FIRE, seed)
    elif kind == "chill":
        for k in range(3):
            a = math.radians(60 * k + 15)
            d = (math.cos(a) * r, math.sin(a) * r)
            q = (-d[1] * 0.13, d[0] * 0.13)
            p.facet(B.mask([(x - d[0] + q[0], y - d[1] + q[1]), (x + d[0] + q[0], y + d[1] + q[1]), (x + d[0] - q[0], y + d[1] - q[1]), (x - d[0] - q[0], y - d[1] - q[1])], 0, seed + k), ICE, 0.98, 0.72, 45, seam=2.5, hot=0.5)
    elif kind == "stagger":
        for k in range(3):
            a = math.radians(120 * k - 90)
            m_star(p, At(x + r * 0.62 * math.cos(a), y + r * 0.50 * math.sin(a), r * 0.52, 18 * k, seed + 5 * k), AMBER)
    elif kind == "buffet":
        for k in range(2):
            c = (x, y + (k - 0.5) * r * 0.9)
            p.glowing(B.mask(B.arc(c[0], c[1], r * 0.62, r * 0.86, 200, 400, n=10, taper=(1.0, 0.2)), 0.001, seed + k), PALE, r=0.012, lo=0.5, hi=1.0)
    elif kind == "shield":
        m_shield(p, At(x, y, r, 0, seed), TEAL)
    elif kind == "mana":
        m_drop(p, At(x, y, r, 0, seed), MANA)
    elif kind == "crit":
        m_star(p, At(x, y, r, 0, seed), RIP)
    elif kind == "heal":
        Q.plus(p, (x, y), r, LEAF, seed)
    else:
        raise ValueError("no mark " + kind)


# ----------------------------------------------------------------------------------------- the ways: what the rule does
def draw(name, p, at, ramp, **o):
    """A motif at a place. One that stands upright keeps its feet down whatever way the thing goes."""
    if name in UPRIGHT:
        at = at.but(deg=o.pop("upright", 0.0))
    MOTIFS[name](p, at, ramp, **o)


def h_one(p, w, ramp):
    big = 0.36 if w["motif"] not in UPRIGHT else 0.38
    draw(w["motif"], p, At(0.53, 0.52, big * w["size"], w["turn"] if w["turn"] is not None else -42, w["seed"]), ramp, **w["opts"])


def h_two(p, w, ramp):
    d = w["turn"] if w["turn"] is not None else 40
    if w["motif"] in UPRIGHT:
        draw(w["motif"], p, At(0.27, 0.40, 0.205, 0, w["seed"] + 100), ramp, **w["opts"])
        draw(w["motif"], p, At(0.67, 0.58, 0.300, 0, w["seed"]), ramp, **w["opts"])
        return
    draw(w["motif"], p, At(0.42, 0.72, 0.225, d, w["seed"] + 100), ramp, **w["opts"])
    draw(w["motif"], p, At(0.66, 0.50, 0.300, d, w["seed"]), ramp, **w["opts"])


def h_three(p, w, ramp):
    d = w["turn"] if w["turn"] is not None else 40
    for k, (x, y, r) in enumerate([(0.30, 0.76, 0.17), (0.78, 0.34, 0.20), (0.60, 0.62, 0.27)] if w["motif"] not in UPRIGHT else [(0.24, 0.46, 0.18), (0.78, 0.46, 0.18), (0.51, 0.58, 0.30)]):
        draw(w["motif"], p, At(x, y, r, d if w["motif"] not in UPRIGHT else 0, w["seed"] + 100 * k), ramp, **w["opts"])


def feet_light(p, xs, y, ramp, seed):
    """What the thing leaves at each one's feet: fire in tongues, ice in shards, anything else a burst."""
    for k, x in enumerate(xs):
        if ramp in (FIRE, RIP):
            for j, dx in enumerate((-0.085, 0.085, 0.0)):
                tongue(p, (x + dx, y), (x + dx * 1.2, y - (0.30 if dx == 0 else 0.19)), 0.052 if dx else 0.066, ramp, seed + 20 * k + 4 * j, 0.008 * (j - 1))
        elif ramp is ICE:
            for j, dx in enumerate((-0.09, 0.09, 0.0)):
                p.facet(B.mask([(x + dx - 0.035, y), (x + dx * 1.3, y - (0.27 if dx == 0 else 0.17)), (x + dx + 0.035, y)], 0.002, seed + 20 * k + j), ramp, 0.96, 0.44, 25, edge=(0.010, 0.1, -0.1), seam=3.0)
        else:
            burst(p, (x, y - 0.03), 0.11, ramp, seed + 20 * k, k=7, rot=0.3 * k)


def h_rank(p, w, ramp):
    """Three of a side in a row, the thing coming down on the middle one and reaching them all."""
    fr = w["side"] == "friend"
    xs = (0.18, 0.50, 0.82)
    for k, x in enumerate((0.18, 0.82, 0.50)):
        pawn(p, x, 1.02, 0.44 if x != 0.50 else 0.48, w["seed"] + 200 + 30 * k, friend=fr)
    if fr:
        for k, x in enumerate(xs):                          # a mend, a cover: a band of light down to each
            p.glowing(B.mask([(0.50 + (x - 0.50) * 0.24 - 0.012, 0.36), (0.50 + (x - 0.50) * 0.24 + 0.012, 0.36), (x + 0.030, 0.60), (x - 0.030, 0.60)], 0.002, w["seed"] + 300 + k), ramp, r=0.014, lo=0.45, hi=0.92, hot=0.5)
        draw(w["motif"], p, At(0.50, 0.27, 0.215 * w["size"], 90, w["seed"]), ramp, **w["opts"])
    else:
        feet_light(p, xs, 0.99, ramp, w["seed"] + 300)
        draw(w["motif"], p, At(0.56, 0.32, 0.235 * w["size"], w["turn"] if w["turn"] is not None else 62, w["seed"]), ramp, **w["opts"])


def h_line(p, w, ramp):
    """One thing through all of them: two or three foes one behind another, a white tear where it passed."""
    n = w["n"] or 2
    seats = [(0.76, 0.98, 0.42), (0.40, 1.04, 0.62)] if n == 2 else [(0.84, 0.95, 0.36), (0.60, 0.99, 0.48), (0.30, 1.05, 0.62)]
    for k, (x, b, h) in enumerate(seats):
        pawn(p, x, b, h, w["seed"] + 200 + 30 * k, k=0.80 + 0.10 * k)
    y0, y1 = (0.70, 0.60) if n == 2 else (0.72, 0.60)
    a = math.degrees(math.atan2(y1 - y0, 1.0))
    yy = lambda x: y0 + (y1 - y0) * x
    p.behind(B.blur(B.mask([(-0.1, yy(-0.1) - 0.05), (1.0, yy(1.0) - 0.02), (1.0, yy(1.0) + 0.02), (-0.1, yy(-0.1) + 0.05)], 0), 10), ramp[4], 0.45)
    if ramp in (PALE, VIOLET):
        for k, (x0, x1, dy) in enumerate([(0.10, 0.52, -0.105), (0.40, 0.90, 0.085)]):
            MOTIFS["bolt"](p, At((x0 + x1) / 2, yy((x0 + x1) / 2) + dy, (x1 - x0) / 2, a + (5 if k else -7), w["seed"] + 340 + 20 * k), ramp)
    draw(w["motif"], p, At(0.52, yy(0.52), 0.40 * w["size"], a, w["seed"]), ramp, **w["opts"])
    for k, (x, b, h) in enumerate(seats):
        q = B.mask(B.star(x + 0.01, yy(x), 0.095 - 0.012 * k, 0.020, 4, rot=0.785), 0.0, w["seed"] + 300 + k)
        p.glowing(q, PALE if ramp is not FIRE else AMBER, r=0.02, lo=0.6, hi=1.0, hot=1.0)


def h_jump(p, w, ramp):
    """It leaps from one to the next: both wear it, and an arrow goes over."""
    fr = w["side"] == "friend"
    pawn(p, 0.24, 1.03, 0.52, w["seed"] + 200, friend=fr)
    pawn(p, 0.78, 1.03, 0.52, w["seed"] + 230, friend=fr)
    m = w["motif"] if w["motif"] in UPRIGHT else ("flame" if ramp is FIRE else "star")
    draw(m, p, At(0.25, 0.50, 0.185, 0, w["seed"] + 5), ramp, **w["opts"])
    draw(m, p, At(0.79, 0.53, 0.140, 0, w["seed"] + 55), ramp, **w["opts"])
    swoop(p, (0.28, 0.27), (0.80, 0.33), 0.17, 0.030, AMBER if ramp is FIRE else ramp, w["seed"] + 90)


def h_ground(p, w, ramp):
    """It stays on the ground: the thing comes down into a pool of itself."""
    pool(p, 0.50, 0.85, 0.44, 0.105, ramp, w["seed"] + 200)
    draw(w["motif"], p, At(0.57, 0.42, 0.33 * w["size"], w["turn"] if w["turn"] is not None else 58, w["seed"]), ramp, **w["opts"])


def h_waits(p, w, ramp):
    """It waits, or it lasts: a sandglass with the thing's own light for sand, and the thing small above its shoulder."""
    MOTIFS["glass"](p, At(0.47, 0.52, 0.40, w["turn"] if w["turn"] is not None else 8, w["seed"]), ramp)
    if w["motif"] != "glass":
        draw(w["motif"], p, At(0.79, 0.74, 0.20, 40, w["seed"] + 60), ramp, **w["opts"])


def h_shield(p, w, ramp):
    """It guards: a shield in front, and the thing on it or behind it."""
    if w["motif"] == "shield":
        MOTIFS["shield"](p, At(0.50, 0.50, 0.42 * w["size"], w["turn"] if w["turn"] is not None else -6, w["seed"]), ramp, **w["opts"])
        return
    draw(w["motif"], p, At(0.62, 0.36, 0.34, w["turn"] if w["turn"] is not None else -42, w["seed"] + 60), ramp, **w["opts"])
    MOTIFS["shield"](p, At(0.42, 0.62, 0.33, -8, w["seed"]), ramp if ramp is not STEEL else TEAL)


def h_pull(p, w, ramp):
    """It draws things in: three arms winding to its middle, broad where they start, and something carried on each."""
    c = (0.50, 0.51)

    def spiral(a0, turns, r0, r1, w0, w1, seed, lo, hi, hot):
        n, L, R = 26, [], []
        for i in range(n + 1):
            t = i / n
            a = math.radians(a0 + 360 * turns * t)
            r = r0 + (r1 - r0) * t ** 0.80
            ww = (w0 + (w1 - w0) * t) * (min(1.0, t * 5) ** 0.6)
            L.append((c[0] + (r + ww) * math.cos(a), c[1] + (r + ww) * math.sin(a)))
            R.append((c[0] + (r - ww) * math.cos(a), c[1] + (r - ww) * math.sin(a)))
        m = B.mask(L + R[::-1], 0.002, seed)
        p.glowing(m, ramp, r=0.040, lo=lo, hi=hi, bands=3, soft=0.5, hot=hot, seam=3.0)
        return m
    for k in range(3):
        spiral(120 * k + 10, 0.62, 0.47, 0.15, 0.052, 0.016, w["seed"] + 200 + k, 0.16, 0.66, 0.3)
    for k in range(3):
        m = spiral(120 * k + 66, 0.55, 0.40, 0.12, 0.030, 0.010, w["seed"] + 210 + k, 0.44, 1.0, 0.8)
    for k in range(3):
        a = math.radians(120 * k + 34)
        r = 0.405
        at = At(c[0] + r * math.cos(a), c[1] + r * math.sin(a), 0.078, math.degrees(a) + 200, w["seed"] + 30 * k)
        if w["motif"] in ("orb", "die", "eye", "sun"):
            p.form(B.mask(B.blob(at.x, at.y, 0.036, 6, 0.16, at.seed), 0), EARTH, "chisel", r=0.014, lo=0.10, hi=0.90, edge=(0.008, 0.3, -0.1), seam=2.5)
        else:
            draw(w["motif"], p, at, ramp, **w["opts"])
    dark = B.mask(B.blob(c[0], c[1], 0.175, 16, 0.02, w["seed"] + 240), 0.0, w["seed"] + 240)
    p.lay(B.blur(dark, 7) * 0.80, np.zeros((N, N, 3), np.float32) + np.asarray(ramp[0], np.float32) / 255.0)
    draw(w["motif"], p, At(c[0], c[1], 0.195 * w["size"], 0, w["seed"]), ramp, **w["opts"])


def h_push(p, w, ramp):
    """It throws them back: the blow at the left, its wave going right, the ones it meets leaning off their feet."""
    c = (0.02, 0.66)
    wave = PALE if ramp is STEEL else ramp
    for k, (r0, r1, lo, hi) in enumerate([(0.86, 0.90, 0.30, 0.62), (0.66, 0.725, 0.36, 0.80)]):
        p.glowing(B.mask(B.arc(c[0], c[1], r0, r1, -44, 24, n=14, taper=(1.0, 1.0), bulge=0.3), 0.003, w["seed"] + 260 + k), wave, r=0.03, lo=lo, hi=hi, bands=2, soft=0.5, hot=0.5)
    pawn(p, 0.84, 0.90, 0.36, w["seed"] + 230, tilt=34, k=0.90)
    pawn(p, 0.62, 1.00, 0.44, w["seed"] + 200, tilt=24)
    m = B.mask(B.arc(c[0], c[1], 0.44, 0.535, -46, 30, n=14, taper=(1.0, 1.0), bulge=0.35), 0.003, w["seed"] + 270)
    p.under(m, 0.4)
    p.glowing(m, wave, r=0.045, lo=0.44, hi=1.0, bands=3, soft=0.5, hot=0.9, seam=3.0)
    chips(p, [(0.47, 0.90, 0.028), (0.38, 0.97, 0.032), (0.58, 0.36, 0.024), (0.80, 0.36, 0.018), (0.93, 0.52, 0.020)], EARTH, w["seed"] + 280)
    draw(w["motif"], p, At(0.27, 0.42, 0.30 * w["size"], w["turn"] if w["turn"] is not None else 48, w["seed"]), ramp, **w["opts"])


def h_again(p, w, ramp):
    """It comes round again: the thing inside a turning arrow."""
    c = (0.50, 0.51)
    m = B.mask(B.arc(c[0], c[1], 0.375, 0.435, -50, 232, n=26, taper=(0.75, 0.0)), 0.002, w["seed"] + 200)
    a = math.radians(238)
    tip = (c[0] + 0.405 * math.cos(math.radians(262)), c[1] + 0.405 * math.sin(math.radians(262)))
    b0, b1 = (c[0] + 0.315 * math.cos(a), c[1] + 0.315 * math.sin(a)), (c[0] + 0.495 * math.cos(a), c[1] + 0.495 * math.sin(a))
    m = np.maximum(m, B.mask([b0, tip, b1], 0.001, w["seed"] + 201))
    p.glowing(m, AMBER if ramp is not GOLD else PALE, r=0.03, lo=0.45, hi=1.0, bands=2, soft=0.5, seam=3.0)
    draw(w["motif"], p, At(c[0], c[1], 0.25 * w["size"], w["turn"] if w["turn"] is not None else -42, w["seed"]), ramp, **w["opts"])


def h_grow(p, w, ramp):
    """It is more of itself: the thing large, three chevrons rising beside it."""
    draw(w["motif"], p, At(0.44, 0.52, 0.36 * w["size"], w["turn"] if w["turn"] is not None else -42, w["seed"]), ramp, **w["opts"])
    for k, y in enumerate((0.80, 0.62, 0.44)):
        s = 0.105 - 0.012 * k
        m = B.mask([(0.84 - s, y), (0.84, y - s * 0.95), (0.84 + s, y), (0.84 + s, y + s * 0.62), (0.84, y - s * 0.30), (0.84 - s, y + s * 0.62)], 0.001, w["seed"] + 200 + k)
        p.under(m, 0.4)
        p.glowing(m, AMBER, r=0.022, lo=0.50 + 0.12 * k, hi=0.86 + 0.07 * k, bands=2, seam=3.0)


def h_rain(p, w, ramp):
    """Many of them come down together."""
    for k, (x, y, r) in enumerate([(0.20, 0.42, 0.125), (0.42, 0.26, 0.13), (0.84, 0.30, 0.13), (0.64, 0.46, 0.155), (0.38, 0.68, 0.175), (0.78, 0.72, 0.185)][-(w["n"] or 6):]):
        draw(w["motif"], p, At(x, y, r, w["turn"] if w["turn"] is not None else 68, w["seed"] + 37 * k), ramp, **w["opts"])


def h_cross(p, w, ramp):
    """Two of them crossed: a blow twice over, or one against the other."""
    for k, (x, y, d) in enumerate([(0.52, 0.50, 180 + 45), (0.48, 0.50, -45)]):
        draw(w["motif"], p, At(x, y, 0.40 * w["size"], d if w["motif"] not in UPRIGHT else 0, w["seed"] + 60 * k), ramp, **w["opts"])
    q = B.mask(B.star(0.50, 0.50, 0.17, 0.034, 4, rot=0.0), 0.0, w["seed"] + 300)
    p.glowing(q, AMBER if ramp is not FIRE else PALE, r=0.02, lo=0.6, hi=1.0, hot=1.0)


HOW = {"one": h_one, "cross": h_cross, "two": h_two, "three": h_three, "rank": h_rank, "line": h_line, "jump": h_jump, "ground": h_ground, "waits": h_waits, "shield": h_shield,
       "pull": h_pull, "push": h_push, "again": h_again, "grow": h_grow, "rain": h_rain}
FOCUS = {"rank": (0.5, 0.42), "line": (0.62, 0.52), "jump": (0.5, 0.40), "ground": (0.5, 0.66), "push": (0.34, 0.60)}
FIELDS = ("key", "name", "kind", "cls", "of", "motif", "ramp", "how", "ground", "side", "mark", "turn", "size", "seed", "n", "opts", "with")


def row(d):
    """One row, its defaults filled in; a word it does not know stops it here, with what it could have been."""
    bad = [k for k in d if k not in FIELDS]
    if bad:
        raise ValueError("%s: no such field: %s (there are %s)" % (d.get("key"), ", ".join(bad), ", ".join(FIELDS)))
    for f, table in (("motif", MOTIFS), ("ramp", RAMPS), ("how", HOW)):
        if d.get(f) not in table:
            raise ValueError("%s: %s \"%s\" is none of: %s" % (d.get("key"), f, d.get(f), ", ".join(sorted(table))))
    if not d["key"].isalnum():
        raise ValueError("a key is letters and digits: " + d["key"])
    if d.get("kind", "card") not in ("card", "form", "power"):
        raise ValueError(d["key"] + ": kind is card, form or power")
    w = dict(ground=None, side="foe", mark=None, turn=None, size=1.0, seed=int(hashlib.sha1(d["key"].encode()).hexdigest()[:6], 16) % 900, n=None, opts={}, kind="card", of=None)
    w["with"] = []
    w.update(d)
    return w


def picture(d):
    """The painting of one row, N px square."""
    w = row(d)
    ramp, g, edge, glow = RAMPS[w["ramp"]]
    if w["ground"]:
        _r, g, edge, _glow = RAMPS[w["ground"]]
    kind = "slab" if w["how"] in ("one", "two", "three", "rain") and w["motif"] not in UPRIGHT else "burst"
    streak = (w["turn"] if w["turn"] is not None else 42, 0.28) if w["how"] in ("one", "two", "three", "rain") and w["motif"] not in UPRIGHT else (0, 0.24) if w["how"] in ("line", "push") else None
    p = B.Paint(B.slab(g[0], g[1], seed=2 + w["seed"] % 40, focus=FOCUS.get(w["how"], (0.52, 0.50)), cells=8, kind=kind, reach=0.78, streak=streak,
                       rays=8 if kind == "burst" and w["how"] not in ("line", "push", "ground") else 0), seed=w["seed"])
    HOW[w["how"]](p, w, ramp)
    for k, (m, r, x, y, sz, deg) in enumerate(w["with"] if w["how"] != "own" else ()):
        draw(m, p, At(x, y, sz, deg, w["seed"] + 420 + 20 * k), RAMPS[r][0])
    if w["mark"] and w["how"] != "own":
        mark(p, w["mark"], 0.86, 0.22, 0.095, w["seed"] + 400)
    rng = np.random.default_rng(w["seed"] + 7)
    motes = [(float(rng.uniform(0.06, 0.94)), float(rng.uniform(0.06, 0.80)), float(rng.uniform(0.009, 0.017))) for _ in range(9)]
    dots(p, [m for m in motes if p.a[int(m[1] * N), int(m[0] * N)] < 0.05][:5], ramp if ramp not in (EARTH, STEEL) else AMBER, w["seed"] + 500)
    return p.finish(edge=0.022, edge_col=edge, glow=(glow, 30, 0.42), bloom=0.44, tex=0.04)


def rows(which="pictures"):
    return json.load(open(ROWS))[which]


def plain(d):
    """A row that says only what it is (a status, a thing of the camp's): its motif alone, a little larger."""
    e = dict(d, how=d.get("how", "one"), size=d.get("size", 1.18))
    e.pop("word", None)
    return e


def status(d, size):
    """A status' icon: its motif large on its ground, cut to a small tile with a dark edge. Read by its shape first."""
    im = painted(plain(d), size * 4)
    import thin5
    m = thin5.mask(im.size, thin5.steps(0, 0, im.width - 1, im.height - 1, size * 4 // 7))
    k = max(4, size * 4 // 18)
    inner = thin5.mask(im.size, thin5.steps(k, k, im.width - 1 - k, im.height - 1 - k, size * 4 // 7))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste((6, 8, 14, 255), (0, 0), m)
    out.paste(im, (0, 0), inner)
    return out.resize((size, size), Image.LANCZOS)


_CODE = None


def own(p, w, ramp):
    """A picture of its own (own6.py): what it does, painted by hand."""
    import own6
    own6.OWN[w["key"]](p, w["seed"])


HOW["own"] = own


def code_for(d):
    """What a row's paint depends on: code_of its motif, and its own painter's text where it has one."""
    if d.get("how") != "own":
        return code_of(d["motif"])
    import own6
    return code_of(d["motif"]) + own6.code(d["key"])


def code_of(motif):
    """What a picture's paint depends on: the brushes, this file but its motifs, and the motifs it can hold."""
    global _CODE
    src = open(os.path.join(HERE, "forms5.py")).read()
    if _CODE is None:
        h = hashlib.sha1()
        for f in ("brush3.py", "paint3.py", "paint4.py"):
            h.update(open(os.path.join(HERE, f), "rb").read())
        a, b = src.index("def m_flame"), src.index("def rows(")
        rest = src[:a] + src[a:b][src[a:b].index("\nMOTIFS = "):]
        h.update(re.sub(r'(?s)""".*?"""|#[^\n]*|\nMOTIFS = .*?}\n|\nUPRIGHT = .*?}\n', "", rest).encode())
        _CODE = h.hexdigest()
    mine = "".join(re.search(r"(?s)\ndef m_%s\(.*?(?=\n\n\n)" % m, src).group(0) for m in sorted({motif, "flame", "star", "shield"}))
    return _CODE + mine


def painted(d, size=N):
    """A row's painting at a size. Kept in a cache outside the repository by the row and the code that paints it, so that a
    new row, or a motif bettered, paints only what it touches."""
    look = {k: v for k, v in d.items() if k not in ("name", "text", "cls", "of", "kind")}
    name = hashlib.sha1((code_for(d) + json.dumps(look, sort_keys=True)).encode()).hexdigest()[:20]
    path = os.path.join(CACHE, name + ".png")
    if os.path.exists(path):
        im = Image.open(path).convert("RGBA")
    else:
        im = picture(d)
        os.makedirs(CACHE, exist_ok=True)
        im.save(path)
    return im if size == N else im.resize((size, size), Image.LANCZOS)


def sheet(ds, out, cols=4, big=256):
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 15)
    cw, ch = big + 12, big + 78 + 34
    im = Image.new("RGB", (cols * cw + 12, ((len(ds) + cols - 1) // cols) * ch + 12), (26, 28, 38))
    dr = ImageDraw.Draw(im)
    for i, d in enumerate(ds):
        x, y = 12 + (i % cols) * cw, 12 + (i // cols) * ch
        a = painted(d)
        im.paste(a.resize((big, big), Image.LANCZOS).convert("RGB"), (x, y))
        im.paste(a.resize((72, 72), Image.LANCZOS).convert("RGB"), (x, y + big + 6))
        im.paste(a.resize((40, 40), Image.LANCZOS).convert("RGB"), (x + 80, y + big + 38))
        dr.text((x + 80, y + big + 8), d.get("name") or d["key"], font=f, fill=(240, 234, 214))
        dr.text((x + 128, y + big + 50), "%s, %s, %s" % (d["motif"], d["ramp"], d["how"]), font=f, fill=(150, 156, 172))
    im.save(out)
    print("wrote", out, len(ds))


if __name__ == "__main__":
    args = sys.argv[1:]
    out = "/home/claude/render/out/p3/forms.png"
    if "--out" in args:
        k = args.index("--out")
        out = args[k + 1]
        del args[k:k + 2]
    if args in (["statuses"], ["things"]):
        ds = rows(args[0])
        im = Image.new("RGB", (8 * 150 + 10, ((len(ds) + 7) // 8) * 130 + 10), (60, 88, 66))
        dr = ImageDraw.Draw(im)
        for i, d in enumerate(ds):
            x, y = 10 + (i % 8) * 150, 10 + (i // 8) * 130
            a, b = status(d, 84), status(d, 37)                 # large to look at, and as 28 units stand on a 1440 px screen
            im.paste(a, (x, y), a)
            im.paste(b, (x + 92, y + 24), b)
            dr.text((x, y + 90), d["key"], fill=(255, 255, 255))
        im.save(out)
    elif args[:1] == ["motifs"]:
        natural = {"flame": "fire", "ball": "fire", "lance": "ice", "orb": "arcane", "bolt": "storm", "arrow": "green", "sprig": "nature", "sun": "light", "drop": "mana",
                   "rock": "earth", "spikes": "ice", "star": "gold", "heart": "blood", "glass": "fire", "bell": "gold", "eye": "gold", "die": "arcane", "claw": "blood",
                   "banner": "blood", "wall": "teal", "skull": "venom", "shield": "teal", "cut": "storm", "fist": "steel", "moon": "mana", "pot": "fire", "anvil": "gold", "lantern": "gold", "loaf": "gold",
                   "cards": "arcane", "boot": "nature", "chest": "gold", "tower": "gold", "sign": "nature", "snow": "ice", "gust": "storm", "plus": "nature", "hawk": "fire", "wolf": "fire",
                   "bomb": "fire", "foe": "blood", "friend": "teal", "ride": "earth", "frozen": "ice", "brokendie": "arcane", "mask": "blood", "hook": "green", "coin": "gold", "anchor": "teal"}
        sheet([dict(key="M" + m, name=m, motif=m, ramp=natural.get(m, "steel"), how="one") for m in MOTIFS if not args[1:] or m in args[1:]], out, cols=6, big=200)
    elif args == ["hows"]:
        sheet([dict(key="H" + h, name=h, motif="ball" if h not in ("shield", "pull") else "shield" if h == "shield" else "orb", ramp="fire" if h != "pull" else "arcane", how=h) for h in HOW], out, cols=5, big=220)
    else:
        all_ = rows()
        sheet([d for d in all_ if not args or d["key"] in args], out)
