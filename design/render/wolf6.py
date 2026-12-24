"""The Lava Wolf (Dec 24, 2026): what climbs out of an evolved Lava Wave and stands by the band (forms.json: guests."ember wolf"). Until now
the game's own Emberwulf stood there. This one is ours, in blocks as the fire hawk is (hawk5.py): lava that has cooled on the outside.

    a body of dark stone in plates, cracked all over, the lava showing in the cracks and glowing where two plates part (the waist, the
    throat, inside the jaws); a ridge of broken slabs along its back, a mane, a rump and a tail of flame (drawings, four frames).
    Its light is painted in: all of it is fullbright, so that the cracks bloom and the stone stays dark; it has a lamp of its own.

It stands on its feet (its floor is the ground, +Z is where it looks), a hand taller than the wolves of the first land. Its clips:

    On     1.0 s: a pool of lava opens, it heaves itself out by its front paws and shakes the drops off
    Loop   2.4 s: it stands, breathes, looks at the eye once and back, its tail and its fire going
    Run    0.43 s, a loop: a gallop
    Bite   0.8 s: it crouches, is at the throat at 0.383 s (forms.json: contact), holds and shakes, stands
    Off    0.9 s: it lies down, its fire goes out, and it sinks into its own pool

python3 wolf6.py [sheet]     its poses
python3 wolf6.py export      the pack's files: Rpg_Guest_Lava_Wolf (worn4.py's export writes it with the others)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
import casts6 as C
import prop3 as P
from blocky import q_axis, q_mul

import fx_draw as D

NAME = "Guest_Lava_Wolf"
TAU = 2 * math.pi
CRUST = C.tones(["#0b080a", "#161013", "#251b1e", "#392a2d", "#523d3f", "#75595a", "#a98a80"])      # stone that was lava an hour ago
LAVA = C.tones(["#4a0a06", "#96200a", "#de4c0e", "#ff8a1c", "#ffc648", "#ffef9e", "#fffbe6"])
LAMP = {"Color": "#c52", "Radius": 4}
EMBERS = "Rpg_Hawk_Embers"                                       # the same that fall from the hawk (hawk5.py): from its mane and its tail
HIGH, REACH = 47.0, 21.0                                          # its body over the ground, the length of half a leg
HIPS = {"FL": (9.5, -5.0, 17.0), "FR": (-9.5, -5.0, 17.0), "BL": (9.0, -5.0, -22.0), "BR": (-9.0, -5.0, -22.0)}
STAND = {"FL": 18.0, "FR": 15.0, "BL": -25.0, "BR": -20.0}         # where its paws stand, along it


def stone(m, name, size, at=(0, 0, 0), turn=B.QI, of="Body", tone=0.36, seed=1, veins=15.0, wide=0.42, like=None, heat=0.56, **k):
    """A plate of it: dark, lit from above, cracks that glow."""
    how = dict(form=0.30, rough=0.06, edge=0.24, planes=0.05, wide=9)
    how.update(k)
    m.block(name, size, at, turn, of, ramp=CRUST, tone=lambda p: tone + 0.05 * p[..., 1] / max(1.0, size[1] / 2), seed=seed, like=like, veins=(LAVA, lambda p: heat - 0.16 + 0.26 * np.sin(0.21 * p[..., 0] + 0.17 * p[..., 2] + seed) - 0.010 * p[..., 1], veins, wide) if veins else None, **how)


def molten(m, name, size, at=(0, 0, 0), turn=B.QI, of="Body", heat=0.62, seed=1, like=None, off=(0, 0, 0)):
    """What is under it."""
    m.block(name, size, at, turn, of, ramp=LAVA, tone=lambda p: heat, seed=seed, form=0.10, rough=0.10, edge=0.0, planes=0.08, wide=6, like=like, off=off)


def pool(r=27, frames=4):
    """Lava on the ground: a ragged pool, a crust at its edge, bright where it wells up."""
    out, w = [], 2 * r + 3
    c = w / 2
    for f in range(frames):
        d = D.Ink(w, w)
        a = d.turn(c, c)
        q = np.hypot(d.X - c, d.Y - c)
        edge = r * (0.90 + 0.05 * np.sin(TAU * (3 * a) + 1.0) + 0.05 * np.sin(TAU * (7 * a) + 2.0 + 1.1 * f))
        well = 0.5 + 0.5 * np.sin(q * 0.55 - TAU * f / frames) * np.cos(TAU * 5 * a + 0.4 * f)
        d.lay(q < edge, 0), d.lay(q < edge - 2, 1), d.lay(q < edge - 3.4, 2), d.lay(q < edge - 6, 3)
        d.lay((q < edge - 7) & (well > 0.62), 4), d.lay((q < edge - 9) & (well > 0.84), 5)
        out.append(np.array(d.image([D.HOT])))
    return out


def wolf():
    """Its nodes: everything hangs on Body, which hangs on casts6's Lift."""
    m = C.Model(NAME)
    m.under = 0                                                                   # whatever the client shows before a clip has reached it is a wolf that stands
    m.add("Body", (0, HIGH, 0))
    # the trunk: a chest and hips of plates on a waist of lava
    molten(m, "Waist", (16, 17, 34), (0, -1, -6), seed=2, heat=0.50)
    stone(m, "Chest", (23, 25, 26), (0, 0, 15), q_axis("x", -5), seed=3)
    stone(m, "Breast", (17, 15, 10), (0, -5, 29), q_axis("x", 16), seed=5, veins=13.5)
    stone(m, "Hips", (18, 20, 20), (0, 0, -24), q_axis("x", 6), seed=7)
    for i, (z, w, h) in enumerate(((-3.0, 20, 20), (-11.5, 18, 18))):                       # two ribs of stone over the waist
        stone(m, "Rib%d" % (i + 1), (w, h, 5), (0, 0.5, z), q_axis("x", 4), seed=9 + i, veins=0, tone=0.33)
    # the ridge: broken slabs, the lava at their feet
    for i, (z, y, w, h, lean) in enumerate(((22, 15, 8, 15, -26), (11, 16, 10, 19, -20), (0, 13, 8, 15, -26), (-13, 12, 9, 16, -22), (-25, 12, 7, 12, -30))):
        stone(m, "Slab%d" % (i + 1), (w, h, 6), ((1, -1.5, 1, -1, 0.5)[i], y, z), q_mul(q_axis("x", lean), q_axis("z", (8, -7, 5, -9, 4)[i])), seed=13 + i, veins=11.5, wide=0.42, tone=0.46, heat=0.66)
    # the neck and the head
    m.add("Neck", (0, 6, 25), of="Body")
    molten(m, "Throat", (12, 12, 15), (0, 0, 6), q_axis("x", -22), "Neck", 0.40, 21)
    stone(m, "NeckA", (18, 18, 17), (0, 3, 3), q_axis("x", -24), "Neck", seed=22)
    stone(m, "Head", (22, 17, 17), (0, 8, 15), B.QI, "Neck", seed=25, veins=0, tone=0.36, off=(0, 3, 3))
    stone(m, "Brow", (23, 5, 8), (0, 10.5, 9.5), q_axis("x", 14), "Head", seed=26, veins=0, tone=0.24)
    stone(m, "Cheeks", (25, 10, 9), (0, -1, 3), B.QI, "Head", seed=27, veins=9.0, tone=0.28)
    stone(m, "Muzzle", (13, 9, 17), (0, 1.5, 19), q_axis("x", 6), "Head", seed=28, veins=13.0, wide=0.36, tone=0.42)
    stone(m, "Nose", (7, 4, 4), (0, 5, 27.5), B.QI, "Head", seed=29, veins=0, tone=0.06)
    molten(m, "Mouth", (10, 3, 15), (0, -3.8, 17), B.QI, "Head", 0.52, 30)
    for i, x in enumerate((10.4, -10.4)):
        m.block("Eye%d" % (i + 1), (3, 4, 6), (x, 5.6, 9.0), q_mul(q_axis("y", 10 if x > 0 else -10), q_axis("x", 16)), "Head", ramp=LAVA, tone=lambda p: 0.93, form=0.0, rough=0.0, edge=0.0, seed=31, like="Eye1" if i else None)
        stone(m, "Ear%d" % (i + 1), (5, 17, 9), (x * 0.78, 11.5, -2), q_mul(q_axis("z", -13 if x > 0 else 13), q_axis("x", -33)), "Head", seed=32, veins=0, tone=0.44, like="Ear1" if i else None)      # stood on its corner it comes to a point
    stone(m, "Jaw", (11, 4, 17), (0, -4, 8), B.QI, "Head", seed=35, veins=0, tone=0.34, off=(0, -2, 8))
    molten(m, "Tongue", (8, 2, 13), (0, 0.6, 8), B.QI, "Jaw", 0.60, 36)
    fang = dict(ramp=C.BONE, tone=lambda p: 0.80, form=0.14, rough=0.0, edge=0.0, seed=37)
    for i, (x, z) in enumerate(((5.4, 24.5), (-5.4, 24.5))):
        m.block("Fang%d" % (i + 1), (2, 6, 3), (x, -4.0, z), q_axis("x", 8), "Head", like="Fang1" if i else None, **fang)
    # the legs: an upper, a lower, a paw with its claws
    for leg, (x, y, z) in HIPS.items():
        front, first = leg[0] == "F", leg[1] == "L"
        like = None if first else leg[0] + "L"
        stone(m, "U" + leg, (8, 25, 12) if front else (9, 26, 16), (x, y, z), B.QI, "Body", seed=41 if front else 44, veins=14.5, tone=0.36, off=(0, -9, 0), like=like and "U" + like)
        stone(m, "L" + leg, (6, 20, 8), (0, -REACH, 0), B.QI, "U" + leg, seed=47 if front else 49, veins=12.5, tone=0.33, off=(0, -10, 0), like=like and "L" + like)
        molten(m, "K" + leg, (6, 6, 6), (0, 0, 0), q_axis("x", 45), "L" + leg, 0.62, 45, like=None if (front and first) else "KFL")
        stone(m, "P" + leg, (10, 6, 14), (0, -REACH, 0), B.QI, "L" + leg, seed=51, veins=0, tone=0.30, off=(0, -2.0, 3), like=None if (front and first) else "PFL")
        m.block("C" + leg, (9, 3, 4), (0, -3.2, 10.6), B.QI, "P" + leg, ramp=LAVA, tone=lambda p: 0.66 - 0.5 * (np.floor((p[..., 0] + 4.5) / 1.5) % 2), form=0.0, rough=0.0, edge=0.0, seed=52, like=None if (front and first) else "CFL")
    # the tail
    stone(m, "Tail", (9, 9, 17), (0, 6, -33), B.QI, "Body", seed=55, veins=11.5, off=(0, 0, -7))
    molten(m, "Tail2", (6, 6, 15), (0, 0, -15), B.QI, "Tail", 0.56, 56, off=(0, 0, -6))
    # its fire: a drawing for each side of it that an eye may be on
    m.pair("FireA", C.comet(28, 38, 4, 3), (0, 18, 24), 0.85, "Body", roll=48)                 # the mane
    m.pair("FireB", C.comet(24, 32, 4, 9), (0, 21, 5), 0.72, "Body", roll=52)                  # over the shoulders
    m.pair("FireC", C.comet(24, 40, 4, 15), (0, 1, -27), 0.95, "Tail2", roll=82)               # the tail
    m.pair("FireD", C.comet(20, 26, 4, 21), (0, 17, -24), 0.66, "Body", roll=50)               # the rump
    m.flat("Pool", pool(), (0, -4.0, 2), q_axis("x", -90), 2.2)                     # (it waits under the floor)
    return m


