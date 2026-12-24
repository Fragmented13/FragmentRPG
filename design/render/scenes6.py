"""The great moves of the big ones (Dec 24, 2026): a scene each, in three beats. It gathers at the creature while it winds up; it strikes the
band one after another (a landing, hung on whom it strikes); and something is left on the ground among them. Built with the kit of blowkit6 as
the plain blows are (blows6), but the first and the last are ground rigs four to six blocks wide, stood at the creature's feet or in the
middle of the rank it struck (rpg/tricks.json, great; stage/Tricks, world/EffectCue "scene").

python3 scenes6.py view <Name>[,<Name>] [frames] [out.png]      pieces on the grass at fight size
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import blocky as B
import blows6 as W
import hawk5 as H
import prop3 as P
from blocky import q_axis, q_mul
from blowkit6 import *                          # noqa: F401,F403
from blows6 import (ROT, SOIL, blaze, bog, branches, bubble, chips, crystal, drawn_in, drops, dust, hole, lash, quake, ring_of, rolling, slab, spread, splash,      # noqa: F401
                    splinters, stars, ticks)

LAVA = HOT


# ------------------------------------------------------------------------------------------------ parts
def q_rot(q, v):
    """A way, turned by a turn (w, x, y, z)."""
    w, u, v = q[0], np.array(q[1:], float), np.array(v, float)
    return v + 2 * np.cross(u, np.cross(u, v) + w * v)


def glowing(a, cr, p, tone, ramp, light, thin=1.0, dark=0.035):
    """Cracks as far as they have run (p: 0..1), with light in them (tone; 0: gone out)."""
    for hot in (0, 1):
        for ln, w in cr:
            n = max(2, int(round((len(ln) - 1) * min(1.0, p))) + 1)
            if not hot:
                a.line(ln[:n], w * thin + dark, dark * 0.8, 0.0, ramp)
            elif tone > 0.06:
                a.line(ln[:n], w * 0.74 * thin, 0.014, tone, light)


def plate(ramp=BONE, rim=GOLD):
    """A dish seen from anywhere: a flat block with its corners gone, a well in its middle."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        u, v = (j + 0.5) / w * 2 - 1, (i + 0.5) / h * 2 - 1
        img = np.zeros((h, w, 4), np.uint8)
        if side in ("top", "bottom"):
            d = np.maximum(np.abs(u), np.abs(v)) * 0.55 + np.hypot(u, v) * 0.45
            t = np.where(d < 0.52, 0.62, 0.78) + 0.10 * (u + v < -0.4) - 0.12 * (u + v > 0.5)
            c = shade(ramp, t, 10)
            edge = shade(rim, 0.55 + 0.2 * (u + v < 0), 8)
            img[..., :3] = np.round(np.where((d > 0.80)[..., None], edge, c))
        else:
            img[..., :3] = np.round(shade(ramp, np.full((h, w), 0.46), 8))
        img[..., 3] = 255
        return corners(img, 3) if side in ("top", "bottom") else img
    return paint


