"""What a friend gives (Dec 24, 2026): the shields a body wears, the mends, the gifts. Angel's film of Dec 23 showed the shield of light as
five yellow hoops, every mend as the game's white crosses, which never ended, and every rally, roar and free move as one grey swirl.

    shields     what is worn (rpg/worn.json: ward, iron, rock, slabs, face ...). A shield is a few plates that stand round the body and
                sway, open toward the eye, so that who wears it is seen. How much of it is left is seen: three plates whole, three
                cracked, one. Its clips: On, Loop3 .. Loop1, Hit3 .. Hit1 (struck, and it holds), Fall1 (struck, and one plate is left),
                Break and Break1 (struck, and it is gone: it bursts), Off and Off1 (its time is over: it folds up)
    worn        what else of stone and iron a body wears, with a count: living stone, torn plates, loose stones
    mends       what lands on a friend (rpg/props.json "round": it stands at a body's feet and is as large as the body): a flower of light,
                leaves and buds; one in the dark, one by light alone, one of blood, Undo; and the wings of who stands up again
    gifts       the same, a face for each thing that is given: a die, mana, a burning sword, wind, a crest, a wall, a dome ...

Who gets which: rpg/look.json (shields by the move: rpg/worn.json "shields"; effects.aid, gives, heal, guard) and tools/forms_rpg.py.

python3 wards6.py shield [names]        each shield on a stand-in of ours, at fight size, in its moments (big <name>: larger)
python3 wards6.py rig                   the things with a count, at their first and at their last
python3 wards6.py gift [names]          each gift, eight moments of it (near <name> f1,f2: larger)
python3 wards6.py export                the pack's files (worn3.py export and prop3.py export call this module too)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
import hawk5 as K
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
        near_top = np.where(u >= x0, high - y, top - y)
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


def turn_of(chain):
    q = B.QI
    for n in chain:
        q = q_mul(q, n.rot)
    return q


class Shield:
    """Plates round a body and what they do. make(name): a plate (its node, its parts, foot first, by .parts). chips: the material crumbs
    that fly off a blow."""

    def __init__(self, name, make, around, chips=(LIGHT, True), seed=11, heavy=1.0, comes="fly", sway=5.5, bob=2.6, high=74.0):
        """comes: fly (from outside, edge on), drop (from above, heavy), rise (out of the ground); one that did not fly goes back into the
        ground when its time is over. sway: how far the ring of them swings, degrees; bob: how far each rises and sinks; high: how tall one is."""
        self.name, self.seed, self.heavy, self.comes, self.sway, self.bob, self.high = name, seed, heavy, comes, sway, bob, high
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
            self.chips.append(box(self.lift, "Chip%d" % i, (size, size, size), tuple(self.plates[0].at + (0, 0.55 * high, 4)), lambda p, n, f, v=v: np.full(p.shape[:2], v + 0.22 * n[1] - 0.10 * n[0]), ramp, glow=glow, rot=q_mul(q_axis("y", 40 * i), q_axis("x", 35))))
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
        a = math.radians(self.sway * math.sin(TAU * t))
        x, y, z = self.plates[i].at
        off = np.array((x * math.cos(a) + z * math.sin(a) - x, self.bob * (math.sin(TAU * (t + i / 3)) - math.sin(TAU * i / 3)), -x * math.sin(a) + z * math.cos(a) - z))
        return off, math.degrees(a) + min(3.0, self.sway * 0.6) * (math.sin(TAU * (t + 0.2 * i)) - math.sin(TAU * 0.2 * i))

    def clip(self, name):
        kind, count = name.rstrip("123"), int(name[-1]) if name[-1].isdigit() else 3
        length = {"On": ON, "Loop": LOOP, "Hit": HIT, "Fall": FALL, "Break": BREAK, "Off": OFF}[kind]
        a = B.AbsAnim(length, [self.root], hold_last=kind != "Loop")
        for f in (0, length):
            a.pos("Lift", f, (0, UNDER, 0), smooth=False)
        rng = np.random.default_rng(self.seed)
        there = list(range(len(self.plates))) if count > 1 or kind == "On" else [0]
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
        if kind == "On" and self.comes != "fly":
            k = min(1.0, max(0.0, (f - 5 * i) / 10.0))
            jolt = math.sin(math.pi * min(1.0, max(0.0, (f - 5 * i - 10) / 7.0)))
            if self.comes == "drop":                                        # it is let fall, and the ground gives a little
                return np.array((0, 130 * (1 - k * k) + 5.0 * jolt * (1 if f < 5 * i + 17 else 0), 0)), (3.0 * jolt, 0, 0)
            up = W.back_ease((f - 5 * i) / 14.0, 1.10)                      # out of the ground, a little too far
            return np.array((0, -(self.high + 12) * (1 - up), 0)), (0, 0, (1 - min(1.0, up)) * (12, -14, 8)[i % 3])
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
            if self.comes != "fly":                                         # or goes back where it came from
                return np.array((0, -(self.high + 14) * k ** 1.5, 0)), (0, 0, 4 * math.sin(9 * k))
            return np.array((0, 16 * k * k, 0)), (0, (92 - abs(p.yaw)) * k ** 1.6 * (1 if i != 1 else -1), 0)
        return np.zeros(3), (0, 0, 0)

    def lights(self, a, kind, i, count, still, length):
        """Which picture each part shows: struck, a light that runs down it as it locks and once in every loop."""
        p = self.plates[i]
        pic = lambda n, f, k: a.uv(n.name, f, 0, (1 - k) * self.stride[n.name])
        high = lambda n: self.at[n.name][1] - p.at[1]                       # how high up the plate a part is
        for n in p.parts:
            pic(n, 0, STRUCK if kind in ("Hit", "Fall", "Break") and (i == 0 or kind != "Hit" or count == 2) else still)
            down = int(round((1 - max(0.0, min(1.0, high(n) / self.high))) * 7))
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


# ---- iron, rock and the evolutions' own
STEEL = [rgb(c) for c in D.STEEL]
IRON = [rgb(c) for c in ("#171b2a", "#2f374d", "#525d78", "#8290ab", "#b6c2d6", "#e2e9f3", "#ffffff")]
ROCK = [rgb(c) for c in ("#191722", "#33303f", "#565262", "#807c88", "#aeaab0", "#d9d5d4", "#fbf7ee")]
MOSS = [rgb(c) for c in ("#14240f", "#294c1a", "#4c7d22", "#7ea62e", "#b2cf4a", "#e0ee92", "#ffffff")]
BRASS = [rgb(c) for c in ("#3a2008", "#7c4c12", "#bd8426", "#e8b84a", "#ffe08a", "#fff6cf", "#ffffff")]


def cells(p, size, seed):
    """Which facet of a broken surface each point lies on, and how near its edge it is (0 at it, 1 well inside)."""
    q = p / size
    base = np.floor(q)
    d1, d2, who = np.full(p.shape[:2], 9.0), np.full(p.shape[:2], 9.0), np.zeros(p.shape[:2])
    for i in range(-1, 2):
        for j in range(-1, 2):
            for k in range(-1, 2):
                c = base + (i, j, k)
                h = [D._hash(c[..., 0] * 31 + c[..., 2] * 57 + 11 * m, c[..., 1] * 17 + c[..., 2] * 5, seed + m) for m in range(3)]
                far = np.sqrt(sum((c[..., m] + 0.15 + 0.7 * h[m] - q[..., m]) ** 2 for m in range(3)))
                closer = far < d1
                d2 = np.where(closer, d1, np.minimum(d2, far))
                who = np.where(closer, h[0] * 0.6 + h[1] * 0.4, who)
                d1 = np.where(closer, far, d1)
    return who, np.clip((d2 - d1) * 2.2, 0, 1)


class Piece:
    """What a plate is made of when it is no light: its boxes, each with the three pictures; a light from up and to the left is painted in."""

    def __init__(self, name):
        self.name, self.node, self.parts = name, Node(name), []

    def add(self, size, at, value, ramp, rot=B.QI, tail=None, glow=False, own=False):
        """own: the painter sees the box's own middle as 0, not the plate's foot."""
        n = box(self.node, "%s%s" % (self.name, tail or "p%d" % len(self.parts)), size, at, value, ramp, 3, glow, rot, (0, 0, 0) if own else None)
        self.parts.append(n)
        return n


def side(n, top=0.16, left=0.08, right=-0.12, under=-0.24):
    """How much lighter a face is for the way it looks."""
    return top * (n[1] > 0.6) + left * (n[0] < -0.6) + right * (n[0] > 0.6) + under * (n[1] < -0.6)


def iron(name, w=46, h=88):
    """A tower shield of iron in three staves that bend round, riveted, bound in brass, a golden boss."""
    it = Piece(name)
    cracks = ([(-20, 92), (-12, 74), (-17, 60), (-6, 47), (-12, 34)], [(19, 80), (9, 66), (17, 52), (8, 40), (15, 24), (9, 12)], [(9, 66), (-6, 47)])

    def stave(s, x0):
        def value(p, n, frame):
            x, y = p[..., 0] + s * w * 0.325, p[..., 1]
            k = 0.40 + (0.06, 0.0, -0.09)[s + 1] + 0.0009 * (y - h / 2) + 0.045 * (np.floor((y + 0.8 * p[..., 0] + 90) / 19) % 2) + side(n)
            k = k + 0.05 * (D._hash(np.floor(p[..., 0] / 2 + 50), np.floor(y / 9), 5 + s) - 0.5)                   # brushed
            if abs(n[2]) > 0.5:
                e = w / 6.0 + 0.6 - np.abs(p[..., 0])
                k = np.where(e < 1.7, 0.06, k)
                k = np.where((e >= 1.7) & (e < 2.8) & (p[..., 0] < 0), k + 0.16, k)
                rivet = np.maximum(np.abs((y % 20) - 10), np.abs(np.abs(p[..., 0]) - w / 6.0 + 4.2))
                k = np.where(rivet < 2.6, 0.10, k)
                k = np.where(rivet < 1.6, 0.78, k)
                k = np.where((np.abs(y - 30 - 1.2 * x) < 0.8) & (np.abs(x + 4) < 9) | (np.abs(y - 63 + 0.7 * x) < 0.8) & (np.abs(x - 3) < 8), 0.70, k)     # what it has taken
            if frame == 1 and abs(n[2]) > 0.5:
                d = np.minimum.reduce([near(x, y, c) for c in cracks])
                k = np.where(d < 3.0, 0.80, k)
                k = np.where(d < 1.9, 0.0, k)
            return np.clip(0.30 + 0.80 * k, 0, 1) if frame == 2 else k
        return value

    def brass(p, n, frame):
        k = np.where((np.abs(p[..., 1]) > 2.7), 0.03, 0.44 + 0.10 * (np.abs((p[..., 0] + 40) % 8 - 4) < 1)) + side(n, 0.2) if n[2] > 0.5 else np.full(p.shape[:2], 0.36) + side(n, 0.26)
        return np.clip(0.25 + 0.8 * k, 0, 1) if frame == 2 else k

    def boss(edge):
        def value(p, n, frame):
            r = np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1]))
            k = np.where(r > edge - 1.3, 0.0, np.where(r > edge - 3.4, 0.40, 0.70)) if n[2] > 0.5 else np.full(p.shape[:2], 0.34) + side(n)
            return np.clip(0.25 + 0.8 * k, 0, 1) if frame == 2 else k
        return value
    for i, s in enumerate((-1, 0, 1)):
        q, x, z, hh = q_axis("y", s * 24), s * w * 0.325, -abs(s) * w * 0.07, h if s == 0 else h - 9
        it.add((int(w / 3) + 1, hh, 6), (x, h / 2.0, z), stave(s, x), IRON, q, "s%d" % i)
        it.parts[-1].shape.painter = painted(it.parts[-1].shape.size, (0, h / 2.0, 0), stave(s, x), IRON)
        for t, y in (("t", h / 2.0 + hh / 2.0 - 1), ("u", h / 2.0 - hh / 2.0 + 6)):
            it.add((int(w / 3) + 3, 7, 9), (x, y, z), brass, BRASS, q, "%s%d" % (t, i), own=True)
    it.add((17, 17, 6), (0, h * 0.56, 4), boss(8.5), BRASS, B.QI, "q", own=True)
    it.add((17, 17, 8), (0, h * 0.56, 4), boss(8.5), BRASS, q_axis("z", 45), "b", own=True)
    return it


def rock_paint(size, seed, seam=None, big=10.0, moss=True, top=0.22, joints=()):
    """Broken rock: facets that take the light each its own way, dark cracks between, moss where it lies open to the sky, and, if it was
    called up, a seam that glows in it (seam: points across and up; joints: dark lines across its front at these heights)."""
    def value(p, n, frame):
        who, edge = cells(p + 100, big, seed)
        k = 0.24 + 0.34 * who + side(n, top, 0.10, -0.12, -0.18) + 0.0016 * p[..., 1]
        k = np.where(edge < 0.13, k - 0.20, k)
        k = np.where((edge > 0.13) & (edge < 0.30) & (who > 0.45), k + 0.10, k)
        if abs(n[2]) > 0.5 or abs(n[0]) > 0.5:
            across, w2 = (p[..., 0], size[0] / 2.0) if abs(n[2]) > 0.5 else (p[..., 2], size[2] / 2.0)
            k = np.where(np.minimum(w2 - np.abs(across), size[1] / 2.0 - np.abs(p[..., 1])) < 1.4, k - 0.16, k)
        if n[2] > 0.5:
            for y in joints:
                k = np.where(np.abs(p[..., 1] - y) < 1.1, 0.04, np.where(np.abs(p[..., 1] - y + 2.0) < 1.0, k + 0.12, k))
        return np.clip(0.34 + 0.75 * k, 0, 1) if frame == 2 else np.clip(k, 0, 1)

    def paint(face, w, h, frame=None):
        f = frame or 0
        p, n = K.places(size, face, w, h)
        c = tone(ROCK, value(p, n, f))
        if moss and n[1] > -0.5:
            deep = size[1] / 2.0 - p[..., 1]
            hang = 3.5 + 5.0 * D._hash(np.floor((p[..., 0] + p[..., 2] + 200) / 3.0), 3, seed + 9)
            on = (n[1] > 0.5) | (deep < hang)
            c = np.where((on & (D._hash(np.floor(p[..., 0] / 2 + 70), np.floor((p[..., 1] + p[..., 2]) / 2 + 70), seed + 3) > 0.14))[..., None], tone(MOSS, 0.34 + 0.22 * D._hash(np.floor(p[..., 0] / 3 + 90), np.floor((p[..., 1] - p[..., 2]) / 3 + 90), seed + 4) + (0.16 if n[1] > 0.5 else 0) - 0.1 * (n[0] > 0.5)), c)
        if seam and n[2] > 0.5:
            d = np.minimum.reduce([near(p[..., 0], p[..., 1], s) for s in seam])
            wide = (1.7, 2.5, 3.1)[f]
            c = np.where((d < wide + 1.4)[..., None], tone(HOT, np.full(d.shape, (0.10, 0.18, 0.40)[f])), c)
            c = np.where((d < wide)[..., None], tone(HOT, np.full(d.shape, (0.42, 0.58, 0.80)[f])), c)
        return np.dstack([c, np.full((h, w), 255.0)]).round().astype(np.uint8)
    return paint


class Rock(Piece):
    """A standing stone: a broad foot, a body set on it a little turned, a head, a splinter at its side."""

    def __init__(self, name, form=0, broad=1.0, sign=True):
        super().__init__(name)
        b = lambda v: int(round(v * broad))
        for i, (size, at, turn, seam) in enumerate((((b(42), 34, 17), (0, 17, 0), 2, [[(-20, -6), (-9, 1), (2, -5), (13, 4), (21, 0)]]), ((b(36), 32, 15), (2, 46, 0.5), -5, [[(-3, -16), (3, -6), (-5, 3), (4, 11), (-1, 16)], [(-5, 3), (-17, 8)]]),
                                                    ((b(25), 18, 13), (-3, 68, 0), 7, [[(1, -9), (-4, -2), (3, 5)]]), ((b(13), 24, 12), (b(20), 13, 5), -10, None))):
            size = tuple(size)
            n = Node("%sr%d" % (name, i), pivot=at, rot=q_mul(q_axis("z", turn), q_axis("y", (6, -8, 10, 20)[i])), shape=Shape("box", size, shading="flat", frames=3, painter=rock_paint(size, 21 + 7 * i + form, seam if sign else None)))
            self.node.add(n)
            self.parts.append(n)


STANDS = {"": ((0.86, -0.03, 0.30, 34), (-0.76, -0.03, 0.14, -40), (0.06, -0.03, -0.76, 4)), "_Beast": ((1.78, -0.03, 0.34, 40), (-1.66, -0.03, 0.12, -42), (0.02, -0.03, -0.98, 6))}


def iron_ward(tail=""):
    """The Tank's own shield: three tower shields of iron come down round him and stand, bound in brass."""
    return Shield("Iron", iron, STANDS[tail], (IRON, False), 17, 0.8, "drop", 0.9, 0.0, 90.0)


