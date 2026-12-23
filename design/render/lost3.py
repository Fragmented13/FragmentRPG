"""The eleven lost things: what comes home after a won run and stands on home's shelf (Dec 22, 2026).

Each is what the story says it is (design/story/scenes.txt, "what is on the shelf"): the flagstone Otto stood on, Cobb's
hourglass, Barnaby's temper in a red jar, Quince's red thread, Kit's compass, the folded note for Hester, Yarrow's dark bottle,
Amos's notched stick, Nell's tin, the light that sings for Linnet, and the old stick with the keeper's name.

Models in the game's format for a block: 32 units and 32 texels to a block, the origin in the middle of the floor, the
front toward +z. One texture each, 64 wide or 128. Painted with the craft the band's pieces are painted with (gear3.py).

  python3 lost3.py                  a sheet to look at: out/p3/lost3.png (the shelf by itself, and each from nearer)
  python3 lost3.py export <assets>  Common/Blocks/FragmentRPG/Lost/<Name>.blockymodel and .png; the blocks themselves are
                                    written by tools/home_assets.py
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
import bust3
import mat3 as M3
import sculpt as S
from blocky import Node, Shape, q_axis, q_mul

P = S.pal(
    s0="1c2027", s1="3a4148", s2="5b646a", s3="7f898c", s4="a4adab", s5="cdd3c9",            # flagstone
    w0="1f100d", w1="3f2116", w2="673a20", w3="91592f", w4="ba8147", w5="e0b271",            # walnut
    b0="42240e", b1="7e4e14", b2="c48826", b3="ecbe48", b4="ffe794",                         # brass
    g0="5a3208", g1="a8640f", g2="e39a24", g3="ffcb52", g4="fff0a8",                         # sand and light
    r0="2c0610", r1="5f0d18", r2="9d1a1f", r3="d23a2c", r4="f2715a", r5="ffb29a",            # red
    c0="5b4632", c1="92795a", c2="c5ad84", c3="e8d7b0", c4="fbf2d8",                         # paper and cloth
    n0="07081a", n1="131a3d", n2="22306a", n3="3b559b", n4="6f94cf", n5="c5e0f7",            # dark glass
    a0="26404a", a1="4c7480", a2="86b2b8", a3="c1e0df", a4="f0fcf8",                         # clear glass
    t0="1f262c", t1="435058", t2="72838a", t3="a5b5b8", t4="dbe6e4",                         # tin
    e0="28402a", e1="47703a", e2="7aa648", ink="35241c")
STONE, WALNUT, BRASS, SAND, RED, PAPER, NIGHT, GLASS, TIN = ([k + str(i) for i in range(n)] for k, n in
                                                           (("s", 6), ("w", 6), ("b", 5), ("g", 5), ("r", 6), ("c", 5), ("n", 6), ("a", 5), ("t", 5)))


class Thing:
    """One of them: boxes on a root at the middle of the floor."""

    def __init__(self, seed=3, light=(-0.40, 0.85, 0.55), ambient=0.60, diffuse=0.48):
        self.sc = S.Sculpt(light=light, ambient=ambient, diffuse=diffuse, noise_seed=seed, noise_amp=0.0, spot=0.10, ao=0.30, ao_range=2.2)
        self.root = Node("Lost")
        self.n = 0

    def box(self, at, size, paint, on=None, rot=B.QI, p=6.0, offset=(0, 0, 0), shading="flat", stretch=None):
        self.n += 1
        n = self.sc.rounded(on or self.root, "B%d" % self.n, at, size, bevel=0, offset=offset, rot=rot, p=p, material=paint)
        n.shape.shading = shading
        if stretch:
            n.shape.stretch = stretch
        return n

    def flat(self, at, w, h, rows, keys, on=None, rot=B.QI, shading="fullbright"):
        """A little drawing cut out of a sheet: rows of letters, each a colour, a dot for nothing."""
        self.n += 1
        n = Node("Q%d" % self.n, pivot=at, rot=rot, shape=Shape("quad", (w, h), shading=shading, double_sided=True))
        n.shape.painter = drawn(rows, keys)
        return (on or self.root).add(n)

    def done(self):
        self.sc.finalize([self.root])
        return self.root


def drawn(rows, keys):
    def paint(face, w, h):
        img = np.zeros((h, w, 4), np.uint8)
        for y, r in enumerate(rows[:h]):
            for x, c in enumerate(r[:w]):
                if c != ".":
                    img[y, x, :3], img[y, x, 3] = np.clip(P[keys[c]], 0, 255), 255
        return img
    return paint


def paint(keys, contrast=1.45, bias=0.0, grain=0.05, deco=()):
    return M3.painted(P, tuple(keys), contrast=contrast, bias=bias - 0.17, values=[bust3.mottle(5.0, 0.06, 3), bust3.grain(1.6, grain, 4)], decorate=list(deco))


def art(face, rows, keys, x0=0, y0=0, lit=True):
    """A decoration: a drawing laid on one face of a box, its left upper corner at a texel, in that face's own light."""
    def deco(ctx, rgb):
        if ctx.face != face:
            return rgb
        s = bust3.shade_of(ctx) if lit else np.ones((ctx.h, ctx.w, 1), np.float32)
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c != "." and 0 <= y + y0 < ctx.h and 0 <= x + x0 < ctx.w:
                    rgb[y + y0, x + x0] = P[keys[c]] * s[y + y0, x + x0]
        return rgb
    return deco


