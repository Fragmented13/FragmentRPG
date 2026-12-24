"""What the forms bring (Dec 22): twenty-one more things a body wears, a shard of ice, the lines between two bodies, who stands beside
the band, and what flies whole. Drawn as worn3 draws (Rig, Piece: On, Loop, Off), written into the pack with worn3's.

    worn        ash, slabs, fists, dizzy, die, cracked die, plates, bared, turned, wounds, face, mist, stoneskin, ribbon, trail, nail, copper,
                deep burn, hearth, petals, bomb
    motes       ice
    lines       thread, red thread, rope, shaft: one bead, a stick along the line; the stage lays them end to end (stage/Extras.Rope)
    guests      banner, great die, firefly, sun, great shield, standing arrows
    shots       rock, bomb, shield, sunbeam, lightning
    colours     the entity effects a body is coloured with for as long as a state holds (FragmentRPG_Look_<Colour>)

What has a count (a die's face, stones up a body, arrows in the ground) has a Loop for each.

python3 worn4.py [names]    the pictures: PROP3_OUT/forms_<table>.png, each on a body (or on the lawn) in four moments
python3 worn4.py export     every file of worn3 and of this one, rpg/worn.json, rpg/motes.json
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
import mat3 as M3
import prop3 as P
import sculpt as S
import worn3 as W
from blocky import Node, Shape, q_axis, q_mul
from worn3 import BEAST, D, LEAN, LIE, LOOP, OFF, ON, PERSON, PX, RED, TAU, oval, plain, scatter, still


class Rig(W.Rig):
    """worn3's, and it knows which count the clip it writes is for (self.now; 0 while it comes, -1 while it goes)."""
    now = 0

    def clip(self, kind, count=0):
        self.now = {"On": 0, "Off": -1}.get(kind, count)
        return super().clip(kind, count)


ASH = ["#231f1f", "#3f3a39", "#645d5a", "#8b837e", "#b5ada6", "#d8d2cb", "#f1ede8"]
FOG = ["#5f6c80", "#76849a", "#8f9db1", "#a7b4c5", "#bfcad7", "#d4dce5", "#e6ebf0"]
GORE = ["#2a040a", "#5c0a18", "#97142a", "#c92238", "#e24a52", "#f59a90", "#ffd8ce"]
COPPER = S.pal(k0="2e120a", k1="6a2c14", k2="a84e22", k3="d97c3a", k4="f4b06a", k5="ffe2b4")
COPPER_KEYS = ("k0", "k1", "k2", "k3", "k4", "k5")
ROCK = S.pal(g0="211f24", g1="3a373f", g2="57535c", g3="7a767e", g4="a29ea4", g5="d3d0d2")
ROCK_KEYS = ("g0", "g1", "g2", "g3", "g4", "g5")
IVORY = ["#5a3410", "#a8691a", "#e0a838", "#ffd970", "#ffedb0", "#fff9e4", "#ffffff"]


# ------------------------------------------------------------------------------------------------ small drawings
DIGITS = {
    "0": ".####. ###### ##..## ##..## ##..## ##..## ##..## ###### .####.", "1": "..##.. .###.. ####.. ..##.. ..##.. ..##.. ..##.. ###### ######",
    "2": ".####. ###### ##..## ....## ...##. ..##.. .##... ###### ######", "3": ".####. ###### ##..## ....## ..###. ....## ##..## ###### .####.",
    "4": "...### ..#### .##.## ##..## ##..## ###### ###### ....## ....##", "5": "###### ###### ##.... #####. ###### ....## ##..## ###### .####.",
    "6": ".####. ###### ##.... #####. ###### ##..## ##..## ###### .####.", "7": "###### ###### ....## ...##. ...##. ..##.. ..##.. ..##.. ..##..",
    "8": ".####. ###### ##..## ##..## .####. ##..## ##..## ###### .####.", "9": ".####. ###### ##..## ##..## ###### .##### ....## ###### .####."}


def number(n):
    """A number as a mask, nine rows high."""
    rows = [[], [], [], [], [], [], [], [], []]
    for c in str(n):
        for y, line in enumerate(DIGITS[c].split()):
            rows[y] += [ch == "#" for ch in line] + [False]
    return np.array(rows, bool)[:, :-1]


def die_pic(paint=IVORY, r=15.5, crack=False):
    """A die of twenty: its six-sided outline, the face that is up and the slants round it."""
    w = int(2 * r + 3)
    c = w / 2
    d = D.Ink(w, w)
    hexa = [(c + r * math.cos(math.radians(60 * i - 90)), c + r * math.sin(math.radians(60 * i - 90))) for i in range(6)]
    top = [(c + r * 0.70 * math.cos(math.radians(120 * i - 90)), c + 1.2 + r * 0.70 * math.sin(math.radians(120 * i - 90))) for i in range(3)]
    m = d.poly(hexa)
    d.contour(0, 0, over=m)
    d.lay(m, 3)
    # the slants: light from up and to the left
    for i, tone in ((5, 4), (0, 4), (1, 3), (2, 2), (3, 1), (4, 3)):
        a, b = hexa[i], hexa[(i + 1) % 6]
        near = min(top, key=lambda q: math.hypot(q[0] - (a[0] + b[0]) / 2, q[1] - (a[1] + b[1]) / 2))
        d.lay(d.poly([a, b, near]) & m, tone)
    d.lay(d.poly(top), 5)
    for i in range(3):
        a, b = top[i], top[(i + 1) % 3]
        d.lay(d.stroke(a[0], a[1], b[0], b[1], 0.55) & m, 6 if i == 2 else 2)
    pic = np.array(d.image([paint]))
    if crack:
        line = [(c + 3, c - r - 1), (c - 2.5, c - r * 0.42), (c + 2.5, c - r * 0.05), (c - 3.5, c + r * 0.38), (c + 1.0, c + r + 1)]
        for a, b in zip(line, line[1:]):
            pic[d.stroke(a[0], a[1], b[0], b[1], 1.5)] = (20, 14, 14, 255)
        gap = d.poly([(c + r * 0.36, c - r - 1), (c + r + 1, c - r - 1), (c + r + 1, c - r * 0.12), (c + r * 0.56, c - r * 0.34)])
        pic[gap] = 0
    return pic


def number_pics(ink=(58, 30, 8), lit=(255, 249, 228)):
    """The twenty numbers of a die, dark in a light edge, each in the middle of the same small picture."""
    out = []
    for f in range(1, 21):
        n = number(f)
        h, k = n.shape
        pic = np.zeros((11, 17, 4), np.uint8)
        x = (17 - k) // 2
        grow = np.zeros((11, 17), bool)
        for dy in range(3):
            for dx in range(3):
                grow[dy:dy + h, x + dx - 1:x + dx - 1 + k] |= n
        pic[grow] = tuple(lit) + (255,)
        pic[1:1 + h, x:x + k][n] = tuple(ink) + (255,)
        out.append(pic)
    return out


def hook(paint=D.LIGHT):
    """An arrow that comes from the right, turns round and goes back there."""
    d = D.Ink(35, 25)
    m = d.stroke(27, 19, 13, 19, 2.6) | d.stroke(13, 7, 24, 7, 2.6)
    m |= (np.abs(np.hypot(d.X - 13, d.Y - 13) - 6) < 2.6) & (d.X <= 13.5)
    m |= d.poly([(23, 0.5), (34, 7), (23, 13.5)])
    d.contour(0, 0, over=m)
    d.lay(m, 3)
    d.lay(m & (d.Y < 7.5) | d.stroke(27, 18, 13, 18, 1.0) & m, 5)
    return np.array(d.image([paint]))


def spiral(paint=D.LIGHT, r=11):
    w = 2 * r + 5
    c = w / 2
    d = D.Ink(w, w)
    m = np.zeros((w, w), bool)
    for i in range(170):
        a = TAU * 2.3 * i / 170
        q = 1.2 + (r - 1.0) * i / 170
        m |= d.disc(c + q * math.cos(a), c + q * math.sin(a), 0.7 + 1.1 * i / 170)
    d.contour(0, 0, over=m)
    d.lay(m, 5)
    return np.array(d.image([paint]))


def hole(i, w=25, h=21):
    """Where a plate of armour was: a torn edge of bright metal round a dark place, a rivet that still hangs."""
    d = D.Ink(w, h)
    out = [(1.5, 4), (8, 1), (15, 3), (23, 1.5), (22, 9), (24, 15), (16, 19.5), (9, 17.5), (2, 19.5), (3.5, 11)]
    if i % 2:
        out = [(w - x, y) for x, y in out]
    m = d.poly(out)
    inner = d.poly([(w / 2 + (x - w / 2) * 0.68, h / 2 + (y - h / 2) * 0.62) for x, y in out])
    d.contour(0, 0, over=m)
    d.lay(m, 4)
    d.lay(m & (d.Y < h * 0.4), 5)
    d.lay(inner, 0, 1)
    d.lay(inner & (d.Y > h * 0.56), 1, 1)
    d.lay((d.stroke(w * 0.34, h * 0.34, w * 0.50, h * 0.56, 0.8) | d.stroke(w * 0.50, h * 0.56, w * 0.42, h * 0.72, 0.8) | d.stroke(w * 0.50, h * 0.56, w * 0.68, h * 0.60, 0.8)) & inner, 3, 2)
    d.lay(d.disc(w * (0.2 if i % 2 else 0.8), 5, 1.3), 6)
    return np.array(d.image([D.STEEL, D.STONE, D.HOT]))


