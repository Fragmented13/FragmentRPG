"""What the road's people wear, carry and are made of that is ours, in the game's format (Dec 22, 2026).

The people of the road (rpg/folk.json) are dressed as the band is (gear3.py says how a worn piece hangs from a node of the
player's body); most of what makes each of them somebody is here, built of boxes and painted by our own kit:

  TallyHood, TallyFace, TallyMantle, TallyBelt, TallyGlove, TallyCape    the keeper: a grey hood, white brows and beard, eyes
               like lamps (his picture, tally5.py), a jar of bone dice at his belt, one odd glove, his count on his back
  TallyStick   what he leans on: a long stick with a notch for every one who fell, a lantern hung from its crook
  PocketsHat, PocketsPack    the trader's: a wide hat with a ticket in its band, a pack of what others have lost
  SmithBeard, SmithApron, SmithHammer
  HermitBeard  to his belt, with a mushroom in it
  MinerHelm, MinerPick       a candle on a helmet
  StrawHat, Crook            the shepherd's
  Yoke         the water seller's, two buckets on it
  RopeCoil, KeyRing, BoatHook    the bridge keeper's; the coil is the climber's too
  CarterCap
  HatOverFace  laid over a face that sleeps for good
  BoneHand     what still twitches under the Bone Heap: a creature of ours, with clips of its own (tools/folk_rpg.py)

  python3 folk3.py export <assets>     the files, under <assets>/Common
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
import gear3
import mat3 as M3
import sculpt as S
from blocky import Node, Shape, q_axis, q_mul
from bust3 import folds, grain, locks, mottle, ragged, shade_of, sheen

WORN = "NPC/FragmentRPG/Folk"
HELD = "Items/FragmentRPG/Folk"


def six(name, *cols):
    return {"%s%d" % (name, i): c for i, c in enumerate(cols)}


P = S.pal(**{
    # the keeper's cloth, his hair and his lamps are his picture's (tally5.py)
    **six("ash", "0a0b14", "171a28", "2a3044", "434c64", "667189", "97a2b4"),
    **six("frost", "20222f", "3c4050", "666b7a", "959aa6", "bfc3ca", "e6e7e8"),
    **six("lamp", "8a3a08", "b4560a", "f2a21e", "ffd75a", "fff0a8", "fffbe0"),
    **six("oak", "24141a", "46281e", "704626", "9a6a38", "c49556", "e6c486"),
    **six("bark", "1a1016", "33211f", "553a2c", "7c5a3e", "a58258", "cdb082"),
    **six("hide", "1e0f16", "3a1d1c", "613420", "8a5228", "b67c3e", "dcae68"),
    **six("iron", "15161f", "2a2d38", "474c58", "6e7580", "9ea6ae", "d8dee0"),
    **six("brass", "2c1510", "5a3210", "8e5a18", "c48826", "ecbe48", "ffe794"),
    **six("rope", "2c2016", "54402a", "84683e", "b4945a", "dcc286", "f6e6b8"),
    **six("linen", "4a4048", "7a6c66", "a89884", "cfbf9e", "ebdfc0", "fff8e4"),
    **six("wine", "1c0814", "3e0f20", "6a1a2c", "983038", "c2544a", "e68c6c"),
    **six("plum", "140a1e", "2a1636", "452552", "653a70", "8a588f", "b684b0"),
    **six("moss", "0c1210", "1c2a1c", "324a26", "527034", "7d9a48", "b2c674"),
    **six("sea", "07131c", "10293a", "1c4860", "2f7088", "58a0ac", "9cd4cc"),
    **six("straw", "3c2412", "72491c", "a87828", "d6a63c", "f0cc64", "ffeca4"),
    **six("bone", "3a3038", "6a5a58", "9c8a78", "c8b89a", "e8dcc0", "fffbea"),
    **six("snow", "565c78", "868ca4", "b2b8c8", "d6dae2", "eef0f4", "ffffff"),
    **six("coal", "0b0a10", "16151d", "26262f", "3c3d47", "5b5d66", "8a8d92"),
    **six("mustard", "3a1c0a", "6e3c10", "a4661a", "d2922a", "f0ba4a", "ffe08a"),
    **six("water", "0c2a44", "164a6c", "256f94", "3f9cba", "76c8d8", "c8f4f4"),
    **six("red", "2a0810", "580f18", "8c1c1e", "c03a2a", "e66c44", "ffae7c"),
})


def keys(name):
    return tuple("%s%d" % (name, i) for i in range(6))


class Kit:
    """One piece being built: a root that carries a body node's name, and boxes on it. A lit front, as the game paints its own."""

    def __init__(self, node, seed=3):
        self.sc = S.Sculpt(light=(-0.35, 0.80, 0.58), ambient=0.46, diffuse=0.42, noise_seed=seed, noise_amp=0.0, spot=0.12, ao=0.38, ao_range=3.0)
        self.roots = [Node(node)]
        self.n = 0

    @property
    def root(self):
        return self.roots[0]

    def on(self, node):
        """Another root: this piece hangs from a second node as well."""
        self.roots.append(Node(node))
        return self.roots[-1]

    def add(self, parent, pivot, size, material, offset=(0, 0, 0), rot=B.QI, p=4.0, glow=False, cast=True, name=None):
        self.n += 1
        n = self.sc.rounded(parent, name or "N%d" % self.n, pivot, size, bevel=0, offset=offset, rot=rot, p=p, material=material)
        n.mass.cast_ao = cast and not glow
        n.shape.shading = "fullbright" if glow else "flat"
        return n

    def done(self):
        self.sc.finalize(self.roots)
        return self.roots


def mat(key, contrast=1.45, bias=0.0, values=(), dec=None):
    return M3.painted(P, keys(key), contrast=contrast, bias=bias, values=list(values), decorate=dec)


def cloth(key, bias=-0.08, seed=5, dec=None, wide=5.0):
    return mat(key, 1.45, bias, [folds(wide, 0.17, seed), mottle(6.0, 0.05, seed)], dec)


def wood(key="oak", bias=0.0, seed=4, dec=None):
    return mat(key, 1.35, bias, [grain(1.7, 0.10, seed), mottle(5.0, 0.06, seed)], dec)


def metal(key="iron", bias=0.02, seed=4, dec=None):
    return mat(key, 1.7, bias, [mottle(5.0, 0.07, seed)], dec)


def leather(bias=-0.04, seed=3, dec=None, key="hide"):
    return mat(key, 1.45, bias, [mottle(5.0, 0.08, seed), grain(1.6, 0.05, seed)], dec)


def hair(key, bias=0.0, seed=9, rag=5, width=(2, 3), lock=3.6):
    return ragged(mat(key, 1.45, bias, [locks(lock, 0.13, seed, 0.9), sheen(0.34, 0.20, 0.10)]), depth=rag, seed=seed, width=width)