def edge(key, amt=0.55, sides="tb"):
    """A rubbed edge along the top of the upright faces (and their foot, darker)."""
    def deco(ctx, rgb):
        if ctx.face in ("front", "back", "left", "right") and ctx.h > 2:
            s = bust3.shade_of(ctx)
            if "t" in sides:
                rgb[0] = rgb[0] * (1 - amt) + P[key] * s[0] * amt
            if "b" in sides:
                rgb[-1] = rgb[-1] * 0.72
        return rgb
    return deco


# ---------------------------------------------------------------------------------------------- the eleven

def otto():
    """A flagstone with two footprints worn into it, leaning so that they can be seen."""
    t = Thing(5)

    def feet(ctx, rgb):
        if ctx.face not in ("front", "back"):
            return rgb
        x, y = ctx.P[..., 0], ctx.P[..., 1] - 11
        for k, cx in enumerate((-5.0, 5.0)):
            u, v = x - cx - 0.10 * y * (1 if k else -1), y
            sole, heel = (u / 3.5) ** 2 + ((v - 3.2) / 5.2) ** 2, (u / 2.7) ** 2 + ((v + 6.2) / 2.6) ** 2
            for d, mid in ((sole, 3.2), (heel, -6.2)):
                deep = np.clip(0.46 + 0.05 * (mid + 4 - v), 0.42, 0.80)
                rgb = np.where((d < 1)[..., None], rgb * deep[..., None], rgb)
                rgb = np.where(((d >= 1) & (d < 1.6) & (v < mid))[..., None], rgb * 0.5 + P["s5"] * 0.5, rgb)
        crack = np.abs(x * 0.8 + y * 0.35 - 7.5 + 1.2 * np.sin(y * 0.9)) < 0.55
        return np.where((crack & (y > -2))[..., None], P["s0"], rgb)
    m = paint(STONE, 1.5, 0.04, 0.10, [feet])
    a = t.box((0, 0, 1), (24, 23, 5), m, offset=(0, 11.5, 0), rot=q_axis("x", -13), p=9.0)
    t.box((-10.5, 22, 0), (5, 3, 4), paint(STONE, 1.5, 0.0, 0.1), on=a, rot=q_axis("z", 12))
    t.box((9.5, 1.5, 6), (5, 3, 4), paint(STONE, 1.5, -0.04, 0.1), rot=q_axis("y", 25))
    t.box((-9, 1, 6.5), (3, 2, 3), paint(STONE, 1.5, 0.06, 0.1), rot=q_axis("y", -20))
    return t.done()


