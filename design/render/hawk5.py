"""The Fire Hawk (Dec 23, 2026): the bird an evolved Fireball sends out, and the one that then sits on whoever it burnt. Angel's film of
Dec 23 showed the game's own brown hawk there, 80 px wide, with no fire on it. This one is ours, in blocks as a thing with a body is
(prop3.py's first page): a hawk made of flames.

    its body, head and the arms of its wings are blocks, white-hot at the heart, yellow, orange where they end; beak, eyes and claws are
    coal, so that the shape reads. Every flight feather is a block with a tongue of fire on it (six to a wing, three to the tail, two
    on its head), a drawing of four frames that licks for as long as anything of it plays. All of it is fullbright (the client's bloom
    gives it its halo) in the colours of the pack's own flames (fx_draw.HOT); it has a lamp, and embers fall from its wings and tail.

One model for both of its places (forms.json: shots.hawk, guests.hawk; tools/forms_rpg.py), so the bird that arrives is the bird that
stays. Its floor is the place it sits on, its +Z is where it looks. It sits in its rest pose: whatever the client shows before a clip
has reached it is a hawk that sits. Its clips:

    Fly    0.45 s, a loop: one beat of the wings, two joints a wing and the tips late, the tail in a wave; its middle is on its floor,
           because what is shot flies by its middle (stage/Paths)
    On     1.0 s: it comes out of its flight (its back to where it will look), turns with wide wings and brakes, stands, folds them half
    Loop   2.4 s: it sits, breathes, turns its head to the eye once and back, ruffles
    Off    0.6 s: it flares up and goes to sparks

python3 hawk5.py                  a sheet of its poses (PROP3_OUT/hawk_poses.png)
python3 hawk5.py grounds [out]    as large as a fight shows it, on a meadow, on earth, on sand and on snow, flying and sitting, and at half that
python3 hawk5.py gif [out]        Fly, and Loop on the shoulder of a stand-in of ours (stand5.py), where the stage puts it (forms.json: perches)
python3 hawk5.py export           the pack's files: Rpg_Guest_Fire_Hawk (worn3.py export writes it with the others)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
import prop3 as P
from blocky import Node, Shape, q_axis, q_mul

import fx_draw as D

NAME = "Guest_Fire_Hawk"
PX = 64
TAU = 2 * math.pi
FRAMES = 4                                      # the drawings of a tongue of fire
HOT = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in D.HOT]            # deep red, red, orange, amber, yellow, pale, white
COAL = [(10, 6, 9), (24, 14, 17), (44, 27, 27), (72, 44, 36), (112, 68, 46)]
HIGH = 27.0                                     # how high the middle of its body is over what it sits on, texels
SITS = (0.38, 0.05)                             # where its flight ends, by its middle: so far before the place it will sit on, and over it, blocks (forms.json: shots.hawk.sits)
LAMP = {"Color": "#c52", "Radius": 3}           # the light it throws: a lawn gives back green, so there is little of it in the lamp (tech notes, "Props")
EMBERS = "Rpg_Hawk_Embers"                      # what falls off it, and the nodes it falls from
FALLS = ("Tail1F", "Q5LF", "Q5RF")


# ------------------------------------------------------------------------------------------------ paint
def _grain(p, seed, cell=4.0):
    """A slow, blocky change of heat over a surface."""
    q = np.floor(np.asarray(p) / cell).astype(int)
    return D._hash(q[..., 0] * 7 + q[..., 2] * 13, q[..., 1] * 5 + q[..., 2] * 3, seed) - 0.5


def places(size, face, w, h):
    """Where each texel of a box's face lies, in the box's own texels from its middle, and which way the face looks."""
    normal, corners = B._BOX_FACES[face]
    bl, br, tr, tl = np.array(corners, float) * (np.array(size, float) / 2)
    u, v = (np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h
    return tl[None, None] + u[None, :, None] * (br - bl)[None, None] + v[:, None, None] * (bl - tl)[None, None], normal


def down(p, normal, wide=5.0, long_=4.5, deep=0.13):
    """Small feathers that lie over one another toward the tail: each pale at its root, its edge a dark bow."""
    along = -p[..., 2] if abs(normal[2]) < 0.5 else -p[..., 1]
    across = p[..., 1] if abs(normal[0]) > 0.5 else p[..., 0]
    row = np.floor(along / long_ + 40)
    v = along / long_ + 40 - row
    u = np.abs((across / wide + 40.5 + 0.5 * (row % 2)) % 1 - 0.5) * 2                # 0 on a feather's shaft, 1 between two
    return deep * np.where(v > 0.98 - 0.42 * u * u, -1.0, 0.42 - 0.62 * v)


def solid(size, heat, seed=1, ramp=HOT, rough=0.03, edge=0.10, cut=None, feathers=None):
    """A block of fire. heat(p): how hot it is there, 0 (deep red) to 1 (white); its upper edges a step hotter, its lower ones cooler,
    since nothing lights a thing that burns and its blocks must stand off one another. cut(p): where there is nothing of it.
    feathers: its small ones (wide, long, how deep)."""
    def paint(face, w, h, frame=None):
        p, n = places(size, face, w, h)
        t = heat(p) + rough * _grain(p, seed) * 2 + 0.05 * n[1] - 0.05 * abs(n[0]) + 0.02 * n[2]
        if feathers:
            t = t + down(p, n, *feathers)
        i, j = np.mgrid[0:h, 0:w]
        if face not in ("top", "bottom"):
            t = t + edge * (i == 0) - edge * (i == h - 1)
        k = np.clip(np.round(t * 14) / 14, 0, 1) * (len(ramp) - 1)
        lo = np.minimum(np.floor(k).astype(int), len(ramp) - 2)
        c = np.array(ramp, float)
        rgb = c[lo] + (c[lo + 1] - c[lo]) * (k - lo)[..., None]
        return np.dstack([rgb, np.where(cut(p), 0.0, 255.0) if cut else np.full((h, w), 255.0)]).round().astype(np.uint8)
    return paint


def tongue(w, h, salt=1, hot=1.0, bend=0.0, slim=0.40, ramp=None):
    """A tongue of fire that streams away from its root (the foot of the picture) in FRAMES drawings: its edge is cut in steps, its
    heart is pale near the root alone and its rim deep red, so that it holds its shape on any ground. slim: how far out it begins to
    draw in to its point. ramp: the colours of another element (fx_draw)."""
    out = []
    for f in range(FRAMES):
        d = D.Ink(w, h)
        t = f / FRAMES
        v = np.floor((h - d.Y) / 2.0) * 2.0 / h                                  # 0 at its root, 1 at its tip, two rows at a time
        middle = w / 2 + w * (0.20 * np.sin(TAU * (0.95 * v - t)) * v ** 1.2 + bend * v * v)
        lick = 0.13 * np.sin(TAU * (2.1 * v - 2 * t) + salt) + 0.09 * np.sin(TAU * (3.4 * v - t) + 2.3 * salt)
        wide = w * 0.5 * np.clip(np.where(v < slim, 0.96, 1 - (np.clip(v - slim, 0, 1) / (1 - slim)) ** 1.25) + lick * np.clip(v * 2.2, 0, 1), 0, 1)
        u = np.abs(d.X - middle)
        inside = (u < wide - 0.1) & (wide > 0.8)
        heat = (1 - (u / np.maximum(wide, 0.5)) ** 1.5) * (0.98 * hot - 0.80 * v) + 0.08 * (D._hash(np.floor(d.X / 2), np.floor(d.Y / 3) + 7 * f, salt) - 0.5)
        level = np.select([heat > 0.84, heat > 0.64, heat > 0.42, heat > 0.20, heat > 0.07], [5, 4, 3, 2, 1], 0)
        d.lay(inside, level)
        y, x = h * (0.02 + 0.13 * ((t * 2 + 0.31 * salt) % 1)), w * (0.5 + bend + 0.22 * math.sin(TAU * t + salt))        # a lick that has let go of the tip
        d.lay((np.abs(d.X - x) < 1.1) & (np.abs(d.Y - (h * 0.17 - y) - 1) < 1.6) & (d.level < 0), 2 if f % 2 else 1)
        out.append(np.array(d.image([ramp or D.HOT])))
    return out


def eye(face, w, h, frame=None):
    """Coal, with a spark in it that looks ahead."""
    img = np.zeros((h, w, 4), np.uint8)
    img[...] = (22, 10, 12, 255)
    if face in ("left", "right"):
        ahead = w - 4 if face == "left" else 2                                    # (a left face runs forward along u, a right one back)
        img[1:3, ahead:ahead + 2] = (255, 222, 114, 255)
        img[1, ahead if face == "right" else ahead + 1] = (255, 255, 255, 255)
    return img


# ------------------------------------------------------------------------------------------------ how it is held
def conj(q):
    return (q[0], -q[1], -q[2], -q[3])


def mirror(q):
    return (q[0], q[1], -q[2], -q[3])


def turned(x=0, y=0, z=0):
    return q_mul(q_mul(q_axis("z", z), q_axis("y", y)), q_axis("x", x))


class Held:
    """How the bird is held at a moment. body: its nose up, head: turned (nose up, to its left, tilted) whatever the body does; wings
    (left, right): the arm (its tip lifted, swept back, its leading edge up) and the hand on it (lifted, swept back), degrees; legs: how
    far they are drawn up and back; tail: (raised, fanned); fan: how far its flight feathers stand apart, 1 as in flight; at, face: where
    the whole of it is and which way it is turned."""

    def __init__(self, body=50, head=(2, 0, 0), arm=(50, 26, 0), hand=(4, 30), legs=0.0, tail=(17, 0), fan=0.75, at=(0, 0, 0), face=(0, 0, 0), arm2=None, hand2=None):
        self.body, self.head, self.arm, self.hand, self.legs, self.tail, self.fan, self.at, self.face = body, head, arm, hand, legs, tail, fan, at, face
        self.arm2, self.hand2 = arm2 or arm, hand2 or hand

    PARTS = (("body", 1), ("head", 3), ("arm", 3), ("hand", 2), ("legs", 1), ("tail", 2), ("fan", 1), ("at", 3), ("face", 3), ("arm2", 3), ("hand2", 2))

    def numbers(self):
        return np.concatenate([np.atleast_1d(np.array(getattr(self, k), float)) for k, _n in self.PARTS])

    @classmethod
    def of(cls, v):
        out, i = {}, 0
        for k, n in cls.PARTS:
            out[k] = float(v[i]) if n == 1 else tuple(float(x) for x in v[i:i + n])
            i += n
        return cls(**out)

    def but(self, **k):
        """The same, but for this."""
        v = {p: getattr(self, p) for p, _n in self.PARTS}
        for side in ("arm", "hand"):                    # (both wings, unless one is named)
            if side in k and side + "2" not in k:
                k[side + "2"] = k[side]
        return Held(**dict(v, **k))

    def joints(self):
        """Each joint's orientation in its parent's frame; where the whole bird is."""
        body = q_axis("x", -self.body)
        out = {"Bird": turned(-self.face[0], self.face[1], self.face[2]), "Body": body, "Head": q_mul(conj(body), turned(-self.head[0], self.head[1], self.head[2])),
               "Rump": q_axis("x", 8 + self.tail[0])}
        for k, yaw in ((1, 0), (2, 20), (3, -20)):
            out["Tail%d" % k] = q_axis("y", -yaw * (1 + self.tail[1] / 20.0))
        for side, (lift, sweep, twist), (up, back) in (("L", self.arm, self.hand), ("R", self.arm2, self.hand2)):
            arm, hand = q_mul(q_axis("z", lift), q_mul(q_axis("y", sweep), q_axis("x", -twist))), q_mul(q_axis("z", up), q_axis("y", back))
            out["Arm" + side], out["Hand" + side] = q_mul(conj(body), arm if side == "L" else mirror(arm)), hand if side == "L" else mirror(hand)
            out["Leg" + side] = q_mul(conj(body), q_axis("x", -8 + 92 * self.legs))
            for i, f in enumerate(FEATHERS):
                out["Q%d%s" % (i + 1, side)] = q_axis("y", (-1 if side == "L" else 1) * f[3] * self.fan)
        return out


# a feather: of which joint, how far out along it and back from it; how far it is turned out from straight back; the length of its block and of its fire
FEATHERS = [("Arm", 4, -5, 0, 15, 27), ("Arm", 12, -5, 5, 16, 29), ("Arm", 20, -5, 12, 17, 31), ("Hand", 6, -4, 24, 17, 33), ("Hand", 11, -3, 42, 17, 33), ("Hand", 13, -1, 61, 16, 33)]
SIT = Held()                                    # its wings half raised: at 34 degrees the near one would be seen edge-on, a plank (the eye looks down by as much)


# ------------------------------------------------------------------------------------------------ the bird
class Bird:
    """Its nodes, by name; sizes in texels, sixty-four to a block. Left is +X."""

    def __init__(self):
        self.nodes, self.like, self.sit = {}, {}, SIT.joints()
        self.root = Node("Root")
        self.nodes["Root"] = self.root
        self.build()
        self.rest = {n: x.rot for n, x in self.nodes.items()}

    def add(self, of, name, at, turn=None, shape=None, like=None):
        """like: the node whose texture this one shows too (the other way round, if this is on the right side)."""
        n = Node(name, pivot=at, rot=turn or self.sit.get(name, B.QI), shape=shape)
        self.nodes[of].add(n)
        self.nodes[name] = n
        if like:
            self.like[name] = like
        return n

    def box(self, size, heat, at=(0, 0, 0), seed=1, faces=None, **how):
        return Shape("box", size, offset=at, shading="fullbright", painter=solid(size, heat, seed, **how), faces=faces, transparent="cut" in how)

    def flame(self, w, long_, salt, hot=1.0, bend=0.0, slim=0.40):
        """A tongue that streams back (-Z) from its node."""
        pics = tongue(w, long_, salt, hot, bend, slim)
        return Shape("box", (w, 2, long_), offset=(0, 0, -long_ / 2), shading="fullbright", faces=["top", "bottom"], transparent=True, frames=FRAMES,
                     painter=lambda face, w_, h_, frame=0: pics[frame or 0] if face == "top" else pics[frame or 0][::-1])

    def build(self):
        away = lambda p, k: k * np.abs(p[..., 0])
        coal = lambda size, at=(0, 0, 0), seed=3, lit=0.35, **how: self.box(size, lambda p: lit + 0.25 * p[..., 1] / size[1], at, seed, ramp=COAL, rough=0.06, edge=0.16, **how)
        self.add("Root", "Bird", (0, HIGH, 0))
        # ---- the body: orange over its back, the heart of the fire in its breast
        small = (5.0, 4.5, 0.12)
        self.add("Bird", "Body", (0, 0, 0), None, self.box((19, 17, 26), lambda p: 0.52 + 0.009 * p[..., 2] - 0.018 * p[..., 1] - away(p, 0.006), (0, 0, 1), 2, feathers=small))
        self.add("Body", "Breast", (0, -3.6, 7), B.QI, self.box((14, 13, 18), lambda p: 0.80 + 0.004 * p[..., 2] - away(p, 0.018) - 0.008 * p[..., 1], seed=5, feathers=(4.7, 4.0, 0.09)))
        self.add("Body", "Rump", (0, 0.5, -11), None, self.box((14, 12, 12), lambda p: 0.44 + 0.012 * p[..., 2] - 0.012 * p[..., 1] - away(p, 0.008), (0, 0, -4), 7, feathers=small))
        self.add("Body", "Neck", (0, 2.5, 12), q_axis("x", 20), self.box((14, 13, 10), lambda p: 0.58 - 0.024 * p[..., 1] + 0.01 * p[..., 2], (0, 1, 1), 8, feathers=small))
        # ---- the head: long and flat, a cap of deep orange over pale cheeks, a shelf of a brow; the beak goes on from the brow and hooks
        cap = lambda p: np.where(p[..., 1] > 1.4, 0.34 + 0.012 * p[..., 2], 0.80 - 0.012 * np.abs(p[..., 0]) + 0.008 * p[..., 2])
        self.add("Body", "Head", (0, 5.0, 16), None, self.box((12, 10, 18), cap, (0, 4, 6), 9))
        self.add("Head", "Beak", (0, 5.0, 14.4), q_axis("x", 12), self.box((5, 5, 8), lambda p: np.where(p[..., 2] < 0, 0.94, 0.14), (0, 0, 2.6), 10, ramp=COAL + [HOT[3]], rough=0.0, edge=0.06))
        self.add("Beak", "Hook", (0, 0.2, 6.0), q_axis("x", 24), coal((3, 8, 4), (0, -2.4, 0), 4, 0.20))
        for s, side in ((1, "L"), (-1, "R")):
            self.add("Head", "Eye" + side, (s * 6.1, 4.6, 9.4), q_axis("x", 10), Shape("box", (2, 4, 8), shading="fullbright", painter=eye), like=None if s > 0 else "EyeL")
            self.add("Head", "Brow" + side, (s * 5.0, 7.8, 8.6), q_mul(q_axis("y", s * -8), q_axis("x", 13)), self.box((5, 3, 16), lambda p: 0.10 + 0.010 * p[..., 2], seed=12), like=None if s > 0 else "BrowL")
        self.add("Head", "Crest1", (0, 8.6, 1), q_axis("x", 8), self.flame(10, 24, 5, 0.92))                      # fire that streams back from its brow and its nape
        self.add("Head", "Crest2", (0, 4.4, -2), q_axis("x", -10), self.flame(12, 24, 8, 0.95))
        # ---- the tail: three flames
        for k, x in ((1, 0), (2, 4.5), (3, -4.5)):
            name = "Tail%d" % k
            self.add("Rump", name, (x, 1 - 1.4 * (k > 1), -9), None, self.quill(14, 15 + (k > 1)), like="Tail2" if k == 3 else None)
            self.add(name, name + "F", (0, 0, -11), B.QI, self.flame(12, 31 if k == 1 else 28, 11 + (k > 1), 0.95), like="Tail2F" if k == 3 else None)
        # ---- the legs: feathered with fire, the toes of coal
        toes = lambda p: (p[..., 2] > -2.5) & (np.abs(np.abs(p[..., 0]) - 2.0) < 0.6)
        for s, side in ((1, "L"), (-1, "R")):
            twin = lambda n: None if s > 0 else n + "L"
            self.add("Body", "Leg" + side, (s * 5.0, -6.5, -4), None, self.box((7, 12, 8), lambda p: 0.44 + 0.024 * p[..., 1], (0, -4, 0), 21), like=twin("Leg"))
            self.add("Leg" + side, "Claw" + side, (0, -11.5, 1), q_axis("x", 8), coal((9, 4, 12), (0, -1, 2), 22, 0.30, cut=toes), like=twin("Claw"))
        # ---- the wings: an arm, a hand, six feathers of fire, each a little longer than the one before it
        cloak = lambda p, a: a + 0.026 * p[..., 2] - 0.26 * (p[..., 2] > 4.4)                  # (its leading edge is a line of red)
        for s, side in ((1, "L"), (-1, "R")):
            arm, hand = "Arm" + side, "Hand" + side
            self.add("Body", arm, (s * 8, 5.5, 8), None, self.box((23, 6, 13), lambda p: cloak(p, 0.64), (s * 10.5, 0, -2), 31, feathers=(5.8, 4.4, 0.15)), like="ArmL" if s < 0 else None)
            self.add(arm, hand, (s * 21, 0, 0), None, self.box((16, 5, 12), lambda p: cloak(p, 0.58), (s * 7, 0, -2), 33, feathers=(5.4, 4.4, 0.15)), like="HandL" if s < 0 else None)
            for i, (of, x, z, _yaw, base, long_) in enumerate(FEATHERS):
                n = "Q%d%s" % (i + 1, side)
                self.add(arm if of == "Arm" else hand, n, (s * x, (-0.8, 0.5, -0.2, 0.8, -0.5, 0.2)[i], z), None, self.quill(base, 41 + i % 3), like="Q%dL" % (i + 1) if s < 0 else None)
                self.add(n, n + "F", (0, 0, -base + 5), B.QI, self.flame(12, long_, 1 + i % 3, 1.0), like="Q%dLF" % (i + 1) if s < 0 else "Q4LF" if i > 3 else None)

    def quill(self, long_, seed):
        """The block of a feather: a pale shaft, vanes that fall off to its edges in notches."""
        return self.box((11, 3, long_), lambda p: 0.46 + 0.20 * p[..., 2] / long_ - 0.030 * np.abs(p[..., 0]) + 0.22 * (np.abs(p[..., 0]) < 1) - 0.07 * (np.floor((p[..., 2] + 40 + np.abs(p[..., 0])) / 3) % 2),
                        (0, 0, -long_ / 2 + 2), seed, rough=0.03)

    def finish(self):
        """The model, its texture, how far each strip of drawings steps. A node that shows another's texture is packed with it."""
        shapes = {n: x.shape for n, x in self.nodes.items()}
        own = {}
        for n, of in self.like.items():
            assert shapes[n].size == shapes[of].size and shapes[n].frames == shapes[of].frames, (n, of)
            own[n], shapes[n].faces = shapes[n].faces, []
        atlas, w, h = B.pack_atlas([self.root], width=256)
        assert h <= 256, "its texture is %d px tall" % h
        for n, of in self.like.items():
            s, t = shapes[n], shapes[of]
            s.faces, s.mirror = own[n], n.rstrip("F").endswith("R")
            s.layout = dict(t.layout)
            if s.mirror:                        # its left side shows the other's right one
                s.layout.update({a: t.layout[b] for a, b in (("left", "right"), ("right", "left")) if b in t.layout})
        stride = {n: s.frame_stride() for n, s in shapes.items() if s is not None and s.kind != "none" and s.frames > 1}
        return B.to_json([self.root]), atlas, stride, B.count_nodes([self.root])

    def pose(self, held):
        """What B.flatten takes: how far each joint is from its rest."""
        out = {n: ((0, 0, 0), q_mul(conj(self.rest[n]), q)) for n, q in held.joints().items()}
        out["Bird"] = (held.at, out["Bird"][1])
        return out