def rock_ward(tail=""):
    """A shield of earth: three standing stones break out of the ground round the body, a seam of ember in each."""
    return Shield("Rock", Rock, STANDS[tail], (ROCK, False), 23, 0.9, "rise", 0.8, 0.0, 80.0)


class Broad(Piece):
    """A broad slab that floats: two plates of rock one on the other, a corner broken off, pebbles that hang under it."""

    def __init__(self, name):
        super().__init__(name)
        for i, (size, at, turn, seam) in enumerate((((56, 30, 11), (0, 22, 0), 3, [[(-26, 6), (-13, -2), (0, 6), (12, -4), (27, 3)]]), ((44, 20, 12), (-4, 44, 1.5), -4, None), ((18, 16, 10), (24, 40, 0), 14, None), ((9, 8, 8), (-16, 1, 0), 20, None), ((7, 7, 7), (13, -3, 2), 35, None))):
            n = Node("%sr%d" % (name, i), pivot=at, rot=q_mul(q_axis("z", turn), q_axis("y", (4, -7, 12, 30, 20)[i])), shape=Shape("box", size, shading="flat", frames=3, painter=rock_paint(size, 51 + 7 * i, seam)))
            self.node.add(n)
            self.parts.append(n)


def slabs(tail=""):
    """A shield of earth in broad slabs (Landslide): they float round the body, tilt and shift; pebbles hang under them."""
    at = {"": ((0.94, 0.30, 0.30, 36), (-0.84, 0.36, 0.18, -40), (0.06, 0.74, -0.84, 4)), "_Beast": ((1.86, 0.26, 0.36, 42), (-1.74, 0.32, 0.16, -44), (0.02, 0.62, -1.04, 6))}
    return Shield("Slabs", Broad, at[tail], (ROCK, False), 29, 0.9, "rise", 14.0, 3.4, 56.0)


class Fist(Piece):
    """A fist of rock twice a hand's size, held up and leaning back: four fingers folded with ember glowing between them, a thumb across, a wrist that crumbles."""

    def __init__(self, name):
        super().__init__(name)
        lean = q_axis("x", -34)
        ember = lambda p, n, f: np.full(p.shape[:2], (0.50, 0.60, 0.88)[f]) + 0.10 * (D._hash(np.floor(p[..., 0] / 3 + 40), np.floor(p[..., 1] / 3 + 40), 7) - 0.5)
        self.add((40, 19, 19), tuple(B.q_to_mat(lean) @ np.array((0, 40, 2.0))), ember, HOT, glow=True, own=True, rot=lean)
        parts = [((42, 25, 20), (0, 26, -5), 0, 0, None, ()), ((25, 17, 18), (-1, 7, -4), 5, 6, [[(-12, 5), (-4, -3), (4, 4), (13, -2)]], ()), ((13, 12, 12), (-5, -8, -4), 22, 12, None, ())]
        parts += [((9, 27, 27), (-16.8 + 11.2 * j, (40.5, 43.0, 42.4, 39.5)[j], 3.5), (4, 1.5, -1.5, -4)[j], 0, None, (3.5,)) for j in range(4)] + [((34, 11, 11), (3, 23.0, 14.5), 10, -5, None, ())]
        for i, (size, at, turn, yaw, seam, joints) in enumerate(parts):
            n = Node("%sr%d" % (name, i), pivot=tuple(B.q_to_mat(lean) @ np.array(at, float)), rot=q_mul(lean, q_mul(q_axis("z", turn), q_axis("y", yaw))), shape=Shape("box", size, shading="flat", frames=3, painter=rock_paint(size, 81 + 5 * i, seam, 8.0 if i < 3 else 6.5, i == 2, 0.10, joints)))
            self.node.add(n)
            self.parts.append(n)


def fists(tail=""):
    """A shield of earth that strikes (Stone Fists): two fists of rough stone twice his size are held up beside him and swing as he breathes."""
    at = {"": ((0.88, 0.44, 0.34, 20), (-0.80, 0.36, 0.20, -28)), "_Beast": ((1.80, 0.36, 0.44, 24), (-1.70, 0.30, 0.20, -30))}
    return Shield("Fists", Fist, at[tail], (ROCK, False), 31, 1.0, "rise", 5.0, 4.0, 40.0)


class Face(Heater):
    """The shield of light with a face on it: brows drawn together, two eyes, a brave mouth, which clenches its teeth once it is cracked."""

    def field(self, s):
        plain = super().field(s)

        def value(p, n, frame):
            k = plain(p, n, 0 if frame != 1 else 0)
            if n[2] > 0.5:
                x, y = np.abs(p[..., 0]), p[..., 1]
                k = np.where((self.inside(x, y) > 4.6), (0.40 if s < 0 else 0.30) + 0.0022 * (y - 38), k)
                line = lambda x0, y0, x1, y1, w: near(x, y, [(x0, y0), (x1, y1)]) < w
                brow = line(3.4, 55, 14.5, 62, 2.3)
                k = np.where(line(4, 53.4, 15, 60.4, 2.4), 0.0, k)
                k = np.where(brow, 0.66, k)
                eye = (np.abs(x - 9) < 3.3) & (np.abs(y - 50) < 5.0)
                k = np.where((np.abs(x - 9) < 4.6) & (np.abs(y - 50) < 6.2), 0.10, k)
                k = np.where(eye, 0.0, k)
                k = np.where((np.abs(x - 8) < 1.3) & (np.abs(y - 52) < 1.6), 1.0, k)
                if frame == 1:                                                        # teeth
                    m = (x < 11) & (np.abs(y - 33.5) < 4.6)
                    k = np.where(m, 0.0, k)
                    k = np.where((x < 9.8) & (np.abs(y - 33.5) < 3.4) & ((x + 1.6) % 4.6 > 1.1) & (np.abs(y - 33.5) > 0.6), 0.86, k)
                else:
                    curve = np.abs(y - (31.5 + 0.052 * x ** 2)) < 1.9
                    k = np.where(curve & (x < 11.5), 0.0, k)
                    k = np.where((y > 32.5 + 0.052 * x ** 2) & (y < 36.6) & (x < 8.6), 0.84, k)
            return self.state(k, p, n, frame)
        return value

    def gem(self, p, n, frame):                                                       # its nose
        r = np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1]))
        return np.where(r > 5.2, 0.0, 0.52) if abs(n[2]) > 0.5 else np.full(p.shape[:2], 0.46 if n[1] > 0 or n[0] < 0 else 0.10)


def face(tail=""):
    """Brave Face: the shields of light have a face, brows drawn together and a brave mouth; cracked, they clench their teeth."""
    s = Shield("Face", Face, AROUND[tail], seed=37)
    return s


# ---- what else of stone and iron a body wears: with a count, drawn as worn3 and worn4 draw (Rig), in this file's paints
def put_rock(node, name, size, at, seed, turn=B.QI, seam=None, moss=True, big=8.0):
    """A block of rock in a Rig's group: one picture, the whole one."""
    paint = rock_paint(size, seed, seam, big, moss)
    node.add(Node(name, pivot=at, rot=turn, shape=Shape("box", size, shading="flat", painter=lambda face, w, h, frame=None: paint(face, w, h, 0))))


def stoneskin(body):
    """Living Stone: rock that has grown up the body, two rows at first, a row more each turn up to the shoulders, an ember seam in every
    row; from the hips up it is a mantle, open toward the eye."""
    from worn4 import Rig
    r = Rig("Stoneskin", steps=4)
    for row in range(5):
        a, b = (0.47 - 0.02 * row) * PX, (0.45 - 0.02 * row) * PX

        def ring(node, sc, row=row, a=a, b=b):
            for j in range(6):
                q = TAU * (j + 0.5 * (row % 2)) / 6
                if row > 1 and math.sin(q) > (0.9 if row == 2 else 0.4):
                    continue
                w = 32 + 3 * ((j + row) % 3)
                size = (w - (6 if row > 3 else 0), 18 + 2 * ((j + row) % 2), 11 + 3 * ((j + 2 * row) % 3))
                put_rock(node, "%s_%d" % (node.name, j), size, (a * math.cos(q), (j % 2) * 2.5, b * math.sin(q)), 7 * row + j, q_mul(q_axis("y", math.degrees(math.atan2(math.cos(q), math.sin(q)))), q_axis("z", (3, -4, 2)[(j + row) % 3])),
                         [[(-w / 2.0, 3), (-w * 0.18, -3), (w * 0.10, 4), (w / 2.0, -2)]] if (j + row) % 2 else None, (j + row) % 3 != 1)
        p = r.blocks(ring, W.still(0, 10 + 15.5 * row, 0), late=0.0, pop=1.12, comes=(0, -30, 0), goes=(0, -(10 + 15.5 * row), 0), step=W.LOOP)
        p.least = max(1, row)
    return r


def plates(body):
    """Plates of armour torn off others (Crackplate), on his shoulders, one more for each, up to four: iron with rivets, a torn edge, a rim of brass."""
    from worn4 import Rig
    r = Rig("Plates", steps=4)

    def iron_(w, h):
        def value(p, n, frame):
            x, y = p[..., 0], p[..., 1]
            k = 0.40 + side(n, 0.2) + 0.05 * (np.floor((y + x + 60) / 8) % 2) + 0.05 * (D._hash(np.floor(x / 2 + 50), np.floor(y / 7 + 9), 5) - 0.5)
            if abs(n[2]) > 0.5:
                e = np.minimum(w / 2.0 - np.abs(x), h / 2.0 - np.abs(y))
                k = np.where(e < 1.5, 0.04, np.where(e < 2.7, k + 0.18, k))
                rivet = np.maximum(np.abs(np.abs(x) - w / 2.0 + 5.5), np.abs(np.abs(y) - h / 2.0 + 5.0))
                k = np.where(rivet < 2.4, 0.08, k)
                k = np.where(rivet < 1.4, 0.80, k)
                k = np.where((np.abs(y - 0.6 * x) < 0.9) & (np.abs(x) < w * 0.24), 0.74, k)
            return k
        return value
    for i, (x, y, z, turn) in enumerate(((-3, 79, 27, -8), (-25, 74, 19, -26), (17, 70, 29, 12), (-17, 58, 27, -20))):
        def one(node, sc, i=i):
            for tail, size, at, value, ramp in (("a", (32, 24, 6), (0, 0, 0), iron_(32, 24), IRON), ("b", (26, 6, 8), (0, 9, 1), lambda p, n, f: np.where(np.abs(p[..., 1]) > 1.9, 0.04, 0.46) if n[2] > 0.5 else np.full(p.shape[:2], 0.42) + side(n), BRASS),
                                                ("c", (13, 9, 6), (-11, -14, 0), iron_(13, 9), IRON)):
                node.add(Node(node.name + tail, pivot=at, shape=Shape("box", size, shading="flat", painter=painted(size, (0, 0, 0), value, ramp))))
        p = r.blocks(one, W.still(x, y, z), turn=lambda t, turn=turn: q_mul(q_axis("z", turn), q_axis("x", -30)), late=0.05 * i, pop=1.5, comes=(40, 20, 0), step=W.LOOP)
        p.least = i + 1
    r.flat(glint_pics(STEEL, 9)[1], lambda t: (6, 88, 36), k=1.5, size=lambda t: max(0.02, math.sin(TAU * t) ** 3), late=0.3)
    return r


def stones(body):
    """Loose Stones: stones that have come out of the ground go round him, one for each he has, up to five; each will break in place of a blow."""
    from worn4 import Rig
    r = Rig("Stone", steps=5)
    a, b = (body[0] + 0.44) * PX, (body[1] + 0.44) * PX
    y0 = 0.48 * body[2] * PX
    for i in range(5):
        size = ((22, 19, 17), (19, 23, 18), (24, 17, 19))[i % 3]

        def one(node, sc, i=i, size=size):
            put_rock(node, node.name + "_0", size, (0, 0, 0), 61 + 5 * i, q_mul(q_axis("y", 20 + 31 * i), q_axis("z", 9 * (i % 3 - 1))), [[(-size[0] / 2, 3), (-2, -3), (size[0] / 2, 4)]] if i % 2 == 0 else None, big=7.0)
            put_rock(node, node.name + "_1", (11, 9, 10), (size[0] * 0.42, -size[1] * 0.34, 3), 63 + 5 * i, q_axis("z", 24), None, False, 6.0)

        def at(t, i=i):                                                              # a whole turn a loop closes on itself whatever their number
            q = TAU * (t + (0, 0.5, 0.25, 0.75, 0.12)[i])
            return a * math.cos(q), y0 + (0, 10, -12, 6, -4)[i] + 4 * math.sin(TAU * (t + i * 0.3)), b * math.sin(q)
        p = r.blocks(one, at, turn=lambda t, i=i: q_axis("y", -360 * t), late=0.06 * i, pop=1.15, comes=(0, -y0, 0), goes=(0, -y0, 0))
        p.least = i + 1
    return r


