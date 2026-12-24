"""What a body wears (Dec 21): a status, a shield, a mark, a charge, as a model of ours that stands with the body it is on for
as long as it is worn. Each has three parts to its life, a clip each:

    On     it arrives: larger than it stays, once, in half a second (the moment it lands)
    Loop   it is worn: two seconds, over and over, calm enough to live with
    Off    it goes: a quarter of a second or a little more

One with a count (a charge that swells, a target that loses its rings, arrows that add up) has a Loop for each count: Loop1,
Loop2 ... The world plays them (world/WornCue.java); who wears what since when is stage/Wear.java's; rpg/worn.json, which this
file writes, is what both read.

Told by shape before colour: burn is tongues of flame at the feet, chill a crown of ice crystals, numb a crackle that comes and
goes, stagger stars that circle the head, buffet ribbons of wind round the body, dazzle a flare at the eyes, a ward plates of
light that circle it, a shield of earth stones that do, a mark a sign over the head.

What glows is fullbright; what has a body (crystals, stones, thorns, arrows) is blocks and is lit as the world is lit. What is
flat faces the fight's eye (prop3.TILT). Pieces for a body come twice: for one that stands upright, and for a long one (_Beast).
Everything waits under the floor until its clip starts (UNDER), as every prop of ours does.

python3 worn3.py            the pictures: PROP3_OUT/worn.png, every one on a body in six moments
python3 worn3.py motes      PROP3_OUT/motes.png: what flies from body to body
python3 worn3.py sprites    the small drawings, eight times their size
python3 worn3.py export     the pack's files and src/main/resources/rpg/worn.json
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
from blocky import Node, Shape, q_axis, q_mul

import fx_draw as D

PX = 64
LOOP, ON, OFF = 120, 32, 20                 # frames (sixty a second)
UNDER = 420                                 # texels a worn thing waits under its place: more than the tallest reaches above its floor
LEAN = q_axis("x", -P.TILT)                 # a flat piece faces the fight's eye
LIE = q_axis("x", -90)                      # a piece that lies on the ground
TAU = 2 * math.pi

# the two bodies a model is made for: how far it reaches along and across from its middle, how tall it is
PERSON, BEAST = (0.42, 0.42, 1.9), (1.55, 0.55, 1.76)


# ------------------------------------------------------------------------------------------------ small drawings
def _loop_noise(x, y, cell, period, salt):
    """Value noise that repeats every `period` cells along y."""
    x, y = np.asarray(x, float) / cell, np.asarray(y, float) / cell
    xi, yi = np.floor(x), np.floor(y)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    h = lambda i, j: D._hash(i, np.mod(j, period), salt)
    return (h(xi, yi) * (1 - fx) + h(xi + 1, yi) * fx) * (1 - fy) + (h(xi, yi + 1) * (1 - fx) + h(xi + 1, yi + 1) * fx) * fy


def flame(paint, w=18, h=27, frames=8, salt=1):
    """A tongue of fire that licks upward: its loop closes on itself."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        t = f / frames
        v = (h - d.Y) / h                                                       # 0 at its foot, 1 at its tip
        sway = 0.30 * np.sin(TAU * (v * 0.85 - t)) * v ** 1.2
        wide = np.where(v < 0.22, 0.62 + 1.4 * v, 0.93 * np.clip(1 - (v - 0.22) / 0.78, 0, 1) ** 0.72)
        u = np.abs((d.X - w / 2) / (w / 2) - sway) / np.maximum(wide, 0.02)
        n = _loop_noise(d.X, d.Y + t * 5 * 6.0, 5.0, 6, salt)
        heat = 1.04 - u ** 1.5 - 0.62 * n * (0.35 + v) - 0.18 * v
        level = np.select([heat > 0.80, heat > 0.56, heat > 0.34, heat > 0.17, heat > 0.02], [5, 4, 3, 2, 1], -1)
        d.lay(level >= 0, level)
        out.append(np.array(d.image([paint])))
    return out


def star(paint, r=8, points=5, near=0.46, turn=-math.pi / 2, dim=0):
    w = 2 * r + 3
    d = D.Ink(w, w)
    m = d.star(w / 2, w / 2, points, r, r * near, turn, 1.0)
    d.contour(1, 0, over=m)
    d.lay(m, 4 - dim)
    d.lay(d.star(w / 2 - 0.6, w / 2 - 0.8, points, r * 0.62, r * near * 0.6, turn, 1.0), 6 - dim)
    return np.array(d.image([paint]))


def flake(paint, r=4):
    w = 2 * r + 1
    d = D.Ink(w, w)
    for k in range(-r, r + 1):
        for x, y in ((r + k, r), (r, r + k)):
            d.level[y, x] = 6 if abs(k) < r else 4
    for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        d.level[r + 2 * y, r + 2 * x] = 5
    return np.array(d.image([paint]))


def spark(paint, tone=5, size=3):
    d = D.Ink(size, size)
    d.lay(d.X > -1, tone)
    return np.array(d.image([paint]))


def arcs(paint, w=20, h=26, frames=6, salt=1):
    """A crackle that is there for two drawings of three, each time somewhere else."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        if f % 3 != 2:
            x0, x1 = D.rnd(f, salt, 0.25, 0.75) * w, D.rnd(f, salt + 1, 0.2, 0.8) * w
            d.bolt(D.zigzag(x0, 2, x1, h - 2, 5, 5.0, salt + 10 * f), 0.8, 1.8, tones=(6, 4, 1))
            if f % 3 == 0:
                d.bolt(D.zigzag(w * 0.5, h * 0.45, w * (0.1 if f else 0.9), h * 0.75, 3, 2.4, salt + 40 + f), 0.55, 1.2, tones=(6, 4, 1))
        out.append(np.array(d.image([paint])))
    return out


def ribbon_ring(paint, r=26, thick=4.4, many=2, share=0.62, salt=1, lie=True):
    """Bands of wind on a ring seen from above: each thick at its head, frayed at its tail."""
    w = 2 * r + 3
    d = D.Ink(w, w)
    for i in range(many):
        a = TAU * i / many
        m = d.crescent((w / 2, w / 2), r, r, 0.0, a, a + TAU / many * share, 0, 1, thick, peak=0.78, heat=6, salt=salt + i, strand=1.5, worn=0.10)
        d.contour(1, 0, over=m)
    return np.array(d.image([paint]))


def ground_ring(paint, r=26, thick=3.0, breaks=0, tone=4, rough=0.0, salt=1):
    w = 2 * r + 3
    d = D.Ink(w, w)
    rr = np.hypot(d.X - w / 2, d.Y - w / 2) * (1 + rough * (2 * D.noise(d.X, d.Y, 7.0, salt) - 1))
    m = (rr <= r) & (rr > r - thick)
    if breaks:
        m &= np.abs(d.turn(w / 2, w / 2) * breaks % 1.0 - 0.5) < 0.36
    d.contour(max(0, tone - 3), 0, over=m)
    d.lay(m, tone - 1)
    d.lay(m & (rr > r - thick * 0.55), tone + 1)
    return np.array(d.image([paint]))


def plate(paint, w=17, h=23, frames=5):
    """A plate of light: a six-sided frame with nothing in it but a corner that glints; a gleam runs over it."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        c = 4.5
        shape = d.poly([(c, 0.5), (w - c, 0.5), (w - 0.5, h * 0.28), (w - 0.5, h * 0.72), (w - c, h - 0.5), (c, h - 0.5), (0.5, h * 0.72), (0.5, h * 0.28)])
        inner = d.poly([(c + 1.6, 3.2), (w - c - 1.6, 3.2), (w - 3.4, h * 0.31), (w - 3.4, h * 0.69), (w - c - 1.6, h - 3.2), (c + 1.6, h - 3.2), (3.4, h * 0.69), (3.4, h * 0.31)])
        d.lay(shape & ~inner, 4)
        d.lay(shape & ~inner & (d.X + d.Y < (w + h) * 0.42), 5)
        for (x, y) in ((w * 0.33, h * 0.27), (w * 0.33 + 1, h * 0.27 + 1), (w * 0.33 + 2, h * 0.27)):
            d.dot(x, y, 2, 5)
        s = (f / frames) * (w + h) * 1.5 - 6                                    # the gleam
        d.lay(shape & ~inner & (np.abs(d.X + d.Y - s) < 4.2), 6)
        out.append(np.array(d.image([paint])))
    return out


