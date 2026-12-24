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
        self.lift.pivot = self.wake.pivot = (0, -UNDER, 0)                           # painted where it will be, it waits under that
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
        a.pos("Lift", 0, (0, UNDER, 0), smooth=False)
        a.pos("Lift", self.length, (0, UNDER, 0), smooth=False)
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
            for f, v in [track[0]] if still else H.fewer(track, self.NEAR[kind]):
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


COALS = [((-0.62, 0.52, -0.42), (13, 11, 10)), ((0.60, 0.50, -0.30), (12, 12, 10)), ((-0.72, -0.40, 0.10), (12, 11, 11)), ((0.66, -0.46, 0.02), (13, 10, 11)), ((0.02, 0.86, 0.20), (13, 10, 12)),
         ((-0.10, -0.90, -0.20), (12, 10, 13)), ((-0.40, 0.20, 0.78), (9, 9, 9)), ((0.42, -0.10, 0.76), (9, 10, 9))]


def fire():
    """A white heart in a broken crust of coals, a comet's tail in three crossed planes, licks at its shoulders; each coal has a tongue
    of fire of its own until it is in its place."""
    m = Model("Cast_Fire")
    m.add("Ball")
    m.block("Heart", (20, 20, 20), turn=CORNER, of="Ball", ramp=HOT, tone=lambda p: 0.80 + 0.010 * p[..., 2] - 0.0006 * (p ** 2).sum(-1), form=0.06, rough=0.05, edge=0.10, seed=4)
    own = H.tongue(11, 20, 7, 1.0, 0.0, 0.34)
    for i, (way, size) in enumerate(COALS):
        n = "Coal%d" % (i + 1)
        d = np.array(way) / np.linalg.norm(way)
        q = q_mul(toward(d, rnd(i, 5, 0, 90)), q_mul(q_axis("x", rnd(i, 6, -14, 14)), q_axis("y", rnd(i, 7, -14, 14))))
        m.add("On%d" % (i + 1), tuple(d * 11.2), of="Ball")
        # its outside is crust with fire in its cracks, its inner side glows
        m.block(n, size, (0, 0, 0), q, "On%d" % (i + 1), ramp=COAL, tone=lambda p: 0.40, seed=11 + 3 * i, form=0.34, edge=0.24, rough=0.07,
                veins=(HOT, lambda p, s=size: 0.50 - 0.42 * p[..., 2] / s[2], 7.0, 0.38))
        m.flat("Own%d" % (i + 1), own, (0, 13, 0), SIDES[""], 1.1, "On%d" % (i + 1), like="Own1" if i else None)
        m.flat("Own%d_o" % (i + 1), own, (0, 13, 0), SIDES["_o"], 1.1, "On%d" % (i + 1), like="Own1", flip=True)
    m.add("Tail", (0, 0, -3))
    tail = comet(36, 72)
    lies = q_mul(q_axis("y", 180), q_axis("x", 90))                             # a picture whose root is at the ball and whose top is behind it
    for i in range(3):
        m.flat("Tail%d" % (i + 1), tail, turn=q_mul(q_axis("z", 60 * i + 28), lies), k=(1.16, 1.0), of="Tail", like="Tail1" if i else None, both=True, off=(0, 32, 0))
    lick = H.tongue(13, 30, 3, 1.0, 0.0, 0.40)
    for i, (x, y, roll) in enumerate(((-11, 8, 40), (11, 7, -40), (0, -12, 180), (-9, -7, 130), (9, -8, -130), (0, 13, 0))):
        m.flat("Lick%d" % (i + 1), lick, (x, y, 4), q_mul(q_axis("z", roll), q_mul(q_axis("x", 13), lies)), of="Tail", like="Lick1" if i else None, both=True, off=(0, 12, 0))
    m.pair("Glow", halo(D.HOT, 17, 11, 3, 5, 2), (0, 0, 0), 1.35)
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
    for i in range(many):
        on, coal, d = "On%d" % (i + 1), "Coal%d" % (i + 1), docks[i]
        home = np.array(m.nodes[on].pivot)
        start = max(0.0, d - 0.62)
        for f in range(0, c.length + 1, 1 if n < 40 else 2):
            t = f / n
            where, k = spiral(home, t, start, d, 50, 0.85, i + 3)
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
            c.big(s, f, 1.02 + 0.06 * math.sin(3 * a))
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