def bone(ramp=BONE):
    """A bone: pale, a knob at both its ends."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        v = (i + 0.5) / h
        t = {"top": 0.80, "front": 0.68, "left": 0.74, "right": 0.48, "back": 0.44, "bottom": 0.30}[side] + 0.14 * (np.abs(v - 0.5) > 0.32) - 0.12 * (np.abs(np.abs(v - 0.5) - 0.30) < 0.05)
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(shade(ramp, t, 10))
        img[..., 3] = 255
        return img
    return paint


def lava(a, x0, wide, y0, high, t, ramp=LAVA, cool=0.0, salt=1):
    """Lava between two edges (wide: half of it, by row): pale in its middle, crust that drifts on it."""
    u = np.abs(a.X - x0) / np.maximum(wide, 1e-6)
    m = (u <= 1) & (np.abs(a.Y - y0) <= high) & (wide > 0.02)
    crust = noise(a.px + 2.0 * math.sin(0.1 * t), a.py + 0.35 * t, 5.0, salt) * 0.65 + noise(a.px, a.py + 0.6 * t, 2.6, salt + 1) * 0.35
    heat = 1.02 - 0.42 * u ** 2 - 0.85 * cool - 0.55 * np.clip((crust - 0.52) / 0.2, 0, 1)
    a.lay(m, np.clip(heat, 0.05, 1.0), ramp, 8)
    return m


# ------------------------------------------------------------------------------------------------ it gathers
def lifted(name, ramp=ROCK, light=HOT, last="fall", n=16, big=1.0, strikes=84, seed=901, dusts=SMOKE, reach=(52, 126), high=(30, 118), sizes=None, streaks=False, up=-0.12, drags=None):
    """The ground about its feet cracks and lights up; stones tear loose of it, rise, hang and tremble, more of them with every breath; and as
    it strikes they fall all at once, fly up out of sight, or are swallowed."""
    r = Rig(name, strikes + 12, ground=True, seed=seed)
    times = [0, 5, 11, 18, 26, 35, 45, 56, 67, 77]
    cr = branches(10, seed + 1, 1.15, 2.0, big, 7, 0.12, 0.080, 0.55)
    pics = []
    for i, t in enumerate(times):
        a = Art(4.3 * big, 4.3 * big, 32)
        d, ang = a.polar()
        p = 0.22 + 0.78 * min(1.0, t / 48.0)
        well = big * (0.55 + 0.75 * p) * (1 + 0.12 * np.sin(7 * ang + 0.5 * i) + 0.07 * np.sin(11 * ang - i))
        a.lay((d < well) & (noise(a.px, a.py, 2.0, seed + 2) > 0.30 + 0.72 * d / np.maximum(well, 0.01)), 0.34 + 0.20 * p - 0.12 * d, light)          # the light that wells up through the grass
        glowing(a, cr, p, min(0.76, 0.46 + 0.22 * t / 80.0 + (0.08 if i % 2 else -0.05)), ramp, light, 0.7 + 0.45 * p)
        pics.append(a)
    r.draw(pics, times, strikes + 8, name="Cracks", flat=True, dense=32, y=1.0)
    r.breaks = strikes + 6
    sizes = sizes or ((25, 18, 21), (15, 13, 16), (10, 9, 11), (19, 22, 17), (12, 11, 9))
    for i in range(n):
        ang, size, t0 = spread(n, (i * 5) % n, seed + 3, 0.4), tuple(int(round(v * big)) for v in sizes[i % len(sizes)]), 1 + int(34 * ((i * 7) % n) / n)
        R = rnd(i, seed + 4, *reach) * big
        h = rnd(i, seed + 5, *high) * big * (0.55 if math.sin(ang) > 0.35 else 1.0)            # low before it, high behind it: it stays seen
        axis, spin = (rnd(i, seed + 6, -1, 1), rnd(i, seed + 7, -1, 1), rnd(i, seed + 8, -1, 1)), rnd(i, seed + 9, -1.7, 1.7)

        def way(f, i=i, ang=ang, size=size, t0=t0, R=R, h=h, axis=axis, spin=spin):
            g = f - t0
            if g < 0:
                return None
            k = ease(0, 24, g)
            shake = 2.6 * big * min(1.0, f / strikes) ** 2
            b, far = ang + 0.0045 * f, R * (1 - 0.10 * k)
            y = -size[1] * 0.45 + (h + size[1] * 0.45) * k + 4.5 * big * k * math.sin(0.13 * f + 2.1 * i) + shake * math.sin(2.9 * f + 1.7 * i)
            x, z, s = far * math.cos(b) + shake * math.sin(2.3 * f + i), far * math.sin(b), 1.0
            e = f - strikes
            if e > 0:
                if last == "fall":
                    y = max(size[1] * 0.3, y * (1 - (e / 5.0) ** 2))
                    s = 1 - ease(5, 12, e)
                elif last == "up":
                    y, s = y + 5.0 * e ** 2, 1 - ease(8, 12, e)
                else:
                    q = min(1.0, e / 8.0) ** 1.6
                    x, z, y, s = x * (1 - q) - 30 * q, z * (1 - q), y * (1 - q) + 96 * q, 1 - 0.9 * q
            return np.array((x, y, z)), q_mul(turned(axis, spin * g), rest(seed + i)), max(0.03, s)
        r.block("Stone%d" % (i + 1), size, chunk(ramp, seed + i % len(sizes), up, 0.05, 0.12, 0.16, light, 0.0), way, like="Stone%d" % (i % len(sizes) + 1) if i >= len(sizes) else None)
    rolling(r, 8, dusts, seed + 20, 6, light, (2.6, 4.0), (0.5, 0.8), (36, 50), 0.52)
    for i, ang in enumerate(ring_of(11, seed + 30)):                            # sparks of it that climb
        s = (5, 7, 4)[i % 3]
        r.block("Mote%d" % (i + 1), (s, s, s), ember(light, i % 3, 0.86, 0.30), rolls((rnd(i, seed + 31, 24, 92) * big * math.cos(ang), 4, rnd(i, seed + 31, 24, 92) * big * math.sin(ang)),
                (0.2 * math.cos(ang), rnd(i, seed + 32, 1.0, 2.2), 0.2 * math.sin(ang)), seed + 33 + i, 8 + 6 * i, 40, 1.0, 0.015, 0.02, 4.0), like="Mote%d" % (i % 3 + 1) if i > 2 else None, glow=True)
    return r


def furnace(name="Furnace_Gathers", strikes=84, big=1.0, flames=14, seed=931, light=HOT, ash=SOOT):
    """Fire comes out of the ground round it, licks higher, and begins to go round, faster and faster and nearer, a wheel of it with coals flung off."""
    r = Rig(name, strikes + 12, ground=True, seed=seed)
    times = [0, 6, 13, 21, 30, 40, 51, 63, 75]
    pics = []
    for i, t in enumerate(times):
        a = Art(4.0 * big, 4.0 * big, 32)
        d, ang = a.polar()
        p = min(1.0, 0.25 + t / 60.0)
        R = big * (1.55 - 0.35 * t / 80.0)
        wave = np.sin(5 * ang - 0.0032 * t * t + 5.0 * d)                       # arms of heat that turn with the flames
        band = np.clip(1 - np.abs(d - R * 0.80) / (0.62 * big * p), 0, 1)
        n = noise(a.px, a.py, 3.0, seed + 1)
        a.lay((band + 0.4 * (n - 0.5) > 0.42) & (d < 1.95 * big), 0.10 + 0.10 * n, ash)
        heat = band * (0.55 + 0.45 * wave) + 0.45 * (n - 0.5) + 0.25 * p
        a.lay((heat > 0.52) & (band > 0.12), np.clip(heat - 0.12, 0.2, 0.98), light, 7)
        pics.append(a)
    r.draw(pics, times, strikes + 9, name="Heat", flat=True, dense=32, y=1.0)
    r.breaks = strikes + 8
    kinds = [H.tongue(26, 52, salt=3 + 2 * k, hot=1.0, bend=0.16 * (1 if k else -1)) for k in range(2)]
    m = len(kinds[0])
    for i in range(flames):
        ring = i % 2
        ang, t0 = TAU * i / flames, 2 + (i * 5) % 13

        def way(f, i=i, ang=ang, t0=t0, ring=ring):
            g = f - t0
            if g < 0:
                return None
            tall = (0.35 + 0.85 * ease(0, 70, g)) * (1 + 0.13 * math.sin(0.5 * f + 2 * i)) * (0.82 if ring else 1.12)
            b = ang + (1 if not ring else -1) * 0.00062 * f * f
            R = (104 - 30 * ease(20, strikes, f)) * big if not ring else (64 - 12 * ease(20, strikes, f)) * big
            s = 1 - ease(strikes, strikes + 8, f)
            tall *= 1.0 if math.sin(b) < 0.3 else 0.72                          # lower where it stands before the one it goes round
            return np.array((R * math.cos(b), 26 * tall * s + 1, R * math.sin(b))), 0.0, (max(0.05, (0.62 + 0.4 * tall) * s), max(0.05, tall * s), 1.0)
        r.sprite("Flame%d" % (i + 1), kinds[i % 2], way, lambda f, i=i: ((f + 2 * i) // 3) % m, like="Flame%d" % (i % 2 + 1) if i > 1 else None, glow=True, dense=34)
    for i in range(12):                                                         # coals flung off it, more and more
        t0 = 22 + 5 * i
        b = 1.9 * i
        v = rnd(i, seed + 5, 2.0, 3.8)
        r.block("Coal%d" % (i + 1), ((8, 7, 8), (6, 6, 6), (10, 8, 9))[i % 3], ember(light, i % 3, 0.74, 0.42), thrown((86 * big * math.cos(b), 26, 86 * big * math.sin(b)), (-v * math.sin(b), rnd(i, seed + 6, 2.2, 4.4), v * math.cos(b)),
                seed + 7 + i, t0, 34, floor=0), like="Coal%d" % (i % 3 + 1) if i > 2 else None, glow=True)
    return r


# ------------------------------------------------------------------------------------------------ it strikes
def upheaval(name, ramp=ROCK, light=HOT, dusts=SMOKE, fire=True, seed=951, extra=None, tall=1.0):
    """The ground breaks up beneath him: slabs as long as he is tall punch out of it, tilted, with fire along their cracks and tongues of it between them."""
    r = Rig(name, 72, foe=True, seed=seed)
    times = [0, 2, 4, 6, 9, 13, 18]
    pics = []
    for i, t in enumerate(times):                                               # the push at his feet, wide and low
        a = Art(2.8, 1.4, 44)
        p = t / 24.0
        d = np.hypot(a.X / 1.0, a.Y / 0.44)
        ang = np.arctan2(a.Y / 0.44, a.X)
        R = 0.42 + 0.74 * out(p, 2)
        mine = light if fire else dusts
        if fire and t <= 6:
            m = d < (0.56 - 0.05 * t) * (1 + 0.16 * np.sin(9 * ang + 0.7))
            a.lay(m, np.clip(0.98 - 0.75 * d, 0.3, 1), light)
        m = (np.abs(d - R) < 0.12 * (1 - 0.8 * p)) & (np.abs((ang / TAU * 11 + 0.25 * np.sin(3 * ang)) % 1.0 - 0.5) < 0.46 - 0.32 * p)
        a.lay(m, 0.84 - 0.40 * p, mine)
        a.rim(mine, 0.04, 1)
        pics.append(a)
    r.draw(pics, times, 24, dense=44, at=(0, -0.66))
    r.breaks = 60
    slabs = [(-44, -26, 21, 78, 17, 20, 0), (42, -30, 23, 70, 16, -18, 1), (-22, 30, 18, 46, 14, 12, 2), (30, 26, 19, 52, 15, -15, 1), (0, -44, 25, 92, 16, -3, 0), (-66, 8, 14, 40, 13, 32, 3), (66, 2, 15, 44, 13, -31, 3)]
    for i, (x, z, w, h, d, tip, late) in enumerate(slabs):
        h = int(h * tall)

        def way(f, x=x, z=z, h=h, tip=tip, late=late, i=i):
            g = f - late
            if g < 0 or g > 58:
                return None
            up = out(min(1.0, g / 5.0), 2.6) * (1 + 0.10 * math.exp(-max(0, g - 5) / 3.0)) if g < 32 else 1 - 1.15 * ease(32, 58, g)
            q = q_mul(q_axis("z", tip * (0.4 + 0.6 * min(1.0, g / 6.0))), q_axis("y", 20 * (i - 3)))
            return np.array((x, h * (0.94 * up - 0.56) - 3, BODY[2] + z)), q, 1.0
        r.block("Slab%d" % (i + 1), (w, h, d), chunk(ramp if fire or i % 2 else ROCK, seed + 10 + i, -0.13, 0.05 if fire else 0.10, 0.11, 0.17, light if fire else None, 0.0, cut=0 if fire else 2), way)
    if fire:
        kinds = [H.tongue(24, 50, salt=9 + 2 * k, hot=1.0, bend=0.06 * (1 - 2 * k)) for k in range(2)]
        m_ = len(kinds[0])
        for i, (x, z, tall_, late) in enumerate(((-26, 14, 1.0, 1), (24, 10, 1.15, 0), (0, 34, 0.75, 2), (-56, -8, 0.8, 3), (56, -12, 0.85, 3))):
            def way(f, x=x, z=z, tall_=tall_, late=late):
                g = f - late
                if g < 0 or g > 36:
                    return None
                k = tall_ * out(min(1.0, (g + 1) / 6.0), 2) * (1 - 0.95 * ease(12, 36, g))
                return None if k < 0.1 else (np.array((x, 25 * k - 2, BODY[2] + z)), 0.0, (0.40 + 0.5 * k, k, 1.0))
            r.sprite("Flame%d" % (i + 1), kinds[i % 2], way, lambda f, i=i: ((f + 2 * i) // 3) % m_, like="Flame%d" % (i % 2 + 1) if i > 1 else None, glow=True, dense=36)
    chips(r, 8, (0, 14, 10), seed + 20, ramp, speed=(2.0, 4.2), up=(3.0, 6.4), t0=1, life=46)
    for i in range(8 if fire else 0):
        b = spread(8, i, seed + 30)
        v = rnd(i, seed + 31, 1.4, 3.4)
        r.block("Ember%d" % (i + 1), ((8, 8, 8), (6, 6, 6))[i % 2], ember(light, i % 2, 0.80, 0.40), thrown((8 * math.cos(b), 10, 14), (v * math.cos(b), rnd(i, seed + 32, 4.0, 7.6), 0.8 * v * math.sin(b)), seed + 33 + i, 1 + i % 3, 44),
                like="Ember%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    dust(r, ((14, 6.8, 1.35, 2), (166, 6.8, 1.35, 2)), (0, 16, 0), seed + 40, ramp=dusts, t0=2)
    if extra:
        extra(r)
    return r


def boulder_falls(name="Boulder_Falls", ramp=ROCK, light=SOUL, seed=971):
    """A boulder wider than he is comes down out of the sky, stands on him for a moment with its cracks alight, and goes to pieces over him."""
    r = Rig(name, 78, foe=True, seed=seed)
    times = [0, 2, 4, 6, 9, 13, 18, 24, 31]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.0, 3.6, 40, middle=(0.5, 0.36))
        if i <= 1:                                                              # the air it came through
            for k in range(7):
                x = -0.78 + 0.26 * k
                a.lay(a.stroke(x, 2.1 - 0.3 * (k % 2), x, 0.5 + 0.35 * (k % 3), 0.008, 0.034), 0.80 - 0.2 * i, light)
        if 2 <= i <= 6:                                                         # the blow's own marks, to both sides
            q = (t - 4) / 16.0
            for k in range(6):
                b = (-0.55, 0.0, 0.52, math.pi - 0.52, math.pi, math.pi + 0.55)[k]
                n0, n1 = 0.72 + 0.62 * out(q, 2), 0.72 + 0.62 * out(q, 2) + (0.52 if k % 3 == 1 else 0.36) * (1 - 0.8 * q)
                a.lay(a.stroke(n0 * math.cos(b), n0 * math.sin(b) - 0.25, n1 * math.cos(b), n1 * math.sin(b) - 0.25, 0.085 * (1 - q), 0.012), 0.98 - 0.3 * q, light)
        if i >= 2:                                                              # and the dust it stamps out from beneath it
            p = (t - 4) / 30.0
            m = np.abs(np.hypot(a.X / 1.0, (a.Y + 1.0) / 0.42) - (0.55 + 0.85 * out(p, 2))) < 0.10 * (1 - 0.8 * p)
            a.under(m, 0.92 - 0.3 * p, SMOKE)
        if i > 1:
            a.rim(light, 0.02, 1)
        pics.append(a)
    r.draw(pics, times, 38, dense=40)
    r.breaks = 64
    parts = [((56, 46, 48), (0, 0, 0), 0), ((38, 32, 40), (26, 14, 6), 1), ((34, 38, 34), (-28, 8, -4), 2), ((30, 24, 30), (4, 30, 4), 3)]
    for i, (size, off, k) in enumerate(parts):
        q0 = q_mul(q_axis("y", 17 * i), q_axis("z", (6, -14, 12, 20)[i]))
        burst = thrown((off[0] * 0.9, CHEST - 4 + off[1], 6 + off[2]), ((off[0] or 3) * 0.09, 2.2 + 0.05 * off[1], 1.6 + 0.05 * off[2]), seed + 5 + i, 15, 48, (3, 8), None, 14, floor=FLOOR + 22, half=size[1] * 0.4, turn0=q0)

        def way(f, off=off, q0=q0, burst=burst):
            if f >= 15:
                return burst(f)
            y = 150 * (1 - f / 3.0) ** 1.4 if f < 3 else 5.0 * math.sin(2.1 * (f - 3)) * math.exp(-(f - 3) / 4.0)
            return np.array((off[0], CHEST - 4 + off[1] + y, 6 + off[2])), q0, 1.0
        r.block("Rock%d" % (i + 1), size, chunk(ramp, seed + 10 + k, -0.10, 0.05, 0.13, 0.18, light, 0.02, cut=3), way)
    chips(r, 13, (0, CHEST, 12), seed + 20, ramp, sizes=(16, 12, 9), speed=(2.0, 4.8), up=(2.4, 6.4), t0=14, life=48)
    for i in range(7):
        b = spread(7, i, seed + 30)
        r.block("Grit%d" % (i + 1), (6, 6, 6), ember(light, i % 2, 0.8, 0.36), thrown((20 * math.cos(b), CHEST - 20, 14), (3.4 * math.cos(b), rnd(i, seed + 31, 1.4, 4.4), 2.2 * math.sin(b) + 1), seed + 32 + i, 4 + i % 3, 40),
                like="Grit%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    dust(r, ((8, 7.6, 1.5, 3), (172, 7.6, 1.5, 3)), (0, FLOOR + 26, 4), seed + 40, t0=3)
    return r


# ------------------------------------------------------------------------------------------------ and something is left
def rift(name="Rift", ramp=ROCK, light=HOT, dusts=SMOKE, seed=991, long=2.9, end=126):
    """The ground opens along the rank from its middle to both its ends: lava in it, slabs heaved up along its edges one after another, tongues of fire;
    then a crust goes over it and it shuts."""
    r = Rig(name, end, ground=True, seed=seed)
    times = [0, 3, 6, 10, 16, 26, 40, 58, 78, 96]
    pics = []
    side = [noise(np.arange(0, 400)[None, :] * 1.0, np.zeros((1, 400)), 9.0, seed + k)[0] * 0.7 + noise(np.arange(0, 400)[None, :] * 1.0, np.zeros((1, 400)), 3.6, seed + 2 + k)[0] * 0.3 for k in (1, 5)]
    for i, t in enumerate(times):
        a = Art(2.5, 2 * long + 0.7, 32)
        reach = long * out(min(1.0, 0.22 + t / 13.0), 1.6)
        shut = ease(74, end - 16, t)
        gape = 0.44 * min(1.0, 0.35 + t / 9.0) * (1 - 0.86 * shut)
        v = np.clip(np.abs(a.Y) / max(0.05, reach), 0, 1)
        prof = gape * (1 - v ** 2.4)
        row = np.clip(a.py.astype(int), 0, 399)
        lean_ = 0.26 * np.sin(1.35 * a.Y + 0.6) + 0.10 * np.sin(3.9 * a.Y)     # it does not run straight
        left, right = prof * (0.62 + 0.85 * side[0][row]), prof * (0.62 + 0.85 * side[1][row])
        x = a.X - lean_
        on = np.abs(a.Y) < reach
        lip = on & (x > -left - 0.085) & (x < right + 0.085)
        a.lay(lip, 0.05, ramp)
        a.lay(on & (x > -left - 0.05) & (x < -left + 0.02) & (prof > 0.03), 0.40, ramp)                                        # the wall of it that is seen
        mid, half = lean_ + (right - left) / 2, np.maximum((left + right) / 2 - 0.035, 0.0)
        u = np.abs(a.X - mid) / np.maximum(half, 1e-6)
        crust = noise(a.px, a.py + 0.5 * t, 4.5, seed + 9) * 0.6 + noise(a.px, a.py + 0.9 * t, 2.4, seed + 10) * 0.4
        cool = 0.75 * ease(46, 104, t)
        heat = 1.04 - 0.34 * u ** 2 - cool - 0.60 * np.clip((crust - 0.50) / 0.18, 0, 1) * (0.35 + 0.65 * ease(8, 60, t))
        m = on & (u <= 1) & (half > 0.02)
        a.lay(m, np.clip(heat * (0.98 if t < 5 else 0.85), 0.03, 1), light, 8)
        for ln, w in branches(5, seed + 11, 0.7, 1.1, 1.0, 5, 0.10, 0.045, 0.3):                                               # finer cracks off it
            for sy in (-1, 1):
                q = [(p[0] + lean_[0, 0] * 0, p[1] * 0.5 + sy * reach * 0.55) for p in ln]
                if t >= 6:
                    a.under(a.stroke(q[0][0], q[0][1], q[2][0], q[2][1], 0.035, 0.022), 0.0, ramp)
                    a.under(a.stroke(q[2][0], q[2][1], q[-1][0], q[-1][1], 0.022, 0.010), 0.0, ramp)
        pics.append(a)
    r.draw(pics, times, end - 6, name="Rift", flat=True, dense=32, y=1.0)
    r.breaks = end - 10
    sizes = ((30, 15, 26), (22, 12, 30), (26, 20, 18), (17, 11, 19))
    for i in range(18):                                                         # slabs heaved up along both its edges
        sx, z = (1 if i % 2 else -1), (-(long - 0.35) + (2 * long - 0.7) * (i // 2 + 0.5 + 0.3 * (i % 2)) / 9.3) * PX
        t0 = 1 + int(11 * abs(z) / (long * PX))
        lean0 = (0.26 * math.sin(-1.35 * z / PX + 0.6) + 0.10 * math.sin(-3.9 * z / PX)) * PX
        size = sizes[(i * 3) % 4]
        far = (20 + 16 * (1 - (abs(z) / (long * PX)) ** 2) + rnd(i, seed + 12, 0, 9))
        slab(r, i, 0.0 if sx > 0 else math.pi, far, size, ramp, light, seed + 13, t0, rnd(i, seed + 14, 24, 46), rnd(i, seed + 15, 24, 50), rnd(i, seed + 16, 88, 108), "Slab", 4)
        moved, yaw = r.pieces[-1]["way"], q_axis("y", rnd(i, seed + 17, -24, 24))

        def way(f, moved=moved, z=z, lean0=lean0, yaw=yaw):
            got = moved(f)
            return None if got is None else (got[0] + np.array((lean0, 0, z)), q_mul(yaw, got[1]), got[2])
        r.pieces[-1]["way"] = way
    kinds = [H.tongue(24, 54, salt=5 + 2 * k, hot=1.0, bend=0.05 * (1 - 2 * k)) for k in range(2)]
    m_ = len(kinds[0])
    for i in range(9):                                                          # fire stands up out of it and dies down
        z = (-(long - 0.6) + (2 * long - 1.2) * (i + 0.5) / 9) * PX
        t0, l = 2 + int(11 * abs(z) / (long * PX)), int(rnd(i, seed + 18, 38, 62))
        lean0 = (0.26 * math.sin(-1.35 * z / PX + 0.6) + 0.10 * math.sin(-3.9 * z / PX)) * PX
        tall = rnd(i, seed + 19, 0.75, 1.35)

        def way(f, z=z, t0=t0, l=l, lean0=lean0, tall=tall):
            g = f - t0
            if g < 0 or g > l:
                return None
            k = tall * out(min(1.0, g / 6.0), 2) * (1 - 0.95 * ease(l * 0.35, l, g))
            if k < 0.10:
                return None
            return np.array((lean0, 26 * k, z)), 0.0, (max(0.05, 0.45 + 0.45 * k) if k > 0.12 else max(0.05, k * 3), max(0.05, k), 1.0)
        r.sprite("Flame%d" % (i + 1), kinds[i % 2], way, lambda f, i=i: ((f + 2 * i) // 3) % m_, like="Flame%d" % (i % 2 + 1) if i > 1 else None, glow=True, dense=34)
    for i in range(12):
        z = rnd(i, seed + 21, -long + 0.6, long - 0.6) * PX
        s = (9, 6, 7)[i % 3]
        r.block("Blob%d" % (i + 1), (s, s, s), ember(light, i % 3, 0.84, 0.38), thrown((0, 4, z), (rnd(i, seed + 22, -2.2, 2.2), rnd(i, seed + 23, 4.2, 7.4), rnd(i, seed + 24, -0.8, 0.8)), seed + 25 + i, 2 + int(12 * abs(z) / (long * PX)) + (i % 4) * 7, 44, floor=0),
                like="Blob%d" % (i % 3 + 1) if i > 2 else None, glow=True)
    return r


def wheel(name="Furnace_Wheel", light=HOT, ash=SOOT, big=1.0, end=112, seed=1021, blades=5, flames=12):
    """A wheel of fire five blocks wide goes round among them: blades of flame along the ground, a fence of tongues, coals flung off; it slows and burns down
    to a black ring."""
    r = Rig(name, end, ground=True, seed=seed)
    ends = (18, 40, 64, 84)
    for k in range(4):                                                          # the blades, one drawing that turns; a cooler one takes over as it slows
        a = Art(5.6 * big, 5.6 * big, (30, 30, 26, 26)[k])
        d, ang = a.polar()
        q = k / 3.0
        arm = ((ang - 1.05 * d / big) / TAU * blades) % 1.0                     # 0 at a blade's leading edge, behind it it thins out
        n = noise(a.px, a.py, 3.4, seed + k) * 0.6 + noise(a.px, a.py, 7.0, seed + 5) * 0.4
        body_ = np.clip((d / big - 0.55) / 0.35, 0, 1) * np.clip((2.72 - d / big) / 0.55, 0, 1)
        heat = (1.04 - 1.55 * arm - 0.36 * q) * (0.25 + 0.75 * body_) + 0.55 * (n - 0.5) - 0.5 * (1 - body_)
        a.lay((heat > 0.18 + 0.10 * q) & (body_ > 0.05), np.clip(heat * 0.95, 0.12, 1.0), light, 8)
        a.rim(light, 0.0, 1)
        t0, t1 = (0,) + ends[:3], ends
        fine = PX / a.d

        def way(f, a0=t0[k], a1=t1[k], k=k):
            if f < a0 or f >= a1:
                return None
            turn_ = 9.0 * f - 0.040 * f * f                                     # degrees: fast at first, then slower
            s = 0.45 + 0.55 * out(min(1.0, (f + 2) / 7.0), 2.2)
            return np.array((0, 1.4 + 0.2 * k, 0)), turn_, (s, s, 1.0)
        r.sprite("Blades%d" % (k + 1), [a], way, lambda f: 0, glow=True, dense=a.d, tilt=90)
    pics, times = [], [6, 24, 48, 72, 92]
    for i, t in enumerate(times):                                               # what it burns into the ground
        a = Art(5.2 * big, 5.2 * big, 26)
        d, ang = a.polar()
        n = noise(a.px, a.py, 2.6, seed + 11)
        band = np.clip(1 - np.abs(d / big - 1.75) / 0.70, 0, 1)
        q = ease(70, end, t)
        a.lay(band + 0.5 * (n - 0.5) > 0.34 + 0.6 * q, 0.08 + 0.12 * n, ash)
        a.lay((band * 0.8 + 0.7 * (noise(a.px, a.py, 3.6, seed + 12) - 0.5) > 0.62 + 0.35 * q) & a.on, 0.60 - 0.35 * t / 100.0, light, 6)
        pics.append(a)
    r.draw(pics, times, end - 4, name="Scorch", flat=True, dense=26, y=0.6)
    r.breaks = end - 8
    kinds = [H.tongue(26, 56, salt=7 + 2 * k, hot=1.0, bend=-0.20) for k in range(2)]
    m = len(kinds[0])
    for i in range(flames):
        ang = TAU * i / flames

        def way(f, i=i, ang=ang):
            g = f - i % 3
            if g < 0 or g > 86:
                return None
            b = -ang - math.radians(9.0 * f - 0.040 * f * f)
            k = (0.50 + 0.65 * out(min(1.0, g / 7.0), 2)) * (1 - 0.95 * ease(46, 86, g)) * (1.0 if i % 2 else 0.78)
            k *= 1.0 if math.sin(b) < 0.45 else 0.70
            if k < 0.10:
                return None
            R = (62 + 96 * out(min(1.0, g / 10.0), 2)) * big
            return np.array((R * math.cos(b), 27 * k, R * math.sin(b))), 0.0, (max(0.05, 0.40 + 0.62 * k) if k > 0.15 else max(0.05, k * 3), max(0.05, k), 1.0)
        r.sprite("Flame%d" % (i + 1), kinds[i % 2], way, lambda f, i=i: ((f + 2 * i) // 3) % m, like="Flame%d" % (i % 2 + 1) if i > 1 else None, glow=True, dense=34)
    for i in range(14):
        b, v, t0 = 2.4 * i, rnd(i, seed + 15, 2.8, 5.4), 1 + 3 * i
        r.block("Coal%d" % (i + 1), ((9, 8, 9), (7, 6, 7), (11, 9, 10))[i % 3], ember(light, i % 3, 0.76, 0.42), thrown((128 * big * math.cos(b), 14, 128 * big * math.sin(b)), (-v * math.sin(b) + 0.8 * math.cos(b), rnd(i, seed + 16, 2.4, 5.0), v * math.cos(b) + 0.8 * math.sin(b)),
                seed + 17 + i, t0, 40, floor=0), like="Coal%d" % (i % 3 + 1) if i > 2 else None, glow=True)
    return r


# ------------------------------------------------------------------------------------------------ bile, roots, crockery, tears and eyes
def swells(name="Bile_Gathers", ramp=MOSS, strikes=84, seed=1051, big=1.0, n=15):
    """A sour pool spreads under it, and round its belly bubbles swell, one beside another, as large as heads, and tremble; they are all sucked in as it bursts."""
    r = Rig(name, strikes + 10, ground=True, seed=seed)
    times = [0, 7, 15, 25, 37, 50, 64, 76]
    pics = []
    for i, t in enumerate(times):
        a = Art(4.0 * big, 4.0 * big, 32)
        d, ang = a.polar()
        run = big * (0.35 + 1.25 * min(1.0, t / 60.0))
        edge = run * (0.92 + 0.13 * np.sin(5 * ang + 0.7) + 0.08 * np.sin(8 * ang - 1.1 + 0.3 * i))
        m = d < edge
        for k in range(9):
            b = TAU * (k + rnd(k, seed + 1, -0.3, 0.3)) / 9
            m |= a.disc(run * 1.22 * math.cos(b), run * 1.22 * math.sin(b), big * rnd(k, seed + 2, 0.05, 0.12))
        deep = ndimage.distance_transform_edt(m) * a.one
        rings = np.sin(10 * d - 0.40 * t)
        a.lay(m, np.clip(0.56 - 0.40 * deep, 0.16, 0.6) + 0.09 * (rings > 0.6) * (deep > 0.12), ramp)
        a.lay(m & (deep > 0.05) & (deep < 0.12) & (a.Y > 0.05) & (np.sin(6 * ang + 0.5) > -0.55), 0.84, ramp)
        a.rim(ramp, 0.0, 2, of=m)
        pics.append(a)
    r.draw(pics, times, strikes + 7, name="Pool", flat=True, dense=32, y=1.0)
    r.breaks = strikes + 6
    for i in range(n):
        ang = spread(n, (i * 4) % n, seed + 3, 0.4)
        front = math.sin(ang) > 0.35
        z = (30, 22, 17, 38, 26)[i % 5] if not front else (18, 14, 20)[i % 3]
        R, h, t0 = rnd(i, seed + 4, 60, 100) * big, rnd(i, seed + 5, 24, 130) if not front else rnd(i, seed + 5, 12, 40), 3 + int(50 * i / n)

        def way(f, i=i, ang=ang, R=R, h=h, t0=t0):
            g = f - t0
            if g < 0:
                return None
            k = 0.12 + 0.88 * ease(0, 34, g)
            wob = 0.10 * math.sin(0.42 * f + 2 * i) * (0.4 + 0.6 * f / strikes)
            e = max(0.0, f - strikes + 4) / 6.0
            pull = min(1.0, e) ** 1.5
            y = h * (0.35 + 0.65 * ease(0, 40, g)) + 5 * math.sin(0.11 * f + i)
            s = k * (1 - 0.92 * pull)
            return (np.array((R * (1 - pull) * math.cos(ang), y * (1 - pull) + 90 * pull, R * (1 - pull) * math.sin(ang))), q_axis("y", 30 * i + 0.6 * g),
                    (max(0.03, s * (1 + wob)), max(0.03, s * (1 - wob)), max(0.03, s * (1 + wob))))
        r.block("Bubble%d" % (i + 1), (z, z, z), bubble(ramp, i, -0.03), way, glow=True)
    drops(r, 14, (0, 60, 40), seed + 9, ramp, t0=18, speed=(0.8, 2.0), up=(1.0, 3.0), life=46, floor=0)
    for k, one in enumerate(r.pieces[-14:]):                                    # it drips, now here, now there
        base, late = one["way"], 4 * k
        one["way"] = lambda f, base=base, late=late: base(f - late)
    return r


def bile_splash(name="Bile_Splash", ramp=MOSS, seed=1071):
    """Bile bursts over him: a crown of it with drops at its ends, bubbles that pop, and what goes on running down him."""
    r = Rig(name, 74, foe=True, seed=seed)
    times = [0, 2, 4, 6, 9, 13, 18, 24, 32]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.3, 3.0, 40)
        if t >= 6:                                                              # it runs down him
            q = (t - 6) / 46.0
            for k, (x, y0, l0, w) in enumerate(((-0.26, 0.30, 0.62, 0.075), (-0.06, 0.40, 0.36, 0.050), (0.13, 0.36, 0.78, 0.085), (0.31, 0.22, 0.44, 0.055))):
                l = l0 * min(1.0, 0.25 + 2.2 * q)
                y, w = y0 - 0.30 * q, w * (1 - 0.5 * q)
                m = a.stroke(x, y, x + 0.03, y - l, w * 0.55, w * 0.85) | a.disc(x + 0.03, y - l, w * 1.25)
                a.lay(m, 0.50 - 0.15 * q + 0.22 * (a.X < x), ramp)
            a.rim(ramp, 0.0, 1)
        if t <= 24:
            b = Art(3.3, 3.0, 40)
            splash(b, min(1.0, t / 26.0), ramp, 5, 1.42, 13, (0, -0.15), (-0.35, math.pi + 0.35))
            a.rgb[b.on] = b.rgb[b.on]
            a.on |= b.on
        pics.append(a)
    r.draw(pics, times, 50, dense=40)
    r.breaks = 62
    drops(r, 14, (0, CHEST, 14), seed + 3, ramp, t0=1, sizes=(12, 9, 7), speed=(2.4, 5.4), up=(2.0, 6.0), life=46)
    for i in range(8):
        b = spread(8, i, seed + 7)
        z, t0, l = (20, 14, 17)[i % 3], 5 + 3 * i, 18 + 2 * (i % 4)

        def way(f, b=b, z=z, t0=t0, l=l, i=i):
            g = f - t0
            if g < 0 or g > l:
                return None
            k, pop = out(min(1.0, g / (l * 0.7)), 1.6), max(0.0, (g - l + 3) / 3.0)
            return np.array((rnd(i, seed + 8, 26, 62) * math.cos(b), CHEST + 34 * math.sin(b) + 0.7 * g, 18)), q_axis("y", 40.0 * i), (k * (1 + 0.5 * pop), max(0.05, k * (1 - 0.8 * pop)), k * (1 + 0.5 * pop))
        r.block("Bubble%d" % (i + 1), (z, z, z), bubble(ramp, i % 3, 0.08), way, like="Bubble%d" % (i % 3 + 1) if i > 2 else None, glow=True)
    dust(r, ((14, 6.4, 1.2, 1), (166, 6.4, 1.2, 1)), (0, 12, 0), seed + 9, ramp=ramp, t0=2)
    return r


def bark(seed=1, up=0.0):
    """A root's length: bark in long furrows, moss on its upper side."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        t = {"top": 0.50, "front": 0.38, "left": 0.45, "right": 0.25, "back": 0.24, "bottom": 0.15}[side] + up
        n = noise(j * 1.0, i * 0.28, 2.4, seed)
        t = t + 0.26 * (n - 0.5) - 0.16 * (np.sin(1.25 * j + 0.6 * np.sin(0.22 * i + seed)) > 0.72)
        img = np.zeros((h, w, 4), np.uint8)
        c = shade(WOOD, np.clip(t, 0.02, 0.9), 12)
        green = shade(LEAF, np.clip(t + 0.02, 0.1, 0.9), 10)
        moss = (noise(j * 1.0, i * 1.0, 3.2, seed + 3) > (0.55 if side in ("left", "top") else 0.70))
        img[..., :3] = np.round(np.where(moss[..., None], green, c))
        img[..., 3] = 255
        return img
    return paint