def lamp(bias=0.0, key="lamp"):
    return M3.painted(P, ("%s2" % key, "%s3" % key, "%s3" % key, "%s4" % key, "%s5" % key), contrast=1.0, bias=bias)


def edge(key, front=2, foot=0):
    """A border along the foot of a face (foot) or round it (front), in another colour."""
    def f(ctx, rgb):
        if ctx.face in ("top", "bottom"):
            return rgb
        s = shade_of(ctx)
        n = foot or front
        rgb[-n:] = P[key + "4"] * s[-n:]
        rgb[-n:, :] *= 1.0
        rgb[-n - 1 if ctx.h > n + 1 else 0] = P[key + "2"] * s[-n - 1 if ctx.h > n + 1 else 0]
        return rgb
    return f


def seam(ctx, rgb):
    """Stitches down the sides of a leather face."""
    if ctx.face in ("front", "back", "left", "right") and ctx.w >= 6 and ctx.h >= 6:
        s = shade_of(ctx)
        for y in range(1, ctx.h - 1, 3):
            rgb[y, 1] = P["hide5"] * s[y, 1]
            rgb[y, -2] = P["hide5"] * s[y, -2]
        rgb[0] = rgb[0] * 0.6 + P["hide5"] * 0.4 * s[0]
    return rgb


# ---------------------------------------------------------------------------------------------- Tally, the keeper

def tally_hood():
    k = Kit("Head", 3)
    h = lambda bias, seed: cloth("ash", bias, seed, wide=4.4)
    k.add(k.root, (0, 14, -1), (39, 7, 34), h(-0.02, 3), offset=(0, 3, 0), rot=q_axis("x", 3), p=3.0)
    k.add(k.root, (0, 20, -4), (30, 6, 26), h(-0.04, 6), offset=(0, 3, 0), rot=q_axis("x", 7), p=2.8)
    k.add(k.root, (0, 24, -12), (17, 8, 20), h(0.0, 7), offset=(0, -1, -6), rot=q_axis("x", -30), p=2.8)
    for sx in (1, -1):
        k.add(k.root, (sx * 18, 16, -2), (5, 38, 31), h(-0.06, 4 + sx), offset=(0, -18, 0), rot=q_axis("z", sx * 3), p=3.4)
        k.add(k.root, (sx * 17.4, 16, 14), (7, 37, 6), h(0.10, 9 + sx), offset=(0, -17, 0), rot=q_axis("z", sx * 4), p=2.8)
    k.add(k.root, (0, 15, 15.4), (37, 7, 8), h(0.12, 12), offset=(0, 1, 0), rot=q_axis("x", 12), p=2.8)
    k.add(k.root, (0, 15, -17), (35, 38, 5), h(0.10, 14), offset=(0, -18, 0), p=3.4)
    return k.done()


def tally_face():
    """White brows like a shelf, two lamps under them, and a beard in three falls."""
    k = Kit("Head", 5)
    white = lambda b, seed, rag=5: hair("frost", 0.10 + b, seed, rag)
    for sx in (1, -1):
        k.add(k.root, (sx * 7.2, 5.6, 15.4), (12, 4, 3), white(0.05, 40 + sx, 2), rot=q_axis("z", sx * -12), p=2.8)
        k.add(k.root, (sx * 7.2, -1.4, 14.9), (8, 7, 1), mat("lamp", 0.5, -0.02), p=2.6, glow=True)
        k.add(k.root, (sx * 7.0, -1.2, 15.5), (4, 3, 1), mat("lamp", 0.4, 0.38), p=2.6, glow=True)
        k.add(k.root, (sx * 15.4, -2, 4), (3, 15, 20), white(-0.08, 20 + sx), offset=(0, -7, 0), p=4.0)
        k.add(k.root, (sx * 10.4, -7, 14.4), (11, 17, 4), white(0.0, 24 + sx), offset=(0, -7, 1), rot=q_axis("z", sx * 3), p=3.0)
        k.add(k.root, (sx * 4.8, -6.4, 15.8), (10, 4, 4), white(0.10, 28 + sx, 2), offset=(0, 0, 0.6), rot=q_axis("z", sx * -12), p=2.8)
    k.add(k.root, (0, -13, 14.6), (17, 22, 5), white(0.02, 32, 7), offset=(0, -10, 1.4), rot=q_axis("x", -5), p=3.0)
    k.add(k.root, (0, -15, 13), (27, 12, 5), white(-0.10, 33, 6), offset=(0, -5, 0), p=3.4)
    return k.done()


def tally_mantle():
    """A short cape over the shoulders, its foot in points, held by a lamp-coloured stone."""
    k = Kit("Chest", 7)
    c = lambda b, seed, rag=0: ragged(cloth("ash", b, seed, wide=4.2), depth=rag, seed=seed, width=(3, 5)) if rag else cloth("ash", b, seed, wide=4.2)
    k.add(k.root, (0, 11, -1), (33, 6, 27), c(0.02, 2), p=3.0)
    for sx in (1, -1):
        k.add(k.root, (sx * 14, 13, -1), (17, 5, 27), c(0.0, 3 + sx), offset=(sx * 7, -2, 0), rot=q_axis("z", sx * -24), p=3.0)
        k.add(k.root, (sx * 25.6, 6.6, -1), (4, 15, 26), c(-0.05, 6 + sx, 5), offset=(0, -6, 0), rot=q_axis("z", sx * 5), p=4.0)
        k.add(k.root, (sx * 12.5, 10, 12.5), (25, 17, 4), c(0.04, 9 + sx, 6), offset=(0, -7, 0), rot=q_mul(q_axis("y", sx * 7), q_axis("x", -4)), p=4.0)
    k.add(k.root, (0, 10, -13.6), (50, 19, 4), c(0.12, 13, 6), offset=(0, -8, 0), rot=q_axis("x", 4), p=4.0)
    clasp = k.add(k.root, (0, 7, 15.2), (8, 8, 3), metal("brass", 0.05), rot=q_axis("z", 45), p=5.0)
    k.add(clasp, (0, 0, 1.6), (4, 4, 1), lamp(0.1), p=2.6, glow=True)
    return k.done()


def die_face(ctx, rgb):
    """Bone dice behind glass: pale squares at odd turns, each with its pips."""
    if ctx.face in ("top", "bottom"):
        return rgb
    rng = np.random.default_rng(gear3_face(ctx.face))
    s = shade_of(ctx)
    for y in range(ctx.h):
        for x in range(ctx.w):
            if y < 2:
                rgb[y, x] = P["sea4"] * 0.9 * s[y, x]
    for r in range(2, ctx.h - 2, 4):
        for c in range(0, ctx.w - 2, 4):
            ox, oy = int(rng.integers(0, 2)), int(rng.integers(0, 2))
            y0, x0 = min(ctx.h - 3, r + oy), min(ctx.w - 3, c + ox)
            lit = 0.82 + 0.18 * rng.random()
            rgb[y0:y0 + 3, x0:x0 + 3] = P["bone4"] * lit
            rgb[y0 + 2, x0:x0 + 3] = P["bone2"] * lit
            rgb[y0 + int(rng.integers(0, 3)), x0 + int(rng.integers(0, 3))] = P["bone0"]
            rgb[y0 + 1, x0 + 1] = P["bone0"]
    rgb[1:-1, 0] = rgb[1:-1, 0] * 0.4 + P["water5"] * 0.6               # the glass's own shine down one side
    return rgb