FIRES = ("FireA", "FireB", "FireC", "FireD")


def bent(hip, foot):
    """The turns of a leg's two halves (degrees, in the world) that put its paw's joint at a place: (y, z) of both; it bends backward."""
    dy, dz = foot[0] - hip[0], foot[1] - hip[1]
    r = min(2 * REACH - 0.3, max(6.0, math.hypot(dy, dz)))
    along = math.degrees(math.atan2(-dz, -dy))
    a = math.degrees(math.acos(r / (2 * REACH)))
    return along + a, along - a


def stands(c, f, y=0.0, z=0.0, pitch=0.0, roll=0.0, yaw=0.0, feet=None, neck=0.0, head=0.0, look=0.0, tilt=0.0, jaw=4.0, tail=0.0, sway=0.0, curl=0.0, ears=0.0, fire=1.0, paws=None):
    """The whole of it at a frame. y, z: its body off its place; pitch: nose down; feet: {leg: (up, along)} of its paws, else where they stand;
    neck, head: down; look: to its left; tail: up; jaw: how far open; fire: how large its flames are."""
    c.at("Body", f, 0, y, z)
    q = q_mul(q_mul(q_axis("y", yaw), q_axis("x", pitch)), q_axis("z", roll))
    c.turn("Body", f, q)
    r = B.q_to_mat(q_axis("x", pitch))[:3, :3]
    for leg, hip in HIPS.items():
        at = r @ np.array(hip) + np.array((0, HIGH + y, z))
        up, along = (feet or {}).get(leg, (0.0, STAND[leg]))
        u, l = bent((at[1], at[2]), (up + 5.0, along - 1.0))
        c.turn("U" + leg, f, q_axis("x", u - pitch)), c.turn("L" + leg, f, q_axis("x", l - u))
        c.turn("P" + leg, f, q_axis("x", -l + (paws or {}).get(leg, 0.0)))
    c.turn("Neck", f, q_mul(q_axis("y", 0.45 * look), q_axis("x", neck)))
    c.turn("Head", f, q_mul(q_mul(q_axis("y", 0.55 * look), q_axis("x", head)), q_axis("z", tilt)))
    c.turn("Jaw", f, q_axis("x", jaw))
    c.turn("Tail", f, q_mul(q_axis("y", sway), q_axis("x", 24 - tail))), c.turn("Tail2", f, q_mul(q_axis("y", 1.4 * sway), q_axis("x", -10 - 0.6 * tail + curl)))
    for i in (1, 2):
        c.by("Ear%d" % i, f, q_axis("x", ears))
    for i, n in enumerate(FIRES):
        for s in c.both(n):
            c.big(s, f, max(0.03, fire * (1 + 0.10 * math.sin(TAU * round(c.length / 13) * f / c.length + 1.9 * i))))