def thorn(paint_seed=1):
    return chunk(BONE, paint_seed, -0.20)


def arch(r, tag, a0, a1, rise, thick, t0, stays, goes, n=5, seed=1, thorns=2, looks=2, sway=0.0):
    """A root that comes out of the ground at a0, goes over in a bow and in again at a1 (x, z), length by length; it holds, and is drawn back the way it came."""
    a0, a1 = np.array((a0[0], 0.0, a0[1]), float), np.array((a1[0], 0.0, a1[1]), float)
    far = float(np.linalg.norm(a1 - a0))
    pts = []
    for k in range(n + 1):
        p = k / n
        c = a0 + (a1 - a0) * p
        pts.append(np.array((c[0], -8 + (rise + 8) * math.sin(math.pi * min(1.0, 0.06 + 0.88 * p)) ** 0.85, c[2])))
    for k in range(n):
        p, q_ = pts[k], pts[k + 1]
        d = q_ - p
        l = float(np.linalg.norm(d))
        w = thick * (1 - 0.42 * k / n)
        size = (int(round(w)), int(round(l * 1.22)), int(round(w)))
        t = t0 + 2.2 * k

        def way(f, p=p, d=d, t=t, k=k, l=l):
            if f < t:
                return None
            grow = min(1.0, 0.25 + (f - t) / 3.0)
            back = t0 + stays + goes * (1 - (k + 1) / n)
            if f > back:
                grow *= 1 - (f - back) / 4.0
                if grow <= 0.05:
                    return None
            s = sway * math.sin(0.16 * f + 0.7 * k + seed)
            return p + d * 0.5 * grow + np.array((0, 0, s * k)), q_mul(upon(d), q_axis("y", 25 * k)), (1.0, grow, 1.0)
        name = "%s_%d" % (tag, k + 1)
        r.block(name, size, bark(seed + k % looks), way)
        if k < thorns:
            side = 1 if (k + seed) % 2 else -1
            up = q_mul(upon(d), q_axis("z", -68 * side))
            off = q_rot(upon(d), (side * (w * 0.5 + 4), 0, 0))

            def spike(f, way=way, up=up, off=off):
                got = way(f)
                return None if got is None else (got[0] + np.array(off), up, (1.0, got[2][1], 1.0))
            r.block("%s_T%d" % (tag, k + 1), (5, 14, 5), thorn(seed), spike, like=getattr(r, "thorn", None))
            r.thorn = getattr(r, "thorn", None) or "%s_T%d" % (tag, k + 1)          # every thorn of a rig shows the first one's picture