def gear3_face(f):
    return {"front": 1, "back": 2, "left": 3, "right": 4, "top": 5, "bottom": 6}[f]


def tally_belt():
    """A belt with his jar of bone dice on it, and a knife for the notches."""
    k = Kit("Pelvis", 9)
    belt = leather(-0.06, 5, seam)
    k.add(k.root, (0, 6, 0), (31, 5, 25), belt, p=8.0)
    k.add(k.root, (0, 6, 12.6), (8, 7, 2), metal("brass"), p=5.0)
    jar = k.add(k.root, (-13.5, 1, 9), (10, 12, 10), M3.painted(P, ("sea2", "sea3", "sea4", "water5"), contrast=1.2, decorate=[die_face]), offset=(-1, -6, 2), rot=q_mul(q_axis("y", -24), q_axis("z", -5)), p=5.0)
    k.add(jar, (-1, 1.2, 2), (11, 3, 11), wood("bark", 0.10), p=6.0)
    k.add(jar, (-1, -1.6, 2), (11, 1, 11), mat("rope", 1.3, 0.1), p=6.0)
    pouch = k.add(k.root, (14.6, 3, 6), (5, 9, 11), leather(0.0, 8, seam), offset=(0, -4, 0), rot=q_axis("z", 6), p=4.0)
    k.add(pouch, (0.6, 0, 0), (5, 4, 12), leather(0.08, 9), p=5.0)
    return k.done()


def tally_glove():
    """One odd glove: a mustard mitten with a red cuff. The other is on the shelf at the far end, somebody else's."""
    k = Kit("L-Hand", 4)
    k.add(k.root, (0, 0, 0), (12, 13, 16), cloth("mustard", 0.0, 6), p=3.6)
    k.add(k.root, (0, 7, 0), (13, 5, 17), cloth("red", 0.04, 7), p=4.0)
    k.add(k.root, (-5, 1, 5), (4, 7, 6), cloth("mustard", 0.05, 8), rot=q_axis("z", -14), p=3.0)
    return k.done()


def notches(ctx, rgb):
    """The count: four strokes and one across, cut pale into the wood, row over row."""
    if ctx.face not in ("front", "left", "back", "right") or ctx.h < 14:
        return rgb
    s = shade_of(ctx)
    for y in range(2, ctx.h - 2):
        n = y % 12
        if n in (1, 3, 5, 7) and (ctx.face in ("front", "left")):
            rgb[y, 0:max(2, ctx.w - 1)] = P["bone4"] * s[y, 0:max(2, ctx.w - 1)]
            rgb[y + 1 if y + 1 < ctx.h else y, 0:max(2, ctx.w - 1)] = P["bark0"]
    return rgb


def stick():
    """Taller than he is: root wood, notched, a crook at its head and a lantern hung from it."""
    k = Kit("R-Attachment", 6)
    w = lambda b, seed, dec=None: wood("bark", b, seed, dec)
    k.add(k.root, (0, -52, 0), (5, 39, 5), w(-0.06, 2), offset=(0, 19.5, 0), rot=q_axis("z", 1), p=5.0)
    k.add(k.root, (-0.6, -14, 0), (5, 44, 5), w(0.02, 3, notches), offset=(0, 22, 0), rot=q_axis("z", -2), p=5.0)
    top = k.add(k.root, (0.9, 29, 0), (5, 40, 5), w(0.06, 4, notches), offset=(0, 20, 0), rot=q_axis("z", 2), p=5.0)
    k.add(k.root, (0, 0, 0), (7, 11, 7), mat("rope", 1.3, 0.02, [grain(2.0, 0.10, 3)]), p=5.0)
    k.add(top, (0, 21, 0), (7, 5, 7), w(0.04, 8), p=3.0)
    crook = k.add(top, (0, 39, 0), (5, 5, 15), w(0.08, 5), offset=(0, 0, 5), rot=q_axis("x", -18), p=4.0)
    tip = k.add(crook, (0, 0, 12), (4, 10, 4), w(0.10, 6), offset=(0, -4, 0), rot=q_axis("x", 18), p=4.0)
    lantern(k, tip, (0, -9, 0))
    return k.done()


def lantern(k, parent, at, big=1.0):
    chain = k.add(parent, at, (2, 6, 2), metal("iron", 0.05), offset=(0, -2, 0), p=6.0, cast=False)
    cap = k.add(chain, (0, -6, 0), (10, 3, 10), metal("iron", 0.02), p=4.0)
    k.add(cap, (0, 2, 0), (6, 2, 6), metal("iron", 0.10), p=4.0)
    k.add(cap, (0, -6, 0), (8, 9, 8), lamp(0.0), p=3.0, glow=True, cast=False)
    for sx in (1, -1):
        for sz in (1, -1):
            k.add(cap, (sx * 4.2, -6, sz * 4.2), (1, 10, 1), metal("iron", 0.0), p=8.0, cast=False)
    k.add(cap, (0, -11.6, 0), (10, 2, 10), metal("iron", -0.04), p=4.0)
    return chain


def tally_marks(x, y):
    """On the back of his cape: five and five and three, as he keeps them on the stick."""
    for top, n in ((30, 5), (46, 5), (62, 3)):
        if not top <= y < top + 11:
            continue
        for i in range(min(n, 4)):
            c = 12 + i * 6 + (1 if (y + i) % 7 > 4 else 0)
            if c <= x < c + 2:
                return keys("bone"), 0.72
        if n == 5 and abs((x - 8) * 0.36 - (top + 10.5 - y)) < 1.3 and 8 <= x <= 36:
            return keys("lamp"), 0.52
    return None


# ---------------------------------------------------------------------------------------------- Pockets, the trader