def _burns(c, every=5):
    for i, n in enumerate(FIRES):
        c.flick(n, every, start=i)


def loop(m):
    c = C.Clip(m, 144, True)
    for f in range(0, 145, 3):
        a = TAU * f / 144
        breath = math.sin(2 * a)
        look = 34 * C.ease(24, 40, f) * (1 - C.ease(84, 104, f))
        flick = 26 * math.exp(-((f - 60) / 3.0) ** 2) + 20 * math.exp(-((f - 69) / 3.0) ** 2)
        stands(c, f, y=0.9 * breath, pitch=0.8 * math.sin(2 * a + 0.8), neck=-3 + 2.5 * math.sin(2 * a + 1.0), head=7 - 0.10 * look + 2.0 * math.sin(a), look=-look, tilt=0.18 * look, jaw=9 + 6 * max(0.0, breath) + 4 * math.sin(4 * a),
               tail=8 * math.sin(a), sway=15 * math.sin(3 * a), curl=8 * math.sin(2 * a), ears=-flick, fire=1.0)
    _burns(c)
    for s in ("Pool",):
        c.show(s, 0, False)
    return c


def run(m):
    """A gallop: the hind pair pushes, it flies, the front pair takes it."""
    n = 26
    c = C.Clip(m, n, True)
    phase = {"BL": 0.0, "BR": 0.10, "FL": 0.46, "FR": 0.58}
    for f in range(0, n + 1):
        t = f / n
        a = TAU * t
        feet, paws = {}, {}
        for leg, p in phase.items():
            u = (t - p) % 1.0
            mid = 15.0 if leg[0] == "F" else -20.0
            if u < 0.36:                                                     # on the ground: it goes back under the body
                q = u / 0.36
                feet[leg], paws[leg] = (0.0, mid + 25 - 52 * q), 28 * C.share(0.6, 1, q)
            else:
                q = (u - 0.36) / 0.64
                e = q * q * (3 - 2 * q)
                feet[leg], paws[leg] = (15 * math.sin(math.pi * q) ** 0.8, mid - 27 + 52 * e), 46 * math.sin(math.pi * q) * (1 - 0.6 * q)
        stands(c, f, y=1 + 5.5 * math.sin(a + 2.5), z=1.5 * math.sin(a), pitch=9.5 * math.sin(a + 0.6), feet=feet, paws=paws, neck=16 - 9 * math.sin(a + 0.6), head=-6 - 5 * math.sin(a + 0.2), jaw=17 + 7 * math.sin(a), tail=22 + 14 * math.sin(a - 0.8),
               sway=5 * math.sin(a), curl=16 * math.sin(a - 1.8), ears=-34, fire=1.06)
    _burns(c, 4), c.show("Pool", 0, False)
    return c