def leaves(r, n, seed, at, t0=6, life=60, way_="up", ramp=LEAF, big=1.0):
    """Leaves in the air: each a small flat block that turns over and over as it goes."""
    for i in range(n):
        b = spread(n, i, seed)
        R, y0, t = rnd(i, seed + 1, 40, 110) * big, rnd(i, seed + 2, 6, 60), t0 + int(rnd(i, seed + 3, 0, 26))

        def way(f, i=i, b=b, R=R, y0=y0, t=t):
            g = f - t
            if g < 0 or g > life:
                return None
            c = b + 0.055 * g
            s = min(1.0, g / 5.0) * (1 - ease(life - 12, life, g))
            return (np.array(at) + np.array((R * math.cos(c), y0 + (1.15 * g if way_ == "up" else 34 * math.sin(0.05 * g)), R * math.sin(c))),
                    q_mul(q_axis("y", 7 * g + 40 * i), q_axis("x", 11 * g)), max(0.03, s))
        r.block("Leaf%d" % (i + 1), ((13, 2, 8), (10, 2, 7), (15, 2, 9))[i % 3], chunk(ramp, seed + i % 3, 0.06), way, like="Leaf%d" % (i % 3 + 1) if i > 2 else None)


def roots_gather(name="Roots_Gather", strikes=84, seed=1101):
    """Roots as thick as arms come out of the ground round her, bow over and sway; the grass cracks open, leaves go round and up."""
    r = Rig(name, strikes + 12, ground=True, seed=seed)
    times = [0, 6, 13, 22, 33, 46, 60, 74]
    cr = branches(9, seed + 1, 1.2, 1.9, 1.0, 7, 0.16, 0.075, 0.55)
    pics = []
    for i, t in enumerate(times):
        a = Art(4.0, 4.0, 32)
        glowing(a, cr, 0.2 + 0.8 * t / 66.0, 0.42 + 0.30 * t / 80.0 + (0.08 if i % 2 else 0), SOIL, LEAF, 1.0)
        pics.append(a)
    r.draw(pics, times, strikes + 8, name="Cracks", flat=True, dense=32, y=1.0)
    r.breaks = strikes + 6
    for i in range(7):
        b = TAU * i / 7 + 0.35
        R0, R1 = 86 + 14 * (i % 2), 48 + 10 * (i % 3)
        low = math.sin(b) > 0.35
        arch(r, "Root%d" % (i + 1), (R0 * math.cos(b), R0 * math.sin(b)), (R1 * math.cos(b + 0.75), R1 * math.sin(b + 0.75)), (44 if low else 92) + 12 * (i % 3), 15 - i % 3, 3 + 6 * i, strikes - 3 - 6 * i, 6, 5, seed + 7 * i, 1, sway=0.9)
    leaves(r, 11, seed + 60, (0, 0, 0), 14, 56)
    return r


def root_grip(name="Root_Grip", seed=1121):
    """Thorned roots shoot up all round him and close over him; the shriek itself goes through him in bows of air; leaves fly."""
    r = Rig(name, 76, foe=True, seed=seed)
    times = [0, 2, 4, 6, 9, 13, 18, 24]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.2, 2.7, 40)
        for k in range(4):                                                      # the scream: bows that come through from the side it was screamed from, each wider
            q = (t - 3.0 * k) / 17.0
            if 0 <= q < 1:
                x0 = -0.75 + 1.45 * out(q, 1.7)
                bend = 0.55 + 0.35 * q
                hi = 0.55 + 0.55 * q
                u = a.Y / hi
                line_ = x0 - bend * u * u
                thick = 0.15 * (1 - q) * np.clip(1 - np.abs(u), 0, 1) ** 0.6 + 0.012
                wob = 0.035 * np.sin(16 * a.Y + 1.1 * t)
                m = (np.abs(a.X - line_ - wob) < thick) & (np.abs(u) < 1)
                a.lay(m, 1.0 - 0.55 * q - 0.25 * (a.X < line_), LEAF)
        a.rim(LEAF, 0.0, 2 if t < 13 else 1)
        pics.append(a)
    r.draw(pics, times, 30, dense=40)
    r.breaks = 60
    for i, (x, z, x1, z1, h, t0) in enumerate(((-58, -10, 26, 24, 74, 0), (56, -14, -24, 20, 88, 1), (-40, 34, 30, 30, 44, 2), (46, 32, -34, 34, 58, 3))):
        arch(r, "Root%d" % (i + 1), (x, BODY[2] + z), (x1, BODY[2] + z1), h, 13 - i % 2, t0, 38 - t0, 14, 6, seed + 9 * i, 3)
    leaves(r, 9, seed + 60, (0, 30, 0), 2, 48, "up", big=0.7)
    dust(r, ((14, 6.0, 1.1, 1), (166, 6.0, 1.1, 1)), (0, 12, 0), seed + 70, t0=1)
    return r