def wide_hat(key, band, seed, brim=44, crown=31, tall=11, ticket=False, feather=False, dent=True, rag=0):
    def make():
        k = Kit("Head", seed)
        c = lambda b, s: cloth(key, b, s, wide=6.0)
        k.add(k.root, (0, 10, 0), (brim, 3, brim), c(0.02, seed), rot=q_mul(q_axis("x", -3), q_axis("z", 2)), p=2.6)
        k.add(k.root, (0, 10.8, 0), (brim - 8, 3, brim - 6), c(0.05, seed + 1), rot=q_mul(q_axis("x", -3), q_axis("z", 2)), p=2.6)
        body = k.add(k.root, (0, 12, -0.5), (crown, tall, crown), c(0.0, seed + 2), offset=(0, tall / 2, 0), rot=q_axis("z", 2), p=3.0)
        k.add(body, (0, 2, 0), (crown + 2, 4, crown + 2), mat(band, 1.4, 0.0, [mottle(5.0, 0.08, 3)]), p=3.6)
        if dent:
            k.add(body, (0, tall, 0), (crown - 9, 3, crown - 7), c(0.06, seed + 3), p=2.8)
        if ticket:                                               # a claim ticket, never claimed
            k.add(body, (9, 5, crown / 2 + 1.5), (8, 11, 1), mat("linen", 1.2, 0.12, dec=[ticket_art]), rot=q_axis("z", -14), p=8.0)
            k.add(body, (-crown / 2 - 1, 4, 6), (3, 5, 5), metal("brass", 0.10), p=3.0)
            k.add(body, (-crown / 2 - 1, 4, -1), (3, 5, 5), mat("red", 1.4, 0.06), p=3.0)
        return k.done()
    return make


def ticket_art(ctx, rgb):
    if ctx.face == "front":
        rgb[2, 1:-1] = P["red2"]
        for y in (5, 7, 9):
            if y < ctx.h:
                rgb[y, 1:-2] = P["linen1"]
    return rgb


def clock_face(ctx, rgb):
    """A clock that stopped at ten past something."""
    if ctx.face != "back":
        return rgb
    y, x = np.mgrid[0:ctx.h, 0:ctx.w]
    cy, cx = (ctx.h - 1) / 2, (ctx.w - 1) / 2
    r = np.hypot(y - cy, x - cx)
    rgb[r < cx - 0.6] = P["linen5"] * 0.96
    rgb[(r > cx - 2.0) & (r < cx - 0.6)] = P["brass3"]
    for a in range(12):
        t = math.radians(a * 30)
        rgb[int(round(cy - math.cos(t) * (cx - 3))), int(round(cx + math.sin(t) * (cx - 3)))] = P["coal1"]
    for i in range(1, int(cx - 4)):
        rgb[int(round(cy - i)), int(round(cx))] = P["coal0"]
        if i < cx - 6:
            rgb[int(round(cy - i * 0.5)), int(round(cx + i * 0.86))] = P["red1"]
    return rgb


def stripes(key, every=6, wide=2):
    def f(ctx, rgb):
        s = shade_of(ctx)
        if ctx.face in ("left", "right"):
            return rgb
        for x in range(0, ctx.w, every):
            rgb[:, x:x + wide] = P[key + "3"] * s[:, x:x + wide]
        return rgb
    return f


def coil_end(ctx, rgb):
    """The end of a rolled blanket: a spiral."""
    if ctx.face not in ("left", "right"):
        return rgb
    y, x = np.mgrid[0:ctx.h, 0:ctx.w]
    r = np.hypot(y - (ctx.h - 1) / 2, x - (ctx.w - 1) / 2)
    a = np.arctan2(y - (ctx.h - 1) / 2, x - (ctx.w - 1) / 2)
    dark = ((r - a / math.pi * 1.1) % 2.3) < 0.8
    rgb[dark] = rgb[dark] * 0.5
    return rgb


def pockets_pack():
    """Bigger than she is: a canvas pack, and on it a rolled blanket, a stopped clock, one boot, an umbrella, a kettle, a lit lantern.
    What hangs from it hangs at its sides, where one who meets her sees it."""
    k = Kit("Chest", 11)
    canvas = lambda b, s, dec=None: cloth("linen", -0.16 + b, s, dec, 6.0)
    bag = k.add(k.root, (0, 4, -24), (42, 42, 23), canvas(0.0, 3), offset=(0, 0, -2), rot=q_axis("x", 3), p=3.0)
    k.add(bag, (0, 17, -3), (44, 11, 26), leather(0.04, 5, seam), offset=(0, 3, 0), p=3.2)
    k.add(bag, (0, -15, -3), (44, 12, 25), leather(-0.02, 6, seam), p=3.4)
    for sx in (1, -1):
        k.add(bag, (sx * 11, 1, -14.4), (4, 42, 2), leather(0.08, 7), p=8.0)
        k.add(bag, (sx * 11, -4, -15.6), (6, 5, 2), metal("brass", 0.08), p=5.0)
        k.add(k.root, (sx * 9, 3, 11.6), (5, 22, 3), leather(-0.04, 8), p=6.0)
        k.add(k.root, (sx * 9, 14, 0), (5, 4, 24), leather(0.04, 9), p=6.0)
    k.add(bag, (0, 31, -2), (58, 13, 13), cloth("wine", 0.04, 6, [stripes("mustard"), coil_end]), p=2.6)
    k.add(bag, (0, -1, -16.2), (17, 17, 4), metal("brass", 0.0, dec=[clock_face]), p=3.0)
    # an umbrella up one side, its handle over her shoulder
    brolly = k.add(bag, (23, -20, 6), (5, 44, 5), cloth("sea", 0.05, 4), offset=(0, 22, 0), rot=q_mul(q_axis("z", -9), q_axis("x", 4)), p=3.0)
    k.add(brolly, (0, 44, 0), (2, 11, 2), wood("bark", 0.1), offset=(0, 5, 0), p=6.0)
    k.add(brolly, (0, 55, 2), (3, 3, 9), wood("bark", 0.14), p=5.0)
    # one boot, by its lace
    lace = k.add(bag, (25, -4, -6), (2, 9, 2), mat("rope", 1.3, 0.05), offset=(1, -4, 0), p=6.0)
    boot = k.add(lace, (2, -8, 0), (9, 14, 9), mat("red", 1.4, -0.06, [mottle(4.0, 0.10, 3)], [seam]), offset=(0, -7, 0), rot=q_axis("z", 6), p=3.6)
    k.add(boot, (0, -12, 4), (9, 6, 17), mat("red", 1.4, -0.10, [mottle(4.0, 0.10, 4)]), p=3.4)
    # a kettle on the other side
    hook = k.add(bag, (-24, -8, 2), (2, 7, 2), metal("iron", 0.05), offset=(-1, -3, 0), p=6.0)
    kettle = k.add(hook, (-4, -6, 0), (15, 13, 15), metal("brass", -0.04, 5), offset=(0, -8, 0), rot=q_axis("z", 5), p=2.8)
    k.add(kettle, (0, -1, 0), (10, 2, 10), metal("brass", 0.10), p=4.0)
    k.add(kettle, (0, -6, 10), (4, 4, 9), metal("brass", 0.06), rot=q_axis("x", -34), p=5.0)
    # a lantern on a cane, high over the other shoulder
    cane = k.add(bag, (-19, 22, 4), (3, 40, 3), wood("oak", 0.04), offset=(0, 20, 0), rot=q_mul(q_axis("z", 13), q_axis("x", 6)), p=6.0)
    arm = k.add(cane, (0, 39, 0), (3, 3, 16), wood("oak", 0.08), offset=(0, 0, 6), p=6.0)
    lantern(k, arm, (0, -2, 12))
    return k.done()