# word -> who builds it, where it is worn, whether a long body has its own (they take the place of worn3's and worn4's of that name)
WORN = {"stoneskin": (stoneskin, "feet", False), "plates": (plates, "feet", False), "stone": (stones, "feet", True)}
SHIELDS = {"ward": ward, "iron": iron_ward, "rock": rock_ward, "slabs": slabs, "fists": fists, "face": face}


# ------------------------------------------------------------------------------------------------ what lands on a friend
LEAN, LIE, TILT = W.LEAN, W.LIE, P.TILT
DEEP = 300                                      # how far under its place each piece of a gift waits
MINT, DUSK, GOLD, STORM, SOUL = ([rgb(c) for c in r] for r in (D.MINT, D.DUSK, D.GOLD, D.STORM, D.SOUL))
HOT = K.HOT
LEAF = [rgb(c) for c in ("#0c3a30", "#167a45", "#3db052", "#8bd95e", "#d0f286", "#f5fcc8", "#ffffff")]         # what grows: cool in its shadows, warm in its light
BLOOM = [rgb(c) for c in ("#0b3d34", "#14784f", "#2fb068", "#74da7e", "#bdf59a", "#f0ffd0", "#ffffff")]        # the light of a mend: MINT, turned to the sun
WATER = [rgb(c) for c in W.WATER]
AIR = [rgb(c) for c in D.AIR]
DUST = [rgb(c) for c in D.DUST]
IVORY = [rgb(c) for c in ("#4a2a10", "#9a6420", "#d99c3c", "#ffce66", "#ffe7a6", "#fff7dc", "#ffffff")]
ASHEN = [rgb(c) for c in ("#26242e", "#474352", "#6d6878", "#948f9c", "#b9b5be", "#dcd9df", "#ffffff")]
RED = [rgb(c) for c in ("#3a0610", "#7a1020", "#c22334", "#ee5648", "#ff9a7a", "#ffe0cf", "#ffffff")]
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


def rosette_pics(ramp, r=30, petals=8, frames=9, salt=3):
    """A flower of light on the ground: petals that open out of the middle, each a rim, a light inside it and a rib; it holds, and its petals
    draw apart and go out one ring at a time."""
    w = 2 * r + 5
    c = w / 2.0
    out_ = []
    for f in range(frames):
        d = D.Ink(w, w)
        #          how far it is open, how much of a petal is left, how far they have drawn off
        size, left, off = ((0.34, 1, 0), (0.66, 1, 0), (0.93, 1, 0), (1.0, 1, 0), (0.98, 1, 0), (1.0, 0.86, 0.02), (1.02, 0.62, 0.05), (1.03, 0.38, 0.09), (1.04, 0.18, 0.12))[f]
        turn = 0.10 * f
        for ring, (far, many, start, long_, wide) in enumerate(((0.60, petals, 0.0, 0.40, 0.250), (0.36, petals, 0.5, 0.26, 0.150))):
            for i in range(many):
                a = TAU * (i + start) / many + turn
                x, y = c + r * size * (far + off) * math.cos(a), c + r * size * (far + off) * math.sin(a)
                u, v = (d.X - x) * math.cos(a) + (d.Y - y) * math.sin(a), -(d.X - x) * math.sin(a) + (d.Y - y) * math.cos(a)
                L, V = r * size * long_ * (0.4 + 0.6 * left), r * size * wide * left
                if V < 0.8:
                    continue
                q = np.hypot(u / L, v / (V * np.clip(1.10 - 0.35 * np.clip(u / L, -1, 1), 0.3, 1.4)))
                m = q <= 1
                d.contour(0, 0, over=m)
                d.lay(m, 2)
                d.lay(q <= 0.70, 3)
                d.lay((q <= 0.70) & (v < 0), 4 if ring and left > 0.7 else 3)
                d.lay((np.abs(v) < 0.7) & (q <= 0.86), 5 if left > 0.7 else 4)
        if f < 6:
            hub = r * size * 0.17
            d.contour(0, 0, over=d.disc(c, c, hub))
            d.lay(d.disc(c, c, hub), 4)
            d.lay(d.disc(c, c, hub * 0.55), 5)
        out_.append(shown(d, ramp))
    return out_


def streaks_pics(ramp, w=44, h=64, frames=14, many=9, salt=21):
    """Light that goes up behind him: slim sparks with long tails, each on its way from the ground to over his head, thinner as it goes."""
    out_ = []
    for f in range(frames):
        d = D.Ink(w, h)
        for i in range(many):
            x = w * (0.09 + 0.82 * ((i * 0.618 + 0.1) % 1.0))
            late, long_ = 0.42 * i / many, D.rnd(i, salt, 16, 28)
            k = (f / (frames - 1.0) - late) / (1 - 0.42)
            if not 0 < k < 1:
                continue
            head = h - 3 - (h + long_ * 0.2) * k ** 0.85
            long_ = long_ * min(1.0, k * 4) * (1 - 0.5 * k)
            wide = D.rnd(i, salt + 1, 1.1, 2.0) * min(1.0, (1 - k) * 2.2)
            m = d.stroke(x, max(3, head), x, min(h - 3, max(3, head) + 1.35 * long_), wide, 0.2)
            if wide < 0.6 or head + long_ < 3:
                continue
                d.contour(1, 0, over=m)
            d.lay(m, 3)
            d.lay(d.stroke(x, max(3, head), x, min(h - 3, max(3, head) + long_ * 0.8), wide * 0.6, 0.1), 4 if k < 0.7 else 3)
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


def opens(g, pics, start, times, k, y=1.2, spin=0.0):
    """A strip of drawings on the ground, each from its own time on (frames after start; the last number is when it goes)."""
    g.flat(pics, lambda f: (0, y, 0), (start, start + times[-1]), k, lambda f: q_mul(q_axis("y", spin * (f - start)), LIE), frame=lambda f: max(0, sum(f - start >= t for t in times[:-1]) - 1), both=True)


def buds(g, many, first, gap, build, wide, low, high, end, big=1.0, word="blossom"):
    """Buds that rise beside him and open over his shoulders."""
    for j in range(many):
        s, e = first + gap * j, end + 4 * j
        side = (-1, 1)[j % 2] * (1 if j < 2 else 0.45)
        at = lambda f, j=j, s=s, side=side: (side * (wide - 5 * ease(s, s + 40, f)) + 4 * math.sin(0.09 * f + 2 * j), low + (high - low + 13 * j) * ease(s - 8, s + 44, f), 26 - 22 * ease(s, s + 44, f))
        g.group(build, at, (s, e), lambda f, j=j: q_mul(LEAN, q_axis("z", (2.2 * f + 40 * j) * (-1) ** j)),
                lambda f, s=s, e=e: big * min(1.0, (f - s + 1) / 5.0) * (0.42 + 0.72 * ease(s + 18, s + 30, f) - 0.10 * ease(s + 30, s + 38, f)) * min(1.0, max(0.0, (e - f) / 9.0)), word)


def crumbs_up(g, many, ramp, first, gap, r0=24, r1=52, salt=61, speed=2.2, life=42):
    for i in range(many):
        s = first + gap * i
        a, r = TAU * D.rnd(i, salt), D.rnd(i, salt + 1, r0, r1)
        g.group(crumb(ramp), lambda f, s=s, a=a, r=r: (r * math.cos(a) + 3 * math.sin(0.2 * f + a), 8 + speed * (f - s), 0.8 * r * math.sin(a)), (s, s + life), lambda f, i=i: q_axis("y", 6 * f + 30 * i),
                lambda f, s=s: swell(f, s, s + life, 6, 20), "crumb")


def mend():
    """A mend: a flower of light opens on the ground under him, two chains of leaves wind up round him, light goes up behind him, two buds
    open over his shoulders, and a leaf is left on the ground."""
    g = Gift("Mend", 96, mend.__doc__)
    opens(g, rosette_pics(BLOOM, 28), 0, (0, 2, 4, 7, 20, 30, 36, 41, 46, 51), 2.0, spin=0.35)
    light = streaks_pics(BLOOM)
    g.flat(light, lambda f: standing(2.2, light[0].shape[0], -8), (4, 74), 2.2, frame=lambda f: (f - 4) / 5.0)
    chain(g, lambda j: leaf(LEAF, (42, 35)[j % 2], (13, 11)[j % 2], 0.06 * (j % 2)), 4, 2, 3, 8, 50, 62, 42, 120, 1.25, phase=0.12)
    buds(g, 2, 20, 8, blossom(r=11), 40, 40, 112, 86)
    crumbs_up(g, 5, LEAF, 10, 8)
    fallen(g, leaf(LEAF, 35, 11), 36, (30, 92, 26), (50, 36), 95, 1)
    return g


def mend_big():
    """A great mend (Circle, Revival): a larger flower of light under him, two chains of leaves, three buds that open round his head, and a
    leaf that comes down after it."""
    g = Gift("Mend_Big", 108, mend_big.__doc__)
    opens(g, rosette_pics(BLOOM, 30, 10), 0, (0, 2, 4, 7, 28, 40, 47, 53, 58, 64), 2.35, spin=0.35)
    light = streaks_pics(BLOOM, 52, 66, 14, 12)
    g.flat(light, lambda f: standing(2.4, light[0].shape[0], -8), (4, 88), 2.4, frame=lambda f: (f - 4) / 6.0)
    chain(g, lambda j: leaf(LEAF, (42, 35)[j % 2], (13, 11)[j % 2], 0.06 * (j % 2)), 3, 2, 3, 9, 54, 68, 44, 128, 1.2, phase=0.05)       # a whole band gets one at once: 48 nodes
    buds(g, 3, 18, 7, blossom(r=11), 42, 40, 114, 94, 1.05)
    fallen(g, leaf(LEAF, 35, 11), 50, (34, 118, 20), (54, 34), 107, 1, "fallen")
    return g


def mend_small():
    """A small mend, a turn's drop of health: a small flower on the ground, a few leaves, one bud."""
    g = Gift("Mend_Small", 72, mend_small.__doc__)
    opens(g, rosette_pics(BLOOM, 24, 6), 0, (0, 2, 4, 6, 12, 18, 23, 28, 32, 36), 1.9, spin=0.5)
    chain(g, lambda j: leaf(LEAF, (36, 30)[j % 2], (11, 10)[j % 2], 0.06 * (j % 2)), 4, 1, 2, 7, 44, 50, 34, 112, 1.3, phase=0.62)
    buds(g, 1, 12, 8, blossom(r=10), 34, 40, 112, 64)
    crumbs_up(g, 3, LEAF, 6, 8, life=36)
    return g


# ---- standing up again
def feather(long_, wide=11, ramp=LIGHT, base=0.30, tip=0.62):
    """A long feather of light, a block cut to a round point: a pale shaft, vanes in steps, dark at its edge. Its root at its foot, its point up."""
    def half_wide(y):
        t = np.clip(y / float(long_) + 0.5, 0, 1)
        return wide / 2.0 * np.where(t < 0.72, 0.72 + 0.28 * t / 0.72, np.sqrt(np.clip(1 - ((t - 0.72) / 0.28) ** 2, 0, 1)))

    def value(p, n, frame):
        x, y = p[..., 0], p[..., 1]
        t = y / float(long_) + 0.5
        if abs(n[2]) < 0.5:
            return np.full(p.shape[:2], 0.10)
        k = base + (tip - base) * t - 0.07 * (np.floor((y + 1.3 * np.abs(x) + 80) / 5) % 2) + (0.04 if n[2] > 0 else -0.08) - 0.05 * (x > 0)
        k = np.where(np.abs(x) < 1.1, tip + 0.16, k)
        return np.where(half_wide(y) - np.abs(x) < 1.6, 0.0, k)

    def build(node):
        size = (wide, int(long_), 3)
        node.shape = Shape("box", size, shading="fullbright", transparent=True, painter=painted(size, (0, 0, 0), value, ramp, lambda p, n, f: (np.abs(p[..., 0]) > half_wide(p[..., 1])) | (np.abs(n[1]) > 0.5) & (p[..., 1] > 0)))
    return build


class Wings:
    """Two wings behind a body, seen from the front: how far each is open (0 shut and raised, 1 spread) and where its beat is (-1 .. 1) at a
    frame, worked out for every feather."""
    FEATHERS = ((1.0, 12, 50), (0.96, -8, 54), (0.88, -27, 52), (0.76, -45, 47), (0.58, -60, 41), (0.36, -71, 35), (0.12, -80, 30))       # where on the forearm, its angle when open, its length
    COVERTS = ((0.92, -2, 26), (0.66, -34, 25), (0.40, -56, 23), (0.10, -74, 20))

    def __init__(self, open_, beat, foot=(7, 76), z=-24, lean=-14, big=1.0):
        self.open, self.beat, self.foot, self.z, self.lean, self.big = open_, beat, foot, z, lean, big

    def bones(self, f):
        o, b = self.open(f), self.beat(f)
        mix = lambda shut, spread: math.radians(shut + (spread - shut) * o)
        s = np.array(self.foot, float)
        e = s + self.big * 26 * np.array((math.cos(mix(104, 52 + 12 * b)), math.sin(mix(104, 52 + 12 * b))))
        w = e + self.big * 32 * np.array((math.cos(mix(98, 4 + 24 * b)), math.sin(mix(98, 4 + 24 * b))))
        return s, e, w, mix, b

    def place(self, side, root, angle, long_, z):
        """The middle and the turn of something so long that goes from root (out, up) at this angle (radians from straight outward)."""
        c = root + long_ / 2.0 * np.array((math.cos(angle), math.sin(angle)))
        lean = q_axis("x", self.lean)
        at = B.q_to_mat(lean)[:3, :3] @ np.array((side * c[0], c[1] - self.foot[1], z)) + np.array((0, self.foot[1], 0))
        return at, q_mul(lean, q_axis("z", math.degrees(math.atan2(-side * math.cos(angle), math.sin(angle)))))

    def feather(self, side, i, f, coverts=False):
        t, spread, long_ = (self.COVERTS if coverts else self.FEATHERS)[i]
        s, e, w, mix, b = self.bones(f)
        root = e + (w - e) * t
        lag = b * (26 - 3 * i)
        return self.place(side, root, mix(100 - 3 * i, spread + lag), long_ * self.big, self.z + (3.4 if coverts else 0.0) + 0.5 * i * (1 if coverts else -1))

    def bone(self, side, which, f):
        s, e, w, _mix, _b = self.bones(f)
        a, c = (s, e) if which == 0 else (e, w)
        d = c - a
        return self.place(side, a, math.atan2(d[1], d[0]), float(np.linalg.norm(d)), self.z + 5.5)