def root_tangle(name="Root_Tangle", seed=1141, end=122):
    """The ground among them is grown over: roots bow out of it and in again all over the place where they stand, thorned; they draw back one by one."""
    r = Rig(name, end, ground=True, seed=seed)
    times = [0, 4, 9, 16, 26, 46, 70, 92]
    cr = [x for k in range(3) for x in [([(p[0] * 1.15 + (-0.9, 0.0, 0.95)[k], p[1] * 0.9 + (0.25, -0.35, 0.2)[k]) for p in ln], w) for ln, w in branches(6, seed + 10 * k, 1.0, 1.5, 1.0, 6, 0.14, 0.070, 0.4)]]
    pics = []
    for i, t in enumerate(times):
        a = Art(5.4, 3.6, 30)
        q = ease(80, end - 8, t)
        glowing(a, cr, min(1.0, 0.2 + t / 18.0), max(0.0, 0.70 - 0.55 * t / 90.0), SOIL, LEAF, 1.0 - 0.6 * q)
        pics.append(a)
    r.draw(pics, times, end - 8, name="Cracks", flat=True, dense=30, y=1.0)
    r.breaks = end - 14
    # great bows of it behind them and to both sides, taller than they are; low ones before them, so that they are seen
    hoops = [(-168, -30, -96, -106, 112, 6), (-84, -112, 26, -122, 158, 6), (44, -118, 136, -80, 128, 6), (150, -56, 182, 34, 74, 5), (-182, 8, -136, 86, 56, 5), (-70, 104, 14, 108, 30, 4), (62, 104, 138, 72, 42, 5)]
    for i, (x0, z0, x1, z1, h, n) in enumerate(hoops):
        arch(r, "Hoop%d" % (i + 1), (x0, z0), (x1, z1), h, 21 - 2 * (i % 3), 1 + int(abs(x0 + x1) / 26), 72 + 4 * (i % 4), 15, n, seed + 9 * i, 2 if i < 3 else 1)
    leaves(r, 8, seed + 60, (0, 0, 0), 4, 70, "up", big=1.35)
    return r


def table(name="Belly_Gathers", strikes=84, seed=1161):
    """What he ate from trembles on the ground about him and hops, higher at each stamp of his feet: dishes, bones, stones; and each stamp sends a ring of dust."""
    r = Rig(name, strikes + 10, ground=True, seed=seed)
    beats = (6, 30, 54, strikes)
    times = [6, 9, 13, 18, 30, 33, 37, 42, 54, 57, 61, 66]
    pics = []
    for i, t in enumerate(times):
        a = Art(4.4, 4.4, 28)
        k = i // 4
        p = (t - beats[k]) / 18.0
        d, ang = a.polar()
        R = 0.7 + (0.75 + 0.22 * k) * out(p, 1.8)
        m = (np.abs(d - R) < (0.10 + 0.03 * k) * (1 - 0.75 * p)) & (np.abs((ang / TAU * 13 + 0.2 * np.sin(3 * ang)) % 1.0 - 0.5) < 0.47 - 0.30 * p)
        a.lay(m, 0.74 - 0.24 * p, SMOKE)
        a.rim(SMOKE, 0.10, 1)
        pics.append(a)
    r.draw(pics, times, 74, name="Ring", flat=True, dense=28, y=1.0, most=4)
    r.breaks = strikes + 6
    kinds = [("Dish", (26, 5, 26), plate()), ("Bone", (8, 28, 8), bone()), ("Rock", (17, 13, 15), chunk(ROCK, seed, -0.06)), ("Cup", (12, 14, 12), chunk(GOLD, seed + 1, -0.12)), ("Crumb", (10, 9, 11), chunk(SOIL, seed + 2))]
    seen = {}
    for i in range(26):
        what, size, paint = kinds[(0, 1, 2, 4, 0, 3, 2, 1, 4, 2, 0, 4, 1)[i % 13]]
        b = spread(26, (i * 7) % 26, seed + 3, 0.4)
        R = rnd(i, seed + 4, 58, 132)
        hop = rnd(i, seed + 5, 0.7, 1.3)
        flat_ = q_axis("y", rnd(i, seed + 6, 0, 360)) if what != "Bone" else q_mul(q_axis("y", rnd(i, seed + 6, 0, 360)), q_axis("x", 90))
        ax = (rnd(i, seed + 7, -1, 1), 0.2, rnd(i, seed + 8, -1, 1))

        def way(f, i=i, b=b, R=R, hop=hop, flat_=flat_, ax=ax, half=size[1] / 2 if what != "Bone" else 4):
            s = min(1.0, (f + 1) / 5.0) * (1 - ease(strikes + 2, strikes + 9, f))
            y, tip = 0.0, 0.0
            for k, t in enumerate(beats):
                g = f - t - i % 3
                l = 15 + 3 * k
                if 0 <= g <= l:
                    y = (16 + 15 * k) * hop * 4 * (g / l) * (1 - g / l)
                    tip = (26 + 14 * k) * math.sin(TAU * g / l) * (1 if i % 2 else -1)
            jit = 0.9 * math.sin(2.6 * f + i) * min(1.0, f / strikes)
            return np.array((R * math.cos(b) + jit, half + y + abs(jit), R * math.sin(b))), q_mul(turned(ax, tip), flat_), max(0.03, s)
        nm = "%s%d" % (what, i + 1)
        r.block(nm, size, paint, way, like=seen.get(what))
        seen.setdefault(what, nm)
    return r


def crockery(r):
    for i, (what, size) in enumerate((("Dish", (24, 5, 24)), ("Bone", (8, 26, 8)), ("Dish", (20, 5, 20)), ("Bone", (7, 22, 7)))):
        b = (0.5, 2.5, 1.2, 1.9)[i]
        r.block("%s%d" % (what, i + 1), size, plate() if what == "Dish" else bone(), thrown((18 * math.cos(b), 20, 16), (3.0 * math.cos(b), 6.4 + 0.5 * i, 1.4), 1180 + i, i % 2, 52, (9, 17)))


def heaving(name="Quake_Row", ramp=SOIL, stone=ROCK, seed=1191, end=104):
    """The ground runs out from the middle of them in three rings that heave up one behind the other and lie down again; dishes, bones and stones jump on them."""
    r = Rig(name, end, ground=True, seed=seed)
    times = [0, 3, 6, 10, 15, 21, 28, 38, 52, 70]
    pics = []
    cr = branches(11, seed + 1, 1.7, 2.5, 1.0, 8, 0.13, 0.075, 0.55)
    for i, t in enumerate(times):
        a = Art(5.4, 5.4, 26)
        d, ang = a.polar()
        q = ease(46, end - 8, t)
        for k in range(3):                                                      # the rings themselves
            p = (t - 5.0 * k) / 26.0
            if 0 <= p <= 1:
                R = 0.45 + 2.15 * out(p, 1.7)
                m = np.abs(d - R * (1 + 0.04 * np.sin(6 * ang + k))) < 0.13 * (1 - 0.7 * p)
                a.lay(m & (np.abs((ang / TAU * 15 + 0.3 * k) % 1.0 - 0.5) < 0.48 - 0.25 * p), 0.74 - 0.22 * p, SMOKE)
        for ln, w in cr:
            n = max(2, int(round((len(ln) - 1) * min(1.0, 0.25 + t / 16.0))) + 1)
            a.under(sum_lines(a, ln[:n], w * (1 - 0.8 * q)), 0.02, ramp)
        a.rim(SMOKE, 0.10, 1)
        a.cut(a.on & (noise(a.px, a.py, 3, seed + 2) < 1.2 * max(0.0, q - 0.3)))
        pics.append(a)
    r.draw(pics, times, end - 8, name="Rings", flat=True, dense=26, y=1.0, most=5)
    r.breaks = end - 12
    n0 = 0
    for ring, (R, n, t0) in enumerate(((44, 6, 1), (92, 10, 7), (142, 14, 13))):
        for i in range(n):
            ang = TAU * (i + rnd(i, seed + 3 + ring, -0.2, 0.2)) / n + 0.3 * ring
            size = ((30, 14, 22), (22, 12, 24), (26, 17, 19))[n0 % 3]
            slab(r, n0, ang, R, size, ramp if n0 % 6 in (0, 1, 3, 4) else stone, None, seed + 5, t0 + i % 3, rnd(n0, seed + 6, 24, 44), rnd(n0, seed + 7, 24, 46), int(rnd(n0, seed + 8, 62, 84)), "Slab", 6)
            n0 += 1
    kinds = [("Dish", (24, 5, 24), plate()), ("Bone", (8, 26, 8), bone()), ("Rock", (15, 12, 14), chunk(ROCK, seed + 9, -0.06))]
    seen = {}
    for i in range(12):
        what, size, paint = kinds[i % 3]
        b, R = spread(12, i, seed + 10), rnd(i, seed + 11, 40, 130)
        nm = "%s%d" % (what, i + 1)
        r.block(nm, size, paint, thrown((R * math.cos(b), 6, R * math.sin(b)), (1.0 * math.cos(b), rnd(i, seed + 12, 4.6, 7.6), 1.0 * math.sin(b)), seed + 13 + i, 2 + int(R / 10), 66, (5, 13), floor=0, half=3), like=seen.get(what))
        seen.setdefault(what, nm)
    rolling(r, 9, SMOKE, seed + 30, 5, None, (9.0, 12.0), (0.8, 1.15), (40, 54), 0.60)
    return r


def sum_lines(a, ln, w):
    m = np.zeros_like(a.on)
    for (x0, y0), (x1, y1) in zip(ln[:-1], ln[1:]):
        m |= a.stroke(x0, y0, x1, y1, max(0.012, w), max(0.010, w * 0.8))
    return m


def eye_pic(open_, look=0.0, wide=1.0, ramp=VOID, white=SOUL, dense=40, high=0.60, up=0.0):
    """An eye: how far it is open (0..1), where it looks (-1 left .. 1 right). A dark lid with a burning edge, a pale ball, an iris in rings, a slit."""
    a = Art(1.30 * wide, 1.05 * wide, dense)
    x, y = a.X / wide, a.Y / wide
    arch_ = np.clip(1 - (np.abs(x) / 0.52) ** 2.0, 0, 1)
    h = 0.5 * high * open_
    lid = np.abs(y) <= 0.5 * high * (0.30 + 0.70 * open_) * arch_ ** 0.75 + 0.055 * (arch_ > 0)
    a.lay(lid & (np.abs(x) < 0.575), 0.16, ramp)
    edge = lid & (np.abs(y) > 0.5 * high * (0.30 + 0.70 * open_) * arch_ ** 0.75 - 0.012)
    a.lay(edge, 0.72, ramp)
    ball = (np.abs(y) <= h * arch_ ** 0.8) & (arch_ > 0.02) & (h > 0.02)
    a.lay(ball, np.clip(0.80 - 0.26 * np.abs(y) / max(h, 0.02) - 0.30 * (np.abs(x) / 0.5) ** 2 - 0.22 * (y > 0.40 * h) - 0.16 * (y > 0.66 * h), 0.2, 0.86), white)
    a.lay(ball & (np.abs(np.sin(9.0 * x + 5.0 * y * np.sign(x))) < 0.10) & (np.abs(x) > 0.27), 0.52, ramp)
    cx, cy = 0.16 * look, up
    d = np.hypot(x - cx, (y - cy) * 1.0)
    iris = ball & (d < 0.215)
    ray = 0.5 + 0.5 * np.sin(13 * np.arctan2(y - cy, x - cx))
    a.lay(iris, np.clip(0.30 + 0.34 * (d / 0.215) ** 1.5 + 0.13 * (ray > 0.6) - 0.42 * (d > 0.180), 0.12, 0.70), ramp)
    a.lay(ball & (np.abs(x - cx) < 0.052 * np.clip(1 - ((y - cy) / 0.20) ** 2, 0, 1) ** 0.6), 0.0, ramp)
    a.lay(ball & (np.hypot(x - cx + 0.075, y - cy - 0.085) < 0.042), 1.0, white)
    a.rim(ramp, 0.0, 2, of=lid)
    return a


