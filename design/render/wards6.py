"""What a friend gives (Dec 24, 2026): the shields a body wears, the mends, the gifts. Angel's film of Dec 23 showed the shield of light as
five yellow hoops, every mend as the game's white crosses, which never ended, and every rally, roar and free move as one grey swirl.

    shields     what is worn (rpg/worn.json: ward, iron, rock, slabs, face ...). A shield is a few plates that stand round the body and
                sway, open toward the eye, so that who wears it is seen. How much of it is left is seen: three plates whole, three
                cracked, one. Its clips: On, Loop3 .. Loop1, Hit3 .. Hit1 (struck, and it holds), Fall2 and Fall1 (struck, and it has come
                down to that), Break (struck, and it is gone: it bursts), Off (its time is over: it folds up)
    mends       what lands on a friend (rpg/props.json, rpg/look.json effects.aid, rpg/forms.json): leaves and buds that rise round him
    gifts       the same, one for each thing that is given

python3 wards6.py shield [names]        each shield on a stand-in of ours, at fight size, in its moments
python3 wards6.py export                the pack's files (worn3.py export and prop3.py export call this module)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
import hawk5 as K
import mat3 as M3
import prop3 as P
import sculpt as S
import worn3 as W
from blocky import Node, Shape, q_axis, q_mul

import fx_draw as D

PX = 64
TAU = 2 * math.pi
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
LIGHT = [rgb(c) for c in D.LIGHT]


# ------------------------------------------------------------------------------------------------ paint on blocks
def tone(ramp, k):
    """Colours of a ramp: k 0 (its darkest) to 1 (its lightest), in steps, so that a surface is planes and not a haze."""
    c = np.array(ramp, float)
    k = np.clip(np.round(np.asarray(k, float) * 18) / 18, 0, 1) * (len(ramp) - 1)
    lo = np.minimum(np.floor(k).astype(int), len(ramp) - 2)
    return c[lo] + (c[lo + 1] - c[lo]) * (k - lo)[..., None]


def painted(size, at, value, ramp, cut=None):
    """A painter for a box: value(p, n, frame) is how light it is at p (texels in its piece's own frame: the box sits at `at` there)."""
    def paint(face, w, h, frame=None):
        p, n = K.places(size, face, w, h)
        p = p + np.array(at, float)
        k = value(p, n, frame or 0)
        a = np.where(cut(p, n, frame or 0), 0.0, 255.0) if cut else np.full((h, w), 255.0)
        return np.dstack([tone(ramp, k), a]).round().astype(np.uint8)
    return paint


def box(parent, name, size, at, value, ramp, frames=1, glow=True, rot=B.QI, off=None, cut=None):
    """A box whose middle lies at `at` in its parent's frame. off: where the painter has it, if it is not that."""
    n = Node(name, pivot=at, rot=rot, shape=Shape("box", size, shading="fullbright" if glow else "flat", frames=frames, transparent=cut is not None,
                                                 painter=painted(size, at if off is None else off, value, ramp, cut)))
    parent.add(n)
    return n


def near(x, y, line):
    """How far each point is from a line of points."""
    best = np.full(np.broadcast(x, y).shape, 1e9)
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy or 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(x - x0 - dx * t, y - y0 - dy * t))
    return best


# ------------------------------------------------------------------------------------------------ the shield of light
class Heater:
    """A heater shield of light: two halves that meet in a ridge, even steps to its point, raised corners; a rim of dark bronze all the way
    round, a field of deep amber, one large sun on it with a gem of light for its heart. Its frame: x across, y up from its point, z out of
    its face. Its pictures: whole, cracked, struck."""
    ROWS = ((33, 74, 24), (22, 33, 18), (11, 22, 12), (0, 11, 6))               # from, to, how wide a half is there
    EAR = (13, 24, 74, 78)                                                      # the raised corner of a half: across, up
    MARK = 47                                                                   # how high the sun sits
    CRACKS = ([(-17, 80), (-9, 64), (-14, 52), (-5, 40), (-10, 27), (-5, 18)], [(-14, 52), (-26, 46)], [(15, 80), (9, 66), (16, 55), (6, 43), (11, 31), (4, 20)], [(16, 55), (26, 50)], [(6, 43), (-5, 40)])

    def __init__(self, name):
        self.name = name
        self.node = Node(name)
        self.parts = []
        for side, s in (("L", -1), ("R", 1)):
            half = self.node.add(Node(name + side, rot=q_axis("y", s * 13)))
            for i, (y0, y1, wide) in enumerate(self.ROWS):
                self.parts.append(box(half, "%s%s%d" % (name, side, i), (wide, y1 - y0, 6), (s * wide / 2, (y0 + y1) / 2, 0), self.field(s), LIGHT, 3))
            x0, x1, y0, y1 = self.EAR
            self.parts.append(box(half, "%s%sE" % (name, side), (x1 - x0, y1 - y0, 6), (s * (x0 + x1) / 2, (y0 + y1) / 2, 0), self.field(s), LIGHT, 3))
        self.parts.append(box(self.node, name + "S", (13, 13, 5), (0, self.MARK, 4), self.gem, LIGHT, 3, rot=q_axis("z", 45), off=(0, 0, 0)))

    def inside(self, u, y):
        """How far a point of the face is from the outline, texels (u: from the ridge outward)."""
        far = np.full(u.shape, 99.0)
        for k, (y0, y1, wide) in enumerate(self.ROWS):
            here = (y >= y0) & (y < y1)
            below = self.ROWS[k + 1][2] if k + 1 < len(self.ROWS) else 0
            d = np.minimum(wide - u, np.where(u > below, y - y0, np.hypot(np.maximum(0, below - u), y - y0)))
            far = np.where(here, d, far)
        x0, _x1, top, high = self.EAR
        near_top = np.where(u >= x0, high - y, np.hypot(np.maximum(0, x0 - u), np.maximum(0, top - y)) if False else top - y)
        near_top = np.where((u < x0) & (y >= top - 9), np.minimum(near_top, top - y), near_top)
        return np.minimum(np.where(y >= top, np.minimum(self.ROWS[0][2] - u, u - x0), far), near_top)

    def sun(self, x, y):
        """Eight rays round its heart: how far inside a ray, texels (under 0: outside)."""
        dx, dy = np.abs(x), np.abs(y)
        ray = lambda a, b, long, wide: np.minimum(wide * (1 - a / long) - b, long - a)
        r = np.maximum(ray(dx, dy, 18.5, 6.0), ray(dy, dx, 21.5, 6.0))
        p, q = np.abs(x + y) * 0.7071, np.abs(x - y) * 0.7071
        return np.maximum.reduce([r, ray(p, q, 14.5, 4.6), ray(q, p, 14.5, 4.6)])

    def field(self, s):
        def value(p, n, frame):
            u, y = np.abs(p[..., 0]), p[..., 1]
            if abs(n[2]) < 0.5:
                k = np.full_like(u, 0.40 if n[1] > 0 else 0.10 if s < 0 else 0.04)
                k = np.where(np.abs(p[..., 2]) > 2, 0.0, k)
                return self.state(k, p, n, frame)
            edge = self.inside(u, y)
            k = (0.285 if s < 0 else 0.175) + 0.0022 * (y - 38)                       # the half that looks at the light, the one that does not
            k = k + 0.055 * (np.floor((y + 0.9 * s * u + 90) / 14) % 2)              # facets, aslant
            k = np.where(edge < 4.6, 0.46 if s < 0 else 0.34, k)                    # a thread of light inside the rim
            k = np.where(edge < 3.2, 0.13 if s < 0 else 0.09, k)                    # the rim: bronze, dark at its edge
            k = np.where(edge < 1.6, 0.0, k)
            k = np.where((u < 1.2) & (edge > 3.2), k + 0.10, k)                     # the ridge
            if n[2] < 0:
                return self.state(k - 0.10, p, n, frame)
            m = self.sun(p[..., 0], y - self.MARK)
            k = np.where(m > -1.7, 0.0, k)
            k = np.where(m > 0, 0.66 if s < 0 else 0.54, k)
            return self.state(k, p, n, frame)
        return value

    def state(self, k, p, n, frame):
        if frame == 1 and abs(n[2]) > 0.5:
            d = np.minimum.reduce([near(p[..., 0], p[..., 1], c) for c in self.CRACKS])
            k = np.where(d < 3.1, np.maximum(k, 0.60), k)
            k = np.where(d < 1.8, 0.0, k)
        if frame == 2:
            k = np.clip(0.26 + 0.66 * k, 0, 1)
        return k

    def gem(self, p, n, frame):
        r = np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1]))
        k = np.where(r > 5.4, 0.0, np.where(r > 3.6, 0.62, 0.86))
        if abs(n[2]) < 0.5:
            k = np.full(p.shape[:2], 0.46 if n[1] > 0 or n[0] < 0 else 0.10)
        return np.clip(k + (0.1 if frame == 2 else 0), 0, 1)