def through(keys, f):
    """A value on its way through (frame, value) pairs, softly."""
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            return v0 + (v1 - v0) * C.ease(f0, f1, f)
    return keys[-1][1]


def bite(m):
    """The jaws shut at frame 23: 383 ms."""
    n = 48
    c = C.Clip(m, n)
    for f in range(0, n + 1):
        low = through(((0, 0), (11, 1), (17, 0.1), (23, -0.5), (33, -0.2), (48, 0)), f)                    # it crouches, then it is off the ground
        z = through(((0, 0), (11, -11), (23, 25), (33, 21), (48, 0)), f)
        shut = C.ease(20, 23, f)
        hold = C.share(23, 25, f) * (1 - C.ease(34, 40, f))
        shake = math.sin(TAU * (f - 23) / 6.5) * hold
        rear = through(((0, 0), (11, 3), (19, -19), (23, -7), (31, -3), (48, 0)), f)
        feet = {}
        for leg in HIPS:
            front = leg[0] == "F"
            off = C.ease(11, 17, f) * (1 - C.ease(22 if leg != "FR" else 24, 28, f))
            to = STAND[leg] + (25 if front else 9) * C.ease(12, 24, f) * (1 - C.ease(36, 47, f))
            feet[leg] = ((17 if front else 0) * off + (4 * math.sin(math.pi * C.share(36, 47, f))), to + (8 * off if front else 0))
        stands(c, f, y=-8.5 * low, z=z, pitch=rear, roll=6 * shake, feet=feet, paws={k: (34 if k[0] == "F" else 0) * v[0] / 17 for k, v in feet.items()}, neck=through(((0, 0), (11, 19), (19, -14), (23, 12), (33, 12), (48, -2)), f),
               head=through(((0, 6), (11, -4), (19, -25), (23, 6), (33, 9), (48, 7)), f), look=22 * shake, tilt=20 * shake, jaw=through(((0, 8), (10, 14), (18, 50), (21, 50), (23, 3), (36, 5), (48, 9)), f),
               tail=through(((0, 0), (11, -14), (20, 36), (34, 18), (48, 0)), f), sway=12 * shake, ears=through(((0, 0), (9, -40), (36, -40), (48, 0)), f), fire=1 + 0.35 * C.ease(12, 22, f) * (1 - C.ease(32, 46, f)))
    _burns(c, 4), c.show("Pool", 0, False)
    return c


