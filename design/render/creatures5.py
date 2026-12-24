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
python3 creatures5.py board <out.png>   both on one picture, all of them
python3 creatures5.py views <name>      one from three sides, with its texture

kit3.py takes face(name) for Face_<Name> (128), small(name) for FaceS_<Name> (48) and FaceR_<Name> (34, round).
"""
import hashlib
import math
import os
import re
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
    **ramp("ashen", "0c1a14", "1c382a", "345c44", "58845c", "8cb082", "c8deb0"),
    **ramp("teal", "0a1e20", "18403c", "2e6656", "58906c", "8ebc88", "c8e4b4"),
    **ramp("fresh", "122c12", "26561e", "44862e", "72b442", "aad86a", "defaa6"),
    **ramp("lobe", "240a1e", "4a1836", "7c2c52", "ac4c6c", "d47e90", "f2b8b8"),
    **ramp("board", "180d0b", "3a2013", "663c1e", "95602c", "c08a48", "e4b97c"),
    **ramp("brass", "2c1408", "5c3410", "946018", "ca9430", "eec864", "fff0b4"),
    **ramp("soot", "06060a", "111218", "20222a", "343842", "525862", "868e96"),
    **ramp("shade", "07060f", "120e22", "231b3a", "3a2e5a", "5a4b82", "8d7fb4"),
    # the void: its hide, its raw flesh, its mist, stone that was a temple's, armour like a beetle's back
    **ramp("vhide", "08051a", "190d36", "331c60", "543494", "8660c6", "c4a8f0"),
    **ramp("vflesh", "14040e", "360a22", "68163c", "a02c58", "d45c80", "f8b2be"),
    **ramp("mist", "1e1840", "443a78", "7a6eb4", "b0a6dc", "ded8f6", "fcfaff"),
    **ramp("marble", "3a3650", "6a6688", "a09cb8", "ceccde", "ecebf4", "ffffff"),
    **ramp("scarab", "04100f", "0a2424", "143f3c", "246258", "469280", "8cccac"),
    **ramp("violet", "4c10a8", "9c3eff", "d49cff", "fbf0ff"),
    **ramp("toxin", "1c4a08", "6cc81c", "c4f850", "faffd0"),
    # the first land's own: a Trork of the shore, chitin, the fen, a coat with moss in it, roots, ivy
    **ramp("tide", "06181f", "0c3640", "175e66", "2e8c8a", "68bcaa", "bce8cc"),
    **ramp("chitin", "04050a", "0a0d18", "141a2c", "232d46", "3e4f70", "86a0bc"),
    **ramp("fen", "052015", "0a4024", "17702f", "38a43c", "82d058", "daf59c"),
    **ramp("reed", "3a3412", "6c661e", "a49a34", "d2c85a", "f0e898", "fffcd6"),
    **ramp("fin", "04161e", "082e38", "0e5058", "1b7c78", "46ac98", "9ee0c0"),
    **ramp("shag", "180c0c", "341c12", "583418", "825224", "b07c3a", "dcb068"),
    **ramp("moss2", "0a1c0c", "173a14", "2c621e", "4f8e2c", "86ba46", "c8e47c"),
    **ramp("horn", "16120f", "322c28", "5a524a", "888074", "b8b0a0", "e8e2d2"),
    **ramp("root", "100908", "281713", "482c1f", "6d492f", "987049", "caa678"),
    **ramp("ivy", "06222a", "0f4448", "206e6a", "469c8e", "8accb2", "dcf6de"),
    **ramp("leaf2", "04181a", "083236", "0e5450", "1a7c6a", "42a886", "9adcac"),
    **ramp("bloom", "2a0a3a", "561a70", "8a32a6", "ba5cce", "e096ea", "fcd8ff"),
    **ramp("ruby", "5a0410", "d0141c", "ff5040", "ffd8c0"),
    **ramp("rose2", "6a0a58", "e02aa8", "ff86da", "fff0fc"),
    **ramp("basalt", "0f0716", "27112e", "451d47", "6a2e60", "964a76", "c67e90"),
    **ramp("shard", "5c1606", "ac420a", "f08c1c", "ffc84e", "ffee9e", "fffdea"),
    **ramp("slag", "050508", "0e0f16", "1b1d28", "2e313e", "4a4e5c", "7c808a"),
    **ramp("gilt", "2c160e", "5c3414", "906020", "c49236", "e8c264", "fcebae"),
    **dict(paint="1fa79c", paintlo="0f6f70"),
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


def combed(seed=0, depth=0.16):
    """Long hair: dark where it leaves the head, pale toward its ends, in slow bands that no two locks share."""
    def f(ctx, v):
        q = ctx.mass.local(ctx.P)
        k = np.floor((q[..., 0] + q[..., 2] * 0.74) / 4.2)
        return v + depth * np.sin(ctx.l[..., 1] * -2.2 + cell_rand(k, seed) * 2.4) * 0.8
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
    ursine(b, "bear", "grizzle", dict(o="amber1", a="amber2", p="void"))
    return b


def ursine(b, coat, ruff, eyes, light=0.0, calm=True):
    """A bear's head and breast in a coat and a paler ruff."""
    fur = lambda bias=0.0, seed=3, dec=(): b.mat(coat, 1.25, bias - 0.16 + light, [pelt(3.6, 9.0, 0.09, seed)], [*dec, bevel(coat + "5", coat + "0", 0.32)])
    pale = lambda bias=0.0, seed=3, dec=(): b.mat(ruff, 1.25, bias - 0.12 + light, [pelt(3.6, 8.0, 0.08, seed)], [*dec, bevel(ruff + "5", ruff + "0", 0.32)])
    b.torso(fur(-0.05, 5), wide=46)

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        for sx in (-1, 1):
            j0 = p.cx - 15 if sx < 0 else p.cx + 3
            p.put(p.h - 20, p.h - 10, j0, j0 + 12, coat + "0", 0.86)
        return p.out
    b.head = b.block(b.chest, (0, 20, 2), (38, 30, 27), fur(0.02, 3, [art]), cut=3, offset=(0, 15, 0), p=2.9)

    def lips(ctx, rgb):
        if ctx.face != "front" or not calm:
            return rgb
        p = Pen(ctx, rgb)
        p.put(5, 9, p.cx - 1, p.cx + 1, coat + "0", 0.92)                      # the line down from the nose, and the mouth's two halves
        p.put(9, 11, p.cx - 6, p.cx + 6, coat + "0", 0.92)
        p.put(8, 9, p.cx - 8, p.cx - 6, coat + "0", 0.92)
        p.put(8, 9, p.cx + 6, p.cx + 8, coat + "0", 0.92)
        return p.out
    snout = b.snout = b.add(b.head, (0, 8.0 if calm else 10.0, 12), (20, 13 if calm else 11, 13), pale(0.06, 8, [lips]), offset=(0, 0, 6), p=2.9)
    b.add(snout, (0, 6.4 if calm else 5.4, 1), (12, 5, 11), pale(0.12, 9), rot=q_axis("x", 10), p=2.8, cast=False)
    b.add(snout, (0, 4.4 if calm else 3.4, 12.2), (11, 6, 4), M3.painted(P, ("void", "void", "noseblack", "coal2", "noselight"), contrast=1.7, bias=-0.12), p=2.3)
    for sx in (1, -1):
        b.eye(b.head, (sx * 9.2, 16.6, 14.2), [".oaaao.", "oaappao", "aapppaa", "oaappao", ".oaaao."] if calm else [".ooooooo.", "oaaaaaaao", "oaapppaao", "oaapppaao", "oaaaaaaao", ".ooooooo."], eyes)
        if calm:
            b.eye(b.head, (sx * 9.2 - 1.0, 17.6, 14.8), ["cc"], dict(c="glint"))
        b.add(b.head, (sx * 9.4, 22.6, 13.4), (13, 5, 4), fur(0.14, 20 + sx), rot=q_axis("z", sx * (3 if calm else 14)), p=2.8)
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


# ---- the goblin works: one head for them all (long ears, a nose like a root, a grin from ear to ear), then what each wears on it
PEEP = [".oooo.", "oyyyyo", "yyppyy", "yyppyy", "oyyyyo", ".oooo."]
WIDE = ["..oooo..", ".oyyyyo.", "oyyyyyyo", "oyyppyyo", "oyyppyyo", "oyyyyyyo", ".oyyyyo.", "..oooo.."]


def over(mat, dec):
    """A material with one more drawing laid over it."""
    def m(ctx):
        res = mat(ctx)
        return (dec(ctx, res[0]), *res[1:])
    m.lit = True
    return m