def mask(paint=D.LIGHT):
    """A small golden face on a shield: two eyes and a brave mouth, rays round it."""
    w, h = 27, 31
    c = w / 2
    d = D.Ink(w, h)
    m = d.poly([(2.5, 5), (8, 2.5), (c, 4.5), (w - 8, 2.5), (w - 2.5, 5), (w - 3.5, 17), (c + 5, 25.5), (c, 29), (c - 5, 25.5), (3.5, 17)])
    d.contour(0, 0, over=m)
    d.lay(m, 2)
    inner = d.poly([(5, 7), (9, 5.2), (c, 7), (w - 9, 5.2), (w - 5, 7), (w - 6, 16.4), (c + 4, 23.2), (c, 26), (c - 4, 23.2), (6, 16.4)])
    d.lay(inner, 4)
    d.lay(inner & (d.X + d.Y < 21), 5)
    for x in (c - 4.4, c + 4.4):
        d.lay(d.stroke(x, 11.6, x, 13.8, 1.6), 0)
        d.dot(x - 1, 11, 1, 6)
    d.lay(d.stroke(c - 6.8, 7.6, c - 2.6, 9.0, 0.8) | d.stroke(c + 6.8, 7.6, c + 2.6, 9.0, 0.8), 1)      # brows drawn together: brave
    d.lay(d.stroke(c - 3.4, 18.0, c, 19.8, 0.9) | d.stroke(c, 19.8, c + 3.4, 18.0, 0.9), 0)
    return np.array(d.image([paint]))


def rays(paint=D.LIGHT, r=17, many=8, tone=4):
    w = 2 * r + 3
    c = w / 2
    d = D.Ink(w, w)
    m = np.zeros((w, w), bool)
    for i in range(many):
        a = TAU * (i + 0.5) / many
        m |= d.poly([(c + r * math.cos(a), c + r * math.sin(a)), (c + r * 0.52 * math.cos(a + 0.2), c + r * 0.52 * math.sin(a + 0.2)), (c + r * 0.52 * math.cos(a - 0.2), c + r * 0.52 * math.sin(a - 0.2))])
    d.contour(1, 0, over=m)
    d.lay(m, tone)
    return np.array(d.image([paint]))


def cloud(salt, w=34, h=19, paint=FOG):
    d = D.Ink(w, h)
    m = np.zeros((h, w), bool)
    for i in range(6):
        x, r = w * (0.16 + 0.68 * i / 5), D.rnd(i, salt, 0.24, 0.40) * h
        m |= d.disc(x, h * 0.60 - r * 0.28, r)
    m &= d.Y < h * 0.82
    m &= ~((D.noise(d.X, d.Y, 3.0, salt + 3) > 0.80) & (d.Y > h * 0.55))
    d.lay(m, 2)
    d.lay(m & (D.noise(d.X, d.Y, 6.0, salt + 5) + (h * 0.45 - d.Y) / h > 0.48), 4)
    d.lay(m & (d.Y > h * 0.66), 1)
    return np.array(d.image([paint]))


def splat(salt, r=8, paint=GORE):
    w = 2 * r + 3
    c = w / 2
    d = D.Ink(w, w)
    m = d.disc(c, c, r * 0.52)
    for i in range(5):
        a, q = TAU * (i + D.rnd(i, salt, 0, 0.7)) / 5, D.rnd(i, salt + 1, 0.55, 0.95) * r
        m |= d.disc(c + q * math.cos(a), c + q * math.sin(a), D.rnd(i, salt + 2, 0.9, 1.9)) | d.stroke(c, c, c + q * 0.7 * math.cos(a), c + q * 0.7 * math.sin(a), 1.2)
    d.lay(m, 2)
    d.lay(m & (np.hypot(d.X - c + 1, d.Y - c + 1) < r * 0.40), 3)
    return np.array(d.image([paint]))


def bead(paint=GORE):
    """One drop, dark, with one light point."""
    d = D.Ink(9, 13)
    m = d.disc(4.5, 8.4, 3.4) | d.poly([(1.6, 7.4), (4.5, 0.5), (7.4, 7.4)])
    d.contour(0, 0, over=m)
    d.lay(m, 2)
    d.lay(d.disc(4.9, 8.8, 2.2), 3)
    d.lay(d.disc(3.4, 7.6, 0.9), 5)
    return np.array(d.image([paint]))