def sun_pics(ramp, r=30, rays=12, frames=9):
    """A sun on the ground: a ring and its rays run out of the middle, hold, and go out from the inside."""
    w = 2 * r + 5
    c = w / 2.0
    out_ = []
    for f in range(frames):
        d = D.Ink(w, w)
        size, inner, thin = ((0.35, 0.0, 1), (0.70, 0.0, 1), (0.96, 0.0, 1), (1.0, 0.0, 1), (0.98, 0.0, 1), (1.0, 0.44, 0.9), (1.02, 0.62, 0.7), (1.03, 0.76, 0.5), (1.04, 0.86, 0.3))[f]
        rr, turn = np.hypot(d.X - c, d.Y - c) / (r * size), d.turn(c, c, 0.12 * f) * rays
        off = np.abs(turn % 1.0 - 0.5) * 2                                          # 1 on a ray, 0 between two
        long_ = np.where(np.floor(turn + 0.5) % 2 == 0, 1.0, 0.78)
        spike = (1 - off) < thin * 0.86 * np.clip((long_ - rr) / (long_ - 0.42), 0, 1) ** 0.8
        m = (rr <= 0.50) | (rr <= long_) & spike
        m &= rr >= inner
        d.contour(0, 0, over=m)
        d.lay(m, 2)
        d.lay(m & (rr > 0.50) & ((1 - off) < 0.40 * np.clip((long_ - rr) / (long_ - 0.42), 0, 1)), 3)
        d.lay(m & (rr <= 0.50), 3)
        d.lay((rr <= 0.50) & (rr > 0.42) & m, 0)
        d.lay((rr <= 0.36) & (np.abs((turn + 0.5) % 1.0 - 0.5) < 0.30) & m, 2)
        d.lay((rr <= 0.36) & (rr > 0.30) & m, 4)
        out_.append(shown(d, ramp))
    return out_


def shaft_pics(ramp, w=30, h=100, frames=8):
    """A shaft of light from above: strokes that come down side by side, stand, and are drawn up again, the outer ones first."""
    out_ = []
    for f in range(frames):
        d = D.Ink(w, h)
        for i in range(7):
            x = w * (0.5 + 0.135 * (i - 3)) + (D.rnd(i, 71) - 0.5)
            mid = 1 - abs(i - 3) / 4.0
            foot = h - 2 - (1 - mid) * 6
            if f == 0:
                top, bottom = 2 + 40 * (1 - mid) + 8 * D.rnd(i, 72), foot * (0.5 + 0.35 * mid)
            elif f <= 3:
                top, bottom = 2 + 44 * (1 - mid) + 9 * D.rnd(i, 72), foot                 # longest in the middle: a shaft that comes to a point
            else:
                gone = (f - 3) / 4.4 + 0.25 * (1 - mid)
                top, bottom = 2 + 44 * (1 - mid) + 9 * D.rnd(i, 72), foot * (1 - 0.95 * min(1.0, gone) ** 1.2)
            wide = (1.3 + 1.5 * mid) * (1.0 if f <= 3 else max(0.35, 1 - (f - 3) * 0.17))
            if bottom - top < 4:
                continue
            m = d.stroke(x, top, x, top + 0.45 * (bottom - top), wide * 0.12, wide) | d.stroke(x, top + 0.45 * (bottom - top), x, bottom, wide, wide)
            d.contour(0, 0, over=m)
            d.lay(m, 2 if mid < 0.6 else 3)
            if mid > 0.45:
                d.lay(d.stroke(x, top + 0.2 * (bottom - top), x, bottom - 3, wide * 0.1, wide * 0.38), 4 if mid > 0.7 else 3)
        out_.append(shown(d, ramp))
    return out_


def rise():
    """Standing up again, the great moment of a fight: a shaft of light comes down on the one who lies there, a sun opens on the ground, two
    wings of golden feathers burst open behind him as he rises, beat once, and go up in feathers."""
    g = Gift("Rise", 126, rise.__doc__)
    opens(g, sun_pics(LIGHT, 30), 0, (0, 2, 4, 7, 60, 76, 82, 88, 93, 99), 2.4, spin=0.25)
    beam = shaft_pics(LIGHT)
    g.flat(beam, lambda f: standing(2.5, beam[0].shape[0], -20), (0, 52), 2.5, frame=lambda f: sum(f >= t for t in (0, 2, 5, 30, 36, 41, 45, 49)) - 1)
    beats = lambda f: 0.0 if f < 44 else -0.9 * math.sin(math.pi * (f - 44) / 17.0) if f < 61 else 0.55 * math.sin(math.pi * (f - 61) / 19.0) if f < 80 else 0.0
    opens_ = lambda f: 0.0 if f < 12 else W.back_ease((f - 12) / 20.0, 1.16)
    w = Wings(opens_, beats, big=0.92)
    for side in (-1, 1):
        for which, (long_, wide) in enumerate(((26, 9), (32, 8))):
            size = (wide, long_, 5)
            def bone(node, size=size):
                node.shape = Shape("box", size, shading="fullbright", painter=painted(size, (0, 0, 0), lambda p, n, f: np.where(np.abs(p[..., 0]) > size[0] / 2.0 - 1.3, 0.04, 0.44) if n[2] > 0.5 else np.full(p.shape[:2], 0.10), LIGHT))
            g.group(bone, lambda f, side=side, which=which: w.bone(side, which, f)[0], (10, 88), lambda f, side=side, which=which: w.bone(side, which, f)[1], lambda f: min(1.0, (f - 9) / 4.0) * min(1.0, max(0.0, (88 - f) / 6.0)), "bone%d" % which)
        for coverts, many in ((False, len(Wings.FEATHERS)), (True, len(Wings.COVERTS))):
            for i in range(many):
                long_ = (Wings.COVERTS if coverts else Wings.FEATHERS)[i][2]
                go = 82 + (many - 1 - i) * 1.5 + (6 if coverts else 0)               # from the body outward they let go and drift up
                end = min(124, go + 32)

                def at(f, side=side, i=i, coverts=coverts, go=go):
                    p = np.array(w.feather(side, i, min(f, go), coverts)[0])
                    k = max(0.0, f - go)
                    return p + np.array((side * 0.55 * k + 3 * math.sin(0.16 * k + i), 0.10 * k + 0.030 * k * k, 0.2 * k))

                def turn(f, side=side, i=i, coverts=coverts, go=go):
                    q = w.feather(side, i, min(f, go), coverts)[1]
                    k = max(0.0, f - go)
                    return q_mul(q_axis("z", side * -2.0 * k), q_mul(q, q_axis("y", 4.0 * k)))
                g.group(feather(long_, 10 if coverts else 12, LIGHT, 0.14 if coverts else 0.26, 0.34 if coverts else 0.52), at, (10, end), turn,
                        lambda f, end=end: min(1.0, (f - 9) / 5.0) * min(1.0, max(0.0, (end - f) / 14.0)), "%s%d" % ("c" if coverts else "f", i))
    for i in range(6):
        s = 20 + 8 * i
        a, r = TAU * D.rnd(i, 81), D.rnd(i, 82, 26, 56)
        g.group(crumb(LIGHT, 5, 0.62), lambda f, s=s, a=a, r=r: (r * math.cos(a), 6 + 2.0 * (f - s), 0.8 * r * math.sin(a)), (s, s + 46), lambda f, i=i: q_axis("y", 5 * f + 30 * i), lambda f, s=s: swell(f, s, s + 46, 6, 20), "mote")
    return g


# ---- a gift has a face each
def _icosahedron():
    p = (1 + 5 ** 0.5) / 2
    v = np.array([(0, a, b * p) for a in (-1, 1) for b in (-1, 1)] + [(a, b * p, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * p, 0, a) for a in (-1, 1) for b in (-1, 1)], float)
    near_ = lambda i, j: abs(np.linalg.norm(v[i] - v[j]) - 2) < 1e-6
    f = [(i, j, k) for i in range(12) for j in range(i + 1, 12) for k in range(j + 1, 12) if near_(i, j) and near_(j, k) and near_(i, k)]
    return v / np.linalg.norm(v[0]), f


def die_pics(ramp, r=14, frames=12, turns=1.4, number=None, axis=(0.5, 1.0, 0.25)):
    """A die of twenty that tumbles and comes to lie with a face to the eye: every face one tone by the way it looks."""
    from worn4 import number as digits
    verts, faces = _icosahedron()
    c = sum(verts[i] for i in faces[0])
    c = c / np.linalg.norm(c)
    # its last pose: that face to the eye, a point of it up
    side = np.cross((0, 1, 0), c)
    q = B.q_axis("x", 0)
    ang = math.acos(max(-1, min(1, c[2])))
    ax = np.cross(c, (0, 0, 1))
    ax = ax / (np.linalg.norm(ax) or 1)

    def about(ax, a):
        x, y, z = ax
        K_ = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
        return np.eye(3) + math.sin(a) * K_ + (1 - math.cos(a)) * K_ @ K_
    last = about(ax, ang)
    tip = last @ verts[faces[0][0]]
    last = about((0, 0, 1), math.pi / 2 - math.atan2(tip[1], tip[0])) @ last
    ax = np.array(axis) / np.linalg.norm(axis)
    w = 2 * r + 5
    m = w / 2.0
    out_ = []
    for f in range(frames):
        d = D.Ink(w, w)
        k = (1 - f / (frames - 1.0)) ** 1.5
        v = verts @ (about(ax, TAU * turns * k) @ last).T
        whole = np.zeros((w, w), bool)
        for i, j, l in faces:
            n = np.cross(v[j] - v[i], v[l] - v[i])
            n = n / np.linalg.norm(n) * (1 if np.dot(n, v[i]) > 0 else -1)
            if n[2] <= 0.02:
                continue
            pts = [(m + r * v[a][0], m - r * v[a][1]) for a in (i, j, l)]
            t = d.poly(pts)
            lit = float(np.dot(n, (-0.48, 0.62, 0.62)))
            d.lay(t, int(np.clip(round(1.4 + 3.2 * lit), 1, 5)))
            whole |= t
        for i, j, l in faces:
            n = np.cross(v[j] - v[i], v[l] - v[i])
            if (n if np.dot(n, v[i]) > 0 else -n)[2] <= 0.02:
                continue
            for a, b in ((i, j), (j, l), (i, l)):
                d.lay(d.stroke(m + r * v[a][0], m - r * v[a][1], m + r * v[b][0], m - r * v[b][1], 0.45) & whole, 1)
        d.contour(0, 0, over=whole)
        d.contour(0, 0)
        pic = shown(d, ramp)
        if number and f == frames - 1:
            mask = digits(number)
            h, wide = mask.shape
            y, x = int(m - h / 2 + 1), int(m - wide / 2)
            grow = np.zeros((w, w), bool)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    grow[y + dy:y + dy + h, x + dx:x + dx + wide] |= mask
            pic[grow] = tuple(ramp[5]) + (255,)
            pic[y:y + h, x:x + wide][mask] = tuple(ramp[0]) + (255,)
        out_.append(pic)
    return out_


def glint_pics(ramp, r=10, frames=5):
    """A glint: a star of eight rays, long and short by turns and aslant (never a cross), there and gone."""
    w = 2 * r + 3
    c = w / 2.0
    out_ = []
    for f, big in enumerate((0.45, 1.0, 0.86, 0.6, 0.35)[:frames]):
        d = D.Ink(w, w)
        m = d.disc(c, c, r * 0.30 * big)
        for i in range(8):
            a = TAU * i / 8 + 0.39
            m |= d.stroke(c, c, c + r * big * (1.0 if i % 2 else 0.62) * math.cos(a), c + r * big * (1.0 if i % 2 else 0.62) * math.sin(a), 1.9 * big, 0.3)
        d.contour(1, 0, over=m)
        d.lay(m, 4)
        d.lay(d.disc(c, c, r * 0.24 * big), 5)
        out_.append(shown(d, ramp))
    return out_


def glint(g, ramp, at, start, k=2.0, r=10):
    pics = glint_pics(ramp, r)
    g.flat(pics, at if callable(at) else (lambda f: at), (start, start + 15), k, lambda f: q_mul(LEAN, q_axis("z", 1.5 * (f - start))), frame=lambda f: (f - start) / 3.0)


def ripple(g, ramp, start, k=1.9, r=26, tall=1.4, breaks=8):
    """A ring that runs out over the ground, once."""
    g.flat(ring_pics(ramp, r, 9, breaks), lambda f: (0, tall, 0), (start, start + 30), k, lambda f: LIE, frame=lambda f: (f - start) / 3.3, both=True)


def die_owed():
    """A die is added to his next roll: a small golden die falls out of the air, tumbles, comes to lie over him with its best number up, glints,
    and goes into him."""
    g = Gift("Die", 78, die_owed.__doc__)
    pics = die_pics(IVORY, 14, 12, 1.5, 20)

    def at(f):
        k = min(1.0, f / 22.0)
        y = 176 - 24 * k + 30 * abs(math.cos(k * math.pi * 1.5)) * (1 - k)
        sink = ease(56, 74, f)
        return (-34 * (1 - k) ** 1.5, y - 88 * sink, 4 + 12 * sink)
    g.flat(pics, at, (0, 76), 2.0, size=lambda f: min(1.0, 0.4 + f / 8.0) * (1 - 0.75 * ease(58, 75, f)), frame=lambda f: 11 if f >= 26 else int(f / 26.0 * 11))
    glint(g, LIGHT, (18, 170, 10), 30)
    ripple(g, IVORY, 48, 1.7, 22)
    return g


def die_keen():
    """The better of two dice: two tumble over him side by side; the grey one drops away, the golden one leaps up with its best number."""
    g = Gift("Die_Keen", 84, die_keen.__doc__)
    gold, grey = die_pics(IVORY, 14, 12, 1.4, 20), die_pics(ASHEN, 12, 10, 1.2, 3, (-0.4, 1.0, 0.3))
    hop = lambda f, s: 26 * abs(math.cos(min(1.0, (f - s) / 24.0) * math.pi * 1.5)) * (1 - min(1.0, (f - s) / 24.0))
    g.flat(gold, lambda f: (22 - 22 * ease(34, 46, f), 150 + hop(f, 0) + 12 * math.sin(math.pi * ease(34, 52, f)) - 84 * ease(64, 82, f), 6), (0, 82), 2.0,
           size=lambda f: min(1.0, 0.4 + f / 8.0) * (1 + 0.22 * ease(34, 42, f)) * (1 - 0.75 * ease(66, 82, f)), frame=lambda f: 11 if f >= 26 else int(f / 26.0 * 11))
    g.flat(grey, lambda f: (-24 - 0.7 * max(0, f - 32), 150 + hop(f, 0) - 0.085 * max(0, f - 32) ** 2, 8), (0, 62), 2.0, lambda f: q_mul(LEAN, q_axis("z", 5.0 * max(0, f - 32))),
           lambda f: min(1.0, 0.4 + f / 8.0) * (1 - ease(50, 62, f)), lambda f: 9 if f >= 24 else int(f / 24.0 * 9))
    glint(g, LIGHT, (17, 172, 12), 40)
    ripple(g, IVORY, 56, 1.7, 22)
    return g