def cobb():
    """An hourglass, nearly full: hardly any of it has run."""
    t = Thing(6)
    wood, brass = paint(WALNUT, 1.5, 0.03, 0.09, [edge("w5")]), paint(BRASS, 1.5, 0.06)
    for y in (1.5, 26.5):
        t.box((0, y, 0), (17, 3, 17), wood, p=9.0)
        t.box((0, y + (2 if y < 9 else -2), 0), (13, 1, 13), brass, p=7.0)
    for x in (-6, 6):
        for z in (-6, 6):
            t.box((x, 14, z), (2, 22, 2), brass)

    def fill(level, heap):
        """Sand up to a level, glass over it, a shine down the left of every upright face."""
        def deco(ctx, rgb):
            s = bust3.shade_of(ctx)
            y = ctx.P[..., 1]
            lvl = level + (heap * np.clip(1 - (np.abs(ctx.P[..., 0]) + np.abs(ctx.P[..., 2])) / 9, 0, 1) if heap else 0)
            sand = S.ramp([(i / 4, P[k]) for i, k in enumerate(SAND)], np.clip(0.50 + 0.35 * (s[..., 0] - 0.7) + 0.05 * ((ctx.P[..., 0] * 7 + y * 5) % 3 - 1), 0, 1))
            rgb = np.where((y < lvl)[..., None], sand, rgb)
            rgb = np.where(((y >= lvl) & (y < lvl + 1))[..., None] & (heap == 0), P["g4"], rgb)
            if ctx.face in ("front", "back", "left", "right") and ctx.w > 5:
                rgb[1:-1, 1] = rgb[1:-1, 1] * 0.35 + P["a4"] * 0.65
            return rgb
        return deco
    up, low = paint(GLASS, 1.2, 0.05, 0.0, [fill(23.2, 0)]), paint(GLASS, 1.2, 0.05, 0.0, [fill(5.0, 3.0)])
    t.box((0, 21, 0), (10, 7, 10), up, p=3.4)
    t.box((0, 16.5, 0), (6, 2, 6), up, p=3.4)
    t.box((0, 14, 0), (2, 3, 2), paint(SAND, 1.2, 0.2, 0.0))
    t.box((0, 11.5, 0), (6, 2, 6), low, p=3.4)
    t.box((0, 7, 0), (10, 7, 10), low, p=3.4)
    return t.done()


def barnaby():
    """A temper: a red jar with its lid tied down, cracked, and never quite standing still."""
    t = Thing(7)

    def hot(ctx, rgb):
        """What shines through the cracks."""
        if ctx.face in ("top", "bottom"):
            return rgb
        u, y = (ctx.P[..., 0] if ctx.face in ("front", "back") else ctx.P[..., 2]), ctx.P[..., 1]
        k = np.abs(u - 2.5 + 2.2 * np.sin(y * 0.9 + 0.4)) < 0.6
        j = (np.abs(y - 9 - 0.7 * (u - 2)) < 0.55) & (u > 1) & (u < 6)
        glow = (k | j) & (y > 4) & (y < 16)
        return np.where(glow[..., None], P["g3"], np.where((np.roll(glow, 1, 1) | np.roll(glow, -1, 1))[..., None], P["r5"] * 0.5 + rgb * 0.5, rgb))
    red = paint(RED, 1.6, 0.02, 0.03, [hot])
    j = t.box((0, 0.5, 0), (18, 13, 18), red, offset=(0, 8, 0), rot=q_mul(q_axis("z", -7), q_axis("y", 14)), p=3.2)
    t.box((0, 1, 0), (14, 3, 14), paint(RED, 1.6, -0.06, 0.03), on=j, p=3.2)
    t.box((0, 15.5, 0), (13, 3, 13), red, on=j, p=3.0)
    cloth = paint(PAPER, 1.4, 0.0, 0.10, [lambda ctx, rgb: np.where(((ctx.P[..., 0] + ctx.P[..., 2]) % 5 < 1.2)[..., None], rgb * 0.62 + P["r2"] * 0.38, rgb)])
    t.box((0, 18, 0), (14, 2, 14), cloth, on=j, p=4.0)
    t.box((0, 19.5, 0), (11, 2, 11), paint(WALNUT, 1.4, 0.0, 0.08), on=j, p=3.0)
    t.box((0, 21.5, 0), (15, 3, 15), cloth, on=j, p=3.0)
    t.box((2, 17, 7.5), (2, 5, 1), paint(WALNUT, 1.4, 0.12, 0.08), on=j, rot=q_axis("z", 14))
    return t.done()