# ---------------------------------------------------------------------------------------------- the smith

def smith_beard():
    k = Kit("Head", 8)
    g = lambda b, s, rag=4: hair("coal", 0.24 + b, s, rag, lock=4.2)
    for sx in (1, -1):
        k.add(k.root, (sx * 7.2, 6.2, 15.2), (12, 4, 3), g(0.06, 40 + sx, 1), rot=q_axis("z", sx * -7), p=2.8)
        k.add(k.root, (sx * 15.6, 1, 2), (3, 19, 18), g(-0.04, 20 + sx), offset=(0, -9, 0), p=4.0)
        k.add(k.root, (sx * 10.6, -6, 14.6), (11, 14, 4), g(0.0, 24 + sx), offset=(0, -6, 1), p=3.0)
        k.add(k.root, (sx * 5.6, -6.2, 16.2), (12, 5, 4), g(0.08, 28 + sx, 2), offset=(0, 0, 0.6), rot=q_axis("z", sx * -10), p=2.8)
    k.add(k.root, (0, -13, 14.8), (20, 14, 6), g(0.03, 32, 5), offset=(0, -5, 1), p=2.8)
    k.add(k.root, (0, -15, 5), (30, 8, 23), g(-0.08, 33, 3), offset=(0, -1, 0), p=3.4)
    return k.done()


def smith_apron():
    """Leather, scorched at its foot: a bib, a belt, and a flap on each leg, so that it sits when he sits."""
    k = Kit("Chest", 6)

    def scorched(ctx, rgb):
        if ctx.face == "front":
            nz = np.random.default_rng(3).random((ctx.h, ctx.w))
            d = np.clip((np.arange(ctx.h)[:, None] - ctx.h * 0.55) / (ctx.h * 0.6), 0, 1)
            burnt = nz < d * 0.55
            rgb[burnt] = rgb[burnt] * 0.45
        return rgb
    k.add(k.root, (0, 0, 11.4), (21, 23, 3), leather(0.02, 4, [seam, scorched]), offset=(0, -1, 0), p=5.0)
    for sx in (1, -1):
        k.add(k.root, (sx * 9, 11, 1), (4, 4, 23), leather(0.06, 5), p=6.0)
    k.add(k.root, (0, 4, -11), (4, 20, 3), leather(-0.05, 6), rot=q_axis("z", 38), p=6.0)
    k.add(k.root, (0, 4, -11.4), (4, 20, 3), leather(-0.05, 7), rot=q_axis("z", -38), p=6.0)
    b = k.on("Pelvis")
    k.add(b, (0, 6, 0), (30, 6, 23), leather(-0.08, 8, seam), p=8.0)
    k.add(b, (0, 6, 11.6), (7, 7, 2), metal("iron", 0.10), p=5.0)
    k.add(b, (0, 3, 11), (25, 11, 3), leather(0.0, 9, scorched), offset=(0, -4, 0), p=5.0)
    k.add(b, (13, 5, 7), (3, 13, 4), metal("iron", 0.02), offset=(1, -6, 0), rot=q_axis("x", 10), p=5.0)      # tongs
    for side, sx in (("R-Thigh", -1), ("L-Thigh", 1)):
        t = k.on(side)
        k.add(t, (sx * 1.2, 7, 8), (13, 25, 3), leather(0.0, 10 + sx, scorched), offset=(0, -12, 0), p=5.0)
    return k.done()


def hammer():
    k = Kit("R-Attachment", 5)
    k.add(k.root, (0, -9, 0), (4, 40, 4), wood("oak", 0.0, 3), offset=(0, 20, 0), p=6.0)
    k.add(k.root, (0, -5, 0), (5, 11, 5), leather(0.0, 3), p=6.0)
    head = k.add(k.root, (0, 32, 0), (11, 11, 21), metal("iron", 0.0, 3), p=4.0)
    k.add(head, (0, 0, 10), (13, 13, 4), metal("iron", 0.10, 4), p=4.0)
    k.add(head, (0, 0, -11), (6, 11, 7), metal("iron", 0.04, 5), p=4.0)
    k.add(head, (0, 0, 0), (12, 12, 5), metal("brass", -0.02, 6), p=5.0)
    return k.done()


# ---------------------------------------------------------------------------------------------- the hermit

def hermit_beard():
    """White, and as long as he has sat there: to the belt, tied off with a red thread, a mushroom grown in it."""
    k = Kit("Head", 13)
    w = lambda b, s, rag=5: hair("snow", 0.02 + b, s, rag, lock=3.4)
    for sx in (1, -1):
        k.add(k.root, (sx * 7.6, 5.8, 15.4), (14, 4, 4), w(0.06, 40 + sx, 2), offset=(sx * 1, 0, 0), rot=q_axis("z", sx * -16), p=2.8)
        k.add(k.root, (sx * 15.6, 0, 3), (3, 20, 19), w(-0.06, 20 + sx), offset=(0, -9, 0), p=4.0)
        k.add(k.root, (sx * 10.2, -6, 14.6), (12, 22, 4), w(0.0, 24 + sx, 7), offset=(0, -10, 1), rot=q_axis("z", sx * 4), p=3.0)
        k.add(k.root, (sx * 6.4, -6.4, 16.4), (13, 4, 4), w(0.10, 28 + sx, 2), offset=(sx * 1, 0, 0.6), rot=q_axis("z", sx * -18), p=2.8)
    fall = k.add(k.root, (0, -13, 14.4), (20, 27, 6), w(0.02, 32, 2), offset=(0, -12, 1.6), rot=q_axis("x", -6), p=3.0)
    low = k.add(fall, (0, -24, 1.6), (13, 17, 5), w(0.0, 34, 2), offset=(0, -8, 0), rot=q_axis("x", 5), p=3.0)
    k.add(low, (0, -14, 0), (8, 3, 7), mat("red", 1.4, 0.06), p=3.0)
    k.add(low, (0, -16, 0), (9, 8, 5), w(0.05, 36, 5), offset=(0, -4, 0), p=3.0)
    k.add(k.root, (0, -15, 5), (30, 9, 24), w(-0.10, 33, 3), offset=(0, -1, 0), p=3.4)
    # a mushroom and its small brother, at the side, where nobody takes them for a tongue
    for parent, x, y, n, lean in ((fall, 9, -19, 1, -30), (low, -7, -5, 0, 34)):
        stem = k.add(parent, (x, y, 2), (2 + n, 6 + n, 2 + n), mat("linen", 1.2, 0.1), offset=(0, 3, 0), rot=q_mul(q_axis("z", lean), q_axis("x", 20)), p=5.0)
        k.add(stem, (0, 6 + n, 0), (6 + 2 * n, 3, 6 + 2 * n), mat("red", 1.3, -0.10, dec=[dots]), p=2.8)
        k.add(stem, (0, 8 + n, 0), (3 + 2 * n, 2, 3 + 2 * n), mat("red", 1.3, -0.04), p=2.8)
    return k.done()