def beam(paint=D.LIGHT, w=25, h=100, frames=3):
    """A column of light that comes down on its point."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        c = w / 2
        v = np.clip((d.Y - h * 0.80) / (h * 0.20), 0, 1)
        half = (w * 0.44) * (1 - v ** 1.6) * (0.92 + 0.08 * math.cos(TAU * f / frames))
        edge = np.abs(d.X - c)
        top = np.clip(d.Y / (h * 0.22), 0, 1)                                    # it is ragged where it comes out of the sky
        gone = D.noise(d.X, d.Y + 9 * f, 4.0, 31) > top * 1.5
        d.lay((edge < half) & ~gone, 3)
        d.lay((edge < half * 0.72) & ~gone, 4)
        d.lay((edge < half * 0.46), 5)
        d.lay((edge < half * 0.22), 6)
        out.append(np.array(d.image([paint])))
    return out


def strike(paint=D.STORM, w=52, h=120, frames=3):
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        d.bolt(D.zigzag(w * (0.62, 0.44, 0.55)[f], 1, w * 0.5, h - 2, 8, 9.0, 211 + 17 * f), 2.0, 4.4, tones=(6, 4, 2))
        d.bolt(D.zigzag(w * 0.5, h * 0.42, w * (0.10, 0.92, 0.16)[f], h * 0.78, 4, 6.0, 260 + 9 * f), 0.9, 2.2, tones=(6, 4, 1))
        d.bolt(D.zigzag(w * 0.52, h * 0.22, w * (0.88, 0.14, 0.94)[f], h * 0.46, 3, 5.0, 290 + 9 * f), 0.8, 1.9, tones=(6, 4, 1))
        out.append(np.array(d.image([paint])))
    return out


def crest(left, paint=D.LIGHT, w=45, h=59):
    """One great shield of light, open between its lines so that who stands behind it is seen; left 3: whole; 2, 1: cracked, and pieces gone."""
    d = D.Ink(w, h)
    c = w / 2
    rim = [(1.5, 6), (12, 2.5), (c, 6.5), (w - 12, 2.5), (w - 1.5, 6), (w - 3, 32), (w - 11, 47), (c, 57), (11, 47), (3, 32)]
    m = d.poly(rim)
    inner = d.poly([(c + (x - c) * 0.84, 30 + (y - 30) * 0.86) for x, y in rim])
    line = m & ~inner
    line |= (d.stroke(c, 8, c, 55, 1.1) | d.stroke(4, 26, w - 4, 26, 1.1)) & m
    star = d.star(c, 26, 4, 12.5, 4.2, 0.0, 1.2)
    body = line | star
    if left < 3:
        crack = [[(9, 1), (15, 14), (8, 25), (18, 37), (13, 47)], [(w - 5, 29), (w - 16, 36), (w - 11, 45), (w - 21, 54)], [(c + 2, 4), (c - 4, 14), (c + 7, 22), (c + 2, 33)]][:3 - left + (left == 1)]
        cut = np.zeros((h, w), bool)
        for one in crack:
            for a, b in zip(one, one[1:]):
                cut |= d.stroke(a[0], a[1], b[0], b[1], 2.3)
        cut |= d.poly([(w - 13, 0), (w, 0), (w, 20), (w - 8, 15)])                  # a corner is gone
        if left == 1:
            cut |= d.poly([(0, 31), (10, 37), (14, 50), (0, 54)]) | d.poly([(0, 0), (12, 0), (9, 13), (0, 17)])
        body &= ~cut
        inner &= ~cut
    d.contour(1, 0, over=body)
    d.lay(body, 4)
    d.lay(line & body & (d.X + d.Y < 40), 6)
    d.lay(star & body, 5)
    d.lay(d.star(c, 26, 4, 8.5, 2.6, 0.0, 1.2) & body, 6)
    # a veil: every fourth pixel, so that it is a wall and not only a frame
    veil = inner & ~body & ((d.X.astype(int) + 2 * d.Y.astype(int)) % 5 == 0) & (left > 1 or D.noise(d.X, d.Y, 6.0, 9) > 0.45)
    d.lay(veil, 3)
    return np.array(d.image([paint]))


def disc_pic(paint=D.STEEL, r=15):
    """A round shield from above: a rim, a painted field, a boss."""
    w = 2 * r + 3
    c = w / 2
    d = D.Ink(w, w)
    q = np.hypot(d.X - c, d.Y - c)
    d.lay(q <= r + 0.6, 0)
    d.lay(q <= r, 3)
    d.lay((q <= r) & (d.X + d.Y < w), 5)
    d.lay(q <= r - 3.2, 2, 1)
    d.lay((q <= r - 3.2) & (np.abs(d.X - c) < 2.4) | (q <= r - 3.2) & (np.abs(d.Y - c) < 2.4), 4, 1)
    d.lay(q <= 4.6, 1)
    d.lay(q <= 3.8, 5)
    d.lay(np.hypot(d.X - c + 1, d.Y - c + 1) <= 1.6, 6)
    return np.array(d.image([paint, RED]))


# ------------------------------------------------------------------------------------------------ blocks
def rock_mat(contrast=1.2, bias=0.0):
    """Grey rock, with a light edge and a few dark cracks."""
    return M3.painted(ROCK, ROCK_KEYS, contrast=contrast, bias=bias, rim="g5", rim_amt=0.5)


def steel_mat(bias=-0.30):
    pal, keys = P.PAINTS["steel"]
    return M3.painted(pal, keys, contrast=1.15, bias=bias, rim=keys[-1], rim_amt=0.7)


def many(parts):
    """parts: (at, size, material, turn): boxes under one node."""
    def build(node, sc):
        for i, (at, size, mat, turn) in enumerate(parts):
            sc.rounded(node, "%s_%d" % (node.name, i), at, size, bevel=0, p=10.0, rot=turn or B.QI, material=mat)
    return build


def arrow_parts(node, length=62, turn=B.QI, thick=5, wood=(176, 124, 66), vane=(238, 226, 204), at=(0, 0, 0)):
    """An arrow whose point is at its node and whose vanes are length along z from it."""
    stick = Node(node.name + "_s", pivot=at, rot=turn)
    node.add(stick)
    stick.add(Node(node.name + "_a", pivot=(0, 0, length / 2), shape=Shape("box", (thick, thick, length), painter=plain(wood))))
    stick.add(Node(node.name + "_b", pivot=(0, 0, length - 8), shape=Shape("box", (thick * 3, 2, 14), painter=plain(vane))))
    stick.add(Node(node.name + "_c", pivot=(0, 0, length - 8), shape=Shape("box", (2, thick * 3, 14), painter=plain(vane))))


# ------------------------------------------------------------------------------------------------ worn
def ash(body):
    """Ash: grey flakes come down past the body and lie in heaps round its feet."""
    r = Rig("Ash")
    long = body is BEAST
    for x, z, i in scatter(body, 9 if long else 6, 0.92, 131):
        w, h = int(D.rnd(i, 132, 20, 32)), int(D.rnd(i, 133, 6, 12))
        mat = M3.painted(*P.ramp_of(ASH), contrast=1.0, bias=-0.16, rim=None)
        r.blocks(many([((0, h / 2, 0), (w, h, w * 0.8), mat, q_axis("y", 23 * i)), ((3, h * 0.9, -2), (w * 0.55, h * 0.8, w * 0.5), mat, q_axis("y", 23 * i + 30))]),
                 still(x, -1, z), late=0.06 * i, pop=1.1, comes=(0, 30, 0), goes=(0, -14, 0), step=LOOP)
    for i in range(16 if long else 12):
        x, z = oval(body, D.rnd(i, 134, 0.25, 1.35), TAU * D.rnd(i, 135))
        s, w = D.rnd(i, 136), 3 + i % 3
        chip = D.Ink(w + 1, w)
        chip.lay((chip.X + chip.Y > 1.5) | (i % 2 == 0), 1 + i % 4)
        r.flat(np.array(chip.image([ASH])), lambda t, x=x, z=z, s=s, i=i: (x + 12 * math.sin(TAU * (t + s) + i), 138 - ((t + s) % 1.0) * 134, z), k=2.2,
               size=lambda t, s=s: min(1.0, (1 - (t + s) % 1.0) * 7, ((t + s) % 1.0) * 6 + 0.02), late=0.1)
    return r


def slabs(body):
    """A shield of earth in broad slabs: they stand upright round the body and go slowly round it."""
    r = Rig("Slabs")
    a, b = (body[0] + 0.52) * PX, (body[1] + 0.52) * PX
    n = 5 if body is BEAST else 4
    y0 = 0.50 * body[2] * PX
    for i in range(n):
        w, h = (40, 54) if i % 2 else (46, 44)
        mat = rock_mat(1.3, -0.20)

        def at(t, i=i):
            q = TAU * (t / n + i / n)
            return a * math.cos(q), y0 + (5 if i % 2 else -5) * math.cos(TAU * t), b * math.sin(q)

        def turn(t, i=i):
            q = TAU * (t / n + i / n)
            return q_mul(q_axis("y", math.degrees(math.atan2(math.cos(q) * b, math.sin(q) * a))), q_axis("z", (-7, 5, 9, -4, 6)[i]))
        r.blocks(many([((0, 0, 0), (w, h, 10), mat, None), ((w * 0.16, h * 0.34, 2), (w * 0.72, h * 0.36, 12), mat, q_axis("z", 7)), ((-w * 0.24, -h * 0.30, 2), (w * 0.52, h * 0.34, 12), mat, q_axis("z", -6)),
                       ((w * 0.30, h * 0.54, 0), (w * 0.24, 10, 9), mat, q_axis("z", 14))]), at, turn=turn, late=0.08 * i, pop=1.12,
                 comes=(0, -y0 - 30, 0), goes=(0, -y0 - 30, 0))
    return r


def fists(body):
    """Fists of rough stone twice their size, one before the body and one behind it, that swing as it breathes."""
    r = Rig("Fists")
    mat = rock_mat(1.3, -0.24)
    where = ((14, 46, 34), (36, 58, -22)) if body is PERSON else ((78, 22, 44), (92, 26, -30))
    for i, (x, y, z) in enumerate(where):
        parts = [((0, 0, 0), (34, 28, 28), mat, None), ((-24, 5, 0), (20, 20, 20), mat, None)]
        parts += [((15, 9 - 7.5 * j, 0), (12, 6.4, 27), mat, None) for j in range(4)]
        parts += [((4, 13, 13 if i == 0 else -13), (18, 9, 9), mat, None)]
        r.blocks(many(parts), lambda t, x=x, y=y, z=z, i=i: (x + 3 * math.sin(TAU * (t + 0.5 * i)), y + 4 * math.sin(TAU * (2 * t + 0.5 * i)), z),
                 turn=lambda t, i=i: q_mul(q_axis("y", -14 + 20 * i), q_axis("z", 14 + 5 * math.sin(TAU * (t + 0.5 * i)))), late=0.12 * i, pop=1.35, comes=(-30, -30, 0), goes=(0, -40, 0))
    return r


def dizzy(body):
    """Dizzy: a spiral turns over its head and two stars reel round it."""
    r = Rig("Dizzy")
    r.flat(spiral(D.LIGHT, 11), still(0, 34, 4), k=2.1, turn=lambda t: q_mul(LEAN, q_axis("z", -360 * 2 * t)), step=5, pop=1.9, comes=(0, 30, 0), size=lambda t: 0.9 + 0.1 * math.sin(TAU * 2 * t))
    for i in range(2):
        s = i / 2
        r.flat(W.star(D.LIGHT, 6), lambda t, s=s: (32 * math.cos(-TAU * (t + s)), 26 + 7 * math.sin(TAU * (t + s)), 18 * math.sin(-TAU * (t + s))), k=1.7, late=0.15, pop=1.5)
    return r


def _die(name, k, up, lie=False):
    """A die on a rig of twenty counts: it rolls through its numbers as it comes, and has none as it goes."""
    r = Rig(name, steps=20)
    at = lambda t, dy=0.0, dz=0.0: (0, up + dy + (0 if lie else 4 * math.sin(TAU * t)), dz)
    how = dict(pop=1.5, comes=(0, 60 if lie else 46, 0), step=LOOP if lie else 10)
    r.flat(die_pic(), at, k=k, **how)
    p = r.flat(number_pics(), lambda t: at(t, -0.6 * k, 2.0), k=k, frame=lambda b: r.now - 1 if r.now > 0 else (7 * b + 3) % 20, shown=lambda t: True, **how)
    p.beats = 1
    return r


def die(body):
    """A die of twenty that lies open over his head, its number up; there is a picture of it for each of the twenty."""
    r = _die("Die", 1.9, 56)
    r.flat(W.flare(D.LIGHT, 6), lambda t: (24, 78, 2), k=1.6, size=lambda t: max(0.02, math.sin(TAU * t)), late=0.3)
    return r


def cracked_die(body):
    """A die with a crack through it and a corner gone turns slowly over its head."""
    r = Rig("Cracked_Die")
    r.flat(die_pic(D.SOUL, crack=True), lambda t: (0, 54 + 3 * math.sin(TAU * t), 0), k=1.9, pop=1.8, comes=(0, 40, 0), turn=lambda t: q_mul(LEAN, q_axis("z", 10 * math.sin(TAU * t))))
    for i in range(3):
        s = i / 3
        r.flat(W.spark(D.SOUL, 4, 3), lambda t, s=s, i=i: ((-12, 4, 14)[i] + 6 * ((t + s) % 1), 52 - 46 * ((t + s) % 1.0) ** 1.6, 4), size=lambda t, s=s: 1 - 0.7 * ((t + s) % 1.0), late=0.3)
    return r


def plates(body):
    """Slabs of torn off armour on his shoulders, one more for each, up to four."""
    r = Rig("Plates", steps=4)
    mat = steel_mat()
    for i, (x, y, z, turn) in enumerate(((-6, 98, 17, -16), (15, 102, 6, 14), (-19, 88, 20, -30), (3, 113, 8, 6))):
        p = r.blocks(many([((0, 0, 0), (27, 20, 7), mat, None), ((0, 5, 3), (19, 7, 5), mat, None), ((0, -8, 3), (22, 3, 5), mat, None)]), still(x, y, z),
                     turn=lambda t, turn=turn: q_mul(q_axis("z", turn), q_axis("x", -28)), late=0.05 * i, pop=1.5, comes=(40, 20, 0), step=LOOP)
        p.least = i + 1
    r.flat(W.flare(D.STEEL, 7), lambda t: (12, 112, 24), k=1.6, size=lambda t: max(0.02, math.sin(TAU * t) ** 3), late=0.3)
    return r


def bared(body):
    """Where its armour was: up to three torn places on its body, bright at the edge and dark within."""
    r = Rig("Bared", steps=3)
    for i, (x, y) in enumerate(((0, 4), (-26, -14), (24, 20))):
        p = r.flat(hole(i), still(x, y, 1.0 * i), k=1.7, late=0.0, pop=1.6, step=LOOP)
        p.least = i + 1
    return r


def turned(body):
    """A gold arrow over its head that turns round and points back at its own side."""
    r = Rig("Turned")
    r.flat(hook(D.LIGHT), lambda t: (6 + 7 * abs(math.sin(TAU * t)), 54, 0), k=2.1, pop=1.9, comes=(0, 40, 0), step=5)
    return r


def wounds(body):
    """Blows that were stopped: dark red splinters hang round the body and point at it, one for each, up to six."""
    r = Rig("Wounds", steps=6)
    pal = S.pal(w0="24050d", w1="560b1b", w2="9c1b2e", w3="dc3a48", w4="ff8a80", w5="ffd9cf")
    mat = M3.painted(pal, ("w0", "w1", "w2", "w3", "w4", "w5"), contrast=1.2, bias=-0.42, rim="w4", rim_amt=0.45)
    a, b = (body[0] + 0.52) * PX, (body[1] + 0.52) * PX
    for i in range(6):
        q = TAU * (0.08, 0.42, 0.22, 0.90, 0.60, 0.33)[i]
        y = (92, 70, 42, 58, 104, 108)[i] * (1 if body is PERSON else 0.86)
        x, z = a * math.cos(q), b * math.sin(q)
        aim = q_mul(q_axis("y", -math.degrees(q)), q_axis("z", (-16, 12, 8, -8, 14, -10)[i]))
        p = r.blocks(many([((0, 0, 0), (34, 11, 11), mat, aim), (tuple(B.q_to_mat(aim) @ np.array([-23, 0, 0])), (18, 6, 6), mat, aim)]),
                     lambda t, x=x, y=y, z=z, i=i: (x * (1 + 0.03 * math.sin(TAU * (3 * t + i / 6))), y + 1.5 * math.sin(TAU * (t + i / 6)), z), late=0.0, pop=1.4, goes=(0, -40, 0))
        p.least = i + 1
    return r


def face(body):
    """A small golden face on a shield looks out before the one it shields."""
    r = Rig("Face")
    x = (body[0] + 0.40) * PX
    r.flat(rays(D.LIGHT, 19, 9, 3), still(x, 68, 26), k=2.0, turn=lambda t: q_mul(LEAN, q_axis("z", 40 * t)), pop=1.8)
    r.flat(mask(D.LIGHT), lambda t: (x, 66 + 3 * math.sin(TAU * t), 32), k=2.0, pop=1.9, late=0.1, comes=(0, 30, 0))
    return r


def mist(body):
    """Mist: pale banks of it drift round the body at every height, until little more than its outline is seen."""
    r = Rig("Mist")
    long = body is BEAST
    for i in range(10 if long else 7):
        y = 12 + (92 if not long else 80) * ((i * 0.618) % 1.0)
        s, way = D.rnd(i, 151), 1 if i % 2 else -1
        a, b = (body[0] + 0.12) * PX, (body[1] + 0.22) * PX
        r.flat(cloud(160 + i % 4, 36, 19), lambda t, s=s, way=way, y=y, a=a, b=b, i=i: (a * math.cos(TAU * (way * t + s)), y + 5 * math.sin(TAU * (t + s)), b * math.sin(TAU * (way * t + s))), k=2.1,
               late=0.05 * i, pop=1.1, size=lambda t, i=i: 0.92 + 0.08 * math.sin(TAU * (t + i / 5)))
    return r


def stoneskin(body):
    """Stone that has grown up the body: two rows at first, a row more each turn, up to the shoulders."""
    r = Rig("Stoneskin", steps=4)
    mat = rock_mat(1.3, -0.22)
    a, b = 0.46 * PX, 0.44 * PX                    # clear of a hero's arms and of what it holds
    moss = M3.painted(S.pal(m0="1c2a16", m1="33491f", m2="4f6d2c", m3="76953f", m4="a4bd62", m5="d3dfa0"), ("m0", "m1", "m2", "m3", "m4", "m5"), contrast=1.1, bias=-0.1, rim=None)
    for row in range(5):
        y = 10 + 18 * row
        parts = []
        for j in range(6):
            q = TAU * (j + 0.5 * (row % 2)) / 6
            w = 30 + 4 * ((j + row) % 3)
            face_ = q_axis("y", math.degrees(math.atan2(math.cos(q), math.sin(q))))
            parts.append(((a * math.cos(q), (j % 2) * 2.5, b * math.sin(q)), (w, 17 + 2 * ((j + row) % 2), 12 + 3 * ((j + 2 * row) % 3)), mat, face_))
            if (3 * j + row) % 4 == 0:
                parts.append(((a * 1.12 * math.cos(q), 9 + (j % 2) * 2.5, b * 1.12 * math.sin(q)), (w * 0.62, 4, 9), moss, face_))
        p = r.blocks(many(parts), still(0, y, 0), late=0.0, pop=1.12, comes=(0, -30, 0), goes=(0, -y, 0), step=LOOP)
        p.least = max(1, row)
    return r


DEEP = ["#1c0206", "#4a0610", "#8e0c1c", "#d42230", "#ff5a4a", "#ffae86", "#ffe6cc"]


def deep_burn(body):
    """A Burn that does not go out: tall flames of a deep red, black at their feet."""
    r = Rig("Deep_Burn")
    long = body is BEAST
    fires = [W.flame(DEEP, 18, 31, salt=s) for s in (3, 11)]
    for x, z, i in scatter(body, 9 if long else 7, 0.90, 13):
        k = D.rnd(i, 15, 2.0, 2.9) * (0.90 if z > 0 else 1.15)
        p = r.flat(fires[i % 2], still(x, 31 * k / 2 * 0.86, z), k=k, frame=lambda b, i=i: b + 3 * i, late=0.04 * i, pop=1.6, step=LOOP)
        p.beats = 20
    for i in range(7):
        x, z = oval(body, D.rnd(i, 18, 0.5, 1.05), TAU * D.rnd(i, 19))
        start = D.rnd(i, 20)
        r.flat(W.spark(DEEP, 4 if i % 2 else 5, 3), lambda t, x=x, z=z, s=start, i=i: (x + 9 * math.sin(TAU * (t + s)), 14 + ((t + s) % 1.0) * 112, z),
               size=lambda t, s=start: 1.0 if (t + s) % 1.0 < 0.7 else 1 - ((t + s) % 1.0 - 0.7) / 0.3, late=0.2, shown=lambda t, s=start: 0.02 < (t + s) % 1.0 < 0.97)
    return r


def hearth(body):
    """A hearth's small flame in a ring of light over its head: it warms whoever stands on the other side."""
    r = Rig("Hearth")
    r.flat(W.ground_ring(D.HOT, 11, 2.2, 6, 4), lambda t: (0, 40 + 2 * math.sin(TAU * t), 0), k=2.0, turn=lambda t: q_mul(LEAN, q_axis("z", 60 * t)), pop=1.7)
    p = r.flat(W.flame(D.HOT, 15, 21, salt=5), lambda t: (0, 44 + 2 * math.sin(TAU * t), 3), k=1.9, pop=1.8, late=0.1)
    p.beats = 24
    return r


