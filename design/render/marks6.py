"""What stays on a body and on the ground (Dec 24, 2026, the art pass): the statuses, the waves that run along the ground, the warnings,
the ring of whose turn it is, the pointer, and what is left of one who falls. Angel's film of Dec 23 showed most of them as thin flat
paintings (a white star over the Brute's face for Dazzle, white crosses for Chill) or as the game's own small systems.

One hand for all of it, by _ART.md's table: what has a body is built in blocks painted at 64 texels to a block, with planes, a lit rim and
shadows that change hue (matter()); what is light is drawn, keeps to one ramp and has a dark rim, so that it stands off grass, earth, sand
and snow alike. What glows is fullbright, and its large parts are no lighter than three quarters: the client's bloom does the rest.

    statuses    burn and deep burn: flames on coals; chill: ice that has grown up his legs and over a shoulder; numb: a chain drawn round
                him, an iron ball on it; stagger: stars and stones that circle his head; dazzled: the glare that still stands behind his
                head; buffet: a ribbon of wind that winds round him with leaves in it ...   (WORN: worn4.export writes them with the others)

Each comes on in four tenths of a second and hits, lives as a calm loop, and goes in four tenths: it bursts, drops off or blows away.

python3 marks6.py [names]               the pictures: each on a body, PROP3_OUT/marks_<name>.png
"""
import math
import os
import sys

import numpy as np

import blocky as B
import hawk5 as H
import prop3 as P
import worn3 as W
from blocky import Node, Shape, q_axis, q_mul
from worn3 import BEAST, LEAN, LIE, PERSON, PX, TAU

import fx_draw as D

ICE = ["#121a52", "#1a3a92", "#2468cc", "#38a2f0", "#74cffc", "#c6efff", "#ffffff"]                  # prop3's, as the ice spikes he liked
EMBER = ["#14050a", "#3c0a12", "#7e1016", "#c42c14", "#f2641c", "#ffa83e", "#ffe6a0"]                # a fire that does not go out
IRON = ["#16121f", "#2b2540", "#474064", "#6c6692", "#9a97bf", "#cfd0ea", "#ffffff"]                 # a chain's: violet steel
COAL = ["#0c0709", "#1b1013", "#2f1d1f", "#4b302c", "#744a3a", "#a8734e", "#d9a878"]
ROCK = ["#1d1a22", "#35313c", "#524d58", "#757078", "#9d989c", "#cbc6c4", "#f3efe8"]
BRASS = ["#4a2408", "#8a4a10", "#c67a1a", "#eda630", "#ffcb5c", "#ffe9a4", "#fffbe8"]
LEAFS = ["#12240e", "#2c4a18", "#58761f", "#93a02a", "#cdbf4a", "#f0e08a", "#ffffff"]
FACES = ("front", "left", "right", "top")               # what is painted; a back shows the front's paint, a bottom the top's
UNDER = W.UNDER


# ------------------------------------------------------------------------------------------------ paint
def tones(ramp, v):
    """Values 0..1 as colours of a ramp of seven."""
    c = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in ramp], float)
    k = np.clip(v, 0, 1) * (len(c) - 1)
    lo = np.minimum(np.floor(k).astype(int), len(c) - 2)
    return c[lo] + (c[lo + 1] - c[lo]) * (k - lo)[..., None]


def across(p, face):
    """A face's own two directions, in the box's texels."""
    return (p[..., 0], p[..., 2]) if face in ("top", "bottom") else (p[..., 2], p[..., 1]) if face in ("left", "right") else (p[..., 0], p[..., 1])


SIDES = {"top": 0.24, "front": 0.02, "left": 0.10, "right": -0.15, "back": -0.16, "bottom": -0.30}
_PAINTS = {}


def matter(size, ramp, seed=1, base=0.48, rise=0.16, planes=(9.0, 0.09), rim=0.26, grain=0.03, veins=None, glow=None, spots=None, steps=18, cut=None, sides=1.0, lift=0.0):
    """A block of something, lit from the upper left of the fight's eye. rise: how much lighter its top is than its foot; planes: bands of
    value that run aslant through it (how wide, how strong), some with a lit edge; rim: how much its upper and left edges catch; veins:
    (cell, how wide, value) fine lines inside; glow: the same in another ramp (ramp, cell, wide, lo, hi): cracks with light in them;
    spots: (cell, share, value); cut(face, w, h): where there is nothing of it; lift: how much lighter its second painting is. Asked for
    twice it is the same paint, and the texture holds it once."""
    size = tuple(max(1, int(round(s))) for s in size)
    key = (size, tuple(ramp), seed, base, rise, planes, rim, grain, veins, str(glow), spots, steps, cut, sides, lift)
    if key in _PAINTS:
        return _PAINTS[key]

    def paint(face, w, h, frame=None):
        p, _n = H.places(size, face, w, h)
        i, j = np.mgrid[0:h, 0:w]
        v = base + sides * SIDES[face] + rise * p[..., 1] / max(4, size[1])
        if planes:
            u = (p[..., 0] * 0.8 + p[..., 1] * 0.55 + p[..., 2] * 0.65 + seed * 5.3) / planes[0]
            k = np.floor(u)
            r = D._hash(k, seed, 31)
            v = v + (r - 0.5) * 2 * planes[1] + planes[1] * 1.1 * ((u - k > 0.84) & (r > 0.55))
        if grain:
            v = v + grain * (2 * D._hash(np.floor(p[..., 0] / 2 + 50) * 7 + np.floor(p[..., 2] / 2 + 50), np.floor(p[..., 1] / 2 + 50), seed + 5) - 1)
        a, b = across(p, face)
        if spots:
            r = D._hash(np.floor(a / spots[0] + 40), np.floor(b / spots[0] + 40), seed + len(face))
            v = np.where(r < spots[1], v + spots[2], v)
        if veins:
            r = np.abs(D.noise(a + 200, b * 1.3 + 200, veins[0], seed + 11 * len(face)) - 0.5)
            v = np.where(r < veins[1], v + veins[2], v)
        if rim:
            v = v + rim * (i == 0) * (face != "top") + 0.55 * rim * (j == 0) + 0.5 * rim * ((face == "top") & (i == h - 1)) - 0.5 * rim * ((i == h - 1) & (face != "top")) - 0.3 * rim * (j == w - 1)
        v = np.round((v + lift * (frame == 1)) * steps) / steps
        rgb = tones(ramp, v)
        if glow:
            g_ramp, cell, wide, lo, hi = glow
            r = np.abs(D.noise(a + 300, b + 300, cell, seed + 7 * len(face)) - 0.5)
            hot = np.clip(1 - r / wide, 0, 1)
            rgb = np.where((hot > 0)[..., None], tones(g_ramp, np.round((lo + (hi - lo) * hot) * 8) / 8), rgb)
        whole = np.full((h, w), 255.0) if cut is None else np.where(cut(face, w, h), 0.0, 255.0)
        return np.dstack([rgb, whole]).round().astype(np.uint8)
    _PAINTS[key] = paint
    return paint


def pics(d, paint):
    return np.array(d.image([paint]))