def turn_arrow(ramp, r=17, frames=8):
    """An arrow bent round into a ring, that runs round once."""
    w = 2 * r + 9
    c = w / 2.0
    out_ = []
    for f in range(frames):
        d = D.Ink(w, w)
        a0 = -0.6 + TAU * 0.92 * f / (frames - 1.0)
        far = 4.4 * min(1.0, 0.35 + f / 3.0)
        t = ((np.arctan2(d.Y - c, d.X - c) - (a0 - far)) % TAU) / far
        rr = np.hypot(d.X - c, d.Y - c)
        m = (np.abs(rr - r + 2) < 2.6 * np.clip(t * 1.6, 0.25, 1)) & (t < 1)
        tip = lambda q, a: (c + q * math.cos(a), c + q * math.sin(a))
        m |= d.poly([tip(r - 8.5, a0 - 0.05), tip(r + 4.5, a0 - 0.05), tip(r - 1.2, a0 + 0.55)])
        d.contour(0, 0, over=m)
        d.lay(m, 2)
        d.lay(m & (rr > r - 2.4), 3)
        d.lay(m & (rr > r - 0.8) & (t > 0.4), 4)
        out_.append(shown(d, ramp))
    return out_


def flip():
    """A flip is given back: a die stands over him with a low number, a golden arrow runs round it, and it is turned to its best."""
    g = Gift("Flip", 78, flip.__doc__)
    low, high = die_pics(IVORY, 13, 2, 0.0, 1)[1:], die_pics(IVORY, 13, 9, 1.0, 20, (1.0, 0.1, 0.0))
    y = lambda f: 152 + 8 * math.sin(math.pi * ease(14, 38, f)) - 80 * ease(58, 76, f)
    size = lambda f: min(1.0, 0.3 + f / 7.0) * (1 - 0.75 * ease(60, 76, f))
    g.flat(low, lambda f: (0, y(f), 10), (0, 14), 2.0, size=size)
    g.flat(high, lambda f: (0, y(f), 10), (14, 76), 2.0, size=size, frame=lambda f: min(8, (f - 14) / 2.8))
    g.flat(turn_arrow(LIGHT), lambda f: (0, y(f), 14), (8, 46), 2.2, size=lambda f: 1 - ease(38, 46, f), frame=lambda f: min(7, (f - 8) / 3.6))
    glint(g, LIGHT, (17, 170, 14), 40)
    return g


def drop_pic(ramp, r=6):
    """A drop, its point up: a round belly, dark at its edge, one light in it."""
    w = 2 * r + 5
    h = int(2.7 * r) + 5
    c = w / 2.0
    d = D.Ink(w, h)
    m = d.disc(c, h - r - 2.5, r) | d.poly([(c - r * 0.94, h - r - 4.0), (c, 1.5), (c + r * 0.94, h - r - 4.0)])
    d.contour(0, 0, over=m)
    d.lay(m, 2)
    d.lay(m & (d.X < c + r * 0.25) & (d.Y > r * 0.9), 3)
    d.lay(d.disc(c - r * 0.30, h - r - 3.4, r * 0.42), 4)
    d.lay(d.disc(c - r * 0.36, h - r - 4.4, r * 0.20), 6)
    return shown(d, ramp)


def heading(d):
    """How a drawing that leans to the eye is turned so that its top points back the way it came."""
    a = math.radians(TILT)
    up = d[1] * math.cos(a) - d[2] * math.sin(a)
    return q_mul(LEAN, q_axis("z", math.degrees(math.atan2(-up, -d[0])) - 90))


def comes_in(g, pic, many, first, gap, long_, r0, heart, turns=0.55, k=2.0, salt=5):
    """Drops that come from round about and wind into him."""
    for i in range(many):
        s, a0 = first + gap * i, TAU * (i * 0.382 + 0.1)
        up = 16 + 104 * D.rnd(i, salt)

        def place(q, a0=a0, up=up):
            r = r0 * (1 - q) ** 0.9 + 6 * q
            a = a0 + TAU * turns * q
            return np.array((r * math.cos(a) + heart[0] * q, up + (heart[1] - up) * q + 16 * math.sin(math.pi * q), 0.86 * r * math.sin(a) + heart[2] * q))
        way = lambda f, s=s: min(1.0, max(0.0, (f - s) / float(long_))) ** 1.7
        g.flat(pic, lambda f, place=place, way=way: place(way(f)), (s, s + long_ + 1), k * (0.86 + 0.28 * D.rnd(i, salt + 1)), lambda f, place=place, way=way: heading(place(min(1.0, way(f) + 0.03)) - place(max(0.0, way(f) - 0.01))),
                lambda f, s=s: min(1.0, (f - s + 2) / 6.0) * (1 - 0.45 * ease(s + long_ - 8, s + long_, f)))


def pulse(g, ramp, at, start, k=1.5, r=17):
    """A round of light that opens on his breast and is gone: something has gone into him."""
    g.flat(ring_pics(ramp, r, 7, 6), lambda f: at, (start, start + 16), k, frame=lambda f: (f - start) / 2.4)


def mana():
    """Mana: blue drops come from round about and go into him, a ring runs over the ground like one on water, and where they went in a ring
    of blue opens."""
    g = Gift("Mana", 72, mana.__doc__)
    ripple(g, WATER, 0, 1.9, 26, 1.2, 40)
    ripple(g, WATER, 16, 1.5, 24, 1.8, 40)
    comes_in(g, drop_pic(WATER, 6), 9, 0, 3.4, 32, 82, (4, 72, 16), 0.55, 1.75)
    for j, s in enumerate((31, 44)):
        pulse(g, WATER, ((2, 74, 30), (4, 74, 32))[j], s, (1.5, 1.9)[j])
    return g


def blade(long_=58, ramp=STEEL, edge=GOLD):
    """A short broad sword, its point up: steel with a ridge, a brass guard, a red grip."""
    def steel(p, n, frame):
        x, y = p[..., 0], p[..., 1]
        k = np.where(x < 0, 0.66, 0.42) + 0.0015 * y
        k = np.where(np.abs(x) < 1.0, 0.88, k)
        k = np.where(np.abs(x) > 5.4, 0.08, k)
        return k if abs(n[2]) > 0.5 else np.full(p.shape[:2], 0.70 if n[1] > 0 else 0.30)

    def build(node):
        box(node, node.name + "b", (13, long_, 4), (0, long_ / 2 + 4, 0), steel, ramp)
        box(node, node.name + "t", (9, 9, 4), (0, long_ + 4, 0), lambda p, n, f: np.where((p[..., 0] > 3) | (p[..., 1] > 3), 0.08, 0.62) if abs(n[2]) > 0.5 else np.full(p.shape[:2], 0.3), ramp, rot=q_axis("z", 45), off=(0, 0, 0))
        brass = lambda p, n, f: np.where(np.maximum(np.abs(p[..., 0]) - 13, np.abs(p[..., 1]) - 3) > -1.2, 0.02, 0.42 + 0.16 * (n[1] > 0.5)) if abs(n[2]) > 0.5 else np.full(p.shape[:2], 0.5 if n[1] > 0 else 0.14)
        box(node, node.name + "g", (28, 7, 7), (0, 1, 0), brass, LIGHT, off=(0, 0, 0))
        box(node, node.name + "h", (6, 16, 6), (0, -10, 0), lambda p, n, f: 0.30 + 0.16 * (np.floor((p[..., 1] + 40) / 4) % 2) - 0.12 * (n[0] > 0.5), RED, off=(0, 0, 0))
        box(node, node.name + "p", (9, 7, 9), (0, -21, 0), lambda p, n, f: np.full(p.shape[:2], 0.46 - 0.2 * (n[0] > 0.5) + 0.12 * (n[1] > 0.5)), LIGHT, off=(0, 0, 0))
    return build


def flame_pics(ramp, w=22, h=46, frames=8, salt=3):
    """Fire that runs up an edge: a tall tongue in steps, hot at its heart."""
    pics = W.flame(["#%02x%02x%02x" % tuple(c) for c in ramp], w, h, frames, salt)
    return pics


def edge():
    """A stronger blow to come: a sword stands up beside him out of the ground, fire runs up its edge, and it goes into his hand."""
    g = Gift("Edge", 84, edge.__doc__)

    def at(f):
        up = W.back_ease(f / 16.0, 1.12)
        go = ease(56, 74, f)
        return (56 - 30 * go, -52 + 82 * up + 16 * go, 22 - 6 * go)
    turn = lambda f: q_mul(q_axis("x", -12), q_mul(q_axis("y", 14 * math.sin(0.12 * f) + 220 * (1 - min(1.0, f / 16.0)) ** 2), q_axis("z", -8 - 40 * ease(56, 74, f))))
    size = lambda f: 1 - 0.85 * ease(60, 76, f)
    g.group(blade(66), at, (0, 76), turn, size)
    fire = flame_pics(GOLD, 26, 48)

    def lick(j):
        def p(f):
            q = turn(f)
            m = B.q_to_mat(q)[:3, :3]
            return np.array(at(f)) + m @ np.array(((-7, 8, 1)[j], (24, 42, 66)[j], (-5, -6, -4)[j]))
        return p
    for j in range(3):
        g.flat(fire, lick(j), (14 + 5 * j, 74), (1.15, 1.15, 1.0)[j], size=lambda f, j=j: min(1.0, (f - 13 - 5 * j) / 6.0) * size(f), frame=lambda f, j=j: int(f / 4.0 + 3 * j) % 8)
    ripple(g, GOLD, 4, 1.8, 24, 1.2, 10)
    for i in range(6):
        s = 18 + 6 * i
        g.group(crumb(GOLD, 4, 0.66), lambda f, s=s, i=i: (54 + 14 * math.sin(i * 2.4) + 0.2 * (f - s), 60 + 1.9 * (f - s), 24 + 6 * math.cos(i * 1.7)), (s, s + 30), None, lambda f, s=s: swell(f, s, s + 30, 4, 16), "spark")
    glint(g, LIGHT, (60, 112, 30), 20, 2.2, 11)
    return g


def dust_pics(ramp=DUST, r=30, frames=9, many=11, salt=31):
    """Dust that is driven outward over the ground in rolls, and thins from the inside."""
    w = 2 * r + 7
    c = w / 2.0
    out_ = []
    for f in range(frames):
        d = D.Ink(w, w)
        t = f / (frames - 1.0)
        puffs = []
        for i in range(many):
            a = TAU * (i + D.rnd(i, salt, -0.25, 0.25)) / many
            q = r * (0.34 + 0.56 * out(t * 1.2, 2.4)) * D.rnd(i, salt + 1, 0.88, 1.06)
            puffs.append((c + q * math.cos(a), c + q * math.sin(a), (3.4 + 3.4 * D.rnd(i, salt + 2)) * (0.6 + 0.5 * min(1, t * 4)) * (1 - 0.25 * t), max(0.0, (t - 0.30) / 0.62)))
        d.cloud(puffs, tones=(4, 3) if t < 0.5 else (3, 2), contour=0 if t < 0.75 else None, frm=(c, c))
        out_.append(shown(d, ramp))
    return out_


def dust(g, start, k=1.9, y=2.0, ramp=DUST, r=30, long_=30):
    g.flat(dust_pics(ramp, r), lambda f: (0, y, 0), (start, start + long_), k, lambda f: LIE, frame=lambda f: (f - start) / (long_ / 9.0), both=True)


def wave_pics(ramp, r=24, frames=7, arcs=5):
    """A cry: rings that open out of a mouth one after the other, each broken into arcs."""
    w = 2 * r + 5
    c = w / 2.0
    out_ = []
    for f in range(frames):
        d = D.Ink(w, w)
        t = f / (frames - 1.0)
        q = r * (0.22 + 0.78 * t)
        thick = 4.2 * (1 - t) + 1.6
        rr, turn = np.hypot(d.X - c, d.Y - c), d.turn(c, c, 0.5) * arcs % 1.0
        m = (rr <= q) & (rr > q - thick) & (np.abs(turn - 0.5) < 0.46 - 0.14 * t)
        d.contour(0, 0, over=m)
        d.lay(m, 3 if t < 0.7 else 2)
        d.lay(m & (rr > q - thick * 0.5), 4 if t < 0.7 else 3)
        out_.append(shown(d, ramp))
    return out_


def cry(g, ramp, at, starts, k=2.6, r=24, long_=22):
    pics = wave_pics(ramp, r)
    for s in starts:
        g.flat(pics, lambda f: at, (s, s + long_), k, frame=lambda f, s=s: (f - s) / (long_ / 7.0))


def shout():
    """The one who calls out to the band: three rings of sound go out from him, and dust is driven off the ground round his feet."""
    g = Gift("Shout", 66, shout.__doc__)
    cry(g, GOLD, (4, 96, -16), (0, 9, 18), 3.0, 24, 24)
    dust(g, 2, 2.0, 2.0)
    dust(g, 16, 1.6, 2.8, r=26, long_=26)
    return g


def howl():
    """A howl or a roar: cold rings go out from the head, and dust is driven off the ground."""
    g = Gift("Howl", 72, howl.__doc__)
    cry(g, [rgb(c) for c in ("#2a1030", "#5c2450", "#a2446a", "#e0787a", "#ffb898", "#ffe6cc", "#ffffff")], (0, 92, -14), (0, 10, 20), 3.0, 24, 26)
    dust(g, 0, 2.1, 2.0)
    dust(g, 18, 1.7, 2.8, r=26, long_=28)
    return g


def talon(long_=46, wide=13, bend=17, ramp=IVORY):
    """A claw in four blocks, thick at its root, bent to its point: bone, red where it grows."""
    parts = ((0.30, 1.0), (0.28, 0.80), (0.24, 0.56), (0.18, 0.32))

    def build(node):
        at, lean = np.zeros(3), 0.0
        for i, (share, w) in enumerate(parts):
            h, size = share * long_, int(round(wide * w))
            q = q_axis("z", lean)
            up = B.q_to_mat(q)[:3, :3] @ np.array((0, h, 0))
            low = i == 0
            box(node, "%s%d" % (node.name, i), (size, int(round(h)) + 2, size), tuple(at + up / 2),
                lambda p, n, f, size=size, low=low: np.where(np.abs(p[..., 0]) > size / 2.0 - 1.3, 0.06, (0.34 if low else 0.50) + 0.16 * (p[..., 0] < 0)) if n[2] > 0.5 else np.full(p.shape[:2], 0.50 if n[0] < -0.4 or n[1] > 0.5 else 0.14),
                RED if low else ramp, rot=q, off=(0, 0, 0))
            at = at + up
            lean += bend
    return build