def petals(body):
    """Red petals lie round its feet, and a few still come down."""
    r = Rig("Petals")
    long = body is BEAST
    red = ["#4a0612", "#86101f", "#c4202f", "#ee4a4a", "#ff8f7c", "#ffd0c0", "#ffffff"]
    pics = []
    for j in range(3):
        d = D.Ink(9, 7)
        m = d.spindle(4.5, 3.5, 0.5 * j - 0.4, 4.4, 2.6, 0.7)
        d.lay(m, 2)
        d.lay(d.spindle(4.1, 3.0, 0.5 * j - 0.4, 3.0, 1.2, 0.7), 3)
        pics.append(np.array(d.image([red])))
    for x, z, i in scatter(body, 16 if long else 13, 1.12, 211):
        k = D.rnd(i, 212, 0.72, 1.25)
        r.flat(pics[i % 3], still(x * k, 1.0 + 0.2 * (i % 3), z * k), k=2.2, rest=q_mul(q_axis("y", 70 * i), LIE), both=True, late=0.04 * i, pop=1.4, comes=(0, 40, 0), step=LOOP)
    for i in range(6):
        x, z = oval(body, D.rnd(i, 214, 0.5, 1.3), TAU * D.rnd(i, 215))
        s = D.rnd(i, 216)
        r.flat(pics[i % 3], lambda t, x=x, z=z, s=s, i=i: (x + 12 * math.sin(TAU * (t + s) + i), 100 - ((t + s) % 1.0) * 96, z), k=2.0, turn=lambda t, i=i: q_mul(LEAN, q_axis("z", 40 * math.sin(TAU * (t + i / 6)))),
               size=lambda t, s=s: min(1.0, (1 - (t + s) % 1.0) * 7, ((t + s) % 1.0) * 6 + 0.02), late=0.2)
    return r