def quince():
    """A ball of red thread, left in the middle."""
    t = Thing(8)

    def wound(ctx, rgb):
        """Threads round and round, another way on every side, each round of them lit along its back."""
        a, b, c = ctx.P[..., 0], ctx.P[..., 1], ctx.P[..., 2]
        d = {"front": a + b * 0.55, "back": a - b * 0.55, "left": c * 0.6 + b, "right": c * 0.6 - b, "top": a * 0.4 + c, "bottom": a + c}[ctx.face]
        band = np.floor((a * 0.3 + c * 0.3 + b * 0.2 + 40) / 5) % 2
        k = np.floor(d + band * 1.5) % 3
        return rgb * np.where(k == 0, 0.62, np.where(k == 1, 1.0, 1.16))[..., None]
    red = paint(RED, 1.5, 0.06, 0.0, [wound])
    b = t.box((-1, 10, -1), (19, 13, 13), red, p=3.0, rot=q_axis("y", 18))
    t.box((0, 0, 0), (13, 19, 13), red, on=b, p=3.0, stretch=(0.98, 1, 0.98))
    t.box((0, 0, 0), (13, 13, 19), red, on=b, p=3.0, stretch=(0.96, 0.98, 1))
    t.box((0, 0, 0), (16, 16, 16), red, on=b, p=3.0, stretch=(0.98, 0.98, 0.98))
    end = paint(RED, 1.2, 0.2, 0.0)
    for x, z, n, a in ((6, 8.5, 9, 60), (11, 10, 6, -30), (10.5, 5.5, 5, 10)):
        t.box((x, 0.5, z), (1, 1, n), end, rot=q_axis("y", a))
    return t.done()


def disc(t, at, r, deep, m, on=None, rot=B.QI):
    """A round of three boxes standing upright, its flat toward +z."""
    a, b = round(r * 0.92), round(r * 0.40)
    first = t.box(at, (2 * r, 2 * b + 2, deep), m, on=on, rot=rot, p=9.0)
    t.box((0, 0, 0), (2 * b + 2, 2 * r, deep), m, on=first, p=9.0, stretch=(1, 1, 0.97))
    t.box((0, 0, 0), (2 * round(r * 0.75), 2 * round(r * 0.75), deep), m, on=first, p=9.0, stretch=(1, 1, 0.94))
    return first