def goblin(b, key, cloth, eyes=("lamp", PEEP), head=(32, 21, 26), jaw=(29, 10, 25), grin=True, ears=1.0, nose=1.0, light=0.0, droop=0, teeth=8, up=16.4, apart=8.6, spread=11.0):
    """The head a goblin has, on a thin neck and in its clothes; returns its hide, for what else is made of it."""
    warts = M3.spots(P, (key + "0", key + "1", key + "1", key + "2", key + "3"), size=6.0, radius=0.24, density=0.30, seed=4)
    hide = lambda bias=0.0, seed=2, dec=(): b.mat(key, 1.3, bias - 0.13 + light, [mottle(4.5, 0.09, seed)], [*dec, bevel(key + "5", key + "0", 0.24, 0.28)], over=[warts])
    b.torso(cloth, wide=30, neck=hide(-0.2, 5))

    def face(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        y = int(round(6.5 + head[1] - up))                                    # the row the eyes lie on
        for sx in (-1, 1):
            j0 = int(p.cx + sx * apart) - 5
            p.put(y - 5, y + 4, j0, j0 + 10, key + "0", 0.80)
            p.put(y + 4, y + 5, j0 + 1, j0 + 9, key + "4", 0.5)
        return p.out

    def lips(ctx, rgb):
        if ctx.face != "front" or not grin:
            return rgb
        p = Pen(ctx, rgb)
        p.put(1, 6, 3, p.w - 3, "gum0", 0.96)
        p.put(0, 2, 1, 4, "gum0", 0.96)
        p.put(0, 2, p.w - 4, p.w - 1, "gum0", 0.96)
        p.put(6, 7, 3, p.w - 3, key + "5", 0.45)
        return p.out
    b.head = b.add(b.chest, (0, 23, 1), head, hide(0.02, 2, [face]), offset=(0, 6.5 + head[1] / 2, 0), p=2.9)
    b.jaw = b.add(b.head, (0, 0, 1.4), jaw, hide(0.0, 3, [lips]), offset=(0, 3.6, 0), p=2.9)
    if grin:                                                                 # crooked teeth, from above and from below
        rng = np.random.default_rng(teeth)
        ivory = b.mat("bone", 1.15, 0.04)
        for k in range(teeth):
            x = spread * (2.0 * k / (teeth - 1) - 1)
            above = k % 2 == 0
            b.add(b.head, (x, 6.9 if above else 3.2, jaw[2] / 2 + 1.8), (3 if k % 3 else 2, 3 + int(rng.integers(0, 2)), 2), ivory, rot=q_axis("z", float(rng.uniform(-12, 12))), p=2.6, cast=False)
    if nose:
        n = b.add(b.head, (0, up - 0.6, head[2] / 2 - 1), (6 * nose, 6 * nose, 8 * nose), hide(0.08, 8), offset=(0, 0, 4 * nose), rot=q_axis("x", 20), p=2.7)
        b.add(n, (0, -1.0, 7.4 * nose), (8 * nose, 7 * nose, 6 * nose), hide(0.12, 9), rot=q_axis("x", 10), p=2.5)
    if ears:
        for sx in (1, -1):
            r = q_mul(q_axis("z", sx * -(56 + droop)), q_axis("y", sx * -16))
            b.curve(b.head, (sx * (head[0] / 2 - 2), up - 1.0, -2), r, [(w_ * ears, d_, l_ * ears, sx * t_, 0) for w_, d_, l_, t_ in ((9, 4, 5, 0), (12, 4, 6, -5), (9, 4, 5, -6), (6, 3, 5, -6), (3, 3, 4, -6))],
                    [hide(-0.02 + 0.05 * k, 10 + k + sx) for k in range(5)], cast=False)
            b.curve(b.head, (sx * (head[0] / 2 + 0.6), up + 0.4, 0.8), r, [(w_ * ears, 1, l_ * ears, sx * t_, 0) for w_, l_, t_ in ((5, 4, 0), (7, 6, -5), (4, 5, -6), (2, 3, -6))], b.mat("lobe", 1.3, -0.20), cast=False)
    if eyes:
        col, rows = eyes
        for sx in (1, -1):
            b.eye(b.head, (sx * apart, up, head[2] / 2 + 0.6), rows, dict(o=col + "1", y=col + "2", p="void"))
            b.eye(b.head, (sx * apart - 1.6, up + 1.6, head[2] / 2 + 1.2), ["c"], dict(c="glint"))
    return hide


def scrapper(w):
    """The goblin scrapper: the plain goblin, bare of head but for a tuft like dry grass; all eyes and teeth."""
    b = Beast(w)
    hide = goblin(b, "olive", b.mat("rag", 1.35, -0.18, [folds(4.0, 0.18, 5)]), eyes=("lamp", WIDE), up=17.0, apart=9.0)
    for sx in (1, -1):
        b.add(b.head, (sx * 9.0, 23.6, 13.0), (12, 3.4, 4), hide(0.12, 20 + sx), rot=q_axis("z", sx * 14), p=2.8)
    for k, (z, long_, lean) in enumerate(((8, 7, 16), (2, 10, 4), (-4, 10, -10), (-10, 8, -24))):       # the tuft, front to back
        b.curve(b.head, (0, 26, z), q_axis("x", -lean), [(8, 7, long_, 0, 0), (6, 5, 5, 8 if k % 2 else -8, 0), (3, 3, 4, 8 if k % 2 else -8, 0)], b.mat("tuft", 1.4, -0.14, [locks(2.4, 0.16, 30 + k)], [bevel("tuft5", "tuft0", 0.3)]))
    b.add(b.head, (-9.5, 25.4, 4), (9, 5, 11), b.mat("cream", 1.2, -0.10, [folds(2.4, 0.14, 7)]), rot=q_axis("z", 12), p=3.0)      # a rag tied over one ear
    return b


def pot(b, y, wide, high, iron, legs=True):
    """A cooking pot worn upside down: its rim at the brow, its belly, and the three feet it stood on, in the air."""
    b.add(b.head, (0, y, 0), (wide + 4, 4, wide - 1), iron(0.12, 6), p=4.0)
    n = b.block(b.head, (0, y + 1, 0), (wide, high, wide - 5), iron(0.0, 4), cut=3, offset=(0, high / 2, 0), p=2.6)
    if legs:
        for x, z in ((-9, 7), (9, 7), (0, -9)):
            b.curve(b.head, (x, y + high, z), q_mul(q_axis("z", -x * 1.4), q_axis("x", z * 1.2)), [(6, 6, 5, 0, 0), (4, 4, 4, 0, 0)], iron(0.12, 9))
    return n


def mace(w):
    """The goblin mace: the big one, a heavy jaw thrust out under a cooking pot, the pot's three feet in the air like horns."""
    b = Beast(w)
    iron = lambda bias=0.0, seed=4, dec=(): b.mat("soot", 1.5, bias - 0.36, [mottle(3.0, 0.13, seed)], [*dec, bevel("soot5", "soot0", 0.60)],
                                                   over=[M3.spots(P, ("coat0", "coat1", "coat3", "orange2", "orange3"), size=6.0, radius=0.34, density=0.26, seed=6)])
    hide = goblin(b, "ashen", b.mat("hide", 1.35, -0.20, [folds(4.0, 0.16, 5)]), eyes=("coalfire", [".oooooo.", "oyyppyyo", "yyyppyyy", "oyyyyyyo", ".oooooo."]), head=(34, 21, 27), jaw=(37, 13, 30), nose=1.1, teeth=6, up=16.0, apart=9.0, ears=0.9)
    ivory = b.mat("bone", 1.15, 0.08)
    for sx in (1, -1):                                                       # two teeth of the lower jaw that stand past the lip
        b.curve(b.head, (sx * 12.5, 6.0, 16.6), q_axis("z", sx * -8), [(5, 5, 5, 0, 0), (4, 4, 4, sx * 4, 0), (2, 2, 3, sx * 4, 0)], ivory, cast=False)
        b.add(b.head, (sx * 9.0, 21.6, 14.0), (13, 4, 5), hide(0.10, 20 + sx), rot=q_axis("z", sx * 12), p=2.8)
    pot(b, 23.6, 36, 14, iron)
    for sx in (1, -1):                                                       # the pot's handle, down past the ears and under the chin
        b.add(b.head, (sx * 19.6, 27.5, 7), (3, 7, 7), iron(0.16, 10), p=3.0, cast=False)
        b.add(b.head, (sx * 19.4, 11, 8), (2, 28, 2.6), iron(0.20, 11), p=4.0, cast=False)
    b.add(b.head, (0, -3.0, 8), (39, 2, 2.6), iron(0.20, 12), p=4.0, cast=False)
    for sx in (1, -1):
        b.add(b.chest, (sx * 21, 14, 0), (17, 9, 25), iron(0.0, 9 + sx), offset=(sx * 1, 2, 0), rot=q_axis("z", sx * -14), p=2.8)
    return b


def goggles(b, y, apart, lens, frame, z=14.0, big=13):
    """Two round glasses in brass, a strap behind."""
    for sx in (1, -1):
        b.add(b.head, (sx * apart, y, z), (big + 3, big + 3, 5), round_side(frame), p=2.6, cast=False)
        glass = ["...ddddd...", ".ddllllldd.", ".dlccllllld", "ddlcclllllm", "dllllllllmm", "dlllllllmmm", "dllllllmmmm", "ddllllmmmmd", ".dllmmmmmd.", ".ddmmmmmdd.", "...ddddd..."]
        b.eye(b.head, (sx * apart, y, z + 2.8), glass, dict(d=lens + "0", l=lens + "1", m=lens + "2", c=lens + "3"))
    b.add(b.head, (0, y, z - 0.6), (6, 4, 4), frame, p=4.0, cast=False)
    b.add(b.head, (0, y, -0.5), (34.4, 5, 28), b.mat("hide", 1.3, -0.14), p=5.0, cast=False)


def round_side(mat):
    """A box whose front is cut to a round, its sides kept: a rim."""
    def m(ctx):
        res = mat(ctx)
        if ctx.face != "front":
            return res[0], np.zeros((ctx.h, ctx.w), np.float32)
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        r = np.hypot((j + 0.5 - ctx.w / 2) / (ctx.w / 2), (i + 0.5 - ctx.h / 2) / (ctx.h / 2))
        return res[0], (r <= 1.04).astype(np.float32)
    m.lit = True
    return m


def lobber(w):
    """The goblin lobber: ochre, a leather cap, round glasses with the fire of its fuse in them, a bomb at its cheek."""
    b = Beast(w)
    goblin(b, "ochre", b.mat("wine", 1.35, -0.20, [folds(4.0, 0.18, 5)]), eyes=None, up=16.6, apart=8.8, nose=0.95)
    brass = b.mat("brass", 1.5, -0.06, [], [bevel("brass5", "brass0", 0.5)])
    goggles(b, 17.2, 8.6, "coalfire", brass)
    leather = lambda bias=0.0, seed=4: b.mat("hide", 1.45, bias - 0.16, [mottle(4.0, 0.10, seed)], [bevel("hide5", "hide0", 0.45)])
    b.block(b.head, (0, 24, -0.5), (35, 10, 29), leather(0.0, 4), cut=2, offset=(0, 3, 0), p=2.7)
    b.add(b.head, (0, 28, 0), (5, 9, 30), leather(0.10, 6), offset=(0, 1.6, 0), p=4.0, cast=False)
    for sx in (1, -1):
        b.add(b.head, (sx * 16.6, 14, 1), (3, 18, 13), leather(0.04, 7), offset=(0, 0, 0), p=3.6)
    for k, (x, a) in enumerate(((-4, -160), (2, 178), (7, 160))):              # white hair out of the cap's top
        b.spike(b.head, (x, 31, -4), a, [(7, 7, 6), (5, 5, 5, 8 - 8 * k), (3, 3, 4)], b.mat("tuft", 1.4, -0.10, [locks(2.4, 0.16, 30 + k)], [bevel("tuft5", "tuft0", 0.3)]), lean=-10)
    # the bomb, its fuse lit
    ball = b.block(b.chest, (17.5, 17, 15), (17, 17, 17), b.mat("soot", 1.8, -0.14, [], [bevel("soot5", "soot0", 0.5)]), cut=(2, 4), offset=(0, 5, 0), p=2.2)
    b.add(ball, (1, 13.4, 0), (7, 4, 7), brass, p=3.4)
    fuse = b.curve(ball, (1, 15, 1), q_axis("z", -20), [(2, 2, 4, 0, 0), (2, 2, 4, -24, 0)], b.mat("cream", 1.2, 0.0), cast=False)
    b.eye(fuse, (0, 5.0, 3.0), ["..o..o.", "o.oyo..", ".oyyyo.", "oyycyyo", ".oyyyo.", "..oyo.o", ".o..o.."], dict(o="coalfire1", y="coalfire2", c="coalfire3"))
    return b


def guardian(w):
    """The goblin guardian: a helm knocked together from a door, planks and iron straps, two eyes in its slot, ears out at the sides."""
    b = Beast(w)

    def planks(ctx, rgb):
        if ctx.face in ("top", "bottom"):
            return rgb
        p = Pen(ctx, rgb)
        for j in range(0, p.w, 7):
            p.put(0, p.h, j, j + 1, "board0", 0.85)
            p.put(0, p.h, j + 1, j + 2, "board5", 0.30)
        rng = np.random.default_rng(p.w)
        for _ in range(5):                                                   # knots and cracks
            i, j = int(rng.integers(3, max(4, p.h - 6))), int(rng.integers(2, p.w - 3))
            p.put(i, i + 4, j, j + 1, "board0", 0.6)
        return p.out
    wood = lambda bias=0.0, seed=4, dec=(): b.mat("board", 1.45, bias - 0.12, [mottle(3.4, 0.08, seed), locks(2.2, 0.06, seed, 0.3)], [*dec, bevel("board5", "board0", 0.45)])
    iron = lambda bias=0.0, seed=4, dec=(): b.mat("iron", 1.6, bias - 0.12, [mottle(3.0, 0.13, seed)], [*dec, bevel("iron5", "iron0", 0.60)])
    hide = goblin(b, "olive", b.mat("coat", 1.35, -0.20, [folds(4.0, 0.16, 5)]), eyes=None, grin=False, up=17.0, nose=0, ears=1.05, light=-0.02)

    def slot(ctx, rgb):
        rgb = planks(ctx, rgb)
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        p.put(10, 19, 4, p.w - 4, "void", 0.98)
        return p.out
    b.add(b.head, (0, 0, 0.6), (37, 31, 31), wood(0.0, 4, [slot]), offset=(0, 15.0, 0), p=3.6)

    def studs(ctx, rgb):
        if ctx.face in ("top", "bottom") and ctx.w < 20:
            return rgb
        p = Pen(ctx, rgb)
        if p.w >= p.h:
            for j in range(3, p.w - 1, 6):
                p.put(p.h // 2 - 1, p.h // 2 + 1, j, j + 2, "iron5", 0.9)
        else:
            for i in range(3, p.h - 1, 6):
                p.put(i, i + 2, p.w // 2 - 1, p.w // 2 + 1, "iron5", 0.9)
        return p.out
    b.add(b.head, (0, 27.6, 0.6), (39, 5, 33), iron(0.10, 5, [studs]), p=4.0)
    b.add(b.head, (0, 3.4, 0.6), (39, 5, 33), iron(0.02, 6, [studs]), p=4.0)
    b.add(b.head, (0, 10.6, 16.8), (6, 13, 2.4), iron(0.12, 7, [studs]), p=4.0, cast=False)              # the strap down its middle, and a hinge over one brow
    b.add(b.head, (0, 21.8, 16.6), (35, 2.6, 2.6), iron(0.16, 8), p=4.0)
    b.add(b.head, (0, 11.0, 16.6), (35, 2.2, 2.2), iron(0.06, 9), p=4.0, cast=False)
    for sx in (1, -1):
        b.eye(b.head, (sx * 8.4, 16.2, 16.9), [".oooooo.", "oyyyyyyo", "yyyppyyy", "yyyppyyy", "oyyyyyyo", ".oooooo."], dict(o="lamp1", y="lamp2", p="void"))
    top = b.add(b.head, (0, 30.5, 0), (30, 4, 24), wood(0.06, 9, [planks]), offset=(0, 1.6, 0), p=3.4)
    b.add(top, (-7, 3.4, 4), (7, 6, 7), b.mat("cream", 1.25, -0.02), offset=(0, 2.4, 0), p=2.6)             # a stub of candle on it
    b.eye(top, (-7, 12.4, 4.6), ["..y..", ".yy..", ".yyy.", "oycyo", "oycyo", ".ooo."], dict(o="coalfire1", y="coalfire2", c="coalfire3"))
    for sx in (1, -1):
        b.add(b.chest, (sx * 20, 14, 0), (16, 9, 24), wood(-0.04, 9 + sx), offset=(sx * 1, 2, 0), rot=q_axis("z", sx * -14), p=2.8)
    return b


def miner(w):
    """The goblin miner: a dented iron hat with a lamp on its front that lights its nose, a grey beard, soot on its cheeks."""
    b = Beast(w)

    def smudge(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        for i, j, n in ((13, 1, 5), (14, 3, 6), (15, 2, 4), (12, 26, 5), (13, 25, 6)):
            p.put(i, i + 1, j, j + n, "soot0", 0.55)
        return p.out
    hide = goblin(b, "teal", b.mat("coat", 1.35, -0.20, [folds(4.0, 0.16, 5)]), eyes=("lamp", PEEP), up=15.6, apart=8.6, grin=False, nose=1.1)
    b.head.mass.material = M3.painted(P, K6("teal"), contrast=1.3, bias=-0.13, values=[mottle(4.5, 0.09, 2)], decorate=[smudge, bevel("teal5", "teal0", 0.24, 0.28)])
    grey = lambda bias=0.0, seed=3: b.mat("silver", 1.45, bias - 0.30, [locks(2.6, 0.16, seed, 0.9)], [bevel("silver5", "silver0", 0.3)])
    for k, (x, long_, lean) in enumerate(((-12, 12, 8), (-6.5, 16, 4), (0, 19, 0), (6.5, 16, -4), (12, 12, -8))):       # the beard, in five locks
        b.add(b.head, (x, 6.5, 14.2), (8, long_, 5), ragged(grey(0.02 + 0.05 * (k % 2), 20 + k), depth=4, seed=40 + k), offset=(0, -long_ / 2 + 2, 0), rot=q_mul(q_axis("z", lean), q_axis("x", -6)), p=2.8)
    for sx in (1, -1):
        b.add(b.head, (sx * 15.4, 9, 3), (4, 15, 18), ragged(grey(-0.06, 30 + sx), depth=4, seed=50 + sx), p=3.6)
        b.add(b.head, (sx * 6.0, 9.0, 16.4), (12, 5, 4), grey(0.14, 32 + sx), rot=q_axis("z", sx * -13), p=2.6)           # and the moustache over it
        b.add(b.head, (sx * 8.6, 21.2, 13.4), (11, 3.4, 4), grey(0.12, 34 + sx), rot=q_axis("z", sx * 8), p=2.8)
    iron = lambda bias=0.0, seed=4, dec=(): b.mat("iron", 1.65, bias - 0.22, [mottle(3.0, 0.14, seed)], [*dec, bevel("iron5", "iron0", 0.60)])
    b.add(b.head, (0, 24.2, 1.5), (42, 3, 38), iron(0.08, 6), rot=q_axis("x", 4), p=5.0)
    b.block(b.head, (0, 25, 0), (34, 11, 29), iron(0.0, 4), cut=(2, 4), offset=(0, 5, 0), p=2.5)
    b.add(b.head, (0, 31, 0), (5, 12, 31), iron(0.12, 7), p=3.4, cast=False)
    lamp = b.add(b.head, (0, 30, 16.6), (13, 13, 5), b.mat("brass", 1.5, -0.10, [], [bevel("brass5", "brass0", 0.5)]), p=2.8)
    b.add(lamp, (0, 7.4, -0.6), (6, 3, 4), b.mat("brass", 1.5, -0.02), p=3.0, cast=False)
    b.eye(lamp, (0, 0, 3.0), ["..yyyyy..", ".yyllllyy", "yylllllly", "yllccclly", "yllccclly", "yllccclly", "yylllllyy", ".yyyyyyy.", "..yyyyy.."], dict(y="lamp1", l="lamp2", c="lamp3"))
    b.sc.glow(lamp, (0, -3, 8), P["lamp2"], 15.0, 0.55)
    return b


def thief(w):
    """The goblin thief: a hood the colour of night, a cloth over its nose, two sly green eyes, and somebody's potion."""
    b = Beast(w)
    dusk = lambda bias=0.0, seed=3, dec=(): b.mat("shade", 1.55, bias - 0.20, [folds(3.6, 0.18, seed), mottle(4.0, 0.06, seed)], [*dec, bevel("shade5", "shade0", 0.40)])
    goblin(b, "olive", dusk(-0.02, 5), eyes=None, up=17.4, apart=8.6, grin=False, nose=0, light=-0.10)
    b.add(b.head, (0, 17.6, 12.9), (31, 11, 1), drawn(["k"], dict(k="void")), p=8.0, cast=False)
    for sx in (1, -1):                                                       # two slits, their inner ends low
        b.eye(b.head, (sx * 8.4, 17.6, 14.2), ["..oooooooo", ".oyyyyyyyy", "oyyyppyyyy", "yyyyppyyyo", ".oyyyyyoo."] if sx < 0 else ["oooooooo..", "yyyyyyyyo.", "yyyyppyyyo", "oyyyppyyyy", ".ooyyyyyo."],
              dict(o="hex1", y="hex2", p="void"), rot=q_axis("z", sx * 13))
        b.eye(b.head, (sx * 8.4 - 2.4, 18.6, 14.9), ["c"], dict(c="hex3"))
    cloth = lambda bias=0.0, seed=3: b.mat("wine", 1.45, bias - 0.34, [folds(3.0, 0.20, seed)], [bevel("wine5", "wine0", 0.32)])
    b.add(b.head, (0, 6.0, 1.2), (33.4, 13, 28.4), ragged(cloth(0.0, 6), depth=3, seed=8), offset=(0, -0.6, 0), p=3.0)
    b.add(b.head, (0, 9.8, 16.4), (11, 7, 7), cloth(0.10, 7), rot=q_axis("x", 14), p=2.5)                          # its nose under the cloth
    for sx in (1, -1):
        b.add(b.head, (sx * 8.8, 23.0, 14.0), (13, 4, 4), dusk(0.06, 20 + sx), rot=q_axis("z", sx * 13), p=2.8)
    b.block(b.head, (0, 21.5, -1), (37, 12, 32), dusk(0.02, 4), cut=3, offset=(0, 4.5, 0), p=2.6)
    b.add(b.head, (0, 24.4, 13.4), (36, 6, 8), dusk(0.12, 6), rot=q_axis("x", 10), p=2.8)
    n = b.curve(b.head, (4, 31, -4), q_mul(q_axis("z", -24), q_axis("x", -12)), [(24, 22, 7, 0, 0), (17, 15, 7, -22, 0), (11, 10, 7, -28, 0), (6, 6, 7, -28, 0)], [dusk(0.04 + 0.03 * k, 8 + k) for k in range(4)])
    b.add(n, (0, 8, 0), (5, 5, 5), b.mat("gold", 1.5, 0.0), p=2.4, cast=False)                                  # a coin sewn to its tip
    for sx in (1, -1):
        b.add(b.head, (sx * 17.6, 17, -5), (4, 22, 22), ragged(dusk(0.02, 12 + sx), depth=4, seed=14 + sx), offset=(0, -2, 0), p=3.4)
    # the potion it took
    glass = M3.painted(P, ("quill1", "quill2", "quill3", "quill4", "quill5"), contrast=1.5, bias=0.0, gloss="glint", gloss_size=(0.16, 0.3))
    flask = b.block(b.chest, (18, 14, 17), (13, 12, 11), glass, cut=2, offset=(0, 6, 0), p=2.4)
    b.add(flask, (0, 13.6, 0), (6, 5, 6), M3.painted(P, ("azure2", "azure3", "azure4", "azure5"), contrast=1.4), p=3.0, cast=False)
    b.add(flask, (0, 17.0, 0), (5, 4, 5), b.mat("hide", 1.3, 0.02), p=3.0, cast=False)
    return b


def burner(w):
    """The goblin burner: an iron mask full of holes with a fire behind it, a spout for a mouth, a flame out of the pipe at its back."""
    b = Beast(w)
    iron = lambda bias=0.0, seed=4, dec=(): b.mat("iron", 1.65, bias - 0.20, [mottle(3.0, 0.14, seed)], [*dec, bevel("iron5", "iron0", 0.60)],
                                                   over=[M3.spots(P, ("soot0", "soot0", "soot1", "soot2"), size=8.0, radius=0.34, density=0.40, seed=5)])
    goblin(b, "olive", b.mat("wine", 1.35, -0.22, [folds(4.0, 0.18, 5)]), eyes=None, grin=False, nose=0, up=16.0, light=-0.06, ears=0.95)

    def holes(ctx, rgb):
        if ctx.face not in ("front", "left"):
            return rgb
        p = Pen(ctx, rgb)
        for a, i in enumerate(range(3, p.h - 3, 4)):
            for j in range(3 + 2 * (a % 2), p.w - 3, 4):
                near = math.hypot(i - p.h * 0.45, j - p.w * 0.5) / 18.0 if ctx.face == "front" else 1.0
                p.put(i, i + 2, j, j + 2, "coalfire2" if near < 0.62 else "coalfire1" if near < 0.95 else "coalfire0", 0.95, 1.0, False)
                p.put(i + 2, i + 3, j, j + 2, "iron5", 0.5)
        return p.out
    b.block(b.head, (0, 0, 0.4), (34, 28, 30), iron(-0.04, 4, [holes]), cut=2, offset=(0, 13.0, 0), p=2.7)
    b.add(b.head, (0, 26.0, 16.2), (31, 3, 3), iron(0.18, 6), p=3.6)
    hood = lambda bias=0.0, seed=3: b.mat("quill", 1.5, bias - 0.36, [folds(3.6, 0.20, seed)], [bevel("quill4", "quill0", 0.35)])
    b.block(b.head, (0, 28.4, -1), (39, 8, 33), hood(0.04, 5), cut=2, offset=(0, 1.0, 0), p=2.6)
    b.add(b.head, (0, 28.0, 14.6), (37, 5, 6), hood(0.14, 6), p=2.8)
    for sx in (1, -1):
        b.add(b.head, (sx * 18.6, 29, 2), (4, 33, 27), ragged(hood(0.02, 7 + sx), depth=5, seed=7 + sx), offset=(0, -15, 0), rot=q_axis("z", sx * 3), p=3.4)
        b.add(b.head, (sx * 17.8, 28, 15), (5, 27, 5), ragged(hood(0.12, 9 + sx), depth=5, seed=9 + sx), offset=(0, -12, 0), rot=q_axis("z", sx * 6), p=2.8)
    for sx in (1, -1):
        b.eye(b.head, (sx * 8.6, 17.0, 15.7), ["..kkkkkkk..", ".kkkkkkkkk.", "kkkkkkkkkkk", "kkkkkkkkkkk", "kkkkkkkkkkk", "kkkkkkkkkkk", "kkkkkkkkkkk", "kkkkkkkkkkk", "kkkkkkkkkkk", ".kkkkkkkkk.", "..kkkkkkk.."], dict(k="soot0"), glow=False)
        b.eye(b.head, (sx * 8.6, 17.0, 16.4), ["..ooooo..", ".oyyyyyo.", "oyyyyyyyo", "oyycccyyo", "oyycccyyo", "oyyyyyyyo", ".oyyyyyo.", "..ooooo.."], dict(o="coalfire1", y="coalfire2", c="coalfire3"))
    brass = lambda bias=0.0, dec=(): b.mat("brass", 1.5, bias - 0.20, [], [*dec, bevel("brass5", "brass0", 0.5)])

    def grille(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        p.put(2, p.h - 2, 2, p.w - 2, "soot0", 0.95)
        for j in range(3, p.w - 2, 3):
            p.put(2, p.h - 2, j, j + 1, "coalfire1", 0.95, 1.0, False)
        return p.out
    spout = b.add(b.head, (0, 4.6, 15), (15, 11, 7), brass(0.0), offset=(0, 0, 2.4), p=2.8)
    b.add(spout, (0, 0, 7.0), (12, 9, 4), brass(0.12, [grille]), p=2.8)
    hose = b.mat("soot", 1.6, -0.12, [M3.scales(size=3.0, depth=0.16, axis=1)])
    for sx in (1, -1):                                                       # a hose from each side of the spout, down to its back
        b.curve(b.head, (sx * 7, 4, 17), q_mul(q_axis("z", sx * -112), q_axis("y", sx * 30)), [(6, 6, 8, 0, 0), (6, 6, 7, sx * -26, 0), (6, 6, 9, sx * -24, 0)], hose, cast=False)
    pipe = b.add(b.head, (-8, 32, 2), (9, 8, 9), iron(0.06, 9), offset=(0, 3, 0), rot=q_axis("z", 6), p=3.2)
    b.add(pipe, (0, 6.6, 0), (11, 3, 11), iron(0.16, 10), p=3.4)
    b.eye(pipe, (0, 13.0, 3.0), ["....o....", "...oo....", "..oyo..o.", ".ooyyo.o.", "ooyyyyoo.", "oyyccyyyo", "oyycccyyo", ".oyyccyo.", "..ooooo.."], dict(o="coalfire1", y="coalfire2", c="coalfire3"))
    return b


def bearer(w):
    """The goblin that carries the food: a cook's tall white cap, a red cloth at its neck, round worried eyes, a leg of meat in the cap's band."""
    b = Beast(w)
    hide = goblin(b, "fresh", b.mat("cream", 1.3, -0.14, [folds(4.0, 0.16, 5)]), eyes=("lamp", WIDE), up=16.4, apart=9.0, grin=False, droop=26, light=-0.02)

    def lip(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        for j in range(-8, 9):                                                # a mouth that wavers, two teeth on the lip
            i = 3 + int(round(1.2 * math.sin(j * 1.15)))
            p.put(i, i + 2, p.cx + j, p.cx + j + 1, "gum0", 0.95)
        return p.out
    b.jaw.mass.material = M3.painted(P, K6("fresh"), contrast=1.3, bias=-0.13, values=[mottle(4.5, 0.09, 3)], decorate=[lip, bevel("fresh5", "fresh0", 0.24, 0.28)])
    for x in (-3.5, 3.0):
        b.add(b.head, (x, 5.0, 14.8), (3, 4, 2), b.mat("bone", 1.15, 0.08), p=2.6, cast=False)
    for sx in (1, -1):                                                       # brows that rise to the middle
        b.add(b.head, (sx * 9.0, 23.2, 13.4), (11, 3, 4), hide(0.14, 20 + sx), rot=q_axis("z", sx * -16), p=2.8)
    white = lambda bias=0.0, seed=4: b.mat("cream", 1.3, bias + 0.02, [folds(3.4, 0.13, seed)], [bevel("cream5", "cream1", 0.4, 0.3)])
    b.add(b.head, (0, 25.6, 0), (34, 8, 28), white(-0.08, 4), offset=(0, 2, 0), p=3.8)
    for k, (x, y, z, wx, wy, tilt) in enumerate(((-11, 37, 3, 20, 15, 14), (10, 37, 2, 20, 15, -12), (0, 41, 6, 22, 16, 2), (0, 40, -8, 28, 16, 0))):        # the cap's puffs
        b.block(b.head, (x, y, z), (wx, wy, 18), white(0.02 + 0.02 * k, 6 + k), cut=3, rot=q_axis("z", tilt), p=2.3)
    leg = b.curve(b.head, (13, 25, 12), q_mul(q_axis("z", -34), q_axis("x", -8)), [(3, 3, 6, 0, 0), (7, 6, 5, 0, 0), (10, 9, 7, 0, 0), (7, 7, 4, 0, 0)],
                  [b.mat("bone", 1.2, 0.10), b.mat("ember", 1.4, -0.30, [mottle(3.0, 0.12, 5)]), b.mat("ember", 1.4, -0.26, [mottle(3.0, 0.12, 6)]), b.mat("ember", 1.4, -0.20)], cast=False)
    b.add(b.chest, (0, 19, 3), (31, 7, 25), b.mat("quill", 1.4, -0.20, [folds(3.0, 0.18, 8)], [bevel("quill5", "quill0", 0.35)]), offset=(0, 1, 0), rot=q_axis("x", 5), p=2.6)
    knot = b.add(b.chest, (4, 18, 17), (8, 7, 5), b.mat("quill", 1.4, -0.10, [folds(2.4, 0.18, 9)]), p=2.5)
    b.add(knot, (3, -3, 0), (7, 13, 3), b.mat("quill", 1.4, -0.16, [folds(2.4, 0.18, 10)]), offset=(0, -5, 0), rot=q_axis("z", 18), p=3.0)
    return b


def toad(w):
    """The magma toad: all mouth, two eyes on top of it, a hide of dark stone with fire in its cracks, a throat that glows, a horn of amber."""
    b = Beast(w)
    stone = lambda bias=0.0, seed=2, dec=(), crack=10.0: b.mat("basalt", 1.4, bias - 0.24, [mottle(4.0, 0.12, seed)], [*dec, bevel("basalt5", "basalt0", 0.40, 0.3)],
                                                               over=[M3.spots(P, ("basalt0", "basalt0", "basalt1", "basalt2"), size=6.0, radius=0.34, density=0.40, seed=seed), M3.cracks(P, "coalfire1", size=crack, width=0.42, seed=seed)])
    b.chest = b.add(b.root, (0, 0, -8), (54, 26, 28), stone(-0.10, 5), offset=(0, 13, 0), p=2.8)
    for sx in (1, -1):
        b.add(b.chest, (sx * 27, 8, 6), (16, 22, 22), stone(-0.04, 6 + sx), rot=q_axis("z", sx * -12), p=2.6)
    b.head = b.block(b.chest, (0, 20, 11), (48, 15, 36), stone(0.04, 3), cut=(2, 5), offset=(0, 7, 0), p=2.5)
    pouch = M3.painted(P, ("coalfire0", "coalfire1", "shard1", "shard2", "shard3"), contrast=1.25, bias=0.02, values=[mottle(5.0, 0.08, 4)], decorate=[bevel("shard4", "coalfire0", 0.25, 0.4)])
    throat = b.block(b.head, (0, -9, 3), (40, 18, 32), pouch, cut=(3, 7), offset=(0, -2, 0), p=2.2)
    b.block(b.head, (0, -4.6, 1), (50, 9, 38), stone(0.0, 4), cut=(2, 3), offset=(0, 0, 0), p=2.7)
    b.add(b.head, (0, 0.4, 0.8), (47, 2, 36.6), M3.painted(P, ("coalfire1", "coalfire2", "coalfire2"), contrast=1.0), p=6.0, cast=False, glow=True)          # the line of the mouth, lit from inside
    ivory = b.mat("bone", 1.15, 0.10)
    for x, up in ((-19, 1), (-12, 0), (-4.5, 1), (4.5, 0), (12, 1), (19, 0)):
        b.add(b.head, (x, 1.8 if up else -0.4, 19.4), (3, 4, 2), ivory, p=2.6, cast=False)
    for sx in (1, -1):
        for k in range(2):
            b.add(b.head, (sx * 24.8, 0.8, 10 - 10 * k), (2, 4, 3), ivory, p=2.6, cast=False)
        dome = b.block(b.head, (sx * 14.0, 13, 6), (18, 17, 18), stone(0.10, 8 + sx, crack=16.0), cut=(2, 5), offset=(0, 3, 0), p=2.2)
        b.eye(dome, (0, 3.6, 9.8), ["...ooooooo...", ".ooyyyyyyyoo.", "oyyyyyyyyyyyo", "yyppppppppyyy", "yppppppppppyy", "yyppppppppyyy", "oyyyyyyyyyyyo", ".oyyyyyyyyyo.", "...ooooooo..."], dict(o="lamp1", y="lamp2", p="void"))
        b.eye(dome, (-3.0, 6.4, 10.4), ["ccc"], dict(c="glint"))
        b.add(dome, (0, 10.4, 3.0), (17, 4, 17), stone(0.02, 12 + sx, crack=30.0), p=2.8)
        b.eye(b.head, (sx * 5.0, 5.4, 18.6), ["oo", "oo"], dict(o="coalfire1"))
    shard = lambda bias=0.0: M3.painted(P, ("shard0", "shard1", "shard1", "shard2", "shard2", "shard3"), contrast=1.6, bias=bias - 0.20, values=[M3.plates(size=5.0, bevel=0.16, line=0.0, seed=4)], decorate=[bevel("shard5", "shard0", 0.75, 0.5)])
    b.curve(b.head, (0, 9, 13), q_axis("x", 20), [(11, 10, 8, 0, 0), (8, 8, 7, 0, -4), (5, 5, 6, 0, -4), (2, 3, 4, 0, -4)], shard(0.08), cast=False)
    for x, z, turn, big in ((-24, -8, 34, 1.0), (24, -8, -34, 1.0), (-8, -14, 9, 1.3), (8, -14, -11, 1.15)):
        b.curve(b.head, (x, 12, z), q_mul(q_axis("z", turn), q_axis("x", -10)), [(9 * big, 8 * big, 9 * big, 0, 0), (7 * big, 6 * big, 7 * big, 0, 0), (4 * big, 4 * big, 6 * big, 0, 0)], shard(0.02), cast=False)
    b.sc.glow(throat, (0, 6, 20), P["coalfire1"], 11.0, 0.35)
    return b


def golem(w):
    """The firesteel golem: a head of black iron with the forge still lit in it: two slits white with heat, seams that glow, horns that end in embers."""
    b = Beast(w)
    slag = lambda bias=0.0, seed=2, crack=9.0, dec=(), wide=0.5: b.mat("slag", 1.6, bias - 0.34, [M3.plates(size=7.0, bevel=0.20, line=0.10, seed=seed)], [*dec, bevel("slag5", "slag0", 0.65, 0.3)],
                                                                       over=[M3.cracks(P, "coalfire1", size=crack, width=wide, seed=seed)])
    b.torso(slag(-0.06, 5), wide=46)
    hot = lambda *keys: M3.painted(P, keys, contrast=1.0, bias=0.1)
    b.head = b.block(b.chest, (0, 21, 1), (33, 25, 29), slag(0.0, 3), cut=2, offset=(0, 20, 0), p=3.2)
    b.add(b.head, (0, 7.4, 1), (31, 3, 29), hot("coalfire1", "coalfire2", "coalfire2"), p=6.0, cast=False, glow=True)              # the seam its jaw hangs by
    jaw = b.block(b.head, (0, 2.4, 2.4), (35, 9, 31), slag(0.04, 4, 11.0), cut=2, offset=(0, 0, 0), p=3.2)
    for x in (-11, -3.7, 3.7, 11):                                              # teeth of iron, over the glow
        b.add(jaw, (x, 5.4, 14.6), (5, 5, 3), slag(0.16, 6, 40.0), p=3.0, cast=False)
    for sx in (1, -1):
        b.add(b.head, (sx * 8.8, 19.0, 14.4), (15, 11, 2), b.mat("soot", 1.0, -0.6), rot=q_axis("z", sx * 13), p=6.0, cast=False)
        b.eye(b.head, (sx * 9.0, 18.6, 16.4), ["oooooooo...", "yyyyyyyyoo.", "ccccccyyyyo", "cccccccyyyo", "yccccccyyyo", ".yyyyyyyoo."] if sx > 0 else ["...oooooooo", ".ooyyyyyyyy", "oyyyycccccc", "oyyyccccccc", "oyyyccccccy", ".ooyyyyyyy."], dict(o="coalfire1", y="coalfire2", c="coalfire3"), rot=q_axis("z", sx * 13))
        b.add(b.head, (sx * 8.8, 26.4, 13.6), (19, 6, 8), slag(0.18, 7 + sx, 30.0), rot=q_axis("z", sx * 15), p=3.0)
        b.add(b.head, (sx * 14.4, 13.0, 12.6), (8, 13, 7), slag(0.08, 9 + sx, 14.0), rot=q_mul(q_axis("z", sx * -8), q_axis("y", sx * 16)), p=3.0)             # the cheeks, plates of their own
        b.curve(b.head, (sx * 14.0, 28, -2), q_mul(q_axis("z", sx * -42), q_axis("x", -6)), [(11, 11, 8, 0, 0), (10, 9, 8, sx * 20, 0), (7, 7, 8, sx * 18, 0), (5, 5, 6, sx * 10, 0)],
                [slag(0.10, 12, 12.0), slag(0.12, 13, 9.0), M3.painted(P, ("slag1", "slag2", "coalfire0", "coalfire1"), contrast=1.6, bias=0.10), M3.painted(P, ("coalfire0", "coalfire1", "coalfire2", "coalfire3"), contrast=1.4, bias=0.16)])
        b.block(b.chest, (sx * 25, 13, 0), (22, 17, 27), slag(0.06, 15 + sx, 9.0), cut=3, offset=(sx * 1, 2, 0), rot=q_axis("z", sx * -12), p=2.8)
    b.add(b.head, (0, 32.4, 1), (8, 7, 27), slag(0.16, 11, 14.0), p=3.2)                                                 # a ridge from the brow back
    b.add(b.head, (0, 13.4, 15.6), (5, 11, 5), slag(0.16, 10, 40.0), p=3.0)
    b.sc.glow(b.head, (0, 7, 18), P["coalfire1"], 10.0, 0.35)
    for sx in (1, -1):
        b.sc.glow(b.head, (sx * 9, 17, 18), P["coalfire1"], 7.0, 0.30)
    return b


FORK = ["m.h.h.d", "m.h.h.d", "m.h.h.d", "m.h.h.d", "mhhhhmd", ".mhhmd.", "..mmd..", "..mmd..", "..mmd.."]


def feastmaster(w):
    """The Feastmaster: a goblin as wide as three, jowls, a beard in braids, sea-green paint, a crown whose points are forks."""
    b = Beast(w)
    hide = goblin(b, "gilt", b.mat("plum", 1.4, -0.16, [folds(5.0, 0.18, 5)]), eyes=("lamp", ["..oooooo..", ".oyyyyyyo.", "oyyyppyyyo", "yyyyppyyyy", "yyyyppyyyy", "oyyyyyyyyo", ".oooooooo."]), head=(38, 23, 29), jaw=(47, 15, 33), nose=1.0, ears=1.1, teeth=9, up=17.8, apart=10.2, spread=16.5, light=-0.12)

    def paint(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        i, j = np.mgrid[0:p.h, 0:p.w]
        for sx in (-1, 1):                                                       # a ring of paint round each eye, a stroke down from it
            cx, cy = p.cx + sx * 10.2, 6.5 + p.h - 17.8
            r = np.hypot((j + 0.5 - cx) / 8.4, (i + 0.5 - cy) / 6.8)
            m = (r > 0.84) & (r < 1.14)
            p.out[m] = (P["paint"] * p.s)[m]
            p.put(p.h - 6, p.h, int(cx) - 1, int(cx) + 1, "paint")
        return p.out

    def jowl(ctx, rgb):
        if ctx.face not in ("front", "left", "right"):
            return rgb
        p = Pen(ctx, rgb)
        for k in range(3):
            if ctx.face == "front":
                for j in (1 + 2 * k, p.w - 2 - 2 * k):
                    p.put(8, 14, j, j + 1, "paint")
            else:
                p.put(3, 12, p.cx - 8 + 7 * k, p.cx - 5 + 7 * k, "paint", 0.9)
        return p.out
    head, jaw = b.head.mass.material, b.jaw.mass.material
    b.head.mass.material, b.jaw.mass.material = over(head, paint), over(jaw, jowl)
    for sx in (1, -1):
        b.add(b.head, (sx * 10.0, 26.6, 14.4), (17, 4, 6), hide(0.14, 20 + sx), rot=q_axis("z", sx * 9), p=2.7)
        b.add(b.head, (sx * 28, 13.5, 1), (3, 9, 3), b.mat("gold", 1.5, 0.0), p=2.4, cast=False)
    # the beard: three braids, a ring of gold on each
    for k, (x, long_) in enumerate(((-13, 6), (0, 9), (13, 6))):
        braid = lambda bias, seed: b.mat("tuft", 1.4, bias - 0.20, [locks(2.4, 0.18, seed, 0.9)], [bevel("tuft5", "tuft0", 0.35)])
        b.curve(b.head, (x, 1.0, 17.6), q_axis("x", 180 - 6), [(9, 6, 6, 0, 0), (10, 7, long_, 0, 0), (7, 6, 4, 0, 0), (8, 6, 5, 0, 0)], [braid(0.04, 30 + k), braid(0.0, 33 + k), b.mat("gold", 1.5, -0.04), braid(0.08, 36 + k)], cast=False)
    # the crown: a band of gold, forks for points, white plumes behind
    gold = lambda bias=0.0: b.mat("gold", 1.55, bias - 0.12, [], [bevel("gold5", "gold0", 0.5)])
    b.add(b.head, (0, 29.4, 0), (41, 5, 32), b.mat("plum", 1.5, -0.10, [folds(3.0, 0.16, 7)], [bevel("plum5", "plum0", 0.4)]), p=3.4)          # a roll of purple cloth under it
    band = b.add(b.head, (0, 34.0, 0), (36, 7, 29), gold(0.0), p=4.0)
    for x, c in ((-12, "gem"), (0, "quill4"), (12, "gem")):
        b.add(band, (x, 0, 15.2), (5, 5, 2), M3.painted(P, (c, c, "glint"), contrast=1.2), rot=q_axis("z", 45), p=3.0, cast=False)
    keys = dict(m="gold3", h="gold5", d="gold1")
    for x in (-14, -4.7, 4.7, 14):
        b.add(band, (x, 7.6, 13.6), (7, 9, 1), drawn(FORK, keys), p=8.0, cast=False)
    for z in (6, -5):
        b.add(band, (-17.6, 7.6, z), (7, 9, 1), drawn(FORK, keys), rot=q_axis("y", -90), p=8.0, cast=False)
    for k, a in enumerate((-50, -26, -2, 22, 46)):
        t = math.radians(a)
        plume = lambda bias, seed: b.mat("white", 1.35, bias - 0.10, [locks(2.0, 0.12, seed)], [bevel("white5", "white0", 0.35)])
        b.curve(b.head, (12 * math.sin(t), 34 + 4 * math.cos(t), -9 - (k % 2) * 2), q_mul(q_axis("z", -a), q_axis("x", -4)), [(9, 4, 9, 0, 0), (10, 4, 8, -5, 0), (7, 3, 6, -8, 0)], [plume(-0.10, k), plume(0.0, k + 5), plume(0.08, k + 9)])
    for k, x in enumerate((-22, -11, 0, 11, 22)):                                    # white fur on the shoulders of his mantle
        b.spike(b.chest, (x, 22 - abs(x) * 0.12, 10 - abs(x) * 0.25), x * 1.4, [(14, 9, 8), (11, 7, 5), (6, 5, 4)], b.mat("white", 1.3, -0.16 - 0.05 * (k % 2), [pelt(3.2, 6.0, 0.10, 60 + k)], [bevel("white5", "white0", 0.3)]), lean=6)
    return b


# ---- the first land's own
def leaf(b, parent, at, rot, big=7, key="moss2", cast=False):
    """A leaf: a thin plate cut to a point, its rib paler."""
    art = {5: ["..h..", ".hrm.", "hhrmd", ".hrm.", "..r.."], 7: ["...h...", "..hrm..", ".hhrmm.", "hhhrmmd", ".hhrmd.", "..hrd..", "...r..."]}[big]
    return b.add(parent, at, (big, big, 1), drawn(art, dict(h=key + "4", m=key + "3", d=key + "1", r=key + "5")), rot=rot, p=8.0, cast=cast)


def blossom(b, parent, at, rot=B.QI):
    return b.add(parent, at, (7, 7, 1), drawn(["..ll...", ".llmll.", "llmdmll", ".mdcdm.", "llmdmll", ".llmll.", "...ll.."], dict(l="bloom4", m="bloom3", d="bloom2", c="lamp2")), rot=rot, p=8.0, cast=False)


def sentry(w):
    """The Trork sentry: a cap of fur, a white ring painted round the eye it aims with, its one spear beside it."""
    b = Beast(w)

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        p.put(8, 17, p.cx, p.w - 1, "tide0", 0.86)
        i, j = np.mgrid[0:p.h, 0:p.w]
        r = np.hypot(j + 0.5 - (p.cx - 7.8), i + 0.5 - 12.4)                   # the ring, and the dark inside it
        p.out[r < 7.6] = (P["white5"] * p.s)[r < 7.6]
        p.out[r < 5.6] = (P["tide0"] * p.s)[r < 5.6]
        return p.out

    def chin(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        p.put(0, 2, p.cx - 11, p.cx + 11, "gum0", 0.95)
        p.put(2, 3, p.cx - 11, p.cx + 11, "tide5", 0.5)
        for k in range(5):                                                     # a line of white dots down one side of its chin
            p.put(4 + 2 * (k % 2), 6 + 2 * (k % 2), p.cx - 13 + 4 * k, p.cx - 11 + 4 * k, "white5", 0.95)
        return p.out
    trork(b, "tide", art, chin, brow=False, light=-0.04)
    ivory = b.mat("bone", 1.1, 0.12)
    tusks(b, (15.5, 8.0, 17), [(6, 6, 5, 0), (5, 5, 5, 8), (3, 3, 4, 10)], 18, ivory)
    for x in (-5, 1, 7):
        b.add(b.head, (x, 11.0, 18.0), (3, 3.4, 2.4), ivory, p=2.8, cast=False)
    glare(b, "lamp")
    fur = lambda bias=0.0, seed=3: b.mat("coat", 1.5, bias - 0.10, [pelt(3.0, 6.0, 0.13, seed)], [bevel("coat5", "coat0", 0.40)])
    b.block(b.head, (0, 30, -1), (35, 12, 30), fur(0.0, 4), cut=3, offset=(0, 5, 0), p=2.6)
    b.add(b.head, (0, 29.6, 1), (39, 7, 32), fur(0.12, 5), p=2.8)
    for k, x in enumerate((-13, -4.5, 4.5, 13)):                                # its ragged edge, short over the eyes
        b.spike(b.head, (x, 28.6, 16.0), x * 0.8, [(10, 4, 4), (6, 4, 2)], fur(0.18 - 0.06 * (k % 2), 20 + k), lean=8)
    for sx in (1, -1):
        b.spike(b.head, (sx * 18.2, 30, 2), sx * 16, [(13, 5, 12), (10, 4, 7), (6, 4, 5)], fur(0.04, 30 + sx))
    shaft = b.add(b.chest, (25, 0, 8), (4, 58, 4), b.mat("board", 1.4, 0.0, [mottle(3.0, 0.1, 4)]), offset=(0, 29, 0), rot=q_axis("z", 5), p=3.0, cast=False)
    b.add(shaft, (0, 55, 0), (7, 5, 7), b.mat("quill", 1.4, -0.10), p=3.0, cast=False)
    b.curve(shaft, (0, 57, 0), B.QI, [(8, 4, 4, 0, 0), (12, 4, 6, 0, 0), (9, 4, 6, 0, 0), (5, 3, 5, 0, 0), (2, 2, 4, 0, 0)], b.mat("iron", 1.7, 0.02, [mottle(3.0, 0.1, 3)], [bevel("iron5", "iron0", 0.7)]), cast=False)
    leaf(b, shaft, (5, 50, 3), q_axis("z", -150), 7, "quill")
    return b


def spider(w):
    """The spider: eight red eyes, two of them large, two fangs wet with green, its legs in arches round it."""
    b = Beast(w)
    shell = lambda bias=0.0, seed=3, dec=(): b.mat("chitin", 1.5, bias - 0.42, [mottle(4.0, 0.10, seed)], [*dec, bevel("chitin5", "chitin0", 0.50)])
    fuzz = lambda bias=0.0, seed=3: b.mat("coat", 1.45, bias - 0.12, [pelt(3.0, 6.0, 0.13, seed)], [bevel("coat5", "coat0", 0.35)])

    def back(ctx, rgb):                                                      # the mark on its back: pale bars
        p = Pen(ctx, rgb)
        for k in range(3):
            p.put(5 + 8 * k, 8 + 8 * k, p.cx - 9 + 2 * k, p.cx + 9 - 2 * k, "coat5", 0.75)
        return p.out
    b.chest = b.block(b.root, (0, 14, -24), (38, 30, 32), over(fuzz(-0.10, 5), back), cut=(3, 8), offset=(0, 16, 0), p=2.2)
    b.head = b.block(b.root, (0, 10, 2), (34, 24, 26), shell(0.0, 3), cut=(2, 5), offset=(0, 13, 0), p=2.4)
    b.add(b.head, (0, 25.4, -2), (26, 5, 21), fuzz(0.10, 6), p=2.6)
    for k, (x, a) in enumerate(((-9, -160), (-3, -174), (4, 172), (10, 158))):
        b.spike(b.head, (x, 25.4, 6), a, [(7, 6, 4), (4, 4, 4), (2, 2, 3)], fuzz(0.14, 40 + k), lean=-12)
    red = dict(o="ruby1", y="ruby2", c="ruby3", d="ruby0")
    for sx in (1, -1):
        b.eye(b.head, (sx * 7.4, 13.4, 13.8), ["...ooooo...", ".ooyyyyyoo.", ".oyyccyyyo.", "oyycccyyyyo", "oyycccyyyyo", "oyyyyyyyyyo", "ooyyyyyyyoo", ".oyyyyyyyo.", ".doyyyyyod.", "..ddooodd.."], red)
        b.eye(b.head, (sx * 14.2, 17.6, 12.4), [".ooo.", "oycyo", "oyyyo", "oyyyo", ".ooo."], red)
        b.eye(b.head, (sx * 4.2, 21.8, 13.8), [".oo.", "oyyo", "oyyo", ".oo."], red)
        b.eye(b.head, (sx * 9.6, 22.4, 13.0), ["oo", "yy", "oo"], red)
        jaw = b.block(b.head, (sx * 6.2, 3.6, 13), (12, 11, 12), fuzz(0.10, 20 + sx), cut=2, offset=(0, 0, 1), rot=q_axis("z", sx * 6), p=2.6)
        b.curve(jaw, (sx * 0.6, -4.2, 3.4), q_axis("x", 176), [(7, 7, 5, 0, 0), (5, 5, 5, sx * 8, 0), (3, 3, 4, sx * 10, 0)], [shell(0.24, 30), shell(0.34, 31), M3.painted(P, ("hex0", "hex1", "hex2", "hex3"), contrast=1.4)], cast=False)
        for k, (y, z, out, long_) in enumerate(((10, 9, 24, 15), (12, 0, 34, 18), (14, -10, 44, 20))):          # a leg: up from the body, over, and down before it
            b.curve(b.head, (sx * 15, y, z), q_mul(q_axis("y", sx * (14 - 12 * k)), q_axis("z", sx * -out)), [(7, 7, long_, 0, 0), (6, 6, 9, sx * -62, 0), (6, 6, 11, sx * -50, 0), (5, 5, 14, sx * -22, 0), (3, 3, 12, sx * 8, 0)],
                    [shell(0.14, 50 + k), fuzz(0.12, 53 + k), shell(0.24, 56 + k), shell(0.12, 59 + k), shell(0.04, 62 + k)], cast=False)
    return b


def stalker(w):
    """The fen stalker: wet and green, a comb of fins from its brow back, a wide pale lip, eyes slit like a frog's enemy."""
    b = Beast(w)
    skin = lambda bias=0.0, seed=2, dec=(): b.mat("fen", 1.35, bias - 0.20, [mottle(4.0, 0.09, seed)], [*dec, bevel("fen5", "fen0", 0.30, 0.3)], over=[M3.spots(P, ("fen0", "fen0", "fen1", "fen2"), size=5.0, radius=0.34, density=0.42, seed=seed)])
    pale = lambda bias=0.0, seed=3, dec=(): b.mat("reed", 1.25, bias - 0.10, [mottle(4.0, 0.07, seed)], [*dec, bevel("reed5", "reed0", 0.3)])
    fin = lambda bias=0.0, seed=3: b.mat("fin", 1.5, bias - 0.12, [locks(2.4, 0.14, seed, 0.3)], [bevel("fin5", "fin0", 0.55)])
    b.torso(skin(-0.10, 5), wide=34, neck=pale(-0.24, 5))

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        for sx in (-1, 1):
            j0 = p.cx - 15 if sx < 0 else p.cx + 3
            p.put(4, 14, j0, j0 + 12, "fen0", 0.85)
        return p.out
    b.head = b.block(b.chest, (0, 21, 1), (35, 25, 28), skin(0.0, 3, [art]), cut=2, offset=(0, 17, 0), p=2.8)

    def lipline(ctx, rgb):
        if ctx.face not in ("front", "left", "right"):
            return rgb
        p = Pen(ctx, rgb)
        p.put(p.h // 2, p.h // 2 + 2, 0, p.w, "gum0", 0.95)
        for j in range(2, p.w - 1, 4):
            p.put(p.h // 2, p.h // 2 + 2, j, j + 1, "bone5", 0.95)
        return p.out
    b.add(b.head, (0, 8.6, 13), (31, 12, 12), skin(0.08, 6), offset=(0, 0, 2), p=2.7)
    b.add(b.head, (0, 5.4, 14), (34, 10, 13), pale(0.06, 7, [lipline]), offset=(0, 0, 2), p=2.7)                   # the lips
    b.block(b.head, (0, 0.5, 3), (30, 8, 28), pale(-0.06, 8), cut=2, offset=(0, 0, 0), p=2.6)
    for sx in (1, -1):
        b.eye(b.head, (sx * 5.0, 11.8, 21.6), ["kk", "kk"], dict(k="fen0"), glow=False)
        b.eye(b.head, (sx * 8.8, 20.2, 14.8), ["..oooooo.", ".oyypyyyo", "oyyypyyyo", "oyyypyyyo", "oyyypyyyo", ".oyypyyo.", "..ooooo.."], dict(o="coalfire1", y="lamp2", p="void"), rot=q_axis("z", sx * 8))
        b.eye(b.head, (sx * 8.8 - 2.4, 21.6, 15.4), ["c"], dict(c="glint"))
        b.add(b.head, (sx * 9.0, 25.0, 13.6), (15, 4.6, 7), fin(0.10, 20 + sx), rot=q_axis("z", sx * 15), p=2.7)
        for k, (turn, long_) in enumerate(((118, 1.0), (92, 1.15), (66, 0.9))):                                          # the fan at each side of its head
            b.spike(b.head, (sx * 16.5, 17 - 4 * k, -1 - k), sx * turn, [(8, 3, 7 * long_), (6, 3, 7 * long_), (3, 2, 5 * long_)], [fin(0.02, 30 + k), fin(0.10, 33 + k), fin(0.22, 36 + k)], lean=0)
    for k, (z, long_, lean) in enumerate(((11, 8, 24), (6, 11, 12), (0, 13, 0), (-6, 12, -14), (-12, 10, -28))):        # the comb
        b.curve(b.head, (0, 28, z), q_axis("x", -lean), [(4, 9, long_ * 0.6, 0, 0), (3, 7, long_ * 0.5, 0, -8), (2, 4, long_ * 0.4, 0, -8)], [fin(0.0, 40 + k), fin(0.12, 45 + k), fin(0.26, 50 + k)])
    for sx in (1, -1):
        for k, (z, long_) in enumerate(((4, 8), (-4, 9))):
            b.curve(b.head, (sx * 9, 28, z), q_mul(q_axis("z", sx * -20), q_axis("x", 10 * k)), [(3, 7, long_ * 0.7, 0, 0), (2, 4, long_ * 0.6, 0, 0)], [fin(0.0, 60 + k), fin(0.18, 62 + k)])
    return b


def mosshorn(w):
    """The mosshorn: a hill of hair with moss on it, two horns that come down and forward, eyes somewhere behind the fringe."""
    b = Beast(w)
    coat = lambda bias=0.0, seed=3: b.mat("shag", 1.45, bias - 0.20, [locks(4.2, 0.12, seed, 2.6), combed(seed)], [bevel("shag5", "shag0", 0.40)])
    b.chest = b.block(b.root, (0, -4, -16), (60, 46, 40), coat(-0.10, 5), cut=(3, 7), offset=(0, 23, 0), p=2.5)
    b.head = b.block(b.root, (0, 8, 4), (40, 34, 28), coat(-0.06, 4), cut=(2, 4), offset=(0, 17, 0), p=2.6)
    moss = lambda bias=0.0, seed=3: b.mat("moss2", 1.45, bias - 0.12, [pelt(3.0, 5.0, 0.14, seed)], [bevel("moss25", "moss20", 0.4)])
    b.add(b.head, (0, 17, 13.8), (36, 13, 2), b.mat("soot", 1.0, -0.6), p=6.0, cast=False)       # the dark behind the fringe
    for sx in (1, -1):
        b.eye(b.head, (sx * 9.2, 17.0, 15.8), [".oooooo.", "oyyyyyyo", "oyyppyyo", "oyyppyyo", "oyyyyyyo", ".oooooo."], dict(o="coalfire1", y="lamp2", p="void"))
        b.eye(b.head, (sx * 9.2 - 2.0, 18.4, 16.4), ["c"], dict(c="glint"))
    snout = b.block(b.head, (0, 6.0, 13), (23, 15, 14), b.mat("rag", 1.4, 0.02, [mottle(4.0, 0.10, 6)], [bevel("rag5", "rag0", 0.35)]), cut=2, offset=(0, 0, 5), p=2.6)
    for sx in (1, -1):
        b.eye(snout, (sx * 5.4, 1.6, 12.6), [".kkk", "kkkk", "kkk."] if sx > 0 else ["kkk.", "kkkk", ".kkk"], dict(k="void"), glow=False)
    b.add(snout, (0, -6.4, 5), (25, 3, 14), b.mat("gum", 1.1, -0.36), p=5.0, cast=False)
    for k, x in enumerate((-9, -4.6, 0, 4.6, 9)):
        b.add(snout, (x, -7.0, 12.4), (3.6, 4 + k % 2, 2.4), b.mat("bone", 1.15, 0.0), p=2.6, cast=False)
    for k, (x, wide, drop, lean, z) in enumerate(((-17, 10, 34, -4, 14), (-11.5, 8, 16, -9, 17), (-4.5, 8, 13, -4, 17.6), (3.5, 8, 14, 5, 17.6), (11, 8, 15, 9, 17), (17, 9, 32, 4, 14))):       # the fringe, parted over the eyes
        b.add(b.head, (x, 34, z), (wide, drop, 5), ragged(coat(0.10 - 0.05 * (k % 2), 20 + k), depth=6, seed=20 + k), offset=(0, -drop / 2, 0), rot=q_axis("z", lean), p=2.8)
    for k, (x, long_) in enumerate(((-14, 16), (-5, 20), (5, 20), (14, 16))):       # the beard under it
        b.add(b.head, (x, 2, 11), (11, long_, 8), ragged(coat(0.02 - 0.06 * (k % 2), 30 + k), depth=7, seed=30 + k), offset=(0, -long_ / 2 + 2, 0), rot=q_axis("z", x * -0.4), p=2.8)
    b.block(b.head, (0, 35, 1), (31, 7, 24), moss(0.04, 5), cut=2, offset=(0, 1, 0), p=2.4)
    for k, (x, y, z, r) in enumerate(((-9, 38, 9, 12), (6, 39, 7, 13), (14, 35, 9, 9), (-16, 34, 6, 9), (0, 39, -4, 14))):
        b.block(b.head, (x, y, z), (r, 7, r), moss(0.10 - 0.06 * (k % 2), 40 + k), cut=1, rot=q_axis("y", 20 * k), p=2.3)
    for x, tz in ((-4, 26), (0, 2), (4, -24)):                                     # something has taken root in it
        leaf(b, b.head, (x * 1.4, 46 - abs(x) * 0.4, 7), q_axis("z", tz), 7)
    horn = lambda k: b.mat("horn", 1.5, 0.02 + 0.05 * k, [mottle(3.0, 0.12, 50 + k)], [bevel("horn5", "horn0", 0.45)])
    for sx in (1, -1):
        b.curve(b.head, (sx * 19, 29, 3), q_mul(q_axis("y", sx * -24), q_axis("z", sx * -98)), [(13, 12, 9, 0, 0), (12, 11, 9, sx * -30, 0), (10, 10, 9, sx * -38, 0), (8, 8, 8, sx * 24, 0), (5, 5, 7, sx * 34, 0), (3, 3, 5, sx * 26, 0)], [horn(k) for k in range(6)])
        b.add(b.head, (sx * 20, 33, 4), (10, 4, 11), moss(0.06, 60 + sx), p=2.4, cast=False)
    return b


def rootling(w):
    """The root spirit: a knot of roots with a hollow in it, green light in the hollow, leaves on its crown, its spores in the air."""
    b = Beast(w)

    def bark(ctx, rgb):                                                      # long cracks along the grain, and a knot
        p, rng = Pen(ctx, rgb), np.random.default_rng(ctx.w * 5 + ctx.h)
        for _ in range(ctx.w * ctx.h // 70):
            i, j, n = int(rng.integers(0, ctx.h)), int(rng.integers(0, ctx.w)), int(rng.integers(3, 8))
            p.put(i, i + n, j, j + 1, "root0", 0.7)
            p.put(i, i + n, j + 1, j + 2, "root5", 0.22)
        return p.out
    wood = lambda bias=0.0, seed=3: b.mat("root", 1.5, bias - 0.14, [locks(3.0, 0.12, seed, 1.4), mottle(4.0, 0.08, seed)], [bark, bevel("root5", "root0", 0.42)])
    b.chest = b.add(b.root, (0, 0, 0), (20, 22, 18), wood(-0.10, 5), offset=(0, 9, 0), p=2.4)
    for k, (x, z, turn, bend) in enumerate(((-14, 6, -40, 30), (14, 6, 40, -30), (-6, 10, -14, 26), (7, 10, 16, -24))):       # roots that hang and curl
        b.curve(b.chest, (x, 17, z), q_axis("z", 180 + turn), [(9, 8, 11, 0, 0), (7, 6, 9, bend, 0), (4, 4, 8, bend * 1.6, 0)], wood(-0.02 + 0.04 * (k % 2), 20 + k))

    def hollow(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        i, j = np.mgrid[0:p.h, 0:p.w]
        r = np.hypot((j + 0.5 - p.w / 2) / 15.0, (i + 0.5 - p.h * 0.50) / 8.4) + 0.10 * np.sin(j * 1.3)
        p.out[r < 1.16] = (P["root0"] * p.s)[r < 1.16]
        p.out[r < 1.0] = P["void"]
        return p.out
    b.head = b.block(b.chest, (0, 18, 1), (36, 30, 28), over(wood(0.0, 3), hollow), cut=(2, 5), offset=(0, 15, 0), p=2.4)
    for sx in (1, -1):
        b.eye(b.head, (sx * 7.8, 15.2, 15.0), ["..ooooo..", ".oyyyyyo.", "oyyccyyyo", "oyyccyyyo", "oyyyyyyyo", ".oyyyyyo.", "..ooooo.."], dict(o="hex1", y="hex2", c="hex3"))
        b.curve(b.head, (sx * 1.0, 22.4, 14.4), q_axis("z", sx * -76), [(7, 7, 10, 0, 0), (6, 6, 9, sx * -22, 0), (5, 5, 6, sx * -30, 0)], wood(0.12, 30 + sx))        # brows of root
        b.curve(b.head, (sx * 11, 27, 0), q_mul(q_axis("z", sx * -26), q_axis("x", -6)), [(7, 7, 9, 0, 0), (5, 5, 9, sx * 24, 0), (3, 3, 8, sx * -30, 0)], wood(0.06, 40 + sx))   # two twigs
        b.curve(b.head, (sx * 15, 34, 0), q_axis("z", sx * -62), [(4, 4, 7, 0, 0), (3, 3, 6, sx * 30, 0)], wood(0.10, 44 + sx), cast=False)
        for k, (x, y, turn, big) in enumerate(((21, 40, -50, 7), (14, 50, 10, 7), (24, 34, -100, 5))):
            leaf(b, b.head, (sx * x, y, 3), q_axis("z", sx * turn), big)
        b.curve(b.head, (sx * 9, 5, 14.6), q_axis("z", 180 + sx * 12), [(6, 5, 7, 0, 0), (5, 4, 6, sx * -20, 0), (3, 3, 5, sx * -20, 0)], wood(0.10, 50 + sx), cast=False)
    b.add(b.head, (0, 11.4, 16.4), (6, 10, 5), wood(0.16, 12), rot=q_axis("z", 6), p=2.4)
    for x, tz, y in ((-6, 32, 33), (0, 0, 36), (6, -34, 33)):
        leaf(b, b.head, (x, y, 9), q_axis("z", tz), 7)
    for x, y, z, r in ((-25, 14, 12, 3), (-20, 34, 14, 2), (22, 20, 15, 3), (18, 4, 18, 2), (-15, 4, 20, 2), (27, 30, 6, 2)):                     # spores
        b.add(b.head, (x, y, z), (r, r, r), M3.painted(P, ("hex2", "hex2", "hex3"), contrast=1.0), rot=q_axis("z", 45), p=2.4, cast=False, glow=True)
    b.sc.glow(b.head, (0, 15, 20), P["hex1"], 12.0, 0.35)
    return b


def hedera(w):
    """Hedera: a pale green face as still as carved wood, eyes the colour of her flowers, a crown of thorn, ivy that stands for hair."""
    b = Beast(w)
    skin = lambda bias=0.0, seed=2, dec=(): b.mat("ivy", 1.25, bias - 0.12, [mottle(5.0, 0.07, seed)], [*dec, bevel("ivy5", "ivy0", 0.25, 0.25)])
    ivy = lambda bias=0.0, seed=3: b.mat("leaf2", 1.5, bias - 0.10, [locks(3.0, 0.15, seed, 1.2)], [bevel("leaf25", "leaf20", 0.5)])
    thorn = lambda bias=0.0, seed=3: b.mat("root", 1.5, bias - 0.08, [mottle(3.0, 0.12, seed)], [bevel("root5", "root0", 0.5)])
    b.torso(ivy(-0.10, 5), wide=32, neck=skin(-0.22, 5))

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        for sx in (-1, 1):
            j0 = p.cx - 13 if sx < 0 else p.cx + 2
            p.put(10, 18, j0, j0 + 11, "leaf20", 0.88)
            for k in range(3):                                                 # three marks like the veins of a leaf on each cheek
                j = p.cx + sx * (6 + 3 * k)
                p.put(19 + k, 24 + k, j - 1, j, "leaf23", 0.75)
        p.put(25, 27, p.cx - 5, p.cx + 5, "bloom0", 0.9)                       # the mouth
        p.put(27, 28, p.cx - 4, p.cx + 4, "bloom3", 0.55)
        return p.out
    b.head = b.add(b.chest, (0, 23, 1), (29, 30, 26), skin(0.02, 2, [art]), offset=(0, 17, 0), p=3.0)
    b.add(b.head, (0, 2.6, 2), (21, 6, 21), skin(0.0, 3), p=2.6)                                                          # a chin that narrows
    b.add(b.head, (0, 14.4, 13.6), (4, 9, 4), skin(0.12, 4), p=2.6)
    for sx in (1, -1):
        rows = ["......ooo", "...ooyyyo", ".ooyyccyy", "oyyycccyy", ".oyyyyyyo", "...ooooo."]
        b.eye(b.head, (sx * 7.4, 18.6, 13.8), [r[::-1] for r in rows] if sx < 0 else rows, dict(o="rose21", y="rose22", c="rose23"), rot=q_axis("z", sx * 4))
        b.add(b.head, (sx * 7.6, 23.8, 13.4), (13, 3, 4), ivy(0.20, 20 + sx), rot=q_axis("z", sx * 19), p=2.8)
        for k, (y, z, turn, long_) in enumerate(((26, 6, 40, 1.0), (22, 2, 22, 1.2), (24, -6, 12, 1.4))):                   # what hangs beside her face
            b.spike(b.head, (sx * (14.5 + k), y, z), sx * turn * 0.5, [(9, 6, 12 * long_), (7, 5, 9 * long_, sx * -6), (4, 4, 7 * long_, sx * -8)], ivy(0.10 - 0.06 * k, 30 + 3 * k + sx))
        leaf(b, b.head, (sx * 17.6, 8, 8), q_axis("z", sx * 150), 7, "leaf2")
    for k, a in enumerate((-62, -44, -27, -9, 9, 27, 44, 62)):                         # the ivy that stands, like a fire of leaves
        t = math.radians(a)
        long_ = 15 - abs(k - 3.5) * 1.3
        b.curve(b.head, (15 * math.sin(t), 28 + 5 * math.cos(t), -2 - 4 * (k % 2)), q_axis("z", -a * 0.62), [(10, 8, long_, 0, 0), (8, 6, long_ * 0.6, a * 0.18, 0), (5, 4, long_ * 0.45, a * 0.2, 0), (2, 2, 4, 0, 0)],
                [ivy(-0.04 + 0.08 * (k % 2), 40 + k), ivy(0.06 + 0.06 * (k % 2), 50 + k), ivy(0.18, 60 + k), ivy(0.30, 70 + k)])
    b.add(b.head, (0, 31.0, 0.4), (33, 5, 29), thorn(0.10, 4), rot=q_axis("z", 2), p=3.0)                                   # the crown of thorn
    b.add(b.head, (0, 33.6, 0.4), (31, 4, 30), thorn(-0.02, 5), rot=q_axis("z", -5), p=3.0)
    for x, tz in ((-13, 38), (-5, 14), (4, -12), (12, -36)):
        b.curve(b.head, (x, 33, 14.6), q_mul(q_axis("z", tz), q_axis("x", 16)), [(4, 4, 5, 0, 0), (2, 2, 4, 0, 0)], thorn(0.22, 6), cast=False)
    blossom(b, b.head, (-11.0, 30.4, 16.6), q_axis("z", 12))
    blossom(b, b.head, (13.6, 32.0, 16.4), q_axis("z", -16))
    blossom(b, b.head, (-16.8, 27, 9), q_axis("y", -50))
    b.add(b.head, (0.6, 30.0, 16.4), (6, 7, 2), M3.painted(P, ("lamp0", "lamp1", "lamp2", "lamp3"), contrast=1.6), rot=q_axis("z", 45), p=2.4, cast=False, glow=True)     # amber, with a light in it
    for k, x in enumerate((-15, -7, 7, 15)):
        b.spike(b.chest, (x, 20, 9), x * 1.6, [(12, 6, 8), (8, 5, 6), (4, 4, 4)], ivy(0.04 * (k % 2), 80 + k), lean=8)
    return b


# ---- the void: what gives light tells them apart, and no two have one outline
def cracked(b, key, glow="violet1", size=9.0, seed=4, contrast=1.4, bias=-0.14, width=0.45, plate=0.10, hi=0.35):
    """Hide of the void: plates with light in the cracks between them."""
    def m(add=0.0, k=0, crack=size, dec=()):
        return b.mat(key, contrast, bias + add, [mottle(4.0, 0.10, seed + k), M3.plates(size=6.0, bevel=plate, line=0.0, seed=seed + k)], [*dec, bevel(key + "5", key + "0", hi, 0.3)],
                     over=[M3.cracks(P, glow, size=crack, width=width, seed=seed + k)] if crack else ())
    return m


def larva(w):
    """The void larva: a fat black grub in rings, light in its seams, bulbs on stalks along its back, a round mouth."""
    b = Beast(w)
    ring = lambda bias=0.0, seed=3, dec=(): b.mat("chitin", 1.5, bias - 0.30, [mottle(4.0, 0.12, seed)], [*dec, bevel("vflesh4", "chitin0", 0.35)])
    seam = M3.painted(P, ("rose20", "rose21", "rose21", "rose22"), contrast=1.2)
    b.root.pivot = (0, 0, 0)
    for k, (z, r, y) in enumerate(((-34, 34, 17), (-22, 39, 19), (-9, 42, 20))):                   # its rings, each larger toward us
        b.block(b.root, (0, y, z), (r, r - 4, 14), ring(0.02 * k, 5 + k), cut=(3, 6), p=2.2)
        b.add(b.root, (0, y, z + 7.4), (r - 5, r - 9, 3), seam, p=2.4, cast=False)
        for x, h, lean in ((-9, 13, 18), (8, 15, -14)) if k else ((0, 12, 4),):
            n = b.curve(b.root, (x, y + r / 2 - 4, z), q_mul(q_axis("z", lean), q_axis("x", -6)), [(4, 4, h - 5, 0, 0), (3, 3, 5, lean * 0.4, 0)], ring(0.16, 20 + k), cast=False)
            b.block(n, (0, 7, 0), (9, 9, 9), M3.painted(P, ("lamp0", "lamp1", "lamp2", "lamp3"), contrast=1.7, bias=-0.10), cut=(1, 3), p=2.1, cast=False).shape.shading = "fullbright"
    b.head = b.block(b.root, (0, 2, 4), (38, 32, 16), ring(0.08, 3), cut=(3, 6), offset=(0, 16, 0), p=2.2)
    b.block(b.head, (0, 10, 6.4), (21, 17, 7), b.mat("vflesh", 1.4, -0.10, [], [bevel("vflesh5", "vflesh0", 0.4)]), cut=(1, 3), p=2.4)                       # the lips of a round mouth
    b.eye(b.head, (0, 10, 9.8), ["...kkkkkkk...", "..kkkkkkkkk..", ".kkkkkkkkkkk.", "kkkkkkkkkkkkk", "kkkkkrrrkkkkk", "kkkkkrrrkkkkk", "kkkkkkkkkkkkk", ".kkkkkkkkkkk.", "..kkkkkkkkk..", "...kkkkkkk..."], dict(k="void", r="rose20"), glow=False)
    for k in range(10):
        t = 2 * math.pi * k / 10
        b.add(b.head, (7.0 * math.cos(t), 10 + 5.6 * math.sin(t), 10.8), (2, 4, 1.6), b.mat("bone", 1.1, 0.14), rot=q_axis("z", math.degrees(t) + 90), p=2.4, cast=False)
    for sx in (1, -1):
        b.eye(b.head, (sx * 10.8, 22.6, 8.8), ["..ooooo..", ".oyyyyyo.", "oyyccyyyo", "oyyccyyyo", "oyyyyyyyo", ".oyyyyyo.", "..ooooo.."], dict(o="toxin1", y="toxin2", c="toxin3"), rot=q_axis("z", sx * 10))
        b.eye(b.head, (sx * 16.6, 16.4, 7.0), [".o.", "oyo", "oyo", ".o."], dict(o="toxin1", y="toxin2"))
        b.curve(b.head, (sx * 13, 6, 6), q_mul(q_axis("z", sx * -118), q_axis("x", 20)), [(5, 5, 7, 0, 0), (4, 4, 6, sx * -50, 0), (2, 2, 5, sx * -40, 0)], b.mat("bone", 1.3, -0.12), cast=False)      # two hooks beside it
    return b


def crawler(w):
    """The void crawler: a long beast's skull worn like a shovel over raw flesh, cyan light far back in it, black claws before it."""
    b = Beast(w)
    bone = lambda bias=0.0, seed=4, dec=(): b.mat("bone", 1.4, bias - 0.06, [mottle(5.0, 0.09, seed)], [*dec, bevel("bone5", "bone0", 0.5, 0.35)])
    raw = lambda bias=0.0, seed=3: b.mat("vflesh", 1.45, bias - 0.36, [locks(3.0, 0.16, seed, 0.8)], [bevel("vflesh4", "vflesh0", 0.3)])
    b.chest = b.block(b.root, (0, 2, -18), (40, 34, 34), raw(-0.06, 5), cut=(3, 7), offset=(0, 16, 0), p=2.3)
    for k in range(4):                                                          # plates of bone down its back
        b.add(b.chest, (0, 31 - 1.5 * k, 12 - 9 * k), (24 - 3 * k, 6, 7), bone(0.0, 20 + k), rot=q_axis("x", -20), p=2.8)

    def sutures(ctx, rgb):
        if ctx.face not in ("front", "top"):
            return rgb
        p, rng = Pen(ctx, rgb), np.random.default_rng(7)
        j = p.cx + 3
        for i in range(0, p.h):
            j += int(rng.integers(-1, 2))
            p.put(i, i + 1, j, j + 1, "bone1", 0.85)
        return p.out
    b.head = b.block(b.root, (0, 16, 4), (36, 20, 26), bone(0.04, 3, [sutures]), cut=(2, 4), offset=(0, 10, 0), rot=q_axis("x", 6), p=2.6)
    nose = b.add(b.head, (0, 5.6, 11), (24, 12, 21), bone(0.08, 6), offset=(0, 0, 9), rot=q_axis("x", 8), p=2.7)
    b.add(nose, (0, 5.6, 4), (9, 4, 22), bone(0.14, 7), p=2.8, cast=False)
    for sx in (1, -1):
        b.eye(nose, (sx * 4.8, 1.6, 20.0), ["kkk", "kkk", ".kk"] if sx > 0 else ["kkk", "kkk", "kk."], dict(k="void"), glow=False)
    ivory = b.mat("bone", 1.15, 0.12)
    for sx in (1, -1):
        for k in range(6):
            b.curve(nose, (sx * 11.2, -5.0, 18.6 - 3.8 * k), q_axis("x", 180), [(3, 3, 5 if k % 2 else 4, 0, 0), (2, 2, 3, 0, 0)], ivory, cast=False)
    for x in (-7, -2.4, 2.4, 7):
        b.curve(nose, (x, -5.0, 18.8), q_axis("x", 180), [(3, 3, 4, 0, 0), (2, 2, 3, 0, 0)], ivory, cast=False)
    jaw = b.add(b.head, (0, -4.4, 8), (22, 6, 22), raw(0.06, 8), offset=(0, 0, 10), rot=q_axis("x", 24), p=2.8)
    b.add(jaw, (0, 3.0, 11), (15, 2, 18), b.mat("vflesh", 1.3, 0.12), p=3.0, cast=False)
    for sx in (1, -1):
        for k in range(4):
            b.curve(jaw, (sx * 9.6, 2.0, 19 - 5 * k), B.QI, [(3, 3, 4, 0, 0), (2, 2, 3, 0, 0)], ivory, cast=False)
        b.add(b.head, (sx * 11.4, 12.4, 13.2), (14, 12, 2), b.mat("soot", 1.0, -0.7), rot=q_axis("z", sx * 10), p=6.0, cast=False)
        b.eye(b.head, (sx * 11.4, 12.0, 14.8), [".ooooooo.", "oyyyyyyyo", "oyyyccyyo", "oyyyccyyo", ".oyyyyyo.", "..ooooo.."], dict(o="sea1", y="sea2", c="sea3"), rot=q_axis("z", sx * 12))
        b.add(b.head, (sx * 11.6, 19.0, 13.0), (17, 5, 7), bone(0.16, 9 + sx), rot=q_axis("z", sx * 16), p=2.8)
        b.curve(b.head, (sx * 15, 17, -4), q_mul(q_axis("z", sx * -52), q_axis("x", -30)), [(8, 8, 8, 0, 0), (6, 6, 7, sx * 16, 0), (3, 3, 6, sx * 16, 0)], bone(0.08, 12))                       # two spurs that sweep back
        b.add(b.chest, (sx * 24, 6, 20), (13, 13, 16), raw(0.06, 30 + sx), rot=q_axis("x", 20), p=2.6)
        for k in range(3):
            b.curve(b.chest, (sx * (20 + 4 * k), 2, 28), q_axis("x", 78 + 6 * k), [(4, 4, 7, 0, 0), (3, 3, 6, 0, 24), (2, 2, 4, 0, 24)], b.mat("chitin", 1.6, 0.05, [], [bevel("chitin5", "chitin0", 0.6)]), cast=False)
    return b


def voidgoblin(w):
    """The voidtaken goblin: a goblin no longer alone in its head. One eye is still its own; out of the other side something grows that shines."""
    b = Beast(w)
    hide = goblin(b, "mist", b.mat("coat", 1.35, -0.20, [folds(4.0, 0.16, 5)]), eyes=None, up=17.0, apart=9.0, light=-0.28)

    def veins(ctx, rgb):
        if ctx.face not in ("front", "left"):
            return rgb
        p, rng = Pen(ctx, rgb), np.random.default_rng(12)
        roots = [(8, 5)] * 7 if ctx.face == "front" else [(9, p.w - 4)] * 5
        for n, (i, j) in enumerate(roots):                                    # light that runs out from the taken eye
            i, j = float(i), float(j)
            a = rng.uniform(-0.6, 3.6) if ctx.face == "front" else rng.uniform(2.2, 4.2)
            for _ in range(int(rng.integers(8, 17))):
                p.put(int(i), int(i) + 1, int(j), int(j) + 1, "violet1", 0.9, 1.0, False)
                a += rng.uniform(-0.6, 0.6)
                i, j = i + math.sin(a) * 1.0, j + math.cos(a) * 1.0
        return p.out
    b.head.mass.material = over(b.head.mass.material, veins)
    b.eye(b.head, (9.0, 17.0, 13.6), PEEP, dict(o="lamp1", y="lamp2", p="void"))
    b.eye(b.head, (7.4, 18.6, 14.2), ["c"], dict(c="glint"))
    b.eye(b.head, (-8.6, 17.4, 13.6), ["...kkkkkk...", ".kkooooookk.", "kkooyyyyookk", "kooyyyyyyook", "kooyyccyyook", "kooyyccyyook", "kooyyyyyyook", "kkooyyyyookk", ".kkooooookk.", "...kkkkkk..."], dict(k="vhide0", o="violet1", y="violet2", c="violet3"))
    b.add(b.head, (9.0, 23.4, 13.0), (12, 3.4, 4), hide(0.12, 21), rot=q_axis("z", 14), p=2.8)
    shard = M3.painted(P, ("vhide1", "violet0", "violet0", "violet1", "violet1", "violet2"), contrast=1.5, bias=-0.10, decorate=[bevel("violet3", "violet0", 0.8, 0.5)])
    for x, y, z, tz, tx, big in ((-15, 24, 4, 34, 6, 1.2), (-9, 27, 2, 14, -4, 1.5), (-3, 28, -4, -6, -10, 1.0), (-17, 17, 2, 62, 0, 1.0), (-13, 27, -8, 26, -22, 1.2)):
        b.curve(b.head, (x, y, z), q_mul(q_axis("z", tz), q_axis("x", tx)), [(7 * big, 6 * big, 7 * big, 0, 0), (5 * big, 5 * big, 6 * big, 0, 0), (3 * big, 3 * big, 4 * big, 0, 0)], shard, cast=False)
    for k, (z, long_, lean) in enumerate(((6, 6, 10), (-1, 7, -4))):              # what is left of its tuft
        b.curve(b.head, (7, 26, z), q_mul(q_axis("z", -12), q_axis("x", -lean)), [(7, 6, long_, 0, 0), (5, 4, 4, -10, 0)], b.mat("tuft", 1.4, -0.18, [locks(2.4, 0.16, 30 + k)], [bevel("tuft5", "tuft0", 0.3)]))
    b.sc.glow(b.head, (-10, 20, 18), P["violet1"], 11.0, 0.40)
    return b


def spectre(w):
    """The void spectre: a long pale face in a torn cowl, its jaw fallen to its chest, coming apart into mist at every edge."""
    b = Beast(w)
    cowl = lambda bias=0.0, seed=3: b.mat("vhide", 1.6, bias - 0.38, [folds(3.4, 0.20, seed), mottle(4.0, 0.08, seed)], [bevel("vhide5", "vhide0", 0.40)])
    pale = lambda bias=0.0, seed=3, dec=(): b.mat("mist", 1.35, bias - 0.10, [mottle(5.0, 0.08, seed)], [*dec, bevel("mist5", "mist0", 0.35)])
    b.torso(ragged(cowl(-0.08, 5), depth=8, seed=3), wide=30)

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        for sx in (-1, 1):                                                       # hollows that run down like tears
            j0 = p.cx - 12 if sx < 0 else p.cx + 2
            p.rows(5, j0, ["..kkkkkk..", ".kkkkkkkk.", "kkkkkkkkkk", "kkkkkkkkkk", "kkkkkkkkkk", "kkkkkkkkkk", ".kkkkkkkk.", ".kkkkkkk..", "..kkkkk...", "..kkkk....", "...kkk....", "...kk.....", "...kk.....", "....k....."], dict(k="vhide0"), flip=sx > 0)
        p.rows(18, p.cx - 2, ["k..k", "k..k", "k..k"], dict(k="vhide1"))
        return p.out
    b.head = b.add(b.chest, (0, 26, 2), (28, 25, 24), pale(0.02, 2, [art]), offset=(0, 17, 0), rot=q_axis("z", 4), p=2.9)
    b.add(b.head, (0, 0, 2), (22, 14, 20), b.mat("soot", 1.0, -0.8), p=6.0, cast=False)                                 # the dark of its mouth
    jaw = b.add(b.head, (0, -9, 3), (24, 8, 22), pale(-0.04, 4), rot=q_mul(q_axis("z", -5), q_axis("x", 8)), p=2.8)
    ivory = b.mat("mist", 1.2, 0.18)
    for k, x in enumerate((-10, -6, -2, 2, 6, 10)):
        b.curve(b.head, (x, 5.6, 12.4), q_axis("x", 180), [(3, 3, 5 + 2 * (k % 2), 0, 0), (2, 2, 4, 0, 0)], ivory, cast=False)
        b.curve(jaw, (x * 0.94, 2.6, 10.6), B.QI, [(3, 3, 3 + 2 * ((k + 1) % 2), 0, 0), (2, 2, 4, 0, 0)], ivory, cast=False)
    for sx in (1, -1):
        b.eye(b.head, (sx * 7.2, 20.4, 12.8), [".ooooo.", "oyyyyyo", "oyyccyo", "oyyccyo", "oyyyyyo", ".ooooo."], dict(o="cold1", y="cold2", c="cold3"))
        b.add(b.head, (sx * 15.4, 30, -3), (5, 40, 28), ragged(cowl(-0.02, 8 + sx), depth=12, seed=8 + sx), offset=(0, -19, 0), rot=q_axis("z", sx * 5), p=3.2)
        b.add(b.head, (sx * 14.6, 31, 11), (7, 34, 6), ragged(cowl(0.10, 12 + sx), depth=11, seed=12 + sx), offset=(0, -16, 0), rot=q_axis("z", sx * 7), p=2.8)
        for k in range(3):                                                       # wisps that leave it
            b.curve(b.head, (sx * (15 + 2 * k), 27 - 12 * k, -8), q_axis("z", sx * -(38 + 22 * k)), [(8 - k, 5, 9, 0, 0), (6 - k, 4, 7, sx * 16, 0), (3, 3, 6, sx * 18, 0)], cowl(0.14 + 0.08 * k, 20 + k), cast=False)
    b.add(b.head, (0, 31.4, 1), (34, 8, 30), ragged(cowl(0.08, 14), depth=4, seed=15), offset=(0, 1, 0), p=2.7)
    b.curve(b.head, (0, 34, -4), q_mul(q_axis("z", 14), q_axis("x", -18)), [(26, 22, 8, 0, 0), (17, 15, 8, 14, -6), (9, 8, 8, 20, -8), (4, 4, 6, 22, 0)], [cowl(0.06 + 0.05 * k, 30 + k) for k in range(4)])
    for x, y, z, r in ((-26, 34, 6, 3), (-29, 12, 8, 2), (24, 32, 6, 2), (27, 16, 8, 3), (-22, -6, 12, 2), (21, -4, 12, 2), (6, 58, -6, 2)):
        b.add(b.head, (x, y, z), (r, r, r), M3.painted(P, ("violet1", "violet2", "violet2"), contrast=1.0), rot=q_axis("z", 45), p=2.4, cast=False, glow=True)
    return b


def iris(n, keys, slit=0.16, tall=0.78, spokes=17):
    """An eye as wide as a face: rings of light from a dark rim to a bright one, spokes in it, a slit, two glints. A drawing of n by n
    texels in the letters of keys: r the rim, a the shade above, b the body, c the light below, l the spokes, p the slit, g the glint."""
    out = []
    for i in range(n):
        row = ""
        for j in range(n):
            x, y = (j + 0.5) / n * 2 - 1, (i + 0.5) / n * 2 - 1
            r, t = math.hypot(x, y), math.atan2(y, x)
            if r > 1.02:
                ch = "."
            elif (x / slit) ** 2 + (y / tall) ** 2 < 1:
                ch = "p"
            elif r > 0.86:
                ch = "r"
            elif int((t / (2 * math.pi) + 0.5) * spokes * 2) % 2 == 0 and 0.42 < r < 0.80:
                ch = "l"
            else:
                ch = "a" if y < -0.30 else "c" if y > 0.34 else "b"
            if math.hypot(x + 0.36, y + 0.40) < 0.17 or math.hypot(x - 0.42, y - 0.40) < 0.09:
                ch = "g"
            row += ch
        out.append(row)
    return out


def eyeball(b, at, size, white, lid, keys, n, open_=0.30, glow=None):
    """A ball of an eye between two lids, the light of its iris on both."""
    w, h, d = size
    ball = b.block(b.root, at, (w, h, d), white, cut=(4, 9), p=2.0)
    b.eye(ball, (0, 0, d / 2 + 0.7), iris(n, ""), keys)
    up = b.block(ball, (0, h * (0.22 + open_ * 0.26), 0), (w + 6, int(h * 0.36), d + 7), lid(0.10, 1), cut=(3, 6), rot=q_axis("x", 3), p=2.3)
    low = b.block(ball, (0, -h * 0.48, 0), (w + 4, int(h * 0.26), d + 5), lid(0.0, 2), cut=(2, 4), rot=q_axis("x", -4), p=2.3)
    if glow:
        b.sc.glow(ball, (0, 0, d / 2 + 6), P[glow], 17.0, 0.30)
    return ball, up, low


def feelers(b, parent, spots, hide, cup, n=5):
    """Arms that curl: (x, y, z, turn, curl, thick, long) each, with pale cups along the side that is toward us."""
    for q, (x, y, z, turn, curl, thick, long_) in enumerate(spots):
        node, at, rot = parent, (x, y, z), q_axis("z", 180 + turn)
        for k in range(n):
            w = max(2, thick * (1 - 0.17 * k))
            node = b.add(node, at, (w, long_, w), hide(0.05 * k, 30 + 7 * q + k), offset=(0, long_ / 2 - 0.5, 0), rot=rot, p=2.6, cast=False)
            b.add(node, (0, long_ * 0.45, w / 2 + 0.4), (max(2, w * 0.5), max(2, w * 0.5), 1), cup, p=2.2, cast=False)
            at, rot = (0, long_ - 1.2, 0), q_axis("z", curl * (1 + 0.25 * k))


def voideye(w):
    """The void eye: one eye and little else, a lid of black hide over it, five red arms that curl away beneath."""
    b = Beast(w)
    white = b.mat("mist", 1.3, 0.02, [mottle(6.0, 0.06, 3)], [bevel("mist5", "mist0", 0.2)], over=[M3.cracks(P, "vflesh4", size=9.0, width=0.30, seed=8)])
    lid = lambda bias=0.0, k=0: b.mat("scarab", 1.55, bias - 0.26, [mottle(4.0, 0.12, 5 + k)], [bevel("scarab5", "scarab0", 0.5)])
    ball, up, low = eyeball(b, (0, 30, 0), (42, 40, 36), white, lid, dict(r="rose20", a="rose21", b="rose21", c="rose22", l="violet1", p="void", g="glint"), 25, 0.72, "rose21")
    red = lambda bias=0.0, seed=3: b.mat("vflesh", 1.45, bias - 0.22, [mottle(3.0, 0.12, seed)], [bevel("vflesh5", "vflesh0", 0.45)])
    cup = b.mat("vflesh", 1.2, 0.30)
    feelers(b, ball, ((-17, -15, 4, -46, -26, 11, 11), (-8, -20, 8, -14, 24, 11, 11), (5, -21, 8, 12, -22, 11, 11), (16, -16, 4, 44, 26, 11, 11), (-21, 0, -8, -92, -22, 10, 11), (21, 0, -8, 90, 24, 10, 11)), red, cup)
    for k, (x, z, tz) in enumerate(((-17, 2, 40), (-9, 8, 20), (0, 11, 2), (9, 8, -18), (17, 2, -38))):                   # a row of thorns for lashes
        b.curve(up, (x, 6, z), q_mul(q_axis("z", tz), q_axis("x", 16)), [(7, 6, 6, 0, 0), (5, 4, 5, 0, 0), (2, 2, 4, 0, 0)], b.mat("scarab", 1.6, 0.0 + 0.03 * k, [], [bevel("scarab5", "scarab0", 0.6)]), cast=False)
    for sx in (1, -1):                                                         # the rag of a wing behind it
        b.add(ball, (sx * 20, 16, -16), (24, 34, 3), ragged(lid(-0.12, 6), depth=14, seed=20 + sx, width=(3, 5)), offset=(sx * 4, -10, 0), rot=q_axis("z", sx * 24), p=3.0, cast=False)
    return b


def necromancer(w):
    """The void necromancer: a face of bone under a crescent of horn, long red hair, and at her shoulder what she has called back."""
    b = Beast(w)
    robe = lambda bias=0.0, seed=3: b.mat("vhide", 1.55, bias - 0.32, [folds(4.0, 0.18, seed)], [bevel("vhide5", "vhide0", 0.35)])
    bone = lambda bias=0.0, seed=4, dec=(): b.mat("bone", 1.35, bias - 0.04, [mottle(5.0, 0.07, seed)], [*dec, bevel("bone5", "bone0", 0.45, 0.35)])
    hair = lambda bias=0.0, seed=3: b.mat("mane", 1.45, bias - 0.30, [locks(3.2, 0.14, seed, 1.6), combed(seed, 0.12)], [bevel("mane4", "mane0", 0.35)])
    b.torso(robe(-0.04, 5), wide=34, neck=b.mat("vhide", 1.3, -0.10))
    for k, (x, tz) in enumerate(((-15, 34), (-9, 16), (9, -16), (15, -34))):         # a collar of ribs
        b.curve(b.chest, (x, 15, 8), q_mul(q_axis("z", tz), q_axis("x", 12)), [(5, 5, 8, 0, 0), (4, 4, 7, -tz * 0.5, 0), (2, 2, 6, -tz * 0.6, 0)], bone(0.0, 20 + k), cast=False)

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        for sx in (-1, 1):
            j0 = p.cx - 12 if sx < 0 else p.cx + 2
            p.rows(8, j0, ["...kkkkkk.", ".kkkkkkkkk", "kkkkkkkkkk", "kkkkkkkkkk", "kkkkkkkkkk", ".kkkkkkkk.", "..kkkkkk.."], dict(k="void"), flip=sx > 0)
            for k in range(3):                                                 # marks cut under each eye
                j = p.cx + sx * (5 + 3 * k)
                p.put(16, 21 - k, j - 1, j + 1, "vflesh2", 0.9)
        p.rows(16, p.cx - 2, [".kk.", "kkkk", "k..k"], dict(k="bone0"))
        p.put(0, 7, p.cx - 1, p.cx + 1, "vflesh2", 0.9)
        return p.out
    b.head = b.add(b.chest, (0, 23, 2), (28, 24, 24), bone(0.06, 2, [art]), offset=(0, 18, 0), p=3.0)
    b.add(b.head, (0, 5.0, 1), (22, 6, 21), b.mat("vhide", 1.3, -0.06, [mottle(4.0, 0.08, 4)]), p=2.7)                      # her own chin under the bone
    b.add(b.head, (0, 5.6, 11.8), (12, 1.6, 1), M3.painted(P, ("vflesh1", "vflesh2"), contrast=1.0), p=6.0, cast=False)
    for x in (-8, -4, 0, 4, 8):
        b.curve(b.head, (x, 7.6, 12.2), q_axis("x", 180), [(3, 2, 3, 0, 0), (2, 2, 2, 0, 0)], bone(0.10, 6), cast=False)
    for sx in (1, -1):
        rows = ["....oooo", "..ooyyyo", "ooyyccyy", "oyyycccy", ".oyyyyyo", "..oooo.."]
        b.eye(b.head, (sx * 7.2, 19.0, 12.8), [r[::-1] for r in rows] if sx < 0 else rows, dict(o="rose21", y="rose22", c="rose23"), rot=q_axis("z", sx * 5))
        b.add(b.head, (sx * 14.6, 30, -1), (6, 46, 20), ragged(hair(0.0, 10 + sx), depth=10, seed=10 + sx), offset=(0, -21, 0), rot=q_axis("z", sx * 5), p=3.0)
        b.add(b.head, (sx * 14.0, 31, 10), (7, 44, 7), ragged(hair(0.12, 14 + sx), depth=10, seed=14 + sx), offset=(0, -20, 0), rot=q_axis("z", sx * 7), p=2.7)
        b.add(b.head, (sx * 6.4, 31, 13.0), (13, 8, 5), ragged(hair(0.14, 18 + sx), depth=4, seed=18 + sx), offset=(0, -2, 0), rot=q_axis("z", sx * -16), p=2.7)
        b.curve(b.head, (sx * 11, 32, 4), q_mul(q_axis("z", sx * -58), q_axis("x", 4)), [(8, 8, 9, 0, 0), (7, 7, 9, sx * 24, 0), (6, 6, 8, sx * 28, 0), (4, 4, 7, sx * 24, 0), (2, 2, 5, sx * 18, 0)], [bone(-0.10 + 0.05 * k, 30 + k) for k in range(5)])
    b.block(b.head, (0, 30, -2), (32, 8, 27), hair(0.06, 4), cut=2, offset=(0, 2, 0), p=2.5)
    b.add(b.head, (0, 28, -14), (34, 48, 6), ragged(hair(-0.10, 5), depth=10, seed=5), offset=(0, -20, 0), p=3.4)
    b.add(b.head, (0, 32.6, 13.6), (9, 9, 3), M3.painted(P, ("rose20", "rose21", "rose22", "rose23"), contrast=1.6), rot=q_axis("z", 45), p=2.4, cast=False, glow=True)
    # a small dead thing in a cold flame, at her shoulder
    b.eye(b.chest, (25, 30, 14), [".....o......", "....oo...o..", "...ooyo..o..", "..ooyyoo....", ".ooyyyyoo.o.", ".oyyyyyyoo..", "ooyyccyyyoo.", "oyyccccyyyo.", "oyyccccccyoo", "oyycccccccyo", "oyycccccccyo", ".oyyccccyyo.", ".ooyyyyyyoo.", "..oooooooo.."], dict(o="cold1", y="cold2", c="cold3"))
    b.eye(b.chest, (25.4, 28.6, 15.0), [".wwwww.", "wwwwwww", "wkkwkkw", "wkkwkkw", "wwwkwww", ".wwwww.", ".w.w.w."], dict(w="bone5", k="vhide1"), glow=False)
    b.sc.glow(b.chest, (22, 30, 18), P["cold1"], 14.0, 0.40)
    return b


def tentacle(w):
    """The void tentacle: no face at all, a stalk with thorns and at its end a flower of teeth, blue light down its throat."""
    b = Beast(w)
    skin = lambda bias=0.0, seed=3, dec=(): b.mat("vhide", 1.5, bias - 0.24, [mottle(4.0, 0.12, seed)], [*dec, bevel("vhide5", "vhide0", 0.45)])
    lit = M3.painted(P, ("cold0", "cold1", "cold2", "cold2"), contrast=1.3)
    n = b.block(b.root, (-13, -14, -14), (26, 26, 24), skin(-0.08, 5), cut=(3, 6), offset=(0, 13, 0), rot=q_axis("z", -6), p=2.3)
    for k, (w_, tz) in enumerate(((24, -18), (22, -10))):
        b.add(n, (0, 24 if k == 0 else 15, 0), (w_ - 1, 3, w_ - 2), lit, p=2.6, cast=False, glow=True)                      # a band of light at each joint
        n = b.block(n, (0, 25 if k == 0 else 16, 0), (w_, 17, w_ - 1), skin(0.02 * k, 6 + k), cut=(2, 5), offset=(0, 8, 0), rot=q_axis("z", tz), p=2.3)
        for sx, tz2 in ((-1, 62), (1, -62)):
            b.curve(n, (sx * w_ * 0.44, 8, 0), q_axis("z", tz2), [(7, 7, 6, 0, 0), (5, 5, 5, sx * 12, 0), (2, 2, 4, sx * 12, 0)], skin(0.18, 20 + k), cast=False)
    c = b.chest = b.block(b.root, (3, 34, 4), (34, 34, 20), skin(0.0, 3), cut=(3, 7), p=2.2)                                # the bulb behind the mouth
    # the throat, ring in ring
    b.eye(c, (0, 0, 10.8), iris(27, "", slit=0.40, tall=0.40, spokes=9), dict(r="vflesh1", a="vflesh2", b="vflesh2", c="vflesh3", l="vflesh1", p="void", g="vflesh4"), glow=False)
    b.eye(c, (0, 0, 11.6), ["....ooo....", "..ooyyyoo..", ".oyyyyyyyo.", ".oyyycyyyo.", "oyyycccyyyo", "oyyccccyyyo", "oyyycccyyyo", ".oyyycyyyo.", ".oyyyyyyyo.", "..ooyyyoo..", "....ooo...."], dict(o="cold0", y="cold1", c="cold3"))
    ivory = b.mat("bone", 1.2, 0.10)
    for k in range(6):                                                         # six petals round it, each with its own teeth
        a = 30 + 60 * k
        t = math.radians(a)
        petal = b.block(c, (15.5 * math.sin(t), -15.5 * math.cos(t), 8), (17, 17, 9), skin(0.10 + 0.05 * (k % 2), 40 + k), cut=2, offset=(0, -7, 2), rot=q_mul(q_axis("z", a), q_axis("x", -26)), p=2.4)
        b.add(petal, (0, -6.5, 6.8), (12, 12, 1.4), b.mat("vflesh", 1.35, -0.06, [mottle(3.0, 0.12, 50 + k)]), p=2.6, cast=False)
        b.curve(petal, (0, -15, 3), q_axis("x", 180), [(6, 6, 5, 0, 0), (4, 4, 5, 0, 0), (2, 2, 3, 0, 0)], skin(0.24, 60 + k), cast=False)       # a thorn at its end
        for x in (-5, 0, 5):
            b.curve(petal, (x, 1.6 - abs(x) * 0.4, 7), q_axis("x", 40), [(4, 3, 5, 0, 0), (3, 2, 4, 0, 0), (1, 1, 2, 0, 0)], ivory, cast=False)
    b.sc.glow(c, (0, 0, 16), P["cold1"], 15.0, 0.45)
    return b


def fiend(w):
    """The void fiend: a flayed grin inside a helm of beetle's plate whose crest is blades, and the edge of a green sword that lights one side of it."""
    b = Beast(w)
    plate = lambda bias=0.0, seed=3, dec=(): b.mat("scarab", 1.7, bias - 0.30, [mottle(4.0, 0.10, seed)], [*dec, bevel("scarab5", "scarab0", 0.65)])
    raw = lambda bias=0.0, seed=3, dec=(): b.mat("vflesh", 1.4, bias - 0.10, [locks(2.6, 0.14, seed, 0.8)], [*dec, bevel("vflesh5", "vflesh0", 0.3)])
    b.torso(plate(-0.06, 5), wide=42, neck=raw(-0.2, 5))

    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        p = Pen(ctx, rgb)
        p.put(3, 13, 1, p.w - 1, "void", 0.94)
        p.rows(13, p.cx - 3, [".k..k.", "kk..kk", "kk..kk"], dict(k="vflesh0"))
        return p.out
    b.head = b.add(b.chest, (0, 22, 2), (29, 25, 24), raw(0.02, 2, [art]), offset=(0, 17, 0), p=3.0)
    b.add(b.head, (0, 7.0, 1.6), (26, 6, 23), b.mat("gum", 1.0, -0.5), p=6.0, cast=False)
    jaw = b.add(b.head, (0, 0.6, 3), (28, 8, 25), raw(-0.04, 4), rot=q_axis("x", 5), p=2.8)
    ivory = b.mat("bone", 1.2, 0.12)
    for k, x in enumerate((-11, -7.4, -3.7, 0, 3.7, 7.4, 11)):                       # teeth as long as fingers, no lips
        b.curve(b.head, (x, 10.0, 13.0), q_axis("x", 180), [(4, 3, 5, 0, 0), (3, 2, 4 + k % 2, 0, 0)], ivory, cast=False)
        b.curve(jaw, (x * 0.96, 1.6, 12.6), B.QI, [(4, 3, 4, 0, 0), (2, 2, 4 - k % 2, 0, 0)], ivory, cast=False)
    for sx in (1, -1):
        rows = ["......ooo", "...ooyyyo", ".ooyyyccy", "ooyyycccy", ".ooyyyyyo", "...ooooo."]
        b.eye(b.head, (sx * 7.8, 20.6, 13.0), [r[::-1] for r in rows] if sx < 0 else rows, dict(o="toxin1", y="toxin2", c="toxin3"), rot=q_axis("z", sx * 12))
        b.add(b.head, (sx * 8.0, 27.2, 12.6), (17, 7, 7), plate(0.14, 6 + sx), rot=q_axis("z", sx * 19), p=3.0)
        b.add(b.head, (sx * 16.0, 16, 3), (6, 27, 24), plate(0.06, 8 + sx), rot=q_axis("z", sx * -3), p=3.2)                      # the cheeks of the helm, each to a point
        b.add(b.head, (sx * 15.4, 8, 13), (7, 15, 6), plate(0.16, 10 + sx), rot=q_axis("z", sx * 16), p=3.0)
        b.curve(b.head, (sx * 15, 29, -4), q_mul(q_axis("z", sx * -34), q_axis("x", -12)), [(12, 5, 10, 0, 0), (10, 4, 9, sx * 10, 0), (6, 4, 8, sx * 10, 0), (3, 3, 6, sx * 8, 0)], [plate(0.02 + 0.07 * k, 20 + k) for k in range(4)])
        b.block(b.chest, (sx * 24, 13, 0), (20, 14, 26), plate(0.06, 15 + sx), cut=2, offset=(sx * 1, 2, 0), rot=q_axis("z", sx * -16), p=2.6)
        b.curve(b.chest, (sx * 27, 20, 4), q_axis("z", sx * -30), [(8, 8, 7, 0, 0), (5, 5, 6, sx * 6, 0), (2, 2, 5, sx * 6, 0)], plate(0.22, 17 + sx), cast=False)
    b.block(b.head, (0, 29, -1), (31, 9, 27), plate(0.0, 4), cut=2, offset=(0, 2, 0), p=2.6)
    b.curve(b.head, (0, 32, 6), q_axis("x", -20), [(7, 16, 9, 0, 0), (6, 14, 9, 0, -10), (5, 10, 9, 0, -12), (3, 6, 7, 0, -10)], [plate(0.04 + 0.08 * k, 30 + k) for k in range(4)])
    # the sword: a slab of green glass, its light on the helm
    glass = M3.painted(P, ("toxin0", "toxin1", "toxin1", "toxin2", "toxin3"), contrast=1.2, bias=-0.22, values=[M3.plates(size=7.0, bevel=0.10, line=0.12, seed=6)], decorate=[bevel("toxin3", "toxin0", 0.9, 0.6)])
    blade = b.add(b.chest, (27, 2, 12), (9, 62, 4), glass, offset=(0, 31, 0), rot=q_axis("z", 6), p=5.0, cast=False, glow=True)
    b.add(blade, (0, 62, 0), (6, 8, 3), glass, offset=(-1, 3, 0), rot=q_axis("z", 12), p=4.0, cast=False, glow=True)
    b.sc.glow(b.chest, (22, 34, 14), P["toxin1"], 15.0, 0.45)
    return b


def voidbear(w):
    """The voidtaken bear: the bear's own head in the void's colours, lips off its teeth, crystal grown through its brow and its back."""
    b = Beast(w)
    ursine(b, "vhide", "mist", dict(o="violet1", a="violet2", p="violet3"), light=-0.14, calm=False)

    def veins(ctx, rgb):
        if ctx.face not in ("front", "left"):
            return rgb
        p, rng = Pen(ctx, rgb), np.random.default_rng(31)
        for n in range(8):
            i, j, a = float(rng.integers(0, 6)), float(rng.integers(2, p.w - 2)), rng.uniform(0.9, 2.2)
            for _ in range(int(rng.integers(7, 15))):
                p.put(int(i), int(i) + 1, int(j), int(j) + 1, "violet1", 0.9, 1.0, False)
                a += rng.uniform(-0.7, 0.7)
                i, j = i + math.sin(a), j + math.cos(a)
        return p.out
    b.head.mass.material = over(b.head.mass.material, veins)
    ivory = b.mat("bone", 1.15, 0.12)
    b.add(b.snout, (0, -5.6, 5.6), (18, 2, 12), b.mat("gum", 1.0, -0.4), p=5.0, cast=False)
    jaw = b.add(b.head, (0, 1.6, 11), (17, 5, 13), b.mat("mist", 1.25, -0.30, [pelt(3.6, 8.0, 0.08, 9)], [bevel("mist5", "mist0", 0.3)]), offset=(0, -1, 5), rot=q_axis("x", 20), p=2.9)
    b.add(jaw, (0, 1.6, 5.4), (12, 2, 11), b.mat("vflesh", 1.3, 0.06), p=2.8, cast=False)
    for sx in (1, -1):
        b.curve(b.snout, (sx * 7.4, -4.6, 11.6), q_axis("x", 180), [(4, 4, 4, 0, 0), (3, 3, 3, 0, 0), (1, 1, 2, 0, 0)], ivory, cast=False)
        b.curve(jaw, (sx * 5.8, 1.0, 10.6), B.QI, [(3, 3, 4, 0, 0), (2, 2, 3, 0, 0)], ivory, cast=False)
        for k in range(3):
            b.curve(b.snout, (sx * 8.6, -4.8, 7.6 - 3.4 * k), q_axis("x", 180), [(2, 3, 3, 0, 0), (1, 1, 2, 0, 0)], ivory, cast=False)
        b.add(b.snout, (sx * 2.2, -5.6, 11.8), (3, 3, 2), ivory, p=2.6, cast=False)
    shard = M3.painted(P, ("vhide1", "violet0", "violet0", "violet1", "violet1", "violet2"), contrast=1.5, bias=-0.10, decorate=[bevel("violet3", "violet0", 0.8, 0.5)])
    for x, y, z, tz, tx, big in ((0, 29, 4, 4, 8, 1.3), (-7, 29, -2, 22, 0, 1.0), (7, 29, -2, -20, 0, 1.0), (-25, 24, -14, 44, -10, 1.6), (-15, 31, -18, 20, -14, 1.9), (25, 24, -14, -44, -10, 1.5), (15, 31, -18, -22, -14, 1.7)):
        b.curve(b.head, (x, y, z), q_mul(q_axis("z", tz), q_axis("x", tx)), [(7 * big, 6 * big, 7 * big, 0, 0), (5 * big, 5 * big, 6 * big, 0, 0), (3 * big, 3 * big, 4 * big, 0, 0)], shard, cast=False)
    b.sc.glow(b.head, (0, 30, 12), P["violet1"], 11.0, 0.40)
    return b


def voidguardian(w):
    """The void guardian: a temple's watchman in white stone, one bar of violet light for eyes, dead ivy on its brow, a sword to the hilt in its breast."""
    b = Beast(w)

    def carved(ctx, rgb):                                                    # a line cut round each side, a step in from its edge
        if ctx.w < 12 or ctx.h < 10:
            return rgb
        p = Pen(ctx, rgb)
        for a, c, key, amt in ((2, 3, "marble0", 0.75), (3, 4, "marble5", 0.45)):
            p.put(a, c, a, p.w - a, key, amt)
            p.put(p.h - c, p.h - a, a, p.w - a, key, amt)
            p.put(a, p.h - a, a, c, key, amt)
            p.put(a, p.h - a, p.w - c, p.w - a, key, amt)
        return p.out

    def worn(ctx, rgb):                                                      # cracks, and light in the deepest
        p, rng = Pen(ctx, rgb), np.random.default_rng(ctx.w * 3 + ctx.h)
        for _ in range(max(1, ctx.w * ctx.h // 260)):
            i, j, lit = float(rng.integers(0, ctx.h)), float(rng.integers(0, ctx.w)), rng.random() < 0.4
            for _ in range(int(rng.integers(4, 10))):
                p.put(int(i), int(i) + 1, int(j), int(j) + 1, "violet1" if lit else "marble0", 0.85, 1.0, not lit)
                i, j = i + rng.uniform(0.2, 1.2), j + rng.uniform(-1.1, 1.1)
        return p.out
    stone = lambda bias=0.0, seed=3, dec=(): b.mat("marble", 1.55, bias - 0.34, [mottle(5.0, 0.07, seed)], [*dec, worn, bevel("marble5", "marble0", 0.5, 0.35)])
    b.torso(stone(-0.10, 5), wide=46)
    b.head = b.block(b.chest, (0, 21, 1), (34, 27, 29), stone(0.0, 3, [carved]), cut=2, offset=(0, 18, 0), p=3.4)
    b.add(b.head, (0, 31.0, 0.6), (39, 7, 33), stone(0.10, 4, [carved]), offset=(0, 2, 0), p=4.0)                            # the brow, a lintel
    b.add(b.head, (0, 37.4, 0), (30, 7, 26), stone(0.04, 5), offset=(0, 2, 0), p=3.4)
    b.add(b.head, (0, 44, -1), (19, 6, 18), stone(0.10, 6, [carved]), offset=(0, 1.6, 0), p=3.4)
    b.add(b.head, (0, 20.6, 14.8), (32, 13, 2), b.mat("soot", 1.0, -0.8), p=6.0, cast=False)
    for sx in (1, -1):
        rows = ["ooooooo..", "yyyyyyyoo", "yccccyyyo", "yccccyyyo", "yyyyyyyoo", "ooooooo.."]
        b.eye(b.head, (sx * 8.6, 20.6, 16.4), [r[::-1] for r in rows] if sx < 0 else rows, dict(o="violet0", y="violet1", c="violet3"), rot=q_axis("z", sx * 5))
        b.add(b.head, (sx * 15.4, 12.0, 13.4), (8, 13, 7), stone(0.10, 8 + sx), rot=q_axis("z", sx * -5), p=3.2)
        b.block(b.chest, (sx * 26, 14, 0), (24, 18, 28), stone(0.04, 15 + sx, [carved]), cut=2, offset=(sx * 1, 2, 0), rot=q_axis("z", sx * -8), p=3.0)
    b.add(b.head, (0, 15.4, 15.8), (6, 14, 6), stone(0.14, 9), p=3.2)                                                        # a nose like a buttress
    b.block(b.head, (0, 4.6, 2.4), (31, 11, 30), stone(0.02, 7, [carved]), cut=2, p=3.2)
    b.add(b.head, (0, 7.4, 17.8), (17, 2, 1), b.mat("soot", 1.0, -0.8), p=6.0, cast=False)
    ivy = lambda bias=0.0, seed=3: b.mat("vflesh", 1.5, bias - 0.40, [locks(2.6, 0.16, seed, 1.4)], [bevel("vflesh3", "vflesh0", 0.4)])
    for k, (x, y, z, turn, long_) in enumerate(((-17, 34, 14, 6, 14), (-10, 35, 17, -4, 9), (13, 35, 17, 8, 12), (18, 34, 13, -4, 19), (-19.5, 34, 4, 2, 20))):      # the ivy that hangs from the lintel
        b.curve(b.head, (x, y, z), q_axis("z", 180 + turn), [(6, 4, long_ * 0.5, 0, 0), (5, 4, long_ * 0.4, 10, 0), (3, 3, long_ * 0.3, -14, 0)], ivy(0.06 * (k % 2), 20 + k), cast=False)
    for k, (x, y, tz) in enumerate(((-17, 28, 30), (-10, 30, -40), (14, 27, 60), (18, 21, -20), (-3, 36, 90), (6, 37, 10))):
        leaf(b, b.head, (x, y, 19), q_axis("z", tz), 7 if k % 2 else 5, "leaf2")
    # the sword: its hilt before its breast, violet where it went in
    hilt = b.mat("slag", 1.7, -0.06, [], [bevel("slag5", "slag0", 0.7)])
    grip = b.add(b.chest, (19, 16, 21), (5, 22, 5), hilt, offset=(0, 9, 0), rot=q_mul(q_axis("z", -20), q_axis("x", 14)), p=3.0, cast=False)
    b.add(grip, (0, 21, 0), (8, 6, 7), M3.painted(P, ("violet0", "violet1", "violet2", "violet3"), contrast=1.6), p=2.4, cast=False, glow=True)
    b.add(grip, (0, -1, 0), (23, 5, 6), hilt, p=3.4, cast=False)
    b.add(grip, (0, -9, 0), (9, 14, 3), M3.painted(P, ("violet0", "violet1", "violet2", "violet3"), contrast=1.4), p=3.4, cast=False, glow=True)
    b.sc.glow(grip, (0, -4, 2), P["violet1"], 17.0, 0.50)
    for sx in (1, -1):
        b.sc.glow(b.head, (sx * 8, 20, 18), P["violet1"], 8.0, 0.35)
    return b


def greateye(w):
    """The great void eye: the largest of them, an iris of gold and blood with a slit like a door, horns round it, lesser eyes in its lids."""
    b = Beast(w)
    white = b.mat("vflesh", 1.35, -0.06, [mottle(6.0, 0.08, 3)], [bevel("vflesh5", "vflesh0", 0.2)], over=[M3.cracks(P, "coalfire1", size=8.0, width=0.30, seed=8)])
    lid = lambda bias=0.0, k=0: b.mat("vhide", 1.6, bias - 0.34, [M3.plates(size=7.0, bevel=0.16, line=0.10, seed=5 + k), mottle(4.0, 0.08, 5 + k)], [bevel("vhide5", "vhide0", 0.5)])
    ball, up, low = eyeball(b, (0, 30, 0), (48, 46, 38), white, lid, dict(r="coalfire0", a="coalfire1", b="coalfire2", c="lamp2", l="ruby1", p="void", g="glint"), 31, 0.74, "coalfire2")
    cup = b.mat("mist", 1.2, 0.10)
    arm = lambda bias=0.0, seed=3: b.mat("vhide", 1.5, bias - 0.26, [mottle(3.0, 0.12, seed)], [bevel("vhide5", "vhide0", 0.5)])
    feelers(b, ball, ((-20, -16, 2, -50, -24, 13, 11), (-9, -22, 6, -16, 22, 13, 11), (6, -22, 6, 14, -22, 13, 11), (19, -17, 2, 48, 24, 13, 11)), arm, cup)
    horn = lambda k: b.mat("horn", 1.55, -0.12 + 0.06 * k, [mottle(3.0, 0.12, 50 + k)], [bevel("horn5", "horn0", 0.55)])
    for k, (x, y, z, tz, big) in enumerate(((-24, 15, -2, 58, 1.0), (-15, 22, 0, 32, 1.15), (0, 25, 4, 2, 1.35), (15, 22, 0, -30, 1.15), (24, 15, -2, -56, 1.0))):         # a crown of horns
        b.curve(ball, (x, y, z), q_mul(q_axis("z", tz), q_axis("x", 6)), [(10 * big, 9 * big, 7 * big, 0, 0), (7 * big, 7 * big, 6 * big, -tz * 0.16, 0), (4 * big, 4 * big, 6 * big, -tz * 0.18, 0), (2, 2, 4, 0, 0)], [horn(i) for i in range(4)], cast=False)
    small = [".oooo.", "oyyyyo", "oyppyo", "oyppyo", "oyyyyo", ".oooo."]
    for parent, spots in ((up, ((-17, 3.4, 24), (-6, 7.0, 24), (7, 7.0, 24), (18, 3.4, 24))), (low, ((-13, 0.6, 23), (13, 0.6, 23)))):
        for x, y, z in spots:
            b.eye(parent, (x, y, z - 1.2), small, dict(o="rose21", y="rose22", p="void"))
    return b


# who: how each is made, and how the picture is taken: span units tall at the height up, turned a little to `aside`; near: what of it
# the small picture shows (left, top, side in the large one's 512), for those whose face is small in all they wear
CREATURES = {
    # the default road, and the beasts
    "Wolf": dict(make=wolf, span=69, up=35, aside=3.0, halo=0.85),
    "Zombie": dict(make=zombie, span=60, up=40.0),
    "Ghoul": dict(make=ghoul, span=62, up=43.0, near=(66, 66, 388)),
    "Skeleton Archer": dict(make=archer, span=62, up=42.0),
    "Trork Warrior": dict(make=warrior, span=68, up=41.0),
    "Trork Doctor Witch": dict(make=witch, span=72, up=46.0, near=(64, 58, 392)),
    "Trork Chieftain": dict(make=chieftain, span=71, up=43.0, ground="boss"),
    "Aberrant Brute": dict(make=brute, span=64, up=39.0, ground="mini"),
    "Bear": dict(make=bear, span=64, up=37.0, aside=1.0),
    "Owl": dict(make=owl, span=67, up=39.5),
    # the first land's own
    "Trork Sentry": dict(make=sentry, span=69, up=43.0, aside=2.5),
    "Spider": dict(make=spider, span=72, up=22.5, aside=0.5, halo=0.8),
    "Fen Stalker": dict(make=stalker, span=72, up=41.0, aside=1.0, near=(68, 62, 388)),
    "Mosshorn": dict(make=mosshorn, span=78, up=27.0, aside=1.0, near=(76, 58, 384)),
    "Root Spirit": dict(make=rootling, span=72, up=38.0, aside=0.5, near=(66, 60, 388)),
    "Hedera": dict(make=hedera, span=74, up=48.0, ground="mini", near=(66, 54, 390)),
    # the second land's
    "Goblin Scrapper": dict(make=scrapper, span=66, up=40.0, aside=1.0),
    "Goblin Mace": dict(make=mace, span=69, up=43.0, aside=1.0),
    "Goblin Lobber": dict(make=lobber, span=68, up=40.0, aside=2.5),
    "Goblin Guardian": dict(make=guardian, span=68, up=41.0, aside=0.5),
    "Goblin Miner": dict(make=miner, span=67, up=42.0, aside=1.0),
    "Goblin Thief": dict(make=thief, span=67, up=40.5, aside=1.5),
    "Goblin Burner": dict(make=burner, span=72, up=43.5, aside=0.5),
    "Goblin Food Bearer": dict(make=bearer, span=72, up=46.0, aside=1.0),
    "Magma Toad": dict(make=toad, span=74, up=28.0, aside=1.0, near=(66, 60, 390)),
    "Firesteel Golem": dict(make=golem, span=72, up=41.0, ground="mini", near=(68, 70, 384)),
    "Feastmaster": dict(make=feastmaster, span=77, up=44.0, aside=1.5, ground="boss", near=(64, 48, 396)),
    # the third land's
    "Void Larva": dict(make=larva, span=70, up=23.0, aside=0.0, halo=0.8, near=(70, 62, 390)),
    "Void Crawler": dict(make=crawler, span=72, up=22.0, aside=2.0),
    "Voidtaken Goblin": dict(make=voidgoblin, span=66, up=41.0, aside=0.5),
    "Void Spectre": dict(make=spectre, span=74, up=42.0, aside=0.5, halo=0.8, near=(66, 66, 384)),
    "Void Eye": dict(make=voideye, span=74, up=27.0, aside=0.0, halo=0.8, view=dict(az=-13.0, el=5.0)),
    "Void Necromancer": dict(make=necromancer, span=69, up=42.0, aside=1.5, near=(70, 66, 384)),
    "Void Tentacle": dict(make=tentacle, span=78, up=32.0, aside=1.0, halo=0.8, near=(74, 58, 388)),
    "Void Fiend": dict(make=fiend, span=74, up=43.0, aside=1.5, near=(66, 70, 384)),
    "Voidtaken Bear": dict(make=voidbear, span=72, up=40.0, aside=1.0, ground="mini", near=(66, 58, 392)),
    "Void Guardian": dict(make=voidguardian, span=80, up=42.0, aside=1.0, ground="boss", near=(66, 58, 388)),
    "Great Void Eye": dict(make=greateye, span=86, up=31.0, aside=0.0, ground="boss", view=dict(az=-13.0, el=5.0)),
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


def code_of(name):
    """What a portrait is made by: the tools, its own words, its colours. One creature redrawn does not paint the others again."""
    w, h = CREATURES[name], hashlib.sha1()
    others = {v["make"].__name__ for v in CREATURES.values()} - {w["make"].__name__} | {"sheet", "beside", "board", "discs", "code_of", "small"}
    kept = []
    for part in re.split(r"\n(?=\S)", open(os.path.abspath(__file__), encoding="utf-8").read()):       # each statement of this file that stands at its edge
        m = re.match(r"(?:def|class) (\w+)|(\w+)(?:, \w+)* = ", part)
        if m and not (m.group(1) in others or m.group(2) in ("P", "CREATURES")):
            kept.append(part)
    src = "\n".join(kept)
    h.update(src.encode())
    h.update(repr([(k, [float(x) for x in v]) for k, v in sorted(P.items()) if '"' + k.rstrip("0123456789") in src]).encode())
    h.update(repr(sorted((k, v) for k, v in w.items() if k not in ("make", "near"))).encode())
    for f in ("faces5.py", "bust3.py", "blocky.py", "sculpt.py", "mat3.py"):
        h.update(open(os.path.join(HERE, f), "rb").read())
    return h.hexdigest()[:16]


def face(name, size=128):
    """A portrait at a size, kept in the painters' cache by the code that makes it."""
    path = os.path.join(CACHE, "creature-%s-%s.png" % (name.replace(" ", ""), code_of(name)))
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


def beside(names, out, per=5):
    """Theirs over ours, small and round, on the two cloths of the rail: is any of ours weaker?"""
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 13)
    lines = [(F.small, list(F.PEOPLE)[i:i + per], (38, 78, 112)) for i in range(0, 10, per)] + [(small, names[i:i + per], (116, 24, 40)) for i in range(0, len(names), per)]
    im = Image.new("RGB", (8 + per * 291, 124 * len(lines)), (30, 30, 30))
    d = ImageDraw.Draw(im)
    for y, (of, ns, cloth) in enumerate(lines):
        d.rectangle([0, y * 124, im.width, y * 124 + 123], fill=cloth)
        for i, n in enumerate(ns):
            r = discs(of, n)
            im.paste(r, (8 + i * 291, y * 124 + 7), r)
            d.text((8 + i * 291 + 104, y * 124 + 105), n, font=f, fill=(255, 250, 230))
    im.save(out)
    print("wrote", out)


def board(names, out):
    """Both on one picture: beside the band's, small; then each large."""
    beside(names, OUT + "creatures_beside.png")
    sheet(names, OUT + "creatures.png", big=277)
    a, b = Image.open(OUT + "creatures_beside.png"), Image.open(OUT + "creatures.png")
    im = Image.new("RGB", (max(a.width, b.width), a.height + b.height), (54, 70, 58))
    im.paste(a, (0, 0))
    im.paste(b, (0, a.height))
    im.save(out, optimize=True)
    print("wrote", out, im.size)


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
    elif args and args[0] == "board":
        board(list(CREATURES), args[1])
    else:
        sheet([a for a in args if a in CREATURES] or list(CREATURES), OUT + "creatures.png")
