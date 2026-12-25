"""The evolutions, looked at once more (Dec 24, 2026; the art pass, lane z1): all 92 were seen side by side as a fight shows them, and the
weakest were given one strong picture of their own each, told by its shape before its colour. Then the three that fall from the sky, which
were still flat drawings, and the lines between two bodies, which were strings of beads.

    falls      a boulder with a crust that breaks and a burning wake, what it leaves lying in its crater; a column of light that opens on
               the ground; lightning that forks, is there and gone in turn, and leaves its mark
    flies      what an evolution throws in place of its spell's own bolt (SHOTS)
    worn       what sits on a body for as long as an evolution holds (WORN: worn4.export writes them with the others)
    guests     what stands beside a side, or over it (GUESTS)
    lands      what opens where it strikes, a whole life in one clip (PROPS: prop3.export writes them with the others)
    lines      a few long pieces laid end to end in place of beads (LINES; rpg/forms.json links, "fits")

All of it is made with the marks' own rig (marks6.Mark: On, Loop and Off as functions of a share of the time; Play: one clip told frame by
frame) and by _ART.md's rules: what has a body is blocks painted at 64 texels to a block, what is light is a drawing with a dark rim.
Which evolution shows what is tools/forms_rpg.py's.

python3 last6.py look <names>          each in its moments as large as a fight shows it, on a stand-in of ours (PROP3_OUT/last_<n>.png); ground=snow block=110
python3 last6.py export                the pack's files (worn3.py export writes them with the others)
"""
import json
import math
import os
import sys

import numpy as np

import blocky as B
import hawk5 as H
import marks6 as M
import prop3 as P
import worn3 as W
from blocky import q_axis, q_mul
from marks6 import BLOOD, BRASS, COAL, ICE, IRON, LEAFS, ROCK, SOIL, VANE, Box, Mark, Play, coal, glint, line, lump, lying, matter, pics, spire, still, thrown, tongue
from worn3 import BEAST, LEAN, LIE, PERSON, PX, TAU

import fx_draw as D

UNDER = W.UNDER
QI = B.QI
CORNER = q_mul(q_axis("x", 35.26), q_axis("z", 45))                          # a block stood on a corner
BASALT = ["#08060b", "#150e17", "#251a26", "#3a2a35", "#574048", "#83655f", "#c49c82"]                # a crust out of the sky: black with a plum shadow
VIOLET = ["#160a2c", "#331a5c", "#5b2f97", "#8a52cc", "#b98aec", "#e3c8fd", "#ffffff"]
OAK = ["#22121a", "#4b2a24", "#7c4b2c", "#b07a3e", "#dcae66", "#f7deac", "#fffaf0"]
STEEL = ["#171a2c", "#2e3450", "#525c7c", "#8290ad", "#b9c5d9", "#e6edf6", "#ffffff"]
CLOTH = ["#2a0610", "#5a0c1c", "#961628", "#cc2c34", "#ee5a48", "#ffa282", "#ffe2cc"]
BONE = ["#2b1c2c", "#5d4450", "#977a74", "#cdb193", "#eedfbd", "#fdf8e6", "#ffffff"]
FRONTS = ("front", "left", "right", "top")
ROUND = ("front", "back", "left", "right", "top", "bottom")
rnd = D.rnd


# ------------------------------------------------------------------------------------------------ rigs
class _Long:
    """Blocks that may be drawn out (Box.stretch): one paint serves every length of them."""

    def blocks(self, parts, *a, **how):
        p = super().blocks(parts, *a, **how)
        for name, b in zip(p.parts, parts):
            if getattr(b, "stretch", None):
                next(n for n in self.lift.walk() if n.name == name).shape.stretch = b.stretch
        return p


class Own(_Long, Mark):
    """What is worn, or stands as a guest: On, Loop (or one for each count) and Off."""


class Live(_Long, Play):
    """What opens where it strikes: one clip, its whole life."""


class Fly(_Long, Mark):
    """What flies: one loop, its clip Fly. +Z is the way it flies."""

    def __init__(self, name, loop=40, wide=256):
        super().__init__(name, loop=loop, wide=wide)

    def build(self):
        atlas, many = self.finish()
        clips = {"Fly": self.clip("Loop")}
        self.lift.pivot = (0, -UNDER, 0)
        return B.to_json([self.root]), atlas, clips, many


class Line(_Long, Mark):
    """A stretch of a line between two bodies, laid end to end with the next: long says how long it is, texels; +Z is the way it goes."""

    def __init__(self, name, long, loop=60, wide=256):
        super().__init__(name, loop=loop, wide=wide)
        self.reach = long

    def build(self):
        atlas, many = self.finish()
        clips = {"Loop": self.clip("Loop")}
        self.lift.pivot = (0, -UNDER, 0)
        return B.to_json([self.root]), atlas, clips, many


def along(way, roll=0.0):
    """The turn that lays a thing's own height (+Y) along a way, rolled about it."""
    d = np.array(way, float)
    d = d / (np.linalg.norm(d) or 1.0)
    y = np.array((0.0, 1.0, 0.0))
    c, w = np.cross(y, d), 1 + float(y @ d)
    q = (0.0, 1.0, 0.0, 0.0) if w < 1e-6 else B.q_norm((w, c[0], c[1], c[2]))
    return q_mul(q, q_axis("y", roll))


def ahead(way, roll=0.0):
    """The turn that lays a thing's own +Z along a way."""
    d = np.array(way, float)
    d = d / (np.linalg.norm(d) or 1.0)
    return q_mul(q_mul(q_axis("y", math.degrees(math.atan2(d[0], d[2]))), q_axis("x", -math.degrees(math.asin(max(-1.0, min(1.0, d[1])))))), q_axis("z", roll))


def turned(q, v):
    return B.q_to_mat(q)[:3, :3] @ np.array(v, float)


def ease(a, b, f):
    k = min(1.0, max(0.0, (f - a) / float(max(1e-9, b - a))))
    return k * k * (3 - 2 * k)


def lit(size, ramp, seed=1, base=0.6, **how):
    """A block that is light itself: no side of it in shadow, its edges a tone deeper than its middle."""
    return matter(size, ramp, seed, base=base, sides=how.pop("sides", 0.35), rise=how.pop("rise", 0.0), planes=how.pop("planes", None), rim=how.pop("rim", -0.10), grain=how.pop("grain", 0.02), **how)


def mote(ramp, e=5, base=0.52):
    return Box((0, 0, 0), (e, e, e), matter((e, e, e), ramp, 44, base=base, rise=0, planes=None, rim=0.14))


def rising(x, z, born, end, speed=1.2, sway=4.0, low=10):
    """A mote's life: it appears, rises swaying, and is gone."""
    def play(f):
        there = born <= f < end
        return (x + sway * math.sin(f / 9.0 + x), low + speed * max(0, f - born), z), q_mul(q_axis("y", 5 * f), q_axis("x", 45)), max(0.02, min(1, (f - born + 1) / 4.0, (end - f) / 12.0)), there
    return play


def standing(k, high, x, z, over=0.0):
    """Where a drawing so many pixels high has its middle when its foot is on the ground at x, z, leaning over by so many degrees."""
    a = math.radians(over)
    return (x - math.sin(a) * high * k / 2, high * k / 2 * math.cos(math.radians(P.TILT)) * math.cos(a) + 1, z)


# ================================================================================================ 1. what falls from the sky
def _ball(many, far, salt=0.0):
    """Places all over a ball, even: directions."""
    out = []
    for i in range(many):
        y = 1 - 2 * (i + 0.5) / many
        a = TAU * (i * 0.61803 + salt)
        s = math.sqrt(max(0.0, 1 - y * y))
        out.append(np.array((s * math.cos(a), y, s * math.sin(a))) * far)
    return out


def _crust(many, far, size, seed=3, hot=True, salt=0.0):
    """Slabs of black crust that lie over a ball, light in the gaps between them and in their cracks."""
    parts = []
    for i, way in enumerate(_ball(many, far, salt)):
        w, h, t = size[0] * rnd(i, seed + 40, 0.80, 1.18), size[1] * rnd(i, seed + 41, 0.80, 1.18), size[2] * rnd(i, seed + 42, 0.8, 1.35)
        s = tuple(max(3, int(round(v))) for v in (w, t, h))
        glow = (D.HOT, 9.0, 0.050, 0.28, 0.80) if hot and i % 2 else None
        parts.append(Box(way, s, matter(s, BASALT, seed + i % 6, base=0.34, planes=(8.0, 0.11), rise=0.10, rim=0.30, grain=0.05, glow=glow, sides=0.8), along(way, 40 * i), False, True, ROUND if i % 2 else FRONTS))
    return parts


def meteor():
    """A boulder out of the sky, as large as a man is tall: a crust of black slabs over a molten heart, the light between them, and behind it a wake of fire as long as three men."""
    r = Fly("Shot_Rock", loop=36, wide=512)
    hot = lambda s, seed, base: lit(s, D.HOT, seed, base, planes=(11.0, 0.10), rim=-0.16)
    heart = [Box((0, 0, 0), (50, 48, 52), hot((50, 48, 52), 3, 0.62), q_axis("y", 20), False, True, ROUND), Box((0, 0, 0), (46, 50, 46), hot((46, 50, 46), 4, 0.58), q_mul(q_axis("x", 45), q_axis("y", 30)), False, True, ROUND)]
    roll = lambda t: q_axis("z", 360 * t)
    r.blocks(heart, still(0, 0, 0), turn=roll, size=lambda t: 1 + 0.03 * math.sin(TAU * 4 * t))
    r.blocks(_crust(16, 31, (29, 27, 11)), still(0, 0, 0), turn=roll)
    # the air burns before it: a cap of white and yellow, and everything streams back from there
    back = q_axis("z", 90)
    long_ = [tongue(D.HOT, 40, 88, salt=2, frames=5), tongue(D.HOT, 40, 88, salt=6, frames=5, parts=((0.0, 1.0, 0.36), (-0.26, 0.76, 0.28), (0.24, 0.58, 0.30)))]
    for i, (roll_, far, lift, k, wide) in enumerate(((0, 24, 0, 2.6, 1.0), (90, 24, 0, 2.6, 1.0), (45, 20, 22, 2.0, 1.0), (-45, 20, 22, 2.0, 1.0), (135, 20, 22, 2.0, 1.0), (-135, 20, 22, 2.0, 1.0))):
        # a drawing whose foot is at the boulder's shoulders and whose tip is behind it, turned about the way it flies
        q = q_mul(q_axis("z", roll_), q_axis("x", -90))
        side = turned(q_axis("z", roll_), (0, 0, 0))
        off = turned(q_axis("z", roll_ + 90), (lift, 0, 0))
        r.flat(long_[i % 2], lambda t, off=off, far=far, k=k: (off[0] + side[0], off[1], far - 88 * k / 2.0), k=k, rest=q, both=True, beats=9, frame=lambda b, i=i: b + 2 * i, size=lambda t, i=i: (1 + 0.05 * math.sin(TAU * (2 * t + i / 6.0)), 1 + 0.06 * math.sin(TAU * (3 * t + i / 5.0)), 1))
    cap = _cap()
    r.flat(cap, still(0, 0, 32), k=2.2, rest=q_axis("y", -90), both=True, beats=9)
    r.flat(cap, still(0, 0, 32), k=2.2, rest=q_mul(q_axis("z", 90), q_axis("y", -90)), both=True, beats=9, frame=lambda b: b + 1)
    # crusts that have come off it tumble after it
    for i in range(4):
        s = (14 - 2 * (i % 2), 9, 12)
        a = TAU * i / 4 + 0.6
        g = lambda t, i=i: (t + 0.25 * i) % 1.0
        r.blocks([coal(s, 2 + i, BASALT)], lambda t, a=a, g=g: ((26 + 26 * g(t)) * math.cos(a), (26 + 26 * g(t)) * math.sin(a), -20 - 170 * g(t)), turn=lambda t, i=i: q_mul(q_axis("x", 360 * (2 * t + 0.3 * i)), q_axis("y", 360 * t)),
                 size=lambda t, g=g: max(0.02, min(1.0, 6 * g(t)) * (1 - g(t) ** 3)))
    return r


def _cap(frames=3):
    """The air that burns before a falling thing: a bow of white, yellow and orange, open behind. Its right is the way it flies."""
    out = []
    for f in range(frames):
        d = D.Ink(34, 44)
        u, v = d.X - 2, d.Y - 22
        r_ = np.hypot(u * 0.95, v) + 0.9 * np.sin(np.arctan2(v, u) * 9 + 2.1 * f)
        for rr, level in ((21.0, 1), (19.4, 2), (17.0, 3)):
            d.lay((r_ < rr) & (r_ > 13.5 + 0.16 * np.abs(v)) & (u > -2 + 0.12 * np.abs(v)), level)
        d.lay((r_ < 18.4) & (r_ > 15.0 + 0.12 * np.abs(v)) & (u > 3), 4)
        d.lay((r_ < 17.6) & (r_ > 15.6 + 0.10 * np.abs(v)) & (u > 9), 5)
        out.append(pics(d, D.HOT))
    return out