def kit():
    """A compass that works: it points the way one came."""
    t = Thing(9)

    def dial(ctx, rgb):
        if ctx.face != "front":
            return rgb
        q = ctx.P - np.array((0, 13, 0), np.float32)
        x, y = q[..., 0], q[..., 1] / math.cos(math.radians(14))
        r, a = np.hypot(x, y), np.arctan2(y, x)
        face = S.ramp([(i / 4, P[k]) for i, k in enumerate(PAPER)], np.clip(0.74 + 0.02 * y - 0.01 * x, 0, 1))
        tick = (r > 5.6) & (r < 8.2) & (np.abs(np.sin(a * 2)) < 0.16)
        rose = (r < 5.2) & (np.abs(np.sin(a * 2)) < 0.30 * (1 - r / 6))
        face = np.where((tick | rose)[..., None], P["n2"], face)
        ring = (r > 8.4) & (r < 9.6)
        return np.where((r <= 8.4)[..., None], face, np.where(ring[..., None], P["b1"], rgb))
    c = disc(t, (0, 13, 0), 12, 5, paint(BRASS, 1.5, 0.08, 0.03, [dial]), rot=q_axis("x", -14))
    n = t.box((0, 0, 3.4), (3, 7, 1), paint(RED, 1.2, 0.18, 0.0), on=c, rot=q_axis("z", -32), offset=(0, 3.5, 0))
    t.box((0, -3.5, 0), (3, 7, 1), paint(TIN, 1.2, 0.2, 0.0), on=n, offset=(0, -3.5, 0), stretch=(1, 1, 0.9))
    t.box((0, 0, 3.6), (3, 3, 2), paint(BRASS, 1.4, 0.2, 0.0), on=c, rot=q_axis("z", 45))
    t.box((0, 13.5, 0), (4, 4, 3), paint(BRASS, 1.5, 0.0), on=c)
    t.box((0, 16.5, 0), (7, 2, 2), paint(BRASS, 1.5, 0.1), on=c)
    t.box((0, 1.5, 6), (14, 3, 3), paint(WALNUT, 1.4, 0.02, 0.08, [edge("w5")]))                # a rest for it to lean on
    t.box((0, 1.5, -5), (14, 3, 3), paint(WALNUT, 1.4, 0.0, 0.08))
    return t.done()


def hester():
    """A folded note, standing. Her sister's hand, and one word."""
    t = Thing(10)
    word = ["......................", ".xx.xxx.xx..xx..x.x...", "x...x.x.x.x.x.x.x.x...", ".x..x.x.xx..xx...x....", "..x.x.x.x.x.x.x..x....", "xx..xxx.x.x.x.x..x....", "......................", "...xxxxxxxxxxxxx......"]
    m = paint(PAPER, 1.3, 0.12, 0.03, [art("front", word, {"x": "ink"}, 1, 5), edge("c4", 0.8)])
    t.box((0, 17, 0.5), (22, 18, 1), m, offset=(0, -9, 0), rot=q_axis("x", -20), p=9.0)
    t.box((0, 17, -0.5), (22, 18, 1), paint(PAPER, 1.3, -0.04, 0.03), offset=(0, -9, 0), rot=q_axis("x", 22), p=9.0)
    t.box((8, 2.4, 8.5), (5, 5, 1), paint(RED, 1.4, 0.10, 0.0, [art("front", ["..x..", ".x.x.", "..x.."], {"x": "r1"}, 0, 1)]), rot=q_mul(q_axis("x", -20), q_axis("z", 12)))
    return t.done()


def yarrow():
    """Sleep: a small dark bottle, corked. It has been in there for years."""
    t = Thing(11)

    def deep(ctx, rgb):
        """Dark glass: a long shine at its left, something like stars low down in it."""
        if ctx.face in ("top", "bottom") or ctx.h < 6:
            return rgb
        rgb[2:-3, 1] = P["n4"]
        rgb[2:-6, 2] = rgb[2:-6, 2] * 0.5 + P["n3"] * 0.5
        for x, y in ((ctx.w - 3, ctx.h - 4), (ctx.w - 5, ctx.h - 2), (3, ctx.h - 3), (ctx.w - 2, 3)):
            if 0 <= x < ctx.w and 0 <= y < ctx.h:
                rgb[y, x] = P["n5"]
        return rgb
    glass = paint(NIGHT, 1.5, 0.08, 0.0, [deep])
    b = t.box((0, 8, 0), (15, 14, 15), glass, p=3.2, rot=q_axis("y", 8))
    t.box((0, -7, 0), (12, 2, 12), paint(NIGHT, 1.4, -0.05, 0.0), on=b, p=3.4)
    t.box((0, 8, 0), (11, 3, 11), glass, on=b, p=3.2)
    t.box((0, 11.5, 0), (6, 5, 6), glass, on=b, p=4.0)
    t.box((0, 13.5, 0), (8, 2, 8), paint(NIGHT, 1.4, 0.16, 0.0), on=b, p=4.0)
    t.box((0, 16, 0), (5, 4, 5), paint(WALNUT, 1.4, 0.22, 0.12), on=b, p=4.0)
    moon = ["..........", "...oo.....", "..oo......", "..oo......", "..ooo..o..", "...oooo...", "....oo....", ".........."]
    t.box((0.5, -0.5, 7.6), (10, 8, 1), paint(PAPER, 1.3, 0.04, 0.04, [art("front", moon, {"o": "n2"}), edge("c4", 0.6)]), on=b, p=9.0)
    return t.done()


