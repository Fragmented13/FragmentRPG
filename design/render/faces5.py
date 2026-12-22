"""The ten of the band as portraits (Dec 22, 2026): who stands for a hero on the turn rail, on a plate and on a page, in place of
the class's mark. Each is a bust of our own: a block head with hair, hat and clothes built from boxes and painted here, by the
craft of the Mage's hat (bust3.py: blocky.py, sculpt.py, mat3.py), seen three quarters on like the game's own pictures of its
creatures, on the ground of their class's mark, so that the hue still says the class.

They are drawn after the words of src/main/resources/rpg/heroes.json (hair, eyes, skin, what they wear), not after the game's
pieces: no texel and no box here is Hytale's. A person whose look changes there is changed in PEOPLE below.

python3 faces5.py [name ...]     a sheet: each large, and at the sizes the screen shows it (out/p3/faces.png)
python3 faces5.py views <name>   one from three sides, with its texture

kit3.py takes face(name) for Face_<Name> (128) and small(name) for FaceS_<Name> (48): the same picture nearer.
"""
import hashlib
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import blocky as B
import mat3 as M3
import sculpt as S
from blocky import Node, q_axis, q_mul
from bust3 import folds, grain, locks, mottle, ragged, shade_of, sheen, shot

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/home/claude/render/out/p3/"
CACHE = os.environ.get("RPG_PAINT_CACHE", "/home/claude/.cache/fragment-rpg/paint")
N = 512


def ramp(name, *cols):
    return {"%s%d" % (name, i): c for i, c in enumerate(cols)}


P = S.pal(**{
    # skin, from a cool plum shadow to a warm light
    **ramp("fair", "6a3a4c", "a0604e", "d49068", "f0ba90", "fbd9b4", "fff2dc"),
    **ramp("tan", "4c2a3c", "824c3e", "b87850", "d89e70", "edc094", "fde4c4"),
    **ramp("dark", "221026", "42222c", "683c34", "8c5842", "ad7654", "d29c74"),
    **ramp("deep", "1c0f22", "38232a", "593a34", "7c5742", "9c7652", "c49c72"),
    # hair
    **ramp("umber", "120a18", "221320", "3a2024", "553028", "784a34", "a87650"),
    **ramp("silver", "3a4268", "66739a", "9eabc6", "d0d9e8", "eef2f8", "fdfeff"),
    **ramp("ginger", "42101e", "7e261c", "b8441a", "e27026", "f89e40", "ffd284"),
    **ramp("raven", "07060f", "100f20", "1c1c34", "2d2f4e", "484d72", "7a82aa"),
    **ramp("curl", "1e0a16", "3c141e", "642420", "8e3e28", "b66034", "e29a5e"),
    **ramp("bark", "0e0912", "1c0f18", "301a1c", "482a22", "684030", "966c4a"),
    **ramp("copper", "44141c", "8a3018", "c6541a", "ee802c", "fdac4c", "ffdc94"),
    **ramp("brown", "160a16", "2a141e", "442222", "623628", "865438", "b4845a"),
    **ramp("blond", "54343a", "8c6040", "be924e", "e2bc6a", "f6da92", "fff4cc"),
    # cloth, leather, metal
    **ramp("plum", "160a2a", "2e1650", "4a247a", "6a3aa2", "9060c6", "bc94e4"),
    **ramp("night", "0a0c26", "141c4a", "203070", "304a98", "4c6ebe", "80a0e0"),
    **ramp("green", "061a16", "0e3422", "1a522c", "2c743a", "4a9a4c", "80c46c"),
    **ramp("wine", "200614", "44101e", "701c28", "9c2e34", "c44c48", "e88470"),
    **ramp("white", "4a4a70", "7c80a4", "b2b8ce", "dcdfe8", "f4f4f4", "ffffff"),
    **ramp("hide", "1c0e12", "38201a", "5c3826", "845636", "ac7a4c", "d4a874"),
    **ramp("cream", "54445a", "8c7a72", "c0ac88", "e2d2a6", "f6ecc8", "fffbe8"),
    **ramp("yellow", "5a2c10", "965214", "d28a1c", "f4ba34", "ffdc6c", "fff4b8"),
    **ramp("steel", "1e2442", "404c74", "6e7ca2", "a0aeca", "d2dcea", "f8fcff"),
    **ramp("cobalt", "0c1236", "1a2a62", "2c4890", "4870b8", "78a2da", "b8d8f6"),
    **ramp("orange", "42140e", "80300e", "bc5a14", "e6862c", "fab258", "ffdc9c"),
    **ramp("coat", "180d10", "301c18", "4e3022", "6e4830", "926644", "ba9066"),
    **ramp("black", "07070e", "12131f", "20222f", "323546", "4a4f64", "707894"),
    **ramp("gold", "4a260a", "875312", "cb8c24", "f0be46", "ffe288", "fffad6"),
    **ramp("royal", "0d0932", "17175c", "222c98", "2f44c2", "4664dc", "6c90f2"),
    **ramp("moss", "08200e", "123c18", "1e5c22", "30802e", "52a644", "8cd068"),
    # eyes: the iris from its shaded top to its lit foot
    **ramp("honey", "7a3a0a", "d68c1e", "ffd866"), **ramp("blue", "1a4490", "3a96e0", "9adcff"), **ramp("leaf", "14562c", "3cae52", "aef088"),
    **ramp("nut", "3c1a12", "86461f", "d08a48"),
    **dict(lash="1c1220", pupil="100c18", eyewhite="f6f3ec", glint="ffffff", lip="c8705e", rose="b2404e", mouth="5e2426", blush="ec8a78", freckle="b46a44",
    gemlo="1c4aa8", gem="4ea2f4", gemhi="d6f2ff", star="ffe9a0"),
})
K6 = lambda name: tuple("%s%d" % (name, i) for i in range(6))


# ------------------------------------------------------------------------------------------------ what is painted on a face
def stubble(rgb, h, w, col):
    """A day's beard: a shadow that grows toward the jaw, its upper edge broken up, the mouth's own place left a little lighter."""
    for i in range(h - 12, h):
        for j in range(w):
            t = (i - (h - 12)) / 12.0
            k = 0.40 * min(1.0, 0.25 + t) * (1.0 if (i * 7 + j * 5) % 3 else 0.62)
            if i < h - 9 and (i + j) % 2:
                k = 0
            rgb[i, j] = rgb[i, j] * (1 - k) + col * k