def _wall_of_flame(r, places, k0, low, end, ramp=D.HOT, salt=1):
    """Tongues of fire that shoot up where they stand and die down. places: x, z, how large, how far it leans, when it is born."""
    fires = [tongue(ramp, 40, 60, salt=salt), tongue(ramp, 40, 60, salt=salt + 3, parts=((0.10, 1.0, 0.38), (-0.24, 0.80, 0.28)))]
    for i, (x, z, k, over, born) in enumerate(places):
        k *= k0
        high = line((born, 0), (born + 5, 1.22), (born + 10, 1.0), (born + 20, 0.90), (born + 36, low), (end - 14, low * 0.8), (end, 0))
        wide = line((born, 0.5), (born + 4, 1.15), (born + 10, 1.0), (born + 36, 0.66), (end, 0.2))
        bow = line((born, 0.3), (born + 8, 1.15), (born + 20, 1), (born + 36, 0.4))

        def play(f, x=x, z=z, k=k, over=over, high=high, wide=wide, bow=bow, born=born):
            a = over * bow(f)
            return standing(k * high(f), 60, x, z, a), q_mul(q_axis("z", a), LEAN), (wide(f), high(f), 1), f >= born and high(f) > 0.03
        r.flat(fires[i % 2], play, k=k, draw=lambda f, i=i: f // 4 + 2 * i)


def _ring(ramp, r_=38, thick=8, salt=4, levels=(2, 3, 4)):
    """A ring that runs out along the ground, seen from above, its edge ragged."""
    w = 2 * r_ + 4
    d = D.Ink(w, w)
    rr = np.hypot(d.X - w / 2.0, d.Y - w / 2.0) * (1 + 0.10 * (D.noise(d.X, d.Y, 7.0, salt) - 0.5))
    for i, level in enumerate(levels):
        d.lay((rr < r_ - 0.5 * i * thick / 4.0) & (rr > r_ - thick * (1 - 0.24 * i)), level)
    d.contour(0, 0)
    return pics(d, ramp)


def meteor_falls():
    """What a meteor strikes as: the ground opens under it in a ring of fire, its crust bursts and flies, a crown of flame shoots up and dies down on earth that goes on glowing."""
    r = Live("Meteor_Falls", 126, 512)
    r.flat(M.scorch(104, 80, 5, BASALT), lying((0, 1.3, 4), line((0, 0.2), (4, 1.12), (9, 1), (104, 1), (124, 0))), k=2.3, rest=LIE, draw=lambda f: 0 if f < 84 else 1)
    r.flat(_ring(D.HOT, 40, 9), lambda f: ((0, 2.4, 0), None, line((0, 0.3), (6, 1.5), (20, 2.7))(f), f < 20), k=1.3, rest=LIE, both=True)
    r.flat(_ring(D.DUST, 40, 12, 8), lambda f: ((0, 7, 0), None, line((3, 0.6), (12, 1.8), (30, 3.0))(f), 3 <= f < 30), k=1.2, rest=LIE, both=True)
    _wall_of_flame(r, [(-46, -4, 1.9, 34, 0), (48, -6, 1.9, -34, 1), (-24, -26, 2.5, 16, 0), (26, -24, 2.5, -15, 1), (0, -8, 3.2, 0, 0), (-30, 30, 1.6, 26, 2), (32, 32, 1.5, -26, 3)], 1.0, 0.30, 112)
    for i in range(16):
        s = [(30, 11, 26), (22, 10, 20), (16, 13, 15), (26, 9, 17)][i % 4]
        a = TAU * (i + rnd(i, 111, -0.3, 0.3)) / 16
        far = rnd(i, 112, 1.9, 4.4)
        part = Box((0, 0, 0), s, matter(s, BASALT, 3 + i % 4, base=0.36, planes=(8.0, 0.11), rim=0.30, grain=0.05, glow=(D.HOT, 8.0, 0.06, 0.30, 0.80) if i % 2 else None), None, False, True, FRONTS)
        r.blocks([part], thrown((14 * math.cos(a), 16, 10 * math.sin(a)), (far * math.cos(a), far * 0.8 * math.sin(a) + 0.2), rnd(i, 113, 4.8, 9.0), 1 + i % 3, 96 + i, (420, 90, 300), s[1] / 2.0))
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        r.blocks([Box((0, 0, 0), (8, 8, 8), lit((8, 8, 8), D.HOT, 40, 0.62))], thrown((8 * math.cos(a), 24, 8 * math.sin(a)), (2.4 * math.cos(a), 1.8 * math.sin(a)), rnd(i, 118, 7.0, 10.0), 2, 88 + 3 * i, (300, 200, 100), 4, 0.34))
    smoke = M.dust(["#0d0a0c", "#1f1a1c", "#393133", "#57494a", "#7a6764", "#a38c84", "#cbb5a8"], 64, 48, 7, 9, tones=(3, 2, 4), rim=0, many=12)
    for i, (x, z, k, born) in enumerate(((-30, -14, 2.5, 18), (28, -10, 2.7, 24))):
        r.flat(smoke, lambda f, x=x, z=z, k=k, born=born: ((x, 52 + 1.2 * max(0, f - born), z), None, line((born, 0.6), (born + 16, 1.05), (born + 60, 1.25))(f), born <= f < born + 60), k=k, draw=lambda f, born=born: int(np.interp(f, (born, born + 60), (0, 6.99))))
    r.flat(M.flash(D.HOT, 26, 13), lambda f: ((0, 34, 30), None, line((0, 0.7), (3, 2.0), (8, 0.3))(f), f < 8), k=2.4)
    return r


def fallen_star(body=None):
    """What a meteor leaves: the boulder lies in its crater, sunk to its waist and cracked open, glowing, small flames on it and smoke over it, for as long as the ground burns."""
    r = Own("Guest_Fallen_Star", loop=120, on=32, off=30, wide=512)
    tilt = q_mul(q_axis("z", -14), q_axis("x", 10))
    hot = lambda s, seed, base: lit(s, D.HOT, seed, base, planes=(11.0, 0.10), rim=-0.16)
    heart = [Box((0, 0, 0), (50, 48, 52), hot((50, 48, 52), 3, 0.56), q_axis("y", 20), False, True, FRONTS), Box((0, 2, 0), (44, 50, 44), hot((44, 50, 44), 4, 0.60), q_mul(q_axis("x", 45), q_axis("y", 30)), False, True, FRONTS)]
    r.blocks(heart, still(0, 13, 0), turn=lambda t: tilt, size=lambda t: 1 + 0.025 * math.sin(TAU * 2 * t), rises=0.3, pop=1.12, off=lambda k: ((0, 13 - 46 * k, 0), tilt, 1 - 0.5 * k, k < 1))
    top = [b for b in _crust(18, 32, (30, 27, 12)) if b.at[1] > -16]
    r.blocks(top, still(0, 13, 0), turn=lambda t: tilt, rises=0.36, pop=1.45, off=lambda k: ((0, 13 - 46 * k, 0), tilt, 1 - 0.2 * k, k < 1))
    for i, (x, z, s, a) in enumerate(((-44, 16, (30, 16, 24), 20), (42, 22, (26, 14, 22), -30), (-30, -30, (26, 18, 22), 50), (36, -26, (30, 15, 24), 10), (4, 42, (28, 13, 20), 80))):
        q = q_mul(q_axis("y", a), q_axis("z", 24 * (-1 if x > 0 else 1)))
        r.blocks([Box((0, 0, 0), s, matter(s, BASALT, 3 + i, base=0.36, planes=(8.0, 0.11), rim=0.30, grain=0.05, glow=(D.HOT, 8.0, 0.05, 0.28, 0.76) if i % 2 else None), None, False, True, FRONTS)], still(x, 4, z), turn=lambda t, q=q: q, rises=0.4, comes=(-x * 0.8, 30, -z * 0.8), goes=(0, -26, 0))
    fires = [tongue(D.HOT, 34, 48, salt=2), tongue(D.HOT, 34, 48, salt=7, parts=((0.08, 1.0, 0.38), (-0.24, 0.72, 0.28)))]
    for i, (x, y, z, k) in enumerate(((-6, 43, -6, 0.95), (-44, 6, 20, 0.72), (43, 6, 26, 0.80))):
        r.flat(fires[i % 2], lambda t, x=x, y=y, z=z, k=k: (x, y + 48 * k / 2 * 0.80, z), k=k, beats=22, frame=lambda b, i=i: b + 2 * i, late=0.2 + 0.05 * i, pop=1.9)
    for i in range(4):                                                                      # sparks go up from it
        g = lambda t, i=i: (t + 0.25 * i) % 1.0
        r.blocks([mote(D.HOT, 5, 0.60)], lambda t, g=g, i=i: (-18 + 12 * i + 9 * math.sin(TAU * (g(t) + 0.3 * i)), 40 + 84 * g(t), 10 - 6 * i), turn=lambda t, i=i: q_mul(q_axis("y", 360 * t + 40 * i), CORNER), size=lambda t, g=g: max(0.02, math.sin(math.pi * g(t)) ** 0.7), late=0.3)
    return r


def _streaks(ramp, lo, hi, salt=3, cell=2.6, frames=1):
    """The paint of a shaft of light: strands side by side that run along it, each its own tone, a deep edge; toward its top it comes apart."""
    def paint(face, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        strand = D._hash(np.floor((j + 3) / cell), len(face), salt)
        run = D.noise(j * 1.7 + 40, i * 0.10 + 11 * (frame or 0) + 60, 3.0, salt + 2)
        edge = np.minimum(j, w - 1 - j) / max(1.0, w / 2.0)
        t = lo + (hi - lo) * np.clip(0.25 + 0.55 * strand + 0.55 * edge + 0.45 * (run - 0.5), 0, 1)
        t = np.where(edge * w / 2.0 < 1, lo - 0.10, t)
        rgb = M.tones(ramp, np.round(t * 14) / 14)
        top = 1 - i / float(h)                                                     # 1 at its top
        gone = (D._hash(np.floor(j / cell), np.floor(i / 5.0), salt + 5) < np.clip((top - 0.62) / 0.40, 0, 1)) if face not in ("top", "bottom") else np.zeros((h, w), bool)
        return np.dstack([rgb, np.where(gone, 0.0, 255.0)]).round().astype(np.uint8)
    return paint


def _sunwheel(ramp=D.LIGHT, r_=36, rays=16):
    """A sun as it lies on the ground: a disc, a ring round it, long and short rays by turns."""
    w = 2 * r_ + 4
    c = w / 2.0
    d = D.Ink(w, w)
    rr, q = np.hypot(d.X - c, d.Y - c), d.turn(c, c)
    k = np.floor(q * rays + 0.5)
    off = np.abs(q * rays - k) * 2
    far = np.where(k % 2 == 0, r_ - 1, r_ * 0.76)
    ray = (rr > r_ * 0.44) & (rr < far) & (off < 0.86 * (1 - (rr - r_ * 0.44) / np.maximum(1, far - r_ * 0.44)) + 0.05)
    d.lay(ray, 3)
    d.lay(ray & ((q * rays - k) < 0), 4)
    ring = (rr < r_ * 0.44) & (rr > r_ * 0.35)
    d.lay(ring, 2)
    d.lay(ring & (rr > r_ * 0.38), 4)
    d.lay(rr < r_ * 0.31, 4)
    d.lay(rr < r_ * 0.24, 5)
    d.contour(0, 0)
    return pics(d, ramp)


def sun_falls():
    """What the sun strikes as: a thread of light, then a column of it as wide as a man that stands on the ground; there a sun opens, petals of gold turn over round it, rays fan out, motes go up; it thins and is gone."""
    r = Live("Sun_Falls", 96, 256)
    out = line((2, 0.05), (9, 1.14), (14, 1), (74, 1), (92, 0))
    r.flat(_sunwheel(), lambda f: ((0, 1.6, 4), q_mul(q_axis("y", 0.9 * f), LIE), (out(f), out(f), 1), out(f) > 0.03), k=2.7, rest=LIE, both=True)
    shaft = {}
    # one white heart behind whoever stands there, and strands of gold all round him: he is in the light, and still seen
    round_ = [(0, -30, 26, 0, 80, 1.0)] + [(50 * math.cos(q), 40 * math.sin(q) + 4, w, born, end, high) for q, w, born, end, high in ((0.5, 13, 3, 70, 0.94), (1.25, 9, 6, 58, 0.86), (2.0, 11, 4, 64, 0.90), (2.75, 13, 5, 74, 0.98),
                                                                                                                                      (3.7, 15, 2, 72, 1.0), (4.6, 17, 3, 76, 0.96), (5.6, 15, 4, 66, 0.92))]
    for i, (x, z, w, born, end, high) in enumerate(round_):
        size = (w, 186, w)
        key = w if i else 0
        paint = shaft.setdefault(key, _streaks(D.LIGHT, 0.26 if key else 0.50, 0.64 if key else 0.90, 3 + key, cell=2.0 if key < 12 else 2.8))
        wide = line((born, 0.12), (born + 4, 0.35), (born + 8, 1.22), (born + 14, 1.0), (end - 22, 0.92), (end, 0.04))
        tall = 2.3 * high

        def play(f, x=x, z=z, wide=wide, tall=tall, born=born, end=end):
            down = line((born, 340), (born + 4, 0))(f)                                      # it comes down as a thread before it widens
            open_ = line((born, 0.2), (born + 12, 1.12), (born + 18, 1), (end, 0.8))(f)
            return (x * open_, 93 * tall + down, z * open_), q_axis("y", 0.5 * f + 40 * x), (wide(f), tall, wide(f)), born <= f < end
        r.blocks([Box((0, 0, 0), size, paint, None, False, True, ("front", "left", "right", "back"))], play)
    gold = matter((15, 30, 5), BRASS, 4, base=0.42, rise=0.40, planes=(7.0, 0.05), rim=0.30, grain=0.02)
    tip = matter((11, 11, 5), BRASS, 6, base=0.66, rise=0.1, planes=None, rim=0.24)
    for i in range(8):
        a = 45.0 * i + 12
        tilt = line((4, 2), (13, 78), (20, 64), (66, 66), (84, 6))
        big = line((4, 0.05), (11, 1.15), (17, 1), (70, 1), (86, 0.05))
        r.blocks([Box((0, 15, 0), (15, 30, 5), gold), Box((0, 31, 0), (11, 11, 5), tip, q_axis("z", 45))], lambda f, a=a, tilt=tilt, big=big: ((52 * math.sin(math.radians(a)), 1, 48 * math.cos(math.radians(a)) + 4), q_mul(q_axis("y", a), q_axis("x", tilt(f))), big(f), 4 <= f < 86))
    ray = _streaks(D.LIGHT, 0.30, 0.66, 9)
    for i in range(6):                                                                      # rays that fan out from its foot
        a, over = 60.0 * i + 25, (34, 48, 40)[i % 3]
        long_ = line((8, 0.05), (18, 1.0 + 0.2 * (i % 2)), (34, 1.15), (52, 0.4), (60, 0.05))
        q = q_mul(q_axis("y", a), q_axis("x", over))
        way = turned(q, (0, 1, 0))
        r.blocks([Box((0, 0, 0), (7, 96, 4), ray, None, False, True, ("front", "back", "left", "right"))], lambda f, q=q, way=way, long_=long_: (tuple(way * (46 + 48 * long_(f)) + (0, 2, 0)), q, (1, long_(f), 1), 8 <= f < 60))
    for i in range(10):
        r.blocks([mote(D.LIGHT, 7 - i % 3)], rising(rnd(i, 81, -44, 44), rnd(i, 82, -26, 34), 12 + 4 * i, 62 + 3 * i, 1.4))
    return r


def _bolt(points, w0, w1, long_=64, wide=16):
    """Lightning as blocks end to end: white down its middle, its edges deep. One paint for all of it, drawn out as far as each goes."""
    parts, n = [], len(points) - 1
    for i in range(n):
        p0, p1 = np.array(points[i], float), np.array(points[i + 1], float)
        d = p1 - p0
        far = float(np.linalg.norm(d))
        w = w0 + (w1 - w0) * (i + 0.5) / n
        b = Box((p0 + p1) / 2, (wide, long_, wide), _bolt_paint, along(d, 30 * i), False, True, ("front", "left", "right", "back"))
        b.stretch = (w / wide, (far + w * 0.7) / long_, w / wide)
        parts.append(b)
    return parts


def _bolt_paint(face, w, h, frame=None):
    j = np.abs(np.arange(w) + 0.5 - w / 2.0) / (w / 2.0)
    t = np.broadcast_to(np.where(j < 0.42, 1.0, np.where(j < 0.72, 0.72, 0.30)), (h, w)) - 0.06 * D._hash(np.arange(h)[:, None] // 3, 1, 3)
    return np.dstack([M.tones(D.STORM, t), np.full((h, w), 255.0)]).round().astype(np.uint8)


BOLTS = ((((-34, 420, -26), (14, 338, -14), (-30, 262, -4), (22, 196, 2), (-16, 128, 6), (15, 64, 4), (0, 0, 0)), (((-30, 262, -4), (-74, 214, 8), (-66, 160, 14), (-104, 112, 20)), ((22, 196, 2), (62, 150, -6), (58, 104, -2)), ((-16, 128, 6), (-46, 82, 18), (-42, 44, 24)))),
         (((26, 420, -20), (-22, 344, -10), (18, 276, 0), (-26, 206, 4), (18, 140, 2), (-12, 72, 6), (0, 0, 0)), (((18, 276, 0), (66, 226, 4), (60, 172, 10), (96, 128, 14)), ((-26, 206, 4), (-68, 158, 2), (-62, 108, 8)), ((18, 140, 2), (50, 92, 16), (46, 52, 22)))))


def sky_bolt():
    """What lightning strikes as: a bolt out of the clouds, forked three times, that is there and gone and there another way; copper splinters jump, and where it struck the ground goes on crackling."""
    r = Live("Sky_Bolt", 78, 256)
    r.flat(M.scorch(80, 58, 7, ["#0c0a10", "#1b1820", "#302a36", "#4c4450", "#70666f", "#a0949a", "#d2c8c8"], D.STORM), lying((0, 1.3, 2), line((0, 0.3), (3, 1.15), (7, 1), (62, 1), (76, 0))), k=1.7, rest=LIE, draw=lambda f: 0 if f < 46 or f % 9 < 4 else 1)
    r.flat(_ring(D.STORM, 38, 6, 5, (2, 4, 5)), lambda f: ((0, 2.6, 0), None, line((0, 0.2), (5, 1.1), (14, 2.0))(f), f < 14), k=1.3, rest=LIE, both=True)
    for v, (trunk, forks) in enumerate(BOLTS):
        parts = _bolt(trunk, 19, 13)
        for k in forks:
            parts += _bolt(k, 10, 5)
        on = ((0, 5, 1.0), (10, 15, 1.0), (24, 29, 1.0)) if v == 0 else ((6, 9, 1.0), (17, 22, 1.0), (32, 35, 1.0))

        def play(f, on=on, v=v):
            now = next((k for a, b, k in on if a <= f < b), 0)
            return (0, 240, 0), q_axis("y", 14 * v), (1, 1, 1), now > 0
        r.blocks(parts, play)
        r.lift.children[-1].pivot = (0, -240, 0)                                    # (it is taller than a prop waits deep: at rest it lies deeper)
    r.flat(M.flash(D.STORM, 24, 11), lambda f: ((0, 24, 24), q_mul(LEAN, q_axis("z", 9 * f)), line((0, 0.6), (2, 1.9), (7, 1.2), (12, 0.2))(f), f < 12 and f not in (5, 6)), k=2.1)
    arcs = M.crackle(D.STORM, 34, 26)
    for i, (x, z, k, a, b) in enumerate(((-26, 18, 1.6, 6, 58), (28, 14, 1.5, 10, 52), (-6, 30, 1.3, 14, 64), (12, -22, 1.6, 8, 46))):
        r.flat(arcs, lambda f, x=x, z=z, k=k, a=a, b=b, i=i: ((x, 13 * k + 4, z), q_mul(LEAN, q_axis("z", 40 * i)), 1.0, a <= f < b and (f + 3 * i) % 11 < 6), k=k, draw=lambda f, i=i: f // 3 + 2 * i)
    copper = ["#2e120a", "#6a2c14", "#a84e22", "#d97c3a", "#f4b06a", "#ffe2b4", "#ffffff"]
    for i in range(7):
        s = (17 - i % 3 * 3, 5, 5)
        a = TAU * (i + 0.3) / 7
        r.blocks([Box((0, 0, 0), s, matter(s, copper, 3 + i % 3, base=0.50, rim=0.36))], thrown((8 * math.cos(a), 12, 8 * math.sin(a)), (rnd(i, 121, 1.8, 3.6) * math.cos(a), rnd(i, 121, 1.6, 3.0) * math.sin(a)), rnd(i, 122, 4.4, 7.4), 1 + i % 2, 56 + 2 * i, (500, 200, 380), 3))
    return r


# ================================================================================================ 2. lines
def _shell(ramp, tones_, holes, long, frames=3, twist=0.0, salt=5):
    """The skin of a beam: streaks of it that run along, with nothing between them (a texel is whole or absent). holes: the share that is not
    there; twist: how far the streaks wind round it, texels across for each along."""
    lo, hi = tones_

    def paint(face, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        a, u, wide = (i, j, w) if h > w else (j, i, h)                          # a: along it, u: across
        if face in ("left", "right"):
            a = a if face == "left" else (max(w, h) - 1 - a)
        q = (a + (frame or 0) * long / float(frames)) % long                    # it runs one length a round
        band = {"top": 0, "left": 1, "bottom": 2, "right": 3}.get(face, 0) * wide
        s = (u + band + round(twist * long / (4.0 * wide)) * 4.0 * wide * q / float(long)) % (4.0 * wide)
        w_ = q / float(long)
        one = lambda x: D.noise(x * 0.16 + 60, s * 0.62 + 20, 2.0, salt)
        n = (1 - w_) * one(q) + w_ * one(q - long)                              # it closes on itself, and on the next one's
        n = 0.5 + (n - 0.5) / np.sqrt((1 - w_) ** 2 + w_ ** 2) * 0.92 + 0.10 * (D._hash(np.floor(q / 7.0), np.floor(s / 2.0), salt) - 0.5)
        there = n > holes
        t = lo + (hi - lo) * np.clip((n - holes) / max(0.05, 0.80 - holes), 0, 1)
        return np.dstack([M.tones(ramp, np.round(t * 10) / 10), np.where(there, 255.0, 0.0)]).round().astype(np.uint8)
    return paint


SIDES4 = ("top", "bottom", "left", "right")


def _beam(r, ramp, core, shell, tones_, holes, twist=0.0, frames=3, stretch=2.0, core_tone=0.92, turns=0, salt=5):
    """A white core and a skin of light that runs along it."""
    L = r.reach
    r.blocks([Box((0, 0, 0), (core, core, L + 2), lit((core, core, L + 2), ramp, 3, core_tone, rim=-0.20), None, False, True, SIDES4)], still(0, 0, 0), size=lambda t: (1 + 0.10 * math.sin(TAU * 3 * t), 1 + 0.10 * math.sin(TAU * 3 * t), 1))
    n = "R%d" % (r.n + 1)
    half = int(round(L / stretch))
    s = B.Shape("box", (shell, shell, half), stretch=(1, 1, stretch), painter=_shell(ramp, tones_, holes, half, frames, twist, salt), shading="fullbright", faces=list(SIDES4), frames=frames, transparent=True)
    node = B.Node(n, shape=s)
    r.lift.add(node)
    r.n += 1
    p = M.Piece(n, [n], frames, dict(at=still(0, 0, 0), beats=frames * 3, turn=(lambda t: q_axis("z", 360 * turns * t)) if turns else None, frame=lambda b: b))
    p.two, p.rest = [], QI
    r.pieces.append(p)
    return p


def void_line(body=None):
    """A stretch of a beam of the Void: a white core in a torn violet skin that runs along it, a collar of dark blocks sliding down it to whoever it strikes."""
    r = Line("Line_Void", 128, loop=36)
    _beam(r, D.VOID, 9, 25, (0.26, 0.72), 0.52)
    s = (9, 9, 9)
    for i in range(2):                                                             # (two, not three: four of these lines hang at once in the Great Stare)
        a = 180.0 * i
        far = lambda t, a=a: (17 * math.cos(math.radians(a + 240 * t)), 17 * math.sin(math.radians(a + 240 * t)), -60 + 120 * ((t + i / 2.0) % 1.0))
        r.blocks([Box((0, 0, 0), s, matter(s, D.VOID, 3 + i, base=0.36, rim=0.40, planes=None))], far, turn=lambda t, i=i: q_mul(q_axis("z", 300 * t + 40 * i), CORNER), size=lambda t, i=i: max(0.02, min(1.0, 5 * ((t + i / 2.0) % 1.0), 5 * (1 - (t + i / 2.0) % 1.0))))
    return r


def gaze_line(body=None):
    """A stretch of an Eye's stare: violet darts, each with a pale heart, that go one after the other to whoever it looks at."""
    r = Line("Line_Gaze", 100, loop=40)
    for i in range(2):
        g = lambda t, i=i: (t + 0.5 * i) % 1.0
        parts = [Box((0, 0, 4), (5, 5, 30), lit((5, 5, 30), D.VOID, 3, 0.80, rim=-0.14)), Box((0, 0, -5), (12, 12, 22), matter((12, 12, 22), D.VOID, 4, base=0.36, rim=0.24, planes=(6.0, 0.08)), q_axis("z", 45))]
        r.blocks(parts, lambda t, g=g: (0, 0, -50 + 100 * g(t)), size=lambda t, g=g: max(0.02, min(1.0, 7 * g(t), 7 * (1 - g(t)))))
    return r


def thread_line(body=None):
    """A stretch of a cord of light: two strands wound about one another, a bead of light that runs along them."""
    r = Line("Line_Thread", 80, loop=48)
    _beam(r, D.LIGHT, 4, 12, (0.24, 0.62), 0.42, twist=1.3, frames=3, stretch=2.0, core_tone=0.72)
    r.blocks([Box((0, 0, 0), (11, 11, 11), lit((11, 11, 11), D.LIGHT, 5, 0.82), CORNER)], lambda t: (0, 0, -40 + 80 * t), size=lambda t: max(0.02, min(1.0, 6 * t, 6 * (1 - t))))
    return r


def red_line(body=None):
    """A stretch of a red thread: life drawn out of one and into another, in a cord as thick as a finger, drops of it running along."""
    r = Line("Line_Red_Thread", 84, loop=40)
    _beam(r, BLOOD, 5, 12, (0.28, 0.62), 0.38, twist=1.2, frames=3, stretch=2.0, core_tone=0.56)
    for i in range(2):
        g = lambda t, i=i: (t + 0.5 * i) % 1.0
        s = (13 - 3 * i,) * 2 + (17 - 3 * i,)
        r.blocks([Box((0, 0, 0), s, matter(s, BLOOD, 4 + i, base=0.52, rise=0.24, rim=0.34, planes=None))], lambda t, g=g: (0, 0, -42 + 84 * g(t)), size=lambda t, g=g: max(0.02, min(1.0, 6 * g(t), 6 * (1 - g(t)))))
    return r


def _link_cut(face, w, h):
    """A link of a chain: its middle is not there."""
    i, j = np.mgrid[0:h, 0:w]
    x, y = np.minimum(j, w - 1 - j), np.minimum(i, h - 1 - i)
    if face in ("top", "bottom") or w > 12 and h > 12:
        return ((x > 5) & (y > 5)) | ((x + y) < 3)
    return np.zeros((h, w), bool)


def chain_line(body=None):
    """A stretch of a golden chain: links as large as a hand, each through the next, and a light that runs from one to the other."""
    r = Line("Line_Chain", 72, loop=60)
    flat_, up = (22, 6, 34), (6, 22, 34)
    paint = lambda s, seed: matter(s, BRASS, seed, base=0.33, rise=0.16, planes=(7.0, 0.05), rim=0.32, grain=0.02, cut=_link_cut)
    parts = [Box((0, 0, -24), flat_, paint(flat_, 3), None, False, True, ROUND), Box((0, 0, 0), up, paint(up, 4), None, False, True, ROUND), Box((0, 0, 24), flat_, paint(flat_, 3), None, False, True, ROUND)]
    r.blocks(parts, still(0, 0, 0), turn=lambda t: q_axis("z", 24 + 7 * math.sin(TAU * t)))
    r.blocks([Box((0, 0, 0), (9, 9, 9), lit((9, 9, 9), D.LIGHT, 5, 0.86), CORNER)], lambda t: (0, 0, -36 + 72 * t), size=lambda t: max(0.02, 1.25 * min(1.0, 6 * t, 6 * (1 - t))))
    return r


def _twist(ramp, seed, pitch=13.0, lay=1.0, base=0.44):
    """Strands wound round one another, as they lie on each side of a rope."""
    def paint(face, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        a, u, wide = (i, j, w) if h > w else (j, i, h)
        s = ((a + lay * u * (1 if face in ("top", "left") else -1)) / pitch) % 1.0
        t = base + 0.20 * np.sin(math.pi * s) - 0.30 * (s < 0.12) + {"top": 0.16, "left": 0.06, "right": -0.12, "bottom": -0.22}.get(face, 0.0) + 0.05 * (D._hash(np.floor(a / 2.0), np.floor(u / 2.0), seed) - 0.5)
        t = t - 0.10 * (np.abs(u + 0.5 - wide / 2.0) > wide / 2.0 - 1)
        return np.dstack([M.tones(ramp, np.round(t * 14) / 14), np.full((h, w), 255.0)]).round().astype(np.uint8)
    return paint


def rope_line(body=None):
    """A stretch of tarred rope as thick as a wrist, its strands wound tight, that hums as it is hauled."""
    r = Line("Line_Rope", 84, loop=30)
    s, k = (11, 11, 88), (15, 15, 9)
    r.blocks([Box((0, 0, 0), s, _twist(D.WOOD, 4), None, False, False, SIDES4), Box((0, 0, 30), k, matter(k, D.WOOD, 5, base=0.30, rim=0.28), q_axis("z", 45), False, False)], lambda t: (0.9 * math.sin(TAU * 3 * t), 1.2 * math.sin(TAU * 3 * t), 0))
    return r


def _veil(w=104, h=26, salt=3):
    """What hangs from a spider's thread: a torn web, its strands from knot to knot."""
    d = D.Ink(w, h)
    top = lambda x: 1.0 + 2.0 * np.sin(math.pi * x / w)
    for i in range(9):
        x = 4 + (w - 8) * i / 8.0
        deep = h * (0.35 + 0.60 * rnd(i, salt)) if 0 < i < 8 else 5
        d.lay(d.stroke(x, 0, x + rnd(i, salt + 1, -5, 5), deep, 0.9, 0.5), 3)
    for k in (0.30, 0.62):
        for i in range(8):
            x0, x1 = 4 + (w - 8) * i / 8.0, 4 + (w - 8) * (i + 1) / 8.0
            y = h * k * (0.7 + 0.5 * rnd(i, salt + 3))
            m = d.stroke(x0, y, (x0 + x1) / 2, y + 4, 0.7) | d.stroke((x0 + x1) / 2, y + 4, x1, h * k * (0.7 + 0.5 * rnd(i + 1, salt + 3)), 0.7)
            d.lay(m & (D._hash(i, int(10 * k), salt + 7) > 0.22), 3)
    d.contour(0, 0)
    return pics(d, D.SILK)


def silk_line(body=None):
    """A stretch of a spider's thread: silk twisted as thick as a finger, torn web hanging from it, a drop that slides."""
    r = Line("Line_Silk", 104, loop=80)
    s = (5, 5, 106)
    r.blocks([Box((0, 0, 0), s, _twist(D.SILK, 4, 9.0, 1.2, 0.44), None, False, True, SIDES4)], still(0, 0, 0))
    r.flat(_veil(), lambda t: (0, -13, 0), k=1.0, rest=q_axis("y", 90), both=True, turn=lambda t: q_mul(q_axis("z", 9 * math.sin(TAU * t)), q_axis("y", 90)))
    e = (9, 11, 9)
    r.blocks([Box((0, 0, 0), e, matter(e, D.SILK, 6, base=0.56, rise=0.2, rim=0.2, planes=None))], lambda t: (0, -5, -46 + 92 * (0.5 - 0.5 * math.cos(TAU * t))))
    return r


def root_line(body=None):
    """A stretch of living root: two strands wound about one another, leaves on it, and a green light that runs along it to whoever it feeds."""
    r = Line("Line_Root", 88, loop=60)
    bark = ["#1b1014", "#3a231d", "#5f3d28", "#8a6038", "#b88b54", "#dfbd84", "#fbeccb"]
    a, b = (13, 13, 92), (9, 9, 92)
    r.blocks([Box((-3, -2, 0), a, _twist(bark, 4, 22.0, 0.9, 0.42), q_axis("z", 20), False, False, SIDES4), Box((6, 5, 0), b, _twist(LEAFS, 5, 18.0, -1.0, 0.44), q_mul(q_axis("y", 3), q_axis("z", 50)), False, False, SIDES4)], still(0, 0, 0))
    leaf = (13, 3, 18)
    for i, (x, y, z, up) in enumerate(((9, 9, -20, 34), (-10, 6, 16, 28))):
        q = q_mul(q_axis("y", 60 if i else -50), q_axis("x", -up))
        r.blocks([Box((0, 0, 9), leaf, matter(leaf, LEAFS, 4 + i, base=0.56, rise=0, planes=(6.0, 0.10), rim=0.24, cut=M.leaf_cut), None, False, False, ("top", "bottom"))], still(x, y, z), turn=lambda t, q=q, i=i: q_mul(q, q_axis("x", 8 * math.sin(TAU * (t + 0.3 * i)))))
    r.blocks([Box((0, 0, 0), (17, 17, 15), lit((17, 17, 15), D.MOSS, 5, 0.52), q_axis("z", 45))], lambda t: (1, 1, -40 + 80 * ((2 * t) % 1.0)), size=lambda t: max(0.02, min(1.0, 5 * ((2 * t) % 1.0), 5 * (1 - (2 * t) % 1.0))))
    return r


def tongue_line(body=None):
    """A stretch of a great wet tongue: rose above, a groove down its middle, dark below, a wet light along its back, spit that drips."""
    r = Line("Line_Tongue", 88, loop=60)
    pink = ["#3a0a1e", "#741a36", "#b03a52", "#dc6474", "#f59a9c", "#ffd0ca", "#ffffff"]
    s = (26, 11, 92)

    def paint(face, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        a, u, wide = (i, j, w) if h > w else (j, i, h)
        c = np.abs(u + 0.5 - wide / 2.0) / (wide / 2.0)
        t = {"top": 0.62, "left": 0.46, "right": 0.34, "bottom": 0.18}.get(face, 0.4) - 0.16 * c ** 2 + 0.06 * (D._hash(np.floor(a / 3.0), np.floor(u / 3.0), 5) - 0.5)
        if face == "top":
            t = t - 0.22 * (c < 0.10) + 0.26 * ((np.abs(c - 0.5) < 0.12) & (u < wide / 2.0) & (D.noise(a * 1.0, u * 0.0 + 4, 9.0, 3) > 0.42))
        return np.dstack([M.tones(pink, np.round(t * 14) / 14), np.full((h, w), 255.0)]).round().astype(np.uint8)
    r.blocks([Box((0, 0, 0), s, paint, None, False, False, SIDES4)], still(0, 0, 0), turn=lambda t: q_axis("z", 7 * math.sin(TAU * 2 * t)), size=lambda t: (1 + 0.05 * math.sin(TAU * 2 * t), 1, 1))
    e = (7, 13, 7)
    r.blocks([Box((0, 0, 0), e, matter(e, pink, 6, base=0.78, rise=0.2, rim=0.1, planes=None))], lambda t: (6, -10 - 40 * max(0.0, 2 * t - 1) ** 2, -14), size=lambda t: max(0.02, min(1.0, 2.4 * t, 8 * (1 - t))))
    return r


LINES = {"thread": thread_line, "red thread": red_line, "chain": chain_line, "rope": rope_line, "silk": silk_line, "gaze": gaze_line, "void": void_line, "root": root_line, "tongue": tongue_line}
SHOTS = {"rock": meteor}
GUESTS = {"fallen star": fallen_star}
WORN = {}
PROPS = {"Meteor_Falls": meteor_falls, "Sun_Falls": sun_falls, "Sky_Bolt": sky_bolt}


# ================================================================================================ 3. what an evolution puts on a body
def carried(middle, q):
    """What hangs together: places and turns of its pieces round one middle that moves (middle(t)) and one turn (q(t))."""
    def piece(local, own=QI):
        local = np.array(local, float)
        return dict(at=lambda t: tuple(np.array(middle(t), float) + turned(q(t), local)), turn=lambda t: q_mul(q(t), own))
    return piece


def _frame_cut(edge=2, glint=True):
    """Glass: its edges and a streak of light over it; between them nothing."""
    def cut(face, w, h):
        i, j = np.mgrid[0:h, 0:w]
        rim = (np.minimum(j, w - 1 - j) < edge) | (np.minimum(i, h - 1 - i) < edge)
        streak = glint & (np.abs((j - 0.24 * w) + 0.5 * (i - 0.4 * h)) < 1.6) & (i > 0.16 * h) & (i < 0.72 * h) if glint else np.zeros((h, w), bool)
        return ~(rim | streak) if face not in ("top", "bottom") else np.zeros((h, w), bool)
    return cut


_GLASS, _GLASS2 = _frame_cut(), _frame_cut(1, False)
RED_SAND = ["#2a0610", "#6a0e1c", "#b01c28", "#ee3a34", "#ff8450", "#ffd48c", "#fff6dc"]


def hourglass(body=None):
    """Not yet: a great hourglass hangs over whoever it keeps, brass and pale glass; it is empty at first; every blow that was put off lies in it as a layer of red sand, up to six. When its time is out it tips and bursts."""
    r = Own("Hourglass", loop=120, on=33, off=24, steps=7)
    y0 = 78
    mid = lambda t: (0, y0 + 2.0 * math.sin(TAU * t), 0)
    q = lambda t: q_mul(q_axis("x", -14), q_axis("z", 5 * math.sin(TAU * t)))
    hang = carried(mid, q)
    metal = lambda s, seed, base=0.27: matter(s, BRASS, seed, base=base, rise=0.18, planes=(7.0, 0.08), rim=0.30, grain=0.04)
    glass = lambda s, cut: matter(s, ["#1c4660", "#2f7a96", "#58b0c4", "#92dce0", "#c8f4f0", "#f2fffb", "#ffffff"], 5, base=0.42, planes=None, rim=0.2, grain=0.02, cut=cut)
    parts = []
    for s_ in (-1, 1):
        parts += [Box((0, s_ * 37, 0), (50, 7, 34), metal((50, 7, 34), 3)), Box((0, s_ * 43, 0), (38, 6, 26), metal((38, 6, 26), 4, 0.22)),
                  Box((0, s_ * 20, 0), (32, 26, 22), glass((32, 26, 22), _GLASS), None, False, True, ROUND), Box((0, s_ * 5, 0), (18, 6, 14), glass((18, 6, 14), _GLASS2), None, False, True, ROUND),
                  Box((s_ * 21, 0, 9), (6, 70, 6), metal((6, 70, 6), 6, 0.32)), Box((s_ * 21, 0, 9), (9, 9, 9), metal((9, 9, 9), 7, 0.44), q_axis("y", 45))]
    tip = lambda k, t: (mid(t)[0], mid(t)[1] + 46 * (1 - D.out(min(1.0, k * 1.5), 2.2)), 0)
    whirl = lambda k: 180 * (1 - ease(0.10, 0.80, k))
    how = lambda local: dict(on=lambda k, t, local=np.array(local, float): (tuple(np.array(tip(k, t)) + turned(q_mul(q(t), q_axis("z", whirl(k))), local)), q_mul(q(t), q_axis("z", whirl(k))), min(1.0, 0.25 + 2.4 * k), True))
    r.blocks(parts, mid, turn=q, on=how((0, 0, 0))["on"], off=lambda k: ((0, y0 + 16 * ease(0, 0.5, k) - 30 * k * k, 0), q_axis("z", 200 * ease(0, 0.8, k)), 1 - ease(0.45, 1, k), k < 0.97))
    sand = lambda s, seed: matter(s, RED_SAND, seed, base=0.52, rise=0.20, planes=None, rim=0.22, grain=0.12, spots=(3.0, 0.20, 0.16))
    y = -31
    for i, (w, h, d) in enumerate(((27, 6, 18), (26, 5, 17), (23, 5, 15), (19, 4, 13), (14, 4, 10), (8, 4, 7))):
        p = hang((0, y + h / 2.0, 0))
        r.blocks([Box((0, 0, 0), (w, h, d), sand((w, h, d), 3 + i))], p["at"], turn=p["turn"], least=i + 2, on=how((0, y + h / 2.0, 0))["on"], off=lambda k, i=i: ((9 * math.sin(2.4 * i) * k * 6, y0 - 20 + 40 * k - 130 * k * k, 6), q_axis("z", 300 * k * (1 if i % 2 else -1)), 1 - ease(0.5, 1, k), k < 0.95))
        y += h
    p = hang((0, 24, 0))
    r.blocks([Box((0, 0, 0), (24, 12, 16), sand((24, 12, 16), 9))], p["at"], turn=p["turn"], on=how((0, 24, 0))["on"], off=lambda k: ((0, y0 + 20, 0), QI, 1 - k, k < 0.3))
    for i in range(2):                                                                     # the grains that run through
        g = lambda t, i=i: (4 * t + 0.5 * i) % 1.0
        r.blocks([mote(RED_SAND, 5, 0.7)], lambda t, g=g: tuple(np.array(mid(t)) + turned(q(t), (0, 12 - 26 * g(t), 0))), turn=lambda t: CORNER, size=lambda t, g=g: max(0.02, min(1, 5 * g(t), 5 * (1 - g(t)))), late=0.8, off=lambda k: ((0, y0, 0), QI, 0.02, False))
    return r


def captured_bolt(body=None):
    """The blow he stole: a bolt of lightning as long as his arm hangs at his shoulder, caught and not let go of; it flickers, crackles, and strains to be let go."""
    r = Own("Captured_Bolt", loop=72, on=27, off=18)
    x0, y0, z0 = -44, 106, 16
    lean_ = q_mul(q_axis("x", -22), q_axis("z", 24))
    shake = lambda t: (x0 + 1.6 * math.sin(TAU * 5 * t), y0 + 3 * math.sin(TAU * t) + 1.2 * math.cos(TAU * 7 * t), z0)
    zig = ((16, 66, 0), (-12, 18, 0), (15, 11, 0), (-10, -32, 0), (6, -36, 0), (-12, -74, 0))
    parts = sum((_bolt((a, b), w0, w1) for a, b, w0, w1 in zip(zig, zig[1:], (17, 12, 16, 10, 11), (15, 12, 13, 9, 3))), [])
    r.blocks(parts, shake, turn=lambda t: lean_, size=lambda t: 1.0 + 0.09 * (math.sin(TAU * 9 * t) > 0.2) , comes=(60, 30, 0), pop=1.6, shown=lambda t: (36 * t) % 9 >= 1.0)
    arcs = M.crackle(D.STORM, 34, 26)
    for i, (x, y, k) in enumerate(((20, 30, 1.1), (-20, -20, 1.2), (34, -14, 1.0))):
        r.flat(arcs, lambda t, x=x, y=y: (x0 + x, y0 + y, z0 + 12), k=k, beats=24, frame=lambda b, i=i: b + 3 * i, turn=lambda t, i=i: q_mul(LEAN, q_axis("z", 60 * i)), shown=lambda t, i=i: (12 * t + 0.5 * i) % 1.0 < 0.62, late=0.3)
    return r


def snail(body=None):
    """Dead last: a fat snail has settled on its head and is in no hurry; its shell a great spiral of amber, its eyes on stalks, one looking back."""
    r = Own("Snail", loop=180, on=30, off=24)
    amber = ["#2c1010", "#5e2414", "#9c4a1c", "#d47e2a", "#f2b24a", "#ffdf94", "#fffbe6"]
    slime = ["#1c2c22", "#37523a", "#5f7f4e", "#93ab66", "#c6cf8c", "#eeeec0", "#ffffff"]
    y0 = 17

    def swirl(face, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        t = np.full((h, w), {"top": 0.62, "left": 0.52, "right": 0.30}.get(face, 0.44))
        if face in ("front", "back"):
            u, v = (j + 0.5 - w / 2.0) / (w / 2.0), (i + 0.5 - h / 2.0) / (h / 2.0)
            far, a = np.hypot(u, v), np.arctan2(v, u) * (1 if face == "front" else -1)
            wind = (far * 2.55 - a / TAU) % 1.0
            t = 0.44 + 0.22 * np.sin(math.pi * wind) - 0.16 * v - 0.06 * u - 0.34 * (wind < 0.15)
        else:
            t = t - 0.16 * (np.floor(i / 7.0) % 2 == 0)
        return np.dstack([M.tones(amber, np.round(np.clip(t, 0, 1) * 16) / 16), np.full((h, w), 255.0)]).round().astype(np.uint8)
    body_ = lambda s, seed, base=0.50: matter(s, slime, seed, base=base, rise=0.24, planes=(9.0, 0.06), rim=0.22, grain=0.05, spots=(4.0, 0.14, -0.10))
    creep = lambda t: 1.6 * math.sin(TAU * 2 * t)
    squash = lambda t: (1 + 0.05 * math.sin(TAU * 2 * t), 1 - 0.04 * math.sin(TAU * 2 * t), 1)
    drop = dict(comes=(0, 70, 0), rises=0.55, pop=1.25)
    r.blocks([Box((-3, 5, 0), (60, 10, 24), body_((60, 10, 24), 3), None, False, False), Box((-34, 3, 0), (16, 6, 16), body_((16, 6, 16), 4, 0.42), None, False, False), Box((24, 13, 0), (17, 18, 18), body_((17, 18, 18), 5, 0.54), q_axis("z", -16), False, False)], lambda t: (creep(t), y0, 0), size=squash, off=lambda k: ((-6 * k, y0 + 22 * math.sin(math.pi * k), 26 * k), q_axis("z", -70 * k), 1 - ease(0.5, 1, k), k < 0.96), **drop)
    r.blocks([Box((0, 0, 0), (40, 40, 22), swirl, None, False, False, ("front", "back", "left", "right", "top")), Box((0, 0, 0), (40, 40, 21), swirl, q_axis("z", 45), False, False, ("front", "back", "left", "right", "top")), Box((-1, 1, 0), (22, 22, 29), swirl, q_axis("z", 20), False, False, ("front", "back", "left", "right", "top"))],
             lambda t: (-10 + 0.5 * creep(t), y0 + 30, 0), turn=lambda t: q_mul(q_axis("y", -9), q_axis("z", 8 + 3 * math.sin(TAU * 2 * t + 0.8))), late=0.05, off=lambda k: ((-10 - 14 * k, y0 + 30 + 34 * math.sin(math.pi * k) - 20 * k, 22 * k), q_axis("z", 160 * k), 1 - ease(0.5, 1, k), k < 0.96), **drop)
    r.blocks([Box((0, 6, 0), (18, 15, 17), body_((18, 15, 17), 6, 0.58), None, False, False), Box((8, 1, 0), (6, 4, 13), body_((6, 4, 13), 7, 0.34), None, False, False)], lambda t: (33 + 1.5 * creep(t), y0 + 21 + 1.5 * math.sin(TAU * t), 0), turn=lambda t: q_axis("z", 5 * math.sin(TAU * t)), late=0.1, off=lambda k: ((33 + 8 * k, y0 + 21 + 20 * math.sin(math.pi * k), 24 * k), q_axis("z", -90 * k), 1 - ease(0.4, 1, k), k < 0.9), **drop)

    def eye(face, w, h, frame=None):
        img = np.zeros((h, w, 4), np.uint8)
        img[...] = (250, 246, 228, 255)
        img[-1:] = (196, 186, 168, 255)
        if face in ("front", "right"):
            a = w // 2 if face == "front" else 1
            img[2:h - 2, a:a + 4] = (22, 16, 24, 255)
            img[2, a] = (255, 255, 255, 255)
        return img
    for i, z in enumerate((6, -6)):
        way = lambda t, i=i: 15 * math.sin(TAU * (t + 0.3 * i)) - (10 if i == 0 else -4)
        foot = lambda t, z=z: np.array((35 + 1.5 * creep(t), y0 + 35 + 1.5 * math.sin(TAU * t), z))
        r.blocks([Box((0, 9, 0), (5, 20, 5), body_((5, 20, 5), 8, 0.62), None, False, False)], lambda t, foot=foot: tuple(foot(t)), turn=lambda t, way=way: q_axis("z", way(t)), late=0.25, pop=1.4)
        r.blocks([Box((0, 0, 0), (9, 9, 9), eye, None, False, True)], lambda t, foot=foot, way=way: tuple(foot(t) + turned(q_axis("z", way(t)), (0, 23, 0))), turn=lambda t, i=i: q_axis("y", -20 + 50 * i * (math.sin(TAU * t) > 0.3)), late=0.3, pop=1.6)
    return r


def _heart_rows(e=6):
    """A heart as rows of small blocks: x from, how wide, y."""
    return [(-3, 2, 3), (1, 2, 3), (-4, 8, 2), (-4, 8, 1), (-4, 8, 0), (-3, 6, -1), (-2, 4, -2), (-1, 2, -3)]


def heart(body=None):
    """A change of heart: a heart as large as its head turns over it; one side is black and cracked, the other gold and rose, and beats. When it has struck its own it bursts into small ones."""
    r = Own("Heart", loop=150, on=30, off=22)
    dark, glad = ["#07040f", "#170d2a", "#2c1a48", "#4a2f70", "#7450a0", "#a784cc", "#e0ccf4"], ["#6a1238", "#a8204c", "#e23c60", "#ff7a7a", "#ffb48c", "#ffe4b0", "#ffffff"]
    e, y0 = 6.4, 56

    def paint(seed, x0, y1):
        def p(face, w, h, frame=None):
            i, j = np.mgrid[0:h, 0:w]
            x, y = (j + x0) / 26.0, (y1 - i) / 24.0
            back = face == "back"
            ramp = glad if back else dark
            t = {"front": 0.42, "back": 0.46, "top": 0.62, "left": 0.52, "right": 0.24}.get(face, 0.2) + (0.15 * y - 0.09 * x * (-1 if back else 1) if face in ("front", "back") else 0) + 0.05 * (D._hash(i // 2, (j + int(x0)) // 2, 5) - 0.5)
            rgb = M.tones(ramp, np.round(np.clip(t, 0, 1) * 16) / 16)
            return np.dstack([rgb, np.full((h, w), 255.0)]).round().astype(np.uint8)
        return p
    parts = []
    for n, (x, wide, y) in enumerate(_heart_rows()):
        w = int(round(wide * e))
        parts.append(Box(((x + wide / 2.0) * e, y * e, 0), (w, int(round(e)) + 1, 14 if abs(y) < 3 else 11), paint(3 + n, x * e, y * e + e / 2), None, False, True, ("front", "back", "left", "right", "top")))
    glow = Box((-9, 14, -7.4), (9, 6, 2), matter((9, 6, 2), glad, 9, base=0.92, rise=0, planes=None, rim=0), None, False, True, ("back",))
    zig = [Box((x, y, 7.4), (w, h, 2), matter((w, h, 2), D.VOID, 9, base=0.62, rise=0, planes=None, rim=0), q_axis("z", a), False, True, ("front",)) for x, y, w, h, a in ((1, 9, 4, 12, 24), (3, 0, 4, 12, -30), (-1, -10, 4, 12, 22))]
    # it shows its black side for a moment, turns, and beats gold for the rest of the time
    way = lambda t: 180 * (ease(0.10, 0.22, t) + ease(0.88, 0.98, t))
    beat = lambda t: 1 + 0.13 * max(0.0, math.sin(TAU * 4 * t)) ** 4 * (0.2 < t < 0.9)
    q = lambda t: q_mul(q_axis("x", -20), q_axis("y", way(t)))
    r.blocks(parts + zig + [glow], lambda t: (0, y0 + 3 * math.sin(TAU * t), 0), turn=q, size=beat, comes=(0, 40, 0), pop=1.5, off=lambda k: ((0, y0 + 10 * k, 0), q(0.5), 1 + 0.5 * ease(0, 0.4, k) if k < 0.42 else 0.02, k < 0.42))
    small = [Box((x * 3, y * 3, 0), (w * 3, 4, 6), matter((w * 3, 4, 6), glad, 5, base=0.56, rise=0.1, planes=None, rim=0.2), None, False, True, ("front", "back", "top")) for x, w, y in ((-1.5, 2, 2), (1.5, 2, 2), (0, 5, 1), (0, 3, 0), (0, 1, -1))]
    for i in range(3):
        a = TAU * (i + 0.25) / 3
        r.blocks(small, still(0, y0, 0), only="Off", off=lambda k, a=a: ((60 * math.cos(a) * D.out(max(0.0, k - 0.3), 1.6), y0 + 34 * math.sin(a) * D.out(max(0.0, k - 0.3), 1.6) + 30 * k, 10), LEAN, (1.2 - ease(0.6, 1, k)) if k > 0.34 else 0.02, 0.34 < k < 0.97))
    return r


def lantern(body=None):
    """A lantern on a crook over its head: iron, four panes, a flame that lights them; it swings, and whoever strikes knocks a drop of light out of it."""
    r = Own("Lantern", loop=120, on=30, off=20)
    iron = lambda s, seed, base=0.40: matter(s, IRON, seed, base=base, planes=(7.0, 0.08), rise=0.14, rim=0.40, grain=0.05)
    r.blocks([Box((0, 0, 0), (7, 66, 7), iron((7, 66, 7), 3), None, False, False), Box((13, 33, 0), (30, 7, 7), iron((30, 7, 7), 4), q_axis("z", 14), False, False), Box((28, 32, 0), (7, 14, 7), iron((7, 14, 7), 5), q_axis("z", -18), False, False), Box((0, -30, 0), (14, 9, 14), iron((14, 9, 14), 6, 0.32), None, False, False)],
             still(-34, 58, -10), turn=lambda t: q_axis("z", 6), comes=(0, 60, 0), late=0.0, off=lambda k: ((-34, 58 - 40 * k, -10), q_axis("z", 6 + 50 * k), 1 - k, k < 0.95))
    swing = lambda t: q_axis("z", 11 * math.sin(TAU * 2 * t))
    top = np.array((-3, 88, -10))
    pane = matter((26, 32, 26), D.LIGHT, 5, base=0.62, planes=None, rise=-0.10, rim=0.16, grain=0.03, sides=0.3)
    flame_ = lit((11, 18, 11), D.HOT, 6, 0.86)
    cage = [Box((0, -31, 0), (26, 32, 26), pane, None, False, True), Box((0, -12, 0), (34, 7, 34), iron((34, 7, 34), 7), None, False, False), Box((0, -6, 0), (22, 7, 22), iron((22, 7, 22), 8), None, False, False), Box((0, -1, 0), (10, 6, 10), iron((10, 6, 10), 9), None, False, False), Box((0, -49, 0), (34, 6, 34), iron((34, 6, 34), 10, 0.34), None, False, False)]
    cage += [Box((x, -31, z), (5, 34, 5), iron((5, 34, 5), 4), None, False, False) for x in (-14, 14) for z in (-14, 14)]
    r.blocks(cage, lambda t: tuple(top), turn=swing, comes=(0, 60, 0), late=0.15, pop=1.25, off=lambda k: (tuple(top + (0, -60 * k * k, 12 * k)), q_axis("z", 80 * k), 1 - ease(0.4, 1, k), k < 0.97))
    halo = M.flash(D.LIGHT, 26, 12, 5)
    r.flat(halo, lambda t: tuple(top + turned(swing(t), (0, -31, 0)) + np.array((0, 0, -20))), k=2.0, turn=lambda t: q_mul(LEAN, q_axis("z", 30 * math.sin(TAU * t))), size=lambda t: 0.86 + 0.10 * math.sin(TAU * 3 * t), late=0.4)
    for i in range(3):
        g = lambda t, i=i: (t + i / 3.0) % 1.0
        r.blocks([mote(D.LIGHT, 7, 0.60)], lambda t, g=g, i=i: tuple(top + (10 * math.sin(TAU * (g(t) + 0.4 * i)), -50 - 40 * g(t) ** 1.5, 6)), turn=lambda t: q_mul(q_axis("y", 360 * t), CORNER), size=lambda t, g=g: max(0.02, min(1.0, 5 * g(t), 3 * (1 - g(t)))), late=0.4)
    return r


def jester(body=None):
    """A laughing stock: a jester's cap on his head, three horns of red, violet and gold with bells that ring as he wags it, a ruff of points under it."""
    r = Own("Jester_Cap", loop=60, on=27, off=20)
    dye = {"r": CLOTH, "v": ["#160a2c", "#331a5c", "#5b2f97", "#8a52cc", "#b98aec", "#e3c8fd", "#ffffff"], "g": BRASS}
    cloth = lambda s, c, seed, base=0.36: matter(s, dye[c], seed, base=base - 0.05 * (c == "g"), rise=0.20, planes=(8.0, 0.09), rim=0.24, grain=0.06)
    y0 = 9
    wag = lambda t: q_axis("z", 6 * math.sin(TAU * 2 * t))
    foot = lambda t: (0, y0 + 2.5 * abs(math.sin(TAU * 2 * t)), 0)
    fly = dict(comes=(0, 60, 0), pop=1.35, rises=0.5)
    band = [Box((0, 4, 0), (38, 9, 38), cloth((38, 9, 38), "g", 3, 0.44), None, False, False), Box((-8, 13, 0), (20, 12, 34), cloth((20, 12, 34), "r", 4, 0.42), None, False, False), Box((9, 13, 0), (20, 12, 34), cloth((20, 12, 34), "v", 5, 0.46), None, False, False)]
    band += [Box((20 * math.cos(TAU * j / 8), -1, 20 * math.sin(TAU * j / 8)), (13, 11, 3), cloth((13, 11, 3), "rv"[j % 2], 6 + j % 2, 0.56), q_mul(q_axis("y", 90 - 360 * j / 8.0), q_mul(q_axis("x", 26), q_axis("z", 45))), False, False) for j in range(8)]
    r.blocks(band, foot, turn=wag, off=lambda k: ((-20 * k, y0 + 40 * math.sin(math.pi * 0.8 * k), 20 * k), q_axis("z", 160 * k), 1 - ease(0.5, 1, k), k < 0.96), **fly)
    bell = matter((14, 14, 14), BRASS, 9, base=0.46, rise=0.24, planes=None, rim=0.36, grain=0.02)
    for i, (x, z, a, b, c) in enumerate(((-12, 3, 52, 62, "r"), (12, 3, -52, -62, "v"), (0, -8, 8, -70, "g"))):
        def horn(t, i=i, x=x, z=z, a=a, b=b):
            base = np.array(foot(t)) + turned(wag(t), (x, 16, z))
            q1 = q_mul(wag(t), q_axis("z", a + 7 * math.sin(TAU * (2 * t - 0.10))))
            q2 = q_mul(wag(t), q_axis("z", a + b + 16 * math.sin(TAU * (2 * t - 0.22))))
            elbow = base + turned(q1, (0, 27, 0))
            return base + turned(q1, (0, 13, 0)), q1, elbow + turned(q2, (0, 11, 0)), q2, elbow + turned(q2, (0, 30, 0))
        go = lambda k, n, horn=horn, i=i: (tuple(horn(0.0)[n] + np.array(((i - 1) * 30 * k, 46 * k - 90 * k * k, 24 * k))), q_axis("z", 260 * k * (i - 0.5)), 1 - ease(0.5, 1, k), k < 0.96)
        r.blocks([Box((0, 0, 0), (21, 31, 21), cloth((21, 31, 21), c, 10 + i, 0.42), None, False, False)], lambda t, horn=horn: tuple(horn(t)[0]), turn=lambda t, horn=horn: horn(t)[1], off=lambda k, go=go: go(k, 0), late=0.08, **fly)
        r.blocks([Box((0, 0, 0), (15, 29, 15), cloth((15, 29, 15), c, 13 + i, 0.52), None, False, False)], lambda t, horn=horn: tuple(horn(t)[2]), turn=lambda t, horn=horn: horn(t)[3], off=lambda k, go=go: go(k, 2), late=0.14, **fly)
        r.blocks([Box((0, 0, 0), (14, 14, 14), bell)], lambda t, horn=horn: tuple(horn(t)[4]), turn=lambda t, horn=horn: q_mul(horn(t)[3], CORNER), off=lambda k, go=go: go(k, 4), late=0.2, **fly)
    return r


def red_rag(body=None):
    """A red rag: a cape as wide as he is tall, red as a wound, gold at its hem, held out before him on a staff and swung in their faces."""
    r = Own("Red_Rag", loop=72, on=27, off=20)
    n, w, h = 7, 12, 74
    wave = lambda t: 24 * math.sin(TAU * t)
    grip = lambda t: np.array((30 + 7 * math.sin(TAU * t), 104 + 4 * math.sin(TAU * 2 * t), 24.0))
    yaw = lambda t: q_mul(q_axis("y", 10 + wave(t)), q_axis("z", -6 + 5 * math.sin(TAU * t + 0.6)))
    staff = (100, 7, 7)
    fly = dict(comes=(-40, 30, 0), pop=1.2, rises=0.5)
    r.blocks([Box((38, 0, 0), staff, matter(staff, OAK, 3, base=0.44, planes=(9.0, 0.08), rim=0.3, grain=0.08), None, False, False), Box((90, 0, 0), (11, 11, 11), matter((11, 11, 11), BRASS, 4, base=0.50, rim=0.36, planes=None), q_axis("x", 45), False, True)],
             lambda t: tuple(grip(t)), turn=yaw, off=lambda k: (tuple(grip(0) + (0, -50 * k, 0)), yaw(0), 1 - k, k < 0.95), **fly)
    for i in range(n):
        def paint(p_seed=i):
            s = (w + 1, h, 3)
            base = matter(s, CLOTH, 5 + p_seed % 3, base=(0.42, 0.33, 0.38)[p_seed % 3], rise=0.24, planes=(9.0, 0.06), rim=0.06, grain=0.05)

            def go(face, wd, hd, frame=None):
                img = base(face, wd, hd, frame)
                if face in ("front", "back"):
                    img[-9:-3, :, :3] = np.array(M.tones(BRASS, np.full((6, wd), 0.56))).round().astype(np.uint8)
                    img[:3, :, :3] = np.array(M.tones(CLOTH, np.full((3, wd), 0.16))).round().astype(np.uint8)
                    if p_seed % 2 == 0:
                        img[-20:-14, wd // 2 - 3:wd // 2 + 3, :3] = np.array(M.tones(BRASS, np.full((6, 6), 0.66))).round().astype(np.uint8)
                return img
            return go
        bend = lambda t, i=i: 15 * math.sin(TAU * (2 * t - 0.11 * i)) + 0.75 * wave(t)
        at = lambda t, i=i: tuple(grip(t) + turned(yaw(t), (-2 + w * i, -4, 0)))
        r.blocks([Box((0, -h / 2.0, 0), (w + 1, h, 3), paint(), None, False, True, ("front", "back", "left", "right"))], at, turn=lambda t, bend=bend: q_mul(yaw(t), q_mul(q_axis("x", bend(t)), q_axis("y", 0.5 * bend(t)))),
                 size=lambda t: 1, off=lambda k, i=i: (tuple(np.array(at(0)) + (30 * k, -40 * k * k + 14 * math.sin(3 * k + i), 0)), q_mul(yaw(0), q_axis("x", 60 * k)), (1, 1 - 0.9 * k, 1), k < 0.95), **fly)
    return r


def magnet(body=None):
    """Through me: a great horseshoe magnet hangs over him, red as a warning, its poles down; splinters of blades fly up into it, and lightning runs from one pole to the other: every blow bends in to him."""
    r = Own("Magnet", loop=90, on=30, off=22)
    red = lambda s, seed, base=0.36: matter(s, CLOTH, seed, base=base, rise=0.20, planes=(9.0, 0.07), rim=0.34, grain=0.03)
    pale = lambda s, seed: matter(s, STEEL, seed, base=0.48, rise=0.16, planes=(7.0, 0.07), rim=0.34, grain=0.03)
    y0 = 82
    q = lambda t: q_mul(q_axis("x", -16), q_axis("z", 9 * math.sin(TAU * t)))
    mid = lambda t: (0, y0 + 3 * math.sin(TAU * 2 * t), 0)
    parts = []
    for s_ in (-1, 1):
        parts += [Box((s_ * 24, -11, 0), (17, 26, 17), red((17, 26, 17), 3)), Box((s_ * 24, -31, 0), (18, 15, 18), pale((18, 15, 18), 4)), Box((s_ * 21, 9, 0), (17, 22, 17), red((17, 22, 17), 5), q_axis("z", s_ * 24)), Box((s_ * 10, 21, 0), (24, 17, 17), red((24, 17, 17), 6), q_axis("z", s_ * -22))]
    parts.append(Box((0, 26, 0), (18, 15, 19), matter((18, 15, 19), BRASS, 7, base=0.46, rim=0.34)))
    r.blocks(parts, mid, turn=q, comes=(0, 70, 0), pop=1.35, off=lambda k: ((0, y0 - 70 * k * k + 14 * k, 0), q_axis("z", 110 * k), 1 - ease(0.5, 1, k), k < 0.96))
    arcs = M.crackle(D.STORM, 34, 22)
    r.flat(arcs, lambda t: tuple(np.array(mid(t)) + turned(q(t), (0, -37, 8))), k=1.25, beats=30, turn=lambda t: q_mul(LEAN, q_axis("z", 90)), shown=lambda t: (9 * t) % 1.0 < 0.6, late=0.4)
    for i in range(6):
        g = lambda t, i=i: (2 * t + i / 6.0) % 1.0
        a = TAU * i / 6 + 0.3
        s = (5, 17 - 3 * (i % 3), 4)
        pole = np.array((24 if math.cos(a) > 0 else -24, -40, 6.0))
        start = np.array((92 * math.cos(a), -78 + 60 * math.sin(a), 30 * math.sin(a)))
        way = lambda t, g=g, pole=pole, start=start: tuple(np.array(mid(t)) + start + (pole - start) * (g(t) ** 1.7))
        r.blocks([Box((0, 0, 0), s, matter(s, STEEL, 5 + i % 2, base=0.60, rim=0.3, planes=None))], way, turn=lambda t, pole=pole, start=start, i=i: along(pole - start, 70 * t + 40 * i), size=lambda t, g=g: max(0.02, min(1.0, 5 * g(t), 6 * (1 - g(t)))), late=0.3)
    return r


WORN.update({
    "hourglass": (hourglass, "head", False), "captured bolt": (captured_bolt, "feet", False), "snail": (snail, "head", False), "turned": (heart, "head", False), "lantern": (lantern, "head", False),
    "jester": (jester, "head", False), "red rag": (red_rag, "feet", False), "magnet": (magnet, "head", False),
})


# ================================================================================================ 4. what stands by a side, or over it
def scales(body=None):
    """Even hands: a great pair of golden scales comes down over the band, one pan heavy with a red heart, the other light with a green one; it swings, and comes level, and both hearts glow the same."""
    r = Own("Guest_Scales", loop=90, on=78, off=20, wide=256)
    gold = lambda s, seed, base=0.30: matter(s, BRASS, seed, base=base, rise=0.18, planes=(8.0, 0.08), rim=0.34, grain=0.03)
    tilt = lambda k: 26 * math.exp(-3.6 * max(0.0, k - 0.22)) * math.cos(TAU * 2.1 * max(0.0, k - 0.22)) if k < 0.97 else 0.0
    fall_ = lambda k: 90 * (1 - D.out(min(1.0, k / 0.20), 2.4))
    beam = lambda a: q_mul(LEAN, q_axis("z", a))
    bob = lambda t: 2.0 * math.sin(TAU * t)
    centre = lambda t, k=1.0: np.array((0.0, 6 + bob(t) + fall_(k), 0.0))
    gone = lambda k: 1 - ease(0.35, 1, k)
    parts = [Box((0, 0, 0), (132, 9, 9), gold((132, 9, 9), 3)), Box((0, 0, 2), (24, 24, 11), gold((24, 24, 11), 4, 0.36), q_axis("z", 45)), Box((0, 0, 6), (13, 13, 9), lit((13, 13, 9), D.LIGHT, 5, 0.70))]
    parts += [Box((s_ * 66, 0, 0), (13, 13, 13), gold((13, 13, 13), 6, 0.42), CORNER) for s_ in (-1, 1)]
    r.blocks(parts, lambda t: tuple(centre(t)), turn=lambda t: beam(0), on=lambda k, t: (tuple(centre(t, k)), beam(tilt(k)), min(1.0, 0.3 + 6 * k), True), off=lambda k: (tuple(centre(0) + (0, 40 * k, 0)), beam(0), gone(k), k < 0.97))
    r.blocks([Box((0, 20, 0), (9, 34, 9), gold((9, 34, 9), 7)), Box((0, 40, 0), (15, 15, 9), gold((15, 15, 9), 8, 0.40), q_axis("z", 45)), Box((0, 58, 0), (5, 22, 5), gold((5, 22, 5), 9))], lambda t: tuple(centre(t) - (0, 0, 7)), turn=lambda t: LEAN,
             on=lambda k, t: (tuple(centre(t, k) - (0, 0, 7)), LEAN, min(1.0, 0.3 + 6 * k), True), off=lambda k: (tuple(centre(0) + (0, 40 * k, -7)), LEAN, gone(k), k < 0.97))
    small = lambda ramp, seed: [Box((x * 4.4, y * 4.4 + 13, 0), (int(w * 4.4), 6, 9), matter((int(w * 4.4), 6, 9), ramp, seed, base=0.42 + 0.05 * y, rise=0.1, planes=None, rim=0.2)) for x, w, y in ((-1.5, 2, 2), (1.5, 2, 2), (0, 5, 1), (0, 5, 0), (0, 3, -1), (0, 1, -2))]
    for s_ in (-1, 1):
        def pan(t, k=1.0, s_=s_):
            c = centre(t, k)
            a = tilt(k) if k < 1.0 else 0.0
            return c + turned(beam(a), (s_ * 66, 0, 0))
        dish = [Box((0, -44, 0), (46, 6, 30), gold((46, 6, 30), 10)), Box((0, -49, 0), (32, 5, 20), gold((32, 5, 20), 11, 0.24)), Box((-23, -41, 0), (5, 9, 30), gold((5, 9, 30), 12, 0.40)), Box((23, -41, 0), (5, 9, 30), gold((5, 9, 30), 12, 0.40))]
        dish += [Box((x / 2.0, -21, 0), (3, 46, 3), gold((3, 46, 3), 13, 0.46), q_axis("z", x * 1.13)) for x in (-23, 23)]
        r.blocks(dish, lambda t, pan=pan: tuple(pan(t)), turn=lambda t, s_=s_: q_mul(LEAN, q_axis("z", 3 * math.sin(TAU * t + s_))), on=lambda k, t, pan=pan, s_=s_: (tuple(pan(t, k)), q_mul(LEAN, q_axis("z", -0.4 * tilt(k))), min(1.0, 0.3 + 6 * k), True),
                 off=lambda k, pan=pan: (tuple(pan(0.0) + (0, 40 * k, 0)), LEAN, gone(k), k < 0.97))
        r.blocks(small(BLOOD if s_ < 0 else D.MINT, 5), lambda t, pan=pan: tuple(pan(t) + turned(LEAN, (0, -42, 4))), turn=lambda t: LEAN, size=lambda t: 1.0 + 0.10 * max(0.0, math.sin(TAU * 2 * t)) ** 3,
                 on=lambda k, t, pan=pan, s_=s_: (tuple(pan(t, k) + turned(LEAN, (0, -42, 4))), LEAN, min(1.0, 0.3 + 6 * k) * (1 + s_ * -0.42 * (1 - ease(0.25, 0.85, k))), True), off=lambda k, pan=pan: (tuple(pan(0.0) + turned(LEAN, (0, -42 + 60 * k, 4))), LEAN, gone(k), k < 0.97))
    return r


def maw(body=None):
    """The hungry dark: the ground under them opens as a mouth three men across, black, violet along its lips, and a round of teeth as long as an arm stands up about it; it breathes in, and shuts with a snap."""
    r = Own("Guest_Maw", loop=60, on=24, off=30, wide=256)
    w = 92
    d = D.Ink(w, w)
    c = w / 2.0
    a_ = np.arctan2(d.Y - c, d.X - c)
    rr = np.hypot(d.X - c, d.Y - c) * (1 + 0.05 * np.sin(5 * a_ + 1) + 0.04 * np.sin(9 * a_))
    for lim, level in ((45, 1), (42.5, 3), (40, 4), (37.5, 2), (35, 1), (31, 0)):
        d.lay(rr < lim, level)
    for k in range(3):                                                             # what turns in it
        q = (d.turn(c, c) * 3 + rr / 26.0 + k) % 3.0
        d.lay((rr < 30) & (rr > 5) & (q < 0.34), 1)
        d.lay((rr < 26) & (rr > 7) & (q < 0.12), 2)
    d.contour(0, 0)
    hole = pics(d, D.VOID)
    k0 = 2.35
    spread = lambda f: f
    r.flat(hole, still(0, 1.6, 0), k=k0, rest=LIE, both=True, turn=lambda t: q_mul(q_axis("y", 120 * t), LIE), size=lambda t: (1 + 0.02 * math.sin(TAU * t), 1 + 0.02 * math.sin(TAU * t), 1),
           on=lambda k, t: ((0, 1.6, 0), LIE, (0.1 + 0.98 * D.out(k, 2.2), 0.04 + 1.04 * D.out(k, 1.6), 1), True), off=lambda k: ((0, 1.6, 0), LIE, (1.0 - 0.9 * ease(0.45, 1, k), max(0.02, 1 - ease(0.10, 0.42, k)), 1), k < 0.6))
    n = 13
    tooth = [Box((0, 17, 0), (24, 38, 17), matter((24, 38, 17), BONE, 3, base=0.17, rise=0.42, planes=(9.0, 0.08), rim=0.26, grain=0.05)), Box((0, 45, 0), (14, 24, 11), matter((14, 24, 11), BONE, 4, base=0.38, rise=0.34, planes=None, rim=0.24, grain=0.04))]
    far = 42 * k0
    for i in range(n):
        a = TAU * (i + 0.5) / n
        big = (1.12, 0.84, 0.98)[i % 3]
        face = q_axis("y", math.degrees(math.atan2(math.cos(a), math.sin(a))))
        out_, inn = 16.0, -74.0                                                    # how far it leans: away as it stands open, in and over as it shuts
        place = lambda k: (far * k * math.cos(a), -2, far * k * math.sin(a))
        r.blocks(tooth, lambda t, a=a: (far * math.cos(a), -2, far * math.sin(a)), turn=lambda t, face=face, i=i: q_mul(face, q_axis("x", out_ + 6 * math.sin(TAU * (t + i / 6.0)))), size=lambda t, big=big: big,
                 on=lambda k, t, a=a, face=face, big=big, i=i: ((far * (0.35 + 0.65 * D.out(k, 2)) * math.cos(a), -52 + 50 * D.out(max(0.0, min(1.0, 1.9 * k - 0.5 * ((i * 7) % n) / n)), 2), far * (0.35 + 0.65 * D.out(k, 2)) * math.sin(a)), q_mul(face, q_axis("x", 40 - 24 * k + 6 * math.sin(TAU * (t + i / 6.0)) * k)), big, k > 0.04),
                 off=lambda k, a=a, face=face, big=big, i=i: ((far * (1 - 0.30 * ease(0.05, 0.36, k)) * math.cos(a), -2 - 70 * ease(0.55, 1, k), far * (1 - 0.30 * ease(0.05, 0.36, k)) * math.sin(a)), q_mul(face, q_axis("x", 16 - 96 * ease(0.05, 0.36, k) + 8 * (0.36 < k < 0.44))), big, k < 0.98))
    for i in range(6):                                                             # what it draws in: clods, end over end
        g = lambda t, i=i: (t + i / 6.0) % 1.0
        s = (13 - 2 * (i % 3), 11, 12)
        spin = lambda t, g=g, i=i: TAU * (i / 6.0 + 0.55 * g(t))
        r.blocks([Box((0, 0, 0), s, matter(s, SOIL if i % 2 else D.VOID, 4 + i % 3, base=0.40, planes=(5.0, 0.1), rim=0.3, grain=0.06), None, False, True)], lambda t, g=g, spin=spin: (far * 1.35 * (1 - g(t)) * math.cos(spin(t)), 34 + 40 * math.sin(math.pi * g(t)) - 40 * g(t) ** 2, far * 1.35 * (1 - g(t)) * math.sin(spin(t))),
                 turn=lambda t, i=i: q_mul(q_axis("y", 360 * t + 50 * i), q_axis("x", 360 * t)), size=lambda t, g=g: max(0.02, min(1.0, 6 * g(t)) * (1 - g(t) ** 2.5)), late=0.3)
    return r


def moon(body=None):
    """The night watch's moon: as large as a cart, pale and pocked, a ring of cold light about it, three stars; by its light everything they do is seen."""
    r = Own("Guest_Moon", loop=150, on=48, off=30, wide=256)
    pale = ["#2c3666", "#4a5a92", "#7086b8", "#9ab0da", "#c0d0ee", "#e4ecfa", "#ffffff"]
    disc = lambda s, seed: matter(s, pale, seed, base=0.34, rise=0.14, planes=None, rim=0.0, grain=0.05, sides=0.7)
    parts = [Box((0, 0, 0), (66, 27, 26), disc((66, 27, 26), 3), q_axis("z", 45 * i), False, True, ("front", "top", "left", "right")) for i in range(4)]
    parts += [Box((0, 0, 0), (64, 26, 24), disc((64, 26, 24), 4), q_axis("z", 45 * i + 22.5), False, True, ("front", "top", "left", "right")) for i in range(4)]
    glide = lambda t: (0, 3 * math.sin(TAU * t), 0)
    how = dict(comes=(0, -90, 0), pop=1.08, goes=(0, 60, 0))
    r.blocks(parts, glide, turn=lambda t: LEAN, **how)
    m = D.Ink(64, 64)
    far = np.hypot(m.X - 32, m.Y - 32)
    m.lay(far < 30.5, 2)
    m.lay((far < 30.5) & (np.hypot(m.X - 27, m.Y - 27) < 27), 3)
    m.lay((far < 29) & (np.hypot(m.X - 24, m.Y - 22) < 19) & (D.noise(m.X, m.Y, 7.0, 4) > 0.42), 4)
    for x, y, q_ in ((20, 40, 7.5), (41, 26, 6.0), (36, 47, 5.0), (24, 20, 4.2), (47, 41, 4.0), (32, 32, 3.0), (15, 27, 2.8)):
        m.lay((np.hypot(m.X - x, m.Y - y) < q_) & (far < 30), 1)
        m.lay((np.hypot(m.X - x - 1.2, m.Y - y - 1.4) < q_ - 1.2) & (far < 30), 2)
    look_ = pics(m, pale)
    r.flat(look_, lambda t: tuple(np.array(glide(t)) + turned(LEAN, (0, 0, 14.5))), k=1.08, **how)
    w = 76
    d = D.Ink(w, w)
    rr = np.hypot(d.X - w / 2.0, d.Y - w / 2.0)
    q = d.turn(w / 2.0, w / 2.0)
    d.lay((rr < 37) & (rr > 33.6) & ((q * 24) % 1 < 0.62), 2)
    d.lay((rr < 31) & (rr > 28.6), 3)
    ring = pics(d, ["#1a2148", "#33428a", "#5f78c4", "#94b0ea", "#c4d8fa", "#eef5ff", "#ffffff"])
    r.flat(ring, lambda t: (0, 3 * math.sin(TAU * t), -14), k=2.1, turn=lambda t: q_mul(LEAN, q_axis("z", 15 * t)), both=True, comes=(0, -90, 0), late=0.15, pop=1.2)
    star = glint(["#33428a", "#5f78c4", "#94b0ea", "#c4d8fa", "#eef5ff", "#ffffff", "#ffffff"], 9, 1.5)
    for i, (x, y) in enumerate(((-92, 26), (84, 44), (70, -40))):
        r.flat(star, still(x, y, -4), k=1.5, size=lambda t, i=i: 0.75 + 0.35 * math.sin(TAU * (3 * t + 0.33 * i)), late=0.4 + 0.1 * i, pop=1.8)
    return r


def day_star(body=None):
    """The undying light: a sun of gold stands over the band, a face of fire in it, two crowns of rays that turn against one another."""
    r = Own("Guest_Sun", loop=120, on=32, off=20, wide=256)
    glide = lambda t: (0, 2.5 * math.sin(TAU * t), 0)
    skin = lambda s, seed: matter(s, BRASS, seed, base=0.42, rise=0.20, planes=(13.0, 0.08), rim=0.0, grain=0.03, sides=0.7)
    parts = [Box((0, 0, 0), s, skin(s, 3 + i), q_axis("z", a), False, True, ("front", "top", "left", "right")) for i, (s, a) in enumerate((((60, 60, 34), 0), ((60, 60, 34), 45), ((62, 36, 38), 22), ((36, 62, 38), 22)))]
    parts += [Box((x, 7, 20), (8, 15, 5), matter((8, 15, 5), D.HOT, 5, base=0.10, rise=0.1, planes=None, rim=0.1)) for x in (-12, 12)]
    parts += [Box((x, -13, 20), (w, 6, 5), matter((w, 6, 5), D.HOT, 5, base=0.10, rise=0.1, planes=None, rim=0.1), q_axis("z", a)) for x, w, a in ((0, 20, 0), (-13, 10, -34), (13, 10, 34))]
    parts += [Box((x, 19, 20), (15, 5, 5), matter((15, 5, 5), D.HOT, 5, base=0.24, rise=0.1, planes=None, rim=0.1), q_axis("z", a)) for x, a in ((-13, 10), (13, -10))]
    r.blocks(parts, glide, turn=lambda t: LEAN, comes=(0, 50, 0), pop=1.4, goes=(0, 50, 0))
    long_, short = (15, 34, 10), (12, 22, 8)
    a_ray = [Box((0, 0, 0), long_, matter(long_, BRASS, 7, base=0.42, rise=0.34, planes=None, rim=0.30, grain=0.02)), Box((0, 21, 0), (10, 10, 9), matter((10, 10, 9), BRASS, 8, base=0.72, planes=None, rim=0.2), q_axis("z", 45))]
    b_ray = [Box((0, 0, 0), short, matter(short, D.HOT, 7, base=0.36, rise=0.26, planes=None, rim=0.24, grain=0.02))]
    for n, (rays, count, far, way) in enumerate(((a_ray, 10, 60, 1), (b_ray, 10, 52, -1))):
        for i in range(count):
            ang = lambda t, i=i, n=n, way=way: 36.0 * i + 18 * n + 36 * way * t
            r.blocks(rays, lambda t, ang=ang, far=far, i=i: tuple(np.array(glide(t)) + turned(q_mul(LEAN, q_axis("z", ang(t))), (0, far + 4 * math.sin(TAU * (2 * t + i / 5.0)), -4 - 5 * (far < 60)))), turn=lambda t, ang=ang: q_mul(LEAN, q_axis("z", ang(t))), comes=(0, 50, 0), late=0.12 + 0.02 * i, pop=1.5, goes=(0, 50, 0))
    return r


def sunflowers(body=None):
    """A sunny spot: sunflowers as tall as a man grow out of the lit ground, three of them, broad gold faces turned to the light, and nod."""
    r = Own("Guest_Sunflowers", loop=150, on=36, off=24, wide=256)
    stem = lambda s, seed: matter(s, ["#0e2a16", "#1c4a20", "#357a2a", "#5ea834", "#98cf52", "#d2ee90", "#ffffff"], seed, base=0.42, rise=0.18, planes=(9.0, 0.08), rim=0.26, grain=0.05)
    seed_ = ["#1a0c08", "#3a1c10", "#5e3218", "#8a5226", "#b87c3c", "#e2b468", "#ffffff"]
    for f, (x, z, high, big, lag) in enumerate(((-26, 4, 92, 1.0, 0.0), (24, 14, 70, 0.84, 0.3), (2, -20, 116, 0.92, 0.6))):
        sway = lambda t, lag=lag: 5 * math.sin(TAU * (t + lag))
        top = lambda t, x=x, z=z, high=high, sway=sway: np.array((x, 0, z)) + turned(q_axis("z", sway(t)), (0, high, 0))
        s = (9, 50, 9)
        lean_ = lambda t, sway=sway: q_axis("z", sway(t))
        shaft = Box((0, high / 2.0, 0), s, stem(s, 3), None, False, False)
        shaft.stretch = (1, high / 50.0, 1)
        leaf = (24, 4, 15)
        leaves = [Box((sx * 14, high * hy, 3), leaf, stem(leaf, 5), q_mul(q_axis("y", sx * 12), q_axis("z", sx * 30)), False, False) for sx, hy in ((1, 0.34), (-1, 0.52))]
        rise = lambda k, high=high, f=f: -(high + 40) * (1 - D.out(min(1.0, max(0.0, 1.5 * k - 0.16 * f)), 2.2))
        r.blocks([shaft] + leaves, still(x, 0, z), turn=lean_, on=lambda k, t, rise=rise, x=x, z=z, lean_=lean_: ((x, rise(k), z), lean_(t), 1.0, True), off=lambda k, high=high, x=x, z=z: ((x, -(high + 40) * ease(0, 1, k), z), QI, 1.0, k < 0.98))
        face = lambda t, lag=lag: q_mul(LEAN, q_axis("z", 7 * math.sin(TAU * (t + lag + 0.15))))
        petals_ = []
        p = (13, 21, 5)
        for i in range(10):
            a = 36.0 * i
            petals_.append(Box(turned(q_axis("z", a), (0, 22, -1.0 * (i % 2))), p, matter(p, BRASS, 7 + i % 2, base=0.44 - 0.07 * (i % 2), rise=0.34, planes=None, rim=0.24, grain=0.03), q_axis("z", a)))
        heart_ = [Box((0, 0, 2), (24, 24, 9), matter((24, 24, 9), seed_, 9, base=0.40, planes=None, rim=0.28, grain=0.04, spots=(3.0, 0.42, 0.22)), q_axis("z", a), False, False) for a in (0, 45)]
        r.blocks(petals_ + heart_, lambda t, top=top: tuple(top(t) + np.array((0, 2, 5))), turn=face, size=lambda t, big=big: big, on=lambda k, t, top=top, rise=rise, face=face, big=big: (tuple(top(t) + np.array((0, 2 + rise(k), 5))), q_mul(face(t), q_axis("z", 140 * (1 - ease(0.3, 0.9, k)))), big * max(0.05, min(1.12 - 0.12 * ease(0.8, 1, k), 0.2 + 1.3 * ease(0.35, 0.85, k))), True),
                 off=lambda k, top=top, face=face, big=big, high=high: (tuple(top(0.0) + np.array((0, 2 - (high + 40) * ease(0, 1, k), 5))), face(0.0), big, k < 0.98))
    for i in range(5):
        g = lambda t, i=i: (t + 0.2 * i) % 1.0
        r.blocks([mote(D.LIGHT, 5)], lambda t, g=g, i=i: (-44 + 22 * i + 7 * math.sin(TAU * (g(t) + 0.3 * i)), 14 + 96 * g(t), 18 - 8 * (i % 3)), turn=lambda t: CORNER, size=lambda t, g=g: max(0.02, math.sin(math.pi * g(t))), late=0.4)
    return r


def ash_cloud(body=None):
    """Ashfall: a black cloud lies over their whole side, as wide as they stand; ash comes down out of it without end."""
    r = Own("Guest_Ash_Cloud", loop=150, on=42, off=30, wide=256)
    soot = ["#0e0b10", "#1f1a20", "#352d33", "#50464a", "#71655f", "#998b80", "#cbbcab"]
    banks = [M.bank(soot, 62, 30, salt=s_, tones_=(3, 2, 4)) for s_ in (3, 8)]
    heaps = ((-70, 10, -26, 1.9), (-16, 20, -30, 2.3), (48, 14, -26, 2.1), (-92, -2, 0, 1.7), (-40, 6, 4, 2.4), (22, 8, 6, 2.5), (80, 0, 2, 1.9), (-60, -10, 26, 1.8), (0, -8, 30, 2.2), (58, -10, 26, 1.9))
    for i, (x, y, z, k) in enumerate(heaps):
        r.flat(banks[i % 2], lambda t, x=x, y=y, z=z, i=i: (x + 6 * math.sin(TAU * (t + 0.13 * i)), y + 2.5 * math.sin(TAU * (2 * t + 0.2 * i)), z), k=k, beats=15, frame=lambda b, i=i: b + i,
               size=lambda t, i=i: (1 + 0.04 * math.sin(TAU * (2 * t + 0.3 * i)), 1 + 0.05 * math.sin(TAU * (t + 0.3 * i)), 1), comes=(-x * 0.7, 30, 0), late=0.04 * i, pop=1.15, goes=(x * 0.5, 34, 0))
    flakes = []
    for j in range(3):
        d = D.Ink(9, 7)
        d.lay(d.spindle(4.5, 3.5, 0.6 * j - 0.4, 4.2, 2.4, 0.7), 3 + j % 2)
        d.lay(d.spindle(4.0, 3.0, 0.6 * j - 0.4, 2.8, 1.1, 0.7), 5)
        d.contour(1, 0)
        flakes.append(pics(d, soot))
    for i in range(20):
        g = lambda t, i=i: (2 * t + D.rnd(i, 71)) % 1.0
        x, z = D.rnd(i, 72, -92, 92), D.rnd(i, 73, -34, 40)
        r.flat(flakes[i % 3], lambda t, g=g, x=x, z=z, i=i: (x + 13 * math.sin(TAU * (g(t) + 0.17 * i)), -20 - 190 * g(t), z), k=1.9 - 0.3 * (i % 3), turn=lambda t, i=i: q_mul(LEAN, q_axis("z", 60 * math.sin(TAU * (2 * t + i / 7.0)))), both=True, size=lambda t, g=g: max(0.02, min(1.0, 8 * g(t), 8 * (1 - g(t)))), late=0.35)
    return r


GUESTS.update({"scales": scales, "maw": maw, "moon": moon, "sun": day_star, "sunflowers": sunflowers, "ash cloud": ash_cloud})


# ================================================================================================ 5. what an evolution throws
def boulder(body=None):
    """A boulder as high as a man's hip, moss on its back, rolling over and over, dust behind it."""
    r = Fly("Shot_Boulder", loop=28)
    rock = lambda s, seed, base=0.50: matter(s, ROCK, seed, base=base, rise=0.12, planes=(10.0, 0.12), rim=0.26, grain=0.06)
    moss = lambda s, seed: matter(s, ["#142016", "#26401e", "#476a28", "#749a36", "#a6c653", "#d8ea92", "#ffffff"], seed, base=0.40, rise=0.1, planes=(6.0, 0.10), rim=0.24, grain=0.10)
    parts = [Box((0, 0, 0), (46, 40, 44), rock((46, 40, 44), 3), None, False, False, ROUND), Box((3, 2, -2), (38, 48, 36), rock((38, 48, 36), 4), q_mul(q_axis("z", 24), q_axis("x", 18)), False, False, ROUND), Box((-2, -1, 2), (36, 36, 52), rock((36, 36, 52), 5), q_axis("y", 34), False, False, ROUND),
             Box((4, 24, 4), (24, 7, 20), moss((24, 7, 20), 6), q_axis("z", 12), False, False), Box((-14, -16, 20), (18, 16, 9), moss((18, 16, 9), 7), None, False, False, ROUND)]
    r.blocks(parts, lambda t: (0, 0, 0), turn=lambda t: q_axis("x", 360 * t))
    for i in range(5):
        g = lambda t, i=i: (t + 0.2 * i) % 1.0
        e = 17 - 2 * (i % 3)
        r.blocks([Box((0, 0, 0), (e, e, e), matter((e, e, e), D.DUST, 5 + i % 2, base=0.44, rise=0.34, planes=None, rim=0.05, grain=0.08), None, False, False)], lambda t, g=g, i=i: (16 * math.sin(2.3 * i), -16 + 16 * g(t), -24 - 62 * g(t)),
                 turn=lambda t, i=i: q_mul(q_axis("y", 70 * i), q_axis("x", 40 * i)), size=lambda t, g=g: max(0.02, (0.45 + 0.9 * g(t)) * min(1.0, 3.2 * (1 - g(t)))))
    return r


def boomerang(body=None):
    """A boomerang of ash wood, steel along both its edges, red feathers at its elbow; it spins so fast that the air is cut round it. What goes out comes back."""
    r = Fly("Shot_Boomerang", loop=16)
    wood = lambda s, seed: matter(s, OAK, seed, base=0.46, rise=0.10, planes=(11.0, 0.08), rim=0.26, grain=0.08)
    steel = lambda s, seed: matter(s, STEEL, seed, base=0.62, rise=0.10, planes=(9.0, 0.08), rim=0.34, grain=0.02)
    band = lambda s, seed: matter(s, CLOTH, seed, base=0.44, rise=0.10, planes=None, rim=0.24, grain=0.04)
    parts = [Box((0, 0, 0), (26, 9, 26), wood((26, 9, 26), 3), q_axis("y", 45), False, False, ROUND), Box((0, 5, 0), (11, 4, 11), matter((11, 4, 11), BRASS, 4, base=0.5, rim=0.3, planes=None), q_axis("y", 45))]
    for a in (52, -52):
        q = q_axis("y", a)
        at = lambda v, q=q: turned(q, v)
        parts += [Box(at((0, 0, 32)), (19, 8, 50), wood((19, 8, 50), 5), q, False, False, ROUND), Box(at((9 if a > 0 else -9, 0, 34)), (7, 5, 56), steel((7, 5, 56), 6), q, False, True, ROUND), Box(at((0, 0.4, 50)), (21, 9, 7), band((21, 9, 7), 7), q, False, False, ROUND), Box(at((0, 0, 59)), (15, 7, 15), steel((15, 7, 15), 8), q_mul(q, q_axis("y", 45)), False, True, ROUND)]
    tip = lambda t: q_mul(q_axis("z", 16), q_axis("x", -8))
    r.blocks(parts, lambda t: (0, 0, 0), turn=lambda t: q_mul(tip(t), q_axis("y", 360 * t)))
    import casts6
    r.flat(casts6.wind_ring(33, 3), still(0, 0, 0), k=1.9, rest=LIE, both=True, beats=8, turn=lambda t: q_mul(tip(t), LIE))
    return r


def _coin(name, metal, fire, tails, salt):
    """A coin as broad as a shield, tossed: over and over, wreathed in fire."""
    r = Fly(name, loop=30)
    s = (56, 10, 24)
    rim_ = matter(s, metal, salt, base=0.40, rise=0.20, planes=(8.0, 0.07), rim=0.34, grain=0.03)
    core = [Box((0, 0, 0), s, rim_, q_axis("y", a), False, True, ("front", "back", "top", "bottom", "left", "right")) for a in (0, 45, 90, 135)]
    w = 46
    d = D.Ink(w, w)
    c = w / 2.0
    rr = np.hypot(d.X - c, d.Y - c)
    q = d.turn(c, c)
    d.lay(rr < 22, 1)
    d.lay(rr < 20.5, 4)
    d.lay(rr < 18, 2)
    d.lay((rr < 20.5) & (rr > 18.6) & (d.X + d.Y < w), 5)
    if not tails:                                                                  # its head: a sun with a face
        ray = (np.abs((q * 12) % 1 - 0.5) < 0.27) & (rr < 17) & (rr > 8)
        d.lay(ray, 4)
        d.lay(rr < 10, 5)
        d.lay(rr < 8.6, 4)
        for x in (-3.4, 3.4):
            d.lay((np.abs(d.X - c - x) < 1.1) & (np.abs(d.Y - c + 1.6) < 1.9), 0)
        d.lay((np.abs(np.hypot(d.X - c, d.Y - c - 0.2) - 4.6) < 0.9) & (d.Y > c + 1.8), 0)
    else:                                                                          # its tail: a crescent and a star
        moon_ = (np.hypot(d.X - c + 1.5, d.Y - c) < 12) & (np.hypot(d.X - c - 4.5, d.Y - c + 1) > 9.6)
        d.lay(moon_, 5)
        d.lay(moon_ & (np.hypot(d.X - c + 2.5, d.Y - c - 1.5) < 10.6), 4)
        d.lay(d.star(c + 6.5, c - 1, 5, 5.2, 2.3, -math.pi / 2, 1.0), 6)
    d.contour(0, 0)
    face = pics(d, metal)
    flip = lambda t: q_mul(q_axis("y", 0), q_axis("x", 360 * t))
    r.blocks(core, still(0, 0, 0), turn=flip)
    for up in (1, -1):
        r.flat(face, lambda t, up=up: tuple(turned(flip(t), (0, 5.6 * up, 0))), k=1.22, rest=q_axis("x", -90 * up), turn=lambda t, up=up: q_mul(flip(t), q_axis("x", -90 * up)))
    fires = [tongue(fire, 36, 70, salt=salt, frames=5), tongue(fire, 36, 70, salt=salt + 4, frames=5, parts=((0.0, 1.0, 0.38), (-0.26, 0.70, 0.28)))]
    for i, (roll_, far, k) in enumerate(((0, 14, 1.75), (90, 14, 1.75), (45, 4, 1.45), (-45, 4, 1.45))):
        r.flat(fires[i % 2], lambda t, far=far, k=k: (0, 0, far - 70 * k / 2.0), k=k, rest=q_mul(q_axis("z", roll_), q_axis("x", -90)), both=True, beats=8, frame=lambda b, i=i: b + 2 * i)
    return r


COLD_FIRE = ["#120a2c", "#2a1a6a", "#3a48c8", "#5a90f4", "#a0d0ff", "#e6f4ff", "#ffffff"]
SILVER = ["#141830", "#2c3458", "#55618c", "#8c9abf", "#c2cce2", "#eef2fa", "#ffffff"]


def heads(body=None):
    """Heads: a gold coin as broad as a shield, a laughing sun on it, turning over and over in a tail of fire."""
    return _coin("Shot_Heads", BRASS, D.HOT, False, 3)


def tails(body=None):
    """Tails: the same coin's other side, silver, a crescent and a star on it, in a tail of blue fire."""
    return _coin("Shot_Tails", SILVER, COLD_FIRE, True, 5)


def wasp(body=None):
    """An ember with a sting: a wasp of fire as long as a hand, coal and amber in bands, four flames for wings, white-hot at its tail."""
    r = Fly("Shot_Wasp", loop=12)
    hot = lambda s, seed, base: lit(s, D.HOT, seed, base, rim=-0.06, grain=0.05)
    dark = lambda s, seed: matter(s, COAL, seed, base=0.26, rise=0.2, planes=None, rim=0.26, grain=0.06)
    eye = lambda s: matter(s, D.HOT, 9, base=0.92, rise=0, planes=None, rim=0)
    parts = [Box((0, 1, 27), (15, 14, 13), dark((15, 14, 13), 3)), Box((7, 3, 30), (4, 7, 8), eye((4, 7, 8))), Box((-7, 3, 30), (4, 7, 8), eye((4, 7, 8))), Box((0, 2, 14), (19, 19, 16), hot((19, 19, 16), 4, 0.42))]
    parts += [Box((4, 11, 34), (3, 3, 14), dark((3, 3, 14), 5), q_mul(q_axis("y", 18), q_axis("x", -36))), Box((-4, 11, 34), (3, 3, 14), dark((3, 3, 14), 5), q_mul(q_axis("y", -18), q_axis("x", -36)))]
    r.blocks(parts, still(0, 0, 0), turn=lambda t: q_axis("z", 6 * math.sin(TAU * t)))
    tail = []
    for z, w, c in ((2, 19, 0), (-7, 22, 1), (-16, 21, 0), (-25, 17, 1), (-33, 12, 0)):
        s = (w, w, 9)
        tail.append(Box((0, -0.30 * abs(z), z), s, dark(s, 6) if c else hot(s, 7, 0.56)))
    tail.append(Box((0, -14, -43), (5, 5, 16), lit((5, 5, 16), D.HOT, 8, 0.94, rim=-0.1), q_axis("x", -16)))
    r.blocks(tail, still(0, 0, 0), turn=lambda t: q_axis("x", 7 * math.sin(TAU * t)))
    fan = tongue(D.HOT, 22, 34, salt=3, frames=3, parts=((0.0, 1.0, 0.44),))
    for side in (1, -1):
        for j, (z, k, sweep) in enumerate(((16, 1.35, 24), (8, 1.05, 58))):
            up = lambda t, side=side, j=j: side * (34 + 40 * math.sin(TAU * (2 * t) + 0.9 * j))
            def q(t, side=side, up=up, sweep=sweep):
                return q_mul(q_axis("z", up(t)), q_mul(q_axis("y", side * sweep), q_mul(q_axis("z", -90 * side), q_axis("x", 0))))
            r.flat(fan, lambda t, q=q, z=z, k=k, side=side: tuple(np.array((side * 6, 9, z)) + turned(q(t), (0, 17 * k, 0))), k=k, rest=QI, both=True, turn=lambda t, q=q: q_mul(q(t), q_axis("y", 90)), beats=6, frame=lambda b, j=j: b + j)
    return r


def harpoon(body=None):
    """A harpoon: a head of iron as long as a forearm, two barbs, a ring for the rope, a shaft bound in red."""
    r = Fly("Shot_Harpoon", loop=30)
    iron = lambda s, seed, base=0.50: matter(s, STEEL, seed, base=base, rise=0.12, planes=(9.0, 0.10), rim=0.36, grain=0.05)
    wood = (9, 9, 86)
    parts = [Box((0, 0, -22), wood, matter(wood, OAK, 3, base=0.40, rise=0.12, planes=(10.0, 0.08), rim=0.26, grain=0.08), None, False, False, ROUND), Box((0, 0, 30), (13, 13, 22), iron((13, 13, 22), 4), None, False, False, ROUND), Box((0, 0, 50), (24, 7, 24), iron((24, 7, 24), 5, 0.56), q_axis("y", 45), False, False, ROUND), Box((0, 0, 62), (11, 6, 26), iron((11, 6, 26), 6, 0.66), None, False, False, ROUND)]
    parts += [Box((sx * 15, 0, 36), (7, 7, 26), iron((7, 7, 26), 7, 0.54), q_axis("y", sx * -30), False, False, ROUND) for sx in (1, -1)]
    parts += [Box((0, 0, z), (13, 13, 9), matter((13, 13, 9), CLOTH, 8, base=0.42, rise=0.12, rim=0.26, planes=None), None, False, False, ROUND) for z in (12, -40)]
    parts.append(Box((0, 0, -68), (17, 17, 7), iron((17, 17, 7), 9), q_axis("z", 45), False, False, ROUND))
    r.blocks(parts, still(0, 0, 0), turn=lambda t: q_axis("z", 20 + 6 * math.sin(TAU * t)))
    return r


SHOTS.update({"boulder": boulder, "boomerang": boomerang, "heads": heads, "tails": tails, "wasp": wasp, "harpoon": harpoon})


# ================================================================================================ 6. what opens where it strikes
def _blade_ring(r_=46, ry=17, many=3, thick=6.0, salt=1, share=0.72, ramp=D.STEEL):
    """Blades' light on a round seen from above and in front: each white at its head, frayed at its tail."""
    w, h = 2 * r_ + 6, 2 * ry + 12
    d = D.Ink(w, h)
    for i in range(many):
        a = TAU * i / many
        m = d.crescent((w / 2.0, h / 2.0), r_, ry, 0.0, a, a + TAU / many * share, 0, 1, thick, peak=0.80, heat=6, salt=salt + i, strand=1.5, worn=0.08)
        d.contour(1, 0, over=m)
    return pics(d, ramp)


def steel_whirl():
    """A whirlwind of steel: three rounds of blades' light turn about him one over the other, each the other way, wider the higher; splinters and dust are flung out of it."""
    r = Live("Steel_Whirl", 44, 256)
    rounds = [_blade_ring(46, 46, 3, 9.0, 3 + 4 * n) for n in range(3)]
    for n, (y, k, way, born) in enumerate(((22, 1.75, 1, 0), (62, 2.35, -1, 2), (104, 2.05, 1, 4))):
        big = line((born, 0.35), (born + 6, 1.12), (born + 12, 1.0), (30, 1.04), (42, 1.30))
        thin = line((born, 1), (30, 1), (43, 0.0))
        tilt = q_mul(q_axis("z", (7, -8, 6)[n]), q_axis("x", (6, -5, 8)[n]))
        r.flat(rounds[n], lambda f, y=y, way=way, born=born, big=big, tilt=tilt, thin=thin: ((0, y, 0), q_mul(tilt, q_mul(q_axis("y", way * 17.0 * f), LIE)), (big(f) * (0.5 + 0.5 * thin(f)), big(f) * (0.5 + 0.5 * thin(f)), 1), born <= f < 42 and not (f > 34 and f % 3 == 0)), k=k, rest=LIE, both=True)
    s = (34, 5, 10)
    edge = matter(s, STEEL, 4, base=0.60, rise=0.1, planes=(9.0, 0.10), rim=0.40, grain=0.02)
    for i in range(6):
        a0, y = TAU * i / 6, (34, 78, 112)[i % 3]
        far = line((0, 20), (8, 96 + 14 * (i % 2)), (28, 104), (42, 190))
        way = 1 if i % 2 else -1
        r.blocks([Box((0, 0, 0), s, edge)], lambda f, a0=a0, y=y, far=far, way=way: ((far(f) * math.cos(a0 + way * 0.30 * f), y + 6 * math.sin(f / 4.0 + a0), far(f) * math.sin(a0 + way * 0.30 * f)), q_mul(q_axis("y", -math.degrees(a0 + way * 0.30 * f) - 90), q_axis("x", 24 * f)), min(1.0, 0.3 + f / 6.0) * (1 - ease(32, 42, f)), f < 42))
    puff = M.dust(D.DUST, 64, 44, 7, 2)
    for i, (x, z, k, born) in enumerate(((-34, 30, 1.7, 0), (40, 26, 1.8, 4), (0, -34, 1.7, 8))):
        r.flat(puff, lambda f, x=x, z=z, k=k, born=born: (standing(k, 44, x * (1 + f / 50.0), z), None, 1.0, born <= f < born + 28), k=k, draw=lambda f, born=born: min(6, max(0, f - born) // 4))
    return r


def dread():
    """Dread: out of the one that fell a shade rises as high as a house, a horned skull in a torn hood; its eyes light, its jaw drops, it roars at the others, and goes at them as smoke."""
    r = Live("Dread", 96, 512)
    dusk = ["#04050c", "#0c0e20", "#181d3c", "#2a325e", "#465289", "#7686bc", "#c2d0f0"]
    bone = lambda s, seed, base=0.62: matter(s, ["#0d0e1e", "#26284a", "#4b4d78", "#7d7ea6", "#b4b3cc", "#dedbe6", "#ffffff"], seed, base=base - 0.12, rise=0.22, planes=(12.0, 0.09), rim=0.26, grain=0.04)
    cloak = lambda s, seed, base=0.24: matter(s, dusk, seed, base=base, rise=0.30, planes=(12.0, 0.10), rim=0.20, grain=0.06)
    up = line((0, -150), (12, 14), (17, 0), (40, 4), (54, 16), (74, 40))
    big = line((0, 0.5), (12, 1.46), (17, 1.34), (22, 1.34), (28, 1.52), (46, 1.46), (74, 2.1))
    ahead_ = line((0, 0), (20, 0), (28, 16), (46, 22), (74, 130))
    quake = lambda f: 3.4 * math.sin(2.3 * f) * (24 <= f < 48)
    turn = lambda f: q_mul(q_axis("y", -14), q_axis("x", line((0, -44), (14, -24), (22, -46), (28, -14), (48, -18), (74, 6))(f)))
    mid = lambda f: np.array((ahead_(f) + quake(f), 134 + up(f), 0.0))
    thin = lambda f: 1 - ease(56, 78, f)
    def part(parts, extra=None, own=None, end=80):
        extra = extra or (lambda f: (0, 0, 0))
        own = own or (lambda f: QI)
        parts = [Box(b.at, b.size, b.paint, b.rot, False, False, b.faces) for b in parts]
        r.blocks(parts, lambda f: (tuple(mid(f) + turned(turn(f), np.array(extra(f), float) * big(f))), q_mul(turn(f), own(f)), big(f) * max(0.02, thin(f)), f < end))
    eye = matter((14, 12, 8), ["#0a2c3a", "#1c6a7c", "#3cb4c0", "#86ecec", "#ccfffa", "#f4ffff", "#ffffff"], 5, base=0.62, rise=0.2, planes=None, rim=0.1)
    skull = [Box((0, 18, 0), (62, 40, 48), bone((62, 40, 48), 3)), Box((0, 7, 18), (60, 10, 22), bone((60, 10, 22), 4, 0.80), q_axis("x", 10)), Box((0, -14, 8), (44, 20, 36), bone((44, 20, 36), 5, 0.54)), Box((-22, -10, 14), (12, 22, 24), bone((12, 22, 24), 6, 0.60)), Box((22, -10, 14), (12, 22, 24), bone((12, 22, 24), 6, 0.60)), Box((0, -11, 27), (9, 11, 5), cloak((9, 11, 5), 7, 0.02))] + [Box((sx * 15, -5, 23), (20, 17, 6), cloak((20, 17, 6), 7, 0.0), q_axis("z", sx * 10)) for sx in (-1, 1)]
    skull += [Box((x, -29, 22), (8, 12, 7), bone((8, 12, 7), 8, 0.84)) for x in (-15, -5, 5, 15)]
    part(skull)
    for sx in (-1, 1):
        glow = line((14, 0.1), (20, 1.5), (26, 1.0), (56, 1.1), (70, 0.1))
        r.blocks([Box((0, 0, 0), (14, 12, 8), eye)], lambda f, sx=sx, glow=glow: (tuple(mid(f) + turned(turn(f), np.array((sx * 15, -5, 28.0)) * big(f))), q_mul(turn(f), q_axis("z", sx * 14)), (glow(f) * big(f), glow(f) * big(f), big(f)), 14 <= f < 72))
        horn = [Box((sx * 36, 32, -2), (30, 18, 18), bone((30, 18, 18), 9, 0.46), q_axis("z", sx * 20)), Box((sx * 56, 48, 0), (16, 30, 15), bone((16, 30, 15), 10, 0.56), q_axis("z", sx * -16)), Box((sx * 60, 70, 2), (10, 26, 10), bone((10, 26, 10), 11, 0.74), q_axis("z", sx * 14))]
        part(horn)
    drop = line((0, 0), (22, 0), (28, 26), (46, 22), (56, 6))
    jaw = [Box((0, -9, 14), (40, 13, 34), bone((40, 13, 34), 12, 0.50)), Box((-10, 1, 27), (8, 11, 6), bone((8, 11, 6), 8, 0.84)), Box((2, 1, 27), (8, 11, 6), bone((8, 11, 6), 8, 0.84)), Box((12, 1, 27), (8, 11, 6), bone((8, 11, 6), 8, 0.84))]
    part(jaw, lambda f: (0, -33 - 0.62 * drop(f), -2), lambda f: q_axis("x", 1.2 * drop(f)))
    hood = [Box((0, 26, -34), (96, 74, 26), cloak((96, 74, 26), 13, 0.16)), Box((0, 50, -26), (72, 14, 40), cloak((72, 14, 40), 14, 0.30)), Box((-48, 8, -22), (16, 76, 38), cloak((16, 76, 38), 15, 0.26), q_axis("z", -8)), Box((48, 8, -22), (16, 76, 38), cloak((16, 76, 38), 16, 0.20), q_axis("z", 8))]
    part(hood)
    for i, (x, w, h_, lag) in enumerate(((-44, 26, 60, 0.0), (-16, 30, 76, 0.7), (14, 30, 70, 1.5), (42, 26, 56, 2.2))):    # the hood's tatters
        s = (w, h_, 12)
        part([Box((0, -h_ / 2.0, 0), s, cloak(s, 17 + i, 0.16 + 0.05 * (i % 2)))], lambda f, x=x: (x, -14, -30), lambda f, lag=lag: q_mul(q_axis("x", 14 + 10 * math.sin(f / 5.0 + lag)), q_axis("z", 6 * math.sin(f / 6.0 + lag))))
    smoke = M.dust(["#05060f", "#10132a", "#20274c", "#374274", "#5b6aa4", "#92a4d4", "#d4e0f8"], 64, 48, 7, 9, tones=(3, 2, 4), rim=0, many=12)
    for i, (x, z, k, born) in enumerate(((-30, 20, 2.0, 0), (34, 24, 2.1, 2), (60, -6, 2.4, 58), (110, 10, 2.6, 64))):
        r.flat(smoke, lambda f, x=x, z=z, k=k, born=born: ((x + (1.8 * max(0, f - born) if born > 40 else 0), 36 * k * 0.6 + (50 if born > 40 else 0), z), None, 1.0, born <= f < born + 30), k=k, draw=lambda f, born=born: min(6, max(0, f - born) * 7 // 30))
    return r


def old_wounds():
    """Old wounds: five cuts open across the body one after another, each in the colours of whoever gave it, steel, fire, ice, gold and green; they burn all together, and burst."""
    r = Live("Old_Wounds", 76, 256)
    cuts = ((D.STEEL, 100, -6, 34, 1.30), (D.HOT, 74, 10, -28, 1.25), (ICE, 88, -4, 4, 1.35), (D.LIGHT, 58, 4, 48, 1.10), (D.MOSS, 104, 14, -52, 1.05))
    for i, (ramp, y, x, a, k) in enumerate(cuts):
        opened = []
        for f in range(4):                                                         # a cut: a spindle of light with a dark lip
            d = D.Ink(92, 24)
            wide = (1.6, 7.6, 6.2, 4.6)[f]
            edge = lambda w_, l_: d.spindle(46, 12 + 1.5 * np.sin((d.X - 46) / 15.0), 0, l_, w_, 0.62)
            d.lay(edge(wide + 1.6, 44), 0)
            d.lay(edge(wide, 42), 2)
            d.lay(edge(wide * 0.72, 38), 4)
            d.lay(edge(wide * 0.36, 32), 6)
            for j in range(7):                                                     # and it bleeds light
                q = 14 + 11 * j
                d.under(d.stroke(q, 12, q + rnd(j, 5 * i + f, -5, 5), 12 + rnd(j, 6 * i + f, 6, 11) * (1 if j % 2 else -1), 1.1, 0.3), 3)
            opened.append(pics(d, ramp))
        born = 7 * i
        size = line((born, 0.25), (born + 3, 1.18), (born + 8, 1.0), (36, 1.0), (41, 1.34), (45, 0.05))
        r.flat(opened, lambda f, x=x, y=y, a=a, i=i, born=born, size=size: ((x, y, 48 + 3.0 * i), q_mul(LEAN, q_axis("z", a)), (size(f), 1.35 * min(1.3, size(f)), 1), born <= f < 45), k=k * 1.45, draw=lambda f, born=born: 0 if f - born < 2 else 1 if f - born < 6 else 2 + (f // 5) % 2)
        for j in range(3):                                                         # as they burst: splinters in the same five colours
            s = (20 - 4 * j, 6, 6)
            b = math.radians(a) + (0 if j else math.pi) + rnd(3 * i + j, 9, -0.5, 0.5)
            r.blocks([Box((0, 0, 0), s, matter(s, ramp, 4 + j, base=0.60, rise=0.1, planes=None, rim=0.26))], thrown((x, y, 46), (rnd(3 * i + j, 11, 2.0, 4.6) * math.cos(b), rnd(3 * i + j, 12, 0.2, 2.2)), 2.2 + 3.4 * abs(math.sin(b)), 41, 66 + j, (300, 260, 500), 3))
    for i, (ramp, y, x, a, k) in enumerate(cuts):                                  # what drips out of each lies on the ground and glows
        drop_ = (7, 7, 7)
        r.blocks([Box((0, 0, 0), drop_, lit(drop_, ramp, 5 + i, 0.72))], thrown((x + 12 * math.cos(2.3 * i), y - 10, 52), (rnd(i, 41, -1.4, 1.4), rnd(i, 42, 0.2, 1.6)), 0.4, 7 * i + 4, 70 + i, (120, 90, 200), 3.5))
    star_ = M.flash(BLOOD, 30, 13, 6)
    r.flat(star_, lambda f: ((2, 84, 58), q_mul(LEAN, q_axis("z", 3 * f)), line((40, 0.4), (44, 1.9), (52, 1.5), (58, 0.1))(f), 40 <= f < 58), k=2.2)
    return r


def _course(seed, base=0.40):
    """Dressed stone, joints dark, its upper edges worn."""
    def paint(s):
        return matter(s, ROCK, seed, base=base, rise=0.12, planes=(14.0, 0.09), rim=0.28, grain=0.07, spots=(5.0, 0.16, -0.08))
    return paint


def wall_falls():
    """The wall falls: a stretch of it as high as a gate and as wide as whoever stands before it, battlements and all; it sets out from before the band, tips, slowly and then all at once, comes down on him, and breaks into its stones."""
    r = Live("Wall_Falls", 100, 256)
    down = 27
    tilt = line((0, 0), (5, -5), (10, 0), (16, 16), (21, 42), (down, 88), (down + 1, 88))
    foot = np.array((-96.0, 0, 0))
    rushes = line((0, -236), (7, -216), (16, -112), (21, -42), (down, 0))                # it sets out from where it stood before the band
    stones = []
    for row in range(4):
        h = 38
        for j, (z, w) in enumerate(((-29, 58), (29, 58)) if row % 2 == 0 else ((-44, 30), (0, 58), (44, 30))):
            stones.append((np.array((0.0, 20 + 39 * row, z)), (26 + (row + j) % 2 * 3, h, w - 1)))
    stones += [(np.array((0.0, 20 + 39 * 4 - 6, z)), (28, 28, 26)) for z in (-42, 0, 42)]
    for i, (at, s) in enumerate(stones):
        paint = _course(3 + i % 3, 0.36 + 0.05 * (i % 3))(s)
        out_ = (rnd(i, 21, 0.4, 2.4), rnd(i, 22, -1.5, 1.5) + at[2] / 60.0)
        hop, spin_ = rnd(i, 23, 1.6, 4.2), (rnd(i, 24, -200, 200), rnd(i, 25, -90, 90), rnd(i, 26, -260, 60))
        q0 = q_axis("z", -88)
        lies = foot + turned(q0, at) + np.array((0, 0, 0))
        after = thrown(tuple(lies + (0, 12, 0)), out_, hop, down, 92 + i % 6, spin_, min(s) / 2.0)

        def play(f, at=at, after=after, i=i):
            if f < down:
                q = q_axis("z", -tilt(f))
                return tuple(foot + turned(q, at) + (rushes(f), 0, 0)), q, 1.0, True
            p, q, k, there = after(f)
            return p, q_mul(q if q is not None else QI, q0), k, there
        r.blocks([Box((0, 0, 0), s, paint, None, False, False, ROUND)], play)
    puff = M.dust(D.DUST, 72, 48, 7, 4)
    for i, (x, z, k, born) in enumerate(((-300, 40, 1.8, 0), (-210, 50, 2.0, 12), (-20, 52, 2.4, down), (50, 44, 2.6, down + 1), (20, -40, 2.4, down + 2))):
        r.flat(puff, lambda f, x=x, z=z, k=k, born=born: (standing(k, 48, x, z), None, 1.0, born <= f < born + 34), k=k, draw=lambda f, born=born: min(6, max(0, f - born) * 7 // 34))
    r.flat(M.cracks(104, 50, 9), lying((0, 1.2, 0), line((down, 0.2), (down + 4, 1.1), (down + 8, 1), (88, 1), (99, 0))), k=1.7, rest=LIE)
    return r


def slab_tips():
    """The ground tips: a slab of it as large as a cart breaks loose under whoever stands there, is flung up at one end like a lever and throws him over the other, and drops back with a jolt."""
    r = Live("Slab_Tips", 74, 512)
    r.flat(M.cracks(104, 50, 11), lying((0, 1.2, 0), line((0, 0.2), (4, 1.12), (8, 1), (60, 1), (73, 0))), k=1.75, rest=LIE)
    size = (150, 28, 128)
    soil = matter(size, SOIL, 3, base=0.27, planes=(14.0, 0.12), rise=0.12, rim=0.26, grain=0.07, spots=(5.0, 0.20, -0.10))
    top_ = (144, 9, 122)
    turf = matter(top_, ["#1b2010", "#36401c", "#58682a", "#7e9238", "#a8bc52", "#d4e08c", "#ffffff"], 9, base=0.36, planes=(9.0, 0.09), rim=0.22, grain=0.12, spots=(6.0, 0.24, 0.10))
    tilt = line((0, 0), (3, 10), (8, 58), (12, 50), (22, 52), (31, 4), (34, 10), (38, 2), (60, 2), (72, 2))
    lift = line((0, -10), (3, 0), (8, 16), (22, 12), (31, -8), (34, -3), (38, -9), (58, -10), (72, -34))

    def play(f):                                                                   # it turns about its far edge
        a = math.radians(tilt(f))
        hinge = np.array((74.0, lift(f), 0))
        return tuple(hinge + (-75 * math.cos(a), 75 * math.sin(a), 0)), q_axis("z", -tilt(f)), 1.0, f < 72
    r.blocks([Box((0, 0, 0), size, soil, None, False, False, ROUND), Box((0, 16, 0), top_, turf, None, False, False)], play)
    for i in range(3):                                                             # what flings it up: teeth of rock under its near end
        turn = q_mul(q_axis("z", 12), q_axis("y", 40 * i))
        high = line((1, -1.05), (6, 0.12), (9, 0), (22, 0), (32, -1.05))
        way = turned(turn, (0, 1.0, 0))
        z = (-34, 2, 36)[i]
        tall = (92, 116, 84)[i]
        r.blocks(spire(tall, 34, 5 + i, turn=turn, ramp=ROCK, base=0.34, two=False, glow=False, planes=(8.0, 0.12), rim=0.26, grain=0.05, blocks=2), lambda f, z=z, tall=tall, high=high, way=way: (tuple(np.array((-60, -3, 1.2 * z)) + way * tall * high(f)), None, 1.0, 1 <= f < 32))
    for i in range(10):
        s = [(17, 14, 15), (12, 11, 12), (9, 9, 8), (14, 10, 11)][i % 4]
        r.blocks([lump(s, 3 + i % 4, SOIL if i % 2 else ROCK, base=0.40)], thrown((rnd(i, 51, -60, -20), 10, -46 + 10 * i), (rnd(i, 53, -0.4, 3.2), rnd(i, 54, -0.9, 1.1)), rnd(i, 55, 4.6, 8.0), 2 + i % 3, 62 + i, (380, 60, 260), s[1] / 2.0))
    puff = M.dust(D.DUST, 72, 48, 7, 4)
    for i, (x, z, k, born) in enumerate(((-50, 40, 2.1, 1), (10, 54, 2.4, 30), (-40, -30, 2.0, 31))):
        r.flat(puff, lambda f, x=x, z=z, k=k, born=born: (standing(k, 48, x, z), None, 1.0, born <= f < born + 32), k=k, draw=lambda f, born=born: min(6, max(0, f - born) * 7 // 32))
    return r


def earth_rolls():
    """A tremor: a swell runs through the ground from him under both their ranks, seven blocks long; slabs are thrown up on their edges as it goes by, row after row, and drop back behind it."""
    r = Live("Earth_Rolls", 78, 256)
    size = (54, 20, 62)
    soil = matter(size, SOIL, 3, base=0.27, planes=(12.0, 0.12), rise=0.12, rim=0.26, grain=0.07, spots=(4.0, 0.18, -0.10))
    top_ = (48, 6, 56)
    turf = matter(top_, SOIL, 9, base=0.44, planes=(9.0, 0.09), rim=0.24, grain=0.10, spots=(6.0, 0.24, 0.12))
    rows = 8
    for row in range(rows):
        x, born = -30 + 62 * row, 1 + 4 * row
        for side in (0, 1):
            z = (-36 if side else 36) + 12 * ((row % 2) * 2 - 1)
            wide = 1.0 + 0.10 * (row % 3)
            b = born + 1 * side
            tilt = line((b, 0), (b + 5, 64), (b + 9, 50), (b + 16, 52), (b + 22, 4), (b + 25, 13), (b + 29, 5), (90, 5))
            lift = line((b, -22), (b + 5, 26), (b + 9, 16), (b + 16, 18), (b + 22, -7), (b + 25, 1), (b + 29, -6), (b + 34, -30))

            def play(f, x=x, z=z, tilt=tilt, lift=lift, b=b, side=side, wide=wide):
                a = math.radians(tilt(f))
                return (x - 27 + 27 * math.cos(a), lift(f) + 27 * math.sin(a), z), q_mul(q_axis("y", 8 if side else -7), q_axis("z", tilt(f))), (1, 1, wide), b <= f < b + 34
            r.blocks([Box((0, 0, 0), size, soil, None, False, False, ROUND), Box((0, 11, 0), top_, turf, None, False, False)], play)
    for i in range(6):
        s = [(17, 14, 15), (11, 11, 12), (13, 10, 11)][i % 3]
        r.blocks([lump(s, 3 + i % 4, SOIL if i % 2 else ROCK, base=0.40)], thrown((20 + 70 * i, 10, rnd(i, 52, -40, 40)), (rnd(i, 53, 0.4, 2.4), rnd(i, 54, -0.8, 0.8)), rnd(i, 55, 4.0, 6.8), 6 + 5 * i, 66 + i, (380, 60, 260), s[1] / 2.0))
    puff = M.dust(D.DUST, 72, 48, 7, 4)
    for i in range(4):
        x, z, k, born = 10 + 110 * i, 44 - 20 * (i % 2), 2.1, 4 + 7 * i
        r.flat(puff, lambda f, x=x, z=z, k=k, born=born: (standing(k, 48, x, z), None, 1.0, born <= f < born + 30), k=k, draw=lambda f, born=born: min(6, max(0, f - born) * 7 // 30))
    return r


def ripple():
    """A ripple: a round wave of green light sets out from her feet and runs out over the whole field, under friend and foe, as high as a knee, sparks of gold over it; a second one follows."""
    r = Live("Ripple", 72, 256)
    n = 18
    long_ = 62
    s = (long_, 26, 16)
    wave = matter(s, D.MINT, 3, base=0.24, rise=0.44, planes=(11.0, 0.10), rim=0.10, grain=0.03, sides=0.6)
    for ring_, (born, end, many, tall) in enumerate(((0, 52, n, 1.0), (12, 66, 10, 0.72))):
        far = lambda f, born=born, end=end: 26 + 620 * ((f - born) / float(end - born)) ** 0.92
        for i in range(many):
            a = TAU * (i + 0.5 * ring_) / many

            def play(f, a=a, born=born, end=end, far=far, tall=tall, many=many, i=i):
                g = min(1.0, max(0.0, (f - born) / float(end - born)))
                rad = far(max(born, f))
                arc = TAU * rad / many / long_ * (1.04 if many == n else 0.62)
                high = tall * min(1.0, 5 * g) * (1.25 - 0.95 * g) * (1 + 0.18 * math.sin(TAU * (3 * g + i / 3.7)))
                return (rad * math.cos(a), 9 * high, rad * math.sin(a)), q_mul(q_axis("y", 90 - math.degrees(a)), q_axis("x", 20)), (min(4.0, max(0.1, arc)), max(0.03, high), 1.0), born <= f < end
            r.blocks([Box((0, 0, 0), s, wave, None, False, True, ROUND)], play)
    w = 72
    d = D.Ink(w, w)
    rr = np.hypot(d.X - 36, d.Y - 36)
    q = d.turn(36, 36)
    d.lay((rr < 34) & (rr > 30.5), 4)
    d.lay((rr < 27) & (rr > 25) & ((q * 16) % 1 < 0.6), 3)
    d.lay((rr < 22) & (np.abs((q * 8) % 1 - 0.5) < 0.24 * (1 - rr / 24.0) + 0.05), 3)
    d.contour(1, 0)
    bloom = pics(d, D.MINT)
    r.flat(bloom, lambda f: ((0, 1.6, 0), q_mul(q_axis("y", 1.2 * f), LIE), line((0, 0.2), (6, 1.15), (12, 1.0), (40, 1.1), (56, 0.05))(f), f < 56), k=2.6, rest=LIE, both=True)
    for i in range(9):
        a = TAU * i / 9 + 0.2
        r.blocks([mote(D.LIGHT, 7)], lambda f, a=a, i=i: (((40 + 10.6 * f) * math.cos(a), 24 + 14 * math.sin(f / 6.0 + i), (40 + 10.6 * f) * math.sin(a)), CORNER, 1 - ease(34, 52, f), f < 52))
    return r


def ram_head():
    """A battering ram: a ram's head of bronze as large as a man bursts out of his shield, horns curled, and drives them back; it stands a moment, rings, and breaks into plates."""
    r = Live("Ram_Head", 62, 256)
    old = ["#1c0f0a", "#40230f", "#744217", "#a96a22", "#d59a3a", "#f2cc72", "#fff3cc"]                 # (bronze that has stood outdoors)
    bronze = lambda s, seed, base=0.42: matter(s, old, seed, base=base, rise=0.22, planes=(11.0, 0.10), rim=0.30, grain=0.07)
    horn = lambda s, seed: matter(s, ["#17131c", "#332a33", "#5a4b4c", "#8b7667", "#bba586", "#e2d2ad", "#fbf6e2"], seed, base=0.44, rise=0.24, planes=(5.0, 0.16), rim=0.26, grain=0.05)
    x = line((0, -190), (5, -54), (8, -36), (12, -48), (30, -44), (60, -44))              # (its brow at the body, the rest of it on his side)
    big = line((0, 0.6), (5, 1.16), (10, 1.0), (30, 1.0))
    shiver = lambda f: 2.4 * math.sin(2.6 * f) * (6 <= f < 24) * (1 - (f - 6) / 18.0)
    y0, z0 = 84, 26
    broke = 32
    parts = [((-8, 6, 0), (50, 58, 50), 3, 0, None), ((26, 4, 0), (44, 42, 40), 4, 0.04, -8), ((54, -10, 0), (34, 34, 32), 5, 0.10, -8), ((30, 26, 0), (46, 10, 30), 6, 0.20, -14), ((-34, -12, 0), (22, 62, 56), 7, -0.10, None)]
    parts = [(np.array(at, float), s, bronze(s, seed, 0.42 + up), q_axis("z", a) if a else QI) for at, s, seed, up, a in parts]
    curl = []
    a, far = 66.0, 41.0
    for i in range(9):                                                             # over the brow, back, down, forward and up again, thinner and thinner
        thick = 26 - 2.0 * i
        step = 47 - 1.0 * i
        long_ = int(round(2 * far * math.tan(math.radians(step / 2.0)) + 0.42 * thick))
        s_ = (max(8, long_), int(thick), int(thick) - 3)
        curl.append((np.array((-14 + far * math.cos(math.radians(a)), 0 + far * math.sin(math.radians(a)), 34 + 1.6 * i)), s_, horn(s_, 8 + i % 3), q_axis("z", a + 90)))
        a += step
        far -= 3.3
    parts += curl + [(np.array((at[0], at[1], -at[2])), s, paint, q) for at, s, paint, q in curl[:4]]
    dark, fire = matter((9, 7, 6), COAL, 9, base=0.06, planes=None, rim=0.1), matter((12, 8, 5), D.HOT, 9, base=0.70, planes=None, rim=0.0)
    parts += [(np.array((31, 11, sz * 20.0)), (12, 8, 5), fire, q_axis("z", -18)) for sz in (1, -1)] + [(np.array((66, -10, sz * 14.5)), (9, 7, 6), dark, QI) for sz in (1, -1)]
    lean_ = q_mul(q_axis("y", -24), q_axis("x", -8))
    for i, (at, s, paint, q) in enumerate(parts):
        after = thrown(tuple(np.array((-44, y0, z0)) + turned(lean_, at)), (rnd(i, 31, -2.6, 2.6) + at[0] / 24.0, rnd(i, 32, -1.8, 2.2) + at[2] / 26.0), rnd(i, 33, 1.0, 4.6), broke, 53 + i % 7, (rnd(i, 34, -420, 420), 160, rnd(i, 35, -420, 420)), min(s) / 2.0)

        def play(f, at=at, q=q, after=after):
            if f < broke:
                k = big(f)
                return tuple(np.array((x(f), y0 + shiver(f), z0)) + turned(lean_, at * k)), q_mul(lean_, q), k, True
            p, t, k, there = after(f)
            return p, q_mul(t if t is not None else QI, q_mul(lean_, q)), k, there
        r.blocks([Box((0, 0, 0), s, paint, None, False, paint is fire, ROUND)], play)
    puff = M.dust(D.DUST, 72, 48, 7, 4)
    for i, (x_, z, k, born) in enumerate(((-96, 36, 1.8, 1), (4, 52, 2.0, 5))):
        r.flat(puff, lambda f, x_=x_, z=z, k=k, born=born: (standing(k, 48, x_, z), None, 1.0, born <= f < born + 28), k=k, draw=lambda f, born=born: min(6, max(0, f - born) // 4))
    r.flat(M.flash(D.GOLD, 28, 13, 6), lambda f: ((36, y0 - 14, z0 + 26), q_mul(LEAN, q_axis("z", 4 * f)), line((4, 0.3), (7, 1.7), (12, 1.1), (17, 0.1))(f), 4 <= f < 17), k=2.0)
    return r


PROPS.update({"Steel_Whirl": steel_whirl, "Dread": dread, "Old_Wounds": old_wounds, "Wall_Falls": wall_falls, "Slab_Tips": slab_tips, "Earth_Rolls": earth_rolls, "Ripple": ripple, "Ram_Head": ram_head})


def arc_line(body=None):
    """A stretch of lightning from one body to the next: a jagged bolt with a white heart, there and gone and there another way."""
    r = Line("Line_Arc", 96, loop=24)
    for v, pts in enumerate((((0, 0, -50), (13, 8, -26), (-11, -7, -4), (12, -9, 22), (0, 0, 50)), ((0, 0, -50), (-12, 7, -28), (9, 12, 0), (-13, -6, 24), (0, 0, 50)))):
        parts = _bolt([np.array(p, float) for p in pts], 11, 11)
        fork = _bolt([np.array(pts[2], float), np.array(pts[2], float) + ((22, 16, 14) if v else (-24, 18, 12))], 6, 3)
        on = (0, 5, 10, 14, 19, 22) if v == 0 else (6, 9, 15, 18)
        r.blocks(parts + fork, still(0, 0, 0), shown=lambda t, on=on: any(a <= round(t * 24) < b for a, b in zip(on[::2], on[1::2])))
    return r


LINES["arc"] = arc_line


# ================================================================================================ 7. what was drawn flat and is seen often
def menhir(body=None):
    """A standing stone as high as his shoulder has come up out of the ground before him, moss on its head, a spiral cut into it that glows and dims."""
    r = Own("Menhir", loop=150, on=30, off=24)
    x0, z0 = 45, 6
    stone = lambda s, seed, base=0.36: matter(s, ROCK, seed, base=base, rise=0.22, planes=(16.0, 0.09), rim=0.28, grain=0.08, spots=(5.0, 0.14, -0.08))
    q = q_mul(q_axis("y", -14), q_axis("z", -4))
    parts = [Box((0, 30, 0), (40, 62, 26), stone((40, 62, 26), 3), None, False, False), Box((-2, 72, 0), (34, 36, 23), stone((34, 36, 23), 4, 0.40), q_axis("z", 5), False, False), Box((-4, 94, 0), (24, 14, 20), stone((24, 14, 20), 5, 0.46), q_axis("z", 11), False, False),
             Box((-4, 102, 0), (26, 6, 22), matter((26, 6, 22), ["#142016", "#26401e", "#476a28", "#749a36", "#a6c653", "#d8ea92", "#ffffff"], 6, base=0.42, rise=0.1, planes=(6.0, 0.10), rim=0.24, grain=0.12), q_axis("z", 11), False, False),
             Box((-22, 5, 6), (18, 12, 18), stone((18, 12, 18), 7, 0.30), q_axis("y", 30), False, False), Box((21, 4, 8), (16, 10, 15), stone((16, 10, 15), 8, 0.32), q_axis("y", -20), False, False)]
    rise = dict(on=lambda k, t: ((x0, -112 * (1 - D.out(min(1.0, 1.5 * k), 2.4)) + 5 * math.sin(math.pi * min(1.0, max(0.0, 2.2 * k - 1.1))), z0), q, 1.0, True), off=lambda k: ((x0, -120 * ease(0, 1, k), z0), q_mul(q, q_axis("z", 6 * math.sin(20 * k))), 1.0, k < 0.98))
    r.blocks(parts, still(x0, 0, z0), turn=lambda t: q, **rise)
    d = D.Ink(30, 40)
    pts = [(15 + (1.2 + 1.72 * a) * math.cos(1.25 * a), 15 + (1.2 + 1.72 * a) * math.sin(1.25 * a)) for a in np.linspace(0, 7.2, 40)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        d.lay(d.stroke(xa, ya, xb, yb, 1.5), 4)
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        d.lay(d.stroke(xa, ya, xb, yb, 0.6), 5)
    for x in (9, 15, 21):
        d.lay(d.stroke(x, 32, x, 37, 1.3), 4)
    d.contour(1, 0)
    rune = pics(d, D.GOLD)
    r.flat(rune, lambda t: tuple(np.array((x0, 0, z0)) + turned(q, (0, 50, 14.2))), k=0.98, rest=q, turn=lambda t: q, size=lambda t: 1.0 + 0.04 * math.sin(TAU * 2 * t), late=0.6, pop=1.4, off=lambda k: ((x0, 50, z0 + 14), q, 1 - k, k < 0.25))
    for i in range(3):
        g = lambda t, i=i: (t + i / 3.0) % 1.0
        r.blocks([mote(D.GOLD, 5)], lambda t, g=g, i=i: (x0 - 14 + 14 * i + 5 * math.sin(TAU * g(t)), 36 + 60 * g(t), z0 + 20), turn=lambda t: CORNER, size=lambda t, g=g: max(0.02, math.sin(math.pi * g(t))), late=0.6)
    return r


AMBER = ["#3a1606", "#74320a", "#b45c10", "#e58c1c", "#fbbd48", "#ffe59a", "#fffbe6"]
CLEAR = ["#1a2038", "#39466c", "#6478a4", "#97abd0", "#c6d4ec", "#eaf1fb", "#ffffff"]


def _gem(size, ramp, base=0.30, seed=3, cut=None):
    """A die's body: blocks turned through one another, so that it has as many faces as a die has."""
    out = []
    for i, (k, q) in enumerate(((1.0, CORNER), (0.95, q_mul(q_axis("y", 45), q_axis("x", 45))), (0.97, q_mul(q_axis("y", 20), q_axis("x", 70))), (0.93, q_mul(q_axis("z", 45), q_axis("y", 25))))):
        e = int(round(size * k))
        out.append(Box((0, 0, 0), (e, e, e), matter((e, e, e), ramp, seed + 5 * i, base=base, rise=0.10, planes=(9.0, 0.09), rim=0.34, grain=0.02), q, False, True, ROUND))
    return out


def die(body=None):
    """A die of twenty hangs open over his head, a body of amber with a pale face, its number up; there is one of it for each of the twenty."""
    import casts6
    import worn4
    r = Own("Die", loop=120, on=32, off=20, steps=20)
    y0 = 58
    bob = lambda t: np.array((0, y0 + 3 * math.sin(TAU * t), 0))
    tilt = q_axis("x", -30)
    roll = lambda k: q_mul(q_axis("z", -540 * (1 - ease(0, 0.62, k))), q_axis("y", 260 * (1 - ease(0, 0.62, k))))
    drop = lambda k: np.array((-26 * (1 - ease(0, 0.6, k)), 54 * (1 - ease(0, 0.6, k)) + 13 * abs(math.sin(math.pi * min(1.0, max(0.0, (k - 0.55) / 0.40)))) * (k < 0.95), 0))
    grow = lambda k: min(1.0, 0.35 + 2.2 * k)
    r.blocks(_gem(37, AMBER), lambda t: tuple(bob(t)), turn=lambda t: q_axis("y", 5 * math.sin(TAU * t)), on=lambda k, t: (tuple(bob(t) + drop(k)), roll(k), grow(k), True), off=lambda k: (tuple(bob(0) + (0, 24 * k, 0)), q_axis("y", 120 * k), (1 + 0.3 * k) * (1 - ease(0.35, 1, k)), k < 0.97))
    r.flat(casts6.die_face(22), lambda t: tuple(bob(t) + turned(tilt, (0, -3, 27))), k=1.28, rest=tilt, on=lambda k, t: (tuple(bob(t) + drop(k) + turned(tilt, (0, -3, 27))), tilt, max(0.02, ease(0.45, 0.62, k)), k > 0.45), off=lambda k: (tuple(bob(0) + (0, 24 * k, 0) + turned(tilt, (0, -3, 27))), tilt, 1 - ease(0.35, 1, k), k < 0.9))
    p = r.flat(worn4.number_pics(), lambda t: tuple(bob(t) + turned(tilt, (0, -5.5, 30))), k=2.15, rest=tilt, beats=1, frame=lambda b: (r.now - 1) % 20, on=lambda k, t: (tuple(bob(t) + drop(k) + turned(tilt, (0, -5.5, 30))), tilt, max(0.02, ease(0.45, 0.62, k)), k > 0.45), off=lambda k: (tuple(bob(0) + (0, 24 * k, 0) + turned(tilt, (0, -5.5, 30))), tilt, 1 - ease(0.35, 1, k), k < 0.9))
    star_ = glint(D.LIGHT, 8, 1.5)
    r.flat(star_, lambda t: (25, y0 + 24, 20), k=1.5, size=lambda t: max(0.02, math.sin(TAU * t) ** 3), late=0.6)
    return r


def cracked_die(body=None):
    """Its die is broken: a die of slate with a pale face hangs over its head, split down the middle through its twenty, red light in the gap; splinters fall out of it."""
    import casts6
    import worn4
    r = Own("Cracked_Die", loop=120, on=30, off=22)
    y0 = 58
    slate = ["#0e0f1a", "#1f2136", "#353a5a", "#525a84", "#7c86b0", "#b0b9d8", "#e8ecfa"]
    parts = _gem(37, slate, 0.24)
    slant = math.radians(14)
    split = lambda x, y: x * math.cos(slant) + y * math.sin(slant) + 2.4 * np.sin(y / 3.6)
    face = casts6.die_face(24).copy()
    for k, tone in (((255, 246, 214), "#e9e2d0"), ((246, 214, 120), "#b7b0ac"), ((190, 120, 30), "#6d6878")):      # its light is out
        near = (np.abs(face[..., :3].astype(int) - np.array(k)).sum(-1) < 90) & (face[..., 3] > 0)
        face[near, :3] = tuple(int(tone[i:i + 2], 16) for i in (1, 3, 5))
    n = np.repeat(np.repeat(worn4.number_pics()[19], 2, 0), 2, 1)
    h, w = n.shape[:2]
    y_, x_ = face.shape[0] // 2 - h // 2 + 3, face.shape[1] // 2 - w // 2
    there = n[..., 3] > 0
    face[y_:y_ + h, x_:x_ + w][there] = n[there]
    fy, fx = np.mgrid[0:face.shape[0], 0:face.shape[1]]
    fx, fy = fx - face.shape[1] / 2.0 + 0.5, face.shape[0] / 2.0 - 0.5 - fy
    tilt = q_axis("x", -30)

    def half(side):
        def cut(box):
            r_ = B.q_to_mat(box.rot)[:3, :3]

            def paint(face_, w, h, frame=None):
                img = box.paint(face_, w, h, frame).copy()
                p, _n = H.places(box.size, face_, w, h)
                v = np.asarray(p, float) @ r_.T
                x = split(v[..., 0], v[..., 1])
                img[(x * side) < 0.8, 3] = 0
                img[(np.abs(x) < 3.0) & (img[..., 3] > 0), :3] = np.array(M.tones(BLOOD, np.array([0.55])))[0].round().astype(np.uint8)
                return img
            return Box(box.at, box.size, paint, box.rot, False, True, ROUND)
        return [cut(b) for b in parts]
    for side in (-1, 1):
        apart = lambda t, side=side: np.array((side * (6.0 + 1.3 * math.sin(TAU * 2 * t)), y0 + side * 2.0 + 2.5 * math.sin(TAU * t), 0))
        tip = lambda t, side=side: q_axis("z", side * -8 + 2 * math.sin(TAU * t))
        whole = lambda k: ease(0.42, 0.62, k)
        way = lambda k, t, side=side, apart=apart: np.array((0, y0, 0)) * (1 - whole(k)) + apart(t) * whole(k) + np.array((0, 50 * (1 - D.out(min(1.0, 2.4 * k), 2)), 0))
        spin = lambda k, t, tip=tip: q_mul(q_axis("z", 200 * (1 - ease(0, 0.4, k))), tip(t) if k > 0.42 else QI)
        falls = lambda k, side=side: np.array((side * (6 + 34 * k), y0 + 14 * k - 90 * k * k, 0))
        r.blocks(half(side), lambda t, apart=apart: tuple(apart(t)), turn=tip, on=lambda k, t, way=way, spin=spin: (tuple(way(k, t)), spin(k, t), min(1.0, 0.4 + 2 * k), True), off=lambda k, side=side, falls=falls: (tuple(falls(k)), q_axis("z", side * -160 * k), 1 - ease(0.5, 1, k), k < 0.97))
        mine = face.copy()
        mine[(split(fx, fy - 3) * side) < 0.5, 3] = 0
        front = lambda t, tip=tip, apart=apart: apart(t) + turned(q_mul(tip(t), tilt), (0, -3, 28))
        r.flat(mine, lambda t, front=front: tuple(front(t)), k=1.24, rest=tilt, turn=lambda t, tip=tip: q_mul(tip(t), tilt), on=lambda k, t, way=way, spin=spin: (tuple(way(k, t) + turned(q_mul(spin(k, t), tilt), (0, -3, 28))), q_mul(spin(k, t), tilt), min(1.0, 0.4 + 2 * k), True),
               off=lambda k, side=side, falls=falls: (tuple(falls(k) + (0, 0, 26)), q_mul(q_axis("z", side * -160 * k), tilt), 1 - ease(0.5, 1, k), k < 0.9))
    glow = Box((0, 0, 0), (7, 44, 26), lit((7, 44, 26), BLOOD, 5, 0.50), q_axis("z", 14), False, True, ROUND)
    r.blocks([glow], lambda t: (0, y0 + 2.5 * math.sin(TAU * t), -5), size=lambda t: (1.0 + 0.4 * math.sin(TAU * 3 * t), 0.86, 0.86), late=0.5, pop=1.5, off=lambda k: ((0, y0, -5), QI, 1 - k, k < 0.3))
    for i in range(4):
        g = lambda t, i=i: (t + 0.25 * i) % 1.0
        s = (7, 9, 5)
        r.blocks([Box((0, 0, 0), s, matter(s, slate, 7 + i % 2, base=0.5, rim=0.3, planes=None))], lambda t, g=g, i=i: (-9 + 6 * i, y0 - 18 - 58 * g(t) ** 1.7, 12), turn=lambda t, i=i: q_mul(q_axis("z", 360 * t + 60 * i), q_axis("x", 360 * t)), size=lambda t, g=g: max(0.02, min(1.0, 5 * g(t), 4 * (1 - g(t)))), late=0.5)
    return r


def bomb(body=None):
    """A slow fuse: an iron bomb sits on its head, black and round, rivets on it, fire in its seams, its fuse spitting; in three sizes: the more it was struck, the larger and the hotter."""
    r = Own("Bomb", loop=96, on=30, off=16, steps=3)
    big = 44
    core = (32, 32, 32)

    def ball(hot):
        crust = lambda s, seed: matter(s, ["#0b0a10", "#1a1822", "#2f2c3a", "#4c485a", "#757084", "#aaa6b8", "#e6e2ee"], seed, base=0.24, rise=0.26, planes=(9.0, 0.07), rim=0.30, grain=0.04, glow=(D.HOT, 9.0, 0.075, 0.24, 0.74) if hot else None)
        side, mid, top = crust((big, 32, 32), 3), crust((38, 38, 38), 7), crust((32, big, 32), 4)
        return [Box((0, 0, 0), (big, 32, 32), side, None, False, True, ROUND), Box((0, 0, 0), (big, 32, 32), side, q_axis("y", 90), False, True, ROUND), Box((0, 0, 0), (32, big, 32), top, None, False, True, ROUND), Box((0, 0, 0), (38, 38, 38), mid, q_axis("y", 45), False, True, ROUND)]
    band, cap, fuse, shine = (48, 7, 26), (15, 9, 15), (5, 17, 5), (11, 5, 3)
    dress = [Box((0, 0, 0), band, matter(band, BRASS, 8, base=0.30, rise=0.1, rim=0.30, planes=None, grain=0.05), None, False, True, ROUND), Box((0, 24, 0), cap, matter(cap, IRON, 9, base=0.44, rim=0.36, planes=None)), Box((4, 35, 0), fuse, _twist(D.WOOD, 4, 5.0), q_axis("z", -22), False, True), Box((-9, 11, 17), shine, lit(shine, IRON, 5, 0.92), q_axis("z", 24))]
    cool, hot, spark = ball(False), ball(True), glint(D.HOT, 11, 1.7)
    for step, grow in ((1, 0.78), (2, 1.0), (3, 1.28)):
        quick = (1, 2, 4)[step - 1]
        y = 17 + grow * big / 2.0
        r.blocks((hot if step == 3 else cool) + dress, lambda t, y=y, quick=quick: (0, y + 1.2 * math.sin(TAU * quick * t), 0), turn=lambda t, step=step, quick=quick: q_mul(q_axis("y", 24), q_axis("z", 3.0 * step * math.sin(TAU * quick * t))), size=lambda t, step=step, quick=quick, grow=grow: grow * (1 + (0.02, 0.05, 0.09)[step - 1] * math.sin(TAU * quick * t)), least=step, most=step, comes=(0, 60, 0), rises=0.5, pop=1.3)
        tip = (12 * grow, y + 46 * grow, 6)
        r.flat(spark, lambda t, tip=tip: tip, k=1.6, turn=lambda t: q_mul(LEAN, q_axis("z", 90 * ((6 * t) % 1.0))), size=lambda t, grow=grow: grow * (0.8 + 0.35 * math.sin(TAU * 8 * t)), late=0.3, least=step, most=step)
    return r


def pins(body=None):
    """Arrows that stay in it: ash and steel, red vanes and white, each at the slant it came at, one for each, up to nine; they quiver as it breathes."""
    r = Own("Pins", loop=120, on=20, off=20, steps=9)
    r.first = 9
    shaft_, vane = (5, 5, 46), (1, 27, 20)                                            # (two vanes that cross in the shaft: they read as four)
    wood = matter(shaft_, OAK, 3, base=0.52, rise=0.1, planes=(9.0, 0.08), rim=0.24, grain=0.06)
    cut = lambda face, w, h: (np.minimum(np.add.outer(np.arange(h), np.arange(w)), np.add.outer(np.arange(h)[::-1], np.arange(w))) < 6) if w > 6 and h > 6 else np.zeros((h, w), bool)
    red, pale = matter(vane, VANE, 4, base=0.40, rise=0.06, planes=None, rim=0.1, grain=0.06, cut=cut), matter(vane, VANE, 5, base=0.72, rise=0.06, planes=None, rim=0.1, grain=0.06, cut=cut)
    where = ((2, 6, -22, 8), (-17, -14, -30, -12), (16, -8, -14, 14), (-9, 24, -36, 26), (13, 24, -20, 32), (-24, 8, -44, 4), (2, -26, -18, -20), (25, 8, -4, 10), (-20, 32, -40, 38))
    for i, (x, y, yaw, pitch) in enumerate(where):
        q = q_mul(q_axis("y", yaw), q_axis("x", -pitch))                              # its own +Z points out of the body, at the eye and to a side
        parts = [Box((0, 0, 21), shaft_, wood, q_axis("z", 45), False, False, ROUND)] + [Box((0, 0, 33), vane, red if v == 0 else pale, q_axis("z", 45 + 90 * v), False, False, ("left", "right")) for v in range(2)]
        r.blocks(parts, still(x, y, -4), turn=lambda t, q=q, i=i: q_mul(q, q_mul(q_axis("x", 1.6 * math.sin(TAU * (2 * t + i / 5.0))), q_axis("y", 1.4 * math.sin(TAU * (t + i / 4.0))))), least=i + 1, late=0.05 * i, comes=tuple(turned(q, (0, 0, 60))), rises=0.4, pop=1.15)
    return r


def home(body=None):
    """A home fire: a cottage no larger than a head stands in the air over whoever burns, its windows lit, smoke from its chimney; whenever the fire bites, a flame of its hearth goes to a friend."""
    r = Own("Hearth", loop=132, on=30, off=20)
    y0 = 40
    bob = lambda t: np.array((0, y0 + 2.5 * math.sin(TAU * t), 0))
    way = lambda t: q_mul(q_axis("x", -14), q_axis("y", 24 + 7 * math.sin(TAU * t)))
    wall = lambda s, seed: matter(s, ["#3a2018", "#6e4630", "#a87c54", "#d6b184", "#f0dab0", "#fdf3da", "#ffffff"], seed, base=0.26, rise=0.14, planes=(9.0, 0.06), rim=0.20, grain=0.06)
    roof = lambda s, seed: matter(s, CLOTH, seed, base=0.36, rise=0.12, planes=(6.0, 0.13), rim=0.30, grain=0.05)
    beam = lambda s, seed: matter(s, OAK, seed, base=0.30, rise=0.1, planes=None, rim=0.24, grain=0.05)
    warm = lambda s: matter(s, D.HOT, 9, base=0.66, rise=0.14, planes=None, rim=-0.08)
    parts = [Box((0, 0, 0), (36, 24, 28), wall((36, 24, 28), 3)), Box((0, 17, 0), (24, 12, 27), wall((24, 12, 27), 4))]
    parts += [Box((sx * 13, 19, 0), (32, 6, 36), roof((32, 6, 36), 5), q_axis("z", sx * -38)) for sx in (1, -1)]
    parts += [Box((-11, 30, -5), (9, 22, 9), matter((9, 22, 9), ROCK, 6, base=0.44, planes=None, rim=0.3, grain=0.07)), Box((0, -14, 0), (42, 6, 34), matter((42, 6, 34), SOIL, 7, base=0.38, planes=None, rim=0.24, grain=0.09))]
    parts += [Box((8, -4, 14.6), (10, 17, 3), beam((10, 17, 3), 8)), Box((-8, 1, 14.6), (12, 11, 2), warm((12, 11, 2))), Box((18.6, 1, 0), (2, 11, 12), warm((2, 11, 12))), Box((0, 17, 14.2), (7, 7, 2), warm((7, 7, 2)), q_axis("z", 45))]
    r.blocks(parts, lambda t: tuple(bob(t)), turn=way, comes=(0, 50, 0), pop=1.35, off=lambda k: (tuple(bob(0) + (0, 16 * k, 0)), q_mul(way(0), q_axis("y", 90 * k)), 1 - ease(0.3, 1, k), k < 0.97))
    for i in range(3):
        g = lambda t, i=i: (t + i / 3.0) % 1.0
        e = 11 - i
        r.blocks([Box((0, 0, 0), (e, e, e), matter((e, e, e), D.DUST, 5 + i, base=0.56, rise=0.2, planes=None, rim=0.05, grain=0.05))], lambda t, g=g: tuple(bob(t) + turned(way(t), (-11, 42, -5)) + (7 * math.sin(TAU * 0.6 * g(t)), 34 * g(t), 0)), turn=lambda t, i=i: q_axis("y", 40 * i), size=lambda t, g=g: max(0.02, (0.5 + 0.8 * g(t)) * min(1.0, 3 * (1 - g(t)))), late=0.4)
    glow = M.flash(D.HOT, 24, 12, 5)
    r.flat(glow, lambda t: tuple(bob(t) + (0, 4, -22)), k=2.0, turn=lambda t: q_mul(LEAN, q_axis("z", 24 * math.sin(TAU * t))), size=lambda t: 0.80 + 0.10 * math.sin(TAU * 4 * t), late=0.3)
    return r


def lion(body=None):
    """A brave face: a lion's mane of gold stands about his head, brow and ears over it, two fangs; it shivers as if it growled."""
    r = Own("Lion", loop=120, on=30, off=20)
    gold = lambda s, seed, base=0.34: matter(s, BRASS, seed, base=base, rise=0.24, planes=(8.0, 0.09), rim=0.30, grain=0.04)
    amber = lambda s, seed, base=0.36: matter(s, AMBER, seed, base=base, rise=0.24, planes=(8.0, 0.10), rim=0.26, grain=0.05)
    growl = lambda t: 1.2 * math.sin(TAU * 12 * t) * (0.55 < t < 0.80)
    long_, short = (19, 34, 10), (16, 25, 9)
    for ring_, (count, far, s, paint, z, late) in enumerate(((11, 31, long_, amber(long_, 3), -9, 0.10), (10, 24, short, gold(short, 5), -2, 0.22))):
        for i in range(count):
            a = 360.0 * (i + 0.5 * ring_) / count
            if 150 < a < 210:                                                     # open under his chin
                continue
            q = lambda t, a=a, i=i: q_mul(q_mul(q_axis("x", -16), q_axis("z", a + 3 * math.sin(TAU * (t + 0.13 * i)))), q_axis("x", -16))
            r.blocks([Box((0, 0, 0), s, paint)], lambda t, a=a, q=q, far=far, z=z: tuple(turned(q_mul(q_axis("x", -16), q_axis("z", a)), (0, far + growl(t), z)) + np.array((0, 5, 0))), turn=q, late=late + 0.02 * i, pop=1.5, rises=0.4, goes=(0, 0, 0))
    brow = [Box((0, 0, 0), (36, 10, 13), gold((36, 10, 13), 7, 0.42)), Box((-10, 6, 6), (12, 6, 8), amber((12, 6, 8), 8, 0.20), q_axis("z", 16)), Box((10, 6, 6), (12, 6, 8), amber((12, 6, 8), 8, 0.20), q_axis("z", -16)), Box((0, -2, 9), (13, 9, 9), amber((13, 9, 9), 9, 0.16)),
            Box((-20, 13, -4), (13, 14, 8), gold((13, 14, 8), 10, 0.38), q_axis("z", 24)), Box((20, 13, -4), (13, 14, 8), gold((13, 14, 8), 10, 0.38), q_axis("z", -24)), Box((-9, -9, 9), (5, 11, 5), matter((5, 11, 5), BONE, 11, base=0.5, planes=None, rim=0.2)), Box((9, -9, 9), (5, 11, 5), matter((5, 11, 5), BONE, 11, base=0.7, planes=None, rim=0.2))]
    r.blocks(brow, lambda t: (0, 23 + growl(t), 12), turn=lambda t: q_axis("x", -20), comes=(0, 40, 0), pop=1.3, late=0.3)
    return r


def _aqua(name):
    """The plate of a shield that drinks: deep green water in a rim of bronze, a drop on it."""
    import wards6 as W6

    class Drinks(W6.Heater):
        def __init__(self, own):
            keep, W6.LIGHT = W6.LIGHT, [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in ("#5a3a10", "#0c4a5a", "#137a86", "#2cb4a8", "#7ae4c0", "#d4fbe4", "#ffffff")]
            try:
                super().__init__(own)
            finally:
                W6.LIGHT = keep

        def sun(self, x, y):
            """A drop: how far inside it, texels."""
            low = 10.5 - np.hypot(x, y + 5.0)
            up = np.minimum((19.0 - y) * 0.46 - np.abs(x), y + 5.0)
            return np.maximum(low, up)
    return Drinks(name)


def soak(tail=""):
    """Soak: the shield is water in bronze, deep green, a drop on each plate; what strikes it is drunk up and runs into him as light."""
    import wards6 as W6
    aqua = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in ("#0a3040", "#0c4a5a", "#137a86", "#2cb4a8", "#7ae4c0", "#d4fbe4", "#ffffff")]
    return W6.Shield("Soak", _aqua, W6.AROUND[tail], chips=(aqua, True), seed=43)


WORN.update({
    "menhir": (menhir, "feet", False), "die": (die, "head", False), "cracked die": (cracked_die, "head", False), "bomb": (bomb, "head", False), "pins": (pins, "body", False), "hearth": (home, "head", False), "lion": (lion, "head", False),
})
SHIELDS = {"soak": soak}                        # (wards6.export writes them with the others, with their hits and their breaks)


def stone_faces(body=None):
    """An unbroken line: three great stone heads come up out of the ground side by side before the band, moss on them, long noses to the enemy, and their eyes light and dim; beaten, they topple back and sink."""
    r = Own("Guest_Stone_Faces", loop=150, on=48, off=30, wide=256)
    stone = lambda s, seed, base=0.36: matter(s, ROCK, seed, base=base, rise=0.24, planes=(15.0, 0.10), rim=0.28, grain=0.08, spots=(5.0, 0.14, -0.08))
    moss = matter((38, 8, 40), ["#142016", "#26401e", "#476a28", "#749a36", "#a6c653", "#d8ea92", "#ffffff"], 6, base=0.42, rise=0.1, planes=(6.0, 0.10), rim=0.24, grain=0.12)
    head = [Box((0, 7, 0), (50, 16, 46), stone((50, 16, 46), 2, 0.30), None, False, False), Box((-5, 45, 0), (38, 64, 40), stone((38, 64, 40), 3), None, False, False), Box((17, 63, 0), (18, 13, 42), stone((18, 13, 42), 4, 0.46), q_axis("z", -8), False, False),
            Box((23, 43, 0), (15, 32, 14), stone((15, 32, 14), 5, 0.50), q_axis("z", 14), False, False), Box((17, 23, 0), (13, 9, 28), stone((13, 9, 28), 6, 0.44), None, False, False), Box((14, 13, 0), (16, 12, 32), stone((16, 12, 32), 7, 0.34), None, False, False),
            Box((-10, 45, 21), (13, 28, 6), stone((13, 28, 6), 8, 0.48), q_axis("z", 6), False, False), Box((-5, 80, 0), (38, 8, 40), moss, q_axis("z", 3), False, False)]
    eye = lit((5, 10, 12), D.GOLD, 5, 0.70)
    socket = matter((4, 15, 15), COAL, 9, base=0.05, planes=None, rim=0.05)
    head += [Box((14, 52, sz * 12), (4, 15, 15), socket, None, False, False) for sz in (1, -1)]
    for i, (x, z, k, yaw, late) in enumerate(((10, -84, 1.10, -30, 0.0), (0, -4, 1.26, -36, 0.16), (-14, 72, 1.04, -44, 0.32))):
        q = q_mul(q_axis("y", yaw), q_axis("z", (3, -2, 4)[i]))
        up = lambda g, x=x, z=z, late=late: (x, -118 * (1 - D.out(min(1.0, max(0.0, (g - late) / 0.55)), 2.4)) + 4 * math.sin(math.pi * min(1.0, max(0.0, (g - late - 0.30) / 0.25))), z)
        down = lambda g, x=x, z=z, i=i: (x - 26 * g, -110 * ease(0.15 * i, 1, g), z)
        r.blocks(head, still(x, 0, z), turn=lambda t, q=q: q, size=lambda t, k=k: k, on=lambda g, t, up=up, q=q, k=k: (up(g), q, k, True), off=lambda g, down=down, q=q, k=k: (down(g), q_mul(q, q_axis("z", 34 * g)), k, g < 0.98))
        for sz in (12, -12):
            at = np.array((x, 0, z)) + turned(q, (15.5 * k, 52 * k, sz * k))
            r.blocks([Box((0, 0, 0), (5, 10, 12), eye)], still(*at), turn=lambda t, q=q: q, size=lambda t, k=k, i=i: k * (1.0 + 0.22 * math.sin(TAU * (2 * t + 0.2 * i))), late=min(0.9, late + 0.5), pop=1.6, off=lambda g, at=at, q=q: (tuple(at), q, 1 - g, g < 0.2))
    return r


def bait(body=None):
    """A pitfall's bait: a haunch of roast meat as long as a man's leg lies on a lid of branches and leaves, and its smell curls up; the lid dips. When somebody steps on it, it is gone down the hole."""
    r = Own("Guest_Bait", loop=132, on=32, off=20, wide=256)
    roast = ["#2a0d08", "#5a1e10", "#93401c", "#c46a2c", "#e69a4a", "#f8cd86", "#fff3d6"]
    meat = lambda s, seed, base=0.38: matter(s, roast, seed, base=base, rise=0.22, planes=(9.0, 0.10), rim=0.26, grain=0.06, spots=(5.0, 0.18, -0.12))
    bone = lambda s, seed: matter(s, BONE, seed, base=0.50, rise=0.14, planes=(6.0, 0.08), rim=0.24, grain=0.04)
    stick = lambda s, seed: matter(s, OAK, seed, base=0.40, rise=0.14, planes=(9.0, 0.09), rim=0.26, grain=0.07)
    leaf = lambda s, seed: matter(s, D.MOSS, seed, base=0.38, rise=0.1, planes=(6.0, 0.10), rim=0.24, grain=0.06)
    lid = [Box((0, 4, z), (112, 6, 7), stick((112, 6, 7), 3 + i % 2), q_axis("y", a), False, False) for i, (z, a) in enumerate(((-34, 4), (-12, -5), (12, 3), (34, -4)))]
    lid += [Box((x, 7, 0), (7, 6, 96), stick((7, 6, 96), 5), q_axis("y", a), False, False) for x, a in ((-34, 6), (30, -5))]
    lid += [Box((x, 10, z), (26, 3, 20), leaf((26, 3, 20), 7 + i % 2), q_mul(q_axis("y", 50 * i), q_axis("z", 6 - 4 * i)), False, False) for i, (x, z) in enumerate(((-44, 24), (40, -26), (44, 30), (-38, -30)))]
    dip = lambda t: 1.0 * math.sin(TAU * t)
    r.blocks(lid, lambda t: (0, dip(t), 0), comes=(0, -6, 0), pop=1.08, off=lambda k: ((0, -60 * k * k, 0), q_axis("z", 50 * k), 1 - ease(0.5, 1, k), k < 0.96))
    way = q_mul(q_axis("y", 26), q_axis("z", 24))
    haunch = [Box((-14, 0, 0), (42, 34, 32), meat((42, 34, 32), 3), None, False, False), Box((-20, 2, 0), (34, 42, 38), meat((34, 42, 38), 4, 0.42), None, False, False), Box((14, -2, 0), (30, 24, 24), meat((30, 24, 24), 5, 0.36), None, False, False),
              Box((40, -2, 0), (34, 10, 10), bone((34, 10, 10), 6), None, False, False), Box((58, 3, 0), (12, 12, 12), bone((12, 12, 12), 7), q_axis("z", 20), False, False), Box((58, -8, 0), (11, 11, 11), bone((11, 11, 11), 8), q_axis("z", -20), False, False),
              Box((-14, 19, 0), (22, 6, 20), meat((22, 6, 20), 9, 0.66), None, False, False)]
    r.blocks(haunch, lambda t: (0, 34 + dip(t), 0), turn=lambda t: way, on=lambda k, t: ((0, 34 + 130 * (1 - ease(0, 0.5, k)) + 12 * abs(math.sin(math.pi * min(1.0, max(0.0, (k - 0.5) / 0.42)))) * (k < 0.92), 0), q_mul(way, q_axis("z", 220 * (1 - ease(0, 0.5, k)))), 1.0, True),
             off=lambda k: ((0, 34 + 14 * math.sin(math.pi * min(1.0, 2 * k)) - 150 * k * k, 0), q_mul(way, q_axis("z", -160 * k)), 1 - ease(0.6, 1, k), k < 0.97))
    d = []                                                                         # its smell: three curls of warm air, drawn
    for f in range(4):
        ink = D.Ink(24, 40)
        x = 12 + 5.0 * np.sin(ink.Y / 5.2 + TAU * f / 4.0) * np.clip((40 - ink.Y) / 26.0, 0.2, 1.0)
        wide = 1.7 * np.clip(np.minimum(ink.Y / 10.0, (40 - ink.Y) / 10.0), 0, 1)
        ink.lay(np.abs(ink.X - x) < wide + 0.9, 3)
        ink.lay(np.abs(ink.X - x) < wide * 0.6, 5)
        d.append(pics(ink, ["#5a2c10", "#9c5a20", "#d8923c", "#f6c672", "#ffe6a8", "#fff6d8", "#ffffff"]))
    for i, (x, z) in enumerate(((-26, 4), (0, 14), (24, 2))):
        g = lambda t, i=i: (t + i / 3.0) % 1.0
        r.flat(d, lambda t, g=g, x=x, z=z: (x + 4 * math.sin(TAU * g(t)), 66 + 34 * g(t), z), k=1.5, frame=lambda b, i=i: (b // 2 + i) % 4, size=lambda t, g=g: max(0.02, min(1.0, 4 * g(t), 3 * (1 - g(t)))), late=0.6)
    return r


GUESTS.update({"stone faces": stone_faces, "bait": bait})


def briars(body=None):
    """An answer in kind: a hedge of briars has grown up before the band, thick as an arm, long thorns on every bend, three red roses on it; it sways, and withers when its time is over."""
    r = Own("Guest_Briars", loop=150, on=42, off=26, wide=256)
    bark = ["#10170e", "#24331a", "#3f5426", "#647a34", "#90a34c", "#c0cc7c", "#eef2c4"]
    stem = lambda s, seed: matter(s, bark, seed, base=0.29, rise=0.20, planes=(9.0, 0.12), rim=0.30, grain=0.07)
    thorn = matter((5, 24, 5), ["#2a0d12", "#5c1f24", "#96403a", "#c97a58", "#eab88a", "#f8e2c0", "#ffffff"], 5, base=0.36, rise=0.40, planes=None, rim=0.20)
    leaf = matter((20, 4, 13), D.MOSS, 6, base=0.44, rise=0.1, planes=(6.0, 0.10), rim=0.24, grain=0.06)
    petal, inner = matter((24, 20, 24), CLOTH, 7, base=0.36, rise=0.22, planes=(6.0, 0.16), rim=0.34, grain=0.03), matter((17, 16, 17), CLOTH, 8, base=0.54, rise=0.18, planes=(4.0, 0.16), rim=0.36, grain=0.03)
    arcs = (((-40, -4), (-30, 42), (-4, 70), (26, 54), (40, 6)), ((42, -4), (28, 30), (2, 44), (-26, 30), (-44, 4)))
    paints = {}

    def bend(points, thick, z=0.0):
        out = []
        for k, ((xa, ya), (xb, yb)) in enumerate(zip(points, points[1:])):
            long_ = int(round(math.hypot(xb - xa, yb - ya) + 0.7 * thick))
            a = math.degrees(math.atan2(yb - ya, xb - xa))
            w = int(thick - 1.5 * k)
            paint = paints.setdefault((long_, w), stem((long_, w, w), 3 + k))
            out.append(Box(((xa + xb) / 2.0, (ya + yb) / 2.0, z + (1.5 if k % 2 else -1.5)), (long_, w, w), paint, q_mul(q_axis("z", a), q_axis("x", 20 * k)), False, False))
        for k, (x, y) in enumerate(points[1:-1]):                                  # a long thorn on the outside of every bend
            a = math.degrees(math.atan2(y - 26, x))
            out.append(Box((x + 13 * math.cos(math.radians(a)), y + 13 * math.sin(math.radians(a)), z + 5 - 5 * k), (5, 24, 5), thorn, q_mul(q_axis("z", a - 90), q_axis("x", 14 - 14 * k)), False, False))
        return out
    for i, (x, z, k, yaw, late) in enumerate(((8, -62, 1.05, -18, 0.0), (0, 0, 1.25, 10, 0.14), (-8, 58, 0.95, -6, 0.28))):
        q0 = q_axis("y", yaw)
        parts = bend(arcs[0], 15) + (bend(arcs[1], 12, 9.0) if i == 1 else [])
        parts += [Box((-20, 58, 7), (20, 4, 13), leaf, q_mul(q_axis("z", 36), q_axis("y", 30)), False, False), Box((32, 34, 8), (20, 4, 13), leaf, q_mul(q_axis("z", -34), q_axis("y", -40)), False, False)]
        sway = lambda t, i=i, q0=q0: q_mul(q0, q_axis("z", 2.2 * math.sin(TAU * (t + 0.28 * i))))
        grow = lambda g, late=late: D.out(min(1.0, max(0.0, (g - late) / 0.6)), 2.2)
        r.blocks(parts, still(x, 0, z), turn=sway, size=lambda t, k=k: k, on=lambda g, t, x=x, z=z, k=k, sway=sway, grow=grow: ((x, 0, z), sway(t), (k * (0.5 + 0.5 * grow(g)), k * max(0.02, grow(g)), k), grow(g) > 0), off=lambda g, x=x, z=z, k=k, q0=q0: ((x, 0, z), q_mul(q0, q_axis("z", 14 * g)), (k * (1 - 0.3 * g), k * max(0.02, 1 - ease(0, 1, g)), k), g < 0.98))
        rose = [Box((0, 0, 0), (24, 20, 24), petal, CORNER, False, False), Box((0, 3, 3), (17, 16, 17), inner, q_mul(q_axis("x", 32), q_axis("y", 20)), False, False)]
        top = lambda t, x=x, z=z, k=k, sway=sway: np.array((x, 0, z)) + turned(sway(t), (-4 * k, 74 * k, 10 * k))
        r.blocks(rose, lambda t, top=top: tuple(top(t)), turn=lambda t, sway=sway: q_mul(sway(t), q_axis("x", -24)), size=lambda t, k=k, i=i: k * (1.0 + 0.05 * math.sin(TAU * (2 * t + 0.3 * i))), late=min(0.85, late + 0.45), pop=1.5, off=lambda g, top=top, i=i: (tuple(top(0) + (6 * g * (i - 1), -80 * g * g, 10 * g)), q_axis("z", 120 * g), 1 - ease(0.5, 1, g), g < 0.95))
    return r


GUESTS["briars"] = briars


# ================================================================================================ 8. the last weak ones
def arrow_sky(body=None):
    """Every arrow: a whole sky of them hangs over that side, points down, trembling as if a string held them; then the string goes."""
    r = Own("Guest_Arrow_Sky", loop=60, on=36, off=18, wide=256)
    shaft_, head_, vane = (6, 62, 6), (13, 13, 13), (22, 20, 1)
    wood, iron = matter(shaft_, OAK, 3, base=0.36, rise=0.1, planes=(9.0, 0.08), rim=0.24, grain=0.06), matter(head_, STEEL, 4, base=0.34, rise=0.24, planes=(6.0, 0.12), rim=0.34, grain=0.03)
    cut = lambda face, w, h: (np.minimum(np.add.outer(np.arange(h)[::-1], np.arange(w)), np.add.outer(np.arange(h)[::-1], np.arange(w)[::-1])) < 6) if w > 6 and h > 6 else np.zeros((h, w), bool)
    red = matter(vane, VANE, 5, base=0.28, rise=0.06, planes=None, rim=0.1, grain=0.06, cut=cut)
    parts = [Box((0, 0, 0), shaft_, wood, None, False, True, ROUND), Box((0, -34, 0), head_, iron, q_mul(q_axis("x", 35.26), q_axis("z", 45)), False, True, ROUND), Box((0, 24, 0), vane, red, q_axis("y", 45), False, True, ("front", "back")), Box((0, 24, 0), vane, red, q_axis("y", -45), False, True, ("front", "back"))]
    for i in range(11):
        x, z = -92 + 46 * (i % 5) + 14 * ((i // 5) % 2), (-70, 0, 68)[i // 5] + 8 * math.sin(3.1 * i)
        if i == 10:
            x, z = 4, 62
        y = 40 + 30 * rnd(i, 211, 0.0, 1.0)
        q = q_mul(q_axis("z", rnd(i, 212, -7, 7)), q_axis("x", rnd(i, 213, -7, 7)))
        late = 0.05 * ((7 * i) % 11)
        shake = lambda t, i=i: np.array((1.4 * math.sin(TAU * (5 * t + i / 3.0)), 3.0 * math.sin(TAU * (t + i / 11.0)), 0))
        there = np.array((x, y, z), float)
        r.blocks(parts, lambda t, there=there, shake=shake: tuple(there + shake(t)), turn=lambda t, q=q: q,
                 on=lambda k, t, there=there, shake=shake, late=late, q=q: (tuple(there + shake(t) + (0, 70 * (1 - D.out(min(1.0, max(0.0, (k - late) / 0.42)), 2.6)), 0)), q, min(1.0, max(0.02, 3.2 * (k - late))), k > late),
                 off=lambda k, there=there, i=i, q=q: (tuple(there - (0, 330 * min(1.0, max(0.0, k * 1.5 - 0.03 * i)) ** 1.6, 0)), q, 1.0, k * 1.5 - 0.03 * i < 1.0))
    return r


def war_horn():
    """A battle cry: a great horn, curved, bound in bronze, comes up over him and is blown at the enemy; the sound of it goes out in rings."""
    r = Live("War_Horn", 64, 256)
    horn = lambda s, seed: matter(s, ["#17131c", "#332a33", "#5a4b4c", "#8b7667", "#bba586", "#e2d2ad", "#fbf6e2"], seed, base=0.50, rise=0.24, planes=(8.0, 0.10), rim=0.28, grain=0.05)
    band = lambda s, seed: matter(s, BRASS, seed, base=0.30, rise=0.2, planes=None, rim=0.34, grain=0.04)
    parts, x, y, a = [], -74.0, 34.0, -58.0                                           # from the mouthpiece down, under and up to its bell
    for i in range(7):
        long_, thick = (22, 24, 25, 26, 27, 28, 24)[i], (9, 13, 18, 23, 29, 36, 46)[i]
        s = (int(long_ + 0.36 * thick), thick, thick)
        dx, dy = math.cos(math.radians(a)) * long_, math.sin(math.radians(a)) * long_
        parts.append(Box((x + dx / 2, y + dy / 2, 0), s, horn(s, 3 + i), q_mul(q_axis("z", a), q_axis("x", 12 * i)), False, False, ROUND if i < 6 else M.FACES))
        if i in (2, 4):
            b = (8, thick + 7, thick + 7)
            parts.append(Box((x + dx * 0.9, y + dy * 0.9, 0), b, band(b, 9), q_axis("z", a), False, False, ROUND))
        x, y, a = x + dx, y + dy, a + 15.5
    rim_ = (9, 56, 56)
    parts.append(Box((x, y, 0), rim_, band(rim_, 7), q_axis("z", a - 10), False, False, M.FACES))
    hole = (4, 38, 38)
    parts.append(Box((x + 4, y + 2, 0), hole, matter(hole, COAL, 9, base=0.05, planes=None, rim=0.05), q_axis("z", a - 10), False, False, M.FACES))
    y0, z0 = 176, 14
    at = lambda f: (-10 + line((0, -30), (8, 6), (12, -8), (40, -4), (52, -20))(f), y0 + line((0, -90), (7, 10), (10, 0), (44, 2), (60, 40))(f) + 1.8 * math.sin(2.9 * f) * (10 <= f < 42), z0)
    turn = lambda f: q_mul(q_axis("y", -14), q_axis("z", line((0, -30), (8, 10), (12, 4), (40, 2), (56, -20))(f)))
    big = line((0, 0.2), (7, 1.18), (10, 1.0), (46, 1.0), (58, 0.05))
    r.blocks(parts, lambda f: (at(f), turn(f), big(f) * (1 + 0.03 * math.sin(2.1 * f) * (10 <= f < 42)), f < 59))
    r.flat(_ring(D.DUST, 38, 9, 8), lambda f: ((0, 1.6, 0), None, line((8, 0.5), (22, 2.0), (52, 3.2))(f), 8 <= f < 52), k=1.4, rest=LIE, both=True)       # the grass lies down before it
    d = D.Ink(30, 72)                                                               # a bow of sound, open to where it came from
    u, v = d.X + 34, d.Y - 36
    rr = np.hypot(u, v)
    fat = 5.2 * np.clip(1 - (np.abs(v) / 34.0) ** 2, 0, 1)
    d.lay((np.abs(rr - 56) < fat + 1.4) & (np.abs(v) < 34), 1), d.lay(np.abs(rr - 56) < fat, 3), d.lay(np.abs(rr - 56.6) < fat * 0.5, 5)
    bow = pics(d, D.GOLD)
    for i in range(4):
        born = 9 + 7 * i
        g = lambda f, born=born: (f - born) / 22.0
        r.flat(bow, lambda f, born=born, g=g: ((78 + 118 * g(f), y0 + 46 - 10 * g(f), z0 + 16), q_mul(LEAN, q_axis("z", 10)), (0.55 + 1.0 * g(f)) * (1 - ease(0.72, 1.0, g(f))) + 0.02, born <= f < born + 22), k=1.7)
    return r


def cross_x():
    """A cross cut: two cuts of light as long as a man, one across the other, stand on the body, glow red at their edges, and burst."""
    r = Live("Cross_X", 52, 256)
    drawn = []
    for f in range(4):
        d = D.Ink(120, 26)
        wide = (2.4, 9.4, 8.0, 6.0)[f]
        edge = lambda w_, l_: d.spindle(60, 13 + 1.2 * np.sin((d.X - 60) / 17.0), 0, l_, w_, 0.60)
        d.lay(edge(wide + 1.8, 59), 0), d.lay(edge(wide, 57), 2), d.lay(edge(wide * 0.74, 53), 4), d.lay(edge(wide * 0.42, 46), 6)
        for j in range(9):
            q = 16 + 11 * j
            d.under(d.stroke(q, 13, q + rnd(j, 5 + f, -5, 5), 13 + rnd(j, 6 + f, 6, 12) * (1 if j % 2 else -1), 1.1, 0.3), 3)
        drawn.append(pics(d, D.HOT))
    for i, a in enumerate((42, -40)):
        born = 1 + 5 * i
        size = line((born, 0.2), (born + 3, 1.22), (born + 7, 1.0), (32, 1.0), (36, 1.2), (43, 0.04))
        r.flat(drawn, lambda f, a=a, i=i, born=born, size=size: ((0, 74, 50 + 4 * i), q_mul(LEAN, q_axis("z", a)), (size(f), min(1.35, size(f)) * (1.25 if f < born + 5 else 1.0), 1), born <= f < 43), k=2.0, draw=lambda f, born=born: 0 if f - born < 1 else 1 if f - born < 7 else 2 + (f // 4) % 2)
    r.flat(M.flash(D.HOT, 30, 13, 6), lambda f: ((0, 76, 62), q_mul(LEAN, q_axis("z", 6 * f)), line((5, 0.5), (8, 1.5), (14, 0.2))(f), 5 <= f < 14), k=2.0)
    for i in range(12):
        s = (20 - 3 * (i % 3), 6, 6)
        b = math.radians((42, -40, 222, 140)[i % 4]) + rnd(i, 221, -0.3, 0.3)
        r.blocks([Box((0, 0, 0), s, lit(s, D.HOT, 4 + i % 3, 0.60))], thrown((14 * math.cos(b) * (1 + i % 3), 74 + 14 * math.sin(b) * (1 + i % 3), 48), (rnd(i, 222, 2.0, 4.4) * math.cos(b), rnd(i, 223, 0.0, 2.0)), 2.0 + 3.0 * math.sin(b), 34, 46 + i % 6, (300, 260, 500), 3))
    return r


def splinter(body=None):
    """A shard of ice as long as an arm, clear, both ends sharp, turning about itself, small ones after it."""
    r = Fly("Shot_Splinter", loop=24)
    way = q_axis("x", 90)
    parts = spire(56, 22, 3, turn=way, base=0.40, blocks=2) + spire(30, 20, 7, turn=q_axis("x", -90), base=0.36, blocks=2)
    r.blocks(parts, still(0, 0, 0), turn=lambda t: q_axis("z", 360 * t))
    for i in range(4):
        g = lambda t, i=i: (t + 0.25 * i) % 1.0
        s = (8, 8, 13)
        a = 1.57 * i + 0.5
        r.blocks([Box((0, 0, 0), s, matter(s, ICE, 5 + i % 2, base=0.60, rim=0.34, planes=None))], lambda t, g=g, a=a: ((8 + 16 * g(t)) * math.cos(a), (8 + 16 * g(t)) * math.sin(a), -30 - 74 * g(t)), turn=lambda t, i=i: q_mul(q_axis("x", 360 * t + 40 * i), q_axis("z", 45)), size=lambda t, g=g: max(0.02, min(1.0, 5 * g(t)) * (1 - g(t) ** 2)))
    return r


def ice_breaks():
    """The frost on it breaks: for an instant it stands in one great clear crystal; then that goes into a dozen pieces."""
    r = Live("Ice_Breaks", 70, 512)
    r.flat(M.scorch(92, 68, 9, ["#1a3a92", "#2468cc", "#38a2f0", "#74cffc", "#a8e4fe", "#d8f5ff", "#ffffff"], ICE), lying((0, 1.3, 6), line((3, 0.2), (8, 1.1), (12, 1), (58, 1), (69, 0))), k=1.7, rest=LIE, draw=lambda f: 0)
    grow = line((0, 0.15), (4, 1.14), (7, 1.0), (13, 1.06))
    for i, (x, z, high, wide, out) in enumerate(((0, 20, 150, 46, 0), (-34, 6, 104, 36, 15), (36, 8, 112, 36, -16))):
        q = q_axis("z", out)
        r.blocks(spire(high, wide, 3 + i, turn=q, base=0.36, two=False), lambda f, x=x, z=z: ((x, -6, z), None, (1.0, grow(f), 1.0), f < 13))
    r.flat(M.flash(ICE, 32, 13, 6), lambda f: ((0, 80, 60), q_mul(LEAN, q_axis("z", 5 * f)), line((11, 0.6), (15, 2.1), (22, 0.1))(f), 11 <= f < 22), k=2.1)
    r.flat(_ring(ICE, 38, 7, 5, (2, 4, 5)), lambda f: ((0, 2.6, 0), None, line((12, 0.3), (20, 1.6), (30, 2.7))(f), 12 <= f < 30), k=1.3, rest=LIE, both=True)
    for i in range(14):
        a = TAU * (i + 0.4) / 14
        s = [(16, 40, 14), (12, 28, 11), (20, 24, 16), (9, 20, 9)][i % 4]
        far = rnd(i, 231, 2.2, 5.2)
        r.blocks([Box((0, 0, 0), s, matter(s, ICE, 3 + i % 4, base=0.44, planes=(8.0, 0.12), rise=0.14, rim=0.40, grain=0.015))], thrown((16 * math.cos(a), 40 + 60 * rnd(i, 232, 0, 1), 20 + 10 * math.sin(a)), (far * math.cos(a), 0.7 * far * math.sin(a) + 0.3), rnd(i, 233, 2.6, 6.4), 12, 58 + i % 9, (rnd(i, 234, -400, 400), 160, rnd(i, 235, -400, 400)), s[0] / 2.0))
    return r


def geyser():
    """A burning body goes up: the ground round its feet bursts into teeth of black rock, and out of it a jet of fire as high as a house, and glowing stones fall all round."""
    r = Live("Geyser", 84, 512)
    r.flat(M.scorch(96, 72, 6, BASALT), lying((0, 1.3, 4), line((0, 0.2), (4, 1.12), (9, 1), (66, 1), (82, 0))), k=1.7, rest=LIE, draw=lambda f: 0 if f < 56 else 1)
    high = line((0, -1.05), (4, 0.14), (7, 0), (54, 0), (72, -1.05))
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        q = q_mul(q_axis("y", -math.degrees(a) + 90), q_axis("x", 22))
        way = turned(q, (0, 1.0, 0))
        tall = (44, 58, 38)[i % 3]
        r.blocks(spire(tall, 26, 5 + i % 3, turn=q, ramp=BASALT, base=0.32, blocks=2, two=False, planes=(8.0, 0.12), rim=0.28, grain=0.05, glow=False), lambda f, a=a, tall=tall, way=way, i=i: (tuple(np.array((44 * math.cos(a), -3, 38 * math.sin(a))) + way * tall * high(f - i % 2)), None, 1.0, f < 72))
    _wall_of_flame(r, [(-16, 10, 2.0, 7, 1), (16, 12, 2.0, -7, 2), (0, 16, 3.4, 0, 0), (-34, 22, 1.4, 22, 3), (34, 24, 1.4, -22, 3)], 1.0, 0.0, 50)
    for i in range(9):
        a = TAU * (i + 0.2) / 9
        s = [(15, 11, 14), (10, 9, 10), (12, 8, 12)][i % 3]
        r.blocks([coal(s, 3 + i, BASALT)], thrown((8 * math.cos(a), 60, 14 + 8 * math.sin(a)), (rnd(i, 241, 1.2, 3.0) * math.cos(a), rnd(i, 242, 1.0, 2.6) * math.sin(a)), rnd(i, 243, 5.0, 9.4), 3 + i % 3, 66 + i, (420, 90, 300), s[1] / 2.0))
    r.flat(M.flash(D.HOT, 26, 13), lambda f: ((0, 30, 40), None, line((0, 0.7), (3, 1.8), (8, 0.3))(f), f < 8), k=2.2)
    return r


GLASS = ["#07050c", "#131020", "#262040", "#443a6a", "#7668a4", "#b6a8dc", "#f0eaff"]


def glass(body=None):
    """An obsidian wall: two stands of black glass, long points toward the enemy like stakes, fire still in the cracks at their feet; a blow that it takes breaks one of them."""
    r = Own("Guest_Glass", loop=120, on=36, off=24, steps=2, wide=256)
    r.first = 2
    spikes = ((62, 34, 0, 104, 26), (40, 20, -34, 78, 22), (54, 48, 30, 84, 22), (18, 8, 12, 62, 20))
    for n, (z0, least) in enumerate(((36, 1), (-46, 2))):
        parts = []
        for i, (lean_, yaw, z, tall, wide) in enumerate(spikes):
            q = q_mul(q_axis("y", yaw * (0.5 if i else 0) - 10 * n), q_axis("z", -lean_))
            parts += spire(tall, wide, 3 + i + 2 * n, at=(-14 + 6 * i, 0, z), turn=q, ramp=GLASS, base=0.26, blocks=2, two=False, glow=False, planes=(8.0, 0.16), rim=0.46, grain=0.01)[:3]
        foot = (64, 16, 88)
        parts.append(Box((-6, 4, 0), foot, matter(foot, BASALT, 5 + n, base=0.32, planes=(9.0, 0.11), rim=0.28, grain=0.05, glow=(D.HOT, 9.0, 0.06, 0.30, 0.76)), None, False, True, ROUND))
        burst = lambda k, z0=z0: ((10 * k, -100 * ease(0, 1, k), z0), q_axis("z", -30 * k), 1 - 0.4 * k, k < 0.97)
        r.blocks(parts, still(0, 0, z0), least=least, comes=(0, -110, 0), pop=1.06, rises=0.5, late=0.12 * n, off=burst)
    for i in range(4):
        g = lambda t, i=i: (t + 0.25 * i) % 1.0
        r.blocks([mote(D.HOT, 6)], lambda t, g=g, i=i: (-20 + 12 * i + 5 * math.sin(TAU * g(t)), 14 + 70 * g(t), -40 + 28 * i), turn=lambda t: CORNER, size=lambda t, g=g: max(0.02, math.sin(math.pi * g(t))), late=0.6)
    return r


def stone_hands(body=None):
    """Stone fists: two fists of rock, each as large as a man's chest, hang at his sides, embers in their knuckles, and punch the air by turns."""
    r = Own("Stone_Hands", loop=120, on=30, off=22)
    rock = lambda s, seed, base=0.40: matter(s, ROCK, seed, base=base, rise=0.22, planes=(11.0, 0.12), rim=0.34, grain=0.07)
    palm, wrist, thumb, fing, tip = (30, 38, 30), (20, 26, 24), (30, 11, 9), (17, 8, 31), (9, 8, 31)
    p_, w_, t_, f_ = rock(palm, 3, 0.34), rock(wrist, 4, 0.28), rock(thumb, 5, 0.54), rock(fing, 6, 0.48)
    k_ = matter(tip, ROCK, 7, base=0.44, rise=0.1, planes=None, rim=0.30, grain=0.05, glow=(D.HOT, 6.0, 0.10, 0.30, 0.74))
    parts = [Box((0, 0, 0), palm, p_, None, False, False), Box((-23, -1, 0), wrist, w_, q_axis("z", 6), False, False), Box((4, -4, 18), thumb, t_, q_axis("z", 28), False, False)]
    parts += [Box((20 + (2 if j in (1, 2) else 0), 15 - 10 * j, 0), fing, f_, None, False, False) for j in range(4)] + [Box((29 + (2 if j in (1, 2) else 0), 15 - 10 * j, 0), tip, k_, None, False, True) for j in range(4)]
    punch = lambda t, p: max(0.0, math.sin(TAU * (t + p))) ** 8                       # by turns, once a loop each
    for side, (x, y, z, late) in ((1, (30, -8, 30, 0.0)), (-1, (-44, 4, 6, 0.12))):
        at = lambda t, side=side, x=x, y=y, z=z: np.array((x + 26 * punch(t, 0.25 * side) - 5 * punch(t + 0.08, 0.25 * side), y + 4 * math.sin(TAU * (t + 0.25 * side)), z))
        turn = lambda t, side=side: q_mul(q_axis("y", -16), q_axis("z", 8 * math.sin(TAU * (t + 0.25 * side)) * (1 - punch(t, 0.25 * side))))
        r.blocks(parts, lambda t, at=at: tuple(at(t)), turn=turn, comes=(0, -90, 0), pop=1.18, late=late, off=lambda k, at=at, side=side: (tuple(at(0) + (side * 14 * k, -96 * k * k, 0)), q_axis("z", side * -70 * k), 1 - ease(0.6, 1, k), k < 0.97))
    return r


SHOTS["splinter"] = splinter
GUESTS.update({"arrow sky": arrow_sky, "glass": glass})
WORN["stone hands"] = (stone_hands, "body", False)
PROPS.update({"War_Horn": war_horn, "Cross_X": cross_x, "Ice_Breaks": ice_breaks, "Geyser": geyser})


# ================================================================================================ 9. what older hands built well and painted flat
def _ramp(c):
    """Seven tones of one colour: its shadows go toward violet, its lights toward the sun."""
    c = np.array(c[:3], float)
    mix = lambda a, b, k: np.array(a, float) * (1 - k) + np.array(b, float) * k
    out = [mix(c * 0.17, (22, 14, 36), 0.35), mix(c * 0.38, (34, 22, 54), 0.20), mix(c * 0.68, (44, 30, 64), 0.08), c, mix(c, (255, 240, 200), 0.26), mix(c, (255, 248, 224), 0.56), mix(c, (255, 255, 250), 0.86)]
    return ["#%02x%02x%02x" % tuple(int(round(min(255, max(0, v)))) for v in t) for t in out]


def repainted(make, **how):
    """The same thing in the same blocks, each flat fill of it painted as today's are: planes of light, a lit rim, grain, shadows of another hue. What is light itself stays light."""
    import worn4

    def again(body=None):
        r = make(body or worn4.PERSON)
        for i, n in enumerate(r.root.walk()):
            s, f = n.shape, getattr(n.shape, "painter", None)
            if s.kind != "box" or f is None or getattr(f, "__qualname__", "") != "plain.<locals>.paint" or s.shading == "fullbright" or min(sorted(s.size)[1:]) < 4:
                continue
            c = f.__closure__[0].cell_contents
            s.painter = matter(s.size, _ramp(c), 3 + sum(int(v) for v in s.size) % 5, **dict(dict(base=0.46, rise=0.18, planes=(9.0, 0.10), rim=0.28, grain=0.07), **how))
        return r
    again.__doc__, again.__name__ = make.__doc__, make.__name__
    return again


def _older():
    """The words of worn4 and worn5 whose boxes were single colours."""
    import worn4
    import worn5
    grained = dict(planes=(7.0, 0.13), grain=0.12)
    return {"ribbon": (repainted(worn4.ribbon, planes=(5.0, 0.12)), "feet", True), "nail": (repainted(worn4.nail, **grained), "feet", True),
            "sword": (repainted(worn5.sword), "body", False), "door": (repainted(worn5.door, **grained), "feet", False), "spear": (repainted(worn5.spear, **grained), "feet", False),
            "dish": (repainted(worn5.dish, spots=(4.0, 0.22, -0.12)), "head", False), "flask": (repainted(worn5.flask), "feet", False), "bump": (repainted(worn5.bump, planes=(6.0, 0.16)), "feet", False)}


# ------------------------------------------------------------------------------------------------ into the pack
def _built(make, body=PERSON):
    try:
        r = make(body)
    except TypeError:
        r = make()
    return (r,) + tuple(r.build())


def _light(pid, lamp=None, leaves=()):
    """A lamp and what falls off it, onto a model asset."""
    path = os.path.join(P.REPO, "assets", "Server", "Models", pid + ".json")
    asset = json.load(open(path))
    if lamp:
        asset["Light"] = {"Color": lamp[0], "Radius": lamp[1]}
    if leaves:
        asset["Particles"] = [{"SystemId": a, "TargetNodeName": n} for a, n in leaves]
    with open(path, "w") as f:
        json.dump(asset, f, indent=2)
        f.write("\n")


LAMPS = {"rock": ("#e62", 6), "heads": ("#c62", 3), "tails": ("#26a", 3), "wasp": ("#a42", 2), "fallen star": ("#c42", 5), "moon": ("#79c", 7), "sun": ("#c93", 5)}
LEAVES = {"rock": (("Rpg_Cast_Embers", "G1"), ("Rpg_Cast_Licks", "G1")), "heads": (("Rpg_Cast_Embers", "G1"),), "wasp": (("Rpg_Cast_Embers", "G2"),)}


def export():
    """What flies, stands beside a side, and hangs between two."""
    box = lambda wide, low, high: {"Min": {"X": -wide, "Y": low, "Z": -wide}, "Max": {"X": wide, "Y": high, "Z": wide}}
    for table, loops, b in ((SHOTS, ("Fly",), box(1.0, -1.0, 1.0)), (GUESTS, None, box(1.8, -0.5, 2.6)), (LINES, ("Loop",), box(0.5, -0.5, 0.5))):
        for word, make in table.items():
            r, model, atlas, clips, many = _built(make)
            P.write_model(r.name, "Rpg_" + r.name, model, atlas, clips, r.name, b, loops=loops or [k for k in clips if k.startswith("Loop")])
            if word in LAMPS or word in LEAVES:
                _light("Rpg_" + r.name, LAMPS.get(word), LEAVES.get(word, ()))
            print("%-14s Rpg_%s, %d nodes, texture %s, %d KB of clips" % (word, r.name, many, atlas.shape[1::-1], sum(len(json.dumps(c)) for c in clips.values()) // 1024))


def props(rows):
    """What opens where an evolution strikes: into the pack, and their rows of props.json (prop3.export)."""
    for word, make in PROPS.items():
        r, model, atlas, clips, many = _built(make)
        clip, name = clips["Play"], "Rpg_Prop_" + r.name
        ms = int(round(clip["duration"] * 1000 / 60.0))
        brk = int(round((clip["duration"] - 10) * 1000 / 60.0))
        reach = lambda f, ax: [v for q in B.flatten(model, pose=B.sample_anim(clip, f)) for v in np.asarray(q["verts"])[:, ax]]
        wide, deep = (2 * max(abs(v) for f in range(0, clip["duration"], 8) for v in reach(f, ax)) / PX for ax in (0, 2))
        ys = reach(int(brk * 60 / 1000.0 / 2), 1)
        low, high = min(ys) / PX, max(ys) / PX
        assert -0.6 < low <= 0.03, "%s lies on the ground: its lowest point is at %.2f" % (name, low)
        P.write_model(r.name, name, model, atlas, clips, r.name, {"Min": {"X": -round(wide / 2, 2), "Y": 0.0, "Z": -round(deep / 2, 2)}, "Max": {"X": round(wide / 2, 2), "Y": round(max(high, 1.0) + 0.1, 2), "Z": round(deep / 2, 2)}})
        rows[name] = {"what": " ".join(make.__doc__.split()), "clip": "Play", "ms": ms, "breakMs": brk, "wide": min(round(wide, 2), 9.99), "deep": min(round(deep, 2), 9.99), "tall": round(high, 2), "ground": True}
        print("%-14s %s, %d nodes, texture %s, %d ms, %d KB" % (word, name, many, atlas.shape[1::-1], ms, len(json.dumps(clip)) // 1024))


# ------------------------------------------------------------------------------------------------ the look, before the game
ON = {"stone hands": "Warrior", "menhir": "Tank", "die": "Warrior", "lion": "Warrior", "soak": "Tank", "hourglass": "Tank", "captured bolt": "Warrior", "jester": "Tank", "red rag": "Tank", "magnet": "Tank"}                                         # who wears what in the pictures; the rest: a Trork Warrior


def _who(word):
    return ON.get(word, "Trork Warrior")


def _boxes(name):
    clips = json.load(open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "clips.json")))
    if name in ("Mage", "Warrior", "Healer", "Tank", "Ranger"):
        return clips["player"]["box"], False
    u = clips["units"][name]
    return [v * (u.get("scale") or 1.0) for v in u["box"]], True


def look(word, moments=None, block=100.0, size=(330, 330), ground="meadow", who=None, hour=12, aim=(0.0, 0.0)):
    """One thing in its moments, as large as a fight shows it, on the body it belongs to or where it stands."""
    from PIL import Image

    import fast3 as F
    import reel6 as R
    kind = next(k for k, t in (("prop", PROPS), ("shot", SHOTS), ("guest", GUESTS), ("worn", WORN), ("line", LINES)) if word in t)
    entry = {"prop": PROPS, "shot": SHOTS, "guest": GUESTS, "worn": WORN, "line": LINES}[kind][word]
    make = entry[0] if isinstance(entry, tuple) else entry
    name = who or _who(word)
    b, foe = _boxes(name)
    body = PERSON if b[3] > b[0] + b[1] or kind != "worn" or not entry[2] else BEAST
    r, model, atlas, clips, many = _built(make, body)
    mdl = F.Model(model, atlas, clips)
    th = R.Theatre(ground)
    if moments is None:
        if kind == "prop":
            n = clips["Play"]["duration"]
            moments = [("Play", f) for f in (2, 6, 11, 18, 30, 46, 64, 84, 104, 118) if f < n]
        elif kind in ("shot", "line"):
            c = next(iter(clips))
            moments = [(c, f) for f in (0, clips[c]["duration"] // 3, 2 * clips[c]["duration"] // 3)]
        else:
            n = [k for k in clips if k.startswith("Loop")]
            mid = [(k, 10) for k in n] if len(n) > 1 else [("Loop", 0), ("Loop", clips["Loop"]["duration"] // 3), ("Loop", 2 * clips["Loop"]["duration"] // 3)]
            moments = [("On", clips["On"]["duration"] // 4), ("On", clips["On"]["duration"] * 6 // 10)] + mid + [("Off", clips["Off"]["duration"] // 3), ("Off", clips["Off"]["duration"] * 2 // 3)]
    out = []
    seat = (4.2 if foe else -3.6, 0.0)
    eye = (-1.2, 7.62, 10.26)
    for clip, f in moments:
        s = F.Scene()
        ground_ = th.ground
        ground_.put(s, [], (int(seat[0]) - 6, int(seat[0]) + 6, -6, 5))
        at, turn, big = (seat[0], 0.0, seat[1]), None, 1.0
        if kind in ("worn", "prop") or who:
            th.body(s, {"name": name, "foe": foe, "box": b, "at": (seat[0], seat[1], 0.0), "turns": 0, "down": False, "clip": "", "since": 900}, 400)
        if kind == "worn":
            save, W.WORN = W.WORN, dict(W.WORN, **{word: entry})
            on, big = W.anchor(word, [b[0], b[1], b[2], b[3]], name)
            W.WORN = save
            if on is None:
                scale, on, yaw = P.hit_place(b, P.EYE)
                at, big, turn = (seat[0] + on[0], on[1] + P.CHEST / PX * scale, on[2]), 1.0, F.turned(yaw)
            else:
                at = (seat[0] + (1 if foe else -1) * on[0], on[1], on[2])
        elif kind == "guest":
            up = {"scales": 1.3, "moon": 1.2, "sun": 1.2, "ash cloud": 2.2}.get(word, 0)
            at = (seat[0], up, seat[1])
        elif kind in ("shot", "line"):
            at = (seat[0], 1.4, seat[1])
        if turn is None:
            turn = F.turned(0) if kind == "prop" else F.turned(90) @ F.about("x", 24 if word in SHOTS and word == "rock" else 0) if kind in ("shot", "line") else F.turned(math.degrees(math.atan2(eye[0] - at[0], eye[2] - at[2])))
        many_ = 3 if kind == "line" else 1
        for k in range(many_):
            off = (k - (many_ - 1) / 2.0) * r.reach / PX if kind == "line" else 0
            s.add(mdl, mdl.pose(clip, f * 1000 / 60.0, loops=clip.startswith("Loop") or clip == "Fly"), turn, big, (at[0] + off, at[1], at[2]))
        tall = 1.0 if kind in ("worn", "guest") else 1.3 if kind in ("shot", "line") else 1.5
        lk = (seat[0] + aim[0], tall + aim[1], seat[1])
        far = math.dist(eye, lk)
        fov = 2 * math.degrees(math.atan(size[1] / block / 2 / far))
        out.append((clip, f, Image.fromarray(s.picture(eye, lk, fov, size, 2, F.light(hour)))))
    return out, many, atlas.shape[1::-1], sum(len(json.dumps(c, separators=(",", ":"))) for c in clips.values()) // 1024


def sheet(words, path, **how):
    from PIL import Image
    rows = []
    for w in words:
        shots, many, tex, kb = look(w, **how)
        rows.append((w, shots))
        print("%-16s %d nodes, texture %s, %d KB of clips" % (w, many, tex, kb), flush=True)
    cell = rows[0][1][0][2].size
    board = Image.new("RGB", (cell[0] * max(len(r) for _w, r in rows), cell[1] * len(rows)), (16, 18, 24))
    for j, (w, shots) in enumerate(rows):
        for i, (clip, f, im) in enumerate(shots):
            board.paste(im, (i * cell[0], j * cell[1]))
            P.label(board, (i * cell[0] + 6, j * cell[1] + 4), ("%s " % w if i == 0 else "") + "%s %d" % (clip, f))
    board.save(path)
    print(path, board.size)


if __name__ == "__main__":
    os.makedirs(P.OUT, exist_ok=True)
    args = sys.argv[1:]
    if args[:1] == ["export"]:
        export()
        rows = json.load(open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "props.json")))
        props(rows)
        with open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "props.json"), "w") as f_:
            json.dump(rows, f_, indent=1)
            f_.write("\n")
    else:
        how = dict(a.split("=") for a in args[1:] if "=" in a)
        words = [a for a in args[1:] if "=" not in a and ":" not in a]
        when = [(a.split(":")[0], int(a.split(":")[1])) for a in args[1:] if ":" in a]
        opts = {}
        if when:
            opts["moments"] = when
        if "block" in how:
            opts["block"] = float(how["block"])
        if "size" in how:
            opts["size"] = tuple(int(v) for v in how["size"].split("x"))
        for k in ("ground", "who"):
            if k in how:
                opts[k] = how[k]
        if "hour" in how:
            opts["hour"] = float(how["hour"])
        if "aim" in how:
            opts["aim"] = tuple(float(v) for v in how["aim"].split(","))
        sheet(words, how.get("out", P.OUT + "last.png"), **opts)