def amos():
    """A long stick with a great many notches, and the last one is cut."""
    t = Thing(12)

    def notches(ctx, rgb):
        if ctx.face not in ("front", "left", "right"):
            return rgb
        s = bust3.shade_of(ctx)
        for y in range(3, ctx.h - 3, 2):
            if y % 12 == 1:
                continue
            for x in range(0, ctx.w if ctx.face == "front" else 2):
                rgb[y, x] = P["w5"] * s[y, x]
                if y + 1 < ctx.h:
                    rgb[y + 1, x] = P["w0"] * 0.7 + rgb[y + 1, x] * 0.3
        return rgb
    stick = t.box((-7, 0, -3), (4, 30, 4), paint(WALNUT, 1.4, 0.0, 0.10, [notches]), offset=(0, 15, 0), rot=q_mul(q_axis("z", -21), q_axis("x", -8)), p=8.0)
    t.box((0, 30.5, 0), (3, 1, 3), paint(WALNUT, 1.2, 0.3, 0.05), on=stick)
    t.box((0, 24, 0), (6, 2, 6), paint(RED, 1.4, 0.05, 0.05), on=stick, p=5.0)                    # a rag, where one holds it
    t.box((2.5, 21, 1), (2, 5, 1), paint(RED, 1.4, 0.0, 0.05), on=stick, rot=q_axis("z", 30))
    shell = ["....xxx....", "..xoxoxox..", ".xoxoxoxox.", "xoxoxoxoxox", "xoxoxoxoxox", "doxoxoxoxod", ".doxoxoxod.", "..doxoxod..", "...doxod...", "...dxxxd..."]     # from the harbour
    for k, a in enumerate((-16, -19)):
        t.flat((-6.5, 5, 6.5 - 0.9 * k), 11, 10, shell, {"x": "c4" if not k else "c2", "o": "r5" if not k else "c1", "d": "c2" if not k else "c0"}, rot=q_mul(q_axis("y", 14), q_axis("x", a)), shading="flat")
    t.box((7, 1, 6), (6, 2, 3), paint(WALNUT, 1.3, 0.16, 0.05), rot=q_axis("y", -30))              # the shavings of the last one
    return t.done()


