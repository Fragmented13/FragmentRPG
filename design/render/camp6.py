"""What makes the camp the band's own, and what says from afar what a place is for (Dec 24, 2026): signs with a painting on them, a bedroll and a
stand of things for each class, trophies of what they have beaten, and a string of flags for a night that is a feast.

All of them are blocks: models in the game's format for a block (32 units and 32 texels to a block, the origin in the middle of the cell's floor, the
front toward +z), one texture each. A sign hangs: its cell is the one under the beam it hangs from, and the board reaches down from there. A trophy hangs
too: its cell is the one before the wall it is on. The paintings on the signs are the ones a station's page and the walk's screen show (forms5, "things"),
so that a thing looks the same in the world and on the screen.

  python3 camp6.py [word ...]   a sheet to look at, by day and by night: out/p3/camp6.png (all, or those whose name has a word in it)
  python3 camp6.py export       the pack's files: Common/Blocks/FragmentRPG/Camp, Server/Item/Items/FragmentRPG/Camp, and their names in fragmentrpg.lang
"""
import json
import math
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

import blocky as B
import bust3
import forms5
import kit3
import lost3 as L
import sculpt as S
from blocky import Node, Shape, q_axis, q_mul
from lost3 import art, drawn, edge, paint

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
P = L.P
P.update(S.pal(
    o0="1a0d0c", o1="3b1d14", o2="6b3a1f", o3="9c5f2e", o4="cc8d46", o5="f0c37c",            # oak, warm and light: it stands off the red trunks
    i0="10121c", i1="262b3d", i2="444c66", i3="6d7893", i4="a3aec2", i5="e4ecf4",            # iron
    v0="12081f", v1="2c1550", v2="54299a", v3="8650dc", v4="b98cff", v5="ecdcff",            # the void, a mage's cloth
    m0="0c1410", m1="1f3a22", m2="3c6e2c", m3="6ea53a", m4="aedb5a", m5="eef7ae",            # leaf
    q0="0b1230", q1="173067", q2="2659ae", q3="4490e2", q4="8cc8f8", q5="e2f5ff",            # a tank's blue
    k0="1c1210", k1="46302a", k2="7d5b4a", k3="b08d70", k4="d9bd98", k5="f7ead0",            # hide and horn
    x0="21171b", x1="5a4a44", x2="9a8a74", x3="cfc09c", x4="efe6c6", x5="fffbea",            # bone
    f0="2a0612", f1="7c1410", f2="d03a10", f3="ff8420", f4="ffc84a", f5="fff3b0",            # fire
    y0="241019", y1="6a2030", y2="b03c52", y3="ec7086", y4="ffb0b4", y5="ffe9e2",            # rose
    h0="10110f", h1="2a2b27", h2="4a4a42", h3="74715f", h4="a29c80", h5="d6cfac",            # grey fur
    e3="b2d860", z0="000000"))
OAK, IRON, VOID, LEAF, BLUE, HIDE, BONE, FIRE, ROSE, FUR = ([k + str(i) for i in range(6)] for k in "oivmqkxfyh")
RED, PAPER, BRASS, GOLD = L.RED, L.PAPER, L.BRASS, L.SAND
Thing = L.Thing


def lines(key, step=6, amt=0.55, axis=0):
    """Boards or folds: a dark line every so many texels."""
    def deco(ctx, rgb):
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        a = j if axis == 0 else i
        m = (a % step == step - 1) & (a < (ctx.w if axis == 0 else ctx.h) - 1)
        return np.where(m[..., None], rgb * (1 - amt) + P[key] * amt, rgb)
    return deco


def stripes(keys, step=5, axis=1, only=None):
    """Woven bands of colour, in the light of the face."""
    def deco(ctx, rgb):
        if only and ctx.face not in only:
            return rgb
        s = bust3.shade_of(ctx)
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        a = (i if axis == 1 else j) // step
        out = rgb.copy()
        for n, k in enumerate(keys):
            if k:
                m = a % len(keys) == n
                out[m] = (P[k] * s)[m]
        return out
    return deco


def studs(key, at):
    def deco(ctx, rgb):
        if ctx.face not in ("front", "back"):
            return rgb
        for x, y in at:
            x, y = x % ctx.w, y % ctx.h
            rgb[y, x] = P[key]
            if y + 1 < ctx.h:
                rgb[y + 1, x] = rgb[y + 1, x] * 0.45
        return rgb
    return deco


def quad(t, at, im, on=None, rot=B.QI, shading="fullbright"):
    """A picture on a flat piece, texel for texel."""
    a = np.array(im.convert("RGBA"))
    a[..., 3] = np.where(a[..., 3] >= 128, 255, 0)
    t.n += 1
    n = Node("Q%d" % t.n, pivot=at, rot=rot, shape=Shape("quad", (a.shape[1], a.shape[0]), shading=shading, double_sided=False))
    n.shape.painter = lambda face, w, h: a
    return (on or t.root).add(n)


# ------------------------------------------------------------------------------------------------ signs

_things = None


