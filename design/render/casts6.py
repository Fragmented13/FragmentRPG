"""What is gathered in the hand, and what flies (Dec 24, 2026; the art pass, lane y1).

Until now a wind-up was one of the game's own small systems, played once at the chest: a few sparks nobody saw in Angel's film of
Dec 23. And what flew was the game's: a crude arrow, a row of orange crumbs. Here each element has a body of ours. One model is both:
it comes together in the hand for as long as the wind-up lasts and it is the same thing that leaves, so nothing is swapped and nothing
jumps. Told by shape before colour:

    fire    coals circle in and close round a white heart; it flies as a comet
    ice     blocks of ice grow out of the air and lock into a lance
    light   a flower of brass and gold opens round a small sun and closes forward into a spear
    storm   splinters of copper with sparks between them; it flies in jumps
    earth   slabs are lifted off the ground round the feet
    arcane  a cut gem in two rings of marks that draw in
    mend    a sprig that grows, leaf by leaf, and flowers
    void    broken pieces of the ground hang round a hole and fall into it
    blade   the light runs along an edge; dig: a beast digs in, dust drawn to its feet

Every model lies along +Z, the way it will fly; its heart is its origin (what is flown is flown by its heart). What is flat comes
twice, one for an eye on each side (Model.pair): the band is seen from its right side, the enemies from their left, both from 32 degrees
above. What glows is fullbright; what is a real thing (an arrow, a stone) is lit as the world is lit. Nothing of a model shows before a
clip of it plays (Lift).

Its clips:  G300 G400 G500 G800 G1200    it gathers, for a wind-up of so many ms, and then holds, breathing, for as long as it must
            Fly                          a loop, as it flies
            Go                           it is let go of in the hand: what does not fly goes out from there

python3 casts6.py [names]            a sheet of each in its moments (PROP3_OUT/casts.png)
python3 casts6.py grounds [names]    in the hand and in flight on a meadow, on earth, on sand and on snow, large and at half
python3 casts6.py export             the pack's files and rpg/casts.json (worn3.py export writes them with the others)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
import fast3 as F
import hawk5 as H
import mat3 as M3
import prop3 as P
from blocky import Node, Shape, q_axis, q_mul

import fx_draw as D

PX = 64
TAU = 2 * math.pi
UNDER = 420                                     # texels everything waits under its place
EYE = 32.0                                      # how far down the fight's eye looks, degrees
GROWS = (300, 400, 500, 800, 1200)              # the wind-ups there is a clip for, ms
HOLDS = 420                                     # how long each goes on after that, ms: a wind-up between two of them holds what is whole


# ------------------------------------------------------------------------------------------------ colours
def tones(hexes):
    return [tuple(int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) for c in hexes]


HOT = tones(D.HOT)
COAL = tones(["#0a0508", "#1d0f13", "#3a1c1a", "#6a2f20", "#a84a24"])
ICE = tones(["#121a52", "#1a3a92", "#2468cc", "#38a2f0", "#74cffc", "#c6efff", "#ffffff"])
BRASS = tones(["#3a1c08", "#7a4210", "#b8741a", "#e8a832", "#ffd968", "#fff2b8", "#ffffff"])


# ------------------------------------------------------------------------------------------------ paint
LAMP = np.array((-0.16, 0.92, 0.36)) / np.linalg.norm((-0.16, 0.92, 0.36))      # where the light comes from, in a model that flies along +Z: tops are lit, sides are not


def colour(ramp, t):
    """A tone of a ramp, between its colours."""
    k = np.clip(np.asarray(t, float), 0, 1) * (len(ramp) - 1)
    lo = np.minimum(np.floor(k).astype(int), len(ramp) - 2)
    c = np.array(ramp, float)
    return c[lo] + (c[lo + 1] - c[lo]) * (k - lo)[..., None]


def solid(size, ramp, tone, seed=1, turn=B.QI, light=LAMP, form=0.20, rough=0.035, edge=0.10, planes=0.0, wide=13.0, veins=None, cut=None, steps=16):
    """A block, painted. tone(p): how light it is there, 0 to 1, p in texels from its middle; on that lie the light that falls on each of
    its faces (turn: how it stands in the model), a bevel on its edges (lit where they look at the light, dark where they look away),
    slow blotches (rough), and planes inside it (planes: how deep, wide: how far apart). veins: (ramp, tone, size of the cells between them,
    half their width): lines that glow. cut(p): where there is nothing of it."""
    r = B.q_to_mat(turn)[:3, :3]

    def paint(face, w, h, frame=None):
        p, n = H.places(size, face, w, h)
        p = np.asarray(p, float)
        facing = float((r @ np.array(n, float)) @ light)
        t = np.broadcast_to(np.asarray(tone(p), float), (h, w)) + form * facing
        t = t + rough * 2 * H._grain(p, seed) + rough * H._grain(p, seed + 5, 2.0)
        if planes:
            u = (p[..., 0] * 0.9 + p[..., 1] * 0.5 + p[..., 2] * 0.7 + seed * 3.7) / wide
            k = np.floor(u)
            much = D._hash(k + 40, seed, 3)
            t = t + (much - 0.5) * 2 * planes
            t = np.where((u - k > 0.87) & (much > 0.42), t + planes * 1.5, t)
        if edge and min(w, h) > 3:
            i, j = np.mgrid[0:h, 0:w]
            for at, way in ((i == 0, p[0, 0] - p[-1, 0]), (i == h - 1, p[-1, 0] - p[0, 0]), (j == 0, p[0, 0] - p[0, -1]), (j == w - 1, p[0, -1] - p[0, 0])):
                d = r @ (way / max(1e-9, np.linalg.norm(way)))
                t = t + np.where(at, edge * np.clip(float(d @ light) * 1.8, -1, 1), 0)
        c = colour(ramp, np.round(t * steps) / steps)
        if veins:
            v_ramp, v_tone, cell, half = veins
            d1, d2, _near, _r = M3.voronoi(np.asarray(p + seed * 7.0, np.float32), cell, seed)
            m = (d2 - d1) < half * 2
            glow = np.broadcast_to(np.asarray(v_tone(p), float), (h, w)) - 0.35 * (d2 - d1) / (half * 2)
            c = np.where(m[..., None], colour(v_ramp, np.round(glow * steps) / steps), c)
        a = np.where(cut(p), 0.0, 255.0) if cut else np.full((h, w), 255.0)
        return np.dstack([c, a]).round().astype(np.uint8)
    return paint


# ------------------------------------------------------------------------------------------------ turning
def conj(q):
    return (q[0], -q[1], -q[2], -q[3])


def toward(way, roll=0.0):
    """The turn that lays +Z along a direction, rolled about it by so many degrees."""
    d = np.array(way, float)
    d = d / (np.linalg.norm(d) or 1.0)
    yaw, pitch = math.degrees(math.atan2(d[0], d[2])), -math.degrees(math.asin(max(-1.0, min(1.0, d[1]))))
    return q_mul(q_mul(q_axis("y", yaw), q_axis("x", pitch)), q_axis("z", roll))


def of_columns(x, y, z):
    """The turn whose axes are these three."""
    m = np.stack([x, y, z], 1).astype(float)
    w = math.sqrt(max(0.0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    if w > 1e-4:
        return B.q_norm((w, (m[2, 1] - m[1, 2]) / (4 * w), (m[0, 2] - m[2, 0]) / (4 * w), (m[1, 0] - m[0, 1]) / (4 * w)))
    i = int(np.argmax(np.diag(m)))
    q = [0.0, 0.0, 0.0, 0.0]
    j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(max(1e-12, 1 + m[i, i] - m[j, j] - m[k, k])) * 2
    q[0], q[1 + i], q[1 + j], q[1 + k] = (m[k, j] - m[j, k]) / s, s / 4, (m[j, i] + m[i, j]) / s, (m[k, i] + m[i, k]) / s
    return B.q_norm(tuple(q))


_C, _S = math.cos(math.radians(EYE)), math.sin(math.radians(EYE))
SIDES = {"": of_columns((0, 0, 1), (_S, _C, 0), (-_C, _S, 0)),              # for an eye on its right (the band's): the picture's right is ahead
         "_o": of_columns((0, 0, -1), (-_S, _C, 0), (_C, _S, 0))}           # for one on its left (the enemies'): the same, the other way round
CORNER = q_mul(q_axis("x", 35.26), q_axis("z", 45))                         # a block stood on a corner


# ------------------------------------------------------------------------------------------------ a model
class Model:
    """Its nodes, by name, and what they show. Everything hangs on Lift, which waits UNDER its place until a clip lifts it."""

    def __init__(self, name, width=256):
        self.name, self.width = name, width
        self.root, self.lift = Node("Root"), Node("Lift")
        self.wake = Node("Wake")                                                     # what it leaves in the air comes from here: up only while it flies
        self.root.add(self.lift), self.root.add(self.wake)
        self.nodes, self.above, self.stands = {"Root": self.root, "Lift": self.lift, "Wake": self.wake}, {"Lift": "Root", "Wake": "Root"}, {"Root": B.QI, "Lift": B.QI, "Wake": B.QI}
        self.like, self.flip = {}, set()
        self.under = UNDER                                                           # how deep it waits; 0: it stands there as it rests (a creature)

    def add(self, name, at=(0, 0, 0), turn=B.QI, shape=None, of="Lift", like=None, flip=False):
        """like: the node whose texture this one shows too (flip: the other way round)."""
        assert name not in self.nodes, name
        n = Node(name, pivot=at, rot=turn, shape=shape)
        self.nodes[of].add(n)
        self.nodes[name], self.above[name], self.stands[name] = n, of, q_mul(self.stands[of], turn)
        if like:
            self.like[name] = like
            if flip:
                self.flip.add(name)
        return name

    def block(self, name, size, at=(0, 0, 0), turn=B.QI, of="Lift", like=None, off=(0, 0, 0), ramp=ICE, tone=lambda p: 0.5, glows=True, faces=None, **how):
        """A block of it. glows: it makes its own light."""
        paint = solid(size, ramp, tone, turn=q_mul(self.stands[of], turn), **how)
        return self.add(name, at, turn, Shape("box", size, offset=off, shading="fullbright" if glows else "flat", painter=paint, faces=faces, transparent="cut" in how), of, like)

    def flat(self, name, pics, at=(0, 0, 0), turn=B.QI, k=1.0, of="Lift", like=None, flip=False, both=False, glows=True, off=(0, 0, 0)):
        """A drawing or its frames, k texels a pixel."""
        pics = pics if isinstance(pics, list) else [pics]
        h, w = pics[0].shape[:2]
        kk = k if isinstance(k, tuple) else (k, k)
        return self.add(name, at, turn, Shape("quad", (w, h, 0), offset=off, stretch=(kk[0], kk[1], 1), transparent=True, shading="fullbright" if glows else "flat", double_sided=both,
                                              frames=len(pics), painter=lambda face, w_, h_, frame=None: pics[frame or 0]), of, like, flip)

    def pair(self, name, pics, at=(0, 0, 0), k=1.0, of="Lift", roll=0.0, like=None):
        """A drawing for the eyes of both sides: name, and name_o for the other. roll: turned in its own plane."""
        self.flat(name, pics, at, q_mul(SIDES[""], q_axis("z", roll)), k, of, like=like)
        self.flat(name + "_o", pics, at, q_mul(SIDES["_o"], q_axis("z", -roll)), k, of, like=like or name, flip=True)
        return name

    def shapes(self, name):
        """The nodes at and under this one that show something."""
        return [n.name for n in self.nodes[name].walk() if n.shape is not None and n.shape.kind != "none"]

    def finish(self):
        """The model, its texture, how far each strip of drawings steps, how many nodes it has."""
        shapes = {n: x.shape for n, x in self.nodes.items() if x.shape is not None and x.shape.kind != "none"}
        own = {}
        for n, of in self.like.items():
            assert shapes[n].size == shapes[of].size and shapes[n].frames == shapes[of].frames, (n, of)
            own[n], shapes[n].faces = shapes[n].faces, []
        atlas, _w, h = B.pack_atlas([self.root], width=self.width)
        assert h <= 512, "%s: its texture is %d px tall" % (self.name, h)
        used = np.nonzero(atlas[..., 3].max(axis=1))[0].max() + 1
        atlas = atlas[:int(math.ceil(used / 32.0) * 32)]
        for n, of in self.like.items():
            s, t = shapes[n], shapes[of]
            s.faces, s.layout, s.mirror = own[n], dict(t.layout), n in self.flip
        self.stride = {n: s.frame_stride() for n, s in shapes.items() if s.frames > 1}
        self.frames = {n: s.frames for n, s in shapes.items()}
        n = B.count_nodes([self.root])
        assert n <= 64, "%s: %d nodes" % (self.name, n)
        self.lift.pivot = self.wake.pivot = (0, -self.under, 0)                           # painted where it will be, it waits under that
        return B.to_json([self.root]), atlas, n


class Clip:
    """What a model does, told by what each of its nodes is at a frame (sixty a second)."""

    def __init__(self, model, frames, loops=False, wake=None):
        """wake: how far along it what it leaves in the air comes from, for a clip in which it leaves something."""
        self.m, self.length, self.loops, self.wake = model, int(frames), loops, wake
        self.tracks, self.on, self.uv = {}, {}, {}

    def _put(self, node, kind, f, v):
        assert node in self.m.nodes, node
        self.tracks.setdefault((node, kind), {})[int(f)] = tuple(float(x) for x in v)

    def at(self, node, f, x=0.0, y=0.0, z=0.0):
        """So far from its place."""
        self._put(node, "pos", f, (x, y, z))

    def turn(self, node, f, q):
        """Turned so in its parent's frame, whatever its rest is."""
        self._put(node, "rot", f, q)

    def by(self, node, f, q):
        """Turned by so much from its rest."""
        self._put(node, "rot", f, q_mul(self.m.nodes[node].rot, q))

    def big(self, node, f, s):
        """So many times its size: one number, or three."""
        s = s if isinstance(s, tuple) else (s, s, s)
        self._put(node, "big", f, tuple(max(0.02, v) for v in s))

    def grow(self, group, f, s):
        """Everything under a node, drawn in toward its middle as it is made smaller (a node's stretch is its own shape's alone)."""
        for n in self.m.shapes(group):
            if n != group:
                assert self.m.above[n] == group, n
                p = self.m.nodes[n].pivot
                self.at(n, f, *(v * (s - 1) for v in p))
            self.big(n, f, s)

    def show(self, node, f, yes=True):
        for n in self.m.shapes(node):
            self.on.setdefault(n, {})[int(f)] = bool(yes)

    def pic(self, node, f, i):
        for n in (node, node + "_o"):
            if n in self.m.nodes:
                self.uv.setdefault(n, {})[int(f)] = int(i) % self.m.frames[n]

    def flick(self, node, every=5, start=0, order=None, until=None):
        """Its drawings, one after another, a new one every so many frames; round and round if the clip loops."""
        many = self.m.frames[node]
        order = order or list(range(many))
        end = self.length if until is None else until
        steps = max(1, int(round(end / every)))
        if self.loops:
            steps = max(len(order), int(round(steps / len(order))) * len(order))
        for i in range(steps):
            self.pic(node, round(i * end / steps), order[(i + start) % len(order)])
        if self.loops:
            self.pic(node, end, order[start % len(order)])

    def both(self, node):
        """The names of a drawing that is there for both eyes."""
        return [n for n in (node, node + "_o") if n in self.m.nodes]

    NEAR = {"rot": 1.4, "pos": 0.30, "big": 0.03}

    def write(self):
        a = B.AbsAnim(self.length, [self.m.root], hold_last=not self.loops)
        a.pos("Lift", 0, (0, self.m.under, 0), smooth=False)
        a.pos("Lift", self.length, (0, self.m.under, 0), smooth=False)
        if self.wake is not None:
            a.pos("Wake", 0, (0, UNDER, self.wake), smooth=False), a.pos("Wake", self.length, (0, UNDER, self.wake), smooth=False)
        for (node, kind), keys in self.tracks.items():
            track = sorted(keys.items())
            if self.loops:
                assert track[-1][0] == self.length and track[0][0] == 0, (self.m.name, node, kind, track[0][0], track[-1][0])
            rest = {"rot": self.m.nodes[node].rot, "pos": (0, 0, 0), "big": (1, 1, 1)}[kind]
            still = all(max(abs(x - y) for x, y in zip(v, track[0][1])) < 1e-6 for _f, v in track)
            if still and max(abs(x - y) for x, y in zip(track[0][1], rest)) < 1e-6:
                continue
            write = {"rot": a.rot, "pos": a.pos, "big": a.stretch}[kind]
            for f, v in ([track[0]] + ([(self.length, track[0][1])] if self.loops else [])) if still else H.fewer(track, self.NEAR[kind]):
                write(node, f, v, smooth=False)
        for node, keys in self.on.items():
            last = None
            for f, v in sorted(keys.items()):
                if v != last:
                    a.visible(node, f, v)
                last = v
        for node, keys in self.uv.items():
            last = None
            for f, i in sorted(keys.items()):
                if i != last or f == self.length:
                    a.uv(node, f, 0, (self.m.frames[node] // 2 - i) * self.m.stride[node])
                last = i
        j = a.to_json()
        for tr in j["nodeAnimations"].values():                                      # small files: a hundredth of a texel is nothing
            for ch, places in (("position", 2), ("shapeStretch", 3), ("orientation", 4)):
                for key in tr[ch]:
                    key["delta"] = {k: round(v, places) for k, v in key["delta"].items()}
        return j


# ------------------------------------------------------------------------------------------------ how things move
def ease(a, b, f):
    k = min(1.0, max(0.0, (f - a) / float(max(1e-9, b - a))))
    return k * k * (3 - 2 * k)


def share(a, b, f):
    return min(1.0, max(0.0, (f - a) / float(max(1e-9, b - a))))


def pop(k, over=1.22):
    """0 to 1, a little past it, and home."""
    if k <= 0:
        return 0.0
    if k >= 1:
        return 1.0
    return over * (1 - (1 - k / 0.55) ** 2) if k < 0.55 else over + (1 - over) * ease(0.55, 1, k)


def rnd(i, salt, lo=0.0, hi=1.0):
    return D.rnd(i, salt, lo, hi)


def frames_of(ms):
    return int(round(ms * 60 / 1000.0))


def between(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


# ================================================================================================ fire
def comet(w, h, frames=6, salt=3):
    """The tail of a comet, its root at the foot of the picture: tongues that run together near the root and part toward the end, a pale
    heart that thins, red where it ends, and crumbs that have let go."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        t = f / frames
        v = np.floor((h - d.Y) / 2.0) * 2.0 / h                                 # 0 at its root, 1 at its end
        heat = np.full((h, w), -1.0)
        for i, (x0, lean, wide, long_, ph) in enumerate(((0.50, 0.00, 0.31, 1.00, 0.0), (0.30, -0.10, 0.20, 0.70, 0.37), (0.70, 0.10, 0.20, 0.76, 0.71), (0.42, -0.02, 0.18, 0.88, 0.2), (0.60, 0.03, 0.17, 0.92, 0.55))):
            q = v / long_
            mid = w * (x0 + lean * q + 0.055 * np.sin(TAU * (1.15 * v - t + ph)) * np.clip(q * 1.6, 0, 1))
            lick = 0.16 * np.sin(TAU * (2.3 * v - 2 * t + ph) + salt) + 0.10 * np.sin(TAU * (3.7 * v - t) + 2.1 * salt + i)
            half = w * wide * np.clip(np.where(q < 0.22, 0.72 + 1.27 * q, 1 - (np.clip(q - 0.22, 0, 1) / 0.78) ** 1.3) + lick * np.clip(q * 2, 0, 1), 0, 1.1)
            u = np.abs(d.X - mid) / np.maximum(half, 0.4)
            mine = (1 - u ** 1.7) * (1.06 - 0.92 * q) * (half > 0.8) * (q <= 1)
            heat = np.maximum(heat, np.where(u < 1, mine, -1))
        heat = heat + 0.07 * (D._hash(np.floor(d.X / 2), np.floor(d.Y / 3) + 7 * f, salt) - 0.5)
        level = np.select([heat > 0.86, heat > 0.66, heat > 0.44, heat > 0.24, heat > 0.09, heat > 0.0], [5, 4, 3, 2, 1, 0], -1)
        d.lay(level >= 0, level)
        for i in range(4):                                                      # crumbs that drift back and go out
            k = (t + i * 0.25) % 1.0
            x, y = w * (0.5 + rnd(i, salt, -0.30, 0.30) * (0.7 + 0.5 * k)), h * (0.30 - 0.28 * k)
            d.dot(x, y, 3 if k < 0.35 else 2, 3 if k < 0.35 else 2 if k < 0.7 else 1)
        out.append(np.array(d.image([D.HOT])))
    return out


def halo(ramp, r=15, rays=9, frames=3, salt=1, tone=3):
    """A ragged round of light that lies behind a thing: rays of uneven length, a darker rim."""
    out, w = [], 2 * r + 3
    for f in range(frames):
        d = D.Ink(w, w)
        c = w / 2
        m = d.star(c, c, rays, r, r * 0.62, start=TAU * f / frames / rays * 1.0 + 0.4 * f, bend=1.3, uneven=0.35, salt=salt + f)
        d.contour(0, 0, over=m)
        d.lay(m, tone - 1)
        d.lay(m & d.star(c, c, rays, r * 0.80, r * 0.50, start=TAU * f / frames / rays + 0.4 * f, bend=1.2, uneven=0.3, salt=salt + f), tone)
        d.lay(d.disc(c, c, r * 0.46), tone + 1)
        out.append(np.array(d.image([ramp])))
    return out


COALS = [((-0.70, 0.66, 0.02), (17, 13, 13)), ((0.72, 0.62, -0.06), (15, 14, 13)), ((-0.86, -0.42, -0.02), (15, 13, 14)), ((0.84, -0.46, 0.06), (16, 13, 13)), ((0.02, -0.96, 0.04), (17, 12, 13)),
         ((-0.50, 0.28, -0.80), (15, 14, 13)), ((0.52, -0.02, -0.80), (14, 15, 12)), ((-0.04, 0.96, -0.40), (14, 12, 14))]


def face_of_fire(frames=3, w=40, h=52):
    """What the comet drives before it: a bright bow, white where it meets the air, that runs back along both its sides. Ahead is to the right."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        c = h / 2
        x0 = w * 0.30
        v = (d.Y - c) / (h * 0.47)
        ragged = 1.6 * np.sin(5.1 * v * 3 + 2.1 * f) + 1.1 * np.sin(8.3 * v * 3 - 1.7 * f)
        front = x0 + (w * 0.66) * np.sqrt(np.clip(1 - v * v, 0, 1))
        thick = 3.5 + 11.5 * np.clip(1 - np.abs(v) ** 1.6, 0, 1)
        deep = front - d.X
        m = (np.abs(v) < 1) & (deep >= 0) & (deep < thick + ragged)
        tail = (np.abs(v) > 0.52) & (np.abs(v) < 1) & (deep >= 0) & (deep < thick + 12 * (np.abs(v) - 0.52) / 0.48 + 2 * ragged)
        m |= tail
        d.contour(0, 0, over=m)
        d.lay(m, 1), d.lay(m & (deep > 1.4), 2), d.lay(m & (deep > 2.6) & (deep < thick * 0.90 + 0.6 * ragged), 3)
        d.lay(m & (deep > 3.8) & (deep < thick * 0.74) & (np.abs(v) < 0.80), 4), d.lay(m & (deep > 5.0) & (deep < thick * 0.58) & (np.abs(v) < 0.55), 5)
        out.append(np.array(d.image([D.HOT])))
    return out


def fire():
    """A comet: a white heart with a crust of coals round its waist and its back, a bright bow before it, tongues that stream back; each coal has a tongue
    of fire of its own until it is in its place."""
    m = Model("Cast_Fire")
    m.add("Ball")
    m.block("Heart", (26, 26, 26), turn=CORNER, of="Ball", ramp=HOT, tone=lambda p: 0.62 + 0.010 * p[..., 2] - 0.0004 * (p ** 2).sum(-1), form=0.12, rough=0.08, edge=0.12, seed=4)
    own = H.tongue(12, 22, 7, 1.0, 0.0, 0.34)
    for i, (way, size) in enumerate(COALS):
        n = "Coal%d" % (i + 1)
        d = np.array(way) / np.linalg.norm(way)
        q = q_mul(toward(d, rnd(i, 5, 0, 90)), q_mul(q_axis("x", rnd(i, 6, -14, 14)), q_axis("y", rnd(i, 7, -14, 14))))
        m.add("On%d" % (i + 1), tuple(d * 14.8), of="Ball")
        # its outside is crust with fire in its cracks, its inner side glows
        m.block(n, size, (0, 0, 0), q, "On%d" % (i + 1), ramp=COAL, tone=lambda p: 0.40, seed=11 + 3 * i, form=0.34, edge=0.24, rough=0.07,
                veins=(HOT, lambda p, s=size: 0.50 - 0.42 * p[..., 2] / s[2], 7.5, 0.40))
        m.flat("Own%d" % (i + 1), own, (0, 14, 0), SIDES[""], 1.1, "On%d" % (i + 1), like="Own1" if i else None)
        m.flat("Own%d_o" % (i + 1), own, (0, 14, 0), SIDES["_o"], 1.1, "On%d" % (i + 1), like="Own1", flip=True)
    m.add("Tail", (0, 0, -4))
    tail = comet(36, 72)
    lies = q_mul(q_axis("y", 180), q_axis("x", 90))                             # a picture whose root is at the ball and whose top is behind it
    for i in range(3):
        m.flat("Tail%d" % (i + 1), tail, turn=q_mul(q_axis("z", 60 * i + 28), lies), k=(1.62, 1.0), of="Tail", like="Tail1" if i else None, both=True, off=(0, 32, 0))
    lick = H.tongue(14, 34, 3, 1.0, 0.0, 0.40)
    for i, (x, y, roll) in enumerate(((-15, 11, 40), (15, 10, -40), (0, -17, 180), (-13, -10, 130), (13, -11, -130), (0, 18, 0))):
        m.flat("Lick%d" % (i + 1), lick, (x, y, 6), q_mul(q_axis("z", roll), q_mul(q_axis("x", 11), lies)), of="Tail", like="Lick1" if i else None, both=True, off=(0, 14, 0))
    m.pair("Glow", halo(D.HOT, 17, 11, 3, 5, 2), (0, 0, 0), 1.7)
    m.pair("Face", face_of_fire(), (0, 0, 10), 1.0)
    return m


def spiral(home, t, start, dock, far, turns, salt, flat=0.42):
    """The way of a piece that circles in to its home, seen as a circle by an eye at the side: where it is, and how much of its way is behind it."""
    k = share(start, dock, t)
    r = far * (1 - k ** 1.6)
    a = TAU * (rnd(salt, 90) + turns * k)
    out_ = np.array((flat * r * math.sin(a * 1.0 + 1.1 * salt), 0.86 * r * math.sin(a), r * math.cos(a)))
    return np.array(home) * min(1.0, 0.35 + 0.65 * k) + out_, k


def fire_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    many = len(COALS)
    docks = [0.30 + 0.62 * i / (many - 1) for i in range(many)]                 # each at its own time, the last a little before it goes
    for f in range(0, c.length + 1, 2 if n > 20 else 1):
        t = f / n
        swell = 0.16 + 0.12 * ease(0, 0.2, t)
        for d in docks:                                                         # with every coal that comes in the heart jumps a size
            swell += 0.092 * pop(share(d - 0.01, d + 0.13, t), 1.7)
        breath = 0.025 * math.sin(TAU * f / 16) * share(1, 1.1, t)
        c.big("Heart", f, min(1.02, swell) + breath)
        heat = 0.12 + 0.74 * ease(0.25, 1.0, t) + 0.05 * math.sin(TAU * f / 11)
        c.turn("Tail", f, q_mul(q_axis("x", 78 + 5 * math.sin(TAU * f / 26)), q_axis("z", 50 * t)))
        for s in m.shapes("Tail"):
            c.big(s, f, (0.34 + 0.62 * ease(0.2, 1, t), heat, 1))
        g = 0.35 + 0.65 * ease(0.1, 1.0, t) + 0.05 * math.sin(TAU * f / 9)
        for s in c.both("Glow"):
            c.big(s, f, g)
        for s in c.both("Face"):
            c.big(s, f, (max(0.03, ease(0.90, 1.0, t)), 0.5 + 0.5 * ease(0.90, 1.0, t), 1))
    for s in c.both("Face"):                                                    # it turns to its way in the last moment
        c.show(s, 0, False), c.show(s, int(0.90 * n))
    c.flick("Face", 3)
    for f in ():
        pass
    for i in range(many):
        on, coal, d = "On%d" % (i + 1), "Coal%d" % (i + 1), docks[i]
        home = np.array(m.nodes[on].pivot)
        start = max(0.0, d - 0.62)
        for f in range(0, c.length + 1, 1 if n < 40 else 2):
            t = f / n
            where, k = spiral(home, t, start, d, 54, 0.85, i + 3)
            c.at(on, f, *(where - home))
            c.by(coal, f, q_axis("x", 400 * (1 - k)))
            come = pop(share(start, start + 0.16, t), 1.25)
            c.big(coal, f, come * (0.95 + 0.25 * (pop(share(d, d + 0.10, t), 2.0) - share(d, d + 0.10, t))))
            for s in c.both("Own%d" % (i + 1)):
                c.big(s, f, come * (1 - ease(0.86, 1.0, k)))
        first = int(start * n)
        for s in [coal] + c.both("Own%d" % (i + 1)):
            c.show(s, 0, first == 0)
            if first:
                c.show(s, first)
            if s != coal:
                c.show(s, int(math.ceil(d * n)), False)
        c.flick("Own%d" % (i + 1), 4, i)
    for i in range(3):
        c.flick("Tail%d" % (i + 1), 5, 2 * i)
    for i in range(6):
        c.flick("Lick%d" % (i + 1), 5, i)
    c.flick("Glow", 4)
    return c


def fire_flies(m):
    c = Clip(m, 24, True, wake=-34)
    for i in range(len(COALS)):
        for s in c.both("Own%d" % (i + 1)):
            c.show(s, 0, False)
    for f in range(0, 25, 2):
        a = TAU * f / 24
        c.turn("Ball", f, q_mul(q_axis("z", 360 * f / 24), q_axis("x", 6 * math.sin(a))))
        c.big("Heart", f, 1 + 0.04 * math.sin(2 * a))
        c.turn("Tail", f, q_mul(q_axis("y", 4 * math.sin(a)), q_axis("z", 24 * math.sin(a))))
        for s in m.shapes("Tail"):
            c.big(s, f, (1, 1.0 + 0.07 * math.sin(2 * a + len(s) + ord(s[-1])), 1))
        for s in c.both("Glow"):
            c.big(s, f, 0.80 + 0.05 * math.sin(3 * a))
        for s in c.both("Face"):
            c.big(s, f, (1 + 0.05 * math.sin(3 * a), 1 + 0.04 * math.cos(3 * a), 1))
    c.flick("Face", 3)
    for i in range(3):
        c.flick("Tail%d" % (i + 1), 4, 2 * i)
    for i in range(6):
        c.flick("Lick%d" % (i + 1), 4, i)
    c.flick("Glow", 4)
    return c


def bursts(m, c, spread, last=22, up=0.0):
    """What a thing does as it is let go of in the hand: its pieces fly apart (spread: node -> how far) and are gone."""
    for node, far in spread.items():
        home = np.array(m.nodes[node].pivot, float)
        d = home / (np.linalg.norm(home) or 1.0)
        for f in range(0, last + 1, 2):
            k = D.out(f / last, 2.2)
            c.at(node, f, *(d * far * k + np.array((0, up * k, 0))))
            for s in m.shapes(node):
                c.big(s, f, max(0.03, 1 - ease(0.25, 1.0, f / last)))
        c.show(node, 0)
        c.show(node, last, False)


def fire_goes(m):
    c = Clip(m, 24)
    bursts(m, c, {"On%d" % (i + 1): 30 for i in range(len(COALS))}, 22, 10)
    for i in range(len(COALS)):
        for s in c.both("Own%d" % (i + 1)):
            c.show(s, 0, False)
    for f in range(0, 25, 2):
        k = f / 24
        c.big("Heart", f, max(0.03, (1 + 0.5 * k) * (1 - ease(0.1, 0.5, k))))
        c.turn("Tail", f, q_axis("x", 74 + 10 * k))
        for s in m.shapes("Tail"):
            c.big(s, f, (max(0.03, 1.0 - 0.8 * k), max(0.03, 0.75 + 0.6 * D.out(k)), 1))
            c.at(s, f, 0, 0, 0)
        for s in c.both("Glow"):
            c.big(s, f, max(0.03, (1 + 0.9 * D.out(k, 3)) * (1 - ease(0.3, 0.9, k))))
    for n in m.shapes("Tail") + c.both("Glow") + ["Heart"]:
        c.show(n, 0)
        c.show(n, {"H": 13}.get(n[0], 21), False)
    for s in c.both("Face"):
        c.show(s, 0, False)
    for i in range(3):
        c.flick("Tail%d" % (i + 1), 4, 2 * i)
    for i in range(6):
        c.flick("Lick%d" % (i + 1), 4, i)
    c.flick("Glow", 4)
    return c


# ================================================================================================ ice
def snowflake(r=21, frames=5):
    """A flake of six arms that grows outward from its middle, a drawing after another."""
    out, w = [], 2 * r + 5
    c = w / 2
    for f in range(frames):
        g = (0.34, 0.60, 0.84, 1.0, 1.0)[f]
        d = D.Ink(w, w)
        m = np.zeros((w, w), bool)
        inner = np.zeros((w, w), bool)
        for a in range(6):
            q = TAU * a / 6 + TAU / 12
            x, y = math.cos(q), math.sin(q)
            m |= d.stroke(c, c, c + x * r * g, c + y * r * g, 1.7, 0.9)
            inner |= d.stroke(c, c, c + x * r * g * 0.92, c + y * r * g * 0.92, 0.75, 0.5)
            for at, long_ in ((0.40, 0.30), (0.62, 0.26), (0.82, 0.15)):
                if at < g:
                    much = long_ * r * min(1.0, (g - at) / 0.22)
                    for side in (-1, 1):
                        b = q + side * TAU / 6
                        x0, y0 = c + x * r * at, c + y * r * at
                        m |= d.stroke(x0, y0, x0 + math.cos(b) * much, y0 + math.sin(b) * much, 1.25, 0.7)
                        inner |= d.stroke(x0, y0, x0 + math.cos(b) * much * 0.8, y0 + math.sin(b) * much * 0.8, 0.55, 0.45)
        hexa = d.poly([(c + 5.2 * math.cos(TAU * k / 6), c + 5.2 * math.sin(TAU * k / 6)) for k in range(6)])
        d.contour(1, 0, over=m | hexa)
        d.lay(m | hexa, 3)
        d.lay(inner, 5)
        d.lay(hexa & (d.X + d.Y < w + 1), 5)
        if f == frames - 1:                                                     # it glints
            d.lay((m | hexa) & (np.abs(d.X + d.Y - w * 0.86) < 3.0), 6)
        out.append(np.array(d.image([ICE_HEX])))
    return out


ICE_HEX = ["#121a52", "#1a3a92", "#2468cc", "#38a2f0", "#74cffc", "#c6efff", "#ffffff"]


def glint(ramp, r=11, frames=3):
    """A star of four long points that is thrown out and draws in."""
    out, w = [], 2 * r + 3
    c = w / 2
    for f in range(frames):
        g = (0.62, 1.0, 0.55)[f]
        d = D.Ink(w, w)
        m = d.spindle(c, c, 0, r * g, 2.3, 1.15) | d.spindle(c, c, math.pi / 2, r * g, 2.3, 1.15) | d.spindle(c, c, math.pi / 4, r * g * 0.48, 1.6) | d.spindle(c, c, -math.pi / 4, r * g * 0.48, 1.6)
        d.contour(2, 0, over=m)
        d.lay(m, 5)
        d.lay(d.spindle(c, c, 0, r * g * 0.7, 1.2) | d.spindle(c, c, math.pi / 2, r * g * 0.7, 1.2) | d.disc(c, c, 1.6), 6)
        out.append(np.array(d.image([ramp])))
    return out


def rime(w=58, h=26, frames=3, salt=2):
    """Cold air torn along behind it: slim planes, each cut off aslant, thinner the farther back. Ahead is to the right."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        whole = np.zeros((h, w), bool)
        parts = []
        for i in range(6):
            y = h * (0.16 + 0.68 * i / 5) + rnd(i, salt + f, -1.2, 1.2)
            mid = 1 - abs(i - 2.5) / 3.2
            x1, long_ = w - rnd(i, salt, 0, 7) - 3 * (1 - mid), w * (0.40 + 0.50 * mid) * rnd(i, salt + 3 * f, 0.78, 1.0)
            t = 1.0 + 2.1 * mid
            m = d.poly([(x1, y - t), (x1 - 3, y + t), (x1 - long_ + 4, y + 0.4), (x1 - long_, y - 0.2)])
            parts.append((m, 4 if i % 2 else 3, y))
            whole |= m
        d.contour(1, 0, over=whole)
        for m, tone, y in parts:
            d.lay(m, tone)
            d.lay(m & (d.Y < y) & (d.X > w * 0.45), 5)
        out.append(np.array(d.image([ICE_HEX])))
    return out


LANCE = [("Big", 20, 17, -15), ("Neck", 14, 13, -30), ("Butt", 8, 13, -42), ("Mid", 15, 16, 1.5), ("Fore", 10, 15, 16.5), ("Point", 6, 12, 29)]     # width, length, where along it


def ice():
    """A lance of stepped crystal, its edges up; four blades back from its shoulder; a point that is a block's corner; three chips behind."""
    m = Model("Cast_Ice")
    m.add("Lance")
    tone = lambda z0: lambda p: 0.32 + 0.0046 * (p[..., 2] + z0)
    for i, (n, w, l, z) in enumerate(LANCE):
        m.block(n, (w, w, l), (0, 0, z), q_axis("z", 8 * (i % 2)), "Lance", ramp=ICE, tone=tone(z), form=0.34, planes=0.10, wide=11.0, seed=5 + 4 * i, edge=0.22, rough=0.02)
    tip = q_mul(of_columns((1, 0, 0), (0, 0, 1), (0, -1, 0)), CORNER)
    m.block("Tip", (6, 6, 6), (0, 0, 35), tip, "Lance", ramp=ICE, tone=lambda p: 0.62, form=0.30, planes=0.06, edge=0.20, seed=31, rough=0.02)
    for i in range(4):
        a = math.radians(90 * i + 45)
        way = np.array((math.cos(a) * 0.62, math.sin(a) * 0.62, -0.79))
        m.add("Blade%d" % (i + 1), (math.cos(a) * 11.5, math.sin(a) * 11.5, -8), toward(way, 0), of="Lance")
        m.block("B%da" % (i + 1), (7, 7, 15), (0, 0, 5), of="Blade%d" % (i + 1), ramp=ICE, tone=lambda p: 0.34 + 0.010 * p[..., 2], form=0.30, planes=0.09, wide=9, seed=41 + i, edge=0.24, rough=0.02)
        m.block("B%db" % (i + 1), (4, 4, 12), (0, 0, 17), of="Blade%d" % (i + 1), ramp=ICE, tone=lambda p: 0.50 + 0.014 * p[..., 2], form=0.26, seed=51 + i, edge=0.20, rough=0.02)
    for i, (size, at) in enumerate(((7, (5, 4, -58)), (6, (-6, -3, -66)), (5, (1, -5, -75)))):
        m.block("Chip%d" % (i + 1), (size, size, size), at, q_mul(q_axis("y", 40 * i + 20), q_axis("x", 35)), "Lance", ramp=ICE, tone=lambda p: 0.42, form=0.30, planes=0.08, wide=6, seed=61 + i, edge=0.22)
    m.pair("Flake", snowflake(), (0, 0, -8), 1.45)
    m.pair("Glint", glint(ICE_HEX), (0, 0, 37), 1.5)
    m.pair("Rime", rime(), (0, 0, -58), (1.25, 1.1))
    return m


ICE_COMES = ["Neck", "Mid", "Blade1", "Blade3", "Butt", "Fore", "Blade2", "Blade4", "Point", "Tip"]


def ice_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    step = 1 if n < 40 else 2
    many = len(ICE_COMES)
    docks = [0.36 + 0.54 * i / (many - 1) for i in range(many)]
    for f in range(0, c.length + 1, step):
        t = f / n
        # the whole of it: draws back a little as it is done, floats, rolls slowly
        back = -7 * ease(0.74, 1.0, t)
        c.at("Lance", f, 0, 1.5 * math.sin(TAU * f / 50) * share(0.9, 1.3, t), back)
        c.turn("Lance", f, q_axis("z", 42 * t))
        jolt = sum(pop(share(d, d + 0.10, t), 1.9) - share(d, d + 0.10, t) for d in docks)
        c.big("Big", f, pop(share(0, 0.20, t), 1.35) * (1 + 0.07 * jolt))
        k = share(0.0, 0.62, t)
        for s in c.both("Flake"):
            c.big(s, f, (0.55 + 0.55 * ease(0, 0.7, t)) * (1 + 0.03 * math.sin(TAU * f / 20)))
            c.by(s, f, q_axis("z", 30 * t))
        c.pic("Flake", f, min(3, int(k * 4)) if (f // 5) % 5 or t < 0.8 else 4)
    for i, (name, d) in enumerate(zip(ICE_COMES, docks)):
        node = m.nodes[name]
        home = np.array(node.pivot)
        a = TAU * (0.12 + i * 0.382)
        away = np.array((9 * math.sin(3.1 * i), 33 * math.sin(a), 38 * math.cos(a) + 0.35 * home[2]))
        born = max(0.02, d - 0.44)
        rest = node.rot
        loose = q_mul(q_axis("y", rnd(i, 71, -160, 160)), q_axis("x", rnd(i, 72, -80, 80)))
        for f in range(0, c.length + 1, step):
            t = f / n
            k = share(d - 0.14, d, t) ** 2.4                                     # it hangs, and then it is there
            drift = np.array((0, 3 * math.sin(5 * t + i), 3 * math.cos(4 * t + 2 * i))) * (1 - k)
            c.at(name, f, *((away + drift - home) * (1 - k)))
            c.turn(name, f, B.q_slerp(q_mul(loose, q_axis("z", 60 * t)), rest, k))
            grown = pop(share(born, born + 0.15, t), 1.35) * (0.80 + 0.20 * k)
            if name.startswith("Blade"):
                c.grow(name, f, grown)
            else:
                c.big(name, f, grown)
        first = int(born * n)
        c.show(name, 0, False)
        c.show(name, max(1, first))
    # a star where each comes home, and a last one on its point
    for i, (name, d) in enumerate(list(zip(ICE_COMES, docks))):
        f0 = int(round(d * n))
        at = np.array(m.nodes[name].pivot) - np.array(m.nodes["Glint"].pivot)
        last = name == "Tip"
        long_ = 9 if last else 3
        for s in c.both("Glint"):
            c.at(s, f0, *(at + (np.array((0, 0, 4)) if last else 0)))
            c.at(s, min(c.length, f0 + long_ - 1), *(at + (np.array((0, 0, 4)) if last else 0)))
            c.big(s, f0, 1.25 if last else 0.62)
            c.big(s, min(c.length, f0 + long_ - 1), 1.25 if last else 0.62)
            c.show(s, 0, False)
            c.show(s, f0, True)
            c.show(s, f0 + long_, False)
        for j in range(3):
            c.pic("Glint", f0 + j * long_ // 3, j)
    for name in ["Chip1", "Chip2", "Chip3"] + c.both("Rime"):
        c.show(name, 0, False)
    return c


def ice_flies(m):
    c = Clip(m, 24, True, wake=-52)
    for f in range(0, 25, 2):
        a = TAU * f / 24
        c.turn("Lance", f, q_axis("z", 90 * f / 24))
        c.at("Lance", f, 0, 0, 0)
        for i in range(3):
            n = "Chip%d" % (i + 1)
            c.by(n, f, q_mul(q_axis("y", 360 * f / 24), q_axis("x", 360 * f / 24)))
            c.at(n, f, 2 * math.sin(a + 2 * i), 2 * math.cos(a + 2 * i), 5 * math.sin(a + i))
        for s in c.both("Rime"):
            c.big(s, f, (1 + 0.10 * math.sin(2 * a), 1 + 0.06 * math.cos(2 * a), 1))
        for s in c.both("Glint"):
            c.big(s, f, 0.62 + 0.12 * math.sin(2 * a))
    c.flick("Rime", 4)
    c.flick("Glint", 4, order=[0, 1, 0])
    for s in c.both("Flake"):
        c.show(s, 0, False)
    return c


def ice_goes(m):
    """It breaks in the hand, the flake opens wide and is gone."""
    c = Clip(m, 24)
    parts = {n: 26 for n, _w, _l, _z in LANCE}
    parts.update({"Blade%d" % (i + 1): 34 for i in range(4)})
    parts["Tip"] = 40
    for i, (name, far) in enumerate(parts.items()):
        home = np.array(m.nodes[name].pivot)
        way = np.array((math.sin(2.1 * i), 0.55 * math.cos(1.7 * i) + 0.35, math.cos(2.9 * i))) + home / 40
        way = way / np.linalg.norm(way)
        for f in range(0, 23, 2):
            k = D.out(f / 22, 2.0)
            c.at(name, f, *(way * far * k + np.array((0, -16 * (f / 22) ** 2, 0))))
            c.by(name, f, q_mul(q_axis("x", 200 * k * (1 if i % 2 else -1)), q_axis("y", 150 * k)))
            size = max(0.03, 1 - ease(0.35, 1.0, f / 22))
            if name.startswith("Blade"):
                c.grow(name, f, size)
            else:
                c.big(name, f, size)
        c.show(name, 0)
        c.show(name, 22, False)
    for f in range(0, 25, 2):
        k = f / 24
        for s in c.both("Flake"):
            c.big(s, f, max(0.03, (1.1 + 0.9 * D.out(k, 2.5)) * (1 - ease(0.45, 0.95, k))))
            c.by(s, f, q_axis("z", 30 + 40 * k))
    c.pic("Flake", 0, 4)
    c.pic("Flake", 5, 3)
    for s in c.both("Flake"):
        c.show(s, 0)
        c.show(s, 23, False)
    for name in ["Chip1", "Chip2", "Chip3"] + c.both("Rime") + c.both("Glint"):
        c.show(name, 0, False)
    return c


# ================================================================================================ light
def sun_disc(r=27, frames=5, rays=16):
    """A disc of light that opens from its middle: a ring of small plates, and rays by turns long and short."""
    out, w = [], 2 * r + 3
    c = w / 2
    for f in range(frames):
        g = (0.30, 0.55, 0.80, 1.0, 1.0)[f]
        d = D.Ink(w, w)
        m = np.zeros((w, w), bool)
        hot = np.zeros((w, w), bool)
        for k in range(rays):
            a = TAU * (k + 0.5) / rays
            far = r * g * (1.0 if k % 2 == 0 else 0.76)
            near = r * g * 0.60
            m |= d.stroke(c + near * math.cos(a), c + near * math.sin(a), c + far * math.cos(a), c + far * math.sin(a), 1.7, 0.5)
            hot |= d.stroke(c + near * math.cos(a), c + near * math.sin(a), c + far * 0.92 * math.cos(a), c + far * 0.92 * math.sin(a), 0.75, 0.4)
        ring = d.ring(c, c, r * g * 0.60, 2.6)
        parts = (d.turn(c, c) * rays) % 1.0
        ring &= np.abs(parts - 0.5) < 0.40
        inner = d.ring(c, c, r * g * 0.40, 1.3)
        d.contour(0, 0, over=m | ring | inner)
        d.lay(m, 3)
        d.lay(hot, 5)
        d.lay(ring, 4)
        d.lay(inner, 3)
        if f == frames - 1:
            d.lay(ring & (np.abs(((d.turn(c, c) + 0.1) * 4) % 1.0 - 0.5) < 0.16), 6)
        out.append(np.array(d.image([D.LIGHT])))
    return out


def spear_light(w=66, h=26, frames=3, salt=4):
    """The light it draws behind it: a broad tapered blade of it, notched at its end, two thinner ones beside, ahead to the right."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        y = h / 2
        m = d.stroke(w - 1, y, 5 + 4 * f, y, 6.2, 0.6) | d.stroke(w - 8, y - 9.0, 24 - 6 * f, y - 6.0, 1.7, 0.5) | d.stroke(w - 8, y + 9.0, 14 + 6 * f, y + 6.0, 1.7, 0.5)
        d.contour(0, 0, over=m)
        d.lay(m, 2)
        d.lay(d.stroke(w - 1, y, 14 + 4 * f, y, 4.4, 0.6) | d.stroke(w - 8, y - 9.0, 34 - 6 * f, y - 6.6, 0.8, 0.4) | d.stroke(w - 8, y + 9.0, 24 + 6 * f, y + 6.6, 0.8, 0.4), 3)
        d.lay(d.stroke(w - 1, y, 26 + 3 * f, y, 2.4, 0.5), 5)
        out.append(np.array(d.image([D.LIGHT])))
    return out


PETALS = 8
_U, _V, _N = np.array((0.0, 0, 1)), np.array((_S, _C, 0.0)), np.array((-_C, _S, 0.0))    # the disc's right, its up, and the way it looks: to the band's eye


def laid(z, y):
    """The turn that lays +Z along one direction and +Y as near as can be along another."""
    z = np.array(z, float) / np.linalg.norm(z)
    x = np.cross(y, z)
    x = x / (np.linalg.norm(x) or 1.0)
    return of_columns(x, np.cross(z, x), z)


def petal_poses(k):
    """Where a petal's root is and how it is turned: shut, open, and in the spear."""
    a = TAU * k / PETALS
    d = _U * math.cos(a) + _V * math.sin(a)
    shut = (d * 3.5 + _N * 2, laid(_N * 0.96 + d * 0.28, d))
    wide = (d * 7.5, laid(d * 0.985 + _N * 0.17, _N))
    b = TAU * (k // 2) / 4 + (TAU / 8 if k % 2 else 0)
    e = np.array((math.cos(b), math.sin(b), 0.0))
    if k % 2 == 0:
        spear = (e * 8.6 + np.array((0, 0, 10)), laid(np.array((0, 0, 1.0)) - e * 0.30, e))
    else:
        spear = (e * 3.0 + np.array((0, 0, -16)), laid(np.array((0, 0, -0.80)) + e * 0.60, e))
    return shut, wide, spear


def light():
    """A white gem, eight petals of brass and gold round it, a disc of drawn light behind them; and the shaft it becomes."""
    m = Model("Cast_Light")
    m.block("Gem", (12, 12, 12), turn=CORNER, ramp=BRASS, tone=lambda p: 0.76, form=0.12, planes=0.05, wide=6, edge=0.12, seed=3)
    for k in range(PETALS):
        at, q = petal_poses(k)[1]
        n = "Petal%d" % (k + 1)
        m.add(n, tuple(at), q)
        like = "Petal%d" % ((k % 2) + 1)
        # brass at its root and along its edges, gold in its middle
        m.block(n + "a", (9, 3, 17), (0, 0, 8.5), of=n, ramp=BRASS, tone=lambda p: 0.30 + 0.016 * p[..., 2] + 0.17 * (np.abs(p[..., 0]) < 1.2) - 0.13 * (np.abs(p[..., 0]) > 3.4), form=0.20, seed=9 + k % 2, edge=0.14,
                like=like + "a" if k > 1 else None)
        m.block(n + "b", (5, 2, 10), (0, 0, 21), of=n, ramp=BRASS, tone=lambda p: 0.47 + 0.016 * p[..., 2] + 0.14 * (np.abs(p[..., 0]) < 1.0), form=0.16, seed=15 + k % 2, edge=0.12, like=like + "b" if k > 1 else None)
    m.block("Shaft", (8, 8, 48), (0, 0, -4), ramp=BRASS, tone=lambda p: 0.62 + 0.006 * p[..., 2], form=0.16, seed=21, edge=0.10, planes=0.04)
    tip = q_mul(of_columns((1, 0, 0), (0, 0, 1), (0, -1, 0)), CORNER)
    m.block("Tip", (8, 8, 8), (0, 0, 38), tip, ramp=BRASS, tone=lambda p: 0.72, form=0.16, seed=23, edge=0.12)
    m.pair("Disc", sun_disc(), tuple(-_N * 0), 1.35)
    m.pair("Glint", glint(D.LIGHT, 12), (0, 0, 38), 1.6)
    m.pair("Beam", spear_light(), (0, 0, -50), (1.25, 1.1))
    return m


def light_gathers(m, ms, stays=False):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    step = 1 if n < 40 else 2
    shuts = 9.0 if stays else 0.74                                               # when the flower closes into the spear (a share of the wind-up)
    for k in range(PETALS):
        node = "Petal%d" % (k + 1)
        home = np.array(m.nodes[node].pivot)
        (p0, q0), (p1, q1), (p2, q2) = petal_poses(k)
        opens = 0.10 + 0.045 * k
        for f in range(0, c.length + 1, step):
            t = f / n
            o = pop(share(opens, opens + 0.34, t), 1.12)
            v = ease(shuts + 0.012 * k, shuts + 0.17 + 0.012 * k, t)
            sway = 0.05 * math.sin(TAU * f / 30 + k) * share(0.5, 0.8, t) * (1 - v)
            at = p0 + (p1 - p0) * o
            q = B.q_slerp(q0, q1, min(1.0, o)) if o <= 1 else q_mul(q1, q_axis("x", 14 * (o - 1) / 0.12))
            q = q_mul(q, q_axis("x", 57 * sway))
            c.at(node, f, *(at + (p2 - at) * v - home))
            c.turn(node, f, B.q_slerp(q, q2, v))
            c.grow(node, f, pop(share(opens - 0.10, opens + 0.10, t), 1.15) * (1.0 - 0.04 * v))
    for f in range(0, c.length + 1, step):
        t = f / n
        v = ease(shuts, shuts + 0.18, t)
        c.big("Gem", f, pop(share(0, 0.16, t), 1.5) * (1 + 0.10 * math.sin(TAU * f / 22)) * (1 - 0.45 * v))
        c.by("Gem", f, q_axis("y", 150 * t))
        for s in c.both("Disc"):
            c.big(s, f, max(0.03, (0.86 + 0.14 * ease(0.2, 0.9, t)) * (1 - 0.72 * ease(shuts + 0.02, shuts + 0.20, t))))
            c.by(s, f, q_axis("z", 24 * t))
        o = share(0.06, 0.56, t)
        c.pic("Disc", f, min(3, int(o * 4)) if o < 1 or (f // 6) % 3 else 4)
        c.big("Shaft", f, (0.5 + 0.5 * v, 0.5 + 0.5 * v, max(0.04, v)))
        c.big("Tip", f, v)
    if stays:
        for s in ["Shaft", "Tip"] + c.both("Glint"):
            c.show(s, 0, False)
    else:
        first = int(shuts * n)
        c.show("Shaft", 0, False), c.show("Shaft", first)
        c.show("Tip", 0, False), c.show("Tip", first + 1)
        f0 = int(round(0.93 * n))
        for s in c.both("Glint"):
            c.show(s, 0, False), c.show(s, f0), c.show(s, f0 + 9, False)
        for s in c.both("Disc"):
            c.show(s, 0), c.show(s, int(round((shuts + 0.20) * n)), False)
        for j in range(3):
            c.pic("Glint", f0 + 3 * j, j)
    for s in c.both("Beam"):
        c.show(s, 0, False)
    return c


def light_flies(m):
    c = Clip(m, 24, True, wake=-34)
    for k in range(PETALS):
        node = "Petal%d" % (k + 1)
        home = np.array(m.nodes[node].pivot)
        at, q = petal_poses(k)[2]
        for f in range(0, 25, 4):
            turn = q_axis("z", 90 * f / 24)
            r = B.q_to_mat(turn)[:3, :3]
            c.at(node, f, *(r @ at - home))
            c.turn(node, f, q_mul(turn, q))
    for f in range(0, 25, 2):
        a = TAU * f / 24
        c.big("Gem", f, 0.55)
        c.at("Gem", f, 0, 0, 0)
        c.big("Shaft", f, (1 + 0.10 * math.sin(2 * a), 1 + 0.10 * math.sin(2 * a), 1))
        c.big("Tip", f, 1.0)
        for s in c.both("Beam"):
            c.big(s, f, (1 + 0.08 * math.sin(2 * a), 1 + 0.10 * math.cos(2 * a), 1))
        for s in c.both("Glint"):
            c.big(s, f, 0.80 + 0.14 * math.sin(2 * a))
    c.flick("Beam", 4)
    c.flick("Glint", 4, order=[0, 1, 0])
    for s in c.both("Disc"):
        c.show(s, 0, False)
    return c


def light_goes(m):
    """The flower is open: its petals leave it on their own ways, slowly for light, and the disc opens wide."""
    c = Clip(m, 30)
    for k in range(PETALS):
        node = "Petal%d" % (k + 1)
        home = np.array(m.nodes[node].pivot)
        (_p0, _q0), (p1, q1), _spear = petal_poses(k)
        d = p1 / np.linalg.norm(p1)
        for f in range(0, 31, 2):
            g = D.out(f / 30, 2.2)
            c.at(node, f, *(p1 + d * 34 * g + np.array((0, 12 * g * g, 0)) - home))
            c.turn(node, f, q_mul(q1, q_axis("x", -70 * g)))
            c.grow(node, f, max(0.03, 1 - ease(0.45, 1.0, f / 30)))
        c.show(node, 0), c.show(node, 29, False)
    for f in range(0, 31, 2):
        g = f / 30
        c.big("Gem", f, max(0.03, (1 + 0.8 * D.out(g, 3)) * (1 - ease(0.25, 0.7, g))))
        for s in c.both("Disc"):
            c.big(s, f, max(0.03, (1 + 0.75 * D.out(g, 2.5)) * (1 - ease(0.55, 1.0, g))))
            c.by(s, f, q_axis("z", 24 + 30 * g))
    c.pic("Disc", 0, 4), c.pic("Disc", 6, 3)
    c.show("Gem", 0), c.show("Gem", 21, False)
    for s in c.both("Disc"):
        c.show(s, 0), c.show(s, 29, False)
    for s in ["Shaft", "Tip"] + c.both("Glint") + c.both("Beam"):
        c.show(s, 0, False)
    return c


# ================================================================================================ storm
COPPER = tones(["#2a0f08", "#6a2c14", "#a84e22", "#d97c3a", "#f4b06a", "#ffe2b4", "#fff6e4"])


def arc(w=52, h=20, frames=6, salt=1):
    """A spark that jumps from one end of the picture to the other: drawn, gone, drawn another way."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        if f % 2 == 0:
            y0, y1 = h * (0.5 + 0.2 * math.sin(3.1 * f)), h * (0.5 + 0.2 * math.cos(2.3 * f))
            line = D.zigzag(1.5, y0, w - 1.5, y1, 7, h * 0.34, salt + 7 * f)
            d.bolt(line, 0.9, 2.3, tones=(6, 4, 1))
            x, y = line[3]
            d.bolt(D.zigzag(x, y, x + 9 * (1 if f % 4 else -1), 1.5 if y > h / 2 else h - 1.5, 3, 2.5, salt + 40 + f), 0.6, 1.5, tones=(5, 3, 1))
        out.append(np.array(d.image([D.STORM])))
    return out


def ball(r=13, frames=5, salt=5):
    """Lightning wound up in a ball: a white heart, and crooked arms that are never where they were."""
    out, w = [], 2 * r + 3
    c = w / 2
    for f in range(frames):
        d = D.Ink(w, w)
        for i in range(6):
            a = TAU * (i / 6 + 0.11 * f) + rnd(i, salt + f, -0.2, 0.2)
            far = r * rnd(i, salt + 3 * f, 0.72, 1.0)
            d.bolt(D.zigzag(c, c, c + far * math.cos(a), c + far * math.sin(a), 4, 3.0, salt + 11 * i + 5 * f), 0.7, 1.9, tones=(5, 4, 1))
        m = d.disc(c, c, r * 0.42)
        d.contour(1, 0, over=m)
        d.lay(m, 4), d.lay(d.disc(c, c, r * 0.32), 5), d.lay(d.disc(c - 0.8, c - 0.8, r * 0.20), 6)
        out.append(np.array(d.image([D.STORM])))
    return out


def jumps(w=86, h=40, frames=4, salt=9):
    """The way it came, as lightning: from its head at the right to nothing at the left, drawn anew every time."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        line = D.zigzag(w - 2, h / 2, 3, h * rnd(f, salt, 0.3, 0.7), 8, h * 0.33, salt + 13 * f)
        d.bolt(line, 1.5, 3.4, tones=(6, 4, 1))
        for k in (2, 4):
            x, y = line[k]
            d.bolt(D.zigzag(x, y, x - 16, 3 if (k + f) % 2 else h - 3, 3, 3.5, salt + 60 + 7 * f + k), 0.8, 2.0, tones=(5, 3, 1))
        out.append(np.array(d.image([D.STORM])))
    return out


SPLINTERS = 4
LONG = (1.0, 0.72, 0.88, 0.62)                                                  # no two of a length, and each leans its own way out of the ring
LEANS = (14, -26, 32, -12)


def storm():
    """Four splinters of copper round a ball of lightning, sparks jumping between them; laid along each other they are a dart."""
    m = Model("Cast_Storm")
    for i in range(SPLINTERS):
        n = "Splinter%d" % (i + 1)
        m.add(n, (0, 0, 0))
        like = "Splinter1" if i else None
        m.block(n + "a", (6, 6, 22), (0, 0, 0), q_axis("z", 45), n, ramp=COPPER, tone=lambda p: 0.31 + 0.008 * p[..., 2], form=0.32, planes=0.07, wide=8, edge=0.24, seed=3 + i, like=like and like + "a")
        m.block(n + "b", (4, 4, 14), (0, 0, 17), q_axis("z", 45), n, ramp=COPPER, tone=lambda p: 0.42 + 0.018 * p[..., 2], form=0.28, edge=0.20, seed=13 + i, like=like and like + "b")
        m.block(n + "c", (3, 3, 9), (0, 1.5, -14), q_axis("x", -14), n, ramp=COPPER, tone=lambda p: 0.20, form=0.26, edge=0.18, seed=23 + i, like=like and like + "c")
    m.pair("Ball", ball(), (0, 0, 0), 1.35)
    for i in range(3):
        m.pair("Arc%d" % (i + 1), arc(salt=1 + 20 * i), (0, 0, 0), 1.0, roll=120 * i + 30)
    m.pair("Jumps", jumps(), (0, 0, -44), (1.15, 1.0))
    return m


def splinter_at(i, t, far):
    """Where a splinter stands in the ring as seen from the side, and its turn: it points along the ring."""
    a = TAU * (i / SPLINTERS + t)
    at = np.array((0.35 * far * math.sin(a + 0.8), 0.92 * far * math.sin(a), far * math.cos(a)))
    lean = math.radians(LEANS[i])
    ahead = np.array((0.35 * math.cos(a + 0.8), 0.92 * math.cos(a), -math.sin(a))) * math.cos(lean) + at / max(1.0, np.linalg.norm(at)) * math.sin(lean)
    return at, toward(ahead, 0)


DART = [((0, 0, 14), (0, 0, 1)), ((4.5, 3.0, -8), (0.10, 0.10, 1)), ((-4.5, 2.6, -10), (-0.10, 0.08, 1)), ((0, -5.0, -12), (0, -0.14, 1))]


def storm_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    for i in range(SPLINTERS):
        node = "Splinter%d" % (i + 1)
        born = 0.04 + 0.10 * i
        d_at, d_way = DART[i]
        dq = toward(d_way, 90 * i)
        for f in range(0, c.length + 1, 1 if n < 40 else 2):
            t = f / n
            far = 34 - 13 * ease(0.15, 0.80, t)
            at, q = splinter_at(i, 1.15 * t ** 1.4, far)
            v = ease(0.80, 0.94, t)
            jump = np.array((0, 2.2 * math.sin(40 * t + 9 * i), 2.2 * math.cos(31 * t + 5 * i))) * (1 - v)
            c.at(node, f, *(at * (1 - v) + np.array(d_at) * v + jump))
            c.turn(node, f, B.q_slerp(q, dq, v))
            c.grow(node, f, pop(share(born, born + 0.14, t), 1.3) * (1 - v + v / LONG[i]) * LONG[i])
        c.show(node, 0, False), c.show(node, max(1, int(born * n)))
    for f in range(0, c.length + 1, 2):
        t = f / n
        for s in c.both("Ball"):
            c.big(s, f, (0.25 + 0.80 * ease(0.1, 0.9, t)) * (1 + 0.08 * math.sin(TAU * f / 7)) * (1 - 0.30 * ease(0.84, 0.95, t)))
            c.by(s, f, q_axis("z", 37 * (f // 4)))
    c.flick("Ball", 3)
    for i in range(3):
        name = "Arc%d" % (i + 1)
        for f in range(0, c.length + 1, 3):                                     # each jump lies another way round the ring
            t = f / n
            far = 34 - 13 * ease(0.15, 0.80, t)
            a = TAU * ((i / 3.0) + 0.29 * (f // 6) + 0.6 * t)
            for s, side in ((name, 1), (name + "_o", -1)):
                c.at(s, f, 0, 0.45 * far * math.sin(a), 0.45 * far * math.cos(a))
                c.turn(s, f, q_mul(SIDES["" if side > 0 else "_o"], q_axis("z", side * (math.degrees(a) + 90 + 25 * math.sin(f)))))
                c.big(s, f, (far * 1.25 / 52 * (1.0 if t < 0.84 else 0.8), 0.9, 1))
        for s in c.both(name):
            c.show(s, 0, False), c.show(s, max(1, int((0.14 + 0.08 * i) * n)))
        c.flick(name, 3, start=2 * i + i % 2)
    for s in c.both("Jumps"):
        c.show(s, 0, False)
    return c


def storm_flies(m):
    """It goes in jumps: every twentieth of a second it is a hand's breadth beside where it was, and the way behind it is drawn anew."""
    c = Clip(m, 24, True, wake=-40)
    off = [(0, 0), (3, 7), (-3, -5), (2, 4), (-2, -8), (3, 2), (-3, 7), (0, -4)]
    for f in range(0, 25):
        k = min(f // 3, 7) if f < 24 else 0
        x, y = off[k]
        for i in range(SPLINTERS):
            node = "Splinter%d" % (i + 1)
            at, way = DART[i]
            c.at(node, f, at[0] + x, at[1] + y, at[2])
            c.turn(node, f, toward(way, 90 * i + 45 * (k if f < 24 else 0)))
        for s in c.both("Ball"):
            c.at(s, f, x, y, 10), c.big(s, f, 0.80 + 0.12 * (k % 2)), c.by(s, f, q_axis("z", 50 * k))
        for s in c.both("Jumps"):
            c.at(s, f, x, y, 0)
    c.flick("Ball", 3), c.flick("Jumps", 3)
    for i in (1, 2):
        for s in c.both("Arc%d" % (i + 1)):
            c.show(s, 0, False)
    for f in range(0, 25, 3):
        for s, side in (("Arc1", 1), ("Arc1_o", -1)):
            c.at(s, f, 0, 0, -2), c.turn(s, f, q_mul(SIDES["" if side > 0 else "_o"], q_axis("z", side * 90 * ((f // 3) % 2)))), c.big(s, f, (0.8, 0.9, 1))
    c.flick("Arc1", 3)
    return c


def storm_goes(m):
    c = Clip(m, 22)
    for i in range(SPLINTERS):
        node = "Splinter%d" % (i + 1)
        at, way = np.array(DART[i][0], float), DART[i][1]
        q0 = toward(way, 90 * i)
        out_, q1 = splinter_at(i, 0.12, 52)
        for f in range(0, 23, 2):
            k = D.out(f / 22, 2.4)
            c.at(node, f, *(at + (out_ - at) * k)), c.turn(node, f, B.q_slerp(q0, q1, k)), c.grow(node, f, max(0.03, (1 - k + k * LONG[i]) * (1 - ease(0.4, 1, f / 22))))
        c.show(node, 0), c.show(node, 21, False)
    for f in range(0, 23, 2):
        for s in c.both("Ball"):
            c.big(s, f, max(0.03, (0.8 + 1.1 * D.out(f / 22, 3)) * (1 - ease(0.45, 0.9, f / 22)))), c.by(s, f, q_axis("z", 50 * (f // 3)))
        for i in range(3):
            for s, side in (("Arc%d" % (i + 1), 1), ("Arc%d_o" % (i + 1), -1)):
                a = 120 * i + 40 * (f // 3)
                c.turn(s, f, q_mul(SIDES["" if side > 0 else "_o"], q_axis("z", side * a))), c.big(s, f, (1.0 + 0.5 * f / 22, 1.1, 1))
    c.flick("Ball", 3)
    for i in range(3):
        c.flick("Arc%d" % (i + 1), 3, start=i)
        for s in c.both("Arc%d" % (i + 1)):
            c.show(s, 0), c.show(s, 17, False)
    for s in c.both("Ball"):
        c.show(s, 0), c.show(s, 20, False)
    for s in c.both("Jumps"):
        c.show(s, 0, False)
    return c


# ================================================================================================ arcane
VIOLET_HEX = ["#1c0f3a", "#3b1d78", "#6a2fc0", "#a24bf0", "#d48cff", "#f1d6ff", "#ffffff"]
VIOLET = tones(VIOLET_HEX)
RUNES = ["#.#|###|.#.|.#.", "###|#..|.##|#..", ".#.|#.#|###|.#.", "##.|.#.|.##|##.", "#.#|.#.|#.#|###", ".##|#..|###|..#"]


def rune_ring(r=24, many=6, frames=3):
    """A thin ring with a mark on it every so often, each on a small dark stone; a gleam goes from mark to mark."""
    out, w = [], 2 * r + 11
    c = w / 2
    for f in range(frames):
        d = D.Ink(w, w)
        ring = d.ring(c, c, r, 2.0)
        gaps = np.abs(((d.turn(c, c) * many) + 0.5) % 1.0 - 0.5) < 0.17
        thin = d.ring(c, c, r - 3.6, 1.0) & (np.abs(((d.turn(c, c) * many * 2) + 0.5) % 1.0 - 0.5) > 0.30)
        d.contour(0, 0, over=(ring & ~gaps) | thin)
        d.lay(ring & ~gaps, 4), d.lay(thin, 3)
        for k in range(many):
            a = TAU * k / many
            x, y = c + (r - 0.8) * math.cos(a), c + (r - 0.8) * math.sin(a)
            lit = (k % frames) == f
            d.lay(d.disc(x, y, 4.9), 0), d.lay(d.disc(x, y, 4.0), 1 if not lit else 2)
            for j, row in enumerate(RUNES[k % 6].split("|")):
                for i, ch in enumerate(row):
                    if ch == "#":
                        d.dot(x - 1 + i, y - 1.5 + j, 1, 6 if lit else 5)
        out.append(np.array(d.image([VIOLET_HEX])))
    return out


def tick_ring(r=16, many=12):
    """A ring of ticks, long and short by turns."""
    w = 2 * r + 3
    c = w / 2
    d = D.Ink(w, w)
    m = d.ring(c, c, r * 0.70, 1.4)
    for k in range(many):
        a = TAU * k / many
        m |= d.stroke(c + r * 0.74 * math.cos(a), c + r * 0.74 * math.sin(a), c + r * (0.98 if k % 2 == 0 else 0.86) * math.cos(a), c + r * (0.98 if k % 2 == 0 else 0.86) * math.sin(a), 0.9, 0.6)
    d.contour(1, 0, over=m)
    d.lay(m, 3), d.lay(m & ~d.disc(c, c, r * 0.80), 4)
    return np.array(d.image([VIOLET_HEX]))


def dark_orb(r=12, frames=3):
    """An orb whose heart is dark: light only at its rim, and a crescent of it that wanders."""
    out, w = [], 2 * r + 3
    c = w / 2
    for f in range(frames):
        a = TAU * f / frames
        d = D.Ink(w, w)
        m = d.disc(c, c, r)
        d.lay(m, 1), d.lay(m & ~d.disc(c, c, r - 1.4), 3)
        d.lay(m & ~d.disc(c + 2.6 * math.cos(a), c + 2.6 * math.sin(a), r - 2.2), 4)
        d.lay(m & ~d.disc(c + 1.8 * math.cos(a), c + 1.8 * math.sin(a), r - 1.0), 6)
        d.lay(d.disc(c, c, r * 0.52), 0)
        d.dot(c - 3, c - 4, 2, 5)
        out.append(np.array(d.image([VIOLET_HEX])))
    return out


def arcane():
    """A gem of two cubes through each other, three prisms that go round it, two rings of marks; an orb with a dark heart at the end."""
    m = Model("Cast_Arcane")
    m.add("Gem")
    m.block("GemA", (13, 13, 13), turn=CORNER, of="Gem", ramp=VIOLET, tone=lambda p: 0.32, form=0.34, planes=0.12, wide=7, edge=0.24, seed=3)
    m.block("GemB", (11, 11, 11), turn=q_mul(q_axis("y", 45), q_axis("x", 45)), of="Gem", ramp=VIOLET, tone=lambda p: 0.44, form=0.30, planes=0.10, wide=6, edge=0.24, seed=8)
    for i in range(3):
        n = "Prism%d" % (i + 1)
        like = "Prism1" if i else None
        m.add(n)
        m.block(n + "a", (7, 7, 13), (0, 0, 0), of=n, ramp=VIOLET, tone=lambda p: 0.26, form=0.34, planes=0.10, wide=7, edge=0.26, seed=13, like=like and like + "a")
        m.block(n + "b", (4, 4, 8), (0, 0, 10), of=n, ramp=VIOLET, tone=lambda p: 0.42, form=0.30, edge=0.22, seed=17, like=like and like + "b")
        m.block(n + "c", (4, 4, 8), (0, 0, -10), of=n, ramp=VIOLET, tone=lambda p: 0.42, form=0.30, edge=0.22, seed=17, like=(like or n) + "b")
    m.pair("Ring", rune_ring(), (0, 0, 0), 1.3)
    m.pair("Ticks", tick_ring(), (0, 0, 0), 1.3)
    m.pair("Orb", dark_orb(), (0, 0, 0), 1.0)
    return m


def arcane_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    for f in range(0, c.length + 1, 1 if n < 32 else 2):
        t = f / n
        end = ease(0.80, 0.98, t)
        beat = 1 + 0.05 * math.sin(TAU * f / 12)
        c.turn("Gem", f, q_mul(q_axis("y", 260 * t), q_axis("x", 24 * math.sin(4 * t))))
        c.grow("Gem", f, pop(share(0, 0.18, t), 1.4) * (1 - 0.35 * end) * beat)
        draw = 1.20 - 0.30 * ease(0.05, 0.85, t) - 0.15 * end                    # it draws in
        for s, way in (("Ring", 1), ("Ring_o", -1)):
            c.big(s, f, max(0.03, draw * pop(share(0.02, 0.20, t), 1.0)))
            c.by(s, f, q_axis("z", way * (-120 * t - 40 * end)))
        for s, way in (("Ticks", 1), ("Ticks_o", -1)):
            c.big(s, f, max(0.03, (1.30 - 0.40 * ease(0.1, 0.9, t)) * pop(share(0.12, 0.30, t), 1.0)))
            c.by(s, f, q_axis("z", way * (170 * t + 60 * end)))
        for i in range(3):
            p = "Prism%d" % (i + 1)
            a = TAU * (i / 3 + 0.9 * t ** 1.3)
            far = 33 - 9 * ease(0.1, 0.85, t) - 12 * end
            c.at(p, f, 0.75 * far * math.sin(a), 0.42 * far * math.cos(a) * (1 if i % 2 else -1), far * math.cos(a))
            c.turn(p, f, q_mul(q_axis("y", 200 * t + 120 * i), q_axis("x", 80 + 25 * math.sin(5 * t + i))))
            c.grow(p, f, pop(share(0.06 + 0.08 * i, 0.22 + 0.08 * i, t), 1.3) * (1 - 0.5 * end))
        for s in c.both("Orb"):
            c.big(s, f, max(0.03, 1.15 * end * beat))
    c.flick("Ring", 6), c.flick("Orb", 4)
    first = int(0.80 * n)
    for s in c.both("Orb"):
        c.show(s, 0, False), c.show(s, first)
    for s in c.both("Ticks"):
        c.show(s, 0, False), c.show(s, max(1, int(0.12 * n)))
    return c


def arcane_goes(m):
    """The rings are thrown out, wide and thin, the prisms with them; the orb is gone: it left."""
    c = Clip(m, 24)
    for f in range(0, 25, 2):
        g = f / 24
        k = D.out(g, 2.6)
        c.grow("Gem", f, max(0.03, 0.65 * (1 - ease(0, 0.3, g))))
        for s, way in (("Ring", 1), ("Ring_o", -1)):
            c.big(s, f, max(0.03, (0.75 + 1.15 * k) * (1 - ease(0.62, 1.0, g)))), c.by(s, f, q_axis("z", way * (-160 - 60 * k)))
        for s, way in (("Ticks", 1), ("Ticks_o", -1)):
            c.big(s, f, max(0.03, (0.9 + 0.6 * k) * (1 - ease(0.35, 0.75, g)))), c.by(s, f, q_axis("z", way * (230 + 90 * k)))
        for i in range(3):
            a = TAU * (i / 3 + 0.9)
            far = 12 + 40 * k
            c.at("Prism%d" % (i + 1), f, 0.75 * far * math.sin(a), 0.42 * far * math.cos(a) * (1 if i % 2 else -1), far * math.cos(a))
            c.turn("Prism%d" % (i + 1), f, q_mul(q_axis("y", 200 + 120 * i + 160 * k), q_axis("x", 90)))
            c.grow("Prism%d" % (i + 1), f, max(0.03, 0.5 * (1 - ease(0.4, 1, g))))
    c.flick("Ring", 6)
    for n_, last in (("Gem", 8), ("Ring", 23), ("Ring_o", 23), ("Ticks", 18), ("Ticks_o", 18), ("Prism1", 23), ("Prism2", 23), ("Prism3", 23)):
        c.show(n_, 0), c.show(n_, last, False)
    for s in c.both("Orb"):
        c.show(s, 0, False)
    return c


# ================================================================================================ earth
ROCK = tones(["#1c1512", "#3b2c22", "#64503f", "#8d755e", "#b59d80", "#dcc9a8", "#f8ecd2"])


def dust_ring(r=26, frames=5):
    """Dust that rolls out from round the feet, seen from above: puffs on a ring, eaten from inside as it widens."""
    out, w = [], 2 * r + 3
    c = w / 2
    for f in range(frames):
        d = D.Ink(w, w)
        g = (0.52, 0.70, 0.84, 0.94, 1.0)[f]
        puffs = []
        for i in range(11):
            a = TAU * (i / 11 + rnd(i, 61, -0.02, 0.02))
            far = (r - 6) * g * rnd(i, 62, 0.90, 1.04)
            puffs.append((c + far * math.cos(a), c + far * math.sin(a), rnd(i, 63, 4.2, 6.2) * (0.80, 1.0, 1.0, 0.86, 0.6)[f], (0, 0, 0.18, 0.45, 0.72)[f]))
        d.cloud(puffs, tones=(4, 3), contour=1, frm=(c, c))
        out.append(np.array(d.image([D.DUST])))
    return out


SLABS = [(26, 11, 18), (20, 14, 15), (24, 10, 20), (18, 13, 16), (22, 11, 17), (17, 12, 14)]


def earth():
    """Six slabs that the ground lets go of round the feet, chips over them, and dust that rolls out underneath."""
    m = Model("Cast_Earth")
    for i, size in enumerate(SLABS):
        a = TAU * (i / len(SLABS) + 0.04)
        far = 45 + 4 * (i % 2)
        n = "Slab%d" % (i + 1)
        m.add(n, (far * math.sin(a), 0, far * math.cos(a)), q_axis("y", math.degrees(a) + 14 * (i % 3 - 1)))
        # broken stone: its top a worn face, its sides in layers, a crack through it
        m.block(n + "a", size, (0, 0, 0), q_axis("z", 6 * (i % 3 - 1)), n, ramp=ROCK, tone=lambda p: 0.44 + 0.06 * (np.floor(p[..., 1] / 3.0) % 2), form=0.34, rough=0.07, edge=0.22, planes=0.05, wide=9, seed=5 + 7 * i, glows=False,
                veins=(ROCK, lambda p: 0.17, 17.0, 0.22))
        m.block(n + "b", (size[0] - 9, 6, size[2] - 7), (2 * (i % 2) - 1, -size[1] / 2 - 2, 1), q_axis("y", 9), n, ramp=ROCK, tone=lambda p: 0.26, form=0.26, rough=0.08, edge=0.16, seed=9 + 7 * i, glows=False)
    for i in range(5):
        a = TAU * (i / 5 + 0.13)
        k = (7, 6, 8, 5, 6)[i]
        m.block("Chip%d" % (i + 1), (k, k, k), (34 * math.sin(a), 0, 34 * math.cos(a)), q_mul(q_axis("y", 50 * i), q_axis("x", 30)), ramp=ROCK, tone=lambda p: 0.52, form=0.34, rough=0.06, edge=0.2, seed=71 + i, glows=False)
    m.flat("Dust", dust_ring(), (0, 1.2, 0), q_axis("x", -90), 2.3, glows=False)
    return m


def earth_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    for i in range(len(SLABS)):
        node = "Slab%d" % (i + 1)
        born = 0.02 + 0.085 * ((i * 5) % 6)
        high = (30, 44, 24, 50, 34, 42)[i]
        for f in range(0, c.length + 1, 1 if n < 40 else 2):
            t = f / n
            up = pop(share(born, born + 0.46, t), 1.14)
            shake = 1.1 * math.sin(2.1 * f + i) * share(born, born + 0.1, t) * (1 - share(born + 0.3, born + 0.5, t))
            bob = 1.8 * math.sin(TAU * f / 34 + i) * share(born + 0.4, 1, t)
            c.at(node, f, shake, -14 + (high + 14) * up + bob, -shake)
            c.by(node, f, q_mul(q_axis("y", 34 * ease(born, 1.1, t)), q_mul(q_axis("x", (9 if i % 2 else -11) * up), q_axis("z", 7 * math.sin(TAU * f / 40 + 2 * i) * up))))
        c.show(node, 0, False), c.show(node, max(1, int(born * n)))
    for i in range(5):
        node = "Chip%d" % (i + 1)
        born = 0.14 + 0.10 * i
        for f in range(0, c.length + 1, 2):
            t = f / n
            up = share(born, born + 0.5, t)
            c.at(node, f, 0, -8 + (62 + 9 * i) * D.out(up, 1.8) + 2 * math.sin(TAU * f / 22 + i), 0)
            c.by(node, f, q_mul(q_axis("y", 5 * f), q_axis("x", 3 * f)))
            c.big(node, f, pop(share(born, born + 0.12, t), 1.2))
        c.show(node, 0, False), c.show(node, max(1, int(born * n)))
    for i in range(5):
        c.pic("Dust", round(i * 0.16 * n), i)
    c.big("Dust", 0, 0.8), c.big("Dust", int(0.8 * n), 1.12)
    c.show("Dust", 0), c.show("Dust", int(0.86 * n), False)
    return c


def earth_goes(m):
    """It is let go of: every slab is down in five frames, jumps once, breaks its corner and lies; the dust goes out wide."""
    c = Clip(m, 34)
    for i in range(len(SLABS)):
        node = "Slab%d" % (i + 1)
        high = (30, 44, 24, 50, 34, 42)[i]
        at = np.array(m.nodes[node].pivot)
        way = at / np.linalg.norm(at)
        down = 4 + i % 3
        for f in range(0, 35, 1 if False else 2):
            if f <= down:
                y = high * (1 - (f / down) ** 2)
            else:
                y = 7 * math.sin(math.pi * share(down, down + 8, f)) - 9 * ease(down + 12, 33, f)
            out_ = 9 * D.out(share(down, down + 10, f), 2)
            c.at(node, f, way[0] * out_, y + 3, way[2] * out_)
            c.by(node, f, q_mul(q_axis("y", 34), q_axis("x", (9 if i % 2 else -11) * (1 - share(0, down, f)))))
        c.show(node, 0), c.show(node, 33, False)
    for i in range(5):
        node = "Chip%d" % (i + 1)
        at = np.array(m.nodes[node].pivot)
        way = at / np.linalg.norm(at)
        for f in range(0, 27, 2):
            up = (54 + 9 * i) + 1.6 * f - 0.30 * f * f
            c.at(node, f, way[0] * 1.4 * f, max(3, up), way[2] * 1.4 * f), c.by(node, f, q_mul(q_axis("y", 14 * f), q_axis("x", 17 * f)))
            c.big(node, f, max(0.03, 1 - ease(17, 26, f)))
        c.show(node, 0), c.show(node, 26, False)
    c.show("Dust", 0, False), c.show("Dust", 4), c.show("Dust", 31, False)
    for i in range(5):
        c.pic("Dust", 4 + 5 * i, i)
    c.big("Dust", 4, 1.0), c.big("Dust", 30, 1.55)
    return c


def stone():
    """A boulder of three blocks with chips round it: what is picked up, and thrown."""
    m = Model("Cast_Stone")
    m.add("Rock")
    how = dict(of="Rock", ramp=ROCK, form=0.20, rough=0.07, edge=0.24, planes=0.05, wide=10, glows=False, veins=(ROCK, lambda p: 0.18, 19.0, 0.22))
    m.block("RockA", (28, 24, 26), (0, 0, 0), q_mul(q_axis("y", 14), q_axis("z", 9)), tone=lambda p: 0.55, seed=3, **how)
    m.block("RockB", (20, 30, 20), (3, 0, -4), q_mul(q_axis("y", 40), q_axis("x", 12)), tone=lambda p: 0.48, seed=8, **how)
    m.block("RockC", (30, 16, 18), (-2, -2, 4), q_mul(q_axis("y", -24), q_axis("z", -14)), tone=lambda p: 0.51, seed=12, **how)
    for i in range(4):
        k = (8, 6, 7, 5)[i]
        m.block("Chip%d" % (i + 1), (k, k, k), ((-9, 8, 4, -5)[i], (12, 6, -11, -4)[i], (-26, -32, -36, -44)[i]), q_axis("y", 37 * i), ramp=ROCK, tone=lambda p: 0.50, form=0.34, rough=0.06, edge=0.2, seed=31 + i, glows=False)
    return m


def stone_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    for f in range(0, c.length + 1, 2):
        t = f / n
        up = pop(share(0, 0.45, t), 1.12)                                       # it comes up from the ground into the hand, and is weighed there
        c.at("Rock", f, 0, -62 * (1 - up) + 2.5 * math.sin(TAU * f / 26) * share(0.5, 0.8, t), -9 * ease(0.70, 1.0, t))
        c.turn("Rock", f, q_mul(q_axis("y", 60 * t), q_axis("x", -30 * ease(0.70, 1, t))))
        c.grow("Rock", f, pop(share(0, 0.25, t), 1.15))
    for i in range(4):
        node = "Chip%d" % (i + 1)
        born = 0.10 + 0.13 * i
        a = TAU * (i / 4 + 0.1)
        home = np.array(m.nodes[node].pivot)
        for f in range(0, c.length + 1, 2):
            t = f / n
            g = share(born, 0.95, t)
            at = np.array((0.4 * 34 * math.sin(a + 3 * g), -40 * (1 - D.out(g)) + 20 * math.sin(a + 4 * g), 34 * math.cos(a + 3 * g))) * (1 - 0.30 * g)
            c.at(node, f, *(at - home)), c.by(node, f, q_axis("x", 6 * f)), c.big(node, f, pop(share(born, born + 0.15, t), 1.2))
        c.show(node, 0, False), c.show(node, max(1, int(born * n)))
    return c


def stone_flies(m):
    c = Clip(m, 24, True, wake=-20)
    for f in range(0, 25, 2):
        c.turn("Rock", f, q_mul(q_axis("y", 24), q_axis("x", 360 * f / 24)))
        for i in range(4):
            a = TAU * f / 24
            c.at("Chip%d" % (i + 1), f, 3 * math.sin(a + i), 3 * math.cos(a + 2 * i), 4 * math.sin(a + 3 * i)), c.by("Chip%d" % (i + 1), f, q_axis("x", 360 * f / 24))
    return c


# ================================================================================================ a mend
MINT = tones(D.MINT)
STEM = tones(["#0b2f2a", "#11493a", "#1c6b4a", "#33935a", "#66c476", "#b0ecab", "#effff0"])
LEAF = tones(["#0b2f2a", "#12543f", "#1f8a56", "#3dbd68", "#7ee68c", "#c9ffbe", "#f6ffec"])   # MINT's greens turned to the side of the leaf


def leaf_shape(size):
    """A leaf's outline on a flat block: pointed ahead, narrow at its stalk."""
    def cut(p):
        q = (p[..., 2] / size[2]) + 0.5
        half = size[0] / 2 * np.where(q < 0.42, 0.30 + 0.70 * (np.clip(q, 0, 1) / 0.42) ** 0.7, np.clip(1 - ((q - 0.42) / 0.58), 0, 1) ** 0.75)
        return np.abs(p[..., 0]) > np.maximum(0.9, half)
    return cut


def leaf_tone(size, heart=0.60, rim=0.14, vein=0.84):
    """A leaf's paint: dark along its outline, pale within, its midrib light, its side veins a shade down."""
    cut = leaf_shape(size)

    def tone(p):
        near = np.zeros(p.shape[:-1], bool)
        for dx, dz in ((1.3, 0), (-1.3, 0), (0, 1.6), (0, -1.6)):
            near |= cut(p + np.array([dx, 0, dz]))
        t = heart + 0.006 * p[..., 2] - 0.10 * (np.floor((p[..., 2] + 30 - 1.3 * np.abs(p[..., 0])) / 4) % 2)
        t = np.where(np.abs(p[..., 0]) < 0.9, vein, t)
        return np.where(near, rim, t)
    return tone


def halo_mint(r=21, frames=3, ramp=None):
    """A soft ring of light with small leaves on it."""
    out, w = [], 2 * r + 7
    c = w / 2
    for f in range(frames):
        d = D.Ink(w, w)
        ring = d.ring(c, c, r, 1.8) & (np.abs((d.turn(c, c) * 8 + 0.12 * f) % 1.0 - 0.5) > 0.17)
        d.contour(1, 0, over=ring)
        d.lay(ring, 3)
        for k in range(8):
            a = TAU * (k + 0.5 - 0.12 * f) / 8
            x, y = c + r * math.cos(a), c + r * math.sin(a)
            m = d.spindle(x, y, a + 0.9, 4.2, 1.9, 0.8)
            d.contour(1, 0, over=m), d.lay(m, 4), d.lay(m & (d.disc(x, y, 1.2)), 5)
        out.append(np.array(d.image([ramp or D.MINT])))
    return out


LEAVES = [(-20, 1), (-13, -1), (-5, 1), (2, -1), (10, 1), (16, -1)]


def mend(name="Cast_Mend", STEM=STEM, LEAF=LEAF, drop=BRASS, ring=None):
    """A sprig: a stem in three bends, six leaves that open one after another, a bud whose petals part round a drop of light."""
    m = Model(name)
    m.add("Sprig")
    for i, (z, bend) in enumerate(((-22, -9), (-4, 7), (14, -5))):
        m.block("Stem%d" % (i + 1), (4, 4, 20), (0, (1.4, -1.2, 0.8)[i], z), q_axis("x", bend), "Sprig", ramp=STEM, tone=lambda p: 0.34, form=0.30, edge=0.16, seed=3 + i)
    leaf = (13, 2, 23)
    for i, (z, side) in enumerate(LEAVES):
        n = "Leaf%d" % (i + 1)
        m.add(n, (side * 1.5, 1, z), q_mul(q_axis("z", side * (18 + 22 * (i % 3))), q_axis("y", side * 58)), of="Sprig")
        m.block(n + "a", leaf, (0, 0, 13), q_axis("x", -9), n, ramp=LEAF, tone=leaf_tone(leaf), form=0.16, edge=0.0, seed=11,
                cut=leaf_shape(leaf), faces=["top", "bottom"], like="Leaf1a" if i else None)
    petal = (11, 2, 15)
    for i in range(5):
        a = 360 * i / 5
        n = "Petal%d" % (i + 1)
        m.add(n, (0, 0, 24), q_mul(q_axis("z", a), q_axis("x", -22)), of="Sprig")
        m.block(n + "a", petal, (0, 3.4, 7), q_axis("x", 0), n, ramp=LEAF, tone=leaf_tone(petal, 0.72, 0.30, 0.86), form=0.10, edge=0.0, seed=21, cut=leaf_shape(petal), faces=["top", "bottom"], like="Petal1a" if i else None)
    m.block("Drop", (8, 8, 8), (0, 0, 30), CORNER, "Sprig", ramp=drop, tone=lambda p: 0.60, form=0.20, edge=0.14, seed=31)
    m.pair("Halo", halo_mint(ramp=ring), (0, 0, 0), 1.35)
    for i in range(2):
        m.block("Loose%d" % (i + 1), leaf, ((9, -8)[i], (5, -6)[i], (-46, -62)[i]), q_axis("y", 30 + 150 * i), ramp=LEAF, tone=leaf_tone(leaf), cut=leaf_shape(leaf), faces=["top", "bottom"], like="Leaf1a")
    return m


def dusk():
    """A mend that somebody pays for: the same sprig, withered to dusk, a red drop in its flower."""
    return mend("Cast_Dusk", tones(["#160a1c", "#33173c", "#56285e", "#7d4182", "#aa69a8", "#d8a5cf", "#fbe6f3"]), tones(["#170c2c", "#34184f", "#5f2a80", "#9148ab", "#c57fd0", "#eec1ea", "#fff0fb"]),
                tones(["#3a0612", "#7c0f22", "#bf2436", "#ee5a55", "#ff9d86", "#ffdcc6", "#fff6ec"]), D.DUSK)


def _opens(c, f, much, sway=0.0):
    """Its flower open by so much, and what stirs its leaves."""
    for i in range(5):
        c.turn("Petal%d" % (i + 1), f, q_mul(q_axis("z", 72 * i), q_axis("x", 4 - 58 * much)))
    c.big("Drop", f, 0.4 + 0.7 * much)


def mend_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    for f in range(0, c.length + 1, 1 if n < 32 else 2):
        t = f / n
        # it grows upward out of the hands, and bows to its way in the last fifth
        lean = 86 - 80 * ease(0.78, 1.0, t)
        c.turn("Sprig", f, q_mul(q_axis("x", -lean), q_axis("z", 70 * t)))
        c.at("Sprig", f, 0, -20 + 24 * ease(0, 0.6, t) - 3 * ease(0.78, 1, t) + 1.2 * math.sin(TAU * f / 40), 0)
        for i in range(3):
            g = share(0.02 + 0.13 * i, 0.24 + 0.13 * i, t)
            z = m.nodes["Stem%d" % (i + 1)].pivot[2]
            c.big("Stem%d" % (i + 1), f, (0.5 + 0.5 * g, 0.5 + 0.5 * g, max(0.03, g))), c.at("Stem%d" % (i + 1), f, 0, 0, -9 * (1 - g))
        for i in range(len(LEAVES)):
            born = 0.16 + 0.085 * i
            g = pop(share(born, born + 0.26, t), 1.22)
            side = LEAVES[i][1]
            c.by("Leaf%d" % (i + 1), f, q_mul(q_axis("y", -side * 46 * (1 - min(1, g))), q_axis("x", 6 * math.sin(TAU * f / 36 + 1.3 * i) * min(1, g))))
            c.grow("Leaf%d" % (i + 1), f, max(0.03, g))
        o = pop(share(0.62, 0.92, t), 1.12)
        _opens(c, f, 0.9 * o)
        for i in range(5):
            c.grow("Petal%d" % (i + 1), f, max(0.03, pop(share(0.42, 0.62, t), 1.1)))
        for s, way in (("Halo", 1), ("Halo_o", -1)):
            c.big(s, f, max(0.03, (0.45 + 0.60 * ease(0.1, 1, t)))), c.by(s, f, q_axis("z", way * 80 * t))
    c.flick("Halo", 5)
    for i, born in [(i, 0.16 + 0.085 * i) for i in range(len(LEAVES))]:
        c.show("Leaf%d" % (i + 1), 0, False), c.show("Leaf%d" % (i + 1), max(1, int(born * n)))
    for i in range(5):
        c.show("Petal%d" % (i + 1), 0, False), c.show("Petal%d" % (i + 1), int(0.42 * n))
    c.show("Drop", 0, False), c.show("Drop", int(0.56 * n))
    for i in range(2):
        c.show("Loose%d" % (i + 1), 0, False)
    return c


def mend_flies(m):
    c = Clip(m, 36, True, wake=-36)
    for f in range(0, 37, 2):
        a = TAU * f / 36
        c.turn("Sprig", f, q_mul(q_axis("x", -6 + 3 * math.sin(a)), q_axis("z", 360 * f / 36)))
        c.at("Sprig", f, 0, 1 + 2 * math.sin(a), 0)
        _opens(c, f, 0.9 + 0.08 * math.sin(2 * a))
        for i in range(len(LEAVES)):
            c.by("Leaf%d" % (i + 1), f, q_mul(q_axis("y", LEAVES[i][1] * (16 + 9 * math.sin(2 * a + i))), q_axis("x", 10 * math.sin(2 * a + 1.3 * i))))
        for s, way in (("Halo", 1), ("Halo_o", -1)):
            c.big(s, f, 0.80 + 0.05 * math.sin(2 * a)), c.by(s, f, q_axis("z", way * 90 * f / 36)), c.at(s, f, 0, 0, 16)
        for i in range(2):
            q = a + math.pi * i
            c.at("Loose%d" % (i + 1), f, 7 * math.sin(q), 8 * math.cos(q), 4 * math.sin(2 * q)), c.by("Loose%d" % (i + 1), f, q_mul(q_axis("y", 360 * f / 36), q_axis("z", 50 * math.sin(q))))
    for s in c.both("Halo"):
        c.tracks[s, "rot"][36] = c.tracks[s, "rot"][0]
    c.flick("Halo", 6)
    return c


def mend_goes(m):
    """The flower opens wide and lets its leaves go: they rise and curl away, with no flash."""
    c = Clip(m, 40)
    for f in range(0, 41, 2):
        g = f / 40
        k = D.out(g, 1.8)
        c.turn("Sprig", f, q_mul(q_axis("x", -6 - 80 * ease(0, 0.3, g)), q_axis("z", 70 + 40 * k)))
        c.at("Sprig", f, 0, 1 + 14 * k, 0)
        _opens(c, f, 0.9 + 0.35 * k)
        for i in range(3):
            c.big("Stem%d" % (i + 1), f, max(0.03, 1 - ease(0.35 + 0.1 * i, 0.7 + 0.1 * i, g)))
        for i in range(len(LEAVES)):
            side = LEAVES[i][1]
            fly = ease(0.05 + 0.05 * i, 1.0, g)
            c.at("Leaf%d" % (i + 1), f, side * 22 * fly, 8 * math.sin(4 * fly + i), 26 * fly)
            c.by("Leaf%d" % (i + 1), f, q_mul(q_axis("y", side * 120 * fly), q_axis("x", 90 * math.sin(3 * fly + i))))
            c.grow("Leaf%d" % (i + 1), f, max(0.03, 1 - ease(0.6, 1.0, g)))
        for i in range(5):
            c.grow("Petal%d" % (i + 1), f, max(0.03, 1 - ease(0.5, 0.95, g)))
        c.big("Drop", f, max(0.03, 1.1 * (1 - ease(0.3, 0.8, g))))
        for s, way in (("Halo", 1), ("Halo_o", -1)):
            c.big(s, f, max(0.03, (1.05 + 0.5 * k) * (1 - ease(0.7, 1, g)))), c.by(s, f, q_axis("z", way * (80 + 50 * k)))
    c.flick("Halo", 6)
    for n_ in ["Sprig"] + c.both("Halo"):
        c.show(n_, 0), c.show(n_, 39, False)
    for i in range(2):
        c.show("Loose%d" % (i + 1), 0, False)
    return c


# ================================================================================================ the void
NIGHT = tones(D.VOID)


def swirl(r=20, frames=4, arms=3):
    """What falls into the hole: arms of light wound round it, brighter the nearer they come."""
    out, w = [], 2 * r + 3
    c = w / 2
    for f in range(frames):
        d = D.Ink(w, w)
        q = np.hypot(d.X - c, d.Y - c)
        wound = (d.turn(c, c) * arms + 1.9 * np.log(np.maximum(q, 1.0) / 6.0) + f / frames) % 1.0
        width = 0.17 + 0.30 * np.clip(1 - q / r, 0, 1)
        m = (np.abs(wound - 0.5) < width) & (q < r) & (q > 7)
        d.contour(1, 0, over=m)
        d.lay(m, 2), d.lay(m & (np.abs(wound - 0.5) < width * 0.62), 3), d.lay(m & (np.abs(wound - 0.5) < width * 0.40) & (q < r * 0.78), 4)
        out.append(np.array(d.image([D.VOID])))
    return out


def rim(r=13, frames=4):
    """The hole itself: black, with a thin lit edge that is brightest at one place, and that place goes round."""
    out, w = [], 2 * r + 3
    c = w / 2
    for f in range(frames):
        d = D.Ink(w, w)
        a = TAU * f / frames
        d.lay(d.disc(c, c, r), 1), d.lay(d.ring(c, c, r - 1.6, 2.2), 4)
        d.lay(d.ring(c, c, r - 1.4, 1.6) & (d.disc(c + r * 0.6 * math.cos(a), c + r * 0.6 * math.sin(a), r * 0.95)), 5)
        d.lay(d.ring(c, c, r - 1.4, 1.6) & (d.disc(c + r * 0.95 * math.cos(a), c + r * 0.95 * math.sin(a), r * 0.55)), 6)
        d.lay(d.disc(c, c, r - 3.4), 0)
        out.append(np.array(d.image([D.VOID])))
    return out


SHARDS = [(9, 7, 13), (7, 11, 6), (11, 6, 8), (6, 6, 12), (8, 8, 7), (5, 9, 7)]


def void():
    """A hole with a lit rim that the world falls into: a black body in blocks, light wound round it, broken ground on its way in."""
    m = Model("Cast_Void")
    m.add("Heart")
    for i, (k, q) in enumerate((((15, 15, 15), CORNER), ((14, 14, 14), q_mul(q_axis("y", 45), q_axis("x", 45))), ((13, 13, 13), q_mul(q_axis("z", 30), q_axis("x", 20))))):
        m.block("Heart%s" % "ABC"[i], k, turn=q, of="Heart", ramp=NIGHT, tone=lambda p: 0.02, form=0.05, rough=0.02, edge=0.34 if i < 2 else 0.2, seed=3 + i)
    for i, size in enumerate(SHARDS):
        n = "Shard%d" % (i + 1)
        m.block(n, size, turn=q_axis("y", 20 * i), ramp=NIGHT, tone=lambda p: 0.24, form=0.26, planes=0.10, wide=6, edge=0.34, seed=21 + i)
    m.pair("Swirl", swirl(), (0, 0, 0), 1.45)
    m.pair("Rim", rim(), (0, 0, 0), 1.0)
    return m


def _falls(i, t, wide, born, turns=1.35):
    """One shard's way in: a spiral that ends in the hole, over and over."""
    k = ((t - born) * 1.0) % 1.0
    far = wide * (1 - k) ** 0.62
    a = TAU * (i / 6 + turns * k ** 1.5)
    return np.array((0.55 * far * math.sin(a + 0.6), 0.85 * far * math.cos(a), far * math.sin(a))), k


def void_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    lap = max(14, int(n * 0.62))
    for f in range(0, c.length + 1, 1 if n < 40 else 2):
        t = f / n
        size = 0.20 + 0.80 * ease(0.05, 0.95, t)
        beat = 1 + 0.06 * math.sin(TAU * f / 9)
        c.turn("Heart", f, q_mul(q_axis("z", 150 * t), q_axis("x", 220 * t)))
        c.grow("Heart", f, size * beat)
        for s, way in (("Rim", 1), ("Rim_o", -1)):
            c.big(s, f, size * beat * 1.12)
        for s, way in (("Swirl", 1), ("Swirl_o", -1)):
            c.big(s, f, max(0.03, (0.35 + 0.72 * ease(0.02, 0.7, t)) * (1 - 0.22 * ease(0.82, 1, t)))), c.by(s, f, q_axis("z", -way * 300 * t))
        for i in range(6):
            at, k = _falls(i, f / lap, 40, i / 6)
            c.at("Shard%d" % (i + 1), f, *at), c.by("Shard%d" % (i + 1), f, q_mul(q_axis("y", 9 * f + 60 * i), q_axis("x", 7 * f)))
            c.big("Shard%d" % (i + 1), f, max(0.03, min(1.0, 4 * k) * (1 - 0.75 * k ** 2) * (1 - 0.0 * t)))
    for i in range(6):                                                           # the world lets go of them one after another
        born = int((0.02 + 0.09 * i) * n)
        c.show("Shard%d" % (i + 1), 0, i == 0), c.show("Shard%d" % (i + 1), max(1, born))
    c.flick("Swirl", 4), c.flick("Rim", 4)
    return c


def void_flies(m):
    c = Clip(m, 24, True, wake=-30)
    for f in range(0, 25, 1):
        a = TAU * f / 24
        c.turn("Heart", f, q_mul(q_axis("z", 360 * f / 24), q_axis("x", 24)))
        c.grow("Heart", f, 1.0 + 0.06 * math.sin(2 * a))
        for s in c.both("Rim"):
            c.big(s, f, 1.12 + 0.06 * math.sin(2 * a))
        for s, way in (("Swirl", 1), ("Swirl_o", -1)):
            c.big(s, f, (1.18, 0.86, 1)), c.at(s, f, 0, 0, -13)
        for i in range(6):                                                       # the shards are drawn along behind it, in its wake
            k = (f / 24 + i / 6) % 1.0
            q = TAU * (i / 6 + k)
            far = 17 * (1 - k) + 4
            c.at("Shard%d" % (i + 1), f, 0.6 * far * math.sin(q), far * math.cos(q), -58 * (1 - k) - 4), c.by("Shard%d" % (i + 1), f, q_mul(q_axis("y", 360 * f / 24), q_axis("x", 40 * i)))
            c.big("Shard%d" % (i + 1), f, max(0.03, min(1.0, 5 * k) * (1.0 - 0.45 * k)))
    c.flick("Swirl", 3), c.flick("Rim", 3)
    return c


def void_goes(m):
    """It closes: rim and swirl snap to a point, and the last of the ground is thrown back out."""
    c = Clip(m, 24)
    for f in range(0, 25, 1):
        g = f / 24
        shut = max(0.03, 1 - ease(0.05, 0.38, g))
        c.grow("Heart", f, shut)
        for s in c.both("Rim"):
            c.big(s, f, max(0.03, 1.12 * shut))
        for s, way in (("Swirl", 1), ("Swirl_o", -1)):
            c.big(s, f, max(0.03, 1.07 * (1 + 0.35 * share(0, 0.15, g)) * (1 - ease(0.15, 0.5, g)))), c.by(s, f, q_axis("z", -way * 420 * g))
        for i in range(6):
            a = TAU * (i / 6 + 0.1)
            far = 6 + 46 * D.out(share(0.22, 1, g), 2.2)
            c.at("Shard%d" % (i + 1), f, 0.6 * far * math.sin(a + 0.6), far * math.cos(a) * 0.9 - 14 * share(0.4, 1, g) ** 2, far * math.sin(a))
            c.by("Shard%d" % (i + 1), f, q_mul(q_axis("y", 13 * f), q_axis("x", 11 * f + 40 * i)))
            c.big("Shard%d" % (i + 1), f, max(0.03, 0.9 * (1 - ease(0.55, 1, g))))
    c.flick("Swirl", 3), c.flick("Rim", 3)
    for n_, last in [("Heart", 10), ("Rim", 10), ("Rim_o", 10), ("Swirl", 13), ("Swirl_o", 13)] + [("Shard%d" % (i + 1), 23) for i in range(6)]:
        c.show(n_, 0), c.show(n_, last, False)
    return c


# ================================================================================================ spores and poison
SOUR = tones(D.MOSS)


def spore_cloud(r=17, frames=5, salt=3):
    """A cloud of spores that opens from its middle: puffs, and grains round them."""
    out, w = [], 2 * r + 5
    c = w / 2
    for f in range(frames):
        d = D.Ink(w, w)
        g = (0.42, 0.72, 0.90, 1.0, 1.05)[f]
        puffs = [(c + r * 0.60 * g * rnd(i, salt + 1, 0.3, 1.0) * math.cos(TAU * i / 8 + 0.4), c + r * 0.60 * g * rnd(i, salt + 1, 0.3, 1.0) * math.sin(TAU * i / 8 + 0.4), r * rnd(i, salt + 2, 0.26, 0.40) * (0.9, 1.05, 1.0, 0.85, 0.6)[f],
                  (0, 0, 0.15, 0.45, 0.72)[f]) for i in range(8)]
        d.cloud(puffs, tones=(4, 3), contour=1, frm=(c, c))
        for i in range(10):
            a = TAU * rnd(i, salt + 5)
            far = r * g * rnd(i, salt + 6, 0.7, 1.05)
            d.dot(c + far * math.cos(a), c + far * math.sin(a), 2 if i % 3 == 0 and f < 3 else 1, 5 if i % 2 else 4)
        out.append(np.array(d.image([D.MOSS])))
    return out


CAPS = [(50, 0.06, 1.0), (44, 0.25, 0.72), (52, 0.43, 0.90), (43, 0.62, 0.62), (50, 0.80, 0.82)]          # how far out, where on the ring, how large


def spores():
    """Toadstools that shoot up round its feet, swell until they split, and what comes out of them."""
    m = Model("Cast_Spores")

    def cap(p):
        spots = np.sin(p[..., 0] * 0.62 + 1.2) * np.sin(p[..., 2] * 0.58 + 2.0) * np.cos(p[..., 1] * 0.5)
        return np.where(spots > 0.34, 0.86, 0.36 + 0.02 * p[..., 1])
    for i, (far, turn, k) in enumerate(CAPS):
        n = "Cap%d" % (i + 1)
        like = "Cap1" if i else None
        a = TAU * turn
        m.add(n, (far * math.sin(a), 0, far * math.cos(a)), q_axis("y", 77 * i))
        for part, size, at, q, how in (("a", (8, 20, 8), (0, 9, 0), q_axis("x", 5), dict(tone=lambda p: 0.70 - 0.02 * p[..., 1], form=0.24)), ("b", (28, 9, 26), (0, 20, 0), q_axis("z", 5), dict(tone=cap, form=0.24)),
                                       ("c", (19, 7, 19), (1, 27, 0), q_axis("y", 20), dict(tone=cap, form=0.24)), ("d", (24, 3, 22), (0, 15, 0), q_axis("z", 5), dict(tone=lambda p: 0.13 + 0.10 * (np.floor(p[..., 0] / 2) % 2), form=0.14))):
            m.block(n + part, size, at, q, n, ramp=SOUR, rough=0.05, edge=0.20, seed=3 + ord(part), glows=False, like=like and like + part, **how)
    for i in range(3):
        a = TAU * CAPS[(0, 2, 4)[i]][1]
        m.pair("Cloud%d" % (i + 1), spore_cloud(salt=3 + 10 * i), (44 * math.sin(a), 30, 44 * math.cos(a)), 1.5)
    return m


def spores_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    for i, (far, turn, k) in enumerate(CAPS):
        node = "Cap%d" % (i + 1)
        born = 0.02 + 0.11 * ((i * 2) % 5)
        for f in range(0, c.length + 1, 1 if n < 40 else 2):
            t = f / n
            g = pop(share(born, born + 0.34, t), 1.18) * k
            puff = 0.10 * math.sin(TAU * f / 11 + 2 * i) * share(0.4, 0.9, t) + 0.22 * ease(0.8, 1.0, t)
            tall, wide = max(0.03, g * (1 - 0.35 * puff)), max(0.03, g * (1 + puff))
            for part, y, size in (("a", 9, (wide * 0.9 + 0.1 * g, tall, wide * 0.9 + 0.1 * g)), ("b", 20, (wide, g * (1 + 0.9 * puff), wide)), ("c", 27, (wide, g * (1 + 1.1 * puff), wide)), ("d", 15, (wide, g, wide))):
                c.big(node + part, f, tuple(max(0.03, v) for v in size)), c.at(node + part, f, 0, (g - 1) * y - (1 - min(1, g / k)) * 4, 0)
            c.by(node, f, q_axis("z", 7 * math.sin(TAU * f / 24 + i) * share(born, born + 0.4, t)))
        c.show(node, 0, False), c.show(node, max(1, int(born * n)))
    for i in range(3):
        for s in c.both("Cloud%d" % (i + 1)):
            c.show(s, 0, False)
        for lap in range(8):                                                      # breaths of it, one after another
            t0 = int((0.46 + 0.14 * i) * n) + 24 * lap
            if t0 + 18 > c.length:
                break
            for s in c.both("Cloud%d" % (i + 1)):
                for k in range(5):
                    c.pic(s, t0 + round(3.4 * k), k)
                c.at(s, t0, 0, -2, 0), c.at(s, t0 + 17, 0, 15, 0)
                c.big(s, t0, 0.28), c.big(s, t0 + 17, 0.56)
                c.show(s, t0), c.show(s, t0 + 17, False)
    return c


def spores_goes(m):
    """They split: the caps jump open and are gone, and their cloud goes up."""
    c = Clip(m, 42)
    for i, (far, turn, k) in enumerate(CAPS):
        node = "Cap%d" % (i + 1)
        t0 = 2 * ((i * 2) % 5)
        for f in range(0, 25, 1):
            open_ = share(t0, t0 + 4, f)
            gone = 1 - ease(t0 + 4, t0 + 13, f)
            for part, y in (("a", 9), ("b", 20), ("c", 27), ("d", 15)):
                grow = (1.22 + 0.45 * open_) if part in "bc" else 1.05
                c.big(node + part, f, tuple(max(0.03, k * v * gone) for v in (grow, 1.2 - 0.6 * open_ if part in "bc" else 1.0, grow)))
                c.at(node + part, f, 0, (k * (1 + 0.1 * open_) - 1) * y - (y * 0.8) * (1 - gone), 0)
        c.show(node, 0), c.show(node, 24, False)
    for i in range(3):
        for s in c.both("Cloud%d" % (i + 1)):
            t0 = 3 + 4 * i
            for k in range(5):
                c.pic(s, t0 + 7 * k, k)
            c.show(s, 0, False), c.show(s, t0), c.show(s, min(41, t0 + 36), False)
            c.at(s, t0, 0, -4, 0), c.at(s, 41, 0, 30, 0)
            c.big(s, t0, 0.5), c.big(s, 22, 1.0), c.big(s, 41, 1.18)
    return c


# ================================================================================================ a web
THREAD = tones(D.SILK)


def net(r=27, frames=3):
    """A web: nine spokes, four rings of thread that sag between them, drops on it."""
    out, w = [], 2 * r + 5
    c = w / 2
    spokes = 9
    for f in range(frames):
        d = D.Ink(w, w)
        ends = [(r * rnd(i, 71, 0.86, 1.0), TAU * (i / spokes + rnd(i, 72, -0.015, 0.015))) for i in range(spokes)]
        m = np.zeros((w, w), bool)
        for far, a in ends:
            m |= d.stroke(c, c, c + far * math.cos(a), c + far * math.sin(a), 0.75, 0.6)
        for j, q in enumerate((0.26, 0.48, 0.70, 0.92)):
            for i in range(spokes):
                (r0, a0), (r1, a1) = ends[i], ends[(i + 1) % spokes]
                a1 += TAU if a1 < a0 else 0
                x0, y0, x1, y1 = c + q * r0 * math.cos(a0), c + q * r0 * math.sin(a0), c + q * r1 * math.cos(a1), c + q * r1 * math.sin(a1)
                am, rm = (a0 + a1) / 2, q * (r0 + r1) / 2 * 0.80                     # it sags toward the middle
                xm, ym = c + rm * math.cos(am), c + rm * math.sin(am)
                m |= d.stroke(x0, y0, xm, ym, 0.62) | d.stroke(xm, ym, x1, y1, 0.62)
        d.contour(1, 0, over=m)
        d.lay(m, 4)
        d.lay(m & d.disc(c, c, r * 0.3), 5)
        for i in range(12):
            far, a = ends[i % spokes]
            q = (0.26, 0.48, 0.70, 0.92)[(i * 3) % 4]
            d.dot(c + q * far * math.cos(a), c + q * far * math.sin(a), 2, 6 if (i + f) % 3 == 0 else 5)
        out.append(np.array(d.image([D.SILK])))
    return out


def web():
    """A knot of thread wound up in the hands, that opens into a net on its way: eight weighted strands and the web between them."""
    m = Model("Cast_Web")
    m.add("Knot")
    wound = lambda p: 0.44 + 0.20 * (np.floor((p[..., 0] * 0.6 + p[..., 1] + p[..., 2] * 0.45) / 2.2) % 2)
    m.block("KnotA", (16, 16, 16), (0, 0, 0), CORNER, "Knot", ramp=THREAD, tone=wound, form=0.30, rough=0.05, edge=0.20, seed=3, glows=False)
    m.block("KnotB", (14, 14, 14), (0, 0, 0), q_mul(q_axis("y", 45), q_axis("x", 30)), "Knot", ramp=THREAD, tone=wound, form=0.30, rough=0.05, edge=0.20, seed=6, glows=False)
    for i in range(6):                                                           # its weights: a drop of glue at each end
        n = "Tip%d" % (i + 1)
        like = "Tip1" if i else None
        m.add(n)
        m.block(n + "a", (4, 4, 5), (0, 0, 0), of=n, ramp=THREAD, tone=lambda p: 0.50, form=0.30, edge=0.2, seed=11, glows=False, like=like and like + "a")
        m.block(n + "b", (2, 2, 28), (0, 0, -15), of=n, ramp=THREAD, tone=lambda p: 0.46 + 0.010 * p[..., 2], form=0.24, edge=0.0, seed=12, glows=False, like=like and like + "b")
    m.pair("Net", net(), (0, 0, 0), 1.55)
    return m


def web_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    for f in range(0, c.length + 1, 1 if n < 32 else 2):
        t = f / n
        c.turn("Knot", f, q_mul(q_axis("x", 700 * t), q_axis("y", 200 * t)))
        c.grow("Knot", f, max(0.03, 0.15 + 0.95 * ease(0.0, 0.9, t)) * (1 + 0.05 * math.sin(TAU * f / 8)))
        for i in range(6):                                                       # threads are pulled in and wound on
            node = "Tip%d" % (i + 1)
            k = (1.6 * t + i / 6) % 1.0
            a = TAU * (i / 6 + 0.8 * t)
            far = 42 * (1 - k) + 9
            way = np.array((0.5 * math.sin(a), math.cos(a), math.sin(a)))
            c.at(node, f, *(way * far)), c.turn(node, f, toward(way, 0))
            c.big(node, f, max(0.03, min(1, 5 * k)))
    for s in c.both("Net"):
        c.show(s, 0, False)
    return c


def web_flies(m):
    """Played once: thrown as a knot, it is open to its full width in a quarter of a second."""
    c = Clip(m, 48, wake=-20)
    for f in range(0, 49, 1 if False else 2):
        g = f / 48
        k = D.out(share(0.0, 0.42, g), 1.7)
        c.turn("Knot", f, q_axis("x", 500 * g)), c.grow("Knot", f, max(0.03, 1.0 - 0.62 * k)), c.at("Knot", f, 0, 0, 10 * k)
        for s, way in (("Net", 1), ("Net_o", -1)):                                 # leaned over, so an eye beside it looks into it
            c.turn(s, f, q_mul(SIDES["" if way > 0 else "_o"], q_mul(q_axis("y", way * -34), q_axis("z", way * (60 + 150 * g)))))
            c.big(s, f, 0.18 + 0.82 * k), c.at(s, f, 0, 0, 4 * k)
        for i in range(6):
            a = TAU * (i / 6) + 2.6 * g
            far = 6 + 36 * k
            at = np.array((0.62 * far * math.sin(a), far * math.cos(a), 0.62 * far * math.sin(a) + 6 * k))
            c.at("Tip%d" % (i + 1), f, *at), c.turn("Tip%d" % (i + 1), f, toward(at + np.array((0, 0, 3.0)), 0))
    c.flick("Net", 5)
    return c


# ================================================================================================ steel
def star(r=19, frames=4, ramp=None):
    """A glint on an edge: a long cross and a short one, opening and shutting."""
    out, w = [], 2 * r + 3
    c = w / 2
    for f in range(frames):
        k = (0.45, 1.0, 0.72, 0.30)[f]
        d = D.Ink(w, w)
        m = np.zeros((w, w), bool)
        for q in range(4):
            m |= d.spindle(c, c, TAU * q / 4, r * k * (1.0 if q % 2 else 0.70), 1.5 * k + 0.7, 0.5)
        for q in range(4):
            m |= d.spindle(c, c, TAU * (q + 0.5) / 4, r * 0.44 * k, 1.1 * k + 0.5, 0.5)
        d.contour(1, 0, over=m)
        d.lay(m, 3), d.lay(m & d.disc(c, c, r * 0.62 * k), 4), d.lay(m & d.disc(c, c, r * 0.34 * k), 5), d.lay(d.disc(c, c, 2.2 * k + 0.5), 6)
        out.append(np.array(d.image([ramp or D.STEEL])))
    return out


IRON = tones(D.STEEL)
SLIVERS = 7


def steel():
    """What a blow made with nothing but strength gathers: slivers of light that are drawn to the weapon, and a glint that runs along it."""
    m = Model("Cast_Steel")
    for i in range(SLIVERS):
        n = "Sliver%d" % (i + 1)
        like = "Sliver1" if i else None
        m.add(n)
        m.block(n + "a", (4, 4, 20), of=n, turn=q_axis("z", 45), ramp=IRON, tone=lambda p: 0.44 + 0.016 * p[..., 2], form=0.24, edge=0.16, seed=3, like=like and like + "a")
        m.block(n + "b", (2, 2, 12), (0, 0, -15), of=n, turn=q_axis("z", 45), ramp=IRON, tone=lambda p: 0.30, form=0.2, edge=0.0, seed=4, like=like and like + "b")
    m.pair("Star", star(), (0, 0, 0), 1.45)
    return m


def steel_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    for i in range(SLIVERS):
        node = "Sliver%d" % (i + 1)
        a = TAU * (i / SLIVERS + rnd(i, 81, -0.05, 0.05))
        way = np.array((0.55 * math.sin(a + 0.9), math.cos(a), math.sin(a)))
        way = way / np.linalg.norm(way)
        side = np.cross(way, (1, 0, 0))
        born = 0.03 + 0.62 * ((i * 3) % SLIVERS) / SLIVERS
        long = min(0.36, 10.0 / n + 0.12)
        for f in range(0, c.length + 1):
            t = f / n
            k = share(born, born + long, t)
            far = 52 * (1 - k ** 1.7) + 7
            at = way * far + side * 15 * (1 - k)
            c.at(node, f, *at), c.turn(node, f, toward(-(way * 52 + side * 15), 0))
            c.big(node, f, (min(1, 4 * k), min(1, 4 * k), max(0.03, 0.45 + 0.75 * math.sin(math.pi * min(1, k * 1.05)))))
        c.show(node, 0, False), c.show(node, max(1, int(born * n))), c.show(node, max(2, int((born + long) * n)), False)
    glints = [0.52] if n < 36 else [0.30, 0.74]
    for s, way in (("Star", 1), ("Star_o", -1)):
        c.show(s, 0, False)
        for g in glints:
            at = int(g * n)
            for k in range(4):
                c.pic(s, at + (0, 2, 7, 11)[k], k)
            c.show(s, at), c.show(s, at + 14, False)
            c.big(s, at, 0.7), c.big(s, at + 3, 1.18), c.big(s, at + 13, 0.8)
            for f in range(0, 15, 2):
                c.by(s, at + f, q_axis("z", way * (-14 + 3.0 * f))), c.at(s, at + f, 0, 5 - 0.7 * f, -7 + 1.0 * f)
    return c


# ================================================================================================ claws and fists
def dig():
    """What an animal gathers: it digs in, the dust is drawn to its feet and the pebbles hop."""
    m = Model("Cast_Dig")
    for i in range(6):
        a = TAU * (i / 6 + 0.07)
        k = (10, 8, 11, 9, 7, 10)[i]
        m.block("Pebble%d" % (i + 1), (k, k - 1, k + 1), (40 * math.sin(a), 0, 40 * math.cos(a)), q_axis("y", 47 * i), ramp=ROCK, tone=lambda p: 0.46, form=0.36, rough=0.07, edge=0.22, seed=5 + i, glows=False)
    m.flat("Dust", dust_ring(), (0, 1.2, 0), q_axis("x", -90), 1.9, glows=False)
    return m


def dig_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    for i in range(6):
        node = "Pebble%d" % (i + 1)
        for f in range(0, c.length + 1, 2):
            t = f / n
            hop = abs(math.sin(math.pi * (f / (13.0 + 2 * (i % 3)) + 0.4 * i))) * (9 + 5 * (i % 2)) * ease(0.05, 0.5, t)
            c.at(node, f, 0, 2 + hop, 0), c.by(node, f, q_mul(q_axis("y", 4 * f), q_axis("x", 6 * f * (1 if i % 2 else -1))))
        born = 0.02 + 0.05 * i
        c.show(node, 0, False), c.show(node, max(1, int(born * n)))
        c.big(node, 0, 0.2), c.big(node, max(2, int((born + 0.12) * n)), 1.0)
    laps = 1 if n < 36 else 2
    for lap in range(laps):
        t0, long = int(lap * n / laps), n / laps
        for k in range(5):                                                       # drawn in: the ring plays from its edge to its middle, and lies thick round the feet
            c.pic("Dust", round(t0 + k * 0.17 * long), (4, 3, 2, 2, 1)[k])
        c.big("Dust", t0, 1.40), c.big("Dust", int(t0 + 0.85 * long), 0.95)
    c.show("Dust", 0)
    for f in range(n, c.length + 1, 8):
        c.big("Dust", f, 0.95 + 0.05 * ((f // 8) % 2)), c.pic("Dust", f, 1 + (f // 8) % 2)
    return c


def dig_goes(m):
    """It is off: dust behind it and pebbles kicked back."""
    c = Clip(m, 26)
    for i in range(6):
        node = "Pebble%d" % (i + 1)
        at = np.array(m.nodes[node].pivot)
        for f in range(0, 27, 2):
            c.at(node, f, at[0] / 40 * 0.7 * f, max(2, 4 + 4.0 * f - 0.22 * f * f), -1.6 * f), c.by(node, f, q_axis("x", -15 * f)), c.big(node, f, max(0.03, 1 - ease(16, 26, f)))
        c.show(node, 0), c.show(node, 25, False)
    for k in range(5):
        c.pic("Dust", 5 * k, k)
    c.at("Dust", 0, 0, 0, 0), c.at("Dust", 25, 0, 0, -14), c.big("Dust", 0, 0.7), c.big("Dust", 25, 1.3)
    c.show("Dust", 0), c.show("Dust", 25, False)
    return c


# ================================================================================================ arrows
ASH = tones(["#2b1a10", "#55351d", "#8a5a30", "#bd8748", "#e2b872", "#f7dfae", "#fff6e2"])
ROT = tones(["#17130f", "#33291f", "#554433", "#7a654c", "#a08a6b", "#c9b592", "#ece0c4"])
BONE = tones(["#33281d", "#6d5a43", "#a8906c", "#d6c19a", "#efe2c2", "#fbf4e2", "#ffffff"])
CLOTH = tones(["#3a0d14", "#7c1a22", "#b92f2b", "#e25a3c", "#f79a6a", "#ffd9b0", "#fff4e4"])
CREAM = tones(["#4a3a2a", "#7d6648", "#b59b72", "#dfca9f", "#f5e8c8", "#fffaea", "#ffffff"])
SLATE = tones(["#1d1a1c", "#38333a", "#59535c", "#7f7984", "#a8a2ad", "#d2cdd6", "#f0edf3"])


def fletching(size, bars, shaft=3.0, ragged=0.0):
    """A vane: a feather cut slanting at its front, straight at its back, in painted bars; ragged: how far its edge is eaten."""
    def cut(p):
        q = p[..., 2] / size[2] + 0.5                                               # 0 at its back, 1 at its front
        high = (p[..., 1] / size[1] + 0.5) * size[1]
        top = size[1] * np.clip((1.04 - q) / 0.42, 0, 1) ** 0.8 * np.where(q < 0.10, 0.72 + 2.8 * np.clip(q, 0, 1), 1.0)
        top = top - ragged * size[1] * (0.5 + 0.5 * np.sin(p[..., 2] * 2.1 + 1.0)) * (np.floor(p[..., 2] / 2) % 2)
        return high > np.maximum(1.0, top)

    def tone(p):
        q = p[..., 2] + 0.35 * p[..., 1]
        t = np.zeros(p.shape[:-1])
        for a, b, v in bars:
            t = np.where((q >= a) & (q < b), v, t)
        t = t - 0.10 * ((np.floor((p[..., 2] - 0.8 * p[..., 1]) / 2.0) % 2) > 0)
        near = np.zeros(p.shape[:-1], bool)
        for dy, dz in ((1.2, 0), (0, 1.4), (0, -1.4)):
            near |= cut(p + np.array([0, dy, dz]))
        return np.where(near, 0.10, t)
    return cut, tone


def streak(ramp, w=58, h=14, frames=3, salt=2):
    """The short way behind it, from its nock at the right: one stroke that thins out, a thinner one over and one under it, broken anew."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        y = h / 2
        m = d.stroke(w - 1, y, 10 + 5 * f, y, 2.4, 0.4)
        m |= d.stroke(w - 6 - 3 * f, y - 4.6, 26 - 5 * f, y - 4.0, 0.9, 0.4) | d.stroke(w - 10 + 2 * f, y + 4.6, 18 + 6 * f, y + 4.0, 0.9, 0.4)
        d.contour(1, 0, over=m)
        d.lay(m, 3), d.lay(d.stroke(w - 1, y, 24 + 4 * f, y, 1.4, 0.4), 5)
        out.append(np.array(d.image([ramp])))
    return out


# What an arrow is made of: its shaft, its bands, its three vanes (one a warning, two like each other), its head (steel, stone, bone, a
# crystal), how long, what is about its head, and what it leaves behind it.
ARROWS = {
    "": dict(what="An arrow of ash: painted vanes, a head of steel that catches the light, thread wound on at both ends.", wood=ASH, vanes=(CLOTH, CREAM, CLOTH), head=IRON, band=BRASS, air=D.AIR),
    "Fire": dict(what="The arrow with its head alight, its shaft charred.", wood=COAL, vanes=(CLOTH, HOT, CLOTH), head=HOT, band=COAL, air=D.HOT, lit=True, about="flame"),
    "Ice": dict(what="The arrow with a head of ice, frost down its shaft.", wood=tones(["#16324a", "#27567a", "#4a86ac", "#86b8d4", "#bfe0ee", "#e8f8ff", "#ffffff"]), vanes=(ICE, CREAM, ICE), head=ICE, band=ICE, air=D.ICE if hasattr(D, "ICE") else D.AIR, lit=True, about="frost", cut="crystal"),
    "Storm": dict(what="The arrow of copper: sparks jump along it, lightning lies behind it.", wood=COPPER, vanes=(COPPER, CREAM, COPPER), head=COPPER, band=IRON, air=D.STORM, about="sparks", cut="spike"),
    "Light": dict(what="The arrow that is a light: a head of gold with the sun behind it.", wood=BRASS, vanes=(CREAM, BRASS, CREAM), head=BRASS, band=CREAM, air=D.LIGHT, lit=True, about="sun"),
    "Arcane": dict(what="The arrow with a head of violet glass in a ring of marks.", wood=tones(["#170d2c", "#2f1a56", "#553092", "#8655c8", "#b98be6", "#e2c8fa", "#ffffff"]), vanes=(VIOLET, CREAM, VIOLET), head=VIOLET, band=BRASS, air=VIOLET_HEX, lit=True, about="marks", cut="crystal"),
    "Earth": dict(what="The arrow with a head of flint, chips going round it.", wood=ASH, vanes=(ROCK, CREAM, ROCK), head=SLATE, band=ROCK, air=D.DUST, about="chips", cut="flint"),
    "Void": dict(what="The arrow with a hole for a head.", wood=NIGHT, vanes=(NIGHT, VIOLET, NIGHT), head=NIGHT, band=VIOLET, air=D.VOID, about="hole", cut="crystal"),
    "Long": dict(what="The long shaft: near two blocks of yew bound with iron, its head as long as a hand, barbed twice.", wood=tones(["#2a120c", "#542316", "#8a3f24", "#bd6a3c", "#e29d66", "#f8d3a4", "#fff3e0"]), vanes=(IRON, CREAM, IRON), head=IRON, band=IRON, air=D.AIR, long=1.62, cut="lance"),
    "Bone": dict(what="A dead archer's arrow: rotten wood that is not straight, a head of bone, what is left of its feathers.", wood=ROT, vanes=(SLATE, ROT, SLATE), head=BONE, band=ROT, air=D.DUST, cut="bone", ragged=0.55, bent=True),
}
VANE = (1, 13, 23)


def arrow(kind=""):
    of = ARROWS[kind]
    m = Model("Cast_Arrow" + ("_" + kind if kind else ""))
    m.add("Arrow")
    k = of.get("long", 1.0)
    half = 27.0 * k                                                               # the shaft's half length
    grain = lambda p: 0.44 + 0.10 * (np.floor((p[..., 0] + p[..., 1] + 0.22 * np.sin(p[..., 2] * 0.35)) / 1.6) % 2)
    lit = of.get("lit", False)
    bent = 3.0 if of.get("bent") else 0.0
    shaft = dict(of="Arrow", ramp=of["wood"], tone=grain, form=0.30, rough=0.06, edge=0.16, glows=False)
    m.block("ShaftA", (5, 5, half + 1), (0, 0.5 if bent else 0, -half / 2), q_mul(q_axis("x", -bent), q_axis("z", 45)), seed=3, **shaft)
    m.block("ShaftB", (5, 5, half + 1), (0, 0.5 if bent else 0, half / 2), q_mul(q_axis("x", bent), q_axis("z", 45)), seed=7, **shaft)
    bands = [-half + 2.5, -half + 27, half - 2] if k == 1.0 else [-half + 2.5, -half + 27, -4, 14, half - 2]
    for i, z in enumerate(bands):
        m.block("Band%d" % (i + 1), (7, 7, 4), (0, 0, z), q_axis("z", 45), "Arrow", ramp=of["band"], tone=lambda p: 0.46 + 0.2 * (np.floor(p[..., 2]) % 2), form=0.30, edge=0.18, seed=11, glows=False, like="Band1" if i else None)
    # three vanes, a third of a turn apart
    for i in range(3):
        cut, tone = fletching(VANE, [(-20, -7, 0.44), (-7, -3, 0.78), (-3, 3, 0.44), (3, 6, 0.78), (6, 30, 0.44)], ragged=of.get("ragged", 0))
        ramp = of["vanes"][i]
        a = math.radians(120 * i + 90)
        like = "Vane1" if i == 2 else None
        m.block("Vane%d" % (i + 1), VANE, (8.6 * math.cos(a), 8.6 * math.sin(a), -half + 14.5), q_axis("z", 120 * i), "Arrow", ramp=ramp, tone=tone, form=0.10, edge=0.0, rough=0.03, seed=17 + i, cut=cut, faces=["left", "right"], glows=False, like=like)
    head(m, of, half)
    about = of.get("about")
    z = half + 7
    if about == "flame":
        m.pair("About", comet(34, 50, 5, 6), (0, 0, z + 5 - 25), 1.0, "Arrow", roll=90)
    elif about == "frost":
        m.pair("About", rime(50, 24, 3, 5), (0, 0, z - 16), 1.05, "Arrow")
    elif about == "sparks":
        m.pair("About", arc(52, 18, 6, 31), (0, 0, 0), 1.1, "Arrow"), m.pair("About2", arc(52, 18, 6, 57), (0, 0, 4), 1.0, "Arrow", roll=180)
    elif about == "sun":
        m.pair("About", sun_disc(17, 3, 12), (0, 0, z), 1.25, "Arrow")
    elif about == "marks":
        m.pair("About", rune_ring(17, 4, 3), (0, 0, z - 4), 1.1, "Arrow")
    elif about == "hole":
        m.pair("About", swirl(16, 4, 3), (0, 0, z - 3), 1.35, "Arrow"), m.pair("About2", rim(9, 4), (0, 0, z - 1), 1.1, "Arrow")
    elif about == "chips":
        for i in range(4):
            m.block("Chip%d" % (i + 1), (5, 4, 6), (0, 0, z - 5), q_axis("y", 41 * i), "Arrow", ramp=ROCK, tone=lambda p: 0.5, form=0.34, edge=0.2, seed=61, glows=False, like="Chip1" if i else None)
    if kind == "Storm":
        m.pair("Streak", jumps(66, 26, 3, 12), (0, 0, -half - 34), (1.05, 0.9))
    else:
        m.pair("Streak", streak(of["air"]), (0, 0, -half - 27), (1.0, 1.0))
    if of["head"] in (IRON, COPPER):                                             # metal catches the light
        m.pair("Glint", star(13, 4), (0, 0, z + 6), 1.0)
    return m


def head(m, of, half):
    """An arrow's head, by its cut."""
    cut, lit = of.get("cut", "broad"), of.get("lit", False)
    how = dict(of="Arrow", ramp=of["head"], rough=0.07 if cut == "bone" else 0.04, glows=lit)
    at = half
    if cut == "broad":                                                           # a leaf of steel, hollow ground: its middle a ridge, its edges bright, and barbs
        m.block("HeadA", (17, 4, 8), (0, 0, at + 4), q_axis("z", 90), tone=lambda p: 0.42 + 0.030 * np.abs(p[..., 0]), form=0.26, edge=0.30, seed=31, **how)
        m.block("HeadB", (12, 5, 8), (0, 0, at + 11), q_axis("z", 90), tone=lambda p: 0.46 + 0.040 * np.abs(p[..., 0]), form=0.26, edge=0.30, seed=32, **how)
        m.block("HeadC", (6, 5, 8), (0, 0, at + 18), q_axis("z", 90), tone=lambda p: 0.60, form=0.26, edge=0.30, seed=33, **how)
        m.block("BarbA", (4, 3, 9), (0, 7.5, at - 2), q_axis("x", 20), tone=lambda p: 0.40, form=0.26, edge=0.30, seed=34, **how)
        m.block("BarbB", (4, 3, 9), (0, -7.5, at - 2), q_axis("x", -20), tone=lambda p: 0.34, form=0.26, edge=0.30, seed=34, like="BarbA", **how)
    elif cut == "lance":
        m.block("HeadA", (18, 5, 10), (0, 0, at + 5), q_axis("z", 90), tone=lambda p: 0.40 + 0.030 * np.abs(p[..., 0]), form=0.26, edge=0.30, seed=31, **how)
        m.block("HeadB", (13, 6, 14), (0, 0, at + 16), q_axis("z", 90), tone=lambda p: 0.46 + 0.040 * np.abs(p[..., 0]), form=0.26, edge=0.30, seed=32, **how)
        m.block("HeadC", (7, 5, 13), (0, 0, at + 29), q_axis("z", 90), tone=lambda p: 0.58, form=0.26, edge=0.30, seed=33, **how)
        for i, (y, z) in enumerate(((8.5, -3), (-8.5, -3), (6.5, -13), (-6.5, -13))):
            m.block("Barb%s" % "ABCD"[i], (4, 4, 12), (0, y, at + z), q_axis("x", 24 if y > 0 else -24), tone=lambda p: 0.40, form=0.26, edge=0.30, seed=34, like="BarbA" if i else None, **how)
    elif cut == "crystal":
        dim = 0.02 if of["head"] is NIGHT else 0.0
        t0 = 0.10 if dim else 0.44
        m.block("HeadA", (11, 11, 13), (0, 0, at + 4), q_axis("z", 45), tone=lambda p: t0, form=0.32, planes=0.08, wide=8, edge=0.30, seed=31, **how)
        m.block("HeadB", (8, 8, 13), (0, 0, at + 13), q_axis("z", 20), tone=lambda p: t0 + 0.08, form=0.32, planes=0.08, wide=8, edge=0.30, seed=32, **how)
        m.block("HeadC", (4, 4, 10), (0, 0, at + 23), q_axis("z", 45), tone=lambda p: t0 + 0.18, form=0.26, edge=0.24, seed=33, **how)
        m.block("BarbA", (5, 5, 13), (0, 7, at - 1), q_mul(q_axis("x", 26), q_axis("z", 45)), tone=lambda p: t0, form=0.30, edge=0.30, seed=34, **how)
        m.block("BarbB", (5, 5, 13), (0, -7, at - 1), q_mul(q_axis("x", -26), q_axis("z", 45)), tone=lambda p: t0, form=0.30, edge=0.30, seed=34, like="BarbA", **how)
    elif cut == "spike":
        m.block("HeadA", (10, 10, 9), (0, 0, at + 3), q_axis("z", 45), tone=lambda p: 0.34, form=0.32, planes=0.08, wide=8, edge=0.28, seed=31, **how)
        m.block("HeadB", (7, 7, 13), (0, 0, at + 12), q_axis("z", 45), tone=lambda p: 0.42, form=0.32, edge=0.28, seed=32, **how)
        m.block("HeadC", (4, 4, 11), (0, 0, at + 23), q_axis("z", 45), tone=lambda p: 0.60, form=0.28, edge=0.24, seed=33, **how)
        for i in range(3):                                                       # it is wound with wire
            m.block("Coil%d" % (i + 1), (8, 8, 3), (0, 0, -2 + 9 * i), q_mul(q_axis("x", 14), q_axis("z", 45)), "Arrow", ramp=of["head"], tone=lambda p: 0.52, form=0.30, edge=0.2, seed=35, glows=False, like="Coil1" if i else None)
    elif cut == "flint":
        m.block("HeadA", (18, 8, 12), (0, 0, at + 5), q_mul(q_axis("z", 90), q_axis("y", 8)), tone=lambda p: 0.42, form=0.34, planes=0.16, wide=6, edge=0.26, seed=31, **how)
        m.block("HeadB", (11, 7, 11), (0, 0, at + 14), q_mul(q_axis("z", 80), q_axis("y", -6)), tone=lambda p: 0.48, form=0.34, planes=0.16, wide=6, edge=0.26, seed=32, **how)
        m.block("HeadC", (6, 5, 8), (0, 0, at + 22), q_axis("z", 90), tone=lambda p: 0.60, form=0.30, planes=0.14, wide=5, edge=0.26, seed=33, **how)
    elif cut == "bone":
        m.block("HeadA", (9, 8, 14), (0, 0, at + 4), q_axis("z", 30), tone=lambda p: 0.46, form=0.30, edge=0.22, seed=31, **how)
        m.block("HeadB", (6, 6, 13), (0, 0.6, at + 15), q_mul(q_axis("x", -5), q_axis("z", 45)), tone=lambda p: 0.56, form=0.28, edge=0.2, seed=32, **how)
        m.block("HeadC", (3, 3, 8), (0, 1.4, at + 24), q_mul(q_axis("x", -8), q_axis("z", 45)), tone=lambda p: 0.70, form=0.24, edge=0.2, seed=33, **how)
        for i, (y, a) in enumerate(((7, 34), (-7, -30))):                         # what was a joint makes its barbs
            m.block("Barb%s" % "AB"[i], (5, 5, 11), (0, y, at - 1), q_mul(q_axis("x", a), q_axis("z", 45)), tone=lambda p: 0.42, form=0.30, edge=0.22, seed=34 + i, **how)


def shaft_piece(part):
    """The long shaft, stuck through two bodies: a stretch of it (Line_Shaft), its end with the vanes, its end with the head. As thick as the arrow it was."""
    of = ARROWS["Long"]
    m = Model("Line_Shaft" + part)
    m.add("Arrow")
    grain = lambda p: 0.40 + 0.12 * (np.floor((p[..., 0] + p[..., 1] + 0.22 * np.sin(p[..., 2] * 0.35)) / 2.0) % 2)
    m.block("Wood", (9, 9, 34), (0, 0, 0), q_axis("z", 45), "Arrow", ramp=of["wood"], tone=grain, form=0.30, rough=0.06, edge=0.18, seed=3, glows=False)
    m.block("Band", (12, 12, 6), (0, 0, 10 if part != "_Head" else -8), q_axis("z", 45), "Arrow", ramp=IRON, tone=lambda p: 0.36 + 0.2 * (np.floor(p[..., 2] / 1.5) % 2), form=0.30, edge=0.2, seed=11, glows=False)
    if part == "_Vanes":
        for i in range(3):
            cut, tone = fletching((1, 18, 32), [(-20, -9, 0.44), (-9, -4, 0.78), (-4, 3, 0.44), (3, 7, 0.78), (7, 30, 0.44)])
            a = math.radians(120 * i + 90)
            m.block("Vane%d" % (i + 1), (1, 18, 32), (12.5 * math.cos(a), 12.5 * math.sin(a), -2), q_axis("z", 120 * i), "Arrow", ramp=of["vanes"][i], tone=tone, form=0.10, edge=0.0, rough=0.03, seed=17 + i, cut=cut, faces=["left", "right"], glows=False)
    if part == "_Head":
        head(m, of, 10)
    model, atlas, n = m.finish()
    c = Clip(m, 120, True)
    for f in range(0, 121, 12):
        c.turn("Arrow", f, q_axis("x", 0.8 * math.sin(TAU * f / 120)))
    return model, atlas, {"Loop": c.write()}, n, m


def _about(c, kind, f, k, turn=0.0):
    """What is about an arrow's head, so far grown (0..1)."""
    of = ARROWS[kind]
    about = of.get("about")
    if about == "chips":
        for i in range(4):
            a = TAU * (i / 4) + math.radians(turn)
            c.at("Chip%d" % (i + 1), f, 13 * k * math.sin(a), 13 * k * math.cos(a), 5 * math.sin(2 * a)), c.by("Chip%d" % (i + 1), f, q_axis("x", 3 * turn)), c.big("Chip%d" % (i + 1), f, max(0.03, k))
    elif about:
        spin = {"sun": 1.0, "marks": 1.0, "hole": -2.0}.get(about, 0.0)
        for s, way in (("About", 1), ("About_o", -1)):
            c.big(s, f, max(0.03, k))
            if spin:
                c.by(s, f, q_axis("z", way * spin * turn))
        for s in c.both("About2") if "About2" in c.m.nodes else []:
            c.big(s, f, max(0.03, k))


def _flicks(c, kind):
    if ARROWS[kind].get("about") and "About" in c.m.nodes:
        c.flick("About", {"sparks": 3, "marks": 6}.get(ARROWS[kind]["about"], 4))
        if "About2" in c.m.nodes:
            c.flick("About2", 3 if ARROWS[kind]["about"] == "sparks" else 4, start=1)


SKYWARD = 52                                                                       # how steeply an arrow is aimed that comes down again


def arrow_gathers(kind):
    def gathers(m, ms, stays=False):
        """On the string: drawn back while it is aimed, trembling, a glint on its head as it is let go."""
        n, hold = frames_of(ms), frames_of(HOLDS)
        c = Clip(m, n + hold)
        half = 27.0 * ARROWS[kind].get("long", 1.0)
        for f in range(0, c.length + 1, 1 if n < 32 else 2):
            t = f / n
            back = 16 * ease(0.10, 0.80, t) - 5 * (1 - share(0, 0.12, t))
            shake = 0.7 * share(0.6, 0.9, t)
            aim = -(SKYWARD if stays else 3) * ease(0.0, 0.62, t)
            q = q_axis("x", aim + 0.5 * shake * math.sin(2.4 * f))
            c.turn("Arrow", f, q)
            y, z = back * math.sin(math.radians(aim)), -back * math.cos(math.radians(aim))
            c.at("Arrow", f, 0, y + (6 * share(0, 0.6, t) if stays else 0) + shake * math.sin(3.1 * f), z)
            _about(c, kind, f, 0.25 + 0.80 * ease(0.15, 0.95, t), 260 * t)
        c.show("Arrow", 0, False), c.show("Arrow", 1)
        _flicks(c, kind)
        for s in c.both("Streak"):
            c.show(s, 0, False)
        if "Glint" in m.nodes:
            tip = half + 13
            for s, way in (("Glint", 1), ("Glint_o", -1)):
                c.show(s, 0, False)
                a = math.radians(-(SKYWARD if stays else 3))
                y, z = 16 * math.sin(a), -16 * math.cos(a)
                at = int(0.70 * n)
                c.at(s, at, 0, tip * math.sin(-a) + y + (6 if stays else 0), tip * math.cos(a) + z - tip)
                for k in range(4):
                    c.pic(s, at + (0, 2, 7, 10)[k], k)
                c.show(s, at), c.show(s, at + 13, False)
                c.by(s, at, q_axis("z", way * -12)), c.by(s, at + 13, q_axis("z", way * 26))
        return c
    return gathers


def arrow_flies(kind):
    def flies(m):
        c = Clip(m, 30, True, wake=-30)
        for f in range(0, 31):
            a = TAU * f / 30
            c.turn("Arrow", f, q_mul(q_mul(q_axis("x", 1.6 * math.sin(2 * a)), q_axis("y", 1.4 * math.cos(2 * a))), q_axis("z", 0 if ARROWS[kind].get("about") else 360 * f / 30)))
            c.at("Arrow", f, 0, 0, 0)
            _about(c, kind, f, 1.0 + 0.05 * math.sin(3 * a), 360 * f / 30)
        _flicks(c, kind)
        c.flick("Streak", 3)
        for s in c.both("Glint") if "Glint" in m.nodes else []:                     # its head catches the light once a turn
            for f, i, k in ((0, 0, 0.5), (3, 1, 0.95), (8, 2, 0.8), (12, 3, 0.5)):
                c.pic(s, f, i), c.big(s, f, k)
            c.big(s, 30, 0.5), c.pic(s, 30, 0)
            c.show(s, 0), c.show(s, 14, False), c.show(s, 30)
        return c
    return flies


def arrow_goes(kind):
    def goes(m):
        """Let go at the sky: it is over the top of the picture in a quarter of a second, its streak behind it."""
        c = Clip(m, 22)
        a = math.radians(SKYWARD)
        way = np.array((0.0, math.sin(a), math.cos(a)))
        half = 27.0 * ARROWS[kind].get("long", 1.0)
        for f in range(0, 23):
            far = -16 + 26.0 * f
            c.turn("Arrow", f, q_mul(q_axis("x", -SKYWARD), q_axis("z", 24 * f)))
            c.at("Arrow", f, *(way * far + np.array((0, 6, 0))))
            _about(c, kind, f, 1.0, 14 * f)
            for s, side in (("Streak", 1), ("Streak_o", -1)):
                at = way * (far - half - 27 - 6) + np.array((0, 6, 0)) - np.array(m.nodes[s].pivot)
                c.at(s, f, *at), c.turn(s, f, q_mul(q_axis("x", -SKYWARD), m.nodes[s].rot)), c.big(s, f, (1.6, 1.1, 1))
        _flicks(c, kind), c.flick("Streak", 3)
        c.show("Arrow", 0), c.show("Arrow", 21, False)
        for s in c.both("Streak"):
            c.show(s, 0, False), c.show(s, 2), c.show(s, 21, False)
        for s in c.both("Glint") if "Glint" in m.nodes else []:
            c.show(s, 0, False)
        return c
    return goes


def an_arrow(kind):
    """What THINGS says of one of the arrows."""
    make = lambda: arrow(kind)
    make.__doc__ = ARROWS[kind]["what"]
    return make, arrow_gathers(kind), arrow_flies(kind), arrow_goes(kind)


# ================================================================================================ a spear, a bomb
HIDE = tones(["#24160e", "#4c2f1c", "#7b5030", "#aa7748", "#d3a470", "#f2d3a6", "#fff2dc"])
BRONZE = tones(["#2b1a0c", "#5c3b16", "#946326", "#c8933c", "#ecc56c", "#fdeab2", "#fffbe8"])


def spear():
    """A trork's spear, a man's height long: a shaft bound with hide, a leaf of bronze, two feathers that flutter."""
    m = Model("Cast_Spear")
    m.add("Spear")
    grain = lambda p: 0.30 + 0.12 * (np.floor((p[..., 0] + p[..., 1] + 0.22 * np.sin(p[..., 2] * 0.3)) / 1.7) % 2)
    for i, (z, a) in enumerate(((-33, 1.0), (0, -0.8), (32, 0.6))):
        m.block("Shaft%s" % "ABC"[i], (6, 6, 34), (0, 0, z), q_mul(q_axis("x", a), q_axis("z", 45)), "Spear", ramp=ASH, tone=grain, form=0.32, rough=0.06, edge=0.16, seed=3 + i, glows=False)
    for i, (z, long) in enumerate(((-46, 4), (-6, 13), (45, 8))):
        m.block("Hide%d" % (i + 1), (8, 8, long), (0, 0, z), q_axis("z", 45), "Spear", ramp=HIDE, tone=lambda p: 0.28 + 0.18 * (np.floor((p[..., 2] + 0.5 * p[..., 0]) / 2) % 2), form=0.30, edge=0.2, seed=11 + i, glows=False)
    ridge = lambda p: 0.30 + 0.030 * np.abs(p[..., 0])
    for i, (w, long, z) in enumerate(((12, 7, 52), (19, 10, 60), (14, 9, 69), (8, 9, 77), (4, 6, 84))):
        m.block("Head%s" % "ABCDE"[i], (w, 5 if i < 4 else 3, long), (0, 0, z), q_axis("z", 90), "Spear", ramp=BRONZE, tone=ridge if i < 4 else (lambda p: 0.66), form=0.30, planes=0.05, wide=9, edge=0.30, seed=21 + i, glows=False)
    for i in range(2):
        cut, tone = fletching((1, 11, 26), [(-40, 5, 0.44), (5, 9, 0.82), (9, 40, 0.44)])
        m.block("Plume%d" % (i + 1), (1, 11, 26), (0, 0, 0), B.QI, "Spear", ramp=CLOTH, tone=tone, form=0.10, edge=0.0, rough=0.03, seed=31, cut=cut, faces=["left", "right"], glows=False, like="Plume1" if i else None)
    m.pair("Streak", streak(D.AIR, 70, 16), (0, 0, -86), (1.05, 1.0))
    m.pair("Glint", star(14, 4), (0, 0, 70), 1.0)
    return m


def _plumes(c, f, blown):
    """Its two feathers, tied on behind the head: hanging, or blown back."""
    for i in range(2):
        s = 1 if i else -1
        hang = (1 - blown) * 72
        wave = 9 * math.sin(TAU * f / 15 + 2.2 * i)
        q = q_mul(q_axis("x", -hang * 0.9 + s * 14 * blown + wave * blown), q_axis("y", s * 16 + wave * (1 - blown)))
        tail = np.array(rot3(q, np.array((0.0, 0.0, -13.0))))
        c.turn("Plume%d" % (i + 1), f, q), c.at("Plume%d" % (i + 1), f, tail[0], tail[1], 41 + tail[2])


def rot3(q, v):
    """A point turned."""
    return B.q_to_mat(q)[:3, :3] @ np.asarray(v, float)


def spear_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    for f in range(0, c.length + 1, 1 if n < 32 else 2):
        t = f / n
        up = ease(0, 0.42, t)
        back = 26 * ease(0.36, 0.86, t)                                          # brought up level with the eye, drawn back over the shoulder
        shake = 0.9 * share(0.7, 0.95, t)
        q = q_mul(q_axis("x", 58 * (1 - up) - 7 * ease(0.36, 0.86, t) + 0.5 * shake * math.sin(2.2 * f)), B.QI)
        c.turn("Spear", f, q), c.at("Spear", f, 0, -20 * (1 - up) + 16 * up + shake * math.sin(3.1 * f), -30 * (1 - up) - back)
        _plumes(c, f, 0.1)
    for s in c.both("Streak"):
        c.show(s, 0, False)
    for s, way in (("Glint", 1), ("Glint_o", -1)):
        at = int(0.74 * n)
        c.show(s, 0, False), c.show(s, at), c.show(s, at + 13, False)
        c.at(s, at, 0, 26, -26)
        for k in range(4):
            c.pic(s, at + (0, 2, 7, 10)[k], k)
        c.by(s, at, q_axis("z", way * -12)), c.by(s, at + 13, q_axis("z", way * 26))
    return c


def spear_flies(m):
    c = Clip(m, 30, True, wake=-60)
    for f in range(0, 31):
        a = TAU * f / 30
        c.turn("Spear", f, q_mul(q_mul(q_axis("x", 1.8 * math.sin(2 * a)), q_axis("y", 1.4 * math.cos(2 * a))), q_axis("z", 360 * f / 30)))
        c.at("Spear", f, 0, 0, 0)
        _plumes(c, f, 1.0)
    c.flick("Streak", 3)
    for s in c.both("Glint"):
        c.show(s, 0, False)
    return c


def fuse_spark(r=13, frames=4):
    """The end of a fuse: a star of sparks, never the same."""
    out, w = [], 2 * r + 3
    c = w / 2
    for f in range(frames):
        d = D.Ink(w, w)
        m = np.zeros((w, w), bool)
        for i in range(9):
            a = TAU * (i / 9 + rnd(i, 91 + f, -0.03, 0.03)) + 0.35 * f
            far = r * rnd(i, 95 + f, 0.45, 1.0)
            m |= d.stroke(c + 2 * math.cos(a), c + 2 * math.sin(a), c + far * math.cos(a), c + far * math.sin(a), 1.2, 0.5)
        d.contour(1, 0, over=m)
        d.lay(m, 2), d.lay(m & d.disc(c, c, r * 0.66), 3), d.lay(d.disc(c, c, r * 0.36), 4), d.lay(d.disc(c, c, r * 0.22), 6)
        out.append(np.array(d.image([D.HOT])))
    return out


FUSE = [((0, 21, 1), 8), ((0, 26, 4), 40), ((0, 28.5, 9), 78)]


def bomb():
    """A goblin's bomb: a ball of black iron in a brass band, a crooked fuse with a star of sparks at its end."""
    m = Model("Cast_Bomb")
    m.add("Bomb")
    dark = tones(["#0f0f16", "#1f202b", "#343645", "#535669", "#7e8296", "#b8bccb", "#eef0f7"])
    for i, (size, q) in enumerate((((26, 26, 26), q_axis("y", 12)), ((22, 31, 22), q_axis("y", 45)), ((31, 21, 22), q_axis("y", -20)), ((22, 21, 31), q_axis("y", 24)))):
        m.block("Iron%s" % "ABCD"[i], size, (0, 0, 0), q, "Bomb", ramp=dark, tone=lambda p: 0.36, form=0.40, planes=0.05, wide=12, rough=0.05, edge=0.22, seed=3 + i, glows=False)
    m.block("Band", (34, 6, 34), (0, -2, 0), q_axis("y", 45), "Bomb", ramp=BRASS, tone=lambda p: 0.40 + 0.22 * (np.floor((p[..., 0] + p[..., 2]) / 5) % 2), form=0.34, edge=0.22, seed=9, glows=False)
    m.block("Band2", (34, 6, 34), (0, -2, 0), q_axis("y", 0), "Bomb", ramp=BRASS, tone=lambda p: 0.40 + 0.22 * (np.floor((p[..., 0] + p[..., 2]) / 5) % 2), form=0.34, edge=0.22, seed=9, glows=False, like="Band")
    m.block("Neck", (12, 6, 12), (0, 17, 0), q_axis("y", 30), "Bomb", ramp=BRASS, tone=lambda p: 0.44, form=0.32, edge=0.24, seed=10, glows=False)
    for i, (at, a) in enumerate(FUSE):
        m.block("Fuse%d" % (i + 1), (3, 7, 3), at, q_axis("x", a), "Bomb", ramp=HIDE, tone=lambda p: 0.52 + 0.18 * (np.floor(p[..., 1] / 1.5) % 2), form=0.26, edge=0.1, seed=12, glows=False, like="Fuse1" if i else None)
    m.pair("Spark", fuse_spark(), (0, 30, 13), 1.15, "Bomb")
    m.pair("Glow", halo(D.HOT, 15, 9, 3), (0, 0, 0), 1.9)
    return m


def bomb_gathers(m, ms):
    """Held up and lit: the fuse burns down while the arm goes back."""
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    for f in range(0, c.length + 1, 1 if n < 32 else 2):
        t = f / n
        up = pop(share(0, 0.35, t), 1.10)
        back = ease(0.55, 1.0, t)
        c.turn("Bomb", f, q_mul(q_axis("x", -34 * back + 5 * math.sin(TAU * f / 20)), q_axis("y", 24 * t)))
        c.at("Bomb", f, 0, -44 * (1 - up) + 9 * back, -12 * back)
        burnt = ease(0.25, 1.05, t)
        for i in range(3):
            c.big("Fuse%d" % (i + 1), f, max(0.03, 1 - share(1 - (i + 1) / 3.4, 1 - i / 3.4, burnt * 0.9)))
        k = 3 * (1 - burnt * 0.72)
        i, q = min(2, int(k)), k - min(2, int(k))
        a, b = np.array(FUSE[max(0, i - 1)][0], float) if i else np.array((0, 18.0, 0)), np.array(FUSE[i][0], float)
        at = a + (b - a) * q + (np.array((0, 1.5, 4)) if i == 2 else 0)
        for s, way in (("Spark", 1), ("Spark_o", -1)):
            c.at(s, f, *(at - np.array((0, 30, 13)))), c.big(s, f, max(0.03, (0.55 + 0.75 * t) * (1 + 0.16 * math.sin(1.9 * f)))), c.by(s, f, q_axis("z", way * 31 * (f // 3)))
        for s in c.both("Glow"):
            c.big(s, f, 0.5 + 0.55 * share(0.7, 1.0, t) + 0.1 * math.sin(TAU * f / 8))
    c.flick("Spark", 3), c.flick("Glow", 5)
    for s in c.both("Glow"):
        c.show(s, 0, False), c.show(s, int(0.70 * n))
    return c


def bomb_flies(m):
    """End over end, its sparks after it."""
    c = Clip(m, 24, True, wake=-14)
    for f in range(0, 25):
        c.turn("Bomb", f, q_mul(q_axis("x", -34 + 360 * f / 24), q_axis("y", 24)))
        c.at("Bomb", f, 0, 0, 0)
        c.big("Fuse3", f, 0.03), c.big("Fuse2", f, 0.6), c.big("Fuse1", f, 1.0)
        for s, way in (("Spark", 1), ("Spark_o", -1)):
            c.at(s, f, 0, -5, -9), c.big(s, f, 1.30 + 0.16 * math.sin(TAU * f / 6)), c.by(s, f, q_axis("z", way * 30 * (f // 2)))
        for s in c.both("Glow"):
            c.big(s, f, 1.05 + 0.10 * math.sin(TAU * f / 8))
    c.flick("Spark", 2), c.flick("Glow", 4)
    return c


# ================================================================================================ a song
AMBER = tones(["#3b1a08", "#7a3c10", "#bb6a1a", "#efa032", "#ffcf6a", "#ffeeb4", "#fffbe8"])


def waves(r=24, frames=4):
    """Sound going out: three bows of it, one behind another, that thin as they widen."""
    out, w = [], 2 * r + 3
    c = w / 2
    for f in range(frames):
        d = D.Ink(w, w)
        m = np.zeros((w, w), bool)
        for i in range(3):
            q = (i + f / frames) / 3.0
            a = (d.turn(c, c) + 0.5) % 1.0 - 0.5                                    # 0 is ahead: to the right
            m |= d.ring(c, c, 6 + (r - 6) * q, 3.4 - 2.0 * q) & (np.abs(a) < 0.17 - 0.03 * q)
        d.contour(1, 0, over=m)
        d.lay(m, 3), d.lay(m & d.disc(c, c, r * 0.62), 4)
        out.append(np.array(d.image([D.LIGHT])))
    return out


NOTES = [((0, 2, 0), 1.0), ((9, 14, -20), 0.80), ((-8, -9, -26), 0.72), ((6, -16, 16), 0.62)]


def song():
    """Notes in blocks, of amber: they jump out of the strings one after another and dance about the first; sound goes out before them."""
    m = Model("Cast_Song")
    how = dict(ramp=AMBER, form=0.30, planes=0.05, wide=9, edge=0.26)
    for i, (at, k) in enumerate(NOTES):
        n = "Note%d" % (i + 1)
        m.add(n, at)
        two = i in (0, 3)
        like = "Note1" if i == 3 else "Note2" if i == 2 else None
        heads = ((0, -11, -9), (0, -8, 9)) if two else ((0, -11, -4),)
        for h, p in enumerate(heads):                                              # a quaver, or two under one beam
            m.block(n + "a%d" % h, (9, 10, 14), p, q_axis("x", 20), n, tone=lambda p: 0.44, seed=3, like=(like + "a0") if like else (n + "a0" if h else None), **how)
            m.block(n + "b%d" % h, (4, 27, 4), (0, p[1] + 13, p[2] + 5), B.QI, n, tone=lambda p: 0.36, seed=5, like=(like + "b0") if like else (n + "b0" if h else None), **how)
        if two:
            m.block(n + "c", (5, 7, 24), (0, 15.5, 5), q_axis("x", -9), n, tone=lambda p: 0.42, seed=7, like=like and like + "c", **how)
        else:
            m.block(n + "c", (4, 5, 13), (0, 12, 6), q_axis("x", 38), n, tone=lambda p: 0.44, seed=8, like=like and like + "c", **how)
    m.pair("Waves", waves(), (0, 0, 10), 1.5)
    return m


def _dance(i, a):
    """Where a note is as they dance round the first."""
    return np.array((9 * math.sin(a + 2.1 * i), 17 * math.sin(1.0 * a + 2.1 * i), 27 * math.cos(1.0 * a + 2.1 * i)))


def song_gathers(m, ms):
    n, hold = frames_of(ms), frames_of(HOLDS)
    c = Clip(m, n + hold)
    for i, (home, k) in enumerate(NOTES):
        node = "Note%d" % (i + 1)
        born = 0.03 + 0.19 * i
        for f in range(0, c.length + 1, 1 if n < 32 else 2):
            t = f / n
            g = share(born, born + 0.34, t)
            up = D.out(g, 1.9)
            at = np.array((0, 3 * math.sin(TAU * f / 22), 0)) if i == 0 else _dance(i, TAU * f / 52)
            low = np.array((-4.0, -26.0, -18.0))
            c.at(node, f, *(low + (at - low) * up - np.array(home) + (np.array(home) if i == 0 else 0)))
            c.turn(node, f, q_axis("x", (11 * math.sin(TAU * f / 22 + 1.7 * i)) - 60 * (1 - up)))
            c.grow(node, f, max(0.03, k * pop(g, 1.25) * (1 + 0.07 * math.sin(TAU * f / 11 + i))))
        c.show(node, 0, False), c.show(node, max(1, int(born * n)))
    for s in c.both("Waves"):
        c.show(s, 0, False), c.show(s, int(0.42 * n))
        c.big(s, 0, 0.3), c.big(s, int(0.42 * n), 0.35), c.big(s, n, 1.0), c.big(s, c.length, 1.0)
    c.flick("Waves", 5)
    return c


def song_flies(m):
    c = Clip(m, 32, True, wake=-20)
    for f in range(0, 33):
        a = TAU * f / 32
        for i, (home, k) in enumerate(NOTES):
            node = "Note%d" % (i + 1)
            at = np.array((0, 3 * math.sin(a), 6)) if i == 0 else np.array((6 * math.sin(a + 2.1 * i), 13 * math.sin(a + 2.1 * i), -14 - 17 * i + 3 * math.cos(a)))
            c.at(node, f, *(at - (np.array(home) if i else 0))), c.turn(node, f, q_axis("x", 13 * math.sin(a + 1.7 * i))), c.grow(node, f, k * (1 + 0.07 * math.sin(2 * a + i)))
        for s in c.both("Waves"):
            c.big(s, f, 1.0 + 0.05 * math.sin(2 * a)), c.at(s, f, 0, 0, 12)
    c.flick("Waves", 4)
    return c


def song_goes(m):
    """The song is out: the notes are thrown up and away, the sound widens."""
    c = Clip(m, 30)
    for i, (home, k) in enumerate(NOTES):
        node = "Note%d" % (i + 1)
        a = TAU * (0.12 + i / 4)
        for f in range(0, 31, 2):
            g = f / 30
            o = D.out(g, 2.0)
            at = np.array((0, 3.0, 0)) * (1 - o) + np.array((10 * math.sin(a), 24 + 16 * math.sin(a) + 10 * o, 44 * math.cos(a))) * o
            c.at(node, f, *(at - (np.array(home) if i else 0) * (1 - 0))), c.turn(node, f, q_axis("x", 18 * math.sin(9 * g + i)))
            c.grow(node, f, max(0.03, k * (1 + 0.25 * share(0, 0.2, g)) * (1 - ease(0.55, 1, g))))
        c.show(node, 0), c.show(node, 29, False)
    for s in c.both("Waves"):
        c.big(s, 0, 1.0), c.big(s, 14, 1.75), c.big(s, 24, 1.9), c.show(s, 0), c.show(s, 20, False)
    c.flick("Waves", 4)
    return c


# ================================================================================================ arrows that fall
DROPS = [((-26, 20), 64, 10, 0.0), ((30, -8), 57, 13, 0.35), ((-7, -36), 68, 16, 0.7), ((14, 38), 60, 18, 0.15), ((-38, -12), 66, 21, 0.55)]     # where (x, z), how steep, the frame it lands, its turn
FALLS, LIES = 300, 900


def rain(kind=""):
    of = ARROWS[kind]
    m = Model("Cast_Rain" + ("_" + kind if kind else ""))
    grain = lambda p: 0.44 + 0.10 * (np.floor((p[..., 0] + p[..., 1] + 0.22 * np.sin(p[..., 2] * 0.35)) / 1.6) % 2)
    for i, ((x, z), steep, _land, turn) in enumerate(DROPS):
        n = "Drop%d" % (i + 1)
        L = "Drop1" if i else None
        m.add(n, (x, 0, z), q_mul(q_axis("x", steep), q_axis("z", 360 * turn)))      # +Z is down the way it came; its point is a hand under the ground
        m.block(n + "a", (5, 5, 44), (0, 0, -24), q_axis("z", 45), n, ramp=of["wood"], tone=grain, form=0.30, rough=0.06, edge=0.16, seed=3, glows=False, like=L and L + "a")
        m.block(n + "b", (13, 4, 9), (0, 0, -1), q_axis("z", 90), n, ramp=of["head"], tone=lambda p: 0.44 + 0.03 * np.abs(p[..., 0]), form=0.26, edge=0.30, seed=31, glows=False, like=L and L + "b")
        m.block(n + "c", (7, 4, 8), (0, 0, 7), q_axis("z", 90), n, ramp=of["head"], tone=lambda p: 0.56, form=0.26, edge=0.30, seed=32, glows=False, like=L and L + "c")
        for v in range(3):
            cut, tone = fletching(VANE, [(-20, -7, 0.44), (-7, -3, 0.78), (-3, 3, 0.44), (3, 6, 0.78), (6, 30, 0.44)], ragged=of.get("ragged", 0))
            a = math.radians(120 * v + 90)
            m.block(n + "v%d" % (v + 1), VANE, (8.6 * math.cos(a), 8.6 * math.sin(a), -34), q_axis("z", 120 * v), n, ramp=of["vanes"][v], tone=tone, form=0.10, edge=0.0, rough=0.03, seed=17 + v, cut=cut, faces=["left", "right"], glows=False, like=(L or n) + "v%d" % (v + 1) if L else None)
    for i in range(3):
        m.pair("Streak%d" % (i + 1), streak(of["air"], 58, 14), (0, 0, 0), 1.2, like="Streak1" if i else None)
    return m


def rain_falls(m):
    """Down out of the sky one after another, the last a hand after the blow; they stand and shiver, and are gone."""
    total = frames_of(FALLS + LIES)
    c = Clip(m, total)
    for i, ((x, z), steep, land, turn) in enumerate(DROPS):
        node = "Drop%d" % (i + 1)
        a = math.radians(steep)
        way = np.array((0.0, -math.sin(a), math.cos(a)))
        first = max(0, land - 13)
        for f in range(first, total + 1):
            if f > land + 12 and f < total - 9 and f != total - 10:
                continue
            back = 34.0 * max(0, land - f)
            c.at(node, f, *(-way * back))
            shiver = 5.0 * math.exp(-(f - land) / 3.2) * math.sin(2.2 * (f - land)) if f > land else 0.0
            c.by(node, f, q_mul(q_axis("x", shiver), q_axis("z", 26.0 * min(0, f - land))))
            c.grow(node, f, max(0.03, 1 - ease(total - 9, total, f)))
        c.show(node, 0, False), c.show(node, max(1, first))
        if i < 3:
            for s, side in (("Streak%d" % (i + 1), 1), ("Streak%d_o" % (i + 1), -1)):
                c.turn(s, 0, q_mul(q_axis("x", steep), m.nodes[s].rot)), c.turn(s, total, q_mul(q_axis("x", steep), m.nodes[s].rot))
                for f in range(first, land + 4):
                    at = np.array((x, 0, z)) - way * (34.0 * max(0, land - f) + 84)
                    c.at(s, f, *at), c.big(s, f, (1.5 if f < land else 1.5 - 0.35 * (f - land), 1.1, 1))
                c.show(s, 0, False), c.show(s, max(1, first + 1)), c.show(s, land + 3, False)
    for i in range(3):
        c.flick("Streak%d" % (i + 1), 3)
    return c


def a_rain(kind):
    make = lambda: rain(kind)
    make.__doc__ = "Five arrows that come down round a body and stand in the ground." if not kind else "Five of the dead archer's."
    return make


# ================================================================================================ something of the one he felled
GREY = tones(["#1a1c17", "#363b30", "#5a6350", "#838e74", "#aeb898", "#d5dcc0", "#f2f5e4"])
HIDES = tones(["#1d1226", "#3a2347", "#5f3c6d", "#865b93", "#b186b8", "#dab6da", "#f8ebf6"])


def trophies():
    """What a Trophy takes from whom it fells, by the name the rules give it: a thing in blocks that tumbles over to his hand, and goes with a glint."""
    def bent(m, sizes, ramp, tone, lean, seed=3, **k):
        """Blocks one on another, each leaning a little further: a tooth, a claw, a tusk."""
        at, q = np.array((0.0, -0.45 * sum(h for _w, h, _d in sizes), -5.0)), B.QI
        for i, (w, h, d) in enumerate(sizes):
            q = q_mul(q, q_axis("x", lean if i else 0))
            up = B.q_to_mat(q)[:3, :3] @ np.array((0.0, h / 2.0, 0.0))
            m.block("Part%d" % (i + 1), (w, h + 2, d), tuple(at + up), q, "All", ramp=ramp, tone=lambda p, i=i: tone + 0.07 * i, form=0.30, rough=0.05, edge=0.26, planes=0.05, wide=8, seed=seed + i, glows=False, **k)
            at = at + 2 * up

    def fang(m):
        bent(m, [(16, 13, 17), (14, 13, 14), (11, 13, 11), (7, 11, 7), (4, 8, 4)], BONE, 0.42, 17)
        m.block("Gum", (18, 7, 19), (0, -28, -5), B.QI, "All", ramp=CLOTH, tone=lambda p: 0.22, form=0.28, edge=0.2, seed=9, glows=False)

    def tusk(m):
        bent(m, [(17, 14, 17), (15, 14, 15), (13, 14, 13), (10, 13, 10), (6, 11, 6)], BONE, 0.38, 24, seed=5)
        for i, y in enumerate((-31, -12)):
            m.block("Ring%d" % (i + 1), (20 - 2 * i, 5, 20 - 2 * i), (0, y, -5 + 2 * i), B.QI, "All", ramp=BRONZE, tone=lambda p: 0.44, form=0.32, edge=0.3, seed=9, glows=False)

    def claw(m):
        m.block("Paw", (30, 15, 15), (0, -17, 0), q_axis("x", 10), "All", ramp=GREY, tone=lambda p: 0.36, form=0.32, rough=0.07, edge=0.2, planes=0.06, seed=3, glows=False)
        for i, x in enumerate((-11, 0, 11)):
            m.block("Claw%da" % i, (7, 17, 9), (x, -2, 3), q_mul(q_axis("z", -9 * (i - 1)), q_axis("x", 16)), "All", ramp=BONE, tone=lambda p: 0.36, form=0.30, edge=0.26, seed=5, glows=False, like="Claw0a" if i else None)
            m.block("Claw%db" % i, (4, 15, 6), (x * 1.22, 12, 10), q_mul(q_axis("z", -9 * (i - 1)), q_axis("x", 38)), "All", ramp=BONE, tone=lambda p: 0.60, form=0.28, edge=0.26, seed=6, glows=False, like="Claw0b" if i else None)

    def grip(m):
        how = dict(of="All", ramp=GREY, form=0.32, rough=0.07, edge=0.22, glows=False)
        m.block("Palm", (24, 22, 11), (0, -8, 0), B.QI, tone=lambda p: 0.44, seed=3, **how)
        m.block("Wrist", (15, 11, 10), (0, -23, 0), B.QI, tone=lambda p: 0.26, seed=4, **how)
        for i, x in enumerate((-9, -3, 3, 9)):
            m.block("Finger%da" % i, (5, 13, 7), (x, 8, 2), q_axis("x", 24), tone=lambda p: 0.46, seed=5, like="Finger0a" if i else None, **how)
            m.block("Finger%db" % i, (5, 11, 6), (x, 15, 9.5), q_axis("x", 82), tone=lambda p: 0.54, seed=6, like="Finger0b" if i else None, **how)
        m.block("Thumb", (6, 15, 7), (14, -4, 6), q_mul(q_axis("z", -28), q_axis("x", 34)), tone=lambda p: 0.46, seed=7, **how)

    def bone(m):
        for i, a in enumerate((28, -28)):
            q = q_mul(q_axis("x", a), B.QI)
            up = B.q_to_mat(q)[:3, :3] @ np.array((0.0, 1.0, 0.0))
            m.block("Shaft%d" % i, (8, 46, 8), (4 * i - 2, 0, 0), q, "All", ramp=BONE, tone=lambda p: 0.44 - 0.10 * (np.abs(p[..., 1]) < 9), form=0.30, rough=0.06, edge=0.22, seed=3, glows=False, like="Shaft0" if i else None)
            for j, s in enumerate((25, -25)):
                for k, z in enumerate((4.5, -4.5)):
                    at = up * s + B.q_to_mat(q)[:3, :3] @ np.array((0, 0, z)) + np.array((4 * i - 2, 0, 0))
                    m.block("Knob%d%d%d" % (i, j, k), (10, 9, 9), tuple(at), q_mul(q, q_axis("x", 45)), "All", ramp=BONE, tone=lambda p: 0.52, form=0.30, edge=0.22, seed=5, glows=False, like="Knob000" if (i or j or k) else None)
        m.block("Strap", (15, 12, 18), (0, 0, 0), B.QI, "All", ramp=HIDE, tone=lambda p: 0.36 + 0.16 * (np.floor(p[..., 1] / 3) % 2), form=0.3, edge=0.2, seed=7, glows=False)

    def rattle(m):
        m.block("Stick", (5, 34, 5), (0, -15, 0), q_axis("y", 45), "All", ramp=ASH, tone=lambda p: 0.38, form=0.3, edge=0.16, seed=3, glows=False)
        for i, (size, y, a) in enumerate((((22, 20, 22), 12, 10), ((17, 25, 17), 13, 50))):
            m.block("Gourd%d" % i, size, (0, y, 0), q_axis("y", a), "All", ramp=CLOTH, tone=lambda p: 0.32 + 0.38 * (np.abs(np.sin(p[..., 1] * 0.42 + 1.2 * np.abs(np.sin(p[..., 0] * 0.35 + p[..., 2] * 0.35)))) > 0.80), form=0.32, edge=0.22, seed=5 + i, glows=False)
        m.block("Cord", (9, 6, 9), (0, 0, 0), q_axis("y", 20), "All", ramp=BRONZE, tone=lambda p: 0.44, form=0.3, edge=0.24, seed=8, glows=False)
        for i in range(3):
            cut, tone = fletching((1, 11, 24), [(-40, 5, 0.44), (5, 9, 0.82), (9, 40, 0.44)])
            m.block("Feather%d" % i, (1, 11, 24), (4 * (i - 1), -10, -9 - 2 * i), q_mul(q_axis("y", 28 * (i - 1)), q_axis("x", 48)), "All", ramp=CREAM if i == 1 else CLOTH, tone=tone, form=0.10, edge=0.0, seed=31 + i, cut=cut, faces=["left", "right"], glows=False)

    def hide(m):
        for i, (y, z, a) in enumerate(((-17, 0, -22), (0, 4, 4), (16, 0, 30))):
            m.block("Fold%d" % i, (34 - 4 * i, 20, 7), (0, y, z), q_axis("x", a), "All", ramp=HIDES, tone=lambda p: 0.36, form=0.34, rough=0.08, edge=0.24, planes=0.07, wide=7, seed=3 + i, glows=False)
        for i, (x, y, z) in enumerate(((-9, -12, 6), (8, -4, 9), (-5, 7, 9), (9, 14, 6))):
            m.block("Spike%d" % i, (6, 6, 13), (x, y, z + 3), q_mul(q_axis("x", -12 + 8 * i), q_axis("z", 45)), "All", ramp=BONE, tone=lambda p: 0.44 + 0.02 * p[..., 2], form=0.28, edge=0.26, seed=9, glows=False, like="Spike0" if i else None)

    def crown(m):
        for i in range(6):
            a = 60 * i
            r = 15.0
            at = (r * math.sin(math.radians(a)), -6, r * math.cos(math.radians(a)))
            m.block("Band%d" % i, (18, 10, 5), at, q_axis("y", a), "All", ramp=BRONZE, tone=lambda p: 0.42 + 0.16 * (np.abs(p[..., 1]) > 3.4), form=0.34, edge=0.28, seed=3, glows=False, like="Band0" if i else None)
            m.block("Tooth%d" % i, (8, 21 if i % 2 == 0 else 15, 7), (at[0] * 1.10, 8 if i % 2 == 0 else 5, at[2] * 1.10), q_mul(q_axis("y", a), q_axis("x", 14)), "All", ramp=BONE, tone=lambda p: 0.44 + 0.012 * p[..., 1], form=0.30, edge=0.26, seed=5 + i % 2, glows=False, like="Tooth%d" % (i % 2) if i > 1 else None)
        m.block("Stone", (9, 9, 5), (0, -6, 18.5), q_axis("z", 45), "All", ramp=CLOTH, tone=lambda p: 0.56, form=0.3, edge=0.3, seed=9)
    return {"Grave Grip": ("Grip", grip), "Numbing Claw": ("Claw", claw), "Pack Fang": ("Fang", fang), "Wild Tusk": ("Tusk", tusk), "Bone Quiver": ("Bone", bone), "Witch's Rattle": ("Rattle", rattle),
            "Bursting Hide": ("Hide", hide), "Chief's Rage": ("Crown", crown)}


TUMBLES = 120                                                                      # as every mote's Loop (worn3.py)


def trophy(name):
    """One of them: (model, texture, clips, how many nodes)."""
    word, make = trophies()[name]
    m = Model("Mote_" + word)
    m.add("Face", (0, 0, 0), q_axis("y", 90))                                    # what flies from body to body is turned to the eye: the side it was made to be seen from looks there
    m.add("All", of="Face")
    make(m)
    m.pair("Glow", star(17, 4, D.LIGHT), (0, 0, 0), 1.5, of="Face")
    flat = q_axis("y", 74 if word in ("Grip", "Claw", "Hide") else 0)                  # its broad side to the eye
    model, atlas, n = m.finish()
    loop = Clip(m, TUMBLES, True)
    for f in range(0, TUMBLES + 1, 3):
        a = TAU * f / TUMBLES
        loop.turn("All", f, q_mul(q_axis("x", 360 * f / TUMBLES), q_mul(q_axis("y", 24 * math.sin(2 * a)), flat)))
        for s, way in (("Glow", 1), ("Glow_o", -1)):
            loop.by(s, f, q_axis("z", way * 360 * f / TUMBLES)), loop.big(s, f, 1.25 + 0.25 * math.sin(6 * a)), loop.at(s, f, 0, 0, 0)
    loop.pic("Glow", 0, 1), loop.pic("Glow", TUMBLES, 1)
    off = Clip(m, 20)
    for f in range(0, 21, 2):
        g = f / 20
        off.turn("All", f, q_mul(q_axis("x", 60 * g), flat)), off.grow("All", f, max(0.03, (1 + 0.35 * share(0, 0.25, g)) * (1 - ease(0.3, 0.8, g))))
        for s, way in (("Glow", 1), ("Glow_o", -1)):
            off.by(s, f, q_axis("z", way * 100 * g)), off.big(s, f, max(0.03, (1.3 + 0.9 * share(0, 0.4, g)) * (1 - ease(0.5, 1, g))))
    off.pic("Glow", 0, 1), off.show("All", 0), off.show("All", 17, False)
    for s in off.both("Glow"):
        off.show(s, 0), off.show(s, 19, False)
    return model, atlas, {"Loop": loop.write(), "Off": off.write()}, n


def motes():
    """The pack's files for them and their rows of rpg/motes.json (worn3.py's export takes them in with its own)."""
    out = {}
    for name in trophies():
        word = trophies()[name][0]
        model, atlas, clips, n = trophy(name)
        P.write_model("Mote_" + word, "Rpg_Mote_" + word, model, atlas, clips, "Mote_" + word, {"Min": {"X": -0.4, "Y": -0.4, "Z": -0.4}, "Max": {"X": 0.4, "Y": 0.4, "Z": 0.4}}, loops=["Loop"])
        out[word.lower()] = {"model": "Rpg_Mote_" + word, "ms": 900, "gap": 110, "arc": 1.5, "stray": 0.3, "tail": 0, "off": 333}
        print("%-7s Rpg_Mote_%s, %d nodes" % (word.lower(), word, n))
    return out


# ================================================================================================ the large things that stand beside the band
GLASS = tones(["#3a1606", "#74320a", "#b45c10", "#e58c1c", "#fbbd48", "#ffe59a", "#fffbe6"])
COMES, GOES, STANDS = 32, 20, 120                                                  # as every guest's On, Off and Loop (worn3.py)


def shield():
    """A round shield, thrown: planks bound in iron, a boss, a painted sun; it spins as it flies and the air is cut round it."""
    m = Model("Cast_Shield")
    m.add("Disc", (0, 0, 0))

    def board(p):
        far, a = np.hypot(p[..., 0], p[..., 2]), np.arctan2(p[..., 2], p[..., 0])
        ray = far < 15.5 + 5.0 * (np.cos(8 * a) > 0.2)
        return np.where(ray & (far > 8), 0.80, 0.40 + 0.08 * (np.floor(p[..., 0] / 6.0) % 2))
    for i, a in enumerate((0, 30, 60)):
        m.block("Board%d" % (i + 1), (47, 6, 27), (0, 0.02 * i, 0), q_axis("y", a * 2), "Disc", ramp=CLOTH, tone=lambda p, a=math.radians(a * 2): board(np.stack([p[..., 0] * math.cos(a) + p[..., 2] * math.sin(a), p[..., 1], -p[..., 0] * math.sin(a) + p[..., 2] * math.cos(a)], -1)), form=0.26, edge=0.0, seed=3 + i, glows=False)
    for i in range(6):
        a = 60 * i
        m.block("Rim%d" % (i + 1), (30, 9, 6), (24.5 * math.sin(math.radians(a)), 0, 24.5 * math.cos(math.radians(a))), q_axis("y", a), "Disc", ramp=IRON, tone=lambda p: 0.42 + 0.14 * (np.abs(np.abs(p[..., 0]) - 9) < 1.6), form=0.32, edge=0.30, seed=9, glows=False, like="Rim1" if i else None)
    for i, a in enumerate((0, 45)):
        m.block("Boss%d" % (i + 1), (13, 12, 13), (0, 1.5, 0), q_axis("y", a), "Disc", ramp=IRON, tone=lambda p: 0.46, form=0.34, planes=0.06, wide=7, edge=0.30, seed=13, glows=False, like="Boss1" if i else None)
    m.flat("Wind", wind_ring(), (0, 0, 0), q_axis("x", -90), 1.35, both=True)
    return m


def wind_ring(r=25, frames=3):
    """The air a spinning thing cuts: three blades of it on a ring."""
    out, w = [], 2 * r + 5
    c = w / 2
    for f in range(frames):
        d = D.Ink(w, w)
        q = (d.turn(c, c) * 3 + f / frames) % 1.0
        far = np.hypot(d.X - c, d.Y - c)
        m = (q < 0.62) & (far <= r) & (far > r - 1.2 - 3.8 * np.clip(q / 0.62, 0, 1))
        d.contour(1, 0, over=m)
        d.lay(m, 3), d.lay(m & (far > r - 1.8), 5)
        out.append(np.array(d.image([D.AIR])))
    return out


def shield_flies(m):
    c = Clip(m, 24, True, wake=-10)
    for f in range(0, 25):
        a = TAU * f / 24
        c.turn("Disc", f, q_mul(q_mul(q_axis("x", -14 + 5 * math.sin(a)), q_axis("z", 12 + 4 * math.cos(a))), q_axis("y", 720 * f / 24)))
        c.turn("Wind", f, q_mul(q_mul(q_axis("x", -14 + 5 * math.sin(a)), q_axis("z", 12 + 4 * math.cos(a))), q_axis("x", -90))), c.big("Wind", f, 1.0 + 0.05 * math.sin(3 * a))
    c.flick("Wind", 3)
    return c


def _ring(m):
    """The light round the foot of what stands there."""
    import worn4 as W4
    m.flat("Foot", W4.W.ground_ring(D.LIGHT, 24, 3.0, 8, 4), (0, 1.5, 0), q_axis("x", -90), 2.4, both=True)


def great_die():
    """A die as large as a man's chest, of amber: a body of blocks that has as many faces as a die has, its number on the one that looks at you."""
    import worn4 as W4
    m = Model("Guest_Great_Die")
    m.add("All", (0, 46, 0))
    for i, (k, q) in enumerate(((58, CORNER), (55, q_mul(q_axis("y", 45), q_axis("x", 45))), (56, q_mul(q_axis("y", 20), q_axis("x", 70))), (54, q_mul(q_axis("z", 45), q_axis("y", 25))))):
        m.block("Body%d" % (i + 1), (k, k, k), turn=q, of="All", ramp=GLASS, tone=lambda p: 0.27 + 0.12 * (np.abs(p[..., 0] + p[..., 1] + p[..., 2]) % 23 < 2.0), form=0.34, planes=0.07, wide=17, edge=0.34, seed=3 + 5 * i)
    m.flat("Face", die_face(), (0, 23, 39.5), q_axis("x", -32), 1.75, "All")
    m.flat("Number", W4.number_pics(), (0, 20, 43.5), q_axis("x", -32), 3.0, "All")
    _ring(m)
    return m


def die_face(r=25):
    """The face with the number: a triangle of pale amber with a cut edge."""
    w = 2 * r + 3
    c = w / 2
    d = D.Ink(w, w)
    u, v = d.X - c, d.Y - c
    side = lambda k: (v < k * 0.5) & (v > -k + np.abs(u) * 1.732)
    d.lay(side(r), 1), d.lay(side(r - 2.2), 3), d.lay(side(r - 4.6), 5), d.lay(side(r - 4.6) & (u - v * 0.4 < -4), 4)
    return np.array(d.image([D.LIGHT]))


def _guest(m, moves, steps=0, turns=0.0):
    """The clips of one that stands there: On (it drops in and settles), Loop or Loop1 ... (moves(clip, frame, time, step)), Off (it goes up in its own light)."""
    foot = "Foot" in m.nodes
    clips = {}
    for step in range(1, steps + 1) if steps else [0]:
        c = Clip(m, STANDS, True)
        for f in range(0, STANDS + 1, 3):
            moves(c, f, f / STANDS, step)
            if foot:
                c.by("Foot", f, q_axis("z", 26 * math.sin(TAU * f / STANDS))), c.big("Foot", f, 1.0 + 0.03 * math.sin(TAU * 2 * f / STANDS))
        clips["Loop%d" % step if steps else "Loop"] = c.write()
    c = Clip(m, COMES)
    for f in range(0, COMES + 1):
        g = f / COMES
        moves(c, f, 0.0, 1 if steps else 0, on=g)
        if foot:
            c.big("Foot", f, max(0.03, pop(share(0.35, 0.7, g), 1.35)))
    clips["On"] = c.write()
    c = Clip(m, GOES)
    for f in range(0, GOES + 1):
        g = f / GOES
        moves(c, f, 0.0, 1 if steps else 0, off=g)
        if foot:
            c.big("Foot", f, max(0.03, (1 + 0.5 * g) * (1 - ease(0.4, 1, g))))
    for n, node in m.nodes.items():                                                # and nothing of it is left
        if node.shape is not None and node.shape.kind != "none":
            if n not in c.on:
                c.show(n, 0)
            c.show(n, GOES - 1, False)
    clips["Off"] = c.write()
    return clips


def die_moves(c, f, t, step, on=None, off=None):
    if on is not None:                                                             # thrown: two turns and a hop, then it lies
        k = ease(0.0, 0.62, on)
        hop = 60 * (1 - k) + 14 * abs(math.sin(math.pi * share(0.55, 0.95, on))) * (1 - share(0.55, 1, on))
        c.at("All", f, -70 * (1 - k), hop, 0), c.turn("All", f, q_mul(q_axis("z", -720 * (1 - k)), q_axis("y", 200 * (1 - k))))
        c.grow("All", f, max(0.03, min(1.0, 0.5 + 2 * on)))
        c.pic("Number", f, int(on * 24) * 7 % 20 if on < 0.9 else 0)
        return
    if off is not None:
        c.at("All", f, 0, 22 * ease(0, 1, off), 0), c.turn("All", f, q_axis("y", 90 * ease(0, 1, off))), c.grow("All", f, max(0.03, (1 + 0.25 * share(0, 0.3, off)) * (1 - ease(0.35, 1, off))))
        return
    c.at("All", f, 0, 1.6 * math.sin(TAU * t), 0), c.turn("All", f, q_mul(q_axis("y", 5 * math.sin(TAU * t)), q_axis("z", 2 * math.sin(TAU * t + 1)))), c.pic("Number", f, step - 1)


GREATER = 1.16                                                                    # how much larger than its plan it is made
PLATES = [((-27, 112), (27, 34), 0), ((0, 116), (27, 38), 0), ((27, 112), (27, 34), 0), ((-26, 80), (26, 30), 0), ((0, 80), (27, 32), 0), ((26, 80), (26, 30), 0), ((-14, 50), (26, 28), 14), ((14, 50), (26, 28), -14), ((0, 28), (22, 22), 45)]


def great_shield():
    """A shield of light near twice a man's height: nine plates of it, in a gold rim, a sun of bronze on the middle. Struck, its plates part; at its last they hang in the air."""
    m = Model("Guest_Great_Shield")
    light = tones(["#5a3208", "#a8691a", "#e0a636", "#f8d06a", "#ffe9a6", "#fff8dc", "#ffffff"])
    for i, ((x, y), (w, h), a) in enumerate(PLATES):
        dark = i in (1, 3, 5, 8)
        m.block("Plate%d" % (i + 1), (GREATER * w - 1, GREATER * h - 1, 9), (GREATER * x, GREATER * y, 0 if i in (1, 4) else -2.5), q_mul(q_axis("y", (x > 8) * 16 - (x < -8) * 16), q_axis("z", a)), ramp=light,
                tone=lambda p, dark=dark: (0.31 if dark else 0.36) + 0.08 * np.sin(0.16 * (p[..., 0] + 1.6 * p[..., 1])), form=0.20, planes=0.09, wide=12, edge=0.34, seed=3 + i)
    rim = [((-42, 112), 40, 0), ((42, 112), 40, 0), ((-40, 78), 32, -5), ((40, 78), 32, 5), ((-27, 45), 40, -30), ((27, 45), 40, 30), ((-21, 133), 42, 97), ((21, 133), 42, 83)]
    for i, ((x, y), h, a) in enumerate(rim):
        m.block("Rim%d" % (i + 1), (10, GREATER * h + 2, 15), (GREATER * x, GREATER * y, 0), q_axis("z", -a), ramp=BRONZE, tone=lambda p: 0.26 + 0.14 * (np.floor(p[..., 1] / 8) % 2), form=0.26, edge=0.36, seed=21 + i)
    sun = GREATER * 92
    for i, a in enumerate((0, 45)):
        m.block("Sun%d" % (i + 1), (27, 27, 13 - 2 * i), (0, sun, 8), q_axis("z", a), ramp=BRONZE, tone=lambda p: 0.10 + 0.62 * (np.hypot(p[..., 0], p[..., 1]) < 8.5), form=0.14, planes=0.03, wide=9, edge=0.30, seed=31)
    for i in range(8):
        a = 22.5 + 45 * i
        far = 31 if i % 2 else 34
        m.block("Ray%d" % (i + 1), (7, 20 if i % 2 else 26, 8), (-far * math.sin(math.radians(a)), sun + far * math.cos(math.radians(a)), 6), q_axis("z", a), ramp=BRONZE, tone=lambda p: 0.13 + 0.006 * p[..., 1], form=0.12, edge=0.26, seed=35, like="Ray%d" % (1 + i % 2) if i > 1 else None)
    _ring(m)
    return m


def shield_moves(c, f, t, step, on=None, off=None):
    hurt = 0.0 if on is not None or off is not None else {1: 1.0, 2: 0.45, 3: 0.0}[step]              # by how many blows it can still take
    bits = ["Plate%d" % (i + 1) for i in range(9)] + ["Rim%d" % (i + 1) for i in range(8)] + ["Sun1", "Sun2"] + ["Ray%d" % (i + 1) for i in range(8)]
    for i, n in enumerate(bits):
        at = np.array(c.m.nodes[n].pivot)
        way = np.array((at[0], at[1] - 95, 0)) / 60.0
        gone = hurt >= 1.0 and (n.startswith("Plate") and i % 3 == 1 or n.startswith(("Rim", "Ray")) and i % 2 == 0)
        loose = hurt * np.array((way[0] * 15 + 4 * math.sin(3.1 * i), way[1] * 11 + 3 * math.cos(2.3 * i), 5 * math.sin(1.7 * i)))
        drift = (0.6 + 2.4 * hurt) * math.sin(TAU * t + 0.9 * i * hurt)
        tilt = hurt * 13 * math.sin(2.1 * i + 0.4) + hurt * 3 * math.sin(TAU * t + i)
        k = 0.03 if gone else 1.0
        rise = 0.0
        if on is not None:                                                         # it comes up out of the ground plate by plate, the lowest first
            g = share(0.05 + 0.45 * at[1] / 165, 0.45 + 0.45 * at[1] / 165, on)
            rise, k = -58 * (1 - D.out(g, 2)), max(0.03, pop(g, 1.15))
        if off is not None:
            g = ease(0, 1, off)
            loose = np.array((way[0] * 46 * g, way[1] * 34 * g + 12 * g, 14 * g * math.sin(1.7 * i)))
            tilt, k = 80 * g * math.sin(2.1 * i), max(0.03, 1 - ease(0.35, 1, off))
        c.at(n, f, loose[0], loose[1] + drift + rise, loose[2]), c.by(n, f, q_axis("z", tilt)), c.big(n, f, k)


def banner():
    """The band's banner: a pole of ash driven in, bound with bronze, a sun on its top, a red cloth with gold at its hem and a sun on it, that goes in the wind."""
    m = Model("Guest_Banner")
    m.add("Pole", (-14, 0, 0))
    grain = lambda p: 0.27 + 0.10 * (np.floor((p[..., 0] + p[..., 2] + 0.3 * np.sin(p[..., 1] * 0.2)) / 2.0) % 2)
    for i, y in enumerate((26, 78, 128)):
        m.block("Wood%d" % (i + 1), (8, 53, 8), (0, y, 0), q_axis("y", 12), "Pole", ramp=ASH, tone=grain, form=0.32, rough=0.06, edge=0.18, seed=3 + i, glows=False)
        m.block("Hoop%d" % (i + 1), (11, 6, 11), (0, (4, 53, 104)[i], 0), q_axis("y", 12), "Pole", ramp=BRONZE, tone=lambda p: 0.27, form=0.34, edge=0.30, seed=8, glows=False, like="Hoop1" if i else None)
    m.block("Yard", (74, 6, 6), (29, 142, 0), B.QI, "Pole", ramp=ASH, tone=lambda p: 0.29 + 0.08 * (np.floor(p[..., 1] / 2) % 2), form=0.32, edge=0.18, seed=9, glows=False)
    m.block("Knob", (9, 10, 10), (68, 142, 0), q_axis("x", 45), "Pole", ramp=BRONZE, tone=lambda p: 0.32, form=0.34, edge=0.30, seed=10, glows=False)
    for i, a in enumerate((0, 45)):
        m.block("Sun%d" % (i + 1), (18, 18, 7), (0, 164, 0), q_axis("z", a), "Pole", ramp=BRASS, tone=lambda p: 0.28, form=0.34, planes=0.06, wide=8, edge=0.34, seed=11, like="Sun1" if i else None)
    for i in range(6):                                                             # the cloth, in six strips that hang from the yard
        x0 = 10.0 * i - 25.0

        def paint(p, x0=x0):
            x, y = p[..., 0] + x0, p[..., 1]
            far, a = np.hypot(x, y - 4), np.arctan2(y - 4, x)
            t = 0.33 + 0.05 * np.sin(0.5 * x) + 0.004 * y
            return np.where((far < 11) | ((far < 20) & (np.cos(8 * a) > 0.35) & (far > 13)), 0.80, t)

        def hem(p, x0=x0):                                                          # two points at its foot
            x = p[..., 0] + x0
            return p[..., 1] < -44 + 0.0 * x + 15 - np.abs(np.abs(x) - 15) * 1.05
        m.add("Strip%d" % (i + 1), (10.0 * i + 4.0, 139, 0), of="Pole")
        m.block("Cloth%d" % (i + 1), (10.3, 88, 3), (0, -44, 0), B.QI, "Strip%d" % (i + 1), ramp=CLOTH, tone=paint, form=0.16, rough=0.04, edge=0.0, seed=21, cut=hem, glows=False)
        m.block("Hem%d" % (i + 1), (10.3, 7, 4.4), (0, -5, 0), B.QI, "Strip%d" % (i + 1), ramp=BRONZE, tone=lambda p: 0.30 + 0.20 * (np.floor(p[..., 0] / 3) % 2), form=0.26, edge=0.2, seed=27, glows=False, like="Hem1" if i else None)
    m.flat("Dust", dust_ring(18, 5), (-14, 1.2, 0), q_axis("x", -90), 1.4, glows=False)
    return m


def banner_moves(c, f, t, step, on=None, off=None):
    lift = 0.0
    if on is not None:                                                             # driven in, and it shivers
        g = share(0, 0.42, on)
        lift = 110 * (1 - g ** 2)
        c.turn("Pole", f, q_axis("z", 5 * math.exp(-6 * max(0, on - 0.42)) * math.sin(40 * (on - 0.42)) if on > 0.42 else 0))
        c.at("Pole", f, 0, lift, 0)
        for k in range(5):
            c.pic("Dust", int(COMES * (0.42 + 0.11 * k)), k)
        c.show("Dust", 0, False), c.show("Dust", int(COMES * 0.42)), c.show("Dust", COMES, False), c.big("Dust", f, 0.7 + 0.8 * share(0.42, 1, on))
    elif off is not None:
        c.at("Pole", f, 0, -30 * ease(0, 1, off), 0), c.turn("Pole", f, q_axis("z", -14 * ease(0, 1, off))), c.show("Dust", 0, False)
        for n in c.m.nodes:
            if c.m.nodes[n].shape is not None and n != "Dust":
                c.big(n, f, max(0.03, 1 - ease(0.45, 1, off)))
    else:
        c.at("Pole", f, 0, 0, 0), c.turn("Pole", f, q_axis("z", 0.8 * math.sin(TAU * t))), c.show("Dust", 0, False)
    for i in range(6):
        a = TAU * (3 * t - 0.17 * i) if on is None and off is None else 9 * (on or off or 0) - i
        blown = 0.35 + 0.13 * i
        c.at("Strip%d" % (i + 1), f, 0, 0, 5.5 * blown * math.sin(a)), c.turn("Strip%d" % (i + 1), f, q_mul(q_axis("y", -20 * blown * math.cos(a)), q_axis("x", 7 * blown * math.sin(a - 0.8))))


def standing_arrows():
    """The arrows of a rain that goes on: two more for each turn, up to twelve, each as it fell."""
    m = Model("Guest_Standing_Arrows")
    of = ARROWS[""]
    grain = lambda p: 0.44 + 0.10 * (np.floor((p[..., 0] + p[..., 1] + 0.22 * np.sin(p[..., 2] * 0.35)) / 1.6) % 2)
    for i in range(12):
        x, z = 78 * D.rnd(i, 201, -1, 1), 104 * (2 * ((i * 0.618) % 1.0) - 1)
        n, L = "Arrow%d" % (i + 1), "Arrow1" if i else None
        m.add(n, (x, 0, z), q_mul(q_mul(q_axis("y", 70 + 40 * D.rnd(i, 202, -1, 1)), q_axis("x", D.rnd(i, 203, 56, 78))), q_axis("z", 90 * i)))
        m.block(n + "a", (6, 6, 66), (0, 0, -30), q_axis("z", 45), n, ramp=of["wood"], tone=grain, form=0.30, rough=0.06, edge=0.16, seed=3, glows=False, like=L and L + "a")
        for v in range(3):
            cut, tone = fletching((1, 16, 28), [(-20, -9, 0.44), (-9, -4, 0.78), (-4, 3, 0.44), (3, 7, 0.78), (7, 30, 0.44)])
            a = math.radians(120 * v + 90)
            m.block(n + "v%d" % (v + 1), (1, 16, 28), (10.4 * math.cos(a), 10.4 * math.sin(a), -47), q_axis("z", 120 * v), n, ramp=of["vanes"][v], tone=tone, form=0.10, edge=0.0, rough=0.03, seed=17 + v, cut=cut, faces=["left", "right"], glows=False, like=L and L + "v%d" % (v + 1))
    return m


def arrows_moves(c, f, t, step, on=None, off=None):
    for i in range(12):
        n = "Arrow%d" % (i + 1)
        there = i < 2 * max(1, step)
        way = B.q_to_mat(c.m.nodes[n].rot)[:3, :3] @ np.array((0.0, 0.0, 1.0))
        if on is not None:
            g = share(0.0 + 0.3 * i, 0.4 + 0.3 * i, on)
            c.at(n, f, *(-way * 260 * (1 - g))), c.by(n, f, q_axis("x", 6 * math.exp(-9 * max(0, on - 0.4 - 0.3 * i)) * math.sin(50 * on) if g >= 1 else 0)), c.show(n, 0, False), c.show(n, max(1, int(0.3 * i * COMES)) , there)
            continue
        if off is not None:
            c.at(n, f, 0, -70 * ease(0.1, 1, off), 0)
            c.show(n, 0, i < 12), c.show(n, GOES - 1, False)
            continue
        c.at(n, f, 0, 0, 0), c.by(n, f, q_axis("x", 0.6 * math.sin(TAU * t + i))), c.show(n, 0, there)


GREAT = {"great die": (great_die, die_moves, 20), "great shield": (great_shield, shield_moves, 3), "banner": (banner, banner_moves, 0), "standing arrows": (standing_arrows, arrows_moves, 6)}


def great(word):
    if word not in _BUILT:
        make, moves, steps = GREAT[word]
        m = make()
        model, atlas, n = m.finish()
        _BUILT[word] = (model, atlas, _guest(m, moves, steps), n, m)
    return _BUILT[word]


# ------------------------------------------------------------------------------------------------ all of them
# word -> who builds it; how it gathers, for so many ms; how it flies; how it is let go of in the hand
THINGS = {
    "fire": (fire, fire_gathers, fire_flies, fire_goes),
    "ice": (ice, ice_gathers, ice_flies, ice_goes),
    "light": (light, light_gathers, light_flies, light_goes),
    "storm": (storm, storm_gathers, storm_flies, storm_goes),
    "arcane": (arcane, arcane_gathers, None, arcane_goes),
    "earth": (earth, earth_gathers, None, earth_goes),
    "stone": (stone, stone_gathers, stone_flies, None),
    "mend": (mend, mend_gathers, mend_flies, mend_goes),
    "dusk": (dusk, mend_gathers, mend_flies, mend_goes),
    "song": (song, song_gathers, song_flies, song_goes),
    "void": (void, void_gathers, void_flies, void_goes),
    "spores": (spores, spores_gathers, None, spores_goes),
    "web": (web, web_gathers, web_flies, None),
    "steel": (steel, steel_gathers, None, None),
    "dig": (dig, dig_gathers, None, dig_goes),
    "shield": (shield, None, shield_flies, None),
    "spear": (spear, spear_gathers, spear_flies, None),
    "bomb": (bomb, bomb_gathers, bomb_flies, None),
    "rain": (a_rain(""), None, None, None),
    "rain-bone": (a_rain("Bone"), None, None, None),
    **{"arrow" + ("-" + k.lower() if k else ""): an_arrow(k) for k in ARROWS},
}
STAYS = ("light",) + tuple("arrow" + ("-" + k.lower() if k else "") for k in ARROWS if k not in ("Long", "Arcane"))      # what may gather for a move of which nothing flies at one mark
_BUILT = {}


def built(word):
    """(the model's nodes, its texture, its clips, how many nodes)"""
    if word not in _BUILT:
        make, gathers, flies, goes = THINGS[word]
        m = make()
        model, atlas, n = m.finish()
        clips = {}
        if gathers:
            for ms in GROWS:
                clips["G%d" % ms] = gathers(m, ms).write()
                if word in STAYS:                                              # what does not fly has another end: S300 ...
                    clips["S%d" % ms] = gathers(m, ms, stays=True).write()
        if flies:
            clips["Fly"] = flies(m).write()
        if goes:
            clips["Go"] = goes(m).write()
        if word.startswith("rain"):
            clips["Fall"] = rain_falls(m).write()
        _BUILT[word] = (model, atlas, clips, n, m)
    return _BUILT[word]


# ------------------------------------------------------------------------------------------------ what is left in the air
def puff_fire(n=24):
    """A lick of fire let go of: a tongue that leans, tears open from below, and goes to red crumbs."""
    out = []
    for f in range(6):
        d = D.Ink(n, n)
        c = n / 2
        t = f / 5.0
        v = (n - 1 - d.Y) / (n - 4)                                             # 0 at its foot
        if f < 5:
            high, wide = (0.72, 0.90, 1.0, 0.98, 0.90)[f], (6.0, 7.4, 7.6, 6.2, 4.4)[f]
            q = v / high
            mid = c + 2.6 * np.sin(2.6 * q + 1.4 * f) * np.clip(q, 0, 1)
            half = wide * np.clip(np.where(q < 0.36, (np.clip(q, 0, 1) / 0.36) ** 0.6, 1 - (np.clip(q - 0.36, 0, 1) / 0.64) ** 1.4), 0, 1) + 0.7 * np.sin(9 * q + 2 * f) * (q > 0.3)
            m = (np.abs(d.X - mid) < half) & (q > 0) & (q < 1)
            hot = (np.abs(d.X - mid) < half * 0.60) & (q > 0.08) & (q < 0.62)
            if f > 1:                                                           # it hollows, from its foot up
                hole = np.hypot((d.X - mid) / max(1.0, wide * (0.30, 0.52, 0.78)[f - 2]), (q - 0.16) / (0.16, 0.34, 0.58)[f - 2]) < 1
                m, hot = m & ~hole, hot & ~hole
            d.contour(0, 0, over=m)
            d.lay(m, (2, 2, 2, 1, 1)[f])
            d.lay(hot, (3, 3, 2, 2, 1)[f])
            if f == 0:
                d.lay(hot & (np.abs(d.X - mid) < half * 0.3) & (q < 0.42), 4)
        else:
            for i in range(5):
                d.dot(c + rnd(i, 21, -6, 6), n * (0.25 + 0.5 * rnd(i, 22)), 2, 1)
        for i in range(3):                                                      # and sparks beside it
            if f < 5:
                k = (f + 1) / 5
                d.dot(c + (i - 1) * 7.5 + rnd(i, 23, -1.5, 1.5), n * (0.62 - 0.45 * k + 0.12 * i), 2 if f < 3 else 1, 3 if f < 3 else 2)
        out.append(np.array(d.image([D.HOT])))
    return out


def puff_ice(n=20):
    """A crystal of rime let go of: six points, then its pieces."""
    out = []
    for f in range(5):
        d = D.Ink(n, n)
        c = n / 2
        if f < 3:
            r = (6.0, 7.6, 7.0)[f]
            m = np.zeros((n, n), bool)
            for k in range(3):
                a = math.pi * k / 3 + 0.26 + 0.12 * f
                m |= d.spindle(c, c, a, r, (2.0, 1.6, 1.2)[f], 1.0)
            if f == 2:
                m &= ~d.disc(c, c, 2.6)
            d.contour(1, 0, over=m)
            d.lay(m, (5, 4, 3)[f])
            if f < 2:
                d.lay(d.disc(c, c, 1.8), 6)
        else:
            for i in range(4):
                a, far = TAU * (i / 4 + 0.13), (6.2, 7.4)[f - 3]
                x, y = c + far * math.cos(a), c + far * math.sin(a)
                m = d.poly([(x - 1.6, y), (x, y - 2.2), (x + 1.6, y), (x, y + 2.2)]) if f == 3 else d.disc(x, y, 0.9)
                d.lay(m, (3, 2)[f - 3])
        out.append(np.array(d.image([ICE_HEX])))
    return out


def puff_light(n=20):
    """A glint let go of: four points, thrown out and drawn in, and at last a mote."""
    out = []
    for f in range(5):
        d = D.Ink(n, n)
        c = n / 2
        if f < 4:
            r, wide = (8.0, 9.0, 7.0, 4.2)[f], (3.0, 2.3, 1.7, 1.3)[f]
            m = d.spindle(c, c, 0, r * 0.72, wide, 1.1) | d.spindle(c, c, math.pi / 2, r, wide, 1.1) | d.disc(c, c, wide * 0.9)
            d.contour(1, 0, over=m)
            d.lay(m, (5, 4, 3, 3)[f])
            if f < 3:
                d.lay(d.spindle(c, c, 0, r * 0.42, wide * 0.5) | d.spindle(c, c, math.pi / 2, r * 0.62, wide * 0.5), (6, 6, 5)[f])
        else:
            d.dot(c, c, 2, 3)
        out.append(np.array(d.image([D.LIGHT])))
    return out


def _spawner(book, scale, life, rate, speed=(0.05, 0.4), pitch=(-40, 60), lift=0.0, emit=0.12, frames=5, size=20):
    """An endless spawner of a flipbook that stays where it was let go; it ends with the body it hangs on (hawk5.embers)."""
    import way_fx as W
    e = (0.0, emit)
    d = W.spawner(book, W.frame([scale], 1.0, "#ffffff"), {}, life, rate=rate, speed=speed, pitch=pitch, emit={"X": e, "Y": e, "Z": e}, mode="BlendLinear", soft=False, lift=lift or None)
    del d["LifeSpan"]
    d["TrailSpawnerPositionMultiplier"] = d["TrailSpawnerRotationMultiplier"] = 1.0
    d["LinearFiltering"] = False
    part = d["Particle"]
    part["UVOption"] = "RandomFlipU"
    part["FrameSize"] = {"Width": size, "Height": size}
    part["InitialAnimationFrame"]["FrameIndex"] = {"Min": 0, "Max": 0}
    for i in range(frames):
        key = {"FrameIndex": {"Min": i, "Max": i}}
        if i == 0:
            key.update({"Opacity": 1.0, "Color": "#ffffff", "Scale": {"X": {"Min": 1.0, "Max": 1.0}}})
        part["Animation"][str(int(round(100 * i / frames)))] = key
    return d


def _crumbs(tones_, life, rate, scale=(0.07, 0.14), speed=(0.1, 0.55), pitch=(-60, 40), lift=-1.5, emit=0.14):
    """Crumbs of one colour that cools as they sink or rise (hawk5.embers): the small ones, there from the first moment."""
    import way_fx as W
    F_ = W.frame
    n = len(tones_) - 1
    keys = {int(round(100 * i / n)): F_([(0.75, 1.0, 0.85, 0.6, 0.3)[min(4, round(4 * i / n))]], (0.0, 1.0, 1.0, 0.9, 0.0)[min(4, round(4 * i / n))], c) for i, c in enumerate(tones_)}
    d = W.spawner("Rpg_Ember", F_([scale], 1.0, tones_[1]), keys, life, rate=rate, speed=speed, pitch=pitch, emit={k: (0, emit) for k in "XYZ"}, mode="BlendLinear", soft=False, lift=lift)
    del d["LifeSpan"]
    d["TrailSpawnerPositionMultiplier"] = d["TrailSpawnerRotationMultiplier"] = 1.0
    return d


# system -> its spawner; a book of drawings of its own (its name, who draws it) or crumbs of the hawk's
WAKES = {
    "Rpg_Cast_Embers": (lambda: _crumbs(["#fff2b8", "#ffd060", "#ff7a20", "#c8300c", "#7a1206"], (0.22, 0.45), 14), None),
    "Rpg_Cast_Licks": (lambda: _spawner("Rpg_Puff_Fire", (0.40, 0.85), (0.16, 0.30), 27, lift=0.9, frames=6, size=24, emit=0.22), ("Rpg_Puff_Fire", puff_fire)),
    "Rpg_Cast_Frost": (lambda: _crumbs(["#ffffff", "#c6efff", "#74cffc", "#38a2f0", "#2468cc"], (0.22, 0.5), 12, lift=-0.7), None),
    "Rpg_Cast_Rime": (lambda: _spawner("Rpg_Puff_Ice", (0.45, 0.90), (0.18, 0.32), 25, lift=-0.5, emit=0.22), ("Rpg_Puff_Ice", puff_ice)),
    "Rpg_Cast_Motes": (lambda: _crumbs(["#fffadf", "#ffeea0", "#ffd95c", "#eaaf2c", "#b67a16"], (0.25, 0.55), 12, lift=0.7, pitch=(20, 90)), None),
    "Rpg_Cast_Plates": (lambda: _spawner("Rpg_Puff_Light", (0.45, 0.90), (0.18, 0.32), 23, lift=0.5, emit=0.18), ("Rpg_Puff_Light", puff_light)),
}


def export_wakes(used):
    """The systems that hang on the models, and their books."""
    import way_fx as W
    where = os.path.join(P.REPO, "assets", "Server", "Particles", "FragmentRPG", "Forms")
    pics = os.path.join(P.REPO, "assets", "Common", "Particles", "FragmentRPG")
    os.makedirs(where, exist_ok=True)
    for name in used:
        make, book = WAKES[name]
        y = dict(W.system([(name, 0.0, 0)], 0.0, 2.0), CullDistance=60, IsImportant=False)
        for at, what in ((name + ".particlespawner", make()), (name + ".particlesystem", y)):
            with open(os.path.join(where, at), "w") as f:
                json.dump(what, f, indent=2)
                f.write("\n")
        if book:
            frames = book[1]()
            h, w = frames[0].shape[:2]
            cols = 4
            sheet_ = np.zeros((h * -(-len(frames) // cols), w * cols, 4), np.uint8)
            for i, fr in enumerate(frames):
                sheet_[(i // cols) * h:(i // cols + 1) * h, (i % cols) * w:(i % cols + 1) * w] = fr
            sheet_ = np.pad(sheet_, ((0, -sheet_.shape[0] % 32), (0, -sheet_.shape[1] % 32), (0, 0)))
            Image.fromarray(sheet_, "RGBA").save(os.path.join(pics, book[0] + ".png"))


# word -> what else the pack is told of it: where it gathers (stage/Casts.hand), how large it is there, its lamp, what it leaves in the air behind it
TOLD = {
    "fire": dict(lamp=("#c52", 3), leaves=(("Rpg_Cast_Embers", "Heart"), ("Rpg_Cast_Licks", "Wake"))),
    "ice": dict(lamp=("#149", 2), leaves=(("Rpg_Cast_Frost", "Big"), ("Rpg_Cast_Rime", "Wake"))),
    "storm": dict(lamp=("#166", 2)),
    "arcane": dict(lamp=("#518", 2)),
    "earth": dict(at="feet"),
    "stone": dict(size=1.6),
    "mend": dict(lamp=("#163", 2)),
    "void": dict(lamp=("#408", 2)),
    "spores": dict(at="feet"),
    "web": dict(),
    "steel": dict(at="blade"),
    "dusk": dict(lamp=("#415", 2)),
    "song": dict(lamp=("#a72", 2)),
    "rain": dict(at="feet"),
    "rain-bone": dict(at="feet"),
    "spear": dict(at="bow"),
    "shield": dict(),
    "bomb": dict(size=1.35, lamp=("#c62", 2), leaves=(("Rpg_Cast_Embers", "Neck"),)),
    "arrow": dict(at="bow"),
    "arrow-bone": dict(at="bow"),
    "arrow-long": dict(at="bow"),
    "arrow-earth": dict(at="bow"),
    "arrow-fire": dict(at="bow", lamp=("#a42", 2), leaves=(("Rpg_Cast_Embers", "HeadB"),)),
    "arrow-ice": dict(at="bow", lamp=("#138", 1), leaves=(("Rpg_Cast_Frost", "HeadB"),)),
    "arrow-storm": dict(at="bow", lamp=("#155", 2)),
    "arrow-light": dict(at="bow", lamp=("#db6", 6), leaves=(("Rpg_Cast_Motes", "HeadB"),)),
    "arrow-arcane": dict(at="bow", lamp=("#417", 1)),
    "arrow-void": dict(at="bow", lamp=("#306", 1)),
    "dig": dict(at="feet"),
    "light": dict(size=1.2, lamp=("#a82", 3), leaves=(("Rpg_Cast_Motes", "Gem"), ("Rpg_Cast_Plates", "Wake"))),
}


def export():
    """Every model with its clips, its lamp and what it leaves in the air; rpg/casts.json."""
    data = {}
    for word in THINGS:
        model, atlas, clips, n, m = built(word)
        told = TOLD.get(word, {})
        pid = "Rpg_" + m.name
        P.write_model(m.name, pid, model, atlas, clips, m.name, {"Min": {"X": -0.8, "Y": -0.8, "Z": -0.8}, "Max": {"X": 0.8, "Y": 0.8, "Z": 0.8}}, loops=("Fly",))
        path = os.path.join(P.REPO, "assets", "Server", "Models", pid + ".json")
        asset = json.load(open(path))
        if "lamp" in told:
            asset["Light"] = {"Color": told["lamp"][0], "Radius": told["lamp"][1]}
        if "leaves" in told:
            asset["Particles"] = [{"SystemId": a, "TargetNodeName": node} for a, node in told["leaves"]]
            assert all(node in m.nodes for _a, node in told["leaves"]), word
        with open(path, "w") as f:
            json.dump(asset, f, indent=2)
            f.write("\n")
        o = {"what": " ".join(THINGS[word][0].__doc__.split()), "size": told.get("size", 1), "at": told.get("at", "hand")}
        if "G300" in clips:
            o["grows"] = list(GROWS)
        if word in STAYS:
            o["stays"] = True
        if "Fly" in clips:
            o["flies"] = True
        if "Fall" in clips:
            o["falls"], o["lies"] = FALLS, LIES
        if "Go" in clips:
            o["goes"] = int(round(clips["Go"]["duration"] * 1000 / 60))
        data[pid] = o
        print("%-7s %s, %d nodes, texture %s, %d KB of clips" % (word, pid, n, atlas.shape[1::-1], sum(len(json.dumps(c)) for c in clips.values()) // 1024))
    for word, (wide, high) in {"banner": (1.4, 3.0), "great die": (1.6, 2.2), "great shield": (1.8, 3.2), "standing arrows": (2.4, 2.0)}.items():
        model, atlas, clips, n, m = great(word)
        P.write_model(m.name, "Rpg_" + m.name, model, atlas, clips, m.name, {"Min": {"X": -wide, "Y": -0.5, "Z": -wide}, "Max": {"X": wide, "Y": high, "Z": wide}}, loops=[k for k in clips if k.startswith("Loop")])
        print("%-7s Rpg_%s, %d nodes, texture %s" % (word, m.name, n, atlas.shape[1::-1]))
    for part in ("", "_Vanes", "_Head"):
        model, atlas, clips, n, m = shaft_piece(part)
        P.write_model(m.name, "Rpg_" + m.name, model, atlas, clips, m.name, {"Min": {"X": -0.5, "Y": -0.5, "Z": -0.5}, "Max": {"X": 0.5, "Y": 0.5, "Z": 0.5}}, loops=["Loop"])
        print("%-7s Rpg_%s, %d nodes, texture %s" % ("shaft", m.name, n, atlas.shape[1::-1]))
    export_wakes(sorted({a for t in TOLD.values() for a, _n in t.get("leaves", ())}))
    out = {"about": "What is gathered in a hand and what flies from it (stage/Casts.java, world/FormCue.java). Written by design/render/casts6.py; never by hand. By model asset: size; at: where it gathers (hand, blade, bow, feet, "
                    "over); grows: the wind-ups it has a clip for, ms (G300 ..., and S300 ... for a move of which nothing flies, where stays is true); flies: it has a clip Fly and is itself what flies; goes: how long it goes "
                    "out in the hand (its clip Go), ms. Which move takes which is look.json's (effects.gather, flight, casts).",
           "casts": data}
    with open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "casts.json"), "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")


# ------------------------------------------------------------------------------------------------ the look, before the game
_FLOORS, _FIGURES = {}, {}


def theatre(kind="meadow"):
    import reel6 as R
    if kind not in _FLOORS:
        _FLOORS[kind] = R.Theatre(kind)
    return _FLOORS[kind]


HAND = (0.62, 1.22, 0.10)                                                       # ahead, up, to the eye's side: where a person's hands hold it (casts.json)


def held(word, foe=False):
    """Where one is held on a person, blocks: ahead, up, to the eye's side (stage/Casts.hand)."""
    at = TOLD.get(word, {}).get("at", "hand")
    return {"feet": (0.0, 0.02, 0.0), "over": (0.1, 2.24, 0.1), "blade": (-0.30, 1.93, 0.20), "bow": (0.68, 1.32, 0.10)}.get(at, HAND)


def look(word, clip, frame, size=(300, 240), block=90.0, ground="meadow", foe=False, who="Mage", at=None, aim=0.0, ssaa=2, bloom=None, hour=12, extra=(), high=1.0, show_body=True):
    """A moment of one, as large as a fight shows it (a block so many pixels wide), in the hand of a stand-in, or flying (clip Fly)."""
    import reel6 as R
    model, atlas, clips, _n, _m = built(word)
    s = F.Scene()
    th = theatre(ground)
    side = -1 if foe else 1
    seat = 4.3 if foe else -3.6
    th.ground.put(s, [], (int(seat) - 5, int(seat) + 5, -5, 5))
    if show_body:
        th.body(s, {"name": who, "foe": foe, "box": (0.23, 0.2, 0.39, 1.89), "at": (seat, 0.0, 0.0), "turns": 0, "down": False, "clip": "cast", "since": 900}, 0)
    mdl = F.Model(model, atlas, clips)
    hand = held(word)
    where = at or (seat + side * hand[0], hand[1], hand[2])
    s.add(mdl, mdl.pose(clip, frame * 1000 / 60.0, loops=clip == "Fly"), F.turned(90 * side + aim), 1.0, where)
    eye = (-1.2, 7.62, 10.15)
    lk = (seat + side * (HAND[0] - 0.15), high, where[2])
    far = math.dist(eye, lk)
    fov = 2 * math.degrees(math.atan(size[1] / block / 2 / far))
    return Image.fromarray(s.picture(eye, lk, fov, size, ssaa, F.light(hour)))


def puffs(path, k=8):
    """What is left in the air, drawing by drawing, on two grounds."""
    books = [b for _m, b in WAKES.values() if b]
    rows = [[Image.fromarray(f, "RGBA") for f in b[1]()] for b in books]
    w = max(sum(f.width * k + 8 for f in r) for r in rows)
    board = Image.new("RGB", (2 * w, sum(r[0].height * k + 8 for r in rows)), (96, 150, 60))
    board.paste((236, 240, 246), (w, 0, 2 * w, board.height))
    y = 0
    for r in rows:
        for half in (0, w):
            x = half
            for f in r:
                g = f.resize((f.width * k, f.height * k), Image.NEAREST)
                board.paste(g, (x, y), g)
                x += g.width + 8
        y += r[0].height * k + 8
    board.save(path)
    print(path, board.size)


def close(path, words, moments=(("G400", 8), ("G400", 16), ("G400", 23), ("Fly", 6)), foe=False, cell=(440, 400), block=230.0):
    """Close to: what the paint is worth."""
    board = Image.new("RGB", (cell[0] * len(moments), cell[1] * len(words)), (16, 18, 24))
    for r, w in enumerate(words):
        for i, (c, f) in enumerate(moments):
            if c in built(w)[2]:
                board.paste(look(w, c, f, cell, block, foe=foe, show_body=False, high=HAND[1]), (i * cell[0], r * cell[1]))
        P.label(board, (6, r * cell[1] + 4), w)
    board.save(path)
    print(path, board.size)


def sheet(path, words=None, foe=False, cell=(300, 240)):
    """Each in its moments: gathering for 0.4 s, whole, let go of; flying."""
    words = words or list(THINGS)
    shown = [("G400", f) for f in (3, 8, 13, 18, 23)] + [("G800", 30)] + [("Fly", 3), ("Fly", 14)] + [("Fall", f) for f in (6, 10, 14, 18, 22, 40)] + [("Go", 3), ("Go", 8), ("Go", 14)]
    board = Image.new("RGB", (cell[0] * 6, cell[1] * 2 * len(words)), (16, 18, 24))
    for r, w in enumerate(words):
        model, atlas, clips, n, _m = built(w)
        print("%-7s %d nodes, texture %s, clips %s KB" % (w, n, atlas.shape[1::-1], {k: len(json.dumps(v, separators=(",", ":"))) // 1024 for k, v in clips.items()}))
        for i, (c, f) in enumerate(x for x in shown if x[0] in clips):
            x, y = (i % 6) * cell[0], (2 * r + i // 6) * cell[1]
            board.paste(look(w, c, f, cell, foe=foe, show_body=c != "Fly"), (x, y))
            P.label(board, (x + 6, y + 4), "%s %s %.2f s" % (w, c, f / 60.0))
    board.save(path)
    print(path, board.size)


def grounds(path, words=None, cell=(190, 150), block=80.0):
    """Each on a meadow, on earth, on sand and on snow, whole in the hand and on its way, as large as a fight shows it, and at half that."""
    words = words or [w for w in THINGS if not w.startswith("arrow-") and w not in ("rain-bone",)]
    where = ("meadow", "earth", "sand", "snow")
    wide = 2 * cell[0] + cell[0] // 2
    board = Image.new("RGB", (wide * 4, cell[1] * len(words)), (16, 18, 24))
    for r, w in enumerate(words):
        clips = built(w)[2]
        held_, flies = ("G400", 22) if "G400" in clips else (None, 0), ("Fly", 5) if "Fly" in clips else ("Go", 9) if "Go" in clips else ("Fall", 30) if "Fall" in clips else (None, 0)
        for g, ground in enumerate(where):
            x = wide * g
            for i, (c, f) in enumerate((held_, flies)):
                if c:
                    pic = look(w, c, f, cell, block, ground, show_body=c != "Fly")
                    board.paste(pic, (x + i * cell[0], r * cell[1]))
                    board.paste(pic.resize((cell[0] // 2, cell[1] // 2), Image.LANCZOS), (x + 2 * cell[0], r * cell[1] + i * cell[1] // 2))
        P.label(board, (6, r * cell[1] + 4), w)
    board.save(path)
    print(path, board.size)


if __name__ == "__main__":
    os.makedirs(P.OUT, exist_ok=True)
    args = sys.argv[1:]
    if args[:1] == ["export"]:
        export()
    elif args[:1] == ["grounds"]:
        grounds(P.OUT + "casts_grounds.png", [a for a in args if a in THINGS])
    elif args[:1] == ["puffs"]:
        puffs(P.OUT + "casts_puffs.png")
    elif args[:1] == ["great"]:
        import fast3 as F
        when = {"great die": (("On", 8), ("On", 22), ("Loop17", 20), ("Loop4", 60), ("Off", 10)), "great shield": (("On", 14), ("Loop1", 0), ("Loop2", 20), ("Loop3", 60), ("Off", 9)),
                "banner": (("On", 8), ("On", 20), ("Loop", 0), ("Loop", 16), ("Off", 12)), "standing arrows": (("On", 7), ("Loop1", 0), ("Loop3", 0), ("Loop6", 0), ("Off", 9))}
        words = [a for a in args[1:] if a in GREAT] or list(GREAT)
        board = Image.new("RGB", (5 * 330, 330 * len(words)), (16, 18, 24))
        for r, word in enumerate(words):
            model, atlas, clips, n, _m = great(word)
            for i, (clip, f) in enumerate(when[word]):
                sc, th, at = F.Scene(), theatre("meadow"), (-2.8, 0.0, 0.0)
                th.ground.put(sc, [], (-9, 3, -5, 5))
                eye = (-1.2, 7.62, 10.15)
                mdl = F.Model(model, atlas, clips)
                sc.add(mdl, mdl.pose(clip, f * 1000 / 60.0, loops=clip.startswith("Loop")), F.turned(math.degrees(math.atan2(eye[0] - at[0], eye[2] - at[2]))), 1.0, at)
                lk = (at[0], 1.05, 0.0)
                board.paste(Image.fromarray(sc.picture(eye, lk, 2 * math.degrees(math.atan(330 / 110.0 / 2 / math.dist(eye, lk))), (330, 330), 2, F.light(12))), (330 * i, 330 * r))
                P.label(board, (330 * i + 6, 330 * r + 4), "%s %s %.2f s" % (word, clip, f / 60.0))
            print(word, n, "nodes", atlas.shape[1::-1], sum(len(json.dumps(v)) for v in clips.values()) // 1024, "KB")
        board.save(P.OUT + "great.png")
        print(P.OUT + "great.png")
    elif args[:1] == ["trophies"]:
        import fast3 as F
        board = Image.new("RGB", (4 * 330, 2 * 300), (16, 18, 24))
        for i, name in enumerate(trophies()):
            model, atlas, clips, n = trophy(name)
            sc, th = F.Scene(), theatre("meadow")
            th.ground.put(sc, [], (-9, 2, -5, 5))
            mdl = F.Model(model, atlas, clips)
            for j, f in enumerate((3, 24)):
                sc.add(mdl, mdl.pose("Loop", f * 1000 / 60.0, loops=True), F.turned(12), 1.0, (-3.9 + 1.05 * j, 1.2, 0.0))
            fov = 2 * math.degrees(math.atan(300 / 150.0 / 2 / math.dist((-1.2, 7.62, 10.15), (-3.4, 1.2, 0.0))))
            board.paste(Image.fromarray(sc.picture((-1.2, 7.62, 10.15), (-3.4, 1.2, 0.0), fov, (330, 300), 2, F.light(12))), (330 * (i % 4), 300 * (i // 4)))
            P.label(board, (330 * (i % 4) + 6, 300 * (i // 4) + 4), "%s, %d nodes" % (name, n))
        board.save(P.OUT + "trophies.png")
        print(P.OUT + "trophies.png")
    elif args[:1] == ["close"]:                                                    # close <names> [G400:23 Fly:6 ...]
        when = [(a.split(":")[0], int(a.split(":")[1])) for a in args if ":" in a]
        close(P.OUT + "casts_close.png", [a for a in args if a in THINGS], *([when] if when else []), foe="foe" in args, **({"cell": (380, 230), "block": 190.0} if when else {}))
    else:
        sheet(P.OUT + "casts.png", [a for a in args if a in THINGS] or None, foe="foe" in args)