def ribbon(body):
    """A red ribbon tied round the body, its bow toward the eye, its two ends in the wind."""
    r = Rig("Ribbon")
    long = body is BEAST
    red, pale, dark = plain((206, 32, 46)), plain((246, 128, 112)), plain((134, 14, 32))
    n = 14
    if long:                                                    # round the barrel of the body, behind its shoulders
        x0, y0, ry, rz = -34, 74, 40, 0.60 * PX
    else:
        x0, y0, ry, rz = 0, 72, 0.40 * PX, 0.40 * PX

    def band(node, sc):
        for i in range(n):
            q = TAU * i / n
            for part, off, high, paint in (("a", 0, 13, red), ("e", 5.4, 3, pale)):
                if long:
                    at = (off, (ry + (0.6 if off else 0)) * math.sin(q), (rz + (0.6 if off else 0)) * math.cos(q))
                    turn = q_axis("x", -math.degrees(math.atan2(math.sin(q) / rz, math.cos(q) / ry)))
                    size = (high, TAU * max(ry, rz) / n + 3, 3)
                else:
                    at = ((ry + (0.6 if off else 0)) * math.cos(q), -off, (rz + (0.6 if off else 0)) * math.sin(q))
                    turn = q_axis("y", math.degrees(math.atan2(math.cos(q), math.sin(q))))
                    size = (TAU * ry / n + 3, high, 3)
                node.add(Node("%s_%s%d" % (node.name, part, i), pivot=at, rot=turn, shape=Shape("box", size, painter=paint)))
    r.blocks(band, still(x0, y0, 0), pop=1.4, turn=lambda t: q_axis("z", 7), step=LOOP)

    def bow(node, sc):
        for s in (-1, 1):
            node.add(Node("%s_l%d" % (node.name, s + 1), pivot=(s * 14, 4, 0), rot=q_axis("z", s * 20), shape=Shape("box", (22, 17, 6), painter=red)))
            node.add(Node("%s_i%d" % (node.name, s + 1), pivot=(s * 14, 4, 2), rot=q_axis("z", s * 20), shape=Shape("box", (13, 8, 5), painter=dark)))
        node.add(Node(node.name + "_k", shape=Shape("box", (11, 13, 10), painter=pale)))
    y = y0 + (4 if long else 0)
    r.blocks(bow, still(x0, y, rz + 5), pop=1.8, late=0.1, step=LOOP, turn=lambda t: q_axis("x", -20))
    for s in (-1, 1):
        def tail(node, sc, s=s):
            node.add(Node(node.name + "_a", pivot=(s * 4, -16, 0), rot=q_axis("z", s * 14), shape=Shape("box", (9, 30, 3), painter=red)))
            node.add(Node(node.name + "_b", pivot=(s * 9, -36, 1), rot=q_axis("z", s * 26), shape=Shape("box", (9, 18, 3), painter=dark)))
        r.blocks(tail, still(x0 + s * 5, y - 4, rz + 6), turn=lambda t, s=s: q_mul(q_axis("z", 10 * math.sin(TAU * (t + 0.25 * s))), q_axis("x", 6 * math.sin(TAU * (2 * t)))), late=0.15, pop=1.4)
    return r


def trail(body):
    """It drips: red drops fall from the body, and spots of them lie round its feet."""
    r = Rig("Trail")
    long = body is BEAST
    for x, z, i in scatter(body, 8 if long else 6, 1.05, 171):
        r.flat(splat(180 + i % 3, 8), still(x, 1.0, z), k=2.0, rest=LIE, both=True, late=0.07 * i, pop=1.5, step=LOOP)
    for i in range(7):
        x, z = oval(body, D.rnd(i, 172, 0.55, 1.0), TAU * D.rnd(i, 173, 0.02, 0.48))
        s = D.rnd(i, 174)
        top = (74 if not long else 62) * D.rnd(i, 175, 0.75, 1.1)
        r.flat(bead(), lambda t, x=x, z=z, s=s, top=top: (x, top * (1 - ((2 * t + s) % 1.0) ** 1.9), z + 4), k=1.9, late=0.2,
               size=lambda t, s=s: min(1.0, ((2 * t + s) % 1.0) * 5 + 0.02), shown=lambda t, s=s: (2 * t + s) % 1.0 < 0.95, step=4)
    return r


def nail(body):
    """An arrow stands in the ground through its foot and holds it there."""
    r = Rig("Nail")
    x, z = (12, 24) if body is PERSON else (-58, 34)
    turn = q_mul(q_axis("y", 24), q_axis("x", -62))

    def one(node, sc):
        arrow_parts(node, 74, turn, 6)
    r.blocks(one, still(x, 2, z), pop=1.0, comes=(20, 120, 40), step=LOOP)
    r.flat(W.ground_ring(D.DUST, 13, 3.0, 5, 3, 0.2, 7), still(x, 1.0, z), k=1.8, rest=LIE, both=True, late=0.35, pop=1.6, step=LOOP)
    return r


def copper(body):
    """A shaft of copper stands in its body, a coil round it, and crackles."""
    r = Rig("Copper")
    aim = np.array([-0.70, 0.42, 0.60])
    aim /= np.linalg.norm(aim)
    turn = q_mul(q_axis("y", math.degrees(math.atan2(aim[0], aim[2]))), q_axis("x", -math.degrees(math.asin(aim[1]))))
    mat = M3.painted(COPPER, COPPER_KEYS, contrast=1.2, bias=0.02, rim="k5", rim_amt=0.6)

    def one(node, sc):
        rod = Node(node.name + "_s", rot=turn)
        node.add(rod)
        sc.rounded(rod, node.name + "_a", (0, 0, 26), (8, 8, 60), bevel=0, p=10.0, material=mat)
        for j in range(4):
            sc.rounded(rod, "%s_r%d" % (node.name, j), (0, 0, 18 + 10 * j), (14, 14, 4), bevel=0, p=10.0, material=mat, rot=q_axis("z", 20 * j))
        sc.rounded(rod, node.name + "_t", (0, 0, 58), (12, 12, 8), bevel=0, p=10.0, material=mat)
    r.blocks(one, still(0, 0, -4), pop=1.0, comes=(-50, 50, 40), step=LOOP)
    p = r.flat(W.arcs(D.STORM, 20, 24, salt=190), still(-34, 28, 36), k=1.8, pop=1.7, step=LOOP, late=0.2)
    p.beats = 30
    r.flat(W.star(D.STORM, 6, 4, 0.35), still(-42, 30, 40), k=1.7, size=lambda t: 0.6 + 0.4 * abs(math.sin(TAU * 3 * t)), late=0.2, step=5)
    return r


# ------------------------------------------------------------------------------------------------ what flies in small pieces
def shard(body):
    """A splinter of ice, end over end."""
    r = Rig("Mote_Ice")
    r.blocks(W.crystal(40, 17, 11, (0, 0)), still(0, -14, 0), turn=lambda t: q_mul(q_axis("z", -360 * 2 * t), q_axis("y", 30)), step=5)
    return r


# ------------------------------------------------------------------------------------------------ the lines
def thread(body):
    """A stretch of a thread of light."""
    r = Rig("Line_Thread")
    glow, core = plain((255, 217, 92)), plain((255, 252, 232))

    def one(node, sc):
        node.add(Node(node.name + "_a", shape=Shape("box", (5, 5, 30), painter=glow, shading="fullbright")))
        node.add(Node(node.name + "_b", shape=Shape("box", (7, 7, 9), painter=core, shading="fullbright")))
    r.blocks(one, still(0, 0, 0), size=lambda t: 0.9 + 0.1 * math.sin(TAU * 2 * t), pop=1.8)
    return r