def features(w):
    """The painter of a head's front: brows, two large eyes, a shadow under the nose, a mouth, and what is this person's own."""
    iris, brow, thick = w["eyes"], w["hair"] if w.get("brow") is None else w["brow"], w.get("brows", 2)
    lashes, mouth = w.get("lashes", False), w.get("mouth", "calm")
    skin = w["skin"]

    def art(ctx, rgb):
        h, ww = ctx.h, ctx.w
        if ctx.face in ("left", "right") and w.get("stubble"):
            stubble(rgb, h, ww, P[w["hair"] + "2"])
        if ctx.face != "front":
            return rgb
        s = shade_of(ctx)
        out = rgb.copy()
        cx, y = ww // 2, 13                                                    # y: the row of the lid

        def put(i0, i1, j0, j1, key, k=1.0, amt=1.0):
            j0, j1 = max(0, j0), min(ww, j1)
            a = P[key] * k * s[i0:i1, j0:j1]
            out[i0:i1, j0:j1] = a if amt >= 1 else out[i0:i1, j0:j1] * (1 - amt) + a * amt

        # the sockets: a breath of shade over the eyes, so that they sit in the head
        for sx in (-1, 1):
            e0 = cx - 11 if sx < 0 else cx + 3
            put(y - 1, y + 1, e0 - 1, e0 + 9, skin + "2", 1.0, 0.55)
        if w.get("stubble"):
            stubble(out, h, ww, P[w["hair"] + "2"])
        for sx in (-1, 1):
            e0 = cx - 11 if sx < 0 else cx + 3                                  # an eye is eight wide and seven high
            put(y, y + 7, e0, e0 + 8, "eyewhite")
            put(y + 1, y + 2, e0, e0 + 8, "eyewhite", 0.78)                      # the lid's shade on it
            i0 = e0 + 2
            put(y + 1, y + 3, i0, i0 + 5, iris + "0")
            put(y + 3, y + 5, i0, i0 + 5, iris + "1")
            put(y + 5, y + 7, i0, i0 + 5, iris + "2")
            put(y + 2, y + 6, i0 + 1, i0 + 4, "pupil")
            out[y + 2:y + 4, i0:i0 + 2] = P["glint"]                             # glints make their own light
            out[y + 5, i0 + 4] = P["glint"] * 0.5 + P[iris + "2"] * 0.5
            put(y, y + 1, e0, e0 + 8, "lash")                                   # the lash line, a wing at its outer corner
            if lashes:
                put(y - 1, y, e0, e0 + 8, "lash", 1.0, 0.75)
                o = e0 - 1 if sx < 0 else e0 + 8
                put(y - 1, y + 1, o, o + 1, "lash")
                put(y - 2, y - 1, o - (1 if sx < 0 else 0), o + (1 if sx < 0 else 2), "lash", 1.0, 0.8)
            put(y + 7, y + 8, e0 + 1, e0 + 7, skin + "2", 1.0, 0.8)               # the lower lid
            for j in range(9):                                                  # the brow: thick, its inner end lower
                col = (e0 - 1 if sx < 0 else e0) + j
                inner = j >= 5 if sx < 0 else j <= 3
                rise = w.get("lift", 0) * (1 if sx > 0 else 0)                   # one brow a little higher, for some
                top = y - 4 - thick + (1 if inner else 0) + w.get("frown", 0) * (1 if inner else 0) - rise
                put(top, top + thick, col, col + 1, brow + ("2" if brow in ("silver", "ginger", "copper") else "1"), 1.0 if j % 3 else 0.84)
        put(y + 7, y + 9, cx - 2, cx + 2, skin + "1", 1.0, 0.75)                 # under the nose
        m = h - 7
        if mouth == "smile":
            put(m, m + 1, cx - 4, cx + 4, "mouth")
            put(m - 1, m, cx - 5, cx - 4, "mouth")
            put(m - 1, m, cx + 4, cx + 5, "mouth")
            put(m + 1, m + 2, cx - 3, cx + 3, "lip", 1.05)
        elif mouth == "grin":
            put(m - 1, m + 2, cx - 4, cx + 5, "mouth")
            put(m - 1, m, cx - 3, cx + 4, "eyewhite")
            put(m - 2, m - 1, cx + 5, cx + 6, "mouth")
        elif mouth == "wry":
            put(m, m + 1, cx - 4, cx + 3, "mouth")
            put(m - 1, m, cx + 3, cx + 6, "mouth")
            put(m + 1, m + 2, cx - 2, cx + 2, skin + "4")
        else:
            put(m, m + 1, cx - 4, cx + 4, "mouth")
            put(m + 1, m + 2, cx - 3, cx + 3, "rose" if w.get("lips") else skin + "4", 1.0, 0.9)
        if w.get("lips") and mouth != "grin":
            put(m - 1, m, cx - 2, cx + 2, "rose", 1.0, 0.8)
        yy, xx = np.mgrid[0:h, 0:ww]
        if w.get("blush", True):
            for sx in (-1, 1):
                b = (yy >= y + 8) & (yy <= y + 10) & (np.abs(xx - (cx + sx * 10)) <= 3)
                out[b] = out[b] * 0.62 + P["blush"] * 0.38 * s[b]
        if w.get("freckles"):
            for i, j in ((8, -12), (9, -9), (10, -11), (8, -6), (8, 11), (9, 8), (10, 10), (9, 13), (8, 5), (7, 0), (7, -2)):
                put(y + i, y + i + 1, cx + j, cx + j + 1, "freckle")
        return out
    return art


