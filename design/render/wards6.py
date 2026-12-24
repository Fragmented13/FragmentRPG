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
    """A heater shield of light: two halves that meet in a ridge, four steps down to its point, a rim, a sun on it. Its frame: x across,
    y up from its point, z out of its face. Its pictures: whole, cracked, struck."""
    ROWS = ((26, 72, 24), (11, 26, 17), (0, 11, 8))
    CRACKS = ([(-20, 74), (-10, 60), (-14, 48), (-4, 36), (-9, 24)], [(-14, 48), (-25, 41)], [(13, 74), (9, 63), (16, 52), (6, 41), (11, 29), (4, 17)], [(16, 52), (25, 47)], [(6, 41), (-4, 36)])

    def __init__(self, name, lit=1.0):
        self.name, self.lit = name, lit
        self.node = Node(name)
        self.parts = []
        for side, s in (("L", -1), ("R", 1)):
            half = self.node.add(Node(name + side, rot=q_axis("y", s * 13)))
            for i, (y0, y1, wide) in enumerate(self.ROWS):
                at = (s * wide / 2, (y0 + y1) / 2, 0)
                self.parts.append(box(half, "%s%s%d" % (name, side, i), (wide, y1 - y0, 6), at, self.field(s, i), LIGHT, 3))
            self.parts.append(box(half, "%s%sT" % (name, side), (26, 5, 9), (s * 13, 73, 0), self.bar(s), LIGHT, 3))
        self.parts.append(box(self.node, name + "P", (10, 10, 6), (0, 1, 0), self.point, LIGHT, 3, rot=q_axis("z", 45), off=(0, 0, 0)))
        self.parts.append(box(self.node, name + "K", (5, 62, 5), (0, 41, 3), self.ridge, LIGHT, 3))
        self.parts.append(box(self.node, name + "S", (15, 15, 5), (0, 46, 5), self.sun, LIGHT, 3, rot=q_axis("z", 45), off=(0, 0, 0)))
        self.parts.append(box(self.node, name + "Q", (15, 15, 4), (0, 46, 5), self.sun, LIGHT, 3, off=(0, 0, 0)))

    def field(self, s, row):
        y0, y1, wide = self.ROWS[row]
        below = self.ROWS[row + 1][2] if row + 1 < len(self.ROWS) else 0

        def value(p, n, frame):
            u, y = np.abs(p[..., 0]), p[..., 1]
            edge = np.minimum(wide - u, np.where(u > below - 1, y - y0, 99.0))
            k = (0.32 if s < 0 else 0.17) + 0.0030 * (y - 37)                        # the half that looks at the light, the one that does not
            k = k + 0.065 * (np.floor((y + 0.9 * s * u + 90) / 13) % 2)              # facets, aslant
            if abs(n[2]) > 0.5:
                k = np.where(edge < 7.1, 0.0, k)                                     # a groove, then the rim, then the dark line it holds its shape by
                k = np.where(edge < 6.1, 0.50 if s < 0 else 0.34, k)
                k = np.where((edge < 6.1) & (edge > 4.4), 0.70 if s < 0 else 0.52, k)
                k = np.where(edge < 2.1, 0.0, k)
                if n[2] < 0:
                    k = k - 0.12
            else:
                k = np.full_like(u, 0.66 if n[1] > 0 else 0.20 if s < 0 else 0.10)
            return self.state(k, p, n, frame)
        return value

    def state(self, k, p, n, frame):
        if frame == 1 and abs(n[2]) > 0.5:
            d = np.minimum.reduce([near(p[..., 0], p[..., 1], c) for c in self.CRACKS])
            k = np.where(d < 2.9, 0.80, k - 0.03)
            k = np.where(d < 1.6, 0.0, k)
        if frame == 2:
            k = np.clip(0.30 + 0.80 * k, 0, 1)
        return k

    def bar(self, s):
        def value(p, n, frame):
            k = np.full(p.shape[:2], 0.62 if n[1] > 0 else 0.50 if s < 0 else 0.34)
            if n[1] < 0:
                k = k * 0 + 0.08
            if n[1] > 0:                                                             # its far edge is dark: the line it has on any ground
                k = np.where((p[..., 2] < -3.4) | (np.abs(p[..., 0]) > 24.9), 0.0, k)
            if abs(n[2]) > 0.5:
                k = np.where(p[..., 1] < 71.6, 0.0, k)
                k = np.where(np.abs(p[..., 0]) > 24.9, 0.0, k)
            return self.state(k, p, n, frame) if frame != 1 else k
        return value

    def point(self, p, n, frame):
        low = p[..., 0] - p[..., 1]                                                  # (it stands on a corner: this is how far down)
        k = np.where((p[..., 0] > 2.9) | (p[..., 1] < -2.9), 0.0, 0.40 - 0.02 * low) if abs(n[2]) > 0.5 else np.full(p.shape[:2], 0.12)
        return self.state(k, p, n, frame) if frame != 1 else k

    def ridge(self, p, n, frame):
        k = np.where(p[..., 1] > 40, 0.62, 0.50) - 0.34 * (n[0] > 0) - 0.08 * (n[0] < 0)
        return self.state(k, p, n, frame)

    def sun(self, p, n, frame):
        r = np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1]))
        k = np.where(r > 6.4, 0.0, np.where(r > 4.2, 0.50, 0.90))
        if abs(n[2]) < 0.5:
            k = np.full(p.shape[:2], 0.56 if n[1] > 0 or n[0] < 0 else 0.16)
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

    # ---- how a plate moves: (offset, turn more, how large, its picture) at a frame. t: where in the loop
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
                off, more, big = self.moves(kind, i, f, count)
                note(p.node.name, "pos", f, off)
                note(p.node.name, "rot", f, q_mul(q_axis("y", more[1]), q_mul(p.node.rot, q_mul(q_axis("x", more[0]), q_axis("z", more[2])))))
                if big != 1.0 or kind in ("On", "Off"):
                    for n in p.parts:
                        note(n.name, "big", f, (big, big, big))
                        q = B.q_to_mat(turn_of([n_ for n_ in self.chain[n.name][3:]])).T[:3, :3] if False else None
                        note(n.name, "pos", f, np.array(n.pivot) * (big - 1))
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
            for f, v in K.fewer(track, {"rot": 0.7, "pos": 0.35, "big": 0.03}[what]):
                write(n, f, v, smooth=False)
        j = a.to_json()
        for tr in j["nodeAnimations"].values():
            for ch, places in (("position", 2), ("shapeStretch", 3), ("orientation", 4)):
                for key in tr[ch]:
                    key["delta"] = {k: round(v, places) for k, v in key["delta"].items()}
        return j

    def moves(self, kind, i, f, count):
        """How far a plate is from its place, how much more it is turned (x, y, z degrees) and how large it is."""
        p = self.plates[i]
        out = np.array((math.sin(math.radians(p.yaw)), 0, math.cos(math.radians(p.yaw))))         # the way its face looks
        if kind == "Loop":
            off, yaw = self.sways(i, f)
            return off, (0, yaw, 0), 1.0
        if kind == "On":                                                    # it flies in from outside and above, edge on, and locks
            k = min(1.0, max(0.0, (f - 4 * i) / 12.0))
            q = 1 - (1 - k) ** 2.6
            back = math.sin(math.pi * min(1.0, max(0.0, (f - 4 * i - 12) / 10.0))) * (1 - ease(4 * i + 12, 4 * i + 22, f) * 0.4)
            side = np.array((p.at[0], 0, p.at[2])) / (np.linalg.norm((p.at[0], 0, p.at[2])) or 1)
            return side * (46 * (1 - q)) + np.array((0, 62 * (1 - q), 0)) - out * 5.0 * back, (0, (1 - q) * 105 * (1 if i != 1 else -1), 0), 0.35 + 0.65 * min(1.0, q * 1.15)
        if kind in ("Hit", "Fall"):                                         # the one on that side is knocked in, and swings back
            t = f / 60.0
            hard = 1.0 if i == 0 else 0.22
            swing = math.exp(-t * 9.0) * math.cos(t * 26.0 - 0.9) / math.cos(0.9) if f else 0.0
            come = min(1.0, f / 2.0)
            last = 1 - ease(18, 26, f)
            return -out * 13.0 * hard * swing * come * last * self.heavy, (-9.0 * hard * swing * come * last, 7.0 * hard * swing * come * last, 5.0 * hard * swing * come * last), 1.0
        if kind == "Off":                                                   # its time is over: it turns on edge, rises a little and is gone
            k = min(1.0, f / (OFF - 2.0))
            return np.array((0, 16 * k * k, 0)), (0, 95 * k * k * (1 if i != 1 else -1), 0), max(0.02, 1 - k ** 2.2)
        return np.zeros(3), (0, 0, 0), 1.0

    def lights(self, a, kind, i, count, still, length):
        """Which picture each part shows: struck, a light that runs down it as it locks and once in every loop."""
        p = self.plates[i]
        pic = lambda n, f, k: a.uv(n.name, f, 0, (1 - k) * self.stride[n.name])
        high = lambda n: self.at[n.name][1] - p.at[1]                       # how high up the plate a part is
        for n in p.parts:
            pic(n, 0, STRUCK if kind in ("Hit", "Fall", "Break") and (i == 0 or kind != "Hit" or count == 2) else still)
            down = int(round((1 - max(0.0, min(1.0, high(n) / 74.0))) * 7))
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
    return Shield("Ward", Heater, AROUND[tail])


SHIELDS = {"ward": ward}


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


SHOWN = (("On", 4), ("On", 12), ("On", 20), ("Loop3", 30), ("Hit3", 3), ("Hit2", 14), ("Loop2", 70), ("Fall1", 12), ("Loop1", 40), ("Break1", 9), ("Break", 5), ("Break", 16), ("Off", 10))


def sheet(words, path, who="Tank", block=84.0, shown=SHOWN, ground=("meadow", "earth", "sand", "snow")):
    w, h = 200, 210
    board = Image.new("RGB", (len(shown) * w, len(words) * h), (16, 18, 24))
    for r, word in enumerate(words):
        model, atlas, clips, n = SHIELDS[word]().finish()
        print("%-8s %d nodes, texture %s, %d KB of clips" % (word, n, atlas.shape[1::-1], sum(len(json.dumps(c, separators=(",", ":"))) for c in clips.values()) // 1024))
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
    if what[0] == "shield":
        sheet([w for w in SHIELDS if len(what) < 2 or w in what[1:]], P.OUT + "shields.png")