EYES = ((0.0, 0), (0.45, 0), (1.0, 0), (1.0, -1), (1.0, 1), (0.8, -0.3))


def blinks(t0, opens, shuts, seed):
    """Which drawing of an eye is shown: it opens, looks here and there, blinks once, shuts."""
    swing = [2, 3, 3, 5, 4, 2, 4, 3, 5, 2]

    def look(f):
        g = f - t0
        if g < opens:
            return 0 if g < opens * 0.5 else 1
        if g > shuts:
            return 1 if g < shuts + 3 else 0
        if int(g / 2.5 + seed) % 13 == 0:
            return 1
        return swing[int((g - opens) / 9.0 + seed) % len(swing)]
    return look


def stare_gathers(name="Stare_Gathers", strikes=84, seed=1201):
    """The ground round it goes dark and burns at its edge; out of it rise eyes, one after another, each as large as a head, and turn to look at the band."""
    r = Rig(name, strikes + 12, ground=True, seed=seed)
    times = [0, 6, 13, 21, 30, 41, 52, 64, 76]
    pics = []
    for i, t in enumerate(times):
        a = Art(4.3, 4.3, 28)
        w = 0.35 + 1.45 * out(min(1.0, t / 60.0), 1.5)
        hole(a, w, w, 0.06 * t, salt=3 + 0.4 * i, stars=1.2, rim=0.13, ragged=0.10)
        drawn_in(a, 12, (i % 4) / 4.0, seed + 1, far=2.1, near=w * 1.15, squash=1.0, wide=0.035)
        pics.append(a)
    r.draw(pics, times, strikes + 8, name="Pool", flat=True, dense=28, y=1.0)
    r.breaks = strikes + 6
    book = [eye_pic(o, l) for o, l in EYES]
    for i in range(10):
        b = TAU * i / 10 + 0.2
        low = math.sin(b) > 0.35
        R, h, t0 = 104 + 12 * (i % 2), (24 if low else 74) + 20 * (i % 3), 4 + 5 * ((i * 3) % 10)
        size = (0.62 if low else 0.92) + 0.16 * (i % 2)

        def way(f, i=i, b=b, R=R, h=h, t0=t0, size=size):
            g = f - t0
            if g < 0:
                return None
            up, e = out(min(1.0, g / 16.0), 2), max(0.0, (f - strikes) / 9.0)
            c = b + 0.004 * f
            s = size * min(1.0, 0.3 + g / 8.0) * (1 + 0.22 * ease(strikes - 14, strikes, f)) * (1 - min(1.0, e))
            return None if s < 0.05 else (np.array((R * math.cos(c), -6 + (h + 6) * up + 5 * math.sin(0.10 * f + 2 * i), R * math.sin(c))), 7 * math.sin(0.07 * f + i), s)
        r.sprite("Eye%d" % (i + 1), book, way, lambda f, t0=t0, i=i: 3 if f > strikes - 26 and f - t0 > 8 else blinks(t0, 7, 400, i)(f), like="Eye1" if i else None, glow=True, dense=40)
    for i, ang in enumerate(ring_of(9, seed + 5)):
        size = ((8, 18, 7), (10, 12, 9), (6, 22, 6))[i % 3]
        r.block("Shard%d" % (i + 1), size, chunk(OBSID, seed + i % 3, 0.04, 0.05, 0.10, 0.24, VOID, 0.0), lambda f, i=i, ang=ang: None if f < 10 + 4 * i or f > strikes + 6 else (
            np.array(((60 + 9 * (i % 4)) * math.cos(ang + 0.008 * f), -8 + 54 * out(min(1.0, (f - 10 - 4 * i) / 26.0), 1.6) * (0.5 if math.sin(ang) > 0.35 else 1.0) + 4 * math.sin(0.12 * f + i), (60 + 9 * (i % 4)) * math.sin(ang + 0.008 * f))),
            q_mul(q_axis("y", 40 * i + 1.3 * f), q_axis("z", 12 * math.sin(0.09 * f + i))), 1.0 - ease(strikes - 2, strikes + 6, f) * 0.95), like="Shard%d" % (i % 3 + 1) if i > 2 else None)
    return r