def fury():
    """Blood is up: three great claws spring up over the head, dark fire on them, close once as if on something, and a red ring runs out over
    the ground."""
    g = Gift("Fury", 78, fury.__doc__)
    size = lambda f: W.back_ease((f + 1) / 11.0, 1.18) * (1 - ease(64, 77, f))
    grip = lambda f: 1.15 - 0.55 * math.exp(-((f - 24) / 6.0) ** 2) * (f < 30) - 0.0
    base = lambda f: np.array((0, 132 + 4 * math.sin(0.15 * f), 2))
    fire = flame_pics([rgb(c) for c in ("#2a0410", "#6a0c1c", "#b81e24", "#ee4a2a", "#ff8f4a", "#ffd6a0", "#ffffff")], 24, 44, 8, 9)
    for i, (a, x) in enumerate(((34, -17), (4, 0), (-26, 17))):
        lean = lambda f, a=a: q_mul(q_axis("x", -14), q_axis("z", a * grip(f) - 8))
        g.flat(fire, lambda f, x=x, a=a: base(f) + B.q_to_mat(lean(f, a))[:3, :3] @ np.array((x * 0.25 - 4, 26, -8)) + np.array((x, 0, 0)), (6 + 2 * i, 76), 1.35, lambda f, a=a: q_mul(LEAN, q_axis("z", 0.7 * a)),
               lambda f, i=i: size(f) * min(1.0, (f - 5 - 2 * i) / 6.0), lambda f, i=i: int(f / 4.0 + 3 * i) % 8)
        g.group(talon((42, 50, 42)[i]), lambda f, x=x: base(f) + np.array((x, 0, 0)), (0, 77), lean, size, "talon%d" % (i % 2))
    g.flat(ring_pics(RED, 26, 9, 9), lambda f: (0, 1.6, 0), (10, 44), 2.1, lambda f: LIE, frame=lambda f: (f - 10) / 3.8, both=True)
    dust(g, 8, 1.7, 2.6)
    return g


def swift():
    """A move for free: two ribbons of wind run round his feet and climb, small feathers go round with them, and streaks of air lie behind
    him as if he had been faster than they."""
    g = Gift("Swift", 72, swift.__doc__)
    hexes = ["#%02x%02x%02x" % c for c in STORM]
    rib = W.ribbon_ring(hexes, 26, 6.0, 2, 0.60, 71)
    for j, (y0, y1, k, way, s) in enumerate(((6, 34, 2.2, 1, 0), (18, 66, 1.8, -1, 6), (30, 98, 1.5, 1, 12))):
        g.flat(rib, lambda f, y0=y0, y1=y1, s=s: (0, y0 + (y1 - y0) * ease(s, s + 54, f), 0), (s, s + 56), k, lambda f, way=way, s=s: q_mul(q_axis("y", -way * 13.0 * (f - s)), LIE), lambda f, s=s: swell(f, s, s + 56, 7, 16), both=True)
    white = [rgb(c) for c in ("#24506a", "#4f8aa4", "#93c6d6", "#c9e8ee", "#ebfafa", "#ffffff", "#ffffff")]
    chain(g, lambda j: feather(26, 9, white, 0.44, 0.80), 3, 2, 2, 9, 48, 56, 40, 104, 1.9, way=-1, word="plume")
    d = D.Ink(40, 26)
    for i, (y, x0, x1) in enumerate(((4, 8, 38), (12, 1, 34), (20, 11, 39))):
        m = d.stroke(x1, y, x0, y, 1.9, 0.4)
        d.contour(0, 0, over=m)
        d.lay(m, 4)
    g.flat(shown(d, STORM), lambda f: (-58 - 22 * ease(4, 40, f), 62, -4), (4, 44), 2.0, size=lambda f: swell(f, 4, 44, 6, 18))
    return g


def heels():
    """A sidestep more: two small wings open at his heels, beat three times, and lift a little dust."""
    g = Gift("Sidestep", 72, heels.__doc__)
    white = [rgb(c) for c in ("#2b3f66", "#5877a4", "#9db8d8", "#d0e0f0", "#eef5fc", "#ffffff", "#ffffff")]
    opens_ = lambda f: W.back_ease((f - 2) / 12.0, 1.12) * (1 - ease(58, 70, f))
    beat = lambda f: -math.sin(TAU * (f - 12) / 15.0) * ease(8, 14, f) * (1 - ease(52, 60, f))
    w = Wings(opens_, beat, foot=(9, 2), z=20, lean=-24, big=0.50)
    for side in (-1, 1):
        for coverts, many in ((False, 6), (True, 3)):
            for i in range(many):
                long_ = (Wings.COVERTS if coverts else Wings.FEATHERS)[i][2] * 0.50
                g.group(feather(long_, 7 if coverts else 8, white, 0.36 if coverts else 0.50, 0.56 if coverts else 0.74), lambda f, side=side, i=i, coverts=coverts: np.array(w.feather(side, i, f, coverts)[0]) + np.array((0, 5 * ease(4, 40, f), 0)),
                        (0, 70), lambda f, side=side, i=i, coverts=coverts: w.feather(side, i, f, coverts)[1], lambda f: min(1.0, (f + 2) / 6.0) * (1 - ease(60, 70, f)), "%s%d" % ("c" if coverts else "f", i))
    dust(g, 4, 1.6, 1.6, AIR, 26, 28)
    return g


def sign_mask(d, i, x, y, a, k):
    """One of six signs of our own round a point, turned by a, k pixels a unit: an eye, a split drop, stacked arrows, a coil, a comb, a horned moon."""
    ca, sa = math.cos(a), math.sin(a)
    u, v = ((d.X - x) * ca + (d.Y - y) * sa) / k, (-(d.X - x) * sa + (d.Y - y) * ca) / k
    r = np.hypot(u, v)
    seg = lambda x0, y0, x1, y1, w=0.95: np.hypot(u - x0 - (x1 - x0) * np.clip(((u - x0) * (x1 - x0) + (v - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1),
                                                 v - y0 - (y1 - y0) * np.clip(((u - x0) * (x1 - x0) + (v - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)) < w
    if i % 6 == 0:
        return (np.abs(r - 4.4) < 0.95) | (r < 1.5)
    if i % 6 == 1:
        return seg(0, -6, -4, 2) | seg(0, -6, 4, 2) | seg(-4, 2, 0, 5.4) | seg(4, 2, 0, 5.4) | (np.hypot(u, v - 0.6) < 1.3)
    if i % 6 == 2:
        return seg(-4, 0, 0, -4.6) | seg(4, 0, 0, -4.6) | seg(-4, 5, 0, 0.6) | seg(4, 5, 0, 0.6)
    if i % 6 == 3:
        t = (np.arctan2(v, u) / TAU) % 1.0
        return (np.abs(r - 1.6 - 3.6 * t) < 0.95) & (r < 5.8)
    if i % 6 == 4:
        return seg(-4.6, -4, 4.6, -4) | seg(-3.4, -4, -3.4, 1.5) | seg(0, -4, 0, 5) | seg(3.4, -4, 3.4, 1.5)
    return (r < 5.0) & (np.hypot(u, v + 3.2) > 4.6) | (np.hypot(u, v + 2.4) < 1.3)


def circle_pics(ramp, r=31, frames=8, marks=9, salt=0):
    """A circle of signs on the ground: two rings with marks between them that light up one after the other, then go out."""
    w = 2 * r + 5
    c = w / 2.0
    out_ = []
    for f in range(frames):
        d = D.Ink(w, w)
        grow, lit, left = ((0.55, 0.0, 1), (0.92, 0.2, 1), (1, 0.45, 1), (1, 0.75, 1), (1, 1, 1), (1, 1, 0.72), (1.02, 1, 0.42), (1.04, 1, 0.18))[f]
        rr, turn = np.hypot(d.X - c, d.Y - c), d.turn(c, c, 0.2)
        rings = ((rr <= r * grow) & (rr > r * grow - 2.6)) | ((rr <= r * grow * 0.62) & (rr > r * grow * 0.62 - 2.0))
        rings &= np.abs(turn * 6 % 1.0 - 0.5) < 0.5 * left + 0.02
        d.contour(0, 0, over=rings)
        d.lay(rings, 3)
        for i in range(marks):
            a = TAU * i / marks - math.pi / 2
            if i / float(marks) > lit or left < 0.4 and i % 2:
                continue
            x, y = c + r * grow * 0.80 * math.cos(a), c + r * grow * 0.80 * math.sin(a)
            m = sign_mask(d, i + salt, x, y, a + math.pi / 2, 0.86)
            d.contour(0, 0, over=m)
            d.lay(m, 5 if i / float(marks) > lit - 0.25 and lit < 1 else 4)
        out_.append(shown(d, ramp))
    return out_


def chant():
    """A chant: a circle of signs lights up on the ground, sign after sign, turns slowly, and violet light goes up from it."""
    g = Gift("Chant", 96, chant.__doc__)
    opens(g, circle_pics(DUSK), 0, (0, 3, 7, 14, 22, 62, 70, 77, 84), 2.0, spin=0.5)
    light = streaks_pics(DUSK, 44, 60, 14, 8, 41)
    g.flat(light, lambda f: standing(2.0, light[0].shape[0], -8), (14, 86), 2.0, frame=lambda f: (f - 14) / 5.0)
    for i in range(4):
        d = D.Ink(19, 19)
        m = sign_mask(d, i, 9.5, 9.5, 0.0, 1.35)
        d.contour(0, 0, over=m)
        d.lay(m, 4)
        s = 12 + 9 * i
        g.flat(shown(d, DUSK), lambda f, i=i, s=s: (46 * math.cos(TAU * i / 4 + 0.05 * f), 12 + 1.9 * (f - s), 30 * math.sin(TAU * i / 4 + 0.05 * f)), (s, s + 48), 2.0, size=lambda f, s=s: swell(f, s, s + 48, 7, 20))
    return g


def crest_plate(k=1.0):
    """A small heater shield of red with a golden rim and a golden fist of a boss, in blocks."""
    rows = ((14, 40, 34), (6, 14, 24), (0, 6, 12))

    def value(p, n, frame):
        x, y = np.abs(p[..., 0]), p[..., 1]
        far = np.full(x.shape, 99.0)
        for j, (y0, y1, w) in enumerate(rows):
            below = rows[j + 1][2] / 2.0 if j + 1 < len(rows) else 0
            here = (y >= y0) & (y < y1)
            far = np.where(here, np.minimum(w / 2.0 - x, np.where(x > below, y - y0, 99)), far)
        far = np.minimum(far, 40 - y)
        k = np.where(far < 1.4, 0.0, np.where(far < 5.0, 0.62 - 0.12 * (p[..., 0] > 0), 0.30 - 0.08 * (p[..., 0] > 0) + 0.003 * y))
        return k if abs(n[2]) > 0.5 else np.full(x.shape, 0.55 if n[1] > 0 else 0.20)

    def build(node):
        for j, (y0, y1, w) in enumerate(rows):
            box(node, "%s%d" % (node.name, j), (w, y1 - y0, 7), (0, (y0 + y1) / 2.0, 0), value, GOLD)
        box(node, node.name + "b", (13, 13, 6), (0, 24, 5), lambda p, n, f: np.where(np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1])) > 5.2, 0.05, np.where(np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1])) > 3, 0.58, 0.80)) if n[2] > 0.5 else np.full(p.shape[:2], 0.40), LIGHT, rot=q_axis("z", 45), off=(0, 0, 0))
    return build


def eye_pic(ramp=GOLD):
    """An eye that burns, seen from the side it looks at."""
    d = D.Ink(23, 15)
    c = (11.5, 7.5)
    m = d.disc(c[0], c[1] + 6.5, 11.5) & d.disc(c[0], c[1] - 6.5, 11.5)
    d.contour(0, 0, over=m)
    d.lay(m, 4)
    d.lay(d.disc(c[0], c[1], 4.4) & m, 2)
    d.lay(d.disc(c[0], c[1], 2.9), 0)
    d.lay(d.disc(c[0] - 1.6, c[1] - 1.6, 1.0), 6)
    return shown(d, ramp)


def taunt():
    """Here I am: a red and golden crest slams down over him between two crossed swords, rings go out from it, and eyes come from the enemies'
    side and fasten on it."""
    g = Gift("Taunt", 96, taunt.__doc__)
    y = lambda f: 142 + 52 * (1 - min(1.0, f / 9.0)) ** 1.6 - (5 * math.sin(math.pi * min(1.0, max(0.0, (f - 9) / 8.0))))
    size = lambda f: min(1.0, (f + 3) / 6.0) * (1 - ease(80, 94, f))
    g.group(crest_plate(), lambda f: (0, y(f) - 4, 8), (0, 94), lambda f: q_mul(q_axis("x", -10), q_axis("y", 70 * (1 - min(1.0, f / 12.0)) ** 2)), size)
    for s in (-1, 1):
        g.group(blade(44), lambda f, s=s: (s * -17 * W.back_ease((f - 8) / 8.0, 1.15) if f > 8 else 0, y(f) + 2, 0), (6, 94), lambda f, s=s: q_mul(q_axis("x", -10), q_axis("z", s * -52 * min(1.15, max(0.0, W.back_ease((f - 8) / 8.0, 1.15))))), size, "sword")
    cry(g, GOLD, (0, 158, -10), (9, 20), 3.0, 24, 24)
    dust(g, 9, 1.8, 2.0)
    look = eye_pic()
    for i in range(3):
        s, to = 18 + 6 * i, np.array(((40, 176, 14), (47, 150, 18), (38, 126, 16))[i], float)
        frm = to + np.array((92, (24, 4, -18)[i], (-10, 0, 10)[i]))
        g.flat(look, lambda f, s=s, to=to, frm=frm: frm + (to - frm) * out((f - s) / 16.0, 2.6) + np.array((0, 1.5 * math.sin(0.3 * f), 0)), (s, 88), 1.35, size=lambda f, s=s: min(1.0, (f - s + 1) / 5.0) * (1 - ease(78, 88, f)) * (1 - 0.9 * (math.exp(-((f - s - 34) / 2.0) ** 2))))
    return g


def buckler(k=1.0):
    """A round shield in blocks: eight sides, a rim of brass, planks of steel, a boss."""
    def plate(p, n, frame):
        r = np.hypot(p[..., 0], p[..., 1])
        t = np.arctan2(p[..., 1], p[..., 0])
        v = 0.40 - 0.10 * (p[..., 0] + 0.6 * -p[..., 1] > 0) + 0.05 * (np.floor((p[..., 0] + 60) / 9) % 2)
        v = np.where(np.abs((p[..., 0] + 58.5) % 9 - 4.5) > 3.8, v - 0.14, v)
        return np.where(np.abs(r - 13) < 1.2, v - 0.12, v) if abs(n[2]) > 0.5 else np.full(p.shape[:2], 0.24)

    def build(node):
        for i, (w, h) in enumerate(((46, 20), (20, 46), (36, 36))):
            box(node, "%sp%d" % (node.name, i), (w, h, 5), (0, 0, 0.3 * i), plate, STEEL, glow=False)
        for i in range(8):
            a = TAU * i / 8
            box(node, "%sr%d" % (node.name, i), (7, 21, 8), (24.5 * math.cos(a), 24.5 * math.sin(a), 1), lambda p, n, f, a=a: np.where(np.abs(p[..., 0]) > 2.4, 0.06, 0.52 - 0.22 * (math.cos(a) - math.sin(a) > 0.2)) if n[2] > 0.5 else np.full(p.shape[:2], 0.5 if n[1] > 0.4 else 0.16), LIGHT, rot=q_axis("z", 45 * i), off=(0, 0, 0), glow=False)
        box(node, node.name + "b", (14, 14, 9), (0, 0, 5), lambda p, n, f: np.where(np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1])) > 5.8, 0.06, np.where(np.maximum(np.abs(p[..., 0] + 1), np.abs(p[..., 1] - 1)) > 3, 0.46, 0.76)) if n[2] > 0.5 else np.full(p.shape[:2], 0.40), LIGHT, rot=q_axis("z", 45), off=(0, 0, 0), glow=False)
    return build