# ------------------------------------------------------------------------------------------------ all of them
# word -> who builds it; how it gathers, for so many ms; how it flies; how it is let go of in the hand
THINGS = {
    "fire": (fire, fire_gathers, fire_flies, fire_goes),
    "ice": (ice, ice_gathers, ice_flies, ice_goes),
    "light": (light, light_gathers, light_flies, light_goes),
}
STAYS = ("light",)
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
            d.lay(m, (3, 3, 2, 2, 1)[f])
            d.lay(hot, (4, 4, 3, 2, 1)[f])
            if f == 0:
                d.lay(hot & (np.abs(d.X - mid) < half * 0.3) & (q < 0.42), 5)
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
    "Rpg_Cast_Embers": (lambda: _crumbs(["#fff2b8", "#ffd060", "#ff7a20", "#c8300c", "#7a1206"], (0.45, 0.9), 26), None),
    "Rpg_Cast_Licks": (lambda: _spawner("Rpg_Puff_Fire", (0.60, 1.30), (0.34, 0.60), 80, lift=0.9, frames=6, size=24, emit=0.26), ("Rpg_Puff_Fire", puff_fire)),
    "Rpg_Cast_Frost": (lambda: _crumbs(["#ffffff", "#c6efff", "#74cffc", "#38a2f0", "#2468cc"], (0.5, 1.0), 20, lift=-0.7), None),
    "Rpg_Cast_Rime": (lambda: _spawner("Rpg_Puff_Ice", (0.50, 1.15), (0.42, 0.75), 66, lift=-0.5, emit=0.26), ("Rpg_Puff_Ice", puff_ice)),
    "Rpg_Cast_Motes": (lambda: _crumbs(["#fffadf", "#ffeea0", "#ffd95c", "#eaaf2c", "#b67a16"], (0.6, 1.2), 20, lift=0.7, pitch=(20, 90)), None),
    "Rpg_Cast_Plates": (lambda: _spawner("Rpg_Puff_Light", (0.50, 1.10), (0.45, 0.80), 56, lift=0.5, emit=0.22), ("Rpg_Puff_Light", puff_light)),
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
        if "Go" in clips:
            o["goes"] = int(round(clips["Go"]["duration"] * 1000 / 60))
        data[pid] = o
        print("%-7s %s, %d nodes, texture %s, %d KB of clips" % (word, pid, n, atlas.shape[1::-1], sum(len(json.dumps(c)) for c in clips.values()) // 1024))
    export_wakes(sorted({a for t in TOLD.values() for a, _n in t.get("leaves", ())}))
    out = {"about": "What is gathered in a hand and what flies from it (stage/Casts.java, world/FormCue.java). Written by design/render/casts6.py; never by hand. By model asset: size; at: where it gathers (hand, feet, "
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
    where = at or (seat + side * HAND[0], HAND[1], HAND[2])
    s.add(mdl, mdl.pose(clip, frame * 1000 / 60.0, loops=clip == "Fly"), F.turned(90 * side + aim), 1.0, where)
    eye = (-1.2, 7.62, 10.15)
    lk = (where[0] - 0.15 * side, high, where[2])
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
    board.save(path)
    print(path, board.size)


def sheet(path, words=None, foe=False, cell=(300, 240)):
    """Each in its moments: gathering for 0.4 s, whole, let go of; flying."""
    words = words or list(THINGS)
    shown = [("G400", f) for f in (3, 8, 13, 18, 23)] + [("G800", 30)] + [("Fly", 3), ("Fly", 14)] + [("Go", 3), ("Go", 8), ("Go", 14)]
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


if __name__ == "__main__":
    os.makedirs(P.OUT, exist_ok=True)
    args = sys.argv[1:]
    if args[:1] == ["export"]:
        export()
    elif args[:1] == ["puffs"]:
        puffs(P.OUT + "casts_puffs.png")
    elif args[:1] == ["close"]:
        close(P.OUT + "casts_close.png", [a for a in args if a in THINGS], foe="foe" in args)
    else:
        sheet(P.OUT + "casts.png", [a for a in args if a in THINGS] or None, foe="foe" in args)