# ------------------------------------------------------------------------------------------------ a shield that is worn: its plates, its clips
ON, LOOP, HIT, FALL, BREAK, OFF = 32, 144, 26, 40, 40, 20      # frames, sixty a second
UNDER = W.UNDER
WHOLE, CRACKED, STRUCK = 0, 1, 2                               # a plate's three pictures
# where the plates stand round a body, in blocks (toward the enemies, up to a plate's foot, toward the eye), and how far each is turned from the eye
AROUND = {"": ((0.82, 0.36, 0.30, 34), (-0.72, 0.40, 0.12, -38), (0.10, 0.62, -0.70, 4)),
          "_Beast": ((1.74, 0.30, 0.34, 40), (-1.62, 0.34, 0.10, -42), (0.02, 0.52, -0.92, 6))}


def ease(a, b, f):
    return K.ease(a, b, f)


def conj(q):
    return (q[0], -q[1], -q[2], -q[3])


def turn_of(chain):
    q = B.QI
    for n in chain:
        q = q_mul(q, n.rot)
    return q


class Shield:
    """Plates round a body and what they do. make(name): a plate (its node, its parts, foot first, by .parts). chips: the material crumbs
    that fly off a blow."""

    def __init__(self, name, make, around, chips=(LIGHT, True), seed=11, heavy=1.0):
        self.name, self.seed, self.heavy = name, seed, heavy
        self.root, self.lift = Node("Root"), Node("Lift")
        self.root.add(self.lift)
        self.plates = []
        for k, (x, y, z, yaw) in enumerate(around):
            p = make("ABC"[k])
            p.at, p.yaw = np.array((x, y, z)) * PX, yaw
            p.node.pivot, p.node.rot = tuple(p.at), q_axis("y", yaw)
            self.lift.add(p.node)
            self.plates.append(p)
        ramp, glow = chips
        self.chips = []
        for i in range(7):
            size = 5 + (i * 3) % 4
            v = 0.34 + 0.09 * (i % 4)
            self.chips.append(box(self.lift, "Chip%d" % i, (size, size, size), tuple(self.plates[0].at + (0, 40, 4)), lambda p, n, f, v=v: np.full(p.shape[:2], v + 0.22 * n[1] - 0.10 * n[0]), ramp, glow=glow, rot=q_mul(q_axis("y", 40 * i), q_axis("x", 35))))
        self.chain = {}
        def walk(n, up):
            self.chain[n.name] = up
            for c in n.children:
                walk(c, up + [n])
        walk(self.root, [])
        self.at = {}                                            # where each part's middle is, from the model's floor
        for p in self.plates:
            for n in p.parts:
                m = np.zeros(3)
                q = B.QI
                for a in self.chain[n.name] + [n]:
                    m = m + B.q_to_mat(q)[:3, :3] @ np.array(a.pivot)
                    q = q_mul(q, a.rot)
                self.at[n.name] = m

    # ---- the model
    def finish(self, width=256):
        """The model, its texture, how far each part's pictures step. The second and third plate show the first one's texture."""
        shapes = {n.name: n.shape for n in self.root.walk()}
        first, own = {}, {}
        for p in self.plates[1:]:
            for n, of in zip(p.parts, self.plates[0].parts):
                assert n.shape.size == of.shape.size, (n.name, of.name)
                first[n.name], own[n.name], n.shape.faces = of.name, n.shape.faces, []
        atlas, w, h = B.pack_atlas([self.root], width=width)
        assert h <= 512, "%s: its texture is %d px tall" % (self.name, h)
        for n, of in first.items():
            shapes[n].faces, shapes[n].layout = own[n], dict(shapes[of].layout)
        self.stride = {n: s.frame_stride() for n, s in shapes.items() if s is not None and s.kind != "none" and s.frames > 1}
        self.clips = {}
        for name in ("On", "Loop1", "Loop2", "Loop3", "Hit1", "Hit2", "Hit3", "Fall1", "Break", "Break1", "Off", "Off1"):
            self.clips[name] = self.clip(name)
        self.lift.pivot = (0, -UNDER, 0)
        return B.to_json([self.root]), atlas, self.clips, B.count_nodes([self.root])

    # ---- how a plate moves
    def sways(self, i, f):
        t = f / LOOP
        a = math.radians(5.5 * math.sin(TAU * t))
        x, y, z = self.plates[i].at
        off = np.array((x * math.cos(a) + z * math.sin(a) - x, 2.6 * math.sin(TAU * (t + i / 3)) - 2.6 * math.sin(TAU * i / 3), -x * math.sin(a) + z * math.cos(a) - z))
        return off, math.degrees(a) + 3.0 * (math.sin(TAU * (t + 0.2 * i)) - math.sin(TAU * 0.2 * i))

    def clip(self, name):
        kind, count = name.rstrip("123"), int(name[-1]) if name[-1].isdigit() else 3
        length = {"On": ON, "Loop": LOOP, "Hit": HIT, "Fall": FALL, "Break": BREAK, "Off": OFF}[kind]
        a = B.AbsAnim(length, [self.root], hold_last=kind != "Loop")
        for f in (0, length):
            a.pos("Lift", f, (0, UNDER, 0), smooth=False)
        rng = np.random.default_rng(self.seed)
        there = [0, 1, 2] if count > 1 or kind == "On" else [0]
        still = CRACKED if count < 3 else WHOLE
        tracks = {}
        note = lambda n, what, f, v: tracks.setdefault((n, what), []).append((f, tuple(float(x) for x in v)))
        for i, p in enumerate(self.plates):
            bursts = kind == "Break" and i in there or kind == "Fall" and i > 0
            gone = i not in there and not bursts
            for n in p.parts:
                a.visible(n.name, 0, not gone and not (kind == "On" and i))
            if gone:
                continue
            for f in range(0, length + 1):
                off, more = self.moves(kind, i, f, count)
                note(p.node.name, "pos", f, off)
                note(p.node.name, "rot", f, q_mul(q_axis("y", more[1]), q_mul(p.node.rot, q_mul(q_axis("x", more[0]), q_axis("z", more[2])))))
            self.lights(a, kind, i, count, still, length)
            if kind == "On" and i:
                for n in p.parts:
                    a.visible(n.name, 4 * i, True)
            if kind == "Off":
                for n in p.parts:
                    a.visible(n.name, length - 1, False)
            if bursts:
                self.burst(a, p, 2 if kind == "Break" else 1 + 3 * (i - 1), length, rng, note)
        self.crumbs(a, kind, length, rng, note)
        for (n, what), track in tracks.items():
            rest = {"rot": None, "pos": (0, 0, 0), "big": (1, 1, 1)}[what]
            if rest is not None and all(max(abs(x - y) for x, y in zip(v, rest)) < 1e-4 for _f, v in track):
                continue
            write = {"rot": a.rot, "pos": a.pos, "big": a.stretch}[what]
            for f, v in K.fewer(track, {"rot": 0.8 if kind != "Break" else 4.0, "pos": 0.4 if kind != "Break" else 1.2, "big": 0.08}[what]):
                write(n, f, v, smooth=False)
        j = a.to_json()
        for tr in j["nodeAnimations"].values():
            for ch, places in (("position", 2), ("shapeStretch", 3), ("orientation", 4)):
                for key in tr[ch]:
                    key["delta"] = {k: round(v, places) for k, v in key["delta"].items()}
        return j

    def moves(self, kind, i, f, count):
        """How far a plate is from its place and how much more it is turned (x, y, z degrees)."""
        p = self.plates[i]
        out = np.array((math.sin(math.radians(p.yaw)), 0, math.cos(math.radians(p.yaw))))         # the way its face looks
        if kind == "Loop":
            off, yaw = self.sways(i, f)
            return off, (0, yaw, 0)
        if kind == "On":                                                    # it flies in from outside and above, edge on, and locks
            k = min(1.0, max(0.0, (f - 4 * i) / 12.0))
            q = 1 - (1 - k) ** 2.6
            back = math.sin(math.pi * min(1.0, max(0.0, (f - 4 * i - 12) / 10.0))) * (1 - ease(4 * i + 12, 4 * i + 22, f) * 0.4)
            side = np.array((p.at[0], 0, p.at[2])) / (np.linalg.norm((p.at[0], 0, p.at[2])) or 1)
            return side * (46 * (1 - q)) + np.array((0, 62 * (1 - q), 0)) - out * 5.0 * back, (0, (1 - q) * (90 - abs(p.yaw)) * (1 if i != 1 else -1), 0)
        if kind in ("Hit", "Fall"):                                         # the one on that side is knocked in, and swings back
            t = f / 60.0
            hard = 1.0 if i == 0 else 0.22
            swing = math.exp(-t * 9.0) * math.cos(t * 26.0 - 0.9) / math.cos(0.9) if f else 0.0
            come = min(1.0, f / 2.0)
            last = 1 - ease(18, 26, f)
            return -out * 13.0 * hard * swing * come * last * self.heavy, (-9.0 * hard * swing * come * last, 7.0 * hard * swing * come * last, 5.0 * hard * swing * come * last)
        if kind == "Off":                                                   # its time is over: it turns on edge, rises a little and is gone
            k = min(1.0, f / (OFF - 2.0))
            return np.array((0, 16 * k * k, 0)), (0, (92 - abs(p.yaw)) * k ** 1.6 * (1 if i != 1 else -1), 0)
        return np.zeros(3), (0, 0, 0)

    def lights(self, a, kind, i, count, still, length):
        """Which picture each part shows: struck, a light that runs down it as it locks and once in every loop."""
        p = self.plates[i]
        pic = lambda n, f, k: a.uv(n.name, f, 0, (1 - k) * self.stride[n.name])
        high = lambda n: self.at[n.name][1] - p.at[1]                       # how high up the plate a part is
        for n in p.parts:
            pic(n, 0, STRUCK if kind in ("Hit", "Fall", "Break") and (i == 0 or kind != "Hit" or count == 2) else still)
            down = int(round((1 - max(0.0, min(1.0, high(n) / 78.0))) * 7))
            if kind == "On":
                at = 4 * i + 11 + down
                pic(n, at, STRUCK)
                pic(n, at + 5, WHOLE)
            elif kind == "Loop":
                at = 20 + 44 * i + down * 2
                pic(n, at, STRUCK)
                pic(n, at + 4, still)
                pic(n, length, still)
            elif kind in ("Hit", "Fall"):
                pic(n, 5 + down // 2, still)
            elif kind == "Break":
                pic(n, 6, CRACKED)

    def burst(self, a, p, start, length, rng, note):
        """A plate goes to pieces: each part on an arc of its own, out from the body, down, tumbling, and small at the last."""
        out = np.array((p.at[0], p.at[2]))
        out = out / (np.linalg.norm(out) or 1)
        for n in p.parts:
            up = self.chain[n.name]
            inward = B.q_to_mat(turn_of(up))[:3, :3].T                      # from the model's frame into its parent's
            side = np.array((-out[1], out[0])) * rng.uniform(-1.0, 1.0)
            push = (out * rng.uniform(0.6, 1.5) + side * 0.9) * self.heavy ** 0.5
            half = max(3.0, min(n.shape.size) / 2)
            keys = P.flight(self.at[n.name][1], push, rng.uniform(0.6, 2.6), half, rng.uniform(6, 13), length - 2 - start)
            ax, bx = rng.uniform(0.4, 1.0) * rng.choice((-1, 1)), rng.uniform(0.3, 1.0) * rng.choice((-1, 1))
            note(n.name, "pos", 0, (0, 0, 0))
            note(n.name, "rot", 0, n.rot)
            note(n.name, "big", 0, (1, 1, 1))
            for f, off, turn in keys:
                if start + f == 0:
                    continue
                note(n.name, "pos", start + f, inward @ np.array(off))
                note(n.name, "rot", start + f, q_mul(n.rot, q_mul(q_axis("x", turn * ax), q_axis("z", turn * bx))))
                k = max(0.0, (start + f - (length - 14)) / 12.0)
                note(n.name, "big", start + f, (max(0.03, 1 - k),) * 3)
            a.visible(n.name, length - 1, False)

    def crumbs(self, a, kind, length, rng, note):
        p = self.plates[0]
        out = np.array((math.sin(math.radians(p.yaw)), math.cos(math.radians(p.yaw))))
        for i, n in enumerate(self.chips):
            flies = kind in ("Hit", "Fall", "Break") and i < {"Hit": 5, "Fall": 7, "Break": 7}[kind]
            a.visible(n.name, 0, flies)
            if not flies:
                continue
            a.visible(n.name, length - 1, False)
            side = np.array((-out[1], out[0])) * rng.uniform(-1.4, 1.4)
            keys = P.flight(n.pivot[1], out * rng.uniform(1.0, 2.6) + side, rng.uniform(1.4, 3.8), 3.0, rng.uniform(12, 22), min(length - 2, 34))
            ax, bx = rng.uniform(0.4, 1.0) * rng.choice((-1, 1)), rng.uniform(0.3, 1.0) * rng.choice((-1, 1))
            end = keys[-1][0]
            for f, off, turn in keys:
                note(n.name, "pos", f, off)
                note(n.name, "rot", f, q_mul(n.rot, q_mul(q_axis("x", turn * ax), q_axis("z", turn * bx))))
                note(n.name, "big", f, (max(0.03, min(1.0, (end - f) / 10.0)),) * 3)


def ward(tail=""):
    """A shield of light: three golden heater shields stand round the body, open toward the eye, and sway."""
    return Shield("Ward", Heater, AROUND[tail])


SHIELDS = {"ward": ward}


# ------------------------------------------------------------------------------------------------ what lands on a friend
LEAN, LIE, TILT = W.LEAN, W.LIE, P.TILT
DEEP = 300                                      # how far under its place each piece of a gift waits
MINT, DUSK, GOLD, STORM, SOUL = ([rgb(c) for c in r] for r in (D.MINT, D.DUSK, D.GOLD, D.STORM, D.SOUL))
HOT = K.HOT
LEAF = [rgb(c) for c in ("#0c3a30", "#167a45", "#3db052", "#8bd95e", "#d0f286", "#f5fcc8", "#ffffff")]         # what grows: cool in its shadows, warm in its light
ROSE = [rgb(c) for c in ("#6a1f45", "#b0457c", "#ea7fa8", "#ffb3c8", "#ffdbe0", "#fff2ee", "#ffffff")]


class Gift:
    """A model that stands round a body, its floor at the feet, its +Z to the eye, and its one clip, which is its whole life. A piece is
    a node and what it does at every frame: where it is (texels from the floor), how it is turned, how large it is, which of its
    drawings it shows; it is there from its first frame to its last (shown)."""

    def __init__(self, name, frames, what):
        self.name, self.end, self.what = name, frames, " ".join(what.split())
        self.root, self.lift = Node("Root"), Node("Lift")
        self.root.add(self.lift)
        self.pieces, self.n, self.like, self.first = [], 0, {}, {}

    def add(self, node, at, shown, turn=None, size=None, frame=None):
        self.lift.add(node)
        shapes = [n for n in node.walk() if n.shape is not None and n.shape.kind != "none"]
        self.pieces.append(dict(node=node, shapes=shapes, at=at, shown=shown, turn=turn, size=size, frame=frame))
        return node

    def flat(self, pics, at, shown, k=2.0, turn=None, size=None, frame=None, both=False):
        """A drawing or a strip of them, k texels a pixel. turn(f): LEAN faces the eye, LIE lies on the ground. A strip that is taller than
        a texture is cut in two, one shown after the other."""
        pics = pics if isinstance(pics, list) else [pics]
        h, w = pics[0].shape[:2]
        rows = max(1, 508 // h)
        if len(pics) > rows:
            way = lambda f: max(0, min(len(pics) - 1, int(frame(f)))) if frame else 0
            for a in range(0, len(pics), rows):
                mine = [f for f in range(int(shown[0]), int(shown[1]) + 1) if a <= way(f) < a + rows]
                if mine:
                    self.flat(pics[a:a + rows], at, (mine[0], mine[-1] + 1), k, turn, size, lambda f, a=a: way(f) - a, both)
            return None
        self.n += 1
        node = Node("F%d" % self.n, shape=Shape("quad", (w, h, 0), stretch=(k, k, 1), transparent=True, shading="fullbright", double_sided=both, frames=len(pics),
                                                painter=lambda face, w_, h_, frame=None, pics=pics: pics[frame or 0]))
        return self.add(node, at, shown, turn or (lambda f: LEAN), size, frame)

    def group(self, build, at, shown, turn=None, size=None, same=None):
        """Boxes under a node of their own: build(node). same: a word; whatever has the same one is built alike and shows one texture."""
        self.n += 1
        node = Node("G%d" % self.n)
        build(node)
        parts = [n for n in node.walk() if n.shape is not None and n.shape.kind != "none"]
        if same in self.first:
            for n, of in zip(parts, self.first[same]):
                assert n.shape.size == of.shape.size, (n.name, of.name)
                self.like[n.name] = (n, of, n.shape.faces)
                n.shape.faces = []
        elif same:
            self.first[same] = parts
        return self.add(node, at, shown, turn, size)

    def finish(self, width=256):
        atlas, w, h = B.pack_atlas([self.root], width=width)
        if h > 512 and width < 512:
            atlas, w, h = B.pack_atlas([self.root], width=512)
        assert h <= 512, "%s: its texture is %d px tall" % (self.name, h)
        for n, of, faces in self.like.values():
            n.shape.faces, n.shape.layout = faces, dict(of.shape.layout)
        a = B.AbsAnim(self.end, [self.root], hold_last=True)
        for f in (0, self.end):
            a.pos("Lift", f, (0, DEEP, 0), smooth=False)
        for p in self.pieces:
            node, (s, e) = p["node"], p["shown"]
            s, e = int(s), min(int(e), self.end - 1)
            frames = range(s, e + 1)
            tracks = {"pos": [(f, tuple(float(v) for v in p["at"](f))) for f in frames]}
            if p["turn"]:
                tracks["rot"] = [(f, tuple(float(v) for v in p["turn"](f))) for f in frames]
            for what, write, near_ in (("pos", a.pos, 0.6), ("rot", a.rot, 2.5)):
                if what in tracks:
                    t = tracks[what]
                    for f, v in K.fewer(t, near_) if len(t) > 1 else t:
                        write(node.name, f, v, smooth=False)
            if p["size"]:
                t = [(f, (max(0.02, float(p["size"](f))),) * 3) for f in frames]
                for f, v in K.fewer(t, 0.05) if len(t) > 1 else t:
                    for n in p["shapes"]:
                        a.stretch(n.name, f, v if n.shape.kind == "box" else (v[0], v[1], 1), smooth=False)
                        if n is not node:                       # its boxes draw in toward its middle
                            a.pos(n.name, f, tuple(x * (v[0] - 1) for x in n.pivot), smooth=False)
            for n in p["shapes"]:
                a.visible(n.name, 0, s == 0)
                if s:
                    a.visible(n.name, s, True)
                a.visible(n.name, e, False)
                if n.shape.frames > 1:
                    last = None
                    for f in frames:
                        k = p["frame"](f) if p["frame"] else 0
                        k = max(0, min(n.shape.frames - 1, int(k)))
                        if k != last:
                            a.uv(n.name, 0 if last is None else f, 0, (n.shape.frames // 2 - k) * n.shape.frame_stride())
                            last = k
        self.lift.pivot = (0, -DEEP, 0)
        clip = a.to_json()
        for tr in clip["nodeAnimations"].values():
            for ch, places in (("position", 2), ("shapeStretch", 3), ("orientation", 4)):
                for key in tr[ch]:
                    key["delta"] = {k: round(v, places) for k, v in key["delta"].items()}
        return B.to_json([self.root]), atlas, clip, B.count_nodes([self.root])


def out(t, k=2.0):
    return D.out(t, k)


def swell(f, s, e, up=6, down=14):
    """0 to 1 a little past it, and back to nothing at the end of its time."""
    k = min(1.0, max(0.0, (f - s) / float(up)))
    k = 1 - (1 - k) ** 2 + 0.16 * math.sin(math.pi * k)
    return k * min(1.0, max(0.0, (e - f) / float(down)))


def leaf(ramp=LEAF, long_=30, wide=9, lit=0.0, fold=24):
    """A leaf, folded along its rib: two halves cut to its outline, one in the light and one not, a stalk behind. It lies in its x and z, its
    point ahead (+Z)."""
    def half_wide(z):
        t = np.clip((z + long_ / 2.0 - 5) / (long_ - 5.0), 0, 1)                    # 0 where its blade begins, 1 at its point
        return np.where(z + long_ / 2.0 < 5, 1.1, wide * np.sin(math.pi * t ** 0.78) ** 0.85 * (1 - 0.18 * t))

    def side(s):
        def paint(face, w, h, frame=None):
            p, n = K.places((wide, 1, long_), face, w, h)
            u, z = np.abs(p[..., 0] + s * wide / 2.0), p[..., 2]
            far = half_wide(z)
            k = np.where(np.floor((z + 1.1 * u + 60) / 4.5) % 2 > 0, 0.02, 0.10) + (0.52 if s < 0 else 0.34) + lit + 0.004 * z
            k = np.where(u < 1.2, 0.88 if s < 0 else 0.74, k)
            k = np.where((far - u < 1.4) & (u > 1.2) | (z > long_ / 2.0 - 2.5), 0.04, k)
            k = np.where(z + long_ / 2.0 < 5, 0.10, k) - (0.10 if n[1] < 0 else 0)
            return np.dstack([tone(ramp, k), np.where(u <= far, 255.0, 0.0)]).round().astype(np.uint8)
        return paint

    def build(node):
        for i, s in enumerate((-1, 1)):
            q = q_axis("z", s * fold)
            c = B.q_to_mat(q)[:3, :3] @ np.array((s * wide / 2.0, 0, 0))
            node.add(Node("%s%d" % (node.name, i), pivot=tuple(c), rot=q, shape=Shape("box", (wide, 1, long_), shading="fullbright", faces=["top", "bottom"], transparent=True, painter=side(s))))
    return build


def blossom(petal=ROSE, heart=LIGHT, r=8):
    """Five petals round a heart of gold, all of it blocks; it looks along its +Z."""
    def build(node):
        for i in range(5):
            q = q_axis("z", 72 * i)
            c = B.q_to_mat(q)[:3, :3] @ np.array((0, r * 0.86, 0))

            def value(p, n, frame):
                far = np.maximum(np.abs(p[..., 0]) / (r / 2.0), np.abs(p[..., 1]) / (r / 2.0))
                return np.where(far > 1 - 2.2 / r, 0.12, 0.46 + 0.035 * p[..., 1]) if abs(n[2]) > 0.5 else np.full(p.shape[:2], 0.24 if n[1] > 0 else 0.08)
            box(node, "%sp%d" % (node.name, i), (r, r, 3), tuple(c), value, petal, rot=q_mul(q, q_axis("x", 14)), off=(0, 0, 0))
        box(node, node.name + "h", (8, 8, 6), (0, 0, 2), lambda p, n, f: np.where(np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1])) > 2.9, 0.16, 0.66) if n[2] > 0.5 else np.full(p.shape[:2], 0.30), heart, rot=q_axis("z", 36), off=(0, 0, 0))
    return build


def curl(i, many, f, start, long_, r0, r1, high, turns=1.15, way=1, phase=0.0, low=4.0):
    """The way up round him: from the ring at his feet, winding, drawing in. How far along it something is, 0..1; the place; the way it goes there."""
    def place(k):
        a = TAU * (i / float(many) + phase + way * turns * k)
        r = r0 + (r1 - r0) * k
        return np.array((r * math.cos(a), low + (high - low) * (0.25 * k + 0.75 * k ** 1.25), 0.86 * r * math.sin(a)))
    k = min(1.0, max(0.0, (f - start) / float(long_)))
    k = 1 - (1 - k) ** 1.35
    p, q = place(k), place(min(1.0, k + 0.02)) if k < 0.98 else place(k) * 2 - place(k - 0.02)
    return k, p, q - p


def along(d, roll=0.0, tip=0.0):
    """Turned so that its +Z goes this way."""
    n = np.linalg.norm(d) or 1.0
    d = np.asarray(d, float) / n
    return q_mul(q_mul(q_axis("y", math.degrees(math.atan2(d[0], d[2]))), q_axis("x", -math.degrees(math.asin(max(-1.0, min(1.0, d[1])))) + tip)), q_axis("z", roll))


def shown(d, *ramps):
    """An Ink's picture in ramps of this file."""
    return np.array(d.image([["#%02x%02x%02x" % tuple(c) for c in r] for r in ramps]))


def ring_pics(ramp, r=30, frames=10, petals=10, salt=3):
    """A soft ring that runs out over the ground and comes apart into leaves of light."""
    w = 2 * r + 5
    c = w / 2.0
    out_ = []
    for f in range(frames):
        d = D.Ink(w, w)
        t = f / (frames - 1.0)
        q = r * (0.30 + 0.70 * out(t * 1.25, 2.6))
        thick = 7.5 * (1 - t) ** 0.8 + 1.6
        rr, turn = np.hypot(d.X - c, d.Y - c), d.turn(c, c, 0.2 + 0.5 * t) * petals % 1.0
        wave = 1.6 * np.cos(TAU * turn)
        m = (rr <= q + wave) & (rr > q + wave - thick)
        if t > 0.42:
            m &= np.abs(turn - 0.5) < 0.5 - 0.62 * (t - 0.42)
        d.lay(m, 3 if t < 0.8 else 2)
        d.lay(m & (rr > q + wave - thick * 0.55), 4 if t < 0.7 else 3)
        d.lay(m & (rr > q + wave - thick * 0.25) & (t < 0.55), 5)
        d.contour(1 if t < 0.8 else 0, 0, over=m)
        out_.append(shown(d, ramp))
    return out_


def streaks_pics(ramp, w=44, h=64, frames=14, many=9, salt=21):
    """Light that goes up behind him: slim streaks with round ends, each on its way from the ground to over his head, thinner as it goes."""
    out_ = []
    for f in range(frames):
        d = D.Ink(w, h)
        for i in range(many):
            x = w * (0.09 + 0.82 * ((i * 0.618 + 0.1) % 1.0))
            late, long_ = 0.42 * i / many, D.rnd(i, salt, 13, 24)
            k = (f / (frames - 1.0) - late) / (1 - 0.42)
            if not 0 < k < 1:
                continue
            head = h - 3 - (h + long_ * 0.2) * k ** 0.85
            long_ = long_ * min(1.0, k * 4) * (1 - 0.5 * k)
            wide = D.rnd(i, salt + 1, 1.5, 2.5) * min(1.0, (1 - k) * 2.2)
            m = d.stroke(x, max(3, head), x, min(h - 3, max(3, head) + long_), wide, wide * 0.5)
            if wide < 0.6 or head + long_ < 3:
                continue
            d.contour(0 if k < 0.5 else 1, 0, over=m)
            d.lay(m, 3)
            d.lay(d.stroke(x, max(3, head), x, min(h - 3, max(3, head) + long_ * 0.7), wide * 0.55, wide * 0.2), 4 if k < 0.7 else 3)
        out_.append(shown(d, ramp))
    return out_


def crumb(ramp, size=5, k=0.72):
    """A small block of light, by itself."""
    def build(node):
        node.shape = Shape("box", (size, size, size), shading="fullbright", painter=painted((size, size, size), (0, 0, 0), lambda p, n, f: np.full(p.shape[:2], k - 0.22 * (n[0] > 0.5) - 0.34 * (n[1] < -0.5) + 0.10 * (n[1] > 0.5)), ramp))
    return build


def standing(k, h, z):
    """Where the middle of a drawing is that leans to the eye with its foot on the ground z behind his feet, k texels a pixel, h pixels tall."""
    a = math.radians(TILT)
    return (0, h * k / 2 * math.cos(a), z - h * k / 2 * math.sin(a))


def fallen(g, build, start, frm, to, end, spin=1, same=None):
    """A leaf that did not go up: it flutters down, lies there and shrinks away at the last."""
    lands = start + 34

    def at(f):
        k = min(1.0, max(0.0, (f - start) / float(lands - start)))
        rock = math.sin(k * 9.5) * 9 * (1 - k)
        return (frm[0] + (to[0] - frm[0]) * k + rock * spin, frm[1] + (2.0 - frm[1]) * k ** 1.15, frm[2] + (to[1] - frm[2]) * k)

    def turn(f):
        k = min(1.0, max(0.0, (f - start) / float(lands - start)))
        return q_mul(q_axis("y", 50 * spin + 80 * k), q_mul(q_axis("z", 38 * math.cos(k * 9.5) * (1 - k)), q_axis("x", -20 * (1 - k))))
    g.group(build, at, (start, end), turn, lambda f: min(1.0, (f - start + 2) / 6.0) * min(1.0, max(0.0, (end - f) / 10.0)), same)


def chain(g, build, many, chains, first, gap, long_, r0, r1, high, turns, ramp=LEAF, way=1, phase=0.0, roll=24, word="leaf"):
    """Leaves one behind the other, winding up round him in so many chains."""
    for c in range(chains):
        for j in range(many):
            s = first + gap * j + gap * c / float(chains)
            e = s + long_
            g.group(build(j), lambda f, c=c, s=s: curl(c, chains, f, s, long_, r0, r1, high, turns, way, phase)[1], (s, e),
                    lambda f, c=c, j=j, s=s: along(curl(c, chains, f, s, long_, r0, r1, high, turns, way, phase)[2], roll * math.sin(0.15 * f + 1.7 * j) + 12, -24),
                    lambda f, s=s, e=e: swell(f, s, e, 7, 15), "%s%d" % (word, j % 2))


def mend():
    """A mend: two chains of leaves wind up round him out of a soft ring at his feet, light goes up behind him, two buds open over his
    shoulders, and two leaves are left on the ground."""
    g = Gift("Mend", 96, mend.__doc__)
    g.flat(ring_pics(MINT, 26), lambda f: (0, 1.2, 0), (0, 32), 2.1, lambda f: LIE, frame=lambda f: f / 3.2, both=True)
    light = streaks_pics(MINT)
    g.flat(light, lambda f: standing(2.1, light[0].shape[0], -8), (4, 74), 2.1, frame=lambda f: (f - 4) / 5.0)
    chain(g, lambda j: leaf(LEAF, (32, 27)[j % 2], (10, 8)[j % 2], 0.06 * (j % 2)), 4, 2, 2, 8, 50, 58, 38, 118, 1.25, phase=0.12)
    for j in range(2):
        s, e = 20 + 8 * j, 86 + 5 * j
        at = lambda f, j=j, s=s: ((-1, 1)[j] * (34 - 4 * ease(s, s + 40, f)) + 5 * math.sin(0.09 * f + 2 * j), 40 + (74 + 14 * j) * ease(s - 8, s + 46, f), 26 - 20 * ease(s, s + 46, f))
        g.group(blossom(), at, (s, e), lambda f, j=j: q_mul(LEAN, q_axis("z", 2.4 * f + 40 * j)),
                lambda f, s=s, e=e: min(1.0, (f - s + 1) / 5.0) * (0.45 + 0.75 * ease(s + 20, s + 34, f)) * min(1.0, max(0.0, (e - f) / 9.0)), "blossom")
    for i in range(5):
        s = 10 + 8 * i
        a, r = TAU * D.rnd(i, 61), D.rnd(i, 62, 24, 48)
        g.group(crumb(LEAF), lambda f, s=s, a=a, r=r: (r * math.cos(a) + 3 * math.sin(0.2 * f + a), 10 + 2.1 * (f - s), 0.8 * r * math.sin(a)), (s, s + 42), lambda f, i=i: q_axis("y", 6 * f + 30 * i),
                lambda f, s=s: swell(f, s, s + 42, 6, 20), "spark")
    fallen(g, leaf(LEAF, 28, 9), 30, (30, 92, 26), (46, 34), 94, 1, "fallen")
    fallen(g, leaf(LEAF, 28, 9), 40, (-34, 100, 10), (-38, 38), 95, -1, "fallen")
    return g


GIFTS = {"Rpg_Prop_Mend": mend}


# ------------------------------------------------------------------------------------------------ the pack's files
RPG = os.path.join(P.REPO, "src", "main", "resources", "rpg")
# what a shield is made of, by the move that lays it (any other: light)
LAID = {}


def export():
    """The shields' models, their clips, and their rows of rpg/worn.json (worn4.export has written the rest of it)."""
    path = os.path.join(RPG, "worn.json")
    data = json.load(open(path))
    ms = lambda f: int(round(f * 1000 / 60))
    for word, make in SHIELDS.items():
        for tail in ("", "_Beast"):
            it = make(tail)
            model, atlas, clips, n = it.finish()
            name = "Worn_" + it.name + tail
            far = 2.6 if tail else 1.6
            P.write_model(name, "Rpg_" + name, model, atlas, clips, name, {"Min": {"X": -far, "Y": -0.5, "Z": -1.6}, "Max": {"X": far, "Y": 2.6, "Z": 1.6}}, loops=[k for k in clips if k.startswith("Loop")])
            print("%-9s Rpg_%s, %d nodes, texture %s" % (word, name, n, atlas.shape[1::-1]))
        data["worn"][word] = {"what": " ".join(make.__doc__.split()), "model": "Rpg_Worn_" + it.name, "beast": True, "at": "feet", "on": ms(ON), "loop": ms(LOOP), "off": ms(OFF), "steps": 3,
                              "hit": ms(HIT), "fall": ms(FALL), "bursts": ms(BREAK)}
    data["shields"] = LAID
    add = " A shield (hit, fall, bursts: how long its clips Hit3 .. Hit1, Fall1 and Break are, ms; design/render/wards6.py) has a Loop for how much of it is left: 3 whole, 2 cracked, 1 its last plate."
    if add not in data["about"]:
        data["about"] += add
    with open(path, "w") as f:
        json.dump(data, f, indent=1)
        f.write("\n")


HERO = json.load(open(os.path.join(RPG, "clips.json")))["player"]["box"][3]      # how tall the body is that a gift is drawn for


def props(rows):
    """The gifts' models, their clip, and their rows of rpg/props.json (prop3.py export writes the file)."""
    ms = lambda f: int(round(f * 1000 / 60))
    for pid, make in GIFTS.items():
        g = make()
        model, atlas, clip, n = g.finish()
        breaks = g.end - 6
        low, high = P.reach(model, clip, ms(breaks) * 60 // 2000)
        most, wide, deep = 0.0, 0.0, 0.0
        for f in range(0, g.end, 6):
            v = [q for face in B.flatten(model, pose=B.sample_anim(clip, f)) for q in face["verts"]]
            if v:
                v = np.array(v) / PX
                most, wide, deep = max(most, v[:, 1].max()), max(wide, 2 * np.abs(v[:, 0]).max()), max(deep, 2 * np.abs(v[:, 2]).max())
        name = pid[9:]
        P.write_model(name, pid, model, atlas, {"Play": clip}, name, {"Min": {"X": round(-wide / 2, 2), "Y": 0.0, "Z": round(-deep / 2, 2)}, "Max": {"X": round(wide / 2, 2), "Y": round(max(most, high) + 0.1, 2), "Z": round(deep / 2, 2)}})
        rows[pid] = {"what": g.what, "clip": "Play", "ms": ms(g.end), "breakMs": ms(breaks), "wide": round(wide, 2), "deep": round(deep, 2), "tall": round(high, 2), "ground": True, "round": HERO}
        print("%-28s %d nodes, texture %s, %.2f s" % (pid, n, atlas.shape[1::-1], g.end / 60.0))


def own():
    """The gifts' rows alone, written into the props.json that is there."""
    path = os.path.join(RPG, "props.json")
    rows = json.load(open(path))
    props(rows)
    with open(path, "w") as f:
        json.dump(rows, f, indent=1)
        f.write("\n")


# ------------------------------------------------------------------------------------------------ the look, before the game
EYE = (3.0, 7.6, 10.7)                          # where the fight's eye stands from one of the band, in blocks: toward the enemies, up, near (stage.json camera.columns)
FOE_EYE = P.EYE
WHO = {}


def body(kind="Tank", tall=1.9):
    """A stand-in of ours, its feet at 0, facing the enemies: its faces, its texture."""
    import forms_sheet as F
    if kind not in WHO:
        WHO[kind] = F.figure(kind, False, (0.42, 0.42, 0.42, tall))
    model, atlas, (low, high) = WHO[kind]
    faces = [dict(f, verts=np.asarray(f["verts"]) - (0, low, 0)) for f in B.flatten(model)]
    return K.put(faces, (0, 0, 0), 90, tall * PX / (high - low)), atlas


_FLOOR = {}


def view(things, ground="meadow", who="Tank", block=84.0, size=(210, 230), look=(0, 0.92, 0), eye=EYE, tall=1.9):
    """things: (model, atlas, clip, frame, at, yaw, scale), each as the stage would have it."""
    if ground not in _FLOOR:
        _FLOOR[ground] = K.floor(ground, 10)
    lawn, l_atlas = _FLOOR[ground]
    textures, faces = [l_atlas], K.put(B.flatten(lawn))
    if who:
        f, atlas = body(who, tall)
        for q in f:
            q["tex"] = len(textures)
        faces += f
        textures.append(atlas)
    for model, atlas, clip, frame, at, yaw, scale in things:
        faces += K.put(B.flatten(model, pose=B.sample_anim(clip, frame) if clip else None, texture_id=len(textures)), at, yaw, scale)
        textures.append(atlas)
    return K.seen(faces, textures, look, size, block, eye, 2)


TOWARD = math.degrees(math.atan2(EYE[0], EYE[2]))      # what is worn is turned to the eye


def gifts(names, path, many=8, who=("Tank", "Warrior", "Mage", "Healer", "Ranger"), block=84.0, w=230, h=250):
    """Each gift on a stand-in in so many moments of its life, on the four grounds by turns."""
    board = Image.new("RGB", (many * w, len(names) * h), (16, 18, 24))
    for r, name in enumerate(names):
        g = GIFTS["Rpg_Prop_" + name]()
        model, atlas, clip, n = g.finish()
        print("%-10s %d nodes, texture %s, %d frames, %d KB" % (name, n, atlas.shape[1::-1], g.end, len(json.dumps(clip)) // 1024))
        for i in range(many):
            f = int(round((i + 0.35) * g.end / many))
            im = view([(model, atlas, clip, f, (0, 0, 0), TOWARD, 1.0)], ("meadow", "earth", "sand", "snow")[i % 4], who[(r + i) % len(who)] if isinstance(who, tuple) else who, block, (w, h), look=(0, 1.0, 0))
            board.paste(im, (i * w, r * h))
            P.label(board, (i * w + 5, r * h + 4), ("%s " % name if i == 0 else "") + "%.2f s" % (f / 60.0))
    board.save(path)
    print(path, board.size)


SHOWN = (("On", 4), ("On", 12), ("On", 20), ("Loop3", 30), ("Hit3", 3), ("Hit2", 14), ("Loop2", 70), ("Fall1", 12), ("Loop1", 40), ("Break1", 9), ("Break", 5), ("Break", 16), ("Off", 10))


def sheet(words, path, who="Tank", block=84.0, shown=SHOWN, ground=("meadow", "earth", "sand", "snow")):
    w, h = 200, 210
    board = Image.new("RGB", (len(shown) * w, len(words) * h), (16, 18, 24))
    for r, word in enumerate(words):
        model, atlas, clips, n = SHIELDS[word]().finish()
        print("%-8s %d nodes, texture %s, KB of clips: %s" % (word, n, atlas.shape[1::-1], ", ".join("%s %d" % (k, len(json.dumps(c)) // 1024) for k, c in clips.items())))
        for i, (clip, f) in enumerate(shown):
            im = view([(model, atlas, clips[clip], f, (0, 0, 0), TOWARD, 1.0)], ground[i % len(ground)], who if isinstance(who, str) else who[i % len(who)], block, (w, h))
            board.paste(im, (i * w, r * h))
            P.label(board, (i * w + 5, r * h + 4), "%s %d" % (clip, f))
    if board.width > 2000:                      # two lines
        cut = -(-len(shown) // 2) * w
        two = Image.new("RGB", (cut, 2 * board.height), (16, 18, 24))
        two.paste(board.crop((0, 0, cut, board.height)), (0, 0))
        two.paste(board.crop((cut, 0, board.width, board.height)), (0, board.height))
        board = two
    board.save(path)
    print(path, board.size)


if __name__ == "__main__":
    os.makedirs(P.OUT, exist_ok=True)
    what = sys.argv[1:] or ["shield"]
    if what[0] == "gift":
        gifts(what[1:] or [w[9:] for w in GIFTS], P.OUT + "gifts.png")
    if what[0] == "export":
        export()
        own()
    if what[0] == "big":
        model, atlas, clips, n = SHIELDS[what[1]]().finish()
        board = Image.new("RGB", (4 * 330, 400))
        for i, (c, f) in enumerate((("Loop3", 0), ("Loop2", 0), ("Hit3", 2), ("Break", 12))):
            board.paste(view([(model, atlas, clips[c], f, (0, 0, 0), TOWARD, 1.0)], ("meadow", "snow", "earth", "sand")[i], ("Tank", "Healer", "Mage", "Warrior")[i], 150, (330, 400), look=(0.05, 1.0, 0)), (i * 330, 0))
        board.save(P.OUT + "big.png")
    if what[0] == "shield":
        sheet([w for w in SHIELDS if len(what) < 2 or w in what[1:]], P.OUT + "shields.png")
    if what[0] == "near":                       # one gift, large
        g = GIFTS["Rpg_Prop_" + what[1]]()
        model, atlas, clip, n = g.finish()
        frames = [int(x) for x in what[2].split(",")]
        board = Image.new("RGB", (len(frames) * 330, 400))
        for i, f in enumerate(frames):
            board.paste(view([(model, atlas, clip, f, (0, 0, 0), TOWARD, 1.0)], ("meadow", "snow", "earth", "sand")[i % 4], ("Tank", "Healer", "Mage", "Warrior")[i % 4], 140, (330, 400), look=(0.0, 1.05, 0)), (i * 330, 0))
        board.save(P.OUT + "near.png")