def guard():
    """A guard: a round shield snaps up before him, gives a little under what it expects, a light runs round its rim, and it is put away."""
    g = Gift("Guard", 66, guard.__doc__)
    k = lambda f: 1.1 * (W.back_ease(f / 9.0, 1.14) if f < 9 else 1.0)
    at = lambda f: (60 + 8 * math.sin(math.pi * min(1.0, max(0.0, (f - 9) / 12.0))) * -1 - 26 * (1 - min(1.0, f / 9.0)), 76 - 40 * (1 - min(1.0, f / 9.0)) - 48 * ease(50, 64, f) ** 1.5, 22)       # so far before him that the Tank's own shield does not hide it
    g.group(buckler(), at, (0, 64), lambda f: q_mul(q_axis("y", 34 - 80 * (1 - min(1.0, f / 9.0))), q_axis("z", 60 * (1 - min(1.0, f / 9.0)))), lambda f: k(f) * (1 - 0.8 * ease(54, 64, f)))
    run = lambda f: TAU * (0.35 - (f - 10) / 26.0)
    for j in range(2):
        g.flat(glint_pics(LIGHT, 8), lambda f, j=j: np.array(at(f)) + B.q_to_mat(q_axis("y", 34))[:3, :3] @ np.array((27 * math.cos(run(f) + math.pi * j), 27 * math.sin(run(f) + math.pi * j), 11)), (10, 40), 1.7, frame=lambda f: 1 + (f // 4) % 3)
    ripple(g, STEEL, 6, 1.6, 24, 1.4, 8)
    return g


def tower_plate(w=42, h=86, rim=LIGHT, face=STEEL, glow=False, sign=True):
    """A tower shield in three staves that bend round: iron with rivets, rims of brass above and below, a golden bar down its middle."""
    def stave(s):
        def f(p, n, frame):
            x, y = p[..., 0], p[..., 1]
            v = 0.42 - 0.10 * (s > 0) + 0.05 * (s < 0) + 0.0012 * (y - h / 2)
            v = v + 0.05 * (np.floor((y + 0.7 * x + 90) / 17) % 2)
            if abs(n[2]) > 0.5:
                e = w / 6.0 + 0.5 - np.abs(x)
                v = np.where(e < 1.6, 0.10, v)
                rivet = (np.abs((y % 18) - 9) < 1.8) & (np.abs(np.abs(x) - w / 6.0 + 4) < 1.8)
                v = np.where(rivet, 0.74, v)
                return v
            return np.full(p.shape[:2], 0.56 if n[1] > 0 else 0.16)
        return f

    def brass(p, n, f):
        return np.where((np.abs(p[..., 1]) > 2.6), 0.05, 0.50) if n[2] > 0.5 else np.full(p.shape[:2], 0.60 if n[1] > 0 else 0.14)

    def build(node):
        for i, s in enumerate((-1, 0, 1)):
            q = q_axis("y", s * 24)
            x = s * w * 0.325
            hh = h if s == 0 else h - 8
            size = (int(w / 3) + 1, hh, 6)
            part = Node("%ss%d" % (node.name, i), pivot=(x, h / 2.0, -abs(s) * w * 0.07), rot=q, shape=Shape("box", size, shading="fullbright" if glow else "flat", painter=painted(size, (0, h / 2.0, 0), stave(s), face)))
            node.add(part)
            box(part, part.name + "t", (int(w / 3) + 3, 7, 9), (0, hh / 2.0 - 1, 0), brass, rim, off=(0, 0, 0), glow=glow)
            box(part, part.name + "u", (int(w / 3) + 3, 7, 9), (0, -hh / 2.0 + 6, 0), brass, rim, off=(0, 0, 0), glow=glow)
        if sign:
            box(node, node.name + "m", (6, h - 34, 5), (0, h / 2.0, 4), lambda p, n, f: np.where(np.abs(p[..., 0]) > 1.8, 0.06, 0.56) if n[2] > 0.5 else np.full(p.shape[:2], 0.30), rim, off=(0, 0, 0), glow=glow)
            box(node, node.name + "b", (15, 15, 8), (0, h * 0.56, 5), lambda p, n, f: np.where(np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1])) > 6.2, 0.05, np.where(np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1])) > 3.6, 0.46, 0.80)) if n[2] > 0.5 else np.full(p.shape[:2], 0.40), rim, rot=q_axis("z", 45), off=(0, 0, 0), glow=glow)
    return build


def slams(f, s, high=120):
    """A heavy thing that is let fall: how high it still is; it lands at s + 9 with a jolt."""
    k = min(1.0, max(0.0, (f - s) / 9.0))
    return high * (1 - k * k) + (5.0 * math.sin(math.pi * min(1.0, (f - s - 9) / 6.0)) if s + 9 <= f <= s + 15 else 0.0)


def line():
    """The line holds: a tower shield comes down before him and stands; where each of the band has one they are a wall."""
    g = Gift("Line", 90, line.__doc__)
    sink = lambda f: 96 * ease(74, 88, f) ** 1.4
    g.group(tower_plate(), lambda f: (52, slams(f, 0) - sink(f), 20), (0, 88), lambda f: q_mul(q_axis("y", 38), q_axis("x", -5)), None)
    g.flat(dust_pics(DUST, 24, 8), lambda f: (52, 2.0, 20), (9, 38), 1.7, lambda f: LIE, frame=lambda f: (f - 9) / 3.7, both=True)
    for j in range(2):
        glint(g, LIGHT, ((40, 78, 34), (64, 78, 14))[j], 10 + 5 * j, 2.0, 10)
    return g


def bastion():
    """The fortress: four tower shields come down round him one after the other, the ground jolts, and a ring of light runs along their rims."""
    g = Gift("Bastion", 114, bastion.__doc__)
    sink = lambda f: 104 * ease(96, 112, f) ** 1.4
    for i, (x, z, yaw, s) in enumerate(((60, 22, 44, 0), (-56, 14, -46, 7), (26, -52, 12, 14), (-26, -50, -12, 20))):
        g.group(tower_plate(46, 100), lambda f, x=x, z=z, s=s: (x, slams(f, s, 140) - sink(f), z), (s, 112), lambda f, yaw=yaw: q_axis("y", yaw), None, "tower")
        if i < 2:
            g.flat(dust_pics(DUST, 24, 8), lambda f, x=x, z=z: (x, 2.0 + 0.8 * i, z), (s + 9, s + 38), 1.6, lambda f: LIE, frame=lambda f, s=s: (f - s - 9) / 3.7, both=True)
    ripple(g, LIGHT, 28, 2.4, 28, 3.6, 12)
    for j, (x, z) in enumerate(((60, 26), (26, -46), (-26, -44), (-56, 18))):
        glint(g, LIGHT, (x, 104, z), 36 + 5 * j, 2.4, 11)
    return g


def rib_pics(ramp, w=30, h=62, frames=8):
    """One rib of a dome of light: it runs up from the ground, bends over, and goes out from below."""
    out_ = []
    for f in range(frames):
        d = D.Ink(w, h)
        a, b = ((0.0, 0.35), (0.0, 0.72), (0.0, 1.0), (0.0, 1.0), (0.0, 1.0), (0.30, 1.0), (0.58, 1.0), (0.82, 1.0))[f]
        m = np.zeros((h, w), bool)
        heart = m.copy()
        for j in range(60):
            t = j / 59.0
            if not a <= t <= b:
                continue
            x = 3.5 + (w - 7) * (1 - math.cos(t * math.pi / 2))
            y = h - 3 - (h - 7) * math.sin(t * math.pi / 2)
            m |= d.disc(x, y, 2.3 - 0.9 * t)
            heart |= d.disc(x - 0.4, y - 0.4, 1.0 - 0.3 * t)
        d.contour(0, 0, over=m)
        d.lay(m, 2)
        d.lay(heart, 4 if f < 4 else 3)
        out_.append(shown(d, ramp))
    return out_


def sanctuary():
    """Shelter: ribs of light run up out of the ground all round him and meet over his head, a ring of white flowers stands at his feet, and
    the ribs go out from below."""
    g = Gift("Sanctuary", 108, sanctuary.__doc__)
    pics = rib_pics(LIGHT)
    for i, yaw in enumerate((-32, 212, 0, 180, 40, 140)):                          # none of them edge on to the eye
        a = math.radians(yaw)
        r, h, k = 53.0, pics[0].shape[0], 2.3
        w = pics[0].shape[1]
        # a rib stands in the upright plane through his middle: its foot out on the ring, its head over him
        mid = r - w * k / 2.0 + 8
        s = 1.6 * i
        g.flat(pics, lambda f, a=a, mid=mid: (mid * math.cos(a), h * k / 2.0 - 2, -mid * math.sin(a)), (s, 100), k, lambda f, yaw=yaw: q_mul(q_axis("y", yaw), q_axis("y", 180)),
               frame=lambda f, s=s: sum(f - s >= t for t in (0, 5, 10, 16, 40, 80, 86, 92)) - 1, both=True)
    ring = ring_pics(LIGHT, 27, 8, 12)
    opens(g, ring[:5] + [ring[5]], 0, (0, 3, 6, 9, 13, 18, 24), 2.2)
    for i in range(5):
        a, s = TAU * (i + 0.25) / 5, 10 + 3 * i
        g.group(blossom([rgb(c) for c in ("#6b5a86", "#a497be", "#d6cfe6", "#f2eef8", "#ffffff", "#ffffff", "#ffffff")], LIGHT, 7), lambda f, a=a, s=s: (46 * math.cos(a), 5 + 2 * math.sin(math.pi * ease(s, s + 14, f)), 40 * math.sin(a)), (s, 106), lambda f, i=i: q_mul(q_axis("y", 40 * i), q_axis("x", -72)),
                lambda f, s=s: W.back_ease((f - s + 1) / 12.0, 1.2) * (1 - ease(94, 106, f)), "daisy")
    glint(g, LIGHT, (0, 138, 10), 14, 2.6, 12)
    return g


def pip(ramp=LIGHT, size=13):
    """A pip: a block on its corner with a light heart."""
    return lambda node: box(node, node.name + "p", (size, size, 7), (0, 0, 0), lambda p, n, f: np.where(np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1])) > size / 2.0 - 1.4, 0.02, np.where(np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1])) > size / 2.0 - 3.6, 0.42, 0.72)) if n[2] > 0.5 else np.full(p.shape[:2], 0.40 if n[1] > 0 or n[0] < 0 else 0.12), ramp, rot=q_axis("z", 45), off=(0, 0, 0))


def charge():
    """His great move fills: five golden pips light up in a bow over him, one after the other, and run together into one light."""
    g = Gift("Charge", 78, charge.__doc__)
    for i in range(5):
        a, s = math.radians(152 - 31 * i), 5 * i
        home = np.array((50 * math.cos(a), 118 + 46 * math.sin(a), 4))
        g.group(pip(), lambda f, home=home, s=s: home + (np.array((0, 150, 8)) - home) * ease(48, 62, f) - np.array((0, 18 * (1 - min(1.0, (f - s + 1) / 8.0)) ** 2, 0)), (s, 63), lambda f, i=i: q_mul(LEAN, q_axis("z", 8 * math.sin(0.16 * f + i))),
                lambda f, s=s: W.back_ease((f - s + 1) / 9.0, 1.45), "pip")
        glint(g, LIGHT, home + np.array((0, 0, 8)), s + 3, 1.5, 9)
    g.flat(sun_pics(LIGHT, 20, 10, 9), lambda f: (0, 150, 6), (58, 76), 2.0, frame=lambda f: (f - 58) / 2.0)
    ripple(g, LIGHT, 44, 1.8, 24, 1.4, 10)
    return g


def hawk_eye_pics(ramp, frames=5):
    """The eye of a hunter: it opens, its pupil draws together, and a light stands in it."""
    out_ = []
    for f in range(frames):
        d = D.Ink(37, 27)
        cx, cy = 18.5, 14.0
        open_ = (0.12, 0.55, 1.0, 1.0, 1.0)[f]
        x, y = d.X - cx, d.Y - cy - 0.12 * (d.X - cx)                                # it slants, as a bird's does
        lid = 10.0 * open_ * np.sqrt(np.clip(1 - (x / 16.5) ** 2, 0, 1))
        m = (y > -lid * 0.80) & (y < lid * 0.72) & (np.abs(x) < 16.5)
        brow = (y <= -lid * 0.80 + 0.8) & (y > -lid * 0.80 - 3.4 * np.clip(1.2 - np.abs(x + 3) / 18, 0, 1)) & (np.abs(x) < 17)
        d.contour(0, 0, over=m | brow)
        d.lay(brow, 1)
        d.lay(m, 4)
        iris = (0, 7.0, 8.0, 7.6, 7.6)[f]
        d.lay((np.hypot(x, y) < iris) & m, 1)
        d.lay((np.hypot(x, y) < iris - 1.4) & m, 3)
        d.lay((np.hypot(x, y) < iris - 1.4) & (y > 1) & m, 2)
        d.lay((np.hypot(x / (0.9, 0.9, 0.9, 0.5, 0.38)[f], y) < (0, 4.4, 4.8, 5.4, 5.6)[f]) & m, 0)
        if f >= 2:
            d.lay(d.disc(cx - 3.0, cy - 3.6, 1.7), 6)
        out_.append(shown(d, ramp))
    return out_


def aim():
    """She has marked it: the eye of a hunter opens beside her head, its pupil draws together, and three darts of light leave it for them."""
    g = Gift("Aim", 78, aim.__doc__)
    at = np.array((38, 140, 10.0))
    g.flat(hawk_eye_pics(IVORY), lambda f: at, (0, 76), 2.0, size=lambda f: 1 - ease(62, 76, f), frame=lambda f: sum(f >= t for t in (0, 4, 8, 22, 26)) - 1)
    glint(g, GOLD, (at[0] - 6, at[1] + 8, at[2] + 6), 26, 1.8, 10)
    d = D.Ink(23, 9)
    m = d.spindle(11.5, 4.5, 0, 11, 2.6, 0.8)
    d.contour(0, 0, over=m)
    d.lay(m, 4)
    d.lay(d.spindle(13, 4.5, 0, 7, 1.0, 0.8), 6)
    for i in range(3):
        s = 32 + 5 * i
        g.flat(shown(d, GOLD), lambda f, s=s, i=i: at + np.array((24 + 5.2 * (f - s), -0.7 * (f - s) + 4 * (i - 1), 4)), (s, s + 18), 2.0, size=lambda f, s=s: swell(f, s, s + 18, 3, 8))
    ripple(g, GOLD, 10, 1.7, 24, 1.4, 6)
    return g