def nell():
    """Nerve: a little tin, almost empty. The lid leans on it."""
    t = Thing(13)

    def print_(ctx, rgb):
        """A band of leaves and a daisy round it, half rubbed off."""
        if ctx.face in ("top", "bottom"):
            return rgb
        s = bust3.shade_of(ctx)
        y = np.arange(ctx.h)[:, None] * np.ones((1, ctx.w))
        x = np.ones((ctx.h, 1)) * np.arange(ctx.w)
        band = (y >= 2) & (y < ctx.h - 2) & (((x * 5 + y * 3) % 11) > 0)
        leaf = np.where(((x + y) % 4 < 2)[..., None], P["e1"], P["e2"])
        return np.where(band[..., None], leaf * s, rgb)
    tin = paint(TIN, 1.5, 0.05, 0.05, [print_, edge("t4", 0.7)])

    def inside(ctx, rgb):
        """What is left of it: a few grains, and they shine."""
        if ctx.face != "top":
            return rgb
        x, z = ctx.P[..., 0], ctx.P[..., 2]
        r = np.hypot(x, z)
        dark = P["t0"] * (0.8 + 0.4 * (z[..., None] < -2))
        rgb = np.where((r < 8.2)[..., None], dark, rgb)
        few = (r < 7) & ((np.floor(x * 3.1) * 7 + np.floor(z * 2.7) * 13) % 17 == 0) & (x - z * 0.4 > -1)
        return np.where(few[..., None], P["g3"], rgb)
    for w, d, k in ((20, 10, 1.0), (10, 20, 0.985), (16, 16, 0.97)):
        t.box((-2, 5, -2), (w, 10, d), paint(TIN, 1.5, 0.05, 0.05, [print_, edge("t4", 0.7), lambda c, rgb: at_middle(inside, c, rgb, (-2, 0, -2))]), p=9.0, stretch=(1, k, 1))
    daisy = ["....pp....", ".pp.pp.pp.", ".pppppppp.", "...pyyp...", "ppppyypppp", "...pyyp...", ".pppppppp.", ".pp.pp.pp.", "....pp...."]
    lid = disc(t, (8.5, 8.6, 8.5), 9, 3, paint(TIN, 1.5, 0.12, 0.04), rot=q_mul(q_axis("y", 28), q_axis("x", -24)))
    t.flat((0, 0, 1.62), 10, 9, daisy, {"p": "c4", "y": "g2"}, on=lid, shading="flat")
    return t.done()


def at_middle(deco, ctx, rgb, c):
    was = ctx.P
    ctx.P = was - np.array(c, np.float32)
    out = deco(ctx, rgb)
    ctx.P = was
    return out


def linnet():
    """A small light in a lantern, singing."""
    t = Thing(14)
    brass = paint(BRASS, 1.5, 0.04, 0.04, [edge("b4", 0.7)])
    t.box((0, 1.5, 0), (16, 3, 16), brass, p=9.0)
    for x in (-6, 6):
        for z in (-6, 6):
            t.box((x, 9.5, z), (2, 13, 2), brass)
    t.box((0, 17.5, 0), (17, 3, 17), brass, p=9.0)
    t.box((0, 20.5, 0), (11, 3, 11), brass, p=5.0)
    t.box((0, 23, 0), (4, 2, 4), brass)
    t.box((0, 25.5, 0), (8, 2, 2), brass)

    def shine(ctx, rgb):
        y = (ctx.P[..., 1] - 4) / 11
        return S.ramp([(0, P["g2"]), (0.35, P["g3"]), (0.7, P["g4"]), (1, P["a4"])], np.clip(1.1 - np.abs(y - 0.42) * 1.7, 0, 1))
    light = paint(SAND, 1.0, 0.3, 0.0, [shine])
    q = t.box((0, 9, 0), (7, 9, 7), light, p=3.0, shading="fullbright", rot=q_axis("y", 45))
    t.box((0, 0, 0), (5, 13, 5), light, on=q, p=3.0, shading="fullbright")
    note, two = ["..xx.", "..xxx", "..x.x", "..x..", ".xx..", "xxx..", ".x..."], [".xxxxx", ".x...x", ".x...x", "xx..xx", "xx..xx"]
    t.flat((-11, 19, 5), 5, 7, note, {"x": "g3"}, rot=q_axis("z", 10))
    t.flat((11.5, 23, 3), 6, 5, two, {"x": "g4"}, rot=q_axis("z", -8))
    t.flat((-10, 28, 0), 5, 7, note, {"x": "b3"}, rot=q_axis("z", -12))
    return t.done()