# ------------------------------------------------------------------------------------------------ how it moves
FLY, ON, LOOP, OFF = 27, 60, 144, 36             # frames, sixty a second


def ease(a, b, f):
    k = min(1.0, max(0.0, (f - a) / float(b - a)))
    return k * k * (3 - 2 * k)


def through(keys, f):
    """A way of holding itself between the ones it is seen in: a smooth line through all of them."""
    t = [k for k, _h in keys]
    v = [h.numbers() for _k, h in keys]
    i = min(max(0, int(np.searchsorted(t, f, "right")) - 1), len(t) - 2)
    slope = lambda j: np.zeros_like(v[0]) if j in (0, len(t) - 1) else (v[j + 1] - v[j - 1]) / (t[j + 1] - t[j - 1])
    d = t[i + 1] - t[i]
    k = (f - t[i]) / d
    a, b, c, e = 2 * k ** 3 - 3 * k * k + 1, k ** 3 - 2 * k * k + k, -2 * k ** 3 + 3 * k * k, k ** 3 - k * k
    return Held.of(a * v[i] + b * d * slope(i) + c * v[i + 1] + e * d * slope(i + 1))


def tongues():
    """Every tongue of fire: its node, and how far out on its wing it is (0 for those of the tail and the head)."""
    return [("Q%d%sF" % (i, side), i) for side in "LR" for i in range(1, 7)] + [("Tail%dF" % k, 0) for k in (1, 2, 3)] + [("Crest1", 0), ("Crest2", 0)]