def trims(key="gold", front=True, foot=False, width=3):
    """A coat's opening edged in gold: two bands down its front; foot: a band along the piece's lower edge."""
    def dec(ctx, rgb):
        s, h, ww = shade_of(ctx), ctx.h, ctx.w
        if front and ctx.face == "front" and ww > 20:
            cx = ww // 2
            for j0 in (cx - 3 - width, cx + 3):
                for k in range(width):
                    rgb[:, j0 + k] = P[key + ("4" if k == 0 else "3" if k < width - 1 else "1")] * s[:, j0 + k]
            rgb[:, cx - 3:cx + 3] = rgb[:, cx - 3:cx + 3] * 0.55
        if foot and ctx.face not in ("top", "bottom"):
            for k, i in enumerate((h - 3, h - 2, h - 1)):
                rgb[i] = P[key + "421"[k]] * s[i]
        return rgb
    return dec


def edge_of(key="gold"):
    """The upper edge of a collar in another colour."""
    def dec(ctx, rgb):
        if ctx.face in ("top", "bottom"):
            return rgb
        s = shade_of(ctx)
        rgb[0] = P[key + "4"] * s[0]
        rgb[1] = P[key + "2"] * s[1]
        return rgb
    return dec


def plate_lines(ctx, rgb):
    """Plate: a bright line under its upper edge, a dark one over its lower, a rivet at each end."""
    if ctx.face in ("top", "bottom") or ctx.h < 6:
        return rgb
    s = shade_of(ctx)
    rgb[1] = rgb[1] * 0.35 + P["steel5"] * 0.65 * s[1]
    rgb[ctx.h - 2] = rgb[ctx.h - 2] * 0.45
    for j in (2, ctx.w - 3):
        rgb[ctx.h // 2, j] = P["gold4"]
    return rgb


def sewn(ctx, rgb):
    """The star hat's felt: small gold stars, and a stitched hem."""
    if ctx.face in ("top", "bottom") or ctx.w < 9 or ctx.h < 7:
        return rgb
    s = shade_of(ctx)
    rng = np.random.default_rng(ctx.w * 7 + ctx.h)
    for _ in range(2):
        x, y = int(rng.integers(3, ctx.w - 3)), int(rng.integers(2, ctx.h - 3))
        rgb[y, x - 1:x + 2] = P["star"] * s[y, x - 1:x + 2]
        rgb[y - 1:y + 2, x] = P["star"] * s[y - 1:y + 2, x]
    for i in range(1, ctx.w - 1, 2):
        rgb[ctx.h - 2, i] = P["royal5"] * s[ctx.h - 2, i]
    return rgb


def clasp(ctx, rgb):
    """The star hat's band of gold: a blue stone at its front, studs along it."""
    s, h, ww = shade_of(ctx), ctx.h, ctx.w
    if ctx.face in ("top", "bottom"):
        return rgb
    rgb[0], rgb[h - 1] = P["gold4"] * s[0], P["gold0"] * s[h - 1]
    for j in range(3, ww - 1, 5):
        rgb[h // 2, j] = P["gold5"]
    if ctx.face == "front":
        cx = ww // 2
        rgb[0:h, cx - 5:cx + 5] = P["gold1"] * s[0:h, cx - 5:cx + 5]
        rgb[1:h - 1, cx - 3:cx + 3] = P["gem"]
        rgb[1:3, cx - 3:cx + 1] = P["gemhi"]
        rgb[h - 2, cx - 3:cx + 3] = P["gemlo"]
    return rgb


def buckle(ctx, rgb):
    """A leather band with a square brass buckle at its front."""
    s, h, ww = shade_of(ctx), ctx.h, ctx.w
    if ctx.face in ("top", "bottom"):
        return rgb
    rgb[0], rgb[h - 1] = P["hide4"] * s[0], P["hide0"] * s[h - 1]
    if ctx.face == "front":
        cx = ww // 2
        rgb[0:h, cx - 4:cx + 4] = P["gold3"] * s[0:h, cx - 4:cx + 4]
        rgb[0, cx - 4:cx + 4] = P["gold5"]
        rgb[2:h - 1, cx - 2:cx + 2] = P["hide0"]
    return rgb


def rows_of(depth=0.34, width=5.0):
    """Hair in tight rows that run from the brow back over the head."""
    def f(ctx, v):
        pl = ctx.mass.local(ctx.P)
        u = pl[..., 0] / width + 100.5
        fr = u - np.floor(u)
        v = np.where(fr < 0.26, v - depth, v + 0.10 * np.sin(fr * math.pi))
        k = np.floor((pl[..., 2] + pl[..., 1]) / 2.4)
        return v + np.where(k % 2 == 0, 0.07, -0.05)
    return f


# ------------------------------------------------------------------------------------------------------------- the busts
class Bust:
    def __init__(self, w):
        self.w = w
        # the light stands before the face, up and to the left: the front is lit, the side of the head falls into shade
        self.sc = S.Sculpt(light=(-0.30, 0.72, 0.80), ambient=0.35, diffuse=0.37, noise_seed=7, noise_amp=0.0, spot=0.12, ao=0.44, ao_range=3.4)
        self.root = Node("Root")
        self.skin = self.mat(w["skin"], 1.05, 0.05, [mottle(7.0, 0.05, 2)])
        self.hair = self.mat(w["hair"], 1.45, w.get("hairlight", 0.0), [locks(4.2, 0.11, w.get("seed", 3), 0.9), sheen(0.34, 0.20, 0.13)])
        self.n = 0

    def mat(self, key, contrast=1.3, bias=0.0, values=(), dec=None):
        return M3.painted(P, K6(key), contrast=contrast, bias=bias, values=list(values), decorate=dec)

    def cloth(self, key, dec=None, bias=0.0, seed=5):
        return self.mat(key, 1.35, bias - 0.15, [folds(5.5, 0.15, seed)], dec)

    def metal(self, key, dec=plate_lines, bias=0.02):
        return self.mat(key, 1.75, bias - 0.16, [mottle(8.0, 0.05, 4)], dec)

    def add(self, parent, pivot, size, material, offset=(0, 0, 0), rot=B.QI, p=2.8, cast=True, name=None, glow=False):
        self.n += 1
        n = self.sc.rounded(parent, name or "N%d" % self.n, pivot, size, bevel=0, offset=offset, rot=rot, p=p, material=material)
        n.mass.cast_ao = cast
        n.shape.shading = "fullbright" if glow else "flat"
        return n

    # --- the parts everybody has
    def body(self, chest, shoulders=None, wide=40, dec=None):
        w = self.w
        self.chest = self.add(self.root, (0, 0, 0), (wide, 18, 21), chest, offset=(0, 9, 0), p=3.2)
        sh = shoulders or chest
        for sx in (1, -1):
            self.add(self.chest, (sx * (wide / 2), 16, 0), (15, 12, 23), sh, offset=(sx * 2, -4, 0), rot=q_axis("z", sx * -9), p=2.6)
        self.add(self.chest, (0, 18, 0), (13, 7, 12), self.skin, offset=(0, 3, 0), p=3.0)
        self.head = self.add(self.chest, (0, 22, 0), (32, 31, 29),
                             M3.painted(P, K6(w["skin"]), contrast=1.1, bias=0.06, values=[mottle(7.0, 0.04, 2)], decorate=[features(w)]), offset=(0, 15.5, 1), p=3.6)
        self.add(self.head, (0, 12.5, 15.5), (4, 4, 3), self.mat(w["skin"], 1.0, 0.10), offset=(0, 0, 1), p=2.4)
        for sx in (1, -1):
            self.add(self.head, (sx * 16.6, 12.5, 0), (3, 8, 6), self.skin, p=2.6, cast=False)

    def collar(self, key, trim=None, lean=22):
        for sx in (1, -1):
            self.add(self.chest, (sx * 9, 17, 10), (13, 12, 2.4), self.cloth(key, [edge_of(trim)] if trim else None, 0.04), offset=(sx * 1, 4.5, 0),
                     rot=q_mul(q_axis("y", sx * 26), q_axis("x", 14)), p=6.0, cast=False)
        self.add(self.chest, (0, 18, -8), (30, 11, 3), self.cloth(key, [edge_of(trim)] if trim else None, -0.05), offset=(0, 5, 0), p=6.0, cast=False)

    def scarf(self, key, tail=True):
        m = self.cloth(key, None, 0.03, 8)
        self.add(self.chest, (0, 19, 2), (32, 8, 27), m, offset=(0, 1, 0), rot=q_axis("x", 5), p=2.6)
        self.add(self.chest, (3, 16, 10), (27, 7, 9), m, offset=(0, 1, 0), rot=q_axis("z", -8), p=2.4)
        if tail:
            self.add(self.chest, (9, 16, 14), (8, 20, 3), m, offset=(0, -9, 0), rot=q_axis("z", 6), p=4.0)

    # --- hair, by boxes that carry locks
    def crown(self, h=7, wide=35, deep=33, up=27.5, dz=0.0):
        """The hair over the skull."""
        return self.add(self.head, (0, up, dz), (wide, h, deep), self.hair, offset=(0, h / 2 - 0.5, 0), p=2.7)

    def back(self, drop=20, wide=35, thick=7, seed=2, z=-13.5, rag=5):
        return self.add(self.head, (0, 31, z), (wide, drop, thick), ragged(self.hair, depth=rag, seed=seed), offset=(0, -drop / 2, 0), p=4.0)

    def sides(self, drop=14, deep=20, z=-4, thick=4, seed=3, rag=4, x=16.6):
        for sx in (1, -1):
            self.add(self.head, (sx * x, 31, z), (thick, drop, deep), ragged(self.hair, depth=rag, seed=seed + sx), offset=(0, -drop / 2, 0), p=4.0)

    def fringe(self, pieces, z=15.6):
        """Locks over the brow: (x, width, drop, lean) each."""
        for i, (x, wide, drop, lean) in enumerate(pieces):
            self.add(self.head, (x, 31.5, z), (wide, drop, 4.6), ragged(self.hair, depth=max(2, drop // 3), seed=20 + i, width=(2, 3)), offset=(0, -drop / 2, 0.6),
                     rot=q_axis("z", lean), p=2.8)

    def beard(self, drop=2, high=10, moustache=True, wide=33.6, chin=False, rag=3):
        """A beard round the lower face, its mouth left free; chin: on the chin alone."""
        hair = ragged(self.mat(self.w["hair"], 1.45, self.w.get("hairlight", 0.0) - 0.06, [locks(3.4, 0.11, 9, 0.9)]), depth=rag, seed=31, width=(2, 3))
        if chin:
            self.add(self.head, (0, 0, 16), (15, high, 3), hair, offset=(0, high / 2 - drop, 0.6), p=2.6)
            self.add(self.head, (0, 9.6, 16), (13, 3, 2.6), hair, offset=(0, 0, 0.6), p=2.8)
            return
        for sx in (1, -1):                                                      # the cheeks, up to the ears
            self.add(self.head, (sx * 16.4, high + 5, 2), (3.4, high + 7, 20), hair, offset=(0, -(high + 7) / 2 + 1, 0), p=4.0)
            self.add(self.head, (sx * 11.6, high, 15.6), (9.6, high + 3, 3.4), hair, offset=(0, -(high + 3) / 2 + 1, 0.6), p=3.2)
        self.add(self.head, (0, 4.4, 15.8), (17, 7 + drop, 4.2), hair, offset=(0, -(7 + drop) / 2 + 1, 0.8), p=2.8)
        self.add(self.head, (0, -0.5, 2), (wide - 2, 4 + drop, 27), hair, offset=(0, -1, 0), p=3.4)
        if moustache:
            for sx in (1, -1):
                self.add(self.head, (sx * 4.6, 10.2, 16.4), (9.4, 3.4, 3), hair, offset=(0, 0, 0.7), rot=q_axis("z", sx * -9), p=2.8)


def quince(w):
    b = Bust(w)
    b.body(b.cloth("plum", [trims()]), b.cloth("plum", [trims(front=False, foot=True)]))
    b.collar("plum", "gold")
    b.back(18, seed=2)
    b.sides(17, 22, -3, seed=3)
    b.fringe([(-11, 9, 10, -8), (-3, 9, 8, 5), (5, 8, 10, -4), (12, 8, 9, 10)])
    for sx in (1, -1):                                                          # tousled: locks that stand out under the brim
        b.add(b.head, (sx * 18, 26, 6), (4, 11, 8), ragged(b.hair, depth=4, seed=60 + sx), offset=(0, -4, 0), rot=q_axis("z", sx * 24), p=2.8)
    glasses(b, "nut")
    brim = b.add(b.head, (0, 27, 0), (58, 3.4, 56), b.mat("royal", 1.45, -0.06, [mottle(6.0, 0.09, 3)]), offset=(0, 1.6, 0), rot=q_mul(q_axis("x", -9), q_axis("z", 4)), p=8.0)
    b.add(brim, (0, 3, 0), (36, 6, 36), b.mat("gold", 1.45, 0.0, [], [clasp]), offset=(0, 3, 0), p=6.0)
    felt = lambda: b.mat("royal", 1.5, -0.04, [mottle(5.0, 0.08, 4), folds(3.4, 0.10, 5)], [sewn])
    c1 = b.add(brim, (0, 9, 0), (32, 13, 32), felt(), offset=(0, 6.5, 0), rot=q_mul(q_axis("x", -4), q_axis("z", -4)), p=4.4)
    c2 = b.add(c1, (0, 13, 0), (25, 12, 25), felt(), offset=(0, 6, 0), rot=q_mul(q_axis("x", -8), q_axis("z", -10)), p=4.4)
    b.add(c2, (0, 12, 0), (17, 12, 17), felt(), offset=(0, 6, 0), rot=q_mul(q_axis("x", -10), q_axis("z", -20)), p=4.0)
    return b


def glasses(b, key):
    """Round spectacles, cut in blocks: a rim round each eye, a bridge, an arm along the temple."""
    m = b.mat(key, 1.2, 0.0) if key + "3" in P else M3.painted(P, ("hide1", "hide2", "hide3", "hide4"), contrast=1.2)
    y, z = 13.6, 17.2
    for sx in (1, -1):
        cx = 7.0 if sx > 0 else -7.0
        for dy in (5.2, -5.2):
            b.add(b.head, (cx, y + dy, z), (9.4, 1.6, 1.4), m, p=8.0, cast=False)
        for dx in (5.4, -5.4):
            b.add(b.head, (cx + dx, y, z), (1.6, 9.4, 1.4), m, p=8.0, cast=False)
        b.add(b.head, (sx * 16.8, y + 2.5, 8), (1.2, 1.8, 19), m, p=8.0, cast=False)
    b.add(b.head, (0, y + 1.0, z), (3.6, 1.6, 1.4), m, p=8.0, cast=False)


def yarrow(w):
    b = Bust(w)
    b.body(b.cloth("night", [trims()]), b.cloth("night", [trims(front=False, foot=True)]))
    b.collar("night", "gold")
    b.crown(6.5, 35, 33)
    b.back(44, 37, 7, rag=7)
    b.sides(40, 21, -4, 5, rag=7)
    b.fringe([(-10.5, 13, 13, -13), (-2.5, 9, 7, -12), (7, 12, 9, 13), (14, 7, 15, 9)])
    for sx in (1, -1):                                                          # two long strands before the shoulders
        b.add(b.head, (sx * 16.5, 24, 10), (6, 40, 7), ragged(b.hair, depth=7, seed=70 + sx), offset=(0, -20, 0), rot=q_axis("z", sx * 3), p=2.8)
    band = b.add(b.head, (0, 31.6, 1), (36, 2.6, 34.6), b.mat("steel", 1.5, -0.16), rot=q_axis("x", 5), p=7.0, cast=True)
    for x, h, big in ((0, 8.4, 1), (-6, 5.4, 0), (6, 5.4, 0), (-11.5, 3.6, 0), (11.5, 3.6, 0)):   # the circlet's points, a blue stone in each
        b.add(band, (x, 1, 17), (3.0 + big, h, 1.8), b.mat("steel", 1.5, -0.12), offset=(0, h / 2 - 0.6, 0), p=6.0, cast=False)
        b.add(band, (x, 2.2 if not big else 4.2, 18.1), (2.6 + big, 2.6 + big, 1.4), M3.painted(P, ("gemlo", "gem", "gem", "gemhi"), contrast=1.4), p=2.4, cast=False, glow=True)
    return b


def barnaby(w):
    b = Bust(w)
    b.body(b.cloth("green", [trims(width=2)]), b.cloth("green"), wide=46)
    b.collar("green", "gold")
    b.crown(6, 35, 33)
    b.back(16, seed=2)
    b.sides(13, 20, -4, seed=3)
    for x, h, lean in ((-11, 11, 13), (-4, 14, 8), (4, 15, 2), (11, 12, -7)):          # the quiff: locks swept up and back from the brow
        b.add(b.head, (x, 31, 12), (9, h, 11), b.hair, offset=(0, h / 2 - 1, 0), rot=q_mul(q_axis("x", -16), q_axis("z", lean)), p=2.6)
    for x, h in ((-7, 9), (1, 11), (9, 9)):
        b.add(b.head, (x, 33, 2), (9, h, 13), b.hair, offset=(0, h / 2 - 1, 0), rot=q_axis("x", -24), p=2.6)
    b.beard(5, 11, rag=4)
    return b


def hester(w):
    b = Bust(w)
    b.body(b.cloth("wine", [trims("black", width=4)]), b.cloth("wine"))
    b.collar("wine", None)
    b.add(b.chest, (0, 16, 8.4), (13, 9, 4), b.cloth("black", None, 0.06), offset=(0, 2, 0), p=4.0)
    b.crown(6, 34.5, 32.5)
    b.back(15, seed=2)
    b.sides(16, 18, -4, seed=3)
    b.fringe([(-12, 11, 15, -16), (-4, 12, 11, -20), (5, 11, 6.5, -14), (13, 6, 13, 8)])
    knot = b.add(b.head, (0, 34, -9), (12, 7, 12), b.mat("wine", 1.4, 0.06), offset=(0, 3, 0), rot=q_axis("x", -18), p=2.6)
    tail = b.add(knot, (0, 6, 0), (17, 13, 15), b.hair, offset=(0, 5, 0), rot=q_mul(q_axis("x", -12), q_axis("z", 12)), p=2.4)
    b.add(tail, (4, 6, -4), (14, 26, 9), ragged(b.hair, depth=8, seed=44), offset=(3, -10, 0), rot=q_axis("z", 24), p=2.6)
    for sx in (1, -1):
        b.add(b.head, (sx * 17.6, 7.2, 3), (2, 3.6, 2), b.mat("gold", 1.4, 0.1), p=2.4, cast=False)
    return b


def linnet(w):
    b = Bust(w)
    b.body(b.cloth("white", [trims(width=3)]), b.cloth("white", [trims(front=False, foot=True)]))
    b.collar("white", "gold")
    b.crown(7, 36, 34)
    b.back(38, 40, 9, rag=6)
    rng = np.random.default_rng(5)
    for sx in (1, -1):                                                          # curls: knots of hair, each turned its own way
        for k in range(7):
            y, r = 30 - 5.2 * k, 9.5 + (k % 2) * 1.8
            b.add(b.head, (sx * (17.4 + (k % 3) * 1.4 + 0.35 * k), y, 3 - 2.2 * (k % 3)), (r * 0.9, r, r * 1.2), b.hair, rot=q_mul(q_axis("z", float(rng.uniform(-38, 38))), q_axis("y", 20 * k)), p=2.2)
    b.fringe([(-10.5, 11, 12, -18), (-2, 9, 7, -14), (6.5, 10, 8, 15), (13, 7, 13, 12)])
    knot = b.add(b.head, (-3, 34, 8), (6, 6, 6), b.cloth("yellow", None, 0.08), offset=(0, 2, 0), p=2.2)      # the ribbon: a bow stood on the crown
    for sx in (1, -1):
        loop = b.add(knot, (sx * 2, 2.5, 0), (12, 9.5, 5), b.cloth("yellow", None, 0.10, 6), offset=(sx * 6, 3, 0), rot=q_axis("z", sx * 24), p=2.4)
        b.add(loop, (sx * 9, 5, 0), (6, 6.5, 4), b.cloth("yellow", None, 0.14, 7), offset=(0, 1.5, 0), rot=q_axis("z", sx * 30), p=2.4)
    b.add(b.head, (0, 32.6, 6), (36.4, 2.6, 6), b.cloth("yellow", None, 0.04), p=6.0, cast=False)
    return b


def cobb(w):
    b = Bust(w)
    b.body(b.cloth("white", None, -0.02), b.cloth("white", None, 0.0), wide=43)
    for sx in (1, -1):                                                          # the vest over the shirt
        b.add(b.chest, (sx * 14, 9, 0), (17, 18.6, 22.6), b.cloth("hide", None, 0.02), p=4.2)
    b.scarf("cream")
    b.crown(5.5, 34, 32)
    b.back(13, seed=2)
    b.sides(10, 20, -4, 3.4, seed=3, rag=2)
    b.fringe([(-12, 8, 7, 10), (12, 8, 7, -10), (5, 5, 9, 14)])
    knot = b.add(b.head, (0, 34, -4), (8, 4, 8), b.mat("cream", 1.3, 0.0), offset=(0, 1, 0), p=2.6)
    b.add(knot, (0, 3, 0), (14, 11, 13), b.hair, offset=(0, 4.5, 0), rot=q_axis("z", -8), p=2.2)
    return b


def nell(w):
    b = Bust(w)
    b.body(b.metal("steel"), b.metal("steel"), wide=42)
    for sx in (1, -1):                                                          # pauldrons, one plate over another
        b.add(b.chest, (sx * 23, 13, 0), (17, 7, 25), b.metal("steel", bias=0.06), offset=(sx * 1, 3, 0), rot=q_axis("z", sx * -14), p=2.8)
    b.scarf("yellow")
    b.crown(6.5, 35.5, 33.5)
    b.back(18, seed=2)
    b.sides(19, 21, -3, 4.6, seed=3)
    b.fringe([(-11, 12, 15, -11), (-3, 11, 10, -14), (6, 11, 8, 12), (13.5, 7, 16, 8)])
    for sx in (1, -1):                                                          # a braid before each shoulder: knots, each smaller
        for k in range(5):
            r = 9.6 - 0.8 * k
            b.add(b.head, (sx * (18.4 + 0.5 * k), 9 - 6.4 * k, 9 + 0.6 * k), (r, 7.6, r), b.mat(w["hair"], 1.45, 0.02, [locks(2.6, 0.20, 12 + k)]), rot=q_axis("z", sx * (16 if k % 2 else -16)), p=2.2)
        b.add(b.head, (sx * 20.6, -23.4, 11.6), (7, 3, 7), b.mat("yellow", 1.3, 0.06), p=2.6, cast=False)
    return b


def otto(w):
    b = Bust(w)
    b.body(b.metal("cobalt"), b.metal("cobalt"), wide=46)
    for sx in (1, -1):
        b.add(b.chest, (sx * 25, 13, 0), (18, 8, 26), b.metal("steel", bias=-0.02), offset=(sx * 1, 3, 0), rot=q_axis("z", sx * -13), p=2.8)
        b.add(b.chest, (sx * 25, 8, 0), (19, 6, 26), b.metal("cobalt", bias=0.04), offset=(sx * 1, 1, 0), rot=q_axis("z", sx * -9), p=2.8)
    b.add(b.chest, (0, 17, 1), (27, 7, 24), b.metal("steel", bias=-0.02), offset=(0, 1.5, 0), p=3.0)          # the gorget
    b.crown(6, 35, 33)
    b.back(16, seed=2)
    b.sides(15, 20, -4, seed=3)
    for x, h, lean in ((-12, 8, 18), (-6, 10, 10), (0, 9, 2), (6, 11, -8), (12, 9, -16)):      # short hair flicked up over the brow
        b.add(b.head, (x, 31.5, 12), (7.4, h, 10), b.hair, offset=(0, h / 2 - 1, 0), rot=q_mul(q_axis("x", 8), q_axis("z", lean)), p=2.5)
    b.beard(3, 11, rag=3)
    return b


def kit(w):
    b = Bust(w)
    b.body(b.cloth("green", None, 0.02), b.cloth("orange", None, 0.02))
    b.add(b.chest, (0, 13, 1), (43, 9, 25), b.cloth("orange", [trims(front=False, foot=True)], 0.04), offset=(0, 1, 0), p=3.0)
    b.add(b.chest, (0, 17, 2), (30, 7, 25), b.cloth("orange", None, 0.08, 9), offset=(0, 1, 0), p=2.6)
    b.back(40, 37, 7, rag=7)
    b.sides(36, 21, -3, 4.8, rag=7)
    b.fringe([(-11, 10, 14, -10), (-3, 9, 8, -9), (6, 10, 9, 11), (13.5, 7, 15, 8)])
    for sx in (1, -1):
        b.add(b.head, (sx * 16.8, 24, 10), (5.4, 34, 7), ragged(b.hair, depth=7, seed=80 + sx), offset=(0, -17, 0), rot=q_axis("z", sx * 3), p=2.8)
    brim = b.add(b.head, (0, 27.5, 0), (55, 3.4, 50), b.mat("moss", 1.45, 0.0, [mottle(6.0, 0.09, 3)]), offset=(0, 1.6, 0), rot=q_mul(q_axis("x", -9), q_axis("z", -4)), p=7.0)
    for sx in (1, -1):                                                          # the brim turned up at its sides
        b.add(brim, (sx * 26, 2, 0), (7, 3, 42), b.mat("moss", 1.4, 0.05, [mottle(6.0, 0.08, 6)]), offset=(sx * 2, 1, 0), rot=q_axis("z", sx * 30), p=6.0, cast=False)
    b.add(brim, (0, 3, 0), (36, 5, 35), b.mat("hide", 1.35, -0.06, [], [buckle]), offset=(0, 2.5, 0), p=6.0)
    top = b.add(brim, (0, 7.5, 0), (34, 13, 33), b.mat("moss", 1.45, 0.02, [mottle(5.0, 0.10, 4), folds(4.0, 0.10, 5)]), offset=(0, 6, 0), rot=q_axis("x", -3), p=3.6)
    b.add(top, (0, 12, 0), (30, 4, 20), b.mat("moss", 1.4, 0.06, [mottle(5.0, 0.09, 8)]), offset=(0, 1, 0), p=3.0)
    f = b.add(brim, (-19.6, 5, 10), (2.4, 11, 6), b.mat("orange", 1.4, 0.08), offset=(0, 5, 0), rot=q_mul(q_axis("z", 16), q_axis("x", -22)), p=2.6, cast=False)
    b.add(f, (0, 10, 0), (2.2, 15, 9), ragged(b.mat("orange", 1.5, 0.12, [locks(1.8, 0.16, 5)]), depth=3, seed=9), offset=(0, 7, -1), rot=q_axis("x", -20), p=2.4, cast=False)
    return b


def amos(w):
    b = Bust(w)
    b.body(b.cloth("coat", [trims("hide", width=4)]), b.cloth("coat"), wide=43)
    b.collar("coat", "hide", 24)
    b.add(b.chest, (0, 16, 8.4), (14, 9, 4), b.cloth("cream", None, 0.0), offset=(0, 2, 0), p=4.0)
    rows = b.mat(w["hair"], 1.35, w["hairlight"] + 0.02, [rows_of()])
    b.add(b.head, (0, 27.5, 0), (34.5, 8, 32.5), rows, offset=(0, 3.4, 0), p=2.7)
    for i, x in enumerate((-13, -8, -3, 2, 7, 12)):                                # the rows themselves, a finger high
        b.add(b.head, (x + 0.5, 34.6, 0.5), (3.4, 2.6, 31), b.mat(w["hair"], 1.4, w["hairlight"] + 0.08, [rows_of(0.1, 60)]), p=2.6, cast=False)
        b.add(b.head, (x + 0.5, 30.4, 16.6), (3.4, 6.4, 2.6), b.mat(w["hair"], 1.4, w["hairlight"] + 0.05, [rows_of(0.1, 60)]), p=2.6, cast=False)
    b.add(b.head, (0, 31, -13.5), (34, 17, 6), rows, offset=(0, -8, 0), p=4.0)
    for sx in (1, -1):
        b.add(b.head, (sx * 16.6, 30, -4), (3.2, 13, 20), rows, offset=(0, -6, 0), p=4.0)
    b.beard(3, 9, chin=True, rag=2)
    b.add(b.chest, (-19, 15, -13), (9, 26, 7), b.mat("hide", 1.3, 0.0), offset=(0, 8, 0), rot=q_axis("z", 14), p=3.0)      # the quiver, three shafts in it
    for k, dx in enumerate((-2.6, 0.4, 3.0)):
        b.add(b.chest, (-23.4 + dx, 34, -13 + k), (1.6, 14, 1.6), b.mat("cream", 1.2, 0.0), offset=(0, 5, 0), rot=q_axis("z", 14), p=4.0, cast=False)
        b.add(b.chest, (-26 + dx, 43.5, -13 + k), (4.4, 7, 1.4), b.mat("orange" if k != 1 else "white", 1.3, 0.08), offset=(0, 2, 0), rot=q_axis("z", 14), p=4.0, cast=False)
    return b


# who: their looks (heroes.json's words), and how the picture is taken: span units tall at the height up, turned a little to `aside`
PEOPLE = {
    "Quince": dict(make=quince, cls="Mage", skin="fair", hair="umber", eyes="honey", mouth="wry", lift=1, hairlight=-0.10, span=62, up=48, aside=0.5),
    "Yarrow": dict(make=yarrow, cls="Mage", skin="fair", hair="silver", eyes="blue", brows=1, lashes=True, lips=True, mouth="calm", hairlight=0.06, span=58, up=43),
    "Barnaby": dict(make=barnaby, cls="Warrior", skin="fair", hair="ginger", eyes="blue", mouth="grin", span=62, up=43.5, seed=6),
    "Hester": dict(make=hester, cls="Warrior", skin="dark", hair="raven", eyes="honey", brows=1, brow="raven", lashes=True, lips=True, mouth="calm", frown=1, blush=False, hairlight=-0.17, span=60, up=44.5, aside=1.5),
    "Linnet": dict(make=linnet, cls="Healer", skin="fair", hair="curl", eyes="leaf", brows=1, lashes=True, mouth="smile", span=62, up=44.5),
    "Cobb": dict(make=cobb, cls="Healer", skin="tan", hair="bark", eyes="nut", stubble=True, mouth="calm", blush=False, hairlight=-0.08, span=58, up=42.5),
    "Nell": dict(make=nell, cls="Tank", skin="fair", hair="copper", eyes="leaf", brows=1, lashes=True, freckles=True, mouth="smile", span=58, up=40.5),
    "Otto": dict(make=otto, cls="Tank", skin="fair", hair="brown", eyes="blue", mouth="calm", frown=1, hairlight=-0.10, span=61, up=42.5, blush=False),
    "Kit": dict(make=kit, cls="Ranger", skin="fair", hair="blond", eyes="leaf", brow="hide", brows=1, lashes=True, mouth="wry", span=64, up=46.5, aside=0.5),
    "Amos": dict(make=amos, cls="Ranger", skin="deep", hair="raven", eyes="honey", mouth="calm", blush=False, hairlight=-0.20, span=57, up=42),
}
VIEW = dict(az=-27.0, el=7.0)


def bust(name):
    """The model and its texture."""
    w = PEOPLE[name]
    b = w["make"](w)
    b.sc.finalize([b.root])
    atlas, _w, _h = B.pack_atlas([b.root], width=256)
    return B.to_json([b.root]), atlas, B.count_nodes([b.root])


def cut_out(name, size=N, **view):
    w = PEOPLE[name]
    model, atlas, _n = bust(name)
    v = dict(VIEW, **view)
    return shot(model, atlas, az=v["az"], el=v["el"], look=(w.get("aside", 0), v.get("up", w["up"]), 2), span=v.get("span", w["span"]), size=size)


def ground(cls):
    """The ground of a class's mark, alone: its hue says whose the face is."""
    import brush3
    import paint3
    import paint4
    dark, mid = {"Mage": paint3.MAGE_GROUND[:2], "Warrior": paint4.G_BLOOD, "Healer": paint4.G_GOLD, "Tank": paint4.G_NAVY, "Ranger": paint4.G_LEAF}[cls]
    g = brush3.slab(dark, mid, seed=14, focus=(0.52, 0.46), cells=8, kind="burst", reach=0.80, rays=9, lift=1.15)
    return Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA").resize((N, N), Image.LANCZOS)


def picture(name):
    """The portrait: the bust on its class's ground, a dark edge round it in the ground's own hue, its shadow, a little light behind."""
    import paint3
    w = PEOPLE[name]
    im, layer = ground(w["cls"]), cut_out(name)
    light = {"Mage": (150, 120, 255), "Warrior": (255, 130, 90), "Healer": (255, 214, 130), "Tank": (120, 170, 255), "Ranger": (130, 230, 150)}[w["cls"]]
    im = paint3.glow(im, layer, light, 34, 0.55)
    im = paint3.cast(im, layer, dark=0.5)
    a = layer.getchannel("A")
    edge = Image.new("RGBA", (N, N), tuple(int(c * 0.10) for c in light) + (0,))
    edge.putalpha(a.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.2)))
    im.alpha_composite(edge)
    im.alpha_composite(layer)
    return im


def face(name, size=128):
    """A portrait at a size, kept in the painters' cache by the code that makes it."""
    h = hashlib.sha1()
    for f in ("faces5.py", "bust3.py", "blocky.py", "sculpt.py", "mat3.py"):
        h.update(open(os.path.join(HERE, f), "rb").read())
    path = os.path.join(CACHE, "face-%s-%s.png" % (name, h.hexdigest()[:16]))
    if os.path.exists(path):
        im = Image.open(path).convert("RGBA")
    else:
        im = picture(name)
        os.makedirs(CACHE, exist_ok=True)
        im.save(path)
    return im if size == N else im.resize((size, size), Image.LANCZOS)


def small(name, size=48):
    """The portrait for a small place (the rail, a plate, a mark): nearer, so that the eyes still read."""
    w = PEOPLE[name]
    x0, y0, side = w.get("near", (58, 74, 420))
    return face(name, N).crop((x0, y0, x0 + side, y0 + side)).resize((size, size), Image.LANCZOS)


def sheet(names, out):
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 18)
    cols, big = min(5, len(names)), 300
    cw, ch = big + 14, big + 118
    im = Image.new("RGB", (cols * cw + 14, ((len(names) + cols - 1) // cols) * ch + 14), (54, 70, 58))
    d = ImageDraw.Draw(im)
    for i, n in enumerate(names):
        x, y = 14 + (i % cols) * cw, 14 + (i // cols) * ch
        a = face(n, N)
        im.paste(a.resize((big, big), Image.LANCZOS).convert("RGB"), (x, y))
        px = x
        for s in (96, 75, 48):                                  # the small picture as it is kept, on his screen, on a 1080 one
            im.paste(small(n, s).convert("RGB"), (px, y + big + 6))
            px += s + 8
        d.text((x + 246, y + big + 14), n, font=f, fill=(255, 250, 230))
    im.save(out)
    print("wrote", out, len(names))


if __name__ == "__main__":
    args = sys.argv[1:]
    os.makedirs(OUT, exist_ok=True)
    if args and args[0] == "views":
        n = args[1]
        model, atlas, count = bust(n)
        im = Image.new("RGBA", (3 * 400 + 300, 420), (54, 70, 58, 255))
        w = PEOPLE[n]
        for i, (az, el) in enumerate(((-27, 7), (0, 4), (40, 14))):
            im.alpha_composite(shot(model, atlas, az=az, el=el, look=(0, w["up"], 2), span=w["span"] + 14, size=400), (i * 400, 10))
        t = Image.fromarray(atlas, "RGBA")
        im.alpha_composite(t.resize((280, int(280 * t.height / t.width)), Image.NEAREST).crop((0, 0, 280, 400)), (1210, 10))
        im.convert("RGB").save(OUT + "face_views.png")
        print(n, count, "nodes")
    else:
        names = [a for a in args if a in PEOPLE] or list(PEOPLE)
        sheet(names, OUT + "faces.png")