def red_thread(body):
    """A stretch of a red thread."""
    r = Rig("Line_Red_Thread")
    red, pale = plain((214, 34, 50)), plain((255, 150, 130))

    def one(node, sc):
        node.add(Node(node.name + "_a", shape=Shape("box", (5, 5, 30), painter=red, shading="fullbright")))
        node.add(Node(node.name + "_b", shape=Shape("box", (7, 7, 8), painter=pale, shading="fullbright")))
    r.blocks(one, still(0, 0, 0), size=lambda t: 0.9 + 0.1 * math.sin(TAU * 2 * t), pop=1.8)
    return r


def rope(body):
    """A stretch of rope, twisted."""
    r = Rig("Line_Rope")

    def one(node, sc):
        for j in range(4):
            c = (188, 146, 92) if j % 2 else (142, 100, 58)
            node.add(Node("%s_%d" % (node.name, j), pivot=(0, 0, -12 + 8 * j), rot=q_axis("z", 22 * j), shape=Shape("box", (7, 7, 9), painter=plain(c))))
    r.blocks(one, still(0, 0, 0), pop=1.4, step=LOOP)
    return r


def shaft(body):
    """A stretch of a long wooden shaft."""
    r = Rig("Line_Shaft")

    def one(node, sc):
        node.add(Node(node.name + "_a", shape=Shape("box", (11, 11, 32), painter=plain((186, 130, 70)))))
        node.add(Node(node.name + "_b", pivot=(0, 0, 11), shape=Shape("box", (14, 14, 5), painter=plain((112, 72, 34)))))
    r.blocks(one, still(0, 0, 0), pop=1.4, step=LOOP)
    return r


def bomb_worn(body):
    """A round black bomb that sits on a head, in three sizes: the more it was struck, the larger, and the redder its seams."""
    r = Rig("Bomb", steps=3)
    dark = S.pal(c0="121016", c1="1e1a25", c2="2e2838", c3="443c50", c4="645a72", c5="9a8fab")
    keys = ("c0", "c1", "c2", "c3", "c4", "c5")
    for step, big in ((1, 36), (2, 47), (3, 60)):
        y = 10 + big / 2

        def ball(node, sc, big=big, step=step):
            sc.rounded(node, node.name + "_0", (0, 0, 0), (big, big, big), bevel=round(big * 0.24), p=4.0, material=M3.painted(dark, keys, contrast=1.05, bias=-0.46, rim="c4", rim_amt=0.4))
            k = big / 36
            node.add(Node(node.name + "_c", pivot=(0, big * 0.53, 0), shape=Shape("box", (12 * k, 6 * k, 12 * k), painter=plain((104, 98, 116)))))
            node.add(Node(node.name + "_f", pivot=(3 * k, big * 0.53 + 8 * k, 0), rot=q_axis("z", -24), shape=Shape("box", (4 * k, 13 * k, 4 * k), painter=plain((202, 166, 112)))))
            for x, yy, w, h in ((-0.24, 0.24, 0.20, 0.10), (-0.32, 0.12, 0.08, 0.10)):      # a gleam, so that it reads as round and black
                node.add(Node("%s_g%d" % (node.name, int(-100 * x)), pivot=(x * big, yy * big, big * 0.505), shape=Shape("box", (w * big, h * big, 1.5), painter=plain((226, 220, 236)), shading="fullbright")))
            if step > 1:
                for j, (x, yy, w, h, turn) in enumerate(((0.10, -0.10, 0.44, 0.07, 18), (-0.12, -0.24, 0.30, 0.06, -26), (0.24, 0.10, 0.07, 0.30, 12))[:step]):
                    node.add(Node("%s_h%d" % (node.name, j), pivot=(x * big, yy * big, big * 0.505), rot=q_axis("z", turn), shape=Shape("box", (w * big, h * big, 1.5), painter=plain((255, 120, 44)), shading="fullbright")))
        p = r.blocks(ball, lambda t, y=y, s=step: (0, y + 1.2 * math.sin(TAU * (1, 2, 4)[s - 1] * t), 0), size=lambda t, s=step: 1 + (0.02, 0.04, 0.08)[s - 1] * math.sin(TAU * (1, 2, 4)[s - 1] * t), late=0.0, pop=1.5, comes=(0, 40, 0))
        p.only = step
        k = big / 36
        f = r.flat(W.star(D.HOT, 8, 7, 0.4), lambda t, y=y, big=big, k=k: (8 * k + 1.5 * math.sin(TAU * 5 * t), y + big * 0.53 + 16 * k + 1.5 * math.sin(TAU * 4 * t), 3), k=2.2, size=lambda t: 0.8 + 0.35 * math.sin(TAU * 7 * t), step=4, late=0.15)
        f.only = step
    return r


# ------------------------------------------------------------------------------------------------ who stands beside the band
def banner(body):
    """The band's banner: a pole driven into the ground, a red cloth that moves in the wind, a gold sign on it."""
    r = Rig("Guest_Banner")
    wood, gold = plain((122, 80, 44)), plain((246, 196, 76))

    def pole(node, sc):
        node.add(Node(node.name + "_p", pivot=(0, 74, 0), shape=Shape("box", (7, 150, 7), painter=wood)))
        node.add(Node(node.name + "_c", pivot=(20, 136, 0), shape=Shape("box", (56, 5, 5), painter=wood)))
        node.add(Node(node.name + "_t", pivot=(0, 153, 0), rot=q_axis("z", 45), shape=Shape("box", (13, 13, 8), painter=gold)))
        node.add(Node(node.name + "_e", pivot=(49, 136, 0), shape=Shape("box", (6, 9, 8), painter=gold)))
    r.blocks(pole, still(-12, 0, 0), pop=1.05, comes=(0, 90, 0), goes=(0, -60, 0), step=LOOP)
    for i in range(5):                                           # the cloth: five strips across, each a little after the one nearer the pole
        def strip(node, sc, i=i):
            c = (206, 38, 50) if i % 2 == 0 else (188, 30, 44)
            node.add(Node(node.name + "_a", pivot=(0, -34 + (0 if i in (1, 3) else -4), 0), shape=Shape("box", (10.4, 68 + (0 if i in (1, 3) else 8), 3), painter=plain(c))))
            if i in (1, 2, 3):
                node.add(Node(node.name + "_g", pivot=(0, -30, 1.4), shape=Shape("box", (10.4, (12, 34, 12)[i - 1], 2), painter=gold)))
            node.add(Node(node.name + "_h", pivot=(0, -4, 0.8), shape=Shape("box", (10.4, 5, 3), painter=gold)))
        r.blocks(strip, still(-4 + 10 * i, 134, 0), turn=lambda t, i=i: q_mul(q_axis("x", (4 + 2.2 * i) * math.sin(TAU * (2 * t - 0.13 * i))), q_axis("z", 3 * math.sin(TAU * (t - 0.1 * i)))), late=0.25, pop=1.05,
                 comes=(0, 0, 0), step=6)
    r.flat(W.ground_ring(D.DUST, 15, 4.0, 6, 3, 0.25, 9), still(-12, 1.0, 0), k=2.0, rest=LIE, both=True, late=0.35, pop=1.7, step=LOOP)
    return r


def great_die(body):
    """One great die that lies before the band with its number up, light on the ground round it; a picture for each of its twenty faces."""
    r = _die("Guest_Great_Die", 3.4, 56, lie=True)
    r.flat(W.ground_ring(D.LIGHT, 24, 3.0, 8, 4), still(0, 1.5, 0), k=2.4, rest=LIE, both=True, turn=lambda t: q_mul(q_axis("y", 90 * t), LIE), late=0.2, pop=1.4)
    return r


def firefly(body):
    """A firefly: a small dark body, wings that beat, a light under it that swells and shrinks."""
    r = Rig("Guest_Firefly")
    dark = plain((64, 50, 60))

    def bug(node, sc):
        node.add(Node(node.name + "_a", pivot=(4, 3, 0), shape=Shape("box", (11, 8, 8), painter=dark)))
        node.add(Node(node.name + "_h", pivot=(12, 4, 0), shape=Shape("box", (7, 7, 7), painter=plain((88, 68, 74)))))
        node.add(Node(node.name + "_l", pivot=(-6, 0, 0), shape=Shape("box", (12, 10, 10), painter=plain((255, 236, 140)), shading="fullbright")))
    r.blocks(bug, still(0, 0, 0), pop=1.6, turn=lambda t: q_axis("z", 8 * math.sin(TAU * t)))
    r.flat(W.flare(D.LIGHT, 13), still(-6, -1, 8), k=2.0, size=lambda t: 0.72 + 0.28 * math.sin(TAU * 2 * t), pop=1.9, step=5)
    wing = D.Ink(11, 7)
    wing.lay(wing.spindle(5.5, 3.5, 0.0, 5.4, 2.8, 0.7), 4)
    wing.lay(wing.spindle(5.5, 3.5, 0.0, 3.6, 1.2, 0.7), 6)
    pic = np.array(wing.image([D.AIR]))
    for s in (-1, 1):
        r.flat(pic, still(1, 11, 5 * s), k=1.9, both=True, turn=lambda t, s=s: q_mul(q_axis("x", -40 * s), q_axis("z", 50 + 34 * math.sin(TAU * 12 * t))), step=1, late=0.1)
    for i in range(3):
        s = i / 3
        r.flat(W.spark(D.LIGHT, 5, 2), lambda t, s=s: (-10 - 26 * ((t * 2 + s) % 1), -4 - 16 * ((t * 2 + s) % 1), 4), size=lambda t, s=s: 1 - (t * 2 + s) % 1, late=0.2)
    return r