def comes(m):
    n = 60
    c = C.Clip(m, n)
    for f in range(0, n + 1):
        up = C.ease(5, 27, f)
        heave = math.sin(math.pi * C.share(12, 30, f))
        shake = math.sin(TAU * (f - 33) / 7.0) * C.share(33, 36, f) * (1 - C.ease(46, 55, f))
        feet = {}
        for leg in HIPS:
            front = leg[0] == "F"
            out = C.ease(9 if leg == "FL" else 12, 17 if leg == "FL" else 20, f) if front else C.ease(24 if leg == "BL" else 27, 32 if leg == "BL" else 35, f)
            deep = -70 * (1 - up) if not front else -58 * (1 - out)
            feet[leg] = (deep * (1 - out) + 7 * math.sin(math.pi * out), STAND[leg] + (6 if front else -2) * (1 - out))
        stands(c, f, y=-70 * (1 - up) + 4 * heave - 3 * C.ease(27, 31, f) * (1 - C.ease(31, 38, f)), z=-7 * (1 - up), pitch=-34 * (1 - C.ease(16, 34, f)), roll=11 * shake, yaw=3 * shake, feet=feet, neck=-8 + 8 * up, head=through(((0, -24), (20, -14), (32, 9), (60, 7)), f),
               look=20 * shake, tilt=-16 * shake, jaw=through(((0, 30), (24, 36), (32, 8), (60, 9)), f), tail=through(((0, -10), (30, 26), (60, 0)), f), sway=24 * shake, ears=-30 * abs(shake), fire=through(((0, 0.4), (30, 1.0), (40, 1.35), (52, 1.0), (60, 1.0)), f))
    _burns(c)
    c.flick("Pool", 5)
    for f, k in ((0, 0.10), (9, 0.92), (30, 1.0), (44, 0.80), (57, 0.10)):
        c.big("Pool", f, k), c.at("Pool", f, 0, 5.0, 0)
    c.show("Pool", 0), c.show("Pool", 57, False)
    return c


