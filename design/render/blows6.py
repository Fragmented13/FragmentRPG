"""How a blow lands (Dec 24, 2026): forty-six landings, one for each way of hitting, and what a heavy one does to the ground.

A landing is a prop (rpg/props.json) hung on whom it strikes: one clip, Play, at 60 frames a second, 0.9 to 1.3 s long. What has a body is built in
blocks and thrown about; light, cracks and arcs are drawn; both with the kit of blowkit6 (its Rig, its Art, its ways). Each opens in a shape of its own,
so that the first tenth of a second says what hit: jaws, a door, a hand's fingers, a ringing cross. Which move lands as which is rpg/look.json (lands);
what a heavy blow, a critical or the last one leaves on the ground is look.json (under), and those are ground rigs that lie at the feet.
Struck from both sides: a second model, mirrored (TWINS). Struck by the enemies alone: foe=True, built from their side.

python3 blows6.py look <Name> [frames] [who]                 a landing on four grounds at fight size: out/look_<name>.png
python3 blows6.py rows <Name,Name> [frames] [who] [grounds]  several under each other: out/rows.png          (who: hero, foe, tank, mage, healer, rotter, small)
The pack's files are written by prop3.py export, which calls export() here and in scenes6.py. An export refuses a piece that breaks a rule of the pack's
(too low, too wide). In motion and at its true time: reel6.py.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
import hawk5 as H
import prop3 as P
from blocky import q_axis, q_mul
from blowkit6 import *                          # noqa: F401,F403


SOIL = tones("#24161c", "#4a2f28", "#70492f", "#946642", "#b98c5c", "#ddb884", "#fff0cc")
ROT = tones("#1c1424", "#3d3240", "#5f5650", "#84805c", "#a9a876", "#cfd0a0", "#f0f2d6")     # flesh that has gone


def spread(n, i, seed, wobble=0.3):
    return TAU * (i + rnd(i, seed, -wobble, wobble)) / n


def dust(r, clumps, at, seed, ramp=None, hot=None, t0=3, life=(38, 54), rise=0.12, drag=0.13, size=0.62, looks=2, squash=0.8, deep=3.0, balls=4):
    """Smoke that bursts out of the hit in clumps: each (which way in degrees, how fast, how large, how many small ones trail it). Sprites of
    two pictures, each on its own way."""
    books = ["Puff%d" % (k + 1) for k in range(looks)]
    pics = [smoke(SMOKE if ramp is None else ramp, seed + 5 * k, size, balls + k, hot) for k in range(looks)]
    n = 0
    for c, (way, fast, big, small) in enumerate(clumps):
        for j in range(small + 1):
            ang = math.radians(way + (0 if j == 0 else (1 if j % 2 else -1) * rnd(n, seed, 16, 34)))
            v = fast * (1 if j == 0 else rnd(n, seed + 1, 0.62, 1.28))
            l = int(rnd(n, seed + 2, *life))
            name = "Puff%d" % (n + 1)
            r.sprite(name, pics[n % looks], drifts(at, (v * math.cos(ang), v * math.sin(ang) * squash, rnd(n, seed + 3, -deep, deep)), seed + n, t0 + (j > 0), l, big * (1 if j == 0 else rnd(n, seed + 4, 0.40, 0.72)), drag, rise),
                     stage(t0, l, (0.09, 0.36, 0.56, 0.72, 0.87)), like=None if n < looks else books[n % looks])
            n += 1


def splinters(r, n, at, seed, ramp, sizes=((4, 18, 4), (5, 13, 4), (3, 22, 3)), name="Splinter", **how):
    """Long pieces: wood, bone, a broken vane."""
    chips(r, n, at, seed, ramp, sizes, name=name, **how)


def chips(r, n, at, seed, ramp, sizes=(8, 10, 13), speed=(1.8, 3.4), up=(1.6, 4.2), t0=3, life=42, ahead=0.8, name="Chip", glow=False, paint=None, wide=TAU, aim=0.0, toward=0.8, flat=3, hold=None, grow=(0.5, 1.0, 3), floor=FLOOR):
    """Pieces that fly out of the hit and fall."""
    for i in range(n):
        ang = aim - wide / 2 + wide * (i + 0.5 + rnd(i, seed, -0.3, 0.3)) / n
        v, s = rnd(i, seed + 1, *speed), sizes[i % len(sizes)]
        p = (paint or chunk)(ramp, seed + i % 6)
        twin = next((j for j in range(i) if sizes[j % len(sizes)] == s and i - j >= 2 * len(sizes)), None)
        three = s if isinstance(s, tuple) else (s, s, max(3, s - flat))
        r.block("%s%d" % (name, i + 1), three, p, thrown(at, (v * math.cos(ang) + ahead, rnd(i, seed + 2, *up), v * math.sin(ang) * 0.6 + toward), seed + 10 + i, t0 + i % 2, life, grow=grow, half=max(three) * 0.4, hold=hold, floor=floor),
                like=None if twin is None else "%s%d" % (name, twin + 1), glow=glow)


def rays(a, n, start, far, q, ramp, salt, uneven=0.32, near=0.62, go=0.62, long=0.30, wide=0.075, rim=1, light=0.88):
    """The points of a star, flung off it: q 0..1 how long ago."""
    for k in range(n):
        ang = start + TAU * k / n
        f = far * (1 - uneven * float(D._hash(k, 3, salt)))
        x = near + go * out(q, 2.2) * (0.6 + 0.5 * f)
        field, u, v = a.spindle(x * math.cos(ang), x * math.sin(ang), ang, long * f * (1 - q) ** 0.7, wide * (1 - 0.55 * q), 0.9)
        m = field > 0
        a.lay(m, light - 0.45 * q + 0.12 * np.sign(v), ramp)
        if rim:
            a.rim(ramp, 0.0, rim, of=m)


def dent(a, q, size, ramp, points=7, start=0.3, salt=5):
    """What a hard thing leaves on a body: a small dark star with a hot edge that cools and closes. q: 0..1."""
    k = size * (1 - 0.45 * q ** 1.5)
    m = a.star(0, 0, points, k * 1.35, k * 0.66, start, 1.2, 0.3, salt)[0] >= 0
    a.lay(m, max(0.10, 0.92 - 0.85 * q), ramp)
    a.lay(a.star(0, 0, points, k * 0.92, k * 0.46, start, 1.2, 0.3, salt)[0] >= 0, 0.0, SMOKE)
    a.rim(ramp, 0.0, 1, of=m)


def bows(a, t, ramp, every=3.0, n=3, high=0.98, thick=0.30, start=-0.10, go=0.92, life=20.0, bend=0.95, rim=2):
    """Bent waves that leave the hit one after another, the way the blow went, each thinner than the one before; they break at last."""
    for k in range(n):
        f = t - every * k
        if f < 0 or f > life:
            continue
        p = f / life
        x = start + go * out(p, 2.1) - 0.05 * k
        h = high * (0.80 + 0.32 * out(p, 2)) * (1 - 0.13 * k)
        a.crescent((x - 0.62 * h, 0.0), 0.86 * h, h, 0.0, -bend, bend, 0.0, 1.0, thick * (1 - 0.78 * p) * (1 - 0.18 * k), ramp, peak=0.5, worn=max(0.0, (p - 0.42) / 0.58), bright=1.0 - 0.34 * p - 0.06 * k, salt=33 + k, rim=rim if p < 0.5 else 1, inner=0.24)


def ticks(a, n, p, ramp, salt=5, start=0.0, near=0.34, go=0.70, long=0.52, fat=0.17, rim=2, squash=1.0, ahead=0.30):
    """The marks round a knock: hard wedges of uneven length, thin where they leave it and cut off square, that jump away. p: 0..1."""
    for k in range(n):
        ang = start + TAU * (k + rnd(k, salt, -0.24, 0.24)) / n
        share = (1.15, 0.62, 0.92, 0.55, 1.05, 0.70)[k % 6] * (1 + ahead * math.cos(ang))
        d0 = near + go * out(p, 2.0) * (0.75 + 0.35 * share)
        d1 = d0 + long * share * (1 - 0.88 * p ** 1.3)
        c, s_ = math.cos(ang), math.sin(ang)
        u, v = a.X * c + a.Y * s_ / squash, -a.X * s_ + a.Y * c
        q = (u - d0) / max(1e-6, d1 - d0)
        half = fat * (0.20 + 0.80 * np.clip(q, 0, 1)) * (1 - 0.70 * p) * (0.7 + 0.4 * share)
        m = (q >= 0) & (q <= 1 - 0.22 * np.abs(v) / np.maximum(half, 1e-6)) & (np.abs(v) <= half)
        a.lay(m, 0.52 + 0.30 * np.clip(q, 0, 1) - 0.18 * p + 0.13 * np.sign(v), ramp)
        a.rim(ramp, 0.0, rim if p < 0.6 else 1, of=m)


def rock_face(a, size, n, ramp, start=0.2, salt=9, tone=0.72, heart=0.55, rim=2):
    """A many-sided plate of light with its sides cut: what a knock is in its first moment."""
    ang = a.polar()[1]
    t = (ang - start) / TAU * n
    k = np.floor(t) % n
    R = size * (0.82 + 0.30 * D._hash(k, 3, salt))
    f = t - np.floor(t)
    R1 = size * (0.82 + 0.30 * D._hash((k + 1) % n, 3, salt))
    edge = R * R1 * math.sin(TAU / n) / np.maximum(1e-6, R * np.sin(f * TAU / n) + R1 * np.sin((1 - f) * TAU / n))      # straight sides
    d = a.polar()[0]
    m = d <= edge
    a.lay(m, tone + 0.20 * (D._hash(k, 7, salt) - 0.5) * 2 - 0.10 * (d > edge * 0.86), ramp)
    a.lay(d <= edge * heart, 1.0, ramp)
    a.rim(ramp, 0.0, rim, of=m)
    return m


def blunt(foe=False, name="Blunt_Blow", ramp=GOLD, size=1.0, bits=WOOD):
    r = Rig(name, 62, foe=foe, seed=11)
    pics, times = [], [0, 2, 4, 6, 8, 11, 14, 18, 22]
    for i, t in enumerate(times):
        a = Art(2.9, 2.6)
        if i >= 1:
            bows(a, t - 3, ramp)
        if t <= 14:
            ticks(a, 11, t / 15.0, ramp, 35, 0.2)
        core = (0.30, 0.46, 0.46, 0.36, 0.24, 0.10, 0, 0, 0)[i] * size
        if core:
            rock_face(a, core, 7, ramp, 0.2 + 0.1 * i, 9, 0.60, 0.62)
        pics.append(a)
    r.draw(pics, times, 27)
    r.breaks = 54
    dust(r, ((6, 7.6, 1.45, 3), (132, 5.4, 1.10, 2), (-122, 5.6, 1.0, 2)), (2, CHEST - 6, 6), 51, hot=ramp)
    splinters(r, 7, (0, CHEST - 4, 10), 61, bits)
    return r


def earth(foe=False, name="Earth_Hit", fire=HOT):
    """A boulder that is there with the blow, goes white along its cracks and flies apart in blocks; dust, and hot cracks that dull."""
    r = Rig(name, 68, foe=foe, seed=13)
    pics, times = [], [0, 2, 4, 6, 8, 11, 15, 19, 24, 30, 37, 45]
    lines = []
    for k, (ang, far) in enumerate(((2.5, 0.62), (1.2, 0.50), (0.25, 0.70), (-0.75, 0.56), (-1.9, 0.62), (-2.9, 0.46))):
        ln = zigzag(0.04 * math.cos(ang), 0.04 * math.sin(ang), far * math.cos(ang), far * math.sin(ang), 5, 0.07, 80 + 7 * k)
        lines.append((ln, 0.050))
        p, b = ln[2], ang + (0.8 if k % 2 else -0.8)
        lines.append((zigzag(p[0], p[1], p[0] + 0.26 * math.cos(b), p[1] + 0.26 * math.sin(b), 3, 0.04, 83 + 7 * k), 0.032))
    for i, t in enumerate(times):
        a = Art(2.9, 2.5)
        if i >= 2 and fire is not None:
            q = min(1.0, (t - 4) / 50.0)
            left = 1.0 if q < 0.45 else 1 - (q - 0.45) / 0.55 * 0.8
            for hot in (0, 1):
                for ln, w in lines:
                    n = max(2, int(round((len(ln) - 1) * left)) + 1)
                    if hot:
                        a.line(ln[:n], w * (1 - 0.45 * q), 0.012, max(0.10, 0.98 - 0.95 * q ** 0.8), fire)
                    else:
                        a.line(ln[:n], w * (1 - 0.45 * q) + a.one * 1.3, 0.012 + a.one * 1.2, 0.0, ROCK)
        if fire is None and 2 <= i <= 7:                                         # a stone with no fire in it: the knock's own marks
            ticks(a, 9, (t - 4) / 14.0, GOLD, 72, 0.4, 0.52, 0.60, 0.40, 0.13)
        pics.append(a)
    r.draw(pics, times, 60)
    # the boulder's own blocks: one in the middle, the others round it
    stones = [((0, 0, 0), 32)] + [((math.cos(b) * x * 1.18, math.sin(b) * x * 1.10, z), s + 3) for b, x, z, s in (
        (0.1, 24, 4, 19), (1.0, 23, -2, 21), (1.9, 24, 6, 18), (2.8, 24, -3, 20), (3.7, 23, 5, 19), (4.6, 24, 0, 21), (5.4, 23, 6, 17), (0.5, 12, 20, 16), (2.6, 13, 20, 15), (4.4, 12, 20, 16))]
    mid = np.array((0.0, CHEST - 6.0, 14.0))
    for i, (at, size) in enumerate(stones):
        q0 = q_mul(q_axis("y", rnd(i, 91, -28, 28)), q_axis("z", rnd(i, 92, -24, 24)))
        d = np.array(at, float)
        d = d / (np.linalg.norm(d) or 1.0)
        if i == 0:
            d = np.array((0.1, 0.4, 0.9))
        v = d * rnd(i, 93, 2.0, 3.2) + np.array((0.5, rnd(i, 94, 1.2, 2.6), 0.4))
        fly = thrown(mid + np.array(at) * 1.12, v, 95 + i, 5, 50 + int(rnd(i, 96, 0, 10)), (4, 11), (1.0, 1.0, 1), 14, half=size * 0.5, turn0=q0)

        def way(f, at=np.array(at, float), q0=q0, fly=fly):
            if f < 5:
                k = 0.80 + 0.32 * out(f / 4.0, 2)
                return mid + at * k, q0, 0.92 + 0.10 * min(1, f / 3.0)
            return fly(f)
        r.block("Stone%d" % (i + 1), (size, size - 2 * (i % 2), size - 3 * (i % 3 == 1)), chunk(ROCK, i, -0.22 if fire is not None else -0.12, 0.05, 0.12, 0.17, fire, 0.0), way)
    dust(r, ((20, 7.0, 1.5, 2), (150, 6.6, 1.4, 2), (-95, 6.0, 1.1, 1)), (0, CHEST - 10, 4), 101, t0=5, hot=fire if fire is not None else GOLD)
    return r


def slash(r, ramp, pics, times, at=(-0.30, 0.0), rx=1.14, ry=1.10, tilt=-0.16, a0=2.05, a1=-1.85, thick=0.50, worn=None, salt=11, heat=None, bright=1.0):
    """One crescent that comes down across the body and breaks into slivers; the glint that rides its end."""
    life = [(0.02, 0.40, 0.7, 0.0, 1.0), (0.04, 0.84, 0.95, 0.0, 1.0), (0.05, 1.0, 1.0, 0.0, 1.0), (0.09, 1.0, 1.0, 0.05, 1.0), (0.15, 1.0, 0.92, 0.15, 0.98), (0.22, 1.0, 0.82, 0.28, 0.95), (0.30, 1.0, 0.72, 0.42, 0.88),
            (0.38, 1.0, 0.62, 0.56, 0.80), (0.46, 1.0, 0.52, 0.70, 0.70), (0.54, 1.0, 0.44, 0.84, 0.60)]
    for i, a in enumerate(pics):
        if i >= len(life):
            break
        tail, head, th, wn, br = life[i]
        grow = 0.012 * max(0, i - 2)
        m = a.crescent(at, rx + grow, ry + grow, tilt, a0, a1, tail, head, thick * th, ramp, peak=0.64, worn=wn, bright=br * bright, salt=salt, rim=2 if i < 6 else 1, strand=0.062, inner=0.10)
        if 1 <= i <= 5:                                                         # a thinner one inside it, a little behind
            a.crescent((at[0] - 0.06, at[1]), rx * 0.66, ry * 0.70, tilt, a0, a1, tail + 0.08, max(tail + 0.12, head - 0.12), thick * 0.24 * th, ramp, peak=0.6, worn=wn * 1.3, bright=0.62 * br, salt=salt + 3, rim=1, inner=0.3)
        if i <= 3:
            ang = a0 + (a1 - a0) * [0.38, 0.82, 0.98, 1.0][i]
            ux, uy = rx * 0.98 * math.cos(ang), ry * 0.98 * math.sin(ang)
            gx, gy = at[0] + ux * math.cos(tilt) - uy * math.sin(tilt), at[1] + ux * math.sin(tilt) + uy * math.cos(tilt)
            size = [0.20, 0.30, 0.38, 0.22][i]
            for b in (0.2, 0.2 + math.pi / 2):
                f, _u, _v = a.spindle(gx, gy, b, size, 0.055, 0.9)
                a.lay(f > 0, 1.0, ramp)


def cut_line(a, q, ang, long, wide, ramp, at=(0.0, 0.0), dark=None):
    """The cut a blade leaves: a line that glows and cools, closing in pieces. q: 0..1."""
    f, u, v = a.spindle(at[0], at[1], ang, long * (1 - 0.18 * q), wide * (1 - 0.5 * q), 0.45)
    m = f > 0
    if q > 0.55:
        m &= D._hash(np.floor(u / 0.09), 3, 77) > (q - 0.55) / 0.45 * 0.9
    core = m & (f > 0.42)
    a.lay(m, max(0.08, 0.80 - 0.75 * q), ramp)
    a.lay(core, max(0.16, 1.0 - 0.80 * q), ramp)
    a.rim(ramp if dark is None else dark, 0.0, 1, of=m)


def blade(foe=False, name="Blade_Slash", ramp=STEEL, mark=HOT):
    r = Rig(name, 62, foe=foe, seed=17)
    times = [0, 2, 4, 6, 8, 11, 14, 17, 21, 25, 30, 36, 42, 49]
    pics = [Art(3.0, 2.9) for _ in times]
    for i, t in enumerate(times):
        if i >= 2:
            cut_line(pics[i], min(1.0, (t - 4) / 50.0), math.radians(-52), 0.86, 0.062, mark, (0.04, -0.02))
    slash(r, ramp, pics, times)
    r.draw(pics, times, 56)
    for i in range(9):                                                          # sparks, thrown on along the blow's end
        ang = -2.3 + 1.7 * (i + rnd(i, 111, -0.3, 0.3)) / 8
        v = rnd(i, 112, 2.6, 4.6)
        r.block("Spark%d" % (i + 1), (3, 9, 3), ember(mark, i % 3, 0.86, 0.3), thrown((10, CHEST - 22, 14), (v * math.cos(ang) * 0.9, v * math.sin(ang) * 0.35 + 2.2, 1.0 + rnd(i, 113, -1, 1.4)), 114 + i, 4 + i % 2, 26 + int(rnd(i, 115, 0, 10)), (14, 26), (0.8, 1.0, 2), 10),
                like="Spark%d" % (i % 3 + 1) if i > 2 else None, glow=True)
    return r


def gashes(pics, times, ramp, lanes, t0=0, tilt=0.0, long=1.0, wide=0.105, bow=0.20, cool=50.0, dark=None, late=2, inner=None):
    """Claw marks: one after another each is torn open from its top, gapes white, and cools as it closes. lanes: how far each lies to the
    side, and how long it is beside the others."""
    for i, t in enumerate(times):
        a = pics[i]
        for k, (x, share) in enumerate(lanes):
            f = t - t0 - late * k
            if f < 0:
                continue
            q = min(1.0, f / cool)
            head = min(1.0, 0.42 + f / 5.0)
            c, s = math.cos(tilt), math.sin(tilt)
            u, v = a.X * c + a.Y * s, -a.X * s + a.Y * c                         # v runs along the mark
            L = long * share * (1 - 0.12 * q)
            p = (L - v) / (2 * L)                                                # 0 at its top, 1 at its foot
            mid = x + bow * (1 - (2 * p - 1) ** 2)
            gape = min(1.0, (f + 2) / 5.0) * (1 - 0.62 * out(q * 1.25, 1.6))
            half = wide * share * gape * np.clip(np.minimum(p / 0.55, (1 - p) / 0.45), 0, 1) ** 0.6
            m = (p >= 0) & (p <= head) & (np.abs(u - mid) <= half)
            if q > 0.6:
                m &= D._hash(np.floor(v / 0.10), k, 71) > (q - 0.6) / 0.4 * 0.95
            field = np.abs(u - mid) / np.maximum(half, 1e-6)
            tone = np.clip(1.04 - 0.62 * field ** 1.4 - 0.92 * q ** 0.75, 0.10, 1)
            a.lay(m, tone, ramp)
            a.rim(ramp if dark is None else dark, 0.0, 2 if q < 0.3 else 1, of=m)
            if f <= 5:                                                          # the claw's point, tearing on
                y = L - 2 * L * head
                gx, gy = x * c - y * s, x * s + y * c
                z, _u, _v = a.spindle(gx, gy, 0.3, 0.20, 0.045, 0.9)
                w, _u, _v = a.spindle(gx, gy, 0.3 + math.pi / 2, 0.24, 0.045, 0.9)
                a.lay((z > 0) | (w > 0), 1.0, ramp)


def claw(foe=False, name="Claw_Swipe", ramp=HOT, bits=None, dark=None):
    r = Rig(name, 62, foe=foe, seed=19)
    times = [0, 2, 4, 6, 8, 10, 13, 16, 20, 25, 31, 38, 46]
    pics = [Art(2.7, 2.6) for _ in times]
    gashes(pics, times, ramp, ((-0.52, 0.80), (-0.17, 1.0), (0.18, 1.0), (0.52, 0.76)), 0, -0.42, 1.02, 0.115, 0.16, 50.0, dark)
    r.draw(pics, times, 56)
    for i in range(10):
        ang = -2.6 + 2.0 * (i + rnd(i, 121, -0.3, 0.3)) / 9
        v = rnd(i, 122, 2.0, 4.2)
        r.block("Bit%d" % (i + 1), ((4, 11, 3), (6, 6, 4), (3, 8, 3))[i % 3], ember(ramp if bits is None else bits, i % 3, 0.80, 0.34),
                thrown((-6 + 3 * (i % 5), CHEST - 8, 12), (v * math.cos(ang), v * math.sin(ang) * 0.3 + rnd(i, 123, 1.4, 3.4), rnd(i, 124, -0.6, 2.0)), 125 + i, 3 + i % 4, 30 + int(rnd(i, 126, 0, 12)), (10, 22), (0.7, 1.0, 2), 10),
                like="Bit%d" % (i % 3 + 1) if i > 2 else None, glow=True)
    return r


def jaw(row, bone, gum, tip=None, wide=1.5, high=0.95, bow=0.19, thick=0.17, dark=None):
    """One jaw as a painted card, its teeth downward: a wet gum bent round and fangs with a lit and a shaded side. row: (where, how long,
    how wide) for each."""
    a = Art(wide + 0.2, high, middle=(0.5, 0.80))
    top = lambda x: -bow * (np.abs(x) / (wide / 2)) ** 2.0                         # the gum's line: its ends hang toward the other jaw
    for x, long, half in row:
        y0 = float(top(x)) + 0.02
        p = (y0 - a.Y) / long                                                    # 0 at its root, 1 at its point
        lean_ = -0.10 * x * np.clip(p, 0, 1) ** 2 * 3
        w = half * np.clip(1 - np.clip(p, 0, 1) ** 1.35, 0, 1)
        u = a.X - x - lean_
        m = (p >= -0.05) & (p <= 1) & (np.abs(u) <= np.maximum(w, a.one * 0.6))
        t = 0.80 - 0.34 * (u > 0.12 * half) - 0.16 * np.clip(0.35 - p, 0, 1) / 0.35 + 0.18 * (np.abs(u + 0.45 * w) < a.one * 1.1)
        a.lay(m, t, bone)
        if tip is not None:
            a.lay(m & (p > 0.52), t * 0.9 + 0.04, tip)
        a.rim(bone if dark is None else dark, 0.0, 2, of=m)
    d = a.Y - top(a.X)
    m = (np.abs(a.X) <= wide / 2) & (d >= -0.035 - 0.03 * np.cos(a.X * 17)) & (d <= thick * (1 - 0.55 * (np.abs(a.X) / (wide / 2)) ** 2))
    a.lay(m, 0.10 + 0.26 * np.clip(d / thick, 0, 1) + 0.34 * (np.abs(d - thick * 0.62) < a.one * 1.0) * (np.sin(a.X * 9) > 0.1), gum)
    a.rim(gum if dark is None else dark, 0.0, 2, of=m)
    return a


def jaws(r, bone, gum, seed=1, snap=4, holds=14, gone=26, wide=1.5, gap=0.98, shut=0.15, tip=None, dark=None, scale=1.0,
         top=((-0.60, 0.26, 0.085), (-0.38, 0.52, 0.125), (-0.13, 0.33, 0.095), (0.13, 0.33, 0.095), (0.38, 0.52, 0.125), (0.60, 0.26, 0.085)),
         low=((-0.50, 0.38, 0.105), (-0.25, 0.30, 0.090), (0.0, 0.33, 0.095), (0.25, 0.30, 0.090), (0.50, 0.38, 0.105))):
    """Two jaws that are wide open with the first frame, shut at `snap` so that the teeth cross, grip, let go and are gone."""
    def open_(f):
        if f <= snap:
            return shut + (gap - shut) * (1 - (f / float(snap)) ** 1.8)
        if f < holds:
            return shut + 0.035 * math.exp(-(f - snap) / 2.5) * math.cos((f - snap) * 1.9)
        return shut + 0.40 * ease(holds, gone, f)
    for side, row, name in ((1, top, "Upper"), (-1, low, "Lower")):
        def way(f, side=side):
            if f > gone:
                return None
            k = scale * min(1.0, 0.80 + 0.06 * f)
            up, back = lean(side * open_(f) * PX * scale)
            wear = ease(holds + 2, gone, f)
            return (0.0, CHEST + up, FRONT + (8 if side > 0 else 4) + back), q_mul(q_axis("x", -TILT), q_axis("z", 0 if side > 0 else 180)), (k * (1 - 0.35 * wear), k * max(0.04, 1 - wear), 1.0)
        r.card(name, jaw(row, bone, gum, tip, wide, dark=dark), way)


def gem_bone(ramp, tip=None, seed=1, up=0.0):
    """A fang's block: pale, a groove down it, darker toward the gum; tip: the ramp its point is dipped in."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        v = (i + 0.5) / h
        t = {"top": 0.86, "front": 0.80, "left": 0.86, "right": 0.55, "back": 0.45, "bottom": 0.90}[side] - 0.20 * (1 - v) + 0.10 * (j == 0) - 0.14 * (j == w - 1) + 0.05 * (D._hash(i // 2, j // 2, seed) - 0.5)
        if side == "front":
            t = t - 0.12 * (np.abs(j - w * 0.62) < 0.8)
        c = shade(ramp, t + up, 12)
        if tip is not None:
            c = np.where((v > 0.45)[..., None], shade(tip, 0.55 + 0.35 * v + 0.10 * (j == 0), 10), c)
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(c)
        img[..., 3] = 255
        return img
    return paint


def snap_marks(pics, times, ramp, snap, rows=((0.13, 5, 1.12), (-0.13, 4, 0.88)), size=0.075, cool=44.0, dark=None):
    """The white line where the teeth meet, and the holes they leave."""
    for i, t in enumerate(times):
        a, f = pics[i], t - snap
        if f < 0:
            continue
        q = min(1.0, f / cool)
        for y, n, wide in rows:
            for k in range(n):
                x = wide * ((k + 0.5) / n - 0.5)
                yy = y * (1 + 1.1 * (2 * x / wide) ** 2)
                s = size * (1 - 0.55 * q)                                       # a hole as a tooth leaves it: hot at its edge, dark within
                z, _u, v = a.spindle(x, yy, math.pi / 2, s * 2.0, s * 0.95, 0.7)
                a.lay(z > 0, max(0.10, 0.95 - 0.88 * q ** 0.8), ramp)
                a.lay(z > 0.55, 0.05, ramp if dark is None else dark)
                a.rim(ramp if dark is None else dark, 0.0, 1, of=z > 0)
        if f < 9:
            z, _u, _v = a.spindle(0, 0, 0, 1.25 * (1 - f / 12.0) + 0.1, 0.075 * (1 - f / 11.0), 0.8)
            a.lay(z > 0, 1.0, ramp)
            a.rim(ramp, 0.0, 1, of=z > 0)
        if f < 7:
            for k in range(6):
                s_ = -1 if k % 2 else 1
                x, y = s_ * (0.82 + 0.07 * f), (k // 2 - 1) * (0.10 + 0.04 * f)
                z, _u, _v = a.spindle(x, y, math.atan2(y, x), 0.20 * (1 - f / 9.0), 0.045, 0.9)
                a.lay(z > 0, 0.95 - 0.06 * f, ramp)
                a.rim(ramp, 0.0, 1, of=z > 0)


def bite(foe=False, name="Bite", bone=BONE, gum=FLESH, ramp=HOT, tip=None, drops=None, scale=1.0):
    r = Rig(name, 62, foe=foe, seed=23)
    times = [0, 2, 4, 6, 8, 11, 14, 18, 23, 29, 36, 44]
    pics = [Art(2.7, 1.9) for _ in times]
    snap_marks(pics, times, ramp, 4)
    r.draw(pics, times, 56)
    jaws(r, bone, gum, 131, tip=tip)
    for i in range(8):
        ang = spread(8, i, 141)
        v = rnd(i, 142, 2.0, 3.8)
        s = (4, 5, 7)[i % 3]
        r.block("Drop%d" % (i + 1), (s, s, s), ember(ramp if drops is None else drops, i % 3, 0.82, 0.36), thrown((14 * math.cos(ang), CHEST, 12), (v * math.cos(ang), rnd(i, 143, 1.2, 3.4), v * math.sin(ang) * 0.6 + 0.7), 144 + i, 4 + i % 2, 34, (8, 20), (0.6, 1.0, 2), 10),
                like="Drop%d" % (i % 3 + 1) if i > 2 else None, glow=True)
    return r


def crystal(r, name, axis, long, thick, ramp, seed, grows, breaks, gone, at=(0.0, 0.0, 0.0), over=1.12, throw=2.4, up=0.0):
    """A stepped crystal that punches out of the middle along an axis, a little too far, stands, and breaks into its blocks."""
    d = np.array(axis, float)
    d = d / np.linalg.norm(d)
    q = q_mul(upon(d), q_axis("y", rnd(seed, 151, 0, 90)))
    at = np.array(at, float)
    steps = ((0.46, 1.0), (0.32, 0.70), (0.22, 0.42))
    y = 0.0
    for k, (share, wide) in enumerate(steps):
        h, w = max(4, int(round(long * share))), max(4, int(round(thick * wide)))
        mid = y + h / 2.0
        y += h
        away = thrown(at + d * mid, d * throw * rnd(seed + k, 152, 0.7, 1.4) + np.array((0, 1.2 + 0.5 * k, 0.6)), seed + k, breaks, gone - breaks, (7, 16), (1.0, 1.0, 1), 12, half=w * 0.6, turn0=q)

        def way(f, mid=mid, away=away):
            if f < grows:
                return None
            if f >= breaks:
                return away(f)
            g = f - grows
            out_ = (0.25 + 0.87 * min(1.0, g / 3.0)) if g < 3 else 1.0 + (over - 1) * math.exp(-(g - 3) / 2.0)
            return at + d * (mid * out_ - 6), q, min(1.0, 0.5 + g / 5.0)
        r.block("%s%d" % (name, k + 1), (w, h, w), gem(ramp, seed + k, up + 0.05 * k, 0.24), way, glow=True)


def ice(foe=False):
    r = Rig("Ice_Impact", 66, seed=29)
    times = [0, 2, 4, 6, 8, 11, 15, 20, 26, 32, 39, 47]
    pics = []
    for i, t in enumerate(times):
        a = Art(2.8, 2.6)
        q = min(1.0, max(0.0, (t - 6) / 50.0))
        if i >= 3:                                                              # rime on the body: a flower of frost
            for k in range(6):
                ang = 0.52 + TAU * k / 6
                L = 0.44 * (1 - 0.35 * q)
                a.line([(0.05 * math.cos(ang), 0.05 * math.sin(ang)), (L * math.cos(ang), L * math.sin(ang))], 0.036, 0.018, 0.96 - 0.62 * q, ICE, rim=1)
                for s in (-1, 1):
                    for far in (0.5, 0.78):
                        x, y = L * far * math.cos(ang), L * far * math.sin(ang)
                        b = ang + s * 0.9
                        a.line([(x, y), (x + 0.13 * (1.2 - far) * math.cos(b), y + 0.13 * (1.2 - far) * math.sin(b))], 0.026, 0.014, 0.92 - 0.62 * q, ICE, rim=0)
        if i <= 2:
            m = a.disc(0, 0, (0.30, 0.42, 0.26)[i])
            a.lay(m, 1.0, ICE)
            a.rim(ICE, 0.0, 2, of=m)
        if 2 <= i <= 7:                                                         # a hard ring that breaks in plates
            p = (t - 4) / 20.0
            m = a.ring(0, 0, 0.72 + 0.52 * out(p, 2.2), 0.085 * (1 - 0.5 * p))
            m &= np.abs((a.polar()[1] / TAU * 14) % 1.0 - 0.5) < 0.5 - 0.42 * p
            a.under(m, 0.95 - 0.3 * p, ICE)
            a.rim(ICE, 0.05, 1, of=m & a.on)
        pics.append(a)
    r.draw(pics, times, 58)
    for i, (deg, z, long, thick) in enumerate(((78, 0.10, 82, 24), (38, 0.30, 64, 19), (4, 0.15, 74, 22), (-34, 0.45, 56, 18), (118, 0.25, 62, 19), (158, 0.35, 72, 22), (198, 0.20, 58, 18), (-78, 0.55, 46, 17), (238, 0.5, 50, 17))):
        ang = math.radians(deg)
        crystal(r, "Ice%d_" % (i + 1), (math.cos(ang), math.sin(ang), z), long, thick, ICE, 180 + 5 * i, i % 2, 26 + i % 4, 58, (0, CHEST - 10, 6), up=-0.06)
    for i in range(6):                                                          # flakes
        ang = spread(6, i, 191)
        r.block("Flake%d" % (i + 1), (6, 6, 2), gem(ICE, i, 0.2), rolls((20 * math.cos(ang), CHEST + 4, 14), (rnd(i, 192, 1.6, 3.2) * math.cos(ang), 2.4 * math.sin(ang) + 1.0, 0.8), 193 + i, 8, 44, 1.0, 0.07, -0.55, 6), like="Flake%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    return r


# ------------------------------------------------------------------------------------------------ the void
def hole(a, wide, high, turn=0.0, salt=1, stars=1.0, rim=0.13, ragged=0.16, ramp=VOID, heart=None, torn=False):
    """A place torn open: black within, with a slow whirl of dim light in it, and an edge that burns white, pink and violet outward."""
    r = np.hypot(a.X / max(1e-6, wide), a.Y / max(1e-6, high))
    ang = np.arctan2(a.Y / max(1e-6, high), a.X / max(1e-6, wide))
    edge = 1 + ragged * (0.55 * np.sin(5 * ang + salt) + 0.45 * np.sin(9 * ang - 1.7 * salt) * (np.cos(3 * ang + salt) > -0.4))
    if torn:                                                                    # no two of its lobes alike
        edge = 1 + ragged * (0.50 * np.sin(2 * ang + 1.3 * salt) + 0.40 * np.sin(3 * ang - salt) + 0.38 * np.sin(7 * ang + 2.1 * salt) + 0.30 * np.sin(13 * ang + 0.7 * salt))
    q = r / edge                                                                # 0 in the middle, 1 at the edge
    lit = 1 + rim / max(0.2, min(wide, high))
    m = q <= lit
    swirl = 0.5 + 0.5 * np.sin(3 * ang + 7.0 * q - turn)
    inside = q < 1 - 0.55 * rim / max(0.2, min(wide, high))
    a.lay(m, np.clip(1.0 - 3.2 * np.abs(q - 1.0) / max(1e-6, lit - 1) * 0.30, 0.25, 1.0), ramp)
    out_ = m & (q > 1 + 0.45 * (lit - 1))
    a.lay(out_, 0.44, ramp)
    a.lay(inside, 0.02 + 0.30 * np.clip(q, 0, 1) ** 2.4 * (swirl > 0.55) + 0.10 * (q > 0.72), ramp)
    if stars:
        for k in range(int(9 * stars)):
            b, d = rnd(k, salt + 5, 0, TAU) + turn * 0.3, rnd(k, salt + 6, 0.1, 0.75)
            x, y = d * wide * math.cos(b), d * high * math.sin(b)
            if wide > 0.2:
                a.dot(x, y, 1 + (k % 4 == 0), 0.72 if k % 3 else 0.95, ramp)
    a.rim(ramp, 0.0, 2, of=m)
    return m


def drawn_in(a, n, q, salt, far=1.45, near=0.85, ramp=VOID, squash=1.1, wide=0.035, turn=0.0):
    """Streaks of light that run into the hole. q: 0..1, how far they are on their way."""
    for k in range(n):
        ang = TAU * (k + rnd(k, salt, -0.3, 0.3)) / n + turn
        p = (q + rnd(k, salt + 1)) % 1.0
        d0 = near + (far - near) * (1 - p) ** 1.4
        d1 = d0 + 0.30 * (1 - p) + 0.08
        b = ang + 0.35 * (1 - p)
        m = a.stroke(d0 * math.cos(ang), d0 * squash * math.sin(ang), d1 * math.cos(b), d1 * squash * math.sin(b), wide, 0.008)
        m &= ~a.on
        a.lay(m, 0.62 + 0.34 * p, ramp)


def void_tear(foe=True, name="Void_Tear"):
    """The void: he stands before a hole that has been torn open behind him; black splinters hang round it and are pulled in; it folds shut."""
    r = Rig(name, 72, foe=foe, seed=31)
    times = [0, 2, 4, 6, 11, 16, 21, 26, 31, 36, 40, 43, 46, 49]
    #        half width and height of the hole
    life = [(0.05, 0.75), (0.26, 1.12), (0.66, 1.26), (0.98, 1.22), (0.92, 1.12), (0.96, 1.16), (0.93, 1.13), (0.95, 1.15), (0.90, 1.08), (0.76, 0.90), (0.50, 0.58), (0.22, 0.24), (0.0, 0.0), (0.0, 0.0)]
    back = []
    for i, t in enumerate(times):
        a = Art(3.0, 3.1, 40)
        w, h = life[i]
        if w > 0:
            hole(a, w, h, 0.30 * t, 5, 1.0 if 2 <= i <= 9 else 0, 0.14 if i > 1 else 0.10, 0.10 if i < 9 else 0.05)
            if 3 <= i <= 9:
                drawn_in(a, 11, (t - 6) / 16.0, 201, 1.40, 1.06, squash=1.10)
        else:
            k = i - 12
            a.cut_star(0, 0, 4, (1.15, 0.70)[k], (0.13, 0.07)[k], VOID, (1.0, 0.8)[k], 0.8, 0, 2.6, 0, 3, rim=2 - k, low=0.5, heart=0.6)
        back.append(a)
    r.draw(back, times, 53, name="Hole", deep=104, dense=40)
    # before him: a cut in the air from over his head to his feet, that gapes and is behind him the next moment
    ft = [0, 2, 4, 6, 8, 10]
    front = []
    for i, t in enumerate(ft):
        a = Art(1.4, 3.0)
        w = (0.05, 0.13, 0.21, 0.13, 0.06, 0.02)[i]
        h = (0.70, 1.30, 1.42, 1.40, 1.36, 1.28)[i]
        ln = [(x * (0.6 + 0.4 * abs(y) / 1.3), y * h / 1.4) for x, y in ((0.10, 1.40), (-0.06, 1.02), (0.13, 0.74), (-0.12, 0.36), (0.09, 0.05), (-0.13, -0.30), (0.10, -0.62), (-0.04, -1.00), (0.05, -1.40))]
        m, inner = np.zeros_like(a.on), np.zeros_like(a.on)
        for n in range(8):
            (x0, y0), (x1, y1) = ln[n], ln[n + 1]
            w0, w1 = (w * max(0.03, 1 - (abs(y) / h) ** 1.6) for y in (y0, y1))
            m |= a.stroke(x0, y0, x1, y1, w0, w1)
            if i in (2, 3):
                inner |= a.stroke(x0, y0, x1, y1, w0 * 0.52, w1 * 0.52)
        a.lay(m, 0.80 if i in (2, 3) else 0.95, VOID)
        a.lay(inner, 0.02, VOID)
        a.rim(VOID, 0.42, 1, of=m)
        a.rim(VOID, 0.0, 2)
        front.append(a)
    r.draw(front, ft, 12)
    r.breaks = 53
    # the splinters: they jump out, hang, tremble, and go in
    for i in range(13):
        ang = spread(13, i, 221, 0.25)
        R = rnd(i, 222, 62, 88)
        z0 = rnd(i, 223, -46, 16)
        size = ((9, 15, 8), (13, 13, 11), (7, 20, 7), (11, 9, 9))[i % 4]
        q0, ax = rest(225 + i), (rnd(i, 226, -1, 1), 1.0, rnd(i, 227, -1, 1))
        t0, t1 = 2 + i % 4, 22 + int(rnd(i, 228, 0, 14))

        def way(f, ang=ang, R=R, z0=z0, q0=q0, ax=ax, t0=t0, t1=t1, i=i):
            if f < t0:
                return None
            g = f - t0
            if f < t1:                                                          # out with a jerk, then it hangs and turns slowly
                d, k = R * (0.30 + 0.78 * out(g / 5.0, 3)) - 0.10 * g, min(1.0, 0.5 + g / 6.0)
                b = ang + 0.006 * g
            else:                                                               # and in, faster and faster, round and round
                p = min(1.0, (f - t1) / 13.0)
                if p >= 1:
                    return None
                d, k, b = (R - 0.10 * (t1 - t0)) * (1 - p ** 1.7), 1 - 0.75 * p, ang + 0.006 * (t1 - t0) + 1.3 * p ** 1.5
            up = math.sin(b) * d * 1.05
            return np.array((math.cos(b) * d, CHEST - 8 + up * 0.92, z0 - up * 0.45 - 0.6 * (f - t1 if f > t1 else 0))), q_mul(turned(ax, 1.6 * g + (0 if f < t1 else 1.2 * (f - t1) ** 1.4)), q0), k
        r.block("Shard%d" % (i + 1), size, chunk(OBSID, 230 + i % 4, -0.06, 0.05, 0.14, 0.42), way, like="Shard%d" % (i % 4 + 1) if i > 3 else None, glow=True, fine=1.4)
    return r


def cold_hand(foe=True, name="Cold_Hand", ramp=ICE, up=-0.24, breath=ICE, print_=ICE, bony=False):
    """A ghost's hand of ice closes round him: four fingers from its side, a thumb from the other; they grip, crack and fall off in pieces;
    where they held him there is rime."""
    r = Rig(name, 74, foe=foe, seed=37)
    grip, burst, gone = 5, 30, 62
    #          height on the body, how far round, how thick
    fingers = [(34, 0.98, 11), (14, 1.12, 12), (-6, 1.08, 12), (-26, 0.90, 11)]
    for n, (y, reach, thick) in enumerate(fingers + [(4, 0.62, 15)]):
        thumb = n == 4
        side = 1 if thumb else -1                                               # the hand comes from behind the blow (-x)
        for k in range(3):
            long = (30, 26, 19)[k]

            def way(f, y=y, reach=reach, side=side, k=k, n=n, thumb=thumb):
                if f < 1:
                    return None
                p = min(1.0, f / float(grip))
                shut = p ** 1.6 if f <= grip else 1.0 - 0.10 * math.exp(-(f - grip) / 3.0) * math.cos((f - grip) * 1.3)
                shake = 0.0 if f < burst - 8 else 0.9 * math.sin(2.4 * f + n)
                # round an upright body: from beside it, over its front; open, the hand is spread wide
                a0, a1 = (2.75, 1.05) if not thumb else (0.45, 1.75)
                b = a0 + (a1 - a0) * reach * (k + 0.5) / 3.0
                b = b + (1 - shut) * (0.75 if not thumb else -0.6) * (0.4 + 0.5 * k)
                R = 37 + 20 * (1 - shut) + 6 * (k == 0)
                pos = np.array((math.cos(b) * R, BODY[1] + 14 + y * (1 + 0.9 * (1 - shut)) - 3.0 * k, BODY[2] + 6 + math.sin(b) * R + shake))
                along = np.array((-math.sin(b), -0.10, math.cos(b))) * (-1 if not thumb else 1)
                return pos, upon(along), min(1.0, 0.5 + f / 6.0)
            q1 = way(burst)
            v = np.array((q1[0][0] * 0.045, rnd(5 * n + k, 241, 0.8, 2.6), 1.2 + rnd(5 * n + k, 242, 0, 1.6)))
            fall = thrown(q1[0], v, 243 + 5 * n + k, burst + k, 30, (5, 13), (1.0, 1.0, 1), 12, turn0=q1[1], half=6)
            r.block("Finger%d_%d" % (n + 1, k + 1), (thick - 2 * k, long, thick - 1 - 2 * k), (chunk(ramp, 250 + n % 2, up + 0.04 * k, 0.06, 0.05, 0.22, cut=2) if bony else gem(ramp, 250 + 3 * n + k, up + 0.06 * k, 0.10)), lambda f, way=way, fall=fall, k=k: way(f) if f < burst + k else fall(f), glow=True, fine=1.3)
        # a nail of clear ice at each tip
        def nail(f, n=n, thumb=thumb, y=y, reach=reach):
            if f < 1 or f >= burst:
                return None
            p = min(1.0, f / float(grip))
            shut = p ** 1.6 if f <= grip else 1.0
            a0, a1 = (2.75, 1.05) if not thumb else (0.45, 1.75)
            b = a0 + (a1 - a0) * reach * 1.10 + (1 - shut) * (0.75 if not thumb else -0.6) * 1.6
            R = 36 + 20 * (1 - shut)
            along = np.array((-math.sin(b), -0.10, math.cos(b))) * (-1 if not thumb else 1)
            return np.array((math.cos(b) * R, BODY[1] + 13 + y * (1 + 0.9 * (1 - shut)) - 9.0, BODY[2] + 7 + math.sin(b) * R)), q_mul(upon(along), CORNER), min(1.0, 0.5 + f / 6.0)
        r.block("Nail%d" % (n + 1), (8, 8, 8), (chunk(ramp, 270, up + 0.10) if bony else gem(ramp, 270 + n, up + 0.28)), nail, like="Nail1" if n else None, glow=True)
    times = [0, 2, 4, 6, 8, 11, 15, 20, 26, 30, 32, 35, 40, 47, 55]
    pics = []
    for i, t in enumerate(times):
        a = Art(2.6, 2.5)
        if 9 <= i <= 11:                                                        # it cracks: lines of white over the fingers
            for k in range(7):
                ang = TAU * k / 7 + 0.4
                ln = zigzag(0.08 * math.cos(ang), 0.08 * math.sin(ang), (0.55 + 0.12 * (i - 9)) * math.cos(ang), 0.50 * math.sin(ang), 4, 0.07, 283 + k)
                a.line(ln, 0.035, 0.012, 1.0, print_, rim=1)
        if t >= 32:                                                             # the print it leaves: four bars and a thumb
            q = (t - 32) / 28.0
            for y, x0, x1 in ((0.32, -0.30, 0.30), (0.12, -0.34, 0.34), (-0.08, -0.34, 0.32), (-0.27, -0.30, 0.24)):
                m = a.stroke(x0, y, x1, y - 0.10, 0.060 * (1 - 0.5 * q), 0.035 * (1 - 0.5 * q))
                m &= D._hash(a.px // 2, a.py // 2, 283) > 0.9 * max(0.0, q - 0.35)
                a.lay(m, 0.86 - 0.5 * q, print_)
                a.rim(print_, 0.05, 1, of=m)
        pics.append(a)
    r.draw(pics, times, 62)
    dust(r, ((90, 3.4, 0.85, 1), (-20, 3.6, 0.80, 1), (200, 3.6, 0.80, 1)), (0, CHEST - 8, 10), 288, ramp=breath, t0=4, life=(34, 44), rise=0.16, balls=3)
    for i in range(7):
        ang = spread(7, i, 285)
        r.block("Flake%d" % (i + 1), (6, 6, 2), gem(print_, i, 0.2), rolls((22 * math.cos(ang), CHEST, 14), (rnd(i, 286, 1.4, 3.0) * math.cos(ang), 2.0 * math.sin(ang) + 0.8, 0.8), 287 + i, 5 + (25 if i % 2 else 0), 38, 1.0, 0.07, -0.55, 6), like="Flake%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    return r


# ------------------------------------------------------------------------------------------------ long things that strike
def lash(name, ramp, mark, seed, foe=True, bits=None, knobs=None, bit_shape=((5, 12, 4), (7, 7, 5), (4, 9, 4)), thick=0.21, glow_bits=False, wet=False, bark=False, up=0.0, line=None, heads=None):
    """A long thing cracks across him: it comes over in a bow, its tip snaps, and it is drawn back the way it came; a welt stays. line: another way for
    it to lie, heads: how much of it is there, drawing by drawing."""
    r = Rig(name, 62, foe=foe, seed=seed)
    times = [0, 2, 4, 6, 8, 10, 13, 16, 20, 25, 31, 38, 46]
    pics = []

    def at(p):                                                                  # its line, from behind the blow (0) to its tip (1)
        if line:
            return line(p)
        x = -1.42 + 2.55 * p
        y = 0.78 - 1.30 * p + 0.42 * math.sin(p * math.pi) + 0.10 * math.sin(p * TAU * 1.25)
        return x, y
    for i, t in enumerate(times):
        a = Art(3.0, 2.6)
        # how much of it is there: it is thrown forward in three drawings, stands, then goes back
        head = (heads or [0.42, 0.86, 1.0, 1.0, 1.0, 1.0, 0.92, 0.72, 0.45, 0.16, 0, 0, 0])[i]
        tail = [0.0] * 13
        q = min(1.0, max(0.0, (t - 4) / 46.0))
        if i >= 2:                                                              # the welt under it
            m = np.zeros_like(a.on)
            for k in range(15):
                p0, p1 = 0.36 + 0.46 * k / 15, 0.36 + 0.46 * (k + 1) / 15
                if q > 0.6 and D._hash(k, 5, seed) < (q - 0.6) / 0.4:
                    continue
                w = 0.058 * (1 - 0.5 * q) * math.sin(math.pi * (k + 0.5) / 15) ** 0.5
                m |= a.stroke(*at(p0), *at(p1), w)
            a.lay(m, max(0.10, 0.96 - 0.86 * q), mark)
            a.rim(mark, 0.0, 1, of=m)
        if head > 0:
            n = 26
            body, tone = np.zeros_like(a.on), np.zeros_like(a.X)
            wave = 0.07 * math.exp(-max(0, t - 4) / 7.0)
            for k in range(n):
                p0, p1 = head * k / n, head * (k + 1) / n
                (x0, y0), (x1, y1) = at(p0), at(p1)
                y0, y1 = y0 + wave * math.sin(9 * p0 + 1.3 * t), y1 + wave * math.sin(9 * p1 + 1.3 * t)
                w0, w1 = thick * (1 - p0) ** 0.62 + 0.035, thick * (1 - p1) ** 0.62 + 0.035
                m = a.stroke(x0, y0, x1, y1, w0, w1)
                dx, dy = x1 - x0, y1 - y0
                L = math.hypot(dx, dy) or 1e-9
                v = (-(a.X - x0) * dy + (a.Y - y0) * dx) / L / max(w0, 1e-6)      # -1 below it, 1 above
                rings = 0.10 if k % 2 else -0.04
                if bark:                                                        # it runs along, not round
                    rings = 0.13 * np.sign(np.sin(8.5 * v + 2.2 * math.sin(0.55 * k) + 1.1)) - 0.10 * (D._hash(np.floor(v * 3), k // 2, seed) > 0.82)
                tone = np.where(m, 0.44 + up + 0.30 * v + rings + 0.22 * ((v > 0.35) & (v < 0.62)) * (1 if wet else 0.4), tone)
                body |= m
            a.lay(body, tone, ramp)
            if knobs:
                knobs(a, at, head, wave, t)
            a.rim(ramp, 0.0, 2, of=body)
        if 1 <= i <= 4:                                                         # the crack at its tip
            x, y = at(0.62)
            far, near, bend, heart = [(0.92, 0.34, 1.7, 0.45), (1.02, 0.22, 2.6, 0.35), (0.95, 0.12, 3.6, 0.25), (0.70, 0.05, 4.0, 0.1)][i - 1]
            b = Art(3.0, 2.6)
            b.cut_star(x, y, 8, far, near, mark, 0.96, 0.95, 0.3, bend, 0.35, seed + 9, rim=2, low=0.36, heart=heart)
            a.rgb[b.on], a.on = b.rgb[b.on], a.on | b.on
        pics.append(a)
    r.draw(pics, times, 54)
    for i in range(10):
        ang = spread(10, i, seed + 11)
        v = rnd(i, seed + 12, 1.8, 3.8)
        r.block("Bit%d" % (i + 1), bit_shape[i % 3], (ember if glow_bits else chunk)(ramp if bits is None else bits, i % 3), thrown((8, CHEST - 2, 12), (v * math.cos(ang) + 0.6, rnd(i, seed + 13, 1.0, 3.6), v * math.sin(ang) * 0.5 + 0.8), seed + 14 + i, 3 + i % 2, 36, (8, 18), (0.6, 1.0, 2), 10),
                like="Bit%d" % (i % 3 + 1) if i > 2 else None, glow=glow_bits)
    return r


def suckers(a, at, head, wave, t):
    for k in range(9):
        p = 0.06 + 0.10 * k
        if p < head - 0.05:
            x, y = at(p)
            y += wave * math.sin(9 * p + 1.3 * t) - 0.085 * (1 - p) ** 0.6
            s = 0.055 * (1 - p) ** 0.5 + 0.014
            a.lay(a.disc(x, y, s), 0.80, VOID)
            a.lay(a.disc(x, y, s * 0.45), 0.10, VOID)


def thorned(a, at, head, wave, t):
    for k in range(8):
        p = 0.07 + 0.108 * k
        if p < head - 0.06:
            x, y = at(p)
            y += wave * math.sin(9 * p + 1.3 * t)
            side = 1 if k % 2 else -1
            w = 0.21 * (1 - p) ** 0.62 + 0.03
            m = a.stroke(x, y + side * w * 0.6, x - 0.09, y + side * (w + 0.20), 0.055, 0.006)
            a.lay(m, 0.80, WOOD)
            a.rim(WOOD, 0.0, 1, of=m)
            if k % 2:
                for n, turn in enumerate((0.9, 0.2)):
                    z, _u, v = a.spindle(x + 0.10 + 0.05 * n, y - side * (w + 0.13 + 0.03 * n), -side * turn, 0.21, 0.085, 0.75)
                    a.lay(z > 0, 0.58 + 0.16 * np.sign(v) + 0.2 * (np.abs(v) < a.one), LEAF)
                    a.rim(LEAF, 0.0, 1, of=z > 0)


def tongue_line(p):
    """The end of the Toad's tongue: it comes level, where the tongue itself is drawn (a line between the two bodies, rpg/tricks.json shoots), dips and
    curls up round him."""
    if p < 0.56:
        return -1.08 + 2.30 * p, 0.03 - 0.17 * math.sin(p / 0.56 * math.pi) - 0.05 * p
    q = (p - 0.56) / 0.44
    a, r = math.radians(-118 + 318 * q), 0.40 * (1 - 0.52 * q)
    return 0.40 + r * math.cos(a), 0.36 + r * math.sin(a)


def ram(foe=True, name="Ram", dusts=SMOKE, star_ramp=GOLD, n_stars=5):
    """A head, a horn, a whole beast runs into him: a wedge of light that drives through, dust flung to both sides of its way, and stars."""
    r = Rig(name, 68, foe=foe, seed=41)
    times = [0, 2, 4, 6, 8, 11, 14, 18, 23, 29, 36]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.2, 2.6)
        for k in range(3):                                                      # three wedges, one behind another, that open and run on
            f = t - 3 * k
            if f < 0 or f > 22:
                continue
            p = f / 22.0
            nose = 0.10 + 0.72 * out(p, 2.0) - 0.30 * k
            L, open_ = 1.15 * (1 - 0.35 * p), 0.52 + 0.30 * p
            for s in (-1, 1):
                x1, y1 = nose - L * math.cos(open_), s * L * math.sin(open_)
                m = a.stroke(nose, 0, x1, y1, 0.165 * (1 - 0.8 * p) * (1 - 0.22 * k), 0.014)
                if p > 0.45:
                    u = np.hypot(a.X - nose, a.Y)
                    m &= D._hash(np.floor(u / 0.13), k + s, 291) > (p - 0.45) / 0.55
                ridge = a.stroke(nose - 0.03, 0, x1, y1, 0.052 * (1 - 0.8 * p), 0.006)
                a.lay(m, 0.62 - 0.26 * p - 0.08 * k + 0.14 * s, star_ramp)
                a.lay(m & ridge, 1.0 - 0.3 * p, star_ramp)
                a.rim(star_ramp, 0.0, 2 if p < 0.4 else 1, of=m)
        pics.append(a)
    r.draw(pics, times, 44)
    dust(r, ((58, 7.4, 1.35, 2), (-52, 7.0, 1.25, 2), (12, 6.4, 0.9, 1), (165, 4.4, 0.8, 0)), (0, CHEST - 12, 6), 295, ramp=dusts, hot=star_ramp)
    stars(r, n_stars, 301)
    return r


def star_pic(ramp=LIGHT, size=0.42):
    a = Art(size * 1.35, size * 1.35)
    a.cut_star(0, -0.01, 5, size * 0.62, size * 0.30, ramp, 0.74, 1.0, math.pi / 2, 1.0, 0, 0, rim=2, low=0.44, face=0.13, heart=0.26, rim_ramp=HOT)
    return a


def stars(r, n, seed, ramp=LIGHT, at=(0, CHEST + 6, 16), t0=5, life=46, speed=(5.6, 8.0), size=0.40, spin=(3, 7)):
    """Five-pointed stars that pop out of a hard knock, hang a moment and fall."""
    pic = star_pic(ramp, size)
    for i in range(n):
        ang = 0.10 + (math.pi - 0.2) * (i + 0.5) / n + rnd(i, seed, -0.12, 0.12)
        v = rnd(i, seed + 1, *speed)
        t = t0 + i % 3
        turn = rnd(i, seed + 2, *spin) * (1 if i % 2 else -1)

        def way(f, ang=ang, v=v, t=t, turn=turn, i=i):
            g = f - t
            if g < 0 or g > life:
                return None
            far = (1 - 0.86 ** g) / 0.14
            k = min(1.0, 0.3 + g / 5.0) * (1 - ease(life - 10, life, g)) * (0.78, 1.0, 0.88)[i % 3]
            return (at[0] + v * math.cos(ang) * far, at[1] + v * math.sin(ang) * far - 0.012 * g * g, at[2] + rnd(i, seed + 3, -6, 10)), turn * (1 - 0.95 ** g) / 0.05, max(0.05, k)
        r.sprite("Star%d" % (i + 1), [pic], way, lambda f: 0, like="Star1" if i else None, glow=True)


def iron(foe=False, name="Iron_Blow", ramp=STEEL, spark=HOT, chip=IRON):
    """Iron on something hard: a white cross of light that rings, rings that run out one after another, a shower of sparks and iron chips."""
    r = Rig(name, 66, foe=foe, seed=43)
    times = [0, 2, 4, 6, 8, 10, 13, 16, 20, 25, 31, 38]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.2, 3.2)
        for k, late in enumerate((3, 9, 15)):                                   # it rings three times
            f = t - late
            if 0 <= f <= 20:
                p = f / 20.0
                ang = np.abs(np.abs(a.polar()[1]) - math.pi / 2)                 # 0 straight up and down, a quarter turn at the sides
                R = 0.46 + 0.86 * out(p, 2.0)
                m = a.ring(0, 0, R, 0.13 * (1 - 0.70 * p) * (1 - 0.2 * k) * np.clip((ang - 0.62 - 0.35 * p) / 0.55, 0, 1) ** 0.7) & (ang > 0.62 + 0.35 * p)
                a.under(m, 0.95 - 0.50 * p, ramp)
                a.rim(ramp, 0.05, 1, of=m & a.on)
        beam = [0.75, 1.42, 1.50, 1.42, 1.26, 1.06, 0.84, 0.60, 0.36, 0, 0, 0][i]    # the cross: long, thin, trembling
        if beam:
            wide = [0.10, 0.20, 0.17, 0.14, 0.12, 0.10, 0.08, 0.06, 0.04, 0, 0, 0][i]
            tilt = math.radians(9 * (1 if i % 2 else -1) * math.exp(-i / 4.0))
            m = np.zeros_like(a.on)
            for b, share in ((0, 1.0), (math.pi / 2, 0.92)):
                z, _u, v = a.spindle(0, 0, b + tilt, beam * share, wide, 1.5)
                a.lay(z > 0, np.where(v > 0, 1.0, 0.60), ramp)
                m |= z > 0
            c = a.disc(0, 0, [0.30, 0.34, 0.28, 0.22, 0.17, 0.13, 0.10, 0.07, 0.04][i])
            a.lay(c, 1.0, ramp)
            a.rim(ramp, 0.0, 2 if i < 6 else 1, of=m | c)
        pics.append(a)
    r.draw(pics, times, 46)
    for i in range(16):                                                         # the shower: streaks that turn with their fall
        ang = -0.5 + (math.pi + 1.0) * (i + rnd(i, 311, -0.4, 0.4)) / 15
        v = rnd(i, 312, 3.4, 6.2)
        vx, vy, vz = v * math.cos(ang) + 0.7, v * math.sin(ang) * 0.80 + 0.8, rnd(i, 313, -0.6, 2.2)
        life, t0 = 22 + int(rnd(i, 314, 0, 16)), 2 + i % 3

        def way(f, vx=vx, vy=vy, vz=vz, life=life, t0=t0):
            g = f - t0
            if g < 0 or g > life:
                return None
            drag = 0.93 ** g
            far = (1 - 0.93 ** g) / 0.07
            x, y = vx * far, vy * far - 0.13 * g * g
            sx, sy = vx * drag, vy * drag - 0.26 * g
            k = 1 - ease(life - 9, life, g)
            fast = min(1.6, 0.35 + math.hypot(sx, sy) / 3.6)
            return np.array((x, CHEST + y, 14 + vz * far * 0.5)), upon((sx, sy, vz * 0.4)), (max(0.05, k), max(0.05, k * fast), max(0.05, k))
        r.block("Spark%d" % (i + 1), (4, 16, 4), ember(spark, i % 2, 0.74, 0.30), way, like="Spark%d" % (i % 2 + 1) if i > 1 else None, glow=True, fine=1.5)
    chips(r, 5, (0, CHEST - 4, 10), 315, chip, sizes=((9, 7, 3), (12, 9, 3), (6, 6, 3)), life=40)
    return r


def pick(foe=True):
    """A point goes in: one needle of light along the pick's way, a hard small star, a web of cracks, and stone that jumps back out."""
    r = Rig("Pick_Point", 62, foe=foe, seed=47)
    times = [0, 2, 4, 6, 8, 11, 14, 18, 23, 29, 36, 44]
    ang0 = math.radians(140)                                                    # it came from behind and above
    pics = []
    for i, t in enumerate(times):
        a = Art(2.9, 2.7)
        q = min(1.0, max(0.0, (t - 2) / 46.0))
        if i >= 1:                                                              # cracks round the hole
            for k in range(5):
                if t > 36:
                    break
                ang = TAU * (k + rnd(k, 321, -0.25, 0.25)) / 5 + 0.2
                far = rnd(k, 322, 0.36, 0.62) * min(1.0, 0.5 + t / 8.0) * (1 - 0.75 * max(0, q - 0.4) / 0.6)
                a.line(zigzag(0.05 * math.cos(ang), 0.05 * math.sin(ang), far * math.cos(ang), far * math.sin(ang), 4, 0.045, 323 + k), 0.040 * (1 - 0.5 * q), 0.010, max(0.08, 0.92 - 0.86 * q), ROCK if q > 0.55 else GOLD, rim=1, rim_ramp=ROCK)
        L = [1.62, 1.66, 1.50, 1.16, 0.76, 0.36, 0, 0, 0, 0, 0, 0][i]
        if L:                                                                   # the spike: a cut shaft of light, thickest where it goes in
            ux, uy = math.cos(ang0), math.sin(ang0)
            u, v = a.X * ux + a.Y * uy, -a.X * uy + a.Y * ux                     # u back along its way, v across
            w = [0.09, 0.19, 0.17, 0.12, 0.08, 0.04][i]
            through = [0.0, 0.34, 0.62, 0.70, 0.52, 0.30][i]
            half = np.where(u > 0, w * np.clip(1 - u / L, 0, 1) ** 0.8, w * np.clip(1 + u / max(1e-6, through), 0, 1) ** 1.3)
            m = (np.abs(v) <= half) & (u < L) & (u > -through)
            a.lay(m, np.where(v > 0, 0.96, 0.62), STEEL if i < 1 else GOLD)
            a.lay(m & (np.abs(v) < half * 0.30), 1.0, STEEL)
            a.rim(GOLD if i else STEEL, 0.0, 2, of=m)
        if 1 <= i <= 4:                                                         # a hard ring round the hole, seen aslant
            p = (i - 1) / 3.0
            c, s_ = math.cos(ang0), math.sin(ang0)
            u, v = (a.X * c + a.Y * s_) / 0.42, -a.X * s_ + a.Y * c
            d = np.hypot(u, v)
            R = 0.26 + 0.36 * out(p, 2)
            m = (d <= R) & (d > R - 0.085 * (1 - 0.7 * p)) & ~a.on
            a.lay(m, 0.95 - 0.35 * p, GOLD)
            a.rim(GOLD, 0.0, 1, of=m)
        pics.append(a)
    r.draw(pics, times, 54)
    back = ang0                                                                 # the stone comes out the way the point went in
    for i in range(10):
        ang = back + rnd(i, 331, -0.95, 0.95)
        v = rnd(i, 332, 2.6, 5.4)
        size = (13, 9, 7)[i % 3]
        r.block("Chip%d" % (i + 1), (size, size - 2, size - 3), chunk(ROCK, i % 4, -0.05), thrown((-4, CHEST + 4, 12), (v * math.cos(ang), v * math.sin(ang) * 0.9 + 0.6, rnd(i, 333, 0.2, 2.0)), 334 + i, 2 + i % 3, 40, (8, 20), (0.6, 1.0, 2), 12, half=size * 0.6),
                like=None if i < 3 else "Chip%d" % (i % 3 + 1))
    dust(r, ((140, 5.6, 1.0, 2), (40, 3.6, 0.7, 0)), (-6, CHEST - 2, 6), 341, hot=GOLD, t0=2)
    return r


# ------------------------------------------------------------------------------------------------ the ways of the lands' creatures
def web(foe=True):
    """A web is thrown over him: threads shoot out from the hit, a net slaps on, draws tight and gives; knots of silk hold it."""
    r = Rig("Web_Snare", 76, foe=foe, seed=61)
    times = [0, 2, 4, 6, 9, 13, 18, 24, 30, 36, 42, 50, 58]
    spokes = [(TAU * (k + rnd(k, 401, -0.22, 0.22)) / 11, rnd(k, 402, 0.86, 1.12)) for k in range(11)]
    pics = []
    for i, t in enumerate(times):
        a = Art(2.9, 2.8)
        grow = [0.34, 0.90, 1.24, 1.16, 0.98, 1.0, 0.99, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0][i]
        q = max(0.0, (t - 34) / 30.0)                                            # it lets go: thread by thread
        nodes = []
        for k, (ang, far) in enumerate(spokes):
            nodes.append([(d * far * grow * math.cos(ang + 0.05 * math.sin(3 * k + d * 5)), d * far * grow * math.sin(ang + 0.05 * math.sin(3 * k + d * 5)) - 0.10 * q * d) for d in (0.0, 0.24, 0.46, 0.68, 0.88, 1.0)])
        m = np.zeros_like(a.on)
        for k, pts in enumerate(nodes):
            last = pts if q <= 0.25 + 0.7 * rnd(k, 403) else pts[:max(2, int(6 * (1 - q)))]
            for j in range(len(last) - 1):
                m |= a.stroke(*last[j], *last[j + 1], (0.060 if i < 3 else 0.040) - 0.005 * j, 0.034 - 0.004 * j)
        for ring_ in range(1, 5):                                               # the threads across, hanging in toward the middle
            for k in range(11):
                if i < 2 or q > 0.15 + 0.75 * rnd(17 * ring_ + k, 404):
                    continue
                (x0, y0), (x1, y1) = nodes[k][ring_], nodes[(k + 1) % 11][ring_]
                mx, my = (x0 + x1) / 2 * 0.86, (y0 + y1) / 2 * 0.86
                m |= a.stroke(x0, y0, mx, my, 0.028, 0.025) | a.stroke(mx, my, x1, y1, 0.025, 0.028)
        d = np.hypot(a.X, a.Y)
        a.lay(m, 0.88 - 0.20 * q - 0.22 * np.clip(d - 0.5, 0, 1) + 0.14 * (D._hash(a.px // 3, a.py // 3, 405) - 0.5), SILK)
        a.rim(SILK, 0.0, 2 if i < 4 else 1, of=m)
        pics.append(a)
    r.draw(pics, times, 66)
    for i, (x, y, z) in enumerate(((-0.36, 0.34, 15), (0.40, 0.10, 13), (-0.08, -0.36, 14), (0.24, 0.52, 11), (-0.52, -0.12, 11))):
        up, back = lean(y * PX)
        at = np.array((x * PX, CHEST + up, FRONT + 5 + back))
        fall = thrown(at, (0.3 * (-1) ** i, 0.6, 0.6), 410 + i, 44 + 3 * i, 26, (2, 6), (1, 1, 1), 10)

        def way(f, i=i, at=at, fall=fall):
            if f < 4 + i:
                return None
            if f >= 44 + 3 * i:
                return fall(f)
            return at, q_mul(q_axis("x", -30), q_axis("z", 25 * i)), min(1.25, 0.4 + 0.28 * (f - 3 - i)) if f < 8 + i else 1.0 + 0.04 * math.sin(f * 0.5 + i)
        r.block("Knot%d" % (i + 1), (z, z, z - 4), puff(SILK, 420 + i, 3, -0.06), way)
    return r


def thorn_rake(foe=True):
    """Three thorned vines are dragged across him; they tear on, leave red scratches, and leaves and thorns fly."""
    r = Rig("Thorn_Rake", 64, foe=foe, seed=67)
    times = [0, 2, 4, 6, 8, 11, 14, 18, 23, 29, 36, 44]
    pics = [Art(2.9, 2.6) for _ in times]
    gashes(pics, times, FLESH, ((-0.40, 0.90), (0.0, 1.0), (0.40, 0.88)), 2, -0.62, 0.92, 0.075, 0.12, 48.0, None, 2)
    c, sn = math.cos(-0.62), math.sin(-0.62)
    for i, t in enumerate(times):
        a = pics[i]
        for k, (x, share) in enumerate(((-0.42, 0.95), (0.0, 1.05), (0.42, 0.92))):
            f = t - 2 * k
            if f < 0 or f > 16:
                continue
            p1, p0 = min(1.30, 0.40 + f / 6.0), max(0.0, (f - 5) / 9.0)          # its head runs on, its end follows
            L = 1.05 * share
            pts = []
            for n in range(17):
                p = p0 + (p1 - p0) * n / 16
                v = L - 2 * L * p
                u = x + 0.12 * (1 - (2 * p - 1) ** 2) + 0.06 * math.sin(p * 13 + 2 * k)
                pts.append((u * c - v * sn, u * sn + v * c))
            m = np.zeros_like(a.on)
            for n in range(16):
                w = 0.100 * math.sin(math.pi * min(1.0, 0.18 + 0.82 * (n / 16.0))) ** 0.6 + 0.012
                m |= a.stroke(*pts[n], *pts[n + 1], w)
            light = np.roll(np.roll(m, 3, 0), -2, 1) & m
            a.lay(m, 0.34 + 0.06 * (noise(a.px, a.py, 3.5, 439) - 0.5), LEAF)
            a.lay(m & ~light, 0.56, LEAF)
            a.lay(m & ~(np.roll(np.roll(m, -3, 0), 3, 1)), 0.17, LEAF)
            for n in range(1, 16, 2):
                (x0, y0), (x1, y1) = pts[n], pts[n + 1]
                d = math.hypot(x1 - x0, y1 - y0) or 1e-9
                side = 1 if n % 4 == 1 else -1
                nx, ny = -(y1 - y0) / d * side, (x1 - x0) / d * side
                z = a.stroke(x0, y0, x0 + 0.27 * nx - 0.09 * (x1 - x0) / d, y0 + 0.27 * ny - 0.09 * (y1 - y0) / d, 0.062, 0.004) & ~m
                a.lay(z, 0.60 + 0.12 * side, BONE)
                m |= z
            a.rim(LEAF, 0.0, 2, of=m)
    r.draw(pics, times, 56)
    for i in range(12):
        ang = -2.7 + 2.4 * (i + rnd(i, 431, -0.3, 0.3)) / 11
        v = rnd(i, 432, 2.0, 4.2)
        leaf = i % 3 != 2
        first = next(j for j in range(i + 1) if (j % 3 != 2) == leaf)
        r.block("Bit%d" % (i + 1), (9, 13, 2) if leaf else (4, 10, 4), chunk(LEAF, 1, -0.08) if leaf else chunk(FLESH, 3, -0.10),
                thrown((0, CHEST, 12), (v * math.cos(ang), v * math.sin(ang) * 0.3 + rnd(i, 433, 1.4, 3.6), rnd(i, 434, 0, 2.0)), 435 + i, 3 + i % 5, 42 if leaf else 32, (6, 14), (0.7, 1.0, 2), 10, 0.05 if leaf else 0.0, 0.20 if leaf else G),
                like=None if first == i else "Bit%d" % (first + 1))
    return r


def bubble(ramp, seed=1, up=0.0):
    """A drop's or a bubble's block: its corners gone, a hard light at the upper left, deep below; a large one is hollow, bright round its edge."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        u, v = (j + 0.5) / w * 2 - 1, (i + 0.5) / h * 2 - 1
        big = min(w, h) >= 14
        t = {"top": 0.66, "front": 0.52, "left": 0.58, "right": 0.38, "back": 0.36, "bottom": 0.26}[side] + up - 0.16 * v - 0.08 * u
        if big:
            d = np.hypot(u, v) * 0.6 + np.maximum(np.abs(u), np.abs(v)) * 0.4
            t = t - 0.20 + 0.42 * np.clip((d - 0.52) / 0.40, 0, 1) ** 1.5 + 0.14 * np.clip((u + v - 0.3) / 0.8, 0, 1) * (d < 0.8)
            t = np.where((np.hypot((u + 0.38) * 1.0, (v + 0.42) * 1.5) < 0.24), 0.97, t)
        else:
            t = np.where((u + 0.35) ** 2 + (v + 0.40) ** 2 < 0.10, 0.95, t)
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(shade(ramp, np.clip(t, 0.03, 1), 10))
        img[..., 3] = 255
        return corners(img, max(2, min(w, h) // 5) if min(w, h) > 6 else 1)
    return paint


def drops(r, n, at, seed, ramp, t0=4, sizes=(9, 7, 6), speed=(2.0, 4.0), up=(1.6, 4.4), life=40, name="Drop", ahead=0.4, floor=FLOOR):
    """Wet drops: round, with a light on them."""
    for i in range(n):
        ang = spread(n, i, seed)
        v, z = rnd(i, seed + 1, *speed), sizes[i % len(sizes)]
        r.block("%s%d" % (name, i + 1), (z, z, z), bubble(ramp, i % len(sizes)), thrown(at, (v * math.cos(ang) + ahead, rnd(i, seed + 2, *up), v * math.sin(ang) * 0.55 + 0.9), seed + 3 + i, t0 + i % 3, life, (3, 9), (0.5, 1.0, 3), 10, half=z * 0.5, floor=floor),
                like="%s%d" % (name, i % len(sizes) + 1) if i >= len(sizes) else None, glow=True)


def splash(a, q, ramp, salt, big=1.0, n=9, at=(0.0, 0.0), arc=(0.0, TAU)):
    """A pop of something wet: fingers of it, none as long as the next, that run out, bend down and come apart into drops. q: 0..1. arc: from and to
    which way it is thrown."""
    x0, y0 = at
    r, ang = a.polar(x0, y0)
    core = 0.46 * big * (0.55 + 0.45 * out(q * 3, 2)) * (1 - 0.80 * max(0.0, q - 0.22) / 0.78)
    m = np.zeros_like(a.on)
    if core > 0.05:
        m |= r <= core * (1 + 0.16 * np.sin(5 * ang + salt) + 0.10 * np.sin(8 * ang - 2.0 * salt))
    for k in range(n):
        b = arc[0] + (arc[1] - arc[0]) * (k + 0.5 + rnd(k, salt, -0.42, 0.42)) / n
        far = big * (0.50 + 0.72 * rnd(k, salt + 1) ** 0.8) * out(0.25 + q, 2.2)
        fall = 0.75 * big * q * q * (0.6 + 0.8 * rnd(k, salt + 4))
        foot, z = big * rnd(k, salt + 2, 0.095, 0.190) * (1 - 0.75 * q), big * rnd(k, salt + 3, 0.050, 0.105) * (1 - 0.55 * q)
        x, y = x0 + far * math.cos(b), y0 + far * math.sin(b) - fall
        if q < 0.60:                                                            # the finger: thick where it leaves, thin at its end, bent by its own weight
            hx, hy = x0 + 0.55 * far * math.cos(b), y0 + 0.55 * far * math.sin(b) - 0.10 * fall
            m |= a.stroke(x0 + core * 0.6 * math.cos(b), y0 + core * 0.6 * math.sin(b), hx, hy, foot, foot * 0.62)
            m |= a.stroke(hx, hy, x, y, foot * 0.62, 0.016)
        if q > 0.10 or k % 3 == 0:                                              # and the drops it lets go of: round ahead, thin behind
            d = (0.10 + 0.34 * q) * big
            m |= a.stroke(x + d * math.cos(b), y + d * math.sin(b) - 0.4 * d * q, x + (d + 1.5 * z) * math.cos(b), y + (d + 1.5 * z) * math.sin(b) - 0.6 * d * q, z * 0.35, z)
    if q > 0.35:                                                                # it opens in the middle
        m &= r > core * (0.2 + 0.9 * (q - 0.35) / 0.65) * 1.3
    near = ndimage.distance_transform_edt(m) * a.one
    a.lay(m, np.clip(0.34 + 2.4 * near, 0.34, 0.74) - 0.22 * q + 0.10 * (a.Y - y0) - 0.06 * (a.X - x0), ramp)
    inner = ndimage.distance_transform_edt(m) > 3
    a.lay(inner & ~np.roll(np.roll(inner, 2, 0), 2, 1), 0.94 - 0.2 * q, ramp)
    a.rim(ramp, 0.0, 2 if q < 0.6 else 1, of=m)


def venom_bite(foe=True):
    """Two long fangs come down on him and are drawn out again; a sour green pops round them, drops fly, and the two holes go on dripping."""
    r = Rig("Venom_Bite", 70, foe=foe, seed=71)
    fang = Art(0.50, 1.35, middle=(0.5, 0.88))
    p = -fang.Y / 1.12
    cx = 0.12 * np.clip(p, 0, 1) ** 2 - 0.04
    w = 0.17 * np.clip(1 - np.clip(p, 0, 1) ** 1.5, 0, 1)
    u = (fang.X - cx) / np.maximum(w, 0.012)
    m = (p >= -0.08) & (p <= 1) & (np.abs(u) <= 1)
    fang.lay(m, 0.78 - 0.34 * (u > 0.2) + 0.16 * (np.abs(u + 0.5) < 0.16), BONE)
    fang.lay(m & (p > 0.60), 0.62 - 0.22 * (u > 0.2) + 0.25 * (np.abs(u + 0.5) < 0.2), MOSS)
    cap = (np.abs(fang.X + 0.02) < 0.20) & (p > -0.10) & (p < 0.06 + 0.04 * np.cos(fang.X * 30))
    fang.lay(cap, 0.36 - 0.3 * fang.X, OBSID)
    fang.rim(BONE, 0.0, 2, of=m | cap)
    for k, n in ((-1, 1), (1, 2)):
        def way(f, k=k):
            if f > 20:
                return None
            y = 0.95 * (1 - (min(f, 4) / 4.0) ** 1.7) if f <= 4 else -0.03 if f < 12 else 1.15 * ease(12, 20, f)
            up, back = lean((0.62 + y) * PX)
            big = min(1.0, 0.8 + 0.06 * f) * (1 - 0.6 * ease(15, 20, f))
            return (k * 0.31 * PX, CHEST + up, FRONT + 8 + back), q_mul(q_axis("x", -TILT), q_axis("z", k * (10 - 6 * min(f, 4) / 4.0))), (big, big, 1.0)
        r.card("Fang%d" % n, fang, way)
    times = [0, 2, 4, 6, 8, 10, 13, 16, 20, 25, 31, 38, 46]
    pics = []
    for i, t in enumerate(times):
        a = Art(2.7, 2.5)
        if 4 <= t < 30:
            splash(a, (t - 4) / 26.0, MOSS, 441, 1.02, 10, (0, -0.16))
        if t >= 6:                                                              # the two holes, and what runs from them
            q = (t - 6) / 52.0
            for k in (-1, 1):
                x, run = k * 0.31, 0.46 * min(1.0, (t - 6) / 30.0)
                m = a.stroke(x, -0.18, x + 0.02 * k, -0.18 - run, 0.050 * (1 - 0.4 * q), 0.024) | a.disc(x + 0.02 * k, -0.18 - run, 0.058 * (1 - 0.4 * q))
                a.lay(m, 0.66 - 0.25 * q, MOSS)
                z = a.spindle(x, -0.15, math.pi / 2, 0.15 * (1 - 0.4 * q), 0.080 * (1 - 0.4 * q), 0.6)[0] > 0
                a.lay(z, 0.86 - 0.35 * q, MOSS)
                a.lay(np.roll(m, -1, 1) & m & (np.abs(a.X - x) < a.one * 1.2), 0.92 - 0.3 * q, MOSS)
                a.rim(MOSS, 0.0, 1, of=m | z)
        pics.append(a)
    r.draw(pics, times, 60)
    drops(r, 10, (0, CHEST - 10, 14), 445, MOSS)
    return r


def spore_pop(foe=True):
    """Spores: a round pop, a sour haze in clumps, and motes that go on hanging."""
    r = Rig("Spore_Pop", 72, foe=foe, seed=73)
    times = [0, 2, 4, 7, 10, 14, 19, 25]
    pics = []
    for i, t in enumerate(times):
        a = Art(2.7, 2.4)
        splash(a, min(0.98, t / 28.0), MOSS, 451, 1.05, 9)
        pics.append(a)
    r.draw(pics, times, 30)
    r.breaks = 60
    dust(r, ((20, 6.0, 1.35, 3), (140, 5.6, 1.2, 2), (-80, 4.8, 1.1, 2)), (0, CHEST - 8, 6), 452, ramp=MOSS, t0=3, life=(48, 62), rise=0.20)
    drops(r, 8, (0, CHEST - 4, 12), 455, MOSS, life=46, up=(0.8, 3.0))
    return r


def bomb(foe=True, name="Bomb_Blast"):
    """The lit bomb goes off: a white ball in a black ring, a ball of fire that swells and tears, black smoke with fire in it, and the iron
    shell in pieces."""
    r = Rig(name, 78, foe=foe, seed=79)
    times = [0, 2, 4, 6, 8, 11, 14, 18, 22, 27, 33, 40]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.4, 3.2, 40)
        if i <= 1:
            R = (0.50, 0.92)[i]
            d, ang = a.polar()
            jag = 1 + 0.09 * np.sin(7 * ang + 0.6) + 0.06 * np.sin(12 * ang - 1.1) + 0.04 * np.sin(3 * ang)
            ragged = noise(ang * 30 + 200, d * 6, 3.0, 471) > 0.40                # the black ring round it is torn
            a.lay((d < R * 1.26 * jag) & ((d < R * 1.12 * jag) | ragged), 0.10, SOOT)
            a.lay(d < R * 1.10 * jag, np.clip(1.05 - 0.72 * (d / (R * 1.10)) ** 2.2, 0.30, 0.98), HOT, 9)
            for k in range(9):                                                  # and lit splinters stand out of it
                b = TAU * (k + rnd(k, 472, -0.3, 0.3)) / 9
                far = R * rnd(k, 473, 1.25, 1.75)
                a.under(a.stroke(R * 0.9 * math.cos(b), R * 0.9 * math.sin(b), far * math.cos(b), far * math.sin(b), 0.075, 0.012), 0.62, HOT)
            a.rim(HOT, 0.0, 1)
        else:
            p = min(1.0, (t - 4) / 34.0)
            balls = []
            for k in range(15):
                ang, ring_ = TAU * k / 9 + rnd(k, 462, -0.3, 0.3), (0.62 if k < 9 else 0.24)
                far = ring_ * (0.95 + 0.85 * out(p, 2.0))
                rr = rnd(k, 463, 0.36, 0.50) * (1.05 if p < 0.15 else 1 - 0.72 * p) * (1 if k < 9 else 1 - 1.3 * p)
                balls.append((far * math.cos(ang), far * math.sin(ang) + 0.22 * p, max(0.0, rr)))
            b = Art(3.4, 3.2, 40)
            b.puffs(balls, HOT, 0.98 - 0.45 * p, 0.26 - 0.20 * p, 0.05, rim=0, whole=0.25, steps=9)
            if p > 0.20:
                rag = noise(a.X * 40 + 9, (a.Y - 0.5 * p) * 26, 7.0, 477) * 0.62 + noise(a.X * 40, a.Y * 40 - 30 * p, 3.2, 478) * 0.38
                b.on &= rag > 0.10 + 0.62 * (p - 0.20) / 0.80
            a.rgb[b.on], a.on = b.rgb[b.on], a.on | b.on
            a.rim(HOT, 0.0, 2 if p < 0.5 else 1, of=b.on)
            if p < 0.55:                                                        # its heart
                a.puffs([(x * 0.62, y * 0.62, rr * (0.66 - p)) for x, y, rr in balls], HOT, 1.0, 0.66, 0.0, rim=0, whole=0.3)
        pics.append(a)
    r.draw(pics, times, 48, dense=40)
    dust(r, ((40, 7.4, 1.6, 2), (140, 7.2, 1.5, 2), (-70, 6.4, 1.3, 2), (90, 8.0, 1.4, 1)), (0, CHEST - 6, -4), 465, ramp=SOOT, hot=HOT, t0=8, life=(48, 62), rise=0.30)
    chips(r, 9, (0, CHEST, 8), 467, IRON, sizes=((13, 10, 3), (9, 12, 3), (7, 7, 3)), speed=(3.4, 6.0), up=(2.4, 5.6), life=46, name="Shell")
    for i in range(8):
        ang = spread(8, i, 471)
        v = rnd(i, 472, 3.0, 5.0)
        r.block("Coal%d" % (i + 1), (5, 5, 5), ember(HOT, i % 2, 0.72, 0.4), thrown((0, CHEST, 10), (v * math.cos(ang), rnd(i, 473, 2.0, 5.2), v * math.sin(ang) * 0.6 + 0.6), 474 + i, 4, 44, (8, 18), (0.6, 1.0, 2), 14), like="Coal%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    return r


def boot(foe=True):
    """A kick: the sole of a boot, nails and all, is stamped on him; dust jumps off to its sides."""
    r = Rig("Boot", 58, foe=foe, seed=83)
    times = [0, 2, 4, 6, 9, 13, 18, 24, 31, 39]
    pics = []
    for i, t in enumerate(times):
        a = Art(2.6, 2.6)
        k = [2.0, 1.62, 1.24, 1.32, 1.27, 1.25, 1.25, 1.25, 1.25, 1.25][i]
        q = max(0.0, (t - 6) / 40.0)
        c, z = math.cos(-0.35), math.sin(-0.35)                                 # a sole and a heel, tilted
        u, v = (a.X * c + a.Y * z) / k, (-a.X * z + a.Y * c) / k
        sole = np.hypot(u / 0.27, (v - 0.22) / 0.42) <= 1
        sole |= (np.abs(u + 0.01) < 0.20) & (v > -0.12) & (v < 0.25)
        heel = (np.abs(u + 0.01) < 0.215) & (v > -0.52) & (v < -0.22) & (np.hypot(u / 0.23, (v + 0.33) / 0.24) <= 1.12)
        m = sole | heel
        if 2 <= i <= 6:                                                         # the stamp: its own outline, run out in light
            for late in (0, 4):
                p = (t - 4 - late) / 14.0
                if 0 <= p <= 1:
                    g = 1 + 0.75 * out(p, 2)
                    d = np.hypot(u / (0.40 * g), v / (0.72 * g))
                    n = (d <= 1) & (d > 1 - 0.24 * (1 - 0.8 * p))
                    a.lay(n, 0.95 - 0.45 * p, GOLD)
                    a.rim(GOLD, 0.0, 2 if p < 0.5 else 1, of=n)
        if t > 24:
            m &= D._hash(a.px // 3, a.py // 3, 482) > (t - 24) / 22.0
        tread = (np.floor(v / 0.085) % 2 == 0) & (np.abs(u) < 0.19)
        a.lay(m, np.where(tread, 0.16, 0.46) - 0.12 * q + 0.10 * (u < -0.12), WOOD if q < 0.8 else SMOKE)
        for x, y in ((-0.13, 0.42), (0.13, 0.42), (-0.17, 0.18), (0.17, 0.18), (0, 0.55), (-0.11, -0.42), (0.11, -0.42)):
            a.lay((np.hypot(u - x, v - y) < 0.032) & m, 0.92 - 0.4 * q, STEEL)
        a.rim(SMOKE, 0.0, 2 if i < 6 else 1, of=m)
        pics.append(a)
    r.draw(pics, times, 48)
    dust(r, ((25, 5.8, 0.95, 1), (-150, 5.4, 0.85, 1), (-60, 5.6, 1.0, 1)), (0, CHEST - 10, 4), 485, hot=GOLD)
    return r


def plank(seed):
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        t = {"top": 0.72, "front": 0.50, "left": 0.58, "right": 0.30, "back": 0.40, "bottom": 0.16}[side] + 0.05 * (seed % 3 - 1)
        t = t + 0.07 * np.sin(j * 1.5 + 0.8 * np.sin(i * 0.11 + seed) + seed) + 0.06 * (D._hash(j // 2, i // 9, seed) - 0.5)
        t = t + 0.16 * (j == 0) - 0.18 * (j == w - 1) + 0.12 * (i == 0) - 0.12 * (i == h - 1)
        for k in range(2):                                                      # knots
            x, y = w * rnd(k, seed, 0.25, 0.75), h * rnd(k, seed + 1, 0.15, 0.85)
            d = np.hypot((j - x), (i - y) * 0.6)
            t = np.where(d < 3.2, 0.24 + 0.08 * (d > 1.6), t)
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(shade(WOOD, t, 12))
        img[..., 3] = 255
        return img
    return paint


def door(foe=True, name="Door_Slam"):
    """A whole door in his face: planks and irons stand before him for a blink, square and flat; then the planks split off."""
    r = Rig(name, 66, foe=foe, seed=89)
    times = [0, 2, 4, 6, 8, 11, 15, 20, 26]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.1, 3.1, 44)
        for k, late in enumerate((0,)):                                         # the air it pushes before it: a square that breaks up as it runs out
            f = t - 2 - late
            if f < 0 or f > 16:
                continue
            p = f / 16.0
            w, h, th = 0.76 + 0.46 * out(p, 2), 0.88 + 0.38 * out(p, 2), 0.13 * (1 - 0.85 * p)
            d = np.maximum(np.abs(a.X) - w, np.abs(a.Y) - h)
            m = (d <= 0) & (d > -th)
            m &= D._hash(np.floor(np.where(np.abs(a.X) / w > np.abs(a.Y) / h, a.Y, a.X) / 0.21), k, 491) > 0.16 + 0.84 * p
            a.lay(m, 0.78 - 0.30 * p + 0.12 * (d > -th * 0.45), SMOKE)
            a.rim(SMOKE, 0.08, 1, of=m)
        pics.append(a)
    r.draw(pics, times, 32, dense=44)
    r.breaks = 54

    def held(f, x, y, z):
        far = 30 * (1 - (min(f, 3) / 3.0) ** 1.6)
        return np.array((x + 0.35 * far - 8, CHEST - 4 + y + 1.6 * math.exp(-max(0, f - 3) / 3.0) * math.sin(f * 2.2), z + far)), q_mul(q_axis("y", 12), q_axis("x", -20))
    for k in range(4):                                                          # four planks, that are one door till it has landed
        x, go = (k - 1.5) * 22, 9 + k % 2
        at, turn = held(go, x, 0, 20)
        fall = thrown(at, ((k - 1.5) * 1.1 + 0.6, 2.6 - 0.5 * abs(k - 1.5), 0.9 + 0.3 * k), 495 + k, go, 44, (3, 8), (1, 1, 1), 12, turn0=turn, half=16)
        r.block("Plank%d" % (k + 1), (21, 84 - 6 * (k in (0, 3)), 6), plank(497 + k), lambda f, x=x, go=go, fall=fall: held(f, x, 0, 20) + (min(1.0, 0.75 + f * 0.1),) if f < go else fall(f))
    for k, y in enumerate((22, -26)):
        at, turn = held(10, 0, y, 25)
        fall = thrown(at, (0.5 - k, 3.0, 1.6), 501 + k, 10, 42, (4, 9), (1, 1, 1), 12, turn0=turn, half=8)
        r.block("Bar%d" % (k + 1), (90, 10, 4), chunk(IRON, 503, -0.06, 0.05, 0.06, 0.22), lambda f, y=y, fall=fall: held(f, 0, y, 25) + (min(1.0, 0.75 + f * 0.1),) if f < 10 else fall(f), like="Bar1" if k else None)
    splinters(r, 7, (0, CHEST, 18), 505, WOOD, t0=8, speed=(2.4, 4.4))
    return r


def fire_spray(foe=True):
    """A stream of fire washes over him from the side it came from: tongues that run through and past him, coals, and small flames that stay."""
    r = Rig("Fire_Spray", 70, foe=foe, seed=97)
    times = [0, 2, 4, 6, 8, 10, 13, 16, 19, 22, 26, 30, 35, 41, 48]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.3, 2.3, 42)
        head, tail = -1.5 + 3.2 * min(1.0, 0.30 + t / 7.0), -1.55 + 3.0 * max(0.0, (t - 12) / 20.0) ** 1.3
        if t < 33:
            x, y = a.X, a.Y
            n = noise(x * 20 - 9.5 * t, y * 26, 6.0, 511) * 0.62 + noise(x * 40 - 16 * t, y * 40 + 5, 4.0, 512) * 0.38
            p = (x - tail) / max(0.2, head - tail)
            wide = (0.24 + 0.46 * np.clip((x + 1.5) / 1.9, 0, 1) ** 0.8) * np.clip((1.04 - p) / 0.35, 0, 1) ** 0.6 * np.clip(p / 0.10, 0, 1) ** 0.5
            mid = 0.10 * np.sin(2.6 * x - 0.55 * t) + 0.12 * np.clip(x, 0, 2)
            q = np.abs(y - mid) / np.maximum(wide, 1e-6)
            heat = 1.08 - q + 0.95 * (n - 0.5) - 0.30 * np.clip(p - 0.4, 0, 1)
            m = (heat > 0.26) & (p > 0) & (p < 1.04)
            a.lay(m, np.clip(0.16 + 0.92 * (heat - 0.26), 0.12, 1.0), HOT, 7)
        if t >= 6:                                                              # what goes on burning on him
            f = min(1.0, (t - 6) / 10.0) * (1 - max(0.0, (t - 38) / 18.0))
            for k in range(5):
                x0, y0 = -0.34 + 0.17 * k, -0.40 + 0.16 * ((k * 2) % 5) / 2
                h, w = (0.34 + 0.14 * math.sin(1.1 * t + 2 * k)) * f, 0.095 * f
                if h < 0.05:
                    continue
                v = (a.Y - y0) / h
                u = a.X - x0 - 0.07 * np.sin(5 * v - 0.5 * t + k) * np.clip(v, 0, 1)
                half = w * np.clip(1 - np.clip(v, 0, 1) ** 1.3, 0, 1) * np.clip((v + 0.18) / 0.25, 0, 1) ** 0.5
                m = (np.abs(u) <= half) & (v > -0.18) & (v < 1)
                a.lay(m, np.clip(0.94 - 0.55 * np.abs(u) / np.maximum(half, 1e-6) - 0.32 * np.clip(v, 0, 1), 0.2, 1), HOT, 7)
        a.rim(HOT, 0.0, 2 if t < 20 else 1)
        pics.append(a)
    r.draw(pics, times, 58, dense=42)
    for i in range(10):
        v = rnd(i, 513, 3.0, 5.6)
        r.block("Coal%d" % (i + 1), ((5, 5, 5), (7, 6, 6))[i % 2], ember(HOT, i % 2, 0.70, 0.42), thrown((-10 + 3 * i, CHEST - 6 + rnd(i, 514, -14, 16), 12), (v, rnd(i, 515, 0.6, 3.4), rnd(i, 516, -0.8, 2.0)), 517 + i, 3 + i, 34, (6, 16), (0.6, 1.0, 2), 12), like="Coal%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    return r


def fist(foe=True, name="Big_Fist", ramp=MOSS, up=-0.22, bits=None, dusts=SMOKE, light=GOLD, big=1.0, crumbs=0, cuff=None, seam=None):
    """A huge fist in blocks: it is driven into him, stays a moment pressed against him with its knuckles white, and goes to pieces or to
    dust; the air bows before it."""
    r = Rig(name, 64, foe=foe, seed=103)
    times = [0, 2, 4, 6, 8, 11, 14, 18, 22]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.0, 2.8)
        bows(a, t - 2, light, 3.0, 3, 1.06 * big, 0.32, 0.10, 0.95)
        if t <= 14:
            ticks(a, 9, t / 15.0, light, 521, 0.5, 0.42, 0.66, 0.46, 0.15)
        pics.append(a)
    r.draw(pics, times, 27)
    r.breaks = 52
    k = big
    #        where in the fist (along the blow, up, toward the eye), its size
    parts = [("Palm", (-22, 0, 0), (26, 44, 40)), ("Thumb", (-8, 14, 24), (30, 15, 14)), ("Wrist", (-46, 0, 0), (26, 30, 28))]
    parts += [("Knuckle%d" % (n + 1), (0, 18.5 - 12.4 * n, 2), (25, 11, 38 - 3 * (n == 3))) for n in range(4)]
    base = np.array((-8.0, CHEST - 2, 12.0))
    tiltq = q_mul(q_axis("y", 14), q_axis("z", -7))
    m3 = B.q_to_mat(tiltq)
    for j, (n, at, size) in enumerate(parts):
        size = tuple(int(round(v * k)) for v in size)

        def there(f, at=np.array(at, float) * k):
            x = -92 * (1 - (min(f, 3) / 3.0) ** 1.5) if f < 3 else 5.0 * math.exp(-(f - 3) / 2.2) * math.cos((f - 3) * 1.2)
            if f > 13:
                x -= 0.35 * (f - 13) ** 1.5
            return base + m3 @ at + np.array((x, 0, 0))
        go = 16 + j % 3
        if crumbs:
            fly = thrown(there(go), (rnd(j, 522, -2.4, 0.8), rnd(j, 523, 1.4, 3.6), rnd(j, 524, -0.4, 1.0)), 525 + j, go, 30, (4, 11), (1, 1, 1), 16, turn0=tiltq, half=8)

        def way(f, there=there, go=go, fly=fly if crumbs else None):
            if f < go:
                return there(f), tiltq, min(1.0, 0.86 + 0.05 * f)
            if fly:
                return fly(f)
            g = 1 - ease(go, go + 9, f)
            return None if g < 0.05 else (there(f), tiltq, g)
        paint = chunk(cuff if cuff is not None and n == "Wrist" else ramp, 530 + j, up + (0.10 if n.startswith("Knuckle") else 0.0), 0.05, 0.06 if not crumbs else 0.13, 0.20, seam=seam, seam_at=0.05, cut=3)
        r.block(n, size, paint, way, glow=False)
    dust(r, ((30, 6.6, 1.3, 2), (-40, 6.4, 1.2, 2), (150, 5.0, 0.9, 1)), (6, CHEST - 8, 4), 541, ramp=dusts, hot=light)
    if crumbs:
        chips(r, crumbs, (4, CHEST - 4, 10), 543, ramp, sizes=(12, 9, 7), t0=4, speed=(2.4, 4.6))
    return r


def sand(foe=True):
    """A handful of sand in his eyes: a round burst of grains, a veil that hangs, and the glint of what was taken."""
    r = Rig("Sand_Burst", 64, foe=foe, seed=107)
    times = [0, 2, 4, 6, 9, 12, 16, 21, 27, 34, 42]
    grains = [(rnd(k, 551, -1.25, 1.25) + (0 if k % 4 else math.pi), rnd(k, 552, 0.35, 1.35), rnd(k, 553, 0, 1), 1 + k % 3) for k in range(130)]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.0, 2.5)
        q = t / 46.0
        if i <= 6:                                                              # the veil: a fan of it, thick at first
            p = t / 18.0
            rr, ang = a.polar(-0.45, -0.05)
            R = 0.45 + 1.15 * out(p, 2)
            m = (rr < R) & (rr > R * (0.15 + 0.75 * p)) & (np.abs(ang) < 0.98)
            m &= noise(a.px, a.py, 5, 554) * 0.6 + noise(a.px, a.py, 2.2, 555) * 0.4 > 0.20 + 0.42 * p
            a.lay(m, 0.36 + 0.34 * noise(a.px, a.py, 6, 556) + 0.12 * a.Y - 0.08 * p, SAND, 8)
            a.rim(SAND, 0.06, 1, of=m)
        for ang, fast, late, z in grains:
            d = fast * out(q * 1.9, 2.2)
            x, y = -0.40 + d * math.cos(ang), -0.02 + d * math.sin(ang) - 1.15 * q * q * (0.6 + late)
            if t < 38 + 10 * late:
                a.dot(x, y, z + (1 if t < 8 else 0), 0.30 + 0.42 * late, SAND)
        pics.append(a)
    r.draw(pics, times, 50)
    dust(r, ((14, 6.0, 1.2, 2), (-28, 5.6, 1.0, 2), (52, 5.2, 0.9, 1)), (-6, CHEST, 8), 557, ramp=SAND, life=(36, 48))
    return r


def great_blade(foe=True, name="Great_Blade", ramp=STEEL, mark=GOLD, ghost=None):
    """An executioner's cut: a blade as tall as a man and a half falls out of the air, goes through to the ground, and stands there; the light
    it cut slides apart."""
    r = Rig(name, 76, foe=foe, seed=109)
    blade_ = Art(0.86, 2.7, middle=(0.5, 0.5))
    x, y = blade_.X, blade_.Y
    half = np.where(y > -0.95, 0.27 + 0.03 * np.sin(y * 2.2), 0.27 * np.clip((y + 1.32) / 0.37, 0, 1))
    m = (np.abs(x) <= half) & (y < 1.30) & (y > -1.32)
    blade_.lay(m, np.where(x < -0.04, 0.60, 0.40) + 0.10 * np.clip(y, -1, 1), ramp)
    blade_.lay(m & (np.abs(x) > half - 0.075), np.where(x < 0, 0.98, 0.80), ramp)
    blade_.lay(m & (np.abs(x) < 0.045), 0.22, ramp)
    for k in range(5):
        blade_.lay(m & (np.abs(x) < 0.030) & (np.abs(y - (0.95 - 0.38 * k)) < 0.075), 0.86, mark)
    blade_.rim(ramp, 0.0, 2, of=m)

    def falls(f):
        if f > 34:
            return None
        y0 = 2.5 * (1 - (min(f, 4) / 4.0) ** 1.8) if f < 4 else 0.0
        shake = 0.05 * math.exp(-max(0, f - 4) / 3.0) * math.sin(f * 2.1)
        up, back = lean((y0 - 0.10) * PX)
        wear = ease(24, 34, f)
        return (shake * PX, CHEST + up, FRONT + 6 + back), q_mul(q_axis("x", -TILT), q_axis("z", 7)), (1 - 0.92 * wear, 1 + 0.12 * wear, 1.0)
    r.card("Blade", blade_, falls)
    times = [0, 2, 4, 6, 8, 11, 14, 18, 23, 29, 36, 44, 52]
    pics = []
    for i, t in enumerate(times):
        a = Art(2.8, 3.3, 42)
        if t < 4:                                                               # what falls before it: a line of light down to the ground
            z = np.abs(a.X - 0.12 * a.Y) < (0.02, 0.05)[i]
            a.lay(z, 0.9, mark)
            a.rim(mark, 0.0, 1, of=z)
        else:
            q = (t - 4) / 24.0
            if q < 1:                                                           # the light it cut slides apart, half to each side
                for k in (-1, 1):
                    off = 0.10 + 0.70 * out(q, 2)
                    u, v = (a.X - 0.12 * a.Y - k * off) * k, a.Y + k * 0.16 * q
                    R = 1.25 * (1 - 0.25 * q)
                    n = (u > 0) & (np.hypot(u / (0.62 * (1 - 0.72 * q)), v / R) < 1)
                    if q > 0.45:
                        n &= D._hash(np.floor(v / 0.16), k, 561) > (q - 0.45) / 0.55
                    a.lay(n, 0.90 - 0.55 * u / 0.62 - 0.35 * q, mark)
                    a.rim(mark, 0.0, 2 if q < 0.5 else 1, of=n)
            q = min(1.0, (t - 4) / 54.0)
            cut_line(a, q, math.pi / 2 - 0.12, 1.12, 0.075, mark, (0, 0))
        pics.append(a)
    r.draw(pics, times, 60, dense=42)
    splinters(r, 8, (0, CHEST - 30, 14), 563, mark if ghost is None else ghost, t0=4, glow=True, paint=lambda c, z: ember(c, z, 0.80, 0.30), speed=(2.6, 5.0), up=(1.8, 4.6))
    dust(r, ((8, 7.4, 1.3, 2), (172, 7.4, 1.3, 2)), (0, CHEST - 46, 6), 565, hot=mark, t0=5)
    return r


def spear(foe=True):
    """A thrown spear goes in and stands in him, its shaft ringing; it works loose and drops. The air closes behind it in two hoops."""
    r = Rig("Spear_Hit", 80, foe=foe, seed=113)
    d = np.array((-0.74, 0.46, 0.50))
    d = d / np.linalg.norm(d)
    tip = np.array((4.0, CHEST - 6, 14.0))
    pieces = [("Head", 8, (17, 26, 7), chunk(ROCK, 1, 0.08, 0.05, 0.16, 0.26)), ("Bind", 25, (13, 11, 13), chunk(FLESH, 2, -0.10)), ("Shaft1", 48, (9, 38, 9), plank(571)), ("Ring", 64, (12, 7, 12), chunk(BONE, 5, -0.05)), ("Shaft2", 84, (9, 36, 9), plank(572)), ("Vane1", 88, (24, 22, 3), chunk(FLESH, 4, -0.04, cut=6)), ("Vane2", 88, (3, 22, 24), chunk(FLESH, 6, -0.04, cut=6))]
    for n, far, size, paint in pieces:
        def way(f, far=far):
            into = 34 * (1 - min(f, 3) / 3.0) if f < 3 else 3.0 * math.exp(-(f - 3) / 2.0)
            swing = 8.0 * math.exp(-max(0, f - 3) / 10.0) * math.sin((f - 3) * 1.15) if f > 3 else 0.0
            loose = max(0.0, f - 52)
            if loose > 20:
                return None
            q = q_mul(turned((0, 0, 1), swing - 1.6 * loose), upon(-d))
            along = B.q_to_mat(q) @ np.array((0, -1.0, 0))
            return tip + along * (far + into + 0.9 * loose) + np.array((0, -0.16 * loose ** 1.7, 0.2 * loose)), q, 1 - ease(12, 20, loose)
        r.block(n, size, paint, way, fine=0.8)
    times = [0, 2, 4, 6, 8, 11, 14, 18, 23, 29, 36, 44]
    pics = []
    ang = math.atan2(0.66, -0.74)
    for i, t in enumerate(times):
        a = Art(2.9, 2.5)
        c, s_ = math.cos(ang), math.sin(ang)
        for late, x0 in ((1, 0.20), (5, 0.42)):                                  # hoops that jump back along the shaft
            p = (t - late) / 18.0
            if 0 <= p <= 1:
                far = x0 + 0.62 * out(p, 2)
                u, v = (a.X * c + a.Y * s_ - far) / 0.34, -a.X * s_ + a.Y * c
                R = 0.24 + 0.34 * out(p, 2.4)
                e = np.hypot(u, v)
                m = (e <= R) & (e > R - 0.115 * (1 - 0.8 * p))
                a.lay(m, 0.95 - 0.45 * p, GOLD)
                a.rim(GOLD, 0.0, 2 if p < 0.4 else 1, of=m)
        if i <= 4:                                                              # where the point goes in
            rock_face(a, (0.20, 0.36, 0.34, 0.24, 0.12)[i], 5, GOLD, 0.4, 575, 0.62, 0.55)
        if t >= 6:
            q = (t - 6) / 46.0
            z = a.star(0, 0, 6, 0.20 * (1 - 0.5 * q), 0.11 * (1 - 0.5 * q), 0.3, 1.0, 0.25, 47)[0] >= 0
            a.lay(z, 0.42 - 0.3 * q, HOT)
            a.rim(HOT, 0.0, 1, of=z)
        pics.append(a)
    r.draw(pics, times, 56)
    splinters(r, 8, (0, CHEST, 12), 577, WOOD, speed=(1.8, 4.0), ahead=-0.8, t0=2)
    return r


def talon(ramp=OBSID, edge=VOID, long=1.5, seed=1):
    """One black claw, bent inward, its edge burning."""
    a = Art(0.95, long + 0.2, middle=(0.62, 0.06))
    p = a.Y / long
    mid = -0.42 * np.clip(p, 0, 1) ** 2.2 + 0.10 * np.sin(np.clip(p, 0, 1) * 3.0)
    half = 0.19 * np.clip(1 - np.clip(p, 0, 1) ** 1.6, 0, 1) + 0.006
    u = (a.X - mid) / half
    m = (p >= -0.05) & (p <= 1) & (np.abs(u) <= 1)
    a.lay(m, 0.30 + 0.16 * (u < -0.1) + 0.16 * (np.floor(p * 7) % 2) * (np.abs(u) < 0.8) + 0.12 * p, ramp)
    a.lay(m & (u < -0.62), 0.62 + 0.30 * p, edge)
    a.rim(edge, 0.0, 2, of=m)
    return a


def eruption(foe=True):
    """It breaks out of the ground beneath him: clods and dust are thrown up all round, and black claws as long as arms come through, close
    over him and sink again."""
    r = Rig("Eruption", 74, foe=foe, seed=127)
    dirt = SOIL
    times = [0, 2, 4, 6, 9, 13, 18, 24]
    pics = []
    for i, t in enumerate(times):                                               # the soil, burst open: a crown of spikes of it, no two as long, low before him
        a = Art(2.9, 2.2, 44, middle=(0.5, 0.62))
        p = t / 30.0
        for row, n, high, low in ((1, 6, 1.45, 0.12), (0, 7, 0.95, 0.0)):      # those behind first
            for k in range(n):
                q = (k + 0.5 + rnd(k, 581 + row, -0.30, 0.30)) / n
                ang = math.pi * (0.06 + 0.88 * q)
                far = high * rnd(k, 582 + row, 0.62, 1.12) * out(0.35 + 1.7 * p, 2.2)
                x0, y0 = 0.74 * math.cos(ang), -0.98 + low - (0.20 if not row else 0.02) * math.sin(math.pi * q)
                x1, y1 = x0 + 0.95 * far * math.cos(ang), y0 + far * (0.35 + 0.75 * math.sin(ang)) - 1.9 * p * p
                w0 = rnd(k, 583 + row, 0.21, 0.33) * (1 - 0.85 * p)
                if w0 < 0.02 or y1 < y0 - 0.1:
                    continue
                m = a.stroke(x0, y0, x1, y1, w0, 0.016)
                side = (a.X - x0) * (y1 - y0) - (a.Y - y0) * (x1 - x0)          # lit on its left
                a.lay(m, 0.24 + 0.17 * (side < 0) - 0.05 * row + 0.26 * (noise(a.px, a.py, 2.6, 584) - 0.5) + 0.22 * np.clip((a.Y - y0) / max(0.2, y1 - y0), 0, 1), dirt)
                a.rim(dirt, 0.0, 1, of=m)
        a.cut(a.on & (noise(a.px, a.py, 3, 585) < 1.1 * max(0.0, p - 0.42)))
        pics.append(a)
    r.draw(pics, times, 30, dense=44)
    r.breaks = 60
    claws = [(-58, -34, 1.0, 1, 0), (52, -40, -1.0, 0.92, 2), (-34, 26, 1.0, 0.80, 1), (38, 30, -1.0, 0.86, 3), (6, -48, 1.0, 1.08, 1)]
    for i, (x, z, side, big, late) in enumerate(claws):
        def way(f, x=x, z=z, side=side, big=big, late=late):
            g = f - late
            if g < 0 or g > 44:
                return None
            up = out(min(1.0, g / 5.0), 2.4) + 0.05 * math.sin(g * 0.8) * math.exp(-g / 8.0) if g < 28 else 1 - ease(28, 44, g)
            shut = 0.35 + 0.65 * ease(4, 12, g)
            y = FLOOR + 56 - 104 * big * (1 - up)
            return np.array((x * (1.15 - 0.15 * shut), y, BODY[2] + z)), q_mul(q_axis("x", -TILT * 0.6), q_axis("z", -side * (4 + 13 * shut) + side * 10)), (big, big, 1.0)
        pic = talon(seed=i).image()
        r.card("Claw%d" % (i + 1), pic if side > 0 else np.ascontiguousarray(pic[:, ::-1]), way)
    for i in range(12):
        b = spread(12, i, 585)
        size = ((19, 11, 16), (14, 14, 12), (10, 9, 10))[i % 3]
        v = rnd(i, 586, 1.6, 3.4)
        r.block("Clod%d" % (i + 1), size, chunk(dirt, 587 + i % 3, -0.10), thrown((20 * math.cos(b), FLOOR + 66, BODY[2] + 20 * math.sin(b)), (v * math.cos(b), rnd(i, 588, 4.6, 7.4), v * math.sin(b)), 589 + i, i % 2, 50, (5, 13), (0.8, 1.0, 2), 12, half=size[1] * 0.5), like="Clod%d" % (i % 3 + 1) if i > 2 else None)
    dust(r, ((24, 7.0, 1.35, 2), (156, 7.0, 1.35, 2), (90, 6.0, 1.1, 1)), (0, FLOOR + 74, 0), 591, ramp=SMOKE, t0=1)
    return r


def axe(foe=False, name="Axe_Chop", ramp=STEEL, mark=HOT):
    """An axe comes down: a fat wedge of light that falls from over his head, bites, and is stopped dead; the split it made gapes and cools;
    splinters both ways."""
    r = Rig(name, 62, foe=foe, seed=131)
    times = [0, 2, 4, 6, 8, 11, 14, 18, 23, 29, 36, 44]
    pics = []
    for i, t in enumerate(times):
        a = Art(2.8, 3.0)
        if i >= 1:                                                              # the split
            cut_line(a, min(1.0, max(0.0, (t - 2) / 50.0)), math.radians(-74), 0.94, 0.105 if t < 12 else 0.085, mark, (0.10, -0.08))
        life = [(0.95, 0.0, 1.0), (0.30, 0.0, 1.0), (0.0, 0.0, 1.0), (0.05, 0.05, 1.0), (0.0, 0.16, 0.96), (0.0, 0.34, 0.88), (0.0, 0.55, 0.78), (0.0, 0.80, 0.66)]
        if i < len(life):                                                       # the axe's edge: it falls, bites and is stopped
            drop, worn, bright = life[i]
            for k in range(5):                                                  # the air it came through
                x0, L = -0.62 + 0.31 * k, (0.75, 1.05, 1.30, 1.00, 0.70)[k] * (1 - i / 6.0)
                if i < 5:
                    m = a.stroke(x0 + 0.10, 0.20 + drop, x0 + 0.30, 0.20 + drop + L, 0.050 * (1 - i / 6.0), 0.006)
                    a.lay(m, 0.62, ramp)
                    a.rim(ramp, 0.0, 1, of=m)
            a.crescent((0.02, 0.42 + drop), 0.92, 0.92, 0.16, math.pi + 0.10, TAU - 0.10, 0.0, 1.0, 0.70 * (1 - 0.4 * worn), ramp, peak=0.5, worn=worn, bright=bright, strand=0.085, salt=607, rim=2 if i < 6 else 1, inner=0.12)
        pics.append(a)
    r.draw(pics, times, 56)
    for k, side in enumerate((1, -1)):
        for j in range(5):
            i = 5 * k + j
            v = rnd(i, 602, 2.2, 4.6)
            r.block("Bit%d" % (i + 1), ((4, 14, 4), (3, 9, 3))[j % 2], ember(mark, j % 2, 0.74, 0.32), thrown((side * 6, CHEST - 14, 14), (side * v, rnd(i, 603, 1.6, 4.4), rnd(i, 604, 0.2, 2.0)), 605 + i, 3 + j % 2, 30, (10, 22), (0.8, 1, 2), 10), like="Bit%d" % (j % 2 + 1) if i > 1 else None, glow=True)
    return r


def great_slash(foe=False):
    """A great sword's sweep: a crescent as wide as two men goes round him level, white at its edge, with a second one in its wake; sparks
    run off its end."""
    r = Rig("Great_Slash", 64, foe=foe, seed=137)
    times = [0, 2, 4, 6, 8, 11, 14, 17, 21, 25, 30, 36, 43]
    pics = [Art(3.5, 2.4, 44) for _ in times]
    for i, t in enumerate(times):
        if i >= 2:
            cut_line(pics[i], min(1.0, (t - 4) / 48.0), math.radians(12), 0.98, 0.070, GOLD, (0.02, -0.02))
    slash(r, STEEL, pics, times, (0.0, 0.42), 1.52, 1.02, 0.16, math.pi + 0.36, TAU - 0.20, 0.62, salt=21)
    r.draw(pics, times, 58, dense=44)
    for i in range(9):
        v = rnd(i, 611, 3.2, 5.8)
        ang = -0.15 + 0.9 * i / 8
        r.block("Spark%d" % (i + 1), (3, 11, 3), ember(GOLD, i % 3, 0.84, 0.3), thrown((34, CHEST - 12, 16), (v * math.cos(ang), v * math.sin(ang) * 0.7 + 1.4, rnd(i, 612, -0.6, 1.8)), 613 + i, 4 + i % 2, 28, (12, 24), (0.8, 1.0, 2), 10), like="Spark%d" % (i % 3 + 1) if i > 2 else None, glow=True)
    return r


def shield_blow(foe=False):
    """The Tank's shield in somebody's face: the shield itself, iron and a gold boss, stops dead before him and rings; bows run on ahead."""
    r = Rig("Shield_Blow", 60, foe=foe, seed=139)
    a = Art(1.45, 1.62)
    x, y = a.X, a.Y
    half = np.where(y > 0.05, 0.58, 0.58 * np.sqrt(np.clip(1 - ((0.05 - y) / 0.80) ** 2, 0, 1)))
    m = (np.abs(x) <= half) & (y < 0.66 + 0.05 * np.cos(x * 5)) & (y > -0.76)
    a.lay(m, 0.38 + 0.13 * np.sign(-x) * (np.abs(x) > 0.02) + 0.12 * y + 0.05 * (noise(a.px, a.py, 6, 627) - 0.5), STEEL)
    edge = m & ~ndimage.binary_erosion(m, iterations=5)
    a.lay(edge, 0.50 + 0.24 * (y - x) / 1.2, GOLD)
    a.lay(m & (np.abs(x) < 0.060) & ~edge, 0.42, GOLD)
    a.lay(m & (np.abs(y - 0.10) < 0.060) & ~edge, 0.42, GOLD)
    for k in range(4):
        a.lay(a.disc((-0.32, 0.32)[k % 2], (0.42, -0.26)[k // 2], 0.045), 0.80, GOLD)
    boss = a.disc(0, 0.10, 0.20)
    a.lay(boss, 0.50 + 0.9 * (y - 0.10) - 0.9 * x, GOLD)
    a.lay(a.disc(-0.06, 0.17, 0.055), 1.0, GOLD)
    a.rim(GOLD, 0.0, 1, of=boss)
    a.rim(IRON, 0.0, 2, of=m)

    def way(f):
        if f > 22:
            return None
        far = -0.95 * (1 - (min(f, 3) / 3.0) ** 1.6) if f < 3 else 0.05 * math.exp(-(f - 3) / 3.0) * math.cos((f - 3) * 1.6)
        g = 1 - ease(13, 22, f)
        return (far * PX, CHEST - 2, FRONT + 10), q_mul(q_axis("x", -TILT), q_mul(q_axis("y", 16), q_axis("z", -8))), (max(0.06, 0.4 + 0.6 * g) if f > 13 else 1.0, max(0.05, g), 1.0)
    r.card("Shield", a, way)
    times = [0, 2, 4, 6, 8, 11, 14, 18, 22]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.0, 2.8)
        bows(a, t - 2, STEEL, 3.0, 3, 1.05, 0.30, 0.22, 0.92)
        if 2 <= t <= 16:
            ticks(a, 9, (t - 2) / 15.0, GOLD, 621, 0.1, 0.62, 0.55, 0.34, 0.11)
        pics.append(a)
    r.draw(pics, times, 27)
    r.breaks = 50
    chips(r, 6, (6, CHEST, 14), 623, STEEL, sizes=((4, 12, 3), (6, 6, 3), (3, 9, 3)), t0=3, glow=True, speed=(2.4, 4.4), paint=lambda c, z: ember(c, z, 0.86, 0.30))
    dust(r, ((14, 6.4, 1.2, 2), (-60, 5.4, 0.9, 1)), (4, CHEST - 8, 4), 625, hot=GOLD)
    return r


def sun(a, q, ramp=LIGHT, size=1.0, n=12, turn=0.0, disc=0.40):
    """A disc of light with long and short rays cut like plates. q: 0 opening .. 1 gone."""
    grow = out(min(1.0, q * 5), 2)
    for k in range(n):
        ang = TAU * k / n + turn
        long = (0.62, 0.34)[k % 2] * size * grow * (1 - 0.55 * q)
        d0 = (0.46 + 0.42 * out(q, 2)) * size
        u, v = a.X * math.cos(ang) + a.Y * math.sin(ang), -a.X * math.sin(ang) + a.Y * math.cos(ang)
        p = (u - d0) / max(1e-6, long)
        half = 0.115 * size * np.clip(1 - p, 0, 1) * (1 - 0.5 * q) + 0.012
        m = (p >= 0) & (p <= 1) & (np.abs(v) <= half)
        a.lay(m, 0.62 + 0.12 * np.sign(v) - 0.20 * q, ramp)
        a.rim(ramp, 0.0, 2 if q < 0.5 else 1, of=m)
    R = disc * size * grow * (1 - 0.9 * max(0.0, q - 0.35) / 0.65)
    if R > 0.04:
        d, ang = a.polar()
        m = d <= R
        a.lay(m, 0.70 + 0.10 * np.sign(np.sin(n / 2 * (ang - turn))) - 0.22 * (d > R * 0.82), ramp)
        a.lay(d <= R * 0.55, 0.92, ramp)
        a.rim(ramp, 0.0, 2, of=m)


def petals(r, n, seed, at=(0, CHEST, 12), t0=4, life=52, ramp=LIGHT):
    """Gold petals that open out of a light and sail down."""
    for i in range(n):
        ang = spread(n, i, seed)
        v = rnd(i, seed + 1, 2.6, 4.4)
        r.block("Petal%d" % (i + 1), (8, 13, 2), gem(ramp, 1 + i % 2, -0.16, 0.20), rolls(at, (v * math.cos(ang), v * math.sin(ang) * 0.8 + 0.8, 0.8), seed + 2 + i, t0 + i % 3, life, 1.0, 0.10, -0.62, 5, peak=0.12), like="Petal%d" % (i % 2 + 1) if i > 1 else None, glow=True)


def light_touch(foe=False, name="Light_Touch"):
    """The Healer's plain blow: a small sun opens on him, its rays cut like plates, and goes out in gold petals."""
    r = Rig(name, 62, foe=foe, seed=149)
    times = [0, 2, 4, 7, 10, 14, 18, 23, 29, 35]
    pics = []
    for i, t in enumerate(times):
        a = Art(2.6, 2.6)
        sun(a, t / 40.0, LIGHT, 0.92, 12, 0.010 * t)
        pics.append(a)
    r.draw(pics, times, 40)
    r.breaks = 54
    petals(r, 9, 631)
    return r


def light(foe=False):
    """Light from above: a shaft of gold plates comes down one after another and where it touches him a sun opens; its petals sail off."""
    r = Rig("Light_Hit", 74, foe=foe, seed=151)
    times = [0, 2, 4, 6, 9, 13, 17, 22, 28, 35, 43]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.1, 3.5, 40, middle=(0.5, 0.40))
        half = (0.10, 0.26, 0.40, 0.38, 0.32, 0.25, 0.17, 0.10, 0.04, 0, 0)[i]
        if half:                                                                # the shaft: three slats of light with steps for a foot
            for k, (x0, w, tone, foot) in enumerate(((0.0, 1.0, 0.72, 0.0), (-0.62, 0.34, 0.52, 0.28), (0.62, 0.34, 0.46, 0.42))):
                m = (np.abs(a.X - x0 * half * 1.55) <= half * w * 0.62) & (a.Y > 0.05 + foot - 0.2 * (t < 5)) & (a.Y < 2.05)
                m &= a.Y < 1.98 - 0.35 * D._hash(np.floor(a.X / 0.075), 3, 633)
                a.lay(m, tone + 0.10 * a.Y / 2 + 0.14 * (a.X < x0 * half * 1.55), LIGHT)
                a.lay(m & (np.abs(a.X - x0 * half * 1.55) < half * w * 0.20), 0.94, LIGHT)
                a.rim(LIGHT, 0.0, 2 if i < 6 else 1, of=m)
        if i >= 1:
            sun(a, (t - 2) / 46.0, LIGHT, 1.18, 14, 0.012 * t, 0.36)
        pics.append(a)
    r.draw(pics, times, 48, dense=40)
    r.breaks = 66
    petals(r, 12, 641, life=58)
    return r


def crit(foe=False, name="Crit"):
    """Laid over a critical's own landing: the blow is cut through. A long cut goes through the picture, a hair in its middle and bright at both its
    ends, with a short one over and under it, so that what struck stays seen between them; plates of gold fly off."""
    r = Rig(name, 60, foe=foe, seed=251)
    r.front = 40
    times = [0, 2, 4, 6, 9, 13, 18, 24, 31]
    pics = []
    for i, t in enumerate(times):
        a = Art(3.95, 2.5, 40)
        q = min(1.0, t / 36.0)
        go = out(min(1.0, 0.35 + t / 7.0), 2.4)
        for ang, long, fat, cx, cy in ((0.42, 1.70, 0.165, 0.0, 0.0), (0.64, 1.25, 0.090, -0.16, 0.42), (0.28, 1.10, 0.080, 0.22, -0.46)):
            X, Y = a.X - cx, a.Y - cy
            for sd in (0, math.pi):
                b = ang + sd
                near = (0.42 if fat > 0.1 else 0.55) + 0.75 * q                 # hardly anything in the middle: there it is a hair
                far = long * go * (1 + 0.10 * q)
                w = fat * (1 - q) ** 1.1
                if w < 0.008 or far <= near:
                    continue
                along, off = X * math.cos(b) + Y * math.sin(b), -X * math.sin(b) + Y * math.cos(b)
                u = np.clip((along - near) / (far - near), 0, 1)
                half = w * np.sin(math.pi * np.clip(0.06 + 0.94 * u, 0, 1)) ** 0.8 * (0.55 + 0.45 * u)
                m = (along > near) & (along < far) & (np.abs(off) < half)
                a.lay(m, np.clip(1.0 - 0.55 * np.abs(off) / np.maximum(half, 1e-3) - 0.55 * q, 0.25, 1), GOLD)
                if t < 13 and fat > 0.1:
                    a.under((along > 0) & (along <= near) & (np.abs(off) < 0.018), 0.96 - 0.3 * q, GOLD)
                if fat > 0.1 and 1 <= i <= 5:                                   # a glint at each end of the long one
                    x, y = far * math.cos(b), far * math.sin(b)
                    z = 0.34 * (1 - q) * (1.0 if i > 1 else 0.6)
                    for c in (0, math.pi / 2):
                        a.lay(a.stroke(x - z * math.cos(b + c), y - z * math.sin(b + c), x, y, 0.010, 0.050) | a.stroke(x, y, x + z * math.cos(b + c), y + z * math.sin(b + c), 0.050, 0.010), 1.0, GOLD)
        a.rim(HOT, 0.10, 1)
        pics.append(a)
    r.draw(pics, times, 38, front=40, dense=40)
    r.breaks = 48
    for i in range(12):
        ang = spread(12, i, 861)
        size = ((9, 13, 3), (6, 16, 3), (11, 8, 3), (5, 9, 3))[i % 4]
        v = rnd(i, 862, 3.4, 6.4)
        r.block("Plate%d" % (i + 1), size, gem(GOLD, 863 + i % 4, 0.06, 0.12), thrown((26 * math.cos(ang), CHEST + 22 * math.sin(ang), 24), (v * math.cos(ang) + 0.6, 1.4 + 0.8 * v * math.sin(ang), 1.4), 864 + i, 2 + i % 3, 46, (10, 20), g=0.24),
                like="Plate%d" % (i % 4 + 1) if i > 3 else None, glow=True)
    return r


# ------------------------------------------------------------------------------------------------ the second beat of a heavy blow
def ring_of(n, seed, wobble=0.3):
    return [spread(n, i, seed, wobble) for i in range(n)]


def branches(n, seed, near, far, big=1.0, kinks=6, sway=0.10, wide=0.085, side=0.42):
    """Lines that run out from the middle with a kink in every step, each with a smaller one off it: [(points, half as wide)]."""
    out_ = []
    for k, ang in enumerate(ring_of(n, seed, 0.25)):
        f = rnd(k, seed + 1, near, far) * big
        ln = zigzag(0.14 * math.cos(ang), 0.14 * math.sin(ang), f * math.cos(ang), f * math.sin(ang), kinks, sway, seed + 2 + 5 * k)
        out_.append((ln, wide))
        b, q = ang + (0.75 if k % 2 else -0.75), ln[min(3, len(ln) - 1)]
        out_.append((zigzag(q[0], q[1], q[0] + side * big * math.cos(b), q[1] + side * big * math.sin(b), 3, sway / 2, seed + 4 + 5 * k), wide * 0.6))
    return out_


def slab(r, i, ang, R, size, ramp, light, seed, t0, up, tip, stays=54, name="Slab", looks=3):
    """A plate of ground that jumps, tips outward, lies there and sinks."""
    q1 = q_axis("y", -math.degrees(ang) + 90)

    def way(f):
        g = f - t0
        if g < 0 or g > stays:
            return None
        rise = math.sin(math.pi * g / 17.0) if g < 17 else 0.0
        lies, sink = min(1.0, g / 9.0), ease(stays - 18, stays, g)
        far = R + 9.0 * lies
        return (np.array((far * math.cos(ang), -size[1] * 0.35 + up * rise + 5.0 * lies - 16 * sink, far * math.sin(ang))),
                q_mul(q1, q_axis("x", tip * lies * (0.7 + 0.5 * rise))), 1.0)
    r.block("%s%d" % (name, i + 1), size, chunk(ramp, seed + i % looks, -0.14, 0.05, 0.12, 0.18, light, 0.0), way, like="%s%d" % (name, i % looks + 1) if i >= looks else None)


def rolling(r, n, ramp, seed, late, hot=None, reach=(6.0, 7.4), big=(0.62, 1.0), life=(34, 48), size=0.60, name="Puff", y=13):
    """A ring of dust that rolls away over the grass."""
    books = [smoke(ramp, seed + 5 * k, size, 4 + k, hot) for k in range(2)]
    for i, ang in enumerate(ring_of(n, seed + 1, 0.2)):
        v, l = rnd(i, seed + 2, *reach), int(rnd(i, seed + 3, *life))
        r.sprite("%s%d" % (name, i + 1), books[i % 2], drifts((14 * math.cos(ang), y, 14 * math.sin(ang)), (v * math.cos(ang), 0.3, v * math.sin(ang)), seed + 4 + i, late + 1, l,
                 rnd(i, seed + 5, *big), 0.115, 0.16), stage(late + 1, l, (0.10, 0.40, 0.58, 0.74, 0.88)), like="%s%d" % (name, i % 2 + 1) if i > 1 else None)


def quake(name="Quake", ramp=ROCK, light=HOT, dusts=SMOKE, big=1.0, late=4, slabs=9, dark=None):
    """Cracks run out from his feet with fire in them, slabs jump and tilt, a ring of dust rolls away over the grass."""
    r = Rig(name, 84, ground=True, seed=161)
    fine = 40 if big <= 1.2 else 26
    times = [late, late + 2, late + 4, late + 7, late + 11, late + 16, late + 23, late + 32, late + 42, late + 52]
    cr = branches(8, 651, 0.95, 1.40, big)
    pics = []
    for t in times:
        f = t - late
        a = Art(3.0 * big, 3.0 * big, fine)
        run, q = min(1.0, 0.35 + f / 6.0), max(0.0, (f - 8) / 50.0)
        left = run * (1 - 0.6 * max(0.0, q - 0.35) / 0.65)
        for hot in (0, 1):
            for ln, w in cr:
                n = max(2, int(round((len(ln) - 1) * left)) + 1)
                if not hot:
                    a.line(ln[:n], w * (1 - 0.4 * q) + 0.035, 0.030, 0.0, dark if dark is not None else ramp)
                elif q < 0.9:
                    a.line(ln[:n], w * 0.72 * (1 - 0.7 * q), 0.012, max(0.10, 0.98 - 1.05 * q), light)
        pics.append(a)
    r.draw(pics, times, late + 62, name="Cracks", flat=True, dense=fine, y=1.0)
    r.breaks = late + 62
    for i, ang in enumerate(ring_of(slabs, 661)):
        R = rnd(i, 662, 34, 56) * big
        size = tuple(int(round(v * big)) for v in ((24, 9, 18), (18, 8, 20), (16, 10, 14))[i % 3])
        slab(r, i, ang, R, size, ramp, light, 665, late + int(R / 20), rnd(i, 663, 18, 32) * big, rnd(i, 664, 26, 52))
    rolling(r, 12, dusts, 671, late, light)
    return r


def furrow(name="Furrow", ramp=ROCK, light=HOT, dusts=SMOKE, dark=None):
    """The edge went through him into the ground: a cut runs on along its way with heat in it that cools, and throws up its lips clod after clod."""
    r = Rig(name, 78, ground=True, seed=171)
    late, x0, x1 = 2, -0.95, 1.75
    times = [late, late + 2, late + 4, late + 6, late + 9, late + 13, late + 19, late + 27, late + 37, late + 47]
    pics = []
    for t in times:
        f = t - late
        a = Art(3.9, 0.95, 40)
        head, q = x0 + (x1 - x0) * min(1.0, 0.30 + f / 7.0), max(0.0, (f - 8) / 46.0)
        p = np.clip((a.X - x0) / max(0.1, head - x0), 0, 1)
        body_ = np.clip(p / 0.16, 0, 1) ** 0.7 * np.clip((1 - p) / 0.45, 0, 1) ** 0.7
        mid = 0.05 * np.sin(4.1 * a.X) + 0.02 * np.sin(11 * a.X)
        w = 0.155 * body_ * (1 - 0.45 * q) + 0.022 * (noise(a.px, a.py, 3, 172) - 0.5) * (body_ > 0.1)
        y = a.Y - mid
        on = (a.X > x0) & (a.X < head)
        lip = on & (np.abs(y) <= w + 0.060) & (w > 0.02)
        a.lay(lip, np.where(y > 0, 0.66, 0.34) + 0.12 * (noise(a.px, a.py, 2.4, 173) - 0.5) - 0.18 * q, ramp)
        a.lay(on & (np.abs(y) <= w) & (w > 0.02), 0.0, dark if dark is not None else ramp)
        if q < 0.92:
            a.lay(on & (np.abs(y) <= w * 0.56 * (1 - 0.7 * q)) & (w > 0.03), np.clip(1.0 - 1.05 * q - 0.15 * np.abs(y) / 0.05, 0.1, 1), light)
        a.cut(a.on & (noise(a.px, a.py, 3, 174) < 1.4 * max(0.0, q - 0.62)))
        pics.append(a)
    r.draw(pics, times, late + 56, name="Cut", flat=True, dense=40, y=1.0)
    r.breaks = late + 56
    for i in range(14):
        side, x = (1 if rnd(i, 184, 0, 1) < 0.62 else -1), (x0 + 0.15 + (x1 - x0 - 0.40) * (i + rnd(i, 185, 0.1, 0.9)) / 14) * PX
        size = ((17, 9, 12), (9, 7, 10), (13, 10, 9), (7, 6, 7))[i % 4]
        slab(r, i, side * math.pi / 2, rnd(i, 186, 7, 17), size, SOIL, light, 175, late + int(7 * (x / PX - x0) / (x1 - x0)), rnd(i, 176, 12, 34), rnd(i, 177, 20, 78), int(rnd(i, 187, 40, 54)), "Clod", 4)
        moved, yaw = r.pieces[-1]["way"], q_axis("y", rnd(i, 188, -50, 50))

        def way(f, moved=moved, x=x, yaw=yaw, i=i):
            got = moved(f)
            return None if got is None else (got[0] + np.array((x + 0.10 * (f - late) * rnd(i, 189, -1, 1), 0, 0)), q_mul(yaw, got[1]), got[2])
        r.pieces[-1]["way"] = way
    books = [smoke(dusts, 178 + 5 * k, 0.54, 4 + k, light) for k in range(2)]
    for i in range(8):
        side, x = (1 if i % 2 else -1), (x0 + (x1 - x0) * (i + 0.6) / 8) * PX
        t0, l = late + 1 + int(7 * (i + 0.5) / 8), int(rnd(i, 180, 30, 42))
        r.sprite("Puff%d" % (i + 1), books[i % 2], drifts((x, 13, side * 9), (1.3, 0.5, side * rnd(i, 181, 2.2, 3.6)), 182 + i, t0, l, rnd(i, 183, 0.55, 0.90), 0.13, 0.16),
                 stage(t0, l, (0.10, 0.40, 0.58, 0.74, 0.88)), like="Puff%d" % (i % 2 + 1) if i > 1 else None)
    return r


def blaze(name="Blaze", light=HOT, ash=SOOT, big=1.0, flames=13):
    """The ground is scorched in a star that goes on glowing, and a ring of flames runs out over it and burns down."""
    r = Rig(name, 86, ground=True, seed=191)
    late = 3
    times = [late, late + 3, late + 6, late + 10, late + 16, late + 24, late + 34, late + 46, late + 58]
    cr = branches(9, 701, 0.70, 1.15, big, 5, 0.09, 0.050, 0.30)
    pics = []
    for t in times:
        f = t - late
        a = Art(2.9 * big, 2.9 * big, 40)
        run, q = min(1.0, 0.45 + f / 8.0), max(0.0, (f - 6) / 62.0)
        d, ang = a.polar()
        edge = big * run * (0.86 + 0.30 * np.sin(9 * ang + 1.3) * (0.6 + 0.4 * np.sin(4 * ang)) + 0.16 * (noise(a.px, a.py, 4, 702) - 0.5))
        a.lay(d < edge, 0.06 + 0.16 * noise(a.px, a.py, 2.6, 703) + 0.10 * (d / big) - 0.02 * (d < 0.4), ash)
        a.cut(a.on & (noise(a.px, a.py, 2.2, 704) < 0.72 * np.clip((d / np.maximum(edge, 0.01) - 0.70) / 0.30, 0, 1)))
        glow = np.clip(1.02 - 1.15 * d / (big * (0.55 + 0.45 * run)) - 1.2 * q + 0.35 * (noise(a.px, a.py, 3.2, 705) - 0.5), 0, 1)
        a.lay((glow > 0.30) & a.on, glow, light, 7)
        for ln, w in cr:
            n = max(2, int(round((len(ln) - 1) * run)) + 1)
            if q < 0.95:
                a.line(ln[:n], w * (1 - 0.6 * q), 0.012, max(0.18, 1.0 - 0.95 * q), light)
        a.cut(a.on & (noise(a.px, a.py, 3, 706) < 1.5 * max(0.0, q - 0.55)))
        pics.append(a)
    r.draw(pics, times, late + 72, name="Scorch", flat=True, dense=40, y=1.0, big=lambda f: 1.0)
    r.breaks = late + 72
    kinds = [H.tongue(22, 38, salt=2 + 3 * k, hot=1.0, bend=0.05 * (k - 0.5)) for k in range(2)]
    n = len(kinds[0])
    for i, ang in enumerate(ring_of(flames, 711, 0.25)):
        far, l, t0 = rnd(i, 712, 58, 82) * big, int(rnd(i, 713, 40, 58)), late + 1 + i % 3
        tall = rnd(i, 714, 0.85, 1.30)

        def way(f, ang=ang, far=far, l=l, t0=t0, tall=tall):
            g = f - t0
            if g < 0 or g >= l:
                return None
            R = 16 + (far - 16) * out(g / 26.0, 2.2) if g < 26 else far
            k = min(1.0, 0.45 + g / 7.0) * (1 - ease(l * 0.55, l, g) * 0.92)
            return np.array((R * math.cos(ang), 27 * k * tall - 2, R * math.sin(ang))), 0.0, (max(0.05, 0.45 + 0.55 * k) * (0.9 if k > 0.3 else k * 3), max(0.05, k * tall), 1.0)
        r.sprite("Flame%d" % (i + 1), kinds[i % 2], way, lambda f, i=i: ((f + 2 * i) // 3) % n, like="Flame%d" % (i % 2 + 1) if i > 1 else None, glow=True, dense=40)
    for i, ang in enumerate(ring_of(8, 721)):
        r.block("Ember%d" % (i + 1), (5, 5, 5), ember(light, i % 2, 0.78, 0.40), rolls((rnd(i, 722, 20, 60) * math.cos(ang), 10, 44 * math.sin(ang)), (0.5 * math.cos(ang), rnd(i, 723, 1.1, 2.0), 0.4 * math.sin(ang)),
                724 + i, late + 4 + 2 * i, 46, 1.0, 0.02, 0.02, 4.0), like="Ember%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    return r


def rime_ring(name="Rime_Ring", ramp=ICE, big=1.0, spikes=10, patch=None):
    """Rime runs out over the ground in ferns, and one after another, round him, crystals break up out of it, stand and shatter."""
    r = Rig(name, 88, ground=True, seed=201)
    late = 2
    patch = ramp if patch is None else patch
    times = [late, late + 2, late + 5, late + 9, late + 14, late + 26, late + 42, late + 54, late + 66]
    pics = []
    for t in times:
        f = t - late
        a = Art(3.0 * big, 3.0 * big, 40)
        run, q = min(1.0, 0.35 + f / 10.0), max(0.0, (f - 34) / 40.0)
        d, ang = a.polar()
        R = 1.18 * big * run
        frost = noise(a.px, a.py, 3.0, 731) * 0.6 + noise(a.px, a.py, 7.0, 732) * 0.4
        a.lay((d < R) & (frost > 0.28 + 0.62 * (d / R) ** 2 + 0.5 * q), 0.70 + 0.25 * (frost - 0.4), patch)
        for k in range(9):
            b = TAU * (k + rnd(k, 733, -0.2, 0.2)) / 9
            L = R * rnd(k, 734, 0.92, 1.18) * (1 - 0.3 * q)
            a.line([(0.10 * math.cos(b), 0.10 * math.sin(b)), (L * math.cos(b), L * math.sin(b))], 0.040, 0.014, 0.98 - 0.35 * q, patch, rim=1)
            for m in range(1, 6):
                far = L * m / 6.0
                for sd in (-1, 1):
                    c, l = b + sd * 0.95, 0.26 * big * (1.15 - m / 6.0) * run
                    x, y = far * math.cos(b), far * math.sin(b)
                    a.line([(x, y), (x + l * math.cos(c), y + l * math.sin(c))], 0.024, 0.012, 0.92 - 0.35 * q, patch)
        a.cut(a.on & (noise(a.px, a.py, 2.6, 735) < 1.1 * q))
        pics.append(a)
    r.draw(pics, times, late + 74, name="Rime", flat=True, dense=40, y=1.0)
    r.breaks = 46
    for i, ang in enumerate(ring_of(spikes, 741, 0.25)):
        R, long, thick = rnd(i, 742, 42, 66) * big, rnd(i, 743, 34, 62) * big, rnd(i, 744, 13, 19) * big
        crystal(r, "Spike%d_" % (i + 1), (0.45 * math.cos(ang), 1.0, 0.45 * math.sin(ang)), long, thick, ramp, 745 + 5 * i, late + 2 + (3 * i) % 11, 44 + (5 * i) % 9, 80,
                (R * math.cos(ang), 0, R * math.sin(ang)), 1.14, 1.8, -0.04)
    return r


def void_ring(name="Void_Ring", ramp=VOID, stone=OBSID, big=1.0, shards=12):
    """The ground under him goes black and its edge burns; splinters rise from it, hang, and are pulled down into it as it shuts."""
    r = Rig(name, 84, ground=True, seed=211)
    late = 2
    times = [late, late + 2, late + 4, late + 7, late + 13, late + 21, late + 30, late + 39, late + 48, late + 56, late + 63]
    wide = (0.40, 0.80, 1.10, 1.24, 1.18, 1.24, 1.18, 1.05, 0.78, 0.46, 0.16)
    pics = []
    for i, t in enumerate(times):
        a = Art(3.2 * big, 3.2 * big, 40)
        w = wide[i] * big
        hole(a, w, w, 0.0, salt=3 + 0.5 * i, stars=0.8, rim=0.12 if w > 0.5 else 0.2, ragged=0.14, ramp=ramp)
        if 1 <= i <= 6:
            drawn_in(a, 11, (i - 1) / 6.0, 751 + i, far=1.55 * big, near=1.2 * w, ramp=ramp, squash=1.0, wide=0.030)
        pics.append(a)
    r.draw(pics, times, late + 68, name="Pool", flat=True, dense=40, y=1.0)
    r.breaks = late + 56
    for i, ang in enumerate(ring_of(shards, 761)):
        size = ((7, 17, 6), (9, 12, 8), (5, 21, 5))[i % 3]
        R, high, t0 = rnd(i, 762, 34, 74) * big, rnd(i, 763, 20, 62) * big, late + 3 + i % 5
        turn_, spin = rnd(i, 764, 0, 360), rnd(i, 765, -2.2, 2.2)

        def way(f, ang=ang, R=R, high=high, t0=t0, turn_=turn_, spin=spin, i=i):
            g = f - t0
            if g < 0 or g > 60:
                return None
            up, down = out(min(1.0, g / 13.0), 2.4), ease(36, 60, g)
            b = ang + 0.010 * g + 1.6 * down * down
            r_ = R * (1 - 0.88 * down ** 1.5)
            y = -8 + (high + 8 + 3.0 * math.sin(0.16 * g + i)) * up * (1 - down ** 2.2)
            return np.array((r_ * math.cos(b), y, r_ * math.sin(b))), q_mul(q_axis("y", turn_ + spin * g), q_axis("z", 14 * math.sin(0.11 * g + i) + 60 * down)), 1.0 - 0.45 * down
        r.block("Shard%d" % (i + 1), size, chunk(stone, 766 + i % 3, 0.02, 0.05, 0.10, 0.24, ramp, 0.0), way, like="Shard%d" % (i % 3 + 1) if i > 2 else None)
    return r


def bog(name="Bog", ramp=MOSS, big=1.0, bubbles=13):
    """A sour pool spreads under him; bubbles swell on it and pop, one here, one there, until it soaks away."""
    r = Rig(name, 88, ground=True, seed=221)
    fine = 40 if big <= 1.2 else 24
    late = 3
    times = [late, late + 3, late + 6, late + 10, late + 18, late + 28, late + 40, late + 52, late + 63]
    pics = []
    for i, t in enumerate(times):
        f = t - late
        a = Art(3.1 * big, 3.1 * big, fine)
        run, q = out(min(1.0, 0.28 + f / 12.0), 1.8), max(0.0, (f - 38) / 40.0)
        d, ang = a.polar()
        edge = big * run * (0.92 + 0.13 * np.sin(5 * ang + 0.7) + 0.09 * np.sin(8 * ang - 1.1) + 0.02 * np.sin(3 * ang + 0.3 * i)) * (1 - 0.45 * q)
        m = d < edge
        for k in range(10):
            b = TAU * (k + rnd(k, 771, -0.3, 0.3)) / 10
            far = big * rnd(k, 772, 1.05, 1.42) * run
            m |= a.disc(far * math.cos(b), far * math.sin(b), big * rnd(k, 773, 0.05, 0.12) * (1 - q))
        deep = ndimage.distance_transform_edt(m) * a.one
        a.lay(m, np.clip(0.54 - 0.55 * deep, 0.14, 0.6) + 0.07 * np.sin(9 * d - 0.35 * t) * (deep > 0.12), ramp)
        lit = m & (deep > 0.045) & (deep < 0.115) & (a.Y > 0.05) & (np.sin(6 * ang + 0.5) > -0.55)
        a.lay(lit, 0.92 - 0.2 * q, ramp)
        a.rim(ramp, 0.0, 2 if q < 0.5 else 1, of=m)
        a.cut(a.on & (noise(a.px, a.py, 3, 774) < 1.3 * max(0.0, q - 0.35)))
        pics.append(a)
    r.draw(pics, times, late + 74, name="Pool", flat=True, dense=fine, y=1.0)
    r.breaks = late + 66
    for i in range(bubbles):
        ang, R, z = spread(bubbles, (i * 5) % bubbles, 781), rnd(i, 782, 18, 60) * big, int((13, 10, 16)[i % 3] * big ** 0.7)
        t0, l = late + 4 + int(47 * i / bubbles), int(rnd(i, 783, 17, 26))

        def way(f, ang=ang, R=R, t0=t0, l=l, z=z):
            g = f - t0
            if g < 0 or g > l:
                return None
            k = out(min(1.0, g / (l * 0.8)), 1.6)
            pop = max(0.0, (g - l + 3) / 3.0)
            return (np.array((R * math.cos(ang), z * (0.55 * k - 0.35) + 5 * k, R * math.sin(ang))), q_axis("y", 40.0 * i),
                    (max(0.05, k * (1 + 0.45 * pop)), max(0.05, k * (1.05 - 0.75 * pop)), max(0.05, k * (1 + 0.45 * pop))))
        r.block("Bubble%d" % (i + 1), (z, z, z), bubble(ramp, i % 3, 0.10), way, like="Bubble%d" % (i % 3 + 1) if i > 2 else None, glow=True)
    drops(r, 9, (0, 10, 0), 791, ramp, t0=late, speed=(2.4, 4.0), up=(2.4, 4.8), life=38, floor=0)
    return r


def halo(name="Halo", ramp=LIGHT, how="sun", late=2, big=1.0):
    """Light runs out over the ground in a broad ring, and what stands up along it, one after another round, is its own: the sun's petals, signs, or
    lightning."""
    r = Rig(name, 78, ground=True, seed=231)
    times = [late, late + 2, late + 4, late + 7, late + 11, late + 16, late + 23, late + 32, late + 42]
    pics = []
    for i, t in enumerate(times):
        f = t - late
        a = Art(3.4 * big, 3.4 * big, 40)
        p, q = min(1.0, f / 16.0), max(0.0, (f - 14) / 36.0)
        d, ang = a.polar()
        R = big * (0.42 + 1.06 * out(p, 2.4))
        if how == "sun":                                                        # long and short rays, each with a pale spine
            for k in range(18):
                b = TAU * k / 18 + 0.05 * i
                near, far = R * (0.30 + 0.46 * p), R * (0.98 if k % 2 else 0.80)
                along, off = a.X * math.cos(b) + a.Y * math.sin(b), -a.X * math.sin(b) + a.Y * math.cos(b)
                u = np.clip((along - near) / max(0.05, far - near), 0, 1)
                w = (0.115 if k % 2 else 0.080) * big * (1 - 0.65 * q) * (1 - u) ** 0.8
                m = (along > near) & (along < far) & (np.abs(off) < w)
                a.under(m, 0.94 - 0.42 * u - 0.45 * np.abs(off) / np.maximum(w, 1e-3) * 0.5 - 0.35 * q, ramp)
        elif how == "signs":
            a.under(a.ring(0, 0, 0.56 * R, 0.060), 0.62 - 0.3 * q, ramp)
            a.under(a.ring(0, 0, 0.56 * R, 0.022), 0.95 - 0.3 * q, ramp)
            for k in range(24):
                b = TAU * k / 24 + 0.16 * p
                far = (0.13 if k % 3 else 0.24) * R
                a.under(a.stroke(0.60 * R * math.cos(b), 0.60 * R * math.sin(b), (0.60 * R + far) * math.cos(b), (0.60 * R + far) * math.sin(b), 0.030, 0.018), 0.74 - 0.4 * q, ramp)
        else:
            on = (1, 1, 1, 0, 1, 1, 0, 1, 0)[i]
            for ln, w in branches(7, 801 + 7 * i, 1.0, 1.5, big, 7, 0.16, 0.060, 0.50):
                n = max(2, int(round((len(ln) - 1) * min(1.0, 0.4 + p * 1.4))) + 1)
                if on:
                    a.line(ln[:n], w * 1.5 * (1 - 0.6 * q), 0.020, 0.52 - 0.2 * q, ramp)
                    a.line(ln[:n], w * 0.7 * (1 - 0.6 * q), 0.012, 0.98 - 0.3 * q, ramp)
        thick = 0.17 * big * (1 - 0.70 * q)
        whole = np.abs((ang / TAU * 14 + 0.1 * i) % 1.0 - 0.5) < 0.5 - 0.44 * q
        m = a.ring(0, 0, R, thick) & whole
        a.lay(m, np.clip(0.98 - 0.52 * np.abs(d - R) / max(0.02, thick / 2), 0.3, 1) - 0.34 * q, ramp)
        if f <= 4:
            m = d < (0.44, 0.38, 0.26)[min(2, i)] * big
            a.lay(m, np.clip(1.02 - 0.5 * d / 0.44, 0, 1), ramp)
        a.rim(ramp, 0.06, 1)
        a.cut(a.on & (noise(a.px, a.py, 3, 802) < 1.2 * max(0.0, q - 0.5)))
        pics.append(a)
    r.draw(pics, times, late + 50, name="Light", flat=True, dense=40, y=1.0)
    r.breaks = late + 48
    if how == "sun":                                                            # petals of it, in blocks, open round him like a flower and let go
        for i in range(11):
            ang = TAU * (i + 0.5) / 11
            size, t0 = ((14, 36, 5), (11, 27, 5))[i % 2], late + 5 + (i * 4) % 11

            def way(f, ang=ang, size=size, t0=t0):
                g = f - t0
                if g < 0 or g > 52:
                    return None
                up, gone = out(min(1.0, g / 6.0), 2.6) * (1 + 0.14 * math.sin(math.pi * min(1.0, g / 11.0))), ease(26, 52, g)
                R_ = (66 + 20 * gone) * big
                return (np.array((R_ * math.cos(ang), size[1] * (0.60 * up - 0.12) + 34 * gone * gone, R_ * math.sin(ang))),
                        q_mul(q_mul(q_axis("y", -math.degrees(ang) + 90 + 70 * gone), q_axis("x", 26 * up + 30 * gone)), q_axis("z", 20 * gone)), (1.0 - 0.6 * gone, max(0.05, up * (1 - 0.7 * gone)), 1.0))
            r.block("Petal%d" % (i + 1), size, gem(ramp, 803 + i % 2, -0.10, 0.18), way, like="Petal%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    elif how == "signs":                                                        # eight signs lift off the ring, face the eye, turn over once and go out
        pics = []
        for k in range(3):
            a = Art(0.62, 0.62, 48)
            m = np.abs(np.abs(a.X) + np.abs(a.Y) - 0.21) < 0.045
            if k == 0:
                m |= a.stroke(0, -0.10, 0, 0.10, 0.030, 0.030)
            elif k == 1:
                m |= a.disc(0, 0, 0.060)
            else:
                m |= a.stroke(-0.09, 0, 0.09, 0, 0.030, 0.030)
            for c in range(4):
                b = TAU * c / 4
                m |= a.stroke(0.24 * math.cos(b), 0.24 * math.sin(b), 0.29 * math.cos(b), 0.29 * math.sin(b), 0.030, 0.012)
            wide_ = a.grown(m, 2)
            a.lay(wide_, 0.40, ramp)
            a.lay(m, 0.92, ramp)
            a.rim(ramp, 0.05, 1, of=wide_)
            pics.append(a)
        for i in range(9):
            ang, t0 = TAU * i / 9 + 0.2, late + 4 + (i * 5) % 12

            def way(f, ang=ang, t0=t0):
                g = f - t0
                if g < 0 or g > 50:
                    return None
                up, gone = out(min(1.0, g / 9.0), 2.2), ease(34, 50, g)
                k = min(1.0, 0.3 + g / 6.0) * (1 - 0.85 * gone)
                b = ang + 0.012 * g
                return np.array((84 * big * math.cos(b), 8 + 34 * up + 0.35 * g, 84 * big * math.sin(b))), 0.0, (max(0.05, k * abs(math.cos(math.pi * ease(12, 24, g)))), max(0.05, k), 1.0)
            r.sprite("Sign%d" % (i + 1), pics, way, lambda f, i=i: i % 3, like="Sign1" if i else None, glow=True)
    else:                                                                       # small bolts stand up out of it, go out, stand up somewhere else
        pics = []
        for k in range(4):
            a = Art(0.60, 1.05, 48)
            ln = zigzag(0.0, -0.50, rnd(k, 806, -0.12, 0.12), 0.48, 6, 0.15, 807 + k)
            a.line(ln, 0.095, 0.030, 0.42, ramp)
            a.line(ln, 0.042, 0.014, 1.0, ramp)
            q_ = ln[3]
            a.line(zigzag(q_[0], q_[1], q_[0] + 0.20 * (1 if k % 2 else -1), q_[1] + 0.22, 3, 0.05, 811 + k), 0.032, 0.012, 0.9, ramp)
            a.rim(ramp, 0.05, 1)
            pics.append(a)
        for i in range(9):
            ang, t0 = TAU * i / 9 + 0.3, late + 3 + (i * 5) % 13

            def way(f, ang=ang, t0=t0, i=i):
                g = f - t0
                if g < 0 or g > 34 or 7 <= g < 13 or 20 <= g < 25:
                    return None
                hop = 0.0 if g < 13 else 0.22 if g < 25 else -0.18
                k = rnd(i + int(g // 7), 812, 0.75, 1.15) * (1 - 0.5 * ease(24, 34, g))
                return np.array((82 * big * math.cos(ang + hop), 30 * k, 82 * big * math.sin(ang + hop))), 0.0, k
            r.sprite("Bolt%d" % (i + 1), pics, way, lambda f, i=i: (f // 3 + i) % 4, like="Bolt1" if i else None, glow=True)
    return r


def dust_ring(name="Dust_Ring", dusts=SMOKE, ramp=ROCK, big=1.0):
    """A plain hard blow: the dust under his feet jumps and rolls away in a ring, small stones hop after it."""
    r = Rig(name, 66, ground=True, seed=241)
    late = 2
    times = [late, late + 2, late + 4, late + 7, late + 11, late + 16]
    pics = []
    for i, t in enumerate(times):                                               # the push itself, a broken line that runs ahead of the dust
        a = Art(3.0 * big, 3.0 * big, 40)
        p = (t - late) / 20.0
        d, ang = a.polar()
        m = a.ring(0, 0, big * (0.45 + 0.95 * out(p, 1.8)), 0.075 * (1 - 0.8 * p)) & (np.abs((ang / TAU * 11 + 0.2 * np.sin(3 * ang)) % 1.0 - 0.5) < 0.42 - 0.36 * p)
        a.lay(m, 0.92 - 0.3 * p, dusts)
        a.rim(dusts, 0.12, 1)
        pics.append(a)
    r.draw(pics, times, late + 21, name="Push", flat=True, dense=40, y=1.0)
    rolling(r, 13, dusts, 811, late - 1, None, (6.4, 7.8), (0.62, 0.96), (32, 46))
    r.breaks = late + 40
    for i, ang in enumerate(ring_of(10, 821)):
        z = (9, 7, 6)[i % 3]
        v = rnd(i, 822, 1.9, 3.2)
        r.block("Stone%d" % (i + 1), (z, z - 1, z), chunk(ramp, 823 + i % 3, 0.02), thrown((26 * math.cos(ang), 6, 26 * math.sin(ang)), (v * math.cos(ang), rnd(i, 824, 2.8, 4.6), v * math.sin(ang)),
                825 + i, late + i % 3, 48, floor=0), like="Stone%d" % (i % 3 + 1) if i > 2 else None)
    return r


# every landing by its name: the first group is struck by both sides (the band's way, and by twins the enemies'), the rest by one
ALL = {
    "Blunt_Blow": blunt, "Earth_Hit": earth, "Blade_Slash": blade, "Claw_Swipe": claw, "Bite": bite, "Ice_Impact": ice, "Light_Hit": light, "Great_Blade": lambda: great_blade(False),
    "Crit": crit,
    # the band's own
    "Light_Touch": light_touch, "Great_Slash": great_slash, "Shield_Blow": shield_blow,
    # iron, stone, wood and fists
    "Axe_Chop": lambda: axe(True), "Iron_Blow": lambda: iron(True), "Pick_Point": pick, "Ram": ram, "Boot": boot, "Door_Slam": door, "Spear_Hit": spear, "Big_Fist": fist,
    "Stone_Hit": lambda: earth(True, "Stone_Hit", None), "Sand_Burst": sand,
    "Rot_Fist": lambda: fist(name="Rot_Fist", ramp=ROT, up=-0.10, light=MOSS, bits=MOSS), "Stone_Fist": lambda: fist(name="Stone_Fist", ramp=ROCK, up=-0.12, dusts=SMOKE, light=HOT, big=1.2, crumbs=6),
    "Iron_Fist": lambda: fist(name="Iron_Fist", ramp=IRON, up=-0.30, light=HOT, big=1.15, seam=HOT),
    # fire
    "Fire_Spray": fire_spray, "Bomb_Blast": bomb,
    # the wild
    "Root_Lash": lambda: lash("Root_Lash", WOOD, HOT, 53, bits=LEAF, knobs=thorned, bark=True, up=-0.14, thick=0.19), "Thorn_Rake": thorn_rake,
    "Tongue_Lash": lambda: lash("Tongue_Lash", FLESH, HOT, 57, bits=SILK, wet=True, thick=0.23, glow_bits=True, bit_shape=((5, 7, 5), (7, 7, 7), (4, 5, 4)), line=tongue_line,
                                heads=[0.42, 0.86, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.80, 0.34, 0, 0]),
    "Web_Snare": web, "Venom_Bite": venom_bite, "Spore_Pop": spore_pop,
    # the dead
    "Cold_Hand": cold_hand, "Grave_Hand": lambda: cold_hand(True, "Grave_Hand", BONE, -0.16, VOID, VOID, True),
    "Numb_Claw": lambda: claw(True, "Numb_Claw", SOUL, SOUL), "Rot_Bite": lambda: bite(True, "Rot_Bite", WOOD, MOSS, MOSS, drops=MOSS),
    # the void
    "Void_Tear": void_tear, "Void_Lash": lambda: lash("Void_Lash", OBSID, VOID, 51, bits=OBSID, knobs=suckers), "Eruption": eruption,
    "Void_Claw": lambda: claw(True, "Void_Claw", VOID, OBSID), "Void_Nip": lambda: bite(True, "Void_Nip", OBSID, VOID, VOID, tip=VOID, drops=VOID),
    "Void_Club": lambda: blunt(True, "Void_Club", VOID, 1.0, OBSID), "Fiend_Slash": lambda: blade(True, "Fiend_Slash", MOSS, VOID),
    "Green_Blade": lambda: great_blade(name="Green_Blade", ramp=OBSID, mark=MOSS), "Void_Stomp": lambda: earth(True, "Void_Stomp", VOID),
    # what a heavy blow does to the ground under him
    "Quake": quake, "Furrow": furrow, "Blaze": blaze, "Rime_Ring": rime_ring, "Void_Ring": void_ring, "Bog": bog, "Halo": halo,
    "Signs": lambda: halo("Signs", ARC, "signs"), "Forks": lambda: halo("Forks", STORM, "forks"), "Dust_Ring": dust_ring}


# ------------------------------------------------------------------------------------------------ the pack's files
# name -> what it is, as props.json says it. twin: it is struck from both sides (the band's way, and the enemies'); everything else looks
# the same from both or is struck by one side only (its rig says which: foe).
TWINS = ("Blunt_Blow", "Blade_Slash", "Claw_Swipe", "Furrow", "Crit")
WHAT = {
    "Blunt_Blow": "A club, a fist: a hard knock with fat marks that jump off it, three bent waves that run on ahead, dust in clumps and splinters.",
    "Earth_Hit": "Earth: a boulder in blocks that goes white along its cracks and flies apart; dust; hot cracks that dull.",
    "Stone_Hit": "A thrown stone, a stomp: the boulder without fire in it.",
    "Blade_Slash": "A blade: a crescent of steel comes down across him and breaks into slivers; the cut glows and cools; sparks.",
    "Claw_Swipe": "Claws: four gashes torn open one after another, white, then red as they close.",
    "Bite": "A bite: two jaws snap shut on him, a white line where the teeth meet, and the holes they leave.",
    "Ice_Impact": "Ice: a crown of crystals in blocks punches out round him, stands in a ring of light and breaks; a flower of rime stays a moment.",
    "Light_Hit": "Light: a shaft of gold comes down, a sun opens where it touches him, its petals sail off.",
    "Light_Touch": "The Healer's plain blow: a small sun with rays cut like plates, and gold petals.",
    "Great_Slash": "A great sword: a crescent as wide as two men goes round him level; sparks run off its end.",
    "Shield_Blow": "A shield, iron with a gold boss, stops dead in his face and rings.",
    "Axe_Chop": "An axe: a broad edge of steel falls from over his head, bites and is stopped; the split glows and closes.",
    "Great_Blade": "An executioner's cut: a sword taller than he is falls through him to the ground, and the light it cut slides apart.",
    "Green_Blade": "The Fiend's executioner's cut: a black sword, its light sour green.",
    "Fiend_Slash": "The Fiend's sword: a sour green crescent, a violet cut.",
    "Void_Tear": "The void: a slit cut in the air, and he stands before a hole with a burning edge; black splinters hang and are pulled in; it folds shut.",
    "Cold_Hand": "A ghost's hand of ice closes round him, cracks and falls off in pieces; four bars of rime stay.",
    "Grave_Hand": "A hand of old bone closes round him out of a violet haze and falls to pieces.",
    "Void_Lash": "A tentacle comes over in a bow, cracks across him and is drawn back; a violet welt.",
    "Root_Lash": "A thorned root comes over in a bow, cracks across him and is drawn back.",
    "Tongue_Lash": "The end of a long wet tongue slaps on him and curls round him, spit flies, and it is drawn back.",
    "Ram": "A horn, a hard head, a whole beast: three wedges drive through, dust is flung to both sides, stars.",
    "Iron_Blow": "Iron: a white cross of light that rings in bows to both sides, a shower of sparks, iron chips.",
    "Iron_Fist": "A fist of iron with fire in its seams is driven into him.",
    "Big_Fist": "A huge fist is driven into him, knuckles first.",
    "Stone_Fist": "A fist of stone is driven into him and goes to pieces.",
    "Pick_Point": "A pick: one hard spike goes in and out behind; five cracks, stone that jumps back.",
    "Web_Snare": "A web is thrown over him: threads shoot out, the net draws tight and lets go thread by thread; knots of silk.",
    "Thorn_Rake": "Three thorned vines are dragged across him; red scratches, leaves and thorns.",
    "Venom_Bite": "Two long fangs come down; a sour green pops round them, and the two holes go on dripping.",
    "Rot_Bite": "Teeth gone brown in a green jaw; what they leave is sour.",
    "Void_Nip": "A small black jaw with a violet edge snaps.",
    "Void_Claw": "Black claws: four violet gashes and splinters of black block.",
    "Numb_Claw": "A dead hand's claws: four gashes as pale and cold as the moon.",
    "Void_Club": "A club with something in it: the knock and its waves in violet, black splinters.",
    "Spore_Pop": "Spores: a round sour pop, clumps of haze, drops that go on hanging.",
    "Bomb_Blast": "A lit bomb: a white ball in a black ring, fire that swells and tears, black smoke, the iron shell in pieces.",
    "Boot": "A kick: the sole of a boot, nails and all, stamped on him.",
    "Door_Slam": "A whole door in his face, that splits into its planks and irons.",
    "Fire_Spray": "A stream of fire washes over him from the side it came from; small flames stay on him.",
    "Sand_Burst": "A handful of sand in his eyes: a fan of grains and a haze.",
    "Spear_Hit": "A thrown spear goes in and stands in him, ringing, till it drops.",
    "Rot_Fist": "A fist of rotten flesh is driven into him, knuckles first; what is in it splashes.",
    "Void_Stomp": "A boulder with violet fire in its cracks, stamped out of the ground, flies apart.",
    "Eruption": "It breaks out of the ground beneath him: clods, dust, and black claws that close over him and sink.",
    "Crit": "What a critical lays over its blow's own landing: a long cut goes through the picture, bright at both its ends, a short one over and under it, plates of gold fly off; the blow itself stays seen between them.",
    "Quake": "What a heavy blow of iron, stone or fists does to the ground: cracks with fire in them, slabs that jump and tilt, a ring of dust that rolls away.",
    "Furrow": "What a heavy blade does to the ground: a cut runs on along its way, glowing, and throws up its lips clod after clod.",
    "Blaze": "What heavy fire does to the ground: a scorched star that goes on glowing, a ring of flames that runs out and burns down.",
    "Rime_Ring": "What heavy cold does to the ground: ferns of rime, crystals that break up out of it round him, stand and shatter.",
    "Void_Ring": "What a heavy blow of the void does to the ground: it goes black with a burning edge; splinters rise, hang, and are pulled in as it shuts.",
    "Bog": "What heavy venom, rot and roots do to the ground: a sour pool, bubbles that swell on it and pop.",
    "Halo": "What a heavy blow of light does to the ground: a sun's rays run out over it, plates of light stand up round him.",
    "Signs": "What a heavy arcane blow does to the ground: a circle of signs runs out, plates of light stand up round him.",
    "Forks": "What a heavy blow of the storm does to the ground: lightning runs out over it, plates of light stand up round him.",
    "Dust_Ring": "What any other heavy blow does to the ground: the dust jumps and rolls away in a ring, small stones hop after it.",
}


def export(props):
    """Every landing here, into the pack and into props.json's table."""
    for name, what in WHAT.items():
        write(ALL[name](), what, props, name in TWINS)


# ------------------------------------------------------------------------------------------------ looked at
_FIGS = {}


def body(kind, tall, faces_right, white=False):
    """A stand-in of ours as tall as the one it stands for."""
    import stand5 as T
    if kind not in _FIGS:
        rig = T.FIGURES[kind]()
        rig.sc.finalize([rig.root])
        atlas, _w, _h = B.pack_atlas([rig.root], width=256)
        model = B.to_json([rig.root])
        ys = np.concatenate([np.asarray(f["verts"])[:, 1] for f in B.flatten(model)])
        _FIGS[kind] = (model, atlas, float(ys.min()), float(ys.max()))
    model, atlas, lo, hi = _FIGS[kind]
    faces = B.flatten(model)
    for f in faces:
        f["verts"] = np.asarray(f["verts"], float) - (0, lo, 0)
    tex = atlas
    if white:
        tex = atlas.copy()
        tex[..., :3] = 255
    return H.put(faces, (0, 0, 0), 90 if faces_right else -90, tall * PX / (hi - lo)), tex


WHO = {"hero": ("Warrior", (0.23, 0.20, 0.39, 1.89), True), "tank": ("Tank", (0.23, 0.20, 0.39, 1.89), True), "mage": ("Mage", (0.23, 0.20, 0.39, 1.89), True),
       "healer": ("Healer", (0.23, 0.20, 0.39, 1.89), True), "foe": ("tusker", (0.84, 0.21, 0.85, 2.31), False), "rotter": ("rotter", (0.45, 0.14, 0.42, 1.81), False), "small": ("rotter", (0.54, 0.38, 0.67, 1.63), False)}


def at_body(kind, special=False, eye=P.EYE):
    """Where a landing hangs for this one: (size, place, turn)."""
    _k, box, right = WHO[kind]
    if right:                                       # one of the band faces +x: hit_place is written for an enemy
        scale, (x, y, z), turn = P.hit_place(box, (-eye[0], eye[1], eye[2]), special, FRONT / PX, 0.0)
        return scale, (-x, y, z), -turn
    return P.hit_place(box, eye, special, FRONT / PX, 0.0)


BUILT = {}


def built(name):
    if name not in BUILT:
        rig = ALL[name]()
        BUILT[name] = (rig,) + rig.build()
    return BUILT[name]


def scene(names, frame, who="hero", ground="meadow", size=(330, 300), block=90.0, mirror=None, night=False, look=(0, 0.95, 0), reel=0):
    """One moment: landings [(name, frames late)] on a body, on one of the grounds, a block so many pixels wide."""
    kind, box, right = WHO[who]
    lawn, l_atlas = H.floor(ground, 8)
    white = 0 <= frame < 6
    faces, tex = body(kind, box[3], right, white)
    for f in faces:
        f["tex"] = 1
        if white:
            f["shading"] = "fullbright"
    textures = [l_atlas, tex]
    faces += H.put(B.flatten(lawn, texture_id=0))
    for name, late in names:
        rig, model, atlas, clip, n = built(name)
        f = frame - late
        if f < 0 or f > rig.end:
            continue
        flip = right if mirror is None else mirror
        m, c = B.mirrored(model, clip) if flip and not rig.foe else (model, clip)
        mine = B.flatten(m, pose=B.sample_anim(c, f), texture_id=len(textures))
        textures.append(atlas)
        if rig.ground:
            H.put(mine, (0, 0.02, 0), 0)
        else:
            scale, at, turn = at_body(who)
            H.put(mine, at, turn, scale)
        faces += mine
    e, at = np.array(P.EYE, float) * PX + np.array(look, float) * PX, np.array(look, float) * PX
    fov = 2 * math.degrees(math.atan(size[1] / block * PX / 2 / float(np.linalg.norm(e - at))))
    return B.render(faces, textures, tuple(e), tuple(at), size=size, fov=fov, ssaa=2, flat_light=0.42 if night else 0.97, bloom=0.22,
                    bg_top=(26, 30, 60) if night else (120, 176, 232), bg_bottom=(40, 44, 78) if night else (168, 206, 236)).convert("RGB")


OUT = os.environ.get("BLOWS_OUT", "/home/claude/swarm-2026-12-21/y4-blows/out/")
GROUNDS = ("meadow", "earth", "sand", "snow")


def look(names, frames, path, who="hero", grounds=GROUNDS, size=(290, 270), block=90.0, night=False):
    board = Image.new("RGB", ((size[0] + 4) * len(frames), (size[1] + 4) * len(grounds)), (16, 18, 24))
    for g, ground in enumerate(grounds):
        for i, f in enumerate(frames):
            board.paste(scene(names, f, who, ground, size, block, night=night), (i * (size[0] + 4), g * (size[1] + 4)))
            if g == 0:
                P.label(board, (i * (size[0] + 4) + 6, 4), "%.2f s" % (f / 60.0))
    board.save(path)
    print(path, board.size)


def rows(names, frames, path, who="hero", grounds=("meadow", "earth"), size=(250, 240), block=90.0, cols=1):
    """A row a landing, its grounds by turns."""
    board = Image.new("RGB", ((size[0] + 4) * len(frames), (size[1] + 4) * len(names)), (16, 18, 24))
    for k, n in enumerate(names):
        rig = built(n)
        for i, f in enumerate(frames):
            board.paste(scene([(n, 0)], f, who, grounds[k % len(grounds)], size, block), (i * (size[0] + 4), k * (size[1] + 4)))
        P.label(board, (6, k * (size[1] + 4) + 4), n.replace("_", " "))
        print("%-16s %2d nodes, texture %s, %d keys, %d KB" % (n, rig[4], rig[2].shape[1::-1], sum(len(v) for t in rig[3]["nodeAnimations"].values() for v in t.values()), len(json.dumps(rig[3])) // 1024))
    board.save(path)
    print(path, board.size)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv[1:]
    if a and a[0] == "rows":
        rows(a[1].split(","), [int(x) for x in a[2].split(",")] if len(a) > 2 else [1, 3, 5, 8, 14, 22, 34, 46], OUT + "rows.png", a[3] if len(a) > 3 else "hero", a[4].split(",") if len(a) > 4 else ("meadow", "earth"))
    elif a and a[0] == "look":
        names = [(n.split("+")[0], int(n.split("+")[1]) if "+" in n else 0) for n in a[1].split(",")]
        frames = [int(x) for x in a[2].split(",")] if len(a) > 2 else [1, 3, 5, 8, 14, 24, 38]
        who = a[3] if len(a) > 3 else "hero"
        grounds = a[4].split(",") if len(a) > 4 else GROUNDS
        look(names, frames, OUT + "look_%s.png" % names[0][0].lower(), who, grounds)
        rig, model, atlas, clip, n = built(names[0][0])
        Image.fromarray(atlas, "RGBA").save(OUT + "tex_%s.png" % names[0][0].lower())
        print(names[0][0], n, "nodes, texture", atlas.shape[1::-1], sum(len(v) for t in clip["nodeAnimations"].values() for v in t.values()), "keys")