def fly(f):
    """One beat: down in the first four tenths of it, up more slowly with the hand half shut; the tips follow, the tail waves."""
    t = (f % FLY) / FLY
    a = math.pi * (t / 0.42 if t < 0.42 else 1 + (t - 0.42) / 0.58)
    up = max(0.0, -math.sin(a))
    held = Held(6 + 4 * math.sin(a - 0.4), (3, 0, 0), (9 + 36 * math.cos(a), -8 - 8 * math.sin(a), -8 * math.sin(a)), (4 + 20 * math.cos(a - 0.85), 12 + 26 * up), 1.0, (-5 + 6 * math.sin(a - 1.1), 6 * math.cos(a)),
                1 - 0.25 * up, (0, -HIGH - 3.4 * math.cos(a - 0.35), 0))
    bits = {}
    for n, i in tongues():
        if i:
            bits[n] = q_axis("x", 19 * math.sin(a - 0.30 - 0.13 * i))
        elif n[0] == "T":
            k = int(n[4])
            bits[n] = q_mul(q_axis("y", 11 * math.sin(a - 1.2 - 1.1 * k)), q_axis("x", 12 * math.sin(a - 1.9 - 0.5 * k)))
        else:
            bits[n] = q_axis("x", 9 * math.sin(2 * a - int(n[5])))
    return held, bits, {}