def goes(m):
    n = 54
    c = C.Clip(m, n)
    for f in range(0, n + 1):
        lie = C.ease(0, 20, f)
        sink = C.ease(27, 52, f)
        feet = {leg: (-60 * sink + (1.5 if leg[0] == "F" else 0), STAND[leg] + (17 if leg[0] == "F" else 12) * lie) for leg in HIPS}
        stands(c, f, y=-26 * lie - 62 * sink, pitch=2 * lie + 5 * sink, roll=3 * lie, feet=feet, paws={"FL": -4 * lie, "FR": -4 * lie}, neck=34 * lie, head=-20 * lie, look=-18 * lie * (1 - sink), jaw=9 * (1 - lie), tail=-16 * lie, sway=30 * lie, curl=8 * lie,
               ears=-22 * lie, fire=max(0.0, 1 - 0.92 * C.ease(8, 36, f)))
    _burns(c)
    for n_ in FIRES:
        c.show(n_, 0) if n_ in m.shapes(n_) else None
        for s in c.both(n_):
            c.show(s, 0), c.show(s, 38, False)
    c.flick("Pool", 5)
    for f, k in ((16, 0.10), (28, 0.85), (44, 1.0), (54, 0.08)):
        c.big("Pool", f, k), c.at("Pool", f, 0, 5.0, 0)
    c.show("Pool", 0, False), c.show("Pool", 16), c.show("Pool", 53, False)
    for name, node in m.nodes.items():                                         # under the floor by now: and gone
        if node.shape is not None and name != "Pool" and not name.startswith("Fire"):
            c.show(name, 0), c.show(name, 53, False)
    return c


CLIPS = {"On": comes, "Loop": loop, "Run": run, "Bite": bite, "Off": goes}
_IT = []


def built():
    if not _IT:
        m = wolf()
        model, atlas, n = m.finish()
        _IT.append((model, atlas, {k: f(m).write() for k, f in CLIPS.items()}, n, m))
    return _IT[0]