def dots(ctx, rgb):
    rng = np.random.default_rng(5 + gear3_face(ctx.face))
    for _ in range(max(1, ctx.w * ctx.h // 14)):
        rgb[int(rng.integers(0, ctx.h)), int(rng.integers(0, ctx.w))] = P["linen5"]
    return rgb


# ---------------------------------------------------------------------------------------------- miner, shepherd, water seller

def miner_helm():
    k = Kit("Head", 14)
    m = lambda b, s: metal("brass", -0.10 + b, s)
    k.add(k.root, (0, 10, 1), (37, 3, 40), m(0.0, 3), rot=q_axis("x", 4), p=2.8)
    dome = k.add(k.root, (0, 12, -0.5), (33, 8, 33), m(0.03, 4), offset=(0, 4, 0), p=2.8)
    k.add(dome, (0, 8, 0), (24, 5, 24), m(0.07, 5), offset=(0, 1, 0), p=2.6)
    k.add(dome, (0, 6, 0), (5, 12, 35), m(0.12, 6), p=4.0)
    cup = k.add(dome, (0, 3, 17), (9, 5, 6), metal("iron", 0.05), p=4.0)
    candle = k.add(cup, (0, 2, 1), (5, 8, 5), mat("linen", 1.2, 0.14), offset=(0, 4, 0), p=5.0)
    k.add(candle, (0, 11, 0), (4, 7, 4), lamp(0.0), p=2.4, glow=True, cast=False)
    k.add(candle, (0, 10.4, 0.2), (2, 3, 5), lamp(0.5), p=2.4, glow=True, cast=False)
    k.add(k.root, (16, -3, 2), (1, 26, 3), leather(0.0, 3), p=6.0)
    k.add(k.root, (-16, -3, 2), (1, 26, 3), leather(0.0, 3), p=6.0)
    return k.done()


def pick():
    k = Kit("R-Attachment", 5)
    k.add(k.root, (0, -24, 0), (4, 72, 4), wood("oak", 0.0, 3), offset=(0, 36, 0), p=6.0)
    k.add(k.root, (0, 44, 0), (7, 9, 8), metal("iron", -0.02, 3), p=4.0)
    for sz in (1, -1):
        a = k.add(k.root, (0, 45, sz * 3), (5, 6, 15), metal("iron", 0.04, 4 + sz), offset=(0, 0, sz * 7), rot=q_axis("x", sz * 9), p=4.0)
        k.add(a, (0, 0, sz * 13), (3, 4, 14), metal("iron", 0.12, 6 + sz), offset=(0, 0, sz * 6), rot=q_axis("x", sz * 14), p=4.0)
    return k.done()


def crook():
    k = Kit("R-Attachment", 9)
    w = lambda b, s: wood("oak", b, s)
    k.add(k.root, (0, -52, 0), (4, 63, 4), w(-0.04, 2), offset=(0, 31.5, 0), rot=q_axis("z", 1), p=6.0)
    k.add(k.root, (0, 9, 0), (4, 52, 4), w(0.02, 3), offset=(0, 26, 0), rot=q_axis("z", -1), p=6.0)
    k.add(k.root, (0, 0, 0), (6, 10, 6), mat("rope", 1.3, 0.02, [grain(2.0, 0.10, 3)]), p=5.0)
    bend = ((60, 0, 26), (69, 4, 66), (72, 12, 108), (67, 20, 152), (59, 22, 196))
    for i, (y, z, a) in enumerate(bend):
        k.add(k.root, (0.9, y, z), (4, 11, 4), w(0.06, 5 + i), offset=(0, 4, 0), rot=q_axis("x", a), p=5.0)
    k.add(k.root, (0.5, 50, 0), (6, 4, 6), mat("red", 1.4, 0.05), p=4.0)
    return k.done()


def yoke():
    """Across both shoulders; a bucket on a rope at each end, one of them brim full."""
    k = Kit("Chest", 15)
    k.add(k.root, (0, 14, -5), (94, 6, 7), wood("oak", 0.02, 3), p=4.0)
    k.add(k.root, (0, 15, -4), (24, 6, 13), leather(0.05, 4), p=3.4)
    for sx in (1, -1):
        end = k.add(k.root, (sx * 42, 14, -5), (4, 9, 9), mat("rope", 1.3, 0.05, [grain(2.0, 0.10, 3)]), p=4.0)
        for lean in (1, -1):
            k.add(end, (0, -3, 0), (2, 27, 2), mat("rope", 1.3, 0.08), offset=(0, -13, 0), rot=q_axis("x", lean * 14), p=6.0)
        pail = k.add(end, (0, -28, 0), (19, 15, 19), wood("oak", 0.03, 5 + sx, [hoops]), offset=(0, -8, 0), p=3.6)
        k.add(pail, (0, -0.4, 0), (15, 1, 15), M3.painted(P, ("water2", "water3", "water4", "water5"), contrast=1.2, bias=0.1), p=4.0, cast=False)
    return k.done()


def hoops(ctx, rgb):
    if ctx.face in ("top", "bottom"):
        return rgb
    s = shade_of(ctx)
    for x in range(0, ctx.w, 4):
        rgb[:, x] = rgb[:, x] * 0.6
    for y in (2, 3, ctx.h - 4, ctx.h - 3):
        rgb[y] = P["iron3" if y in (2, ctx.h - 4) else "iron2"] * s[y]
    return rgb


# ---------------------------------------------------------------------------------------------- bridge keeper, carter, climber

def twist(ctx, rgb):
    """Laid rope: slanting strands."""
    y, x = np.mgrid[0:ctx.h, 0:ctx.w]
    dark = (x + y) % 4 == 0
    rgb[dark] = rgb[dark] * 0.62
    return rgb


def rope_coil():
    """A coil from one shoulder to the other hip, three turns thick."""
    k = Kit("Chest", 17)
    r = lambda b, s: mat("rope", 1.4, b, [mottle(4.0, 0.08, s)], [twist])
    slung = q_axis("z", 38)
    for i, (dz, b) in enumerate(((0, 0.04), (3.4, -0.02))):
        k.add(k.root, (0, -2 - i, 12.8 + i * 1.6), (8, 50 - 4 * i, 4), r(b, 3 + i), rot=slung, p=4.0)
        k.add(k.root, (0, -2 - i, -12.8 - i * 1.6), (8, 50 - 4 * i, 4), r(b - 0.06, 5 + i), rot=slung, p=4.0)
    k.add(k.root, (-15.4, 16, 0), (9, 5, 30), r(0.10, 7), rot=slung, p=4.0)
    k.add(k.root, (15.6, -21, 0), (9, 5, 30), r(-0.06, 8), rot=slung, p=4.0)
    k.add(k.root, (5, -9, 16), (12, 6, 4), r(0.12, 9), rot=q_axis("z", -52), p=3.4)
    return k.done()


def key_ring():
    k = Kit("Pelvis", 18)
    k.add(k.root, (0, 6, 0), (30, 5, 23), leather(-0.06, 5, seam), p=8.0)
    k.add(k.root, (0, 6, 11.8), (7, 6, 2), metal("iron", 0.12), p=5.0)
    ring = k.add(k.root, (12, 2, 11.6), (9, 9, 2), metal("iron", 0.08, dec=[hollow]), offset=(0, -3, 0), p=4.0)
    for i, (x, a) in enumerate(((-3, 16), (0, 2), (3, -13))):
        key = k.add(ring, (x, -6, 0.6 + i * 0.4), (2, 13 - i, 2), metal("brass" if i != 1 else "iron", 0.08, 3 + i), offset=(0, -6, 0), rot=q_axis("z", a), p=6.0)
        k.add(key, (1.6, -11 + i, 0), (4, 3, 1), metal("brass" if i != 1 else "iron", 0.02, 4 + i), p=6.0)
    return k.done()


def hollow(ctx, rgb):
    if ctx.face in ("front", "back"):
        rgb[2:-2, 2:-2] = P["coal0"]
    return rgb


def boat_hook():
    k = Kit("R-Attachment", 19)
    k.add(k.root, (0, -52, 0), (4, 69, 4), wood("bark", 0.0, 2), offset=(0, 34.5, 0), p=6.0)
    k.add(k.root, (0, 15, 0), (4, 62, 4), wood("bark", 0.05, 3), offset=(0, 31, 0), p=6.0)
    k.add(k.root, (0, 70, 0), (7, 13, 7), metal("iron", 0.0, 3), p=4.0)
    k.add(k.root, (0, 76, 0), (4, 14, 4), metal("iron", 0.08, 4), offset=(0, 6, 0), p=4.0)
    h = k.add(k.root, (0, 74, 2), (4, 4, 13), metal("iron", 0.06, 5), offset=(0, 0, 6), rot=q_axis("x", 12), p=4.0)
    k.add(h, (0, 0, 11), (3, 11, 3), metal("iron", 0.14, 6), offset=(0, -5, 0), rot=q_axis("x", -10), p=4.0)
    flag = k.add(k.root, (0, 62, -2), (1, 14, 17), cloth("red", 0.04, 5, [flag_art]), offset=(0, 0, -9), p=8.0)
    del flag
    return k.done()


def flag_art(ctx, rgb):
    """Fifteen, in strokes: what it costs to cross."""
    if ctx.face in ("left", "right"):
        for i in range(3):
            x = 3 + i * 4
            rgb[3:-3, x:x + 2] = P["linen4"]
    return rgb


def carter_cap():
    k = Kit("Head", 20)
    c = lambda b, s: cloth("sea", b, s, wide=5.0)
    top = k.add(k.root, (0, 12, -1), (35, 7, 34), c(0.02, 3), offset=(0, 2, 0), rot=q_axis("x", 6), p=2.8)
    k.add(top, (0, 5, -3), (30, 4, 27), c(0.06, 4), offset=(0, 1, 0), p=2.6)
    k.add(top, (0, 7, -3), (4, 3, 4), c(0.10, 5), p=3.0)
    k.add(k.root, (0, 10, 15), (27, 3, 10), leather(-0.02, 5), offset=(0, 0, 3), rot=q_axis("x", 14), p=3.0)
    return k.done()


def hat_over_face():
    """Somebody laid his hat over his face. It was his raven, or the wind."""
    k = Kit("Head", 21)
    c = lambda b, s: cloth("wine", b, s, wide=6.0)
    brim = k.add(k.root, (0, 1, 17.5), (42, 42, 3), c(0.0, 3), rot=q_mul(q_axis("z", 11), q_axis("x", 5)), p=2.6)
    body = k.add(brim, (0, 0, 1), (28, 28, 10), c(0.04, 4), offset=(0, 0, 5), p=3.0)
    k.add(body, (0, 0, 2), (30, 30, 4), leather(0.0, 5), p=3.6)
    k.add(body, (0, 0, 10), (19, 21, 3), c(0.08, 6), p=2.8)
    k.add(body, (14, 8, 3), (3, 19, 6), mat("coal", 1.4, 0.05, [locks(3.0, 0.12, 4)]), offset=(2, 6, 0), rot=q_axis("z", -22), p=4.0)
    return k.done()


# ---------------------------------------------------------------------------------------------- the hand under the heap

FINGERS = (("Index", 6.4, 11, 8), ("Middle", 2.2, 13, 9), ("Ring", -2.2, 12, 8), ("Little", -6.2, 9, 7))


def bone_hand():
    """A forearm out of the ground and a hand on it, four fingers and a thumb, each in two bones: as large as a man's head, for a road
    seen from a few blocks off. Faces +z, its palm down."""
    k = Kit("Root", 22)
    root = k.root
    b = lambda v, s: mat("bone", 1.45, v, [mottle(4.0, 0.09, s), grain(2.2, 0.05, s)])
    arm = Node("Arm", pivot=(0, 0, 0))
    root.add(arm)
    for x, s in ((-3.4, 3), (3.4, 4)):
        k.add(arm, (x, -14, 0), (5, 40, 5), b(-0.02, s), offset=(0, 20, 0), rot=q_axis("z", x * -0.7), p=3.2)
    k.add(arm, (0, 25, 0), (15, 6, 9), b(0.04, 5), p=3.0)
    hand = Node("Hand", pivot=(0, 29, 0))
    arm.add(hand)
    k.add(hand, (0, 0, 0), (17, 6, 17), b(0.02, 6), offset=(0, 1, 7), p=3.2)
    for i, x in enumerate((6.4, 2.2, -2.2, -6.2)):
        k.add(hand, (x, 3.4, 8), (3, 3, 15), b(0.10, 7 + i), p=3.4, cast=False)
    for i, (name, x, one, two) in enumerate(FINGERS):
        f = k.add(hand, (x, 1, 15), (4, 4, one), b(0.04, 11 + i), offset=(0, 0, one / 2), p=3.0, name=name)
        k.add(f, (0, 0, one - 1), (5, 5, 4), b(0.12, 15 + i), p=2.8)
        t = k.add(f, (0, 0, one), (3, 3, two), b(0.08, 19 + i), offset=(0, 0, two / 2), rot=q_axis("x", 28), p=2.8, name=name + "Tip")
        del t
    thumb = k.add(hand, (8.6, 0, 4), (4, 4, 11), b(0.05, 23), offset=(0, 0, 5), rot=q_axis("y", 48), p=3.0, name="Thumb")
    k.add(thumb, (0, 0, 10), (3, 3, 8), b(0.10, 24), offset=(0, 0, 4), rot=q_axis("y", -26), p=2.8, name="ThumbTip")
    # a ring he was buried with: brass, and still bright
    ring = [c for c in hand.children if c.name == "Ring"][0]
    k.add(ring, (0, 0, 5), (6, 6, 3), metal("brass", 0.12), p=3.0)
    return k.done()


PIPS = {1: ((3, 3),), 2: ((1, 1), (5, 5)), 3: ((1, 1), (3, 3), (5, 5)), 4: ((1, 1), (1, 5), (5, 1), (5, 5)), 5: ((1, 1), (1, 5), (3, 3), (5, 1), (5, 5)), 6: ((1, 1), (3, 1), (5, 1), (1, 5), (3, 5), (5, 5))}


def pipped(first):
    """The six faces of a die: opposite ones add to seven."""
    a = first
    face = {"top": a, "bottom": 7 - a, "front": (a % 6) + 1, "back": 6 - (a % 6), "left": ((a + 1) % 6) + 1, "right": 6 - ((a + 1) % 6)}

    def f(ctx, rgb):
        k = ctx.w / 7.0
        for y, x in PIPS[face[ctx.face]]:
            y0, x0 = int(round((y + 0.5) * k - 1)), int(round((x + 0.5) * k - 1))
            rgb[y0:y0 + 2, x0:x0 + 2] = P["wine0"]
        rgb[0] = rgb[0] * 0.5 + P["bone5"] * 0.5
        rgb[-1] = rgb[-1] * 0.7
        return rgb
    return f


def bone_dice():
    """Two knuckles cut square, as large as fists, for a board seen from the road."""
    k = Kit("Root", 23)
    for name, x, z, turn, n in (("DieA", 5.5, -3, 18, 5), ("DieB", -6.5, 4, -27, 3)):
        at = Node(name + "At", pivot=(x, 5.5, z), rot=q_axis("y", turn))
        k.root.add(at)
        k.add(at, (0, 0, 0), (11, 11, 11), mat("bone", 1.4, 0.06, [mottle(4.0, 0.08, n)], [pipped(n)]), p=3.4, name=name)
    return k.done()


def toll_rope():
    """The bridge keeper's rope: ten lengths from one post to the other, 5.8 blocks, each hung from the last so that the whole can fall
    (tools/folk_clips.py: ROPE has the same length and turns), with rags of two colours on it and a brass bell in the middle."""
    k = Kit("Root", 29)
    parent, x, was = k.root, -185.0, 0.0
    for i, a in enumerate((-12, -9.3, -6.7, -4, -1.3, 1.3, 4, 6.7, 9.3, 12)):
        s = k.add(parent, (x, 86.0 if i == 0 else 0, 0), (39, 5, 5), mat("rope", 1.4, (0.05, -0.03, 0.02)[i % 3], [mottle(4.0, 0.08, 3 + i)], [twist]), offset=(18.7, 0, 0), rot=q_axis("z", a - was), p=3.4, name="Seg%d" % i)
        if i in (2, 4, 7, 8):
            red = i in (2, 7)
            k.add(s, (26 if i in (2, 4) else 12, -1, 0), (10, 17, 2), cloth("red" if red else "mustard", 0.02, 7 + i), offset=(0, -8, 0), p=3.4, name="Rag%d" % i)
        if i == 5:
            bell = k.add(s, (0, -2, 0), (9, 9, 9), metal("brass", 0.10, 5), offset=(0, -6, 0), p=3.4, name="Bell")
            k.add(bell, (0, -10, 0), (12, 3, 12), metal("brass", 0.02, 6), p=3.4)
            k.add(bell, (0, -12.5, 0), (4, 4, 4), metal("iron", 0.05, 7), p=3.4)
        parent, x, was = s, 37.4, a
    k.add(k.root, (-186, 86, 0), (9, 13, 11), mat("rope", 1.4, -0.06, [mottle(4.0, 0.08, 21)], [twist]), p=3.4)           # the knot that stays
    return k.done()


MODELS = {
    "TallyHood": tally_hood, "TallyFace": tally_face, "TallyMantle": tally_mantle, "TallyBelt": tally_belt, "TallyGlove": tally_glove,
    "PocketsHat": wide_hat("plum", "mustard", 31, ticket=True), "PocketsPack": pockets_pack,
    "SmithBeard": smith_beard, "SmithApron": smith_apron, "HermitBeard": hermit_beard, "MinerHelm": miner_helm,
    "StrawHat": wide_hat("straw", "red", 41, brim=47, crown=30, tall=10), "Yoke": yoke, "RopeCoil": rope_coil, "KeyRing": key_ring,
    "CarterCap": carter_cap, "HatOverFace": hat_over_face, "BoneHand": bone_hand, "BoneDice": bone_dice, "TollRope": toll_rope,
}
ITEMS = {"TallyStick": stick, "SmithHammer": hammer, "MinerPick": pick, "Crook": crook, "BoatHook": boat_hook}
PAINTS = {"TallyCape": lambda: cape()}


def cape():
    """The keeper's long coat-tails, on the game's own long cape (gear3.cape): ash, his count in bone down the back."""
    gear3.P.update(P)
    return gear3.cape(keys("ash"), ("ash0", "ash1", "ash3", "ash4", "ash5"), tally_marks, 9, 33)


def build(name):
    roots = (MODELS.get(name) or ITEMS[name])()
    area = sum(1 for r in roots for _ in walk(r))
    atlas, _w, _h = B.pack_atlas(roots, width=256 if area > 26 or name in ("PocketsHat", "StrawHat", "TallyHood", "TallyMantle", "HatOverFace", "Yoke") else 128)
    model = B.to_json(roots)
    if name not in ("BoneHand", "BoneDice", "TollRope"):
        for n in model["nodes"]:
            n["shape"]["settings"] = {"isPiece": True}
    return model, atlas


def walk(n):
    yield n
    for c in n.children:
        yield from walk(c)


def files(assets):
    """Every file of ours here: (path, what to write with)."""
    for name in list(MODELS) + list(ITEMS):
        folder = os.path.join(assets, "Common", HELD if name in ITEMS else WORN)
        yield name, folder


def export(assets, only=None):
    for name, folder in files(assets):
        if only and name not in only:
            continue
        os.makedirs(folder, exist_ok=True)
        model, atlas = build(name)
        with open(os.path.join(folder, name + ".blockymodel"), "w") as f:
            json.dump(model, f)
        Image.fromarray(atlas, "RGBA").save(os.path.join(folder, name + ".png"), optimize=True)
        print(name, atlas.shape[:2], sum(1 for n in model["nodes"] for _ in count(n)), "nodes")
    for name, paint in PAINTS.items():
        if only and name not in only:
            continue
        Image.fromarray(paint(), "RGBA").save(os.path.join(assets, "Common", WORN, name + ".png"), optimize=True)
        print(name)


def count(n):
    yield n
    for c in n.get("children") or []:
        yield from count(c)


if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        export(sys.argv[2], sys.argv[3:])
    else:
        print(__doc__)