def picture(key, size):
    """The painting of a thing, so many texels wide, its corners cut in steps, a dark line round it. A little more contrast than on the screen: it is looked at from thirty steps."""
    global _things
    if _things is None:
        _things = {d["key"]: d for d in forms5.rows("things")}
    im = forms5.painted(forms5.plain(_things[key])).convert("RGB").resize((size, size), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    a = np.clip((a - 0.5) * 1.12 + 0.53, 0, 1) ** 0.92
    out = Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(out)
    c = size // 12
    for k in range(3):                                                         # corners in three block steps
        w = c - k * c // 3
        for x, y in ((0, 0), (1, 0), (0, 1), (1, 1)):
            X, Y = (size - 1 if x else 0), (size - 1 if y else 0)
            d.rectangle([min(X, X + (-w if x else w)), min(Y, Y + (-(k + 1) * c // 3 if y else (k + 1) * c // 3)), max(X, X + (-w if x else w)), max(Y, Y + (-(k + 1) * c // 3 if y else (k + 1) * c // 3))], fill=(12, 8, 14, 255))
    d.rectangle([0, 0, size - 1, size - 1], outline=(12, 8, 14, 255))
    return out


def sign(key, big=True, turn=0.0):
    """A board in a frame of light oak with brass corners, on two iron straps under a beam: the painting on both faces, and it glows a little by night. turn: how far
    the board is turned about its middle, for a way that goes off at a slant."""
    t = Thing(7, ambient=0.66)
    n = 72 if big else 48
    f, mid = (6, 32 - 10 - 6 - n / 2) if big else (5, 32 - 7 - 5 - n / 2)
    j = t.root.add(Node("Board", pivot=(0, 0, 0), rot=q_axis("y", turn))) or t.root.children[-1]
    wood = paint(OAK, 1.4, 0.06, 0.10, [edge("o5", 0.7)])
    t.box((0, mid, 0), (n + 2, n + 2, 4), paint(OAK, 1.2, -0.30, 0.10), on=j)
    for s in (-1, 1):
        t.box((0, mid + s * (n / 2 + f / 2), 0), (n + 2 * f + 6, f, 9), wood, on=j)
        t.box((s * (n / 2 + f / 2), mid, 0), (f, n, 8), wood, on=j)
        t.box((s * (n / 2 - 8), 32 - (5 if big else 3.5), 0), (4, 12 if big else 8, 3), paint(IRON, 1.5, 0.05, 0.05), on=j)
        for u in (-1, 1):
            t.box((s * (n / 2 + f / 2), mid + u * (n / 2 + f / 2), 0), (f + 4, f + 4, 11), paint(BRASS, 1.6, 0.04, 0.04, [edge("b4", 0.8)]), on=j)
    im = picture(key, n)
    quad(t, (0, mid, 2.8), im, on=j)
    quad(t, (0, mid, -2.8), im, on=j, rot=q_axis("y", 180))
    return t.done()


SIGNS = {"Fight": "Fight", "Elite": "Elite", "Boss": "Boss", "Event": "Watch", "Trader": "Gold", "Shrine": "Rune", "Place": "Chest", "Camp": "Cook",
         "Cook": "Cook", "Sleep": "Sleep", "Talk": "Talk", "Train": "Train", "Sharpen": "Anvil", "Scout": "Lookout", "Watch": "Watch", "Goods": "Gold", "Pack": "Chest", "Road": "Road"}
WAYS = ("Fight", "Elite", "Boss", "Event", "Trader", "Shrine", "Place", "Camp")
STATIONS = ("Cook", "Sleep", "Talk", "Train", "Sharpen", "Scout", "Watch", "Goods", "Pack", "Road")

THINGS = {}
for _w in WAYS:
    THINGS["Way_" + _w] = lambda w=_w: sign(SIGNS[w], True)
for _w in STATIONS:
    THINGS["Sign_" + _w] = lambda w=_w: sign(SIGNS[w], False)
NAMES = {**{"Way_" + w: "A sign over a way" for w in WAYS}, **{"Sign_" + w: "A sign at the camp" for w in STATIONS}}
LIGHT = {}
for _w in WAYS:
    LIGHT["Way_" + _w] = {"Color": "#864", "Radius": 7}
for _w in STATIONS:
    LIGHT["Sign_" + _w] = {"Color": "#753", "Radius": 6}

# ------------------------------------------------------------------------------------------------ a bed and a stand of things for each class
# a class: (its cloth, its band, its light, its sign on the blanket)
STAR = ["......x......", "......x......", ".....xxx.....", ".....xxx.....", "...xxxxxxx...", "xxxxxxxxxxxxx", "...xxxxxxx...", ".....xxx.....", ".....xxx.....", "......x......", "......x......"]
AXE = ["..xxx.....", ".xxxxx.o..", "xxxxxxoo..", "xxxxxoo...", ".xxxoo....", "...oox....", "..oo......", ".oo.......", "oo........", "o........."]
CROSS = ["....xxx....", "....xxx....", "....xxx....", "xxxxxxxxxxx", "xxxxxxxxxxx", "xxxxxxxxxxx", "....xxx....", "....xxx....", "....xxx...."]
SHIELD = ["xxxxxxxxx", "xoooxooox", "xoooxooox", "xxxxxxxxx", "xoooxooox", ".xooxoox.", "..xoxox..", "...xxx...", "....x...."]
ARROW = [".....x.....", "....xxx....", "...xxxxx...", "..xx.x.xx..", ".....x.....", ".....x.....", ".....x.....", "...o.x.o...", "...ooxoo...", "....oxo....", ".....x....."]
CLASSES = {"Mage": (VOID, "g3", "v4", STAR), "Warrior": (RED, "g3", "f4", AXE), "Healer": (["c1", "c2", "c3", "c4", "x5", "x5"], "y2", "m4", CROSS),
           "Tank": (BLUE, "i5", "q4", SHIELD), "Ranger": (LEAF, "k5", "m5", ARROW)}


def bedroll(cls):
    """A bed of furs with a blanket in the class's colour, its sign woven in, the corner turned back. It lies as the game's own straw bed does: head to the back, two blocks long."""
    cloth, band, _, mark = CLASSES[cls]
    t = Thing(11, ambient=0.66)
    t.box((0, 2, 15), (28, 4, 60), paint(HIDE, 1.3, -0.05, 0.12, [lines("k1", 9, 0.35, 1)]))
    wide = 26 // 2 - len(mark[0]) // 2

    def woven(ctx, rgb):
        if ctx.face != "top":
            return rgb
        s = bust3.shade_of(ctx)
        for y in (3, 4, ctx.h - 6, ctx.h - 5):
            if 0 <= y < ctx.h:
                rgb[y] = P[band] * s[y]
        rgb[:, 1] = P[band] * s[:, 1]
        rgb[:, -2] = P[band] * s[:, -2]
        return art("top", mark, {"x": band, "o": "x5"}, wide + 1, 11)(ctx, rgb)
    main = paint(cloth, 1.2, -0.24 if cls != "Healer" else -0.06, 0.08, [woven])        # (what lies flat takes all of the light: it is dyed darker)
    t.box((0, 5.5, 27), (28, 5, 37), main)
    t.box((0, 7.5, 7), (29, 5, 8), paint(cloth, 1.2, 0.0, 0.06, [stripes([None, None, band], 2, 1)]), rot=q_axis("x", 6))
    t.box((1, 7, -8), (21, 7, 12), paint(PAPER, 1.4, 0.14, 0.05, [stripes([None, None, None, cloth[3]], 3, 0)]), rot=q_axis("y", 5), p=4.0)
    t.box((0, 7.5, 44), (27, 7, 6), paint(HIDE, 1.4, 0.10, 0.12), p=4.0)
    for x in (-8, 8):
        t.box((x, 7.5, 44), (3, 8, 7), paint(cloth, 1.3, 0.0, 0.05), p=4.0)
    return t.done()


def crate(t, at, size, key=OAK, rot=B.QI, on=None):
    return t.box(at, size, paint(key, 1.4, 0.0, 0.12, [lines(key[1], 7, 0.5, 1), edge(key[5], 0.5)]), rot=rot, on=on)


def candle(t, x, y, z, h=6, on=None):
    t.box((x, y + h / 2, z), (4, h, 4), paint(PAPER, 1.3, 0.16, 0.04), on=on)
    t.box((x, y + h + 2, z), (2, 4, 2), paint(["f4", "f5", "f5"], 1.0, 0.4, 0.0), on=on, shading="fullbright")


def stand_mage():
    """A crate for a desk: books in a heap, one of them open, a ball of glass with a light in it, the hat on its peg."""
    t = Thing(21, ambient=0.64)
    crate(t, (0, 8, -2), (26, 16, 20))
    for i, (c, w, d, r) in enumerate(((VOID, 17, 12, 8), (RED, 15, 11, -10), (BLUE, 16, 11, 16))):
        b = t.box((-4, 18 + 4 * i, -3), (w, 4, d), paint(c, 1.4, 0.05, 0.05, [stripes([None, None, "g3", None], 1, 1, ("front", "left", "right"))]), rot=q_axis("y", r))
        t.box((0.6, 0, 0.6), (w - 1, 2, d), paint(PAPER, 1.1, 0.2, 0.02), on=b)
    t.box((9, 18, 3), (7, 4, 7), paint(BRASS, 1.6, 0.05, 0.03, [edge("b4", 0.8)]))
    t.box((9, 24, 3), (9, 9, 9), paint(["v2", "v3", "v4", "v5"], 1.2, 0.25, 0.0), p=2.6, shading="fullbright")
    t.box((9, 24, 3), (4, 4, 11), paint(["v5", "x5"], 1.0, 0.4, 0.0), p=2.6, shading="fullbright")
    t.box((-11, 24, -12), (4, 48, 4), paint(OAK, 1.4, -0.05, 0.1))                                        # the peg, and the hat on it
    t.box((-8, 44, -11), (16, 3, 4), paint(OAK, 1.4, 0.0, 0.1))
    h = t.box((-2, 42, -7), (22, 3, 20), paint(VOID, 1.4, 0.04, 0.06, [edge("g3", 0.9)]), rot=q_mul(q_axis("z", -10), q_axis("x", 8)))
    t.box((0, 6, 0), (13, 10, 12), paint(VOID, 1.4, 0.06, 0.06, [stripes([None, None, None, "g3", None], 2, 1, ("front", "back", "left", "right"))]), on=h, p=4.0)
    q = t.box((1, 14, 0), (9, 8, 8), paint(VOID, 1.4, 0.10, 0.06), on=h, rot=q_axis("z", -14), p=4.0)
    t.box((2, 6, 0), (5, 7, 5), paint(VOID, 1.4, 0.16, 0.06), on=q, rot=q_axis("z", -26), p=4.0)
    t.flat((0, 8, 6.4), 5, 5, ["..x..", ".xxx.", "xxxxx", ".xxx.", "..x.."], {"x": "g4"}, on=h)
    candle(t, -1, 16, 8, 5)
    return t.done()


def stand_warrior():
    """A block of oak with an axe sunk in it, a grindstone, a red cloth, a blade that waits its turn."""
    t = Thing(22, ambient=0.64)

    def rings(ctx, rgb):
        if ctx.face != "top":
            return rgb
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        d = np.hypot(i - ctx.h / 2 + 0.5, j - ctx.w / 2 + 0.5)
        return np.where((np.floor(d / 1.6) % 2 == 0)[..., None], P["o5"] * 1.0, P["o4"] * 0.95) * bust3.shade_of(ctx)
    t.box((-3, 8, 0), (20, 16, 20), paint(L.WALNUT, 1.5, 0.0, 0.14, [lines("w0", 4, 0.5, 0), rings]), p=5.0)
    a = t.box((1, 27, 0), (4, 30, 4), paint(OAK, 1.4, 0.06, 0.08, [stripes([None, None, None, "r3"], 3, 1)]), rot=q_axis("z", -24))
    hd = t.box((-7, 0, 0), (15, 13, 4), paint(IRON, 1.6, 0.08, 0.05, [edge("i5", 0.7)]), on=a, offset=(0, -13, 0))
    t.box((-8, -13, 0), (4, 19, 3), paint(["i3", "i4", "i5", "x5"], 1.4, 0.2, 0.02), on=hd)
    t.box((5, -13, 0), (6, 7, 5), paint(BRASS, 1.5, 0.05, 0.04), on=hd)
    t.box((12, 9, 5), (6, 15, 15), paint(L.STONE, 1.5, 0.1, 0.12), p=2.4, rot=q_axis("y", 14))
    t.box((12, 9, 5), (9, 3, 3), paint(IRON, 1.4, 0.05, 0.04), rot=q_axis("y", 14))
    s = t.box((11, 24, -8), (4, 40, 2), paint(["i2", "i3", "i4", "i5", "x5"], 1.5, 0.16, 0.03), rot=q_mul(q_axis("z", 9), q_axis("x", -8)))
    t.box((0, 19, 0), (13, 4, 4), paint(BRASS, 1.5, 0.05, 0.04, [edge("b4", 0.8)]), on=s)
    t.box((0, 25, 0), (4, 9, 4), paint(RED, 1.4, 0.05, 0.05, [stripes([None, "g3"], 2, 1)]), on=s)
    t.box((0, 31, 0), (6, 5, 5), paint(BRASS, 1.5, 0.1, 0.04), on=s)
    t.box((-10, 17, 6), (9, 2, 11), paint(RED, 1.35, 0.1, 0.06, [edge("g3", 0.7)]), rot=q_axis("y", -8))
    t.box((-12, 11, 11.4), (8, 12, 2), paint(RED, 1.35, 0.0, 0.06, [stripes([None, None, None, None, None, "g3"], 2, 1)]), rot=q_axis("y", -8))
    return t.done()


def stand_healer():
    """A basket of herbs and flowers, a mortar, a kettle's warm light, a twig in blossom over it all."""
    t = Thing(23, ambient=0.66)

    def weave(ctx, rgb):
        if ctx.face == "top":
            return rgb * 0.4
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        k = (i // 3 + j // 3) % 2 == 0
        return np.where(k[..., None], rgb * 1.10, rgb * 0.72)
    t.box((-3, 7, 1), (22, 13, 18), paint(HIDE, 1.3, 0.12, 0.05, [weave]), p=5.0)
    t.box((-3, 14, 1), (24, 3, 20), paint(HIDE, 1.4, 0.22, 0.05, [edge("k5", 0.6)]), p=5.0)
    for i, (x, y, z, c) in enumerate(((-9, 18, 4, ROSE), (-2, 20, 6, LEAF), (4, 18, 3, ROSE), (-6, 20, -3, LEAF), (2, 21, -4, VOID), (-11, 17, -3, LEAF))):
        t.box((x, y, z), (8, 7, 8), paint(c, 1.4, 0.12, 0.08), rot=q_mul(q_axis("y", 25 * i), q_axis("z", 14 - 7 * i)), p=3.0)
    for x, y, z, k in ((-9, 23, 7, "g4"), (4, 23, 6, "g4"), (2, 26, -2, "x5")):
        t.box((x, y, z), (3, 3, 3), paint([k, k], 1.0, 0.2, 0.0), p=3.0, shading="fullbright")
    t.box((13, 4, 6), (10, 8, 10), paint(L.STONE, 1.5, 0.14, 0.08), p=3.0)
    t.box((15, 11, 5), (3, 12, 3), paint(OAK, 1.4, 0.12, 0.05), rot=q_axis("z", -22))
    t.box((9, 24, -11), (4, 48, 4), paint(["c1", "c3", "c4", "x5"], 1.4, 0.04, 0.05, [stripes([None, None, None, "w1"], 3, 1)]), rot=q_axis("z", 4))     # a birch twig
    b = t.box((2, 44, -10), (18, 3, 3), paint(["c1", "c3", "c4", "x5"], 1.4, 0.04, 0.05), rot=q_axis("z", -16))
    for i, (x, y) in enumerate(((-8, 2), (-3, -4), (3, 3), (8, -3), (12, 2))):
        t.box((x, y, 2), (6, 6, 6), paint(ROSE, 1.3, 0.2, 0.05), on=b, rot=q_mul(q_axis("z", 30 * i), q_axis("y", 20)), p=2.6)
    t.box((-6, -9, 3), (7, 9, 7), paint(["g2", "g3", "g4", "x5"], 1.0, 0.25, 0.0), on=b, p=2.8, shading="fullbright")                         # a small lamp of gold glass
    t.box((-6, -3, 3), (4, 4, 4), paint(BRASS, 1.5, 0.05, 0.04), on=b)
    return t.done()


def stand_tank():
    """His plate on its stand, the helmet over it, the shield before it."""
    t = Thing(24, ambient=0.62)
    t.box((0, 2, -5), (24, 4, 14), paint(OAK, 1.4, 0.0, 0.1, [edge("o5", 0.5)]))
    t.box((0, 22, -7), (5, 38, 5), paint(OAK, 1.4, -0.05, 0.1))
    steel = lambda b=0.0, deco=(): paint(IRON, 1.6, 0.05 + b, 0.05, deco)
    t.box((0, 29, -5), (24, 20, 13), steel(0.0, [edge("i5", 0.6), stripes([None, None, None, None, None, None, "g3"], 3, 1, ("front", "back"))]), p=5.0)
    t.box((0, 19, -5), (20, 7, 11), paint(BLUE, 1.4, 0.04, 0.06, [lines("q1", 5, 0.5, 0)]), p=5.0)
    for s in (-1, 1):
        t.box((s * 14, 36, -5), (10, 9, 13), steel(0.06, [edge("g3", 0.8)]), rot=q_axis("z", -s * 14), p=3.6)
    h = t.box((0, 46, -5), (15, 14, 15), steel(0.05, [edge("i5", 0.6)]), p=4.0)
    t.box((0, -1, 7.6), (12, 4, 2), paint(["z0", "i0"], 1.0, -0.4, 0.0), on=h)
    t.box((0, 2, 8), (3, 13, 3), paint(BRASS, 1.6, 0.05, 0.04, [edge("b4", 0.8)]), on=h)
    for i in range(3):
        t.box((0, 10, 3 - 5 * i), (4, 8 - i, 6), paint(BLUE, 1.4, 0.16 - 0.05 * i, 0.06), on=h, rot=q_axis("x", -20 * i))

    def face(ctx, rgb):
        if ctx.face != "front":
            return rgb
        s = bust3.shade_of(ctx)
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        m = np.abs(j - ctx.w / 2 + 0.5) < 2
        n = np.abs(i - ctx.h * 0.42) < 2
        rgb = np.where((m | n)[..., None], P["i5"] * s, rgb)
        return rgb
    sh = t.box((3, 14, 9), (22, 26, 4), paint(BLUE, 1.4, 0.08, 0.07, [face, studs("g4", [(3, 3), (-4, 3), (3, -4), (-4, -4)])]), rot=q_mul(q_axis("x", -14), q_axis("z", 6)))
    for s in (-1, 1):
        t.box((s * 11, 0, 0), (3, 28, 6), steel(0.1, [edge("i5", 0.6)]), on=sh)
        t.box((0, s * 13, 0), (25, 3, 6), steel(0.1, [edge("i5", 0.6)]), on=sh)
    t.box((0, 2, 3), (7, 7, 4), paint(BRASS, 1.6, 0.1, 0.04, [edge("b4", 0.9)]), on=sh, rot=q_axis("z", 45))
    return t.done()


def stand_ranger():
    """A quiver full of arrows on a forked post, the bow beside it, a hat with a feather."""
    t = Thing(25, ambient=0.64)
    t.box((0, 24, -8), (5, 48, 5), paint(OAK, 1.5, -0.05, 0.12, [lines("o1", 6, 0.4, 1)]))
    t.box((0, 3, -8), (20, 6, 8), paint(OAK, 1.4, 0.0, 0.1))
    q = t.box((-6, 20, 0), (12, 27, 11), paint(HIDE, 1.45, 0.02, 0.10, [stripes([None, None, None, None, "m3", "g3", "m3"], 3, 1)]), rot=q_axis("z", 13), p=4.5)
    for i, (x, z, h) in enumerate(((-3, -2, 9), (2, -3, 11), (-2, 3, 10), (3, 2, 8), (0, 0, 13))):
        s = t.box((x, 13 + h / 2, z), (1.6, h, 1.6), paint(OAK, 1.3, 0.2, 0.04), on=q)
        t.box((0, h / 2, 0), (4, 6, 2), paint([RED, LEAF, PAPER, LEAF, RED][i], 1.3, 0.14, 0.04), on=s, rot=q_axis("y", 40 * i))
    for k, (x, y, r, l) in enumerate(((10, 11, 20, 17), (14.5, 24, 5, 14), (14.5, 36, -5, 13), (10.5, 48, -22, 15))):                             # the bow, in four pieces
        t.box((x, y, 1), (4, l, 4), paint(OAK, 1.5, 0.12, 0.06, [edge("o5", 0.6)]) if k in (0, 3) else paint(HIDE, 1.4, 0.0, 0.06, [stripes([None, "m4"], 2, 1)]), rot=q_axis("z", -r))
    t.box((6.6, 29, 1), (1, 49, 1), paint(["x4", "x5"], 1.0, 0.2, 0.0))
    h = t.box((0, 50, -7), (22, 3, 19), paint(LEAF, 1.4, 0.0, 0.07, [edge("m4", 0.5)]), rot=q_mul(q_axis("z", 9), q_axis("x", 6)))
    t.box((0, 5, 0), (13, 8, 12), paint(LEAF, 1.4, 0.05, 0.07, [stripes([None, None, None, "r3"], 2, 1, ("front", "back", "left", "right"))]), on=h, p=4.0)
    f = t.box((7, 11, 2), (3, 16, 6), paint(RED, 1.3, 0.14, 0.05, [stripes([None, None, None, "x5"], 3, 1)]), on=h, rot=q_axis("z", -26))
    t.box((0, 9, -1), (2, 6, 4), paint(PAPER, 1.2, 0.2, 0.0), on=f)
    return t.done()


for _c, _f in (("Mage", stand_mage), ("Warrior", stand_warrior), ("Healer", stand_healer), ("Tank", stand_tank), ("Ranger", stand_ranger)):
    THINGS["Bed_" + _c] = lambda c=_c: bedroll(c)
    THINGS["Own_" + _c] = _f
    NAMES["Bed_" + _c], NAMES["Own_" + _c] = "A %s's bedroll" % _c.lower(), "A %s's things" % _c.lower()
LIGHT["Own_Mage"] = {"Color": "#75a", "Radius": 5}
LIGHT["Own_Healer"] = {"Color": "#a83", "Radius": 5}


# ------------------------------------------------------------------------------------------------ trophies: what the band has beaten, on a board with a brass rim
BACK = -13.0                                                                                                     # the board's middle: the wall is behind it


def plaque(seed=5, w=24, h=27, y=17, rim=BRASS, wood=L.WALNUT):
    """The board a trophy hangs on, cut like a shield."""
    t = Thing(seed, ambient=0.64)
    face = paint(wood, 1.4, 0.0, 0.12, [lines(wood[0], 8, 0.5, 0)])
    ring = paint(rim, 1.6, 0.04, 0.04, [edge(rim[-1], 0.8)])
    t.box((0, y + 1, BACK), (w, h - 6, 3), face)
    t.box((0, y - h / 2 + 2, BACK), (w - 9, 7, 3), face)
    for s in (-1, 1):
        t.box((s * w / 2, y + 2, BACK), (3, h - 7, 5), ring)
        t.box((s * (w / 2 - 5), y - h / 2 + 2.5, BACK), (10, 3, 5), ring, rot=q_axis("z", -s * 40))
    t.box((0, y + h / 2 - 1.5, BACK), (w + 5, 4, 5), ring)
    t.box((0, y + h / 2 + 2, BACK), (8, 5, 5), ring)
    return t


def eye(t, at, size=3, key="g4", core="x5", on=None):
    e = t.box(at, (size, size, 2), paint([key, key], 1.0, 0.2, 0.0), on=on, shading="fullbright")
    t.box((0, 0, 1), (max(1, size - 2), max(1, size - 2), 1), paint([core, core], 1.0, 0.2, 0.0), on=e, shading="fullbright")
    return e


def tooth(t, at, h=6, w=3, rot=B.QI, on=None, key=BONE):
    a = t.box(at, (w, h, w), paint(key, 1.4, 0.12, 0.04), rot=rot, on=on, p=5.0)
    t.box((0, -h / 2 - 1, 0), (max(1, w - 1), 3, max(1, w - 1)), paint(key, 1.3, 0.3, 0.0), on=a)
    return a


def wolf():
    """A wolf's head in grey fur, ears up, teeth out."""
    t = plaque(31)
    fur = lambda b=0.0: paint(FUR, 1.5, b, 0.16)
    h = t.box((0, 19, -3), (17, 15, 14), fur(), p=4.0)
    t.box((0, 3, 1), (20, 9, 9), fur(-0.10), on=h, p=4.0)
    n = t.box((0, -4, 11), (9, 7, 12), fur(0.14), on=h, p=4.5)
    t.box((0, 3, 6), (5, 3, 3), paint(["z0", "h1", "h3"], 1.4, 0.0, 0.0), on=n)
    t.box((0, -5, -1), (8, 3, 9), paint(["r0", "r1", "r2"], 1.2, -0.1, 0.0), on=n)
    for s in (-1, 1):
        a = t.box((s * 7, 10, -2), (6, 10, 4), fur(-0.02), on=h, rot=q_axis("z", -s * 12))
        t.box((0, -1, 1.8), (3, 6, 1), paint(ROSE, 1.2, -0.2, 0.0), on=a)
        eye(t, (s * 5, 1, 7.4), 3, "g3", "z0", on=h)
        t.box((s * 5, 3.6, 7.6), (5, 2, 2), fur(-0.3), on=h, rot=q_axis("z", s * 20))
        tooth(t, (s * 3, -4, 4.6), 4, 2, on=n)
    return t.done()


def trork():
    """A Trork's war mask: a green face with tusks, red paint over the eyes, a crest of quills."""
    t = plaque(32)
    skin = lambda b=0.0, deco=(): paint(LEAF, 1.45, b - 0.06, 0.10, deco)

    def war(ctx, rgb):
        if ctx.face != "front":
            return rgb
        s = bust3.shade_of(ctx)
        rgb[4:8] = (P["r3"] * s)[4:8]
        rgb[4:, ctx.w // 2 - 1:ctx.w // 2 + 1] = (P["r3"] * s)[4:, ctx.w // 2 - 1:ctx.w // 2 + 1]
        return rgb
    h = t.box((0, 19, -4), (20, 18, 11), skin(0.0, [war]), p=4.5)
    t.box((0, -7, 5), (22, 8, 8), skin(-0.05), on=h, p=4.0)
    t.box((0, -1, 7), (6, 7, 5), skin(0.12), on=h, p=3.4)
    t.box((0, 7.5, 5), (21, 3, 5), skin(0.10), on=h, p=4.0)
    for s in (-1, 1):
        eye(t, (s * 5.5, 2.6, 6.2), 4, "g4", "r3", on=h)
        a = t.box((s * 8, -5.5, 9), (4, 7, 4), paint(BONE, 1.5, 0.16, 0.04), on=h, rot=q_axis("z", -s * 12), p=5.0)
        t.box((s * 0.6, 4.6, 0), (3, 4, 3), paint(BONE, 1.4, 0.3, 0.02), on=a, rot=q_axis("z", s * 10))
        t.box((s * 11.5, 2, -2), (4, 8, 4), skin(0.0), on=h, rot=q_axis("z", -s * 30))
    for i, (x, r, c) in enumerate(((-6, 18, RED), (-2, 6, GOLD), (2, -6, GOLD), (6, -18, RED))):
        t.box((x, 13, 0), (3, 12, 2), paint(c, 1.4, 0.1, 0.05), on=h, rot=q_axis("z", r))
    return t.done()


def skull():
    """A skull with an arrow through it: the dead that got up."""
    t = plaque(33)
    bone = lambda b=0.0: paint(BONE, 1.5, b, 0.08)
    h = t.box((0, 20, -4), (18, 15, 14), bone(0.05), p=3.6)
    t.box((0, -9, 2), (11, 6, 9), bone(-0.05), on=h, p=4.0)
    for x in (-4, -1, 2):
        t.box((x + 0.5, -10.5, 6.6), (1, 4, 1), paint(["x0", "x0"], 1.0, 0.0, 0.0), on=h)
    for s in (-1, 1):
        t.box((s * 4.5, -1, 6.4), (6, 6, 2), paint(["z0", "x0"], 1.0, -0.3, 0.0), on=h)
        eye(t, (s * 4.5, -1, 7.2), 2, "f3", "f5", on=h)
    t.box((0, -5, 6.8), (2, 3, 1), paint(["z0", "x0"], 1.0, -0.3, 0.0), on=h)
    a = t.box((1, 4, 2), (40, 2, 2), paint(OAK, 1.4, 0.16, 0.05), on=h, rot=q_axis("z", -22))
    t.box((20, 0, 0), (6, 5, 2), paint(IRON, 1.5, 0.14, 0.03), on=a, rot=q_axis("z", 45))
    for s in (-1, 1):
        t.box((-17, s * 2.4, 0), (9, 3, 1), paint(RED, 1.4, 0.1, 0.03), on=a, rot=q_axis("z", s * 16))
    return t.done()


def spider():
    """A spider on its back board, eight legs, a red mark, its web behind it."""
    t = plaque(34)
    web = ["x...x...x...x", ".x..x...x..x.", "..x.xxxxx.x..", "...xx...xx...", "xxxx..x..xxxx", "..x..xxx..x..", "xxx.xx.xx.xxx", "..x..xxx..x..", "xxxx..x..xxxx", "...xx...xx...", "..x.xxxxx.x..", ".x..x...x..x.", "x...x...x...x"]
    t.flat((0, 18, BACK + 2.2), 26, 26, ["".join(c * 2 for c in r) for r in web for _ in (0, 1)], {"x": "i5"}, shading="flat")
    dark = lambda b=0.0, deco=(): paint(["z0", "i0", "i1", "i2", "i3"], 1.6, b, 0.06, deco)
    b = t.box((0, 22, -5), (15, 16, 13), dark(0.05), p=3.0)
    t.flat((0, 0, 7), 7, 9, ["xxxxxxx", ".xxxxx.", "..xxx..", "...x...", "...x...", "..xxx..", ".xxxxx.", "xxxxxxx", "xxxxxxx"], {"x": "f2"}, on=b)
    h = t.box((0, 11, -4), (10, 8, 10), dark(0.10), p=3.4)
    for x, y in ((-3, 1), (3, 1), (-1, 2.6), (1.4, 2.6)):
        t.box((x, y, 5.4), (2, 2, 1), paint(["f3", "f4"], 1.0, 0.2, 0.0), on=h, shading="fullbright")
    for s in (-1, 1):
        tooth(t, (s * 2.4, -4, 4), 4, 2, on=h)
        for i, (y, up, down) in enumerate(((23, 34, -62), (19, 14, -74), (15, -8, -82), (11, -34, -70))):
            a = t.box((s * 6, y, -5), (15, 3, 3), dark(0.14, [stripes([None, None, "f2"], 3, 0)]), rot=q_axis("z", s * up), offset=(s * 7, 0, 0))
            t.box((s * 14, 0, 0), (13, 2, 2), dark(0.10), on=a, rot=q_axis("z", s * down), offset=(s * 6, 0, 0))
    return t.done()


def antlers():
    """A Mosshorn's antlers on a skull plate, moss still on them."""
    t = plaque(35)
    horn = lambda b=0.0: paint(HIDE, 1.5, 0.06 + b, 0.10)
    moss = paint(LEAF, 1.4, 0.04, 0.14)
    t.box((0, 14, -6), (9, 13, 10), paint(BONE, 1.5, 0.0, 0.08), p=4.0)
    for s in (-1, 1):
        t.box((s * 2.6, 13, -0.6), (3, 4, 1), paint(["z0", "x0"], 1.0, -0.3, 0.0))
        a = t.box((s * 5, 20, -6), (5, 16, 5), horn(), rot=q_axis("z", -s * 48), offset=(0, 7, 0), p=5.0)
        b = t.box((0, 14, 0), (5, 18, 5), horn(0.05), on=a, rot=q_axis("z", s * 36), offset=(0, 7, 0), p=5.0)
        t.box((s * 1, 14, 0), (4, 14, 4), horn(0.12), on=b, rot=q_axis("z", s * 26), offset=(0, 6, 0))
        t.box((-s * 1, 6, 1), (3, 11, 3), horn(0.16), on=b, rot=q_axis("z", s * 62), offset=(0, 5, 0))
        t.box((s * 1, 9, 0), (3, 11, 3), horn(0.14), on=b, rot=q_axis("z", -s * 48), offset=(0, 5, 0))
        t.box((0, 8, 1.4), (7, 7, 6), moss, on=a, p=3.0)
        t.box((0, 11, 1.4), (6, 5, 6), moss, on=b, p=3.0)
        t.box((0, 4, 3.4), (3, 7, 1), paint(LEAF, 1.3, 0.2, 0.05), on=a)
    return t.done()


def claw():
    """The webbed hand of a Fen Stalker."""
    t = plaque(36)
    skin = lambda b=0.0: paint(["m0", "a0", "a1", "a2", "m4"], 1.5, b - 0.04, 0.10)
    h = t.box((0, 13, -4), (15, 13, 9), skin(), p=4.0)
    t.box((0, -8, 0), (11, 6, 8), paint(HIDE, 1.4, -0.1, 0.1, [stripes([None, "k0"], 1, 1)]), on=h)
    for i, (x, r, l) in enumerate(((-7, 34, 13), (-2.6, 11, 16), (2.6, -11, 16), (7, -34, 13))):
        f = t.box((x, 5, 1), (4, l, 5), skin(0.10), on=h, rot=q_axis("z", r), offset=(0, l / 2, 0), p=5.0)
        t.box((0, l + 1, 1), (3, 7, 4), paint(BONE, 1.5, 0.14, 0.03), on=f, rot=q_axis("x", 16), offset=(0, 2, 0))
        if i < 3:
            t.box((x + 2.6, 9, 0), (6, 10, 1), paint(["m2", "m3", "m4"], 1.2, 0.1, 0.05), on=h, rot=q_axis("z", (r + (11, -11, -34)[i]) / 2))
    return t.done()


def bark():
    """The face of a Root Spirit: bark, a mouth like a knothole, and its eyes that have not gone out."""
    t = plaque(37)
    wood = lambda b=0.0: paint(L.WALNUT, 1.55, b, 0.16, [lines("w0", 4, 0.55, 0)])
    h = t.box((0, 18, -5), (19, 22, 10), wood(), p=4.5)
    t.box((0, -2, 6), (5, 9, 5), wood(0.1), on=h, rot=q_axis("x", -10))
    t.box((0, -8, 5.2), (9, 4, 2), paint(["z0", "w0"], 1.0, -0.3, 0.0), on=h)
    for s in (-1, 1):
        eye(t, (s * 5, 3, 5.4), 4, "m4", "m5", on=h)
        t.box((s * 5, 7, 6), (9, 3, 4), wood(0.14), on=h, rot=q_axis("z", -s * 20))
        a = t.box((s * 6, 11, 0), (4, 13, 4), wood(0.05), on=h, rot=q_axis("z", -s * 24), offset=(0, 4, 0))
        t.box((s * 2, 10, 0), (3, 8, 3), wood(0.05), on=a, rot=q_axis("z", -s * 40), offset=(0, 2, 0))
        t.box((s * 3, 9, 2), (7, 5, 5), paint(LEAF, 1.4, 0.1, 0.12), on=a, p=3.0)
        t.box((s * 9, -9, 0), (4, 11, 4), wood(-0.05), on=h, rot=q_axis("z", s * 24))
    return t.done()


def bloom():
    """Hedera's flower, its thorns round it."""
    t = plaque(38)
    for i in range(6):
        t.box((0, 18, -7), (9, 14, 4), paint(ROSE, 1.5, -0.08, 0.06, [edge("y4", 0.6)]), rot=q_axis("z", 60 * i + 30), offset=(0, 9, 0), p=3.4)
    for i in range(5):
        t.box((0, 18, -3), (7, 9, 4), paint(ROSE, 1.5, 0.12, 0.05, [edge("y5", 0.6)]), rot=q_axis("z", 72 * i), offset=(0, 5.5, 0), p=3.4)
    t.box((0, 18, 0), (7, 7, 5), paint(["g2", "g3", "g4"], 1.2, 0.2, 0.08), p=2.8, shading="fullbright")
    for s in (-1, 1):
        a = t.box((s * 9, 8, -6), (18, 3, 3), paint(LEAF, 1.5, -0.1, 0.08), rot=q_axis("z", s * 34))
        t.box((s * 3, 3, 0), (2, 4, 2), paint(BONE, 1.4, 0.0, 0.0), on=a)
        t.box((-s * 4, -3, 0), (2, 4, 2), paint(BONE, 1.4, 0.0, 0.0), on=a)
    return t.done()


def fist():
    """The Brute's fist, stitched, a spike of bone through it."""
    t = plaque(39, 26, 29)
    skin = lambda b=0.0, deco=(): paint(["m0", "m1", "a1", "a2", "k4", "k5"], 1.45, b - 0.02, 0.12, deco)

    def seam(ctx, rgb):
        if ctx.face != "front":
            return rgb
        y = ctx.h // 2
        rgb[y, 1:-1] = P["r1"]
        for x in range(2, ctx.w - 1, 4):
            rgb[max(0, y - 2):y + 3, x] = P["r2"]
        return rgb
    h = t.box((0, 16, -3), (21, 15, 14), skin(0.0, [seam]), p=4.0)
    for i, x in enumerate((-7.5, -2.5, 2.5, 7.5)):
        t.box((x, 9, 5), (5, 9, 8), skin(0.10 - 0.03 * (i % 2)), on=h, p=3.6)
    t.box((-11, 0, 6), (6, 12, 7), skin(0.06), on=h, rot=q_axis("z", 16), p=3.6)
    t.box((0, -11, 0), (15, 7, 11), paint(IRON, 1.5, -0.05, 0.08, [studs("i5", [(3, 3), (7, 3), (11, 3)])]), on=h)
    a = t.box((9, 8, 0), (5, 26, 5), paint(BONE, 1.5, 0.12, 0.05), on=h, rot=q_axis("z", -38), p=5.0)
    t.box((0, 15, 0), (3, 8, 3), paint(BONE, 1.4, 0.3, 0.02), on=a)
    return t.done()


def tusk():
    """The Chieftain's tusks, crossed, ringed with gold, on red cloth. Larger than the others: he was larger."""
    t = plaque(40, 30, 33, 18)
    t.box((0, 16, BACK + 2.4), (22, 25, 2), paint(RED, 1.4, 0.0, 0.07, [edge("g3", 0.9), stripes([None, None, None, None, None, None, None, None, None, "g3"], 2, 1)]))
    for s in (-1, 1):                                                                                             # they stand out to either side and turn in again, as horns do
        a = t.box((s * 5, 6, -5), (9, 13, 9), paint(BONE, 1.5, -0.02, 0.06), rot=q_axis("z", -s * 62), offset=(0, 6, 0), p=5.0)
        t.box((0, 3, 0), (11, 5, 11), paint(BRASS, 1.6, 0.05, 0.04, [edge("b4", 0.8)]), on=a)
        b = t.box((0, 11, 0), (8, 13, 8), paint(BONE, 1.5, 0.06, 0.05), on=a, rot=q_axis("z", s * 34), offset=(0, 5, 0), p=5.0)
        c = t.box((0, 10, 0), (6, 11, 6), paint(BONE, 1.5, 0.16, 0.04), on=b, rot=q_axis("z", s * 30), offset=(0, 5, 0), p=5.0)
        t.box((0, 9, 0), (4, 9, 4), paint(BONE, 1.3, 0.30, 0.02), on=c, rot=q_axis("z", s * 16), offset=(0, 3, 0))
    t.box((0, 6, 2), (9, 9, 5), paint(BRASS, 1.6, 0.08, 0.04, [edge("b4", 0.9)]), rot=q_axis("z", 45))
    t.box((0, 6, 5), (4, 4, 3), paint(["r3", "r4", "f5"], 1.2, 0.2, 0.0), shading="fullbright")
    return t.done()


def goblin():
    """A goblin's kettle of a helmet, the ears still in it."""
    t = plaque(41)
    h = t.box((0, 21, -4), (18, 12, 14), paint(IRON, 1.6, 0.0, 0.10, [studs("g4", [(2, -3), (6, -3), (10, -3), (14, -3)]), edge("i5", 0.6)]), p=3.4)
    t.box((0, -6, 1), (22, 3, 17), paint(IRON, 1.6, 0.08, 0.06, [edge("i5", 0.7)]), on=h)
    t.box((0, 8, 0), (4, 7, 4), paint(IRON, 1.6, 0.12, 0.05), on=h)
    f = t.box((0, 10, -5), (15, 9, 10), paint(LEAF, 1.5, -0.08, 0.10), p=4.0)
    t.box((0, -1, 6), (4, 5, 6), paint(LEAF, 1.4, 0.10, 0.06), on=f, p=3.4)
    for s in (-1, 1):
        eye(t, (s * 4, 1.5, 5.2), 3, "f3", "f5", on=f)
        a = t.box((s * 8, 1, 0), (15, 7, 3), paint(LEAF, 1.5, 0.0, 0.08), on=f, rot=q_axis("z", s * 16), offset=(s * 7, 0, 0), p=4.0)
        t.box((s * 6, 0, 1.6), (9, 3, 1), paint(ROSE, 1.2, -0.1, 0.0), on=a)
    t.box((3, -5, 4.6), (7, 2, 2), paint(BONE, 1.2, 0.1, 0.0), on=f)
    return t.done()


def bomb():
    """One of their bombs that did not go off, its fuse still at it."""
    t = plaque(42)
    b = t.box((0, 16, -2), (19, 19, 18), paint(["z0", "i0", "i1", "i2", "i4"], 1.7, 0.0, 0.05), p=2.6)
    t.box((0, 10, 0), (9, 4, 9), paint(BRASS, 1.6, 0.0, 0.05, [edge("b4", 0.8)]), on=b)
    f = t.box((0, 12, 0), (3, 8, 3), paint(HIDE, 1.4, 0.14, 0.05, [stripes([None, "k1"], 1, 1)]), on=b, rot=q_axis("z", -28), offset=(0, 3, 0))
    t.box((0, 8, 0), (5, 5, 5), paint(["f3", "f4", "f5"], 1.1, 0.2, 0.0), on=f, rot=q_axis("z", 45), shading="fullbright")
    t.box((0, 8, 0), (3, 3, 7), paint(["f5", "x5"], 1.0, 0.3, 0.0), on=f, shading="fullbright")
    t.flat((0, 0, 9.4), 9, 9, [".xxxxxxx.", "xxxxxxxxx", "x..xxx..x", "x..xxx..x", "xxxx.xxxx", ".xxxxxxx.", "..x.x.x..", "..xxxxx..", "........."], {"x": "x4"}, on=b)
    return t.done()


def pick():
    """A pick and a mace of theirs, crossed over a dented shield."""
    t = plaque(43, 26, 29)
    t.box((0, 16, -8), (20, 20, 4), paint(OAK, 1.5, -0.05, 0.12, [lines("o1", 5, 0.5, 0), edge("i4", 0.7)]), p=3.0)
    t.box((0, 16, -4), (7, 7, 5), paint(IRON, 1.6, 0.08, 0.05), p=2.8)
    for s, z in ((-1, -2), (1, 1)):
        a = t.box((0, 15, z), (4, 36, 4), paint(OAK, 1.5, 0.08, 0.08, [stripes([None, None, None, None, "r3" if s > 0 else "k1"], 3, 1)]), rot=q_axis("z", s * 40))
        if s < 0:
            for u in (-1, 1):
                p = t.box((u * 2, 16, 0), (12, 5, 5), paint(IRON, 1.6, 0.10, 0.05, [edge("i5", 0.7)]), on=a, rot=q_axis("z", -u * 18), offset=(u * 6, 0, 0))
                t.box((u * 13, 0, 0), (5, 3, 3), paint(["i4", "i5", "x5"], 1.3, 0.2, 0.0), on=p)
        else:
            m = t.box((0, 17, 0), (10, 11, 10), paint(IRON, 1.6, 0.04, 0.06), on=a, p=3.0)
            for x, y in ((6, 0), (-6, 0), (0, 7)):
                t.box((x, y, 0), (4, 4, 4), paint(["i4", "i5", "x5"], 1.4, 0.1, 0.0), on=m, rot=q_axis("z", 45))
    return t.done()


def ember():
    """A piece of the Magma Toad that is still hot: black rock with fire in its cracks."""
    t = plaque(44)

    def hot(ctx, rgb):
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        a = np.abs(((i * 0.9 + 2.4 * np.sin(j * 0.6)) % 8) - 4) < 0.9
        b = np.abs(((j * 0.8 + 2.0 * np.sin(i * 0.7 + 1)) % 9) - 4) < 0.8
        rgb = np.where((a | b)[..., None], P["f3"], rgb)
        return np.where((a & b)[..., None], P["f5"], rgb)
    rock = lambda b=0.0: paint(["z0", "f0", "i1", "i2", "h3"], 1.5, b, 0.12, [hot])
    h = t.box((0, 16, -3), (21, 15, 15), rock(), p=3.4)
    t.box((0, -7, 6), (17, 5, 9), rock(0.05), on=h, p=4.0)
    t.box((0, -4, 7.6), (15, 2, 2), paint(["f3", "f4", "f5"], 1.0, 0.1, 0.0), on=h, shading="fullbright")
    for s in (-1, 1):
        e = t.box((s * 7, 9, 2), (8, 8, 8), rock(0.10), on=h, p=3.0)
        eye(t, (0, 0, 4), 4, "f4", "z0", on=e)
    for x, y in ((-9, 10), (0, 14), (9, 9)):
        t.box((x, y, -4), (4, 7, 4), rock(0.0), on=h, rot=q_axis("z", -2 * x))
    return t.done()


def core():
    """The Firesteel Golem's heart in its ring of cogs, beating still."""
    t = plaque(45, 26, 29, rim=IRON)
    steel = lambda b=0.0, deco=(): paint(IRON, 1.6, b, 0.07, deco)
    for i in range(8):
        t.box((0, 17, -6), (7, 6, 6), steel(0.05 + 0.05 * (i % 2), [edge("i5", 0.6)]), rot=q_axis("z", 45 * i), offset=(0, 13, 0))
    for i in range(4):
        t.box((0, 17, -6), (22, 5, 5), steel(-0.08), rot=q_axis("z", 45 * i))
    t.box((0, 17, -4), (18, 18, 6), paint(BRASS, 1.6, -0.05, 0.05, [edge("b4", 0.7)]), p=2.6)
    t.box((0, 17, -1), (13, 13, 9), paint(["f2", "f3", "f4", "f5"], 1.3, 0.1, 0.06), p=2.4, shading="fullbright")
    t.box((0, 17, 1), (7, 7, 8), paint(["f4", "f5", "x5"], 1.1, 0.3, 0.0), p=2.4, shading="fullbright")
    for s in (-1, 1):
        t.box((s * 5, 17, 3), (2, 17, 3), steel(0.1))
    return t.done()


def bell():
    """The Feastmaster's bell and his ladle."""
    t = plaque(46, 28, 31)
    t.box((0, 31, -5), (20, 4, 5), paint(OAK, 1.5, 0.05, 0.10, [edge("o5", 0.5)]))
    b = t.box((-3, 23, -3), (11, 8, 11), paint(BRASS, 1.7, 0.04, 0.05), p=3.2)
    t.box((0, -7, 0), (15, 9, 15), paint(BRASS, 1.7, 0.02, 0.05, [stripes([None, None, None, "b1", None], 2, 1)]), on=b, p=4.0)
    t.box((0, -12, 0), (19, 4, 19), paint(BRASS, 1.7, 0.10, 0.04, [edge("b4", 0.9)]), on=b, p=4.5)
    t.box((0, -16, 0), (5, 5, 5), paint(IRON, 1.5, 0.0, 0.05), on=b, p=2.6)
    t.box((0, 5, 0), (4, 5, 4), paint(IRON, 1.5, 0.1, 0.05), on=b)
    l = t.box((12, 17, 2), (3, 30, 3), paint(IRON, 1.6, 0.14, 0.04), rot=q_axis("z", -14))
    t.box((0, -15, 3), (10, 8, 10), paint(IRON, 1.6, 0.06, 0.05, [edge("i5", 0.7)]), on=l, p=3.0)
    t.box((0, 16, 0), (5, 4, 4), paint(RED, 1.4, 0.05, 0.04), on=l)
    return t.done()


def shard():
    """Splinters of the void, that hang a little off the board and off one another."""
    t = plaque(47, rim=["v2", "v3", "v4", "v5"], wood=["z0", "v0", "i1", "i2", "i3"])
    glass = lambda b=0.0: paint(VOID, 1.5, b, 0.05, [edge("v5", 0.8)])
    for i, (x, y, z, w, h, r) in enumerate(((0, 18, -2, 8, 24, 4), (-8, 14, -4, 6, 15, 24), (8, 15, -3, 6, 17, -20), (-5, 27, -3, 4, 8, 10), (7, 28, -1, 4, 7, -30), (1, 4, 0, 4, 7, 14), (-11, 25, 0, 3, 5, 40))):
        t.box((x, y, z), (w, h, w), glass(0.05 + 0.04 * (i % 3)), rot=q_mul(q_axis("z", r), q_axis("y", 45)))
    t.box((0, 18, -1), (4, 15, 10), paint(["v4", "v5", "x5"], 1.0, 0.2, 0.0), rot=q_axis("z", 4), shading="fullbright")
    return t.done()


def void_eye():
    """A Void Eye in a cage. It still looks."""
    t = plaque(48, 26, 29, rim=["v2", "v3", "v4", "v5"], wood=["z0", "v0", "i1", "i2", "i3"])
    b = t.box((0, 17, -1), (17, 17, 16), paint(["v2", "y3", "x3", "x4", "x5"], 1.4, 0.10, 0.04, [veins]), p=2.5)
    t.box((0, 0, 7), (10, 10, 4), paint(["v1", "v2", "v3", "v4"], 1.3, 0.1, 0.05), on=b, p=2.6, shading="fullbright")
    t.box((0, 0, 9), (3, 9, 2), paint(["z0", "z0"], 1.0, 0.0, 0.0), on=b, shading="fullbright")
    t.box((2, 3, 9.6), (2, 2, 2), paint(["x5", "x5"], 1.0, 0.2, 0.0), on=b, shading="fullbright")
    for x in (-9, 9):
        t.box((x, 17, 3), (2, 26, 2), paint(IRON, 1.6, 0.1, 0.05))
    for y in (4, 30):
        t.box((0, y, -2), (22, 3, 14), paint(IRON, 1.6, 0.05, 0.05, [edge("i5", 0.7)]))
    return t.done()


def veins(ctx, rgb):
    i, j = np.mgrid[0:ctx.h, 0:ctx.w]
    m = np.abs(((i * 0.6 + 2.6 * np.sin(j * 0.5 + ctx.w)) % 9) - 4) < 0.5
    return np.where(m[..., None], P["y2"] * 0.9, rgb)


def shroud():
    """A Spectre's hood. There is nobody in it, and there are eyes in it."""
    t = plaque(49, rim=["v2", "v3", "v4", "v5"], wood=["z0", "v0", "i1", "i2", "i3"])
    cloth = lambda b=0.0, deco=(): paint(["v0", "i1", "v1", "v2", "v3", "v4"], 1.5, b, 0.08, deco)
    h = t.box((0, 21, -4), (18, 18, 13), cloth(0.0, [edge("v4", 0.6)]), p=3.6)
    t.box((0, -1, 5.6), (11, 12, 3), paint(["z0", "z0"], 1.0, -0.4, 0.0), on=h)
    for s in (-1, 1):
        eye(t, (s * 2.8, 0, 7), 3, "q4", "x5", on=h)
        t.box((s * 7, -14, 1), (6, 14, 6), cloth(0.05, [lines("v0", 3, 0.5, 0)]), on=h, rot=q_axis("z", s * 8))
    t.box((0, -14, 0), (10, 17, 7), cloth(-0.05, [lines("v0", 3, 0.5, 0)]), on=h)
    t.box((0, 10, -1), (9, 5, 9), cloth(0.1), on=h, p=3.4)
    return t.done()


def tentacle():
    """A tentacle, wound round itself, its cups pale."""
    t = plaque(50, rim=["v2", "v3", "v4", "v5"], wood=["z0", "v0", "i1", "i2", "i3"])
    at, a = np.array((9.0, 3.0)), 96.0
    for i in range(9):
        w = 11 - i
        l = 9 - 0.35 * i
        d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))
        m = at + d * l / 2
        s = t.box((m[0], m[1], -4 + 0.5 * i), (w, l + 4, w), paint(VOID, 1.5, -0.04 + 0.03 * i, 0.07, [stripes([None, None, "v4"], 3, 1, ("left", "right"))]), rot=q_axis("z", a - 90), p=4.5)
        if i < 7:
            t.box((w * 0.30, 0, w / 2 + 0.4), (max(2, w // 3), 4, 2), paint(ROSE, 1.3, 0.24, 0.0), on=s)
        at = at + d * l
        a += 22 + 4.4 * i
    return t.done()


def paw():
    """The paw of the bear the void took, its claws alight."""
    t = plaque(51, 27, 30, rim=["v2", "v3", "v4", "v5"], wood=["z0", "v0", "i1", "i2", "i3"])
    fur = lambda b=0.0: paint(["z0", "o0", "v1", "k1", "k2", "k3"], 1.5, b, 0.16)
    h = t.box((0, 13, -3), (22, 17, 12), fur(), p=3.8)
    t.box((0, -2, 6), (11, 8, 3), paint(["v0", "v1", "y1", "y2"], 1.2, 0.1, 0.05), on=h, p=3.0)
    for i, x in enumerate((-8, -2.7, 2.7, 8)):
        f = t.box((x, 10, 2), (6, 9, 9), fur(0.08), on=h, rot=q_axis("z", -1.4 * x), p=3.6)
        t.box((0, -1, 4.6), (3, 3, 2), paint(["v0", "v1", "y1", "y2"], 1.2, 0.1, 0.0), on=f)
        c = t.box((0, 7, 3), (3, 9, 3), paint(["v3", "v4", "v5"], 1.3, 0.1, 0.0), on=f, rot=q_axis("x", 24), offset=(0, 2, 0), shading="fullbright")
        t.box((0, 7, 0), (2, 4, 2), paint(["v5", "x5"], 1.0, 0.2, 0.0), on=c, shading="fullbright")
    return t.done()


def crown():
    """The Void Guardian's helm: a crown of black iron with the light behind its slit."""
    t = plaque(52, 30, 33, 18, rim=["g1", "g2", "g3", "g4"], wood=["z0", "v0", "v1", "v2", "v3"])
    iron = lambda b=0.0, deco=(): paint(["z0", "i0", "i1", "i2", "i3", "i5"], 1.6, b, 0.06, deco)
    h = t.box((0, 16, -2), (20, 20, 16), iron(0.05, [edge("i5", 0.5)]), p=4.5)
    t.box((0, 1, 8), (17, 4, 2), paint(["v3", "v4", "v5", "x5"], 1.0, 0.2, 0.0), on=h, shading="fullbright")
    t.box((0, -4, 8.4), (3, 11, 3), iron(0.12, [edge("i5", 0.7)]), on=h)
    t.box((0, 9, 0), (23, 4, 19), paint(BRASS, 1.6, 0.05, 0.04, [edge("b4", 0.8)]), on=h, p=5.0)
    for i, (x, hh) in enumerate(((-9.5, 10), (-4.8, 13), (0, 17), (4.8, 13), (9.5, 10))):
        a = t.box((x, 11, 4 - abs(x) * 0.4), (4, hh, 4), iron(0.10, [edge("i5", 0.6)]), on=h, rot=q_axis("z", -1.5 * x), offset=(0, hh / 2, 0))
        t.box((0, hh, 0), (3, 4, 3), paint(["v4", "v5"], 1.0, 0.2, 0.0), on=a, rot=q_axis("z", 45), shading="fullbright")
    for s in (-1, 1):
        t.box((s * 9, -6, 4), (5, 13, 9), iron(0.02, [edge("i5", 0.6)]), on=h, rot=q_axis("y", s * 14))
    return t.done()


# what hangs for whom: the creature by its name in the rules; the first of a row is the one whose name the trophy has
TROPHIES = {"Wolf": (wolf, ("Wolf",)), "Trork": (trork, ("Trork Warrior", "Trork Sentry", "Trork Doctor Witch")), "Skull": (skull, ("Zombie", "Ghoul", "Skeleton Archer")), "Spider": (spider, ("Spider",)),
            "Antlers": (antlers, ("Mosshorn",)), "Claw": (claw, ("Fen Stalker",)), "Bark": (bark, ("Root Spirit",)), "Bloom": (bloom, ("Hedera",)), "Fist": (fist, ("Aberrant Brute",)), "Tusk": (tusk, ("Trork Chieftain",)),
            "Goblin": (goblin, ("Goblin Scrapper", "Goblin Thief", "Goblin Guardian", "Goblin Food Bearer")), "Bomb": (bomb, ("Goblin Lobber", "Goblin Burner")), "Pick": (pick, ("Goblin Miner", "Goblin Mace")), "Ember": (ember, ("Magma Toad",)),
            "Core": (core, ("Firesteel Golem",)), "Bell": (bell, ("Feastmaster",)), "Shard": (shard, ("Void Larva", "Void Crawler", "Voidtaken Goblin")), "Eye": (void_eye, ("Void Eye", "Great Void Eye")),
            "Shroud": (shroud, ("Void Spectre", "Void Necromancer")), "Tentacle": (tentacle, ("Void Tentacle", "Void Fiend")), "Paw": (paw, ("Voidtaken Bear",)), "Crown": (crown, ("Void Guardian",))}
for _w, (_f, _who) in TROPHIES.items():
    THINGS["Trophy_" + _w] = _f
    NAMES["Trophy_" + _w] = "What is left of a %s" % _who[0]


# ------------------------------------------------------------------------------------------------ for a night that is a home
def bunting(keys):
    """Three blocks of flags on a string, hanging a little in the middle: along x, its cell the middle one."""
    t = Thing(61, ambient=0.72)
    for x, y, r in ((-32, 24.5, -9), (0, 21, 0), (32, 24.5, 9)):
        t.box((x, y, 0), (33, 2, 2), paint(HIDE, 1.3, 0.1, 0.06, [stripes([None, "k1"], 2, 0)]), rot=q_axis("z", r))
    rows = ["xxxxxxxxxxx", "xooooooooox", "xooooooooox", ".xooooooox.", ".xooooooox.", "..xoooooxx.".replace("xx.", "x.."), "..xoooox...".replace("oooox...", "oooox.."), "...xooox...", "...xooox...", "....xox....", "....xox....", ".....x....."]
    rows = [r[:11].ljust(11, ".") for r in rows]
    for i in range(8):
        x = -41 + 11.7 * i
        y = 21 + 0.0032 * x * x
        c, dark = keys[i % len(keys)]
        t.flat((x, y - 6.5, 0.6 * (-1) ** i), 11, 12, rows, {"o": c, "x": dark}, shading="flat")
    return t.done()


def standard():
    """The band's own banner on its pole: blue with a gold die in it, two tails; two blocks and a half high."""
    t = Thing(62, ambient=0.66)
    t.box((0, 40, 0), (4, 80, 4), paint(OAK, 1.5, 0.0, 0.1, [stripes([None] * 9 + ["g3"], 3, 1)]))
    t.box((0, 82, 0), (7, 7, 7), paint(BRASS, 1.6, 0.08, 0.04, [edge("b4", 0.9)]), rot=q_axis("y", 45), p=3.0)
    t.box((0, 73, 2), (34, 3, 3), paint(OAK, 1.5, 0.08, 0.08, [edge("o5", 0.6)]))
    for s in (-1, 1):
        t.box((s * 17, 73, 2), (4, 5, 5), paint(BRASS, 1.6, 0.05, 0.04))
    die = [".....xx.....", "...xxooxx...", ".xxooooooxx.", "xoooxxxxooox", "xooxoooxxoox", "xoxooooooxox", "xxxxxxxxxxxx", "xoxooooooxox", "xooxooooxoox", ".xxoxooxoxx.", "...xxxxxx...", ".....xx....."]

    def cloth(ctx, rgb):
        if ctx.face not in ("front", "back"):
            return rgb
        s = bust3.shade_of(ctx)
        if ctx.face == "back":                                                  # a banner has no dark side: one looks at it from there too
            i, j = np.mgrid[0:ctx.h, 0:ctx.w]
            s = (0.92 + 0.10 * np.sin(j * 0.75 + 0.6) - 0.16 * i / ctx.h)[..., None]
            rgb = P["q3"] * s
        rgb[:, 1:3] = P["g3"] * s[:, 1:3]
        rgb[:, -3:-1] = P["g3"] * s[:, -3:-1]
        rgb[2:4] = P["g3"] * s[2:4]
        return art(ctx.face, die, {"x": "g4", "o": "g2"}, ctx.w // 2 - 6, 9)(ctx, rgb.astype(np.float32))
    folds = lines("q1", 7, 0.35, 0)
    t.box((0, 53, 3), (28, 37, 2), paint(BLUE, 1.35, 0.0, 0.05, [folds, cloth]))
    for s in (-1, 1):
        t.box((s * 9, 29, 3), (10, 12, 2), paint(BLUE, 1.35, -0.06, 0.05, [stripes([None, None, None, "g3"], 3, 1)]))
    return t.done()


THINGS["Bunting"] = lambda: bunting([("r3", "r1"), ("g3", "g1"), ("q3", "q1"), ("m4", "m2")])
THINGS["Camp_Banner"] = standard
NAMES["Bunting"], NAMES["Camp_Banner"] = "A string of flags", "The band's banner"


# ------------------------------------------------------------------------------------------------ what a stop on the road is known by at a glance

def spring_fall():
    """Water out of a cleft in the rock: three blocks of it, narrow above and broad below, white where it comes down. Its cell is the one it falls into."""
    t = Thing(71, ambient=0.86)
    rng = np.random.default_rng(71)

    def falls(ctx, rgb):
        """Long bright runs on blue, no two beside each other alike."""
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        run = (np.sin(j * 1.7 + i * 0.05) + np.sin(j * 0.9 + 1.3 + i * 0.11) * 0.7)
        out = np.where((run > 0.75)[..., None], P["q5"], np.where((run > 0.1)[..., None], P["q4"], np.where((run > -0.8)[..., None], P["q3"], P["q2"])))
        dash = (i + 7 * (j // 2 % 5)) % 23 < 2
        return np.where((dash & (run > -0.4))[..., None], P["q5"], out)
    water = paint(BLUE, 3.0, 0.1, 0.03, [falls])
    for x, y, z, w, h, d in ((0, 78, -9, 14, 36, 5), (0, 44, -7, 20, 36, 6), (0, 13, -5, 26, 30, 7)):
        t.box((x, y, z), (w, h, d), water, shading="fullbright")
    for k in range(9):                                                          # foam at its foot
        a = 2 * math.pi * k / 9 + 0.3
        s = 5 + int(rng.integers(0, 4))
        t.box((15 * math.cos(a), 2 + k % 3, -3 + 8 * math.sin(a)), (s + 2, s, s), paint(BLUE, 4.6, 0.12, 0.03, [edge("q5", 0.8)]), rot=q_axis("y", 40 * k), shading="fullbright")
    for x, y, r in ((-13, 98, 14), (13, 99, -12), (0, 104, 3)):                 # the lips of the cleft
        t.box((x, y, -9), (15 if x else 22, 10, 13), paint(FUR, 2.2, 0.1, 0.1, [edge("m2", 0.7)]), rot=q_axis("z", r), p=3.0)
    return t.done()


def den_eyes():
    """Three pairs of eyes in the dark of a den."""
    t = Thing(72, ambient=1.0)
    rows = ["xx.........", "xooxxx.....", ".xoooooxx..", ".xoozzoooxx", "..xozzoooox", "...xxoooxx.", ".....xxx..."]
    for x, y, z in ((-8, 22, 6), (30, 15, 0), (12, 44, -8)):
        for side in (-1, 1):
            t.flat((x + 8 * side, y, z), 11, 7, rows if side < 0 else [r[::-1] for r in rows], {"o": "f5", "x": "g3", "z": "z0"}, shading="fullbright")
    return t.done()


def loot_heap():
    """What a deserter carries off, none of it his: a chest that will not shut for gold, somebody's portrait, a silver candlestick, a crown on its cushion."""
    t = Thing(73, ambient=0.72)
    t.box((-6, 8, 0), (30, 16, 20), paint(OAK, 2.0, 0.05, 0.08, [lines("o0", 8), edge("o5", 0.6)]))                      # the chest
    for x in (-19, 7):
        t.box((x, 8, 0), (3, 17, 21), paint(BRASS, 2.2, 0.05, 0.05, [edge("b4", 0.8)]))
    t.box((-6, 22, -9), (30, 14, 4), paint(OAK, 1.8, 0.05, 0.08, [lines("o0", 8), edge("o5", 0.6)]), rot=q_axis("x", -24))
    t.box((-6, 17, 0), (26, 5, 16), paint(GOLD, 2.8, 0.2, 0.05, [edge("g4", 0.8)]))                                      # gold to the brim
    for x, y, z, r in ((-14, 21, 2, 12), (-4, 22, -2, 40), (2, 21, 4, 70), (12, 2, 13, 20), (-20, 2, 14, 50), (4, 2, 16, 0)):
        t.box((x, y, z), (6, 3, 6), paint(GOLD, 3.0, 0.2, 0.03, [edge("g4", 0.7)]), rot=q_axis("y", r))
    frame = q_mul(q_axis("y", -18), q_axis("x", -14))                                                                    # somebody in a gold frame
    t.box((25, 19, -5), (26, 34, 4), paint(GOLD, 2.4, 0.12, 0.05, [edge("g4", 0.7)]), rot=frame)
    who = ["cccccccccccccc", "cchhhhhhhhhhcc", "chhhhhhhhhhhhc", "chhffffffffhhc", "chffffffffffhc", "chffzzffzzffhc", "chffffffffffhc", "chfffffffffffc", "ccfffrrrrfffcc", "cccffffffffccc", "ccccffffffcccc", "ccrrrwwwwrrrcc", "crrrrrwwrrrrrc", "rrrrrrwwrrrrrr", "rrrrrrrrrrrrrr", "rrrrrrrrrrrrrr"]
    big = [r.center(18, "c") for r in who]
    f = B.q_to_mat(frame) @ np.array([0, 0, 2.6])
    t.flat((25 + f[0], 19 + f[1], -5 + f[2]), 18, 26, [big[int(k * len(big) / 26)] for k in range(26)], {"c": "q2", "h": "k1", "f": "k4", "z": "z0", "r": "r3", "w": "x5"}, rot=frame, shading="flat")
    t.box((-27, 6, 6), (15, 9, 15), paint(ROSE, 2.4, 0.08, 0.05, [edge("y4", 0.8)]), rot=q_axis("y", 24), p=3.0)          # a cushion with a crown on it
    for k in range(5):
        a = 2 * math.pi * k / 5
        t.box((-27 + 5 * math.cos(a), 15, 6 + 5 * math.sin(a)), (4, 8, 4), paint(GOLD, 2.8, 0.1, 0.03, [edge("g4", 0.8)]), rot=q_axis("y", -math.degrees(a)))
    t.box((-27, 12, 6), (12, 3, 12), paint(GOLD, 2.8, 0.1, 0.03, [edge("g4", 0.8)]))
    t.box((-12, 30, -13), (3, 22, 3), paint(IRON, 3.6, 0.1, 0.05, [edge("i5", 0.8)]))                                    # a candlestick of silver, its candles cold
    t.box((-12, 38, -13), (19, 3, 3), paint(IRON, 3.6, 0.1, 0.05, [edge("i5", 0.8)]))
    for x in (-21, -12, -3):
        t.box((x, 44, -13), (4, 9, 4), paint(PAPER, 3.6, 0.1, 0.04))
    return t.done()


THINGS["Spring_Fall"], THINGS["Den_Eyes"], THINGS["Loot_Heap"] = spring_fall, den_eyes, loot_heap
NAMES["Spring_Fall"], NAMES["Den_Eyes"], NAMES["Loot_Heap"] = "Water from the rock", "Eyes in the dark", "Other people's things"
LIGHT["Spring_Fall"] = {"Color": "#245", "Radius": 5}


# ------------------------------------------------------------------------------------------------ put together, written down, looked at

def build(name):
    root = THINGS[name]()
    for wide in (64, 96, 128, 192, 256, 384, 512):
        try:
            atlas, w, h = B.pack_atlas([root], width=wide)
        except (ValueError, AssertionError, TypeError):                      # a piece wider than that
            continue
        if h <= 1.5 * wide:
            break
    high, broad = (-(-atlas.shape[0] // 32) * 32, -(-atlas.shape[1] // 32) * 32)              # sides in multiples of 32
    full = np.zeros((high, broad, 4), np.uint8)
    full[:atlas.shape[0], :atlas.shape[1]] = atlas
    n = B.count_nodes([root])
    assert n <= 60, "%s has %d nodes" % (name, n)
    assert max(full.shape) <= 512, "%s: its picture is %s" % (name, full.shape)
    return B.to_json([root], fmt="prop"), full, n


# a name's body: what one cannot walk through (the boxes of the game's own blocks): a stand is a post, a sign and a trophy are nothing at all, a bed is the game's low bed
def item(name):
    hung = name.startswith(("Way_", "Sign_", "Trophy_", "Bunting", "Spring", "Den"))
    block = {"Material": "Empty" if hung else "Solid", "DrawType": "Model", "Opacity": "Transparent", "CustomModel": "Blocks/FragmentRPG/Camp/%s.blockymodel" % name,
             "CustomModelTexture": [{"Texture": "Blocks/FragmentRPG/Camp/%s.png" % name, "Weight": 1}], "VariantRotation": "NESW", "Flags": {"IsStackable": False}}
    if not hung:
        block["HitboxType"] = "Pumpkin"
    block.update({"BlockSoundSetId": "Wood", "PhysicalMaterialId": "Wood", "BlockParticleSetId": "Wood"})
    if name in LIGHT:
        block["Light"] = LIGHT[name]
    key = "Fragment_Rpg_" + name
    return key, {"TranslationProperties": {"Name": "fragmentrpg.items.%s.name" % key}, "Icon": "Icons/ItemsGenerated/Furniture_Crude_Brazier.png", "Categories": ["Blocks.Deco"], "MaxStack": 1,
                 "PlayerAnimationsId": "Block", "Interactions": {"Primary": "Block_Primary", "Secondary": "Block_Secondary"}, "BlockType": block}


def export():
    common, items = (os.path.join(REPO, "assets", *p) for p in (("Common", "Blocks", "FragmentRPG", "Camp"), ("Server", "Item", "Items", "FragmentRPG", "Camp")))
    for folder in (common, items):
        os.makedirs(folder, exist_ok=True)
        for f in os.listdir(folder):
            os.remove(os.path.join(folder, f))
    lang = os.path.join(REPO, "assets", "Server", "Languages", "en-US", "fragmentrpg.lang")
    text = [l for l in open(lang, encoding="utf-8").read().rstrip("\n").split("\n") if not re.match(r"items\.Fragment_Rpg_(Way|Sign|Bed|Own|Trophy|Bunting|Camp|Spring|Den|Loot)", l)]
    for name in THINGS:
        model, atlas, n = build(name)
        with open(os.path.join(common, name + ".blockymodel"), "w") as f:
            json.dump(model, f)
        Image.fromarray(atlas, "RGBA").save(os.path.join(common, name + ".png"), optimize=True)
        key, data = item(name)
        with open(os.path.join(items, key + ".json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        text.append("items.%s.name = %s" % (key, NAMES[name]))
    with open(lang, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(text) + "\n")
    rows = {
        "about": "Written by design/render/camp6.py: which of our blocks belongs to whom (world/Camp, world/Dresser). ways: over the way of a fork, by what waits there; beds, own: a class's bed and its things at the camp; trophies: what hangs there once one of these creatures has been beaten; great: the ones that keep their place when there is no room for all.",
        "ways": {k.lower(): "Fragment_Rpg_Way_" + k for k in WAYS},
        "beds": {c: "Fragment_Rpg_Bed_" + c for c in CLASSES}, "own": {c: "Fragment_Rpg_Own_" + c for c in CLASSES},
        "trophies": {"Fragment_Rpg_Trophy_" + w: list(who) for w, (_, who) in TROPHIES.items()},
        "great": ["Fragment_Rpg_Trophy_" + w for w in ("Tusk", "Bell", "Crown", "Fist", "Bloom", "Core", "Paw")]}
    with open(os.path.join(REPO, "src", "main", "resources", "rpg", "camp.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join("  %s: %s" % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in rows.items()) + "\n}\n")
    print("the camp's things: %d models" % len(THINGS))


def look(words, size=300, cols=6):
    names = [n for n in THINGS if not words or any(w.lower() in n.lower() for w in words)]
    rows = -(-len(names) // cols)
    sheet = Image.new("RGBA", (size * cols, (size + 18) * rows), (96, 134, 62, 255))
    d = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        model, atlas, n = build(name)
        faces = B.flatten(model)
        v = np.concatenate([f["verts"] for f in faces])
        lo, hi = v.min(0), v.max(0)
        at = (lo + hi) / 2
        far = float(np.linalg.norm(hi - lo)) * 2.6
        a, e = math.radians(24 if not name.startswith(("Way", "Sign")) else 14), math.radians(20 if not name.startswith(("Way", "Sign")) else 4)
        eye = (at[0] + far * math.sin(a) * math.cos(e), at[1] + far * math.sin(e), at[2] + far * math.cos(a) * math.cos(e))
        im = B.render(faces, [atlas], eye, tuple(at), size=(size, size), fov=25, ssaa=2, flat_light=0.97, alpha=True)
        x, y = i % cols * size, i // cols * (size + 18)
        sheet.alpha_composite(im, (x, y + 18))
        d.text((x + 6, y + 3), "%s, %d nodes, %dx%d" % (name, n, atlas.shape[1], atlas.shape[0]), fill=(255, 250, 230))
    out = os.environ.get("CAMP6_OUT", os.path.join(bust3.OUT, "camp6.png"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.convert("RGB").save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    export() if sys.argv[1:2] == ["export"] else look(sys.argv[1:])
