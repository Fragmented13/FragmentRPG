"""The creatures of the road as portraits (Dec 23, 2026): who stands for an enemy or a beast on the turn rail and on a plate, in
place of the game's own small picture of its whole body, which showed as a blur there. Each is a head of our own with as much
neck and shoulder as helps, built from boxes and painted here by the craft of the band's ten (faces5.py: blocky.py, sculpt.py,
mat3.py), three quarters on and looking the same way as theirs, on a ground of its own: deep, cool and quiet for a creature,
richer for a mini boss and for a boss.

They are drawn after words, what each creature is (the table CREATURES below has them), never after the game's pieces: no texel
and no box here is Hytale's. What each must have is one clear shape, two eyes that are the brightest thing in it, and a
silhouette and a hue that no other has, for the rail shows them 48 px wide and a shown move 34.

python3 creatures5.py [name ...]        a sheet: each large, at the sizes the screen shows it, and in the round of a pennant
python3 creatures5.py beside [name ...] the same faces small, beside the band's (out/p3/creatures_beside.png)
python3 creatures5.py views <name>      one from three sides, with its texture

kit3.py takes face(name) for Face_<Name> (128), small(name) for FaceS_<Name> (48) and FaceR_<Name> (34, round).
"""
import hashlib
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import blocky as B
import faces5 as F
import mat3 as M3
import sculpt as S
from blocky import Node, q_axis, q_mul
from bust3 import cell_rand, folds, locks, mottle, ragged, shade_of, shot

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = F.OUT
CACHE = F.CACHE
N = F.N
ramp = F.ramp

P = dict(F.P, **S.pal(**{
    # fur, hide and rot, from a cool shadow to the light
    **ramp("coal", "04050a", "0a0c16", "161a2a", "293046", "4b546e", "98a4c0"),
    **ramp("rot", "0c1c12", "1f3a20", "3a602c", "5e873a", "88ae4c", "bcd878"),
    **ramp("pale", "26323f", "4f6671", "88a19f", "becfc0", "e6efd9", "fdfff1"),
    **ramp("weed", "0c2630", "1c4650", "34706f", "5a9f92", "90ccb6", "cdf0da"),
    # bone, cloth and what a wound shows
    **ramp("bone", "34262e", "6a544e", "a48c76", "d4c3a0", "f2e7c9", "fffcee"),
    **ramp("hood", "040a0c", "08181a", "102b26", "1d4234", "325c42", "648a5c"),
    **ramp("mauve", "120a14", "261824", "432c3a", "664452", "8c626c", "b48c90"),
    **ramp("rag", "150d12", "2c1c1c", "4a3228", "6e4c38", "94704e", "bc9870"),
    **ramp("gum", "140308", "3c0912", "7c1a2a", "b84046", "e8837a", "ffc6b4"),
    # the Trorks: a blue one, one bluer still, and their chief like an ember; iron, feathers
    **ramp("azure", "081430", "102e58", "1c5290", "2f80bc", "62b2da", "b4e4f4"),
    **ramp("lapis", "0a0b34", "181e68", "2a3a9e", "4664cc", "7c9cec", "c4d8ff"),
    **ramp("ember", "300a14", "68201a", "a84420", "dc7630", "f8a858", "ffdca0"),
    **ramp("mane", "1a0310", "400716", "74101e", "ac1e26", "dc402c", "fb7e44"),
    **ramp("iron", "080a12", "161b28", "2c3543", "4a5665", "74828e", "bccad0"),
    **ramp("quill", "20040e", "560a1a", "96161e", "d42e26", "f6603a", "ffb080"),
    # the brute: hide gone yellow, and what swells out of it; the beasts of the wood
    **ramp("sick", "14160e", "2e321a", "535826", "7e8434", "acb04e", "dcdc88"),
    **ramp("swell", "200a20", "4a1834", "7e2e4c", "b4545c", "e08c7c", "ffcab0"),
    **ramp("corpse", "16141e", "2c2a3c", "4c4a5c", "74727e", "a2a0a2", "d2d0c8"),
    **ramp("bear", "14080e", "2e1418", "50261e", "784028", "a4683a", "d49c62"),
    **ramp("grizzle", "2e1a1c", "57372e", "85604a", "b48c68", "dcbc92", "f8e6c4"),
    **ramp("tawny", "180c18", "341d22", "5a3626", "865430", "b48046", "e4b874"),
    **ramp("disc", "4a3430", "80603e", "b89062", "e0c08c", "f8e4b8", "fffbe6"),
    # the second land: goblin hides from olive to ochre, the lining of an ear, boards, brass, soot
    **ramp("olive", "12180c", "28341a", "485a24", "728432", "a2b048", "d4da88"),
    **ramp("ochre", "2a140c", "583410", "8c5c1a", "bc8a2a", "e0b850", "fae498"),
    **ramp("ashen", "101814", "24342a", "425446", "68785e", "96a484", "ccd4b0"),
    **ramp("teal", "0a1e20", "18403c", "2e6656", "58906c", "8ebc88", "c8e4b4"),
    **ramp("fresh", "122c12", "26561e", "44862e", "72b442", "aad86a", "defaa6"),
    **ramp("lobe", "240a1e", "4a1836", "7c2c52", "ac4c6c", "d47e90", "f2b8b8"),
    **ramp("board", "160e10", "30201a", "523824", "785632", "a07c4a", "c8a870"),
    **ramp("brass", "2c1408", "5c3410", "946018", "ca9430", "eec864", "fff0b4"),
    **ramp("soot", "06060a", "111218", "20222a", "343842", "525862", "868e96"),
    **ramp("tuft", "1c3a40", "3c666a", "6a9a98", "a0c8c0", "d2ece2", "fafffc"),
    # eyes, from the rim to the core
    **ramp("hex", "1e5a14", "58c820", "b4ff5c", "f8ffd8"),
    **ramp("lamp", "8a3a06", "f4a21a", "ffe25a", "fffbd0"),
    **ramp("coalfire", "8a1404", "f4500c", "ffa62a", "fff0b0"),
    **ramp("amber", "7a2404", "ee8210", "ffc832", "fff4b0"),
    **ramp("cold", "0b4a8c", "1a9cec", "82e4ff", "f2ffff"),
    **ramp("sea", "0a5a66", "18b8c4", "86f4ec", "f4fffc"),
    **dict(void="05040a", socket="0b1410", hollow="120c12", noseblack="0a0a12", noselight="8fa2c4"),
}))
K6 = F.K6
K4 = lambda name: tuple("%s%d" % (name, i) for i in range(4))


# ------------------------------------------------------------------------------------------------ what is painted on a side
class Pen:
    """A side of a box to paint on, by rows and columns of its texels, in the light the side already has."""

    def __init__(self, ctx, rgb):
        self.h, self.w, self.cx = ctx.h, ctx.w, ctx.w // 2
        self.s, self.out = shade_of(ctx), rgb.copy()

    def put(self, i0, i1, j0, j1, key, amt=1.0, k=1.0, lit=True):
        i0, i1, j0, j1 = max(0, i0), min(self.h, i1), max(0, j0), min(self.w, j1)
        if i0 >= i1 or j0 >= j1:
            return
        a = P[key] * k * (self.s[i0:i1, j0:j1] if lit else 1.0)
        self.out[i0:i1, j0:j1] = self.out[i0:i1, j0:j1] * (1 - amt) + a * amt

    def rows(self, i0, j0, art, keys, amt=1.0, lit=True, flip=False):
        """A small drawing: a letter to a texel, '.' leaves what is there."""
        for i, row in enumerate(art):
            for j, ch in enumerate(row[::-1] if flip else row):
                if ch != ".":
                    self.put(i0 + i, i0 + i + 1, j0 + j, j0 + j + 1, keys[ch], amt, 1.0, lit)

    def shade(self, mask, k):
        self.out[mask] = self.out[mask] * k


