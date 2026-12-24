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
        self.own = None                                     # (a block alone) how the block itself is turned in its piece
        self.play, self.draw = g("play"), g("draw")         # (Play) play(f): place, turn, size, shown at a frame of its one clip; draw(f): which of its drawings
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
        if len(parts) == 1 and not any(parts[0].at):        # a block alone is a node, not two: many of these stand at once
            b, name = parts[0], "B%d" % self.n
            s = Shape("box", b.size, painter=b.paint, shading="fullbright" if b.glow else "flat", faces=list(b.faces), frames=2 if b.two else 1)
            self.lift.add(Node(name, rot=b.rot, shape=s))
            self._share(s, (id(b.paint), b.size, b.two, tuple(b.faces)))
            p = Piece(name, [name], 1, dict(how, at=at))
            p.two, p.rest, p.own = [name] if b.two else [], b.rot, b.rot
            self.pieces.append(p)
            return p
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

    def write(self, a, p, pos, rot, big, seen):
        """A piece's places, turns, sizes and whether it shows, sampled frame by frame: as the few keys that say the same."""
        for f, v in keys(pos, 0.22):
            a.pos(p.name, f, v, smooth=False)
        turns = keys(rot, 0.9)
        if p.turn or len(turns) > 2 or any(abs(x - y) > 1e-6 for _f, t_ in turns for x, y in zip(t_, getattr(p, "rest", B.QI))):
            for f, v in turns:
                a.rot(p.name, f, v, smooth=False)
        sizes = keys(big, 0.012)
        if len(sizes) > 2 or any(abs(v - 1) > 1e-6 for _f, t_ in sizes for v in t_):
            for s in p.parts:
                own = self.rest_at[s]
                for f, v in sizes:
                    a.stretch(s, f, v, smooth=False)
                    if s != p.name and any(abs(x) > 1e-6 for x in own):                # a group's blocks draw in toward its middle as they shrink
                        a.pos(s, f, tuple(float(o * (b - 1)) for o, b in zip(own, v)), smooth=False)
        last = None
        for f, there in seen:
            if there != last:
                for s in p.parts:
                    a.visible(s, f, bool(there))
                last = there

    @staticmethod
    def small(a):
        """As JSON, its numbers no finer than anybody sees."""
        j = a.to_json()
        for tr in j["nodeAnimations"].values():
            for ch, places in (("position", 2), ("shapeStretch", 3), ("orientation", 4)):
                for one in tr[ch]:
                    one["delta"] = {k: round(v, places) for k, v in one["delta"].items()}
        return j

    now = 1

    def clip(self, kind, count=0):
        length, self.now = self.long[kind], max(1, count)   # (now: of how many of it this clip is, for what stands otherwise by its count)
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
                q = tuple(float(v) for v in B.q_norm(q_mul(q, p.own) if p.own and q is not p.rest else q))
                if rot and sum(x * y for x, y in zip(rot[-1][1], q)) < 0:
                    q = tuple(-v for v in q)
                pos.append((f, tuple(float(v) for v in at)))
                rot.append((f, q))
                big.append((f, tuple(float(v) for v in size)))
                seen.append((f, there))
            if kind == "Loop":                              # it closes
                pos[-1], big[-1] = (length, pos[0][1]), (length, big[0][1])
                rot[-1] = (length, rot[0][1] if sum(x * y for x, y in zip(rot[-2][1], rot[0][1])) >= 0 else tuple(-v for v in rot[0][1]))
            self.write(a, p, pos, rot, big, seen)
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
        return self.small(a)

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
        band = (deep - cool) * 34.0 / w - 6.5 * np.clip(v - 0.30, 0, 1)                  # how far in from the edge, less the higher it is
        level = np.select([(band > 9.4) & (v < 0.16), (band > 6.4) & (v < 0.46), band > 2.6, band > 0.2], [5, 4, 3, 2], 1)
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


def flash(ramp, r=16, points=9, salt=3):
    """The instant something bursts: a star of thin rays, no two alike, pale in its heart."""
    w = 2 * r + 4
    c = w / 2.0
    d = D.Ink(w, w)
    whole = d.star(c, c, points, r, r * 0.34, 0.3, 1.7, 0.42, salt)
    d.lay(whole, 3)
    d.lay(d.star(c, c, points, r * 0.80, r * 0.28, 0.3, 1.7, 0.42, salt), 4)
    d.lay(d.star(c, c, points, r * 0.56, r * 0.20, 0.3, 1.7, 0.42, salt), 6)
    d.contour(1, 0, over=whole)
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


# ------------------------------------------------------------------------------------------------ whose turn, at whom, and what is coming
RED_GOLD = ["#3a0a0c", "#8c1a14", "#d63c1c", "#ff7a24", "#ffb03a", "#ffdc80", "#fff8dc"]
SKY = ["#0d1f4a", "#1c4a9c", "#2f86dc", "#6cc0f6", "#b4e4ff", "#ecf9ff", "#ffffff"]


def rim(body, share, turn):
    """A place on the round at a body's feet, so far out, and how a block that lies along it there is turned."""
    a = TAU * turn
    x, z = (52 * share, 52 * share) if body is PERSON else (118 * share, 58 * share)
    return (x * math.cos(a), z * math.sin(a)), math.degrees(math.atan2(z * math.cos(a), -x * math.sin(a)))