def export():
    model, atlas, clips, n, m = built()
    pid = "Rpg_" + NAME
    P.write_model(NAME, pid, model, atlas, clips, NAME, {"Min": {"X": -0.4, "Y": 0.0, "Z": -0.7}, "Max": {"X": 0.4, "Y": 1.2, "Z": 0.9}}, loops=("Loop", "Run"))
    path = os.path.join(P.REPO, "assets", "Server", "Models", pid + ".json")
    asset = json.load(open(path))
    asset["Light"] = LAMP
    asset["Particles"] = [{"SystemId": EMBERS, "TargetNodeName": node} for node in ("Slab2", "Tail2")]
    with open(path, "w") as f:
        json.dump(asset, f, indent=2)
        f.write("\n")
    print("wolf    %s, %d nodes, texture %s, %d KB of clips" % (pid, n, atlas.shape[1::-1], sum(len(json.dumps(c)) for c in clips.values()) // 1024))


def seen(clip, frame, size=(420, 330), block=150.0, ground="meadow", foe=False, high=0.62, turn=0.0, ssaa=2, ahead=0.1, who=None):
    """It on a ground of the stand-ins', from where a fight's eye is; who: a stand-in beside it, for its size."""
    import fast3 as F
    model, atlas, clips, _n, _m = built()
    s = F.Scene()
    th = C.theatre(ground)
    side, seat = (-1, 4.0) if foe else (1, -2.6)
    th.ground.put(s, [], (int(seat) - 5, int(seat) + 5, -5, 5))
    if who:
        th.body(s, {"name": who, "foe": False, "box": (0.23, 0.2, 0.39, 1.89), "at": (seat - 1.5, -0.4, 0.0), "turns": 0, "down": False, "clip": "idle", "since": 900}, 0)
    mdl = F.Model(model, atlas, clips)
    s.add(mdl, mdl.pose(clip, frame * 1000 / 60.0, loops=clip in ("Loop", "Run")), F.turned(90 * side + turn), 1.0, (seat, 0.0, 0.0))
    eye, lk = (-1.2, 7.62, 10.15), (seat + side * ahead, high, 0.0)
    fov = 2 * math.degrees(math.atan(size[1] / block / 2 / math.dist(eye, lk)))
    return Image.fromarray(s.picture(eye, lk, fov, size, ssaa, F.light(12)))


def sheet(path, cell=(330, 260), block=125.0, moments=None, cols=6):
    moments = moments or [("On", f) for f in (6, 14, 20, 27, 38, 50)] + [("Loop", f) for f in (0, 30, 62)] + [("Run", f) for f in (0, 4, 9, 13, 17, 22)] + [("Bite", f) for f in (8, 11, 17, 21, 23, 28, 36)] + [("Off", f) for f in (10, 20, 34, 46)]
    board = Image.new("RGB", (cell[0] * cols, cell[1] * -(-len(moments) // cols)), (16, 18, 24))
    for i, (c, f) in enumerate(moments):
        x, y = (i % cols) * cell[0], (i // cols) * cell[1]
        board.paste(seen(c, f, cell, block, who="Warrior" if (c, f) == ("Loop", 0) else None), (x, y))
        P.label(board, (x + 6, y + 4), "%s %.2f s" % (c, f / 60.0))
    board.save(path)
    print(path, board.size)


if __name__ == "__main__":
    os.makedirs(P.OUT, exist_ok=True)
    if sys.argv[1:2] == ["export"]:
        export()
    elif sys.argv[1:2] == ["grounds"]:                          # as large as a fight shows it, on four grounds, and at half that
        board = Image.new("RGB", (330 * 4, 260 * 2 + 130), (16, 18, 24))
        for i, g in enumerate(("meadow", "earth", "sand", "snow")):
            for k, (c, f) in enumerate((("Loop", 0), ("Bite", 21))):
                board.paste(seen(c, f, (330, 260), 125.0, g), (330 * i, 260 * k))
            board.paste(seen("Loop", 30, (330, 260), 125.0, g).resize((165, 130), Image.LANCZOS), (330 * i, 520)), board.paste(seen("Run", 9, (330, 260), 125.0, g, foe=True).resize((165, 130), Image.LANCZOS), (330 * i + 165, 520))
        board.save(P.OUT + "wolf_grounds.png")
        print(P.OUT + "wolf_grounds.png")
    else:
        model, atlas, clips, n, _m = built()
        print("%d nodes, texture %s, clips %s KB" % (n, atlas.shape[1::-1], {k: len(json.dumps(v)) // 1024 for k, v in clips.items()}))
        sheet(P.OUT + "wolf.png")