def comes(f):
    """Out of its flight (its wings down, as Fly has them at that moment: EvolvedTest's times), its back to where it will look and
    before the place it takes (SITS: where the flight ends); up over it, its face to the eye with its wings as wide as they go; down on
    its feet; and they fold."""
    keys = [(0, Held(8, (4, 0, 0), (-25, -9, 1), (-4, 12), 1.0, (-2, 0), 1.0, (0, SITS[1] * PX - HIGH, SITS[0] * PX), (6, 178, 0))),
            (5, Held(20, (6, 0, 0), (14, -10, 0), (-6, 14), 0.8, (4, 6), 1.0, (3, -14, 26), (12, 164, 4))),
            (10, Held(38, (8, 0, 0), (42, -8, 20), (12, 12), 0.4, (14, 14), 1.05, (7, 8, 21), (8, 136, 8))),
            (16, Held(56, (4, 0, 0), (30, -10, 60), (14, 8), 0.0, (26, 26), 1.15, (9, 24, 11), (0, 102, 2))),
            (22, Held(68, (0, 0, 0), (22, -10, 84), (4, 2), -0.35, (34, 40), 1.25, (7, 26, 4), (0, 84, 0))),
            (28, Held(66, (0, 0, 0), (12, -8, 78), (6, 4), -0.40, (30, 34), 1.2, (3, 17, 0), (0, 62, -3))),
            (35, Held(58, (0, 0, 0), (50, 2, 30), (18, 14), -0.25, (18, 16), 1.05, (0, 4, -1), (0, 18, 0))),
            (40, Held(46, (-4, 0, 0), (64, 8, 6), (12, 18), 0.10, (16, 8), 1.0, (0, -3.5, 0), (0, 0, 0))),
            (47, Held(53, (6, 0, 0), (56, 19, 0), (0, 24), 0.0, (13, 4), 0.9, (0, 0.8, 0), (0, 0, 0))),
            (54, Held(49, (2, 0, 0), (51, 25, 0), (6, 30), 0.0, (19, 0), 0.78)), (60, SIT)]
    held = through(keys, f)
    before, after = through(keys, max(0, f - 1.5)), through(keys, min(ON, f + 1.5))
    beat = float(after.arm[0] - before.arm[0]) / 3.0                             # how fast the wings go up: their tips are late
    last = ease(44, ON, f)
    bits = {}
    for n, i in tongues():
        bits[n] = licks(n, i, f - ON, last, (1 - last) * float(np.clip(-3.4 * beat, -22, 22)) * (0.6 + 0.08 * i if i else 0.5))
    return held, bits, {}