def note_build(ramp=LIGHT):
    """A note in blocks: a head, a stalk, a flag."""
    v = lambda p, n, f: np.full(p.shape[:2], 0.52 - 0.2 * (n[0] > 0.5) + 0.14 * (n[1] > 0.5) - 0.2 * (n[1] < -0.5))

    def edge_(size):
        return lambda p, n, f: np.where(np.minimum(size[0] / 2.0 - np.abs(p[..., 0]), size[1] / 2.0 - np.abs(p[..., 1])) < 1.2, 0.0, 0.52) if abs(n[2]) > 0.5 else v(p, n, f)

    def build(node):
        for i, (size, at, z) in enumerate((((13, 10, 7), (0, 0, 0), 14), ((4, 27, 4), (5, 13, 0), 0), ((11, 6, 4), (10, 25, 0), -24))):
            box(node, "%s%d" % (node.name, i), size, at, edge_(size), ramp, rot=q_axis("z", z), off=(0, 0, 0))
    return build


def song():
    """A song: golden notes rise round him and swing, and rings run out over the ground in time with them."""
    g = Gift("Song", 90, song.__doc__)
    for i in range(4):
        s, x = 8 * i, (-44, 40, -30, 52)[i]
        g.group(note_build(), lambda f, s=s, x=x, i=i: (x + 7 * math.sin(0.13 * (f - s) + i), 34 + 1.75 * (f - s), 16 - 6 * (i % 2)), (s, s + 60), lambda f, i=i: q_mul(LEAN, q_axis("z", 14 * math.sin(0.13 * f + i))), lambda f, s=s: swell(f, s, s + 60, 7, 18), "note")
    for s in (0, 18, 36):
        ripple(g, LIGHT, s, 1.9, 26, 1.2 + s * 0.02, 12)
    return g


# ---- mends that are not a healer's
def thorn_pics(ramp, r=30, spikes=9, frames=9):
    """A black flower on the ground: hooked thorns that open out of the middle all one way, and draw in again."""
    w = 2 * r + 5
    c = w / 2.0
    out_ = []
    for f in range(frames):
        d = D.Ink(w, w)
        size = (0.36, 0.70, 0.96, 1.0, 0.98, 0.90, 0.72, 0.48, 0.24)[f]
        rr, th = np.hypot(d.X - c, d.Y - c) / (r * size), np.arctan2(d.Y - c, d.X - c)
        t = (th / TAU * spikes + 0.9 * rr + 0.10 * f) % 1.0                          # each leans over as it goes out
        long_ = np.where(np.floor(th / TAU * spikes + 0.9 * rr + 0.10 * f) % 2 == 0, 1.0, 0.80)
        m = (np.abs(t - 0.5) < 0.42 * np.clip(1 - rr / long_, 0, 1) ** 0.75) | (rr < 0.26)
        d.contour(0, 0, over=m)
        d.lay(m, 2)
        d.lay(m & (t < 0.5) & (rr > 0.26), 1)
        d.lay(m & (np.abs(t - 0.5) < 0.05) & (rr < 0.86), 4)
        d.lay(rr < 0.22, 4)
        d.lay(rr < 0.12, 1)
        out_.append(shown(d, ramp))
    return out_


def mend_dark():
    """A mend that is taken from somebody: a black flower of thorns opens under him, violet leaves wind down into it and not up, drops go into
    his breast, and two dark buds open and wither."""
    g = Gift("Mend_Dark", 96, mend_dark.__doc__)
    opens(g, thorn_pics(DUSK), 0, (0, 2, 4, 7, 20, 40, 47, 53, 58, 63), 2.05, spin=-0.8)
    many, long_ = 7, 46
    for j in range(many):
        s = 2 + 5 * j
        down = lambda f, s=s: 1 - min(1.0, max(0.0, (f - s) / float(long_)))        # the way a leaf of a mend goes, backwards
        way = lambda k, j=j: np.array(((22 + 40 * k ** 0.7) * math.cos(TAU * (0.382 * j - 1.1 * k)), 8 + 118 * k, 0.86 * (22 + 40 * k ** 0.7) * math.sin(TAU * (0.382 * j - 1.1 * k))))
        g.group(leaf(DUSK, (38, 32)[j % 2], (10, 9)[j % 2], -0.10), lambda f, down=down, way=way: way(down(f)), (s, s + long_), lambda f, j=j, down=down, way=way: along(way(max(0.0, down(f) - 0.03)) - way(down(f)), 24 * math.sin(0.15 * f + j) + 12, -20),
                lambda f, s=s: swell(f, s, s + long_, 7, 12), "leaf%d" % (j % 2))
    comes_in(g, drop_pic(DUSK, 6), 5, 14, 6, 30, 70, (2, 74, 16), -0.5, 1.6, 15)
    pulse(g, DUSK, (2, 76, 30), 44, 1.9)
    pulse(g, DUSK, (2, 76, 32), 62, 2.2)
    dark = [rgb(c) for c in ("#14061f", "#3a1450", "#6a2680", "#9a47ac", "#c98ad6", "#efd4f4", "#ffffff")]
    buds(g, 2, 24, 8, blossom(dark, RED, 10), 40, 40, 112, 84, 0.95)
    return g


def mend_light():
    """A mend that comes as light (a shield that gives back, a lantern, a card's radiance): a small sun on the ground, golden petals wind up
    round him once, and the light goes into his breast."""
    g = Gift("Mend_Light", 78, mend_light.__doc__)
    opens(g, sun_pics(LIGHT, 26, 10), 0, (0, 2, 4, 6, 14, 24, 30, 35, 39, 44), 1.9, spin=0.4)
    petal = [rgb(c) for c in ("#5a340a", "#a86a14", "#e0a02a", "#ffcb50", "#ffe590", "#fff6d0", "#ffffff")]
    chain(g, lambda j: leaf(petal, (30, 26)[j % 2], (11, 10)[j % 2], 0.02 * (j % 2)), 3, 2, 2, 8, 46, 54, 34, 112, 1.2, phase=0.3, word="petal")
    pulse(g, LIGHT, (2, 78, 28), 34, 1.8)
    crumbs_up(g, 4, LIGHT, 8, 8, life=38)
    return g


def wound_pics(frames=9):
    """A gash of red that closes from its ends, goes gold where it closes, and is a thin light line and then nothing."""
    out_ = []
    for f in range(frames):
        d = D.Ink(48, 34)
        t = f / (frames - 1.0)
        a = math.radians(-32)
        long_, wide = 21 * (1 - 0.72 * t ** 1.4), 4.6 * (1 - t) ** 0.8 + 0.7
        whole = d.spindle(24, 17, a, 22, 1.7, 0.6)
        if t > 0.05:
            d.contour(1, 1, over=whole)
            d.lay(whole, 4, 1)
        if t < 0.86:
            m = d.spindle(24, 17, a, long_, wide, 0.7)
            d.contour(0, 0, over=m)
            d.lay(m, 2)
            d.lay(d.spindle(24, 17, a, long_ * 0.7, wide * 0.45, 0.7), 4)
        out_.append(shown(d, RED, LIGHT))
    return out_


def mend_blood():
    """A wound closes with what was taken for it: red drops come back into him, and a gash on his breast draws shut from its ends and goes
    gold."""
    g = Gift("Mend_Blood", 78, mend_blood.__doc__)
    comes_in(g, drop_pic(RED, 6), 7, 0, 4, 30, 78, (2, 74, 18), 0.6, 1.75, 25)
    g.flat(wound_pics(), lambda f: (2, 74, 30), (4, 76), 2.0, size=lambda f: min(1.0, (f - 3) / 4.0) * (1 - ease(66, 76, f)), frame=lambda f: 0 if f < 20 else (f - 20) / 5.0)
    ripple(g, RED, 6, 1.8, 25, 1.4, 9)
    glint(g, LIGHT, (2, 76, 34), 58, 2.0, 11)
    return g


def dial_pics(ramp, r=30, frames=8):
    """A dial on the ground, twelve strokes and a hand; the hand runs backwards."""
    w = 2 * r + 5
    c = w / 2.0
    out_ = []
    for f in range(frames):
        d = D.Ink(w, w)
        size = (0.6, 1, 1, 1, 1, 1, 1.0, 1.02)[f]
        rr, turn = np.hypot(d.X - c, d.Y - c) / (r * size), d.turn(c, c, -math.pi / 2)
        off = np.abs((turn * 12 + 0.5) % 1.0 - 0.5) / 12.0 * TAU * rr * r * size
        big = np.floor((turn * 12 + 0.5) % 12) % 3 == 0
        left = (1, 1, 1, 1, 1, 1, 0.55, 0.2)[f]
        m = (off < np.where(big, 2.2, 1.2) * left) & (rr < 0.97) & (rr > np.where(big, 0.70, 0.78))
        m |= (rr < 1.0) & (rr > 0.93) & (np.abs(turn * 6 % 1 - 0.5) < 0.5 * left + 0.01)
        hand = -math.pi / 2 - TAU * 0.86 * f / (frames - 1.0)
        d.contour(0, 0, over=m)
        d.lay(m, 3)
        if f < 7:                                                                    # the hand, golden, and where it was: a fan that thins out behind it
            back = ((np.arctan2(d.Y - c, d.X - c) - hand) % TAU) / 1.5
            fan = (back < 1) & (rr < 0.64) & (rr > 0.20) & (f > 0) & (np.floor(rr * 11) % 2 == 0) & (back < 1.15 - rr)
            d.lay(fan & (d.level < 0), 2)
            tip = (c + r * size * 0.90 * math.cos(hand), c + r * size * 0.90 * math.sin(hand))
            side = lambda q, k: (c + r * k * math.cos(hand + q), c + r * k * math.sin(hand + q))
            h_ = d.poly([side(0.55, 0.16), side(0.16, 0.62), side(0.27, 0.62), tip, side(-0.27, 0.62), side(-0.16, 0.62), side(-0.55, 0.16)]) | d.disc(c, c, 4.2)
            d.contour(0, 1, over=h_)
            d.lay(h_, 3, 1)
            d.lay(d.disc(c, c, 2.2), 5, 1)
        out_.append(shown(d, ramp, LIGHT))
    return out_


def undo():
    """The last hit is taken back: a dial lies under him and its hand runs backwards; the splinters of the blow leap up off the ground and go back
    into the place, the cut draws itself in, and he is whole."""
    g = Gift("Undo", 96, undo.__doc__)
    pale = [rgb(c) for c in ("#12303a", "#1f6070", "#3c9ca4", "#7fd0c4", "#c0f0da", "#f0fff0", "#ffffff")]
    opens(g, dial_pics(pale), 0, (0, 4, 10, 16, 22, 28, 34, 72, 84), 2.05)
    heart = np.array((2, 74, 22.0))
    rng = np.random.default_rng(41)
    for i in range(9):                                                                # a blow's chips, their flight played from its end
        a = rng.uniform(0, TAU)
        push = np.array((math.cos(a), 0.8 * math.sin(a))) * rng.uniform(1.4, 2.6)
        keys = P.flight(heart[1], push, rng.uniform(1.6, 3.6), 3.0, rng.uniform(9, 16), 40)
        t = [k for k, _o, _r in keys]
        tw = np.array([r_ for _k, _o, r_ in keys])
        ox = [np.array([o[q] for _k, o, _r in keys]) for q in (0, 1, 2)]
        s = 3 * (i % 3)
        back = lambda f, s=s: 40 - min(40.0, max(0.0, (f - s - 6) * 1.05))
        g.group(crumb(RED if i % 3 else GOLD, 6, 0.56), lambda f, ox=ox, t=t, back=back: heart + np.array([np.interp(back(f), t, v) for v in ox]), (0, s + 45), lambda f, tw=tw, t=t, back=back: q_mul(q_axis("x", np.interp(back(f), t, tw)), q_axis("z", 0.6 * np.interp(back(f), t, tw))),
                lambda f, s=s: min(1.0, (f + 1) / 5.0) * (1 - 0.6 * ease(s + 38, s + 45, f)), "chip%d" % (0 if i % 3 else 1))
    pics = [np.array(p) for p in D.blade_slash()][:13][::-1]                          # the cut of a blade, drawn backwards
    y0 = min(np.nonzero(p[..., 3])[0].min() for p in pics if p[..., 3].any())
    y1 = max(np.nonzero(p[..., 3])[0].max() for p in pics if p[..., 3].any()) + 1
    pics = [p[y0:y1] for p in pics]
    g.flat(pics, lambda f: (2, 74, 34), (30, 66), 1.7, frame=lambda f: (f - 30) / 2.8)
    pulse(g, pale, (2, 76, 30), 62, 2.2, 18)
    return g


GIFTS = {"Rpg_Prop_Mend": mend, "Rpg_Prop_Mend_Big": mend_big, "Rpg_Prop_Mend_Small": mend_small, "Rpg_Prop_Rise": rise,
         "Rpg_Prop_Die": die_owed, "Rpg_Prop_Die_Keen": die_keen, "Rpg_Prop_Flip": flip, "Rpg_Prop_Mana": mana, "Rpg_Prop_Edge": edge,
         "Rpg_Prop_Shout": shout, "Rpg_Prop_Howl": howl, "Rpg_Prop_Fury": fury, "Rpg_Prop_Swift": swift, "Rpg_Prop_Sidestep": heels, "Rpg_Prop_Chant": chant, "Rpg_Prop_Taunt": taunt, "Rpg_Prop_Guard": guard,
         "Rpg_Prop_Line": line, "Rpg_Prop_Bastion": bastion, "Rpg_Prop_Sanctuary": sanctuary, "Rpg_Prop_Charge": charge, "Rpg_Prop_Aim": aim, "Rpg_Prop_Song": song,
         "Rpg_Prop_Mend_Dark": mend_dark, "Rpg_Prop_Mend_Light": mend_light, "Rpg_Prop_Mend_Blood": mend_blood, "Rpg_Prop_Undo": undo}


# ------------------------------------------------------------------------------------------------ the pack's files
RPG = os.path.join(P.REPO, "src", "main", "resources", "rpg")
# what a shield is made of, by the move that lays it (any other: light)
LAID = {"Earth Armor": "rock", "Bulwark": "iron", "Shield Bash": "iron", "Guard": "iron"}


def export():
    """The shields' models, their clips, and their rows of rpg/worn.json (worn4.export has written the rest of it)."""
    import last6
    SHIELDS.update(last6.SHIELDS)                            # (the evolutions' own: Soak's shield of water)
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


def rigs(path, block=110.0):
    """The worn things with a count, at their first and their last."""
    rows = [(w, c) for w in WORN for c in (1, WORN[w][0](W.PERSON).steps)]
    board = Image.new("RGB", (len(rows) * 210, 230))
    for i, (word, c) in enumerate(rows):
        model, atlas, clips, n = WORN[word][0](W.PERSON).build()
        board.paste(view([(model, atlas, clips["Loop%d" % c], 20, (0, 0, 0), TOWARD, 1.0)], ("meadow", "earth", "sand", "snow")[i % 4], ("Tank", "Warrior")[i % 2], block), (i * 210, 0))
        P.label(board, (i * 210 + 5, 4), "%s %d (%d nodes, %s)" % (word, c, n, "x".join(map(str, atlas.shape[1::-1]))))
    board.save(path)
    print(path, board.size)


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
    if what[0] == "rig":
        rigs(P.OUT + "rigs.png")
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