def sun(body):
    """A small sun over the band: a round of light, two rings of rays that turn against each other."""
    r = Rig("Guest_Sun")
    w = 37
    d = D.Ink(w, w)
    q = np.hypot(d.X - w / 2, d.Y - w / 2)
    d.lay(q <= 17.6, 2)
    d.lay(q <= 16.4, 4)
    d.lay(q <= 13.5, 5)
    d.lay(np.hypot(d.X - w / 2 + 3, d.Y - w / 2 + 3) <= 9.0, 6)
    disc = np.array(d.image([D.LIGHT]))
    r.flat(rays(D.LIGHT, 32, 12, 3), still(0, 0, -3), k=2.6, turn=lambda t: q_mul(LEAN, q_axis("z", 60 * t)), pop=1.6)
    r.flat(rays(D.HOT, 25, 12, 4), still(0, 0, -1), k=2.6, turn=lambda t: q_mul(LEAN, q_axis("z", 15 - 30 * t)), pop=1.8, size=lambda t: 0.94 + 0.06 * math.sin(TAU * 2 * t))
    r.flat(disc, still(0, 0, 2), k=2.6, pop=1.5, size=lambda t: 0.97 + 0.03 * math.sin(TAU * t))
    return r


def great_shield(body):
    """One great shield of light before the band: whole, cracked, in pieces, as what it can still take runs out."""
    r = Rig("Guest_Great_Shield", steps=3)
    p = r.flat([crest(n) for n in (1, 2, 3)], lambda t: (0, 88 + 2 * math.sin(TAU * t), 0), k=2.9, pop=1.25, comes=(0, -60, 0), frame=lambda b: r.now - 1 if r.now > 0 else 2 if r.now == 0 else 0, step=10)
    p.beats = 1
    r.flat(W.ground_ring(D.LIGHT, 22, 2.6, 10, 4), still(0, 1.5, 0), k=2.6, rest=LIE, both=True, late=0.2, pop=1.4, step=LOOP)
    r.flat(W.flare(D.LIGHT, 8), lambda t: (-50 + 100 * ((2 * t) % 1.0), 150 - 44 * abs((2 * t) % 1.0 - 0.5), 6), k=1.7, size=lambda t: max(0.02, math.sin(math.pi * ((2 * t) % 1.0))), late=0.3)
    return r


def standing_arrows(body):
    """Arrows that fell and stand in the ground, two more for each turn it rains, up to twelve."""
    r = Rig("Guest_Standing_Arrows", steps=6)
    for i in range(12):
        x, z = 78 * D.rnd(i, 201, -1, 1), 104 * (2 * ((i * 0.618) % 1.0) - 1)
        turn = q_mul(q_axis("y", 250 + 40 * D.rnd(i, 202, -1, 1)), q_axis("x", -D.rnd(i, 203, 58, 78)))

        def one(node, sc, turn=turn, i=i):
            arrow_parts(node, 92 + 12 * (i % 3), turn, 8)
        p = r.blocks(one, still(x, -8, z), late=0.0, pop=1.0, comes=(-30, 130, 0), goes=(0, -40, 0), step=LOOP)
        p.least = i // 2 + 1
    return r


# ------------------------------------------------------------------------------------------------ what flies whole
def rock(body):
    """A boulder out of the sky, glowing in its cracks, a tail of fire over it."""
    r = Rig("Shot_Rock")
    pal = S.pal(r0="140d10", r1="2c1f22", r2="4a3634", r3="6e5148", r4="98735f", r5="c9a184")
    mat = M3.painted(pal, ("r0", "r1", "r2", "r3", "r4", "r5"), contrast=1.2, bias=-0.06, rim="r5", rim_amt=0.4)
    hot = plain((255, 140, 40))
    parts = [((0, 0, 0), (46, 42, 44), mat, None), ((12, 12, 8), (32, 30, 34), mat, q_axis("y", 24)), ((-14, -8, 6), (30, 30, 36), mat, q_axis("z", 20)), ((4, -16, -8), (34, 24, 30), mat, q_axis("y", -18))]

    def one(node, sc):
        many(parts)(node, sc)
        for j, (at, size, turn) in enumerate((((-6, 6, 22), (26, 5, 5), 24), ((10, -10, 24), (22, 5, 5), -38), ((-18, -4, 24), (5, 22, 5), 12), ((20, 14, 20), (5, 20, 8), -16), ((0, 22, 10), (28, 4, 5), 8))):
            node.add(Node("%s_g%d" % (node.name, j), pivot=at, rot=q_axis("z", turn), shape=Shape("box", size, painter=hot, shading="fullbright")))
    r.blocks(one, still(0, 0, 0), turn=lambda t: q_axis("z", 360 * t), step=5)
    for i in range(6):
        k = (3.4, 2.9, 2.7, 2.4, 2.1, 2.0)[i]
        p = r.flat(W.flame(D.HOT, salt=60 + i % 3), still((-2, -22, 20, -34, 32, 4)[i], 44 + (8, 0, 2, -14, -12, 34)[i], -8 + 3 * (i % 3)), k=k, frame=lambda b, i=i: b + 2 * i, step=LOOP)
        p.beats = 48
    return r


def bomb(body):
    """A round bomb with a fuse that burns."""
    r = Rig("Shot_Bomb")
    dark = S.pal(c0="17131c", c1="272130", c2="3a3146", c3="54475f", c4="7a6a80", c5="b3a2ad")

    def one(node, sc):
        sc.rounded(node, node.name + "_0", (0, 0, 0), (28, 28, 28), bevel=6, p=4.0, material=M3.painted(dark, ("c0", "c1", "c2", "c3", "c4", "c5"), contrast=1.0, bias=-0.35, rim="c4", rim_amt=0.4))
        node.add(Node(node.name + "_f", pivot=(6, 18, 0), rot=q_axis("z", -24), shape=Shape("box", (5, 14, 5), painter=plain((186, 150, 100)))))
    r.blocks(one, still(0, 0, 0), turn=lambda t: q_axis("z", -360 * 3 * t), step=4)
    r.flat(W.star(D.HOT, 7, 6, 0.4), lambda t: (28 * math.sin(TAU * 3 * t + 0.3), 28 * math.cos(TAU * 3 * t + 0.3), 6), k=2.0, size=lambda t: 0.7 + 0.3 * math.sin(TAU * 9 * t), step=3)
    return r


def shield(body):
    """The tank's own shield, lying flat, turning as it flies."""
    r = Rig("Shot_Shield")
    r.flat(disc_pic(), still(0, 3.5, 0), k=2.0, rest=LIE, both=True, turn=lambda t: q_mul(q_axis("y", 360 * 5 * t), LIE), step=3)
    mat = steel_mat()
    r.blocks(many([((26, 0, 0), (12, 6, 26), mat, None), ((-26, 0, 0), (12, 6, 26), mat, None), ((0, 0, 26), (26, 6, 12), mat, None), ((0, 0, -26), (26, 6, 12), mat, None),
                   ((18, 0, 18), (16, 6, 16), mat, q_axis("y", 45)), ((-18, 0, 18), (16, 6, 16), mat, q_axis("y", 45)), ((18, 0, -18), (16, 6, 16), mat, q_axis("y", 45)), ((-18, 0, -18), (16, 6, 16), mat, q_axis("y", 45)),
                   ((0, 6, 0), (15, 8, 15), mat, None)]), still(0, 0, 0), turn=lambda t: q_axis("y", 360 * 5 * t), step=3)
    r.flat(W.ribbon_ring(D.AIR, 20, 2.6, 2, 0.5, 77), still(0, 1, 0), k=2.0, rest=LIE, both=True, turn=lambda t: q_mul(q_axis("y", 360 * 3 * t), LIE), step=4)
    return r


def sunbeam(body):
    """A column of light that comes down on its point."""
    r = Rig("Shot_Sunbeam")
    p = r.flat(beam(D.LIGHT), still(0, 100 * 2.6 / 2 * 0.86, 0), k=2.6, step=LOOP)
    p.beats = 30
    r.flat(W.flare(D.LIGHT, 15), still(0, 4, 8), k=2.4, size=lambda t: 0.85 + 0.15 * math.sin(TAU * 6 * t), step=5)
    return r


def lightning(body):
    """One bolt from the sky to the ground, forked."""
    r = Rig("Shot_Lightning")
    p = r.flat(strike(D.STORM), still(0, 120 * 2.6 / 2 * 0.86, 0), k=2.6, step=LOOP)
    p.beats = 60
    r.flat(W.flare(D.STORM, 13), still(0, 6, 8), k=2.4, size=lambda t: 0.8 + 0.2 * math.sin(TAU * 8 * t), step=4)
    return r