def licks(n, i, f, much=1.0, more=0.0):
    """How a tongue leans from where it streams, while the bird sits: three slow licks to a loop, each at its own time."""
    lean = lambda g: 5.5 * math.sin(TAU * 3 * g / LOOP + 0.9 * i + (1.7 if "R" in n else 0) + 0.6 * len(n))
    return q_mul(q_axis("y", 0.5 * much * lean(f + 20)), q_axis("x", much * lean(f) + more))


def sits(f):
    """It breathes, turns its head to the eye once and back, ruffles."""
    f = f % LOOP
    breath, slow = math.sin(TAU * 2 * f / LOOP), math.sin(TAU * f / LOOP)
    look = ease(24, 33, f) - ease(74, 84, f)
    tilt = ease(44, 50, f) - ease(60, 66, f)
    env = ease(96, 102, f) * (1 - ease(112, 124, f))
    shake = env * math.sin(TAU * (f - 96) / 7.0)
    held = SIT.but(at=(0, 0.6 * breath, 0), head=(2 + 13 * look - 8 * env + 1.2 * breath, 57 * look, 15 * tilt * look), arm=(50 + 3 * slow + 1.5 * breath + 9 * env + 6 * shake, 26 - 6 * env, 0),
                   hand=(4 + 4 * (math.sin(TAU * f / LOOP - 0.8) + math.sin(0.8)) + 7 * shake, 30 - 10 * env), tail=(17 + 1.5 * breath - 4 * env, 3 * slow + 12 * env), fan=0.75 + 0.05 * slow + 0.28 * env, face=(0, 0, 3.5 * shake))
    bits = {n: licks(n, i, f, 1.0, 6 * shake) for n, i in tongues()}
    big = 1 + 0.03 * breath
    return held, bits, {"Breast": (big, big, 1.0), "Body": (1 + 0.012 * breath, 1 + 0.012 * breath, 1.0)}


def goes(f):
    """It flares up, wings high, every tongue half as long again; then what it is made of comes apart from the tips inward and goes up
    as sparks. When each piece is gone: ENDS."""
    held = through([(0, SIT), (7, Held(58, (12, 0, 0), (60, 4, 0), (12, 8), 0, (20, 16), 1.25, (0, 3, 0))), (14, Held(62, (16, 0, 0), (74, 0, 0), (16, 4), 0, (22, 24), 1.4, (0, 9, 0))), (OFF, Held(66, (18, 0, 0), (82, -4, 0), (20, 0), 0, (24, 30), 1.5, (0, 30, 0)))], f)
    return held, {n: licks(n, i, f, 1 - ease(0, 8, f), 10 * ease(2, 12, f)) for n, i in tongues()}, {}