def drawn(rows, keys, side=None):
    """A box's front as a small drawing (a letter to a texel, '.' is nothing); its other sides in `side`, or not there."""
    def mat(ctx):
        rgb, alpha = np.zeros((ctx.h, ctx.w, 3), np.float32), np.zeros((ctx.h, ctx.w), np.float32)
        if ctx.face == "front":
            for i in range(ctx.h):
                for j in range(ctx.w):
                    ch = rows[i * len(rows) // ctx.h][j * len(rows[0]) // ctx.w]
                    if ch != ".":
                        rgb[i, j], alpha[i, j] = P[keys[ch]], 1
        elif side:
            rgb[:], alpha[:] = P[side], 1
        return rgb, alpha
    mat.lit = True
    return mat


def pelt(wide=3.4, long_=8.0, depth=0.10, seed=0):
    """A short coat, or feathers: tufts that lie over one another like shingles, each of its own value, pointed at its foot, dark
    where the next begins."""
    def f(ctx, v):
        q = ctx.mass.local(ctx.P)
        u = (q[..., 0] + q[..., 2] * 0.74) / wide + 200.0
        k = np.floor(u)
        t = q[..., 1] / long_ + cell_rand(k, seed) + 40.0
        r = np.floor(t)
        across, up = np.abs(u - k - 0.5) * 2, t - r                         # 0 on the tuft's middle; 0 at its foot
        v = v + (cell_rand(k * 31 + r * 17, seed + 5) - 0.5) * 2 * depth
        v = np.where(up < 0.30 * across, v - depth * 1.7, v)
        return np.where((up > 0.30) & (up < 0.62) & (across < 0.6), v + depth * 0.5, v)
    return f


def bevel(hi, lo=None, amt=0.45, dim=0.35):
    """The edges of a side that look toward the light are paler, those that look away darker: what a painter of blocks does by
    hand so that one piece stands off another."""
    def dec(ctx, rgb):
        if ctx.w < 3 or ctx.h < 3:
            return rgb
        q, s, out = ctx.P, shade_of(ctx), rgb.copy()
        mid = q.mean(axis=(0, 1))
        for edge, at in (((0, slice(None)), q[0].mean(axis=0)), ((-1, slice(None)), q[-1].mean(axis=0)), ((slice(None), 0), q[:, 0].mean(axis=0)),
                         ((slice(None), -1), q[:, -1].mean(axis=0))):
            d = at - mid
            k = float(d @ ctx.sc.L) / (float(np.linalg.norm(d)) + 1e-6)
            if k > 0.45:
                out[edge] = out[edge] * (1 - amt * k) + P[hi] * s[edge] * amt * k
            elif k < -0.45 and lo:
                out[edge] = out[edge] * (1 + dim * k) + P[lo] * s[edge] * dim * -k
        return out
    return dec


# ------------------------------------------------------------------------------------------------------------- the busts
class Beast(F.Bust):
    """The band's bust with nothing human about it: the same light, a body, and the parts a creature is made of."""

    def __init__(self, w):
        self.w = w
        self.sc = S.Sculpt(light=(-0.30, 0.72, 0.80), ambient=0.35, diffuse=0.37, noise_seed=7, noise_amp=0.0, spot=0.12, ao=0.44, ao_range=3.4)
        self.root = Node("Root")
        self.n = 0

    def mat(self, key, contrast=1.3, bias=0.0, values=(), dec=None, over=()):
        return M3.painted(P, K6(key), contrast=contrast, bias=bias, values=list(values), overlays=list(over), decorate=dec)

    def fur(self, key, bias=0.0, seed=3, wide=4.0, deep=0.13, contrast=1.5, dec=None):
        return self.mat(key, contrast, bias, [locks(wide, deep, seed, 0.9)], dec)

    def torso(self, chest, shoulders=None, wide=40, neck=None, high=18):
        self.chest = self.add(self.root, (0, 0, 0), (wide, high, 21), chest, offset=(0, high / 2, 0), p=3.2)
        for sx in (1, -1):
            self.add(self.chest, (sx * (wide / 2), high - 2, 0), (15, 12, 23), shoulders or chest, offset=(sx * 2, -4, 0), rot=q_axis("z", sx * -9), p=2.6)
        if neck:
            self.add(self.chest, (0, high, 0), (13, 8, 12), neck, offset=(0, 3, 0), p=3.0)

    def block(self, parent, at, size, material, cut=3, offset=(0, 0, 0), rot=B.QI, p=2.8, cast=True):
        """A piece whose edges are cut in a step: rounder than a box, and shaded as one."""
        self.n += 1
        n = self.sc.rounded(parent, "N%d" % self.n, at, size, bevel=cut, offset=offset, rot=rot, p=p, material=material)
        n.mass.cast_ao = cast
        for m in n.walk():
            m.shape.shading = "flat"
        return n

    def eye(self, parent, at, rows, keys, rot=B.QI, glow=True):
        """An eye as a small drawing that gives its own light, laid before the face."""
        return self.add(parent, at, (len(rows[0]), len(rows), 1), drawn(rows, keys), rot=rot, p=8.0, cast=False, glow=glow)

    def curve(self, parent, at, rot, parts, material, p=3.0, cast=True):
        """A tusk, a horn, an ear: pieces on end, each turned a little from the last. parts: (wide, deep, long, turn about z, about x)."""
        n, up = parent, at
        for i, (wide, deep, long_, tz, tx) in enumerate(parts):
            r = q_mul(q_axis("z", tz), q_axis("x", tx))
            n = self.add(n, up, (wide, long_, deep), material[i] if isinstance(material, (list, tuple)) else material, offset=(0, long_ / 2 - 0.5, 0),
                         rot=q_mul(rot, r) if i == 0 else r, p=p, cast=cast)
            up = (0, long_ - 1.0, 0)
        return n

    def spike(self, parent, at, turn, parts, material, lean=0.0, twist=0.0, cast=False, p=2.8):
        """A tuft of solid pieces, each thinner than the last. turn: 0 hangs, 90 to the right of the picture, 180 stands; lean: toward us;
        parts: (wide, deep, long) or (wide, deep, long, a further turn)."""
        rot = q_mul(q_axis("z", 180 + turn), q_axis("x", lean))
        if twist:
            rot = q_mul(rot, q_axis("y", twist))
        return self.curve(parent, at, rot, [(q[0], q[1], q[2], q[3] if len(q) > 3 else 0, 0) for q in parts], material, p=p, cast=cast)

    def tufts(self, parent, centre, reach, turns, size, material, lean=0.0, rag=5, seed=0, width=(2, 4), swing=0.0, p=2.8, cast=False):
        """Fur that stands out round a place: one tuft for each of turns (degrees: 0 hangs, 90 to the right of the picture, 180 stands)."""
        out = []
        for k, a in enumerate(turns):
            rx, ry = reach if isinstance(reach, (tuple, list)) else (reach, reach)
            t = math.radians(a)
            wide, long_, deep = size[k % len(size)] if isinstance(size, list) else size
            m = material(k) if callable(material) and not getattr(material, "lit", False) else material
            out.append(self.add(parent, (centre[0] + rx * math.sin(t), centre[1] - ry * math.cos(t), centre[2]), (wide, long_, deep),
                                ragged(m, depth=rag, seed=seed + 3 * k, width=width), offset=(0, -long_ / 2 + 2, 0),
                                rot=q_mul(q_axis("z", a + swing * (1 if k % 2 else -1)), q_axis("x", lean)), p=p, cast=cast))
        return out


def teeth_row(n, long_, seed=0, gap=0.0):
    """Teeth side by side, each cut to a point: what is left of a strip of ivory."""
    def m2(mat):
        def m(ctx):
            res = mat(ctx)
            alpha = np.zeros((ctx.h, ctx.w), np.float32)
            if ctx.face in ("top", "bottom"):
                return res[0], alpha
            wide = ctx.w / n if ctx.face in ("front", "back") else max(2.0, ctx.w / max(1, round(ctx.w / 3.0)))
            rng = np.random.default_rng(seed)
            for j in range(ctx.w):
                k = int(j / wide)
                u = abs((j + 0.5) / wide - k - 0.5) * 2
                cut = 0.5 + 0.5 * rng.random()
                deep = int(round(ctx.h * (1.0 - 0.75 * u) * (0.75 + 0.25 * cut)))
                alpha[:max(1, deep), j] = 1
            return res[0], alpha
        m.lit = True
        return m
    return m2


# ------------------------------------------------------------------------------------------------------------- one by one
def wolf(w):
    """The black wolf: amber eyes under a hard brow, the lips drawn off its teeth, a ruff that stands."""
    b = Beast(w)
    fur = lambda bias=0.0, seed=3, wide=3.4, deep=0.11, dec=(): b.mat("coal", 1.15, bias - 0.43, [locks(wide, deep, seed, 0.9)], [*dec, bevel("coal4", "coal0", 0.55)])
    b.torso(fur(-0.05, 5), wide=30)

    def mask(ctx, rgb):
        if ctx.face != "front":
            return rgb
        pen = Pen(ctx, rgb)
        for sx in (-1, 1):                                              # black round the eyes
            j0 = pen.cx - 13 if sx < 0 else pen.cx + 3
            pen.put(3, 12, j0, j0 + 10, "void", 0.85)
        return pen.out
    b.head = b.add(b.chest, (0, 23, 3), (28, 20, 21), fur(0.02, 3, 3.6, 0.10, [mask]), offset=(0, 12, 0), rot=q_axis("x", 5), p=3.0)
    snout = b.add(b.head, (0, 6.4, 10), (13, 8, 16), fur(0.10, 8, 5.0, 0.04), offset=(0, 0, 7.5), p=3.2)
    b.add(snout, (0, 4.4, 4.0), (8, 4, 12), fur(0.18, 9, 5.0, 0.03), rot=q_axis("x", 9), p=3.0, cast=False)
    b.add(snout, (0, 3.2, 15.0), (8, 5, 4), M3.painted(P, ("void", "void", "noseblack", "coal2", "noselight"), contrast=1.7, bias=-0.12), p=2.3)
    b.add(snout, (0, -4.2, 7.0), (11, 2, 14.6), b.mat("gum", 1.2, -0.22), p=4.0, cast=False)
    ivory = b.mat("bone", 1.2, 0.18)
    for sx in (1, -1):                                                      # above: a long tooth at each corner, small ones between and behind
        b.curve(snout, (sx * 4.8, -3.4, 14.0), q_axis("x", 180), [(3, 3, 5, 0, 0), (2, 2, 3, 0, 0), (1, 1, 2, 0, 0)], ivory, cast=False)
        b.add(snout, (sx * 1.6, -5.0, 14.2), (2, 3, 2), ivory, p=2.6, cast=False)
        for k in range(3):
            b.curve(snout, (sx * 5.2, -4.0, 10.0 - 3.6 * k), q_axis("x", 180), [(2, 3, 3, 0, 0), (1, 1, 2, 0, 0)], ivory, cast=False)
    jaw = b.add(b.head, (0, 1.2, 8), (11, 4, 15), fur(0.06, 12, 4.4, 0.06), offset=(0, -1, 7.0), rot=q_axis("x", 30), p=3.2)
    b.add(jaw, (0, 1.3, 7.0), (8, 2, 13), b.mat("gum", 1.3, 0.12), p=2.8, cast=False)
    for sx in (1, -1):
        b.curve(jaw, (sx * 4.0, 0.6, 13.0), B.QI, [(3, 3, 3, 0, 0), (2, 2, 3, 0, 0), (1, 1, 2, 0, 0)], ivory, cast=False)
        for k in range(2):
            b.curve(jaw, (sx * 4.2, 0.6, 8.6 - 3.8 * k), B.QI, [(2, 3, 3, 0, 0), (1, 1, 2, 0, 0)], ivory, cast=False)
        b.add(b.head, (sx * 8.0, 19.2, 11.2), (12, 4.6, 4), fur(0.16, 20 + sx, 3.0, 0.06), rot=q_axis("z", sx * 21), p=2.8)
        b.eye(b.head, (sx * 7.8, 14.3, 11.4), ["...oaaaa", ".oaaappa", "oaaaappa", ".oaaaao."] if sx > 0 else ["aaaao...", "appaaao.", "appaaaao", ".oaaaao."],
              dict(o="amber1", a="amber2", p="void"), rot=q_axis("z", sx * 13))
        # the ear: broad at its root, its hollow toward us
        ear = q_mul(q_axis("z", sx * -11), q_axis("y", sx * 10))
        b.curve(b.head, (sx * 9.4, 20, 3), ear, [(14, 7, 6, 0, 0), (11, 6, 6, sx * 2, 0), (8, 5, 5, sx * 2, 0), (4, 4, 5, sx * 2, 0)], [fur(0.10 + 0.05 * i, 30 + i) for i in range(4)])
        hollow = b.mat("mauve", 1.2, -0.10)
        b.curve(b.head, (sx * 9.6, 21.4, 6.8), ear, [(9, 1, 6, 0, 0), (6, 1, 5, sx * 2, 0), (3, 1, 4, sx * 2, 0)], hollow, cast=False)
        # the cheeks: three tufts that sweep back and down
        for k, (y, z, turn, big) in enumerate(((13, 6, 78, 10), (7, 7, 52, 10), (2, 7, 26, 9))):
            b.spike(b.head, (sx * (12.0 - k), y, z), sx * turn, [(big, 8, 8), (big - 3, 6, 6, sx * 5), (big - 6, 4, 4, sx * 6)], fur(0.18 - 0.05 * k, 40 + k), lean=6)
    for k, a in enumerate((-104, -80, -56, -30, 30, 56, 80, 104)):               # the ruff behind
        t = math.radians(a)
        b.spike(b.head, (13 * math.sin(t), 7 - 10 * math.cos(t), -10), a, [(13, 8, 9), (9, 6, 7, 6 if k % 2 else -4), (5, 4, 5, 6 if k % 2 else -6)], fur(0.10 if k % 2 else 0.0, 60 + k))
    for k, (x, a) in enumerate(((-3, -166), (3, 166), (0, 180))):
        b.spike(b.head, (x, 20, 3 - 4 * k), a, [(6, 6, 4), (4, 4, 3), (2, 2, 3)], fur(0.18, 90 + k), lean=-14)
    for k, x in enumerate((-15, -5, 5, 15)):                                    # the breast
        b.spike(b.chest, (x, 20, 10), x * 1.1, [(12, 7, 11), (9, 5, 7), (5, 4, 5)], fur(0.10 + 0.06 * (k % 2), 100 + k), lean=5)
    return b


def _flipped(mat, ctx):
    """A material's sides upside down (teeth that stand, from teeth that hang)."""
    res = mat(ctx)
    return res[0], res[1][::-1]


_flipped.lit = True


def zombie(w):
    """The zombie: a green block of a head, cold blue eyes far back in it, no lips, a slack jaw, a piece of the crown gone."""
    b = Beast(w)
    b.torso(b.mat("rag", 1.35, -0.18, [folds(5.0, 0.16, 5)]), wide=38, neck=b.mat("rot", 1.2, -0.25, [mottle(5.0, 0.08, 3)]))
    blotch = lambda seed: M3.spots(P, ("rot0", "rot0", "rot1", "rot2", "rot3"), size=7.0, radius=0.30, density=0.30, seed=seed)

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        for sx in (-1, 1):
            j0 = p.cx - 14 if sx < 0 else p.cx + 3
            p.put(7, 9, j0 - 1, j0 + 12, "rot5", 0.55)                   # the ridge of the brow, its shade
            p.put(9, 20, j0, j0 + 11, "rot0", 0.95)                      # the socket, darker to its middle
            p.put(10, 19, j0 + 1, j0 + 10, "socket")
            p.put(20, 21, j0 + 1, j0 + 10, "rot5", 0.55)                 # the cheekbone under it
            p.put(21, 26, p.cx + sx * 14 - 2, p.cx + sx * 14 + 2, "rot1", 0.55)      # the cheek fallen in
        p.rows(18, p.cx - 3, ["..kk..", ".kkkk.", "kkkkkk", "kk..kk"], dict(k="socket"))
        p.rows(0, p.cx + 1, ["kk....", ".kk...", "..k...", "..kk..", "...k..", "...kk."], dict(k="rot0"))       # a crack from the crown
        p.put(24, 26, p.cx - 13, p.cx + 13, "gum0", 0.75)                 # where the lips were
        return p.out
    skin = lambda bias=0.0, seed=2: b.mat("rot", 1.35, bias - 0.12, [mottle(5.0, 0.09, seed)], over=[blotch(seed)])
    b.head = b.add(b.chest, (0, 23, 0), (34, 26, 30), b.mat("rot", 1.35, -0.12, [mottle(5.0, 0.07, 2)], [art]), offset=(0, 17.5, 1), p=3.6)
    b.add(b.head, (-6.5, 30, 1), (21, 8, 30), skin(0.02), offset=(0, 3, 0), p=3.4)
    b.add(b.head, (10.5, 30, -10), (13, 8, 8), skin(-0.05), offset=(0, 3, 0), p=3.4)
    for x, y, z, r in ((7, 31, 9, 8), (13, 30.4, 6, 7), (8, 32, 1, 9), (14, 31, -3, 7), (12, 30, 12, 5)):          # what was under it
        b.add(b.head, (x, y, z), (r, 5, r), b.mat("gum", 1.4, 0.08, [locks(2.0, 0.22, int(x))]), offset=(0, 1, 0), rot=q_axis("y", 9 * x), p=2.3)
    b.add(b.head, (0, 4.6, 1), (29, 7, 27), b.mat("gum", 1.0, -0.45), p=6.0, cast=False)
    ivory = b.mat("bone", 1.25, 0.0, [mottle(3.0, 0.10, 4)])
    for k, x in enumerate((-12, -8, -4, 0, 4, 8, 12)):                     # teeth, no two alike, one gone
        if k != 4:
            b.add(b.head, (x, 4.6, 15.8), (3, 4 + (k * 5) % 3, 2.4), ivory, offset=(0, -1.0, 0), p=3.0, cast=False)
    jaw = b.add(b.head, (0.6, -2.0, 1), (30, 8, 28), skin(-0.04, 6), offset=(0, -1.6, 0), rot=q_mul(q_axis("z", 4), q_axis("x", 5)), p=3.6)
    for k, x in enumerate((-11.5, -7.5, -3, 1.5, 6, 10.5)):
        if k != 2:
            b.add(jaw, (x, 2.0, 13.2), (3, 4 + (k * 3) % 2, 2.4), ivory, offset=(0, 1.6, 0), p=3.0, cast=False)
    for sx in (1, -1):
        b.eye(b.head, (sx * 8.5, 16.4, 16.8), [".bbbb.", "bccccb", "bccccb", "bccccb", ".bbbb."], dict(b="cold1", c="cold2"))
        b.eye(b.head, (sx * 8.5, 16.8, 17.4), ["ccc", "ccc"], dict(c="cold3"))
    b.add(b.head, (-17.6, 17, -1), (3, 9, 7), skin(0.05, 8), p=2.6, cast=False)
    return b


def ghoul(w):
    """The ghoul: pale and long of head, wet hair hanging, a mouth that is open down the whole of its face."""
    b = Beast(w)
    skin = lambda bias=0.0, seed=2: b.mat("pale", 1.35, bias - 0.14, [mottle(5.0, 0.08, seed)])
    b.torso(skin(-0.20, 4), wide=28, neck=skin(-0.30, 5))

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        yy, xx = np.mgrid[0:p.h, 0:p.w]
        half = lambda i: 6.6 * np.clip(np.sin(math.pi * np.clip((i - 2) / (p.h - 1.0), 0, 1)), 0, 1) ** 0.6       # the maw: an almond from the brow to the chin
        d = np.abs(xx + 0.5 - p.w / 2.0) - half(yy + 0.5)
        for sx in (-1, 1):                                               # the sockets, far apart
            j0 = 0 if sx < 0 else p.w - 10
            p.put(6, 19, j0, j0 + 10, "pale1", 0.75)
            p.put(7, 18, j0, j0 + 10, "void", 0.95)
        for k, (i, run) in enumerate(((20, 6), (23, 8), (26, 6), (29, 9), (32, 6))):     # the skin drawn into creases toward the mouth
            for sx in (-1, 1):
                for n in range(run):
                    j = int(p.w / 2 + sx * (float(half(i + 0.5)) + 2.5 + n)) - (1 if sx < 0 else 0)
                    p.put(i - n // 3, i - n // 3 + 1, j, j + 1, "pale2", 0.75)
                    p.put(i - n // 3 + 1, i - n // 3 + 2, j, j + 1, "pale5", 0.5)
        for lim, key in ((2.6, "gum1"), (1.4, "gum3"), (0.0, "gum0")):
            m = d < lim
            p.out[m] = (P[key] * p.s)[m]
        return p.out
    b.head = b.add(b.chest, (0, 25, 2), (32, 36, 27), b.mat("pale", 1.3, -0.08, [mottle(6.0, 0.07, 2)], [art]), offset=(0, 18, 1), rot=q_axis("z", -5), p=3.6)
    ivory = b.mat("bone", 1.2, 0.10)
    for k in range(6):                                                       # its teeth, from both sides
        y = 30 - 4.7 * k
        r = 6.4 * math.sin(math.pi * (34 - y) / 35.0) ** 0.6
        for sx in (1, -1):
            b.add(b.head, (sx * (r + 0.8), y - (1.6 if sx > 0 else 0), 15.4), (4.4 if 0 < k < 5 else 3, 2.6, 2.4), ivory, offset=(-sx * 1.6, 0, 0), rot=q_axis("z", sx * 10), p=2.4, cast=False)
    for sx in (1, -1):
        b.eye(b.head, (sx * 11.7, 23.4, 15.2), [".bbbbb.", "bbcccbb", "bcccccb", "bcccccb", "bbcccbb", ".bbbbb."], dict(b="sea1", c="sea2"))
        b.eye(b.head, (sx * 11.7, 23.8, 15.8), ["ccc", "ccc"], dict(c="sea3"))
    hair = lambda bias=0.0, seed=3: b.mat("weed", 1.5, bias - 0.14, [locks(3.0, 0.17, seed, 0.9)])
    b.add(b.head, (0, 35, 0), (34, 5, 30), hair(0.08), offset=(0, 1, 0), p=2.7)
    b.add(b.head, (0, 36, -13), (36, 44, 6), ragged(hair(-0.1, 4), depth=8, seed=4), offset=(0, -22, 0), p=4.0)
    for sx in (1, -1):
        b.add(b.head, (sx * 16.8, 36, -2), (4, 42, 20), ragged(hair(-0.02, 5), depth=9, seed=8 + sx), offset=(0, -21, 0), rot=q_axis("z", sx * 3), p=4.0)
        b.add(b.head, (sx * 17.2, 36, 12.5), (4.6, 30, 5), ragged(hair(0.04, 6), depth=8, seed=12 + sx), offset=(0, -15, 0), rot=q_axis("z", sx * 5), p=2.8)
    for x, wide, drop, lean in ((-13, 8, 7, -12), (-6, 6, 11, -6), (0.5, 6, 6, 5), (6.5, 6, 9, 9), (13, 7, 6, 12)):
        b.add(b.head, (x, 37.4, 14.6), (wide, drop, 4), ragged(hair(0.08, 20 + int(x)), depth=5, seed=20 + int(x), width=(2, 3)), offset=(0, -drop / 2, 0.6), rot=q_axis("z", lean), p=2.8)
    return b


def patched(seed):
    """Old cloth: a patch or two of another green sewn on with pale thread, where a side is wide enough to hold one."""
    def dec(ctx, rgb):
        if ctx.face in ("top", "bottom") or ctx.w < 14 or ctx.h < 16 or (seed + ctx.w) % 2:
            return rgb
        pen, rng = Pen(ctx, rgb), np.random.default_rng(seed + ctx.w)
        i, j = int(rng.integers(ctx.h // 3, ctx.h - 11)), int(rng.integers(3, ctx.w - 10))
        pen.put(i, i + 7, j, j + 7, "rag3", 0.75)
        for k in range(0, 8, 2):
            for a, c in ((i - 1, j + k), (i + 7, j + k), (i + k, j - 1), (i + k, j + 7)):
                pen.put(a, a + 1, c, c + 1, "rag5", 0.8)
        return pen.out
    return dec


def archer(w):
    """The skeleton archer: a skull far inside a rotten green hood, its shafts behind its shoulder."""
    b = Beast(w)
    hood = lambda bias=0.0, seed=3: b.mat("hood", 1.6, bias - 0.30, [folds(3.6, 0.20, seed), mottle(4.0, 0.09, seed)], [bevel("hood5", "hood0", 0.35), patched(seed)])
    bone = lambda bias=0.0, seed=4: b.mat("bone", 1.35, bias - 0.06, [mottle(5.0, 0.06, seed)])
    b.torso(hood(-0.05, 5), wide=40)

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        for sx in (-1, 1):
            j0 = p.cx - 12 if sx < 0 else p.cx + 2
            left = [".kkkkkkkk.", "kkkkkkkkkk", "kkkkkkkkkk", "kkkkkkkkkk", "kkkkkkkkkk", "kkkkkkkkkk", "kkkkkkkkk.", ".kkkkkkk.."]
            p.rows(6, j0, left, dict(k="hollow"), flip=sx > 0)
            p.put(14, 15, j0 + 1, j0 + 8, "bone5", 0.35)
        p.rows(14, p.cx - 3, ["..kk..", ".kkkk.", "kkkkkk", "kk..kk"], dict(k="hollow"))
        p.rows(0, p.cx + 5, ["k...", ".k..", ".kk.", "..k."], dict(k="bone1"))       # a crack from the crown
        return p.out
    b.head = b.add(b.chest, (0, 22, 1), (28, 21, 26), b.mat("bone", 1.3, 0.02, [mottle(6.0, 0.05, 2)], [art]), offset=(0, 20, 0), p=3.2)
    b.add(b.head, (0, 9.6, 1), (22, 6, 22), bone(0.0), offset=(0, -1, 1), p=3.4)
    b.add(b.head, (0, 5.0, 1), (19, 4, 19), b.mat("gum", 1.0, -0.45), p=6.0, cast=False)
    for k, x in enumerate((-8, -4.8, -1.6, 1.6, 4.8, 8)):
        b.add(b.head, (x, 6.4, 13.0), (2.4, 4, 2), bone(0.12), offset=(0, -0.6, 0), p=3.0, cast=False)
        b.add(b.head, (x * 0.9, 3.0, 12.2), (2.4, 3, 2), bone(0.06), p=3.0, cast=False)
    b.add(b.head, (0, 1.0, 1), (20, 6, 21), bone(-0.04, 7), offset=(0, -1, 0.6), rot=q_axis("x", 4), p=3.2)
    for sx in (1, -1):
        b.eye(b.head, (sx * 7, 20.6, 14.0), [".bbb.", "bcccb", "bcccb", ".bbb."], dict(b="sea1", c="sea2"))
        b.eye(b.head, (sx * 7, 21.0, 14.6), ["ccc", "ccc"], dict(c="sea3"))
    # the hood: two slopes that meet in a ridge, two walls that hang, a torn lip that throws its shade over the brow
    for sx in (1, -1):
        b.add(b.head, (0, 45, -4), (28, 7, 38), hood(0.02, 3 + sx), offset=(sx * 11.5, -3.5, 0), rot=q_axis("z", sx * -29), p=3.0)
        b.add(b.head, (sx * 19.0, 31, -3), (6, 42, 34), ragged(hood(-0.02, 4 + sx), depth=6, seed=4 + sx), offset=(0, -20, 0), rot=q_axis("z", sx * 3), p=3.4)
        b.add(b.head, (sx * 17.2, 32, 15), (7, 35, 8), ragged(hood(0.0, 9 + sx), depth=9, seed=9 + sx), offset=(0, -17, 0), rot=q_axis("z", sx * 6), p=2.8)
        b.add(b.head, (0, 44.6, 16.6), (26, 7, 8), ragged(hood(0.06, 12 + sx), depth=3, seed=15 + sx), offset=(sx * 10.5, -4.0, 0), rot=q_axis("z", sx * -30), p=2.8)
        b.add(b.head, (sx * 7, 32.6, 14.0), (14, 8, 5), ragged(hood(-0.16, 21 + sx), depth=5, seed=18 + sx), offset=(0, -1, 0), rot=q_axis("z", sx * -12), p=2.8)
    b.add(b.head, (0, 45.4, -1), (7, 4, 43), hood(0.08, 7), p=2.8)
    b.add(b.head, (0, 32, -19), (38, 42, 5), hood(-0.05, 14), offset=(0, -20, 0), p=3.4)
    for k, dx in enumerate((-4.5, 0.0, 4.5)):                                   # three shafts over its shoulder
        shaft = b.add(b.chest, (-23 + dx, 20, -10 + k), (2, 32, 2), b.mat("rag", 1.2, 0.1), offset=(0, 16, 0), rot=q_axis("z", 7), p=4.0, cast=False)
        b.add(shaft, (0, 27, 0), (6, 10, 2), ragged(b.mat("wine" if k != 1 else "white", 1.4, 0.0), depth=3, seed=30 + k), offset=(0, 2, 0), p=4.0, cast=False)
    return b


# ---- the Trorks: a wedge of a skull under a shelf of a brow, a flat nose, a jaw wider than all of it and pushed out before it
def trork(b, key, art=None, jaw_art=None, nose=True, brow=True, ears=True, jaw=(39, 13, 30), light=0.0):
    hide = lambda bias=0.0, seed=2, dec=(): b.mat(key, 1.3, bias - 0.12 + light, [mottle(5.0, 0.08, seed)], [*dec, bevel(key + "5", key + "0", 0.22, 0.25)])
    b.torso(hide(-0.12, 5), wide=40)
    b.head = b.add(b.chest, (0, 20, 2), (32, 24, 26), hide(0.02, 2, [art] if art else ()), offset=(0, 21, 0), p=3.2)
    b.jaw = b.add(b.head, (0, 0, 2), jaw, hide(0.05, 3, [jaw_art] if jaw_art else ()), offset=(0, 4.5, 2), p=3.0)
    if brow:
        for sx in (1, -1):
            b.add(b.head, (sx * 7.6, 26.6, 13.6), (17, 4, 6), hide(0.06, 6 + sx), rot=q_axis("z", sx * 9), p=2.8)
    if nose:
        b.add(b.head, (0, 15.2, 14.4), (10, 6, 5), hide(0.06, 8, [nostrils(key)]), p=2.8)
    if ears:
        for sx in (1, -1):
            r = q_mul(q_axis("z", sx * -72), q_axis("y", sx * -18))
            b.curve(b.head, (sx * 14.5, 23, 0), r, [(9, 4, 9, 0, 0), (7, 3, 6, sx * 8, 0), (4, 3, 6, sx * 8, 0)], hide(0.04, 10 + sx), cast=False)
            b.curve(b.head, (sx * 16.5, 23, 2.6), r, [(6, 1, 7, 0, 0), (4, 1, 5, sx * 8, 0)], b.mat("mauve", 1.2, 0.02), cast=False)
    return hide


def nostrils(key):
    def dec(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        for sx in (-1, 1):
            p.put(p.h - 4, p.h - 1, p.cx + (sx * 3 if sx > 0 else -5), p.cx + (sx * 3 + 2 if sx > 0 else -3), key + "0", 0.95)
        return p.out
    return dec


def tusks(b, at, parts, turn, material, ring=None):
    """Two tusks from the corners of the jaw, out and then up; ring: a band of metal round the root of each."""
    for sx in (1, -1):
        x, y, z = at
        b.curve(b.head, (sx * x, y, z), q_axis("z", sx * -turn), [(q[0], q[1], q[2], sx * q[3], 0) for q in parts], material, p=3.6)
        if ring:
            b.add(b.head, (sx * (x + 1.4), y + 3.2, z), (parts[0][0] + 1.6, 3, parts[0][1] + 1.6), ring, rot=q_axis("z", sx * -turn), p=5.0, cast=False)


SLIT = {-1: ["oyyyyyyo", "yyyyppyy", "yllyppyy", "oylyppyo", ".oyyyyo."], 1: ["oyyyyyyo", "yyppyyyy", "yyppylly", "oyppylyo", ".oyyyyo."]}


def glare(b, key, y=20.6, z=13.8, x=7.8, tilt=10, rows=SLIT):
    """Two eyes that burn under a brow."""
    for sx in (1, -1):
        b.eye(b.head, (sx * x, y, z), rows[sx], dict(o=key + "1", y=key + "2", l=key + "3", p="void"), rot=q_axis("z", sx * tilt))


def warrior(w):
    """The Trork warrior: blue, an iron cap down to its brow with a bar over the nose, a tail of hair out of its top, two tusks."""
    b = Beast(w)

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        p.put(8, 17, 1, p.w - 1, "azure0", 0.88)                            # dark paint across the eyes, run at its foot
        for j, k in ((2, 2), (6, 1), (10, 3), (21, 3), (25, 1), (28, 2)):
            p.put(17, 17 + k, j, j + 2, "azure0", 0.88)
        return p.out

    def chin(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        p.put(0, 2, p.cx - 11, p.cx + 11, "gum0", 0.95)
        p.put(2, 3, p.cx - 11, p.cx + 11, "azure5", 0.5)
        for j in (-8, -2, 4):                                                # three strokes of chalk down its chin
            p.put(4, 11, p.cx + j, p.cx + j + 4, "white4", 0.95)
        return p.out
    trork(b, "azure", art, chin, brow=False, light=-0.06)
    ivory = b.mat("bone", 1.1, 0.12)
    tusks(b, (16.5, 8.0, 17), [(7, 7, 6, 0), (6, 6, 5, 6), (4, 4, 5, 9), (2, 2, 3, 9)], 24, ivory)
    for x in (-6, 0, 6):
        b.add(b.head, (x, 11.0, 18.0), (3, 4, 2.4), ivory, p=2.8, cast=False)
    glare(b, "lamp")
    rust = M3.spots(P, ("coat0", "coat1", "coat3", "orange2", "orange3"), size=6.0, radius=0.34, density=0.30, seed=6)
    iron = lambda bias=0.0, seed=4, dec=(): b.mat("iron", 1.6, bias - 0.20, [mottle(3.0, 0.14, seed)], [*dec, bevel("iron5", "iron0", 0.60)], over=[rust])

    def rivets(ctx, rgb):
        if ctx.face in ("top", "bottom"):
            return rgb
        p = Pen(ctx, rgb)
        for j in range(3, p.w - 2, 6):
            p.put(p.h // 2 - 1, p.h // 2 + 1, j, j + 2, "gold4", 0.9)
            p.put(p.h // 2 + 1, p.h // 2 + 2, j, j + 2, "iron0", 0.8)
        return p.out
    b.add(b.head, (0, 28, 0), (35, 7, 30), iron(0.0, 4), offset=(0, 3.5, 0), p=2.8)
    b.add(b.head, (0, 35, -1), (27, 4, 23), iron(0.04, 5), offset=(0, 1, 0), p=2.6)
    b.add(b.head, (0, 27.6, 0), (38, 5, 33), iron(0.12, 6, [rivets]), p=4.0)
    b.add(b.head, (0, 31, 0), (6, 10, 32), iron(0.14, 7), offset=(0, 2, 0), p=4.0, cast=False)
    b.add(b.head, (0, 22.6, 16.0), (4, 8, 3), iron(0.16, 8), p=4.0)
    knot = b.add(b.head, (-3, 37, -3), (10, 5, 10), b.mat("gold", 1.4, -0.10), offset=(0, 1.6, 0), rot=q_axis("z", 6), p=3.0)
    hair = lambda k: b.mat("bark", 1.35, 0.02, [locks(2.4, 0.16, 5 + k, 0.9)], [bevel("bark5", "bark0", 0.35)])
    b.curve(knot, (0, 3, 0), q_mul(q_axis("z", 8), q_axis("x", -8)), [(10, 10, 6, 0, 0), (12, 11, 7, 26, 0), (12, 10, 8, 38, 0), (10, 8, 8, 34, 0), (6, 6, 7, 22, 0)], [hair(k) for k in range(5)])
    b.curve(knot, (2, 3, 0), q_mul(q_axis("z", -22), q_axis("x", -6)), [(8, 8, 6, 0, 0), (7, 6, 5, -14, 0), (4, 4, 4, -14, 0)], [hair(k + 7) for k in range(3)])
    for sx in (1, -1):
        b.add(b.chest, (sx * 23, 14, 0), (18, 9, 26), iron(-0.06, 9 + sx, [rivets]), offset=(sx * 1, 2, 0), rot=q_axis("z", sx * -14), p=2.8)
    return b


def witch(w):
    """The Trork doctor: a mask of bone, red strokes on it, green light behind its holes, and a fan of red feathers over all."""
    b = Beast(w)

    def chin(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        p.put(0, 2, p.cx - 10, p.cx + 10, "gum0", 0.95)
        for j in range(-12, 13, 4):                                          # a row of white dots
            p.put(6, 8, p.cx + j - 1, p.cx + j + 1, "white5", 0.95)
        return p.out
    trork(b, "lapis", None, chin, nose=False, brow=False, jaw=(37, 12, 29))
    bone = lambda bias=0.0, seed=4, dec=(): b.mat("bone", 1.35, bias - 0.06, [mottle(5.0, 0.07, seed)], [*dec, bevel("bone5", "bone0", 0.4, 0.4)])
    tusks(b, (16.0, 7.0, 16.0), [(6, 6, 6, 0), (5, 5, 5, 6), (3, 3, 5, 8)], 14, b.mat("bone", 1.1, 0.10))

    def mask(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        for sx in (-1, 1):
            j0 = p.cx - 14 if sx < 0 else p.cx + 3
            p.rows(7, j0, ["..kkkkkkk..", ".kkkkkkkkk.", "kkkkkkkkkkk", "kkkkkkkkkkk", "kkkkkkkkkkk", "kkkkkkkkkkk", ".kkkkkkkkk.", "..kkkkkkk.."], dict(k="void"))
            p.rows(17, p.cx + (-13 if sx < 0 else 4), ["rrrrrrrrr", ".rrrrrrr.", "..rrrrr.."], dict(r="quill3"))       # a wedge of red under each hole
        p.put(0, 5, p.cx - 1, p.cx + 1, "quill3")                            # the strokes of its brow
        for sx in (-1, 1):
            p.put(0, 4, p.cx + sx * 5 - 1, p.cx + sx * 5 + 1, "quill3")
            p.put(0, 3, p.cx + sx * 9 - 1, p.cx + sx * 9 + 1, "quill3")
        return p.out

    def fangs(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        p.put(1, 4, p.cx - 5, p.cx - 2, "void", 0.95)                        # the nose of what it was cut from
        p.put(1, 4, p.cx + 2, p.cx + 5, "void", 0.95)
        for j in range(1, p.w, 4):
            p.put(p.h - 4, p.h, j, j + 1, "bone0", 0.9)
        p.put(p.h - 5, p.h - 4, 0, p.w, "bone1", 0.8)
        return p.out
    b.add(b.head, (0, 23.5, 14), (34, 21, 6), bone(0.02, 4, [mask]), offset=(0, 0, 0.6), p=3.4)
    b.add(b.head, (0, 12.0, 15.5), (22, 10, 8), bone(0.0, 5, [fangs]), offset=(0, 0, 0.6), p=3.2)
    for sx in (1, -1):
        b.eye(b.head, (sx * 8.6, 23.6, 18.2), [".bbb.", "bcccb", "bcccb", "bcccb", ".bbb."], dict(b="hex1", c="hex2"))
        b.eye(b.head, (sx * 8.6, 24.0, 18.8), ["ccc", "ccc"], dict(c="hex3"))
    band = b.add(b.head, (0, 34.5, 1), (35, 5, 31), b.mat("hide", 1.35, -0.06, [mottle(4.0, 0.08, 5)], [bevel("hide5", "hide0")]), p=5.0)
    for x in (-12, -4, 4, 12):
        b.add(band, (x, 0, 15.8), (4, 4, 2), b.mat("gold", 1.45, 0.0), rot=q_axis("z", 45), p=3.0, cast=False)

    def feather(seed, tip):
        def dec(ctx, rgb):
            if ctx.face not in ("front", "back"):
                return rgb
            p = Pen(ctx, rgb)
            p.put(0, p.h, p.cx - 0, p.cx + 1, "quill1", 0.55)                 # its shaft
            return p.out
        return b.mat("quill", 1.35, (-0.16 if seed % 2 else -0.04), [locks(1.8, 0.09, seed)], [dec, bevel("quill5", "quill0", 0.4, 0.3)])
    for k, a in enumerate((-66, -44, -22, 0, 22, 44, 66)):                    # the fan
        long_ = 13 - abs(k - 3)
        t = math.radians(a)
        b.curve(b.head, (17 * math.sin(t), 33 + 5 * math.cos(t), -3 - (k % 2) * 2.2), q_mul(q_axis("z", -a), q_axis("x", -6)),
                [(8, 2, long_, 0, 0), (9, 2, 8, 0, 0), (6, 2, 4, 0, 0)], [feather(k, 0), feather(k + 1, 0), b.mat("white" if k % 2 else "coal", 1.3, -0.04 if k % 2 else -0.2)])
    return b


def chieftain(w):
    """The Trork chieftain: the largest of them, an ember of a hide, a red mane that stands like a fire, tusks of bone as high as its eyes."""
    b = Beast(w)

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        p.put(8, 17, 1, p.w - 1, "coal0", 0.88)                              # soot across the eyes, and three claws of it down each cheek
        for sx in (-1, 1):
            for k in range(3):
                j = p.cx + sx * (14 - 3 * k) - 1
                p.put(17, 23 - k, j, j + 2, "coal0", 0.88)
        return p.out

    def chin(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        p.put(0, 2, p.cx - 11, p.cx + 11, "gum0", 0.95)
        p.put(2, 3, p.cx - 11, p.cx + 11, "ember5", 0.5)
        for j in (-13, 11):
            p.put(5, 12, p.cx + j, p.cx + j + 2, "coal0", 0.8)
        return p.out
    trork(b, "ember", art, chin, jaw=(42, 14, 32), light=-0.08)
    bone = lambda bias=0.0, seed=4: b.mat("bone", 1.1, bias + 0.06, [mottle(5.0, 0.05, seed)])
    tusks(b, (19.0, 7.0, 17), [(9, 9, 7, 0), (7, 7, 6, 6), (5, 5, 6, 9), (3, 3, 5, 9)], 26, bone(0.06), ring=b.mat("gold", 1.5, -0.06, [], [bevel("gold5", "gold0")]))
    for x in (-6, 0, 6):
        b.add(b.head, (x, 11.4, 19.6), (4, 5, 2.6), bone(0.02), p=2.8, cast=False)
    glare(b, "lamp", y=21.0, x=8.0, tilt=12)
    # its crown: a band of iron, a plate of gold with a red stone
    iron = b.mat("iron", 1.6, -0.14, [mottle(3.0, 0.12, 4)], [bevel("iron5", "iron0", 0.60)])
    band = b.add(b.head, (0, 32.6, 0.6), (35, 5, 29), iron, p=5.0)
    plate = b.add(band, (0, 0.6, 15.0), (11, 9, 3), b.mat("gold", 1.5, -0.06, [], [bevel("gold5", "gold0")]), p=3.4, cast=False)
    b.add(plate, (0, 0, 1.8), (5, 5, 1.4), M3.painted(P, ("gum1", "gum2", "quill3", "quill5"), contrast=1.6), p=2.4, cast=False, glow=True)
    for sx in (1, -1):
        b.add(band, (sx * 11, 0, 15.0), (4, 4, 2), b.mat("gold", 1.45, 0.0), rot=q_axis("z", 45), p=3.0, cast=False)
    mane = lambda bias, seed: b.mat("mane", 1.35, bias - 0.20, [locks(3.2, 0.14, seed, 0.9)], [bevel("mane5", "mane0", 0.45, 0.3)])
    for k, a in enumerate(range(-160, 161, 20)):                             # the mane, a ring of it behind and a second over the brow
        if abs(a) < 40:
            continue
        t = math.radians(a)
        b.spike(b.head, (15 * math.sin(t), 21 - 13 * math.cos(t), -8 - 3 * (k % 2)), a, [(12, 8, 11), (9, 6, 8, 6 if k % 2 else -5), (5, 4, 6, 6 if k % 2 else -5)], mane(0.06 if k % 2 else -0.06, 60 + k))
    for k, (x, a, long_) in enumerate(((-13, -146, 8), (-8, -160, 10), (-2.5, -175, 11), (3, 175, 11), (8.5, 160, 10), (13.5, 146, 8))):
        b.spike(b.head, (x, 34, 6), a, [(8, 8, long_), (6, 6, 6, 4 if k % 2 else -4), (3, 4, 4, 0)], mane(0.12 - 0.06 * (k % 2), 90 + k), lean=-16)
    b.add(b.chest, (0, 15, 2), (46, 8, 28), iron, offset=(0, 2, 0), p=3.4)
    for x in (-18, -9, 0, 9, 18):
        b.curve(b.chest, (x, 17, 15), q_axis("x", 70), [(4, 4, 4, 0, 0), (2, 2, 3, 0, 0)], iron, cast=False)
    return b


def brute(w):
    """The aberrant brute: a dead thing that went on growing. One side of its head has swollen over the ear and pushed the eye out;
    its jaw is another's, sewn on."""
    b = Beast(w)
    hide = lambda bias=0.0, seed=2, dec=(): b.mat("sick", 1.35, bias - 0.14, [mottle(5.0, 0.09, seed)], [*dec, bevel("sick5", "sick0", 0.2, 0.25)],
                                                  over=[M3.spots(P, ("sick0", "sick0", "sick1", "sick2", "sick3"), size=7.0, radius=0.28, density=0.28, seed=seed)])
    flesh = lambda bias=0.0, seed=3: b.mat("swell", 1.35, bias - 0.10, [M3.plates(size=6.5, bevel=0.16, line=0.16, seed=seed, line_w=0.6)])
    b.torso(hide(-0.10, 5), wide=44)

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        j0 = p.cx + 3                                                        # its own eye, small and far back
        p.put(7, 9, j0 - 1, j0 + 11, "sick5", 0.45)
        p.put(9, 17, j0, j0 + 10, "void", 0.92)
        p.put(5, 19, p.cx - 15, p.cx - 1, "swell1", 0.75)                    # the pushed one's bed
        p.rows(17, p.cx - 1, ["..kk..", ".kkkk.", "kkkkkk", "kk..kk"], dict(k="sick0"))
        return p.out
    b.head = b.add(b.chest, (0, 22, 1), (33, 26, 29), hide(0.0, 2, [art]), offset=(0, 18, 0), rot=q_axis("z", 4), p=3.4)
    # what has grown: over the near side, round the eye and up over the crown
    b.add(b.head, (-15, 27, -2), (17, 23, 24), flesh(0.02, 3), rot=q_axis("z", 12), p=2.5)
    b.add(b.head, (-9, 35, 2), (20, 11, 20), flesh(0.05, 5), rot=q_axis("z", -8), p=2.4)
    b.add(b.head, (-20, 17, 3), (9, 12, 14), flesh(0.0, 7), rot=q_axis("z", -6), p=2.4)
    b.add(b.head, (-14, 30, 11), (13, 9, 9), flesh(0.10, 9), rot=q_axis("z", 18), p=2.4)
    eye = b.add(b.head, (-8.0, 20.6, 14.6), (13, 12, 5), flesh(0.10, 11), p=2.6)
    b.eye(eye, (0.6, 0.0, 3.2), ["..ooooo..", ".oyyyyyo.", "oyyyyyyyo", "oyyyppyyo", "oyyyppyyo", "oyyyyyyyo", ".oyyyyyo.", "..ooooo.."], dict(o="lamp1", y="lamp2", p="void"))
    b.eye(b.head, (8.0, 18.2, 15.0), ["oyyyo", "yyppy", "oyyyo"], dict(o="lamp1", y="lamp2", p="void"))
    # the jaw: another's, grey, too wide, held by thread
    b.add(b.head, (0, 5.4, 1), (28, 5, 26), b.mat("gum", 1.0, -0.42), p=6.0, cast=False)

    def seam(ctx, rgb):
        if ctx.face not in ("front", "left", "right"):
            return rgb
        p = Pen(ctx, rgb)
        p.put(0, 1, 0, p.w, "corpse0", 0.9)
        return p.out
    dead = lambda bias=0.0, seed=4, dec=(): b.mat("corpse", 1.35, bias - 0.10, [mottle(5.0, 0.09, seed)], [*dec, bevel("corpse5", "corpse0", 0.3, 0.3)])
    jaw = b.add(b.head, (1, 0, 3), (37, 11, 30), dead(0.0, 4, [seam]), offset=(0, -0.5, 0), rot=q_axis("z", -7), p=3.2)
    ivory = b.mat("bone", 1.3, 0.0, [mottle(3.0, 0.1, 4)])
    for x, h in ((-13, 6), (-8, 4), (-2, 5), (4, 4), (9, 8), (14, 5)):
        b.add(jaw, (x, 4.6, 14.4), (4 if h > 5 else 3, h, 2.6), ivory, offset=(0, h / 2 - 1, 0), rot=q_axis("z", (x * 5) % 13 - 6), p=2.8, cast=False)
    thread = b.mat("coal", 1.2, -0.25)
    for k, x in enumerate((-15, -10, -5, 0, 5, 10, 15)):                         # the stitches: short bars across the seam, in pairs that cross
        b.add(jaw, (x, -1.0, 15.6), (2, 7, 1.6), thread, rot=q_axis("z", 26 if k % 2 else -26), p=4.0, cast=False)
    for k, z in enumerate((-8, -1, 6)):
        b.add(jaw, (-19.0, 1.0, z), (1.6, 8, 2), thread, rot=q_axis("x", 24 if k % 2 else -24), p=4.0, cast=False)
    return b


def bear(w):
    """The bear: broad and brown, round ears, a pale muzzle, calm."""
    b = Beast(w)
    fur = lambda bias=0.0, seed=3, dec=(): b.mat("bear", 1.25, bias - 0.16, [pelt(3.6, 9.0, 0.09, seed)], [*dec, bevel("bear5", "bear0", 0.32)])
    pale = lambda bias=0.0, seed=3, dec=(): b.mat("grizzle", 1.25, bias - 0.12, [pelt(3.6, 8.0, 0.08, seed)], [*dec, bevel("grizzle5", "grizzle0", 0.32)])
    b.torso(fur(-0.05, 5), wide=46)

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        for sx in (-1, 1):
            j0 = p.cx - 15 if sx < 0 else p.cx + 3
            p.put(p.h - 20, p.h - 10, j0, j0 + 12, "bear0", 0.86)
        return p.out
    b.head = b.block(b.chest, (0, 20, 2), (38, 30, 27), fur(0.02, 3, [art]), cut=3, offset=(0, 15, 0), p=2.9)

    def lips(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        p.put(5, 9, p.cx - 1, p.cx + 1, "bear0", 0.92)                         # the line down from the nose, and the mouth's two halves
        p.put(9, 11, p.cx - 6, p.cx + 6, "bear0", 0.92)
        p.put(8, 9, p.cx - 8, p.cx - 6, "bear0", 0.92)
        p.put(8, 9, p.cx + 6, p.cx + 8, "bear0", 0.92)
        return p.out
    snout = b.add(b.head, (0, 8.0, 12), (20, 13, 13), pale(0.06, 8, [lips]), offset=(0, 0, 6), p=2.9)
    b.add(snout, (0, 6.4, 1), (12, 5, 11), pale(0.12, 9), rot=q_axis("x", 10), p=2.8, cast=False)
    b.add(snout, (0, 4.4, 12.2), (11, 6, 4), M3.painted(P, ("void", "void", "noseblack", "coal2", "noselight"), contrast=1.7, bias=-0.12), p=2.3)
    for sx in (1, -1):
        b.eye(b.head, (sx * 9.2, 16.6, 14.2), [".oaaao.", "oaappao", "aapppaa", "oaappao", ".oaaao."], dict(o="amber1", a="amber2", p="void"))
        b.eye(b.head, (sx * 9.2 - 1.0, 17.6, 14.8), ["cc"], dict(c="glint"))
        b.add(b.head, (sx * 9.4, 22.6, 13.4), (13, 5, 4), fur(0.14, 20 + sx), rot=q_axis("z", sx * 3), p=2.8)
        ear = q_mul(q_axis("z", sx * -22), q_axis("y", sx * 12))
        b.curve(b.head, (sx * 14.0, 27, 1), ear, [(14, 7, 8, 0, 0), (10, 6, 4, 0, 0)], [fur(0.08, 30), fur(0.16, 31)])
        b.curve(b.head, (sx * 14.4, 28.6, 5.0), ear, [(8, 1, 5, 0, 0), (5, 1, 2, 0, 0)], b.mat("mauve", 1.2, 0.04), cast=False)
        for k, (y, z, turn) in enumerate(((13, 4, 74), (7, 5, 50), (1.5, 5, 26))):
            b.spike(b.head, (sx * (16.5 - k), y, z), sx * turn, [(11, 9, 8), (8, 7, 5, sx * 4), (5, 5, 3, sx * 5)], fur(0.12 - 0.04 * k, 40 + k), lean=6)
    for k, a in enumerate((-100, -76, -52, -28, 28, 52, 76, 100)):               # a paler ruff behind
        t = math.radians(a)
        b.spike(b.head, (17 * math.sin(t), 9 - 11 * math.cos(t), -9), a, [(14, 8, 10), (10, 6, 6, 5 if k % 2 else -4), (6, 5, 4, 0)], pale(0.0 if k % 2 else -0.12, 60 + k))
    for k, x in enumerate((-16, -5.5, 5.5, 16)):
        b.spike(b.chest, (x, 20, 9), x * 1.1, [(13, 7, 11), (10, 6, 6), (6, 4, 4)], pale(-0.02 if k % 2 else -0.10, 100 + k), lean=5)
    return b


def round_(mat, edge=1.04):
    """A thin box cut to a round plate: its front alone, its corners gone."""
    def m(ctx):
        res = mat(ctx)
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        r = np.hypot((j + 0.5 - ctx.w / 2) / (ctx.w / 2), (i + 0.5 - ctx.h / 2) / (ctx.h / 2))
        return res[0], ((r <= edge) if ctx.face == "front" else np.zeros_like(r)).astype(np.float32)
    m.lit = True
    return m


def owl(w):
    """The brown owl: two pale discs of a face, two eyes as round as coins, two tufts."""
    b = Beast(w)

    def flecks(seed, light="tawny5", dark="tawny0"):
        def dec(ctx, rgb):
            p, rng = Pen(ctx, rgb), np.random.default_rng(seed + ctx.w * 3 + ctx.h)
            for _ in range(ctx.w * ctx.h // 60):
                i, j = int(rng.integers(0, ctx.h)), int(rng.integers(0, ctx.w))
                key = light if rng.random() < 0.55 else dark
                p.put(i, i + 2, j, j + 1, key, 0.7)
                p.put(i + 1, i + 2, j - 1, j + 2, key, 0.5)
            return p.out
        return dec
    down = lambda bias=0.0, seed=3, dec=(): b.mat("tawny", 1.3, bias - 0.20, [pelt(4.0, 6.0, 0.10, seed)], [*dec, flecks(seed), bevel("tawny5", "tawny0", 0.3)])
    b.torso(down(-0.06, 5), wide=38)
    b.head = b.block(b.chest, (0, 19, 0), (42, 34, 32), down(0.0, 3), cut=(3, 6), offset=(0, 17, 0), rot=q_axis("z", -7), p=2.5)

    def disc(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        i, j = np.mgrid[0:p.h, 0:p.w]
        y, x = (i + 0.5 - p.h / 2) / (p.h / 2), (j + 0.5 - p.w / 2) / (p.w / 2)
        r, a = np.hypot(x, y), np.arctan2(y, x)
        ray = (np.floor(a / (2 * math.pi) * 22 + 0.5) % 2 == 0) & (r > 0.60)      # fine feathers that run out from the eye
        p.out[ray] = p.out[ray] * 0.86
        rim = r > 0.90
        p.out[rim] = (P["tawny0"] * p.s)[rim]
        return p.out
    for sx in (1, -1):
        b.add(b.head, (sx * 9.8, 16.0, 16.4), (22, 24, 1.4), round_(b.mat("disc", 1.1, 0.0, [mottle(5.0, 0.04, 3)], [disc])), rot=q_axis("y", sx * 7), p=2.8, cast=False)
        b.eye(b.head, (sx * 9.0, 16.6, 18.0), ["...oooooo...", ".ooyyyyyyoo.", ".oyyyyyyyyo.", "oyyyppppyyyo", "oyyppppppyyo", "oyyppppppyyo", "oyyppppppyyo", "oyyppppppyyo", "oyyyppppyyyo", ".oyyyyyyyyo.", ".ooyyyyyyoo.", "...oooooo..."],
              dict(o="lamp1", y="lamp2", p="void"), rot=q_axis("y", sx * 6))
        b.eye(b.head, (sx * 9.0 - 1.6, 18.6, 18.8), ["cc", "cc"], dict(c="glint"))
        b.add(b.head, (sx * 10.6, 27.4, 17.0), (20, 4, 4), b.mat("disc", 1.25, -0.08, [pelt(3.0, 6.0, 0.10, 20)], [bevel("disc5", "disc0", 0.3)]), rot=q_axis("z", sx * 19), p=2.8)
        b.spike(b.head, (sx * 14.5, 32, 8), sx * 156, [(10, 8, 7), (8, 6, 6, sx * -5), (5, 4, 5, sx * -5)], [down(0.06 + 0.05 * k, 30 + k) for k in range(3)])
    beak = b.add(b.head, (0, 13.6, 18.0), (6, 6, 5), b.mat("yellow", 1.4, -0.16), p=2.6)
    b.add(beak, (0, -4.0, 0.8), (4, 5, 4), b.mat("yellow", 1.4, -0.26), rot=q_axis("x", 14), p=2.6)
    for k, x in enumerate((-17, -8.5, 0, 8.5, 17)):                            # the breast, pale and barred
        b.spike(b.chest, (x, 19, 10), x * 0.8, [(10, 6, 9), (8, 5, 6), (5, 4, 4)], b.mat("disc", 1.25, -0.20 - 0.06 * (k % 2), [pelt(3.0, 6.0, 0.12, 40 + k)], [bevel("disc5", "disc0", 0.3), flecks(50 + k, "tawny2", "tawny1")]), lean=6)
    return b


# who: how each is made, and how the picture is taken: span units tall at the height up, turned a little to `aside`
CREATURES = {
    "Wolf": dict(make=wolf, span=69, up=35, aside=3.0, halo=0.85),
    "Zombie": dict(make=zombie, span=60, up=40.0),
    "Ghoul": dict(make=ghoul, span=62, up=43.0),
    "Skeleton Archer": dict(make=archer, span=62, up=42.0),
    "Trork Warrior": dict(make=warrior, span=68, up=41.0),
    "Trork Doctor Witch": dict(make=witch, span=72, up=46.0),
    "Trork Chieftain": dict(make=chieftain, span=71, up=43.0, ground="boss"),
    "Aberrant Brute": dict(make=brute, span=64, up=39.0, ground="mini"),
    "Bear": dict(make=bear, span=64, up=37.0, aside=1.0),
    "Owl": dict(make=owl, span=67, up=39.5),
}
# the grounds: dark, mid, the light behind the head
GROUNDS = {"creature": ((6, 13, 20), (40, 72, 84), (120, 190, 206)), "mini": ((20, 8, 24), (92, 44, 84), (230, 130, 190)),
           "boss": ((4, 18, 28), (20, 92, 104), (255, 200, 110))}
VIEW = F.VIEW


def bust(name):
    """The model and its texture."""
    w = CREATURES[name]
    b = w["make"](w)
    b.sc.finalize([b.root])
    atlas, _w, _h = B.pack_atlas([b.root], width=256)
    return B.to_json([b.root]), atlas, B.count_nodes([b.root])


def cut_out(name, size=N, **view):
    w = CREATURES[name]
    model, atlas, _n = bust(name)
    v = dict(VIEW, **w.get("view", {}))
    v.update(view)
    return shot(model, atlas, az=v["az"], el=v["el"], look=(w.get("aside", 0), v.get("up", w["up"]), 2), span=v.get("span", w["span"]), size=size)


def ground(kind):
    """What a creature stands before: the band's hewn slab in a cool grey of the sea; a boss's and a mini boss's are richer."""
    import brush3
    dark, mid, _light = GROUNDS[kind]
    g = brush3.slab(dark, mid, seed=14, focus=(0.52, 0.46), cells=8, kind="burst", reach=0.80, rays={"creature": 0, "mini": 9, "boss": 13}[kind], lift=1.0 if kind == "creature" else 1.2)
    return Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA").resize((N, N), Image.LANCZOS)


def picture(name):
    """The portrait: the head on its ground, a dark edge round it, its shadow, a little light behind."""
    import paint3
    w = CREATURES[name]
    kind = w.get("ground", "creature")
    im, layer, light = ground(kind), cut_out(name), GROUNDS[kind][2]
    im = paint3.glow(im, layer, light, 34, w.get("halo", 0.55))
    im = paint3.cast(im, layer, dark=0.5)
    edge = Image.new("RGBA", (N, N), tuple(int(c * 0.08) for c in light) + (0,))
    edge.putalpha(layer.getchannel("A").filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.2)))
    im.alpha_composite(edge)
    im.alpha_composite(layer)
    return im


def face(name, size=128):
    """A portrait at a size, kept in the painters' cache by the code that makes it."""
    h = hashlib.sha1()
    for f in ("creatures5.py", "faces5.py", "bust3.py", "blocky.py", "sculpt.py", "mat3.py"):
        h.update(open(os.path.join(HERE, f), "rb").read())
    path = os.path.join(CACHE, "creature-%s-%s.png" % (name.replace(" ", ""), h.hexdigest()[:16]))
    if os.path.exists(path):
        im = Image.open(path).convert("RGBA")
    else:
        im = picture(name)
        os.makedirs(CACHE, exist_ok=True)
        im.save(path)
    return im if size == N else im.resize((size, size), Image.LANCZOS)


def small(name, size=48):
    """The portrait for a small place (the rail, a plate, a mark): nearer, so that the eyes still read."""
    x0, y0, side = CREATURES[name].get("near", (46, 46, 420))
    return face(name, N).crop((x0, y0, x0 + side, y0 + side)).resize((size, size), Image.LANCZOS)


def discs(of, name, sizes=(96, 75, 48, 34)):
    """The small picture as a pennant shows it, round, at each size, side by side."""
    im = Image.new("RGBA", (sum(sizes) + 8 * (len(sizes) - 1), max(sizes)), (0, 0, 0, 0))
    x = 0
    for s in sizes:
        m = Image.new("L", (s * 4, s * 4), 0)
        ImageDraw.Draw(m).ellipse([0, 0, s * 4 - 1, s * 4 - 1], fill=255)
        im.paste(of(name, s), (x, max(sizes) - s), m.resize((s, s), Image.LANCZOS))
        x += s + 8
    return im


def sheet(names, out, big=300, cols=5):
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 16)
    cols = min(cols, len(names))
    cw, ch = big + 14, big + 142
    im = Image.new("RGB", (cols * cw + 14, ((len(names) + cols - 1) // cols) * ch + 14), (54, 70, 58))
    d = ImageDraw.Draw(im)
    for i, n in enumerate(names):
        x, y = 14 + (i % cols) * cw, 14 + (i // cols) * ch
        im.paste(face(n, big).convert("RGB"), (x, y))
        r = discs(small, n)
        im.paste(r, (x, y + big + 6), r)
        d.text((x, y + big + 108), n, font=f, fill=(255, 250, 230))
    im.save(out)
    print("wrote", out, len(names))


def beside(names, out):
    """Theirs over ours, small and round, on the two cloths of the rail: is any of ours weaker?"""
    rows = [(F.small, list(F.PEOPLE)[:10], (38, 78, 112)), (small, names, (116, 24, 40))]
    w = 14 + 10 * (96 + 75 + 48 + 34 + 24 + 14)
    im = Image.new("RGB", (w // 2 + 10, 4 * 110 + 10), (30, 30, 30))
    d = ImageDraw.Draw(im)
    y = 0
    for of, ns, cloth in rows:
        for part in (ns[:5], ns[5:10]):
            d.rectangle([0, y, im.width, y + 109], fill=cloth)
            for i, n in enumerate(part):
                r = discs(of, n)
                im.paste(r, (8 + i * 291, y + 7), r)
            y += 110
    im.save(out)
    print("wrote", out)


if __name__ == "__main__":
    args = sys.argv[1:]
    os.makedirs(OUT, exist_ok=True)
    if args and args[0] == "views":
        n = args[1]
        model, atlas, count = bust(n)
        im = Image.new("RGBA", (3 * 400 + 300, 420), (54, 70, 58, 255))
        w = CREATURES[n]
        for i, (az, el) in enumerate(((-27, 7), (0, 4), (40, 14))):
            im.alpha_composite(shot(model, atlas, az=az, el=el, look=(0, w["up"], 2), span=w["span"] + 14, size=400), (i * 400, 10))
        t = Image.fromarray(atlas, "RGBA")
        im.alpha_composite(t.resize((280, int(280 * t.height / t.width)), Image.NEAREST).crop((0, 0, 280, 400)), (1210, 10))
        im.convert("RGB").save(OUT + "creature_views.png")
        print(n, count, "nodes")
    elif args and args[0] == "beside":
        beside([a for a in args[1:] if a in CREATURES] or list(CREATURES), OUT + "creatures_beside.png")
    else:
        sheet([a for a in args if a in CREATURES] or list(CREATURES), OUT + "creatures.png")