# word -> who builds it, where it is worn, whether a long body has its own
WORN = {
    "ash": (ash, "feet", True), "slabs": (slabs, "feet", True), "fists": (fists, "feet", True), "dizzy": (dizzy, "head", False), "die": (die, "head", False), "cracked die": (cracked_die, "head", False),
    "plates": (plates, "feet", False), "bared": (bared, "body", False), "turned": (turned, "head", False), "wounds": (wounds, "feet", True), "face": (face, "feet", True), "mist": (mist, "feet", True),
    "stoneskin": (stoneskin, "feet", False), "ribbon": (ribbon, "feet", True), "trail": (trail, "feet", True), "nail": (nail, "feet", True), "copper": (copper, "body", False),
    "deep burn": (deep_burn, "feet", True), "hearth": (hearth, "head", False), "petals": (petals, "feet", True), "bomb": (bomb_worn, "head", False),
}
MOTES = {"ice": (shard, 420, 60, 0.6, 0.7, 0)}
# what stands in rpg/forms.json by its own name: the model is Rpg_<rig's name>
OTHERS = {"thread": thread, "red thread": red_thread, "rope": rope, "shaft": shaft, "banner": banner, "great die": great_die, "firefly": firefly, "sun": sun, "great shield": great_shield, "standing arrows": standing_arrows,
          "rock": rock, "bomb": bomb, "shield": shield, "sunbeam": sunbeam, "lightning": lightning}
BOUNDS = {"banner": (1.2, 3.0), "great die": (1.6, 2.2), "firefly": (0.8, 0.8), "sun": (1.8, 1.8), "great shield": (1.8, 3.2), "standing arrows": (2.4, 2.0), "rock": (1.6, 2.4), "bomb": (0.8, 0.8),
          "shield": (0.9, 0.6), "sunbeam": (1.4, 4.6), "lightning": (1.6, 5.4)}
# the colours a body wears for as long as a state holds: dark enough to read as the body in that light whether the game adds the colour to it or draws it toward it
COLOURS = {"Fire": ("#c0401a", "#5a1206"), "Light": ("#b08a24", "#4a3608"), "Earth": ("#6a5640", "#4c3a28"), "Plain": ("#5c5c60", "#46464a"), "Wind": ("#5c7c74", "#30504a")}


# ------------------------------------------------------------------------------------------------ the look, before the game
def picture(path, words, table):
    """Each on a body, or standing on the lawn, in four moments: it comes, it is there (a count in the middle, the last), it goes."""
    clips = json.load(open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "clips.json")))
    who = {"hero": (clips["player"]["box"], "hero"), "Wolf": (clips["units"]["Wolf"]["box"], "Wolf")}
    rows = []
    for word in words:
        if table is WORN:
            for name in (("hero", "Wolf") if WORN[word][2] else ("Wolf",) if word in ("bared", "turned", "cracked die", "dizzy", "copper", "hearth") else ("hero",)):
                rows.append((word, name))
        else:
            rows.append((word, None))
    w, h, cols = 236, 230, 2
    per = -(-len(rows) // cols)
    board = Image.new("RGB", ((w * 5 + 12) * cols, per * (h + 4)), (16, 18, 24))
    ground, g_atlas = P.lawn()
    for i, (word, name) in enumerate(rows):
        fn = table[word][0] if isinstance(table[word], tuple) else table[word]
        body = BEAST if name == "Wolf" and WORN[word][2] else PERSON
        rig = fn(body)
        model, atlas, clip, n = rig.build()
        big, at, turn = 1.0, (0.0, 0.0, 0.0), 0.0
        figure, f_atlas, box = None, None, (0.6, 0.6, 0.4, 1.9)
        if name:
            box, unit = who[name]
            save, W.WORN = W.WORN, dict(W.WORN, **WORN)
            at, big = W.anchor(word, box, unit)
            W.WORN = save
            if at is None:
                scale, at, turn = P.hit_place(box, P.EYE)
                at, big = (at[0], at[1] + P.CHEST / PX * scale, at[2]), 1.0
            elif name == "hero":
                at = (0.0, at[1], 0.0)
            figure, f_atlas = P.stand_in(box, box[3] > box[0] + box[1])
        elif word in ("sun", "firefly"):
            at = (0, 1.6, 0)
        elif word in ("thread", "red thread", "rope", "shaft", "rock", "bomb", "shield"):
            at = (0, 1.0, 0)
        steps = rig.steps
        mid = "Loop%d" % max(1, (steps + 1) // 2) if steps else "Loop"
        last = "Loop%d" % steps if steps else "Loop"
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        rot = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        high = max(1.9, BOUNDS.get(word, (1, 1.9))[1])
        for j, (key, frame) in enumerate((("On", 8), ("On", 18), (mid, 20), (last, 70), ("Off", 8))):
            faces = []
            for f in B.flatten(model, pose=B.sample_anim(clip[key], frame), texture_id=0):
                f["verts"] = (np.asarray(f["verts"], np.float64) * big) @ rot.T + np.array(at) * PX
                f["normal"] = rot @ f["normal"]
                faces.append(f)
            faces += B.flatten(ground, texture_id=1)
            if figure is not None:
                faces += B.flatten(figure, texture_id=2)
            look = ((box[1] - box[0]) / 2 * PX if name else 0, 0.5 * high * PX, 0)
            e = np.array(P.EYE) * PX
            fov = 2 * math.degrees(math.atan((3.9 if high < 2 else 2.05 * high) * PX / 2 / float(np.linalg.norm(e - np.array(look)))))
            img = B.render(faces, [atlas, g_atlas] + ([f_atlas] if figure is not None else []), tuple(e), look, size=(w, h), fov=fov, ssaa=2, flat_light=0.97, bloom=0.22, bg_top=(120, 176, 232), bg_bottom=(168, 206, 236))
            x, y = (i // per) * (w * 5 + 12) + j * w, (i % per) * (h + 4)
            board.paste(img.convert("RGB"), (x, y))
            P.label(board, (x + 6, y + 5), ("%s " % word if j == 0 else "") + key)
        print("%-15s %d nodes, texture %s, %d KB of clips" % (word, n, atlas.shape[1::-1], sum(len(json.dumps(c_, separators=(",", ":"))) for c_ in clip.values()) // 1024), flush=True)
    board.save(path)
    print(path, board.size)


def export():
    import worn5                        # the lands' creatures' things: lines, worn looks, colours
    import marks6                       # the statuses and the marks as they are since Dec 24, in place of the ones of the same name
    import wards6                       # what of stone and iron a body wears, and the shields
    W.WORN.update(WORN)
    W.WORN.update(worn5.WORN)
    W.WORN.update(marks6.WORN)
    W.WORN.update(wards6.WORN)
    for word in wards6.SHIELDS:                                                 # these it writes itself, with their hits and their breaks
        W.WORN.pop(word, None)
    W.MOTES.update(MOTES)
    W.export()
    for word, fn in {**OTHERS, **worn5.LINES}.items():
        rig = fn(PERSON)
        model, atlas, clip, n = rig.build()
        wide, high = BOUNDS.get(word, (0.5, 0.5))
        low = -0.5 if word in ("banner", "great die", "great shield", "standing arrows") else -wide
        shots = word in ("rock", "bomb", "shield", "sunbeam", "lightning")
        if shots:                                                               # what flies whole neither comes nor goes
            clip = {"Loop": clip["Loop"]}
        P.write_model(rig.name, "Rpg_" + rig.name, model, atlas, clip, rig.name, {"Min": {"X": -wide, "Y": low, "Z": -wide}, "Max": {"X": wide, "Y": high, "Z": wide}}, loops=[k for k in clip if k.startswith("Loop")])
        print("%-15s Rpg_%s, %d nodes, texture %s" % (word, rig.name, n, atlas.shape[1::-1]))
    import hawk5                        # the one of them that is a creature
    hawk5.export()
    marks6.export_waves()               # what runs along the ground, and rpg/waves.json
    wards6.export()
    import gear6                        # what the band carries and wears in each land
    gear6.export()
    import camp6                        # signs over the ways and the camp's stations, each class's bed and things, the trophies
    camp6.export()
    where = os.path.join(P.REPO, "assets", "Server", "Entity", "Effects", "FragmentRPG")
    for name, (top, bottom) in {**COLOURS, **worn5.COLOURS}.items():
        with open(os.path.join(where, "FragmentRPG_Look_%s.json" % name), "w") as f:
            json.dump({"ApplicationEffects": {"EntityTopTint": top, "EntityBottomTint": bottom}, "Duration": 3.0, "RemovalBehavior": "Duration", "OverlapBehavior": "Overwrite"}, f, indent=2)
            f.write("\n")


if __name__ == "__main__":
    os.makedirs(P.OUT, exist_ok=True)
    if "export" in sys.argv[1:]:
        export()
    else:
        asked = sys.argv[1:]
        for name, table in (("worn", WORN), ("others", OTHERS), ("motes", MOTES)):
            words = [w for w in table if not asked or w in asked]
            if words:
                picture(P.OUT + "forms_%s.png" % name, words, table)