def ends(name):
    """The frames in which a piece of it shrinks to nothing as it goes: the tips of the wings and the tail first, its breast last."""
    if name.endswith("F") or name.startswith("Crest"):
        i = int(name[1]) if name[0] == "Q" else 4
        return 13 - i, 25 - i
    if name[0] == "Q":
        return 17 - int(name[1]), 28 - int(name[1])
    if name.startswith("Tail"):
        return 12, 23
    if name.startswith(("Hand", "Arm")):
        return (15, 27) if name[0] == "H" else (18, 30)
    if name.startswith(("Claw", "Beak", "Hook", "Eye", "Brow", "Leg")):
        return 10, 21
    return (20, 34) if name == "Breast" else (16, 30)


def fewer(track, near):
    """The keys a track needs: those without which a straight way between its neighbours would be off by more than `near`."""
    keep = {0, len(track) - 1}

    def split(a, b):
        worst, at = near, None
        for i in range(a + 1, b):
            k = (track[i][0] - track[a][0]) / float(track[b][0] - track[a][0])
            x, y, v = track[a][1], track[b][1], track[i][1]
            if len(v) == 4:
                q = B.q_slerp(x, y, k)
                off = math.degrees(2 * math.acos(min(1.0, abs(sum(m * n for m, n in zip(q, v))))))
            else:
                off = max(abs(m + (n - m) * k - c) for m, n, c in zip(x, y, v))
            if off > worst:
                worst, at = off, i
        if at is not None:
            keep.add(at)
            split(a, at)
            split(at, b)
    split(0, len(track) - 1)
    return [track[i] for i in sorted(keep)]