def stare_opens(name="Stare_Opens", seed=1221):
    """A slit opens in the air before him; it is an eye, wider than he is; it looks him through, a beam of it on him, blinks, and shuts to a line."""
    r = Rig(name, 78, foe=True, seed=seed)
    times = [0, 2, 4, 6, 10, 15, 21, 27, 31, 35, 39, 43]
    look = (0, 0, 0, 0, 0.7, 0.7, -0.8, -0.8, 0, 0, 0, 0)
    opened = (0.06, 0.55, 1.0, 1.12, 1.0, 1.0, 1.0, 1.0, 0.25, 1.0, 0.4, 0.05)
    pics = []
    for i, t in enumerate(times):
        a = eye_pic(min(1.0, opened[i]), look[i], 1.70, dense=40, high=0.60 * max(1.0, opened[i]))
        if 2 <= i <= 6:                                                         # rays of it: what it is seen by goes through him
            for k in range(14):
                b = TAU * (k + 0.5) / 14
                q = (t - 4) / 18.0
                n0 = 0.92 + 0.34 * out(q, 2)
                m = a.stroke(n0 * math.cos(b), 0.62 * n0 * math.sin(b), (n0 + 0.30 * (1 - q)) * math.cos(b), 0.62 * (n0 + 0.30 * (1 - q)) * math.sin(b), 0.055 * (1 - q), 0.012)
                a.under(m, 0.84 - 0.3 * q, VOID)
        pics.append(a)
    r.draw(pics, times, 47, dense=40)
    r.breaks = 62
    for i in range(12):
        b = spread(12, i, seed + 1)
        size = ((5, 14, 5), (8, 8, 7), (4, 18, 4))[i % 3]
        v = rnd(i, seed + 2, 2.6, 5.0)
        r.block("Shard%d" % (i + 1), size, chunk(OBSID, seed + 3 + i % 3, 0.06, 0.05, 0.10, 0.24, VOID, 0.0), thrown((40 * math.cos(b), CHEST + 22 * math.sin(b), 16), (v * math.cos(b), 1.6 + v * 0.6 * math.sin(b), 0.8), seed + 4 + i, 5 + i % 4, 46, g=0.16),
                like="Shard%d" % (i % 3 + 1) if i > 2 else None)
    for i in range(8):                                                          # and dark tears run from it
        x = -44 + 12.5 * i
        r.block("Tear%d" % (i + 1), ((6, 9, 5), (8, 8, 7))[i % 2], bubble(VOID, i % 2), thrown((x, CHEST - 18 + 6 * abs(math.sin(i)), 20), (0.04 * x, 0.6, 0.4), seed + 20 + i, 12 + 4 * i, 34, (0, 2), g=0.13), like="Tear%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    return r


def stare_row(name="Stare_Row", seed=1241, end=124):
    """The ground where they stand is black and burns at its edge, five blocks wide, and it is full of eyes; they look about, blink, and sink with it."""
    r = Rig(name, end, ground=True, seed=seed)
    times = [0, 4, 9, 16, 28, 42, 58, 74, 90, 102, 112]
    wide = (0.5, 1.3, 2.0, 2.45, 2.55, 2.48, 2.55, 2.45, 2.0, 1.2, 0.4)
    pics = []
    for i, t in enumerate(times):
        a = Art(5.8, 4.5, 24)
        hole(a, wide[i], wide[i] * 0.74, 0.05 * t, salt=5 + 0.3 * i, stars=2.2, rim=0.15, ragged=0.09)
        pics.append(a)
    r.draw(pics, times, end - 6, name="Pool", flat=True, dense=24, y=1.0)
    r.breaks = end - 16
    book = [eye_pic(o, l) for o, l in EYES]
    for i in range(13):
        b, far = 2.4 * i + 0.3, math.sqrt((i + 0.6) / 13.0)
        x, z = 142 * far * math.cos(b), 100 * far * math.sin(b)
        t0, l = 6 + int(13 * far) + (i * 5) % 7, 78 + (i * 7) % 12
        size = (0.95, 0.62, 0.78, 1.15)[i % 4]

        def way(f, x=x, z=z, t0=t0, l=l, size=size, i=i):
            g = f - t0
            if g < 0 or g > l:
                return None
            up, gone = out(min(1.0, g / 12.0), 2), ease(l - 14, l, g)
            s = size * min(1.0, 0.4 + g / 9.0) * (1 - 0.7 * gone)
            return np.array((x, -14 + 34 * size * up * (1 - gone) + 2.5 * math.sin(0.09 * f + i), z)), 5 * math.sin(0.06 * f + i), s
        r.sprite("Eye%d" % (i + 1), book, way, blinks(t0, 8, l - 12, i), like="Eye1" if i else None, glow=True, dense=40)
    for i, ang in enumerate(ring_of(9, seed + 5)):
        size = ((8, 20, 7), (10, 13, 9), (6, 25, 6))[i % 3]
        t0 = 8 + 5 * i
        r.block("Shard%d" % (i + 1), size, chunk(OBSID, seed + i % 3, 0.04, 0.05, 0.10, 0.24, VOID, 0.0), lambda f, i=i, ang=ang, t0=t0: None if f < t0 or f > end - 12 else (
            np.array((158 * math.cos(ang), -10 + (46 + 10 * (i % 3)) * out(min(1.0, (f - t0) / 20.0), 1.8) * (1 - ease(end - 34, end - 14, f)) + 3 * math.sin(0.1 * f + i), 116 * math.sin(ang))),
            q_mul(q_axis("y", 40 * i + 1.1 * f), q_axis("z", 10 * math.sin(0.08 * f + i))), 1.0), like="Shard%d" % (i % 3 + 1) if i > 2 else None)
    return r


def slit(a, x, y, long, wide, turn, q, ramp=VOID, salt=1):
    """A tear in the air: a gap that wanders, with lips that do not match and burn, black within with a few stars, and hairs that run on from both its
    ends. q: how far it gapes (0..1)."""
    c, s = math.cos(turn), math.sin(turn)
    u, v = (a.X - x) * c + (a.Y - y) * s, -(a.X - x) * s + (a.Y - y) * c                                                        # along it, across it
    p = np.clip(np.abs(u) / (long / 2), 0, 1)
    mid = long * (0.030 * np.sin(4.6 * u / long * 2 + salt) + 0.016 * np.sin(13.0 * u / long + 2.3 * salt))
    v = v - mid
    on = np.abs(u) < long / 2
    lips = []
    for sd in (0, 1):                                                           # each lip in steps of its own, as cloth tears
        n = noise(np.floor(u * 12) * 3.1 + 500, np.zeros_like(u) + 40.0 * sd, 2.0, salt + 7 * sd) * 0.6 + noise(np.floor(u * 26) + 500, np.zeros_like(u) + 40.0 * sd, 2.0, salt + 3 + 7 * sd) * 0.4
        lips.append(wide * q * np.clip(1 - p ** 1.7, 0, 1) * (0.35 + 1.05 * n))
    in_ = on & (v < lips[0]) & (v > -lips[1])
    hair = on & (np.abs(v) < (0.014 + 0.036 * (1 - p)) * (0.35 + 0.65 * min(1.0, 2 * q)))
    m = in_ | hair
    glow, edge = a.grown(m, 3 if q > 0.3 else 2 if q > 0.12 else 1), a.grown(m, 1 if q > 0.12 else 0)
    a.lay(glow, 0.36, ramp)
    a.lay(edge, 0.86 if q > 0.2 else 0.72, ramp)
    deep = ndimage.distance_transform_edt(in_)
    a.lay(deep > 1.0, 0.20 - 0.18 * np.clip(deep / 5.0, 0, 1) + 0.05 * (np.sin(9 * u + 14 * v) > 0.7), ramp)
    for k in range(5):
        d = rnd(k, salt + 2, -0.34, 0.34) * long
        if wide * q > 0.10:
            a.dot(x + d * c, y + d * s, 1 + k % 2, 0.85, ramp)
    a.rim(ramp, 0.0, 1, of=glow)


def rift_gathers(name="Rift_Gathers", strikes=84, seed=1261):
    """Violet light and black splinters from all round are drawn into it, more and more of them; the air before its mouth goes dark and begins to burn."""
    r = Rig(name, strikes + 10, ground=True, seed=seed)
    times = [0, 6, 13, 21, 30, 41, 52, 64, 76]
    pics = []
    for i, t in enumerate(times):                                               # streaks on the ground that run in to its feet
        a = Art(4.4, 4.4, 28)
        d, ang = a.polar()
        p = min(1.0, 0.3 + t / 60.0)
        drawn_in(a, 17, (i * 0.37) % 1.0, seed + 1, far=2.15, near=0.35, squash=1.0, wide=0.050)
        drawn_in(a, 13, (i * 0.37 + 0.5) % 1.0, seed + 2, far=1.8, near=0.45, squash=1.0, wide=0.036, turn=0.2)
        ring_ = np.abs(d - (0.55 + 0.25 * p) * (1 + 0.10 * np.sin(6 * ang + i))) < 0.08 * p
        a.lay(ring_ & (np.sin(9 * ang + 0.9 * i) > -0.5), 0.70, VOID)
        a.rim(VOID, 0.02, 1)
        pics.append(a)
    r.draw(pics, times, strikes + 7, name="Streaks", flat=True, dense=28, y=1.0)
    r.breaks = strikes + 5
    mouth = np.array((-62.0, 88.0, 20.0))
    book = []
    for k in range(3):                                                          # the dark before its mouth
        a = Art(1.7, 1.7, 40)
        hole(a, 0.48, 0.48, 0.9 * k, salt=7 + 2 * k, stars=1, rim=0.13, ragged=0.10, torn=True)
        drawn_in(a, 9, k / 3.0, seed + 3, far=0.80, near=0.56, squash=1.0, wide=0.030)
        book.append(a)
    r.sprite("Mouth", book, lambda f: None if f < 14 or f > strikes + 5 else (mouth, 5.0 * f, (0.15 + 0.95 * ease(14, strikes, f)) * (1 + 0.07 * math.sin(0.7 * f)) * (1 - 0.6 * ease(strikes, strikes + 5, f))), lambda f: (f // 4) % 3, glow=True, dense=40)
    for i in range(30):
        ang, t0, l = spread(30, (i * 11) % 30, seed + 4, 0.4), 2 + int(62 * i / 30), int(rnd(i, seed + 5, 18, 27))
        size = ((6, 15, 6), (9, 10, 8), (4, 19, 4), (7, 7, 7))[i % 4]
        R, h = rnd(i, seed + 6, 96, 142), rnd(i, seed + 7, 0, 120)
        a0 = np.array((R * math.cos(ang), h * (0.35 if math.sin(ang) > 0.3 else 1.0), R * math.sin(ang)))

        def way(f, a0=a0, t0=t0, l=l, i=i):
            g = (f - t0) / float(l)
            if g < 0 or g > 1 or f > strikes + 4:
                return None
            k = g ** 1.9
            side = 34 * math.sin(math.pi * g) * (1 if i % 2 else -1)
            at = a0 + (mouth - a0) * k + np.array((0, side * 0.5, side))
            return at, q_mul(upon(mouth - a0), q_axis("y", 16 * g * l)), max(0.05, min(1.0, 5 * g) * (1 - 0.72 * k))
        glows = i % 4 == 3
        r.block("Shard%d" % (i + 1), size, ember(VOID, 1, 0.84, 0.36) if glows else chunk(OBSID, seed + i % 4, 0.05, 0.05, 0.10, 0.24, VOID, 0.0), way, like="Shard%d" % (i % 4 + 1) if i > 3 else None, glow=glows)
    return r


def rift_rip(name="Rift_Rip", seed=1281):
    """The roar tears him: three long gaps open across him one after another, black with stars in them and lips that burn, and shut; splinters of what was there."""
    r = Rig(name, 74, foe=True, seed=seed)
    times = [0, 2, 4, 6, 9, 13, 18, 24, 31, 38, 45]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.1, 2.8, 40)
        for k, (x, y, long, wide, turn, late) in enumerate(((-0.46, 0.20, 1.95, 0.20, 2.08, 0), (0.04, 0.02, 2.50, 0.30, 2.24, 2), (0.56, -0.18, 1.85, 0.19, 2.02, 4))):
            g = t - late
            if g < 0:
                continue
            gape = min(1.0, 0.15 + g / 5.0) if g < 16 else 1 - 0.98 * ease(16, 40, g)
            slit(a, x, y, long * out(min(1.0, 0.45 + g / 6.0), 2), wide, turn, gape, VOID, 11 + k)
        if 1 <= i <= 6:                                                         # the roar itself: broad bows that go through
            for k in range(3):
                q = (t - 2 - 3.0 * k) / 15.0
                if 0 <= q < 1:
                    u = a.Y / (0.72 + 0.45 * q)
                    x0 = -0.9 + 1.9 * out(q, 1.7) - 0.72 * u * u
                    a.under((np.abs(a.X - x0) < 0.10 * (1 - q) * np.clip(1 - np.abs(u), 0, 1) ** 0.6 + 0.010) & (np.abs(u) < 1), 0.70 - 0.3 * q, VOID)
        a.rim(VOID, 0.0, 1)
        pics.append(a)
    r.draw(pics, times, 49, dense=40)
    r.breaks = 60
    splinters(r, 14, (0, CHEST, 18), seed + 1, OBSID, sizes=((6, 20, 5), (9, 12, 8), (5, 26, 5)), speed=(3.0, 6.0), glow=False, t0=2)
    for i in range(6):
        b = spread(6, i, seed + 5)
        r.block("Spark%d" % (i + 1), (7, 7, 7), ember(VOID, i % 2, 0.86, 0.36), thrown((10 * math.cos(b), CHEST, 18), (4.0 * math.cos(b), rnd(i, seed + 6, 1.2, 4.6), 1.4 + 1.2 * math.sin(b)), seed + 7 + i, 3 + i, 40), like="Spark%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    return r


def rift_row(name="Rift_Row", seed=1301, end=122):
    """Behind the band the air stands open in tall gaps, taller than any of them; black cracks run from one to the next through the grass; splinters rise and are
    drawn in until they shut."""
    r = Rig(name, end, ground=True, seed=seed)
    times = [0, 4, 9, 15, 24, 40, 60, 80, 98]
    cr = [([(p[0] * 1.2 + x, p[1] * 0.62 + z) for p in ln], w) for k, (x, z) in enumerate(((-1.6, 0.85), (-0.1, 1.05), (1.5, 0.75), (0.3, -0.6))) for ln, w in branches(5, seed + 9 * k, 0.9, 1.5, 1.0, 6, 0.13, 0.070, 0.45)]
    pics = []
    for i, t in enumerate(times):
        a = Art(5.8, 4.0, 28)
        q = ease(76, end - 8, t)
        glowing(a, cr, min(1.0, 0.2 + t / 16.0), max(0.10, 0.86 - 0.60 * t / 90.0), VOID, VOID, 1.0 - 0.6 * q)
        pics.append(a)
    r.draw(pics, times, end - 6, name="Cracks", flat=True, dense=28, y=1.0)
    r.breaks = end - 14
    books = []
    for kind in range(2):
        book = []
        for k, gape in enumerate((0.10, 0.45, 0.85, 1.0, 0.90)):
            a = Art(1.35, 3.1, 26)
            slit(a, 0, 0, 2.9 * (0.55 + 0.45 * min(1.0, gape * 1.3)), 0.46, math.pi / 2 + (0.06 if kind else -0.05), gape, VOID, 21 + 10 * kind)
            for j in range(6):                                                  # light that runs into it from both sides
                y, p = rnd(j, 22 + k, -1.0, 1.0), rnd(j, 23 + k)
                sx = 1 if j % 2 else -1
                a.under(a.stroke(sx * (0.42 + 0.14 * p), y, sx * (0.50 + 0.16 * p), y + 0.05 * sx, 0.024, 0.008), 0.72, VOID)
            book.append(a)
        books.append(book)
    gaps = [(-134, -58, 0.78, 9, 2), (-60, -100, 1.06, -6, 5), (22, -112, 1.24, 4, 0), (108, -88, 0.92, -8, 7), (-168, 6, 0.50, 14, 10), (166, -26, 0.56, 10, 12)]
    for i, (x, z, size, turn, late) in enumerate(gaps):
        def way(f, x=x, z=z, size=size, turn=turn, late=late, i=i):
            g = f - late
            if g < 0 or g > end - 12 - late:
                return None
            gone = ease(end - 34 - late, end - 12 - late, g)
            s = size * (1 + 0.03 * math.sin(0.21 * f + i))
            return np.array((x, 95 * size, z)), turn, (s * max(0.06, 1 - 0.9 * gone), s * (0.35 + 0.65 * out(min(1.0, (g + 1) / 6.0), 2.4)) * (1 - 0.35 * gone), 1.0)
        r.sprite("Gap%d" % (i + 1), books[i % 2], way, lambda f, late=late, i=i: min(3, max(0, (f - late) // 3)) if f - late < 16 else (3 if ((f + 5 * i) // 7) % 2 else 4) if f < end - 30 else 2 if f < end - 24 else 1,
                 like="Gap%d" % (i % 2 + 1) if i > 1 else None, glow=True, dense=26)
    for i in range(22):
        x, z, s, _t, late = gaps[i % 4]
        b, t0, l = 2.4 * i, 10 + int(64 * i / 22), int(rnd(i, seed + 5, 22, 34))
        R = rnd(i, seed + 6, 60, 130)
        a0, a1 = np.array((x + R * math.cos(b), 0.0, z + 40 + 0.7 * R * abs(math.sin(b)))), np.array((x, 95 * s, z + 3))
        size = ((6, 15, 6), (9, 10, 8), (4, 20, 4))[i % 3]

        def way(f, a0=a0, a1=a1, t0=t0, l=l, i=i):
            g = (f - t0) / float(l)
            if g < 0 or g > 1:
                return None
            k = g ** 1.7
            return a0 + (a1 - a0) * k + np.array((0, 30 * math.sin(math.pi * g), 0)), q_mul(q_axis("y", 50 * i + 10 * g * l), q_axis("z", 60 * k)), max(0.05, min(1.0, 4 * g) * (1 - 0.8 * k))
        r.block("Shard%d" % (i + 1), size, chunk(OBSID, seed + i % 3, 0.05, 0.05, 0.10, 0.24, VOID, 0.0), way, like="Shard%d" % (i % 3 + 1) if i > 2 else None)
    return r


def splat(name="Splat", seed=1321):
    """A goblin hits him like a sack: a fat pop with a dent in it, bows of air, a ring of stars that go round his head, a tooth, a boot, a spoon."""
    r = Rig(name, 78, foe=True, seed=seed)
    times = [0, 2, 4, 6, 9, 13, 18]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.2, 2.9, 44)
        q = t / 24.0
        d, ang = a.polar(0.05, 0.0)
        k = np.floor((ang / TAU % 1.0) * 13).astype(int)
        w_ = np.abs(((ang / TAU % 1.0) * 13) % 1.0 - 0.5) * 2                   # 0 at a point's middle, 1 between two
        tip = np.array([rnd(n, seed + 9, 0.92, 1.40) for n in range(13)])[k]
        far = (0.50 + 0.42 * out(0.25 + q, 2.4)) * (tip * (1 - w_) + 0.74 * w_)
        m = d < far
        if t >= 6:
            m &= d > far * min(0.94, 0.30 + 1.7 * (q - 0.2))
        a.lay(m, np.clip(0.96 - 0.62 * d / np.maximum(far, 0.01), 0.3, 1), GOLD)
        a.lay(m & (d > far - 0.10), 0.36, HOT)
        a.rim(HOT, 0.02, 2 if t < 9 else 1, of=m)
        if 1 <= i <= 5:
            ticks(a, 9, (t - 2) / 16.0, GOLD, seed + 1, 0.2, 0.95, 0.55, 0.40, 0.12)
        pics.append(a)
    r.draw(pics, times, 23, dense=44)
    r.breaks = 66
    pic = W.star_pic(GOLD, 0.44)
    for i in range(7):                                                          # stars that go round his head and fade one by one
        def way(f, i=i):
            g = f - 6 - i
            l = 52 + 2 * (i % 4)
            if g < 0 or g > l:
                return None
            c = TAU * i / 7 + 0.085 * g
            R = 20 + 34 * out(min(1.0, g / 9.0), 2)
            s = min(1.0, 0.3 + g / 7.0) * (1 - ease(l - 12, l, g)) * (1.0 if math.sin(c) > 0 else 0.72)
            return None if s < 0.05 else (np.array((R * math.cos(c), CHEST + 46 + 9 * math.sin(c), 6 + 26 * math.sin(c))), 6 * g, s)
        r.sprite("Star%d" % (i + 1), [pic], way, lambda f: 0, like="Star1" if i else None, glow=True)
    for i, (size, paint) in enumerate((((13, 9, 18), chunk(WOOD, seed + 2, -0.14)), ((5, 24, 5), chunk(WOOD, seed + 3, 0.0)), ((6, 10, 5), bone()), ((9, 7, 9), chunk(MOSS, seed + 4, -0.25)), ((6, 9, 5), bone()), ((22, 5, 22), plate()))):
        b = (0.7, 1.4, 2.2, 0.2, 2.8, 1.9)[i]
        r.block("Bit%d" % (i + 1), size, paint, thrown((16 * math.cos(b), CHEST, 20), (3.6 * math.cos(b), 3.6 + 2.6 * math.sin(b), 1.6), seed + 5 + i, 2 + i % 3, 52, (8, 18)))
    dust(r, ((18, 7.0, 1.35, 2), (162, 7.0, 1.35, 2), (90, 5.4, 1.0, 1)), (0, CHEST - 22, 0), seed + 40, t0=3)
    return r


def rubble(name="Rubble_Row", ramp=ROCK, light=SOUL, seed=1341, end=112):
    """The mountain has come down among them: cracks all through the grass, slabs that jump where they stand and lie about, three of the boulders half sunk in,
    a great ring of dust."""
    r = Rig(name, end, ground=True, seed=seed)
    times = [0, 3, 6, 10, 16, 24, 36, 52, 70, 88]
    cr = branches(12, seed + 1, 1.7, 2.6, 1.0, 8, 0.13, 0.085, 0.60)
    pics = []
    for i, t in enumerate(times):
        a = Art(5.6, 4.6, 26)
        q = ease(56, end - 8, t)
        glowing(a, cr, min(1.0, 0.25 + t / 12.0), max(0.0, 0.84 - 0.80 * t / 70.0), ramp, light, 1.0 - 0.5 * q)
        a.cut(a.on & (noise(a.px, a.py, 3, seed + 2) < 1.2 * max(0.0, q - 0.4)))
        pics.append(a)
    r.draw(pics, times, end - 8, name="Cracks", flat=True, dense=26, y=1.0, most=5)
    r.breaks = end - 14
    sizes = ((34, 15, 26), (22, 12, 28), (28, 21, 20), (17, 10, 18), (24, 11, 20))
    for i in range(26):
        far, ang = math.sqrt((i + 0.8) / 26.0), 2.4 * i + 0.4
        size = sizes[i % 5]
        x, z = 158 * far * math.cos(ang), 122 * far * math.sin(ang)
        slab(r, i, math.atan2(z, x), math.hypot(x, z), size, ramp, light, seed + 3, 1 + int(15 * far), rnd(i, seed + 4, 20, 52), rnd(i, seed + 5, 14, 58), int(rnd(i, seed + 6, 66, 90)), "Slab", 5)
    for i, (x, z, big) in enumerate(((-96, -58, 46), (72, -86, 52), (128, 20, 38))):
        t0 = 2 + 4 * i

        def way(f, x=x, z=z, big=big, t0=t0, i=i):
            g = f - t0
            if g < 0 or g > end - 14 - t0:
                return None
            y = 230 * (1 - g / 5.0) ** 1.3 if g < 5 else 6 * abs(math.sin(0.9 * (g - 5))) * math.exp(-(g - 5) / 5.0)
            return np.array((x, big * 0.30 + y - (big + 6) * ease(end - 40 - t0, end - 16 - t0, g), z)), q_mul(q_axis("y", 30 + 47 * i), q_axis("z", (14, -20, 24)[i])), 1.0
        r.block("Boulder%d" % (i + 1), (big, int(big * 0.84), int(big * 0.9)), chunk(ramp, seed + 20 + i, -0.10, 0.05, 0.13, 0.18, light, 0.02, cut=3), way)
    rolling(r, 11, SMOKE, seed + 30, 2, light, (10.0, 14.0), (0.8, 1.2), (42, 58), 0.62)
    chips(r, 9, (0, 10, 0), seed + 40, ramp, sizes=(12, 9, 7), speed=(3.0, 7.0), up=(4.0, 7.4), t0=2, life=52, floor=0)
    return r


# ------------------------------------------------------------------------------------------------ the pack's files
ALL = {
    # the Trork Chieftain's Earthsplitter
    "Rift_Rises": lambda: lifted("Rift_Rises", n=19, big=1.22, reach=(56, 112), high=(30, 128)), "Rift_Hit": lambda: upheaval("Rift_Hit"), "Rift": rift,
    # the Aberrant Brute's Burst
    "Bile_Gathers": swells, "Bile_Splash": bile_splash, "Bile_Pool": lambda: bog("Bile_Pool", MOSS, 1.85, 18),
    # Hedera's Shriek
    "Roots_Gather": roots_gather, "Root_Grip": root_grip, "Root_Tangle": root_tangle,
    # the Firesteel Golem's Furnace Spin (it lands as the fire burst)
    "Furnace_Gathers": furnace, "Furnace_Wheel": wheel,
    # the Feastmaster's Belly Quake, and his Goblin Toss
    "Belly_Gathers": table, "Quake_Hit": lambda: upheaval("Quake_Hit", SOIL, GOLD, SMOKE, False, 1185, crockery, 0.8), "Quake_Row": heaving, "Splat": splat,
    # the Voidtaken Bear's Rift Roar
    "Rift_Gathers": rift_gathers, "Rift_Rip": rift_rip, "Rift_Row": rift_row,
    # the Void Guardian's Mountain Slam
    "Slam_Rises": lambda: lifted("Slam_Rises", ROCK, SOUL, "up", 13, 1.15, seed=907, reach=(62, 128), high=(58, 150), sizes=((40, 32, 36), (25, 21, 27), (15, 13, 14), (32, 36, 28), (19, 16, 18))),
    "Boulder_Falls": boulder_falls, "Rubble_Row": rubble,
    # the Eyes' Great Stare
    "Stare_Gathers": stare_gathers, "Stare_Opens": stare_opens, "Stare_Row": stare_row,
}
WHAT = {
    "Rift_Rises": "Earthsplitter gathers: the ground about the Chieftain's feet cracks and glows, stones tear loose, rise and tremble, and fall as he strikes.",
    "Rift_Hit": "Earthsplitter strikes: slabs as long as a man punch up out of the ground beneath him, fire in their cracks and between them.",
    "Rift": "What Earthsplitter leaves: the ground opens along the whole rank, lava in it, slabs heaved up along its edges, tongues of fire; a crust goes over it and it shuts.",
    "Bile_Gathers": "The Burst gathers: a sour pool under the Brute, bubbles as large as heads that swell round its belly and tremble.",
    "Bile_Splash": "The Burst strikes: a crown of bile goes over him, bubbles pop, and it runs down him.",
    "Bile_Pool": "What the Burst leaves: a pool of bile among them, bubbles that swell on it and pop.",
    "Roots_Gather": "The Shriek gathers: thorned roots come out of the ground round Hedera, bow over and sway; leaves go round and up.",
    "Root_Grip": "The Shriek strikes: the scream goes through him in bows of air, thorned roots shoot up round him and close.",
    "Root_Tangle": "What the Shriek leaves: the ground among them grown over with roots that bow out of it and in again, and draw back one by one.",
    "Furnace_Gathers": "Furnace Spin gathers: fire comes out of the ground round the Golem and goes round it, faster and nearer.",
    "Furnace_Wheel": "Furnace Spin: a wheel of fire five blocks wide goes round among them, slows, and burns down to a black ring.",
    "Belly_Gathers": "Belly Quake gathers: dishes, bones and stones hop on the ground about the Feastmaster, higher at each stamp.",
    "Quake_Hit": "Belly Quake strikes: earth and stone jump up under him, a dish and a bone with them.",
    "Quake_Row": "What Belly Quake leaves: three rings of ground that heave up one behind the other, dishes, bones and stones jumping on them.",
    "Splat": "A goblin hits him like a sack: a pop, bows of air, stars that go round his head, a boot and a spoon.",
    "Rift_Gathers": "Rift Roar gathers: violet light and black splinters are drawn to the Bear's mouth, before which the air goes dark.",
    "Rift_Rip": "Rift Roar strikes: three gaps tear open across him, black with stars in them, and shut.",
    "Rift_Row": "What Rift Roar leaves: behind the band the air stands open in tall gaps; splinters rise and are drawn in until they shut.",
    "Slam_Rises": "Mountain Slam gathers: boulders tear loose round the Guardian, rise over its head and shoot up out of sight.",
    "Boulder_Falls": "Mountain Slam strikes: a boulder wider than he is comes down on him and goes to pieces.",
    "Rubble_Row": "What Mountain Slam leaves: cracks through all the ground they stand on, slabs, three boulders sunk in it, a great ring of dust.",
    "Stare_Gathers": "The Great Stare gathers: the ground round the Eye goes dark, and out of it rise eyes that turn to look at the band.",
    "Stare_Opens": "The Great Stare strikes: an eye as wide as he is opens before him, looks him through, blinks and shuts.",
    "Stare_Row": "What the Great Stare leaves: a black pool where they stand, full of eyes that look about, blink, and sink with it.",
}


def export(props):
    """Every piece, into the pack and into props.json's table."""
    for name, what in WHAT.items():
        write(ALL[name](), what, props)


# ------------------------------------------------------------------------------------------------ looked at
def view(names, frames, path, size=(400, 290), block=56.0, ground="meadow", look=(0, 0.75, 0)):
    """Pieces on the grass, no bodies: a row each."""
    board = Image.new("RGB", (size[0] * len(frames), size[1] * len(names)), (16, 18, 24))
    pen = ImageDraw.Draw(board)
    for y, name in enumerate(names):
        rig = (ALL.get(name) or W.ALL[name])()
        model, atlas, clip, n = rig.build()
        keys = sum(len(v) for t in clip["nodeAnimations"].values() for v in t.values())
        print("%-18s %2d nodes, texture %s, %d frames, %d keys" % (name, n, atlas.shape[1::-1], rig.end, keys))
        for x, f in enumerate(frames):
            lawn, l_atlas = H.floor(ground, 14)
            faces = H.put(B.flatten(lawn, texture_id=0))
            if f <= rig.end:
                mine = B.flatten(model, pose=B.sample_anim(clip, f), texture_id=1)
                H.put(mine, (0, 0.02, 0) if rig.ground else (0, -P.FLOOR / PX, 0), 0)
                faces += mine
            e, at = np.array(P.EYE, float) * PX + np.array(look, float) * PX, np.array(look, float) * PX
            fov = 2 * math.degrees(math.atan(size[1] / block * PX / 2 / float(np.linalg.norm(e - at))))
            pic = B.render(faces, [l_atlas, atlas], tuple(e), tuple(at), size=size, fov=fov, ssaa=2, flat_light=0.97, bloom=0.22, bg_top=(120, 176, 232), bg_bottom=(168, 206, 236)).convert("RGB")
            board.paste(pic, (size[0] * x, size[1] * y))
            pen.text((size[0] * x + 6, size[1] * y + 4), "%s  %d" % (name, f) if x == 0 else str(f), fill=(10, 12, 18), font=ImageFont.truetype(H.FONT if hasattr(H, "FONT") else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14))
    board.save(path)
    print(path, board.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "view":
        view(a[1].split(","), [int(v) for v in (a[2] if len(a) > 2 else "4,12,24,40,60,84").split(",")], a[3] if len(a) > 3 else W.OUT + "scene.png")