def turn_ring(body):
    """Whose turn it is: a thin ring of gold at its feet, cut in blocks, four of them set on their corners, that goes round slowly; a gleam runs along it."""
    r = Mark("Turn", loop=144, on=20, off=14)
    n = 20 if body is PERSON else 28
    bar, stone = (14, 3, 5), (10, 5, 10)
    for i in range(n):
        corner = i % (n // 4) == 0
        size = stone if corner else bar
        paint = matter(size, BRASS, 3, base=0.34 if corner else 0.22, rise=0.05, planes=None, rim=0.26, grain=0.03, lift=0.34)

        def at(t, i=i, far=1.0):
            (x, z), _w = rim(body, far, i / float(n) + 0.25 * t)
            return x, 2.2, z

        def turn(t, i=i, corner=corner):
            _at, way = rim(body, 1.0, i / float(n) + 0.25 * t)
            return q_axis("y", -way + (45 if corner else 0))

        def on(k, t, i=i, at=at, turn=turn):                # from outside, one after another, a little too far in, and home
            m = min(1.0, max(0.0, (k - 0.25 * ((i * 7) % n) / n) / 0.62))
            return at(t, far=1 + 0.75 * (1 - m) ** 2 - 0.07 * math.sin(math.pi * m) * (m > 0.5)), turn(t), min(1.0, 0.2 + m * 1.2), m > 0
        r.blocks([Box((0, 0, 0), size, paint, None, True, True)], at, turn=turn, on=on, off=lambda k, at=at, turn=turn: (tuple(np.array(at(0.0)) + (0, -5 * k, 0)), turn(0.0), 1 - k, k < 0.97),
                 flash=lambda t, i=i: ((2 * t - i / float(n)) % 1.0) < 0.10)
    return r


def aimed_with(name, ramp):
    r = Mark(name, loop=96, on=18, off=12)
    how = dict(planes=(6.0, 0.13), rise=0.16, rim=0.36, grain=0.01, lift=0.20)
    gem = lambda s, seed, base: matter(s, ramp, seed, base=base, **how)
    corner = q_mul(q_axis("x", 35.26), q_axis("z", 45))
    parts = [Box((0, 0, 0), (19, 13, 19), gem((19, 13, 19), 3, 0.36), None, True), Box((0, -8, 0), (15, 15, 15), gem((15, 15, 15), 4, 0.32), corner, True), Box((0, -18, 0), (8, 8, 8), gem((8, 8, 8), 5, 0.42), corner, True),
             Box((0, 9, 0), (12, 6, 12), gem((12, 6, 12), 6, 0.42), None, True)]
    y0 = 54
    r.blocks(parts, lambda t: (0, y0 + 5 * math.sin(TAU * t), 0), turn=lambda t: q_axis("y", 360 * t + 20), late=0.0, rises=0.40, pop=1.45, comes=(0, 66, 0), goes=(0, -20, 0), flash=lambda t: (2 * t) % 1.0 < 0.12)
    d = D.Ink(40, 40)                                       # a small round about it that opens as it comes
    rr = np.hypot(d.X - 20, d.Y - 20)
    d.lay((rr < 18.5) & (rr > 15.5) & (np.abs(d.turn(20, 20) * 4 % 1.0 - 0.5) < 0.36), 4)
    d.contour(1, 0)
    r.flat(pics(d, ramp), lambda t: (0, y0 - 2 + 5 * math.sin(TAU * t), 0), k=1.0, rest=LIE, both=True, turn=lambda t: q_mul(q_axis("y", -90 * t), LIE), late=0.2, pop=2.0)
    return r


def aimed(body):
    """Whom a blow is aimed at, one of the others: a cut gem, red and gold, hangs over it, turns and bobs."""
    return aimed_with("Aimed", RED_GOLD)


def aimed_friend(body):
    """Whom a move is aimed at, one of the band: the same gem, blue and white."""
    return aimed_with("Aimed_Friend", SKY)


def warned(body):
    """A told blow will reach it: a rim of red gold on the ground about its feet, its teeth turned inward. It tightens with every turn that goes
    by (the first three counts), and in the last half second before the blow it goes white and shakes, its teeth flickering between red and white
    (the fourth; the fifth is the same standing still, for a player with motion reduced)."""
    r = Mark("Warned", loop=96, on=24, off=16, steps=5)
    n = 24 if body is PERSON else 32
    far = {1: 1.46, 2: 1.28, 3: 1.12, 4: 1.0, 5: 1.0}
    bar, tooth = (14 if body is PERSON else 17, 4, 5), (14, 5, 14)
    for i in range(n):
        teeth = i % 3 == 0
        size = tooth if teeth else bar
        paint = matter(size, RED_GOLD, 3, base=0.30 if teeth else 0.18, rise=0.05, planes=None, rim=0.26, grain=0.03, lift=0.62)

        def at(t, i=i, teeth=teeth, more=1.0):
            beat = 0.030 * math.sin(TAU * t) if r.now < 4 else 0.035 * math.sin(TAU * 6 * t) if r.now == 4 else 0.0
            share = far[r.now] * (1 + beat) * more * (0.88 if teeth else 1.0)
            (x, z), _w = rim(body, share, i / float(n) - (0.125 * t if r.now < 4 else 0))
            return x, 2.4 + (0.9 if teeth else 0), z

        def turn(t, i=i, teeth=teeth):
            _at, way = rim(body, 1.0, i / float(n) - (0.125 * t if r.now < 4 else 0))
            return q_axis("y", -way + (45 if teeth else 0))

        def on(k, t, i=i, at=at, turn=turn, teeth=teeth):
            m = min(1.0, k / 0.72)
            return at(t, more=1 + 0.9 * (1 - m) ** 2 - 0.08 * math.sin(math.pi * m) * (m > 0.5)), turn(t), min(1.0, 0.3 + m) * np.array((1 if teeth else far[1], 1, 1)), k > 0.03
        r.blocks([Box((0, 0, 0), size, paint, None, True, True)], at, turn=turn, on=on, size=None if teeth else lambda t: (far[r.now], 1, 1),
                 off=lambda k, at=at, turn=turn: (tuple(np.array(at(0.0, more=1 - 0.55 * k)) + (0, -3 * k, 0)), turn(0.0), 1 - k ** 1.5, k < 0.97), flash=lambda t, i=i, teeth=teeth: r.now >= 4 and not teeth or teeth and (r.now == 4 and (8 * t) % 1.0 < 0.5 or r.now < 4 and t < 0.14))
    return r


def winding(body):
    """It winds a great blow up: a crown of red gold fangs stands up about its feet and leans outward, and sparks are drawn in to it out of the
    air; on its own turn (the second count) they come quickly and the fangs beat."""
    r = Mark("Winding", loop=96, on=24, off=16, steps=2)
    n = 9 if body is PERSON else 11
    fang = lambda s, seed, base: matter(s, RED_GOLD, seed, base=base, rise=0.34, planes=(7.0, 0.10), rim=0.30, grain=0.02, lift=0.24)
    parts = [Box((0, 13, 0), (12, 26, 9), fang((12, 26, 9), 5, 0.26), None, True), Box((0, 29, 0), (8, 9, 6), fang((8, 9, 6), 6, 0.46), None, True), Box((0, 35, 0), (6, 6, 5), fang((6, 6, 5), 7, 0.56), q_axis("z", 45), True)]
    for i in range(n):
        def at(t, i=i):
            (x, z), _w = rim(body, 0.92, i / float(n) + 0.02)
            return x, -2, z

        def turn(t, i=i):
            (x, z), _w = rim(body, 1.0, i / float(n) + 0.02)
            q = math.sin(TAU * ((3 if r.now == 2 else 1) * t))
            return q_mul(q_axis("y", math.degrees(math.atan2(x, z))), q_axis("x", 38 + (4 if r.now == 1 else 9) * q))
        r.blocks(parts, at, turn=turn, late=0.04 * i, pop=1.35, comes=(0, -26, 0), goes=(0, -30, 0), size=lambda t: 1 + (0.03 if r.now == 1 else 0.10) * math.sin(TAU * ((3 if r.now == 2 else 1) * t)),
                 flash=lambda t, i=i: r.now == 2 and (3 * t) % 1.0 < 0.5 or r.now == 1 and ((t - i / float(n)) % 1.0) < 0.12)
    high = 1.0 if body is PERSON else 0.72
    for i in range(8):
        s = i / 8.0
        e = 6 - i % 3
        paint = matter((e, e, e), RED_GOLD, 40, base=0.50, rise=0, planes=None, rim=0.2)

        def at(t, s=s, i=i):
            g = ((2 if r.now == 2 else 1) * t + s) % 1.0
            (x, z), _w = rim(body, 1.60 * (1 - g) ** 0.8 + 0.12, 0.618 * i + 0.55 * g)
            return x, (16 + 52 * g ** 1.3) * high, z
        r.blocks([Box((0, 0, 0), (e, e, e), paint)], at, turn=lambda t, s=s: q_mul(q_axis("y", 720 * t), q_axis("x", 45)), size=lambda t, s=s: (lambda g: max(0.02, min(1.0, 5 * g, 4 * (1 - g))))(((2 if r.now == 2 else 1) * t + s) % 1.0), late=0.2)
    return r


def dizzy(body):
    """Dizzy: a coil of gold blocks turns over its head, tilted, and two stars reel round it."""
    r = Mark("Dizzy", loop=108, on=27, off=24)
    tilt = q_mul(q_axis("x", 24), q_axis("z", -8))
    m = B.q_to_mat(tilt)[:3, :3]
    n = 20
    for i in range(n):
        q = i / float(n - 1)
        rad, a0 = 4 + 25 * q ** 0.8, TAU * 1.75 * q ** 0.72
        size = (round(8 + 4 * q), round(5 + 2 * q), round(5 + 3 * q))
        paint = matter(size, BRASS, 3, base=0.24 + 0.14 * q, rise=0.06, planes=None, rim=0.28, grain=0.03, lift=0.22)

        def at(t, rad=rad, a0=a0):
            a = a0 + TAU * t
            return tuple(m @ np.array((rad * math.cos(a), 0, rad * math.sin(a))) + (0, 34 + 2 * math.sin(TAU * t), 0))
        r.blocks([Box((0, 0, 0), size, paint, None, True, True)], at, turn=lambda t, a0=a0: q_mul(tilt, q_axis("y", -math.degrees(a0 + TAU * t) - 90)), late=0.03 * i, pop=1.4, comes=(0, -20, 0), off=lambda k, at=at, i=i: fall(at, i, k),
                 flash=lambda t, q=q: ((2 * t - q) % 1.0) < 0.12)
    star_ = five(D.LIGHT, 9)
    for i in range(2):
        def at(t, i=i):
            a = -TAU * (2 * t + 0.5 * i)
            return 40 * math.cos(a), 30 + 9 * math.sin(a + 0.8), 32 * math.sin(a)
        r.flat(star_, at, k=1.35, late=0.2, pop=1.8, turn=lambda t, i=i: q_mul(LEAN, q_axis("z", 16 * math.sin(TAU * (2 * t + 0.5 * i)))), off=lambda k, at=at, i=i: fall(at, i + 20, k, LEAN))
    return r


# ------------------------------------------------------------------------------------------------ the rest of what is on somebody
BLOOD = ["#1c0409", "#4a0a14", "#861422", "#c42433", "#ee5a50", "#ffa58a", "#ffe6d0"]
BRIAR = ["#0d0f0a", "#1f2616", "#37421f", "#586028", "#87823c", "#bcaa60", "#ece0a6"]
ASH = ["#141114", "#2b272c", "#4a454b", "#6d676c", "#948d8f", "#bdb6b4", "#e6e0da"]
MISTY = ["#2c3a52", "#4e6080", "#7c90ae", "#a6b8ce", "#c8d5e2", "#e6eef4", "#ffffff"]
ROSE = ["#2c0616", "#6d0f2c", "#b51f45", "#e64a66", "#ff8a94", "#ffc4c0", "#fff0e8"]


def bank(ramp, w=62, h=30, salt=3, frames=3, tones_=(3, 2, 4)):
    """A bank of mist: a long low heap of soft lumps, lit from the upper left, drawn out thin at both ends, with a gap of air low in it."""
    out = []
    for n in range(frames):
        d = D.Ink(w, h)
        lumps = []
        for i in range(11):
            q = i / 10.0
            r = (2.4 + h * 0.235 * math.sin(math.pi * q) ** 0.8 * D.rnd(i, salt, 0.72, 1.06)) * (1 + 0.07 * math.sin(TAU * (n / float(frames) + 0.37 * i)))
            lumps.append((7 + (w - 14) * q, h - 6 - r * 0.72 - 3 * D.rnd(i, salt + 1) + 0.9 * math.sin(TAU * (n / float(frames) + 0.23 * i)), r))
        for x, y, r in lumps:
            d.contour(1, 0, over=d.disc(x, y, r, 0.9))
            d.lay(d.disc(x, y, r, 0.9), tones_[1])
        for x, y, r in lumps:
            d.lay(d.disc(x - 0.20 * r, y - 0.26 * r, r * 0.80, 0.9), tones_[0])
        for x, y, r in lumps:
            if r > 5:
                d.lay(d.disc(x - 0.34 * r, y - 0.42 * r, r * 0.42, 0.8), tones_[2])
        for j in range(3):                                  # threads that trail off under it
            y = h - 3 - 2 * j
            x0, long_ = 6 + 14 * D.rnd(j, salt + 7) + 6 * j, 18 + 16 * D.rnd(j, salt + 8)
            d.under(d.stroke(x0, y, x0 + long_, y, 0.9, 0.4), tones_[1])
        out.append(pics(d, ramp))
    return out


def speckle(ramp, w=64, h=38, salt=3, frames=3, share=0.62):
    """A cloud of dust fine as flour: grains, close together in its middle and few at its edge, the light on its upper left."""
    out = []
    for n in range(frames):
        d = D.Ink(w, h)
        u, v = (d.X - w / 2) / (w / 2 - 2), (d.Y - h * 0.56) / (h * 0.44 - 1)
        x, y = np.floor(d.X / 2), np.floor(d.Y / 2)           # grains two pixels large
        deep = 1 - np.hypot(u, v) * (1 + 0.5 * (D.noise(d.X, d.Y, 9.0, salt) - 0.5))
        roll = D._hash(x + 7 * n * (y % 2), y, salt + 1 + n)
        lump = D.noise(d.X + 3 * n, d.Y, 8.0, salt + 4)
        d.lay((roll < share * np.clip(deep * 1.9, 0, 1) ** 0.8) & (deep > 0), np.where(lump - 0.5 * v > 0.62, 4, np.where(lump - 0.5 * v > 0.34, 3, 2)))
        if share > 0.45:
            d.under((deep > 0.40) & (lump > 0.30), 1)
        out.append(pics(d, ramp))
    return out


def marked(body):
    """Marked: a hunter has it for his prey; the print of a paw in crimson hangs over its head, and beats."""
    r = Mark("Marked", loop=108, on=24, off=24)
    red = lambda s, seed, base=0.36: matter(s, BLOOD, seed, base=base, planes=(7.0, 0.08), rise=0.16, rim=0.36, grain=0.02, lift=0.22)
    y0, beat = 52, lambda t: 1 + 0.10 * max(0.0, math.sin(TAU * 2 * t)) ** 3
    swing = lambda t: q_mul(q_axis("y", 16 * math.sin(TAU * t)), LEAN)
    pad = [Box((0, -5, 0), (24, 13, 9), red((24, 13, 9), 3), None, True), Box((0, 4, 0), (15, 9, 10), red((15, 9, 10), 4, 0.42), None, True), Box((-9, -11, 0), (7, 6, 8), red((7, 6, 8), 5, 0.30), None, True), Box((9, -11, 0), (7, 6, 8), red((7, 6, 8), 5, 0.30), None, True)]
    r.blocks(pad, lambda t: (0, y0, 0), turn=swing, size=beat, rises=0.4, pop=1.5, comes=(0, 30, 14), flash=lambda t: (2 * t) % 1.0 < 0.14, off=lambda k: fall(lambda t: (0, y0, 0), 3, k, LEAN))
    m = B.q_to_mat(LEAN)[:3, :3]
    for i, (x, y, tilt) in enumerate(((-17, 8, 18), (-6.5, 16, 6), (6.5, 16, -6), (17, 8, -18))):
        size = (8, 12, 8)
        at = lambda t, x=x, y=y: tuple(B.q_to_mat(q_axis("y", 16 * math.sin(TAU * t)))[:3, :3] @ (m @ np.array((x, y, 0.0)) * beat(t)) + (0, y0, 0))
        r.blocks([Box((0, 0, 0), size, red(size, 7 + i % 2, 0.42), None, True)], at, turn=lambda t, tilt=tilt: q_mul(swing(t), q_axis("z", tilt)), size=beat, late=0.16 + 0.09 * i, rises=0.4, pop=1.6, comes=(0, 26, 12), flash=lambda t: (2 * t) % 1.0 < 0.14,
                 off=lambda k, at=at, i=i: fall(at, 8 + i, k, LEAN))
    return r


def target(body):
    """A target of three rings, painted boards bound together, hangs on its body; each shot knocks the outer one off."""
    r = Mark("Target", loop=120, on=27, off=24, steps=3)
    r.first = 3
    paint = lambda s, ramp, seed, base: matter(s, ramp, seed, base=base, planes=(5.0, 0.07), rise=0.10, rim=0.30, grain=0.06)
    bones = ["#2a2018", "#5e5040", "#94836a", "#c4b396", "#e6dabe", "#f8f0dc", "#ffffff"]
    sway = lambda t: q_mul(LEAN, q_axis("z", 3 * math.sin(TAU * t)))
    for least, ramp, base, far, size, deep in ((3, BLOOD, 0.40, 23.5, (20, 9, 5), 0), (2, bones, 0.50, 14.5, (13, 9, 6), 1.5), (1, BLOOD, 0.44, 0, (12, 12, 8), 3)):
        if far:
            parts = [Box((far * math.cos(TAU * j / 8), far * math.sin(TAU * j / 8), deep), size, paint(size, ramp, 3 + j % 3, base), q_axis("z", 360 * j / 8.0 + 90), False, False) for j in range(8)]
        else:
            parts = [Box((0, 0, deep), size, paint(size, ramp, 5, base), None, False, False), Box((0, 0, deep), (16, 7, 7), paint((16, 7, 7), ramp, 6, base), None, False, False), Box((0, 0, deep), (7, 16, 7), paint((7, 16, 7), ramp, 6, base), None, False, False), Box((0, 0, deep + 4), (6, 6, 3), matter((6, 6, 3), D.LIGHT, 3, base=0.5), None, False, False)]
        r.blocks(parts, lambda t: (0, 1.0 * math.sin(TAU * t), 2), turn=sway, late=0.14 * (3 - least), rises=0.4, pop=1.35, comes=(0, 0, 40), least=least, off=lambda k, least=least: fall(lambda t: (0, 0, 2), least, k, LEAN))
    return r


def charge(body):
    """A charge that waits on a body, in three sizes: a black iron ball with fire in its seams and a fuse that spits; the more it has, the larger and the hotter."""
    r = Mark("Charge", loop=96, on=24, off=18, steps=3)
    for step, big in ((1, 19), (2, 25), (3, 32)):
        a, b = big, round(big * 0.78)
        crust = lambda s, seed, step=step: matter(s, COAL, seed, base=0.20 + 0.03 * step, planes=(6.0, 0.08), rim=0.24, grain=0.05, glow=(D.HOT, 9.0 - step, 0.030 + 0.016 * step, 0.24, 0.72))
        parts = [Box((0, 0, 0), s, crust(s, 3 + j), None, False) for j, s in enumerate(((a, b, b), (b, a, b - 2), (b - 2, b - 2, a)))]
        parts.append(Box((0, a / 2.0 + 2, 0), (9, 6, 9), matter((9, 6, 9), IRON, 4, base=0.46, rim=0.4), None, False, False))
        parts.append(Box((3, a / 2.0 + 8, 0), (3, 8, 3), matter((3, 8, 3), WOOD, 4, base=0.6), q_axis("z", -24), False, False))
        quick = (1, 2, 4)[step - 1]
        r.blocks(parts, still(0, -2, big / 2.0 - 8), turn=lambda t, step=step, quick=quick: q_mul(LEAN, q_axis("z", 2.5 * step * math.sin(TAU * quick * t))), size=lambda t, step=step, quick=quick: 1 + (0.02, 0.05, 0.09)[step - 1] * math.sin(TAU * quick * t), pop=1.35, rises=0.4, comes=(0, 40, 10), least=step, most=step)
        spark = glint(D.HOT, 7 + step, 1.5)
        tip = tuple(np.array((6, big / 2.0 + 10, big / 2.0 - 8)))
        r.flat(spark, lambda t, tip=tip: tip, k=1.5, turn=lambda t: q_mul(LEAN, q_axis("z", 90 * ((6 * t) % 1.0))), size=lambda t: 0.75 + 0.35 * math.sin(TAU * 8 * t), late=0.15, least=step, most=step)
    return r


def thorns(body):
    """Thorns: brambles as thick as a wrist arch out of the ground all round its feet, one over the next, long pale thorns on them; now and then one shivers."""
    r = Mark("Thorns", loop=132, on=27, off=24)
    long = body is BEAST
    n = 7 if long else 6
    cane = lambda s, seed, base: matter(s, BRIAR, seed, base=base, planes=(5.0, 0.12), rise=0.12, rim=0.30, grain=0.06, sides=1.1)
    spike = lambda s: matter(s, BLOOD, 4, base=0.34, planes=None, rise=0.30, rim=0.30, grain=0.02)
    for i in range(n):
        a0, a1 = TAU * (i - 0.10) / n + 0.3, TAU * (i + 1.12) / n + 0.3        # it goes in and comes out of the ground on the round about its feet
        high = (36, 26, 31)[i % 3]
        at = lambda q, a0=a0, a1=a1, high=high, i=i: np.array((W.oval(body, 1.02 + 0.10 * (i % 2) + 0.16 * math.sin(math.pi * q), a0 + (a1 - a0) * q)[0], -5 + (high + 5) * math.sin(math.pi * q) ** 0.8, W.oval(body, 1.02 + 0.10 * (i % 2) + 0.16 * math.sin(math.pi * q), a0 + (a1 - a0) * q)[1]))
        mid = at(0.5) * (1, 0, 1)
        parts, steps = [], (0.0, 0.24, 0.5, 0.76, 1.0)
        for q0, q1 in zip(steps, steps[1:]):
            p0, p1 = at(q0), at(q1)
            d_ = p1 - p0
            far = float(np.linalg.norm(d_))
            wide = 10 if 0.2 < q0 < 0.7 else 9
            size = (round(far + 5), wide, wide)
            turn = q_mul(q_axis("y", -math.degrees(math.atan2(d_[2], d_[0]))), q_axis("z", math.degrees(math.asin(d_[1] / far))))
            parts.append(Box((p0 + p1) / 2 - mid, size, cane(size, 3 + int(4 * q0), 0.30 + 0.10 * q0), q_mul(turn, q_axis("x", 18 * i)), False, False))
        for q, up in ((0.26, 40), (0.5, 72), (0.74, 40)):      # thorns, out and up
            p0 = at(q)
            way = np.array((p0[0], 0, p0[2])) / max(1e-6, math.hypot(p0[0], p0[2]))
            turn = q_mul(q_axis("y", -math.degrees(math.atan2(way[2], way[0]))), q_axis("z", up))
            tip = B.q_to_mat(turn)[:3, :3] @ np.array((9.0, 0, 0))
            parts.append(Box(p0 - mid + tip, (15, 5, 5), spike((15, 5, 5)), q_mul(turn, q_axis("x", 45)), False))
        r.blocks(parts, still(*mid), turn=lambda t, i=i: q_axis("y", 2.2 * math.sin(TAU * 7 * t) * max(0.0, 1 - 9 * ((t - i / float(n)) % 1.0))), size=lambda t, i=i: 1 + 0.02 * math.sin(TAU * (t + 0.2 * i)), late=0.06 * i, rises=0.34, pop=1.18, comes=(0, -34, 0), goes=(0, -38, 0))
    return r


def wounds(body):
    """Blows that were stopped: shards of crimson glass hang in the air about it, their points toward it, one for each, up to six; they press nearer as it breathes."""
    r = Mark("Wounds", loop=120, on=24, off=24, steps=6)
    a, b = (body[0] + 0.62) * PX, (body[1] + 0.62) * PX
    red = lambda s, seed, base: matter(s, BLOOD, seed, base=base, planes=(6.0, 0.13), rise=0.08, rim=0.40, grain=0.015, lift=0.2)
    for i in range(6):
        q = TAU * (0.04, 0.45, 0.20, 0.88, 0.62, 0.33)[i]
        y = (92, 70, 38, 54, 104, 106)[i] * (1 if body is PERSON else 0.82)
        x, z = a * math.cos(q), b * math.sin(q)
        aim = q_mul(q_axis("y", -math.degrees(q)), q_axis("z", (-16, 12, 8, -8, 14, -10)[i]))
        parts = [Box((4, 0, 0), (24, 11, 9), red((24, 11, 9), 3 + i % 2, 0.34), q_axis("x", 45), True), Box((-13, 0, 0), (13, 7, 6), red((13, 7, 6), 5, 0.46), q_axis("x", 45), True), Box((-21, 0, 0), (6, 4, 4), red((6, 4, 4), 6, 0.62), q_axis("x", 45), True), Box((17, 0, 0), (6, 6, 6), red((6, 6, 6), 7, 0.28), q_axis("x", 20), True)]
        at = lambda t, x=x, y=y, z=z, i=i: (x * (1 + 0.045 * math.sin(TAU * (2 * t + i / 6.0))), y + 1.5 * math.sin(TAU * (t + i / 6.0)), z * (1 + 0.045 * math.sin(TAU * (2 * t + i / 6.0))))
        r.blocks(parts, at, turn=lambda t, aim=aim, i=i: q_mul(aim, q_axis("x", 20 * math.sin(TAU * (t + i / 6.0)))), pop=1.4, comes=(0.9 * x, 0, 0.9 * z), least=i + 1, off=lambda k, at=at, i=i, aim=aim: fall(at, i, k, aim), flash=lambda t, i=i: ((2 * t - i / 6.0) % 1.0) < 0.10)
    return r


def ash(body):
    """Ash: it lies in heaps about its feet, still red underneath, and flakes of it go on coming down past the body."""
    r = Mark("Ash", loop=144, on=30, off=24)
    long = body is BEAST
    for x, z, i in rim_places(body, 7 if long else 5, 0.92, 9, 0.5):
        size = [(26, 8, 21), (21, 10, 23), (24, 7, 18)][i % 3]
        top = (round(size[0] * 0.56), 6, round(size[2] * 0.58))
        r.blocks([Box((0, size[1] / 2.0 - 1, 0), size, matter(size, ASH, 3 + i % 3, base=0.40, planes=(6.0, 0.08), rise=0.10, rim=0.20, grain=0.08, glow=(D.HOT, 7.0, 0.030, 0.08, 0.34)), q_axis("y", 30 * i), False, True),
                  Box((2, size[1] + 1, -1), top, matter(top, ASH, 6 + i % 2, base=0.52, planes=(5.0, 0.07), rise=0.08, rim=0.18, grain=0.08), q_axis("y", 30 * i + 40), False, True)], still(x, -1, z), late=0.07 * i, pop=1.2, comes=(0, -14, 0), goes=(0, -14, 0))
    for i in range(8):
        x, z = W.oval(body, D.rnd(i, 26, 0.55, 1.25), TAU * (i + 0.4 * D.rnd(i, 27)) / 8 + 0.2)
        s, size = i / 8.0, (8 - i % 3, 2, 7 - i % 2)
        r.blocks([Box((0, 0, 0), size, matter(size, ASH, 3 + i % 2, base=0.46, planes=None, rise=0, rim=0.16))], lambda t, x=x, z=z, s=s: (x + 10 * math.sin(TAU * (t + s)), 112 - 104 * ((t + s) % 1.0), z + 5 * math.sin(TAU * (2 * t + s))),
                 turn=lambda t, s=s: q_mul(q_axis("y", 360 * (t + s)), q_axis("x", 38 * math.sin(TAU * (2 * t + s)))), size=lambda t, s=s: (lambda g: max(0.02, min(1.0, 7 * g, 7 * (1 - g))))((t + s) % 1.0), shown=lambda t, s=s: 0.01 < (t + s) % 1.0 < 0.98, late=0.25)
    return r


def mist(body):
    """Mist: banks of it roll slowly about the body, thick behind it and at its knees, a thin one before its chest; only the head stands clear."""
    r = Mark("Mist", loop=156, on=30, off=24)
    long = body is BEAST
    wide, thin = bank(MISTY, 74, 26, 3), bank(MISTY, 60, 20, 8, tones_=(3, 2, 4))
    a = 1.55 if long else 1.0
    places = [(-26 * a, 94, -26, 1.45, 0, wide), (24 * a, 78, -28, 1.55, 1, wide), (-34 * a, 46, 4, 1.35, 2, wide), (36 * a, 40, 2, 1.45, 0, wide), (4, 60, 34, 1.05, 1, thin), (-20 * a, 19, 32, 1.45, 2, wide), (24 * a, 16, 34, 1.5, 0, wide)]
    if long:
        places.append((0, 26, -34, 1.5, 1, wide))
    for i, (x, y, z, k, n, pic) in enumerate(places):
        y *= 0.82 if long else 1
        way = 1 if i % 2 else -1
        r.flat(pic, lambda t, x=x, y=y, z=z, i=i, way=way: (x + way * 9 * math.sin(TAU * (t + 0.17 * i)), y + 2 * math.sin(TAU * (2 * t + 0.3 * i)), z), k=k, frame=lambda b, n=n: b + n, beats=6, late=0.05 * i, pop=1.25, comes=(way * 26, 0, 0),
               size=lambda t, i=i: (1 + 0.07 * math.sin(TAU * (t + 0.21 * i)), 1 + 0.05 * math.sin(TAU * (t + 0.4 + 0.21 * i)), 1), off=lambda q, x=x, y=y, z=z, way=way: ((x + way * 40 * q, y + 8 * q, z), None, (1 + 0.5 * q, max(0.02, 1 - q), 1), q < 0.96))
    return r


def cloud(body):
    """Spores: puffballs have come up about its feet and swell and sink; what they let out lies low round it and goes up in motes."""
    r = Mark("Cloud", loop=144, on=30, off=24)
    long = body is BEAST
    a = 1.7 if long else 1.0
    low = speckle(D.MOSS, 64, 38, 5)
    for i, (x, z, k) in enumerate(((-30 * a, -20, 1.35), (32 * a, -16, 1.4), (-22 * a, 32, 1.35), (24 * a, 35, 1.3)) + (((0, 34, 1.4),) if long else ())):
        way = 1 if i % 2 else -1
        r.flat(low, lambda t, x=x, z=z, i=i, way=way, k=k: (x + way * 8 * math.sin(TAU * (t + 0.2 * i)), 19 * k * 0.86 + 1.5 * math.sin(TAU * (2 * t + 0.3 * i)), z), k=k, frame=lambda b, i=i: b + i, beats=9, late=0.08 * i, pop=1.3, comes=(0, -20, 0),
               off=lambda q, x=x, z=z, k=k, way=way: ((x + way * 30 * q, 19 * k * 0.86, z), None, (1 + 0.4 * q, max(0.02, 1 - q), 1), q < 0.96))
    for i, (x, z, k) in enumerate(((-34 * a, 14, 0.72), (33 * a, 20, 0.86), (-6, 34, 0.60)) + (((8, 36, 0.8),) if long else ())):
        r.blocks(puffball(k, 5 + 3 * i), still(x, -2, z), late=0.12 * i, pop=1.4, comes=(0, -22, 0), goes=(0, -20, 0), size=lambda t, i=i: (lambda q: np.array((1 + 0.10 * q, 1 - 0.07 * q, 1 + 0.10 * q)))(math.sin(TAU * (2 * t + 0.33 * i))))
    for i in range(7):
        x, z = W.oval(body, D.rnd(i, 36, 0.8, 1.35), TAU * (i + 0.3) / 7)
        s, e = i / 7.0, 6 - i % 3
        r.blocks([Box((0, 0, 0), (e, e, e), matter((e, e, e), D.MOSS, 40, base=0.42, rise=0, planes=None, rim=0.14))], lambda t, x=x, z=z, s=s: (x + 11 * math.sin(TAU * (t + s)), 12 + 74 * ((t + s) % 1.0), z + 6 * math.cos(TAU * (t + s))),
                 turn=lambda t, s=s: q_mul(q_axis("y", 360 * (t + s)), q_axis("x", 45)), size=lambda t, s=s: (lambda g: max(0.02, min(1.0, 7 * g, 3 * (1 - g))))((t + s) % 1.0), shown=lambda t, s=s: 0.01 < (t + s) % 1.0 < 0.98, late=0.25)
    return r


def petal_parts(seed=3):
    half = lambda k, base: matter((8, 2, 11), ROSE, k, base=base, rim=0.24, planes=(5.0, 0.06), rise=0, cut=None)
    return [Box((3.4, 0.9, 0), (8, 2, 11), half(3, 0.40), q_axis("z", 18)), Box((-3.4, 0.9, 0), (8, 2, 11), half(8, 0.28), q_axis("z", -18))]


def rose_parts():
    m = lambda s, seed, base: matter(s, ROSE, seed, base=base, planes=(5.0, 0.08), rise=0.10, rim=0.34, grain=0.03)
    return [Box((0, 3, 0), (17, 7, 17), m((17, 7, 17), 3, 0.22)), Box((0, 7, 0), (13, 7, 13), m((13, 7, 13), 4, 0.32), q_axis("y", 45)), Box((0, 11, 0), (8, 6, 8), m((8, 6, 8), 5, 0.46), q_axis("y", 14)), Box((9, 1, 8), (12, 2, 6), matter((12, 2, 6), LEAFS, 3, base=0.34, planes=None, rise=0), q_axis("y", 40))]


def petals(body):
    """Petals: roses have opened about its feet, petals lie between them, and more come swaying down."""
    r = Mark("Petals", loop=156, on=30, off=24)
    long = body is BEAST
    for i, (x, z) in enumerate(((-32, 14), (28, 24), (30, -14), (-8, 34)) if not long else ((-88, 18), (-34, 36), (30, 36), (86, 20), (60, -26))):
        r.blocks(rose_parts(), still(x, -1, z), turn=lambda t, i=i: q_mul(q_axis("y", 50 * i), q_axis("z", 6 + 3 * math.sin(TAU * (t + 0.2 * i)))), late=0.10 * i, rises=0.4, pop=1.4, comes=(0, -12, 0), goes=(0, -14, 0))
    for i in range(5):
        x, z = W.oval(body, D.rnd(i, 16, 1.0, 1.5), TAU * (i + 0.5) / 5 + 0.4)
        r.blocks(petal_parts(), still(x, 1.5, z), turn=lambda t, i=i: q_axis("y", 70 * i + 6 * math.sin(TAU * (t + 0.2 * i))), late=0.05 * i, pop=1.2, comes=(0, 40, 0))
    for i in range(6):
        x, z = W.oval(body, D.rnd(i, 56, 0.8, 1.3), TAU * (i + 0.2) / 6)
        s = i / 6.0
        r.blocks(petal_parts(), lambda t, x=x, z=z, s=s: (x + 15 * math.sin(TAU * (2 * t + s)), 116 - 110 * ((t + s) % 1.0), z + 7 * math.cos(TAU * (2 * t + s))), turn=lambda t, s=s: q_mul(q_axis("y", 360 * (t + s)), q_axis("z", 34 * math.cos(TAU * (2 * t + s)))),
                 size=lambda t, s=s: (lambda g: max(0.02, min(1.0, 7 * g, 7 * (1 - g))))((t + s) % 1.0), shown=lambda t, s=s: 0.01 < (t + s) % 1.0 < 0.98, late=0.25)
    return r


def frozen(body):
    """Frozen: a wall of ice has closed round it to the chest, thick as trunks and grown together at the foot; the cold shines through it, and it cannot move."""
    r = Mark("Frozen", loop=144, on=27, off=24)
    long = body is BEAST
    if long:
        at_ = [(-70, 24, 62, 26, 7, 0), (-34, 30, 74, 28, 5, 1), (4, 31, 58, 26, 6, 0), (40, 30, 78, 28, 5, 1), (74, 23, 60, 25, 9, 0), (-52, -24, 92, 27, 6, 1), (0, -28, 96, 28, 3, 0), (52, -25, 90, 27, 6, 1)]
    else:
        at_ = [(-24, 17, 74, 24, 6, 0), (1, 27, 58, 25, 8, 1), (25, 15, 80, 24, 6, 0), (30, -10, 92, 23, 7, 1), (-31, -7, 88, 23, 8, 1), (2, -27, 104, 26, 2, 0)]
    for i, (x, z, high, wide, out, which) in enumerate(at_):
        turn = lean(out, x, z, 25 * i)
        r.blocks(spire(high, wide, (3, 12)[which], turn=turn, base=0.28), still(x, -4, z), late=0.05 * i, rises=0.22, pop=1.14, comes=(0, -high * 0.95, 0), off=bursts(still(x, -4, z), i, far=1.25), flash=lambda t, i=i: ((t - 0.10 * i) % 1.0) < 0.06)
    cold = glint(ICE, 11, 1.7)
    for i, (x, y, z) in enumerate(((-22, 58, 34), (24, 40, 40), (6, 26, 42))):
        r.flat(cold, still(x * (2.2 if long else 1), y, z), k=1.4, size=lambda t, i=i: (lambda g: 0.02 + 1.2 * math.sin(math.pi * min(1.0, g / 0.24)) if g < 0.24 else 0.02)((t - 0.33 * i) % 1.0), shown=lambda t, i=i: (t - 0.33 * i) % 1.0 < 0.24, turn=lambda t, i=i: q_mul(LEAN, q_axis("z", 70 * ((t - 0.33 * i) % 1.0))), late=0.2)
    return r


def bared(body):
    """Where its armour was: up to three plates of it hang by one rivet, bent, and swing; bright metal shows where they tore."""
    r = Mark("Bared", loop=108, on=24, off=24, steps=3)
    iron = lambda s, seed, base=0.30: matter(s, D.STEEL, seed, base=base, planes=(9.0, 0.10), rise=0.14, rim=0.34, grain=0.05)
    edge = lambda s: matter(s, D.HOT, 5, base=0.40, planes=(4.0, 0.12), rise=0, rim=0.0, grain=0.1)
    for i, (x, y, tilt, way) in enumerate(((-4, 6, -24, 1), (-22, -20, 20, -1), (18, 20, -38, 1))):
        parts = [Box((9 * way, -10, 1), (24, 18, 4), iron((24, 18, 4), 3 + i), q_axis("y", 14 * way), False, False), Box((11 * way, -20, 3), (17, 5, 4), iron((17, 5, 4), 6, 0.28), q_mul(q_axis("y", 14 * way), q_axis("x", -30)), False, False),
                 Box((9 * way, -0.5, 1.5), (22, 2, 3), edge((22, 2, 3)), q_axis("y", 14 * way)), Box((0, -3, 4), (6, 6, 4), iron((6, 6, 4), 8, 0.58), None, False, False)]
        r.blocks(parts, still(x, y, 3), turn=lambda t, i=i, tilt=tilt: q_mul(LEAN, q_axis("z", tilt + 9 * math.sin(TAU * (2 * t + 0.31 * i)))), late=0.0, rises=0.35, pop=1.4, comes=(0, 0, 24), least=i + 1, off=lambda k, x=x, y=y, i=i: fall(lambda t: (x, y, 3), i, k, LEAN))
    return r


def turned(body):
    """Turned against its own: an arrow of gold bent back on itself goes round over its head."""
    r = Mark("Turned", loop=120, on=24, off=21)
    gold = lambda s, seed, base=0.30: matter(s, D.LIGHT, seed, base=base, planes=(7.0, 0.09), rise=0.10, rim=0.36, grain=0.02, lift=0.2)
    y0 = 50
    parts = [Box((2, -10, 0), (26, 8, 9), gold((26, 8, 9), 3), None, True), Box((16, -1, 0), (8, 26, 8), gold((8, 26, 8), 4), None, True), Box((4, 8, 0), (22, 8, 9), gold((22, 8, 9), 5, 0.36), None, True),
             Box((-9, 8, 0), (7, 21, 8), gold((7, 21, 8), 6, 0.36), None, True), Box((-15, 8, 0), (6, 13, 9), gold((6, 13, 9), 7, 0.42), None, True), Box((-20, 8, 0), (5, 6, 8), gold((5, 6, 8), 8, 0.50), None, True)]
    r.blocks(parts, lambda t: (0, y0 + 3 * math.sin(TAU * t), 0), turn=lambda t: q_mul(q_axis("y", 34 * math.sin(TAU * t)), LEAN), rises=0.4, pop=1.45, comes=(0, 40, 0), goes=(0, -14, 0), flash=lambda t: t < 0.10)
    return r


def coin(body):
    """A gold coin turns over its head: whoever fells it is paid."""
    r = Mark("Coin", loop=108, on=24, off=21)
    gold = lambda s, seed, base: matter(s, BRASS, seed, base=base, planes=(6.0, 0.08), rise=0.10, rim=0.32, grain=0.03, lift=0.22)
    parts = [Box((0, 0, 0), s, gold(s, 3 + j, 0.32), None, True) for j, s in enumerate(((30, 16, 6), (16, 30, 5), (25, 25, 7)))] + [Box((0, 0, 0), (12, 12, 10), gold((12, 12, 9), 7, 0.54), q_axis("z", 45), True)]
    r.blocks(parts, lambda t: (0, 48 + 3 * math.sin(TAU * t), 0), turn=lambda t: q_mul(LEAN, q_axis("y", 360 * t)), rises=0.4, pop=1.5, comes=(0, 50, 0), goes=(0, 30, 0), flash=lambda t: (2 * t + 0.02) % 1.0 < 0.09)
    star_ = glint(D.LIGHT, 9, 1.5)
    r.flat(star_, still(10, 60, 10), k=1.4, size=lambda t: (lambda g: 0.02 + 1.3 * math.sin(math.pi * min(1.0, g / 0.3)) if g < 0.3 else 0.02)((2 * t) % 1.0), shown=lambda t: (2 * t) % 1.0 < 0.3)
    return r


def pool(w=30, h=20, salt=3):
    d, deep = blotch(w, h, salt, 0.6)
    d.lay(deep > 0, 1)
    d.lay(deep > 0.14, 2)
    d.lay((deep > 0.40) & (d.Y < h * 0.52), 3)
    d.lay(d.disc(w * 0.38, h * 0.36, 2.0), 5)
    d.contour(0, 0)
    return pics(d, BLOOD)


def trail(body):
    """It bleeds: dark drops fall from the body and lie in pools about its feet."""
    r = Mark("Trail", loop=108, on=24, off=24)
    for i, (x, z) in enumerate([W.oval(body, D.rnd(i, 46, 0.9, 1.35), TAU * (i + 0.35) / 6) for i in range(6)]):
        r.flat(pool(30, 20, 3 + i % 3), still(x, 1.2 + 0.05 * i, z), k=1.0 + 0.25 * (i % 3), rest=q_mul(q_axis("y", 47 * i), LIE), late=0.08 * i, pop=1.2)
    for i in range(6):
        x, z = W.oval(body, D.rnd(i, 66, 0.55, 0.85), TAU * (i + 0.1) / 6)
        s, high = i / 6.0, D.rnd(i, 67, 52, 78)
        size = (7, 9, 7)
        drop = [Box((0, 0, 0), size, matter(size, BLOOD, 5, base=0.40, planes=None, rise=-0.10, rim=0.34)), Box((0, 6, 0), (4, 6, 4), matter((4, 6, 4), BLOOD, 6, base=0.34, planes=None, rim=0.3))]
        r.blocks(drop, lambda t, x=x, z=z, s=s, high=high: (x, (lambda g: high - (high - 4) * max(0.0, (g - 0.4) / 0.6) ** 2)((t + s) % 1.0), z + 4), size=lambda t, s=s: (lambda g: (min(1.0, 3.2 * g), min(1.0, 3.2 * g) * (1 + 0.3 * (g > 0.4)), min(1.0, 3.2 * g)) if g < 0.97 else (1.3, 0.2, 1.3))((t + s) % 1.0), late=0.2)
    return r


# ------------------------------------------------------------------------------------------------ what lives over the ground a fight has changed
def about(n, salt, far=44, share=0.72):
    """n places all over a piece of ground, none twice the same way from its middle."""
    return [(far * math.sqrt((i + 0.6) / n) * math.cos(TAU * (0.618 * i + 0.1 * salt)), share * far * math.sqrt((i + 0.6) / n) * math.sin(TAU * (0.618 * i + 0.1 * salt))) for i in range(n)]


def rises(r, n, ramp, salt, high=70, far=44, e=5, beats=1, base=0.52, swing=8, down=False):
    """Small lights that go up out of the ground (or come down on it), one after another, swaying."""
    for i, (x, z) in enumerate(about(n, salt, far)):
        s, a = i / float(n) + 0.13 * D.rnd(i, salt), e - i % 3
        r.blocks([Box((0, 0, 0), (a, a, a), matter((a, a, a), ramp, 40, base=base, rise=0, planes=None, rim=0.14))], lambda t, x=x, z=z, s=s: (lambda g: (x + swing * math.sin(TAU * (t + s)), 4 + high * (1 - g if down else g), z + 0.6 * swing * math.cos(TAU * (t + s))))((beats * t + s) % 1.0),
                 turn=lambda t, s=s: q_mul(q_axis("y", 360 * (t + s)), q_axis("x", 45)), size=lambda t, s=s: (lambda g: max(0.02, min(1.0, 7 * g, 3 * (1 - g))))((beats * t + s) % 1.0), shown=lambda t, s=s: 0.01 < (beats * t + s) % 1.0 < 0.98, late=0.2, off=lambda k, x=x, z=z: ((x, 4 + high * k, z), None, max(0.02, 1 - k), k < 0.9))


def lit_flames(_body):
    """Ground that burns: low flames lick out of its cracks, sparks go up."""
    r = Mark("Lit_Flames", loop=96, on=30, off=24)
    low = [tongue(D.HOT, 26, 30, salt=s_, parts=p_) for s_, p_ in ((3, ((0.0, 1.0, 0.38), (-0.26, 0.58, 0.24))), (7, ((0.12, 1.0, 0.36), (-0.20, 0.74, 0.26))))]
    for i, (x, z) in enumerate(about(6, 1, 46)):
        k = D.rnd(i, 5, 0.85, 1.30)
        up = 30 * k / 2 * math.cos(math.radians(P.TILT))
        r.flat(low[i % 2], still(x, up, z), k=k, frame=lambda b, i=i: b + 2 * i, beats=16, late=0.08 * i, pop=1.6, comes=(0, -up * 0.8, 0), gone=0.9,
               size=lambda t, i=i: (1.0, 0.72 + 0.34 * abs(math.sin(TAU * (0.5 * t) + i)), 1), off=lambda q, x=x, z=z, up=up: ((x, up * (1 - q), z), None, (max(0.02, 1 - 0.6 * q), max(0.02, 1 - q), 1), q < 0.96))
    rises(r, 4, D.HOT, 9, high=62)
    return r


def lit_ice(_body):
    """Ice on the ground: a glint wakes here and there on it, needles stand up out of it, cold comes off it."""
    r = Mark("Lit_Ice", loop=144, on=30, off=24)
    for i, (x, z) in enumerate(about(4, 3, 42)):
        high = [22, 15, 27, 17][i]
        at = still(x, -2, z)
        r.blocks(spire(high, 10 + i % 2 * 2, (12, 20)[i % 2], turn=lean(16 + 4 * i, x, z, 40 * i), blocks=1), at, late=0.08 * i, pop=1.3, comes=(0, -high, 0), off=bursts(at, i, far=0.6), flash=lambda t, i=i: ((t - 0.25 * i) % 1.0) < 0.05)
    star = glint(ICE, 9, 1.5)
    for i, (x, z) in enumerate(about(5, 6, 44)):
        r.flat(star, still(x, 9 + 3 * (i % 2), z + 3), k=1.2, turn=lambda t, i=i: q_mul(LEAN, q_axis("z", 90 * ((t - 0.2 * i) % 1.0))), size=lambda t, i=i: (lambda g: 0.02 + 1.25 * math.sin(math.pi * min(1.0, g / 0.24)) if g < 0.24 else 0.02)((t - 0.2 * i) % 1.0), shown=lambda t, i=i: (t - 0.2 * i) % 1.0 < 0.24, late=0.1 * i)
    return r


def lit_light(_body):
    """Ground that was blessed: motes of gold go up from it, and now and then one opens into a star."""
    r = Mark("Lit_Light", loop=132, on=30, off=24)
    rises(r, 7, D.LIGHT, 4, high=80, e=6, swing=6, base=0.40)
    star = glint(D.LIGHT, 11, 1.7)
    for i, (x, z) in enumerate(about(3, 8, 36)):
        r.flat(star, still(x, 34 + 14 * i, z + 4), k=1.3, size=lambda t, i=i: (lambda g: 0.02 + 1.2 * math.sin(math.pi * min(1.0, g / 0.26)) if g < 0.26 else 0.02)((t - 0.33 * i) % 1.0), shown=lambda t, i=i: (t - 0.33 * i) % 1.0 < 0.26, turn=lambda t, i=i: q_mul(LEAN, q_axis("z", 60 * ((t - 0.33 * i) % 1.0))), late=0.1 * i)
    return r


def lit_spores(_body):
    """Ground that breathes spores: two small puffballs swell and sink, and what they let out hangs over it."""
    r = Mark("Lit_Spores", loop=144, on=30, off=24)
    for i, (x, z, k) in enumerate(((-24, -8, 0.62), (22, 10, 0.78))):
        r.blocks(puffball(k, 5 + 3 * i), still(x, -2, z), late=0.1 * i, pop=1.4, comes=(0, -20, 0), goes=(0, -16, 0), size=lambda t, i=i: (lambda q: np.array((1 + 0.10 * q, 1 - 0.07 * q, 1 + 0.10 * q)))(math.sin(TAU * (2 * t + 0.5 * i))))
    rises(r, 8, D.MOSS, 6, high=58, e=6, swing=12, base=0.42)
    return r


def lit_ash(_body):
    """Ground under ash: flakes come down on it, an ember goes up out of it."""
    r = Mark("Lit_Ash", loop=156, on=30, off=24)
    pale = ["#1a1618", "#39333a", "#5f5861", "#8a838a", "#b3adb0", "#d8d3d2", "#f4f0ea"]
    for i, (x, z) in enumerate(about(8, 2, 46)):
        s, size = i / 8.0, (7 - i % 3, 2, 6 - i % 2)
        r.blocks([Box((0, 0, 0), size, matter(size, pale, 3 + i % 2, base=0.40, planes=None, rise=0, rim=0.16), None, False)], lambda t, x=x, z=z, s=s: (x + 10 * math.sin(TAU * (t + s)), 92 - 88 * ((t + s) % 1.0), z + 5 * math.sin(TAU * (2 * t + s))),
                 turn=lambda t, s=s: q_mul(q_axis("y", 360 * (t + s)), q_axis("x", 34 * math.sin(TAU * (2 * t + s)))), size=lambda t, s=s: (lambda g: max(0.02, min(1.0, 6 * g, 6 * (1 - g))))((t + s) % 1.0), shown=lambda t, s=s: 0.01 < (t + s) % 1.0 < 0.98, late=0.2)
    rises(r, 2, D.HOT, 7, high=48, e=5)
    return r


def lit_dark(_body):
    """Ground in shadow: threads of violet stand up out of it and waver, sparks of the same are drawn down into it."""
    r = Mark("Lit_Dark", loop=108, on=30, off=24)
    thread = [tongue(D.VOID, 22, 44, salt=5, parts=((0.0, 1.0, 0.24), (-0.24, 0.55, 0.16)), cool=0.3)]
    for i, (x, z) in enumerate(about(5, 4, 44)):
        k = D.rnd(i, 15, 0.70, 1.05)
        up = 44 * k / 2 * math.cos(math.radians(P.TILT))
        r.flat(thread[0], still(x, up, z), k=k, frame=lambda b, i=i: b + 2 * i, beats=12, late=0.08 * i, pop=1.5, comes=(0, -up, 0), off=lambda q, x=x, z=z, up=up: ((x, up * (1 - q), z), None, (max(0.02, 1 - 0.6 * q), max(0.02, 1 - q), 1), q < 0.96))
    rises(r, 4, D.VOID, 9, high=66, down=True)
    return r


# word -> who builds it, where it is worn (feet, head, body), whether a long body has its own
WORN = {
    "burn": (burn, "feet", True), "deep burn": (deep_burn, "feet", True), "chill": (chill, "feet", True), "numb": (numb, "feet", True), "stagger": (stagger, "head", False), "dazzled": (dazzle, "head", False),
    "buffet": (buffet, "feet", True), "dizzy": (dizzy, "head", False),
    "turn": (turn_ring, "feet", True), "aimed": (aimed, "head", False), "aimed friend": (aimed_friend, "head", False), "warned": (warned, "feet", True), "winding": (winding, "feet", True),
    "frozen": (frozen, "feet", True), "marked": (marked, "head", False), "target": (target, "body", False), "charge": (charge, "body", False), "thorns": (thorns, "feet", True), "wounds": (wounds, "feet", True), "ash": (ash, "feet", True),
    "mist": (mist, "feet", True), "cloud": (cloud, "feet", True), "petals": (petals, "feet", True), "bared": (bared, "body", False), "turned": (turned, "head", False), "coin": (coin, "head", False), "trail": (trail, "feet", True),
    "lit flames": (lit_flames, "feet", False), "lit ice": (lit_ice, "feet", False), "lit light": (lit_light, "feet", False), "lit spores": (lit_spores, "feet", False), "lit ash": (lit_ash, "feet", False), "lit dark": (lit_dark, "feet", False),
}


# ================================================================================================ what runs along the ground
# A wave is a row of these after another, each a cell a block and a half wide with one clip, Play, that is its whole life: out of the ground
# in four frames, a little too far, there, gone, something left behind for a moment. stage/Waves.java lays them from the caster to the
# last enemy, the next row a twentieth of a second after the one before; +X is the way the wave runs (_L: the same for the enemies').
ARC = ["#1c0f3a", "#3b1d78", "#6a2fc0", "#a24bf0", "#d48cff", "#f1d6ff", "#ffffff"]
WOOD = ["#24150a", "#4c2f16", "#7d5228", "#ad7a3e", "#d6a662", "#f2d397", "#fff3d0"]
SOIL = ["#1b1614", "#382f29", "#594c41", "#7d6d5d", "#a39480", "#c9bba4", "#eae0cc"]
VANE = ["#3a0a10", "#7c1820", "#c2322c", "#e8604a", "#f5e6c8", "#fff6e2", "#ffffff"]


class Play(Mark):
    """One clip, a whole life: what it shows is said frame by frame."""

    def __init__(self, name, length, wide=256):
        super().__init__(name, wide=wide)
        self.long = {"Play": length}

    def blocks(self, parts, play, **how):
        return super().blocks(parts, None, play=play, **how)

    def flat(self, drawings, play, k=1.5, rest=LEAN, both=False, **how):
        return super().flat(drawings, None, k=k, rest=rest, both=both, play=play, **how)

    def clip(self, kind="Play", count=0):
        length = self.long["Play"]
        a = B.AbsAnim(length, [self.root], hold_last=True)
        a.pos("Lift", 0, (0, UNDER, 0), smooth=False)
        a.pos("Lift", length, (0, UNDER, 0), smooth=False)
        for p in self.pieces:
            pos, rot, big, seen, rest = [], [], [], [], getattr(p, "rest", B.QI)
            for f in range(length + 1):
                at, q, size, there = p.play(f)
                q = tuple(float(v) for v in B.q_norm(rest if q is None else q_mul(q, p.own) if p.own else q))
                if rot and sum(x * y for x, y in zip(rot[-1][1], q)) < 0:
                    q = tuple(-v for v in q)
                pos.append((f, tuple(float(v) for v in at)))
                rot.append((f, q))
                big.append((f, tuple(float(v) for v in np.maximum(0.02, np.broadcast_to(np.array(size, float), 3)))))
                seen.append((f, bool(there) and f < length))
            self.write(a, p, pos, rot, big, seen)
            last = None
            if p.frames > 1:
                for f in range(length):
                    n = int(p.draw(f) if p.draw else f // 5) % p.frames
                    if n != last:
                        a.uv(p.name, f, 0, (p.frames // 2 - n) * self.stride[p.name])
                    last = n
            for s in p.two:
                last = None
                for f in range(length):
                    on = bool(p.flash and p.flash(f))
                    if on != last:
                        a.uv(s, f, 0, 0 if on else self.stride[s])
                    last = on
        return self.small(a)

    def build(self):
        atlas, many = self.finish()
        clips = {"Play": self.clip()}
        self.lift.pivot = (0, -UNDER, 0)
        return B.to_json([self.root]), atlas, clips, many


def line(*points):
    """A value by the frame: straight between (frame, value) points."""
    t, v = [p[0] for p in points], [p[1] for p in points]
    return lambda f: float(np.interp(f, t, v))


def thrown(start, v, up, born, end, spin=(220, 0, 140), half=4.0, fall=0.36, late=10):
    """A piece's life: thrown, it tumbles, lands and lies, and shrinks away in its last frames. spin: degrees a second about x, y, z."""
    x, y, z = start
    lands = (up + math.sqrt(max(0.0, up * up + 2 * fall * max(0.0, y - half)))) / fall

    def play(f):
        g = f - born
        if g < 0 or f >= end:
            return start, None, 0.02, False
        h = min(g, lands)
        q = q_mul(q_mul(q_axis("y", spin[1] * h / 60.0), q_axis("x", spin[0] * h / 60.0)), q_axis("z", spin[2] * h / 60.0))
        return (x + v[0] * h, y + up * h - fall * h * h / 2, z + v[1] * h), q, min(1.0, (end - f) / float(late)), True
    return play


def lying(at, out, size=(1.0, 1.0)):
    """A drawing that lies on the ground: out by out(f), 0..1."""
    return lambda f: (at, None, (max(0.02, size[0] * out(f)), max(0.02, size[1] * out(f)), 1), out(f) > 0.03)


# ---- drawings that lie on the ground, or stand over it for a moment
def blotch(w, h, salt, rough=0.42):
    """How far inside a ragged round each pixel is, 1 its middle, 0 its edge; and its coordinates."""
    d = D.Ink(w, h)
    u, v = (d.X - w / 2) / (w / 2 - 1), (d.Y - h / 2) / (h / 2 - 1)
    a = np.arctan2(v, u)
    wander = rough * (D.noise(5 * np.cos(a) + 20, 5 * np.sin(a) + 20, 1.6, salt) - 0.5) + 0.5 * rough * (D.noise(d.X, d.Y, 5.0, salt + 1) - 0.5)
    return d, 1 - np.hypot(u, v) * (1.12 + wander)


def scorch(w=72, h=48, salt=3, crust=COAL, hot=D.HOT):
    """Burnt ground: soot with cracks that glow, and the same gone dark."""
    out = []
    for f in range(2):
        d, deep = blotch(w, h, salt)
        d.lay(deep > 0, 1)
        d.lay(deep > 0.16, np.where(D.noise(d.X, d.Y, 4.0, salt + 5) > 0.55, 3, 2))
        r = np.abs(D.noise(d.X, d.Y * 1.4, 9.0, salt + 9) - 0.5)
        if f == 0:
            d.lay((deep > 0.10) & (r < 0.075), 2, 1)
            d.lay((deep > 0.18) & (r < 0.045), 3, 1)
            d.lay((deep > 0.34) & (r < 0.020), 4, 1)
        else:
            d.lay((deep > 0.14) & (r < 0.045), 1, 1)
        out.append(np.array(d.image([crust, hot])))
    return out


def rime(w=80, h=52, salt=5):
    """Frost on the ground: pale at its rim, clear and deep in the middle, needles running out of it."""
    d = D.Ink(w, h)
    u, v = (d.X - w / 2) / (w / 2 - 1), (d.Y - h / 2) / (h / 2 - 1)
    turn, r = np.arctan2(v, u) / TAU, np.hypot(u, v)
    rays = sum(a * np.abs(((turn * n + p) % 1.0) - 0.5) * 2 for n, p, a in ((9, 0.37, 0.22), (15, 0.11, 0.12), (23, 0.71, 0.07)))
    deep = 0.60 + rays - r
    cell = D._hash(np.floor(u * 6 + v * 3.1), np.floor(v * 5 - u * 2.3), salt)
    d.lay(deep > 0, 5)
    d.lay(deep > 0.07, 4)
    d.lay(deep > 0.20, np.where(cell > 0.6, 4, 3))
    d.lay(deep > 0.46, np.where(cell > 0.7, 3, 2))
    d.lay((np.abs(((turn * 11 + 0.23) % 1.0) - 0.5) < 0.012 / np.maximum(r, 0.15)) & (deep > 0.06) & (r > 0.14), 6)
    d.contour(2, 0)
    return pics(d, ICE)


def cracks(w=104, h=46, salt=7, ramp=ROCK, hot=None):
    """The ground broken open: a fissure from edge to edge, forked, dark, its far lip in the light; the next one's goes on from it."""
    d = D.Ink(w, h)
    c = h / 2.0
    pts = D.zigzag(0, c, w, c, 9, 6.0, salt)
    m = np.zeros((h, w), bool)
    for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
        r0, r1 = (1.6 + 2.6 * math.sin(math.pi * q / float(len(pts) - 1)) for q in (j, j + 1))
        m |= d.stroke(p0[0], p0[1], p1[0], p1[1], r0, r1)
    for i in range(5):
        x, y = pts[1 + i]
        side = -1 if i % 2 else 1
        q = D.zigzag(x, y, x + D.rnd(i, salt + 1, 10, 24), y + side * D.rnd(i, salt + 2, 13, 20), 3, 2.6, salt + 5 * i)
        for j, (p0, p1) in enumerate(zip(q, q[1:])):
            m |= d.stroke(p0[0], p0[1], p1[0], p1[1], 2.0 - 0.6 * j, 1.4 - 0.6 * j)
    lip, side = np.zeros_like(m), np.zeros_like(m)
    lip[1:], side[:-1] = m[:-1], m[1:]
    d.lay(lip & ~m, 5)
    d.lay(side & ~m, 2)
    d.lay(m, 0)
    if hot:
        thin = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
        d.lay(thin, 3, 1)
        d.lay(thin & np.roll(thin, 1, 0) & np.roll(thin, 1, 1), 4, 1)
    return np.array(d.image([ramp, hot or ramp]))


def dust(ramp=D.DUST, w=64, h=44, frames=7, salt=2, tones=(3, 2, 4), rim=1, many=20):
    """A cloud along the ground: lumps that roll out to both sides, lit from the upper left, hollow out and are gone."""
    out = []
    for f in range(frames):
        t = f / float(frames - 1)
        d = D.Ink(w, h)
        lumps = []
        for i in range(many):
            side, late = (-1 if i % 2 else 1), D.rnd(i, salt + 5, 0, 0.16)
            far = D.out(max(0.0, t - late) + 0.06, 2.4) * (0.06 + 0.94 * i / float(many - 1)) ** 0.8
            r = D.rnd(i, salt + 2, 0.40, 1.0) * h * 0.165 * (1.25 - 0.45 * far) * math.sin(math.pi * min(1.0, 0.24 + 0.80 * t)) + 0.8
            x, y = w / 2 + side * far * (w * 0.42), h - 2 - r * 0.8 - (0.10 + 0.55 * D.rnd(i, salt + 1)) * h * 0.55 * D.out(t, 1.6) * (1 - 0.5 * far)
            lumps.append((y, x, r, max(0.0, (t - 0.30 - 0.22 * D.rnd(i, salt + 3)) / 0.55)))
        for y, x, r, eaten in sorted(lumps):                                            # those behind first
            if eaten >= 1 or r < 1:
                continue
            m = d.disc(x, y, r) & ~(d.disc(x + 0.35 * r, y + 0.9 * r * (1 - 0.72 * eaten), r * (0.25 + 0.9 * eaten)) if eaten > 0 else np.zeros((h, w), bool))
            d.contour(rim, 0, over=m)
            d.lay(m, tones[1])
            d.lay(m & d.disc(x - 0.24 * r, y - 0.28 * r, r * 0.76), tones[0])
            if r > 4:
                d.lay(m & d.disc(x - 0.42 * r, y - 0.46 * r, r * 0.30), tones[2])
        d.contour(rim, 0)
        out.append(pics(d, ramp))
    return out


# ------------------------------------------------------------------------------------------------ the cells
ACROSS = q_mul(q_axis("y", 90), LIE)       # a drawing that lies along the row


def wave_fire():
    """A wall of fire that rolls: tongues shoot up out of burst ground, lean the way they run, fall below the waist of whoever stands there
    and go on burning low on the scorched earth."""
    r = Play("Wave_Fire", 84)
    r.flat(scorch(104, 62), lying((0, 1.2, 0), line((1, 0), (6, 1.12), (10, 1), (66, 1), (82, 0))), k=1.35, rest=ACROSS, draw=lambda f: 0 if f < 44 else 1)
    big = [tongue(D.HOT, 38, 54, salt=1), tongue(D.HOT, 38, 54, salt=4, parts=((0.10, 1.0, 0.38), (-0.24, 0.80, 0.28)))]
    for i in range(7):
        z, x, k, born = -63 + 21 * i, (-24, 16, -8, 27, -18, 9, -2)[i], (1.75, 2.05, 1.60, 2.15, 1.85, 1.95, 1.55)[i], (0, 3, 1, 4, 0, 2, 2)[i]
        high = line((born, 0), (born + 5, 1.28), (born + 9, 1.02), (born + 14, 0.94), (born + 24, 0.31), (62, 0.25), (76, 0))
        wide = line((born, 0.5), (born + 4, 1.12), (born + 9, 1.0), (born + 24, 0.62), (62, 0.50), (76, 0.2))
        over = line((born, -26), (born + 9, -13), (born + 24, -3), (84, 0))

        def play(f, x=x, z=z, k=k, high=high, wide=wide, over=over, born=born):
            tall = 54 * k * high(f)
            a = math.radians(over(f))
            return (x - math.sin(a) * tall / 2, tall / 2 * math.cos(math.radians(P.TILT)) + 1, z), q_mul(q_axis("z", over(f)), LEAN), (wide(f), high(f), 1), f >= born and high(f) > 0.03
        r.flat(big[i % 2], play, k=k, draw=lambda f, i=i: f // 4 + 5 * i)
    for i in range(5):
        size = [(13, 11, 12), (10, 9, 9), (9, 8, 10)][i % 3]
        r.blocks([coal(size, 2 + i % 3, COAL)], thrown((D.rnd(i, 21, -8, 14), 4, -52 + 26 * i), (D.rnd(i, 23, 0.7, 2.1), D.rnd(i, 24, -0.4, 0.8)), D.rnd(i, 25, 3.6, 5.6), 1 + i % 3, 58 + 3 * i, (420, 60, 260), size[1] / 2.0))
    for i in range(3):
        r.blocks([Box((0, 0, 0), (5, 5, 5), matter((5, 5, 5), D.HOT, 40, base=0.55, rise=0, planes=None, rim=0.14))],
                 thrown((D.rnd(i, 31, -12, 12), 20, -44 + 44 * i), (D.rnd(i, 33, -0.2, 0.9), D.rnd(i, 34, -0.4, 0.4)), D.rnd(i, 35, 1.5, 2.6), 5 + 2 * i, 54 + 5 * i, (300, 200, 100), 3, 0.022, 14))
    return r


def wave_ice():
    """Spikes of ice punch up out of the ground row after row, a little too far, stand, flash, and break in pieces, the first row first; rime
    is left where they stood."""
    r = Play("Wave_Ice", 84)
    broke = 34
    r.flat(rime(108, 50), lying((0, 1.2, 0), line((0, 0), (5, 1.1), (9, 1), (68, 1), (82, 0))), k=1.3, rest=ACROSS)
    for i, (z, x, high, wide, tip, side, born, which) in enumerate(((-52, -18, 84, 30, 17, -12, 1, 0), (-17, 14, 128, 37, 13, -4, 2, 1), (20, -12, 100, 33, 15, 5, 0, 2), (52, 22, 68, 27, 22, 13, 3, 3))):
        turn = q_mul(q_axis("z", -tip), q_mul(q_axis("x", side), q_axis("y", 24 * i)))
        up = line((born, -1.02), (born + 4, 0.13), (born + 8, 0), (84, 0))
        way = B.q_to_mat(turn)[:3, :3] @ np.array((0, 1.0, 0))
        r.blocks(spire(high, wide, (3, 12, 20, 27)[which], turn=turn, base=0.34, blocks=3 if high > 80 else 2), lambda f, x=x, z=z, high=high, up=up, way=way, born=born: (tuple(np.array((x, -3, z)) + way * high * up(f)), None, 1.0, born <= f < broke),
                 flash=lambda f: f >= broke - 4)
    for i in range(10):
        size = [(20, 17, 16), (15, 20, 14), (13, 12, 14)][i % 3]
        x, z = D.rnd(i, 41, -22, 24), -58 + 13 * i
        r.blocks([Box((0, 0, 0), size, matter(size, ICE, 50 + i % 3, base=0.40, planes=(7.0, 0.12), rise=0.14, rim=0.42, grain=0.015))],
                 thrown((x, D.rnd(i, 43, 14, 74), z), (D.rnd(i, 44, -0.5, 2.1), D.rnd(i, 48, -0.8, 1.0)), D.rnd(i, 45, 1.0, 3.4), broke, 68 + i, (D.rnd(i, 46, -500, 500), 90, D.rnd(i, 47, -400, 400)), 6, 0.36, 12))
    return r


def wave_earth():
    """The ground heaves: slabs are thrown up on their edges as something goes by under them, teeth of rock break through, and all of it drops
    back with a jolt; stones are left, and a fissure that runs on from one to the next."""
    r = Play("Wave_Earth", 90)
    r.flat(cracks(104, 46), lying((0, 1.2, 0), line((0, 0), (5, 1.1), (9, 1), (76, 1), (89, 0))), k=1.45, rest=LIE)
    soil = lambda size, seed: matter(size, SOIL, seed, base=0.27, planes=(12.0, 0.11), rise=0.10, rim=0.26, grain=0.07, spots=(4.0, 0.18, -0.10))
    for i, (z, x, w, d, born, turn) in enumerate(((-34, -8, 62, 56, 0, 9), (30, 6, 56, 52, 2, -8))):
        size = (w, 21, d)
        tilt = line((born, 0), (born + 5, 62), (born + 9, 52), (born + 16, 54), (born + 22, 6), (born + 25, 15), (born + 29, 8), (90, 8))
        lift = line((born, -22), (born + 5, 22), (born + 9, 15), (born + 16, 17), (born + 22, -7), (born + 25, 1), (born + 29, -5), (born + 34, -7), (born + 50, -30))

        def play(f, x=x, z=z, w=w, tilt=tilt, lift=lift, born=born, turn=turn):
            a = math.radians(tilt(f))                       # it turns about its back edge
            return (x - w / 2 + w / 2 * math.cos(a), lift(f) + w / 2 * math.sin(a), z), q_mul(q_axis("y", turn), q_axis("z", tilt(f))), 1.0, born <= f < born + 50
        r.blocks([Box((0, 0, 0), size, soil(size, 3 + i), None, False, False), Box((0, 11, 0), (w - 8, 5, d - 8), matter((w - 8, 5, d - 8), SOIL, 9 + i, base=0.42, planes=(9.0, 0.09), rim=0.22, grain=0.10, spots=(6.0, 0.24, 0.12)), None, False, False)], play)
    for i, (x, z, high, wide, tip, born) in enumerate(((24, -10, 98, 34, 17, 2), (-16, 58, 66, 27, 20, 3))):
        turn = q_mul(q_axis("z", -tip), q_axis("y", 30 * i + 20))
        way = B.q_to_mat(turn)[:3, :3] @ np.array((0, 1.0, 0))
        up = line((born, -1.05), (born + 4, 0.10), (born + 8, 0), (born + 17, 0), (born + 30, -1.05))
        r.blocks(spire(high, wide, 5 + i, turn=turn, ramp=ROCK, base=0.32, two=False, glow=False, planes=(8.0, 0.12), rim=0.26, grain=0.05, blocks=3 - i),
                 lambda f, x=x, z=z, high=high, up=up, way=way, born=born: (tuple(np.array((x, -3, z)) + way * high * up(f)), None, 1.0, born <= f < born + 30))
    for i in range(7):
        size = [(17, 14, 15), (11, 11, 12), (8, 9, 8), (13, 10, 11)][i % 4]
        r.blocks([lump(size, 3 + i % 4, SOIL if i % 2 else ROCK, base=0.38)], thrown((D.rnd(i, 51, -14, 16), 8, -54 + 18 * i), (D.rnd(i, 53, -0.8, 2.3), D.rnd(i, 54, -0.6, 0.8)), D.rnd(i, 55, 4.0, 6.8), 1 + i // 2, 70 + 2 * i, (380, 40, 260), size[1] / 2.0))
    puff = dust()
    for i, (x, z, k, born) in enumerate(((-10, 44, 1.9, 2), (16, 6, 2.2, 19))):       # as it breaks out, and as the slabs drop
        r.flat(puff, lambda f, x=x, z=z, k=k, born=born: ((x, 44 * k / 2 * 0.80, z), None, 1.0, born <= f < born + 28), k=k, draw=lambda f, born=born: min(6, (f - born) // 4) if f >= born else 0)
    return r


def ring_of_wind(ramp, r=30, many=3, thick=6.5, salt=3):
    """Strands of wind on a round, seen from above: each thick at its head, frayed at its tail, a dark edge under it."""
    w = 2 * r + 4
    d = D.Ink(w, w)
    for i in range(many):
        a = TAU * i / many
        d.crescent((w / 2, w / 2), r, r, 0.0, a, a + TAU / many * 0.86, 0, 1, thick, peak=0.80, heat=5, salt=salt + i, strand=1.7, worn=0.12)
    d.contour(1, 0)
    return pics(d, ramp)


def leaf_parts(seed=3):
    half = lambda k, base: matter((13, 2, 5), LEAFS, k, base=base, rim=0.2, planes=None, rise=0, cut=leaf_cut)
    return [Box((0, 0.8, 2.2), (13, 2, 5), half(3, 0.50), q_axis("x", 24)), Box((0, 0.8, -2.2), (13, 2, 5), half(8, 0.34), q_mul(q_axis("x", -24), q_axis("y", 180)))]


def wave_wind():
    """A whirl of wind stands up from the ground, wide at its top, leaves and dust caught in it; it loosens from the foot and is gone."""
    r = Play("Wave_Wind", 72)
    strands = [ring_of_wind(D.STORM, 30, 3, 10.5, 3), ring_of_wind(D.STORM, 30, 2, 9.0, 9)]
    for i in range(6):
        born, end, y, wide = 2 * i, 46 + 3 * i, 5 + 18 * i, 0.36 + 0.085 * i + 0.012 * i * i
        big = line((born, 0.1), (born + 6, 1.18), (born + 11, 1), (end - 12, 1), (end, 1.22))
        flat_ = line((end - 12, 1), (end, 0.25))
        r.flat(strands[i % 2], lambda f, i=i, y=y, wide=wide, big=big, born=born, end=end: ((5 * math.sin(f / 5.0 - 0.7 * i) * (0.3 + 0.2 * i), y + max(0, f - end + 12) * 1.4, 4 * math.cos(f / 5.0 - 0.7 * i) * (0.3 + 0.2 * i)),
                 q_mul(q_mul(q_axis("x", 9), q_axis("z", 7 * math.sin(f / 6.0 + i))), q_mul(q_axis("y", -(17 - i) * f * (1 if i != 3 else 1)), LIE)), wide * big(f) * 1.32, born <= f < end), k=1.0, rest=LIE, both=True)
    for i in range(4):
        born, turn = 3 + 3 * i, 1.6 + 0.2 * i
        r.blocks(leaf_parts(), lambda f, i=i, born=born, turn=turn: ((lambda g: ((14 + 0.62 * g) * math.cos(-g * 0.24 + 1.7 * i), 8 + 2.0 * g, (14 + 0.62 * g) * math.sin(-g * 0.24 + 1.7 * i)))(max(0, f - born)),
                 q_mul(q_axis("y", 14 * f + 80 * i), q_mul(q_axis("x", 21 * f), q_axis("z", 30))), min(1.0, max(0.02, (f - born) / 5.0), max(0.02, (62 - f) / 9.0)), born <= f < 62))
    puff = dust(salt=6)
    r.flat(puff, lambda f: ((0, 44 * 1.35 / 2 * 0.8, 14), None, 1.0, 1 <= f < 36), k=1.35, draw=lambda f: min(6, f // 5))
    return r


def wave_storm():
    """Lightning strikes the ground: it is there, gone, there another way; copper splinters jump and small arcs crackle on where it struck."""
    r = Play("Wave_Storm", 66)
    strikes = []
    for n in range(3):
        d = D.Ink(58, 112)
        pts = D.zigzag(29 + D.rnd(n, 3, -17, 17), 1, 29, 107, 8, 10.0, 21 + 7 * n)
        for j, at in enumerate((2, 4, 6)):
            x, y = pts[at]
            side = -1 if (j + n) % 2 else 1
            d.bolt(D.zigzag(x, y, x + side * 21, y + 27, 4, 4.0, 60 + 5 * n + j), 1.1, 3.2, tones=(5, 3, 1))
        d.bolt(pts, 2.9, 6.6, tones=(6, 3, 1), sky=True)
        d.contour(0, 0)
        strikes.append(pics(d, D.STORM))
    on = {0, 1, 2, 3, 6, 7, 8, 12, 13}
    r.flat(strikes, lambda f: ((0, 112 * 1.65 / 2 * 0.87, 0), None, (1.0, 1.0, 1), f in on), k=1.65, draw=lambda f: 0 if f < 5 else 1 if f < 10 else 2)
    r.flat(scorch(60, 40, 8, ["#071018", "#0c1c28", "#143040", "#1f4a5c", "#2f6b7c", "#4c94a0", "#7cc0c4"], D.STORM), lying((0, 1.2, 2), line((0, 0), (3, 1.15), (7, 1), (52, 1), (64, 0))), k=1.3, rest=LIE, draw=lambda f: 0 if f < 34 else 1)
    r.flat(flash(D.STORM, 18, 8), lambda f: ((0, 10, 14), None, line((0, 0.4), (2, 1.4), (8, 0.1))(f), f < 8), k=1.6)
    copper = ["#2e120a", "#6a2c14", "#a84e22", "#d97c3a", "#f4b06a", "#ffe2b4", "#ffffff"]
    for i in range(7):
        size = [(5, 17, 5), (4, 12, 4), (6, 9, 5)][i % 3]
        r.blocks([Box((0, 0, 0), size, matter(size, copper, 3 + i % 3, base=0.48, planes=(5.0, 0.08), rim=0.3))], thrown((D.rnd(i, 61, -8, 8), 6, D.rnd(i, 62, -5, 10)), (D.rnd(i, 63, -1.7, 1.9), D.rnd(i, 64, -0.9, 1.4)), D.rnd(i, 65, 3.0, 5.4), 1 + i % 3, 54 + i, (560, 90, 420), 3))
    arcs = crackle(D.STORM, 34, 24)
    for i in range(3):
        x, z = ((-22, 8), (20, 12), (4, -10))[i]
        r.flat(arcs, lambda f, i=i, x=x, z=z: ((x, 12, z), None, 1.0, 12 + 4 * i < f < 56 and (f // 3 + i) % 4 != 3), k=1.4, draw=lambda f, i=i: f // 3 + 2 * i)
    return r


def runes(ramp=ARC, r=32):
    """A round of marks: two rings, six signs between them, three small rounds that cross inside."""
    w = 2 * r + 4
    c = w / 2.0
    d = D.Ink(w, w)
    m = d.ring(c, c, r, 2.2) | d.ring(c, c, r * 0.70, 1.7)
    for i in range(6):
        a = TAU * i / 6
        x, y = c + r * 0.85 * math.cos(a), c + r * 0.85 * math.sin(a)
        tx, ty, nx, ny = -math.sin(a), math.cos(a), math.cos(a), math.sin(a)
        for (p0, q0, p1, q1) in (((-3, -2, 3, 2), (-3, 2, 0, 0)), ((-3, 0, 3, 0), (0, -3, 0, 3)), ((-3, -2, 0, 2.5), (0, 2.5, 3, -2)))[i % 3]:
            m |= d.stroke(x + tx * p0 + nx * q0, y + ty * p0 + ny * q0, x + tx * p1 + nx * q1, y + ty * p1 + ny * q1, 0.8)
        if i % 2:
            m |= d.ring(c + r * 0.24 * math.cos(a), c + r * 0.24 * math.sin(a), r * 0.36, 1.3)
    d.lay(m, 4)
    d.lay(m & (d.X + d.Y < w * 0.94), 5)
    d.contour(1, 0)
    return pics(d, ramp)


def prism(high, wide, seed, ramp=ARC, base=0.42):
    """A cut gem, a point at both its ends."""
    size, e = (wide, high, wide), max(4, round(wide * 0.70))
    corner = q_mul(q_axis("x", 35.26), q_axis("z", 45))
    how = dict(planes=(7.0, 0.13), rise=0.20, rim=0.36, grain=0.01, lift=0.22)
    tip = matter((e, e, e), ramp, seed + 3, base=base + 0.16, **how)
    return [Box((0, high / 2.0, 0), (e, e, e), tip, corner, True), Box((0, -high / 2.0, 0), (e, e, e), tip, corner, True), Box((0, 0, 0), size, matter(size, ramp, seed, base=base, **how), q_axis("y", 20 * seed), True)]


def wave_arcane():
    """A round of marks opens on the ground, cut gems rise out of it and hang, turn, go white and burst into motes."""
    r = Play("Wave_Arcane", 84)
    out = line((0, 0.05), (5, 1.14), (9, 1), (62, 1), (78, 0))
    r.flat(runes(), lambda f: ((0, 1.3, 0), q_mul(q_axis("y", 70 - 2.2 * f), LIE), (out(f), out(f), 1), out(f) > 0.03), k=1.25, rest=LIE, both=True)
    broke = 46
    for i, (x, z, high, wide, up, born) in enumerate(((-17, -7, 34, 17, 40, 1), (16, -10, 42, 20, 56, 3), (1, 14, 26, 14, 26, 4))):
        y = line((born, -34), (born + 6, up + 9), (born + 12, up), (broke - 5, up + 3), (broke, up + 7))
        size = line((born, 0.4), (born + 6, 1.1), (born + 12, 1), (broke - 4, 1), (broke, 1.22))
        r.blocks(prism(high, wide, 3 + i), lambda f, x=x, z=z, y=y, size=size, born=born, i=i: ((x, y(f), z), q_mul(q_axis("z", (-8, 7, 4)[i]), q_axis("y", 3.4 * f + 60 * i)), size(f), born <= f < broke), flash=lambda f: f > broke - 5 or f % 24 == 9)
    for i in range(11):
        e = 7 - i % 3
        x, y, z = ((-17, 40, -7), (16, 56, -10), (1, 28, 14))[i % 3]
        a = TAU * D.rnd(i, 71)
        v = (1.5 * math.cos(a), 1.3 * math.sin(a) + 0.3)
        r.blocks([Box((0, 0, 0), (e, e, e), matter((e, e, e), ARC, 60, base=0.58, rise=0, planes=None, rim=0.2))],
                 lambda f, x=x, y=y, z=z, v=v, i=i: ((lambda g: ((x + v[0] * g * (1 - 0.012 * g), y + 6 * math.sin(i * 1.0) + 0.42 * g, z + v[1] * g * (1 - 0.012 * g)), q_mul(q_axis("y", 9 * g), q_axis("x", 45)), max(0.02, 1 - g / (26.0 + 3 * (i % 4)))))(max(0, f - broke)) + (broke <= f < broke + 26 + 3 * (i % 4),)))
    return r


def wave_light():
    """A flower of gold opens on the ground, a shaft of light stands in it and thins; motes go on rising."""
    r = Play("Wave_Light", 84)
    w = 68
    d = D.Ink(w, w)
    c, rr = w / 2.0, np.hypot(d.X - w / 2, d.Y - w / 2)
    six = np.max([np.abs((d.X - c) * math.cos(a) + (d.Y - c) * math.sin(a)) for a in (0, TAU / 6, TAU / 3)], 0)
    d.lay(six < 31, 1)
    d.lay((six < 30) & (six > 26), 3)
    d.lay((six < 30) & (six > 28) & (d.X + d.Y < w), 5)
    d.lay((six < 25), np.where((np.floor(d.turn(c, c) * 12) % 2 == 0) & (rr > 9), 3, 2))
    d.lay(rr < 9, 4)
    d.cut((six < 25) & (six > 22.6))
    out = line((0, 0.05), (6, 1.10), (10, 1), (56, 1), (74, 0))
    r.flat(pics(d, D.LIGHT), lambda f: ((0, 1.3, 0), q_mul(q_axis("y", 30 + 0.7 * f), LIE), (out(f), out(f), 1), out(f) > 0.03), k=1.2, rest=LIE, both=True)
    beams = []
    for n in range(3):
        b = D.Ink(30, 84)
        v = (84 - b.Y) / 84.0
        u = (b.X - 15) / 14.0
        edge = 0.80 - 0.16 * v + 0.05 * np.sin(b.Y * 0.4 + 2.1 * n)
        ray = D._hash(np.floor((b.X + 40) / 2.6), 3 * n + 1, 4)                                    # strands side by side, each as high as it is
        there = (np.abs(u) < edge) & (v < 0.42 + 0.60 * ray)
        b.lay(there, 1)
        b.lay(there & (np.abs(u) < edge * 0.84), 2)
        b.lay(there & (np.abs(u) < edge * 0.60) & (ray > 0.30), 3)
        b.lay(there & (np.abs(u) < edge * 0.22) & (v < 0.70), 4)
        beams.append(pics(b, D.LIGHT))
    wide = line((3, 0.05), (9, 1.12), (14, 1), (36, 0.86), (52, 0.05))
    r.flat(beams, lambda f: ((0, 84 * 1.7 / 2 * 0.87, 0), None, (wide(f), 1.0, 1), 3 <= f < 52), k=1.7, draw=lambda f: f // 4)
    gold = matter((13, 24, 4), BRASS, 4, base=0.42, rise=0.40, planes=(7.0, 0.05), rim=0.30, grain=0.02)
    end = matter((9, 9, 4), BRASS, 6, base=0.66, rise=0.1, planes=None, rim=0.24)
    for i in range(6):
        a = 60.0 * i + 30
        tilt = line((2, 4), (10, 66), (16, 56), (54, 58), (70, 10))
        tall = line((2, 0.05), (9, 1.1), (14, 1), (56, 1), (70, 0.05))
        r.blocks([Box((0, 12, 0), (13, 24, 4), gold), Box((0, 25, 0), (9, 9, 4), end, q_axis("z", 45))], lambda f, a=a, tilt=tilt, tall=tall: ((20 * math.sin(math.radians(a)), 1, 20 * math.cos(math.radians(a))), q_mul(q_axis("y", a), q_axis("x", tilt(f))), tall(f), 2 <= f < 70))
    for i in range(6):
        x, z, born = D.rnd(i, 81, -24, 24), D.rnd(i, 82, -16, 18), 12 + 5 * i
        e = 5 - i % 2
        r.blocks([Box((0, 0, 0), (e, e, e), matter((e, e, e), D.LIGHT, 44, base=0.52, rise=0, planes=None, rim=0.14))],
                 lambda f, x=x, z=z, born=born: ((x + 4 * math.sin(f / 9.0 + x), 10 + 1.25 * max(0, f - born), z), q_mul(q_axis("y", 5 * f), q_axis("x", 45)), max(0.02, min(1, (f - born) / 4.0, (born + 40 - f) / 14.0)), born <= f < min(83, born + 40)))
    return r


def tear(ramp=D.VOID, w=76, h=44, frames=3):
    """A hole torn in the ground: nothing in it, a rim that is lit, threads that run out of it."""
    out = []
    for n in range(frames):
        d = D.Ink(w, h)
        u, v = (d.X - w / 2) / (w / 2 - 3), (d.Y - h / 2) / (h / 2 - 3)
        edge = 1 - np.abs(u) ** 1.6 + 0.30 * (D.noise(d.X + 31 * n, d.Y, 6.0, 5) - 0.5)
        deep = edge * 0.86 - np.abs(v)
        d.lay(deep > -0.13, 2)
        d.lay(deep > -0.06, 4)
        d.lay((deep > -0.02) & (v < 0.2), 5)
        d.lay(deep > 0.06, 1)
        d.lay(deep > 0.20, 0)
        for i in range(6):
            a = TAU * (i + 0.5) / 6 + 0.3 * n
            x, y = w / 2 + (w / 2 - 12) * math.cos(a) * 0.72, h / 2 + (h / 2 - 9) * math.sin(a) * 0.8
            d.under(d.stroke(x, y, w / 2 + (w / 2 - 2) * math.cos(a), h / 2 + (h / 2 - 2) * math.sin(a), 1.3, 0.3), 3)
        d.contour(1, 0)
        out.append(pics(d, ramp))
    return out


def shard_of_void(size, seed):
    return Box((0, 0, 0), size, matter(size, D.VOID, seed, base=0.16, planes=(6.0, 0.07), rise=0.08, rim=0.44, grain=0.02, veins=(6.0, 0.035, 0.34)))


def wave_void():
    """The ground tears open on nothing; broken pieces of it rise, hang in the air, are drawn back in, and the hole folds shut."""
    r = Play("Wave_Void", 96)
    x_, y_ = line((0, 0.1), (5, 1.16), (10, 1), (62, 1.0), (72, 1.08), (84, 0.6), (92, 0.1)), line((0, 0.02), (5, 1.20), (10, 1), (62, 1.0), (72, 0.5), (84, 0.12), (92, 0.02))
    r.flat(tear(), lambda f: ((0, 1.3, 0), None, (x_(f), y_(f), 1), f < 92), k=1.35, rest=LIE, draw=lambda f: f // 7)
    for i in range(9):
        size = [(19, 15, 17), (13, 18, 12), (15, 11, 13), (9, 12, 10)][i % 4]
        x, z, up, born = -36 + 9 * ((i * 4) % 9) + D.rnd(i, 91, -3, 3), D.rnd(i, 92, -13, 15), 24 + 7.5 * ((i * 5) % 9), 1 + i // 2
        back = 54 + 2 * i
        high = line((born, 0), (born + 9, 1.10), (born + 15, 1), (back, 1.03))

        def play(f, x=x, z=z, up=up, born=born, back=back, high=high, i=i):
            if f < born or f > back + 14:
                return (x, 0, z), None, 0.02, False
            g = max(0.0, (f - back) / 14.0) ** 1.8           # drawn back in, on a curl
            a = 1.9 * g
            px, pz = (x * math.cos(a) - z * math.sin(a)) * (1 - g), (x * math.sin(a) + z * math.cos(a)) * (1 - g)
            turn = min(f, born + 12) * 14 + max(0, f - born - 12) * 1.4 + 200 * g
            return (px, up * high(f) * (1 - g) + 2.0 * math.sin(f / 7.0 + i) - 5 * g, pz), q_mul(q_axis("y", turn * 0.7 + 50 * i), q_axis("x", turn * (1 if i % 2 else -1))), (min(1, (f - born) / 4.0) + 0.02) * (1 - 0.75 * g), True
        r.blocks([shard_of_void(size, 3 + i % 4)], play)
    r.flat(glint(D.VOID, 12, 2.2), lambda f: ((0, 8, 8), None, line((84, 0.1), (89, 1.3), (95, 0.1))(f), 84 <= f < 95), k=1.6)
    return r


def puffball(k, seed):
    """A mushroom that swells: a pale stalk, a cap in two storeys with spots on it."""
    cap = lambda size, s, base: matter(size, D.MOSS, s, base=base, planes=None, rise=0.18, rim=0.24, grain=0.03, spots=(5.0, 0.22, 0.30))
    a, b, c = (round(26 * k), round(14 * k), round(25 * k)), (round(17 * k), round(9 * k), round(16 * k)), (round(10 * k), round(15 * k), round(10 * k))
    return [Box((0, c[1] / 2.0, 0), c, matter(c, ["#2b2a1c", "#57543a", "#8b8660", "#b9b48a", "#dcd8b4", "#f3f0d8", "#ffffff"], 3, base=0.42, planes=None, rim=0.2, grain=0.05)),
            Box((0, c[1] + a[1] / 2.0 - 2, 0), a, cap(a, seed, 0.20), q_axis("y", 12)), Box((0, c[1] + a[1] + b[1] / 2.0 - 3, 0), b, cap(b, seed + 1, 0.27), q_axis("y", -9))]


def wave_poison():
    """Puffballs swell out of the ground and pop; what they let out hangs low in clumps, bubbles rising through it."""
    r = Play("Wave_Poison", 102)
    haze = [speckle(D.MOSS, 70, 46, 12, 1, share=q)[0] for q in (0.80, 0.74, 0.62, 0.50, 0.36, 0.22, 0.12)]
    for i, (x, z, k, born, pops) in enumerate(((-18, -6, 1.05, 0, 30), (17, -10, 1.25, 3, 36), (2, 15, 0.80, 5, 26))):
        big = line((born, 0.05), (born + 7, 1.12), (born + 12, 0.98), (pops - 8, 1.0), (pops - 3, 0.90), (pops, 1.30))
        r.blocks(puffball(k, 5 + 3 * i), lambda f, x=x, z=z, big=big, born=born, pops=pops, i=i: ((x, -2, z), q_mul(q_axis("z", 5 * math.sin(f / 4.0 + i)), q_axis("y", 30 * i)), (big(f) * (1 + 0.05 * math.sin(f / 2.0)), big(f), big(f) * (1 + 0.05 * math.sin(f / 2.0))), born <= f < pops))
        r.flat(haze, lambda f, x=x, z=z, k=k, pops=pops: ((x, 46 * 1.5 * k / 2 * 0.72, z + 8), None, line((pops, 0.55), (pops + 9, 1.05), (100, 1.18))(f), pops <= f < 101), k=1.5 * k, draw=lambda f, pops=pops: int(np.interp(f, (pops, pops + 8, 78, 100), (0, 2, 3, 6))))
        for j in range(3):
            size = (7, 6, 7)
            r.blocks([Box((0, 0, 0), size, matter(size, D.MOSS, 6, base=0.40, planes=None, rim=0.24))], thrown((x, 22 * k, z), (D.rnd(3 * i + j, 95, -1.6, 1.8), D.rnd(3 * i + j, 96, -0.9, 1.3)), D.rnd(3 * i + j, 97, 2.0, 3.6), pops, pops + 34, (300, 120, 200), 3))
    return r


def arrow_parts(long_=54, thick=4):
    """An arrow along +Z, its point ahead: an ash shaft, a steel head, three painted vanes."""
    size = (thick, thick, long_)
    vane = lambda w, h: matter((w, h, 13), VANE, 5, base=0.40, rise=0.0, planes=(5.0, 0.12), rim=0.2, sides=0.4)
    return [Box((0, 0, 0), size, matter(size, WOOD, 3, base=0.56, planes=(12.0, 0.05), rim=0.12, grain=0.05), None, False, False), Box((0, 0, long_ / 2.0 + 3), (7, 7, 7), matter((7, 7, 7), D.STEEL, 4, base=0.52, rim=0.3, planes=None), q_axis("z", 45), False, False),
            Box((0, 0, -long_ / 2.0 + 7), (13, 2, 13), vane(13, 2), None, False, False), Box((0, 0, -long_ / 2.0 + 7), (2, 13, 13), vane(2, 13), None, False, False)]


def wave_arrows():
    """Arrows fall out of the sky and stand in the ground, quivering, each with its puff of dust."""
    r = Play("Wave_Arrows", 108)
    puff = dust(w=48, h=30, salt=4, many=9)
    for i, (x, z, born, tip) in enumerate(((-24, -8, 0, 24), (6, -14, 3, 18), (-6, 12, 5, 28), (26, 6, 7, 20))):
        hits, stays = born + 11, 88 + 3 * i
        way = np.array((math.sin(math.radians(tip)), -math.cos(math.radians(tip)), 0.10 * (i % 3 - 1)))
        way /= np.linalg.norm(way)
        turn = q_mul(q_axis("y", math.degrees(math.atan2(way[0], way[2]))), q_axis("x", math.degrees(math.asin(-way[1]))))
        stand = np.array((x, 0.0, z)) - way * 25

        def play(f, stand=stand, way=way, turn=turn, born=born, hits=hits, stays=stays, i=i):
            if f < born or f >= stays + 12:
                return tuple(stand), turn, 0.02, False
            if f < hits:
                return tuple(stand - way * 30.0 * (hits - f)), turn, 1.0, True
            g = f - hits
            q = q_mul(turn, q_axis("x", 10.0 * math.exp(-g / 7.0) * math.cos(1.5 * g)))
            return tuple(stand + way * (4 * math.exp(-g / 2.0) - 0.8 * max(0, f - stays))), q, 1.0 if f < stays else max(0.02, 1 - (f - stays) / 12.0), True
        r.blocks(arrow_parts(), play)
        r.flat(puff, lambda f, x=x, z=z, hits=hits: ((x, 30 * 1.35 / 2 * 0.8, z + 6), None, 1.0, hits <= f < hits + 28), k=1.35, draw=lambda f, hits=hits: min(6, max(0, (f - hits) // 4)))
        for j in range(2):
            size = (6, 5, 6)
            r.blocks([lump(size, 3 + j, SOIL, base=0.44)], thrown((x, 3, z), (D.rnd(2 * i + j, 101, -1.4, 1.6), D.rnd(2 * i + j, 102, -0.7, 1.2)), D.rnd(2 * i + j, 103, 2.2, 3.6), hits, hits + 34, (380, 40, 240), 2.5))
    return r


def wave_blast():
    """The heart of an explosion: a crown of fire bursts out of the ground, stones and lava fly from it, a ring runs out along the earth, and
    dark smoke rolls up where it was."""
    r = Play("Wave_Blast", 96, 512)
    r.flat(scorch(96, 64, 5), lying((0, 1.2, 0), line((0, 0), (5, 1.12), (10, 1), (80, 1), (94, 0))), k=1.6, rest=LIE, draw=lambda f: 0 if f < 56 else 1)
    d = D.Ink(80, 80)
    rr = np.hypot(d.X - 40, d.Y - 40) * (1 + 0.10 * (D.noise(d.X, d.Y, 7.0, 4) - 0.5))
    d.lay((rr < 38) & (rr > 30), 2)
    d.lay((rr < 37) & (rr > 32.5), 3)
    d.lay((rr < 36.5) & (rr > 34.5), 4)
    d.contour(0, 0)
    r.flat(pics(d, D.HOT), lambda f: ((0, 2, 0), None, line((1, 0.3), (6, 1.5), (16, 2.35))(f), 1 <= f < 16), k=1.25, rest=LIE, both=True)
    big = [tongue(D.HOT, 40, 60, salt=1), tongue(D.HOT, 40, 60, salt=4, parts=((0.10, 1.0, 0.38), (-0.24, 0.80, 0.28)))]
    crown = [(-34, 4, 1.9, 30, 1, 0), (34, 2, 1.9, -30, 2, 1), (-17, -18, 2.3, 14, 0, 2), (18, -16, 2.4, -13, 1, 3), (0, -4, 2.9, 0, 0, 1), (-15, 20, 1.55, 18, 3, 4), (17, 22, 1.5, -18, 3, 5)]
    for i, (x, z, k, over, born, salt) in enumerate(crown):
        high = line((born, 0), (born + 5, 1.22), (born + 10, 1.0), (born + 18, 0.92), (born + 34, 0.34), (66, 0.26), (82, 0))
        wide = line((born, 0.5), (born + 4, 1.15), (born + 10, 1.0), (born + 34, 0.62), (82, 0.2))
        lean_ = line((born, 0.3), (born + 8, 1.15), (born + 18, 1), (born + 34, 0.4))

        def play(f, x=x, z=z, k=k, over=over, high=high, wide=wide, lean_=lean_, born=born):
            tall, a = 60 * k * high(f), over * lean_(f)
            return (x - math.sin(math.radians(a)) * tall / 2, tall / 2 * math.cos(math.radians(P.TILT)) * math.cos(math.radians(a)) + 1, z), q_mul(q_axis("z", a), LEAN), (wide(f), high(f), 1), f >= born and high(f) > 0.03
        r.flat(big[i % 2], play, k=k, draw=lambda f, salt=salt: f // 4 + salt)
    for i in range(12):
        size = [(20, 17, 18), (15, 13, 16), (12, 11, 12), (17, 12, 14)][i % 4]
        a = TAU * (i + D.rnd(i, 111, -0.3, 0.3)) / 12
        far = D.rnd(i, 112, 1.6, 3.6)
        part = coal(size, 2 + i % 4, COAL) if i % 3 else lump(size, 3 + i % 4, SOIL, base=0.44)
        r.blocks([part], thrown((12 * math.cos(a), 10, 9 * math.sin(a)), (far * math.cos(a), far * 0.8 * math.sin(a) + 0.2), D.rnd(i, 113, 4.6, 8.0), i % 3, 74 + i, (420, 70, 300), size[1] / 2.0))
    smoke = dust(["#0d0a0c", "#1f1a1c", "#393133", "#57494a", "#7a6764", "#a38c84", "#cbb5a8"], 64, 48, 7, 9, tones=(3, 2, 4), rim=0, many=12)
    for i, (x, z, k, born) in enumerate(((-20, -8, 2.0, 16), (18, -4, 2.2, 20), (0, 8, 1.7, 24))):
        r.flat(smoke, lambda f, x=x, z=z, k=k, born=born: ((x, 40 + 1.15 * max(0, f - born), z), None, line((born, 0.6), (born + 14, 1.05), (born + 56, 1.25))(f), born <= f < min(95, born + 56)), k=k, draw=lambda f, born=born: int(np.interp(f, (born, born + 14, born + 56), (0, 2.4, 6.9))))
    r.flat(flash(D.HOT, 24, 11), lambda f: ((0, 26, 20), None, line((0, 0.5), (3, 1.7), (8, 0.2))(f), f < 8), k=2.0)
    return r


def wave_hole():
    """A hole in the air over the middle of them, black with a rim of light, that draws dust and stones in on curls and folds shut."""
    r = Play("Wave_Hole", 102)
    w = 72
    discs = []
    for n in range(3):
        d = D.Ink(w, w)
        c = w / 2.0
        rr, a = np.hypot(d.X - c, d.Y - c), np.arctan2(d.Y - c, d.X - c)
        swirl = np.sin(3 * a + rr * 0.20 - TAU * n / 3)
        d.lay((rr < 34) & (swirl > 0.55 - 0.02 * (34 - rr)), 2)
        d.lay((rr < 30) & (swirl > 0.72 - 0.03 * (30 - rr)), 3)
        d.lay(rr < 23.5, 4)
        d.lay((rr < 23.5) & (d.X + d.Y < w * 1.02) & (rr > 20.5), 6)
        d.lay(rr < 20.5, 1)
        d.lay(rr < 18.5, 0)
        d.contour(0, 0)
        discs.append(pics(d, D.VOID))
    big = line((0, 0.05), (8, 1.18), (14, 1), (64, 1.06), (72, 1.2), (84, 0.12), (92, 0.02))
    r.flat(discs, lambda f: ((0, 74, 0), q_mul(LEAN, q_axis("z", -5.0 * f)), big(f), f < 92), k=1.75, draw=lambda f: f // 5)
    r.flat(tear(), lambda f: ((0, 1.3, 0), None, (big(f) * 1.1, big(f) * 1.1, 1), f < 88), k=1.35, rest=LIE, draw=lambda f: f // 7)
    for i in range(14):
        a, far, born = TAU * D.rnd(i, 121), D.rnd(i, 122, 74, 120), int(4 + 3.4 * i)
        size = [(14, 12, 13), (10, 9, 11), (8, 9, 8)][i % 3]

        def play(f, a=a, far=far, born=born):
            g = (f - born) / 26.0
            if g < 0 or g >= 1:
                return (0, 0, 0), None, 0.02, False
            q, b = 1 - g ** 1.7, a + 2.6 * g ** 1.4
            return (far * q * math.cos(b), 3 + 71 * g ** 1.3 + 16 * math.sin(math.pi * g), far * 0.8 * q * math.sin(b)), q_mul(q_axis("y", 15 * f), q_axis("x", 19 * f)), min(1.0, 6 * g + 0.05) * (0.25 + 0.75 * q), True
        r.blocks([shard_of_void(size, 3 + i % 3) if i % 2 else lump(size, 3 + i % 3, SOIL, base=0.42)], play)
    r.flat(glint(D.VOID, 16, 2.8), lambda f: ((0, 74, 10), None, line((86, 0.1), (92, 1.5), (101, 0.1))(f), 86 <= f < 101), k=1.8)
    return r


# ------------------------------------------------------------------------------------------------ a death: the body goes
BONE = ["#1f1a16", "#4d4236", "#86765c", "#bba985", "#e0d3b0", "#f6efd8", "#ffffff"]
BARK = ["#1a0f08", "#3d2413", "#6a4322", "#96682f", "#c08f49", "#e0bd7a", "#f8e6b8"]


def wisp(ramp, w=22, h=40, frames=5):
    """A small light that leaves: a round head with a hot heart, a tail that wavers under it."""
    out = []
    for n in range(frames):
        t = n / float(frames)
        d = D.Ink(w, h)
        cx, cy, r = w / 2.0, 10.0, 7.6
        for j in range(26):                                 # the tail, thinner and thinner
            q = j / 25.0
            d.lay(d.disc(cx + (1.2 + 4.0 * q) * math.sin(TAU * (0.9 * q - t)) * q, cy + 27 * q, r * (1 - q) ** 0.9 * 0.86 + 0.5), 3)
        d.lay(d.disc(cx, cy, r), 3)
        d.lay(d.disc(cx, cy, r - 2.0), 4)
        d.lay(d.disc(cx - 0.8, cy - 0.8, r - 4.0), 6)
        d.contour(1, 0)
        out.append(pics(d, ramp))
    return out


def leaves_it(r, ramp, born=8, end=70, high=128, k=1.25):
    """The light: it comes out of the middle, sways up and is gone; three sparks go after it."""
    way = lambda g: (9 * math.sin(g * 7.0) * g, 16 + high * g ** 1.25, 6)
    r.flat(wisp(ramp), lambda f: (way(max(0.0, (f - born) / float(end - born))), None, line((born, 0.1), (born + 7, 1.25), (born + 12, 1.0), (end - 14, 0.9), (end, 0.05))(f), born <= f < end), k=k, draw=lambda f: f // 4)
    for i in range(3):
        e = 5 - i
        r.blocks([Box((0, 0, 0), (e, e, e), matter((e, e, e), ramp, 40, base=0.62, planes=None, rim=0.1))],
                 lambda f, i=i: (tuple(np.array(way(max(0.0, (f - born - 7 - 5 * i) / float(end - born)))) + (0, -14 - 5 * i, 0)), q_mul(q_axis("y", 9 * f), q_axis("x", 45)), line((born + 8 + 5 * i, 0.1), (born + 14 + 5 * i, 1), (end - 6, 0.6), (end + 2, 0.05))(f), born + 8 + 5 * i <= f < end + 2))


def breaks(r, pieces, salt, end=66, spread=(34, 26), up=(3.0, 5.6), out=1.5):
    """The body breaks: its pieces are thrown out of where it lay, tumble, lie a moment and shrink away. pieces: [[Box ...], half its height, how high it starts]"""
    n = len(pieces)
    for i, (parts, half, y) in enumerate(pieces):
        a = TAU * (i * 0.618 + 0.13)
        q = 0.35 + 0.65 * D.rnd(i, salt)
        x, z = spread[0] * q * math.cos(a), spread[1] * q * math.sin(a)
        speed = out * (0.55 + 0.75 * D.rnd(i, salt + 1))
        r.blocks(parts, thrown((x, y, z), (speed * math.cos(a), speed * 0.8 * math.sin(a)), D.rnd(i, salt + 2, *up), 1 + i % 4, end + 2 * (i % 4), (D.rnd(i, salt + 3, -420, 420), D.rnd(i, salt + 4, -180, 180), D.rnd(i, salt + 5, -420, 420)), half, late=12))


def puffs(r, ramp, places, tones=(3, 2, 4), rim=1, k=1.8, salt=2):
    cloud = dust(ramp, salt=salt, tones=tones, rim=rim)
    for x, z, s, born in places:
        r.flat(cloud, lambda f, x=x, z=z, s=s, born=born: ((x, 44 * k * s / 2 * 0.80, z), None, 1.0, born <= f < born + 32), k=k * s, draw=lambda f, born=born: min(6, int(np.interp(f, (born, born + 31), (0, 6.9)))) if f >= born else 0)


def gone_dust():
    """What was alive: it falls to dust; clods and tufts of hide roll out of it, and a small warm light goes up."""
    r = Play("Gone_Dust", 74)
    hide = ["#1c120c", "#3f2a1c", "#6b4a30", "#95704a", "#bd9a6c", "#e0c79c", "#fbeed0"]
    lumps_ = [((13, 10, 12), 5), ((9, 8, 10), 4), ((15, 9, 10), 4.5), ((7, 7, 7), 3.5)]
    breaks(r, [([Box((0, 0, 0), s, matter(s, hide, 3 + j % 4, base=0.40, planes=(7.0, 0.10), rise=0.12, rim=0.26, grain=0.06), None, False)], h, 10 + 9 * (j % 3)) for j in range(13) for s, h in [lumps_[j % 4]]], 21, spread=(40, 28))
    puffs(r, D.DUST, ((-28, 12, 0.95, 0), (26, 14, 1.05, 3), (0, -16, 1.15, 5)))
    leaves_it(r, D.LIGHT)
    return r


def gone_bone():
    """What was bone: it falls apart; a skull and long bones tumble out of the dust, and a cold light goes up."""
    r = Play("Gone_Bone", 74)
    m = lambda s, seed, base=0.26: matter(s, BONE, seed, base=base, planes=(9.0, 0.08), rise=0.14, rim=0.22, grain=0.06, lift=0.30)
    dark = lambda s: matter(s, BONE, 8, base=0.02, planes=None, rise=0, rim=0.0, grain=0.02)
    skull = [Box((0, 0, 0), (17, 14, 16), m((17, 14, 16), 3), None, False), Box((3, -9, 0), (10, 5, 11), m((10, 5, 11), 4, 0.18), None, False), Box((8.2, -1, 4), (2, 5, 4), dark((2, 5, 4)), None, False), Box((8.2, -1, -4), (2, 5, 4), dark((2, 5, 4)), None, False)]
    long_ = lambda n, seed: [Box((0, 0, 0), (n, 5, 5), m((n, 5, 5), seed), None, False), Box((n / 2.0, 0, 0), (6, 8, 7), m((6, 8, 7), seed + 1, 0.34), None, False), Box((-n / 2.0, 0, 0), (6, 7, 8), m((6, 7, 8), seed + 1, 0.34), None, False)]
    rib = lambda n: [Box((0, 0, 0), (n, 4, 5), m((n, 4, 5), 6, 0.20), None, False)]
    breaks(r, [(skull, 7, 26), (long_(25, 3), 4, 14), (long_(21, 3), 4, 20), (long_(25, 3), 4, 10), (rib(17), 2.5, 22), (rib(14), 2.5, 16), (rib(17), 2.5, 28), (rib(14), 2.5, 12), (rib(10), 2.5, 24), (rib(10), 2.5, 18)], 31, spread=(34, 24), up=(3.4, 6.0))
    puffs(r, BONE, ((-26, 10, 0.85, 0), (24, 14, 0.95, 3)), tones=(3, 2, 4))
    leaves_it(r, SKY)
    return r


def gone_wood():
    """What was wood and leaf: it splits; chips, bark and leaves are thrown, and a green light goes up."""
    r = Play("Gone_Wood", 76)
    m = lambda s, seed, base=0.40: matter(s, BARK, seed, base=base, planes=(5.0, 0.12), rise=0.08, rim=0.24, grain=0.07)
    rod, slab, block = lambda n: ([Box((0, 0, 0), (n, 6, 5), m((n, 6, 5), 3, 0.46), None, False)], 3, 18), lambda: ([Box((0, 0, 0), (19, 5, 13), m((19, 5, 13), 5, 0.30), None, False)], 2.5, 12), lambda: ([Box((0, 0, 0), (13, 10, 12), m((13, 10, 12), 6), None, False)], 5, 16)
    breaks(r, [rod(27), slab(), rod(21), block(), rod(25), slab(), rod(17), block(), rod(21), slab()], 41, spread=(36, 26), up=(3.6, 6.2), out=1.8)
    for i in range(9):                                      # leaves, that take their time
        a = TAU * i * 0.618
        x, z, up, born, turn = 26 * math.cos(a), 20 * math.sin(a), 34 + 9 * (i % 4), 2 + i % 5, D.rnd(i, 45, -3, 3)
        r.blocks(leaf_parts(3 + i % 2)[:1], lambda f, x=x, z=z, a=a, up=up, born=born, turn=turn, i=i: ((x + 0.55 * (f - born) * math.cos(a) + 6 * math.sin(f / 6.0 + i), max(2.0, 14 + up * math.sin(min(1.0, (f - born) / 16.0) * math.pi / 2) - max(0, f - born - 16) * 0.95), z + 0.4 * (f - born) * math.sin(a)),
                 q_mul(q_axis("y", 40 * i + turn * f), q_axis("z", 28 * math.sin(f / 5.0 + i))), min(1.0, (75 - f) / 10.0), born <= f < 75))
    puffs(r, D.DUST, ((0, 10, 1.0, 0),))
    leaves_it(r, D.MOSS)
    return r


def gone_void():
    """What came out of the void: it cracks into black glass that lifts off the ground, folds into itself and is gone; what light there was in it goes last."""
    r = Play("Gone_Void", 76)
    for i in range(14):
        size = [(17, 21, 15), (12, 16, 13), (15, 12, 14), (9, 13, 9)][i % 4]
        a = TAU * i * 0.618
        q = 0.35 + 0.65 * D.rnd(i, 61)
        x, z, y, born, up = 38 * q * math.cos(a), 26 * q * math.sin(a), 8 + 8 * (i % 4), i % 4, 34 + 8 * ((i * 5) % 7)
        back = 34 + 2 * (i % 7)

        def play(f, x=x, z=z, y=y, born=born, up=up, back=back, i=i):
            if f < born or f > back + 20:
                return (x, y, z), None, 0.02, False
            rise = D.out(min(1.0, (f - born) / 20.0), 2.2)
            g = max(0.0, (f - back) / 20.0) ** 1.6
            a = 2.6 * g
            px, pz = (1 + 0.45 * rise) * (x * math.cos(a) - z * math.sin(a)) * (1 - g), (1 + 0.45 * rise) * (x * math.sin(a) + z * math.cos(a)) * (1 - g)
            return (px, y + up * rise + (64 - y - up) * g, pz), q_mul(q_axis("y", 5.5 * f + 50 * i), q_axis("x", (4 if i % 2 else -4) * f)), 1 - 0.85 * g, True
        r.blocks([shard_of_void(size, 3 + i % 4)], play)
    r.flat(tear(w=64, h=40), lambda f: ((0, 1.3, 0), None, (line((0, 0.2), (6, 1.1), (30, 1), (50, 0.1))(f), line((0, 0.2), (6, 1.1), (30, 0.9), (50, 0.04))(f), 1), f < 50), k=1.5, rest=LIE, draw=lambda f: f // 7)
    r.flat(glint(D.VOID, 12, 2.2), lambda f: ((0, 64, 8), q_axis("z", 2.0 * f), line((50, 0.1), (58, 2.0), (64, 1.3), (75, 0.05))(f), 50 <= f < 75), k=1.8)
    return r


def gone_ember():
    """What had a fire in it: it goes out; coals roll away and darken, smoke comes off them, and the last of the fire goes up."""
    r = Play("Gone_Ember", 76)
    shapes = [(15, 12, 14), (11, 10, 12), (9, 8, 9), (13, 9, 11)]
    breaks(r, [([coal(shapes[j % 4], 3 + j % 4)], shapes[j % 4][1] / 2.0, 10 + 9 * (j % 3)) for j in range(12)], 51, spread=(38, 27), up=(3.0, 5.6))
    puffs(r, COAL, ((-24, 10, 0.95, 2), (22, 14, 1.0, 6), (2, -12, 1.1, 0)), tones=(3, 2, 4), rim=0)
    leaves_it(r, D.HOT)
    return r


GONE = {"dust": gone_dust, "bone": gone_bone, "wood": gone_wood, "void": gone_void, "ember": gone_ember}
# what they are made of, by their names in the rules; everybody else falls to dust
MADE = {"bone": ["Skeleton Archer", "Zombie", "Ghoul"], "wood": ["Root Spirit", "Hedera", "Mosshorn"], "ember": ["Magma Toad", "Firesteel Golem"],
        "void": ["Aberrant Brute", "Void Larva", "Void Crawler", "Voidtaken Goblin", "Void Spectre", "Void Eye", "Void Necromancer", "Void Tentacle", "Void Fiend", "Voidtaken Bear", "Void Guardian", "Great Void Eye"]}


WAVES = {"fire": wave_fire, "ice": wave_ice, "earth": wave_earth, "wind": wave_wind, "storm": wave_storm, "arcane": wave_arcane, "light": wave_light, "void": wave_void, "poison": wave_poison,
         "arrows": wave_arrows, "blast": wave_blast, "hole": wave_hole}


# word -> how it goes (stage/Waves.java), blocks from one row to the next, how much of a row a cell fills, its size, how long after it begins it strikes (ms), the most cells
#   wall     rows across the lane, the next after the one before: it rolls            jumps   one strike at a time, from side to side
#   whirls   a few cells that go all the way themselves, weaving                      files   a file of them to each body, the last under it
#   round    a round drawn about all of them, cell by cell                            closes  from outside inward to their middle
#   here and there    all over the ground they stand on, in no order
ROWS = {"fire": ("wall", 1.15, 2.05, 1.0, 50, 24), "ice": ("wall", 1.20, 2.05, 1.0, 50, 22), "earth": ("wall", 1.25, 2.10, 1.0, 50, 22), "wind": ("whirls", 1.0, 1.6, 1.42, 60, 5), "storm": ("jumps", 1.15, 1.6, 1.25, 0, 12),
        "arcane": ("round", 1.45, 1.40, 1.0, 120, 14), "light": ("files", 1.30, 1.45, 1.0, 90, 22), "void": ("closes", 1.45, 1.45, 1.0, 90, 18), "poison": ("here and there", 1.5, 1.5, 1.0, 330, 16),
        "arrows": ("here and there", 1.4, 1.4, 1.0, 185, 18), "blast": ("wall", 1.0, 2.0, 1.15, 40, 1), "hole": ("wall", 1.0, 2.0, 1.0, 90, 1)}
HEART = {"fire": "blast", "wind": "hole", "void": "hole"}               # what stands in the middle where it does not run but drops
# a move whose wave is not its element's own (y4: a boss's great move that has a scene of its own names nothing here)
OF = {"Arrow Rain": "arrows", "Skyfall": "arrows", "Volley": "arrows", "Dirge": "arcane", "Burst": "poison", "Shriek": "poison", "Rift Roar": "void", "Great Stare": "void", "Black Hole": "wind"}


def export_waves():
    """The cells, each with its twin for the enemies' waves, and rpg/waves.json."""
    import json
    looks = {}
    for word, make in WAVES.items():
        model, atlas, clips, many = make().build()
        name, ms = "Wave_" + word.capitalize(), int(round(clips["Play"]["duration"] * 1000 / 60.0))
        box = {"Min": {"X": -1.2, "Y": 0.0, "Z": -1.2}, "Max": {"X": 1.2, "Y": 2.4, "Z": 1.2}}
        P.write_model(name, "Rpg_" + name, model, atlas, clips, name, box)
        other, clip = B.mirrored(model, clips["Play"])
        P.write_model(name + "_L", "Rpg_" + name + "_L", other, None, {"Play": clip}, name, box)
        way, step, wide, size, lead, most = ROWS[word]
        assert many * most <= 900, "%s: %d cells of %d nodes are too much at once" % (word, most, many)
        looks[word] = {"what": " ".join(make.__doc__.split()), "model": "Rpg_" + name, "way": way, "ms": ms, "step": step, "wide": wide, "size": size, "lead": lead, "most": most, "nodes": many}
        if word in HEART:
            looks[word]["heart"] = HEART[word]
        print("%-9s Rpg_%s, %d nodes, texture %s" % (word, name, many, atlas.shape[1::-1]))
    gone = {}
    for word, make in GONE.items():
        model, atlas, clips, many = make().build()
        name = "Gone_" + word.capitalize()
        P.write_model(name, "Rpg_" + name, model, atlas, clips, name, {"Min": {"X": -1.2, "Y": 0.0, "Z": -1.2}, "Max": {"X": 1.2, "Y": 2.4, "Z": 1.2}})
        gone[word] = {"what": " ".join(make.__doc__.split()), "model": "Rpg_" + name, "ms": int(round(clips["Play"]["duration"] * 1000 / 60.0)), "nodes": many, "who": MADE.get(word, [])}
        print("%-9s Rpg_%s, %d nodes, texture %s" % (word, name, many, atlas.shape[1::-1]))
    with open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "waves.json"), "w") as f:
        json.dump({"about": "What runs along the ground when a move reaches a whole rank or side (stage/Waves.java, world/WaveCue.java). Written by design/render/marks6.py; never by hand. looks, by "
                            "word: model, one cell of the wave (its clip Play is its whole life; _L is the same for a wave that runs the other way); way: how it goes there (wall, jumps, whirls, files, round, "
                            "closes, here and there: Waves); most: so many cells at the most, nodes: of so many nodes each (24 and 900 in all is what his machine is asked to bear); ms: how long that is; step: blocks from one row to "
                            "the next; wide: how much of a row one cell fills; size: how large it stands; lead: how long after it begins it strikes, ms; heart: the one great cell in the middle of a wave that "
                            "does not run but drops. of: a move's look by its name in the rules, before its element's own. gone: what a body goes in once it is down, by what it is made of (who: their names in the rules; anybody else: dust).",
                   "looks": looks, "of": OF, "gone": gone}, f, indent=1)
        f.write("\n")