def tally():
    """An old stick with a name cut in it."""
    t = Thing(15)
    name = ["x..x.xxxx.xxx.", "xx.x.x....x..x", "x.xx.xxx..x..x", "x..x.x....x..x", "x..x.xxxx.xxx."]
    lit = [r.replace("x", "o") for r in name]

    def planed(ctx, rgb):
        """The bark is off where the name is."""
        if ctx.face != "front":
            return rgb
        s = bust3.shade_of(ctx)
        rgb[1:-1, 5:-5] = P["w5"] * s[1:-1, 5:-5] * (0.94 + 0.06 * ((np.arange(ctx.h)[1:-1, None, None] * 3) % 2))
        rgb[1:-1, 5] = P["w3"]
        rgb[1:-1, -6] = P["w3"]
        rgb = art("front", lit, {"o": "c4"}, 8, 3, False)(ctx, rgb)
        return art("front", name, {"x": "w0"}, 8, 2, False)(ctx, rgb)
    wood = paint(WALNUT, 1.45, -0.02, 0.12, [planed])
    s = t.box((0, 13, 0), (30, 9, 7), wood, rot=q_mul(q_axis("z", 5), q_axis("x", -10)), p=9.0)
    t.box((-16, 1, 0), (3, 6, 5), paint(WALNUT, 1.3, 0.22, 0.06), on=s)
    t.box((8, 6, -1), (3, 5, 3), paint(WALNUT, 1.45, -0.02, 0.12), on=s, rot=q_axis("z", -28))     # where a twig was
    t.box((9.5, 9, -1), (4, 3, 1), paint(["e0", "e1", "e2"], 1.3, 0.1, 0.0), on=s, rot=q_axis("z", 20))    # and is again
    peg = paint(BRASS, 1.5, 0.0, 0.04, [edge("b4", 0.6)])
    for x, y in ((-11.5, 8), (11.5, 10)):
        t.box((x, y / 2, 0), (3, y, 3), peg)
        t.box((x, 1, 0), (6, 2, 9), peg)
        t.box((x, y + 1, 3.8), (3, 5, 2), peg)
    return t.done()


THINGS = {"Otto": otto, "Cobb": cobb, "Barnaby": barnaby, "Quince": quince, "Kit": kit, "Hester": hester, "Yarrow": yarrow, "Amos": amos, "Nell": nell, "Linnet": linnet, "Tally": tally}


def build(name):
    root = THINGS[name]()
    for wide in (64, 96, 128, 192, 256):
        try:
            atlas, w, h = B.pack_atlas([root], width=wide)
        except (ValueError, AssertionError):
            continue
        if h <= 2 * wide:
            break
    side = atlas.shape
    high, broad = (-(-side[0] // 32) * 32, -(-side[1] // 32) * 32)                                # sides in multiples of 32
    full = np.zeros((high, broad, 4), np.uint8)
    full[:side[0], :side[1]] = atlas
    return B.to_json([root], fmt="prop"), full


def export(assets):
    folder = os.path.join(assets, "Common", "Blocks", "FragmentRPG", "Lost")
    os.makedirs(folder, exist_ok=True)
    for name in THINGS:
        model, atlas = build(name)
        with open(os.path.join(folder, name + ".blockymodel"), "w") as f:
            json.dump(model, f)
        Image.fromarray(atlas, "RGBA").save(os.path.join(folder, name + ".png"))
        print(name, atlas.shape, B.count_nodes([THINGS[name]()]), "nodes")


def look(size=330):
    out = os.environ.get("LOST3_OUT", bust3.OUT)
    os.makedirs(out, exist_ok=True)
    sheet = Image.new("RGBA", (size * 4, size * 3), (92, 62, 40, 255))
    for i, name in enumerate(THINGS):
        model, atlas = build(name)
        a, e, d = math.radians(16), math.radians(15), 120
        at = (0, 14, 0)
        eye = (at[0] + d * math.sin(a) * math.cos(e), at[1] + d * math.sin(e), at[2] + d * math.cos(a) * math.cos(e))
        im = B.render(B.flatten(model), [atlas], eye, at, size=(size, size), fov=19, ssaa=3, flat_light=0.97, alpha=True)
        sheet.alpha_composite(im, (i % 4 * size, i // 4 * size))
    f = os.path.join(out, "lost3.png")
    sheet.convert("RGB").save(f)
    print(f)


if __name__ == "__main__":
    export(sys.argv[2]) if sys.argv[1:2] == ["export"] else look()