def keys(track, near):
    """The keys a track of (frame, values) needs: those without which the straight way between its neighbours would be off by more than near
    (a turn's, in degrees)."""
    t = np.array([f for f, _v in track], float)
    v = np.array([x for _f, x in track], float)
    keep, todo, turns = {0, len(t) - 1}, [(0, len(t) - 1)], v.shape[1] == 4
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        k = ((t[a + 1:b] - t[a]) / (t[b] - t[a]))[:, None]
        if turns:
            c = min(1.0, abs(float(v[a] @ v[b])))
            end = v[b] if v[a] @ v[b] >= 0 else -v[b]
            w = math.acos(c)
            way = v[a] + (end - v[a]) * k if w < 1e-3 else (np.sin((1 - k) * w) * v[a] + np.sin(k * w) * end) / math.sin(w)
            off = np.degrees(2 * np.arccos(np.minimum(1.0, np.abs((way * v[a + 1:b]).sum(1)) / np.linalg.norm(way, axis=1))))
        else:
            off = np.abs(v[a] + (v[b] - v[a]) * k - v[a + 1:b]).max(1)
        i = int(off.argmax())
        if off[i] > near:
            keep.add(a + 1 + i)
            todo += [(a, a + 1 + i), (a + 1 + i, b)]
    return [track[i] for i in sorted(keep)]


# ------------------------------------------------------------------------------------------------ putting one together
class Box:
    """One block of a piece: where, how large, its paint, its turn. two: it has a second, lighter painting; glow: it makes its own light."""

    def __init__(self, at, size, paint, rot=None, two=False, glow=True, faces=FACES):
        self.at, self.size, self.paint, self.rot, self.two, self.glow, self.faces = tuple(float(v) for v in at), tuple(max(1, int(round(s))) for s in size), paint, rot or B.QI, two, glow, faces


class Piece:
    def __init__(self, name, parts, frames, how):
        self.name, self.parts, self.frames = name, parts, frames
        g = how.get
        self.at, self.turn, self.size, self.frame, self.shown = how["at"], g("turn"), g("size"), g("frame"), g("shown")
        self.beats = g("beats", 24)                         # drawings a loop
        self.late, self.pop, self.comes, self.goes = g("late", 0.0), g("pop", 1.3), g("comes", (0, 0, 0)), g("goes", (0, 0, 0))
        self.rises, self.spin, self.gone = g("rises", 0.42), g("spin"), g("gone", 1.0)     # how much of its own coming it takes to be up; spin(k): turned so as it goes; gone: when, of Off
        self.on, self.off = g("on"), g("off")               # on(k, t) and off(k): the whole of it at a share of its coming or going: place, turn, size, shown
        self.only = g("only")                               # "On" or "Off": there in that clip alone
        self.least, self.most = g("least", 0), g("most", 99)            # of how many of it it is there
        self.flash = g("flash")                             # flash(t): whether the lighter painting shows


def shot(v, up, k, frames=24, fall=0.34):
    """Where a broken piece is, k of its way: thrown with v and up, texels a frame."""
    f = k * frames
    return v[0] * f, up * f - fall * f * f / 2, v[1] * f