def clip(bird, name, stride):
    """One of its four clips. A turn is written as the change from rest the game wants (blocky.AbsAnim)."""
    length, how, loops, every, beat = {"Fly": (FLY, fly, True, 1, 4), "On": (ON, comes, False, 1, 12), "Loop": (LOOP, sits, True, 1, 24), "Off": (OFF, goes, False, 1, 8)}[name]
    a = B.AbsAnim(length, [bird.root], hold_last=not loops)
    tracks = {}
    note = lambda n, kind, f, v: tracks.setdefault((n, kind), []).append((f, tuple(float(x) for x in v)))
    for f in range(0, length + 1, every):
        held, bits, big = how(f)
        for n, q in held.joints().items():
            note(n, "rot", f, q)
        note("Bird", "pos", f, held.at)
        for n, q in bits.items():
            note(n, "rot", f, q_mul(bird.nodes[n].rot, q))
        for n, v in big.items():
            note(n, "big", f, v)
        if name == "Off":
            for n, x in bird.nodes.items():
                if x.shape is None or x.shape.kind == "none":
                    continue
                s, e = ends(n)
                k, flare = min(1.0, max(0.0, (f - s) / float(e - s))), ease(0, 7, f)
                left = max(0.02, 1 - k ** 1.3)
                fire = n.endswith("F") or n.startswith("Crest")
                note(n, "big", f, (left * (1 + 0.15 * flare), left * (1 + 0.15 * flare), left * (1 + (0.5 if fire else 0.15) * flare)))
                if fire or n[0] == "Q":                                              # off along its own way, and up
                    away = B.q_to_mat(x.rot)[:3, :3] @ np.array((0, 0, -1.0))
                    d = (7.5 * flare if fire else 0) + 30 * k ** 1.5
                    note(n, "pos", f, tuple(away * d + np.array((0, 9 * k * k, 0))))
    for (n, kind), track in tracks.items():
        still = all(max(abs(x - y) for x, y in zip(v, track[0][1])) < 1e-6 for _f, v in track)
        rest = {"rot": bird.nodes[n].rot, "pos": (0, 0, 0), "big": (1, 1, 1)}[kind]
        if still and max(abs(x - y) for x, y in zip(track[0][1], rest)) < 1e-6:
            continue                                                                # it never leaves its rest
        write = {"rot": a.rot, "pos": a.pos, "big": a.stretch}[kind]
        fine = n in ("Bird", "Body", "Head", "ArmL", "ArmR", "HandL", "HandR")
        for f, v in [track[0], track[-1]] if still else fewer(track, {"rot": 1.0 if fine else 2.4, "pos": 0.25 if fine else 0.9, "big": 0.012 if loops else 0.04}[kind]):
            write(n, f, v, smooth=False)
    # the fire: each tongue at another of its drawings, one after the other for as long as the clip plays
    for i, (n, _out) in enumerate(tongues()):
        for k in range(beat + (0 if loops else 1)):
            a.uv(n, int(round(k * length / float(beat))), 0, (FRAMES // 2 - (k + i) % FRAMES) * stride[n])
        if loops:
            a.uv(n, length, 0, (FRAMES // 2 - i % FRAMES) * stride[n])
    if name == "Off":
        for n, x in bird.nodes.items():
            if x.shape is not None and x.shape.kind != "none":
                a.visible(n, 0, True)
                a.visible(n, ends(n)[1], False)
    j = a.to_json()
    for tr in j["nodeAnimations"].values():                                          # small files: a hundredth of a texel is nothing
        for ch, places_ in (("position", 2), ("shapeStretch", 3), ("orientation", 4)):
            for key in tr[ch]:
                key["delta"] = {k: round(v, places_) for k, v in key["delta"].items()}
    return j


# ------------------------------------------------------------------------------------------------ the pack's files
def ember():
    """A crumb of fire, white (its colour is the spawner's): a square with its corners off and a paler rim."""
    y, x = np.mgrid[0:32, 0:32]
    far = np.maximum(np.abs(x // 4 - 3.5), np.abs(y // 4 - 3.5)) + 0.5 * np.minimum(np.abs(x // 4 - 3.5), np.abs(y // 4 - 3.5))
    a = np.select([far < 3.0, far < 4.2], [255, 96], 0)
    return Image.fromarray(np.dstack([np.full((32, 32, 3), 255), a]).astype(np.uint8), "RGBA")


def embers():
    """What falls off it: crumbs that stay where they were let go (the trail keys), sink and go dark. The system has no end of its own: it
    lives on the model, and ends with it."""
    import way_fx as F
    F_ = F.frame
    s = F.spawner("Rpg_Ember", F_([(0.07, 0.14)], 1.0, "#ffb640"), {0: F_([0.7], 0.0, "#fff2b8"), 8: F_([1.0], 1.0, "#ffd060"), 45: F_([0.85], 1.0, "#ff7a20"), 80: F_([0.6], 0.9, "#c8300c"), 100: F_([0.3], 0.0, "#7a1206")},
                  (0.5, 1.0), rate=16, speed=(0.1, 0.55), pitch=(-60, 40), emit={"X": (0, 0.14), "Y": (0, 0.08), "Z": (0, 0.14)}, mode="BlendLinear", soft=False, lift=-1.5)
    del s["LifeSpan"]
    s["TrailSpawnerPositionMultiplier"] = s["TrailSpawnerRotationMultiplier"] = 1.0
    y = dict(F.system([(EMBERS, 0.0, 0)], 0.0, 2.0), CullDistance=60, IsImportant=False)
    return s, y


def export():
    """Its model, its texture, its clips, the asset that names them with its lamp and its embers, and the embers themselves."""
    bird = Bird()
    model, atlas, stride, n = bird.finish()
    pid = "Rpg_" + NAME
    P.write_model(NAME, pid, model, atlas, {k: clip(bird, k, stride) for k in ("Fly", "On", "Loop", "Off")}, NAME, {"Min": {"X": -1.2, "Y": -0.6, "Z": -1.2}, "Max": {"X": 1.2, "Y": 1.2, "Z": 1.2}}, loops=("Fly", "Loop"))
    path = os.path.join(P.REPO, "assets", "Server", "Models", pid + ".json")
    asset = json.load(open(path))
    asset["Light"] = LAMP
    asset["Particles"] = [{"SystemId": EMBERS, "TargetNodeName": k} for k in FALLS]
    assert all(k in bird.nodes for k in FALLS)
    where = os.path.join(P.REPO, "assets", "Server", "Particles", "FragmentRPG", "Forms")            # (the folder above holds the flipbooks of the hits)
    os.makedirs(where, exist_ok=True)
    spawner, system = embers()
    for at, what in ((path, asset), (os.path.join(where, EMBERS + ".particlespawner"), spawner), (os.path.join(where, EMBERS + ".particlesystem"), system)):
        with open(at, "w") as f:
            json.dump(what, f, indent=2)
            f.write("\n")
    ember().save(os.path.join(P.REPO, "assets", "Common", "Particles", "FragmentRPG", "Rpg_Ember.png"))
    print("%-15s %s, %d nodes, texture %s, embers from %s" % ("fire hawk", pid, n, atlas.shape[1::-1], ", ".join(FALLS)))


# ------------------------------------------------------------------------------------------------ the look, before the game
# the grounds a fight stands on, by the colours of a day: the block, a darker and a paler texel in it
GROUNDS = {"meadow": ((104, 160, 44), (84, 138, 36), (132, 186, 58)), "earth": ((146, 100, 52), (126, 84, 44), (164, 118, 66)), "sand": ((222, 196, 138), (208, 180, 122), (236, 214, 160)),
           "snow": ((232, 240, 250), (214, 226, 242), (248, 251, 255))}


def floor(kind, wide=8):
    """A floor of blocks of one ground, thirty-two texels to a block."""
    base, dark, pale = (np.array(c, float) for c in GROUNDS[kind])

    def paint(face, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        c = np.broadcast_to(base, (h, w, 3)).copy()
        n, big = D._hash(j // 3, i // 2, 5), D._hash(j // 32, i // 32, 9)
        c[n < 0.16], c[n > 0.86] = dark, pale
        c *= (0.955 + 0.09 * big)[..., None]
        return np.dstack([np.clip(c, 0, 255), np.full((h, w), 255.0)]).astype(np.uint8)
    g = Node("Ground", shape=Shape("box", (wide * 32, 2, wide * 32), offset=(0, -2, 0), stretch=(2, 1, 2), painter=paint, faces=["top"]))
    atlas, _w, _h = B.pack_atlas([g], width=wide * 32 + 32)
    return B.to_json([g]), atlas


def brown():
    """The bird that was there, as a plain shape of ours: as large as the game's and as brown, for its silhouette beside ours."""
    c = {"b": (116, 80, 46), "d": (84, 56, 34), "p": (228, 220, 200)}
    root = Node("Brown")
    plain = lambda k: lambda face, w, h, frame=None: np.dstack([np.full((h, w, 3), np.array(c[k]) * (1.0 if face == "top" else 0.8)), np.full((h, w), 255)]).astype(np.uint8)
    for n, (size, at, k) in enumerate((((13, 12, 30), (0, 0, 0), "b"), ((10, 10, 12), (0, 5, 18), "b"), ((5, 5, 6), (0, 3, 26), "d"), ((14, 3, 16), (0, 0, -20), "d"), ((26, 3, 20), (18, 4, 0), "b"), ((26, 3, 20), (-18, 4, 0), "b"),
                                         ((8, 3, 22), (34, 5, -2), "p"), ((8, 3, 22), (-34, 5, -2), "p"))):
        root.add(Node("B%d" % n, pivot=at, shape=Shape("box", size, painter=plain(k))))
    atlas, _w, _h = B.pack_atlas([root], width=128)
    return B.to_json([root]), atlas


def put(faces, at=(0, 0, 0), yaw=0.0, size=1.0):
    """Faces of a model where the stage would have it: at in blocks, x toward the enemies, y up, z toward the eye."""
    r = B.q_to_mat(q_axis("y", yaw))[:3, :3]
    for f in faces:
        f["verts"], f["normal"] = np.asarray(f["verts"], float) @ r.T * size + np.array(at, float) * PX, r @ np.asarray(f["normal"], float)
    return faces


def seen(faces, textures, look=(0, 0, 0), size=(320, 300), block=90.0, eye=P.EYE, ssaa=3):
    """As the fight's eye sees it, a block so many pixels wide."""
    e, at = np.array(eye, float) * PX + np.array(look, float) * PX, np.array(look, float) * PX
    fov = 2 * math.degrees(math.atan(size[1] / block * PX / 2 / float(np.linalg.norm(e - at))))
    return B.render(faces, textures, tuple(e), tuple(at), size=size, fov=fov, ssaa=ssaa, flat_light=0.97, bloom=0.22).convert("RGB")


UP, DOWN = Held(6, (0, 0, 0), (38, -6, 0), (14, 12), 1, (-6, 0), 1, (0, -HIGH, 0)), Held(4, (0, 0, 0), (-24, -8, 0), (-16, 16), 1, (-6, 0), 1, (0, -HIGH, 0))


def grounds(path):
    """Flying and sitting on each ground, a block ninety pixels wide and then forty-six; the brown one beside."""
    bird = Bird()
    model, atlas, _stride, _n = bird.finish()
    old, old_atlas = brown()
    cell = (330, 300)
    board = Image.new("RGB", (4 * cell[0], 3 * cell[1] + 160), (16, 18, 24))
    for g, kind in enumerate(GROUNDS):
        lawn, l_atlas = floor(kind)
        for row, block in ((0, 90.0), (3, 46.0)):
            for k, held in enumerate((UP, DOWN, None)):
                faces = put(B.flatten(lawn, texture_id=1), (0, -1.1 if held else 0, 0))
                faces += put(B.flatten(model, pose=bird.pose(held or SIT)), (0.25 if held else 0, 0, 0), 90 if held else -90)
                if k < 2:
                    faces += put(B.flatten(old, texture_id=2), (-1.35, 0.1, 0.55), 90)
                small = (110, 150)
                im = seen(faces, [atlas, l_atlas, old_atlas], (-0.3 if held else 0, 0 if held else 0.45, 0), cell if row == 0 else small, block)
                board.paste(im, (g * cell[0], k * cell[1]) if row == 0 else (g * cell[0] + k * small[0], 3 * cell[1] + 5))
        P.label(board, (g * cell[0] + 6, 5), kind)
    board.save(path)
    print(path, board.size)


SHOWN = [("Fly", (0, 5, 9, 13, 18, 23)), ("On", (4, 14, 26, 44)), ("Loop", (0, 52, 104)), ("Off", (4, 13, 22))]


def poses(path, cell=(300, 270), block=112.0):
    """Each clip in its moments, as the fight's eye sees it."""
    bird = Bird()
    model, atlas, stride, n = bird.finish()
    lawn, l_atlas = floor("meadow")
    board = Image.new("RGB", (cell[0] * 6, cell[1] * 3), (16, 18, 24))
    at = [(i, 0) for i in range(6)] + [(i, 1) for i in range(4)] + [(4 + i, 1) for i in range(2)] + [(0, 2)] + [(1 + i, 2) for i in range(3)]
    k = 0
    for name, frames in SHOWN:
        c = clip(bird, name, stride)
        print("%-4s %3d frames, %d nodes move, %d keys, %d KB" % (name, c["duration"], len(c["nodeAnimations"]), sum(len(v) for t in c["nodeAnimations"].values() for v in t.values()), len(json.dumps(c)) // 1024))
        for f in frames:
            flies = name == "Fly"
            faces = put(B.flatten(lawn, texture_id=1), (0, -1.1 if flies else -0.5, 0)) + put(B.flatten(model, pose=B.sample_anim(c, f)), yaw=90 if flies else -90)
            x, y = at[k][0] * cell[0], at[k][1] * cell[1]
            board.paste(seen(faces, [atlas, l_atlas], (0, 0.05 if flies else 0.5, 0), cell, block), (x, y))
            P.label(board, (x + 6, y + 5), "%s %.2f s" % (name, f / 60.0))
            k += 1
    board.save(path)
    print(path, board.size, n, "nodes, texture", atlas.shape[1::-1])


def gif(path, cell=(280, 262), steps=48, block=96.0):
    """It flies, and beside that it sits on a body: 2.4 seconds that go round."""
    import forms_sheet
    bird = Bird()
    model, atlas, stride, _n = bird.finish()
    fly_, sit = clip(bird, "Fly", stride), clip(bird, "Loop", stride)
    lawn, l_atlas = floor("meadow", 12)
    tall = 2.31                                                                       # a Trork Warrior's box, and where it is sat on
    on = json.load(open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "forms.json")))["perches"]["Trork Warrior"]
    who, w_atlas, (low, high) = forms_sheet.figure("Trork Warrior", True, (0.84, 0.21, 0.85, tall))
    frames = []
    for i in range(steps):
        t = i / steps
        faces = put(B.flatten(lawn, texture_id=1), (-(5 * 2 * t) % 1 - 0.5, -1.5, 0)) + put(B.flatten(model, pose=B.sample_anim(fly_, (5 * t % 1) * FLY)), yaw=90)
        a = seen(faces, [atlas, l_atlas], (0, 0.05, 0), cell, block, ssaa=3)
        body = put([dict(f, verts=np.asarray(f["verts"]) - (0, low, 0)) for f in B.flatten(who, texture_id=2)], (0.3, 0, 0), -90, tall * PX / (high - low))
        bird_ = put(B.flatten(model, pose=B.sample_anim(sit, t * LOOP)), (0.3 - on[0] * tall, on[2] * tall, on[1] * tall), -90)
        b = seen(put(B.flatten(lawn, texture_id=1), (0, 0, 0)) + body + bird_, [atlas, l_atlas, w_atlas], (0.2, 1.95, 0.2), cell, block, ssaa=3)
        im = Image.new("RGB", (2 * cell[0], cell[1]))
        im.paste(a, (0, 0))
        im.paste(b, (cell[0], 0))
        frames.append(im)
    row = Image.new("RGB", (frames[0].width, frames[0].height * 6))
    for k in range(6):
        row.paste(frames[k * steps // 6], (0, k * frames[0].height))
    pal = row.quantize(160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    small = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    small[0].save(path, save_all=True, append_images=small[1:], duration=2400 // steps, loop=0, optimize=False, disposal=1)
    print(path, frames[0].size, len(frames), "frames,", os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    os.makedirs(P.OUT, exist_ok=True)
    what, out = (sys.argv[1:] + [None, None])[:2]
    if what == "grounds":
        grounds(out or P.OUT + "hawk_grounds.png")
    elif what == "gif":
        gif(out or P.OUT + "hawk.gif")
    elif what == "export":
        export()
    else:
        poses(what or P.OUT + "hawk_poses.png")