def sign(paint, r=10):
    """A mark over a head: a point that looks down between four brackets."""
    w = 2 * r + 5
    c = w / 2
    d = D.Ink(w, w)
    m = d.poly([(c, c + r * 0.62), (c - r * 0.52, c - r * 0.28), (c, c - r * 0.02), (c + r * 0.52, c - r * 0.28)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            m |= d.stroke(c + sx * r, c + sy * r, c + sx * r * 0.45, c + sy * r, 1.1) | d.stroke(c + sx * r, c + sy * r, c + sx * r, c + sy * r * 0.45, 1.1)
    d.contour(0, 0, over=m)
    d.lay(m, 2)
    d.lay(m & (d.Y < c), 3)
    return np.array(d.image([paint]))


def flare(paint, r=14):
    w = 2 * r + 3
    c = w / 2
    d = D.Ink(w, w)
    m = d.spindle(c, c, 0, r, 2.6, 1.1) | d.spindle(c, c, math.pi / 2, r, 2.6, 1.1) | d.spindle(c, c, math.pi / 4, r * 0.5, 1.7, 1.0) | d.spindle(c, c, -math.pi / 4, r * 0.5, 1.7, 1.0) | d.disc(c, c, r * 0.24)
    d.contour(2, 0, over=m)
    d.lay(m, 5)
    d.lay(d.disc(c, c, r * 0.2) | d.spindle(c, c, 0, r * 0.7, 1.2, 1.0) | d.spindle(c, c, math.pi / 2, r * 0.7, 1.2, 1.0), 6)
    return np.array(d.image([paint]))


def rings_target(which):
    """One of a painted target's three rings: red, white, red; the smallest has the middle."""
    r = (20, 13.5, 7.2)[which]
    w = 43
    d = D.Ink(w, w)
    m = d.disc(w / 2, w / 2, r) & ~d.disc(w / 2, w / 2, (14.5, 8.2, 0)[which])
    d.contour(0, 0, over=m)
    d.lay(m, 4 if which == 1 else 2)
    d.lay(m & (d.X + d.Y < w * 0.86), 5 if which == 1 else 3)
    if which == 2:
        d.lay(d.disc(w / 2, w / 2, 2.6), 6)
    return np.array(d.image([["#3a0d0a", "#7c1c14", "#c5321f", "#ee5a35", "#ead9bd", "#fff6e2", "#ffd95c"]]))


def coin(paint, frames=6):
    out = []
    for f in range(frames):
        w = 17
        d = D.Ink(w, w)
        k = abs(math.cos(math.pi * f / frames))
        m = np.hypot((d.X - w / 2) / max(0.16, k), d.Y - w / 2) <= 7.4
        d.contour(1, 0, over=m)
        d.lay(m, 3)
        d.lay(m & (np.hypot((d.X - w / 2) / max(0.16, k), d.Y - w / 2) <= 5.4), 4)
        if k > 0.45:
            d.lay(np.hypot((d.X - w / 2) / k, d.Y - w / 2) <= 2.0, 2)
        d.lay(m & (d.X - w / 2 < -4.2 * k) & (d.Y < w / 2), 6)
        out.append(np.array(d.image([paint])))
    return out


# ------------------------------------------------------------------------------------------------ putting one together
def back_ease(k, over):
    """0 to 1, past it by so much, and home."""
    if k <= 0:
        return 0.0
    if k >= 1:
        return 1.0
    return (k / 0.42) ** 0.6 * over if k < 0.42 else over + (1 - over) * (1 - (1 - (k - 0.42) / 0.58) ** 2)


class Piece:
    """One thing of a worn model. at(t): where it is, t 0..1 round its loop (texels from the model's floor); turn(t), size(t),
    frame(t), shown(t) likewise. late: how long after the start of On it comes, in shares of On. pop: how much larger it arrives."""

    def __init__(self, names, at, turn=None, size=None, frame=None, shown=None, late=0.0, pop=1.35, comes=(0, 0, 0), goes=(0, 0, 0), least=0, once=False, step=10):
        self.names, self.at, self.turn, self.size, self.frame, self.shown = names, at, turn, size, frame, shown
        self.late, self.pop, self.comes, self.goes, self.least, self.once, self.step = late, pop, comes, goes, least, once, step


class Rig:
    def __init__(self, name, steps=0):
        self.name, self.steps = name, steps
        self.lift = Node("Lift")
        self.root = Node("Root")
        self.root.add(self.lift)
        self.pieces = []
        self.sc = S.Sculpt(light=(-0.50, 0.72, 0.48), noise_seed=5, noise_amp=0.0, spot=0.10, ao=0.0)
        self.n = 0

    def flat(self, pics, at, k=2.0, rest=LEAN, both=False, **how):
        """A flat piece: a drawing or its frames, k texels a pixel."""
        self.n += 1
        pics = pics if isinstance(pics, list) else [pics]
        h, w = pics[0].shape[:2]
        node = Node("F%d" % self.n, rot=rest, shape=Shape("quad", (w, h, 0), stretch=(k, k, 1), transparent=True, shading="fullbright", double_sided=both,
                                                          frames=len(pics), painter=lambda face, w_, h_, frame=None, pics=pics: pics[frame or 0]))
        self.lift.add(node)
        p = Piece([node.name], at, **how)
        p.rest, p.frames = rest, len(pics)
        self.pieces.append(p)
        return p

    def blocks(self, build, at, **how):
        """A piece of blocks: build(node, sculpt) adds its boxes under a node of its own."""
        self.n += 1
        node = Node("G%d" % self.n)
        self.lift.add(node)
        build(node, self.sc)
        p = Piece([node.name], at, **how)
        p.rest, p.frames, p.group = B.QI, 1, [n.name for n in node.walk() if n.shape is not None and n.shape.kind != "none"]
        self.pieces.append(p)
        return p

    def clip(self, kind, count=0):
        """The clip On, Loop or Off (count: for how many steps of it)."""
        length = {"On": ON, "Loop": LOOP, "Off": OFF}[kind]
        a = B.AbsAnim(length, [self.root], hold_last=kind != "Loop")
        a.pos("Lift", 0, (0, UNDER, 0), smooth=False)
        a.pos("Lift", length, (0, UNDER, 0), smooth=False)
        for p in self.pieces:
            name = p.names[0]
            shapes = getattr(p, "group", [name])
            gone = p.least > count > 0 or p.once and kind != "On"
            if gone:
                for s in shapes:
                    a.visible(s, 0, False)
                continue
            # On ends where Loop begins; Off begins there too
            step = p.step if kind == "Loop" else 4
            for f in sorted(set(list(range(0, length + 1, step)) + [length])):
                k = f / length
                if kind == "Loop":
                    t, grown, away = k % 1.0, 1.0, 0.0
                elif kind == "On":
                    t = (1 - (length - f) / LOOP) % 1.0
                    mine = min(1.0, max(0.0, (k - p.late) / max(0.05, 1 - p.late)))
                    grown, away = (back_ease(mine, p.pop), 1 - D.out(mine, 2.4)) if not p.once else (D.out(k * 1.6, 2) * (1 if k < 0.55 else max(0.0, 1 - (k - 0.55) / 0.4)), 0.0)
                else:
                    t, grown, away = 0.0, max(0.0, 1 - D.out(k, 1.5)), k
                at = np.array(p.at(t), float) + away * np.array(p.comes if kind == "On" else p.goes, float)
                a.pos(name, f, tuple(float(v) for v in at), smooth=False)
                if p.turn:
                    a.rot(name, f, p.turn(t), smooth=False)
                big = max(0.02, grown * (p.size(t) if p.size else 1.0))
                if kind != "Loop" or p.size:
                    for s in shapes:
                        a.stretch(s, f, (big, big, big if hasattr(p, "group") else 1), smooth=False)
                if hasattr(p, "group") and kind != "Loop":                        # a group's boxes draw in toward its middle as they shrink
                    for s in shapes:
                        own = self.rest_at[s]
                        a.pos(s, f, tuple(float(v) for v in own * (big - 1)), smooth=False)
            if p.frames > 1:
                many = max(1, int(round(length / (LOOP / getattr(p, "beats", 24)))))
                for i in range(many + (0 if kind == "Loop" else 1)):
                    f = int(round(i * length / many))
                    idx = (p.frame(i) if p.frame else i) % p.frames
                    a.uv(name, f, 0, (p.frames // 2 - idx) * self.stride[name])
                if kind == "Loop":
                    a.uv(name, length, 0, (p.frames // 2 - (p.frame(0) if p.frame else 0) % p.frames) * self.stride[name])
            hide = kind == "Off" or p.once
            if kind == "On":
                start = int(p.late * length)
                for s in shapes:
                    a.visible(s, 0, start == 0)
                    if start:
                        a.visible(s, start, True)
                    if p.once:
                        a.visible(s, length - 1, False)
            elif kind == "Off":
                for s in shapes:
                    a.visible(s, 0, True)
                    a.visible(s, length - 1, False)
            elif p.shown:
                last = None
                for f in range(0, length, 4):
                    on = bool(p.shown(f / length))
                    if on != last:
                        for s in shapes:
                            a.visible(s, f, on)
                    last = on
            else:
                for s in shapes:
                    a.visible(s, 0, True)
        return a.to_json()

    def build(self):
        self.sc.finalize([self.root])
        atlas, w, h = B.pack_atlas([self.root], width=256)
        if h > 512:
            raise SystemExit("%s: its texture is %d px tall" % (self.name, h))
        self.stride = {n.name: n.shape.frame_stride() for n in self.root.walk() if n.shape is not None and n.shape.frames > 1}
        self.rest_at = {n.name: np.array(n.pivot, float) for n in self.root.walk()}
        clips = {"On": self.clip("On", self.steps and getattr(self, "first", 1)), "Off": self.clip("Off", self.steps)}
        if self.steps:
            for c in range(1, self.steps + 1):
                clips["Loop%d" % c] = self.clip("Loop", c)
        else:
            clips["Loop"] = self.clip("Loop")
        self.lift.pivot = (0, -UNDER, 0)
        model = B.to_json([self.root])
        for c in clips.values():                                                # small files: a tenth of a texel is nothing
            for tr in c["nodeAnimations"].values():
                for ch in ("position", "shapeStretch"):
                    for key in tr[ch]:
                        key["delta"] = {k: round(v, 2) for k, v in key["delta"].items()}
                for key in tr["orientation"]:
                    key["delta"] = {k: round(v, 4) for k, v in key["delta"].items()}
        return model, atlas, clips, B.count_nodes([self.root])


def still(x, y, z):
    return lambda t: (x, y, z)


def oval(body, share, turn=0.0):
    """A place round a body: share 1 is just outside it."""
    a, b = (body[0] + 0.24) * PX * share, (body[1] + 0.24) * PX * share
    return a * math.cos(turn), b * math.sin(turn)


def scatter(body, n, share=1.0, salt=1, front=0.0):
    """n places round a body, evenly spread and a little uneven; front: how much of the side toward the eye is left free."""
    out = []
    for i in range(n):
        a = TAU * (i + 0.35 * D.rnd(i, salt, -1, 1)) / n + 0.35
        x, z = oval(body, share * D.rnd(i, salt + 1, 0.9, 1.12), a)
        if front and z > 0:
            z *= 1 + front
        out.append((x, z, i))
    return out


# ------------------------------------------------------------------------------------------------ the things that are worn
RED = ["#3a0610", "#7a1020", "#c22334", "#ee5648", "#ff9a7a", "#ffe0cf", "#ffffff"]
VIOLET = ["#241c3a", "#4a3a78", "#7f68b8", "#b3a0e4", "#dccffa", "#f4eeff", "#ffffff"]


def burn(body):
    """Burn: tongues of flame stand round its feet and lick up its sides; embers climb past it."""
    r = Rig("Burn")
    long = body is BEAST
    fires = [flame(D.HOT, salt=s) for s in (1, 7)]
    for x, z, i in scatter(body, 8 if long else 6, 0.92, 3):
        k = D.rnd(i, 5, 1.75, 2.5) * (0.92 if z > 0 else 1.15)                  # lower before the body than behind it
        p = r.flat(fires[i % 2], still(x, 27 * k / 2 * 0.86, z), k=k, frame=lambda b, i=i: b + 3 * i, late=0.04 * i, pop=1.75, step=LOOP)
        p.beats = 24
    for i in range(6):
        x, z = oval(body, D.rnd(i, 8, 0.5, 1.05), TAU * D.rnd(i, 9))
        start = D.rnd(i, 10)
        r.flat(spark(D.HOT, 4 if i % 2 else 5, 2 + i % 2), lambda t, x=x, z=z, s=start, i=i: (x + 7 * math.sin(TAU * (t + s)), 14 + ((t + s) % 1.0) * 92, z),
               size=lambda t, s=start: 1.0 if (t + s) % 1.0 < 0.7 else 1 - ((t + s) % 1.0 - 0.7) / 0.3, late=0.2, shown=lambda t, s=start: 0.02 < (t + s) % 1.0 < 0.97)
    return r


def crystal(high, wide, seed, tilt):
    def build(node, sc):
        turn = q_mul(q_axis("z", tilt[0]), q_axis("x", tilt[1]))
        y = 0.0
        for i, (share, w) in enumerate(((0.46, 1.0), (0.32, 0.74), (0.22, 0.46))):
            h, s = max(3, round(high * share)), max(3, round(wide * w))
            sc.rounded(node, "%s_%d" % (node.name, i), tuple(P.B.q_to_mat(turn) @ np.array([0, y + h / 2, 0])), (s, h, s), bevel=0, p=10.0,
                       rot=q_mul(turn, q_axis("y", 20 * i + seed * 13)), material=P.ice(high * 1.1, seed + i))
            y += h * 0.92
    return build


def chill(body):
    """Chill: a crown of ice crystals has grown out of the ground round its feet; a few flakes come down past it."""
    r = Rig("Chill")
    long = body is BEAST
    for x, z, i in scatter(body, 9 if long else 7, 1.0, 21):
        high = D.rnd(i, 23, 27, 46) * (0.70 if z > 0 else 1.0)
        out = math.degrees(math.atan2(x, 40)) * 0.35
        r.blocks(crystal(high, D.rnd(i, 24, 12, 17), 30 + i, (-out, 12 if z > 0 else -8)), still(x, -2, z), late=0.05 * i, pop=1.45, comes=(0, -high * 0.8, 0), goes=(0, -high * 0.7, 0), step=LOOP)
    for i in range(6):
        x, z = oval(body, D.rnd(i, 26, 0.7, 1.3), TAU * D.rnd(i, 27))
        s = D.rnd(i, 28)
        r.flat(flake(D.STORM if False else ["#1a3a92", "#2468cc", "#38a2f0", "#74cffc", "#a8e2ff", "#d8f4ff", "#ffffff"], 3 + i % 2),
               lambda t, x=x, z=z, s=s: (x + 8 * math.sin(TAU * (t + s)), 112 - ((t + s) % 1.0) * 100, z), k=1.8,
               size=lambda t, s=s: min(1.0, (1 - (t + s) % 1.0) * 5, ((t + s) % 1.0) * 6 + 0.02), late=0.25)
    return r


def numb(body):
    """Numb: a pale crackle on its body that is there, gone, there somewhere else."""
    r = Rig("Numb")
    for i, (x, y, z) in enumerate(((-0.30, 1.15, 0.5), (0.32, 0.72, 0.5), (0.04, 1.35, -0.5), (-0.1, 0.45, 0.55)) if body is PERSON else ((-0.95, 0.95, 0.62), (0.1, 0.7, 0.66), (0.95, 0.95, 0.62), (0.4, 1.2, -0.6))):
        p = r.flat(arcs(VIOLET, salt=50 + 9 * i), still(x * PX, y * PX, z * PX), k=2.0, frame=lambda b, i=i: (b * 2 + i) // 2 + i, pop=1.8, late=0.03 * i, step=LOOP,
                   shown=lambda t, i=i: ((t * 3 + i * 0.27) % 1.0) < 0.42)
        p.beats = 24
    return r


def stagger(body):
    """Stagger: stars and two chips of stone go round its head."""
    r = Rig("Stagger")
    for i in range(5):
        chip = i in (1, 3)

        def at(t, i=i):
            a = TAU * (t + i / 5.0)
            return 30 * math.cos(a), 24 + 4 * math.sin(TAU * (2 * t + i * 0.3)), 24 * math.sin(a)
        if chip:
            def stone(node, sc, i=i):
                pal, keys = P.PAINTS["stone"]
                sc.rounded(node, node.name + "_0", (0, 0, 0), (7, 6, 6), bevel=0, p=10.0, rot=q_axis("y", 30 * i), material=M3.painted(pal, keys, contrast=1.1, bias=0.1, rim=keys[-1], rim_amt=0.4))
            r.blocks(stone, at, turn=lambda t, i=i: q_mul(q_axis("y", 360 * t), q_axis("x", 40)), late=0.05 * i, pop=1.5, comes=(0, -26, 0), goes=(0, 18, 0))
        else:
            r.flat(star(D.LIGHT, 7 if i else 8), at, k=1.7, late=0.05 * i, pop=1.8, comes=(0, -26, 0), goes=(0, 18, 0), size=lambda t, i=i: 0.86 + 0.14 * math.cos(TAU * (3 * t + i / 5)))
    r.flat(star(D.LIGHT, 13, 8, 0.4), still(0, 14, 10), k=2.0, once=True)
    return r


def buffet(body):
    """Buffet: bands of wind go round its body at three heights, and leaves with them."""
    r = Rig("Buffet")
    a, b = (body[0] + 0.30) * PX, (body[1] + 0.30) * PX
    if body is PERSON:
        rings = ((22, 1.02, 1, 0.0), (58, 0.86, -1, 0.4), (94, 0.98, 1, 0.7))
        for y, share, way, s in rings:
            r.flat(ribbon_ring(D.STORM, 27, 4.6, 2, 0.66, 70 + y), lambda t, y=y, s=s: (0, y + 5 * math.sin(TAU * (t + s)), 0), k=2 * share * a / 54.0, rest=LIE, both=True,
                   turn=lambda t, way=way, s=s: q_mul(q_axis("y", -way * 360 * (2 * t + s)), LIE), late=0.08 * s, pop=1.5, step=5)
    else:
        for x, y, share, way, s in ((-66, 58, 0.80, 1, 0.0), (6, 44, 0.92, -1, 0.35), (72, 60, 0.80, 1, 0.7)):
            r.flat(ribbon_ring(D.STORM, 27, 4.6, 2, 0.66, 70 + y), lambda t, x=x, y=y, s=s: (x, y + 5 * math.sin(TAU * (t + s)), 0), k=2 * share * 50 / 54.0, rest=LIE, both=True,
                   turn=lambda t, way=way, s=s: q_mul(q_axis("y", -way * 360 * (2 * t + s)), LIE), late=0.08 * s, pop=1.5, step=5)
    leaf = D.Ink(9, 7)
    m = leaf.spindle(4.5, 3.5, 0.3, 4.4, 2.2, 0.6)
    leaf.lay(m, 3)
    leaf.lay(leaf.spindle(4.5, 3.5, 0.3, 3.2, 0.7, 0.6), 5)
    pic = np.array(leaf.image([D.MINT]))
    for i in range(4):
        s = i / 4.0
        r.flat(pic, lambda t, s=s, i=i: (1.12 * a * math.cos(-TAU * (t + s)), 26 + 20 * i + 8 * math.sin(TAU * (t * 2 + s)), 1.12 * b * math.sin(-TAU * (t + s))), k=1.8, late=0.2)
    return r


def dazzle(body):
    """Dazzle: a flare stands before its eyes, swells and shrinks; four grains of light hang round it."""
    r = Rig("Dazzle")
    r.flat(flare(D.LIGHT, 14), still(0, 4, 26), k=2.0, size=lambda t: 0.80 + 0.20 * math.cos(TAU * 2 * t), pop=2.1)
    r.flat(flare(D.LIGHT, 7), lambda t: (15 * math.cos(TAU * t), 20 + 3 * math.sin(TAU * t), 24), k=1.6, size=lambda t: 0.6 + 0.4 * math.sin(TAU * (2 * t + 0.25)), late=0.2)
    for i in range(4):
        s = i / 4.0
        r.flat(spark(D.LIGHT, 6, 2), lambda t, s=s: (24 * math.cos(TAU * (t + s)), 6 + 16 * math.sin(TAU * (t + s)), 22), late=0.25)
    return r


def ward(body, paint=D.LIGHT, name="Ward"):
    """A shield of light: six-sided plates go slowly round the body, and a gleam runs over them."""
    r = Rig(name)
    pics = plate(paint)
    a, b = (body[0] + 0.42) * PX, (body[1] + 0.42) * PX
    n = 6 if body is BEAST else 5
    y0 = 0.52 * body[2] * PX
    for i in range(n):
        def at(t, i=i):
            q = TAU * (t / n + i / n)                                            # a step a loop: it closes on itself
            return a * math.cos(q), y0 + (6 if i % 2 else -6) * math.cos(TAU * t), b * math.sin(q)

        def turn(t, i=i):
            q = TAU * (t / n + i / n)
            return q_axis("y", math.degrees(math.atan2(math.cos(q) * b, math.sin(q) * a)))
        p = r.flat(pics, at, k=2.3, rest=B.QI, both=True, turn=turn, frame=lambda b_, i=i: (b_ + 2 * i) if (b_ + 2 * i) % 12 < 5 else 0, late=0.07 * i, pop=1.25,
                   comes=(0, 40, 0), goes=(0, 0, 0))
        p.beats = 24
    return r


def stone_block(size, seed):
    def build(node, sc):
        pal, keys = P.PAINTS["stone"]
        sc.rounded(node, node.name + "_0", (0, 0, 0), size, bevel=0, p=10.0, rot=q_mul(q_axis("y", 20 + 31 * seed % 70), q_axis("z", 8 * (seed % 3 - 1))),
                   material=M3.painted(pal, keys, contrast=1.15, bias=0.04, rim=keys[-1], rim_amt=0.45))
    return build


def stone(body):
    """A shield of earth: blocks of stone out of the ground go slowly round the body."""
    r = Rig("Stone")
    a, b = (body[0] + 0.40) * PX, (body[1] + 0.40) * PX
    n = 6 if body is BEAST else 5
    y0 = 0.46 * body[2] * PX
    for i in range(n):
        s = [(24, 20, 14), (18, 26, 14), (22, 16, 16)][i % 3]

        def at(t, i=i):
            q = TAU * (t / n + i / n)
            return a * math.cos(q), y0 + (i % 3 - 1) * 16 + 4 * math.sin(TAU * (t + i * 0.3)), b * math.sin(q)
        r.blocks(stone_block(s, i), at, turn=lambda t, i=i: q_axis("y", -360 * (t / n + i / n)), late=0.06 * i, pop=1.15, comes=(0, -y0, 0), goes=(0, -y0, 0))
    return r


def mark(body):
    """A mark: a sign hangs over its head, and a broken ring turns on the ground at its feet (Rig built at the head: the ring is
    the ground's own business, world/MarkCue.java)."""
    r = Rig("Mark")
    r.flat(sign(RED, 10), lambda t: (0, 58 + 4 * math.sin(TAU * t), 0), k=2.0, pop=2.2, comes=(0, 40, 0))
    for i in range(2):
        s = i / 2.0
        r.flat(spark(RED, 4, 2), lambda t, s=s: (0, 40 - 14 * ((t + s) % 1.0), 0), size=lambda t, s=s: 1 - (t + s) % 1.0, late=0.3)
    return r


def charge(body):
    """A charge that waits on a body, in three sizes: a dark round thing with a fuse; the more it has, the larger, and the
    redder the light in its seams."""
    r = Rig("Charge", steps=3)
    dark = S.pal(c0="17131c", c1="272130", c2="3a3146", c3="54475f", c4="7a6a80", c5="b3a2ad")
    keys = ("c0", "c1", "c2", "c3", "c4", "c5")
    for step, big in ((1, 26), (2, 38), (3, 50)):
        def ball(node, sc, big=big):
            sc.rounded(node, node.name + "_0", (0, 0, 0), (big, big, big), bevel=round(big * 0.2), p=4.0, material=M3.painted(dark, keys, contrast=1.0, bias=-0.42, rim=keys[-2], rim_amt=0.4))
        p = r.blocks(ball, still(0, 0, 0), size=lambda t, s=step: 1 + (0.03, 0.06, 0.10)[s - 1] * math.sin(TAU * (1, 2, 4)[s - 1] * t), late=0.0, pop=1.4)
        p.only = step
        w = 14 + 6 * step
        glow = D.Ink(w, w)
        glow.lay(glow.star(w / 2, w / 2, 4, w * 0.48, w * 0.14, 0.4, 1.3), 1 + step)
        glow.lay(glow.star(w / 2, w / 2, 4, w * 0.30, w * 0.10, 0.4, 1.3), 3 + step)
        q = r.flat(np.array(glow.image([D.HOT])), still(0, (big / 2 + 1.5) * 0.5, (big / 2 + 1.5) * 0.92), k=2.0, size=lambda t, s=step: 0.75 + 0.25 * math.sin(TAU * (1, 2, 4)[s - 1] * t), late=0.1)
        q.only = step
        f = r.flat(star(D.HOT, 5, 4, 0.35), lambda t, big=big: (big * 0.42 + 4, big * 0.5 + 9 + math.sin(TAU * 4 * t), 2), k=1.5, size=lambda t: 0.7 + 0.3 * math.sin(TAU * 7 * t), step=4, late=0.15)
        f.only = step
    return r


def target(body):
    """A painted target of three rings on its body; each shot takes the outer one away."""
    r = Rig("Target", steps=3)
    r.first = 3
    for which in range(3):
        p = r.flat(rings_target(which), still(0, 0, 1.0 * which), k=1.7, late=0.12 * which, pop=1.5)
        p.least = 3 - which
    return r


def pins(body):
    """Arrows that stay: one more for each that struck, up to six."""
    r = Rig("Pins", steps=6)
    for i in range(6):
        aim = np.array([-0.72 + 0.10 * (i % 3), 0.34 - 0.10 * (i % 2), 0.62])
        aim /= np.linalg.norm(aim)
        yaw, pitch = math.degrees(math.atan2(aim[0], aim[2])), -math.degrees(math.asin(aim[1]))
        turn = q_mul(q_axis("y", yaw), q_axis("x", pitch))

        def arrow(node, sc, turn=turn):
            stick = Node(node.name + "_s", rot=turn)
            node.add(stick)
            wood, vane = plain((176, 124, 66)), plain((238, 226, 204))
            stick.add(Node(node.name + "_a", pivot=(0, 0, 24), shape=Shape("box", (4, 4, 48), painter=wood)))
            stick.add(Node(node.name + "_b", pivot=(0, 0, 42), shape=Shape("box", (13, 2, 12), painter=vane)))
            stick.add(Node(node.name + "_c", pivot=(0, 0, 42), shape=Shape("box", (2, 13, 12), painter=vane)))
        x, y = [(0, 0), (13, 10), (-12, 13), (9, -13), (-14, -8), (1, 22)][i]
        p = r.blocks(arrow, still(x, y, -14), late=0.0, pop=1.0, step=LOOP)
        p.least = i + 1
    return r


def plain(c):
    def paint(face, w, h, frame=None):
        k = {"top": 1.12, "left": 1.0, "front": 0.96, "right": 0.78, "back": 0.7, "bottom": 0.62}[face]
        img = np.zeros((h, w, 4), np.uint8)
        img[..., 3] = 255
        img[..., :3] = np.clip(np.array(c) * k, 0, 255)
        return img
    return paint


def bounty(body):
    """A coin that turns over its head."""
    r = Rig("Coin")
    p = r.flat(coin(D.LIGHT), lambda t: (0, 54 + 4 * math.sin(TAU * t), 0), k=2.0, pop=2.0, comes=(0, 50, 0))
    p.beats = 12
    r.flat(flare(D.LIGHT, 6), lambda t: (12, 66, 2), k=1.5, size=lambda t: max(0.02, math.sin(TAU * t)), late=0.3)
    return r


def lantern(body):
    """A small lantern of light that hangs over it and swings."""
    r = Rig("Lantern")

    def lamp(node, sc):
        iron, glass = plain((70, 62, 74)), plain((255, 224, 120))
        for n, at, size, paint, glow in (("a", (0, -16, 0), (17, 19, 17), glass, True), ("b", (0, -5, 0), (22, 4, 22), iron, False), ("c", (0, -27, 0), (22, 4, 22), iron, False),
                                         ("d", (0, 3, 0), (4, 13, 4), iron, False)):
            node.add(Node(node.name + "_" + n, pivot=at, shape=Shape("box", size, painter=paint, shading="fullbright" if glow else "flat")))
    r.blocks(lamp, still(0, 66, 0), turn=lambda t: q_mul(q_axis("z", 13 * math.sin(TAU * t)), q_axis("y", 30)), pop=1.5, comes=(0, 50, 0))
    r.flat(flare(D.LIGHT, 12), lambda t: (6 * math.sin(TAU * t), 50, 15), k=1.8, size=lambda t: 0.8 + 0.2 * math.sin(TAU * 2 * t), late=0.2)
    return r


def thorns(body):
    """Thorns: a ring of dark briars stands round its feet, bent outward, their points red."""
    r = Rig("Thorns")
    pal = S.pal(g0="16231a", g1="26402a", g2="3f6236", g3="668a48", g4="98b069", g5="d5dc9c")
    keys = ("g0", "g1", "g2", "g3", "g4", "g5")
    for x, z, i in scatter(body, 10 if body is BEAST else 8, 1.02, 91):
        d = math.hypot(x, z)

        def briar(node, sc, i=i, x=x / d, z=z / d):
            at, high, lean = np.zeros(3), (19, 16, 12), 0.0
            for j, h in enumerate(high):
                lean += (10, 24, 34)[j]
                turn = q_mul(q_axis("y", math.degrees(math.atan2(x, z))), q_axis("x", lean))
                up = B.q_to_mat(turn) @ np.array([0, h, 0])
                s = (10, 8, 5)[j]
                sc.rounded(node, "%s_%d" % (node.name, j), tuple(at + up / 2), (s, h + 1, s), bevel=0, p=10.0, rot=turn,
                           material=M3.painted(*((pal, keys) if j < 2 else P.PAINTS["hot"]), contrast=1.0, bias=-0.30 if j < 2 else -0.45, rim=None))
                at = at + up
        r.blocks(briar, still(x, -1, z), late=0.045 * i, pop=1.3, comes=(0, -40, 0), goes=(0, -40, 0), size=lambda t, i=i: 1 + 0.04 * math.sin(TAU * (t + i / 8)), step=20)
    return r


# ------------------------------------------------------------------------------------------------ the things that fly from body to body
WATER = ["#0d1f4a", "#1c4a9c", "#2f86dc", "#6cc0f6", "#b4e4ff", "#ecf9ff", "#ffffff"]


def drop_pic(paint, r=5):
    """A drop, its point behind it (it flies point last, up and to the left in its drawing)."""
    w = 2 * r + 5
    d = D.Ink(w, w)
    c = w / 2
    m = d.disc(c, c + 1, r * 0.8) | d.poly([(c - r * 0.72, c + 0.4), (c, c - r - 1.4), (c + r * 0.72, c + 0.4)])
    d.contour(0, 0, over=m)
    d.lay(m, 3)
    d.lay(d.disc(c + 0.4, c + 1.2, r * 0.55), 4)
    d.lay(d.disc(c - 1.2, c + 0.2, r * 0.24), 6)
    return np.array(d.image([paint]))


def glow(body, paint=D.LIGHT, name="Light"):
    r = Rig("Mote_" + name)
    r.flat(flare(paint, 8), still(0, 0, 0), k=2.0, size=lambda t: 0.85 + 0.15 * math.sin(TAU * 4 * t), pop=1.6)
    for i in range(2):
        r.flat(spark(paint, 5, 2), lambda t, s=i / 2: (9 * math.cos(TAU * (2 * t + s)), 9 * math.sin(TAU * (2 * t + s)), 2))
    return r


def drops(body, paint=RED, name="Blood"):
    r = Rig("Mote_" + name)
    r.flat(drop_pic(paint, 5), still(0, 0, 0), k=2.0, size=lambda t: 0.92 + 0.08 * math.sin(TAU * 4 * t))
    return r


def ember(body):
    r = Rig("Mote_Fire")
    p = r.flat(flame(D.HOT, 13, 18, salt=3), still(0, 6, 0), k=1.8, step=LOOP)
    p.beats = 48
    r.flat(spark(D.HOT, 5, 3), lambda t: (5 * math.sin(TAU * 3 * t), -8, 2))
    return r


def crackle(body):
    r = Rig("Mote_Storm")
    p = r.flat(arcs(D.STORM, 16, 18, salt=9), still(0, 0, 0), k=1.9, step=LOOP)
    p.beats = 60
    r.flat(star(D.STORM, 5, 4, 0.35), still(0, 0, 2), k=1.8, size=lambda t: 0.8 + 0.2 * math.sin(TAU * 6 * t))
    return r


def pebble(body):
    r = Rig("Mote_Stone")
    r.blocks(stone_block((11, 9, 9), 2), still(0, 0, 0), turn=lambda t: q_mul(q_axis("y", 360 * 2 * t), q_axis("x", 360 * t)), step=5)
    return r


def slab(body):
    """A plate of armour, torn off: bare metal with a bright edge."""
    r = Rig("Mote_Slab")
    pal, keys = P.PAINTS["steel"]

    def build(node, sc):
        sc.rounded(node, node.name + "_0", (0, 0, 0), (20, 24, 5), bevel=0, p=10.0, material=M3.painted(pal, keys, contrast=1.1, bias=-0.1, rim=keys[-1], rim_amt=0.6))
    r.blocks(build, still(0, 0, 0), turn=lambda t: q_mul(q_axis("y", 360 * t), q_axis("z", 360 * 2 * t)), step=5)
    return r


def penny(body):
    r = Rig("Mote_Coin")
    p = r.flat(coin(D.LIGHT), still(0, 0, 0), k=1.7, step=LOOP)
    p.beats = 48
    return r


# word -> who builds it; how long one flies, ms; how long after another the next goes; how high it arcs and how far it strays to a side, blocks; how many
# smaller ones follow it as its tail
MOTES = {
    "light": (glow, 520, 90, 1.1, 0.8, 2), "blood": (drops, 460, 70, 0.7, 0.5, 5), "mana": (lambda b: drops(b, WATER, "Mana"), 460, 80, 0.8, 0.5, 3), "fire": (ember, 520, 110, 1.0, 0.6, 2),
    "storm": (crackle, 300, 70, 0.5, 0.7, 2), "stone": (pebble, 560, 90, 1.2, 0.5, 0), "slab": (slab, 620, 120, 1.5, 0.3, 0), "coin": (penny, 640, 110, 1.6, 0.4, 0),
    "leaf": (lambda b: glow(b, D.MINT, "Leaf"), 620, 100, 1.0, 0.9, 2),
}


# word -> who builds it, where it is worn (feet: round the body; head: at its head; body: on its near side, facing the eye), and for which bodies
WORN = {
    "burn": (burn, "feet", True), "chill": (chill, "feet", True), "numb": (numb, "feet", True), "stagger": (stagger, "head", False), "buffet": (buffet, "feet", True),
    "dazzled": (dazzle, "head", False), "ward": (ward, "feet", True), "stone": (stone, "feet", True), "marked": (mark, "head", False), "thorns": (thorns, "feet", True),
    "charge": (charge, "body", False), "target": (target, "body", False), "pins": (pins, "body", False), "coin": (bounty, "head", False), "lantern": (lantern, "head", False),
}
# a plate's word that wears what another does
SAME = {"quarry": "marked"}
# what each shield is made of, by the move that lays it (any other: ward)
SHIELDS = {"Earth Armor": "stone"}
# Where a creature's head is, in blocks from its feet: ahead, up to its middle, and how large it is beside a person's. Read off the rest
# pose of the game's own models (0.8.3, Dec 21; TECH.md of the lane); who is not here has it worked out from its box (Wear.head).
HEADS = {"Wolf": (1.10, 1.23, 1.15), "Bear": (1.07, 1.06, 1.5), "Skeleton Archer": (0.19, 1.61, 1.0), "Trork Warrior": (0.52, 1.96, 1.25), "Trork Chieftain": (0.52, 1.96, 1.25),
         "Trork Doctor Witch": (0.52, 1.96, 1.25), "Zombie": (0.25, 1.57, 1.0), "Aberrant Brute": (0.46, 2.25, 1.5), "Owl": (0.05, 0.69, 0.75), "Ghoul": (0.47, 2.19, 1.15)}

_BUILT = {}


def built(word, body, of=None):
    key = (word, body, of is None)
    if key not in _BUILT:
        rig = (of or WORN)[word][0](body)
        _BUILT[key] = (rig, rig.build())
    return _BUILT[key]


# a piece that belongs to one count only (a charge's own size)
_clip = Rig.clip


def _clip_only(self, kind, count=0):
    keep = self.pieces
    if self.steps and any(hasattr(p, "only") for p in keep):
        want = {"On": 1, "Off": self.steps}.get(kind, count)
        hidden = [p for p in keep if getattr(p, "only", want) != want]
        self.pieces = [p for p in keep if p not in hidden]
        out = _clip(self, kind, count)
        for p in hidden:
            for s in getattr(p, "group", p.names):
                out["nodeAnimations"][s] = {"position": [], "orientation": [], "shapeStretch": [], "shapeVisible": [{"time": 0, "delta": False, "interpolationType": "linear"}], "shapeUvOffset": []}
        self.pieces = keep
        return out
    return _clip(self, kind, count)


Rig.clip = _clip_only


# ------------------------------------------------------------------------------------------------ the look, before the game
def anchor(word, box, name):
    """Wear.anchor: where a worn thing's own floor is (blocks from the feet; the unit faces -X), and its size."""
    nose, tail, half, tall = box
    upright = tall > nose + tail
    if WORN[word][1] == "feet":
        ref = PERSON if upright or not WORN[word][2] else BEAST
        return ((tail - nose) / 2, 0.0, 0.0), max(0.55, min(1.45, tall / ref[2]))
    if WORN[word][1] == "head":
        a, u, big = HEADS.get(name) or ((nose * (0.6 if upright else 0.72)), tall * (0.86 if upright else 0.6), max(0.7, min(1.5, tall / 1.9)))
        return (-a, u, 0.0), big
    return None, 1.0


def picture(path, words=None):
    clips = json.load(open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "clips.json")))
    who = {"hero": (clips["player"]["box"], "hero"), "Wolf": (clips["units"]["Wolf"]["box"], "Wolf")}
    words = words or list(WORN)
    shown = [("On", 6), ("On", 16), ("Loop", 0), ("Loop", 40), ("Loop", 80), ("Off", 9)]
    w, h = 236, 230
    rows = [(word, name) for word in words for name in (("hero", "Wolf") if WORN[word][2] else ("Wolf",))]
    cols = 2
    per = -(-len(rows) // cols)
    board = Image.new("RGB", ((w * 6 + 12) * cols, per * (h + 4)), (16, 18, 24))
    ground, g_atlas = P.lawn()
    for i, (word, name) in enumerate(rows):
        box, unit = who[name]
        body = PERSON if box[3] > box[0] + box[1] or not WORN[word][2] else BEAST
        rig, (model, atlas, clip, n) = built(word, body)
        at, big = anchor(word, box, unit)
        turn = 0.0
        if at is None:
            scale, at, turn = P.hit_place(box, P.EYE)
            at, big = (at[0], at[1] + P.CHEST / PX * scale, at[2]), 1.0
        figure, f_atlas = P.stand_in(box, box[3] > box[0] + box[1])
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        rot = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        for j, (kind, frame) in enumerate(shown):
            steps = rig.steps
            key = kind if kind != "Loop" or not steps else "Loop%d" % min(steps, 1 + (j - 2) * max(1, steps // 3))
            faces = []
            for f in B.flatten(model, pose=B.sample_anim(clip[key], frame), texture_id=0):
                f["verts"] = (np.asarray(f["verts"], np.float64) * big) @ rot.T + np.array(at) * PX
                f["normal"] = rot @ f["normal"]
                faces.append(f)
            faces += B.flatten(ground, texture_id=1) + B.flatten(figure, texture_id=2)
            look = ((box[1] - box[0]) / 2 * PX, 0.60 * box[3] * PX, 0)
            e = np.array(P.EYE) * PX
            fov = 2 * math.degrees(math.atan(3.9 * PX / 2 / float(np.linalg.norm(e - np.array(look)))))
            img = B.render(faces, [atlas, g_atlas, f_atlas], tuple(e), look, size=(w, h), fov=fov, ssaa=2, flat_light=0.97, bloom=0.22, bg_top=(120, 176, 232), bg_bottom=(168, 206, 236))
            x, y = (i // per) * (w * 6 + 12) + j * w, (i % per) * (h + 4)
            board.paste(img.convert("RGB"), (x, y))
            P.label(board, (x + 6, y + 5), ("%s " % word if j == 0 else "") + key)
        print("%-9s on %s: %d nodes, texture %s, %d KB of clips" % (word, name, n, atlas.shape[1::-1], sum(len(json.dumps(c_, separators=(",", ":"))) for c_ in clip.values()) // 1024))
    board.save(path)
    print(path, board.size)


def motes_picture(path):
    """Each thing that flies, eight times its size on the lawn, in four moments of its loop and two of its landing."""
    ground, g_atlas = P.lawn()
    board = Image.new("RGB", (6 * 170, 170 * len(MOTES)), (16, 18, 24))
    for row, word in enumerate(MOTES):
        rig, (model, atlas, clip, n) = built(word, PERSON, MOTES)
        for j, (kind, frame) in enumerate((("Loop", 0), ("Loop", 15), ("Loop", 40), ("Loop", 80), ("Off", 4), ("Off", 10))):
            faces = B.flatten(model, pose=B.sample_anim(clip[kind], frame), texture_id=0)
            for f in faces:
                f["verts"] = np.asarray(f["verts"]) + np.array((0, 60, 0))
            faces += B.flatten(ground, texture_id=1)
            img = B.render(faces, [atlas, g_atlas], (-200, 420, 600), (0, 60, 0), size=(168, 168), fov=8.5, ssaa=2, flat_light=0.97, bloom=0.22, bg_top=(120, 176, 232), bg_bottom=(168, 206, 236))
            board.paste(img.convert("RGB"), (j * 170, row * 170))
        P.label(board, (6, row * 170 + 5), word)
    board.save(path)
    print(path, board.size)


def sprites(path):
    pics = flame(D.HOT) + [star(D.LIGHT), flake(D.STORM), flare(D.LIGHT), sign(RED), ribbon_ring(D.STORM)] + arcs(VIOLET)[:4] + plate(D.LIGHT)[:3] + coin(D.LIGHT)[:4] + [rings_target(i) for i in range(3)]
    k = 5
    w = sum(p.shape[1] * k + 6 for p in pics)
    row = w // 3 + 200
    board = Image.new("RGB", (row, 3 * 60 * k), (98, 150, 62))
    x = y = 0
    for p in pics:
        im = Image.fromarray(p, "RGBA").resize((p.shape[1] * k, p.shape[0] * k), Image.NEAREST)
        if x + im.width > row:
            x, y = 0, y + 58 * k
        board.paste(im, (x, y), im)
        x += im.width + 6
    board.save(path)


def export():
    data = {}
    for word, (fn, where, two) in WORN.items():
        for body, tail in ((PERSON, ""), (BEAST, "_Beast")) if two else ((PERSON, ""),):
            rig, (model, atlas, clip, n) = built(word, body)
            name = "Worn_" + rig.name + tail
            reach_ = max(body[0], body[1]) + 1.0
            P.write_model(name, "Rpg_" + name, model, atlas, clip, name, {"Min": {"X": -round(reach_, 2), "Y": -0.5, "Z": -round(reach_, 2)}, "Max": {"X": round(reach_, 2), "Y": 2.6, "Z": round(reach_, 2)}},
                          loops=[k for k in clip if k.startswith("Loop")])
        ms = lambda f: int(round(f * 1000 / 60))
        own = getattr(rig, "long", {})                      # (marks6: each has lengths of its own)
        data[word] = {"what": " ".join(fn.__doc__.split()), "model": "Rpg_Worn_" + rig.name, "beast": two, "at": where, "on": ms(own.get("On", ON)), "loop": ms(own.get("Loop", LOOP)), "off": ms(own.get("Off", OFF)), "steps": rig.steps}
        print("%-9s %s, %d nodes" % (word, data[word]["model"], n))
    fly = {}
    for word, (fn, one, gap, arc, stray, tail) in MOTES.items():
        rig, (model, atlas, clip, n) = built(word, PERSON, MOTES)
        name = rig.name
        P.write_model(name, "Rpg_" + name, model, atlas, {k: clip[k] for k in ("Loop", "Off")}, name, {"Min": {"X": -0.4, "Y": -0.4, "Z": -0.4}, "Max": {"X": 0.4, "Y": 0.4, "Z": 0.4}}, loops=["Loop"])
        fly[word] = {"model": "Rpg_" + name, "ms": one, "gap": gap, "arc": arc, "stray": stray, "tail": tail, "off": ms(OFF)}
        print("%-9s %s, %d nodes" % (word, fly[word]["model"], n))
    import casts6
    fly.update(casts6.motes())                                       # what a Trophy takes (Dec 24)
    with open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "motes.json"), "w") as f:
        json.dump({"about": "What flies from one body to another (stage/Motes.java, world/MoteCue.java). Written by design/render/worn3.py; never by hand. By word: model, a "
                            "model asset of the pack with the clips Loop (as it flies) and Off (as it lands, or goes); ms: how long one flies; gap: how long after it the next goes; arc: how "
                            "high it rises over the straight way, stray: how far it swings to a side, by turns, in blocks; tail: how many smaller ones follow it; off: how long Off is, ms.",
                   "motes": fly}, f, indent=1)
        f.write("\n")
    out = {"about": "What a body wears (stage/Wear.java, world/WornCue.java). Written by design/render/worn3.py; never by hand. worn, by word: model, a "
                    "model asset of the pack with the clips On, Loop and Off (beast: a second one, _Beast, for a body longer than it is tall); at: feet (round the body, on the floor), "
                    "head (at its head) or body (on its near side, facing the fight's eye); on, loop and off: how long the clips are, ms; steps: the counts it has a Loop for "
                    "(Loop1 ...), 0 for one with none. same: a plate's word that wears another's. shields: what a shield is made of, by the move that lays it (any other: ward). "
                    "heads: where a creature's head is, in blocks from its feet (ahead, up) and its size beside a person's.",
           "worn": data, "same": SAME, "shields": SHIELDS, "heads": {k: list(v) for k, v in HEADS.items()}}
    with open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "worn.json"), "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    os.makedirs(P.OUT, exist_ok=True)
    if "export" in sys.argv[1:]:
        import worn4                    # rpg/worn.json and rpg/motes.json hold the forms' things too: one export writes them all
        worn4.export()
    elif "motes" in sys.argv[1:]:
        motes_picture(P.OUT + "motes.png")
    elif "sprites" in sys.argv[1:]:
        sprites(P.OUT + "worn_sprites.png")
    else:
        picture(P.OUT + "worn.png", [w for w in sys.argv[1:] if w in WORN] or None)