class Mark:
    """A model of ours with clips: its pieces, each a few blocks or a drawing on a quad, moved by functions of t, 0..1 round the loop."""
    first = 1

    def __init__(self, name, loop=120, on=27, off=24, steps=0, wide=256):
        self.name, self.long, self.steps, self.wide = name, {"On": on, "Loop": loop, "Off": off}, steps, wide
        self.root, self.lift, self.pieces, self.n = Node("Root"), Node("Lift"), [], 0
        self.root.add(self.lift)
        self.same = {}

    def _share(self, s, key):
        if key in self.same:
            s.like = self.same[key]
        else:
            self.same[key] = s

    def blocks(self, parts, at, **how):
        """Blocks under a node of their own, which goes where at(t) says."""
        self.n += 1
        node = Node("G%d" % self.n)
        self.lift.add(node)
        names = []
        for i, b in enumerate(parts):
            name = "%s_%d" % (node.name, i)
            s = Shape("box", b.size, painter=b.paint, shading="fullbright" if b.glow else "flat", faces=list(b.faces), frames=2 if b.two else 1)
            node.add(Node(name, pivot=b.at, rot=b.rot, shape=s))
            self._share(s, (id(b.paint), b.size, b.two, tuple(b.faces)))
            names.append(name)
        p = Piece(node.name, names, 1, dict(how, at=at))
        p.two = [n for n, b in zip(names, parts) if b.two]
        self.pieces.append(p)
        return p

    def flat(self, drawings, at, k=1.5, rest=LEAN, both=False, **how):
        """A drawing, or its frames, k texels a pixel."""
        self.n += 1
        frames = drawings if isinstance(drawings, list) else [drawings]
        h, w = frames[0].shape[:2]
        s = Shape("quad", (w, h, 0), stretch=(k, k, 1), transparent=True, shading="fullbright", double_sided=both, frames=len(frames), painter=lambda face, w_, h_, frame=None, d=frames: d[frame or 0])
        node = Node("F%d" % self.n, rot=rest, shape=s)
        self.lift.add(node)
        self._share(s, ("flat", id(frames[0]), len(frames)))
        p = Piece(node.name, [node.name], len(frames), dict(how, at=at))
        p.two, p.rest = [], rest
        self.pieces.append(p)
        return p

    # ---- the clips
    def state(self, p, kind, f):
        """(place, turn, size of three, shown) of a piece at a frame of a clip."""
        length, loop = self.long[kind], self.long["Loop"]
        k = f / float(length)
        rest = getattr(p, "rest", B.QI)
        if kind == "Loop":
            t = k % 1.0
            big, at, q, there = 1.0, np.array(p.at(t), float), p.turn(t) if p.turn else rest, True
        elif kind == "On":
            t = (1 - (length - f) / float(loop)) % 1.0
            if p.on:
                at, q, big, there = p.on(k, t)
                return np.array(at, float), q or rest, np.maximum(0.02, np.broadcast_to(np.array(big, float), 3)), there
            mine = min(1.0, max(0.0, (k - p.late) / max(0.05, 1 - p.late)))
            m = min(1.0, mine / p.rises)
            big = m ** 0.6 * p.pop if mine < p.rises else p.pop + (1 - p.pop) * (1 - (1 - (mine - p.rises) / (1 - p.rises)) ** 2)
            at = np.array(p.at(t), float) + (1 - D.out(mine, 2.6)) * np.array(p.comes, float)
            q, there = p.turn(t) if p.turn else rest, mine > 0
        else:
            t = 0.0
            if p.off:
                at, q, big, there = p.off(k)
                return np.array(at, float), q or rest, np.maximum(0.02, np.broadcast_to(np.array(big, float), 3)), there
            m = min(1.0, k / p.gone)
            big, at, q, there = max(0.0, 1 - m ** 1.7), np.array(p.at(0.0), float) + k * np.array(p.goes, float), p.turn(0.0) if p.turn else rest, m < 1
            if p.spin:
                q = q_mul(q, p.spin(k))
        own = np.array(p.size(t) if p.size else 1.0, float)
        if kind == "Loop" and p.shown:
            there = bool(p.shown(t))
        return at, q, np.broadcast_to(np.maximum(0.02, big * own), 3), there

    def clip(self, kind, count=0):
        length = self.long[kind]
        a = B.AbsAnim(length, [self.root], hold_last=kind != "Loop")
        a.pos("Lift", 0, (0, UNDER, 0), smooth=False)
        a.pos("Lift", length, (0, UNDER, 0), smooth=False)
        for p in self.pieces:
            if p.only not in (None, kind) or not p.least <= max(1, count) <= p.most:
                for s in p.parts:
                    a.visible(s, 0, False)
                continue
            pos, rot, big, seen = [], [], [], []
            for f in range(0, length + 1, 2 if kind == "Loop" else 1):
                at, q, size, there = self.state(p, kind, f)
                q = tuple(float(v) for v in B.q_norm(q))
                if rot and sum(x * y for x, y in zip(rot[-1][1], q)) < 0:
                    q = tuple(-v for v in q)
                pos.append((f, tuple(float(v) for v in at)))
                rot.append((f, q))
                big.append((f, tuple(float(v) for v in size)))
                seen.append((f, there))
            if kind == "Loop":                              # it closes
                pos[-1], big[-1] = (length, pos[0][1]), (length, big[0][1])
                rot[-1] = (length, rot[0][1] if sum(x * y for x, y in zip(rot[-2][1], rot[0][1])) >= 0 else tuple(-v for v in rot[0][1]))
            for f, v in keys(pos, 0.22):
                a.pos(p.name, f, v, smooth=False)
            turns = keys(rot, 0.9)
            if p.turn or len(turns) > 2 or any(abs(x - y) > 1e-6 for x, y in zip(turns[0][1], getattr(p, "rest", B.QI))):
                for f, v in turns:
                    a.rot(p.name, f, v, smooth=False)
            sizes = keys(big, 0.012)
            if len(sizes) > 2 or any(abs(v - 1) > 1e-6 for _f, t_ in sizes for v in t_):
                for s in p.parts:
                    own = self.rest_at[s]
                    for f, v in sizes:
                        a.stretch(s, f, v, smooth=False)
                        if s != p.name and any(abs(x) > 1e-6 for x in own):            # a group's blocks draw in toward its middle as they shrink
                            a.pos(s, f, tuple(float(o * (b - 1)) for o, b in zip(own, v)), smooth=False)
            last = None
            for f, there in seen:
                if there != last:
                    for s in p.parts:
                        a.visible(s, f, bool(there))
                    last = there
            if kind == "Off" or p.only == "On":
                for s in p.parts:
                    a.visible(s, length if kind == "Off" else length - 1, False)
            if p.frames > 1:
                many = max(1, int(round(p.beats * length / float(self.long["Loop"]))))
                which = lambda i: (p.frame(i) if p.frame else i) % p.frames
                for i in range(many + (0 if kind == "Loop" else 1)):
                    a.uv(p.name, int(round(i * length / float(many))), 0, (p.frames // 2 - which(i - many if kind == "On" else i)) * self.stride[p.name])
                if kind == "Loop":
                    a.uv(p.name, length, 0, (p.frames // 2 - which(0)) * self.stride[p.name])
            for s in p.two:                                 # (the texture's lower painting is the lighter one)
                last = None
                for f in range(0, length + 1, 2) if p.flash and kind == "Loop" else (0,):
                    on = bool(p.flash((f / float(length)) % 1.0)) if p.flash and kind == "Loop" else False
                    if on != last:
                        a.uv(s, f, 0, 0 if on else self.stride[s])
                    last = on
        j = a.to_json()
        for tr in j["nodeAnimations"].values():
            for ch, places in (("position", 2), ("shapeStretch", 3), ("orientation", 4)):
                for one in tr[ch]:
                    one["delta"] = {k: round(v, places) for k, v in one["delta"].items()}
        return j

    def finish(self):
        """Its texture, with every paint in it once; each face's place there."""
        nodes = {n.name: n for n in self.root.walk()}
        shapes = {n: x.shape for n, x in nodes.items() if x.shape.kind != "none"}
        own = {}
        for n, s in shapes.items():
            if hasattr(s, "like"):
                own[n], s.faces = s.faces, []
        atlas, _w, h = B.pack_atlas([self.root], width=self.wide)
        assert h <= 512, "%s: its texture is %d px tall" % (self.name, h)
        for n, faces in own.items():
            shapes[n].faces, shapes[n].layout = faces, dict(shapes[n].like.layout)
        self.stride = {n: s.frame_stride() for n, s in shapes.items() if s.frames > 1}
        for s in shapes.values():
            if s.kind == "box":
                for a, b in (("back", "front"), ("bottom", "top")):
                    if a not in s.layout and b in s.layout:
                        s.layout[a] = s.layout[b]
        self.rest_at = {n: np.array(x.pivot, float) for n, x in nodes.items()}
        many = B.count_nodes([self.root])
        assert many <= 60, "%s has %d nodes" % (self.name, many)
        return atlas, many

    def build(self):
        """The model waiting under the floor, its texture, its clips, how many nodes."""
        atlas, many = self.finish()
        clips = {"On": self.clip("On", self.steps and self.first), "Off": self.clip("Off", self.steps)}
        if self.steps:
            for c in range(1, self.steps + 1):
                clips["Loop%d" % c] = self.clip("Loop", c)
        else:
            clips["Loop"] = self.clip("Loop")
        self.lift.pivot = (0, -UNDER, 0)
        return B.to_json([self.root]), atlas, clips, many


def still(x, y, z):
    return lambda t: (x, y, z)


def lean(out, x, z, turn=0.0):
    """Stood at a slant: out degrees away from the middle, for something at x, z; turned about itself by turn."""
    a = math.degrees(math.atan2(x, z))
    return q_mul(q_mul(q_axis("y", a), q_axis("x", out)), q_axis("y", turn - a))


# ------------------------------------------------------------------------------------------------ drawings
def tongue(ramp, w=34, h=48, frames=6, salt=1, parts=((0.0, 1.0, 0.40), (-0.27, 0.62, 0.26), (0.28, 0.72, 0.25)), rim=0, cool=0.0):
    """Fire that stands on its root: several tongues grown together at the foot, each drawn out to a point that sways and is eaten at by
    what streams up past it; its colours lie in bands that follow its edge, the palest low in its heart; its rim is the ramp's darkest, so
    that it holds on snow and on sand. parts: (how far to a side, how tall, how wide) in shares of the drawing."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        t = f / float(frames)
        v = np.floor((h - d.Y) / 1.5) * 1.5 / h                                        # 0 at its root
        deep = np.full((h, w), -9.0)
        for i, (side, tall, wide) in enumerate(parts):
            q = np.clip(v / (0.95 * tall), 0, 1)
            middle = w * (0.5 + side * (0.62 + 0.38 * q)) + w * 0.13 * np.sin(TAU * (0.9 * v - t) + salt + 2.1 * i) * q ** 1.2
            eaten = W._loop_noise(d.X * 0.8 + 31 * i, d.Y + 4 * 7.0 * t, 7.0, 4, salt + i)                 # goes up a period a loop: it closes
            half = w * wide * np.where(q < 0.16, 0.78 + 0.22 * np.sin(math.pi / 2 * q / 0.16), (1 - np.clip((q - 0.16) / 0.84, 0, 1)) ** 0.78) * (1 - 0.62 * np.clip(q * 1.3, 0, 1) * np.maximum(0, 1.7 * eaten - 0.62))
            deep = np.maximum(deep, np.where(v < 0.95 * tall, half - np.abs(d.X - middle), -9))
        inside = deep > 0.35
        band = deep - cool - 6.5 * np.clip(v - 0.30, 0, 1)                             # how far in from the edge, less the higher it is
        level = np.select([(band > 8.6) & (v < 0.20), (band > 5.6) & (v < 0.52), band > 2.0, band > -0.2], [5, 4, 3, 2], 1)
        d.lay(inside, level)
        for i in range(2):                                                              # licks that have let go
            g = (t + 0.5 * i + 0.21 * salt) % 1.0
            x, y, r = w * (0.5 + 0.26 * math.sin(TAU * g + salt + 2 * i)), h * (0.36 - 0.31 * g), 2.7 * (1 - 0.7 * g)
            d.under(d.poly([(x, y - 2.0 * r), (x + r, y), (x, y + 1.5 * r), (x - r, y)]), 3 if g < 0.3 else 2 if g < 0.6 else 1)
        d.contour(rim, 0)
        out.append(pics(d, ramp))
    return out


def five(ramp, r=11, turn=-math.pi / 2, lit=(5, 3), rim=0):
    """A star of five points, each folded along its middle: one half in the light, the other in the shade."""
    w = 2 * r + 4
    c = w / 2.0
    d = D.Ink(w, w)
    points = [(c + (r if i % 2 == 0 else r * 0.46) * math.cos(turn + math.pi * i / 5), c + (r if i % 2 == 0 else r * 0.46) * math.sin(turn + math.pi * i / 5)) for i in range(10)]
    whole = d.poly(points)
    d.lay(whole, lit[1])
    for i in range(0, 10, 2):
        d.lay(d.poly([(c, c), points[i], points[i - 1]]) & whole, lit[0] if i in (0, 8, 2) else lit[0] - 1)
        d.lay(d.poly([(c, c), points[i], points[(i + 1) % 10]]) & whole, lit[1] if i not in (4, 6) else lit[1] - 1)
    d.lay(d.stroke(points[0][0], points[0][1] + 2, c, c, 0.5) & whole, 6)
    d.contour(rim, 0, over=whole)
    return pics(d, ramp)


def flake(ramp, r=6):
    """A flake of snow with a rim that holds on snow."""
    w = 2 * r + 3
    c = w / 2.0
    d = D.Ink(w, w)
    m = np.zeros((w, w), bool)
    for i in range(6):
        a = math.pi / 3 * i + math.pi / 6
        x, y = c + r * math.cos(a), c + r * math.sin(a)
        m |= d.stroke(c, c, x, y, 0.75)
        for s in (-1, 1):
            bx, by = c + 0.55 * r * math.cos(a), c + 0.55 * r * math.sin(a)
            m |= d.stroke(bx, by, bx + 0.38 * r * math.cos(a + s * 0.9), by + 0.38 * r * math.sin(a + s * 0.9), 0.6)
    d.contour(1, 0, over=m)
    d.lay(m, 5)
    d.lay(d.disc(c, c, 1.6), 6)
    return pics(d, ramp)


def glint(ramp, r=9, slim=1.5):
    """A sparkle: two spindles across one another, and a dark rim."""
    w = 2 * r + 3
    c = w / 2.0
    d = D.Ink(w, w)
    m = d.spindle(c, c, 0, r * 0.72, slim, 1.0) | d.spindle(c, c, math.pi / 2, r, slim, 1.0) | d.disc(c, c, r * 0.2)
    d.contour(1, 0, over=m)
    d.lay(m, 4)
    d.lay(d.spindle(c, c, 0, r * 0.44, slim * 0.6, 1.0) | d.spindle(c, c, math.pi / 2, r * 0.62, slim * 0.6, 1.0), 6)
    return pics(d, ramp)


# ------------------------------------------------------------------------------------------------ blocks that come up often
def spire(high, wide, seed, at=(0, 0, 0), turn=B.QI, ramp=ICE, base=0.34, blocks=None, two=True, glow=True, **paint):
    """A crystal: blocks stepped in toward a point, and a block stood on its corner for the point. As parts of a piece."""
    r = B.q_to_mat(turn)[:3, :3]
    many = blocks or (3 if high >= 34 else 2)
    share, width = {1: ((1.0,), (1.0,)), 2: ((0.60, 0.40), (1.0, 0.68)), 3: ((0.44, 0.33, 0.23), (1.0, 0.76, 0.50))}[many]
    out, y, d = [], 0.0, 0
    how = dict(dict(planes=(8.0, 0.12), rise=0.14, rim=0.40, grain=0.015, lift=0.17), **paint)
    for i, (s, w) in enumerate(zip(share, width)):
        h, d = max(4, round(high * s)), max(4, round(wide * w))
        size = (d, h, d)
        out.append(Box(np.array(at) + r @ np.array((0, y + h / 2.0, 0)), size, matter(size, ramp, seed + i, base=base + 0.07 * i, **how), q_mul(turn, q_axis("y", 17 * i + 11 * seed)), two, glow))
        y += h * 0.94
    e = max(4, round(d * 0.66))
    out.append(Box(np.array(at) + r @ np.array((0, y, 0)), (e, e, e), matter((e, e, e), ramp, seed + 5, base=base + 0.24, **how), q_mul(turn, q_mul(q_axis("x", 35.26), q_axis("z", 45))), two, glow))
    return out


def lump(size, seed, ramp=ROCK, at=(0, 0, 0), turn=None, glow=False, two=False, **paint):
    how = dict(dict(planes=(6.0, 0.10), rise=0.12, rim=0.24, grain=0.05), **paint)
    return Box(at, size, matter(size, ramp, seed, **how), turn or q_mul(q_axis("y", 23 * seed % 80), q_axis("z", 9 * (seed % 3 - 1))), two, glow)


def coal(size, seed, ramp=COAL, at=(0, 0, 0), hot=D.HOT):
    """A coal: black crust, light in its cracks."""
    return Box(at, size, matter(size, ramp, seed, base=0.30, planes=(5.0, 0.08), rim=0.20, grain=0.05, glow=(hot, 6.0, 0.055, 0.22, 0.62)), q_mul(q_axis("y", 31 * seed % 60 - 20), q_axis("z", 8 * (seed % 3 - 1))))


# ------------------------------------------------------------------------------------------------ the statuses
def rim_places(body, n, share=1.0, salt=1, start=0.35):
    """n places round a body, a little uneven."""
    out = []
    for i in range(n):
        a = TAU * (i + 0.30 * D.rnd(i, salt, -1, 1)) / n + start
        x, z = W.oval(body, share * D.rnd(i, salt + 1, 0.92, 1.08), a)
        out.append((x, z, i))
    return out


def fire_on(body, name, ramp, flames, many, tall, beats, salt, crust, smoke=False):
    """Flames that stand on coals round its feet, the tall ones behind it, the low ones before it; sparks climb past it."""
    r = Mark(name, loop=120, on=27, off=24)
    long = body is BEAST
    h, slant = flames[0][0].shape[0], math.sin(math.radians(P.TILT))
    for x, z, i in rim_places(body, many[long], 0.90, salt):
        near = z > 0
        k = D.rnd(i, salt + 5, 0.90, 1.14) * tall * (0.72 if near else 1.10)
        up = h * k / 2 * math.cos(math.radians(P.TILT))
        r.flat(flames[i % len(flames)], still(x, up + 1, z), k=k, frame=lambda b, i=i: b + 2 * i, beats=beats, late=0.03 * i, pop=1.6, comes=(0, -up * 0.7, 0),
               off=lambda q, x=x, z=z, up=up: ((x, up + 1 + 26 * q, z), None, (max(0.02, 1 - q) * 0.9, max(0.02, 1.0 - q * q) * (1 + 0.5 * q), 1), q < 0.96))
        s = [(17, 10, 13), (13, 12, 14), (15, 8, 12)][i % 3]                          # the coals it stands on, at its foot
        out = z + h * k / 2 * slant + 1
        r.blocks([coal(s, salt + i % 3, crust, hot=ramp), coal((9, 7, 9), salt + 5, crust, (10 if i % 2 else -11, -2, 3), ramp)], still(x, s[1] * 0.34, out), late=0.02 * i, pop=1.15, comes=(0, -14, 0), goes=(0, -14, 0))
    for i in range(5):
        x, z = W.oval(body, D.rnd(i, salt + 9, 0.55, 1.05), TAU * D.rnd(i, salt + 10))
        s, high, e = D.rnd(i, salt + 11), 104, 4 + i % 2
        paint = matter((e, e, e), ramp, 40 + i % 2, base=0.10 if smoke and i % 2 else 0.52, rise=0, planes=None, rim=0.14)
        r.blocks([Box((0, 0, 0), (e, e, e), paint)], lambda t, x=x, z=z, s=s: (x + 9 * math.sin(TAU * (t + s)), 12 + ((t + s) % 1.0) * high, z + 5 * math.cos(TAU * (t + s))),
                 turn=lambda t, s=s: q_mul(q_axis("y", 360 * (t + s)), q_axis("x", 45)), size=lambda t, s=s: min(1.0, 6 * ((t + s) % 1.0) + 0.05, 2.6 * (1 - (t + s) % 1.0) + 0.05),
                 shown=lambda t, s=s: 0.02 < (t + s) % 1.0 < 0.96, late=0.2, goes=(0, 40, 0))
    return r


SPIRES = ((0.0, 1.0, 0.30), (-0.26, 0.56, 0.20), (0.27, 0.74, 0.20))
CRUST = ["#050308", "#0f080c", "#1c0f12", "#2e1a1b", "#4a2c28", "#6e4638", "#96684e"]


def burn(body):
    """Burn: flames stand on coals round its feet and lick up its sides; sparks climb past it."""
    return fire_on(body, "Burn", D.HOT, [tongue(D.HOT, salt=s, parts=p) for s, p in ((1, ((0.0, 1.0, 0.40), (-0.27, 0.62, 0.26), (0.28, 0.72, 0.25))), (4, ((0.10, 1.0, 0.36), (-0.22, 0.80, 0.27))))], (6, 8), 1.24, 24, 3, COAL)


def deep_burn(body):
    """A Burn that does not go out: tall flames of a deep red, black at their rim, on coals that have burnt through; soot climbs with the sparks."""
    return fire_on(body, "Deep_Burn", EMBER, [tongue(EMBER, 28, 62, salt=s, parts=p, cool=0.4) for s, p in ((2, SPIRES), (9, ((-0.08, 1.0, 0.31), (0.26, 0.66, 0.21))))], (6, 8), 1.34, 20, 13, CRUST, True)


def bursts(at, i, turn=None, salt=60, far=1.0):
    """How something breaks off: thrown out from the middle and up, tumbling, down to the ground."""
    x, y, z = at(0.0)
    n = math.hypot(x, z) or 1.0
    v = (x / n * D.rnd(i, salt, 0.8, 1.9) * far, z / n * D.rnd(i, salt + 1, 0.6, 1.5) * far + 0.3)
    up, sx, sz = D.rnd(i, salt + 2, 1.6, 3.2), D.rnd(i, salt + 3, -1, 1), D.rnd(i, salt + 4, -1, 1)

    def off(k):
        dx, dy, dz = shot(v, up, k)
        q = q_mul(turn or B.QI, q_mul(q_axis("x", 260 * sx * k), q_axis("z", 260 * sz * k)))
        return (x + dx, max(-6, y + dy), z + dz), q, max(0.02, 1 - max(0.0, (k - 0.35) / 0.65) ** 1.3), k < 0.97
    return off


def chill(body):
    """Chill: ice has grown up its legs and over one shoulder; a glint runs through it, and snow comes down past it."""
    r = Mark("Chill", loop=144, on=27, off=24)
    long = body is BEAST
    # where, how high, how wide, how far it leans out, whose paint
    if long:
        feet = [(-36, 13, 33, 15, 16, 0), (-22, 18, 22, 13, 20, 1), (-48, 6, 22, 13, 24, 1), (-32, -16, 40, 15, 15, 2), (38, 13, 33, 15, 16, 0), (52, 14, 22, 13, 22, 1), (42, -16, 40, 15, 14, 2)]
    else:
        feet = [(-15, 13, 38, 15, 13, 0), (13, 17, 26, 14, 17, 1), (-2, 25, 26, 14, 24, 1), (-26, 1, 26, 14, 26, 1), (25, 6, 38, 15, 20, 0), (-13, -17, 44, 15, 10, 2), (14, -18, 44, 15, 14, 2)]
    for i, (x, z, high, wide, out, which) in enumerate(feet):
        at = still(x, -2, z)
        r.blocks(spire(high, wide, (3, 12, 20)[which], turn=lean(out, x, z, 20 * i)), at, late=0.055 * i, rises=0.24, pop=1.22, comes=(0, -high * 0.9, 0), off=bursts(at, i),
                 flash=lambda t, i=i: ((t - 0.055 * i) % 1.0) < 0.055)
    if long:                                                # a crest of ice along its back
        for i, (x, y, z, high, wide, out) in enumerate(((-2, 72, 8, 26, 14, 24), (22, 71, -2, 38, 15, 8), (42, 69, 9, 22, 13, 30))):
            at = still(x, y, z)
            r.blocks(spire(high, wide, (12, 3, 12)[i], turn=q_mul(q_axis("z", -16 + 4 * i), lean(out, 0, 1 if z > 0 else -1, 30 * i))), at, late=0.40 + 0.09 * i, rises=0.24, pop=1.3, comes=(0, -16, 0),
                     off=bursts(at, 9 + i), flash=lambda t, i=i: ((t - 0.45 - 0.05 * i) % 1.0) < 0.055)
    else:                                                   # over the shoulder at the eye's side, and what hangs from it
        cold = lambda s, seed, base=0.38: matter(s, ICE, seed, base=base, planes=(7.0, 0.12), rim=0.40, grain=0.015, lift=0.17)
        parts = [Box((0, 0, 0), (21, 12, 19), cold((21, 12, 19), 31, 0.38), q_axis("y", 14), True)]
        parts += spire(20, 12, 33, (6, 4, -2), q_mul(q_axis("z", -26), q_axis("x", 8))) + spire(14, 10, 36, (-5, 4, 4), q_mul(q_axis("z", 12), q_axis("x", 26)), blocks=1)
        parts += [Box((-5, -11, 6), (6, 15, 6), cold((6, 15, 6), 38, 0.48), None, True), Box((-5, -20, 6), (3, 8, 3), cold((3, 8, 3), 39, 0.66), None, True), Box((5, -9, 7), (5, 11, 5), cold((5, 11, 5), 40, 0.52), None, True)]
        at = still(3, 80, 21)
        r.blocks(parts, at, late=0.42, rises=0.22, pop=1.28, comes=(0, -14, -4), off=bursts(at, 12, far=0.8), flash=lambda t: ((t - 0.50) % 1.0) < 0.06)
    snow = [flake(ICE, 4), flake(ICE, 3)]
    for i in range(4):
        x, z = W.oval(body, D.rnd(i, 26, 0.75, 1.25), TAU * (i + 0.4 * D.rnd(i, 27)) / 4 + 0.3)
        s = i / 4.0
        r.flat(snow[i % 2], lambda t, x=x, z=z, s=s: (x + 8 * math.sin(TAU * (t + s)), 116 - ((t + s) % 1.0) * 104, z), k=1.3, late=0.3,
               size=lambda t, s=s: min(1.0, (1 - (t + s) % 1.0) * 5, ((t + s) % 1.0) * 6 + 0.02), turn=lambda t, s=s: q_mul(LEAN, q_axis("z", 180 * ((t + s) % 1.0))), shown=lambda t, s=s: 0.01 < (t + s) % 1.0 < 0.985)
    return r


def _holes(h, w):
    i, j = np.mgrid[0:h, 0:w]
    corner = (np.minimum(i, h - 1 - i) + np.minimum(j, w - 1 - j)) < 2
    return ((i >= 4) & (i < h - 4) & (j >= 5) & (j < w - 5)) | corner


def lies(face, w, h):
    """A link that lies: its hole is seen from above."""
    return _holes(h, w) if face in ("top", "bottom") else np.zeros((h, w), bool)


def stands(face, w, h):
    return _holes(h, w) if face in ("front", "back") else np.zeros((h, w), bool)


VOLT = ["#1a0f3c", "#3f2590", "#7650d8", "#a98bff", "#d2c2ff", "#f0eaff", "#ffffff"]


def crackle(ramp, w=30, h=22, frames=6, salt=5):
    """A small lightning that lies along something: there for two drawings of three, another way each time."""
    out = []
    for f in range(frames):
        d = D.Ink(w, h)
        if f % 3 != 2:
            y0, y1 = h * D.rnd(f, salt, 0.3, 0.7), h * D.rnd(f, salt + 1, 0.3, 0.7)
            d.bolt(D.zigzag(2, y0, w - 2, y1, 5, 5.0, salt + 10 * f), 0.7, 2.3, tones=(5, 3, 1))
            d.bolt(D.zigzag(w * 0.45, h * 0.5, w * (0.25 if f % 2 else 0.75), h * (0.05 if f % 2 else 0.95), 2, 2.4, salt + 40 + f), 0.5, 1.6, tones=(5, 3, 1))
        out.append(pics(d, ramp))
    return out


def numb(body):
    """Numb: a chain is drawn round it, a ball of iron at its end, and a pale crackle runs along the links."""
    r = Mark("Numb", loop=144, on=27, off=24)
    long = body is BEAST
    n = 12 if not long else 11
    flat_ = matter((21, 6, 13), IRON, 3, base=0.42, planes=(6.0, 0.06), rim=0.34, grain=0.04, cut=lies, lift=0.30)
    side = matter((20, 13, 6), IRON, 5, base=0.38, planes=(6.0, 0.06), rim=0.30, grain=0.04, cut=stands, lift=0.30)
    link = lambda i: Box((0, 0, 0), (20, 13, 6), side, None, True, False) if i % 2 else Box((0, 0, 0), (21, 6, 13), flat_, None, True, False)

    def ring(a, wide=1.0):
        """A place on the chain's round: about its middle for one that stands, about its trunk for a long one."""
        if long:
            y, z = 27 * wide * math.cos(a), 27 * wide * math.sin(a)
            return np.array((4 + 0.30 * y, 58 + y, z))
        x, z = 40 * wide * math.cos(a), 36 * wide * math.sin(a)
        return np.array((x, 56 + 0.26 * x - 0.12 * z, z))

    def along(a):
        """How a link is turned that lies along the round there."""
        v = ring(a + 0.05) - ring(a - 0.05)
        v /= np.linalg.norm(v)
        q = q_mul(q_axis("y", math.degrees(math.atan2(-v[2], v[0]))), q_axis("z", math.degrees(math.asin(max(-1, min(1, v[1]))))))
        return q
    for i in range(n):
        a = TAU * i / n
        at = lambda t, a=a: tuple(ring(a, 1 + 0.018 * math.sin(TAU * t)) + (0, 1.2 * math.sin(TAU * t + a), 0))
        turn = along(a)

        def on(k, t, a=a, at=at, i=i):                      # flung round it from outside, drawn tight, and a jolt
            m = min(1.0, k / 0.62)
            wide = 1 + 1.5 * (1 - m) ** 2 - (0.12 * math.sin(math.pi * (m - 0.8) / 0.2) if m > 0.8 else 0)
            b = a + 2.4 * (1 - m) ** 1.6
            return tuple(ring(b, wide) + (at(t) - ring(a)) + (0, 26 * (1 - m), 0)), along(b), 1.0, k > 0.02 + 0.02 * (i % 5)

        def off(k, at=at, turn=turn, i=i):
            x, y, z = at(0.0)
            f = max(0.0, k * 24 - 0.35 * i)
            return (x * (1 + 0.012 * f), max(3, y - 0.32 * f * f), z * (1 + 0.012 * f)), q_mul(turn, q_axis("x", 9 * f)), max(0.02, 1 - max(0, (k - 0.72) / 0.28) ** 1.5), k < 0.97
        r.blocks([link(i)], at, turn=lambda t, turn=turn: turn, on=on, off=off, flash=lambda t, i=i: ((2 * t - i / float(n)) % 1.0) < 0.10)
    # from the round down to the ball
    top, ball = ring(0.95 if not long else 1.6), np.array((38.0, 13.0, 44.0) if not long else (20.0, 13.0, 52.0))
    many = 4
    for i in range(many):
        q = (i + 0.7) / (many + 0.35)
        sag = 9 * math.sin(math.pi * q)
        here = top + (ball - top) * q + (0, -sag, 0)
        v = (ball - top) / np.linalg.norm(ball - top) + (0, -0.35 * math.cos(math.pi * q), 0)
        turn = q_mul(q_axis("y", math.degrees(math.atan2(-v[2], v[0]))), q_mul(q_axis("z", math.degrees(math.atan2(v[1], math.hypot(v[0], v[2])))), q_axis("x", 90 if i % 2 else 0)))
        r.blocks([Box((0, 0, 0), (21, 6, 13), flat_, None, True, False)], lambda t, here=here, q=q: tuple(here + (0, 1.5 * math.sin(TAU * t + 3 * q), 0)), turn=lambda t, turn=turn: turn, late=0.30 + 0.05 * i, pop=1.1, comes=(8, 40, 8),
                 off=lambda k, here=here, turn=turn: ((here[0], max(3, here[1] - 0.32 * (k * 24) ** 2), here[2]), turn, max(0.02, 1 - max(0, (k - 0.72) / 0.28) ** 1.5), k < 0.97), flash=lambda t, i=i: ((2 * t - 0.15 - 0.05 * i) % 1.0) < 0.10)
    iron = lambda s, seed: matter(s, IRON, seed, base=0.36, planes=(8.0, 0.06), rim=0.34, grain=0.05, rise=0.22, lift=0.18)
    parts = [Box((0, 0, 0), (24, 18, 18), iron((24, 18, 18), 7), None, True, False), Box((0, 0, 0), (18, 24, 18), iron((18, 24, 18), 8), None, True, False), Box((0, 0, 0), (18, 18, 24), iron((18, 18, 24), 9), None, True, False),
             Box((0, 13, 0), (7, 5, 7), iron((7, 5, 7), 11), None, True, False)]
    r.blocks(parts, still(*ball), turn=lambda t: q_axis("y", 24), late=0.36, rises=0.3, pop=1.12, comes=(6, 90, 6), goes=(10, -22, 14), flash=lambda t: ((2 * t - 0.34) % 1.0) < 0.12)
    arcs = crackle(VOLT)
    for i in range(2):                                      # the crackle goes with the light along the links
        r.flat(arcs, lambda t, i=i: tuple(ring(TAU * (2 * t + 0.03 + 0.5 * i), 1.16)), k=1.5, frame=lambda b, i=i: b + i, beats=36, late=0.55, pop=1.7, shown=lambda t, i=i: ((2 * t + 0.5 * i) % 1.0) < 0.5)
    return r


def fall(at, i, k, turn=None):
    """Dropped out of its round: off along its way, and down."""
    x, y, z = at(0.0)
    n = math.hypot(x, z) or 1
    dx, dy, dz = shot((-z / n * 1.5 + x / n * 0.7, x / n * 1.2 + z / n * 0.5), 1.5, k, fall=0.40)
    q = q_mul(turn or B.QI, q_axis("z", 300 * k * (1 if i % 2 else -1)))
    return (x + dx, y + dy, z + dz), q, max(0.02, 1 - max(0.0, (k - 0.45) / 0.55) ** 1.4), k < 0.97


def flare_on(r, ramp, at, size=15, k=1.4, for_=0.36):
    """The instant it hits: one sparkle, up and gone."""
    r.flat(glint(ramp, size, size * 0.18), still(*at), k=k, only="On", on=lambda q, t: (at, None, max(0.02, math.sin(math.pi * min(1, q / for_)) ** 0.7) * 1.2, q < for_))


def stagger(body):
    """Stagger: three gold stars and three stones go round its head, dust in their track."""
    r = Mark("Stagger", loop=120, on=27, off=24)
    rx, rz, y0 = 33, 27, 25
    big, small = five(D.LIGHT, 11), five(D.LIGHT, 9)
    for i in range(6):
        s = i / 6.0

        def at(t, s=s):
            a = TAU * (t + s)
            return rx * math.cos(a), y0 + 7 * math.sin(a + 0.6) + 2.5 * math.sin(2 * TAU * (t + s)), rz * math.sin(a)
        if i % 2:
            e = (13, 11, 12) if i != 3 else (10, 9, 11)
            r.blocks([lump(e, 4 + i, ROCK, base=0.50)], at, turn=lambda t, i=i: q_mul(q_axis("y", 360 * (2 * t) + 50 * i), q_axis("x", 360 * t)), late=0.05 * i, pop=1.4, comes=(0, -28, 0), off=lambda k, at=at, i=i: fall(at, i, k))
        else:
            r.flat(big if i != 2 else small, at, k=1.35, late=0.05 * i, pop=1.7, comes=(0, -28, 0), size=lambda t, s=s: 0.93 + 0.07 * math.cos(TAU * (3 * t + s)),
                   turn=lambda t, s=s: q_mul(LEAN, q_axis("z", 13 * math.sin(TAU * (2 * t + s)))), off=lambda k, at=at, i=i: fall(at, i, k, LEAN))
    d = D.Ink(72, 72)                                       # the track: three tails of dust behind the stars
    for i in range(3):
        a = TAU * i / 3
        d.crescent((36, 36), 33, 33, 0.0, a, a + TAU / 3 * 0.80, 0, 1, 5.5, peak=0.82, heat=4, salt=9 + i, strand=1.6, worn=0.10)
    d.contour(1, 0)
    r.flat(pics(d, D.LIGHT), still(0, y0 - 1, 0), k=1.0, rest=LIE, both=True, turn=lambda t: q_mul(q_mul(q_axis("z", 5), q_axis("x", 12)), q_mul(q_axis("y", -360 * t), LIE)), late=0.15, pop=1.5, goes=(0, 8, 0))
    flare_on(r, D.LIGHT, (0, 12, 16))
    return r


def dazzle(body):
    """Dazzle: the glare it looked into still stands behind its head, twelve rays of brass and gold that turn slowly and flicker, and
    spots of it swim before its eyes."""
    r = Mark("Dazzle", loop=144, on=27, off=24)
    n = 12
    deep = -15.0                                            # behind the head, along the line the eye looks
    a0 = math.radians(P.TILT)
    base = np.array((0, 4 + deep * math.sin(a0), deep * math.cos(a0)))
    for i in range(n):
        long_ = i % 2 == 0
        size, near = ((9, 21, 6), 25) if long_ else ((7, 12, 5), 27)
        tip = (6, 6, 5) if long_ else (5, 5, 4)
        parts = [Box((0, near + size[1] / 2.0, 0), size, matter(size, BRASS, 3, base=0.46, rise=0.42, planes=(6.0, 0.05), rim=0.26, grain=0.02, lift=0.24), None, True),
                 Box((0, near + size[1] + 1, 0), tip, matter(tip, BRASS, 9, base=0.70, rise=0.1, planes=None, rim=0.24, lift=0.18), q_axis("z", 45), True)]
        turn = lambda t, i=i: q_mul(LEAN, q_axis("z", -(360.0 * i / n + 60 * t)))

        def on(k, t, turn=turn):
            out = (min(1.0, k / 0.38) ** 0.6 * 1.34 if k < 0.38 else 1.34 - 0.34 * (1 - (1 - (k - 0.38) / 0.62) ** 2))
            return tuple(base), turn(t), max(0.02, out), True

        def off(k, turn=turn):
            q = turn(0.0)
            d = B.q_to_mat(q)[:3, :3] @ np.array((0, 1.0, 0))
            return tuple(base + d * 34 * k), q, max(0.02, 1 - k ** 1.4), k < 0.96
        r.blocks(parts, lambda t: tuple(base), turn=turn, size=lambda t, i=i: 1 + 0.055 * math.sin(TAU * (2 * t + (i % 2) * 0.5)), on=on, off=off, flash=lambda t, i=i: ((3 * t + (i * 5 % n) / float(n)) % 1.0) < 0.16)
    d = D.Ink(66, 66)                                       # the ring they stand on
    rr = np.hypot(d.X - 33, d.Y - 33)
    d.lay((rr <= 27) & (rr > 21.4), 1)
    d.lay((rr <= 26) & (rr > 22.4), 3)
    d.lay((rr <= 26) & (rr > 24.2) & (d.X + d.Y < 70), 4)
    r.flat(pics(d, BRASS), lambda t: tuple(base * 1.02), k=1.0, pop=1.4)
    spot = glint(D.LIGHT, 8, 1.7)
    for i, (x, y) in enumerate(((-9, 5), (8, 9), (1, -5))):
        s = i / 3.0
        r.flat(spot, still(x, y, 21), k=1.4, size=lambda t, s=s: max(0.02, math.sin(math.pi * min(1.0, ((2 * t + s) % 1.0) / 0.34))), shown=lambda t, s=s: ((2 * t + s) % 1.0) < 0.34, late=0.4,
               turn=lambda t, s=s: q_mul(LEAN, q_axis("z", 60 * ((2 * t + s) % 1.0))))
    flare_on(r, D.LIGHT, (0, 2, 24))
    return r


def wind_paint(size, seed, q, ramp=D.STORM):
    """A stretch of a ribbon of wind: strands that run along it, pale on its upper edge, dark at its lower, frayed there."""
    w_, h_, _d = size

    def paint(face, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        if face != "front":
            return np.dstack([tones(ramp, np.full((h, w), 0.80)), np.full((h, w), 255.0)]).round().astype(np.uint8)
        v = i / float(max(1, h - 1))                                                    # 0 its upper edge, 1 its lower
        row = np.floor(i / 2.0)
        strand = D._hash(row, seed // 16, 3)
        value = 0.66 - 0.52 * v + 0.20 * (strand - 0.5) + 0.10 * q
        value = np.where(i < 2, 0.90 - 0.10 * i, value)
        gone = (D._hash(np.floor((j + 3 * row) / 6.0) + seed, row, 9) < np.clip(1.4 * v - 0.66, 0, 0.70)) & (i > 1)
        return np.dstack([tones(ramp, np.round(np.clip(value, 0.06, 1) * 14) / 14), np.where(gone, 0.0, 255.0)]).round().astype(np.uint8)
    return paint


def buffet(body):
    """Buffet: two ribbons of wind wind round its body, one from its feet and one from its chest, with leaves caught in them."""
    r = Mark("Buffet", loop=108, on=27, off=24)
    long = body is BEAST
    segs = 10
    rx, rz = ((body[0] + 0.20) * PX, (body[1] + 0.20) * PX) if not long else (74, 42)
    arc, most = 0.66, 29 if not long else 24                # of a turn; how tall a ribbon is where it is widest

    def way(w, a):
        """Where a ribbon runs: round him, and up and down as it goes."""
        return np.array((rx * math.cos(a), (30 if w else 68) * (1 if not long else 0.80) + (17 if not long else 11) * math.sin(a + (0.4 if w else 2.6)), rz * math.sin(a)))
    for w in range(2):
        for j in range(segs):
            q = j / float(segs - 1)                         # 0 its tail, 1 its head
            tall = max(3, int(round(most * (0.16 + 0.84 * math.sin(math.pi * min(1.0, 0.10 + 0.86 * q)) ** 0.8) * (0.55 + 0.45 * q))))
            step = TAU * arc / segs
            size = (int(math.ceil(step * (rx + rz) / 2 * 1.13)) + 2, tall, 2)
            angle = lambda t, q=q, w=w: -TAU * (t + 0.5 * w) - TAU * arc * (q - 0.5)

            def turn(t, angle=angle, w=w):
                """Along the ribbon's own way there."""
                a = angle(t)
                v = way(w, a + 0.06) - way(w, a - 0.06)
                v /= np.linalg.norm(v)
                return q_mul(q_axis("y", math.degrees(math.atan2(-v[2], v[0]))), q_axis("z", math.degrees(math.asin(max(-1.0, min(1.0, v[1]))))))

            def on(k, t, angle=angle, turn=turn, q=q, w=w):
                m = min(1.0, max(0.0, (k - 0.25 * (1 - q)) / 0.62))
                x, y, z = way(w, angle(t))
                wider = 1 + 0.55 * (1 - m) ** 2
                return (x * wider, y - 46 * (1 - D.out(m, 2.2)), z * wider), turn(t), (1, max(0.02, D.out(m, 2)), 1), m > 0.01

            def off(k, angle=angle, turn=turn, q=q, w=w):
                x, y, z = way(w, angle(k * 0.22))
                return (x * (1 + 0.9 * k), y + 52 * k * k, z * (1 + 0.9 * k)), turn(k * 0.22), (1, max(0.02, 1 - k / (0.55 + 0.4 * q)), 1), k < 0.55 + 0.4 * q
            r.blocks([Box((0, 0, 0), size, wind_paint(size, 16 * w + j, q), None, False, True, ("front", "top"))], lambda t, angle=angle, w=w: tuple(way(w, angle(t))), turn=turn, on=on, off=off)
    for i in range(4):                                      # leaves, folded along their middle
        s, high = i / 4.0, (24, 60, 40, 82)[i] * (0.72 if long else 1)
        half = lambda seed, base: matter((13, 2, 5), LEAFS, seed, base=base, rim=0.2, planes=None, rise=0, cut=leaf_cut)
        leaf = [Box((0, 0.8, 2.2), (13, 2, 5), half(3, 0.50), q_axis("x", 24)), Box((0, 0.8, -2.2), (13, 2, 5), half(8, 0.34), q_mul(q_axis("x", -24), q_axis("y", 180)))]
        r.blocks(leaf, lambda t, s=s, high=high: (1.16 * rx * math.cos(-TAU * (t + s)), high + 9 * math.sin(TAU * (2 * t + s)), 1.16 * rz * math.sin(-TAU * (t + s))),
                 turn=lambda t, s=s: q_mul(q_axis("y", 360 * (t + s)), q_mul(q_axis("x", 360 * 2 * t + 90 * s), q_axis("z", 40 * math.sin(TAU * (t + s))))), late=0.25, goes=(0, 60, 0))
    return r


def leaf_cut(face, w, h):
    """Half a leaf, its straight side the stalk."""
    i, j = np.mgrid[0:h, 0:w]
    if face not in ("top", "bottom"):
        return np.zeros((h, w), bool)
    u = np.abs((j + 0.5) / w - 0.46) / 0.54
    return (i + 0.5) / h > 1.02 * (1 - u ** 1.6)


# word -> who builds it, where it is worn (feet, head, body), whether a long body has its own
WORN = {
    "burn": (burn, "feet", True), "deep burn": (deep_burn, "feet", True), "chill": (chill, "feet", True), "numb": (numb, "feet", True), "stagger": (stagger, "head", False), "dazzled": (dazzle, "head", False),
    "buffet": (buffet, "feet", True),
}
